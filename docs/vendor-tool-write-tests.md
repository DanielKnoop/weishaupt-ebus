# Write tests of the vendor service tool on the simulator: the batches

Prepared 2026-12-19; **nothing here has run.** Each batch runs only after the owner approves it in
the chat of the session that drives the tool, batch by batch. What each write is compared with:
[evidence/vendor-tool-write-comparison.md](../evidence/vendor-tool-write-comparison.md). How the
simulator runs: [vendor-tool-simulator.md](vendor-tool-simulator.md).

## Rules for every batch

- **Simulator only (rule 7).** Every write goes to `scripts/toolsim.py`, a TCP server that opens
  no serial port; the PC that runs the tool has no eBUS adapter and no COM route. The vendor tool is
  also used read only on the real bus, in a separate remote session on the service PC that holds
  the real adapter, so a tool on the real bus and a tool on the simulator can be open in the same
  period: **every** write batch begins with its
  own connection proof (step 0 below), which shows that the simulator is the tool's peer at that
  moment, and the batch stops at once if any part of it fails or if the simulator's log does not
  show the telegrams of a step.
- **Never while the real bus is in use.** No write batch is prepared to run, nor run, while the
  remote session on the service PC with the real adapter has the tool open (the main session
  names that session to the operator). Before a batch, the session that drives the tool on the
  simulator states that it is on the PC without adapter and that its tool is connected to the
  simulator, and the main session confirms that the tool is closed in the remote session on the
  service PC; that PC is never used for a write batch.
- **No approval per batch on the simulator (owner, 2026-12-22).** A write step that runs only
  against `scripts/toolsim.py` goes on the simulator side's "go" alone; the owner's yes is no
  longer asked for it. Everything else in these rules stays: the connection proof, the real-bus
  check above, the steps never run (the Manufacturer Write, the Development menu), the stop on
  any write not in the plan. A write to a real device still needs the operator (rule 7).
- **Before and after.** At the console: `save`, then the state file is copied to
  `out/toolsim/state-before-W<n>.json`. After the batch: `save`, then
  `scripts/toolsim_statediff.py state-before-W<n>.json toolsim-state.json` lists every register
  and byte the batch changed (the record of the batch). Then
  `scripts/toolsim_statediff.py … --restore` gives the console commands that undo it; they are
  sent, then `save`, then the diff again must print `identical` (exit 0). No restart: a restart
  leaves the tool on a dead connection.
- **One field per step, then Read.** Each step names the window, tab and field, the value before
  and after, the frame expected, and what the tool should show; step markers `step N start <name>`
  and `step N end` go to the step port before and after. The log is read per step with
  `scripts/toolsim_report.py`.
- **A go from the simulator side before each next step.** The session that drives the tool
  cannot see the simulator's log, so it waits after step 0 and after every Write step: it reports
  what the tool shows; the session that runs the simulator reads that step's log and answers
  "go" or "stop". Only after "go" does the next step start.
- **A write not in the plan stops the batch.** Any `WRITE` or `MEM WRITE` line in the step's log
  that the step's table does not list (as planned or as expected) is a "stop": recorded, and the
  batch waits for the owner. The tool is known to write other fields of a tab
  ([vendor-tool-writes-room-unit.md](../evidence/vendor-tool-writes-room-unit.md), behaviour 1);
  the writes already seen are listed in the tables as expected, the others stop the batch.
- **Dialogs.** An access-level, PC-key, password or COM dialog stops the batch: it is the owner's.
  A range or "out of limits" dialog is a result: note its text, press OK, send nothing more.
- **Never in a batch:** Reset history, Clear statistic, Clear history, Activate, Deactivate, Load
  (from a file), Save all, the Io-parameter Write of a boiler, and any Write of a boiler window
  until batch W6 is approved on its own.

## Before the series: one restart onto the new code (needs the main session's OK)

The simulator that runs since 2026-12-19 03:37 predates `unset` and the `50 01` handling: W0 and
every restore need the new code. One restart, as for the bench profiles: `save`, copy the state,
`quit`, start on our installation with `--unknown nan` and the saved state, check that the reloaded
state is `identical` (`toolsim_statediff.py`), that the simulator listens on its one address for the
PC only, and holds no serial device; then the tool reconnects (Interface → eBUS → Close without
Connect; W-EA/Modem → Mobile → Connect).

