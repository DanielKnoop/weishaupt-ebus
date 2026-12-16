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

    def test_known_refusal_is_the_last_line_only(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write("type,circuit,level,name\n*u,\nr,,,First\nu,,,Status\n")
        try:
            self.assertEqual(sc.last_line(f.name), (4, "Status"))
        finally:
            os.unlink(f.name)
        self.assertIn(("15.w.ka.csv", "Status"), sc.KNOWN)


if __name__ == "__main__":
    unittest.main()
