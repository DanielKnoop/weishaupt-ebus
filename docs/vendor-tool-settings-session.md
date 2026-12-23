# Vendor service tool on the simulator: session on the settings' coding

**Ran 2026-12-23**, S3 excepted (the window has no such tab) and with six Write presses instead of
nine; record: [vendor-tool-settings-coding-2026-12-23.md](../evidence/vendor-tool-settings-coding-2026-12-23.md).
For the session that drives the tool on the PC
without eBUS adapter, against `scripts/toolsim.py`. The rules of
[vendor-tool-write-tests.md](vendor-tool-write-tests.md) ("Rules for every batch") apply:
connection proof, never while the real bus is in use, state saved before and restored after, "go"
from the simulator side after every step, no write outside the plan. One rule differs: a Write
press here carries **several changed fields**. Each goes out in its own telegram with its own
register, so the log still tells them apart.

## What it settles, and what it does not

Decision of the owner, 2026-12-23: for the **coding** of these settings (scale, sign, unit, value
list) the vendor's tool is sufficient evidence; no panel reading is needed. For each hypothesis
the session records two directions: the value the tool shows for known bytes, and the bytes it
sends for a value chosen on its screen.

- **Settings:** h002, h003, h004, h005, h014, h015, h016, h017, h018, h024, h423, h424, h425, h426,
  h427, h430, h431, h434.
- **Display values:** h001, h006, h007, h008, h009, h021, h022, h429 and, for the scale or the two
  states only, h010, h012, h019, h020, h428, h439, h440, h441. What makes a real valve, pump or
  input take a state stays a reading on an installation.
- **Address.** The tool reads and writes 3103, 320, 384 and 2661 of the third room unit at its
  module `52`, as our definitions do. It asks 129, 271, 277, 303, 304, 2560, 2578, 2588 and 3105 at
  the room unit (`f5`), where our hypotheses read them at the module: there the session proves the
  coding of the register, not its place on the module, which rests on the module's own answers.
