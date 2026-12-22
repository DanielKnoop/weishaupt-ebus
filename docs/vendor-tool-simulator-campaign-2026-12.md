# Vendor service tool on the simulator: campaign of late December 2026

Prepared 2026-12-22 from the code pass of that day. **Ran the same day, 12:34–13:38: C0–C8, C9
skipped; record: [vendor-tool-simulator-2026-12-22.md](../evidence/vendor-tool-simulator-2026-12-22.md).** For the session that
drives the tool on the desktop PC (no eBUS adapter) against `scripts/toolsim.py`. What each step
checks comes from three records:
[vendor-tool-write-paths.md](../evidence/vendor-tool-write-paths.md) (every write path, read in the
code), [vendor-tool-window-catalogue-2026-12-22.md](../evidence/vendor-tool-window-catalogue-2026-12-22.md)
(coverage against release 4.0.0) and section 6 of [wcm-com.md](../evidence/wcm-com.md).
How the simulator runs: [vendor-tool-simulator.md](vendor-tool-simulator.md). The rules of
[vendor-tool-write-tests.md](vendor-tool-write-tests.md) ("Rules for every batch": connection
proof, never while the real bus is in use, state saved before and restored after, no owner approval for
simulator-only write steps since 2026-12-22, the simulator side's "go" instead) apply to every step here unchanged.

## Ground rules of this campaign

- **Simulator only, every step.** No step runs on the service PC that holds the real adapter; that
  PC stays read only. A step that writes stops at once if the simulator's log does not show the
  expected telegrams, or shows another address or value.
- **The code was read in the installer build; the campaign runs the `b` build.** Each step first
  confirms that the `b` build behaves as the code says (the same tabs, the same buttons).
- **Out of every step:** the Manufacturer Write of any boiler window (it needs the vendor's
  hardware key and writes that key into the automat), the History tabs beyond what a step names
  (opening one writes the selector), and every window of the Development menu.
- **Profile:** `two-wtc-gb-manager-two-em` (the installation) unless a step names another.

## Prerequisites in the simulator (check, do not build here)

| Needed for | What `toolsim.py` must do | State on 2026-12-22 |
|---|---|---|
| C2, C3 | `50 01` to the automat's master address (`03`), acknowledged only, applied to the state, logged `MEM WRITE` | present |
| C2 | the check byte of the EEPROM block `0x1b`–`0x51` | present (`EEPROM_BLOCKS`) |
| C2 | RAM `0xab`–`0xe1` seeded as the image of EEPROM `0x1b`–`0x51` (the Write compares and copies there) | seed it at the console before the step; the RAM bytes are an assumption of the simulator, not on record |
| C3 | XRAM writes to `0x88` / `0x89` stored and logged (no effect on any counter) | present (a memory write like any other) |
| C9 | a profile variant whose passive traffic holds telegrams from master `ff` (the `telegram` entries of a bench profile) | to add: a variant of the installation's profile, outside this campaign's approval |

## Steps

Owner time is the time the owner spends approving and watching, per step.

| Step | Window, tab, action | Expected on the bus | What it confirms | Owner time |
|---|---|---|---|---|
| C0 | connection proof (W0 of the write batches) | reads only | the simulator is the tool's peer | 5 min |
| C1 | boiler `08`: open the window; Heating engineer, Read (no write) | `50 00` reads at `08` of EEPROM `0x1b`+15, `0x2b`+9, `0x35`+4, `0x3b`+2, `0x3f`+7, `0x47`+8 (the catalogue's expected memory of the tab; its fields sit at RAM = EEPROM + `0x90`) | whether the Heating engineer tab builds on the `b` build at all (the End user tab does not); if it does not, C2 is dropped | 5 min |
| C2 | boiler `08`, Heating engineer: one field +1 that no guard names (chosen by the driving session from the catalogue, its byte and new check byte listed before the Write), Write, then back | `50 01` to `03`: EEPROM byte and EEPROM `0x51` (new check byte), RAM byte + `0x90` and RAM `0xe1`; then the re-read of the block. Restore: the same four with the old values | the R5 installer write path end to end: the frame, the RAM copy, the re-read; nothing else written | 15 min |
| C3 | boiler `08`: Statistic, Clear; then Error history, Clear (separate approval: both erase without asking on a real automat) | `50 01` to `03`: XRAM `0x89` = `aa` then `0x88` = `0a`; then `0x89` = `6d`, `0x88` = `0b` (a `05 00` page group may precede) | that the R5 Clears are commands to the automat, not zero fills as in the first generation | 10 min |
| C4 | system manager `15`: hot-water programme and circulation programme tabs, Read only | register reads of 5904–6002 and 6672–6770 at `15`, answered "not available" | that the 84 marks with no answer are these registers; their values then come from a read on the real bus, not from here | 5 min |
| C5 | room units `f5` and `75`: Engineer HC1 and HC2, Read only | among the reads, registers 3, 45, 303, 304, 443, 444, 2560, 2578 at `f5` | which never-asked registers each tab reads; values from the real bus later | 5 min |
| C6 | main window: open the system-time window, wait two minutes, close it; press nothing | nothing written | whether the window writes on a timer while open (not traced in the code) | 5 min |
| C7 | boiler `08`: the outside-sensor choice, one click to another option and back (approval as a write) | either reads only, or `50 01` to `03` | whether that click writes (not traced) | 5 min |
| C8 | system manager `15`: the P579 drop-down, change and change back (approval as a write) | either reads only, or `09 03` to `15` | whether that drop-down writes on change (not traced) | 5 min |
| C9 | optional, needs the profile variant: the tool open on the system manager while the simulator sends, between the tool's requests, `ff 75 50 22 03 70 05 00` and one `50 23` write in the WCM-COM's form, and one `07 ff` from `ff` | the tool's own reads unchanged; one log line for the `07 ff` | that a WCM-COM changes nothing the tool shows (section 6 of the WCM-COM record) | 10 min |

**Size:** nine steps and C0; four of them write on the simulator (C2, C3, C7, C8: about ten
`50 01` or `09 03` telegrams with their restores). About 70 minutes of owner time, in one sitting
or two (C0–C5, then C6–C9).

## What ran (2026-12-22)

| Step | Result |
|---|---|
| C0 | ok: build `b`, "Mobile" connection, scan as the profile |
| C1 | the Heating engineer tab builds and reads (five `50 00` at `08`, in 12-byte groups and the two bytes `0x44`, `0x37`, not in the catalogue's groups) |
| C2 | refused by the tool's P36 guard before any write: the guard reads two installer bytes as the manufacturer's fan speeds; a real automat with our bytes is refused the same way |
| C3 | both Clears sent four times about 2 s apart, no page group, no read after, no confirmation |
| C4, C5 | 94 registers read that the simulator does not hold (the record lists them) |
| C6 | no traffic: no timer write from the system-time window |
| C7 | the outside-sensor choice is disabled: no write path |
| C8 | the P579 drop-down writes nothing on change |
| C9 | skipped |

About 64 minutes. The write-paths record now marks the Clears as traced and the three open paths
as closed.

## After the campaign

- C2 and C3 go into `vendor-tool-write-paths.md` as traced on the simulator; C6–C8 close its open
  paths.
- C4 and C5 give the list of registers for the next read-only session on the real bus (ebusd, not
  the tool's Write buttons).
- No fork change follows from this campaign alone: the fork writes no boiler memory, and a boiler
  write enters it only with the operator's own test on a real automat (rule 7).
