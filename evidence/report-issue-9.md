# Installation report: 08, 0c, 35, 51, 75, f6 (aghulas/weishaupt-ebus#9)

**What**: the reads of an installation report (the fixed request list of the Home Assistant integration ha-weishaupt, list version 1), made into the bench profile `bench/profiles/report-issue-9.toml` by `scripts/report_to_profile.py`.

**How it was established**: bus reads by the reporting user's ebusd, read once on 2026-12-18, attached to aghulas/weishaupt-ebus#9. Report of the integration. Raw reads disabled.

**Equipment**: `08` Kromschroeder 'W ' SW 0520 HW 5103; `0c` ? '??' SW - HW -; `35` Kromschroeder 'W ' SW 2730 HW -; `51` Kromschroeder 'W ' SW 7203 HW -; `75` Kromschroeder 'W ' SW 2730 HW -; `f6` Kromschroeder 'WWST?' SW 0520 HW 5103.

**Versions**: bridge_definitions 3.5.0, companion 2.4.1, definitions 3.5.0, ebusd 26.1.p20261120, transport mqtt.

**Date**: 2026-12-18

**Source**: the second WTC-OB on record, a **WTC-OB 18-B H-O** (model as its owner gives it on
`aghulas/weishaupt-ebus#9`; first reported elsewhere as "WTC-OB 14", corrected by them), with
two room-unit addresses and one heating module, no system manager. Two JSON files attached to
comment 7841340530 of `aghulas/weishaupt-ebus#9` (2026-12-18, 13:10 UTC, by GitHub user
`EOSSCHFRE`): the installation report (the table above) and the integration's config-entry
diagnostics (the decoded values below). Made with the add-on Weishaupt2MQTT 0.4.4 (its bundled
ebusd, started without `--enablehex`: the add-on's option `report_raw_reads` was off, its
default) and ha-weishaupt 2.4.1, definitions 3.5.0, writes off.
Third-party data, read only; nothing was sent to this bus from here.

**Compared with a panel: nothing.** No display value of the boiler or the room unit was given
with the report. Every value below is what the user's ebusd decoded; the questions that would
settle them are at the end.

## Reads

