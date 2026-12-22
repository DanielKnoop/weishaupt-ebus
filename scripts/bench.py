#!/usr/bin/env python3
"""Test bench: whole installations we do not have, run end to end against a release.

    scripts/bench.py <release archive or CSV tree> [--profile P ...] [--ebusd stock|fork|<binary> ...]
                     [--jobs N] [--no-cache] [--select all|affected]
                     [--bridge <weishaupt2mqtt checkout> --metadata <metadata.json>] [--json FILE]

For every profile under bench/profiles/ (or the ones given) and every run of it, the bench
1. starts the simulated adapter of scripts/busim.py with the installation of the profile;
2. starts ebusd in Docker on the release, connected to that adapter as to a network adapter
   (`--device=enh:…`), in the scan mode of the run (`--scanconfig`, or `--scanconfig=08`), with
   the other options the add-on uses: stock `john30/ebusd:v26.1` (default) or the fork's build;
3. waits until the scan has settled, then checks
   - files: which scan file ebusd loaded at each address the run names ("" = none),
   - scanned: the addresses whose identification ebusd read, with the manufacturer it gives,
   - no file cut short (`error reading scan config file`), the line ebusd gives,
   - reads: every read the profile can answer (fixtures of the circuits of its devices) read by
     ebusd itself (`read -f -v`), decoded to the value of the evidence record; ebusd is granted
     the user level service (READ_LEVELS) so that the alternate paths, which have fixtures, are
     read too (a hypothesis has none, an install write line is not read),
   - the status broadcast from f1 decoded by the message the run names, and by it only;
   a run whose only fault is an expected file that ebusd's scan did not load (an intermittent
   miss of the bench) is run again, twice at most, each attempt checked in full and logged with
   its cause; the summary counts these scan retries;
4. with --bridge, runs the weishaupt2mqtt bridge of that checkout and Mosquitto against the same
   ebusd, and checks `bridge/info` and the published state (scripts/bench_bridge.py).

The runs of every build given go to one pool of worker processes (--jobs, BENCH_JOBS). A run whose
key (CSV tree, profile, fixtures, ebusd build, bench code) passed before is reported as cached and
not run again (scripts/bench_cache.py; --no-cache, BENCH_CACHE=0); with --select affected, a run
that no CSV file changed since its last pass can reach is skipped. docs/bench.md, "Speed".

Exit 1 when a check fails. Nothing is sent to a real bus: the adapter is simulated, on the
loopback interface; ebusd runs in a container that sees only it.

EBUSD_STOCK_IMAGE  default john30/ebusd:v26.1
EBUSD_FORK_BINARY  default out/ebusd-v26.1-weishaupt.2-<arch> of the workbench (as scripts/check.sh)
BENCH_EARLY_SETTLE=0  no early stop of the settle (early_stop)
"""
import argparse
import glob
import json
import os
import platform
import re
import shutil
import signal
import socket
import subprocess
import sys
import tarfile
import tempfile
import time
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import busim  # noqa: E402

ROOT = os.path.dirname(HERE)
PROFILES = os.path.join(ROOT, "bench", "profiles")
FIXTURES = os.path.join(ROOT, "evidence", "fixtures.toml")
STOCK_IMAGE = os.environ.get("EBUSD_STOCK_IMAGE", "john30/ebusd:v26.1")
FORK_RELEASE = os.environ.get("EBUSD_RELEASE", "v26.1-weishaupt.2")

LOADED = re.compile(r"read scan config file (\S+\.csv) for ID")
CUT = re.compile(r"error reading scan config file (\S+\.csv).*?(\S+\.csv:\d+): ERR: (.*)")
INFO_ADDR = re.compile(r"^address ([0-9a-f]{2}): (.*)$")
EARLY_SETTLE = os.environ.get("BENCH_EARLY_SETTLE", "1") != "0"  # settle's early stop (early_stop)


# ---------------------------------------------------------------------------------------------
# ebusd in Docker


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def fork_binary():
    """The fork's build that scripts/check.sh downloads into out/ (of this checkout, else of the
    main checkout when this one is a git worktree)."""
    if os.environ.get("EBUSD_FORK_BINARY"):
        return os.environ["EBUSD_FORK_BINARY"]
    arch = "aarch64" if platform.machine() in ("arm64", "aarch64") else "amd64"
    name = f"ebusd-{FORK_RELEASE}-{arch}"
    roots = [ROOT]
    p = subprocess.run(["git", "-C", ROOT, "rev-parse", "--path-format=absolute", "--git-common-dir"],
                       capture_output=True, text=True)
    if p.returncode == 0:
        roots.append(os.path.dirname(p.stdout.strip()))
    for r in roots:
        if os.path.exists(os.path.join(r, "out", name)):
            return os.path.join(r, "out", name)
    return os.path.join(ROOT, "out", name)


