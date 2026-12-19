# Vendor service tool writes compared with ours (code and definitions, 2026-12-19)

## What

What each Write-type button of the vendor's service tool (WCM-Diagnose 5.5.19) sends, read in its
code, set against the write messages of release 3.8.0 and the bounds the bridge enforces
(metadata asset 3.8.0, bridge 0.4.6 in add-on 0.5.1). Nothing was run: this is the input of the
write batches of [docs/vendor-tool-write-tests.md](../docs/vendor-tool-write-tests.md), which
check it on the simulator. Earlier simulator results:
[vendor-tool-writes-room-unit.md](vendor-tool-writes-room-unit.md).

## How it was established

- **The tool's frames.** For each button handler of the system manager, solar module and room
  unit windows, the service the handler puts into its send object (`[+0x50]`, `[+0x51]`), read in
  the disassembled program (vendor-analysis, outside the repository). The fields, their registers,
  type, factor, offset and limits come from the per-window catalogue of the tool's code
  (`evidence/vendor-tool-window-catalogue.toml`, branch of the catalogue session).
- **Ours.** Every `w` line of the release CSV for `15`, `35`, `f5`, `75`, `51`, `52`; register
  from the message id (`<check> <lo> <hi>`), type, divisor and range; the bridge's minimum,
  maximum, step and linked bound from the metadata asset.
- Joined by device address and register. A field the tool shows from a template range (from the
  value of another parameter to that of a third) is compared on its static bounds only.

## The tool's write paths

| Window | Buttons that write | Service | Notes |
|---|---|---|---|
| Room unit FS 2.0 (`35`, `f5`) | Write of User, Engineer HC1, Engineer HC2, Engineer DHW, the five programmes | `09 03` | observed on the simulator for User, Engineer HC1 and the programmes |
| same | History Read | `09 03` 2970 = 0 … 9 | a write behind a Read button; observed |
| same | Reset history | `09 03` | erases the unit's fault history: never in a batch |
| same | Activate / Deactivate | `09 03` register 2595 (`0x0a23`) = 1 / 0 | changes what the unit does; never in a batch |
| System manager (`15`) | Write of Parameters, DHW programme, circulation programme, heating-circuit and DHW module parameters | `09 03` | not yet observed |
| same | History Read | `09 03` 2970 | code only (batch 5 step 45 not run) |
| same | Reset history | `09 03` | never in a batch |
| Solar module | Write of HC, DHW, A parameters; History Read; daily and monthly yield Read | `09 03` | the yield Reads write 1640 / 1620 = 0 first; no solar module the tool opens on any bench installation (the WRSol answers manufacturer `10`) |
| Boiler automat (`TFrmWCM`) | Service, FS, Menu, Io-parameter Write; Statistic and History Clear | see the boiler section | traced through the send layer |

All `09 03` writes: `ff <unit> 09 03 04 <reg lo> <reg hi> <value lo> <value hi>`, no check byte.
Ours: `ff <unit> 50 23 05 <check> <reg lo> <reg hi> <value lo> <value hi>` (source `ff`; `31`
for the programmes), check = CRC-8 polynomial `0x5C` over the four bytes. Same register, same
value bytes: the two differ by service and check byte only.

## Findings: our writes against the tool's fields

Of 124 writable messages per room unit (`35`, `f5`), 105 are the programme slots: the join matched
their registers only, and their bytes were matched on the simulator (batches 1 and 2,
[vendor-tool-writes-room-unit.md](vendor-tool-writes-room-unit.md)). Of the 19 others, 12 have the
tool's register, type, scale and bounds; the system manager 10 of 17. The others:

| Device | Our message (register) | Ours (definitions and bridge) | The tool | Weight |
|---|---|---|---|---|
| `15` | CalorifierSwitchDiff (64994) | SIN /10, 1–20 K step 0.5 | UIN ×0.1, 2.0–7.0 K (Engineer, P342) | **we allow values the tool refuses** (7.5–20 K) |
| `35`, `f5` | FrostProtectionLimitTemp (702) | SIN /10, −20…0 step 0.5 | a list: off, 0, −1 … −20, stored as signed tenths, off = `+10` | same encoding; we cannot write "off", and allow half degrees the list has not |
| `35`, `f5` | RoomFrostProtectionTemp (2580) | 4–16 fixed | 4.0 up to the setback temperature (P113) | the tool links it below the setback temperature, the bridge does not |
| `35`, `f5`, `75` | SummerWinterChangeOverTemp (278), BoilerMCBoostTemp (273) | UIN / SIN | SIN / UIN | sign only; no negative value in either range: no effect |
| `15` | DHWSetpoint (19), LegionellaSetpoint (1415) | 40–60, 40–80 | 8.0 up to other parameters | ours narrower: no risk |
| `15` | ChangeOverTime (65004) | 0–250 h | 0–400 h | ours narrower |
| `35`, `f5` | RoomNormalTemp (5), SupplyMinTemp (299), DHWSetpoint (19) | fixed ranges, linked above setback / below SupplyMax | static 4–35, 8–85, 8–85, linked as ours | ours narrower, same links |
| `15` | DHWLoadTime (384) | minutes, 0–180 step 10 | list off, 10 … 180 min, index = value × 0.1 | same encoding |
| `15` | LegionellaCirculationTime (2481) | seconds, 180–1200 step 60 | factor 1/15, offset −2 (a list index) | encoding to check on the simulator: does 600 show as 10 min? |
| `15` | SupplyMaxTemp (40) | writable | not in the manager window | no counterpart |
| `75` | the holiday dates (283–288), SwitchOnRuntime, FrostProtectionLimitTemp, RoomNormalTemp, DHWSetpoint | writable | not in the tool's second-circuit tab | the tool writes them at `35` only (W7, 2026-12-19: one `09 03` per register, our register and value bytes): our writes to `75` have no vendor counterpart |
| `51`, `52` | RoomNormalTemp, RoomSetbackTemp, RoomFrostProtectionTemp, GradientCurve, SummerWinterChangeOverTemp, SupplyMax/MinTemp | writable on the module | never written on the module | the tool writes these at the room unit; on the module it writes other registers (1710, 3103, 399, 384, 320, 1193, 2661, 128), none of which we write |
| `35`, `f5` | OperatingMode (274) | read only | written (`09 03`), values 1, 3, 4, 5, 11–14 | the most used user write of the tool is not ours |
| `35`, `f5`, `75`, `50` | ErrorId (2970) | read only, named as an error id | the History tab's selector, written 0 … 9 | our reading shows the selector's position, not a fault: name and meaning to check |

The bridge's guard ([settings-writes.md](settings-writes.md)) adds what the tool lacks (rate limit,
read before write, one register per write); the tool adds what the bridge lacks only for 2580
(the link below the setback temperature) and 64994 (the 7 K ceiling).

## The boiler windows: memory writes, master to master

Read in the code of the first-generation boiler window (`TFrmWCM`), with its send layer followed
to the bus call; addresses illustrated with that generation's symbol file. Instruction addresses
in the trace (vendor-analysis, outside the repository).

- **Frame.** `QQ <master> 50 01 NN <check> <groups>`: sent master to master to the automat's own
  master address (`03` for the automat at `08`, the slave address − 5), acknowledged only, no
  answer data. Check byte: CRC-8 polynomial `0x5C` over the groups, as in `50 00`. Groups as the
  read items, with the values after the address: `<count−1 in the high nibble | area> <low>
  <value> …`; `05 <high>` sets the high address byte (the reads use `06`). Areas 1 RAM, 2 EEPROM,
  3 XRAM, and 4 and 6 (not seen in reads). At most seven bytes after the check byte: a longer list
  is split over several telegrams. The tool's own source address for these was not found; that the
  target is the master address is inferred from the code's address comparisons. Example: EEPROM
  `0x45` = `0x64` is `QQ 03 50 01 04 48 02 45 64`.
