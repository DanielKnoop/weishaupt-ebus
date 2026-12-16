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
reporter gave the decoded values only at first, and the raw answers later (section "Raw
answers").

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
runs. No raw `50 0a` telegram of this boiler was quoted in that write-up; two came later
(section "Raw answers").

On the WTC-GB under a system manager, bits `02` and `20` both follow the power request of the
manager ([boiler-status-demand-bits.md](boiler-status-demand-bits.md)). On this boiler without a
manager, `02` follows the H1 release and `20` never sets. Either `20` appears only with a
manager, or the oil firmware does not use it; one installation of each cannot tell which.

The broadcast goes to `fe` from the automat's master address. By its ID it matches `KaStatus` of
the common file `broadcast.csv`, which ebusd loads whatever the scan says; the two raw telegrams
of 13:39 UTC decode with these definitions (section "Raw answers"; see "Not verified").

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

All answered, and each matched the panel. Decoded third-party values only in this answer; the
raw answers came at 13:39 UTC, burner off, with the same values (section "Raw answers").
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

## Raw answers (answer of 2026-12-14, 13:39 UTC)

Third answer on the same issue, to the reads asked for on 2026-12-14 at 11:27 UTC and to the
statistics and history reads proposed in [wtc-ob-history-statistics.md](wtc-ob-history-statistics.md).
**Third-party data, read on another installation**: every request was sent by the reporter with
`ebusctl hex` (enabled for the purpose), on 2026-12-14, one request at a time, a few seconds
apart; the reporter noted the panel value before each read. Answers as ebusd prints them,
length byte first; below, the length byte is left out and the bytes are spaced, so that each
row holds the request ID (data bytes after `NN`) and the answer as `fixtures.toml` cites them.
Nothing was sent from here.

### Flow and return temperature

14:32:27 CET (13:32:27 UTC), the burner just off after a run from 14:29 to 14:31 CET; panel i30
65 °C and changing, i36 37 °C.

| Register | Request ID (`50 22` to `08`) | Answer | Decoded (`UIN`, tenths) | Panel |
|---|---|---|---|---|
| `0x000d` flow | `28 0d 00` | `76 02` | 63.0 °C | i30 65, changing |
| `0x0016` return | `24 16 00` | `72 01` | 37.0 °C | i36 37 |

**`0x0016` is i36**: the panel showed i36 this time and the value matches exactly. The flow
differs by 2 K from a panel value that was changing after the burner stopped.

### The eight registers of the oil form, raw

Burner off (the decoded values of 11:05 UTC were read with the burner running). Each answer is
the value the reporter gave at 11:05 UTC.

| P | Register | Request ID (`50 22` to `08`) | Answer | Decoded | Panel |
|---|---|---|---|---|---|
| P33 | `0x1003` | `f4 03 10` | `b0 04` | 120.0 | 120 |
| P36 | `0x1033` | `78 33 10` | `ff 00` | 25.5 | 25.5 |
| P37 | `0x1034` | `b0 34 10` | `5e 01` | 35.0 | 35.0 |
| P39 | `0x0033` | `68 33 00` | `0a 00` | 1.0 | 1.0 |
| P62 | `0x0c48` | `2c 48 0c` | `1e 00` | 30 | 30 |
| P63 | `0x102d` | `04 2d 10` | `46 00` | 70 | 70 |
| P77 | `0x1036` | `08 36 10` | `b0 00` | 176 | 702 (3500 + 20 × 176 = 7020 rpm) |
| P78 | `0x1037` | `54 37 10` | `78 00` | 120 | 510 (2700 + 20 × 120 = 5100 rpm) |

### Status broadcast `50 0a`, raw

From `ebusctl grab result all`, as the reporter gave them (source `f1`, target `fe`, then
`50 0a`, the length `0d` and 13 data bytes). H1 released all day, diverter valve on the radiator
side. The time of each telegram was not given; the burner ran from 14:29 to 14:31 CET.

| Telegram | Seen | Reported state |
|---|---|---|
| `f1 fe 50 0a 0d 01 00 00 42 00 54 ff 6c 00 09 b3 07 33` | 17 times | burner off |
| `f1 fe 50 0a 0d 01 03 00 42 63 48 ff 6c 00 09 b3 07 33` | once | burner running |

Decoded with `KaStatus` of the broadcast file (the WTC-GB layout), by ebusd v26.1-weishaupt.2
through `scripts/fixtures.py` (the data bytes are cited in `fixtures.toml`):

| Byte | Field | Burner off | Burner running |
|---|---|---|---|
| 0 | `Status1` | 1 | 1 |
| 1 | `OperatingPhase` | `00` BurnerOff | `03` Prepurge (the WTC-GB name of phase 3) |
| 2 | `Flame`, `GasValve1`, `GasValve2`, `Pump`, … | all off | all off |
| 3 | `42`: `BurnerStatus` (bit `02`) on, `CircPump` (bit `40`) on | same | same |
| 4 | `Load` | 0 | 99 |
| 5 | `SupplyTemp` | 42.0 | 36.0 |
| 6 | `FlueGasTemp` | `ff`, not available | `ff`, not available |
| 7 | `DHWTemp` | 54.0 | 54.0 |
| 8–9 | `OutsideTemp` | 9.0 | 9.0 |
| 10–11 | `OutsideWeightedTemp` | 7.70 | 7.70 |
| 12 | `SupplySetTemp` | 51 | 51 |

Byte 3 agrees with the reporter's 13-day log (bit `02` = H1 release, bit `40` = diverter on the
radiator side). **The "running" telegram has phase 3 and no flame bit (byte 2 `00`)**, with a
load byte of 99: it was most likely sent before the flame was established, in what the WTC-GB
calls prepurge, but its time was not given, and the meaning of phase 3 and of byte 4 on the oil
automat is not checked against its manual. It does not confirm the flame and valve bits of
byte 2 of the reporter's write-up. The flue-gas byte is `ff` in both, as on a WTC-GB with no
flue-gas value.

### P12

The panel shows 1: the device address, single boiler, nothing else on the bus; per the manual
this setting also switches on the eBUS supply. Not changed by the reporter. EEPROM `0x4b` reads
`00` (11:05 UTC) and register `0x0178` reads 0. **One value only**: "stored as the panel value
minus one" stays a hypothesis, and P12 stays undefined.

### Operating statistics, fault counters and fault history (`50 00`, EEPROM)

Burner off, the panel values noted first, the reads proposed in
[wtc-ob-history-statistics.md](wtc-ob-history-statistics.md) sent as proposed. Request IDs:
check byte, then `06 <page>`, the size and area byte (high nibble = number of bytes − 1, low
nibble 2 = EEPROM), the low address byte. Answers: status byte `00` first, then the data.

