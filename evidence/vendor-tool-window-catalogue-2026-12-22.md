# Vendor service tool windows against release 4.0.0 (coverage pass, 2026-12-22)

Companion of [vendor-tool-window-catalogue.md](vendor-tool-window-catalogue.md), which was marked
against release 3.8.0 on 2026-12-18. The catalogue itself (its windows, tabs, fields, ranges and
glosses) is unchanged; this record re-marks its fields against what exists now. Per-field result:
[vendor-tool-window-catalogue-2026-12-22.toml](vendor-tool-window-catalogue-2026-12-22.toml)
(742 fields at an address of the installation, one line each).

## How it was established

- **Input:** the 3 153 fields of `vendor-tool-window-catalogue.toml` and their 1 048 marks at an
  address. A mark is a field at one address; a register shown in two halves (high and low byte)
  is two marks of one field, as in the catalogue. Counts below are marks, like the catalogue's.
- **Definitions:** the published CSV of release 4.0.0 (`kromschroeder/`, the archive of the
  release); a message is *defined* when it has no level, a *hypothesis* when its level is
  `NOT_YET_CONFIRMED`. Register messages are matched by register number at the same slave
  address, memory reads (`50 00`) by area and address, as the catalogue did. The same script run
  on the 3.8.0 archive gives back every 3.8.0 mark of the catalogue (no difference), which
  checks the matching.
- **Branch `hypotheses-4.1`** of the configuration fork, at `14066bd` (read, not changed; another
  session is still adding to it): the messages it adds over `weishaupt`, resolved to registers
  through the templates of `hypotheses_inc.tsp`. All 39 added messages resolved.
