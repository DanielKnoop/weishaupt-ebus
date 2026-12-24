"""Unit tests for the hypotheses and the ebusd levels (scripts/hypotheses.py, scripts/metadata.py,
schemas/metadata.schema.json, docs/hypotheses.md).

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
  {answer}
]
expect = {{ values = {{ 11 = "Automatic" }}, read_here = "11" }}
compare = {{ what = "operating mode on the display", level = "display" }}
targets = {{ devices = ["WCM-KA system manager"], software = ["any"] }}
{extra}
"""


ANSWER = '{ kind = "bus-read", ref = "evidence/ebusd-test-session-2026-12-18.md", note = "answered 0b 00" },'


def record(status="open", message="Mode", register=274, kind="vendor-tool", extra="", answer=ANSWER):
    return RECORD.format(status=status, message=message, register=register, kind=kind, extra=extra,
                         answer=answer)


class TestHypotheses(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.ev_dir = os.path.join(self.root, "evidence")
        os.makedirs(self.ev_dir)
        with open(os.path.join(self.ev_dir, "sample.md"), "w", encoding="utf-8") as f:
            f.write("BlockingTime PumpState\n")
        with open(os.path.join(self.ev_dir, "ebusd-test-session-2026-12-18.md"), "w", encoding="utf-8") as f:
            f.write("Params\n")
        self.en_tree = os.path.join(self.root, "en")
        self.fr_tree = os.path.join(self.root, "fr")
        self.sidecar = os.path.join(self.root, "weishaupt.toml")
        self.records = os.path.join(self.root, "hypotheses.toml")
        self.orig_ev = md.EVIDENCE
        md.EVIDENCE = self.ev_dir

    def tearDown(self):
        md.EVIDENCE = self.orig_ev
        self.tmp.cleanup()

    def write(self, csv_extra=None, entry=ENTRY, records=None):
        if csv_extra is None:
            csv_extra = self.leveled()
        write_tree(self.en_tree, SAMPLE_CSV_KA + csv_extra)
        write_tree(self.fr_tree, SAMPLE_CSV_KA_FR + csv_extra)
        with open(self.sidecar, "w", encoding="utf-8") as f:
            f.write(SAMPLE_SIDECAR + entry)
        with open(self.records, "w", encoding="utf-8") as f:
            f.write(record() if records is None else records)

    def problems(self, **kw):
        self.write(**kw)
        with patch.dict(os.environ, {"HYPOTHESES_FILE": self.records}):
            msgs, _, _ = md.read_tree(self.en_tree)
            return md.resolve(md.load(self.sidecar), msgs)[1]

    def assertProblem(self, problems, text):
        self.assertTrue(any(text in p for p in problems), problems)

    # --- the gate ---------------------------------------------------------------------------

    def test_unleveled_hypothesis_is_refused(self):
        self.assertProblem(self.problems(csv_extra=CSV_MODE), "a hypothesis needs the level NOT_YET_CONFIRMED")

    def test_without_hypotheses_is_unchanged(self):
        # open records in the workbench do not concern a branch that has none
        self.assertEqual(self.problems(csv_extra="", entry=""), [])

    def test_only_a_hypothesis_may_have_no_evidence(self):
        entry = ENTRY.replace('status = "hypothesis"\nhypothesis = "h001"\n', "")
        self.assertProblem(self.problems(entry=entry), "no evidence record")

    # --- read only ----------------------------------------------------------------------------

    def test_a_written_message_is_refused(self):
        self.assertProblem(self.problems(csv_extra=self.leveled() + CSV_MODE_W), "with a write line")

    def test_write_conditions_are_refused(self):
        entry = ENTRY + '[entry.write]\nsource = "ff"\nrisk = "comfort"\nproof = "captured"\n'
        self.assertProblem(self.problems(entry=entry), "no write conditions")

    def test_a_register_that_needs_a_write_is_refused(self):
        csv = "r,ka,NOT_YET_CONFIRMED,Mode,history entry,,15,5022,009a0b,value,,UIN,,,,mode\n"  # register 2970
        p = self.problems(csv_extra=csv, records=record(register=2970))
        self.assertProblem(p, "answered only after a write of the tool")
        self.assertProblem(p, "needs a write of the tool first")

    def test_register_must_match_the_record(self):
        self.assertProblem(self.problems(records=record(register=275)), "hypothesis h001 says 275")

    # --- records ------------------------------------------------------------------------------

    # --- memory ranges (50 00), from 4.0.0 ----------------------------------------------------

    MEM_CSV = "r,ka,NOT_YET_CONFIRMED,Mode,manufacturer block; hypothesis,,15,5000,c6b202,value,,UCH,,,,\n"

    def mem_record(self, memory):
        return record().replace("register = 274", "memory = " + memory)

    def test_a_memory_range_is_taken(self):
        recs = self.mem_record('{ area = "eeprom", address = 0x02, length = 12 }')
        self.assertEqual(self.problems(csv_extra=self.MEM_CSV, records=recs), [])

    def test_a_memory_range_must_match_the_message(self):
        recs = self.mem_record('{ area = "eeprom", address = 0x02, length = 11 }')
        self.assertProblem(self.problems(csv_extra=self.MEM_CSV, records=recs), "other memory bytes")
        recs = self.mem_record('{ area = "ram", address = 0x02, length = 12 }')
        self.assertProblem(self.problems(csv_extra=self.MEM_CSV, records=recs), "other memory bytes")

    def test_a_memory_record_on_a_register_read(self):
        recs = self.mem_record('{ area = "ram", address = 0x21, length = 1, mask = 0x02 }')
        self.assertProblem(self.problems(records=recs), "no memory read")

    def test_register_and_memory_exclude_each_other(self):
        both = record(extra='memory = { area = "ram", address = 0x21, length = 1 }')
        self.assertProblem(hy.record_problems(__import__("tomllib").loads(both)["hypothesis"][0]), "one of the two")

    def test_a_mask_needs_a_single_byte(self):
        self.assertProblem(hy.memory_problems({"area": "ram", "address": 0x20, "length": 2, "mask": 2}),
                           "a range of one byte")

    def test_memory_of_reads_items_and_the_high_byte(self):
        self.assertEqual(hy.memory_of({"ids": {"r": "5000c6b202"}}), {(2, a) for a in range(0x02, 0x0e)})

    def test_register_of_the_two_reads(self):
        # 50 22: check byte, low, high; 09 02: low, high, length 02 (ff 35 09 02 03 be 02 02 reads 702)
        self.assertEqual(hy.register_of({"ids": {"r": "5022701a0a"}}), 0x0a1a)
        self.assertEqual(hy.register_of({"ids": {"r": "0902be0202"}}), 702)
        self.assertEqual(hy.register_of({"ids": {"r": "0902050002"}}), 5)
        self.assertIsNone(hy.register_of({"ids": {"r": "090205000204"}}))
        self.assertEqual(hy.memory_of({"ids": {"r": "500035012101 25".replace(" ", "")}}), {(1, 0x21), (1, 0x25)})
        self.assertEqual(hy.memory_of({"ids": {"r": "5000d40601d2d8"}}), {(2, a) for a in range(0x1d8, 0x1e6)})
        self.assertIsNone(hy.memory_of({"ids": {"r": "5022091201"}}))

    def test_memory_of_reads_the_solar_controller_ram(self):
        self.assertEqual(hy.memory_of({"ids": {"r": "090036f502"}}), {(1, 0xf536), (1, 0xf537)})

    def test_a_report_counts_as_an_answer_only_with_its_bytes(self):
        def problems(answer):
            source = f'{{ kind = "report", ref = "evidence/sol-identification.md", note = "read zero"{answer} }},'
            return hy.record_problems(__import__("tomllib").loads(record(answer=source))["hypothesis"][0])
        self.assertProblem(problems(""), "no answer on record")
        self.assertProblem(problems(', answer = "zero"'), "sources[2].answer")
        self.assertEqual(problems(', answer = "00 00"'), [])

    # --- decodes: an answer on record, or unread for a memory item (owner, 2026-12-20) ---------

    EST_CSV = "r,ka,,Params,parameters,,15,5000,c6b202,value,,UCH,,,,\n"
    EST_ENTRY = """
[[entry]]
circuits = ["ka"]
message = "Params"
menu = "settings"
kind = "setting"
label = { en = "Parameters", fr = "Paramètres" }
evidence = ["ebusd-test-session-2026-12-18"]
"""
    UNREAD_CSV = "r,ka,NOT_YET_CONFIRMED,Mode,demand bit; hypothesis,,15,5000,7d0121,value,,UCH,,,,\n"
    UNREAD = 'unread = { established = "Params", evidence = "ebusd-test-session-2026-12-18", note = "never read" }'

    def unread_record(self, unread=UNREAD, memory='{ area = "ram", address = 0x21, length = 1 }'):
        return record(answer="", extra=unread).replace("register = 274", "memory = " + memory)

    def test_a_record_without_an_answer_is_refused(self):
        self.assertProblem(hy.record_problems(__import__("tomllib").loads(record(answer=""))["hypothesis"][0]),
                           "no answer on record")

    def test_an_unread_memory_item_leans_on_the_established_read(self):
        p = self.problems(csv_extra=self.EST_CSV + self.UNREAD_CSV, entry=ENTRY + self.EST_ENTRY,
                          records=self.unread_record())
        self.assertEqual(p, [])

    def test_unread_needs_an_established_memory_read_with_its_evidence(self):
        csv = self.EST_CSV.replace("5000,c6b202", "5022,091201") + self.UNREAD_CSV
        p = self.problems(csv_extra=csv, entry=ENTRY + self.EST_ENTRY, records=self.unread_record())
        self.assertProblem(p, "no memory read (50 00)")
        rec = self.unread_record(self.UNREAD.replace("ebusd-test-session-2026-12-18", "wtc45a-third-party-data"))
        p = self.problems(csv_extra=self.EST_CSV + self.UNREAD_CSV, entry=ENTRY + self.EST_ENTRY, records=rec)
        self.assertProblem(p, "does not cite")
        p = self.problems(csv_extra=self.UNREAD_CSV, records=self.unread_record())
        self.assertProblem(p, "which is no message")

    def test_unread_only_on_memory_and_not_with_an_answer(self):
        tl = __import__("tomllib")
        rec = tl.loads(record(answer="", extra=self.UNREAD))["hypothesis"][0]
        self.assertProblem(hy.record_problems(rec), "only on a memory record")
        rec = tl.loads(self.unread_record().replace('{ kind = "vendor-tool"', ANSWER + '\n  { kind = "vendor-tool"'))["hypothesis"][0]
        self.assertProblem(hy.record_problems(rec), "drop unread")

    def test_record_must_name_the_same_message(self):
        self.assertProblem(self.problems(records=record(message="Other")), "hypothesis h001 ['ka']/Other")

    def test_unknown_record(self):
        self.assertProblem(self.problems(records=""), "is not a record of")

    def test_open_record_on_no_entry(self):
        recs = record() + record().replace('"h001"', '"h002"', 1)
        self.assertProblem(self.problems(records=recs), "hypothesis h002 is open and on no entry")

    def test_a_primary_source_is_required(self):
        self.assertProblem(self.problems(records=record(kind="bus-read")), "sources: none of vendor-tool")

    def test_a_closed_record_needs_its_outcome_and_leaves_the_sidecar(self):
        p = self.problems(records=record(status="confirmed"))
        self.assertProblem(p, "outcome: {date, evidence}")
        self.assertProblem(p, "hypothesis h001 is confirmed: promote or drop the entry")
        done = record(status="refuted", extra='outcome = { date = "2026-12-20", evidence = "operating-mode", '
                                               'summary = "the panel showed another list" }')
        self.assertEqual(self.problems(csv_extra="", entry="", records=done), [])

    def test_the_workbench_records_pass(self):
        records, bad = hy.load(hy.DEFAULT_FILE)
        self.assertEqual(bad, [])
        self.assertTrue(records)
        self.assertTrue(all(h.get("register") not in hy.NEEDS_WRITE for h in records.values()))

    # --- levels (AGENTS.md rule 3: a hypothesis on weishaupt at NOT_YET_CONFIRMED) -------------

    def leveled(self, csv=CSV_MODE):
        return csv.replace(",ka,,Mode,", ",ka,NOT_YET_CONFIRMED,Mode,")

    def install(self, kind="w"):
        """The sample's BlockingTime with the level install on its line of kind."""
        def patched(base):
            return base.replace(f"{kind},ka,,BlockingTime,", f"{kind},ka,install,BlockingTime,")
        return patched

    def problems_tree(self, transform, entry=ENTRY, csv_extra=None, side_patch=None):
        self.write(csv_extra=self.leveled() if csv_extra is None else csv_extra, entry=entry)
        for tree in (self.en_tree, self.fr_tree):
            path = os.path.join(tree, md.LOT, "15.w.ka.csv")
            with open(path, encoding="utf-8") as f:
                text = f.read()
            with open(path, "w", encoding="utf-8") as f:
                f.write(transform(text))
        if side_patch:
            with open(self.sidecar, encoding="utf-8") as f:
                text = f.read()
            with open(self.sidecar, "w", encoding="utf-8") as f:
                f.write(side_patch(text))
        with patch.dict(os.environ, {"HYPOTHESES_FILE": self.records}):
            msgs, _, _ = md.read_tree(self.en_tree)
            return md.resolve(md.load(self.sidecar), msgs)[1]

    def test_takes_a_leveled_hypothesis(self):
        self.assertEqual(self.problems(csv_extra=self.leveled()), [])

    def test_the_level_on_a_message_that_is_no_hypothesis(self):
        p = self.problems(csv_extra=self.leveled(), entry="")
        self.assertProblem(p, "ka/Mode: level NOT_YET_CONFIRMED on a message that is no hypothesis")

    def test_an_unknown_level(self):
        p = self.problems(csv_extra=CSV_MODE.replace(",ka,,Mode,", ",ka,expert,Mode,"))
        self.assertProblem(p, "level 'expert' on the r line")

    def test_install_on_the_write_line_of_a_regulation_setting(self):
        self.assertEqual(self.problems_tree(self.install("w")), [])

    def test_install_on_a_read_line(self):
        self.assertProblem(self.problems_tree(self.install("r")),
                           "ka/BlockingTime: level install on the r line")

    def test_install_on_a_comfort_setting(self):
        p = self.problems_tree(self.install("w"),
                               side_patch=lambda t: t.replace('risk = "regulation"', 'risk = "comfort"', 1))
        self.assertProblem(p, "level install on the write line of a setting of risk class comfort")

    def test_open_records_on_a_branch_with_hypotheses(self):
        recs = record() + record().replace('"h001"', '"h002"', 1)
        self.assertProblem(self.problems(csv_extra=self.leveled(), records=recs),
                           "hypothesis h002 is open and on no entry")

    # --- the built file -------------------------------------------------------------------------

    def build(self, csv_extra=CSV_MODE):
        self.write(csv_extra=csv_extra)
        out = os.path.join(self.root, "meta.json")
        env = dict(os.environ, EVIDENCE_DIR=self.ev_dir, HYPOTHESES_FILE=self.records)
        r = subprocess.run([sys.executable, os.path.join(SCRIPTS, "metadata.py"), "build", self.sidecar,
                            self.en_tree, out, "--version", "4.0.0", "--commit", "abcdef1",
                            "--lang", f"fr={self.fr_tree}"], capture_output=True, text=True, env=env)
        return r, out

    def test_build_fails_without_the_level(self):
        r, out = self.build(CSV_MODE)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("a hypothesis needs the level NOT_YET_CONFIRMED", r.stdout)
        self.assertFalse(os.path.exists(out))

    def test_build_with_the_levels(self):
        self.write(csv_extra=self.leveled())
        for tree in (self.en_tree, self.fr_tree):
            path = os.path.join(tree, md.LOT, "15.w.ka.csv")
            with open(path, encoding="utf-8") as f:
                text = f.read()
            with open(path, "w", encoding="utf-8") as f:
                f.write(text.replace("w,ka,,BlockingTime,", "w,ka,install,BlockingTime,"))
        out = os.path.join(self.root, "meta.json")
        env = dict(os.environ, EVIDENCE_DIR=self.ev_dir, HYPOTHESES_FILE=self.records)
        r = subprocess.run([sys.executable, os.path.join(SCRIPTS, "metadata.py"), "build", self.sidecar,
                            self.en_tree, out, "--version", "4.0.0", "--commit", "abcdef1",
                            "--lang", f"fr={self.fr_tree}"], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(out, encoding="utf-8") as f:
            doc = json.load(f)
        self.assertNotIn("channel", doc["definitions"])
        m = doc["messages"]["ka/Mode"]
        self.assertEqual((m["status"], m["level"]), ("hypothesis", "NOT_YET_CONFIRMED"))
        self.assertEqual(doc["messages"]["ka/BlockingTime"]["write"]["level"], "install")
        self.assertNotIn("level", doc["messages"]["ka/PumpState"])
        v = subprocess.run([sys.executable, os.path.join(SCRIPTS, "validate-schema.py"),
                            os.path.join(SCHEMAS, "metadata.schema.json"), out], capture_output=True, text=True)
        self.assertEqual(v.returncode, 0, v.stdout + v.stderr)


# An alternate path (level service): the pump state of the sample by the service read 09 02, a
# second request for the value PumpState reads.
CSV_ALT = "r,ka,service,PumpAlt,pump status by the service read,,15,0902,260002,value,,UCH,0=off;1=on,,,pump\n"

ENTRY_ALT = """
[[entry]]
circuits = ["ka"]
message = "PumpAlt"
menu = "settings"
kind = "live"
label = {{ en = "Pump (service read)", fr = "Pompe (lecture de service)" }}
alternate = {alternate}
evidence = ["sample"]
"""

ALT = '{ message = "PumpState", field = "value", part = "whole" }'


class TestAlternates(unittest.TestCase):
    """The level service on an alternate path (docs/hypotheses.md, "Alternate paths")."""
    setUp = TestHypotheses.setUp
    tearDown = TestHypotheses.tearDown
    write = TestHypotheses.write
    problems = TestHypotheses.problems
    assertProblem = TestHypotheses.assertProblem

    def alt(self, csv=CSV_ALT, alternate=ALT, entry=None):
        return self.problems(csv_extra=CSV_MODE.replace(",ka,,Mode,", ",ka,NOT_YET_CONFIRMED,Mode,") + csv,
                             entry=ENTRY + (ENTRY_ALT.format(alternate=alternate) if entry is None else entry))

    def test_an_alternate_path_is_taken(self):
        self.assertEqual(self.alt(), [])

    def test_service_without_alternate(self):
        entry = ENTRY_ALT.format(alternate=ALT).replace("alternate = " + ALT + "\n", "")
        self.assertProblem(self.alt(entry=entry), "ka/PumpAlt: level service on a message without `alternate`")

    def test_alternate_without_the_level(self):
        self.assertProblem(self.alt(csv=CSV_ALT.replace(",ka,service,", ",ka,,")),
                           "ka/PumpAlt: an alternate path carries the level service on every line")

    def test_alternate_is_read_only(self):
        w = CSV_ALT.replace("r,ka,service,PumpAlt", "w,ka,service,PumpAlt").replace(",0902,", ",0903,")
        self.assertProblem(self.alt(csv=CSV_ALT + w), "ka/PumpAlt: an alternate path is read only")

    def test_alternate_names_a_public_message_and_its_field(self):
        self.assertProblem(self.alt(alternate=ALT.replace("PumpState", "Pump")),
                           "alternate names ka/Pump, which is no other message")
        self.assertProblem(self.alt(alternate=ALT.replace('"value"', '"state"')),
                           "alternate names the field state that ka/PumpState does not have")
        self.assertProblem(self.alt(alternate=ALT.replace('"whole"', '"half"')), "part one of whole")
        self.assertProblem(self.alt(alternate=ALT.replace("PumpState", "Mode")),
                           "alternate names ka/Mode, which is no established public read")

    def twin_as(self, line, alternate=ALT):
        """Problems of the sample alternate when the twin ka/PumpState is this line instead."""
        old = "r,ka,,PumpState,pump status,,15,5022,2600,"
        self.assertIn(old, SAMPLE_CSV_KA)
        g = globals()
        with patch.dict(g, SAMPLE_CSV_KA=SAMPLE_CSV_KA.replace(old, line)):
            return self.alt(alternate=alternate)

    def test_a_passive_twin_is_taken(self):
        # a broadcast ebusd cannot poll: the alternate is then the one path a client can ask for
        self.assertEqual(self.twin_as("u,ka,,PumpState,pump status,,fe,5005,,"), [])

    def test_a_written_only_twin_is_refused(self):
        self.assertProblem(self.twin_as("w,ka,,PumpState,pump status,,15,5023,2600,"),
                           "alternate names ka/PumpState, which is no established public read or passive message")

    def test_a_passive_twin_needs_the_field(self):
        self.assertProblem(self.twin_as("u,ka,,PumpState,pump status,,fe,5005,,", ALT.replace('"value"', '"flame"')),
                           "alternate names the field flame that ka/PumpState does not have")

    # an alternate in another circuit (km, a module at 50) whose twin is ka/PumpState
    def cross(self, alternate):
        header = SAMPLE_CSV_KA.splitlines()[0]
        km = header + "\nr,km,service,PumpAlt,pump status by the service read,,50,5022,260002,value,,UCH,0=off;1=on,,,pump\n"
        side = SAMPLE_SIDECAR.replace("[menus.manager.settings]", """[devices.module]
type = "module"
circuits = ["km"]
label = { en = "Module", fr = "Module" }

[menus.module.settings]
parent = ""
label = { en = "Settings", fr = "Réglages" }
source = "manual p. 1"

[menus.manager.settings]""")
        entry = ENTRY + ENTRY_ALT.format(alternate=alternate).replace('circuits = ["ka"]', 'circuits = ["km"]')
        with patch.dict(globals(), SAMPLE_SIDECAR=side):
            self.write(csv_extra=CSV_MODE.replace(",ka,,Mode,", ",ka,NOT_YET_CONFIRMED,Mode,"), entry=entry)
        for tree in (self.en_tree, self.fr_tree):
            with open(os.path.join(tree, md.LOT, "50.w.km.csv"), "w", encoding="utf-8") as f:
                f.write(km)
        with patch.dict(os.environ, {"HYPOTHESES_FILE": self.records}):
            msgs, _, _ = md.read_tree(self.en_tree)
            return md.resolve(md.load(self.sidecar), msgs)[1]

    def test_a_twin_in_another_circuit_is_taken(self):
        self.assertEqual(self.cross(ALT.replace("{ message", '{ circuit = "ka", message')), [])

    def test_a_twin_in_another_circuit_must_be_named(self):
        self.assertProblem(self.cross(ALT), "alternate names km/PumpState, which is no other message of the circuit")
        self.assertProblem(self.cross(ALT.replace("{ message", '{ circuit = "kx", message')),
                           "alternate names kx/PumpState, which is no other message")

    def test_the_whole_message_without_field(self):
        whole = '{ circuit = "ka", message = "PumpState", part = "whole" }'
        self.assertEqual(self.cross(whole), [])
        self.assertProblem(self.cross(whole.replace('"whole"', '"tens"')), "field optional for part whole only")

    def test_build_keeps_alternates_out_of_messages(self):
        self.alt()
        out = os.path.join(self.root, "meta.json")
        env = dict(os.environ, EVIDENCE_DIR=self.ev_dir, HYPOTHESES_FILE=self.records)
        env.pop("DEFS_CHANNEL", None)
        r = subprocess.run([sys.executable, os.path.join(SCRIPTS, "metadata.py"), "build", self.sidecar,
                            self.en_tree, out, "--version", "4.1.0", "--commit", "abcdef1",
                            "--lang", f"fr={self.fr_tree}"], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(out, encoding="utf-8") as f:
            doc = json.load(f)
        self.assertNotIn("ka/PumpAlt", doc["messages"])
        self.assertFalse(any(m.get("level") == "service" for m in doc["messages"].values()))
        a = doc["alternates"]["ka/PumpAlt"]
        self.assertEqual(a["level"], "service")
        self.assertEqual(a["alternate"], {"message": "ka/PumpState", "field": "value", "part": "whole"})
        self.assertEqual(a["evidence"], ["sample"])
        self.assertNotIn("ka/PumpAlt", doc["open"]["poll"])
        v = subprocess.run([sys.executable, os.path.join(SCRIPTS, "validate-schema.py"),
                            os.path.join(SCHEMAS, "metadata.schema.json"), out], capture_output=True, text=True)
        self.assertEqual(v.returncode, 0, v.stdout + v.stderr)


# A grouped 50 22 read of two registers (check byte 0c over 7c 0c 7d 0c), and the proven single
# reads of each (owner, 2026-12-22: a register hypothesis may lean on them, docs/hypotheses.md).
CSV_PAIR = ("r,ka,,StartsLow,starts below 1000,,15,5022,8c7c0c,value,,UIN,,,,low\n"
            "r,ka,service,StartsHigh,starts in thousands,,15,5022,d07d0c,value,,UIN,,,,high\n"
            "r,ka,NOT_YET_CONFIRMED,StartsPair,starts in one read; hypothesis,,15,5022,0c7c0c7d0c,"
            "low,,UIN,,,,low,high,,UIN,,,,high\n")

ENTRY_PAIR = """
[[entry]]
circuits = ["ka"]
message = "StartsLow"
menu = "settings"
kind = "counter"
label = { en = "Starts low", fr = "Démarrages bas" }
evidence = ["wtc-ob-18b-owner-reads"]

[[entry]]
circuits = ["ka"]
message = "StartsHigh"
menu = "settings"
kind = "counter"
label = { en = "Starts high", fr = "Démarrages haut" }
alternate = { message = "StartsLow", field = "value", part = "thousands" }
evidence = ["wtc-ob-18b-owner-reads"]

[fields.pair]
low = { label = { en = "Low", fr = "Bas" } }
high = { label = { en = "High", fr = "Haut" } }

[[entry]]
circuits = ["ka"]
message = "StartsPair"
menu = "settings"
kind = "counter"
label = { en = "Starts pair", fr = "Paire de démarrages" }
fields = "pair"
status = "hypothesis"
hypothesis = "h001"
evidence = []
"""

RECORD_PAIR = """
[[hypothesis]]
id = "h001"
status = "open"
batch = 7
circuits = ["ka"]
message = "StartsPair"
register = 3196
registers = {registers}
{unread}
claim = "The device answers one grouped read of registers 3196 and 3197."
sources = [
  {{ kind = "report", ref = "evidence/wtc-ob-18b-owner-reads.md", note = "each register read on its own against the panel" }},
]
expect = {{ range = [0, 999], unit = "" }}
compare = {{ what = "the two values on the panel" }}
targets = {{ devices = ["a device"], software = ["any"] }}
"""

UNREAD_PAIR = 'unread = { established = ["StartsLow", "StartsHigh"], evidence = "wtc-ob-18b-owner-reads", note = "no grouped read on record" }'


class TestGroupedRecord(unittest.TestCase):
    """A register hypothesis of a grouped 50 22 read that leans on proven single reads."""
    setUp = TestHypotheses.setUp
    tearDown = TestHypotheses.tearDown
    write = TestHypotheses.write
    problems = TestHypotheses.problems
    assertProblem = TestHypotheses.assertProblem

    def pair(self, registers="[3196, 3197]", unread=UNREAD_PAIR, csv=CSV_PAIR):
        with open(os.path.join(self.ev_dir, "wtc-ob-18b-owner-reads.md"), "w", encoding="utf-8") as f:
            f.write("StartsLow StartsHigh\n")
        return self.problems(csv_extra=csv, entry=ENTRY_PAIR,
                             records=RECORD_PAIR.format(registers=registers, unread=unread))

    def test_a_pair_leaning_on_proven_single_reads_is_taken(self):
        self.assertEqual(self.pair(), [])

    def test_registers_of_checks_the_check_byte(self):
        self.assertEqual(hy.registers_of({"ids": {"r": "50220c7c0c7d0c"}}), [3196, 3197])
        self.assertIsNone(hy.registers_of({"ids": {"r": "50220d7c0c7d0c"}}))
        self.assertIsNone(hy.registers_of({"ids": {"r": "50228c7c0c"}}))
        self.assertEqual(hy.crc8(bytes([0xeb, 0, 0xec, 0, 0xed, 0, 0xee, 0])), 0x0c)  # the survey's

    def test_without_unread_it_needs_an_answer_and_a_vendor_source(self):
        p = self.pair(unread="")
        self.assertProblem(p, "no answer on record")
        self.assertProblem(p, "sources: none of vendor-tool")

    def test_the_single_reads_must_cover_every_register(self):
        unread = UNREAD_PAIR.replace('"StartsLow", "StartsHigh"', '"StartsLow"')
        self.assertProblem(self.pair(unread=unread), "cover registers [3196], not [3196, 3197]")

    def test_the_single_reads_must_be_proven(self):
        csv = CSV_PAIR.replace("r,ka,,StartsLow,", "r,ka,install,StartsLow,")
        self.assertProblem(self.pair(csv=csv), "leans on ka/StartsLow, which is not a proven read")

    def test_registers_must_match_the_message(self):
        self.assertProblem(self.pair(registers="[3196, 3198]"), "reads registers [3196, 3197], hypothesis h001 says")
        self.assertProblem(self.pair(registers="[3197, 3196]"), "the first being register")

    def test_unread_list_only_on_a_grouped_record(self):
        rec = RECORD_PAIR.format(registers="[3196, 3197]", unread=UNREAD_PAIR).replace("registers = [3196, 3197]\n", "")
        path = os.path.join(self.root, "r.toml")
        with open(path, "w", encoding="utf-8") as f:
            f.write(rec)
        _, bad = hy.load(path)
        self.assertTrue(any("unread: only on a memory record (50 00) or a grouped register record" in b for b in bad), bad)


class TestPlainLoad(unittest.TestCase):
    """scripts/fixtures.py load: ebusd started once per file set with no injection, load errors fail."""

    def test_load_runs_ebusd_and_reports_a_duplicate(self):
        sys.path.insert(0, SCRIPTS)
        import fixtures
        with tempfile.TemporaryDirectory() as tmp:
            write_tree(tmp, SAMPLE_CSV_KA)
            logs = {"ok": "[main notice] ebusd 26.1 started\n[main notice] ebusd stopped\n",
                    "dup": "[main error] error reading config files from /cfg/: ERR: duplicate entry, last error: "
                           "wolf/15.w.ka.csv:3: ERR: duplicate entry, duplicate ID\n[main notice] ebusd stopped\n"}
            calls = []

            def fake(cmd, **kw):
                calls.append(cmd)
                return subprocess.CompletedProcess(cmd, 0, logs[self.case], "")
            with patch.object(fixtures.subprocess, "run", side_effect=fake), \
                    patch.object(fixtures.sys, "platform", "linux"), patch.object(fixtures.os, "access", return_value=True):
                self.case = "ok"
                self.assertEqual(fixtures.load_check(tmp, "/bin/ebusd"), ([], 1))
                self.assertEqual(len(calls), 1)
                self.assertNotIn("--checkconfig", calls[0])
                self.case = "dup"
                bad, _ = fixtures.load_check(tmp, "/bin/ebusd")
                self.assertTrue(any("duplicate ID" in b for b in bad), bad)


class TestReportSection(unittest.TestCase):
    """The section `hypotheses` the bridge (0.5.0 and later, `hypotheses.py`) adds to the installation report: the
    experimental reads when its option is on, the hypotheses available on this bus when it is off."""

    SECTION = {"experimental_reads": True, "level": "NOT_YET_CONFIRMED",
               "label": "experimental reads: hypotheses, not established",
               "versions": {"bridge": "0.6.0", "definitions": "4.1.0"}, "planned": 3, "read": 2, "answered": 2,
               "entries": [
                   {"id": "h001", "key": "ka/OperatingMode", "address": "15",
                    "device": {"manufacturer": "Kromschroeder", "ident": "W", "software": "0500", "hardware": "0000"},
                    "register": 274, "memory": None,
                    "claim": "Register 274 holds the operating mode.", "expect": {"values": {"11": "Automatic"}},
                    "compare": {"what": "operating mode"}, "telegram": "15502203091201",
                    "at": "2026-12-19T10:00:00+00:00", "sent": "15502203091201", "decoded": "11",
                    "answer": "020b00", "error": None, "panel": None},
                   {"id": "h436", "key": "ob/BurnerStartsPair", "address": "08", "device": None,
                    "register": None, "memory": None, "claim": None, "expect": None, "compare": None,
                    "telegram": "085022057c0c7d0c00", "at": "2026-12-22T10:00:00+00:00",
                    "sent": "085022057c0c7d0c00", "decoded": "104;117", "answer": "0468007500",
                    "error": None, "panel": None},
                   {"id": "h002", "key": "em2/RoomThermostatFunction", "address": "51", "device": None,
                    "register": 2588, "memory": None, "claim": None, "expect": None, "compare": None,
                    "telegram": None, "decoded": None, "answer": None,
                    "error": "ebusd has no read definition of this message", "panel": None}],
               "issue_text": "- h001 ka/OperatingMode @15: 11 [020b00]; panel operating mode: ?",
               "issue_url": "https://github.com/aghulas/weishaupt-ebus/issues/new"}
    OFF = {"experimental_reads": False, "level": "NOT_YET_CONFIRMED", "available": ["h001", "h436"]}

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
        doc["raw"]["hypotheses"] = self.OFF
        r = self.validate(doc)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        # the test channel's section (never published) is no longer a form of the report
        doc["raw"]["hypotheses"] = {**self.SECTION, "channel": "test"}
        self.assertNotEqual(self.validate(doc).returncode, 0)
        doc["raw"]["hypotheses"] = {**self.OFF, "entries": []}
        self.assertNotEqual(self.validate(doc).returncode, 0)

    def test_the_schema_takes_request_list_2(self):
        from test_report_to_profile import sample
        doc = sample("integration-nohex")
        doc["raw"]["list_version"] = 2
        doc["raw"]["list_fingerprint"] = "0d03679007ee81c0"
        r = self.validate(doc)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        doc["raw"]["list_version"] = 3
        self.assertNotEqual(self.validate(doc).returncode, 0)


if __name__ == "__main__":
    unittest.main()
