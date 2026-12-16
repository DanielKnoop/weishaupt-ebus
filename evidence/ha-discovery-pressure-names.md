# Stock Home Assistant discovery: WTC-OB pressures announced as temperatures

## What

`ob/SensorValues` field `systempressure` (i19, 0.1 bar) and `ob/SystemPressureMin` (P39,
`68 33 00`, 0.1 bar) of `08.w.ob.HW5103`, both in 3.1.1 and 3.1.2, renamed `waterpressure` and
`WaterPressureMin` (draft 4.0.0). Register, ID, type, divisor, unit, comments and labels do not
change; the metadata names the former field and message in `renamed_from`.

## How it was established

- **Report.** The owner of a WTC-OB 35-B, who runs a stock ebusd with its MQTT Home Assistant
  discovery (no companion, no bridge), found i19 announced as a temperature in bar, which Home
  Assistant refused (`aghulas/weishaupt-ebus#2`, comment of 2026-12-16), and traced it to the
  rule order of `mqtt-hassio.cfg`.
- **Rules.** `contrib/etc/ebusd/mqtt-hassio.cfg` of ebusd 26.1 (tag `26.1` of
  `john30/ebusd`) builds `type_switch-by = %name%field,%unit` (message name, field name, a
  comma, the unit) and walks `type_switch-number` (and `type_switch-w-number` first for a
  written message) top to bottom; the first match sets the device class. The second line,
  `sensor,temperature,measurement = temp|,°C$`, matches "temp" anywhere: in
  `SensorValuessystempressure,bar` and `SystemPressureMinvalue,bar` ("sys**temp**ressure") it
  wins before `sensor,pressure,measurement = bar$` is tried. The template sends
  `unit_of_measurement` only when the field has a unit (`unit_of_measurement ?= …`), so Home
  Assistant gets device class temperature with unit bar and refuses the entity.
- **Offline check, both trees.** `scripts/hassio-classes.py` ports ebusd's pattern matching
  (`FileReader::matches` of 26.1: case-insensitive, `|` alternatives, `^` / `$`, one `*`) and
  runs those rules over every numeric field of the lot files. Input: the CSV tree of the fork,
  and the message list `john30/ebusd:v26.1 --checkconfig --dumpconfig=json` resolved from the
  same tree (1 206 messages both times). The embedded rules are compared with the file at tag
  `26.1` by `tests/test_hassio_classes.py`.

  On `weishaupt` `bb6ddee` (3.1.2):

  ```
  FAIL: ob/SensorValues.systempressure: unit 'bar' announced as temperature ('SensorValuessystempressure,bar')
  FAIL: ob/SystemPressureMin.value: unit 'bar' announced as temperature ('SystemPressureMinvalue,bar')
  stock HA discovery: 2 field(s) with a device class their unit does not fit
  ```

  On `defs-pressure-rename` `89e528d`:

  ```
  ob/SensorValues.waterpressure [r] bar: pressure
  ob/SensorValues.combustionchamberpressure [r] mbar: pressure
  ob/WaterPressureMin.value [r] bar: pressure (not announced by the stock filters)
  stock HA discovery: ok, 1155 numeric field announcements, every device class fits its unit
  ```

## Sweep of every name

Every message plus field name of the lot files (and `broadcast.csv`) was run through the rules,
and separately searched for "temp" with a unit other than °C or K:

- **Refused by Home Assistant (unit set, class wrong):** the two pressures above, nothing else.
- **"temp" with another unit:** the two pressures; `Temperatures.firstbyte` of `bc1` / `bc2`
  (no unit, below); `HolidayTempLevel` of `fs1`–`fs3` (a value list: the list rules set no
  device class). No other.
- **Wrong class without a unit, listed, not changed:** `PowerDemand.status`, `.ukn2`, `.ukn9`
  of `bc1`, `bc2`, `fs1`, `fs2`, `fs3` ("power" in the message name → class power) and
  `Temperatures.firstbyte` of `bc1`, `bc2` (→ temperature). Without a unit the template sends
  no `unit_of_measurement`; Home Assistant is expected to take the entity and log that the
  unit does not fit the class (not tried on a Home Assistant). Renaming them would break
  names for no refused entity. `firstbyte` is the guard byte of the memory reads.
- **Accepted, class debatable, not changed:** `PowerDemand.modulation` (%) of the five devices
  and `currentload`, `maxload`, `minload` (%) of `ka/Boiler1Power`, `ka/Boiler2Power` get
  `power_factor` (rule `power*%`), a class Home Assistant accepts with %.

## Not verified

- No Home Assistant was run against the new names: the device class is the one the stock
  rules give, computed offline with the port and checked against the ebusd 26.1 file.
- **`WaterPressureMin` is no longer announced by stock discovery.** The stock `filter-name`
  (`status|temp|humidity|yield|count|energy|power|runtime|hours|starts|mode|curve|^load$|^party$|sensor|timer`)
  let `SystemPressureMin` through only by its accidental "temp"; `WaterPressureMin` matches
  none of the words. An owner who wants it widens `filter-name` (`--mqttvar`). `SensorValues`
  passes through "sensor", so i19 is announced.

## Equipment

WTC-OB 35-B, automat software 05.20 (third party); the rules are those of ebusd 26.1.

## Date

2026-12-16.
