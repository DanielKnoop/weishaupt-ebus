#!/usr/bin/env python3
"""Simulated eBUS adapter: a whole installation behind ebusd's "enhanced" protocol over TCP.

    scripts/busim.py <profile.toml> <csv tree> [--port N] [--log FILE]

ebusd connects to it unchanged (`--device=enh:<host>:<port>`), stock john30/ebusd or the fork,
exactly as to a network adapter. Behind the adapter the bus is simulated symbol by symbol:

- an AUTO-SYN every 40 ms while the bus is idle;
- arbitration (`START` → `STARTED` at the next SYN), the echo of every symbol ebusd sends;
- the slaves of the profile: after a master part addressed to one of them, ACK, then the answer
  (length, data, CRC), escaped on the wire (A9 → A9 00, AA → A9 01) with the CRC over the escaped
  symbols (ebusd `SymbolString::calcCrc`); a NAK and the repeat when ebusd's CRC is wrong;
- discovery as on a real bus: the identification `07 04` answer of each slave; the identification
  broadcast (`<master> fe 07 04`) a master sends after ebusd's inquiry of existence (`07 fe`) where
  the profile says the device does; the periodic telegrams of the profile (status broadcasts,
  telegrams between other participants), sent between two SYNs when ebusd does not hold the bus.
  ebusd scans a slave only once it has seen it, or its master, on the bus
  (`BusHandler::getNextScanAddress`): a device nobody talks to stays unscanned, as in the field;
- faults per request: no answer, NAK, a wrong CRC, every data byte `ff`.

Register and memory answers come from evidence/fixtures.toml (the readings of the circuits the
profile gives a device), never from a release: the release under test only says which bytes a
message sends (its ID), so that a fixture can be found by the request ebusd puts on the bus.
A request no answer matches is logged with the nearest known request of that slave.

The enhanced framing and the SYN / owner handling follow repos/ha-addons/tests/e2e/fake_bus.py
(the add-on's end-to-end tests), generalised here to escaping, a full slave handshake and a
profile of several devices.

Nothing is sent to a real bus: the simulator is a TCP server on the loopback interface.
"""
import argparse
import os
import socket
import sys
import threading
import time
import tomllib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SYN, ESC, ACK, NAK, BROADCAST = 0xAA, 0xA9, 0x00, 0xFF, 0xFE
BYTE_TIME = 10 / 2400  # 2400 baud, 10 bits per symbol
SYN_INTERVAL = 0.04
OWNER_TIMEOUT = 0.3  # the bus is free again (AUTO-SYN) when a sender stalls this long
MASTERS = {0x00, 0x01, 0x03, 0x07, 0x0F, 0x10, 0x11, 0x13, 0x17, 0x1F, 0x30, 0x31, 0x33, 0x37, 0x3F,
           0x70, 0x71, 0x73, 0x77, 0x7F, 0xF0, 0xF1, 0xF3, 0xF7, 0xFF}

# enhanced protocol (ebusd src/lib/ebus/device_enhanced.h)
ENH_INIT, ENH_SEND, ENH_START, ENH_INFO = 0x0, 0x1, 0x2, 0x3  # requests of ebusd
ENH_RESETTED, ENH_RECEIVED, ENH_STARTED, ENH_FAILED = 0x0, 0x1, 0x2, 0xA  # answers of the adapter

FAULTS = ("silent", "nak", "badcrc", "ff")


def _crc_table():
    table = []
    for value in range(256):
        for _ in range(8):
            value = ((value << 1) ^ 0x9B) if value & 0x80 else value << 1
        table.append(value & 0xFF)
    return table


CRC_TABLE = _crc_table()


def escape(data):
    """Symbols on the wire for unescaped bytes."""
    out = []
    for b in data:
        if b == ESC:
            out += [ESC, 0x00]
        elif b == SYN:
            out += [ESC, 0x01]
        else:
            out.append(b)
    return out


def unescape(symbols):
    """Bytes of escaped symbols; None for an invalid escape sequence."""
    out, esc = [], False
    for s in symbols:
        if esc:
            if s not in (0x00, 0x01):
                return None
            out.append(ESC if s == 0x00 else SYN)
            esc = False
        elif s == ESC:
            esc = True
        else:
            out.append(s)
    return None if esc else out


