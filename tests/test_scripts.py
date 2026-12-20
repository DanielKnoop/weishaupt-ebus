"""Unit tests for the workbench scripts and JSON Schemas.

Run with:
  python3 -m unittest discover -s tests -v
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
SCHEMAS = os.path.join(ROOT, "schemas")


def load_module(name, filename):
    spec = importlib.util.spec_from_file_location(name, os.path.join(SCRIPTS, filename))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


md = load_module("metadata", "metadata.py")
fx = load_module("fixtures", "fixtures.py")
i18n = load_module("i18n_keys", "i18n-keys.py")
notice = load_module("render_notice", "render-notice.py")
settings_table = load_module("settings_table", "settings-table.py")


SAMPLE_CSV_KA = """type,circuit,level,name,comment,qq,zz,pbsb,id,*name,part,type,divisor/values,range,unit,comment
r,ka,,BlockingTime,[WCRC] burner lock-out time,,15,5022,2500,value,,UIN,,1-60,min,minimum lock-out
w,ka,,BlockingTime,[WCRC] burner lock-out time,,15,5023,2500,value,,UIN,,1-60,min,minimum lock-out
r,ka,,PumpState,pump status,,15,5022,2600,value,,UCH,0=off;1=on,,,pump
"""

SAMPLE_CSV_KA_FR = """type,circuit,level,name,comment,qq,zz,pbsb,id,*name,part,type,divisor/values,range,unit,comment
r,ka,,BlockingTime,[WCRC] temps de blocage,,15,5022,2500,value,,UIN,,1-60,min,blocage minimal
w,ka,,BlockingTime,[WCRC] temps de blocage,,15,5023,2500,value,,UIN,,1-60,min,blocage minimal
r,ka,,PumpState,état pompe,,15,5022,2600,value,,UCH,0=off;1=on,,,pompe
"""

SAMPLE_CSV_KA_BAD = """type,circuit,level,name,comment,qq,zz,pbsb,id,*name,part,type,divisor/values,range,unit,comment
r,ka,,BlockingTime,[WCRC] temps de blocage,,15,5022,2500,value,,SIN,,1-60,min,blocage minimal
w,ka,,BlockingTime,[WCRC] temps de blocage,,15,5023,2500,value,,UIN,,1-60,min,blocage minimal
r,ka,,PumpState,état pompe,,15,5022,2600,value,,UCH,0=off;1=on,,,pompe
"""

SAMPLE_SIDECAR = """schema = 1

[status]
menus = "accepted"
labels = "accepted"
values = "accepted"
date = "2026-11-18"

[poll_default]
live = "cyclic"
setting = "on_demand"

[days]
Mon = { en = "Monday", fr = "lundi" }
Tue = { en = "Tuesday", fr = "mardi" }
Wed = { en = "Wednesday", fr = "mercredi" }
Thu = { en = "Thursday", fr = "jeudi" }
Fri = { en = "Friday", fr = "vendredi" }
Sat = { en = "Saturday", fr = "samedi" }
Sun = { en = "Sunday", fr = "dimanche" }

[values]
off = { en = "Off", fr = "Arrêt" }
on = { en = "On", fr = "Marche" }

[devices.manager]
type = "manager"
circuits = ["ka"]
label = { en = "System manager", fr = "Manager de cascade" }

[menus.manager.settings]
parent = ""
label = { en = "Settings", fr = "Réglages" }
source = "manual p. 1"

[[entry]]
circuits = ["ka"]
message = "BlockingTime"
menu = "settings"
kind = "setting"
label = { en = "Blocking time", fr = "Temps de blocage" }
evidence = ["sample"]
[entry.write]
source = "ff"
risk = "regulation"
proof = "change-observed"

