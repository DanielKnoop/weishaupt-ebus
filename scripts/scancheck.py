#!/usr/bin/env python3
"""Scan selection of the lot files, checked in ebusd's own scan mode.

    scripts/scancheck.py <cfg tree> --ebusd <binary> [--lot wolf]

--checkconfig and the fixtures load every lot file at once (--scanconfig=off), a mode in which
ebusd skips its duplicate check. A real installation loads one file per address after a scan,
and there ebusd refuses a message whose source, target and ID are already loaded and stops
reading that file at that line (MessageMap::add, RESULT_ERR_DUPLICATE). This check builds the
scan answer each lot file is selected by (manufacturer Kromschroeder, identification W, the
software and hardware of its name), injects one answer per address for every combination of the
addresses that have several files, and has ebusd (no bus, --inject=stop) load the files a scan
would. It fails when a file other than the expected one is loaded at an address, or when a file
is cut short, except where KNOWN allows it: a message refused on the last line of its file.

Nothing is sent to a bus.
"""
import argparse
import itertools
import os
import re
import shutil
import subprocess
import sys
import tempfile

# Refusals accepted: (file, message) of a message that is the last line of its file on purpose.
# ka/Status shares source 0xf1, target and ID with Status of 08.w.ga12, 08.w.ga315 and 08.w.ob,
# whose file ebusd loads first (evidence/status-broadcast-owner.md).
KNOWN = {("15.w.ka.csv", "Status")}

NAME = re.compile(r"(?P<zz>[0-9a-f]{2})\.w\.(?P<circuit>[^.]+)(?:\.SW(?P<sw>\d{4}))?(?:\.HW(?P<hw>\d{4}))?\.csv")
LOADED = re.compile(r"read scan config file (?:\S+/)?(\S+\.csv) for ID")
ERROR = re.compile(r"error reading scan config file (?:\S+/)?(\S+\.csv) .*?:(\d+): ERR: (.*)")


def answer(sw, hw):
    """Scan answer (data of 07 04) of a Kromschroeder device with identification W."""
    return "0a" + "50" + "5720202020" + (sw or "0000") + (hw or "0000")


def lot_files(lot):
    files = {}
    for name in sorted(os.listdir(lot)):
        m = NAME.fullmatch(name)
        if m:
            files.setdefault(m["zz"], []).append((name, m["sw"], m["hw"]))
    return files


def combinations(files):
    addrs = sorted(files)
    for pick in itertools.product(*(files[a] for a in addrs)):
        yield dict(zip(addrs, pick))


def last_line(path):
    lines = [l for l in open(path, encoding="utf-8").read().splitlines() if l.strip()]
    return len(lines), lines[-1].split(",")[3] if lines else ""


def run(binary, cfg, injects):
    opts = ["-f", "--scanconfig", "-d", "/dev/null", "--inject=stop", "--log=all:notice"]
    if sys.platform.startswith("linux") and os.access(binary, os.X_OK):
        cmd = [binary, f"--configpath={cfg}"] + opts
    else:
        cmd = ["docker", "run", "--rm", "-v", f"{os.path.abspath(binary)}:/ebusd:ro", "-v", f"{cfg}:/cfg:ro",
               "debian:trixie-slim", "/ebusd", "--configpath=/cfg"] + opts
    p = subprocess.run(cmd + injects, capture_output=True, text=True, timeout=120)
    return p.stdout + p.stderr


def check(tree, binary, lot="wolf"):
    """Returns (number of combinations, problems, known refusals seen)."""
    files = lot_files(os.path.join(tree, lot))
    bad, known, n = [], set(), 0
    with tempfile.TemporaryDirectory() as tmp:
        cfg = os.path.join(tmp, "cfg")
        os.makedirs(cfg)
        for name in os.listdir(tree):
            if name.endswith(".csv"):
                shutil.copy(os.path.join(tree, name), cfg)
        shutil.copytree(os.path.join(tree, lot), os.path.join(cfg, "kromschroeder"))
        for combo in combinations(files):
            n += 1
            injects = [f"ff{zz}070400/{answer(sw, hw)}" for zz, (_, sw, hw) in combo.items()]
            log = run(binary, cfg, injects)
            loaded = set(LOADED.findall(log))
            label = " + ".join(name for name, _, _ in combo.values() if len(files[name[:2]]) > 1) or "all"
            for zz, (name, _, _) in combo.items():
                if name not in loaded and not any(e[0] == name for e in ERROR.findall(log)):
                    bad.append(f"{label}: {name} not loaded for its own scan answer")
            for name, line, err in ERROR.findall(log):
                count, msg = last_line(os.path.join(cfg, "kromschroeder", name))
                if int(line) == count and (name, msg) in KNOWN:
                    known.add(f"{name} {msg}")
                else:
                    bad.append(f"{label}: {name} cut at line {line} of {count}: {err}")
    return n, bad, sorted(known)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tree")
    ap.add_argument("--ebusd", required=True)
    ap.add_argument("--lot", default="wolf")
    a = ap.parse_args()
    n, bad, known = check(a.tree, a.ebusd, a.lot)
    if bad:
        print(f"scan selection: FAIL, {len(bad)} problems in {n} combinations")
        for b in bad:
            print("  " + b)
        return 1
    print(f"scan selection: ok, {n} combinations"
          + (f"; refused as known, last line of its file: {', '.join(known)}" if known else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
