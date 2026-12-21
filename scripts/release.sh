#!/usr/bin/env bash
# Builds the CSV release archives of the integration branch under out/release/. Publishes nothing.
#
#   scripts/release.sh <version>      for example: scripts/release.sh 1.0.0
#
# Runs scripts/integrate.sh first (clean worktree check of the integration branch); the archives
# are made from the CSV that check compiled, and only if it passed: the English archive
# weishaupt-ebusd-config-<version>, and one more per language, ...-<version>-<lang>, with the same
# layout and the comments translated by src/<lang>.yaml of the integration branch.
#
# Beside the archives: weishaupt-metadata-<version>.json, generated from metadata/weishaupt.toml
# of the integration branch and the compiled CSV of every language (scripts/metadata.py, format
# in docs/companion-contract.md); weishaupt-fixtures-<version>.json, the readings of
# evidence/fixtures.toml, each decoded by ebusd on the same CSV (scripts/fixtures.py);
# sha256sums-<version>.txt, the checksums of all of them.
#
# Last, the test bench (scripts/bench.sh, docs/bench.md) runs the installations of bench/profiles/
# end to end on the English archive, with stock ebusd and the fork's build: a failure means the
# archives are not to be published. Always the full bench; a run that passed on the same CSV tree
# (BENCH=full scripts/integrate.sh before) is reported as cached, BENCH_CACHE=0 runs it again.
#
# RELEASE_LANGS  languages with an archive of their own (default: fr de nl pl it; empty: English only)
# BENCH=0        skip the test bench (for a trial build only)
# CHECK_CACHE=0  run every check of scripts/check.sh again instead of replaying the results that
#                passed on exactly the same inputs (marked "[cached]" in out/integrate.log)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="${1:?usage: scripts/release.sh <version>}"
CFG="${CFG_REPO:-$ROOT/repos/ebusd-configuration}"
BRANCH="${INTEGRATION:-weishaupt}"
# The test channel (docs/test-channel.md): a version <x.y.z>-test.<n> from a branch *-test, and
# only such a version from such a branch; it is published as a GitHub pre-release, never Latest.
# A release candidate <x.y.z>-rc.<n> (from 4.0.0): the stable channel's content, built from a branch
# other than `weishaupt` and *-test (for example weishaupt-4.0), published as a GitHub pre-release,
# never Latest; `weishaupt` moves to that content only with the final <x.y.z>.
# --- version rule (tests/test_scripts.py runs this block) ---
case "$VERSION" in
  *-test.[0-9]*) [[ "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+-test\.[0-9]+$ ]] || { echo "test version: <x.y.z>-test.<n>"; exit 1; }
                 case "$BRANCH" in *-test) ;; *) echo "a test version is built from a *-test branch (INTEGRATION=weishaupt-test)"; exit 1 ;; esac
                 export DEFS_CHANNEL=test ;;
  *-rc.[0-9]*) [[ "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+-rc\.[0-9]+$ ]] || { echo "release candidate: <x.y.z>-rc.<n>"; exit 1; }
               case "$BRANCH" in
                 *-test) echo "a release candidate is the stable channel: not from a *-test branch"; exit 1 ;;
                 weishaupt) echo "a release candidate is built from its own branch (INTEGRATION=weishaupt-<x.y>): weishaupt moves with the final"; exit 1 ;;
               esac ;;
  *-*) echo "version $VERSION: <x.y.z>, <x.y.z>-rc.<n> (release candidate) or <x.y.z>-test.<n> (test channel)"; exit 1 ;;
  *) [[ "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "version $VERSION: <x.y.z>"; exit 1; }
     case "$BRANCH" in *-test) echo "branch $BRANCH is the test channel: version <x.y.z>-test.<n>"; exit 1 ;; esac ;;
esac
# --- end of the version rule ---
EBUSD="${EBUSD_RELEASE:-v26.1-weishaupt.2}"
NAME="weishaupt-ebusd-config-$VERSION"
REL="$ROOT/out/release"
LANGS="${RELEASE_LANGS-fr de nl pl it}"
TERMS="$ROOT/evidence/terms.md"
OWN="${OWN_FILES-tem/15..wrsol.* tem/fc..wrsol.*}"   # the fork's own files outside the lot folder, as in check.sh
export OWN_FILES="$OWN"

# The scripts that build the release are tested first: no archive from a broken workbench. The tests
# set their own channel: they run without this build's DEFS_CHANNEL and INTEGRATION.
(cd "$ROOT" && env -u DEFS_CHANNEL -u INTEGRATION python3 -m unittest discover -s tests -q) || { echo "unit tests failed: no archive"; exit 1; }

# node_modules installed afresh for a release. The check results may come from the cache: a hit
# means every input of the run was the same, the CSV tree included (scripts/check_cache.py).
NPM_REUSE=0 BENCH=0 "$ROOT/scripts/integrate.sh" | tee "$ROOT/out/integrate.log"
grep -q '^ALL CHECKS PASSED$' "$ROOT/out/integrate.log" || { echo "check failed: no archive"; exit 1; }
count=$(grep -o 'found messages: [0-9]*' "$ROOT/out/integrate.log" | grep -o '[0-9]*' | tail -1)

commit=$(git -C "$CFG" rev-parse --short "$BRANCH")
epoch=$(git -C "$CFG" show -s --format=%ct "$BRANCH")
touch_ts=$(date -u -r "$epoch" +%Y%m%d%H%M.%S 2>/dev/null || date -u -d "@$epoch" +%Y%m%d%H%M.%S)
lib=$(node -p "require('$ROOT/out/integration/node_modules/@ebusd/ebus-typespec/package.json').version")
# Terms of the glossary that no vendor document gives yet, for the notice, per language released:
# French by name (status column 6 of the glossary); German by count (German status, column 8 of
# the glossary, and the section of German terms without a row), the list being in the glossary;
# Dutch by count too (status column 5 of the section "Dutch terms"); Polish and Italian (from
# 4.0.0) by count of their sections, all proposed: no vendor manual in either language was read.
provisional=""
for lang in $LANGS; do
  case "$lang" in
    fr) terms=$(awk -F' *[|] *' '$6 == "provisional" {printf "%s%s", sep, $2; sep = ", "}' "$TERMS")
        [ -z "$terms" ] || provisional="${provisional:+$provisional; }French: $terms" ;;
    de) n=$(awk -F' *[|] *' '/^## /{s = ($0 == "## German terms without a row above")}
            $8 == "provisional" || (s && $5 == "provisional") {n++} END {print n + 0}' "$TERMS")
        [ "$n" = 0 ] || provisional="${provisional:+$provisional; }German: $n terms that no German vendor manual prints, listed in evidence/terms.md of the workbench" ;;
    nl) n=$(awk -F' *[|] *' '/^## /{s = ($0 == "## Dutch terms")} s && $5 == "provisional" {n++} END {print n + 0}' "$TERMS")
        [ "$n" = 0 ] || provisional="${provisional:+$provisional; }Dutch: $n terms that no Dutch vendor manual prints, listed in evidence/terms.md of the workbench" ;;
    pl|it) name=$([ "$lang" = pl ] && echo Polish || echo Italian)
        n=$(awk -F' *[|] *' -v h="## $name terms" '/^## /{s = ($0 == h)} s && $4 == "proposed" {n++} END {print n + 0}' "$TERMS")
        [ "$n" = 0 ] || provisional="${provisional:+$provisional; }$name: all terms proposed ($n listed in evidence/terms.md of the workbench), no $name vendor manual read" ;;
  esac