Request as ZZ PB SB NN data (the source address is ebusd's); answer without its length byte.

| Address | Request | Answer | Read through |
|---|---|---|---|
| `08` | `08 07 04 00` | `50 57 11 00 12 a1 05 20 51 03` | identification |
| `08` | `08 50 22 03 d8 50 10` | `73 00` | ob/Load |
| `08` | `08 50 22 03 7e 0c 0a` | `24 00` | ob/OutsideWeightedTemp |
| `08` | `08 50 22 03 b8 02 00` | `58 02` | ob/HeatDemandTemp |
| `08` | `08 50 22 03 09 45 01` | `7c 01` | ob/FlueGasTemp |
| `08` | `08 50 22 03 74 0c 00` | `6e 00` | ob/OutsideTemp |
| `08` | `08 50 22 03 cc 0e 00` | `4a 01` | ob/DHWTemp |
| `08` | `08 50 22 03 81 d2 01` | `01 00` | ob/PumpStatus |
| `08` | `08 50 22 03 5c 01 00` | `00 00` | ob/ErrorStatus |
| `08` | `08 50 22 03 f4 27 00` | `ee 02` | ob/SupplyMaxTemp |
| `08` | `08 50 00 05 4e 06 e3 63 16` | `00 3d 27 21 1a d8 11 02` | ob/SensorValues |
| `0c` | `0c 07 04 00` | `ff ff ff 00 00 80 ff ff ff ff` | identification |
| `35` | `35 07 04 00` | `50 57 02 00 18 00 27 30 ff ff` | identification |
| `35` | `35 50 22 03 ec 11 00` | `b9 00` | fs1/RoomTemp |
| `35` | `35 50 22 03 08 12 00` | `dc 00` | fs1/RoomSetpointTemp |
| `35` | `35 50 22 03 09 12 01` | `0b 00` | fs1/OperatingMode |
| `35` | `35 50 22 03 70 05 00` | `dc 00` | fs1/RoomNormalTemp |
| `35` | `35 50 22 03 cd 0e 01` | `87 00` | fs1/GradientCurve |
| `51` | `51 07 04 00` | `50 57 03 00 08 00 72 03 ff ff` | identification |
| `51` | `51 50 22 03 90 0f 00` | `ca 01` | em2/SupplyHCTemp |
| `51` | `51 50 22 03 2c 04 00` | `e0 01` | em2/SupplyHCSetTemp |
| `51` | `51 50 22 03 09 12 01` | `0b 00` | em2/OperatingMode |
| `75` | `75 07 04 00` | `50 57 02 00 18 00 27 30 ff ff` | identification |
| `75` | `75 50 22 03 ec 11 00` | `b9 00` | fs2/RoomTemp |
| `75` | `75 50 22 03 08 12 00` | `dc 00` | fs2/RoomSetpointTemp |
| `75` | `75 50 22 03 09 12 01` | `0b 00` | fs2/OperatingMode |
| `75` | `75 50 22 03 70 05 00` | `dc 00` | fs2/RoomNormalTemp |
| `75` | `75 50 22 03 cd 0e 01` | `8c 00` | fs2/GradientCurve |
| `f6` | `f6 07 04 00` | `50 57 57 53 54 a1 05 20 51 03` | identification |

## Decoded values without bytes (the diagnostics)

The config-entry diagnostics hold 409 readings of 4 circuits and the broadcast circuit, none
empty, as the integration keeps them: the value ebusd decoded with 3.5.0, **without the
telegram**. They are not in `fixtures.toml` and are never transcribed there (no bytes); the
bytes of this record are the table above. The weekly programs, the holiday dates and the clock
are left out: they describe the household and show nothing about the definitions.

### Boiler `08` (`08.w.ob.HW5103`)

| Message | Decoded | Remark |
|---|---|---|
| `Status` (broadcast from `f1`) | `1;ControlRelease;…;71;53;-;33;11.0;3.598;60` | decodes; `StorageTemp` `-` (not available), as on the 35-B |
| `SensorValues` | `0;45;37;33;26;1.7;0.2` | flow 45, flue gas 37, return 33, combustion air 26 °C; water pressure 1.7 bar (i19); chamber 0.2 mbar. The report's own read (13:02:39 UTC, raw in the table above): `0;61;39;33;26;1.7;0.2`; when the diagnostics value was read is not in the file |
| `OperatingStatistics1` | `0;0;2;903;5109;3661` | failed ignitions 0, flame losses 2, **service counter 903**, oil 5 109 l, **burner hours 3 661** |
| `OperatingStatistics2` | `0;61586;19706;34` | burner starts 61 586, hours with mains on 19 706, mains switch-ons 34 |
| `FaultCounters12` | `0;0;0` | F12 0, W12 0 |
| `FaultHistoryPointer` | `0;7` | most recent entry: 7 |
| `BurnerLoadStage1` / `2` | 11.5 / 17.5 kW | stage 2 fits the model's 18 kW |
| `FanSpeedStage1` / `2` | 83 / 138 | |
| `SupplyMaxTemp` (P31), `FlueGasSafetyTemp`, `IgnitionThreshold`, `PostPurgeTime`, `WaterPressureMin` | 75.0, 120.0, 70, 30, 1.0 | |

The leading `0` of the memory reads is the first byte of every `50 00` answer.

**Service counter apart from the burner hours.** On the 35-B both read 340 (no service since its
installation), so `ServiceCounter` could not be told from `BurnerHours`. Here they read 903 and
3 661: a counter of its own, which fits "time since the last service". With i45 shown in tens
of hours (manual 83314005, p. 45) the panel should show i45 = 90. Used on `weishaupt` (branch
`ob-18b-report`) to drop "not yet told apart" from the comment; the unit stays as it was.

### Fault history (decoded, memory order)

Entry *n* is slot *n* in memory (`FaultHistoryEntry<n>` and `…Values`). Columns: code (bit 7 of
byte 0 decoded as F when set), phase (i10), load kW (i11), burner run time s (i14), chamber
pressure mbar (i16), diverter valve (i20), solenoid valves (i21), flow, flue gas, outside, hot
water, combustion air °C (i30, i31, i33, i34, i37), starts since the previous fault.

| Entry | Code | Phase | Load | Run time | i16 | i20 | i21 | Flow | Flue | Outside | DHW | Air | Starts |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | F23 | PrepurgePreignition | 0.0 | 0 | 0.2 | 0 | 0 | 15 | 14 | 6 | 14 | 15 | 0 |
| 2 | F23 | PrepurgePreignition | 0.0 | 0 | 0.2 | 0 | 0 | 15 | 14 | 6 | 14 | 15 | 0 |
| 3 | F23 | PrepurgePreignition | 0.0 | 0 | 0.2 | 0 | 0 | 15 | 14 | 6 | 14 | 15 | 0 |
| 4 | F21 | SafetyTime | 17.5 | 0 | 0.3 | 0 | 2 | 15 | 14 | 6 | 14 | 15 | 0 |
| 5 | F43 | PostPurge | 0.0 | 0 | 0.2 | 1 | 0 | 27 | 23 | 7 | 31 | 19 | 0 |
| 6 | F43 | PostPurge | 0.0 | 0 | 0.2 | 1 | 0 | 31 | 22 | 7 | 30 | 17 | 0 |
| 7 | W22 | FlameStabilisation | 17.5 | 14 | 0.4 | 0 | 2 | 26 | 24 | 7 | 30 | 18 | 0 |
| 8 | F21 | SafetyTime | 17.5 | 0 | 0.2 | 0 | 2 | 56 | 36 | 7 | 38 | 27 | 0 |
| 9 | F21 | SafetyTime | 17.5 | 0 | 0.2 | 1 | 2 | 20 | 17 | 6 | 18 | 17 | 0 |
| 10 | F21 | SafetyTime | 17.5 | 0 | 0.2 | 1 | 2 | 20 | 17 | 6 | 18 | 17 | 0 |
| 11 | F21 | SafetyTime | 17.5 | 0 | 0.2 | 1 | 2 | 20 | 18 | 6 | 18 | 17 | 0 |
| 12 | F21 | SafetyTime | 17.5 | 0 | 0.2 | 1 | 2 | 20 | 18 | 6 | 18 | 17 | 0 |
| 13 | F21 | PostPurge | 0.0 | 0 | 0.2 | 1 | 0 | 20 | 17 | 6 | 18 | 17 | 0 |
| 14 | F21 | SafetyTime | 17.5 | 0 | 0.2 | 1 | 2 | 20 | 18 | 6 | 18 | 17 | 0 |
| 15 | F21 | SafetyTime | 17.5 | 0 | 0.2 | 1 | 2 | 15 | 15 | 7 | 14 | 15 | 0 |
| 16 | F21 | SafetyTime | 17.5 | 0 | 0.2 | 0 | 2 | 15 | 14 | 6 | 14 | 15 | 0 |

What it supports, from the decoded values alone:

- **Bit 7 set = fault on the oil automat, on a second automat.** The 35-B showed only a warning
  (W12, `0c`). Here 15 entries decode as faults and one as a warning, and each code sits in the
  phase its meaning implies (wtc-ob-history-statistics, section 3): F21 "no flame at start" in
  the safety time at full load with both solenoid valves (i21 = 2); F23 "flame signal without
  a flame" in prepurge, valves closed; F43 "fan fault" in postpurge; W22 "flame lost in
  operation" in flame stabilisation after 14 s. Entry 13 (F21 in postpurge, valves closed) is
  the one exception, not explained. Used on `weishaupt` (branch `ob-18b-report`) in the comment
  of `_oilFaultKind`.
- **The pointer and the order.** Pointer 7: by wtc-ob-history-statistics the panel's fault 1 is
  entry 7 (W22) and fault 2 entry 6 (F43), then 5, 4 … 1, 16 … 8. The decoded values do not
  show the order; it rests on that record (seen on the 35-B for one entry).
- **What the counters do not match.** `FailedIgnitions` 0 against ten F21 entries;
  `FlameLosses` 2 against one W22. Either the history and the counters were reset at different
  times (a service: the service counter is far below the burner hours), or the counters mean
  something else. Not settled: panel values i48 and the fault memory are needed.
- **Code labels.** The fork has no oil fault-code list: the `wtc-gb-faults` list is the gas
  automat's, and some numbers differ in meaning (F43 is "fan speed not reached" there, F41 a
  gas valve). An oil list from the WTC-OB manual is a separate proposal, not made here.

