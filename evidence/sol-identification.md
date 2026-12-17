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
reproduced, file dropped, 2026-12-17.

## Not verified

- No telegram of a WRSol was seen on a bus of this project; the scan answers are as posted.
- That every WRSol 2.0 / 2.51 reports software 2522 (two units agree).
- Which register list (if either) holds on software 2522, and with which service (`09 00`,
  `09 02` or `50 22`). Settled by one read of the buffer top both ways against the display:
  `ebusctl hex 150902038af402` and `ebusctl hex 150900038af402` (without `-n`), then the same with
  `0x84f4`; read-only.
- Whether the vendor tool's `SOL` form addresses the WRSol.
