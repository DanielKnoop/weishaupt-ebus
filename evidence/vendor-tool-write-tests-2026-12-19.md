# Vendor tool write tests on the simulator, 2026-12-19

The batches of [vendor-tool-write-tests.md](../docs/vendor-tool-write-tests.md), run one at a time
on the owner's go. The vendor service tool (version 5.5.19) ran on a PC with no eBUS adapter,
connected over TCP ("Mobile") to the simulator on our installation's profile
(`two-wtc-gb-manager-two-em`). No real bus took part. Times are the simulator's.

## Restart onto the new code

The simulator was restarted onto the code with `unset` and the `50 01` handling. The reloaded state
was `identical` to the state saved before the restart; it listened on one address for the PC only
and held no serial device.

## W0: connection proof (no write)

- First run: the test value was set on register 12 at `35`, which the first room unit's Process
  values tab does not read. The tool showed 11.2 °C, the recorded mixed outside temperature
  (register 2586) answered by the simulator, read from the PC between the step markers. Not the
  planned proof: run again.
- Second run: test value −33.0 °C (`0xfeb6`) on register 2586. The tool showed "Mixed external
  temperature" −33.0 °C; the log holds `ff 35 09 02 03 1a 0a 02` answered `b6 fe` between the
  markers. The tool's options showed interface W-EA/Modem, connection Mobile, no COM port. No
  write in the log. Restored: `identical`.

## W1: room unit `35`, User, field 112 (normal room temperature, register 5)

| Step | Action | Tool shows | Frame in the log | As planned |
|---|---|---|---|---|
| 0 | connection proof, test value −33.1 °C (`0xfeb5`) on 2586 | −33.1 °C | `09 02` reads of 2586 answered `b5 fe`; no write | yes |
| 1 | User, Read | 112 = 21.0 °C | reads only | yes |
| 2 | 112: 21.0 → 21.5, Write, Read | no dialog; 21.5 °C read back | `ff 35 09 03 04 05 00 d7 00`, the only write (register 5: 210 → 215) | yes |
| 3 | 112: 21.5 → 21.0, Write, Read | 21.0 °C | `ff 35 09 03 04 05 00 d2 00`, the only write (215 → 210) | yes |

After step 3 the state was `identical` to the state saved before the batch, with no restore
command needed.

Against ours: the tool writes register 5 of `35` with the value bytes of our write message
(`ff 35 50 23 05 <check> 05 00 d7 00` for 21.5 °C), unsigned tenths; the User tab writes only the
changed field (no extra write, unlike the Engineer HC tab of batch 1). Confirms the comparison's
row for this register.

## W2: room unit `35`, Engineer HC, field 382 (frost protection limit, register 702): stopped

The plan named the field 502, its number in the other version of the room unit window; the tool
numbers it 382 in ours (same register, same list). The driving session stopped on the mismatch
before writing, and went on once the target was confirmed.

