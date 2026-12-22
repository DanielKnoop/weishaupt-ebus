#!/usr/bin/env python3
"""Checks the metadata sidecar of the configuration fork against the compiled CSV, and builds
the metadata file of a release from both.

  scripts/metadata.py check <sidecar.toml> <english csv tree>
  scripts/metadata.py build <sidecar.toml> <english csv tree> <out.json>
                            --version V --commit C [--loaded N] [--lang fr=<csv tree>]...
  scripts/metadata.py summary <sidecar.toml> <english csv tree>

<english csv tree> is the folder a compile without translations wrote (out/csv/@ebusd/ebus-typespec
after scripts/check.sh). The messages are those of the lot files, as scripts/i18n-keys.py finds
them: ZZ.w.<circuit>.csv and, in broadcast.csv, the messages of LOT_BROADCAST.

The sidecar (metadata/weishaupt.toml on the branch on top of the stack) holds only what the CSV
does not say: devices, menus, short labels, labels of the value-list entries, kind, polling
class, write conditions, evidence. An entry names a message of one or more circuits, or a
pattern with the number of messages it must match in each circuit. The format is described in
docs/companion-contract.md.
The fixtures file of a release is made by scripts/fixtures.py, which uses read_tree and resolve.

check fails (exit 1) when
  - a message of the lot files has no entry, or more than one;
  - an entry names a message that does not exist, or a pattern does not match its count;
  - a message with several fields has a field without metadata, or metadata for a field it
    does not have;
  - a written message has no write conditions, or write conditions sit on a message that is
    not written, or its evidence does not name it;
  - an entry has no evidence record, or names a record that is not under evidence/;
  - a label lacks one of the languages, a menu or a device is unknown, the menus are not a tree;
  - an entry of a value list of the lot files has no label in every language, or a label
    names an entry no value list has, or a weekday is labelled in [values] as well as [days]
    (an entry named by a number needs none: the number is its label, with a decimal comma
    outside English);
  - the sidecar repeats a range the CSV already has;
  - a read line takes another range than its write line, except by an `off` (3.9.0: the decoded
    value that means off, read but not written) at one end of the read range;
  - absent (one value, from 0.5.12) or absent_below (a threshold, from 3.0.2) is not a number,
    sits on an entry of a message of several fields, or absent_below sits on a field with a
    value list or with a lower bound of the CSV at or above it;
  - a field's renamed_from (a template on the key of a field set, groups as \\1) does not give
    a field name, or gives one the message still has;
  - a message's renamed_from ("{circuit}" for the circuit of each match) names a message
    that still exists;
  - shared_with names a message that does not exist, or one of the same device, or sits on a
    message with write conditions (a write line of the CSV may stay: the consumer writes the
    message named);
  - a message read at an address that a bench profile's [[shared_store]] says answers its
    register from the store of another address has no shared_with naming the message read
    there from the same register (BENCH_PROFILES, default bench/profiles/ of the workbench);
  - the status says accepted without the day of the acceptance;
  - `languages` (the languages every label has, from 3.0.1; en and fr when absent) does not
    start with en and fr, or a further language has no entry in [status.languages], or that
    table names a language the labels do not have;
  - a vendor code ([[vendor_code]]) names a scheme, circuit, message or field that does not
    exist, has no source or no evidence record, is not spelled as its scheme prints it (the
    scheme's pattern, no space), or its evidence record does not name the message, the field
    and the code; a message carries codes on the message and on a field, or a code on the
    field of a message of one field; a code sits on a message listed as open
    ([[vendor_open]], the circuit pairs among them), or a message is listed open twice;
  - a code list ([vendor_code_lists], from 1.6.0) names an unknown scheme, lacks a label,
    source, status or evidence record, has an entry whose key is not the number of its codes
    or whose codes are not spelled as the scheme prints them, or its record does not name the
    list and each code; a use ([[vendor_code_list_use]]) names a message or field that does
    not exist, a field with a value list of the CSV, an unknown list, two lists that share a
    number, or a record that does not name the message, the field and the list;
  - a curve formula ([curve_formulas], from 3.0.1) lacks a label in every language, its
    expression, a coefficient (c0 below and from slope 10, a, b, c), a range (established and
    chart, each a slope and an x pair in ascending order), its list of what is not established,
    a status (with the day when accepted) or an evidence record that names it; a curve
    ([curves.<circuit>]) names an unknown circuit or formula, lacks one of its inputs slope,
    outside, room and computed, has a key that is not an input, or an input that is not a
    published message of one field;
  - an entry carries status "hypothesis" and names no open record of
    hypotheses/test-channel.toml, or the message is written, passive, or a register the vendor
    tool reads only after a write, or (stable channel: DEFS_CHANNEL unset or stable) a line of
    its message lacks the ebusd level NOT_YET_CONFIRMED; a line carries NOT_YET_CONFIRMED and
    its message is no hypothesis, or a level other than install, NOT_YET_CONFIRMED and service,
    or install on a read or passive line, or on the write line of a setting whose risk class is
    not regulation (scripts/hypotheses.py, docs/test-channel.md). Only a hypothesis entry may have
    no evidence;
  - the level service sits on a message whose entry has no `alternate`, or an entry with
    `alternate` is not read only, is a hypothesis, lacks the level on a line, or names a twin that
    is no established public read of the same circuit with evidence, or a field the twin does not
    have (docs/test-channel.md, "Alternate paths"). The build publishes such messages under the
    top-level key `alternates`, never under `messages`.

The polling class of a message is the one a record establishes (`poll` on its entry); failing
that, the default the owner decided for its kind (`[poll_default]`); failing that, none.

EVIDENCE_DIR  folder of the evidence records (default: evidence/ of the workbench)
"""
import csv
import functools
import glob
import hashlib
import json
import os
import re
import sys
import tomllib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hypotheses as hy  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOT = os.environ.get("LOT_DIR", "wolf")
LOT_BROADCAST = set(os.environ.get("LOT_BROADCAST", "KaStatus Datetime").split())
# The fork's own files outside the lot folder (a device that scans as another manufacturer, the
# WRSol under tem/), as stems relative to the tree, as OWN_FILES of scripts/check.sh: their
# messages count as the lot's. OWN_FILES= for none.
OWN = os.environ.get("OWN_FILES", "tem/15..wrsol.* tem/fc..wrsol.*").split()
EVIDENCE = os.environ.get("EVIDENCE_DIR", os.path.join(ROOT, "evidence"))
# Bench profiles (docs/bench.md): their [[shared_store]] tables say which registers a device
# answers from the store of another; the metadata must mark those messages shared_with.
PROFILES = os.environ.get("BENCH_PROFILES", os.path.join(ROOT, "bench", "profiles"))
MARKER = "[WCRC] "
SCHEMA = 1
# Languages of every label: the sidecar's `languages` (from 3.0.1), en and fr when it has none.
# Set by load() and resolve(); build fails when the trees it is given are not these languages.
DEFAULT_LANGS = ("en", "fr")
LANGS = DEFAULT_LANGS
KINDS = ("live", "state", "counter", "diagnostic", "setting", "program_slot")
POLLS = ("cyclic", "on_demand")  # "passive" is derived from the message type
RISKS = ("comfort", "regulation")  # "structural" settings are never writable
PROOFS = ("captured", "change-observed", "family")
# Kinds a write may sit on: settings, and the slots of weekly programs (from 0.5.6).
WRITABLE_KINDS = ("setting", "program_slot")
# Range of a write the definitions cannot carry (a fractional bound on an integer register).
WRITE_RANGE = ("min", "max", "step")
STATUS = ("proposed", "accepted")
# Vendor codes: why a message a manual menu covers has no code yet. circuit-pair: two numbers,
# one per heating circuit; display: a candidate number whose fit only the display can settle;
# mismatch: the number the manual gives that place means another setting; manual: not read yet.
VENDOR_OPEN = ("circuit-pair", "display", "mismatch", "manual")
VENDOR_CODE_KEYS = {"circuits", "message", "field", "code", "scheme", "source", "evidence"}
# Code lists (from 1.6.0): the fault codes a field carries, numbered in a vendor scheme.
CODE_LIST_KEYS = {"scheme", "label", "source", "evidence", "status", "entries"}
CODE_LIST_USE_KEYS = {"circuits", "messages", "field", "lists", "evidence"}
# Curves (from 3.0.1): how a controller computes a flow setpoint from its heating-curve settings.
CURVE_FORMULA_KEYS = {"label", "expression", "c0", "a", "b", "c", "established", "chart", "not_established",
                      "evidence", "status", "date"}
CURVE_INPUTS_REQUIRED = ("slope", "outside", "room", "computed")
CURVE_INPUTS_OPTIONAL = ("room_normal", "room_setback", "room_frost", "flow_min", "flow_max", "changeover", "boost")
RANGE_RE = re.compile(r"^(-?[\d.]+)-(-?[\d.]+)(?::([\d.]+))?$")


def num(s):
    f = float(s)
    return int(f) if f == int(f) else f


def is_carrier(m):
    """A composite-read carrier: a message at least one of whose fields fills another message
    (attribute `fills`). Carriers are not published values, so they are kept out of the metadata
    and the companion contract."""
    return any("fills" in f for f in m["fields"])


def strip_condition(kind):
    """The type of a CSV row without its conditions (`[id_15_mf=80]u` -> `u`)."""
    return re.sub(r"^(\[[^\]]*\])+", "", kind)


def own_files(tree):
    """The compiled OWN files of the tree, sorted, each a per-address file ZZ.<ID>.<circuit>...csv."""
    return sorted({f for stem in OWN for f in glob.glob(os.path.join(tree, stem + ".csv"))})


