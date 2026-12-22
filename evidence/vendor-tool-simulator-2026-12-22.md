# Vendor service tool on the simulator: the campaign of 2026-12-22

## What

The campaign of [docs/vendor-tool-simulator-campaign-2026-12.md](../docs/vendor-tool-simulator-campaign-2026-12.md),
run on 2026-12-22 from 12:34 to 13:38: the vendor's service tool (WCM-Diagnose 5.5.19, build `b`)
against `scripts/toolsim.py` on the profile `two-wtc-gb-manager-two-em` (the installation). Steps
C0–C8 ran; C9 (a foreign master `ff`) was skipped. It checks, on the tool itself, the write paths
read in its code ([vendor-tool-write-paths.md](vendor-tool-write-paths.md)), and closes the three
paths that the code pass left open.

## How it was established

- **Closed loop, as in the earlier runs.** The tool ran on the PC without an eBUS adapter and
  reached the simulator over its "Mobile" connection; the simulator opens no serial port. Writes
  went to the simulated state only. Simulator-only writes need no per-step approval since
  2026-12-22 (the write-test rules); every step was announced and marked in the log.
- **Seed.** The simulator's state of `08` holds the EEPROM installer block `0x1b`–`0x51` as read
  on both real automats ([bc-installer-parameters.md](bc-installer-parameters.md)). Before the
  steps, its RAM image `0xab`–`0xe1` was set at the console to the same bytes (an assumption of
  the simulator: the RAM copy is not on record). No cyclic telegrams were sent (run without a
  release tree).
- **Bytes.** The simulator's log, split by step markers with `scripts/toolsim_report.py`; the
  log, its console commands and the state files stay outside the repository. What the tool showed
  is the operator's reading of the screen.
- **Code.** Each finding not explained by the log was looked up in the tool's code (instruction
  addresses of that build); the code pass read the installer build, the campaign ran build `b`.
- **No restore needed.** The simulator was stopped after the last step without saving: the state
  on disk is the state before the writes.

## Findings

| Step | Window, action | On the bus (simulator log) | Result |
|---|---|---|---|
| C0 | connection proof | the adapter handshake, then the `07 04` scan of the tool's fixed list; answers as the profile | the simulator is the tool's peer; scan as the profile |
| C1 | boiler `08`, Heating engineer tab, Read | five `50 00` reads at `08`: EEPROM `0x1b`, `0x27`, `0x33`, `0x3f` (12 bytes each) and one request with `0x4b` (7 bytes), `0x44` (1) and `0x37` (1) | **the tab builds and reads on build `b`** (72 parameters shown); the End user tab still does not. The reads differ in grouping from the catalogue's expected memory (same bytes) |
| C2 | Heating engineer: P70 (service interval) 4000 → 4100 h, Write | no write; the two reads of C1 again | **refused by the tool's own guard on P36** before any write (see below) |
| C3a | Statistic, Clear | `ff 03 50 01 07 9e 03 89 aa 03 88 0a`, acknowledged, **four times about 2.1 s apart**; no read after | XRAM `0x89` ← `aa`, `0x88` ← `0a`; no confirmation dialog |
| C4 | system manager `15`: hot-water and circulation programme tabs, Read | about 430 register reads at `15`; 49 registers the state does not hold, answered "not available" | the 42 programme registers 5904–6002 and 6672–6770 are what these tabs read (with 425, 426, 2600, 2702, 274, 65008, 65010 of the other tabs) |
| C5 | room unit `35` Engineer HC2 (reads circuit 2 at `75`), room unit `f5` Engineer HC (no HC2 tab) | reads at `f5` (73), `75` (52), `52` (32), `35` (12), `51` (2); 38 registers not held | the never-asked registers of the room units, listed below |
| C6 | system-time window open about three minutes, nothing pressed | nothing at all | **no timer write**; the window stayed empty because the run had no cyclic telegrams |
| C3b | Error history, Clear (step marker 9) | `ff 03 50 01 07 33 03 89 6d 03 88 0b`, acknowledged, **four times**, no read | XRAM `0x89` ← `6d`, `0x88` ← `0b`; no confirmation |
| C7 | boiler `08`: the outside-sensor choice | nothing | the control is disabled; a click does nothing |
| C2b | boiler `08`, Heating engineer: P36 set to 63 % in the state, P70 4000 → 4100 h, Write (14:42–14:48) | no write; the block read three times | **refused by the second guard, on A14** (section C2b) |
| C2c | boiler `08`, Heating engineer: the C2b recipe (P36, A14, A10 and the check byte set), Read, the same Write (14:53–14:59) | no write; the block read twice | **refused again on A14**; the A rows stayed empty (section C2c) |
| C2d | boiler `08`, Heating engineer: A rows typed by hand (values equal to the bytes), the same Write (15:13–15:18) | no write; the block read twice | **refused on A33**, a row the tab does not show; then an access violation; **C2 closed** (section C2d) |
| C8 | system manager `15`, Engineer DHW: P579 (legionella day, register 257) Monday → Tuesday | reads only (28 at `15`); no `09 03` until the end of the step | changing the drop-down writes nothing |

