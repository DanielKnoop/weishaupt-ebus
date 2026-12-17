# sol — WRSol solar controller: identification and file selection

## What

No file is shipped for the Weishaupt WRSol 2.0 solar controller since 3.2.2. Releases 3.1.0 to
3.2.1 shipped `tem/15..sol.SW2522` (fork, `src/tem/15..sol.SW2522.tsp`, removed in fork commit
"tem: drop the WRSol identification file, refused by ebusd after a scan"), selected for software
2522 (version 2.51). It held one message, `Id`, the library's identification read (`07 04`)
addressed to the controller, and ebusd refused it on every installation after a scan: see
"Refused after a scan". No register of the controller is defined: see "Registers: why none
yet". The scan answers and the selection below stay the record for a file that returns with the
first register read against the controller's display.

The archives of 3.1.0 to 3.2.1 carried the file under `tem/` (the folder ebusd searches for
manufacturer TEM), the fork's own TEM files only; upstream's `tem/` files are not shipped (its
`tem/15.tsp`, a heat pump, is not compiled upstream either). The archives of 3.2.2 have no
`tem/` folder.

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

Nothing else can go in the file (no register established), and an empty namespace compiles to no
file: the file is dropped. Nothing is lost on an installation, which never loaded it: the scan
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

**Clients.** Nothing of the definitions depends on the WRSol's address (no file since 3.2.2; the
metadata has no WRSol device). The installation reports of the integration and the bridge
(`report_core.py`, target `wrsol`) send their WRSol reads to slave `15` only, filtered by
manufacturer TEM: a WRSol at another address gets none.

## Registers: why none yet

Two published lists name the controller's values, and they disagree on the addresses:

| Value | DanielKnoop `tem/fc.wrsol.csv` (WRSol 2.40, `09 00` at `fc`, "tested with ebusd 26.1") | ThomasPietrzak `15..sol.tsp` (WRSol 2.0 / 2.51, `09 02` at `15`, not checked systematically) | Difference |
|---|---|---|---|
| buffer top | `0xf484` | `0xf48a` | +6 |
| buffer bottom | `0xf488` | `0xf48e` | +6 |
| collector | `0xf51c` | `0xf528` | +0x0c |
| yield, partial | `0xf53a` | `0xf546` | +0x0c |
| yield, total | `0xf53e` | `0xf54a` | +0x0c |
| collector pump hours | `0xf540` | `0xf54c` | +0x0c |
| collector maximum | `0xf58a` | `0xf596` | +0x0c |

(Both GPL-3.0; DanielKnoop cites the vendor document "Implementierte eBUS-Befehle der
Weishaupt-Geräte", chapter 11, which is not on the vendor portal under that title.) The constant
shifts fit two software versions with the same layout, but neither list comes with a read and the
value the controller's display showed, and no WRSol answer of any register is on record. Rule 3:
no register enters on them.

**First answers, WRSol 2.0 at `15` (software 2522), 2026-12-17**
([#8, 15:30](https://github.com/aghulas/weishaupt-ebus/issues/8#issuecomment-7811032801) and
[15:37 UTC](https://github.com/aghulas/weishaupt-ebus/issues/8#issuecomment-7811239737)):

- **Service `09 00` answers, `09 02` gives zeros.** ebusd's `find -h` for the buffer top shows
  `31150900038af402 / 021702`: master `31`, service `09 00`, register `0xf48a`, answer `0x0217`
  = 535, read as 53.5 °C.
- **Decoded `09 00` answers at the right-hand column's addresses:**
  - buffer top 53.5;
  - buffer bottom 29.1;
  - collector 28.9;
  - partial yield 7724 kWh;
  - total yield 107.7;
  - collector pump hours 22017;
  - collector maximum 54.0.
- **The counters** agree with the owner's panel check of 2026-12-16. **The temperatures** have no
  display value taken at the same moment yet.
- **No other reader:** a `grab` of that bus shows no telegram from master `10`; only ebusd (`31`)
  reads `15`. A WRSol file therefore depends on no system manager.

These answers support the right-hand column with service `09 00` for software 2522. They are not
enough for rule 3 until each temperature is read next to the display.

Other sources checked, none of which gives a WRSol register:

- Vendor manual *Régulation solaire WRSol 2.0* (83258305, 10/2008): wiring, hydraulic variants
  and menus; sensor names (TKO collector, TPO / TPU buffer top / bottom, TSO / TSU hot-water
  tank top / bottom, pp. 9–11), no bus data.
- Vendor manual *Passerelle Unigate eBUS / Modbus 2.0* (83272304, 1/2024-05): its solar data
  (section 10.2, p. 43) are those of the WCM-SOL, at `10` / `f1` (pp. 7, 40), a different product.
- Vendor diagnosis tool, `SOL` form ([vendor-software-analysis.md](vendor-software-analysis.md),
  [register-candidates.csv](register-candidates.csv), 83 items): `50 22` register numbers
  (buffer top 118, collector T1 2601, …), two of them read "at address 0xf1"; whether that form
  serves the WRSol or only the WCM-SOL is not known, and its numbers match neither list above.

## Equipment

Third-party installations only (above). Not on the test installation, which has no solar
controller. Toolchain: TypeSpec emitter of the fork (pinned `0.31.0-weishaupt.2`), ebusd 26.1
stock and fork builds in Docker.

## Date

Scan answers as posted (2024-10-01, 2026-12-16); file and checks 2026-12-16; refusal reported and
reproduced, file dropped, 2026-12-17. Address setting read in the manuals 2026-12-17.

## Not verified

- No telegram of a WRSol was seen on a bus of this project; the scan answers are as posted.
- That every WRSol 2.0 / 2.51 reports software 2522 (two units agree).
- Which register list (if either) holds on software 2522, and with which service (`09 00`,
  `09 02` or `50 22`). Settled by one read of the buffer top both ways against the display:
  `ebusctl hex 150902038af402` and `ebusctl hex 150900038af402` (without `-n`), then the same with
  `0x84f4`; read-only.
- Whether the vendor tool's `SOL` form addresses the WRSol.
- The mapping of the setting *Adresse eBUS* (04-020) to bus addresses (section "eBUS address"):
  inferred from one point. Not read: the archived editions of the WRSol 2.0 and 1.0 manuals
  (83054404 and 83054304, 2002 to 2006), the German editions, and the vendor document
  "Implementierte eBUS-Befehle der Weishaupt-Geräte".