- **Answers on record:** the two passes of the register survey
  (`register-survey/register-survey-pass{1,2}-results.csv`; `00 80` counted apart, as "no
  value"), `bench/toolsim-readings.toml`, the read tables of the two ebusd test sessions
  ([2026-12-18](ebusd-test-session-2026-12-18.md), [2026-12-19](ebusd-test-session-2026-12-19.md)),
  and, for memory items, the record flag of the 3.8.0 marks. `fixtures.toml` adds nothing here:
  its readings are of defined messages.
- **Read only or written:** from the tab's level in the catalogue, checked against the write paths
  read in the code ([vendor-tool-write-paths.md](vendor-tool-write-paths.md)). Display tabs
  (process values, statistics, configuration) have no Write button; user, installer and
  manufacturer tabs and the programme tabs each have one. "Unresolved" is the catalogue's "tab not
  resolved". At `15` these unresolved fields are the hot-water and circulation programmes of the
  system manager (registers 5904–6002 and 6672–6770), which its programme Write buttons write.

The script ran outside the repository, on the release archive and the catalogue; nothing was read
from a bus.

## Result per address of the installation

| Address | Window | Marks | Defined 3.8.0 → 4.0.0 | Hypothesis in 4.0.0 | Added on `hypotheses-4.1` | Answer on record, not defined (value / `00 80`) | No answer on record |
|---|---|---|---|---|---|---|---|
| `08` boiler automat 1 | boiler R5 (symbol file of generation 5) | 179 | 129 → 129 | 3 | 0 | 0 / 0 | 47 |
| `18` boiler automat 2 | the same window | (not marked) | | | | | |
| `15` system manager | system manager | 197 | 65 → 79 | 16 | 0 | 14 / 4 | 84 |
| `35` room unit (`fs1`) | room unit FS 2.0 | 318 | 256 → 259 | 5 | 3 | 4 / 44 | 3 |
| `75` room unit (`fs2`) | room unit FS 2.0 (circuit 2 of `35`) | 35 | 10 → 10 | 3 | 0 | 0 / 22 | 0 |
| `f5` room unit (`fs3`) | room unit FS 2.0 | 293 | 252 → 255 | 5 | 1 | 3 / 21 | 8 |
| `51` heating module | room unit FS 2.0 (circuit-2 tab) | 1 | 1 → 1 | 0 | 0 | 0 / 0 | 0 |
| `52` heating module | room unit FS 2.0 (circuit-2 tab) | 25 | 8 → 10 | 6 | 5 | 4 / 0 | 0 |
| **Total** | | **1 048** | **721 → 743** | **38** | **9** | **25 / 91** | **142** |

- **`18`.** The catalogue marks the boiler window at `08` only. `18.w.bc2.SW1104.csv` carries the
  same 43 lines (31 memory reads) as `08.w.bc1.SW1104.csv`, so the coverage of `18` is that of
  `08`; not marked separately.
- **`51` and `52`.** The tool reads the heating modules only through the circuit-2 tab of a room
  unit (the address that tab asks follows the unit's configuration); only one field reached `51`
  in the catalogue's simulator runs. The other messages of `hypotheses-4.1` at `51` and `52`
  (registers of the WCM-COM list and of the register survey) have no field in the tool's windows:
  they are outside this count.
- **The 3.8.0 → 4.0.0 delta (+22 defined).** `15`: registers 385, 5106, 64932, 64962, 65005,
  65007, 65009, 65011 (some in two halves). `35` and `f5`: 16, 296, 306. `52`: 857, 1710. No
  boiler field changed status.
- **Hypotheses (38 in 4.0.0, all read only).** `15`: 118, 120, 274, 425, 426, 2600, 2702, 65008,
  65010. `35`: 1, 282, 1556, 2418, 2651. `52`: 12, 86, 87, 3103, 65019. `75`: 282, 1556, 2651.
  `f5`: 1, 282, 315, 1556, 2651. `08`: three memory fields of the hypotheses on RAM `0x21`,
  `0x25`, `0x65`.
- **On `hypotheses-4.1` (9 marks).** `35`: 315, 320, 65012. `f5`: 65012. `52`: 320, 384, 1257,
  2661.

**Correction, 2026-12-24: "defined" is too wide for the memory fields of `08`.** They were matched by address,
so a byte inside a block read counts as defined even when the definition ignores it (`IGN`). On the heating
engineer tab this hides at least P10, P11, P13 to P17, P20, P23, P40, P43, P47, P49, P51 and P71, and A codes:
their bytes are read, no field shows them. The number 129 for `08`, and the totals that
contain it, are therefore upper bounds; the per-field file keeps the marks as generated. Register fields are not
concerned. All of these P parameters but P10 and P47 are defined since: [bc-packed-parameters.md](bc-packed-parameters.md).

## Read only, and written by the tool

The same marks, split by whether the window can write the field.

| Address | Display tabs (read only) | | Tabs with a Write button | | Unresolved tabs | |
|---|---|---|---|---|---|---|
| | marks | defined / hyp. / record / `00 80` / none | marks | defined / hyp. / record / `00 80` / none | marks | defined / hyp. / record / `00 80` / none |
| `08` | 62 | 57 / 1 / 0 / 0 / 4 | 106 | 68 / 0 / 0 / 0 / 38 | 11 | 4 / 2 / 0 / 0 / 5 |
| `15` | 17 | 8 / 9 / 0 / 0 / 0 | 45 | 33 / 0 / 9 / 3 / 0 | 135 | 38 / 7 / 5 / 1 / 84 |
| `35` | 26 | 9 / 1 / 2 / 12 / 2 | 290 | 248 / 7 / 2 / 32 / 1 | 2 | 2 / 0 / 0 / 0 / 0 |
| `75` | 2 | 1 / 0 / 0 / 1 / 0 | 33 | 9 / 3 / 0 / 21 / 0 | | |
| `f5` | 11 | 7 / 1 / 1 / 1 / 1 | 282 | 248 / 5 / 2 / 20 / 7 | | |
| `51` | | | 1 | 1 / 0 / 0 / 0 / 0 | | |
| `52` | 15 | 5 / 7 / 3 / 0 / 0 | 8 | 3 / 4 / 1 / 0 / 0 | 2 | 2 / 0 / 0 / 0 / 0 |

("hyp." counts the 4.0.0 hypotheses and those of `hypotheses-4.1` together.)

**Read-only fields with no write path, an answer on record and no definition: the next
hypothesis candidates.** `35`: registers 14 and 645; `f5`: 14; `52`: 83, 100, 645. With an
answer but on a written or unresolved tab (a hypothesis stays read only, rule 3): `15`: 11, 5105
(unresolved), 64972–64974, 64982–64984; `35` and `f5`: 5105, 5107; `52`: 128.

**No answer on record.**
- `15`: the 84 marks are the hot-water and circulation programmes (42 registers, never asked:
  the survey did not cover them). Their heating-programme twins on the room units are defined.
- `08`: 47 memory fields. 34 are the Manufacturer tab, RAM `0x2f`–`0x45` (23 bytes). Release
  4.0.0 reads the EEPROM block `0x02`–`0x17` raw (`ManufacturerSettings`, a hypothesis); the
  Manufacturer Write writes the EEPROM block `0x02`–`0x18` (23 bytes with its check byte). The
  equal length suggests the RAM block is the image of that EEPROM block (RAM = EEPROM + `0x2d`),
  which would map each field onto a byte the hypothesis already reads. *Inferred from the
  lengths, not traced in the code.* Four are the End user block EEPROM `0x300`–`0x303` (read once
  with ebusd on 2026-12-19, not yet a message). The rest are single installer bytes and four
  process values of the hot-water and outside sensors.
- `35` 3, `f5` 8: registers 3, 45, 303, 304, 443, 444, 1193, 1257, 2560, 2578 (some asked at `35`
  with `00 80`, never at `f5`).

## Device types the installation does not have

| Window | Marks | Defined | Note |
|---|---|---|---|
| room unit FS1 (`TfrmWCMFS1`) | 333 | – | 274 marks have a register of the same number defined on an FS 2.0 unit (different type: not counted as defined) |
| remote control FB | 255 | – | 234 the same |
| solar module | 83 | – | 29 the same, at `15` |
| boiler 362 (`0003362`) | 214 | – | against `08.w.ga315.SW0315.csv`: 23 marks fall in its memory reads, all hypotheses; that symbol file `0003362` describes software 03.15 is not established |
| boiler 364/366/367 (`0012366`) | 272 | – | against `08.w.ga12.SW1200.csv`: 22 marks fall in its memory reads, all hypotheses (same caveat for software 12.00) |
| boiler generation 1, WCM45, 363, oil, WTC-OB (symbols) | 1 188 | 23 (WTC-OB register fields at `08.w.ob`) | no symbol file of these is matched to a release file |
| heat control `f6`, development windows | 77 | – | |

In 3.8.0 the 362 and 364 windows had no match at all: the 45 marks are new with the hypotheses of
4.0.0 for those boilers.

## What this does not prove

A mark says that a definition or an answer exists for the address the tool would read; it does not
say that the tool's field means what the definition means. The split into read only and written
follows the tab, not each field: a written tab may hold fields its Write button does not send.
The `18` row and the Manufacturer mapping are inferred, as stated above.
