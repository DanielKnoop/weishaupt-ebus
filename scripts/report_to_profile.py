#!/usr/bin/env python3
"""An installation report (schemas/installation-report.schema.json) made into a test-bench profile.

    scripts/report_to_profile.py <report.json> --release <archive or CSV tree>
                                 (--issue N | --name NAME) [--supplement FILE.toml]
                                 [--link-evidence RECORD ...] [--out ROOT] [--date YYYY-MM-DD]

Writes, under ROOT (default: this workbench):
  bench/profiles/<name>.toml   the installation: its devices (identification answer, the raw answers
                               of the report as `answers`, the circuits whose readings answer), its
                               traffic, the runs and what each expects;
  evidence/<name>.md           the record the readings cite: the report's requests and answers on
                               table rows, its versions, and what the report cannot say;
  evidence/fixtures.toml       a block per circuit: the reads made through a definition, with the
                               value the user's ebusd decoded (appended; readings already on record
                               are not repeated, see --link-evidence).
Prints what it wrote, what it dropped from the report and why, and what remains for a reviewer.

The report is untrusted data: it is parsed as JSON only and nothing in it is executed, evaluated or
used as a path. Only the fields listed in READ are read, each checked against a strict pattern;
anything else is dropped and listed. Free text of the report (ebusd's errors, labels, decoded text
other than field values) is never copied: rule 4, a report may name what it should not.

What a report (version 1) cannot give, and how the converter handles it:
  - the traffic of the other participants (status broadcasts from f1, requests of other masters):
    without it ebusd scans no address under `--scanconfig` (it scans a slave once it has seen it or
    its master). A --supplement gives traffic and runs, each with its reason; without one that makes
    every reported device reachable, the converter fails and says what is missing;
  - the scan option ebusd ran with (`--scanconfig` or `--scanconfig=08`): runs default to
    `--scanconfig` alone, a supplement can add others;
  - ebusd's own error lines: the runs allow only the errors that follow from the profile itself
    (an address scanned with nothing there, a device the report shows without a file), each with
    its reason; any other line fails the bench and is for the reviewer.

Supplement (TOML), every entry with a `reason`:
    reason = "why these assumptions"
    runs = ["", "08"]                  # scan option of each run: "" for --scanconfig, or an address
    [[traffic]]                        # as in a profile (fixture / telegram / scan_cycle, every, first)
    reason = "..."
    [[run]]                            # optional, per scan option: known_limit, status, allowed_errors
    scan = ""
    reason = "..."

Exit status: 0 written, 1 the report cannot make a profile (the reason is printed), 2 usage.
"""
import argparse
import json
import os
import re
import sys
import tempfile
import tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)

KIND = "weishaupt_installation_report"
REPORT_VERSIONS = {1}
LIST_VERSIONS = {1, 2}
MAX_BYTES = 2_000_000
MASTERS = {0x00, 0x01, 0x03, 0x07, 0x0F, 0x10, 0x11, 0x13, 0x17, 0x1F, 0x30, 0x31, 0x33, 0x37, 0x3F,
           0x70, 0x71, 0x73, 0x77, 0x7F, 0xF0, 0xF1, 0xF3, 0xF7, 0xFF}
EBUSD_ADDRESS = 0x31

ADDRESS = re.compile(r"[0-9a-f]{2}")
HEX = re.compile(r"(?:[0-9a-f]{2})+")
REQUEST_ID = re.compile(r"[a-z0-9_]{1,40}")
VERSION = re.compile(r"[0-9A-Za-z.+~_ -]{1,40}")
SWHW = re.compile(r"[0-9]{4}")
IDENT = re.compile(r"[\x20-\x7e]{0,5}")
CIRCUIT = re.compile(r"[a-z0-9_]{1,20}")
DEFINITION = re.compile(r"[a-z0-9_.]{1,20}/[A-Za-z0-9_]{0,60}")
FILE = re.compile(r"[a-z0-9_]{1,20}/[0-9a-f]{2}\.[A-Za-z0-9_.]{0,60}\.csv")
VALUE = re.compile(r"-?[0-9]{1,9}(?:\.[0-9]{1,6})?|-|[A-Za-z0-9_]{1,40}")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
SCAN_NAME = re.compile(r"(?P<zz>[0-9a-f]{2})\.(?P<id>[^.]*)\.(?P<circuit>[^.]+)"
                       r"(?:\.SW(?P<sw>\d{4}))?(?:\.HW(?P<hw>\d{4}))?\.csv")
# Manufacturer names ebusd prints in `info`, and their code; completed from the release's broadcast.csv.
MANUFACTURERS = {"kromschroeder": "50", "kromschröder": "50", "tem": "10"}
DISPLAY = {"kromschroeder": "Kromschroeder", "kromschröder": "Kromschroeder", "tem": "TEM"}