- **What is written.** The Service, Menu, Failsafe and Io-parameter Writes write only the bytes
  that differ from the last read, plus the block's check byte, which the tool recomputes; Service
  and Menu also write each changed byte to its RAM copy. When nothing differs, a confirmation
  dialog offers to write the whole block. Every field is range-checked first: a field out of range
  is either refused or silently set to its minimum or maximum. Menu reads two RAM values of the
  automat first (maximum flow setpoint, heating hysteresis) and refuses its first field above
  their difference; Service checks the limits between P18, P30–P32, P36, P42, P43 and refuses a
  P12 address that is not the connected automat's. Failsafe needs the vendor's hardware key, and
  writes that key into EEPROM with every failsafe write. No read-back after any write.
- **Clear buttons.** Statistic Clear and History Clear write zeros over a whole EEPROM range
  (the statistics, 64 bytes on one firmware; the fault history), **without a confirmation
  dialog**. The Io setpoint button writes five bytes (three EEPROM, one RAM, one XRAM).
- **Load and Save all** do not reach the bus (a file only).
- **The WTC-OB window** writes registers with `50 23` (`<check> <reg lo> <reg hi> <value lo>
  <value hi>`), as ebusd does; the oil boiler window (`TFrmWTO`) uses the same `50 01` layer as
  the gas boilers. The tool has no device file for the WTC-OB 05.20 of the bench, so neither can
  run there.
- **The generation-5 automat (WTC-GB, symbol files `WH*928`).** Its symbol file has no
  first-generation menu-block names; its end-user fields are EEPROM `0x300`–`0x303`
  (flow setpoint, setback, DHW setpoint, summer/winter), check byte `EEA_MAINPARACRC` at `0x304`,
  and the two RAM values the Menu Write reads are at `0xab` and `0xad`. Its window is
  `TFrmWCM_5` (the only class that looks up these names). Its End user Write checks the fields
  against the maximum and minimum flow setpoints and the hysteresis, named by their RAM symbols
  (`MAXTVSOLL`, `MINTVSOLL`, `HZ_HYS`) but read on the bus as EEPROM `0x1b`–`0x1d` (P31, P30, P32), computes the check
  byte of `0x300`–`0x303` into `0x304` with the same routine as the older blocks, and writes only
  the bytes of `0x300`–`0x304` that differ from what it read, with no RAM copy; when none differs,
  a confirmation offers to write all five. Read in the code, 2026-12-19. On the real bus the same
  day this tab could not be used: the window's setup fails at its DHW row (an access violation,
  also seen on the simulator), and the tab then stops on an empty field; no write was sent.

**Against ours.** The release writes no boiler memory (no `w` message for `08`, `18`, `38`, `78`
beyond the registers of `08..hc`), so there is no frame to compare. For the assistant and the
bridge this adds two behaviours never to copy: a write of a whole block when nothing changed
(behind one confirmation), and a Clear that erases a history without asking.

## What this does not prove

Read in the code and the definitions: no frame here was sent. Which bound is the device's own
(the tool's, the manual's, ours) is settled by neither; the CalorifierSwitchDiff range 1–20 K comes
from the system manager manual (vendor code 562), where the tool stops at 7 K.

## Confirmed on the simulator, 2026-12-19

Batches W1–W3 ([vendor-tool-write-tests-2026-12-19.md](vendor-tool-write-tests-2026-12-19.md)):
register 5, 702 and 64994 write with the value bytes of ours; "off" of 702 is +1.0, outside our
range; the tool's range for 64994 is 1.0–7.0 K (the difference with ours is the upper bound only);
2481 is seconds, as ours. Behaviours never to copy, added: a whole-tab Write of the room unit puts
"no value" over a setting it read (296); the manager's Write sends a default ("Standby") for an
operating mode it could not read.
W5 confirmed 2970 as the history selector (written 0–9, left at 9, also when a History tab is only
opened); our `ErrorId` reading shows the selector's last position.
