# Third-party data from the issues of the official ebusd repositories

## What

Scan lines and telegrams of Weishaupt / Kromschröder installations posted in public issues of
`john30/ebusd` and `john30/ebusd-configuration`, collected, checked and replayed through release
2.5.1. **Every byte below comes from other installations**, as their owners posted it: not from
the test site of this project. Nothing was sent to a bus for this record and no definition was
changed. Issues carry no licence: the telegrams are used as facts, cited by issue and date,
people named only by their GitHub account; nothing of them is a fixture.

Sources (read 2026-12-15; the date is the post that carries the data):

| Issue | Account, date | Equipment as posted | Data |
|---|---|---|---|
| [john30/ebusd#76](https://github.com/john30/ebusd/issues/76) | J0EK3R, 2017-03-30 | not named | `ebusctl info` with five scan lines; decoded values only |
| [john30/ebusd#178](https://github.com/john30/ebusd/issues/178) | Dollargrin, 2018-04-01 | WTC 15-A, nothing else on the bus | two scan lines; two `50 0a` broadcasts (no check byte in the log format) |
| [john30/ebusd#311](https://github.com/john30/ebusd/issues/311) | TheEPIX, 2019-11-11 | not named here; the same account names its WTC25 in #207 and #248 | two scan lines; `50 0a`, `07 00`, two `70 51 09 02` (log format without CRC) |
| [john30/ebusd#1294](https://github.com/john30/ebusd/issues/1294) | thomaskilian, 2024-06-27 | not named (several room units and modules) | `ebusctl info` with eight scan lines; ten raw lines with CRC and ACK |
| [john30/ebusd-configuration#461](https://github.com/john30/ebusd-configuration/issues/461) | thomaslunze, 2025-01-05 | not named | two scan answers with bytes; `07 00`, `05 07` (log format without CRC) |
| same issue | sgacond, 2025-01-06 | WWP L7 heat pump | two scan lines; ten `30 f1 50 23` (without CRC) |
| [john30/ebusd-configuration#616](https://github.com/john30/ebusd-configuration/issues/616) | andiloechle-bit, 2026-06-12 | WTC-OB 25-A W-PEA, WCM-FS 2.0 | one scan line (micro-ebusd); telegram prefixes only |
| [john30/ebusd#1814](https://github.com/john30/ebusd/issues/1814) | bg000331, 2026-10-27 to 2026-11-09 | WTC 32, WCM-EM, WCM-FS; adapter C5, firmware `1.1[6911]`, enhanced over TCP | five `31 75 09 02` exchanges in the text; an attached ebusd log (below) |

The attachment of #1814 (`…_ebusd_2026-10-29T14-29-52.229Z.log`, posted 2026-10-29) was
downloaded into a new folder under `out/` (not versioned), sha256 `f8934cfcae9f5bbc…`, and
only read: 10 000 lines (probably an export cap), 2026-10-29 13:04:14 to 15:29:52; ebusd's
decoded notices throughout, raw bus lines (`<` …, with CRC and ACK) from 15:00:11. The
configuration it ran was the J0EK3R files (circuit names `sc`, `hc1`, `hc2`).

Also by TheEPIX: [john30/ebusd#207](https://github.com/john30/ebusd/issues/207) (comment of
2019-01-03) and [#248](https://github.com/john30/ebusd/issues/248) (2019-01-04) try
`hex 08 50 03 01 26` on that WTC25, the display-slot read `50 03` that
`second-installation-ebus2mqtt.md` knows from a WTC 25-A; no answer is posted.

Searched and left out: the WRSol solar controller (manufacturer TEM, not a Kromschröder
device: configuration#9, #165, #635; ebusd#194, #1307, #1326, #439, #1566, #1597, #1713);
Wolf installations, which also scan as Kromschröder (configuration#71, #100, #440, #579,
#602; ebusd#578, #1054, #1555); threads with no Weishaupt data (configuration#198, #355;
ebusd#72, a feature request by J0EK3R; #255, a J0EK3R configuration without telegrams; #374,
a heater of unnamed make, screenshots only; #1122, a WTC-25 with no data; #1464, #1534,
#1712; #167, the check-byte discussion: Wolf data and the owner's own comments). The WTU oil
boiler of a comment on configuration#461 has no data. Searches (`gh search issues`, 2026-12-15) in both
repositories: Weishaupt, Kromschroeder, Kromschröder, WCM, WTC, WWST, WTC-OB, WCM-FS, W-PEA,
WRSol, `500a`, `5022`; the GitHub search API's rate limit cut some of the second round.

## Scan lines

ebusd prints the scan answer as `ID;software;hardware`, `?` for a non-printable ID byte and
`-` for hardware `ffff`. Raw bytes are given where the source has them. "Loads" is what release
2.5.1 loads for that answer: established with the stock ebusd 26.1 image,
`--checkconfig --scanconfig --inject <answer>`, one answer at a time. Where the source gives
only ebusd's text, the answer was rebuilt from it (ID `W` plus four spaces) for that test; the
file choice depends only on ID, software and hardware.

| Issue | Addr | ID | SW | HW | Raw answer | Equipment (as posted or inferred) | Loads with 2.5.1 |
|---|---|---|---|---|---|---|---|
| ebusd#76 | `08` | `W` | `0216` | `0101` | – | boiler automat | `08..hc` |
| ebusd#76 | `f6` | `WWST?` | `0216` | `0101` | – | heat generation manager (= boiler) | none |
| ebusd#76 | `35`, `75` | (empty) | `2633` | `0000` | – | room units | `35.w.fs1`, `75.w.fs2` only if the ID reads `w`; here it printed empty: not tested |
| ebusd#76 | `51` | (empty) | `3233` | `0001` | – | heating module | as above |
| ebusd#178 | `08` | `W` | `0306` | `0301` | – | WTC 15-A automat | `08..hc` |
| ebusd#311 | `35` | `W` | `9622` | `-` | – | room unit (master `30` seen) | `35.w.fs1` |
| ebusd#311 | `51` | `W` | `6717` | `-` | – | heating module (master `70` reads it) | `51.w.em2` |
| ebusd#178 | `f6` | `WWST?` | `0306` | `0301` | – | the same boiler | none |
| ebusd#1294 | `08` | `W` | `0215` | `0101` | – | boiler automat | `08..hc` |
| ebusd#1294 | `f6` | `WWST?` | `0215` | `0101` | – | the same boiler | none |
| ebusd#1294 | `35`, `75` | `W` | `2634` | `0000` | – | room units (masters `30`, `70`) | `35.w.fs1`, `75.w.fs2` |
| ebusd#1294 | `51`, `52` | `W` | `3234` | `0001` | – | heating modules | `51.w.em2`, `52.w.em3` |
| ebusd#1294 | `f5` | `W` | `3234` | `0001` | – | module software at a room-unit address (master `f0` present) | `f5.w.fs3`, a room-unit file |
| conf#461 | `35` | `W` | `9631` | `-` | `0a 50 57 02 00 08 00 96 31 ff ff` | room unit | `35.w.fs1` |
| conf#461 | `f6` | `WWST1` | `0315` | `0301` | `0a 50 57 57 53 54 31 03 15 03 01` | boiler (as the WTC 25-A of `second-installation-ebus2mqtt.md`) | none |
| conf#461 (WWP) | `35` | `W` | `8002` | `-` | – | room unit of a WWP L7 heat pump | `35.w.fs1` |
| conf#461 (WWP) | `f6` | (manufacturer `0`, empty ID) | `0381` | `0381` | – | heat pump | none |
| conf#616 | not given | `WWST?` | `410` | `5103` | – | WTC-OB 25-A (micro-ebusd prints `410`) | at `08`: `08.w.ob.HW5103` (tested as `0410`); at `f6`: none |
| ebusd#1814 | `08` | `W<` | `0424` | `0400` | `0a 50 57 3c 00 3c 31 04 24 04 00` | WTC 32 automat | `08..hc` |
| ebusd#1814 | `f6` | `WWST1` | `0424` | `0400` | `0a 50 57 57 53 54 31 04 24 04 00` | the same boiler | none |
| ebusd#1814 | `35` | `W` | `9631` | `-` | `0a 50 57 02 00 08 00 96 31 ff ff` | room unit WCM-FS (master `30`) | `35.w.fs1` |
| ebusd#1814 | `51` | `W` | `2304` | `-` | `0a 50 57 03 00 08 00 23 04 ff ff` | heating module WCM-EM | `51.w.em2` |
| ebusd#1814 | (`70` → `fe`) | `W` | `9633` | `-` | `0a 50 57 02 00 08 80 96 33 ff ff` (`07 04` broadcast) | the room unit at `70` announcing itself | `75.w.fs2` if `75` answers the same |

Also seen in #1814: `70 fe 07 04` with `0a 50 57 03 00 08 40 23 04 ff ff` (the module's software
with `40` in the fifth ID byte, sent by `70`), and `70 fe 07 ff` (sign of life). The text of
#1814 gives `75;Kromschroeder;W ;2304;-`, while the log shows `2304` at `51` and `70`
announcing `9633`: one of the two is a slip, not settled here.

The four ID bytes after `W` of the automat differ between boilers: `3c 00 3c 31` here,
`2d 00 2d 31` on the WTC 45-A (`wtc45a-third-party-data.md`, captured). Whether they encode the
boiler type or size is not established (`0x3c` = 60 does not fit a WTC 32).

On none of these installations does a scan load `08.w.bc1.SW1104` (software `1104` only):
the upstream `08..hc` loads at `08` (reads `50 22` without the check byte), except on the
WTC-OB 25-A of configuration#616, whose hardware `5103` selects `08.w.ob.HW5103`. The files of
the room units and modules load by address, whatever their software.

**Software of the room units and modules.** The test site has room units `2726` and modules
`7203` (system manager `6618`, `choice-date-program-writes.md`, `heat-demand.md`). The
third-party ones: room units `2633` (2017), `2634` (2024), `9622` (2019), `9631`, `9633`
(2025–2026), `8002` (the WWP's); modules `3233`, `3234`, `6717`, `2304`. None is a version
the definitions were checked on, yet each loads `35.w.fs1` / `75.w.fs2` / `f5.w.fs3` or
`51.w.em2` / `52.w.em3` with all their reads and writes. Two data points pull in opposite
directions: the room unit / module exchange of #1814 (room unit `9633`, module `2304`) uses
the registers of the test site one for one (below), while the room-unit registers read there
do not (`05 00`, `08 00`, `0d 00`, `0f 00`, below).

## Check bytes

**eBUS frame CRC** (polynomial `9b`, ebusd's): computed offline for every raw line.

- ebusd#1294: the six raw telegrams (`70 f1 05 07`, `f0 f1 05 07`, `30 f1 05 07`, `30 fe 09 03`,
  `70 51 50 10` with its answer, `31 08 50 00` with its answer): 6 of 6 master parts and 2 of 2
  slave parts check, each acknowledged `00`.
- ebusd#1814, raw part of the log (15:00 to 15:29): 752 complete telegrams in 16 kinds (below)
  check, master and slave parts (16 master prefixes, those of the replay table). 55 lines are fragments cut by the arbitration errors the issue
  is about (no ACK, a lost byte, a truncated answer). One of them,
  `70 f6 07 04 00 54 00 0a 50 57 57 53 54 31 04 24 04 3a 00`, passes the CRC because the lost
  byte is the `00` before the CRC; it is counted only because no master ACK follows, and is left
  out. `30 50 50 14` (128 times) is complete but never acknowledged: nothing answers at `50`.

**Weishaupt check byte** (polynomial `5c`, initial value the first byte, routine of
`scripts/register-survey.py`):

| Source | Telegram | Check byte | Result |
|---|---|---|---|
| conf#461 (WWP) | `30 f1 50 23`, 10 writes, master data `<crc> <reg lo> <reg hi> <val lo> <val hi> 5d 01 00 00` | first byte | 10 of 10, over the eight bytes after it, tail included |
| ebusd#1294 | `31 08 50 00 03 c1 12 c9` (answered `03 00 01 00`) | `c1` over `12 c9` | matches: check byte first, over the two bytes after it |
| ebusd#1294 | `70 51 50 10 04 66 1c 02 80` | `66` over `1c 02 80` would be `9c` | not a check byte: `50 10` has none (`66 1c` reads as 28.398 °C) |
| ebusd#1814 | `31 75 09 02`, `70 51 09 02`, `70 51 09 03` | – | no check byte in `09 02` / `09 03`, as here (`write-methods.md`) |

The WWP writes carry the eight-byte form with the tail `5d 01 00 00`, known from a Wolf boiler
(`register-write-crc.md`, section 2) and from a WCM-COM writing to a room unit
(`wtc-ob-18b-public-repository.md`, section 2); here the sender is the room unit `30` itself,
writing to `f1` of a heat pump. The registers written (`0x0285`, `0x06a5`, `0x06a7`, `0x06a8`,
`0x06b1`, `0x06b4`, `0x06b6`, `0x06fe`, `0x06ff`, `0x0703`) are not in any file here. Heat pumps
are outside this project.

The `50 00` of #1294 has three bytes (`c1 12 c9`) where the boiler files here send five
(`26 06 01 72 e6`); both put the check byte first. Which memory the J0EK3R read targets is not
established; it answered `01` (`DHWSensorDefective`) on that automat (`0215`).

## Replay through release 2.5.1

The compiled CSV of `weishaupt-2.5.1` (`weishaupt-ebusd-config-2.5.1.tar.gz`, sha256
`47bf1771…2283796`, equal to `sha256sums-2.5.1.txt` of the release) was loaded into the stock
image `john30/ebusd:v26.1` (no bus) as `scripts/fixtures.py` does: root files and the lot files,
`08.w.ob.HW5103` left out (one file per address), `--scanconfig=off`, every distinct complete
telegram injected with `--inject=stop`. 168 distinct telegrams: 139 from the raw part of the
#1814 log, 1 unanswered `30 50 50 14` from it, 5 from the text of #1814, 7 from #1294 (raw and
decoded), 2 from #178 and 14 from configuration#461. Each one produced one line of ebusd:

| Telegram | Source | Distinct | Result with 2.5.1 |
|---|---|---|---|
| `f1 fe 50 0a` | #1814 (39), #178 (2) | 41 | `KaStatus`, all decoded (and the one of #311, replayed separately) |
| `30 fe 07 00` | #1814 (24), conf#461 (1) | 25 | `Datetime`, all decoded |
| `70 51 50 14` + answer | #1814 | 56 | `HcMode` of `em2`, all decoded |
| `30 50 50 14`, no answer | #1814 | 1 | `HcMode` of `em1`: refused, "invalid position" (no slave part; on the WTC 45-A the refusal came earlier, from the range check of a room temperature of −99.3) |
| `30 f1 05 07`, `70 f1 05 07`, `f0 f1 05 07` | #1814, #1294, conf#461 | 6 | `PowerDemand` of `fs1`, `fs2`, `fs3`, all decoded |
| `07 04` answers and broadcasts, `07 ff` | #1814, conf#461 | 11 | 8 scan answers stored as identification, `IdAnswer` for the two `70 fe 07 04`, `Signoflife` for `70 fe 07 ff` |
| `70 51 09 02`, `70 51 09 03`, `31 75 09 02` | #1814 | 14 | "unknown MS cmd" (not defined here) |
| `30 fe 09 03` | #1294 | 2 | "unknown BC cmd" |
| `70 51 50 10` | #1294 | 1 | "unknown MS cmd" |
| `31 08 50 00` (three-byte ID) | #1294 | 1 | "unknown MS cmd" |
| `30 f1 50 23` (WWP) | conf#461 | 10 | "unknown MM cmd" |

Nothing that matches a definition is refused, except the unanswered `50 14` at `50`. With the
scan answers of each installation (section "Scan lines"), `KaStatus` and `Datetime` decode
everywhere (`broadcast.csv`), `HcMode` of `em2` and `PowerDemand` where `51` and `35` / `75`
load, as they do in #1814 and #1294.

### WTC 32 of ebusd#1814

Status broadcast `50 0a` (`KaStatus`), 39 distinct telegrams between 15:00 and 15:29:

| Data after `0d` | Phase | Byte 2 | Byte 3 | Load | Flow | Outside, weighted | Setpoint |
|---|---|---|---|---|---|---|---|
| `01 06 7f 4a 1e 44 ff ff 00 0a 61 07 3a` | 6 BurnerInOperation | flame, valves 1 and 2, pump | `4a` | 30 | 34.0 | 10.000, 7.379 | 58 |
| `01 06 7f 4a 64 6c ff ff 00 0a 6d 07 3a` | 6 | the same | `4a` | 100 | 54.0 | 10.000, 7.426 | 58 |
| `01 00 47 0a 00 34 ff ff 00 0a 5f 07 3a` | 0 BurnerOff | pump | `0a` | 0 | 26.0 | 10.000, 7.371 | 58 |

(The lowest and highest load seen, and one of the seven telegrams with the burner off.) In all 39: flue gas and hot water `ff` (no sensor, no tank at the boiler);
byte 3 `0a` off and `4a` firing, so bit `08` (`service` in the definition) is set throughout and
bit `40` (`circpump`) follows the burner, as on the WTC 45-A; bit `20` never set. Load rises
from 30 to 100 % within a run.

Heat demand and room-unit exchange agree with each other:

- `70 f1 05 07` `bb ff a0 03 00 80 ff ff ff` (`fs2` `PowerDemand`): status 187, 58.00 °C, equal to
  the setpoint byte of `KaStatus` (58).
- `70 51 50 14` master data `03 00 38 00 15 00 ff`: heating on, flow setpoint 56.0 °C, room
  21.0 °C. The answers (56 distinct) all read operating mode 0, pump on, valve opening on, flow 21.9 to 38.9 °C,
  outside −100.0 (no sensor at the module), boost offset 2.0 K, maximum 75.0 °C, minimum
  8.0 °C. 56.0 + 2.0 = 58.0, the demand sent to `f1`.
- `30 f1 05 07` `bb ff 70 01 00 80 ff ff ff` (`fs1`): 23.00 °C; `30 50 50 14` asks 23.0 °C at
  `50`, where nothing answers.

Room unit to module, without a definition here (`70 → 51`, every 20 s or so):

| Service | Register | Data | Reading | Known here |
|---|---|---|---|---|
| `09 02` read | `0c 0a` | `4a 00` | 74 (7.4 in tenths: the weighted outside temperature of `KaStatus` reads 7.4; on #311, `32 00` = 5.0 next to a weighted 5.000) | the same read, `room-units-shared-store.md` |
| `09 02` read | `29 0a` | `00 00` | 0 | `H1Status` of `em2` (`50 22` `32 29 0a`) |
| `09 02` read | `0e 00` | `18 fc` | −1000 (−100.0 in tenths, the "no sensor" value) | single read in the dumps of 2026-11-29 (`docs/old-csv-hypotheses.md`) |
| `09 02` read | `59 03` | `00 00` | 0 | the same read here |
| `09 03` write | `20 0a`, `85 02` | `00 00` | 0 | the same two writes every 20 s here |
| `09 03` write | `28 00` | `ee 02` | 75.0 °C | `SupplyMaxTemp` of `em2`; the same write here |
| `09 03` write | `2b 01` | `50 00` | 8.0 °C | `SupplyMinTemp` of `em2`; the same write here |
| `09 03` write | `b1 09` | `b4 00` | 180 | the same write here (`register-survey-findings.md`: `b1 09` 180) |

So the room unit pushes the maximum and minimum flow temperature to its module by `09 03`, and
the module reports them back in `50 14`: the same exchange, register for register, as on the
test site.

ebusd (31) to the room unit `75`, `09 02` reads from the text of the issue, against the `50 22`
definitions of `fs2` for the same registers:

| Register | Answer | Reading | `fs2` here |
|---|---|---|---|
| `05 00` | `00 80` | `0x8000` | `RoomNormalTemp` (`70 05 00`) |
| `08 00` | `00 80` | `0x8000` | `RoomSetbackTemp` (`58 08 00`) |
| `0d 00` | `3a 02` | 57.0 °C | not defined; vendor catalogue: flow temperature of the heat source |
| `0f 00` | `c3 00` | 19.5 °C | not defined at the room unit; `SupplyHCTemp` of `em2` / `em3` |
| `2b 01` | `50 00` | 8.0 °C | `SupplyMinTemp` (`81 2b 01`) |

`0x8000` is the answer for a register that does not exist. On the room unit `35` here
(software `2726`) it is the other way round: by `50 22`, `05 00` and `08 00` answer 21.0 and
14.0 °C (`room-units-reads.md`) while `0d 00` and `0f 00` answer `00 80` (register survey,
pass 1, 2026-11-19 20:09, `out/register-survey-pass1-results.csv`). Two differences are
mixed: the service (`09 02` there, `50 22` here) and the room-unit software (`9633` there,
`2726` here). Which one makes the difference is not established.

### WTC 15-A of ebusd#178

`f1 fe 50 0a` `01 06 7f 52 54 5a ff 6c 00 01 ff 01 08` and `… 52 20 70 …`: phase 6, flame,
both valves, pump; load 84 and 32 %, flow 45.0 and 56.0 °C, hot water 54.0 °C, outside 1.000,
weighted 1.996, setpoint 8. Byte 3 `52`: bits `02`, `10` and `40` (`circpump` with the burner,
as on the WTC 32 and the WTC 45-A); bit `10` is unnamed in the definition. A setpoint of 8 while
firing at 1 °C outside with a tank present suggests a hot-water load; not established.

### ebusd#1294

`PowerDemand`: `30 f1` `55 04 80 00 00 80 ff 65 ff` (`fs1`: status 85, second byte 4, 8.00 °C,
hot-water setpoint 50.5 °C), `70 f1` `55 ff d0 00 …` (`fs2`: 13.00 °C), `f0 f1` `55 03 d0 00 …`
(`fs3`, second byte 3). The second byte is `ff` from every room unit here; this installation
sends `03` and `04` (J0EK3R's file calls them "stopconsumer" and "startconsumer"; not
established). Status 85 (`55`) from all three, as from a room unit in setback here.

`70 51 50 10`, a service not defined here (`docs/plan.md`: not on this bus), seen once with its
answer: master data `66 1c 02 80`, answer `1a 10 30 20 1b 20 20 00 00`. J0EK3R's file decodes
it (posted as text) as 28.398, "Program", 128, 13.0, 8.0, 24.0, 32, 27, "hotwater", 32, 0, 0.

`30 fe 09 03` broadcasts from the room unit at `30`: `76 00` = `94 02` (660, raw with CRC) and
`78 00` = `18 fc` (−1000, from the decoded log). Not seen here.

### configuration#461

`30 fe 07 00` `00 09 ff 14 23 06 01 01 25` decodes to 9.0 °C, 23:14, 06.01.2025, in a log
line stamped 2025-01-05 22:16 (comment created 21:15 UTC): the room unit's date is a day ahead
of the log, its time about an hour; not explained.

### ebusd#311

`f1 fe 50 0a` `01 00 47 82 00 aa 78 6c 00 05 00 05 3c`: phase 0, pump on, byte 3 `82` (bit
`02`, and bit `80`, `dhwpump`), load 0, flow 85.0 °C, flue gas 120, hot water 54.0 °C,
outside 5.000, weighted 5.000, setpoint 60: the boiler just after a hot-water load, as it
looks; not established. `30 fe 07 00` decodes to 5.0 °C, 20:48, 11.11.2019 in a log stamped
19:48 (the room unit an hour ahead). `70 51 09 02` of `0c 0a` (`32 00`) and `29 0a`
(`00 00`): the same reads as on #1814 and here, from the room unit at `70` to the module
`51`. `30 f1 05 07` `bb ff 1e 02 …`: status 187, 33.88 °C.

## How it was established

Read only, 2026-12-15. Issue texts and comments fetched with `gh api` into a scratch folder;
the one attachment downloaded as above and read as text, nothing of it run. Raw lines parsed
offline (unescape, frame CRC, ACKs), complete telegrams injected into the stock ebusd 26.1 image
with the release files (the three telegrams of #311 in a second run, same files); scan-file
choice tested with `--checkconfig --scanconfig --inject`. Room-unit registers of the test site
taken from its register survey (`out/register-survey-pass1-results.csv`, not versioned).
Nothing was sent to any bus, nothing was posted.

## Equipment

- Third party, as listed in the source table: a WTC 15-A (automat `0306` / `0301`); an
  installation of unnamed boiler with a room unit `9622` and a module `6717` (#311); a WTC 32
  (`0424` / `0400`) with two WCM-FS (masters `30`, `70`; software `9631`, `9633`) and one WCM-EM
  (`51`, `2304`), no system manager; a WTC-OB 25-A (`410` / `5103`); two installations of
  unnamed boilers with automats `0216` / `0101` (2017) and `0215` / `0101` (2024), each with
  room units `263x` and modules `323x`; one of unnamed equipment with `f6` `0315` / `0301`; a
  WWP L7 heat pump.
- Compared with: this project's test site (two WTC-GB 250, automat `1104`, under a WCM-KA with
  WCM-EM and WCM-FS), and the third-party records `second-installation-ebus2mqtt.md`,
  `wtc-ob-third-party-reads.md`, `wtc-ob-18b-public-repository.md`, `wtc45a-third-party-data.md`.

## Date

Posts 2017-03-30 to 2026-11-09; log 2026-10-29; read here 2026-12-15. Room-unit survey of
the test site quoted: 2026-11-19.

## Not verified

- The equipment of #76, #311, #1294 and the first comment of configuration#461: not named by
  the posters (#311 only through the same account's WTC25 in #207 and #248).
- The address of the WTC-OB scan line in configuration#616.
- Whether the decoded-only telegrams (#178, configuration#461, part of #1294) were complete:
  their CRC is not in the posts.
- The meaning of byte 3 bit `08` (`service`) set in every broadcast of the WTC 32, and of bit `10`
  on the WTC 15-A.
- `0x8000` from `09 02` at `05 00` and `08 00` on the room unit of #1814.
- The fields of `50 10` and the registers `76 00` / `78 00` of the `09 03` broadcasts.

## Proposals for the owner (ranked)

1. **Room-unit and module files load whatever the software** (section "Scan lines"). A WWP
   heat-pump owner running `--scanconfig` gets `35.w.fs1` with its 124 writes; a room unit
   `9633` gets a file whose `05 00` / `08 00` it may not have. The owner settled the same
   question for the boiler files (`SW1104`). Options: keep loading by address and add a
   known-limit sentence to the notice (room units checked on `2726`, modules on `7203`; the
   exchange of #1814 supports keeping the module files); or select the room-unit files by
   software, as the boiler files are (`SW2726` in the name, which would leave every other room
   unit without a file).
2. **Ask bg000331 (on #1814, the owner's call)**: a few `50 22` reads of `05 00`, `08 00`,
   `0d 00`, `0f 00` on `75`, which would separate the service from the room-unit software; the
   exact boiler model; whether the panel shows a service message (bit `08` of byte 3 set in
   every broadcast); the scan answer of `75` (`9633` or `2304`). The arbitration problem of
   the issue stays upstream's.
3. **One read-only `09 02` of `05 00` and `0d 00` on `35` here**: tests only the service
   (`09 02` against `50 22`) on software `2726`; with item 2 it settles whether the third-party
   `09 02` traffic can be read with the `50 22` definitions.
4. **Ask thomaskilian (on #1294)**: whether the bus still runs, the boiler model, what sits at
   `f0` / `f5` (module software at a room-unit address: with 2.5.1 a scan loads the room-unit
   file `f5.w.fs3` there), and a few raw `50 10` exchanges with what the room unit shows. Would
   decide whether `50 10` is worth a definition.
5. **`HcMode` of `em1` without a module at `50`**: on #1814 and the WTC 45-A, a room unit at
   `30` sends `50 14` to `50` and nothing answers; the definition, a read with an answer part,
   can never decode it, so the room unit's flow setpoint and room temperature are lost on every
   installation without a module at `50`. Whether a passive master-part-only variant is worth
   it is the owner's call.
6. **configuration#616**: already asked in the owner's comment of 2026-12-15 (scan, a few
   values against the panel, software `0410` against the `0520` of the oil file). Nothing more
   until an answer.
7. **Fixtures**: none from issues without the posters' consent. If bg000331 agrees, the
   strongest candidates are the `70 51 50 14` exchange (every field decoded, cross-checked with
   `09 03` and `05 07`) and one `KaStatus` per phase.
8. **`PowerDemand` second byte**: the comment could say that some room units send `03` / `04`
   there (#1294) where the ones here send `ff`, without naming the values; a wording change for
   a later release, once a second source confirms it.
9. **No file for the WWP heat pump or the WRSol**: out of scope; the WWP writes are recorded
   above only as a further source of the eight-byte `50 23` form.