[[entry]]
circuits = ["ka"]
message = "PumpState"
menu = "settings"
kind = "live"
label = { en = "Pump state", fr = "État pompe" }
evidence = ["sample"]
"""

SAMPLE_EVIDENCE = """# Sample evidence
2026-11-18
BlockingTime: `31 15 50 22 02 25 00 / 02 01 00` = 1
PumpState: `31 15 50 22 02 26 00 / 01 01` = on
"""


def write_tree(base, csv_text):
    wolf = os.path.join(base, "wolf")
    os.makedirs(wolf, exist_ok=True)
    with open(os.path.join(wolf, "15.w.ka.csv"), "w", encoding="utf-8") as f:
        f.write(csv_text)


class TestMetadata(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.en_tree = os.path.join(self.root, "en")
        self.fr_tree = os.path.join(self.root, "fr")
        self.ev_dir = os.path.join(self.root, "evidence")
        os.makedirs(self.ev_dir)
        with open(os.path.join(self.ev_dir, "sample.md"), "w", encoding="utf-8") as f:
            f.write(SAMPLE_EVIDENCE)
        write_tree(self.en_tree, SAMPLE_CSV_KA)
        write_tree(self.fr_tree, SAMPLE_CSV_KA_FR)
        self.sidecar = os.path.join(self.root, "weishaupt.toml")
        with open(self.sidecar, "w", encoding="utf-8") as f:
            f.write(SAMPLE_SIDECAR)
        self.orig_ev = md.EVIDENCE
        md.EVIDENCE = self.ev_dir

    def tearDown(self):
        md.EVIDENCE = self.orig_ev
        md.LANGS = md.DEFAULT_LANGS
        self.tmp.cleanup()

    def test_valid_sidecar_resolves_and_matches_schema(self):
        out_path = os.path.join(self.root, "meta.json")
        env = dict(os.environ, EVIDENCE_DIR=self.ev_dir)
        build = subprocess.run(
            [sys.executable, os.path.join(SCRIPTS, "metadata.py"),
             "build", self.sidecar, self.en_tree, out_path,
             "--version", "1.0.0", "--commit", "abcdef1", "--loaded", "3",
             "--lang", f"fr={self.fr_tree}"],
            capture_output=True, text=True, env=env,
        )
        self.assertEqual(build.returncode, 0, build.stdout + build.stderr)
        r = subprocess.run(
            [sys.executable, os.path.join(SCRIPTS, "validate-schema.py"),
             os.path.join(SCHEMAS, "metadata.schema.json"), out_path],
            capture_output=True, text=True,
        )
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_missing_message_fails(self):
        bad = SAMPLE_SIDECAR.split('[[entry]]\ncircuits = ["ka"]\nmessage = "PumpState"')[0]
        with open(self.sidecar, "w", encoding="utf-8") as f:
            f.write(bad)
        msgs, _, _ = md.read_tree(self.en_tree)
        _, problems = md.resolve(md.load(self.sidecar), msgs)
        self.assertTrue(any("PumpState" in p for p in problems), problems)

    def test_missing_french_label_fails(self):
        bad = SAMPLE_SIDECAR.replace(', fr = "Marche"', '')
        with open(self.sidecar, "w", encoding="utf-8") as f:
            f.write(bad)
        msgs, _, _ = md.read_tree(self.en_tree)
        _, problems = md.resolve(md.load(self.sidecar), msgs)
        self.assertTrue(any("on" in p for p in problems), problems)

    def test_accepted_status_without_date_fails(self):
        bad = SAMPLE_SIDECAR.replace('date = "2026-11-18"', '')
        with open(self.sidecar, "w", encoding="utf-8") as f:
            f.write(bad)
        msgs, _, _ = md.read_tree(self.en_tree)
        _, problems = md.resolve(md.load(self.sidecar), msgs)
        self.assertTrue(any("date" in p for p in problems), problems)

    def german_sidecar(self, status='\n[status.languages]\nde = { status = "proposed" }\n'):
        """The sample with `languages` en, fr, de and a German label beside every French one."""
        import re
        text = re.sub(r'fr = "([^"]*)" \}', lambda m: f'fr = "{m.group(1)}", de = "DE {m.group(1)}" }}',
                      SAMPLE_SIDECAR)
        text = text.replace("schema = 1\n", 'schema = 1\nlanguages = ["en", "fr", "de"]\n', 1)
        return text.replace('date = "2026-11-18"\n', 'date = "2026-11-18"\n' + status, 1)

    def problems_of(self, text):
        with open(self.sidecar, "w", encoding="utf-8") as f:
            f.write(text)
        msgs, _, _ = md.read_tree(self.en_tree)
        return md.resolve(md.load(self.sidecar), msgs)[1]

    def test_german_labels_resolve(self):
        self.assertEqual(self.problems_of(self.german_sidecar()), [])

    def test_label_without_a_language_of_languages_fails(self):
        bad = self.german_sidecar().replace(', de = "DE Temps de blocage"', '')
        problems = self.problems_of(bad)
        self.assertTrue(any("needs en and fr and de" in p for p in problems), problems)

    def test_value_label_without_german_fails(self):
        bad = self.german_sidecar().replace(', de = "DE Marche"', '')
        problems = self.problems_of(bad)
        self.assertTrue(any(p.startswith("values.on") for p in problems), problems)

    def test_value_named_by_a_number_is_its_own_label(self):
        md.LANGS = ("en", "fr", "de")
        try:
            msgs = {"ga12/InstallerParameters3": {"fields": [
                {"name": "LoadMaxHeating", "values": {"252": "98.8", "255": "100.0", "0": "0.4"}},
                {"name": "Other", "values": {"1": "Sliding"}}]}}
            labels, _, bad = md.value_labels({"values": {}}, msgs)
        finally:
            md.LANGS = md.DEFAULT_LANGS
        self.assertEqual(labels["98.8"], {"en": "98.8", "fr": "98,8", "de": "98,8"})
        self.assertEqual(labels["100.0"]["fr"], "100,0")
        self.assertEqual(bad, ["value-list entry Sliding (ga12/InstallerParameters3.Other): no label in [values]"])

    def test_further_language_needs_its_own_status(self):
        problems = self.problems_of(self.german_sidecar(status=""))
        self.assertTrue(any("status.languages.de" in p for p in problems), problems)
        accepted = self.german_sidecar(status='\n[status.languages]\nde = { status = "accepted" }\n')
        self.assertTrue(any("status.languages.de.date" in p for p in self.problems_of(accepted)))
        stray = self.german_sidecar(status='\n[status.languages]\nde = { status = "proposed" }\n'
                                           'nl = { status = "proposed" }\n')
        self.assertTrue(any("status.languages.nl" in p for p in self.problems_of(stray)))

    def test_languages_must_start_with_en_and_fr(self):
        bad = self.german_sidecar().replace('languages = ["en", "fr", "de"]', 'languages = ["en", "de"]')
        self.assertTrue(any(p.startswith("languages:") for p in self.problems_of(bad)))

    def test_sidecar_without_languages_keeps_en_and_fr(self):
        self.assertEqual(self.problems_of(SAMPLE_SIDECAR), [])
        self.assertEqual(md.LANGS, ("en", "fr"))

    def test_build_puts_german_labels_and_their_status(self):
        de_tree = os.path.join(self.root, "de")
        write_tree(de_tree, SAMPLE_CSV_KA.replace("pump status", "Pumpenstatus"))
        with open(self.sidecar, "w", encoding="utf-8") as f:
            f.write(self.german_sidecar())
        out_path = os.path.join(self.root, "meta.json")
        env = dict(os.environ, EVIDENCE_DIR=self.ev_dir)
        cmd = [sys.executable, os.path.join(SCRIPTS, "metadata.py"), "build", self.sidecar, self.en_tree,
               out_path, "--version", "1.0.0", "--commit", "abcdef1", "--lang", f"fr={self.fr_tree}"]
        short = subprocess.run(cmd, capture_output=True, text=True, env=env)
        self.assertNotEqual(short.returncode, 0)
        self.assertIn("every label in each language", short.stderr)
        build = subprocess.run(cmd + ["--lang", f"de={de_tree}"], capture_output=True, text=True, env=env)
        self.assertEqual(build.returncode, 0, build.stdout + build.stderr)
        with open(out_path, encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(data["languages"], ["en", "fr", "de"])
        self.assertEqual(data["status"]["languages"], {"de": {"status": "proposed"}})
        self.assertEqual(data["messages"]["ka/BlockingTime"]["label"]["de"], "DE Temps de blocage")
        self.assertEqual(data["devices"]["manager"]["label"]["de"], "DE Manager de cascade")
        on = [f for f in data["messages"]["ka/PumpState"]["fields"] if "value_labels" in f][0]
        self.assertEqual(on["value_labels"]["1"]["de"], "DE Marche")
        r = subprocess.run([sys.executable, os.path.join(SCRIPTS, "validate-schema.py"),
                            os.path.join(SCHEMAS, "metadata.schema.json"), out_path, "--require-jsonschema"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_shared_with_same_device_fails(self):
        bad = SAMPLE_SIDECAR + '\nshared_with = "ka/BlockingTime"\n'
        with open(self.sidecar, "w", encoding="utf-8") as f:
            f.write(bad)
        msgs, _, _ = md.read_tree(self.en_tree)
        _, problems = md.resolve(md.load(self.sidecar), msgs)
        self.assertTrue(any("shared_with" in p for p in problems), problems)


class TestSharedStore(unittest.TestCase):
    """[[shared_store]] of a bench profile: the metadata must mark the shared registers."""

    PROFILE = """
