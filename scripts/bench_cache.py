"""Result cache and selection of the test bench (scripts/bench.py, docs/bench.md).

A run of a profile is identified by what decides its outcome:
- the CSV tree under test: relative path and content of every `*.csv` of the tree as the bench
  gives it to ebusd (after `bench.unpack`, the lot folder as kromschroeder/), so that a release
  archive and the compiled tree it was made from hash the same;
- the profile file and the index of the run in it;
- the evidence the simulated bus answers from (evidence/fixtures.toml);
- the ebusd build: the image ID of the stock image, or the hash of the fork's binary with the
  image ID of the Debian image it runs in;
- the bench code (bench.py, busim.py, bench_cache.py, and metadata.py with scripts/meta/ and fixtures.py, which
  read the tree and compare the values).

A run that passed is stored under `out/bench-cache/` (BENCH_CACHE_DIR): `runs/<base>/<tree>.json`,
`<base>` being the hash of everything but the tree, with the tree's manifest under `trees/`.
A failed run, a skipped one or a bridge stage is never stored. A run whose key passed before is
reported as cached (`cached` in its line and in the JSON), not run again.

Selection (`--select affected`, scripts/integrate.sh with BENCH=1): a run is skipped when the
last tree it passed on (same base) differs from the tree under test only in files that cannot
reach it; see `affected`.
"""
import hashlib
import json
import os
import re
import subprocess
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CODE = ("bench.py", "busim.py", "bench_cache.py", "metadata.py", "meta/__init__.py", "meta/codes.py",
        "meta/csv_tree.py", "meta/shared.py", "fixtures.py")
SCAN_FILE = re.compile(r"^([0-9a-f]{2})\.")  # a scan file: its slave address, then the name


def cache_dir():
    return os.environ.get("BENCH_CACHE_DIR") or os.path.join(ROOT, "out", "bench-cache")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_text(*parts):
    return hashlib.sha256("\0".join(parts).encode()).hexdigest()


def tree_manifest(tree):
    """{relative path: sha256} of every *.csv under the tree (symbolic links followed)."""
    out = {}
    for d, _, files in os.walk(tree, followlinks=True):
        for name in files:
            if name.endswith(".csv") and not name.startswith("._"):
                p = os.path.join(d, name)
                out[os.path.relpath(p, tree).replace(os.sep, "/")] = sha256_file(p)
    return out


def manifest_hash(manifest):
    return sha256_text(*(f"{p}={h}" for p, h in sorted(manifest.items())))


def code_version():
    return sha256_text(*(f"{n}={sha256_file(os.path.join(HERE, n))}" for n in CODE))


def image_id(image, run=subprocess.run):
    p = run(["docker", "image", "inspect", "--format", "{{.Id}}", image], capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 and p.stdout.strip() else None


def ebusd_identity(which, stock_image, fork_binary, base_image="debian:trixie-slim", run=subprocess.run):
    """What identifies the ebusd build, or None when it cannot be told (then nothing is cached:
    an image not pulled yet has no ID before its first run)."""
    if which == "stock":
        i = image_id(stock_image, run)
        return f"image {i}" if i else None
    binary = fork_binary() if which == "fork" else os.path.abspath(which)
    base = image_id(base_image, run)
    if not os.path.exists(binary) or not base:
        return None
    return f"binary {sha256_file(binary)} in {base}"


def base_key(profile_path, run_index, ebusd_id, code, fixtures_sha):
    with open(profile_path, "rb") as f:
        profile_sha = hashlib.sha256(f.read()).hexdigest()
    return sha256_text("bench-run 1", profile_sha, str(run_index), ebusd_id, code, fixtures_sha)


def _write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".tmp")
    with os.fdopen(fd, "w") as f:
        json.dump(data, f, indent=1, sort_keys=True)
    os.replace(tmp, path)


def _read_json(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def lookup(base, tree_hash):
    """The stored entry of a run that passed with this key, or None."""
    entry = _read_json(os.path.join(cache_dir(), "runs", base, tree_hash + ".json"))
    return entry if entry and not entry.get("result", {}).get("problems") else None


def store(base, tree_hash, manifest, result):
    """Stores a run that passed; a run with problems is never stored."""
    if result.get("problems") or result.get("skipped") or result.get("cached"):
        return
    trees = os.path.join(cache_dir(), "trees", tree_hash + ".json")
    if not os.path.exists(trees):
        _write_json(trees, manifest)
    _write_json(os.path.join(cache_dir(), "runs", base, tree_hash + ".json"),
                {"tree": tree_hash, "stored": time.time(), "result": result})


def last_pass(base):
    """The most recent entry that passed with this base key (any tree), with its manifest."""
    folder = os.path.join(cache_dir(), "runs", base)
    best = None
    for name in os.listdir(folder) if os.path.isdir(folder) else []:
        e = _read_json(os.path.join(folder, name))
        if e and not e.get("result", {}).get("problems") and (best is None or e["stored"] > best["stored"]):
            best = e
    if best is None:
        return None
    best["manifest"] = _read_json(os.path.join(cache_dir(), "trees", best["tree"] + ".json"))
    return best if best["manifest"] is not None else None


def changed_files(old, new):
    """Paths added, removed or changed between two manifests."""
    return sorted(p for p in set(old) | set(new) if old.get(p) != new.get(p))


def profile_addresses(profile, run):
    """Every bus address a run of the profile can meet: its devices and their masters, the
    senders and receivers of its traffic and the slave of each sending master, the address it
    scans, the addresses its checks name."""
    out = set()
    for dev in profile.devices.values():
        out.add(dev.slave)
        if dev.master is not None:
            out.add(dev.master)
    for _, _, sym, _ in profile.traffic:
        out.update(sym[:2])
        out.add((sym[0] + 5) & 0xFF)
    names = {f"{a:02x}" for a in out}
    if run.get("scan"):
        names.add(run["scan"].lower())
    names.update(a.lower() for a in run.get("files", {}))
    names.update(a.lower() for a in run.get("scanned", {}))
    return names


def affected(changes, addresses):
    """The changed files that can reach a run whose bus has these addresses, or [] when none
    can. A scan file (`<address>.…csv`) is read only by a scan of its address: added, removed
    or changed, it reaches a run that meets that address. Any other file (root files, templates,
    the lot's common files) is read by every run."""
    out = []
    for p in changes:
        m = SCAN_FILE.match(p.rsplit("/", 1)[-1])
        if not m or m.group(1) in addresses:
            out.append(p)
    return out
