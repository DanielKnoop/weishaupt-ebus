# Vendor tool on the simulated bus: WTC-GB settings that share a byte, 2026-12-24

## What

Which bits of EEPROM `0x1b` to `0x51` of the WTC-GB automat (software 11.04) the vendor's service tool shows as
which installer parameter. The tool read `scripts/toolsim.py`, not a boiler: this establishes the **coding of a
setting**, not a state or an answer of a real automat.

## How

- Start: the bytes recorded on boiler 1 on 2026-11-22 ([bc-installer-parameters.md](bc-installer-parameters.md)).
- 38 steps in two rounds, each changing only the bytes below, with the check byte of the block recomputed.
  After each step the "Heating specialist" tab was read again and compared with the start.
- Checked in the log of the simulator: each read carried the bytes of its step, and the tool wrote nothing. The
  start bytes, read at the beginning and at the end of each round, gave the same screen.

## Settings found

| Parameter | EEPROM, bits | Rule | Seen (byte: shown) |
|---|---|---|---|
| P43 mode of the pump control | `0x4b`, 6 and 7 | raw + 1 | `05`: 1, `4c`: 2, `82`: 3, `c2`: 4 |
| P47 | `0x4b`, 0 to 2 | raw, K | `c8`: 0, `c9`: 1, `c2`: 2, `cb`: 3, `cc`: 4, `05`: 5, `cf`, `c7`: 7 |
| P20 | `0x23`, whole byte | signed, K | `fd`: −3, `00`: 0, `04`: 4 |
| P11 gas | `0x4e`, 1 | 0 natural gas, 1 liquid gas | `55`: natural gas, `57`: liquid gas (both with damper) |
| P11 flue gas damper | `0x4e`, 2 | 0 without, 1 with | `51`: without, `55`: with |
| P71 eBUS supply | `0x4e`, 0 | 0 off, 1 on | `54`: 0, `55`: 1 |
| P12 boiler address | `0x4c`, whole byte | 0 "1", 1 A, 2 B | `00`, `01`, `02` |

P47 is not defined: the manual (83251704, page 48) gives it 1 to 12 K, more than the three bits the tool reads
(`cc`, whose low half is 12, is shown as 4). The others are, in `InstallerParameters8` and `9`
([bc-packed-parameters.md](bc-packed-parameters.md)).

In `0x4b`, bits 3 to 5 change nothing on the tab (`c8` to `cf` for bit 3, `f2` for bits 4 and 5).

## Values of the settings already defined

| Parameter | Seen (byte: shown) |
|---|---|
| P49, `0x33` | `61`: 2 s, `62`: 4 s, `7f`: 62 s |
| P40, `0x38` | `01`: 0, `85`: 1; P41 is then shown as 5 min, without bit 7 |
| P51, `0x3b` | `30`: −3 K, `50`: −5 K, `a0`: −10 K |
| P23, `0x42` | `09`: 5 °C, `1a`: −10 °C, `1f`: −5 °C |
| P14, `0x48` high | 2, 4 and 8 shown as 2, 4 and 8 |
| P15, `0x49` low | 0, 3 and 7 shown as 0, 3 and 7 |

## P13, P16 and P17 depend on the flue gas damper

With the damper (`0x4e` bit 2 set) the tab shows 9, 4 and 4, greyed, whatever is stored. Without it:

| Parameter | Bits | Stored: choice shown |
|---|---|---|
| P13 | `0x48`, 0 to 3 | 0, 1, 2, 3, 4, 6, 7, 8: the same number |
| P16 | `0x47`, 0 to 3 | 0: 0, 1: 1, 2: 3; 3 and 4 empty |
| P17 | `0x47`, 4 to 7 | 4: 0, 5: 2, 6: 3, 7: "-"; 0 to 3 empty |

## Not found

- **External sensor connected**: clearing bit 4 of `0x4e` (`45`, the byte of boiler 2, which showed "no") left
  "yes", also with the address of boiler 2 and after opening the window again. That bit is not what the tab shows.
- **P10**: no bit of `0x4d` or `0x4e`, nor `0x27` = `18`, `1b`, `09`, `39`, changed it.
- The other bits of `0x4d` and `0x4e` changed nothing on this tab. The A parameters stayed empty.

## Not verified

No boiler was read or written. The values of the first table other than the recorded ones have not been
compared with a boiler display.

## Equipment

The simulated bus with the profile of two WTC 250 condensing boilers (firmware 11.0e, scan
`SW=1104;HW=0501`); the tool's window of boiler 1.

## Date

2026-12-24.
