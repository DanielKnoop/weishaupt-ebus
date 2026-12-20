"""Simulator for the vendor service tool (scripts/toolsim.py), driven by a scripted client that
sends what the tool sends, as read from its code (docs/vendor-tool-simulator.md)."""
import io
import os
import re
import socket
import sys
import threading
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import busim  # noqa: E402
import toolsim  # noqa: E402

PROFILE = os.path.join(ROOT, "bench", "profiles", "two-wtc-gb-manager-two-em.toml")
FIXTURES = os.path.join(ROOT, "evidence", "fixtures.toml")
TREE = os.environ.get("BENCH_TREE")  # a release CSV tree, as for tests/test_bench.py


def with_wcrc(body):
    return [toolsim.wcrc(body)] + body


class Checksums(unittest.TestCase):
    def test_weishaupt_checksum_examples(self):
        # docs/ebus-protocol.md, section 3
        self.assertEqual(toolsim.wcrc([0x25, 0x00]), 0x4C)
        self.assertEqual(toolsim.wcrc([0x25, 0x00, 0x02, 0x00]), 0xCC)
        self.assertEqual(toolsim.wcrc([0x0C, 0x00, 0x0D, 0x00]), 0x48)
        self.assertEqual(toolsim.wcrc([0x06, 0x01, 0xF2, 0xD8]), 0xE8)

    def test_memory_items(self):
        self.assertEqual(toolsim.memory_items([0x06, 0x01, 0xF2, 0xD8, 0x32, 0xE8]),
                         [(2, 0x01D8, 16), (2, 0x01E8, 4)])
        self.assertEqual(toolsim.memory_items([0x11, 0x62, 0x01, 0x68]), [(1, 0x62, 2), (1, 0x68, 1)])

    def test_memory_writes(self):
        self.assertEqual(toolsim.memory_writes([0x02, 0x45, 0x64]), [(2, 0x45, [0x64])])
        self.assertEqual(toolsim.memory_writes([0x12, 0x3E, 0x2D, 0x5A, 0x05, 0x01, 0x01, 0xD0, 0x2D]),
                         [(2, 0x3E, [0x2D, 0x5A]), (1, 0x1D0, [0x2D])])
        self.assertIsNone(toolsim.memory_writes([0x12, 0x3E, 0x2D]))  # one value short

    def test_classify_read(self):
        self.assertEqual(toolsim.classify_read([0x4C, 0x25, 0x00], [0x01, 0x00]), ("reg", [0x25]))
        kind = toolsim.classify_read([0xE8, 0x06, 0x01, 0xF2, 0xD8], [0] * 17)
        self.assertEqual(kind, ("mem", [(2, 0x01D8, 16)]))


