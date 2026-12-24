# bc1 to bc4 — seven heating-specialist parameters that share a byte

## What

`InstallerParameters6` and `InstallerParameters7` of the WTC-GB automat (software 11.04), read only:
parameters of the block EEPROM `0x1b` to `0x51` that hold part of a byte only, left out of
`InstallerParameters1` to `5` ([bc-installer-parameters.md](bc-installer-parameters.md), "Not
verified").

| Message | ID | Field | EEPROM, bits | Parameter | Rule |
|---|---|---|---|---|---|
| `InstallerParameters6` | `f4 b2 30` | `PumpControlInterval` | `0x33`, 0 to 4 | P49 interval of the pump control | raw × 2, s |
| | | `PumpContinuous` | `0x38`, 7 | P40 continuous run of the pump | 0 off, 1 on |
| | | `DHWSwitchDiff` | `0x3b`, 4 to 7 | P51 hot-water switching difference | − raw, K |
| `InstallerParameters7` | `fa b2 3e` | `FrostProtectionTemp` | `0x42`, 0 to 4 | P23 frost protection | signed raw + 4 (sign as below), °C |
| | | `FunctionH2` | `0x47`, 4 to 7 | P17 function of input H2 | list |
| | | `FunctionMFA2` | `0x48`, 4 to 7 | P14 function of output MFA2 | list |
| | | `FunctionVA1` | `0x49`, 0 to 3 | P15 function of output VA1 | list |

## How it was established

1. **The bits, from the vendor tool's symbol table** for this automat (`WH11928`, rows of
   [register-candidates.csv](register-candidates.csv)): address, mask, factor, offset and range of each. The
   same table is the one whose addresses the tool's developer window confirms byte by byte for this
   block ([automat-firmware-tables.md](automat-firmware-tables.md)). Table and window give no mask for P49; its
   range, 2 to 62 in steps of 2, is that of five bits.
2. **The displayed values**, both boilers, 2026-11-22, in the tool's "Heating specialist" tab, and P13, P14
   and P15 on the display of boiler 1 on 2026-12-23
   ([boiler-room-readings-2026-12-23.md](boiler-room-readings-2026-12-23.md)).
3. **The bytes on the bus**, both boilers, 2026-11-22, in the answers to `InstallerParameters3` and `4`
   (`bc-installer-parameters.md`, "Telegrams"). They are the same on both.

| Parameter | Byte | Bits | Decoded | Displayed |
|---|---|---|---|---|
| P49 | `62` | 2 | 4 s | 4 s |
| P40 | `01` | 0 | off | 0 |
| P51 | `50` | 5 | −5 K | −5 K |
| P23 | `09` | 9 | 9 − 4 = 5 °C | 5 °C |
| P17 | `41` | 4 | flue gas damper | 4 |
| P14 | `22` | 2 | feed pump | 2 |
| P15 | `a7` | 7 | heating pump by the room unit | 7 |

P49 also followed a change: 4 to 6 s on the display of boiler 2 moved the byte from `62` to `63`
([on-site-displays-2026-11-29.md](on-site-displays-2026-11-29.md), section 13).

ebusd (`v26.1-weishaupt.3`) decodes these bytes, put together at the addresses of the two new requests, to
the values of the table. This checks the definition, not the requests: it is no reading and is not in
`fixtures.toml`.

The names of the lists are those of the boiler manual (83251704, 1/2025-01, pages 46, 47 and 58).

## P13 and P16: stored and shown differ

By the same table P13 is `0x48`, bits 0 to 3, and P16 is `0x47`, bits 0 to 3. They hold **2 and 1**, while
the display shows **9 and 4**. The manual gives 9 and 4 as fixed settings when P11 is "natural gas with
flue gas damper", as here, and 2 and 1 as the factory values. The stored nibble is then probably the setting
without the damper. No field is made of them: it would show a function that is not in effect.

## Not verified

- **The two requests.** No answer to `f4 b2 30` or `fa b2 3e` is on record, so there is no reading of them in
  `fixtures.toml`. They have the form (twelve bytes of EEPROM) of `InstallerParameters1` to `4`, which both
  boilers answer; their check byte is computed by the routine that gives those of the known reads.
- **One value each**, but for P49. P40 is seen as 0 only. The sign of P23 (raw 26 to 31 for −10 to −5 °C)
  rests on the table's type and range.
- **P40 = 1** would make `InstallerParameters3` show P41 128 too high, since it reads the whole byte `0x38`.
- **P17**: the table gives the range 4 to 7, the manual the values 0, 2, 3, 4 and 5. The list is the
  manual's; only 4 is seen.
- **Left out:** P20 and P34 are seen only as 0 and off, which shows no scale. P47: the low nibble of
  `0x4b` (2) agrees with the 2 K displayed, but the table gives no mask. P10, P11, P43 and P71: bits not
  established.

## Equipment

Two WTC 250 condensing boilers with WCM-CPU automats (firmware 11.0e, scan `SW=1104;HW=0501`) in cascade
under a system manager.

## Date

Readings of 2026-11-22, 2026-11-29 and 2026-12-23; put together on 2026-12-24, nothing read for it.
