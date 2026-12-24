# Hypotheses from the earlier hand-written CSV files

Before this project the installation ran on hand-written ebusd CSV files (device files, two
register includes, memory includes, a template file and a small catalogue). They hold names and
value lists worked out from frames, from the vendor's symbol tables and from older notes, part
of which describe another installation (2017). This page compares them with the compiled
definitions `weishaupt-2.0.2` and with the records of the workbench, and turns every difference
into a hypothesis with the cheapest read-only test.

**Those files are hypotheses, not evidence.** No definition was changed. A line marked
"confirmed by existing data" below still needs a record under `evidence/` before anything enters
`weishaupt` (rule 3). Date: 2026-12-01.

Case of each difference: **E** already established here (record cited), **C** contradicted by
a record or by data here, **N** new. Check against data already in the workbench: *confirmed*,
*refuted*, *partly*, or *not testable with it*.

## At a glance

Most promising first. Details and counts are in the group tables.

| # | Hypothesis | Case | Existing data | Cheapest next step |
|---|---|---|---|---|
| 1 | The last byte of the boiler's installer-parameter block (EEPROM `0x51`) is a check byte over `0x1b`–`0x50`, computed by the rule of the old catalogue (section 3) | N | **confirmed**: 13 recorded blocks, 5 distinct contents, both boilers. Record: [bc-parameter-block-check-byte.md](../evidence/bc-parameter-block-check-byte.md) | none; a comment and a fixture check are proposed in the record |
| 2 | Bits `02` and `20` of the third status byte of `50 0a` (old names `BurnerStatus`, `Fan`, kept in the definitions) are not burner and fan: they follow the manager's demand | C | **names refuted**: both bits off for a whole telegram while the phase is 6 (165 times); they agree with the demand status in 99.9 % of 57 120 telegrams | none for the demand: record [boiler-status-demand-bits.md](../evidence/boiler-status-demand-bits.md); for the fan, `FanOperation` across one stop |
| 3 | Byte 2 of the manager's `05 07` (old `Action`, now `ukn2`) carries two commands in turn: `03` / `04` off / on for one consumer, `05` / `06` off / on for a second | N | **confirmed for `05` / `06`** (2026-12-23): heating of circuit 1, the manager's direct circuit, off / on, not of circuits 1 and 2; `04` is the circulation of the legionella protection: 600 s, the manager's own setting 583, weekly after the charge. Record: [outputs-and-faults-history.md](../evidence/outputs-and-faults-history.md) | `03` / `04`: output MFA 2 (2702) during a `04` window |
| 4 | Byte 9 of the manager's `05 07` is not a fuel type (old `Fueltype` list): when it is not `ff` it is a temperature in half degrees | C | **list refuted**; the value tracks boiler 1's flow (r = 0.96, mean 1.8 K below, 2 548 telegrams) | MQTT while a boiler fires: `ukn9` / 2 against `ka/PlateExchangerPrimaryTemp` and `ka/DeCoupleTemp` |
| 5 | From 11 upward the operating phase of `50 0a` is the number of the pending fault or warning (old list: 11 = F11 … 89 = W89) | N | **confirmed for 36 and 80** (2026-12-23): phase and error bit agree at each of 7 121 recorded phase changes, register 1 reads the same number. Record: [outputs-and-faults-history.md](../evidence/outputs-and-faults-history.md) | passive: other numbers |
| 6 | Status `66` / `ee` of the manager's `05 07` means primary / secondary boiler (old list) | C | **refuted**: the boiler asked first changed four times in eleven days, `55` / `66` stayed with boiler A and `00` / `ee` with boiler B | none; the pair belongs to the address |
| 7 | The room units send `50 09` (one byte, `03`) to `f1` (old `BootInfo`) | N | **frame confirmed**: once per ebusd session from `30` and `f0`, never from `70`; `docs/ebus-protocol.md` says "not seen" | bridge log: the times of `50 09` against restarts of ebusd and of the room units |
| 8 | `f1` broadcasts registers `76 00` and `78 00` with `09 03` to `fe` (old `B20Temp`, `B21Temp`: buffer top and bottom) | N | **frame confirmed** (about 8 400 each per session, value −100.0); meaning not testable: no buffer sensor | none here; an installation with a buffer |
| 9 | Register `09 01` is the room sensor correction, tenths of K (old `RoomSensorCorrectionTemp`) | N | **confirmed on a WCM-FB** (2026-12-24): −1.7 K, tenths as in the vendor tool's list. Record: [wcm-fb-sw9634-2026-12-23.md](../evidence/wcm-fb-sw9634-2026-12-23.md). Reads 0 on the manager and the three room units here | none needed for a WCM-FB; on a WCM-FS: one step on the display, one read |
| 10 | The boiler automats refuse a `50 00` read with a wrong check byte (old catalogue, measured in October) | N | one third-party indication (`second-installation-ebus2mqtt.md`, section 7), none here | one raw read with a wrong check byte, bridge stopped: the owner's decision (a malformed request to a safety device) |

