"""Unit tests for absent_below (from 3.0.2): a threshold below which a field's reading means that
no value was sent (scripts/metadata.py, schemas/metadata.schema.json).

Run with:
  python3 -m unittest discover -s tests -v
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

from test_scripts import SAMPLE_CSV_KA, SAMPLE_CSV_KA_FR, SAMPLE_SIDECAR, SCHEMAS, SCRIPTS, md, write_tree

# A message of two fields (a field set) and one of a single field without range.
CSV_EXTRA = (
    "r,ka,,Exchange,exchange,,15,5014,,setpoint,,D2B,,0-90,°C,setpoint,roomtemp,,D2B,,,°C,room temperature\n"
    "r,ka,,Room,room,,15,5022,2900,value,,D2B,,,°C,room\n"
)

ENTRIES = """
[fields.exchange]
setpoint = { label = { en = "Setpoint", fr = "Consigne" }, kind = "live" }
roomtemp = { label = { en = "Room", fr = "Ambiance" }, kind = "live", absent_below = -50.0 }

[[entry]]
circuits = ["ka"]
message = "Exchange"
menu = "settings"
kind = "live"
fields = "exchange"
compose = false
label = { en = "Exchange", fr = "Échange" }
evidence = ["sample"]

[[entry]]
circuits = ["ka"]
message = "Room"
menu = "settings"
kind = "live"
label = { en = "Room temperature", fr = "Température ambiante" }
absent_below = -50
evidence = ["sample"]
"""


class TestAbsentBelow(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.en_tree = os.path.join(self.root, "en")
        self.fr_tree = os.path.join(self.root, "fr")
        self.ev_dir = os.path.join(self.root, "evidence")
        os.makedirs(self.ev_dir)
        with open(os.path.join(self.ev_dir, "sample.md"), "w", encoding="utf-8") as f:
            f.write("BlockingTime PumpState Exchange Room\n")
        write_tree(self.en_tree, SAMPLE_CSV_KA + CSV_EXTRA)
        write_tree(self.fr_tree, SAMPLE_CSV_KA_FR + CSV_EXTRA)
        self.sidecar = os.path.join(self.root, "weishaupt.toml")
        self.orig_ev = md.EVIDENCE
        md.EVIDENCE = self.ev_dir

    def tearDown(self):
        md.EVIDENCE = self.orig_ev
        self.tmp.cleanup()

    def write(self, extra, base=SAMPLE_SIDECAR):
        with open(self.sidecar, "w", encoding="utf-8") as f:
            f.write(base + extra)

    def problems(self, extra, base=SAMPLE_SIDECAR):
        self.write(extra, base)
        msgs, _, _ = md.read_tree(self.en_tree)
        return md.resolve(md.load(self.sidecar), msgs)[1]

    def assertProblem(self, extra, text, base=SAMPLE_SIDECAR):
        p = self.problems(extra, base)
        self.assertTrue(any(text in x for x in p), p)

    def assemble(self):
        msgs, _, _ = md.read_tree(self.en_tree)
        side = md.load(self.sidecar)
        return md.assemble(side, msgs, md.resolve(side, msgs)[0], {"en": msgs})

    def test_valid_passes_and_is_emitted_as_float(self):
        self.assertEqual(self.problems(ENTRIES), [])
        doc = self.assemble()
        ex = {f["name"]: f for f in doc["messages"]["ka/Exchange"]["fields"]}
        self.assertEqual(ex["roomtemp"]["absent_below"], -50.0)
        self.assertNotIn("absent_below", ex["setpoint"])
        self.assertNotIn("absent", ex["roomtemp"])
        room = doc["messages"]["ka/Room"]["fields"][0]
        self.assertEqual(room["absent_below"], -50.0)
        self.assertIsInstance(room["absent_below"], float)

    def test_without_the_key_the_output_has_none(self):
        self.assertEqual(self.problems(ENTRIES.replace(", absent_below = -50.0", "")
                                       .replace("absent_below = -50\n", "")), [])
        doc = self.assemble()
        self.assertFalse(any("absent_below" in f for m in doc["messages"].values() for f in m["fields"]))

    def test_must_be_a_number(self):
        self.assertProblem(ENTRIES.replace("absent_below = -50.0", 'absent_below = "-50"'),
                           "absent_below must be a number")
        self.assertProblem(ENTRIES.replace("absent_below = -50\n", "absent_below = true\n"),
                           "absent_below must be a number")

    def test_entry_of_several_fields_fails(self):
        self.assertProblem(ENTRIES.replace('fields = "exchange"', 'fields = "exchange"\nabsent_below = -50'),
                           "absent_below on the entry needs a message of one field")

    def test_bound_at_or_above_threshold_fails(self):
        self.assertProblem(ENTRIES.replace("setpoint = { label", "setpoint = { absent_below = 0.0, label"),
                           "has the lower bound 0")
        self.assertEqual(self.problems(ENTRIES.replace("setpoint = { label", "setpoint = { absent_below = 1.0, label")), [])

    def test_value_list_fails(self):
        base = SAMPLE_SIDECAR.replace('label = { en = "Pump state"', 'absent_below = 0\nlabel = { en = "Pump state"')
        self.assertProblem(ENTRIES, "has a value list", base)

    def test_build_matches_schema(self):
        self.write(ENTRIES)
        out = os.path.join(self.root, "meta.json")
        env = dict(os.environ, EVIDENCE_DIR=self.ev_dir)
        r = subprocess.run([sys.executable, os.path.join(SCRIPTS, "metadata.py"), "build", self.sidecar,
                            self.en_tree, out, "--version", "3.0.2", "--commit", "abcdef1",
                            "--lang", f"fr={self.fr_tree}"], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(out, encoding="utf-8") as fh:
            doc = json.load(fh)
        self.assertEqual(doc["messages"]["ka/Room"]["fields"][0]["absent_below"], -50.0)
        v = subprocess.run([sys.executable, os.path.join(SCRIPTS, "validate-schema.py"),
                            os.path.join(SCHEMAS, "metadata.schema.json"), out], capture_output=True, text=True)
        self.assertEqual(v.returncode, 0, v.stdout + v.stderr)


if __name__ == "__main__":
    unittest.main()
