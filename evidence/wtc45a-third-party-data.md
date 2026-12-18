# Gas boiler WTC 45-A: passive capture and parameter memory from a public repository

## What

Third-party data, read here only: a passive bus capture and three memory dumps of one gas
condensing boiler WTC 45-A, automat software 12.00, published in a public repository under the
MIT licence. **Every telegram and byte below comes from that repository, from another
installation**: not from the test site of this project, not from the two WTC-GB nor from the
WTC-OB of the other records. Nothing was sent to any bus for this record.

Source: GitHub repository `jdanion/Weishaupt-WTC-ebusd-Home-Assistant`, branch `variante-gaz`,
commit `31315c8dec67ede745ed43a9bd081439e00cc810` (2026-10-23), a fork of
`B-o-r-i-s-M/Weishaupt-WTC-OB-ebusd-Home-Assistant`. Licence: MIT License, "Copyright (c) 2026
B-o-r-i-s-M"; the telegrams quoted here are copied under that licence and that notice. Files
used, kept unchanged outside the repository with their sha256:

| File | sha256 (first 16 hex digits) | Content |
|---|---|---|
| `testdaten/wtc45a-2026-10-22-0530-0830.log` | `651f3bd297e420cc` | 2 950 lines, one telegram each, 05:30 to 08:31 local time (UTC+2) |
| `testdaten/wtc45a-seite2-vorher.txt` | `6282a4383fe2b4c5` | `50 00` dump, EEPROM `0x00`–`0xff`, before the panel changes |
| `testdaten/wtc45a-seite2-nachher-P32-6-P34-15.txt` | `2b359b52523d854c` | the same after P32 3 → 6 and P34 5 → 15 |
| `testdaten/wtc45a-seite2-probe-P31-77-P37-99-P41-4-P42-51.txt` | `bc8bf977c336dc41` | the same after, in addition, P31 78 → 77, P37 100 → 99 %, P41 3 → 4, P42 50 → 51 |
| `docs/07-wtc-gas.md` | `2fd45f61976c81b3` | the author's reading of the data, bus participants, parameter table |
| `LICENSE` | `1ace5ee1b288b0ca` | the MIT notice |

The capture was taken on 2026-10-22, the dumps on 2026-10-23 (dates of the files). The three
dumps were taken in the order vorher → nachher → probe: the probe dump still carries P32 6 and
P34 15.

## The installation, from the capture

| Address | What the capture shows |
|---|---|
| `30` | master of the room unit WCM-FS: sends `05 07` to `f1` every 20 s, `07 00` to `fe` every minute, `50 14` to `50`, `07 04` to `f6` and `08` |
| `f1` / `f6` | boiler automat (heat generation manager when alone): broadcasts `50 0a` every 30 s; `f6` answers `07 04` with `0a 50 57 57 53 54 31 12 00 04 01` (`Kromschroeder`, `WWST1`, software `1200`, hardware `0401`) |
| `08` | boiler automat, slave: answers `07 04` with `0a 50 57 2d 00 2d 31 12 00 04 01` (`Kromschroeder`, `W-`, `1200`, `0401`) |
| `03` | no telegram of its own; ebusd counts it as the master of slave `08` (`03` + 5) |
| `07` | sends `09 02` with `99 01 02` to `f6` and to `50` every 20 s; never answered |
| `50` | never answers (no heating module, no system manager): each `50 14` and `09 02` to it is sent twice, about 100 ms apart |
| `35` | not seen: no `07 04` to it in these three hours |

Two lines of the log fail their CRC and are left out: 06:37:32 (`00 fe 50 0a …`, first byte
lost) and 06:44:39 (truncated; the complete telegram follows at 06:44:41); one line holds the
single byte `01` (06:40:08). The other 2 947 lines check.

## Replay through the definitions of release 2.5.1

The compiled CSV of `weishaupt-2.5.1` (release archive `weishaupt-ebusd-config-2.5.1.tar.gz`,
sha256 `47bf1771…2283796`, equal to `sha256sums-2.5.1.txt` of the release) was loaded into a
stock ebusd 26.1 (image `john30/ebusd:v26.1`, Docker, no bus) the way `scripts/fixtures.py`
replays fixtures: root files and lot files, `--scanconfig=off`, each distinct telegram
injected with `--inject=stop`. `15.w.ka` was left out (no system manager: here `f1` is the
boiler itself) and `08.w.ob.HW5103` too (one file per address).

