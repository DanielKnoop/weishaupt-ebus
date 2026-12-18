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

## Conclusion

The "Mobile" route works with the tool as the code says. The simulator's answers to `50 00`,
`50 22`, `09 02` and `07 04` are taken by the tool, and so are its cyclic telegrams: the tool
decodes them as recorded. What stays empty (boiler process values, Statistic counters,
Manufacturer values) stays empty on the real bus too, or has no record to answer from. Next: with
the tool's Terminal, compare the telegrams of an opening boiler window on the simulator and on
the real interface (the real side read only, by the owner).
