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
import bench_cache  # noqa: E402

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
        # boiler C answers what boiler A answers, but for the two messages only the files of A and B
        # have: FlowDifferential (from 4.2.0) and the alternate path BurnerHoursRegister (4.1.0)
        own = {(0x50, 0x22, 3, 0x84, 0x22, 0x00), (0x50, 0x22, 3, 0xde, 0x2a, 0x02)}
        self.assertEqual(p.devices[0x38].answers.keys() - {(0x07, 0x04, 0x00)},
                         p.devices[0x08].answers.keys() - {(0x07, 0x04, 0x00)} - own)
        self.assertLessEqual(own, p.devices[0x08].answers.keys())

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


class Cache(unittest.TestCase):
    """Result cache: the key of a run, what is stored, what a release archive hashes to."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        patcher = mock.patch.dict(os.environ, {"BENCH_CACHE_DIR": os.path.join(self.tmp.name, "cache")})
        patcher.start()
        self.addCleanup(patcher.stop)

    def write(self, root, files):
        for rel, text in files.items():
            os.makedirs(os.path.dirname(os.path.join(root, rel)), exist_ok=True)
            with open(os.path.join(root, rel), "w") as f:
                f.write(text)

    def test_archive_and_compiled_tree_hash_the_same(self):
        # out/cfg (lot as wolf/) and the archive made from it (kromschroeder/, notice, sums)
        csv = {"broadcast.csv": "b", "wolf/08.w.ob.HW5103.csv": "x", "tem/15..wrsol.SW2522.csv": "t"}
        compiled = os.path.join(self.tmp.name, "cfg")
        self.write(compiled, csv)
        archive = os.path.join(self.tmp.name, "rel", "weishaupt-ebusd-config-1.0.0")
        self.write(archive, {"broadcast.csv": "b", "kromschroeder/08.w.ob.HW5103.csv": "x",
                             "tem/15..wrsol.SW2522.csv": "t", "README.md": "n", "sha256sums.txt": "s"})
        with tempfile.TemporaryDirectory() as into:
            tree = bench.unpack(compiled, into)
            self.assertEqual(bench_cache.manifest_hash(bench_cache.tree_manifest(tree)),
                             bench_cache.manifest_hash(bench_cache.tree_manifest(archive)))
        self.write(archive, {"kromschroeder/08.w.ob.HW5103.csv": "y"})
        self.assertNotEqual(bench_cache.manifest_hash(bench_cache.tree_manifest(archive)),
                            bench_cache.manifest_hash({"broadcast.csv": "b"}))

    def test_key_changes_with_each_part(self):
        prof = write_profile("name = 'k'\n")
        args = (prof, 1, "image sha256:a", "code", "fixtures")
        key = bench_cache.base_key(*args)
        for i, other in ((1, 2), (2, "image sha256:b"), (3, "code2"), (4, "fixtures2")):
            changed = list(args)
            changed[i] = other
            self.assertNotEqual(bench_cache.base_key(*changed), key)
        with open(prof, "a") as f:
            f.write("# changed\n")
        self.assertNotEqual(bench_cache.base_key(*args), key)

    def test_only_a_passing_run_is_stored(self):
        bench_cache.store("b", "t", {"a.csv": "1"}, {"problems": ["address 08: no file loaded"]})
        self.assertIsNone(bench_cache.lookup("b", "t"))
        bench_cache.store("b", "t", {"a.csv": "1"}, {"problems": [], "skipped": "not affected"})
        self.assertIsNone(bench_cache.lookup("b", "t"))
        bench_cache.store("b", "t", {"a.csv": "1"}, {"problems": [], "reads": 3})
        self.assertEqual(bench_cache.lookup("b", "t")["result"]["reads"], 3)
        self.assertIsNone(bench_cache.lookup("b", "other tree"))
        self.assertEqual(bench_cache.last_pass("b")["manifest"], {"a.csv": "1"})
        self.assertIsNone(bench_cache.last_pass("other base"))

    def test_no_identity_without_the_image(self):
        no = mock.Mock(returncode=1, stdout="")
        self.assertIsNone(bench_cache.ebusd_identity("stock", "img", None, run=lambda *a, **k: no))
        yes = mock.Mock(returncode=0, stdout="sha256:abc\n")
        self.assertEqual(bench_cache.ebusd_identity("stock", "img", None, run=lambda *a, **k: yes),
                         "image sha256:abc")


class Selection(unittest.TestCase):
    """--select affected: which changed files can reach a run."""

    def test_a_scan_file_reaches_only_its_address(self):
        changes = ["kromschroeder/51.w.em2.csv", "tem/15..wrsol.SW2522.csv"]
        self.assertEqual(bench_cache.affected(changes, {"08", "35", "f1"}), [])
        self.assertEqual(bench_cache.affected(changes, {"08", "51"}), ["kromschroeder/51.w.em2.csv"])
        self.assertEqual(bench_cache.affected(changes, {"15"}), ["tem/15..wrsol.SW2522.csv"])

    def test_other_files_reach_every_run(self):
        for path in ("broadcast.csv", "kromschroeder/_templates.csv", "memory.csv"):
            self.assertEqual(bench_cache.affected([path], set()), [path])

    def test_added_and_removed_files_count(self):
        old, new = {"a.csv": "1", "x/08.y.csv": "2"}, {"a.csv": "1", "x/f6.z.csv": "3"}
        self.assertEqual(bench_cache.changed_files(old, new), ["x/08.y.csv", "x/f6.z.csv"])
        self.assertEqual(bench_cache.affected(bench_cache.changed_files(old, new), {"f6"}), ["x/f6.z.csv"])

    def test_profile_addresses(self):
        path = write_profile("""
