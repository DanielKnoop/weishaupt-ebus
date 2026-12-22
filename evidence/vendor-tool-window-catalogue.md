# Vendor service tool: what each window reads, from its code, checked against the simulator

## What

A catalogue, window by window and tab by tab, of what the vendor's diagnosis program reads
from the bus: the target address, the service, the registers or memory bytes, and per field
its parameter number, type, factor, unit, limits and value list. It is checked against every
request the tool sent to the simulator on 2026-12-18, and each entry is marked against release
3.8.0 of the fork, against the records, and with what would settle it.

Data: [vendor-tool-window-catalogue.toml](vendor-tool-window-catalogue.toml) (16 windows,
3 153 fields, 9 write behaviours; its header explains every key). **Nothing here is a
definition** (rule 3). The tool asking for a register proves what the tool shows, not what a
device answers or what a value means.

The marks below are those of release 3.8.0. Re-marked against release 4.0.0 and the hypotheses
on 2026-12-22: [vendor-tool-window-catalogue-2026-12-22.md](vendor-tool-window-catalogue-2026-12-22.md);
every write path of every window: [vendor-tool-write-paths.md](vendor-tool-write-paths.md).

Purpose: the two ways of learning from the tool help each other. The code lists every window
at once, including windows of devices this installation lacks; the simulator shows the exact
telegrams and the tool's side effects, but each batch costs the owner's time. With the
catalogue, a batch only has to confirm a sample (section 5).

## How it was established

- **From the code, without running anything.** The items of each window were decoded earlier
  from the installer build 5.5.19 (one constructor call per value shown: register or firmware
  symbol, type, factor, offset, limits, value list, the tab the control sits on;
  [vendor-software-analysis.md](vendor-software-analysis.md)). They are regrouped here per
  window and tab. The window each device opens, and so the symbol files of each boiler window,
  follow the scan rules read in the code ([vendor-tool-bus-scan.md](vendor-tool-bus-scan.md)). Firmware symbols are resolved in every symbol file that opens the
  window, with the rules of the analysis record.
- **Target of a register item.** Each item reads at the address of an object of the window,
  not at a fixed address. The role of each object (the unit, its second circuit, its module,
  the module of its second circuit) was matched against the addresses the tool asked on the
  simulator: for the room unit at `35` with two circuits, `75` and `51`; for the one at `f5`
  with a heating module, `52`; for the "Sim FS" entries with a hot-water module, `05`. Two
  literal targets of the code were never seen asked (`f1`, and one item of the solar window).
- **Against the simulator.** The simulator's logs of 2026-12-18 (`out/toolsim/toolsim-*.log` of
  the simulator's work tree: the first session, the re-test, batches 1 to 5 on the profile
  `two-wtc-gb-manager-two-em`; the later `wtc-ob-alone` log holds only a bus scan and is left
  out). Every request was decoded: `07 04`, `09 02` (both byte-count forms), `09 03`, `50 22`,
  `50 00` with its memory items. 1 019 distinct requests (address, service, register or memory
  byte), 548 of them register reads.
  The simulator records are
  `vendor-tool-simulator-2026-12-18.md` and `vendor-tool-writes-room-unit.md`, on the same
  branch.
- **Against the fork.** The compiled CSV of release 3.8.0: a register is "defined" when a file
  of that address reads the same register (`50 22` or `09 02`); a memory byte when a `50 00`
  read of the boiler file covers it. Release 3.8.0 was built from `weishaupt` at `8945928`, which
  is still the head of that branch: no definition has been added since.
- **Against the records.** Each bench profile is loaded as the simulator loads it: the readings
  of [fixtures.toml](fixtures.toml) for its circuits, and the simulator's tool readings
  (`bench/toolsim-readings.toml`, simulator branch). "Record" means one of these holds the
  answer's bytes.
- The generator reads vendor-derived files and stays outside the repository, with them
  (`out/vendor-analysis/`). No vendor file, caption or range text is copied: meanings and value
  lists are our glosses; what could not be glossed is left out or shown as `(not glossed)`
  (44 list entries); range texts are kept only as numbers and parameter references; vendor unit
  abbreviations are given in English (rpm, points), and `KW` of two solar fields is kept as
  shown because it may mean kW or a calendar week.

