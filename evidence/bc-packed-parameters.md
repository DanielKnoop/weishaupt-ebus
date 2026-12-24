# bc1 to bc4 — thirteen heating-specialist parameters that share a byte

## What

`InstallerParameters6` to `InstallerParameters9` of the WTC-GB automat (software 11.04), read only:
parameters of the block EEPROM `0x1b` to `0x51` that hold part of a byte only, left out of
`InstallerParameters1` to `5` ([bc-installer-parameters.md](bc-installer-parameters.md), "Not
verified").

| Message | ID | Field | EEPROM, bits | Parameter | Rule |
|---|---|---|---|---|---|
| `InstallerParameters6` | `f4 b2 30` | `PumpControlInterval` | `0x33`, 0 to 4 | P49 interval of the pump control | raw × 2, s |
| | | `PumpContinuous` | `0x38`, 7 | P40 continuous run of the pump | 0 off, 1 on |
| | | `DHWSwitchDiff` | `0x3b`, 4 to 7 | P51 hot-water switching difference | − raw, K |
| `InstallerParameters7` | `fa b2 3e` | `FrostProtectionTemp` | `0x42`, 0 to 4 | P23 frost protection | signed raw + 4 (sign as below), °C |
| | | `FunctionMFA2` | `0x48`, 4 to 7 | P14 function of output MFA2 | list |
| | | `FunctionVA1` | `0x49`, 0 to 3 | P15 function of output VA1 | list |
| `InstallerParameters8` | `f3 32 4b 02 23` | `PumpControlMode` | `0x4b`, 6 and 7 | P43 mode of the pump control | list, raw + 1 |
| | | `EbusSupply` | `0x4e`, 0 | P71 eBUS supply | 0 off, 1 on |
| | | `GasType` | `0x4e`, 1 | P11 gas | 0 natural gas, 1 liquid gas |
| | | `FlueGasDamper` | `0x4e`, 2 | P11 flue gas damper | 0 without, 1 with |
| | | `OutsideTempCorrection` | `0x23` | P20 outside sensor correction | signed, K |
| `InstallerParameters9`, only without a flue gas damper | `4f 12 47` | `FunctionH1` | `0x47`, 0 to 3 | P16 function of input H1 | list |
| | | `FunctionH2` | `0x47`, 4 to 7 | P17 function of input H2 | list |
| | | `FunctionMFA1` | `0x48`, 0 to 3 | P13 function of output MFA1 | list |

The coding of `InstallerParameters8` and `9` is that of the vendor tool on the simulated bus
([record](bc-packed-parameters-simulator-2026-12-24.md)); the rest of this section and the next are about
`InstallerParameters6` and `7`.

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
| P14 | `22` | 2 | feed pump | 2 |
| P15 | `a7` | 7 | heating pump by the room unit | 7 |

P49 also followed a change: 4 to 6 s on the display of boiler 2 moved the byte from `62` to `63`
([on-site-displays-2026-11-29.md](on-site-displays-2026-11-29.md), section 13).

ebusd (`v26.1-weishaupt.3`) decodes these bytes, put together at the addresses of the two new requests, to
the values of the table. This checks the definition, not the requests: it is no reading and is not in
`fixtures.toml`.

The names of the lists are those of the boiler manual (83251704, 1/2025-01, pages 46, 47 and 58).

## P13, P16 and P17: stored and shown differ

By the same table P13 is `0x48`, bits 0 to 3, P16 is `0x47`, bits 0 to 3, and P17 is `0x47`, bits 4 to 7.
They hold **2, 1 and 4**, while the display shows **9, 4 and 4**. The manual gives 9, 4 and 4 as fixed
settings when P11 is "natural gas with flue gas damper", as here.

They are therefore in a message of their own, `InstallerParameters9`, under an ebusd condition: it is available
only while `InstallerParameters8` reads `FlueGasDamper` = 0. With a damper, or while that message has not been
read, ebusd does not offer it. The other choices of the lists (9 for P13, 3 for P16 as the manual numbers it, 4
for P17: flue gas damper) are therefore not in them.

Tested with ebusd (stock v26.1 and `v26.1-weishaupt.3`) on a simulated bus with two boilers, one without and one
with a damper (`bench/profiles/two-wtc-gb-one-damper.toml`, answers composed from this coding): the message is
read on the first and absent on the second.

**Cost.** ebusd polls the message a condition tests: `InstallerParameters8` is read again and again, one request
about every 6 s for the whole bus, taking the boilers in turn (measured: 5 requests in 30 s with two boilers, at
ebusd's default poll interval of 5 s). It is the first message of these files that ebusd polls by itself.

**Correction, 2026-12-24, before any release.** `InstallerParameters7` first had a field `FunctionH2` for
P17, with the list of the manual (4 = flue gas damper), because the stored 4 and the displayed 4 agree. They
agree by chance. On the simulated bus ([record](bc-packed-parameters-simulator-2026-12-24.md)) the vendor tool
shows 4 for P17 whatever is stored while the damper is set, and without the damper the stored 4 is choice 0,
hot water release. The field is removed.

## The four requests on both boilers, 2026-12-24

Read-only window through a stock ebusd 26.1 in place of the bridge
([plan](../docs/ebusd-test-session-2026-12-24/README.md)): 8 messages, no write line, no `--enablehex`, no scan.
Four rounds, 06:42:03 to 06:43:03, the same bytes in each. One read (`4f 12 47` at `18`, third round) got a NAK and
was answered in the three others. No restart or fault of a boiler; bridge back with its ten circuits. The bytes
are from the round-by-round record of the window; ebusd's own log lines of the answers were not kept.

| Message | Request | `08` | `18` | Decoded |
|---|---|---|---|---|
| `InstallerParameters6` | `f4 b2 30` | `00 32 32 64 62 25 14 28 19 01 3c 1e 50` | the same | P49 4 s, P40 off, P51 −5 K |
| `InstallerParameters7` | `fa b2 3e` | `00 17 64 64 03 09 08 0d 21 a1 41 22 a7` | the same | P23 5 °C, P14 feed pump, P15 heating pump by the room unit |
| `InstallerParameters8` | `f3 32 4b 02 23` | `00 c2 01 15 55 00` | `00 c2 02 15 45 00` | P43 plate heat exchanger, P71 on, natural gas, damper, P20 0 K |
| `InstallerParameters9` | `4f 12 47` | `00 41 22` | `00 41 22` | not in effect with the damper |

They are the bytes read at these addresses on 2026-11-22. P49 of boiler 2 is back at 4 s after its change of 2026-11-29.

## Not verified

- **One value each on a boiler**, but for P49. Other values, the sign of P23 included, are shown by the
  vendor tool on the simulated bus only ([record](bc-packed-parameters-simulator-2026-12-24.md)).
- **P40 = 1** would make `InstallerParameters3` show P41 128 too high, since it reads the whole byte `0x38`.
- **`InstallerParameters9` in effect on a boiler**: both boilers here have a damper. Its request is answered (above),
  its values have been compared with a display on none.
- **Left out:** P34, seen only as off. P10: bits not found. P47: the tool reads three bits (`0x4b`, 0 to 2, at
  most 7), while the manual (83251704, page 48) gives 1 to 12 K; the coding above 7 K is not known.

## Equipment

Two WTC 250 condensing boilers with WCM-CPU automats (firmware 11.0e, scan `SW=1104;HW=0501`) in cascade
under a system manager.

## Date

Readings of 2026-11-22, 2026-11-29 and 2026-12-23; put together on 2026-12-24;
the four requests read the same day.