| What | Request ID (`50 00` to `08`) | Answer | Read as | Panel |
|---|---|---|---|---|
| `0x340`, 2 bytes | `e0 06 03 12 40` | `00 00 00` | 0 | i48 0 |
| `0x33e`–`0x349`, 12 bytes | `52 06 03 b2 3e` | `00 00 00 00 00 54 01 e6 03 00 54 01 00` | `0x33e` failed ignitions 0; `0x340` 0; `0x342` 340; `0x344` 998 (3 bytes); `0x347` 340 (3 bytes) | i48 0; i45 340; i46 / i47 0 / 998 (oil, litres); i42 / i43 0 / 340 (burner hours) |
| `0x34a`–`0x351`, 8 bytes | `ae 06 03 72 4a` | `00 26 12 00 d5 08 00 0b 00` | `0x34a` 4646 (3 bytes); `0x34d` 2261 (3 bytes); `0x350` 11 | i40 / i41 4 / 646 (burner starts); mains-on hours and count have no panel value (2261 h is about 94 days, the reporter's time since installation) |
| `0x354`–`0x357`, 4 bytes | `c8 06 03 32 54` | `00 00 00 22 00` | F12 counter 0, W12 counter 34 | – |
| `0x2bc`, 1 byte | `10 06 02 02 bc` | `00 05` | 5 | – |
| entry 5, `0x1fc`–`0x1ff` | `44 06 01 32 fc` | `00 0c 07 33 5d` | code `0c`, phase 7, load `33`, run time `5d` | fault memory 1: W12, i10 7, i11 25.5, i14 93 s |
| entry 5, `0x200`–`0x20b` | `d0 06 02 b2 00` | `00 06 01 01 5e 40 0f 3f 1d 01 00 00 00` | see below | see below |

What this settles, on this 05.20 automat:

- **The page item `06 <high>` works** for addresses above `0xff` (`0x2bc` to `0x357`), and the two
  reads of entry 5 on either side of `0x200` both answer.
- **The statistics layout of `WH04370` holds**: every counter with a panel value matches it
  (`0x342` = i45, `0x344` = i46 / i47, `0x347` = i42 / i43, `0x34a` = i40 / i41, all 3-byte
  counters low byte first).
- **`0x340` = i48 is not discriminated**: both read 0, and the W22 counter (`0x374`, the
  alternative of the vendor record) was not read. The field keeps the vendor symbol's meaning
  (flame losses, `EEA_N_FLAUSFALL`).
- **`0x342` (`EEA_H_WART_BON`, time since service) reads 340, as i45 shows**, and as the burner
  hours (`0x347`). The manual's "h × 10" for i45 would give 3400 h, more than the 2261 mains-on
  hours; so the unit of this counter is not established, and the value is kept raw.
  *Corrected by the reporter at 15:27 UTC: the panel shows i45 = 34, the 340 was a sensor scaled
  by 10; `0x342` is in hours (section "Status series and corrections").*
- **The W12 counter is at `0x356`**: 34 warnings W12, no fault F12. The reporter's tuning of P45 /
  P50 against W12 on the hot-water side fits a warning count, not a check of its own.
- **The history pointer is an entry number**: 5, and entry 5 (EEPROM `0x1bc` + 16 × 4 = `0x1fc`)
  is the panel's fault memory 1, byte for byte. That the pointer names the most recent entry
  rests on this one reading (fault 1 of the panel is the most recent).
- **Bit 7 of the code is clear for a warning**: W12 reads `0c`, the opposite of the WTC-GB
  (`8c` for W12, [bc-fault-history.md](bc-fault-history.md)), as the vendor record read from the
  tool's code. No F code was read, so "bit 7 set = F" is still inferred.

Entry 5, byte by byte against the panel's fault memory 1 (fields of `history_info_st`,
[wtc-ob-history-statistics.md](wtc-ob-history-statistics.md), section 2):

| Byte | Raw | Read as | Panel |
|---|---|---|---|
| 0 | `0c` | W12 | W12 |
| 1 | `07` | phase 7 | i10 7 |
| 2 | `33` | 51 × 0.5 = 25.5 kW | i11 25.5 |
| 3 | `5d` | 93 s | i14 93 s |
| 4 | `06` | 0.6 mbar | i16 0.6 |
| 5 | `01` | hot water | i20 hot water |
| 6 | `01` | 1 | i21 1 |
| 7 | `5e` | 94 °C | i30 94 |
| 8 | `40` | 64 °C | i31 64 |
| 9 | `0f` | 15 °C | i33 15 |
| 10 | `3f` | 63 °C | i34 63 |
| 11 | `1d` | 29 °C | i37 29 |
| 12 | `01` | 1 | 1 start since the previous fault |
| 13–15 | `00 00 00` | reserve | – |

Not read: the statistics bytes `0x336`–`0x33d` (`EEA_N_SHUT_OFF1` / `2`, `EEA_N_WARMSTART`,
`EEA_N_KALTSTART`), every other fault counter, and the other 15 history entries.

### What `08.w.ob.HW5103` defines from this section, and what not

