#!/usr/bin/env python3
"""Simulated installation for the vendor service tool: a closed eBUS loop that the tool connects
to as if to its own adapter.

    scripts/toolsim.py <profile.toml> --bind <address> --allow <address of the tool's PC>
                       [--port 63154] [--log FILE] [--state FILE] [--unknown nan|zero|silent]
                       [--unknown-mem zero|silent] [--no-echo] [--trace]
                       [--tree <release CSV tree>] [--no-cyclic]
                       [--step-port 63155]

The tool (docs/vendor-tool-simulator.md) reaches the simulator by TCP, its connection type
"Mobile": it connects to the host name `cocopc`, port 63154, and runs its adapter handshake.
The simulator stays silent until the request that switches the adapter to transparent mode,
answers it, then starts the bus and plays the adapter for the tool's send frames.

The simulator is a TCP server and nothing else: it never opens a serial port, so no adapter, and
no real bus, can be in its loop. It listens on one address (`--bind`, never a wildcard) and
accepts the tool's PC only (`--allow`); any other peer is refused and logged.

Behind the link the bus is simulated symbol by symbol, with the wire helpers of busim.py: a SYN
every 40 ms while nobody holds the bus, the echo of every byte the tool sends, and the slaves of
the bench profile. Each slave keeps a **state**, not a list of recorded answers:

- registers (16-bit, by number): `50 22` reads (single or grouped) and `09 02` reads answer
  from it; `50 23` and `09 03` writes change it, so a later read shows the written value;
- memory, by area and address: `50 00` reads (items `<n><area> <low>`, `06 <high>`) answer
  from it; `50 01` writes (groups `<n><area> <low> <values>`, `05 <high>`), which the boiler
  window sends master to master to the boiler's own master address (slave address - 5), change
  it and are acknowledged without answer data. The tool checks some EEPROM blocks of a boiler automat against a check byte
  (`EEPROM_BLOCKS`); where the state lacks that byte, it is computed from the block as the
  state holds it, so that the tool accepts the block.

With `--tree` (the CSV tree of a release), the bus also carries the cyclic telegrams of the
installation (`CYCLIC`): the boilers' status and load to the system manager, the manager's
status broadcast and heat demands, the room units' demands and the modules' `50 14`. Their bytes
are passive readings of evidence/fixtures.toml; the tool shows several windows from these
telegrams alone, without asking. The tool always goes first: a cyclic telegram takes a slot
after a SYN only when the tool is quiet (`ToolBus.tool_quiet`). `--no-cyclic` leaves them out.

The state is seeded from evidence/fixtures.toml, the readings of the circuits the profile gives
each device, then from bench/toolsim-readings.toml (recorded answers to what the tool asks that
no message defines), and can be changed from the console (`set`). What the tool asks and the state
does not hold is answered as `--unknown` (registers) and `--unknown-mem` (memory) say, and logged:
that is what the simulator is for. Any profile of bench/profiles/ can be run: with
`--unknown nan --unknown-mem silent` the tool is shown only bytes on record, and the log lists
everything it asked that no record holds.

Console commands (stdin): `mark <screen>` names the tool screen the next telegrams come from;
`set <slave> reg <number> <value>`; `set <slave> mem <area> <address> <hex bytes>`;
`unset <slave> reg <number>` and `unset <slave> mem <area> <address>` (remove a value the state
holds, so that a restore can bring back a register the tool wrote and the state did not hold);
`show <slave> reg <number>`; `save`; `quit` (saves as well). Numbers are decimal or 0x-prefixed.

Step markers (`--step-port`): a second TCP port, on the same address and for the same peers as
the tool's, takes lines `step <n> start <text>` and `step <n> end [<text>]` from the PC that runs
a batch of screens, and writes them into the log, so that scripts/toolsim_report.py can tell the
telegrams of each step. It takes nothing else: a marker never changes the simulated state.

The simulator proves what the tool sends and how it shows the bytes it is given, never that a
real device has a register. It never opens a real bus: no eBUS adapter is in the loop.
"""
import argparse
import json
import os
import socket
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import busim  # noqa: E402
from busim import ACK, BROADCAST, ESC, NAK, SYN, crc, part, unescape  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_PORT = 63154  # fixed in the tool, connection type "Mobile", with the host name cocopc
SYN_INTERVAL = 0.04
TOOL_QUIET = 0.15  # a cyclic telegram starts only when the tool has sent nothing for this long
OWNER_TIMEOUT = 0.3
AREAS = {1: "RAM", 2: "EEPROM", 3: "XRAM"}

# EEPROM blocks the tool checks before it shows them, by automat software (high byte of the
# software version in the identification): (first address, address of the check byte). From the
# automat's symbol table (WH11928, every software 11.xx): EEA_CONST_ANF / EEA_CONST_CRC,
# EEAEPKANF / EEAEPKCRC, EEAEPKANF2 / EEAEPKCRC2 (evidence/vendor-software-analysis.md).
EEPROM_BLOCKS = {0x11: [(0x02, 0x18), (0x1B, 0x51), (0x53, 0x89)]}