## W0: the connection is the simulator's (no write)

Run once at the start of the series, and again whenever the tool reconnects.

**Step 0 of every write batch (W1–W6), the proof at that moment.** Before the batch's first
write, on the running simulator: a new sentinel per batch, `set 35 reg 2586 <value>` (the mixed outside
temperature of FS#1+2's Process values) with a temperature no sensor shows (−33.1 °C for W1 `0xfeb5`, −33.2 for W2 `0xfeb4`, … −33.6 for W6
`0xfeb0`); then `step 0 start connection proof W<n>`, the tool opens
FS#1+2 Process values (or reads it again), `step 0 end`. The batch goes on only if the tool shows
that batch's sentinel (the driving session reports it, then waits) and the log holds, between the
step 0 markers, the `09 02` read of register 2586 at `35` from the PC's address (the simulator
session checks it, then answers "go"). Then register 2586 is set back (`--restore`) before step 1. A
sentinel of an earlier batch, a missing read, or a value from a real sensor stops the batch: the
tool is not on the simulator, or not only.

1. On the Mac (after the restart above): check the log line
   `listening on <tailnet address>:63154, accepting <the PC> only`, the step port, and that the
   process holds no serial device (`lsof -p <pid>` shows the two listening sockets and no
   `/dev/cu.*` or `/dev/tty.*`). Compare the reloaded state with the saved one
   (`toolsim_statediff.py`, `identical`).
2. Sentinel: at the console `set 35 reg 2586 0xfeb6` (mixed outside temperature −33.0 °C at the
   first room unit, the field "Mixed external temperature" of its Process values), a value no real
   sensor of the installation shows. (Register 12, chosen first, is not read by that tab: the first
   W0 on 2026-12-19 showed the recorded 11.2 °C of 2586 instead, and was run again.)
3. On the PC: reconnect (Interface → eBUS → Close without Connect; W-EA/Modem → Mobile →
   Connect). Before Busscan: Options shows the interface W-EA/Modem, connection Mobile, the
   simulator's host name and port 63154, and no COM port.
4. `step 0 start connection proof`; Busscan; open FS#1+2, Process values; `step 0 end`; report
   the outside temperature shown, and wait for "go".
5. Pass only if all three hold: the simulator's log shows `tool connected from <the PC>` at the
   time of Connect; the log holds the scan's `07 04` requests and the `09 02` read of register 2586
   at `35` between the step 0 markers; the tool shows −33.0 °C. Otherwise stop: no write batch.
6. Restore register 2586 (`--restore` commands), `save`, `identical`.

## W1: room unit, one user setting (2 writes)

FS#1+2 (`35`), User tab, field 112 normal room temperature, read first (21.0 °C).

| Step | Change | Tool frame expected | Our frame (fs1/RoomNormalTemp) | Simulator answers | The tool shows after Read |
|---|---|---|---|---|---|
| 1 | Read | none (reads only) | — | the state | 112 = 21.0 |
| 2 | 112: 21.0 → 21.5, Write | `ff 35 09 03 04 05 00 d7 00` | `ff 35 50 23 05 d8 05 00 d7 00` | ACK, empty; register 5 = 215 | 21.5 |
| 3 | 112: 21.5 → 21.0, Write | `ff 35 09 03 04 05 00 d2 00` | `ff 35 50 23 05 a8 05 00 d2 00` | ACK; 5 = 210 | 21.0 |

Expected otherwise: no other register written (the holiday dates are all 0, so none to reset).
If the Write is refused with a range dialog, note it: that is the window state of batch 1.

## W2: room unit, one installer setting with a list (3 writes)

FS#1+2, Engineer HC tab, field 382 frost protection limit (register 702, now 0; numbered 502 in
the other version of the room unit window, 382 in ours: the first run of W2 stopped on this). Checks the one
signed list of the comparison: the tool stores −5 as −50 and "off" as +10.

