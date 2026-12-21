#!/usr/bin/env python3
"""Result cache of the expensive steps of scripts/check.sh (ebusd --checkconfig, the scan
selection, the fixtures decoded by ebusd). Same approach as the bench's (scripts/bench_cache.py).

A result is identified by everything that decides it, given on the command line:
- the step name and the command (its arguments, as run); an argument that names an existing file
  or folder is hashed as an input too (the script run, its binary, its trees);
- every input it reads: a path is hashed by content, a folder file by file (relative path and
  content of every file under it, symbolic links followed), so a CSV tree hashes the same in any
  checkout;
- the ebusd build and the image it runs in: --path of the binary, --image of the Docker image
  (its image ID; an image that cannot be inspected makes the step uncacheable, as in the bench);
- environment variables the command reads (--env);
- this file.

Only a passing result is stored: `run` stores when the command exits 0, `put` is called by the
caller once it has seen the step pass. A stored result is the command's output (and the log file
it wrote, --log), replayed with a line "[cached] <step>" before it. A key that differs in any
input is a miss, so a cached result was produced on exactly the same tree with the same inputs:
scripts/release.sh may use it as it uses the bench's.

    check_cache.py key <step> [inputs] [-- command...]       print the key ("" when uncacheable)
    check_cache.py get <key> [--log PATH]                    replay a stored result, exit 1 on a miss
    check_cache.py put <key> [--log PATH] [--output FILE]    store a passing result
    check_cache.py run <step> [inputs] [--log PATH] -- command...
                                                             get, else run and put on exit 0

inputs: --path P (file or folder, repeatable), --env NAME, --image IMAGE, --text S.
CHECK_CACHE=0: get always misses (every step runs again); passing results are still stored.
CHECK_CACHE_DIR: where results are kept (default out/check-cache of this checkout).
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
VERSION = "check-cache 1"
SKIP_DIRS = {"__pycache__", ".git", "node_modules"}


def cache_dir():
    return os.environ.get("CHECK_CACHE_DIR") or os.path.join(ROOT, "out", "check-cache")


def enabled():
    return os.environ.get("CHECK_CACHE", "1") != "0"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def path_digest(path):
    """Content of a file, or of every file under a folder (relative path and content)."""
    if os.path.isfile(path):
        return "file " + sha256_file(path)
    if not os.path.isdir(path):
        return "missing"
    parts = []
    for d, dirs, files in os.walk(path, followlinks=True):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS)
        for name in sorted(files):
            if name.startswith("._") or name == ".DS_Store" or name.endswith(".pyc"):
                continue
            p = os.path.join(d, name)
            parts.append(os.path.relpath(p, path).replace(os.sep, "/") + "=" + sha256_file(p))
    return "dir " + hashlib.sha256("\n".join(sorted(parts)).encode()).hexdigest()


def image_id(image):
    try:
        p = subprocess.run(["docker", "image", "inspect", "--format", "{{.Id}}", image],
                           capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return p.stdout.strip() if p.returncode == 0 and p.stdout.strip() else None


def compute_key(step, paths=(), envs=(), images=(), texts=(), command=()):
    """The key of a step, or None when an input cannot be identified (nothing is cached then)."""
    parts = [VERSION, "code " + sha256_file(os.path.abspath(__file__)), "step " + step]
    parts += ["arg " + a for a in command]
    parts += [f"argpath {a} {path_digest(a)}" for a in command if os.path.exists(a)]
    parts += [f"path {p} {path_digest(p)}" for p in paths]
    parts += [f"env {n}={os.environ.get(n, '<unset>')}" for n in envs]
    for image in images:
        i = image_id(image)
        if not i:
            return None
        parts.append(f"image {image} {i}")
    parts += ["text " + t for t in texts]
    return step.replace("/", "_") + "-" + hashlib.sha256("\0".join(parts).encode()).hexdigest()[:40]


def entry_path(key):
    return os.path.join(cache_dir(), key + ".json")


def read_entry(key):
    try:
        with open(entry_path(key), encoding="utf-8") as f:
            e = json.load(f)
    except (OSError, ValueError):
        return None
    return e if isinstance(e, dict) and e.get("passed") is True else None


def write_entry(key, output, log=None):
    path = entry_path(key)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = {"key": key, "passed": True, "stored": time.time(), "output": output}
    if log is not None:
        data["log"] = log
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f)
    os.replace(tmp, path)


def get(key, log_path=None, out=None):
    """Replays a stored result: True on a hit."""
    out = out or sys.stdout
    if not key or not enabled():
        return False
    e = read_entry(key)
    if e is None or (log_path and "log" not in e):
        return False
    if log_path:
        with open(log_path, "w", encoding="utf-8") as f:
            f.write(e["log"])
    out.write(f"[cached] {key.rsplit('-', 1)[0]}\n")
    out.write(e["output"])
    out.flush()
    return True


def put(key, log_path=None, output=""):
    if not key:
        return
    log = None
    if log_path:
        with open(log_path, encoding="utf-8", errors="replace") as f:
            log = f.read()
    write_entry(key, output, log)


def run(step, command, log_path=None, **inputs):
    key = compute_key(step, command=command, **inputs)
    if get(key, log_path):
        return 0
    lines = []
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) as p:
        for line in p.stdout:
            sys.stdout.write(line)
            sys.stdout.flush()
            lines.append(line)
        rc = p.wait()
    if rc == 0:
        put(key, log_path, "".join(lines))
    return rc


def parser():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("key", "run"):
        s = sub.add_parser(name)
        s.add_argument("step")
        s.add_argument("--path", action="append", default=[])
        s.add_argument("--env", action="append", default=[])
        s.add_argument("--image", action="append", default=[])
        s.add_argument("--text", action="append", default=[])
        if name == "run":
            s.add_argument("--log")
    g = sub.add_parser("get")
    g.add_argument("key")
    g.add_argument("--log")
    p = sub.add_parser("put")
    p.add_argument("key")
    p.add_argument("--log")
    p.add_argument("--output", help="file holding the output to replay")
    return ap


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    command = []
    if "--" in argv:
        i = argv.index("--")
        argv, command = argv[:i], argv[i + 1:]
    a = parser().parse_args(argv)
    if a.cmd == "key":
        print(compute_key(a.step, a.path, a.env, a.image, a.text, command) or "")
        return 0
    if a.cmd == "get":
        return 0 if get(a.key, a.log) else 1
    if a.cmd == "put":
        output = ""
        if a.output:
            with open(a.output, encoding="utf-8", errors="replace") as f:
                output = f.read()
        put(a.key, a.log, output)
        return 0
    if not command:
        print("run: give the command after --", file=sys.stderr)
        return 2
    return run(a.step, command, a.log, paths=a.path, envs=a.env, images=a.image, texts=a.text)


if __name__ == "__main__":
    sys.exit(main())
