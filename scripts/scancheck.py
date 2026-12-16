#!/usr/bin/env python3
"""Scan selection of the lot files, checked in ebusd's own scan mode.

    scripts/scancheck.py <cfg tree> --ebusd <binary> [--lot wolf]

--checkconfig and the fixtures load every lot file at once, modes in which ebusd skips its
duplicate check (--checkconfig) or does not resolve conditions (--scanconfig=off with
--inject=stop). A real installation loads one file per address after a scan, and there ebusd
refuses a message whose source, target and ID are already taken by an unconditional or an
available message, unless both are conditional, and stops reading that file at that line
(MessageMap::add, RESULT_ERR_DUPLICATE); it resolves the conditions after each file it loads, and
decodes a received telegram with the first available message of its key.

This check builds the scan answer each lot file is selected by (manufacturer Kromschroeder,
identification W, the software and hardware of its name) and, for every combination of the
addresses that have several files, with and without the system manager (MANAGERS), has ebusd
(no bus) load the files a scan would. It then injects the status broadcast from 0xf1 and reads
which message took it. It fails when a file other than the expected one is loaded at an address,
when a file is cut short, or when the status broadcast goes to another message than the one of
that installation: the system manager's where it answered (it sends the broadcast then),
otherwise the one of the file loaded for the automat, otherwise the message of the broadcast file
without a fixed source (KaStatus).

Nothing is sent to a bus.
"""
import argparse
import csv
import itertools
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time

NAME = re.compile(r"(?P<zz>[0-9a-f]{2})\.w\.(?P<circuit>[^.]+)(?:\.SW(?P<sw>\d{4}))?(?:\.HW(?P<hw>\d{4}))?\.csv")
LOADED = re.compile(r"read scan config file (?:\S+/)?(\S+\.csv) for ID")
ERROR = re.compile(r"error reading scan config file (?:\S+/)?(\S+\.csv) .*?:(\d+): ERR: (.*)")
COND_DEF = re.compile(r"^\*\[([^\]=]+)\],scan,,,,MF,([0-9a-f]{2})$", re.I)
COND_PREFIX = re.compile(r"^((?:\[[^\]]*\])+)")

# The status the automat or the system manager broadcasts every 10 to 30 s (50 0a from 0xf1 to
# 0xfe), and one telegram of it: a WTC-OB without manager (evidence/wtc-ob-third-party-reads.md),
# which every layout of the lot decodes.
STATUS_KEY = ("f1", "fe", "500a")
STATUS_TELEGRAM = "f1fe500a0d010000420054ff6c0009b30733/"
# Circuits of a system manager: where one answers the scan, it sends the status broadcast from
# 0xf1 (evidence/status-broadcast-owner.md). Each run is made with and without it.
MANAGERS = ("ka",)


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


def rows(path):
    """(conditions, cells) of the message rows of a CSV file; conditions: the names, lower case."""
    out = []
    with open(path, newline="", encoding="utf-8") as f:
        for cells in csv.reader(f):
            if not cells or cells[0].startswith(("*", "#", "type")) or len(cells) < 9:
                continue
            m = COND_PREFIX.match(cells[0])
            conds = re.findall(r"\[([^\]=]+)", m.group(1).lower()) if m else []
            out.append((conds, [cells[0][m.end():] if m else cells[0]] + cells[1:]))
    return out


def condition_addresses(path):
    """{condition name: address} of the scan conditions a CSV file defines."""
    out = {}
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    for line in lines:
        m = COND_DEF.match(line)
        if m:
            out[m.group(1).lower()] = m.group(2).lower()
    return out


def status_messages(lot):
    """Messages of the status broadcast from 0xf1: [(file, circuit, name, condition addresses)];
    the circuit is the one of the row, else of the file name (broadcast for the broadcast file)."""
    out = []
    for name in sorted(os.listdir(lot)):
        if not name.endswith(".csv"):
            continue
        path = os.path.join(lot, name)
        where = condition_addresses(path)
        m = NAME.fullmatch(name)
        for conds, c in rows(path):
            if not c[0].startswith("u") or (c[6].lower(), (c[7] + c[8]).lower()) != STATUS_KEY[1:]:
                continue
            if c[5].lower() not in ("", STATUS_KEY[0]):
                continue
            circuit = (c[1] or (m["circuit"] if m else name[:-4])).lower()
            out.append((name, circuit, c[3], c[5].lower(), {where.get(x, "?") for x in conds}))
    return out


def expected_status(statuses, picked):
    """circuit/name of the message that should take the status broadcast where the files `picked`
    (names) are loaded after a scan: the system manager's where it answers (it sends the
    broadcast then), else the one of the automat's file, else the one without a fixed source."""
    circuits = {NAME.fullmatch(n)["circuit"] for n in picked}
    for circuit in MANAGERS:
        if circuit in circuits:
            for _, c, msg, qq, _ in statuses:
                if c == circuit and qq:
                    return f"{c}/{msg}"
    for name, c, msg, qq, _ in statuses:
        if c in circuits and qq:
            return f"{c}/{msg}"
    for name, c, msg, qq, conds in statuses:
        if not NAME.fullmatch(name) and not qq and not conds:
            return f"{c}/{msg}"
    return None


