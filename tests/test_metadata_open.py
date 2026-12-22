"""The `open` block of a built metadata file: `open.hypotheses` lists the hypothesis messages when
there are any, whatever else the sidecar has (vendor schemes or not), and is absent otherwise."""
import json
import os
import subprocess
import sys
import unittest

import test_hypotheses as th
from test_scripts import SCHEMAS, SCRIPTS


class TestOpenHypotheses(unittest.TestCase):
    # the fixture of the hypothesis tests, without running their tests again
    setUp = th.TestHypotheses.setUp
    tearDown = th.TestHypotheses.tearDown
    write = th.TestHypotheses.write
    leveled = th.TestHypotheses.leveled

    def build(self, csv_extra=None, entry=th.ENTRY, schemes=False):
        self.write(csv_extra=csv_extra, entry=entry)
        if schemes:
            with open(self.sidecar, encoding="utf-8") as f:
                text = f.read()
            with open(self.sidecar, "w", encoding="utf-8") as f:
                f.write(text + '\n[vendor_schemes.tool]\nlabel = { en = "Tool", fr = "Outil" }\n'
                               'document = "a vendor document"\npattern = "^[0-9]+$"\n')
        out = os.path.join(self.root, "meta.json")
        env = dict(os.environ, EVIDENCE_DIR=self.ev_dir, HYPOTHESES_FILE=self.records)
        r = subprocess.run([sys.executable, os.path.join(SCRIPTS, "metadata.py"), "build", self.sidecar,
                            self.en_tree, out, "--version", "4.0.0", "--commit", "abcdef1",
                            "--lang", f"fr={self.fr_tree}"], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        v = subprocess.run([sys.executable, os.path.join(SCRIPTS, "validate-schema.py"),
                            os.path.join(SCHEMAS, "metadata.schema.json"), out], capture_output=True, text=True)
        self.assertEqual(v.returncode, 0, v.stdout + v.stderr)
        with open(out, encoding="utf-8") as f:
            return json.load(f)

    def test_a_hypothesis_is_listed_without_vendor_schemes(self):
        doc = self.build()
        self.assertNotIn("vendor_schemes", doc)
        self.assertEqual(doc["open"]["hypotheses"], ["ka/Mode"])
        m = doc["messages"]["ka/Mode"]
        self.assertEqual(m["evidence"], [])
        self.assertEqual((m["hypothesis"]["id"], m["hypothesis"]["register"]), ("h001", 274))
        self.assertEqual(m["hypothesis"]["sources"], [{"kind": "vendor-tool", "note": "the form's list"},
                                                      {"kind": "bus-read", "note": "answered 0b 00"}])
        self.assertNotIn("status", doc["messages"]["ka/PumpState"])

    def test_a_hypothesis_is_listed_with_vendor_schemes(self):
        self.assertEqual(self.build(schemes=True)["open"]["hypotheses"], ["ka/Mode"])

    def test_no_hypothesis_no_key(self):
        for schemes in (False, True):
            self.assertNotIn("hypotheses", self.build(csv_extra="", entry="", schemes=schemes)["open"])


if __name__ == "__main__":
    unittest.main()
