# Vendor service tool: what its Write buttons send to a room unit (simulated bus, 2026-12-18)

## What

The Write buttons of the vendor's service tool (WCM-Diagnose 5.5.19, the build with the
Development menu) on the window of room unit `35` (`FS#1+2`), pressed against the simulator
`scripts/toolsim.py` ([doc](../docs/vendor-tool-simulator.md)) and never against a device.
Purpose: the write formats of the tool, to compare with what ebusd and the bridge write
([choice-date-program-writes.md](choice-date-program-writes.md),
[settings-writes.md](settings-writes.md), [register-write-crc.md](register-write-crc.md)).

## How it was established

- **Closed loop.** The tool ran on a second Windows PC without an eBUS adapter or COM port, and
  reached the simulator by its connection type "Mobile" over TCP; the simulator opens no serial
  port. Every write went to the simulated state of the profile `two-wtc-gb-manager-two-em`,
  seeded from `evidence/fixtures.toml` and `bench/toolsim-readings.toml`.
- **One change at a time.** The owner approved the Write tests directly in the chat of the
  session that drove the tool. Each write was announced with its screen, field, old and new
  value; one field was changed, then Write, then Read. The simulator's log was marked per screen
  and read after each step (each telegram with the value before and after in the state).
- What the tool showed after Read is the operator's reading of the screen; the bytes are the
  simulator's log.
- At step 5 the simulator answered registers 296 and 306 "not available", where the real unit
  reads 1 in both ([raw-probe-2026-12-01.md](raw-probe-2026-12-01.md)); field 381 was empty
  for that reason. Both are in `bench/toolsim-readings.toml` since, and the tool's values in 1711
  and 2417 were set back to the real answer `0x8000`.

## Findings

All writes used `09 03 <register lo> <register hi> <value lo> <value hi>`, master `ff`, to the
room unit, acknowledged with an empty answer; no `50 23`, no checksum byte.

| Step | Screen, field, change | Telegrams sent (after `ff 35 09 03 04`) | Read back |
|---|---|---|---|
| 1 | Heating 1, Monday pair 1, on 06:30 → 12:30 | `10 14 48 32` (register 5136: off 18:00, on 12:30) | 12:30 / 18:00 |
| 2 | Heating 1, Tuesday pair 2 empty → 08:00–09:15 | none: the tool would not take an on time before the end of pair 1 (06:30–22:30) and set it to 22:30 itself; Write was not pressed | — |
| 3 | Heating 1, Wednesday pair 1 empty → 08:00–09:15 | `30 14 25 20` (register 5168: off 09:15, on 08:00) | 08:00 / 09:15 |
| 4 | Heating 1, Wednesday pair 1 → empty | `30 14 80 80` | --:-- / --:-- |
| 5 | Engineer HC, 341 minimum supply 8.0 → 23.4 °C | `2b 01 ea 00` (register 299 = 234), then `af 06 00 00` (1711 = 0), `3b 01 ff ff` (315 = 0xffff), `71 09 ff 00` (2417 = 0x00ff) | 23.4; fields 381, 385, 388, 390, 508 still empty |
| 6 | Engineer HC, 341 back to 8.0 | `2b 01 50 00` only | 8.0 |
| 7 | User, 111 type of operation "(0) Prog 1" → "(1) Prog 2" | `12 01 0c 00` (274 = 12), then `1b 01 00 00`, `1c 01 00 00`, `1e 01 00 00`, `1f 01 00 00` (283, 284, 286, 287 = 0: holiday start and end, day and month, were 30.10 and 01.11, year 0) | (1) Prog 2 |
| 8 | User, 111 back to "(0) Prog 1" | `12 01 0b 00` only; the holiday dates stay 0 | (0) Prog 1 |
| 9 | User, 141 holiday 24.12.26 – 02.01.27 (three lists per date: day, month, year in two digits) | `1b 01 18 00`, `1c 01 0c 00`, `1d 01 1a 00`, `1e 01 02 00`, `1f 01 01 00`, `20 01 1b 00` (283–288: day, month, year of start, then of end) | the dates |
| 10 | User, 111 → "(3) Standby", holiday dates set | none: at Write the tool showed "8.0 - 20.0" and "Disabled parameter out of limits" and sent nothing; the screen kept "Standby" until a Read brought back "(0) Prog 1" | (0) Prog 1 |
| 11 | User, 141 holiday dates → "--" | `1b 01 00 00` … `20 01 00 00` (283–288 = 0), then the tab read again | -- |
| 12 | User, 111 → "(3) Standby", holiday dates cleared | none: the same two dialogs as step 10 | (0) Prog 1 |