# Cyclic telegrams: (fixture circuit/message, circuit a device of the profile must have, period
# in s, first after the start in s). 05 07 every 20 s is recorded (evidence/heat-demand.md);
# the other periods are assumed, not measured.
CYCLIC = [
    ("ka/Boiler1Status", "bc1", 10, 1.0),
    ("ka/Boiler1Power", "bc1", 10, 1.5),
    ("ka/Boiler2Status", "bc2", 10, 3.0),
    ("ka/Boiler2Power", "bc2", 10, 3.5),
    ("ka/Status", "ka", 20, 2.0),
    ("bc1/PowerDemand", "bc1", 20, 4.0),
    ("bc2/PowerDemand", "bc2", 20, 6.0),
    ("fs1/PowerDemand", "fs1", 20, 8.0),
    ("fs2/PowerDemand", "fs2", 20, 10.0),
    ("fs3/PowerDemand", "fs3", 20, 12.0),
    ("em1/HcMode", "em1", 20, 14.0),
    ("em2/HcMode", "em2", 20, 16.0),
    ("em3/HcMode", "em3", 20, 18.0),
]


def eeprom_check(data):
    """The check byte the tool computes over an EEPROM block (read from its code; it matches the
    check bytes recorded at 0x51 on both boilers): shift left, fold an overflow back with 0x21,
    add each byte by XOR; the check byte is the complement."""
    c = 0
    for b in data:
        c <<= 1
        if c > 0xFF:
            c = (c - 0x100) ^ 0x21
        c ^= b
    return 0xFF - c


def wcrc(data):
    """Weishaupt checksum (docs/ebus-protocol.md, section 3) of the bytes that follow it."""
    if not data:
        return 0
    c = data[0]
    for b in data[1:]:
        for _ in range(8):
            c = ((c << 1) ^ 0x5C) & 0xFF if c & 0x80 else (c << 1) & 0xFF
        c ^= b
    return c


def hx(data):
    return bytes(data).hex(" ")


def num(text):
    return int(text, 0)


# ---------------------------------------------------------------------------------------------
# memory requests


def memory_items(items):
    """[(area, address, count)] of the items of a 50 00 request (after its checksum); None when
    the items do not parse."""
    out, high = [], 0
    if len(items) % 2:
        return None
    for code, low in zip(items[0::2], items[1::2], strict=False):
        if code == 0x06:
            high = low
            continue
        out.append((code & 0x0F, (high << 8) | low, (code >> 4) + 1))
    return out


def memory_writes(items):
    """[(area, address, [values])] of the groups of a 50 01 write (after its checksum); None when
    they do not parse. A group is `<count-1 in the high nibble | area> <low> <value> ...`, and
    `05 <high>` sets the high address byte (the reads' `06`), as the boiler window builds them
    (evidence/vendor-tool-write-comparison.md, the boiler section)."""
    out, high, i = [], 0, 0
    while i < len(items):
        code = items[i]
        if code == 0x05:
            if i + 1 >= len(items):
                return None
            high, i = items[i + 1], i + 2
            continue
        n = (code >> 4) + 1
        if i + 2 + n > len(items):
            return None
        out.append((code & 0x0F, (high << 8) | items[i + 1], list(items[i + 2:i + 2 + n])))
        i += 2 + n
    return out


def classify_read(master, slave):
    """Which service a recorded read was, 50 22 or 50 00 (the fixtures keep the data bytes only,
    and their reads are of these two services): ('reg', [regs]), ('mem', items) or None."""
    if len(master) >= 3 and master[0] == wcrc(master[1:]):
        body = master[1:]
        if len(body) % 2 == 0 and len(slave) == len(body):
            return "reg", [body[i] | body[i + 1] << 8 for i in range(0, len(body), 2)]
        items = memory_items(body)
        if items and len(slave) == 1 + sum(n for _, _, n in items):
            return "mem", items
    return None


# ---------------------------------------------------------------------------------------------
# devices


