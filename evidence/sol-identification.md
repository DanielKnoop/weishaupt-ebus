# sol — WRSol solar controller: identification and file selection

## What

`tem/15..wrsol.SW2522` (fork, `src/tem/15..wrsol.SW2522.tsp`; from 3.4.0, named `15..sol.SW2522`
with circuit `sol` up to 3.6.x: section "Circuit wrsol") defines eight values of
the Weishaupt WRSol 2.0 solar controller, software 2522 (display version 2.51), read with
service `09 00` at slave `15`: section "Registers" (seven from 3.4.0, the pump speed from the
release after 3.7.0: section "Pump speed"). It is selected for software 2522 whatever
the device ID (section "Selection by ebusd") and holds no identification read: releases 3.1.0 to
3.2.1 shipped a file of that name with the identification read `Id` (`07 04`) only, which ebusd
refused on every installation after a scan (section "Refused after a scan"), and 3.2.2 to 3.3.x
shipped none.

The archives carry the file under `tem/` (the folder ebusd searches for manufacturer TEM), the
fork's own TEM files only; upstream's `tem/` files are not shipped (its `tem/15.tsp`, a heat
pump, is not compiled upstream either).

From 3.7.0, `tem/fc..wrsol.SW2422` (fork, `src/tem/fc..wrsol.SW2422.tsp`) defines the same
seven values (eight with the pump speed, from the release after 3.7.0) for the WRSol at internal version 2.40 (software 2422, slave `fc`, master `f7`), at
the addresses of the vendor's RAM map for that version. **That file rests on the vendor document
and the 2522 display comparison; no unit with software 2422 has been read next to its display**
(section "Software 2422 file").

## How it was established

**Scan answers.** Two WRSol with the same software and hardware, two device IDs:

| Address | Answer (`MF;ID;SW;HW`) | Equipment stated | Source |
|---|---|---|---|
| `15` (master `10`) | `TEM;19146;2522;1112` | WRSol 2.0, version 2.51, with a WTC 25-A automat 3.15, WCM-EM, WCM-FS (`ThomasPietrzak`) | `aghulas/weishaupt-ebus#8`, scan and `ebusctl info`, 2026-12-16 |
| `15` | `TEM;17929;2522;1112` | WRSol (taschenorakel) | FHEM forum msg1321480 (2024-10-01), in [third-party-forum-and-repositories.md](third-party-forum-and-repositories.md), section 1 |
| `15` | `TEM;WRSOL;0201;6521` | WRSol 2.1 (Spassat35i) | msg749385, same record |
| `fc` | TEM, software `2422` | WRSol (DanielKnoop, WRSol 2.40 in their file) | same record |
| `06` (master `01`) | `TEM;WRSOL;0201;6521` (as ebusd logs it: `read scan config file tem/06..sc2.csv for ID "wrsol", SW0201, HW6521`) | WRSol 2.1, with a WTC, a WCM-FS at master `70` and a module at `51` (`nokia001`) | [john30/ebusd-configuration#9, comment of 2024-11-22](https://github.com/john30/ebusd-configuration/issues/9#issuecomment-2494741183), an ebusd log |

The forum record also quotes a `ControllerMap.ini` of the vendor tool (msg533369) mapping `17929`
to a WRSol 2.0, version 2.51; the answer of #8 is a second unit of that version with the ID
`19146`. So the ID is not a type code: a file named with it (`15.19146.sol`) would load for one
unit only. Software 2522 and hardware 1112 are common to both.

**Selection by ebusd.** `src/ebusd/scan.cpp` (`loadScanConfigFile`, ebusd 26.1): the folder is the
manufacturer name in lower case (`tem`); a file `ZZ.<ID>.<circuit>[.SWxxxx][.HWxxxx]` is a
candidate when the address matches and, where given, the software and hardware match exactly; an
empty ID matches every ID. `15..sol.SW2522` is therefore selected for both units above and for no
other software. Checked on 2026-12-16 with the compiled tree of the fork branch (root files,
`wolf/`, `tem/15..sol.SW2522.csv`), each scan answer injected as if received, nothing sent to a
bus:

```
ebusd --checkconfig --configpath=/cfg --scanconfig --inject=stop "1015070400/0a10313931343625221112"
[main notice] read scan config file tem/15..sol.SW2522.csv for ID "19146", SW2522, HW1112
ebusd --checkconfig --configpath=/cfg --scanconfig --inject=stop "1015070400/0a10313739323925221112"
[main notice] read scan config file tem/15..sol.SW2522.csv for ID "17929", SW2522, HW1112
```

Same lines from the stock image `john30/ebusd:v26.1` (ebusd 26.1.26.1) and from the fork builds
`v26.1-weishaupt.1` and `v26.1-weishaupt.2`. A software `0201` answer finds no file
(`no file from tem with prefix 15 matches …, SW0201, HW6521`). **Correction (2026-12-17):**
these lines show that the file was selected, not that it loaded: with `--checkconfig` ebusd
scans nothing and does not apply the duplicate check a scan does, so the run above could not
see the refusal below.

**Refused after a scan.** The owner of the `15` unit above reported, on
`aghulas/weishaupt-ebus#8` (2026-12-17), ebusd's log with release 3.1.0 (ebusd 26.1) after a
scan of the controller:

```
[main error] error reading scan config file tem/15..sol.SW2522.csv for ID "19146", SW2522, HW1112: ERR: duplicate entry, tem/15..sol.SW2522.csv:3: ERR: duplicate entry, duplicate ID
[main error] scan config 15: ERR: duplicate entry
```

The file is the same in 3.1.0 to 3.2.1. Reproduced on 2026-12-17 with the stock image
`john30/ebusd:v26.1` and the English archive of 3.2.1, in the mode an installation runs (scan, no `--checkconfig`), the controller's answer
injected, nothing sent to a bus:

```
ebusd -f --configpath=/cfg --scanconfig -d /dev/null --log=all:notice --inject "1015070400/0a10313931343625221112"
[main error] error reading scan config file tem/15..sol.SW2522.csv for ID "19146", SW2522, HW1112: ERR: duplicate entry, tem/15..sol.SW2522.csv:3: ERR: duplicate entry, duplicate ID
```

The same error with the root `broadcast.csv` taken out of the tree: the clash is not with the
broadcast file's `Id`. It is with ebusd's own scan message: when ebusd scans a slave it adds a
read of `07 04` addressed to that slave (`MessageMap::getScanMessage`, `src/lib/ebus/message.cpp`,
ebusd 26.1) before it loads the file the answer selects, and refuses a second unconditional
message of the same key (line 3 is `Id`, the file's only message). So any per-device file that
declares the identification read is refused on an installation; upstream files never do.
`scripts/scancheck.py` checked only the lot folder with Kromschroeder answers, so `tem/` was
never loaded in scan mode; since 3.2.2 it loads each of the fork's own files with its own scan
answer and refuses a `07 04` read in a per-address file without ebusd. On the 3.2.1 archive:

```
scan selection: FAIL, 2 problems in 9 runs
  tem/15..sol.SW2522.csv:3: Id reads 07 04 from the file's own address, which ebusd's scan message already holds: the file is refused after a scan
  tem/15..sol.SW2522.csv: tem/15..sol.SW2522.csv cut at line 3 of 3: duplicate entry, duplicate ID
```

Nothing else could go in the file then (no register established), and an empty namespace
compiles to no file: the file was dropped in 3.2.2; it returns in 3.4.0 with the registers below
and without `Id`. Nothing is lost on an installation, which never loaded it: the scan
result (`scan result`, `info`) still names the controller. With the 3.2.2 archives (no `tem/`
folder) the same injection gives, from stock ebusd 26.1, the line ebusd writes for any scanned
device without a file, and the boiler file loads beside it:

```
[main notice] read scan config file kromschroeder/08.w.bc1.SW1104.csv for ID "w", SW1104, HW0501
[main error] unable to load scan config 15: list files in tem ERR: element not found
```

`--checkconfig` read the file in 3.1.0 to 3.2.1 but its `Id` never added to the message count:
1 211 on the 3.2.1 archive with and without `tem/`, and on the 3.2.2 archives.

## eBUS address: documented and inferred

Three WRSol answer at `15` and one at `fc` (table above). Which address a WRSol takes, and
whether an installer can change it, matters for every installation where `15` is already taken,
first by a WCM system manager (master `10`, slave `15` on the test installation).

**Documented** (vendor partner portal, read 2026-12-17):

| Manual | Address setting |
|---|---|
| *Régulation solaire WRSol 2.1*, 83287604 (1/2013-07), section 7.9 *Configuration*, p. 110; repeated in the commissioning record, p. 155 | *Adresse eBUS*, value ID **04-020**, settings **2 … 16**, factory setting **2**, open without a password; described as setting "the eBus address of the controller". Next to it, *Alimentation eBus*, 04-036, 0 (off) / 1 (on), factory 1, password 11: the controller's own bus supply. |
| *Régulation solaire WRSol 2.0*, 83258305 (10/2008), 100 pp. | None. The text names the bus only as a terminal (wiring diagrams, p. 9 on); no "adresse", "bus" setting or 04-0xx value ID anywhere. |
| *Régulation solaire WRSol 1.1*, 83278404 (1/2012-04), 80 pp. | None (no "adresse", no 04-020 / 04-036), though it uses the same value IDs elsewhere (04-056 language). Bus: a terminal and cable data, p. 70. |
| *Régulation solaire WRSol 1.0*, 83258205 (1/2008), 48 pp. | None; the display shows an "eBus connection" symbol (p. 14). |
| *Set complémentaire résistance anti-légionelle (WRSol 2.1)*, 83599904 (04/2024), 12 pp. | None. |

So the setting is documented for the WRSol 2.1 only. The 2.0 units on record (`19146`, `17929`,
software 2522) have no documented setting: their `15` is either fixed or the same factory value.

**Inferred, not observed.** The setting would count the 25 eBUS master addresses in their
priority order (class `0`, `1`, `3`, `7`, `f` of the low nibble, then the high nibble), the
controller answering as slave at its master plus 5 (as every master of the test installation
does, and as ebusd pairs them):

| Setting | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Master | `10` | `30` | `70` | `f0` | `01` | `11` | `31` | `71` | `f1` | `03` | `13` | `33` | `73` | `f3` | `07` |
| Slave | `15` | `35` | `75` | `f5` | `06` | `16` | `36` | `76` | `f6` | `08` | `18` | `38` | `78` | `f8` | `0c` |

(Setting 1 would be `00` / `05`; the manual starts at 2.) This fits the WRSol 2.1 at `15`
(`WRSOL;0201;6521`, Spassat35i) at factory setting 2, and the two 2.0 units at `15` whatever
their `15` comes from. A plain numeric order of the masters would give 2 = `01`, which the scans at
`15` exclude; a vendor table that agrees with this order at 2 only is not excluded: the mapping
rests on one point.

If it holds, against the vendor's documented addresses (system manager `10` / `15` and `f1`;
WCM-SOL `10` / `f1`; boilers A … E masters `03`, `13`, `33`, `73`, `f3`, slaves `08` … `f8`; room
units #1 … #8 masters `30`, `70`, `f0`, `17`, `37`, `77`, `f7`, `1f`; all from the eBUS /
Modbus gateway manual 83272304, 1/2024-05, p. 40, read 2026-12-17) and ebusd's own default master
`31`:

- the **factory setting 2 clashes with a WCM system manager** (and a WCM-SOL);
- 3, 4, 5 clash with room units #1 … #3 (`35`, `75`, `f5`);
- 8 clashes with ebusd's default address (`31`, its slave `36`; seen in every bench run as
  `QQ=31`);