## Equipment

None on the bus. The installer build of the program (hash in the analysis record), its 36
symbol files, release 3.8.0, the bench profiles of this repository, the simulator's logs.

## 1. The windows

| Window | Opened by | Fields | On the installation | Bench profiles with the device |
|---|---|---|---|---|
| system manager (KA) | `15`, type `00`/`01` | 197 | yes, `15` | the three profiles of this installation |
| solar controller module (WCM-SOL) | `15`, type `04` | 83 | no | none (the WRSol is another device, unknown to the tool) |
| room unit FS 2.0, #1–#8 | `35 75 f5 1c 3c 7c fc 24`, software `27 72 23` | 355 | yes, `35` (two circuits) and `f5` | this installation's, `report-issue-9`, `wtc-ow-0410-fs`, `wtc15a-1200-em2305`, `wtc-ob-5101-w4241-fs-em` |
| room unit FS 1.x, #1–#8 | same addresses, software `96 67 66` | 333 | no | `wtc25a-0315-wrsol*`, `wtc32-0424-two-fs-em` |
| remote control FB, #1–#8 | software `26` | 255 | no | none |
| boiler, generation 5 (R5) | `08`… hardware `05` | 179 | yes, `08` and `18` | the three profiles of this installation |
| boiler, first generation | hardware `01`, size 15–32 | 318 | no | none |
| boiler WCM 45/60 | hardware `01`, size 45/60 | 213 | no | none |
| boiler, board 362 | default branch | 214 | no | `wtc15a-0315-fs`, `wtc25a-0315-wrsol*` |
| boiler, board 363 | hardware byte 9 `50` | 211 | no | none |
| boiler, boards 364/366/367 | hardware `03`/`04` | 272 | no | `wtc15a-1200-em2305`, `wtc32-0424-two-fs-em`, `wtc45a-1200-fs` |
| oil boiler WTO | hardware `50` | 244 | no | none (`wtc-ow-0410-fs` has only its controller at `f6`) |
| oil condensing boiler WTC-OB | hardware `51` | 202 | no | `wtc-ob-alone`, `report-issue-9`, `wtc-ob-5101-w4241-fs-em` (all software 05: symbol file not shipped) |
| system heat control at `f6` (KA-WST) | `f6` | 34 | yes | every profile with `f6` |
| two windows of the development menu | menu only | 43 | — | — |

The hot-water module (`05`) and the heating modules (`50`–`57`) have no window of their own:
they are read from the tabs of a room unit or remote control (the "module" targets of the
catalogue). Room units #4–#8 are the same windows at `1c 3c 7c fc 24`, with their modules at
`53`–`57`.

**Tabs.** Most boiler windows place their fields in grids built at run time: the tab of those
fields is "not resolved" (all fields of the board-363 and WTC-OB windows, most of the first
generation and WCM 45). The system manager's window has 135 of its 197 fields in that case; for
these the catalogue gives the steps of batch 5 that asked for them, which name the tab.

## 2. Cross-check with the simulator

**Every register the tool asked of a room unit, a module, the system manager or `f6` is an item
of the catalogue**, at the target the catalogue gives, with three exceptions that are not
items but routines of their own. The check is strict: a read at an address is matched only
against the window that the profile's device at that address opens, and only against the role
whose address it is on the installation (`35` unit, `75` circuit 2, `51` module circuit 2 of
`35`, `f5` unit, `52` module of `f5`, `15` system manager). The "Sim FS" steps are matched
against the window each one emulates (FS 1.x for "sim fs1", FS 2.0 for the others), at `f6`
as unit and at `05` as module. Of the 548 register reads, 528 match that way; the 20 others are
the first two routines below. Register 3 at `f6` matches only in the "Sim FS" steps:

| Request seen | Where | Routine |
|---|---|---|
| `09 03` of 2970 = 0…9, then `09 02` word form of 2971–2979 | room units `35`, `f5` | History tab: selector, then the entry (code and simulator) |
| `50 22` of registers 1 and 410 | boilers `08`, `18` | Statistic tab of the boiler window (simulator; routine read in the analysis record) |
| `09 02` of register 3 at `f6`, outside the "Sim FS" steps | system heat control | not traced (seen whenever the tool runs, and in the KA-WST step) |