Read only. Added: `OperatingStatistics1` (`0x33e`, 12 bytes) and `OperatingStatistics2`
(`0x34a`, 8 bytes) as read above; `FaultCounters12` (`0x354`, F12 and W12); `FaultHistoryPointer`
(`0x2bc`); and the 16 history entries, each in two reads at the split the reporter used for entry
5, bytes 0–3 (`FaultHistoryEntryN`) and 4–15 (`FaultHistoryEntryNValues`), 4 + 12 bytes, with
the check bytes computed as above (they reproduce the two reads of entry 5). An entry crosses
`0x200` only at entry 5, where the split falls on it. The phase of an entry is kept as a number
(the oil automat's phase list is not checked against the WTC-GB names), `0x342` as a raw count
(both changed since, section "Status series and corrections").
Not defined: `0x336`–`0x33d`, the other fault counters (addresses from the vendor table only, none
read), and the separate 2-byte read of `0x340` (the same bytes as in `OperatingStatistics1`).

## Status series and corrections (answers of 2026-12-14, 14:54, 15:15 and 15:27 UTC)

Three more answers on the same issue. **Third-party data, read on another installation**, as
above; nothing was sent from here.

### Status broadcast `50 0a` through two tank charges and one radiator run

From ebusd's raw log (`ebusctl raw`) of the reporter, 2026-12-14, times in CET as given. Every
telegram is `f1 fe 50 0a 0d` followed by the 13 data bytes below and a checksum. The bytes are
the data bytes as ebusd reads them: where the reporter's line carries the eBUS escape `a9 01`
(`aa` in the data, 15:47:38 and 15:52:07) it is written as `aa`; at 16:08:04 the checksum `a9`
was sent as `a9 00`. The checksums of all 24 lines were computed here over the transmitted
bytes (eBUS CRC, polynomial `9b`, as ebusd computes it) and all match: the lines are transcribed
as sent. Lines the reporter left out ("…") are not here; the reporter offers the full 25 lines of
the second series.

First series (from 15:42:39): H1 released, diverter on hot water throughout. The first charge
ran into a **W12** (flow above its limit). The panel showed i10 7 at low fire, then 8, then 0,
as byte 1. Raw logging started during the first burn, so its preheat and pre-purge are missing;
the pre-purge of the second start fell between two telegrams. Second series (from 16:02:05): a
radiator run from idle to idle, H1 released, diverter on the radiators; no preheat (the oil
still warm from the run that ended ten minutes earlier), and phase 5 fell between two
telegrams.

| Time (CET) | Data bytes | Reported state |
|---|---|---|
| 15:42:39 | `01 07 18 82 4b 9e ff 74 00 09 cc 07 4b` | phase 7, flame + valve 1, load 75, flow 79 |
| 15:43:09 | `01 07 18 82 4b a2 ff 74 00 09 cc 07 4b` |  |
| 15:43:39 | `01 07 18 82 4a a6 ff 74 00 09 cc 07 4b` |  |
| 15:44:09 | `01 07 18 82 4a ac ff 74 00 09 cc 07 4b` |  |
| 15:44:39 | `01 07 18 82 4b b2 ff 74 00 09 cc 07 4b` |  |
| 15:45:08 | `01 07 18 82 4a b6 ff 74 00 09 cc 07 4b` |  |
| 15:45:38 | `01 07 18 82 4a ba ff 74 00 09 cc 07 4b` |  |
| 15:46:08 | `01 0c 80 82 61 be ff 76 00 09 cc 07 4b` | phase 12, byte 2 `80` only, flow 95: W12 |
| 15:46:38 | `01 0c 80 82 48 b8 ff 76 00 09 cc 07 4b` |  |
| 15:47:08 | `01 0c 80 82 64 b0 ff 76 00 09 cc 07 4b` |  |
| 15:47:38 | `01 09 00 82 64 aa ff 76 00 09 cc 07 4b` | phase 9; sent `a9 01` (escaped `aa`), flow 85 |
| 15:48:08 | `01 02 00 82 00 a8 ff 78 00 09 cc 07 4b` | phase 2, oil preheat (every 30 s until 15:50:38, those lines not quoted) |
| 15:51:07 | `01 05 38 82 66 98 ff 7c 00 09 cc 07 4b` | phase 5, flame + valves 1 and 2, load 102 |
| 15:51:37 | `01 07 18 82 4b a2 ff 7e 00 09 cc 07 4b` | phase 7, stage 1 |
| 15:52:07 | `01 08 00 82 46 aa ff 7e 00 09 cc 07 08` | phase 8; sent `a9 01` (escaped `aa`); last byte `4b` → `08` (hot-water setpoint lowered to 55, as reported) |
| 15:52:37 | `01 00 00 82 00 a4 ff 7e 00 09 cc 07 08` | phase 0 |
| 16:02:05 | `01 00 00 42 00 54 ff 82 00 09 cc 07 32` | phase 0 |
| 16:02:35 | `01 03 00 42 64 4c ff 82 00 09 cc 07 32` | phase 3, load 100, no flame bit |
| 16:03:05 | `01 07 38 42 5e 4a ff 82 00 09 cc 07 32` | phase 7, flame + valves 1 and 2, load 94 |
| 16:03:35 | `01 07 18 42 4b 52 ff 82 00 09 cc 07 32` | phase 7, stage 1, load 75 (then every 30 s, flow 41 → 60; three of those lines quoted) |
| 16:08:04 | `01 07 18 42 4a 72 ff 82 00 09 cc 07 32` | phase 7; checksum `a9` sent as `a9 00` |
| 16:12:34 | `01 07 18 42 4a 78 ff 82 00 09 cc 07 32` |  |
| 16:13:03 | `01 08 00 42 46 7a ff 82 00 09 cc 07 32` | phase 8 |
| 16:13:33 | `01 00 00 42 00 76 ff 82 00 09 cc 07 32` | phase 0 |

**The oil boiler's `50 0a`, as read from these telegrams** (the reporter's reading, which the
table bears out; bytes counted from 0):

| Byte | On the WTC-OB | `KaStatus` field (WTC-GB layout) |
|---|---|---|
| 1 | operating phase, as i10 on the panel (7, 8 and 0 compared); 12 during the W12 cutoff | `OperatingPhase` (gas names) |
| 2 | `08` flame, `10` oil valve 1, `20` oil valve 2; `80` set during the cutoff (phase 12) and only then | `Flame`, `GasValve1`, `GasValve2`, `Error` |
| 3 | `02` heating release H1, `40` diverter on the radiators, `80` diverter on hot water; no other bit set in 13 days | `BurnerStatus`, `CircPump`, `DHWPump` |
| 4 | burner load, % (74 to 75 at stage 1, 94 to 102 at start) | `Load` |
| 5 | flow temperature | `SupplyTemp` |
| 12 | flow setpoint: `32` = 50 on the radiators, `4b` = 75 while charging the tank | `SupplySetTemp` |

The flame bit went with valve 1; valve 2 came on top during a start (phase 5, and the first
telegram of phase 7 at 16:03:05). Byte 2 `80` (`Error` in `KaStatus`) was set in the three
telegrams of phase 12 only.

**`KaStatus` is kept as it is.** The telegrams have the source (`f1`), target and ID of the
WTC-GB status broadcast decoded at the test site (block `broadcast-kastatus` of
`fixtures.toml`, also `qq = "f1"`), and the layout is the same: the same bytes carry the same
kind of value, only the names of byte 3 and of the phases describe the WTC-GB under a manager.
The smallest change that is correct is to leave the decode, and the gas installation's, as it
is, and to record the oil reading here and in the comment of `08.w.ob.HW5103`. Every telegram
above is a fixture of `KaStatus` (`fixtures.toml`), with what ebusd decodes it to: the gas name
of the phase where the number has one (7 reads `GasValveCheck`, 2 `PrepurgeSpeedAchieved`), and
the bare number 12 for the cutoff, which `_operatingPhase` does not list (ebusd v26.1-weishaupt.2,
checked here on 2026-12-14); the two telegrams with an escaped `aa` decode like the others.

### Operating phase of the oil automat (i10)

The WTC-OB manual lists the phases of info value i10 (83314005, 1/2024-06, p. 45, French, read
here with the vendor document connector on 2026-12-14; the reporter cites the Dutch edition
83314007, p. 44, with the same list): 1 « Ventilateur à l'arrêt » (fan standstill check),
2 « Préchauffage fioul » (marked H, heating), 3 « Préventilation / Préallumage », 4 « Temps de
sécurité », 5 « Post-allumage », 6 « Stabilisation de flamme », 7 « Libération du régulateur »
(control release: the burner runs under the controller), 8 « Post-ventilation », 9 « Ventilation
forcée ». 0 is not in the list: the boiler sends it idle (telegrams above). 12 is not in the
manual either: seen only in the three telegrams of the W12 cutoff above (flame off, byte 2
`80`), followed by 9; from one installation and one fault, named a cutoff until another fault
shows it.

### Fault counters, i45, and the W12 of the first series

- **W12 counter**: after the first series the reporter read `0x356` again: 34 → 35, answer as
  reported `00 00 00 23 00` (W12 = `23 00` = 35). The request bytes were not quoted with it; not a
  fixture.