- 10 clashes with the manager's second participant `f1` / `f6`;
- 11 … 15 clash with boilers A … E (`08`, `18`, `38`, `78`, `f8`);
- 6, 7, 9 and 16 (`06`, `16`, `76`, `0c`) meet none of these. The bench profile
  `two-wtc-gb-manager-two-em-wrsol-16` uses 7 ([docs/bench.md](../docs/bench.md)).

**A second address for a WRSol 2.1, observed.** The log of john30/ebusd-configuration#9 (row
`06` of the table above) shows a WRSol 2.1, with the same identification as the one at `15`,
answering at slave `06`. In the inferred table `06` is setting 6 (master `01`), one of the
settings that meet no other device. This is a third-party log with no panel value: it shows that
a 2.1 can sit elsewhere than `15`, and agrees with the order above, but does not prove the setting
behind it. Its 04-020 value would.

**What would confirm it.** One WRSol 2.1 set to a value between 6 and 16 (the classes after the
first row), with its scan answer: `ebusctl info` or ebusd's `scan XX: ;TEM;…` line names the
address. A value of 3 to 5 would confirm the first row only. The 2.0 is settled: the owner of
the WRSol 2.0 at `15` (software 2522) reports that its menu has no eBUS setting
([#8, 2026-12-17 15:37 UTC](https://github.com/aghulas/weishaupt-ebus/issues/8#issuecomment-7811239737)),
so its address is fixed at `15`.

**Open: the WRSol 2.40 at `fc`.** DanielKnoop's WRSol 2.40 (software 2422) answers at `fc`,
master `f7`: index 20 of the same order, outside 2 … 16, and the address 83272304 gives to room
unit #7's master. Either another generation with another numbering, or another use of the bus:
not settled ([discoveries](../docs/discoveries.md), 2026-12-17).

**Clients.** The 2522 file is selected at `15` only and, from 3.7.0, the 2422 file at `fc` only
(their names): a WRSol at another address is identified by the scan and gets no file. The
metadata names the device `solar` (circuit `wrsol`, `sol` up to 3.6.x, at `15` and, from 3.7.0,
at `fc`).
 The installation reports of the integration and the bridge
(`report_core.py`, target `wrsol`) send their WRSol reads to slave `15` only, filtered by
manufacturer TEM: a WRSol at another address gets none.

## Registers

Seven registers of the WRSol 2.0, software 2522, established on one unit at `15` (owner:
GitHub user ThomasPietrzak, WTC 25-A with automat 03.15, WCM-EM, WCM-FS, no system manager;
third-party data), each read with `09 00` and compared with the controller's display.

**Two published lists** name the controller's values, and disagree on the addresses:

| Value | DanielKnoop `tem/fc.wrsol.csv` (WRSol 2.40, `09 00` at `fc`, "tested with ebusd 26.1") | ThomasPietrzak `15..sol.tsp` (WRSol 2.0 / 2.51, `09 02` at `15`) | Difference |
|---|---|---|---|
| buffer top | `0xf484` | `0xf48a` | +6 |
| buffer bottom | `0xf488` | `0xf48e` | +6 |
| collector | `0xf51c` | `0xf528` | +0x0c |
| yield, partial | `0xf53a` | `0xf546` | +0x0c |
| yield, total | `0xf53e` | `0xf54a` | +0x0c |
| collector pump hours | `0xf540` | `0xf54c` | +0x0c |
| collector maximum | `0xf58a` | `0xf596` | +0x0c |

(Both GPL-3.0; DanielKnoop cites the vendor document "Implementierte eBUS-Befehle der
Weishaupt-Geräte", chapter 11, which is not on the vendor portal under that title.) The
right-hand column holds on software 2522, with service `09 00` (below). The left-hand column is
not checked: it may hold for the WRSol 2.40 (software 2422), with the constant shifts of another
software version.

**Service.** [#8, 2026-12-17 15:30 UTC](https://github.com/aghulas/weishaupt-ebus/issues/8#issuecomment-7811032801):
`09 00` answers, `09 02` gives zeros at the same address:

```
# ebusctl hex 150902038af402
020000
# ebusctl hex 150900038af402
021702
```

The request is the address, low byte first, and the number of bytes (`8a f4 02`: `0xf48a`, two
bytes); the answer is the value, low byte first.

**Grab, 2026-12-17 15:30 UTC** (same comment; ebusd at master `31`, the definitions of his
`15..sol.tsp` with `09 00`). No telegram from master `10` is on that bus: only ebusd reads
`15`, so the file depends on no system manager.

```
311509000328f502 / 022101 = 14: sol Sol_collector_temp
311509000346f502 / 022c1e = 16: sol Sol_collector_energy_partial
31150900034af502 / 023504 = 15: sol Sol_collector_energy_total
31150900034cf502 / 020156 = 16: sol Sol_collector_pump_operating_hours
31150900038af402 / 021702 = 17: sol Sol_buffer_top_temp
31150900038ef402 / 022301 = 14: sol Sol_buffer_bottom_temp
311509000396f502 / 021c02 = 15: sol Sol_collector_maximum_temp
```

**Panel comparison.** [#8, 2026-12-17 16:06 UTC](https://github.com/aghulas/weishaupt-ebus/issues/8#issuecomment-7812066494):
`ebusctl read -f` of each temperature, each "checked on the WRSol panel", and the other values
the panel showed: collector power 0.0 kW, partial energy 7724 kWh, cumulated energy 107.7 MWh,
solar pump average speed 1 %, pump hours 22017 h, version "V 2.51 17.12.08". The day before
(2026-12-16) he had compared his `09 02` file's values with the panel too: total 107.7, pump
hours 22012, collector maximum 55.2 (in "ThomasPietrzak, aghulas/weishaupt-ebus#8"; those
reads went through his own file and are not used here).

**Cross-check.** [#8, 2026-12-17 16:11 UTC](https://github.com/aghulas/weishaupt-ebus/issues/8#issuecomment-7812238551):
`ebusctl hex -s 31 15090003<lo><hi>0c`, 12-byte blocks from `0xf480` to `0xf5a0`, five minutes
after the panel comparison. The bytes at each address of the file, from the blocks:

| Block | Answer | Bytes at the register |
|---|---|---|
| `F480` | `0c0080000000003700351d1402` | `0xf48a`: `14 02` |
| `F48C` | `0c000022010000b00400002602` | `0xf48e`: `22 01` |
| `F528` | `0c9c0022012602010100000000` | `0xf528`: `9c 00` |
| `F540` | `0c24ff0000e2022c1e19003504` | `0xf546`: `2c 1e`; `0xf54a`: `35 04` |
| `F54C` | `0c015661000000220126020101` | `0xf54c`: `01 56` |
| `F594` | `0c01001c020000000000000000` | `0xf596`: `1c 02` |

**Third read, no panel comparison.** [#8, 2026-12-17 16:26 UTC](https://github.com/aghulas/weishaupt-ebus/issues/8#issuecomment-7812703422):
the same `read -f`, 15 minutes after the scan: buffer top 53.2, bottom 29.0, collector 12.9 (still
cooling: 28.9, 17.8, 15.6, 12.9 from 15:30 to 16:26), partial 7724, total 107.7, pump hours
22017, maximum 54.0. Consistent with the scan; the panel check stays that of 16:06. The same
comment reads his `sol_product_code` (`0xf45e` in his file) as 19146, the device ID of the
controller's scan answer: no raw bytes and no service given, so not defined (section "Not
verified").

**The registers** (messages of `wrsol`, `sol` up to 3.6.x; request `09 00` with the ID, answer two bytes):

| Register | Message | ID | Grab 15:30 (answer) | Decoded | Panel 16:06 | Scan 16:11 | Codec |
|---|---|---|---|---|---|---|---|
| `0xf48a` | StorageTopTemp (BufferTopTemp up to 3.6.x) | `8a f4 02` | `17 02` | 53.5 | 53.3 (read 53.3) | 53.2 | SIN ÷ 10, °C |
| `0xf48e` | StorageBottomTemp (BufferBottomTemp up to 3.6.x) | `8e f4 02` | `23 01` | 29.1 | 29.1 (read 29.1) | 29.0 | SIN ÷ 10, °C |
| `0xf528` | CollectorTemp | `28 f5 02` | `21 01` | 28.9 | 17.8 (read 17.8) | 15.6 | SIN ÷ 10, °C |
| `0xf546` | YieldPartial | `46 f5 02` | `2c 1e` | 7724 | 7724 kWh | 7724 | UIN, kWh |
| `0xf54a` | YieldTotal | `4a f5 02` | `35 04` | 107.7 | 107.7 MWh | 107.7 | UIN ÷ 10, MWh |
| `0xf54c` | CollectorPumpHours | `4c f5 02` | `01 56` | 22017 | 22017 h | 22017 | UIN, h |
| `0xf596` | CollectorMaxTemp | `96 f5 02` | `1c 02` | 54.0 | 54.0 (read 54.0) | 54.0 | SIN ÷ 10, °C |

- **Temperatures:** tenths of a degree. The four reads of 16:06 are the panel's values as the
  owner checked them; the collector fell from 28.9 at 15:30 to 17.8 at 16:06 and 15.6 at 16:11
  (December, late afternoon). Signed: the collector sensor goes below zero in winter, and the
  same RAM holds `a8 fd` (−60.0 as tenths) at `0xf4f4` and `0xf4f6`, where the variant has no
  sensor (not established which).
- **Counters:** the partial yield in kWh and the pump hours are the panel's numbers as they
  stand; the total is in tenths of a MWh (1077 → 107.7 MWh), the unit the panel shows.
- **Meanings** (manual 83258305, section 6.2, reading of temperatures and values, pp. 55 to
  58): the buffer temperatures are sensors TPO (top) and TPU (bottom) of the buffer tank, the
  collector sensor TKO. The partial yield counts from the last reset of the partial counter (a
  menu entry), the total from commissioning and cannot be reset, the pump hours likewise. The
  collector maximum is "the highest collector temperature since the last reset", reset
  automatically at midnight (when the clock is set), by Reset, and by switching the power off
  and on: in effect a daily maximum. The owner saw 55.2 on 2026-12-16 and 54.0 on 2026-12-17.
  The message name stays neutral (CollectorMaxTemp).

**Not established from these reads** (no definition then; the pump speed was found on
2026-12-18, section "Pump speed"): the collector power (panel 0.0 kW) and
the solar pump average speed (panel 1 %). A 0 matches every zero byte of the scan and a 1
several bytes (`0xf52b`, `0xf52e`, `0xf553`, `0xf556`, `0xf594`, …): neither value singles out
an address. A read with the pump running (power above 0, speed above 1 %) would. Candidates for
the speed, as 16-bit words: `01 00` at `0xf594`, `01 01` at `0xf52e` and `0xf556`.

**Second day, through release 3.4.0** ([#8](https://github.com/john30/ebusd-configuration/issues/8),
2026-12-18, 06:58 UTC; third-party data). ebusd loaded `tem/15..sol.SW2522` from the released
archive and read the seven messages. The three counters equal the panel (7724 kWh, 107.7 MWh,
22017 h). Temperatures 52.7 / 25.6 / 9.9 °C were read, with no panel value given this time.
`CollectorMaxTemp` was 10.1 °C at 07:49 local time, which fits a reset at midnight. The raw
`09 00` answer at `0xf45e` is `ca 4a` = 19146, the ID of the scan answer. `0xf594`, `0xf52e` and
`0xf556` gave the same bytes as the day before while the panel's pump speed went from 1 % to
0 %: none of the three is the pump speed.

**Patterns in the 16:11 scan, not verified** (no message; little-endian words, tenths where a
temperature fits; read from the blocks above):

- the buffer bottom again (`22 01`, 29.0) at `0xf52a`, `0xf552` and `0xf580`;
- 120.0 (`b0 04`) at `0xf492` and `0xf520`, 55.0 (`26 02`) at `0xf496`, `0xf52c` and `0xf554`:
  limits or setpoints, not identified;
- two blocks of the same layout 0x28 apart, `0xf52a…` and `0xf552…`, with 7.0, 4.0 and 15.0
  (`46 00`, `28 00`, `96 00` at `0xf536`… and `0xf55e`…): perhaps switch-on / switch-off
  differentials;
- −60.0 (`a8 fd`) at `0xf4f4` and `0xf4f6`, and `00 80` at `0xf480` and `0xf4c4`: likely
  sensors not connected in this variant.

Other sources checked, none of which gives a WRSol register address:

- Vendor manual *Régulation solaire WRSol 2.0* (83258305, 10/2008): wiring, hydraulic variants
  and menus; sensor names (TKO collector, TPO / TPU buffer top / bottom, TSO / TSU hot-water
  tank top / bottom, pp. 9–11), no bus data.
- Vendor manual *Passerelle Unigate eBUS / Modbus 2.0* (83272304, 1/2024-05): its solar data
  (section 10.2, p. 43) are those of the WCM-SOL, at `10` / `f1` (pp. 7, 40), a different product.
- Vendor diagnosis tool, `SOL` form ([vendor-software-analysis.md](vendor-software-analysis.md),
  [register-candidates.csv](register-candidates.csv), 83 items): `50 22` register numbers
  (buffer top 118, collector T1 2601, …), two of them read "at address 0xf1"; whether that form
  serves the WRSol or only the WCM-SOL is not known, and its numbers match neither list above.

### Pump speed (`0xf53c`, CollectorPumpSpeed)

**Register.** `0xf53c`, read with `09 00` (`3c f5 02`), is the instantaneous speed of the solar
pump PS ("Pompe solaire", manual 83258305 p. 9) in tenths of a percent, unsigned: message
`CollectorPumpSpeed`, UIN ÷ 10, %. It is the vendor's Drehzahl_K1 (`0xf530` at v2.40, "pump
speed ×10 %") at the +0x0c shift of the five other `0xf5xx` registers (section "Vendor RAM map").
Established on the same unit at `15` (software 2522, hydraulic variant 54; owner ThomasPietrzak,
third-party data).

**Ramp.** [#8, 2026-12-18 13:46 UTC](https://github.com/aghulas/weishaupt-ebus/issues/8#issuecomment-7842233825):
the owner defined the address himself (`09 00`, `@ext(0x3C, 0xF5, 0x02)`, UIN ÷ 10, %) and read it
while the pump started, in this order: 40.0; `ebusctl hex 150900033cf502` → `02 6f 00` (11.1);
60.4, 64.8, 65.9, 68.1, 69.2, 70.3, 71.4, 72.5, 80.2, 100.0; `ebusctl hex 150900033cf502` →
`02 e8 03` (100.0). The value follows the pump's start and stays within 0 to 100.0. The 11.1
between 40.0 and 60.4 is not monotonic (a start-up step of the regulation, or a read at the
moment the speed was set anew); not explained. No panel value was given beside these reads.

| Time (UTC) | Request ID | Answer | Decoded | Panel |
|---|---|---|---|---|
| 13:46, after the first 40.0 | `3c f5 02` | `6f 00` | 11.1 | not given |
| 13:46, after the 100.0 | `3c f5 02` | `e8 03` | 100.0 | not given |
| 14:39 | `3c f5 02` | (decoded only) | 40.0 | PS 40 |
| 14:39 | `3c f5 02` | (decoded only) | 0.0 | PS 0 |

**Panel check.** [#8, 2026-12-18 14:39 UTC](https://github.com/aghulas/weishaupt-ebus/issues/8#issuecomment-7843668739):
the same definition read 40.0 and 0.0, each "checked on the panel" (PS on the main screen). Two
points, posted as decoded values (`read -f`) only; with the ramp of 13:46 (raw answers above) and
the vendor's meaning and scale, enough for a definition. The fixtures use the two raw answers of
13:46 (`e8 03` → 100.0, `6f 00` → 11.1), the only bytes posted for this address.

**Earlier reads.** The scan of 2026-12-17 16:11 had `00 00` at `0xf53c` with the pump at rest
(not discriminating then); the candidates `0xf594`, `0xf52e` and `0xf556` were ruled out on
2026-12-18 (paragraph "Second day" in section "Registers").

**Candidates, not defined.**
- `0xf53e` (vendor MittlDrehz_1, average pump speed ×10 %, at +0x0c): `07 00` (0.7) beside a
  panel average of 1 % (2026-12-17), `00 00` beside 0 % (2026-12-18 09:16), `32 00` (5.0) at
  14:39 with no panel value. Three points, the last unchecked; a read beside the menu's average
  speed ("Vitesse moyenne pomp.sol", manual p. 58) with the pump running would settle it.
- `0xf542` (vendor SolarLeistung1, collector power, at +0x0c): `00 00` each time, the pump at
  rest or after sunset; the scale (×1 or ×10 kW) differs between the vendor map and kneschi2's
  file. Needs a read beside the panel's collector power on a sunny day.

### Average pump speed and collector power (`0xf53e`, `0xf542`; from 3.9.0)

**Registers.** On the same unit at `15` (software 2522, hydraulic variant 54; owner
ThomasPietrzak, third-party data), read with `09 00`:
- `0xf53e` (`3e f5 02`) is the average speed of the solar pump PS, unsigned, in tenths of a
  percent: message `CollectorPumpAverageSpeed`, UIN ÷ 10, %, range 0 to 100. The vendor's
  MittlDrehz_1 (`0xf532` at v2.40, "average pump speed ×10 %") at the +0x0c shift.
- `0xf542` (`42 f5 02`) is the collector power, unsigned, in tenths of a kW: message
  `CollectorPower`, UIN ÷ 10, kW. The vendor's SolarLeistung1 (`0xf536` at v2.40) at the same
  shift; the vendor's map gives it in kW, kneschi2's file ×10, as read here.

**Reads beside the display.** [#8, 2026-12-19 12:06 UTC](https://github.com/aghulas/weishaupt-ebus/issues/8#issuecomment-7866746102),
`ebusctl hex 150900033ef502` and `ebusctl hex 1509000342f502` (answers `02` + two data bytes),
the pump running in sun, each answer beside the value the controller showed:

| Request ID | Answer (data) | Raw | Shown | ÷ 10 |
|---|---|---|---|---|
| `3e f5 02` | `1f 01` | 287 | average pump speed 29 % | 28.7 |
| `3e f5 02` | `2a 01` | 298 | 30 % | 29.8 |
| `3e f5 02` | `3d 01` | 317 | 32 % | 31.7 |
| `3e f5 02` | `45 01` | 325 | 33 % | 32.5 |
| `42 f5 02` | `09 00` | 9 | collector power 0.9 kW | 0.9 |
| `42 f5 02` | `08 00` | 8 | 0.8 kW | 0.8 |
| `42 f5 02` | `07 00` | 7 | 0.7 kW | 0.7 |

- The four speeds round to the shown percent at ÷ 10 (28.7 → 29, 31.7 → 32, 32.5 → 33 when the
  display rounds half up, 29.8 → 30). ÷ 5, ÷ 6 and ÷ 7 give 57.4, 47.8 and 41.0 for the first read:
  ruled out. The earlier points fit too: `07 00` beside 1 % and `00 00` beside 0 % (paragraph
  "Candidates" above).
- The three powers are the shown kW at ÷ 10, one step apart; ×1 kW (the vendor's map) would give
  9, 8 and 7 kW.
- [#8, 12:18 UTC](https://github.com/aghulas/weishaupt-ebus/issues/8#issuecomment-7866911624):
  the owner put both addresses in his own file with these codecs and read 37.0 % and 0.9 kW
  through ebusd. His file is not copied; the definitions here are written from the reads above.

**Software 2422.** `tem/fc..wrsol.SW2422` gets `CollectorPumpAverageSpeed` at `0xf532` (the
vendor's address, the scale on which the vendor's map and the reads above agree), not read on a
2.40. Not `CollectorPower`: the vendor's map gives kW, the 2.0 reads tenths, and no 2.40 has been
read, so the scale on 2.40 is open. (Settled on 2026-12-24: tenths of a kW there too, section
"Collector power of software 2422" below.)

### Vendor RAM map (chapter 11 of "Implementierte eBUS-Befehle der Weishaupt-Geräte")

**Source.** A transcription of chapter 11 (WRSol, pp. 84–88 of 92) of the vendor document
"Implementierte eBUS-Befehle der Weishaupt-Geräte", version 8_16, dated 2007-09-24, in
Project-Helianthus/helianthus-docs-ebus, `protocols/weishaupt/weishaupt-wrsol.md` (read
2026-12-18; licence not stated, so facts and addresses only are cited). The original is not on the
vendor partner portal. It is the document DanielKnoop cites for his `fc.wrsol.csv`.

**What it states.**
- Address `0xF7` (slave `0xfc`). Services: `07 04` (identification), `09 00` (RAM read: `LL HH 02`,
  answer two bytes low first), and the `07 00` date/time broadcast, which the 2.0 alone processes.
- Identification for internal version 2.40: ID `WRSol`, software `24 22`, hardware `11 12`; for
  2.30, ID `PS551`. That is the scan answer `TEM;WRSol;2422;1112` of the two units at `fc` with
  master `f7` (DanielKnoop, kneschi2). The manufacturer byte `0x10` is what ebusd shows as TEM.
- A RAM map of 43 addresses "for WRSol 1.0 and 2.0 with internal version 2.40", present
  "depending on the configuration / hydraulic variant". Temperatures are signed ×10, counters
  unsigned.

**Against the SW2522 registers** (ThomasPietrzak's 12-byte dump of 2026-12-17 16:11 UTC, `0xf480`–`0xf5ab`,
[#8](https://github.com/aghulas/weishaupt-ebus/issues/8#issuecomment-7812238551)):

| Vendor (v2.40) | Vendor name | SW2522 address | Shift | SW2522 register (panel-checked) |
|---|---|---|---|---|
| `0xf51c` | TKO, collector 1 | `0xf528` | +0x0c | CollectorTemp |
| `0xf53a` | Gewinn1, solar gain (kWh) | `0xf546` | +0x0c | YieldPartial |
| `0xf53e` | GewinnTot1, total (MWh ×10) | `0xf54a` | +0x0c | YieldTotal |
| `0xf540` | Bstd_Kol1, collector pump hours | `0xf54c` | +0x0c | CollectorPumpHours |
| `0xf58a` | TKOL_hoechst, collector maximum | `0xf596` | +0x0c | CollectorMaxTemp |
| `0xf484` | **TSO, tank (Speicher) top** | `0xf48a` | +6 | StorageTopTemp (BufferTopTemp up to 3.6.x) |
| `0xf488` | **TSU, tank (Speicher) bottom** | `0xf48e` | +6 | StorageBottomTemp (BufferBottomTemp up to 3.6.x) |

- All seven registers checked against the display are in the vendor map, with the vendor's meaning:
  five with a constant +0x0c in the `0xf5xx` range, and two with +6 in the `0xf48x` range.
- The vendor gives the buffer (Puffer) separate addresses: TPO `0xf4f2`, TPU `0xf4f4`. Our names
  (BufferTop/Bottom, sensors TPO/TPU) disagree with the vendor's TSO/TSU (section "Naming").
- The +6 shift is not established beyond `0xf48e`. With +6, the next vendor entries land on values
  that fit nothing: `0xf492` = `b0 04`, 120.0, where TZW (circulation return) would be.
  Unshifted, `0xf4f4`/`0xf4f6` (TPU and the buffer heat-exchanger sensor in v2.40) hold `a8 fd`
  (−60.0) on SW2522. That may be the same slots without a sensor, or other data. Neither is
  established.
- DanielKnoop's seven addresses and kneschi2's file are this map at v2.40. kneschi2 adds `0xf422`
  (operating mode) and `0xf4d8` (boiler pump), which the vendor map does not list, and gives
  `0xf5b4` as a burner bit where the vendor has "Wärmeerzeuger Sperre". kneschi2's "Solarleistung
  mittel" (`0xf532`, %) is the vendor's average collector-pump speed. The two lists also differ on
  scale: kneschi2 reads `0xf536` (power) as ×10, the vendor as ×1 kW.

**The other `0xf5xx` entries with +0x0c, from the same dump** (pump at rest: panel 0.0 kW, average
speed 1 % at 16:06):

| Vendor | Name | SW2522 (+0x0c) | Dump 16:11 | Reading |
|---|---|---|---|---|
| `0xf530` | Drehzahl_K1, pump speed ×10 % | `0xf53c` | `00 00` | 0, pump off (not discriminating); established 2026-12-18 (section "Pump speed") |
| `0xf532` | MittlDrehz_1, average pump speed ×10 % | `0xf53e` | `07 00` | 0.7 %; panel "1 %" five minutes before (fits if rounded; one point) |
| `0xf536` | SolarLeistung1, power | `0xf542` | `00 00` | 0; panel 0.0 kW (not discriminating) |
| `0xf53c` | GewinnTotLow1, total low part, kWh | `0xf548` | `19 00` | 25; not 107 700 mod 10 000 (7 700). Perhaps the kWh above the last 0.1 MWh; open |
| `0xf544` | TK2, collector 2 | `0xf550` | `00 00` | one collector field |
| `0xf56c` / `0xf56e` | TKV / TKR, collector flow/return | `0xf578` / `0xf57a` | `c8 00` / `00 00` | 20.0 / 0; sensors not known to be fitted |
| `0xf58c` | VolumStrom, flow ×10 l/h | `0xf598` | `00 00` | 0, pump off |
| `0xf430` | ErrorBits | `0xf43c` (or `0xf436`) | not dumped | — |
| `0xf5b4` | WE_sperre | `0xf5c0` | not dumped | — |
| `0xfc00` | time and weekday | `0xfc00` or shifted | not dumped | — |

None of these was defined on that dump: zeros fit any address, and `0xf53e` is one point.
`0xf53c` was established on 2026-12-18 with the pump running (section "Pump speed").

**Not verified.** The vendor document itself (a transcription, version 8_16, 2007) and which
software versions besides v2.40 it covers. The map at v2.40 on a bus: no panel comparison has been
posted for software 2422. The +6 shift outside `0xf48a`/`0xf48e`.

**Naming.** The vendor calls the pair at `0xf484` / `0xf488` (SW2522 `0xf48a` / `0xf48e`) TSO / TSU,
the hot-water tank, and gives the buffer separate addresses. The 3.4.0 names `BufferTopTemp` /
`BufferBottomTemp` stayed until the owner's panel labels and hydraulic variant were known: a rename
is a client-visible change. Settled below (variant 54, rename in 3.7.0).

**Hydraulic variant 54 in the WRSol 2.0 manual** (83258305, 10/2008, read online 2026-12-18).
The table "Entrées et sorties des différentes variantes hydrauliques" (page 10) gives variant 54
the sensors TKO, TKV, TSU, TSO and TZW, and no buffer sensor (TPO / TPU): "–" in that column. Page
37 names variant 54 "Accumulateur d'énergie multifonctions WES". On #8 the owner of the 2522 unit
reports variant 54 and a main screen showing TSU, "lower tank temperature". The vendor map,
the manual and the panel all say the two values at `0xf48a` / `0xf48e` are the tank's TSO / TSU.
Here the tank is the multifunction WES. The 3.4.0 names `BufferTopTemp` / `BufferBottomTemp` are
therefore the vendor's tank sensors. A rename is the owner's call, since clients see it.

**Rename (3.7.0).** The owner decided on 2026-12-18: `sol/BufferTopTemp` → `StorageTopTemp`
and `sol/BufferBottomTemp` → `StorageBottomTemp` (metadata `renamed_from` the old names; with the
circuit rename below, `wrsol/StorageTopTemp` and `wrsol/StorageBottomTemp`), the
2422 file taking the new names, comments "storage tank temperature, top (sensor TSO; on hydraulic
variant 54 the WES energy store)" and the same with bottom / TSU. Short labels accepted the same
day: "Storage tank top / bottom temperature", "Température haut / bas ballon",
"Speichertemperatur oben / unten", "Temperatuur opslagvat boven / onder".

### Software 2422 file (from 3.7.0)

**Decision.** The owner of the project decided on 2026-12-18 to publish a file for software 2422
on the strength of the vendor RAM map above, without waiting for a read of a 2422 unit next to
its display. Precedent: 3.3.0 shipped `bc3`, `bc4` and `em4` to `em8` from the manuals, unread
on a bus.

**What the file rests on.**
1. The vendor document's RAM map for internal version 2.40 (above): the seven addresses, their
   meaning, signed tenths for temperatures, unsigned counters, service `09 00`, slave `fc`,
   identification `WRSol` / `24 22` / `11 12`.
2. The 2522 registers (section "Registers"): each of the seven, read next to the display of a
   WRSol 2.0, is a value of that map with the same meaning, at a constant shift (`0x0c` for the
   five in the `0xf5xx` range, 6 for the tank pair). So the vendor map's meanings and codecs hold
   on a neighbouring version; the shift between versions is not a reason to doubt the v2.40
   addresses themselves.
3. Two scan results at `fc` with that identification (DanielKnoop, kneschi2) and their two posted
   files, which use the same seven addresses (probably from the same vendor document, so not
   independent of 1).

**The file.** Circuit `wrsol`, the seven messages of the 2522 file under the same names, request `09 00`
with the address low byte first and length 2:

| Message | v2.40 address | ID | Vendor name | Codec | 2522 address (panel-checked) |
|---|---|---|---|---|---|
| StorageTopTemp | `0xf484` | `84 f4 02` | TSO, tank (Speicher) top | SIN ÷ 10, °C | `0xf48a` |
| StorageBottomTemp | `0xf488` | `88 f4 02` | TSU, tank (Speicher) bottom | SIN ÷ 10, °C | `0xf48e` |
| CollectorTemp | `0xf51c` | `1c f5 02` | TKO, collector 1 | SIN ÷ 10, °C | `0xf528` |
| YieldPartial | `0xf53a` | `3a f5 02` | Gewinn1, kWh | UIN, kWh | `0xf546` |
| YieldTotal | `0xf53e` | `3e f5 02` | GewinnTot1, MWh ×10 | UIN ÷ 10, MWh | `0xf54a` |
| CollectorPumpHours | `0xf540` | `40 f5 02` | Bstd_Kol1, h | UIN, h | `0xf54c` |
| CollectorMaxTemp | `0xf58a` | `8a f5 02` | TKOL_hoechst | SIN ÷ 10, °C | `0xf596` |

- **Names.** The message names are those of the 2522 file, so that both files share the metadata
  entries and labels: from 3.7.0 `StorageTopTemp` / `StorageBottomTemp` in both (section
  "Naming", rename). The vendor calls the tank pair TSO / TSU (the storage tank) and gives the
  buffer other addresses (TPO `0xf4f2`, TPU `0xf4f4`); the two comments are those of the 2522
  file, "storage tank temperature, top / bottom (sensor TSO / TSU; on hydraulic variant 54 the
  WES energy store)". Which tank the pair measures on another variant is not established.
- **Signed temperatures.** kneschi2's file reads the tank pair and the collector maximum as
  unsigned; the vendor map and the 2522 file read every temperature as signed tenths. The file
  follows the vendor.
- **Pump speed (from the release after 3.7.0).** `CollectorPumpSpeed` at `0xf530` (ID
  `30 f5 02`), the vendor's Drehzahl_K1, UIN ÷ 10, %: the same rule as the seven, once the 2522
  value at `0xf53c` (+0x0c) was read next to the display (section "Pump speed"). Defined as in
  the 2522 file but for the request ID. In a commit of its own, as it extends the vendor-document
  basis to one more entry.
- **Not included.** The other 35 entries of the map (power, average speed, flow, second
  collector, …): none of them is equal to a display value on any unit (table "The other `0xf5xx`
  entries").
- **Circuit name.** The circuit of the 2522 file (owner's decision of 2026-12-18; `wrsol` from
  3.7.0, section "Circuit wrsol"): a client sees one solar controller with the same message
  names whichever file the scan loads (`15` with 2522, `fc` with 2422). The TypeSpec namespace
  is `wrsol_SW2422`, since TypeSpec merges namespaces of one name; the circuit comes from the
  file name. In the metadata a message key (`wrsol/<message>`) keeps the address and file of
  `15..wrsol.SW2522`, and the device `solar` lists `wrsol` twice, `{wrsol, 15, 15..wrsol.SW2522}`
  and `{wrsol, fc, fc..wrsol.SW2422}`; `scripts/metadata.py` checks that both files define each
  message alike but for its request ID.

**Selection by ebusd.** The name `fc..wrsol.SW2422` makes ebusd 26.1 select it for a scan answer
at `fc` with software 2422, whatever the ID (section "Selection by ebusd" above), and for no other
address or software. Checked on the fork branch `wrsol-240` (2026-12-18):
- `scripts/check.sh`: `--checkconfig` on both fork builds (1393 messages with circuit `wrsol`), the scan
  selection with the file's own composed answer, no file cut;
- the bench profile `wtc25a-0315-wrsol240-fc` (a copy of `wtc25a-0315-wrsol` with this WRSol at
  `fc` in place of the 2522 one, its identification composed from the scan result and the vendor
  document: `0a 10 57 52 53 6f 6c 24 22 11 12`), with stock ebusd 26.1 and the fork build:
  `scan fc: ;TEM;WRSol;2422;1112`, then
  `read scan config file tem/fc..wrsol.SW2422.csv for ID "wrsol", SW2422, HW1112`, no error
  (rerun after the circuit rename, same day).

  The profile has no answer to the file's reads: no `09 00` answer of a 2422 unit is on record.

**Fixtures.** None: no raw answer of a 2422 unit is published.

**Not verified.** Any of the seven values on a unit with software 2422; which tank the pair
measures on a given hydraulic variant; whether a WRSol 2.40 sends anything as master `f7` (the
bench assumes it is found by another master's identification requests).

**Collector power and error bits (2026-12-24).** DanielKnoop read two more addresses of the vendor
map on a WRSol 2.40 (software 2422) at `fc` ([pull request](https://github.com/aghulas/ebusd-configuration/pull/5)):
`09 00 36 f5 02` (SolarLeistung1) and `09 00 30 f4 02` (ErrorBits), both answered zero (`00 00`).
A zero shows that the unit answers the request, not what a value means: the unit of the power is
open (vendor kW, kneschi2's file ×10, the WRSol 2.0 tenths of a kW) and no fault was seen. They are
the hypotheses h442 and h443 (`CollectorPowerRaw`, `ErrorBits`), at the level `NOT_YET_CONFIRMED`,
in 4.4.0. The power was settled the same day (next paragraph); the error word needs a fault shown.

**Collector power of software 2422: tenths of a kW (2026-12-24).** The same owner compared the
power with the yield counters in the logs of their ebusd
([comment](https://github.com/aghulas/ebusd-configuration/pull/5#issuecomment-8029073134),
10:02 UTC; third-party data, decoded values, no raw telegram). Their file reads `36 f5 02` as an
unsigned word without a scale. They added the power up over time (trapezoidal rule), leaving out gaps
of more than 10 minutes and pairs with a value above 100, and set the energy beside the increase of
the partial yield (Gewinn1) and of the total yield:

| Period (2026) | Readings | Energy at 1 kW per count | At 0.1 kW per count | Increase of each counter |
|---|---|---|---|---|
| October to November, analysed on 15 November | 24,031 | 299.28 kWh | 29.93 kWh | 29 kWh |
| 22 November to 24 December | 47,425 | 271.46 kWh | 27.15 kWh | 26 kWh |
| the same, without the values of 55 | not given | not given | 26.20 kWh | 26 kWh |

- **The scale is ÷ 10, in kW.** Two periods agree with the counters, which count whole kWh, within
  about 1 kWh; 1 kW per count is ten times too much. It is the scale of the WRSol 2.0, read beside
  its display ("Average pump speed and collector power" above), and agrees with
  kneschi2's file (×10 on the same word). The vendor's map ("kW") is wrong by ten here as it is on the 2.0.
- **What it rests on.** No display was read beside the word. The unit of the counters on a 2422 is
  that of the manual (83054401: partial yield in kWh). The owner of this project took the
  comparison as sufficient on 2026-12-24.
- **Not explained.** In the second period, 1,839 values were not zero: 1,814 from 1 to 24 (0.1 to
  2.4 kW), fifteen of exactly 55, and ten from 65508 to 65534; the first period had ten above 100, 65524
  among them. The pump stood still within 60 s of all 25 of the second period. They may be a signed
  word a little below zero, or bad samples: the word stays unsigned, as on the 2.0, and such a
  sample would read about 6550 kW.
- **Definition.** `CollectorPowerRaw` becomes `CollectorPower` (UIN ÷ 10, kW), public, the message of
  `15..wrsol.SW2522` at its own address. No fixture: the fixtures check reads one file per
  circuit, the 2522 one for `wrsol`.
- **`ErrorBits`**: 9,552 readings from 22 November to 24 December, all zero. Still h443.

**What would make it a read.** One unit with software 2422: the raw answer of each of the seven
addresses (`ebusctl hex fc09000384f402` for `0xf484`, and so on) next to the display, and the
hydraulic variant number (asked on `aghulas/weishaupt-ebus#13`; a comment on
john30/ebusd-configuration#635 is approved for 2026-12-19).

**kneschi2's files (2026-12-20).** The owner of a WRSol 2.0 at `fc` (software 2422, display "SW
2.41, variant 57"; buffer tank, solar thermal, a gas boiler of another make feeding the buffer)
attached three files to john30/ebusd-configuration#635
([comment](https://github.com/john30/ebusd-configuration/issues/635#issuecomment-7891411565),
2026-12-20 17:40 UTC), read here the same day:

1. `Ram Adressen.xlsx`: one snapshot of 41 RAM addresses of his unit, under the vendor map's
   names, with the `ebusctl hex fc090003…` request, the answer, his own decoding (always ÷ 10)
   and a mark column without legend; a second sheet scans `fc 09 00` byte by byte over `0xf4xx`
   and `0xf5xx` at other moments. **No display value anywhere.**
2. `wrsol-ebus.pdf`: five scanned pages of the vendor chapter 11 "WRSol" (address `f7`, `07 00`,
   `09 00`, the RAM table): the document of "Vendor RAM map" above, not an independent source.
3. The WRSol 2.0 user manual (83054401, 02/2006), section 6.2: the values the display shows,
   with their units (partial yield in kWh, total yield in MWh, pump hours in h).

What they establish, and what not:
- **The snapshot decodes with the file's codecs**, as 16-bit values: `0xf484` `0x02c0` → 70.4 °C,
  `0xf488` `0x022b` → 55.5, `0xf51c` `0x00cd` → 20.5, `0xf58a` `0x02ac` → 68.4,
  `0xf530` `0x03e8` → 100.0 %, `0xf532` `0x003b` → 5.9 %, `0xf53e` `0x03bb` → 95.5 MWh. Plausible
  values from a 2422 unit at the addresses of the file, but none compared with the display: the
  file stays unconfirmed, no fixture and no bench answer (the table gives the values turned, so
  its bytes are not the wire's).
- **Scale disagreements, noted.** His ÷ 10 on `0xf53a` (`0x15be` = 5566, his 556.6) and `0xf540`
  (`0x4d3b` = 19771, his 1977.1) is his own guess; the manual gives the partial yield in kWh and
  the pump hours in h, as the file reads them (5566 kWh, 19771 h; with 95.5 MWh in total, about
  4.8 kW per pump hour, plausible). Not changed.
- **Buffer pair.** TPO / TPU (`0xf4f2`, `0xf4f4`) both read `0x0258` = 60.0, the manual's value
  for an absent sensor: nothing to define.
- `0xf530` at 100 % beside a collector at 20.5 °C: an output test or another moment; it says
  nothing on the speed's scale.

Asked of him on `aghulas/weishaupt-ebus#14` (2026-12-20): the display value beside the raw answer
of seven of these addresses, and the meaning of his marks.

### Other versions: what published sources hold (third party, read 2026-12-18)

The sources were read in full by this project's WRSol contact session:
- `john30/ebusd-configuration` issues #9 and #635;
- the simon42 community thread `t/60014`.

The bytes are listed here as the contact session reported them. They were not re-read for this
record.

- **Only one other comparison with the owner's figures.** Outside software 2522, it is on
  software 0100 (1.x, `TEM;21931;0100;0110` at `15`): `15 09 00 03 29 10 02` → `02 97 32`,
  12951 h, which is the solar pump hours the owner reports. No other version has a raw read set
  beside its display.
- **The 1.x family uses addresses `0x0exx`–`0x19xx`.** Software 0100 and 0120 have different
  maps. One owner reports that the 2.x `0xf5xx` addresses read nonsense on 0120.
- **Software 2422** (`fc`, "2.41, variant 57"):
  - The posted `fc.wrsol.csv` has the same seven addresses as the 2.40 file already known from
    another owner. The two are probably one source, not independent, and neither gives display
    values.
  - On that variant, `0xf484` / `0xf488` are named hot-water tank top / bottom (TSO / TSU), and
    the buffer bottom is a separate address (`0xf4f4`). The meaning of the 2522 file's
    `BufferTopTemp` / `BufferBottomTemp` may depend on the hydraulic variant. That is a reason
    to record the variant with any new read.
- **Software 0213** (`TEM;WRSOL;0213;6521` at `15`):
  - The two posted answers echo the address bytes (`84 85`, `88 89`), so they are not values.
  - The owner reports that a file written for software 0201 works on his unit.
- **Addresses:**
  - Every unit at `15` also sends as master `10`, a broadcast `fe 01` ("ES65  E OK") every
    5 minutes.
  - A 2016 owner reports a password-protected setting "ebus adresse 2..16" that changed the bus
    pace and the LED rate.
- **Software 0201** (`TEM;WRSOL;0201;6521` at `15`, john30/ebusd#1713): the owner's own file
  reads through service `10 06` with three-byte IDs (`00 0f 00` / `00 10 00` tank top / bottom,
  `00 0e 00` collector, `02 1e 00` power ×10), with `10 04` and `10 05`, not `09 00`. No answer
  bytes or display values are posted. If the 2.1 family uses another service set, that would
  explain why the 0213 unit's `09 00` answers echo the address. Not established.
- **A unit at `fc` read at `0xf484`** (john30/ebusd#1597): the v2.40 map, probably software 2422.
  No scan line or bytes are posted. The issue is an ebusd runtime regression, not a definition.
- **Candidates on 2522, not findings.** If the layout shift between versions (+`0x0c`) holds,
  the pump speed would sit at `0xf53c` and the collector power at `0xf542`. Both need a read with
  the pump running.

## Equipment

Third-party installations only (above). Not on the test installation, which has no solar
controller. Toolchain: TypeSpec emitter of the fork (pinned `0.31.0-weishaupt.2`), ebusd 26.1
stock and fork builds in Docker.

## Date

Scan answers as posted (2024-10-01, 2026-12-16); file and checks 2026-12-16; refusal reported and
reproduced, file dropped, 2026-12-17. Address setting read in the manuals 2026-12-17. Registers:
service, grab and panel comparison 2026-12-17 (15:30 to 16:11 UTC), file 2026-12-17; software 2422
file from the vendor map 2026-12-18. Pump speed: ramp and panel check 2026-12-18 (13:46 and 14:39
UTC), definition the same day. Average pump speed and collector power: reads beside the display
2026-12-19 (12:06 UTC), definitions the same day (3.9.0).

## Not verified

- No telegram of a WRSol was seen on a bus of this project; the scan answers are as posted.
- That every WRSol 2.0 / 2.51 reports software 2522 (two units agree).
- The registers on another unit of software 2522, and on any other software (the 2.1, software
  0201; the 2.40, software 2422, with the vendor map's addresses, which `tem/fc..wrsol.SW2422`
  uses from 3.7.0 without a read: section "Software 2422 file").
- The registers with the solar pump running: the seven values of 3.4.0 were compared with the
  panel at rest, in December (collector power 0.0 kW, pump speed 1 %). The pump speed
  (`0xf53c`) was read running on 2026-12-18, two panel points posted as decoded values only
  (section "Pump speed"). The average pump speed (`0xf53e`) and the collector power (`0xf542`)
  were read running on 2026-12-19 (section "Average pump speed and collector power"); a collector
  power above 6553.5 kW, or a negative one, cannot occur in UIN ÷ 10 and was not looked for.
- The collector power on software 2422 (not defined there: its scale is open).
- `0xf45e` as the device ID: the raw answer `ca 4a` (19146) matches the scan answer
  `TEM;19146;…` on one unit; a second unit would show that it follows the unit's ID.
- The other variables a variant shows (hot-water tank TSO / TSU, second collector field, …):
  not read.
- Whether the vendor tool's `SOL` form addresses the WRSol.
- The mapping of the setting *Adresse eBUS* (04-020) to bus addresses (section "eBUS address"):
  inferred from one point. Not read: the archived editions of the WRSol 2.0 and 1.0 manuals
  (83054404 and 83054304, 2002 to 2006), the German editions, and the vendor document
  "Implementierte eBUS-Befehle der Weishaupt-Geräte".