def crc(data):
    """CRC of unescaped bytes, computed over their escaped form (ebusd SymbolString::calcCrc)."""
    c = 0
    for s in escape(data):
        c = CRC_TABLE[c] ^ s
    return c


def part(data):
    """Escaped symbols of a telegram part (unescaped bytes) followed by its CRC."""
    return escape(list(data) + [crc(data)])


def hexbytes(text):
    return list(bytes.fromhex(text.replace(" ", "")))


def master_of(slave):
    """Master address of a slave address (slave = master + 5), or None."""
    m = (slave - 5) & 0xFF
    return m if m in MASTERS else None


def enhanced(cmd, data):
    return bytes([0xC0 | (cmd << 2) | (data >> 6), 0x80 | (data & 0x3F)])


# ---------------------------------------------------------------------------------------------
# profile


class ProfileError(Exception):
    pass


def lot_messages(tree):
    """{circuit/name: message} of the release's CSV tree (scripts/metadata.py read_tree), the lot
    folder of an archive (kromschroeder/) or of a compiled tree (wolf/)."""
    lot = "kromschroeder" if os.path.isdir(os.path.join(tree, "kromschroeder")) else "wolf"
    os.environ["LOT_DIR"] = lot
    import metadata as md  # noqa: E402  (LOT_DIR is read on import)
    md.LOT = lot
    msgs, _, _ = md.read_tree(tree)
    return msgs


def fixture_readings(path):
    import fixtures  # noqa: E402
    return fixtures.load(path)


class Device:
    def __init__(self, d, where):
        try:
            self.slave = int(d["slave"], 16)
        except (KeyError, ValueError) as e:
            raise ProfileError(f"{where}: slave address needed ({e})") from e
        self.name = d.get("name", f"{self.slave:02x}")
        ident = hexbytes(d["ident"]) if d.get("ident") else None
        if ident is not None and (not ident or ident[0] != len(ident) - 1):
            raise ProfileError(f"{where}: ident is the 07 04 answer with its length byte first")
        self.ident = ident[1:] if ident else None  # data of the 07 04 answer, after NN
        self.inquiry = bool(d.get("inquiry", False))  # answers 07 fe with a 07 04 broadcast
        self.master = master_of(self.slave)
        if "master" in d:
            self.master = int(d["master"], 16) if d["master"] else None
        # "bc3=bc1": the circuit bc3 of the release, answered with the recorded readings of bc1
        # (a device of an address with no reading of its own, whose requests are those of the
        # circuit it borrows from; the profile cites the record that makes them the same)
        self.circuits = []  # (circuit read, circuit whose fixtures answer)
        for c in d.get("circuits", []):
            read, _, src = c.partition("=")
            if not read or (_ and not src):
                raise ProfileError(f"{where}: circuit {c!r}: a name, or name=name of the borrowed readings")
            self.circuits.append((read, src or read))
        self.evidence = d.get("evidence_only")  # restrict fixtures to these records
        self.unmatched = d.get("unmatched", "silent")
        if self.unmatched not in FAULTS:
            raise ProfileError(f"{where}: unmatched must be one of {', '.join(FAULTS)}")
        self.answers = {}  # (pbsb, data) as bytes tuples -> answer data
        self.faults = {}
        for f in d.get("faults", []):
            if f.get("kind") not in FAULTS:
                raise ProfileError(f"{where}: fault kind must be one of {', '.join(FAULTS)}")
            self.faults[tuple(hexbytes(f["request"]))] = f["kind"]
        for a in d.get("answers", []):
            self.answers[tuple(hexbytes(a["request"]))] = hexbytes(a["answer"])
        if self.ident is not None:
            self.answers[(0x07, 0x04, 0x00)] = self.ident  # pbsb 0704, NN 00 (key: pbsb + NN + data)