LABEL = "weishaupt-bench.started"  # on every container of the bench: when it was started (epoch)
SESSION_LABEL = "weishaupt-bench.session"  # the bench invocation that started it (removed at its end)
SESSION_ENV = "WEISHAUPT_BENCH_SESSION"
STALE_AFTER = 6 * 3600  # a bench container older than this was left by a killed run


def _exit_on_signal(signum, _frame):
    """A stop request (SIGTERM, SIGHUP) becomes an exit, so that the finally blocks of the runs
    remove their containers and stop their processes, as at the end of a normal run."""
    raise SystemExit(128 + signum)


def install_signal_handlers():
    for s in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(s, _exit_on_signal)


def sweep_stale(max_age=STALE_AFTER, now=None, run=subprocess.run):
    """Remove the bench containers that a killed run left behind (SIGKILL cannot be caught):
    those carrying LABEL and older than max_age. Younger ones may belong to a run still going in
    another session, and are left alone. Returns the ids removed."""
    fmt = "{{.ID}} {{.Label \"%s\"}}" % LABEL
    p = run(["docker", "ps", "-a", "--filter", f"label={LABEL}", "--format", fmt],
            capture_output=True, text=True)
    now = time.time() if now is None else now
    stale = []
    for line in (p.stdout or "").splitlines():
        cid, _, started = line.strip().partition(" ")
        try:
            if now - float(started) > max_age:
                stale.append(cid)
        except ValueError:
            continue
    if stale:
        run(["docker", "rm", "-f", *stale], capture_output=True, text=True)
        print(f"bench: removed {len(stale)} container(s) left by an interrupted run", flush=True)
    return stale


class Ebusd:
    """ebusd in a container, its command port on a loopback port of the host."""

    def __init__(self, which, cfg, adapter_port, scan, extra=()):
        self.name = f"bench-ebusd-{uuid.uuid4().hex[:12]}"
        linux = sys.platform.startswith("linux")
        host = "127.0.0.1" if linux else "host.docker.internal"
        opts = ["-f", f"--device=enh:{host}:{adapter_port}", "--scanconfig" + (f"={scan}" if scan else ""),
                "--configpath=/cfg", "--port=8888", "--loglevel=notice", "--updatecheck=off", *extra]
        if linux:  # host network: ebusd's own port, free when chosen (a clash shows in wait_up)
            self.port = free_port()
            net = ["--network", "host"]
            opts[opts.index("--port=8888")] = f"--port={self.port}"
        else:  # Docker picks a free loopback port of the host: no clash between parallel runs
            self.port = None
            net = ["-p", "127.0.0.1::8888"]
        labels = ["--label", f"{LABEL}={int(time.time())}"]
        if os.environ.get(SESSION_ENV):
            labels += ["--label", f"{SESSION_LABEL}={os.environ[SESSION_ENV]}"]
        if which == "stock":
            cmd = ["docker", "run", "-d", "--name", self.name, *labels, *net,
                   "-v", f"{cfg}:/cfg:ro", STOCK_IMAGE, *opts]
            self.label = STOCK_IMAGE
        else:
            binary = fork_binary() if which == "fork" else os.path.abspath(which)
            if not os.path.exists(binary):
                raise SystemExit(f"ebusd binary not found: {binary}")
            cmd = ["docker", "run", "-d", "--name", self.name, *labels, *net, "-v", f"{binary}:/ebusd:ro",
                   "-v", f"{cfg}:/cfg:ro", "debian:trixie-slim", "/ebusd", *opts]
            self.label = os.path.basename(binary)
        self.sock = None
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        if self.port is None:
            p = subprocess.run(["docker", "port", self.name, "8888/tcp"], capture_output=True, text=True)
            m = re.search(r"127\.0\.0\.1:(\d+)", p.stdout)
            if not m:
                self.stop()
                raise RuntimeError(f"no host port for ebusd's command port: {p.stdout or p.stderr}")
            self.port = int(m.group(1))

    def logs(self):
        p = subprocess.run(["docker", "logs", self.name], capture_output=True, text=True)
        return p.stdout + p.stderr

    def ask(self, command, timeout=30):
        """One command on ebusd's command port; the answer without its closing empty line."""
        for _ in range(2):
            try:
                if self.sock is None:
                    self.sock = socket.create_connection(("127.0.0.1", self.port), timeout=timeout)
                self.sock.settimeout(timeout)
                self.sock.sendall(command.encode() + b"\n")
                data = b""
                while not data.endswith(b"\n\n"):
                    chunk = self.sock.recv(65536)
                    if not chunk:
                        raise OSError("closed")
                    data += chunk
                return data.decode(errors="replace").strip()
            except OSError:
                if self.sock:
                    self.sock.close()
                self.sock = None
        return None

    def wait_up(self, timeout=60):
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            answer = self.ask("info", timeout=5)
            if answer and answer.startswith("version"):
                return True
            time.sleep(1)
        return False

    def stop(self):
        if self.sock:
            self.sock.close()
        subprocess.run(["docker", "rm", "-f", self.name], capture_output=True)


