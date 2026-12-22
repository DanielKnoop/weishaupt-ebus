# Boiler automats WTC-GB and WTC-OB: every statistic of the vendor tool, against the definitions

## What

An inventory of everything the two boiler automats count or accumulate (hours, starts, failed
ignitions, flame losses, resets, shut-offs, mains switch-ons, per-day counters, consumption,
per-code fault and warning counters, fault history, reference values for the service counter),
as the vendor diagnosis program knows them, compared with what the definitions on `weishaupt`
(`20f931d`) already read. One table per automat, then the candidates.

**No definition is changed by this record.** It gathers the earlier records, adds what a
complete pass over the two symbol tables and the tool's forms shows, and lists what each
remaining item still needs.

Short answer:

- **Gas automat WTC-GB (`WH11928`): every counter the tool shows is defined.** The EEPROM
  statistics area `0x192`–`0x1ed` holds 44 values: 33 fault counters, 9 operating counters (all
  defined, all nine matched one by one against the tool's developer window) and two counters the
  developer window alone shows, `EEA_WRONG_ADR` and `EEA_FCODE_NOT` (located, not defined, 0 when
  seen). The only other stored statistic is the reference behind the tool's "burner operation
  since last service": two bytes at EEPROM `0x305` (located, not defined; the hours since service
  are already defined as the register `BurnerServiceHours`).
- **Oil automat WTC-OB (`WH04370`): the counters with a panel value are defined; most of the
  rest is located, not defined.** Not defined: four operating counters (`0x336`–`0x33d`: two
  shut-off counters, warm starts, cold starts, not on the tool's statistics tab), 51 of the 53
  fault and warning counters the tool shows (`0x352`–`0x3c9`, only F12 / W12 are defined), 16
  counters in the same area the tool does not show (`0x3b8`–`0x3db`), and a system statistic of
  ten entries with a pointer and a reset counter (`0x18`–`0x2f`) that only the developer window
  addresses.
- **Neither firmware keeps a minimum / maximum memory.** The tool's min / max captions belong to
  the solar module's form, not to an automat.
- **The graph window** (section 5) plots live values, not statistics: 30 channels on the WTC-GB,
  all resolved and tied to the tool's requests on the bus earlier, 10 of them defined (the 13 inputs
  and outputs are bits of two RAM bytes whose bit numbers are not confirmed); 39 channels on the
  WTC-OB, all resolved in XRAM, 8 read by a message (one of them as an ignored byte).
- **The service PC pass** (section 4, 2026-12-16, read only) tied the boiler window's statistics
  tab to its eleven requests on both boilers, and opened the developer window on boiler B for the
  first time: every value it shows equals the bytes; `EEA_WRONG_ADR` and `EEA_FCODE_NOT` are 0 on
  B too, and only the developer window reads them. The graph window was run idle on both boilers
  (section 5): its requests are tied, the idle bytes of RAM `0x27` / `0x2b` fit the assumed bit
  order, but no burner start was seen, so the bit numbers stay unconfirmed.

## How it was established

### 1. Sources

- **Vendor symbol tables** `WH11928` (gas, software 11.xx, hardware 5) and `WH04370` (oil,
  software 04.xx), extracted earlier ([vendor-software-analysis.md](vendor-software-analysis.md)).
  Every symbol of the EEPROM (`Konst`) list of both tables was gone through, and every RAM and
  XRAM symbol whose name points to counting (counter, number, hours, statistic, history, today,
  service, maximum, minimum). Which table an automat gets: [automat-firmware-tables.md](automat-firmware-tables.md).
- **The tool's forms**: the item lists already decoded from the program (which symbol each field
  binds, its type) and the forms' resources (tab and row captions; described here in our own
  words). Forms used: the gas automat of hardware 5 (`frmWCM_5`), the oil automat
  (`frmWTO_OB`), the developer window (`frmEEpromDyn`) and the BCC analysis window
  (`frmAnaBCC`). Static reading only; nothing run.
- **Earlier passes on the service PC**, both WTC-GB of this installation:
  [service-tool-log.md](service-tool-log.md) (2026-11-16),
  [service-tool-ui-exploration.md](service-tool-ui-exploration.md) (2026-11-19, developer
  window), [service-tool-pass-2026-11-29.md](service-tool-pass-2026-11-29.md).
- **Bus reads**: [bc-counters.md](bc-counters.md), [bc-fault-counters.md](bc-fault-counters.md),
  [bc-fault-history.md](bc-fault-history.md), [bc-info-values.md](bc-info-values.md),
  [register-survey-findings.md](register-survey-findings.md).
- **WTC-OB**: no oil automat here. Third-party reads of a WTC-OB 35-B, software 05.20
  ([wtc-ob-third-party-reads.md](wtc-ob-third-party-reads.md)), the static reading of the oil
  form ([wtc-ob-history-statistics.md](wtc-ob-history-statistics.md)) and the register list of a
  second WTC-OB from a public repository ([wtc-ob-18b-public-repository.md](wtc-ob-18b-public-repository.md)).
- **Definitions**: `src/wolf/wtc_inc.tsp`, `08.w.bc1.SW1104.tsp` (and `18.w.bc2.SW1104.tsp`,
  the same messages), `08.w.ob.HW5103.tsp` on `weishaupt` `20f931d`.

Status words of the tables:

- **defined**: a message on `weishaupt` reads it.
- **located, not defined**: area, address and size are known from the symbol table (and the
  form, where it shows it); no message reads it.
- **tool only**: the tool shows or names it, but no address could be tied to it.
- **third-party source only**: named by another controller's published code, not by the vendor
  tool; no value.
- **left out**: known and readable, deliberately not defined (a duplicate, or not a statistic).

### 2. Gas automat WTC-GB, table `WH11928`

Addresses are EEPROM (`50 00`, area 2) unless said. "Boiler window" is the tab "Statistic" of the
automat's own window; "developer window" is the tab "Statistik" of the window that `Development`, EEPROM opens
(second build only). Types of the boiler window: 7 = 16 bit, 8 = 24 bit, low byte first.

