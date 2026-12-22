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

## Comparison with the definitions

He compared `08.w.ob.HW5103` and `35.w.fs1` of `weishaupt-4.0.0` with his CSV: the nine shared
boiler registers and the nine room-unit registers agree in ID, type and divisor. His second
finding, in his words on issue 1 of the same repository: writes to the WCM-FS are taken from
`ff` only once the WCM-COM is off the bus, and he reads every write back.

## Date

Read by the owner on 2026-12-22 (log times above); recorded 2026-12-22.

## Not verified

- Any answer of the registers of the last table; no panel value except i30.
- Whether `0x0c1d` is the register the panel's i30 reads, or `0x000d`; both agree on two boilers.
- `0c`: what answers there, and why without data.
- The meaning of `617601`, `8c6700`, `108a00` (his "n/a" candidates).

## Proposals for the owner

1. Fixtures: the two answers of `28 0d 00` above, with i30 (done: `fixtures.toml`).
2. A reply asking for raw answers of five registers with the panel value beside, not for the whole
   list: `945100` (flame) and `857501` (phase, i10) across a burner start, `8c7c0c` + `d07d0c`
   and `347e0c` + `687f0c` against i40 / i41, `36d00e` + `6ad10e` against the oil counter,
   `0abc02` against i45.
3. Nothing is defined from the table now (rule 3): flame, valves and phase duplicate bits of
   `Status`; the counters would be a second path to `OperatingStatistics`; `0x0c1d` duplicates
   `SupplyTemp`.
