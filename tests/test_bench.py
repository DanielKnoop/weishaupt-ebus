"""Simulated adapter (scripts/busim.py) and bench profiles, without ebusd or Docker."""
import glob
import os
import socket
import sys
import tempfile
import time
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import busim  # noqa: E402
import bench  # noqa: E402

PROFILES = sorted(glob.glob(os.path.join(ROOT, "bench", "profiles", "*.toml")))


def write_profile(text):
    f = tempfile.NamedTemporaryFile("w", suffix=".toml", delete=False)
    f.write(text)
    f.close()
    return f.name


class Wire(unittest.TestCase):
    def test_crc_of_a_known_telegram(self):
        # 10 08 b5 11 01 01, CRC 89: the master part of the classic eBUS example telegram
        self.assertEqual(busim.crc(list(bytes.fromhex("1008b5110101"))), 0x89)

    def test_escape_round_trip(self):
        data = [0x01, 0xA9, 0xAA, 0x02]
        self.assertEqual(busim.escape(data), [0x01, 0xA9, 0x00, 0xA9, 0x01, 0x02])
        self.assertEqual(busim.unescape(busim.escape(data)), data)
        self.assertIsNone(busim.unescape([0xA9, 0x05]))

    def test_crc_runs_over_the_escaped_symbols(self):
        # ebusd SymbolString::calcCrc: an AA in the data counts as A9 01
        with_syn = busim.crc([0x31, 0x08, 0xAA])
        c = 0
        for s in (0x31, 0x08, 0xA9, 0x01):
            c = busim.CRC_TABLE[c] ^ s
        self.assertEqual(with_syn, c)

    def test_a_crc_that_is_syn_is_escaped(self):
        for n in range(256):
            data = [0x08, n]
            if busim.crc(data) == busim.SYN:
                self.assertEqual(busim.part(data)[-2:], [0xA9, 0x01])
                return
        self.fail("no two-byte part with CRC aa found")

    def test_enhanced_bytes(self):
        self.assertEqual(busim.enhanced(busim.ENH_RECEIVED, 0xAA), bytes([0xC6, 0xAA]))
        self.assertEqual(busim.master_of(0x08), 0x03)
        self.assertEqual(busim.master_of(0x15), 0x10)
        self.assertIsNone(busim.master_of(0x50))


