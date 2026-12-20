# Third-party data: the FHEM forum thread and three public repositories

## What

A read-only collection, made offline on 2026-12-15, of the Weishaupt eBUS data published in
one forum thread and three public repositories, checked against release `weishaupt-2.5.1`:
every scan answer and software version they show, every check byte of a `50 00` / `50 22`
request they quote (with the routine of `scripts/register-survey.py`), and every complete
telegram they quote, decoded by stock ebusd 26.1 loaded with the release CSV. It ends with
proposals for the owner.

**This is third-party data, not a bus read of this project.** By rule 3 of `AGENTS.md` it can
confirm or question a definition; it adds none. The forum posts and one repository carry no
licence, the two others are GPL-3.0: all are used here as hypotheses and as evidence of facts,
with citations and short quotes only. No table, code or fixture is taken from them. Nothing was
sent on any bus, no code of the sources was run, nobody was contacted, and no page needed a
login. People are named only by their public forum or GitHub handle.

## Sources and licences

| Source | Read | Licence | Holds |
|---|---|---|---|
| FHEM forum, thread "Weishaupt WTC am eBus mit ebusd", [topic 61017](https://forum.fhem.de/index.php/topic,61017.0.html) | all 14 public pages, 196 posts from 2016-11-19 to 2026-11-24 | none stated (forum posts) | scan answers of about 20 installations, raw and decoded telegrams, the first description of the check byte |
| [felixoswald/weishaupt-ebus-reader](https://github.com/felixoswald/weishaupt-ebus-reader) | `readme.md`, `heizung.py` (last push 2022-03-11) | none (no licence file; GitHub reports none) | 36 `50 22` requests, without answers, for a WTC-OB with WCM-EM2, WCM-EM3, WCM-SOL and WCM-COM |
| [J0EK3R/ebusd-configuration-weishaupt](https://github.com/J0EK3R/ebusd-configuration-weishaupt) | every CSV and include (last push 2023-04-05), issue [#6](https://github.com/J0EK3R/ebusd-configuration-weishaupt/issues/6) and its comments | GPL-3.0 | the 2016–2018 ebusd files of the thread; issue #6 has two scan outputs of WTC-OB boilers |
| [DanielKnoop/ebusd-configuration-weishaupt](https://github.com/DanielKnoop/ebusd-configuration-weishaupt) | `README.md`, `docs/wtc.md`, `docs/forks.md`, `weishaupt/sc.fachmann.inc`, `weishaupt/sc.zaehler.inc`, `tem/fc.wrsol.csv` (pushed 2026-11-15) | GPL-3.0 (a fork of the previous one, 5 commits ahead, 0 behind) | WTC 15-A memory layout and counters, WRSol reads, safety notes, tested with ebusd 26.1 |

Forum posts are cited as `msg<number>` and link to
`https://forum.fhem.de/index.php/topic,61017.msg<number>.html`. Five posts are by guest
accounts, whose name the forum shows without a profile link: msg565978, msg566995 and msg567686
by misc2000, msg749385 and msg750182 by Spassat35i.

## 1. Equipment and scan answers

Every scan answer the sources show, as `ID;SW;HW` after the manufacturer (Kromschröder unless
marked). Equipment is what the poster says; "–" where nothing is said.

| Address | Answer | Equipment stated | Source |
|---|---|---|---|
| `08` | `W ;0216;0101` | WTC 15-A, WCM-EM, two room units (J0EK3R); WTC 25-A, two WCM-EM, WRSol 2.1 (misc2000) | msg803760 (raw answer, 2018-05-19), msg565978 (2017-01-21) |
| `08` | `W ;1200;0302` | WTC 25-A, board replaced (timo74); WRSol 2.1 (Spassat35i); WTC 15-A, WCM-EM 2.1, WCM-FS 2.0 (carlos); WTC 15-A of 2014 (rob); WTC 25-A W-PEA (rubinho); WTC 15-A K-PEA (coisarica) | msg565448, msg749385, msg801870, msg1185639, msg1325620, msg1369309 |
| `08` | `W ;0306;0301` | WTC 15-A (mwolle) | msg1214493 (2022-03-21) |
| `08` | `W ;0315;0301` | WTC 15 with room unit (mb201); WTC 25-A with WCM-FS (lunzet) | msg1296172 (raw answer `0a 50 57 0f 00 0f b1 03 15 03 01`), msg1372220 |
| `08` | `W ;0510;5101` | WCM-COM, oil consumption and solar wanted (Tiff1112) | msg1323246, msg1330261 |
| `08` | `W ;0520;5103` | WTC-OB 18-B H-O (EOSSCHFRE; first reported as "WTC-OB 14") | issue #6, 2026-08-19 |
| `f6` | `WWST?;0140;0101` | WTC 15 (ulibeyer) | msg528841 (2016-11-26) |
| `f6` | `WWST?;0216;0101` | as `08` `0216` (J0EK3R); on misc2000's bus the scan of `f6` failed with a range error | msg529439, msg565978 |
| `f6` | `WWST?;1200;0302` | as `08` `1200` (timo74, Spassat35i, carlos, rob, coisarica) | msg565448, msg749385, msg801870, msg1185639, msg1369309 |
| `f6` | `WWST1;1200;0302` | WTC 25-A W-PEA (rubinho) | msg1325620 |
| `f6` | `WWST?;0306;0301` | WTC 15 with WCM-FB (Trony); mwolle; WTC 15-A W with a room unit SW 9634 and a WRSol (DanielKnoop, given as software and hardware at `f1` / `f6`) | msg1185729, msg1214493, README |
| `f6` | `WWST?;0315;0301` | mb201 | msg1296172 (raw `0a 50 57 57 53 54 b1 03 15 03 01`) |
| `f6` | `WWST?;0410;5000` | WTC-OW 15-A, WCM-FS 2.0 (benoti) | msg1329664 (raw `0a 50 57 57 53 54 b1 04 10 50 00`) |
| `f6` | `WWST?;0405;5103` | WTC-OB 20-A W-PEA, WRSol (dnai92) | issue #6, 2026-03-06 |
| `f6` | `WWST?;0520;5103` | WTC-OB 18-B H-O (EOSSCHFRE; first reported as "WTC-OB 14") | issue #6 (raw `0a 50 57 57 53 54 a1 05 20 51 03`) |
| `f6` | `W ;4241;5100` | Tiff1112 | msg1330261 |
| `15` | `W ;4241;5100` | Tiff1112 (a manager at `10` / `15`: the boiler sends it its status `03` → `10`) | msg1330261 |
| `15` | TEM `WRSOL;0201;6521` | WRSol 2.1 (Spassat35i) | msg749385, quoted in msg1321480 |
| `15` | TEM `17929;2522;1112` | WRSol (taschenorakel) | msg1321480 (2024-10-01) |
| `fc` | TEM, SW `2422` | WRSol at `f7` / `fc` (DanielKnoop) | README, `docs/forks.md` |
| `35` | `;2621;0000` (empty ID) | WTC 15 (ulibeyer) | msg528841 |
| `35`, `75` | `;2633;0000` | two room units (J0EK3R) | msg529439, msg537788 |
| `35`, `75` | `W ;2634;0000` | misc2000 | msg565978, msg566995 |
| `35`, `75` | `W ;2635;0000` | J0EK3R in 2018; mwolle (`35`) | msg803760, msg1214493 |
| `35` | `W ;2724;-` | WCM-FS 2.0 (carlos) | msg801870 |
| `35` / `75` | `W ;2726;-` | rob (`35`), benoti (`35`, raw `0a 50 57 02 00 08 00 27 26 ff ff`), Spassat35i (`75`), coisarica (`75`) | msg1166463, msg1329664, msg749385, msg1369309 |
| `35` | `W ;2730;-` | Tiff1112 | msg1330261 |
| `35` | `W ;9634;-` | dnai92 (raw `0a 50 57 02 00 08 00 96 34 ff ff`); a "WCM-FB" in DanielKnoop's README | issue #6, README |
| `51` | `;3233;0001` | WCM-EM (J0EK3R) | msg576788 |
| `51`, `52`, `f5` | `W ;3234;0001` | two WCM-EM (misc2000) | msg565978, msg566995 |
| `51` | `W ;7203;-` | Spassat35i; EOSSCHFRE (raw `0a 50 57 03 00 08 00 72 03 ff ff`) | msg749385, issue #6 |
| `51` | `W ;2305;-` | coisarica | msg1369309 |
| `75` | `W ;7203;-` | WCM-EM 2.1 and WCM-FS 2.0, no `51` in the list (carlos); Tiff1112; EOSSCHFRE in August 2026 (with `51` too; their installation report of 2026-12-18 has `75` answering `W ;2730;-`, see below) | msg801870, msg1330261, issue #6 |
| `35`, `75` | `W ;2730;-` (raw `0a 50 57 02 00 18 00 27 30 ff ff` at both) | EOSSCHFRE, WTC-OB 18-B H-O with `51` at `7203`: [report-issue-9.md](report-issue-9.md) | `aghulas/weishaupt-ebus#9` |
| `0c` | `-;??;-;-` (`0a ff ff ff 00 00 80 ff ff ff ff`) | always with a master `07`: Spassat35i, carlos, rob, benoti | msg749385, msg801870, msg1185639, msg1329664 |

What it adds to what this project knows (our boilers `W ;1104;0501`, room units `2726`,
heating modules `7203`, system manager `6618`; from earlier third-party records, a WTC-OB
35-B `0520;5103` and a WTC 25-A `0315;0301`):

- **Automat software of the WTC 15-A … 32-A family**: `0216/0101`, `1200/0302` (six
  installations, among them a replaced board), `0306/0301`, `0315/0301`. The `f6` participant
  of these boilers reports the same software as `08`, with the ID `WWST?` (once `WWST1`).
- **Hardware `50xx` / `51xx`**: `0510/5101` (Tiff1112), `0405/5103` and `0520/5103` (two
  WTC-OB), `0410/5000` (a "WTC-OW 15-A" as posted). By the selection rule of the vendor tool in
  [automat-firmware-tables.md](automat-firmware-tables.md) (section 1), hardware `0x50` and
  `0x51` get its oil forms. The third-party WTC-OB 35-B of
  [wtc-ob-third-party-reads.md](wtc-ob-third-party-reads.md) and EOSSCHFRE's WTC-OB 18-B H-O report
  the same `0520/5103`.
- **Room units**: software `2621`, `2633`–`2635` (hardware `0000`), `2724`, `2726`, `2730`
  (hardware `-`), `9634`. Ours, `2726`, is the most frequent.
- **Heating modules**: `3233/0001`, `3234/0001`, `7203`, `2305`.
- **Solar controller WRSol** (manufacturer TEM): `WRSOL 0201/6521`, ID `17929` with `2522/1112`
  (a `ControllerMap.ini` of the vendor tool quoted in msg533369 maps `17929` to a WRSol 2.0,
  version 2.51), and SW `2422` at `fc`.
- **`0c`** answers with manufacturer `ff` on four installations that also have a master `07`;
  `07` + 5 = `0c`, so it is that master's slave. What device it is, nobody in the thread knows.
- **`75` answers `7203`**, the software of a heating module, on two installations (carlos,
  Tiff1112), both without any `51`. A third, EOSSCHFRE's, showed `7203` at `75` in an August 2026
  scan with `51` present; its installation report of 2026-12-18 has `75` answering `2730`, the
  same bytes as its room unit at `35` ([report-issue-9.md](report-issue-9.md)). What answered
  in August, or whether that scan line was attributed to the wrong address, is not known. On this installation `75` is the second room unit (`2726`), and
  [choice-date-program-writes.md](choice-date-program-writes.md) saw `7203` at `75` once and left
  its origin open.

Which file of `weishaupt-2.5.1` a scan loads for these answers: `08.w.ob.HW5103` needs hardware
`5103` and `08.w.bc1.SW1104` software `1104`, so of all the boilers above only the two WTC-OB
with `5103` (as the third-party 35-B) get a Weishaupt boiler file. `35.w.fs1` and `75.w.fs2`
have no software condition: ebusd loads them for every room unit whose ID is `W` (`2634` to
`9634`; `2621` and `2633` answered with an empty ID) and for a heating module that answers at
`75`.

Tiff1112's `15` and `f6` give the same answer, `W ;4241;5100`: one device answering at two
addresses, or a scan that repeated an answer; the post does not tell.

## 2. Check byte

Every `50 00` / `50 22` request the sources quote was checked with `crc()` of
`scripts/register-survey.py` (CRC-8, polynomial `0x5C`, first data byte as the start value,
no final complement), the check byte against the bytes after it.

| Source | Requests | Pass | Fail |
|---|---|---|---|
| FHEM thread: `50 00` in telegrams and `ebusctl hex` lines | 15 distinct (12 rows of a table of J0EK3R, msg554682; `27 02 9f`, `ac b2 68`, `48 03 ac`) | 15 | 0 |
| FHEM thread: `50 00` IDs in CSV lines of posts (`03 02 9f 82 63`, `a8 b2 6c`, `0c 73 bb 13 ac`, `e3 53 ae 03 c3 01 6f`, `0d 01 61 03 09`) | 5 | 5 | 0 |
| FHEM thread: `50 22` of morjak, msg1306462 (solar yield, `f6`) | 3 | 2 | 1: `e3 7e 06`, the routine gives `3e` |
| felixoswald `heizung.py`, `50 22` | 36 | 36 | 0 |
| J0EK3R repository, `50 00` IDs | 140 | 140 | 0 |
| DanielKnoop repository, `50 00` IDs | 146 | 146 | 0 |

- The one failure is a transcription slip: felixoswald's script, which morjak cites, has the
  same register as `3e 7e 06`, which passes.
- **Which sets are independent of this project.** J0EK3R's 2017 IDs were found on the bus by
  trying check bytes (msg554682) before the polynomial was known, and felixoswald's were taken
  from the requests of a WCM-COM: both are independent. DanielKnoop's 146 include the 140 of
  J0EK3R's files; their six own IDs (`d3 b2 17`, `e7 b2 23`, `68 b3 f0` and others) were found
  empirically first, but their description of the routine credits an earlier fork of this
  project, so their text is not an independent confirmation.
- Multi-part IDs (several length/address pairs after one check byte) pass as a whole, as do
  chained IDs (one check byte per part).
- The `09 02` reads of the thread (room units, modules) carry no check byte: their ID is address
  and length.
- J0EK3R found the polynomial `0x5C` on 2017-01-07 (msg555544, with a lookup table starting at
  0); john30 confirmed it on 2017-01-08 (msg556459). The table form and our routine give the same
  value for every request above.
- DanielKnoop states (`docs/wtc.md`) that for a one-byte read the check byte is `0xC4 XOR
  address` on page `b2`, and likewise `0x20` on `b1`, `0x98` on `b3`: checked with our routine
  for all 256 addresses of the three pages, true.

## 3. Decoding with ebusd 26.1 and release 2.5.1

**How.** Release asset `weishaupt-ebusd-config-2.5.1.tar.gz` from `aghulas/ebusd-configuration`,
sha256 checked against `sha256sums-2.5.1.txt` (OK). As `scripts/fixtures.py` does: the root
CSV files, `kromschroeder/broadcast.csv` and the `??.w.*.csv` lot files in a fresh folder; stock
image `john30/ebusd:v26.1`, `--scanconfig=off -d /dev/null --inject=stop --log=all:notice`;
every telegram injected, the log read. Two runs, one with `08.w.bc1.SW1104` and one with
`08.w.ob.HW5103` (they share IDs), then the same with the 3.0.0 pre-release (sha256 OK).
Positive control `ff 08 50 22 03 28 0d 00 / 02 76 02`: `SupplyTemp` 63.0 in both runs. Frame
check bytes and acknowledgements were removed from raw quotes; telegrams quoted without the
slave's answer were left out (they cannot decode).

**Result: 119 distinct complete telegrams (control included); 70 decoded, 2 refused, 47 unknown.**

| Telegrams | Count | Release 2.5.1 | Values |
|---|---|---|---|
| `f1 fe 50 0a` boiler status (timo74, mb201, rubinho, benoti, Tiff1112, coisarica) | 27 | all decoded, `Broadcast KaStatus` (`ka Status` in 3.0.0, same values) | plausible: flow 21–57 °C, burner off with load 0, firing with load 31–90 |
| `03 10 50 0a` boiler status to the manager (Tiff1112) | 1 | decoded, `ka Boiler1Status` | as its broadcast |
| `30 fe 07 00` date and time from the room unit (rob, mb201, benoti, john30) | 18 | 17 decoded; **1 refused** (below) | dates and times plausible for the logs quoted |
| `05 07` heat demand, `30` / `70` → `f1` and `10` → `03` | 12 | all decoded, `fs1` / `fs2 PowerDemand`; the two `10` → `03` as `bc1 PowerDemand` in the run with `08.w.bc1`, unknown in the run with `08.w.ob` | setpoints 5.0–55.0 °C |
| `07 04` scan answers | 12 | all decoded | section 1 |
| `70 51 50 14` room unit and heating module (baba, msg1334012) | 1 | **refused** (below) | |
| `f1 fe 09 03` broadcasts of the boiler (Tiff1112) | 6 | unknown | |
| `50 00` reads at `08` (J0EK3R, 2017) and at `f6` (benoti) | 14 | unknown: no message of the release has these addresses | |
| `09 02` reads at `35` (J0EK3R, benoti) and at `51` (baba) | 24 | unknown | |
| `09 03` writes at `51` (baba) | 2 | unknown | |
| `70 51 50 10` (J0EK3R, 2017) | 1 | unknown | |

**Refused 1: `em2 HcMode`, field `roomtemp`.** baba's exchange (WTC-32A, WCM-EM 2.1, WCM-FS
2.0) `70 51 50 14 07 03 00 2a 4d 9c 00 ff / 09 00 01 33 28 00 9c 04 96 10` is refused with
"argument value out of valid range", in 2.5.1 and in 3.0.0. Read field by field
(`read -v -c em2 HcMode <field>`): `supplyhcsettemp` 42.000 and `supplyhctemp` 40.199 decode,
`roomtemp` fails. The master part sends `4d 9c`, −99.7 as `D2B`, outside the range −50 to 127 of
`temp2`. [em-hcmode.md](em-hcmode.md) fixed the same refusal for the outside temperature of the
answer (`00 9c`, the "no sensor" value of this family) with a type without range; the room
temperature of the master part keeps `temp2` (`RoomTemp` in `src/wolf/wtc_inc.tsp`), and a room
unit without room sensor, or a module sending for one, makes the whole message unreadable. The
other bytes agree with the poster's question (flow temperature read as 0 by another message):
the module's flow temperature is 40.2 °C, and baba's `09 02` read of address `0x0f` at `51`
answers `92 01`, 40.2 °C in tenths.

**Refused 2: `Broadcast Datetime`, field `outsidetemp`.** A room unit's time broadcast quoted by
john30 from carlos's bus, `30 fe 07 00 09 00 9c ff 48 09 29 05 03 19`, has `00 9c` = −100.0 °C
as outside temperature and is refused for the same range. This message is the common
`src/broadcast.tsp` of the official configuration, unchanged in the fork: a fix belongs
upstream, not to the Weishaupt files.

**Operating phases 13, 14 and 16.** benoti's boiler (software `0410/5000`; "WTC-OW 15-A" as
posted) broadcasts phase 13 with flame and both valve bits on and load 90, 14 with load 62, and
16 with the flame off. The value list of `operatingphase` stops at 9, so ebusd prints the
number. The gas WTC 25-A (`0315/0301`) of
[second-installation-ebus2mqtt.md](second-installation-ebus2mqtt.md) showed phase 19. The list
0–9 is that of the 11.04 automats; other automat families send more phases.

**The byte `fluegastemp`: its scale is in doubt.** The release decodes it as `UCH` (whole
degrees); our boilers always send `ff` there, as did the WTC 25-A of the second installation, so
no read of this project ever saw a value in it. Both GPL repositories give the same byte the
half-degree type they use for flow and hot water (`D1C`, as the release does for those two). Two
installations of the thread send a value:

| Broadcast | Byte | Release (`UCH`) | Half degrees (`D1C`) | Context |
|---|---|---|---|---|
| coisarica, WTC 15-A K-PEA (msg1369309) | `38` | 56 °C | 28.0 °C | burner off, flow 52.0 °C; the poster reads "mostly about 26–28 °C" with J0EK3R's files |
| Tiff1112 (msg1330261) | `50` | 80 °C | 40.0 °C | burner off, flow 41.0 °C |

With the burner off, half degrees give values near or below the flow temperature, whole degrees
values above it. Two telegrams, no panel reading: this does not establish the scale, but the
release's type has no evidence behind it either. coisarica also asks whether the byte is the flue
gas at all, since it rises in the afternoon with the burner off.

## 4. Registers not in release 2.5.1

**WTC-OB, `08`** (felixoswald, requests without answers, from the web interface of a WCM-COM):
the same register list as the WTC-OB 18-B record
([wtc-ob-18b-public-repository.md](wtc-ob-18b-public-repository.md)): `0x1050` (i11), `0x0a0c`
(i12), `0x0002` (i13), `0x0145` (i31), `0x000c` (i33), `0x000e` (i34) are defined in
`08.w.ob.HW5103`; `0x0c1d` (labelled i30), `0x0c7c`–`0x0c7f` (burner starts and hours, thousands
and rest), `0x0ed0` / `0x0ed1` (oil counter, thousands and rest, i46 / i47) and `0x02bc` (last
service, defined only in the gas files) are not. Both lists come from the same gateway, so the
agreement is not an independent confirmation; it is a second installation with the same
register numbers, four years earlier.

**`f6` of that WTC-OB** (labels of a WCM-SOL): 20 registers, among them buffer top and bottom
`0x0076` / `0x0078`, collector and solar flow / return `0x0a29`–`0x0a2c`, flow rate `0x0082`,
power `0x01db`, yield counters `0x0087`–`0x0089`, `0x067c`–`0x067e`, `0x0686` / `0x0687` and a
reset date `0x067f`–`0x0681`. The release has no file for `f6`; `0x0a29` is `H1Status` in the
heating-module files, so these numbers belong to the participant, not to a global table. morjak
(msg1306462) reads the yield registers `0x067c`–`0x067e` on their own system and reports them as
Wh, kWh and MWh parts of the total.

**Heating modules `51` / `52`**: `0x000f`, defined (`SupplyHCTemp`).

## 5. WTC 15-A memory layout against table `0003362`

DanielKnoop reads, on a WTC 15-A `0306/0301`, two blocks of EEPROM page 2 (`d3 b2 17`, `e7 b2
23`) and one of page 3 (`68 b3 f0`), read only, and reports the layout in `docs/wtc.md`. Set
against what [automat-firmware-tables.md](automat-firmware-tables.md) (section 4) derived from the
vendor table `0003362` for the WTC 25-A `0315/0301`:

- **Same block.** Their parameter block runs from `0x17` to `0x3b` with its check byte at
  `0x3c`; the vendor constants give `0x17` (start) and `0x3c` (check byte) too, and both put P31,
  the maximum flow setpoint, at `0x17`.
- **Same places, independently.** Marked confirmed by DanielKnoop: P36 at `0x1c`, P37 at
  `0x1e`, the pump run-on P41 in `0x1f`, the hot-water switching difference P51 in the low bits
  of `0x22` with the same rule (minus three minus the value), P38 at `0x24`. P31 at `0x17`: plausible when first reported,
  confirmed 2026-12-20 (panel 35 / 36 / 35 °C, three `Fachmann1` reads, only the first data byte
  moved `0x23` / `0x24` / `0x23`, in °C, comment above). Still plausible only: P50 at `0x23`.
- **A prediction confirmed.** Our record predicted P20 (outside sensor correction, signed) at
  `0x2e` from the vendor table. DanielKnoop reads P20 there and marks it confirmed on their
  boiler.
- **One conflict, settled on one side (2026-12-20).** `0x21` is the maximum pump rating P43 in
  the vendor table, and a third party saw it follow a write of P43 on the WTC 25-A; DanielKnoop
  first named it P52, the maximum hot-water charging time, as a plausible assignment. Tested on
  their boiler ([`aghulas/weishaupt-ebus#5`](https://github.com/aghulas/weishaupt-ebus/issues/5#issuecomment-7890308220),
  fork commit `3cc9aa2`): P52 changed on the panel from 60 to 55 min and back, `Fachmann2`
  (`31 f6 50 00 03 e7 b2 23`) answered `0d 00 0f 7f 04 00 37 50 51 34 0f 8f 09 01` at 55 and
  `... 3c ...` at 60: **P52 is at `0x27`, raw minutes**. `Fachmann1` (`31 f6 50 00 03 d3 b2 17`)
  answered `0d 00 23 02 ef 6e 82 54 54 54 43 1e 3c 62` at both values: **`0x21` stayed `0x3c`,
  so it is not P52** (60 min against `0x3c` was a coincidence). P42, P43 and P45 are hidden on
  that panel, so `0x21` as P43 stays unconfirmed on a 03.06 boiler. Mask widths: P41 changed
  3 to 4 min moved `0x1f` from `0x43` to `0x44`, P51 changed -5 to -6 K moved `0x22` from `0x62`
  to `0x63`; both fit the table's six and three bits and do not exclude four, a one-step change
  cannot tell them apart.
- **Scale.** They store rating parameters as the percentage × 2.55, rounded down; the vendor form
  gives raw × 0.390625 + 0.39. The two differ by at most one percent.
- **Counters I40 / I41 (compared with the panel, 2026-12-20).** `sc Zaehler`, request
  `31 f6 50 00 03 68 b3 f0`, page 3 from `0xf0`: after the status byte, data bytes 5-6 are I40
  (burner starts, big-endian) and byte 7 is I41 (burner hours, whole hours), both since reset.
  Read `... 03 ff 35 03 | 02 bb | ed | 28 3c 00 ff 00` with the panel at 699 starts / 237 h, then
  `... 03 ff 35 03 | 02 bc | ee | 30 3c 00 ff 00` after the panel showed 700 / 238
  ([`#5` comment](https://github.com/aghulas/weishaupt-ebus/issues/5#issuecomment-7892592470),
  fork commit `00cce69`); an earlier panel check of 31 October agrees (861 starts, 210 h =
  `03 5d`, `d2`). We have nothing for this family to compare with; the vendor table was not
  checked for it.
- **Their safety findings.** A raw memory read of page 0 restarted their WTC 15-A, and the block
  sometimes answers with a whole set of implausible values that later reads do not repeat. They
  name a block check byte different from the telegram's (shift with `0x21`, final complement),
  matched on five historical cases; not checked here.

By the selection rule of [automat-firmware-tables.md](automat-firmware-tables.md) (hardware
major 3, minor 1), software 03.06 / hardware 03.01 also gets `0003362`; the vendor tool itself
was not run. So a second board of that table agrees with it on the block bounds and on eight
parameter places (six of them confirmed by DanielKnoop, among them P20), and does not contradict it on the one byte in dispute: `0x21` is not P52, which the table and a write test already support (section 5, 2026-12-20). Our boiler files stay limited to software 1104; nothing here changes them.

## 6. Names of the status bits

DanielKnoop names three bits of the second bit byte of `50 0a` differently from the release:

| Bit | Release 2.5.1 | DanielKnoop, single WTC 15-A |
|---|---|---|
| `02` | `burnerstatus`, follows the demand of the cascade manager ([boiler-status-demand-bits.md](boiler-status-demand-bits.md)) | summer / winter |
| `40` | `circpump` | "burner in heating mode", derived from observations |
| `80` | `dhwpump` | diverter valve, heating or hot water |

Our names come from cascade boilers under a manager; theirs from a single boiler with its own
room unit. Neither side shows the other's case.

## 7. Other facts from the thread

- **The source address matters.** J0EK3R found that the `09 02` reads of the room unit came back
  as zeros from ebusd's default address `31` and always valid from `ff` (msg541352,
  2016-12-17). lunzet found that a WCM-FS accepts writes from `31` without applying them, and
  applies them from `ff` (msg1372220, 2026-11-24). DanielKnoop uses the sender `00` with its
  room unit.
- **Room units of the `26xx` software are read with `09 02` / `09 03`** (EEPROM by address and
  length), not `50 22` (J0EK3R's files, mb201's writes of setpoints from `ff`, msg1299295).
  Release 2.5.1 has no message for them.
- **Fault codes and the error history at `0x29f`** of the WTC 15-A are in J0EK3R's 2017 files;
  not compared here.

## 8. Raw lines replayed on the test bench (2026-12-18)

Read again on 2026-12-18 from the posts (public pages, no login) for the profiles of
`bench/profiles/` that cite this section. Each line is an ebusd log line of the poster, copied
as ebusd printed it (master part / slave part, no frame check bytes); the address of the
poster's adapter is left out. What a log shows as a scan result (`scan 08: ;Kromschroeder;W
;0510;5101`) is ebusd's text, not the answer bytes: a profile composes the answer from it and
says so.

**Oil boiler `0510/5101` with `W ;4241;5100` at `15` and `f6`** ([msg1330261](https://forum.fhem.de/index.php/topic,61017.msg1330261.html),
log of 2025-01-12, ebusd 24.1, own address `31`). Masters seen, in this order: `f1`, `03`, `10`,
`30`, `70`; ebusd then scanned `08`, `15`, `35`, `75`, `f6` with the answers of section 1.

| Kind | Line |
|---|---|
| status broadcast from `f1` | `f1fe500a0d01000010ff52506000fc80fd24` (twice) |
| status to the manager, `03` → `10` | `0310500a0d010000500052ff6000fc80fd08` (twice) |
| heat demand, `10` → `03` | `10030507095503450200800046ff` (twice), `10030507095506450200800046ff` (twice) |
| heat demand, `30` → `f1` | `30f1050709bb0335020080ff46ff` |
| heat demand, `70` → `f1` | `70f1050709bbff30020080ffffff` |
| broadcasts `09 03` from `f1` (unknown) | `f1fe090304f4020000`, `f1fe0903048e136060`, `f1fe0903042b13b100`, `f1fe09030476009001`, `f1fe09030478009101`; [msg1323246](https://forum.fhem.de/index.php/topic,61017.msg1323246.html) adds `f1fe0903042b138c01` |

**WTC 15-A K-PEA, automat `1200/0302`** ([msg1369309](https://forum.fhem.de/index.php/topic,61017.msg1369309.html),
2026-09-21). The post gives the scan results as ebusd's summary (`08` `W` 1200 / 0302, `51` `W`
2305, `75` `W` 2726, `f6` `WWST?` 1200 / 0302), no answer bytes and no other traffic than one
status broadcast: `f1fe500a0d010007000068386e000ec31008`.

**"WTC-OW 15-A", automat `0410/5000`, WCM-FS 2.0** ([msg1329664](https://forum.fhem.de/index.php/topic,61017.msg1329664.html),
log of 2025-01-05, ebusd 24.1 with `info` level, own address `31`). Masters seen: `30`, `f1`,
then `07` (no telegram of `07` in the log); no line of `08`.

| Kind | Line |
|---|---|
| scan answers | `3135070400 / 0a5057020008002726ffff`, `31f6070400 / 0a5057575354b104105000`, `310c070400 / 0affffff000080ffffffff` |
| status broadcasts from `f1`, phase 13 | `f1fe500a0d010d7f425a50ff5a00085a082c`, `f1fe500a0d010d7f423e5aff5a00085a082c` |
| phase 14 | `f1fe500a0d010e7f423e60ff5a00085a082c`, `f1fe500a0d010e7f423066ff5a00085a082c` |
| phase 16 | `f1fe500a0d011047020068ff5a00085a082c`, `f1fe500a0d011047020066ff5a00085a082c`, `f1fe500a0d01104702005eff5a00085a082c` |
| heat demand, `30` → `f1` | `30f1050709bb03c6020080ff62ff` (every 20 s) |
| date and time from `30` | `30fe0700090008ff242305010725`, `30fe0700090008ff252305010725`, `30fe0700090008ff262305010725` |

**WTC 32-A, WCM-EM 2.1, WCM-FS 2.0** ([msg1334012](https://forum.fhem.de/index.php/topic,61017.msg1334012.html),
2025-02-16). No scan line and no raw status broadcast in the post (its status is ebusd's decoded
line only). The exchanges with the module at `51`:

| Kind | Line |
|---|---|
| `30` → `51`, `09 02` | `30510902030f0002 / 029201` (three times) |
| `70` → `51`, `50 14` (section 3, "Refused 1") | `705150140703002a4d9c00ff / 0900013328009c049610` |
| `70` → `51`, `09 02` | `70510902030c0a02 / 02eaff`, `7051090203290a02 / 020000` |
| `70` → `51`, `09 03` | `7051090304200a0000 / 00`, `705109030485020000 / 00` |

## Fixtures

None. The sources have no licence or are GPL-3.0, and rule 3 needs a bus read of this project
or a document of the vendor; no reading of `evidence/fixtures.toml` is added.

## Equipment

Third-party installations only (section 1): WTC 15-A, 25-A and 32-A gas condensing boilers with
WCM-FB / WCM-FS room units, WCM-EM heating modules and WRSol solar controllers; WTC-OB 18-B H-O,
20-A, an unnamed WTC-OB with WCM-SOL and WCM-COM, and a WTC-OW 15-A (oil). Decoding: stock ebusd
26.1 in Docker, no bus.

## Date

Sources read 2026-12-15 (forum pages and repositories as published that day); check and decode
the same day.

## Not verified

- No telegram of a source was seen on a bus of this project; scan answers are as posted.
- felixoswald's registers come without answers: what they hold on a WTC-OB is not shown by this
  source.
- DanielKnoop's historical answers, block check-byte matches and the page-0 restart are their
  report; their dumps are not published.
- The equipment of most posters is as they state it, often partial (Tiff1112 names no boiler;
  baba's "WTC-32A" is from one sentence; "WTC-OW" for `0410/5000` is the poster's word).
- Whether Tiff1112's identical answers at `15` and `f6` come from one device.
- The scale of `fluegastemp` (section 3).
- Whether `0c` is a WCM-COM or another gateway; what software `2305` at `51` belongs to.
- The 3.0.0 pre-release was decoded only for the telegrams above.

## Proposals for the owner

Ranked. All read only; none touches page 0 of a boiler's memory or writes anything. Asking
anyone is the owner's call (rule 8).

1. **The scale of `fluegastemp` in the status broadcast** (section 3). The release types it
   `UCH` without any read behind it; two third-party telegrams fit half degrees better. This
   installation cannot settle it (its boilers send `ff`), so: ask coisarica or Tiff1112 for the
   byte together with the panel's flue-gas value (i31) at the same moment, or find the field in
   the vendor documentation. Until then, a note in the release README that the value is unproven
   would be honest.
2. **`em2` / `em3` `HcMode`: give `RoomTemp` a type without range**, as `OutsideTemp` got in
   [em-hcmode.md](em-hcmode.md). Rule 3 needs our own read or a vendor statement first: an
   exchange `70` → `51` or `f0` → `52` whose master part carries a value outside −50 … 127 (a
   room unit without room sensor). The forum telegram shows that the case exists, and while it
   lasts the whole message is unreadable.
3. **WTC-OB counters**: ask the reporter of the 35-B on J0EK3R issue #11
   ([wtc-ob-third-party-reads.md](wtc-ob-third-party-reads.md)), who already answers read
   requests there, for one read of `0x0c7c`–`0x0c7f` (burner starts and hours) and `0x0ed0` /
   `0x0ed1` (oil counter), with the panel's values. Two lists from WCM-COM gateways name them;
   the 35-B has the same software as EOSSCHFRE's WTC-OB 18-B H-O; dnai92 asks for the oil consumption
   in issue #6. `0x0c1d` is already proposed in `docs/plan.md`.
4. **`75` answering `7203`**: on this installation, look at the scan answer of `75` if room
   unit 2 is ever disconnected; two installations of the thread without `51` suggest that a
   heating module answers at `75` when no second room unit does (EOSSCHFRE's, counted here first,
   answers `2730` at `75` in December: [report-issue-9.md](report-issue-9.md)). `75.w.fs2` would then be loaded
   for a module (section 1).
5. **Operating phases beyond 9** (13, 14, 16 on `0410/5000`, 19 on the gas `0315/0301`): find
   the phase lists of the other automat families in the vendor documentation before extending
   the value list.
6. **`Broadcast Datetime` with −100 °C outside**: an upstream issue for the common
   `broadcast.tsp`, if the owner wants one.
7. **The vendor document DanielKnoop cites** for the WRSol addresses, "Implementierte
   eBUS-Befehle der Weishaupt-Geräte", chapter 11 (WRSol 2.40): worth a search on the vendor
   portal; it may also list the commands of the other devices.

**Posters who could be asked for data:**

- coisarica (WTC 15-A K-PEA) and Tiff1112: the `fluegastemp` byte against the panel's i31;
  Tiff1112 also the boiler type and what answers at `15` and `f6`.
- dnai92 and EOSSCHFRE (issue #6, WTC-OB 20-A and 18-B H-O; EOSSCHFRE first wrote "14"), who both offered to test: answers of
  `0x0c7c` … `0x0ed1` on an oil boiler.
- benoti: the operating phases 13, 14 and 16 against the panel's state.
- DanielKnoop: answered 2026-12-20 (section 5): `0x21` is not P52; P43 would need a panel that shows it.
- baba: whether the WCM-FS 2.0 has a room sensor.
