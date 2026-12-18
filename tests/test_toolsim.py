"""Simulator for the vendor service tool (scripts/toolsim.py), driven by a scripted client that
sends what the tool sends, as read from its code (docs/vendor-tool-simulator.md)."""
import io
import os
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

    def test_6_marker_in_the_log(self):
        self.bus.mark("Boiler 1 / Info")
        self.tool.transact(0xFF, 0x08, 0x07, 0x04, [])
        last = self.log.getvalue().strip().splitlines()[-1]
        self.assertIn("[Boiler 1 / Info]", last)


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

    def test_no_serial_port(self):
        src = open(toolsim.__file__).read()
        self.assertNotIn("import serial", src)


if __name__ == "__main__":
    unittest.main()
