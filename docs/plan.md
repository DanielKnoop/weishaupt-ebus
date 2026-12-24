# Plan

State verified against the repositories on 2026-12-22 (release 4.0.0). When this file and a
repository disagree, the repository is right: correct this file. Release history is in
`CHANGELOG.md`.

Earlier milestones are archived in [plan-archive-2026-11.md](plan-archive-2026-11.md) and
[plan-archive-2026-12.md](plan-archive-2026-12.md).

## Current state

### Repositories and releases

| Repository | Branch / tag | Content |
|---|---|---|
| `aghulas/ebusd-configuration` | `weishaupt` (latest release `weishaupt-4.5.0`, 2026-12-24) | Unified `src/wolf/` + `tem/` definitions (`src/main.tsp`), `src/{fr,de,nl,pl,it}.yaml`, `metadata/weishaupt.toml`, library pin `v0.31.0-weishaupt.6`, ebusd access levels `install` / `NOT_YET_CONFIRMED` |
| `aghulas/ebus-typespec` | `weishaupt` (`v0.31.0-weishaupt.6`); `wcrc-decorator` `75c7d58` | `@crc`, `@wcrc`, `@fills`, `BI0_3`, `BI0_4`, `BI0_5`, `BI4_2`, `BI4_4`, `BI6_2` |
| `aghulas/ebusd` | `weishaupt` (`v26.1-weishaupt.3`); `crc` `492867d9` | Run-time `[WCRC]` register checksum + extension (`crc`, `fills`, IDs > 7 bytes) |
| `aghulas/weishaupt2mqtt` | `v0.6.1` (add-on `0.11.0`) | All-in-one MQTT bridge, definitions 4.4.0, `install` access level |
| `aghulas/ha-weishaupt` | `v2.10.0` | Home Assistant integration, definitions 4.4.0 in 6 languages |

### Open pull requests

