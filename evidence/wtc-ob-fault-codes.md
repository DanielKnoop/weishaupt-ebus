# ob — warning and fault codes of the oil automat WTC-OB (code list `wtc-ob-faults`)

## What

The fault history of the oil automat (`08.w.ob.HW5103`, memory reads `50 00`, record
[wtc-ob-history-statistics.md](wtc-ob-history-statistics.md)) stores each entry's code as a
number and a letter. This record is the source (rule 3) of the code list `wtc-ob-faults` of the
metadata sidecar (`metadata/weishaupt.toml` of the configuration fork, scheme `wtc-ob`): what each
number means on the oil automat, from the vendor's installation manual. It is used on the field
`number` of the sixteen history entries of circuit `ob`:
`FaultHistoryEntry1`, `FaultHistoryEntry2`, `FaultHistoryEntry3`, `FaultHistoryEntry4`,
`FaultHistoryEntry5`, `FaultHistoryEntry6`, `FaultHistoryEntry7`, `FaultHistoryEntry8`,
`FaultHistoryEntry9`, `FaultHistoryEntry10`, `FaultHistoryEntry11`, `FaultHistoryEntry12`,
`FaultHistoryEntry13`, `FaultHistoryEntry14`, `FaultHistoryEntry15`, `FaultHistoryEntry16`.
The CSV does not change: `number` stays a number in ebusd and MQTT, as `number` of the gas
boilers' `FaultHistorySlot1` … `6` with `wtc-gb-faults` ([vendor-codes.md](vendor-codes.md),
lot 3; format: `docs/companion-contract.md`, "Code lists").

No bus was read for this record and nothing was written to a boiler.

## Source

Installation and commissioning manual of the floor-standing oil condensing boiler
**WTC-OB 20 … 35-B**, document **83314005**, French, edition **1/2024-06** (152 pages), read
through the vendor's partner portal (read only) on 2026-12-18, chapter 10 "Recherche de défauts":

- 10.3 *Codes alarme* (warnings, W): PDF pages **106–108**;
- 10.4 *Codes défauts* (faults, F): PDF pages **109–113**.

Other editions:

- The archived French edition 04/2022 (same document number, 148 pages) prints the same codes
  with the same causes on pp. 104–111 (searched for every `W..` and `F..` code and `nocon`;
  F47 also on p. 113, ten false starts).
- The Dutch edition 83314007, which a third-party reporter cites
  ([wtc-ob-third-party-reads.md](wtc-ob-third-party-reads.md)), and the German edition are not
  on the portal this project reads (searches by number and by product, languages `de` and `nl`,
  current and archived: nothing). The German and Dutch labels below are therefore proposed in the
  vocabulary of the gas lists (`terms.md`), not copied from a vendor text.
- The manual's title covers the 20 … 35-B. The second reporter's boiler, a WTC-OB 18-B H-O
  ([report-issue-9.md](report-issue-9.md)), is not named in it; its automat answers the same
  software (`05.20` / 5103) and the same memory layout, and the codes it stored (F21, F23, F43,
  W22) are in this list.

## How the code is stored

Byte 0 of an entry (`OilFaultHistoryEntry`, field `number` BI0_7 and field `kind` BI7):

- **bits 0–6: the number** the panel prints after the letter, 11 … 89;
- **bit 7: the letter**, clear for a warning W, set for a fault F — the opposite of the WTC-GB,
  where bit 7 set is the warning ([bc-fault-history.md](bc-fault-history.md): W12 reads `8c`).

Established by:

- **W12 = `0c`** on the tested WTC-OB 35-B, bytes and panel compared (fault memory 1 = W12,
  [wtc-ob-third-party-reads.md](wtc-ob-third-party-reads.md), entry 5 `00 0c 07 33 5d`).
- **Faults with bit 7 set** on the second automat (18-B, decoded values of an installation
  report, no bytes, no panel): F21 ten times in the safety time with both oil valves open, F23 three
  times in prepurge with the valves closed, F43 twice in postpurge, and W22 once with bit 7 clear in
  flame stabilisation after 14 s ([report-issue-9.md](report-issue-9.md)). Each code sits in the
  phase its meaning implies; "set = F" is still inferred from that, not compared with a panel.
  Entry 13 (F21 in postpurge, valves closed) is not explained.

The **phase** is byte 1 (`operatingphase`, info value i10) and has nothing to do with the code:
"PostPurge" next to F43 in a decode is the burner phase in which the fan fault was found, not a
"post-purge fault". F43 means "fan speed not reached".

**The letters themselves** (owner of the project, 2026-12-18): on the WTC-OB the faults
("erreurs") are the Fxx codes and the warnings the Wxx codes, as the manual's two chapters
divide them. This confirms what the letters mean in the list; it does not confirm the byte: that
bit 7 set stores an F remains inferred from the phases of the 18-B's history, as above.