| Telegram | Seen | Result with 2.5.1 |
|---|---|---|
| `f1 fe 50 0a` | 357 | `KaStatus` (broadcast), 131 distinct telegrams, all decoded |
| `30 fe 07 00` | 180 | `Datetime` (broadcast), all decoded: outside 9.0 °C, the date 22.10.2026, the time two minutes ahead of the capture's clock, seconds `ff` |
| `30 f1 05 07` | 574 | `PowerDemand` of `fs1`, 3 distinct telegrams, all decoded |
| `30 50 50 14` | 1 080 | `HcMode` of `em1`: **refused**, "argument value out of valid range" (below) |
| `07 f6 09 02`, `07 50 09 02` | 720 | not defined in the lot files: "unknown MS cmd" |
| `30 08 07 04`, `30 f6 07 04` | 36 | scan answers, stored as identification |

**What a scan loads on this installation.** The replay above loads every file. ebusd with
`--scanconfig`, fed with the two identification answers, loads for `08` (`W-`, `1200`,
`0401`) the upstream file `kromschroeder/08..hc.csv`, not `08.w.bc1.SW1104` (software 1104
only) nor `08.w.ob.HW5103` (hardware 5103 only), and finds no file for `f6`. `08..hc.csv` is
upstream's controller file: its reads are `50 22` registers without the Weishaupt check byte,
the service the source says this boiler does not answer. `em1` needs an answer at `50`, which
never comes; whether `fs1` loads depends on the answer of `35`, not in the capture. So on this
installation only the broadcast files are certain to be loaded: `KaStatus` and `Datetime`
decode there; `PowerDemand` decodes when `35.w.fs1` is loaded.

### Status broadcast `50 0a` (`KaStatus`)

Data bytes after the length byte `0d`, decoded by ebusd with 2.5.1 (times of the capture):

| Time | `f1 fe 50 0a` data | Phase | Byte 2 | Byte 3 | Load | Flow | Outside, weighted | Setpoint |
|---|---|---|---|---|---|---|---|---|
| 05:30:29 | `01 06 7f 42 1a 4c ff ff 00 09 de 0a 1f` | 6 BurnerInOperation | flame, gas valves 1 and 2, pump on | `42` | 26 | 38.0 | 9.000, 10.867 | 31 |
| 05:30:59 | `01 00 47 02 1d 48 ff ff 00 09 de 0a 1f` | 0 BurnerOff | pump on | `02` | 29 | 36.0 | 9.000, 10.867 | 31 |
| 05:53:32 | `01 06 7f 42 48 40 ff ff 00 09 d8 0a 23` | 6 BurnerInOperation | flame, gas valves 1 and 2, pump on | `42` | 72 | 32.0 | 9.000, 10.844 | 35 |
| 07:47:18 | `01 08 47 02 1a 54 ff ff 00 09 bd 0a 23` | 8 PostPurge | pump on | `02` | 26 | 42.0 | 9.000, 10.738 | 35 |
| 07:47:48 | `01 00 47 02 00 4e ff ff 00 09 bd 0a 23` | 0 BurnerOff | pump on | `02` | 0 | 39.0 | 9.000, 10.738 | 35 |
| 08:03:20 | `01 00 47 02 00 48 ff ff 00 0a b9 0a 23` | 0 BurnerOff | pump on | `02` | 0 | 36.0 | 10.000, 10.723 | 35 |

In all 357 telegrams: byte 0 `01`; flue gas `ff` and hot water `ff` (decoded `-`: no sensor,
no tank at the boiler); byte 2 `7f` in phase 6 and `47` otherwise (the three low bits always
set, error bit never); byte 3 `42` in phase 6 and `02` otherwise. Phases seen: 0 (172), 6 (184),
8 (1, the first broadcast after a burner run). The broadcast comes every 30 s, so the start
phases are missed in these three hours.

What the source supports, against the decoded values:

- **Flow temperature** (byte 5, half degrees): 32.0 to 42.0 °C. The source compares it over
  four days with a pipe sensor clamped on the flow: correlation 0.97, the broadcast about 1.5 K
  higher. That comparison is the author's; the sensor data are not in the repository.
