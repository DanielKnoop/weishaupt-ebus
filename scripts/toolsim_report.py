#!/usr/bin/env python3
"""Report of a batch run on the tool simulator: for each step marked in its log
(scripts/toolsim.py --step-port), the writes the tool sent and the reads the state could not
answer, with the message of a release that defines the same register.

    scripts/toolsim_report.py <toolsim.log> [--tree <release CSV tree>] [--steps 1-20]

Prints markdown: one section per step, one table row per write (target, register, bytes,
decoded value, value before and after in the simulated state, the definition and the service
ebusd uses for it), then the registers answered "not available" and anything the simulator
could not parse. Reads the log only; never connects to anything.
"""
import argparse
import csv
import glob
import os
import re
import sys
from datetime import datetime

LINE = re.compile(r"^(?P<time>\S+ \S+) \[(?P<marker>[^\]]*)\] (?P<text>.*)$")
STEP = re.compile(r"^--- step (?P<n>\d+) (?P<kind>start|end):\s?(?P<text>.*)$")
WRITE = re.compile(
    r"(?P<src>[0-9a-f]{2}) (?P<dst>[0-9a-f]{2}) (?P<svc>[0-9a-f]{4}) (?P<data>(?:[0-9a-f]{2} ?)+?)\s+/ .*?"
    r"WRITE (?P<reg>\d+) \(0x[0-9a-f]+\) = (?P<val>\d+) \(0x[0-9a-f]+\)(?: \(09 03\))?, was (?P<was>\S+)")
UNKNOWN = re.compile(r"(?P<src>[0-9a-f]{2}) (?P<dst>[0-9a-f]{2}) (?P<svc>[0-9a-f]{4}) .*?"
                     r"unknown register (?P<reg>\d+) \(0x[0-9a-f]+\)(?: answered (?P<ans>[0-9a-f]+))?")
TROUBLE = re.compile(r"not understood|stalled|NAK|does not parse|not simulated|dropped|REFUSED")
NUMERIC = {"UCH": (1, False), "SCH": (1, True), "UIN": (2, False), "SIN": (2, True)}


def parse_steps(lines):
    """Lines of a toolsim log -> [{n, text, lines}] for every step that started."""
    steps, cur = [], None
    for raw in lines:
        m = LINE.match(raw.rstrip("\n"))
        if not m:
            continue
        s = STEP.match(m["text"])
        if s and s["kind"] == "start":
            cur = {"n": int(s["n"]), "text": s["text"], "lines": [], "ended": False,
                   "start": m["time"], "end": None, "note": ""}
            steps.append(cur)
        elif s and cur and int(s["n"]) == cur["n"]:
            cur["ended"] = True
            cur["end"] = m["time"]
            cur["note"] = s["text"].strip()
            cur = None
        elif cur is not None:
            cur["lines"].append(m["text"])
    return steps


def seconds(step):
    """Duration of a step, start to end marker, in seconds; None without an end."""
    if not step.get("end"):
        return None
    f = "%Y-%m-%d %H:%M:%S.%f"
    return (datetime.strptime(step["end"], f) - datetime.strptime(step["start"], f)).total_seconds()


def summary(steps, wanted=None):
    """One row per step: number, text, duration, writes, registers without a value, end note."""
    out = ["| Step | What | Duration | Writes | Not available | End note |", "|---|---|---|---|---|---|"]
    for st in steps:
        if wanted and st["n"] not in wanted:
            continue
        writes, unknown, _ = step_events(st)
        d = seconds(st)
        out.append(f"| {st['n']} | {st['text']} | {'interrupted' if d is None else f'{d:.0f} s'} | "
                   f"{len(writes)} | {len(unknown)} | {st.get('note', '')} |")
    return "\n".join(out) + "\n"


def step_events(step):
    writes, unknown, trouble = [], [], []
    for text in step["lines"]:
        if text.startswith("cyclic "):
            continue
        w = WRITE.search(text)
        if w:
            writes.append({"dst": w["dst"], "svc": w["svc"], "reg": int(w["reg"]), "val": int(w["val"]),
                           "was": w["was"], "data": w["data"].split()[1:]})
            continue
        u = UNKNOWN.search(text)
        if u:
            key = (u["dst"], int(u["reg"]))
            if key not in unknown:
                unknown.append(key)
            continue
        if TROUBLE.search(text):
            trouble.append(text[:160])
    return writes, unknown, trouble


