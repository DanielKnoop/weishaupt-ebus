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

2026-12-14 (answers reported); the flow comparison covers the week before, the status log the
13 days before.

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
- A later answer on the same issue (2026-12-14, 11:05 UTC) reports the eight oil-form registers
  (P33, P36, P37, P39, P62, P63, P77, P78) and the `50 00` parameter block; it is not part of
  this record.