**C2: the P36 guard, read in the code (`0x5bf9b2`–`0x5bfb06`).** Before any write the Heating
engineer Write compares P36 (minimum load, EEPROM `0x2d`) with a limit built from two values it
read just before. Which formula applies depends on two digits of the automat's symbol-file name
(characters 3–4, `11` for `WH11928`):
- digits `00`: the limit is S11 in % (raw × 100 / 256 + 0.39, rounded to 0.1);
- digits `90`: the limit is S11 raw;
- any other (our automats): the limit is **S11 × 60 / (S51 × 60 − 240) × 100**, S11 and S51
  taken as fan speeds in units of 60 rpm (minimum load speed and maximum speed). P36 below the
  limit refuses the whole Write.

The tool takes S11 and S51 from **EEPROM `0x44` and `0x37`**, the addresses its symbol file gives
for them in RAM (`0x44`, `0x37`), read with the EEPROM code (`0x5bcfe8`, `0x5bd017`, and the read
`02 44 02 37` of C1). On our automats those EEPROM bytes are installer parameters of the same block
(A5, fan controller I term, = 13; A22, maximum spread, = 25), not the manufacturer's speeds. So
the guard computes 13 × 60 / (25 × 60 − 240) × 100 = 61.9 % and refuses P36 = 23 (`0x17`).
**A real automat with these bytes, which are the bytes read on both of ours, would be refused the
same way**: the guard runs in the tool, before anything is sent, whatever field changed. The tool
cannot write the Heating engineer tab of our automats unless P36 is set to 62 % or more.
*The use of a RAM address as an EEPROM address is read in the code and seen on the bus; that the
manufacturer's S11 and S51 sit elsewhere (the manufacturer block, RAM `0x44` and `0x37`) is the
catalogue's reading of the symbol file.*

**C3: why four times.** The Clear handlers build their two-byte list once and send it once
(`0x5c2710`, `0x5c2ea4`: one call of the send method, then a one-shot flag). The repetition is in
the send layer: a master-to-master write is acknowledged and gets no answer data, and the tool
repeats the telegram after a timeout; the interval matches the 2000 ms timer of the adapter state
machine (`0x64717a`). The retry count itself was not located. *Inferred:* that the real vendor
adapter reports the same outcome as the simulator was not checked, so on a real automat the
command may go out once or four times. Both commands are the same bytes each time.

**C7: why the control is disabled.** The window's form defines the outside-sensor group as
disabled, and no code of the window enables it: the window only sets its position from the
automat's reply. Its click handler (`0x5beac8`) only enables or disables three edit rows of the
window. It is a display, not a write path.

**C8: what P579 does.** Its change handler (`0x618d6c`) enables three other fields of the tab when a
day is chosen and disables them on "off"; it sends nothing. The value goes out only with the tab's
Write button, which C8 did not press.

**I46 on the statistics tab** showed −19 752: the known display of the complement of EEPROM
`0x305` (`4d 27`, 19 751) ([bc-counters.md](bc-counters.md)), reproduced from the recorded bytes.

## C2b: P36 raised, the next guard (14:42–14:48)