**Boiler memory (`50 00`)**: of the 228 bytes asked of `08` (the same for `18`), 127 are bytes of
an item of the R5 window (with the EEPROM address of the installer parameters). The other 101
belong to block reads that are not items:

| Bytes asked, not an item's | Tab | Why |
|---|---|---|
| EEPROM `0x02`–`0x18` | Manufacturer | the manufacturer parameters are RAM symbols whose EEPROM copy is not the `-0x90` mirror of the installer parameters: the tab's 34 fields resolve to RAM addresses the tool never asked. Their EEPROM address is open. `0x18` is the check byte |
| EEPROM `0x2a`, `0x34`, `0x39`–`0x3a`, `0x3d`–`0x3e`, `0x46`, `0x4f`–`0x51` | Parameters | the tool reads the whole block `0x1b`–`0x51` in pieces of 12, gaps and check byte included |
| EEPROM `0x1bc`–`0x1bd`, `0x1d8`–`0x1d9`, `0x1dc`–`0x1e5` | Statistic | whole block `0x196`–`0x1ed` in pieces of 10 |
| EEPROM `0x200`–`0x231` | Error history | a routine of its own: six entries with their snapshots |
| EEPROM `0x304`–`0x306` | Statistic | service counter (on record since, in the tool readings) |
| RAM `0x65` | Manufacturer | read with `0x21`, `0x25`, `0x6a` and XRAM `0xb2`; not an item |

**Catalogue entries the simulator never triggered.**

- *Windows of devices the simulated installation lacks*: all of them (2 388 fields, the development windows included). The bench
  batches 2–4 (`wtc25a-0315-wrsol`, `wtc32-0424-two-fs-em`, `wtc45a-1200-fs`) were not run and
  `wtc-ob-alone` was started without a window opened: "never triggered" there means "not run
  yet", not unreachable.
Two kinds, marked apart in the catalogue. *Tab opened, not asked* (`simulator = "tab opened,
not asked"`): another field of the same tab was asked at that address, this one was not, so the
tab's code skipped it on this installation and its target is inferred, not confirmed. *Tab not
opened* (`simulator = false`): no field of the tab was asked there; nothing is known beyond the
code.

- *System manager*: 15 of 197, all "opened, not asked" (registers 11, 307, 410, 64972–64974,
  64982–64984 and repeats, in the Engineer tab and in the tab not resolved).
- *Room units* (`35`, `f5` and their targets): 266 of 672 marks. *Opened, not asked*: 67. Most
  are the module part of the Engineer tab of circuit 1 (registers 273, 282, 303, 304, 443, 444,
  1556, 2204–2210, 2560, 2578, 2651, 3105 at `35` and `f5`, 399 and 3103 at `35` and `52`: the
  tool asked the same registers at `75` for circuit 2), with registers 3, 14, 15, 83, 100, 1257
  of the process values, 19, 128, 650, 2418 and 64990–64993 of the User tab, 1710 and 1711 of
  the Engineer tab of circuit 2 and 1257 of the configuration tab. *Inferred*: the Engineer
  circuit-1 tab reads its module part only when the unit has a heating module on circuit 1.
  *Tab not opened*: 199 (the hot-water and circulation programmes of both units, the Engineer
  hot-water tab and the others not run).
- *Boiler R5*: 65 of 179. *Tab not opened*: 55, the process values the tool takes from the
  cyclic telegrams without asking (21, as on the real bus) and the 34 Manufacturer fields
  (above). *Opened, not asked*: 10, the 7 fields placed at run time (their tab is not resolved)
  and `SecBrOff`, `TWWSOLL_HS`, `PUHZPWM`.

## 3. Against the fork and the records

Per target address on the installation (a field read at two targets counts twice):

