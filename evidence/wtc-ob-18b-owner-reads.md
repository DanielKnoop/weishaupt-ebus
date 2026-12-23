# Oil boiler WTC-OB 18-B (software 05.10): scan answers and flow-temperature reads from its owner

## What

The read-only answers of the owner of a WTC-OB 18-B, given on 2026-12-22 as comment 7945055619 on
issue 2 of his repository (`B-o-r-i-s-M/Weishaupt-WTC-OB-ebusd-Home-Assistant`), in reply to the
questions of [wtc-ob-18b-public-repository.md](wtc-ob-18b-public-repository.md) (proposals 1 and
3): the identification answers of the devices, two flow-temperature registers read against the
panel's i30, and the list of boiler registers his own CSV reads.

**Third-party data, read on another installation** by its owner, with his add-on's ebusd (no
`ebusctl hex`: `ebusctl scan` and the raw log `--lograwdata`), under the MIT licence of his
repository. Nothing was sent from here.

## Equipment

Oil condensing boiler WTC-OB 18-B, room unit WCM-FS, eBUS adapter, ebusd in a Home Assistant
add-on. The WCM-COM gateway is off the bus. Masters seen: `30`, `f1`, `ff` (ebusd).

## Identification (`07 04`)

| Address | Answer (data bytes) | Reading |
|---|---|---|
| `08` | `0a 50 57 12 00 12 b1 05 10 51 03` | automat software 05.10, hardware 5103 |
| `f6` | `0a 50 57 57 53 54 b1 05 10 51 03` | "WWST", software 05.10, hardware 5103 |
| `35` | `0a 50 57 02 00 08 00 27 30 ff ff` | WCM-FS, software 27.30 |
| `0c` | `0a ff ff ff 00 00 80 ff ff ff ff` | answers, no data (a slave at `0c` with nothing identifying it) |

Software 05.10, not 05.20 as on the 35-B and on the 18-B H-O of
[report-issue-9.md](report-issue-9.md); hardware 5103 is the same, which is what
`08.w.ob.HW5103` is selected on. So the file loads on this boiler too, on a scan, as on the
35-B.

## Flow temperature against the panel (i30)

Raw slave answers (acknowledge, length, data, check byte) as read in his log, local time; the
panel's i30 noted by hand at the time shown.

| Panel i30 | Request `28 0d 00` (`SupplyTemp`) | Request `94 1d 0c` (register `0x0c1d`) |
|---|---|---|
| 09:51 33 | 09:51:19 `00 02 4a 01 51`, data `4a 01` = 33.0 | 09:51:05 `00 02 4a 01 51`, data `4a 01` = 33.0 |
| 09:52 32 | 09:52:45 `00 02 40 01 e5`, data `40 01` = 32.0 | 09:52:13 `00 02 40 01 e5`, data `40 01` = 32.0 |
| 09:58:30 30 | 09:59:05 = 30.0 | 09:58:33 = 30.0 |
| 10:00:10 29 | 10:00:35 = 29.0 | 10:00:21 = 29.0 |
| 10:03:10 33, 10:03:28 35, 10:03:37 37 (burner start 10:02:21) | 10:03:45 = 37.0 | 10:03:13 = 33.0, 10:03:31 = 36.0 |

The two raw answers of `28 0d 00` as reads (request ID of `SupplyTemp`, answer data bytes):

| Time | Request ID | Answer data | Value | Panel i30 |
|---|---|---|---|---|
| 09:51:19 | `28 0d 00` | `4a 01` | 33.0 | 33 |
| 09:52:45 | `28 0d 00` | `40 01` | 32.0 | 32 |

The two raw answers of `94 1d 0c` the same way (register `0x0c1d`; the alternate path
`SupplyTempRegister`, level `service`, from 4.1.0):

| Time | Request ID | Answer data | Value | Panel i30 |
|---|---|---|---|---|
| 09:51:05 | `94 1d 0c` | `4a 01` | 33.0 | 33 |
| 09:52:13 | `94 1d 0c` | `40 01` | 32.0 | 32 |

