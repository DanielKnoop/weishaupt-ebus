# Gas boiler WTC 15-A, automat 12.00: the RAM hypotheses and `Status`, reported by a third party

## What

Third-party data, read here only: one owner's report of 45 minutes of reads with the released
definitions. **Counts and ranges as the owner reports them; no raw bytes are on record**, so
nothing here is a fixture and no hypothesis is promoted by it. Nothing was sent to any bus for
this record.

Source: `aghulas/weishaupt-ebus#17`, opened 2026-12-22 by `RobinSkoge`, with a
[second comment](https://github.com/aghulas/weishaupt-ebus/issues/17#issuecomment-8009645864) of
2026-12-23 from the same log. Asked on 2026-12-23 whether the reads may be added to these records and
credited, the reporter agreed the same day.

## Equipment (as reported)

| Item | Detail |
|---|---|
| Boiler | gas condensing boiler WTC 15-A; `08` = `W`, software 12.00, hardware 03.02, loads `08.w.ga12.SW1200`; `f6` = `WWST?`, same versions, no definition file |
| Room unit | `35`, software 27.24, loads `fs1` |
| System manager, modules | none |
| Tank | hot-water tank; no buffer tank, sensor B11 empty |
| Inputs | H1 not wired; H2 to the safety thermostat of a floor heating |
| Software | definitions 4.0.0, stock ebusd 26.1, write lines removed |

## The test

45 minutes on 2026-12-22, one pass about every 25 s, with a hot-water draw and the tank reheat
that followed. All twelve `NOT_YET_CONFIRMED` messages of `ga12` answered. The report gives
values for ten, the comment of 2026-12-23 those of `AutomatStandby` and `AutomatReleaseBits`.

| Message (hypothesis) | Seen | Compared with `Status` |
|---|---|---|
| `AutomatInputs` flame (h047) | off, then on | 107 of 107 equal |
| `AutomatOutputs` gas valves (h049) | off, then on | 106 of 107 (one short start that `Status` missed) |
| `AutomatOutputs` pump (h049) | always on | 107 of 107 |
| `AutomatSupplyTemp` (h055) | 24 to 62 °C | 100 of 107 within 1 K, the rest during fast heating |
| `AutomatOutsideTemp` (h052) | 3 to 4 °C | 106 of 106 within 1 K |
| `AutomatFlueGasTemp` (h053) | 24, then 67 °C | not in `Status`; not compared with the panel |
| `AutomatIgnition` (h050) | on once, with the gas valves | not in `Status` |
| `AutomatDemandBits` `dhwdemand` (h045) | on with the tank reheat | not in `Status` |
| `AutomatPumpFlag` (h048) | on with the hot-water start, off about 3 min after the short start | follows byte 3 bit `80` (`Ukn3_8`) |
| `AutomatReleaseBits` (h046) | `heatingrelease` on, `thfrsheating` off, `thfrsdhw` off in all 107 reads, burner off and hot-water run alike | not in `Status` |
| `AutomatStandby` (h044) | off, read once, burner off | not in `Status` |
| `AutomatBufferTemp` (h054), `AutomatSeparatorByte` (h051) | 127 and −72 | no buffer tank, B11 empty |
| `AutomatInputs` `inputh1`, `inputh2` (h047) | always on, always off | not in `Status` |

## `Status`, byte 3 bit `40` (`BurnerRunning`)

- Off for the whole 27 minutes the burner ran for hot water (flame on, phase 6
  `BurnerInOperation`, load 84 to 100 %).
- In an earlier test of the same owner the bit came on when the burner restarted for heating.

This contradicts "on while the burner is in operation". The bit was on with phase 6 on a WTC 45-A
([wtc45a-third-party-data.md](wtc45a-third-party-data.md)), a WTC 25-A
([second-installation-ebus2mqtt.md](second-installation-ebus2mqtt.md)) and a WTC 15-A with
software 03.15 ([wtc15a-sw0315-third-party-data.md](wtc15a-sw0315-third-party-data.md)), as far as
their data shows in heating only.

Nor is it simply a heating demand. On the WTC 25-A it is off in a telegram of phase 19 (burner
starting, load 81; `second-installation-ebus2mqtt.md`, T2). On the WTC 45-A it is off in burner
pauses while the room unit still sends its `05 07` demand; that does not rule out a demand internal
to the automat that drops in a pause. "Burner in operation for heating" fits all of it; it is not
established.

## `Status`, byte 3 bit `80` (`Ukn3_8`)

On in all 65 reads with the burner on for hot water, and in 7 more reads over about 3 minutes with the
burner off, shortly after the short start. So it does not mean "burner on for hot water". The diverter
valve or the hot-water mode would both fit, as the reporter notes; two earlier readers took the bit for
one or the other. The field stays unnamed.

## Not verified

- Every value above: no raw telegram, no comparison with the panel.
- Burner switch-off.
- The state of byte 3 bit `40` while heating is called for and the burner pauses or starts.
- `AutomatStandby` on, and any change of `AutomatReleaseBits`: one state only was seen of each.
- The meaning and the closed level of `inputh1` and `inputh2`.
- Hot water on automat 03.15: no hot-water burn with its bytes is on record.
