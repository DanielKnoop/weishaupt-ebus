# Vendor service tool on the simulated bus — first session (2026-12-18)

## What

The vendor's service tool (WCM-Diagnose 5.5.19, the build with the Development menu) connected
to `scripts/toolsim.py` ([doc](../docs/vendor-tool-simulator.md)) and was used on the simulated
installation of the profile `two-wtc-gb-manager-two-em`. Nothing in this session touched a real
bus: the tool ran on a second Windows PC without an eBUS adapter, and the simulator opens no
serial port. Nothing was written to a device. The operator's report and the simulator's log are
summarised here; screens are named as the operator named them.

## How it was established

- **Link.** Connection type "Mobile" (TCP), PC address `$FF`, at the owner's access level (the
  type is offered only above level 3). The handshake was as read from the code: two version
  requests (`0d 00 00 01 00 fa 01 99 …` and `… 01 9a …`), about 2 s apart, unanswered; then the
  switch to transparent mode (`0d 00 00 20 00 fa 00 05 13 ea …`), answered by the simulator's
  reply, which the tool accepted. The tool's dialog then showed an adapter version and "Power
  supply active". The link stayed up for the whole session.
- **Bus scan.** `07 04` to a fixed list of addresses, in this order: `f6 08 18 38 78 f8 84 35 f5
  1c 3c 7c fc 24 15`, each absent address tried four times. The addresses of the system manager's
  own circuit and of the modules (`50`, `51`, `52`) are not in the list. The tool listed seven
  participants (the PC and the six that answered).
- **Boiler window, parameters.** `50 00` EEPROM reads of boiler `08` (then `18`): 12 bytes at
  `0x1b`, `0x27`, `0x33`, `0x3f`, then one grouped request (`0x4b`+7, `0x44`, `0x37`). The P and A
  parameters were shown (P30, P31, P35, P70 among them).
- **Boiler window, statistics.** Read: `50 00` of `0x196`–`0x1e5` in blocks of 10, `0x1e6`+8
  with `0x24`, `0x305`+2, and `50 22` of registers `0x0001` and `0x019a`. Shown: the two software
  versions, P70 and the service figure. The counter fields (I42, I43, mains switch-ons, the fault
  counters) stayed empty although their bytes were answered from the recorded state; they stayed
  empty with the real bus too ([automat-statistics-inventory.md](automat-statistics-inventory.md),
  section 2): a behaviour of this build, not of the simulator.
- **Boiler window, error history.** EEPROM `0x200`–`0x231`: six faults with their snapshots,
  shown in full.
- **Boiler window, Manufacturer tab.** Read: `50 00` items `0x0e`+11 with `0x2d`, then `0x25` and
  `0x2e`. The tool answered "CRC-Error!" each time and left the fields empty. Cause: the tool's
  check byte of the EEPROM block `0x02`–`0x17`, stored at `0x18`
  ([vendor-software-analysis.md](vendor-software-analysis.md), "EEPROM check bytes"); the
  simulator answered `00` there. Fixed after the session: the simulator computes a check byte it
  does not hold. Not re-tested yet.