class Tool:
    """The tool's side of the link, connection type "Mobile": the handshake, then each telegram in
    a send frame to the adapter."""

    def __init__(self, port):
        self.s = socket.create_connection(("127.0.0.1", port), timeout=2)
        self.buf = b""

    def read_until(self, pred, timeout=2.0):
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            if pred(self.buf):
                return True
            try:
                self.buf += self.s.recv(256)
            except socket.timeout:
                pass
        return pred(self.buf)

    def handshake(self):
        version = bytes.fromhex("0d0000010 0fa01990000".replace(" ", ""))
        self.s.sendall(version + bytes([0, 0]))  # no answer: the tool retries, then switches
        self.s.sendall(bytes.fromhex("0d0000200 0fa000513ea".replace(" ", "")) + b"\x50\x20\x01\x00\x00\x00\x00")
        return self.read_until(lambda b: b"\x55\x00\x0d\x03" in b and b"\xaa" in b)

    def transact(self, qq, zz, pb, sb, data):
        """Sends a telegram, returns the answer data (None for no answer), acknowledges it."""
        self.read_until(lambda b: b.endswith(b"\xaa"))
        self.buf = b""
        tel = [qq, zz, pb, sb, len(data)] + data
        frame = [0x0D, 0x00, 0x00, 0x40, 0x00, 0x00] + tel
        self.s.sendall(bytes(frame + toolsim.sum16(frame)))
        # the master part as on the bus (SYNs may come before it), then ACK, NN, data, CRC
        part = bytes(busim.part(tel))

        def after_echo(b):
            i = b.find(part)
            return None if i < 0 else self._answer(b[i + len(part):])

        if not self.read_until(lambda b: after_echo(b) is not None, 1.0):
            return None
        return after_echo(self.buf)

    def send_master(self, qq, zz, pb, sb, data):
        """Sends a master-to-master telegram; True when the target acknowledges it."""
        self.read_until(lambda b: b.endswith(b"\xaa"))
        self.buf = b""
        tel = [qq, zz, pb, sb, len(data)] + data
        frame = [0x0D, 0x00, 0x00, 0x40, 0x00, 0x00] + tel
        self.s.sendall(bytes(frame + toolsim.sum16(frame)))
        part = bytes(busim.part(tel))

        def ack(b):
            i = b.find(part)
            return None if i < 0 or len(b) <= i + len(part) else b[i + len(part)] == busim.ACK

        self.read_until(lambda b: ack(b) is not None, 1.0)
        return bool(ack(self.buf))

    @staticmethod
    def _answer(symbols):
        if not symbols or symbols[0] != busim.ACK:
            return None
        body = busim.unescape(list(symbols[1:]))
        if body is None or not body or len(body) < body[0] + 2:
            return None
        nn = body[0]
        if busim.crc(body[:1 + nn]) != body[1 + nn]:
            return None
        return body[1:1 + nn]

    def close(self):
        self.s.close()


