#!/usr/bin/env bash
# Test bench: the installations of bench/profiles/ run end to end against a release, on each ebusd
# build a release must work with (scripts/bench.py; docs/bench.md). The builds run in one pool of
# parallel runs; a run whose key passed before is reported as cached.
#
#   scripts/bench.sh <release archive or CSV tree> [bench.py options]
#
# BENCH_EBUSD  builds to run (default: "stock fork": john30/ebusd:v26.1 and the fork's build that
#              scripts/check.sh downloads into out/)
# BENCH_JOBS   runs at a time (default: half the processors, at most 6)
# BENCH_CACHE=0  run everything again (same as --no-cache)
# Needs Docker. Nothing is sent to a real bus: the adapter is simulated on the loopback interface.
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
target="${1:?usage: scripts/bench.sh <release archive or CSV tree> [bench.py options]}"
shift
builds=()
for build in ${BENCH_EBUSD:-stock fork}; do builds+=(--ebusd "$build"); done
echo "== bench, ebusd ${BENCH_EBUSD:-stock fork}"
if python3 "$ROOT/scripts/bench.py" "$target" "${builds[@]}" "$@"; then
  echo "BENCH PASSED"
else
  echo "BENCH FAILED"; exit 1
fi
