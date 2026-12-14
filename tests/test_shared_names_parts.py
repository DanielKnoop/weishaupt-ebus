"""Unit tests for two checks of the metadata (scripts/metadata.py, schemas/metadata.schema.json):
names that devices of one type share (`shared_names`), and messages that continue a member of a
family (`part_of`), first used by the fault history of the oil boiler WTC-OB.

Run with:
  python3 -m unittest discover -s tests -v
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

from test_scripts import SCHEMAS, SCRIPTS, md

HEADER = "type,circuit,level,name,comment,qq,zz,pbsb,id,*name,part,type,divisor/values,range,unit,comment\n"

CSV_BC1 = HEADER + """r,bc1,,SupplyTemp,flow temperature,,08,5022,0e00,value,,D2C,,,°C,
"""

CSV_OB = HEADER + """r,ob,,SupplyTemp,flow temperature,,08,5022,0d00,value,,D2C,,,°C,
r,ob,,FaultHistoryPointer,pointer,,08,5000,1006,value,,UCH,,,,
r,ob,,FaultHistoryEntry1,entry 1,,08,5000,4406,number,,UCH,,,,,kind,,UCH,0=warning;1=fault,,,
r,ob,,FaultHistoryEntry1Values,entry 1 values,,08,5000,d006,supplytemp,,UCH,,,°C,
r,ob,,FaultHistoryEntry2,entry 2,,08,5000,4407,number,,UCH,,,,,kind,,UCH,0=warning;1=fault,,,
r,ob,,FaultHistoryEntry2Values,entry 2 values,,08,5000,d007,supplytemp,,UCH,,,°C,
"""

HEAD = """schema = 1

[status]
menus = "accepted"
labels = "accepted"
values = "accepted"
date = "2026-12-14"

[values]
warning = { en = "Warning", fr = "Alarme" }
fault = { en = "Fault", fr = "Défaut" }

[devices.boiler1]
type = "boiler"
circuits = ["bc1"]
label = { en = "Boiler 1", fr = "Chaudière 1" }

[devices.oil-boiler]
type = "%s"
circuits = ["ob"]
label = { en = "Oil boiler", fr = "Chaudière fioul" }

[menus.boiler.info]
label = { en = "Info", fr = "Info" }
source = "manual p. 1"

[menus.oil_boiler.info]
label = { en = "Info", fr = "Info" }
source = "manual p. 2"

[menus.oil_boiler.faults]
label = { en = "Fault history", fr = "Mémoire de défauts" }
source = "manual p. 3"

[fields.history]
number = { label = { en = "Fault number", fr = "Numéro de défaut" } }
kind = { label = { en = "Fault or warning", fr = "Défaut ou alarme" } }

[[entry]]
circuits = ["bc1"]
message = "SupplyTemp"
kind = "live"
menu = "info"
label = { en = "Flow temperature (i35)", fr = "Température de départ (i35)" }
evidence = ["rec"]

[[entry]]
circuits = ["ob"]
message = "SupplyTemp"
kind = "live"
menu = "info"
label = { en = "Flow temperature (i30)", fr = "Température de départ (i30)" }
evidence = ["rec"]

[[entry]]
circuits = ["ob"]
message = "FaultHistoryPointer"
kind = "diagnostic"
menu = "faults"
label = { en = "Most recent entry", fr = "Entrée la plus récente" }
evidence = ["rec"]