class Session:
    @classmethod
    def setUpClass(cls):
        profile, devices = toolsim.build(PROFILE, FIXTURES)
        cls.devices = devices
        cls.log = io.StringIO()
        cls.bus = toolsim.ToolBus(devices, cls.log)
        srv = socket.create_server(("127.0.0.1", 0))
        cls.port = srv.getsockname()[1]
        srv.close()
        threading.Thread(target=cls.bus.run_syn, daemon=True).start()
        threading.Thread(target=toolsim.serve_tcp, args=(cls.bus, "127.0.0.1", cls.port, {"127.0.0.1"}),
                         daemon=True).start()
        time.sleep(0.2)
        cls.tool = Tool(cls.port)
        assert cls.tool.handshake(), "no transparent mode"

    @classmethod
    def tearDownClass(cls):
        cls.tool.close()
        cls.bus.stopped.set()

    def test_1_register_read_from_the_fixtures(self):
        # BlockingTime of the system manager, 0x0025, recorded as 1
        self.assertEqual(self.tool.transact(0xFF, 0x15, 0x50, 0x22, with_wcrc([0x25, 0x00])), [0x01, 0x00])

    def test_2_write_then_read_back(self):
        self.assertEqual(self.tool.transact(0xFF, 0x15, 0x50, 0x23, with_wcrc([0x25, 0x00, 0x03, 0x00])), [])
        self.assertEqual(self.tool.transact(0xFF, 0x15, 0x50, 0x22, with_wcrc([0x25, 0x00])), [0x03, 0x00])
        self.assertEqual(self.tool.transact(0xFF, 0x15, 0x09, 0x02, [0x25, 0x00, 0x02]), [0x03, 0x00])
        # the History tab gives the byte count as a word: 09 02 <lo> <hi> 02 00
        self.assertEqual(self.tool.transact(0xFF, 0x15, 0x09, 0x02, [0x25, 0x00, 0x02, 0x00]), [0x03, 0x00])
        self.assertEqual(self.tool.transact(0xFF, 0x15, 0x09, 0x03, [0x25, 0x00, 0x01, 0x00]), [])
        self.assertEqual(self.tool.transact(0xFF, 0x15, 0x50, 0x22, with_wcrc([0x25, 0x00])), [0x01, 0x00])

    def test_3_unknown_register_is_no_value_and_logged(self):
        self.assertEqual(self.tool.transact(0xFF, 0x15, 0x50, 0x22, with_wcrc([0xFE, 0x7F])), [0x00, 0x80])
        self.assertIn("unknown register 32766", self.log.getvalue())

    def test_4_memory_read(self):
        dev = self.devices[0x08]
        (area, addr), value = next(iter(sorted(dev.mem.items())))
        items = ([0x06, addr >> 8] if addr >> 8 else []) + [area, addr & 0xFF]
        self.assertEqual(self.tool.transact(0xFF, 0x08, 0x50, 0x00, with_wcrc(items)), [0x00, value])

    def test_5_identification_and_absent_slave(self):
        self.assertEqual(self.tool.transact(0xFF, 0x15, 0x07, 0x04, []),
                         busim.hexbytes("50 57 01 00 41 20 66 18 ff 01"))
        self.assertIsNone(self.tool.transact(0xFF, 0x26, 0x07, 0x04, []))
        self.assertIn("no device at 26", self.log.getvalue())

    def test_8_manufacturer_reads_pass_the_tool_check(self):
        # the two requests of the boiler window's Manufacturer tab, as the tool sent them
        a = self.tool.transact(0xFF, 0x08, 0x50, 0x00, busim.hexbytes("09 a2 0e 02 2d"))
        b = self.tool.transact(0xFF, 0x08, 0x50, 0x00, busim.hexbytes("8a 02 25 02 2e"))
        self.assertEqual(len(a), 1 + 11 + 1)
        self.assertEqual(len(b), 1 + 2)
        self.assertEqual(a[0], 0)
        self.assertEqual(b[0], 0)
        # 0x0e..0x18: the last byte is the check byte of the block 0x02..0x17, which the tool
        # recomputes; the bytes the tool did not read stay 0 in its copy, as in the state
        block = [0] * (0x0E - 0x02) + a[1:11]
        self.assertEqual(a[11], toolsim.eeprom_check(block))
        self.assertIn("check byte computed: 2:0018", self.log.getvalue())

    def test_9_boiler_memory_write_to_its_master_address(self):
        # the boiler window writes EEPROM 0x45 = 0x64 with 50 01, master to master, to 03 (the
        # master address of the automat at 08): acknowledged, kept, read back with 50 00
        dev = self.devices[0x08]
        old = dev.mem.get((2, 0x45))
        try:
            self.assertTrue(self.tool.send_master(0xFF, 0x03, 0x50, 0x01, with_wcrc([0x02, 0x45, 0x64])))
            self.assertEqual(dev.mem[(2, 0x45)], 0x64)
            self.assertIn("MEM WRITE 2:0045=64", self.log.getvalue())
            self.assertEqual(self.tool.transact(0xFF, 0x08, 0x50, 0x00, with_wcrc([0x02, 0x45])), [0x00, 0x64])
            # two groups, the second above 0xff: EEPROM 0x3e and RAM 0x1d0 (`05 01` sets the high byte)
            self.assertTrue(self.tool.send_master(0xFF, 0x03, 0x50, 0x01,
                                                  with_wcrc([0x02, 0x3E, 0x2D, 0x05, 0x01, 0x01, 0xD0, 0x2D])))
            self.assertEqual((dev.mem[(2, 0x3E)], dev.mem[(1, 0x1D0)]), (0x2D, 0x2D))
            # a wrong check byte: not acknowledged, nothing kept
            self.assertFalse(self.tool.send_master(0xFF, 0x03, 0x50, 0x01, [0x00, 0x02, 0x45, 0x01]))
            self.assertEqual(dev.mem[(2, 0x45)], 0x64)
            self.assertIn("memory write refused", self.log.getvalue())
        finally:
            for key in ((2, 0x45), (2, 0x3E), (1, 0x1D0)):
                dev.mem.pop(key, None)
            if old is not None:
                dev.mem[(2, 0x45)] = old

    def test_6_marker_in_the_log(self):
        self.bus.mark("Boiler 1 / Info")
        self.tool.transact(0xFF, 0x08, 0x07, 0x04, [])
        last = self.log.getvalue().strip().splitlines()[-1]
        self.assertIn("[Boiler 1 / Info]", last)


