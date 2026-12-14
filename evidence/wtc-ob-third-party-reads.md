# Oil boiler WTC-OB: register reads and status bits from another installation

## What

Read-only results from the owner of an oil boiler WTC-OB 35-B (third party,
`aghulas/weishaupt-ebus#2`), in answer to four checks proposed there on 2026-12-13. **Every row
below is third-party data, read on another installation**: not on the test site of this
project, with the reporter's own ebusd and definitions, one request at a time. Nothing was sent
from here.

| Item | Request ID (`50 22` to `08`) | Answer as reported | Reading | Same ID on the WTC-GB here |
|---|---|---|---|---|
| Flow temperature | `28 0d 00` (register `0x000d`) | not quoted; polled for a week | equals the panel's i30, which the reporter reads at register ID `94 1d 0c` (written `1d 94` in the answer): median difference 0.0 | `SupplyTemp`, i35 on the WTC-GB panel |
| Return temperature | `24 16 00` (register `0x0016`) | not quoted | 59.0 °C, with i30 at 62 °C and the reporter's own pipe sensor on the boiler return at 58.1 °C at the same moment | `ReturnTemp`, i37 on the WTC-GB panel |
| Register `0x0199` | `45 99 01` | `32 f0` | not the automat software: the scan reports `0520`, the label WCM-CPU 5.2 | answers `11 04`, the automat software 11.04 (`SoftwareVersionCPU`) |
| Register `0x019a` | `a1 9a 01` | `00 80` | no value (the label says WCM-CUI 5.0) | `SoftwareVersionCUI` |
| Register `0x0286` | `66 86 02` | `70 fe` | −40.0 °C: no sensor fitted, a single boiler without hydraulic separator | `HydraulicSeparatorTemp`; `70 fe` is "sensor not fitted" in the register survey here |

Only the three answers in code marks were quoted as bytes; for `28 0d 00` and `24 16 00` the
reporter gave the decoded values only.

### Status broadcast `50 0a`

