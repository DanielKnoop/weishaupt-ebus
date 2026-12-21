# Remote control WCM-FB: which room-unit registers its vendor form shows

## What

Which messages of the room-unit files `35.w.fs1` and `75.w.fs2` also fit a remote control WCM-FB
(software `26xx`), and how ebusd can tell it from an FS 2.0 room unit. The basis of the remote
control's hypotheses in `35.w.fs1` and `75.w.fs2` of the configuration fork (from 4.0.0 on the
condition that the scan answer gives hardware `0000`; up to 4.0.0-rc.3 in files of their own,
keyed `HW0000`), and of the comparisons in
[file-layout-proposal.md](../docs/file-layout-proposal.md). **Nothing was read on a remote
control.** The register list is the vendor service tool's, not a bus read.

## How it was established

1. **The remote control's register list.** The rows of device "remote control FB with module
   EM" in [register-candidates.csv](register-candidates.csv): the items the vendor tool's
   remote-control form creates, with register, type and factor
   ([vendor-software-analysis.md](vendor-software-analysis.md)). 45 single registers and five
   blocks of weekly programs (`5136`–`5234`, `5392`–`5490`, `5648`–`5746`, `5904`–`6002`,
   `6672`–`6770`, start and end in quarter hours).
2. **The room-unit files.** The messages of `35.w.fs1` and `75.w.fs2` (release 3.7.0 plus the
   3.8.0 commits on top), compiled to CSV. For each message: its register (from the ID of its
   `50 22` / `50 23` telegram), its type and its divisor.
3. **The comparison.** A message is kept when every register it reads is on the remote-control
   form with the same type and factor (a weekly-program slot: inside one of the five blocks; a
   value list counts as factor 1). Otherwise it is left out, with the reason.
4. **The file choice of ebusd**, read in its sources (`src/ebusd/scan.cpp`,
   `ScanHelper::loadScanConfigFile`; `src/lib/ebus/message.cpp`,
   `MessageMap::extractDefaultsFromFilename`; `src/lib/ebus/datatype.cpp`, the `PIN` type):
   - the identification is read as text up to its first byte `00`, and every character that is
     not a letter, digit or `_` is dropped: `57 20 20 20 20` and `57 02 00 18 00` both give `w`;
   - software and hardware are `PIN` (BCD, two bytes): `00 00` gives 0, `00 01` gives 1, and a
     byte `ff` gives 65535 (the replacement value), so `ff ff` and `ff 01` give 65535;
   - a file name's `SWxxxx` / `HWxxxx` must equal the device's value (0 to 9999); the score is
     the length of the matching identification only, and of two files with the same score the
     longer name wins.

   So a file `35.w.fs1.HW0000` matches a remote control (hardware `00 00`) and wins over
   `35.w.fs1`, while an FS 2.0 unit (hardware `ff ff`, 65535) matches only `35.w.fs1` (the
   layout up to 4.0.0-rc.3). A message condition on the scan's hardware (`[id_hw=0]`, from
   4.0.0) compares the same value: met for `00 00`, not for `ff ff`.

## Equipment

None on a bus. The identifications of remote controls on record are those of
[third-party-forum-and-repositories.md](third-party-forum-and-repositories.md), section 1:

| Address | Scan result | Installation |
|---|---|---|
| `35` | `;2621;0000` (empty ID) | WTC 15 (ulibeyer) |
| `35`, `75` | `;2633;0000` (empty ID) | two room units (J0EK3R) |
| `35`, `75` | `W ;2634;0000` | misc2000 |
| `35`, `75` | `W ;2635;0000` | J0EK3R in 2018; mwolle (`35`) |
| `51`, `52`, `f5` | `W ;3234;0001`, `;3233;0001` | modules of remote controls (misc2000, J0EK3R) |

Every FS 2.0 room unit and module on record answers hardware `ff ff` (`2724`, `2726`, `2730`,
`7203`, `2304`, `2305`), as does the FS 1.x unit `9634`; the system manager answers `ff 01`.

## Result

**Kept** as hypotheses of the remote control, 120 in `35.w.fs1` and 120 in `75.w.fs2`: `HeatDemandTemp` (2,
`UIN` tenths in our file and on the form), `OutsideMixedTemp` (2586), `DHWLegionellaDay` (257),
the settings `RoomNormalTemp` (5), `RoomSetbackTemp` (8), `RoomFrostProtectionTemp` (2580),
`GradientCurve` (270), `SummerWinterChangeOverTemp` (278), `SupplyMaxTemp` (40),
`SupplyMinTemp` (299), `DHWSetpoint` (19), `HolidayStartDay` / `Month` (283, 284),
`HolidayEndDay` / `Month` (286, 287), and every weekly-program slot of the two files.

**All read only.** The room-unit files write these settings and (`fs1`) the program slots; the
remote control's hypotheses read each with its precomputed checksum (`@ext`, the bytes of the
room-unit file's read line) and have no write line. A write enters there only with a remote control's
answer on record.