What the comparison does **not** bring: `50 10` (`FsStatus`) with its two value lists is not on
this bus (section 1), and of 268 registers named in the old files 194 are defined and 63 of the
other 74 are already vendor candidates (section 4).

## Data used for the checks

- The ten-day telegram export of 2026-11-09 15:17 to 2026-11-19 15:37 (`05 07` and `50 0a`
  only, 440 531 telegrams; `out/`, not versioned).
- The `grab result all` dumps of the visits of 2026-11-29 and 2026-12-01 (every distinct
  telegram ebusd saw since its start, with a count; `out/`, not versioned).
- The parameter blocks of both boilers in
  [bc-installer-parameters.md](../evidence/bc-installer-parameters.md) and the eleven block
  snapshots of boiler 2 taken around the display changes of 2026-11-29
  ([on-site-displays-2026-11-29.md](../evidence/on-site-displays-2026-11-29.md), section 13).
- The register survey of 2026-11-19 / 20
  ([register-survey-findings.md](../evidence/register-survey-findings.md)) and
  [register-candidates.csv](../evidence/register-candidates.csv).

## 1. Passive frames

| Frame | Old file | Now | Case | Hypothesis, check, test |
|---|---|---|---|---|
| `50 10` room unit → module, 4 + 9 bytes (`FsStatus`: room temperature, program state, flow, outside, status) | module files, with `_8_ProgramState` and `_8_Opdataheat2` | not defined | **C** for this installation | The layout comes from a note of 2017 on another installation (a room unit `70` and a mixer module `51`). Not one `50 10` in any dump of 2026-11-29 / 12-01 nor in the three full ten-second extracts of 2026-11-18 / 19; here the same pairs exchange `50 14` every 10 s. Nothing to test on this bus. Its two value lists fall with it. |
| `50 14` room unit ↔ module (`HcMode`) | `5014.inc` | `HcMode` | E | Same fields at the same positions ([em-hcmode.md](../evidence/em-hcmode.md)). The old file declares an eighth bit in the answer's bit byte; the definitions stop at the seventh. No hypothesis. |
| `05 07` byte 1 (`Status`, `_8_Opdataheat1`: 00 off, 55 standby, 66 primary heating, bb heating, ee secondary heating) | boiler and room-unit files | `status`, no list; values in the comment | E for 55 / bb of a room unit and 66 / ee, 55 / 00 of the manager ([heat-demand.md](../evidence/heat-demand.md), [on-site-displays-2026-11-29.md](../evidence/on-site-displays-2026-11-29.md) section 5). **C** for "primary / secondary" | From 2026-11-09 to 11-19 the boiler asked alone was B, then A (from 11-10), B (11-12), A (11-14), B (11-17 / 18), the change-over interval being 50 h, while `10` → `03` carried only `55` / `66` (85 407) and `10` → `13` only `00` / `ee` (85 758). The pair is tied to the boiler address, not to its rank. Refuted. |
| `05 07` byte 2 (`Action`, `_8_Opdataaction`: 0 none, 1 / 2 boiler pump off / on, 3 / 4 "W" out / in, 5 / 6 "W2" out / in) | same | `ukn2` | N | To each boiler: `03` 42 657, `05` 25 336, `06` 17 384, `04` 30; a `03` (or `04`) alternates with a `05` (or `06`) from one telegram to the next, so two commands share the byte. `06` coincides with the room units `30` and `70` both in demand, `05` with both in standby (counts in the table above); 2 966 `05` have all three units in demand. `04` only on 2026-11-16 between 09:10 and 09:30, hot-water setpoint 50.0 in the telegram, modulation near 100 %. No relation to the burner bits or to the hot-water setpoint. Values 1 and 2 never seen. Test: MQTT, `ukn2` of `bc1/PowerDemand` against the pump bit of `em1/HcMode` (the manager's direct circuit) over a morning start and an evening stop; for `04`, the same against the manager's outputs during a hot-water load. |
| `05 07` bytes 5–6 (`SetPressure`, ignored) | same | `ukn5` | E | `00 80` (no value) in every telegram but a handful of garbled ones. Nothing to test. |
| `05 07` byte 9 (`Fueltype`, `_8_Fueltype`: 0 any, 1 oil, 2 gas) | same | `ukn9` | **C** | `ff` in 82 859 telegrams to boiler 1, otherwise `72` to `97`, only with status `66`: not 0, 1 or 2. Halved, it follows the flow temperature of boiler 1 in the last `50 0a` (r = 0.96, mean 1.8 K below, standard deviation 2.3 K) and the manager's own `supplytemp` (r = 0.94, 2.2 K above). Hypothesis: a temperature the manager measures or computes while it regulates (the primary side of the plate exchanger is the first candidate). Test: MQTT while firing, `ukn9` / 2 against `ka/PlateExchangerPrimaryTemp` and `ka/DeCoupleTemp`. |
| `05 04` boiler → manager (`WTCPower`: current, minimum, maximum load) | boiler files | `Boiler1Power`, `Boiler2Power` | E | Same three bytes. |
| `50 0a` (`WTCStatus`, `KaStatus`): layout | boiler files, manager file | `Boiler1Status`, `Boiler2Status`, `KaStatus` | E | Same 13 bytes ([broadcast-kastatus.md](../evidence/broadcast-kastatus.md), [bc1-boiler-status.md](../evidence/bc1-boiler-status.md)); the old file skips the flue gas byte. |
| `50 0a` third byte, bits `02` (`BurnerStatus`) and `20` (`Fan`) | same names | same names | **C** (old names and the present ones) | Boilers' own telegrams over ten days: with the manager's status `66` / `ee` both bits are on in 13 421 of 13 431, with `55` / `00` both off in 43 674 of 43 689. They rise before the pump at a start (`phase 0, 07, 22`: 190 telegrams) and drop one telegram before the burner leaves phase 6 (`phase 6, 7f, 40`: 165 telegrams, a boiler firing with "fan" off for 30 s). Hypothesis: both acknowledge the manager's demand. The record of 2026-12-01 could not separate them in 56 minutes ([bridge-reads-2026-12-01.md](../evidence/bridge-reads-2026-12-01.md)); the export does. Bit `40` (`CircPump`) stays on through the post-run with the pump bit of byte 2: consistent with its name. Record: [boiler-status-demand-bits.md](../evidence/boiler-status-demand-bits.md). |
| `50 0a` second byte, bits `10` / `20` (`GasValve1`, `GasValve2`), `08` (`Flame`), `40` (`Pump`) | same names | same names | E, order of the valves N | At a start the byte goes `47` → `67` → `77` → `7f`: bit `20` first, then `10`, then the flame; phase 7 shows `5f` and `6f`. Nothing contradicts the names; whether "1" is the first valve to open is not established. Test: none cheap (the automat's output byte RAM `2b` at one-second steps, bridge stopped). |
| `50 0a` phase, values above 9 (`_8_WtcOperatingPhase`: 11 = F11 … 89 = W89) | template | list 0 to 9 | N | The phase would carry the fault or warning number. The gateway manual states it for W80 (`docs/ebus-protocol.md`, section 7). Phases seen in ten days: 0 to 8, no fault. Test: passive, at the next fault or warning; the broadcast `fe 01` (`E000` today) may carry the same number. |
| `50 0a` first byte (`Status1`) | no list | `status1`, no list | — | `01` in every valid telegram (142 000); the old note of 2017 guesses a summer / winter bit, which nothing here supports. |
| `50 09` room unit → `f1`, one byte (`BootInfo`, `Init`) | room-unit files | not defined; "not seen" in `docs/ebus-protocol.md` | N | `30 f1 50 09 01 03` and `f0 f1 50 09 01 03`, count 1 in each dump; logged once at 19:24:12 on 2026-11-29 from `f0`. Never from `70`, though the old file declares it there too. The gateway manual names `50 09` "start conditions". Hypothesis: sent once after a start (of the unit, or after ebusd's scan). Test: bridge log, the times of `50 09` against the starts of ebusd. |
| `09 03` `f1` → `fe`, registers `76 00`, `78 00` (`B20Temp`, `B21Temp`) | system file | not defined; section 7 of the protocol page lists `09 03` only between room units and modules | N | Seen about every 20 s, value `18 fc` (−100.0, sensor not fitted). The vendor candidates call the registers buffer temperature top and bottom. The frame is confirmed, the meaning cannot be on an installation without a buffer. |
| `09 02` / `09 03` room unit → module | `regulator.passive.inc` (about 260 registers as passive messages) | not defined | E | What is really exchanged is in [register-survey-findings.md](../evidence/register-survey-findings.md) ("not a plain copy" table): writes of `28 00`, `2b 01`, `41 01`, `73 09`, `b1 09` about every ten minutes and of `20 0a`, `85 02` every 20 s; reads of `0c 0a`, `29 0a`, `59 03`. The dumps of 2026-11-29 add single reads of `0c 00`, `0e 00`, `0f 00`, `e9 04`, `fb fd` and of `a9 01`, `aa 01` on `f6`. The old names for the four unexplained ones (`FS_EM_W1_Sensor` `20 0a`, `FS_EM_W4_Sensor` `85 02`, `FS_EM_R2_Sensor` `59 03`, `B3Sensor` `e9 04`) are placeholders, not meanings. |
| `07 00` (`InfoStatus`: outside temperature, time, date) | system file | `Datetime` | E | Same. |
| `fe 01` (`StatusMessage`, 10 characters) | boiler and room-unit files | `Error` | E | Same; `E000` from both boilers today. |
| `07 ff`, `07 04` broadcast | room-unit files | `Signoflife`, `IdAnswer` | E | Same. |

## 2. Value lists of the template file

| Old list | Register or field | Case | Note, test |
|---|---|---|---|
| `_8_ProgramState` (02 program, 0a suspended, 12 extended), `_8_Opdataheat2` (20 hot water, 60 heating) | `50 10` | C here | No `50 10` on this bus (section 1). |
| `_8_Opdataheat1`, `_8_Opdataaction`, `_8_Fueltype`, `_8_WtcOperatingPhase` | `05 07`, `50 0a` | see section 1 | |
| `_8_Opdataheat` (55 hot water, aa heating, bb …, the generic eBUS list) | not used by the old files | C | A room unit's `55` is standby and `bb` a demand ([on-site-displays-2026-11-29.md](../evidence/on-site-displays-2026-11-29.md), section 5). |
| `_16_ProgramMode` (1 standby, 3 normal, 4 lowering, 5 summer, 11 / 12 / 13 program 1 / 2 / 3, 20 standby WTC) | `12 01` | E | Same as `OperatingMode` ([operating-mode.md](../evidence/operating-mode.md)); 20 is the last entry of the vendor's list for the manager, not in ours. Only 11 and 12 read so far. |
| `_16_TempReduced` (0 antifreeze, 1 setback) | `3d 01`, `32 01`, `2d 01` | E for `3d 01` (`HolidayTempLevel`); candidate for `32 01` | `32 01` read 1 with "Réduit" on setting 501 ([raw-probe-2026-12-01.md](../evidence/raw-probe-2026-12-01.md)); the vendor candidates give the same two values. Test: owner sets 501 to the other choice on a room-unit display, one raw read. `2d 01` reads 0 on the modules only, no caption known. |
| `_16_Constructiontype` (0 heavy, 1 light) | `28 01` | candidate | Same list in the vendor candidates (504); 1 on every device. Test: as above, setting 504. |
| `_16_Floordrying` (0 off, 1 to 3) | `1a 01` | candidate | Same list in the candidates (441 / 481); reads 0. Not to be tested (it starts a drying program). |
| `_16_HCType` (0, 1 underfloor, 2 radiator 60, 3 radiator 75, 4 convector, 5 universal) | `73 09` | E | `HeatingCircuitType`; the label of 3 is 70 °C here and in the vendor list. |
| `_16_CVariation`, `_16_WWOp`, `_16_Legionelladay`, `_16_WeekDay`, `_8_H1Status`, `_1_ErrorCode` / `_7_ErrorCode`, the program-slot templates | `41 01`, `23 00`, `01 01`, `21 01`, `29 0a`, fault history, programs | E | Same values as `ControlVariation`, `DHWLoadingPriority`, `DHWLegionellaDay`, `SystemWeekday`, `H1Status`, the fault history and the programs. |
| `_16_DhwMode` (0 DHW program, 1, 2 DHW before heat), `_16_DHWOperationMode` | `35 01`, `37 01` | C in part | Both registers answer "no value" on `15`, `35` and `51` (survey). The vendor candidates read `35 01` as the DHW variant (0 separator or exchanger, 1 buffer), another meaning. |
| `_16_PumpVariationSpeed` (0 operating level, 1 curve) | `31 01` | N, weak | The candidates put this list on `21 0c` (429 / 469), which has no value on the room units; `31 01` reads 0 on the modules. Not separable here. |
| `_16_BoilerID` (0 A, 1 B, 240 "--") | boiler sequences | E for 0 and 1 | Positions 3 to 5 (`cc fd`–`ce fd`, `d6 fd`–`d8 fd`) read 2, 3, 4, not 240: the sequence lists five boilers whether fitted or not. |
| `_16_Minutes` on `10 01` (`SwitchOnRuntime`) | | C | Quarter hours ([switchonruntime-quarter-hours.md](../evidence/switchonruntime-quarter-hours.md)). |

## 3. Memory reads `50 00` of the boiler automats

| Old item | Now | Case | Note, test |
|---|---|---|---|
| Check byte of the parameter block: `0x51` protects `0x1b`–`0x50` (old catalogue: start at 0; for each byte double the value, above `ff` subtract `0x100` and XOR `0x21`, then XOR the byte; the check byte is `ff` minus the result) | "a checksum, algorithm not known" (`docs/discoveries.md`, 2026-11-29) | **N, confirmed** | Recomputed from the five recorded reads `b2 1b`, `b2 27`, `b2 33`, `b2 3f`, `62 4b`: boiler 1 `b8`, boiler 2 `c8`, and boiler 2 with P41 = 2 `51`, P49 = 6 `c7`, P32 = 5 `3f`, each restore `c8`. Thirteen blocks, no miss. Use: a block whose check byte does not match is a bad read. Record: [bc-parameter-block-check-byte.md](../evidence/bc-parameter-block-check-byte.md). |
| Other protected blocks named by the old catalogue (`0x02`–`0x17` / `0x18`, copies at `0x53`–`0x89` and `0x8c`–`0xa2`, `0x1ee`–`0x1f5` / `0x1f6`, user block `0x300`–`0x303` / `0x304`) | not read | N | Same rule claimed. Test: raw reads of those ranges (bridge stopped), recompute. Low value for the definitions. |
| RAM `6e`, `6f`, `6a`, `5e`, `65`, `27`, `2b`; XRAM `7c`, `77` (`wtc.ram.inc`, `wtc.exram.inc`) | not defined | E as observations | All read and described in [bc-live-values.md](../evidence/bc-live-values.md) and [boiler-firing-values.md](../evidence/boiler-firing-values.md); each lacks an independent figure. The old bit names of `2b` and `27` are the vendor table's, already in the candidates. `2b` = `fd` while firing fits them (valves, pump and relays on, ignition off); `f0` and `80` are not explained by them. |
| RAM `68`, `62`, `63`, `6c`, `77`, `7e`, `ed`; XRAM `b2`, `d5`, `de` | `Temperatures`, `Operation`, `FanOperation` | E | Same addresses. |
| Fault history and counters (`wtc.history.inc`), service hours (`wtc.stats.inc`) | `FaultHistory*`, `FaultCounters*`, `BurnerServiceHours` | E | Same requests. The old remark that burner starts and hours answer "no value" at their `50 22` registers agrees with `docs/discoveries.md` (2026-11-19). |
| ROM reads in area 5 (`wtc.rom.inc`: release text, build date, checksum) | none | C | Area 5 answered `00` at every address tried ([grouped-reads.md](../evidence/grouped-reads.md)). Test if wanted: the one read `95 ef`, ten bytes. |
| P34 at EEPROM `0x1e`, P20 at `0x23` (old catalogue, "name and value") | left out of `InstallerParameters1`: both display 0 | E as candidates | Same positions in the vendor candidates. Test: the operator changes P34 by one step on a boiler display, block 1 read before and after as on 2026-11-29; hypothesis 1 then checks the block. |
| Symbol reads of `WH11928.inc`, EEPROM reads of `wtc.eeprom.inc` | partly | E as candidates | The same symbol table is the source of the 178 memory rows of `register-candidates.csv`. |

## 4. Registers `50 22`

The old files name 268 registers (active, passive and catalogue lists together). 194 are defined
in 2.0.2. Of the 74 others, 63 are rows of `register-candidates.csv` and 11 are not.

### Not in the vendor candidates (11)

| Register | Old name | Survey of 2026-11-19 / 20 | Case, test |
|---|---|---|---|
| `09 01` | `RoomSensorCorrectionTemp`, K / 10 | 0 on `15`, `35`, `75`, `f5`; no value on `51` | N. Test: one step on a room-unit display, one raw read. The old catalogue says it takes a write only from `ff`. |
| `2b 00` | `MixerParameterTemp`, K / 10 (425) | 80 on `51`, `52` | N, not separable: `8f 01` (`MixerParameter`, defined) reads the same 8.0 K. A setting changed by the operator would tell the two apart. Second reading (2026-12-23): an older register list of the installation names it the maximum mixer run time (356), and a third-party source does too, in seconds ([third-party-typespec-conversion.md](../evidence/third-party-typespec-conversion.md)): 80 would be 80 s, not 8.0 K. Test: a module display or manual page giving the run time. |
| `20 0a` | `FS_EM_W1_Sensor` | 0 on `51`, 1 on `52`; written by the room unit every 20 s | E as observed; meaning open (survey findings). |
| `2d 01` | `HolidayTemp` (antifreeze / setback) | 0 on `51`, `52` | N, weak: no display to compare. |
| `31 01` | `PumpVSDvariable` | 0 on `51`, `52` | N, weak (section 2). |
| `2e 01`, `34 01`, `37 01`, `7a 02` | `WtcDelayRuntime`, `DHWMaxTemp`, `DHWOperationMode`, `ResetErrorMemory` | no value on every device asked | C here. `7a 02` is a command by its name: never to be written from here. |
| `04 76`, `04 78` | `UnknownSensor11`, `12` | not surveyed | Probably `76 04` / `78 04` mistyped; no hypothesis. |

### Already vendor candidates (63), old name agreeing with the candidate

Settled or advanced by a record since: `3b 01` (start optimisation in effect, minutes), `1f 0c`
(outside sensor correction), `fb fd` / `59 03` (module voltage and pump), `f1 fd`, `c2 fd`,
`f2 fd` (manager outputs) in `docs/discoveries.md`, 2026-11-29; `32 01` on 2026-12-01.

Answering "no value" on every device asked, so nothing to read here: the screed-drying
parameters `9c 08`–`a2 08`, `bb 01`, `bc 01`; `33 01`, `35 01`, `af 06`, `21 0c`, `ee fd`.

Readable, one value, no display compared: `28 01` (1), `0f 01` (5 on `15`, `51`, `52`),
`15 01`, `1a 01`, `81 00`, `56 00`, `57 00`, `85 02`, `12 0a`, `5b 0a`, `14 06` (0), `29 01`
(75.0) and `2a 01` (45.0) on the modules, `2f 01` (100) and `30 01` (50) on the modules,
`00 0a` (5.0 on the modules), `1c 0a` (1.0), `72 09` (20 on `35` and `75`, 10 on `15`),
`71 09`, `0b 00`, `a9 01`, `aa 01`, `28 0a`, `8e 0a`, `f0 fd`, `a4 fd`, `ed fd`, `ef fd`,
`f3 fd`, `f2 13` (100), `f1 13`, `76 00` / `78 00` (−100.0), `e9 04` (−100.0), the sequence
positions 3 to 5. Each needs what `docs/discoveries.md` already says: a setting that differs,
on a display or on another installation. The old names add nothing to the candidates' captions
for these, except three placeholders (`R000A`, `R7209`, `R0C1F`) that the candidates name
(frost protection 426, switch-on advance 161, outside sensor correction 405).

### Defined registers where the old file disagrees

| Register | Old | Now | Case |
|---|---|---|---|
| `10 01` | `SwitchOnRuntime` in minutes | quarter hours, published as raw | C ([switchonruntime-quarter-hours.md](../evidence/switchonruntime-quarter-hours.md)) |
| `8f 01` | `KaVersion` | `MixerParameter` | C ([service-tool-pass-2026-11-29.md](../evidence/service-tool-pass-2026-11-29.md)); master `07` reads it on `51` and `52` and gets 80 |
| `ec fd` | `ChangeOverTime` as a temperature | hours | C ([settings-writes.md](../evidence/settings-writes.md)) |
| `e9 fd` | `ContTemp`, "538" | `ModulationDiffTemp` | open in [heat-demand.md](../evidence/heat-demand.md) ("that `e9 fd` is parameter 538" not verified): the old comment is the same hint, not a second source |
| `8a 02` | `DHWMinTemp2`, "573" | `DHWSetbackTemp` | names differ, the record decides |
| `21 01`–`27 01` | date and time on every regulator | `em1` only; room-unit clock `22 01`–`26 01` defined locally on 2026-12-01 | E ([raw-probe-2026-12-01.md](../evidence/raw-probe-2026-12-01.md)) |

The other 188 defined registers carry the same meaning in both.

## 5. Statements of the old catalogue about access

| Statement | Case |
|---|---|
| One register per `50 23`; several are "accepted" with a late acknowledgement | C in part: only the last pair is taken ([write-methods.md](../evidence/write-methods.md)) |
| Modules do not check the `50 23` check byte; some registers take a write only from `ff` | E (same record) |
| The room unit pushes settings to its module with `09 03` "about every 2 minutes" | E, with other periods: every 20 s and every ten minutes (survey findings) |
| Setting the clock by broadcasting `07 00` at second 00 | E (`docs/ebus-protocol.md`, section 7) |
| The automats refuse a `50 00` read with a wrong check byte | N (hypothesis 10) |
| A memory write `50 01` to the automat's master address | not to be tested (rule 7) |

## Not done

- Nothing was read from the bus or from MQTT for this page.
- The old folder of vendor-tool extractions was not opened; the catalogue files derived from it
  were read as the owner's notes.
- The 1 071 symbol reads and the EEPROM include were compared with the candidates as a set, not
  line by line.
- The correlation figures come from one export and one heating season state (November, hot
  water by the manager, no fault, no buffer).
