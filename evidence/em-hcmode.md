# em — room-controller / heating-module exchange (HcMode)

## What

Each heating module (EM) exchanges with its room controller using `PBSB = 50 14`. The room
controller sends the first part (requested flow setpoint, room temperature, heating/DHW flags),
the module answers with the second (operating mode, pump/valve flags, actual flow, outside,
boost, min/max flow). Modelled passively as `HcMode` (`src/wolf/wtc_inc.tsp`), wired per module:

| circuit | QQ (controller) | ZZ (module) | file |
|---|---|---|---|
| em1 | 30 | 50 | `src/wolf/50.w.em1.tsp` |
| em2 | 70 | 51 | `src/wolf/51.w.em2.tsp` |
| em3 | f0 | 52 | `src/wolf/52.w.em3.tsp` |

## How it was established

Live bus, passive capture (ebusd `grab result all`). Exchange for em1 (`QQ=30 → ZZ=50`,
`PBSB=5014`), master part then slave answer, trimmed:

```
master: 01 00 31 4d 1b 08 ff
slave : 00 00 00 80 00 0b 04 a4 10
```

Decoded (slave part): `OutsideTemp` (D2B) = `00 0b` = **11.0 °C**, matching the register reads
and the boiler status captured the same session; `SupplyHCTemp` = `00 80` = the no-sensor
sentinel on this module. On em2 the opposite holds (`SupplyHCTemp` = `4d 32` = 50.3 °C,
`OutsideTemp` sentinel), which is consistent with different sensors wired per module and
confirms the field offsets either way.

Toolchain: `tsp compile`, `tsp format --check`, `ebusd --checkconfig` all clean (0 errors).
`ZZ` comes from each file name (50/51/52).

## The three exchanges, with their source (2026-11-18)

Passive capture of 2026-11-18, 10:25 (ebusd `grab result all`, nothing sent), one exchange
per heating circuit; master part, then slave answer after its length byte:

| circuit | QQ → ZZ | master part | slave answer |
|---|---|---|---|
| em1 | `30` → `50` | `01 00 06 4d 17 08 ff` | `00 00 00 80 00 0b 04 a4 10` |
| em2 | `70` → `51` | `01 00 05 e6 17 08 ff` | `00 00 00 19 00 9c 04 96 10` |
| em3 | `f0` → `52` | `03 00 1b b3 17 00 ff` | `00 01 cd 19 00 9c 02 96 10` |

By the layout above: em1 has no flow sensor (`00 80`, not available), outside 11.0 °C
(`00 0b`), boost 2.0 K, flow limits 82.0 and 8.0 °C; em2 has a flow temperature of 25.0 °C
(`00 19`), boost 2.0 K, limits 75.0 and 8.0 °C; em3 a flow temperature of 25.8 °C (`cd 19`),
boost 1.0 K, the same limits. The modules `51` and `52` have no outside sensor and send
`00 9c` there: -100.0 as a signed value with a fraction byte, the "no sensor" value of this
family ([ka-reads.md](ka-reads.md), `18 fc` on a register), not the eBUS replacement value
`00 80` that the note of 2026-11-16 above calls a sentinel.

**Finding: ebusd does not decode the exchange of `51` and `52`.** The field `OutsideTemp` of
the answer is defined with the range of its type (-50 to 127 °C, written into the CSV by the
compile option `withMinMax`). Fed with the two telegrams above, without a bus, the ebusd of
`scripts/check.sh` loaded with the lot files logs `unable to parse update-read em2 HcMode …:
ERR: argument value out of valid range` (the same for em3), and `read -c em2 HcMode` returns
that error; a single field other than the outside temperature can still be read
(`read -c em2 HcMode supplyhctemp` gives 25.000). The exchange of `50`, whose outside
temperature is a real value, decodes. On an installation whose module has no outside sensor,
`em2/HcMode` and `em3/HcMode` therefore give an error in place of their values (checked on
the CSV of release 0.4.3). Corrected in lot A the same day, next section.