| Statistic | Symbol | Area, address, size | Where the tool shows it | Our message / field | Status | Evidence |
|---|---|---|---|---|---|---|
| Operating hours (mains on) | `EEA_H_PON` | `0x1e6`, 3 | boiler window, last row (type 8); developer window | `Counters.OperatingHours` | defined | developer window 87 208 = bytes `a8 54 01` (2026-11-19, A); steps one per hour (2026-11-16) |
| Burner hours | `EEA_H_BON` | `0x1e9`, 2 | boiler window row "I43" (type 7); developer window; panel i43 | `Counters.BurnerHours` | defined | developer window 20 197 = `e5 4e`; same value as register `2a 02` (i43) |
| Burner starts | `EEA_N_ZUE` | `0x1eb`, 3 | boiler window row "I42" (type 8); developer window; panel i42 | `Counters.BurnerStarts` | defined | developer window 187 277 = `8d db 02`; panel i42 shows it / 1024 (comment of the field) |
| Mains switch-ons | `EEA_N_PON` | `0x1da`, 3 | boiler window row "number of mains-on" (bound as type 7, 16 bit); developer window (3 bytes) | `EventCounters.PowerOnCount` | defined | developer window 221 = `dd 00 00`; B 226 |
| `EEA_N_KON` (meaning not established) | `EEA_N_KON` | `0x1dd`, 3 | developer window | `EventCounters.Ukn6` | defined (unnamed) | developer window 4 = `04 00 00`; B 3; never seen to change |
| Resets | `EEA_RES_CNT` | `0x1e0`, 3 | developer window | `EventCounters.ResetCount` | defined | developer window 1 471 = `bf 05 00` |
| Shut-offs | `EEA_SHUT_OFF` | `0x1e3`, 3 | developer window | `EventCounters.ShutOffCount` | defined | developer window 1 = `01 00 00` |
| Burner hours of the day | `EEA_HBRONTAG` | `0x1d8`, 1 | developer window | `EventCounters.BurnerHoursToday` | defined | developer window 0; 0 on both boilers whenever read, meaning by the name only |
| Ignitions of the day | `EEA_NZUENDTAG` | `0x1d9`, 1 | developer window | `EventCounters.IgnitionsToday` | defined | as above |
| Fault counters, one per code number, F11 … F57 (33) | `EEA_FC_57` … `EEA_FC_11` | `0x196`–`0x1d7`, 2 each | boiler window, 32 rows (code 33 has no row); developer window, all 33 | `FaultCounters1`–`7`, `Code11` … `Code57` | defined | developer window: all 35 values of `0x192`–`0x1d7` equal the bytes (2026-11-19, A); [bc-fault-counters.md](bc-fault-counters.md) |
| Wrong-address counter (by the name) | `EEA_WRONG_ADR` | `0x192`, 2 | developer window only | – | located, not defined | developer window 0 = `00 00` (A) |
| Unknown-fault-code counter (by the name) | `EEA_FCODE_NOT` | `0x194`, 2 | developer window only | – | located, not defined | developer window 0 = `00 00` (A) |
| Hours since the last service | (register, no symbol) | `50 22` `bc 02`, × 10 h | boiler window row "I46", but computed (see next row), shown wrongly; panel i46 | `BurnerServiceHours` | defined | 440 / 390 h against the tool's figure (2026-11-16, 2026-11-18) |
| Burner hours at the last service (reference of "I46") | no symbol (between `EEA_MAINPARACRC` `0x304` and `EEA_TVSOLL_EPM2` `0x307`) | `0x305`, 2, high byte first | read for the boiler window's "I46", which shows its bitwise complement | – | located, not defined | `4d 27` (19 751, A) and `4c ca` (19 658, B), unchanged between 2026-11-16 and 2026-11-29; burner hours minus 19 751 = the register's service hours ([service-tool-log.md](service-tool-log.md)) |
| Service interval P70 (a setting, shown on the statistics tab) | `WARTUNGSINTERVALL` | `0x24`, 1, × 100 h | boiler window, below "I46" | `InstallerParameters*` (P70) | defined | 40 → 4 000 h |
| Fault history: pointer and six entries | `EEA_F_HIST_PTR_LOW` / `_HIGH`, `EEA_F_HIST_ANF` … `_END` | `0x200`–`0x201`, 2; `0x202`–`0x231`, 6 × 8 | tab "Error history" of the boiler window | `FaultHistoryPointer`, `FaultHistorySlot1`–`6` | defined | [bc-fault-history.md](bc-fault-history.md) |
| Burner starts / 256 | – | `50 22` `27 02` (= EEPROM `0x1ec`–`0x1ed`) | not used by the tool | – | left out | duplicate of `BurnerStarts` ([register-survey-findings.md](register-survey-findings.md)) |
| Burner hours, register | – | `50 22` `2a 02` | not used by the tool; panel i43 | `BurnerHoursRegister` (`bc1`, `bc2`) | defined 2026-12-22 as an alternate path, level `service` | duplicate of `BurnerHours`, kept as a second path ([register-survey-findings.md](register-survey-findings.md)) |
| Statistics enable / code byte | `EEA_STATI_AKTIV` = `EEA_P_CODE` | `0xfa`, 1 | – (the gas form has no field for it) | – | left out (a flag, not a count) | table only |
| Run-time counters (reset counter for F55, repetitions of a fault before lockout, damper retries, …) | `RES_CNT` (RAM `0x5b`), `CNTF_CODE_1X` / `2X` / `6X` (XRAM `0xf0b5`–`0xf0b7`), `cnt_Klappe` (XRAM `0xf0e2`) and others | RAM / XRAM | none | – | left out (volatile working counters, not statistics) | table only |

**Grouping, from the table's length constants.** `WH11928` has three length constants that cut
the area into blocks, which the addresses confirm exactly: `L_FCODE_ZAEHLER` = 72 bytes from
`0x192` to `0x1d9` (the two developer counters, the 33 fault counters and the two counters of
the day); `L_EWIGEN_ZAEHLER` = 20 bytes from `0x1da` to `0x1ed` (mains switch-ons, `EEA_N_KON`,
resets, shut-offs, operating hours, burner hours, burner starts; the name says "permanent
counters"); `L_FHIST` = 48 bytes, the six history entries `0x202`–`0x231`. **Inferred, not
checked:** the reset buttons of the statistics tabs clear the first block and leave the second.
The tool's test-bench command list names three separate resets ("counter", "device statistics",
"user statistics"); none was used, and which block each clears was not traced.

**What the boiler window does not show.** Its statistics tab has 32 fault rows, a row each for
burner starts and burner hours, the two software versions, the service figure with P70, the
mains switch-ons and the operating hours. The counter fields stayed empty on every pass of the
second build (only the versions, the service figure and P70 showed); the developer window is
where the values were read. The resets, shut-offs, `EEA_N_KON`, the counters of the day and
code 33 have no row in the boiler window at all.

**System statistic of the developer window.** The tab "BCC-ID" of the developer window has a
"system statistic" group (ten two-part entries, a pointer, three reset counters) bound to the
symbols `EEA_SYS_STATI_ANF` … `EEA_SYS_RES_CNT`. None of them is in `WH11928`, so on this automat
the group has nothing to read (it showed nothing on 2026-11-19). The BCC analysis window's
"fault recorder" (ten entries of code, hours, 20-second steps, pointer, operating hours) binds no
symbol at all in the decoded items: tool only, for neither automat.

### 3. Oil automat WTC-OB, table `WH04370`

Addresses are EEPROM unless said, from `WH04370` (software 04.xx); the third-party automat runs
05.20, whose table is not shipped. "Statistics tab" is the oil form's tab "Statistik" (53 fault
rows, then 8 counter rows); the third-party reads are of 2026-12-14 (burner off).

