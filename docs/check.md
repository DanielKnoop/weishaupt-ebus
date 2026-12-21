# Check and integration: how they run, and their caches

`scripts/check.sh` checks the definitions (7 steps); `scripts/integrate.sh` runs it on a clean
worktree of the integration branch (`out/integration`, `METADATA=required`) and optionally the
test bench (`docs/bench.md`); `scripts/release.sh` runs `integrate.sh` before it builds anything.
What each step checks is in the header of `check.sh`. This page is about how they run.

```sh
scripts/integrate.sh                         # weishaupt; INTEGRATION=<branch> for another
CHECK_CACHE=0 scripts/integrate.sh           # every check again, node_modules installed afresh
CHECK_JOBS=4 scripts/integrate.sh            # fewer ebusd containers at a time
```

## Timing

Every step ends with a line `-- <step>: <n> s`; the checkconfig runs, the scan check, each
language, the metadata and the fixtures have their own, and the run ends with `-- total` (check)
and `-- integrate total`. They are separate lines: the result lines other scripts read
(`found messages: N`, `<lang>: found messages: N, as in English`, `ALL CHECKS PASSED`) are as
before.

## Steps 5 to 7 at once

Steps 1 to 4 (hygiene, files, format, compile) run in order. Then the fork's ebusd binaries are
downloaded and verified and the config folders `out/cfg` and `out/cfg-std` built, and these run as
background jobs: the two checkconfig runs, the scan check, the plain load (on workbenches that have
it), the Home Assistant classes, one job per language (key check, compile, compare, checkconfig)
and the metadata with the fixtures. Each job writes to a file of its own; the files are printed in
the order of the steps, each exit status read with `wait`, so the output reads as a sequential run
and the exit status is the same. The English message count is compared with each language's when
step 6 is reported. The step times of 6 and 7 are counted from the start of step 5.

Within the jobs, `scripts/scancheck.py` and `scripts/fixtures.py` run their ebusd containers in a
pool (`CHECK_JOBS` at a time, default the processors, at most 8) and report in the order of the
runs. Each scan container gets the port Docker chooses, a unique name and the label
`weishaupt-scancheck.session`, so that two checks running at once (two sessions, two checkouts)
do not meet; each fixtures run gets a config folder of its own under `out/`.

A check that is stopped (Ctrl-C, SIGTERM, SIGHUP) stops its jobs and what they started; the scan
check removes its containers, and the next one removes those older than ten minutes that a check
killed outright left (label `weishaupt-scancheck.started`).

## Result cache

`scripts/check_cache.py` keeps the result of a run that passed, in `out/check-cache/` of the
checkout (`CHECK_CACHE_DIR`):

| Run | Key |
|---|---|
| each checkconfig (English on both builds, each language) | the config folder as ebusd reads it, the binary, the image ID of `debian:trixie-slim`, `check.sh` |
| scan check | every path its command names (`scancheck.py`, `out/cfg`, the binary), the image ID |
| plain load, fixtures | every path the command names (the script, the CSV tree, the sidecar, the binary, `fixtures.toml`, the TypeSpec folder of `--examples` where given), `evidence/`, `bench/profiles/`, `hypotheses/`, `metadata.py`, `hypotheses.py`, the image ID, and the environment those scripts read (`LOT_DIR`, `LOT_BROADCAST`, `OWN_FILES`, `EVIDENCE_DIR`, `BENCH_PROFILES`, `DEFS_CHANNEL`, `HYPOTHESES_FILE`) |

Every key also holds `check_cache.py` itself. A folder is hashed file by file (relative path and
content), so the same tree hashes the same anywhere. A run whose key passed before is not run
again: its output is replayed after a line `[cached] <step>`, and a checkconfig log is restored
to `out/<name>.log`, where steps 5 and 6 and `release.sh` read the message count. A run that
failed is never stored; a Docker image that cannot be inspected makes the run uncacheable.
`CHECK_CACHE=0` runs everything again (and stores what passes).

The compile, format, hygiene, translation key check, metadata and hypotheses checks are not
cached: they are fast, or they are what produces the trees the keys are made of.

**Releases.** `release.sh` may use cached results: a hit means every input of the run was the
same, the CSV tree included, which is the rule of the bench's cache (a release gets bench hits
only for runs that passed on the same tree). Each one is marked `[cached]` in
`out/integrate.log`. `CHECK_CACHE=0 scripts/release.sh <version>` runs every check again.

## node_modules

A fresh worktree needs the fork's npm packages. `integrate.sh` keeps a copy of the installed
`node_modules` in `out/npm-cache/<key>` and copies it into the next worktree (`cp -c`: a clone on
APFS). Key: `package.json`, the major version of Node.js and the library (`LIB_PACKAGE=none`: the
path, HEAD, changes and untracked files of the local checkout, and the compiler version). The
fork has no `package-lock.json`, so a fresh install resolves the ranges of `package.json`
(`@typespec/compiler ~1.17.0`) again; a copy is used only while less than `NPM_REUSE_HOURS` (24)
old, and the line `node_modules: reused, installed <date>` says so. `NPM_REUSE=0` or
`CHECK_CACHE=0` installs afresh; `release.sh` always does.

## Measured

`integrate.sh`, Apple M-series, 8 processors, Docker Desktop:

| Branch | Before | Empty caches | Second run |
|---|---|---|---|
| `weishaupt` (10 scan runs, 3 languages) | 50 s (scan check 28 s) | 14 s | 7 to 9 s |
| `weishaupt-4.0` with the 4.0 workbench (42 scan runs, 5 languages) | 155 s (scan check about 120 s, metadata 11 s) | 26 to 32 s | 11 s |

The `weishaupt` time before was measured while another session's bench ran; on 4.0, the metadata
check took 11 s because it read the hypothesis records once per entry, now once.

What is left on a second run: the main compile and one compile per language (about 2 s each,
at once), the hygiene, the copy of the worktree. Caching the compile is possible (its key would be
the TypeSpec sources and the library) but not done.