class ToolReadings(unittest.TestCase):
    """bench/toolsim-readings.toml: every reading is in its record, and reaches the state."""

    def paragraphs(self, name):
        with open(os.path.join(ROOT, "evidence", name + ".md"), encoding="utf-8") as f:
            text = f.read()
        return [re.sub(r"\s+", " ", re.sub(r"[`|]", " ", p)) for p in re.split(r"\n\s*\n|\n(?=\|)", text)]

    def test_readings_are_in_their_records(self):
        import fixtures
        rs = toolsim.tool_readings()
        self.assertTrue(rs)
        for r in rs:
            paras = self.paragraphs(r["evidence"])
            whole = " ".join(paras)
            self.assertIn(r["date"], whole, r)
            self.assertTrue(any(fixtures.holds(p, r["request"]) and fixtures.holds(p, r["answer"])
                                for p in paras), r)
            self.assertEqual(len(busim.hexbytes(r["ident"])), 11, r)  # the device read, by its 07 04 answer
            data = r["set"].get("reg", r["set"].get("mem"))[-1]
            self.assertTrue(fixtures.holds(r["answer"], data), r)

    def test_readings_reach_the_state(self):
        _, devices = toolsim.build(PROFILE, FIXTURES)
        self.assertEqual(devices[0x08].regs[1], 0)
        self.assertEqual(devices[0x18].regs[1], 0)
        self.assertEqual((devices[0x08].mem[(2, 0x305)], devices[0x08].mem[(2, 0x306)]), (0x4D, 0x27))
        self.assertEqual((devices[0x18].mem[(2, 0x305)], devices[0x18].mem[(2, 0x306)]), (0x4C, 0xCA))
        self.assertEqual(devices[0xF6].regs[3], 80)


class EepromCheck(unittest.TestCase):
    def test_check_byte_of_recorded_blocks(self):
        # the tool's check, over the recorded bytes 0x1b..0x50, gives the recorded byte at 0x51
        _, devices = toolsim.build(PROFILE, FIXTURES)
        for slave in (0x08, 0x18):
            mem = devices[slave].mem
            block = [mem[(2, a)] for a in range(0x1B, 0x51)]
            self.assertEqual(toolsim.eeprom_check(block), mem[(2, 0x51)])
            self.assertEqual(devices[slave].mem_byte(2, 0x51), (mem[(2, 0x51)], "state"))
            self.assertEqual(devices[slave].mem_byte(2, 0x18)[1], "check")
            self.assertEqual(devices[0x15].mem_byte(2, 0x18), (None, "unknown"))