- **Boiler window, process values; system manager, heat control.** No telegram on the bus while
  these were open (the tool's Terminal showed only SYN): the tool does not ask for them, it reads
  the installation's cyclic telegrams. The simulator sent none. Fixed after the session: with
  `--tree` it sends the recorded passive telegrams (boilers' status and load, the manager's
  status and demands, the room units' demands, the modules' `50 14`). Not re-tested yet.
- **Room units.** `09 02` polling every 6 s: `35` registers 1, 274, 18, 4, 3, 2, 2586, 17, 13;
  `f5` the same without 3; with `f5`, `52` registers 12, 2601, 82, 645, 86, 87. Live values shown
  on both room unit windows, the mixer included. Registers the state does not hold were answered
  `0x8000`.
- **Terminal and Datalogger** opened; the Terminal showed the SYN stream.
- **A tool bug.** Opening a boiler window shows an access violation of the program (a write near
  address 0), each time, on both boilers; the window opens after it. The owner sees the same with
  the real interface.

## Second session, same day: re-test

The owner's Claude session on the second PC drove the tool, screen by screen, against the
simulator with the fixes, in two stages.

- **Without cyclic telegrams** (`--no-cyclic`). Bus scan, parameters, Statistic, room units: no
  error. The Manufacturer tab no longer shows "CRC-Error!": first the tool now reads `0x02`+12
  itself, then `0x0e`+11 with `0x2d`, and accepts the check byte the simulator computes (`ff`
  over the zeros it answers for `0x02`–`0x17`, which no capture holds). Its fields S0–S64 stay
  empty: the block's content is not in any record, so this tab cannot be checked further here.
- **With the 13 cyclic telegrams**, each sent only after a SYN when the tool is quiet. Bus scan
  (7 participants) and active reads without "Error during data transfer"; the cyclic telegrams
  went out between the tool's transactions, never inside one. The boiler's "Process values WTC"
  tab stayed empty, without a request, as on the real bus
  ([service-tool-pass-2026-11-29.md](service-tool-pass-2026-11-29.md)). The system manager's
  "System heat control" (KA-WST, `f6`) filled from the room units' `05 07` alone: heating demand
  5 / 7 / 25 °C, heating release on circuit 3, hot-water release on the three, system setpoint
  36: the bytes of the fixtures of 2026-11-18 that the simulator replays. Its one request,
  register 3 of `f6`, was answered `0x8000` first; with the recorded `50 00` (80) the hot-water
  setpoint showed 8.
- **Answers added from records** (`bench/toolsim-readings.toml`): register 1 of both boilers
  (`00 00`), EEPROM `0x305` of both boilers, register 3 of `f6`. No ebusd message defines them,
  so they are not fixtures.
- **Statistic counters.** Read in the tool's code
  ([vendor-software-analysis.md](vendor-software-analysis.md), "The boiler window's Statistic
  tab"): no access level, version, check or flag decides it, and every read it needs is sent and
  answered. The fields are lost inside the program. Owner's decision: a behaviour of this build of the
  tool, like the boiler process values; no further work on the tab.

## Batch 5, same day: every window, read only

On the owner's request, the owner's Claude session on the second PC opened every window of the
installation the tool finds (boilers `08` and `18`, system manager `15`, system heat control
`f6`, room units `35` and `f5`), every tab, pressed Read where there is one, and closed each
window; step markers throughout (18:35–19:07). No Write, no "Sim FS". 34 steps ran; the tabs the
owner's session did not reach (Io-Parameter, the manager's second Engineer tab, the room units'
Engineer DHW, DHW and Circulation tabs, the History tabs of `15` and `35`) are not in it.

- **Writes.** One kind only: the History tab of `f5` wrote the selector, register 2970, ten times
  (`ff f5 09 03 04 9a 0b <n> 00`, n = 0…9), each followed by the reads of 2971–2979. Read in the
  code, every History Read of the tool (room unit, system manager, WRSol) and the WRSol's daily
  and monthly yield Reads (registers 1640 and 1620) start with such a write. The simulator's 2970
  was set back to its value before the batch.
- **Boiler windows** (`50 00`, `50 22`): the End user and Heating engineer tabs sent nothing of
  their own (the window reads its EEPROM when it opens); Manufacturer, Statistic and Error history
  read as in the first session. Not on record: the EEPROM block `0x02`–`0x17` (Manufacturer)
  and RAM bytes `0x21`, `0x25`, `0x65`, `0x6a`, on both boilers.
- **System manager** (`09 02`): Process values, Engineer, Engineer DHW, DHW, Circulation and
  Configuration read 100 registers; 64 of them on no record, most the hot-water and circulation
  programmes (5904–6002, 6672–6770).
- **System heat control** (`f6`): one register read (3), on record; the rest from the cyclic
  telegrams.
- **Room units**: every tab read registers of its own unit and of the module or circuit behind it
  (`75`, `51`, `52`): the Heating 1–3 programmes all on record; the User, Engineer and
  Configuration tabs ask for registers no record holds.

Asked by the tool and on no record (`scripts/toolsim_report.py --coverage`; register names
where a release defines them):

- `08`: 26 memory bytes: 1:0021, 1:0025, 1:0065, 1:006a, 2:0002-0017
- `15`: 64 registers: 118, 120, 274, 309, 320 (ka/DHWSwitchDiff), 385, 425, 426, 671 (ka/RegulationP), 2600, 2702, 5105, 5106, 5904, 5905, 5906, 5920, 5921, 5922, 5936, 5937, 5938, 5952, 5953, 5954, 5968, 5969, 5970, 5984, 5985, 5986, 6000, 6001, 6002, 6672, 6673, 6674, 6688, 6689, 6690, 6704, 6705, 6706, 6720, 6721, 6722, 6736, 6737, 6738, 6752, 6753, 6754, 6768, 6769, 6770, 64932, 64962, 65005, 65006, 65007, 65008, 65009, 65010, 65011
- `18`: 26 memory bytes: 1:0021, 1:0025, 1:0065, 1:006a, 2:0002-0017
- `35`: 19 registers: 1, 3, 13, 16, 82, 86, 87, 129, 271, 277, 297, 298, 645, 857, 1710, 2418, 2588, 2601, 65019
- `52`: 7 registers: 12, 86, 87, 645, 857, 1710, 65019
- `75`: 22 registers: 15, 282, 297, 298, 303, 304, 443, 444, 1556, 2204, 2205, 2206, 2207, 2208, 2209, 2210, 2560, 2578, 2588, 2651, 3103, 3105
- `f5`: 14 registers: 1, 13, 16, 129, 271, 277, 296, 297, 298, 306, 315, 1711, 2417, 2588

These are reads for the owner's ebusd (read only) or the next raw probe, not definitions: the
tool asking for a register proves the tool's screen, not what the device answers.

## The bench profiles, same evening: one read-only batch each

The simulator played the installations of `bench/profiles/` one at a time, with
`--unknown nan --unknown-mem silent`: a register no record holds answered "no value", a memory
request with a byte no record holds not answered. Each batch was approved by the owner in the
second PC's chat; no Write. The tool's scan list also takes `75` (it was missed in the first
session's list).

**WTC-OB 35-B alone** (`wtc-ob-alone`, identification `50 57 23 20 20 20 05 20 51 03`). The tool
lists it as "WCM-CPU#A OB 32". Opening its window: "Es fehlt die Gerätedatei. Keine Kommunikation
möglich!", then an access violation; the window opens in German with six tabs (no Manufacturer)
and **sends nothing**: no request reached the bus in any tab, the Ident Para Read of the Anlage tab
gave a second access violation. The tool's install has no device file for this automat: the
vendor tool cannot read a WTC-OB 05.20 at all, recorded bytes or not.

**WTC 25-A 03.15 with WRSol 2.0** (`wtc25a-0315-wrsol`). Scan: `08` as "WCM-CPU#1 WTC 15", `f6`,
`35` as FS 196.33, and the WRSol at `15` as a raw identification ("??10??"): its manufacturer
byte is `10`, not `50`, and the tool will not open it ("The selected bus device is not
available!"). `75` answered with the same identification as `35` and showed as no window of its
own. The boiler window ("IAP 3.1f", seven tabs) polled 12 RAM bytes and showed "Error during data
transfer" on End user, Heating engineer and Manufacturer; Statistic, Error history and
Io-Parameter stayed empty. The room unit window (ten tabs) asked 147 registers, none on record.
System heat control (`f6`) polled 10 XRAM bytes, none on record.

**WTC 32 04.24 with WCM-FS and WCM-EM** (`wtc32-0424-two-fs-em`). Scan: `08` as
"WCM-CPU#1 WTC 60", `f6`, `35` as FS 196.31; `51` is not in the scan. The tool names a WTC by a
byte of its identification (`3c` = 60, `0f` = 15), not by the model on its plate. The boiler window
("HAP 4.2e") asked the same 12 RAM bytes as the WTC 25-A, with the same dialogs; the room unit
(seven tabs) 105 registers; `f6` the same 10 XRAM bytes.

**WTC 45-A 12.00 with a room unit at master 30** (`wtc45a-1200-fs`). Scan: `08` as
"WCM-CPU-R4#1 WTC 45" and `f6`; the room unit has no slave address and does not show. The
boiler window ("HAP 12.0a", seven tabs) gave the same fills and the same three "Error during data
transfer" dialogs as the WTC 32; it polled 12 RAM bytes, the same as the older automats except
`0x68` in place of `0x64`. `f6`: the same 10 XRAM bytes.

The boiler windows of the three Weishaupt-identified automats filled the same fields (Process
values 14, End user 3, Heating engineer 15, Manufacturer 2–3) from identification and cyclic
status alone; Statistic, Error history and Io-Parameter stayed empty, and no tab sent `50 22`,
`50 23` or `09 02` to the boiler.

What the tool asked for and no record holds, by device type (the reads to ask contributors for):

| Device type | Asked, on no record |
|---|---|
| WTC automat 03.15 / 04.24 / 12.00 (boiler window) | RAM `0x20`–`0x22`, `0x27`–`0x28`, `0x2b`–`0x2c`, `0x5b`, `0x5f`–`0x60`, `0x66`, and `0x64` (03.15, 04.24) or `0x68` (12.00) (`50 00`, area 1) |
| Automat's second participant `f6` (System heat control) | XRAM `0xa5`–`0xa6`, `0xb4`–`0xbb` (`50 00`, area 3) |
| WCM-FS 96.31 / 96.33 (room unit window) | registers 1–5, 8, 13, 17–19, 40, 257, 270–272, 274, 277, 278, 282–288, 296–299, 306, 317, 321, 385, 650, 702, 2414, 2417, 2419, 2481, 2578, 2580, 2586, 2588, 64990–64993, 65012, and the programmes 5136–6770 (`09 02`) |
| WTC-OB 05.20 | nothing: the tool sends no request |
| WRSol 2.0 (TEM) | nothing: the tool does not open it |

Batch 5 left two steps out: the system manager's Error history (step 45) and the first room
unit's History (step 46) were not run before the simulator was restarted for the profiles. In
batch 5 the boiler windows of the two WTC-GB opened after an access violation, and End user
showed "CRC-Error!" (and on `08` "'' ist kein gültiger Integerwert."): those are the tabs whose
EEPROM bytes no record holds (`2:0002`–`0017`).

## Conclusion

The "Mobile" route works with the tool as the code says. The simulator's answers to `50 00`,
`50 22`, `09 02` and `07 04` are taken by the tool, and so are its cyclic telegrams: the tool
decodes them as recorded. What stays empty (boiler process values, Statistic counters,
Manufacturer values) stays empty on the real bus too, or has no record to answer from. Next: with
the tool's Terminal, compare the telegrams of an opening boiler window on the simulator and on
the real interface (the real side read only, by the owner).