def subset_files(msgs):
    """The second files of a circuit that hold part of its messages: file -> circuit, address,
    the names it holds and those it writes. A second file is any file of the circuit but the one
    of its first message: one that repeats messages of the first (`also`, as the WRSol's at
    `fc`), or one with messages of its own (as the remote control WCM-FB's files beside 35.w.fs1
    and 75.w.fs2 were until 4.0.0, which hold its hypotheses by a hardware condition). A second file with every message
    of its circuit is not listed, nor a file that is no device file of the circuit (`broadcast`,
    where a message of `ka` is defined). A top-level key, so that a consumer of `devices` before
    it reads the file unchanged."""
    of, primary, files = {}, {}, {}

    def add(file, circuit, address, name, ids):
        parts = file.rsplit("/", 1)[-1].split(".")
        if len(parts) < 3 or parts[2] != circuit:  # not a device file of the circuit (broadcast)
            return
        f = files.setdefault(file, {"circuit": circuit, "address": address, "holds": set(), "writes": set()})
        f["holds"].add(name)
        if "w" in ids:
            f["writes"].add(name)
    for m in msgs.values():
        c = m["circuit"]
        of.setdefault(c, set()).add(m["name"])
        primary.setdefault(c, m["file"])
        if m["file"] != primary[c]:
            add(m["file"], c, m["address"], m["name"], m["ids"])
        for x in m.get("also", []):
            add(x["file"], c, x["address"], m["name"], x["ids"])
    return {file: {"circuit": f["circuit"], "address": f["address"], "holds": sorted(f["holds"]),
                   "writes": sorted(f["writes"])}
            for file, f in sorted(files.items()) if not of[f["circuit"]] <= f["holds"]}


def read_tree(tree):
    """Messages of the lot files: {key: message}, key = <circuit>/<name>, in file order.
    The read and the write line of a setting are one message."""
    # A file keyed by software or hardware (ZZ.w.<circuit>.HWxxxx) after the file of its circuit
    # without a key (ZZ.w.<circuit>), which then gives the message its address, file and IDs.
    files = sorted(glob.glob(os.path.join(tree, LOT, "??.w.*.csv")),
                   key=lambda f: (os.path.basename(f).split(".")[:3], os.path.basename(f).count("."), f))
    if not files:
        sys.exit(f"no {LOT}/??.w.*.csv under {tree}")
    files += own_files(tree)
    bc = os.path.join(tree, LOT, "broadcast.csv")
    if os.path.exists(bc):
        files.append(bc)
    out, lines, problems = {}, 0, []
    # A circuit's address, for a row of the broadcast file that names a circuit of a lot file
    # (ka/Status, from 3.2.0).
    addr_of = {os.path.basename(f).split(".")[2]: os.path.basename(f)[:2] for f in files
               if os.path.basename(f) != "broadcast.csv"}
    for path in files:
        base = os.path.basename(path)
        if base == "broadcast.csv":
            circuit, address = "broadcast", "fe"
        else:
            # ebusd takes the circuit as the component after the scan identifier and ignores any
            # further suffix, so ZZ.w.<circuit>.ext.csv (extension-only carriers) is circuit
            # <circuit>, the same as ZZ.w.<circuit>.csv.
            parts = base[:-4].split(".")
            address, circuit = parts[0], parts[2]
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.reader(f))
        # Field layout is read from the header so that the optional message-level `crc` column
        # (emitted for every message with a computed checksum) and the optional per-field `fills`
        # column (carriers only) are handled: the first field is the `*name` column, and one field
        # group spans from there to the end of the header; its column names give the offsets.
        header = rows[0] if rows else []
        fstart = next((i for i, h in enumerate(header) if h.startswith("*")), 9)
        o_crc = header.index("crc") if "crc" in header and header.index("crc") < fstart else None
        group = header[fstart:] or ["*name", "part", "type", "divisor/values", "range", "unit", "comment"]
        stride = len(group)

        def _off(name, default, group=group):
            return group.index(name) if name in group else default
        o_type = _off("type", 2)
        o_div = _off("divisor/values", 3)
        o_rng = _off("range", 4)
        o_unit = _off("unit", 5)
        o_cmt = _off("comment", stride - 1)
        o_fills = group.index("fills") if "fills" in group else None
        for row in rows[1:]:
            if not row or row[0].startswith(("*", "#")) or len(row) < 9:
                continue
            row = [strip_condition(row[0])] + row[1:]
            circuit_here, address_here = circuit, address
            if base == "broadcast.csv" and row[1].lower() in addr_of:
                circuit_here, address_here = row[1].lower(), addr_of[row[1].lower()]
            elif base == "broadcast.csv" and row[3] not in LOT_BROADCAST:
                continue
            lines += 1
            comment = row[4].strip()
            wcrc = comment.startswith(MARKER)
            if wcrc:
                comment = comment[len(MARKER):]
            has_crc = o_crc is not None and len(row) > o_crc and bool(row[o_crc].strip())
            fields = []
            for i in range(fstart, len(row), stride):
                c = (row[i:i + stride] + [""] * stride)[:stride]
                if not c[0] and not c[o_type]:
                    continue
                fld = {"name": c[0], "type": c[o_type]}
                if "=" in c[o_div]:
                    fld["values"] = dict(p.split("=", 1) for p in c[o_div].split(";"))
                elif c[o_div]:
                    fld["divisor"] = num(c[o_div])
                m = RANGE_RE.match(c[o_rng])
                if m:
                    fld["min"], fld["max"] = num(m.group(1)), num(m.group(2))
                    if m.group(3):
                        fld["step"] = num(m.group(3))
                elif c[o_rng]:
                    problems.append(f"{base}: {row[3]}.{c[0]}: range '{c[o_rng]}' not understood")
                if c[o_unit]:
                    fld["unit"] = c[o_unit]
                if o_fills is not None and c[o_fills]:
                    fld["fills"] = c[o_fills]
                fld["comment"] = c[o_cmt].strip()
                fields.append(fld)
            key = f"{circuit_here}/{row[3]}"
            kind = row[0][0]
            # A circuit in two files at two addresses (the WRSol's wrsol: tem/15..wrsol.SW2522 and,
            # from 3.7.0, tem/fc..wrsol.SW2422; a scan loads one): the message keeps the first
            # file's address, file and IDs, the other file is listed in `also`, and its line must
            # define the same message but for the request ID.
            if key in out and out[key]["file"] != base[:-4]:
                first = out[key]
                alt = next((a for a in first.setdefault("also", []) if a["file"] == base[:-4]), None)
                if alt is None:
                    alt = {"address": address_here, "file": base[:-4], "ids": {},
                           "zz": (row[6] or address).lower()}
                    first["also"].append(alt)
                alt["ids"][kind] = row[7] + row[8]
                def same(fs):
                    return [(f["name"], f["type"], f.get("divisor"), f.get("values"), f.get("unit"),
                             f["comment"]) for f in fs]
                if same(fields) != same(first["fields"]) or comment != first["comment"]:
                    problems.append(f"{key}: {base} defines it otherwise than {first['file']}.csv")
                if kind not in first["ids"]:
                    problems.append(f"{key}: {base} has a {kind} line that {first['file']}.csv has not")
                continue
            msg = out.setdefault(key, {
                "circuit": circuit_here, "address": address_here, "file": base[:-4], "name": row[3],
                "comment": comment, "fields": fields, "read": False, "write": False,
                "passive": False, "wcrc": False, "ids": {},
                "qq": row[5].lower(), "zz": (row[6] or address).lower(),
            })
            msg["ids"][kind] = row[7] + row[8]
            # the ebusd user level of the line (install on an installer setting's write line,
            # NOT_YET_CONFIRMED on every line of a hypothesis); empty: every client
            msg.setdefault("levels", {})[kind] = row[2].strip()
            msg.setdefault("ranges", {})[kind] = [(f.get("min"), f.get("max"), f.get("step")) for f in fields]
            shape = [(f["name"], f["type"]) for f in fields]
            if shape != [(f["name"], f["type"]) for f in msg["fields"]]:
                problems.append(f"{key}: read and write lines have different fields")
            if kind == "w":
                msg["write"] = True
            elif kind == "u":
                msg["passive"] = True
            else:
                msg["read"] = True
            msg["wcrc"] = msg["wcrc"] or wcrc or (kind == "w" and has_crc)
    # A read line may take a wider range than the write line (from 3.9.0: the frost limit's
    # "off", +1.0, read but not written). The field carries the range of the write line, what can
    # be set; the read line's range is kept in read_ranges for the check of `off`.
    for msg in out.values():
        ranges = msg.pop("ranges", {})
        if "r" in ranges and "w" in ranges and ranges["r"] != ranges["w"]:
            msg["read_ranges"] = ranges["r"]
            for fld, (lo, hi, st) in zip(msg["fields"], ranges["w"], strict=False):
                for k, v in (("min", lo), ("max", hi), ("step", st)):
                    if v is None:
                        fld.pop(k, None)
                    else:
                        fld[k] = v
    return out, lines, problems


def label_langs(side):
    """The languages of every label of the sidecar, made the module's LANGS. A list that is not
    two-letter codes starting with en and fr is left for resolve() to report; LANGS is then the
    default, so that the rest of the check still runs."""
    global LANGS
    langs = side.get("languages", list(DEFAULT_LANGS))
    ok = (isinstance(langs, list) and langs[:2] == list(DEFAULT_LANGS) and len(set(langs)) == len(langs)
          and all(isinstance(x, str) and re.fullmatch(r"[a-z]{2}", x) for x in langs))
    LANGS = tuple(langs) if ok else DEFAULT_LANGS
    return ok


def _langs_of(side=None, langs=None):
    """Resolve the active language tuple without relying on module globals when side is given."""
    if langs is not None:
        return tuple(langs)
    if side is not None:
        raw = side.get("languages", list(DEFAULT_LANGS))
        if (isinstance(raw, list) and raw[:2] == list(DEFAULT_LANGS) and len(set(raw)) == len(raw)
                and all(isinstance(x, str) and re.fullmatch(r"[a-z]{2}", x) for x in raw)):
            return tuple(raw)
        return DEFAULT_LANGS
    return LANGS


