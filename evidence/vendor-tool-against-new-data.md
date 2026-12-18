# Vendor service tool against the data of 2026-12-15 to 2026-12-18

Static pass, 2026-12-18. The questions are those the third-party data of these four days left
open (roadmap after 3.6.0 in `docs/plan.md`, inventory rows 7–18). The vendor diagnosis program
5.5.19, its symbol tables and its forms were read as files only, with the method and the scripts
of [vendor-software-analysis.md](vendor-software-analysis.md); no program was run, no bus was
touched, nothing vendor-written is copied here (facts and symbol names only). Firmware-table
choice as in [automat-firmware-tables.md](automat-firmware-tables.md).

## Summary

| Question | Answer from the tool | Rule 3 |
|---|---|---|
| Mode 20 in `OperatingMode` (`0x0112`) | the system-manager form lists 21 modes by value; value 20 is a standby of the boiler, value 255 is not in the list | value 20 is now vendor-tool evidence for a label; 255 stays unsupported |
| `0x028a` (register 650): our P133 or the 8002 unit's P573 | both: the room-unit forms number it P133 (reduced hot-water setpoint), the solar form P573 (also a reduced hot-water setpoint) | the meaning is per device; our `fs*` reading stands |
| Which device the tool's solar form addresses | the WCM-SOL module only (Kromschröder at `15`, second ID byte 4); a WRSol (manufacturer TEM, `0x10`) falls to the unknown-device branch | the tool cannot check any WRSol register |
| Firmware tables of the new third-party automats | `0510/5101` → `WH05370` (not shipped); `1200/0302` → `0012366`; `0424/0400` → `0004364`; `0410/5000` → `0004365` | — |
| The `ga12` memory reads of the WTC 45-A | table `0012366` places P31, P32, P34, P37, P41, P42 at exactly the bytes that changed, with the check byte at `0x3c` | settles the two bytes `ga12` left out (`0x19`, `0x1e`) and three more parameters |

## 1. Mode list of the system manager (register 274, `0x0112`)

The system-manager form creates one register item for 274 with 21 list entries, and the item
shows the entry whose index equals the value (record of 2026-11-19, "Register items"). Entries:
0 service, 1 standby, 5 summer, 11 automatic, 20 standby of the boiler (WTC); the other indexes
(2–4, 6–10, 12–19) are bare numbers, i.e. values the form does not name. 255 has no entry. The
room-unit forms create an item for 274 too, but the extraction finds no list on it.

Consequence: the heat-pump room unit's "standby WTC" (value 20, [heatpump-room-unit-8002.md](heatpump-room-unit-8002.md))
has a vendor-tool source for its label; mode 255 "as control station" keeps only the vendor-UI
sources of the roadmap, row 9.

Decision (owner, 2026-12-18): value 20 is added to `_operatingMode` as `BoilerStandby` from
3.7.0, on the room units and modules that carry the list, although this form is the system
manager's and the gateway manual's range for those devices stops at 13; the basis is stated in
[operating-mode.md](operating-mode.md).

## 2. Register 650 (`0x028a`)

| Form | Number shown | Meaning |
|---|---|---|
| room unit, both forms (`TfrmWCMFS1`, `TfrmWCMFS20`) | P133 | reduced hot-water setpoint |
| solar (`TfrmWCMSOL`) | P573 | reduced hot-water setpoint |

The register means a reduced hot-water setpoint on both forms; only its P-number depends on the
device family. The tool has no form for the 8002 heat-pump room unit, so it says nothing about
that unit itself; but its author's P573 has the meaning of our `fs*` P133, and the two readings
do not conflict. No own-bus read needed for the meaning (roadmap (e)3 closed).

## 3. How the tool chooses a form for a non-boiler device

From the code that turns a scan answer (`07 04`) into a device entry (the boiler dispatch was
traced in the 2026-11-19 record; this is the part for the other addresses):

