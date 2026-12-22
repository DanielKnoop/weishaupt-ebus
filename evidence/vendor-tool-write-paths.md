# Vendor service tool: every write path, read in the code (2026-12-22)

## What

The write paths of every window of the vendor's service tool (WCM-Diagnose 5.5.19, the build with
the Development menu), read in its code: which button writes, with which service, to which
register or memory byte, after which checks, and what else it writes. Boiler windows first: no
boiler write had been sent by the tool on any bus or simulator. Complements
[vendor-tool-write-comparison.md](vendor-tool-write-comparison.md) (the frame of `50 01` and the
first-generation boiler window, 2026-12-19) and
[vendor-tool-writes-room-unit.md](vendor-tool-writes-room-unit.md) (room-unit writes observed on
the simulator).

## How it was established

Disassembly of the tool's code (method tables of its forms, the item objects each button builds,
the send layer down to the adapter protocol), outside the repository; instruction addresses below
are code addresses of that build. Guards are paraphrased as relations between parameter numbers;
no message text, caption or range text of the tool is copied. Nothing was run, no bus was used.

## The send layer (all boiler windows)

- **Items.** Each button builds a list of items: an action code, an address, a value and the
  device. Read codes and write codes come in pairs per memory: RAM read / write, XRAM read /
  write, EEPROM read / write, SFR read / write, and one more pair; the symbol's list decides the
  pair (resolver around `0x48a768`).
- **Frame** (encoder `0x648010`, assembly `0x643f00`). A write list becomes
  `QQ ZZ 50 01 NN <check> <groups>`, the groups as in the comparison record: `<count−1 | area>
  <low> <values…>`, `05 <high>` when the high address byte changes (the read lists use `06`);
  areas 1 RAM, 2 EEPROM, 3 XRAM, 4 SFR, 6 (the WTC-OB window's code). A telegram holds at most eight
  bytes with the check byte (seven after it, as the comparison record has), and ends after an
  EEPROM group. The check byte is the CRC of the Weishaupt
  messages (`0x643e50`).
- **Target.** Reads go to byte +2 of the device record, writes to byte +1 (`0x64401d`,
  `0x6440c6`); the record defaults to `03` / `08` (`0x56a504`). So every boiler write is sent
  **master to master to the automat's master address** (`03` for `08`, `13` for `18`), as the
  comparison record inferred; the simulator already answers it that way.
- **Access level and key.** A global access level (3 and above widens some minimum and maximum
  values when the R5 window is built). The manufacturer (failsafe) Write of the R5 window and the
  first-generation windows asks the vendor's hardware key through its driver (presence, then a
  16-bit user value); without it the Write stops with a refusal.

## Boiler automat, generation 5 (`TFrmWCM_5`, WTC-GB of the installation)

| Button (tab) | Code | Writes | Guards before sending | Side effects |
|---|---|---|---|---|
| Write (End user) | `0x5bed24` | EEPROM `0x300`–`0x304` (check byte `0x304`), changed bytes only | the flow setpoint against maximum minus hysteresis, the setback against the flow setpoint and minimum plus hysteresis (P31, P30, P32) | all five bytes behind one confirmation when nothing changed; no RAM copy. The tab never builds on our automats (comparison record) |
| Write (Heating engineer) | `0x5bf964` | EEPROM `0x1b`–`0x51` (installer block, check byte `0x51`), changed bytes only, **and each one's RAM copy at EEPROM + `0x90`** (RAM `0xab`–`0xe1`) | P36 against a limit from S11 and S51, **read at the wrong addresses on our automats, so every Write is refused** (simulator C2); P36 ≤ P37 and ≤ P38; P45 ≥ P44; P18, P30, P31, P32 within limits; A14 against S11 and P37; A10 against S51; A33 between P44 and P45 (an empty row counts as −1; the A33 row cannot be reached on the tab) | the check byte recomputed by the tool; all bytes in both areas behind one confirmation when nothing changed; then a re-read of the block. Tab builds on build `b`; Write never reached: refused on P36 (C2), A14 (C2b, C2c: the A rows stay empty after a Read) and A33 (C2d, typed rows); C2 closed |
| Write (Manufacturer) | `0x5c18e4` | EEPROM `0x02`–`0x18` (check byte `0x18`), changed bytes only | the hardware key (refused without it); S32 ≤ S31; the P36 / A14 / A10 checks above as warnings | **then EEPROM `0x00`–`0x01` ← the key's 16-bit value**, then XRAM `0x89` ← `c7` and `0x88` ← `01` (a command to the automat), then a re-read; all bytes when nothing changed |
| Clear (Statistic) | `0x5c2710` | XRAM `0x89` ← `aa`, then `0x88` ← `0a` | none: no confirmation, no access level | a command, not a write of the counters: the automat clears them itself. **Traced on the simulator (C3a): sent four times about 2 s apart, no read** |
| Clear (Error history) | `0x5c2ea4` | XRAM `0x89` ← `6d`, then `0x88` ← `0b` | none | the grid is blanked without a read. **Traced (C3b): four times, no read** |
| Calibration | (empty handler) | nothing in this window | – | the handler is empty; the ionisation calibration write (EEPROM `0xa9`–`0xac`: v, ff−v, v, ff−v) is reachable only from the development window |