| Step | Change | Tool frame expected | Ours (fs1/FrostProtectionLimitTemp) | The tool shows after Read |
|---|---|---|---|---|
| 1 | Read | none | — | 382 = 0 |
| 2 | 382: 0 → −5, Write | `ff 35 09 03 04 be 02 ce ff`; expected as well, as in batch 1 step 5: `af 06 00 00` (1711 = 0), `3b 01 ff ff` (315), `71 09 ff 00` (2417 = `0x00ff`) | `ff 35 50 23 05 1f be 02 ce ff` (same value bytes) | −5 |
| 3 | 382: −5 → off, Write | `ff 35 09 03 04 be 02 0a 00` | none: +1.0 is outside our −20…0 | off |
| 4 | 382: off → 0, Write | `ff 35 09 03 04 be 02 00 00` | `ff 35 50 23 05 a4 be 02 00 00` | 0 |

The extra writes of step 2 are those of batch 1 (fields that read "no value" in the state: 1711
and 2417 hold `0x8000`, 315 is not held); if they come again at steps 3 and 4 they are expected
too. Any other extra write stops the batch. The restore removes them.

Run again after the first run stopped (2026-12-19): the Engineer HC Write also wrote `0x8000` into
296 (building construction), which held 1. In the second run that write is expected at step 2,
and writes to 1711, 296, 315 and 2417 are expected at steps 3 and 4 with any value. Its test value
is −33.7 °C (`0xfeaf`), not used by any other batch.

## W3: system manager, one parameter and one refusal (2 writes)

KA (`15`), Engineer tab, field 342 buffer switching differential (register 64994, now 2.0 K).
The catalogue numbers this field 342 (2.0–7.0 K) in one place and 821 (1.0–7.0 K) in another; the
tool (manager window "KA 266.18") shows it as 562 "calorifier switch difference" on the Engineer HC
tab, the field its read of 64994 fills (the only register answering 2.0 at step 1). The DHW fields
of step 5 are 577 "WW load time" and 583 "Circ. time" on Engineer DHW.