| Statistic | Symbol | Area, address, size | Where the tool shows it | Our message / field | Status | Evidence |
|---|---|---|---|---|---|---|
| Shut-offs, first kind | `EEA_N_SHUT_OFF1` | `0x336`, 2 | not on the form | – | located, not defined | table only |
| Shut-offs, second kind | `EEA_N_SHUT_OFF2` | `0x338`, 2 | not on the form | – | located, not defined | table only |
| Warm starts | `EEA_N_WARMSTART` | `0x33a`, 2 | not on the form | – | located, not defined | table only |
| Cold starts | `EEA_N_KALTSTART` | `0x33c`, 2 | not on the form | – | located, not defined | table only |
| Failed ignitions | `EEA_N_BAD_ZUEND` | `0x33e`, 2 | statistics tab | `OperatingStatistics1.FailedIgnitions` | defined | third party: 0 |
| Flame losses | `EEA_N_FLAUSFALL` | `0x340`, 2 | statistics tab; panel i48 (inferred) | `OperatingStatistics1.FlameLosses` | defined | third party: 0 against i48 0; not told apart from the W22 counter (also 0) |
| Time since the last service | `EEA_H_WART_BON` | `0x342`, 2 | statistics tab (first counter row); panel i45 | `OperatingStatistics1.ServiceCounter` | defined | third party: 340 against i45 34 (h × 10 on the panel); unit of the counter open |
| Oil consumption, litres | `EEA_N_OEL` | `0x344`, 3 | statistics tab; panel i46 / i47 | `OperatingStatistics1.OilConsumption` | defined | third party: 998 = i46 0, i47 998 |
| Burner hours | `EEA_H_BON` | `0x347`, 3 | statistics tab; panel i42 / i43 | `OperatingStatistics1.BurnerHours` | defined | third party: 340 = i42 0, i43 340 |
| Burner starts | `EEA_N_BON` | `0x34a`, 3 | statistics tab; panel i40 / i41 | `OperatingStatistics2.BurnerStarts` | defined | third party: 4 646 = i40 4, i41 646 |
| Operating hours (mains on) | `EEA_H_PON` | `0x34d`, 3 | statistics tab | `OperatingStatistics2.OperatingHours` | defined | third party: 2 261, no panel value |
| Mains switch-ons | `EEA_N_PON` | `0x350`, 2 | statistics tab | `OperatingStatistics2.PowerOnCount` | defined | third party: 11, no panel value |
| F12 / W12 counters | `EEA_FC_VL_WT_STW_OT` / `_W` | `0x354`, `0x356`, 2 each | statistics tab | `FaultCounters12.Fault` / `.Warning` | defined | third party: 0 and 34 |
| F22 / W22 counters (flame lost in operation) | `EEA_FC_NO_FL_BETRIEB` / `_W` | `0x372`, `0x374`, 2 each | statistics tab | – | located, not defined | third party: both 0 (one read, no panel value) |
| The other 49 fault and warning counters of the statistics tab (F11, F13, W14, W15 / F15, W16 / F16, W17 / F17, W19 / F19, W21 / F21, F23, W24, W25, W27, W28, F29–F32, W33–W35, W36 / F36, F37–F39, F41, W42, W43 / F43, F44, F45, F47, F48, F50–F58, F70, F71) | `EEA_FC_…`, one per row ([wtc-ob-history-statistics.md](wtc-ob-history-statistics.md), section 3) | `0x352`–`0x3b7`, `0x3c6`–`0x3c9`, 2 each | statistics tab | – | located, not defined | form binding and table; the layout of the area holds for 05.20 at `0x354`–`0x357` and `0x372`–`0x375` |
| Counters not on the form: 4–20 mA input, six BCC counters, nine bus-communication counters (system manager, room unit, heating modules 1–7) | `EEA_FC_4_20MA_ERR`, `EEA_FC_BCC_*`, `EEA_FC_EBUS_COM_TO_*` | `0x3b8`–`0x3c5`, `0x3ca`–`0x3db`, 2 each | not on the form | – | located, not defined | table only; the last ends at `EEA_ERR_STATI_END` `0x3db` |
| Fault history: pointer and 16 entries | `EEA_HIST_PTR`, `EEA_HIST_ENTRY_00` … `_15` | `0x2bc`, 1; `0x1bc`–`0x2bb`, 16 × 16 | tab "Error history" | `FaultHistoryPointer`, `FaultHistoryEntry1`–`16` (+ `Values`) | defined | third party: pointer 5, entry 5 = the panel's fault memory 1 |
| History release byte | `EEA_HIST_RELEASE` | `0x2bd`, 1 | not read by the form | – | located, not defined | table only; not a count |
| System statistic: ten 2-byte entries, pointer, reset counter | `EEA_SYS_STATI_ANF` … `eea_sys_stati_end`, `EEA_SYS_STATI_PTR`, `EEA_SYS_RES_CNT` | `0x18`–`0x2b`, `0x2c`, 1; `0x2d`, size open (the next symbol is at `0x2f`; the developer form lists three reset-counter fields) | developer window, tab "BCC-ID" (not opened on an oil automat) | – | located, not defined | table and the developer form; the table puts other symbols (`EEA_APPL_IDF_ANF` `0x28`) inside the same range, so the entry layout is not established |
| Stored lockout and fault codes | `EEA_ZFM_LOCKOUT`, `EEA_ZFM_ERR_GERAET`, `EEA_ZFM_ERR_PROZESS`; `EEA_F50_*`, `EEA_F54_*` | `0x3b`, `0x3f`, `0x41`; `0x190`–`0x193` | not on the form | – | left out (stored state, not a count) | table only |
| Service counter, live copy | `cnt_wart_I45_s16` | XRAM `0xfc84`, 2 | none | – | left out (volatile copy of `0x342`, by the name) | table only |
| Burner starts, burner hours as register pairs (rest / thousands) | – | `50 22` 3196–3199 | none (a second WTC-OB's controller reads them) | – | third-party source only | [wtc-ob-18b-public-repository.md](wtc-ob-18b-public-repository.md); no value published |
| Oil counter as a register pair (thousands / rest) | – | `50 22` 3792–3793 | none | – | third-party source only | as above |
| Time since service as a register | – | `50 22` 700 (`bc 02`) | none on the oil form | – (`BurnerServiceHours` is in `bc1` / `bc2` only) | third-party source only | as above |

**The oil form has a hidden statistics switch.** Its statistics tab carries a button bound to a
handler that activates the statistics; the button is not visible. The gas form has none. Not
used, not traced further.

**No min / max memory in either table.** The only minimum / maximum symbols of both tables are
parameters (limits, ranges) or run-time working values; the form captions with a minimum and a
maximum temperature and their days belong to the solar module's form.

### 4. The service PC pass (2026-12-16, read only)

A read-only walk of the tool on the service PC, both WTC-GB connected, clock of the PC. Pressed:
`Read` on the boiler windows' tab "Statistic" (three times on A, once on B), tabs and menus. Not
pressed: any `Reset`, any button of the developer window, no history tab, no parameter. The
requests were captured with the tool's own bus monitor (Extras, Terminal), which prints the
bytes as sent on the wire (eBUS escaping: `A9 01` is `AA`, `A9 00` is `A9`). The tool is
master `FF`; boiler A answers as `08`, boiler B as `18`.

**Boiler window, tab "Statistic", `Read`.** The counter fields stayed empty on both boilers, as
on every earlier pass of this build; shown were the versions (I44, I45 "11.0e"), the service
figure (I46 −19 752 on A, −19 659 on B) and P70 4 000. On 2026-11-29 I44 showed "1.0". What the
tab reads, the same on both boilers and in this order:

| Request (`50 00`, ID) | Address, size | A (`08`), 21:10–21:13 | B (`18`), 21:14:10 |
|---|---|---|---|
| `e2 06 01 92 96` | `0x196`, 10 | `14 00 01 00 01 00 00 00 00 00` | `0b 00 00 00 03 00 00 00 00 00` |
| `d4 06 01 92 a0` | `0x1a0`, 10 | `00 00 00 00 06 00 00 00 01 00` | `00 00 30 09 06 00 00 00 00 00` |
| `de 06 01 92 aa` | `0x1aa`, 10 | zeros | `00 00 23 00 00 00 00 00 00 00` |
| `c0 06 01 92 b4` | `0x1b4`, 10 | not captured | `00 00 35 01 00 00 00 00 00 00` |
| `ca 06 01 92 be` | `0x1be`, 10 | zeros | `00 00 00 00 01 00 00 00 00 00` |
| `bc 06 01 92 c8` | `0x1c8`, 10 | `11 00 18 00 00 00 00 00 01 00` | `0e 00 13 00 03 00 00 00 00 00` |
| `a6 06 01 92 d2` | `0x1d2`, 10 | `00 00 06 00 01 00 00 00 de 00` | `00 00 05 00 03 00 00 00 e4 00` |
| `a8 06 01 92 dc` | `0x1dc`, 10 | `00 04 00 00 d3 05 00 01 00 00` | `00 03 00 00 08 05 00 01 00 00` |
| `9c 06 01 72 e6 06 00 02 24` | `0x1e6`, 8, and `0x24`, 1 (second item `06 00 02 24`) | `31 57 01 9c 4f e7 e0 02` `28` | `c0 46 01 30 4f 18 23 02` `28` |
| `a5 06 03 12 05` | `0x305`, 2 | `4d 27` | `4c ca` |
| `50 22` `a9 01 00 9a 01` (registers `0x0001`, `0x019a`) | – | `00 00 11 04` | `00 00 11 04` |

The second item of the counters read is one EEPROM byte at `0x24`, `WARTUNGSINTERVALL`: its
answer `28` (40) is the P70 the tab shows (4 000 h), on both boilers. On A, the bytes `de 00 00`
at `0x1da` give 222 mains switch-ons (221 on 2026-11-19).

So the boiler window's tab reads the fault counters from `0x196`, not from `0x192`: `EEA_WRONG_ADR`
and `EEA_FCODE_NOT` are read by the developer window only. The service figure is `0x305`
unchanged on both boilers since 2026-11-16 (A `4d 27` = 19 751, B `4c ca` = 19 658, shown
complemented). On B, opening the tab first sent three other reads (`03 f7 b2 33`, `03 fb b2 3f`,
`07 ab 62 4b 02 44 02 37`, answered with 12, 12 and 9 bytes), before the sequence above; they
were not followed further (not statistics, by their addresses).

**Developer window, boiler B (first time on B).** Route: Development, EEPROM, question "load the
symbol file from the working folder?" answered yes; the window is titled with the symbol file
(`WH11928.syc`), the address `2$13` (master `13`, boiler B) selected in its tab "Funktionen".
(The record of 2026-11-19 names the menu item "Test data": that item opens a different form, the
test-bench data form, with write and erase buttons; it was opened by mistake today and closed at
once without pressing anything.) The tab "Statistik" reads `0x192`–`0x1ed` in ten-byte steps
(`0x1a6` … `0x1e2` captured, then `68 06 01 12 ec`, 2 bytes at `0x1ec`); the earlier steps
(`0x192`, `0x19c`) went by before the capture. Every value shown equals the bytes of the boiler
window's reads above:

| Symbol | B | Bytes | Symbol | B | Bytes |
|---|---|---|---|---|---|
| `EEA_WRONG_ADR` | 0 | (`0x192`) | `EEA_FCODE_NOT` | 0 | (`0x194`) |
| `EEA_FC_57` | 11 | `0x196` `0b 00` | `EEA_FC_53` | 3 | `0x19a` `03 00` |
| `EEA_FC_48` | 2 352 | `0x1a2` `30 09` | `EEA_FC_47` | 6 | `0x1a4` `06 00` |
| `EEA_FC_43` | 35 | `0x1ac` `23 00` | `EEA_FC_36` | 309 | `0x1b6` `35 01` |
| `EEA_FC_30` | 1 | `0x1c2` `01 00` | `EEA_FC_22` | 14 | `0x1c8` `0e 00` |
| `EEA_FC_21` | 19 | `0x1ca` `13 00` | `EEA_FC_18` | 3 | `0x1cc` `03 00` |
| `EEA_FC_12` | 5 | `0x1d4` `05 00` | `EEA_FC_11` | 3 | `0x1d6` `03 00` |
| `EEA_HBRONTAG` | 0 | `0x1d8` `00` | `EEA_NZUENDTAG` | 0 | `0x1d9` `00` |
| `EEA_N_PON` | 228 | `0x1da` `e4 00 00` | `EEA_N_KON` | 3 | `0x1dd` `03 00 00` |
| `EEA_RES_CNT` | 1 288 | `0x1e0` `08 05 00` | `EEA_SHUT_OFF` | 1 | `0x1e3` `01 00 00` |
| `EEA_H_PON` | 83 648 | `0x1e6` `c0 46 01` | `EEA_H_BON` | 20 272 | `0x1e9` `30 4f` |
| `EEA_N_ZUE` | 140 056 | `0x1eb` `18 23 02` | all other `EEA_FC_…` | 0 | |

What this adds: `EEA_WRONG_ADR` and `EEA_FCODE_NOT` are 0 on the second boiler too (only
zero seen, on both); `EEA_N_KON` is still 3 on B (never seen to move); `EEA_N_PON` is 228 on B
(226 earlier), so the mains switch-ons moved by two since; the counters of the day are 0 again.
The fault counters of B are not small: F48 2 352, F36 309, F43 35.

### 5. The graph window (data logger): live channels, not statistics

The tool's graph window (Extras, Datalogger) plots live values of a device against time; the
developer window has a second chart (tab "Logger", fed by the variables chosen in its tab
"Funktionen", any RAM / XRAM symbol, with a min / max button that marks the chart). Neither
stores anything in the automat: they are live reads, so this section lists them for
completeness, not as statistics. The channels of the graph window come from the tool's channel
file (`DL.Ini`), one section per automat form; each variable name was resolved in the symbol
table. "Bus-tied" means the tool's own request for that channel was captured with an answer that
fits ([service-tool-log.md](service-tool-log.md), 2026-11-16, 17:30–17:45, boiler A).

**WTC-GB, section of the hardware-5 automat, 30 channels, table `WH11928`.** All 30 were resolved
and every request the tool sent while plotting is accounted for (14 RAM bytes, 5 XRAM bytes, no
page item). Sizes: 1 byte each.

| Channels (our words) | Symbol, area, address | Our message | Status |
|---|---|---|---|
| flow (NTC), return, flue gas, outside | `TVIST` RAM `0x68`, `TRLIST` `0x62`, `TABGAS` `0x63`, `TAUSSEN` `0x6c` | `Temperatures` | defined, bus-tied |
| load (modulation), ionisation, pump rating | `MODULATIONSGRAD` XRAM `0xf0b2`, `Z_IondmueA` XRAM `0xf0d5`, `PUHZPWM` RAM `0xed` | `Operation` | defined, bus-tied |
| fan set speed, actual speed, fan PWM | `MODI_NGSOLL` XRAM `0xf0de`, `NGIST` RAM `0x77`, `YPWM` RAM `0x7e` | `FanOperation` | defined, bus-tied |
| supply / modulation setpoint | `TVSOLL` RAM `0x6e` | – | left out (holds the manager's modulation demand in cascade, discoveries 2026-11-17), bus-tied |
| hot-water actual, de-couple (B11) | `TWWIST` RAM `0x6a`, `TWEICHEIST` XRAM `0xf07c` | – (the registers `DHWTemp`, `HydraulicSeparatorTemp` are defined) | memory copy not defined, bus-tied (both −40: no sensor) |
| hot-water setpoint | `TWWSOLL_HS` RAM `0x6f` | – | located, not defined |
| 0–10 V input N1 | `Ain_0_10V` XRAM `0xf077`, mask `0x7f` | – | located, not defined |
| flow at the safety limiter (eSTB, i30) | `T_ESTB2` RAM `0x5e` | – | located, not defined, bus-tied ([boiler-firing-values.md](boiler-firing-values.md)) |
| fault code shown as lockout | `F_CODE` RAM `0x65` | – | located, not defined, bus-tied (0) |
| six inputs: gas pressure switch, air pressure switch, siphon, water pressure switch, H1, H2 | bits `0x38`–`0x3d` = RAM `0x27` bits 0–5 | – | located, not defined; bit numbers from the bit-addressable layout, not confirmed against a state |
| seven outputs: MFA1, MFA2, VA, ignition, valve 1, valve 2, pump | bits `0x59`–`0x5f` = RAM `0x2b` bits 1–7 | – | as above |

**WTC-OB, section of the oil form, 39 channels, table `WH04370`.** All 39 names resolve, all in
XRAM (pages `0xe1`–`0xe4` and `0xfd`, so each read needs a `06 <page>` item,
[wtc-ob-xram-reads.md](wtc-ob-xram-reads.md)). Never seen plotting on a bus: no channel is
bus-tied.

| Channels (our words) | Symbol, XRAM address, size | Our message | Status |
|---|---|---|---|
| flow (eSTB, i30), flue gas, return, combustion air, system pressure, combustion-chamber pressure | `USER_B_K1_USER_C_st.K1_…` `0xe316`, `0xe317`, `0xe318`, `0xe319`, `0xe31b`, `0xe31c`, 1 each | `SensorValues` | defined |
| water-pocket temperature | `…K1_t_wt_s8` `0xe31a`, 1 | `SensorValues.ign1` (ignored) | defined as an ignored byte; read −40 on the tested boiler |
| pump set rating (i22) | `WBV_DA_st.hydrsoll_s8` `0xe245`, 1 | `PumpLoad` | defined |
| flame, air pressure switch, condensate-pump alarm, oil-temperature release, solenoid valves 1 and 2 | `…K1_status1_un8` `0xe31d`, 1, masks `0x20`, `0x10`, `0x40`, `0x08`, `0x01`, `0x02` | – (flame and valves come from the `Status` broadcast) | located, not defined |
| fan, ignition, nozzle heater, oil pump, anti-siphon valve | `…K1_status2_un8` `0xe31e`, 1, masks `0x80`, `0x10`, `0x40`, `0x20`, `0x02` | – | located, not defined |
| fan actual speed | `…K1_ng_ist_u16` `0xe312`, 2, gain 1/60 | – | located, not defined |
| VA, internal heating pump, MFA1, MFA2 | `WBV_DA_st.ab_un8` `0xe246`, 1, masks `0x20`, `0x01`, `0x10`, `0x08` | – (`PumpStatus` register for the pump) | located, not defined |
| diverter valve | `WBV_NFS_st.hy_man_state_uvw_u8` `0xe454`, 1, mask `0x01` | – (`Status.DiverterHeating` / `DiverterDHW`) | located, not defined |
| inputs H1, H2 | `DE_NFS_PA_st.eb_0_u8` `0xe1fe`, 1, mask `0x01` (H2: no mask in the file) | – (`Status.HeatingRelease`) | located, not defined |
| effective flow setpoint, hot-water setpoint | `WBV_NFS_st.tvl_soll_eff_s16` `0xe462`, `…en_man_WW_tsoll_s16` `0xe416`, 2 each, × 0.1 | – (`HeatDemandTemp` register) | located, not defined |
| outside (B1), hot water (B3), buffers B10, B11, outlet B12 | `DE_NFS_PA_st.t_b1_ist_s8` `0xe20e`, `t_b3` `0xe216`, `t_b10` `0xe21e`, `t_b11` `0xe226`, `t_b12` `0xe22e`, 1 each | – (`OutsideTemp`, `DHWTemp` registers) | located, not defined |
| outside weighted, outside averaged | `wbv_nfs_st.t_af_gewi_s16` `0xe468` (× 0.1), `t_af_ged_s16` `0xe464` (× 0.001), 2 each | – (`OutsideWeightedTemp` register) | located, not defined |
| load, kW (i11) | `I11_Laststellung_kW_u8` `0xfdba`, 1, × 0.5 | – (`Load` register) | located, not defined |
| 4–20 mA input | `WBV_NFS_st.i_4_20mA_ist_u8` `0xe3c2`, 1 | – | located, not defined |
| fault code | `FCODE_u8` `0xfdad`, 1 | – (`ErrorStatus` register) | located, not defined |

The two status bytes `0xe31d` / `0xe31e` follow the `SensorValues` block directly
(`0xe316`–`0xe31c`), and the fan speed precedes it (`0xe312`–`0xe313`).

**Live, 2026-12-16 (21:18–21:27, both burners off).** Extras, Datalogger, channel selection
(the toolbar's selection button: device list, then a checklist of the device's channels).
Ticked for boiler B: actual speed, the six inputs, the seven outputs, lockout, flow at the
safety limiter and load; the selection also held A's seven outputs, lockout, flow at the safety
limiter and load from an earlier session. Then Start. The plot sends one grouped `50 00` request
per boiler per sample, several one-byte RAM items in one ID, plus a separate XRAM read:

| Boiler | Request (wire bytes after `50 00`) | Items | Answer, idle |
|---|---|---|---|
| B (`18`) | `0b 33 01 27 01 2b 01 5e 01 65 01 77` | RAM `0x27`, `0x2b`, `0x5e`, `0x65`, `0x77` | `ad 80 48 00 00` |
| B (`18`) | `03 56 03 b2` | XRAM `0xf0b2` sent as `b2` (load, `MODULATIONSGRAD`) | `00` |
| A (`08`) | `07 a1 01 2b 01 5e 01 65` | RAM `0x2b`, `0x5e`, `0x65` | `80 49 00` |
| A (`08`) | `03 56 03 b2` | as for B | `00` |

The item code `01` is one byte of RAM, `03` one byte of XRAM (the high byte of the address is
not sent: the tool reads `0xf0b2` as `b2`); the request carries only the items of the ticked
channels (A had no input channel ticked, so no `0x27` for A). `0x5e` = 72 °C on B and 73 °C on A
is the flow at the safety limiter (the traces at 72 / 73 on the graph; the system manager gave
69–70 °C for the flows at the same time); `0x65` = 0 is the lockout code; `0x77` = 0 the fan
speed.

What the idle bytes say about the bits, **under the bit order of section 5's table (from the
bit-addressable layout)**: `0x27` = `ad` = bits 0, 2, 3, 5 set, i.e. gas pressure switch,
siphon, water pressure switch and H2 closed, air pressure switch and H1 open, which is what an
idle boiler with gas and water pressure shows (the air switch closes only with the fan
running). `0x2b` = `80` on both boilers = bit 7 only, the pump, with MFA1, MFA2, VA, ignition
and both valves off. Fitting, but not a proof: a burner start would move the air switch, the
ignition and the valves one after the other and pin each bit. **No burner start happened while
the plot ran** (the cascade kept both boilers off, flows 69–70 °C against a demand of 72–74 °C),
and the session lost the screen before one did. The traces of the graph were not matched to
the bytes one by one (the on / off channels are drawn as small offsets near the bottom of the
temperature axis and overlap). The WTC-OB channels can only be tied on an oil automat.

**Later the same night (tool clock 21:59 to 00:27, unattended).** A's input channels and
actual speed were added to the selection; A's request then became the same as B's,
`0b 33 01 27 01 2b 01 5e 01 65 01 77`, answered `ad 80 48 00 00` idle at 21:59. Two burner runs
of boiler A came while the Mac's screen was locked, so no bytes were captured while A fired:

- about 21:45–21:54 (before the restart, seen only on the traces): MFA1, MFA2 and one more output
  on at the start, a short ignition blip, then both valves open; at the stop the valves close
  first, then MFA1, then MFA2 and the other output about a minute later; VA never moved; load
  0 → about 25 % with peaks near 40 %. The other output's colour is the legend's for the pump of
  A, yet the pump bit (`0x2b` bit 7, assumed order) is already set while idle: this conflict
  stays open until bytes are taken during a run.
- ending about 00:24:45: load held at 25 %, rose to about 38 % at 00:24:20, then fell to 0;
  the system manager had shown boiler A in pre-purge at 41 % shortly before.

After the second run, at 00:26, the idle answers were A `ad 80 32 00 00` and B `ad 80 30 00 00`:
`0x27` and `0x2b` unchanged, `0x5e` = 50 °C on A and 48 °C on B, matching the two safety-limiter
flow traces at that time (50 and 48). This ties `0x5e` to the flow at the safety limiter a
second time, at another temperature. The plot was stopped at 00:27; it keeps only the last
interval on screen, and a restart clears it.

**Bytes during a run of boiler A, 2026-12-17 (tool clock 00:31–00:34, screen unlocked).** The
plot was restarted at 00:31:28 while A fired at 25 % load (the stopped plot had shown that run
start at about 00:19:55: load and speed up, then a dip, then 40 % and settling at 25 %). The
Terminal showed the grouped request to A, answered `<0x27> <0x2b> <0x5e> <0x65> <0x77>`, and
the load read `03 56 03 b2`; B stayed idle throughout (`ad 80 2e`–`31 00 00`):

| Tool clock | `0x27` | `0x2b` | `0x5e` (°C) | `0x77` (speed) | load (`0xf0b2`) | Phase |
|---|---|---|---|---|---|---|
| 00:31:32–00:32:11 | `dd` | `fd` | 56 | `17` (23) | `19` (25 %) | firing, steady |
| 00:32:27 | `9f` | `f0` | 54 | `23` (35) | `26` (38 %) | stop: first step |
| 00:32:29 | `9f` | `f0` | 54 | `24` | `27` | |
| 00:32:32 | `1f` | `f0` | 53 | `20` | – | |
| 00:32:34 | `0f` | `e0` | 53 | `1c` | `1c` | |
| 00:32:37 | `2d` | `e0` | 52 | `16` | `17` | |
| 00:32:42–00:32:53 | `2d` → `ad` | `e0` | 52 | `0e` → `00` | `17` | fan running down |
| 00:33:09–00:33:11 | `ad` | `e0` | 50 | `00` | `00` | |
| 00:33:38 on | `ad` | `80` | 50 | `00` | `00` | idle |

What this settles and what it does not:

- `0x77` follows the fan: it climbs at the stop (post-purge at a higher speed, as the plot's
  speed trace did at 00:24) and falls to 0; `0x5e` falls with the flow at the safety limiter.
- `0x2b`: while firing, every bit but bit 1 is set; at the stop bits 0, 2 and 3 clear together,
  then bit 4 about 7 s later, then bits 5 and 6 about a minute later; bit 7 never changes. This
  is the order the traces showed at 21:45 (valves first, then MFA1, then MFA2 and one more output
  a minute later). **The assumed order (bits 1–7 = MFA1, MFA2, VA, ignition, valve 1, valve 2,
  pump) does not fit**: under it MFA1 (bit 1) would be off while firing and the two valves
  (bits 5, 6) would close last. A reading that fits the bytes and the traces: bit 1 = ignition
  (off once the flame is established), bits 0, 2, 3 = the valve group, bit 4 = MFA1, bits 5 and
  6 = MFA2 and the output drawn as A's pump, bit 7 = an output never switched here (VA's trace
  never moved). Not confirmed: the start was not captured in bytes, and the traces' colours
  overlap.