**Second run, the same day (batch of 19 steps, field 381 loaded with the real unit's value).**
The steps were driven by Windows messages to the tool's controls (no clicks), one step marker
before and after each (`docs/vendor-tool-simulator.md`, "Batches of steps"); the table is the
output of `scripts/toolsim_report.py` on the simulator's log. Steps 3–7 were skipped because step
2 stopped at a dialog. Every change was set back in the next step.

| Step | Screen, field, change | Telegrams sent | Read back |
|---|---|---|---|
| 1 | FS#1+2 User, Read | none; reads 274, 283–288, 317, 64990–64993 only | (0) Prog 1 |
| 2 | FS#1+2 User, 111 → "(3) Standby" | none: the two dialogs of step 10 again, with 381 now "Reduce" and enabled | (0) Prog 1 |
| 8 | FS#1+2 Engineer HC2, Read | none; 20 registers of `75` answered "not available" | 317 radiator 75 °C, 361 8.0, 362 75.0 |
| 9 | Heating 2, Monday pair 1, on 06:00 → 07:15 | `ff 35 09 03 04 10 15 48 1d` (register 5392: off 18:00, on 07:15) | 07:15 |
| 10 | the same, back to 06:00 | `10 15 48 18` | 06:00 |
| 11 | Heating 3, Tuesday pair 1, off 22:00 → 21:45 | `ff 35 09 03 04 20 16 57 18` (register 5664: off 21:45, on 06:00) | 21:45 |
| 12 | the same, back to 22:00 | `20 16 58 18` | 22:00 |
| 13 | Configuration, Read | none | version RS 327.26 |
| 14 | History, opened | `ff 35 09 03 04 9a 0b 00 00` (selector 2970 = 0), then `09 02 9c 0b 02 00` repeated without end: the simulator did not answer that form (corrected since) | entries empty |
| 15–16 | FS#3 (`f5`) Process values and User, Read | none | 112 21.0, 113 14.0 |
| 17 | FS#3 Heating 1, Monday pair 1, on 06:30 → 06:45 | `ff f5 09 03 04 10 14 48 1b` (register 5136: off 18:00, on 06:45) | 06:45 |
| 18 | the same, back to 06:30 | `10 14 48 1a` | 06:30 |
| 19 | FS#3 Engineer HC, Read | none | 341 8.0, 342 75.0 |

- **Programs 2 and 3 follow the same rule as program 1**: register `<day><pair> <0x15 | 0x16>`,
  one telegram per changed pair, and the second room unit (`f5`) takes the same telegrams as `35`.
  The fork defines these registers (`HCProgram2Mon1`, …) and writes the same bytes with `50 23`.
- **Two forms of the `09 02` read.** The tabs give the byte count as one byte
  (`09 02 03 <lo> <hi> 02`), the History tab as a word (`09 02 04 <lo> <hi> 02 00`); the real
  unit answers both `02 <lo> <hi>` ([service-tool-ui-exploration.md](service-tool-ui-exploration.md),
  History). Without an answer the tool asks again and again, and shows the entries empty.
- **The Standby refusal is not field 381.** The User tab of `35` reads no room temperature,
  where the one of `f5` reads more registers (270, 278, 2580 among them) and shows 112 normal room 21.0 and 113 reduced room
  14.0. *Not established:* that the value checked against 8.0–20.0 is a room temperature the
  tool holds for `35` without reading it.

- **A weekly program is written pair by pair.** One telegram per changed pair, register
  `<day><pair> <program>` as read in [service-tool-ui-exploration.md](service-tool-ui-exploration.md);
  bytes: off time, then on time, in quarter hours; `80` in both = unused. After Write the tool
  reads the whole tab again (21 registers). It keeps the three pairs of a day in time order.
- **Same register, same bytes, another service.** For every register written here that the
  fork defines (`HCProgram1Mon1`, `HCProgram1Wed1`, `SupplyMinTemp`, `HolidayStart*`,
  `HolidayEnd*`), ebusd writes the same value bytes to the same register with `50 23` and the
  Weishaupt checksum. The tool's `09 03` is the plain register write of the room units, the one
  they use towards their heating modules.
- **The type of operation.** Register 274 (`OperatingMode`, read only in the fork) took 12 for
  "(1) Prog 2" and 11 for "(0) Prog 1", as the fork's value list says (11, 12, 13 = programs 1, 2,
  3). The tool's list numbers its seven entries 0–6 (Prog 1, Prog 2, Prog 3, Standby, Summer,
  Reduce, Normal), which are not the stored values: the fork's list has 1 = Standby,
  3 = heating, 4 = setback, 5 = holiday/summer. The values of the other entries were not seen.