The boiler broadcasts `f1 fe 50 0a`, 13 data bytes, about every 30 s, with nothing else on the
bus asking for it (reporter's write-up linked from the issue, J0EK3R/ebusd-configuration-weishaupt#11).
Bytes are counted from 0, as in [boiler-status-demand-bits.md](boiler-status-demand-bits.md):
byte 0 is the first data byte, byte 1 the operating phase.

Byte 3, logged over 13 days, about 590 burner starts:

| Bit | Mask | Field in the definitions | On the WTC-OB, reported |
|---|---|---|---|
| 1 | `02` | `BurnerStatus` | heating release from input H1 (a room-thermostat relay), and only that: 4 tank charges started with it off |
| 5 | `20` | `Fan` | never set |
| 6 | `40` | `CircPump` | diverter valve on the radiator side |
| 7 | `80` | `DHWPump` | diverter valve on the hot-water side |
| 0, 2, 3, 4 | `01`, `04`, `08`, `10` | `ManualStartUp`, `Ukn3_3`, `Service`, `Ukn3_5` | never set |

Byte 2, from the same write-up: bit 3 flame, bit 4 oil valve of stage 1, bit 5 oil valve of
stage 2, as `Flame`, `GasValve1`, `GasValve2` here; bit 6 (`Pump`) stays 0 while the boiler pump
runs. No raw `50 0a` telegram of this boiler was quoted.

On the WTC-GB under a system manager, bits `02` and `20` both follow the power request of the
manager ([boiler-status-demand-bits.md](boiler-status-demand-bits.md)). On this boiler without a
manager, `02` follows the H1 release and `20` never sets. Either `20` appears only with a
manager, or the oil firmware does not use it; one installation of each cannot tell which.

The broadcast goes to `fe` from the automat's master address. By its ID it matches `KaStatus` of
the common file `broadcast.csv`, which ebusd loads whatever the scan says; no telegram of this
boiler was decoded with these definitions (see "Not verified").

## Loading of the first WTC-OB file

`08.w.ob.HW5103` (flow and return temperature only) is selected by the hardware of the scan
answer. Checked offline on 2026-12-14, as in [bc-automat-software.md](bc-automat-software.md):
ebusd `v26.1-weishaupt.2` in a container, no bus (`-d /dev/null`), `--scanconfig`, the archive
layout (root files, `wolf/` as `kromschroeder/`), the scan answer at `08` injected
(`--inject=stop ff08070400/<answer>`). The "read scan config file" line of the log:

| Scan answer injected | File read |
|---|---|
| `0a50572320202005205103` (`W#`, `0520`, `5103`) | `kromschroeder/08.w.ob.HW5103.csv for ID "w", SW0520, HW5103` |
| `0a50572020202011040501` (`W`, `1104`, `0501`) | `kromschroeder/08.w.bc1.SW1104.csv for ID "w", SW1104, HW0501` |
| `0a50572020202003150301` (`W`, `0315`, `0301`) | `kromschroeder/08..hc.csv for ID "w", SW0315, HW0301` |

Loaded all at once (`--scanconfig=off`), the set is refused: `error reading config files …
wolf/08.w.bc1.SW1104.csv:6: ERR: duplicate entry, duplicate ID`, because the two files of `08`
read the same two registers. The upstream `vaillant/` folder is refused the same way
(`15.vai.csv: duplicate ID`), and ebusd uses `--scanconfig` by default only when no
`--configpath` is given.

## Heating-specialist parameters (answer of 2026-12-14, 11:05 UTC)

Second answer on the same issue, to the reads proposed from
[oil-series-vendor-table.md](oil-series-vendor-table.md). Third-party data, read on another
installation, with the reporter's own definitions, one request at a time, a few seconds apart,
burner running; "nothing odd" reported.

### The eight registers of the oil form

All answered, and each matched the panel. **Decoded third-party values only: no raw answer
(frame) was reported**, so these registers have no fixture yet.
Request IDs as proposed in [oil-series-vendor-table.md](oil-series-vendor-table.md), "Proposal: reads the WTC-OB owner could try".

| P | Register | Request ID (`50 22` to `08`) | Reported value |
|---|---|---|---|
| P33 | `0x1003` | `f4 03 10` | 120.0 (°C) |
| P36 | `0x1033` | `78 33 10` | 25.5 (kW) |
| P37 | `0x1034` | `b0 34 10` | 35.0 (kW) |
| P39 | `0x0033` | `68 33 00` | 1.0 (bar) |
| P62 | `0x0c48` | `2c 48 0c` | 30 (s) |
| P63 | `0x102d` | `04 2d 10` | 70 |
| P77 | `0x1036` | `08 36 10` | raw 176; 3500 + 20 × 176 = 7020 rpm, 702 on the panel (tens of rpm) |
| P78 | `0x1037` | `54 37 10` | raw 120; 2700 + 20 × 120 = 5100 rpm, 510 on the panel |

### The parameter block, `50 00` area 2

Read from EEPROM `0x3a` to `0x75`, 12 bytes per read; each answer started with the status
byte `00`, left out below. The bytes, as reported:

```
3a: 00 00 ff 00 ff 00 00 00 00 00 00 00
46: 00 01 00 00 b1 00 04 01 04 00 00 3c
52: fe 00 1e 05 08 4b 0a 01 05 00 00 05
5e: 3c 3c 04 14 3c 23 0a 05 32 0f 02 19
6a: 00 00 10 00 00 00 00 01 00 00 b1 00
```

The same four reads that hold parameters, as `InstallerParameters1` to `4` of
`08.w.ob.HW5103` send them and with the answers as reported (status byte `00` first). The
request is not quoted by the reporter: it is the one the definition sends for 12 bytes of
EEPROM (`b2`) from the address, its first byte the check byte computed with the routine of
`docs/ebus-protocol.md` (`scripts/register-survey.py`, `crc`), which gives `fe b2 3a` and
`87 b2 43` as proposed in the vendor record. Decoded as the definition reads them:

| Read | Request (`50 00` to `08`) | Answer | Decoded |
|---|---|---|---|
| `InstallerParameters1` | `fe b2 3a` | `00 00 00 ff 00 ff 00 00 00 00 00 00 00` | P11 0 |
| `InstallerParameters2` | `82 b2 46` | `00 00 01 00 00 b1 00 04 01 04 00 00 3c` | P40 0, P71 1, P19 0, P10 177 (`b1`), P12 byte 0 (not defined, see below), P13 4, P14 1, P15 4, P16 0, P17 0, P18 60 |
| `InstallerParameters3` | `96 b2 52` | `00 fe 00 1e 05 08 4b 0a 01 05 00 00 05` | P20 −2, P21 0, P22 15.0, P23 5, P30 8, P31 75, P32 10, P46 1, P49 5, P34 0, P38 0, P41 5 |
| `InstallerParameters4` | `9a b2 5e` | `00 3c 3c 04 14 3c 23 0a 05 32 0f 02 19` | P42 60, P43 60, P47 4, P48 20, P45 60, P44 35, P50 10, P51 5 (−5 K on the panel), P52 50, P53 15 (−15 K on the panel), P54 2, P70 2500 h (25 × 100) |

Under the `WH04370` layout (table of section 5 of the vendor record), every P value the
reporter knows from the panel matches: P11 0, P13 4, P14 1, P15 4, P16 0, P17 0, P20 −2, P21 0,
P22 15.0, P23 5, P30 8, P31 75, P32 10, P34 0 (panel `---`), P38 0, P40 0, P41 5, P42 60, P43
60, P44 35, P45 60, P46 1, P50 10, P51 −5, P52 50, P70 25 (panel 250, tens of hours). P20, P42,
P43 and P50 had been changed by the reporter in the weeks before, so the block is the live one.
P10 reads `b1` (panel `wap`). **One mismatch: P12 at `0x4b` reads `00` where the panel shows 1**,
the same 0 as register `0x0178`; it may be stored as the panel value minus one. Read but not on
the reporter's panel list: P18 60, P19 0, P47 4, P48 20, P49 5, P53 −15, P54 2, P71 1. The
layout of the older oil tables, nine bytes lower, does not fit.

Checked here against the bytes above (2026-12-14): each of those values is the byte the
vendor record gives for its field (P51 and P53 with factor −1, P22 with 0.5, P20 signed), and
the nine bytes from `0x6d` repeat those from `0x43` (`00 00 00 00 01 00 00 b1 00`), the
reporter's "second copy". The last byte of the block, `0x6c`, reads `10`; whether it is a check
byte, as `0x51` on the WTC-GB, is not established.

### The fifteen A registers

All answered; values as reported, decoded third-party values with no raw frame and no panel
comparison. Register numbers from [oil-series-vendor-table.md](oil-series-vendor-table.md),
section 5; the request ID is the definition's (check byte computed as above).

| A | Register | Request ID (`50 22` to `08`) | Reported value |
|---|---|---|---|
| A17 | `0x1043` | `8c 43 10` | 1000 |
| A23 | `0x1044` | `44 44 10` | 2 |
| A24 | `0x1045` | `18 45 10` | 0 |
| A25 | `0x1046` | `fc 46 10` | 0 |
| A26 | `0x026c` | `32 6c 02` | 1000 |
| A27 | `0x1047` | `a0 47 10` | 2 |
| A28 | `0x0208` | `5a 08 02` | 100 |
| A32 | `0x1048` | `30 48 10` | 1000 |
| A35 | `0x1049` | `6c 49 10` | 650 |
| A36 | `0x104a` | `88 4a 10` | 600 |
| A37 | `0x104b` | `d4 4b 10` | 40 |
| A38 | `0x104c` | `1c 4c 10` | 4 |
| A39 | `0x104d` | `40 4d 10` | 8 |
| A41 | `0x104e` | `a4 4e 10` | 700 |
| A43 | `0x104f` | `f8 4f 10` | 25 |

Their meaning and scaling are not in the vendor tool's code: `08.w.ob.HW5103` defines them as
raw 16-bit values (`ParameterA17` …), read only.

### What `08.w.ob.HW5103` defines from this section, and what not

Read only, no write message (nothing was written to an oil boiler). Defined: the eight
registers, `InstallerParameters1` to `4` (the four reads above), the fifteen A registers.
**Not defined: P12** (EEPROM `0x4b`): it reads `00` where the panel shows 1, and how it is stored
cannot be told from one reading; the byte is skipped until a second reading (another value on
the panel) settles it. Not defined either: the bytes of area 2 below `0x43` other than P11, and
the tail `0x6a`–`0x75` (the end of the block and the start of its second copy).

## How it was established

By the reporter, on their installation, with a stock ebusd 26.1 and an eBUS adapter (source
`31`), read-only, burner off or running, one request at a time; answers posted on
`aghulas/weishaupt-ebus#2` on 2026-12-14 (09:23 and 09:25 UTC). The four checks were proposed
there on 2026-12-13. Compared here with the definitions and records of the WTC-GB only; no
read of this record was repeated here.

Manual references (WTC-OB 20 … 35-B installation manual 83314005, 1/2024-06): info values pp.
45–46 (i30 flow; return temperature i36, hidden depending on the installation variant, and not
in the info list of the reporter's panel), heating-specialist parameters pp. 47–51. Where the
vendor tool finds the oil parameters: [oil-series-vendor-table.md](oil-series-vendor-table.md).

## Equipment

- Third party: one oil boiler WTC-OB 35-B (two-stage burner), automat scan `W`, software `0520`,
  hardware `5103`, labels WCM-CPU 5.2 and WCM-CUI 5.0. Single boiler: no system manager, no room
  unit; a room-thermostat relay on H1, the outdoor sensor, a diverter valve to a hot-water tank,
  one boiler pump.
- Compared with: two WTC-GB 250 automats, scan `W`, software `1104`, hardware `0501`, under a
  WCM-KA system manager (this project's test site).

## Date

2026-12-14 (answers reported at 09:23, 09:25 and 11:05 UTC); the flow comparison covers the
week before, the status log the 13 days before.

## Not verified

- **Raw answers of `28 0d 00` and `24 16 00`**: only decoded values were reported, so there is
  no telegram to transcribe into `fixtures.toml`.
- **Whether i36 is the return sensor read by `0x0016`**: the panel does not show i36 on this
  boiler; the pipe sensor is the only comparison.
- **What `0x0199` holds on software 05.20** (`32 f0` = 13 042 as a 16-bit value, low byte first).
- **Bit `20` of byte 3**: absent on a boiler without manager; whether a WTC-OB under a manager
  sets it is not known.
- **Other hardware or software**: one automat, `0520` / `5103`. The file name selects by
  hardware only, so any automat answering `W` with hardware `5103` gets it, whatever its software.
- **`KaStatus` on this boiler**: no raw `50 0a` telegram of it was quoted, so its decoding with
  these definitions is not checked; the field names and comments of `KaStatus` describe the
  WTC-GB under a manager (byte 3 bit `02` = power request), not this boiler (H1 release).
- **Raw answers of the eight oil-form registers**: decoded values only; no fixture possible.
- **P12**: stored as panel value minus one, or another field; one boiler, one value.
- **Meaning of the A registers** and of the bytes of area 2 below `0x43`.