[[shared_store]]
answers = "75"
store_of = "35"
registers = ["1b01"]
evidence = ["holiday-dates"]
"""

    @staticmethod
    def msg(circuit, name, zz, rid):
        return {"circuit": circuit, "name": name, "zz": zz, "ids": {"r": rid, "w": "5023" + rid[4:]}}

    def run_check(self, shared_with):
        msgs = {"fs1/HolidayStartDay": self.msg("fs1", "HolidayStartDay", "35", "50220d1b01"),
                "fs2/HolidayStartDay": self.msg("fs2", "HolidayStartDay", "75", "50220d1b01"),
                "fs2/GradientCurve": self.msg("fs2", "GradientCurve", "75", "50226b0e01")}
        e = {"shared_with": shared_with} if shared_with else {}
        resolved = {k: {"e": e if k == "fs2/HolidayStartDay" else {}} for k in msgs}
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "p.toml"), "w") as f:
                f.write(self.PROFILE)
            return md.shared_stores(msgs, resolved, profiles=d)

    def test_missing_marker_fails(self):
        bad = self.run_check(None)
        self.assertEqual(len(bad), 1, bad)
        self.assertIn("fs2/HolidayStartDay", bad[0])

    def test_marker_passes(self):
        self.assertEqual(self.run_check("fs1/{name}"), [])

    def test_marker_on_wrong_register_fails(self):
        self.assertTrue(any("is not the message read at 35" in b for b in self.run_check("fs2/GradientCurve")))

    def test_tree_without_the_device_is_skipped(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "p.toml"), "w") as f:
                f.write(self.PROFILE)
            self.assertEqual(md.shared_stores({}, {}, profiles=d), [])

    def test_test_installation_declares_the_holiday_dates(self):
        import tomllib
        with open(os.path.join(ROOT, "bench", "profiles", "two-wtc-gb-manager-two-em.toml"), "rb") as f:
            st = tomllib.load(f)["shared_store"][0]
        import re
        for reg in ("1b01", "1c01", "1d01", "1e01", "1f01", "2001", "0800", "140a", "7214"):
            self.assertTrue(any(re.fullmatch(r, reg) for r in st["registers"]), reg)
        self.assertFalse(any(re.fullmatch(r, "3d01") for r in st["registers"]))  # holiday level: open


class TestFixtures(unittest.TestCase):
    BLOCK_BC2 = {
        "InstallerParameters1": "00 50 08 44 00 0c 0a 02 3c 00 28 5c 25",
        "InstallerParameters2": "00 19 e0 78 78 01 21 17 17 64 32 32 64",
        "InstallerParameters3": "00 62 25 14 28 19 01 3c 1e 50 0a 17 17",
        "InstallerParameters4": "00 64 64 03 09 08 0d 21 a1 41 22 a7 19",
        "InstallerParameters5": "00 c2 02 15 45 0c 4b c8 0d 19",
    }

    def _block(self, **changed):
        answers = dict(self.BLOCK_BC2, **changed)
        return [{"block": 1, "circuit": "bc2", "message": m, "slave": s} for m, s in answers.items()]

    def test_check_byte_of_the_recorded_blocks(self):
        data = [int(x, 16) for m in sorted(self.BLOCK_BC2) for x in self.BLOCK_BC2[m].split()[1:]][:55]
        self.assertEqual(fx.check_byte(data[:54]), 0xC8)
        data[0x38 - 0x1B] = 0x02  # P41 changed by one step on the display, 2026-11-29
        self.assertEqual(fx.check_byte(data[:54]), 0x51)

    def test_parameter_block_good(self):
        self.assertEqual(fx.parameter_blocks(self._block()), (1, []))

    def test_parameter_block_corrupted(self):
        # one bit wrong in the third answer (EEPROM 0x38: 01 -> 03)
        done, bad = fx.parameter_blocks(
            self._block(InstallerParameters3="00 62 25 14 28 19 03 3c 1e 50 0a 17 17"))
        self.assertEqual(done, 1)
        self.assertEqual(len(bad), 1)
        self.assertIn("reads c8", bad[0])
        # the check byte itself wrong
        _, bad = fx.parameter_blocks(self._block(InstallerParameters5="00 c2 02 15 45 0c 4b c9 0d 19"))
        self.assertEqual(len(bad), 1)

    def test_parameter_block_incomplete_or_short(self):
        four = [r for r in self._block() if r["message"] != "InstallerParameters2"]
        self.assertEqual(fx.parameter_blocks(four), (0, []))
        done, bad = fx.parameter_blocks(self._block(InstallerParameters5="00 c2 02 15"))
        self.assertEqual(done, 0)
        self.assertEqual(len(bad), 1)

    def _slot_read(self, mid, master):
        """A display-slot read checked against a record that writes the request out in full."""
        with tempfile.TemporaryDirectory() as d:
            name = f"slot-record-{mid}-{master.replace(' ', '')}"
            with open(os.path.join(d, name + ".md"), "w", encoding="utf-8") as f:
                f.write("Read on 2026-11-23:\n\n31 08 50 03 01 1e  /  06 36 29 17 1f 08 08      P30 = 41\n")
            msg = {"ids": {"r": "5003" + mid}, "qq": "", "zz": "08",
                   "fields": [{"name": "value", "type": "UCH"}]}
            reading = {"block": 1, "evidence": name, "date": "2026-11-23", "circuit": "ga315",
                       "message": "SupplyMinTemp", "where": "row", "master": master,
                       "slave": "36 29 17 1f 08 08", "expect": {"value": 41}}
            with patch.object(fx.md, "EVIDENCE", d):
                return fx.structure([reading], {"ga315/SupplyMinTemp": msg})[1]

    def test_request_as_the_record_writes_it(self):
        # one data byte, the slot: the request ebusd builds is the one of the record
        self.assertEqual(self._slot_read("1e", "1e"), [])
        # 3.2.2: 01 in the ID and in the reading, both copied from the length byte
        bad = self._slot_read("011e", "01 1e")
        self.assertEqual(len(bad), 1)
        self.assertIn("31 08 50 03 02 01 1e", bad[0])
        # the reading corrected, the definition not
        bad = self._slot_read("011e", "1e")
        self.assertTrue(any("not the ID of the definition" in b for b in bad))

    def test_holds_respects_hex_boundaries(self):
        self.assertTrue(fx.holds("req 25 00 ans 01 00", "25 00"))
        self.assertTrue(fx.holds("req 2500 ans 0100", "25 00"))
        self.assertFalse(fx.holds("req a2500b ans", "25 00"))
        self.assertFalse(fx.holds("req 125 00 ans", "25 00"))

    def test_agrees_precision_and_na(self):
        self.assertTrue(fx.agrees(11.3, 11.301))
        self.assertTrue(fx.agrees(11.3, 11.29))
        self.assertFalse(fx.agrees(11.3, 11.4))
        self.assertTrue(fx.agrees(fx.NA, None))
        self.assertFalse(fx.agrees(fx.NA, 0))
        self.assertTrue(fx.agrees("on", "on"))
        self.assertFalse(fx.agrees("on", "off"))


class TestI18nKeys(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.en_tree = os.path.join(self.tmp.name, "en")
        self.fr_tree = os.path.join(self.tmp.name, "fr")
        self.bad_tree = os.path.join(self.tmp.name, "bad")
        write_tree(self.en_tree, SAMPLE_CSV_KA)
        write_tree(self.fr_tree, SAMPLE_CSV_KA_FR)
        write_tree(self.bad_tree, SAMPLE_CSV_KA_BAD)

    def tearDown(self):
        self.tmp.cleanup()

    def test_compare_accepts_comment_only_diff(self):
        r = subprocess.run(
            [sys.executable, os.path.join(SCRIPTS, "i18n-keys.py"),
             self.en_tree, "compare", self.fr_tree],
            capture_output=True, text=True,
        )
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_compare_rejects_type_change(self):
        r = subprocess.run(
            [sys.executable, os.path.join(SCRIPTS, "i18n-keys.py"),
             self.en_tree, "compare", self.bad_tree],
            capture_output=True, text=True,
        )
        self.assertNotEqual(r.returncode, 0)

    # check: the lot strings of SAMPLE_CSV_KA are "burner lock-out time", "minimum lock-out",
    # "pump", "pump status".
    ALL = ("burner lock-out time: Sperrzeit\nminimum lock-out: Mindestsperre\n"
           "pump: Pumpe\npump status: Pumpenstatus\n")

    def _yaml(self, name, text):
        path = os.path.join(self.tmp.name, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def _check(self, path, *opts):
        return subprocess.run(
            [sys.executable, os.path.join(SCRIPTS, "i18n-keys.py"), self.en_tree, "check", path, *opts],
            capture_output=True, text=True,
        )

    def test_complete_passes_with_every_key(self):
        r = self._check(self._yaml("de.yaml", self.ALL), "--strict", "--complete")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_complete_fails_on_a_string_without_key(self):
        r = self._check(self._yaml("de.yaml", self.ALL.replace("pump: Pumpe\n", "")), "--complete")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no key: pump", r.stdout)

    def test_complete_ignores_a_language_without_lot_keys(self):
        r = self._check(self._yaml("nl.yaml", "other comment: andere\n"), "--complete")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_base_keeps_upstream_unmatched_keys(self):
        base = self._yaml("base.yaml", "upstream comment: Kommentar\n")
        r = self._check(self._yaml("de.yaml", "upstream comment: Kommentar\n" + self.ALL),
                        "--complete", f"--base={base}")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("not checked: keys of the base", r.stdout)

    def test_base_fails_on_an_added_key_that_matches_nothing(self):
        base = self._yaml("base.yaml", "upstream comment: Kommentar\n")
        r = self._check(self._yaml("de.yaml", "upstream comment: Kommentar\n" + self.ALL
                                   + "gone comment: weg\n"), "--complete", f"--base={base}")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("gone comment", r.stdout)

    def test_check_script_requires_complete_keys(self):
        with open(os.path.join(SCRIPTS, "check.sh"), encoding="utf-8") as f:
            self.assertIn("--complete", f.read())


class TestSchemas(unittest.TestCase):
    def test_schemas_are_valid_json(self):
        for name in ("metadata.schema.json", "fixtures.schema.json"):
            with open(os.path.join(SCHEMAS, name), encoding="utf-8") as f:
                doc = json.load(f)
            self.assertEqual(doc["$schema"], "https://json-schema.org/draft/2020-12/schema")


class TestCheckconfigErrorFilter(unittest.TestCase):
    """The filter that fails the check on an error line of ebusd --checkconfig: the same in the
    local check and in the workflow, and one that knows every log facility of ebusd."""
    FACILITIES = ("main", "network", "bus", "device", "update", "other")  # s_facilityNames, log.cpp

    def _filters(self):
        import re
        found = {}
        for rel in ("scripts/check.sh", ".github/workflows/checkconfig.yml"):
            with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
                m = re.search(r"grep -Eq '([^']*error[^']*)'", f.read())
            self.assertIsNotNone(m, rel)
            found[rel] = m.group(1)
        return found

    def test_same_filter_in_check_and_workflow(self):
        self.assertEqual(len(set(self._filters().values())), 1)

    def test_filter_matches_every_facility(self):
        pattern = next(iter(self._filters().values()))
        for facility in self.FACILITIES:
            line = f"2026-01-01 00:00:00.000 [{facility} error] something failed"
            out = subprocess.run(["grep", "-Eq", pattern], input=line, text=True)
            self.assertEqual(out.returncode, 0, facility)
        notice = "2026-01-01 00:00:00.000 [main notice] found messages: 1073"
        self.assertNotEqual(subprocess.run(["grep", "-Eq", pattern], input=notice, text=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()


class TestRenderNotice(unittest.TestCase):
    KEYS = {"VERSION": "9.9.9", "COMMIT": "abc1234", "NAME": "n", "BASE": "b", "COUNT": "1",
            "META_COUNT": "2", "EBUSD": "e", "LIB": "l", "VARIANT": ""}

    def test_no_provisional_sentence_when_empty(self):
        out = notice.render("one.@PROVISIONAL_SENTENCE@ Two.", {**self.KEYS, "PROVISIONAL": ""})
        self.assertEqual(out, "one. Two.")

    def test_provisional_sentence_when_listed(self):
        out = notice.render("one.@PROVISIONAL_SENTENCE@ Two.", {**self.KEYS, "PROVISIONAL": "A, B"})
        self.assertEqual(out, "one. Still provisional: A, B. Two.")

    def test_token_left_fails(self):
        with self.assertRaises(ValueError):
            notice.render("@VERSION@ @UNKNOWN@", {"VERSION": "1"})

    def test_release_notice_renders(self):
        with open(os.path.join(ROOT, "docs", "release-readme.md"), encoding="utf-8") as f:
            raw = f.read()
        self.assertIn("@META_COUNT@", raw)
        self.assertNotIn("-weishaupt.1", raw)
        out = notice.render(raw, {**self.KEYS, "PROVISIONAL": ""})
        self.assertNotIn("Still provisional", out)
        self.assertNotIn("@", out.replace("@ebusd", ""))
        self.assertIn("9.9.9", out)
        self.assertIn("**2 messages** in the metadata file", out)


class TestRenderNoticeCandidate(unittest.TestCase):
    KEYS = TestRenderNotice.KEYS

    def test_block_dropped_for_a_final_release(self):
        out = notice.render("a\n<!-- RC-BEGIN -->\nrc @VERSION@\n<!-- RC-END -->\nb\n", {**self.KEYS, "VERSION": "4.0.0"})
        self.assertEqual(out, "a\nb\n")

    def test_block_kept_for_a_candidate(self):
        out = notice.render("a\n<!-- RC-BEGIN -->\nrc @VERSION@\n<!-- RC-END -->\nb\n", {**self.KEYS, "VERSION": "4.0.0-rc.1"})
        self.assertEqual(out, "a\nrc 4.0.0-rc.1\nb\n")

    def test_block_dropped_for_the_test_channel(self):
        out = notice.render("<!-- RC-BEGIN -->\nrc\n<!-- RC-END -->\n", {**self.KEYS, "VERSION": "3.9.0-test.1"})
        self.assertEqual(out, "")

    def test_release_notice_section(self):
        with open(os.path.join(ROOT, "docs", "release-readme.md"), encoding="utf-8") as f:
            raw = f.read()
        rc = notice.render(raw, {**self.KEYS, "VERSION": "4.0.0-rc.1", "PROVISIONAL": ""})
        final = notice.render(raw, {**self.KEYS, "VERSION": "4.0.0", "PROVISIONAL": ""})
        self.assertIn("## Testing the release candidate", rc)
        self.assertIn("releases/tag/weishaupt-4.0.0-rc.1", rc)
        self.assertNotIn("Testing the release candidate", final)
        self.assertNotIn("RC-BEGIN", rc + final)


class TestSettingsTable(unittest.TestCase):
    def meta(self):
        def msg(circuit, name, field, write, kind="setting"):
            return {"circuit": circuit, "name": name, "kind": kind, "fields": [field], "write": write}
        ff = {"source": "ff"}
        return {"messages": [
            msg("ka", "BlockingTime", {"name": "value", "unit": "min", "min": 0, "max": 30}, ff),
            msg("fs1", "RoomSetbackTemp", {"name": "value", "divisor": 10, "unit": "°C"},
                {"source": "ff", "min": 10.0, "max": 21.5, "step": 0.5}),
            msg("fs3", "RoomSetbackTemp", {"name": "value", "divisor": 10, "unit": "°C"},
                {"source": "ff", "min": 10.0, "max": 21.5, "step": 0.5}),
            msg("fs1", "ControlVariation", {"name": "value"}, ff),
            msg("ka", "CircWithLegionella", {"name": "value", "values": {"1": "on", "0": "off"}}, ff),
            msg("em2", "SupplyMaxTemp", {"name": "value", "divisor": 10, "unit": "°C", "min": 8, "max": 82,
                                         "step": 0.5}, {"source": "31", "level": "install"}),
            msg("fs1", "HCProgram1Mon1", {"name": "totime"}, {"source": "31"}, kind="program_slot"),
            {"circuit": "fs2", "name": "RoomNormalTemp", "kind": "setting", "fields": [{"name": "value"}]},
        ]}

    def test_rows_and_count(self):
        text, count = settings_table.table(self.meta())
        self.assertEqual(count, 6)  # program slot and read-only message left out
        self.assertIn("| ka | `BlockingTime` | 0 to 30 | 1 | min | `ff` |  |", text)
        self.assertIn("| fs1, fs3 | `RoomSetbackTemp` | 10 to 21.5 * | 0.5 | °C | `ff` |  |", text)
        self.assertIn("| fs1 | `ControlVariation` | none |  |  | `ff` |  |", text)
        self.assertIn("| ka | `CircWithLegionella` | off, on |  |  | `ff` |  |", text)
        self.assertIn("| em2 | `SupplyMaxTemp` | 8 to 82 | 0.5 | °C | `31` | `install` |", text)
        self.assertNotIn("HCProgram", text)


class TestI18nPatternLanguages(unittest.TestCase):
    def test_every_language_has_every_phrase_and_seven_days(self):
        pat = load_module("i18n_patterns", "i18n-patterns.py")
        names = {name for _, name in pat.PATTERNS}
        self.assertTrue({"fr", "de", "nl"} <= set(pat.LANGS))
        for lang, table in pat.LANGS.items():
            self.assertEqual(len(table["days"]), 7, lang)
            self.assertEqual(names - set(table), set(), lang)

    def test_check_script_covers_every_translation_file(self):
        # nl.yaml is checked like fr.yaml: the loop takes every src/<lang>.yaml, and a file the
        # base ref lacks is the fork's own (--strict).
        with open(os.path.join(SCRIPTS, "check.sh"), encoding="utf-8") as f:
            text = f.read()
        self.assertIn("for y in src/??.yaml; do", text)
        self.assertIn("--strict", text)


class TestReleaseProvisional(unittest.TestCase):
    """The per-language count of provisional terms of scripts/release.sh, run on a small glossary:
    French by name (column 6), German by count (column 8, and its own section), Dutch by count
    (its own section, column 5), each section counted for its language only."""

    TERMS = """# Terms
