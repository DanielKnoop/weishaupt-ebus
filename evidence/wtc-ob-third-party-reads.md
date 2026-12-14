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
(the oil automat's phase list is not checked against the WTC-GB names), `0x342` as a raw count.
Not defined: `0x336`–`0x33d`, the other fault counters (addresses from the vendor table only, none
read), and the separate 2-byte read of `0x340` (the same bytes as in `OperatingStatistics1`).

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

2026-12-14 (answers reported at 09:23, 09:25, 11:05 and 13:39 UTC; the flow and return reads at
13:32:27 UTC); the flow comparison covers the week before, the status log the 13 days before.

## Not verified

- **What `0x0199` holds on software 05.20** (`32 f0` = 13 042 as a 16-bit value, low byte first).
- **Bit `20` of byte 3**: absent on a boiler without manager; whether a WTC-OB under a manager
  sets it is not known.
- **Other hardware or software**: one automat, `0520` / `5103`. The file name selects by
  hardware only, so any automat answering `W` with hardware `5103` gets it, whatever its software.
- **`KaStatus` on this boiler**: two raw telegrams decode (13:39 UTC answer), but the field names
  and comments of `KaStatus` describe the WTC-GB under a manager (byte 3 bit `02` = power
  request), not this boiler (H1 release); phase 3 with a load of 99 and no flame bit in the
  "running" telegram is not explained, and the flame and valve bits of byte 2 were not seen set
  in a raw telegram.
- **P12**: stored as panel value minus one, or another field; one boiler, one value (panel 1,
  byte `00`).
- **The fault history beyond entry 5**: one entry compared, a warning; the meaning of bit 7 for a
  fault, the order of the entries (pointer = most recent, from one reading) and the phase list of
  the oil automat. **i48 at `0x340`**: 0 = 0, not discriminated from the W22 counter. **The unit
  of `0x342`** (340, as i45 and as the burner hours).
- **The other fault counters** of the vendor table and the statistics bytes `0x336`–`0x33d`:
  not read.
- **Meaning of the A registers** and of the bytes of area 2 below `0x43`.