class Conversation(unittest.TestCase):
    """ebusd's side of the enhanced protocol, played by the test against the simulated adapter."""

    PROFILE = """
name = "t"
[[device]]
slave = "08"
ident = "0a 50 57 23 20 20 20 05 20 51 03"
answers = [{ request = "50 22 03 aa 01 00", answer = "a9 aa" }]
faults = [{ request = "50 22 03 cc 02 00", kind = "nak" }]
[[device]]
slave = "15"
ident = "0a 50 57 01 00 41 20 66 18 ff 01"
inquiry = true
"""

    def setUp(self):
        self.path = write_profile(self.PROFILE)
        self.profile = busim.Profile(self.path)
        self.adapter = busim.TcpAdapter(self.profile)
        self.sock = socket.create_connection(("127.0.0.1", self.adapter.port), timeout=5)
        self.buf = b""

    def tearDown(self):
        self.sock.close()
        self.adapter.stop()
        os.unlink(self.path)

    def symbols(self, until, timeout=3.0):
        """Symbols the adapter reports, decoded, until `until` returns true on the list."""
        out, end = [], time.monotonic() + timeout
        self.sock.settimeout(0.2)
        while time.monotonic() < end:
            while self.buf:
                b = self.buf[0]
                if b < 0x80:
                    out.append(("recv", b))
                    self.buf = self.buf[1:]
                elif len(self.buf) >= 2:
                    cmd, val = (b >> 2) & 0x0F, ((b & 0x03) << 6) | (self.buf[1] & 0x3F)
                    out.append(("recv" if cmd == busim.ENH_RECEIVED else cmd, val))
                    self.buf = self.buf[2:]
                else:
                    break
            if until(out):
                return out
            try:
                self.buf += self.sock.recv(1024)
            except socket.timeout:
                pass
        self.fail(f"timed out, got {out[-40:]}")

    def send_telegram(self, master_bytes):
        """Arbitrates as 31 and sends the master part (escaped, with its CRC)."""
        self.sock.sendall(busim.enhanced(busim.ENH_START, 0x31))
        self.symbols(lambda o: (busim.ENH_STARTED, 0x31) in o)
        for s in busim.part([0x31] + master_bytes)[1:]:
            self.sock.sendall(busim.enhanced(busim.ENH_SEND, s))

    def answer_after(self, n_master):
        got = self.symbols(lambda o: len([x for x in o if x[0] == "recv" and x[1] != busim.SYN]) > n_master + 2
                           and o[-1][0] == "recv" and o[-1][1] != busim.SYN, timeout=3)
        recv = [v for k, v in got if k == "recv" and v != busim.SYN]
        return recv[n_master:]

    def test_identification_answer(self):
        master = [0x08, 0x07, 0x04, 0x00]
        self.send_telegram(master)
        n = len(busim.part([0x31] + master)) - 1
        got = self.symbols(lambda o: len([v for k, v in o if k == "recv" and v != busim.SYN]) >= n + 1 + 12)
        recv = [v for k, v in got if k == "recv" and v != busim.SYN][n:]
        self.assertEqual(recv[0], busim.ACK)
        body = busim.unescape(recv[1:])
        self.assertEqual(body[0], 10)
        self.assertEqual(bytes(body[1:11]).hex(), "50572320202005205103")
        self.assertEqual(body[11], busim.crc(body[:11]))

    def test_answer_with_syn_in_the_data_is_escaped(self):
        master = [0x08, 0x50, 0x22, 0x03, 0xAA, 0x01, 0x00]
        self.send_telegram(master)
        n = len(busim.part([0x31] + master)) - 1
        got = self.symbols(lambda o: len([v for k, v in o if k == "recv" and v != busim.SYN]) >= n + 1 + 6)
        recv = [v for k, v in got if k == "recv" and v != busim.SYN][n:]
        self.assertEqual(recv[:6], [busim.ACK, 0x02, 0xA9, 0x00, 0xA9, 0x01])

    def test_fault_nak(self):
        master = [0x08, 0x50, 0x22, 0x03, 0xCC, 0x02, 0x00]
        self.send_telegram(master)
        n = len(busim.part([0x31] + master)) - 1
        got = self.symbols(lambda o: len([v for k, v in o if k == "recv" and v != busim.SYN]) >= n + 1)
        recv = [v for k, v in got if k == "recv" and v != busim.SYN][n:]
        self.assertEqual(recv[0], busim.NAK)
        self.assertEqual(self.adapter.bus.counts["faults"], 1)

    def test_unknown_request_is_logged_with_the_nearest(self):
        master = [0x08, 0x50, 0x22, 0x03, 0xAB, 0x01, 0x00]
        self.send_telegram(master)
        time.sleep(0.3)
        self.assertEqual(self.adapter.bus.counts["unmatched"], 1)
        _, key, near = self.adapter.bus.unmatched[0]
        self.assertEqual(near[:2], (0x50, 0x22))

    def test_inquiry_of_existence_gets_identification_broadcasts(self):
        self.send_telegram([0xFE, 0x07, 0xFE, 0x00])
        self.sock.sendall(busim.enhanced(busim.ENH_SEND, busim.SYN))
        want = [0x10, 0xFE, 0x07, 0x04, 0x0A]
        got = self.symbols(lambda o: any([v for k, v in o if k == "recv"][i:i + 5] == want
                                          for i in range(len(o))), timeout=3)
        self.assertTrue(got)


