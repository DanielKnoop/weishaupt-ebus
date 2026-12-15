# fs1, fs2, fs3 — how the room units compute the flow setpoint (heating curve)

## What

How a WCM-FS room unit turns its heating-curve settings into the flow setpoint it publishes
(`SupplyHCSetTemp`, `50 22` register `04 00`). The record gives the result first, then the
manuals, then the fit against the bus and Home Assistant history, then what is not established.
Its last section proposes a metadata form, so that a client can draw the curve without
inventing anything (definitions 3.1, companion 2.1). No definition changes with this record.

**Result.** All 87 pairs from three room units fit one formula. The largest residual is
0.17 K, below the 0.1 K resolution of the register plus the rounding of its inputs:

```
flow = room + r(slope, x)            x = room − outside_mixed
r(slope, x) = c0 + slope · (a·x + b·x² + c·x³)
c0 = 6.99 K for slope ≥ 10 (0 for slope < 10, chart only)
a = 0.12704   b = −0.0015740   c = 0.0000105244
```

- `room` is the room setpoint in force, `RoomSetpointTemp` (`12 00`): normal, setback or frost
  protection, as the program selects.
- `outside_mixed` is `OutsideMixedTemp` (`1a 0a`).
- `slope` is `GradientCurve` (`0e 01`), the value as displayed (19.0, 20.0, 21.0).
- `a`, `b`, `c` and `c0` are **empirical**: no vendor document gives a formula. They come from a
  least-squares fit of the bus pairs below together with the vendor chart, read off at about
  ±1 K. They describe what the units compute; they are not the vendor's code.

The proposed formula identifier is `wcm_curve_empirical_1`.

## How it was established

### 1. Manuals (French editions, read on 2026-12-15 through the vendor's partner portal)

Paraphrased here; no vendor text is copied. Page numbers are those of the PDF.

