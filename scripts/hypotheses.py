#!/usr/bin/env python3
"""Hypotheses of the test channel (docs/test-channel.md): their records, and the gate that keeps
them off the stable channel.

  scripts/hypotheses.py check [<hypotheses.toml>]     the records alone (structure, sources)
  scripts/hypotheses.py list  [<hypotheses.toml>]     one line per record

A hypothesis is a read-only message whose meaning comes from the vendor's software (the service
tool's code and forms, the simulator replaying a recorded bus, the vendor's memory map) and that
no display comparison or established reading has confirmed. It is published only on the test
channel (the branch `weishaupt-test` of the fork, released as a GitHub pre-release
`weishaupt-<version>-test.<n>`), never on `weishaupt`.

The records live in hypotheses/test-channel.toml of this repository; a sidecar entry of the test
branch names one by `hypothesis = "<id>"` and carries `status = "hypothesis"`. scripts/metadata.py
uses this module:

  - on every channel, the records are checked (keys, status, sources that exist in this
    repository, at least one primary source);
  - on the stable channel (DEFS_CHANNEL unset or "stable"), an entry with status "hypothesis"
    fails, whatever the branch: a hypothesis that rides along on a merge stops the check;
  - on the test channel (DEFS_CHANNEL=test, set by scripts/integrate.sh for a branch named
    `*-test`), an entry with status "hypothesis" must name an open record of the same message and
    circuits, read only (no write line, no write conditions, not passive), and not one of the
    registers that need a write first (HISTORY_SELECTOR and the WRSol yield reads); every open
    record must be on an entry, and a confirmed or refuted one on none.

HYPOTHESES_FILE  the records (default: hypotheses/test-channel.toml of the workbench)
DEFS_CHANNEL     stable (default) or test
"""
import os
import re
import sys
import tomllib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_FILE = os.path.join(ROOT, "hypotheses", "test-channel.toml")
CHANNELS = ("stable", "test")
STATUSES = ("open", "confirmed", "refuted")
# Where the meaning comes from. The first three are the sources a hypothesis may rest on; the
# others only support one (the bytes a device answered, a manual page).
PRIMARY = ("vendor-tool", "simulator", "vendor-memory-map")
SUPPORT = ("bus-read", "manual", "report")
KEYS = {"id", "status", "batch", "circuits", "message", "register", "claim", "sources", "expect",
        "compare", "targets", "outcome", "note"}
REQUIRED = ("id", "status", "circuits", "message", "register", "claim", "sources", "expect", "compare",
            "targets")
ID_RE = re.compile(r"h[0-9]{3}")
# Registers a device answers only after a write of the tool: the history entry selector 2970
# and the entries 2971-2979 it selects (room unit, system manager, WRSol), the WRSol's daily and
# monthly yields 1620 and 1640 (evidence vendor-tool-simulator-2026-12-18, batch 5).
HISTORY_SELECTOR = 2970
NEEDS_WRITE = frozenset(range(2970, 2980)) | {1620, 1640}


def channel():
    """The channel of this run: DEFS_CHANNEL, stable when unset."""
    return os.environ.get("DEFS_CHANNEL", "") or "stable"


def path():
    return os.environ.get("HYPOTHESES_FILE", DEFAULT_FILE)


def load(file=None):
    """{id: record}, and the problems of the file (a missing file has no records)."""
    file = file or path()
    if not os.path.exists(file):
        return {}, []
    with open(file, "rb") as f:
        doc = tomllib.load(f)
    out, bad = {}, []
    for n, h in enumerate(doc.get("hypothesis", []), 1):
        hid = h.get("id")
        where = f"hypothesis {n} ({hid})"
        if not isinstance(hid, str) or not ID_RE.fullmatch(hid):
            bad.append(f"{where}: id must be h and three digits (h001)"); continue
        if hid in out:
            bad.append(f"{where}: id used twice"); continue
        out[hid] = h
        bad += [f"{where}: {p}" for p in record_problems(h)]
    return out, bad