A number may be a W, an F, or both: most warnings lock the boiler out as the fault of the same
number after a count the manual gives (W12 → F12 after 12, W15 → F15 after 30, W16 → F16 after 10,
W19 → F19 after 3, W22 → F22 after 10, W17 → F17 after "several"). So the list is keyed by the
number, and an entry lists every code the manual prints for it (`["W12", "F12"]`); the field
`kind` of the same entry tells which of the two was stored. Nine numbers carry both letters: 12,
15, 16, 17, 19, 22, 36, 43, 61. For 43 the two differ slightly: W43 is the fan speed **in the
second stage** not reached, F43 the fan speed not reached; one label covers both.

Left out:

- **`nocon`** (no communication between the automat board WCM-OB-CPU and the panel WCM-OB-CUI,
  p. 113): a display state, not a number; nothing in a history entry can hold it.
- **`ob/ErrorStatus`** (register `5c 01 00`): the list is not attached to it. How the oil
  automat codes a pending fault there is not known (read 0 only,
  [wtc-ob-third-party-reads.md](wtc-ob-third-party-reads.md)).
- 0, the number of an empty entry, is in no list (as for the gas lists).

## Why not `wtc-gb-faults`

The gas automat's list numbers the same range, and many numbers mean the same, but not all: on the
oil automat F30 is the flow sensor (gas: safety-limiter sensor), F35/W35 the hot-water draw-off
sensor (gas: flow sensor), F37 the fresh-air sensor (gas: return sensor), F41 the flue gas damper
(gas: leaking gas valve), F47 the ignition (gas: W47 gas pressure too low), F55 a memory fault
(gas: reset too often). Attaching the gas list would print wrong meanings; the column "WTC-GB" of
the table says, number by number, whether the gas list's meaning is the same (yes), close (the oil
code says more or names another sensor of the same kind) or different, or has no such number (—).

## The list (`wtc-ob-faults`, scheme `wtc-ob`)

Meanings paraphrased from the manual; the labels in the sidecar are our own short words
(status `accepted`: the owner of the project accepted them on 2026-12-18, "je valide les
libellés des codes de défaut de la WTC-OB", for the 55 entries in en, fr, de and nl and the
label of the list).