def info_addresses(info):
    """{address: rest of its info line}."""
    out = {}
    for line in (info or "").splitlines():
        m = INFO_ADDR.match(line.strip())
        if m:
            out[m.group(1)] = m.group(2)
    return out


def loaded_file(line):
    m = re.search(r'loaded "([^"]+)"', line or "")
    return m.group(1) if m else ""


def scanned_manufacturer(line):
    """The manufacturer of an `info` line whose identification ebusd read, else None."""
    m = re.search(r'scanned "MF=([^;"]*)', line or "")
    return m.group(1) if m else None


def settle(ebusd, want, minimum=25, quiet=15, maximum=240, early=None):
    """Waits until ebusd's scan has settled: the addresses and their files unchanged for `quiet`
    seconds after at least `minimum`, or every address of `want` with its expected file and
    unchanged for 5 s after at least `minimum`.

    `early` (see early_stop) shortens the wait of a run whose every expectation is positive: once
    its `not_before` has passed, its check holds and the state has not changed for 5 s, the scan
    has settled without waiting for `minimum`."""
    start = time.monotonic()
    last, since = None, time.monotonic()
    while time.monotonic() - start < maximum:
        addrs = info_addresses(ebusd.ask("info"))
        state = sorted((a, loaded_file(log), "scanned" in log) for a, log in addrs.items())
        if state != last:
            last, since = state, time.monotonic()
        done = want and all(loaded_file(addrs.get(a)) == f for a, f in want.items() if f)
        elapsed = time.monotonic() - start
        stable = time.monotonic() - since
        if elapsed >= minimum and (stable >= quiet or (done and stable >= 5)):
            return addrs
        if early and elapsed >= early[0] and stable >= 5 and early[1](ebusd, addrs):
            return addrs
        time.sleep(2)
    return info_addresses(ebusd.ask("info"))


def status_holders(ebusd):
    """The messages that hold the status broadcast from f1 (`find -d -p Status`)."""
    holders = []
    for line in (ebusd.ask("find -d -p Status") or "").splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[1] in ("Status", "KaStatus") and " = " in line \
                and "no data stored" not in line:
            holders.append(f"{parts[0].lower()}/{parts[1]}")
    return holders


def early_stop(profile, run, minimum=25):
    """(not_before, check) for settle, or None when the run must wait the minimum.

    Only a run whose every expectation is something that shows up can stop early: each address
    of `files` with a file (an address expected with none could still load one late), each of
    `scanned` with its manufacturer, the status held by the message named (a run that expects
    no holder waits). The check holds when all of them are there. `not_before` is when the last
    first telegram of the profile's traffic is on the bus, plus 5 s: by then ebusd has seen every
    participant it will see and started their scans, so that an error line or a file of a late
    scan is not missed; never later than `minimum`."""
    want = {a.lower(): f for a, f in run.get("files", {}).items()}
    scanned = {a.lower(): mf for a, mf in run.get("scanned", {}).items()}
    status = run.get("status", {}).get("message")
    if not want or any(not f for f in want.values()) or status == "":
        return None
    firsts = [first for _, first, _, _ in profile.traffic]
    not_before = min(minimum, (max(firsts) if firsts else 0) + 5)

    def check(ebusd, addrs):
        if any(loaded_file(addrs.get(a)) != f for a, f in want.items()):
            return False
        for a, mf in scanned.items():
            got = scanned_manufacturer(addrs.get(a))
            if got is None or (mf and got.lower() != mf.lower()):
                return False
        return status is None or status_holders(ebusd) == [status]
    return not_before, check


