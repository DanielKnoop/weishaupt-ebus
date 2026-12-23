# Vendor service tool on the simulator: the coding of the settings, 2026-12-23

## What

The session of [docs/vendor-tool-settings-session.md](../docs/vendor-tool-settings-session.md), run
on 2026-12-23 from 14:45 to 16:45: what the vendor's service tool (WCM-Diagnose 5.5.19, build `b`) shows for
known register bytes, and which bytes it sends for a value chosen on its screen. Profile
`two-wtc-gb-manager-two-em` of `scripts/toolsim.py`, windows of the third room unit (`f5`, module
`52`, shown as version 327.26) and of the system manager (`15`, 266.18).

It proves the **coding** of these registers in the vendor's software (scale, sign, unit, value list).
It proves nothing about a real device: not that a real unit accepts the value, nor what a real
valve, pump or input does.

## How it was established

- **Closed loop.** The tool ran on the PC without an eBUS adapter; the simulator opens no serial port.
- **Connection proofs.** A test value in register 2586 of `f5`, shown by the tool: −35.1 °C (raw
  `a1 fe`) twice, then −34.2 °C (`aa fe`) just before the writes. The first connection was lost at
  14:53 (the simulator's computer went to sleep), before any write.
- **One rule set aside by the owner.** The written rules ask that the tool be closed on the service PC
  of the real bus. The owner had the writes started without waiting for that; the third connection
  proof stood in for it.
- **Bytes** come from the simulator's log, split by step markers; what the tool showed is the
  operator's reading of the screen. Log and state files stay outside the repository.
- **Restore.** The state was compared with the saved one after the restore: `identical`.

## Settings: shown and written

Six Write presses, 31 telegrams: 30 for the changed fields and one the tool added (below). No
dialog appeared. Every changed field was read back by the tool as chosen. "Written" gives value → the
register's bytes in `ff <address> 09 03 04 <register> <bytes>`.

| Hypothesis | Tool field | Register, asked at | Shown for the seeded bytes | Written |
|---|---|---|---|---|
| h014 | 114 setpoint reduction while solar yield | 129, `f5` | `0f 00` 1.5 K | 2.5 K → `19 00`; 10.0 K → `64 00`; 0 → `00 00` (read back "0.0") |
| h017 | 325 external sensor correction | 3103, `52` | `f1 ff` −1.5 K | 2.5 K → `19 00`; −4.0 K → `d8 ff`; 0.0 K → `00 00` |
| h003 | 331 H1 function | 2651, `f5` | `00 00` standby with frost protection | reduced level → `01 00`; normal level → `02 00` |
| h424 | 346 frost protection | 2560, `f5` | `32 00` 5.0 °C | −3.5 °C → `dd ff`; −10.0 °C → `9c ff` |
| h426 | 347 minimum pump speed | 304, `f5` | `32 00` 50 % | 45 % → `2d 00`; 20 % → `14 00` |
| h425 | 348 maximum pump speed | 303, `f5` | `64 00` 100 % | 90 % → `5a 00` |
| h018 | 349 speed variation | 3105, `f5` | `00 00` operating level | reference line → `01 00`; operating level → `00 00` |
| h004 | 350 delay WTC | 1556, `f5` | `1e 00` 30 s | 120 s → `78 00`; 240 s → `f0 00`; 0 s → `00 00` |
| h005 | 351 screed function | 282, `f5` | `00 00` off | screed heating → `02 00`; functional and screed heating → `03 00`; functional heating → `01 00` |
| h431 | 352 screed day | 2578, `f5` | `00 00` 0 | 7 → `07 00` (the field is greyed while 351 is off) |
| h002 | 388 room thermostat | 2588, `f5` | `0a 00` 1K | 2K → `14 00`; off → `f6 ff`; day off → `00 00` |
| h016 | 390 adaption | 277, `f5` | `00 00` 0 (off) | 1 (on) → `01 00`; 0 (off) → `00 00` |
| h015 | 508 room influence P | 271, `f5` | `05 00` 5 | 12 → `0c 00`; 20 → `14 00`; 1 → `01 00` |

- **h002 is settled for the coding:** signed tenths of a kelvin, with −1.0 for "off" and 0 for "day off";
  the list is Off, Day Off, 1K, 2K, 3K. The claim's list index (1.0 = off or day off) is wrong:
  raw 10, read on both modules of the installation, is **1 K**. 3K was not written.
- **Address.** 3103 is asked and written at the module. The other twelve registers were asked at the room
  unit, where the hypotheses h002, h014, h015, h016, h018, h424, h425, h426 and h431 read the module:
  here only their coding is proven, their place on the module rests on the module's own answers.
- **The tool erased a setting nobody touched.** It read 296 (building construction) as 1, left field
  385 empty, and the first Write of the tab sent `28 01 00 80` ("no value"). Known since
  [vendor-tool-writes-room-unit.md](vendor-tool-writes-room-unit.md); on a real unit this Write would
  put the setting at risk. The second and third Write, with 296 already without a value, did not send it.

## Display values

| Hypothesis | Tool field | Register | Shown |
|---|---|---|---|
| h022 | external temperature | 12 at `52` | `37 00` 5.5 °C; `e2 ff` −3.0 °C |
| h439 | %PWM mixer pump | 645 at `52` | 50 → 50; 100 → 100 |
| h019 | mixer open | 86 at `52` | 1 ticked, 0 not |
| h020 | mixer closed | 87 at `52` | 0 not ticked, 1 ticked (86 and 87 were swapped between two reads) |
| h021 | voltage (Configuration) | 65019 at `52` | 0 "Manual Off", 1 "Manual On", 2 "Auto Off", 3 "Auto On" |
| h008 | control voltage | 425 at `15` | 55 → 5.5 V |
| h009 | control current | 426 at `15` | 128 → 12.8 mA |
| h010 | input H1 | 2600 at `15` | 1 ticked, 0 not |
| h012 | output MFA 2 | 2702 at `15` | 1 ticked, 0 not |
| h001 | operation mode | 274 at `15` | 0 "Service", 1 "Standby", 5 "Summer", 11 "Automatic", 20 "Standby WTC" |

- For 274 = 0 the Engineer HC tab showed "Standby" while Process values showed "Service"; its list has
  four entries only (Standby-WTC, Standby, Automatic, Summer), none for service.
- 82 = 1 / 0 ticks and clears "Mixer pump".

## Not reached

- **h024** (2418): this variant of the User tab does not show field 161, and the tab did not ask the register.
- **h423, h427, h430, h434:** this window has no Engineer DHW tab.
- **h006, h007** (118, 120), **h428** (1257), **h429** (14), **h440** (83), **h441** (100): not asked by these
  windows with this configuration.