| Window | Marks | Defined in 3.8.0 | Record holds the bytes | Asked on the simulator | To settle |
|---|---|---|---|---|---|
| system manager `15` | 197 | 65 | 62 | 182 | 132 by a read-only ebusd read: 118 with the target confirmed by the simulator, 14 inferred (tab opened, not asked) |
| room units `35`/`75`/`51`, `f5`/`52` | 672 | 527 | 529 | 406 | 145 by a read-only ebusd read: 72 confirmed, 53 inferred, 20 in tabs not opened; 2 already have bytes on record without a definition: registers 296 (building construction) and 306 (reduced operation) at `35`, Engineer tab of circuit 1 |
| boiler R5 `08` | 179 | 129 | 115 | 114 | 50 by a read-only ebusd read: 7 confirmed, 7 inferred, 36 in tabs not opened (34 of them need the Manufacturer block's EEPROM address first) |
| system heat control `f6` | 34 | 0 | 0 | 0 | the symbols apply only when `f6` is a boiler's own controller: contributor's read |

Devices this installation lacks: every field is "contributor-read".

- **Same number, other type.** For the FS 1.x window, 263 of 333 fields have a register number
  that 3.8.0 defines for the FS 2.0 files at `35`/`75`/`f5`; for the remote control 231 of 255;
  for the solar module 23 of 83 against the system manager's file. Not evidence for that type:
  a contributor's read of one register per tab would tell whether the numbering is shared.
- **WTC-OB.** 23 of the window's 24 register items are read by `08.w.ob` (3.8.0); 8 have bytes
  on record (two bench profiles). Its 178 symbol items cannot be resolved for the known OB
  devices: they report software 05, whose symbol file the build does not ship.
- **Boards 362 and 364/366.** The fork reads them (`08.w.ga315`, `08.w.ga12`) as EEPROM blocks,
  the windows' symbols are RAM addresses, and the RAM-to-EEPROM mirror is established only for
  `WH11928`. So no field matches yet; establishing the mirror of `0003362` and `0012366` from
  their constant lists would let these two windows be marked like the R5 one.
- **Panel comparison.** 675 fields carry a value list or a bit mask (`panel` in the marks): a
  register's number and scale can come from a read, its value list only from a display beside
  it, or from a manual page.

## 4. Writes

The `[[write]]` entries of the catalogue, by source. From the code: the range check over the
whole tab before any room-unit Write; the History selector writes (room unit, system manager,
solar module) and the yield selectors of the solar module; the 120-second timer that reads
register 40 of a remote control at `35` and may write it back. From the simulator: the
programme, User and Engineer circuit-1 writes of the room unit, including the holiday dates set
to 0 and the fields that read `0x8000` written with the tool's own values. Boiler windows: no
write traced or pressed. None of these may be copied by a writer of ours
(`vendor-tool-writes-room-unit.md` on the simulator branch, its list of write behaviours
never to copy).

## 5. How the simulator can use the catalogue

1. **Expected requests per tab.** Each tab has `expected` (register windows: target role,
   service with whether it was observed or is inferred, and registers) or
   `expected_memory_WH11928` (R5). The WTC-OB window's service is unknown: the fork reads its
   registers at `08` with `50 22`, the tool was never seen reading them. For a profile, replace the roles by addresses
   (unit, unit + `0x40`, `50` + n − 1 or `05`, as in the header) and the symbol addresses by
   the device's symbol file. A batch step then only checks that the log of the step asked the
   expected set, and lists what it asked beyond it (a routine, or a build difference). A sample
   of one tab per window is enough to confirm the targets; the rest is covered by the code.
2. **Coverage before a batch.** With the profile loaded, the expected registers that no record
   holds are exactly what `toolsim_report.py --coverage` will list after the batch: the list of
   reads to ask a contributor for can be written before the owner runs anything, and batches
   2–4 reduce to opening each window once to confirm the targets.
3. **What only the simulator can show** stays in the batches: side effects of a Write (which
   extra fields are written), the routines that are not items (History, Statistic, Error
   history, the Manufacturer block), and the screens' handling of `0x8000`.

## Not verified

- The catalogue comes from the installer build; the simulator ran the build with the
  development menu. The development build asked nothing beyond these items on the windows that
  were opened; that does not show the two builds' items are the same, and the windows not
  opened are not compared.
- The targets "module-circuit2" and "circuit2" of two literal items rest on one observation each.
- The tab of the fields placed at run time, and the services of the WTC-OB window; the `09 02`
  service of the FS 1.x, remote control and solar module windows is inferred.
- The EEPROM address of the R5 Manufacturer parameters, and the RAM-to-EEPROM mirror of every
  symbol file other than `WH11928`.
- That the solar module window reads at `15` or at `f6`.