XRAM `0x88` / `0x89` are the low bytes of the automat's command byte and its argument (symbol
`init_order_byte`, `0xf088`; the tool masks XRAM addresses to their low byte). Drop-downs and
check boxes of the tabs (P10, P17, P43, P11, the failsafe options, the heating operating mode)
send nothing when changed; the outside-sensor choice is disabled by the window's form and its click only enables or
disables three edit rows (`0x5beac8`): no write path (closed by simulator C7 and the code).

## Other boiler windows (no device of these on the installation)

All use the same items and `50 01` frames; listed for the bench profiles and for third-party
installations.

| Window | Writes, by button | Notes |
|---|---|---|
| WTC first generation and boards 362 / 363 / 364 / WCM45 (`TFrmWCM`, `TFrmWCM362FW1`, `TFrmWCM363`, `TFrmWCM364`, `TFrmWCM45`) | End user: menu block `EEAEPM…` with RAM copy (W6b of the batches); Heating engineer: installer block with RAM copy (WCM45 and the first generation also XRAM), guards on NG_BR_MIN, P36 against S4, P36 ≤ P37 / P38 / A11, P43 ≥ P42; Manufacturer: constant block plus options byte plus the key's address bytes, behind the key; Statistic Clear: the fault counters (the 363 also the maintenance bytes and an XRAM command); Error history Clear: the history block; Io setpoint: three EEPROM bytes, one RAM, one XRAM; Io parameters: three blocks with their check bytes | comparison record: zero fill without confirmation |
| Oil boiler (`TFrmWTO`) | End user and Heating engineer as above (guards P36 ≥ S11, P36 ≤ P37 / P38, P37 / P38 ≤ S10, P43 ≥ P42, P60 between S11 and S10); Manufacturer: six EEPROM items, **no key check found**; Statistic Clear: the fault counters, the ignition and stroke counters, the maximum flow temperature; Error history Clear; system parameters (A21, A23, A27 against S11 / S10) | |
| WTC-OB (`TFrmWTO_OB`) | End user and Heating engineer (P36 ≤ P37, P43 ≥ P42, P78 against P77), system parameters (A7 against P42–P45), identification parameters, each block with a check byte; Statistic Clear; Error history Clear (history block and its XRAM index); history release (after a confirmation) | the block writes use the `50 01` items (EEPROM, XRAM and the area-6 code); the comparison record reads the window's writes as `50 23`, which may hold for its 24 register fields. Which service each button sends is **open** |

## Register windows (service `09 03`, master `ff`)

Frame: `ff <unit> 09 03 04 <reg lo> <reg hi> <value lo> <value hi>`, no check byte (room-unit
record). The registers of each button are the fields of its tab in the catalogue.