class ProfileRuns(unittest.TestCase):
    """Any bench profile runs in the simulator; with --unknown-mem silent, only recorded bytes
    reach the tool."""

    def test_every_profile_builds(self):
        for name in sorted(os.listdir(os.path.join(ROOT, "bench", "profiles"))):
            if not name.endswith(".toml"):
                continue
            with self.subTest(name):
                _, devices = toolsim.build(os.path.join(ROOT, "bench", "profiles", name), FIXTURES)
                self.assertTrue(devices)
                self.assertTrue(all(d.dev.ident for d in devices.values()))

    def test_tool_readings_stay_with_the_device_read(self):
        # the boilers' register 1 is on record for the installation it was read on, not for a
        # WTC 45-A at the same address
        _, ours = toolsim.build(PROFILE, FIXTURES)
        self.assertIn(1, ours[0x08].regs)
        _, other = toolsim.build(os.path.join(ROOT, "bench", "profiles", "wtc45a-1200-fs.toml"), FIXTURES)
        self.assertNotIn(1, other[0x08].regs)
        self.assertNotIn(3, other[0xF6].regs)
        self.assertEqual(other[0x08].mem, {})

    def test_unrecorded_memory_not_answered(self):
        _, devices = toolsim.build(PROFILE, FIXTURES)
        bus = toolsim.ToolBus(devices, io.StringIO(), unknown_mem="silent")
        dev = devices[0x08]
        (area, addr), value = next(iter(sorted(dev.mem.items())))
        items = ([0x06, addr >> 8] if addr >> 8 else []) + [area, addr & 0xFF]
        self.assertEqual(bus._answer(dev, 0x50, 0x00, with_wcrc(items))[0], [0x00, value])
        free = next(a for a in range(0x100, 0x200) if (2, a) not in dev.mem)
        answer, text = bus._answer(dev, 0x50, 0x00, with_wcrc([0x06, free >> 8, 0x02, free & 0xFF]))
        self.assertIsNone(answer)
        self.assertIn("unknown bytes, not answered", text)
        # no check byte over a block the records do not hold whole (0x02..0x17 is not on record)
        self.assertEqual(dev.mem_byte(2, 0x18, recorded_only=True), (None, "unknown"))
        self.assertEqual(dev.mem_byte(2, 0x51, recorded_only=True)[1], "state")
        # the default keeps answering 00, as the sessions so far ran
        zero = toolsim.ToolBus(devices, io.StringIO())
        self.assertEqual(zero._answer(dev, 0x50, 0x00, with_wcrc([0x06, free >> 8, 0x02, free & 0xFF]))[0],
                         [0x00, 0x00])

    @unittest.skipUnless(os.path.isdir(TREE or ""), "no release tree")
    def test_profile_passive_telegrams_join_the_cyclic_ones(self):
        path = os.path.join(ROOT, "bench", "profiles", "wtc45a-1200-fs.toml")
        labels = [t[3] for t in toolsim.cyclic_traffic(path, TREE, FIXTURES)]
        self.assertTrue(any("30 scans 08" in x for x in labels))
        self.assertTrue(any(x.startswith("ga12/Status") for x in labels))
        # the installation of the sessions so far: nothing added, no ebusd scan cycle
        same = [t[3] for t in toolsim.cyclic_traffic(PROFILE, TREE, FIXTURES)]
        self.assertEqual(len(same), len(toolsim.CYCLIC))