class Profiles(unittest.TestCase):
    def test_profiles_load(self):
        self.assertGreaterEqual(len(PROFILES), 3)
        for path in PROFILES:
            with self.subTest(os.path.basename(path)):
                p = busim.Profile(path)
                self.assertTrue(p.devices)
                runs = p.doc.get("run", [])
                self.assertTrue(runs, "a profile says what its runs expect")
                for run in runs:
                    for addr, f in run.get("files", {}).items():
                        self.assertIn(int(addr, 16), p.devices, f"{addr}: expected file for an absent device")
                        self.assertTrue(f == "" or f.endswith(".csv"))

    def test_profiles_name_no_site(self):
        """Rule 4: equipment only. No host names, IP addresses, or the test site's words."""
        bad = ("école", "ecole", "sainte", "marie", "fontainebleau", "10.77.", "192.168.")
        for path in PROFILES:
            with open(path, encoding="utf-8") as f:
                text = f.read().lower()
            for word in bad:
                self.assertNotIn(word, text, f"{os.path.basename(path)} names {word}")

    def test_ident_needs_its_length_byte(self):
        path = write_profile('name = "x"\n[[device]]\nslave = "08"\nident = "50 57 23"\n')
        try:
            with self.assertRaises(busim.ProfileError):
                busim.Profile(path)
        finally:
            os.unlink(path)

    def test_borrowed_readings(self):
        """circuits = ["bc3=bc1"]: circuit bc3 answered with the readings of bc1."""
        path = write_profile('name = "x"\n[[device]]\nslave = "38"\ncircuits = ["bc3=bc1"]\n')
        try:
            p = busim.Profile(path)
            self.assertEqual(p.devices[0x38].circuits, [("bc3", "bc1")])
        finally:
            os.unlink(path)
        path = write_profile('name = "x"\n[[device]]\nslave = "38"\ncircuits = ["bc3="]\n')
        try:
            with self.assertRaises(busim.ProfileError):
                busim.Profile(path)
        finally:
            os.unlink(path)

    def test_borrowed_readings_bind(self):
        tree = os.environ.get("BENCH_TREE")
        if not tree:
            self.skipTest("BENCH_TREE (an unpacked release) not set")
        p = busim.Profile(os.path.join(ROOT, "bench", "profiles", "four-wtc-gb-manager-seven-em.toml"), tree,
                          bench.FIXTURES)
        circuits = {c for c, _, _ in p.expected_reads}
        self.assertTrue({"bc3", "bc4", "em4", "em8"} <= circuits)
        self.assertEqual(p.devices[0x38].answers.keys() - {(0x07, 0x04, 0x00)},
                         p.devices[0x08].answers.keys() - {(0x07, 0x04, 0x00)})

    def test_scan_cycle_and_fixture_traffic(self):
        tree = os.environ.get("BENCH_TREE")
        if not tree:
            self.skipTest("BENCH_TREE (an unpacked release) not set")
        p = busim.Profile(os.path.join(ROOT, "bench", "profiles", "two-wtc-gb-manager-two-em.toml"), tree,
                          bench.FIXTURES)
        self.assertGreater(len(p.expected_reads), 100)
        self.assertTrue(any("scans 08" in t[3] for t in p.traffic))


class Parsing(unittest.TestCase):
    def test_read_v(self):
        self.assertEqual(bench.parse_values("ob SupplyTemp value=63.0"), {"value": "63.0"})
        self.assertEqual(bench.parse_values("ob X a=1;b=on"), {"a": "1", "b": "on"})
        self.assertIsNone(bench.parse_values("ERR: read timeout"))

    def test_info_lines(self):
        info = 'version: 26.1\naddress 08: slave #3, scanned "MF=…", loaded "kromschroeder/08.w.ob.HW5103.csv"\n' \
               'address 31: master #8, ebusd'
        addrs = bench.info_addresses(info)
        self.assertEqual(bench.loaded_file(addrs["08"]), "kromschroeder/08.w.ob.HW5103.csv")
        self.assertEqual(bench.loaded_file(addrs["31"]), "")

    def test_scanned_manufacturer(self):
        self.assertEqual(bench.scanned_manufacturer(
            'slave #9, scanned "MF=TEM;ID=19146;SW=2522;HW=1112"'), "TEM")
        self.assertIsNone(bench.scanned_manufacturer("master #8, ebusd"))
        self.assertIsNone(bench.scanned_manufacturer(None))