- `0x27` (`dd` = bits 0, 2, 3, 4, 6, 7 while firing; `ad` = bits 0, 2, 3, 5, 7 idle): bit 6
  clears and bit 1 sets at the first step of the stop (00:32:27), bit 7 clears at 00:32:32,
  bit 4 clears and bit 1 is still set at 00:32:34, bit 1 clears and bit 5 sets at 00:32:37,
  bit 7 sets again before 00:32:53. Bit 1 is set only while the fan runs at its post-purge speed
  (an air pressure switch, as assumed); bit 4 is set only while A fires (a heat request, H1
  under the assumed order) and bit 5 (H2) does the reverse. Bits 6 and 7 lie outside the
  assumed inputs (bits 0–5). Bits 0, 2, 3 stay set. A burner start in bytes is needed.

**A start of boiler A in bytes, 2026-12-17 (tool clock 00:36:48–00:37:33).** The next cycle
came by itself a few minutes later and was captured the same way (B idle throughout):

| Tool clock | `0x27` | `0x2b` | `0x5e` (°C) | `0x77` (speed) | load | Step |
|---|---|---|---|---|---|---|
| 00:36:48 | `0d` | `f0` | 51 | `18` | – | first sample of the cycle |
| 00:36:51 | `1d` | `f0` | 50 | `18` | `17` | |
| 00:36:56 | `1d` | `f0` | 49 | `0c` | `17` | |
| 00:36:59 | `1d` | `f0` | 47 | `06` | – | |
| 00:37:02 | `1d` | `f0` | 43 | `10` | `1d` | fan speeding up |
| 00:37:08 | `9f` | `f0` | 41 | `26` | `29` | pre-purge speed |
| 00:37:11–00:37:14 | `1f` | `f0` | 41–42 | `27` | `2b` / `29` | |
| 00:37:17 | `9f` | `f0` | 42 | `24` | `27` | |
| 00:37:20 | `df` | `ff` | 43 | `24` | `27` | ignition |
| 00:37:23 | `df` | `fd` | 44 | `24` | – | |
| 00:37:33 | `df` | `fd` | 48 | `22` | `23` | firing |