- **Setpoint** (byte 12): 31, then 35 from 05:53, equal to the whole degrees of `PowerDemand`
  (31.69, then 35.81) and of the setpoint the WCM-FS sends in `50 14` (31.0, 35.0); the source
  reads the same value at the room unit (register 2, 32.2 °C at another time).
- **Outside temperature** (bytes 8–9, `D2B`): 9.000, 10.000 once, equal to `07 00` (9.0); the
  source decodes byte 9 alone as whole degrees, which gives the same value since byte 8 is
  `00`. Weighted value (bytes 10–11): 10.72 to 10.87, the source's "trend".
- **Load** (byte 4): 25 to 34 % in operation (26 % in 125 of 184 telegrams); the first
  telegram after each start reads 72, 73, 45 and 58 %, falling from the ignition load. The source names 26 % the minimum and 73 % the ignition
  load A8, which it reads on the panel (factory value 73 %).
- **Burner runs**: five in the window, the first already running at 05:30:29; four starts at
  05:53:32, 06:44:41, 07:27:15 and 08:08:21, stops at 06:23:36, 07:06:12, 07:47:18 and 08:28:54
  (runs of 20 to 30 min, pauses of about 21 min). The source counts "5 burner starts" for this
  file.
- **Pump** (byte 2, bit `40`): on in every telegram. The source states that the pump runs
  continuously with an outside sensor, at P42 when the burner is off.

What differs from the WTC-GB and the WTC-OB:

- **Byte 3.** Bit `02` (`burnerstatus`, 3.0.0 `powerrequesttaken`) is set in all 357
  telegrams; bit `40` (`circpump`) is set exactly in phase 6, while the pump bit of byte 2 is on
  throughout, so on this boiler bit `40` is not a circulation pump. The source calls bit `02`
  "winter" and bit `40` "heat demand (observed)", bit `80` "diverter valve hot water"
  (never set here). On a WTC-GB under a system manager both `02` and `20` follow the manager's
  demand (`boiler-status-demand-bits.md`), and byte 3 reads `62` while firing; bit `20` is never
  set here. A WTC 25-A shows the same `02` always and `40` with the burner
  (`second-installation-ebus2mqtt.md`, section 3).
- **Byte 2.** `7f` firing, as on the WTC-GB; on the WTC-OB the low bits are `00` and byte 2 reads
  `00` with the burner off (`wtc-ob-third-party-reads.md`).
- **Phase list.** Only 0, 6 and 8 here. The source reports 2 to 5, 6, 8 and 12 to 14 over four
  days, and names 8 "gas valve check V2" where the definition says `PostPurge`; here phase 8
  appears once, after the flame and both valves went off, 30 s before phase 0. Phases 12 to 14
  are outside the value list (ebusd prints the number).