**Run.** The simulator's EEPROM `0x2d` (P36) was set to `3f` (63 %) and the block's check byte
`0x51` to `b3` (the tool's rule over `0x1b`–`0x50`), then the tab was read again and the same P70
change (4000 → 4100 h) written. The reads show the new bytes (`… 21 3f 17 …`, `… 4b b3 0d 19`).
The Write passed the P36 guard and stopped at the next one, a box naming the A14 relation; **no
`50 01` was sent**.

**The guard chain of the Heating engineer Write, read in the code (`0x5bf964`–`0x5c05fc`).** In
order; the first failure stops the Write with a box and sends nothing. P fields are rows of the
installer edit group, A fields rows of the system-parameter group; bytes as on our automats.

| # | Check (refused when false) | Fields, EEPROM byte | Our bytes | Passes |
|---|---|---|---|---|
| 1 | 1 ≤ P32 ≤ 7 | P32, low nibble of `0x1d` | 4 | yes |
| 2 | P31 ≤ 85 | P31 `0x1b` | 80 | yes |
| 3 | P30 ≥ 8 | P30 `0x1c` | 8 | yes |
| 4 | P30 + P32 ≤ P31 | | 12 ≤ 80 | yes |
| 5 | if P18 is enabled: 8 ≤ P18 ≤ P31 | P18 `0x22` | 60 | yes |
| 6 | P36 ≥ limit L (C2) | P36 `0x2d` | 23 (63 after C2b) | no (yes after C2b) |
| 7 | P36 ≤ P37 | P37 `0x2f` | 100 | yes |
| 8 | if P38 is enabled: P36 ≤ P38 | P38 `0x3f` | 100 | yes |
| 9 | if P45 is enabled: P44 ≤ P45 | P44 `0x31`, P45 `0x32` | 50, 100 | yes |
| 10 | every enabled P field within its own minimum and maximum (the loop `0x5c003e`) | all P rows | as read | yes, as far as C1 showed no box |
| 11 | A14 ≥ L (the same limit) | A14 row (read from `0x2e`) | the row was empty: −1 (C2c) | **no: C2b, C2c** |
| 12 | A14 ≤ P37 | | 100 | – |
| 13 | A10 ≤ S51 | A10 row (from `0x25`, × 60 rpm), "S51" = `0x37` × 60 | the bytes give 5520 > 1500; an empty row gives −1 | – |
| 14 | A10 ≥ S51 − M, M = 600 or 480 rpm by the automat's name (`0x5b6efb`) | | | – |
| 15 | for symbol-file digits 11 to 89 (ours: 11): P44 ≤ A33 ≤ P45 | A33 `0x30` | 50 | yes |
| 16 | every enabled A field within its own minimum and maximum (the loop `0x5c0540`) | all A rows | as read | not reached |

L = round(S11 × 60 × 100 / (S51 × 60 − 240)), with "S11" = EEPROM `0x44` and "S51" = EEPROM
`0x37` (C2): 13 × 6000 / 1260 = 61.9, so L = 62. The checks of rows 13 and 14 use the same
"S51" (25 × 60 = 1500 rpm). Checks 6, 11, 13 and 14 all rest on the two bytes the tool reads at the
wrong addresses.

**Superseded by C2c (below): this assumed the A rows show the bytes they are read from; in C2c
they stayed empty, so the recipe does not pass.** The smallest change to the simulator's state
that would pass every check *if the A rows were filled* (no change of `0x44` or
`0x37`, which would move L and S51 for all four checks):
- `0x2d` (P36) = `3f` (63 ≥ 62, ≤ P37 and P38);
- `0x2e` (A14) = `3f` (63 ≥ 62, ≤ P37);
- `0x25` (A10) = `19` (25 × 60 = 1500 rpm: ≤ 1500 and ≥ 1500 − 600);
- `0x51` = `82`, the check byte over `0x1b`–`0x50` with these three;
- the same four in the RAM image (`0xbd`, `0xbe`, `0xb5`, `0xe1`), so the state stays consistent.
Then Read the tab, so the tool's "last read" holds these bytes. Checks 10 and 16 depend on every
other field's own range; the bytes are the automats' own, and C1 and C2b showed no range box, but
the A loop was never reached.

**What the Write would then send** (read in the code, not yet seen; it assumes the guards pass): only the bytes that differ
from the last Read, each written twice, plus the recomputed check byte. With P70 4000 → 4100 h:
EEPROM `0x24` = `29` and `0x51` = `a8`, RAM `0xb4` = `29` and `0xe1` = `a8`, in `50 01` frames to
`03` (one frame or more, any order; a frame ends after an EEPROM group); then a Read of the block.
Not the whole block: that is sent only when nothing differs, behind a confirmation.

## C2c: the C2b recipe applied, the A rows stay empty (14:53–14:59)

**Run.** The state was set as listed in C2b (EEPROM `0x2d` = `3f`, `0x2e` = `3f`, `0x25` = `19`,
`0x51` = `82`, and the same in the RAM image). The tab's Read returned them (`… 3c 00 28 19 25`,
`… 21 3f 3f 64 …`, `… 4b 82 0d 19`) and P36 showed 63. The whole system-parameter column (A1 to
A33) **stayed empty, before and after the Read**, and the Write stopped again on the A14 relation.
**No `50 01` was sent.**