class Profile:
    """An installation: its devices (slaves that answer), its periodic telegrams, what a run
    expects. Format: bench/profiles/README.md."""

    def __init__(self, path, tree=None, fixtures_path=None):
        with open(path, "rb") as f:
            self.doc = tomllib.load(f)
        self.path = path
        self.name = self.doc.get("name", os.path.basename(path)[:-5])
        self.devices = {}
        for n, d in enumerate(self.doc.get("device", []), 1):
            dev = Device(d, f"{self.name}: device {n}")
            self.devices[dev.slave] = dev
        self.traffic_spec = self.doc.get("traffic", [])
        self.expected_reads = []  # (circuit, message, reading) the bus can answer
        self.traffic = []  # (every, first, symbols list, label)
        if tree is not None:
            self.bind(tree, fixtures_path)

    def bind(self, tree, fixtures_path):
        """Fills the answers from the fixtures and the periodic telegrams, with the IDs of the
        release in `tree`."""
        msgs = lot_messages(tree)
        readings = fixture_readings(fixtures_path) if fixtures_path else []
        by_circuit = {}  # circuit of the fixtures -> [(device, circuit read)]
        for dev in self.devices.values():
            for read, src in dev.circuits:
                by_circuit.setdefault(src, []).append((dev, read))
        chosen = {}
        for r in readings:
            if r.get("type", "read") != "read" or "error" in r or not r.get("slave"):
                continue
            for dev, circuit in by_circuit.get(r.get("circuit"), []):
                if dev.evidence and r.get("evidence") not in dev.evidence:
                    continue
                m = msgs.get(f"{circuit}/{r['message']}")
                if not m or "r" not in m["ids"]:
                    continue
                ids = m["ids"]["r"]
                pbsb, mid = hexbytes(ids[:4]), hexbytes(r["master"])
                key = tuple(pbsb + [len(mid)] + mid)
                dev.answers[key] = hexbytes(r["slave"])
                chosen[(circuit, r["message"])] = (key, dev.slave, r)
        # one expectation per message: the last reading of it, kept only where its request still
        # gets this reading's answer (two messages with one request share the last answer)
        for (circuit, message), (key, slave, r) in chosen.items():
            if self.devices[slave].answers.get(key) == hexbytes(r["slave"]):
                self.expected_reads.append((circuit, message, r))
        for n, t in enumerate(self.traffic_spec, 1):
            where = f"{self.name}: traffic {n}"
            every, first = float(t.get("every", 30)), float(t.get("first", 1))
            if "fixture" in t:
                c, msg = t["fixture"].split("/", 1)
                want = [r for r in readings if r.get("circuit") == c and r.get("message") == msg
                        and r.get("type") == "passive" and (not t.get("evidence") or r.get("evidence") == t["evidence"])]
                if not want:
                    raise ProfileError(f"{where}: no passive reading of {t['fixture']} in the fixtures")
                r = want[min(int(t.get("index", 0)), len(want) - 1)]
                m = msgs.get(f"{c}/{msg}")
                if not m or "u" not in m["ids"]:
                    raise ProfileError(f"{where}: {t['fixture']} is not a passive message of the release")
                qq = int(r.get("qq") or m["qq"], 16)
                zz = int(m["zz"], 16)
                head = [qq, zz] + hexbytes(m["ids"]["u"][:4])
                data = hexbytes(r["master"])
                slave = hexbytes(r["slave"]) if r.get("slave") else None
                label = f"{t['fixture']} ({r['evidence']})"
            elif "telegram" in t:
                text = t["telegram"].replace(" ", "")
                mpart, _, spart = text.partition("/")
                raw = hexbytes(mpart)
                head, data = raw[:4], raw[5:]
                if raw[4] != len(data):
                    raise ProfileError(f"{where}: length byte {raw[4]:02x} does not match the data")
                slave = hexbytes(spart)[1:] if spart else None
                label = t.get("label", text)
            elif "scan_cycle" in t:
                # a master that asks every present slave for its identification, as master 00 of
                # the test site does about every 10 minutes (evidence/master-00-slave-05.md)
                qq = int(t["scan_cycle"], 16)
                for dev in sorted(self.devices.values(), key=lambda d: d.slave):
                    if dev.ident is None or dev.slave == qq + 5:
                        continue
                    sym = self._telegram([qq, dev.slave, 0x07, 0x04], [], dev.ident)
                    self.traffic.append((every, first, sym, f"{t['scan_cycle']} scans {dev.slave:02x}"))
                    first += 2.0
                continue
            else:
                raise ProfileError(f"{where}: needs fixture, telegram or scan_cycle")
            self.traffic.append((every, first, self._telegram(head, data, slave), label))

    @staticmethod
    def _telegram(head, data, slave):
        """Wire symbols of a whole telegram (master part, answer, acknowledgements), without SYN."""
        sym = part(head + [len(data)] + data)
        if head[1] == BROADCAST:
            return sym
        sym.append(ACK)
        if head[1] in MASTERS:
            return sym
        sym += part([len(slave or [])] + (slave or []))
        sym.append(ACK)
        return sym


