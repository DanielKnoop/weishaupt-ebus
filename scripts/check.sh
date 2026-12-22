#!/usr/bin/env bash
# Checks the Weishaupt TypeSpec definitions: commit hygiene, format, compile, ebusd --checkconfig,
# translation files, metadata and fixtures.
# Runs every step, then reports. Exit code 0 only if all steps pass.
#
#   scripts/check.sh           all steps
#   scripts/check.sh hygiene   commit hygiene only (lot branch and this repository)
#
# LOT_DIR      folder under src/ that holds the definitions (default: wolf)
# OWN_FILES    the fork's own files outside the lot folder, as stems relative to src/, for a
#              device that scans as another manufacturer (default: tem/15..wrsol.* and, from
#              3.7.0, tem/fc..wrsol.*, the WRSol; none in 3.2.2 to 3.3.x; OWN_FILES= for none). Checked for format, loaded with the
#              lot folder by --checkconfig and, each with its own scan answer, by the scan check;
#              their messages count as the lot's for translations, metadata and fixtures.
# LOT_BASE     ref the lot branch is rebased on (default: upstream/master, detected otherwise)
# EXPECT_NAME, EXPECT_EMAIL
#              author and committer identity every checked commit must carry (default: user.name
#              and user.email of the repository being checked). A commit of that author whose
#              committer is GitHub (a pull request merged on github.com) passes as well.
# HYGIENE_LAST number of recent commits of this repository checked besides the unpushed ones
#              (default: 20)
# OUTSIDE_COMMITS
#              file of outside contributions accepted under their own author (default:
#              docs/outside-commits.txt): one full commit id per line, then a comment. Such a
#              commit keeps its author and committer; its message and added lines are checked
#              like any other.
# CHECKCONFIG  local (Docker) or actions (GitHub Actions, workflow checkconfig.yml of this
#              repository). Default: local when Docker answers, actions otherwise.
#
# Translations (step 6): every src/<lang>.yaml other than en.yaml is compared with the comment
# strings of the lot files (scripts/i18n-keys.py). A file the base ref does not have is the
# fork's own: a key that matches no comment fails. In a file the base ref has, the same holds for
# the keys the fork added. A file with keys of the lot files must have one for every string
# (a comment written without its translations fails), and is compiled
# to out/csv.<lang>, compared with the English CSV (only comments may differ) and loaded with
# --checkconfig (same message count).
#
# Metadata (step 7): metadata/weishaupt.toml, the sidecar the metadata file of a release is
# generated from, is compared with the compiled CSV (scripts/metadata.py check): every message
# of the lot files has an entry, every entry a message, every written setting its write
# conditions and an evidence record that names it. The file lives on the branch on top of the
# stack; a lot branch below it has none and the step says so. METADATA=required (set by
# scripts/integrate.sh) makes a missing file a failure.
#
# Hypotheses (step 7, same condition): a sidecar entry may be a hypothesis of
# hypotheses/test-channel.toml only when every line of its message carries the ebusd level
# NOT_YET_CONFIRMED, and a line with that level only on such an entry; the level install only on
# a write line of a setting of risk class regulation; the level service only on every line of an
# alternate path, a read-only message whose entry names its public twin (`alternate`)
# (scripts/hypotheses.py, docs/test-channel.md).
# DEFS_CHANNEL=test (scripts/integrate.sh sets it for a branch *-test; the test channel retires
# with the transition release, the first stable one with the levels) also takes a hypothesis
# without the level. The records are checked on every channel.
#
# Plain load (step 5, local only): every set of lot files a scan loads together is loaded without
# --checkconfig, which skips ebusd's duplicate check (scripts/fixtures.py load).
#
# Fixtures (step 7, same condition): every reading of evidence/fixtures.toml, a telegram an
# evidence record holds, is checked against its record and decoded by the ebusd of step 5 loaded
# with the lot files just compiled (scripts/fixtures.py check). The step fails when a reading
# names a message that does not exist or no longer decodes to the recorded value. With
# CHECKCONFIG=actions there is no local ebusd: the structure is checked, single registers are
# decoded by the script, and the output says the readings were not decoded by ebusd. Every
# `@example` of the lot folder must be one of the readings (--examples): the decorator is not
# emitted, so this is what keeps it a copy of recorded bytes (docs/typespec-decorators.md).
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CFG="${CFG_REPO:-$ROOT/repos/ebusd-configuration}"
LOT="${LOT_DIR:-wolf}"
OWN="${OWN_FILES-tem/15..wrsol.* tem/fc..wrsol.*}"
export OWN_FILES="$OWN"  # the same for scripts/metadata.py, i18n-keys.py, fixtures.py
OUT="$ROOT/out"
RELEASE="${EBUSD_RELEASE:-v26.1-weishaupt.2}"
# The build that checks the standard set: a standard ebusd that rejects message IDs longer than
# 7 bytes. The standard set must load on it (the "reads work with a standard ebusd" guarantee);
# the long-ID composite-read carriers of the extension set are checked only with $RELEASE.
STD_RELEASE="${EBUSD_STD_RELEASE:-v26.1-weishaupt.1}"
FORK="${EBUSD_FORK:-aghulas/ebusd}"
WORKBENCH="${CHECK_REPO:-aghulas/weishaupt-ebus}"
only="${1:-}"
fail=0

