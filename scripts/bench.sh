#!/usr/bin/env bash
# Test bench: the installations of bench/profiles/ run end to end against a release, on each ebusd
# build a release must work with (scripts/bench.py; docs/bench.md).
#
#   scripts/bench.sh <release archive or CSV tree> [bench.py options]
#
# BENCH_EBUSD  builds to run (default: "stock fork": john30/ebusd:v26.1 and the fork's build that
#              scripts/check.sh downloads into out/)
# Needs Docker. Nothing is sent to a real bus: the adapter is simulated on the loopback interface.
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
target="${1:?usage: scripts/bench.sh <release archive or CSV tree> [bench.py options]}"
shift
fail=0
for build in ${BENCH_EBUSD:-stock fork}; do
  echo "== bench, ebusd $build"
  python3 "$ROOT/scripts/bench.py" "$target" --ebusd "$build" "$@" || fail=1
done
[ "$fail" -eq 0 ] && echo "BENCH PASSED" || echo "BENCH FAILED"
exit "$fail"
