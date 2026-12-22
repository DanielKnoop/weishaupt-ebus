"""Validation of vendor codes, fault code lists, and heating curves from the sidecar."""
import os
import re

STATUS = ("proposed", "accepted")
VENDOR_OPEN = ("circuit-pair", "display", "mismatch", "manual")
VENDOR_CODE_KEYS = {"circuits", "message", "field", "code", "scheme", "source", "evidence"}
CODE_LIST_KEYS = {"scheme", "label", "source", "evidence", "status", "entries"}
CODE_LIST_USE_KEYS = {"circuits", "messages", "field", "lists", "evidence"}
CURVE_FORMULA_KEYS = {"label", "expression", "c0", "a", "b", "c", "established", "chart", "not_established",
                      "evidence", "status", "date"}
CURVE_INPUTS_REQUIRED = ("slope", "outside", "room", "computed")
CURVE_INPUTS_OPTIONAL = ("room_normal", "room_setback", "room_frost", "flow_min", "flow_max", "changeover", "boost")


def is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def record_text(rec, texts, evidence_dir):
    """Text of an evidence record (cached in texts), or None when it is not under evidence_dir."""
    if rec not in texts:
        p = os.path.join(evidence_dir, rec + ".md")
        texts[rec] = None
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                texts[rec] = f.read()
    return texts[rec]


def names_all(text, names):
    """The names a record does not contain as whole words."""
    return [x for x in names if not re.search(rf"(?<![\w-]){re.escape(x)}(?![\w-])", text)]


def vendor_codes(side, msgs, *, evidence_dir, root, langs, has_langs):
    """The vendor codes of the sidecar ([vendor_schemes], [[vendor_code]], [[vendor_open]])."""
    bad = []
    schemes = side.get("vendor_schemes", {})
    patterns = {}
    for sid, s in schemes.items():
        where = f"vendor_schemes.{sid}"
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", sid):
            bad.append(f"{where}: an id of lower-case letters, digits and hyphens")
        if not has_langs(s.get("label")):
            bad.append(f"{where}: label needs {' and '.join(langs)}")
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
        if record_text(rec, texts, evidence_dir) is None:
            bad.append(f"{where}: evidence record '{rec}' is not under {os.path.relpath(evidence_dir, root)}/"); continue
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


def code_lists(side, msgs, *, evidence_dir, root, langs, has_langs):
    """The code lists of the sidecar ([vendor_code_lists], [[vendor_code_list_use]])."""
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
            continue
        if not has_langs(cl.get("label")):
            bad.append(f"{where}: label needs {' and '.join(langs)}")
        if not isinstance(cl.get("source"), str) or not cl["source"].strip():
            bad.append(f"{where}: no source (document and pages)")
        if cl.get("status") not in STATUS:
            bad.append(f"{where}: status must be one of {', '.join(STATUS)}")
        rec = cl.get("evidence")
        text = record_text(rec, texts, evidence_dir) if isinstance(rec, str) and rec else None
        if text is None:
            bad.append(f"{where}: evidence record '{rec}' is not under {os.path.relpath(evidence_dir, root)}/")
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
                bad.append(f"{ew}: label needs {' and '.join(langs)}")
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
        text = record_text(rec, texts, evidence_dir) if isinstance(rec, str) and rec else None
        if text is None:
            bad.append(f"{where}: evidence record '{rec}' is not under {os.path.relpath(evidence_dir, root)}/"); continue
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


def curves(side, msgs, *, evidence_dir, langs, has_langs):
    """Curve formulas and the curve of each circuit (from 3.0.1)."""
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
            bad.append(f"{where}: label needs {' and '.join(langs)}")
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
            text = record_text(rec, texts, evidence_dir)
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