# Timing: every step ends with "-- <step>: <n> s", the run with "-- total: <n> s" (one-second
# resolution, bash's SECONDS). Steps start with "== "; these lines are separate so the result
# lines other scripts read (scripts/release.sh) stay as they are.
T_START=$SECONDS T_STEP=$SECONDS STEP_NAME=""
step_end() { [ -z "$STEP_NAME" ] || echo "-- $STEP_NAME: $((SECONDS - T_STEP)) s"; STEP_NAME=""; }
step() { step_end; STEP_NAME="${1%% *}" T_STEP=$SECONDS; echo "== $1"; }
lap() { echo "-- $1: $((SECONDS - $2)) s"; }

# Rule 9 of AGENTS.md: commit messages carry no tool trailer, tool name or session link.
MSG_RE='co-authored-by|claude|anthropic|copilot|chatgpt|generated with|https?://[^[:space:]]*/(share|chat|sessions?)/'
# Rule 4: obvious site data in added lines. Private or carrier-grade IPv4, MAC address, local host
# name, e-mail address, credential assigned a literal value.
SITE_RE='(^|[^0-9.])(10(\.[0-9]{1,3}){3}|192\.168(\.[0-9]{1,3}){2}|172\.(1[6-9]|2[0-9]|3[01])(\.[0-9]{1,3}){2}|100\.(6[4-9]|[7-9][0-9]|1[01][0-9]|12[0-7])(\.[0-9]{1,3}){2})\.?([^0-9.]|$)'
SITE_RE="$SITE_RE"'|(^|[^0-9a-f:])([0-9a-f]{2}:){5}[0-9a-f]{2}([^0-9a-f:]|$)'
SITE_RE="$SITE_RE"'|[a-z0-9-]+\.(local|lan|internal)([^a-z0-9]|$)'
SITE_RE="$SITE_RE"'|[a-z0-9._%+-]+@[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,}'
SITE_RE="$SITE_RE"'|(password|passwd|secret|token|api[_-]?key)[[:space:]]*[:=][[:space:]]*["'"'"']?[^[:space:]$"'"'"']'