- **F22 / W22 at `0x372`**: answer as reported `00 00 00 00 00`, both 0. With i48 and `0x340` also
  0, this does not tell i48 from the W22 counter yet. Not defined.
- **i45 corrected by the reporter**: the "i45 340" of the 13:39 answer was the reporter's Home
  Assistant sensor, which multiplies by 10. The panel shows i45 = **34**, as does the `50 22`
  register `0x02bc` the reporter polls for it. The manual gives i45 in "h x 10" (83314005, p. 46).
  So `0x342` = 340 is in **hours**, and the panel shows it divided by 10. On 2026-12-01 that
  register `0x02bc` (panel value, tens of hours) read 25 with the burner hours at 259: the panel
  value seems to truncate to tens. Whether `0x342` differs from the burner hours is still not
  known: no service since installation, and both read 340.
- **History entry 6** should now be this W12 (pointer 5 → 6); read in the evening (section
  "History entry 6").

### Checks of the branch file by the reporter (15:27 UTC)

Against `08.w.ob.HW5103` of `wtc-ob-first-file` as of 14:06 UTC: every request ID passes the
check-byte rule, the 32 history reads point at `0x1bc + 16 x (n - 1)` (bytes 0–3) and four
bytes later (4–15), entry 5 decodes to the panel's values, the parameter fields and scaling
match the panel, and the statistics sizes add up. One remark: `FaultHistoryEntry1` is the first
entry in memory (`0x1bc`), not the panel's "fault 1"; the most recent is the one
`FaultHistoryPointer` names (5 at 13:39 UTC).

### What changes in `08.w.ob.HW5103` from this section

`ServiceCounter` gets the unit hours, with a comment that it is not told apart from the burner
hours. The phase byte of a history entry gets the oil phase list above (0 idle, 1 to 9 of the
manual, 12 cutoff). The comments of the history say that entries are numbered in memory order
and that the pointer names the most recent. `KaStatus` is unchanged.

## History entry 6 (answer of 2026-12-14, 20:08 UTC)