# ---------------------------------------------------------------------------------------------
# checks


def parse_values(text):
    """{field: value text} of a `read -v` answer ("name=value unit [comment];…"), or None."""
    if text is None or text.startswith("ERR"):
        return None
    parts = text.split(" ", 2)
    text = parts[2] if len(parts) == 3 else text  # "<circuit> <name> field=value;…"
    out = {}
    for item in text.split(";"):
        if "=" not in item:
            continue
        name, value = item.split("=", 1)
        value = re.sub(r"\s*\[.*\]$", "", value.strip())
        out[name.strip()] = value
    return out


def compare(expect, values, fields):
    import fixtures
    bad = []
    for name, want in expect.items():
        if name not in values:
            bad.append(f"no field {name}")
            continue
        text = values[name]  # read -v gives no unit
        got = fixtures.typed(text, fields.get(name, {"type": "STR"})) if fields else text
        if not fixtures.agrees(want, got):
            bad.append(f"{name} = {values[name]}, the record says {want}")
    return bad


def log_errors(log, allowed):
    """ebusd's error lines (level error, or an ERR result), timestamp removed, each once, less
    those a pattern of `allowed` matches and the cut files (reported on their own)."""
    out = []
    for line in log.splitlines():
        if not re.search(r"\[\w+ error\]|ERR", line) or "error reading scan config file" in line:
            continue
        if line.rstrip().endswith(", retry"):
            continue  # a send ebusd repeats (bus noise, latency through Docker): counted in retries
        msg = re.sub(r"^\d{4}-\d\d-\d\d \S+ ", "", line.strip())
        if any(re.search(a, msg) for a in allowed) or msg in out:
            continue
        out.append(msg)
    return out


def check_run(ebusd, profile, run, tree, msgs):
    """Returns (result dict, problems)."""
    want = {a.lower(): f for a, f in run.get("files", {}).items()}
    addrs = settle(ebusd, want, early=early_stop(profile, run) if EARLY_SETTLE else None)
    log = ebusd.logs()
    bad = []
    loaded = {a: loaded_file(log) for a, log in addrs.items()}
    for a, f in sorted(want.items()):
        got = loaded.get(a, "")
        if got != f:
            bad.append(f"address {a}: {'file ' + got if got else 'no file'} loaded, expected {f or 'none'}")
    # addresses whose identification ebusd must have read (scanned = {address = manufacturer}):
    # a file "" passes as well when the device was never scanned, this does not
    for a, mf in sorted((k.lower(), v) for k, v in run.get("scanned", {}).items()):
        got_mf = scanned_manufacturer(addrs.get(a))
        if got_mf is None:
            bad.append(f"address {a}: not scanned, expected an identification of {mf or 'any manufacturer'}")
        elif mf and got_mf.lower() != mf.lower():
            bad.append(f"address {a}: scanned as {got_mf}, expected {mf}")
    for path, where, err in CUT.findall(log):
        bad.append(f"{path} cut short at {where}: {err}")
    # reads
    reads, read_bad = 0, []
    present = {os.path.basename(f).split(".")[2] for f in loaded.values() if f}
    for circuit, message, r in profile.expected_reads:
        if circuit not in present:
            continue
        reads += 1
        answer = ebusd.ask(f"read -f -v -c {circuit} {message}")
        values = parse_values(answer)
        m = msgs.get(f"{circuit}/{message}", {})
        fields = {f["name"]: f for f in m.get("fields", [])}
        if values is None:
            read_bad.append(f"{circuit}/{message} ({r['evidence']}): {answer}")
            continue
        diff = compare(r.get("expect", {}), values, fields)
        if diff:
            read_bad.append(f"{circuit}/{message} ({r['evidence']}): {'; '.join(diff)}")
    bad += read_bad
    # finds: an ebusd find and the number of messages it must list (a condition resolved or not)
    for f in run.get("finds", []):
        answer = ebusd.ask(f["query"]) or ""
        lines = [line for line in answer.splitlines() if line.strip() and not line.startswith("ERR")]
        if len(lines) != f["lines"]:
            bad.append(f"{f['query']}: {len(lines)} messages listed, expected {f['lines']}")
    # status broadcast from f1
    status = run.get("status", {}).get("message")
    holders = []
    if status is not None:
        holders = status_holders(ebusd)
        if holders != ([status] if status else []):
            bad.append(f"the status broadcast from f1 is held by {', '.join(holders) or 'nothing'}, expected {status}")
    # every error line of ebusd fails the run, unless the run allows it (allowed_errors: regular
    # expressions, each with the reason in the profile); cut files are reported above
    log_text = ebusd.logs()
    errors = log_errors(log_text, run.get("allowed_errors", []))
    bad += [f"ebusd: {e}" for e in errors]
    result = {
        "files": {a: f for a, f in sorted(loaded.items()) if f},
        "scanned": sorted(addrs),
        "reads": reads,
        "reads_failed": len(read_bad),
        "status_holders": holders,
        "errors": errors[:50],
        "retries": len([line for line in log_text.splitlines() if line.rstrip().endswith(", retry")]),
    }
    return result, bad