class SimDevice:
    def __init__(self, dev):
        self.dev = dev  # busim.Device: address, identification, explicit answers
        self.slave = dev.slave
        self.regs = {}
        self.mem = {}  # (area, address) -> byte
        self.seeded = {"reg": 0, "mem": 0}
        ident = dev.ident or []
        self.blocks = EEPROM_BLOCKS.get(ident[6], []) if len(ident) > 7 and ident[2] == 0xFA else []

    def mem_byte(self, area, addr, recorded_only=False):
        """(byte, how): the state's byte, a computed check byte, or None when unknown. With
        recorded_only, a check byte is computed only over a block the state holds whole."""
        if (area, addr) in self.mem:
            return self.mem[(area, addr)], "state"
        if area == 2:
            for first, at in self.blocks:
                if addr == at:
                    if recorded_only and any((2, a) not in self.mem for a in range(first, at)):
                        return None, "unknown"
                    return eeprom_check([self.mem.get((2, a), 0) for a in range(first, at)]), "check"
        return None, "unknown"

    def seed(self, readings):
        circuits = {src for _, src in self.dev.circuits}
        for r in sorted(readings, key=lambda r: str(r.get("date", ""))):
            if r.get("circuit") not in circuits or r.get("type", "read") != "read" or "error" in r:
                continue
            if self.dev.evidence and r.get("evidence") not in self.dev.evidence:
                continue
            if not r.get("slave"):
                continue
            master, slave = busim.hexbytes(r["master"]), busim.hexbytes(r["slave"])
            kind = classify_read(master, slave)
            if kind is None:
                continue
            if kind[0] == "reg":
                for i, reg in enumerate(kind[1]):
                    self.regs[reg] = slave[2 * i] | slave[2 * i + 1] << 8
                    self.seeded["reg"] += 1
            elif slave[0] == 0:  # a first byte other than 0 is an answer to discard
                pos = 1
                for area, addr, n in kind[1]:
                    for k in range(n):
                        self.mem[(area, (addr + k) & 0xFFFF)] = slave[pos + k]
                    pos += n
                    self.seeded["mem"] += n

    def seed_extra(self, readings):
        for r in readings:
            s = r["set"]
            if "reg" in s:
                reg, data = s["reg"]
                b = busim.hexbytes(data)
                self.regs[reg] = b[0] | b[1] << 8
                self.seeded["reg"] += 1
            if "mem" in s:
                area, addr, data = s["mem"]
                for k, v in enumerate(busim.hexbytes(data)):
                    self.mem[(area, (addr + k) & 0xFFFF)] = v
                self.seeded["mem"] += len(busim.hexbytes(data))

    def state(self):
        return {"regs": {str(k): v for k, v in sorted(self.regs.items())},
                "mem": {f"{a}:{addr:04x}": v for (a, addr), v in sorted(self.mem.items())}}

    def load_state(self, d):
        self.regs.update({int(k): v for k, v in d.get("regs", {}).items()})
        for k, v in d.get("mem", {}).items():
            a, _, addr = k.partition(":")
            self.mem[(int(a), int(addr, 16))] = v


# ---------------------------------------------------------------------------------------------
# the bus