| Document | Edition | Page | What it gives |
|---|---|---|---|
| 83277704, user manual WCM-FS 2.0 | 1/2012-04 | 33 | The slope adapts the curve to the building. Range and factory value per circuit type: underfloor drying 2.5–6.0 (2.5); underfloor heating 4.0–10.0 (5.0); radiator 60 8.0–20.0 (10.0); radiator 70 11.0–25.0 (12.5); convector 11.0–40.0 (12.5); universal 2.5–40.0 (10.0). |
| 83277704 | 1/2012-04 | 34 | A change of the normal or setback room setpoint shifts the set curve in parallel. Chart of the curves: outside temperature from 20 to −35 °C, flow temperature from 20 to 90 °C, curves for slopes 2.5 to 40, drawn for a normal room setpoint of 20 °C. |
| 83258404, WCM-KA 3.0 | 1/2013-04 | 43 | The same chart. A change of 1 K of the normal or reduced room setpoint shifts the curve by about 1.5 to 2.5 K. A second chart for slope 10 and room setpoints of 15, 20, 22 and 24 °C. |
| 83258404 | 1/2013-04 | 44, 46 | The system manager's own circuit: slope P116, 2.5–40.0, factory 10.0. Above the summer/winter limit (P118, 8–30 °C, factory 20), compared with the averaged outside temperature, only hot-water loading stays active. |
| 83277504, WCM-FS 2.0 / WCM-EM 2.1 | 3/2012-10 | 32, 48 | Slope P117 (circuit #2: P123) per circuit type, as above; the maximum flow ceiling per type. |
| 83277504 | 3/2012-10 | 52 | Information value 331: three outside temperatures, the current one, the weighted one (the base of the calculation) and the mixed one (with the influence of the building's characteristics). |
| 83277504 | 3/2012-10 | 57–58, 60 | Flow minimum P421/P461 (8–75 °C, factory 8) and maximum P422/P462 (8–82 °C, factory 75); boost of a mixed circuit P424/P464 (0–20 K, factory 2 K), raising the boiler over the mixed circuit. |
| 83277504 | 3/2012-10 | 78, 81, 85 | In setback the flow follows the setback setpoint with the set slope; in frost mode, the frost-protection room setpoint. Building type P504, light or heavy, with no time constant. Room influence P508, 01–20 (factory 05), with no unit and no formula. |
| 83314005, WTC-OB | 1/2024-06 | 48, 56, 57 | The boiler's own curve (P22, 2.5…40) applies only without a room unit. The flow setpoint is computed from the averaged and instantaneous outside temperatures, the slope and the room setpoint. The same chart and the same 1.5–2.5 K sentence. |
| 83053005, WTC 15-32-A | 07/2005 | 48 | The same chart, labelled for a room temperature of 20 °C. |

**Read off the chart** (83277704 p. 34; render at 450 dpi, ±1 K; our reading, not a vendor
table). The flow temperature for a room setpoint of 20 °C:

| slope | outside +10 | 0 | −10 | −20 | −35 |
|---|---|---|---|---|---|
| 2.5 | 22.3 | 24.4 | 26.3 | 28.0 | 29.9 |
| 5 | 25.3 | 29.8 | 33.3 | 36.3 | 39.8 |
| 9.5 | 30.8 | 38.9 | 45.4 | 50.9 | 57.5 |
| 10 | 38.3 | 47.0 | 54.1 | 60.0 | 66.5 |
| 12.5 | 41.1 | 51.9 | 60.7 | 68.0 | 76.2 |
| 15 | 44.4 | 57.2 | 67.5 | 76.1 | 86.0 |
| 17.5 | 47.1 | 61.9 | 74.0 | 84.3 | 90 at about −26.5 |
| 20 | 50.1 | 67.1 | 81.0 | 90 at about −18 | — |
| 22.5 | 53.4 | 72.1 | 87.9 | — | — |

Two things in the chart matter for the formula:

- The curves bend: the flow per kelvin of outside drops as it gets colder.
- The curves from slope 10 up sit about 7 K above the family of slopes 2.5 to 9.5: at −35 °C,
  slope 9.5 gives 57.5 and slope 10 gives 66.5.

No document gives a formula, an exponent, the meaning of the slope number, a summer/winter
hysteresis, the weighting time constant, or a parallel-shift parameter. The only shift comes
from the room setpoints and from the outside correction of the boiler and module (P20, P405),
which the room unit does not have.

### 2. The installation (read only, 2026-12-08 to 2026-12-15)

**Sources.**

- Home Assistant's recorder long-term statistics (hourly minimum and maximum) of the entities
  the companion makes from the bridge's `weishaupt/fs<n>/state`, 2026-12-08 00:00 to
  2026-12-14 12:00 (local time, UTC+1). The entity read as the flow setpoint showed 26.7 on
  2026-12-15 at 22:27, the `SupplyHCSetTemp` of the retained state (`HeatDemandTemp` was 28.7). The entities used, for each unit:
  - the flow setpoint, `SupplyHCSetTemp`;
  - the room setpoint in force, `RoomSetpointTemp`;
  - the mixed, current and weighted outside temperatures (`OutsideMixedTemp`, `OutsideTemp`,
    `OutsideWeightedTemp`).
- Two retained states of the bridge, `weishaupt/fs1/state` to `fs3/state`, read on
  2026-12-15 at 22:34 (`_updated`).
- Nothing was written to the bus, a controller, Home Assistant or the add-on.

**Pairing rule.** A pair is taken from an hour only when the minimum equals the maximum, within
that hour, for all three of the unit's flow setpoint, its room setpoint in force and the mixed
outside temperature. The value is then exact for the whole hour, whatever the order of the
updates inside it. Each distinct triple is kept once. The two retained states give one pair
per unit at 22:34 on 2026-12-15. Hours with a spike are not taken: on fs2 the flow setpoint read
a maximum of 2235.2 between 15:00 and 16:00 on 2026-12-12. Units 1 and 2 are paired with the
mixed outside temperature of unit 3. The three units publish the same values: unit 1's own series read 9.1 from 00:00
to 04:00 on 2026-12-14, unit 3's read 9.1 the hour before, all three retained states read
11.8 on 2026-12-15, and the units' displays showed the same
three values on 2026-11-29 ([on-site-displays-2026-11-29.md](on-site-displays-2026-11-29.md)).

**Settings in force** (retained state of 2026-12-15):

| unit | slope | circuit type | normal / setback / frost | summer/winter | flow min / max | boost |
|---|---|---|---|---|---|---|
| fs1 (`35`) | 19.0 | Radiator60 | 21.0 / 14.0 / 8.0 | 15.0 | 8.0 / 75.0 | 2.0 K |
| fs2 (`75`) | 20.0 | Radiator70 | 21.0 / 14.0 / 8.0 | 15.0 | 8.0 / 75.0 | 2.0 K |
| fs3 (`f5`) | 21.0 | Radiator70 | 21.0 / 14.0 / 8.0 | 15.0 | 8.0 / 75.0 | 2.0 K |

Room influence is not in use: `ControlVariation` is 1 on the three units
([room-units-control-variation.md](room-units-control-variation.md)), and the fit stays clean
while the room temperature was 4 to 8 K above the setpoint. The slopes have not changed
since the write tests of 2026-11-18, which restored them within a minute: they read 19.0,
20.0, 21.0 on 2026-11-17 and on 2026-12-15, and the fit shows no step between.

**Steps that establish the structure.**

1. **A change of room setpoint shifts the curve with x = room − outside.** On unit 3, setpoint 14
   at mixed outside 3.0 gives 46.6, and setpoint 21 at 10.0 gives 53.6. Both pairs have
   x = 11.0, and both flows are the setpoint + 32.6. Likewise x = 11.8: 14 at 2.2 gives 48.2,
   21 at 9.2 gives 55.2, both the setpoint + 34.2. A fit of `flow = k·room + r(x)` gives
   k = 1.01 on unit 1. This is the "parallel shift" of the manuals: with x defined this way the
   shift is exact. Measured at a fixed outside temperature, the curve moves by 1 + r′(x) per
   kelvin, between 1.5 and 2.5 K, which is the manuals' figure.
2. **The input is the mixed outside temperature.** On 2026-12-09 from 15:00 to 21:00, unit 3
   was at setpoint 14:

   | hour | current | weighted | mixed | flow setpoint |
   |---|---|---|---|---|
   | 15 | 9 | 5.0–5.2 | 8.0 | 35.9 |
   | 17 | 9 | 5.4–5.6 | 8.1 | 35.6 |
   | 19 | 9 | 5.9–6.1 | 8.2 | 35.4 |
   | 21 | 9 | 6.2–6.4 | 8.3 | 35.2 |

   The current temperature did not move, so it cannot explain the 0.7 K drop. The weighted one
   rose 1.4 K, which with r′ ≈ 2.3 K/K would have moved the setpoint about 3.2 K. The mixed one
   rose 0.3 K, which gives 0.7 K, as read. From 2026-12-08 to 12-14, outside the hours the
   room setpoint changed, the flow setpoint changed in the hours the mixed temperature changed,
   and not otherwise.
3. **How the mixed temperature is made.** On every hour checked, it is 0.75 × current +
   0.25 × weighted, cut to one decimal. Examples:
   - 2 / 3.0 gives 2.2;
   - 10 / 8.0–8.1 gives 9.5;
   - 9 / 10.0 gives 9.2;
   - 3 / 7.5–7.7 gives 4.1;
   - 12 / 11.5 gives 11.8 (2026-12-15).

   On the display, 8.0 / 4.7 gave 7.1 and 8.0 / 4.8 gave 7.2. The current temperature comes in
   whole degrees. Which building type (P504) gives the 0.75 is not known.
4. **One function for every setpoint, frost included.** The frost points (setpoint 8, x = −2.6
   and −3.8, flows 8.5 / 8.1 and 5.2 / 5.0) lie on the same function as the setback and normal
   points.
5. **The slope multiplies the bent part; the offset does not scale.** Fitted alone, each unit
   gives c0 between 6.9 and 7.2 and the linear term grows with the slope (2.42, 2.53, 2.59). One
   common `c0 + slope · (a·x + b·x²)` fits the three units within 0.29 K. Adding a cubic term
   and the chart points (weighted 0.1 against the bus) gives the formula above: bus residuals
   within 0.17 K (root mean square 0.037 K), chart residuals within 1.1 K (root mean square
   0.47 K). Both are within the precision of each source. With c0 = 0, the same `a`, `b`, `c`
   also reproduce the chart's low family (slopes 2.5 to 9.5) to 0.24 K root mean square.
6. **A second chart checks the room-setpoint term.** The room-setpoint chart of 83258404 p. 43
   (slope 10, room setpoints 15, 20, 22, 24 °C, outside +15 to −35 °C; 20 points read at
   ±1 K) was not used in the fit. The formula gives it within 1.2 K (root mean square 0.87 K,
   the chart 0.76 K above on average), over x = 0 to 59.

Other fits, for the record:

- A straight line in x leaves 1.6 K.
- A quadratic alone fits the bus within 0.09 K but falls 4–6 K under the chart at x = 55.
- A power law `c0 + slope·α·((x + x0)^p − x0^p)` cannot fit both sources.

**Pairs and residuals.** "computed" uses the formula above; "x" is room − mixed outside.

**fs1 (slope 19.0), 23 pairs**

| room setpoint | mixed outside | x | flow setpoint read | computed | residual |
|---|---|---|---|---|---|
| 8.0 | 11.8 | -3.8 | 5.2 | 5.37 | -0.17 |
| 8.0 | 10.6 | -2.6 | 8.5 | 8.51 | -0.01 |
| 14.0 | 9.9 | 4.1 | 30.4 | 30.40 | +0.00 |
| 14.0 | 9.4 | 4.6 | 31.5 | 31.48 | +0.02 |
| 14.0 | 9.3 | 4.7 | 31.7 | 31.69 | +0.01 |
| 14.0 | 9.2 | 4.8 | 31.9 | 31.91 | -0.01 |
| 14.0 | 9.1 | 4.9 | 32.1 | 32.12 | -0.02 |
| 14.0 | 8.3 | 5.7 | 33.8 | 33.81 | -0.01 |
| 14.0 | 8.1 | 5.9 | 34.2 | 34.23 | -0.03 |
| 14.0 | 7.0 | 7.0 | 36.5 | 36.49 | +0.01 |
| 14.0 | 6.3 | 7.7 | 37.9 | 37.89 | +0.01 |
| 14.0 | 6.2 | 7.8 | 38.1 | 38.09 | +0.01 |
| 14.0 | 5.1 | 8.9 | 40.2 | 40.24 | -0.04 |
| 14.0 | 4.7 | 9.3 | 41.0 | 41.01 | -0.01 |
| 14.0 | 4.1 | 9.9 | 42.1 | 42.15 | -0.05 |
| 14.0 | 3.8 | 10.2 | 42.7 | 42.71 | -0.01 |
| 21.0 | 10.0 | 11.0 | 51.2 | 51.19 | +0.01 |
| 21.0 | 9.7 | 11.3 | 51.7 | 51.73 | -0.03 |
| 21.0 | 9.6 | 11.4 | 51.9 | 51.92 | -0.02 |
| 21.0 | 9.5 | 11.5 | 52.1 | 52.10 | +0.00 |
| 21.0 | 9.2 | 11.8 | 52.6 | 52.64 | -0.04 |
| 21.0 | 8.3 | 12.7 | 54.2 | 54.23 | -0.03 |
| 21.0 | 7.7 | 13.3 | 55.3 | 55.27 | +0.03 |

**fs2 (slope 20.0), 24 pairs**

| room setpoint | mixed outside | x | flow setpoint read | computed | residual |
|---|---|---|---|---|---|
| 8.0 | 11.8 | -3.8 | 5.0 | 4.87 | +0.13 |
| 8.0 | 10.6 | -2.6 | 8.1 | 8.17 | -0.07 |
| 14.0 | 10.5 | 3.5 | 29.5 | 29.50 | -0.00 |
| 14.0 | 9.9 | 4.1 | 30.9 | 30.89 | +0.01 |
| 14.0 | 9.4 | 4.6 | 32.0 | 32.03 | -0.03 |
| 14.0 | 9.3 | 4.7 | 32.3 | 32.26 | +0.04 |
| 14.0 | 9.2 | 4.8 | 32.5 | 32.48 | +0.02 |
| 14.0 | 9.1 | 4.9 | 32.7 | 32.71 | -0.01 |
| 14.0 | 8.3 | 5.7 | 34.5 | 34.49 | +0.01 |
| 14.0 | 8.1 | 5.9 | 34.9 | 34.93 | -0.03 |
| 14.0 | 7.0 | 7.0 | 37.3 | 37.30 | -0.00 |
| 14.0 | 6.3 | 7.7 | 38.8 | 38.78 | +0.02 |
| 14.0 | 6.2 | 7.8 | 39.0 | 38.99 | +0.01 |
| 14.0 | 5.1 | 8.9 | 41.3 | 41.26 | +0.04 |
| 14.0 | 4.7 | 9.3 | 42.1 | 42.06 | +0.04 |
| 14.0 | 4.1 | 9.9 | 43.3 | 43.26 | +0.04 |
| 14.0 | 3.8 | 10.2 | 43.8 | 43.85 | -0.05 |
| 21.0 | 10.0 | 11.0 | 52.4 | 52.41 | -0.01 |
| 21.0 | 9.7 | 11.3 | 53.0 | 52.98 | +0.02 |
| 21.0 | 9.6 | 11.4 | 53.2 | 53.17 | +0.03 |
| 21.0 | 9.5 | 11.5 | 53.3 | 53.37 | -0.07 |
| 21.0 | 9.2 | 11.8 | 53.9 | 53.93 | -0.03 |
| 21.0 | 8.3 | 12.7 | 55.6 | 55.61 | -0.01 |
| 21.0 | 7.7 | 13.3 | 56.7 | 56.71 | -0.01 |

**fs3 (slope 21.0), 40 pairs**

| room setpoint | mixed outside | x | flow setpoint read | computed | residual |
|---|---|---|---|---|---|
| 14.0 | 11.8 | 2.2 | 26.7 | 26.70 | +0.00 |
| 14.0 | 10.6 | 3.4 | 29.7 | 29.69 | +0.01 |
| 14.0 | 10.5 | 3.5 | 30.0 | 29.93 | +0.07 |
| 14.0 | 10.4 | 3.6 | 30.2 | 30.17 | +0.03 |
| 14.0 | 10.3 | 3.7 | 30.4 | 30.42 | -0.02 |
| 14.0 | 9.9 | 4.1 | 31.4 | 31.39 | +0.01 |
| 14.0 | 9.8 | 4.2 | 31.6 | 31.63 | -0.03 |
| 14.0 | 9.5 | 4.5 | 32.4 | 32.34 | +0.06 |
| 14.0 | 9.4 | 4.6 | 32.6 | 32.58 | +0.02 |
| 14.0 | 9.3 | 4.7 | 32.8 | 32.82 | -0.02 |
| 14.0 | 9.2 | 4.8 | 33.1 | 33.06 | +0.04 |
| 14.0 | 9.1 | 4.9 | 33.3 | 33.29 | +0.01 |
| 14.0 | 8.6 | 5.4 | 34.5 | 34.47 | +0.03 |
| 14.0 | 8.5 | 5.5 | 34.7 | 34.70 | +0.00 |
| 14.0 | 8.3 | 5.7 | 35.2 | 35.16 | +0.04 |
| 14.0 | 8.2 | 5.8 | 35.4 | 35.39 | +0.01 |
| 14.0 | 8.1 | 5.9 | 35.6 | 35.62 | -0.02 |
| 14.0 | 8.0 | 6.0 | 35.9 | 35.85 | +0.05 |
| 14.0 | 7.7 | 6.3 | 36.6 | 36.54 | +0.06 |
| 14.0 | 7.1 | 6.9 | 37.9 | 37.90 | +0.00 |
| 14.0 | 7.0 | 7.0 | 38.1 | 38.12 | -0.02 |
| 14.0 | 6.8 | 7.2 | 38.6 | 38.57 | +0.03 |
| 14.0 | 6.3 | 7.7 | 39.7 | 39.67 | +0.03 |
| 14.0 | 5.1 | 8.9 | 42.3 | 42.27 | +0.03 |
| 14.0 | 4.7 | 9.3 | 43.1 | 43.12 | -0.02 |
| 14.0 | 4.6 | 9.4 | 43.3 | 43.33 | -0.03 |
| 14.0 | 4.1 | 9.9 | 44.4 | 44.38 | +0.02 |
| 14.0 | 3.8 | 10.2 | 45.0 | 45.00 | +0.00 |
| 14.0 | 3.7 | 10.3 | 45.2 | 45.20 | -0.00 |
| 14.0 | 3.0 | 11.0 | 46.6 | 46.63 | -0.03 |
| 14.0 | 2.2 | 11.8 | 48.2 | 48.23 | -0.03 |
| 21.0 | 10.0 | 11.0 | 53.6 | 53.63 | -0.03 |
| 21.0 | 9.7 | 11.3 | 54.2 | 54.23 | -0.03 |
| 21.0 | 9.6 | 11.4 | 54.4 | 54.43 | -0.03 |
| 21.0 | 9.5 | 11.5 | 54.6 | 54.63 | -0.03 |
| 21.0 | 9.2 | 11.8 | 55.2 | 55.23 | -0.03 |
| 21.0 | 8.3 | 12.7 | 57.0 | 56.99 | +0.01 |
| 21.0 | 7.7 | 13.3 | 58.1 | 58.14 | -0.04 |
| 21.0 | 3.0 | 18.0 | 66.6 | 66.59 | +0.01 |
| 21.0 | 2.2 | 18.8 | 68.0 | 67.93 | +0.07 |

All 87 pairs: root mean square 0.037 K, largest 0.17 K, mean −0.001 K.

### 3. What the controllers do with the result (same data)

- **The boost is added to the heat demand of a mixed circuit only.** `HeatDemandTemp` (the
  value sent to the cascade) is the flow setpoint + `BoilerMCBoostTemp` (2.0 K) on units 2 and
  3, whose circuits are mixed. Examples: fs3 26.7 → 28.7 on 2026-12-15; 54.6 → 56.6 on
  2026-12-10 07:00–08:00. On unit 1, whose circuit is the system manager's direct circuit, the
  two are equal (5.2 and 5.2).
- **The heating module follows its room unit, not its own curve.** Module 3's flow setpoint
  (`sensor.heating_module_3_flow_setpoint`) read 54 while unit 3 computed 54.4–54.6
  (2026-12-10 07:00–11:00), and module 2 read 5.0 when unit 2 did (2026-12-15). That is the
  room unit's value, in whole degrees as in `50 14` ([em-hcmode.md](em-hcmode.md)). Module 3's
  own slope is 10.0, which by the formula would give about 41 °C at that moment. So with a room
  unit fitted, the slope, setpoints and changeover held by the modules `em2` and `em3` are not
  the copies in use. For the system manager's direct circuit (`em1`) the same is likely, but no
  value of `em1` was paired with unit 1 for this record. This settles the open point of
  [heating-modules-reads.md](heating-modules-reads.md) and
  [room-units-reads.md](room-units-reads.md) ("which copy the regulation uses") for the curve.
- **The flow minimum is not applied to the published setpoint.** In frost mode units 1 and 2
  published 5.2 and 5.0 °C with `SupplyMinTemp` 8.0, and `em1` and `em2` showed 5.0 with their
  circuits off. Whether the minimum limits the mixer or the pump when the circuit runs is not
  seen here.

## Equipment

- Three Kromschröder WCM-FS room units at `35`, `75` and `f5` (SW=2726; `VersionMajor` 327),
  with circuit types Radiator60, Radiator70 and Radiator70.
- Two WCM-EM heating modules at `51` and `52` (SW=7203).
- A WCM-KA system manager at `15` / `50` (SW=6618).
- Two condensing boilers in cascade.

The flow setpoints were taken from the room units. The boilers, the modules and the system
manager did not compute a curve of their own here.

## Date

- Home Assistant statistics: 2026-12-08 to 2026-12-14.
- Retained states of the bridge: 2026-12-15.
- Manuals: read 2026-12-15.

## Not verified

- **The formula is empirical.** `a`, `b`, `c` and `c0` are fitted, and the bus covers only
  x = −3.8 to 18.8 K. That is outside temperatures down to +2 °C at a normal setpoint of 21. Up
  to x = 55 the only source is the vendor chart (±1 K). Colder days would extend the bus range.
  A client must mark anything outside the bus range as taken from the chart.
- **Slope scaling: the bus covers only slopes 19 to 21.** That the bent part scales with the
  slope, and that the offset c0 does not, rests on the chart for any other slope. The write
  tests of 2026-11-18 changed each slope by 0.5 for under a minute. No statistics exist under
  today's entity ids for that day, hourly values could not resolve the step anyway, and the
  entity ids of the time were not searched.
- **The jump between slopes 9.5 and 10** (c0 = 0 below 10, about 7 K from 10) is in the vendor
  chart and agrees with the 7 K found on the bus at slopes 19–21. No circuit here runs with a
  slope under 10, so whether the units really jump there is not established. Only unit 1
  (Radiator60, range 8.0–20.0) can be set to 9.5; units 2 and 3 (Radiator70) start at 11.0.
  A read of unit 1 with its slope set by the operator to 9.5 and then 10, at the same outside
  temperature, would settle it.
- **The circuit type does not show in the fit.** Radiator60 at slope 19 lies on the same
  function as Radiator70 at 20 and 21, and the manuals tie the type only to the slope range and
  the flow maximum. Floor, convector and universal types were not seen.
- **Summer/winter changeover:** the mixed temperature stayed below the 15 °C limit throughout.
  The manuals compare the limit with the averaged outside temperature, which was not observed,
  and give no hysteresis.
- **Flow maximum:** the largest setpoint seen was 68.0 °C, under the 75.0 °C maximum, so whether
  the published setpoint is clamped at the maximum is not seen.
- **Room influence** (P508) is off on every unit; its effect on the setpoint is not known.
- **The system manager's and the modules' own curves** (slope 10.0 on `em1`–`em3`) did not run.
  That they use the same formula is an assumption the manuals support (same chart in 83258404)
  but no reading does.
- The mixing ratio 0.75 / 0.25 is that of this installation; its tie to the building type is
  not known.
- No telegram was captured for this record: the pairs come from Home Assistant statistics of
  values the bridge decoded. Hence no entry in `fixtures.toml`.

## Proposal: the curve in the metadata (definitions 3.1, companion 2.1)

A proposal for the owner; nothing of it is in the configuration fork. A new top-level key is
an addition: by the rule of "Compatibility" in `docs/companion-contract.md` a release of the
third number would do, and 3.1.0 is the owner's plan. The top level of
`schemas/metadata.schema.json` has `additionalProperties: false`, so a consumer that validates
with an older copy of the schema rejects the new keys; the contract must say so, as it does
for `status.languages` in 3.0.1.

**`metadata/weishaupt.toml`** (source on `weishaupt`):

```toml
[curve_formulas.wcm_curve_empirical_1]
expression = "flow = room + c0 + slope * (a*x + b*x^2 + c*x^3), x = room - outside"
c0 = { below_slope_10 = 0.0, from_slope_10 = 6.99 }
a = 0.12704
b = -0.0015740
c = 0.0000105244
established = { slope = [19.0, 21.0], x = [-3.8, 18.8] }  # bus, residual within 0.17 K
chart = { slope = [2.5, 22.5], x = [5.0, 55.0], flow_max = 90.0 }  # vendor chart read, ±1 K
evidence = ["heating-curve.md"]
status = "proposed"

[curves.fs1]   # one per room unit; fs2, fs3 the same with their circuit
formula = "wcm_curve_empirical_1"
slope = "fs1/GradientCurve"
outside = "fs1/OutsideMixedTemp"
room = "fs1/RoomSetpointTemp"
room_normal = "fs1/RoomNormalTemp"
room_setback = "fs1/RoomSetbackTemp"
room_frost = "fs1/RoomFrostProtectionTemp"
flow_min = "fs1/SupplyMinTemp"
flow_max = "fs1/SupplyMaxTemp"
changeover = "fs1/SummerWinterChangeOverTemp"
computed = "fs1/SupplyHCSetTemp"
boost = "fs1/BoilerMCBoostTemp"
```

No `curves` entry for `em1`–`em3` or `ka`: their own curve was not seen to run (see "Not
verified").

**`docs/companion-contract.md`**, a new section "Curves" after "Code lists", in substance:

- `curve_formulas.<id>` holds an expression, its coefficients, the range the bus established
  and the range only the vendor chart supports, the records, and a status. `curves.<circuit>`
  names the formula and the message keys of its inputs.
- A consumer evaluates the formula with the live values of the keys. It draws the curve against
  the outside temperature for the room setpoints `room_normal` and `room_setback`. It marks the
  operating point (`outside`, `computed`). It previews a change by evaluating with the new slope
  or setpoint.
- It draws the part within `established.x` as established and the rest, up to `chart.x`, as
  from the chart. It draws nothing beyond `chart.x`, nothing above `chart.flow_max` (the top
  of the vendor chart), and nothing outside the established range when the slope is outside
  `chart.slope` (slopes 25 to 40 are drawn in the chart but were not read).
- It does not clamp the curve at `flow_min`, because the published setpoint goes under it. It
  may draw `flow_min`, `flow_max` and `changeover` as reference lines, since the effect of these
  limits is not established.
- The formula is empirical. A consumer compares the value it computes with `computed` and
  should show the difference when it exceeds 0.5 K.
- `open.curves` lists what the formula does not cover yet: the slope range outside
  `established.slope`, the changeover, the flow maximum, room influence, and the circuits of the
  modules and the system manager.

**`schemas/metadata.schema.json`**: two optional top-level properties.

- `curve_formulas`: an object of objects with
  - `expression` (string);
  - `c0` (object with `below_slope_10` and `from_slope_10`, numbers);
  - `a`, `b`, `c` (numbers);
  - `established` and `chart` (objects with `slope` and `x`, each an array of two numbers);
  - `evidence` (array of strings);
  - `status` (`proposed` | `accepted`).
- `curves`: an object of objects with
  - `formula` (string, a key of `curve_formulas`);
  - `slope`, `outside`, `room`, `computed` (message keys, required);
  - `room_normal`, `room_setback`, `room_frost`, `flow_min`, `flow_max`, `changeover`, `boost`
    (message keys, optional).

  `scripts/metadata.py check` would check that every key names a message of the file.

**What a 3.1 implementation would contain:**

1. The two tables in `metadata/weishaupt.toml` on a 3.1 branch cut from `weishaupt` after 3.0.1.
2. The generator and `scripts/metadata.py check` extended to copy and check them.
3. The schema and the contract section above.
4. A test in `tests/` that recomputes the 87 pairs of this record within 0.2 K.
5. In the companion (2.1), the chart drawn from these entries.