[[entry]]
circuits = ["ob"]
pattern = "FaultHistoryEntry(?P<n>[12])"
count = 2
kind = "diagnostic"
menu = "faults"
label = { en = "Entry {n}", fr = "Entrée {n}" }
family = "fault_history"
group_label = { en = "Fault history", fr = "Mémoire de défauts" }
pointer = { message = "FaultHistoryPointer", field = "value", base = 0, step = 1 }
fields = "history"
compose = true
evidence = ["rec"]
"""

PARTS = """
[[entry]]
circuits = ["ob"]
pattern = "FaultHistoryEntry(?P<n>[12])Values"
count = 2
kind = "diagnostic"
menu = "faults"
label = { en = "Entry {n}, values", fr = "Entrée {n}, valeurs" }
family = "fault_history"
part_of = "%s"
evidence = ["rec"]
"""


class TestSharedNamesAndParts(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.tree = os.path.join(self.root, "en")
        wolf = os.path.join(self.tree, "wolf")
        os.makedirs(wolf)
        for name, text in (("08.w.bc1.csv", CSV_BC1), ("08.w.ob.csv", CSV_OB)):
            with open(os.path.join(wolf, name), "w", encoding="utf-8") as f:
                f.write(text)
        self.ev_dir = os.path.join(self.root, "evidence")
        os.makedirs(self.ev_dir)
        with open(os.path.join(self.ev_dir, "rec.md"), "w", encoding="utf-8") as f:
            f.write("# Record\n")
        self.sidecar = os.path.join(self.root, "weishaupt.toml")
        self.orig_ev = md.EVIDENCE
        md.EVIDENCE = self.ev_dir

    def tearDown(self):
        md.EVIDENCE = self.orig_ev
        self.tmp.cleanup()

    def write(self, typ="oil_boiler", part="FaultHistoryEntry{n}"):
        text = HEAD % typ + (PARTS % part if part is not None else "")
        if typ == "boiler":  # the oil boiler's menus under the shared type
            text = text.replace("[menus.oil_boiler.info]", "[menus.boiler.info_ob]").replace(
                "[menus.oil_boiler.faults]", "[menus.boiler.faults]").replace(
                'circuits = ["ob"]\nmessage = "SupplyTemp"\nkind = "live"\nmenu = "info"',
                'circuits = ["ob"]\nmessage = "SupplyTemp"\nkind = "live"\nmenu = "info_ob"')
        with open(self.sidecar, "w", encoding="utf-8") as f:
            f.write(text)

    def resolve(self):
        msgs, _, _ = md.read_tree(self.tree)
        side = md.load(self.sidecar)
        resolved, bad = md.resolve(side, msgs)
        return side, msgs, resolved, bad

    def assemble(self):
        side, msgs, resolved, bad = self.resolve()
        self.assertEqual(bad, [])
        return md.assemble(side, msgs, resolved, {"en": msgs})

    def run_script(self, *args):
        env = dict(os.environ, EVIDENCE_DIR=self.ev_dir)
        return subprocess.run([sys.executable, os.path.join(SCRIPTS, "metadata.py"), *args],
                              capture_output=True, text=True, env=env)

    # --- names shared by the devices of one type -------------------------------------------------

    def test_own_type_keeps_names_apart(self):
        self.write()
        self.assertEqual(md.shared_names(self.assemble()), [])

    def test_one_type_two_labels_fails(self):
        self.write(typ="boiler")
        clash = md.shared_names(self.assemble())
        self.assertEqual(len(clash), 1, clash)
        self.assertIn("boiler_supplytemp", clash[0])
        self.assertIn("Flow temperature (i35)", clash[0])

    def test_check_command_fails_on_shared_name(self):
        self.write(typ="boiler")
        r = self.run_script("check", self.sidecar, self.tree)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("boiler_supplytemp", r.stdout)

    def test_same_label_on_one_type_passes(self):
        self.write(typ="boiler")
        with open(self.sidecar, encoding="utf-8") as f:
            text = f.read().replace("(i30)", "(i35)")
        with open(self.sidecar, "w", encoding="utf-8") as f:
            f.write(text)
        self.assertEqual(md.shared_names(self.assemble()), [])

    # --- part_of ---------------------------------------------------------------------------------

    def test_part_continues_member_not_in_members(self):
        self.write()
        data = self.assemble()
        (g,) = [g for g in data["groups"] if g["family"] == "fault_history"]
        self.assertEqual(g["members"], ["ob/FaultHistoryEntry1", "ob/FaultHistoryEntry2"])
        self.assertEqual(g["pointer"], {"message": "FaultHistoryPointer", "field": "value", "base": 0, "step": 1})
        v = data["messages"]["ob/FaultHistoryEntry2Values"]
        self.assertEqual(v["part_of"], "ob/FaultHistoryEntry2")
        self.assertEqual((v["family"], v["group"], v["position"]), ("fault_history", "fault_history", {"n": 2}))
        self.assertNotIn("part_of", data["messages"]["ob/FaultHistoryEntry2"])

    def test_without_parts_output_has_no_part_of(self):
        self.write(part=None)
        with open(self.sidecar, "a", encoding="utf-8") as f:
            f.write(PARTS.replace('family = "fault_history"\npart_of = "%s"\n', ""))
        data = self.assemble()
        self.assertFalse(any("part_of" in m for m in data["messages"].values()))

    def test_part_of_other_position_fails(self):
        self.write(part="FaultHistoryEntry1")
        bad = self.resolve()[3]
        self.assertTrue(any("ob/FaultHistoryEntry2Values: part_of ob/FaultHistoryEntry1 must name a member" in b
                            for b in bad), bad)

    def test_part_of_missing_message_fails(self):
        self.write(part="FaultHistoryEntry{n}Missing")
        bad = self.resolve()[3]
        self.assertTrue(any("is not another message with metadata" in b for b in bad), bad)

    def test_part_of_needs_family(self):
        self.write()
        with open(self.sidecar, encoding="utf-8") as f:
            text = f.read()
        head, tail = text.rsplit("[[entry]]", 1)
        with open(self.sidecar, "w", encoding="utf-8") as f:
            f.write(head + "[[entry]]" + tail.replace('family = "fault_history"\n', ""))
        bad = self.resolve()[3]
        self.assertTrue(any("part_of is a message name" in b for b in bad), bad)

    def test_build_matches_schema(self):
        self.write()
        out = os.path.join(self.root, "meta.json")
        r = self.run_script("build", self.sidecar, self.tree, out, "--version", "2.4.0", "--commit", "abcdef1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(out, encoding="utf-8") as f:
            doc = json.load(f)
        self.assertEqual(doc["devices"]["oil-boiler"]["type"], "oil_boiler")
        v = subprocess.run([sys.executable, os.path.join(SCRIPTS, "validate-schema.py"),
                            os.path.join(SCHEMAS, "metadata.schema.json"), out], capture_output=True, text=True)
        self.assertEqual(v.returncode, 0, v.stdout + v.stderr)


if __name__ == "__main__":
    unittest.main()