**Read in the code.**
- **Where the A rows get their values.** From the same Read as the P rows, nowhere else. The
  window builds one read list over EEPROM `0x1b`–`0x51` (plus the two bytes `0x44` and `0x37`). For
  each answered item, the answer handler fills the P item list (`0x5bc296`) and then the A item list
  (`0x5bc2aa`) with the same routine (`0x63fdf0`). The A items are bound to the A rows when the
  window is created (`0x5b8445`–`0x5b8cd8`). Their symbols are all RAM symbols of the automat's
  symbol file (A14 at RAM `0xbe`, i.e. EEPROM `0x2e`, A10 at `0xb5`/`0x25`, A33 at `0xc0`/`0x30`),
  mapped to EEPROM with the same offset as the P items (`0x90`). There is no other read, no other
  tab and no other address for them.
- **Access level.** A routine run after every Read (`0x5c3d00`) enables or disables the A group by
  the access level: disabled at the two lowest levels and at the level used when the symbol file
  lacks two flags, enabled from level 2 up. The A checks run only when the group is enabled (the test
  at `0x5c010f` skips all of them otherwise). The refusal on A14 shows that the group was enabled,
  so the level did not blank it.
- **Why the rows stayed empty: not found.** On paper the Read fills them. The code read here is the
  installer build of the tool; the session drives the other executable of the same version. A
  difference between the two is one candidate; the cause was not pinned down.
- **What an empty row gives the checks.** The row-value routine (`0x4902d8`) returns **−1** for an
  empty row, for one that shows "--" or "??", and for any text it cannot parse. It writes "??" into
  a row that was empty. So in C2b too, A14 was most likely −1, not 23.

**Can any state pass with the A rows empty?** No. Check 11 (A14 ≥ L) would need L < 0, which
needs EEPROM `0x37` ≤ 3. Even then, check 15 (P44 ≤ A33 ≤ P45, active for our symbol-file digits)
needs P44 ≤ −1, and P44 comes from a filled P row, so it is never below 0. No EEPROM bytes pass
while the A group is enabled and empty.

**What is left.** The A group is editable (not read-only in the form). Typing values into the A
rows by hand before the Write might pass the A checks. But every enabled A row is range-checked
(check 16), so all of them need a valid value, and how the tool turns typed text into bytes for the
other A rows is not known. If the rows cannot be typed into, or the attempt is refused, **C2 closes
as: the Heating engineer Write cannot pass from this tab on these automats in the simulator.**

## C2d: the A rows typed by hand; refused on A33, C2 closed (15:13–15:18)

**Run.** With the C2c state, the operator typed values into the A rows that encode back to the
simulator's own bytes, so that only P70 would differ: A1 10, A2 2, A4 8, A5 13, A6 1, A7 21,
A10 1500, A11 60, A12 120, A13 60, A14 63, A15 1, A21 40, A22 25, A23 2, A31 25, A32 0. The
17 rows A1–A32 kept the typed values. **No A33 row was visible** on the tab, so A33 could not be
typed. The Write passed the A14 checks and stopped on the A33 relation (A33 below P44). An access
violation (reading address 0) followed the box, and the next Read blanked the A rows again. **No
`50 01` was sent**; the block was read twice.

**Read in the code.**
- **A33 has no other source.** Check 15 takes A33 only from the eighteenth row of the A group
  (`0x5c040e`, row `0x11`); that row is bound to the A33 item (EEPROM `0x30`) when the window opens,
  and the item is filled only by the tab's Read, like the other A rows. Nothing else reads, computes
  or defaults it. P44 and P45 come from the P group. An empty row counts as −1 (C2c), and P44 is
  never below 0, so the check fails whenever the A33 row is empty.