# ---------------------------------------------------------------------------------------------


def unpack(archive, into):
    """The CSV tree of a release archive, or of a folder: a release folder as is; a compiled tree
    (lot folder wolf/, as scripts/check.sh leaves it in out/cfg) copied with the lot as
    kromschroeder/, as scripts/release.sh lays out an archive."""
    if os.path.isdir(archive):
        if os.path.isdir(os.path.join(archive, "kromschroeder")):
            return os.path.abspath(archive)
        if not os.path.isdir(os.path.join(archive, "wolf")):
            raise SystemExit(f"{archive}: neither kromschroeder/ nor wolf/ in the folder")
        tree = os.path.join(into, "tree")
        os.makedirs(tree)
        for name in os.listdir(archive):
            src = os.path.join(archive, name)
            if name == "wolf":
                shutil.copytree(src, os.path.join(tree, "kromschroeder"))
            elif os.path.isdir(src):
                shutil.copytree(src, os.path.join(tree, name))
            elif name.endswith(".csv"):
                shutil.copy(src, tree)
        return tree
    with tarfile.open(archive) as t:
        t.extractall(into, filter="data")
    hits = [os.path.dirname(p) for p in glob.glob(os.path.join(into, "*", "broadcast.csv"))]
    if not hits:
        raise SystemExit(f"{archive}: no broadcast.csv in the archive")
    return hits[0]


SCAN_MISS = re.compile(r"^address ([0-9a-f]{2}): no file loaded, expected (?!none$)")
SCAN_RETRIES = 2  # further attempts of a run whose only fault is an intermittent scan miss


def scan_miss_retryable(bad):
    """The addresses of a run's problems when the run failed only because ebusd's scan missed an
    expected file (seen intermittently on the bench, each time loaded on a rerun), else None.
    Besides the misses themselves, only their consequences are admitted: the status broadcast held
    by another message (its holder is in a missed file) and ebusd lines about the scan of a missed
    address. Any other problem (a wrong file, a read, a cut file, any other error line) is not
    retried. A retry is a whole new run with every check: nothing is relaxed on the last one."""
    missed = {m.group(1) for b in bad for m in [SCAN_MISS.match(b)] if m}
    if not missed:
        return None
    for b in bad:
        if SCAN_MISS.match(b) or b.startswith("the status broadcast from f1 is held by"):
            continue
        m = re.match(r"ebusd: .*\bscan(?: config)? ([0-9a-f]{2})\b", b)
        if m and m.group(1) in missed:
            continue
        return None
    return sorted(missed)


# The ebusd user levels the check runs grant (--accesslevel): service, the level of the alternate
# paths (docs/test-channel.md), whose fixtures the reads cover. Not NOT_YET_CONFIRMED (no fixture)
# nor install (write lines, not read here); `find -l *` sees every level anyway.
READ_LEVELS = "service"