| Number | Codes | Page | Meaning in the manual (paraphrased) | Label (en) | WTC-GB |
|---|---|---|---|---|---|
| 11 | F11 | 109 | flow sensor above 105 °C | Flow sensor above 105 °C | close (gas: safety limiter) |
| 12 | W12, F12 | 106, 109 | flow sensor above 95 °C; locks out as F12 after 12 warnings | Flow sensor above 95 °C | close (gas: limiter, flow or return) |
| 13 | F13 | 109 | flue gas temperature at its limit (parameter 33) | Flue gas temperature at its limit (parameter 33) | — |
| 15 | W15, F15 | 106, 109 | flow/return difference too large; F15 after 30 | Flow/return difference too large | yes |
| 16 | W16, F16 | 106, 109 | flue gas too hot (parameter 33 − 5 K); F16 after 10 | Flue gas temperature too high | yes |
| 17 | W17, F17 | 106, 109 | combustion air too hot | Combustion air temperature too high | — |
| 19 | W19, F19 | 106, 109 | combustion chamber pressure too high; F19 after 3 | Combustion-chamber pressure too high | — |
| 21 | F21 | 110 | no flame at burner start | No flame at burner start | yes |
| 22 | W22, F22 | 107, 110 | flame lost in operation; F22 after 10 | Flame lost in operation | yes |
| 23 | F23 | 111 | extraneous flame (e.g. the ignition spark reflected on an oil film), or a leaking solenoid valve | Flame signal without a flame | yes |
| 24 | W24 | 107 | input H2 closed with parameter 17 = 3 (burner lockout) | Input H2 closed, burner lockout | yes |
| 25 | W25 | 107 | condensate lifting unit alarm, float switch tripped | Condensate lifting unit alarm (float switch) | — |
| 27 | W27 | 107 | combustion chamber pressure sensor | Combustion-chamber pressure sensor fault | — |
| 28 | W28 | 107 | system water pressure sensor or return sensor | System pressure or return sensor fault | — |
| 30 | F30 | 111 | flow sensor | Flow sensor fault | different (gas: limiter sensor) |
| 31 | F31 | 111 | flue gas sensor | Flue gas sensor fault | yes |
| 33 | W33 | 107 | outside sensor | Outside sensor fault | yes |
| 34 | W34 | 107 | hot-water sensor (B3) | Hot-water sensor fault (B3) | yes |
| 35 | W35 | 107 | hot-water draw-off sensor (B12) | Hot-water draw-off sensor fault (B12) | different (gas: flow sensor) |
| 36 | W36, F36 | 107, 111 | system pressure too low (W: parameter 39; F: below 0.5 bar) | System water pressure too low | yes |
| 37 | F37 | 111 | fresh-air intake sensor | Fresh-air sensor fault | different (gas: return sensor) |
| 38 | F38 | 111 | buffer sensor (B10) | Buffer sensor fault (B10) | different (gas: flue gas pressure switch) |
| 39 | F39 | 111 | buffer or hydraulic separator sensor (B11) | Buffer or hydraulic separator sensor fault (B11) | close (gas: W39 separator sensor) |
| 41 | F41 | 111 | flue gas damper does not switch | Flue gas damper does not switch | different (gas: leaking gas valve) |
| 42 | W42 | 107 | no control signal for the circulating pump | No control signal for the pump | — |
| 43 | W43, F43 | 107, 111 | W: fan speed in the second stage not reached; F: fan speed not reached | Fan speed not reached | yes (gas: F43 only) |
| 44 | F44 | 111 | fan rest position faulty | Fan rest position faulty | yes |
| 47 | F47 | 111 | ignition faulty | Ignition faulty | different (gas: W47 gas pressure) |
| 50 | F50 | 111 | electronic fault | Electronic fault | — |
| 51 | F51 | 111 | boiler data transmission error | Boiler data transmission error | close |
| 52 | F52 | 111 | data transmission to the burner faulty | Data transmission to the burner faulty | close |
| 53 | F53 | 111 | supply voltage or mains frequency out of tolerance | Supply voltage or mains frequency out of tolerance | close (gas: voltage only) |
| 54 | F54 | 112 | electronic fault | Electronic fault | yes |
| 55 | F55 | 112 | memory fault | Memory fault | different (gas: reset too often) |
| 56 | F56 | 112 | component test negative (also an earth leak of the oil pump motor or the first-stage valve coil) | Component test failed | — |
| 57 | F57 | 112 | communication between the board WCM-OB-CPU and the panel WCM-OB-CUI | Automat/control panel communication | yes |
| 58 | F58 | 112 | reset key faulty | Reset key faulty | — |
| 59 | F59 | 112 | internal communication fault | Internal communication fault | — |
| 60 | F60 | 112 | data transmission error of the board WCM-OB-CPU | Automat data transmission error | — |
| 61 | W61, F61 | 108, 112 | BCC coding key not in place | BCC coding key missing | — |
| 62 | F62 | 113 | BCC data error | BCC data error | — |
| 63 | F63 | 113 | data differ, wrong BCC key | Data differ, wrong BCC key | — |
| 64 | F64 | 113 | data transfer not completed | Data transfer failed | — |
| 65 | F65 | 113 | data transfer not completed (Enter not pressed within 8 s), or wrong BCC key | Data transfer failed or wrong BCC key | — |
| 70 | F70 | 113 | no release of the oil preheating | No oil preheating release | — |
| 80 | W80 | 108 | communication with the system manager or the WCM-Sol | No communication with the system manager or WCM-Sol | close (gas: manager only) |
| 81 | W81 | 108 | communication with room unit WCM-FS#1 | No communication with room unit WCM-FS#1 | yes |
| 82 | W82 | 108 | communication with EM#2 or WCM-FS#2 | No communication with EM#2 or WCM-FS#2 | close (gas: EM#2 only) |
| 83 | W83 | 108 | communication with EM#3 or WCM-FS#3 | No communication with EM#3 or WCM-FS#3 | close |
| 84 | W84 | 108 | communication with EM#4 or WCM-FS#4 | No communication with EM#4 or WCM-FS#4 | close |
| 85 | W85 | 108 | communication with EM#5 or WCM-FS#5 | No communication with EM#5 or WCM-FS#5 | close |
| 86 | W86 | 108 | communication with EM#6 or WCM-FS#6 | No communication with EM#6 or WCM-FS#6 | close |
| 87 | W87 | 108 | communication with EM#7 or WCM-FS#7 | No communication with EM#7 or WCM-FS#7 | close |
| 88 | W88 | 108 | communication with EM#8 or WCM-FS#8 | No communication with EM#8 or WCM-FS#8 | close |
| 89 | W89 | 108 | remote temperature control (setpoint signal) failed | Remote temperature control failed | close (gas: names input N1) |

55 numbers: 27 warning codes W and 37 fault codes F, 9 numbers with both letters. Where the meaning is the same as on the WTC-GB,
the four labels of `wtc-gb-faults` are reused word for word (15, 16, 21, 22, 23, 24, 31, 33, 36,
43, 44, 54, 57; 50 takes the label of 54; 34 adds "(B3)"); the others are new.

## Open

- The label of the scheme `wtc-ob` (a scheme carries no status) was shown to the owner with the
  list but is not named in the acceptance. The de and nl labels were accepted with the list; no
  German or Dutch reader has read them (`status.languages`).
- Bit 7 set = F rests on the phases of the 18-B's history, not on a panel. A fault read on a
  panel and in the bytes at once would settle it.
- The WTC-OB 45 has its own manual (83313905); not compared, so the list is not claimed for it.
- On an oil installation the gas list stays attached to the WCM fault logs (`ErrorCode` of
  `em1`, `fs1`, `fs2`, `fs3`, `ErrorStatus` of `ka`): a boiler code relayed there would be read
  in `wtc-gb-faults` (F41 as a leaking gas valve). Not changed here: whether a WCM log carries
  the oil automat's number unchanged is not known; it needs a relayed oil fault seen on the bus,
  or a choice of list per installation.