Both registers follow i30 to the degree, also during the rise after the burner start (1 K every
5 to 10 s), with no lag between them: the owner cannot tell them apart from outside. This is a
panel comparison for `SupplyTemp` (`28 0d 00`, already defined) on a second boiler, and the first
reading of `0x0c1d` against a panel; it does not say which of the two the panel shows.

## Boiler registers of his CSV

His list of the registers read with `08 50 22 03 …`, offered under his MIT licence. **No answer
and no panel value was given for any of them**; the meaning and type are those of his CSV and of
[wtc-ob-18b-public-repository.md](wtc-ob-18b-public-repository.md), section 3.

| ID | Register | His meaning | Type | In `08.w.ob.HW5103` (4.0.0) |
|---|---|---|---|---|
| `94 51 00` | 81 | flame signal 0/1 | UIN | no (bit of `Status`) |
| `39 d9 05`, `dd da 05` | 1497, 1498 | solenoid valve stage 1 / 2 | UIN | no (bits of `Status`) |
| `85 75 01` | 373 | operating phase (i10) | UIN | no (`Status` has the phase) |
| `61 76 01` | 374 | operating state | UIN | no |
| `8c 67 00` | 103 | operating mode code | UIN | no |
| `70 52 00`, `2c 53 00` | 82, 83 | heating / hot-water mode active | UIN | no (`70 52 00` is `MixerPump` on the heating modules, another device) |
| `10 8a 00` | 138 | charge state | UIN | no |
| `94 1d 0c` | 3101 | flow temperature (eSTB) | SIN /10 | no |
| `8c 7c 0c`, `d0 7d 0c` | 3196, 3197 | burner starts, remainder / thousands | UIN | no (`OperatingStatistics1/2` by memory read) |
| `34 7e 0c`, `68 7f 0c` | 3198, 3199 | operating hours, remainder / thousands | UIN | no (same) |
| `36 d0 0e`, `6a d1 0e` | 3792, 3793 | oil counter, thousands / remainder, litres | UIN | no |
| `0a bc 02` | 700 | time since last service | UIN | no (`BurnerServiceHours` is `bc1` only) |