def load(path):
    """The sidecar; a field set that has `include` takes the keys of the set it names."""
    with open(path, "rb") as f:
        side = tomllib.load(f)
    label_langs(side)
    sets = side.get("fields", {})
    for name, table in sets.items():
        inc = table.pop("include", None)
        if inc is not None:
            if inc not in sets or "include" in sets[inc]:
                sys.exit(f"fields.{name}: include names '{inc}', which is not a plain field set")
            for k, v in sets[inc].items():
                table.setdefault(k, v)
    return side


def has_langs(label, langs=None):
    active = _langs_of(langs=langs)
    return isinstance(label, dict) and all(isinstance(label.get(x), str) and label[x].strip() for x in active)


def fmt(label, groups, days, langs=None):
    """A label with the groups of the pattern put in; a day token becomes the day name."""
    active = _langs_of(langs=langs)
    out = {}
    for lang in active:
        g = dict(groups)
        if "day" in g:
            g["day"] = days[g["day"]][lang]
        try:
            out[lang] = label[lang].format(**g)
        except (KeyError, IndexError) as e:
            raise ValueError(f"label '{label[lang]}' uses {e}, which the pattern does not give") from e
    return out


NUMBER_NAME = re.compile(r"-?[0-9]+(\.[0-9]+)?")


def value_labels(side, msgs):
    """Labels of the value-list entries, by ebusd name: ({name: {lang: label}}, provisional
    names, problems). The weekdays come from [days], the same source as the labels of the
    program slots, with a capital; every other entry from [values]."""
    bad, labels, provisional = [], {}, []
    for d in side.get("days", {}).values():
        if has_langs(d):
            labels[d["en"]] = {lang: d[lang][:1].upper() + d[lang][1:] for lang in LANGS}
    from_days = set(labels)
    for name, v in side.get("values", {}).items():
        if not has_langs(v):
            bad.append(f"values.{name}: needs {' and '.join(LANGS)}"); continue
        extra = set(v) - set(LANGS) - {"provisional"}
        if extra or not isinstance(v.get("provisional", False), bool):
            bad.append(f"values.{name}: only {', '.join(LANGS)} and provisional = true")
        if name in from_days:
            bad.append(f"values.{name}: a weekday, its label comes from [days]"); continue
        labels[name] = {lang: v[lang] for lang in LANGS}
        if v.get("provisional"):
            provisional.append(name)
    used = {}
    for key, m in msgs.items():
        for f in m["fields"]:
            for name in f.get("values", {}).values():
                used.setdefault(name, f"{key}.{f['name']}")
    for name, where in used.items():
        if name not in labels and NUMBER_NAME.fullmatch(name):
            # a value list that names each raw value by its number (ga12 _ratingPercent, a scale with no integer
            # divisor): the number is its own label, with the decimal comma of French, German and Dutch
            labels[name] = {lang: name if lang == "en" else name.replace(".", ",") for lang in LANGS}
        elif name not in labels:
            bad.append(f"value-list entry {name} ({where}): no label in [values]")
    for name in side.get("values", {}):
        if name not in used:
            bad.append(f"values.{name}: no value list of the lot files has this entry")
    return labels, sorted(provisional), bad


def group_values(groups, days):
    out = {}
    for k, v in groups.items():
        if k == "day":
            out[k] = list(days).index(v) + 1
        else:
            out[k] = int(v) if v.isdigit() else v
    return out


def vendor_codes(side, msgs):
    """The vendor codes of the sidecar ([vendor_schemes], [[vendor_code]], [[vendor_open]]).
    Returns ({key: [code]}, {key: {field: [code]}}, open keys, {key: [records]}, problems); a
    code is {code, scheme, source}. A code is the number a vendor document prints for a value,
    meaningful only with its scheme (the document's numbering): the same number names other
    settings on other devices. One code may sit on several messages."""
    bad = []
    schemes = side.get("vendor_schemes", {})
    patterns = {}
    for sid, s in schemes.items():
        where = f"vendor_schemes.{sid}"
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", sid):
            bad.append(f"{where}: an id of lower-case letters, digits and hyphens")
        if not has_langs(s.get("label")):
            bad.append(f"{where}: label needs {' and '.join(LANGS)}")
        if not isinstance(s.get("document"), str) or not s["document"].strip():
            bad.append(f"{where}: document, the number of the vendor document of the numbering")
        extra = set(s) - {"label", "document", "pattern"}
        if extra:
            bad.append(f"{where}: unknown keys {', '.join(sorted(extra))}")
        try:
            patterns[sid] = re.compile(s.get("pattern", ""))
            if not s.get("pattern"):
                bad.append(f"{where}: pattern, how the document prints a code (a regular expression)")
        except re.error as err:
            bad.append(f"{where}: pattern is not a regular expression ({err})")
    on_msg, on_field, records, texts = {}, {}, {}, {}
    seen = set()
    for n, v in enumerate(side.get("vendor_code", []), 1):
        where = f"vendor_code {n} ({v.get('message')} {v.get('code')})"
        extra = set(v) - VENDOR_CODE_KEYS
        if extra:
            bad.append(f"{where}: unknown keys {', '.join(sorted(extra))}")
        code, sid, rec = v.get("code"), v.get("scheme"), v.get("evidence")
        if not isinstance(code, str) or not code:
            bad.append(f"{where}: code, a string"); continue
        if sid not in schemes:
            bad.append(f"{where}: scheme '{sid}' is not in [vendor_schemes]"); continue
        if sid in patterns and (re.search(r"\s", code) or not patterns[sid].fullmatch(code)):
            bad.append(f"{where}: code '{code}' is not spelled as scheme {sid} prints it "
                       f"({schemes[sid].get('pattern')}, no space)")
        if not isinstance(v.get("source"), str) or not v["source"].strip():
            bad.append(f"{where}: no source (document and page, or record and form row)"); continue
        if not isinstance(rec, str) or not rec:
            bad.append(f"{where}: no evidence record"); continue
        if record_text(rec, texts) is None:
            bad.append(f"{where}: evidence record '{rec}' is not under {os.path.relpath(EVIDENCE, ROOT)}/"); continue
        if not v.get("circuits") or not isinstance(v.get("message"), str):
            bad.append(f"{where}: needs circuits and message"); continue
        fld = v.get("field")
        names = [v["message"], code] + ([fld] if fld else [])
        missing = [x for x in names if not re.search(rf"(?<![\w-]){re.escape(x)}(?![\w-])", texts[rec])]
        if missing:
            bad.append(f"{where}: evidence record '{rec}' does not name {', '.join(missing)}")
        for c in v["circuits"]:
            key = f"{c}/{v['message']}"
            if key not in msgs:
                bad.append(f"{where}: no message {v['message']} in circuit {c}"); continue
            real = [f["name"] for f in msgs[key]["fields"] if not f["type"].startswith("IGN")]
            if fld is not None:
                if fld not in real:
                    bad.append(f"{where}: {key} has no field '{fld}'"); continue
                if len(real) == 1:
                    bad.append(f"{where}: {key} has one field, the code goes on the message"); continue
            if (key, fld, sid, code) in seen:
                bad.append(f"{where}: {key} {fld or ''} already has {sid} {code}"); continue
            seen.add((key, fld, sid, code))
            o = {"code": code, "scheme": sid, "source": v["source"]}
            if fld is None:
                on_msg.setdefault(key, []).append(o)
            else:
                on_field.setdefault(key, {}).setdefault(fld, []).append(o)
            if rec not in records.setdefault(key, []):
                records[key].append(rec)
    for key in sorted(set(on_msg) & set(on_field)):
        bad.append(f"{key}: vendor codes on the message and on fields; one level only")
    opened = []
    for n, v in enumerate(side.get("vendor_open", []), 1):
        where = f"vendor_open {n}"
        if v.get("reason") not in VENDOR_OPEN:
            bad.append(f"{where}: reason must be one of {', '.join(VENDOR_OPEN)}")
        if set(v) - {"circuits", "messages", "reason", "note"}:
            bad.append(f"{where}: unknown keys {', '.join(sorted(set(v) - {'circuits', 'messages', 'reason', 'note'}))}")
        for c in v.get("circuits", []):
            for name in v.get("messages", []):
                key = f"{c}/{name}"
                if key not in msgs:
                    bad.append(f"{where}: no message {name} in circuit {c}")
                elif key in opened:
                    bad.append(f"{where}: {key} is listed open twice")
                elif key in on_msg or key in on_field:
                    bad.append(f"{where}: {key} is open ({v.get('reason')}) but has a vendor code")
                else:
                    opened.append(key)
    if (side.get("vendor_code") or side.get("vendor_open")) and not schemes:
        bad.append("vendor codes without [vendor_schemes]")
    order = list(msgs)
    opened.sort(key=order.index)
    return on_msg, on_field, opened, records, bad


def record_text(rec, texts):
    """Text of an evidence record (cached in texts), or None when it is not under EVIDENCE."""
    if rec not in texts:
        p = os.path.join(EVIDENCE, rec + ".md")
        texts[rec] = None
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                texts[rec] = f.read()
    return texts[rec]


def names_all(text, names):
    """The names a record does not contain as whole words."""
    return [x for x in names if not re.search(rf"(?<![\w-]){re.escape(x)}(?![\w-])", text)]


