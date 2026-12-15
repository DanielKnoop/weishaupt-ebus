"""Unit tests for the heating curves of the metadata (scripts/metadata.py, schemas/metadata.schema.json),
and a recomputation of the pairs of evidence/heating-curve.md with the formula the sidecar publishes.

Run with:
  python3 -m unittest discover -s tests -v
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

from test_scripts import ROOT, SAMPLE_CSV_KA, SAMPLE_CSV_KA_FR, SAMPLE_SIDECAR, SCHEMAS, SCRIPTS, md, write_tree

# Three one-field messages of the sample circuit stand in for the inputs.
CSV_CURVE = (
    "r,ka,,Slope,slope,,15,5022,2700,value,,UIN,10,,,slope\n"
    "r,ka,,Outside,outside,,15,5022,2800,value,,SIN,10,,°C,outside\n"
    "r,ka,,Room,room,,15,5022,2900,value,,UIN,10,,°C,room\n"
    "r,ka,,Flow,flow,,15,5022,2a00,value,,SIN,10,,°C,flow\n"
)

SIDECAR_CURVE_ENTRIES = """
[[entry]]
circuits = ["ka"]
pattern = "Slope|Outside|Room|Flow"
count = 4
menu = "settings"
kind = "live"
label = { en = "Curve input", fr = "Entrée de la courbe" }
evidence = ["sample"]
"""

FORMULA = """
[curve_formulas.wcm_curve_empirical_1]
label = { en = "Heating curve", fr = "Courbe de chauffe" }
expression = "flow = room + c0 + slope * (a*x + b*x^2 + c*x^3), x = room - outside"
c0 = { below_slope_10 = 0.0, from_slope_10 = 6.99 }
a = 0.12704
b = -0.0015740
c = 0.0000105244
established = { slope = [19.0, 21.0], x = [-3.8, 18.8] }
chart = { slope = [2.5, 22.5], x = [5.0, 55.0], flow_max = 90.0 }
not_established = ["slope_scaling", "changeover"]
evidence = ["curve"]
status = "accepted"
date = "2026-12-15"
"""

CURVE = """
[curves.ka]
formula = "wcm_curve_empirical_1"
slope = "ka/Slope"
outside = "ka/Outside"
room = "ka/Room"
computed = "ka/Flow"
flow_min = "ka/BlockingTime"
"""

EVIDENCE = "# Curve\nThe formula wcm_curve_empirical_1.\n"


class TestCurves(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.en_tree = os.path.join(self.root, "en")
        self.fr_tree = os.path.join(self.root, "fr")
        self.ev_dir = os.path.join(self.root, "evidence")
        os.makedirs(self.ev_dir)
        for name, text in (("sample", "BlockingTime PumpState\n"), ("curve", EVIDENCE)):
            with open(os.path.join(self.ev_dir, name + ".md"), "w", encoding="utf-8") as f:
                f.write(text)
        write_tree(self.en_tree, SAMPLE_CSV_KA + CSV_CURVE)
        write_tree(self.fr_tree, SAMPLE_CSV_KA_FR + CSV_CURVE)
        self.sidecar = os.path.join(self.root, "weishaupt.toml")
        self.orig_ev = md.EVIDENCE
        md.EVIDENCE = self.ev_dir

    def tearDown(self):
        md.EVIDENCE = self.orig_ev
        self.tmp.cleanup()

    def problems(self, extra):
        with open(self.sidecar, "w", encoding="utf-8") as f:
            f.write(SAMPLE_SIDECAR + SIDECAR_CURVE_ENTRIES + extra)
        msgs, _, _ = md.read_tree(self.en_tree)
        return md.resolve(md.load(self.sidecar), msgs)[1]

    def assertProblem(self, extra, text):
        p = self.problems(extra)
        self.assertTrue(any(text in x for x in p), p)

    def test_valid_curve_passes(self):
        self.assertEqual(self.problems(FORMULA + CURVE), [])

    def test_no_curve_keeps_output_without_new_keys(self):
        self.assertEqual(self.problems(""), [])
        msgs, _, _ = md.read_tree(self.en_tree)
        side = md.load(self.sidecar)
        data = md.assemble(side, msgs, md.resolve(side, msgs)[0], {"en": msgs})
        self.assertNotIn("curves", data)
        self.assertNotIn("curve_formulas", data)

    def test_build_emits_curves_and_matches_schema(self):
        with open(self.sidecar, "w", encoding="utf-8") as f:
            f.write(SAMPLE_SIDECAR + SIDECAR_CURVE_ENTRIES + FORMULA + CURVE)
        out = os.path.join(self.root, "meta.json")
        env = dict(os.environ, EVIDENCE_DIR=self.ev_dir)
        r = subprocess.run([sys.executable, os.path.join(SCRIPTS, "metadata.py"), "build", self.sidecar,
                            self.en_tree, out, "--version", "1.0.0", "--commit", "abcdef1",
                            "--lang", f"fr={self.fr_tree}"], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("curves ka (wcm_curve_empirical_1)", r.stdout)
        with open(out, encoding="utf-8") as fh:
            doc = json.load(fh)
        f = doc["curve_formulas"]["wcm_curve_empirical_1"]
        self.assertEqual(f["c0"], {"below_slope_10": 0.0, "from_slope_10": 6.99})
        self.assertEqual(f["established"], {"slope": [19.0, 21.0], "x": [-3.8, 18.8]})
        self.assertEqual(f["chart"]["flow_max"], 90.0)
        self.assertEqual(f["status"], "accepted")
        self.assertEqual(doc["curves"]["ka"], {"device": "manager", "formula": "wcm_curve_empirical_1",
                                               "slope": "ka/Slope", "outside": "ka/Outside", "room": "ka/Room",
                                               "computed": "ka/Flow", "flow_min": "ka/BlockingTime"})
        v = subprocess.run([sys.executable, os.path.join(SCRIPTS, "validate-schema.py"),
                            os.path.join(SCHEMAS, "metadata.schema.json"), out], capture_output=True, text=True)
        self.assertEqual(v.returncode, 0, v.stdout + v.stderr)

    def test_formula_needs_every_part(self):
        self.assertProblem(FORMULA.replace(', fr = "Courbe de chauffe"', "") + CURVE, "label needs")
        self.assertProblem(FORMULA.replace("a = 0.12704\n", "") + CURVE, "a must be a number")
        self.assertProblem(FORMULA.replace("below_slope_10 = 0.0, ", "") + CURVE, "c0 =")
        self.assertProblem(FORMULA.replace("x = [-3.8, 18.8]", "x = [18.8, -3.8]") + CURVE, "established =")
        self.assertProblem(FORMULA.replace(", flow_max = 90.0", ", top = 90.0") + CURVE, "chart =")
        self.assertProblem(FORMULA.replace('["slope_scaling", "changeover"]', "[]") + CURVE, "not_established")
        self.assertProblem(FORMULA.replace('date = "2026-12-15"\n', "") + CURVE, "day of the acceptance")
        self.assertProblem(FORMULA.replace("expression = ", "formula_text = ") + CURVE, "unknown keys")

    def test_formula_evidence_must_name_it(self):
        self.assertProblem(FORMULA.replace('evidence = ["curve"]', 'evidence = ["sample"]') + CURVE,
                           "does not name wcm_curve_empirical_1")
        self.assertProblem(FORMULA.replace('evidence = ["curve"]', 'evidence = ["missing"]') + CURVE,
                           "is not under evidence/")

    def test_curve_inputs_are_checked(self):
        self.assertProblem(FORMULA + CURVE.replace('computed = "ka/Flow"\n', ""), "needs the input computed")
        self.assertProblem(FORMULA + CURVE.replace('"ka/Outside"', '"ka/Nothing"'), "is not a published message")
        self.assertProblem(FORMULA + CURVE.replace("flow_min", "flow_floor"), "is not an input of a curve")
        self.assertProblem(FORMULA + CURVE.replace('formula = "wcm_curve_empirical_1"', 'formula = "other"'),
                           "is not in [curve_formulas]")
        self.assertProblem(FORMULA + CURVE.replace("[curves.ka]", "[curves.zz]"), "no such circuit")


class TestCurveRecord(unittest.TestCase):
    """The formula reproduces every pair of the record within 0.2 K."""

    def test_pairs_of_the_record(self):
        with open(os.path.join(ROOT, "evidence", "heating-curve.md"), encoding="utf-8") as f:
            text = f.read()
        c0, a, b, c = 6.99, 0.12704, -0.0015740, 0.0000105244
        n = 0
        for block in re.finditer(r"\*\*fs\d \(slope ([\d.]+)\), \d+ pairs\*\*\n\n((?:\|.*\n)+)", text):
            slope = float(block.group(1))
            for row in block.group(2).splitlines()[2:]:
                room, outside, _, flow = (float(v) for v in row.strip("|").split("|")[:4])
                x = room - outside
                computed = room + (c0 if slope >= 10 else 0.0) + slope * (a * x + b * x * x + c * x ** 3)
                self.assertLess(abs(flow - computed), 0.2, row)
                n += 1
        self.assertEqual(n, 87)


if __name__ == "__main__":
    unittest.main()