def last_line(path):
    with open(path, encoding="utf-8") as f:
        lines = [l for l in f.read().splitlines() if l.strip()]
    return len(lines), lines[-1].split(",")[3] if lines else ""


def ask(sock, command):
    """One command over ebusd's TCP port; the answer, without its closing empty line."""
    sock.sendall(command.encode() + b"\n")
    data = b""
    while not data.endswith(b"\n\n"):
        chunk = sock.recv(65536)
        if not chunk:
            break
        data += chunk
    return data.decode(errors="replace").strip()


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def run(binary, cfg, injects):
    """Starts ebusd without a bus in scan mode, the scan answers injected, then injects the status
    broadcast once the files are loaded. Returns (log, circuit/name of the message holding it)."""
    opts = ["-f", "--scanconfig", "-d", "/dev/null", "--enablehex", "--log=all:notice", "--inject"]
    port = free_port()
    if sys.platform.startswith("linux") and os.access(binary, os.X_OK):
        cmd = [binary, f"--configpath={cfg}", f"--port={port}"] + opts
    else:
        cmd = ["docker", "run", "--rm", "-p", f"127.0.0.1:{port}:8888", "-v", f"{os.path.abspath(binary)}:/ebusd:ro",
               "-v", f"{cfg}:/cfg:ro", "debian:trixie-slim", "/ebusd", "--configpath=/cfg"] + opts
    with tempfile.TemporaryFile("w+") as log:
        p = subprocess.Popen(cmd + injects, stdout=log, stderr=subprocess.STDOUT, text=True)
        holder = None
        try:
            sock = None
            for _ in range(60):
                try:
                    sock = socket.create_connection(("127.0.0.1", port), timeout=10)
                    if ask(sock, "info").startswith("version"):
                        break
                except OSError:
                    pass
                if sock:
                    sock.close()
                    sock = None
                time.sleep(0.5)
            if sock:
                time.sleep(2)  # the scan files load right after the start
                ask(sock, f"inject {STATUS_TELEGRAM}")
                found = ask(sock, "find -d -p Status")
                holder = [f"{l.split()[0].lower()}/{l.split()[1]}" for l in found.splitlines()
                          if " = " in l and l.split()[1] in ("Status", "KaStatus")]
                sock.close()
        finally:
            p.terminate()
            try:
                p.wait(timeout=30)
            except subprocess.TimeoutExpired:
                p.kill()
        log.seek(0)
        return log.read(), holder


def check(tree, binary, lot="wolf"):
    """Returns (number of runs, problems)."""
    files = lot_files(os.path.join(tree, lot))
    statuses = status_messages(os.path.join(tree, lot))
    optional = sorted(zz for zz, fs in files.items() if any(NAME.fullmatch(f[0])["circuit"] in MANAGERS for f in fs))
    bad, n = [], 0
    with tempfile.TemporaryDirectory() as tmp:
        cfg = os.path.join(tmp, "cfg")
        os.makedirs(cfg)
        for name in os.listdir(tree):
            if name.endswith(".csv"):
                shutil.copy(os.path.join(tree, name), cfg)
        shutil.copytree(os.path.join(tree, lot), os.path.join(cfg, "kromschroeder"))
        for combo in combinations(files):
            for k in range(len(optional) + 1):
                for left_out in itertools.combinations(optional, k):
                    pick = {zz: f for zz, f in combo.items() if zz not in left_out}
                    n += 1
                    injects = [f"ff{zz}070400/{answer(sw, hw)}" for zz, (_, sw, hw) in pick.items()]
                    log, holder = run(binary, cfg, injects)
                    loaded = set(LOADED.findall(log))
                    label = (" + ".join(name for name, _, _ in pick.values() if len(files[name[:2]]) > 1) or "all") \
                        + "".join(f", no {zz}" for zz in left_out)
                    for zz, (name, _, _) in pick.items():
                        if name not in loaded and not any(e[0] == name for e in ERROR.findall(log)):
                            bad.append(f"{label}: {name} not loaded for its own scan answer")
                    for name, line, err in ERROR.findall(log):
                        count, _ = last_line(os.path.join(cfg, "kromschroeder", name))
                        bad.append(f"{label}: {name} cut at line {line} of {count}: {err}")
                    want = expected_status(statuses, {name for name, _, _ in pick.values()})
                    if holder != [want]:
                        bad.append(f"{label}: the status broadcast from f1 goes to {', '.join(holder or ['nothing'])}, "
                                   f"expected {want}")
    return n, bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tree")
    ap.add_argument("--ebusd", required=True)
    ap.add_argument("--lot", default="wolf")
    a = ap.parse_args()
    n, bad = check(a.tree, a.ebusd, a.lot)
    if bad:
        print(f"scan selection: FAIL, {len(bad)} problems in {n} runs")
        for b in bad:
            print("  " + b)
        return 1
    print(f"scan selection: ok, {n} runs, no file cut, the status broadcast from f1 decoded as expected")
    return 0


if __name__ == "__main__":
    sys.exit(main())