- **The row exists in the form** (18 captions; the code enables row `0x11` at access level 2 and up
  for our symbol-file digits, the same condition that turns check 15 on). The group is 264 pixels
  high with its scroll bars switched off, so the eighteenth row is most likely drawn below its lower
  edge: present, counted, but not reachable with the mouse. Not proven; moving into it with the Tab
  key from A32 was not tried.
- **The access violation** follows the refusal box, in the code that moves the focus back to the
  offending field; which control it hits was not pinned down.

**C2 closed.** On the simulator the Heating engineer Write of boiler `08` cannot pass from this tab:
the A rows are not filled by the Read (C2c, cause not found), and the A33 row cannot be typed into.
On a real automat with its own bytes it is refused earlier, by the P36 check (C2): the limit is
built from EEPROM `0x44` and `0x37`, and P36 = 23 is below it. The bytes the Write would send stay
a reading of the code (C2b), never seen on the bus.

## What the screens showed (the driving session's notes)

Not in the log; the operator's reading of the tool's screens, glossed.

- **C2.** The refusal was one box naming the P36 relation of the guard above (OK button only).
- **C3.** After C3b (Error history, Clear) the tool showed its data-transfer error box; after C3a
  (Statistic, Clear) it did not. In the log the two are alike: four acknowledged `50 01` writes
  about 2.1 s apart, no answer data, no read after either (C3a's statistics read 40 s later was the
  operator's Read). Neither handler waits for the automat: both build the two-byte list, send it
  once through the same routine (`0x5beb20`) and set a one-shot flag; neither reads XRAM `0x88`
  back to see the command taken. The History Clear also blanks its grid at once. So the box is not
  a check of the command byte. Most likely it is the send layer giving up after its repeats, but
  why it showed after one Clear and not the other was **not found** in the code.
- **Access violations when re-opening the boiler window.** Two boxes came when the window was
  opened again by a fast double-click; nothing opened. This comes from how the window was opened,
  not from the simulator; no telegram is linked to it.
- **C7.** The outside-sensor group showed "yes (A)" throughout, as set from the automat's reply,
  and stayed disabled. **C8.** The system manager's Configuration drop-downs were all disabled;
  the legionella-day drop-down was set back to Monday, and no frame was sent.

## Registers the tool read that no record answers (94)

The simulator answered "not available" for these; they are the list of the next read-only read on
the real bus (with ebusd, not the tool's Write buttons).

| Address | Registers |
|---|---|
| `15` (C4) | 274, 425, 426, 2600, 2702, 5904–5906, 5920–5922, 5936–5938, 5952–5954, 5968–5970, 5984–5986, 6000–6002, 6672–6674, 6688–6690, 6704–6706, 6720–6722, 6736–6738, 6752–6754, 6768–6770, 65008, 65010 |
| `15` (C8) | 118, 120, 309, 320, 5105, 5106, 65007 |
| `35` | 1, 3, 13 |
| `75` | 282, 298, 303, 304, 443, 444, 1556, 2204–2210, 2560, 2578, 2588, 2651, 3103, 3105 |
| `f5` | 1, 13, 271, 277, 298, 306, 315, 1711, 2417, 2588 |
| `52` | 12, 86, 87, 645, 1710 |

Several are defined or hypotheses in release 4.0.0 (for example 274, 425, 426, 2600 at `15`; 1,
282, 1556, 2651 at the room units): the simulator's state simply did not hold them. With the
142 fields that no record answers
([vendor-tool-window-catalogue-2026-12-22.md](vendor-tool-window-catalogue-2026-12-22.md)), they
make the read list of the next real-bus window.

## Behaviours never to copy (added)

1. **A guard on the wrong bytes.** A write refused because of a limit computed from bytes that are
   not the parameters it names (C2).
2. **A command repeated without a read.** A Clear went out four times and was never followed by a
   read showing its effect (C3).

## What this does not prove

The simulator proves what the tool sends and refuses; no automat was written. The RAM image of the
installer block is a seed of the simulator. Whether the vendor adapter makes the tool repeat a
master-to-master write on a real bus is not known, nor why the data-transfer error box followed
one Clear and not the other. C9 did not run.

## Equipment

Simulated installation: two WTC-GB automats (generation 5), a system manager, three room units,
two heating modules. Tool: WCM-Diagnose 5.5.19 build `b`, on a PC without eBUS adapter.

## Date

2026-12-22, 12:34–13:38 (run); code read the same day.
