# Boiler status `50 0a`, byte 6 (`fluegastemp`): half degrees, and probably not the flue gas

## What

Byte 6 of the status telegram `50 0a` (13 data bytes), field `FlueGasTemp`, type `temp0` (`UCH`,
whole degrees Celsius) in every model that decodes the telegram: `Status` of
`src/wolf/wtc_inc.tsp` (`KaStatus` of the broadcast file, `ka/Boiler1Status`, `ka/Boiler2Status`),
`Status` of `15.w.ka.tsp` (the broadcast under a system manager) and `Status` of
`08.w.ob.HW5103.tsp` (the WTC-OB's broadcast). Up to 3.0.2 it is whole degrees without any read behind the type
([third-party-forum-and-repositories.md](third-party-forum-and-repositories.md), section 3).

Two questions: the scale (whole or half degrees) and whether the byte is the flue gas at all.

**Finding.** The scale is very probably half degrees, like the flow and hot-water bytes of the
same telegram (`D1C`). The byte is very probably **not** the boiler's flue gas sensor: boilers
whose flue gas sensor works send `ff` in it, firing or not; it carries a value only on
installations with a storage or buffer tank, and the one value compared with a display matches
a display named "Calorifer", the word this project uses for a buffer or storage tank
([terms.md](terms.md)).

**Decision (2026-12-16).** The owner chose proposal 1 below: from 3.1.0 byte 6 is `storagetemp`,
type `D1C` (half degrees), label "Storage tank temperature", in every model of the telegram
(`KaStatus`, `ka/Boiler1Status`, `ka/Boiler2Status`, `ka/Status`, `ob/Status`), without
`renamed_from` ([terms.md](terms.md)). The files of the WTC-A series that 3.1.0 adds take the
same telegram as `ga12/Status` and `ga315/Status` (model `GasAStatus`), with the same field; the
telegram compared with the display (`60`, "Calorifer 48.0") is a fixture of `ga315/Status`, the
message that boiler's installation decodes from 3.1
([wtc25a-sw0315-third-party-reads.md](wtc25a-sw0315-third-party-reads.md)).

## How it was established

Read only. Nothing was sent to any bus for this record.

### 1. This installation: the flue gas sensor works, the byte is always `ff`

- **Live read, 2026-12-16 about 12:12 (local time)**, the MQTT bridge's retained topics
  (subscriptions only): `bc1/state` and `bc2/state` both read `FlueGasTemp` 49 (`Temperatures`,
  RAM `0x63`, i31, [bc-live-values.md](bc-live-values.md)), flow 64 and 63 °C, return 59 °C,
  burners off. `ka/state` published at 12:13:06: `fluegastemp` not available (`ff`) in
  `Boiler1Status`, `Boiler2Status` and `Status`. A flue gas of 49 °C is neither `ff` nor
  `31` (49 whole) nor `62` (49.0 in half degrees).
- **Ten days of telegrams**, the export of 2026-11-09 15:17 to 2026-11-19 15:37 already used by
  [boiler-status-demand-bits.md](boiler-status-demand-bits.md) (kept outside the repository).
  Every complete `50 0a` telegram counted by source, byte 6:

  | Source → target | Telegrams | Byte 6 `ff` | Other |
  |---|---|---|---|
  | `03` → `10` (boiler 1) | 28 528 | 28 527 | 1, the garbled telegram that record excludes (status `invalid`, bytes shifted) |
  | `13` → `10` (boiler 2) | 28 593 | 28 593 | 0 |
  | `f1` → `fe` (the manager's broadcast) | 85 537 | 85 537 | 0 |

  The boilers fired 647 times in these days (same record) and their flue gas sensor reads i31
  on the panel ([on-site-displays-2026-11-29.md](on-site-displays-2026-11-29.md): 62, then 41);
  the byte never left `ff`. No storage or buffer sensor is fitted at either boiler (hot water
  byte 7 is `ff` too).

### 2. Other installations with a working flue gas sensor send `ff`

| Installation | Source | Flue gas known to work | Byte 6 | Tank at the boiler |
|---|---|---|---|---|
| WTC 25-A, automat `0315` | [second-installation-ebus2mqtt.md](second-installation-ebus2mqtt.md) | i31 39 °C, read by its owner through a display slot | `ff` in all samples, firing included | no hot water at that boiler |
| WTC 45-A | [wtc45a-third-party-data.md](wtc45a-third-party-data.md) | its owner's files read the flue gas from register `0x0145` (SIN / 10) | `ff` in all 357 telegrams, 184 of them firing | none |
| WTC 32 (ebusd#1814) | [upstream-issues-third-party-data.md](upstream-issues-third-party-data.md) | not read; every WTC has the sensor (fault F31) | `ff` in all 39, firing at 30 to 100 % load included | none (hot water `ff`) |
| WTC-OB 35-B, automat `0520` / `5103` | [wtc-ob-third-party-reads.md](wtc-ob-third-party-reads.md); comment of `ob/Status` | its owner reads the flue gas (i31) from register `0x0145` | `ff` in every telegram of 13 days | not known |
| WTC 15-A (ebusd#178) | same | not read; the WTC 15-A to 32-A has a flue gas sensor NTC 5 kΩ (83053005, p. 12) | `ff` in both telegrams, **firing at 84 and 32 % load** | yes: hot water 54.0 °C |

A flue gas sensor that is fitted and read sends nothing in this byte, on five boiler series (gas and oil)
and at least four automat families, burner firing or not. The WTC 15-A of #178 also shows that a
hot-water tank alone does not fill it.

### 3. Installations that send a value

| Installation | Byte 6 | Whole degrees (3.0.2) | Half degrees | Context |
|---|---|---|---|---|
| WTC 25-A automat `0315`, with a WRSol solar module and a 900 l solar tank (`aghulas/weishaupt-ebus#8`, 2026-12-16) | `60` | 96 °C | **48.0 °C** | burner off, flow 39.0, hot water 52.0; the owner's panel at the same time: "Calorifer 48.0", "warm water 52.0", "boiler 39" |
| WTC 15-A K-PEA (forum, msg1369309) | `38` | 56 °C | 28.0 °C | burner off, flow 52.0; the poster reads "mostly about 26 to 28 °C", and it rises in the afternoon with the burner off |
| not named (forum, msg1330261; the poster asks for solar data) | `50` | 80 °C | 40.0 °C | burner off, flow 41.0 |
| not named; the same account names a WTC25 elsewhere (ebusd#311) | `78` | 120 °C | 60.0 °C | burner off just after a hot-water load, flow 85.0, hot water 54.0 |

The full telegram of `aghulas/weishaupt-ebus#8` (`f1` → `fe`, `50 0a`), data after the length
byte, 2026-12-16:

| Data | Decoded (byte 6 in half degrees) | Panel at the same time |
|---|---|---|
| `01 00 07 00 00 4e 60 68 00 0b f6 0b 08` | phase 0, load 0, flow 39.0, byte 6 48.0, hot water 52.0, outside 11.0, weighted 11.96, setpoint 8 | boiler 39, Calorifer 48.0, warm water 52.0, outside 11.0 |

Against the scale:

- **Whole degrees** gives 96 °C, 56 °C, 80 °C and 120 °C with the burner off, every time above
  the flow temperature; 120 °C is exactly the flue gas safety switch-off P33 (83053005, p. 43),
  which the boiler would treat as a fault (W16), not show after an ordinary hot-water load.
- **Half degrees** gives 48.0, 28.0, 40.0 and 60.0 °C, every time at or below the flow
  temperature, and in the one case with a display it is the displayed value to the tenth.

Against the name:

- The only display match is named "Calorifer". In this project's terms a calorifier is a
  buffer or storage tank (`stock tampon`, `Puffer`, [terms.md](terms.md)); that installation
  has a 900 l solar tank and a solar module.
- A value that rises in the afternoon with the burner off fits a solar-heated tank, not a flue.
- The WTC 15-A to 32-A has two optional buffer sensors, B10 (buffer top) and B11 (buffer bottom
  or hydraulic separator), shown as info values I38 and I39 on variants P1 to P3 only
  (83053005, p. 21 and p. 40, sections 7.6.5 and 7.6.6, p. 52). A byte that is `ff` unless such
  a sensor is fitted is what section 2 shows. The eBUS / Modbus gateway's register list for each
  WTC has a flue gas register (131) and a buffer B11 / decoupler register (139) (83272304,
  p. 44); it does not say which status byte carries which.

### 4. A firing broadcast with a value (2026-12-23)

A WTC-60 (automat 12.00) firing for heating sent byte 6 from 37.0 to 43.0 °C in half degrees over
150 s while its flue gas (i31) stayed at 32 to 33 °C
([wtc60-sw1200-third-party-log.md](wtc60-sw1200-third-party-log.md)). So the byte is not the flue
gas, also when the burner runs. There it moves with the flow temperature, up to 2 K above byte 5,
like a sensor in the flow or at a hydraulic separator rather than in a tank: which sensor stays open.
Its owner has a hydraulic separator (2026-12-24). On this boiler the separator sensor is B11, shown
as i39 (83240704, p. 45), so i39 read beside byte 6 would settle it for this installation.

## Equipment

- Test site: two WTC-GB 250 condensing boilers, automats `1104` / `0501`, under a WCM-KA system
  manager (software 66.18); no buffer or storage sensor at the boilers.
- Third party, as listed in the tables, each as its owner or poster states it.

## Date

2026-12-16 (live read about 12:12, records and manuals read the same day); telegram export of
2026-11-09 to 2026-11-19.

## Not verified

- **Which sensor the byte is.** Buffer top (B10, I38), buffer bottom (B11, I39), a hydraulic
  separator, or a solar tank reported by another device: not established. Only one value was
  compared with a display, and which device and screen show "Calorifer" there is asked on
  `aghulas/weishaupt-ebus#8`, not answered.
- **The scale**, from one display match and three plausibility arguments. A second display
  match, or a firing broadcast in which byte 6 stays near the tank temperature while i31 rises,
  would settle both questions at once.
- Whether the four installations of section 3 have a B10 / B11 sensor: two have a solar tank by
  their owner's word, the others are not known.
- **A value above the flow temperature (FHEM topic 61017, post #191, 2025-02-16).** One
  installation's decoded status line, from the older third-party files, shows byte 6 at 44.0 °C
  (raw `0x58`) with the burner off and the flow at 37.0 °C. The installation is a WTC 32-A with a
  WCM-EM 2.1 and a WCM-FS 2.0, and has no hot-water sensor at the boiler. That goes against the
  argument above that the value always stays at or below the flow. A tank or buffer warmer than a
  cooling boiler fits a storage sensor; a flue gas value would be odd with the burner off. It is
  one line with no display comparison.
- On the WTC-GB of this site, whether the byte would carry the decoupler sensor if one were
  wired to the boiler: here the decoupler is read by the manager.

## Proposals for the owner

1. **One breaking change, scale and name together**, in 3.1 or later: retype byte 6 `D1C`
   (half degrees) and give it a neutral name and label for a storage or buffer temperature, in
   every model of the telegram (`KaStatus`, `ka/Boiler1Status`, `ka/Boiler2Status`, `ka/Status`;
   `ob/Status` too, or left as it is since that boiler never fills the byte), with a plain notice line. Name and label are the owner's call ([terms.md](terms.md)).
2. **Or keep 3.0.2's field and wait** for the firing broadcasts asked on `#8`, with a known limit
   in the notice meanwhile: "the value named flue gas in the boiler status is not the flue gas;
   the flue gas is `FlueGasTemp` of the boiler (i31)".
3. Not proposed: retyping to half degrees under the name `fluegastemp`. Users would see a flue
   gas of 48 °C coming from a tank.
