# WTC 15-A with automat software 03.06: memory reads at `f6` beside the panel

## What

The owner of a gas WTC 15-A (automat software 03.06, hardware 03.01), GitHub account
`DanielKnoop`, changed four heating-specialist parameters on the boiler panel, read the
automat's memory before and after each change, and restored every setting. He also read the
burner counters I40 / I41 twice while the panel showed them. Posted on
[`aghulas/weishaupt-ebus#5`](https://github.com/aghulas/weishaupt-ebus/issues/5) on 2026-12-20
([16:29 UTC](https://github.com/aghulas/weishaupt-ebus/issues/5#issuecomment-7890308220),
[18:57 UTC](https://github.com/aghulas/weishaupt-ebus/issues/5#issuecomment-7892592470)) and in
his repository `DanielKnoop/ebusd-configuration-weishaupt` (`docs/wtc.md`, `weishaupt/sc.fachmann.inc`,
`weishaupt/sc.zaehler.inc`; commits `3cc9aa2`, `1bb3b85`, `00cce69`).

**Every byte below is third-party data**, read on another installation with the reporter's own
ebusd and definitions, from ebusd's address `31`. Nothing was sent from here. Each value is
compared with the panel by a change made there, which meets rule 3 of `AGENTS.md` for the fields
of `08.w.ga306.SW0306` listed in section 4 and for nothing else.

The installation, as the reporter describes it: a single WTC 15-A gas boiler (no system
manager), a room unit with software 96.34, a WRSol solar controller at `fc` (software 2422).
The automat answers the scan at `08` and at `f6`, both `0306/0301`
([third-party-forum-and-repositories.md](third-party-forum-and-repositories.md), section 2).

## 1. Requests

Three memory reads (`50 00`) to the automat's second participant `f6`, each the ID of the
reporter's own file (the first byte is the request check byte, then the code: number of bytes
minus one in the high nibble, area in the low nibble, then the address):

| Request | Area | From | Bytes | Reporter's name |
|---|---|---|---|---|
| `31 f6 50 00 03 d3 b2 17` | 2 (EEPROM) | `0x17` | 12 | `Fachmann1` |
| `31 f6 50 00 03 e7 b2 23` | 2 (EEPROM) | `0x23` | 12 | `Fachmann2` |
| `31 f6 50 00 03 68 b3 f0` | 3 | `0xf0` | 12 | `Zaehler` |

Every answer is 13 bytes: a status byte `00`, then the 12 bytes asked for. The reporter warns
that a read of area 0 restarted this automat, and that the parameter block sometimes answers a
whole set of implausible values that the next read does not repeat
([third-party-forum-and-repositories.md](third-party-forum-and-repositories.md), section 5).

## 2. Parameter changes on the panel (2026-12-20)

**P52, maximum hot-water load time**, 60 → 55 → 60 min (17:22 CET). `Fachmann2` answers:

- at 55 min: `0d 00 0f 7f 04 00 37 50 51 34 0f 8f 09 01`
- at 60 min: `0d 00 0f 7f 04 00 3c 50 51 34 0f 8f 09 01`

Only the fifth data byte, address `0x27`, moved: `0x37` = 55, `0x3c` = 60. Minutes, unscaled.
`Fachmann1` answered `0d 00 23 02 ef 6e 82 54 54 54 43 1e 3c 62` at both values: `0x21` stayed
`0x3c`, so it is not P52 (the vendor table's P43; P42, P43 and P45 are hidden on that panel). The
panel showed P51 = −5 K and P52 = 60 min after the setting was restored.

**P31, maximum flow temperature**, 35 → 36 → 35 °C. `Fachmann1` answers:

| Time (CET) | Panel | Answer |
|---|---|---|
| 19:36:44 | 35 °C | `0d 00 23 02 ef 6e 82 54 54 54 43 1e 3c 62` |
| 19:53:20 | 36 °C | `0d 00 24 02 ef 6e 82 54 54 54 43 1e 3c 62` |
| 19:55:06 | 35 °C | `0d 00 23 02 ef 6e 82 54 54 54 43 1e 3c 62` |

Only the first data byte, address `0x17`, moved: degrees Celsius, unscaled.

**P41 and P51**, earlier tests by the same reporter, given as the one byte that moved (no whole
answer on record): P41 3 → 4 min moved `0x1f` from `0x43` to `0x44`; P51 −5 → −6 K moved `0x22`
from `0x62` to `0x63`. Both fit the vendor table `0003362` (section 3): P41 in the low six bits
(`0x43` & `0x3f` = 3), P51 in the low three bits stored as minus three minus the panel value
(`0x62` & `0x07` = 2 → −5, 3 → −6). A one-step change cannot tell three bits from four, or six
from four (the reporter's own file reads four for both).

## 3. Info values I40 / I41 beside the panel (2026-12-20)

`Zaehler` answers, read while the panel showed the values:

| Time (CET) | Panel I40 / I41 | Answer |
|---|---|---|
| 19:36:56 | 699 / 237 h | `0d 00 03 ff 35 03 02 bb ed 28 3c 00 ff 00` |
| 19:48:22 | 700 / 238 h | `0d 00 03 ff 35 03 02 bc ee 30 3c 00 ff 00` |

Counted from the first byte after the status byte, bytes 5-6 (`0xf4`, `0xf5`) are I40, high byte
first (`02 bb` = 699, `02 bc` = 700), and byte 7 (`0xf6`) is I41 in whole hours (`ed` = 237,
`ee` = 238). An earlier panel check of 31 October agreed: 861 starts and 210 h (`03 5d`, `d2`),
given as those bytes only.

- **Since reset.** Both are counters since a reset (the reporter's file gives 0 to 999 for I40):
  861 on 31 October and 699 on 20 December is a count that was reset or wrapped in between, not
  a contradiction of the byte places.
- **One byte of hours.** I41 was seen at 210, 237 and 238 only. What happens above 255 (a wrap,
  a higher byte elsewhere, or a cap) is not known.
- The vendor table was not checked for area 3; the four bytes before I40 and the five after it
  are not identified.

## 3b. Eight more parameters of the same two blocks (2026-12-22 and 23)

From the text of [`aghulas/ebusd-configuration#4`](https://github.com/aghulas/ebusd-configuration/pull/4),
the reporter's pull request of 2026-12-23. The same two requests, sent by the reporter's own ebusd; every
change was made on the panel. Nothing was sent from here.

**P50, flow excess while the hot water is loaded**, 15 → 14 → 15 K (2026-12-22). `Fachmann2` answers:

- at 14 K: `0d 00 0e 7f 04 00 3c 50 51 34 0f 8f 09 01`
- at 15 K: `0d 00 0f 7f 04 00 3c 50 51 34 0f 8f 09 01`

Only address `0x23` moved, in K. `0x2b` (P53) stayed `0x0f`.

**P34, burner short-cycle lock**, 15 min → off → 15 min (2026-12-23). `Fachmann1` answers:

- at 15 min: `0d 00 23 02 ef 6e 82 54 54 54 43 1e 3c 62`
- with the panel showing `---`: `0d 00 23 02 e0 6e 82 54 54 54 43 1e 3c 62`

Restoring 15 min gave the first answer again, byte for byte. Only the low four bits of `0x19` moved,
the mask `0x0f` the vendor table gives; `---` is 0.

**Bytes given without a whole answer.** The pull request names the byte before and after, not the
telegrams, and calls them historical observations:

| Parameter | Place | Byte | Panel |
|---|---|---|---|
| P32 flow switching difference | `0x18` | `02`, `05`, `03` (answered 2026-12-24, below) | 2, 5 and 3 K |
| P34 burner short-cycle lock | `0x19` | `e5` → `e6` | 5 → 6 min |
| P36 minimum rating | `0x1c` | `54` → `5b` | 33 → 36 % |
| P37 maximum rating, heating | `0x1e` | `54` → `72` | 33 → 45 % |
| P38 maximum rating, hot water | `0x24` | `7f` → `b2` | 50 → 70 % |
| P53 hot-water setback | `0x2b` | `0f` → `0d` | −15 → −13 K |
| P20 outside sensor correction | `0x2e` | `01` → `03` | +1 → +3 K |

**What backs each.** All eight places, masks and signs are those of the vendor table `0003362`
([catalogue](vendor-tool-window-catalogue.toml), window of board 362), which section 2 already
confirms on this automat for P31, P41, P51 and P52. P34 and P50 rest on whole answers beside the panel;
P20, P36, P37, P38 and P53 on the byte that followed the panel. **P32 is the weakest**: asked for the
byte, the reporter answered on 2026-12-24 ([comment](https://github.com/aghulas/ebusd-configuration/pull/4#issuecomment-8022029770)):
2 K → `0x02`, 3 K → `0x03`, 5 K → `0x05`, with two whole answers kept for `Fachmann1`
(`0d 00 23 02 ef 6e 82 54 54 54 43 1e 3c 62` at 2 K, `... 23 03 ef ...` at 3 K, byte 2 of the data
the only difference) and, for 5 K, 374 consistent readings from 8 to 12 November decoded as an
unsigned byte, no whole answer kept. The byte equals the panel value, inside the table's range of 1 to
7 K. The range of P53, −20 to −5 K, is the table's.

## 3c. Byte 2 of `05 07` (`PowerDemand.Ukn2`) on a boiler with a room unit and no manager (2026-12-24)

From [`aghulas/weishaupt-ebus#5`](https://github.com/aghulas/weishaupt-ebus/issues/5#issuecomment-8022561976),
decoded records of historical ebusd logs, just over 32 days, one WTC 15-A (03.06 / 03.01) with a
WCM-FB (software 96.34) as the only sender, no cascade manager, direction `30` → `f1`; 138 329
received `hc1 Set` updates, the old mapping read `03` as stop and `04` as start of the consumer. Nothing
was sent from here.

- Daily: 96 complete windows of `04` in 32 days (plus one running at the end of the log), three a day
  of 1 h, 2 h and 2 h, weekends too, the morning window one hour later at weekends; hot-water setpoint
  55 °C throughout.
- Weekly: on all four Fridays the setpoint rose to 60 °C at about 22:00 and byte 2 stayed `03` during
  the charge (310 updates); the first frame back at 40 °C switched to `04`, with 62 °C in the tank and
  the flame off in the last boiler status before. Each of these four windows held exactly nine `04`
  updates at 20 s: 179.77, 180.33, 179.82 and 180.29 s, so **3 minutes** here, against 10 minutes on
  the manager of the other installation.
- All 28 742 `04` updates fall in these two groups (28 706 scheduled, 36 after the weekly charge); the
  other 109 587 are `03`; a few gaps in the logs.

Reading: `03` / `04` is circulation request off / on, for the daily program and for the run after the
legionella charge, also from a room unit without a manager. No circulation pump is fitted there, so
the request pattern is established, not a relay. Not in the definition yet: the comment on
`Ukn2` in `wtc_inc.tsp` still says "whether 4 also comes with the daily circulation program is not
known" (answered: yes) and gives 600 s for the legionella run (3 min here).

## 4. What the definitions take (4.0.0-rc.3)

A file of its own, `08.w.ga306.SW0306` (circuit `ga306`), since ebusd selects a file by one
software number: loaded for the scan answer of `08` (software 0306), in place of the generic
`08..hc`, with each message addressed to `f6` (`@zz(0xf6)`), where the reads were answered; no
read of software 0306 at `08` is on record. A file keyed on `f6` itself was tried and dropped:
with any file named `f6.*` in the tree, ebusd 26.1 logs an error for every other `f6` participant
(`no file from kromschroeder with prefix f6 matches ID …`), five bench installations among them,
where it now finds no file without complaint. Read only. The three requests
are the reporter's, byte for byte: no request of another area, length or address was sent to
this software, and the reporter's warning on area 0 makes that matter.

| Message | Request | Field | Place | Codec | Basis |
|---|---|---|---|---|---|
| `InstallerParameters6` | `d3 b2 17` | `SupplyMaxTemp` (P31) | `0x17` | byte, °C | section 2, three reads |
| | | `SupplySwitchDiff` (P32) | `0x18` | byte, K | section 3b, panel values without bytes, table |
| | | `BurnerBlockingTime` (P34) | `0x19`, bits 0-3 | min, 0 = off | section 3b, two answers |
| | | `LoadMin` (P36) | `0x1c` | list `_ratingPercent` | section 3b, one byte, table |
| | | `LoadMaxHeating` (P37) | `0x1e` | list `_ratingPercent` | section 3b, one byte, table |
| | | `PumpRunOnHeating` (P41) | `0x1f`, bits 0-5 | min | section 2, one byte, table mask |
| | | `DHWSwitchDiff` (P51) | `0x22`, bits 0-3 | list `_dhwSwitchDiffGa` (raw 0 → −3 … 7 → −10 K) | section 2, one byte, table rule |
| `InstallerParameters7` | `e7 b2 23` | `DHWBoostTemp` (P50) | `0x23` | byte, K | section 3b, two answers |
| | | `LoadMaxDHW` (P38) | `0x24` | list `_ratingPercent` | section 3b, one byte, table |
| | | `DHWLoadTimeMax` (P52) | `0x27` | byte, min | section 2, two reads |
| | | `DHWSetbackReduction` (P53) | `0x2b` | K, the size of the negative panel value | section 3b, one byte, table |
| | | `OutsideTempCorrection` (P20) | `0x2e` | signed byte, K | section 3b, one byte, table |
| `Counters` | `68 b3 f0` | `BurnerStarts` (I40) | `0xf4`-`0xf5` | 2 bytes, big-endian | section 3, two reads |
| | | `BurnerHours` (I41) | `0xf6` | byte, h | section 3, two reads |

- **P51 on four bits.** The table masks three bits; the TypeSpec library has no three-bit field
  from bit 0, so the field takes four. Bit 3 was 0 in every read; a raw value of 8 or more, which
  the list does not name, would show as a number.
- **Added after 4.2.0**, by the reporter's own commits: P20, P32, P34, P36, P37, P38, P50 and P53
  (section 3b). Up to 4.2.0 `InstallerParameters6` held P31, P41 and P51 only, and
  `InstallerParameters7` P52 only: the new fields stand in memory order, so **the places of P41, P51 and
  P52 in the answer of ebusd move**. Their names do not.
- **Left out.** P43 at `0x21`: hidden on that panel. The status broadcast `50 0a` of this
  automat: no telegram of it is on record. The display slot reads (`50 03`) and the RAM
  hypotheses of `08.w.ga315`: software 03.15 only.
- **At `08`.** Whether a 03.06 automat answers these reads at `08` too, as a 03.15 does, is not
  on record; the file does not send them there.
- **Names.** `InstallerParameters6` and `InstallerParameters7`: the metadata gives a message
  name one meaning across the files of the WTC-A device, and `InstallerParameters` /
  `InstallerParameters2` read other parameters in `08.w.ga315`.
- **Labels.** P31, P41, P51 and P52 take the labels accepted for the same parameters of the
  other automat files. The I40 / I41 field labels, "since reset", and the labels of the
  `InstallerParameters6` and `Counters` entries were proposed on 2026-12-20 and wait for the
  owner's acceptance.

Fixtures: `evidence/fixtures.toml`, block `wtc15a-sw0306-third-party-reads` (eight reads).
Bench: profile `wtc15a-0306`.

## Equipment

Gas WTC 15-A, automat software 03.06, hardware 03.01, single boiler, a room unit 96.34, a WRSol
2.40 (software 2422) at `fc`. Not the test installation of this project.

## Date

Reads of 2026-12-20 (and a panel check of 2026-10-31 given as values only), posted the same day;
recorded 2026-12-20.

## Not verified

- No read of software 03.06 was made here; the bytes are the reporter's.
- The three-bit and six-bit masks of P51 and P41 against four bits.
- I41 above 255; the bytes around I40 / I41 in area 3.
- Whether a 03.06 automat answers the same memory reads at `08`.