His reading of the pairs: remainder first and thousands second for starts and hours, thousands
first and remainder second for the oil counter (as his table gives them; to be checked against
the panel's i40, i41, i45 and the oil counter before any value is composed).

## Panel-paired answers (comment 7952201759, 2026-12-22, 13:12 UTC)

He filmed the panel scrolling the info level during a burner start and matched the frames against
the raw log (`08 50 22 03 <id>`, answers `00 02 <lo> <hi> <crc>`); the video's timestamps are
about 18 s off and anchored on the phase changes. Times CET.

| Panel | Request ID | Time, answer data | Value |
|---|---|---|---|
| i10 3 → 4 (14:05:43) → 5 → 6 → 7 (14:06:06) | `85 75 01` | 14:05:05 `00 00`, 14:05:35 `03 00`, 14:05:53 `05 00`, 14:06:27 `07 00` | 0, 3, 5, 7 |
| i32 = 1 (about 14:06:32) | `94 51 00` | 14:05:25 `00 00`, 14:05:43 `01 00`, still `01 00` at 14:07:43 | 0, 1 (in phase 4) |
| i40 = 104 | `d0 7d 0c` | 14:06:43 `68 00` | 104 |
| i41 = 117 | `8c 7c 0c` | 14:06:41 `75 00` | 117 |
| i42 = 15 | `68 7f 0c` | 14:06:47 `0f 00` | 15 |
| i43 = 251 | `34 7e 0c` | 14:06:45 `fb 00` | 251 |
| i46 = 19 | `36 d0 0e` | 14:06:49 `13 00` | 19 |
| i47 = 993 | `6a d1 0e` | 14:06:51 `e1 03` | 993 |
| i45 = 950 | `0a bc 02` | 14:06:39 `b6 03` | 950 (tens of hours) |

So the phase register holds the i10 numbers; starts and hours are remainder (`8c 7c 0c`,
`34 7e 0c`) plus thousands (`d0 7d 0c`, `68 7f 0c`); the oil counter is thousands (`36 d0 0e`)
plus remainder (`6a d1 0e`), as in his table (his comment's "first is the remainder" holds for
starts and hours only). Also reported: the burner starts on stage 2 (`dd da 05` = 1, load
18.0 kW) and drops to 11.5 kW.

## Memory reads and other reads on software 05.10 (comment 7952570285, 13:23 UTC)

With messages of `08.w.ob.HW5103` (4.0.0) added to his CSV, read once, raw bus log:

| Message | Request ID | Answer data | Values |
|---|---|---|---|
| `OperatingStatistics1` | `52 06 03 b2 3e` | `00 00 00 05 00 20 25 19 4e 00 93 3b 00` | failed ignitions 0, flame losses 5, service counter 9504 h (i45 950), oil 19993 l (i46 19, i47 993), burner hours 15251 (i42 15, i43 251) |
| `OperatingStatistics2` | `ae 06 03 72 4a` | `00 b5 96 01 e1 d7 00 7b 00` | burner starts 104117 (i40 104, i41 117), operating hours 55265, mains switch-ons 123 |
| `FaultHistoryPointer` | `10 06 02 02 bc` | `00 06` | 6 |

The memory layout holds on software 05.10. Also: `ReturnTemp` 28.0 °C against i36 = 28 (a few
minutes earlier), `BurnerLoadStage1` / `2` 11.5 / 18.0 kW equal to P36 / P37 as set (no bytes
given). The fault history decodes (almost all number 36, one 81 in PostPurge); entries 4, 5, 6
and 1, 16 carry identical `…Values`; not checked against the panel's fault level.

## Both registers of a counter in one read (2026-12-23, 15:01 UTC)

The owner's answer on the same issue to the request for the grouped `50 22` read: a check byte, the two
register addresses, one answer with both values in request order. Sent by the ebusd there as read-only
messages of a CSV (`--enablehex` is off there), each pair right after the two single reads; raw
bus log, times CET.

| Time | Request ID | Answer data | Values |
|---|---|---|---|
| 15:59:45.456 | `8c 7c 0c` | `9f 00` | starts, remainder 159 |
| 15:59:45.623 | `d0 7d 0c` | `68 00` | starts, thousands 104 |
| 15:59:45.815 | `0c 7c 0c 7d 0c` | `9f 00 68 00` | 159 and 104: 104159 starts |
| 15:59:45.985 | `34 7e 0c` | `0a 01` | hours, remainder 266 |
| 15:59:46.152 | `68 7f 0c` | `0f 00` | hours, thousands 15 |
| 15:59:46.343 | `a4 7e 0c 7f 0c` | `0a 01 0f 00` | 266 and 15: 15266 h |
| 15:59:46.521 | `36 d0 0e` | `14 00` | oil, thousands 20 |
| 15:59:46.688 | `6a d1 0e` | `0b 00` | oil, remainder 11 |
| 15:59:46.877 | `82 d0 0e d1 0e` | `14 00 0b 00` | 20 and 11: 20011 l |

Each pair answers the bytes of the two single reads, in request order. The totals follow those of
the day before (104117 starts, 15251 h, 19993 l). The oil counter passed 20000 l in between: the
thousands stepped from 19 to 20 and the remainder started again, as a remainder below 1000 must. The
owner also agrees that the oil counter has the thousands first (above).

So a boiler automat answers the grouped read, at least of two registers on this software. More than two registers in
one read, and software 05.20, were not tried.

## Comparison with the definitions

He compared `08.w.ob.HW5103` and `35.w.fs1` of `weishaupt-4.0.0` with his CSV: the nine shared
boiler registers and the nine room-unit registers agree in ID, type and divisor. His second
finding, in his words on issue 1 of the same repository: writes to the WCM-FS are taken from
`ff` only once the WCM-COM is off the bus, and he reads every write back.

## Date

Read by the owner on 2026-12-22 (log times above); recorded 2026-12-22. The grouped reads: 2026-12-23,
recorded the same day.

## Not verified

- Any answer of the registers `39 d9 05`, `dd da 05` (beyond the start), `61 76 01`, `8c 67 00`,
  `70 52 00`, `2c 53 00`, `10 8a 00`.
- The panel's fault level against the fault history; the `ReturnTemp` and burner-load bytes.
- Whether `0x0c1d` is the register the panel's i30 reads, or `0x000d`; both agree on this boiler
  (the one boiler with both reads on record; the public repository's one answer of `0x0c1d`,
  24.0 °C, has no `0x000d` beside it).
- `0c`: what answers there, and why without data.
- The meaning of `617601`, `8c6700`, `108a00` (his "n/a" candidates).

## Proposals for the owner

1. Fixtures: the two answers of `28 0d 00` above, with i30 (done: `fixtures.toml`).
2. Done: answered (above). A reply asked for raw answers of five registers with the panel value beside, not for the whole
   list: `945100` (flame) and `857501` (phase, i10) across a burner start, `8c7c0c` + `d07d0c`
   and `347e0c` + `687f0c` against i40 / i41, `36d00e` + `6ad10e` against the oil counter,
   `0abc02` against i45.
3. Nothing was defined from the table at first (rule 3): flame, valves and phase duplicate bits
   of `Status`; the counters would be a second path to `OperatingStatistics`; `0x0c1d`
   duplicates `SupplyTemp`. Counters, phase, flame and `0x0c1d` are now alternate paths (4 and
   5); the valves are not.
4. Done (owner's decision of 2026-12-22, 4.1.0): the seven counter registers of "Panel-paired
   answers" are defined as alternate paths at the ebusd user level `service`
   ([hypotheses.md](../docs/hypotheses.md), "Alternate paths"): `ob/BurnerStartsRemainder`
   (`8c 7c 0c`), `BurnerStartsThousands` (`d0 7d 0c`), `BurnerHoursRemainder` (`34 7e 0c`),
   `BurnerHoursThousands` (`68 7f 0c`), `OilConsumptionThousands` (`36 d0 0e`),
   `OilConsumptionRemainder` (`6a d1 0e`), `BurnerServiceHours` (`0a bc 02`), one register
   each, with the fixtures of the table. `OperatingStatistics1` and `2` stay the public path.
   The read of both registers of a pair in one telegram (the grouped `50 22` read), which no
   boiler automat was ever asked, is a hypothesis (owner, 2026-12-22): h436 to h438, batch 7 of
   [hypotheses.md](../docs/hypotheses.md), leaning on these single reads. **Confirmed on
   2026-12-23** by the reads above: `ob/BurnerStartsPair`, `BurnerHoursPair` and
   `OilConsumptionPair` are alternate paths at the level `service`, each reading the whole
   counter of its twin as the sum of two fields.
5. Done (owner's go of 2026-12-22, 4.1.0): three more alternate paths at the level `service`.
   `ob/OperatingPhaseRegister` (`85 75 01`, register `0x0175`): 0, 3, 5, 7 as the panel's i10
   stepped, the i10 numbers that `Status` field `operatingphase` carries. `ob/FlameSignal`
   (`94 51 00`, register `0x0051`): 0 before the start and 1 from phase 4 on, the panel's i32,
   the flame signal (manual 83314005 p. 46: 0 no flame, 1 flame), twin `Status` field
   `flame`. `Status` is a broadcast ebusd cannot poll: these two registers are the one path a
   client can ask for. `ob/SupplyTempRegister` (`94 1d 0c`, register `0x0c1d`): the same answer
   bytes as `SupplyTemp` seconds apart, twin `SupplyTemp`. Fixtures: the rows above. Neither
   the phase nor the flame register was read beside a `Status` telegram: the twin is by
   meaning, through the panel.