def code_lists(side, msgs):
    """The code lists of the sidecar ([vendor_code_lists], [[vendor_code_list_use]]).
    Returns ({id: published list}, {key: {field: [ids]}}, {key: [records]}, problems).
    A code list maps the raw value of a field to the codes a vendor document prints for it
    (11 -> F11, 15 -> W15 and F15) and a label; a field that carries a fault number points at
    the lists its values are read in. Lists used on one field share no number."""
    bad, texts = [], {}
    schemes = side.get("vendor_schemes", {})
    lists, published = side.get("vendor_code_lists", {}), {}
    for lid, cl in lists.items():
        where = f"vendor_code_lists.{lid}"
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", lid):
            bad.append(f"{where}: an id of lower-case letters, digits and hyphens")
        extra = set(cl) - CODE_LIST_KEYS
        if extra:
            bad.append(f"{where}: unknown keys {', '.join(sorted(extra))}")
        sid = cl.get("scheme")
        if sid not in schemes:
            bad.append(f"{where}: scheme '{sid}' is not in [vendor_schemes]"); continue
        try:
            pat = re.compile(schemes[sid].get("pattern", ""))
        except re.error:
            continue  # reported by vendor_codes
        if not has_langs(cl.get("label")):
            bad.append(f"{where}: label needs {' and '.join(LANGS)}")
        if not isinstance(cl.get("source"), str) or not cl["source"].strip():
            bad.append(f"{where}: no source (document and pages)")
        if cl.get("status") not in STATUS:
            bad.append(f"{where}: status must be one of {', '.join(STATUS)}")
        rec = cl.get("evidence")
        text = record_text(rec, texts) if isinstance(rec, str) and rec else None
        if text is None:
            bad.append(f"{where}: evidence record '{rec}' is not under {os.path.relpath(EVIDENCE, ROOT)}/")
        entries = cl.get("entries") or {}
        if not entries:
            bad.append(f"{where}: no entries")
        out, every = {}, []
        for raw in sorted(entries, key=lambda k: int(k) if str(k).isdigit() else -1):
            e = entries[raw]
            ew = f"{where}.entries.{raw}"
            if not re.fullmatch(r"0|[1-9][0-9]*", str(raw)):
                bad.append(f"{ew}: the key is the raw value, a decimal number"); continue
            if set(e) - {"codes", "label"}:
                bad.append(f"{ew}: unknown keys {', '.join(sorted(set(e) - {'codes', 'label'}))}")
            codes = e.get("codes")
            if not isinstance(codes, list) or not codes or len(set(codes)) != len(codes):
                bad.append(f"{ew}: codes, a list of distinct strings"); continue
            for c in codes:
                if not isinstance(c, str) or re.search(r"\s", c) or not pat.fullmatch(c):
                    bad.append(f"{ew}: code '{c}' is not spelled as scheme {sid} prints it "
                               f"({schemes[sid].get('pattern')}, no space)")
                elif int(re.sub(r"\D", "", c)) != int(raw):
                    bad.append(f"{ew}: code '{c}' does not carry the number {raw}")
            if not has_langs(e.get("label")):
                bad.append(f"{ew}: label needs {' and '.join(LANGS)}")
            every += codes
            out[str(raw)] = {"codes": codes, "label": e.get("label")}
        if text is not None:
            missing = names_all(text, [lid] + every)
            if missing:
                bad.append(f"{where}: evidence record '{rec}' does not name {', '.join(missing)}")
        published[lid] = {"scheme": sid, "label": cl.get("label"), "source": cl.get("source"),
                          "status": cl.get("status"), "entries": out}
    on_field, records = {}, {}
    for n, u in enumerate(side.get("vendor_code_list_use", []), 1):
        where = f"vendor_code_list_use {n} ({u.get('field')})"
        extra = set(u) - CODE_LIST_USE_KEYS
        if extra:
            bad.append(f"{where}: unknown keys {', '.join(sorted(extra))}")
        ids = u.get("lists") or []
        unknown = [x for x in ids if x not in lists]
        if not ids or unknown:
            bad.append(f"{where}: lists, ids of [vendor_code_lists] ({', '.join(unknown) or 'none given'})"); continue
        seen_raw = {}
        for lid in ids:
            for raw in (lists[lid].get("entries") or {}):
                if str(raw) in seen_raw:
                    bad.append(f"{where}: {lid} and {seen_raw[str(raw)]} both have {raw}")
                seen_raw[str(raw)] = lid
        rec, fld = u.get("evidence"), u.get("field")
        text = record_text(rec, texts) if isinstance(rec, str) and rec else None
        if text is None:
            bad.append(f"{where}: evidence record '{rec}' is not under {os.path.relpath(EVIDENCE, ROOT)}/"); continue
        if not u.get("circuits") or not u.get("messages") or not isinstance(fld, str):
            bad.append(f"{where}: needs circuits, messages and field"); continue
        missing = names_all(text, list(u["messages"]) + [fld] + ids)
        if missing:
            bad.append(f"{where}: evidence record '{rec}' does not name {', '.join(missing)}")
        for c in u["circuits"]:
            for name in u["messages"]:
                key = f"{c}/{name}"
                if key not in msgs:
                    bad.append(f"{where}: no message {name} in circuit {c}"); continue
                f = next((f for f in msgs[key]["fields"] if f["name"] == fld and not f["type"].startswith("IGN")), None)
                if f is None:
                    bad.append(f"{where}: {key} has no field '{fld}'"); continue
                if "values" in f:
                    bad.append(f"{where}: {key} {fld} has a value list in the CSV"); continue
                if fld in on_field.get(key, {}):
                    bad.append(f"{where}: {key} {fld} already has code lists"); continue
                on_field.setdefault(key, {})[fld] = list(ids)
                if rec not in records.setdefault(key, []):
                    records[key].append(rec)
    if lists and not schemes:
        bad.append("code lists without [vendor_schemes]")
    return published, on_field, records, bad


def is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def curves(side, msgs):
    """Curve formulas and the curve of each circuit (from 3.0.1).
    Returns ({formula id: published formula}, {circuit: published curve}, problems)."""
    bad, texts, formulas, out = [], {}, {}, {}
    def pair(v):
        return isinstance(v, list) and len(v) == 2 and all(is_number(x) for x in v) and v[0] < v[1]
    for fid, f in side.get("curve_formulas", {}).items():
        where = f"curve_formulas.{fid}"
        if not re.fullmatch(r"[a-z][a-z0-9_]*", fid):
            bad.append(f"{where}: the id is lower case letters, digits and _"); continue
        if set(f) - CURVE_FORMULA_KEYS:
            bad.append(f"{where}: unknown keys {', '.join(sorted(set(f) - CURVE_FORMULA_KEYS))}")
        if not has_langs(f.get("label")):
            bad.append(f"{where}: label needs {' and '.join(LANGS)}")
        if not isinstance(f.get("expression"), str) or not f["expression"].strip():
            bad.append(f"{where}: no expression")
        c0 = f.get("c0")
        if not isinstance(c0, dict) or set(c0) != {"below_slope_10", "from_slope_10"} \
                or not all(is_number(v) for v in c0.values()):
            bad.append(f"{where}: c0 = {{ below_slope_10 = <number>, from_slope_10 = <number> }}")
        for k in ("a", "b", "c"):
            if not is_number(f.get(k)):
                bad.append(f"{where}: {k} must be a number")
        for k in ("established", "chart"):
            r = f.get(k)
            extra = {"flow_max"} if k == "chart" else set()
            if not isinstance(r, dict) or not {"slope", "x"} <= set(r) or set(r) - {"slope", "x"} - extra \
                    or not pair(r.get("slope")) or not pair(r.get("x")) \
                    or ("flow_max" in r and not is_number(r["flow_max"])):
                bad.append(f"{where}: {k} = {{ slope = [low, high], x = [low, high]"
                           + (", flow_max = <number>" if extra else "") + " }, low < high")
        ne = f.get("not_established")
        if not isinstance(ne, list) or not ne or len(set(ne)) != len(ne) \
                or not all(isinstance(x, str) and re.fullmatch(r"[a-z][a-z0-9_]*", x) for x in ne):
            bad.append(f"{where}: not_established: a list of distinct ids, at least one")
        if f.get("status") not in STATUS:
            bad.append(f"{where}: status must be one of {', '.join(STATUS)}")
        elif f["status"] == "accepted" and not re.fullmatch(r"\d{4}-\d\d-\d\d", str(f.get("date", ""))):
            bad.append(f"{where}: date: the day of the acceptance, YYYY-MM-DD")
        recs = f.get("evidence")
        if not isinstance(recs, list) or not recs:
            bad.append(f"{where}: no evidence record")
            recs = []
        for rec in recs:
            text = record_text(rec, texts)
            if text is None:
                bad.append(f"{where}: evidence record {rec} is not under evidence/")
            elif fid not in text:
                bad.append(f"{where}: evidence record {rec} does not name {fid}")
        formulas[fid] = {k: f[k] for k in ("label", "expression", "c0", "a", "b", "c", "established", "chart",
                                           "not_established", "evidence", "status", "date") if k in f}
    circuits = {m["circuit"] for m in msgs.values()}
    devices = {c: dev for dev, d in side.get("devices", {}).items() for c in d.get("circuits", [])}
    for circuit, cv in side.get("curves", {}).items():
        where = f"curves.{circuit}"
        if circuit not in circuits or circuit not in devices:
            bad.append(f"{where}: no such circuit"); continue
        if cv.get("formula") not in side.get("curve_formulas", {}):
            bad.append(f"{where}: formula '{cv.get('formula')}' is not in [curve_formulas]")
        unknown = set(cv) - {"formula"} - set(CURVE_INPUTS_REQUIRED) - set(CURVE_INPUTS_OPTIONAL)
        if unknown:
            bad.append(f"{where}: {', '.join(sorted(unknown))} is not an input of a curve")
        for k in CURVE_INPUTS_REQUIRED:
            if k not in cv:
                bad.append(f"{where}: needs the input {k}")
        o = {"device": devices[circuit], "formula": cv.get("formula")}
        for k in CURVE_INPUTS_REQUIRED + CURVE_INPUTS_OPTIONAL:
            if k not in cv:
                continue
            m = msgs.get(cv[k])
            if m is None:
                bad.append(f"{where}: {k} = '{cv[k]}' is not a published message"); continue
            if len([x for x in m["fields"] if not x["type"].startswith("IGN")]) != 1:
                bad.append(f"{where}: {k} = '{cv[k]}' must be a message of one field")
            o[k] = cv[k]
        out[circuit] = o
    return formulas, out, bad


