# Plan

State verified against the repositories on 2026-11-27. When this file and a repository disagree,
the repository is right: correct this file. Release history is in `CHANGELOG.md`.

## Roadmap (2026-11-27)

*State on 2026-12-01 (this paragraph replaces the one of 2026-11-27; the numbered items below keep
their history):* deployed are the definitions `weishaupt-2.1.1`, bridge `weishaupt2mqtt` `v0.1.5`
(add-on 0.1.8, which bundles the definitions 2.1.1), companion `ha-weishaupt` `v1.6.0`. Published
since, not deployed: the definitions `weishaupt-2.2.0` and the bridge `v0.1.9` (2026-12-02; its add-on 0.1.9,
which bundles 2.2.0, is prepared and not pushed). One local commit waits on `weishaupt` (`SwitchOnRuntime`, 0 = off in the
comment; not pushed, not released). What is open is listed under
"State on 2026-12-01" below. What is left is about other people, in this order:

1. *Done (2026-11-27):* **Answer the two outside issues.** `aghulas/ha-weishaupt#1` (a WTC-OB with
   a WCM-FS 2.0, room-unit software `2726`, asking how to trigger the hot-water push: its `05 07`
   telegram decoded with `PowerDemand`, a read-only capture method proposed) and
   `aghulas/weishaupt-ebus#1` (the author of `ebus2mqtt` reusing the check byte and the write
   format). Both stay open; close `weishaupt-ebus#1` after a few days. Captures on
   `ha-weishaupt#1` would be the first evidence from a second installation.
2. **Make the MQTT architecture installable by an outsider.** First GitHub release of
   `weishaupt2mqtt` with notes (only tags so far), a bridge README a newcomer can follow, the MQTT
   path in `docs/release-readme.md` and the front `README.md` (neither mentions the bridge), then a
   cold read as for 0.6.x. In progress; publishing on the owner's word.
3. **Beyond one installation.** Work the captures of `ha-weishaupt#1` when they come; compare with
   what `ebus2mqtt` established on a WTC 15-A/25-A. *Compared offline 2026-11-27
   ([record](../evidence/second-installation-ebus2mqtt.md)): its published room-unit registers,
   63 program windows, status broadcast and check bytes decode with our definitions to its own
   values, one register differs in meaning, and it questions three names of `KaStatus` and the
   "cascade manager" wording around `f1`. Third-party data: no definition added or changed.
   Open: the read-only probe listed at the end of the record (`50 03` on both automats, the
   operating mode `12 01` and the clock registers on `35`), once the adapter is back.*
   *Wording corrected the same day on the owner's word, nothing else: `f1` / `f6` described as
   held by the system manager here and seen without one elsewhere (`docs/ebus-protocol.md`,
   `evidence/broadcast-kastatus.md`); two known limits in the notice (`InstallerParameters1`–`5`
   established on a WTC-GB, room-unit registers and programs compared on a second
   installation); the comment of `PowerDemand` of the three room units and its French key on
   `weishaupt` (`388889e`, local, `scripts/integrate.sh` green). That comment is in the
   compiled CSV (three lines, English and French): it goes out with the next definitions
   release, which the owner decides. Left as it is: the label "Heat demand to the cascade
   manager" of `metadata/weishaupt.toml`, a string accepted by the owner. The names of
   `KaStatus` wait for a bus read on site.*
   *Boiler automat files limited to software 1104 (2026-11-27, prepared locally, not
   released):* `08.w.bc1` / `18.w.bc2` renamed `08.w.bc1.SW1104` / `18.w.bc2.SW1104` on
   `weishaupt` (`c47596b`), so `--scanconfig` loads them only for automats scanned with software
   `1104`; another software gets `08..hc` at `08`, no file at `18`. Same 1 099 messages and CSV
   contents, circuits `bc1` / `bc2`; the metadata changes only in `circuits[].file`
   ([record](../evidence/bc-automat-software.md)). `scripts/integrate.sh` green. Draft in
   `CHANGELOG.md` and the notice. Waits for the owner: version (1.4.0 proposed, 1.3.3 possible)
   and release; then the bridge rebuild (`DEFS_VERSION`) and the metadata copies of the
   companion and the bridge follow by their own sessions, no code change needed there. A scan
   condition (`@condition(Id.Id.sw)`) was tried first and dropped: the extension build does not
   resolve `fills` to unavailable messages (`--checkconfig` error), a candidate fix for
   `aghulas/ebusd` (`MessageMap::resolveFills`).*
   *Which automat software shares that layout (2026-11-27, vendor tables, static analysis,
   [record](../evidence/automat-firmware-tables.md)):* the tool picks `WH<major software>928` for
   every hardware-5 automat, so all 11.xx use `WH11928`; `WH10928` differs only in three live
   bytes of `Operation` / `FanOperation`; 00–02.xx and 9x.xx also in `FaultCounters1`–`2` and
   two temperatures. The WTC 25-A gets `0003362`; its third-party block decodes in range there
   and `0x20` / `0x21` (P42 / P43) agree with its display: supported, not established. No
   definition changed. A known-limit sentence for 1.4.0 is drafted in `docs/release-readme.md`.
   **Owner decisions:** (a) keep that sentence in the 1.4.0 notice; (b) keep `SW1104` exact
   (recommended) rather than one file per 11.xx version; a range condition (`1100-1199`) would
   first need the `resolveFills` fix in `aghulas/ebusd` and one read of another 11.xx automat;
   (c) whether to ask the author of `ebus2mqtt` (on `aghulas/weishaupt-ebus#1`) for the answers
   to `e3 b2 27`, `f7 b2 33`, `fb b2 3f` and the display values, the evidence a WTC 25-A file
   would need (the table predicts `0x2e` = `ff`, P20 −1 K, and `0x37` = `29`, P30 41 °C).