**In 4.0.0 (owner's decision, 2026-12-20, "Variante 09 02").** A remote control keeps what it
sees today: every message of `35.w.fs1` / `75.w.fs2`, writes included. Up to 4.0.0-rc.3 that was
a copy of each file keyed `HW0000`; from 4.0.0 (owner, 2026-12-21) the remote control loads the
room-unit file itself, as an FS 2.0 does, and the 120 registers above are messages of that file
on the condition that the scan answer gives hardware `0000` (ebusd v26.1, stock and fork, in scan
mode with injected answers: an FS 2.0 lists none of them without `find -a`, a remote control all
120; the workbench's scan-selection check and test bench assert both). The registers are
hypotheses: each read with the service `09 02` (the one the
third-party record gives for the `26xx` units, below, "Not verified"), named `Fb<name>` (the
room-unit message's name with `Fb` in front), read only, at the ebusd level `NOT_YET_CONFIRMED`,
so that only a client granted that level sees it. `09 02` is another ID than the public `50 22`
read of the same register, so ebusd keeps both. One record per register in
[hypotheses/test-channel.toml](../hypotheses/test-channel.toml), batch 5, `h300` to `h419`, each
for `fs1` and `fs2`; each says that no answer of a remote control is on record.

**Left out**, with the reason:

| Message (register) | Reason |
|---|---|
| `SwitchOnRuntime` (272) | factor 1/15 on the form, ×15 minutes in our file |
| `SupplyHCSetTemp` (4), `RoomTemp` (17), `RoomSetpointTemp` (18), `FloorDryingTemp` (2579, `fs1`), `BoilerMCBoostTemp` (273) | unsigned on the form, signed in our file |
| `HolidayStartYear` (285), `HolidayEndYear` (288), `HolidayStart`, `HolidayEnd` (grouped reads that include them), `HolidayTempLevel` (317), `ControlVariation` (321), `FrostProtectionLimitTemp` (702) | not on the form; settings that `fs1` writes |
| `OutsideTemp` (12), `OutsideWeightedTemp` (2572), `RoomThermostatTemp` (2589, `fs1`), `HeatingCircuitType` (2419), `OperatingMode` (274), `VersionMajor` / `Minor` (409, 410), the hot-water and legionella values (35, 650, 385, 2481, 1415), summer time (64990–64993), clock (289–294), fault log (2970–2979) | not on the form |
| `PowerDemand` | a passive telegram of the room unit, not a register; not known for a remote control |

A register that is not on the form may still exist on a remote control: the form shows what
the vendor chose to show. Left out means not established, not absent.

## Write refused where the file has no write line (simulated bus, 2026-12-18)

On the simulated bus of the test bench (`scripts/busim.py`, profile
`wtc25a-0216-two-fb-modules`, `--scanconfig=35`), never a real device, with the CSV tree of the
fork branch `file-layout`. ebusd scanned `35` as `ID=W;SW=2634;HW=0000` and loaded
`kromschroeder/35.w.fs1.HW0000.csv`; `find -w -c fs1` answered `ERR: element not found`.

| Command | stock `john30/ebusd:v26.1` | fork `v26.1-weishaupt.2` |
|---|---|---|
| `write -c fs1 RoomNormalTemp 20` | `ERR: element not found` | `ERR: element not found` |
| `write -s ff -c fs1 -h 35502305880500c800` (as the integration writes) | `ERR: element not found` | `ERR: element not found` |
| `write -c fs1 -h 35502305880500c800` | `ERR: element not found` | `ERR: element not found` |

The simulated adapter counted no request from these commands (1 before, 1 after: the scan's).
Control, fork build, profile `two-wtc-gb-manager-two-em` (FS 2.0, `35.w.fs1` loaded): the same
`write -c fs1 RoomNormalTemp 20` went to the bus (requests 1 before, 4 after; `ERR: read
timeout`, the simulated unit does not answer writes). So ebusd refuses a write to a message its
loaded file has no write line for, before sending anything.

## Not verified

- No remote control was read. A register on the form with the same type and factor is
  assumed to mean the same as on the FS 2.0 unit; its name on the form agrees in every kept case.
- The service and the address. The form's rows give no `read_at` (the FS 2.0 rows say `unit`
  or `module`), so whether the vendor tool reads these registers at `35` / `75` with `50 22`,
  or at the module address, is not on record. No `50 22` answer of a `26xx` unit is on record.
  The third-party record says the opposite of an assumption here: room units of the `26xx`
  software are read with `09 02` / `09 03` (EEPROM by address and length), not `50 22`
  ([third-party-forum-and-repositories.md](third-party-forum-and-repositories.md), section 7).
  J0EK3R's `09 02` reads at `35` (a `2633` unit) are counted there without their bytes. So these
  files may read nothing on a remote control.
  J0EK3R's posts in the FHEM thread (msg540892, msg541352, msg542282, December 2016, when the
  units at `35` and `75` of that installation were `2633` remote controls) say these units answer
  `09 02` reliably only from source `ff` or `00`; they quote no request or answer bytes, so they
  support the read service but give no answer to decode.
- Write acceptance (the source byte `0xff`, the ranges) is an FS 2.0 observation; it is why the
  files are read only.
- The doc comments are copied from `35.w.fs1` / `75.w.fs2`, so the metadata needs no new label.
  Some of them say what was seen on FS 2.0 units (for example a setting seen to be the one of
  room unit 1); on a remote control they are not verified.
- Remote controls with an empty ID (`;2621`, `;2633`) match no `w` file, before and after this
  change: ebusd loads nothing for them.
- The module of a remote control at `51` / `52` keeps `51.w.em2` / `52.w.em3`; the module that
  answers at `f5` still loads `f5.w.fs3` (see the proposal).

## Date

2026-12-18.