- **Sender.** `f1` is the boiler (single boiler, `f6` answers with the automat's own software),
  as on the WTC 25-A and the WTC-OB; under a system manager the same telegram carries the
  manager's state (`broadcast-kastatus.md`).

### Heat demand `05 07` (`PowerDemand`)

| First seen | `30 f1 05 07` data | Times | Decoded |
|---|---|---|---|
| 05:30:18 | `bb ff fb 01 00 80 ff ff ff` | 72 | status 187, heat demand 31.69 °C, modulation `-`, hot-water setpoint `-` |
| 05:53:18 | `bb ff 3d 02 00 80 ff ff ff` | 501 | status 187, heat demand 35.81 °C |
| 08:03:38 | `bb ff 32 02 00 80 ff ff ff` | 1 | status 187, heat demand 35.12 °C |

Status `bb` (heating released) throughout, the same nine-byte layout and filler bytes as the
room units of the test site and of the WTC 25-A. The source quotes the setpoint the same way
(32.19 °C in its example) and saw it fall at once after a write of the normal room
temperature.

### Room-unit exchange `50 14` (`HcMode` of `em1`)

| First seen | `30 50 50 14` data | Times |
|---|---|---|
| 05:30:00 | `03 00 1f b3 9c 00 ff` | 144 |
| 05:53:20 | `03 00 23 cd 9c 00 ff` | 934 |
| 08:03:39 | `03 00 23 1a 9c 00 ff` | 2 |

The seven bytes have the layout of the master part of `HcMode`: bits `03` (heating on), the
requested flow setpoint `00 1f` / `00 23` (31.0 / 35.0 °C, the setpoint of `05 07` and of the
broadcast), the room temperature, a bit byte `00`, a last byte `ff`. Two separate facts:

1. **ebusd refuses the telegram because of the room temperature.** `b3 9c`, `cd 9c`, `1a 9c`
   are −99.30, −99.20, −99.90 °C as `D2B`, below the range −50 to 127 of the field. Injected
   with an invented in-range room temperature and no answer, the refusal becomes "invalid
   position"; with the real bytes and an invented answer it stays "argument value out of valid
   range" (two diagnostic runs, no fixture). A room unit without a room temperature of its own
   to send seems to send about −100, as the heating modules send `00 9c` (−100.0) for a missing
   outside sensor (`em-hcmode.md`).
2. **`50` never answers.** Each telegram is repeated once after about 100 ms and then dropped.
   On the test site `50` is the system manager's own circuit and answers nine bytes; the
   source reports the same unanswered `50 14` on its WTC-OB.

### `09 02` from `07`

`07 f6 09 02 03 99 01 02` and `07 50 09 02 03 99 01 02` every 20 s, never answered: with the
upstream layout of `memory.csv` (`Eeprom`), two bytes from address `0x0199`, the register that
holds the automat software on the WTC-GB (`SoftwareVersionCPU`). Who `07` is, the capture does
not say.

## The claim "`08` does not answer `50 22`"

The source states 176 `50 22` requests to `08` without an acknowledgement, while `08` answered
`07 04`, and reads the boiler with `50 00` instead (answered, from `ff`). **The capture holds
no `50 22` telegram at all**, from any master: it neither confirms nor refutes the claim. What it
shows: `08` acknowledges and answers the eighteen `07 04` requests from `30`. The source's
`50 22` requests were sent from `ff`, with the check byte of the routine of
`docs/ebus-protocol.md` (all IDs in its files are correct, below). Not tried here (rule 7).

## Check bytes of the request IDs

Recomputed here with the routine of `docs/ebus-protocol.md` (`scripts/register-survey.py`,
`crc`) over the bytes that follow the check byte:

| IDs | Where in the source | Correct |
|---|---|---|
| 35 `50 22` and 422 `50 23` | `ebusd/weishaupt-wtc.csv` (oil variant) | 457 of 457 |
| 9 `50 22`, 422 `50 23`, 2 `50 00` | `ebusd/weishaupt-wtc-gas.csv` | 433 of 433 |
| `c1 62 3d`, `67 b2 a3`, `bc 11 62 01 65 11 70 01 74`, `ef 92 17` | `50 00` IDs in `docs/07-wtc-gas.md` and the generator | 4 of 4 |

The request IDs of the 32 eight-byte reads behind each dump are not published. With the same
scheme (`72` = eight bytes of EEPROM) they would be `4c 72 00`, `44 72 08` … `b4 72 f8`. The
sample answer the source quotes for `c1 62 3d` (seven bytes from `0x3d`),
`00 3c 1e 14 32 13 0f 18`, equals the dump bytes `0x3d`–`0x43` after the status byte.

## Memory dumps: EEPROM `0x10` to `0x47`

Rows of eight bytes, the status byte `0` of each answer left out. Only the rows that hold the
changed parameters and the check byte; the rows `0x00`–`0x0f` and `0x48`–`0xff` are equal in
the three dumps except `0xeb` and `0xf0`.

| Row | vorher | nachher (P32 6, P34 15) | probe (also P31 77, P37 99 %, P41 4, P42 51) |
|---|---|---|---|
| `0x10` | `70 48 5e 44 f4 00 ff 4e` | `70 48 5e 44 f4 00 ff 4e` | `70 48 5e 44 f4 00 ff 4d` |
| `0x18` | `03 e5 82 83 44 44 ff 03` | `06 ef 82 83 44 44 ff 03` | `06 ef 82 83 44 44 fc 04` |
| `0x20` | `32 5a 60 14 ff fd 00 1e` | `32 5a 60 14 ff fd 00 1e` | `33 5a 60 14 ff fd 00 1e` |
| `0x28` | `37 04 44 0f 1c 19 00 ba` | same | same |
| `0x30` | `20 29 81 3c 1e 78 ba 08` | same | same |
| `0x38` | `2d d0 e5 44 c8 3c 1e 14` | `2d d0 e5 44 c8 3c 1e 14` | `2d d0 e5 44 2d 3c 1e 14` |
| `0x40` | `32 13 0f 18 31 4f 4f b0` | same | same |
| `0xe8` | `00 00 00 9a a7 00 c9 29` | `00 00 00 9b a7 00 c9 29` | `00 00 00 9b a7 00 c9 29` |
| `0xf0` | `67 a5 00 ff ff ff ff ff` | `67 a5 00 ff ff ff ff ff` | `68 a5 00 ff ff ff ff ff` |

**Which byte follows which change** (each parameter one step, as the source reports from the
panel):

| Address | Change | Bytes | Reading |
|---|---|---|---|
| `0x17` | P31 maximum flow temperature 78 → 77 | `4e` → `4d` | °C |
| `0x18` | P32 switching difference 3 → 6 | `03` → `06` | K |
| `0x19` | P34 burner cycle block 5 → 15 | `e5` → `ef` | minutes in the low nibble; the high nibble `e` unchanged |
| `0x1e` | P37 maximum load, heating, 100 → 99 % | `ff` → `fc` | 255 = 100 % (252 = 98.8 %) |
| `0x1f` | P41 pump run-on 3 → 4 | `03` → `04` | minutes |
| `0x20` | P42 minimum pump rating 50 → 51 % | `32` → `33` | % |
| `0x3c` | with the probe only | `c8` → `2d` | check byte, below |
| `0xeb` | with P32 / P34 | `9a` → `9b` | +1; meaning open |
| `0xf0` | with the probe | `67` → `68` | +1 for four changed parameters; meaning open |

**Check byte `0x3c`.** The rule of the WTC-GB parameter block
(`bc-parameter-block-check-byte.md`: per byte shift left by one bit, XOR `0x21` on overflow,
XOR the byte; stored value `ff` minus the result), applied to the 37 bytes `0x17`–`0x3b`, gives
the byte at `0x3c` in all three dumps: `c8`, `c8`, `2d`. It also explains why `0x3c` did not
move with P32 and P34: the rule is linear, and the change of `0x18` (XOR `05`), shifted once more
than that of `0x19`, equals it (XOR `0a`), so the two cancel; a sum would have changed. The
block starts at P31, as the WTC-GB block starts at P31 (`0x1b`). This rule and range were
found by trying the known rule, a sum, an XOR and their complements over every range ending
below `0x3c`; with two independent values (`c8`, `2d`) the fit is strong but rests on three
dumps of one boiler.

**Which known layout fits software 12.00.**

- **WTC-GB, 11.04** (`bc-installer-parameters.md`): P31 at `0x1b`, P37 in % at `0x2f`, P41 at
  `0x38`. Here `0x1b` reads `83` and P31 is at `0x17`, P37 is a 0–255 scale at `0x1e`, P41 at
  `0x1f`. Does not fit.
- **WTC-OB `WH04370`, 05.20** (`wtc-ob-third-party-reads.md`): P30 / P31 / P32 at `0x56`–`0x58`.
  Here those bytes are `d1 85 c9`. Does not fit.
- **WTC 25-A, 03.15** (`second-installation-ebus2mqtt.md`, section 7): twelve bytes published,
  `0x1b`–`0x26` = `82 51 51 99 83 3c 46 60 14 ff 04 00`, with P42 at `0x20` (60 %) and P43 at
  `0x21` (70 %). Here `0x20` is P42 too (the panel change above), `0x22`–`0x24` read the same
  `60 14 ff`, `0x26` the same `00`, and `0x21` reads `5a` (90 %), where the 25-A has its P43.
  The other bytes differ (`0x1b`–`0x1f`: `83 44 44 ff 03` here). **This is the only known
  layout consistent with 12.00, and only on those bytes**; the parameter numbers of both are
  those of the WTC 15/25-A family (P42 / P43 pump ratings).

Candidates the data suggest but do not establish: `0x1c` / `0x1d` = `44` (68 / 255 = 26.7 %),
P36 minimum load by the source's guess, and 26 % is the load the broadcast shows on minimum
fire; `ba` (186 / 255 = 72.9 %) at `0x2f` and `0x36`, near the ignition load A8 of 73 % the
broadcast shows at a start; `0x21` = P43 by the 25-A.

## Proposals for the owner (nothing defined by this record)

Ranked by the evidence each would rest on.

1. **A boiler file for automat software 12.00** (`08.w.<circuit>.SW1200`, WTC 15/25/32/45-A):
   one `50 00` read of EEPROM `0x17`–`0x20` (ten bytes, ID `ef 92 17`, check byte correct) with
   P31, P32, P34 (low nibble), P37 (0–255 scale), P41 and P42, read only. Rests on the three
   dumps and the panel changes of the source, and on the check byte at `0x3c` covering the
   block. Also: the file would keep ebusd from loading upstream's `08..hc.csv` (Wolf `50 22`
   reads without check byte) for this boiler. Missing before it can be written: a request and
   answer of the exact ID published by the source (only `c1 62 3d` is shown), the scale of P37
   on the panel at another value, and a second WTC-A with software 12.00 or a confirmation that
   the 03.15 file of the WTC 25-A would differ.