def _attempt(profile, run, n, tree, msgs, which, log_dir, suffix=""):
    """One run of a profile: adapter, ebusd, checks. Returns (result, problems, unmatched)."""
    scan = run.get("scan", "")
    stem = f"{profile.name}-{n}{suffix}-{build_tag(which)}"
    log = open(os.path.join(log_dir, f"{stem}-bus.log"), "w") if log_dir else None
    adapter = busim.TcpAdapter(profile, "127.0.0.1", 0, log)
    ebusd = None
    try:
        ebusd = Ebusd(which, tree, adapter.port, scan, extra=[f"--accesslevel={READ_LEVELS}"])
        if not ebusd.wait_up():
            raise RuntimeError("ebusd did not answer on its command port:\n" + ebusd.logs()[-2000:])
        result, bad = check_run(ebusd, profile, run, tree, msgs)
        result["bus"] = dict(adapter.bus.counts)
        if log_dir:
            with open(os.path.join(log_dir, f"{stem}-ebusd.log"), "w") as f:
                f.write(ebusd.logs())
    except Exception as e:  # noqa: BLE001  a run that cannot start is a failure of the run
        result, bad = {}, [f"run did not complete: {e}"]
    finally:
        if ebusd:
            ebusd.stop()
        adapter.stop()
        if log:
            log.close()
    return result, bad, len(adapter.bus.unmatched)


def build_tag(which):
    """A file-name tag of the ebusd build: stock, fork, or the binary's name."""
    return which if which in ("stock", "fork") else re.sub(r"[^\w.-]", "_", os.path.basename(which))


def run_label(profile_name, n, scan, which):
    return f"{profile_name} / run {n} (--scanconfig{'=' + scan if scan else ''}, {which})"


def summary_lines(label, result, run, status="ok  ", cached=None):
    """The line of a run (and its problems), as printed; a cached run says when it passed."""
    bad = result.get("problems", [])
    causes = result.get("scan_retry_causes", [])
    lines = [f"{'FAIL' if bad else status} {label}: files {len(result.get('files', {}))}, "
             f"reads {result.get('reads', 0)} ({result.get('reads_failed', 0)} failed), "
             f"status {', '.join(result.get('status_holders', [])) or '-'}, "
             f"retries {result.get('retries', 0)}"
             + (f", scan retries {len(causes)}" if causes else "")
             + (f"  [known limit: {run['known_limit']}]" if run.get("known_limit") else "")
             + (f"  [cached: passed {cached}, not run again]" if cached
                else f", {result['seconds']:.0f} s" if "seconds" in result else "")]
    lines += ["       " + b for b in bad[:40]]
    if len(bad) > 40:
        lines.append(f"       … {len(bad) - 40} more")
    return lines


def run_one(profile, n, run, tree, msgs, which, log_dir=None, attempt=_attempt, say=None):
    """A run of a profile with its scan retries. Returns its result (problems included)."""
    scan = run.get("scan", "")
    label = run_label(profile.name, n, scan, which)
    started = time.monotonic()
    causes = []  # one per retry: the problems of the attempt that was retried
    result, bad, unmatched = attempt(profile, run, n, tree, msgs, which, log_dir)
    while len(causes) < SCAN_RETRIES:
        missed = scan_miss_retryable(bad)
        if not missed:
            break
        causes.append({"missed": missed, "problems": bad})
        if say:
            say(f"retry {label} ({len(causes)}/{SCAN_RETRIES}): scan missed the file at "
                f"{', '.join(missed)}: {'; '.join(bad)}")
        result, bad, unmatched = attempt(profile, run, n, tree, msgs, which, log_dir,
                                         suffix=f"-retry{len(causes)}")
    result.update({"profile": profile.name, "run": n, "scan": scan, "ebusd": which,
                   "known_limit": run.get("known_limit"), "problems": bad,
                   "unmatched_requests": unmatched,
                   "scan_retries": len(causes), "scan_retry_causes": causes,
                   "seconds": round(time.monotonic() - started, 1)})
    return result


def run_profile(path, tree, which, verbose=True, log_dir=None, attempt=_attempt):
    """Every run of one profile, one after the other (the parallel bench is main's pool)."""
    profile = busim.Profile(path, tree, FIXTURES)
    msgs = busim.lot_messages(tree)
    out, failures = [], 0
    say = (lambda line: print(line, flush=True)) if verbose else None
    for n, run in enumerate(profile.doc.get("run", [{}]), 1):
        result = run_one(profile, n, run, tree, msgs, which, log_dir, attempt, say)
        out.append(result)
        failures += bool(result["problems"])
        if verbose:
            label = run_label(profile.name, n, run.get("scan", ""), which)
            print("\n".join(summary_lines(label, result, run)), flush=True)
    return out, failures