def _check_header(side, target_langs):
    """Validate top-level schema, languages, days, status, and poll_default."""
    bad = []
    if not label_langs(side):
        bad.append("languages: two-letter codes, each once, starting with en and fr")
    for d, label in side.get("days", {}).items():
        if not has_langs(label, target_langs):
            bad.append(f"days.{d}: needs {' and '.join(target_langs)}")
    status = side.get("status", {})
    if side.get("schema") != SCHEMA:
        bad.append(f"schema is {side.get('schema')}, this script knows {SCHEMA}")
    for what in ("menus", "labels", "values"):
        if status.get(what) not in STATUS:
            bad.append(f"status.{what} must be one of {', '.join(STATUS)}")
    if "accepted" in status.values() and not re.fullmatch(r"\d{4}-\d\d-\d\d", str(status.get("date", ""))):
        bad.append("status.date: the day of the acceptance, YYYY-MM-DD")
    # The labels of a language beyond en and fr have a status of their own: the owner of the
    # project, who accepts the others, may not read it.
    by_lang = status.get("languages", {})
    if not isinstance(by_lang, dict):
        bad.append("status.languages: a table, one entry per label language beyond en and fr")
        by_lang = {}
    for lang in target_langs[2:]:
        if lang not in by_lang:
            bad.append(f"status.languages.{lang}: the labels in {lang} need a status of their own")
    for lang, st in by_lang.items():
        where = f"status.languages.{lang}"
        if lang not in target_langs[2:]:
            bad.append(f"{where}: not a label language beyond en and fr ({', '.join(target_langs)})")
            continue
        if not isinstance(st, dict) or set(st) - {"status", "date"} or st.get("status") not in STATUS:
            bad.append(f"{where}: {{ status = {' | '.join(STATUS)} }}, with date when accepted")
            continue
        if st["status"] == "accepted" and not re.fullmatch(r"\d{4}-\d\d-\d\d", str(st.get("date", ""))):
            bad.append(f"{where}.date: the day of the acceptance, YYYY-MM-DD")
    for kind, poll in side.get("poll_default", {}).items():
        if kind not in KINDS or poll not in POLLS:
            bad.append(f"poll_default.{kind}: a kind and one of {', '.join(POLLS)}")
    return bad


def _check_devices_and_menus(side, msgs, target_langs):
    """Validate devices, circuit ownership, and menu trees."""
    bad = []
    devices = side.get("devices", {})
    menus = side.get("menus", {})
    circuits = {m["circuit"] for m in msgs.values()}
    device_of = {}
    for dev, d in devices.items():
        if not has_langs(d.get("label"), target_langs):
            bad.append(f"devices.{dev}: label needs {' and '.join(target_langs)}")
        if d.get("type") not in menus:
            bad.append(f"devices.{dev}: no menus for type '{d.get('type')}'")
        for c in d.get("circuits", []):
            if c in device_of:
                bad.append(f"circuit {c} is in devices {device_of[c]} and {dev}")
            device_of[c] = dev
            if c not in circuits:
                bad.append(f"devices.{dev}: circuit {c} has no lot file")
    for c in sorted(circuits - set(device_of)):
        bad.append(f"circuit {c} belongs to no device")
    for typ, tree in menus.items():
        for mid, m in tree.items():
            if not has_langs(m.get("label"), target_langs):
                bad.append(f"menus.{typ}.{mid}: label needs {' and '.join(target_langs)}")
            if not m.get("source"):
                bad.append(f"menus.{typ}.{mid}: no source (vendor tool tab or manual page)")
            seen, cur = set(), mid
            while cur:
                if cur in seen:
                    bad.append(f"menus.{typ}.{mid}: parents form a loop")
                    break
                seen.add(cur)
                if cur not in tree:
                    bad.append(f"menus.{typ}.{mid}: parent '{cur}' does not exist")
                    break
                cur = tree[cur].get("parent", "")
    return device_of, circuits, bad


def _check_entry_head(e, where, target_langs, fieldsets):
    """Validate entry-level metadata before matching circuits. Returns (proceed, texts, fs, bad)."""
    bad = []
    if ("message" in e) == ("pattern" in e):
        return False, [], None, [f"{where}: needs either message or pattern"]
    if not e.get("circuits"):
        return False, [], None, [f"{where}: no circuits"]
    if e.get("kind") not in KINDS:
        bad.append(f"{where}: kind must be one of {', '.join(KINDS)}")
    if not has_langs(e.get("label"), target_langs):
        return False, [], None, bad + [f"{where}: label needs {' and '.join(target_langs)}"]
    if "poll" in e and e["poll"] not in POLLS:
        bad.append(f"{where}: poll must be one of {', '.join(POLLS)}, or absent")
    ev = e.get("evidence", [])
    if not ev and e.get("status") != "hypothesis":
        bad.append(f"{where}: no evidence record")
    texts = []
    for rec in ev:
        p = os.path.join(EVIDENCE, rec + ".md")
        if not os.path.exists(p):
            bad.append(f"{where}: evidence record '{rec}' is not under {os.path.relpath(EVIDENCE, ROOT)}/")
        else:
            with open(p, encoding="utf-8") as f:
                texts.append(f.read())
    w = e.get("write")
    if w is not None:
        if e.get("kind") not in WRITABLE_KINDS:
            bad.append(f"{where}: written but kind is not one of {', '.join(WRITABLE_KINDS)}")
        if w.get("proof") == "family" and e.get("kind") != "program_slot":
            bad.append(f"{where}: proof family is for program slots only")
        if w.get("proof") == "family" and not w.get("proof_slot"):
            bad.append(f"{where}: proof family without write.proof_slot (the captured slot)")
        if not re.fullmatch(r"[0-9a-f]{2}", str(w.get("source", ""))):
            bad.append(f"{where}: write.source must be a source address, two hex digits")
        if w.get("risk") not in RISKS:
            bad.append(f"{where}: write.risk must be one of {', '.join(RISKS)}")
        if w.get("proof") not in PROOFS:
            bad.append(f"{where}: write.proof must be one of {', '.join(PROOFS)}")
        for k in WRITE_RANGE:
            if k in w and (isinstance(w[k], bool) or not isinstance(w[k], (int, float))):
                bad.append(f"{where}: write.{k} must be a number")
        if ("min" in w) != ("max" in w):
            bad.append(f"{where}: write.min and write.max go together")
        elif "min" in w and not w["min"] < w["max"]:
            bad.append(f"{where}: write.min must be below write.max")
        if any(k in w for k in WRITE_RANGE) and not w.get("range_source"):
            bad.append(f"{where}: write range without write.range_source (record, document and page)")
        for bk in ("below", "above"):
            if bk in w and (not isinstance(w[bk], str) or not w[bk].strip()):
                bad.append(f"{where}: write.{bk} must be a message name on the same circuit")
    if "stored_only" in e:
        if not isinstance(e["stored_only"], bool) or e.get("family") != "program":
            bad.append(f"{where}: stored_only is a boolean for program families only")
    if "part_of" in e and (not isinstance(e["part_of"], str) or not e.get("family")
                           or "pointer" in e or "stored_only" in e or "group_label" in e):
        bad.append(f"{where}: part_of is a message name (template on the groups of the pattern) "
                   "on an entry with a family, without pointer, stored_only or group_label")
    if "pointer" in e:
        p = e["pointer"]
        if (not isinstance(p, dict) or e.get("family") != "fault_history"
                or not isinstance(p.get("message"), str) or not isinstance(p.get("field"), str)
                or isinstance(p.get("base"), bool) or not isinstance(p.get("base"), int)
                or isinstance(p.get("step"), bool) or not isinstance(p.get("step"), int) or p.get("step", 0) <= 0):
            bad.append(f"{where}: pointer must be {{message, field, base, step}} on a fault_history family")
    fs = e.get("fields")
    if fs is not None and fs not in fieldsets:
        bad.append(f"{where}: field set '{fs}' does not exist")
        fs = None
    return True, texts, fs, bad