## Glossary

| English | French | German | Source | Status | German source | German status |
|---|---|---|---|---|---|---|
| a | fa | da | s | provisional | ds | provisional |
| b | fb | db | s | vendor | ds | vendor |

## German terms without a row above

| English | German | German source | German status |
|---|---|---|---|
| c | dc | none | provisional |

## Dutch terms

| English | Dutch | Dutch source | Dutch status |
|---|---|---|---|
| a | na | none | provisional |
| b | nb | KA-nl p. 1 | vendor |
| c | nc | none | provisional |
| d | nd | none | provisional |

## Polish terms

| English | Polish | Status |
|---|---|---|
| a | pa | proposed |
| b | pb | proposed |

## Coverage

| Kind | Strings | Vendor terms only | Provisional |
|---|---|---|---|
| x | 1 | 0 | provisional |
"""

    def _run(self, langs):
        with open(os.path.join(SCRIPTS, "release.sh"), encoding="utf-8") as f:
            text = f.read()
        start = text.index('provisional=""')
        end = text.index("\ndone\n", start) + len("\ndone\n")
        with tempfile.TemporaryDirectory() as tmp:
            terms = os.path.join(tmp, "terms.md")
            with open(terms, "w", encoding="utf-8") as f:
                f.write(self.TERMS)
            script = f'TERMS="{terms}"; LANGS="{langs}"\n' + text[start:end] + 'printf "%s" "$provisional"\n'
            r = subprocess.run(["bash", "-c", script], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_default_languages_include_dutch(self):
        with open(os.path.join(SCRIPTS, "release.sh"), encoding="utf-8") as f:
            self.assertIn('LANGS="${RELEASE_LANGS-fr de nl pl it}"', f.read())

    def test_each_language_counts_its_own_section(self):
        out = self._run("fr de nl")
        self.assertEqual(out, "French: a; German: 2 terms that no German vendor manual prints, listed in "
                         "evidence/terms.md of the workbench; Dutch: 3 terms that no Dutch vendor "
                         "manual prints, listed in evidence/terms.md of the workbench")

    def test_dutch_alone(self):
        self.assertTrue(self._run("nl").startswith("Dutch: 3 terms"))

    def test_polish_counts_its_section_and_italian_without_one_is_silent(self):
        self.assertEqual(self._run("pl it"), "Polish: all terms proposed (2 listed in evidence/terms.md of the "
                         "workbench), no Polish vendor manual read")


class ReleaseVersionRuleTest(unittest.TestCase):
    """The version rule of scripts/release.sh: x.y.z, x.y.z-rc.n (release candidate, own branch),
    x.y.z-test.n (test channel, *-test branch)."""

    def _rule(self, version, branch):
        with open(os.path.join(SCRIPTS, "release.sh"), encoding="utf-8") as f:
            text = f.read()
        start = text.index("# --- version rule")
        end = text.index("# --- end of the version rule ---")
        script = f'VERSION="{version}"; BRANCH="{branch}"\n' + text[start:end] + 'echo "ok ${DEFS_CHANNEL:-stable}"\n'
        r = subprocess.run(["bash", "-c", script], capture_output=True, text=True, env={"PATH": os.environ["PATH"]})
        return r.returncode, r.stdout.strip()

    def test_final_from_weishaupt(self):
        self.assertEqual(self._rule("4.0.0", "weishaupt"), (0, "ok stable"))

    def test_release_candidate_from_its_own_branch(self):
        self.assertEqual(self._rule("4.0.0-rc.1", "weishaupt-4.0"), (0, "ok stable"))
        self.assertEqual(self._rule("4.0.0-rc.12", "study/auth-levels"), (0, "ok stable"))

    def test_release_candidate_not_from_weishaupt_nor_test(self):
        self.assertEqual(self._rule("4.0.0-rc.1", "weishaupt")[0], 1)
        self.assertEqual(self._rule("4.0.0-rc.1", "weishaupt-test")[0], 1)

    def test_malformed_versions(self):
        for v in ("4.0.0-rc", "4.0.0-rc.1a", "4.0-rc.1", "4.0.0-beta.1", "4.0", "v4.0.0"):
            self.assertEqual(self._rule(v, "weishaupt-4.0")[0], 1, v)

    def test_test_channel_unchanged(self):
        self.assertEqual(self._rule("3.9.0-test.1", "weishaupt-test"), (0, "ok test"))
        self.assertEqual(self._rule("3.9.0-test.1", "weishaupt")[0], 1)


class FixturesFileSetTest(unittest.TestCase):
    """A reading goes to a set of files that has its message, also behind a condition prefix; a
    reading no set takes is a problem, never dropped."""

    def test_condition_prefix_and_leftover(self):
        with tempfile.TemporaryDirectory() as tree:
            lot = os.path.join(tree, md.LOT)
            os.makedirs(lot)
            with open(os.path.join(lot, "08.w.bc1.SW1104.csv"), "w") as f:
                f.write("r,,,Other,,,,0100,,\n")
            with open(os.path.join(lot, "08.w.ob.HW5103.csv"), "w") as f:
                f.write("[id_08_mf=80]u,,,Status,,f1,fe,500a,,\n")
            status = {"where": "reading 1", "circuit": "ob", "type": "passive", "message": "Status"}
            missing = {"where": "reading 2", "circuit": "ob", "type": "read", "message": "Missing"}
            sent = []
            with patch.object(fx, "decode_set", lambda sub, *a: sent.extend(sub) or []):
                bad = fx.decode([status, missing], "ebusd", tree)
            self.assertEqual(sent, [status])
            self.assertEqual(len(bad), 1)
            self.assertIn("reading 2", bad[0])


class TestOff(unittest.TestCase):
    """`off` (3.9.0): a read line wider than its write line only by the decoded value that means off."""

    @staticmethod
    def msg(read=(-20, 1, 0.5), write=(-20, 0, 0.5)):
        f = {"name": "value", "type": "SIN", "min": write[0], "max": write[1], "step": write[2]}
        m = {"fields": [f]}
        if read != write:
            m["read_ranges"] = [read]
        return m

    def test_off_explains_the_wider_read_line(self):
        self.assertEqual(md.off_fits("fs1/F", self.msg(), {"off": 1.0}), [])
        self.assertEqual(md.off_fits("fs1/F", self.msg(read=(-21, 0, 0.5)), {"off": -21}), [])

    def test_wider_read_line_without_off_fails(self):
        self.assertTrue(md.off_fits("fs1/F", self.msg(), {}))

    def test_off_that_is_not_the_end_of_the_read_line_fails(self):
        self.assertTrue(md.off_fits("fs1/F", self.msg(), {"off": 0.5}))
        self.assertTrue(md.off_fits("fs1/F", self.msg(read=(-20, 2, 0.5)), {"off": 1.0}))
        self.assertTrue(md.off_fits("fs1/F", self.msg(read=(-20, 1, 1)), {"off": 1.0}))

    def test_off_inside_the_range_fails(self):
        self.assertTrue(md.off_fits("fs1/F", self.msg(read=(-20, 0, 0.5)), {"off": -5}))
        self.assertTrue(md.off_fits("fs1/F", self.msg(), {"off": "off"}))

    def test_equal_lines_need_no_off(self):
        self.assertEqual(md.off_fits("fs1/F", self.msg(read=(-20, 0, 0.5)), {}), [])

    def test_read_tree_keeps_the_write_range(self):
        with tempfile.TemporaryDirectory() as tmp:
            write_tree(tmp, "type,circuit,level,name,comment,qq,zz,pbsb,id,*name,part,type,divisor/values,range,unit,comment\n"
                            "r,,,F,c,,,5022,b2be02,value,,SIN,10,-20-1:0.5,°C,\n"
                            "w,,,F,c,,,5023,b2be02,value,,SIN,10,-20-0:0.5,°C,\n")
            msgs, _, problems = md.read_tree(tmp)
        (m,) = msgs.values()
        self.assertEqual((m["fields"][0]["min"], m["fields"][0]["max"]), (-20, 0))
        self.assertEqual(m["read_ranges"], [(-20, 1, 0.5)])