- **Room units and modules**: by the ID bytes `W 02 …` (room unit) or `W 03 …` (module); a
  module whose fourth ID byte is `08` is named a heating-circuit module, `48` a hot-water
  module. The form follows the major software byte: `27`, `72` and `23` get the newer room-unit
  form (`TfrmWCMFS20`); any other software, among them `67`, `66` and `96`, which the routine
  also recognises (it adds a version tag for these six), gets the older one (`TfrmWCMFS1`). So the room unit `W 9633` of the third 03.15 automat
  (`aghulas/weishaupt-ebus#12`), the module software `2305` (FHEM 61017) and `7203` (the WCM-EM
  modules at `51` / `52` here; Tiff1112 lists a `7203` at `75`) are all known to the tool;
  `2730` (Tiff1112's room unit) is in the `27` family.
- **At `15`**: manufacturer `0x50` (Kromschröder) makes a system manager (`TfrmWCMKA`), unless the
  second ID byte is 4, which makes a **WCM-SOL** (`TfrmWCMSOL`); manufacturer `0xc5` (Weishaupt)
  is named a DDC; anything else is unknown.
- A WRSol answers with manufacturer `0x10` (TEM, [sol-identification.md](sol-identification.md))
  and is therefore unknown to the tool, at `15` and elsewhere. The program builds no `09 00`
  request (record of 2026-11-19); the `10 06` service of the WRSol 2.1 was not searched for. Roadmap (e)7 is answered: the tool's
  solar form is the WCM-SOL's.

Open, cheap: Tiff1112's `15`/`f6` device `W 4241/5100` would be a WCM-SOL if its second ID byte
is 4 (needs the raw scan answer, roadmap (b) FHEM 61017).

## 4. The WCM-SOL register set

The solar form creates about 70 register items, all read from the unit's own address except two
read from `f1`. With their factor:

| Registers | Meaning | Factor |
|---|---|---|
| 2601–2604 | collector and tank temperatures T1–T4 | 0.1 °C |
| 118, 120 | sensors B10, B11 | 0.1 °C |
| 130 | flow of the volume sensor | 0.01 l/min |
| 475 | yield | 0.001 kW |
| 725 | pump output | % |
| 1706 | damped yield | as 475 |
| 1707, 1709 | volume flows | 0.01 l/min |
| 1727, 1728 | P / I part of the flow control | — |
| 1729 | changeover temperature between the two pump stages | — |
| 2477 | antifreeze concentration | — |
| 317, 318, 320, 801 | solar scheme, use of B3, type of the heat-pump solar unit, output VA | lists |

Plus parameters 320, 385, 404, 405, 440, 758, 946–961, 1607–1609, 1722, 1723, 1730, 1731, 1734,
2554, 2555, 4901, 4902, 5006, 5105–5107 and the high registers 64994, 64995, 65000, 65001,
65008, 65009, 65012. The WCM-COM web IDs of the WCM-SOL ([wcm-com.md](wcm-com.md): 2601, 2602,
130, 475, 118, 120) are all in this set. With one `07 04` answer and raw answers beside the
display (roadmap (b), the `weishaupt-ebus-reader` repository), this form is the evidence base of
a WCM-SOL file (roadmap (c)).

## 5. Registers of the roadmap that the tool does not have

Presence 109 (`0x006d`) is on no form; 1703, 1704 neither; 1713 is on the room-unit form without
a caption. There is no list of operating phases above 9 anywhere in the program. The circuit
registers 297, 298, 306, 2588, 2418 and 2585 are on the room-unit forms (list values in
`register-candidates.csv`, not versioned), as the roadmap says: rule 3 still needs one own-bus
read beside the display or the tool for each.

## 6. Firmware tables of the third-party automats

| Automat (software / hardware) | Source | Table | Note |
|---|---|---|---|
| WTC-OB `0510/5101` | Tiff1112, FHEM 61017 | `WH05370` | not shipped, like `0520/5103` ([oil-series-vendor-table.md](oil-series-vendor-table.md)): the tool treats both alike and has no table for either |
| WTC 15-A / 25 `1200/0302` | coisarica, discussion #1683 | `0012366` | the same table as the WTC 45-A `1200/0401` behind `ga12` |
| WTC 32 `0424/0400` | FHEM 61017 | `0004364` | shipped |
| oil `0410/5000` | benoti, FHEM 61017 | `0004365` | oil form; parameter block from EEPROM `0x1d`, check byte `0x4e` |
| WTC 25-A `0315/0301` | turbolooser, LeBellier | `0003362` | already used by `ga315` |

`0012366`, `0004364` and `0003362` give the gas parameter block the same EEPROM places
(`EEAEPKANF` `0x17` to `EEAEPKCRC` `0x3c`, user block `0x3d`–`0x43`); only their RAM mirrors
differ (`0012366`: RAM `0xa9`–`0xce`, EEPROM = RAM − `0x92`; the other two RAM `0x80`–`0xa5`,
EEPROM = RAM − `0x69`). Resolved through each table, P30–P43 land at the same EEPROM bytes in all
three (P31 `0x17`, P41 `0x1f` & `0x3f`, P42 / P43 `0x20` / `0x21`), which agrees with the
addresses `ga315` reads on 03.15 (P31 at `0x17`, P41 at `0x1f`).

## 7. Table `0012366` against the WTC 45-A memory dumps

The gas-automat form of the tool (`TFrmWCM364`, which serves `…364` and `…366` tables) resolves
each parameter by symbol; the byte, mask and scale below are the table's, the "changed" column
is the third party's ([wtc45a-third-party-data.md](wtc45a-third-party-data.md)).

| EEPROM | Symbol, mask | Parameter | Scale | Changed in the dumps |
|---|---|---|---|---|
| `0x17` | `MAXTVSOLL` | P31 maximum flow temperature | 1 °C | `4e` → `4d` with P31 78 → 77 |
| `0x18` | `HZ_HYS` | P32 switching difference | 1 K | `03` → `06` with P32 3 → 6 |
| `0x19` | `TBRMINOFF`, `0x0f` | P34 burner cycle block | 1 min | low nibble 5 → 15 |
| `0x19` | `TBRMINOFF`, `0x30` | P11 gas type: list index = raw − 1 (0 liquefied, 1 natural, 2 natural with flue flap) | offset −1 | unchanged: raw 2 (bits 4–5 of `e5`), natural gas |
| `0x1c` | `NG_KESSEL_MIN` | P36 minimum boiler load | × 0.390625 + 0.39 % | — |
| `0x1e` | `NG_HZ_MAX` | P37 maximum load, heating | × 0.390625 + 0.39 % | `ff` → `fc` with P37 100 → 99 % (255 → 100.0, 252 → 98.8, shown 99) |
| `0x1f` | `PNL_HZ`, `0x3f` | P41 pump run-on, heating | 1 min | `03` → `04` with P41 3 → 4 |
| `0x1f` | `PNL_HZ`, `0x40` / `0x80` | P21 building rating / P40 pump continuous run | bit | unchanged (0, 0) |
| `0x20` | `PUHZOFFS` | P42 minimum pump rating | 1 % | `32` → `33` with P42 50 → 51 |
| `0x21` | `PUHZSTEIG` | P43 maximum pump rating | 1 % | — (reads 90) |
| `0x24` | `NG_WW_MAX` | P38 maximum load, hot water | as P37 | — |
| `0x3c` | `KES_DAT_CRC` | check byte of the block | — | `c8` → `2d` with the probe |

Every byte that moved with a parameter is the table's byte for that parameter, under the table's
mask; the check byte is the table's check byte. Decoded with the table, the other bytes of the
"before" dump fall in their form ranges for P18, P20, P22, P23, P30, P33, P35, P42, P43, P50, P52,
P53 and the user block (`0x3d`–`0x42`: normal 60 °C, reduced 30 °C, summer changeover 20 °C,
hot water 50 °C, room 19 / 15 °C, the same bytes as the passive capture in that record); a few
packed bytes (`0x2c`, `0x2a`, `0x39`) decode outside their range, so masks or scales of the
extraction are not settled there and they are not used.

Consequence for `ga12/InstallerParameters` (fork `weishaupt`): its four fields agree with the
table, `PumpRunOnHeating` as a 6-bit field included. The two bytes it leaves out are now
settled by the vendor table and a changed-parameter dump each: `0x19` (P34 in the low nibble,
P11 in bits 4–5) and `0x1e` (P37, the scale of `ga315`'s P36 / P37 in
[second-installation-ebus2mqtt.md](second-installation-ebus2mqtt.md), section 7). P43 (`0x21`),
P36 (`0x1c`) and P38 (`0x24`) have the table and one unchanged value each.

## 8. The two other bytes that moved

The third-party record left the meaning of EEPROM `0xeb` and `0xf0` open (each +1 between dumps).
In `0012366` they are named: `0xeb` is `EEA_H_PON` (operating hours, the next counter
`EEA_H_BON` starting at `0xee`) and `0xf0` is `EEA_N_ZUE` (ignition count). Read little-endian
over three bytes, the dumps give 42 906 h (`9a a7 00`), burner hours 10 697 (`c9 29`, two bytes
before the next symbol) and 42 343 ignitions (`67 a5 00`), the last +1 with the probe (one more
burner start). Byte order and widths are inferred, not compared with a display: candidates for a
`ga12` counters message, not evidence for one.

## Limits

- Facts about the program, not about devices: that the tool knows a software family says nothing
  about the registers a unit answers.
- The form selection was read from one routine; the place of each identification byte in the
  device record is inferred from the values compared (`0x50` / `0xc5` manufacturers, `02` / `03`
  device kinds, `08` / `48` module kinds, software majors that occur on real units), not from a
  symbol.
- The memory-read check byte of `ga12` stays unverified on software 1200 (no request seen).