def _check_entry_message(key, m, n, e, where, c, dev, groups, days, fs, fieldsets, device_of, msgs, texts, rx,
                         target_langs):
    """Resolve and validate a single matched message for an entry. Returns (resolved_record, bad)."""
    bad = []
    try:
        r = {"entry": n, "device": dev, "e": e, "groups": groups,
             "label": fmt(e["label"], groups, days, target_langs)}
        if "group_label" in e:
            r["group_label"] = fmt(e["group_label"], groups, days, target_langs)
        r["group_id"] = e.get("group_id", e.get("family", "")).format(**groups)
        if isinstance(e.get("part_of"), str):
            r["part_of"] = f"{c}/{e['part_of'].format(**groups)}"
    except (ValueError, KeyError) as err:
        return None, [f"{where}: {err}"]

    w = e.get("write")
    ev = e.get("evidence", [])
    # write conditions follow the CSV, both ways
    if m["write"] and w is None and "shared_with" not in e:
        bad.append(f"{key}: written in the lot, no write conditions in the metadata")
    if w is not None and not m["write"]:
        bad.append(f"{key}: write conditions, but the lot does not write it")
    if w is not None and w.get("proof") == "family" and (
            f"{c}/{w.get('proof_slot')}" not in msgs or rx is None or not rx.fullmatch(w.get("proof_slot", ""))):
        bad.append(f"{key}: write.proof_slot must name a slot of the same entry and circuit")
    if w is not None:
        for bk in ("below", "above"):
            if bk in w and (f"{c}/{w[bk]}" not in msgs or w[bk] == m["name"]):
                bad.append(f"{key}: write.{bk} '{w[bk]}' must name another message in circuit {c}")
    if "pointer" in e and isinstance(e["pointer"], dict):
        pm = f"{c}/{e['pointer'].get('message')}"
        pf = e["pointer"].get("field")
        if pm not in msgs or not any(f["name"] == pf for f in msgs[pm]["fields"]):
            bad.append(f"{key}: pointer {pm}.{pf} does not exist in circuit {c}")
    if w is not None and m["write"] and not any(re.search(rf"\b{re.escape(m['name'])}\b", t) for t in texts):
        bad.append(f"{key}: written, but none of its evidence records ({', '.join(ev)}) names it")
    if m["passive"] and "poll" in e:
        bad.append(f"{key}: passive message, poll must be absent")
    if any(k in e for k in ("range", "step")) and any("min" in f for f in m["fields"]):
        bad.append(f"{key}: the CSV already has a range, the metadata must not repeat one")
    if w is not None and any(k in w for k in WRITE_RANGE) and any(
            k in f for f in m["fields"] for k in WRITE_RANGE if k in w):
        bad.append(f"{key}: write range repeats a bound the CSV already has")
    bad += off_fits(key, m, e if fs is None else {})
    real = [f for f in m["fields"] if not f["type"].startswith("IGN")]
    for ak in ("absent", "absent_below", "off"):
        if ak in e and (len(real) != 1 or fs is not None):
            bad.append(f"{key}: {ak} on the entry needs a message of one field; put it on the field set")
    if "absent_below" in e and fs is None:
        bad += absent_below_fits(key, next(iter(real), None), e["absent_below"])
    if "same_as" in e and e["same_as"].format(circuit=c, name=m["name"]) not in msgs:
        bad.append(f"{key}: same_as names a message that does not exist")
    if "renamed_from" in e and e["renamed_from"].format(circuit=c, name=m["name"]) in msgs:
        bad.append(f"{key}: renamed_from names a message that still exists")
    if "shared_with" in e:
        t = e["shared_with"].format(circuit=c, name=m["name"])
        if t not in msgs:
            bad.append(f"{key}: shared_with names a message that does not exist")
        elif device_of.get(t.split("/")[0]) == dev:
            bad.append(f"{key}: shared_with must name a message of another device (use same_as)")
        if w is not None:
            bad.append(f"{key}: shared_with, so no write conditions: the value is written on {t}")
    if fs is None:
        if len(real) > 1:
            bad.append(f"{key}: {len(real)} fields and no field set")
        return r, bad
    hit_keys = set()
    for f in real:
        ks = [k for k in fieldsets[fs] if re.fullmatch(k, f["name"])]
        if len(ks) != 1:
            bad.append(f"{key}: field {f['name']} matches {len(ks)} keys of field set {fs}")
        hit_keys.update(ks)
        if len(ks) == 1 and "absent_below" in fieldsets[fs][ks[0]]:
            bad += absent_below_fits(key, f, fieldsets[fs][ks[0]]["absent_below"])
        rf = fieldsets[fs][ks[0]].get("renamed_from") if len(ks) == 1 else None
        if rf is not None:
            old = re.fullmatch(ks[0], f["name"]).expand(rf) if isinstance(rf, str) else ""
            if not re.fullmatch(r"[a-z][a-z0-9_]*", old):
                bad.append(f"{key}: field {f['name']}: renamed_from must give a field name, got '{old}'")
            elif old in {g["name"] for g in m["fields"]}:
                bad.append(f"{key}: field {f['name']}: renamed_from '{old}' is a field the message still has")
    for k in set(fieldsets[fs]) - hit_keys:
        bad.append(f"{key}: field set {fs} has '{k}', the message has no such field")
    return r, bad


def _check_post_resolve(side, msgs, resolved, used_menus, target_langs):
    """Validate global coverage, part_of links, fieldsets, unused menus, and sub-validators."""
    bad = []
    fieldsets = side.get("fields", {})
    menus = side.get("menus", {})
    for key in msgs:
        if key not in resolved:
            bad.append(f"{key}: no metadata")
    # a part continues a member of a family: same circuit, family, group and position
    for key, r in resolved.items():
        if "part_of" not in r:
            continue
        t, rt = r["part_of"], resolved.get(r["part_of"])
        if rt is None or t == key:
            bad.append(f"{key}: part_of {t} is not another message with metadata")
            continue
        if "part_of" in rt or rt["e"].get("family") != r["e"].get("family") or rt["group_id"] != r["group_id"] \
                or rt["groups"] != r["groups"]:
            bad.append(f"{key}: part_of {t} must name a member of the same family, group and position")
    for where, a in [(f"entry {n}", e.get("absent")) for n, e in enumerate(side.get("entry", []), 1)] + [
            (f"fields.{fs}.{k}", f.get("absent")) for fs, t in fieldsets.items() for k, f in t.items()]:
        if a is not None and (isinstance(a, bool) or not isinstance(a, (int, float))):
            bad.append(f"{where}: absent must be a number, the decoded value of a sensor not fitted")
    for where, a in [(f"entry {n}", e.get("absent_below")) for n, e in enumerate(side.get("entry", []), 1)] + [
            (f"fields.{fs}.{k}", f.get("absent_below")) for fs, t in fieldsets.items() for k, f in t.items()]:
        if a is not None and (isinstance(a, bool) or not isinstance(a, (int, float))):
            bad.append(f"{where}: absent_below must be a number, below which a reading means no value sent")
    for fs, table in fieldsets.items():
        for k, f in table.items():
            if f.get("skip"):
                continue
            if not has_langs(f.get("label"), target_langs):
                bad.append(f"fields.{fs}.{k}: label needs {' and '.join(target_langs)}, or skip = true")
            if "kind" in f and f["kind"] not in KINDS:
                bad.append(f"fields.{fs}.{k}: kind must be one of {', '.join(KINDS)}")
    for typ, tree in menus.items():
        parents = {m.get("parent") for m in tree.values()}
        for mid in tree:
            if (typ, mid) not in used_menus and mid not in parents:
                bad.append(f"menus.{typ}.{mid}: no message and no sub-menu")
    bad += value_labels(side, msgs)[2]
    bad += vendor_codes(side, msgs)[4]
    bad += code_lists(side, msgs)[3]
    bad += curves(side, msgs)[2]
    # hypotheses: only on the test channel, read only, each with its record (scripts/hypotheses.py)
    bad += hy.check_entries(side, msgs, resolved)
    return bad


def resolve(side, msgs):
    """Matches entries and messages. Returns ({key: resolved metadata}, problems).
    Carriers (composite reads) are not published, so they are excluded from matching and from
    the coverage check."""
    msgs = {k: v for k, v in msgs.items() if not is_carrier(v)}
    target_langs = _langs_of(side)
    bad = _check_header(side, target_langs)
    days = side.get("days", {})
    devices = side.get("devices", {})
    menus = side.get("menus", {})
    fieldsets = side.get("fields", {})
    device_of, circuits, dev_bad = _check_devices_and_menus(side, msgs, target_langs)
    bad += dev_bad

    resolved, used_menus = {}, set()
    for n, e in enumerate(side.get("entry", []), 1):
        where = f"entry {n} ({e.get('message') or e.get('pattern')})"
        ok, texts, fs, head_bad = _check_entry_head(e, where, target_langs, fieldsets)
        bad += head_bad
        if not ok:
            continue
        rx = re.compile(e["pattern"]) if "pattern" in e else None
        for c in e["circuits"]:
            if c not in circuits:
                bad.append(f"{where}: circuit {c} has no lot file")
                continue
            if rx is None:
                hits = [(f"{c}/{e['message']}", {})] if f"{c}/{e['message']}" in msgs else []
                if not hits:
                    bad.append(f"{where}: no message {e['message']} in circuit {c}")
            else:
                hits = [(key, mm.groupdict()) for key, m in msgs.items()
                        if m["circuit"] == c and (mm := rx.fullmatch(m["name"]))]
                if len(hits) != e.get("count"):
                    bad.append(f"{where}: matches {len(hits)} messages in circuit {c}, count says {e.get('count')}")
            dev = device_of.get(c)
            typ = devices.get(dev, {}).get("type")
            if e.get("menu") not in menus.get(typ, {}):
                bad.append(f"{where}: menu '{e.get('menu')}' does not exist for device type '{typ}' (circuit {c})")
            used_menus.add((typ, e.get("menu")))
            for key, groups in hits:
                if key in resolved:
                    bad.append(f"{key}: matched by entry {resolved[key]['entry']} and entry {n}")
                    continue
                r, msg_bad = _check_entry_message(
                    key, msgs[key], n, e, where, c, dev, groups, days, fs, fieldsets, device_of, msgs, texts, rx,
                    target_langs)
                bad += msg_bad
                if r is not None:
                    resolved[key] = r
    bad += _check_post_resolve(side, msgs, resolved, used_menus, target_langs)
    return resolved, bad


def off_fits(key, m, e):
    """Problems of the read and write ranges of message m against the off of its entry e (from 3.9.0).
    A read line wider than the write line is allowed only by one value, the entry's off, at one end
    of the read range and outside the write range; an off needs a number and a field with a range."""
    off = e.get("off")
    if off is not None and (isinstance(off, bool) or not isinstance(off, (int, float))):
        return [f"{key}: off must be a number, the decoded value that means off"]
    real = [(i, f) for i, f in enumerate(m["fields"]) if not f["type"].startswith("IGN")]
    rr = m.get("read_ranges")
    if rr is None:
        if off is not None and len(real) == 1 and "min" in real[0][1] and real[0][1]["min"] <= off <= real[0][1]["max"]:
            return [f"{key}: off {off} lies inside the range of the CSV, a client could not tell it from a setting"]
        return []
    if off is None or len(real) != 1:
        return [f"{key}: read and write lines have different ranges; only an off on a message of one field explains that"]
    i, f = real[0]
    lo, hi, st = rr[i]
    if (lo, st) == (f.get("min"), f.get("step")) and hi == off and off > f.get("max", off):
        return []
    if (hi, st) == (f.get("max"), f.get("step")) and lo == off and off < f.get("min", off):
        return []
    return [f"{key}: the read line's range {lo} to {hi} is not the write line's {f.get('min')} to {f.get('max')} "
            f"widened to off {off}"]


