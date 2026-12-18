"""The fork's own files outside the lot folder (OWN_FILES, the WRSol's tem/15..sol.*) count as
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
        with open(os.path.join(self.tree, "tem", "15..sol.SW2522.csv"), "w", encoding="utf-8") as f:
            f.write(SOL_CSV)
        self.saved = md.OWN

    def tearDown(self):
        md.OWN = self.saved
        self.tmp.cleanup()

    def test_read_tree_takes_the_own_file_with_its_circuit_and_address(self):
        md.OWN = ["tem/15..sol.*"]
        msgs, _, _ = md.read_tree(self.tree)
        m = msgs["sol/CollectorTemp"]
        self.assertEqual(m["circuit"], "sol")
        self.assertEqual(m["zz"], "15")
        self.assertIn("ka/BlockingTime", msgs)

    def test_two_wrsol_files_keep_their_own_circuit_and_address(self):
        with open(os.path.join(self.tree, "tem", "fc..sol240.SW2422.csv"), "w", encoding="utf-8") as f:
            f.write(SOL_CSV.replace("28f502", "1cf502"))
        md.OWN = "tem/15..sol.* tem/fc..sol240.*".split()
        msgs, _, _ = md.read_tree(self.tree)
        self.assertEqual((msgs["sol/CollectorTemp"]["zz"], msgs["sol/CollectorTemp"]["ids"]["r"]),
                         ("15", "090028f502"))
        self.assertEqual((msgs["sol240/CollectorTemp"]["zz"], msgs["sol240/CollectorTemp"]["ids"]["r"]),
                         ("fc", "09001cf502"))

    def test_no_own_files(self):
        md.OWN = []
        msgs, _, _ = md.read_tree(self.tree)
        self.assertNotIn("sol/CollectorTemp", msgs)

    def test_i18n_lists_the_own_file_comments(self):
        env = dict(os.environ, OWN_FILES="tem/15..sol.*")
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