- **Holiday dates.** Six registers, day, month and two-digit year of the start and of the end;
  the tool shows "--" for a date whose year is 0, even when day and month are stored. Clearing a
  date writes 0 into its three registers.

**Third run, the same day (batch 2): Standby on the second room unit (`f5`).** Its User tab reads
and shows 113 reduced room temperature 14.0. "(3) Standby" went through without a dialog:
`ff f5 09 03 04 12 01 01 00` (274 = 1, `Standby` in the fork's list), then `1b 01`, `1c 01`, `1e 01`,
`1f 01` = 0 (283, 284, 286, 287: the holiday start and end, day and month, were 30.10 and 01.11
with year 0, as on `35` in step 7). Back to "(0) Prog 1": `12 01 0b 00` only. So the refusal on
`35` depends on the room unit, and the unit that passes is the one whose User tab reads its room
temperatures. *Supported, not established:* that the value the tool checks on `35` is a room
temperature it holds without reading it (113, or another).

The History tab of `35` on the corrected simulator: ten `09 03` writes of the selector 2970
(0 … 9), each followed by eight reads `09 02 04 <register> 02 00` of 2971–2979 (no 2974), as on
the real bus; the tab filled.

## The check behind the refusal, read in the code (2026-12-18, nothing run)

Read in the disassembled room-unit window (FS 2.0) of the "b" build:

- **What is checked.** Before any write of the User tab, the tool runs a range check over every
  field of that tab's field list, not only the field that changed. Each field of the list holds
  its register, a minimum, a maximum and a range text; the check passes when the value is within
  the range or equals 32768 (the "no value" answer). The first failing field ends the Write: the
  tool shows that field's range text (the first dialog, "8.0 - 20.0"), then, if the field's control
  is disabled, "Disabled parameter out of limits" (the second dialog); if it is enabled, it moves
  the focus to it. Nothing is sent.
- **Which field.** Not established. The range texts are templates filled with other parameters'
  values (for example "421 - 115": from the value of parameter 421 to that of 115), so "8.0 - 20.0"
  is not written anywhere in the program. The fields of the User list with a minimum of 8.0 hold
  registers 297, 298, 299, 40, 19, 650 and 385; 278 (reduced room temperature) has the fixed
  text "8.0 °C - 30.0 °C" and is ruled out. The failing field is a disabled one on the first room
  unit's User tab.
- **Where its value comes from.** From the window's memory, not from the bus: on the first room
  unit the User tab's Read asks for none of these registers, so the field keeps the value it had
  when the window was built. On the second room unit the same Read asks for 270, 278, 2580, 297,
  298, 40 and 129, the values are in range, and the check passes; that is why Standby passed there.
- **Not explained.** The check does not depend on the type of operation chosen: on the first room
  unit "(1) Prog 2" and "(0) Prog 1" were written in step 7 and 8 before the first refusal (step
  10). What changed the window's state in between is not known.
- **The values of the type of operation.** The window's hidden list, indexed by the stored value:
  1 Standby, 3 Normal, 4 Reduce, 5 Summer, 11–13 programmes 1–3, 14 "as the remote station". The
  fork's `OperatingMode` list has the same values except 14. The hot water mode (P131): 1 Standby,
  3 Normal, 4 Reduce, 11 hot water programme, 12 "as the remote station".

**Batch 3, the same day (first room unit, window opened again after batch 2's bus scan).** The
User tab's Read now asked for the room temperature registers as well (270, 278, 2580, 297, 298,
40, 129 among them), where in batch 1 it asked only for 274, 283–288, 317 and 64990–64993; the
window showed 112 21.0 and 113 14.0. "(1) Prog 2" was written without a dialog
(`ff 35 09 03 04 12 01 0c 00`, 274 = 12), then "(0) Prog 1" (`12 01 0b 00`); no other register
was written, so the holiday dates were left alone. Why the same window reads more registers now
is not established (it was built again, after the "Sim FS" entries and a new bus scan); Standby
was not tried in this state.

**Batch 4, the same day (first room unit, same window as batch 3).** The User tab read 113 14.0.
"(3) Standby" was written without a dialog: `ff 35 09 03 04 12 01 01 00` (274 = 1); then
"(0) Prog 1": `12 01 0b 00`. No other register was written (the holiday dates were all 0, day and
month included, so there was nothing for the tool to reset). **The refusal of steps 10 and 12 and
of batch 1 is a state of the tool's window, not a property of the room unit:** the same unit, with
a window that reads its room temperatures, takes Standby. What put the first window in that state
is not established.

For the assistant and the bridge: none of this applies to a mode write of ours, which writes
register 274 alone, with a value from this list, and reads it back. The tool's check guards its own
screen against values it never read; it says nothing about what the room unit accepts.

## Write behaviours of the tool that the assistant and the bridge must never copy

1. **It writes fields it could not read.** A field whose register answered "not available"
   (`0x8000`) is shown empty, and the next Write of the tab writes a value of the tool's own into
   it (step 5: 0, `0xffff`, `0x00ff`). Not every such field is written (registers 271, 277, 296,
   298, 306, 1710 and 2588 were not). The real room unit answers these registers the same way:
   on 2026-11-19 registers 271, 277, 298, 1710, 1711, 2417 and 2588 read `00 80` there and 315
   `ff ff` ([service-tool-ui-exploration.md](service-tool-ui-exploration.md), Engineer HC), so a
   Write of this tab on the real unit would most likely write 0 into 1711 and `0x00ff` into 2417.
   *Inferred from the simulator and the real reads, not checked on the unit.*
2. **It resets a date it shows as "--".** Writing any field of the User tab wrote 0 into the day
   and month of a holiday period whose year was 0 (step 7), and the restore did not bring them
   back (step 8). On a device, a stored date would be lost.
3. **It refuses a whole Write for one value out of range, and still shows the refused value.**
   Choosing "(3) Standby" was refused with "8.0 - 20.0" and "Disabled parameter out of limits",
   with the holiday dates set (step 10) and cleared (step 12), while "(1) Prog 2" was written
   (step 7). Nothing was sent; the screen kept "Standby" until the next Read. Which value the
   tool checks against 8.0–20.0 °C for Standby is not established: none of the User tab's
   registers (274, 283–288, 317, 64990–64993) holds such a temperature.

The rule for any writer of ours: write only the register of the field the user changed, with a
value read from the device (or given by the user), and read it back.

## What this does not prove

The simulator proves what the tool sends; a real room unit was not written. Whether a real unit
accepts a `09 03` from master `ff`, and what it does with the values of behaviours 1 and 2, is
not known.