## Correction: a type without range for the outside temperature (2026-11-18)

**Why ebusd refused.** The answer part of `HcMode` had `OutsideTemp: temp2`. `temp2` is the
shared template of the official configuration: `D2B` (signed, one fraction byte) in °C with
the range -50 to 127 and a step of 0.5, which the compile option `withMinMax` writes into the
CSV (`-50-127:0.5`). ebusd checks a decoded value against the range of its field and, when
one field fails, gives the error for the whole message. What the three modules send in that
field:

| circuit | bytes | as `D2B` | within -50 to 127 |
|---|---|---|---|
| em1 (`50`) | `00 0b` | 11.0 | yes |
| em2 (`51`) | `00 9c` | -100.0 | no |
| em3 (`52`) | `00 9c` | -100.0 | no |

`00 9c` is not the replacement value of the type (`00 80`, which ebusd prints as `-` and
which em1 sends as flow temperature): it is an ordinary value of `D2B`, the -100.0 this family
answers for a temperature whose sensor is not fitted ([ka-reads.md](ka-reads.md): the same
modules answer `18 fc`, -100.0 in signed tenths, to a register read of the outside
temperature). No type of ebusd can turn it into "not available"; the definition can only stop
refusing it.

**The change.** In `src/wolf/wtc_inc.tsp` (lot A) the field has a type of its own,
`otemp2`: `D2B` in °C without range, the counterpart of `otemp10` that the register reads
already use for the same reason. The comment of the field says that -100.0 means a module
without outside sensor. Only this field changes: the other temperatures of the exchange keep
`temp2` (no value outside its range was seen on them), and so does the status broadcast of
the boilers. In the compiled CSV the field loses its range and gains the sentence in its
comment, in the three files `50.w.em1`, `51.w.em2`, `52.w.em3`; name, position and type
(`D2B`) are the same, so a value read before reads the same.

**Proof.** The three exchanges of the table above ("The three exchanges"), injected into the
ebusd of `scripts/check.sh` started without a bus and loaded with the lot files compiled from
the corrected lot A, then read back (`read -v -c <circuit> HcMode`):

| circuit | flow | outside | boost | max | min |
|---|---|---|---|---|---|
| em1 | `-` (not available) | 11.000 | 2.0 | 82.0 | 8.0 |
| em2 | 25.000 | -100.000 | 2.0 | 75.0 | 8.0 |
| em3 | 25.801 | -100.000 | 1.0 | 75.0 | 8.0 |

em1 reads what it read before the change; em2 and em3, refused before, decode to the values
the layout gives. The two readings are in [fixtures.toml](fixtures.toml) with their values
(case `no-sensor`) in place of the error, and step 7 of `scripts/check.sh` decodes them at
every run.

**What a reader of the value must know.** -100.0 is a number like any other in the telegram:
an interface has to treat it as "no sensor", as it does for the -40 of a boiler without
outside sensor. Not established: whether a module with a sensor can send a value below -50
(the reason no lower bound was put back), and whether the same -100.0 can appear in the
other temperatures of the exchange.

## Equipment

Kromschröder WCM-FS heating modules (room units) on eBUS, `MF=Kromschröder`, three modules.

## Date

2026-11-16; the three exchanges with their source, the finding and the correction on
2026-11-18.

## Not verified

- The `Ink*` and `Opmode_*` bit fields are named but not interpreted.
- `BoilerMCBoostTemp`, `SupplyHCMaxTemp`, `SupplyHCMinTemp` were seen at a single operating
  point only.
- Modelled passively (observed), not actively polled, to stay read-only towards the system.

## Addition of 2026-11-20 — field names in 0.6.0