| Window | Buttons that write | Guards (relations only) | Traced on the simulator |
|---|---|---|---|
| Room unit FS 2.0 (`35`, `f5`, circuit 2 at `75`) | User, Engineer HC1, Engineer HC2, Engineer DHW, five programmes; Reset history; History Read (selector 2970) | P112 < P113 < P118, P115 < P116, P121 < P122; HC1 P421 ≤ P422, P115 ≤ P422, P427 ≤ P428; HC2 P461 / P462 / P121 / P467 / P468; DHW P133 against P601 / P606 / P610 | User, HC1, HC2 programme, holiday, selector (W1, W2, W5, W7) |
| Room unit FS1 | the same set | P112 < P113 < P117, P114 < P115; P131 / P398 against P391; HC P341 / P342 / P114 / P347 / P348, P361 / P362 / P121 / P367 / P368 | no. Its configuration drop-down reads the **boiler's** memory (installer block and variant) when changed |
| System manager (`15`) | Parameters, DHW programme, circulation programme, HC module, DHW module; Reset history; History Read | P315 ≤ P316, P331 ≤ P332, P351 / P352 / P353; HC P535 ≤ P536, P525 ≤ P553; DHW P572 / P573 / P574 / P580 | Parameters (W3). The P579 drop-down (legionella day, register 257) only enables three fields (`0x618d6c`); its value goes out with the tab's Write (closed: simulator C8 and the code) |
| Solar module | HC, DHW, A parameters (A21 ≤ A22, A24); Reset history; yield Reads (write 1640 / 1620 = 0 first) | | no (no solar module the tool opens) |
| Remote control FB | End user (P171–P177, P362), Engineer (P351 ≤ P352, P358 ≥ P359), programmes | | no |
| Main window | a timer writes register 40 of the system manager while a parameter read runs (bus-scan record); system time window: Send PC time | | no; the time window open three minutes sent nothing (simulator C6) |

## Development windows: never to copy, never in a batch

The EEPROM window (`TfrmEEpromDyn`: test command to the automat, calibration write, check-byte
writes, counter reset, statistic and maintenance writes), the test-bench window (a reset that
writes twelve EEPROM items), the block windows of the boiler control (`TfrmBCC`, `TfrmAnaBCC`)
and the raw sender (`TfrmWCMReglerEBUS`, services `50 03` and free telegrams) all write. They are
reached only from the Development menu of the build that has it.

## Against the fork

Release 4.0.0 writes registers only (`50 23` with its check byte: 124 lines on each FS 2.0 unit,
17 on `15`, 17 on `75`, 7 on each heating module); **no `50 01` and no write to `08`, `18`,
`38`, `78`**. None of the boiler write paths above has a fork counterpart; the register windows
write the same registers with `09 03` where the fork uses `50 23` (comparison record).

## Behaviours never to copy (added to the lists of the two earlier records)

1. **The Manufacturer Write stamps the key into the automat**: EEPROM `0x00`–`0x01` take the
   16-bit value of the vendor's hardware key with every manufacturer write.
2. **Command bytes**: the R5 Manufacturer Write and both R5 Clears drive the automat by writing a
   command and its argument into XRAM; the Clears do it without any confirmation or level.
3. **RAM copies**: the Heating engineer Write writes each changed byte twice, EEPROM and its live
   RAM copy, so the automat runs the new value before any check of its own.
4. **Whole blocks when nothing changed**, behind one confirmation (every block Write).
5. **Development windows**, as listed.

## What this does not prove

Read in the code of one build; only the frames marked "traced" were sent, to the simulator. The meaning of the XRAM commands (`01`,
`0a`, `0b` with their arguments) is the tool's use of them, not the automat's documentation. The
RAM copy offset `0x90` is computed from the symbol file (`0xab` − `0x1b`). The three paths the code pass left open were closed the same day by the simulator
campaign ([vendor-tool-simulator-2026-12-22.md](vendor-tool-simulator-2026-12-22.md)), which also
traced both R5 Clears and found the P36 guard reading the wrong bytes. The Heating engineer Write
was never reached: after P36 the A checks refuse it, because the A rows stay empty after a Read and
the A33 row cannot be reached even when the others are typed (C2b–C2d).