# hygiene <label> <repository> <scan diff: yes|no>, commit ids on stdin.
# Messages and identities are checked on every commit, added lines only when asked.
hygiene() {
  local label="$1" repo="$2" scan="$3" shas name email bad n outside
  shas=$(sort -u)
  if [ -z "$shas" ]; then echo "$label: ok (no commit)"; return 0; fi
  n=$(printf '%s\n' "$shas" | wc -l | tr -d ' ')
  name="${EXPECT_NAME:-$(git -C "$repo" config user.name)}"
  email="${EXPECT_EMAIL:-$(git -C "$repo" config user.email)}"
  outside=$(sed -e 's/#.*//' -e 's/[[:space:]]//g' "${OUTSIDE_COMMITS:-$ROOT/docs/outside-commits.txt}" 2>/dev/null |
    grep -E '^[0-9a-f]{40}$' | tr '\n' ' ')
  bad=""
  if [ -z "$name" ] || [ -z "$email" ]; then
    bad="expected identity unknown: set user.name and user.email, or EXPECT_NAME and EXPECT_EMAIL"$'\n'
  else
    bad+=$(printf '%s\n' "$shas" | git -C "$repo" log --no-walk --stdin --format='%H%x09%an%x09%ae%x09%cn%x09%ce' |
      awk -F'\t' -v n="$name" -v e="$email" -v outside="$outside" '
        BEGIN { k = split(outside, o, " "); for (i = 1; i <= k; i++) ok[o[i]] = 1 }
        ($1 in ok) { next }
        { h = substr($1, 1, 7) }
        $2 != n || $3 != e { print h " author is " $2 " <" $3 ">, expected " n " <" e ">" }
        $4 == "GitHub" && $5 == "noreply\100github.com" && $2 == n && $3 == e { next }
        $4 != n || $5 != e { print h " committer is " $4 " <" $5 ">, expected " n " <" e ">" }')
    [ -n "$bad" ] && bad+=$'\n'
  fi
  bad+=$(printf '%s\n' "$shas" | git -C "$repo" log --no-walk --stdin --format='@@commit %h%n%B' |
    awk '/^@@commit /{c=$2; next} {print c " message: " $0}' | grep -Ei "$MSG_RE")
  if [ "$scan" = yes ]; then
    [ -n "$bad" ] && bad+=$'\n'
    bad+=$(printf '%s\n' "$shas" | git -C "$repo" log --no-walk --stdin -p --no-color --format='@@commit %h' |
      awk '/^@@commit /{c=$2; next} /^\+\+\+ /{f=substr($0,7); next} /^\+/{print c " " f ": " substr($0,2)}' |
      grep -Ei "$SITE_RE")
  fi
  bad=$(printf '%s\n' "$bad" | grep -v '^$')
  if [ -n "$bad" ]; then echo "$label: FAIL ($n commits)"; printf '%s\n' "$bad" | sed 's/^/  /'; return 1; fi
  echo "$label: ok ($n commits)"
}

# GitHub CLI installed on Windows but not yet on the PATH of this shell
command -v gh >/dev/null 2>&1 || { [ -x "/c/Program Files/GitHub CLI/gh.exe" ] && PATH="$PATH:/c/Program Files/GitHub CLI"; }

# own_list <csv tree>: the compiled OWN_FILES, relative to the tree, one per line.
own_list() {
  local stem f
  for stem in $OWN; do
    for f in "$1"/$stem.csv; do [ -f "$f" ] && echo "${f#"$1"/}"; done
  done
  return 0
}

# own_csv <csv tree> <config folder>: copies the compiled OWN_FILES into the folder, same layout.
own_csv() {
  local f
  for f in $(own_list "$1"); do
    mkdir -p "$2/$(dirname "$f")" && cp "$1/$f" "$2/$f" || return 1
  done
}

# ebusd_binary <release>: the fork's ebusd of that release in out/, downloaded once, checked
# against sha256sums.txt of the same release. Sets EBUSD_BIN; prints FAIL and returns 1 otherwise.
ebusd_binary() {
  local rel="$1" arch sums want have bfail=0
  case "$(uname -m)" in arm64|aarch64) arch=aarch64 ;; *) arch=amd64 ;; esac
  EBUSD_BIN="$OUT/ebusd-$rel-$arch"
  sums="$OUT/sha256sums-$rel.txt"
  [ -s "$EBUSD_BIN" ] || gh release download "$rel" -R "$FORK" -p "ebusd-$arch" -O "$EBUSD_BIN" || bfail=1
  [ -s "$sums" ] || gh release download "$rel" -R "$FORK" -p sha256sums.txt -O "$sums" || bfail=1
  # The binary, freshly downloaded or cached, must match sha256sums.txt of the same release.
  want=$(awk -v f="ebusd-$arch" '$2 == f || $2 == "*" f {print $1}' "$sums" 2>/dev/null)
  have=$( { sha256sum "$EBUSD_BIN" 2>/dev/null || shasum -a 256 "$EBUSD_BIN" 2>/dev/null; } | awk '{print $1}')
  if [ -z "$want" ] || [ "$have" != "$want" ]; then
    echo "FAIL: sha256 of out/$(basename "$EBUSD_BIN") is ${have:-unknown}, sha256sums.txt says ${want:-nothing} (delete both files in out/ to download again)"
    return 1
  fi
  chmod +x "$EBUSD_BIN" 2>/dev/null
  return "$bfail"
}