class ToolBus:
    """The bus behind the tool's link. `write(bytes)` sends towards the tool."""

    def __init__(self, devices, log, unknown="nan", echo=True, unknown_mem="zero"):
        self.devices = devices
        self.log = log
        self.unknown = unknown
        self.unknown_mem = unknown_mem  # zero: unrecorded memory bytes answered 00; silent: no answer
        self.echo = echo
        self.lock = threading.Lock()  # the log
        self.turn = threading.Lock()  # one sender at a time: the SYN generator never cuts a telegram
        self.stopped = threading.Event()
        self.write = None
        self.marker = "-"
        self.owner = False
        self.last = 0.0
        self.sent = []
        self.phase = "idle"
        self.answer = None  # symbols of the last slave answer, for a repeat after a NAK
        self.repeated = False
        self.running = threading.Event()  # the bus runs (after the handshake, if any)
        # behind the handshake the tool talks to an active adapter, which may acknowledge the
        # slave's answer itself: then the tool's own ACK is optional
        self.adapter_acks = False
        self.trace = False
        self.answered = False
        self.cyclic = []  # [due (monotonic), period, wire symbols, label]
        self.rx_at = 0.0  # when the tool's last bytes arrived (monotonic)
        self.link_busy = lambda: False  # the link holds part of a frame of the tool

    # log -------------------------------------------------------------------------------------

    def note(self, text):
        line = f"{time.strftime('%Y-%m-%d %H:%M:%S')}.{int(time.time() * 1000) % 1000:03d} [{self.marker}] {text}"
        with self.lock:
            self.log.write(line + "\n")
            self.log.flush()

    def mark(self, screen):
        self.marker = screen or "-"
        self.note(f"--- screen: {self.marker}")

    def step(self, n, kind, text):
        """A step marker from the PC: start names the telegrams that follow, end closes them."""
        if kind == "start":
            self.marker = f"step {n}: {text}"
            self.note(f"--- step {n} start: {text}")
        else:
            self.note(f"--- step {n} end: {text}")
            self.marker = "-"

    # output ----------------------------------------------------------------------------------

    def _out(self, symbols):
        try:
            self.write(bytes(symbols))
        except (OSError, TypeError):
            pass

    def _put(self, symbols):
        """A slave sends: symbols at the bus speed."""
        for s in symbols:
            self._out([s])
            time.sleep(busim.BYTE_TIME)

    # from the tool ---------------------------------------------------------------------------

    def received(self, data):
        with self.turn:
            for s in data:
                self._symbol(s)

    def _release(self):
        self.owner = False
        self.sent = []
        self.phase = "idle"

    def _symbol(self, s):
        if self.echo:
            self._out([s])
        self.last = time.monotonic()
        if s == SYN:
            if self.phase == "master" and self.sent:
                self.note(f"tool: incomplete telegram {hx(self.sent)}")
            self._release()
            return
        self.owner = True
        if self.phase == "await_ack":
            if s == ACK:
                self.phase = "done"
            elif s == NAK and not self.repeated and self.answer:
                self.note("tool: NAK, answer repeated")
                self.repeated = True
                self._put(self.answer)
            else:
                self.phase = "done"
            return
        if self.phase == "done":
            if s not in (ACK, NAK):
                self.note(f"tool: byte {s:02x} after the end of a telegram")
            return
        self.phase = "master"
        self.sent.append(s)
        data = unescape(self.sent)
        if data is None:
            return
        if len(data) >= 5 and len(data) == 6 + data[4] and self.sent[-1] != ESC:
            self._telegram(data)

    def adapter_send(self, tel):
        """The adapter puts the tool's telegram (unescaped, without CRC) on the bus, then
        acknowledges the slave's answer and ends with a SYN."""
        with self.turn:
            self.owner = True
            self.last = time.monotonic()
            self.answered = False
            self._put(part(tel))
            self._telegram(list(tel) + [crc(tel)])
            if self.answered:
                self._out([ACK])
            self._out([SYN])
            self._release()

    def _telegram(self, data):
        self.answered = False
        qq, zz, pb, sb, nn = data[:5]
        payload, got = data[5:5 + nn], data[5 + nn]
        head = f"{qq:02x} {zz:02x} {pb:02x}{sb:02x} {nn:02x} {hx(payload)}".rstrip()
        target = self.devices.get(zz) or self.devices.get((zz + 5) & 0xFF)
        if got != crc(data[:5 + nn]):
            self.note(f"{head}  bad eBUS CRC {got:02x}")
            if zz != BROADCAST and target is not None:
                self._out([NAK])
                self.sent = []
                self.phase = "idle"
            else:
                self.phase = "done"
            return
        self.phase = "done"
        if zz == BROADCAST:
            self.note(f"{head}  broadcast")
            return
        dev = self.devices.get(zz)
        if dev is None and target is not None:
            # master to master: the slave's own master address (slave - 5); only the memory
            # write of a boiler window is simulated, acknowledged without answer data
            if (pb, sb) == (0x50, 0x01):
                text = self._mem_write(target, payload)
                if text.startswith("MEM WRITE"):
                    self._out([ACK])
                    self.note(f"{head}  ACK  {text}")
                else:
                    self.note(f"{head}  {text}: no ACK")
            else:
                self.note(f"{head}  master {zz:02x} of {target.slave:02x}: service not simulated, no ACK")
            return
        if dev is None:
            self.note(f"{head}  no device at {zz:02x}: no answer")
            return
        answer, text = self._answer(dev, pb, sb, payload)
        if answer is None:
            self.note(f"{head}  {text}: no answer")
            return
        self._out([ACK])
        self.answer = part([len(answer)] + answer)
        self.repeated = False
        self.note(f"{head}  / {len(answer):02x} {hx(answer)}  {text}".rstrip())
        self._put(self.answer)
        self.answered = True
        self.phase = "done" if self.adapter_acks else "await_ack"

    # the services ----------------------------------------------------------------------------

    def _reg(self, dev, reg):
        if reg in dev.regs:
            return dev.regs[reg], ""
        if self.unknown == "silent":
            return None, f"unknown register {reg} (0x{reg:04x})"
        value = 0x8000 if self.unknown == "nan" else 0
        return value, f"unknown register {reg} (0x{reg:04x}) answered {value:04x}"

    def _answer(self, dev, pb, sb, payload):
        """(answer data, log text); answer None for no answer."""
        key = tuple([pb, sb, len(payload)] + payload)
        if key in dev.dev.answers:
            return list(dev.dev.answers[key]), "profile answer"
        svc = (pb, sb)
        if svc == (0x50, 0x22) and len(payload) >= 3 and len(payload) % 2:
            regs = [payload[i] | payload[i + 1] << 8 for i in range(1, len(payload), 2)]
            notes = [f"read {','.join(str(r) for r in regs)}", self._check(payload)]
            out = []
            for reg in regs:
                v, n = self._reg(dev, reg)
                if v is None:
                    return None, "; ".join(x for x in notes + [n] if x)
                notes.append(n)
                out += [v & 0xFF, v >> 8]
            return out, "; ".join(x for x in notes if x)
        # 09 02: register lo, hi, then the byte count (2), as one byte (most tabs) or as a
        # 16-bit word (the History tab: `9b 0b 02 00`); the real room unit answers both alike.
        if svc == (0x09, 0x02) and (payload[2:] == [2] or payload[2:] == [2, 0]):
            reg = payload[0] | payload[1] << 8
            v, n = self._reg(dev, reg)
            text = "; ".join(x for x in (f"read {reg} (09 02)", n) if x)
            return (None if v is None else [v & 0xFF, v >> 8]), text
        if svc == (0x50, 0x23) and len(payload) >= 5 and (len(payload) - 1) % 4 == 0:
            reg, val = payload[-4] | payload[-3] << 8, payload[-2] | payload[-1] << 8
            old = dev.regs.get(reg)
            dev.regs[reg] = val
            text = f"WRITE {reg} (0x{reg:04x}) = {val} (0x{val:04x}), was {'-' if old is None else f'{old:04x}'}"
            if len(payload) > 5:
                text += f"; {len(payload) // 4} pairs, the last taken"
            return [], "; ".join(x for x in (text, self._check(payload)) if x)
        if svc == (0x09, 0x03) and len(payload) == 4:
            reg, val = payload[0] | payload[1] << 8, payload[2] | payload[3] << 8
            old = dev.regs.get(reg)
            dev.regs[reg] = val
            return [], f"WRITE {reg} (0x{reg:04x}) = {val} (0x{val:04x}) (09 03), was {'-' if old is None else f'{old:04x}'}"
        if svc == (0x50, 0x00) and len(payload) >= 3:
            items = memory_items(payload[1:])
            if items is None:
                return None, f"memory request does not parse; {self._check(payload)}"
            out, notes, missing, checks = [0], [self._check(payload)], [], []
            for area, addr, n in items:
                notes.append(f"{AREAS.get(area, f'area {area}')} 0x{addr:04x}+{n}")
                for k in range(n):
                    a = (addr + k) & 0xFFFF
                    b, how = dev.mem_byte(area, a, self.unknown_mem == "silent")
                    if how == "unknown":
                        missing.append(f"{area}:{a:04x}")
                    elif how == "check":
                        checks.append(f"{area}:{a:04x}={b:02x}")
                    out.append(b or 0)
            if missing and self.unknown_mem == "silent":
                notes.append(f"unknown bytes, not answered: {' '.join(missing)}")
                return None, "; ".join(x for x in notes if x)
            if missing:
                notes.append(f"unknown bytes answered 00: {' '.join(missing)}")
            if checks:
                notes.append(f"check byte computed: {' '.join(checks)}")
            return out, "; ".join(x for x in notes if x)
        if svc == (0x07, 0x04) and dev.dev.ident:
            return list(dev.dev.ident), "identification"
        return None, f"service {pb:02x} {sb:02x} not simulated"

    def _mem_write(self, dev, payload):
        """Apply a 50 01 memory write to the state; the log text, `MEM WRITE ...` when done."""
        if not payload or payload[0] != wcrc(payload[1:]):
            return f"memory write refused: {self._check(payload) or 'empty'}"
        groups = memory_writes(payload[1:])
        if groups is None:
            return "memory write does not parse"
        done = []
        for area, addr, values in groups:
            for k, v in enumerate(values):
                a = (addr + k) & 0xFFFF
                old = dev.mem.get((area, a))
                dev.mem[(area, a)] = v
                done.append(f"{area}:{a:04x}={v:02x} (was {'-' if old is None else f'{old:02x}'})")
        return "MEM WRITE " + " ".join(done)

    @staticmethod
    def _check(payload):
        want = wcrc(payload[1:])
        return "" if payload[0] == want else f"Weishaupt checksum {payload[0]:02x}, expected {want:02x}"

    # SYN generator ---------------------------------------------------------------------------

    def run_syn(self):
        while not self.stopped.is_set():
            time.sleep(SYN_INTERVAL)
            if not self.running.is_set():
                continue
            with self.turn:
                idle = time.monotonic() - self.last
                if self.owner and idle < (SYN_INTERVAL if self.phase == "done" else OWNER_TIMEOUT):
                    continue
                if self.owner and self.phase not in ("done", "idle"):
                    self.note(f"tool stalled in {self.phase}: bus released; held {hx(self.sent) or 'nothing'}")
                self._release()
                self._out([SYN])
                self._cyclic_slot()

    def tool_quiet(self, now):
        """True when a cyclic telegram may start: the tool holds no transaction, has sent nothing
        for TOOL_QUIET and has no frame half received. The tool (master ff) always goes first."""
        return (not self.owner and self.phase in ("idle", "done") and not self.link_busy()
                and now - self.rx_at >= TOOL_QUIET and now - self.last >= SYN_INTERVAL)

    def _cyclic_slot(self):
        """Called right after a SYN, with the bus held: sends at most one due cyclic telegram,
        then a SYN. A telegram that cannot go now stays due for a later slot."""
        now = time.monotonic()
        due = [t for t in self.cyclic if now >= t[0]]
        if not due or not self.tool_quiet(now):
            return
        t = min(due, key=lambda t: t[0])
        t[0] = now + t[1]
        self._put(t[2])
        self._out([SYN])
        self.last = time.monotonic()
        self.note(f"cyclic {t[3]}")

    def start_cyclic(self, traffic):
        """traffic: (period, first, wire symbols, label) as busim.Profile builds it."""
        now = time.monotonic()
        self.cyclic = [[now + first, every, sym, label] for every, first, sym, label in traffic]