2. **Names of byte 3 and of phase 8 for a single gas boiler**: a `Status` of that file taking
   the `f1` broadcast where it is loaded, as `ob/Status` does on the WTC-OB in 3.0.0, with byte 3
   bit `40` as a heat demand (not a circulation pump) and bit `02` as the source's "winter" or
   a release, and the phases 12 to 14 the source saw. Rests on this capture (357 telegrams), the
   WTC 25-A capture and the source's four days; the meaning of `02` and of phases 8 and 12 to 14
   needs the manual of the WTC-A or the vendor tool.
3. **`HcMode` room temperature below −50**: widen the range of the master field `roomtemp` of
   `em1`–`em3` as was done for `outsidetemp` in 0.5.0, so that the telegram of a room unit that
   sends about −100 decodes. Rests on 1 080 telegrams of this capture, but `em1` is never loaded
   on this installation (no answer at `50`), so it matters only where a module answers. Low
   priority.
4. **`Datetime`, `PowerDemand`, `KaStatus`**: nothing to change; they decode to values the
   source confirms.

## How it was established

Read only, on 2026-12-15: the repository cloned at the commit above into a folder outside the
workbench (not versioned), its files kept unchanged with their sha256; no code of it was run.
The log was parsed here (unescaping, CRC), its distinct telegrams injected into the stock ebusd
26.1 image with the release 2.5.1 files, once with `--scanconfig=off` (all files) and once with
`--scanconfig` (the scan answers only, to see which files load). The dumps were compared byte by
byte, and the check-byte rule of the WTC-GB tried against them offline. Nothing was sent to a
bus; no definition was changed.

