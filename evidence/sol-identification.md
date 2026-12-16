# sol — WRSol solar controller: identification and file selection

## What

`tem/15..sol.SW2522` (fork, `src/tem/15..sol.SW2522.tsp`): the file ebusd loads for a Weishaupt
WRSol 2.0 solar controller with software 2522 (version 2.51). It holds one message, `Id`, the
library's identification read (`07 04`: manufacturer, device ID, software, hardware) addressed to
the controller. No register of the controller is defined: see "Registers: why none yet".

The release archives carry it under `tem/` (the folder ebusd searches for manufacturer TEM), the
fork's own TEM files only; upstream's `tem/` files are not shipped (its `tem/15.tsp`, a heat pump,
is not compiled upstream either).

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
empty ID matches every ID. `15..sol.SW2522` therefore loads for both units above and for no other
software. Checked on 2026-12-16 with the compiled tree of the fork branch (root files, `wolf/`,
`tem/15..sol.SW2522.csv`), each scan answer injected as if received, nothing sent to a bus:

```
ebusd --checkconfig --configpath=/cfg --scanconfig --inject=stop "1015070400/0a10313931343625221112"
[main notice] read scan config file tem/15..sol.SW2522.csv for ID "19146", SW2522, HW1112
ebusd --checkconfig --configpath=/cfg --scanconfig --inject=stop "1015070400/0a10313739323925221112"
[main notice] read scan config file tem/15..sol.SW2522.csv for ID "17929", SW2522, HW1112
```

Same lines from the stock image `john30/ebusd:v26.1` (ebusd 26.1.26.1) and from the fork builds
`v26.1-weishaupt.1` and `v26.1-weishaupt.2`. A software `0201` answer finds no file
(`no file from tem with prefix 15 matches …, SW0201, HW6521`). Without the scan,
`ebusd --checkconfig` on the same tree: 1 196 messages on all three builds, 1 195 without the file.

**`Id`.** The library model (`Ebus.Id.Id`, `07 04`), the read every scan sends to every slave;
its fields are those of the answers above. Nothing specific to the WRSol is assumed.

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

Scan answers as posted (2024-10-01, 2026-12-16); file and checks 2026-12-16.

## Not verified

- No telegram of a WRSol was seen on a bus of this project; the scan answers are as posted.
- That every WRSol 2.0 / 2.51 reports software 2522 (two units agree); a WRSol 2.1, 2.40 or
  another version gets no file.
- Which register list (if either) holds on software 2522, and with which service (`09 00`,
  `09 02` or `50 22`). Settled by one read of the buffer top both ways against the display:
  `ebusctl hex 150902038af402` and `ebusctl hex 150900038af402` (without `-n`), then the same with
  `0x84f4`; read-only.
- Whether the vendor tool's `SOL` form addresses the WRSol.
