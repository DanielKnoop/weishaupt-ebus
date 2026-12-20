# System manager `15`: vendor tool screen against the bus (2026-12-20)

## What

A read-only pass of the vendor service tool on the system manager, to settle the items that the
4.0.0 inventory listed as "never read": the hot-water and circulation programs of `15`
(registers 5904–6002 and 6672–6770) and registers 320 and 671. Result: **no new definition**.
The programs were read on the bus on 2026-11-17 ([modules-programs.md](modules-programs.md)), and
the tool shows the same schedule today. Registers 320 and 671 are defined already. The pass also
corroborates eleven defined `ka` settings. It is the first direct tool comparison for two of
them, `DHWMaxTemp` and `DHWMaxLoad`, whose meaning rested on elimination.

## Equipment

Kromschröder WCM system: system manager at `15` (software 6618), two condensing boilers in
cascade, three room units, heating modules. Vendor service tool on the service PC, read only
(no value was changed, no write button pressed; AGENTS.md rule 7).

## How it was established

1. The tool's system manager window was opened and each tab read with the tool's own read
   button. The values on screen were noted with the time of the read (local time):
   - hot-water program, read 11:49:19;
   - circulation program, read 11:49:46;
   - hot-water settings and heating-circuit settings, about 11:51.
2. **No bus frames were captured.** The bridge's ebusd TCP port is closed by the add-on's
   guards, so the bus traffic of the tool's reads could not be grabbed. The values below are
   screen values.
3. For comparison:
   - the bus answers on record (the 2026-11-17 program reads; the register survey and the
     ebusd window of 2026-12-18 for the settings);
   - the bridge's MQTT snapshot of the defined `ka` messages, read the same day. The bridge
     does not give the snapshot's age.
4. Register to parameter: the tool's register list
   ([register-candidates.csv](register-candidates.csv)), as for the earlier passes.

## Result

### Programs (registers 5904–6002 and 6672–6770)

The 42 registers are `50 22` address `<day><slot>` sub-byte `17` (hot water) and `1a`
(circulation): 5904 is `0x1710`, Monday slot 1 of the hot-water program. The system manager's
window has no heating program: the tool shows only a hot-water and a circulation program for it.

| program | tool screen 2026-12-20 | bytes on record 2026-11-17 | agree |
|---|---|---|---|
| hot water, slot 1 | 09:00 to 16:00 Monday, Tuesday, Thursday, Friday; Wednesday, Saturday, Sunday off | `40 24` (09:00 to 16:00) on those four days, `80 80` (disabled) on the others | yes, 7 of 7 days |
| hot water, slots 2 and 3 | off on every day | `80 80` on all 14 | yes |
| circulation, all slots | off | `80 80` on all 21 | yes |

The schedule did not change between the two dates. The process values agree with it: the
pass fell on a Sunday, whose hot-water slot is disabled, and the tool showed the hot-water
setpoint in force as 8.0 °C, the setback setpoint below.

What it supports: the reading of [modules-programs.md](modules-programs.md) that `15` holds the
hot-water program the installation applies, now matched to the tool's display. Those slots
are defined at `50` (`DHWProgram…`, `CircProgram…` of `50.w.em1`), identical on 42 of 42 slots.
Defining them again at `15` would copy the same messages; that record's decision stands.

### Settings (tool parameter, register, defined message)

| tool parameter | register | screen | defined `ka` message | bus on record | MQTT 2026-12-20 | agree |
|---|---|---|---|---|---|---|
| 572 hot-water setpoint | 19 | 50.0 °C | `DHWSetpoint` | yes | 50 | yes |
| 573 hot-water setback setpoint | 650 | 8.0 °C | `DHWSetbackTemp` | `50 00` = 8.0 | 8 | yes |
| 574 hot-water maximum | 385 | 60.0 °C | `DHWMaxTemp` | `58 02` = 60.0 | 60 | yes |
| 575 switching differential | 320 | −5.0 K | `DHWSwitchDiff` | yes | −5 | yes |
| 576 setpoint exceeded | 45 | 10.0 K | `DHWExceeded` | yes | not in the snapshot | not compared |
| 577 charging time | 384 | off | `DHWLoadTime` | yes | 0 | yes |
| 578 maximum load in hot-water mode | 5106 | 100 % | `DHWMaxLoad` | `64 00` = 100 | 100 | yes |
| 579 legionella function | 257 | Monday | `DHWLegionellaDay` | yes | Monday | yes |
| 580 legionella setpoint | 1415 | 60.0 °C | `LegionellaSetpoint` | yes | 60 | yes |
| 581 legionella time | 65012 | 08:30 | `LegionellaStartTime` | `22 00` = 34 quarter hours | 08:30 | yes |
| 582 circulation with legionella | 5107 | unchecked | `CircWithLegionella` | yes | off | yes |
| 583 circulation time | 2481 | 10:00 min | `LegionellaCirculationTime` | yes | 600 (s) | yes |

The parameter column of `register-candidates.csv` gives 581 for 5107 and 582 for 2481. The
screen and the values place 5107 at 582 and 2481 at 583. The defined messages carry the
meaning that agrees with the screen; only that column is off by one for these two rows.

Register 671 (`RegulationP`, MQTT 100) belongs to the tool's heating-circuit parameter 539,
which the tool left empty after a read, as it did 535 to 562. Nothing to compare.

## Not verified

- No bytes were captured during this pass. The agreement rests on bytes read on earlier
  dates, and on the bridge's snapshot, whose age is not known.
- The tool's heating-circuit settings 533–562 and 593–594 stayed empty after a read; whether
  the tool does not read them from this software version is not known.
- `DHWExceeded` is not in the bridge's snapshot, so the 10.0 K on screen is not compared.