class Cyclic(unittest.TestCase):
    def test_cyclic_telegram_reaches_the_tool(self):
        profile, devices = toolsim.build(PROFILE, FIXTURES)
        log = io.StringIO()
        bus = toolsim.ToolBus(devices, log)
        got = []
        bus.write = got.append
        tel = busim.part(busim.hexbytes("03 10 05 04 03 36 17 64"))
        bus.start_cyclic([(0.5, 0.0, tel, "test status")])
        bus.running.set()
        threading.Thread(target=bus.run_syn, daemon=True).start()
        time.sleep(0.4)
        bus.stopped.set()
        stream = b"".join(got)
        self.assertIn(bytes(tel), stream)
        self.assertEqual(log.getvalue().count("cyclic test status"), 1)

    def _bus(self):
        _, devices = toolsim.build(PROFILE, FIXTURES)
        log = io.StringIO()
        bus = toolsim.ToolBus(devices, log)
        got = []
        bus.write = got.append
        return bus, log, got

    def test_yields_to_the_tool(self):
        bus, log, got = self._bus()
        tel = busim.part(busim.hexbytes("03 10 05 04 03 36 17 64"))
        bus.start_cyclic([(10.0, 0.0, tel, "status")])
        now = time.monotonic()
        # the tool holds a transaction: nothing goes
        bus.owner, bus.phase = True, "master"
        bus._cyclic_slot()
        bus.owner, bus.phase = False, "idle"
        # the tool sent bytes a moment ago: nothing goes
        bus.rx_at = time.monotonic()
        bus._cyclic_slot()
        # part of a frame of the tool is waiting in the link: nothing goes
        bus.rx_at = now - 1
        bus.last = now - 1
        bus.link_busy = lambda: True
        bus._cyclic_slot()
        self.assertEqual(got, [])
        self.assertNotIn("cyclic", log.getvalue())
        # quiet: the telegram goes, followed by a SYN, and is not due again at once
        bus.link_busy = lambda: False
        bus._cyclic_slot()
        stream = b"".join(got)
        self.assertEqual(stream, bytes(tel) + b"\xaa")
        bus._cyclic_slot()
        self.assertEqual(b"".join(got), stream)

    def test_one_telegram_per_slot(self):
        bus, log, got = self._bus()
        a = busim.part(busim.hexbytes("03 10 05 04 03 36 17 64"))
        b = busim.part(busim.hexbytes("13 10 05 04 03 21 17 64"))
        bus.start_cyclic([(10.0, 0.0, a, "a"), (10.0, 0.0, b, "b")])
        bus.last = bus.rx_at = time.monotonic() - 1
        bus._cyclic_slot()
        self.assertEqual(b"".join(got), bytes(a) + b"\xaa")
        bus._cyclic_slot()  # right after the first: not yet a slot
        self.assertEqual(b"".join(got), bytes(a) + b"\xaa")
        time.sleep(toolsim.SYN_INTERVAL)
        bus._cyclic_slot()
        self.assertEqual(b"".join(got), bytes(a) + b"\xaa" + bytes(b) + b"\xaa")

    def test_tool_read_works_between_cyclic_telegrams(self):
        _, devices = toolsim.build(PROFILE, FIXTURES)
        log = io.StringIO()
        bus = toolsim.ToolBus(devices, log)
        tel = busim.part(busim.hexbytes("03 10 05 04 03 36 17 64"))
        bus.start_cyclic([(0.3, 0.0, tel, "status")])
        srv = socket.create_server(("127.0.0.1", 0))
        port = srv.getsockname()[1]
        srv.close()
        threading.Thread(target=bus.run_syn, daemon=True).start()
        threading.Thread(target=toolsim.serve_tcp, args=(bus, "127.0.0.1", port, {"127.0.0.1"}),
                         daemon=True).start()
        time.sleep(0.2)
        tool = Tool(port)
        try:
            self.assertTrue(tool.handshake())
            for _ in range(15):
                self.assertEqual(tool.transact(0xFF, 0x15, 0x50, 0x22, with_wcrc([0x25, 0x00])), [0x01, 0x00])
            time.sleep(0.5)
        finally:
            tool.close()
            bus.stopped.set()
        self.assertIn("cyclic status", log.getvalue())
        self.assertNotIn("stalled", log.getvalue())

    @unittest.skipUnless(os.path.isdir(TREE or ""), "no release tree")
    def test_cyclic_list_from_the_fixtures(self):
        traffic = toolsim.cyclic_traffic(PROFILE, TREE, FIXTURES)
        labels = [t[3] for t in traffic]
        self.assertTrue(any(x.startswith("ka/Boiler1Status") for x in labels))
        self.assertTrue(any(x.startswith("em3/HcMode") for x in labels))


class MobileSession(Session, unittest.TestCase):

    def test_7_adapter_acknowledges(self):
        self.tool.transact(0xFF, 0x15, 0x07, 0x04, [])
        self.assertNotIn("stalled", self.log.getvalue())