done

if tar --version 2>/dev/null | grep -qi gnu; then
  TAR_FLAGS=(--owner=0 --group=0 --numeric-owner --no-xattrs)
else
  TAR_FLAGS=(--uid 0 --gid 0 --no-xattrs)
fi

# archive <name> <csv tree>: root files, lot as kromschroeder/, own files (OWN) in their folder, notice, sums.
archive() {
  local name="$1" csv="$2"
  rm -rf "$REL/$name" "$REL/$name.tar.gz"
  mkdir -p "$REL/$name"
  cp "$csv"/*.csv "$REL/$name/"
  # The devices scan as manufacturer Kromschroeder; upstream keeps their files in the Wolf folder.
  cp -r "$csv/wolf" "$REL/$name/kromschroeder"
  # A device that scans as another manufacturer (OWN): the fork's own files only, not upstream's.
  local stem f
  for stem in $OWN; do
    for f in "$csv"/$stem.csv; do
      [ -f "$f" ] || continue
      mkdir -p "$REL/$name/$(dirname "${f#"$csv"/}")" && cp "$f" "$REL/$name/${f#"$csv"/}"
    done
  done
  python3 "$ROOT/scripts/render-notice.py" "$ROOT/docs/release-readme.md" \
      "VERSION=$VERSION" "COMMIT=$commit" "NAME=$name" "BASE=$NAME" "COUNT=$count" \
      "META_COUNT=$meta_count" "EBUSD=$EBUSD" "LIB=$lib" "PROVISIONAL=$provisional" \
      >"$REL/$name/README.md"
  (cd "$REL/$name" && find . -type f ! -name sha256sums.txt | sort | sed 's|^\./||' | xargs shasum -a 256 >sha256sums.txt)
  # Fixed order, owner, timestamps and gzip header: the same input gives the same archive.
  find "$REL/$name" -exec touch -t "$touch_ts" {} +
  (cd "$REL" && find "$name" -type f | LC_ALL=C sort >"$name.list" \
    && COPYFILE_DISABLE=1 tar "${TAR_FLAGS[@]}" -cf - -T "$name.list" | gzip -n >"$name.tar.gz" \
    && rm "$name.list")
  (cd "$REL" && shasum -a 256 "$name.tar.gz")
  echo "archive: out/release/$name.tar.gz ($count messages), not published"
}

langargs=()
for lang in $LANGS; do
  grep -q "^$lang: found messages: $count, as in English\$" "$ROOT/out/integrate.log" \
    || { echo "$lang: not compiled and checked by scripts/check.sh (no src/$lang.yaml on $BRANCH?): no archive"; exit 1; }
  langargs+=(--lang "$lang=$ROOT/out/csv.$lang/@ebusd/ebus-typespec")
done

# Metadata of the release (built before the archives so the notice gets the exact message count).
SIDE="$ROOT/out/integration/metadata/weishaupt.toml"
META="$REL/weishaupt-metadata-$VERSION.json"
FIXT="$REL/weishaupt-fixtures-$VERSION.json"
mkdir -p "$REL"
python3 "$ROOT/scripts/metadata.py" build "$SIDE" "$ROOT/out/csv/@ebusd/ebus-typespec" \
  "$META" --version "$VERSION" --commit "$commit" --loaded "$count" \
  ${langargs[@]+"${langargs[@]}"}
meta_count=$(python3 -c "import json, sys; print(len(json.load(open(sys.argv[1], encoding='utf-8'))['messages']))" "$META")

archive "$NAME" "$ROOT/out/csv/@ebusd/ebus-typespec"
assets="$NAME.tar.gz"
for lang in $LANGS; do
  archive "$NAME-$lang" "$ROOT/out/csv.$lang/@ebusd/ebus-typespec"
  assets="$assets $NAME-$lang.tar.gz"
done

case "$(uname -m)" in arm64|aarch64) arch=aarch64 ;; *) arch=amd64 ;; esac
python3 "$ROOT/scripts/fixtures.py" build "$ROOT/evidence/fixtures.toml" \
  "$ROOT/out/csv/@ebusd/ebus-typespec" "$FIXT" --version "$VERSION" \
  --commit "$commit" --sidecar "$SIDE" --ebusd "$ROOT/out/ebusd-$EBUSD-$arch" --release "$EBUSD"

# Strict: a release is not built on the basic check of a machine without the jsonschema package.
python3 "$ROOT/scripts/validate-schema.py" "$ROOT/schemas/metadata.schema.json" "$META" --require-jsonschema
python3 "$ROOT/scripts/validate-schema.py" "$ROOT/schemas/fixtures.schema.json" "$FIXT" --require-jsonschema

assets="$assets weishaupt-metadata-$VERSION.json weishaupt-fixtures-$VERSION.json"
# shellcheck disable=SC2086
(cd "$REL" && shasum -a 256 $assets >"sha256sums-$VERSION.txt" && cat "sha256sums-$VERSION.txt")
echo "assets: out/release/sha256sums-$VERSION.txt lists them, not published"
if [ "${BENCH:-1}" != 0 ]; then
  "$ROOT/scripts/bench.sh" "$REL/$NAME.tar.gz" --json "$REL/bench-$VERSION.json" \
    || { echo "test bench failed: do not publish these archives"; exit 1; }
fi
echo "reminder: when publishing, tag both ebusd-configuration and weishaupt-ebus with weishaupt-$VERSION"
case "$VERSION" in
  *-test.*) echo "reminder: test channel: publish as a GitHub pre-release (--prerelease --latest=false), never Latest" ;;
  *-rc.*) echo "reminder: release candidate: publish as a GitHub pre-release (--prerelease --latest=false), never Latest; leave weishaupt where it is until the final" ;;
esac
