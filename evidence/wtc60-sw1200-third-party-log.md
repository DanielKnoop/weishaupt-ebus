# WTC-60 (automat 12.00) with three mixed circuits: scan and bus log from its owner

## What

The scan table and a bus log of an installation described so far only by its public configuration
([third-party-search-2026-12-17.md](third-party-search-2026-12-17.md), section 1), given by its
owner on 2026-12-23 as [aghulas/weishaupt-ebus#18](https://github.com/aghulas/weishaupt-ebus/issues/18),
in answer to our questions. **Third-party data, read on another installation**, with the esp-ebus
firmware (no ebusd). Nothing was sent from here.

## Equipment

Gas boiler WTC-60, three mixed heating circuits (2, 3, 4) with a WCM-EM each, WCM-COM Home gateway,
no system manager. The adapter's own address is `ff`. From the owner's answer of 2026-12-24 on the
same issue: circuits 2 and 3 have a WCM-FS and feed radiators; circuit 4 is underfloor heating,
**has no WCM-FS** and is set through the web interface of the WCM-COM; the boiler has a hydraulic
separator, with the hot-water tank (own sensor) connected to it.

## How it was established

The log runs from 17:01:01 to 17:03:45, 2026-12-23, times as the adapter writes them. Its lines
give the telegram without check bytes, `request / answer`, each part with its length byte. They
were read with a script that groups them by source, target, service and register. The values below
are decoded by hand from the layouts of the definitions, and by ebusd for the rows that are
fixtures ([fixtures.toml](fixtures.toml)).

### Identification

From the owner's table (address, maker, identifier, software, hardware), with the raw `07 04`
answer where the log has it:

| Address | Table | Raw answer in the log |
|---|---|---|
| `08` | 50, `W<`, 1200, 0401 | `0a 50 57 3c 00 3c b5 12 00 04 01` (asked by `70`) |
| `f6` | 50, `WWST?`, 1200, 0401 | `0a 50 57 57 53 54 b5 12 00 04 01` (asked by `70`) |
| `51` | 50, `W`, 7203, ffff | `0a 50 57 03 00 08 00 72 03 ff ff` (asked by `70`) |
| `52`, `53` | 50, `W`, 7203, ffff | not in the log |
| `1c` | 50, `W`, 7203, ffff | not in the log |
| `75`, `f5` | 50, `W`, 2726, ffff | not in the log |
| `0c` | ff, ffff | not in the log |

`3c` in the answer of `08` is 60, the boiler's rating, as `2d` = 45 on the WTC 45-A.

`70` also announces itself by `07 04` broadcast, with **two** identifications 1.6 s apart:
`0a 50 57 03 00 08 40 72 03 ff ff` (a module, 72.03) and `0a 50 57 02 00 08 80 27 26 ff ff` (a room
unit, 27.26). The module of circuit 2 and its room unit both speak as master `70`.

### `1c` is not a room unit: circuit 4 has none (owner's word); module #4 answers there

The address `1c` was taken for a fourth room unit (`17` + 5,
[larger-cascades.md](larger-cascades.md), section 3). Its identification is that of the modules,
7203, not that of the room units at `75` and `f5`, 2726. What the log adds:

- `17` sends a heat demand to `f1` like `70` and `f0`, but no `50 14` to `53`, while `70` and `f0`
  send theirs to `51` and `52` every 20 s. A module that keeps its own circuit's settings has
  nobody to send them to.
- `70` announces a module identification too (above): a module can speak at its room unit's address.
- The owner's own text says two WCM-FS for three circuits, and the manual allows a module without a
  room unit (83277504, pp. 10, 13, 33, 40).

The owner confirmed on 2026-12-24 that circuit 4 has no room unit. So module #4 answers at `1c`
itself, for the registers a room unit would hold. The second log confirms it by the version register
("Second log" below). In the first log it answered two of them:

| Time | Request to `1c` | Answer data | Reading |
|---|---|---|---|
| 17:01:03 | `ff 1c 50 22 03 2c 04 00` | `52 01` | flow setpoint 33.8 (15 reads, all equal) |
| 17:01:38 | `ff 1c 50 22 03 08 12 00` | `fa 00` | room setpoint 25.0 (3 reads, all equal) |

### Register reads of the room units and modules

Sent by the adapter (`ff`). These are the first answers on record of a module at `53`.

| Time | Address | Request ID | Answer data | Value |
|---|---|---|---|---|
| 17:01:03 | `53` | `90 0f 00` | `17 01` | flow of circuit 4, 27.9 |
| 17:03:15 | `53` | `90 0f 00` | `4f 01` | 33.5, risen without a step back since 17:01:25 |
| 17:01:03 | `52` | `90 0f 00` | `d1 00` | flow of circuit 3, 20.9 |
| 17:01:01 | `75` | `09 12 01` | `0c 00` | operating mode 12, heating program 2 |
| 17:01:03 | `75` | `6c 6d 00` | `00 00` | presence 0 |
| 17:01:01 to 17:03:45 | `75` | `70 05 00` | `c8 00` | normal room temperature 20.0 |
| same | `75` | `58 08 00` | `a0 00` | setback room temperature 16.0 |
| same | `75` | `08 12 00` | `c8 00` | room setpoint in effect 20.0 |
| 17:01:03 | `f5` | `2c 04 00` | `a1 00` | flow setpoint of circuit 3, 16.1 |
| 17:01:10 | `f5` | `09 12 01` | `0b 00` | operating mode 11, heating program 1 |
| 17:01:01 to 17:03:45 | `f5` | `70 05 00` | `be 00` | normal room temperature 19.0 |
| same | `f5` | `58 08 00` | `a0 00` | setback room temperature 16.0 |

### Room unit to module (`50 14`)

| Time | From, to | Data | Answer data | Setpoint, room, flow |
|---|---|---|---|---|
| 17:01:09 | `70`, `51` | `03 00 2d 4d 13 00 64` | `00 05 66 1d 00 9c 04 82 10` | 45.3, 19, 29.4 |
| 17:02:49 | `70`, `51` | `13 00 2d 4d 13 00 64` | `00 05 b3 25 00 9c 04 82 10` | 45.3, 19, 37.7 |
| 17:01:12 | `f0`, `52` | `01 00 10 1a 12 00 ff` | `00 00 e6 14 00 9c 04 82 10` | 16.1, 18, 20.9 |

- **The layout of `HcMode` holds** ([hcmode-layout.md](hcmode-layout.md)): `10 1a` is 16.1, the
  flow setpoint register of `f5` at the same moment (`a1 00`); `e6 14` is 20.9, the flow register
  of `52` (`d1 00`). The heat demands sent to `f1` are 2.0 K above both setpoints (47.3 for 45.3,
  18.1 for 16.1), and 2.0 is the boost the module gives (`04`, half degrees).
- The module's upper and lower limits, `82` = 65.0 and `10` = 8.0, are the values `70` writes to it
  with `09 03` in the same log: `28 00` = `8a 02` (65.0) and `2b 01` = `50 00` (8.0).
- **Byte 6 is `64`** from `70`, 50.0 in half degrees, and `70`'s heat demand carries the same byte
  as its hot-water setpoint. It is `ff` from `f0`, whose demand has `ff` there too. A second
  installation where byte 6 is the hot-water setpoint in force.
- **Byte 0, bit 4** (`03` to `13`) comes on between 17:02:09 and 17:02:49; byte 1 of `70`'s heat
  demand goes from 3 to 4 between 17:02:08 and 17:02:28. On the system manager 3 / 4 is the
  circulation off / on ([heat-demand.md](heat-demand.md)). Seen once; not named here.

### Heat demands to `f1` (`05 07`)

| From | Data | Reading |
|---|---|---|
| `70` | `bb 03 f5 02 00 80 ff 64 ff` | heating released, 47.31, hot water 50.0 |
| `70`, from 17:02:28 | `bb 04 f5 02 00 80 ff 64 ff` | the same, byte 1 = 4 |
| `f0` | `55 ff 22 01 00 80 ff ff ff` | not released, 18.12 |
| `17` | `bb ff 7d 02 00 80 ff ff ff` | released, 39.81 |

A room unit does send 3 and 4 in byte 1 on a bus without system manager, as in the forum telegrams
of [third-party-search-2026-12-17.md](third-party-search-2026-12-17.md), section 3.

### Status broadcast of the automat (`50 0a`), burner on for heating

Beside it, the boiler's display slots `9e` (i30, flow) and `9f` (i31, flue gas) that the adapter
reads with `50 03`, the last read before each broadcast (names of the WTC 25-A; slot = `80` + the info number,
[second-installation-ebus2mqtt.md](second-installation-ebus2mqtt.md), section 6):

| Time | Data | Load | Byte 5, flow | Byte 6 | Slot i30 | Slot i31 |
|---|---|---|---|---|---|---|
| 17:01:13 | `01 06 7f 4a 1a 4a 4a 72 00 08 cf 07 2f` | 26 | 37.0 | 37.0 | 38 | 32 |
| 17:01:43 | `01 06 7f 4a 1d 4e 4e 72 00 08 cf 07 2f` | 29 | 39.0 | 39.0 | 40 | 33 |
| 17:02:13 | `01 06 7f 4a 1e 4c 50 70 00 08 cf 07 2f` | 30 | 38.0 | 40.0 | 41 | 33 |
| 17:02:43 | `01 06 7f 4a 20 4e 52 70 00 08 cf 07 2f` | 32 | 39.0 | 41.0 | 42 | 32 |
| 17:03:13 | `01 06 7f 4a 25 50 52 70 00 08 cf 07 2f` | 37 | 40.0 | 41.0 | 42 | 32 |
| 17:03:43 | `01 06 7f 4a 25 52 56 70 00 08 cf 07 2f` | 37 | 41.0 | 43.0 | 44 | 32 |

- **Byte 6 is not the flue gas**: it rises from 37.0 to 43.0 while i31 stays at 32 to 33. This
  confirms the decision of [boiler-status-byte6.md](boiler-status-byte6.md) with a firing broadcast.
- **Which sensor it is stays open, the separator sensor B11 is the best fit.** Here it follows the flow, at or up to 2 K above byte 5, and
  is closer to the slot i30 (1 K below in every row) than byte 5 is (1 to 3 K below). A tank would not rise 6 K in
  150 s; a sensor in the flow or at a hydraulic separator would. The installation has a separator
  (owner, 2026-12-24); that its sensor is wired to the boiler is not said. The manual of this
  boiler (83240704, 08/2020) names the input B11 for it (p. 55), shows it as i39 (p. 45) and shows
  `P3` as the boiler type at start when it regulates on it (p. 65). i39 read beside byte 6 settles it.
- **Slot i30 is not the flow here**: on the WTC 45/60-A i30 is the temperature of the safety sensor
  (eSTB) and i35 the flow (83240704, pp. 44 and 45). So the 1 to 3 K between i30 and byte 5 are
  between two sensors, not an error of byte 5.
- The slots `8b` and `8d` read 26 to 37 and 47, the load and the setpoint of the broadcast: i11
  and i13. So the automat 12.00 answers `50 03` in the five-byte form of the WTC 25-A.

Hot water (byte 7) was at 57 to 56 °C above its setpoint of 50, so the burner ran for the circuits.

### Other traffic

- `70` and `f0` read their modules with `09 02`: `0c 0a` (`4e 00`, 7.8, the weighted outside
  temperature of the broadcast), `29 0a` (0), `0e 00` (-100.0, no sensor), and write `20 0a` and
  `85 02` = 0 every 20 s: the same exchange as on the other installations.
- `70` writes to `51` with `09 03`, once each: `28 00` = 65.0, `2b 01` = 8.0, `73 09` = 2,
  `41 01` = 2, `b1 09` = 180.
- `07` reads register `99 01` of `51` and `52` with `09 02` (`74 01` = 372), as the device at `0c`
  does on the test site ([open-findings-batch.md](open-findings-batch.md)).
- No `50 23` telegram: the log has no write of the WCM-COM.

### Second log (2026-12-24, 11:06:17 to 11:15): circuit 4 changed from the WCM-COM

Given by the owner on the same issue on 2026-12-24 (10:19 UTC). While the log ran, the owner changed three settings
of circuit 4 in the WCM-COM: normal room temperature 25 → 24 → 25, reduced 19 → 20 → 19, slope of the
heating curve 5 → 5.5 → 5. Burner off throughout.

**The WCM-COM sends from `ff`**, the address the owner's adapter uses too. The adapter marks its own
requests in the log; the 24 writes carry no such mark and follow the changes made in the WCM-COM.
Each change sends the whole page to the master `17`, in the form `50 23` with nine data bytes that
[wcm-com.md](wcm-com.md) describes. The three pages, check byte first:

| Register | 11:06:38 | 11:07:10 | 11:07:20 | Meaning |
|---|---|---|---|---|
| `12 01` | `54 12 01 0b 00 5d 01 00 00` | the same | the same | operating mode 11, heating program 1 |
| `05 00` | `14 05 00 f0 00 5d 01 00 00` | `c4 05 00 fa 00 5d 01 00 00` | as 11:07:10 | normal 24.0, 25.0 |
| `08 00` | `54 08 00 c8 00 5d 01 00 00` | `cc 08 00 be 00 5d 01 00 00` | as 11:07:10 | reduced 20.0, 19.0 |
| `0e 01` | `b4 0e 01 32 00 5d 01 00 00` | `dc 0e 01 37 00 5d 01 00 00` | as 11:06:38 | slope 5.0, 5.5, 5.0 |
| `14 0a` | `c0 14 0a 64 00 5d 01 00 00` | the same | the same | frost protection 10.0 |
| `16 01` | `34 16 01 c8 00 5d 01 00 00` | the same | the same | summer / winter changeover 20.0 |
| `81 00` | `6c 81 00 00 00 5d 01 00 00` | the same | the same | solar setpoint reduction 0; sent twice, not acknowledged |

The first captured telegram of the mode is the one [wcm-com.md](wcm-com.md) had computed.

**What `1c` answers** (request `ff 1c 50 22 03 …`): thirteen registers, every one already defined for
a room unit or a module, with the same check bytes.

| Request ID | Answer data | Message of our files | Value |
|---|---|---|---|
| `45 99 01` | `74 01` | `VersionMajor` | **372, a module** (`51`, `52` and `53` answer the same; the room units `75` and `f5` `47 01`, 327) |
| `70 05 00` | `f0 00`, then `fa 00` | `RoomNormalTemp` | 24.0, then 25.0: as set in the WCM-COM |
| `58 08 00` | `c8 00`, then `be 00` | `RoomSetbackTemp` | 20.0, then 19.0: as set |
| `cd 0e 01` | `32 00`, `37 00`, `32 00` | `GradientCurve` | 5.0, 5.5, 5.0: as set |
| `08 12 00` | `f0 00`, then `fa 00` | `RoomSetpointTemp` | 24.0, then 25.0: follows the normal temperature |
| `2c 04 00` | `4a 01`, `3c 01`, `52 01`, `4a 01` | `SupplyHCSetTemp` | 33.0; 31.6 at normal 24; 33.8 at slope 5.5; 33.0 restored |
| `09 12 01` | `0b 00` | `OperatingMode` | heating program 1 |
| `96 14 0a` | `64 00` | `RoomFrostProtectionTemp` | 10.0 |
| `25 16 01` | `c8 00` | `SummerWinterChangeOverTemp` | 20.0 |
| `ac 81 00` | `00 00` | `SolarSetpointReduction` | 0.0 |
| `1c 68 00` | `08 00` | `DHWCircuit` (hypothesis) | bit `40` clear: not a hot-water circuit |
| `45 72 09` | `00 80` | `SwitchOnAdvance` | no value |
| `be 19 0a` | `00 80` | `DHWSetpointEnable` (hypothesis) | no value |

So `1c` is the module of circuit 4, by its identification (raw this time:
`0a 50 57 03 00 08 00 72 03 ff ff`) and its version. The three settings were compared with what the owner set in
the WCM-COM; the flow setpoint moves the right way with each of them. At `53` the log has only the flow
temperature (`90 0f 00`), the version, and `f0 80 00`, answered `00 80`: whether `53` holds the same
settings is not in it.

`17` still sends only its heat demand to `f1`: `bb ff 70 02 00 80 ff ff ff`, 39.0 °C, `5a` (37.6) and `7d` (39.8) once each. The
three are 6.0 K above the flow setpoints of the table (33.0, 31.6, 33.8).

Byte 6 of the status broadcast, burner off, falls from `60` (48.0) to `4a` (37.0) with the flow (byte 5, `5e` to
`48`), 0 to 1 K above it. i39 is not in the log.

## Date

Log and table of 2026-12-23, recorded the same day. The owner's answer about the equipment:
2026-12-24, recorded the same day, as the second log.

## Not verified

- Whether the module answers other room-unit registers at `1c` (programs, holiday), and whether `53` holds the
  same settings.
- The raw identification of `0c` (table only); the others are in the second log.
- That the separator sensor is wired to the boiler (B11), and that byte 6 is this sensor.
- No value was compared with a display, except the three settings of circuit 4 set in the WCM-COM.

## Proposals for the owner

1. A file for `1c`, **read only**, with the ten defined values the second log shows there (the table
   above without the two hypotheses and the register without a value). ebusd finds `1c` by itself; it does not
   find `53`. Name `1c.w.fs4`: circuit 4 as seen at the room-unit address, whichever device answers, as
   `f5.w.fs3` already loads for a module that answers at `f5`. The label must not say "room unit". A new
   circuit concerns the bridge and the integration too, so the name waits for the owner's decision.
2. Done: fixtures of the rows above and the bench profile `wtc60-1200-three-em`.
3. Done: the comment of `PowerDemand` byte 1 no longer says that no room unit sends it.