Start and stop together (`0x2b` = outputs, `0x27` = inputs):

- `0x2b` bit 1 is set at one sample only, 00:37:20, and clears by 00:37:23: **the ignition**.
  Bits 0, 2, 3 set at that same sample and clear together at the first step of the stop: **the
  valve outputs** (three bits for valve 1, valve 2 and one more; which is which is not
  separable here, they move together). Bit 4 is set from the first sample of the cycle and
  clears at the end of the post-purge; bits 5 and 6 are set from the first sample and clear
  about a minute after the post-purge. Bit 7 never moved in either capture. Against the
  traces of 21:45 (MFA1 and MFA2 on at the start, MFA1 off before MFA2 at the stop): bit 4 is
  MFA1, bits 5 and 6 are MFA2 and the output drawn as A's pump. The assumed order (bits 1–7 =
  MFA1, MFA2, VA, ignition, valve 1, valve 2, pump) is wrong for `0x2b`; the ignition bit and
  the valve group are settled, the names of bits 5–7 are not.
- `0x27` bit 1 is set when the fan reaches its pre-purge speed (00:37:08, 38 → 39) and stays
  set through ignition and the first seconds of the flame at that speed; it is clear at the
  steady low speed (`17`, 00:31) and set again during the post-purge: **the air pressure
  switch**, as assumed. Bit 6 sets at the ignition sample and clears at the first step of the
  stop: **the flame** (outside the assumed inputs). Bit 4 sets at the start of the cycle and
  clears at the end of the post-purge, bit 5 does the reverse: the heat request pair (H1 / H2
  under the assumed order). Bit 7 toggles during the pre-purge (`9f` / `1f`) and its meaning
  stays open. Bits 0, 2, 3 never moved (gas pressure switch, siphon, water pressure switch
  under the assumed order: closed on a running boiler, as expected, but not proven by a change).

