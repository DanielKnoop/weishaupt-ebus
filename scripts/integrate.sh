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
# NPM_REUSE=0  install node_modules afresh; by default a copy of the one installed for the same
#              package.json, Node.js major and library less than NPM_REUSE_HOURS ago (default 24)
#              is used (out/npm-cache/).
# CHECK_CACHE=0  run every check again (scripts/check.sh: the checkconfig runs, the scan check
#              and the fixtures are otherwise replayed when they passed on exactly the same
#              inputs, marked "[cached]"); also installs node_modules afresh.
# CHECK_JOBS   ebusd runs at a time in the scan check and the fixtures (default: the processors,
#              at most 8).
# Every step is timed ("-- <step>: <n> s").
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
# node_modules of an earlier run, reused when nothing that decides it changed (out/npm-cache/<key>,
# NPM_REUSE_HOURS old at most: the fork has no package-lock.json, so npm resolves the ranges of
# package.json again on a fresh install, and a reused tree must not lag behind for long).
# Key: package.json, the major version of Node.js, the library (LIB_PACKAGE=none: the path, HEAD,
# changes and untracked files of the local checkout, and the compiler version). A miss installs as
# before and stores the result; NPM_REUSE=0 or CHECK_CACHE=0 installs afresh.
NPMC="$ROOT/out/npm-cache"
npm_key() {
  {
    echo "npm-reuse 1"; node -v | cut -d. -f1; cat package.json; echo "$PKG"
    if [ "$PKG" = none ]; then
      echo "$LIB ${TS_COMPILER:-}"; git -C "$LIB" rev-parse HEAD; git -C "$LIB" diff HEAD
      (cd "$LIB" && git ls-files -o --exclude-standard -z | xargs -0 shasum -a 256 2>/dev/null)
    fi
  } | shasum -a 256 | cut -c1-40
}
key=$(npm_key)
entry="$NPMC/$key"
reused=""
if [ "${NPM_REUSE:-1}" != 0 ] && [ "${CHECK_CACHE:-1}" != 0 ] && [ -d "$entry/node_modules" ] \
   && [ -n "$(find "$entry/stamp" -mmin "-$((${NPM_REUSE_HOURS:-24} * 60))" 2>/dev/null)" ]; then
  # A copy, never a link: the entry stays as it was stored (cp -c clones on APFS).
  if cp -cR "$entry/node_modules" . 2>/dev/null || cp -R "$entry/node_modules" .; then
    [ -f "$entry/package-lock.json" ] && cp "$entry/package-lock.json" .
    reused="$(date -r "$entry/stamp" '+%Y-%m-%d %H:%M' 2>/dev/null || stat -c %y "$entry/stamp" | cut -c1-16)"
  else rm -rf node_modules; fi
fi
if [ -z "$reused" ]; then
  npm install --no-audit --no-fund >/dev/null 2>&1
  if [ "$PKG" = none ]; then
    ver=$(node -p "const p=require('$LIB/package.json'); (p.devDependencies||{})['@typespec/compiler'] || (p.peerDependencies||{})['@typespec/compiler']" | tr -d '^~')
    npm install --no-save --no-audit --no-fund "$LIB" "@typespec/compiler@${TS_COMPILER:-$ver}" >/dev/null 2>&1
  fi
  # Stored whole or not at all: built aside, then renamed into place.
  tmp="$NPMC/$key.tmp.$$"
  if mkdir -p "$tmp" && { cp -cR node_modules "$tmp/" 2>/dev/null || cp -R node_modules "$tmp/"; }; then
    [ -f package-lock.json ] && cp package-lock.json "$tmp/"
    touch "$tmp/stamp"
    rm -rf "${entry:?}.old"; [ -d "$entry" ] && mv "$entry" "$entry.old"
    mv "$tmp" "$entry" && rm -rf "${entry:?}.old"
  fi
  rm -rf "${tmp:?}"
  # entries installed more than a week ago go
  find "$NPMC" -mindepth 2 -maxdepth 2 -name stamp -mtime +7 2>/dev/null | while read -r s; do d="${s%/stamp}"; rm -rf "${d:?}"; done
fi
if [ "$PKG" = none ]; then
  echo "library: $(git -C "$LIB" log -1 --format='%h %s') (local checkout)"
else
  echo "library: $(node -p "require('./node_modules/@ebusd/ebus-typespec/package.json').version") (pinned in package.json)"
fi
[ -z "$reused" ] || echo "node_modules: reused, installed $reused (out/npm-cache)"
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
