# A TypeSpec conversion of the J0EK3R files, compared with release 3.0.1

## What

A comparison, made offline on 2026-12-16, of the TypeSpec definitions a contributor published in
their fork of `ebusd-configuration` with the definitions of release `weishaupt-3.0.1`. It covers
where the files sit and which devices ebusd would load them for, every request ID and check byte,
the register reads (`09 02`) against our `50 22` registers, the memory reads (`50 00`), the
passive messages (`50 0a`, `05 07`, `50 14`) and the names. It ends with read-only checks their
installation could make and ranked proposals.

**This is third-party data, not a bus read of this project.** By rule 3 of `AGENTS.md` it can
confirm or question a definition that exists; it adds none. Nothing here was sent on any bus, no
code of the fork was run (it was not compiled either: reading was enough), and no definition was
changed.

## Source

- Repository [ThomasPietrzak/ebusd-configuration](https://github.com/ThomasPietrzak/ebusd-configuration),
  a fork of `john30/ebusd-configuration`, branch `master`, tip
  `8ac18c255cc2b74de56cd15cba6d304b861a9b24` (2026-12-16, a merge of upstream `master`). Two
  commits of its own on top of upstream: `5e6159b` ("current modif", 2026-10-24) and `d7dc784`
  ("Partial Weishaupt configuration, mostly converted from J0EK3R's work", 2026-12-16). Files:
  `src/weishaupt/` (21 files, 1 181 lines), seven imports added to `src/main.tsp`, and a
  `package-lock.json`.
- **Licence**: GPL-3.0, the `LICENSE` of the fork, unchanged from upstream
  `john30/ebusd-configuration` (also GPL-3.0, as our fork).
- Its author's message on `john30/ebusd-configuration#616` (2026-12-16): the conversion pushed "in
  one commit", a question whether the common `50 xx` definitions belong in a `kromschroeder`
  directory, a remark that type naming should be revised, an offer to test. Their equipment as
  given there: WTC-25-A (software 3.15; master `03`, slave `08`), WCM-EM 2.0 (software 23.05;
  slave `51`), WCM-FS (software 196.33; master `f1`, slave `f6`), WRSol 2.0 (2.51; master `10`,
  slave `15`), WES 900-C tank.
- Compared with: the files of [J0EK3R/ebusd-configuration-weishaupt](https://github.com/J0EK3R/ebusd-configuration-weishaupt)
  (GPL-3.0, `60220ee`, 2019-03-09) that the conversion starts from;
  [DanielKnoop/ebusd-configuration-weishaupt](https://github.com/DanielKnoop/ebusd-configuration-weishaupt)
  (GPL-3.0, `1c22889`), file `tem/fc.wrsol.csv` only; release `weishaupt-3.0.1`
  (`weishaupt-ebusd-config-3.0.1.tar.gz`, checksum verified, `kromschroeder/*.csv`); ebusd
  `src/ebusd/scan.cpp` and `src/lib/ebus/data.cpp` (fork `aghulas/ebusd`, `492867d9`);
  [register-candidates.csv](register-candidates.csv) (the vendor-software catalogue);
  `evidence/third-party-forum-and-repositories.md` of branch
  `claude/third-party-forum-repos-834e4c` (not on `main` when this was written), cited below as
  "forum record".

The check byte was computed with `crc()` of `scripts/register-survey.py` (CRC-8, polynomial
`0x5C`, first byte as start value), over the bytes after the check byte.

## 1. Inventory

| File | Address, circuit | Messages | Service |
|---|---|---|---|
| `08..bc.tsp` | `08`, `bc` | 18 memory reads of the "system heat control" (`hc1`–`hc8` heat demand and status, system flow and hot-water setpoints) and one "end user" block | `50 00` |
| `f6..sc.tsp` | `f6`, `sc` | the 18 "system heat control" reads again | `50 00` |
| `f1..hc.tsp` | `f1` (a master address), `fs` | boiler status `50 0a` from `f1`, broadcast and to `30` (passive); `50 09` from `30` to `f1` and the opdata `05 07` from `30` to `f1` and to `08`, all marked `@write` | `50 0a`, `50 09`, `05 07` |
| `35..hc1.tsp` | `35`, `hc1` (master `30`) | 69 register reads: process values, user and holiday settings, expert settings, three heating programs, hot-water values, settings and programs, circulation program | `09 02` |
| `75..hc2.tsp` | `75`, `hc2` (master `70`) | 56 register reads: the heating-circuit sets of `35` plus nine "expert 2" settings, no hot water | `09 02` |
| `51..hc2.tsp` | `51`, `em` | the room-unit / module exchange `50 14` from `70` (active), upstream's generic memory messages `Memory.Ram` / `Memory.Eeprom` (`09 00`–`09 03`); `50 17` / `50 18` (solar) commented out | `50 14`, `09 0x` |
| `15..sol.tsp` | `15`, `sol` | eight reads of the WRSol: buffer top and bottom, collector, collector maximum, two energy counters, pump hours, product code | `09 02` |
| `_templates.tsp`, 13 `*_inc.tsp` | — | types, value lists, the include sets | — |

Nothing for the WES tank (it has no eBUS interface of its own as far as any source here shows).
No `50 22` or `50 23` at all: every register is read with `09 02`, none is written.

## 2. Where the files sit, and which ebusd loads

ebusd picks, for a scanned device, the folder named after the manufacturer byte of its
identification answer, lowercased (`scan.cpp`, lines 370–383; names in `data.cpp`): `0x50`
→ `kromschroeder/`, `0x10` → `tem/`, `0xc5` → `weishaupt/`, `0x19` → `wolf/`. Within the folder it
takes the one file `ZZ.<ident>.<circuit>[.SWxxxx][.HWxxxx]` whose address, software and hardware
match and whose ident matches longest (`scan.cpp`, lines 452–487).

- Every Weishaupt boiler, room unit and module on record answers with `0x50` (raw answers
  `0a 50 57 …` at `08` and `0a 50 57 57 53 54 …` at `f6` of a WTC 15 with software `0315/0301`,
  the software of their WTC 25-A; forum record, section 1). The WRSol answers with `TEM` (`0x10`):
  `WRSOL;0201;6521` and `17929;2522;1112` at `15` on two installations, SW `2422` at `fc` on a
  third (same record).
- Upstream keeps the Kromschröder definitions in `src/wolf/` (namespace `Wolf`, `alias MF = 0x50`)
  and has `src/kromschroeder` as a symbolic link to `wolf`, so the compiled folder exists under
  the name ebusd looks for. Our fork adds its files to `src/wolf/`; `scripts/release.sh` copies
  the compiled `wolf/` to `kromschroeder/` in the archive.
- So **with `--scanconfig` none of the files in `src/weishaupt/` would load**: no device answers
  `0xc5`. `f1..hc` is in addition named after a master address, which a scan never looks up. The
  WRSol file would have to be under `tem/`, where upstream already has `tem/15.tsp` (a Bartl heat
  pump, no ident in its name): today that file is the one ebusd loads for a WRSol at `15`.
  A WRSol file named `15.<ident>.sol` would win over it, the ident being the WRSol's own answer
  (`WRSOL` or `17929` on the installations above).

## 3. Check bytes

| Set | Requests | Pass | Fail |
|---|---|---|---|
| `50 00` reads of `sc.systemheatcontrol_inc.tsp` | 18 | 13 | **5**: `5c 03 c0` (routine `24`), `5d 03 c1` (`25`), `4c 03 b0` (`54`), `4d 03 b1` (`55`), `4e 03 b2` (`56`) |
| `50 00` read of `sc.enduser_inc.tsp` (`c1 62 3d`) | 1 | 1 | 0 |
| `09 02` register reads (`35`, `75`, `15`) | 133 | no check byte in this service: the ID is address (low byte first) and length | |
| `50 09`, `50 14`, `05 07`, `50 0a` | 4 | no Weishaupt check byte | |

The five failures are slips of the conversion: J0EK3R's `sc.systemheatcontrol.inc` has the five
IDs with the routine's values (`2403C0`, `2503C1`, `5403B0`, `5503B1`, `5603B2`); the converted
ones continue the low byte of the neighbouring IDs by one, which a CRC does not do. As written,
the five requests would ask for the right addresses with a wrong check byte.

## 4. Register reads `09 02` against our `50 22` registers

Register numbers belong to the participant, not to a global table (forum record, section 4), so
the comparison is with our room-unit and module files only (`35`/`75`/`f5.w.fs*`,
`50`/`51`/`52.w.em*`). The vendor software reads the same 16-bit number with `50 22` and
`09 02` ([vendor-software-analysis.md](vendor-software-analysis.md), the register class);
baba's `09 02` read of `0x0f` at a module gave the flow temperature our `SupplyHCTemp` (`50 22`)
reads (forum record, section 3). The column "`50 22` ID" is the request our files would send for
the same register. "Catalogue" is [register-candidates.csv](register-candidates.csv) for the room
units and modules (FS 2.0, earlier FS, FB with EM): meaning, type × factor, and whether the
register is on this installation.

### Both define it

| Register | Their message | Their type | `50 22` ID | Ours (files) | Agree? |
|---|---|---|---|---|---|
| `0x0002` | `hc_heat_demand` | SIN/10 | `b8 02 00` | `HeatDemandTemp` UIN/10 (fs) | yes; sign differs only below 0 |
| `0x0004` | `hc_supply_set_value` | SIN/10 | `2c 04 00` | `SupplyHCSetTemp` SIN/10 (fs, em) | yes |
| `0x0005` | `hc_normal_set_temp` | SIN/10 | `70 05 00` | `RoomNormalTemp` UIN/10 (fs, em) | yes |
| `0x0008` | `hc_reduced_set_temp` | SIN/10 | `58 08 00` | `RoomSetbackTemp` UIN/10 (fs, em) | yes |
| `0x000c` | `hc_external_temperature` | SIN/10 | `74 0c 00` | `OutsideTemp` SIN/10 (fs) | yes |
| `0x000f` | `hc_supply_temperature` | SIN/10 | `90 0f 00` | `SupplyHCTemp` SIN/10 (em) | yes; theirs at the room unit, ours at the module |
| `0x0011` | `hc_room_temperature` | SIN/10 | `ec 11 00` | `RoomTemp` SIN/10 (fs) | yes |
| `0x0012` | `hc_room_set_value` | SIN/10 | `08 12 00` | `RoomSetpointTemp` SIN/10 (fs) | yes |
| `0x0013` | `hwc_dhw_setpoint` | SIN/10 | `54 13 00` | `DHWSetpoint` UIN/10 (fs) | yes |
| `0x0028` | `hc_max_supply_temperature` | SIN/10 | `64 28 00` | `SupplyMaxTemp` UIN/10 (fs, em) | yes |
| `0x0101` | `hwc_legionella_function` | UIN, 0 = off | `5d 01 01` | `DHWLegionellaDay` UIN, 0 = off, 1–7 = Monday–Sunday (fs) | yes; ours names the days |
| `0x010e` | `hc_gradient` | SIN/10 | `cd 0e 01` | `GradientCurve` UIN/10 (fs, em) | yes |
| `0x0110` | `hc_switch_on_setting` | UIN, min | `b1 10 01` | `SwitchOnRuntime` UIN × 15, min (fs) | **no**: the register counts quarter hours ([switchonruntime-quarter-hours.md](switchonruntime-quarter-hours.md)) |
| `0x0111` | `hc_boiler_mk_increase` | SIN/10 | `ed 11 01` | `BoilerMCBoostTemp` SIN/10 (fs, em) | yes |
| `0x0112` | `hc_program_choose_switch` | UIN, 1, 3, 4, 5, 11, 12, 13 | `09 12 01` | `OperatingMode` (fs, em) | yes: the same seven codes in the same meaning |
| `0x0116` | `hc_summer_winter_changeover_temp` | SIN/10 | `25 16 01` | `SummerWinterChangeOverTemp` UIN/10 (fs, em) | yes |
| `0x011b`, `0x011e` | `hc_holiday_start` / `_end`, 6 bytes: day, month, year | UIN each | `0d 1b 01`, `7d 1e 01` | `HolidayStartDay`/`Month`/`Year` at `0x011b`–`0x011d`, end at `0x011e`–`0x0120` (fs) | yes, same order |
| `0x012b` | `hc_min_supply_temperature` | SIN/10 | `81 2b 01` | `SupplyMinTemp` UIN/10 (fs, em) | yes |
| `0x0a13` | `hc_floor_drying_temperature` | `D1B` | `5e 13 0a` | `FloorDryingTemp` SIN/10 (fs, em) | **no**: a one-byte type on a two-byte read; the catalogue also gives × 0.1 |
| `0x0a14` | `hc_frost_protection` | SIN/10 | `96 14 0a` | `RoomFrostProtectionTemp` UIN/10 (fs, em) | yes |
| `0x0a1a` | `hc_mixed_external_temperature` | SIN/10 | `5a 1a 0a` | `OutsideMixedTemp` SIN/10 (fs) | yes |
| `0x1410`–`0x1672` | three heating programs, one 6-byte read per day: end, start, three times | `TTQ` | `a4 10 14` … | `HCProgram1Mon1` … (fs), one register per window, end then start | yes, same layout |
| `0x1710`–`0x1772`, `0x1a10`–`0x1a72` | hot-water and circulation programs | `TTQ` | `a7 10 17`, `aa 10 1a` … | `DHWProgram…`, `CircProgram…` (fs, em1) | yes |

`SIN` against our `UIN` changes nothing for these setpoints (all positive). Our settings carry
ranges and steps from the manuals and the display; theirs carry none.

### They define it, we do not

| Register | Their message | Their type | `50 22` ID | Catalogue | Note |
|---|---|---|---|---|---|
| `0x0003` | `hwc_dhw_set_value` | SIN/10 | `e4 03 00` | DHW setpoint, SIN × 0.1 °C, on-installation | ours exists at `15` (`DHWSetValue`), not at the room unit |
| `0x000d` | `hc_supply_temperature_wtc` | SIN/10 | `28 0d 00` | flow temperature of the heat source, SIN × 0.1 °C | ours at `15` is `DeCoupleTemp` |
| `0x000e` | `hwc_dhw_temperature` | SIN/10 | `cc 0e 00` | DHW temperature, SIN × 0.1 °C, on-installation | |
| `0x002b` | `hc_max_mixer_runtime` | UIN, s | `80 2b 00` | maximum mixer run time, UIN × 0.1 (FB only) | factor in doubt |
| `0x0109` | `hc_room_sensor_correction` | SIN/10 | `05 09 01` | room sensor correction, SIN, index = raw × 0.2 + 6 in a list from −3.0 to 3.0 K (FB only) | SIN/10 agrees: the 0.2 gives the place in the list ([wcm-fb-sw9634-2026-12-23.md](wcm-fb-sw9634-2026-12-23.md)) |
| `0x010f` | `hc_room_influence` | UIN | `91 0f 01` | room influence P, UIN, on-installation | |
| `0x0115` | `hc_adaption` | UIN 0/1 | `c1 15 01` | adaptation, UIN, on-installation | |
| `0x011a` | `hc_floor_drying_function` | UIN, 0–3 | `51 1a 01` | screed drying function, UIN, on-installation | |
| `0x0128` | `hwc_construction_type`, "DHW tank construction type" | UIN 0/1 heavy/light | `65 28 01` | **building** construction, UIN, on-installation | the name: the catalogue's is the building's |
| `0x012d` | `hc_holiday_temp` | UIN 0/1 | `15 2d 01` | holiday temperature (FB only) | |
| `0x012e` | `hc_switch_off_setting` | UIN, min | `f1 2e 01` | switch-off advance, UIN × 1/15 (FB only) | unit in doubt, as `0x0110` |
| `0x012f`, `0x0130` | `hc_max_pump_speed`, `hc_min_pump_speed` | UIN % | `ad 2f 01`, `8d 30 01` | pump speed max / min, UIN %, on-installation | |
| `0x0131` | `hc_speed_variation` | UIN 0/1 | `d1 31 01` | pump speed variant, UIN × 0.1 (FB only) | factor in doubt |
| `0x0132` | `hc_reduces` | UIN 0/1 frost / reduced | `35 32 01` | reduced operation, UIN, on-installation | |
| `0x0133` | `hwc_dhw_min` | SIN/10 | `69 33 01` | DHW minimum, UIN × 0.1 °C (KA, FB) | |
| `0x0134` | `hwc_max_dhw_temp` | SIN/10 | `a1 34 01` | maximum DHW temperature, UIN × 0.1 °C (FB only) | |
| `0x0135` | `hwc_dhw_mode` | UIN 0–2 | `fd 35 01` | DHW mode / DHW variant (FB, KA, SOL) | |
| `0x0137` | `hc_dhw_operation` | UIN 0–2 | `45 37 01` | DHW operation (FB only) | our `DHWOperation` at `15` has the same three names, at another register |
| `0x0a12` | `hc_floor_drying_day` | UIN | `02 12 0a` | screed drying day, UIN, on-installation | |
| `0x0a1c` | `hc_room_thermostat` | `D1B` | `ce 1c 0a` | room thermostat function, SIN × 0.1, on-installation | one-byte type on a two-byte read |

Every one of their numbers is in the catalogue with a meaning close to theirs: two independent
sources (J0EK3R's 2017 bus work and the vendor software) agree on what the registers are. The
factors and units marked above are where they disagree.

### We define it, they do not

At the room units: the weekly-program enable flags and the other two day slots handled as
registers, `OutsideWeightedTemp`, `ControlVariation`, `OperatingMode` on the modules, the
holiday years, `PowerDemand`, the writes (`50 23`, with the check byte computed at run time).
At the modules: `HcMode` complete (below). At `08`: the WTC-GB and WTC-OB files (registers,
memory blocks, fault history) and `15.w.ka`, the system manager, which their installation does
not have.

## 5. Memory reads `50 00`

Their "system heat control" reads go to `08` and `f6`: XRAM `0xac`–`0xb3` (status of
circuits 1–8: two release bits and a time since the last command), XRAM `0xbb`–`0xc2` (heat
demand of circuits 1–8), XRAM `0xc3` (system setpoint), RAM `0x6f` (hot-water setpoint), and an
"end user" block of seven EEPROM bytes from `0x3d` (setpoints in whole degrees). Their source is
J0EK3R's files, written for an automat with software `0216`.

- Ours reads none of these addresses. On the 11.04 automats our `PowerDemand` comment holds that
  its `DHWSetTemp` equals RAM `0x6f`: the same meaning as their `system_setpoint_dhw`.
- Our memory blocks are made for software 1104 (and the WTC-OB, hardware 5103); a WTC 25-A with
  software `0315` uses table `0003362` and answers the same requests with other contents
  ([automat-firmware-tables.md](automat-firmware-tables.md)). Whether `0xbb`–`0xc3` hold the
  same values on `0315` is not known here.

## 6. Passive messages

**`50 0a` from `f1`.** Same 13 bytes and field order as our `Status` (WTC-OB) and
`Broadcast KaStatus`. They name fewer bits (`status3_bit1`, ours `PowerRequestTaken`; their
`boiler_operation` is our `CircPump`) and type the sixth byte as half degrees (`D1C`), ours as
whole degrees (`UCH`). Their source comment quotes one broadcast,
`f1 fe 50 0a 0d 01 06 7f 42 28 72 66 72 00 07 8a 07 33`, read here by hand with the types of
3.0.1: phase 6, flame and both valves on, pump on, no fault, `PowerRequestTaken` and `CircPump`
on, load 40 %, flow 57.0 °C, hot water 57.0 °C, outside 7.0 °C, weighted 7.5 °C, flow setpoint
51 °C. The flue-gas byte is `66`: 102 °C as ours reads it, 51.0 °C as theirs. It is the first
value of that byte seen with the burner firing (the forum record has two with the burner off, our
boilers always send `ff`); for a condensing boiler at 57 °C flow, 51 °C is the more plausible,
but without the display's value this does not settle the scale.

**`05 07` from `70` to `f1`.** The same comment quotes
`70 f1 05 07 09 bb 03 e5 02 00 80 ff 50 ff`. With our `PowerDemand`: heating released (`bb`),
requested flow temperature 46.3 °C, modulation not sent (`ff`), hot-water setpoint 40.0 °C. A
room unit at master `70` sends heat demand to `f1` on their bus, as at `30` / `70` here.

**`50 14` from `70` to `51`.** Their request part (seven bytes: a status byte, flow setpoint,
room temperature, a byte, a hot-water setpoint in one byte) and answer (nine bytes, of which the
flow temperature at bytes 3–4) have the same length as our `HcMode`. We split the two flag
bytes into bits (`Heating`, `DHW`) and name the answer (operating mode, pump and valve bits,
flow, outside, boost, maximum and minimum flow); they name the seventh request byte a hot-water
setpoint, which we ignore (`ign`). Theirs is defined active (ebusd would send it); ours is
passive.

**Messages marked for writing.** `50 09` (start conditions, `@write`), the opdata `05 07` from
`30` to `f1` and to `08`, `50 14` active, and upstream's `Memory.Ram` / `Memory.Eeprom` at `51`
(which include the `09 01` / `09 03` writes) all let ebusd send to the heating system. Nothing in
this record uses them, and the checks of section 8 avoid them.

## 7. Names

The ebus-typespec style guide follows the TypeSpec style guide (models in PascalCase, scalars and
properties in camelCase) with three additions: template and default models in camelCase, value
lists named `Values_<message or field>`, inclusion through `union _includes`; the configuration
guidelines add `value` for a single field and a unique namespace per circuit.

- Theirs: message models in snake_case (`sol_buffer_top_temp`, `hc_normal_set_temp`), scalars in
  snake_case (`energy_kwh`, `temp_reduced`), enums `percent_values` / `OperatingPhase`, includes
  as `_includes` (as the guide asks), single fields named `value`.
- Ours: message models in PascalCase (`RoomNormalTemp`), default models in camelCase (`crcr`,
  `crcw`, `memr`), `value` for single fields, `_includes` where shared; but templates in
  PascalCase (`CrcRead<T>`, `CrcSetting<T>`), enums with a leading underscore (`_DHWOperation`,
  `_faultKind`, `_onoff`) instead of `Values_`, and field names in PascalCase in the
  multi-field messages (`OperatingPhase`, `Ukn2_1`). Our message names are published (CSV, MQTT
  topics, the metadata file, Home Assistant entities): renaming them is a breaking change for
  users, which the enums and templates are not.

## 8. Read-only checks their installation could make

All reads or passive listening; nothing is written. `ebusctl hex <ZZ> <PBSB><data>` sends one
read from ebusd's own address. J0EK3R saw `09 02` reads of a room unit answer zeros from ebusd's
default address and valid values from `ff` (forum record, section 7); try the default first.

1. **Scan answers** of every participant: `ebusctl scan full`, then `ebusctl scan result` (or the
   raw `07 04` answers). Expected: `08` `W ;0315;0301` (manufacturer `0x50`), `15` `TEM` (the
   WRSol), `51` the WCM-EM (software `2305`), the WCM-FS at `35` or `75`, and `f6`. On every
   installation on record `f6` answers `WWST…` with the boiler automat's own versions, and `f1`
   sends the status broadcast with or without a system manager: if theirs does too, `f1` / `f6`
   is the automat's second participant, not the WCM-FS. Also: which files ebusd loaded with
   release 3.0.1 as configuration (`ebusctl info`, `scan result`).
2. **Room unit**, at the slave address the scan gives for the WCM-FS (`35` or `75`), compared
   with its display: `5022ec1100` room temperature, `5022081200` room setpoint, `5022091201`
   program selector, `5022700500` normal room setpoint, `5022cd0e01` heating-curve slope,
   `5022b80200` heat demand, `50222c0400` flow setpoint. Then the same registers with `09 02`
   (`0902110002`, `0902120002`, `0902120102`): does software `196.33` answer `50 22`, `09 02`
   or both, and with the same values?
3. **Module** `51`: `5022900f00` flow temperature, `50222c0400` flow setpoint, `5022091201`
   program selector, `5022812b01` minimum flow, `5022642800` maximum flow; then `09020f0002`.
   Compare with the panel.
4. **Boiler automat `08`, software `0315`** (table `0003362`): the three memory blocks
   `5000e3b227`, `5000f7b233`, `5000fbb23f` (check bytes `e3`, `f7`, `fb` verified), and the
   display slots `5003011e` (P30), `50030114` (P20), `5003019f` (i31, flue gas). The table
   predicts EEPROM `0x2e` = P20 and `0x37` = P30
   ([automat-firmware-tables.md](automat-firmware-tables.md), section 4).
5. **The flue-gas byte of `50 0a`**: two or three broadcasts from `f1` with the burner firing,
   with the flue-gas value the boiler display shows at the same moment (or the `50 03` slot `9f`
   read just after). This settles `UCH` against `D1C` for that byte.
6. **"System heat control"** at `08` and at `f6`: `50002703c3` (system setpoint),
   `500033016f` (hot-water setpoint), `50005f03bb` (heat demand of circuit 1), `50004803ac`
   (status of circuit 1), compared with the displayed setpoints, to see whether J0EK3R's `0216`
   addresses hold on `0315`.
7. **WRSol at `15`**: its scan answer (manufacturer, ident, software), then one register both
   ways, `0902` and `0900`, for the buffer top: their `8af402`, DanielKnoop's (WRSol 2.40,
   `09 00` at `fc`) `84f402`. The two lists differ by `+6` (`0xf4xx`) and `+0x0c` (`0xf5xx`)
   for the same values; which service and which addresses answer on 2.51, against the WRSol
   display, decides between them.

Answers could be reported as an issue on `aghulas/weishaupt-ebus`, raw bytes and display values
side by side, with the date.

## 9. Proposals, ranked

1. **Take nothing in now.** Their commit `d7dc784` cannot land unchanged under rule 5: other
   folder, namespace and file scheme, `09 02` where our files use `50 22`, writes marked as such,
   five wrong check bytes. Nothing goes into `docs/outside-commits.txt`. What is useful is a set
   of register facts, which need reads under rule 3 (section 8).
2. **Registers our own survey can read** (catalogue "on-installation", room units and modules):
   `0x0003`, `0x000e`, `0x010f`, `0x0115`, `0x011a`, `0x0128`, `0x012f`, `0x0130`, `0x0132`,
   `0x0a12`, `0x0a1c`. Read on `35` / `51` with `50 22` and compared with the display; their
   names and J0EK3R's are a second source for the meaning. Credit: their account and J0EK3R's in
   the record of each register that comes out of it.
3. **Registers only their kind of installation shows** (catalogue "FB with EM" or not on this
   installation): `0x002b`, `0x0109`, `0x012d`, `0x012e`, `0x0131`, `0x0133`–`0x0135`, `0x0137`;
   and a WTC 25-A `0315` file (`08.w.<circuit>.SW0315`) from the checks of item 4 and 5. Ask them
   for the reads of section 8 with display values.
4. **The WRSol**: a file under `tem/` with the ident of its scan answer, once one installation
   has read the addresses of item 7. Ask them.
5. **Tell them** (no change on our side): the folder question (section 2), the five check bytes,
   the `D1B` types on two-byte reads, `0x0110` in quarter hours, `0x0128` the building, and that
   the active `50 14`, `50 09`, `05 07` and memory writes send to the heating system.
6. **Our naming** (section 7): enums and templates could follow the style guide without
   breaking users; message names stay. A topic for upstream review, not for now.

## Not verified

- Nothing of their installation was read here: their software versions and addresses are as they
  posted them; the `f1` / `f6` attribution is an inference from other installations.
- The two telegrams of section 6 are as quoted in their source comment; when and on which
  installation they were captured is not stated.
- Their fork was not compiled; the inventory and the types are read from the source.