# ---------------------------------------------------------------------------------------------
# the link


def sum16(data):
    """The 16-bit sum the tool appends to its adapter frames, high byte first."""
    t = sum(data)
    return [(t >> 8) & 0xFF, t & 0xFF]


class ActiveLink:
    """Connection type "Mobile": the tool talks to an active adapter.

    Before transparent mode it sends ten-byte requests `0d 00 00 <command> ...` with a 16-bit sum
    or a CRC-32 appended; the simulator stays silent until the switch (command 20), answers it
    with the frame the tool waits for, and starts the bus. In transparent mode the tool sends
    each telegram as a frame too, read from its code: `0d 00 00 40 00 00`, the telegram without
    escaping and without CRC, the 16-bit sum. The simulator plays the adapter: it puts the
    telegram on the simulated bus (its wire form comes back to the tool), lets the slave answer,
    and acknowledges the answer and sends the SYN itself. Bytes outside a frame are taken as raw
    bus symbols. Every answer here is the simulator's own, not a real adapter's."""

    SWITCH, SEND = 0x20, 0x40
    REPLY = bytes.fromhex("55000d0300fa00000000")
    HEAD = b"\x0d\x00\x00"

    def __init__(self, bus):
        self.bus = bus
        self.buf = b""
        bus.adapter_acks = True
        bus.running.clear()
        bus.link_busy = lambda: bool(self.buf)

    def received(self, data):
        self.bus.rx_at = time.monotonic()
        if self.bus.trace:
            self.bus.note(f"rx {hx(data)}")
        self.buf += data
        while self.buf:
            if not self.buf.startswith(self.HEAD[:len(self.buf)]):
                i = self.buf.find(self.HEAD)
                raw, self.buf = (self.buf, b"") if i < 0 else (self.buf[:i], self.buf[i:])
                if self.bus.running.is_set():
                    self.bus.received(raw)
                else:
                    self.bus.note(f"before transparent mode, ignored: {hx(raw)}")
                continue
            if len(self.buf) < 10:
                return
            cmd = self.buf[3]
            if cmd == self.SEND and self.bus.running.is_set():
                used = self._send()
                if used is None:
                    return
                self.buf = self.buf[used:]
                continue
            self.bus.note(f"adapter request {hx(self.buf[:16])}")
            if cmd == self.SWITCH:
                self.bus.write(self.REPLY)
                if not self.bus.running.is_set():
                    self.bus.note("transparent mode: the bus starts")
                    self.bus.running.set()
                self.buf = b""
                return
            nxt = self.buf.find(self.HEAD, 10)
            self.buf = b"" if nxt < 0 else self.buf[nxt:]

    def _send(self):
        """Bytes used by a send frame at the start of the buffer; None to wait for more."""
        b = self.buf
        for with_qq in (True, False):
            body = 6 + (5 if with_qq else 4)
            if len(b) < body:
                return None
            total = body + b[body - 1] + 2
            if len(b) < total:
                if with_qq:
                    continue
                return None if len(b) < 64 else self._drop()
            frame = list(b[:total])
            if sum16(frame[:-2]) == frame[-2:]:
                tel = frame[6:-2] if with_qq else [0xFF] + frame[6:-2]
                if not with_qq:
                    self.bus.note("send frame without a source address: ff assumed")
                self.bus.adapter_send(tel)
                return total
        return self._drop() if len(b) >= 64 else None

    def _drop(self):
        self.bus.note(f"send frame not understood: {hx(self.buf[:32])}")
        nxt = self.buf.find(self.HEAD, 1)
        return len(self.buf) if nxt < 0 else nxt


