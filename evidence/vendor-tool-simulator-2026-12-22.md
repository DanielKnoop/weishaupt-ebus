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