### 6. The definitions `Inputs` and `Outputs` (3.2.1 draft)

From section 5, the two bytes are defined for `bc1` and `bc2` (fork branch `defs-gb-io-bits`),
read only, one message per byte, every bit a single-bit field.

**Request.** The tool's grouped request (`33 01 27 01 2b 01 5e 01 65 01 77`) has an 11-byte ID;
a stock ebusd refuses IDs longer than 7 bytes ([ebus-protocol.md](../docs/ebus-protocol.md)), so
it cannot be copied. Each message uses instead a one-item request already sent on the bus:

| Message | ID | Sent before |
|---|---|---|
| `Inputs` | `7b 01 27` (RAM `0x27`) | by the tool to boiler B, 2026-11-16, answer `ad` ([service-tool-log.md](service-tool-log.md), 17:30) |
| `Outputs` | `77 01 2b` (RAM `0x2b`) | by ebusd (`hex`) to boiler B, 2026-11-22, answers `02 00 f0` / `02 00 fd` ([boiler-firing-values.md](boiler-firing-values.md)) |

The CRC byte of each ID was recomputed with the routine of `scripts/register-survey.py`, which
gives `a1` and `33` for the tool's two grouped IDs above. `0x77` is already
`FanOperation.FanSpeedActual`; `0x5e` (flow at the safety limiter, `02 01 5e`, read by ebusd on
2026-11-22) and `0x65` (lockout code, only 0 seen) are left out: only the bits were asked for.