def load_definitions(tree):
    """{(slave, register): definition} from the register messages (50 22/23, 09 02/03) of a tree."""
    defs = {}
    if not tree:
        return defs
    for path in glob.glob(os.path.join(tree, "**", "*.csv"), recursive=True):
        parts = os.path.basename(path).split(".")
        try:
            slave = int(parts[0], 16)
        except ValueError:
            continue
        circuit = parts[2] if len(parts) > 3 else parts[1]
        with open(path, newline="") as f:
            for row in csv.reader(f):
                if len(row) < 13 or not row[0] or row[0][0] not in "rw" or row[7] not in (
                        "5022", "5023", "0902", "0903"):
                    continue
                ident = row[8]
                if len(ident) < 4:
                    continue
                reg = int(ident[-2:] + ident[-4:-2], 16)
                d = defs.setdefault((slave, reg), {"name": f"{circuit}/{row[3]}", "write": None,
                                                    "fields": row[10:]})
                if row[0].startswith("w"):
                    d["write"] = row[7]
    return defs


def quarter(b):
    return "unused" if b & 0x80 else f"{(b & 0x7F) // 4:02d}:{(b & 0x7F) % 4 * 15:02d}"


def decode(fields, data):
    """The value of the bytes after the register, as the definition's first fields read it."""
    types = [fields[i + 2] for i in range(0, len(fields) - 2, 8) if fields[i + 2]]
    if types and types[0] == "TTQ":
        return f"to {quarter(data[0])}, from {quarter(data[1])}"
    if types and types[0] in NUMERIC:
        size, signed = NUMERIC[types[0]]
        v = int.from_bytes(bytes(data[:size]), "little", signed=signed)
        div = fields[3]
        if "=" in div:
            names = dict(x.split("=", 1) for x in div.split(";"))
            return f"{v} ({names.get(str(v), 'not in the list')})"
        if div and div.lstrip("-").isdigit() and int(div) not in (0, 1):
            return f"{v / int(div):g}"
        return str(v)
    return ""


def report(steps, defs, wanted=None):
    out = []
    for st in steps:
        if wanted and st["n"] not in wanted:
            continue
        writes, unknown, trouble = step_events(st)
        out.append(f"### Step {st['n']}: {st['text']}\n")
        if not st["ended"]:
            out.append("*No end marker: the step was interrupted.*\n")
        if writes:
            out.append("| Target | Register | Bytes | Decoded | Before → after | Definition | ebusd writes with |")
            out.append("|---|---|---|---|---|---|---|")
            for w in writes:
                d = defs.get((int(w["dst"], 16), w["reg"]))
                value = [w["val"] & 0xFF, w["val"] >> 8]
                dec = decode(d["fields"], value) if d else ""
                was = w["was"] if w["was"] == "-" else f"0x{w['was']}"
                out.append(f"| {w['dst']} | {w['reg']} (0x{w['reg']:04x}) | `{' '.join(w['data'])}` "
                           f"({w['svc'][:2]} {w['svc'][2:]}) | {dec} | {was} → 0x{w['val']:04x} | "
                           f"{d['name'] if d else 'none'} | "
                           f"{(d['write'][:2] + ' ' + d['write'][2:]) if d and d['write'] else '—'} |")
            out.append("")
        else:
            out.append("No write.\n")
        if unknown:
            out.append("Not available in the state (answered 0x8000): " + ", ".join(
                f"{dst} register {reg}" for dst, reg in unknown) + ".\n")
        if trouble:
            out.append("Simulator notes:\n")
            out += [f"- `{t}`" for t in trouble]
            out.append("")
    return "\n".join(out)


def step_range(text):
    a, _, b = text.partition("-")
    return set(range(int(a), int(b or a) + 1))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("log")
    ap.add_argument("--tree", help="CSV tree of a release (an unpacked archive)")
    ap.add_argument("--steps", type=step_range, help="first-last, default every step in the log")
    a = ap.parse_args()
    with open(a.log, errors="replace") as f:
        steps = parse_steps(f)
    sys.stdout.write(summary(steps, a.steps) + "\n" + report(steps, load_definitions(a.tree), a.steps) + "\n")


if __name__ == "__main__":
    main()