# ---------------------------------------------------------------------------------------------
# bus


class Bus:
    """The bus behind one ebusd connection."""

    def __init__(self, profile, log=None):
        self.profile = profile
        self.log = log
        self.lock = threading.Lock()
        self.stopped = threading.Event()
        self.write = None
        self.owner = False
        self.owner_since = 0.0
        self.start_request = None
        self.sent = []  # symbols of ebusd's current telegram, as sent
        self.phase = "idle"
        self.pending = []  # telegrams to send at the next free slot (inquiry answers)
        self.counts = {"requests": 0, "answered": 0, "unmatched": 0, "faults": 0}
        self.unmatched = []

    def note(self, text):
        if self.log:
            self.log.write(f"{time.strftime('%H:%M:%S')} {text}\n")
            self.log.flush()

    def _output(self, data):
        with self.lock:
            try:
                self.write(data)
            except OSError:
                pass

    def _on_bus(self, symbols):
        self._output(b"".join(bytes([s]) if s < 0x80 else enhanced(ENH_RECEIVED, s) for s in symbols))

    def _put(self, symbols):
        """Another participant sends: symbols at the bus speed."""
        for s in symbols:
            self._on_bus([s])
            time.sleep(BYTE_TIME)

    # ebusd sends ---------------------------------------------------------------------------

    def _release(self):
        self.owner = False
        self.sent = []
        self.phase = "idle"

    def _ebusd_sends(self, symbol):
        self._on_bus([symbol])  # echo
        if symbol == SYN:
            self._release()
            return
        if not self.owner:
            self.owner = True
        self.owner_since = time.monotonic()
        self.sent.append(symbol)
        if self.phase in ("idle", "master"):
            self.phase = "master"
            data = unescape(self.sent)
            if data is None or (len(data) >= 5 and len(data) > 6 + data[4]):
                return
            if len(data) >= 5 and len(data) == 6 + data[4] and self.sent[-1] != ESC:
                self._master_done(data)
        elif self.phase == "await_ack":
            # ebusd's acknowledgement of the answer, then its SYN
            self.phase = "done" if symbol == ACK else "nak"

    def _master_done(self, data):
        qq, zz, pb, sb, nn = data[:5]
        payload, got = data[5:5 + nn], data[5 + nn]
        want = crc(data[:5 + nn])
        if zz == BROADCAST:
            self.phase = "done"
            if (pb, sb) == (0x07, 0xFE) and got == want:
                self.note(f"inquiry of existence from {qq:02x}")
                for dev in sorted(self.profile.devices.values(), key=lambda d: d.slave):
                    if dev.inquiry and dev.master is not None and dev.ident is not None:
                        self.pending.append((Profile._telegram([dev.master, BROADCAST, 0x07, 0x04], dev.ident, None),
                                             f"{dev.master:02x} identification broadcast"))
            return
        dev = self.profile.devices.get(zz)
        if dev is None:  # nobody there: no ACK, ebusd times out
            self.phase = "done"
            return
        if got != want:
            self._on_bus([NAK])
            self.phase = "master"
            self.sent = self.sent[:1]  # ebusd repeats the master part after the NAK
            self.note(f"{zz:02x}: CRC {got:02x} of ebusd's request is wrong ({want:02x}): NAK")
            return
        if zz in MASTERS:
            self._on_bus([ACK])
            self.phase = "done"
            return
        key = tuple([pb, sb, nn] + payload)
        self.counts["requests"] += 1
        fault = dev.faults.get(key)
        answer = dev.answers.get(key)
        if answer is None and fault is None:
            fault = dev.unmatched
            self.counts["unmatched"] += 1
            near = self._nearest(dev, key)
            self.unmatched.append((zz, key, near))
            self.note(f"{zz:02x}: no answer known for {bytes(key).hex(' ')}"
                      + (f" (nearest known: {bytes(near).hex(' ')})" if near else ""))
            answer = [0] * 2 if fault == "ff" else None
        elif fault:
            self.counts["faults"] += 1
            self.note(f"{zz:02x}: fault {fault} on {bytes(key).hex(' ')}")
        if fault == "silent":
            self.phase = "done"
            return
        if fault == "nak":
            self._on_bus([NAK])
            self.phase = "done"
            return
        if fault == "ff":
            answer = [0xFF] * len(answer or [0, 0])
        self.counts["answered"] += 1
        body = [len(answer)] + answer
        sym = part(body)
        if fault == "badcrc":
            sym = escape(body) + escape([crc(body) ^ 0x55])
        self._on_bus([ACK])
        self._put(sym)
        self.phase = "await_ack"

    @staticmethod
    def _nearest(dev, key):
        same = [k for k in dev.answers if k[:2] == key[:2]]
        if not same:
            return None
        return max(same, key=lambda k: sum(a == b for a, b in zip(k[2:], key[2:], strict=False)))

    def _from_ebusd(self, data, pending):
        pending += data
        while pending:
            if pending[0] < 0x80:  # short form of SEND
                self._ebusd_sends(pending[0])
                pending = pending[1:]
                continue
            if len(pending) < 2:
                break
            cmd = (pending[0] >> 2) & 0x0F
            value = ((pending[0] & 0x03) << 6) | (pending[1] & 0x3F)
            pending = pending[2:]
            if cmd == ENH_INIT:
                self._output(enhanced(ENH_RESETTED, 0x00))
            elif cmd == ENH_START:
                self.start_request = None if value == SYN else value
            elif cmd == ENH_SEND:
                self._ebusd_sends(value)
        return pending

    # the rest of the bus ------------------------------------------------------------------

    def _generate(self, connected):
        start = time.monotonic()
        due = [(start + first, every, sym, label) for every, first, sym, label in self.profile.traffic]
        while connected.is_set() and not self.stopped.is_set():
            time.sleep(SYN_INTERVAL)
            if self.owner and time.monotonic() - self.owner_since < OWNER_TIMEOUT:
                continue
            if self.owner:
                self.note("ebusd stalled: bus released")
            self._release()
            self._on_bus([SYN])
            if self.start_request is not None:
                address, self.start_request = self.start_request, None
                self.owner = True
                self.owner_since = time.monotonic()
                self.sent = [address]
                self.phase = "master"
                self._output(enhanced(ENH_STARTED, address))
                continue
            now = time.monotonic()
            if self.pending:
                sym, label = self.pending.pop(0)
                self.note(f"sends {label}")
                self._put(sym)
                continue
            for n, (at, every, sym, label) in enumerate(due):
                if now >= at:
                    due[n] = (now + every, every, sym, label)
                    self.note(f"sends {label}")
                    self._put(sym)
                    break

    def serve(self, write, read):
        self.write = write
        self._release()
        self.start_request = None
        connected = threading.Event()
        connected.set()
        threading.Thread(target=self._generate, args=(connected,), daemon=True).start()
        pending = b""
        try:
            while not self.stopped.is_set():
                data = read()
                if not data:
                    break
                pending = self._from_ebusd(data, pending)
        except OSError:
            pass
        connected.clear()