ASSUMED_SCAN_CYCLE = """Assumed, not in the report (--assume scan-cycle): a master 00 asks every device for its
identification, so that ebusd scans every reported device and loads its file. The status broadcast and
the traffic of the installation's own masters are unknown: replace this with what the installation has."""

READ = {
    "report": ["kind", "report_version", "source", "created", "summary", "raw", "diagnostics", "ebusd"],
    "summary": ["companion", "definitions", "ebusd", "bridge", "bridge_definitions", "transport"],
    "raw": ["list_version", "raw_reads", "devices", "requests"],
    "device": ["address", "manufacturer", "ident", "software", "hardware", "circuits"],
    "request": ["id", "address", "telegram", "via", "definition", "sent", "answer", "decoded", "error"],
    "address": ["address", "role", "own", "files"],
}


class Refused(Exception):
    """The report cannot make a profile; the text says why."""


class Dropped:
    """What the converter did not take from the report, counted by kind (never the values)."""

    def __init__(self):
        self.items = {}

    def add(self, what, n=1):
        self.items[what] = self.items.get(what, 0) + n

    def lines(self):
        return [f"{what}: {n}" for what, n in sorted(self.items.items())]


def _ok(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def _keys(obj, allowed, where, dropped):
    for key in obj:
        if key not in allowed:
            dropped.add(f"{where}: key not read ({key if _ok(REQUEST_ID, key) else 'unnamed'})")


# ---------------------------------------------------------------------------------------------
# reading the report


def load_report(path):
    """The report as a dict, parsed as JSON only, of a bounded size."""
    if os.path.getsize(path) > MAX_BYTES:
        raise Refused(f"the file has more than {MAX_BYTES} bytes: not an installation report")
    with open(path, "rb") as f:
        data = f.read()
    try:
        doc = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise Refused(f"not a JSON file ({e.__class__.__name__})") from None
    if isinstance(doc, dict) and doc.get("kind") != KIND and isinstance(doc.get("data"), dict) \
            and isinstance(doc["data"].get("report"), dict):
        raise Refused("this is the diagnostics download of the integration, which holds the report without its "
                      "diagnostics: attach the report itself (the button's download link)")
    if not isinstance(doc, dict) or doc.get("kind") != KIND:
        raise Refused(f"not an installation report (kind is not {KIND})")
    return doc


def validate(doc):
    """Schema check when jsonschema is installed (CI, the workflow); the converter checks every
    field it reads itself in any case."""
    try:
        import jsonschema
    except ImportError:
        return
    with open(os.path.join(ROOT, "schemas", "installation-report.schema.json"), encoding="utf-8") as f:
        schema = json.load(f)
    errors = sorted(jsonschema.Draft202012Validator(schema).iter_errors(doc), key=lambda e: list(e.path))
    if errors:
        first = errors[0]
        where = "/".join(str(p) for p in first.path) or "(top)"
        raise Refused(f"the report does not match schemas/installation-report.schema.json at {where}: "
                      f"{first.validator} ({len(errors)} problem(s))")


def read_report(doc, dropped):
    """The facts the profile needs, each checked; everything else dropped and counted."""
    _keys(doc, READ["report"] + ["issue_url", "redacted"], "report", dropped)
    if "report_version" in doc and doc["report_version"] not in REPORT_VERSIONS:
        raise Refused(f"report version {doc['report_version']!r}: this converter reads {sorted(REPORT_VERSIONS)}")
    raw = doc.get("raw")
    if not isinstance(raw, dict):
        raise Refused("the report has no raw part")
    _keys(raw, READ["raw"] + ["planned", "sent", "not_sent_over_cap"], "raw", dropped)
    if raw.get("raw_reads") in ("no answer", "bridge too old"):
        raise Refused(f"the report holds no reads: the bridge {raw['raw_reads']}")
    if raw.get("list_version") not in LIST_VERSIONS:
        raise Refused(f"request list_version {raw.get('list_version')!r}: this converter reads {sorted(LIST_VERSIONS)}")
    created = doc.get("created")
    date = created[:10] if isinstance(created, str) and DATE.fullmatch(created[:10]) else None
    out = {"date": date, "standalone": doc.get("source") == "standalone", "versions": {}, "devices": {},
           "requests": [], "files": {}, "masters": [], "raw_reads": raw.get("raw_reads")}
    summary = doc.get("summary") if isinstance(doc.get("summary"), dict) else {}
    for key in READ["summary"]:
        value = summary.get(key)
        if value is None:
            continue
        if _ok(VERSION, str(value)):
            out["versions"][key] = str(value)
        else:
            dropped.add(f"summary.{key}: not a version")
    if out["standalone"] and isinstance(doc.get("ebusd"), dict):
        value = doc["ebusd"].get("version")
        if _ok(VERSION, value):
            out["versions"]["ebusd"] = value.removeprefix("ebusd ")
    if summary:
        dropped.add("summary: keys not read (device lines, failures, set-up: rebuilt from the raw part)",
                    len([k for k in summary if k not in READ["summary"]]))
    for d in raw.get("devices") or []:
        if not isinstance(d, dict) or not _ok(ADDRESS, d.get("address")):
            dropped.add("raw.devices: entry without a valid address")
            continue
        _keys(d, READ["device"], "raw.devices", dropped)
        dev = {"address": d["address"]}
        mf = d.get("manufacturer")
        dev["manufacturer"] = mf.lower() if isinstance(mf, str) and mf.lower() in MANUFACTURERS else None
        if mf is not None and dev["manufacturer"] is None:
            dropped.add("raw.devices: manufacturer not known to the converter")
        dev["ident"] = d.get("ident") if _ok(IDENT, d.get("ident")) else None
        if d.get("ident") is not None and dev["ident"] is None:
            dropped.add("raw.devices: identification text with characters other than printable ASCII")
        for key in ("software", "hardware"):
            dev[key] = d.get(key) if _ok(SWHW, d.get(key)) else None
        circuits = [c for c in d.get("circuits") or [] if _ok(CIRCUIT, c)]
        if len(circuits) != len(d.get("circuits") or []):
            dropped.add("raw.devices: circuit names not read")
        dev["circuits"] = circuits
        out["devices"][dev["address"]] = dev
    for r in raw.get("requests") or []:
        if not isinstance(r, dict):
            dropped.add("raw.requests: not an object")
            continue
        _keys(r, READ["request"] + ["label", "note", "at"], "raw.requests", dropped)
        if not (_ok(REQUEST_ID, r.get("id")) and _ok(ADDRESS, r.get("address")) and _ok(HEX, r.get("telegram"))
                and r["telegram"].startswith(r["address"]) and r.get("via") in ("definition", "hex")):
            dropped.add("raw.requests: entry with an invalid id, address, telegram or via")
            continue
        req = {"id": r["id"], "address": r["address"], "telegram": r["telegram"], "via": r["via"],
               "definition": r.get("definition") if _ok(DEFINITION, r.get("definition")) else None,
               "sent": r.get("sent") if _ok(HEX, r.get("sent")) else None,
               "answer": None, "values": None, "failed": r.get("error") is not None}
        answer = r.get("answer")
        if _ok(HEX, answer) and len(answer) > 2 and int(answer[:2], 16) == len(answer) // 2 - 1:
            req["answer"] = answer[2:]  # without the length byte
        elif answer == "00":
            dropped.add("raw.requests: answer without data (a read answers data)")
        elif answer is not None:
            dropped.add("raw.requests: answer that is not a length byte and its data")
        decoded = r.get("decoded")
        if isinstance(decoded, str) and req["definition"] and not req["definition"].startswith("scan."):
            values = decoded.strip().split(";")
            if all(_ok(VALUE, v.strip()) for v in values):
                req["values"] = [v.strip() for v in values]
            else:
                dropped.add("raw.requests: decoded text that is not field values")
        elif decoded is not None:
            dropped.add("raw.requests: decoded text of the identification (not a value)")
        if r.get("error") is not None:
            dropped.add("raw.requests: error text (not copied; the request counts as failed)")
        out["requests"].append(req)
    diagnostics = doc.get("diagnostics") if isinstance(doc.get("diagnostics"), dict) else None
    if diagnostics is not None:
        ebusd = diagnostics.get("ebusd") if isinstance(diagnostics.get("ebusd"), dict) else {}
        version = ebusd.get("version")
        if _ok(VERSION, version):
            out["versions"].setdefault("ebusd", version)
        for a in ebusd.get("addresses") or []:
            if not isinstance(a, dict) or not _ok(ADDRESS, a.get("address")):
                continue
            if a.get("role") == "master" and not a.get("own"):
                out["masters"].append(a["address"])
            if a.get("role") == "slave" and not a.get("own"):
                files = [f for f in a.get("files") or [] if _ok(FILE, f)]
                if len(files) != len(a.get("files") or []):
                    dropped.add("diagnostics: file names not read")
                out["files"][a["address"]] = files
        dropped.add("diagnostics: keys not read (entry, reader, readings, writes, …)",
                    len([k for k in diagnostics if k != "ebusd"]))
    if not out["devices"]:
        raise Refused("the report lists no device: ebusd had scanned nothing when it was made")
    return out


# ---------------------------------------------------------------------------------------------
# the release


def release_tree(path, tmp):
    import bench
    return bench.unpack(path, tmp)


def lot_folder(tree):
    return "kromschroeder" if os.path.isdir(os.path.join(tree, "kromschroeder")) else "wolf"


def manufacturers(tree):
    import scancheck
    names = dict(MANUFACTURERS)
    for name, code in scancheck.manufacturers(tree).items():
        names.setdefault(name, code)
    return names


def folder_of(manufacturer, tree):
    if manufacturer in ("kromschroeder", "kromschröder"):
        return lot_folder(tree)
    return manufacturer


def file_for(dev, circuit, tree):
    """The file of `circuit` the release has for this device (zz, SW and HW of the name, where it
    has them, match), relative to the tree; None when there is none, "?" when several fit."""
    folder = folder_of(dev["manufacturer"], tree)
    if not folder or not os.path.isdir(os.path.join(tree, folder)):
        return None
    hits = []
    for name in sorted(os.listdir(os.path.join(tree, folder))):
        m = SCAN_NAME.fullmatch(name)
        if not m or m["zz"] != dev["address"] or m["circuit"] != circuit:
            continue
        if (m["sw"] and m["sw"] != dev["software"]) or (m["hw"] and m["hw"] != dev["hardware"]):
            continue
        hits.append(f"{folder}/{name}")
    return hits[0] if len(hits) == 1 else ("?" if hits else None)


# ---------------------------------------------------------------------------------------------
# building the profile


def compose_ident(dev, codes):
    """The 07 04 answer composed from the scan result: manufacturer, ID padded with spaces, software,
    hardware (ff ff where the result has none)."""
    code = codes.get(dev["manufacturer"] or "")
    if code is None or dev["ident"] is None:
        return None
    sw = dev["software"] or "ffff"
    hw = dev["hardware"] or "ffff"
    data = code + dev["ident"].ljust(5)[:5].encode("ascii").hex() + sw + hw
    return "0a" + data


def spaced(hexstr):
    return " ".join(hexstr[i:i + 2] for i in range(0, len(hexstr), 2))


def toml_str(text):
    return json.dumps(text, ensure_ascii=False)


def seen_addresses(devices, traffic, msgs, scan):
    """The addresses ebusd scans in a run: the scan address, the source and target of every telegram
    of the traffic and the slave of each master it sees, every device a scan cycle asks
    (BusHandler::getNextScanAddress: a slave once it or its master has been seen)."""
    seen = set()
    if scan:
        seen.add(int(scan, 16))
    for t in traffic:
        pairs = []
        if "fixture" in t:
            m = msgs.get(t["fixture"], {})
            if m.get("qq"):
                pairs.append((int(m["qq"], 16), int(m["zz"], 16)))
        elif "telegram" in t:
            raw = bytes.fromhex(t["telegram"].replace(" ", "").split("/")[0])
            pairs.append((raw[0], raw[1]))
        elif "scan_cycle" in t:
            qq = int(t["scan_cycle"], 16)
            pairs += [(qq, int(a, 16)) for a, d in devices.items() if d.get("ident")]
        for qq, zz in pairs:
            for a in (qq, zz):
                if a in MASTERS and a != EBUSD_ADDRESS:
                    seen.add((a + 5) & 0xFF)
                elif a != 0xFE:
                    seen.add(a)
    return seen


def _collect_devices(report, msgs, on_record, codes, fx):
    """Build device entries, raw answers, fixture readings, and notes from the report."""
    by_address = {}
    for req in report["requests"]:
        by_address.setdefault(req["address"], []).append(req)
    devices, record_rows, readings, already, notes, review = {}, [], {}, {}, [], []
    for addr, dev in sorted(report["devices"].items()):
        if dev["manufacturer"] is None and dev["ident"] is None and dev["software"] is None:
            notes.append(f"{addr}: listed by ebusd without a scan answer (did not answer): no device")
            continue
        entry = {"slave": addr, "comments": [], "answers": [], "circuits": []}
        ident_req = next((r for r in by_address.get(addr, []) if r["id"] == "identification" and r["answer"]), None)
        if ident_req:
            entry["ident"] = spaced(f"{len(ident_req['answer']) // 2:02x}" + ident_req["answer"])
            entry["ident_note"] = "the report's identification answer"
            composed = compose_ident(dev, codes)
            if composed and composed != f"{len(ident_req['answer']) // 2:02x}" + ident_req["answer"]:
                notes.append(f"{addr}: the identification answer has bytes ebusd's text does not show "
                             f"(the composed answer would differ): the raw answer is used")
        else:
            composed = compose_ident(dev, codes)
            if composed is None:
                review.append(f"{addr}: no identification answer and none can be composed (manufacturer "
                              f"or ID unknown): the device is left out")
                continue
            entry["ident"] = spaced(composed)
            entry["ident_note"] = (f"composed from the scan result {dev['manufacturer']};{dev['ident']};"
                                   f"{dev['software'] or '-'};{dev['hardware'] or '-'}")
            review.append(f"{addr}: identification composed from ebusd's text; bytes the text does not show "
                          f"(non-printable ID characters) are spaces here")
        for req in by_address.get(addr, []):
            if req["id"] == "identification":
                if req["answer"]:
                    record_rows.append((addr, req, "identification"))
                continue
            if req["answer"] is None:
                continue
            body = req["telegram"][2:]
            if req["via"] == "definition" and req["sent"] and req["sent"] != req["telegram"]:
                review.append(f"{addr}:{req['id']}: ebusd sent {req['sent']} for {req['definition']}, the list "
                              f"asks {req['telegram']}: the answer belongs to ebusd's bytes, kept out")
                continue
            record_rows.append((addr, req, req["definition"] or "raw"))
            entry["answers"].append((spaced(body), spaced(req["answer"]), req["id"]))
            if req["via"] != "definition" or not req["definition"] or req["values"] is None:
                continue
            circuit, message = req["definition"].split("/", 1)
            m = msgs.get(req["definition"])
            data = body[6:]
            if m is None or "r" not in m["ids"] or m["ids"]["r"][4:] != data:
                review.append(f"{addr}:{req['id']}: {req['definition']} of the release under test does not send "
                              f"{spaced(body)}: no fixture, the raw answer stays")
                continue
            fields = [f for f in m["fields"] if not f["type"].startswith("IGN")]
            if len(fields) != len(req["values"]):
                review.append(f"{addr}:{req['id']}: {len(req['values'])} values for {len(fields)} fields of "
                              f"{req['definition']}: no fixture")
                continue
            expect = {f["name"]: "-" if v == "-" else fx.typed(v, f) for f, v in zip(fields, req["values"], strict=False)}
            key = (circuit, message, spaced(data), spaced(req["answer"]))
            if key in on_record:
                already.setdefault(on_record[key], []).append(req["definition"])
                if circuit not in entry["circuits"]:
                    entry["circuits"].append(circuit)
                continue
            readings.setdefault(circuit, []).append((message, spaced(data), spaced(req["answer"]), expect))
            if circuit not in entry["circuits"]:
                entry["circuits"].append(circuit)
        devices[addr] = entry
    return devices, record_rows, readings, already, notes, review


def _resolve_files(report, devices, tree, notes, review):
    """Map each reported device address to the scan file expected in the release under test."""
    files = {}
    for addr in devices:
        dev = report["devices"][addr]
        reported = report["files"].get(addr)
        if reported is None:
            reported = []
            for c in dev["circuits"]:
                f = file_for(dev, c, tree)
                if f == "?":
                    review.append(f"{addr}: several files of the release fit circuit {c}: none expected")
                elif f is None:
                    review.append(f"{addr}: the report has circuit {c}, the release under test has no file for it: "
                                  f"none expected")
                else:
                    reported.append(f)
        kept = []
        for f in reported:
            lot_name = f.replace("kromschroeder/", lot_folder(tree) + "/", 1)
            in_lot = "kromschroeder/" + f.split("/", 1)[1]
            if os.path.exists(os.path.join(tree, lot_name)):
                kept.append(f)
            elif os.path.exists(os.path.join(tree, lot_folder(tree), f.split("/", 1)[1])):
                # the add-on loads the release's files from a folder of its own (weishaupt2mqtt/): the
                # same file name in the lot folder is the file of the release under test
                kept.append(in_lot)
                notes.append(f"{addr}: the report's ebusd loaded {f}: the release's {in_lot} expected")
            else:
                review.append(f"{addr}: the report's ebusd loaded {f}, which the release under test does not have: "
                              f"none expected")
        if len(kept) > 1:
            review.append(f"{addr}: ebusd loaded {len(kept)} files there; the bench checks the first")
        files[addr] = kept[0] if kept else ""
    return files


def _build_runs(devices, files, traffic, msgs, supplement, notes):
    """Compute per-scan-option expectations and validate reachability against traffic."""
    runs = list((supplement or {}).get("runs", [""]))
    overrides = {r.get("scan", ""): r for r in (supplement or {}).get("run", [])}
    run_specs, unreachable = [], set()
    for scan in runs:
        seen = seen_addresses(dict(devices), traffic, msgs, scan)
        run = {"scan": scan, "files": {}, "allowed": [], "status": None}
        for addr in sorted(devices):
            if int(addr, 16) in seen:
                run["files"][addr] = files[addr]
            else:
                run["files"][addr] = ""
                if files[addr]:
                    unreachable.add(addr)
        for a in sorted(seen):
            addr = f"{a:02x}"
            if a == EBUSD_ADDRESS + 5 or a in MASTERS:
                continue
            if addr not in devices:
                run["allowed"].append((f"scan config {addr}: ERR: read timeout",
                                       f"{addr} is scanned (it or its master is seen); the report has no device there"))
            elif not run["files"][addr]:
                run["allowed"].append((f"scan config {addr}: no file from \\S+ with prefix {addr} found",
                                       f"the report shows no file at {addr}"))
                run["allowed"].append((f"scan config {addr}: (list files in \\S+ )?ERR: element not found",
                                       f"the report shows no file at {addr}"))
        status = [t["fixture"] for t in traffic if "fixture" in t and t["fixture"].endswith("/Status")]
        loaded = {os.path.basename(f).split(".")[2] for f in run["files"].values() if f}
        run["status"] = next((s for s in status if s.split("/")[0] in loaded), "")
        over = overrides.get(scan, {})
        if "status" in over:
            run["status"] = over["status"]
        if "known_limit" in over:
            run["known_limit"] = over["known_limit"]
        run["allowed"] += [(e, over.get("reason", "supplement")) for e in over.get("allowed_errors", [])]
        run_specs.append(run)
    still = {a for a in unreachable if all(r["files"][a] == "" for r in run_specs)}
    if still and not any(r.get("known_limit") for r in run_specs):
        raise Refused(
            "the report does not give the traffic of the other participants (status broadcasts, requests of "
            f"other masters), and without it ebusd would scan none of {', '.join(sorted(still))} in any run, "
            "where the report's ebusd loaded a file. Give --supplement with [[traffic]] (each with its reason), "
            "or runs that scan these addresses (runs = [\"08\"])")
    if not traffic:
        notes.append("no traffic: the report has none; the status broadcast is not checked")
    for t in traffic:
        if not t.get("reason"):
            raise Refused("every [[traffic]] of the supplement needs a reason")
    return run_specs


def _format_profile(name, source, report, devices, evidence_only, traffic, run_specs, supplement):
    """Render the TOML bench profile text."""
    equipment = ", ".join(
        f"{a} {DISPLAY.get(report['devices'][a]['manufacturer'], '?')} {(report['devices'][a]['ident'] or '').strip()}".rstrip()
        + (f" SW {report['devices'][a]['software']}" if report['devices'][a]['software'] else "")
        + (f" HW {report['devices'][a]['hardware']}" if report['devices'][a]['hardware'] else "")
        for a in sorted(devices))
    lines = [f"# Generated by scripts/report_to_profile.py from an installation report ({source}).",
             f"# Readings and answers: evidence/{name}.md. Review before it lands: the runs' expectations follow",
             "# from the report and the supplement, not from a capture of the whole bus.",
             "#", "# Not in the report (version 1): the traffic of other participants, the scan option of its ebusd,",
             "# ebusd's own error lines." + (" Assumed here (supplement):" if supplement else "")]
    if supplement:
        lines += [f"#   {line}" for line in str(supplement.get("reason", "")).splitlines()]
    lines += ["", f"name = {toml_str(name)}", f"equipment = {toml_str(equipment)}", ""]
    for addr, entry in sorted(devices.items()):
        lines += ["[[device]]", f"slave = {toml_str(addr)}"]
        lines.append(f"ident = {toml_str(entry['ident'])}   # {entry['ident_note']}")
        if entry["circuits"]:
            lines.append(f"circuits = {json.dumps(entry['circuits'])}")
            lines.append(f"evidence_only = {json.dumps(evidence_only)}")
        for req, ans, rid in entry["answers"]:
            lines.append("[[device.answers]]")
            lines.append(f"request = {toml_str(req)}   # {rid}")
            lines.append(f"answer = {toml_str(ans)}")
        lines.append("")
    for t in traffic:
        lines.append("[[traffic]]" + f"   # {t['reason']}".replace("\n", " "))
        for k, v in t.items():
            if k != "reason":
                lines.append(f"{k} = {json.dumps(v)}")
        lines.append("")
    for run in run_specs:
        lines.append("[[run]]")
        lines.append(f"scan = {toml_str(run['scan'])}")
        if run.get("known_limit"):
            lines.append(f"known_limit = {toml_str(run['known_limit'])}")
        if run["allowed"]:
            lines.append("allowed_errors = [")
            for pattern, why in run["allowed"]:
                lines.append(f"  {toml_str(pattern)},   # {why}")
            lines.append("]")
        lines.append("[run.files]")
        for addr, f in sorted(run["files"].items()):
            lines.append(f"{toml_str(addr)} = {toml_str(f)}")
        lines.append("[run.status]")
        lines.append(f"message = {toml_str(run['status'])}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def build(report, tree, msgs, name, source, supplement, link_evidence, fixtures_path):
    """(profile text, record text, fixtures text, notes for the reviewer). Refused when the report
    and the supplement leave a reported device unreachable."""
    import fixtures as fx
    codes = manufacturers(tree)
    existing = fx.load(fixtures_path) if os.path.exists(fixtures_path) else []
    on_record = {(r.get("circuit"), r.get("message"), r.get("master"), r.get("slave")): r.get("evidence")
                 for r in existing}
    devices, record_rows, readings, already, notes, review = _collect_devices(report, msgs, on_record, codes, fx)
    for rec, defs in sorted(already.items()):
        if rec in link_evidence:
            notes.append(f"{len(defs)} read(s) already on record in {rec}, linked (--link-evidence): its readings "
                         f"of these circuits answer too")
        else:
            notes.append(f"{len(defs)} read(s) already on record in {rec} ({', '.join(sorted(set(defs))[:4])}…): "
                         f"not repeated; --link-evidence {rec} replays that record's readings")
    evidence_only = [name] + [r for r in link_evidence if r != name]
    files = _resolve_files(report, devices, tree, notes, review)
    traffic = list((supplement or {}).get("traffic", []))
    run_specs = _build_runs(devices, files, traffic, msgs, supplement, notes)
    profile = _format_profile(name, source, report, devices, evidence_only, traffic, run_specs, supplement)
    record = record_text(report, name, source, record_rows, devices, notes, review)
    fixtures_text = fixtures_block(name, source, report["date"], readings)
    return profile, record, fixtures_text, notes, review


def record_text(report, name, source, rows, devices, notes, review):
    v = report["versions"]
    out = [f"# Installation report: {', '.join(sorted(devices)) or 'no device'} ({source})", "",
           "**What**: the reads of an installation report (the fixed request list of the Home Assistant integration "
           "ha-weishaupt, list version 1), made into the bench profile "
           f"`bench/profiles/{name}.toml` by `scripts/report_to_profile.py`.", "",
           f"**How it was established**: bus reads by the reporting user's ebusd, read once on {report['date']}, "
           f"attached to {source}. "
           + ("Report of `report_core.py` run on its own. " if report["standalone"] else "Report of the integration. ")
           + "Raw reads " + str(report["raw_reads"]) + ".", "",
           "**Equipment**: " + "; ".join(
               f"`{a}` " + " ".join(x for x in (DISPLAY.get(report['devices'][a]['manufacturer'], '?'),
                                                 repr(report['devices'][a]['ident'] or ''),
                                                 'SW ' + (report['devices'][a]['software'] or '-'),
                                                 'HW ' + (report['devices'][a]['hardware'] or '-')))
               for a in sorted(devices)) + ".", "",
           "**Versions**: " + (", ".join(f"{k} {val}" for k, val in sorted(v.items())) or "not given") + ".", "",
           f"**Date**: {report['date']}", "",
           "## Reads", "",
           "Request as ZZ PB SB NN data (the source address is ebusd's); answer without its length byte.", "",
           "| Address | Request | Answer | Read through |", "|---|---|---|---|"]
    for addr, req, via in rows:
        out.append(f"| `{addr}` | `{spaced(req['telegram'])}` | `{spaced(req['answer'])}` | {via} |")
    if report["masters"]:
        out += ["", "**Masters ebusd had seen** (addresses only; their telegrams are not in a report of version 1): "
                + ", ".join(f"`{m}`" for m in sorted(report["masters"])) + "."]
    out += ["", "## Not verified", "",
            "- The values are those the user's ebusd decoded with the definitions of the report's version; no "
            "display of the device was compared.",
            "- Not in the report: the traffic of the other participants, the scan option of the user's ebusd, "
            "ebusd's own error lines (see the profile's comments for what the runs assume)."]
    out += [f"- {n}" for n in notes + review]
    return "\n".join(out) + "\n"


def fixtures_block(name, source, date, readings):
    if not readings:
        return ""
    out = [f"\n# {name}: reads of an installation report ({source}), converted by scripts/report_to_profile.py"]
    for circuit, items in sorted(readings.items()):
        out += ["[[block]]", f"evidence = {toml_str(name)}", f"date = {toml_str(date)}", f"circuit = {toml_str(circuit)}",
                'where = "row"', "readings = ["]
        for message, master, slave, expect in items:
            exp = ", ".join(f"{k} = {json.dumps(v)}" for k, v in expect.items())
            out.append(f"  {{ message = {toml_str(message)}, master = {toml_str(master)}, slave = {toml_str(slave)}, "
                       f"expect = {{ {exp} }} }},")
        out.append("]")
    return "\n".join(out) + "\n"


def load_supplement(path):
    if path is None:
        return None
    with open(path, "rb") as f:
        doc = tomllib.load(f)
    if not doc.get("reason"):
        raise Refused(f"{path}: a supplement needs its reason")
    for key in doc:
        if key not in ("reason", "runs", "traffic", "run"):
            raise Refused(f"{path}: unknown key {key}")
    for scan in doc.get("runs", []):
        if scan and not ADDRESS.fullmatch(scan):
            raise Refused(f"{path}: runs are \"\" or an address")
    return doc


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("report")
    ap.add_argument("--release", required=True, help="release archive or CSV tree the profile is built against")
    who = ap.add_mutually_exclusive_group(required=True)
    who.add_argument("--issue", type=int, help="issue of aghulas/weishaupt-ebus the report is attached to")
    who.add_argument("--name", help="profile and record name, for a report from elsewhere")
    ap.add_argument("--source", help="what the record cites as source (default: the issue)")
    ap.add_argument("--supplement", help="traffic and runs the report cannot give (TOML, each with its reason)")
    ap.add_argument("--assume", choices=["scan-cycle"],
                    help="scan-cycle: without a supplement, assume a master 00 that asks every reported device for "
                         "its identification (every device is scanned, as on a bus with another scanning master); "
                         "written into the profile as an assumption")
    ap.add_argument("--link-evidence", action="append", default=[],
                    help="a record already holding some of the report's reads: replay its readings too")
    ap.add_argument("--out", default=ROOT, help="workbench root to write into (default: this one)")
    ap.add_argument("--date", help="day of the reads, when the report has none (YYYY-MM-DD)")
    a = ap.parse_args(argv)
    name = f"report-issue-{a.issue}" if a.issue is not None else a.name
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,60}", name or ""):
        print("report_to_profile: --name is lower-case letters, digits and dashes", file=sys.stderr)
        return 2
    source = a.source or (f"aghulas/weishaupt-ebus#{a.issue}" if a.issue is not None else "a report sent directly")
    if not re.fullmatch(r"[A-Za-z0-9/#._ -]{1,80}", source):
        print("report_to_profile: --source is a short reference", file=sys.stderr)
        return 2
    dropped = Dropped()
    try:
        doc = load_report(a.report)
        validate(doc)
        report = read_report(doc, dropped)
        if report["date"] is None:
            if not a.date or not DATE.fullmatch(a.date):
                raise Refused("the report has no date: give --date")
            report["date"] = a.date
        supplement = load_supplement(a.supplement)
        if a.assume == "scan-cycle" and supplement is None:
            supplement = {"reason": ASSUMED_SCAN_CYCLE, "runs": [""],
                          "traffic": [{"reason": "assumed (--assume scan-cycle): not in the report",
                                       "scan_cycle": "00", "every": 600, "first": 8}]}
        fixtures_path = os.path.join(a.out, "evidence", "fixtures.toml")
        paths = {"profile": os.path.join(a.out, "bench", "profiles", name + ".toml"),
                 "record": os.path.join(a.out, "evidence", name + ".md")}
        for p in paths.values():
            if os.path.exists(p):
                raise Refused(f"{os.path.relpath(p, a.out)} exists: remove it or choose another --name")
        import busim
        with tempfile.TemporaryDirectory() as tmp:
            tree = release_tree(a.release, tmp)
            msgs = busim.lot_messages(tree)
            profile, record, fixtures_text, notes, review = build(
                report, tree, msgs, name, source, supplement, a.link_evidence, fixtures_path)
    except Refused as e:
        print(f"report_to_profile: cannot make a profile: {e}", file=sys.stderr)
        for line in dropped.lines():
            print(f"  dropped: {line}", file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(paths["profile"]), exist_ok=True)
    with open(paths["profile"], "w", encoding="utf-8") as f:
        f.write(profile)
    with open(paths["record"], "w", encoding="utf-8") as f:
        f.write(record)
    if fixtures_text:
        with open(fixtures_path, "a", encoding="utf-8") as f:
            f.write(fixtures_text)
    print(f"wrote {os.path.relpath(paths['profile'], a.out)}, {os.path.relpath(paths['record'], a.out)}"
          + (", readings appended to evidence/fixtures.toml" if fixtures_text else ", no new reading"))
    for line in dropped.lines():
        print(f"  dropped: {line}")
    for line in notes:
        print(f"  note: {line}")
    for line in review:
        print(f"  review: {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
