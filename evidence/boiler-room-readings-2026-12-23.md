# Boiler-room readings and heating run, 2026-12-23

## What

Displays read on site on 2026-12-23 from 15:19, output tests of the room units and of the system
manager, and a heating run of about 30 minutes (16:13 to 16:48). It settles the scale of register 2418
(switch-on advance, h024), reads two settings whose coding the vendor's tool gives (h003, h004), and
confirms on the spot the pump and valve fields of `HcMode` and `dhwload` of the manager's broadcast.

Installation: two WTC-GB boilers, one system manager (`15`), one room unit for circuits 1 and 2
(`35`, `75`), one for circuit 3 (`f5`), heating modules at `51` and `52`.

## How it was established

- The operator read the screens and watched pumps and valve motors; times are those of the answers.
- Bus values come from ebusd's log and the values it publishes, read only. Nothing was written from
  this workbench: the output tests, the settings changed for the run and their return are the
  operator's own, at the displays.
- The registers of the open state hypotheses (2600, 2702, 65008, 65010, 86, 87) were **not** read.

## Displays

| Device | Screen | Shown | On the bus | Result |
|---|---|---|---|---|
| unit for circuits 1 and 2 | 161 "Anticipation #2" | 20 min | 2418 = `14 00` (20) at `35` and `75`, read 2026-12-18 | raw value in **minutes**, factor 1 |
| unit for circuits 1 and 2, unit for circuit 3 | 503 "Optim. Démarr", "Max" | 00:45 h | `SwitchOnRuntime` 45 min | agree |
| the same | 503, "Réel" | 00:14 h | not read at that moment | second value after 00:24 h on 2026-11-29; no comparison |
| unit for circuit 3 | 401 "H1-fct chauf" | Standby | 2651 = `00 00` at `f5` (survey of 2026-11-19) | agree |
| unit for circuit 3 | 430 "Décalage WTC" | 0 s | 1556 = `00 00` at `f5` (survey of 2026-11-19) | agree, unit seconds; 0 does not show the scale |
| unit for circuit 3 | 502 "Lim antigel" | 0 | `FrostProtectionLimitTemp` 0.0 °C (retained value) | agree |
| system manager | 575 / 581 | −5.0 K / 08:30 | `DHWSwitchDiff` −5.0 K / `LegionellaStartTime` 08:30 (retained values) | agree |
| boiler 1 | P32 / P34 / P37 | 4 / ---- / 100 | 4.0 K / 0 / 100 | agree |
| boiler 1 | P38 | not in the menu | 100 | not comparable |
| boiler 1 | P13 / P14 / P15 | 9 / 2 / 7 | same, from the vendor's tool | agree |

**Register 2418.** The vendor's form gives the factor 0.2 and no unit. The display shows the raw value
as minutes. The factor would be the index of a list in steps of 5 minutes: inferred, not seen. The
screen names circuit 2 ("#2"); the counterpart of circuit 1 was not looked at. Both addresses belong
to the same unit and answered the same 20.

Not on these room units: 402, 469, 602, 607, 427, 428, 467, 468 (not found or not looked for).

Vendor codes of the messages, from these screens and those of
[2026-11-29](on-site-displays-2026-11-29.md):

| Message | Circuits | Code | From |
|---|---|---|---|
| `InputH1Function` | `fs1`, `fs2`, `fs3` | P401 | screen 401 on both units, 2026-11-29 |
| `WTCDelay` | `fs3` | P430 | screen 430 on the unit for circuit 3, both days |
| `WTCDelay` | `fs2` | P470 | screen 470 of "Réglage #2", 2026-11-29 |
| `WTCDelay` | `fs1` | P430 | not seen on that unit: 421 to 430 are a unit's own circuit, and the vendor's form has 430 |
| `SwitchOnAdvance` | `fs2` | P161 | screen 161 "Anticipation #2", 2026-12-23 |

## Answers of the devices at the addresses of the messages

For the settings whose coding comes from
[vendor-tool-settings-coding-2026-12-23.md](vendor-tool-settings-coding-2026-12-23.md): what the
devices of this installation answered, in the sessions of
[2026-12-18](ebusd-test-session-2026-12-18.md), [2026-12-19](ebusd-test-session-2026-12-19.md) and in the
[register survey](register-survey/README.md) of 2026-11-19.