def absent_below_fits(key, f, threshold):
    """Problems of an absent_below on field f: a value list has no reading below a number, and a
    lower bound of the CSV at or above the threshold leaves no reading below it."""
    if f is None or isinstance(threshold, bool) or not isinstance(threshold, (int, float)):
        return []
    if "values" in f:
        return [f"{key}: field {f['name']} has a value list, absent_below needs a number"]
    if "min" in f and f["min"] >= threshold:
        return [f"{key}: field {f['name']} has the lower bound {f['min']} of the CSV, nothing reads below absent_below {threshold}"]
    return []


def _assemble_fields(key, m, e, langs, fieldsets, days, vlabels, vfield, clfield, target_langs):
    """Build the published field list for one message."""
    fields = []
    real = [f for f in m["fields"] if not f["type"].startswith("IGN")]
    for i, f in enumerate(m["fields"]):
        if f["type"].startswith("IGN"):
            continue
        o = {k: f[k] for k in ("name", "type", "divisor", "unit", "values", "min", "max", "step") if k in f}
        if "values" in f:
            o["value_labels"] = {raw: vlabels[name] for raw, name in f["values"].items()}
        fdesc = {lang: tree[key]["fields"][i]["comment"] for lang, tree in langs.items()}
        if any(fdesc.values()):
            o["description"] = fdesc
        if e.get("fields"):
            table = fieldsets[e["fields"]]
            k = next(k for k in table if re.fullmatch(k, f["name"]))
            meta = table[k]
            mm = re.fullmatch(k, f["name"])
            if meta.get("skip"):
                o["skip"] = True
            else:
                o["label"] = fmt(meta["label"], mm.groupdict(), days, target_langs)
                o["kind"] = meta.get("kind", e["kind"])
            if meta.get("renamed_from"):
                o["renamed_from"] = mm.expand(meta["renamed_from"])
            if meta.get("guard"):
                o["guard"] = True
            if meta.get("absent") is not None:
                o["absent"] = float(meta["absent"])
            if meta.get("absent_below") is not None:
                o["absent_below"] = float(meta["absent_below"])
            if mm.groupdict():
                o["group"] = group_values(mm.groupdict(), days)
        if len(real) == 1 and "min" not in f and e.get("range"):
            o["min"], o["max"] = e["range"]
        if len(real) == 1 and e.get("absent") is not None:
            o["absent"] = float(e["absent"])
        if len(real) == 1 and e.get("absent_below") is not None:
            o["absent_below"] = float(e["absent_below"])
        if len(real) == 1 and e.get("off") is not None:
            o["off"] = float(e["off"])
        if len(real) == 1 and "step" not in f and e.get("step") is not None:
            o["step"] = e["step"]
        if f["name"] in vfield.get(key, {}):
            o["vendor_codes"] = vfield[key][f["name"]]
        if f["name"] in clfield.get(key, {}):
            o["code_lists"] = clfield[key][f["name"]]
        fields.append(o)
    return fields


def assemble(side, msgs, resolved, langs):
    """The metadata of a release, as a plain structure. langs: {lang: messages of that tree}."""
    target_langs = _langs_of(side)
    days = side.get("days", {})
    fieldsets = side.get("fields", {})
    vlabels, vprovisional, _ = value_labels(side, msgs)
    vmsg, vfield, vopen, vrecords, _ = vendor_codes(side, msgs)
    clists, clfield, clrecords, _ = code_lists(side, msgs)
    out_msgs, groups, open_poll, open_range, open_step, open_hyp = {}, {}, [], [], [], []
    alternates = {}
    for key, m in msgs.items():
        r = resolved[key]
        e = r["e"]
        # a record first, then the default the owner decided for the kind, then nothing
        if m["passive"]:
            poll, basis = "passive", "passive"
        elif "poll" in e:
            poll, basis = e["poll"], "record"
        elif e["kind"] in side.get("poll_default", {}):
            poll, basis = side["poll_default"][e["kind"]], "default"
        else:
            poll, basis = None, None
        description = {lang: tree[key]["comment"] for lang, tree in langs.items()}
        fields = _assemble_fields(key, m, e, langs, fieldsets, days, vlabels, vfield, clfield, target_langs)
        o = {
            "circuit": m["circuit"], "name": m["name"], "address": m["address"], "device": r["device"],
            "menu": e["menu"], "kind": e["kind"], "label": r["label"], "description": description,
            "read": m["read"], "passive": m["passive"], "poll": poll, "poll_basis": basis,
            "evidence": e["evidence"] + [x for x in dict.fromkeys(vrecords.get(key, []) + clrecords.get(key, []))
                                         if x not in e["evidence"]],
        }
        if e.get("fields"):
            o["compose"] = bool(e.get("compose", False))
        if e.get("status") == "hypothesis":
            o["status"] = "hypothesis"
            if m.get("levels") and set(m["levels"].values()) == {hy.UNCONFIRMED}:
                o["level"] = hy.UNCONFIRMED
            o["hypothesis"] = hy.published(hypothesis_records()[e["hypothesis"]])
            open_hyp.append(key)
        if "same_as" in e:
            o["same_as"] = e["same_as"].format(circuit=m["circuit"], name=m["name"])
        if "shared_with" in e:
            o["shared_with"] = e["shared_with"].format(circuit=m["circuit"], name=m["name"])
        if "renamed_from" in e:
            o["renamed_from"] = e["renamed_from"].format(circuit=m["circuit"], name=m["name"])
        if e.get("family"):
            o["family"] = e["family"]
            o["group"] = r["group_id"]
            if r["groups"]:
                o["position"] = group_values(r["groups"], days)
        if "part_of" in r:  # continues a member: not a member itself
            o["part_of"] = r["part_of"]
        elif e.get("family"):
            g = groups.setdefault((e["family"], m["circuit"], r["group_id"]), {
                "family": e["family"], "circuit": m["circuit"], "device": r["device"],
                "id": r["group_id"], "label": r.get("group_label", r["label"]), "members": []})
            if e.get("stored_only"):
                g["stored_only"] = True
            if "pointer" in e:
                g["pointer"] = dict(e["pointer"])
            g["members"].append(key)
        if m["write"] and "write" in e:  # shared_with: written on the message it names
            w = e["write"]
            o["write"] = {"source": w["source"], "runtime_checksum": m["wcrc"], "risk": w["risk"],
                          "proof": w["proof"], "open": w.get("open", [])}
            if m.get("levels", {}).get("w"):  # the ebusd level of the write line (install)
                o["write"]["level"] = m["levels"]["w"]
            for k in WRITE_RANGE:
                if k in w:
                    o["write"][k] = w[k]
            if "range_source" in w:
                o["write"]["range_source"] = w["range_source"]
            for bk in ("below", "above"):
                if bk in w:
                    o["write"][bk] = w[bk]
            if w["proof"] == "family" and key.split("/")[1] == w.get("proof_slot"):
                o["write"]["proof"] = "change-observed"  # the captured slot itself
            elif w["proof"] == "family":
                o["write"]["proof_slot"] = w["proof_slot"]
            f0 = fields[0]
            # a program slot is bounded by its type (quarter hours of a day, enable flags)
            if e.get("kind") == "setting" and "min" not in f0 and "min" not in w:
                open_range.append(key)
            if e.get("kind") == "setting" and "step" not in f0 and "step" not in w:
                open_step.append(key)
        if key in vmsg:
            o["vendor_codes"] = vmsg[key]
        o["fields"] = fields
        if "alternate" in e:  # level service: kept out of `messages` (docs/companion-contract.md)
            a = e["alternate"]
            o["level"] = hy.SERVICE
            o["alternate"] = {"message": f"{m['circuit']}/{a['message']}", "field": a["field"],
                              "part": a["part"]}
            alternates[key] = o
            continue
        out_msgs[key] = o
        if poll is None:
            open_poll.append(key)
    devices = {}
    for dev, d in side["devices"].items():
        cs = []
        for c in d["circuits"]:
            a = next(m for m in msgs.values() if m["circuit"] == c)
            cs.append({"circuit": c, "address": a["address"], "file": a["file"]})
            cs += [{"circuit": c, "address": x["address"], "file": x["file"]} for x in a.get("also", [])]
        devices[dev] = {"type": d["type"], "label": d["label"], "circuits": cs}
    menus = {typ: [{"id": mid, "parent": m.get("parent", ""), "label": m["label"], "source": m["source"]}
                   for mid, m in tree.items()] for typ, tree in side["menus"].items()}
    out = {"devices": devices, "menus": menus}
    if side.get("vendor_schemes"):
        out["vendor_schemes"] = {sid: {"label": s["label"], "document": s["document"]}
                                 for sid, s in side["vendor_schemes"].items()}
    if clists:
        out["vendor_code_lists"] = clists
    cformulas, ccurves, _ = curves(side, msgs)
    if cformulas:
        out["curve_formulas"] = cformulas
    if ccurves:
        out["curves"] = ccurves
    subset = subset_files(msgs)
    if subset:
        out["subset_files"] = subset
    if alternates:
        out["alternates"] = alternates
    out.update({
        "messages": out_msgs, "groups": list(groups.values()),
        "open": {"poll": open_poll, "range": open_range, "step": open_step, "value_labels": vprovisional},
    })
    if side.get("vendor_schemes"):
        out["open"]["vendor_codes"] = vopen
    if open_hyp:  # test channel only: the messages whose meaning is a hypothesis
        out["open"]["hypotheses"] = open_hyp
    return out


def hypothesis_records():
    """The records of the test channel's hypotheses, {id: record} (scripts/hypotheses.py), read
    once per file and version of it: assemble asks for them once per entry."""
    p = hy.path()
    try:
        st = os.stat(p)
        stamp = (st.st_mtime_ns, st.st_size)
    except OSError:
        stamp = None
    return _hypothesis_records(p, stamp)


@functools.lru_cache(maxsize=4)
def _hypothesis_records(p, _stamp):
    return hy.load(p)[0]


