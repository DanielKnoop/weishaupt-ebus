#!/usr/bin/env python3
"""Report of a batch run on the tool simulator: for each step marked in its log
(scripts/toolsim.py --step-port), the writes the tool sent and the reads the state could not
answer, with the message of a release that defines the same register.

    scripts/toolsim_report.py <toolsim.log> [--tree <release CSV tree>] [--steps 1-20] [--coverage]

Prints markdown: one section per step, one table row per write (target, register, bytes,
decoded value, value before and after in the simulated state, the definition and the service
ebusd uses for it), then the registers answered "not available" and anything the simulator
could not parse. With --coverage, for a read-only run on a bench profile: per step, what the tool
asked of each device and how much of it a record answered, then per device the registers and
memory bytes the tool asked for that no record holds (the candidates for a contributor's reads).
Reads the log only; never connects to anything.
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
MEMWRITE = re.compile(r"(?P<src>[0-9a-f]{2}) (?P<dst>[0-9a-f]{2}) 5001 [0-9a-f]{2} (?P<data>(?:[0-9a-f]{2} ?)+?)\s+ACK\s+"
                      r"MEM WRITE (?P<bytes>.*)$")
UNKNOWN = re.compile(r"(?P<src>[0-9a-f]{2}) (?P<dst>[0-9a-f]{2}) (?P<svc>[0-9a-f]{4}) .*?"
                     r"unknown register (?P<reg>\d+) \(0x[0-9a-f]+\)(?: answered (?P<ans>[0-9a-f]+))?")
REQUEST = re.compile(r"^ff (?P<dst>[0-9a-f]{2}) (?P<svc>[0-9a-f]{4}) ")
READS = re.compile(r"read (?P<regs>\d+(?:,\d+)*)")
MEMORY = re.compile(r"unknown bytes(?: answered 00|, not answered): (?P<bytes>(?:\d+:[0-9a-f]{4} ?)+)")
NO_DEVICE = re.compile(r"no device at (?P<dst>[0-9a-f]{2})")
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
        m = MEMWRITE.search(text)
        if m:
            writes.append({"dst": m["dst"], "svc": "5001", "mem": m["bytes"], "data": m["data"].split()})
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
                if "mem" in w:
                    out.append(f"| {w['dst']} (master) | memory | `{' '.join(w['data'])}` (50 01) | "
                               f"{w['mem']} | | none | — |")
                    continue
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


def coverage(steps, defs, wanted=None):
    """Per step and device: requests, registers asked, registers and memory bytes not on record;
    then per device every register and memory byte asked that no record holds."""
    out = ["| Step | What | Device | Requests | Registers asked | Not on record | Memory bytes not on record |",
           "|---|---|---|---|---|---|---|"]
    missing_regs, missing_mem, absent = {}, {}, set()
    for st in steps:
        if wanted and st["n"] not in wanted:
            continue
        per = {}
        for text in st["lines"]:
            m = REQUEST.match(text)
            if not m:
                continue
            d = per.setdefault(m["dst"], {"req": 0, "regs": set(), "unknown": set(), "mem": set()})
            d["req"] += 1
            r = READS.search(text)
            if r:
                d["regs"] |= {int(x) for x in r["regs"].split(",")}
            for u in UNKNOWN.finditer(text):
                d["unknown"].add(int(u["reg"]))
            mm = MEMORY.search(text)
            if mm:
                d["mem"] |= set(mm["bytes"].split())
            if NO_DEVICE.search(text):
                absent.add(m["dst"])
        if not per:
            out.append(f"| {st['n']} | {st['text']} | — | 0 | | | |")
        for dst, d in sorted(per.items()):
            missing_regs.setdefault(dst, set()).update(d["unknown"])
            missing_mem.setdefault(dst, set()).update(d["mem"])
            out.append(f"| {st['n']} | {st['text']} | {dst} | {d['req']} | {len(d['regs'])} | "
                       f"{', '.join(str(x) for x in sorted(d['unknown'])) or '—'} | "
                       f"{len(d['mem']) or '—'} |")
    out.append("")
    out.append("**Asked by the tool, on no record:**\n")
    for dst in sorted(set(missing_regs) | set(missing_mem)):
        regs, mem = sorted(missing_regs.get(dst, ())), sorted(missing_mem.get(dst, ()))
        if not regs and not mem:
            continue
        named = [f"{r} ({defs[(int(dst, 16), r)]['name']})" if (int(dst, 16), r) in defs else str(r) for r in regs]
        out.append(f"- `{dst}`: " + "; ".join(x for x in (
            f"{len(regs)} registers: {', '.join(named)}" if regs else "",
            f"{len(mem)} memory bytes: {spans(mem)}" if mem else "") if x))
    if absent:
        out.append(f"- no device in the profile at: {', '.join(sorted(absent))}")
    return "\n".join(out) + "\n"


def spans(addresses):
    """'2:0010 2:0011 2:0012 2:0020' -> '2:0010-0012, 2:0020'."""
    keyed = sorted((int(a.split(":")[0]), int(a.split(":")[1], 16)) for a in addresses)
    out, start, prev = [], None, None
    for k in keyed + [(None, None)]:
        if prev and k[0] == prev[0] and k[1] == prev[1] + 1:
            prev = k
            continue
        if start:
            out.append(f"{start[0]}:{start[1]:04x}" + (f"-{prev[1]:04x}" if prev != start else ""))
        start = prev = k
    return ", ".join(out)


def step_range(text):
    a, _, b = text.partition("-")
    return set(range(int(a), int(b or a) + 1))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("log")
    ap.add_argument("--tree", help="CSV tree of a release (an unpacked archive)")
    ap.add_argument("--steps", type=step_range, help="first-last, default every step in the log")
    ap.add_argument("--coverage", action="store_true", help="what a record answered, per step and device")
    a = ap.parse_args()
    with open(a.log, errors="replace") as f:
        steps = parse_steps(f)
    if a.coverage:
        sys.stdout.write(coverage(steps, load_definitions(a.tree), a.steps))
        return
    sys.stdout.write(summary(steps, a.steps) + "\n" + report(steps, load_definitions(a.tree), a.steps) + "\n")


if __name__ == "__main__":
    main()