WILDCARDS = {"", "0.0.0.0", "::", "*"}


def serve_tcp(bus, host, port, allow):
    """Accepts the tool from the addresses in `allow` only; one connection at a time."""
    if host in WILDCARDS:
        raise SystemExit("--bind: one address of this machine, never all interfaces")
    if not allow:
        raise SystemExit("--allow: the address of the tool's PC is required")
    with socket.create_server((host, port)) as server:
        server.settimeout(0.2)
        bus.note(f"listening on {host}:{port}, accepting {', '.join(sorted(allow))} only")
        while not bus.stopped.is_set():
            try:
                conn, peer = server.accept()
            except socket.timeout:
                continue
            if peer[0] not in allow:
                bus.note(f"REFUSED a connection from {peer[0]} (not in --allow)")
                conn.close()
                continue
            conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            bus.note(f"tool connected from {peer[0]}")
            bus.write = conn.sendall
            bus._release()
            link = ActiveLink(bus)
            try:
                while True:
                    data = conn.recv(256)
                    if not data:
                        break
                    link.received(data)
            except OSError:
                pass
            bus.running.clear()
            bus.write = None
            bus.note("tool disconnected")
            conn.close()


STEP_LINE = 200  # the longest marker line taken


def parse_step(line):
    """`step <n> start [<text>]` / `step <n> end [<text>]` -> (n, kind, text); anything else None."""
    if len(line) > STEP_LINE or any(ord(c) < 0x20 or c in "[]" for c in line):
        return None
    words = line.split(None, 3)
    if len(words) < 3 or words[0].lower() != "step" or not words[1].isdigit():
        return None
    kind = words[2].lower()
    text = words[3].strip() if len(words) > 3 else ""
    if kind not in ("start", "end"):
        return None
    if kind == "start" and not text:
        text = f"step {words[1]}"  # a start without a name keeps its number as its name
    return int(words[1]), kind, text