| Pull request | Branch | Status |
|---|---|---|
| [john30/ebusd-configuration#717](https://github.com/john30/ebusd-configuration/pull/717) | `aghulas:weishaupt-pr` `4cd5a54` | Open, mergeable, no review yet |
| [john30/ebusd#1825](https://github.com/john30/ebusd/pull/1825) | `aghulas:crc` `492867d9` | Open, mergeable, no review yet |
| [john30/ebus-typespec#8](https://github.com/john30/ebus-typespec/pull/8) | `aghulas:wcrc-decorator` `75c7d58` | Open, mergeable, no review yet |

Also posted (2026-11): john30/ebusd#1814 (arbitration data point; a reply waits, see "Needs the
owner") and john30/ebusd-configuration#616 (coordination with another contributor converting
`J0EK3R/ebusd-configuration-weishaupt`).

Upstream topic branches (`upstream/<topic>`) are cut on demand from `weishaupt` when the maintainer
responds to #717; their prepared titles and bodies are in `docs/upstream-topics.md`.

## Library forks: maintenance (decided 2026-12-21, horizon 1)

The two library forks are `aghulas/ebusd` (`weishaupt`: upstream `master` `38db2d28` + 20 commits,
release `v26.1-weishaupt.2`) and `aghulas/ebus-typespec` (`weishaupt`: upstream `main` `cc6c7ff` +
12 commits, release `v0.31.0-weishaupt.6`). They are kept small, generic and rebased; upstream
work on them waits for the maintainer (`out/contacts/john30.md`, not versioned).

- **Rebase rule.** When upstream publishes a release (ebusd `vNN.N`, a library version on npm) or
  `master` / `main` moves, the fork's `weishaupt` is rebased within about a week, keeping one topic
  per commit, and released as `v<upstream>-weishaupt.1` (ebusd) or `<upstream>-weishaupt.1`
  (library). Before the release: the unit tests of the fork's workflow, `scripts/check.sh` with the
  new build or pin, and `BENCH=full scripts/integrate.sh`. Then the add-ons (`ebusd/` and
  `weishaupt2mqtt/` of `aghulas/ha-addons`: `EBUSD_RELEASE`) or the pin of `ebusd-configuration`,
  and a definitions patch release only if the CSV changes. The watch reports upstream commits; a
  rebase, a push and a release each need the owner's word (rule 8).
- **Library releases are normal releases.** The definitions pin a release asset by URL
  (`package.json` of `ebusd-configuration`), so a library build that a definitions release uses is
  published as a normal GitHub release, not a pre-release. `v0.31.0-weishaupt.4`, used by 4.0.0,
  is to be switched to a normal release (asset and URL unchanged, no rebuild).
- **ebusd reports its build.** The static build copies the source without `.git`, so `git describe`
  fell back to the build date: `v26.1-weishaupt.2` reports `26.1.p20261120`. The workflow now passes
  the tag as `GIT_REVISION` (`v26.1-weishaupt.3` reports `26.1.weishaupt.3`, a manual run
  `26.1.g<commit>`) and the build fails if the binary does not report it (fork branch
  `weishaupt-revision`, local). The bridge and the integration only show this string.
- **`[WCRC]` stays.** 4.0.0 emits both the `crc` column (700 lines) and the `[WCRC]` comment marker
  (691 lines). Step 3 of `ebusd-extension-spec.md` §6.3 (stop emitting the marker) is not taken: the
  bridge and the integration find the writable register messages by the marker in the comment
  (`writes.py`, `programs.py`, `WCRC_MARKER`). Dropping it would first need both clients to
  recognise these messages another way (the `crc` attribute, if ebusd's answers carry it).

## Open

### Three messages by DanielKnoop: WCM-FB room sensor correction, WRSol 2.40 power and error words (2026-12-24, in 4.4.0)

`fs1/RoomSensorCorrection` is public; its scale rests on the vendor tool's list
([wcm-fb-sw9634-2026-12-23.md](../evidence/wcm-fb-sw9634-2026-12-23.md)). Open: whether a WCM-FS uses the
register (one step on its display, one read). `wrsol/ErrorBits` (h443) is a
hypothesis on software 2422 ([sol-identification.md](../evidence/sol-identification.md)); open: an error word
beside a fault shown. The collector power (h442) was confirmed the same day from its owner's yield counters:
`CollectorPowerRaw` is `CollectorPower` from 4.5.0 (with 4.5.0, the integration's tests that
name it change). Open there: a few raw values above 65500, and a display reading. Owner's
ruling, same day: a contributor's reported answer counts as the answer on record when it gives the
bytes ([hypotheses.md](hypotheses.md)).

### WTC-GB: thirteen installer settings that share a byte (2026-12-24, in 4.3.0)

P14, P15, P23, P40, P49 and P51, read only, in two new messages, record
[bc-packed-parameters.md](../evidence/bc-packed-parameters.md). They need `BI0_5` and `BI4_4`: library
`v0.31.0-weishaupt.5`, published and pinned. The new labels were accepted by the owner on 2026-12-24. At the next release: the library version in `README.md`.
P17 was removed before any release: the tool shows a fixed 4 with a flue gas damper, whatever is stored.
From the same [run on the simulated bus](../evidence/bc-packed-parameters-simulator-2026-12-24.md), read only:
`InstallerParameters8` (P11, P20, P43, P71) and `InstallerParameters9` (P13, P16, P17), the second under a
condition on the flue gas damper read by the first. P47 is left out (manual range wider than the bits found).

- **Library:** `v0.31.0-weishaupt.6`, published and pinned: `BI6_2`, and two faults of a condition on a
  message of the same file (field name in mixed case, never true; circuit not named, so that the second boiler
  tested the damper of the first). Both faults are in
  upstream's library too: candidate for a small pull request.
- **Cost of the condition:** ebusd polls the tested message, about one request every 6 s for the whole bus.
- **Requests:** all four answered on both boilers on 2026-12-24, with the bytes expected.
- **Labels:** nine new ones accepted by the owner on 2026-12-24 (`evidence/terms.md`).

### WTC 15-A with automat 03.06: eight more parameters by their owner (2026-12-23, in 4.3.0)

[Pull request 4](https://github.com/aghulas/ebusd-configuration/pull/4) of DanielKnoop, his three commits
landed under his name with the messages translated (`docs/outside-commits.txt`), record
[wtc15a-sw0306-third-party-reads.md](../evidence/wtc15a-sw0306-third-party-reads.md), section 3b. The
places of P41, P51 and P52 in the two messages move (names do not): accepted by the owner on
2026-12-24 as an exception to the frozen structure, with the label "Hot water and outside sensor".
To ask the reporter: the bytes behind P32.

### WTC 15-A with automat 12.00: first reads of the `ga12` hypotheses (2026-12-23, in 4.3.0)

[weishaupt-ebus#17](https://github.com/aghulas/weishaupt-ebus/issues/17), record
[wtc15a-sw1200-third-party-reads.md](../evidence/wtc15a-sw1200-third-party-reads.md). RobinSkoge agreed
on 2026-12-23 to the reads being added and credited. The comment and label of `BurnerRunning` now say
"for heating"; h044 to h055 stay hypotheses, now reported to answer. Open, announced by the reporter:

- raw bytes (`Status` and the `50 00` reads), one `grab` output per state: hot water, heating, burner
  off, and a burner pause with demand; `AutomatStandby` in each; the flue gas temperature and the H1 / H2
  settings on the panel. They settle the promotion of hypotheses and the name of `BurnerRunning`
  (byte 3 bit `40` of `GasAStatus`, a published field: a rename touches 12.00 and 03.15, the metadata,
  fixtures, translations and clients, and needs a new first number).

### Batch 6 of hypotheses: the register survey versioned and the cases it unblocks (2026-12-22, released in 4.1.0)

The answers of the register survey of 2026-11-19 were only in the ignored `out/`; they are now
under `evidence/register-survey/` (raw, with a README on single and grouped reads, checked for
rule 4) and cited from `evidence/register-survey-findings.md`. Owner-approved 2026-12-22 (the
three disputed items: 2585, 104 bit `0x40`, 65012). h420 to h435, 16 messages, 39 circuit
messages, plus five circuits added to h021, h022, h023 and h025; all read only at
`NOT_YET_CONFIRMED`, labels in six languages, comments in five.

| Id | Message | Register | Circuits | Read in the survey |
|---|---|---|---|---|
| h420 | `FlowDifferential` (P32) | 34 | bc1, bc2 | 4.0 K, single request |
| h421 | `ShortCycleLock` (P34) | 323 | bc1, bc2 | 0 min, single |
| h422 | `MaxDHWLoad` (P38) | 345 | bc1, bc2 | 100.0 %, single |
| h423 | `DHWSwitchDiff` (P602) | 320 | fs1–fs3, em2, em3 | -3.0 K, grouped |
| h424 | `FrostProtectionTemp` | 2560 | em2, em3 | 5.0 °C, grouped |
| h425 / h426 | `PumpSpeedMax` / `PumpSpeedMin` | 303 / 304 | em2, em3 | 100 % / 50 %, grouped |
| h427 | `MaxDHWChargingTime` (P604) | 384 | em2, em3 | 0, grouped |
| h428 | `CirculationTemp` | 1257 | em2, em3 | -100.0 (no sensor), grouped |
| h429 | `DHWTemp` | 14 | em2, em3 | -100.0 (no sensor), grouped |
| h430 | `InputH1Function` (module, P402) | 2661 | em2, em3 | 0, grouped |
| h431 | `ScreedDryingDay` | 2578 | em2, em3 | 0, grouped |
| h432 | `DHWSetpointEnable` | 2585 | fs1–fs3 | 0, grouped |
| h433 | `DHWCircuit` (bit `0x40` of 104 only) | 104 | fs1–fs3 | bit clear, grouped |
| h434 | `LegionellaStartTime` (P607) | 65012 | fs1–fs3 | 88 = 22:00, single at `75`/`f5`, grouped at `35` |
| h435 | `Presence` | 109 | fs1–fs3 | 0, grouped |

Owner, 2026-12-22: h435 kept (third-party trace of the vendor app as its only meaning source). Batch 6 waits for the vendor code pass, to ship with it as 4.1.0.

### Alternate paths at the level `service`: the oil automat's counter registers (2026-12-22, released in 4.1.0)

Owner's decision 2026-12-22: keep both paths to the oil automat's counters, the EEPROM reads
`OperatingStatistics1` / `2` (public, unchanged) and the counter registers, the latter hidden
behind a level. New rule ([hypotheses.md](hypotheses.md), "Alternate paths"; AGENTS.md rule
3): a proven, read-only second path to a public value carries the ebusd level `service` on every
line and names its twin in the sidecar (`alternate = { message, field, part }`). `service` is an
upstream name (Vaillant: service-technician reads and writes); here it has the narrower meaning.
The metadata file publishes such messages under a new top-level key `alternates`, never in
`messages`: bridge 0.5.2 and ha-weishaupt 2.7.0 compare and poll every message of `messages`
that is not a hypothesis, and would report one their ebusd does not list as missing; they ignore
the new key (neither validates against the schema). Checks: `scripts/hypotheses.py`
(`alternate_problems`), schema, unit tests.

First use, 4.1.0: `ob/BurnerStartsRemainder` (`8c 7c 0c`, i41), `BurnerStartsThousands`
(`d0 7d 0c`, i40), `BurnerHoursRemainder` (`34 7e 0c`, i43), `BurnerHoursThousands` (`68 7f 0c`,
i42), `OilConsumptionThousands` (`36 d0 0e`, i46), `OilConsumptionRemainder` (`6a d1 0e`, i47),
`BurnerServiceHours` (`0a bc 02`, i45, tens of hours), one register each, matched against the
panel on software 05.10 (`wtc-ob-18b-owner-reads`), seven fixtures. ebusd cannot add the two
registers of a counter: two messages, the thousands scaled by 1000.

Owner's ruling 2026-12-22, option (a): the pair reads in one telegram are hypotheses h436 to
h438 (batch 7, `ob/BurnerStartsPair`, `BurnerHoursPair`, `OilConsumptionPair`, level
`NOT_YET_CONFIRMED`), in the grouped `50 22` form (`50 22 05 <crc> <r1> <r2>`, the service the
automat answers, with the address list the WCM devices answered in the register survey); the
`09 02` form of four bytes is untested and not defined. Rule change: a record with `registers`
may lean on proven single reads of each register (`unread` with a list) instead of an answer on
record, and then needs no primary source; the oil pair cites the WCM-COM list, starts and hours
state they have none ([hypotheses.md](hypotheses.md), batch 7). Settled by one raw read of a
grouped request on a WTC-OB. Support for the form on WCM devices (not a boiler automat): the
room units answer grouped reads of three or four slot registers with the bytes of the single
reads ([room-units-programs.md](../evidence/room-units-programs.md), item 5), cited in the records.
**Confirmed on 2026-12-23** by such reads on a WTC-OB 18-B: alternate paths at the level `service`.

Owner's go 2026-12-22, second use (4.1.0): `ob/OperatingPhaseRegister` (`85 75 01`, register
`0x0175`, i10) and `ob/FlameSignal` (`94 51 00`, register `0x0051`, i32 = flame signal, manual
83314005 p. 46), twin the broadcast `Status` (fields `operatingphase`, `flame`): a passive twin
is now allowed, the register being the one pollable path; `ob/SupplyTempRegister` (`94 1d 0c`,
twin `SupplyTemp`, the same bytes seconds apart on the 18-B, one boiler only on record);
`bc1/` and `bc2/BurnerHoursRegister` (`de 2a 02`, register `0x022a`, i43, twin `Counters`
`burnerhours`: equal to the EEPROM bytes on `08`, consistent on `18`). Eleven fixtures.

Owner's decision 2026-12-22, third use (4.1.0): the rule takes a twin in another circuit
(`alternate = { circuit, message, field, part }`, circuit optional, message a template on the
pattern's groups, field optional for a whole message). Added: the system manager's hot-water and
circulation programs at `15`, `ka/DHWProgram…` and `ka/CircProgram…`, 42 read-only slots at
`service` (static check bytes, stock ebusd reads them), twins `em1/DHWProgram…` /
`em1/CircProgram…`, 42 fixtures from [modules-programs.md](../evidence/modules-programs.md).
Release notes of 4.1.0: name the level and `alternates` (consumers: nothing to do).

### Vendor-tool code pass (2026-12-22)

Catalogue re-marked against 4.0.0 ([vendor-tool-window-catalogue-2026-12-22.md](../evidence/vendor-tool-window-catalogue-2026-12-22.md)):
at this installation's addresses 1 048 fields, 743 defined (721 in 3.8.0), 38 hypotheses in 4.0.0, 9 more
in batch 6, 25 with a value on record but not defined, 142 with no answer (84 of them the system
manager's DHW and circulation programmes, 34 the boiler's Manufacturer tab). Write paths of every
window ([vendor-tool-write-paths.md](../evidence/vendor-tool-write-paths.md)): boiler writes are `50 01`
to the automat's master address. The tool's code knows no WCM-COM ([wcm-com.md](../evidence/wcm-com.md),
section "from the tool's code"). Next: the simulator campaign
[vendor-tool-simulator-campaign-2026-12.md](vendor-tool-simulator-campaign-2026-12.md) (about 70 min of
owner time, on the desktop simulator session), then a batch from the next candidates (done:
batch 8, below).

**Simulator session on the settings' coding, ran 2026-12-23**
([record](../evidence/vendor-tool-settings-coding-2026-12-23.md)): the tool showed and wrote 13 settings
as predicted (h002 to h005, h014 to h018, h424 to h426, h431; h002's list corrected: raw 10 is 1 K) and
showed ten display values as predicted. Not reached: h006, h007, h024, h423, h427, h428, h429, h430, h434,
h440, h441. Owner's decision, in [hypotheses.md](hypotheses.md): the tool is sufficient evidence for
the coding of a setting; real states stay to be read on an installation. Promotion batch: below.

**Simulator campaign, ran 2026-12-22** ([record](../evidence/vendor-tool-simulator-2026-12-22.md)): the
R5 Heating engineer tab builds on build `b`, but its Write is refused by the tool's P36 guard, which
reads two installer bytes (EEPROM `0x44`, `0x37`) as the manufacturer's fan speeds: our automats'
bytes are refused on a real bus too. Follow-ups C2b–C2d (P36 raised, then the A rows typed by
hand) were refused on A14 and then on A33, a row the tab does not show: C2 is closed, the Write
never sent a frame. Both R5 Clears are XRAM commands, sent four times, no
confirmation, no read. The three open write paths are closed (none writes). C9 skipped.
**Read-only window, ran 2026-12-23** ([record](../evidence/ebusd-test-session-2026-12-23.md)): 16 reads,
all answered. Checked against the record, none of the 94 registers the tool read was left, and of the
142 catalogue fields 10 registers and six memory items (the `15` programmes were already on record).
The room units hold none of the ten; the boilers' values are second paths or zero: no new definition.
**Batch 8** (2026-12-23, h439 to h441, [hypotheses.md](hypotheses.md)): 645, 83 and 100 at the modules `51` and
`52`. Register 14 at the room units reads 0.0 °C, not a tank temperature, and is left out.

**Confirmed 2026-12-23** from the displays of 2026-11-29: h025 (`CurrentStartOptimisation`) and h420
(`FlowDifferential`, P32), record [start-optimisation-and-p32.md](../evidence/start-optimisation-and-p32.md).
Still useful: P32 at a value other than 4, and 503 "Réel" beside a bus read (00:14 h seen 2026-12-23, not read).

**Promotion batch, 2026-12-23**: the 13 settings of the simulator session and `SwitchOnAdvance`
(2418) are public, read only. 12 hypotheses confirmed; h002 and h024 closed as refuted, their value list
or scale being wrong, the messages published with the corrected coding. Site record
[boiler-room-readings-2026-12-23.md](../evidence/boiler-room-readings-2026-12-23.md) (displays, output tests,
heating run). To read when heating resumes: 2702, 2600, 86 / 87 beside `HcMode`, 83, 100, 65008,
`20 0a` in normal running (`00 00` during this run), 1556 at a value other than 0.

**From recorded histories, 2026-12-24** ([record](../evidence/h1-demand-relays-and-outputs-history.md)):
H1 of `51` and `52` follows the demand relay of its circuit, nothing left to read there. MFA 2 has no
pump connected (no circulation loop), so h012 needs the relay (output test) or a `04` window beside 2702. MFA 1
drives the pump of the sludge separator (owner, 2026-12-24); optional on site: see it follow the output test.
645 (h439) stayed 0 through a spring of pump runs: not to be settled on this installation.

**Confirmed 2026-12-23** from the recorded history of spring 2026: h011 (`OutputMFA1State`), h013
(`OutputVAState`) and h023 (`ErrorStatus` of the room units); byte 2 of `05 07` and the phase of `50 0a`
during a fault documented in their comments. Record
[outputs-and-faults-history.md](../evidence/outputs-and-faults-history.md). Left open there: h012 (2702,
to read during a `04` window), h010 (2600) and `20 0a` of the modules.

**Mixer direction from the bus** (owner's idea, 2026-12-23). Settled the same day for the bits
`ValveOpening` / `ValveClosing` of `HcMode`, from about 3 800 recorded movements
([em-hcmode.md](../evidence/em-hcmode.md), addition of 2026-12-23). Left: h019 and h020 (registers
86 opening, 87 closing, modules `51` and `52`), whose reads on record all found 0. Once heating is
back, read 86 and 87 while `HcMode` of the same module shows an opening, then a closing (a movement
lasts about 60 to 80 s): 86 = 1 and 87 = 0 while opening, the reverse while closing, confirm both;
anything else refutes them. No temperature to follow. Movements are most likely at the start and
the end of heating; input H1 of `51` gives both for circuit 2, circuit 3 follows its program. Read
only, on the owner's word; the same window reads 83 and 100 (h440, h441).

Extended: h021 (65019) and h022 (12) to em2; h023 (register 1) to fs2; h025 (315) to fs1 and fs2.

Notes. Only the boilers' reads, 65019 at `51` and 65012 at `75`/`f5` are the message's own request;
every other record quotes the grouped request, the register's place in it and its two bytes.
109 rests on a third party's trace of the vendor's app only (no form of the tool has it), the
weakest source of the batch. 2578 and the module reads of 303, 304, 14 and 2560 are read at the
unit by the tool; the units answer no value and the modules answer. No fixture (a hypothesis has
none). Not in the batch (rulings stand): second paths to established messages, boiler registers
above 1023, 5105 / 5107, ga306 RAM, the 03.06 P-values, `ka` 271 / 277 / 2588. P607: the WCM-FS 2.0 manual
(83277504, 2012-10) gives 22:00 in the parameter's description (p. 92) and three factory tables; one
table (p. 39) prints 20:00, a misprint (checked 2026-12-22, record h434).

### Unused ebus-typespec decorators (2026-12-21, released in 4.0.0 with library `v0.31.0-weishaupt.4`)

Audit in [typespec-decorators.md](typespec-decorators.md). `@poll` set aside for now (owner,
2026-12-21); `@constValue`, `@chain`, `@readonly`, `@prefixName`, `@attr` not useful; no `@unit`
missing. Owner, 2026-12-21: « on finit les décorateurs ». Done, local:
- **`@Ebus.example`:** 454 examples from fixture readings only, on every Weishaupt file (fork
  `83ea9a3`, `f3a386f`), checked by `fixtures.py --examples` (check step 7); CSV unchanged.
- **`@condition`, adopted for 4.0.0:** the remote control's 120 `Fb` hypotheses per room unit in
  `35.w.fs1` / `75.w.fs2` on the condition hardware `0000`, the two `HW0000` files removed (fork
  `139993e`). Same for ebusd (stock and fork), the bridge (51 hypotheses listed on the test
  installation, unchanged) and the companion (both take the circuit of a loaded file); the
  scan-selection check tries each file with the hardware its conditions test, the bench asserts
  the 120 with `finds`. Texts that named the files rewritten (hypothesis notes, companion contract,
  schema, CHANGELOG, notice, evidence).
- **`BI0_3`:** library `v0.31.0-weishaupt.4`, pinned by the definitions (P51 as three bits).

### Holiday period of the unit for circuits 1 and 2 (2026-12-19, released in 4.0.0)

Found by the deployment session while writing a holiday period: `fs1` (`35`) and `fs2` (`75`)
keep **one** holiday period (the unit for circuits 1 and 2), `fs3` (`f5`) its own. A device
fact, not an addressing artefact: the add-on's ebusd log shows two writes `ff 35 50 23 …` read
at `75` 13 s later with no write to `75`, and a write to `75` moved `35`
([holiday-dates.md](../evidence/holiday-dates.md), "Correction (2026-12-19)";
[room-units-shared-store.md](../evidence/room-units-shared-store.md), section 7). Batch D of
2026-11-19 wrote unit by unit and could not see it.

- Fork (`dc8625c`): the six date
  messages of `fs2` carry `shared_with = "fs1/<same name>"` and no write conditions; the CSV
  write lines stay (a write at `75` is kept, in the same store), so the compiled CSV is unchanged
  (a source comment only).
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


### Vendor tool: per-window catalogue from its code (2026-12-18)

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
`docs/hypotheses.md`.


### Third WTC-OB owner: scan, i30 reads and register offer (2026-12-22)

B-o-r-i-s-M (WTC-OB 18-B, automat 05.10 / hardware 5103) answered issue 2 of his repository:
scan answers of `08`, `f6`, `35`, `0c`, a table of `28 0d 00` and `94 1d 0c` against i30 (both
follow it, no lag), a comparison of 4.0.0 with his CSV (nine boiler and nine room-unit registers
agree), and an offer of 17 more boiler registers under MIT. Workbench:
[wtc-ob-18b-owner-reads.md](../evidence/wtc-ob-18b-owner-reads.md), two `SupplyTemp` fixtures in
`fixtures.toml`. **No definition added** (rule 3: no answers or panel values for the offered
registers; flame, valves and phase duplicate bits of `Status`, the counters would be a second path to
`OperatingStatistics`, `94 1d 0c` duplicates `SupplyTemp`). Reply posted 2026-12-22 (comment 7945681484, owner's yes). Contributors entry added 2026-12-22 (`README.md`, `docs/release-readme.md`; ships with the next
release). Open:
his answers to the five panel-paired reads (answered 2026-12-22; the counter registers are
alternate paths at the level `service` since, see "Alternate paths" above);
owner's ruling 2026-12-22: the WCM-COM register list is a vendor source for a hypothesis, of kind `vendor-memory-map` (`docs/hypotheses.md`; no new kind, the metadata contract unchanged; an answer is still required); a bench profile for his installation only if he sends a full report (the scan lines are in the
record).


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


### Needs the owner (brought back from the archive, 2026-12-22)

Open items of [plan-archive-2026-12.md](plan-archive-2026-12.md) (A, its line numbers) and of rows
that left [discoveries.md](discoveries.md) with the 4.0.0 cleanup, checked against fork `weishaupt`
on 2026-12-22. Short entries; the detail stays where the link points.

- **EOSSCHFRE (`aghulas/weishaupt-ebus#9`), panel questions** (A 629,
  [report-issue-9.md](../evidence/report-issue-9.md), "Questions for the owner of the
  installation"). The 2026-12-22 report settled one: one WCM-FS keeps two circuits (`35` circuit 1,
  the boiler's own; `75` circuit 2, the mixed one, through module `51`). Still open: the info
  values i19 to i48 against the panel; fault 1 is now **W81** (no communication with room unit
  WCM-FS#1, new since 12-18), did anything touch the room unit then; which circuit's radiators heat
  the house, and does circuit 1 feed anything. For the companion: "Room unit 1 / 2" reads as two
  units on a one-WCM-FS bus (same record).
- **B-o-r-i-s-M**: told on issue 2 on 2026-12-22, after 4.1.0 (his reads behind its alternate paths
  and the 05.10 confirmation; Contributors entry extended). The grouped reads came
  on 2026-12-23: h436 to h438 confirmed, now alternate paths. Nothing left open there.
- **Credit consent: jdanion** (A 1055): asked on 2026-12-16 and again, alone, on 2026-12-23
  ([comment](https://github.com/jdanion/Weishaupt-WTC-ebusd-Home-Assistant/pull/1#issuecomment-7987302193)).
  Credited only on a yes; no further reminder. The data stay cited with the repository and its MIT
  notice ([wtc45a-third-party-data.md](../evidence/wtc45a-third-party-data.md)).
- **Reply to john30/ebusd#1814** (A 977): the fact for it, `35` answers `09 02` as `50 22`. The
  posts of 2026-11 (#1814 arbitration data point, ebusd-configuration#616 coordination) are under
  "Open pull requests".
- **`em2` read-only circuit settings** (A 973, raw probe of 2026-12-16): `ReducedOperation` is
  published; `Adaptation`, `RoomInfluenceP`, pump speeds and screed drying are public since
  2026-12-23 (coding from the vendor's tool). Building construction stays open.
- **`HcMode` byte 6** (A 817): the last byte of the room unit's part, not interpreted (`5a` = a
  hot-water setpoint 45 on `aghulas/ebusd-configuration#3`). A second one on 2026-12-23: `64` = 50
  beside the same byte as hot-water setpoint in the unit's heat demand, `ff` where the demand has
  `ff` ([record](../evidence/wtc60-sw1200-third-party-log.md)). A name waits for a
  major version: clients read `HcMode` by position, and it would move the fields of the answer.
- **`ob` status bits** (A 881): `0x2b` bits 5-7, `0x27` bits 0, 2, 3, 4, 5, 7, which valve bit is
  which. The i30 left out then is now an alternate path (`SupplyTempRegister`, 4.1.0).
- **Boiler status byte 6, `storagetemp`** (A 965): which sensor (B10 / B11); a firing broadcast on
  `aghulas/weishaupt-ebus#8` would settle it. A WTC-60 firing (2026-12-23) shows it is not the flue
  gas and follows the flow there, and its owner has a hydraulic separator: i39 (sensor B11) read
  beside byte 6 settles it. The same read compares h051 (`AutomatSeparatorByte`, `ga12`).
- **WTC-60 with three circuits** (`aghulas/weishaupt-ebus#18`, guido4096, scan and log of
  2026-12-23, [record](../evidence/wtc60-sw1200-third-party-log.md)): circuit 4 has no wall unit
  (owner, 2026-12-24); the second log shows the module at `1c` (version 372) with ten values we define, and the
  WCM-COM at `ff`. `1c.w.fs4`, circuit `fs4`, read only, is in 4.5.0
  (owner, 2026-12-24). Awaited: i39 beside byte 6. Credited in the Contributors sections, on their yes.
  4.5.0 published 2026-12-24; the contact session posts the reply on the issue.
- **WRSol** (A 782): a WRSol 2.1 set to address 6 ... 16 with its scan answer, and the WRSol 2.40 at
  `fc`; the clients' installation reports aim WRSol reads at `15` only. (The WRSol 2.0 registers
  of A 1029 are released since 3.4.0.)
- **Larger installations** (A 744): the files `53.w.em4` ... `57.w.em8` are released; still open,
  no file: boiler E (`f3` / `f8`), other automat software in a cascade, room units #5-#8; writes
  on `em4`-`em8` and `fs4`. `1c.w.fs4` (2026-12-24, in 4.5.0): read only, a room unit there not read.
- **Definition files by device family** (A 460): decided by the owner on 2026-12-23, nothing
  changes. The WCM-FB reads are conditional lines since 4.0.0; the write lines that a WCM-FB
  (`35`, `75`) and a module at `f5` load from the room-unit files stay as they are. Reopen when an
  owner of one of them comes forward ([file-layout-proposal.md](file-layout-proposal.md)).
- **German and Dutch reviewers** (A 1149): no call for reviewers for now (owner, 2026-12-23). The
  list stays ready in [terms.md](../evidence/terms.md), "Choices a reviewer should check first",
  if someone offers.
- **GitHub support request** (A 1221): sent on 2026-12-23 (owner's word), the four repositories in
  one ticket; the former commits still resolved that day. Waiting for the answer; do not accept
  re-creating a fork, it would close the open pull requests.

Closed on review, not brought back: the `roomtemp` below -50 question (A 1172: `absent_below`
from 3.0.2); the `KaStatus` comment under a system manager (discoveries 2026-12-01: in
`broadcast.tsp`); the companion's contract gaps (discoveries 2026-11-18: `pointer`, `below` /
`above`, `stored_only`); `53.w.em4` (discoveries 2026-12-16: released); the `50 03` probe
(discoveries 2026-11-27: NAK on 2026-12-01); the WTC 45-A file (discoveries 2026-12-15: `ga12`);
the module-box question of 2026-11-29 (it asked for the ebusd log of 18:44 to 18:46 that
evening; reopen it only if that log turns up).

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
  One exception (owner, 2026-12-24): fields added inside two messages of `ga306`, which move later fields.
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