def record_problems(h):
    bad = []
    for k in REQUIRED:
        if k not in h:
            bad.append(f"no {k}")
    for k in sorted(set(h) - KEYS):
        bad.append(f"unknown key {k}")
    if h.get("status") not in STATUSES:
        bad.append(f"status must be one of {', '.join(STATUSES)}")
    if not isinstance(h.get("circuits"), list) or not h.get("circuits") or \
            not all(isinstance(c, str) and c for c in h["circuits"]):
        bad.append("circuits: a list of circuit names")
    if not isinstance(h.get("message"), str) or not h.get("message"):
        bad.append("message: the ebusd message name")
    reg = h.get("register")
    if isinstance(reg, bool) or not isinstance(reg, int) or not 0 <= reg <= 0xffff:
        bad.append("register: the register number (0-65535)")
    elif reg in NEEDS_WRITE:
        bad.append(f"register {reg} is answered only after a write of the tool: not a hypothesis of the test channel")
    if not isinstance(h.get("claim"), str) or len(h.get("claim", "").split()) < 4:
        bad.append("claim: what is assumed, in a sentence")
    sources = h.get("sources")
    if not isinstance(sources, list) or not sources:
        bad.append("sources: a list of {kind, ref, note}")
        sources = []
    kinds = set()
    for i, s in enumerate(sources, 1):
        if not isinstance(s, dict) or s.get("kind") not in PRIMARY + SUPPORT or not s.get("ref") or not s.get("note"):
            bad.append(f"sources[{i}]: {{kind = {' | '.join(PRIMARY + SUPPORT)}, ref, note}}"); continue
        kinds.add(s["kind"])
        ref = s["ref"].split("#", 1)[0]
        if os.path.isabs(ref) or ".." in ref.split("/") or not os.path.exists(os.path.join(ROOT, ref)):
            bad.append(f"sources[{i}]: {ref} is not a file of this repository")
    if sources and not kinds & set(PRIMARY):
        bad.append(f"sources: none of {', '.join(PRIMARY)}")
    expect = h.get("expect")
    if not isinstance(expect, dict) or not ({"range", "values"} & set(expect)):
        bad.append("expect: a table with range = [min, max] (and unit) or values = {raw = meaning}")
    elif "range" in expect and (not isinstance(expect["range"], list) or len(expect["range"]) != 2
                                or not all(isinstance(x, (int, float)) and not isinstance(x, bool)
                                           for x in expect["range"]) or expect["range"][0] > expect["range"][1]):
        bad.append("expect.range: [min, max], min not above max")
    compare = h.get("compare")
    if not isinstance(compare, dict) or not compare.get("what"):
        bad.append("compare: a table with what (the panel value to compare with), menu or code where known")
    targets = h.get("targets")
    if not isinstance(targets, dict) or not targets.get("devices") or not isinstance(targets.get("software"), list):
        bad.append("targets: a table with devices (list) and software (list; [\"any\"] when not known)")
    outcome = h.get("outcome")
    if h.get("status") in ("confirmed", "refuted"):
        if not isinstance(outcome, dict) or not re.fullmatch(r"\d{4}-\d\d-\d\d", str(outcome.get("date", ""))) \
                or not outcome.get("evidence"):
            bad.append("outcome: {date, evidence} (the record that confirms or refutes it)")
        elif not os.path.exists(os.path.join(ROOT, "evidence", outcome["evidence"] + ".md")):
            bad.append(f"outcome.evidence: evidence/{outcome['evidence']}.md does not exist")
    elif outcome is not None:
        bad.append("outcome: only on a confirmed or refuted hypothesis")
    return bad


def register_of(msg):
    """The register a single-register read (50 22 or 09 02) of the CSV asks for, or None."""
    rid = msg.get("ids", {}).get("r", "").lower()
    if rid.startswith("5022") and len(rid) == 10:
        return int(rid[8:10] + rid[6:8], 16)
    if rid.startswith("0902") and len(rid) >= 10:
        return int(rid[8:10] + rid[6:8], 16)
    return None


