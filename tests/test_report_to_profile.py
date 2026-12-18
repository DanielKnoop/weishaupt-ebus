"""Installation report -> bench profile (scripts/report_to_profile.py), without ebusd or Docker.

The reports under tests/data/reports/ were made by ha-weishaupt's report_core.py against the bench
(tests/data/reports/README.md); the release files are those of 3.2.3. That the profiles pass the
bench as the hand-written ones do is checked with Docker (docs/bench.md, "Installation reports").
"""
import contextlib
import copy
import io
import json
import os
import sys
import tempfile
import tomllib
import unittest
import unittest.mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import busim  # noqa: E402
import report_to_profile as rtp  # noqa: E402

DATA = os.path.join(ROOT, "tests", "data", "reports")
TREE = os.path.join(DATA, "release-3.2.3")
FIXTURES = os.path.join(ROOT, "evidence", "fixtures.toml")


def sample(name):
    with open(os.path.join(DATA, name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def setUpModule():
    """busim.lot_messages sets LOT_DIR in the environment and metadata.LOT: put both back after."""
    import metadata as md
    global _SAVED
    _SAVED = (os.environ.get("LOT_DIR"), md.LOT)


def tearDownModule():
    import metadata as md
    env, md.LOT = _SAVED
    if env is None:
        os.environ.pop("LOT_DIR", None)
    else:
        os.environ["LOT_DIR"] = env


class Converter(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = self.tmp.name
        os.makedirs(os.path.join(self.out, "evidence"))
        with open(FIXTURES, encoding="utf-8") as f, \
                open(os.path.join(self.out, "evidence", "fixtures.toml"), "w", encoding="utf-8") as g:
            g.write(f.read())

    def tearDown(self):
        self.tmp.cleanup()

    def convert(self, report, *args, name="rep-test"):
        if isinstance(report, dict):
            path = os.path.join(self.out, "report.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(report, f)
        else:
            path = os.path.join(DATA, report + ".json")
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = rtp.main([path, "--release", TREE, "--name", name, "--out", self.out, *args])
        return code, out.getvalue(), err.getvalue()

    def profile(self, name="rep-test"):
        path = os.path.join(self.out, "bench", "profiles", name + ".toml")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        return path, text, tomllib.loads(text)

    # -- refusals: what a report cannot give ---------------------------------------------------

    def test_no_traffic_fails_and_says_what_is_missing(self):
        code, _, err = self.convert("wtc-ob-nohex")
        self.assertEqual(code, 1)
        self.assertIn("traffic of the other participants", err)
        self.assertIn("--supplement", err)
        self.assertFalse(os.path.exists(os.path.join(self.out, "bench")))

    def test_a_run_that_scans_the_address_is_enough(self):
        supplement = os.path.join(self.out, "s.toml")
        with open(supplement, "w") as f:
            f.write('reason = "the user ran --scanconfig=08"\nruns = ["08"]\n')
        code, out, _ = self.convert("wtc-ob-nohex", "--supplement", supplement)
        self.assertEqual(code, 0, out)
        _, _, doc = self.profile()
        self.assertEqual(doc["run"][0]["files"]["08"], "kromschroeder/08.w.ob.HW5103.csv")
        self.assertEqual(doc["run"][0]["status"]["message"], "")  # no status traffic: nothing holds it

    def test_not_a_report(self):
        for bad, words in (({"kind": "other"}, "not an installation report"),
                           ({"data": {"report": {"kind": rtp.KIND}}}, "diagnostics download")):
            with self.subTest(words):
                code, _, err = self.convert(bad)
                self.assertEqual(code, 1)
                self.assertIn(words, err)

    def test_unknown_versions_and_empty_reports(self):
        for change, words in ((lambda r: r["raw"].update(list_version=2), "list_version"),
                              (lambda r: r["raw"].update(raw_reads="bridge too old", requests=[]), "holds no reads")):
            report = sample("wtc-ob-nohex")
            change(report)
            with self.subTest(words):
                code, _, err = self.convert(report)
                self.assertEqual(code, 1)
                self.assertIn(words, err)

    def test_not_json(self):
        path = os.path.join(self.out, "r.json")
        with open(path, "w") as f:
            f.write("import os\n")
        with contextlib.redirect_stderr(io.StringIO()) as err:
            code = rtp.main([path, "--release", TREE, "--name", "rep-test", "--out", self.out])
        self.assertEqual(code, 1)
        self.assertIn("not a JSON file", err.getvalue())

    # -- the two installations of the hand-written profiles -------------------------------------

    def test_wtc_ob_alone_equivalent(self):
        """Same devices, runs, files, status and allowed errors as bench/profiles/wtc-ob-alone.toml,
        and the same 33 readings to read back."""
        code, out, err = self.convert("wtc-ob-nohex", "--supplement", os.path.join(DATA, "wtc-ob.supplement.toml"),
                                      "--link-evidence", "wtc-ob-third-party-reads")
        self.assertEqual(code, 0, err)
        path, _, doc = self.profile()
        hand = busim.Profile(os.path.join(ROOT, "bench", "profiles", "wtc-ob-alone.toml"), TREE, FIXTURES)
        made = busim.Profile(path, TREE, FIXTURES)
        self.assertEqual({a: d.ident for a, d in made.devices.items()}, {a: d.ident for a, d in hand.devices.items()})
        self.assertEqual(len(made.expected_reads), len(hand.expected_reads))
        self.assertEqual(len(made.expected_reads), 33)
        self.assertEqual([r["scan"] for r in doc["run"]], ["", "08"])
        self.assertEqual([r["files"] for r in doc["run"]], [r["files"] for r in hand.doc["run"]])
        self.assertEqual([r["status"] for r in doc["run"]], [r["status"] for r in hand.doc["run"]])
        self.assertEqual([r["allowed_errors"] for r in doc["run"]], [r["allowed_errors"] for r in hand.doc["run"]])
        self.assertIn("known_limit", doc["run"][0])
        self.assertIn("no new reading", out)

    def test_wtc25a_wrsol_equivalent(self):
        """The release copy has no file for the room units: those are left to the reviewer; the rest
        is bench/profiles/wtc25a-0315-wrsol.toml."""
        code, out, err = self.convert("wtc25a-nohex", "--supplement", os.path.join(DATA, "wtc25a.supplement.toml"),
                                      "--link-evidence", "second-installation-ebus2mqtt")
        self.assertEqual(code, 0, err)
        path, _, doc = self.profile()
        hand = busim.Profile(os.path.join(ROOT, "bench", "profiles", "wtc25a-0315-wrsol.toml"), TREE, FIXTURES)
        made = busim.Profile(path, TREE, FIXTURES)
        self.assertEqual({a: d.ident for a, d in made.devices.items()}, {a: d.ident for a, d in hand.devices.items()})
        self.assertEqual(len(made.expected_reads), len(hand.expected_reads))
        run, hand_run = doc["run"][0], hand.doc["run"][0]
        for addr in ("08", "51"):
            self.assertEqual(run["files"][addr], hand_run["files"][addr])
        self.assertEqual(run["files"]["35"], "")  # not in the copy of the release: review
        self.assertIn("35: the report has circuit fs1, the release under test has no file", out)
        self.assertEqual(run["status"], hand_run["status"])
        import re
        # the hand-written patterns are the lines ebusd gives; each is allowed by a pattern made here
        for line in hand_run["allowed_errors"]:
            self.assertTrue(any(re.search(p, line) for p in run["allowed_errors"]), line)

    def test_hex_and_no_hex_reports_give_the_same_devices(self):
        """Without --enablehex the identification still comes through ebusd's scan message."""
        sup = ("--supplement", os.path.join(DATA, "wtc25a.supplement.toml"))
        self.assertEqual(self.convert("wtc25a-nohex", *sup, name="rep-a")[0], 0)
        self.assertEqual(self.convert("wtc25a-hex", *sup, name="rep-b")[0], 0)
        a, b = self.profile("rep-a")[2], self.profile("rep-b")[2]
        self.assertEqual([d["ident"] for d in a["device"]], [d["ident"] for d in b["device"]])
        self.assertEqual(a["run"], b["run"])

    def test_identification_composed_when_the_report_has_no_bytes(self):
        report = sample("wtc-ob-nohex")
        for r in report["raw"]["requests"]:
            if r["id"] == "identification":
                r["answer"] = None
        code, out, _ = self.convert(report, "--supplement", os.path.join(DATA, "wtc-ob.supplement.toml"))
        self.assertEqual(code, 0)
        _, text, doc = self.profile()
        self.assertEqual(doc["device"][0]["ident"], "0a 50 57 23 20 20 20 05 20 51 03")
        self.assertIn("composed from the scan result", text)
        self.assertIn("review: 08: identification composed", out)

    # -- new readings: a fixture block and a record that fixtures.py accepts ------------------------

    def test_new_readings_become_fixtures_with_their_record(self):
        report = sample("wtc-ob-nohex")
        for r in report["raw"]["requests"]:
            if r["id"] == "i11":
                r["answer"], r["decoded"] = "020a01", "26.6"
        code, out, err = self.convert(report, "--supplement", os.path.join(DATA, "wtc-ob.supplement.toml"))
        self.assertEqual(code, 0, err)
        self.assertIn("readings appended", out)
        with open(os.path.join(self.out, "evidence", "fixtures.toml"), encoding="utf-8") as f:
            text = f.read()
        self.assertIn('{ message = "Load", master = "d8 50 10", slave = "0a 01", expect = { value = 26.6 } }', text)
        import fixtures as fx
        import metadata as md
        msgs = busim.lot_messages(TREE)
        readings = [r for r in fx.load(os.path.join(self.out, "evidence", "fixtures.toml"))
                    if r["evidence"] == "rep-test"]
        self.assertEqual(len(readings), 1)
        saved = md.EVIDENCE
        md.EVIDENCE = os.path.join(self.out, "evidence")
        try:
            _, bad = fx.structure(readings, msgs)
        finally:
            md.EVIDENCE = saved
        self.assertEqual(bad, [])
        path, _, doc = self.profile()
        self.assertEqual(doc["device"][0]["evidence_only"], ["rep-test"])
        made = busim.Profile(path, TREE, os.path.join(self.out, "evidence", "fixtures.toml"))
        self.assertEqual([(c, m) for c, m, _ in made.expected_reads], [("ob", "Load")])

    def test_bytes_ebusd_sent_otherwise_are_kept_out(self):
        report = sample("wtc-ob-nohex")
        for r in report["raw"]["requests"]:
            if r["id"] == "p31":
                r["sent"] = "08502204f4270000"
        code, out, _ = self.convert(report, "--supplement", os.path.join(DATA, "wtc-ob.supplement.toml"))
        self.assertEqual(code, 0)
        self.assertIn("review: 08:p31: ebusd sent 08502204f4270000", out)
        _, text, _ = self.profile()
        self.assertNotIn("# p31", text)

    # -- rule 4: only what the converter reads, checked -----------------------------------------

    def test_free_text_and_unknown_keys_are_dropped(self):
        report = sample("integration-nohex")
        site = "Boiler room of Somewhere School 203.0.113.7 host.example"
        report["serial"] = site
        report["raw"]["requests"][0]["error"] = "ERR: " + site
        report["raw"]["requests"][0]["label"] = site
        report["raw"]["devices"][0]["ident"] = "Wé\x01"
        report["raw"]["devices"][1]["manufacturer"] = site
        report["diagnostics"]["entry"] = {"title": site}
        report["summary"]["devices"] = [site]
        report["raw"]["requests"][5]["decoded"] = site
        supplement = os.path.join(self.out, "s.toml")
        with open(supplement, "w") as f:
            f.write('reason = "test"\n[[traffic]]\nreason = "test"\nscan_cycle = "00"\n')
        with unittest.mock.patch.object(rtp, "validate", lambda doc: None):  # schema refuses the extra key
            code, out, err = self.convert(report, "--supplement", supplement)
        self.assertEqual(code, 0, err)
        written = out
        for path in (os.path.join(self.out, "bench", "profiles", "rep-test.toml"),
                     os.path.join(self.out, "evidence", "rep-test.md"),
                     os.path.join(self.out, "evidence", "fixtures.toml")):
            with open(path, encoding="utf-8") as f:
                written += f.read()
        for word in ("Somewhere", "203.0.113.7", "host.example", "é"):
            self.assertNotIn(word, written)
        self.assertIn("dropped: report: key not read (serial)", out)
        self.assertIn("dropped: raw.devices: manufacturer not known", out)
        self.assertIn("dropped: raw.requests: decoded text that is not field values", out)
        self.assertIn("dropped: raw.requests: answer without data", out)  # the fake ebusd's answers
        self.assertIn("no new reading", out)  # no reading of an answer without data
        self.assertIn("**Masters ebusd had seen**", written)  # from the diagnostics, addresses only

    def test_files_of_the_addon_folder_are_the_releases(self):
        """The add-on loads the release's files from a folder of its own (weishaupt2mqtt/): the same file
        name in the lot folder is expected; a file of another folder that the release lacks is not."""
        report = copy.deepcopy(sample("integration-nohex"))
        for a in report["diagnostics"]["ebusd"]["addresses"]:
            a["files"] = [f.replace("kromschroeder/", "weishaupt2mqtt/", 1) for f in a["files"]]
            if a["address"] == "15":
                a["files"] = ["tem/15..sol.SW2522.csv"]
        code, out, err = self.convert(report, "--assume", "scan-cycle")
        self.assertEqual(code, 0, err)
        _, _, doc = self.profile()
        self.assertEqual(doc["run"][0]["files"]["51"], "kromschroeder/51.w.em2.csv")
        self.assertIn("51: the report's ebusd loaded weishaupt2mqtt/51.w.em2.csv", out)
        self.assertEqual(doc["run"][0]["files"]["15"], "")
        self.assertIn("15: the report's ebusd loaded tem/15..sol.SW2522.csv, which the release under test", out)

    def test_schema_takes_the_samples(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest("jsonschema not installed")
        with open(os.path.join(ROOT, "schemas", "installation-report.schema.json"), encoding="utf-8") as f:
            schema = json.load(f)
        jsonschema.Draft202012Validator.check_schema(schema)
        validator = jsonschema.Draft202012Validator(schema)
        for name in ("wtc-ob-nohex", "wtc-ob-hex", "wtc25a-nohex", "wtc25a-hex", "integration-nohex"):
            with self.subTest(name):
                self.assertEqual([e.message for e in validator.iter_errors(sample(name))], [])
        bad = copy.deepcopy(sample("integration-nohex"))
        bad["report_version"] = 2
        self.assertTrue(list(validator.iter_errors(bad)))


if __name__ == "__main__":
    unittest.main()


class Issue(unittest.TestCase):
    """scripts/report_from_issue.py: the link of the report, from the issue's text only."""

    def issue(self, body="", labels=("installation report",), author="someone", pr=False):
        issue = {"user": {"login": author}, "body": body, "labels": [{"name": n} for n in labels]}
        if pr:
            issue["pull_request"] = {}
        return issue

    def test_the_last_report_of_the_author(self):
        import report_from_issue as rfi
        a = "https://github.com/user-attachments/files/123/weishaupt-installation-report.json"
        b = "https://github.com/user-attachments/files/456/weishaupt-installation-report.json"
        other = "https://github.com/user-attachments/files/789/weishaupt-installation-report.json"
        comments = [{"user": {"login": "someone"}, "body": f"new one: [file]({b})"},
                    {"user": {"login": "stranger"}, "body": f"mine [x]({other})"}]
        self.assertEqual(rfi.find(self.issue(f"[weishaupt-installation-report.json]({a})"), comments, "owner"), b)
        comments.append({"user": {"login": "Owner"}, "body": other})
        self.assertEqual(rfi.find(self.issue(a), comments, "owner"), other)

    def test_refusals(self):
        import report_from_issue as rfi
        link = "https://github.com/user-attachments/files/1/r.json"
        for issue, comments, words in (
                (self.issue(link, labels=()), [], "label"),
                (self.issue(link, pr=True), [], "pull request"),
                (self.issue("no file"), [{"user": {"login": "stranger"}, "body": link}], "no .json file"),
                (self.issue("https://evil.example/files/1/r.json https://github.com/user-attachments/files/1/r.json.sh"),
                 [], "no .json file"),
                (self.issue("https://github.com/user-attachments/files/1/$(id).json"), [], "no .json file")):
            with self.subTest(words), self.assertRaises(ValueError) as e:
                rfi.find(issue, comments, "owner")
            self.assertIn(words, str(e.exception))


class Workflow(unittest.TestCase):
    def test_inputs_reach_the_shell_through_the_environment(self):
        """No ${{ inputs.* }} or issue text inside a run: line (script injection); the token's rights
        are those the pull request needs."""
        import re
        path = os.path.join(ROOT, ".github", "workflows", "report-to-bench.yml")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        runs = re.findall(r"run: \|\n((?:\s{10,}.*\n)+)|run: (.*)", text)
        for block in runs:
            self.assertNotIn("${{", "".join(block))
        self.assertIn("permissions:\n  contents: write\n  pull-requests: write\n\n", text)
        self.assertIn("python3 -I scripts/report_to_profile.py", text)
        self.assertNotIn("gh issue comment", text)
        self.assertIn("gh pr create --draft", text)
