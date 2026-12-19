"""Unit tests for the test channel's hypotheses (scripts/hypotheses.py, scripts/metadata.py,
schemas/metadata.schema.json, docs/test-channel.md).

Run with:
  python3 -m unittest discover -s tests -v
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from test_scripts import SAMPLE_CSV_KA, SAMPLE_CSV_KA_FR, SAMPLE_SIDECAR, SCHEMAS, SCRIPTS, md, write_tree

hy = md.hy

# A read-only message of one register (274: check byte 09, address 12 01).
CSV_MODE = "r,ka,,Mode,operating mode; hypothesis of the test channel,,15,5022,091201,value,,UIN,,,,mode\n"
CSV_MODE_W = "w,ka,,Mode,operating mode; hypothesis of the test channel,,15,5023,091201,value,,UIN,,,,mode\n"

ENTRY = """
[[entry]]
circuits = ["ka"]
message = "Mode"
menu = "settings"
kind = "setting"
label = { en = "Operating mode", fr = "Mode de fonctionnement" }
status = "hypothesis"
hypothesis = "h001"
evidence = []
"""

RECORD = """
[[hypothesis]]
id = "h001"
status = "{status}"
batch = 1
circuits = ["ka"]
message = "{message}"
register = {register}
claim = "Register 274 holds the operating mode of the system manager."
sources = [
  {{ kind = "{kind}", ref = "evidence/register-candidates.csv", note = "the form's list" }},
]
expect = {{ values = {{ 11 = "Automatic" }}, read_here = "11" }}
compare = {{ what = "operating mode on the display", level = "display" }}
targets = {{ devices = ["WCM-KA system manager"], software = ["any"] }}
{extra}
"""


def record(status="open", message="Mode", register=274, kind="vendor-tool", extra=""):
    return RECORD.format(status=status, message=message, register=register, kind=kind, extra=extra)


class TestHypotheses(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.ev_dir = os.path.join(self.root, "evidence")
        os.makedirs(self.ev_dir)
        with open(os.path.join(self.ev_dir, "sample.md"), "w", encoding="utf-8") as f:
            f.write("BlockingTime PumpState\n")
        self.en_tree = os.path.join(self.root, "en")
        self.fr_tree = os.path.join(self.root, "fr")
        self.sidecar = os.path.join(self.root, "weishaupt.toml")
        self.records = os.path.join(self.root, "hypotheses.toml")
        self.orig_ev = md.EVIDENCE
        md.EVIDENCE = self.ev_dir

    def tearDown(self):
        md.EVIDENCE = self.orig_ev
        self.tmp.cleanup()

    def write(self, csv_extra=CSV_MODE, entry=ENTRY, records=None):
        write_tree(self.en_tree, SAMPLE_CSV_KA + csv_extra)
        write_tree(self.fr_tree, SAMPLE_CSV_KA_FR + csv_extra)
        with open(self.sidecar, "w", encoding="utf-8") as f:
            f.write(SAMPLE_SIDECAR + entry)
        with open(self.records, "w", encoding="utf-8") as f:
            f.write(record() if records is None else records)

    def problems(self, channel, **kw):
        self.write(**kw)
        env = {"HYPOTHESES_FILE": self.records}
        if channel:
            env["DEFS_CHANNEL"] = channel
        with patch.dict(os.environ, env):
            if not channel:
                os.environ.pop("DEFS_CHANNEL", None)
            msgs, _, _ = md.read_tree(self.en_tree)
            return md.resolve(md.load(self.sidecar), msgs)[1]

    def assertProblem(self, problems, text):
        self.assertTrue(any(text in p for p in problems), problems)

    # --- the gate ---------------------------------------------------------------------------

    def test_test_channel_takes_a_hypothesis(self):
        self.assertEqual(self.problems("test"), [])

    def test_stable_channel_refuses_a_hypothesis(self):
        self.assertProblem(self.problems(None), "a hypothesis on the stable channel")
        self.assertProblem(self.problems("stable"), "a hypothesis on the stable channel")

    def test_unknown_channel(self):
        self.assertProblem(self.problems("beta"), "DEFS_CHANNEL is 'beta'")

    def test_stable_channel_without_hypotheses_is_unchanged(self):
        # open records in the workbench do not concern a stable branch that has none
        self.assertEqual(self.problems(None, csv_extra="", entry=""), [])

    def test_only_a_hypothesis_may_have_no_evidence(self):
        entry = ENTRY.replace('status = "hypothesis"\nhypothesis = "h001"\n', "")
        self.assertProblem(self.problems("test", entry=entry), "no evidence record")

    # --- read only ----------------------------------------------------------------------------

    def test_a_written_message_is_refused(self):
        self.assertProblem(self.problems("test", csv_extra=CSV_MODE + CSV_MODE_W), "with a write line")

    def test_write_conditions_are_refused(self):
        entry = ENTRY + '[entry.write]\nsource = "ff"\nrisk = "comfort"\nproof = "captured"\n'
        self.assertProblem(self.problems("test", entry=entry), "no write conditions")

    def test_a_register_that_needs_a_write_is_refused(self):
        csv = "r,ka,,Mode,history entry,,15,5022,009a0b,value,,UIN,,,,mode\n"  # register 2970
        p = self.problems("test", csv_extra=csv, records=record(register=2970))
        self.assertProblem(p, "answered only after a write of the tool")
        self.assertProblem(p, "needs a write of the tool first")

    def test_register_must_match_the_record(self):
        self.assertProblem(self.problems("test", records=record(register=275)), "hypothesis h001 says 275")

    # --- records ------------------------------------------------------------------------------

    def test_record_must_name_the_same_message(self):
        self.assertProblem(self.problems("test", records=record(message="Other")), "hypothesis h001 ['ka']/Other")

    def test_unknown_record(self):
        self.assertProblem(self.problems("test", records=""), "is not a record of")

    def test_open_record_on_no_entry(self):
        recs = record() + record().replace('"h001"', '"h002"', 1)
        self.assertProblem(self.problems("test", records=recs), "hypothesis h002 is open and on no entry")

    def test_a_primary_source_is_required(self):
        self.assertProblem(self.problems("test", records=record(kind="bus-read")), "sources: none of vendor-tool")

    def test_a_closed_record_needs_its_outcome_and_leaves_the_sidecar(self):
        p = self.problems("test", records=record(status="confirmed"))
        self.assertProblem(p, "outcome: {date, evidence}")
        self.assertProblem(p, "hypothesis h001 is confirmed: promote or drop the entry")
        done = record(status="refuted", extra='outcome = { date = "2026-12-20", evidence = "operating-mode", '
                                               'summary = "the panel showed another list" }')
        self.assertEqual(self.problems("test", csv_extra="", entry="", records=done), [])

    def test_the_workbench_records_pass(self):
        records, bad = hy.load(hy.DEFAULT_FILE)
        self.assertEqual(bad, [])
        self.assertTrue(records)
        self.assertTrue(all(h["register"] not in hy.NEEDS_WRITE for h in records.values()))

    # --- the built file -------------------------------------------------------------------------

    def build(self, channel):
        self.write()
        out = os.path.join(self.root, "meta.json")
        env = dict(os.environ, EVIDENCE_DIR=self.ev_dir, HYPOTHESES_FILE=self.records)
        env.pop("DEFS_CHANNEL", None)
        if channel:
            env["DEFS_CHANNEL"] = channel
        r = subprocess.run([sys.executable, os.path.join(SCRIPTS, "metadata.py"), "build", self.sidecar,
                            self.en_tree, out, "--version", "1.0.0-test.1", "--commit", "abcdef1",
                            "--lang", f"fr={self.fr_tree}"], capture_output=True, text=True, env=env)
        return r, out

    def test_build_on_the_test_channel(self):
        r, out = self.build("test")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(out, encoding="utf-8") as f:
            doc = json.load(f)
        self.assertEqual(doc["definitions"]["channel"], "test")
        m = doc["messages"]["ka/Mode"]
        self.assertEqual(m["status"], "hypothesis")
        self.assertEqual(m["evidence"], [])
        self.assertEqual(m["hypothesis"]["id"], "h001")
        self.assertEqual(m["hypothesis"]["register"], 274)
        self.assertEqual(m["hypothesis"]["sources"], [{"kind": "vendor-tool", "note": "the form's list"}])
        self.assertEqual(doc["open"]["hypotheses"], ["ka/Mode"])
        self.assertNotIn("status", doc["messages"]["ka/PumpState"])
        v = subprocess.run([sys.executable, os.path.join(SCRIPTS, "validate-schema.py"),
                            os.path.join(SCHEMAS, "metadata.schema.json"), out], capture_output=True, text=True)
        self.assertEqual(v.returncode, 0, v.stdout + v.stderr)

    def test_build_on_the_stable_channel_fails(self):
        r, out = self.build(None)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("a hypothesis on the stable channel", r.stdout)
        self.assertFalse(os.path.exists(out))


class TestReportSection(unittest.TestCase):
    """The section `hypotheses` the bridge adds to the installation report on the test channel."""

    SECTION = {"channel": "test", "label": "test channel: hypotheses, not established", "definitions": "3.9.0-test.1",
               "read": 1, "entries": [
                   {"key": "ka/OperatingMode", "id": "h001", "address": "15", "register": 274,
                    "claim": "Register 274 holds the operating mode.", "expect": {"values": {"11": "Automatic"}},
                    "compare": {"what": "operating mode"}, "telegram": "15502203091201",
                    "at": "2026-12-19T10:00:00+00:00", "sent": "15502203091201", "decoded": "11",
                    "answer": "020b00", "error": None},
                   {"key": "em2/RoomThermostatFunction", "id": "h002", "address": "51", "register": 2588,
                    "claim": None, "expect": None, "compare": None, "telegram": None, "decoded": None,
                    "answer": None, "error": "ebusd has no read definition of this message"}]}

    def validate(self, doc):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "report.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(doc, f)
            return subprocess.run([sys.executable, os.path.join(SCRIPTS, "validate-schema.py"),
                                   os.path.join(SCHEMAS, "installation-report.schema.json"), path],
                                  capture_output=True, text=True)

    def test_the_schema_takes_the_section(self):
        from test_report_to_profile import sample
        doc = sample("integration-nohex")
        self.assertEqual(self.validate(doc).returncode, 0)
        doc["raw"]["hypotheses"] = self.SECTION
        r = self.validate(doc)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        doc["raw"]["hypotheses"] = {**self.SECTION, "channel": "stable"}
        self.assertNotEqual(self.validate(doc).returncode, 0)


if __name__ == "__main__":
    unittest.main()