## Equipment

- Third party: one gas condensing boiler WTC 45-A, automat `08` scan `W-` software `1200`
  hardware `0401`, `f6` scan `WWST1` `1200` `0401`; one room unit WCM-FS (master `30`), no
  WCM-COM, no system manager, no heating module, no hot-water tank at the boiler; outside
  sensor fitted; an eBUS adapter listening only for the capture. The source's ebusd wrote once to
  the room unit from `ff` and read the boiler from `ff`, on other days.
- Compared with: two WTC-GB 250 automats (`W`, `1104`, `0501`) under a WCM-KA system manager
  (this project's test site), the WTC-OB 35-B of `wtc-ob-third-party-reads.md` (`0520`,
  `5103`) and the WTC 25-A of `second-installation-ebus2mqtt.md` (`0315`, `0301`).

## Date

Capture 2026-10-22, 05:30 to 08:31 (UTC+2); dumps 2026-10-23; repository commit 2026-10-23;
read here 2026-12-15.

## Not verified

- The panel values of the source (P31 78, P32 3, P34 5, P37 100 %, P41 3, P42 50, A8 73 %, the
  restored values after the probe): taken from the source's text, not seen.
- The check byte `0x3c` over `0x17`–`0x3b`: three dumps of one boiler, found by search.
- `0xeb` and `0xf0` (each +1 with one group of changes): counters or check bytes of other
  ranges, not separated; the dump after the probe values were restored is not published.
