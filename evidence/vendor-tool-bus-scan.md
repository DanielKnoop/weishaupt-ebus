# Vendor service tool: how its bus scan recognises devices

## What

How the vendor's diagnosis program (5.5.19, the build inside the installer, see
[vendor-software-analysis.md](vendor-software-analysis.md)) finds the participants of a bus,
tells one device type from another, and picks the window and the decoding for each. The result
is compared with the files of the definitions fork (tag `weishaupt-3.7.0`) and with the way
ebusd picks a file from a scan answer. **Nothing here is a definition** (rule 3). It says which
device types exist and how they identify themselves, so that our files can be keyed the same
way and contributors can be asked for the right reads.

## How it was established

Static reading of the machine code with the tools of
[vendor-software-analysis.md](vendor-software-analysis.md) (Delphi strings, class and field
tables, form resources, `capstone`). No vendor program was run for this record, nothing was
sent to a bus, and no vendor file or text is in this repository: the tables below are our own
summaries of what the code does. Code addresses are given so that the reading can be repeated
on the same executable (hash in the analysis record). A statement that is a reading of the code
and was not seen on a bus or on the simulator is marked *inferred*.

Checked against what was observed: the scan order, the four sends per absent address and the
skipped `75` (simulator log of 2026-12-18,
[vendor-tool-simulator-2026-12-18.md](vendor-tool-simulator-2026-12-18.md)), the window titles
of the scan on site ([service-tool-ui-exploration.md](service-tool-ui-exploration.md)), and the
identification answers on record from this installation and from third parties
([third-party-forum-and-repositories.md](third-party-forum-and-repositories.md),
[upstream-issues-third-party-data.md](upstream-issues-third-party-data.md)).

| Routine | Address |
|---|---|
| Scan start: clears the participant table (21 entries), sends the first request | `0x54d994` |
| Answer handler: decodes the answer, fills one entry, picks the next address | `0x54e164` |
| No-answer handler: picks the next address | `0x54dd44` |
| Progress bar slot per address | `0x54e018` |
| Opening a window for a clicked entry | `0x5518a8` |
| Timer that reads and may write a remote control (section "A write the tool makes by itself") | `0x553f78` |
| INI setting that enables that timer | `0x54c628` |

## Equipment

None on the bus. Executable of the installer, build 5.5.19. The identifications decoded in
section 2 are those already on record, cited there.

## 1. The scan

**Telegram.** Only the identification request `07 04` without data, from the PC's own address
(`ff` in the configuration seen). No version register and no `09 xx` or `50 xx` read is part of
the scan. The answer is read at fixed offsets.

**Addresses and order.** The next address depends on the last one, through two tables: one used
after an answer, one after a failure (no answer after the telegram layer's retries: four sends
each, as observed). Both give the same order:

| Step | Address | Expected device (from the code's labels) |
|---|---|---|
| 1 | `f6` | heat-control participant (system manager's, or a boiler's own controller) |
| 2–6 | `08`, `18`, `38`, `78`, `f8` | boiler automats A to E |
| 7 | `84` | a sixth automat slot |
| 8–15 | `35`, `75`, `f5`, `1c`, `3c`, `7c`, `fc`, `24` | room unit or remote control #1 to #8 |
| 16 | `15` | system manager or solar controller module; last |

Rules on top of that order, read in the code:

- `f6` is tried until it has failed three times before the scan moves to `08`.
- **Single boiler.** When the entry for `f6` is a boiler's own controller (section 2), the scan
  jumps from `08` straight to `35`: `18` … `84` are not tried.
- **Two circuits on one room unit.** When the room unit at `35` reports two circuits (section 2),
  `75` is skipped. This is why the simulator log goes `35` → `f5`.
- **Fifth boiler** *(inferred)*: after an answer from `f8` the next request goes to `89`, not to
  `84` (the answer table adds 5 to `84`). `89` is in neither table, so after its failure the scan
  ends: the room units and `15` are then not tried. After a failure at `f8` the order is normal.
- The scan ends after `15`. With no participant at all, the tool says that no device was found.

**Not scanned.** `05`, `0c`, `16`, `50`–`57`, `70` and every other address. The modules (`50`–`57`)
and the hot-water module (`05`) are reached only from a room unit's window. No other routine
sets a scan target. Three fixed telegrams exist besides the scan: the register-40 read of the
remote control at `35` (below), and two `50 08` requests to `08` whose answers are passed on to
other windows (not traced).

## 2. Recognition

### The fields the tool uses

The answer to `07 04` is ten bytes: manufacturer, five identification bytes, two software bytes,
two hardware bytes. Numbered from 0:

| Byte | Field | Use |
|---|---|---|
| 0 | manufacturer | `50` required for every Weishaupt type; `c5` at `15` gives "DDC"; anything else is listed as unknown with its bytes |
| 1 | first ID byte | must be `57` ("W") at the boiler addresses |
| 2 | type byte | at `f6`/`15`: `00`/`01` system manager, `04` solar controller module, `57` a boiler's own controller; at room-unit addresses: `02` room unit, `03` module; at boiler addresses: a size code, and `4f` ("O") there means "do not decode" |
| 3 | — | not used |
| 4 | configuration | at room-unit addresses: `00` remote station, `08` with a heating module, `48` with a hot-water module, `18` two circuits; at boiler addresses: the size shown after the type name (×10 on generation 5) when not 0 |
| 5 | — | at boiler addresses: kept with the entry; its top bits give a variant number whose use was not traced; the boiler window shows letters derived from it |
| 6–7 | software | family and version (below); the boiler's symbol file uses byte 6 only |
| 8 | hardware, first byte | boiler generation (below) |
| 9 | hardware, second byte | boiler board variant (below) |

### Decision tree

**At `f6`** (manufacturer `50`):

| Condition | Entry | Window | Read at |
|---|---|---|---|
| type `57`, hardware generation 1, 3, 4 or 5 | boiler's own heat control (WCM) | generation 5: the system-manager style heat-control window; else the boiler heat-control window | `f6`, through the memory map of the boiler at `08` |
| type `57`, generation `50` | oil boiler's own heat control (WTO) | boiler heat-control window | `f6`, memory map of the boiler at `08` |
| type `57`, generation `51` | WTC-OB's own heat control | system-manager style heat-control window | `f6` |
| type `57`, other generation | empty entry, nothing usable | none | — |
| type `00` or `01` | system manager's heat control | system-manager style heat-control window | `f6` |
| type `04` | solar controller module's heat control | same window | `f6` |

For a boiler's own controller the tool first records a placeholder symbol file and replaces it,
once `08` has answered, with the symbol file of that boiler: the controller at `f6` is read as
part of the automat's memory.

**At `08` … `84`** (manufacturer `50`, first ID byte `57`, type byte not `4f`): an automat. The
window and the symbol file follow from the hardware bytes and the first software byte only (`ss`
below = software byte 6 as two hex digits; the minor version, byte 7, is ignored):

| Hardware generation (byte 8) | Further condition | Symbol file | Window | Suffix |
|---|---|---|---|---|
| `01` | size 45 or 60 | `00ss361` | WCM 45 | — |
| `01` | size 15, 25 or 32 | `00ss360` | WCM first generation | — |
| other (default) | — | `00ss362` | "FW1" window; for `0000362` a window name with no window behind it | — |
| default, byte 9 = `50` | — | `00ss363` | WCM 363 | — |
| default, byte 9 = `50`, software ≥ `0a` | — | `00ss367` | WCM 364 | R3 |
| `03` | 1 < byte 9 < `50` | `00ss366` | WCM 364 | R3 |
| `04` | byte 9 ≥ 1 | `00ss366` | WCM 364 | R4 |
| `04` | byte 9 = 0 | `00ss364` | WCM 364 | — |
| `50` | — | `00ss365` | WTO (oil) | — |
| `51` | software < `04` | `00ss370` | WTO-OB | — |
| `51` | software ≥ `04` | `WHss370` | WTO-OB | — |
| `05` | — | `WHss928` | WCM generation 5 | R5 when software ≥ `0a` |

The entry is named after the address (automat A … E, or "1" for a single boiler whose own
controller is at `f6`), then the generation suffix, then the series (WTC, WTO or OB) and the
size. The version shown is byte 6 in hex, a dot, the high nibble of byte 7 as a digit and the
low nibble as a letter (11.04 shows as "11.0e"). A test device, only above a service access
level, is treated as generation 5.

**At `35` … `24`** (manufacturer `50`; otherwise "unknown device"). Position in the list = circuit
number: `35` #1, `75` #2, `f5` #3, `1c` #4, `3c` #5, `7c` #6, `fc` #7, `24` #8.

| Software byte 6 | Type byte | Entry | Window |
|---|---|---|---|
| `26`, byte 7 ≥ `21` | — | remote control #n (with its module from #2 on) | remote-control window #n, at the room-unit address |
| `32`, byte 7 ≥ `21` | — | module #n of a remote control | remote-control window #n, at `50` + n − 1 |
| `96`, `67`, `66` | `02` | room unit #n, first generation (FS 1.x) | FS 1.x window #n |
| `27`, `72`, `23` | `02` | room unit #n, second generation (FS 2.0) | FS 2.0 window #n |
| either list | `03` | heating or hot-water module #n without its own room unit | the FS window of that generation |
| anything else | — | listed under the remote-control name, no window | none |

The configuration byte sets the circuits of the entry: `00` at `35` → remote station; `18` at
`35` → circuits 1 and 2 (`75` then skipped); `08` → with a heating module; `48` → with a
hot-water module; type `03` with `08` or `48` → the module alone. These are the circuit masks
of the "Sim FS" entries ([vendor-software-analysis.md](vendor-software-analysis.md)). The
version label is a family digit followed by the software bytes: `96` → 1.96, `67` → 2.67,
`66` → 2.66, `23` → 3.23, `27` → 3.27, `72` → 3.72 (shown without the first dot). A room-unit
window reads its module at `50` + n − 1 (seen: `f5` → `52`) and a hot-water module at `05` (seen
on the simulator).

**At `15`**:

| Condition | Entry | Window | Read at |
|---|---|---|---|
| manufacturer `50`, software starting `66` | system manager, version 2.66.xx | system-manager window | `15` |
| manufacturer `50`, other software | system manager, version = the four hex digits | system-manager window | `f6` *(inferred)* |
| manufacturer `50`, type `04` | solar controller module (WCM-SOL), version 3.xx.yy | solar window | `f6` *(inferred)* |
| manufacturer `c5` | "DDC" | none | — |
| other manufacturer (the WRSol answers `10`) | unknown, with its bytes | none | — |

### Device types the tool knows

| Family | Types | How identified |
|---|---|---|
| Boiler automats | WCM first generation, WCM 45, WCM 362 (FW1), WCM 363, WCM 364 (R3/R4), WCM R5, WTO oil, WTC-OB | boiler address + hardware bytes + software byte 6 |
| Heat control at `f6` | system manager's, solar module's, boiler's own (WCM, WTO, OB) | type byte + hardware generation |
| System manager | KA | `15`, manufacturer `50` |
| Solar controller module | WCM-SOL | `15` (and `f6`), type `04`; not the WRSol, which the tool does not know |
| Room units | FS 1.x, FS 2.0, remote station | room-unit address + software byte 6 + type `02` |
| Remote controls | FB #1–#8 | software `26xx` |
| Modules | module of a remote control (`32xx`); heating and hot-water modules of the FS families | software + type `03` + configuration byte; never scanned at their own address |
| Other | DDC (manufacturer `c5`), unknown | manufacturer |

The program ships 36 symbol files. The scan can name files that are not shipped: `WH05370`
(the WTC-OB with software 05.xx, like the 18-B of
[wtc-ob-18b-public-repository.md](wtc-ob-18b-public-repository.md)) and `0004366` (generation 4,
byte 9 ≥ 1, software 04). Two shipped WTC-OB files can never be named (their software is ≥ 04,
which gives a `WH` name). Whether the build with the development menu ships more files is not
known.

### Known identifications, decoded

From the records cited above (ebusd's form `ID;SW;HW`; all Weishaupt IDs read as `W` + bytes):

| Address | SW / HW | Tool's reading | Symbol file |
|---|---|---|---|
| `08` | `1104;0501` (this installation) | generation 5, R5 | `WH11928`, shipped |
| `08` | `0140;0101`, `0215;0101`, `0216;0101` | generation 1 | `0001360`, `0002360`, shipped |
| `08` | `0306;0301`, `0315;0301` | generation 3, board 01: FW1 window | `0003362`, shipped |
| `08` | `1200;0302` | generation 3, board 02, R3 | `0012366`, shipped |
| `08` | `1200;0401` | generation 4, R4 | `0012366`, shipped |
| `08` | `0424;0400` | generation 4, board 00 | `0004364`, shipped |
| `08` | `0410;5000` (oil) | generation `50` | `0004365`, shipped |
| `08` | `0405;5103`, `0410;5103` (WTC-OB) | generation `51`, software 04 | `WH04370`, shipped |
| `08` | `0510;5101`, `0520;5103` (WTC-OB) | generation `51`, software 05 | `WH05370`, **not shipped** |
| `f6` | `WWST` + the boiler's versions | boiler's own controller | as the boiler |
| `f6`, `15` | `6618;ff01` (this installation) | system manager, 2.66.18 | — |
| `f6`, `15` | `4241;5100` (one forum report) | type byte not in the `f6` list: no entry there; at `15`: system manager labelled 4241 | — |
| `35`, `75` | `2621`, `2633`, `2634`, `2635` | remote control | — |
| `35`, `75`, `f5` | `2724`, `2726`, `2730` | FS 2.0 | — |
| `35` | `9631`, `9633`, `9634` | FS 1.x | — |
| `35` | `8002` (heat-pump room unit) | in no list: no window | — |
| `51`, `52` | `3233`, `3234` | module of a remote control | (not scanned there) |
| `51`, `75` | `7203`, `2304`, `2305` | FS 2.0 family; type `03`: module | (not scanned at `51`) |
| `f5` | `3234` | module of remote control #3, answering at the room-unit address | read at `52` |

## 3. Decoding per type

| Family | Service | Where the table is | Items in the catalogue |
|---|---|---|---|
| Boiler automats (8 window classes) | `50 00` memory reads by symbol name | names, types and scaling in the code of the window; addresses in the external symbol file chosen by the scan | 178–318 per class; the WTC-OB window also has 24 register items |
| Boiler's own controller at `f6` | `50 00`, the boiler's symbol file | code + symbol file | 34 |
| System manager | registers (`09 02` observed) | code | 198 items on 110 registers |
| Room units FS 1.x / FS 2.0 | registers `09 02`, one per telegram | code | 334 / 355 items on 194 / 203 registers |
| Remote controls | registers | code | 255 items on 150 registers |
| Solar controller module | registers | code | 83 items on 71 registers |
| Statistic tab of the R5 window | `50 00` EEPROM; `50 22` registers 1 and `0x019a` | code + symbol file | see the analysis record |

- **Tables in the code.** Each window creates its items one constructor call at a time
  (register or symbol, data type, factor and offset, limits, the control that shows it). The
  forms, resources inside the executable, hold captions, units and drop-down lists. The item
  catalogue in [register-candidates.csv](register-candidates.csv) is that, counted above.
- **External files: only the symbol files.** One per automat software major and board, chosen by
  the scan as above, loaded at run time from beside the program. Each holds five lists of
  symbol name and 16-bit address (RAM, bits, special registers, constants, external RAM); the
  analysis record describes how a name resolves to a memory area. One symbol name sits at
  different addresses in different files: this is how one window serves several versions.
- **Version splits in the code**: window by hardware generation and board byte; symbol file by
  software major only (03.06 and 03.15 share a file, so do all 11.xx); R3/R4/R5 by board and
  software ≥ 10; FS 1.x against FS 2.0 by the first software byte; remote control by software
  `26`/`32` with a minor of at least `21`; WTC-OB 04 against 05 by the software major. Items
  created only for some versions inside a window were not followed.
- **Save files.** The system-manager, module and solar windows save and load parameter sets in
  files of their own: user data, not definitions; not read.

## A write the tool makes by itself

The main window has a timer, off in the form and switched on at start from a setting of the
tool's INI file (section `Extras`, key `FBParaRead`, default on), firing every two minutes. Each
time, if the participant list holds remote control #1 at `35` and a system manager, it reads
register 40 of `35` (`09 02`). When the value is above 80 it is remembered. When it is 80 or
less, the tool writes back (`09 03`, register 40) the remembered value, or 300 if that is outside
80–850, and notes both values in a text file. The note calls register 40 the maximum heating
setpoint of the remote control.

On this installation `35` is an FS 2.0 room unit, not a remote control, so nothing happens. **On
an installation with a remote control at `35` and a system manager, the tool can write to that
remote control without any click** *(inferred, not seen on a bus)*. For the simulator: a
profile with a remote control at `35` and a system manager should receive this read every two
minutes and, below 81, the write.

## 4. Mapping to the definitions fork

**How ebusd picks a file** (`src/ebusd/scan.cpp` of ebusd): the five identification bytes are
read as text, every character that is not a letter, digit or `_` is dropped and the rest is
lowercased. Every Weishaupt device except a boiler's own controller therefore gives the
identification `w` (type, configuration and size bytes are lost); the controllers at `f6` give
`wwst` or `wwst1`. A file matches when its address is the scanned one, its identification is a
prefix of the device's (trailing digits removed one by one), and its `SW`/`HW` parts, when
present, equal the device's software and hardware as four digits. The longest match wins. So
ebusd tells Weishaupt devices apart by address, software and hardware only, while the tool also
uses the type and configuration bytes, and for the automats the hardware bytes with the
software *major* only.

| Device type (tool) | Identification rule (tool) | Fork file that would load (3.7.0) | Status |
|---|---|---|---|
| WTC-GB generation 5, software 11.04 | boiler address, hw `05xx`, sw `11` | `08.w.bc1.SW1104` … `78.w.bc4.SW1104` | covered |
| WTC-GB generation 5, other software (10.xx, other 11.xx, 0x.xx, 9x.xx) | as above | `08..hc` only | **missing**; the tool uses one table for all 11.xx, and 10.xx has the same EEPROM layout ([vendor-software-analysis.md](vendor-software-analysis.md)) |
| WTC-GB at `f8`, `84` (boilers E, F) | as above | none | missing (and the fifth-boiler scan anomaly) |
| WTC-A generation 3, board 01 (03.06, 03.15) | one table for all 03.xx | `08.w.ga315.SW0315` for 03.15; `08..hc` for 03.06 | partly; a file keyed `HW0301` would follow the tool |
| WTC-A generation 3 board 02 and generation 4 board 01 (12.00) | one table, R3/R4 | `08.w.ga12.SW1200` | covered, consistent with the tool |
| WTC-A generation 4 board 00 (04.24) | own table | `08..hc` | missing (bench profile `wtc32-0424-two-fs-em` exists) |
| WCM first generation (hw `01xx`) | own tables by size | `08..hc` | missing |
| WCM other boards (`363`, `367`, generation 2) | own tables | `08..hc` | missing, no identification on record |
| Oil WTO (hw `50xx`) | own table | `08..hc` | missing |
| WTC-OB, software 04.xx (hw 5103) | `WH04370` | `08.w.ob.HW5103` | loads, but the file was established on 05.20 and the tool separates 04 from 05 |
| WTC-OB, software 05.xx | `WH05370`, not shipped | `08.w.ob.HW5103` (hw 5101 → `08..hc`) | covered for hw 5103 |
| Boiler's own controller at `f6` | type `57` + generation | none (`wwst`) | **missing**; the tool reads it through the boiler's memory map |
| System manager's heat control at `f6` | type `00`/`01` | none | missing |
| System manager at `15` | manufacturer `50` | `15.w.ka` (no SW) | covered for 66xx; **also loads for a solar module or any other Weishaupt device at `15`** (for example the `4241;5100` device) |
| Solar controller module WCM-SOL | type `04` at `15`/`f6` | `15.w.ka` | **wrong file possible**; no definition |
| WRSol (other manufacturer) | not known to the tool | `tem/15..wrsol.SW2522`, `tem/fc..wrsol.SW2422` | covered by our own work |
| FS 2.0 at `35`/`75`/`f5` | sw `27`/`72`/`23`, type `02` | `35.w.fs1`, `75.w.fs2`, `f5.w.fs3` (no SW) | covered (established on 2726) |
| FS 2.0 at `1c`/`3c`/`7c`/`fc`/`24` (#4–#8) | as above | none | missing |
| FS 1.x (sw 96xx) at `35`/`75`/`f5` | sw `96`/`67`/`66` | the FS 2.0 files | **wrong file possible**: same ebusd identification, other window and registers in the tool |
| Remote control (sw 26xx) at `35`/`75`/… | sw `26` | the FS 2.0 files | **wrong file possible** |
| Heat-pump room unit (sw 8002) at `35` | not known | `35.w.fs1` | **wrong file possible** ([heatpump-room-unit-8002.md](heatpump-room-unit-8002.md)) |
| Heating module of the FS 2.0 family (sw 72xx, 23xx) at `50`–`57` | through the room unit | `50.w.em1` … `57.w.em8` (no SW) | covered (established on 7203) |
| Module of a remote control (sw 32xx) at `51`/`52` | through the remote-control window | the `em` files | **wrong file possible** |
| Module answering at a room-unit address (`3234` at `f5`) | module of remote control #3 | `f5.w.fs3` | **wrong file possible** |
| Hot-water module | through the room unit, at `05` | none | missing ([master-00-slave-05.md](master-00-slave-05.md): `05` on this installation is another participant) |
| Remote station (configuration `00` at `35`) | own entry | `35.w.fs1` | unknown; no identification on record |
| DDC (manufacturer `c5`) | at `15` | other manufacturer directory | out of scope |

**Where ebusd can load the wrong file.** The files without `SW` or `HW` in their name
(`15.w.ka`, `35.w.fs1`, `75.w.fs2`, `f5.w.fs3`, `50.w.em1` … `57.w.em8`) load for any Weishaupt
device at that address. At those addresses the tool tells several families apart by the
software byte: three room-unit families (FS 1.x, FS 2.0, remote control) and two module families.
ebusd cannot match a software range, so keying these files means one file per software version
(or per hardware, if the families differ there): a device of another family would then load no
file instead of a wrong one. The boiler files are keyed more narrowly than the tool (`SW1104`,
`SW0315`) or more broadly (`HW5103` across two software majors); the tool's key for the automats
is hardware bytes + software major.

## Seeds for the plan and for contributors

1. Room-unit and module files: keep FS 1.x, remote controls (26xx/32xx) and the heat-pump room
   unit (8002) off the FS 2.0 and module files (software in the file name, or a check in the
   file).
2. `15.w.ka`: key it to the system manager's software (66xx) so that a solar module or another
   device at `15` does not load it.
3. WTC-A generation 3 board 01: one file for all 03.xx (`HW0301`), once a contributor with 03.06
   confirms the reads of 03.15.
4. WTC-GB with other software (10.xx, 11.xx other than 11.04): ask for a scan and an EEPROM read.
5. WTC-OB 04.xx against 05.xx: the tool uses different tables; ask an owner of a 04.xx for the
   reads that established the 18-B file.
6. Boiler's own controller at `f6` (`wwst`): what it adds over `08`.
7. Types with no file and no data: WCM first generation, WTC-A 04.24 board 00, oil WTO, solar
   module WCM-SOL, room units #4–#8, remote station. Each needs a contributor.
8. Simulator: the WTC-OB profile with software 05 finds no symbol file in this build; a profile
   with a remote control at `35` and a system manager receives the automatic read and write.

## Not verified

- Static reading of one build. The build with the development menu (used on site and on the
  simulator) was not disassembled; its scan was seen to behave the same way on the simulator.
- The variant number from byte 5 and the two `50 08` requests to `08` were not traced.
- The fifth-boiler anomaly, the read address of a system manager whose software does not start
  with `66`, and the automatic write to a remote control are readings of the code only.
- Version tests on single items inside the windows were not followed.

## Date

2026-12-18.
