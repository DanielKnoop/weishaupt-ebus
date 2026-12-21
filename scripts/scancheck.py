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

The fork's own files outside the lot folder (any other folder of the tree with files named
ZZ.<ID>.<circuit>[.SWxxxx][.HWxxxx].csv, such as tem/) get one run each: the scan answer of their
folder's manufacturer (its code from the manufacturer list of the root broadcast.csv), their ID
(any five characters when the name has none), software and hardware, with the files of the lot
at the other addresses. The check fails when such a file is not loaded or is cut short.

Without ebusd, every per-address file (lot and own) is also checked for a message that reads the
identification (07 04, no further ID byte) from its own address or from any address: ebusd adds
its own message of that key for every address it scans (MessageMap::getScanMessage) before it
loads the file, so such a file is always refused ("duplicate ID") on an installation, while
--checkconfig, which scans nothing, accepts it.

A lot file whose messages carry a condition on the scan's own software or hardware (the remote
control WCM-FB's hypotheses in 35.w.fs1 and 75.w.fs2, `[id_hw=0]`: hardware 0000) is also tried
with each value those conditions test, as another answer at its address: the same file must be
loaded, and the messages of that condition must be available (ebusd's `find`, every level) exactly
where the answer matches it.

The runs go through a pool (CHECK_JOBS at a time, default the number of processors, at most 8);
the problems are reported in the order of the runs. Each container gets a port Docker chooses and
a unique name with the label weishaupt-scancheck.session, so that two checks running at once do
not meet; the containers of a check that is stopped (SIGTERM, SIGHUP) are removed, and those of a
check killed outright (label weishaupt-scancheck.started) by the next check, after 10 minutes.

Nothing is sent to a bus.
"""
import argparse
import concurrent.futures
import csv
import itertools
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import uuid

NAME = re.compile(r"(?P<zz>[0-9a-f]{2})\.w\.(?P<circuit>[^.]+)(?:\.SW(?P<sw>\d{4}))?(?:\.HW(?P<hw>\d{4}))?\.csv")
# Any scan file: ZZ.<ID>.<circuit>[.SWxxxx][.HWxxxx].csv (ID empty: every ID).
SCAN_NAME = re.compile(r"(?P<zz>[0-9a-f]{2})\.(?P<id>[^.]*)\.(?P<circuit>[^.]+)(?:\.SW(?P<sw>\d{4}))?(?:\.HW(?P<hw>\d{4}))?\.csv")
# Paths as ebusd logs them, relative to the config path (kromschroeder/08.w.ob.HW5103.csv).
LOADED = re.compile(r"read scan config file (\S+\.csv) for ID")
ERROR = re.compile(r"error reading scan config file (\S+\.csv) .*?:(\d+): ERR: (.*)")
LOT_FOLDER = "kromschroeder"
COND_DEF = re.compile(r"^\*\[([^\]=]+)\],scan,,,,MF,([0-9a-f]{2})$", re.I)
COND_PREFIX = re.compile(r"^((?:\[[^\]]*\])+)")
# A condition on the scan answer of the file's own address (no address): *[id_hw],scan,,,,HW
SCAN_COND_DEF = re.compile(r"^\*\[([^\]=]+)\],scan,,,,(SW|HW)$", re.I)

# The status the automat or the system manager broadcasts every 10 to 30 s (50 0a from 0xf1 to
# 0xfe), and one telegram of it: a WTC-OB without manager (evidence/wtc-ob-third-party-reads.md),
# which every layout of the lot decodes.
STATUS_KEY = ("f1", "fe", "500a")
STATUS_TELEGRAM = "f1fe500a0d010000420054ff6c0009b30733/"
# Circuits of a system manager: where one answers the scan, it sends the status broadcast from
# 0xf1 (evidence/status-broadcast-owner.md). Each run is made with and without it.
MANAGERS = ("ka",)


def answer(sw, hw, mf="50", ident="W    "):
    """Scan answer (data of 07 04): manufacturer code, five ID characters, software, hardware.
    Default: a Kromschroeder device with identification W. A file without HW in its name gets
    hardware ff ff, the answer of the FS 2.0 room units, modules and system manager: ebusd reads
    it as 65535, which no file name can carry, so a file keyed HWxxxx at the same address does
    not take the answer meant for the unkeyed file, and a condition on hardware 0000 is not met."""
    return "0a" + mf + ident.ljust(5)[:5].encode("ascii").hex() + (sw or "0000") + (hw or "ffff")


def manufacturers(tree):
    """{folder name: manufacturer code (hex)} from the value list of the identification message
    of the root broadcast.csv (16=TEM: tem -> 10), the folder ebusd searches after a scan."""
    out = {}
    path = os.path.join(tree, "broadcast.csv")
    if not os.path.exists(path):
        return out
    for _, c in rows(path):
        if (c[7] + c[8]).lower() == "0704" and len(c) > 12:
            for pair in c[12].split(";"):
                code, _, name = pair.partition("=")
                if code.strip().isdigit() and name:
                    out.setdefault(name.strip().lower(), f"{int(code):02x}")
    return out


def own_files(tree, lot):
    """[(folder, file name, zz, id, sw, hw)] of the scan files in the tree's folders other than the lot."""
    out = []
    for folder in sorted(os.listdir(tree)):
        if folder == lot or not os.path.isdir(os.path.join(tree, folder)):
            continue
        for name in sorted(os.listdir(os.path.join(tree, folder))):
            m = SCAN_NAME.fullmatch(name)
            if m:
                out.append((folder, name, m["zz"], m["id"], m["sw"], m["hw"]))
    return out


def identification_clashes(path):
    """Messages of a per-address file that read the identification (07 04, no further ID byte)
    from the file's own address or from any address: ebusd's own scan message has that key for
    every scanned address, so ebusd refuses the file there. [(line number, name)]."""
    m = SCAN_NAME.fullmatch(os.path.basename(path))
    if not m:
        return []
    out = []
    with open(path, newline="", encoding="utf-8") as f:
        for n, cells in enumerate(csv.reader(f), 1):
            if not cells or cells[0].startswith(("*", "#", "type")) or len(cells) < 9:
                continue
            kind = COND_PREFIX.sub("", cells[0]).lower()
            if kind.startswith(("r", "w")) and (cells[7] + cells[8]).lower() == "0704" \
                    and cells[6].lower() in ("", m["zz"]):
                out.append((n, cells[3]))
    return out


def own_conditions(path):
    """{(field, value): {message names}} of the rows of a CSV file conditioned on the scan answer of
    the file's own address (field SW or HW, value as four digits). A value other than plain digits
    (a list, a range) raises ValueError: no answer is built for it."""
    fields = {}
    with open(path, encoding="utf-8") as f:
        for line in f.read().splitlines():
            m = SCAN_COND_DEF.match(line)
            if m:
                fields[m.group(1).lower()] = m.group(2).upper()
    out = {}
    if not fields:
        return out
    with open(path, newline="", encoding="utf-8") as f:
        for cells in csv.reader(f):
            if not cells or cells[0].startswith(("*", "#", "type")) or len(cells) < 4:
                continue
            m = COND_PREFIX.match(cells[0])
            for name, value in re.findall(r"\[([^\]=]+)=([^\]]*)\]", m.group(1)) if m else []:
                field = fields.get(name.lower())
                if field is None:
                    continue
                if not value.isdigit():
                    raise ValueError(f"{os.path.basename(path)}: {cells[3]}: [{name}={value}], only a plain number "
                                     "is tried")
                out.setdefault((field, value.zfill(4)), set()).add(cells[3])
    return out


def lot_files(lot):
    """{zz: [(file name, sw, hw, variant)]}: each file with the software and hardware of its name,
    and once more for each value its own scan conditions test (variant "HW0000"), that value in
    the answer."""
    files = {}
    for name in sorted(os.listdir(lot)):
        m = NAME.fullmatch(name)
        if m:
            files.setdefault(m["zz"], []).append((name, m["sw"], m["hw"], ""))
            for field, value in sorted(own_conditions(os.path.join(lot, name))):
                sw, hw = (value, m["hw"]) if field == "SW" else (m["sw"], value)
                files[m["zz"]].append((name, sw, hw, f"{field}{value}"))
    return files


def entry_label(entry):
    name, _, _, variant = entry
    return f"{name} at {variant}" if variant else name


def condition_problems(answers, lot, pick, label):
    """Messages conditioned on the scan answer of their own file's address that are available
    where the answer does not meet the condition, or missing where it does (`answers`: zz -> the
    answer of `find -f -l * -c <circuit>`)."""
    bad = []
    for zz, (name, sw, hw, _) in pick.items():
        conds = own_conditions(os.path.join(lot, name))
        if not conds:
            continue
        found = {line.split(",")[2] for line in (answers.get(zz) or "").splitlines() if line.count(",") > 2}
        for (field, value), names in sorted(conds.items()):
            met = (hw if field == "HW" else sw) == value
            wrong = sorted(names - found) if met else sorted(names & found)
            if wrong:
                bad.append(f"{label}: {len(wrong)} messages of [{field}={value}] in {name} "
                           f"{'missing' if met else 'available'} at {zz} ({', '.join(wrong[:3])}"
                           f"{', ...' if len(wrong) > 3 else ''})")
    return bad


def combinations(files):
    addrs = sorted(files)
    for pick in itertools.product(*(files[a] for a in addrs)):
        yield dict(zip(addrs, pick, strict=False))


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
    for _name, c, msg, qq, _ in statuses:
        if c in circuits and qq:
            return f"{c}/{msg}"
    for name, c, msg, qq, conds in statuses:
        if not NAME.fullmatch(name) and not qq and not conds:
            return f"{c}/{msg}"
    return None


def last_line(path):
    with open(path, encoding="utf-8") as f:
        lines = [line for line in f.read().splitlines() if line.strip()]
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


SESSION_LABEL = "weishaupt-scancheck.session"
SESSION = uuid.uuid4().hex[:12]
_ports_lock = threading.Lock()
_ports_used = set()


def free_port():
    """A free local port for a native ebusd, never the same twice in this process."""
    with _ports_lock:
        while True:
            with socket.socket() as s:
                s.bind(("127.0.0.1", 0))
                port = s.getsockname()[1]
            if port not in _ports_used:
                _ports_used.add(port)
                return port


def docker_port(name, p):
    """The local port Docker gave the container's 8888, or None once the container is gone."""
    for _ in range(120):
        if p.poll() is not None:
            return None
        q = subprocess.run(["docker", "port", name, "8888/tcp"], capture_output=True, text=True)
        m = re.search(r"127\.0\.0\.1:(\d+)", q.stdout)
        if m:
            return int(m.group(1))
        time.sleep(0.25)
    return None


STARTED_LABEL = "weishaupt-scancheck.started"
STALE = 600  # s: a run takes seconds; an older container is left by a check that was killed


def remove_session_containers():
    """Removes the containers of this check. Repeated until two sweeps in a row find none: a
    container whose docker run was under way at the first sweep is created after it."""
    quiet = 0
    for _ in range(20):
        p = subprocess.run(["docker", "ps", "-aq", "--filter", f"label={SESSION_LABEL}={SESSION}"],
                           capture_output=True, text=True)
        ids = p.stdout.split()
        if ids:
            quiet = 0
            subprocess.run(["docker", "rm", "-f", *ids], capture_output=True)
        else:
            quiet += 1
            if quiet == 2:
                return
        time.sleep(1)


def remove_stale_containers(now=None):
    """Removes the scan check containers started more than STALE seconds ago (by a check killed
    outright); younger ones may belong to a check of another session."""
    now = now or time.time()
    p = subprocess.run(["docker", "ps", "-a", "--filter", f"label={STARTED_LABEL}",
                        "--format", "{{.ID}} {{.Label \"" + STARTED_LABEL + "\"}}"], capture_output=True, text=True)
    old = [cid for cid, _, started in (line.partition(" ") for line in p.stdout.splitlines())
           if started.isdigit() and now - int(started) > STALE]
    if old:
        subprocess.run(["docker", "rm", "-f", *old], capture_output=True)


_tmp_dirs = []


def _exit_on_signal(signum, _frame):
    """Stopped: the containers of this check and its config copy go, then the process, at once
    (sys.exit would wait for the runs of the pool)."""
    remove_session_containers()
    for d in _tmp_dirs:
        shutil.rmtree(d, ignore_errors=True)
    os._exit(128 + signum)


def run(binary, cfg, injects, queries=None):
    """Starts ebusd without a bus in scan mode, the scan answers injected, then injects the status
    broadcast once the files are loaded. Returns (log, circuit/name of the message holding it, and
    the answers to `queries`: {key: command})."""
    opts = ["-f", "--scanconfig", "-d", "/dev/null", "--enablehex", "--log=all:notice", "--inject"]
    name = None
    if sys.platform.startswith("linux") and os.access(binary, os.X_OK):
        port = free_port()
        cmd = [binary, f"--configpath={cfg}", f"--port={port}"] + opts
    else:
        port = None
        name = f"scancheck-{SESSION}-{uuid.uuid4().hex[:8]}"
        cmd = ["docker", "run", "--rm", "--name", name, "--label", f"{SESSION_LABEL}={SESSION}",
               "--label", f"{STARTED_LABEL}={int(time.time())}",
               "-p", "127.0.0.1::8888", "-v", f"{os.path.abspath(binary)}:/ebusd:ro",
               "-v", f"{cfg}:/cfg:ro", "debian:trixie-slim", "/ebusd", "--configpath=/cfg"] + opts
    with tempfile.TemporaryFile("w+") as log:
        p = subprocess.Popen(cmd + injects, stdout=log, stderr=subprocess.STDOUT, text=True)
        holder, answers = None, {}
        try:
            if name:
                port = docker_port(name, p)
            sock = None
            for _ in range(60 if port else 0):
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
                holder = [f"{line.split()[0].lower()}/{line.split()[1]}" for line in found.splitlines()
                          if " = " in line and line.split()[1] in ("Status", "KaStatus")]
                answers = {key: ask(sock, command) for key, command in (queries or {}).items()}
                sock.close()
        finally:
            p.terminate()
            try:
                p.wait(timeout=30)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
            if name:
                subprocess.run(["docker", "rm", "-f", name], capture_output=True)
        log.seek(0)
        return log.read(), holder, answers


def static_problems(tree, lot):
    """Problems found without ebusd: identification reads in per-address files."""
    bad = []
    paths = [(LOT_FOLDER, os.path.join(tree, lot, n)) for n in sorted(os.listdir(os.path.join(tree, lot)))]
    paths += [(folder, os.path.join(tree, folder, name)) for folder, name, *_ in own_files(tree, lot)]
    for folder, path in paths:
        for line, name in identification_clashes(path):
            bad.append(f"{folder}/{os.path.basename(path)}:{line}: {name} reads 07 04 from the file's own address, "
                       "which ebusd's scan message already holds: the file is refused after a scan")
    return bad


def problems(log, cfg, picked, label):
    """Files of `picked` (paths relative to cfg) not loaded, and every file cut short."""
    bad = []
    loaded = set(LOADED.findall(log))
    errors = ERROR.findall(log)
    for rel in picked:
        if rel not in loaded and not any(e[0] == rel for e in errors):
            bad.append(f"{label}: {rel} not loaded for its own scan answer")
    for rel, line, err in errors:
        count, _ = last_line(os.path.join(cfg, rel))
        bad.append(f"{label}: {rel} cut at line {line} of {count}: {err}")
    return bad


def default_jobs():
    try:
        return max(1, int(os.environ.get("CHECK_JOBS", "")))
    except ValueError:
        return min(8, os.cpu_count() or 2)


def check(tree, binary, lot="wolf", jobs=None):
    """Returns (number of runs, problems)."""
    jobs = jobs or default_jobs()
    try:
        files = lot_files(os.path.join(tree, lot))
    except ValueError as err:
        return 0, [str(err)]
    statuses = status_messages(os.path.join(tree, lot))
    optional = sorted(zz for zz, fs in files.items() if any(NAME.fullmatch(f[0])["circuit"] in MANAGERS for f in fs))
    own = own_files(tree, lot)
    codes = manufacturers(tree)
    bad, n = static_problems(tree, lot), 0
    with tempfile.TemporaryDirectory() as tmp:
        _tmp_dirs.append(tmp)
        cfg = os.path.join(tmp, "cfg")
        os.makedirs(cfg)
        for name in os.listdir(tree):
            if name.endswith(".csv"):
                shutil.copy(os.path.join(tree, name), cfg)
        shutil.copytree(os.path.join(tree, lot), os.path.join(cfg, LOT_FOLDER))
        for folder in sorted({o[0] for o in own}):
            shutil.copytree(os.path.join(tree, folder), os.path.join(cfg, folder))
        # The runs: (label, injects, files that must load, files the status holder follows).
        runs = []
        for folder, name, zz, ident, sw, hw in own:
            # One run per own file: its scan answer, the first combination of the lot at the other
            # addresses (a device of another manufacturer takes its address).
            label = f"{folder}/{name}"
            if folder not in codes:
                runs.append((label, None, None, None, None, None))
                continue
            pick = {a: f for a, f in next(combinations(files), {}).items() if a != zz}
            injects = [f"ff{a}070400/{answer(s, h)}" for a, (_, s, h, _) in pick.items()]
            injects.append(f"ff{zz}070400/{answer(sw, hw, codes[folder], ident or '00000')}")
            runs.append((label, injects, [f"{LOT_FOLDER}/{f[0]}" for f in pick.values()] + [label],
                         {f[0] for f in pick.values()}, None, None))
        for combo in combinations(files):
            for k in range(len(optional) + 1):
                for left_out in itertools.combinations(optional, k):
                    pick = {zz: f for zz, f in combo.items() if zz not in left_out}
                    injects = [f"ff{zz}070400/{answer(sw, hw)}" for zz, (_, sw, hw, _) in pick.items()]
                    queries = {zz: f"find -f -l * -c {NAME.fullmatch(e[0])['circuit']}" for zz, e in pick.items()
                               if any(v[3] for v in files[zz])}
                    label = (" + ".join(entry_label(e) for zz, e in pick.items() if len(files[zz]) > 1) or "all") \
                        + "".join(f", no {zz}" for zz in left_out)
                    runs.append((label, injects, [f"{LOT_FOLDER}/{e[0]}" for e in pick.values()],
                                 {e[0] for e in pick.values()}, queries, pick))

        def one(r):
            label, injects, must, picked, queries, pick = r
            if injects is None:
                return [f"{label}: no manufacturer named {label.split('/')[0]} in broadcast.csv, scan answer unknown"]
            log, holder, answers = run(binary, cfg, injects, queries)
            out = problems(log, cfg, must, label)
            if pick is not None:
                out += condition_problems(answers, os.path.join(tree, lot), pick, label)
            want = expected_status(statuses, picked)
            if holder != [want]:
                out.append(f"{label}: the status broadcast from f1 goes to {', '.join(holder or ['nothing'])}, "
                           f"expected {want}")
            return out

        n = len(runs)
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
            for out in pool.map(one, runs):
                bad += out
    return n, bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tree")
    ap.add_argument("--ebusd", required=True)
    ap.add_argument("--lot", default="wolf")
    ap.add_argument("--jobs", type=int, help="runs at a time (default CHECK_JOBS, else the processors, at most 8)")
    a = ap.parse_args()
    for sig in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, _exit_on_signal)
    if not sys.platform.startswith("linux"):
        remove_stale_containers()
    n, bad = check(a.tree, a.ebusd, a.lot, a.jobs)
    if bad:
        print(f"scan selection: FAIL, {len(bad)} problems in {n} runs")
        for b in bad:
            print("  " + b)
        return 1
    print(f"scan selection: ok, {n} runs, no file cut, the status broadcast from f1 decoded as expected")
    return 0


if __name__ == "__main__":
    sys.exit(main())
