# HcMode — layout of the room controller's part (50 14), shifted by one byte

## What

The master part of `HcMode` (`50 14`, seven bytes, from a room unit WCM-FS to its heating
module) was defined up to 3.4.0 as: flag byte, `SupplyHCSetTemp` `D2B` (bytes 1–2), `RoomTemp`
`D2B` (bytes 3–4), flag byte with `DHW`, one byte ignored. It is:

| Byte | Content | Type in the definition |
|---|---|---|
| 0 | flags, `Heating` bit 1 | unchanged (`Ukn1_1` … `Ukn1_8`, `Heating`) |
| 1 | `00` in every telegram seen; not interpreted | `IGN` (`ign1`) |
| 2–3 | `SupplyHCSetTemp`: whole degrees, then the fraction in 1/256 (a `D2B` in big-endian order) | `SIR` with divisor 256 (`temp2r`) |
| 4 | `RoomTemp`: signed whole degrees, `9c` = -100 when the room unit sends none | `SCH` (`rtemp0s`) |
| 5 | flags, `DHW` bit 3 | unchanged (`Ukn2_*`, `DHW`) |
| 6 | `ff` in every telegram of this project; not interpreted | `IGN` (`ign2`) |

The old layout read byte 3, the fraction of the setpoint, as the fraction of the room
temperature: setpoints came out truncated to whole degrees, room temperatures with a fraction
they do not have, and a room unit without room temperature as "about -100" with a varying
fraction (the -99.2 to -99.9 of [em-hcmode.md](em-hcmode.md), addition of 2026-12-16).

## How it was established

**Our own reads (test site).** On 2026-11-17 the three room units' own registers were read
with `50 22` in the same snapshot as their `50 14` telegrams
([room-units-reads.md](room-units-reads.md), [heating-modules-reads.md](heating-modules-reads.md));
at 17:56 and 18:03 the same day the third unit was read again, before and after its setback
([modules-programs.md](modules-programs.md)). Bytes 2–4 of the master part beside the
registers `SupplyHCSetTemp` (`04 00`) and `RoomTemp` (`11 00`) of the same unit:

| Unit, time | Bytes 2–4 | Setpoint, new layout | Setpoint, old layout | Register `SupplyHCSetTemp` | Room, new | Room, old | Register `RoomTemp` |
|---|---|---|---|---|---|---|---|
| `35` (master `30`), 2026-11-17 16:57 | `2a 4d 1c` | 42.30 | 42.0 | 42.3 | 28 | 28.3 | 28.2 |
| `75` (master `70`), 2026-11-17 16:57 | `2b 00 1c` | 43.00 | 43.0 | 43.0 | 28 | 28.0 | 28.2 |
| `f5` (master `f0`), 2026-11-17 16:57 | `2b cd 1c` | 43.80 | 43.0 | 43.8 | 28 | 28.8 | 28.4 |
| `f5`, 2026-11-17 17:56, before setback | `2b cd 1c` | 43.80 | 43.0 | 43.8 | 28 | 28.8 | — |
| `f5`, 2026-11-17 18:03, after setback | `13 66 1c` | 19.40 | 19.0 | 19.4 | 28 | 28.4 | — |

The fraction byte equals the tenth of the setpoint register in the five rows; with the old
layout the setpoint loses it and the room temperature, which the register gives as 28.2 to
28.4, reads 28.0 to 28.8. The `05 07` broadcast of the same units points the same way: `f0`
sends 45.81 to the cascade beside a setpoint of 43.80 to its module (`dd 02` against
`2b cd`; 2.0 K above it, as `75` with 45.0 and 43.00), 21.4 after the setback beside 19.40.

**Third-party telegrams.** Each one fits the new layout, and the room byte of a room unit
without room temperature is exactly `9c`:

| Source | Master part | New layout | Old layout | Same capture |
|---|---|---|---|---|
| [wtc45a-third-party-data.md](wtc45a-third-party-data.md) (gas WTC 45-A, WCM-FS only) | `03 00 1f b3 9c 00 ff` | 31.70, room -100 | 31.0, room -99.3 | `05 07` demand 31.69 |
| same | `03 00 23 cd 9c 00 ff` | 35.80, room -100 | 35.0, room -99.2 | `05 07` demand 35.81 |
| FHEM forum, topic 61017, [msg1334012](https://forum.fhem.de/index.php/topic,61017.msg1334012.html) (WTC-32A, WCM-EM 2.1, WCM-FS 2.0) | `03 00 2a 4d 9c 00 ff` | 42.30, room -100 | 42.0, room -99.7 | module flow 40.2 |
| [aghulas/ebusd-configuration#3](https://github.com/aghulas/ebusd-configuration/issues/3), 2026-12-17 (WTC 15-A, automat 03.15, WCM-FS) | `03 00 23 80 11 00 5a` | 35.50, room 17 | 35.0, room 17.5 | the reporter's own reading: 35.5 and 17 |

**Proof in ebusd.** The ebusd of `scripts/check.sh` without a bus, loaded with the lot files
compiled from the corrected definition, decodes the four telegrams of the fixtures
([fixtures.toml](fixtures.toml), blocks `em-hcmode`) to the values of the table in
[em-hcmode.md](em-hcmode.md), addition of 2026-12-18; step 7 of `scripts/check.sh` checks them
at every run. The type `SIR` with divisor 256 compiles to `SIR,256` in the CSV
(`supplyhcsettemp,m,SIR,256,,°C`; `roomtemp,m,SCH,,,°C`). A diagnostic run, not a fixture (the
forum post has no licence): the complete forum exchange above, master part and answer, decodes
with the same ebusd to `supplyhcsettemp` 42.3, `roomtemp` -100, `supplyhctemp` 40.2,
`outsidetemp` -100.0.

## What changes for a reader

- Names and positions of the fields that carry a value are the same (`SupplyHCSetTemp`,
  `RoomTemp`, `Heating`, `DHW`, the `Ukn*` bits and the whole answer part); the CSV types of
  the two temperatures change (`D2B` → `SIR` divisor 256, `D2B` → `SCH`).
- `SupplyHCSetTemp` gains its fraction (42.0 → 42.3); `RoomTemp` loses one it never had
  (28.8 → 28) and reads exactly -100 when the room unit sends none. The metadata keeps
  `absent_below = -50.0` on `roomtemp`, which -100 satisfies.
- The unanswered `50 14` to `50` (a room unit without module) is still refused with
  "invalid position": the answer part is missing, which no layout of the master part changes.

## Equipment

Test site: three Kromschröder WCM-FS room units (SW=2726) at `35`, `75`, `f5`, two WCM-EM heating
modules (SW=7203) at `51`, `52`, the system manager's own circuit at `50`. Third parties: see
the table.

## Date

Telegrams of 2026-11-17 (registers beside them) and 2026-11-16 / 2026-11-18 (fixtures), test site; the layout established 2026-12-18 from them
and from the third-party telegrams above.

Closed 2026-12-18: the room temperature is **truncated** to whole degrees, not rounded. The test
site's registers (28.2 to 28.4 for a byte of 28) allowed both; the WTC 15-A's room unit sent
17.8, 17.6, 15.9 and 16.7 as 17, 17, 15 and 16
([wtc15a-sw0315-third-party-data.md](wtc15a-sw0315-third-party-data.md), section 3).

## Not verified

- Byte 6: `ff` on the test site and on the WTC 45-A. The WTC 15-A of
  [#3](https://github.com/aghulas/ebusd-configuration/issues/3) sends `5a` by day and `3c` at
  night, switching at the edges of the room unit's time program, where its hot-water setpoint is
  45 and its night setpoint 30: twice the hot-water setpoint in force
  ([wtc15a-sw0315-third-party-data.md](wtc15a-sw0315-third-party-data.md), section 3). Kept
  `IGN`, with a comment in the definition: no telegram ebusd decodes shows a value other than
  `ff` (an unanswered `50 14` is refused), and clients read the fields by position.
- Byte 1: `00` everywhere; meaning not known.
- No room temperature below 0 or setpoint below 0 was seen: the signed types follow from
  `9c` = -100.