def serve_steps(bus, host, port, allow):
    """Step markers: same address and peers as the tool; marker lines only, never a state change."""
    if host in WILDCARDS:
        raise SystemExit("--bind: one address of this machine, never all interfaces")
    with socket.create_server((host, port)) as server:
        server.settimeout(0.2)
        bus.note(f"step markers on {host}:{port}, accepting {', '.join(sorted(allow))} only")
        while not bus.stopped.is_set():
            try:
                conn, peer = server.accept()
            except socket.timeout:
                continue
            if peer[0] not in allow:
                bus.note(f"REFUSED a step-marker connection from {peer[0]} (not in --allow)")
                conn.close()
                continue
            threading.Thread(target=_steps_from, args=(bus, conn), daemon=True).start()


def _steps_from(bus, conn):
    buf = b""
    with conn:
        conn.settimeout(600)
        try:
            while True:
                data = conn.recv(512)
                if not data:
                    break
                buf += data
                while b"\n" in buf:
                    raw, buf = buf.split(b"\n", 1)
                    line = raw.decode("utf-8", "replace").strip()
                    if not line:
                        continue
                    m = parse_step(line)
                    if m:
                        bus.step(*m)
                        conn.sendall(b"ok\n")
                    else:
                        bus.note(f"step marker ignored: {line[:60]!r}")
                        conn.sendall(b"?\n")
                if len(buf) > STEP_LINE:
                    buf = b""
        except OSError:
            pass


# ---------------------------------------------------------------------------------------------


TOOL_READINGS = os.path.join(ROOT, "bench", "toolsim-readings.toml")


def tool_readings(path=TOOL_READINGS):
    """The readings of bench/toolsim-readings.toml: what the tool asks for that no message
    defines, as recorded (that file says how)."""
    import tomllib
    if not path or not os.path.exists(path):
        return []
    with open(path, "rb") as f:
        return tomllib.load(f).get("reading", [])


def build(profile_path, fixtures_path, extra_path=TOOL_READINGS):
    profile = busim.Profile(profile_path)
    readings = busim.fixture_readings(fixtures_path)
    extra = tool_readings(extra_path)
    devices = {}
    for d in profile.devices.values():
        sd = SimDevice(d)
        sd.seed(readings)
        sd.seed_extra(r for r in extra if int(r["device"], 16) == d.slave
                      and busim.hexbytes(r["ident"])[1:] == list(d.ident or []))
        devices[d.slave] = sd
    return profile, devices


def cyclic_traffic(profile_path, tree, fixtures_path):
    """The cyclic telegrams of CYCLIC whose circuits the profile has, with the bytes of the
    fixtures and the IDs of the release in `tree`. A separate busim profile builds them, so that
    the devices' state stays the only source of the answers to the tool."""
    p = busim.Profile(profile_path)
    have = {src for d in p.devices.values() for _, src in d.circuits}
    spec = [{"fixture": f, "every": every, "first": first} for f, need, every, first in CYCLIC if need in have]
    # the profile's own passive telegrams, recorded on its installation (a status broadcast,
    # a room unit's demand, another master's scan), unless CYCLIC already sends the same message;
    # its scan cycles are ebusd's, not the installation's, and stay out
    known = {t["fixture"] for t in spec}
    spec += [t for t in p.traffic_spec if "telegram" in t or t.get("fixture") not in known | {None}]
    p.traffic_spec = spec
    p.bind(tree, fixtures_path)
    return p.traffic


CONSOLE_HELP = ("mark <screen> | set <slave> reg <n> <value> | set <slave> mem <area> <addr> <hex> | "
                "unset <slave> reg <n> | unset <slave> mem <area> <addr> | show <slave> reg <n> | save | quit")


def console_command(bus, devices, words):
    """Run one console command (not save or quit); return the text to print, or None."""
    cmd = words[0].lower()
    if cmd == "mark":
        bus.mark(" ".join(words[1:]))
    elif cmd in ("set", "unset") and words[2] == "reg":
        dev = devices[int(words[1], 16)]
        reg = num(words[3])
        if cmd == "set":
            val = num(words[4]) & 0xFFFF
            dev.regs[reg] = val
            bus.note(f"console: {dev.slave:02x} register {reg} = {val:04x}")
        else:
            old = dev.regs.pop(reg, None)
            bus.note(f"console: {dev.slave:02x} register {reg} removed, was {'-' if old is None else f'{old:04x}'}")
    elif cmd == "set" and words[2] == "mem":
        dev = devices[int(words[1], 16)]
        area, addr = num(words[3]), num(words[4])
        data = bytes.fromhex("".join(words[5:]))
        for k, b in enumerate(data):
            dev.mem[(area, (addr + k) & 0xFFFF)] = b
        bus.note(f"console: {dev.slave:02x} {AREAS.get(area, area)} 0x{addr:04x} = {data.hex(' ')}")
    elif cmd == "unset" and words[2] == "mem":
        dev = devices[int(words[1], 16)]
        area, addr = num(words[3]), num(words[4])
        old = dev.mem.pop((area, addr & 0xFFFF), None)
        bus.note(f"console: {dev.slave:02x} {AREAS.get(area, area)} 0x{addr:04x} removed, "
                 f"was {'-' if old is None else f'{old:02x}'}")
    elif cmd == "show":
        dev = devices[int(words[1], 16)]
        reg = num(words[3])
        v = dev.regs.get(reg)
        return f"{dev.slave:02x} register {reg}: {'-' if v is None else f'{v} (0x{v:04x})'}"
    else:
        return CONSOLE_HELP
    return None