def check_entries(side, msgs, resolved):
    """Problems of the sidecar's hypotheses for this run's channel (see the module's docstring)."""
    bad = []
    ch = channel()
    if ch not in CHANNELS:
        return [f"DEFS_CHANNEL is {ch!r}: one of {', '.join(CHANNELS)}"]
    records, rbad = load()
    bad += [f"{os.path.relpath(path(), ROOT)}: {b}" for b in rbad]
    used = {}
    for n, e in enumerate(side.get("entry", []), 1):
        if "status" not in e and "hypothesis" not in e:
            continue
        where = f"entry {n} ({e.get('message') or e.get('pattern')})"
        if e.get("status") != "hypothesis":
            bad.append(f"{where}: status, when present, is \"hypothesis\""); continue
        if ch != "test":
            bad.append(f"{where}: a hypothesis on the {ch} channel (only the test channel, DEFS_CHANNEL=test, "
                       "takes one; promote it with an evidence record first: docs/test-channel.md)")
            continue
        hid = e.get("hypothesis")
        h = records.get(hid)
        if h is None:
            bad.append(f"{where}: hypothesis {hid!r} is not a record of {os.path.relpath(path(), ROOT)}"); continue
        used.setdefault(hid, []).append(n)
        if h.get("status") != "open":
            bad.append(f"{where}: hypothesis {hid} is {h.get('status')}: promote or drop the entry")
        if "message" not in e or e.get("message") != h.get("message") or \
                sorted(e.get("circuits", [])) != sorted(h.get("circuits", [])):
            bad.append(f"{where}: names {e.get('circuits')}/{e.get('message')}, hypothesis {hid} "
                       f"{h.get('circuits')}/{h.get('message')}")
        if "write" in e:
            bad.append(f"{where}: a hypothesis is read only: no write conditions")
        for c in e.get("circuits", []):
            key = f"{c}/{e.get('message')}"
            m = msgs.get(key)
            if m is None:
                continue  # resolve() reports it
            if m["write"]:
                bad.append(f"{key}: a hypothesis with a write line in the CSV")
            if m["passive"] or not m["read"]:
                bad.append(f"{key}: a hypothesis is a read the bus answers, not a passive message")
            reg = register_of(m)
            if reg is None:
                bad.append(f"{key}: a hypothesis reads one register (50 22 or 09 02)")
            elif reg != h.get("register"):
                bad.append(f"{key}: reads register {reg}, hypothesis {hid} says {h.get('register')}")
            elif reg in NEEDS_WRITE:
                bad.append(f"{key}: register {reg} needs a write of the tool first")
    if ch == "test":
        for hid, h in records.items():
            if h.get("status") == "open" and hid not in used:
                bad.append(f"hypothesis {hid} is open and on no entry of the sidecar")
    for hid, ns in used.items():
        if len(ns) > 1:
            bad.append(f"hypothesis {hid} is on entries {', '.join(map(str, ns))}: one entry per hypothesis")
    return bad


def published(h):
    """The part of a record a release carries on its message (docs/companion-contract.md)."""
    out = {"id": h["id"], "claim": h["claim"], "register": h["register"], "expect": h["expect"],
           "compare": h["compare"], "targets": h["targets"],
           "sources": [{"kind": s["kind"], "note": s["note"]} for s in h["sources"]]}
    return out


def main():
    args = sys.argv[1:]
    if not args or args[0] not in ("check", "list"):
        sys.exit(__doc__)
    file = args[1] if len(args) > 1 else None
    records, bad = load(file)
    name = os.path.relpath(file or path(), ROOT)
    if bad:
        print(f"{name}: FAIL, {len(bad)} problems")
        for b in bad:
            print(f"  {b}")
        sys.exit(1)
    if args[0] == "list":
        for hid, h in records.items():
            print(f"{hid} {h['status']:9} {'/'.join(h['circuits'])} {h['message']} (register {h['register']})")
    counts = {s: sum(1 for h in records.values() if h["status"] == s) for s in STATUSES}
    print(f"{name}: ok, {len(records)} hypotheses ({', '.join(f'{v} {k}' for k, v in counts.items())})")


if __name__ == "__main__":
    main()