**Names.** Named only what the start and the stop of section 5 settle: `Inputs.AirPressureSwitch`
(bit 1), `Flame` (bit 6); `Outputs.GasValvesBit0` / `Bit2` / `Bit3` (the valve group, not
separated), `Ignition` (bit 1), `MFA1` (bit 4). Neutral names, not shown by the metadata:
`Inputs.Ukn0`, `Ukn2`, `Ukn3` (never moved); `Ukn4` and `Ukn5`, the pair section 5 calls the
heat request: a closer look at the bytes does not support that name. Bit 4 sets one reading after
MFA1 at the start (`0x2b` `f0` with `0x27` `0d` at 00:36:48, then `1d` at 00:36:51) and clears
in the same reading as MFA1 at the stop (`0x27` `0f` with `0x2b` `e0` at 00:32:34); bit 5 is not
its plain complement, both are clear for one reading at each change (`0f` at 00:32:34, `0d` at
00:36:48). The pattern fits a feedback of something MFA1 drives as well as a demand, so the pair
stays unnamed. `Ukn7` is clear around the start (00:36:48–00:37:02) and the stop (00:32:32–00:32:42)
and toggles in the pre-purge; `Outputs.Ukn5`,
`Ukn6` (on to about a minute after the post-purge, MFA2 and the output drawn as A's pump by the
trace colours, not separated) and `Ukn7` (never moved on 2026-12-17; `0x00` in deep idle and
`0x80` in standby on boiler B on 2026-11-22, so bit 7 does move). The names of the tool's
bit table (gas pressure switch, siphon, water pressure switch, H1, H2, VA, pump) are not used:
its order failed on `0x2b`.

**Answers for the fixtures.** The tool's Terminal prints the data bytes of an answer, not the
status byte that follows the length byte; ebusd receives that status byte, `00` in every
`50 00` answer captured through ebusd whose data are not all zero (`02 00 fd`, `02 00 3f` in
[boiler-firing-values.md](boiler-firing-values.md)). The answers below are therefore composed:
`00`, then the byte of `0x27` or `0x2b` of the grouped answers to boiler A of 2026-12-17
(sections 5, tool clock), each the same memory byte the one-item request returns. None was
captured as a one-item telegram on that day:

```
request    answer (status, byte)   step (boiler A, 2026-12-17)
7b 01 27   00 dd                   firing, 00:31:32
7b 01 27   00 9f                   pre-purge, 00:37:08
7b 01 27   00 df                   ignition, 00:37:20
7b 01 27   00 ad                   idle, 00:33:38
77 01 2b   00 fd                   firing, 00:31:32
77 01 2b   00 f0                   pre-purge, 00:37:08
77 01 2b   00 ff                   ignition, 00:37:20
77 01 2b   00 e0                   stop, valves and MFA1 off, 00:32:34
77 01 2b   00 80                   idle, 00:33:38
```

One answer is a single telegram as captured: `77 01 2b` → `02 00 fd` (boiler B firing,
2026-11-22, [boiler-firing-values.md](boiler-firing-values.md)).

## Equipment

- Here: two WTC-GB automats, scan `W`, software `1104`, hardware `0501` (table `WH11928`), with a
  system manager; earlier passes of the vendor diagnosis program 5.5.19 (second build) on a
  service PC with the vendor's bus interface.
- Third party: one WTC-OB 35-B, automat scan `W`, software `0520`, hardware `5103`, no system
  manager (reads of 2026-12-14); a second WTC-OB 18-B from a public repository (register list
  only).
- Vendor diagnosis program 5.5.19, its symbol tables `WH11928` and `WH04370` and its forms;
  static reading, nothing run.

## Date

2026-12-16 and 2026-12-17 (start, run and stop of boiler A; definitions of section 6).

## Candidates (read-only), ranked

1. **WTC-OB, the four counters `0x336`–`0x33d`** (shut-offs 1 and 2, warm starts, cold starts),
   one 8-byte `50 00` read, the same form as `OperatingStatistics1` / `2` (ID
   `d2 06 03 72 36`, check byte from the routine of `scripts/register-survey.py`, which gives
   `26` and `52` for the IDs of `Counters` and `OperatingStatistics1`). They are not on the tool's form and have
   no panel value, so a value of the table alone is not enough. Needs: one third-party read, and
   a second one later (or after a mains interruption) showing which of them moved. The warm /
   cold start pair would also suggest what the gas automat's `EEA_N_KON` counts.
2. **WTC-OB, the other fault and warning counters `0x352`–`0x3c9`**, in 10-byte items like the
   gas automat's `FaultCounters1`–`7` (eleven or twelve messages). The row binding of the form and
   the two blocks already read support the layout. Needs: one third-party read of the block, with
   at least one non-zero counter other than W12 that the panel's fault memory explains (W22 after
   a flame loss would also separate i48 from the W22 counter).
3. **WTC-GB, `EEA_WRONG_ADR` and `EEA_FCODE_NOT`** (`0x192`, 4 bytes, ID `2a 06 01 32 92`):
   the developer window showed both equal to the bytes on boiler A (2026-11-19); on boiler B it
   showed 0 for both (2026-12-16), but the `0x192` request went by before the capture, so B's
   value is the screen's, not tied to bytes. Only the developer window reads them (section 4).
   A definition would meet rule 3 with value 0 only and a meaning that rests on the names.
   Needs: a read through ebusd on both; a non-zero value before the names can be trusted.
4. **WTC-GB, burner hours at the last service** (`0x305`, 2 bytes, high byte first, stored
   complemented): it reproduces the tool's "I46" and the register's service hours. Low value:
   `BurnerServiceHours` already gives the hours since service. Needs: a read after a service, when
   the reference should change.
5. **WTC-OB, the counter registers 3196–3199 and 3792–3793 and register 700**: a second path to
   the EEPROM counters already defined. Needs: one third-party raw read of each next to
   `OperatingStatistics1` / `2`. Done 2026-12-22 (software 05.10, each against the panel):
   defined in 4.1.0 as alternate paths at the level `service`
   ([wtc-ob-18b-owner-reads.md](wtc-ob-18b-owner-reads.md), proposal 4).
6. **WTC-OB, the system statistic `0x18`–`0x2f`**: the layout of the entries is not established
   (other symbols in the same range) and nothing tells what an entry holds. Needs: a third-party
   read of the 23 bytes `0x18`–`0x2e` and the vendor's description; not worth a definition before.
7. **WTC-OB, the status bytes `0xe31d`–`0xe31e`** (graph channels: flame, valves, fan,
   ignition, nozzle heater, oil pump, alarms; section 5), one 2-byte XRAM read with the page item
   `06 e3`: live values, not statistics, but the bits the `Status` broadcast does not carry
   (ignition, fan, nozzle heater). Needs: a third-party read with the burner running, the panel or
   the broadcast at the same moment.
8. **WTC-GB, the bits of RAM `0x27` / `0x2b`** (graph channels for inputs and outputs, section 5):
   the graph window's requests are now tied (one grouped `50 00` request of one-byte RAM items),
   `0x5e` is tied to the flow at the safety limiter and `0x77` follows the fan. A start, a run
   and a stop of boiler A were captured in bytes (2026-12-17): settled are the ignition
   (`0x2b` bit 1), the valve group (`0x2b` bits 0, 2, 3), MFA1 (`0x2b` bit 4), the air pressure
   switch (`0x27` bit 1), the flame (`0x27` bit 6) and the heat request pair (`0x27` bits 4, 5);
   the assumed order of `0x2b` is wrong. Open: the names of `0x2b` bits 5–7 and `0x27` bit 7,
   and which valve bit is which. Defined (3.2.1 draft) as `Inputs` and `Outputs`, section 6.
9. **WTC-GB, a name for `EventCounters.Ukn6` (`EEA_N_KON`)**: not a new message, a rename. Needs
   the value to change once, with what happened (a mains interruption, a reset, a cold start).

Not candidates: the counters of the day of the WTC-GB (defined; only 0 seen, so their meaning
stays the symbols' until one moves), the run-time RAM / XRAM counters, the stored lockout codes
and the flags.

## Not verified

- **What was read for this record** is in sections 4 and 5 only (2026-12-16, the tool's
  requests and answers on the service PC); the rest rests on earlier records and the tables.
- **The graph's bit numbers**: one start and one stop of boiler A, in bytes; bits that move
  together (the valve group, `0x2b` bits 5 and 6) are not separated, and the names given to
  `0x2b` bits 4–6 rest on the trace colours of an earlier run.
- The oil addresses are those of `WH04370` (software 04.xx); 05.20 is confirmed only for
  `0x33e`–`0x357`, `0x372`–`0x375`, the history pointer and entry 5.
- The meaning of every counter that has no panel value comes from its symbol name (our
  translation): `EEA_WRONG_ADR`, `EEA_FCODE_NOT`, `EEA_N_KON`, the counters of the day, the oil
  shut-off and start counters, the counters not on the oil form.
- Which block each reset of the tool clears (inferred from the length constants, not traced).
- The size of `EEA_SYS_RES_CNT` and the layout of the oil system statistic.
- **No counter per burner stage** (hours or starts of stage 1 / 2 of the two-stage oil burner):
  none in either table, by a search of the EEPROM, RAM and XRAM symbol names; no field of the
  tool's forms either. Name-based only.
- **No window or tab named "Betriebsdaten"** (operating data) in any of the tool's forms; the
  statistics are the tabs "Statistik" listed above. Searched in the forms' resources.