The bits not interpreted keep their positions and types and take the scheme `Ukn<byte>_<bit>`
of `Boiler1Status`: `Ink1_n` → `Ukn1_n`, `Ink2_n` → `Ukn2_n` (the two flag bytes the room
controller sends), and `Opmode_4` … `Opmode_7` → `Ukn3_4` … `Ukn3_7`: they are bits 3 to 6 of
the answer's flag byte that holds `Pump`, `ValveClosing`, `ValveOpening`, not bits of the byte
`Opmode`, which their former name suggested. No meaning is claimed for any of them. Lot G,
`kromschroeder: unknown bits of HcMode named Ukn<byte>_<bit>`; the metadata gives each its former
name (`renamed_from` on the field).

## Addition of 2026-12-16 — a room unit that sends no room temperature

**What other installations show.** The room unit sends about -100 in the room-temperature
field of the master part (bytes 4–5, `D2B`), and ebusd refuses the whole message for it, as it
refused the outside temperature of a module without outside sensor (above). Two sources, both
third-party, no bus read of this project:

| Source | Equipment | Exchange | Room temperature as `D2B` |
|---|---|---|---|
| [wtc45a-third-party-data.md](wtc45a-third-party-data.md): public log, MIT licence, 2026-10-22, 1 080 telegrams | gas WTC 45-A, room unit WCM-FS, no module | `30 50 50 14 07 03 00 1f b3 9c 00 ff`, also `cd 9c`, `1a 9c`; never answered | -99.3, -99.2, -99.9 |
| FHEM forum, topic 61017, [msg1334012](https://forum.fhem.de/index.php/topic,61017.msg1334012.html) | WTC-32A, WCM-EM 2.1, WCM-FS 2.0 | `70 51 50 14 07 03 00 2a 4d 9c 00 ff / 09 00 01 33 28 00 9c 04 96 10` | -99.7 |

The fraction byte differs from telegram to telegram, so the value is about -100, never exactly
-100.0 as the outside temperature of the modules. Whether these room units have no room
sensor, have it switched off, or send this value for another reason, the sources do not say.

**The change.** In `src/wolf/wtc_inc.tsp` the field `RoomTemp` of `HcMode` takes the type
`otemp2` of `OutsideTemp` (`D2B` in °C without range), and its comment says that it reads about
-100 when the room unit sends none. In the compiled CSV the field loses its range
(`-50-127:0.5`) and gains the sentence, in `50.w.em1`, `51.w.em2`, `52.w.em3`; name, position
and type (`D2B`) are the same, so a value read before reads the same. Translations of the
comment in French, German and Dutch.

**Proof.** Diagnostic runs, not fixtures: the ebusd of `scripts/check.sh` (`v26.1-weishaupt.2`)
without a bus, loaded with the root files and the three `em` lot files, each telegram injected
and read back (`read -v -c <circuit> HcMode`, then `… HcMode roomtemp`), on a CSV compiled before
the change (`roomtemp` with the range -50 … 127) and on the CSV compiled with it:

| Telegram | Before | After |
|---|---|---|
| WTC-32A, `70 51 …` above (complete) | "argument value out of valid range" | decodes: roomtemp -99.699, supplyhcsettemp 42.000, supplyhctemp 40.199, outsidetemp -100.000 |
| WTC 45-A, `30 50 50 14 07 03 00 1f b3 9c 00 ff`, no answer | "argument value out of valid range" | "invalid position": the master part reads (roomtemp -99.301), the answer is missing |
| test site em1, `01 00 06 4d 17 08 ff` / `00 00 00 80 00 0b 04 a4 10` | roomtemp 23.301 | 23.301 |
| test site em2, `01 00 05 e6 17 08 ff` / `00 00 00 19 00 9c 04 96 10` | roomtemp 23.898 | 23.898 |
| test site em3, `03 00 1b b3 17 00 ff` / `00 01 cd 19 00 9c 02 96 10` | roomtemp 23.699 | 23.699 |

The three exchanges of the test site (table "The three exchanges", 2026-11-18) carry the room
temperatures 23.3 (`4d 17`), 23.9 (`e6 17`) and 23.7 (`b3 17`): every other field reads as
before too. Their readings in [fixtures.toml](fixtures.toml) now state `roomtemp`, so step 7 of
`scripts/check.sh` checks at every run that a normal room temperature reads unchanged.

**No fixture of the third-party telegrams.** The 45-A telegram is never answered (`50` is
absent on that installation): it cannot decode with any definition, and completing it with an
answer would be inventing one. The forum post has no licence, and fixtures are not taken from
such sources. Both stay above as citations.

**What a reader of the value must know.** About -100 is a number like any other in the
telegram; an interface should treat a room temperature below -50 as "none sent". The metadata
gives no `absent` value for `roomtemp`: `absent` is one exact value, and these vary.

**Decision.** Accepted by the owner on 2026-12-16 for 3.0.1, on the third-party telegrams
above.

**Read-only check on the test site (2026-12-16).** The log of the ebusd of the test site (last
5 000 lines, 09:38–09:40) shows no `HcMode` refused for range, and `em1`–`em3` decode with room
temperatures 24.0, 24.6 and 24.3 °C: the case does not occur on this installation, and normal
values are unchanged.

**Not verified.** On the test site the three room units send real room temperatures; the case
was not seen on this bus, and producing it would need a change to a room unit, which is not
done from here. Whether a room unit that does not send a room temperature has other fields of
the exchange that differ was not established.

## Addition of 2026-12-16 (3.0.2) — the metadata names the threshold

**Why.** The section above leaves the rule "a room temperature below -50 is none sent" to
each interface: `absent` names one exact value, and the room unit sends -99.2 to -99.9. The
integration 2.0.0 hard-codes the rule for `HcMode` `roomtemp`; the bridge 0.2.0 publishes the
number.

**The change.** A new optional key of the metadata, `absent_below` (contract
`docs/companion-contract.md`, "Fields"; `scripts/metadata.py`, `schemas/metadata.schema.json`,
`tests/test_absent_below.py`): a decoded value strictly below it means that no value was sent.
On the fork, `[fields.hcmode]` `roomtemp` takes `absent_below = -50.0`, so the field of `em1`,
`em2` and `em3` carries `"absent_below": -50.0` in the metadata file. Metadata only: the CSV is
unchanged.

**Why -50.** It is the lower bound the field had up to 3.0.0 (type `temp2`, -50 to 127); the
values a room unit sends without a room temperature are at about -100 (the table above), and
the room temperatures of the test site read 23.3 to 24.6 (the tables above and the check of
2026-12-16). No reading of this project or of the two sources lies between -50 and -99.

**Other fields with the same pattern (survey of the 3.0.1 metadata, 2026-12-16).** Fields in
°C without a lower bound, read for a value that varies around a "no value" level:

| Field | What is known | Key |
|---|---|---|
| `em1`–`em3` `HcMode` `roomtemp` | -99.2 to -99.9, two installations (above) | `absent_below = -50.0` |
| `em1`–`em3` `HcMode` `outsidetemp` | exactly -100.0 (`00 9c`) on two modules | `absent = -100.0`, unchanged |
| `ka`, `em2`, `em3`, `fs1`–`fs3` registers of signed tenths (`OutsideTemp`, `DHWTemp`, `DeCoupleTemp`, `PlateExchangerPrimaryTemp`, `SupplyHCTemp`, `OutsideMixedTemp`) | exactly -100.0 where read (the records of their entries) | `absent = -100.0`, unchanged |
| `bc1`, `bc2` temperatures | exactly -40 | `absent = -40.0`, unchanged |
| `fs1`–`fs3` `RoomTemp` (the room unit's own register) | the same quantity as `roomtemp`; on the test site real values only, no source for a room unit that has none | none: no evidence |
| `fs1`, `em2` `FloorDryingTemp`, `RoomThermostatTemp` | `0x8000`, the replacement value of `SIN`, which ebusd prints as `-` | none needed |

So the key is applied to `roomtemp` only. `fs1`–`fs3` `RoomTemp` is a candidate: a register read
of a room unit that sends about -100 in `HcMode` would show whether it answers the same there.

**Not verified.** As above: the case was not seen on the test site; the threshold rests on the
two third-party sources and the former range of the field.

## Addition of 2026-12-18 — the room controller's part was read one byte off

**What.** Bytes 1–4 of the master part are not two `D2B`: byte 1 is not interpreted, bytes 2–3
are the flow setpoint (whole degrees, then 1/256) and byte 4 the room temperature in signed whole
degrees. The proof, against the room units' own registers read in the same snapshot, and the
third-party telegrams are in [hcmode-layout.md](hcmode-layout.md). The two additions of
2026-12-16 above rest on the old layout: the "about -100, the fraction varies" of a room unit
without room temperature was the setpoint's fraction read as the room's; that room unit sends
exactly `9c`, -100. `absent_below = -50.0` stays on `roomtemp`.

The four exchanges of this record, read with the corrected definition (`read -v -c <circuit>
HcMode`, fixtures of [fixtures.toml](fixtures.toml)); the answer part is unchanged:

| Circuit, date | Master part | `SupplyHCSetTemp` new (old) | `RoomTemp` new (old) |
|---|---|---|---|
| em1, 2026-11-16 | `01 00 31 4d 1b 08 ff` | 49.3 (49.0) | 27 (27.3) |
| em1, 2026-11-18 | `01 00 06 4d 17 08 ff` | 6.3 (6.0) | 23 (23.3) |
| em2, 2026-11-18 | `01 00 05 e6 17 08 ff` | 5.9 (5.0) | 23 (23.9) |
| em3, 2026-11-18 | `03 00 1b b3 17 00 ff` | 27.7 (27.0) | 23 (23.7) |

The low setpoints of em1 and em2 go with their flag byte `01` (`Heating` off); em3, heating,
asks 27.7 for a flow of 25.8.

## Addition of 2026-12-23 — direction of `ValveOpening` and `ValveClosing` established

**Source.** The Home Assistant history of the test site from 2026-03-08 to 2026-05-10 (two saved
databases, recovered after a corruption, installation data, not versioned), read offline. The
fields were then decoded by the earlier hand-written CSV files
([old-csv-hypotheses.md](../docs/old-csv-hypotheses.md)), with the same names at the same
positions: bits 1 and 2 of the answer's flag byte. No bus read, no definition changed.

**Method.** Every passage of a bit to On is one movement. The flow temperature (`SupplyHCTemp`)
is compared with the setpoint (`SupplyHCSetTemp`) at its start, and with itself 30 s after its
end. For each edge of `Pump`, the first movement from 15 s before to 5 min after it is noted.
Movements without a flow value less than 10 min old are left out of the comparisons.

| | `ValveOpening` em2 | em3 | `ValveClosing` em2 | em3 |
|---|---|---|---|---|
| movements | 1 223 | 655 | 1 235 | 690 |
| flow below the setpoint at the start | 1 183 of 1 222 | 631 of 655 | 6 of 1 235 | 4 of 690 |
| flow afterwards: higher / lower | 998 / 179 | 475 / 121 | 254 / 935 | 133 / 518 |
| first movement after the pump starts | 125 | 53 | 1 | 3 |
| first movement after the pump stops | 1 | 0 | 111 | 60 |

The two bits were never On together (0 of 7 761 changes). Pump edges with no movement in the
window: 25 starts and 39 stops on em2, 31 and 27 on em3.

**Reading.** The module opens the mixer when the flow is below its setpoint and at the start of
heating, closes it when the flow is above and at the stop, and the flow follows. Both names are
right, on both modules. The flow does not follow every time: it also depends on the boiler
temperature and on the heat drawn.

**Not established.** Registers 86 and 87 of the modules (h019, h020), which the old files name
the same way: no read of them during a movement was found. In a third database (2026-06-14 to 2026-07-12) each
module shows 17 movements each way with no pump edge near them and no effect on the flow
(median 5 min open, 10 min closed); their reason is not known.