| Step | Action | Tool shows | Frames in the log | As planned |
|---|---|---|---|---|
| 0 | connection proof, −33.2 °C (`0xfeb4`) on 2586 | −33.2 °C (11.2 °C for an instant on opening, before the window's first read) | `09 02` reads of 2586 answered `b4 fe`; no write | yes |
| 1 | Engineer HC, Read | 382 = 0; 316 Radiator 60 °C, 318 weather compensated, 341 8.0, 342 75.0, 343 parallel, 381 reduce, 383 45 min; the fields below empty or disabled | reads only; 296 answered `01 00` | yes |
| 2 | 382: 0 → −5, Write (−6 picked by mistake, reported at once) | −6 | `af 06 00 00` (1711 = 0), `be 02 c4 ff` (702 = −60), **`28 01 00 80` (296 = `0x8000`, was 1)**, `71 09 ff 00` (2417 = `0x00ff`) | **no: 296 not planned; batch stopped** |

**New behaviour of the tool: it overwrites a value it read with "no value".** Register 296
(building construction, field 385, heavy/light) answered 1, the real unit's recorded value, yet the
field was not shown with it, and the tab's Write put `0x8000` into it. In batch 1 the tool wrote its
own values into fields that had read "no value"; here it erased a setting that read fine. On the
real unit an Engineer HC Write would most likely do the same. *Seen on the simulator only.* For
the assistant and the bridge: never write a whole tab; write one register, from a value read back.

The value bytes agree with the comparison: 702 is signed tenths (−6 → `c4 ff`).

State at the stop (saved), against the state before W2: 296 1 → `0x8000`, 702 0 → `0xffc4`, 1711
`0x8000` → 0, 2417 `0x8000` → `0x00ff`. No other write.

Read on the screen after the stop, with no click: at step 1 field 385 was enabled but empty
(though 296 read 1); field 388 (room thermostat) and the fields below it were disabled and empty.
After the Write, 385 is empty and disabled. Why the tool shows no item for 1 is not known: the
catalogue's list for 296 is heavy/light, which would put 1 at "light".

Restored by the console (296, 702, 1711, 2417): `identical` to the state before W2.

## W2, second run (owner's choice after the stop): passed

Same field, with the write into 296 now expected; test value −33.7 °C (`0xfeaf`). Values chosen
with the keyboard and checked on the screen before each Write.

| Step | Action | Tool shows | Frames in the log | As planned |
|---|---|---|---|---|
| 0 | connection proof | −33.7 °C | `09 02` reads of 2586 answered `af fe`; no write | yes |
| 1 | Engineer HC, Read | 382 = 0 | reads only | yes |
| 2 | 382: 0 → −5, Write, Read | −5; 385 empty and disabled after the Write; no dialog | `af 06 00 00` (1711 = 0), `be 02 ce ff` (702 = −50), `28 01 00 80` (296 = `0x8000`, was 1), `71 09 ff 00` (2417 = `0x00ff`) | yes (the 296 write reproduced) |
| 3 | 382: −5 → off, Write, Read | Off; no dialog | `be 02 0a 00` only (702 = +10) | yes |
| 4 | 382: off → 0, Write, Read | 0; no dialog | `be 02 00 00` only | yes |

Confirmed against ours (`fs1/FrostProtectionLimitTemp`, signed tenths, −20 … 0): the value bytes
of −5 and 0 are ours. **"Off" is stored as +1.0 °C (`0a 00`)**, outside our range: neither our
definition nor the bridge can write it, and a reading of +1.0 is "off" in the tool's list. Only the
first Write of the tab wrote the fields it showed empty; the next two wrote the changed field alone
(296, 1711 and 2417 then held the tool's own values).

After step 4 the state differed from the state before the run in 296, 1711 and 2417 only; restored
by the console: `identical`.

## W3: system manager `15`, Engineer HC, field 562 (calorifier switch difference, register 64994): stopped

The plan named the field by catalogue numbers of other window versions (342, 821) and as "buffer";
the manager window ("KA 266.18") shows it as 562 "calorifier switch difference" on Engineer HC. The
driving session stopped before writing; the step 1 log settled it (64994 was the only register
answering 2.0).

| Step | Action | Tool shows | Frames in the log | As planned |
|---|---|---|---|---|
| 0 | connection proof, −33.3 °C (`0xfeb3`) | −33.3 °C | `09 02` reads of 2586 answered `b3 fe`; no write | yes |
| 1 | KA, Engineer HC, Read | 562 = 2.0 K; 521–524, 526, 531, 525, 539 empty and disabled | reads only | yes |
| 2 | 562: 2.0 → 2.5, Write, Read | 2.5 K; no dialog; the empty fields unchanged | **`ff 15 09 03 04 12 01 01 00` (274 = 1)**, then 140 ms later `ff 15 09 03 04 e2 fd 19 00` (64994 = 25) | **no: 274 not planned; batch stopped** |

Register 274 at `15` is not a field of the Engineer HC tab (its sequence change mode, 531, is
65005); the catalogue has it as the manager's operating mode under process values, where 1 is
"Standby". The simulator holds no value for it (not on record), so it answered "no value" at
step 1. Whether the Write always sends 274 = 1 first, or rewrites what it read, is not settled:
the Engineer HC Write handler holds no literal for it. If fixed, an Engineer Write on a real manager
would leave it in Standby. *Seen on the simulator only.*

The value bytes of 562 are those of `ka/CalorifierSwitchDiff` (unsigned tenths).

State at the stop (saved), against the state before W3: 274 at `15` not held → 1, 64994 20 → 25.

Read on the screen after the stop, with no click: the Engineer HC tab has, below its visible
area, an enabled list field showing "Standby", before and after the Write. So 274 is likely shown
on the tab after all, with "Standby" displayed although the register answered "no value", and the
Write sent the displayed value: the same behaviour as the room unit (a field it could not read
gets a value of the tool's own), here the manager's operating mode. A re-run with 274 held at a
real mode tells this apart from a fixed prelude. Restored by the console (`unset 15 reg 274`,
64994 back to 20): `identical`.

## W3, second run (owner's choice): passed

Same field, with the manager's operating mode (274 at `15`) held at 11 (automatic) for the run
only, a test seed removed by the restore; test value −33.8 °C (`0xfeae`). The tool's window still
showed 2.5 from the first run until the Read of step 1.

| Step | Action | Tool shows | Frames in the log | As planned |
|---|---|---|---|---|
| 0 | connection proof | −33.8 °C | `09 02` reads of 2586 answered `ae fe`; no write | yes |
| 1 | KA, Engineer HC, Read | 562 = 2.0 K; operating mode "Automatic" | reads only; 274 answered `0b 00` | yes |
| 2 | 562: 2.0 → 2.5, Write, Read | 2.5 K; mode "Automatic" after; no dialog | `ff 15 09 03 04 e2 fd 19 00` only; **no write of 274** | yes |
| 3 | 562: 2.5 → 8.0, Write | dialog "1-7K" (one OK button); 2.5 K after Read | none | yes |
| 4 | 562: 2.5 → 2.0, Write, Read | 2.0 K; no dialog | `ff 15 09 03 04 e2 fd 14 00` only | yes |
| 5 | Engineer DHW, Read (no Write) | 577 WW load time "Off"; 583 Circ. time "10:00 min"; 574, 575, 578 "--" | reads only; 384 answered `00 00`, 2481 `58 02` (600) | yes |

Results:
- **The manager's Write sends only what differs from what it read.** With 274 holding a real
  mode, it was not written. In the first run 274 answered "no value", the tool showed "Standby" for
  it, and the Write sent that: a real manager that cannot give its mode would be set to Standby by
  an Engineer HC Write. *Seen on the simulator only.*
- **The tool's range for 562 is 1.0–7.0 K** (its refusal says "1-7K"; the catalogue's 2.0 lower
  bound belongs to another window version). Ours (`ka/CalorifierSwitchDiff`) allows 1–20 K: the
  difference is the upper bound only, 7.0 to 20 K are values the tool refuses.
- The value bytes of 2.5 and 2.0 are ours (unsigned tenths).
- **Circulation time (2481) closes:** 600 shows as "10:00 min", as ours reads it
  (`ka/LegionellaCirculationTime`, seconds, 180–1200 by 60). The catalogue's factor 1/15 with
  offset −2 is the index in the tool's list, not a second encoding.
- DHW charging time (384) 0 shows "Off", as ours.

After step 5 the state differed from the state before the run by the seed only; removed by the
console: `identical`.

## W4: heating module through room unit FS#3 (`f5`): stopped before any write

Test seeds: register 1710 = 0 at `52` and at `f5`; test value −33.9 °C (`0xfead`).

| Step | Action | Tool shows | Log | As planned |
|---|---|---|---|---|
| 0 | connection proof | −33.9 °C | `09 02` reads of 2586 at `35` answered `ad fe`; no write | yes |
| 1 | FS#3 ("FS#3 EM-HZ#3 327.26"), Engineer HC, Read | 316 Radiator 75 °C, 318 weather compensated, 341 8.0, 342 75.0, 343 parallel, 382 0, 383 45 min; 381, 385, 388, 390 empty and disabled; at the bottom 508 "Raumeinfluß P" empty and disabled, "Raumeinfluß I" "--" | 1710 read **at `52`** (answered 0), not at `f5`; no write | the field was not found |

The tab shows no "solar yield" field (numbers jump from 390 to 508), though the tool reads 1710
at the module while loading it. The two bottom fields were hidden behind the taskbar of the PC
(the window is taller than the screen and has no scroll bar); with the owner's leave the taskbar
was hidden for the reading and shown again. With no field to write, the batch stopped there, with
nothing written. Where the tool shows 1710 for this room unit version (another tab, or only for
other wiring) is open.

Seeds removed by the console: `identical` to the state before W4.

## W5: the History selectors at the manager `15` and room unit `35`: passed

Test value −34.0 °C (`0xfeac`). Read only was pressed, once per window; Reset (the manager's
Error history has Read and Reset only) and Clear were never touched.

| Step | Action | Tool shows | Frames in the log | As planned |
|---|---|---|---|---|
| 0 | connection proof | −34.0 °C | `09 02` reads of 2586 answered `ac fe`; no write | yes |
| 1 | KA, Error history: open the tab, then Read once | rows 1–9 "01.01.2032768 00:00:00 32768 32769 32768", row 10 empty | `ff 15 09 03 04 9a 0b 0n 00`, n = 0…9, **twice** (opening the tab, then Read), each followed by reads of 2971–2979 (all `0x8000`) | yes (two passes, not one) |
| 2 | FS#1+2, History (Read and Reset only): open the tab, then Read once | rows 1–9 "01.09.2000 03:51:00 KA 0", row 10 empty | the same, at `35`, twice; reads of 2971–2979 answer the state | yes |

Results:
- **Opening a History tab writes.** The tool runs a full pass of the selector (ten writes of 2970,
  0 to 9) as soon as the tab is shown, before any click, and again on Read. On a real installation,
  looking at the history writes register 2970 ten times. *Seen on the simulator.*
- **2970 is the selector of the history**, written 0 … 9 and left at 9. Our definitions read it as
  `ErrorId`: what they show is the selector's last position, not a fault.
- The tool shows "no value" in the manager's history as raw numbers (32768, year 2032768).

Batch 5's two missing steps (manager Error history, first room unit History) are covered by these
two steps. Restored: `unset 15 reg 2970` (35 held 9 before and after): `identical`.

## The real installation against W2 and W3 (read only, 2026-12-19)

Read on the real bus by the remote session on the service PC, with the tool's user version: Read
buttons only, no History tab, no Write. The tool shows the windows' own captions; the values are
those it displayed.

**System manager `15` ("KA 266.18"), Process values, Status.** Operating mode "Automatic",
enabled; error code empty. Both cascade boilers in Standby at 0.0 kW; system set temperature
37.1 °C; DHW set 8.0 °C, DHW about 41 °C.
- **Against W3:** the real manager gives its mode, so the tool holds a real value for 274 and,
  as W3's second run showed, its Write does not send 274. The Standby fill of W3's first run needs
  a manager that answers "no value" for its mode; this one does not.

**Room unit `35` ("FS#1+2 327.26"), Engineer HC, after one Read.** 316 Radiator 60 °C, 318
weather compensated, 341 8.0, 342 75.0, 343 parallel, 381 reduce, 382 0, 383 On Opti Max 45 min.
Shown empty: 383 On Opti actual (greyed), **385 Type of construction**, 388 Room thermostat (an
enabled list), 390 Adaption, 508 room influence P and I. No P505 in this window version.
- **Against W2: the real case matches.** Register 296 at `35` reads 1 on the real bus
  ([raw-probe-2026-12-01.md](raw-probe-2026-12-01.md), [raw-probe-2026-12-16.md](raw-probe-2026-12-16.md):
  `01 00`), and field 385 is shown empty there, as it was on the simulator with the same 1 and as
  in the pass of 2026-11-29 ([service-tool-pass-2026-11-29.md](service-tool-pass-2026-11-29.md)).
  The first Write of this tab on the real unit would therefore most likely write 296 = `0x8000`
  over the real 1, as W2 did on the simulator (both runs), with 1711 and 2417 alongside.
  *Inferred from the simulator and the real reads; never written on the real unit.*
- **Which of 296 and 306 is which.** The pass of 2026-11-29 left 381 (reduce, 1) and 385
  (empty) ambiguous between 296 and 306, both reading 1. W2's write into 296 for the one empty
  field of the pair makes 296 field 385 (type of construction) and 306 field 381 (reducing
  operation), as the catalogue gives (P504 and P501). *Likely, from the tool's behaviour; one
  source.*
- **Not the same as the simulator:** on the real unit 388 (room thermostat) is an enabled, empty
  list; on the simulator it was disabled. A real Write may fill its register as well, which W2
  did not cover.

**Same unit, User tab.** 111 Prog 1; 141 holiday start and end 27 Nov 26; 142 frost protection
temperature shown. Shown empty: 153 and 154. No P161 in this window version. W1 found the User
tab's Write sends the changed field only; the empty 153 and 154 were not tested with a Write.

## W7: room unit `35`, User tab, field 141 (holiday period): passed

Run on the simulator from the PC without adapter. The plan barred any batch while the tool was
open on the service PC with the real adapter; the owner lifted that for this batch, the PC
running it having no adapter and reaching only the simulator. State saved before the seeds;
test value −34.2 °C (`0xfeaa`) on 2586; seeds: 283–288 at `35` = 27, 11, 26, 27, 11, 26 (the
real read of the same day), and 64990–64993 removed (153 and 154 are empty on the real unit).

| Step | Action | Tool shows | Frames in the log | As planned |
|---|---|---|---|---|
| 0 | connection proof | −34.2 °C | 2586 answered `aa fe`; no write | yes |
| 2 | User, Read | 141: 27 Nov 26 to 27 Nov 26; 142 frost protection; no field 153 or 154 | `09 02` reads of 283–288 (`1b 00`, `0b 00`, `1a 00`, `1b 00`, `0b 00`, `1a 00`) and 317; 64990–64993 never asked; no write | yes |
| 3 | 141: 19 Dec 26 to 03 Jan 27, one Write, Read | 19 Dec 26 to 03 Jan 27; no dialog | `ff 35 09 03 04 1b 01 13 00`, `… 1c 01 0c 00`, `… 1e 01 03 00`, `… 1f 01 01 00`, `… 20 01 1b 00`, in this order; 285 not written; no other write | yes |
| 4 | 141: back to 27 Nov 26 to 27 Nov 26, one Write, Read | 27 Nov 26 to 27 Nov 26; no dialog | `… 1b 01 1b 00`, `… 1c 01 0b 00`, `… 1e 01 1b 00`, `… 1f 01 0b 00`, `… 20 01 1a 00`; 285 not written; no other write | yes |

After step 4 the diff against the saved state listed only the seeds and the test value; the
restore commands were sent and the diff then printed `identical`.

Against ours: the tool writes the holiday period at `35` only, as six separate registers
(day, month, two-digit year; start, then end), one `09 03` telegram per register, with the
register and value bytes of our `fs1` Holiday messages (`50 23` with the check byte); one Write
press sends every changed register in that order and leaves an unchanged one (the start year
here) alone. Confirms the comparison's row for the holiday dates at `35`; our writes of the same
registers at `75` still have no vendor counterpart. Not covered: what the real unit accepts, and
in which order (the simulator takes any value).

On 153 and 154: this window neither showed nor read the summer-time fields (64990–64993), nor
field 161 (2418). This is not the tool's version: on the same profile, W1's room-unit window read
299, 64990–64993 and 2418 on its User Read. Read in the code, the room-unit window picks a variant
when it opens (a switch on a byte the tool sets from an identification answer: the type byte, the
byte after it and the unit's name); four of the variants hide the labels and combos of 153, 154
and 161, and the items of those fields are built only while their label is visible. Which
identification the byte came from when W7's window opened is not established (*likely the last one
the tool read, not necessarily `35`'s; inferred, one source*). A Write with 153 and 154 shown
stays untested (W8).

## The boiler's End user block on the real bus (1a), read with ebusd

Read on 2026-12-19 by a stock ebusd with the read-only probe
`docs/ebusd-test-session-2026-12-19/probe-08-eeprom/` (one `r1` message, no `--enablehex`): ebusd
sent `31 08 50 00 05 68 06 03 42 00` and boiler `08` answered `00 3d 40 32 00 73` on every clean
read of the window (15 and more, identical). EEPROM `0x300`–`0x304` = `3d 40 32 00 73`; the
check byte computed over `0x300`–`0x303` (`eeprom_check`) is `0x73`, the stored `0x304`: the
block is valid. Read in the tool's End user fields (vendor code only, not a definition yet):
`0x300` 61 (normal flow setpoint), `0x301` 64 (setback flow setpoint), `0x302` 50 (DHW setpoint),
`0x303` 0 (summer/winter byte); each inside the tool's field range. Boiler `18` not read.

## Reads R1 and R3: the manager's mode list and DHW charging time, on the simulator

Read only, on the simulator (no write in the log, state restored and compared `identical`). Each
value was set on the simulator at the start of its step; the tool's text noted from the screen.

**R1, register 274 at `15`, window of the system manager, Process values, operating mode.** The
window polls 274 by itself (`09 02`, about every 7 s); no button.

| 274 | Tool shows |
|---|---|
| 11 | Automatic |
| 1 | Standby |
| 5 | Summer |
| 0 | Service |
| 20 | Standby WTC |
| 12 | the bare number 12 |
| 255 | an empty field |

This is the list read in the code for the manager's form (entries 0, 1, 5, 11, 20 named, other
indexes bare numbers, no entry for 255), now seen on screen. The real manager shows "Automatic"
and reads 11 ([register-survey-findings.md](register-survey-findings.md)).

**R3, register 384 at `15`, Engineer DHW, field 577 (DHW charging time), Read in the tab.**

| 384 | Tool shows |
|---|---|
| 10 | 10 min |
| 5 | Off |
| 180 | 180 min |
| 0 | Off |

0 shows "Off", as ours. A value off the 10-minute grid (5) also shows "Off": the list is indexed
by the value divided by ten, so 5 falls on the "Off" entry.

**R2 not run.** The boiler End user tab of our automats never builds its fields (W6 above); a
byte-by-byte read of `0x300`–`0x303` cannot be shown by it. The field order stays the one read in
the code.

## W8: room unit `35`, User tab, holiday dates with 153 and 154 shown empty: stopped, result kept

Simulator only; the owner's yes in the driving session's chat. State saved; seeds: test value
−34.3 °C (`0xfea9`) on 2586, 283–288 = 27, 11, 26, 27, 11, 26, and 64990–64993 removed (so the
tool reads "no value", `0x8000`, as for empty fields on the real unit).

- **Step 0** (no write): the room-unit window, closed and opened again on `35`, showed 153 and 154
  (see W7 on why a window may not).
- **Step 1**, User, Read: 141 27 Nov 26 to 27 Nov 26; 153 and 154 empty; the tool read 64990–64993
  and 2418 (all answered `0x8000`); no write.
- **Step 2**, 141 set to 19 Dec 26 to 03 Jan 27, one Write, Read; no dialog. Written at `35`, in
  order: 283 = 19, 284 = 12, 286 = 3, 287 = 1, and **288 = 126** (`… 20 01 7e 00`) instead of 27.
  285 not written. **No write to 64990–64993 and none to 2418.** The batch stopped there on the
  unplanned value; the simulator state was put back from the saved one and compared `identical`.
  Step 3 was not run.

**Result: with 153 and 154 shown empty, a User-tab Write that changes only the holiday dates does
not write them.** Empty combos are not marked changed. This answers the open point of W7 for the
case of the real unit (fields shown, empty).

**The 126, explained.** The year combos of 141 are filled when the window opens ("--", then "01" to
"99": position = value) and are not cleared before. The window had been opened a second time in
step 0, and both year combos then held 199 entries, "01" to "99" twice (read from the controls,
no selection); the day and month combos had no duplicate. The driving session's selection by text
took the last "27", position 126, and the tool writes the position as the value. This is a fault
of the tool's window, met through the way the test selected: **a user who picks the second copy
of a year after the window has been reopened writes the year plus 99** (126 for 2027), while the
screen shows the intended year. No check in the Write path refuses it. *Seen once on the simulator;
the duplicate list read from the controls, the write in the log.*

**W8 run again: passed.** On the owner's yes, after a simulator restart and the tool's reconnection
(Interface, eBUS, Close; W-EA/Modem, Mobile, Connect; Busscan), with the same seeds and the test
value −34.4 °C (`0xfea8`), seen on screen before step 1. The room-unit window, opened fresh, showed
153 and 154 empty; its year combos held 199 entries again, so **the list is doubled on every
opening, not only on a reopening**. Each value was now selected at its first occurrence and its
position checked before the Write.
- Step 1, Read: 141 27 Nov 26 to 27 Nov 26, 153 and 154 empty, no write, no dialog.
- Step 2, 141 to 19 Dec 26 to 03 Jan 27, one Write: `ff 35 09 03 04 1b 01 13 00`, `… 1c 01 0c 00`,
  `… 1e 01 03 00`, `… 1f 01 01 00`, `… 20 01 1b 00`, in this order; 285 not written; no write to
  64990–64993, to 2418 or to another address; no dialog; the Read showed the new dates and 153, 154
  still empty.
- Step 3, back to 27 Nov 26 to 27 Nov 26, one Write: 283 = 27, 284 = 11, 286 = 27, 287 = 11, 288 =
  26, the same pattern; nothing else.

State restored, compared `identical`. W8's result stands on two runs: empty summer-time fields are
not written by a holiday-only Write; the holiday registers go out as in W7.

## W6b: boiler End user Write on the 45-A profile: stopped at the first write

Simulator only, profile `wtc45a-1200-fs` (WTC 45-A, automat 12.00); the owner's yes and his
reconfirmation of the changed target in the driving session's chat. Seeds as planned (EEPROM
`0x10`–`0x47` from the third-party dump; RAM `0xcf`–`0xd5`, `0xa9`, `0xaa` assumed).

- **Step 0:** the window "… WTC 45 HAP 12.0a" opened without a dialog, with seven tabs (Process
  values WTC, End user, Heating specialist, Manufacturer, Statistic, Error history, Io-Parameter);
  reads only.
- **Step 1**, End user, Read: `ff 08 50 00 03 c1 62 3d` answered `00 3c 1e 14 32 13 0f 18`; the tab
  showed 60, 30, 20, DHW 50, room 19 and 15, winter. **The normal and setback setpoints, the DHW
  setpoint and the summer/winter choice were disabled**; only the changeover temperature and the
  two room temperatures could be edited. The profile has a room unit (master `30`): the planned
  DHW change was replaced by the changeover temperature 20 → 21 (EEPROM `0x3f`), same write path.
- **Step 2**, changeover 20 → 21, one Write. The tool sent **one item**,
  `ff 03 50 01 04 2d 02 3f 15` (length 4, check byte `2d` over `02 3f 15`, one group: one EEPROM
  byte, `0x3f` = `15`), the simulator acknowledged it, and the tool sent the same telegram again
  three times, 2 s apart; then nothing more from the tool (no poll, no Read: the Read that
  followed gave a data-transfer error dialog and sent nothing). Neither the check byte `0x43`, nor
  the RAM mirror, nor the two RAM reads read in the code before a Write came. The batch stopped;
  the changed byte was put back on the simulator (`identical`).

**What it shows.** The frame format of a first-generation boiler's End user write is confirmed
on the wire: `50 01` to the master address `03`, the check byte first, one group per telegram,
the changed data byte first. **The rest is not established**: the tool did not accept the
simulator's acknowledgement of a master-to-master telegram (the first `50 01` the simulator ever
received from the tool) and repeated, then gave up. The simulator's handling of `50 01` has to be
checked against the enhanced protocol (what the tool waits for after the target's ACK) before
W6b can run to its end. The absence of the RAM reads before the Write also differs from the
handler read in the code; it may come from this window class (`TFrmWCM364`) or from the order of
its items. *Open.*

## W9: W1 on `wtc32-0424-two-fs-em` (room unit 96.31): passed on the third attempt

Simulator only; the owner's yes in the driving session's chat. Seeds: register 5 = 210 and the test
value −34.5 °C (`0xfea7`) on 2586; every other register of the unit answered "no value".

- **Bus scan.** The tree showed the boiler as "WTC 60" (the power byte `3c` of its identification;
  the profile's "WTC 32" comes from the third-party source), the room unit as "196.31", and no
  heating module: the tool never addressed `51`.
- **Step 0–1.** The window "FS#1 196.31" (tabs Process values, User, Engineer HC, Heating 1–3,
  Configuration) showed −34.5; the User Read showed 112 = 21.0, 111 "(3) Standby" (register 274
  answered "no value"), 113–118 empty. Reads only.
- **Step 2, attempts 1 and 2.** 112 set to 21.5, one Write (the second time a real mouse click
  with the window in front): **nothing was sent**. The tool showed the runtime error that a
  disabled or invisible control cannot take the focus, and the next Read showed 21.0. Most likely
  the Write's field check stops on an invalid field and tries to focus a control that cannot take
  it (inferred from the error and from attempt 3).
- **Attempt 3**, after seeding the registers the User tab reads with our profile's values (274 =
  11, 8 = 140, 270 = 190, 2580 = 80, 278 = 150, 40 = 750, 283–288 = 0, 317 = 0): one Write sent
  `ff 35 09 03 04 05 00 d7 00` alone; the Read showed 21.5. **Step 3** sent `… 05 00 d2 00` alone.
  The mode (274) was not written although it now showed a value.
- With these seeds the window showed 111 as "(0) Prog 1" for 11, and the values one field lower
  than on our profile's window (114 and 115 empty, 19.0 in 116, 8.0 in 117, 15.0 in 118): this unit
  version maps the User tab differently. *Open*: which register feeds which field on 96.31.

**Result.** The User-tab Write of a 96.31 unit sends the same telegram as on our profile, the
changed field only. On a unit whose settings all answer "no value", the Write sends nothing and
the user sees only a generic focus error. State restored, compared `identical`.

## W10: W1 on `wtc25a-0315-wrsol` (room unit 96.33 at `35`): passed

Simulator only; the owner's yes in the driving session's chat. Seeds as W9's third attempt, the
test value −34.6 °C (`0xfea6`) on 2586.

- **Bus scan.** Boiler "WTC 15"; the room unit at `35` as "FS#1"; the WRSol at `15` as an
  unidentified node (its identification starts with manufacturer `10` and the tool has no device
  file for it); the second room unit at `75` did not appear.
- **Window** "FS#1 196.33": tabs Process values, User, Engineer HC, Engineer WW, Heating 1–3, DHW,
  Circulation, Configuration (three more than the 96.31 window). −34.6 shown.
- **User Read**: the same labels and values as W9's third attempt (111 "(0) Prog 1"; 113 14.0;
  114, 115 empty; 116 "Gradient", no unit, 19.0; 117 8.0; 118 15.0). Labels on both windows: 113
  reduced room, 114 normal flow setpoint (SPL), 115 reduced flow setpoint, 116 gradient, 117 room
  frost protection, 118 summer/winter changeover.
- **Step 2**: a first click missed the Write button (nothing sent, no dialog); the second sent
  `ff 35 09 03 04 05 00 d7 00` alone, Read 21.5. **Step 3** sent `… 05 00 d2 00` alone.

**Result.** A 96.33 unit gets the same User-tab Write as the 96.31 and our profile's unit; the
mode was not written. State restored, compared `identical`.