def shared_names(data):
    """Names that devices of one type share. An interface names an entity by device type and message
    (`boiler_supplytemp`, `boiler_installerparameters4_pumploaddhw`) or by device type and group
    (`boiler_fault_history`; `program_<id>` for every type): one key must give one label. Checked on
    the values an interface shows (no same_as, not a program slot or history entry, read or passive)
    and on the groups, fault counters left out. Stricter than needed where a label is composed."""
    bad, seen = [], {}
    types = {dev: d["type"] for dev, d in data["devices"].items()}

    def note(key, label, what):
        known = seen.setdefault(key, (label, what))
        if known[0] != label:
            bad.append(f"{what}: name {key} is {label.get('en')!r} here and {known[0].get('en')!r} on {known[1]}"
                       " (devices of one type share it; give this device its own type or the same label)")

    for key, m in data["messages"].items():
        if m.get("same_as") or m.get("family") in ("program", "fault_history") or not (m["read"] or m["passive"]):
            continue
        shown = [f for f in m["fields"] if not f.get("skip") and not f.get("guard")]
        typ = types[m["device"]]
        for f in shown:
            if len(shown) == 1:
                note(f"{typ}_{m['name'].lower()}", m["label"], key)
            else:
                label = dict(f.get("label") or m["label"])
                if m.get("compose"):
                    label = {lang: f"{m['label'].get(lang)} / {t}" for lang, t in label.items()}
                note(f"{typ}_{m['name'].lower()}_{f['name'].lower()}", label, f"{key}.{f['name']}")
    for g in data["groups"]:
        if g["family"] == "fault_counter":
            continue
        prefix = "program" if g["family"] == "program" else types[g["device"]]
        note(f"{prefix}_{g['id']}", g["label"], f"group {g['circuit']}/{g['id']}")
    return bad


def register_of(m):
    """The register a single-register read asks for (`50 22`: CRC byte, then two register bytes),
    as four hex digits low byte first, as on the bus (`1b01`); None for any other read."""
    rid = m["ids"].get("r", "").lower()
    if len(rid) == 10 and rid.startswith("5022"):
        return rid[6:]
    return None


def shared_stores(msgs, resolved, profiles=None):
    """Problems of the [[shared_store]] tables of the bench profiles: a device that answers a
    register from the store of another device (one room unit at two addresses), so that a write
    to either shows at both. Every message read at `answers` from one of `registers` (regular
    expressions over the four hex digits) must carry shared_with naming a message read at
    `store_of` from the same register; and each table names evidence records that exist. A client
    that shows two independent settings for one store is what this catches (3.9.0: the holiday
    dates of the unit for circuits 1 and 2)."""
    bad = []
    for path in sorted(glob.glob(os.path.join(profiles or PROFILES, "*.toml"))):
        with open(path, "rb") as f:
            prof = tomllib.load(f)
        pname = os.path.basename(path)[:-5]
        for n, st in enumerate(prof.get("shared_store", [])):
            where = f"bench profile {pname}, shared_store {n + 1}"
            a, b = str(st.get("answers", "")).lower(), str(st.get("store_of", "")).lower()
            regs = [re.compile(r) for r in st.get("registers", [])]
            ev = st.get("evidence", [])
            if not (a and b and regs and ev):
                bad.append(f"{where}: needs answers, store_of, registers and evidence"); continue
            if not any(m["zz"] == a for m in msgs.values()):
                continue  # a tree without that device: not this installation
            for rec in ev:
                if not os.path.isfile(os.path.join(EVIDENCE, rec + ".md")):
                    bad.append(f"{where}: evidence record {rec} is not under evidence/")
            hits = 0
            for key, m in sorted(msgs.items()):
                reg = register_of(m)
                if m["zz"] != a or reg is None or not any(r.fullmatch(reg) for r in regs):
                    continue
                hits += 1
                r = resolved.get(key)
                target = r["e"].get("shared_with", "").format(circuit=m["circuit"], name=m["name"]) if r else ""
                t = msgs.get(target)
                if not target:
                    bad.append(f"{key}: register {reg} is answered at {a} from the store of {b} "
                               f"({where}): the entry needs shared_with, or a client shows two settings for one value")
                elif t is None or t["zz"] != b or register_of(t) != reg:
                    bad.append(f"{key}: shared_with {target} is not the message read at {b} from register {reg} ({where})")
            if not hits:
                bad.append(f"{where}: no message is read at {a} from these registers")
    return bad


def counts(data):
    by_kind, by_device, by_poll = {}, {}, {}
    for m in data["messages"].values():
        by_kind[m["kind"]] = by_kind.get(m["kind"], 0) + 1
        by_device[m["device"]] = by_device.get(m["device"], 0) + 1
        p = f"{m['poll']} ({m['poll_basis']})" if m["poll"] else "none"
        by_poll[p] = by_poll.get(p, 0) + 1
    return by_kind, by_device, by_poll


def args_of(argv):
    pos, opt, i = [], {}, 0
    while i < len(argv):
        if argv[i].startswith("--"):
            opt.setdefault(argv[i][2:], []).append(argv[i + 1]); i += 2
        else:
            pos.append(argv[i]); i += 1
    return pos, opt


def main():
    pos, opt = args_of(sys.argv[1:])
    if len(pos) < 3 or pos[0] not in ("check", "build", "summary"):
        sys.exit(__doc__)
    side = load(pos[1])
    msgs, lines, problems = read_tree(pos[2])
    # Carriers (composite reads) are not published values: keep them out of the metadata and the
    # companion contract. resolve() filters them too; this keeps assemble() and the counts aligned.
    msgs = {k: v for k, v in msgs.items() if not is_carrier(v)}
    resolved, bad = resolve(side, msgs)
    bad = problems + bad + shared_stores(msgs, resolved)
    name = os.path.basename(pos[1])
    if bad:
        print(f"{name}: FAIL, {len(bad)} problems")
        for b in bad[:40]:
            print(f"  {b}")
        if len(bad) > 40:
            print(f"  ... and {len(bad) - 40} more")
        sys.exit(1)
    langs = {"en": msgs}
    if pos[0] == "build" and "languages" in side:
        given = ["en"] + [spec.split("=", 1)[0] for spec in opt.get("lang", [])]
        if set(given) != set(LANGS):
            sys.exit(f"{name}: the labels are in {', '.join(LANGS)}, the trees given are {', '.join(given)}:"
                     " a release has every label in each language of its descriptions")
    for spec in opt.get("lang", []):
        lang, tree = spec.split("=", 1)
        other, _, _ = read_tree(tree)
        other = {k: v for k, v in other.items() if not is_carrier(v)}
        if set(other) != set(msgs):
            sys.exit(f"{lang}: the tree {tree} does not hold the same messages as the English one")
        langs[lang] = other
    data = assemble(side, msgs, resolved, langs)
    clash = shared_names(data)
    if clash:
        print(f"{name}: FAIL, {len(clash)} problems")
        for b in clash[:40]:
            print(f"  {b}")
        sys.exit(1)
    by_kind, by_device, by_poll = counts(data)
    written = sum(1 for m in data["messages"].values() if "write" in m)
    st = side["status"]
    cl_summary = ""
    if "vendor_code_lists" in data:
        lists = ", ".join(f"{k} ({len(v['entries'])})" for k, v in data["vendor_code_lists"].items())
        used = sum(1 for m in data["messages"].values() for f in m["fields"] if "code_lists" in f)
        cl_summary = f"; code lists {lists} on {used} fields"
    print(f"{name}: ok, {len(msgs)} messages ({lines} CSV lines, {written} written) in "
          f"{len(side.get('entry', []))} entries, {len(data['devices'])} devices; "
          f"menus {st['menus']}, labels {st['labels']}"
          + "".join(f", labels in {k} {v['status']}" for k, v in st.get("languages", {}).items()) + "; "
          f"{sum(1 for m in data['messages'].values() for f in m['fields'] if 'value_labels' in f)} fields with "
          f"a value list, labels of the entries {st['values']}"
          + (f" ({', '.join(data['open']['value_labels'])} provisional)" if data["open"]["value_labels"] else "")
          + (f"; vendor codes on {sum(1 for m in data['messages'].values() if 'vendor_codes' in m or any('vendor_codes' in f for f in m['fields']))} messages "
             f"({sum(1 for m in data['messages'].values() for f in m['fields'] if 'vendor_codes' in f)} fields), "
             f"{len(data['open']['vendor_codes'])} open" if "vendor_codes" in data["open"] else "")
          + cl_summary
          + (f"; {len(data['open']['hypotheses'])} hypothesis messages (level NOT_YET_CONFIRMED)" if data["open"].get("hypotheses") else "")
          + (f"; {len(data['alternates'])} alternate paths (level service)" if data.get("alternates") else "")
          + (f"; curves {', '.join(data['curves'])} ({', '.join(data['curve_formulas'])})" if data.get("curves") else ""))
    if pos[0] == "check":
        return
    if pos[0] == "summary":
        for title, table in (("kind", by_kind), ("device", by_device), ("poll", by_poll)):
            print(f"by {title}: " + ", ".join(f"{k} {v}" for k, v in sorted(table.items(), key=lambda x: -x[1])))
        for k in ("range", "step"):
            print(f"written, no {k}: " + (", ".join(data["open"][k]) or "none"))
        return
    if len(pos) < 4 or "version" not in opt or "commit" not in opt:
        sys.exit(__doc__)
    with open(pos[1], "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    doc = {
        "schema": SCHEMA,
        "definitions": {
            "version": opt["version"][0], "commit": opt["commit"][0],
            "messages": len(msgs), "csv_lines": lines,
            "loaded_by_ebusd": int(opt["loaded"][0]) if "loaded" in opt else None,
            "sidecar_sha256": digest,
        },
        "languages": list(langs),
        "status": side["status"],
    }
    if hy.channel() == "test":  # absent on the stable channel, whose files stay as they were
        doc["definitions"]["channel"] = "test"
    doc.update(data)
    with open(pos[3], "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"metadata: {os.path.relpath(pos[3], ROOT)}, schema {SCHEMA}, {len(msgs)} messages, "
          f"languages {', '.join(langs)}")


if __name__ == "__main__":
    main()