- **Not reachable:** h421 and h422 (the tool reads the boiler's memory, not these registers); h432,
  h433 and h435 (in no form of the tool).
- **Never proven here:** that a real device accepts or applies a value.

## Preparation (simulator side)

Profile `two-wtc-gb-manager-two-em`, `--unknown nan`, state of the last campaign. `save`, copy the
state to `state-before-S.json`, **then** type the seeds. They are test values, not readings, and
fill every field of the tabs used: the tool writes values of its own into fields it could not read
(1711, 315 and 2417 were seen; [record](../evidence/vendor-tool-writes-room-unit.md)). The holiday
days and months are set to 0 because the User tab resets a date without a year.

```
set f5 reg 45 100
set f5 reg 129 15
set f5 reg 271 5
set f5 reg 277 0
set f5 reg 282 0
set f5 reg 283 0
set f5 reg 284 0
set f5 reg 286 0
set f5 reg 287 0
set f5 reg 297 600
set f5 reg 298 300
set f5 reg 303 100
set f5 reg 304 50
set f5 reg 306 1
set f5 reg 315 65535
set f5 reg 443 250
set f5 reg 444 3
set f5 reg 1556 30
set f5 reg 1711 0
set f5 reg 1712 0
set f5 reg 1713 0
set f5 reg 2204 550
set f5 reg 2205 4
set f5 reg 2206 3
set f5 reg 2207 8
set f5 reg 2208 550
set f5 reg 2209 14
set f5 reg 2210 8
set f5 reg 2417 255
set f5 reg 2418 20
set f5 reg 2560 50
set f5 reg 2578 0
set f5 reg 2588 10
set f5 reg 2651 0
set f5 reg 3105 0
set f5 reg 5105 0
set f5 reg 5107 0
set f5 reg 65012 88
set 52 reg 128 50
set 52 reg 320 0xffe2
set 52 reg 384 120
set 52 reg 1710 0
set 52 reg 2661 1
set 52 reg 3103 0xfff1
```

**Step 0, connection proof:** test value −35.1 °C (`set f5 reg 2586 0xfea1`), read on the Process
values tab of FS#3 (`f5`). Go on only if the tool shows it and the log holds that read.

## Steps

Name a field by its label and register: its number depends on the version of the window. A field
that is greyed out, or a list without the entry, is a result: note it, leave it, go on with the
others. A range dialog: note its text, press OK, Read, stop that tab. If a Write asks to send the
whole tab because nothing changed, answer No.

### S1: FS#3 (`f5`), User tab (3 Write presses)

S1.1 Read: no write in the log; every field filled; note what each field below shows.
S1.2 to S1.4: choose the values, one Write, wait for "go", Read.

| For | Field | Register | S1.1 shows | S1.2: choose → telegram | S1.3: choose → telegram | S1.4: choose → telegram |
|---|---|---|---|---|---|---|
| h014 | setpoint reduction while solar yield | 129 at `f5` | raw 15 = 1.5 K | 2.5 K → `ff f5 09 03 04 81 00 19 00` | 10.0 K → `ff f5 09 03 04 81 00 64 00` | off → `ff f5 09 03 04 81 00 00 00` |
| h024 | switch-on advance | 2418 at `f5` | raw 20 = open: note the text of the entry | the next entry of the list → `ff f5 09 03 04 72 09 19 00` if one entry is 5 raw | the last entry of the list → `ff f5 09 03 04 72 09` + the value sent | off → `ff f5 09 03 04 72 09 00 00` |

### S2: FS#3 (`f5`), Engineer HC1 tab (3 Write presses)

S2.1 Read: no write in the log; every field filled; note what each field below shows.
S2.2 to S2.4: choose the values, one Write, wait for "go", Read.

| For | Field | Register | S2.1 shows | S2.2: choose → telegram | S2.3: choose → telegram | S2.4: choose → telegram |
|---|---|---|---|---|---|---|
| h017 | outside sensor correction | 3103 at `52` | raw -15 = −1.5 K | 2.5 K → `ff 52 09 03 04 1f 0c 19 00` | −4.0 K → `ff 52 09 03 04 1f 0c d8 ff` | 0.0 K → `ff 52 09 03 04 1f 0c 00 00` |
| h424 | frost protection | 2560 at `f5` | raw 50 = 5.0 °C | −3.5 °C → `ff f5 09 03 04 00 0a dd ff` | −10.0 °C → `ff f5 09 03 04 00 0a 9c ff` | — |
| h426 | minimum pump speed | 304 at `f5` | raw 50 = 50 % | 45 % → `ff f5 09 03 04 30 01 2d 00` | 20 % → `ff f5 09 03 04 30 01 14 00` | — |
| h425 | maximum pump speed | 303 at `f5` | raw 100 = 100 % | 90 % → `ff f5 09 03 04 2f 01 5a 00` | — | — |
| h018 | pump speed variant | 3105 at `f5` | raw 0 = by operating level | by curve → `ff f5 09 03 04 21 0c 01 00` | — | by operating level → `ff f5 09 03 04 21 0c 00 00` |
| h004 | delay WTC | 1556 at `f5` | raw 30 = 30 s | 120 s → `ff f5 09 03 04 14 06 78 00` | 240 s → `ff f5 09 03 04 14 06 f0 00` | 0 s → `ff f5 09 03 04 14 06 00 00` |
| h005 | screed drying function | 282 at `f5` | raw 0 = off | curing heating → `ff f5 09 03 04 1a 01 02 00` | functional then curing heating → `ff f5 09 03 04 1a 01 03 00` | functional heating → `ff f5 09 03 04 1a 01 01 00` |
| h431 | screed drying day | 2578 at `f5` | raw 0 = 0 | 3 → `ff f5 09 03 04 12 0a 03 00` | 7 → `ff f5 09 03 04 12 0a 07 00` | — |
| h002 | room thermostat function | 2588 at `f5` | raw 10 = 1 K (by the form’s offset; our claim leaves it open) | 2 K → `ff f5 09 03 04 1c 0a 14 00` | off → `ff f5 09 03 04 1c 0a f6 ff` | day off → `ff f5 09 03 04 1c 0a 00 00` |
| h015 | room influence P | 271 at `f5` | raw 5 = 5 | 12 → `ff f5 09 03 04 0f 01 0c 00` | 20 → `ff f5 09 03 04 0f 01 14 00` | 1 → `ff f5 09 03 04 0f 01 01 00` |
| h016 | adaptation | 277 at `f5` | raw 0 = off | on → `ff f5 09 03 04 15 01 01 00` | — | off → `ff f5 09 03 04 15 01 00 00` |
| h003 | function of input H1 | 2651 at `f5` | raw 0 = standby with frost protection | setback level → `ff f5 09 03 04 5b 0a 01 00` | normal level → `ff f5 09 03 04 5b 0a 02 00` | — |

### S3: FS#3 (`f5`), Engineer DHW tab (3 Write presses)

S3.1 Read: no write in the log; every field filled; note what each field below shows.
S3.2 to S3.4: choose the values, one Write, wait for "go", Read.

| For | Field | Register | S3.1 shows | S3.2: choose → telegram | S3.3: choose → telegram | S3.4: choose → telegram |
|---|---|---|---|---|---|---|
| h423 | DHW switching differential | 320 at `52` | raw -30 = −3.0 K | −4.5 K → `ff 52 09 03 04 40 01 d3 ff` | −10.0 K → `ff 52 09 03 04 40 01 9c ff` | −1.0 K → `ff 52 09 03 04 40 01 f6 ff` |
| h427 | maximum DHW charging time | 384 at `52` | raw 120 = 120 min (12 × 10 min if the raw value counts minutes) | 60 min → `ff 52 09 03 04 80 01 3c 00` | 180 min → `ff 52 09 03 04 80 01 b4 00` | off → `ff 52 09 03 04 80 01 00 00` |
| h430 | function of input H1 | 2661 at `52` | raw 1 = (1) heat source lock | (2) circulation request → `ff 52 09 03 04 65 0a 02 00` | (0) standby with frost protection → `ff 52 09 03 04 65 0a 00 00` | (1) heat source lock → `ff 52 09 03 04 65 0a 01 00` |
| h434 | legionella start time | 65012 at `f5` | raw 88 = 22:00 | 08:30 → `ff f5 09 03 04 f4 fd 22 00` | 23:45 → `ff f5 09 03 04 f4 fd 5f 00` | 00:00 → `ff f5 09 03 04 f4 fd 00 00` |

### S4: display values (no write)

Console `set`, then Read on the tab; note exactly what the tool shows, with its unit.

| Step | Where | Seed | Expected on the screen | For |
|---|---|---|---|---|
| S4.1 | FS#3, Process values | `52`: 12 = 55, 1257 = 421, 645 = 50, 83 = 1, 86 = 1, 87 = 0, 100 = 1; `f5`: 14 = 487 | 5.5 °C, 42.1 °C, 50, on, on, off, on; 48.7 °C | h022, h428, h439, h440, h019, h020, h441, h429 |
| S4.2 | the same | `52`: 86 = 0, 87 = 1, 83 = 0, 100 = 0, 645 = 100 | off, on, off, off; 100 | the same: which of the two fields follows 86, which 87 |
| S4.3 | FS#3, Configuration | `52`: 65019 = 0, then 1, 2, 3, a Read after each | manual off, manual on, auto off, auto on | h021 |
| S4.4 | system manager, Process values | `15`: 118 = 612, 120 = 405, 425 = 55, 426 = 128, 2600 = 1, 2702 = 1 | 61.2 °C, 40.5 °C, 5.5 V, 12.8 mA, H1 and MFA 2 on | h006, h007, h008, h009, h010, h012 |
| S4.5 | system manager, status | `15`: 274 = 0, 1, 5, 11, 20, a Read after each | service, standby, summer, automatic, standby WTC | h001 |

h429 and h428 read a module; the tool shows register 14 of the room unit, so S4.1 gives h429 its
scale only.

## What counts as a result

- **Agrees:** the bytes and the screen are those of the tables. The record quotes both, and the
  coding is settled.
- **Differs:** the claim is corrected from the log, not the table from the claim. Three rows are
  open on purpose: h002 (whether raw 10 is "1 K" or "day off"), h024 (the unit of the switch-on
  advance, and what one entry is worth) and h427 (minutes, or tens of minutes).
- **A field that could not be changed:** its display alone is recorded, and the hypothesis keeps
  the direction it lacks.

## Restore

`save`; `scripts/toolsim_statediff.py state-before-S.json toolsim-state.json` is the record of the
session; send the commands of `--restore`, `save`, and the diff must print `identical`.

## After the session

One record under `evidence/` (telegrams, screens, build of the tool). Before any promotion, the
owner's decision above goes into [hypotheses.md](hypotheses.md) ("Promotion and refutation"), with
its limit: coding only, never a state of a real device.