- The meaning of byte 3 bits `02` and `40`, phases 8 and 12 to 14, and of the three low bits of
  byte 2 on this boiler.
- Whether `08` answers `50 22` from ebusd's own address or with other registers: the source's
  claim only (from `ff`); no `50 22` in the capture.
- Who `07` is, and what `09 02` reads at `0x0199` on this automat.
- The room temperature about −100 in `50 14`: whether the WCM-FS sends it for "no room sensor"
  or for room influence off.

## What 3.0.2 takes from the proposals (2026-12-16, prepared, not released)

Only what is compatible in 3.x: comments and metadata, no name, type, value list or file. All of
it rests on third-party data except the phase list of the WTC 15-A to 32-A, which is the
vendor's manual (83053005 p. 41, [broadcast-kastatus.md](broadcast-kastatus.md)).

| Proposal | In 3.0.2 | Left |
|---|---|---|
| 1. `08.w.<circuit>.SW1200` | nothing: a new file, proposed for a 3.1 in `docs/plan.md` | as listed in proposal 1 |
| 2. byte 3 and phase 8 | comments of the boiler status `Status` (`KaStatus`, and `ka/Boiler1Status`, `ka/Boiler2Status` under a manager; fork `next-300` `e3ee4bb`): `OperatingPhase` says that on a WTC-A boiler (WTC 15-A to 32-A, vendor manual) 7 and 8 are the checks of gas valves V1 and V2 and 9 the post-purge; `CircPump` says that on a WTC-GB it equals `Pump` and on a single gas boiler WTC 25-A or 45-A it is on while the burner fires, not a circulation pump; a `//` comment says that `PowerRequestTaken` is on in every telegram there | the names `PostPurge`, `GasValveCheck`, `ForcedVenting`, `CircPump`, `PowerRequestTaken` and their labels (the WTC-GB's); phases 12 to 14 (no name in any source, and the byte carries fault numbers from 11); the "winter" reading of bit `02`; a `Status` of the WTC-A's own (with proposal 1) |
| 3. `HcMode` `roomtemp` | in 3.0.1 (range); in 3.0.2 the metadata says that a reading below -50 is none sent (`absent_below`, [em-hcmode.md](em-hcmode.md)) | — |

What a label change would need: a name for bit `40` that holds on both series (it equals `Pump` on
the WTC-GB and follows the burner on the WTC-A), and the WTC-A manual's own terms for phases 7 to
9 in German and Dutch. Owner's decision.

## What 3.1 takes from proposals 1 and 2 (2026-12-16, prepared, not released)

A new read-only file `08.w.ga12.SW1200` on the configuration fork (branch `defs31-automats`),
loaded by a scan answer `W` with software `1200` in place of upstream's `08..hc` (checked
offline: [wtc25a-sw0315-third-party-reads.md](wtc25a-sw0315-third-party-reads.md), section 7).

| Message | What backs it | Left out, open |
|---|---|---|
| `Status` (passive, `50 0a` from `f1`, model `GasAStatus` shared with `08.w.ga315.SW0315`) | the 357 broadcasts above; phase names from the manual of the WTC 15-A to 32-A (83053005, p. 41: 7 and 8 the checks of gas valves V1 and V2, 9 the post-purge); `BurnerRunning` (byte 3, bit `40`) on in exactly the 184 telegrams with phase 6 | byte 3 bit `02` (clear on a third installation: [wtc25a-third-party-reads.md](wtc25a-third-party-reads.md)), phases 12 to 14, byte 6 (unchanged from `Status`, `ff` here) |
| `InstallerParameters` (`50 00`, `ef 92 17`, the ten bytes `0x17`–`0x20`) | P31 (`0x17`, °C), P32 (`0x18`, K), P41 (`0x1f`, six low bits, minutes; the vendor table of software 03.15 keeps P40 and P21 in the two high bits), P42 (`0x20`, %): each changed by one step with one panel change between two dumps | P34 (`0x19`, low four bits: ebusd types carry no four-bit field), P37 (`0x1e`, `ff` → `fc` for 100 → 99 %: the scale needs a second value), every byte no change moved |