4. *Done (2026-11-27, owner's word):* status note posted on #717 (the later write topics no longer
   depend on #1825 or #8, a second installation, release 1.3.2), and a reply on
   `aghulas/weishaupt-ebus#1` asking the author of `ebus2mqtt` for a scan result, the
   identification of `f6`, and raw `05 07` / `50 00` samples; that issue stays open for the
   `50 03` probe on site. Answered the same day with all three (record, section 7): `f6`
   identifies as `WWST1` with the automat's versions, the `05 07` sample decodes with
   `PowerDemand`, the memory block confirms the other layout; replied on the check byte. No capture yet on `ha-weishaupt#1`. Earlier text of this item:
   **Upstream.** #717, #1825 and #8 have had no review and no activity since 2026-11-18. A short
   note on #717 that the write topics no longer depend on #1825 or #8 (`docs/upstream-topics.md`),
   on the owner's word.
5. **Low priority, next vendor service-tool pass:** program selector `12 01` (*defined read only
   2026-11-27, item 8; one read of a unit in standby or setback left*), `e6fd` lower bound
   (*8.0 from the manual, 2026-12-16*),
   the installer parameters left out of `InstallerParameters1`–`5`.
6. **Housekeeping:** the GitHub support request to purge pre-rewrite commits
   (`out/github-support-request.md`, to be sent by the owner). *Done (2026-11-27, owner's word):* merged
   branches of `aghulas/ha-weishaupt` deleted on the fork and locally (three remote, five local;
   each commit already in `main`); kept: `maint-0.1`, the branches behind #717, #1825 and #8, and
   the proposal branches of the ebusd fork.

7. **Vendor codes in the metadata (study, 2026-11-27).** Proposal in
   [design-vendor-codes.md](design-vendor-codes.md): an optional `vendor_codes` list (code, numbering
   scheme, source) on messages and fields under schema 1; lot 1 covers 136 messages from existing
   records, lot 2 needs a manual pass and one look at a room-unit display. *Lot 1 approved by the
   owner on 2026-11-27 with the six choices of section 7, and prepared locally the same day, not
   released:* contract section "Vendor codes", `vendor_schemes` / `vendor_codes` /
   `open.vendor_codes` in `schemas/metadata.schema.json` (schema 1), the checks and the output in
   `scripts/metadata.py` with `tests/test_vendor_codes.py`, the record
   [vendor-codes.md](../evidence/vendor-codes.md) (manual pages re-read: 83258404 pp. 65–67,
   83277504 pp. 31–39, 83251704 pp. 46–51), and the data on `weishaupt` (`metadata: vendor codes,
   lot 1`): 164 codes on 136 messages (44 fields), 141 messages open (34 circuit pairs, 107 of
   lot 2). `scripts/integrate.sh` green, `scripts/release.sh 1.4.0` built locally, nothing
   published. Goes out with the boiler-file change in the next release (draft in `CHANGELOG.md`),
   on the owner's word. Next: `ha-weishaupt` shows the code as an attribute and a panel column
   (decision 5, its own session after the release). *Lot 1 released in `weishaupt-1.4.0`.
   Lot 2 prepared locally on 2026-11-27 from the manuals alone (83258404 pp. 33–71, 82–86,
   92–98, 105–110; 83277504 pp. 35–39, 52–53, 99–100; 83251704 pp. 46–47), not released:* 79
   codes on 77 messages and 2 fields (`ka` 16, `em1` 15 in scheme `wcm-ka-3`, `fs1`–`fs3` 14
   each, `em2`, `em3` 2 each, i22 on `Operation.pumpspeed`), `open.vendor_codes` 141 → 48 (37
   circuit pairs, 10 `display`, 1 `mismatch`: `ka/DHWLoadingPriority`, where the manual's 571 is
   another register), 16 messages with no number in any menu no longer listed open; two new
   sidecar reasons in `scripts/metadata.py`. Record: "Codes of lot 2" of
   [vendor-codes.md](../evidence/vendor-codes.md). `scripts/integrate.sh` green (1 099 / 687,
   vendor codes on 213 messages, 48 open), `scripts/release.sh 1.4.1` built locally, nothing
   published; draft "Unreleased (1.4.1 proposed)" in `CHANGELOG.md`. Release on the owner's
   word. What remains needs the displays, with the adapter up: items 7 to 11 of
   [owner-checklist-room-units.md](owner-checklist-room-units.md).
8. **Vendor documentation survey (2026-11-27).** Inventory of the partner portal and what each
   document unlocks, with seven follow-up tasks in order (program selector value list,
   `KaStatus` bits, phase sources, fault codes for lot 3, address table, WTC 25-A ranges,
   scheme notes): [vendor-documentation.md](vendor-documentation.md). No definition changed.
   *Tasks 1, 3, 5, 6, 7 done on 2026-11-27, prepared locally, nothing pushed:* on `weishaupt`
   `OperatingMode` (`12 01`, read only) on `fs1`–`fs3`, `em2`, `em3` with the gateway's value
   list, five messages open for P111 (`display`), and the source of phase 9 in the comments
   (WTC-OB only); records [operating-mode.md](../evidence/operating-mode.md),
   [broadcast-kastatus.md](../evidence/broadcast-kastatus.md), address classes and cyclic
   telegrams in [ebus-protocol.md](ebus-protocol.md), WTC 15-A … 32-A ranges in
   [automat-firmware-tables.md](../evidence/automat-firmware-tables.md) (section 5), scheme
   notes in [vendor-codes.md](../evidence/vendor-codes.md). `scripts/integrate.sh` green
   (1 104 messages, 692 in metadata, 53 open vendor codes). Labels accepted by the owner
   (2026-11-28); notice and `CHANGELOG.md` written for 1.5.0, `scripts/release.sh 1.5.0` built
   locally; *released in `weishaupt-1.5.0` (2026-11-28).* On site, with the adapter: item 12 of
   [owner-checklist-room-units.md](owner-checklist-room-units.md) (a unit in standby or setback
   reads 1 or 4) confirms the value list's tie to `12 01`. Left: tasks 2 and 4.
   *Task 4 (vendor codes, lot 3: fault codes) prepared locally on 2026-11-28, nothing pushed:*
   design in section 8 of [design-vendor-codes.md](design-vendor-codes.md), record "Codes of
   lot 3" of [vendor-codes.md](../evidence/vendor-codes.md) (83251704 1/2025-01 pp. 84–87,
   83258404 pp. 110, 119, 83277504 pp. 53, 106–108, addenda 83172004 p. 4). Metadata only: two
   code lists, `wtc-gb-faults` (44 numbers, W / F 11–89) and `wcm-faults` (36, 130–202), on 17
   fields (`number` of the boilers' six history slots, `ErrorCode` of `em1` and `fs1`–`fs3`,
   `ErrorStatus` of `ka`); scheme `wtc-gb` takes W / F, new scheme `wcm`; new keys
   `vendor_code_lists` and `code_lists` (schema 1, compatible), checks and
   `tests/test_code_lists.py`. CSV unchanged. `scripts/integrate.sh` green (1 104 / 692, code
   lists on 17 fields). 80 labels accepted by the owner (2026-11-28,
   [terms.md](../evidence/terms.md), "Labels of the fault codes"). *Released in `weishaupt-1.6.0`
   (2026-11-28).* Left open: what `ErrorDevice` and `ErrorType` mean (one fault on
   the bus), the phase byte of the status broadcast. Left: task 2.

### On-site display pass (2026-11-29)

The adapter was back at 17:06 after a power cycle by the owner (off the network since
2026-11-27 04:20 while powered: lost the wireless link and did not rejoin; its watchdog,
action 0, does not cover that). Display readings against the bus, nothing written:
[record](../evidence/on-site-displays-2026-11-29.md).

- *Closed:* checklist items 7 (circuit pairs: 42x–430 own circuit, 46x–470 second circuit),
  10 (i 23 = actual fan speed, bus value in 1/s), 11 (`ConfigStatus` 76), 8 for circuits 1 and 2
  ("Temp. Consigne" is `SupplyHCSetTemp`), and the two states of `H1Status` with their effect.
- *Not on the displays:* 312 "Adresse FS" is not shown and 335 "Config. FS" is empty on both
  units, so they do not explain the refusal of `fs2`; the operating mode screen carries no
  number (item 12, display side).
- *Landed on `weishaupt`, local, not pushed (2026-11-29; release on the owner's word):* three
  commits, `scripts/integrate.sh` green (1 104 messages, 692 in metadata, 1 034 fixture
  readings). (1) Metadata: 27 vendor codes read on the displays, `open.vendor_codes` 53 → 24
  ([record](../evidence/vendor-codes.md), "Codes of the display pass"). (2) `FanOperation`:
  the actual speed is in 1/s, i23 shows six times it (comments, `src/fr.yaml`). (3) `H1Status`
  on while the contact is closed, and room-unit `PowerDemand` status `0x55` = standby
  (comments). Draft entry in `CHANGELOG.md` ("Unreleased").
- *For the owner before the release:* the second circuit's slope and changeover are published
  as P124 / P125, as the unit (327.26) shows them; the manual prints P123 / P124. P337 sits on
  `ka/HeatDemandTemp` (second code beside 602). Both are in the record's notes 1 and 2.
- *Left for a next look at the displays (14 settings, expected numbers in the record's "Left
  open"):* 422–424 on the unit for circuits 1 and 2, 461–463, the user level, 313 and 526 on
  the unit for circuit 3; 523 against `em2/SupplyHCTemp` at the same instant.
- *Later the same evening (record, sections 8 to 15; not in the definitions yet):* checklist
  items 3 (a period entered on the display reads at `75` and `35`: `fs2` stores programs,
  only the bus write is refused), 4 (the third register of a holiday date is the year, two
  digits; 0 = no period) and 12 (`12 01` = 11 in setback and in standby by H1: the selected
  mode, not the state; the vendor tool numbers it 111). Boilers: Info menu of both read
  against the bus (i 13 = modulation demand in cascade, i 42 = starts / 1024, i 32, i 31,
  i 35, i 37), and on boiler 2 three parameters changed by one step and set back by the
  owner: P 41 = EEPROM `0x38`, P 49 = low nibble of `0x33` in steps of 2 s, P 32 = low nibble
  of `0x1d`; data byte 7 of the fifth block is a checksum of the parameters. One-time
  hot-water load started on the manager's display: a local function, no telegram to imitate;
  the hot-water setpoint of its `05 07` goes from the reduced to the normal value, and the
  last status bit of `KaStatus` is the hot-water load (task 2 of
  `docs/vendor-documentation.md`). Room-unit `PowerDemand` status: the vendor tool shows it
  as "Release HC" / "Release DHW" (85: heating not released; 187: both). Reset key of a
  boiler in standby: nothing on the bus. Boiler 2 off for 2.5 min: no fault raised by the
  manager, back in 2 s. Whole installation off for 50 s: every device back within 20 s of
  the signal, clock kept.
- *Vendor tool pass (18:27–18:50, display only):* about 150 registers paired with its tabs,
  [record](../evidence/service-tool-pass-2026-11-29.md); candidates and what stays ambiguous
  are in its "Result". Its remark on the boiler parameters is superseded by section 13 of the
  on-site record.
- *Landed on `weishaupt`, local, not pushed (2026-11-29, own session; release on the owner's
  word):* six more commits on the three of the first part, comments and translation keys only,
  `scripts/integrate.sh` green: `OperatingMode` (selected mode, not state), `PowerDemand` status
  (releases), `KaStatus` last status bit (hot-water load; the name `DHWPump` stays), the holiday
  third register (year, two digits), i 13 and i 42, P41 / P49 / P32 and the checksum byte. Fixture
  of the three first parameter blocks of boiler 2. Not done: `SwitchOnRuntime` in quarter hours
  (a correction of a published unit: write-up and recommendation in `docs/discoveries.md`, for
  the owner), the nibbles of P32 / P49 as fields, new vendor codes (none of sections 5 to 15
  shows a numbered screen that is not covered), the metadata labels "third register" of the
  holiday year and their `open = ["meaning"]`: *done afterwards, on the owner's yes (2026-11-29),
  in one more commit of `weishaupt`: the marker is removed and the labels read "Holiday start year" /
  "Holiday end year" (« Année de début / de fin des vacances »).*
- *Owner's decisions (2026-11-29):* the second circuit's slope and changeover stay published as
  P124 / P125, the numbers the unit displays (the manual's P123 / P124 in the `source`);
  `SwitchOnRuntime` is to be scaled to minutes (value x15, so 3 becomes 45), which changes the
  values read and written and therefore waits for a next major version (2.0), to batch with any
  other breaking change; before it ships the factor is to be proved on the display (setting
  503, "Optim. Démarr." Max: 00:45 → 01:00 must read 4 and 04:00 must read 16, then back to
  00:45, no write from the bus). In 1.x nothing changes in the definitions; the notice carries a
  known limit (`docs/release-readme.md`).
- *2.0 published (2026-11-29, evening):* `weishaupt-2.0.0` as a pre-release (owner's choice C), then the
  clients: **weishaupt2mqtt 0.1.5** (`v0.1.5`, Latest, `main` of the bridge: negative divisor as a
  multiplier, `invalid_step`, accepted range up to 2.x, Dockerfile checks the metadata file of the
  `DEFS_VERSION` it is given; default still 1.3.1) and **ha-weishaupt 1.6.0** (`v1.6.0`, Latest: same
  handling, 370 tests with the real 2.0.0 metadata), then **`weishaupt-2.0.1`** as Latest: the 2.0.0
  definitions with a notice that names the client versions instead of the pre-release banner (the
  archives differ from 2.0.0 by that notice and the version in the file names and in the metadata).
  2.0.0 stays a pre-release. Fork: `weishaupt` pushed (`cece980..bab724b`), annotated tags `weishaupt-2.0.0`
  and `weishaupt-2.0.1` on `bab724b`; checks as for every release (checksums, stock ebusd 26.1,
  1 104 messages, `SwitchOnRuntime` `UIN,-15,0-240:15,min`). The owner stated the factor proved on the
  display but gave no figures (the record says so). **Not done, owner's call:** the Home Assistant add-on
  of the bridge (`aghulas/ha-addons`, branch `weishaupt`) is at 0.1.4 and bundles definitions 1.3.1: a bump
  to 0.1.5 would show an update on the installation and goes through the deployment session; nothing
  deployed changed. **Not verified:** a real write of `SwitchOnRuntime` in minutes through the real
  ebusd (the bridge expects `-15` in the divisor column of ebusd's `find -f`; otherwise the setting stays
  read-only): one test on the installation, 15 and 45 minutes at the installer level.
- *2.x deployed on the installation (2026-11-30, deployment session, each step on the owner's yes in its
  window):* companion `ha-weishaupt` 1.5.0 → 1.6.0, then the bridge add-on `weishaupt2mqtt` 0.1.5 → 0.1.6
  (same bridge code, bundles definitions 2.0.1 + metadata; `bridge/info` reports `definitions_version 2.0.1`,
  ten circuits, online), then the metadata file of 2.0.1 (`weishaupt-metadata-2.0.1.json` with its
  `sha256sums-2.0.1.txt`) placed beside the configuration and the config entry reloaded, no core restart.
  Verified: the three room-unit `SwitchOnRuntime` settings now carry the 2.0 scale (min 0, max 240, step 15,
  `bounds_from: definitions`) — the bundled 1.6.0 metadata would give max 10 with no step, so the file is the
  one in use; the whole entity set is unchanged (715 entities, 299 enabled, no unique_id changed); no repair,
  the write guard stays off. The field-by-field diff of the 1.6.0 and 2.0.1 metadata confirms exactly three
  scale changes, all three `SwitchOnRuntime`. **Read in minutes proved end to end** on the installation: an
  on-demand refresh (read only, no write) made the three read **45 min** (3 quarter-hours × 15), the factor
  the owner had stated on the display. **Write in minutes verified** (2026-11-30, owner on site, service tool
  unplugged): on `fs1` through the bridge's installer path (guard enabled for the test, then set back off),
  `SwitchOnRuntime` written 45 → 60 (read back 60) and restored 60 → 45 (read back 45), step 15, source `ff`,
  through ebusd 26.1 with the run-time checksum; two bus writes, nothing on a boiler automat, health and bus
  signal unchanged, both write switches `false` again at the end. The bridge holds the three `SwitchOnRuntime`
  writable at installer level (the earlier `mqtt_ebusd` snapshot that showed them read-only was a boot-time
  capture, stale). Record in `out/ha-deploy-log.md`.
- *2.1.0 deployed on the installation (2026-12-01, deployment session, each step on the owner's yes in its
  window):* `weishaupt-2.1.0` (Latest) adds the room-unit clock, 15 read-only messages (`System{Day,Month,Year,
  Hour,Minute}` on `fs1`–`fs3`); nothing existing changes (field-by-field diff 2.0.1 → 2.1.0: +15 messages, none
  removed, none changed). Bridge add-on bumped to `0.1.7` (`DEFS_VERSION=2.1.0`, definitions and metadata checked
  by SHA-256; bridge code unchanged, it already accepts `<3.0`): committed and pushed to `aghulas/ha-addons`
  (`weishaupt`), the add-on updated through the store (backup taken first), `bridge/info` now reports
  `definitions_version 2.1.0`, ten circuits, online. Companion: the `2.1.0` metadata file placed beside the
  configuration (the `2.0.1` pair removed), config entry reloaded, no core restart — a second reload was needed
  because the first fell while the bridge was still rescanning `fs1`–`fs3`. Entity set: 730 (= 715 + the 15 new
  clock sensors `room_unit_1/2/3_clock_*`, diagnostic, disabled by default); 299 enabled unchanged, none removed,
  no unique_id changed. The fifteen clock values were read once against real time (read-only refresh): `fs1`–`fs3`
  = 1 December 26, 11:15, matching. Write guards stayed off throughout. Record in `out/ha-deploy-log.md`.
- *2.1.1 deployed on the installation (2026-12-01, deployment session, owner's yes in the window):* the
  installation moves to `weishaupt-2.1.1`, a documentation patch (diff 2.1.0 → 2.1.1: two descriptions only,
  `bc1`/`bc2` `InstallerParameters5`; no message, scale or entity change). Bridge add-on bumped to `0.1.8`
  (`DEFS_VERSION=2.1.1`, definitions and metadata checked by SHA-256; bridge code unchanged), committed and pushed
  to `aghulas/ha-addons` (`weishaupt`), the add-on updated through the store (backup taken first, no core restart).
  `bridge/info` reports `definitions_version 2.1.1`, `health.ok` true, ten circuits, `run_time_checksum: present`;
  integration loaded, no repair; write guards left off. The companion metadata file was left at 2.1.0 (the two
  changed descriptions have no entity effect). Record in `out/ha-deploy-log.md`.
- *Adapter, looked at remotely (2026-11-29 evening, read only):* the watchdog (120 s, action 0 =
  restart of the eBUS I/O only) fires 16 to 19 times an hour, always on its 120 s grid, one to
  three ticks apart and never more than six minutes, still at 21:09; each time the host
  connection is closed for about five seconds and ebusd reconnects. The firmware logs no cause,
  the console has no command to show it, the public firmware repository does not publish that
  code, and the bus errors seen by ebusd do not separate the ticks that fire from those that
  do not (14.4 against 13.4 per window). Build 20261109 is the latest (`ota -t`). Not changed:
  action 1 would reboot the whole adapter every few minutes while the cause stays unknown, and
  the reason the watchdog was set (2026-10-28) is not recorded here. A report on that build
  with Ethernet (john30/ebusd-esp32#226: adapter unreachable every 4–5 days, the watchdog set to
  a hardware restart does not recover it) resembles the outage of 2026-11-27 without being
  proof of it. One other network event: at 20:55:37 the host connection ended with `errno 113`
  (no route to host) once. Wi-Fi at that time: −65 to −71 dBm.
- *Adapter, test in progress (owner's yes, 2026-11-29 21:17):* watchdog interval 120 s → 300 s,
  action unchanged (0); to compare with the 16–19 restarts an hour of the 120 s setting (a rate
  of about 12 would follow the interval). Revert: 120. Its internal log restarts empty at every
  boot, so a syslog receiver (small local Home Assistant add-on, `~/dev/adapter-syslog`, being
  built offline) is the way to keep it; the adapter's console command is
  `syslog -h <host> -l 3 -s`, which the connector refuses (owner types it). Nothing installed.
- *Still open:* the `50 03` probe on the automats and the unknown registers of `35` (the
  bridge's ebusd runs without `hex` and with definitions 1.3.1; reads of defined messages
  and `grab result all` are possible on the host); item 5 of the checklist (order of the four
  control types); `DeCoupleMaxTemp` below 78.0; `12 01` with another mode selected.

### State on 2026-12-01

- *Prepared 2026-12-02, by pull request, not released (owner's decision of the day):* units on
  six boiler fields, `µA` on `Operation.ionisation`, `1/s` on `FanOperation.fanspeedset` and
  `fanspeedactual`, `bc1` and `bc2` (branch `boiler-units` of the configuration fork, one
  commit on `weishaupt`; [record](../evidence/bc-live-value-units.md)). Unit column only: no
  divisor, type or value changes. `scripts/integrate.sh` green. Draft under "Unreleased
  (2.2.0 proposed)" in `CHANGELOG.md`. Then, by their own sessions: the bridge add-on
  (`DEFS_VERSION`) and the companion's metadata file move together with the CSV (a unit
  that differs between them drops both messages); `next-300` is rebased on top. Open: the
  set speed against a display, the unit of the fault-history slots' `Ionisation`.
- *Released as `weishaupt-2.2.0` (2026-12-02, Latest, on the owner's word):* the six units
  above. Annotated tag on `27749ea` (`weishaupt` unchanged since the pull request); checksums of
  the downloaded assets verified; the metadata differs from 2.1.1 in the six `unit`, four
  `evidence` lists and its header only. Not deployed (the installation runs 2.1.1, add-on
  0.1.8).
- *Service-tool session on site (2026-12-01), `SwitchOnRuntime`:* 90 min and 4 h set in the
  vendor tool read raw 6 and 16, so the factor 15 holds at three more points; raw 0 chosen in the
  tool is taken and returned by the single-circuit unit, then restored to 45. The manual gives
  "Arrêt" below 00:15 (83277504 p. 80, P503) and the owner states that 0 and "Arrêt" are the same
  setting. [Record](../evidence/switchonruntime-quarter-hours.md). No definition changed by the
  session itself.
- *Done locally (2026-12-01), not pushed, not released:* the comment of `SwitchOnRuntime` on
  `fs1`, `fs2`, `fs3` and its French translation end with "0 = off" / "0 = arrêt" (`bf8da53` on
  `weishaupt`, one commit above `bab724b`, the commit of 2.0.1). Comment only: the CSV changes in
  three comment lines, the metadata in the `description` of the three messages; no entry of
  `metadata/weishaupt.toml` changed (the evidence lists already name the record), no fixture
  added. `scripts/integrate.sh` green. Draft under "Unreleased" in `CHANGELOG.md`. Wording
  accepted by the owner on 2026-12-01. Waits for the owner: push, version and release from the
  main session.
- *Open on the bus (read only):* `12 01` with another mode
  selected, now readable since the bridge bundles 2.0.1; the order of the four control types
  (checklist item 5, display; *settled the same day, see below*); `DeCoupleMaxTemp` below 78.0
  (a write, owner's test; *done the same day, see below*);
  `ErrorDevice` / `ErrorType` (need a fault on the bus); the `KaStatus` names and its phase byte.
- *Reads through the bridge (2026-12-01, 09:39 to 10:35 and 11:11 to 12:30, no write, no raw read;
  [record](../evidence/bridge-reads-2026-12-01.md)):* `OperatingMode` reads 11 on `fs1`–`fs3`
  and 12 on `em2`, `em3` (10:00), as recorded, and `em3` is refreshed again; no other value, so
  the tie to the gateway's mode register still rests on 11. `KaStatus` from `f1` is the
  manager's status here, not a boiler's: phase 0 and load not available with boiler 1 firing,
  temperatures = de-coupling sensor, tank and system demand; its last bit is the manager's
  hot-water load (on 10:15:26 at 45.0, off 10:29:06 at 50.0, setpoint 50.0, difference −5.0).
  `burnerstatus` is off on the idle boiler and on on the firing one (the doubt of the second
  installation is not reproduced); `burnerstatus` / `fan` / `circpump` are not separated by
  these reads (no burner start or stop in either window; collection stopped on the owner's
  word): settled by [boiler-status-demand-bits.md](../evidence/boiler-status-demand-bits.md).
  Fault logs: the bridge gives entry 0 only (code 0 everywhere, nothing new since 2026-11-20);
  191 and 181 sit behind the selector write, so `ErrorDevice` / `ErrorType` stay open, with a
  candidate reading by origin (type 3 room unit, 9 manager, 10 boiler; device 0 manager, 1
  boiler). Raw read: not possible through the bridge; the smallest way (bridge stopped ten minutes,
  stock ebusd with `--enablehex` from the workbench) is described in the record and was used
  the same morning ([raw-probe-2026-12-01.md](../evidence/raw-probe-2026-12-01.md)). No
  definition changed. Seen in passing: `counters[].count` is `null` in `bc1/faults` and
  `bc2/faults` while `FaultCounters1`–`7` hold the counts (for the bridge's session).
- *Service-tool tests on site (2026-12-01, 11:26 to 11:37;
  [record](../evidence/service-tool-control-variation-decouple-max.md)):* `ControlVariation` on
  `f5`: 2 is "outside and room", 3 is "room" (the tool's list is in the order of the values;
  each set in the tool, returned by the unit, then 1 restored and read). `DeCoupleMaxTemp`: 77.5
  taken and returned, 78.0 restored and read, so 78.0 is the upper bound. No definition changed.
  *Decided by the owner the same day: (a) value list 0 to 3 for `ControlVariation`. Done
  locally, not pushed, not released: `d418984` on `weishaupt` (`ConstantFlow`, `Outside`,
  `OutsideAndRoom`, `Room` on `fs1`–`fs3`; metadata labels, `open = ["meaning"]` dropped;
  fixtures expect the names), `scripts/integrate.sh` green, draft under "Unreleased" in
  `CHANGELOG.md`. A change of type: the release that carries it is a major version. Waits for
  the owner: version, push and release (the four labels were accepted on 2026-12-01,
  `evidence/terms.md`)
  from the main session; then the notice (three passages name `ControlVariation`), the bridge
  and the companion (which left the setting out for lack of a meaning) by their own sessions.*
  Still open:
  (b) `DeCoupleMaxTemp` writable with maximum 78.0, after one `50 23` write from `ff` at or below
  78.0 (owner's test, tool disconnected) and a lower bound from the manual. *Prepared for 3.1
  (2026-12-16), in the 3.1.0 candidate `next-310`: fork branch `defs31-decouple` makes it a setting, 8.0 to 78.0
  step 0.5 (lower bound from 83258404 p. 92), metadata `write` from `ff`, risk regulation;
  notice table 93 settings. The owner's `50 23` write of 77.5 from `ff` was taken, held 35 s and
  read back, then restored to 78.0 (2026-12-16, section 4 of the record); its two telegrams are
  the write fixture. Integrated into the 3.1.0 candidate on 2026-12-16. Seen in the manual: 552 (`DeCoupleMinTemp`) is 8.0 to 78.0 there, 0 to
  50 in the definition; taken up for 3.2.1 (`evidence/decouple-min-range.md`).* Seen in passing: the
  tool's "Write" on the room-unit tab rewrites the whole tab and left `3b 01` (start optimisation
  in effect) at `ff ff` on `f5`; open whether and when the unit computes it again.
- *Adapter:* the owner switched its watchdog off on 2026-11-29 at about 22:35 (it restarted the
  eBUS side every few minutes with no cause logged); its log goes to a syslog receiver on the
  host since the same evening. Open: the cause of the outage of 2026-11-27, and whether the bus
  side hangs for good now that nothing restarts it. Read the syslog first after any outage.
- *Earlier hand-written CSV files compared (2026-12-01, no bus read, no definition changed;
  [old-csv-hypotheses.md](old-csv-hypotheses.md)):* of 268 registers they name, 194 are defined
  and 63 of the other 74 are already vendor candidates; `50 10` (`FsStatus`) is not on this bus.
  Settled with data already here: the check byte of the boilers' parameter block (EEPROM `0x51`)
  follows the rule of the old catalogue in 13 recorded blocks; "primary / secondary" for the
  status `66` / `ee` of `05 07` and the fuel-type list of its byte 9 are refuted. Found on the
  way, in the ten-day export: bits `02` and `20` of the third status byte of `50 0a`
  (`burnerstatus`, `fan`) follow the manager's demand, not the burner or the fan. Open, each
  with its read-only test in the page: byte 2 and byte 9 of the manager's `05 07`, the phase as
  fault number, `50 09` from the room units, register `09 01`. Next: records for the check byte
  and for the two status bits, then the owner decides what enters `weishaupt`.
- *Record for the check byte of the boilers' parameter block (2026-12-01, offline, no definition
  changed; [record](../evidence/bc-parameter-block-check-byte.md)):* EEPROM `0x51` follows from
  `0x1b`–`0x50` by the rule written in the record, in all 13 recorded reads of the block (5
  different contents); only the start `0x1b` and the constant `0x21` fit. Not verified: other
  software, what the automat does with a wrong byte, any write. Waits for the owner: a comment
  on `InstallerParameters5` and a recomputation of the byte in `scripts/fixtures.py`, both
  proposed at the end of the record.
- *Done locally (2026-12-01), not pushed, not released:* both proposals of that record, accepted
  by the owner. The comment of `InstallerParameters5` on `bc1` and `bc2` and its French
  translation say that the byte at EEPROM `0x51` is the check byte of the block `0x1b` to `0x50`
  (`866fc29` on `weishaupt`, one commit above `51348c1`, the commit of 2.1.0; comment only, the
  ignored field is unchanged, the metadata entry names the record). `scripts/fixtures.py`
  recomputes the byte from the five recorded answers of each boiler and fails on a mismatch
  (2 blocks checked today), with unit tests for a good, a corrupted and an incomplete block.
  `scripts/integrate.sh` green, 64 unit tests pass. Draft under "Unreleased" in `CHANGELOG.md`.
  Wording accepted by the owner on 2026-12-01 ([terms](../evidence/terms.md), last section).
  Waits for the owner: push, version and release from the main session.
- *Record for the two status bits of the boilers (2026-12-01, offline, no definition changed;
  [record](../evidence/boiler-status-demand-bits.md)):* bits `02` (`burnerstatus`) and `20`
  (`fan`) of the third status byte of `Boiler1Status` / `Boiler2Status` equal the manager's
  demand in 57 095 and 57 109 of 57 119 telegrams of ten days; the 24 exceptions are 22 sent
  within a second of a change and 2 after a gap in the log. Both are on with the burner off
  before a start and off in 296 post-purge telegrams and 165 firing ones. This answers "the
  `KaStatus` names" of the open list above for these two bits; what each bit is exactly is not
  established. Waits for the owner: comments on the two fields, the metadata labels "Burner" /
  "Fan", a known limit in the notice, and one read of `FanOperation` across a stop, all proposed
  at the end of the record.
- *Prepared locally (2026-12-01), not pushed, not released:* the comments of `burnerstatus` and
  `fan` in the `Status` model and their French translation (`bdec4cd` and the format commit
  `18d9250` on `weishaupt`, around `d418984` of the service-tool session; comment only, three
  CSV lines; the three metadata entries name the record) and a known limit in
  `docs/release-readme.md`. `scripts/integrate.sh` green on `18d9250`. Draft under "Unreleased"
  in `CHANGELOG.md`. Comments and labels accepted by the owner on 2026-12-01
  ([terms](../evidence/terms.md), last section); the labels "Power request taken" / "Power
  requested" replace "Burner" / "Fan" in the metadata (`f8d9a57`, `scripts/integrate.sh` green).
  Waits for the owner: push, version and release from the main session; whether `18d9250` is
  folded into `bdec4cd` before the push. Open, read only:
  `FanOperation` across one stop against bit `20`.
- *Open outside:* the three upstream pull requests (no review); `aghulas/ha-weishaupt#1` and
  `aghulas/weishaupt-ebus#1` (no activity since 2026-11-27; the second was to be closed after a
  few days, on the owner's word).

- *Released as `weishaupt-2.0.2` (2026-12-01, Latest, on the owner's word):* the comment "0 = off"
  of `SwitchOnRuntime`. Fork `weishaupt` pushed (`bab724b..bf8da53`), annotated tag on `bf8da53`;
  checksums of the downloaded assets verified, stock ebusd 26.1 `--checkconfig` finds 1 104
  messages in both archives. Not deployed: the add-on of the bridge keeps 2.0.1, a comment does
  not justify a rebuild.

- *Raw read probe done (2026-12-01, 10:35, owner's word):* the bridge add-on stopped for 44 s, a
  stock ebusd with `hex` from the workbench host, reads only
  ([record](../evidence/raw-probe-2026-12-01.md)). `50 03` is refused (NAK) by both automats:
  closed, not a service of the WTC-GB. The room unit holds its own date and time in registers
  290 to 294; 306 (`32 01`) reads 1; 81, 373, 466, 1497 hold no value here. No definition
  changed. Candidates for a compatible release, on the owner's word: the five clock registers
  of the room units, read only.

- *Room-unit clock defined locally (2026-12-01), not pushed, not released:* `SystemDay`,
  `SystemMonth`, `SystemYear`, `SystemHour`, `SystemMinute` on `fs1`, `fs2`, `fs3`, read only
  (`51348c1` on `weishaupt`, one commit above `bf8da53` = 2.0.2), named as the manager's clock,
  whose registers and check bytes they share; month with the month list, the rest `UIN`; 288,
  289, 295, 296 left out. Metadata entries (diagnostic, menu `info`), French comments, 15
  fixtures from the second pass of the record. `scripts/integrate.sh` green: 1 119 messages,
  707 in metadata, 1 052 fixture readings. Draft under "Unreleased" in `CHANGELOG.md`. Waits for
  the owner (labels and comments accepted on 2026-12-01, `evidence/terms.md`): push,
  version and release from the main session.

- *Released as `weishaupt-2.1.0` (2026-12-01, Latest, on the owner's word):* the clock of the
  room units, 15 read-only messages; labels and comments accepted by the owner. Fork `weishaupt`
  pushed (`bf8da53..51348c1`), annotated tag on `51348c1`; checksums of the downloaded assets
  verified, stock ebusd 26.1 `--checkconfig` finds 1 119 messages in both archives. Not
  deployed: the add-on of the bridge keeps 2.0.1 until its next rebuild.

- *2.1.0 deployed (2026-12-01, 11:11, deployment session, each step on the owner's yes in its
  window):* add-on 0.1.6 → 0.1.7 (definitions 2.1.0, same bridge code), metadata file of 2.1.0
  beside the configuration, config entry reloaded, no core restart. `bridge/info` reports
  `definitions_version 2.1.0`; the room-unit clock is published (`fs1` read 1 December 26,
  11:15 at 11:15, checked from the main session); 15 new entities, disabled by default, the
  others unchanged; write guards off. Log in `out/ha-deploy-log.md`.

- *Released as `weishaupt-2.1.1` (2026-12-01, Latest, on the owner's word):* the comments and
  labels of `burnerstatus` / `fan` and the check-byte comment of `InstallerParameters5`. The
  local commits of the fork were reordered before the push so that the breaking one comes
  last: `weishaupt` pushed as `51348c1..9d2b100` (three commits, the formatter fix folded into
  the commit it corrected), annotated tag on `9d2b100`; checksums of the downloaded assets
  verified, stock ebusd 26.1 finds 1 119 messages in both archives. Not deployed (the
  installation runs 2.1.0).
- *Waiting, local only:* `ControlVariation` as a value list (breaking, 3.0.0 proposed) is the
  one commit of the local branch `next-300` of the configuration clone, on top of `9d2b100`
  (rebased on `d4b0089`, 2.5.0, on 2026-12-15, with `ob/Status` of the WTC-OB above it);
  the fixtures of the workbench expect the numbers again until it lands (the twelve expectations
  of `390c2b2` were re-applied on 2026-12-15 for 3.0.0, see "Definitions 3.0.0 in preparation"). It needs releases of the bridge and of the
  companion that accept definitions 3.x first, as 2.0 did. Collection of `KaStatus` samples
  stopped on the owner's word: settled by `evidence/boiler-status-demand-bits.md`.

- *Outside (2026-12-01, owner's word):* a comment on the closed `aghulas/weishaupt-ebus#1` tells
  the author of `ebus2mqtt` what the probe and the tests of the day mean for his project
  (`50 03` refused by the WTC-GB, the room-unit clock, 503 in quarter hours, the values of 315,
  the check byte of the parameter block, the status bits that follow the request), and asks for
  a log across burner starts on his installation without a system manager. No answer needed.

- *2.1.1 deployed (2026-12-01, 14:57, deployment session, on the owner's yes in its window):*
  add-on 0.1.7 → 0.1.8 (definitions 2.1.1, same bridge code). `bridge/info` reports
  `definitions_version 2.1.1`, online, health ok since 14:57:12, write guards off (checked from
  the main session). Whether the companion's metadata file was replaced by the one of 2.1.1
  (the two new labels) is in `out/ha-deploy-log.md`.

- *2.5.0 deployed on the installation (2026-12-15, deployment session, owner's yes in the window):*
  the installation moves to `weishaupt-2.5.0`. Bridge add-on bumped 0.1.13 → `0.1.14`
  (`DEFS_VERSION=2.5.0`, definitions and metadata pinned by SHA-256; bridge `v0.1.12` unchanged),
  committed and pushed to `aghulas/ha-addons` (`weishaupt`, `429f6e8..a9d9393`), the add-on updated
  through the store (backup first, no core restart). Companion stays `v1.7.0`;
  `weishaupt-metadata-2.5.0.json` + its sums placed in `/config/weishaupt/` and the config entry
  reloaded (no core restart) → « In use 2.5.0 ». `bridge/info` reports `definitions_version 2.5.0`,
  bridge `0.1.12`, health ok, ten circuits, `circuits_waiting` empty (no `ob`), `run_time_checksum:
  present`, write guards off. Entity set unchanged (730 / 299), no new repair (the six boiler
  `units_changed`, resolved earlier keeping the history, stay resolved). For our controllers 2.5.0
  only refines the `ControlVariation` comment; the rest is the WTC-OB file, absent here. Since the
  2.1.1 deploy the add-on had gone 0.1.9 → 0.1.14 (definitions 2.2.0, 2.4.0, 2.4.1, 2.5.0) and the
  companion 1.6.0 → 1.7.0 by other sessions. Record in `out/ha-deploy-log.md`.

- *3.0.1 deployed on the installation (2026-12-16, deployment session, owner's yes in the window):* the
  installation moves to `weishaupt-3.0.1` (first major). Bridge add-on 0.1.14 → `0.2.0` (bridge `v0.2.0`,
  `DEFS_VERSION=3.0.1`, SHA-256 pinned; bump already pushed `429f6e8..467df0f`, noreply), updated through the
  store (backup first, no core restart). Companion `v1.7.0` → `v2.0.0` through the Marketplace (bundles 3.0.1):
  the `2.5.0` metadata file moved out of `/config/weishaupt/` first, then a core restart (shared HA rules,
  `ha_taches` clear). `bridge/info` reports `definitions_version 3.0.1`, bridge `0.2.0`, health ok, ten circuits,
  `run_time_checksum: present`, write guards off. Entity migration (`renamed_from`) verified: 730/300 → 733/303,
  no entity_id removed or duplicated; the renames carried their entity_id and history
  (`burnerstatus`→`powerrequested`, `fan`→`powerrequesttaken` on the installation and boilers;
  `HolidayThird`→`HolidayYear`; the Installation entities re-pointed from `broadcast/KaStatus` to the new
  `ka/Status`). `ControlVariation` (fs1–fs3) became a value list: three new `select` entities (+3), the three old
  disabled `sensor` ones left as orphans (no history lost, not deleted — owner's call). No `units_changed` or
  weishaupt repair; one benign `marketplace restart_required v2.0.0`. « In use 3.0.1 ». Record in
  `out/ha-deploy-log.md`.

- *Outside (2026-12-13, owner's word):* answer on `aghulas/weishaupt-ebus#2` (an oil WTC-OB 35-B,
  automat software 0520, no system manager): why the boiler files do not load for it, where its
  readings agree with ours (four `50 22` IDs, `50 03`, the bits of `50 0a`; its H1 release and DHW
  diverter bits fit the request reading of `boiler-status-demand-bits.md`), and four read-only
  checks proposed. What comes back goes into a record of its own, marked as third-party data.
  *2026-12-14:* the owner asks where P12, P33, P35, P36, P42–P45 live.
  [oil-series-vendor-table.md](../evidence/oil-series-vendor-table.md) (vendor files only): the
  oil form of the tool serves P33, P36, P37, P39, P62, P63, P77, P78 as `50 22` registers
  (`0x1003`, `0x1033`, `0x1034`, …); P12, P42–P45 and the rest are an EEPROM block whose address
  for software 05.xx cannot be told (no `WH05370` table). Three register reads (P33, P36, P37) with
  their expected factory answers posted on the issue the same day; what comes back goes into a
  record of its own, marked as third-party data.
  *2026-12-14, later:* the answers of 09:23 / 09:25 UTC are in
  [wtc-ob-third-party-reads.md](../evidence/wtc-ob-third-party-reads.md) (third-party data):
  `0x000d` = flow (i30, a week, median difference 0.0), `0x0016` = return (59.0 against 58.1 °C
  on the pipe), `0x0199` / `0x019a` / `0x0286` answer `32 f0` / `00 80` / `70 fe`; in `50 0a`
  byte 3, bit `02` = H1 release only, `40` / `80` = diverter, `20` never set. No raw answer of the
  two temperature registers was quoted: no fixture. A first file `08.w.ob.HW5103` (flow and
  return only, device `oil-boiler`, labels accepted by the owner on 2026-12-14) is committed
  on branch `wtc-ob-first-file` of the fork (worktree `out/wtc-ob-cfg`,
  `a952b7d` on
  `origin/weishaupt`): steps 1–6 and the metadata check pass, injected scans load it for
  hardware `5103` only, but step 7 fails, because `scripts/fixtures.py` loads every lot file with
  `--scanconfig=off` and the new file repeats two IDs of `08.w.bc1.SW1104` (`duplicate ID`,
  nothing loads; a user loading the release without `--scanconfig` would hit the same). Waits
  for the owner's choice. *Owner's choice (2026-12-14):* the fixture run loads the files a scan
  loads together (`scripts/fixtures.py`, one ebusd run per set where an address has several
  files); with it `scripts/integrate.sh` passes on `wtc-ob-first-file` (1052 readings, `ob` 0/2).
  Open: raw answers of `28 0d 00` / `24 16 00` and a raw `50 0a` from the WTC-OB owner.
  *The 11:05 UTC answer is transcribed* into the same record: the eight oil-form registers
  answer with the panel's values (decoded only), and the `50 00` block read from `0x3a` to `0x75`
  fits the `WH04370` layout for every P value known from the panel except P12 (`00`, panel 1).
  *Done (2026-12-14, owner's yes):* the parameters are in `08.w.ob.HW5103`, read only, on the
  same fork branch: eight registers (P33, P36, P37, P39, P62, P63, P77, P78) and
  `InstallerParameters1`–`4` (EEPROM `0x3a`–`0x69`, the reporter's four reads, decoded by ebusd
  to the recorded values in `fixtures.toml`) and the fifteen A registers as raw values; P12 left
  out (reads 0, panel 1). The labels of the parameters wait for the owner's acceptance.
  *Pushed (2026-12-14, 11:26 UTC):* `wtc-ob-first-file` is on the fork (`a952b7d`, `766857a`,
  two commits on `27749ea`, behind the local `weishaupt`), linked from the issue; not on
  `weishaupt`, not released.
  *Answered on the issue (2026-12-14):* at 11:27 UTC, the record and the branch file linked,
  finalising together before a release proposed, and asked for raw, dated `ebusctl hex` answers
  of the flow / return registers and the eight oil-form registers, a few raw `50 0a` (burner
  off and running, with the H1 state), and what P12 shows and does on the panel (read only, no
  change); at 11:36 UTC, on the 11:10 question: `WH04370` has `EEA_FC_*` and `EEA_HIST_*`
  symbols, addresses, entry format and the i19 / i22 / i48 registers not worked out yet, to be
  posted there. The 11:18 offer to write an `08.w.bc1.SW0520` themself got no explicit answer on
  naming (circuit `bc1` cannot be used, see above; the file is `08.w.ob.HW5103`) or metadata.
  *Static answer (2026-12-14, vendor files only):* [wtc-ob-history-statistics.md](../evidence/wtc-ob-history-statistics.md):
  history 16 × 16 bytes at EEPROM `0x1bc`, pointer (entry number) at `0x2bc`, code bit 7 = F on
  the oil form (opposite to the gas automat); one counter per W and per F, W12 at `0x356`;
  statistics `0x336`–`0x351` (i48 likely `0x340`, from meaning); the oil form reads i19 / i22 from
  XRAM, so no `50 22` number for them comes from the tool. Read-only `50 00` reads proposed for
  the owner (statistics first, as a check of the layout on 05.20); reply drafted, not posted.
  The static answer was posted on the issue the same day.
  *XRAM addressing traced (2026-12-16, vendor files only):* [wtc-ob-xram-reads.md](../evidence/wtc-ob-xram-reads.md):
  the tool sends an oil XRAM byte outside page `0xe0` (`XRAM_PAGE_DEFAULT` of `WH04370`) with a
  `06 <high>` page item, area 3; one read-only request proposed for the owner,
  `50 00` `4e 06 e3 63 16` (flow, flue gas, return, combustion air, water pocket, i19, i16),
  self-checked against the flow / return / flue-gas registers and the panel's i19. Definitions
  of i19 and the others wait for that answer (3.1.x).
  *Answered and defined (2026-12-16):* the owner's answer (16:03 UTC, burner and pump off)
  matched every byte with a reference (record, section "XRAM block"); `SensorValues` of
  `08.w.ob.HW5103` (read only: i30, i31, i36, i37, i19, i16; byte 4 ignored) committed on
  `weishaupt` (ef89cb3, local, not pushed), fixture in `fixtures.toml`, `scripts/integrate.sh`
  green. **Released in 3.1.1 (2026-12-16, Latest:** [weishaupt-3.1.1](https://github.com/aghulas/ebusd-configuration/releases/tag/weishaupt-3.1.1), fork `weishaupt` `ef89cb3`; downloaded assets match their sums, each archive loads 1205 messages in stock ebusd 26.1; clients: add-on 0.2.2 and integration 2.1.1 to vendor it**); the reporter was promised an
  announcement when it ships. Name and new metadata labels accepted by the owner the same day:
  `SensorValues`, the entry "Temperatures and pressures (i30, i31, i36, i37, i19, i16)", the
  field "System pressure (i19)" (fr "Pression de l'installation (i19)"), and flow, flue gas and
  return labelled "…, whole degrees (i30 / i31 / i36)" so a client tells them from the
  registers; combustion air and i16 reuse accepted labels.
  *Optional reads answered (2026-12-16, 16:11 UTC):* i22 at `0xe245` matched the panel (raw
  byte, 0 pump off, 35 = P44 just after the pump started); `0xfdba`–`0xfdbb` (i11 / i21 by the
  04.xx table) did not match on 05.20 (record, section "i22 and `0xfdba`"). On the owner's word
  (« oui, ajoute i22 en lecture seule »): `PumpLoad` of `08.w.ob.HW5103`, read only, fork
  branch `defs312-i22` `bb6ddee` on `weishaupt` `ef89cb3` (local, not pushed), two fixtures,
  **for 3.1.2** (drafted in `CHANGELOG.md`, the notice and `evidence/terms.md`; archives built
  locally, publishing by the main session). Name `PumpLoad` and label "Heating pump rating
  (i22)" accepted by the owner the same day (« Oui, accepte-les »).
  *Raw answers (reporter, 2026-12-14 13:39 UTC), recorded and defined:* transcribed into
  [wtc-ob-third-party-reads.md](../evidence/wtc-ob-third-party-reads.md), section "Raw answers"
  (third-party data): flow / return raw (`0x0016` = i36 exactly), the eight oil-form registers
  raw (burner off, same values), two raw `50 0a` (decoded by `KaStatus`; the "running" one has
  phase 3, load 99 and no flame bit, time not given), P12 = 1 on the panel (single boiler; still
  one value, stays undefined), and the `50 00` reads of the statistics, F12 / W12 counters,
  pointer and history entry 5: all match the panel, entry 5 byte for byte, W12 reads `0c`
  (bit 7 clear = W). [wtc-ob-history-statistics.md](../evidence/wtc-ob-history-statistics.md)
  notes the layout as confirmed on 05.20 by that read. Fixtures: the two `KaStatus` telegrams in
  `fixtures.toml` (1054 readings); 16 `ob` readings added to `fixtures-pending.toml` (20 with
  the four parameter reads), checked against the branch with ebusd (all decode as recorded).
  On the fork, local only: `wtc-ob-first-file` **rebased on `weishaupt` (`e0ec0f5`)**, so the
  two pushed commits are rewritten, each with the German keys of its own comments (all
  provisional), so that every commit passes the check alone (`a564a0f`, `31fb0a9`); `aac0214` `OperatingStatistics1` / `2` (`0x33e`–`0x351`),
  `FaultCounters12` (F12 / W12), `FaultHistoryPointer` (entry number) and 16 × 2 history reads
  (`FaultHistoryEntryN` bytes 0–3, `FaultHistoryEntryNValues` bytes 4–15, oil kind list
  warning 0 / fault 1; phase and service counter raw), with French and German keys (patterned
  by `scripts/i18n-patterns.py`) and metadata (pointer `base = 1, step = 1`). `scripts/integrate.sh`
  passes on `wtc-ob-first-file` (1184 messages, de / fr 606 / 606), on each of its three
  commits, and on `weishaupt`. The 16 `FaultHistoryEntryNValues` are in no family (16 loose
  entries beside the grouped history), and `docs/companion-contract.md` describes `pointer` for
  `bc1` / `bc2` only: both to settle before the branch lands. Two more reads proposed in the
  history record (F22 / W22 counters, a timed `50 0a` series through one burner run).
  *Done (2026-12-14, owner's word):* labels of the statistics and history accepted as proposed
  (`aac0214`, comment markers only; the German keys stay provisional; the labels of the
  parameters, `31fb0a9`, are still pending); `wtc-ob-first-file` pushed with
  `--force-with-lease` (`integrate.sh` green on it); reply posted on the issue.
  *Labels of the parameters accepted (2026-12-14, owner's word),* folded into the parameter
  commit (now `2896733`, local; the copy on GitHub stays `aac0214`).
  *Landed locally (2026-12-14), not pushed, not released:* building the metadata of the branch
  and loading it with the model code of `ha-weishaupt` and of `weishaupt2mqtt` showed that both
  refuse it (`ValueError` in `Model.from_dict`, so a release would stop the integration on every
  installation): they name an entity by device type and message, and four names of the `ob`
  file got a second label under type `boiler` (`SupplyTemp` i30 / i35, `ReturnTemp` i36 / i37,
  `InstallerParameters4.pumploaddhw` P45 / P46, `FaultHistoryPointer`). `scripts/metadata.py
  check` did not see it; it now fails on such a name (`shared_names`). Settled on the branch,
  each fix folded into the commit it belongs to: the oil boiler is a device of its own type,
  `oil_boiler`, with its own menus (labels of the boiler menus, pages of 83314005),
  accepted by the owner on 2026-12-14 as proposed (new type and its five menus); the 16
  `FaultHistoryEntry<n>Values` carry `family`, `group`, `position` and a new optional key
  `part_of` naming entry n, and are not members (both consumers treat every member as a slot
  and would rotate 32 of them); `pointer` of `ob` is `base = 0, step = 1` (the pointer reads 5
  for entry 5; the consumers compute `slot = (value - base) / step`, and the contract's
  `+ 1` was wrong for `bc1` / `bc2` too: 521 is slot 1 — corrected in the contract, nothing
  that `bc1` / `bc2` publish changes). Schema stays 1 (`oil_boiler` in the type list,
  `part_of` optional), tests in `tests/test_shared_names_parts.py`. With these, both models
  load the file (0 collisions, the `Values` messages no longer shown as 144 loose values), and
  `faults.history` of the companion puts entry 5 first for pointer 5. Fork: `weishaupt`
  fast-forwarded to `08c6573` (`b729c13` first file, `2896733` parameters, `08c6573` statistics
  and history, on `e0ec0f5`); `wtc-ob-first-file` is the same commit. Workbench: the 20 pending
  readings moved into `fixtures.toml` (1 074), `fixtures-pending.toml` removed.
  `scripts/integrate.sh` green on `weishaupt` (1 184 messages, metadata 772, `ob` 20/65) and on
  each commit alone (1 121 and 1 148 messages, with the fixtures before the move).
  `CHANGELOG.md` "Unreleased (2.4.0 proposed)" and the notice drafted.
  *Pushed (2026-12-14, owner's word):* fork `weishaupt` `e0ec0f5..08c6573`,
  `wtc-ob-first-file` `aac0214` → `08c6573` (`--force-with-lease`), workbench `main`.
  *Released as `weishaupt-2.4.0` (2026-12-14, Latest, owner's word):* see below. What the consumers need to show
  the oil boiler fully (not changed here, those repositories are separate): `part_of` is read by
  neither; `weishaupt2mqtt` reads fault histories for `BOILER_CIRCUITS` (`bc1`, `bc2`) only and
  skips the `fault_history` family in its regular poll, so no `ob` history reaches MQTT, and its
  `poll_faults` filters on `"fault_counters"` and `"FaultPointer"` where the metadata says
  `fault_counter` and `FaultHistoryPointer` (pre-existing, to check: the pointer and counters of
  `bc1` / `bc2` may never be read there); `BOILER_CIRCUITS` and `BOILER_DEVICE_TYPE` (writes
  refused on boilers) do not cover `ob` / `oil_boiler`, moot while the file has no write line.
  `ha-weishaupt` names `oil_boiler_*` entities from the metadata labels (no shipped translation)
  and has no `absent` value for that type. Dry build `scripts/release.sh 2.4.0` (local
  `out/release/`, nothing published): notice rendered, metadata and fixtures match their
  schemas, both models load the metadata. `next-300` (local) must be rebased on the new
  `weishaupt` before 3.0.0.
  *Folded in (2026-12-14, three comments of the reporter at 14:54, 15:15 and 15:27 UTC, owner's
  word via the main session; local, not pushed):* record `wtc-ob-third-party-reads` gains 24 raw
  `50 0a` telegrams (checksums recomputed, all match) through a W12 cutoff and a radiator run,
  the reporter's reading of each byte, the i45 correction (34 on the panel, `0x342` in hours),
  F22 / W22 = 0, W12 34 → 35, and the phase list of i10 (83314005 p. 45). Fixtures 1 098 (24
  `KaStatus` readings of the oil boiler; phase 12 decodes as the bare number). Fork on
  `weishaupt`, above the Dutch commit `fbbc508`: `7f414b9` `ServiceCounter` in hours,
  `2dffbe4` oil phase list `_oilOperatingPhase` for the history's phase byte (0, 1, 8, 9 share
  the gas names; seven new labels `provisional`, glossary rows unticked), `555f292` history
  comments "in memory order" (entry 1 is the first slot, the pointer names the newest; patterns
  in `scripts/i18n-patterns.py` for fr / de / nl). `KaStatus` is unchanged: same source `f1`,
  ID and layout as at the test site; the oil meaning of its bytes is in the record and in the
  comment of the `ob` file. `integrate.sh` green after each fork commit, unit tests OK.
  The seven phase labels accepted by the owner on 2026-12-14 (`provisional` removed in the
  fork, `f782d30`). *Released as `weishaupt-2.4.0`
  (2026-12-14, Latest, on the owner's word):* fork `weishaupt` pushed (`08c6573..f782d30`, the
  Dutch commit `fbbc508` included), annotated tags on `f782d30` and on the workbench; English,
  French and German CSV identical to 2.3.0 apart from the new `08.w.ob.HW5103`; checksums of the
  downloaded assets verified, stock ebusd 26.1 `--checkconfig` finds 1 184 messages in all four
  archives (en, fr, de, nl). *Deployed (2026-12-14, 18:04, deployment session, owner's yes):*
  add-on `weishaupt2mqtt` 0.1.11 → 0.1.12 (`aghulas/ha-addons` `473cf04`: same bridge 0.1.11,
  definitions 2.4.0 and metadata pinned by SHA-256; bridge 0.1.11 loads the 2.4.0 metadata and
  its tests pass with it); `bridge/info` reports `definitions_version 2.4.0`, 10 circuits (`ob`
  waiting only, no hardware 5103 here), health ok, writes off. Companion v1.6.0 moved from the
  metadata of 2.1.0 to 2.4.0 (« In use 2.4.0 », entities unchanged, no repair). Log in
  `out/ha-deploy-log.md`.
  *Entry 6 recorded (2026-12-14, reporter's answer of 20:08 UTC, workbench `9a0b73b`, local):*
  the W12 of 15:46 CET, read as 12 + 4 bytes (`0x20c`, `0x218`); the definitions read 4 + 12,
  same contiguous bytes, no defect. Split at `0x210` into two replayed readings of
  `FaultHistoryEntry6` / `FaultHistoryEntry6Values` (fixtures 1 100, reconstructed answers);
  `ff` in run time and starts since the previous fault noted as saturation or "not available",
  from one entry, not established. Definitions unchanged.
  *Dutch review, `aghulas/ebusd-configuration#2` (2026-12-14, checked, not merged):* one commit
  of the reporter (`52fbf89`, 24 strings of `src/nl.yaml`) directly on `weishaupt` `f782d30`,
  no rebase needed. `scripts/integrate.sh` on it: steps 2 to 7 pass (fr / de / nl 606 / 606
  keys, the quoted P40 key still matches its English comment, 1 184 messages), step 1 fails only
  on the identity check (author and committer are the reporter, not the fork's identity). The
  manual's terms it uses were found in 83314007 (P 10 p. 46, P 40 / P 41 p. 48, P 49 p. 49, i 48
  p. 45) and are in `evidence/terms.md` (`848ef1b`); no string changes class (359 / 247).
  *Landed (2026-12-14, owner's word, option a):* the same 24 lines re-applied on `weishaupt` in a
  commit of the fork's identity (`75f557a`); the pull request closed. *Corrected (2026-12-15,
  owner's word):* the reporter objected, rightly, that his work was re-committed under another
  name. `scripts/check.sh` now accepts outside commits listed in `docs/outside-commits.txt`
  under their own author (`0aef4bc`, AGENTS.md rule 5); the pull request reopened and his own
  commit `52fbf89` (same tree) put on `weishaupt` in place of `75f557a`
  (`--force-with-lease`), so GitHub shows it merged; apology posted on the issue. No tag pointed
  at `75f557a`. The Dutch corrections ship in the next release under his name.
  *Released as `weishaupt-2.4.1` (2026-12-15, Latest, owner's word):* annotated tags on `52fbf89`
  and on the workbench (`fd2cc95`); English, French and German CSV identical to 2.4.0 (only the
  notice differs), Dutch archive with the 24 reviewed strings; checksums of the downloaded assets
  verified. Not deployed (the test installation runs 2.4.0).
  *Consumers released (2026-12-15, owner's word):* bridge `weishaupt2mqtt` `v0.1.12` (PR #8, a
  circuit readable during a long pass; PR #9, the oil boiler `ob` read like the gas boilers and
  never written), add-on 0.1.13 on `aghulas/ha-addons` `weishaupt` (bridge 0.1.12, definitions
  2.4.1 pinned by SHA-256), companion `ha-weishaupt` `v1.7.0` (oil boiler device, fault memory
  over MQTT from `<circuit>/faults`, shared address 08, metadata 2.4.1 shipped). Not deployed:
  before installing 1.7.0, the metadata file of 2.4.0 beside the configuration must be removed
  (1.7.0 refuses a file not newer than the shipped one, with a repair). *Deployed (2026-12-15,
  deployment session, owner's yes):* add-on 0.1.13 (`bridge/info`: bridge 0.1.12, definitions
  2.4.1, 10 circuits, nothing waiting, health ok, writes off) and companion 1.7.0 (« In use
  2.4.1 », the 2.4.0 file moved to a dated backup folder, entities unchanged, no oil-boiler
  device, the boiler fault-history sensors now show the newest fault). Six `units_changed`
  repairs of Home Assistant's statistics on the ionisation and fan-speed sensors of both boilers
  (units `µA`, `1/s` added in 2.2.0, raised at the core restart): left for the owner. Log in
  `out/ha-deploy-log.md`.
  *Prepared, local only (2026-12-15, owner's request, not published):* `weishaupt-2.5.0`,
  compatible with 2.4.1. The comment of `ControlVariation` (`fs1`, `fs2`, `fs3`) names its four
  values (0 constant flow temperature, 1 outside temperature, 2 outside and room temperature, 3
  room temperature), in English and French from the labels accepted on 2026-12-01, in German and
  Dutch from the table of settings of FS-de / FS-nl p. 48 (`evidence/terms.md`); the field stays
  a number. Metadata: the write conditions drop `open = ["meaning"]`, the evidence list names
  `service-tool-control-variation-decouple-max`; no value labels (they belong to 3.0.0). Notice
  and changelog updated. Fork commit `62494b2` on `weishaupt`, not pushed, no tag; to publish on
  the owner's word. Joined on 2026-12-15 (owner's decision) by the nine WTC-OB registers and two
  label changes asked on `aghulas/weishaupt-ebus#2` (`d39922e`, `d4b0089`; see "Needs the
  owner"): 2.5.0 is `62494b2..d4b0089` above `52fbf89`. 3.0.0 still waits for more breaking
  changes (owner, 2026-12-01): `next-300` was rebased on `d4b0089` the same day (the
  `ControlVariation` comment and `fr.yaml` conflicts resolved for the value list; `de.yaml` and
  `nl.yaml` take the two shorter comments).
  *Planned, no date (another session):* the oil boiler in the companion and in the bridge it
  reads (`ob` fault history and counters in `weishaupt2mqtt`, `oil_boiler` in `BOILER_CIRCUITS`
  and in `ha-weishaupt`, see the gaps listed above); the reporter of issue 2 offers to test it
  beside their own sensors, to be told on the issue when a version is ready.
  Still open on the boiler: a second P12 value, an F code in the history, whether `0x342`
  differs from the burner hours (after a service), and what phase 12 is beyond one W12.

- *German comments, released as `weishaupt-2.3.0` (2026-12-14, Latest, on the owner's word):* `src/de.yaml` on
  `weishaupt` has a key for each of the 493 comment strings of the lot files: 8 upstream keys kept,
  485 added in one block at the end of the file (`fec16da` moves the 42 French shared-slot
  entries into the patterned block, values unchanged; `e0ec0f5` adds the German). Terms from the
  German manuals of the WCM-KA, WCM-FS / WCM-EM and WTC-GB 210–300-A, in the German columns of
  `evidence/terms.md` (271 strings vendor terms only, 214 with a provisional term). The key
  check now fails when a translated language lacks a key (`--complete`) and when a key the fork
  added to upstream's `de.yaml` matches no comment (`--base`); `scripts/release.sh` builds a
  `-de` archive by default (`RELEASE_LANGS="fr de"`), its notice counts the German provisional
  terms, and the metadata file gets `de` descriptions (`languages ["en", "fr", "de"]`, labels
  still `en` / `fr`). The WTC-OB file of `wtc-ob-first-file` has its German keys since
  2026-12-14 (branch rebased on `weishaupt`, see the WTC-OB paragraph). *Integrate green again (2026-12-14):* the four
  `InstallerParameters1`–`4` readings of `wtc-ob-third-party-reads` (block added by `77fdb53`,
  P12 expectation by `ecc85ee`) cited messages that exist only on `wtc-ob-first-file`, so step 7
  of `weishaupt` failed ("no such message"); the block now waits, unchanged, in
  `evidence/fixtures-pending.toml` and moves back into `fixtures.toml` when that branch lands.
  *Published:* fork `weishaupt` pushed (`27749ea..e0ec0f5`), annotated tags `weishaupt-2.3.0` on
  `e0ec0f5` and on the workbench; English and French CSV identical to 2.2.0 (only the notice
  differs), metadata 707 entries with `de`, fixtures 1 044; checksums of the downloaded assets
  verified, stock ebusd 26.1 `--checkconfig` finds 1 119 messages in all three archives. Not
  deployed: the add-on of the bridge keeps its definitions until its next rebuild.

- *Dutch comments, prepared locally (2026-12-14, not pushed, not released):* `src/nl.yaml` on
  `weishaupt` (`fbbc508`, on `7f414b9`) has a key for each of the 606 comment strings of the lot
  files, WTC-OB included; upstream has no `nl.yaml`, so the file is the fork's own and is checked
  strictly like `fr.yaml` (no change in `scripts/check.sh` was needed). Terms from the Dutch
  editions of the WCM-KA, WCM-FS / WCM-EM (installer and user manuals), WTC-GB 120–300-A and
  WTC-OB 20–35-B, public on the vendor's site (documents ending in `07`), in the section "Dutch
  terms" of `evidence/terms.md` (359 strings vendor terms only, 247 with a provisional term; no
  Dutch reader yet). `scripts/i18n-patterns.py` has a Dutch table; `scripts/release.sh` builds a
  `-nl` archive by default (`RELEASE_LANGS="fr de nl"`) and counts the Dutch provisional terms
  for the notice; the metadata file gets `nl` descriptions (`languages ["en", "fr", "de", "nl"]`,
  labels still `en` / `fr`; schema unchanged, contract text updated). `scripts/integrate.sh`
  green: `nl: found messages: 1184, as in English`. Remains: push and release on the owner's word;
  a Dutch-speaking reader for the provisional terms (the WTC-OB strings reviewed by the reporter
  of issue 2, `aghulas/ebusd-configuration#2`, see the WTC-OB paragraph); every new comment now needs an `nl` key too.

- *Released as `weishaupt-2.5.0` (2026-12-15, Latest, on the owner's word):* the comment of
  `ControlVariation` naming its four values, the nine WTC-OB registers asked on
  `aghulas/weishaupt-ebus#2` (read only, no raw test telegrams yet) and the accepted labels of
  phase 7 and of the flame losses. Fork `weishaupt` pushed (`52fbf89..d4b0089`), annotated tag on
  `d4b0089`; checksums of the downloaded assets verified, stock ebusd 26.1 finds 1 193 messages in
  the four archives; the oil-boiler file holds the nine registers and no `Status`. `ob/Status`
  stays on the local branch `next-300` for 3.0.0. Not deployed.

- *Outside (2026-12-15, owner's word):* answer on `aghulas/weishaupt-ebus#2` with the links to
  `weishaupt-2.5.0` and its two WTC-OB commits; `ob/Status` announced for the next major version;
  raw answers of the nine reads, the pump of register 466 and register 1 with a pending fault
  asked for.

- *Released as `weishaupt-2.5.1` (2026-12-15, Latest, on the owner's word):* the comment of the
  WTC-OB `PumpStatus` (the boiler's only pump; wording accepted) and the raw test telegrams of the
  nine WTC-OB registers. Fork `weishaupt` pushed (`d4b0089..3fea758`), annotated tag on
  `3fea758`; built and tagged in the workbench from the branch `release-2.5.1` (cut from the
  state of 2.5.0, since `main` holds 3.0.0 work); checksums verified, stock ebusd 26.1 finds
  1 193 messages in the four archives. `next-300` of the fork is to be rebased on `3fea758`.

- *ha-weishaupt 1.8.0 released (2026-12-15, Latest, on the owner's word):* definitions 2.5.1
  bundled, the nine WTC-OB entities, states without a polling class read at the cyclic interval
  (`aghulas/ha-weishaupt#8`, rebase-merged, CI green). Not deployed on the installation. The WTC-OB
  owner was told on `aghulas/weishaupt-ebus#2` (2.5.1 and 1.8.0, load 2.5.1 in his ebusd).

- *Outside (2026-12-15, owner's word):* status note and call for testers on
  `john30/ebusd-configuration#616`: releases up to 2.5.1, the two installations checked, the
  WTC-OB 25-A of the issue's author (software 4.10, hardware 5103) asked for a scan, owners of
  other WTC boilers asked for read-only checks through issues on `aghulas/weishaupt-ebus`, and
  the contributor converting the J0EK3R files to TypeSpec asked how far it got.

- *Third-party data, records merged (2026-12-16, owner's word):* Weishaupt data in the official
  ebusd issues (`evidence/upstream-issues-third-party-data.md`), the FHEM forum thread and three
  public repositories (`evidence/third-party-forum-and-repositories.md`), and a TypeSpec
  conversion of the J0EK3R files (`evidence/third-party-typespec-conversion.md`; its author was
  answered on `john30/ebusd-configuration#616`). No definition taken from them; their proposals
  (read-only checks here, questions to their authors, a WRSol file under `tem/`, a file for the
  WTC 25-A automat 3.15) wait for the owner.
- *Third-party reads of a WTC 25-A with automat 3.15 (2026-12-16):* scan, `50 22` reads and a boiler
  status from `aghulas/weishaupt-ebus#8`, in [wtc25a-sw0315-third-party-reads.md](../evidence/wtc25a-sw0315-third-party-reads.md).
  Third-party data: confirms existing definitions, adds none. The failed boiler reads came from
  `ebusctl hex -n` and prove nothing about the automat.

### Needs from the Home Assistant forum (2026-11-28)

Review of past Weishaupt and eBUS discussions on `community.home-assistant.io` (topics `352824`,
`132124`, `997400`, `358281`, `436823`, `1036365`, `1033012`, `597693`) against what exists:

- **Answered by the current stack:** local no-cloud control on eBUS (`132124`), day/night and
  holiday setpoints (`352824`), weekly program UI (`1033012`), human-readable fault and status
  labels (`597693`, `1.6.0`), and turnkey bridge + HA entities without manual YAML or SSH
  `ebusctl` (`352824`).
- **Open needs that feed the backlog above:**
  - *WTC 15-A / 25-A and other non-`1104` boiler automats* (`1036365` / `ebus2mqtt`, item 3).
    `weishaupt2mqtt` keeps its own `weishaupt/…` topic contract and does not mirror `WcmToMqtt`.
  - *One-shot DHW push / PV-surplus hot-water boost* (`997400`, `436823`, `ha-weishaupt#1`,
    items 1 and 3): needs bus capture and a verified write method.
  - *Turnkey newcomer onboarding* (`352824`, item 2): `weishaupt2mqtt` release, bridge README,
    and MQTT path in `release-readme.md` and `README.md`.
- **Out of scope (non-eBUS Weishaupt hardware):** WTC-B / `WEM-SG` (CAN bus and local
  `CanApiJson.json`, `997400`, `373792`), older WTG boilers with Siemens/Landis & Gyr `QAA70` /
  `RVP330` (BSB/LPB/PPS, `358281`), and Biblock / WWP heat pumps (Modbus TCP or pCOWeb,
  `436823`, `611316`, `457410`, `787809`).

## Direction

Two tracks (`AGENTS.md`, "Goal"):

1. **Fork first (trunk-based).** The definitions, translations (`src/fr.yaml`), metadata sidecar
   (`metadata/weishaupt.toml`) and library pin live on one branch, `weishaupt`, in
   `aghulas/ebusd-configuration`, kept rebased on `upstream/master`. Compiled CSV, metadata and
   fixtures are published from it as releases. Reads work with a stock ebusd; the non-boiler
   controllers (`ka`, `em1`–`em3`, `fs1`–`fs3`) also take writes from a stock ebusd end to end
   (placeholder checksum, proven 2026-11-22/23 on `15`, `35`, `51`), so the fork ebusd build adds
   the composite-read distribution (`@fills`) and the run-time checksum (john30/ebusd#1825) but is
   not required to write the settings published here.
2. **Upstream in parallel.** Small, topic-focused pull requests are kept ready and cut from
   `weishaupt` on demand (`upstream/<topic>` branches). Three pull requests are open; the others
   are proposed one at a time when the maintainer responds, on the owner's word (rule 8).

## Road to 1.0

1.0 is a promise of stability, not of completeness: from 1.0 on, a message or field name, a type
and the structure of the metadata change only with a new first number, and someone outside can
install the release without help from here. A second installation is not a condition; until one
exists, the notice states in its first lines that the definitions were checked on one installation.

1. **0.6: last breaking changes, in one release.** *Done (2026-11-20, `weishaupt-0.6.0`).*
   Seven changes, 1 073 messages; names are frozen towards 1.0.
2. **Nothing provisional left.** *Done (2026-11-20, for 0.6.1).* Every French string and the
   wording choices accepted by the owner; the label of `ForcedVenting` kept as "Ventilation
   forcée" (« je préfère Ventilation forcée »): the wording, not the meaning, which stays not
   established. `evidence/terms.md` and `metadata/weishaupt.toml` hold nothing provisional.
3. **Known doubts settled or stated.** *Done (2026-11-20, for 0.6.1).* Stated as not
   established in "Known limits" of `docs/release-readme.md`: the sharing of heating programs 2
   and 3 and the hot-water and circulation programs of `75.w.fs2`, the participant at `00` /
   `05`, and what phase 9 (`ForcedVenting`) is. 0.6.1 (compatible) waits for the cold read of
   the notice (item 4).
4. **An installation notice someone else can follow**, start to end (`docs/release-readme.md`):
   files, ebusd build for writes, companion. Read once without workbench context. *Cold read of
   0.6.0 done (2026-11-20, `out/cold-read-0.6.0.md`): reading yes, add-on by guessing, writing no.
   Notice rewritten for 0.6.1 (definitions side): use and limits first; walk-throughs for a plain
   ebusd and the add-on with expected output; the write-capable build for both and a check of
   which ebusd runs (both verified in containers, nothing sent); how to write; counts with their
   source; glossary. Front `README.md` the same. Published as `weishaupt-0.6.1`, the first
   normal release, with the companion's README of v0.10.1 (2026-11-20). The front page of
   `aghulas/ha-addons` (branch `weishaupt`) now says what the add-on is and how to install it
   (owner's word, 2026-11-20). *Second cold read of the published 0.6.1 done
   (`out/cold-read-0.6.1.md`): reading yes; writing yes for one numeric setting after opening the
   CSV, no for the date and time. Third pass on the owner's « Oui, les trois »: notice and front
   README for 0.6.2 (documentation only, workbench); the companion's README and the add-on's
   documentation by their sessions. Published 2026-11-20: `weishaupt-0.6.2`, `ha-weishaupt`
   v0.10.2 (Latest), the add-on's DOCS.md, README and store description on `aghulas/ha-addons`
   `weishaupt`. The companion was checked on site with port 8888 of the add-on not published.
   Open: a third cold read is optional; the remaining doubt is that every reading so far was on
   paper, without a heating system.*
5. **Companion.** Complete the two remaining checks on site (non-admin user view, dashboard card
   of a shared program). HACS default store not pursued — the companion stays a custom repository
   (owner, 2026-11-22, « Reste en dépôt personnalisé »): it already installs that way, and the
   default store would need an original non-trademark icon plus a `home-assistant/brands` PR and a
   `hacs/default` PR, all owner-driven. Companion thread closed.
   *0.12.0b1 (pre-release, 2026-11-21): choice of the ebusd (`out/companion-ebusd-choice-proposal.md`,
   approved as recommended). Next: the on-site read-only checks listed in
   `out/ha-weishaupt-0.12.0-release-notes.md`, by the deploy session on the owner's word in its window,
   then 0.12.0.*
   *0.12.0 published 2026-11-21 (Latest): the follow/pin choice got a UI path (a « Which ebusd » step at
   the end of Reconfigure), the on-site read-only trial of the beta passed (migration, follow switch, probe,
   repairs — nothing on the bus). The deploy session updates the Pi from the beta to 0.12.0. Known limit, since
   v0.5.0: the Configure button opens the panel, so the options flow (bus load/writes, telegram log per ebusd)
   has no UI path — a candidate follow-up to fold into Reconfigure.*
   *0.12.1 published 2026-11-21 (Latest): that follow-up is done — Reconfigure became a menu (ebusd/mode,
   bus load & writes, telegram log per ebusd), the options flow kept for the API and tests, both paths sharing
   the same helpers. The deploy session updates the Pi from the beta straight to 0.12.1.*
   *Companion closed 2026-11-22: stays a custom repository (HACS default store not pursued). The Pi
   update is done and the companion has moved on past it: the deploy session installed, through the
   Marketplace under its own service user (connector PR #15), `0.13.0`, then `1.0.0`, then `1.1.0`,
   each verified loaded on the Pi (last: v1.1.0 installed, integration `loaded`, panel checked in the
   browser — search, quick filters, program editor). `1.1.0` (2026-11-22) is UI only, no definitions
   change. Definitions metadata fields added for the companion (linked bounds, `stored_only`, fault
   pointer, `shared_with`) are now exercised end-to-end on the installation (see On-site write
   validation below).*
6. **Release 1.0.0**, the promise of stability, tagging both `aghulas/ebusd-configuration` and
   `aghulas/weishaupt-ebus` as `weishaupt-1.0.0`. *Published 2026-11-22* (alongside `ha-weishaupt`
   `v1.0.0`; 1 081 messages, 669 in metadata, 668/668 readable messages covered by 1 008 fixtures).
   Every notice still says in its first lines that the definitions were checked on one installation.

### On-site write validation (2026-11-22)

Four guarded, reversible write tests on the installation, each on the owner's yes in the deploy
session's own window, through `ha-weishaupt` (0.13.0→1.0.0) on the extension build
(`v26.1-weishaupt.2`). They prove the companion writes settings from source `ff` with the run-time
computed checksum, and that the `1.0.0` metadata fields behave as intended. Logged in
`out/ha-deploy-log.md`; findings folded into `evidence/settings-writes.md` and
`evidence/room-units-shared-store.md` (published in `weishaupt-1.3.0`).

1. **Shared program (room unit 35 → 75).** A heating program slot written on `fs1` read back
   identical on `fs2` within 3 s; exactly two `50 23` from `ff`, none to `75`. Confirms the
   `shared_with` store, write path proven.
2. **Linked bounds (setback, 35).** Valid value taken; out-of-bound value **rejected by the entity
   before any bus write** ("outside valid range"), nothing emitted; sibling bound constrains the
   range. Confirms `write.below`/`write.above`.
3. **System manager DHW setpoint (device 15, first write to 15).** Taken on `15`; the room unit's
   `fs1` DHW setpoint stayed put — so this setpoint is **independent** of the room-unit copy
   (advances `copy-in-use`, ka→fs direction). Two `50 23` to `15`.
4. **Regulation-class write (heating module 51, Maximum flow temperature).** Regulation write path
   validated end-to-end with its **two-screen confirmation** (caution note + "Write to the
   controller"); two `50 23` to `51`. Comfort writes are immediate, regulation ones need the second
   screen.

Across the four: write path confirmed on **three device types** (room unit 35 with shared store,
system manager 15, heating module 51) and both risk classes. Nothing left applied; Writes off.

## `1.1.0` – `1.3.0` (published and deployed, 2026-11-22)

Three compatible releases on top of `1.0.0` (no breaking changes), all tagged on both
`aghulas/ebusd-configuration` and `aghulas/weishaupt-ebus`, verified with `scripts/integrate.sh`
against both `v26.1-weishaupt.1` (stock 7-byte ID limit) and `v26.1-weishaupt.2`, and deployed up
to `weishaupt-1.3.0` on the test installation (`out/ha-deploy-log.md`):

- **`weishaupt-1.1.0`** (`2e9c0bc`, 1 085 messages / 673 in metadata / 1 011 fixtures):
  - `59ab941` — `75.w.fs2` heating program 2 + stored hot-water / circulation documented read-only,
    written through `35.w.fs1`.
  - `d6b2000` — `H1Status`: module H1 digital input `29 0a` on `em2`/`em3` (on/off).
  - `2e9c0bc` — `FanOperation`: boiler fan speeds read while the burner fires (`bc1`, `bc2`, `@ext
    0x56`, i23; `evidence/boiler-firing-values.md`).
- **`weishaupt-1.2.0`** (`4dac6af`, 1 095 messages / 683 in metadata / 1 021 fixtures):
  - `InstallerParameters1`–`5` on `bc1`/`bc2` (17 heating-specialist parameters P12–P70 from the
    2026-11-22 vendor service-tool pass, `evidence/bc-installer-parameters.md`), new metadata menu
    `specialist`. First live read by ebusd confirmed on deployment (`InstallerParameters1` / `2`).
  - Participant `00` / `05` identified as the vendor's bus interface (`evidence/master-00-slave-05.md`);
    notice *Known limits* updated.
  - Remaining single-source survey candidates closed for a display-only pass (`docs/discoveries.md`).
- **`weishaupt-1.3.0`** (`7462afb`, Latest, 1 099 messages / 687 in metadata / 210 entries / 1 025
  fixtures of 683 messages; deployed on the test installation):
  - `b24a3b5` — `FloorDryingTemp` (`13 0a`) / `RoomThermostatTemp` (`1d 0a`) re-added read-only as
    16-bit (`otemp10`) on `fs1` and `em2` (`evidence/room-thermostat-floor-drying.md`).
  - `7462afb` — `75.w.fs2` heating program 3 documented shared with `35.w.fs1` (`shared_with` now
    covers all five `fs2` program stores; `evidence/room-units-shared-store.md`, section 5).
  - Evidence-only additions (`evidence/settings-writes.md`): `DeCoupleMinTemp` write path confirmed
    (regulation class, 0–50 bound enforced; `DeCoupleMaxTemp` stays read-only) and `copy-in-use`
    shown independent in both directions (`open = ["copy-in-use"]` kept).

- **`weishaupt-1.6.0`** (`cece980`, Latest, 1 104 messages / 692 in metadata; published
  2026-11-28 on the owner's word, re-downloaded, checksums verified, both archives loaded by the
  stock `john30/ebusd:v26.1`): metadata only, fault code lists (lot 3: `wtc-gb-faults` 44,
  `wcm-faults` 36, on 17 fields; labels accepted). The companion does not read the new keys yet.
- **`weishaupt-1.5.0`** (`1ddeec0`, 1 104 messages / 692 in metadata; published
  2026-11-28 on the owner's word, re-downloaded, checksums verified, both archives loaded by the
  stock `john30/ebusd:v26.1`): `OperatingMode` (`12 01`, read only) on `fs1`–`fs3`, `em2`,
  `em3`; source of phase 9 (`ForcedVenting`, WTC-OB only); open vendor codes 48 → 53. Not
  deployed: the bridge `weishaupt2mqtt` still bundles 1.3.1.
- **`weishaupt-1.4.1`** (`2745822`, 1 099 messages / 687 in metadata; published
  2026-11-27 on the owner's word, re-downloaded, checksums verified, both archives loaded by the
  stock `john30/ebusd:v26.1`): metadata only, vendor codes lot 2 (79 more codes, 213 messages and
  46 fields coded, open list 141 → 48; 16 messages without any vendor number no longer listed
  open, accepted). CSV identical to 1.4.0. Not deployed.

- **`weishaupt-1.4.0`** (`b17e73c`, 1 099 messages / 687 in metadata; published
  2026-11-27 on the owner's word, re-downloaded, checksums verified, both archives loaded by the
  stock `john30/ebusd:v26.1`: 1 099 messages): boiler automat files limited to software 1104
  (`08.w.bc1.SW1104`, `18.w.bc2.SW1104`, CSV byte-identical to 1.3.2), vendor codes lot 1 (164
  codes on 136 messages), notice limit from the vendor firmware tables. Owner's choices: keep the
  notice sentence, keep `SW1104` exact, no request to the author of `ebus2mqtt` for now. Not
  deployed (the bridge still bundles 1.3.1).

- **`weishaupt-1.3.2`** (`388889e`, 1 099 messages / 687 in metadata / 210 entries / 1 029
  fixtures of 686 messages; published 2026-11-27 on the owner's word, re-downloaded, checksums
  verified, both archives loaded by the stock `john30/ebusd:v26.1`: 1 099 messages): comment of
  `PowerDemand` of the three room units (master `0xf1`, the cascade manager where one is fitted)
  and two known limits in the notice, after the comparison with a second installation
  (`evidence/second-installation-ebus2mqtt.md`). Not verified on site (adapter down).

- **`weishaupt-1.3.1`** (`84fe069`, 1 099 messages / 687 in metadata / 210 entries / 1 025
  fixtures of 683 messages; published 2026-11-24):
  - `84fe069` — cleared all 50 `open = ["copy-in-use"]` markers in `metadata/weishaupt.toml`
    following the 2026-11-23 active-heating resolution (`evidence/settings-writes.md`).
  - Installation notice (`docs/release-readme.md`) aligned on stock `ebusd 26.1` writes,
    `75.w.fs2` program 3 sharing, `copy-in-use` resolution, and `@EBUSD@`; metadata count
    parameterized as `@META_COUNT@` in `scripts/release.sh`.

### Remaining 1.x candidates (low priority, no release blocked)

- Program selector `12 01` — *defined read only as `OperatingMode` on 2026-11-27 (roadmap item 8),
  value list from the gateway manual; values other than 11 not yet seen on this installation.*
- `e6fd` de-couple maximum lower value — `DeCoupleMaxTemp` stays read-only (no `[WCRC]`); requires
  a raw `ff` write below 78.0 °C via the service tool / operator. *77.5 taken through the tool on
  2026-12-01; range 8.0–78.0 from the manual; writable in the 3.1.0 candidate (`defs31-decouple`);
  the `50 23` write from `ff` taken on 2026-12-16 (item (b) of 2026-12-01).*
- `copy-in-use` (`fs` vs `em` copies) — resolved 2026-11-23 on circuit 2 during active heating:
  regulation strictly follows the room-unit (`fs`) copy (`SupplyHCSetTemp` moved from 58.1 to 60.9 °C;
  module write did not move flow setpoint); `evidence/settings-writes.md`.
- Upstream follow-ups / reviews of #717, #1825, #8, #1835 (on the maintainer's reply, owner's word).

## Current state

### Repositories and releases

Checked on 2026-12-01 against the repositories and their releases.

| Repository | Branch / tag | Content |
|---|---|---|
| `aghulas/ebusd-configuration` | `weishaupt` (tip `52fbf89`, on `upstream/master` `9c3ed3a`; local `62494b2..d4b0089` above it, 2.5.0 prepared with the nine WTC-OB registers, not pushed); released `weishaupt-2.4.1` (Latest, 2026-12-15: Dutch WTC-OB comments after the reporter's review, his commit `52fbf89`; contributors in the notice; other archives as 2.4.0), `weishaupt-2.4.0` (2026-12-14: oil boiler WTC-OB read only, 1 184 messages; Dutch comments, a `-nl` archive), `weishaupt-2.3.0` (2026-12-14: German comments, a `-de` archive), `weishaupt-2.2.0` (2026-12-02: units on six boiler fields), `weishaupt-2.1.1` (2026-12-01: comments of the boiler status bits and of the check byte, two labels), `weishaupt-2.1.0` (2026-12-01: clock of the room units, read only, 1 119 messages, 707 in metadata), `weishaupt-2.0.2` (2026-12-01: `SwitchOnRuntime`, 0 = off in the comment), `weishaupt-2.0.1` (2026-11-29, the one deployed), `weishaupt-2.0.0` kept as a pre-release, `weishaupt-1.6.0` the last 1.x | Unified `src/wolf/` definitions (`src/main.tsp`): 1 104 messages, 692 in metadata; `src/fr.yaml`, `src/nl.yaml`, German keys in `src/de.yaml`, `metadata/weishaupt.toml` (linked bounds, `stored_only`, fault-history `pointer`, `specialist` menu, `shared_with`, vendor codes, fault code lists), library pin on `v0.31.0-weishaupt.2`. Breaking in 2.0: `SwitchOnRuntime` in minutes. On the test installation at `3.0.1`, bundled in the `weishaupt2mqtt` add-on 0.2.0 (`out/ha-deploy-log.md`) |
| `aghulas/ebus-typespec` | `typespec-ext` (`v0.31.0-weishaupt.2`, pre-release); `wcrc-decorator` `75c7d58` (`v0.31.0-weishaupt.1`) | `@crc`, `@wcrc`, and `@fills` + message-level attributes (the `crc`/`fills` columns) |
| `aghulas/ebusd` | `v26.1-weishaupt.2` (extension: computed checksum `crc`, composite reads `fills`, IDs > 7 bytes); `crc` `492867d9` (`v26.1-weishaupt.1`) | Run-time `[WCRC]` register checksum + the extension |
| `aghulas/weishaupt2mqtt` | `v0.1.9` (Latest, 2026-12-02: regulation descriptor on `bridge/descriptor`, boiler fault memory most recent first; the add-on 0.1.8 still carries 0.1.5), `v0.1.5` (2026-11-29: reads the 2.x definitions) | All-in-one functional MQTT bridge (pure Python 3.11+, bundles ebusd with CRC and the definitions, guarded level-1/level-2 writes, program diffs, hourly on-demand settings/counters poll, native clock sync, HA Supervisor MQTT auto-auth). Deployed on the test installation as add-on 0.2.0 (`aghulas/ha-addons`, branch `weishaupt`), bridge code `v0.2.0` with definitions 3.0.1 |
| `aghulas/ha-weishaupt` | `v1.6.0` (Latest, 2026-11-29: definitions 2.0 supported); `v1.5.0` (2026-11-28: set-up with the bridge alone, vendor parameter codes, fault code labels); earlier versions kept | Home Assistant companion (consumes `weishaupt2mqtt` MQTT or `ebusd` TCP + `weishaupt-metadata-<version>.json`). Deployed on the test installation at `v2.0.0` (bundles 3.0.1), no metadata file beside the configuration (the bundled 3.0.1 is used) |

### Open pull requests

| Pull request | Branch | Status |
|---|---|---|
| [john30/ebusd-configuration#717](https://github.com/john30/ebusd-configuration/pull/717) | `aghulas:weishaupt-pr` `4cd5a54` | Open, mergeable, no review yet |
| [john30/ebusd#1825](https://github.com/john30/ebusd/pull/1825) | `aghulas:crc` `492867d9` | Open, mergeable, no review yet |
| [john30/ebus-typespec#8](https://github.com/john30/ebus-typespec/pull/8) | `aghulas:wcrc-decorator` `75c7d58` | Open, mergeable, no review yet |

Checked 2026-12-01: no review on any of the three; last activity on #717 is our comment of
2026-11-27, on the two others 2026-11-17.

Also posted: john30/ebusd#1814 (arbitration data point) and john30/ebusd-configuration#616
(coordination with another contributor converting `J0EK3R/ebusd-configuration-weishaupt`).

Upstream topic branches (`upstream/<topic>`) are cut on demand from `weishaupt` when the maintainer
responds to #717; their prepared titles and bodies are in `docs/upstream-topics.md`.

## Roadmap after 3.6.0 (2026-12-18)

Review of what arrived from 2026-12-15 to 2026-12-18 (evidence commits, contact sessions, the two
outreach catalogues), and what can be built from it. Read only: nothing here was posted or read on
a bus. "Def" says whether a finding meets rule 3 for a definition (a read compared with a
display, a vendor document, or the vendor tool); "Bench" whether it gives a profile
(`docs/bench.md`: an identification answer, raw or composed from a scan result, plus answer
bytes). Checked against fork `weishaupt` `90ab70c` (3.5.0) and `ga315-more` (3.6.0): none of the
registers called "not defined" below has an `@ext` on either.

### 1. Inventory of new data

| # | Finding | Source | Def | Bench | Missing |
|---|---|---|---|---|---|
| 1 | WRSol 2.0 (SW 2522) at `15`: seven `09 00` registers, panel-checked; released in 3.4.0; pump speed `0xf53c` panel-checked 2026-12-18 (branch `wrsol-pump-speed`) | ThomasPietrzak, `aghulas/weishaupt-ebus#8` ([record](../evidence/sol-identification.md)) | done | done (`wtc25a-0315-wrsol`) | collector power and average speed with the pump running |
| 2 | Vendor WRSol RAM map v2.40 (43 addresses, chapter 11 of "Implementierte eBUS-Befehle", 2007): all seven 2522 registers are in it, +0x0c in `0xf5xx`, +6 for the tank pair | Project-Helianthus transcription ([record](../evidence/sol-identification.md), "Vendor RAM map") | built for 3.7.0 (`tem/fc..sol.SW2422`, owner's decision of 2026-12-18); no for the other 2522 addresses (shift +6 not established past `0xf48e`) | identification only (`TEM;WRSol;2422;1112`, two scan results); no answer bytes | one 2422 read beside its panel would make it a read, not a document; the map names the tank pair TSO/TSU (hot-water tank), our 3.4.0 names say buffer |
| 3 | WRSol 2422 at `fc` (master `f7`): two scan results and two posted files with the map's addresses | DanielKnoop, kneschi2 (`fc.wrsol.csv`, john30/ebusd-configuration#635); a third unit read at `0xf484` (john30/ebusd#1597) | as row 2 | identification composed from the scan result | answer bytes beside a panel (asked on `aghulas/weishaupt-ebus#13`; #635 comment approved for 2026-12-19) |
| 4 | WRSol 2.1, software 0201 / 0213 at `15`, and 0201 at `06`: reads go through service `10 06` with three-byte IDs (`10 04`, `10 05` too), not `09 00`; `09 00` answers echo the address | john30/ebusd#1713 (own file, no answer bytes); #9 (0213, a third-party file runs on it); nokia001's log on #9 (`06`) | no: no answer byte with a display value | identification only (scan results at `15` and `06`) | one `10 06` read with its answer and the panel value; the 04-020 setting of the unit at `06` (asked of nokia001) |
| 5 | WRSol 1.x, software 0100 and 0120 at `15`: addresses `0x0exx`–`0x19xx`, different between the two; one raw answer (`02 97 32` = 12951 pump hours, equal to the owner's figure) | simon42 thread t/60014 ([record](../evidence/sol-identification.md), "Other versions") | one register on 0100 (pump hours) — too little for a file | identification only | one raw read beside the panel per value, per software; contact only through the owner's own forum post |
| 6 | WCM-COM web protocol: telegram IDs are the device's eBUS registers; module types (3 boiler / WCM-SOL, 6 WCM-FS, 9 WCM-KA, 10 WTC-G / WTC-O, 12 mixer); scan IDs 4983–4986; WTC-G / WTC-O software numbers 61488–61493 | five HTTP-side sources ([record](../evidence/wcm-com.md), sections "Other HTTP-side sources", "Two more HTTP integrations") | no: HTTP only, no eBUS byte; names and value lists are candidates | no: no identification, no capture | an eBUS capture beside a running WCM-COM (asked on four repositories, see (b)) |
| 7 | Circuit registers not in our files: 297 / 298 (normal / setback flow setpoint), 306 (reduced mode), 2588 (room-thermostat function), 2418 (DHW advance), 2585, 104 bit `0x40`, 1257 | same; 306 also read raw at `35` (= 1, [raw-probe-2026-12-01](../evidence/raw-probe-2026-12-01.md)) and at module `51` | no yet: value lists from the vendor UI and the vendor tool's forms (`register-candidates.csv`), no display comparison | answer bytes for 306 only | one read on our own bus per register beside the display or the vendor tool ((e)) |
| 8 | Presence `0x006d` (1 = absent): WCM-COM app trace (ID 109), the WTC-60's 9-byte writes with read-back, the heat-pump room unit's read tied to its absence button | [wcm-com.md](../evidence/wcm-com.md), [heatpump-room-unit-8002.md](../evidence/heatpump-room-unit-8002.md) | no: three third-party sources agree, none with bytes on our units | no | one read of `0x006d` at `35`/`75`/`f5` before and after the operator presses the absence key ((e)) |
| 9 | Mode 255 "as control station" in `OperatingMode` (`0x0112`) | lairsdragon/nodered-weishaupt README, 4gismo's mode select citing the device XML | vendor UI only, never on a bus — owner's call | no | a bus read of 255 (none known) |
| 10 | Operating phases above 9: 18 at each burner start and 12, 13, 14, 27 once (WTC-G through a WCM-COM), 19 at burner start (WTC 25-A 03.15), 13 / 14 / 16 in normal running (`0410/5000`) | HTTP integrations; [second-installation](../evidence/second-installation-ebus2mqtt.md); [third-party-forum](../evidence/third-party-forum-and-repositories.md) | no value: the gateway manual says the byte carries fault codes from 11; these values occur without a fault. At most a comment | the phase-19 fixture exists | a vendor list for automats other than WTC-GB / WTC-A |
| 11 | Room unit `W;8002` with a heat pump at `f6`: 26 reads, 13 registers and program 1 shared with `fs1`; new `0x06a7`, `0x06a8`, `0x06b1`, `0x06bf`, `0x06c1`; `0x028a` read as P573 (ours P133); mode 20 | rouzbeh/ebusd-configuration#1 ([record](../evidence/heatpump-room-unit-8002.md)) | no: author states display equality, no bytes | no | scan lines of `35` and `f6`, raw answers beside the display (asked on the PR) |
| 12 | Boiler status byte 6: one value (44.0 °C) above the flow with the burner off, WTC 32-A + WCM-EM 2.1 | FHEM 61017 #191 ([record](../evidence/boiler-status-byte6.md)) | no change: one line, no display; fits `storagetemp` | the line is decoded text, not bytes | a raw `50 0a` with I38 / I39 on the display; which sensor is wired |
| 13 | ga315: P20 / P30 (3.5.0) and P31 / P41 (3.6.0) from EEPROM; P36 = 32 %, P37 = 60 % equal the display but scale ×0.390625 + 0.39 | turbolooser, `aghulas/weishaupt-ebus#1` ([record](../evidence/second-installation-ebus2mqtt.md), section 7) | P36 / P37: no as memory reads (no integer divisor); yes as slot reads if the `50 03` value byte is the display value | his installation is the source of `wtc25a-0315-wrsol`'s automat; a 03.15 profile of its own would add the dump's memory answers | raw `50 03` answers of slots `24` / `25`; status bytes of `23 32 17`, `e3 b2 27`, `f7 b2 33` for fixtures (asked 08:34 UTC) |
| 14 | `HcMode` byte layout (3.5.0); byte 6 `5a` = hot-water setpoint 45 on one unit | [hcmode-layout.md](../evidence/hcmode-layout.md) | byte 6: no (one value, not compared with a register) | — | a second unit's byte 6 beside its hot-water setpoint |
| 15 | Third 03.15 automat (WTC 25-A, scan from an esp-ebus adapter: `08` 0315/0301, `f6` WWST, `35` 9633/ffff) | LeBellier, `aghulas/weishaupt-ebus#12` | — | identification only | raw P30 / P20 / P42–P43 answers beside the panel (asked) |
| 16 | FHEM 61017 page 13: automat 1200 with WCM-EM `2305` (coisarica), WTC-OB `0510/5101` with `15`/`f6` `W 4241/5100`, `35 W 2730`, `75 W 7203` and a WCM-COM (Tiff1112), `0410/5000` with raw `f6` answer (benoti), `50 14` and `09 02` bytes of a WTC 32-A (baba) | [third-party-forum](../evidence/third-party-forum-and-repositories.md) | no new register | yes, composed: scan results plus status telegrams on record | answers to the owner's own post (FHEM, German; the forum's captcha blocks it so far) |
| 17 | WTC-OB 20-A H-PEA-nano with WCM-FS 2726 alone (fourth WTC-OB size); room-unit bytes `35 50 22 03 70 05 00` → `02 e1 00` | Seb1980lux, `aghulas/ha-weishaupt#1` | no new register | partial: no `08` identification | `scan result`, a raw capture of a hot-water push, i30 / i40–i47 (asked 2026-12-18) |
| 18 | WTC 25 automat 1200 (`08 W 1200/0302`, `35 W 2724`) in john30/ebusd discussion #1683 | discussion #1683 | — | identification only | `ga12/InstallerParameters` beside P31/P32/P41/P42: never seen answered by a 1200 (draft waits for the 2026-12-21 slot) |
| 19 | Second WTC-OB (18-B H-O, 05.20 / 51.03) with room-unit addresses `35` / `75` (both 27.30), WCM-EM at `51` (72.03), no manager: the first installation report; 409 decoded readings, none empty; fault history with F21 / F23 / F43 / W22; service counter 903 against burner hours 3 661 | EOSSCHFRE, `aghulas/weishaupt-ebus#9`, comment 7841340530 ([record](../evidence/report-issue-9.md)) | comments only (fork branch `ob-18b-report`: service counter told apart, bit 7 = fault on a second automat); oil fault-code list `wtc-ob-faults` from the manual on branch `ob-fault-codes`, labels accepted | done (`report-issue-9`, 46 reads, `ob/Status`) | panel values (i19, i40–i48, fault memory 1 and 2), one unit or two at `35` / `75`, raw reads (add-on has no `--enablehex`) |

### 2. Roadmap

#### (a) Ready now, or with one owner decision

1. **3.6.0** (ga315 P31, P41): built; goes out after the clients on 3.5.0 (clients-350 session).
   Then announce on `aghulas/weishaupt-ebus#1` (owed).
2. **WRSol software 2422 at `fc`** (`tem/fc..wrsol.SW2422`, circuit `wrsol`, read only):
   **built for 3.7.0** on fork branch `wrsol-240` (rebased on the final `ga315-more`, `251b01d`)
   and workbench branch `wrsol-240`, 2026-12-18, not pushed. The seven registers of the 2522
   file at the vendor map's v2.40 addresses, unshifted; the owner decided on 2026-12-18 to ship
   from the document without waiting for a 2422 read. Names: those of the 2522 file, which 3.7.0
   renames to `StorageTopTemp` / `StorageBottomTemp` and moves to circuit `wrsol` (section
   "WRSol tank names"). Bench:
   `wtc25a-0315-wrsol240-fc` (composed identification, no read answered). **Open:** acceptance of
   the two tank comment strings (fr/de/nl); the clients' installation reports aim WRSol reads at
   `15` only (a `fc` unit sends none); a 2422 read beside its panel would make it a read
   ([record](../evidence/sol-identification.md), "Software 2422 file").
3. **Mode 255** "as control station" in `_operatingMode` (read value only, never written): two
   vendor-UI sources, never seen on a bus, and absent from the vendor tool's mode list. Low value
   (ebusd prints the number). **Owner decision**; label to accept. *Mode 20* (standby of the
   boiler) is in the tool's list ([vendor-tool-against-new-data](../evidence/vendor-tool-against-new-data.md), section 1): a label for
   value 20 now has a vendor-tool source; same owner decision, same release. *Mode 20 decided
   2026-12-18:* added as `BoilerStandby` (fork branch `mode-20`, from `251b01d`), labels
   accepted ("Boiler standby (WTC)", « Veille chaudière (WTC) », "Kessel-Standby (WTC)",
   "Stand-by ketel (WTC)"), basis in [operating-mode](../evidence/operating-mode.md). Mode 255
   stays open.
4. **Comment on operating phases above 9** (no new value): "values above 9 also occur without a
   fault (19 at burner start on a 03.15 automat)", beside the existing gateway-manual comment.
   Comment-only, no client impact.
5. **`ga12` P34 and P37** (*done for 3.7.0:* P34, P11, P43 on fork branch `ga12-more`, P36, P37,
   P38 on `ga12-loads`, see "ga12 P36, P37, P38" below) from the vendor table `0012366`: the bytes and
   masks of every parameter that moved in the WTC 45-A dumps match the table, check byte
   included ([vendor-tool-against-new-data](../evidence/vendor-tool-against-new-data.md), section 7). P34 (low nibble of `0x19`) and
   P37 (`0x1e`, × 0.390625 + 0.39) each have a changed-parameter dump and the table: rule 3 met.
   Fits the 3.7.0 `ga12` work. P34 needs a 4-bit field (ebusd has `BI0:4`; the ebus-typespec
   library stops at `BI0_6` / `BI0_7` and the bits, so a library addition first); P37 has the
   representation question of `ga315` P36 / P37 (no integer divisor for × 0.390625).
   P11, P36, P38 and P43 have the table and one unchanged value each, no changed-parameter dump:
   **owner's call** under the vendor-document precedent of (a)2.

*WRSol pump speed, 2026-12-18:* `wrsol/CollectorPumpSpeed`, `0xf53c` on 2522 (UIN ÷ 10, %),
read by ThomasPietrzak while the pump started and twice beside PS on the panel; fork branch
`wrsol-pump-speed` (from `c0dc97a`), workbench branch of the same name; **released as 3.8.0**,
with the 2422 file at the vendor's `0xf530` (owner's decision, 2026-12-18) and the label ("Solar
pump speed", « Vitesse pompe solaire », "Drehzahl Solarpumpe", "Toerental zonnepomp") accepted
by the owner the same day
([record](../evidence/sol-identification.md), "Pump speed").

Not ready, though listed as candidates: WRSol collector power and average pump speed (`0xf542`,
`0xf53e`: no read beside the panel with the pump running: (b)); presence `0x006d` and the circuit registers
297 / 298 / 306 / 2588 (one own-bus read each first: (e)).

#### (b) Needs one read or capture from a named contact

| Contact (its contact session) | Exactly what | Unlocks |
|---|---|---|
| ThomasPietrzak (contact-thomaspietrzak), `#8` | Asked 2026-12-18: panel labels of the tank pair and the hydraulic variant; `hex` of `0xf53e`, `0xf548`, `0xfc00` (4 bytes), `0xf430` (12); scan `F5A0`–`F5D0`; on a sunny day the scan `F480`–`F5A0` with panel power, speed, average speed and flow | pump speed (`0xf53c` candidate), average speed (`0xf53e`), power (`0xf542`), flow (`0xf598`) on 2522; the Buffer / Storage naming |
| turbolooser (contact-turbolooser), `#1` | Asked 08:34 UTC: raw `50 03` answers of slots `1f` / `24` / `25` / `29`; the `50 00` requests and raw answers with status byte behind his dump; WCM-COM captures from when it was on his bus | P36 / P37 as slot reads (`percent0`); fixtures for `23 32 17`, `e3 b2 27`, `f7 b2 33` |
| kneschi2 (contact-wrsol-owners), john30/ebusd-configuration#635 | Post approved for 2026-12-19 ≥ 15:30 UTC: `fc 09 00` reads of the seven addresses beside the panel; `0xf530` / `0xf536` with the pump running | turns (a)2 into read evidence; speed and power on 2422 |
| Herr-Frodo (contact-wrsol-owners), `aghulas/weishaupt-ebus#13` | Scan line at `fc`; the same six `hex` reads beside the panel | same as kneschi2, second unit |
| nokia001 (contact-nokia001), john30/ebusd-configuration#9 | 04-020 value of the WRSol 2.1 at `06`; boiler model and automat; permission to use their 2.1 file | second point of the WRSol address mapping; a register list for 2.1 |
| WRSol 2.1 owners (contact-wrsol-owners): Davidegb97 (#9), the john30/ebusd#1713 author, Freeride79 (ioBroker 62112) | One `10 06` read with its raw answer and the panel value; scan line | whether the 2.1 family is `10 06` only; a WRSol 2.1 file |
| WRSol 1.x owners (contact-wrsol-owners): simon42 t/60014 (owner's own post, German) | Per value, a raw `hex` answer beside the panel, with the scan line | a 1.x file per software (0100, 0120) |
| `rouzbeh/ebusd-configuration#1` (contact-heatpump-pr) | Asked 2026-12-18: scan lines of `35` / `f6`; raw capture while pressing the absence button; `0x028a` and `0x0112` = 20 beside the display; which `fs1` reads answer `0x8000`; heat-pump model | `0x006d` read and maybe its write; a room-unit-8002 file; a profile |
| WCM-COM owners (their contact sessions): issues on lairsdragon/nodered-weishaupt (#4), sebastianrak/ha-weishaupt-wcm-com (#2), ThomasKeller/HomeAssistant-Weishaupt (#1) and the `weishaupt-ebus-reader` repository (#2) | Asked: `scan full` + `info` (does the WCM-COM answer `07 04`?); 10 min idle raw traffic; telegrams of one mode (274) or presence (109) change from its page; for the reader's owner also the WCM-SOL's answers at `f6` beside its display, and WTC-OB i30, i40–i47 | a WCM-COM-on-the-bus profile; WCM-SOL registers; WTC-OB `0x0c1d` (i30) |
| guido4096 (contact-guido4096), esp-ebus-firmware#418 | Identification lines (`1c` first), source address of the WCM-COM writes, raw `50 23` captures | room unit #4 (`1c.w.fs4`), the WCM-COM write form |
| LeBellier (contact-lebellier), `#12` | Raw answers of P30 / P20 / P42–P43 beside the panel | a third 03.15 automat confirming the ga315 reads |
| Seb1980lux (contact-seb1980lux), `aghulas/ha-weishaupt#1` | `scan result` / `info`; raw capture of a push from the room unit; i30, i40–i47 | a second WTC-OB `08` identification (20-A); `0x0c1d` and statistics on a second OB |
| FHEM 61017 (contact-fhem-61017; owner writes, German) | coisarica: the offered 12:45–16:00 capture with i31 / I38 / I39 and `hex 08502203094501`; baba: `scan result`, `em2 SupplyHCTemp` beside the display; Tiff1112: raw scan answers, what `W 4241/5100` is, `hex` of `0x0ed0` / `0x0ed1` beside i46 / i47 | i31 on automat 1200; byte 6 (storage) on a second family; module software 2305; a WTC-OB 5101 file |
| discussion #1683 (contact-ebusd-1683; post slot 2026-12-21) | `scan result`; `ga12 InstallerParameters` beside P31 / P32 / P41 / P42 | first answered 1200 memory read (fixture for `ga12`) |

#### (c) New files

| File | State | Needs |
|---|---|---|
| WRSol 2422 at `fc` | (a)2: owner decision | — or one read (b) |
| WRSol 2.1 (`10 06` family, software 0201 / 0213) | service known from one third-party file; no answer bytes | (b) WRSol 2.1 owners; a `10 06` model in TypeSpec (three-byte ID) to check against ebusd's `-i` handling |
| WRSol 1.x (0100, 0120) | addresses differ per software; one register on 0100 | (b) simon42; one file per software |
| WTC-OB automat 5101 (`08 W 0510/5101`) | scan only; `08.w.ob.HW5103` does not load; the vendor tool asks for `WH05370` (not shipped), as for 5103, so it treats both alike | Tiff1112 (FHEM): reads beside the display |
| Room unit 8002 (heat pump) | 13 shared registers already read by `fs1`; six new names | (b) heat-pump PR: bytes. Then either a separate `35` file keyed on `8002` or `fs1` messages that tolerate `0x8000`; the heat pump at `f6` (manufacturer `0x00`) stays out of scope |
| WCM-SOL | IDs from HTTP sources (2601 / 2602, 130, 475, 118 / 120) and 20 requests of a reader script at `f6`, no answer; the vendor tool's solar form gives about 70 registers with factors, the HTTP IDs among them ([vendor-tool-against-new-data](../evidence/vendor-tool-against-new-data.md), section 4) | (b) the reader's owner: answers at `f6` and the `07 04` answer |
| WCM-KA software other than 6618 | `15.w.ka` covers the system manager; the WCM-COM reports a KA with "software 266" (format not known) | a scan of such a KA; nothing to do before |
| WTC-G / WTC-O software numbers 61488–61493 | WCM-COM-internal numbers; no link to `07 04` software | a WCM-COM installation's eBUS scan beside its web page; metadata note at most |
| Room unit #4 `1c.w.fs4` (carried over) | address from manuals and the WTC-60 | (b) guido4096 |

#### (d) Bench

Built 2026-12-18 (workbench branch `bench-third-party`, checked on fork `ga315-more`, stock and
fork ebusd; raw lines in [third-party-forum](../evidence/third-party-forum-and-repositories.md),
section 8; identifications composed from scan results where no raw answer is on record):
1. **`wtc-ob-5101-w4241-fs-em`** (Tiff1112, msg1330261). Masters `03` and `10` send on record, so
   `08` and `15` are scanned with plain `--scanconfig` (no known limit here). Result: upstream's
   `08..hc` at `08` (51.01 is not 51.03: the oil file stays out), **`15.w.ka` loads for the
   42.41 / 51.00 device** (the file has no software condition), status `ka/Status`, `03` → `10`
   decoded as `ka/Boiler1Status`, no error line. Whether `ka`'s active reads answer on that device
   is not seen (ebusd polls nothing): a software condition on `15.w.ka` is the owner's call.
2. **`wtc15a-1200-em2305`** (coisarica, msg1369309): only the status broadcast is on record, so
   plain `--scanconfig` loads nothing (known limit asserted); `--scanconfig=08` gives `ga12` and
   `ga12/Status`, `--scanconfig=51` gives `em2` for 23.05.
3. **`wtc-ow-0410-fs`** (benoti, msg1329664): `35.w.fs1`, `f6` no file, `broadcast/KaStatus`
   with phases 13 / 14 / 16, no error. `08` and `0c` not on record, not modelled.
4. **`wtc32a-em-hcmode`** (baba, msg1334012): no scan line, placeholder identification at `51`;
   asserts that the `50 14` exchange is not refused (fails on 3.0.0 with the refusal; passes on
   3.4.0 in the old layout, the bench does not compare traffic values). His scan lines would
   make it a real installation.
5. **`wrsol21-0201-at-06`** (nokia001): the WRSol alone with `--scanconfig=06`, identified as
   TEM, no file. `fc`: left to the `defs-wrsol-240` session (file and profile together).

Still possible:
1. **`wtc25a-0315-ebus2mqtt`** (turbolooser): scan, `f6` WWST1, `05 07`, the complete `df b2 1b`
   answer; adds the `ga315/InstallerParameters` read with its status byte. Low added value beside
   `wtc25a-0315-wrsol` until the other memory answers come with status bytes.

Waiting for a scan line or a capture: WTC-OB 20-A (Seb1980lux), the 8002 room unit and heat pump,
the 03.15 of `#12` (answers), automat 1200 of #1683, **WCM-COM on the bus** (no identification and
no idle capture anywhere; the WTC-60's write bytes alone would make a partial profile of a foreign
master at `ff`: worth it only with an idle capture), a WRSol per version once identified with
bytes (2422, 2.1, 1.x).

#### (e) Reads on our own bus (read only, rule 7; main session or operator)

1. Presence `0x006d` at `35`, `75`, `f5` (`50 22`, check byte by the routine of `docs/ebus-protocol.md`), then again
   after the operator presses the absence key on one unit and once more after cancelling it;
   `0x06a7` / `0x06a8` / `0x06b1` / `0x06bf` / `0x06c1` once (expect `0x8000` or no answer on
   2726 units). Settles `Presence` for `fs1`–`fs3` (read only).
2. Registers 297 / 298 (`29 01`, `2a 01`), 306 (`32 01`), 2588 (`1c 0a`), 2418 (`72 09`), 2585
   (`19 0a`) at `35` / `75` / `f5` and modules `51` / `52`, each beside the room unit's display
   or the vendor tool's FS form (installer parameters 501, 505 / 506). Continues the open em2
   read-only settings item ("`1c 0a` first"). Settles read-only messages on `fs*` / `em*`.
3. ~~`0x028a` beside P133 and P573 on the room unit display (the 8002 conflict).~~ Closed by the
   vendor tool: P133 on the room-unit forms, P573 on the solar form, one register per device
   ([vendor-tool-against-new-data](../evidence/vendor-tool-against-new-data.md), section 2).
4. `OperatingMode` (`0x0112`) after the operator sets each mode on the unit, to see whether 255
   or 20 ever appears (expected: no).
5. `HcMode` byte 6 beside each room unit's hot-water setpoint (one more value).
6. Status byte 6 against the manager's buffer reading (I38 / I39 where shown) at the same
   minute.
7. With the vendor tool: the FS form's item lists for 297 / 298 / 306 / 2588 (value lists).
   The `SOL` question is answered statically: the form is the WCM-SOL's (Kromschröder at `15`,
   second ID byte 4); a WRSol (manufacturer TEM) is unknown to the tool ([vendor-tool-against-new-data](../evidence/vendor-tool-against-new-data.md),
   section 3).

### 3. Release sequence

| Release | Content | Waits for |
|---|---|---|
| **3.6.0** | ga315 P31, P41 | clients on 3.5.0 (in progress); then announce on `#1` |
| **3.7.0** | 13 room-unit vendor codes from the service tool form (decided, section below); whatever of (a)2 WRSol 2422, (a)3 mode 255, (a)4 phase comment the owner accepts; read-only `Presence` and the circuit settings of (e)1–2 that match their display | owner decisions; the own-bus reads; integrate + bench (new profiles of (d) 1–3 and 5 built first, so 3.7.0 is checked on them) |
| **3.8.0** (prepared 2026-12-18) | released content: WRSol pump speed (2522 read, 2422 from the map), WTC-OB fault list `wtc-ob-faults`, second WTC-OB report comments. Still open for a later release: WRSol average speed / collector power / flow; ga315 P36 / P37 as slot reads; fixtures for the ga315 memory reads; `ga12` memory-read fixture | ThomasPietrzak's sunny-day scan; turbolooser's raw answers; #1683 |
| **3.9.0** (prepared 2026-12-19, not pushed) | 25 read-only settings: room-unit `ReducedOperation` / `BuildingConstruction` (registers 306 / 296, labels accepted); the settings the vendor tool reads on its screens at `ka`, `em2`, `em3`, `fs1`–`fs3` (two ebusd windows, labels proposed); the room units' holiday years writable (range 0–99, owner's request of 2026-12-19, for the Christmas holidays); `ka/CalorifierSwitchDiff` limited to 7 K (simulator W3); the room units' frost limit reads +1.0 as "off" (read line −20…1, write line −20…0, metadata key `off`, owner's option C; `frost-limit-off`); `ErrorId` (register 2970) renamed `HistorySelector` (simulator W5); WRSol `CollectorPumpAverageSpeed` and `CollectorPower` (issue 8, 2026-12-19). Shipped with the add-on 0.5.2 (bridge 0.4.7, stable only). Open after it: a "0 = off" inside a range (the manager's DHW charging time 384 shows 0 as "Off"), which `off` does not cover. Then the test channel `3.10.0-test.1` on top (section "Test channel for hypotheses") | the owner's word to publish |

| **3.7.0** | whatever of (a)2 WRSol 2422, (a)3 mode 255, (a)4 phase comment the owner accepts; read-only `Presence` and the circuit settings of (e)1–2 that match their display | owner decisions; the own-bus reads; integrate + bench (new profiles of (d) 1–3 and 5 built first, so 3.7.0 is checked on them) |
| **3.9.0 or later** | WRSol 2.1 (`10 06`); WRSol 1.x per software; WTC-OB 5101; room unit 8002 file; WCM-SOL; `1c.w.fs4` | each its contact's bytes (b) |
| **3.7.0 (decided 2026-12-18)** | Rename `BufferTopTemp` / `BufferBottomTemp` → `StorageTopTemp` / `StorageBottomTemp` (variant 54, TSU on his panel), with `renamed_from`; on fork branch `wrsol-240` | clients follow `renamed_from` |

Owed in passing (from earlier items): announce 3.6.0 on `#1`; francisdb's repair note naming
`--scanconfig=08`; the WCM-COM client proposals (foreign-master detection, refresh after a foreign
write) wait for a capture; the bridge / integration installation reports aim WRSol reads at `15`
only and should follow the scanned address (`fc`, `06`, `16`).

### Access levels (decided 2026-12-19; definitions 4.0.0, fork branch `study/auth-levels`, prepared 2026-12-20, not pushed, not released)

The owner's decisions on the study of 2026-12-19 (four tiers, from the panels' own levels: the
room unit, module and system manager open a user level on a short press of the menu key and an
installer level when it is held 3 s, no code; manuals 83277504 p. 30/34, 83258404):

| Tier | Contents | ebusd level |
|---|---|---|
| user | reads, comfort settings, programs, holiday dates and level (now comfort) | none |
| settings | slope, frost room temperature, summer / winter changeover, date and time (39 rows; regulation, confirmation as today) | none |
| installer | the 40 settings behind the 3 s hold and `ka/DHWSetpoint` (572, now regulation) | `install`, write lines only (`crcwi`, Vaillant's `wi_1`) |
| experimental | hypotheses h001–h025 (41 messages), whole message | `NOT_YET_CONFIRMED` |

`service` stays free for the boiler's code 11 (nothing writable behind it today). Rule 3 now
lets a read-only hypothesis onto `weishaupt` at `NOT_YET_CONFIRMED` (AGENTS.md, test-channel.md);
`weishaupt-test` retires with the transition release, 4.0.0 itself. A hypothesis about a field of an
established WCM register uses the service read `09 02` under another ID. `scripts/check.sh`
step 5 loads the tree without `--checkconfig` (`fixtures.py load`): a duplicate ID fails there.
Metadata: `write.level` (`install`) and the message's `level` (`NOT_YET_CONFIRMED`), optional,
derived from the CSV.

Version (owner, 2026-12-20): **4.0.0**, with the access levels and every hypothesis that fits
rule 3, ending the test channel. Batch 2 (h006–h025) comes from the candidate catalogue
`evidence/vendor-tool-hypotheses-2026-12-19.toml`: the registers that answered with a value
through ebusd and are not defined yet. Left out, for the owner (inventory in the shared notes):
the 129 memory records (`50 00`, no record format), the never-read program registers of `ka`,
the FS 96.31/96.33 items (no answer on record; `35.w.fs1` also serves FS 2.0), the registers that
answer "no value" everywhere (2204–2210, 2417 and 271 at the units) or are refuted (65006 at
`15`), those without a caption (645, 1711, 2585, 309) and 5105 (no caption on the manager's
form). The remote-control files `*.HW0000` (branch `file-layout`) are a layout change, not a
hypothesis: owner's call.

Owner's decisions on the items left out (2026-12-20, "a dans 4.0.0 / b ok / C dans 4.0.0"):
- **into 4.0.0:** the boiler-memory records (`50 00`), with a record format for a memory item
  (area, address, mask) in `hypotheses/`, read only at `NOT_YET_CONFIRMED`; and the
  remote-control files `35.w.fs1.HW0000` / `75.w.fs2.HW0000`, what is established without a
  level (its evidence cited), what comes from the vendor tool alone at `NOT_YET_CONFIRMED`;
- **never:** 2970–2979, 1620 and 1640 (they need a prior write, rule 7);
- **dropped:** 65006 at `15` (refuted); 309, 645, 1711, 2585 and 5105 (no caption: nothing
  to claim);
- **out until a read gives a decodable answer:** the never-read registers (the `ka`
  programs, 320, 671) and those answering "no value" (2204–2210, the FS 96.31/96.33 items).

Done for (a), 2026-12-20: record key `memory` (area, address, length, mask; `scripts/hypotheses.py`
compares it with the bytes the message's ID asks for; schema and contract updated), batch 3 =
h026–h030, the five R5 items with answers on record (RAM 0x21, 0x25, 0x65, 0x6a; EEPROM 0x02–0x17)
on `bc1`–`bc4`. The other 100 memory candidates (automats 03.15, 04.xx, 12.00, controller `f6`)
have no answer on record ("decodes" fails): held until a contributor reads them, question to the
owner whether 03.15/12.00 may rely on their established `50 00` reads instead. Bytes 0x09 and 0x13
of the S block pack several codes in bit groups the TypeSpec library has no type for (bits 5–6,
4–7): they are published whole, the layout in the comment.
Real-bus read pass before 4.0.0 (owner, 2026-12-20, "Avant la 4.0.0"), done the same day,
evidence `service-tool-pass-2026-12-20`. Nothing was left to define:
- the `ka` programs 5904–6770 are `50 22` sub-bytes `17` / `1a`: they were read on 2026-11-17
  (`modules-programs`), and the tool shows the same schedule, slot for slot. Their definitions
  live at `50` (`50.w.em1`) by that record's decision; `15` has no heating program in the tool;
- 320 and 671 are defined already (`DHWSwitchDiff`, `RegulationP`);
- eleven defined `ka` settings agree with the screen, and `DHWMaxTemp` and `DHWMaxLoad` (meaning
  by elimination until now) gain that evidence.
No bus frames could be captured (the bridge's ebusd port is closed). `register-candidates.csv`
has the vendor parameters of 5107 and 2481 off by one (582 and 583 on screen); the catalogue's
`b5-15-*` entries are settled.

Order. The add-on must grant the levels before a definitions release carries them, or the 41
installer settings stop being writable on an installation that updates the definitions alone;
and the bridge 0.4.7 and the integration 2.6.0 accept definitions below 4.0 only (bridge:
warning; integration: refuses the metadata file and falls back to its bundled 3.9.0, whose
holiday and hot-water risk classes then disagree with the bridge's):
1. add-on **0.6.0** with bridge **0.5.0** (owner, 2026-12-20; prepared by its own session in
   `weishaupt2mqtt` and `ha-addons`; replaces the add-on 0.5.3 first planned): the internal
   ebusd granted `install` (the bridge's installer switch stays the gate: the switch changes at
   run time, ebusd's level cannot follow it without a restart), an opt-in for experimental reads
   (`install;NOT_YET_CONFIRMED`) replacing `definitions_channel`, results reported to GitHub;
   the bridge accepts definitions `<5.0`. Must ship before definitions 4.0.0. It reads
   `write.level` and the message's `level` as `docs/companion-contract.md` ("Access levels")
   and `schemas/metadata.schema.json` give them;
2. definitions **4.0.0** (fork commits 2349fe6, fb665a1, e63c82e, 913c96d on `b02cfe0`), with the
   notes for stock ebusd users (`--accesslevel=install`, `filter-level`, how to see the
   hypotheses);
3. the HA integration 2.7.0: accepts `<5.0`, bundles the 4.0.0 metadata; holiday entities on
   the user side, `ka/DHWSetpoint` on the installer side; hypotheses disabled by default;
4. the add-on rebuilt with definitions 4.0.0, installed together with (3).

Release candidates first (owner, 2026-12-20): `weishaupt-4.0.0-rc.1` (rc.2… if needed), then the
final 4.0.0. rc.1 published 2026-12-20. rc.2 prepared the same day: `weishaupt-4.0` rebased on `weishaupt`
`dc8625c` (one holiday period for `fs1` and `fs2`), Polish and Italian labels on the six `fs2` date
entries, settings table of the notice regenerated (87 settings). A candidate is a GitHub pre-release (`--prerelease --latest=false`); 3.9.0 stays
Latest. `scripts/release.sh` takes `<x.y.z>-rc.<n>` only from a branch other than `weishaupt` and
`*-test`, and its notice carries the section "Testing the release candidate" (stock ebusd: the
pre-release's archive as `--configpath`; add-on: `definitions_preview`, off by default; integration:
2.7.0b1 as a beta, tag `v2.7.0b1`; add-on 0.6.1 bundles the candidate). Branch policy, proposed: the 4.0 content goes to the fork as
`weishaupt-4.0` (today `study/auth-levels`), the candidates are tagged on it, and `weishaupt` stays
at 3.9.0 until the final, which fast-forwards `weishaupt` to it and deletes `weishaupt-4.0`; a 3.9.x
fix in between would land on `weishaupt` and be rebased into `weishaupt-4.0`. The clients' version
checks: the bridge reads the first two numbers (`4.0.0-rc.1` passes); the integration
(`metadata_file.py`) splits all three, so a candidate version breaks `version_tuple` and a
`weishaupt-metadata-<x.y.z>-rc.<n>.json` file is not taken: 2.7.0b1 fixes that.

### ga12 P36, P37, P38 and ga315 P36, P37 (decided 2026-12-18) — released as 3.7.0

Owner's decision (option A of three): `ga12/InstallerParameters3` reads EEPROM `0x1c`–`0x24`
(request `54 82 1c`, read only) on fork branch `ga12-loads`, from `ga12-more`. The scale raw ×
0.390625 + 0.39 % has no integer divisor in ebusd, so each field takes the value list
`_ratingPercent`: all 256 raw values, the 101 the panel sets (percent × 2.55 rounded down, every
known pair agrees) named by their whole percent (252 → `99`), the others by the vendor formula to
one decimal (253 → `99.2`). Correct on a stock ebusd and in the clients without a client change; the
value is text (an enum in Home Assistant), not a number. Rejected: a fork-only fractional divisor
(stock ebusd refuses the line and may stop reading the file) and a metadata scale applied by the
clients (ebusd's own outputs would show the raw byte; four repositories). `scripts/metadata.py`
labels a value named by a number with that number (decimal comma outside English). P37 rests on a
changed-parameter dump and the vendor table, P36 and P38 on the table only
([vendor-tool-against-new-data](../evidence/vendor-tool-against-new-data.md), section 7). Field
labels: those accepted for `bc*`; the entry label "Boiler ratings" / « Puissances de la
chaudière » / "Kesselleistungen" / "Ketelvermogens", on both automats, accepted by the owner on
2026-12-18. Keep the list out
of upstream pull requests. Later, optional: clients show numeric-named lists as numbers in %.
**ga315 too** (owner, 2026-12-18): `ga315/InstallerParameters5` (`98 22 1c`, P36 `0x1c`, P37
`0x1e`, read only) on the same branch, the list moved to `wtc_inc.tsp` and shared; his bytes
`0x51` / `0x99` give 32 / 60 %, the display. Slot reads of P36 / P37 are no longer needed.

### WRSol tank names (decided 2026-12-18) — released as 3.7.0

Owner's decision: `sol/BufferTopTemp` / `sol/BufferBottomTemp` become `sol/StorageTopTemp` /
`sol/StorageBottomTemp` (metadata `renamed_from`). Labels accepted on 2026-12-18: en "Storage tank
top / bottom temperature", fr « Température haut ballon » / « Température bas ballon », de
"Speichertemperatur oben / unten", nl "Temperatuur opslagvat boven / onder". Basis: the vendor RAM
map, manual 83258305 (variant 54: TSO/TSU, no buffer sensor) and the panel of the 2522 unit (TSU).
Done on the branch of the WRSol 2.40 file. Second decision the same day: circuit `sol` becomes
`wrsol` in both files (`tem/15..wrsol.SW2522`, `tem/fc..wrsol.SW2422`), every entry with
`renamed_from` its `sol/` key, because a Kromschröder WCM-SOL module also answers at `15`. Done on
the same branch.

### WCM-KA file at `15` and a WCM-SOL (2026-12-18, decided: option B)

`kromschroeder/15.w.ka` loads for any Kromschröder device at `15`, a WCM-SOL module included
(vendor tool: second ID byte 4, [record](../evidence/vendor-tool-against-new-data.md) §3).
**The ID part of the file name cannot tell them apart:** ebusd 26.1 (`src/ebusd/scan.cpp`)
decodes the five ID bytes as a string that ends at the first `00` and shows a byte below `0x20`
as a space (`StringDataType::readSymbols`), then lowercases it, drops every character that is not
a letter, digit or `_`, and takes a file whose ID equals the result or the result less trailing
digits (no prefix match). The KA's ID bytes `57 01 00 41 20` give `W ` and then `w` (bench log:
`read scan config file kromschroeder/15.w.ka.csv for ID "w", SW6618`): the second byte is lost,
so the KA file cannot be narrowed by its ID. Whether `15.w.ka` really loads on a WCM-SOL
depends on the WCM-SOL's bytes 3 to 5: if a `00` follows its second byte (`04`), as on the KA,
room units and modules here, its ID is `w` and the KA file loads; if letters follow, it is not
`w` and the KA file does not load. Tiff1112's raw `07 04` answer at `15` / `f6` (roadmap (b),
FHEM 61017) settles it. Options if it is `w`:
- (A) `15.w.ka.SW6618`: a WCM-SOL with other software gets no file, but so does a KA with other
  software (the only KA scanned is 6618; the WCM-COM reports a KA with "software 266");
- (B) keep `15.w.ka`, and give the future WCM-SOL file a software suffix
  (`15.w.wcmsol.SW<its software>`): at an equal ID match ebusd takes the longer file name, so it
  wins for that software; until then a WCM-SOL loads the KA file (reads only harm the values;
  writes are the client's to guard);
- (C) both: (B) now, (A) once more KA software versions are known.
Bench check either way: no profile loses its KA file (all KAs on record are `6618`).

**Decision (owner, 2026-12-18): option B.** `15.w.ka` stays as it is, no file change now. A
future WCM-SOL file is named `15.w.wcmsol.SW<its software>` (circuit `wcmsol`), so it wins over
the KA file for that software when both match. Still open: Tiff1112's raw `07 04` answer at `15`
/ `f6` tells whether a WCM-SOL reads as `w` at all, i.e. whether the KA file loads on it today.

### Room-unit vendor codes from the service tool form (decided 2026-12-18) — released as 3.7.0

Owner's decision ("Oui, dans la 3.7.0", relayed 2026-12-18; asked in `aghulas/weishaupt2mqtt#16`):
publish the vendor codes of room-unit settings that the service tool's form `TfrmWCMFS20` gives,
without a screen reading, where the form and manual 83277504 agree. 13 codes, all checked against
the manual (meaning, factory value, range where printed): `fs1` P422, P424, P111; `fs2` / `em2`
P462, P461; `fs3` / `em3` P117, P119; `fs3`, `em3` P111. Built on fork branch `fs-vendor-codes`
(from `251b01d`) and workbench branch `fs-vendor-codes`, not pushed
([record](../evidence/vendor-codes.md), "Codes of the service tool form"). Still for a screen on
site with the owner: `DHWLoadingPriority` of `fs1` / `fs2`, `fs3/HeatingCircuitType`,
`OperatingMode` of `fs2` / `em2`; `ka/DHWLoadingPriority` stays a mismatch.

## More label languages (pl and it in 4.0.0, the others after)

Decided by the owner on 2026-12-19: more metadata label languages, first earmarked for v4.0.0;
on 2026-12-20 "pl et it en 4.0.0". We write the labels ourselves; the vendor tool is an index and
a terminology check only, never a source of text.

4.0.0 ships six languages: en, fr, de, nl as in 3.9.0, and Polish and Italian, complete (every
label of the metadata, every comment of the lot, an archive each), `status.languages`
"proposed": written in ordinary heating vocabulary, no Polish or Italian manual read, no reader
yet; terms in `evidence/terms.md`. The format needed no change: `localizedString` takes any
two-letter key, `status.languages` one entry per language; the integration (up to 2.6.0,
`LANGUAGES = en, fr, de, nl`) shows English to a Polish or Italian user until it adds them to
its own languages and translations (owner's call, integration 2.7.0 or later); the bridge names
entities from `en`. The German was compared with upstream's `src/de.yaml` for the core terms
(Vorlauf-, Rücklauf-, Außen-, Raumtemperatur, Heizkreis, Frostschutz, Betriebsart, Sollwert,
Mischer, Zirkulationspumpe, Zündung): the same; where ours differs (Heizkennlinie, Anlagendruck,
Fernbedienstation) it is the vendor's German manual's term. Still to come, each a compatible
release (4.x.0): hu, hr, es, da, sv (ru, no, sl only on request), each with a reader if
possible.

### More label languages (2026-12-19, read only)

The tool's language list, read from its code:
[i18n-languages-from-vendor-tool.md](i18n-languages-from-vendor-tool.md).

- **Languages.** The tool has 15 language slots, and 13 can be selected from its menu.
  Russian and Greek are hidden; Greek is empty.
- **Keys.** The translation tables are keyed by component and property within each window,
  not by register. They map to a register only through the field's German caption: 893 of
  the 1 175 labelled register items match.
- **Coverage.** Most languages have 82–90 % of the German entries as their own text.
  Norwegian and Slovenian have about a third; Russian about three quarters.
- **German only.** The oil-boiler windows (WTO and WTC-OB) have no translation table.

Order of the languages: de (check against upstream `src/de.yaml` first), nl, then pl, it, hu,
hr, es, da, sv; ru, no and sl only on request. Steps:

- Generate the index: window, register or symbol, caption key, and which languages have a
  term. Cross it with every field of the release, boiler memory fields included. Keys and
  flags only, never text.
- Decide the metadata format for more than two languages (`metadata/weishaupt.toml`,
  `docs/companion-contract.md`, the schemas). Check whether the change breaks the integration's
  contract.
- Write German and Dutch, then the others in the order above; a contributor reviews each.

### Definition files by device family (2026-12-18, proposal, fork branch `file-layout`, local)

[file-layout-proposal.md](file-layout-proposal.md): what ebusd can separate (address, `w`, exact
`SW` / `HW`; the tool's type and configuration bytes never reach it), the file each recorded
identification loads today (observed offline), and a ranked proposal. By the vendor tool's own
register tables the FS 1.x, the WCM-SOL and the remote-control modules mostly fit the files they
load; the case with unestablished writes is the remote control WCM-FB (26xx, hardware `00 00`),
which loads every write of `fs1` / `fs2`. Prototype: `35.w.fs1.HW0000` and `75.w.fs2.HW0000`,
same circuits, read only, the 120 messages the remote-control form shows with our type and
factor ([remote-control-registers.md](../evidence/remote-control-registers.md)). Workbench
scripts, neutral without it (checked on `rel-380`): `scancheck.py` answers `ff ff` for an
unkeyed file, `fixtures.py` routes a reading to a file of its circuit that has its message,
`metadata.py` keeps the unkeyed file primary (on `main`). The metadata names such a file in a
new top-level key `subset_files` (what it holds and writes; companion contract), read by the
integration branch `file-keyed-subset` (local): no `definitions_mismatch`, the left-out entities
removed, no write offered. ebusd refuses a write without a write line before sending (simulated
bus, stock and fork). The bench profile `wtc25a-0216-two-fb-modules` asserts the `HW0000` files
and lands with the fork commit, not before. Landing order: fork commit, integration release
(before or with the definitions release that has the files), workbench commits.
**Owner:** whether it goes into a release, and which number (the files and `subset_files` are
additions); the integration release that reads `subset_files`; the module at `f5` (rank 2).
Contributor requests at the end of the proposal (J0EK3R / misc2000, dnai92, a WTC-A 03.06 owner).

## Open

### Holiday period of the unit for circuits 1 and 2 (2026-12-19, fork branch `holiday-shared`, not pushed)

Found by the deployment session while writing a holiday period: `fs1` (`35`) and `fs2` (`75`)
keep **one** holiday period (the unit for circuits 1 and 2), `fs3` (`f5`) its own. A device
fact, not an addressing artefact: the add-on's ebusd log shows two writes `ff 35 50 23 …` read
at `75` 13 s later with no write to `75`, and a write to `75` moved `35`
([holiday-dates.md](../evidence/holiday-dates.md), "Correction (2026-12-19)";
[room-units-shared-store.md](../evidence/room-units-shared-store.md), section 7). Batch D of
2026-11-19 wrote unit by unit and could not see it.

- Fork, local branch `holiday-shared` (one commit on `weishaupt` `b02cfe0`): the six date
  messages of `fs2` carry `shared_with = "fs1/<same name>"` and no write conditions; the CSV
  write lines stay (a write at `75` is kept, in the same store), so the compiled CSV is unchanged
  (a source comment only). Not merged into `weishaupt`, not pushed, no version chosen (a metadata change
  of write conditions; the owner decides the number).
- Workbench, branch `holiday-shared`: evidence corrected, the `shared_with` row of
  `docs/companion-contract.md` reworded (a write at the other address may land in the same store),
  and a `[[shared_store]]` table in the test installation's bench profile that
  `scripts/metadata.py check` enforces (fails on 3.9.0 with the six holiday dates, passes on the
  branch).
- Clients: the bridge must treat the six `fs2` holiday dates as read only (`read_only` /
  `shared_with` in `docs/mqtt-contract.md`: no new notion, the same path as the setpoints and programs);
  the integration (2.6.0 creates a number only for a message with write conditions, as for
  `fs2/RoomSetbackTemp`) drops the six `number.room_unit_2_holiday_*` entities, which become
  orphans to remove, and keeps the `fs2` dates as setting sensors, created disabled. Its
  `model.py` comment on `shared_with` ("a write here is acknowledged and not kept") wants the
  contract's new wording. The daily holiday automation should write `fs1` and `fs3` only.
- Open: whether `HolidayTempLevel` (`3d 01`) is shared too. A write test for the deployment
  session with the owner on site (rule 7): change it on `35`, read `75`, restore.

### Room-unit registers 296 and 306 (2026-12-18) — landed on `weishaupt` 2026-12-19, in 3.9.0 (prepared)

Fork branch `fs-296-306` (from `weishaupt` `8945928`, landed 2026-12-19): read-only `ReducedOperation` (306, P501,
Antifreeze / Setback) and `BuildingConstruction` (296, P504, Heavy / Light) on `fs1` and `fs3`.
The split of the pair comes from the service tool's code. Evidence:
[room-unit-reduced-operation-construction.md](../evidence/room-unit-reduced-operation-construction.md).
Labels accepted by the owner on 2026-12-18 ([terms.md](../evidence/terms.md); German and
Dutch provisional). Its two readings moved into `evidence/fixtures.toml` with the landing.
`ReducedOperation` on `fs2`, `em2` and `em3` came with the tool-register reads (`tool-reads`,
landed the same day, same label).

Next:
- a read of P504 on the room-unit display beside `65 28 01` settles the Heavy / Light labels;
- the heating modules (`51` answers both with 1) are a separate step, as are the vendor codes
  P501 / P504.

### Second read-only ebusd window: the tool's registers still unread (2026-12-19) — run, in 3.9.0 (prepared)

**Done 2026-12-19:** 59 reads, all answered
([record](../evidence/ebusd-test-session-2026-12-19.md)). From it, `em2/PumpControl` and
`em2/SolarYieldHC` (fork branch `tool-reads-2`, landed on `weishaupt` 2026-12-19 with
`tool-reads`, the messages of the window of 2026-12-18). The plan as prepared:

**Why.** The vendor tool's batch 5 on the simulator (`evidence/vendor-tool-simulator-2026-12-18.md`,
"Asked by the tool and on no record") lists the registers the tool asks for at `15`, `35`, `52`,
`75` and `f5`. The window of 2026-12-18 ([plan](ebusd-test-session-2026-12-18.md),
[record](../evidence/ebusd-test-session-2026-12-18.md)) read 79 of them. This window reads the
rest through ebusd, in the tool's own form, so that every register of that list is on record.

**Read list: 59 reads**, two files of `r1` read messages (`09 02 03 <lo> <hi> 02`, two bytes), in
[ebusd-test-session-2026-12-19/probe/](ebusd-test-session-2026-12-19/probe/), made by
`mkprobe.py` beside it. Checked: `--checkconfig` in `john30/ebusd:v26.1` with the window's
arguments finds 59 messages, 59 poll; every line is `r1` on `09 02`; no ID holds `a9` or `aa`.

| File | Address | Registers | Survey of 2026-11-19 (`50 22`) |
|---|---|---|---|
| `f-asked.csv` (29) | `15` | 118, 120, 309, 65006 | `18 fc` (no sensor) for 118 and 120, `00 80` (no value) for the others |
| | `35` | 3, 13, 82, 86, 87, 129, 271, 277, 297, 298, 857, 1710, 2588, 2601 | all `00 80` |
| | `52` | 12 | `18 fc` |
| | `75` | 2204–2210, 3103, 3105 | all `00 80` |
| | `f5` | 1711 | `00 80` |
| `g-modules.csv` (30) | `51` | 86, 87, 129, 271, 277, 857, 1710, 1711, 2204–2210, 3103, 3105 | answered except 1711 and 2204–2210, 3105 (not read) |
| | `52` | 129, 271, 277, 1711, 2204–2210, 3103, 3105 | answered except 1711 and 2204–2210, 3105 (not read) |

`f-asked` is the tool's list as asked: it settles from the bytes alone (the same "no value" through
`09 02` as through `50 22`, or not). `g-modules` reads the same settings at the modules that hold
the room units' circuits (`35` answers `00 80` for them and keeps them on `51`, as the window of
2026-12-18 showed for `75` and `f5`); the new ones (1711, the screed-drying registers 2204–2210,
3105) are the candidates for read-only messages, with a panel reading to name them.

**Left out.**
- The hot-water and circulation programmes of `15` (5904–6002, 6672–6770, 42 registers): all
  slots are on record at `15` in [modules-programs.md](../evidence/modules-programs.md) (equal to
  `50` and `f6`), and defined at `50`.
- `15` 320 and 671: defined (`ka/DHWSwitchDiff`, `ka/RegulationP`) and on record.
- Everything the window of 2026-12-18 read (79 reads), registers 296 and 306 of the room units
  (their own record), and what 3.8.0 defines at the same address (`15` 3, 12, 13; `51`/`52` 82,
  297, 298, 2601; `52` 857, 1710 on the fork branch of 2026-12-18).
- The boilers' memory bytes (`50 00`): read on 2026-12-18, not for this window.
- Register 2970 (the History selector) and any register whose read the tool starts with a write
  (the History tabs, the WRSol's yields 1620 and 1640): never.

**Outage.** Measured on 2026-12-18: 16 s from stopping the bridge to ebusd's signal, one read
every 2 s, 41 s from starting the bridge to `online`; 79 reads gave 6 min 45 s. Two rounds of 59
reads are about 4 min; with the start and stop, **the bridge is stopped about 5 to 6 minutes**.
Bus time stays under 4 % of a round (a `09 02` read is about 70 ms).

**Steps** (as on 2026-12-18; run by the session that installs on the host, on the owner's word):
1. `ha_taches`: no write of another session in progress.
2. Install the store's eBUSd add-on, not started. Write the two files into a fresh folder under
   `/config/` and compare their SHA-256 with `probe/SHA256SUMS`.
3. `commandline_options`: `--configpath=/config/<folder>`, `--pollinterval=1`,
   `--mqtthost=localhost`, `--device=<the bridge's ebus_device>`. Never `--enablehex`,
   `--mqttport`, `--scanconfig` or a port.
4. Stop the Weishaupt2MQTT add-on; start eBUSd; follow its log (`poll|bus error|signal`) for
   two full rounds; stop it; start the bridge; check `weishaupt/bridge/state` = `online`.
5. Keep the eBUSd add-on's log of the window in the sessions' notes; uninstall the add-on.

**Stop rule and rollback.** `00 80`, `18 fc` and `ff ff` are answers. A send error retried by
ebusd is noted and the read taken from the other round. Anything else in the log (a write, a
scan of devices, a lost signal): stop eBUSd at once and start the bridge. The bridge's
configuration is not touched, so starting it is the whole rollback; if it does not come
`online` in 2 minutes, restart that add-on once, then call the owner. The eBUSd add-on is
uninstalled in every case.

**After.** An evidence record of the answers; read-only messages proposed on a local fork branch
only for values that are not "no value", named by a panel reading where the form leaves a doubt.
Nothing is pushed or released without the owner's word.

### Vendor tool: per-window catalogue from its code (2026-12-18, local, not pushed)

[Catalogue](../evidence/vendor-tool-window-catalogue.toml) and
[report](../evidence/vendor-tool-window-catalogue.md): 16 windows, 3 153 fields, each with its
target, service, type, factor, limits and value list, marked against release 3.8.0, the records
and the simulator logs of 2026-12-18. Every register the tool asked on the simulator is an item
of the catalogue, except three routines (History selector and entries, boiler Statistic `50 22`,
`f6` register 3); 101 of the 228 boiler memory bytes asked are whole-block reads, not items.
The simulator and bus-scan records it cites by name landed on `main` with it (2026-12-19). Next:

- Read-only ebusd reads on our bus: 132 system-manager registers, 145 room-unit targets, 50 R5
  memory fields not defined in 3.8.0 (`settle = ["ebusd-read"]` in the catalogue).
- The EEPROM address of the R5 Manufacturer parameters, and the RAM-to-EEPROM mirror of
  `0003362` and `0012366` (would mark the board-362 and 364 windows against `ga315` / `ga12`).
- Simulator batches 2–4: use the `expected` lists so each window needs one tab opened.

*2026-12-19:* the tool's "asked, on no record" lists of the simulator record crossed with the
catalogue and the code: [hypotheses](../evidence/vendor-tool-hypotheses-2026-12-19.toml) (267
records for the test channel) and [report](../evidence/vendor-tool-hypotheses-2026-12-19.md).
177 items from the catalogue, 46 filled by code reading (older automats' boiler RAM, `f6` XRAM,
R5 `F_CODE` and its constants block); five open questions. The format of the records waits for
`docs/test-channel.md`.

### Test channel for hypotheses (2026-12-19; superseded 2026-12-20: ends with 4.0.0, no pre-release published)

What the vendor's software tells (tool code and forms, simulator, memory maps) is published as
read-only **hypotheses** on a test channel for contributors to check, before an evidence record
lets it into `weishaupt`: [test-channel.md](test-channel.md).

- **Workbench** (this repository): `hypotheses/test-channel.toml` (records h001–h005, batch 1),
  `scripts/hypotheses.py`; `DEFS_CHANNEL` (`stable` | `test`) in `metadata.py`, `fixtures.py`,
  `check.sh`, `integrate.sh` (derived from a branch `*-test`), `release.sh` (`x.y.z-test.n`
  from `*-test` only); metadata schema: `definitions.channel`, message `status` and
  `hypothesis`, `open.hypotheses`; contract section "Hypotheses"; `tests/test_hypotheses.py`.
  The stable build of `weishaupt` is unchanged (same metadata, same checks).
- **Fork**: branch `weishaupt-test` on `weishaupt` (3.9.0 since 2026-12-19, rebased without a
  conflict; none of its hypotheses became a stable message), one commit with batch 1: `ka`
  `OperatingMode` (274), `em2`/`em3` `RoomThermostatFunction` (2588), `fs1`–`fs3`
  `InputH1Function` (2651), `WTCDelay` (1556), `ScreedDryingFunction` (282); 12 messages, all
  read only. `INTEGRATION=weishaupt-test BENCH=1 scripts/integrate.sh`: all checks passed
  and the bench with stock and fork ebusd (15 profiles, 19 runs each, 0 failed); the stable
  check of `weishaupt` passes unchanged with the new scripts (973 messages).
- **Add-on and bridge**: option `definitions_channel` (`stable` default, `test` opt-in); the
  installation report adds a section `hypotheses` with the raw answer of each hypothesis message
  (read only, labelled test); the bridge neither polls nor publishes them. Branches
  `test-channel` (weishaupt2mqtt, bridge 0.5.0 prepared 2026-12-19: definitions 3.9.0 bundled, tests
  on its metadata and fixtures) and `weishaupt2mqtt-test-channel` (ha-addons, add-on 0.6.0 prepared
  2026-12-19: bridge 0.5.0, definitions 3.9.0, test definitions `3.10.0-test.1` baked in); the
  SHA-256 pinned there are those of the local builds of both releases, not published. Rebuilt the
  same day on 3.9.0 with the holiday years and the 7 K bound: `weishaupt-test` rebased again
  (no conflict), the bridge's `test-channel` carries 0.4.7's tests, and the add-on 0.6.0 sits on
  0.5.2 (stable 3.9.0 for the Christmas-holiday writes ships first, without the test channel).
- **Installation report**: `schemas/installation-report.schema.json` takes the bridge's section
  `raw.hypotheses`. The integration passes the bridge's `raw` whole into the report file (checked
  in `report.py`), so the section reaches the posted report; its issue text (summary) does not
  mention it yet.
- **Home Assistant integration** (not changed): it ignores a metadata file named
  `weishaupt-metadata-<x.y.z>-test.<n>.json` (its file-name pattern and `version_tuple` take
  `x.y.z` only), so it stays on its stable metadata and creates no entity for a hypothesis; the
  bridge publishes none. To show them, it would need to accept a test metadata file and create
  the entities of messages with `status: "hypothesis"` disabled by default, labelled "à vérifier"
  (with the `compare` text as a hint), never writable, kept out of anything that renames entities
  when the channel changes; and the bridge would publish them (decision 2). The summary of its
  report could count the hypotheses read and answered.

Open decisions (owner):

1. Publish (after 3.9.0): push `weishaupt-test`, pre-release `weishaupt-3.10.0-test.1` (never Latest;
   `3.9.0-test.1` would sort before 3.9.0), and an
   add-on 0.6.0 that bakes it in (the three `TEST_DEFS_*` build arguments from the
   pre-release's `sha256sums`). The add-on branch carries bridge code that is not released
   (still bridge 0.4.6): release the bridge first (0.5.0, prepared locally 2026-12-19) or say so
   in the add-on's notes.
2. Bridge: report only (default now) or also publish hypothesis messages over MQTT on the test
   channel, for the integration to show as "à vérifier".
3. h002 (2588): the read 1.0 is either "off" or "day off" depending on the offset of the list;
   a room unit set to a known value settles it.
4. Rebase order: done 2026-12-19 (`fs-296-306`, `tool-reads`, `tool-reads-2` landed on
   `weishaupt` for 3.9.0, then `weishaupt-test` rebased on it).
5. The simulator and window-catalogue records landed on `main` on 2026-12-19; batch 1 still
   cites `register-candidates.csv` and the bus read of 2026-12-18, and can cite them in batch 2.

### Second WTC-OB installation report (2026-12-18, local, not pushed)

EOSSCHFRE's installation report on `aghulas/weishaupt-ebus#9` turned into evidence, nothing
published. Workbench: [report-issue-9.md](../evidence/report-issue-9.md) (raw table from the
converter plus the decoded diagnostics: statistics, fault history, room units, heating curve),
profile `bench/profiles/report-issue-9` (passes on 3.6.0, stock and fork), four reading blocks
in `fixtures.toml`; `scripts/report_to_profile.py` now expects the release's file where the add-on
loaded it from `weishaupt2mqtt/`; scan attribution of `75` corrected in
[third-party-forum-and-repositories.md](../evidence/third-party-forum-and-repositories.md); a
point at slope 14 noted in [heating-curve.md](../evidence/heating-curve.md), the shared store on
27.30 in [room-units-shared-store.md](../evidence/room-units-shared-store.md). Fork: branch
`ob-18b-report` (`ef7af66`, one commit on `weishaupt` `90ab70c`, which does not hold the 3.6.0
ga315 commits `255804f` / `251b01d` yet: comments of `ServiceCounter` and
`_oilFaultKind`, metadata evidence; `INTEGRATION=ob-18b-report BENCH=1 scripts/integrate.sh`
green, bench 9 runs stock and fork); **released as 3.8.0**. Contributors:
EOSSCHFRE added to `README.md` and the notice. Open: the
panel questions of the record; add-on and report proposals in the shared notes (hand-over
`eosschfre-report-handover.md`).

### WTC 15-A findings (2026-12-18) — released as 3.7.0

From [wtc15a-sw0315-third-party-data.md](../evidence/wtc15a-sw0315-third-party-data.md),
sections 1 to 3. Fork branch `hcmode-notes` (from `251b01d`): `HcMode` comments (RoomTemp
truncated, byte 6 hot-water setpoint in force, byte 0 bit 4 comfort candidate), no field change.
Workbench: 7 `ga315/Status` fixtures, bench profile `wtc15a-0315-fs`, the open rounding point of
[hcmode-layout.md](../evidence/hcmode-layout.md) closed.

### ga12: P34, P11 and P43 from memory (2026-12-18) — released as 3.7.0

Owner's decision: P34 and P37, and also P11, P36, P38 and P43, in the WTC 45-A file. Fork branch
`ga12-more` (from `251b01d`): library pin `v0.31.0-weishaupt.3`, `ga12/InstallerParameters2`
(`dd b2 19`: P34, P11, P43), metadata. Library: `ebus-typespec` fork branch `bit-fields` (from
`v0.31.0-weishaupt.2`), `BI0_4` and `BI4_2` with a test, version commit `0.31.0-weishaupt.3`.
Record: [wtc45a-third-party-data.md](../evidence/wtc45a-third-party-data.md), last section.
Done: library `v0.31.0-weishaupt.3` published (pre-release, tag on the `bit-fields` version
commit, asset `ebusd-ebus-typespec-0.31.0-weishaupt.3.tgz`); labels of P11, its list and the entry
accepted by the owner (2026-12-18). Open:
- **P36, P37, P38:** not in `InstallerParameters2` (ebusd has no scale for ×0.390625 + 0.39).
  On the owner's decision (2026-12-18, option A) they go in their own message,
  `ga12/InstallerParameters3`, with a text value list, built on a branch from `ga12-more` by the
  session working on their scale. Offsets kept in the record (`0x1c`, `0x1e`, `0x24`).

### Oil fault-code list `wtc-ob-faults` (2026-12-18) — labels accepted, released as 3.8.0

What the numbers of the WTC-OB fault history mean, from manual 83314005 (1/2024-06, chapters
10.3 and 10.4, pp. 106–113; the 04/2022 edition prints the same list; Dutch and German editions not
on the portal): record [wtc-ob-fault-codes.md](../evidence/wtc-ob-fault-codes.md). Metadata only,
the CSV does not change: scheme `wtc-ob`, list `wtc-ob-faults` (55 numbers, 27 W and 37 F codes,
9 numbers with both letters), on `number` of `ob/FaultHistoryEntry1`–`16`; not on
`ob/ErrorStatus` (coding unknown); `nocon` left out (not a number). `wtc-gb-faults` stays off the
oil automat: F30, W35, F37, F38, F41, F47, F55 mean other things there. Contract: a line in
"Code lists". Fork branch `ob-fault-codes` (`bbc5fdd`, on `ob-18b-report` `ef7af66`), workbench
branch `ob-fault-codes`; `INTEGRATION=ob-fault-codes BENCH=1 scripts/integrate.sh` green; to merge
by the main session. Labels of the 55 entries and of the list accepted by the owner on 2026-12-18
(fork `ob-fault-codes`, status `accepted`). Open:
bit 7 set = F still inferred from the phases, a fault seen on a panel and in the bytes at once
would settle it; the WTC-OB 45 (manual 83313905) not compared; on an oil installation the WCM fault logs
(`em1`, `fs*`, `ka`) still read boiler numbers in `wtc-gb-faults`, so a relayed oil code would be
mislabelled (needs a relayed oil fault on the bus, or a list chosen per installation).

### ga315: P31 and P41 from memory (2026-12-18) — released as 3.6.0

Owner's request through turbolooser's contact session, aimed at an announcement as 3.5.1. Fork
branch `ga315-more` (from `weishaupt` `90ab70c`), workbench branch `ga315-more` (from
`main` `ede8d36`). His EEPROM dump `0x00`–`0xdf` and four display values (P31, P36, P37, P41) went
into [second-installation-ebus2mqtt.md](../evidence/second-installation-ebus2mqtt.md) section 7.
`InstallerParameters0` (P31, request `23 32 17`) and `InstallerParameters4` (P41, `a7 02 1f`),
both requests never seen answered. P41 was first a field of `InstallerParameters`; on the owner's
word (2026-12-18) it moved to a message of its own, since all three clients read that message's
values by position and a bridge on 3.5.0 metadata would have published P41 as `pumploadmin`.
`InstallerParameters` is identical to 3.5.0 (compiled CSV and metadata). Open:
- **Version:** 3.6.0, the owner's word on 2026-12-18 (« go pour 3.6.0 »), after the clients on 3.5.0.
- **P36, P37:** equal the display, but ×0.390625 + 0.39 has no integer divisor in ebusd. Read
  from memory in 3.7.0 with a value list (section "ga12 P36, P37, P38"); slot reads not needed.
- **Fixtures:** no answer with its status byte exists for `23 32 17`, `e3 b2 27`, `f7 b2 33`;
  asked for the raw answers of the requests behind his dump. No fixture for `a7 02 1f` either;
  P41's byte stands in the complete answer of 2026-11-27 to `df b2 1b`, which no longer decodes it.

### Promised for the next definitions release (2026-12-18) — released as 3.5.0

**Released as 3.5.0 on 2026-12-18** (owner's word « oui on crédite Acemach1ne », the yes to
publish with the labels accepted and Acemach1ne credited): fork `weishaupt` `90ab70c` (merges of
`hcmode-layout` and `ga315-memory`, labels accepted), release Latest; bench 8 runs per ebusd, all
green; `--checkconfig` on the download: 1 384 messages. Contact sessions of Acemach1ne and
turbolooser told. Clients not yet rebuilt on 3.5.0.


- **ga315, a second memory read (read only).** Committed to turbolooser on
  [`aghulas/weishaupt-ebus#1`](https://github.com/aghulas/weishaupt-ebus/issues/1#issuecomment-7833664479)
  on the owner's word. The next release touching `08.w.ga315.SW0315` adds P20 at EEPROM `0x2e`
  and P30 at `0x37`, both read only. His blocks `e3 b2 27` / `f7 b2 33` / `fb b2 3f` of a WTC 25-A
  (W 0315/0301) give `0x2e` = `ff` (P20 −1 K) and `0x37` = `29` (P30 41 °C), equal to his display
  and to the predictions of table `0003362`. Check byte `e3` at `0x43` over `0x3d`–`0x42`
  follows the WTC-GB rule. The blocks go into
  [the 03.15 record](../evidence/wtc25a-sw0315-third-party-reads.md), with his installation as
  the source. Tell his contact session when it ships.
  **Prepared 2026-12-18, not pushed or released:** fork branch `ga315-memory` (from `weishaupt`,
  merged with HcMode by the main session), `InstallerParameters2` (P20) and `InstallerParameters3` (P30), labels
  proposed; the blocks went into
  [second-installation-ebus2mqtt.md](../evidence/second-installation-ebus2mqtt.md) section 7 (his
  own record) rather than the 03.15 record, which cross-references them. No fixture: his post
  gives the twelve bytes after the status byte, not the status byte. Version proposed: 3.5.0
  (`CHANGELOG.md`, Unreleased).
- **HcMode (`50 14`) layout**, fork branch `hcmode-layout` (`5f91c28`), under check by its
  session. Tell Acemach1ne's contact session the version when it ships. The Contributors credit
  for Acemach1ne is the owner's call.

### Larger installations (2026-12-17, fork branch `larger-cascades`, not released)

Owner's request: cascades with more boilers and more mixing circuits. From the manuals
([record](../evidence/larger-cascades.md)): the system manager drives four boilers, A–D (slaves
`08`, `18`, `38`, `78`), and modules EM#2–#8 sit at `51`–`57`. On fork branch `larger-cascades`
(two commits on `weishaupt`, local): `38.w.bc3.SW1104`, `78.w.bc4.SW1104` (copies of `bc2`,
`PowerDemand` to `33` / `73`) and `53.w.em4` … `57.w.em8` (copies of `em3`, settings read only,
`HcMode` from the masters of room units #4–#8); metadata devices `boiler3`, `boiler4`,
`module4`–`module8` (labels accepted 2026-12-17). Workbench: the record, bench profile
`four-wtc-gb-manager-seven-em` (borrowed readings, `circuits = ["bc3=bc1"]` in `busim.py`),
notice, CHANGELOG draft (3.3.0 proposed), discoveries. `scripts/integrate.sh` green (1 375
messages); bench green on stock and fork ebusd (new profile: 16 files, 859 reads; the three
others unchanged). **Released as 3.3.0 on 2026-12-17** (owner's word « Oui, accepte les noms et
publie en 3.3.0 »; labels accepted, fork `weishaupt` `aba714e`, release Latest; bench 7 runs per
ebusd, 6 profiles, all green; `--checkconfig` on the download: 1 375 messages). Clients bundling
3.3.0 published the same day (owner's word « publie les 3 clients »): bridge v0.4.2 (merge
`9ffddbd`; cascade view follows `bc1`–`bc4`; `bridge/metadata` holds the circuits present, compact,
as the whole 3.3.0 metadata, 2.13 MB, was over Mosquitto's default 2 000 000-byte packet limit),
add-on 0.4.2 (ha-addons `weishaupt` `c4aa2a8`; option `scan_addresses`, default `08`: one `scan 08`
at start when no file is loaded there), integration v2.3.2 (merge `e7f0a55`; repair naming
`--scanconfig=08` after one `scan 08`, the bridge's hourly write limit, metadata 3.3.0). Next: a
reply on `aghulas/weishaupt-ebus#8` (module at `53`); the Pi's Mosquitto packet limit before
installing 0.4.2. Open, no file: boiler E, other automat software in a
cascade, room units #4–#8, writes on `em4`–`em8` (discoveries, 2026-12-17).

### Test bench (2026-12-17, first version, local branch)

Whole installations we do not have, run end to end before each release (`docs/bench.md`): a
simulated adapter in ebusd's enhanced protocol (`scripts/busim.py`), three profiles
(`bench/profiles/`: the test installation; a lone WTC-OB 35-B; a WTC 25-A 03.15 with a WRSol),
the runner (`scripts/bench.py`, `scripts/bench.sh`: stock and fork ebusd in Docker), the bridge
stage (`scripts/bench_bridge.py`: weishaupt2mqtt and Mosquitto, a fresh start and two upgrade
scenarios). `scripts/release.sh` runs it on the English archive last, a mandatory step (owner, 2026-12-17); `BENCH=1
scripts/integrate.sh` on the checked tree. On the archives of `out/release/`: 3.2.1 fails on the
WRSol file (`tem/15..sol.SW2522.csv:3: duplicate entry`), 3.2.2 passes; the lone WTC-OB loads its
file only with `--scanconfig=08`, asserted as a known limit. Next:

- the bridge's upgrade scenarios go green with the write-guard fix of the bridge (state file
  against the add-on option, retained `bridge/config/set`);
- installation reports (`ha-weishaupt` 2.2.0) converted to profiles, each with its record:
  *built 2026-12-17 (local branch, owner's approval of the task):* schema
  `schemas/installation-report.schema.json` (report 1, list 1), converter
  `scripts/report_to_profile.py` (+ `report_from_issue.py`, `bench_report.py`), workflow
  `report-to-bench.yml` (by hand, issue number → draft PR; not yet run on GitHub: needs the setting
  *Allow GitHub Actions to create pull requests*). Acceptance on 3.2.3: reports of the
  `wtc-ob-alone` and `wtc25a-0315-wrsol` installations, made by ha-weishaupt's `report_core.py` on
  the bench, give the same bench results, stock and fork; the WTC 25-A one fails on 3.2.1 with the
  WRSol file and the P30/P20 request. A report v1 has no traffic: the converter refuses or takes a
  supplement / `--assume scan-cycle`. Report v2 (listen, ebusd's load result and errors, schema
  version): designed in `docs/bench.md`, for the integration, the bridge and `report_core.py`;
- a Home Assistant stage (the integration's `pytest-homeassistant` tests fed with the bench's
  ebusd or MQTT output);
- the bridge stage in the bridge's and the add-on's CI, against the latest release;
- *WRSol at another address (2026-12-17, local branch `wrsol-address`):* the WRSol 2.1 manual
  documents *Adresse eBUS* 04-020, 2 … 16, factory 2 (83287604 pp. 110, 155; none in the 2.0 /
  1.x manuals); the bus mapping (master priority order, slave = master + 5) is inferred and
  recorded as such in `evidence/sol-identification.md`, with its clashes (2: system manager; 3-5:
  room units; 8: ebusd `31`; 10: `f1`; 11-15: boilers). Profile
  `two-wtc-gb-manager-two-em-wrsol-16` (setting 7, slave `16`) and a run check `scanned` (an
  address must show an identification, a file `""` alone passes for a device never scanned);
  green on 3.2.3, stock and fork. Open: one WRSol 2.1 set to 6 … 16 with its scan answer; the
  WRSol 2.40 at `fc`. The installation reports of the integration and the bridge
  (`report_core.py`, target `wrsol`) aim WRSol reads at `15` only: change for the clients;
- timing and noise faults (late answers, dropped symbols, lost arbitration); the WTC-A 03.15 `ff`
  on ebusd's own read is not reproduced: the bench answers the recorded request, the device's
  answer to ebusd's request is not on record.

*Two third-party profiles added (2026-12-17, local branch):* `wtc45a-1200-fs` (a WTC 45-A, automat
12.00, with a room unit) and `wtc32-0424-two-fs-em` (a WTC 32, automat 04.24, two room units, a
WCM-EM), built from records already in `evidence/`
([record](../evidence/bench-third-party-installations.md)). Both pass on 3.2.3, stock and fork.
Seen on the way, not definition defects: the bench asks for the status holder once, so a profile
must broadcast every 20 s (30 s made a false "held by nothing"); a boiler is scanned only when
something addresses `08` (the room units of the WTC 32 do, every 10 min); `75.w.fs2` loads from
`70`'s `07 04` broadcast without a device answering at `75`. A search of the web for more
installations the same day ([record](../evidence/third-party-search-2026-12-17.md)) found no new
identification answer of a boiler, so no further profile; it found a WTC-60 with a fourth room-unit
pair `17` / `1c` and modules `51`–`53`, which no file covers (for the cascade work). Outreach list
for the owner in `out/outreach/` (not versioned).

### Simulator for the vendor service tool (2026-12-18, first session done; on `main` since 2026-12-19)

`scripts/toolsim.py` ([doc](vendor-tool-simulator.md)): a closed eBUS loop the vendor tool
connects to, with the devices of a bench profile. Each device has a register and memory state,
seeded from `evidence/fixtures.toml`; writes change it. The log gives every telegram with the
screen marker the operator types. No serial capture was needed: the tool's TCP connection type,
"Mobile", connects to `cocopc:63154` ([record](../evidence/vendor-software-analysis.md), "The
connection types"). The simulator is a TCP server only: it opens no serial port, binds one
address of the Mac and accepts the tool's PC only. Tested with a scripted client only
(`tests/test_toolsim.py`). Next, on a second Windows PC without an eBUS adapter (the owner installs
the tool there from his copy and adds a `cocopc` line to its hosts file; the simulator runs on the
Mac, reached over Tailscale): the first session. It should check the
handshake and the simulator's reply as the adapter (`--trace`), then run the bus scan, one window
per device, and one history tab. Its log becomes a record under `evidence/`. The tool
offers "Mobile" only at an access level above 3 (the owner's). First session, 2026-12-18
([record](../evidence/vendor-tool-simulator-2026-12-18.md)): handshake, scan, boiler parameters,
fault history and room units worked. Fixed since: cyclic telegrams (`--tree`) for the windows the
tool fills without asking, and the EEPROM check byte behind the Manufacturer tab's "CRC-Error!".
Re-tested the same day: both work (the cyclic telegrams yield to the tool; KA-WST fills from
them). Answers the tool asks for that no message defines come from `bench/toolsim-readings.toml`,
each from a record. The Statistic counters stay empty on the real bus too: the tool's code has
no gate there; the fields are lost inside it. Owner's decision (2026-12-18): a behaviour of
this build of the tool, like the boiler process values; the tab is closed. Write buttons of a room-unit
window, on the simulator only ([record](../evidence/vendor-tool-writes-room-unit.md)): `09 03`
plain register writes, same registers and bytes as ebusd's `50 23`; three behaviours of the
tool that no writer of ours may copy (it writes fields it could not read, resets a date shown as
"--", refuses a whole tab for one field out of range). Batches of steps now run without a round
trip per step: step markers (`--step-port`) and a report per step (`scripts/toolsim_report.py`).
Batch 1 (19 steps): programs 2 and 3 and the second room unit's window written and set back,
same format; Standby still refused with 381 loaded. Batches 2–4: Standby passes on both room units once
the window reads its room temperatures (the refusal was a state of the tool's window); History
works on the corrected simulator; the "Sim FS" development entries and the Standby check read in
the code. Batch 5 (2026-12-18): every window read only, the
registers the tool asks for and no record holds listed per device. Any bench profile now runs
in the simulator on recorded bytes only (`--unknown-mem silent`, `toolsim_report.py
--coverage`); one read-only batch per profile ran on 2026-12-18 (WTC-OB, WTC 25-A with WRSol,
WTC 32, WTC 45-A): the tool has no device file for the WTC-OB and sends it nothing; it will not
open the WRSol (manufacturer byte `10`); for the WTC automats it only polls 12 RAM bytes
(`50 00`), and for the room units it asks registers no record holds. Those reads are the ones to ask
contributors for, listed per device type in the evidence. Batch 5's steps 45 and 46 (manager
Error history, first room unit History) were not run. Write tests prepared 2026-12-19, none run
([vendor-tool-write-tests.md](vendor-tool-write-tests.md)): a connection proof at the start of
every batch, then W1–W5 (room unit, manager, module, selectors), each approved on its own; W6
(boiler, `50 01` memory writes) waits for a recorded read of the generation-5 end-user block.
Findings of the comparison with our writes:
[vendor-tool-write-comparison.md](../evidence/vendor-tool-write-comparison.md). Simulator work otherwise stopped 2026-12-18 on the owner's word; the simulator stays up with its
state saved. Open: the value 14 ("as the remote station") of the type of operation, seen in the
tool's list only. Next: compare, in the tool's Terminal, an opening
boiler window on the simulator and on the real interface (the owner's side, read only).

### Device recognition of the vendor tool against ebusd's file choice (2026-12-18, study, no definition)

How the tool's scan finds and tells devices apart, read in its code
([record](../evidence/vendor-tool-bus-scan.md)): `07 04` only, sixteen addresses in a fixed
order, and a type, configuration and hardware byte that ebusd drops (every Weishaupt device is
`w` to ebusd). Seeds, each waiting for a contributor or the owner's decision:
- Files without `SW`/`HW` (`15.w.ka`, `35.w.fs1`, `75.w.fs2`, `f5.w.fs3`, `50.w.em1` …
  `57.w.em8`) load for FS 1.x room units, remote controls (26xx, modules 32xx), the heat-pump
  room unit (8002) and a solar module at `15`, which the tool reads otherwise. Decide whether to
  key them by software.
- `08.w.ga315.SW0315`: the tool uses one table for every 03.xx on hardware 03.01 (`HW0301` would
  follow it, once a 03.06 owner confirms the reads).
- `08.w.ob.HW5103`: the tool separates software 04 from 05 (and ships no table for 05).
- WTC-GB software other than 11.04, the boiler's own controller at `f6` (`wwst`), room units
  #4–#8, the oil WTO, WCM first generation, WTC-A 04.24 on board 00, WCM-SOL: no file.
- The tool writes register 40 of a remote control at `35` by itself (2-minute timer, on by
  default) when it reads 80 or less: to tell owners who connect the tool with a remote control.

### WCM-COM gateway (2026-12-17, study, no definition)

The vendor's network gateway, studied for replacing it and for running beside it ([record](../evidence/wcm-com.md), [design](design-wcm-com.md)). Replacement gaps: the operating-mode write (`12 01` read only; the WCM-COM's path is observed on a third-party WTC-60, ours needs the operator's write test of the 4-byte form), room units #4–#8, WCM-SOL. Coexistence: a WCM-COM at master `ff` collides with our `ff` writes; its writes are invisible to ebusd and HA stays stale up to the hourly settings poll. Next, for the client sessions on the owner's word: bridge detection of foreign masters and refresh after a foreign write, an integration repair; captures from an owner with a WCM-COM for a bench profile.

### Needs the owner

- **`HcMode` (`50 14`) master part read one byte off: corrected on a local fork branch, not
  released** (2026-12-18, [record](../evidence/hcmode-layout.md)). Fork branch `hcmode-layout`
  on `weishaupt` `620132f` (3.4.0), one commit `5f91c28`: byte 1 ignored, `SupplyHCSetTemp`
  bytes 2–3 whole degrees then 1/256 (`SIR` divisor 256), `RoomTemp` byte 4 signed whole degrees
  (`SCH`), byte 6 ignored. Proof: the setpoints in our own telegrams equal the room units'
  `SupplyHCSetTemp` registers of the same snapshot (42.3, 43.0, 43.8, 19.4); a room unit without
  room temperature sends exactly -100; the report of a WTC 15-A in
  `aghulas/ebusd-configuration#3` and the WTC 45-A capture agree. Field names unchanged, CSV types
  of the two fields changed: the integration's comparison of field types marks `em*/HcMode` as
  "differs" when ebusd and the client's metadata are on different sides of the change, so the
  clients go out with it, as for 3.1.0. Version: 3.5.0 if the owner takes it as a minor (the
  3.1.0 precedent), 4.0.0 by the strict rule (the integration accepts `<4.0`). Integration and
  bench green. Open: byte 6 (`5a` = hot-water setpoint 45 on #3, one value, not compared with a
  register).
- **WRSol 2.0 registers: released as 3.4.0 on 2026-12-17** (owner's word « Oui, publie 3.4.0 »; labels accepted, fork `620132f`; bench 8 + 8 runs passed on the second full run, the first had one fork run miss the scan of `18` on `two-wtc-gb-manager-two-em`, passed 3 of 3 alone; download: shasum OK, `--checkconfig` 1 382 messages). Prepared as: fork branch
  `wrsol-20` on `weishaupt` `aba714e` (3.3.0), two commits: `tem/15..sol.SW2522` again, without
  `Id`, with seven `09 00` reads (buffer tank top / bottom, collector, collector maximum, partial
  and total yield, solar pump hours), each compared with the display of ThomasPietrzak's WRSol
  2.0 (#8, 2026-12-17; [record](../evidence/sol-identification.md), "Registers"); then the
  metadata: device `solar` (circuit `sol`), one menu, seven entries, labels proposed, accepted on
  release. Workbench: `OWN_FILES` defaults back to `tem/15..sol.*` (check, release),
  and `metadata.py`, `i18n-keys.py`, `fixtures.py` now count the own files as the lot's; 7
  fixtures; bench `wtc25a-0315-wrsol` loads the file at `15` with its 7 reads. 1382 messages.
  Collector power and pump speed not placed (panel 0.0 kW, 1 %): a read with the pump running
  would. **Owner:** accept the labels, then push, fast-forward `weishaupt`, tag and release.
  Clients: a new device type `solar` (shown generically by a client that does not know it).

- **3.2.3 prepared locally 2026-12-17 (owner's word « Oui, lance »), not pushed:** fork branch
  `defs-ga315-slot` on `weishaupt` `71db04e` (3.2.2), one commit: `SupplyMinTemp` (P30) and
  `OutsideTempCorrection` (P20) of `08.w.ga315.SW0315` send the slot alone (`@ext(0x1e)`,
  `@ext(0x14)`), the comment of `slotr` says so. Up to 3.2.2 they sent `01` and the slot, the
  `01` being the length byte of the source telegram; a second WTC 25-A answered that request
  with `06 30 ff 49 0b 00 00` (`-` / −1) and the slot alone with 8 and 0, its panel values
  (aghulas/weishaupt-ebus#8, [record](../evidence/wtc25a-sw0315-third-party-reads.md), section 8).
  Confirmed on that boiler with the published 3.2.3 the same day: ebusd reads P30 8 and P20 0,
  its panel values (record, section 9).
  Fixtures corrected (`1e` / `14`) and two added from that boiler; `scripts/fixtures.py check`
  now compares the whole request a message sends (`QQ ZZ PB SB NN` data) with a request written
  out on the line of its record (32 readings have one; 3.2.2 fails for the two slot reads).
  Metadata unchanged but for version and commit; no client has to change. `release.sh 3.2.3`:
  unit tests ok, ALL CHECKS PASSED, 1211 messages in each archive (stock ebusd 26.1
  `--checkconfig`, no error), scan check on the English archive ok (8 runs, both builds),
  fixtures 1189; `sha256sums-3.2.3.txt` `a28d8929…`. **Owner:** push, fast-forward `weishaupt`
  to `defs-ga315-slot`, tag and release 3.2.3.
- **3.2.3 released 2026-12-17 (owner's word "Oui, publie"), Latest:** [weishaupt-3.2.3](https://github.com/aghulas/ebusd-configuration/releases/tag/weishaupt-3.2.3), fork `weishaupt` `31e37f5` (ga315 P30/P20 send the slot alone); downloaded assets match their sums (`sha256sums-3.2.3.txt` `a28d8929…`), 1211 messages (4 conditional) in stock ebusd 26.1 for each archive. Clients bundle it in add-on 0.4.1 and integration 2.3.1 (write-guard fix).
- **3.2.2 released 2026-12-17 (owner's word "Oui, publie"), Latest:** [weishaupt-3.2.2](https://github.com/aghulas/ebusd-configuration/releases/tag/weishaupt-3.2.2), fork `weishaupt` `71db04e` (the WRSol file `tem/15..sol.SW2522` dropped); downloaded assets match their sums (`sha256sums-3.2.2.txt` `d36b8e1b…`), 1211 messages (4 conditional) in stock ebusd 26.1 for each archive. No client has to change. The paragraph below records how it was prepared.
- **3.2.2 prepared locally 2026-12-17 (owner's word « Oui, lance-la »), not pushed:** fork
  branch `defs-wrsol-id` on `weishaupt` `5d8fbfd`, one commit dropping `tem/15..sol.SW2522`. The
  file held only the identification read (`07 04`), which ebusd adds itself for every scanned
  address, so ebusd refused it after every scan ("duplicate ID", third-party log on
  aghulas/weishaupt-ebus#8 with 3.1.0, reproduced with stock ebusd 26.1 on 3.2.1,
  [record](../evidence/sol-identification.md)); `--checkconfig` and the scan check did not load
  `tem/` in scan mode. `scripts/scancheck.py` now loads every own file with its own scan answer
  and refuses a `07 04` read in a per-address file; `OWN_FILES` defaults to none; no `tem/` in
  the archives. 1211 messages, as in 3.2.1 (`--checkconfig` read the file but its `Id` never
  added to the count). After the scan of a WRSol ebusd now logs "list files in tem ERR: element
  not found", as for any device without a file (the notice says so). No client has to change. **Owner:** push, fast-forward `weishaupt`, tag and release 3.2.2. *Open:* a WRSol file
  returns with its first register read against the display (commands in the record); set the
  `OWN_FILES` default of `scripts/check.sh` and `scripts/release.sh` back to `tem/15..sol.*` with
  it, or the file is neither checked nor shipped.
- **3.2.1 released 2026-12-17 (owner's word "Oui, publie"), Latest:** [weishaupt-3.2.1](https://github.com/aghulas/ebusd-configuration/releases/tag/weishaupt-3.2.1), fork `weishaupt` `5d8fbfd` (`a44f7db` DeCoupleMinTemp 8.0–78.0, `5d8fbfd` WTC-GB `Inputs` / `Outputs`); downloaded assets match their sums, 1211 messages (4 conditional) in stock ebusd 26.1 for each archive. No client must change; clients pick it up when they vendor 3.2.x (add-on first or together).
- **3.2.1 integrated locally 2026-12-17 (owner's word: « on peut préparer 3.2.1 maintenant avec
  tout ce qu'on a de disponible à inclure »), not pushed, waiting for the owner's word to
  publish:** fork branch `next-321` on `weishaupt` `20f931d`, two commits, one topic each:
  `a44f7db` `DeCoupleMinTemp` 8.0 to 78.0 (from `defs-decouplemin` `53ed144`: range from the
  manual, 83258404 p. 91, factory 8.0; the old 0 to 50 was an operator's table enforced by the
  definition only; the operator's `50 23` write of 50.5 from `ff` was taken, held 30 s, read back
  and restored to 8.0 on 2026-12-16, [record](../evidence/decouple-min-range.md)), then `5d8fbfd`
  WTC-GB `Inputs` / `Outputs` on `bc1` and `bc2` (from `defs-gb-io-bits` `e941095`: one-item reads
  `7b 01 27`, RAM `0x27`, and `77 01 2b`, RAM `0x2b`, kind diagnostic, not polled by default;
  named: air pressure switch, flame, gas valves bits 0 / 2 / 3, ignition, MFA1; the rest `ukn…`,
  not shown, the "heat request" pair `0x27` bits 4 / 5 too, since bit 4 follows MFA1;
  [record](../evidence/automat-statistics-inventory.md), section 6; labels accepted 2026-12-17,
  « Oui, accepte les libellés », [terms](../evidence/terms.md)). No other fork branch had a topic
  ready. Fixtures of the bits compose the status byte with the tool's data bytes (labelled in the
  record); a first read through ebusd after deployment would give captured one-item answers.
  Open: `0x2b` bits 5–7, `0x27` bits 0, 2, 3, 4, 5, 7, which valve bit is which; `0x5e` (i30)
  left out (a ready one-message follow-up if wanted). **Clients:** none has to change; the
  integration and the add-on pick up the new range and the two on-demand messages only when they
  vendor 3.2.1, the add-on first or both together (an integration on 3.2.1 over 3.2.0 definitions
  raises its "definitions mismatch" repair for the four new messages, and offers `DeCoupleMinTemp`
  values above 50 that the add-on's guard still refuses). To publish: fast-forward `weishaupt` to `next-321`, then the release.
- **3.2.0 released 2026-12-16 (owner's word "Oui, publie"), Latest:** [weishaupt-3.2.0](https://github.com/aghulas/ebusd-configuration/releases/tag/weishaupt-3.2.0), fork `weishaupt` `20f931d` (`a31b9b7` pressure rename, `20f931d` proposal B); downloaded assets match their sums, 1207 messages (4 conditional) in stock ebusd 26.1 for each archive. Clients to follow: integration vendoring 3.2.0 with the `renamed_from` migration of the WTC-OB entities, add-on with definitions 3.2.0 (both together, see below).
- **3.2.0 integrated locally 2026-12-16 (owner's word: "accepte les noms et regroupe en 3.2.0"),
  not pushed, waiting for the owner's word to publish:** fork branch `next-320` on `weishaupt`
  `bb6ddee`, two commits, one topic each: the WTC-OB pressures renamed (from `defs-pressure-rename`
  `89e528d`: `ob/SensorValues` field `systempressure` → `waterpressure`, `ob/SystemPressureMin` →
  `ob/WaterPressureMin`, `renamed_from` on both, labels and comments unchanged, so that ebusd's stock
  Home Assistant discovery stops announcing them as temperatures in bar; report on
  `aghulas/weishaupt-ebus#2`, [record](../evidence/ha-discovery-pressure-names.md)), then proposal B
  of the status broadcast (from `defs-propb-status` `7b7e115`, below). Workbench: new check
  `scripts/hassio-classes.py` in step 5 of `scripts/check.sh` (stock rules of ebusd 26.1),
  `scripts/scancheck.py` with and without a manager, one changelog entry with the migration table,
  notice. Names accepted by the owner ([terms](../evidence/terms.md), "WTC-OB pressures renamed").
  **Version:** a renamed name is breaking (`docs/companion-contract.md`) and would ask for 4.0.0;
  the owner chose a minor version, 3.2.0, because only third-party users of stock ebusd MQTT or
  TCP are affected (the stock discovery refused both values, so no stock Home Assistant entity
  exists to migrate; the integration moves its entities by `renamed_from`). The bridge reads
  metadata up to, not including, 4.0.0, so 3.2.0 stays in its range. `DeCoupleMinTemp`
  (`defs-decouplemin`) is not in 3.2.0: its range waits for an operator write test.
  **Order:** land `next-320` on `weishaupt` before the check reaches the workbench `main`, or every
  fork branch without the rename fails step 5. **Clients:** ha-weishaupt names a message to the
  bridge by its former name only below definitions 3.0 (`_bridge_name`); with integration metadata
  3.2.0 and a bridge still on 3.1.x metadata, `ob/WaterPressureMin` is unknown to the bridge: ship
  add-on and integration for 3.2.0 together, as for 3.1.
- **Installation report out, 2026-12-17 (owner's word):** integration `ha-weishaupt`
  [v2.2.0](https://github.com/aghulas/ha-weishaupt/releases/tag/v2.2.0) (`5bc3fac`), bridge `weishaupt2mqtt`
  [v0.3.0](https://github.com/aghulas/weishaupt2mqtt/releases/tag/v0.3.0) (`44b73b8`), add-on 0.3.0 on
  `aghulas/ha-addons` `weishaupt` (`419a272`: bridge 0.3.0, definitions 3.1.2 unchanged), the issue form
  `.github/ISSUE_TEMPLATE/installation-report.yml` here (#10) with the label `installation report`. One button in the
  companion collects what a problem report needs: scan, versions, comparison with the definitions, diagnostics, and a
  fixed list of read requests with raw bytes next to decoded values; a notification links to a new issue with the
  form. Owner's word: the add-on option `report_raw_reads` (internal ebusd with `--enablehex`) stays off by default,
  so the report reads only through definitions; the download link stays open to any logged-in Home Assistant user.
  Not run on a real bus yet.
- **3.1.2 released 2026-12-16 (owner's word), Latest:** [weishaupt-3.1.2](https://github.com/aghulas/ebusd-configuration/releases/tag/weishaupt-3.1.2), fork `weishaupt` `bb6ddee` (i22 `ob/PumpLoad`, after 3.1.1 `ob/SensorValues`); downloaded assets match their sums, 1206 messages in stock ebusd 26.1. Clients: add-on 0.2.2 and integration 2.1.1 to vendor 3.1.2.
- **3.1.0 released 2026-12-16 (owner's word):** [weishaupt-3.1.0](https://github.com/aghulas/ebusd-configuration/releases/tag/weishaupt-3.1.0),
  `weishaupt` fast-forwarded to `next-310` `5b90073`, tag `weishaupt-3.1.0`; the downloaded assets
  match `sha256sums-3.1.0.txt` and each archive loads 1204 messages in stock `john30/ebusd:v26.1`.
  Next: ha-weishaupt 2.1.0 and bridge / add-on 0.2.1, then the announcements by the contact sessions.
  Fork branch
  `next-310` on `next-300` (`e3ee4bb`): the topics weekday, WRSol, byte 6, the two WTC-A files,
  then `defs31-decouple` after the owner's write test passed (2026-12-16), plus `GasAStatus` byte 6 as
  `StorageTemp` and the corrected comment of `PowerRequestTaken`. Workbench branch
  `integrate-310`: the five workbench topics merged, one record for the second WTC 25-A
  ([wtc25a-sw0315-third-party-reads.md](../evidence/wtc25a-sw0315-third-party-reads.md)), the
  WTC-A status fixtures decoded only under `ga12` / `ga315`, notice and changelog for the clients
  (ha-weishaupt 2.1.0, bridge / add-on 0.2.1). The WTC-A labels and the 3.1 comment
  strings were accepted by the owner on 2026-12-16 ([terms](../evidence/terms.md), "Gas boilers of
  the WTC-A series and other 3.1.0 strings"; German and Dutch without a native reader).
- **Status broadcast from `f1` under a system manager: option A done in the 3.1.0 candidate,
  owner's word 2026-12-16** ([record](../evidence/status-broadcast-owner.md)). After a scan,
  ebusd refused `ka/Status` (same key as `ob/Status`, `ga12/Status`, `ga315/Status`) and stopped
  reading `15.w.ka` at line 9 when a WTC-OB or a WTC-A 12.00 / 03.15 sits at `08` under a manager:
  4 of 51 messages, a defect present for the WTC-OB since 2.4.0. Fork commit on `next-310`:
  `ka/Status` moved last in `15.w.ka`, unchanged; only it is left out there. New check:
  `scripts/scancheck.py`, run by `scripts/check.sh` (local mode), loads every combination of lot
  files as after a scan. Contract: "Whether a device is there" and "Who decodes the status
  broadcast from `f1`" in `docs/companion-contract.md`.
- **Status broadcast from `f1`, proposal B: done on fork branch `defs-propb-status` (`7b7e115`
  on `weishaupt` `bb6ddee`), integrated in the 3.2.0 candidate `next-320`**
  ([record](../evidence/status-broadcast-owner.md), section "Proposal B"). An ebusd condition
  cannot test an absent scan answer (no negation; a condition on an address that never answered
  is false), so the boilers' `Status` cannot be switched off under a manager. Instead
  `ka/Status` moves from `15.w.ka` to `broadcast.csv` (read before any scan file) with
  `[id_15_mf=80]`, and the `Status` of `ob`, `ga12`, `ga315` gets `[id_08_mf=80]` (always true
  where the file loads; it keeps both messages in either load order). Stock ebusd 26.1: under a
  manager `ka/Status` decodes next to WTC-GB, WTC-OB and both WTC-A, without one the boiler's
  `Status` or `KaStatus`; no file cut, also with the manager's file loaded first. Client impact:
  none for ha-weishaupt and the bridge (they read `-c ka`); ebusd prints the circuit `Ka`.
  Workbench: `scancheck.py` (with and without manager, decode check, no known refusal),
  `fixtures.py` (applies the conditions in its `--scanconfig=off` runs), `metadata.py` (reads
  condition prefixes and the `ka` row of the broadcast file). To do on the owner's word: land
  `next-320` on `weishaupt`, release 3.2.0.
- **Boiler status byte 6: `storagetemp`, half degrees, for 3.1.0 (owner's choice 2026-12-16;
  in the 3.1.0 candidate `next-310`, with `GasAStatus` of the WTC-A files too)** ([record](../evidence/boiler-status-byte6.md)).
  Boilers with a working flue gas sensor send `ff` there on five series, firing included; the one
  display match is "Calorifer 48.0" for `60`. `fluegastemp` removed from `KaStatus`,
  `ka/Boiler1Status`, `ka/Boiler2Status`, `ka/Status`, `ob/Status`, no `renamed_from`. Bridge and
  companion: the key `storagetemp` replaces `fluegastemp` in those status payloads; the old "flue
  gas" entity is retired, not reused. Open: which sensor (B10 / B11), a firing broadcast on
  `aghulas/weishaupt-ebus#8`.
- **Raw read probe of 2026-12-16: done, proposals for the owner.** Through the VPN tunnel the
  stock ebusd failed to send (7 of 8 requests); on site, a stock eBUSd add-on polling 34 read
  definitions read them all with 1 error in 74 (bridge stopped about six minutes; the add-on
  uninstalled after) ([record](../evidence/raw-probe-2026-12-16.md)). `SystemWeekday` (`21 01`)
  on `fs1`, read only, owner's word: fork branch `defs31-weekday` (`11e3e21`, on `next-300`
  `e3ee4bb`, local, not pushed), with fixtures on workbench branch `defs31-weekday`;
  `integrate.sh` passes. In the 3.1.0 candidate `next-310`. Proposals left:
  read-only circuit settings on
  `em2` (pump speed max / min, building, reduced operation, adaptation, room influence, screed
  drying), each after a display comparison; `35` answers `09 02` as `50 22`, nothing to define,
  a fact for the reply to ebusd#1814. Raw reads here go through an on-site add-on, never the
  tunnel.

- **Second WTC-OB, public repository (compared 2026-12-15, read only; owner's word needed to ask
  its author anything).** `B-o-r-i-s-M/Weishaupt-WTC-OB-ebusd-Home-Assistant` (MIT, commit
  `8285317`) describes a WTC-OB 18-B with a WCM-FS 327.30 and a WCM-COM
  ([record](../evidence/wtc-ob-18b-public-repository.md), third-party data). Its six WCM-COM
  IDs reproduce the check byte (writes with the `5d 01 00 00` tail, to master `30`); 9 of its 26
  boiler IDs are messages of `08.w.ob.HW5103` and all 9 room-unit IDs of `35.w.fs1`, none with an
  answer; its one answer (`94 1d 0c` → `f0 00`, 24.0 °C, register `0x0c1d`) is unknown to stock
  ebusd 26.1 with 2.5.1. No scan answer, so the file it would load is not known; no fixture.
  Proposals ranked in the record: scan answers first, then raw answers of the `ob` IDs, then
  `0x0c1d` and the other candidate registers.

- **Gas WTC 45-A, public repository (compared 2026-12-15, read only; owner's decision on the
  proposals).** `jdanion/Weishaupt-WTC-ebusd-Home-Assistant`, branch `variante-gaz` (MIT, commit
  `31315c8`): three hours of passive capture and three `50 00` dumps of a WTC 45-A, automat
  software 12.00, single boiler with a WCM-FS
  ([record](../evidence/wtc45a-third-party-data.md), third-party data). With 2.5.1 and stock
  ebusd 26.1, `KaStatus`, `Datetime` and `PowerDemand` decode to values the source confirms
  (fixtures added); `HcMode` is refused (room temperature about −100, below the field's range;
  `50` never answers); a scan loads upstream's `08..hc.csv` for this boiler, no file of ours.
  Parameters P31, P32, P34, P37, P41, P42 sit at EEPROM `0x17`–`0x20`, with a check byte at
  `0x3c` by the WTC-GB rule; only the WTC 25-A fragment of layout fits. Proposals ranked in the
  record: a read-only `08.w.<circuit>.SW1200` file, gas names of byte 3 and phase 8, the range of
  `HcMode` `roomtemp` (in 3.0.1, see the 3.0.0 item). The log holds no `50 22`, so the claim that `08` ignores it stays the
  source's.

- **Heating curve: the jump between slopes 9.5 and 10 (optional, owner).** The curve is in
  3.0.1 (see the 3.0.0 item). To settle `jump_slope_9_5_to_10`, the owner may set unit 1's
  slope (Radiator60, the only one whose range reaches 9.5) to 9.5 then 10 and leave each an
  hour; compare with the jump of about 7 K that the chart shows ([`heating-curve.md`](../evidence/heating-curve.md)).

- **Definitions 3.0.2 prepared (2026-12-16, owner's request; local, not pushed, nothing
  published).** Two compatible topics on the fork's `next-300` above `3a560bf` (tag
  `weishaupt-3.0.1` unmoved, `weishaupt` unchanged): `4b56c69` (metadata: `roomtemp` of
  `HcMode` takes `absent_below = -50.0`) and `e3ee4bb` (comments of `OperatingPhase` and
  `CircPump` of the boiler status `Status`, so of `KaStatus`, `ka/Boiler1Status` and
  `ka/Boiler2Status`, for the WTC-A series, in four languages). Workbench: the new
  optional key `absent_below` (`scripts/metadata.py`, schema, contract "Fields",
  `tests/test_absent_below.py`), records `em-hcmode` (with the survey of other fields: only
  `roomtemp` has evidence, `fs1`–`fs3` `RoomTemp` is a candidate), `broadcast-kastatus`,
  `wtc45a-third-party-data`, `terms`; changelog "3.0.2 (draft, not released)" and the notice.
  The two comments accepted by the owner on 2026-12-16 with the cautious wording (phase range of
  the manual only, WTC 15-A to 32-A; no "exactly" for `CircPump`). **Owner:** push workbench
  `main` and `next-300`, fast-forward `weishaupt`, tag and release 3.0.2. The integration 2.0.0 and the
  bridge 0.2.0 ignore the new key (they read fields with `get`); next releases of each may read
  it in place of the integration's own -50 and map it to `null` on MQTT as for `absent`.
- **3.1, WRSol (branch `defs31-wrsol` on the fork, prepared 2026-12-16, not pushed):**
  `tem/15..sol.SW2522` with the identification read only; `tem/` in the archives
  (`scripts/release.sh`) and in the checks (`OWN_FILES` of `scripts/check.sh`: format,
  `--checkconfig`); scan selection checked by injecting both known answers on stock ebusd 26.1
  ([record](../evidence/sol-identification.md)). *Open:* the registers (two third-party lists,
  addresses shifted by 6 / 12, none read against a display: one read of the buffer top both
  ways settles it, the commands are in the record); translations (`i18n-keys.py` and
  `metadata.py` look at the lot folder only, so the file's comment stays English in the fr / de /
  nl archives and the file has no metadata entry); fixtures for `tem/`. The owner accepted
  shipping the identification-only file in 3.1: in the candidate `next-310`.
- **3.1, boiler files of the WTC-A series (2026-12-16, prepared on the fork branch
  `defs31-automats`, local, not pushed; in the 3.1.0 candidate `next-310`).** Two read-only files,
  one device of a new type `gas_boiler_a` (schema copy and contract updated):
  `08.w.ga12.SW1200` (WTC 15-A to 45-A, software 12.00; proposal 1 of
  [wtc45a-third-party-data.md](../evidence/wtc45a-third-party-data.md)): `Status` and
  `InstallerParameters` (`ef 92 17`: P31, P32, P41, P42); `08.w.ga315.SW0315` (WTC 15-A / 25-A,
  software 03.15, [wtc25a-sw0315-third-party-reads.md](../evidence/wtc25a-sw0315-third-party-reads.md)):
  `Status`, `InstallerParameters` (`df b2 1b`: P42, P43), `SupplyMinTemp` (P30) and
  `OutsideTempCorrection` (P20) through the display slots `50 03`. Both `Status` share
  `GasAStatus` (phase names of 83053005 p. 41, `BurnerRunning` = bit `40` of byte 3). Scan
  selection checked offline; `scripts/integrate.sh` green (1 201 messages), unit tests green.
  **Open:** a request and answer of `ef 92 17` on a 12.00 automat (asked of the 45-A's owner; no fixture yet), the scale
  of P37, P34 (a four-bit field ebusd types cannot carry), a second automat 12.00; the ten other
  bytes of the 0315 block and the reads of the second 25-A without `-n`
  (`aghulas/weishaupt-ebus#8`); byte 3 bit `02` (clear on the second 25-A, so the 3.0.2 comment
  of `PowerRequestTaken` "on in every telegram" on these boilers is contradicted); byte 6 (the
  half-degree topic). Labels (device, menus, phases, fields) accepted by the owner 2026-12-16. **Owner:**
  the new device type for clients (integration 2.1.0, bridge); the circuit names `ga12` /
  `ga315`; the move of the `f1` broadcast from `KaStatus` to `ga12` / `ga315` `Status` on
  those boilers (clients); credit: ThomasPietrzak added and turbolooser's line extended in both
  Contributors sections, jdanion / B-o-r-i-s-M wait for their consent.
- **3.0.2 published 2026-12-16 (owner's word), Latest:** fork `next-300` and `weishaupt` at
  `e3ee4bb`, tags `weishaupt-3.0.2` on `e3ee4bb` (fork) and `3a1ce4b` (workbench), seven assets
  verified on the download. `absent_below` on `HcMode` `roomtemp`; WTC-A comments of the boiler
  status (wording accepted by the owner). Clients unchanged (they ignore the key); the add-on
  stays on 3.0.1. *Next for the clients:* the integration reads `absent_below` instead of its
  constant, the bridge maps a value below it to `null`.
- **Integration 2.6.0 out, 2026-12-19 (owner's word):** `ha-weishaupt` v2.6.0 (`bca8659`), definitions 3.9.0
  vendored (holiday years as settings, `HistorySelector`, the frost limit's `off`, WRSol collector power and pump
  speed) and the panel's Data logger tab (Home Assistant's history, no bus traffic; fast sampling and the missing
  graph channels are the next steps).
- **Clients of 3.1.2 out, 2026-12-16 (owner's word):** add-on 0.2.2 on `aghulas/ha-addons` `weishaupt`
  (`29a5537`: definitions 3.1.2, bridge 0.2.1 unchanged), integration `ha-weishaupt` v2.1.1 (`c6c02de`,
  definitions 3.1.2 vendored: `ob/SensorValues`, `ob/PumpLoad`, pressure device class for bar and mbar).
- **Clients of 3.1 out, 2026-12-16 (owner's word):** bridge `weishaupt2mqtt` v0.2.1 (`312310a`),
  add-on 0.2.1 on `aghulas/ha-addons` `weishaupt` (`431820c`, definitions 3.1.0), integration
  `ha-weishaupt` v2.1.0 (`aa66509`: definitions 3.1.0 vendored, storage tank temperature, gas boiler
  WTC-A, `absent_below`, Read now through the bridge, heating-curve limits, presence and status-owner
  rules of the contract). Not run on a bus with 3.1 yet.
- **3.x out, 2026-12-16 (owner's word): 3.0.1 Latest, `weishaupt` fast-forwarded to `3a560bf`;
  bridge `weishaupt2mqtt` v0.2.0 (`f1bdd68`), add-on 0.2.0 on `aghulas/ha-addons` `weishaupt`
  (`467df0f`), integration `ha-weishaupt` v2.0.0 (`4c9feb4`).** Deferred by the owner: a refresh behind
  'Read now' in MQTT mode showing the bridge's `not_refreshed`.
- **Definitions 3.0.1 published 2026-12-16, not Latest (owner's word).** Fork `next-300` pushed
  to `3a560bf` (German and Dutch labels, heating curves, `HcMode` roomtemp without range), annotated
  tags `weishaupt-3.0.1` on `3a560bf` (fork) and `13abf90` (workbench), GitHub release with the
  seven assets (checksums verified on the download), `--latest=false`: 2.5.1 stays Latest and
  `weishaupt` stays at `3fea758`. The notice names the clients that read 3.x (integration 2.0.0,
  bridge 0.2.0). *Next:* the bridge 0.2.0 and the integration 2.0.0 take the final assets; when the
  integration is released, `gh release edit weishaupt-3.0.1 --latest` and fast-forward `weishaupt`
  to `next-300` (no rebuild). Open: a `roomtemp` below -50 means none sent (metadata threshold).
- **Definitions 3.0.0: pre-release published, final waits for the clients (owner's decision;
  prepared 2026-12-15).** *Pre-release `weishaupt-3.0.0` published 2026-12-15 on the owner's word,
  for the owner of the WTC-OB to check `ob/Status`:* branch `next-300` pushed to the fork (new
  branch, `weishaupt` left at 2.5.1), annotated tags `weishaupt-3.0.0` on `1544db1` (fork) and on
  the workbench, GitHub pre-release with the seven assets (checksums verified on the download;
  Latest stays 2.5.1); the notice carries a pre-release banner (stay on 2.5.1 with the integration
  and the bridge). Not announced on `aghulas/weishaupt-ebus#2`
  (owner, 2026-12-15: too many messages there; a draft is in `out/`). Next: the clients (companion
  `ha-weishaupt` 2.0, bridge 3.x), then a final 3.0.x as Latest with `weishaupt` fast-forwarded. Five breaking changes, all on `next-300`
  above `weishaupt-2.5.1` (`3fea758`, rebased 2026-12-15): `ControlVariation` as a value list (`59b4c3f`),
  `ob/Status` of the WTC-OB (`f1e3003`), the holiday years renamed `HolidayStartYear` /
  `HolidayEndYear` and the field `third` of `HolidayStart` / `HolidayEnd` renamed `year`, with
  `renamed_from` in the metadata (`bc8fe4d`). The workbench carries their fixtures (the twelve
  `ControlVariation` names of `390c2b2` and the 26 WTC-OB readings of `5c6f902` re-applied),
  the changelog draft and the notice. Added on the owner's word of 2026-12-15 (names accepted,
  `terms.md`): the status broadcast under a system manager decoded as `ka/Status` (`6f4cee5`,
  record `kastatus-manager-fields`), with `boilerdemand`, `dhwload`, `decoupletemp`,
  `heatdemandtemp` in place of `flame`, `dhwpump`, `supplytemp`, `supplysettemp`; the fixtures
  harness got the block key `without` for it. The fifth, the boiler status bits `fan` and
  `burnerstatus` named `powerrequested` and `powerrequesttaken` (`1544db1`, `renamed_from` in
  `[fields.status]`; `ka/Status` takes the same names), after the read of the fan speed over one
  start and one stop of boiler 2 on 2026-12-15 (record `boiler-status-demand-bits`); names
  accepted by the owner the same day (`terms.md`).
  - **Before 3.0.0 is published, the clients need releases that accept 3.x** (not changed from
    here, as 2.0 was handled):
    - *MQTT bridge `weishaupt2mqtt` (and its add-on):* accept definitions and metadata 3.x;
      write `ControlVariation` by name (`ConstantFlow`, `Outside`, `OutsideAndRoom`, `Room`)
      and offer the four names, not 0 to 3; publish `ob/Status` on a WTC-OB (fault and phase
      topics where it maps `KaStatus` today); follow `renamed_from` of messages and fields for
      its own topics and retained state (`fs*/HolidayStartYear`, `fs*/HolidayEndYear`, and the
      two status bits `powerrequested`, `powerrequesttaken`); its descriptor and watch lists use the new names.
      Under a manager, publish `ka/Status` where it maps `broadcast/KaStatus` today, with the
      four new field names (and the two status bits by their new names); `renamed_from` cannot say this (`KaStatus` still exists for a
      boiler without a manager), so the bridge maps it itself.
    - *Home Assistant companion `ha-weishaupt`:* accept 3.x; a select entity for
      `ControlVariation` with the four value labels instead of a number; entities for
      `ob/Status` on a WTC-OB (phase, flame, solenoid valves, cutoff, heating release, diverter
      on heating / hot water) and none from `KaStatus` there; under a manager, entities from
      `ka/Status` instead of `KaStatus`, moving the four renamed fields (`flame` →
      `boilerdemand`, `dhwpump` → `dhwload`, `supplytemp` → `decoupletemp`, `supplysettemp` →
      `heatdemandtemp`) by its own mapping, as no `renamed_from` covers them; migrate entity ids of the renamed
      messages and fields through `renamed_from` (unique id and entity id of
      `HolidayStartThird` / `HolidayEndThird`, `burnerstatus` / `fan`), so history and
      automations keep working.
    - *Add-on bundling:* the definitions 3.0.0 go into the add-on only with a bridge that
      accepts them.
  - The pre-release is out (above) but not announced to the owner of the WTC-OB; `ob/Status`
    rests on his 26 posted telegrams until he reports on it.
  - Dry build on 2026-12-15 of all five: `scripts/release.sh 3.0.0` into `out/release/`
    (local, not the final 3.0.0).
  - Release blockers of the final besides the clients: replace the pre-release banner of the
    notice by the first versions of the integration and of the bridge that read 3.x.
  - **German and Dutch labels for the final (owner's decision of 2026-12-15; local, not
    pushed).** So that companion 2.0.0 can show the installation in German and Dutch, every
    label of the metadata has `de` and `nl` (473 label texts): `next-300` `3cf1785` (German),
    `0c23e51` (Dutch), above `1544db1`; the tag `weishaupt-3.0.0` stays on `1544db1`. The
    sidecar declares its label languages (`languages`) and gives each further language its own
    status, `[status.languages]`, published as `status.languages` (workbench `68ace4e`:
    `metadata.py`, schema, tests; contract in `docs/companion-contract.md`). Terms from the
    German and Dutch manuals (OB-de 83314001 read for the first time), recorded in
    `evidence/terms.md`, "German and Dutch labels of the metadata": German 352 vendor / 121
    provisional, Dutch 345 / 128. Both `proposed`: the owner reads neither. Proposed version of
    the final: **3.0.1** (the tag 3.0.0 exists); changelog draft under "3.0.1 (draft)".
    **Open:** a German- and a Dutch-speaking reviewer (the author of `aghulas/ebusd-configuration#2`
    reviewed Dutch WTC-OB strings before; credited by public GitHub account only); the reviewer
    list is in `terms.md` ("Choices a reviewer should check first"). A consumer validating
    against an old copy of the schema rejects `status.languages` (note left for the companion
    and bridge sessions).
  - **Heating curve of the room units for the final (owner's decision of 2026-12-15; local, not
    pushed).** Record [`heating-curve.md`](../evidence/heating-curve.md): flow = room + c0 +
    slope·(a·x + b·x² + c·x³), x = room − `OutsideMixedTemp`, empirical, fitted to 87 bus pairs
    of the three room units (residual within 0.17 K) and to the vendor chart. Proposed for a
    3.1; the owner moved it into 3.0.1, since 3.0.1 already needs a new schema copy, so that
    companion 2.0.0 draws the curve. `next-300` `a24c7bf` (`curve_formulas`, `curves` for
    `fs1`–`fs3`, above `0c23e51`); workbench `1f91953` (`metadata.py`, schema,
    `tests/test_curves.py`), `ec283c0` (contract "Curves", changelog, notice). Two ranges:
    established on the bus (slopes 19–21) and chart only (2.5–22.5); nine `not_established`
    ids. A validator with a schema copy older than 3.0.1 rejects `curve_formulas` and `curves`.
  - **`HcMode` room temperature without range for the final (owner's decision of 2026-12-16;
    local, not pushed).** A room unit that sends no room temperature puts about −100
    (`b3 9c` … `4d 9c`) into `roomtemp`, and ebusd refused the whole exchange: the WTC 45-A log
    (1 080 telegrams) and one forum exchange of a WTC-32A. `RoomTemp` takes the type `otemp2` of
    `OutsideTemp`, as in 0.5.0 ([record](../evidence/em-hcmode.md), addition of 2026-12-16); no
    name, type or ID change. `next-300` `3a560bf` (above `a24c7bf`). Third-party evidence only,
    accepted by the owner on it; the case was not seen on the test site (ebusd log checked
    read-only on 2026-12-16: no `HcMode` refused for range, room temperatures 24.0, 24.6 and
    24.3 °C). **Open:** the integration should treat a `roomtemp` below −50 as "none sent";
    `absent` cannot say it (one exact value, these vary), so the metadata is unchanged for now.
  - Left with the former names on purpose (dated records and design notes of their day):
    `on-site-displays-2026-11-29.md`, `composite-reads.md`, `register-candidates.csv`,
    `docs/ebusd-extension-spec.md`, `docs/design-register-layer.md`,
    `docs/next-service-tool-session.md`; `holiday-dates.md` and `terms.md` carry a rename note.

- **WTC-OB additions asked on `aghulas/weishaupt-ebus#2` (2026-12-15, decided by the owner the
  same day; local, not pushed).** Labels all accepted ([terms.md](../evidence/terms.md), section
  of 2026-12-15). **In 2.5.0** (`weishaupt`, `d39922e` and `d4b0089` above `62494b2`): nine
  `50 22` registers of the oil boiler, read only (i11, i12, i13, i31, i33, i34, register 466,
  register 1, P31; decoded values from the reporter, no raw answer, no fixture), and two labels
  (phase 7 "Control release (burner in operation)", `flamelosses` "Flame losses"). **`ob/Status`
  waits for 3.0.0**, together with releases of the integration and of the bridge that read it:
  it empties `KaStatus`, and any own sourceless `50 0a` definition, on a WTC-OB. It is the top
  commit of the local `next-300` (`006273d`, above `3193da8` `ControlVariation`; `f1e3003` and `59b4c3f` since the rebase onto 2.5.1); its 26
  fixtures are the two blocks of workbench commit `5c6f902`, taken out for 2.5.0 and to be
  re-applied with it (done on 2026-12-15 for 3.0.0); the record keeps the analysis and the offline check. 2.5.0 released
  2026-12-15. *2.5.1 prepared (2026-12-15, local, not pushed):* the reporter's raw answers of
  the nine registers (18:39 UTC) are fixtures, all nine decode to the reported values; `PumpStatus` says
  it is the boiler's only pump (`weishaupt` `3fea758`, comment only; wording proposed in
  `terms.md`). Built from the workbench branch `release-2.5.1` (based on `790a579`, the 2.5.0
  state, since `main` carries 3.0.0 fixtures), `scripts/integrate.sh` green, archives in that
  worktree's `out/release`. **Owner:** accept the wording, then push `weishaupt` and release
  2.5.1; rebase `next-300` onto `3fea758`. Still open: register 1 with a fault pending.
- *Done (2026-11-24):* **Functional MQTT bridge (`weishaupt2mqtt`).** Architecture deployed on site
  to make MQTT the single default interface for all operations (replacing raw ebusd TCP):
  `aghulas/weishaupt2mqtt` created, tested with unit tests and live reversible write tests, and
  deployed as Home Assistant add-on `09e0ce7c_weishaupt2mqtt` v0.1.2. Legacy `09e0ce7c_ebusd` uninstalled.
  Option B level separation applied: level 1 user writes on `weishaupt/<circuit>/set`, level 2
  installer writes on `weishaupt/<circuit>/installer/set` with confirmation, minimal program diffs
  on `weishaupt/<circuit>/program/<id>/set`. `ha-weishaupt` consumes MQTT directly since `v1.4.0`
  (2026-11-25); the add-on is at `v0.1.3`.
- *Done (2026-11-23):* **Writes with a stock ebusd.** The two remaining end-to-end checks ran on
  site (operator present, vendor service tool disconnected, no `ff` telegram in the prior 15 min)
  with the stock `ebusd 26.1.26.1` (no `-weishaupt` build) and the 1.3.0 definitions: room unit
  `fs1` (`HolidayStartDay`, source `ff`), heating module `em2` (`SupplyMinTemp`, source `31`;
  `RoomFrostProtectionTemp`, source `ff`) — all three TAKEN, restored, the controller accepting a
  placeholder/unchecked CRC byte (`evidence/write-methods.md`, section 2026-11-23). With the
  earlier system-manager `15` result, **all non-boiler controllers** (`ka`, `em1`–`em3`,
  `fs1`–`fs3`) can be written end to end by a stock `ebusd 26.1` without `john30/ebusd#1825`; the
  fork build is needed only for `@fills` composite-read distribution. The decision in
  `docs/test-stock-ebusd-writes.md` is carried out: notice wording updated
  (`docs/release-readme.md`, `README.md`); the `ha-weishaupt` write guard relaxed as an opt-in
  **Allow writes on a stock ebusd** (PR #4, released `v1.3.0` on the owner's word, 2026-11-23); the
  upstream write topics prepared to cut without `#1825`/`#8` (`docs/upstream-topics.md`), held until
  the maintainer responds.
- *Done (2026-11-22):* **Clock automation** verified on site (`weishaupt_clock_sync` triggers only
  every 30 min, no HA start trigger; preserves outside temperature from `f1fe070009`).
- **GitHub support request**: text ready in `out/github-support-request.md` to purge pre-rewrite
  commits on the four repositories.
- **ebusd extensions (option 2 of `docs/design-register-layer.md`): unified 3-register carriers landed.**
  `docs/ebusd-extension-spec.md`, approved 2026-11-20: computed checksum bytes (attribute `crc`,
  `[WCRC]` kept as alias), message IDs longer than 7 bytes (feature C), composite reads (field
  attribute `fills`, feature B). *Published (2026-11-21, owner's word):* ebusd
  `v26.1-weishaupt.2`, the prod add-on bumped, and the TypeSpec library `v0.31.0-weishaupt.2`
  (`@fills` + message attributes). *Unified on `weishaupt` (2026-11-22):* rather than maintaining a
  separate 4-register extension variant (`src/main-ext.tsp`, 9-byte IDs rejected by stock ebusd),
  the single unified `src/main.tsp` tree carries all eight proven 3-register composite-read
  carriers (7-byte IDs, `@crc(0x5c, ...)` + `@fills`): `HolidayStart` and `HolidayEnd` on `fs1`,
  `fs2`, `fs3`, and `InfoTemperatures` on `bc1`, `bc2`. `scripts/check.sh` verifies that the single
  compiled CSV tree loads cleanly on both `v26.1-weishaupt.1` (stock 7-byte ID limit → 1 081
  messages) and `v26.1-weishaupt.2` (extension build → 1 081 messages), and `scripts/release.sh`
  produces a single pair of archives (EN and FR).
- *Done (2026-11-20):* `0.6.0` and `ha-weishaupt` v0.10.0 run on the test installation: nine files
  loaded, no repair, the same number of entities, `LegionellaStartTime` read `08:30`, `DHWExcessTemp`
  10.0, `MixerPump` of `em2` `on`. v0.10.0 is Latest since.
- *Done (2026-11-20):* provisional strings and labels (item 2 of Road to 1.0): none left; the
  notice of 0.6.1 no longer carries the line.
- *Done (2026-11-20):* old lot branches and `backup/*` deleted locally and on the fork, merged
  companion branches and `service-tool` deleted; commits kept in a verified bundle under
  `out/branch-backup-2026-11-20/` (not versioned). Kept: `weishaupt-pr`, `maint-0.1`.

### Needs the maintainer

- **Home Assistant forum topic** posted by the owner on 2026-11-20 (category Share your Projects ›
  Custom Integrations, without screenshots), awaiting the forum's review.
- **Replies posted 2026-11-20** (owner's word): john30/ebusd#167 (the generic checksum proposal,
  following the owner's comments of March) and john30/ebusd-configuration#461 (the maintainer's
  "integrate weishaupt": what exists, #717, coordination with #616, call for testers).
- **Discussion john30/ebusd#1835** (opened 2026-11-20, owner's word): the protocol in short, what is
  published, and the three proposals of `docs/ebusd-extension-spec.md` (computed checksum bytes,
  composite reads, IDs longer than 7 bytes), with four questions to the maintainer and a call for
  testers. Answers there may change the spec before the ebusd code is reviewed.
- Review of #717, #1825, #8.
- Clarification on Wolf device scan identification (asked in #717) and `de.yaml` expectations.

### Deferred to 1.x (next vendor service tool pass — checklist in `docs/next-service-tool-session.md`)

- *Done 2026-11-22 (see "Deferred", item D):* boiler heating-specialist parameters landed
  (`4dac6af`); the remaining single-source survey candidates closed for a display-only pass;
  participant `00` / `05` identified (the vendor's bus interface).
- Which copy (`fs` vs `em`) the regulation uses (`copy-in-use`). *Resolved 2026-11-23: both
  copies are independent stores; the +1.0 °C supply-setpoint test confirmed the regulation loop
  calculates exclusively from the room unit (`fs`) copy (`evidence/settings-writes.md`).*

## Conventions

- **Trunk and integration.** Work goes directly on `weishaupt` in `repos/ebusd-configuration`
  (one topic per commit, rebased on `upstream/master`). `scripts/integrate.sh` checks out
  `weishaupt` in a clean worktree (`out/integration`), verifies it is rebased on
  `upstream/master`, installs dependencies and runs `scripts/check.sh` with `METADATA=required`.
- **Check.** `scripts/check.sh` runs 7 steps: commit hygiene (identity, no tool mention, no site
  data), file types, `tsp format --check`, `tsp compile`, `ebusd --checkconfig` in Docker (with
  SHA-256 verified binary), translations (`scripts/i18n-keys.py`), and metadata + fixtures
  (`scripts/metadata.py`, `scripts/fixtures.py`). Run `python3 -m unittest discover -s tests -v`
  after editing workbench scripts or schemas.
- **File names.** `ZZ.w.<circuit>.tsp`: slave address, scan identification (`W`), circuit. Imports
  in `src/main.tsp` are kept sorted by hand (`npm run maintsp` rewrites unrelated lines).
- **Circuit names.** A circuit name says the device, never only its function (`wrsol`, future
  `wcmsol`).
- **Translations.** Every English comment added or changed needs its key in `src/fr.yaml`,
  `src/de.yaml` and `src/nl.yaml` (patterned entries regenerated via `scripts/i18n-patterns.py ...
  fr|de|nl`; terms recorded in `evidence/terms.md`, German and Dutch with their own source and
  status). Step 6 fails on a
  missing key. In `de.yaml`, upstream's file, keys are only added, at the end.
- **Metadata & schemas.** `metadata/weishaupt.toml` lives on `weishaupt`; generated JSON assets
  are validated against `schemas/metadata.schema.json` (schema 1) and
  `schemas/fixtures.schema.json` (schema 2) by `scripts/validate-schema.py` during
  `scripts/release.sh`.
- **Fixtures.** `evidence/fixtures.toml` transcribes telegrams already recorded in `evidence/*.md`
  and is decoded by the real `ebusd` binary (`--inject=stop`).
- **Versions.** Up to 0.6.0, breaking changes bumped the second number. Names, types and the
  metadata structure are frozen since 0.6.0: a breaking change now needs a new first number.
  Renames carry `renamed_from` in metadata.
- **Notice table.** The table "What can be written" of `docs/release-readme.md` is the output of
  `scripts/settings-table.py` on the release's metadata, pasted between its two markers: run it
  again when a write is added, removed or its range changes.
- **Release.** `scripts/release.sh <version>` builds reproducible archives (`weishaupt-ebusd-config-<version>.tar.gz`, `-fr.tar.gz` and `-de.tar.gz`), `weishaupt-metadata-<version>.json`,
  `weishaupt-fixtures-<version>.json` and `sha256sums-<version>.txt` under `out/release/`. On the
  owner's word: push `weishaupt`, tag both `ebusd-configuration` and `weishaupt-ebus` as
  `weishaupt-<version>`, publish the release (a normal release from 0.6.1 on, not a
  pre-release), re-download and verify against official ebusd.
- **Writes use source `ff`.** Definitions never hardcode `@qq`; callers pass `-s ff` where
  required and never write while the vendor service tool is connected.
- **Commit identity & toolchain.** All repos use the account's GitHub noreply address; no mention
  of AI tools (rule 9). Node.js LTS major is pinned in `.nvmrc`.
