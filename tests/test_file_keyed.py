"""A second file of a circuit at the same address, keyed by hardware, that holds part of its
messages (ZZ.w.<circuit>.HWxxxx beside ZZ.w.<circuit>, as the remote control WCM-FB's files were until
4.0.0): the unkeyed file stays the messages' file, the device keeps its one entry, and `subset_files`
lists what the keyed file holds and writes."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

from test_scripts import (SAMPLE_CSV_KA, SAMPLE_CSV_KA_FR, SAMPLE_EVIDENCE, SAMPLE_SIDECAR, SCHEMAS, SCRIPTS,
                          md, write_tree)

# the keyed file: PumpState only, read; BlockingTime left out
KEYED = """type,circuit,level,name,comment,qq,zz,pbsb,id,*name,part,type,divisor/values,range,unit,comment
r,,,PumpState,pump status,,,5022,2600,value,,UCH,0=off;1=on,,,pump
"""
KEYED_FR = KEYED.replace("pump status", "état pompe").replace(",pump\n", ",pompe\n")


class TestFileKeyed(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.ev_dir = os.path.join(self.root, "evidence")
        os.makedirs(self.ev_dir)
        with open(os.path.join(self.ev_dir, "sample.md"), "w", encoding="utf-8") as f:
            f.write(SAMPLE_EVIDENCE)
        self.trees = {}
        for lang, base, keyed in (("en", SAMPLE_CSV_KA, KEYED), ("fr", SAMPLE_CSV_KA_FR, KEYED_FR)):
            tree = os.path.join(self.root, lang)
            write_tree(tree, base)
            with open(os.path.join(tree, "wolf", "15.w.ka.HW0102.csv"), "w", encoding="utf-8") as f:
                f.write(keyed)
            self.trees[lang] = tree
        self.sidecar = os.path.join(self.root, "weishaupt.toml")
        with open(self.sidecar, "w", encoding="utf-8") as f:
            f.write(SAMPLE_SIDECAR)

    def tearDown(self):
        self.tmp.cleanup()

    def test_the_unkeyed_file_stays_the_messages_file(self):
        msgs, _, problems = md.read_tree(self.trees["en"])
        self.assertEqual(problems, [])
        m = msgs["ka/PumpState"]
        self.assertEqual(m["file"], "15.w.ka")
        self.assertEqual([a["file"] for a in m["also"]], ["15.w.ka.HW0102"])
        self.assertEqual(msgs["ka/BlockingTime"]["ids"], {"r": "50222500", "w": "50232500"})

    def test_subset_files_lists_what_the_keyed_file_holds_and_writes(self):
        out = os.path.join(self.root, "meta.json")
        env = dict(os.environ, EVIDENCE_DIR=self.ev_dir)
        build = subprocess.run(
            [sys.executable, os.path.join(SCRIPTS, "metadata.py"), "build", self.sidecar, self.trees["en"], out,
             "--version", "1.0.0", "--commit", "abcdef1", "--loaded", "3", "--lang", f"fr={self.trees['fr']}"],
            capture_output=True, text=True, env=env)
        self.assertEqual(build.returncode, 0, build.stdout + build.stderr)
        with open(out, encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(data["devices"]["manager"]["circuits"], [{"circuit": "ka", "address": "15", "file": "15.w.ka"}])
        self.assertEqual(data["subset_files"], {
            "15.w.ka.HW0102": {"circuit": "ka", "address": "15", "holds": ["PumpState"], "writes": []}})
        self.assertEqual(data["messages"]["ka/BlockingTime"]["write"]["risk"], "regulation")
        r = subprocess.run([sys.executable, os.path.join(SCRIPTS, "validate-schema.py"),
                            os.path.join(SCHEMAS, "metadata.schema.json"), out, "--require-jsonschema"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)



class TestSubsetFiles(unittest.TestCase):
    def test_a_second_file_with_every_message_is_not_listed(self):
        msgs = {"wrsol/A": {"circuit": "wrsol", "name": "A", "file": "15..wrsol.SW2522", "address": "15",
                            "ids": {"r": "0"}, "also": [{"file": "fc..wrsol.SW2422", "address": "fc",
                                                                       "ids": {"r": "1"}}]}}
        self.assertEqual(md.subset_files(msgs), {})

    def test_writes_are_those_with_a_write_line_in_the_second_file(self):
        def also(ids):
            return [{"file": "35.w.fs1.HW0102", "address": "35", "ids": ids}]
        own = {"file": "35.w.fs1", "address": "35", "ids": {"r": "0"}}
        msgs = {"fs1/A": {"circuit": "fs1", "name": "A", **own, "also": also({"r": "1", "w": "2"})},
                "fs1/B": {"circuit": "fs1", "name": "B", **own, "also": also({"r": "3"})},
                "fs1/C": {"circuit": "fs1", "name": "C", **own}}
        self.assertEqual(md.subset_files(msgs), {"35.w.fs1.HW0102": {
            "circuit": "fs1", "address": "35", "holds": ["A", "B"], "writes": ["A"]}})

    def test_a_second_file_with_messages_of_its_own(self):
        # a file for another hardware: messages of its own, none of the unkeyed file's
        msgs = {"fs1/A": {"circuit": "fs1", "name": "A", "file": "35.w.fs1", "address": "35", "ids": {"r": "0", "w": "1"}},
                "fs1/FbA": {"circuit": "fs1", "name": "FbA", "file": "35.w.fs1.HW0102", "address": "35",
                            "ids": {"r": "2"}}}
        self.assertEqual(md.subset_files(msgs), {"35.w.fs1.HW0102": {
            "circuit": "fs1", "address": "35", "holds": ["FbA"], "writes": []}})

    def test_the_broadcast_file_is_no_second_file(self):
        msgs = {"ka/A": {"circuit": "ka", "name": "A", "file": "15.w.ka", "address": "15", "ids": {"r": "0"}},
                "ka/Status": {"circuit": "ka", "name": "Status", "file": "broadcast", "address": "15",
                              "ids": {"u": "1"}}}
        self.assertEqual(md.subset_files(msgs), {})


if __name__ == "__main__":
    unittest.main()