class Listener(unittest.TestCase):
    def test_wildcard_and_missing_allow_refused(self):
        bus = toolsim.ToolBus({}, io.StringIO())
        for host in ("0.0.0.0", "::", ""):
            with self.assertRaises(SystemExit):
                toolsim.serve_tcp(bus, host, 0, {"127.0.0.1"})
        with self.assertRaises(SystemExit):
            toolsim.serve_tcp(bus, "127.0.0.1", 0, set())

    def test_other_peer_refused_and_logged(self):
        log = io.StringIO()
        bus = toolsim.ToolBus({}, log)
        srv = socket.create_server(("127.0.0.1", 0))
        port = srv.getsockname()[1]
        srv.close()
        # 127.0.0.1 is not the allowed address: the connection is closed at once
        threading.Thread(target=toolsim.serve_tcp, args=(bus, "127.0.0.1", port, {"192.0.2.1"}),
                         daemon=True).start()
        time.sleep(0.2)
        c = socket.create_connection(("127.0.0.1", port), timeout=2)
        self.assertEqual(c.recv(16), b"")
        c.close()
        self.assertIn("REFUSED a connection from 127.0.0.1", log.getvalue())
        bus.stopped.set()

class StepMarkers(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(toolsim.parse_step("step 3 start FS#1+2 User: mode -> Standby"),
                         (3, "start", "FS#1+2 User: mode -> Standby"))
        self.assertEqual(toolsim.parse_step("STEP 3 end"), (3, "end", ""))
        self.assertEqual(toolsim.parse_step("step 3 start"), (3, "start", "step 3"))
        for bad in ("step x start a", "step 3 go a", "set 35 reg 1 2", "mark a",
                    "step 3 start a ] b", "step 3 start " + "a" * 300, "step 3 start a\x01"):
            self.assertIsNone(toolsim.parse_step(bad), bad)

    def _server(self, allow):
        profile, devices = toolsim.build(PROFILE, FIXTURES)
        log = io.StringIO()
        bus = toolsim.ToolBus(devices, log)
        srv = socket.create_server(("127.0.0.1", 0))
        port = srv.getsockname()[1]
        srv.close()
        threading.Thread(target=toolsim.serve_steps, args=(bus, "127.0.0.1", port, allow),
                         daemon=True).start()
        time.sleep(0.2)
        return bus, devices, log, port

    def test_markers_logged_state_unchanged(self):
        bus, devices, log, port = self._server({"127.0.0.1"})
        before = {a: d.state() for a, d in devices.items()}
        with socket.create_connection(("127.0.0.1", port), timeout=2) as c, c.makefile("rb") as f:
            c.sendall(b"step 1 start FS#1+2 User: holiday start 24.12.26\n")
            self.assertEqual(f.readline(), b"ok\n")
            self.assertEqual(bus.marker, "step 1: FS#1+2 User: holiday start 24.12.26")
            c.sendall(b"set 35 reg 274 14\n")
            self.assertEqual(f.readline(), b"?\n")
            c.sendall(b"step 1 end\n")
            self.assertEqual(f.readline(), b"ok\n")
        self.assertEqual(bus.marker, "-")
        text = log.getvalue()
        self.assertIn("--- step 1 start: FS#1+2 User: holiday start 24.12.26", text)
        self.assertIn("--- step 1 end:", text)
        self.assertIn("step marker ignored: 'set 35 reg 274 14'", text)
        self.assertEqual({a: d.state() for a, d in devices.items()}, before)
        bus.stopped.set()

    def test_other_peer_and_wildcard_refused(self):
        bus, devices, log, port = self._server({"192.0.2.1"})
        c = socket.create_connection(("127.0.0.1", port), timeout=2)
        self.assertEqual(c.recv(16), b"")
        c.close()
        self.assertIn("REFUSED a step-marker connection from 127.0.0.1", log.getvalue())
        for host in ("0.0.0.0", "::", ""):
            with self.assertRaises(SystemExit):
                toolsim.serve_steps(bus, host, 0, {"127.0.0.1"})
        bus.stopped.set()


class ListenerSerial(unittest.TestCase):
    def test_no_serial_port(self):
        with open(toolsim.__file__, encoding="utf-8") as f:
            src = f.read()
        self.assertNotIn("import serial", src)


if __name__ == "__main__":
    unittest.main()