name = "t"
[[device]]
slave = "08"
ident = "0a 50 57 23 20 20 20 05 20 51 03"
[[traffic]]
telegram = "f1fe500a0101"
[[run]]
scan = "06"
[run.files]
"75" = ""
""")
        p = busim.Profile(path)
        p.traffic = [(20, 2, [0xF1, 0xFE, 0x50, 0x0A], "t")]
        self.assertEqual(bench_cache.profile_addresses(p, p.doc["run"][0]),
                         {"08", "03", "f1", "fe", "f6", "06", "75"})


class EarlySettle(unittest.TestCase):
    """settle's early stop: only for runs whose every expectation shows up."""

    class P:
        traffic = [(20, 2, [], "a"), (600, 8, [], "b")]

    def test_runs_that_keep_the_minimum(self):
        for run in ({}, {"files": {"08": ""}}, {"files": {"08": "k/08.csv", "f6": ""}},
                    {"files": {"08": "k/08.csv"}, "status": {"message": ""}}):
            with self.subTest(run):
                self.assertIsNone(bench.early_stop(self.P(), run))

    def test_not_before_the_last_first_telegram(self):
        not_before, _ = bench.early_stop(self.P(), {"files": {"08": "k/08.csv"}})
        self.assertEqual(not_before, 13)
        P = type("P", (), {"traffic": [(60, 42, [], "late")]})
        self.assertEqual(bench.early_stop(P(), {"files": {"08": "k/08.csv"}})[0], 25)

    def test_check_needs_files_scan_and_status(self):
        _, check = bench.early_stop(self.P(), {"files": {"08": "k/08.csv"}, "scanned": {"15": "TEM"},
                                               "status": {"message": "ob/Status"}})
        ebusd = mock.Mock()
        ebusd.ask.return_value = "ob Status = 1"
        both = {"08": 'scanned "MF=Kromschroeder;ID=W"; loaded "k/08.csv"', "15": 'scanned "MF=TEM;ID=x"'}
        self.assertTrue(check(ebusd, both))
        self.assertFalse(check(ebusd, {"08": both["08"]}))
        self.assertFalse(check(ebusd, dict(both, **{"08": 'scanned "MF=K"'})))
        ebusd.ask.return_value = "ob Status = no data stored"
        self.assertFalse(check(ebusd, both))

    def test_settle_stops_early_when_the_check_holds(self):
        ebusd = mock.Mock()
        ebusd.ask.return_value = 'address 08: slave, scanned "MF=K"; loaded "k/08.csv"'
        clock = iter(range(0, 1000, 1))
        with mock.patch.object(bench.time, "monotonic", lambda: next(clock)), \
                mock.patch.object(bench.time, "sleep", lambda s: None):
            addrs = bench.settle(ebusd, {"08": "k/08.csv"}, early=(0, lambda e, a: True))
        self.assertIn("08", addrs)
        self.assertLess(ebusd.ask.call_count, 8)  # well before the 25 s minimum


class Parallel(unittest.TestCase):
    def test_default_jobs(self):
        with mock.patch.dict(os.environ, {"BENCH_JOBS": "3"}):
            self.assertEqual(bench.default_jobs(), 3)
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("BENCH_JOBS", None)
            with mock.patch.object(bench.os, "cpu_count", lambda: 32):
                self.assertEqual(bench.default_jobs(), 6)
            with mock.patch.object(bench.os, "cpu_count", lambda: 2):
                self.assertEqual(bench.default_jobs(), 1)

    def test_cached_line_says_so(self):
        line = bench.summary_lines("p / run 1", {"files": {"08": "x"}, "reads": 2, "problems": [],
                                                 "seconds": 30}, {}, cached="2026-12-21 10:00:00")[0]
        self.assertTrue(line.startswith("ok   p / run 1"))
        self.assertIn("[cached: passed 2026-12-21 10:00:00, not run again]", line)
        self.assertNotIn("30 s", line)

    def test_log_names_carry_the_build(self):
        self.assertEqual(bench.build_tag("stock"), "stock")
        self.assertEqual(bench.build_tag("/x/ebusd-v26.1 test"), "ebusd-v26.1_test")


if __name__ == "__main__":
    unittest.main()
