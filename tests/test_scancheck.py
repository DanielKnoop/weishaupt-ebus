"""Unit tests for scripts/scancheck.py: the scan answers it builds and the combinations it runs.
ebusd itself is not started here (scripts/check.sh runs the check on the compiled tree).

Run with:
  python3 -m unittest discover -s tests -v
"""
import importlib.util
import os
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("scancheck", os.path.join(HERE, "..", "scripts", "scancheck.py"))
sc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sc)


class ScanCheck(unittest.TestCase):
    def test_answer_carries_software_and_hardware(self):
        self.assertEqual(sc.answer("0315", "0301"), "0a50572020202003150301")
        self.assertEqual(sc.answer(None, "5103"), "0a50572020202000005103")
        self.assertEqual(sc.answer(None, None), "0a50572020202000000000")

    def test_combinations_cover_every_file_of_a_shared_address(self):
        with tempfile.TemporaryDirectory() as lot:
            for name in ("08.w.bc1.SW1104.csv", "08.w.ob.HW5103.csv", "08..hc.csv", "15.w.ka.csv",
                         "18.w.bc2.SW1104.csv"):
                open(os.path.join(lot, name), "w").close()
            files = sc.lot_files(lot)
            self.assertEqual(sorted(files), ["08", "15", "18"])  # 08..hc is upstream's, not a lot file
            combos = list(sc.combinations(files))
            self.assertEqual(len(combos), 2)
            self.assertEqual({c["08"][0] for c in combos}, {"08.w.bc1.SW1104.csv", "08.w.ob.HW5103.csv"})
            self.assertTrue(all(c["15"] == ("15.w.ka.csv", None, None) for c in combos))

    def lot(self, d):
        hdr = "type,circuit,level,name,comment,qq,zz,pbsb,id,*name,part,type\n"
        files = {
            "broadcast.csv": hdr + "*[id_15_mf],scan,,,,MF,15\n"
                               "[id_15_mf=80]u,Ka,,Status,manager,f1,fe,500a,,s,,UCH\n"
                               "u,Broadcast,,KaStatus,any,,fe,500a,,s,,UCH\n",
            "08.w.ob.HW5103.csv": hdr + "*[id_08_mf],scan,,,,MF,08\n[id_08_mf=80]u,,,Status,oil,f1,fe,500a,,s,,UCH\n",
            "08.w.bc1.SW1104.csv": hdr + "r,,,Other,x,,,5022,,s,,UCH\n",
            "15.w.ka.csv": hdr + "r,,,Other,x,,,5022,,s,,UCH\n",
        }
        for name, text in files.items():
            with open(os.path.join(d, name), "w") as f:
                f.write(text)

    def test_status_messages_read_conditions_and_circuits(self):
        with tempfile.TemporaryDirectory() as d:
            self.lot(d)
            got = {(s[1], s[2], s[3], frozenset(s[4])) for s in sc.status_messages(d)}
            self.assertEqual(got, {("ka", "Status", "f1", frozenset({"15"})),
                                   ("broadcast", "KaStatus", "", frozenset()),
                                   ("ob", "Status", "f1", frozenset({"08"}))})

    def test_expected_status_follows_the_sender(self):
        with tempfile.TemporaryDirectory() as d:
            self.lot(d)
            st = sc.status_messages(d)
        self.assertEqual(sc.expected_status(st, {"08.w.ob.HW5103.csv", "15.w.ka.csv"}), "ka/Status")
        self.assertEqual(sc.expected_status(st, {"08.w.bc1.SW1104.csv", "15.w.ka.csv"}), "ka/Status")
        self.assertEqual(sc.expected_status(st, {"08.w.ob.HW5103.csv"}), "ob/Status")
        self.assertEqual(sc.expected_status(st, {"08.w.bc1.SW1104.csv"}), "broadcast/KaStatus")
        self.assertIn("ka", sc.MANAGERS)

if __name__ == "__main__":
    unittest.main()