class TcpAdapter:
    """The adapter on a TCP port: one ebusd connection at a time, each with a fresh bus state."""

    def __init__(self, profile, host="127.0.0.1", port=0, log=None):
        self.bus = Bus(profile, log)
        self.server = socket.create_server((host, port))
        self.port = self.server.getsockname()[1]
        self.conn = None
        threading.Thread(target=self._accept, daemon=True).start()

    def _accept(self):
        while not self.bus.stopped.is_set():
            try:
                conn, _ = self.server.accept()
            except OSError:
                return
            conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            self.conn = conn
            self.bus.note("ebusd connected")
            self.bus.serve(conn.sendall, lambda c=conn: c.recv(256))
            conn.close()

    def stop(self):
        self.bus.stopped.set()
        self.server.close()
        if self.conn:
            try:
                self.conn.close()
            except OSError:
                pass


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("profile")
    ap.add_argument("tree", help="the release's CSV tree (an unpacked archive)")
    ap.add_argument("--fixtures", default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                                       "evidence", "fixtures.toml"))
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=0)
    a = ap.parse_args()
    p = Profile(a.profile, a.tree, a.fixtures)
    ad = TcpAdapter(p, a.host, a.port, sys.stdout)
    print(f"{p.name}: {len(p.devices)} devices, {len(p.expected_reads)} answered reads, "
          f"{len(p.traffic)} periodic telegrams; enh:{a.host}:{ad.port}", flush=True)
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        ad.stop()


if __name__ == "__main__":
    main()