# make_cfg <csv tree> <config folder>: the root files, the lot folder and the OWN_FILES, as ebusd
# loads them.
make_cfg() {
  rm -rf "${2:?}" && mkdir -p "$2" && COPYFILE_DISABLE=1 cp "$1"/*.csv "$2/" && COPYFILE_DISABLE=1 cp -r "$1/$LOT" "$2/" \
    && own_csv "$1" "$2" && find "$2" -name '._*' -delete
}

# checkconfig <csv tree> <name> [prepared]: loads the root files and the lot folder of the tree in
# ebusd; its config folder is out/<name, cfg for checkconfig>, built here unless "prepared".
# Log in out/<name>.log; returns 0 when ebusd ran and its log has no error line. Locally, a log
# that passed is kept in the result cache (scripts/check_cache.py), keyed on the config folder,
# the binary, the Docker image and this script; a hit restores the log and says "[cached]".
checkconfig() {
  local csv="$1" name="$2" prepared="${3:-}" cfail=0 key="" cached=0 payload label run
  local log="$OUT/$name.log" cfg="$OUT/${name/checkconfig/cfg}"
  rm -f "$log"
  if [ ! -d "$csv/$LOT" ]; then
    echo "FAIL: nothing compiled for $LOT"; cfail=1
  elif [ "$mode" = local ]; then
    if ebusd_binary "$RELEASE"; then
      [ -n "$prepared" ] || make_cfg "$csv" "$cfg" || cfail=1
      key=$(python3 "$ROOT/scripts/check_cache.py" key checkconfig --path "$cfg" --path "$EBUSD_BIN" \
              --path "$ROOT/scripts/check.sh" --image debian:trixie-slim)
      if python3 "$ROOT/scripts/check_cache.py" get "$key" --log "$log"; then cached=1
      else
        docker run --rm -v "$EBUSD_BIN":/ebusd:ro -v "$cfg":/cfg:ro debian:trixie-slim \
          /ebusd --checkconfig --configpath=/cfg >"$log" 2>&1 || cfail=1
      fi
    else cfail=1; fi
  else
    # CSV root files and the lot folder only, sent as a workflow input: nothing is pushed.
    payload=$(cd "$csv" && COPYFILE_DISABLE=1 tar czf - ./*.csv "$LOT" $(own_list "$csv") | base64 | tr -d '\n')
    label="$(git branch --show-current)@$(git rev-parse --short HEAD) $(date -u +%Y%m%dT%H%M%SZ)-$RANDOM"
    if gh workflow run checkconfig.yml -R "$WORKBENCH" --ref main -f csv_tgz_b64="$payload" \
         -f label="$label" -f ebusd_fork="$FORK" -f ebusd_release="$RELEASE" >/dev/null; then
      run=""
      for _ in $(seq 1 30); do
        run=$(gh run list -R "$WORKBENCH" -w checkconfig.yml -e workflow_dispatch -L 10 \
                --json databaseId,displayTitle --jq ".[] | select(.displayTitle == \"checkconfig $label\") | .databaseId" | head -1)
        [ -n "$run" ] && break; sleep 2
      done
      if [ -z "$run" ]; then echo "FAIL: workflow run not found"; cfail=1
      else
        echo "run: https://github.com/$WORKBENCH/actions/runs/$run"
        gh run watch "$run" -R "$WORKBENCH" --exit-status >/dev/null 2>&1 || cfail=1
        # one download folder per name: the runs of steps 5 and 6 go at once
        rm -rf "${OUT:?}/${name:?}.d" && gh run download "$run" -R "$WORKBENCH" -n checkconfig -D "$OUT/$name.d" >/dev/null 2>&1 \
          && cp "$OUT/$name.d/checkconfig.log" "$log"
      fi
    else echo "FAIL: could not start the workflow (gh auth status?)"; cfail=1; fi
  fi
  [ -s "$log" ] && ! grep -Eq '\[(main|network|bus|device|update|other) error\]|\bERR:' "$log" && [ "$cfail" -eq 0 ] || return 1
  [ "$cached" = 1 ] || [ -z "$key" ] || python3 "$ROOT/scripts/check_cache.py" put "$key" --log "$log"
}

# Jobs: steps 5 to 7 run at once once the compile is done, and so do the runs within them. A job's
# output goes to a file and is printed when its step is reported, in the order of the steps; its
# exit status is read with wait.
JOBS_DIR="$OUT/check-jobs.$$"
# start <job> <command...>: runs the command in the background.
start() {
  local job="$1"; shift
  ( "$@" ) >"$JOBS_DIR/$job.out" 2>&1 &
  printf -v "PID_$job" %s "$!"
}
# finish <job>: waits for it, prints its output, returns its exit status.
finish() {
  local job="$1" pid rc=0
  pid="PID_$job"
  wait "${!pid}" || rc=$?
  cat "$JOBS_DIR/$job.out"
  return "$rc"
}
# cached_run <step> [check_cache.py inputs] -- <command...>: locally, the command through the
# result cache (scripts/check_cache.py hashes every path the command names, plus the inputs given);
# with CHECKCONFIG=actions, the command alone.
cached_run() {
  if [ "$mode" = local ]; then python3 "$ROOT/scripts/check_cache.py" run "$@"
  else while [ "$1" != -- ]; do shift; done; shift; "$@"; fi
}

if [ "$only" = hygiene ] && [ "${WORKBENCH_ONLY:-0}" = 1 ]; then
  echo "== 1/1 commit hygiene (workbench only, AGENTS.md rules 4 and 9)"
  if git -C "$ROOT" rev-parse -q --verify origin/main >/dev/null; then
    git -C "$ROOT" rev-list origin/main..HEAD | hygiene "workbench (origin/main..HEAD)" "$ROOT" yes || fail=1
  fi
  git -C "$ROOT" rev-list -n "${HYGIENE_LAST:-20}" HEAD | hygiene "workbench (last ${HYGIENE_LAST:-20})" "$ROOT" no || fail=1
  [ "$fail" -eq 0 ] && echo "HYGIENE PASSED" || echo "HYGIENE FAILED"
  exit "$fail"
fi

[ -d "$CFG/src/$LOT" ] || { echo "no $CFG/src/$LOT — run scripts/setup.sh, or set LOT_DIR"; exit 2; }
mkdir -p "$OUT"
cd "$CFG" || exit 2
echo "branch: $(git branch --show-current) @ $(git rev-parse --short HEAD), lot folder src/$LOT"

want=$(tr -d 'v \r\n' <"$ROOT/.nvmrc" 2>/dev/null | cut -d. -f1)
have=$(node -v 2>/dev/null | tr -d v | cut -d. -f1)
[ -z "$want" ] || [ "$have" = "$want" ] || echo "WARN: Node.js ${have:-not found}, .nvmrc pins major $want"

step "1/7 commit hygiene (AGENTS.md rules 4 and 9)"
base="${LOT_BASE:-}"
if [ -z "$base" ]; then
  up=$(git remote -v | awk '$2 ~ /john30\// {print $1; exit}')
  for ref in upstream/master upstream/main ${up:+"$up/master" "$up/main"}; do
    git rev-parse -q --verify "$ref^{commit}" >/dev/null && { base="$ref"; break; }
  done
fi
if [ -z "$base" ] || ! git rev-parse -q --verify "$base^{commit}" >/dev/null; then
  echo "lot branch: FAIL, no upstream ref (git fetch upstream, or set LOT_BASE)"; fail=1
else
  git rev-list "$base..HEAD" | hygiene "lot branch ($base..HEAD)" "$CFG" yes || fail=1
fi
# This repository: every commit not yet pushed, with its added lines, and the last pushed ones.
wb=main; git -C "$ROOT" rev-parse -q --verify origin/main >/dev/null && wb=origin/main
if [ "$wb" = origin/main ]; then
  git -C "$ROOT" rev-list origin/main..HEAD | hygiene "workbench (origin/main..HEAD)" "$ROOT" yes || fail=1
fi
git -C "$ROOT" rev-list -n "${HYGIENE_LAST:-20}" HEAD | hygiene "workbench (last ${HYGIENE_LAST:-20})" "$ROOT" no || fail=1
if [ "$only" = hygiene ]; then
  [ "$fail" -eq 0 ] && echo "HYGIENE PASSED" || echo "HYGIENE FAILED"
  exit "$fail"
fi

step "2/7 src/$LOT holds only .tsp and .yaml"
extra=$(find "src/$LOT/" -type f ! -name '*.tsp' ! -name '*.yaml')
if [ -n "$extra" ]; then echo "FAIL:"; echo "$extra"; fail=1; else echo "ok"; fi

step "3/7 format"
own_tsp=()
for stem in $OWN; do for f in src/$stem.tsp; do [ -f "$f" ] && own_tsp+=("$f"); done; done
if npx tsp format --check "src/$LOT/*.tsp" ${own_tsp[@]+"${own_tsp[@]}"} >"$OUT/format.log" 2>&1; then echo "ok${own_tsp[0]+ (with ${own_tsp[*]})}"
else echo "FAIL: $(grep -oE '[0-9]+ need format' "$OUT/format.log" | head -1), see out/format.log (fix: npx tsp format \"src/$LOT/*.tsp\"; on Windows check core.autocrlf=false first)"; fail=1; fi

# All definitions live in a single unified TypeSpec tree (src/main.tsp), with 7-byte composite-read
# carriers that load on both stock ebusd ($STD_RELEASE) and the extension build ($RELEASE).
step "4/7 compile"
rm -rf "$OUT/csv"
if npx tsp compile src/main.tsp --emit @ebusd/ebus-typespec \
     --option @ebusd/ebus-typespec.withMinMax=true --output-dir "$OUT/csv" >"$OUT/compile.log" 2>&1 \
   && ! grep -qE '^(warning|error) |Found [0-9]+ (warning|error)' "$OUT/compile.log"; then
  echo "ok"
else
  echo "FAIL: see out/compile.log"; tail -5 "$OUT/compile.log"; fail=1
fi

csv="$OUT/csv/@ebusd/ebus-typespec"
mode="${CHECKCONFIG:-}"
[ -n "$mode" ] || { docker info >/dev/null 2>&1 && mode=local || mode=actions; }
rm -rf "${JOBS_DIR:?}" && mkdir -p "$JOBS_DIR"
trap 'rm -rf "${JOBS_DIR:?}"' EXIT
# Stopped (Ctrl-C, SIGTERM, SIGHUP): the jobs and everything they started go too, deepest first,
# so that scancheck.py removes its containers.
kill_tree() { local c; for c in $(pgrep -P "$1" 2>/dev/null); do kill_tree "$c"; done; kill -TERM "$1" 2>/dev/null; }
stop_jobs() { local p; for p in $(jobs -p); do kill_tree "$p"; done; }
trap 'stop_jobs; exit 130' INT
trap 'stop_jobs; exit 143' TERM HUP
# Inputs of the cached fixtures besides the paths their command names (scripts/check_cache.py):
# what scripts/fixtures.py, metadata.py and hypotheses.py read without being told.
WB_IN=(--path "${EVIDENCE_DIR:-$ROOT/evidence}" --path "${BENCH_PROFILES:-$ROOT/bench/profiles}"
       --path "${HYPOTHESES_FILE:-$ROOT/hypotheses}" --path "$ROOT/scripts/metadata.py"
       --path "$ROOT/scripts/hypotheses.py" --image debian:trixie-slim
       --env LOT_DIR --env LOT_BROADCAST --env OWN_FILES --env EVIDENCE_DIR --env BENCH_PROFILES
       --env DEFS_CHANNEL --env HYPOTHESES_FILE)

step "5/7 ebusd --checkconfig (on $STD_RELEASE and $RELEASE, $mode)"
count=""
t5=$SECONDS
# Before the jobs start: the binaries (two jobs must not download the same file; a failure is
# reported by the jobs), and the config folders (the scan check reads out/cfg while ebusd loads it).
if [ "$mode" = local ]; then
  ebusd_binary "$STD_RELEASE" >/dev/null || true
  ebusd_binary "$RELEASE" >/dev/null || true
fi
if [ -d "$csv/$LOT" ]; then
  { make_cfg "$csv" "$OUT/cfg-std" && make_cfg "$csv" "$OUT/cfg"; } || { echo "FAIL: could not build out/cfg"; fail=1; }
fi

job_std() { t=$SECONDS; RELEASE="$STD_RELEASE"; checkconfig "$csv" checkconfig-std prepared; local rc=$?; lap "checkconfig $STD_RELEASE" "$t"; return "$rc"; }
job_ext() { t=$SECONDS; checkconfig "$csv" checkconfig prepared; local rc=$?; lap "checkconfig $RELEASE" "$t"; return "$rc"; }
# Scan mode: one file per address as after a scan, where ebusd refuses a message whose key is
# already loaded and stops reading that file, the OWN_FILES each with its own scan answer
# (scripts/scancheck.py). Local only.
job_scan() {
  local rc=0
  t=$SECONDS
  ebusd_binary "$RELEASE" >/dev/null
  cached_run scancheck --image debian:trixie-slim -- \
    python3 "$ROOT/scripts/scancheck.py" "$OUT/cfg" --ebusd "$EBUSD_BIN" --lot "$LOT" || rc=1
  lap "scan selection" "$t"
  return "$rc"
}
# Plain load: --checkconfig skips ebusd's duplicate check, so a second message on the ID of
# another (a twin at another level, AGENTS.md rule 3) passes above and stops every real ebusd
# from loading its files. Every set of lot files a scan loads together, with the root and own
# files, loaded as an installation does, every level granted (scripts/fixtures.py load). Local only.
job_load() {
  local rc=0
  t=$SECONDS
  ebusd_binary "$RELEASE" >/dev/null
  cached_run plainload "${WB_IN[@]}" -- \
    python3 "$ROOT/scripts/fixtures.py" load "$csv" --ebusd "$EBUSD_BIN" || rc=1
  lap "plain load" "$t"
  return "$rc"
}
# Stock Home Assistant discovery of ebusd (mqtt-hassio.cfg): no field may get a device class its
# unit does not fit, as a name containing "temp" with a unit in bar did (scripts/hassio-classes.py).
job_hassio() {
  local hrep rc=0
  hrep=$(python3 "$ROOT/scripts/hassio-classes.py" "$csv") || rc=1
  grep -v '^note: ' <<<"$hrep" || true
  return "$rc"
}

# Step 6, one job per language. A translation file the base ref does not have belongs to the
# fork: its keys must all match. One the base has (de.yaml of upstream): the keys the fork added
# must match, upstream's are only counted. Either way, a language with keys of the lot files must
# have them all. The message count is compared with the English one when the step is reported;
# the job leaves it in the jobs folder (count.<lang>).
job_lang() {
  local y="$1" lang="$2" opt=--strict rep lcount lfail=0
  t=$SECONDS
  if [ -n "$base" ] && git cat-file -e "$base:$y" 2>/dev/null; then
    git show "$base:$y" >"$OUT/base.$lang.yaml"
    opt="--base=$OUT/base.$lang.yaml"
  fi
  rep=$(python3 "$ROOT/scripts/i18n-keys.py" "$csv" check "$y" $opt --complete) || { echo "$rep"; lap "$lang" "$t"; return 1; }
  echo "$rep"
  case "$rep" in *" keys, 0 for the "*) lap "$lang" "$t"; return 0 ;; esac
  if ! { npx tsp compile src/main.tsp --emit @ebusd/ebus-typespec \
           --option @ebusd/ebus-typespec.withMinMax=true \
           --option "@ebusd/ebus-typespec.translations=$y" --output-dir "$OUT/csv.$lang" >"$OUT/compile.$lang.log" 2>&1 \
         && ! grep -qE '^(warning|error) |Found [0-9]+ (warning|error)' "$OUT/compile.$lang.log"; }; then
    echo "$lang: FAIL: see out/compile.$lang.log"; tail -5 "$OUT/compile.$lang.log"; lap "$lang" "$t"; return 1
  fi
  python3 "$ROOT/scripts/i18n-keys.py" "$csv" compare "$OUT/csv.$lang/@ebusd/ebus-typespec" | sed "s/^/$lang: /"
  [ "${PIPESTATUS[0]}" -eq 0 ] || lfail=1
  if checkconfig "$OUT/csv.$lang/@ebusd/ebus-typespec" "checkconfig.$lang"; then
    lcount=$(grep -o 'found messages: [0-9]*' "$OUT/checkconfig.$lang.log" | tail -1)
    printf '%s\n' "$lcount" >"$JOBS_DIR/count.$lang"
  else echo "$lang: FAIL: see out/checkconfig.$lang.log"; tail -5 "$OUT/checkconfig.$lang.log" 2>/dev/null; lfail=1; fi
  lap "$lang" "$t"
  return "$lfail"
}

# Step 7. Locally, the fixtures are decoded by the binary verified above; a missing one is a failure.
job_meta() {
  local mfail=0
  t=$SECONDS
  python3 "$ROOT/scripts/hypotheses.py" check || mfail=1
  python3 "$ROOT/scripts/metadata.py" check metadata/weishaupt.toml "$csv" || mfail=1
  lap "hypotheses and metadata" "$t"; t=$SECONDS
  if [ "$mode" = local ]; then ebusd_binary "$RELEASE" >/dev/null
  else case "$(uname -m)" in arm64|aarch64) EBUSD_BIN="$OUT/ebusd-$RELEASE-aarch64" ;; *) EBUSD_BIN="$OUT/ebusd-$RELEASE-amd64" ;; esac; fi
  cached_run fixtures "${WB_IN[@]}" -- \
    python3 "$ROOT/scripts/fixtures.py" check "$ROOT/evidence/fixtures.toml" "$csv" \
      --sidecar metadata/weishaupt.toml --ebusd "$EBUSD_BIN" --release "$RELEASE" \
      --examples "src/$LOT" $([ "$mode" = local ] && echo --require-ebusd) || mfail=1
  lap fixtures "$t"
  return "$mfail"
}

start std job_std
start ext job_ext
[ "$mode" = local ] && start scan job_scan
[ "$mode" = local ] && start load job_load
start hassio job_hassio
rm -rf "$OUT"/csv.?? "$OUT"/cfg.?? "$OUT"/checkconfig.??.log "$OUT"/base.??.yaml
langs=""
for y in src/??.yaml; do
  [ -f "$y" ] || continue
  lang=$(basename "$y" .yaml)
  [ "$lang" = en ] && continue
  langs="$langs $lang"
  start "lang_$lang" job_lang "$y" "$lang"
done
[ -f metadata/weishaupt.toml ] && start meta job_meta

# Guarantee: the unified CSV tree must load on a standard ebusd that rejects >7-byte IDs.
# (Each checkconfig job's own lines, then its result, then its time.)
if finish std >"$JOBS_DIR/std.shown"; then
  grep -v '^-- ' "$JOBS_DIR/std.shown"
  scount=$(grep -o 'found messages: [0-9]*' "$OUT/checkconfig-std.log" | tail -1)
  echo "on $STD_RELEASE: ${scount:-ok}"
else
  grep -v '^-- ' "$JOBS_DIR/std.shown"
  echo "FAIL: CSV tree must load on standard ebusd ($STD_RELEASE) — see out/checkconfig-std.log"; tail -5 "$OUT/checkconfig-std.log" 2>/dev/null; fail=1
fi
grep '^-- ' "$JOBS_DIR/std.shown"
# And on the extension build ($RELEASE).
if finish ext >"$JOBS_DIR/ext.shown"; then
  grep -v '^-- ' "$JOBS_DIR/ext.shown"
  count=$(grep -o 'found messages: [0-9]*' "$OUT/checkconfig.log" | tail -1)
  echo "on $RELEASE: ${count:-ok}"
else
  grep -v '^-- ' "$JOBS_DIR/ext.shown"
  echo "FAIL: see out/checkconfig.log"; tail -5 "$OUT/checkconfig.log" 2>/dev/null; fail=1
fi
grep '^-- ' "$JOBS_DIR/ext.shown"
if [ "$mode" = local ]; then
  finish scan || fail=1
  finish load || fail=1
else echo "scan selection and plain load: not checked (local mode only)"; fi
finish hassio || fail=1
echo "-- 5/7: $((SECONDS - t5)) s"

STEP_NAME=""
step "6/7 translations"
for lang in $langs; do
  finish "lang_$lang" || fail=1
  if [ -f "$JOBS_DIR/count.$lang" ]; then
    lcount=$(cat "$JOBS_DIR/count.$lang")
    if [ "$lcount" = "$count" ]; then echo "$lang: ${lcount:-ok}, as in English"
    else echo "$lang: FAIL: ${lcount:-no count}, English has ${count:-none}"; fail=1; fi
  fi
done
[ -n "$langs" ] || echo "ok (no translation file)"
echo "-- 6/7: $((SECONDS - t5)) s, from the start of step 5 (steps 5 to 7 run at once)"

STEP_NAME=""
step "7/7 metadata and fixtures (${DEFS_CHANNEL:-stable} channel)"
if [ -f metadata/weishaupt.toml ]; then
  finish meta || fail=1
elif [ "${METADATA:-}" = required ]; then
  echo "FAIL: no metadata/weishaupt.toml on this branch"; fail=1
else echo "ok (no metadata file on this branch: metadata and fixtures not checked)"; fi
echo "-- 7/7: $((SECONDS - t5)) s, from the start of step 5"
STEP_NAME=""

step_end
lap total "$T_START"
[ "$fail" -eq 0 ] && echo "ALL CHECKS PASSED" || echo "CHECKS FAILED"
exit "$fail"