### Room-unit addresses `35` and `75`, module `51`

Both room-unit addresses answer the scan with the same bytes (`50 57 02 00 18 00 27 30 ff ff`,
software 27.30; ID byte `18` as room units 1 and 2 of the test installation, see
[room-units-shared-store.md](room-units-shared-store.md)).

| Same at `35` and `75` | Different |
|---|---|
| room temperature 18.5, room setpoint 22.0, normal / setback / frost 22.0 / 19.5 / 10.0, all weekly programs (heating 1–3, hot water, circulation), hot-water setpoints, holiday and summer-time dates, last error (code 0, type 3, same date), clock, outside temperatures (11.0, mixed 9.1, weighted 3.6), versions 327 / 30 | slope 13.5 / 14.0, `ControlVariation` OutsideAndRoom / Outside, circuit type Universal / Radiator60, boost 2.0 / 8.0, flow setpoint 60.0 / 48.6, heat demand 60.0 / 56.6 |

That is the split the test installation shows (one store for programs and room setpoints, the
circuit settings per address), now on software 27.30. Whether one physical unit answers at both
addresses is not in the report.

**Heating curve, a point at slope 14.** `fs2` (Outside, no room influence): slope 14.0, room
setpoint 22.0, mixed outside temperature 9.1, flow setpoint 48.6. The empirical formula of
[heating-curve.md](heating-curve.md) gives 48.58 with x = 22.0 − 9.1 (46.1 with the outside
temperature 11.0, 55.2 with the weighted 3.6). One point, outside the slopes 19–21 the bus
covered there. `fs1` (with room influence, room 4 K below its setpoint) is at its flow maximum
60.0.