| Step | Change | Tool frame expected | Ours (ka/CalorifierSwitchDiff) | The tool shows |
|---|---|---|---|---|
| 1 | Read | none | — | 342 = 2.0 |
| 2 | 342: 2.0 → 2.5, Write | `ff 15 09 03 04 e2 fd 19 00` | `ff 15 50 23 05 24 e2 fd 19 00` | 2.5 |
| 3 | 342: 2.5 → 8.0, Write | none: above the tool's 7.0 K, a range dialog | the bridge would send `ff 15 50 23 05 58 e2 fd 50 00` (8.0 is inside its 1–20) | the dialog; 2.5 after Read |
| 4 | 342: 2.5 → 2.0, Write | `ff 15 09 03 04 e2 fd 14 00` | `ff 15 50 23 05 0c e2 fd 14 00` | 2.0 |
| 5 | Read only, note the fields DHW charging time (register 384 = 0; 577 in the manager's window) and circulation time (2481 = 600; 582) | none | — | 384: "off"; 2481: what 600 s shows as (the comparison leaves this encoding open) |

The system manager's Parameter Write has never been seen: whether it writes the changed field
only or the whole tab is the first result of this batch (the diff shows it).

## W4: heating module, through the room unit (1 write, 1 seed)

**Field numbers.** The tool numbers this field 431 in one version of the room unit window and 351
("solar yield heating Prog 3", read at the room unit itself) in the other; W2 showed that our
room units get the second numbering. Before step 3 the driving session names the field by its
label, and step 2's reads show whether 1710 is read at `52` or at `f5`; the write is checked
against that address.

The tool has no window for a module (`50`–`57`); the FS#3 window (`f5`) writes some of its fields
to the module `52`. Field 431 (register 1710 at `52`) is the one of these the tool reads; no
record holds it, so the batch seeds it first.

| Step | Change | Tool frame expected | Ours | The tool shows |
|---|---|---|---|---|
| 1 | (after step 0) console `set 52 reg 1710 0` (a test seed, not a reading; removed by the restore) | — | — | — |
| 2 | FS#3, Engineer HC, Read | `09 02` read of 1710 at `52` | — | 431 = 0 (off) |
| 3 | 431: off → 1, Write | `ff 52 09 03 04 ae 06 01 00`; expected as well at `f5`: 1711 = 0, 315 = `0xffff`, 2417 = `0x00ff` (the FS#3 Engineer HC tab reads the same registers as FS#1+2's) | none: we define no write for 1710 | 1 |
| 4 | 431: 1 → off, Write | `ff 52 09 03 04 ae 06 00 00` (and the same extra writes, if any) | none | 0 |

As run on 2026-12-19: register 1710 is seeded to 0 at both `52` and `f5` (test seeds, removed by
the restore), so the field shows "off" whichever address the tool reads. The room unit `f5` holds
far fewer registers than `35`, so a Write of its Engineer HC tab may fill several fields that
answered "no value": after step 2, the simulator session lists from the log every register of
`f5` and `52` that answered `0x8000`, and only writes to those, plus the planned one, are expected
at steps 3 and 4. A write to a register that answered a real value, or to another address, stops
the batch. Test value −33.9 °C (`0xfead`).

The finding this checks: the tool writes the module only for module-own parameters, while our
definitions write the room setpoints and heating curve on the module directly.

## W5: the selector writes behind Read buttons (20 writes)

Also closes the two steps batch 5 left out.

| Step | Window, tab, button | Frames expected | Then |
|---|---|---|---|
| 1 | KA (`15`), Error history, Read | `ff 15 09 03 04 9a 0b 0n 00` for n = 0 … 9, each followed by `09 02 04 <2971 … 2979> 02 00` reads | the table fills from what the state holds (the manager's history registers are not on record: rows of "no value") |
| 2 | close the KA window | — | — |
| 3 | FS#1+2 (`35`), History, Read | as step 1 at `35` | ten rows, as in batch 4 |
| 4 | close the FS#1+2 window | — | — |

As run on 2026-12-19: test value −34.0 °C (`0xfeac`). The expected writes are exactly ten per
window, `ff <zz> 09 03 04 9a 0b 0n 00` with n = 0 … 9 in that order (`zz` = `15`, then `35`); any
other write, or a selector value outside 0 … 9, stops the batch. The simulator does not change the
history registers with the selector, so every row shows the same state. Never Clear, Reset or
Delete in these tabs.

Our definitions read 2970 as `ErrorId`: the diff and the reads show whether it is the selector
only. The solar module's yield Reads (1640, 1620) cannot be run: the only solar controller of the
bench, the WRSol, is not opened by the tool.

## W7: room unit, the holiday period (5 writes out, 5 back, 2 seeds)

**Passed on 2026-12-19** as predicted ([record](../evidence/vendor-tool-write-tests-2026-12-19.md)).

Prepared 2026-12-19, ahead of a real holiday period programmed through the bridge. FS#1+2
(`35`), User tab, field 141 (holiday start and end); 142 (holiday temperature level, register
317) is left as it is.

**What the code says (read only).** The FS#1+2 window is the older room unit form, the one that
numbers frost protection 382 (W2). Its User tab holds the period as six registers of `35`, one
list per part: 283 start day, 284 start month, 285 start year, 286 end day, 287 end month, 288 end
year. Each list's position is the value written: day 1–31, month 1–12, year 01–99 (two digits:
26 for 2026), and "--" for 0. One Write press compares every field of the tab with the value it
read, and sends only the registers that differ, one `09 03` write per register, at the room
unit's own address, in the tab's order (283 to 288); each reply starts the next. A field read as
"no value" (`0x8000`) and still empty is not a difference: W1 wrote nothing into such fields.
Before writing, the tab requires the six parts to be all set or all "--": a partial date, or a
start after the end, sends nothing and puts the cursor on the start day (a result, not an error).
It also corrects an impossible date before writing. If nothing differs, a confirmation offers to
write the whole tab: the answer in this batch is **No**.

**Seeds and state.** The state is saved to `state-before-W7.json` **before** the seeds, so the
restore removes them. Step 1 seeds the real values read on 2026-12-19: 27 Nov 26 to 27 Nov 26.
Fields 153 and 154 (summer time start and end, registers 64990–64993) are empty on the real unit,
and the simulator holds 25 March and 25 October there; step 1 removes them, so they answer "no
value" like the real unit's fields show.

| Step | Change | Tool frames expected | Ours (fs1/Holiday*, `50 23`) | The tool shows after Read |
|---|---|---|---|---|
| 0 | connection proof, −34.2 °C (`0xfeaa`) on 2586 | `09 02` reads only | — | −34.2 °C |
| 1 | console `set 35 reg 283 27`, `284 11`, `285 26`, `286 27`, `287 11`, `288 26`; `unset 35 reg 64990` … `64993` | — | — | — |
| 2 | User, Read | reads only; 64990–64993 answered `0x8000` | — | 141: 27 Nov 26 to 27 Nov 26; 153 and 154 empty. **Anything else: stop before writing** |
| 3 | 141: start 19 Dec 26, end 03 Jan 27, Write, Read | `ff 35 09 03 04 1b 01 13 00` (283 = 19), `… 1c 01 0c 00` (284 = 12), `… 1e 01 03 00` (286 = 3), `… 1f 01 01 00` (287 = 1), `… 20 01 1b 00` (288 = 27), in this order; 285 (start year, 26) unchanged, so not written; `… 1d 01 1a 00` is allowed if it comes | `ff 35 50 23 05 30 1b 01 13 00`, `… 05 28 1c 01 0c 00`, `… 05 a8 1e 01 03 00`, `… 05 18 1f 01 01 00`, `… 05 ec 20 01 1b 00` | 19 Dec 26 to 03 Jan 27 |
| 4 | 141: back to 27 Nov 26 to 27 Nov 26, Write, Read | `… 1b 01 1b 00` (283 = 27), `… 1c 01 0b 00` (284 = 11), `… 1e 01 1b 00` (286 = 27), `… 1f 01 0b 00` (287 = 11), `… 20 01 1a 00` (288 = 26); 285 not written | `… 05 68 1b 01 1b 00`, `… 05 e0 1c 01 0b 00`, `… 05 40 1e 01 1b 00`, `… 05 f8 1f 01 0b 00`, `… 05 b0 20 01 1a 00` | 27 Nov 26 to 27 Nov 26 |

Watched, not a stop: a write to 64990–64993 at `35` (the tool filling the empty summer-time
fields) is recorded with its value, and the batch goes on; it is the finding the step looks for.
Any other write, any write to another address (`75` in particular), or a value other than the
listed ones stops the batch. Restore as for every batch; the diff must then be `identical`.

What W7 checks, against the comparison: the tool writes the holiday dates at `35` only, with the
register and value bytes of our `fs1` messages, two-digit years, one register per telegram, start
before end and day, month, year in that order. What it cannot check: the simulator accepts any
value in any order, so W7 says nothing on what the real unit accepts. Two points for a real
period: one register at a time, the unit passes through intermediate dates (after 284 here, a
start of 19 Dec with the old end of 27 Nov); and the `fs1` definition records that the unit set
the year back to 0 when the start written was the day of the write, so a real start date should
not be today's date. W7's own start, 19 Dec 26, is the day of the batch: harmless on the
simulator, not a pattern for the real period.

## W9 and W10: W1 on two other installations (simulator only)

W1 again, on the room unit `35` of two other profiles, to see whether another unit version or
another installation changes what the User tab's Write sends: W9 on `wtc32-0424-two-fs-em` (room
unit software 96.31, no system manager), W10 on `wtc25a-0315-wrsol` (room unit 96.33, a WRSol at
`15`). Neither profile has a room-unit register on record: every register the window reads
answers "no value" except the seeds. Seeds (state saved before): 5 = 210 (112 shows 21.0) and the
test value −34.5 °C (`0xfea7`) on 2586.

| Step | Action | Expected | Shows after Read |
|---|---|---|---|
| 0 | open FS on `35`, Process values | reads only | −34.5 |
| 1 | User, Read | reads only | 112 = 21.0; every other field empty |
| 2 | 112: 21.0 → 21.5, one Write, Read | `ff 35 09 03 04 05 00 d7 00` | 21.5 |
| 3 | 112: 21.5 → 21.0, one Write, Read | `ff 35 09 03 04 05 00 d2 00` | 21.0 |

Ours for the same change: `ff 35 50 23 05 d8 05 00 d7 00` and `… a8 05 00 d2 00`
(fs1/RoomNormalTemp). Any other write stops the batch after its step and is recorded (W8 found
that empty fields of this tab are not written; another unit version may differ).

## W6b: boiler End user Write on the profile `wtc45a-1200-fs` (simulator only)

The End user tab of our automats never builds (W6). The WTC 45-A of the profile `wtc45a-1200-fs`
(automat software 12.00) opens the first-generation boiler window (`TFrmWCM364`, table `0012366`),
whose End user tab builds. Read in the code (`BtnMenuWriteClick`, the same handler in every
first-generation boiler window):
- **Fields → bytes (table `0012366`):** EEPROM block `EEAEPMANF` `0x3d` … `EEAEPMCRC` `0x43`, RAM
  mirror from `0xcf`: `0x3d` normal flow setpoint (`TVSOLL_EPM`, RAM `0xcf`), `0x3e` setback,
  `0x3f` summer/winter changeover temperature (`SOMMERTEMP`, `0xd1`, 10–30), `0x40` DHW setpoint
  (`TWWSOLL_EPM`, `0xd2`, 30–65 or off), `0x41`, `0x42`, then the check byte `0x43` (`eeprom_check`
  over `0x3d`–`0x42`).
- **Write:** two live RAM reads first (`MAXTVSOLL` `0xa9`, `HZ_HYS` `0xaa`); the normal setpoint
  must not exceed their difference. Then the check byte, then for each byte that differs from the
  read: the EEPROM byte and its RAM mirror, in `50 01` frames to the automat's master address
  (`03`). No byte changed: a confirmation offers the whole block (answer No).
- **Seeds** (state saved before): EEPROM `0x10`–`0x47` from the third-party dump "vorher"
  ([wtc45a-third-party-data.md](../evidence/wtc45a-third-party-data.md)), so the block is
  `3c 1e 14 32 13 0f 18` (check valid); RAM `0xcf`–`0xd5` the same bytes; RAM `0xa9` = `4e` (78) and
  `0xaa` = `03` (3), copies of P31 and P32 in EEPROM: **the RAM is not on record**, an assumption of
  the simulator only. Bytes the record lacks stay unanswered (the profile runs with
  `--unknown-mem silent`, as on its first visit).

| Step | Action | Expected on the bus | Shows after Read |
|---|---|---|---|
| 0 | open the boiler window, Process values | reads only | the window opens without an access violation |
| 1 | End user, Read | `ff 08 50 00 03 c1 62 3d` answered `00 3c 1e 14 32 13 0f 18` (and any other reads); no write | 60, 30, 20, DHW 50, winter |
| 2 | DHW setpoint 50 → 51, one Write, Read | RAM reads of `0xa9` and `0xaa`; then `50 01` to `03` carrying EEPROM `0x40` = `33`, EEPROM `0x43` = `1c`, RAM `0xd2` = `33`, RAM `0xd5` = `1c` (one frame or more, any order) | DHW 51 |
| 3 | DHW back to 50, one Write, Read | the same four items with `32` and `18` | DHW 50 |

Any other write, another address, or another value stops the batch. Restore: the saved state,
compared `identical`. What it shows: the bytes and framing of a first-generation boiler's End user
write, which the fork does not write (no boiler writes in the fork); not what a real 12.00 automat
accepts.

## W6: boiler automat (separate approval)

**Not ready: waits for a read on the real bus.** The boiler windows write EEPROM with `50 01`,
master to master, to the automat's master address (`03` for `08`); the simulator accepts these
(acknowledged, kept in the state, `MEM WRITE` in the log, reported per step).

**The window and its End user Write, read in the code (2026-12-19).** A generation-5 automat
(WTC-GB, symbol table `WH11928`) opens the window class `TFrmWCM_5`, the only one that looks up
the generation-5 names (`EEA_TVSOLL_EPM`, `EEA_TWWSOLL_EPM`, `EEA_WISO_EPM`, `EEA_MAINPARACRC`).
It has six tabs (Process values, End user, Heating engineer, Manufacturer, Statistic, Error
history; no Io-Parameter): the driving session checks the window by its tabs before step 1.
- **Fields** (built when the window opens): flow setpoint `0x300` (7–90), setback `0x301`
  (8–89), DHW setpoint `0x302` (30–65, or off), summer/winter `0x303`.
- **Read** (End user): EEPROM `EEA_TVSOLL_EPM` … `EEA_MAINPARACRC`, that is `2:0300`–`2:0304`,
  then the maximum flow setpoint, minimum flow setpoint and hysteresis (low four bits used). The
  code names them by their RAM symbols (`MAXTVSOLL` `0xab`, `MINTVSOLL` `0xac`, `HZ_HYS` `0xad`)
  minus an offset, and on the bus they are **EEPROM `0x1b`, `0x1c`, `0x1d`** (P31, P30, P32, the
  RAM image of the parameter block starting at `0x1b`): batch 5's log has
  `ff 08 50 00 09 73 06 03 42 00 06 00 02 1b`, then `… 05 ac 02 1d 02 1c`, the same for `18`. These
  three bytes are on record. The reply's block is checked against `0x304`; a mismatch is the
  error batch 5 met (the simulator answered `00` for `0x300`–`0x304`).
- **Write**: three limit checks first, each refusing the Write with a dialog: the flow setpoint
  above the maximum minus the hysteresis, the setback above the flow setpoint, the setback below
  the minimum plus the hysteresis. Then the check
  byte of `0x300`–`0x303` into `0x304`; then **one write item per byte of `0x300`–`0x304` that
  differs from what was read, and nothing else** (no RAM copy, unlike the first-generation
  window). When nothing differs, a confirmation dialog offers to write all five bytes.
- **The check byte** at `0x304` follows the rule the simulator already uses for `0x18`, `0x51`
  and `0x89` (`eeprom_check`, the same routine in the tool), here over `0x300`–`0x303`. The
  simulator does not yet compute it for this block (`EEPROM_BLOCKS` lists the three older ones):
  the seed from the real read holds `0x304`, and the real read checks the rule.

**The tool cannot run this tab on our automats (real bus, 2026-12-19).** On the service PC
(build `WCMDiag5519b`, user version), the window of the generation-5 automat (title "… HA 11.0e")
showed, on opening, an access violation (a write to address `0x70`), then on End user, and again
after Read, an invalid-integer dialog for an empty string; the fields never filled and Write stayed
disabled. Read in the code:
- **The access violation is the window's own setup.** Its creation builds the End user rows from
  a three-entry edit group (flow setpoint, setback, DHW day). The DHW row is a list row (`---`,
  30…65), and building a list row writes the list into the row's control; the group gives no
  control for its third entry, so the write lands at `0x70` of nothing. The creation stops there:
  the summer/winter row and what follows are never built. The same dialog came on every opening
  on the simulator (batch 5), so it does not depend on the bus.
- **The invalid-integer dialog** follows: the tab converts the text of fields the aborted setup
  left empty. On the simulator the block check failed first (`00` everywhere), which hid it; on
  the real bus the block is valid and the tab reaches the empty fields.
- **Not a routing problem:** the Read is addressed to the automat's slave address (`08`/`18`).

So **W6 cannot be run through the tool's End user tab**: the Write needs the rows this window
never builds. The tool's End user write path for our automats is known only from the code (above);
it was never sent. What stays useful from 1a is the real block `0x300`–`0x304` itself, for the
fork: a read-only `50 00` read, `QQ 08 50 00 05 68 06 03 42 00`, checked with `eeprom_check`.
Read on 2026-12-19 with ebusd: `3d 40 32 00 73`, check byte valid
([record](../evidence/vendor-tool-write-tests-2026-12-19.md), last section).

With them, W6 is one step and its restore: End user, DHW setpoint day (`2:0302`) +1 °C, Write,
Read; then back. Expected: two written bytes, `0x302` (the new value) and `0x304` (its check byte,
computed beforehand from the seeded block and listed with the plan), in `50 01` groups
`05 03 02 02 <v>` and `02 04 <check>` (one telegram or two, as the tool splits them); no RAM
write, no other address. Anything else stops the batch. **Before the Write**, all four End
user fields must show real values (no empty or dashed field): the Write rewrites dashed fields
from defaults before it compares, the kind of fill that stopped W3. The new DHW value must stay
within 30–65. The two Clear buttons stay out of every
batch: they erase without asking. So do the History tabs (W5: opening one writes).

## What the owner approves

First the main session's OK for the one restart onto the new code. Then per batch, in the chat
of the driving session, after reading its table: W0 (no write), then W1, W2, W3, W4, W5, W7, each on
its own. W6 is not ready. The step-3 refusal of W3, the seed of W4 and the expected extra writes
of W2 and W4 are part of their batch.
