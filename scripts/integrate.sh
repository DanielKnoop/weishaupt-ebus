#!/usr/bin/env bash
# Checks the integration branch of the configuration fork in a clean worktree (out/integration).
# The fork is trunk-based on `weishaupt`, rebased on upstream/master; upstream pull requests are
# cut on demand from it.
#
#   scripts/integrate.sh            prepare worktree and run full check
#   scripts/integrate.sh build      prepare worktree only
#
# INTEGRATION  branch to check (default: weishaupt)
# LIB_PACKAGE  default: use the @ebusd/ebus-typespec pinned in package.json of the branch.
#              LIB_PACKAGE=none: override with the local checkout TYPESPEC (default: repos/ebus-typespec).
# DEFS_CHANNEL stable or test (docs/test-channel.md). Default: test for a branch named *-test
#              (weishaupt-test), stable otherwise. The test channel takes hypothesis entries; it is
#              refused for weishaupt, and a *-test branch is never checked as stable.
# BENCH=1      then run the test bench (scripts/bench.sh, docs/bench.md) on the checked CSV tree,
#              the runs the change can reach: a run is skipped when the CSV files changed since the
#              last tree it passed on cannot reach it (--select affected); runs that passed on this
#              very tree are cached.
# BENCH=full   every run of every profile (cache allowed; BENCH_CACHE=0 runs all again).
#              scripts/release.sh runs the full bench on the archive in any case.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CFG="${CFG_REPO:-$ROOT/repos/ebusd-configuration}"
BRANCH="${INTEGRATION:-weishaupt}"
LIB="${TYPESPEC:-$ROOT/repos/ebus-typespec}"
PKG="${LIB_PACKAGE:-pinned}"
WT="$ROOT/out/integration"
only="${1:-}"
T_START=$SECONDS
lap() { echo "-- $1: $((SECONDS - $2)) s"; }

case "$BRANCH" in *-test) want_channel=test ;; *) want_channel=stable ;; esac
CHANNEL="${DEFS_CHANNEL:-$want_channel}"
if [ "$CHANNEL" != "$want_channel" ]; then
  echo "branch $BRANCH is checked on the $want_channel channel, DEFS_CHANNEL says $CHANNEL (docs/test-channel.md)"; exit 1
fi
export DEFS_CHANNEL="$CHANNEL"

cd "$CFG"
if ! git rev-parse -q --verify "$BRANCH^{commit}" >/dev/null; then
  echo "branch $BRANCH not found in $CFG"; exit 1
fi
if git rev-parse -q --verify upstream/master^{commit} >/dev/null; then
  if ! git merge-base --is-ancestor upstream/master "$BRANCH"; then
    echo "$BRANCH is not rebased on upstream/master: rebase it first"; exit 1
  fi
  echo "$BRANCH: $(git rev-parse --short "$BRANCH"), $(git rev-list --count "upstream/master..$BRANCH") commit(s) on upstream/master, $CHANNEL channel"
else
  echo "$BRANCH: $(git rev-parse --short "$BRANCH") (no upstream/master ref)"
fi

t=$SECONDS
git worktree remove --force "$WT" 2>/dev/null || true
git worktree prune
git worktree add -q --detach "$WT" "$BRANCH"
cd "$WT"
lap worktree "$t"
[ "$only" = build ] && exit 0

t=$SECONDS
npm install --no-audit --no-fund >/dev/null 2>&1
if [ "$PKG" = none ]; then
  ver=$(node -p "const p=require('$LIB/package.json'); (p.devDependencies||{})['@typespec/compiler'] || (p.peerDependencies||{})['@typespec/compiler']" | tr -d '^~')
  npm install --no-save --no-audit --no-fund "$LIB" "@typespec/compiler@${TS_COMPILER:-$ver}" >/dev/null 2>&1
  echo "library: $(git -C "$LIB" log -1 --format='%h %s') (local checkout)"
else
  echo "library: $(node -p "require('./node_modules/@ebusd/ebus-typespec/package.json').version") (pinned in package.json)"
fi
lap "npm install" "$t"
status=0
t=$SECONDS
CFG_REPO="$WT" METADATA=required "$ROOT/scripts/check.sh" || status=$?
lap check "$t"; t=$SECONDS
case "${BENCH:-0}" in
  0) ;;
  1) "$ROOT/scripts/bench.sh" "$ROOT/out/cfg" --select affected || status=1 ;;
  full) "$ROOT/scripts/bench.sh" "$ROOT/out/cfg" || status=1 ;;
  *) echo "BENCH=$BENCH: 0, 1 (affected runs) or full"; status=1 ;;
esac
[ "${BENCH:-0}" = 0 ] || lap bench "$t"
lap "integrate total" "$T_START"
exit "$status"