def console(bus, devices, state_path):
    for line in sys.stdin:
        words = line.split()
        if not words:
            continue
        cmd = words[0].lower()
        if cmd in ("quit", "exit"):
            break
        try:
            if cmd == "save":
                save(devices, state_path, bus)
                continue
            text = console_command(bus, devices, words)
            if text:
                print(text, flush=True)
        except (IndexError, KeyError, ValueError) as e:
            print(f"? {e}", flush=True)
    save(devices, state_path, bus)
    bus.stopped.set()
    os._exit(0)


def save(devices, path, bus):
    if not path:
        return
    with open(path, "w") as f:
        json.dump({f"{a:02x}": d.state() for a, d in sorted(devices.items())}, f, indent=1)
    bus.note(f"state saved to {path}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("profile")
    ap.add_argument("--fixtures", default=os.path.join(ROOT, "evidence", "fixtures.toml"))
    ap.add_argument("--bind", required=True,
                    help="the address of this machine the tool's PC reaches (LAN or tailnet address, or 127.0.0.1); never a wildcard")
    ap.add_argument("--allow", required=True, action="append",
                    help="the address of the tool's PC; every other peer is refused (repeat for more)")
    ap.add_argument("--port", type=int, default=DEFAULT_PORT, help=f"default {DEFAULT_PORT}, fixed in the tool")
    ap.add_argument("--unknown", choices=("nan", "zero", "silent"), default="nan",
                    help="a register the state does not hold: 0x8000, 0, or no answer")
    ap.add_argument("--unknown-mem", choices=("zero", "silent"), default="zero",
                    help="memory bytes no record holds: answered 00 (default), or the request not answered "
                         "(a profile run: nothing shown that is not on record)")
    ap.add_argument("--no-echo", action="store_true", help="do not echo the tool's bytes")
    ap.add_argument("--trace", action="store_true", help="log every chunk received from the tool, before parsing")
    ap.add_argument("--log", help="append the log to this file too")
    ap.add_argument("--state", help="JSON file: loaded at start if present, saved at quit and on `save`")
    ap.add_argument("--tree", help="CSV tree of a release (an unpacked archive): adds the cyclic telegrams")
    ap.add_argument("--no-cyclic", action="store_true", help="no cyclic telegrams, even with --tree")
    ap.add_argument("--step-port", type=int,
                    help=f"also take step markers on this port (e.g. {DEFAULT_PORT + 1}), same address and peers")
    a = ap.parse_args()

    profile, devices = build(a.profile, a.fixtures)
    if a.state and os.path.exists(a.state):
        with open(a.state) as f:
            for k, d in json.load(f).items():
                if int(k, 16) in devices:
                    devices[int(k, 16)].load_state(d)

    class Tee:
        def __init__(self, path):
            self.f = open(path, "a") if path else None

        def write(self, text):
            sys.stdout.write(text)
            if self.f:
                self.f.write(text)

        def flush(self):
            sys.stdout.flush()
            if self.f:
                self.f.flush()

    bus = ToolBus(devices, Tee(a.log), a.unknown, not a.no_echo, a.unknown_mem)
    bus.trace = a.trace
    bus.note(f"profile {profile.name}: " + ", ".join(
        f"{s:02x} ({d.seeded['reg']} reg, {d.seeded['mem']} mem)" for s, d in sorted(devices.items())))
    if a.tree and not a.no_cyclic:
        traffic = cyclic_traffic(a.profile, a.tree, a.fixtures)
        bus.start_cyclic(traffic)
        bus.note(f"{len(traffic)} cyclic telegrams: " + ", ".join(t[3] for t in traffic))
    else:
        bus.note("no cyclic telegrams" + (" (--no-cyclic)" if a.no_cyclic else " (no --tree)"))
    threading.Thread(target=bus.run_syn, daemon=True).start()
    threading.Thread(target=console, args=(bus, devices, a.state), daemon=True).start()
    if a.step_port:
        threading.Thread(target=serve_steps, args=(bus, a.bind, a.step_port, set(a.allow)),
                         daemon=True).start()
    try:
        serve_tcp(bus, a.bind, a.port, set(a.allow))
    except KeyboardInterrupt:
        save(devices, a.state, bus)


if __name__ == "__main__":
    main()