| Register | Setting | At | Answer |
|---|---|---|---|
| 2588 | room thermostat function | `51`, `52` | `0a 00` (1 K) |
| 129 | setpoint reduction with solar yield | `51`, `52` | `00 00` |
| 271 | room influence P | `51`, `52` | `05 00` |
| 277 | adaptation | `51`, `52` | `00 00` |
| 3103 | outside sensor correction | `51`, `52` | `00 00` |
| 3105 | pump speed variant | `51`, `52` | `00 00` |
| 2560 | frost protection temperature | `51`, `52` | `32 00` (5.0 °C), survey only |
| 303 / 304 | maximum / minimum pump speed | `51`, `52` | `64 00` / `32 00` (100 % / 50 %), survey only |
| 2578 | screed drying day | `51`, `52` | `00 00`, survey only |
| 2651 | function of input H1 | `35`, `75`, `f5` | `00 00`, at `35` and `f5` survey only |
| 1556 | delay WTC | `35`, `75`, `f5` | `00 00`, at `35` and `f5` survey only |
| 282 | screed drying function | `35`, `75`, `f5` | `00 00`, at `f5` survey only |
| 2418 | switch-on advance | `35`, `75` | `14 00`; `f5` has no value (`00 80`) |

"Survey only": read in a request for four registers, not with the message's own request. The pumps of
this installation run on or off, so 303 and 304 have no visible effect here.

## Heating run: normal running

| Field | Seen on site | On the bus |
|---|---|---|
| `HcMode` pump, module `52` | pump of circuit 3 runs (16:15) | on at 16:15:59 |
| `HcMode` pump, module `51` | pump of circuit 2 runs (16:18) | on at 16:17:40 |
| `HcMode` valve closing, module `52` | valve 3 closes (16:30) | on at 16:27:40, flow above its setpoint |
| `HcMode` valve opening, module `51` | valve 2 opens (16:30) | on at 16:27:40, flow below its setpoint |
| manager's broadcast, `dhwload` | charging pump runs (16:21), then stands still (16:39) | on from 16:20:12 at the latest, off at 16:38:42 |

- One valve direction was seen on each module. The end of the pump run (off between 16:48:00 and
  16:48:20) was seen on the bus only.
- `PowerDemand` status of the room units: 0 in the holiday program, 85 in standby by H1, 187 while
  heat is asked for, on both units.
- The heat demand of module 1's circuit was on without its pump running: the demand does not show
  that a pump runs.
- H1 of module `51` (2601) went from 1 to 0 at 16:45:42 and back to 1 at 16:49:25; status went from 85
  to 187 at 16:45:56, the direction recorded on 2026-11-29 (1 = closed, standby). Earlier in the run
  it was 1 with status 187; which H1 function that unit had then was not noted. What switched the
  contact is not established. A demand relay of the thermostatic valves of circuit 2 is the
  likely cause: its output was off (seen on site at 17:00) with all valves closed and the input at 1
  (16:58). Relay on with the input at 0 was not seen.
- Circuit 2 stayed cold (flow below 20 °C) with its pump on and its valve opening for 20 minutes, until the
  thermostatic valves of ten radiators were opened: 22.8 °C at 16:43:43, 45.6 °C at 16:47:21. The two
  fields were right; there was no flow.
- The presence key did not lift the H1 standby of circuit 3; setting 401 to "Normal" did.

## Output tests

Screen 403 of the room units, circuits 3 and 2, pump and valve watched on site. The unit writes to
its module (`f0` to `52`, `70` to `51`, `09 03`):

| Test | 2592 (`20 0a`) | 105 (`69 00`) |
|---|---|---|
| screen open, all off | `00 40` | `01 00` |
| pump on | `01 40` | `03 00` |
| valve "open" | `02 40` | `05 00` |
| valve "closed" | `04 40` | `06 00` |
| screen left | `00 00` | `00 00` |

- In test mode 2592 carries bit 0 pump, bit 1 open, bit 2 close, bit 14 test; 105 is a code. The
  same on both modules.
- **In normal running 2592 stayed `00 00`** in every telegram looked at, with pumps running and valves
  moving. The values recorded in spring ([outputs-and-faults-history.md](outputs-and-faults-history.md),
  "Not established") are not explained by this. No definition is made from it.
- `HcMode` does not follow outputs forced by screen 403, nor does the manager's broadcast follow
  those forced by its screen 527.
- Screen 527 of the manager: VA starts the hot-water charging pump. The relays of MFA 1 and MFA 2 click. For MFA 2 no
  pump starts, none being connected. For MFA 1 the operator, asked about a feed pump, saw nothing run; the pump
  wired to it, that of the sludge separator, was not looked at (wiring given by the owner on 2026-12-24,
  [h1-demand-relays-and-outputs-history.md](h1-demand-relays-and-outputs-history.md)).

## Date

2026-12-23. Record written the same day.

## Not established

- 2702 (h012) and 2600 (h010) were not read beside an observation: both stay open.
- 1556 at a value other than 0 on a real unit; 2418 at a second value.
- What drives H1 of module `51`: answered on 2026-12-24, the demand relay of circuit 2
  ([h1-demand-relays-and-outputs-history.md](h1-demand-relays-and-outputs-history.md)).
- The code of the presence key: no effect was visible in the holiday program.
