"""The fork's own files outside the lot folder (OWN_FILES, the WRSol's tem/15..wrsol.*) count as
the lot's for the metadata, the translations and the fixtures."""
import os
import subprocess
import sys
import tempfile
import unittest

from test_scripts import SAMPLE_CSV_KA, SCRIPTS, md, write_tree

SOL_CSV = (
    "type,circuit,level,name,comment,qq,zz,pbsb,id,*name,part,type,divisor/values,range,unit,comment\n"
    "*r,\n"
    "r,,,CollectorTemp,collector temperature (sensor TKO),,,0900,28f502,value,,SIN,10,,°C,temperature\n"
)


class TestOwnFiles(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.tree = self.tmp.name
        write_tree(self.tree, SAMPLE_CSV_KA)
        os.makedirs(os.path.join(self.tree, "tem"))
        with open(os.path.join(self.tree, "tem", "15..wrsol.SW2522.csv"), "w", encoding="utf-8") as f:
            f.write(SOL_CSV)
        self.saved = md.OWN

    def tearDown(self):
        md.OWN = self.saved
        self.tmp.cleanup()

    def test_read_tree_takes_the_own_file_with_its_circuit_and_address(self):
        md.OWN = ["tem/15..wrsol.*"]
        msgs, _, _ = md.read_tree(self.tree)
        m = msgs["wrsol/CollectorTemp"]
        self.assertEqual(m["circuit"], "wrsol")
        self.assertEqual(m["zz"], "15")
        self.assertIn("ka/BlockingTime", msgs)

    def test_one_circuit_in_two_files_keeps_the_first_and_lists_the_other(self):
        with open(os.path.join(self.tree, "tem", "fc..wrsol.SW2422.csv"), "w", encoding="utf-8") as f:
            f.write(SOL_CSV.replace("28f502", "1cf502"))
        md.OWN = "tem/15..wrsol.* tem/fc..wrsol.*".split()
        msgs, _, problems = md.read_tree(self.tree)
        m = msgs["wrsol/CollectorTemp"]
        self.assertEqual((m["zz"], m["file"], m["ids"]["r"]), ("15", "15..wrsol.SW2522", "090028f502"))
        self.assertEqual(m["also"], [{"address": "fc", "file": "fc..wrsol.SW2422", "ids": {"r": "09001cf502"},
                                      "zz": "fc"}])
        self.assertEqual(problems, [])

    def test_one_circuit_in_two_files_must_define_the_same_message(self):
        with open(os.path.join(self.tree, "tem", "fc..wrsol.SW2422.csv"), "w", encoding="utf-8") as f:
            f.write(SOL_CSV.replace("SIN,10", "UIN,10"))
        md.OWN = "tem/15..wrsol.* tem/fc..wrsol.*".split()
        _, _, problems = md.read_tree(self.tree)
        self.assertEqual(problems, ["wrsol/CollectorTemp: fc..wrsol.SW2422.csv defines it otherwise than 15..wrsol.SW2522.csv"])

    def test_no_own_files(self):
        md.OWN = []
        msgs, _, _ = md.read_tree(self.tree)
        self.assertNotIn("wrsol/CollectorTemp", msgs)

    def test_i18n_lists_the_own_file_comments(self):
        env = dict(os.environ, OWN_FILES="tem/15..wrsol.*")
        r = subprocess.run([sys.executable, os.path.join(SCRIPTS, "i18n-keys.py"), self.tree, "list"],
                           capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("collector temperature (sensor TKO)", r.stdout.splitlines())
        env["OWN_FILES"] = ""
        r = subprocess.run([sys.executable, os.path.join(SCRIPTS, "i18n-keys.py"), self.tree, "list"],
                           capture_output=True, text=True, env=env)
        self.assertNotIn("collector temperature (sensor TKO)", r.stdout.splitlines())


if __name__ == "__main__":
    unittest.main()