The read ID `ef 92 17` is the one of proposal 1 above, the ID the owner of the 45-A was asked
to read with its panel values (2026-12-16); its check byte is correct by the routine of
`docs/ebus-protocol.md`, and the same shape (code `b2`, twelve bytes from `0x17`) is answered by
a WTC 15-A with software 03.06
([third-party-forum-and-repositories.md](third-party-forum-and-repositories.md), section 5).
**No request of that ID, nor of any ten-byte read, to a 12.00 automat has been seen**: the dumps were read eight bytes
at a time, with IDs the source does not publish, and the only 12.00 request it shows is
`c1 62 3d` (seven bytes from `0x3d`). So the message has no fixture: the dump rows are the bytes,
not a telegram of this request. Still open from proposal 1: a request and answer of this ID on a
12.00 automat, the scale of P37, and a second automat 12.00.

## Addition of 2026-12-18 — `50 14` read one byte off

The master part of `50 14` is laid out as in [hcmode-layout.md](hcmode-layout.md): `03 00 1f b3 9c
00 ff` is a setpoint of 31.70 and a room temperature of -100, `03 00 23 cd 9c 00 ff` 35.80 and -100,
next to the `05 07` demand of 31.69 and 35.81 of the same capture. The "31.0, 35.0" and the room
temperatures of about -99 above come from the former layout. The telegram is still refused, as an
unanswered exchange ("invalid position"), not for its range.

## What the release after 3.6.0 takes from the vendor table (2026-12-18, prepared, not released)

The vendor tool's table for software 1200, `0012366`
([vendor-tool-against-new-data.md](vendor-tool-against-new-data.md), section 7), places each
parameter that moved in the dumps above at the byte that moved, under its mask, and its check
byte at `0x3c`. On the owner's request (2026-12-18) a second read-only message of
`08.w.ga12.SW1200` takes three more parameters from it, read from the "vorher" dump:

| Message | Request | Field | EEPROM | Dump | Backed by |
|---|---|---|---|---|---|
| `InstallerParameters2` | `50 00`, `dd b2 19` (twelve bytes `0x19`–`0x24`; check byte by `docs/ebus-protocol.md`, section 3) | `BurnerBlockingTime` (P34, minutes) | `0x19` & `0f` | `e5` → 5; `ef` → 15 after the change | the panel change 5 → 15 (section "Memory dumps"), and the table |
| | | `GasType` (P11; list index = raw − 1: liquefied gas, natural gas, natural gas with flue-gas damper) | `0x19` & `30` | `e5` → 2, natural gas | **the vendor table only**: one unchanged value, not compared with the panel |
| | | `PumpLoadMax` (P43, %) | `0x21` | `5a` → 90 % | **the vendor table only**: one unchanged value, not compared with the panel |

Not in this message:

- **P36 (`0x1c`), P37 (`0x1e`), P38 (`0x24`).** The table's scale is 0.390625 per step plus 0.39
  (P37 moved `ff` → `fc` with 100 → 99 %: 255 → 100.0, 252 → 98.8, shown 99). ebusd takes integer
  divisors only, so a field would show the raw byte (252) where the panel shows the percentage;
  a scale attribute in the metadata would be a topic of its own. On the owner's decision
  (2026-12-18) they are read in a message of their own, `ga12/InstallerParameters3`, with a text
  value list (whole panel percents where the scale reaches them), so that the fields of
  `InstallerParameters2` never move (P36 and P37 lie before P43 in this read); that message has
  its own record. Offsets from the vendor table: P36 at `0x1c` (whole byte; `44` in the dump,
  about 27 %), P37 at `0x1e` (whole byte; `ff` → `fc` with 100 → 99 %), P38 at `0x24` (whole byte;
  `ff`).
- Bits 6 and 7 of `0x19` (`e`, unchanged), which the table does not name for P11 or P34.

P34 and P11 share one byte. The fields use the bit ranges `BI0:4` and `BI4:2`, new in the
library build `v0.31.0-weishaupt.3` of the `ebus-typespec` fork (the earlier builds offered only
`BI0:6`, `BI0:7` and single bits, which is why 3.1 left `0x19` out). `InstallerParameters` keeps
its fields: clients read its values by position.

No fixture: the dumps are rows of eight-byte reads, not a telegram of `dd b2 19`, and no request
of this shape to a 12.00 automat has been seen (as for `ef 92 17` above; the shape `b2` is
answered by automats 03.06 and 03.15).

