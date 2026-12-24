# ebus-typespec decorators the Weishaupt files do not use

Audit of 2026-12-21, fork branch `weishaupt-4.0` (`0cd1027`, the 4.0.0-rc.3 base), library
pinned at `0.31.0-weishaupt.3`, ebusd `v26.1-weishaupt.1` / `.2`. The 25 Weishaupt files under
`src/wolf/` (`*.w.*`, `wtc_inc.tsp`, `hypotheses_inc.tsp`, `broadcast.tsp`) never use
`@example`, `@constValue`, `@poll`, `@condition` (only `@conditionExt`, 4×), `@chain`,
`@readonly`, `@prefixName`, `@attr`, nor the library-internal `@Internal.maxBits`, `reverse`,
`bcd`, `hex`; `@unit` appears 63×.

What each does was read in the library (`lib/decorators.tsp`, `src/csv_emitter.ts`) and, where
the CSV reaches ebusd, in ebusd (`src/lib/ebus/data.cpp`, `message.cpp`, `mqtthandler.cpp`).
Neither `guidelines.md` of ebusd-configuration nor the library's style guide forbids or asks
for any of them; `scripts/check.sh` accepts every one that compiles without a diagnostic.

## Ranking

| # | Decorator | Value | Risk | Recommendation |
|---|---|---|---|---|
| 1 | `@Ebus.example` | evidence bytes beside the definition, visible in an upstream pull request; no self-test of its own (the fixtures are the test) | none: not emitted, CSV unchanged | adopt, written qualified, with the workbench check that each one is a fixture reading (prototyped) |
| 2 | `@condition(Id.Id.sw/hw, …)` | one file per family instead of near-duplicate files; the upstream idiom for firmware variants | medium: changes what loads at a scan; needs scancheck and bench | adopted for the remote control WCM-FB (4.0.0, owner, 2026-12-21); the other file splits stay |
| 3 | `BI0_3` (library, `@Internal.maxBits`) | exact 3-bit P51 field of `ga306` (an in-file scalar compiles but is ignored) | low, but a library release and pin | prepared: library `0.31.0-weishaupt.4`, fork branch `bi0-3-pin` |
| 4 | `@poll` | values for stock ebusd users without asking | bus load, unrelated to the bridge | set aside for now (owner, 2026-12-21) |
| 5 | `@chain` | one message for a multi-telegram block (parameter blocks, fault history) | medium: no bus saving, new names in metadata | not now |
| 6 | `@constValue` | none on reads as emitted | — | no |
| 7 | `@readonly`, `@prefixName`, `@attr` | none for our files | — | no |
| — | `@reverse`, `@bcd`, `@hex` | already covered by predefined types | — | no |
| — | `@unit` | already where a unit applies | — | nothing missing found |

## `@example`