# ---------------------------------------------------------------------------------------------
# the parallel bench: one job per (build, profile, run), in worker processes (each simulated bus
# keeps its own timing, without sharing an interpreter lock with the others)


def _worker_init():
    install_signal_handlers()


def run_job(path, n, tree, which, log_dir):
    """A job of the pool: one run of a profile with its retries. Returns (result, lines)."""
    lines = []
    try:
        profile = busim.Profile(path, tree, FIXTURES)
        msgs = busim.lot_messages(tree)
        run = profile.doc.get("run", [{}])[n - 1]
        result = run_one(profile, n, run, tree, msgs, which, log_dir, say=lines.append)
        lines += summary_lines(run_label(profile.name, n, run.get("scan", ""), which), result, run)
    except Exception as e:  # noqa: BLE001  a job that cannot even bind its profile fails its run
        name = os.path.basename(path)[:-5]
        result = {"profile": name, "run": n, "ebusd": which, "problems": [f"run did not complete: {e}"]}
        lines.append(f"FAIL {name} / run {n} ({which}): run did not complete: {e}")
    return result, lines


def default_jobs():
    """BENCH_JOBS, else half the processors, from 1 to 6."""
    if os.environ.get("BENCH_JOBS"):
        return max(1, int(os.environ["BENCH_JOBS"]))
    return min(6, max(1, (os.cpu_count() or 2) // 2))


def remove_session_containers(session):
    p = subprocess.run(["docker", "ps", "-aq", "--filter", f"label={SESSION_LABEL}={session}"],
                       capture_output=True, text=True)
    ids = (p.stdout or "").split()
    if ids:
        subprocess.run(["docker", "rm", "-f", *ids], capture_output=True, text=True)
    return ids


def main():
    import bench_cache as cache
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("release", help="release archive (.tar.gz) or unpacked CSV tree")
    ap.add_argument("--profile", action="append", help="profile file or name (default: all under bench/profiles)")
    ap.add_argument("--ebusd", action="append", help="stock (default), fork, or the path of an ebusd binary; "
                    "repeat for several builds, run in one pool")
    ap.add_argument("--jobs", type=int, default=None, help="runs at a time (default: BENCH_JOBS, else half "
                    "the processors, at most 6)")
    ap.add_argument("--no-cache", action="store_true", help="run everything again, even runs whose key "
                    "passed before (also BENCH_CACHE=0); passing runs are still stored")
    ap.add_argument("--select", choices=("all", "affected"), default="all",
                    help="affected: skip a run that the changes since the last tree it passed on cannot reach")
    ap.add_argument("--json", help="write the results there")
    ap.add_argument("--logs", help="keep the bus and ebusd logs of each run in this folder")
    ap.add_argument("--bridge", help="weishaupt2mqtt checkout: also run the bridge stage")
    ap.add_argument("--metadata", help="metadata file of the release, for the bridge stage "
                    "(default: weishaupt-metadata-*.json next to the archive)")
    a = ap.parse_args()
    builds = a.ebusd or ["stock"]
    use_cache = not a.no_cache and os.environ.get("BENCH_CACHE", "1") != "0"
    jobs = a.jobs or default_jobs()
    if shutil.which("docker") is None:
        print("bench: docker not found")
        return 2
    install_signal_handlers()
    sweep_stale()
    session = uuid.uuid4().hex[:12]
    os.environ[SESSION_ENV] = session
    paths = []
    for p in a.profile or sorted(glob.glob(os.path.join(PROFILES, "*.toml"))):
        paths.append(p if os.path.exists(p) else os.path.join(PROFILES, p if p.endswith(".toml") else p + ".toml"))
    if a.logs:
        os.makedirs(a.logs, exist_ok=True)
    started = time.monotonic()
    results, failures = {}, 0
    with tempfile.TemporaryDirectory() as tmp:
        tree = unpack(a.release, tmp)
        manifest = cache.tree_manifest(tree)
        tree_hash = cache.manifest_hash(manifest)
        code = cache.code_version()
        fixtures_sha = cache.sha256_file(FIXTURES)
        idents = {w: cache.ebusd_identity(w, STOCK_IMAGE, fork_binary) for w in builds}
        profiles = {p: busim.Profile(p, tree, FIXTURES) for p in paths}
        print(f"bench: {os.path.basename(tree)} (tree {tree_hash[:12]}), ebusd {', '.join(builds)}, "
              f"{len(paths)} profile(s), {jobs} job(s) at a time"
              + ("" if use_cache else ", cache off") + (", affected runs only" if a.select == "affected" else ""),
              flush=True)
        todo, keys, skipped, cached = [], {}, 0, 0
        for which in builds:
            for p in paths:
                prof = profiles[p]
                for n, run in enumerate(prof.doc.get("run", [{}]), 1):
                    job = (which, p, n)
                    label = run_label(prof.name, n, run.get("scan", ""), which)
                    base = cache.base_key(p, n, idents[which], code, fixtures_sha) if idents[which] else None
                    keys[job] = base
                    hit = cache.lookup(base, tree_hash) if base and use_cache else None
                    if hit:
                        r = dict(hit["result"], cached={"key": f"{base[:12]}/{tree_hash[:12]}",
                                                        "stored": time.strftime("%Y-%m-%d %H:%M:%S",
                                                                                time.localtime(hit["stored"]))})
                        results[job] = r
                        cached += 1
                        print("\n".join(summary_lines(label, r, run, status="ok  ", cached=r["cached"]["stored"])),
                              flush=True)
                        continue
                    if a.select == "affected" and base:
                        last = cache.last_pass(base)
                        if last:
                            changes = cache.changed_files(last["manifest"], manifest)
                            if not cache.affected(changes, cache.profile_addresses(prof, run)):
                                when = time.strftime("%Y-%m-%d %H:%M", time.localtime(last["stored"]))
                                results[job] = {"profile": prof.name, "run": n, "scan": run.get("scan", ""),
                                                "ebusd": which, "problems": [],
                                                "skipped": f"not affected: {len(changes)} file(s) changed since "
                                                           f"it passed on tree {last['tree'][:12]} ({when}), "
                                                           "none of them can reach it"}
                                skipped += 1
                                print(f"skip {label}: {results[job]['skipped']}", flush=True)
                                continue
                    todo.append(job)
        # longest first: the runs with the most reads
        todo.sort(key=lambda j: -len(profiles[j[1]].expected_reads))
        if todo:
            import concurrent.futures as cf
            import multiprocessing as mp
            pool = cf.ProcessPoolExecutor(max_workers=min(jobs, len(todo)), mp_context=mp.get_context("spawn"),
                                          initializer=_worker_init)
            try:
                futures = {pool.submit(run_job, j[1], j[2], tree, j[0], a.logs): j for j in todo}
                for fut in cf.as_completed(futures):
                    job = futures[fut]
                    result, lines = fut.result()
                    results[job] = result
                    print("\n".join(lines), flush=True)
                    if not result.get("problems") and keys[job]:
                        cache.store(keys[job], tree_hash, manifest, result)
                pool.shutdown()
            finally:
                for proc in list((getattr(pool, "_processes", None) or {}).values()):
                    if proc.is_alive():
                        proc.terminate()
                pool.shutdown(wait=False, cancel_futures=True)
                remove_session_containers(session)
        ordered = [results[(w, p, n)] for w in builds for p in paths
                   for n in range(1, len(profiles[p].doc.get("run", [{}])) + 1)]
        failures = sum(bool(r.get("problems")) for r in ordered)
        if a.bridge:
            import bench_bridge
            metadata = a.metadata or next(iter(sorted(glob.glob(os.path.join(
                os.path.dirname(os.path.abspath(a.release)), "weishaupt-metadata-*.json")))), None)
            for which in builds:
                out, f = bench_bridge.run(a.bridge, tree, metadata, which, log_dir=a.logs)
                ordered += out
                failures += f
            remove_session_containers(session)
    if a.json:
        with open(a.json, "w") as f:
            json.dump(ordered, f, indent=1)
    scan_retries = sum(r.get("scan_retries", 0) for r in ordered if not r.get("cached"))
    ran = len(ordered) - cached - skipped
    print(f"bench: {'FAIL' if failures else 'ok'}, {len(ordered)} run(s), {failures} failed, "
          f"{ran} run, {cached} cached, {skipped} skipped (not affected), "
          f"{scan_retries} scan retr{'y' if scan_retries == 1 else 'ies'}"
          + (" (" + ", ".join(f"{r['profile']} run {r['run']} {r['ebusd']} x{r['scan_retries']}" for r in ordered
                             if r.get("scan_retries") and not r.get("cached")) + ")" if scan_retries else "")
          + f", {time.monotonic() - started:.0f} s")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