class ScanRetry(unittest.TestCase):
    MISS78 = "address 78: no file loaded, expected kromschroeder/78.w.bc4.csv"

    def test_only_a_missed_file_is_retried(self):
        self.assertEqual(bench.scan_miss_retryable([self.MISS78]), ["78"])
        self.assertEqual(bench.scan_miss_retryable([
            "address 15: no file loaded, expected kromschroeder/15.w.ka.csv",
            "the status broadcast from f1 is held by broadcast/KaStatus, expected ka/Status",
            "ebusd: [main error] scan config 15: ERR: read timeout"]), ["15"])

    def test_other_problems_are_not_retried(self):
        for bad in ([],
                    ["address 08: file kromschroeder/08..hc.csv loaded, expected kromschroeder/08.w.ga12.SW1200.csv"],
                    ["address 08: no file loaded, expected none"],
                    [self.MISS78, "bc4/SupplyTemp (x): value 1 != 2"],
                    [self.MISS78, "ebusd: [main error] scan config 18: ERR: read timeout"],
                    [self.MISS78, "kromschroeder/x.csv cut short at x.csv:3: duplicate entry"],
                    [self.MISS78, "run did not complete: boom"]):
            with self.subTest(bad):
                self.assertIsNone(bench.scan_miss_retryable(bad))

    def _run(self, attempts):
        calls = []

        def attempt(profile, run, n, tree, msgs, which, log_dir, suffix=""):
            calls.append(suffix)
            bad = attempts[len(calls) - 1]
            return {"files": {}}, bad, 0

        class P:
            name = "p"
            doc = {"run": [{"scan": ""}]}
        with mock.patch.object(bench.busim, "Profile", lambda *a: P()), \
                mock.patch.object(bench.busim, "lot_messages", lambda tree: {}):
            out, failures = bench.run_profile("p.toml", "tree", "stock", verbose=False, attempt=attempt)
        return out[0], failures, calls

    def test_a_miss_that_loads_on_a_retry_passes_and_is_counted(self):
        result, failures, calls = self._run([[self.MISS78], []])
        self.assertEqual((failures, result["scan_retries"], calls), (0, 1, ["", "-retry1"]))
        self.assertEqual(result["scan_retry_causes"][0]["missed"], ["78"])

    def test_a_miss_that_persists_fails_after_two_retries(self):
        result, failures, calls = self._run([[self.MISS78]] * 3)
        self.assertEqual((failures, result["scan_retries"], len(calls)), (1, 2, 3))
        self.assertEqual(result["problems"], [self.MISS78])

    def test_a_retry_is_checked_in_full(self):
        result, failures, calls = self._run([[self.MISS78], ["bc4/SupplyTemp (x): value 1 != 2"]])
        self.assertEqual((failures, result["scan_retries"], len(calls)), (1, 1, 2))

    def test_another_failure_is_not_retried(self):
        result, failures, calls = self._run([["bc4/SupplyTemp (x): value 1 != 2"]])
        self.assertEqual((failures, result["scan_retries"], len(calls)), (1, 0, 1))


class Cleanup(unittest.TestCase):
    """Containers left by a killed run: removed when older than STALE_AFTER, never younger."""

    def fake_docker(self, lines):
        calls = []

        def run(cmd, **_):
            calls.append(cmd)
            return mock.Mock(stdout="\n".join(lines) + "\n")
        return run, calls

    def test_removes_only_old_labelled_containers(self):
        now = 1_000_000
        run, calls = self.fake_docker([f"old {now - bench.STALE_AFTER - 60}", f"young {now - 60}",
                                       "odd not-a-date"])
        with mock.patch("builtins.print"):
            self.assertEqual(bench.sweep_stale(now=now, run=run), ["old"])
        self.assertIn(f"label={bench.LABEL}", calls[0])
        self.assertEqual(calls[1], ["docker", "rm", "-f", "old"])

    def test_nothing_to_remove(self):
        run, calls = self.fake_docker([])
        self.assertEqual(bench.sweep_stale(now=1_000_000, run=run), [])
        self.assertEqual(len(calls), 1)

    def test_stop_request_becomes_an_exit(self):
        with self.assertRaises(SystemExit) as e:
            bench._exit_on_signal(15, None)
        self.assertEqual(e.exception.code, 143)


if __name__ == "__main__":
    unittest.main()