**What it does.** `@example(desc, q, a)` on a model stores a telegram: `q` the query (PB, SB and
the data bytes, without the length byte, per the library's documentation), `a` the answer data.
The decorator validates the hex and keeps the example in the program state; the accessor
(`geExamples`, sic) has no caller in the library, its tests, the pinned build, ebusd-configuration's
`utils/` or ebusd. Nothing emits, decodes or tests it: the CSV is byte-identical with or without
it (checked, see "Prototype"). No upstream file uses it (0 occurrences in `src/`).

**It must be written `@Ebus.example`.** The TypeSpec compiler (1.x) has a built-in `@example` of
its own; with `using Ebus;` the bare name is an `ambiguous-symbol` error and nothing compiles.
This is likely why no upstream file uses it. Minor library defects for an upstream note: the
name clash (renaming, e.g. `@telegram`, or documenting the qualified form), the accessor's name,
and the answer stored unparsed (`a`, not `an`).

**Our evidence bytes as examples.** Yes, and only through `evidence/fixtures.toml`: a reading
there is already traced to its record (bytes and day) and decoded by ebusd to the recorded
value (step 7 of `check.sh`). An `@example` is then a copy of a reading: `q` = PB SB of the
definition + `master`, `a` = `slave`. Without a check it would be a second, unverified copy that
can drift; with the check it adds no new claim and needs no new evidence (rule 3).

**What it buys.** Self-testing comes from the fixtures, not from the decorator. Its value is
for readers of the source: the upstream reviewer of a pull request sees the bytes the definition
was established from, next to the definition, where neither `evidence/` nor `fixtures.toml`
travels. That is real for the maintainer review (and for anyone reading the fork), and costs
nothing at runtime.

**Bench profiles.** Their bytes are cited from evidence records too, but they are not checked
reading by reading against a definition: an example taken from a profile goes through
`fixtures.toml` first, like any other.

**Adoption rule.** Examples only from fixture readings, a few per message (the first reading and
one that changed against the panel), never invented; the workbench check refuses any other.

## `@condition`

**What it does.** A condition on the message line (`[name=values]` prefix) evaluated by ebusd at
runtime. `@condition(Id.Id.sw, ">=401")` references the scan identification of the circuit's
own address; the emitter writes it as a condition on circuit `scan`, field `SW` (or `HW`).
`@conditionExt` names another address. Upstream uses `@condition` 281× in 28 files, notably
`Id.Id.sw` comparisons in Vaillant files for firmware variants of a message. A message whose
condition is false is not available (reads and MQTT skip it).

**Against our file splits.** ebusd chooses files at scan time by identification, software and
hardware in the file name; conditions act per message after loading.

- `08.w.ga306.SW0306` (reads at `f6`, keyed by the `08` scan): the split already does what a
  condition would (`@conditionExt(Id.Id.sw, 0x08, "306")` on messages of a shared file). The file
  loads only for that software, at zero runtime cost, and is what stock ebusd expects. Keep it.
- `35.w.fs1.HW0000` (remote control WCM-FB) restates every message of `35.w.fs1` and adds the
  `Fb*` hypotheses. One `35.w.fs1` with `@condition(Id.Id.hw, "0")` on the `Fb*` messages would
  remove the duplicate file (the FS 2.0 answers hardware `ffff`, 65535, which fails the
  condition). Costs: the `Fb*` messages then load, inactive, on every FS 2.0; `scancheck.py`,
  the bench profiles, `fixtures.py` (file sets per address) and the metadata (file-keyed
  entries) assume the split and must be re-checked. Worth one trial branch, not a default.
- The files without `SW`/`HW` that load for devices the vendor tool reads otherwise (plan,
  "Device recognition"): a condition on `sw` could gate the few messages that differ, where a
  new file per software would duplicate the rest. Decide case by case, with the reads of such a
  device on record.

Recommendation: keep file splits for whole devices; use `@condition(Id.Id.sw/hw, …)` inside a
file when only a few messages differ by firmware, as upstream does.

**On a value of the same file** (first use 2026-12-24: `InstallerParameters9` of `bc1` to `bc4`, on
`InstallerParameters8.FlueGasDamper`). ebusd polls the tested message for good (about one request every 6 s for
the whole bus), and the conditioned message is absent until it has been read. So: only where showing the value
would be wrong, not to save a read. Needs library `.6`: earlier builds emit the field name in mixed case and no
circuit, and the condition is then never true or tests another device.

## `@maxBits` and `@reverse` (P51 and I40 of `ga306`)

Both are library-internal decorators (namespace `Internal`) on scalars: the library's own types carry them, a definition
file is not meant to. Tried in a scratch compile (not committed): `@Internal.maxBits(3)
scalar BI0_3 extends BI0_4;` in the file compiles without a diagnostic, but the CSV still says
`BI0:4`: the emitter takes the length from the library's base type, so the narrower scalar is
silently ignored.

- **P51** (`InstallerParameters6.DHWSwitchDiff`, three bits by the vendor table): the narrowest
  field from bit 0 is `BI0_4` (fork library), so bit 3 is read too (0 in every read; the file's
  comment says so). A clean field needs `BI0_3` in the library itself (`@Internal.maxBits(3)`,
  ebusd type `BI0:3`), in the library fork and later upstream, then a pin. Small, low risk; worth it
  when the library fork is next released, not alone.
- **I40** (`Counters.BurnerStarts`, high byte first): already `UIR`, the predefined big-endian
  type. Nothing to do.
- `@bcd`, `@hex`: `BCD`, `HCD`, `PIN` exist; none of our fields is BCD.

## `@poll`

**What it does.** `@poll(n)` makes a read line `r<n>`: ebusd polls it, one message per
`--pollinterval` (default 5 s); a message of priority `n` is polled `1/n` as often as one of
priority 1 (`MessageMap::getNextPoll`). The emitter drops it on messages with `@auth`. Upstream:
13 uses, all Vaillant (yield counters at 9, a recovery unit at 2 and 9, two values at 1).

**Stock ebusd.** Without `@poll` and without MQTT, nothing of ours is polled: values come only
on request. With the stock Home Assistant MQTT configuration (`mqtt-hassio.cfg`,
`filter-seen = 5`), every active read that passes the filters is already given priority 5 and
polled, `@poll` or not; only `@poll(1)`…`@poll(4)` changes the order. So `@poll` matters for a
stock MQTT user only as a priority above 5, and for a user without MQTT as "poll this at all".

**Our bridge.** It polls on its own schedule (the companion contract's `poll` class: `cyclic`,
`on_demand`, from the vendor tool's behaviour) and is unaffected by the CSV priority unless its
bundled ebusd runs with a poll interval, which would then add bus traffic beside the bridge's.

**Bus load.** One telegram per interval is little, but the WTC automats and the WCM share one
bus with the vendor tool's and the system manager's traffic; the raw probe of 2026-12-16 (plan)
shows a stock ebusd losing requests over a slow link. Priorities 1 to 4 would make stock HA
installations read those messages more often than the bridge does.

**Decision (owner, 2026-12-21): set aside for now.** 1, 2 and 3 of the ranking go ahead.
The recommendation stands for a later decision: If the owner wants stock users to see live values without
configuration: `@poll` only on a handful of messages whose metadata `poll` is `cyclic` with
`poll_basis = record` (the boiler and module status and flow temperatures), at 5 or more, after a
bench run with stock ebusd and the bridge side by side. Nothing on settings, counters or
hypotheses.

## `@constValue`

The emitter writes `=<value>` in the divisor/values column (Wolf's own templates use it for the
fixed 4-byte suffix of their register writes: `=9d010000` in the compiled CSV). ebusd treats `=`
as a constant written on send and **not verified on receipt**; only `==` verifies, and a
mismatch then fails the whole read (`RESULT_ERR_OUT_OF_RANGE`). The emitter never writes `==`
(a value given as `"=x"` would produce it, outside the documented use). So on our reads it would
hide a byte and check nothing.

No fixed answer byte qualifies anyway: the first byte of a memory read (`memr.FirstByte`) is 0
or the number of bytes asked for when the data read 0; register reads answer data only; the
`ign` bytes of the parameter and counter blocks are unknown, not established constants. Our
writes compute their first ID byte (`@wcrc`) and carry no fixed suffix. No use.

## `@chain`

Chains several request IDs (same PB SB) into one message whose answers are concatenated, each
part up to a given length (upstream: 17 uses in 7 files, TEM and Vaillant). ebusd still sends one telegram per part: no
bus saving. Candidates would be the five `InstallerParameters1`–`5` reads of a boiler (one block
with its check byte) or the fault-history slots. It would rename or merge messages that the
metadata, the fixtures, the bridge and the companion address one by one, for a cosmetic gain.
Not now.

## `@readonly`, `@prefixName`, `@attr`

- `@readonly` drops the write line of a model that inherits a write template. Our read-only
  messages inherit only the read base (`crcr`, `memr`): nothing to drop.
- `@prefixName` prefixes field names of included models; our includes keep their field names.
- `@attr` emits extra columns only with the emitter option `withAttributes`, which the upstream
  compile does not set: no effect on the released CSV.

## `@unit`

A scan of the compiled English CSV (fields with an empty unit and no value list whose name, or
message name for a single `value`, says temperature, time, pressure, power, speed or load; field
groups found by their type column, since a message may carry an empty or a `crc8` column before
its fields) finds none that misses a unit: the 63 uses
sit on the shared scalars (`temp10`, `seconds`, `pressure10` …), which carry the unit to every
field. What remains has no unit by nature: time-of-day fields (`TTQ`, `BTI`), status bits, counts
(`PowerOnCount`), the `ManufacturerSettings` hypotheses of the boilers (S11 to S64, each
documented "raw": times, temperatures and loads whose scale is not established), and `FanSpeedStage1`/`2` of the oil
automat, a code (2700 or 3500 + 20 × value, in 1/min) that ebusd cannot scale (no offset): a unit
on the raw value would mislead.

## Prototype: `@example` on `08.w.ga306.SW0306`

Fork branch `decorators-example` (local, from `weishaupt-4.0`), commit `83ea9a3`: the six readings
of the `wtc15a-sw0306-third-party-reads` block of `evidence/fixtures.toml` as two `@Ebus.example`
on each of `InstallerParameters6`, `InstallerParameters7` and `Counters`, byte for byte.

Workbench branch `decorators-audit` (from `weishaupt-4.0`): `scripts/fixtures.py check
--examples <lot folder>` refuses an `@Ebus.example` that is not a reading of the same circuit and
message (query = PB SB + master, answer = slave); `check.sh` step 7 passes the lot folder; a unit
test in `tests/test_coverage.py`. An `@Ebus.example` the check cannot read (symbol arrays,
a constant) is reported as a problem, not skipped. The parser reads the source (the decorator is not emitted): the
message is the next `model`, the circuit the innermost `namespace x {` before it, which holds for
our files; a shared model in `wtc_inc.tsp` would need its circuits named another way before
examples go there.

`scripts/integrate.sh` on the prototype (`CHECKCONFIG=local`, `METADATA=required`): ALL CHECKS
PASSED, step 7 reporting "6 in src/wolf, each a reading above"; the compiled CSV tree is
identical (`diff -r`) to the one of `weishaupt-4.0`. A first try with the bare `@example` failed
to compile (`ambiguous-symbol`). Unit tests: OK.

## Decided and done (owner, 2026-12-21)

`@poll` is set aside for now; 1, 2 and 3 of the ranking were carried out. Then « on finit les
décorateurs » (owner, 2026-12-21): the examples and the condition go into 4.0.0, `BI0_3` is
prepared for the next library release. All local until pushed.

### 1. Examples on every Weishaupt file

Fork branch `decorators-example`, fast-forwarded into the local `weishaupt-4.0` up to `f3a386f`.
Every message of the lot with a reading in `evidence/fixtures.toml` carries one example: its first
read (or the first reading of a write or passive message), and a second only where a later
reading of the same kind changed the value and carries a note (a change beside the panel). A
numbered family of one circuit (program slots, fault counters, fault-history slots, parameter
blocks) has examples on its first member only. 454 examples (6 on `ga306`, 448 on 440 messages of
13 other files), 964 added lines; the description is the reading's note or the decoded values.
The WRSol files (`tem/`) are left out (not Weishaupt). `check.sh`: ALL CHECKS PASSED, step 7
"@example: 454 in src/wolf, each a reading above", the CSV tree unchanged.

### 2. Hardware condition in place of the `HW0000` files (adopted for 4.0.0)

Fork `weishaupt-4.0` commit `139993e` (after `f3a386f`). The 120 `Fb` hypotheses of each
remote-control file move into `35.w.fs1` / `75.w.fs2` under `@condition(Id.Id.hw, "0")`, emitted
as `[id_hw=0]` on the scan's `HW` field of the file's own address; the two `HW0000` files go.

What ebusd does with it, v26.1 stock and fork build, scan mode with injected scan answers (no bus):

| Device at 35 / 75 | `find -f -c fs1/fs2` | `find -f -l * …` | `Fb` at their level | `find -a … Fb` |
|---|---|---|---|---|
| FS 2.0 (HW `ff ff`, read `-`), files | 168 / 163 | 173 / 167 | none | none |
| FS 2.0, condition | 168 / 163 | 173 / 167 | none | 120 (listed as conditional) |
| WCM-FB (HW `00 00`), files | 168 / 163 | 293 / 287 | 120 | 120 |
| WCM-FB, condition | 168 / 163 | 293 / 287 | 120 | 120 |

The condition resolves per address: an FS 2.0 at 35 with a WCM-FB at 75, and the reverse, give
each address its own counts. Checks: `integrate.sh` ALL CHECKS PASSED (metadata, hypotheses,
translations and fixtures unchanged in result; 1693 CSV lines instead of 2174, 1329 messages
either way); `BENCH=1`: 24 of 24 runs on stock and on fork ebusd. The bench got a `finds`
assertion (an ebusd find and the number of messages it must list): the test installation's FS 2.0
units list no `Fb`, the WCM-FB profile lists 120 at 35 and at 75.

Assessment. For ebusd and for a client that lists with `find` (without `-a`) the two layouts are
equal; the condition removes 481 duplicated CSV lines and two source files. Against it:

- `info` names `35.w.fs1.csv` for a WCM-FB as for an FS 2.0. Neither consumer keys on that:
  the bridge (0.5.1, `model.loaded_circuits`) and the companion take only the circuit (third part)
  of a loaded file name; the companion's `has_file` matches `35.w.fs1` for either hardware;
  `subset_files` holds only the WRSol file. The bridge lists the hypotheses it reads with
  `find -f -c <circuit>` (no `-a`), at the level ebusd was granted: on an FS 2.0 the trial lists no
  `Fb` there, as the probe shows with `-l *`. Its count of 51 hypotheses listed on the test
  installation (bc1 5, bc2 5, em2 8, em3 10, fs1 5, fs2 4, fs3 5, ka 9; field reading of
  2026-12-21) is therefore unchanged. The metadata would carry one file per remote-control
  circuit instead of two (`room1`, `room2`).
- `scripts/scancheck.py` no longer had a WCM-FB answer to try (no address has two files). It now
  tries each lot file once more with each software or hardware value its own scan conditions test
  (`35.w.fs1` and `75.w.fs2` at hardware `0000`), in every combination as for two files, and
  checks with `find -f -l *` that the conditioned messages are available exactly where the answer
  meets the condition. The bench keeps its `finds`.
- On an FS 2.0, `find -a` shows the 120 hypotheses as conditional entries.
- The texts that named the files were rewritten: 120 hypothesis notes, the comments of
  `metadata/weishaupt.toml` and the five translation files (fork, same commit),
  `companion-contract.md`, the schema, the docstrings of `metadata.py`, `fixtures.py` and
  `scancheck.py`, `tests/test_file_keyed.py`, the CHANGELOG and notice of 4.0.0, the evidence
  record `remote-control-registers` (the earlier layout kept as history).

Equal to the split by file for ebusd, the bridge and the companion, simpler in the source.
Adopted for 4.0.0 (owner, 2026-12-21). Checks on fork `weishaupt-4.0` at `139993e`: `integrate.sh` with
`METADATA=required` ALL CHECKS PASSED (scan selection 42 runs, with the hardware-`0000` answers);
`BENCH=full` 48 of 48 runs on stock and fork ebusd; unit tests 316, OK. The CSV against the
4.0.0-rc.3 archive: every file identical but `35.w.fs1` / `75.w.fs2`, each the rc.3 file plus the
condition line and the 120 lines the `HW0000` file added, now prefixed `[id_hw=0]`.

### 3. `BI0_3` in the library fork, P51 on three bits

Library: branch `bi0-3-type` of `aghulas/ebus-typespec` (worktree
`~/dev/_sessions/typespec-bi03`, from `weishaupt` `0989629`), commit `7e664b3`: `BI0_3`
(`@Internal.maxBits(3)`, emitted `BI0:3`) beside `BI0_4`, the emitter test of bit ranges extended;
`npm run build` clean, `npm test` 94 of 94. Fork: commit `5190d70` on `decorators-example` (not
in `weishaupt-4.0`): `DHWSwitchDiff: BI0_3` in `08.w.ga306.SW0306`. The only CSV change is
`BI0:4` → `BI0:3` on that field; the request is unchanged; the six recorded answers decode as
before (bit 3 was 0 in each); `--checkconfig` loads it on stock and fork ebusd.

A local library in the checks: `LIB_PACKAGE=none TYPESPEC=<built checkout> scripts/integrate.sh`
installs the checkout over the pin (`npm install --no-save`, with the compiler version the
library names); the checkout must be built first (`npm ci && npm run build`). Without it, the
branch fails to compile on the pinned `0.31.0-weishaupt.3` (no `BI0_3`).

For a release: `release.sh` runs `integrate.sh` and records the library version of
`out/integration`, so it must use a pinned build, not a local checkout. Prepared (2026-12-21,
local): the version commit `9aa7689` "version 0.31.0-weishaupt.4" on `bi0-3-type` (as `0989629`
was for `.3`), its `npm pack` tarball `ebusd-ebus-typespec-0.31.0-weishaupt.4.tgz` (sha256
`9b40d5c8…7c6ebe`) with `typespec-sha256sums.txt` and the release notes, outside the repositories
in `~/dev/_sessions/typespec-bi03-pack/`; and the fork branch `bi0-3-pin` on `weishaupt-4.0`:
`3e88f27` moves the pin in `package.json` to
`releases/download/v0.31.0-weishaupt.4/ebusd-ebus-typespec-0.31.0-weishaupt.4.tgz` (the fork
commits no lock file), then `75288ee`, P51 as three bits. Order: the library branch onto
`weishaupt` of `aghulas/ebus-typespec`, the tag `v0.31.0-weishaupt.4` on `9aa7689` and its
GitHub release with the two files; only then `bi0-3-pin` onto the fork's `weishaupt-4.0`, whose
install would otherwise fail on a missing asset (it does today: `integrate.sh` on `bi0-3-pin`
stops at `npm install`). Checked instead on a scratch branch with the P51 commit and without the
pin, the library checkout at `9aa7689`: ALL CHECKS PASSED, the CSV differs from `weishaupt-4.0`
only by `dhwswitchdiff BI0:4` → `BI0:3`. Upstream, the type is one more line beside the others of
`lib/types.tsp`, for a pull request when the maintainer takes the earlier ones.