**Heat demand.** `fs2` 56.6 = flow setpoint 48.6 + boost 8.0; `fs1` 60.0 (60.0 + 2.0, held at
the flow maximum 60.0). The boiler's `HeatDemandTemp` reads 60.0, the higher of the two.

**Module `51` (`51.w.em2`, 72.03, no system manager).** Flow 45.8 at the report's read (36.1 in the
diagnostics), setpoint 48.0 against 48.6 at `75` (not read at the same instant); its own slope
10.0, unused with a room unit fitted, as on the test installation.

### What the report could not send

Nine requests were not sent, the add-on's ebusd taking no raw reads (option `report_raw_reads`
off): EEPROM `0x1b`, `0x27`,
`0x33`, `0x3f` of `08` (P42, P43 and the parameter block), display slots `14` (P20), `1e`
(P30) and `9f` (flue gas) of `08`, and `09 02` at `0x0011` of `35` and `75`.

## Questions for the owner of the installation

Panel values to note, burner off, then compare (prediction from the decoded values):

1. Info values: i19 = 1.7 bar, i40 / i41 = 61 / 586, i42 / i43 = 3 / 661, i45 = 90,
   i46 / i47 = 5 / 109, i48 = 2 (or 0, if it is the failed ignitions).
2. Fault memory: fault 1 = W22 (load 17.5 kW, i14 = 14 s, flow 26, flue gas 24, outside 7, hot
   water 30 °C), fault 2 = F43 (flow 31, flue gas 22, hot water 30 °C).
3. One room unit or two: which display shows circuit 1 and circuit 2, and its software.

## Not verified

- The values are those the user's ebusd decoded with the definitions of the report's version; no display of the device was compared.
- Not in the report: the traffic of the other participants, the scan option of the user's ebusd, ebusd's own error lines (see the profile's comments for what the runs assume).
- 08: the identification answer has bytes ebusd's text does not show (the composed answer would differ): the raw answer is used
- 35: the identification answer has bytes ebusd's text does not show (the composed answer would differ): the raw answer is used
- 51: the identification answer has bytes ebusd's text does not show (the composed answer would differ): the raw answer is used
- 75: the identification answer has bytes ebusd's text does not show (the composed answer would differ): the raw answer is used
- f6: the identification answer has bytes ebusd's text does not show (the composed answer would differ): the raw answer is used
- 2 read(s) already on record in operating-mode, linked (--link-evidence): its readings of these circuits answer too
- 3 read(s) already on record in wtc-ob-third-party-reads, linked (--link-evidence): its readings of these circuits answer too
- 08: the report's ebusd loaded weishaupt2mqtt/08.w.ob.HW5103.csv: the release's kromschroeder/08.w.ob.HW5103.csv expected
- 35: the report's ebusd loaded weishaupt2mqtt/35.w.fs1.csv: the release's kromschroeder/35.w.fs1.csv expected
- 51: the report's ebusd loaded weishaupt2mqtt/51.w.em2.csv: the release's kromschroeder/51.w.em2.csv expected
- 75: the report's ebusd loaded weishaupt2mqtt/75.w.fs2.csv: the release's kromschroeder/75.w.fs2.csv expected
- Third-party data: one report, one installation; no panel value, no capture of the bus.