**Third-party data, read on another installation**, as above; nothing was sent from here. The
reporter read entry 6 (EEPROM `0x1bc` + 16 × 5 = `0x20c` to `0x21b`) in the evening with
`ebusctl hex`, in two requests, and compared it with the panel's fault memory and with their own
Home Assistant sensors. Requests and answers as reported (target, primary and secondary command,
length, data; the answer's length byte left out):

| Request | Reads | Answer |
|---|---|---|
| `08 50 00 05 dc 06 02 b2 0c` | `0x20c`, 12 bytes | `00 0c 07 33 ff 06 01 01 5e 36 0b 3b 1c` |
| `08 50 00 05 38 06 02 32 18` | `0x218`, 4 bytes | `00 ff 00 00 00` |

Both requests follow the request rule of the definitions (size and area byte `b2` = 12 bytes of
EEPROM, `32` = 4 bytes; page `06 02`; low address byte); their check bytes `dc` and `38` are the
ones the routine of the definitions computes for them (`scripts/register-survey.py`, `crc`).

Entry 6, byte by byte (fields as for entry 5), against the reporter's reading of the W12 of
15:46 CET, the cutoff of the first status series above:

| Byte | Raw | Read as | Reported |
|---|---|---|---|
| 0 | `0c` | W12 (bit 7 clear) | W12 |
| 1 | `07` | phase 7 | phase 7 |
| 2 | `33` | 25.5 kW | 25.5 kW |
| 3 | `ff` | not available | run time `ff`, although the burner had started at 15:41:49, about 4.5 min before |
| 4 | `06` | 0.6 mbar | 0.6 mbar |
| 5 | `01` | hot water | hot water |
| 6 | `01` | 1 | valve 1 |
| 7 | `5e` | 94 °C | flow 94 (Home Assistant: 95 at 15:46) |
| 8 | `36` | 54 °C | flue gas 54 |
| 9 | `0b` | 11 °C | outside 11 |
| 10 | `3b` | 59 °C | hot water 59 (Home Assistant: 59 at 15:46) |
| 11 | `1c` | 28 °C | air 28 |
| 12 | `ff` | not available | starts since the previous fault `ff`, "presumably saturated": the previous W12 is many starts back |
| 13–15 | `00 00 00` | reserve | – |

The flow value fits the status broadcast of the same minute (byte 5 `be` = 95 at 15:46:08,
`ba` = 93 at 15:45:38). That the W12 of the afternoon went to entry 6, after the pointer read 5
at 13:39 UTC, fits a pointer that names the most recent entry; the pointer was not read again.

**Split of the reads.** The reporter read entry 6 as 12 + 4 bytes, the split proposed for an
entry that does not cross `0x200` ([wtc-ob-history-statistics.md](wtc-ob-history-statistics.md),
row 6); the definitions read every entry as 4 + 12 (`FaultHistoryEntry6` at `0x20c`, 4 bytes, `FaultHistoryEntry6Values` at
`0x210`, 12 bytes), the split the reporter used for entry 5. The 16 bytes are the same
contiguous EEPROM bytes either way, so this is no defect of the definitions, only another
request. Because the two answers are contiguous, they split exactly at `0x210`: bytes
`0c 07 33 ff` for `FaultHistoryEntry6` and `06 01 01 5e 36 0b 3b 1c ff 00 00 00` for
`FaultHistoryEntry6Values`. These two readings are replayed in `fixtures.toml` with the
definitions' own requests; the answers are reconstructed from the reporter's bytes (status byte
`00` first), not answers to those requests:

| Message | Request ID of the definitions | Answer, reconstructed | Decoded |
|---|---|---|---|
| `FaultHistoryEntry6` | `2c 06 02 32 0c` | `00 0c 07 33 ff` | W12, phase 7, 25.5 kW, run time `-` |
| `FaultHistoryEntry6Values` | `c0 06 02 b2 10` | `00 06 01 01 5e 36 0b 3b 1c ff 00 00 00` | 0.6 mbar, hot water, valve 1, 94 / 54 / 11 / 59 / 28 °C, starts `-` |

**`ff` in the run time and the starts.** Both fields are one byte, and ebusd shows `ff` as "not
available" (`-`). Here the burner had run about 270 s before the cutoff, more than a byte of
seconds holds, and the starts since the previous W12 are many. So `ff` looks like a saturation
or "not available" marker, as the comment of `BurnerRunTime` already says ("not available from
255 s"). This rests on one entry and is not established; the definitions are unchanged.

## Registers polled by the reporter, and the status broadcast (answer of 2026-12-15, 17:04 UTC)

**Third-party data, read on another installation**, as above; nothing was sent from here. After
installing the definitions `weishaupt-2.4.1` (Dutch archive) and the companion `ha-weishaupt`
1.7.0 in its ebusd mode, the reporter confirmed that ebusd loads the file
(`address 08: slave #11, scanned "MF=Kromschroeder;ID=W#;SW=0520;HW=5103", loaded
"kromschroeder/08.w.ob.HW5103.csv"`) and that flow / return (40.0 / 37.0), burner starts (4707),
burner hours (345), oil (1012 l), time since service (345 h, panel i45 34), mains hours (2289),
mains switch-ons (11), failed ignitions (0), flame losses (0), F12 (0), W12 (35) and the fault
history (newest first, entry 5 as read from the panel on 12-14) match the panel and their own
sensors. Three differences were reported: the phase 7 label (below), the entity id
`flame_losses_by_the_symbol` (a label, [terms.md](terms.md)), and that a user's own file cannot
define `50 0a` beside the broadcast file (ebusd refuses a second message with the same key).

### The nine registers

The reporter reads these with a definition of their own, `50 22` to `08`, and states that each
was checked against the panel. Types and divisors of the first six as given in the reporter's
first comment on J0EK3R/ebusd-configuration-weishaupt#11 (a CSV posted there, "all 14 checked
against the panel"); the last three as given on `aghulas/weishaupt-ebus#2` (2026-12-15). No raw answer and no panel value was quoted in that answer; both came later, at
18:39 UTC (section "Raw answers of the nine registers"), and each register has a fixture since.

| Info value | ID as given | Check byte (routine of the definitions) | Type as given | Same ID on the WTC-GB here | Defined as |
|---|---|---|---|---|---|
| i11 load | `d8 50 10` (`0x1050`) | `d8` | UIN / 10, kW | not defined | `Load`, kW / 10 |
| i12 weighted outdoor | `7e 0c 0a` | `7e` | SIN / 10, °C | `OutsideWeightedTemp` of the room units and the manager | `OutsideWeightedTemp` (shared read) |
| i13 heat demand | `b8 02 00` | `b8` | UIN / 10, °C | `HeatDemandTemp` of the room units and the manager | `HeatDemandTemp` (shared read), "flow setpoint (i13)": the manual's i13 is « Consigne de température départ » for a single boiler (83314005 p. 45) |
| i31 flue gas | `09 45 01` | `09` | SIN / 10, °C | `FlueGasTemp` (i31 on the WTC-GB too) | `FlueGasTemp` (shared read) |
| i33 outdoor | `74 0c 00` | `74` | SIN / 10, °C | `OutsideTemp` (i33) | `OutsideTemp` (shared read) |
| i34 hot water | `cc 0e 00` | `cc` | SIN / 10, °C | `DHWTemp` (i34) | `DHWTemp` (shared read) |
| register 466, "pump 0/1" | `81 d2 01` (`0x01d2`) | `81` | 0 / 1 | not defined; the room unit answers `00 80` (raw-probe-2026-12-01) | `PumpStatus`, UIN; the boiler's only pump (section "Raw answers of the nine registers") |
| register 1, "fault code" | `5c 01 00` (`0x0001`) | `5c` | not given | `ErrorStatus` of `15.w.ka` (reads 0) | `ErrorStatus`, UIN, raw: the coding of a pending fault on the oil automat is not known |
| P31 | `f4 27 00` (`0x0027`) | `f4` | not given | P31 of the WTC-GB by the register survey (`20 03` = 80.0, [register-survey-findings.md](register-survey-findings.md)) | `SupplyMaxTemp`, °C / 10 |

The reporter's i31, i33 and i34 IDs were already listed as the WTC-GB's own in the first answer
of this record. The register numbers 1 and 466 are those the vendor's network gateway reads on a
WTC 25-A ([second-installation-ebus2mqtt.md](second-installation-ebus2mqtt.md), "infoNr").

### Phase 7: « Libération du régulateur »

The reporter reads phase 7 as "burner in operation" in the WTC-OB manual's i10 list. The French
edition 83314005 (1/2024-06) prints « 7 : Libération du régulateur » on p. 45 and p. 105 (read
again here on 2026-12-15 with the vendor document connector); its display legend on p. 41 has
« Brûleur en fonctionnement » for a symbol, not for the phase. The Dutch edition 83314007 the
reporter cites (OB-nl of [terms.md](terms.md)) is not on the partner portal and its phase list
was not re-read here. The reporter's first account of the list
("7 control release (burner running)", 2026-12-14) gives both. The ebusd name `ControlRelease`
stays (a value name is frozen); a label with both terms is proposed in [terms.md](terms.md).

### Status broadcast: `Status` of `08.w.ob.HW5103` (prepared for 3.0.0)

**Not in 2.5.0.** On a WTC-OB it moves the telegram from `KaStatus` (and from a user's own
definition) to a new message, so the owner decided on 2026-12-15 that it waits for the next
major version, together with releases of the integration and of the bridge that read it. It is
the top commit of the local branch `next-300` of the configuration clone; `weishaupt` keeps
`KaStatus` as in 2.4.1 for every boiler. What follows was checked on that commit.

The reporter asked for an oil variant of the status broadcast. Byte meanings as recorded in the
sections above (24 + 2 raw telegrams). How ebusd selects files and messages (its source, branch
`aghulas/ebusd` at `492867d9`, `src/lib/ebus/message.cpp`):

- `MessageMap::add` refuses a second message with the same key unless **both** are conditional,
  so a variant with the same key as `KaStatus` would need a condition on `KaStatus` too, tying
  every WTC-GB and WTC 25-A installation to a scan answer they do not need today. Not done.
- The key of a passive message includes its source when the definition fixes one, and
  `MessageMap::findByKeyOf` tries the key with the sender's address before the key without.
  `KaStatus` has no fixed source.
- `--scanconfig` loads `08.w.ob.HW5103` for hardware `5103` only
  ([bc-automat-software.md](bc-automat-software.md)).

So a passive message `Status` with destination `fe`, fixed source `f1` and ID `50 0a` in
`08.w.ob.HW5103` takes the telegram where that file is loaded and nowhere else, without a
condition and without any change to `KaStatus`. Checked offline on 2026-12-15 with ebusd
`v26.1-weishaupt.2` in a container (no bus, `-d /dev/null`, `--scanconfig`, the compiled tree with
`wolf/` as `kromschroeder/`), the scan answer injected at start, then the telegram injected over
the command port (`inject`), then `read -v` of both messages and `info`:

| Scan answer at `08` | File loaded | Telegram injected | `ob Status` | `broadcast KaStatus` |
|---|---|---|---|---|
| `W`, `0520`, `5103` | `08.w.ob.HW5103` (95 messages) | `f1 fe 50 0a 0d 01 07 18 82 4b 9e ff 74 00 09 cc 07 4b` | ControlRelease, flame on, valve 1 on, valve 2 off, cutoff off, heating release on, diverter on hot water, load 75, flow 79.0, flue gas `-`, hot water 58.0, outside 9.0, setpoint 75 | `ERR: no data stored` |
| `W`, `1104`, `0501` | `08.w.bc1.SW1104` | `f1 fe 50 0a 0d 01 00 48 80 ff 76 ff 59 00 0b 4d 0b 42` | `ERR: element not found` | decoded as before |
| `W`, `0315`, `0301` | `08..hc` | the same | – | decoded as before |

The same three runs give the same results with `v26.1-weishaupt.1`, the build without the
extensions. A fourth run models the reporter's own setup: `KaStatus` taken out of the broadcast
file and the reporter's `Act` line (from J0EK3R/ebusd-configuration-weishaupt#11, no source)
put in its place. With the scan answer `5103` the telegram goes to `ob Status` and `Act` reads
`ERR: no data stored`; with `1104` / `0501` (no `08.w.ob` loaded) `Act` decodes it. So a user
who keeps an own sourceless definition of `50 0a` loses it on a WTC-OB once this file is
loaded; `ob Status` carries the same bytes.

`scripts/check.sh` (both ebusd builds, `--checkconfig` with every file loaded) is clean. The 26
raw telegrams of this record were replayed against `Status` in `fixtures.toml` (the harness
decodes the broadcast file with the WTC-GB file set and `ob` messages with the WTC-OB set, so
the `KaStatus` readings stay as they are): the two blocks of workbench commit `5c6f902`, taken
out again for 2.5.0 and to be re-applied with the commit when 3.0.0 lands.

Consequences: on a WTC-OB, `KaStatus` no longer receives the telegram (an interface that reads
it there sees no value); the source `f1` and the bits rest on one boiler without manager; a
WTC-OB under a system manager, where `f1` may be the manager, is not known.

## Raw answers of the nine registers (answer of 2026-12-15, 18:39 UTC)

**Third-party data, read on another installation**, as above; nothing was sent from here. In
answer to the request of the same day on `aghulas/weishaupt-ebus#2`, the reporter read the nine
registers of the section above with `ebusctl hex`, one at a time, at about 19:35 local time on
2026-12-15, the burner in operation at stage 1, and read the panel a minute or two later, the
burner just off. The answer is given as posted, length byte first; the data bytes are the
answer without it, as `fixtures.toml` has them.

| Info value | Request ID | Answer as posted | Data bytes | Value | Panel |
|---|---|---|---|---|---|
| i11 load | `d8 50 10` | `02ff00` | `ff 00` | 25.5 kW | 0 (burner had stopped) |
| i12 weighted outdoor | `7e 0c 0a` | `026000` | `60 00` | 9.6 °C | 9 |
| i13 heat demand | `b8 02 00` | `02ea01` | `ea 01` | 49.0 °C | 49 |
| i31 flue gas | `09 45 01` | `02b801` | `b8 01` | 44.0 °C | 42 (cooling) |
| i33 outdoor | `74 0c 00` | `026400` | `64 00` | 10.0 °C | 10 |
| i34 hot water | `cc 0e 00` | `021c02` | `1c 02` | 54.0 °C | 54 |
| register 466, pump | `81 d2 01` | `020100` | `01 00` | 1 | not on the panel |
| register 1, fault code | `5c 01 00` | `020000` | `00 00` | 0 | not on the panel |
| P31 | `f4 27 00` | `02ee02` | `ee 02` | 75.0 °C | 75 |

The values are the reporter's; each is also what the definitions of `08.w.ob.HW5103` decode
(two bytes, low byte first, divided by 10 for the load and the temperatures; replayed by ebusd
in `fixtures.toml`). **The panel differs in two rows, for a reason the reporter gives**: the
burner stopped between the bus reads and the panel, so i11 reads 0 on the panel and i31 had
cooled from 44 to 42. The panel shows whole degrees (i12 9.6 reads 9: cut, not rounded). The
load `ff 00` = 25.5 kW is also the answer of `BurnerLoadStage1` on the same boiler (section
"Raw answers"), as expected at stage 1.

**Register 466, as the reporter states it:** the boiler's only pump. It feeds the radiators and
the hot-water tank through the diverter valve: from 12-12 to the day of the reads it was on
during heating (15.7 h) and during hot-water charges (1.7 h with the diverter on hot water),
and off without demand. Hence the comment of `PumpStatus` (2.5.1, [terms.md](terms.md)).

**Register 1:** 0 in every read so far; no fault has been pending since the reporter's adapter
went in. How it codes a pending fault stays open.

## Status broadcast with its decode in 3.0.2 (answer of 2026-12-16, 14:53 UTC)

The reporter logged the status broadcast of the boiler for about four hours on 2026-12-16 with
definitions 3.0.2, each telegram paired with ebusd's decode of `ob/Status`: 426 pairs, radiator
runs and one hot-water charge. They posted 13 of them, one or two per phase seen, on both
positions of the diverter valve (times local, CET; the raw telegram with its checksum, the decode
as ebusd printed it):

| Phase | Diverter | Time | Raw | `ob/Status` (3.0.2) |
|---|---|---|---|---|
| 0 | heating | 12:11:40 | `f1 fe 50 0a 0d 01 00 00 42 00 76 ff 72 00 09 cc 09 31 f9` | `1;BurnerOff;0;0;0;off;off;off;0;off;0;on;0;0;0;0;on;off;0;59.0;-;57.0;9.000;9.797;49` |
| 0 | hot water | 15:17:07 | `f1 fe 50 0a 0d 01 00 00 80 00 a4 ff 62 00 09 b3 09 41 0f` | `1;BurnerOff;0;0;0;off;off;off;0;off;0;off;0;0;0;0;off;on;0;82.0;-;49.0;9.000;9.699;65` |
| 2 | heating | 12:38:35 | `f1 fe 50 0a 0d 01 02 00 42 00 4e ff 6e 00 09 cc 09 31 23` | `1;OilPreheating;0;0;0;off;off;off;0;off;0;on;0;0;0;0;on;off;0;39.0;-;55.0;9.000;9.797;49` |
| 2 | hot water | 15:04:09 | `f1 fe 50 0a 0d 01 02 00 82 00 3a ff 62 00 09 b3 09 41 e5` | `1;OilPreheating;0;0;0;off;off;off;0;off;0;on;0;0;0;0;off;on;0;29.0;-;49.0;9.000;9.699;65` |
| 3 | heating | 12:41:05 | `f1 fe 50 0a 0d 01 03 00 42 64 4c ff 6e 00 09 cc 09 31 6a` | `1;PrepurgePreignition;0;0;0;off;off;off;0;off;0;on;0;0;0;0;on;off;100;38.0;-;55.0;9.000;9.797;49` |
| 3 | hot water | 15:27:35 | `f1 fe 50 0a 0d 01 03 00 80 64 7e ff 6c 00 09 b3 09 41 a1` | `1;PrepurgePreignition;0;0;0;off;off;off;0;off;0;off;0;0;0;0;off;on;100;63.0;-;54.0;9.000;9.699;65` |
| 5 | heating | 12:55:02 | `f1 fe 50 0a 0d 01 05 38 42 66 44 ff 6e 00 09 cc 09 31 86` | `1;PostIgnition;0;0;0;on;on;on;0;off;0;on;0;0;0;0;on;off;102;34.0;-;55.0;9.000;9.797;49` |
| 6 | heating | 12:41:35 | `f1 fe 50 0a 0d 01 06 38 42 66 4e ff 6e 00 09 cc 09 31 86` | `1;FlameStabilisation;0;0;0;on;on;on;0;off;0;on;0;0;0;0;on;off;102;39.0;-;55.0;9.000;9.797;49` |
| 7 | heating | 11:51:44 | `f1 fe 50 0a 0d 01 07 18 42 4a 5e ff 72 00 09 cc 09 31 63` | `1;ControlRelease;0;0;0;on;on;off;0;off;0;on;0;0;0;0;on;off;74;47.0;-;57.0;9.000;9.797;49` |
| 7 | hot water | 15:07:38 | `f1 fe 50 0a 0d 01 07 38 82 65 3c ff 60 00 09 b3 09 41 a4` | `1;ControlRelease;0;0;0;on;on;on;0;off;0;on;0;0;0;0;off;on;101;30.0;-;48.0;9.000;9.699;65` |
| 8 | heating | 12:11:10 | `f1 fe 50 0a 0d 01 08 00 42 46 78 ff 72 00 09 cc 09 31 3b` | `1;PostPurge;0;0;0;off;off;off;0;off;0;on;0;0;0;0;on;off;70;60.0;-;57.0;9.000;9.797;49` |
| 8 | heating | 13:11:29 | `f1 fe 50 0a 0d 01 08 08 42 4a 78 ff 6e 00 09 cc 09 31 58` | `1;PostPurge;0;0;0;on;off;off;0;off;0;on;0;0;0;0;on;off;74;60.0;-;55.0;9.000;9.797;49` |
| 8 | hot water | 15:16:37 | `f1 fe 50 0a 0d 01 08 00 80 46 b0 ff 62 00 09 b3 09 41 05` | `1;PostPurge;0;0;0;off;off;off;0;off;0;off;0;0;0;0;off;on;70;88.0;-;49.0;9.000;9.699;65` |

Checked here on 2026-12-16: the 13 checksums are right; every field of the 3.0.2 decode is what
the bytes give with `Status` of `08.w.ob.HW5103` in 3.1.0 (byte 6, `fluegastemp` in 3.0.2 and
`storagetemp` in 3.1.0, is `ff` and reads `-` in both); no bit outside the named ones is set (byte
2 only `08`, `10`, `20`, byte 3 only `02`, `40`, `80`). The 13 are fixtures of `ob/Status` in
`fixtures.toml`, decoded under the `ob` circuit as on a scanned installation.

What the reporter saw, and the telegrams show:

- **Phase 6** (`FlameStabilisation`), never seen before on this boiler: twice (12:41:35 and
  14:34:14), flame and both valves on, load 102. Phases 1 and 4 did not appear, probably shorter
  than the 30 s between two broadcasts; no cutoff (12) and no forced venting (9).
- **Valve 2 follows the second stage of the burner.** In the hot-water charge, phase 7 began
  with flags `38` (flame, valve 1, valve 2) at load 101 from 15:07:38 to 15:10:08, then `18`
  (valve 2 closed) at load 74 from 15:10:38. The radiator runs stayed at `18` and load 74. As read
  in the earlier series (start: valve 2 on top during phase 5 and the first telegram of phase 7).
- **One `PostPurge` telegram with the flame bit on** (13:11:29, flags `08`, load 74): the first
  broadcast after the valves closed, once in the 426. Recorded as seen; the flame bit is not
  defined as off in phase 8.
- **H1 (`HeatingRelease`) during the hot-water charge**: on in the telegrams of phases 2 and 7
  (15:04:09, 15:07:38), off in those of phases 8, 0 and 3 (15:16:37, 15:17:07, 15:27:35); on in
  every radiator telegram. The bit follows the room-thermostat relay, not the charge (charges
  were seen to start with it off before).
- The diverter turned to hot water at 15:04:09 and back to the radiators at 15:33:34. Phase,
  flame, valves and diverter matched the boiler's panel throughout, by the reporter's account.

Nothing in `08.w.ob.HW5103` changes from this section: names, bits and comments agree with
these telegrams.

## XRAM block `0xe316`–`0xe31c`, i19 included (answer of 2026-12-16, 16:03 UTC)

The reporter asked for the system pressure i19. The oil form of the vendor tool reads it, with
i16, i30, i31, i36 and i37, as XRAM bytes of one block of its oil table `WH04370`; how the tool
addresses XRAM outside its default page was traced from its code
([wtc-ob-xram-reads.md](wtc-ob-xram-reads.md)), and the one read-only request it gives was
proposed on the issue. The reporter sent it, burner off and pump off (register 466 = 0), at about
17:00 local time:

```
ebusctl hex 085000054e06e36316
0800321c1b19d81302
```

Request `50 00` to `08` with ID `4e 06 e3 63 16`, answer after its length byte `00 32 1c 1b 19 d8 13 02`.
The ID is the check byte `4e`, the page item `06 e3`, then 7 bytes of area 3 from low byte
`0x16`; the answer is the status byte `00` and seven data bytes:

| Byte | Address | Raw | Decoded | At the same moment |
|---|---|---|---|---|
| 0 | `0xe316` | `32` | flow 50 °C (signed) | `SupplyTemp` 50 |
| 1 | `0xe317` | `1c` | flue gas 28 °C (signed) | i31 28 |
| 2 | `0xe318` | `1b` | return 27 °C (signed) | `ReturnTemp` (i36) 26 |
| 3 | `0xe319` | `19` | combustion air 25 °C (signed) | panel i37 25 |
| 4 | `0xe31a` | `d8` | −40 as a signed byte | nothing to compare: the table names it after a water-pocket sensor |
| 5 | `0xe31b` | `13` | i19 1.9 bar (× 0.1) | panel i19 1.9 |
| 6 | `0xe31c` | `02` | i16 0.2 mbar (× 0.1) | panel i16 0.2 |

Every byte with a reference matches it; the return is one degree above the register read at the
same moment (a whole-degree byte against a register in tenths, not established which rounds).
So the page item works on area 3 of this automat, and the addresses of the 04.xx table hold for
this block on software 05.20. The reporter adds that i19 read 2.1 bar on the panel while
burning and 2.0 just after, pump running, against 1.9 now with the pump off: it moves by about
0.1–0.2 bar with the pump state.

### What `08.w.ob.HW5103` defines from this section, and what not

- `SensorValues` (read only, `50 00`, ID `4e 06 e3 63 16`): `SupplyTemp`, `FlueGasTemp`,
  `ReturnTemp`, `CombustionAirTemp` (signed °C), `SystemPressure` (i19, × 0.1 bar, with the
  pump-state remark in its comment) and `CombustionChamberPressure` (i16, × 0.1 mbar). The answer
  above is its fixture.
  *`SystemPressure` is `WaterPressure` from 4.0.0 (draft), and P39 `SystemPressureMin`
  `WaterPressureMin`: stock ebusd discovery took both for temperatures
  ([record](ha-discovery-pressure-names.md)).*
- Byte 4 is ignored: one reading, `d8` (−40 as a signed byte), possibly what an absent sensor
  reads; meaning not established.
- Not defined: i11 / i21 (`0xfdba`–`0xfdbb`) and i22 (`0xe245`), whose reads were proposed in
  the same comment and are not answered yet.

## i22 and `0xfdba`–`0xfdbb` (answer of 2026-12-16, 16:11 UTC)

The two optional reads proposed with the XRAM block ([wtc-ob-xram-reads.md](wtc-ob-xram-reads.md),
proposal rows 2 and 3), sent by the reporter with `ebusctl hex`, one request at a time, times
local (CET), compared with the panel.

**i22, XRAM `0xe245`** (`ebusctl hex 08500005e506e20345`: `50 00` to `08`, ID `e5 06 e2 03 45`,
page item `06 e2`, one byte of area 3 from low byte `0x45`):

| Time | Request ID | Answer | After the length byte | Byte | Panel i22 | State |
|---|---|---|---|---|---|---|
| 17:04 | `e5 06 e2 03 45` | `020000` | `00 00` | 0 | 0 | pump off since 17:00:26, no heat demand |
| 17:06 | `e5 06 e2 03 45` | `020023` | `00 23` | 35 | 35 | pump just started (register 466 = 1 at 17:06:27), burner off |

The panel shows the byte itself, the second of the two items the vendor table gives for it
(100 − byte, and byte; [wtc-ob-history-statistics.md](wtc-ob-history-statistics.md), section 5).
35 is the boiler's P44 (heating pump rating with the burner off, read 35 % in
`InstallerParameters4`). So page `0xe2` holds on 05.20 too.

**i11 / i21, XRAM `0xfdba`–`0xfdbb`: do not match on 05.20** (`ebusctl hex 085000059606fd13ba`:
ID `96 06 fd 13 ba`, two bytes from `0xfdba`):

| Time | Answer | Byte 0 | Byte 1 | State |
|---|---|---|---|---|
| 17:09 | `0300382c` | 56 | 44 | oil preheating, flame off, valves off, load 0 |
| 17:10:47 | `03002d22` | 45 | 34 | `ControlRelease` since 17:10:16, valve 1 on, valve 2 off, load 77 → 74 (stage 1) |

By the 04.xx table byte 0 is i11 (load, × 0.2 or × 0.5 kW) and byte 1 i21 (solenoid valves).
Byte 0 is not 0 with the burner off, and with the burner on neither factor gives the load
(9 or 22.5 kW against about 25.5 kW on stage 1); byte 1 is never 0, 1 or 2. Both bytes change
between the two moments, so they hold live values, not these. The 04.xx addresses of page
`0xfd` do not hold on 05.20, at least these two; i11 stays the register `Load`, i21 the bits of
`Status`. Nothing is defined from them.

### What `08.w.ob.HW5103` defines from this section, and what not

- `PumpLoad` (read only, `50 00`, ID `e5 06 e2 03 45`): i22, the byte in percent, as the panel
  shows it. Both answers above are its fixtures.
- Nothing from `0xfdba`–`0xfdbb`.

## How it was established

By the reporter, on their installation, with a stock ebusd 26.1 and an eBUS adapter (source
`31`), read-only, burner off or running, one request at a time; answers posted on
`aghulas/weishaupt-ebus#2` on 2026-12-14 (09:23 and 09:25 UTC; the parameters at 11:05 UTC
with the reporter's own definitions; the raw answers at 13:39 UTC with `ebusctl hex`). The four
checks were proposed there on 2026-12-13. Compared here with the definitions and records of the WTC-GB only; no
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

2026-12-14 (answers reported at 09:23, 09:25, 11:05, 13:39, 14:54, 15:15, 15:27 and 20:08 UTC;
2026-12-15 at 17:04 and 18:39 UTC (the nine reads at about 19:35 local time); 2026-12-16 at 14:53 UTC (the status log of that afternoon, about four
hours), 16:03 UTC (the XRAM block, read at about 17:00 local time) and 16:11 UTC (i22 and
`0xfdba`, read 17:04 to 17:10:47 local time); the flow and return reads at
13:32:27 UTC); the flow comparison covers the week before, the status log the 13 days before.

## Not verified

- **What `0x0199` holds on software 05.20** (`32 f0` = 13 042 as a 16-bit value, low byte first).
- **Bit `20` of byte 3**: absent on a boiler without manager; whether a WTC-OB under a manager
  sets it is not known.
- **Other hardware or software**: one automat, `0520` / `5103`. The file name selects by
  hardware only, so any automat answering `W` with hardware `5103` gets it, whatever its software.
- **`KaStatus` on this boiler**: 26 raw telegrams decode, but the field names and comments of
  `KaStatus` describe the WTC-GB under a manager (byte 3 bit `02` = power request), not this
  boiler (H1 release). Phase 3 with load 99 or 100 and no flame bit is the oil pre-purge (manual
  p. 45, and the 16:02:35 telegram); the flame and valve bits of byte 2 were seen set (section
  "Status series and corrections"). Byte 2 `80` seen with phase 12 only, from one fault.
- **P12**: stored as panel value minus one, or another field; one boiler, one value (panel 1,
  byte `00`).
- **The fault history beyond entries 5 and 6**: two entries compared, both W12 warnings; the
  meaning of bit 7 for a fault, the order of the entries (pointer = most recent, from one
  reading, and entry 6 written after it) and the phase list of
  the oil automat beyond the manual's 1 to 9 (12 seen once, 10 and 11 never). **i48 at
  `0x340`**: 0 = 0, and W22 at `0x372` 0 too: not discriminated. **`0x342` against the burner
  hours**: in hours (i45 corrected to 34 on the panel), but both read 340.
- **`ff` in the run time and in the starts since the previous fault** (entry 6): saturation or
  "not available", from one entry; how the automat writes a run time over 255 s or a start
  count over 255 is not established.
- **The other fault counters** of the vendor table and the statistics bytes `0x336`–`0x33d`:
  not read.
- **Meaning of the A registers** and of the bytes of area 2 below `0x43`.
- **The nine registers of 2026-12-15**: one raw answer each, from one boiler; register 466
  as the boiler pump rests on the reporter's statement and logs, not on a read here; how
  register 1 codes a pending fault on the oil automat (only 0 seen).
- **`Status` (3.0.0 draft) on another WTC-OB**: source `f1` and the bits from one boiler without manager.
- **i22** (`PumpLoad`): two answers, pump off and pump just started with the burner off; not
  read while firing (the pump rating of P42 / P43); which condition makes the vendor form show
  100 − byte instead is not traced. **`0xfdba`–`0xfdbb` on 05.20**: two live bytes, meaning
  not known.
- **The XRAM block** (`SensorValues`): one answer, burner and pump off, one automat (05.20).
  Byte 4 (`d8`) not established; the other XRAM addresses of the 04.xx table (i11, i21, i22)
  not read; i16 and i37 compared with the panel at rest only.
- **Phases 1 and 4, and the flame bit in phase 8**: 1 and 4 never seen in the broadcast (shorter
  than 30 s?); the flame bit on in one `PostPurge` telegram of 426, cause not known.
