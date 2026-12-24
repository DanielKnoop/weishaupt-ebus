# WCM-COM: the vendor's network gateway for WCM systems, and what it does on the eBUS

## What

A study, made on 2026-12-17, of the vendor's communication module **WCM-COM** for boilers with
WCM controllers (WTC boilers, WCM-KA, WCM-FS, WCM-EM, WCM-SOL): which models exist, what each
does, and what it does on the eBUS. It serves `docs/design-wcm-com.md` (replacing it with the
Home Assistant stack, and running both on one bus). **No definition follows from it** (rule 3):
nothing here is a message, and the WCM-COM itself has no file.

Facts are kept in three classes, marked in every table:

- **documented**: a vendor manual, document number and PDF page;
- **observed**: bytes on record, here only third-party bytes, or a run of ebusd made for this
  record without a bus;
- **inferred**: a reading of the two, with what it rests on.

Nothing was sent on any bus; no vendor software was run. Manuals were read through the vendor's
partner portal (French editions, the only ones listed). Their text is not copied here.

## Sources

| Source | Edition | Pages read | Holds |
|---|---|---|---|
| 83279304, installation manual **WCM-COM 1.0 home** | 2/2012-12, 32 pp. | 1–32 | the whole manual |
| 83270004, installation manual **WCM-COM 1.0 expert** | 1/2012-12, 40 pp. | 7–35 | the hardware and functions beyond the home model |
| 83272304, eBUS / Modbus gateway 2.0 (Unigate) | 1/2024-05 | 7–8 | address table, and its sentence on WCM-FB and WCM-COM |
| 83272305, the same gateway | 02/2012 | searched for WCM-COM, WCM-FB, a free address, `00h` | no hit: the 2012 edition does not have the sentence |
| 83297005, communication module W-FM COM 2.0 | 1/2018-03 | 7, 45 | a burner gateway (Modbus); p. 45 names a "WCM-COM portal" for a mobile-data contract |
| 83329604, WEM portal user manual | 06/2023 | searched for WCM, eBUS, gateway | no hit for WCM or eBUS |
| 83320604, WEM-KNX gateway | 2/2022-02 | 8; searched for WCM, eBUS | WEM devices only, reached over IP |
| 83277504 (WCM-FS 2.0 / WCM-EM 2.1), 83258404 (WCM-KA 3.0) | as on record | searched for WCM-COM, communication module | no mention of the WCM-COM |
| [third-party-search-2026-12-17.md](third-party-search-2026-12-17.md), section 1 | — | — | six `50 23` writes of a WCM-COM Home on a WTC-60, and its read prefixes |
| [wtc-ob-18b-public-repository.md](wtc-ob-18b-public-repository.md), sections 2 and 5 | — | — | a WCM-COM at master `ff` on a WTC-OB 18-B, three of its writes, its reads |
| [register-write-crc.md](register-write-crc.md), section 2; [upstream-issues-third-party-data.md](upstream-issues-third-party-data.md) | — | — | the same 8-byte write form from a Wolf gateway and from a room unit of a heat pump |
| [write-methods.md](write-methods.md) | — | — | how the room units take writes here (target, form, source) |
| [esp-ebus-firmware `config/wtc60/`](https://github.com/esp-ebus/esp-ebus-firmware/tree/505ef1fa38/config/wtc60) (GPL-3.0), `README.md` and `wtc60-hc2.json`, added by [PR #429](https://github.com/esp-ebus/esp-ebus-firmware/pull/429) (commit `505ef1fa38`, 2026-10-31); read with `gh api` on 2026-12-17 | — | — | the WTC-60 behind the WCM-COM Home of section 1 of the third-party search: mode and presence writes made from the vendor's app, their write template, reads at `75` and `1c` |
| [HA-Weishaupt-WCM-COM](https://github.com/4gismo/HA-Weishaupt-WCM-COM) (Apache-2.0, last push 2026-06-02), README | — | — | an HTTP integration of the WCM-COM's web pages; features only, no bus bytes |

Portal searches: "WCM-COM" (40 results, all French), "WEM Portal", "WEM-Com", "WEM-SG",
"Passerelle". The models found are the two WCM-COM 1.0 manuals; nothing else in the results is a
gateway for WCM systems except the eBUS / Modbus gateway (Unigate) already on record.

## 1. Models

| Model | What it has | Class |
|---|---|---|
| WCM-COM 1.0 **home** | network port (RJ45, 100 Mbit/s), eBUS terminal, microSD card with the web pages; 230 V | documented: 83279304 pp. 7–8, 13 |
| WCM-COM 1.0 **expert** | the same, plus USB (RNDIS network over USB), GSM / GPRS modem with an external antenna, M-Bus master for up to 10 meters at 2400 Bd, three pulse inputs, two 230 V inputs H1 / H2, three relay outputs | documented: 83270004 pp. 7–8, 13–15 |

Ruled out as WCM-COM variants:

- **Modbus**: the vendor's Modbus path for WCM systems is the separate eBUS / Modbus gateway
  (Unigate, 83272304), already on record (`docs/vendor-documentation.md`). The W-FM COM 2.0
  (83297005 p. 7) is a gateway for burner managers W-FM over Modbus, not an eBUS device.
- **KNX**: the WEM-KNX gateway (83320604 p. 8) talks to WEM devices over IP; WEM is the later
  controller generation, not WCM / eBUS.
- **WEM portal and app**: the WEM portal manual (83329604) does not name WCM, eBUS or the WCM-COM.
  The WCM-COM has no portal of its own in its manuals: it is a local web server (section 2). The
  W-FM COM manual (p. 45) points to a vendor web page with a "WCM-COM portal" tab to order a
  mobile-data contract from a third party (Germany only), which gives a reachable address over
  the mobile network; that is a connectivity service, not a portal holding data.

Software versions: the expert manual requires WCM-COM software 343 11 A for a WCM-SOL (83270004
p. 9). No other version is named.

Compatible devices, both manuals p. 9: WCM-CPU automats of WTC-GW 15/25/32 and 45/60, WTC-GB
90–300, WTC-OW 15, WTC-OB 20–35, with minimum automat versions per level (3.1f, 4.2e, 2.2 with
CUI 2.3); WCM-FS 1.0 and 2.0; WCM-EM 2.0; WCM-KA 2.0; WCM-SOL 1.0 home. The 2012 lists do not
name WCM-EM 2.1 or WCM-KA 3.0; a third-party WTC-60 runs a WCM-COM Home with WCM-EM 2.1 modules
(third-party-search, section 1).

## 2. Features

All **documented**; pages of 83279304 (home) unless "expert" with a page of 83270004.

| Feature | What the manual says | Page |
|---|---|---|
| Purpose | supervision, remote control, fault reporting and entering control parameters of the heating | 6 |
| Web interface | HTTP only, not encrypted, no HTTPS; browser on the local network, a direct cable, or the internet through the owner's router (port forwarding, dynamic DNS advised) | 16–18 |
| Access over USB, mobile data | expert: USB network adapter; GPRS with a fixed address or a service; the mobile link is reset once a day at 01:00 | expert 19–20 |
| Pages | per device: process values; installer pages of the boiler and the system manager; per heating circuit process values, user settings, date and time, installer settings, configuration (installed devices and versions), time programs | 21–22, 30 |
| What can be changed | user level: room setpoints, operating modes, time programs; installer level: selected parameters of each device. Changes are sent with a save button; an out-of-range value is adapted by the controller and shown corrected at the next visit | 20, 22, 27 |
| Time programs | programs 1–3 of each circuit, hot-water and circulation programs where present; 15-minute steps, no overlap | 22 |
| Circuit names | a free name per circuit, shown in the list of circuits | 22 |
| Fault history | every fault of the system, as device and code; time from the system's clock master (room unit or system manager), or counting from 01.01.2000 at power-up without one | 24 |
| Fault messages | e-mail (home), e-mail and SMS (expert) to up to five recipients; up to ten fault numbers can be excluded; a fault is sent as code and device ("fault 15 of room unit 2"), its end as code 0 | 24; expert 30 |
| Monitoring | up to 8 process values against a low and a high limit, checked at an interval in minutes, a message on crossing | 25 |
| Data log | up to 8 process values stored at an interval of 10 s to 60 min, one log lost at restart, a graph of the last 300 values, CSV download | 25–26 |
| Users | three roles (user, installer, administrator), five accounts; factory credentials printed in the manual; three wrong logins lock for 60 min; authentication can be switched off | 21, 27 |
| Maintenance | save and restore the module's settings, restart, factory reset, start a new bus scan, firmware update by file | 28–29 |
| SMS control | expert: set or ask the operating mode of circuit 1–8 (normal, reduced, standby, program 1–3, summer), set or ask the normal room setpoint, ask the room temperature, switch the three outputs; answer "OK" or "ERROR" | expert 21 |
| Meters and I/O | expert: pulse meters on three inputs with totals and reports, M-Bus heat or water meters (types tested by the vendor listed), inputs H1 / H2 reported on change, outputs switched by hand, on a bus fault, by SMS or by a monitoring limit | expert 13–14, 28–29, 33 |

From a third-party source (features only): the HTTP integration above reads process values and
sets the operating mode of circuit 1 through the web pages, and offers a switch to pause its
polling because, in its words, the WCM-COM allows one logged-in user at a time. Not checked here.

## 3. Bus facts

| Fact | Class | Source |
|---|---|---|
| eBUS terminal, two wires, polarity to respect; address "automatic" | documented | home p. 8, expert p. 8 |
| eBUS participant **without SYN generator**: it does not supply the bus clock | documented | home p. 14, expert p. 15 |
| At start a bus scan of up to 3 minutes (eBUS LED blinking); without any participant found the scan goes on; a new scan can be started from the web pages | documented | home pp. 19, 28; expert p. 22 |
| It is not a clock master: fault times come from the room unit or the system manager | documented | home p. 24 |
| Values appear on a page progressively, block by block or one by one: a page is read when it is opened | documented (behaviour of the pages; the bus traffic behind it is inferred) | home p. 20 |
| Periodic reads: at most 8 data-log values every 10 s to 60 min, at most 8 monitored values at an interval in minutes | documented | home p. 25 |
| No polling rate of its own is stated beyond these | documented (absence) | both manuals |
| On boiler terminal 2 at most two modules (WCM-EM or WCM-COM); more through an external main switch. In context the module supply of the boiler, not the eBUS | documented; the reading "supply" is inferred | home p. 13, expert p. 13 |
| The Unigate manual: the controllers WCM-FB and WCM-COM cannot be connected to the eBUS, and the vendor's bus interface for its service tool needs a free bus address | documented (2024 edition only) | 83272304 p. 8 |
| That sentence means "not together with the Unigate": the WCM-COM's own manuals connect it to the eBUS | inferred | the two WCM-COM manuals, p. 8 |
| Master address **`ff`**, slave `04` by master + 5 | observed (third-party, as the source describes its capture; no telegram with the source byte is published); **observed with its telegrams on a second installation on 2026-12-24**: 24 writes from `ff` while its owner changed settings in the WCM-COM | wtc-ob-18b-public-repository, section 5; [wtc60-sw1200-third-party-log.md](wtc60-sw1200-third-party-log.md), "Second log" |
| Reads with `50 22`, the register and check byte of this project's files (`70 05 00`, `94 1d 0c`, `94 51 00`; read prefixes at `75`: `70 05 00`, `58 08 00`, `09 12 01`, `6c 6d 00`, `08 12 00`) | observed (third-party) | wtc-ob-18b, section 2; third-party-search, section 1 |
| Writes with `50 23` to the room unit's **master** address (`30`, `70`, `f0`, `17`), 9 data bytes: check byte, register, value, then `5d 01 00 00`; registers `0x0005` and `0x0008` (normal and setback room temperature) | observed (third-party, nine telegrams on two installations, check bytes verified here) | wtc-ob-18b, section 2; third-party-search, section 1 |
| **Operating-mode writes**: the vendor's app, through the WCM-COM Home, wrote register `0x0112` (`12 01`) of circuit 2 to all seven values 1, 3, 4, 5, 11, 12, 13 (program 1, 2, 3, summer, normal, reduced, standby, back to program 1, about 30 s apart; nine writes with a first standby), each followed by a read at `75` that gave the value written. Target the room unit's master `70`, form `70 50 23 09 <check byte> 12 01 <value lo> 00 5d 01 00 00` (the source's write template `70502309001201` plus the tail of the WCM-COM's writes). The source says all nine check bytes match its routine; it does not publish the nine telegrams | observed (third-party: the source's description of a capture of 2026-10-31, 13:58–14:02; the bytes are not published, see the check below) | esp-ebus `config/wtc60/README.md`, "Selected operating mode"; `wtc60-hc2.json` |
| **Presence override** `0x006d` (`6d 00`) of circuit 2, read and written through the app: 1 = temporary override (during scheduled normal operation it gave reduced operation, room setpoint 20 → 16 °C, program 1 still selected), 0 = cancelled; read 0 on all three room units. Read at `75` with `6c 6d 00`, written to `70` | observed (third-party, description; no telegram published); the meaning of 1 in other states not established by the source | esp-ebus README, "Presence override" |
| Circuit 4: room unit read at `1c` with `0x0004` (flow setpoint, 33.5 °C read) and, by analogy with circuit 2, `0x0011` (room temperature, not captured at `1c`); no `50 14` room-unit-to-module telegram seen from circuit 4 | observed (third-party, description) | esp-ebus README, "Verification limits" |
| The same 9-byte form with the tail `5d 01 00 00` from a Wolf gateway and from a room unit writing to a heat pump: a form of the controller family, not of the WCM-COM alone | observed (third-party) | register-write-crc, section 2; upstream-issues-third-party-data |
| The room unit acknowledges writes from other masters but takes many settings only from `ff` | observed: here, by register ([write-methods.md](write-methods.md)); third-party, a WCM-FS that took writes from `ff` and not from `31` | write-methods; wtc-ob-18b, section 5 |
| Whether the room unit takes the 9-byte form at its master address | **taken**, as the third-party source reports it: each of the seven mode writes was read back at the slave `75` with the value written | observed (third-party description) |
| What the tail `5d 01 00 00` means | not established. Read as a second register-value pair (`0x015d` = 0), the rule found here at a room unit's **slave** address (a grouped write takes only the last pair, write-methods) would have the WCM-COM set `0x015d` and not the mode; the reported read-backs say the mode was taken. So at the **master** address that rule does not hold, or the tail is not a pair | inferred |
| Whether the room unit takes a mode write from ebusd (`31`, or `ff` through ebusd) in this project's 4-byte form to the **slave** address | not established: the source's writes came from the app through the WCM-COM, not from its own adapter (its words: protocol evidence, not a test of adapter-issued writes). Needs the operator's write test (rule 7) | — |

### Check bytes of the mode and presence writes

The nine captured telegrams are not published, so their check bytes cannot be checked here. What
can be checked:

- the read IDs the source uses at `75`, `09 12 01` and `6c 6d 00`, give `09` and `6c` with the
  routine of `scripts/register-survey.py` (check byte over the bytes after it), and `09 12 01` is
  the ID of `OperatingMode` in `75.w.fs2` of 3.3.0;
- the six setpoint writes of the same WCM-COM (section 1 of the third-party search) reproduce
  with that routine (`60`, `e0`, `d0`, `94`, `c4`, `cc`).

The telegrams the form gives, **computed** with the same routine over the eight bytes after the
check byte (not captured; for a later comparison with a published capture). *2026-12-24:* the row of value
11, sent to `17`, was captured with exactly these bytes
([wtc60-sw1200-third-party-log.md](wtc60-sw1200-third-party-log.md), "Second log"):

| Value | Mode (value list of `OperatingMode`) | Computed telegram (master part, without source) |
|---|---|---|
| 1 | standby | `70 50 23 09 84 12 01 01 00 5d 01 00 00` |
| 3 | normal | `70 50 23 09 f8 12 01 03 00 5d 01 00 00` |
| 4 | reduced | `70 50 23 09 ec 12 01 04 00 5d 01 00 00` |
| 5 | summer | `70 50 23 09 7c 12 01 05 00 5d 01 00 00` |
| 11 | program 1 | `70 50 23 09 54 12 01 0b 00 5d 01 00 00` |
| 12 | program 2 | `70 50 23 09 40 12 01 0c 00 5d 01 00 00` |
| 13 | program 3 | `70 50 23 09 d0 12 01 0d 00 5d 01 00 00` |
| presence 0 / 1 | — | `70 50 23 09 e0 6d 00 00 00 5d 01 00 00` / `70 50 23 09 70 6d 00 01 00 5d 01 00 00` |

The source's value names agree with the value list of `OperatingMode` (83272304 p. 46): 1
standby, 3 normal, 4 reduced, 5 summer, 11–13 programs 1–3. Registers it reads that this project
already defines at `75`: `0x0112` `OperatingMode`, `0x0012` `RoomSetpointTemp` (10 °C in standby
or summer, 20 normal, 16 reduced on circuit 2, per the source), `0x0011` `RoomTemp`, `0x0004`
`SupplyHCSetTemp`. `0x006d` is in no file of 3.3.0.

### A second installation: the WCM-COM's own web protocol (third party, 2019)

A [blog post of 2019, updated 2022](https://miniprojets.net/index.php/2019/06/04/piloter-une-chaudiere-weishaupt-equipee-dun-wcm-com-avec-jeedom-nodered-et-mqtt/)
(CC BY-NC-SA 3.0) drives another WCM-COM from Node-RED. It builds on the earlier
[`lairsdragon/nodered-weishaupt`](https://github.com/lairsdragon/nodered-weishaupt) and the 2015
notes it cites. The post was read on 2026-12-17. It has no eBUS bytes: it shows the WCM-COM's
HTTP side. The boiler model and the WCM-COM version are not given.

- **Protocol.** The WCM-COM's web pages post JSON of the form `{"prot":"coco","telegramm":[…]}`.
  Each telegram is eight numbers, `[a, 0, op, ID, 0, 0, lo, hi]`; the answer comes back in the
  same shape, with the value in the last two.
  - Reads use `op` 1 (`[10,0,1,81,…]` on the boiler page).
  - The one write shown uses `op` 2 with first number 6: `[6,0,2,274,0,0,lo,hi]`.
  - The first number's meaning (device or page) is not explained. That `op` 1 reads and `op` 2
    writes is inferred from use.
- **The IDs are this project's register numbers.** The ones the post names on the boiler page
  match those the third-party WTC-OB record reads over eBUS: 81 flame, 373, 1497 / 1498 the
  valves, 3101 (`0x0c1d`) the eSTB flow temperature. Others named: 2, 12, 14, 118, 138, 325,
  466, 700, 2572, 3158, 3159. The web UI's scripts (`Form_WTC_G_Prozesswerte`,
  `Form_Heizung_Benutzer2`) map each label to its ID.
- **Operating mode.** ID 274 is `0x0112`, the register of `OperatingMode` and of the WTC-60's
  mode writes above. The author writes 5 for summer, and the wall unit then shows the summer
  symbol; 5 is summer in our value list.
- **Presence.** A commenter traced the vendor app's messages and gives ID 109 = `0x006d`:
  1 = away, 0 = home, written as `[6,0,2,109,0,0,1,0]`. This matches the WTC-60's presence
  override above. The same commenter reports that the operating mode stayed 11 (program 1)
  while it was set.
- **Scaling in the post's decoder:** temperatures in tenths, as on the bus; the burner-cycle
  counter (3158) multiplied by 1000.

This is a second, independent installation where `0x0112` and `0x006d` are the registers the
vendor's own tools write for the mode and the presence. It is still not a write from ebusd. It
does not change "Not verified" below: the room unit's answer to this project's 4-byte write form
needs the operator's test (rule 7).

The repository it builds on, `lairsdragon/nodered-weishaupt` (README read on 2026-12-18; last
push 2021-09-08), shows a WTC-15A with a WCM-COM 1.0 Home and adds:
- **Endpoint:** the telegrams are posted to `parameter.json`.
- **Reads** of the heating page use first number 6 and op 1 as well: `[6,0,1,274,…]`.
- **Values returned:**
  - 274 = 3 (normal);
  - ID 5, named "Raumtemperatur", = 230, i.e. 23.0 in tenths;
  - 297 and 298, flow setpoints normal and reduced, = `00 80` (`0x8000`, no value).
- **The mode list adds 255 "Wie Leitstelle"** (as the control station), beside 5 summer and the
  others. Our `OperatingMode` list does not have it; on the bus it has not been seen.

### Other HTTP-side sources (third party, read 2026-12-18)

These sources were read by this project's WCM-COM contact session and are listed here unverified
byte by byte. None has eBUS data:
- [`4gismo/HA-Weishaupt-WCM-COM`](https://github.com/4gismo/HA-Weishaupt-WCM-COM), with its
  predecessor `phamels/HA-Weishaupt-WCM-COM`;
- the ioBroker WCM-COM module by foxriver76;
- ioBroker forum topics 51333 and 62112.

- **Telegram fields** (foxriver76): `[module type, bus id, command, info number, index, prot,
  data low, data high]`. Command 1 reads, 2 writes, 255 is an error. Module types: 0 system,
  10 WTC-G, 6 heating circuit, 3 WCM-SOL. The bus id is 0 in every example.
- **IDs are per module type.** 2601 is collector T1 on the WCM-SOL, and `H1Status` (`0x0a29`)
  in our heating-module files.
- **WCM-SOL** (module 3), none of it in our files:
  - 2601 T1 and 2602 T2, in tenths;
  - 130 flow, in hundredths of l/min;
  - 475 solar power, in hundredths of W;
  - 118 B10 and 120 B11, in tenths.
- **Boiler (WTC-G page "Fachmann")**:
  - 31 = P30, 39 = P31, 34 = P32 (tenths);
  - 323 = P34 (min), 345 = P38 (tenths of %), 384 = P52 (min);
  - 2560 = P23, 3102 = P18 (whole °C).
  `2560` and `3102` are in no file of 3.4.0.
- **Scalings:**
  - 3158 burner starts ×1000;
  - 3159 hours ×100, 700 hours ×10;
  - oil meter in litres = 3793 + 3792 × 1000.
- **Mode 255 "Wie Leitstelle"** is in a second source: 4gismo's mode select, citing the device
  XML element `idT0112HK`. The web element ids are the registers in hex (`idT0C1D` = 3101).
- **A third installation writes 274 (`0x0112`)** through the WCM-COM: a WTC-G with one circuit
  and an oil meter. No bus capture.
- **Limits:**
  - HTTP digest authentication, often switched off;
  - about 19 IDs per request, the rest silently dropped;
  - one user at a time: polling blocks the browser login.
- **ioBroker 62112** is not about the WCM-COM. It has a WRSol 2.1 read over eBUS (user
  Freeride79), handed to the WRSol contact session.

### Two more HTTP integrations (third party, read 2026-12-18)

Sources:
- [`sebastianrak/ha-weishaupt-wcm-com`](https://github.com/sebastianrak/ha-weishaupt-wcm-com),
  which includes the gateway's own `webApp.js`;
- [`ThomasKeller/HomeAssistant-Weishaupt`](https://github.com/ThomasKeller/HomeAssistant-Weishaupt).

Both are Home Assistant integrations from 2026-11/12, for a WCM-COM 1.0 home with a WTC-G and a
WCM-FS 327. Neither has eBUS bytes. Read by this project's WCM-COM contact session and not
re-verified byte by byte.

- **Module types** (`webApp.js`):
  - 0 the gateway itself and its bus scan;
  - 3 boiler / WCM-SOL;
  - 6 WCM-FS (control unit);
  - 7 I/O module;
  - 9 WCM-KA;
  - 10 WTC-G / WTC-O;
  - 12 mixer.

  The second field is the index of the device among those of its type; the web page counts
  circuits from 1, so index 1 = "Heizkreis 2".
- **Bus scan (module 0):**
  - 4983 WCM-SOL present (software 342);
  - 4984 WCM-KA (software 266);
  - 4985 heat generators (count, index, software…);
  - 4986 circuits.

  Software numbers 61488, 61489, 61491 and 61492 are WTC-G; 61490 and 61493 are WTC-O.
- **The IDs are our registers.** Module 6 IDs 17, 2586, 4, 702, 321, 2580, 278, 19, 650 and 270
  are exactly registers of our `35.w.fs1` files. Module 12 IDs 15 and 14 are the mixer's
  `SupplyHCTemp`.
- **Circuit registers not in our files:**
  - 297 / 298, normal / setback flow setpoint;
  - 2418, DHW advance (5–270 min);
  - 2419, circuit type: 0 floor warming, 1 floor heating, 2 radiator 60, 3 radiator 75,
    4 convector, 5 universal;
  - 306, reduced mode: 0 frost protection, 1 setback;
  - 2588, room thermostat: 0 off, 1 day on, 2 / 3 / 4 = 1 / 2 / 3 K;
  - 104, bit `0x40` marks a DHW circuit; 274 is then the DHW mode (1, 3, 4, 11, 255);
  - 2585, enables the DHW setpoints;
  - 1257, circulation temperature (mixer).

  Boiler: 3103 P20 (K), 319 P37 (tenths of %), 118 buffer B10.
- **No-sensor values:** `0x8000`, and −1000 from a WCM-FS 327.
- **Operating phase 373 of a WTC-G:**
  - 12, 13, 14 and 27, each seen once (software 61491);
  - 18 for about a minute at a burner start, on the other installation.

  Our phase list stops at 9.
- **The gateway's data logger:** `GET /x.csv?a=&b=`, 8 channels at one value per minute, kept for
  years.
- **Server quirks:**
  - a busy page served with HTTP 200;
  - NUL bytes and truncated JSON;
  - rows from other clients' requests in an answer;
  - an empty answer when many absent IDs are asked.

### What ebusd makes of it: offline run

Stock ebusd 26.1 (`john30/ebusd:v26.1`, Docker), no bus (`-d /dev/null`), `--scanconfig=off`,
`--inject=stop`, the root files and the files `08.w.bc1.SW1104`, `15.w.ka`, `35.w.fs1`,
`75.w.fs2`, `f5.w.fs3`, `51.w.em2`, `52.w.em3`, `53.w.em4` of the archive
`weishaupt-ebusd-config-3.3.0.tar.gz` (sha256 `b3a314bb555b2c22…`, the tree extracted from it). Telegrams as the WCM-COM
sends them, with source `ff`; the answers are made up for the run (the sources publish none).

| Injected (master / slave) | ebusd | Meaning |
|---|---|---|
| `ff 75 50 22 03 70 05 00` / `02 d2 00` | `received read fs2 RoomNormalTemp QQ=ff: 21.0`; then `read -m 1000 -c fs2 RoomNormalTemp` answers 21.0 from the cache | a WCM-COM read refreshes ebusd's cache |
| `ff f5 50 22 03 58 08 00` / `02 a0 00` | `received read fs3 RoomSetbackTemp QQ=ff: 16.0` | the same at `f5` |
| `ff 75 50 22 03 09 12 01` / `02 0b 00` | `received read fs2 OperatingMode QQ=ff: HeatingProgram1` | the mode too |
| `ff 70 50 23 09 60 05 00 d2 00 5d 01 00 00` | `received unknown MM cmd`; the cached `fs2 RoomNormalTemp` unchanged | its writes are not decoded |
| `ff f0 50 23 09 94 08 00 82 00 5d 01 00 00` | `received unknown MM cmd` | the same |
| `ff 1c 50 22 03 70 05 00` / `02 fa 00` | `received unknown MS cmd`; ebusd notes a new master `17` | no file at `1c` (room unit #4) |

After these runs `info` listed the masters `70`, `f0`, `17` taken from the targets, and **not
`ff`**: in this inject mode ebusd does not list the source of a telegram it did not send. Whether
`info` lists a foreign master `ff` on a real bus is not established here.

## 4. Address clashes

| Address | Holder | Clash | Class |
|---|---|---|---|
| `ff` (master) | WCM-COM; the vendor service tool; **the source of this project's writes** (`write -s ff`, the bridge's settings proven from `ff`) | yes: two masters with the same address. Arbitration cannot separate two senders of the same first byte. Later, a 0 bit wins on the wire, so at the first differing bit at least one sender sees a wrong echo and stops; the other may finish. The slave checks the eBUS CRC, so a broken telegram is not taken. ebusd 26.1 repeats a failed send (`--sendretries`, default 2) and a failed bus acquisition (`--acquireretries`, default 3) | `ff` for the WCM-COM: observed (third-party); the behaviour: inferred from the arbitration rule of the eBUS specification (a sender compares each bit it sends with the bus); the retry defaults: observed (`ebusd --help` of `john30/ebusd:v26.1`) |
| `04` (slave) | WCM-COM if at `ff` | none of our files is at `04`; a scan would load nothing | inferred |
| `31` / `36` | ebusd (default) | none | observed: the WCM-COM is not seen at `31` |
| other masters | "automatic" address: may differ on another installation | cannot be ruled out | documented: "automatic"; the rest inferred |

The workbench's convention "never write while the vendor service tool is connected"
(`docs/plan.md`, Conventions) has the same cause: the tool also sends as `ff`. A WCM-COM makes
that condition permanent.

## 5. Bus load

Assumptions: 2400 Bd, 10 bits a byte, so 240 bytes/s; a single-register read is 9 bytes of master
part (with its length, data and CRC), ACK, 4 bytes of answer, ACK and SYN, about 16 bytes or
67 ms; a four-register read about 26 bytes or 110 ms.

| Traffic | Estimate | Class |
|---|---|---|
| Data log, 8 values every 10 s, read singly | 0.54 s per 10 s, about 5 % of the bus | inferred from the documented bounds |
| Data log at 1 min, or monitoring of 8 values each minute | under 1 % each | inferred |
| Opening a circuit page of 20–40 values | a burst of 1.3–2.7 s, or less with grouped reads | inferred; page size not known |
| Start-up scan | up to 3 min of identification requests | documented duration |

## 6. What the vendor service tool knows of a WCM-COM (from the tool's code, 2026-12-22)

Read in the code of the vendor's service tool (WCM-Diagnose 5.5.19), outside the repository;
nothing run. Method: [vendor-software-analysis.md](vendor-software-analysis.md); scan:
[vendor-tool-bus-scan.md](vendor-tool-bus-scan.md).

- **No WCM-COM in the code.** No name, type code or window of a gateway: the device types the tool
  recognises are those of the scan record, and none of the WCM-COM's module types (section 3) has
  a window of its own beyond the controllers it also reads.
- **Never asked.** The scan sends `07 04` to a fixed list of slave addresses only (`f6`, `08`,
  `18`, `38`, `78`, `f8`, `84`, `35`, `75`, `f5`, `1c`, `3c`, `7c`, `fc`, `24`, `15`); `04`, the
  WCM-COM's slave address, is not in it, nor any other address.
- **The "Mobile" connection is not the WCM-COM.** It is a TCP client to a fixed host name and port
  that expects the handshake of the vendor's eBUS adapter, then the same adapter protocol as on a
  serial line. The WCM-COM's web interface also labels its telegrams `coco`, but it is HTTP with a
  JSON list of fields (section 3), a different framing: the shared word is a name, not a shared
  transport. *Inferred: no code path joins the two.*
- **Foreign traffic.** The tool's monitor decodes a short list of telegrams it did not send (the
  `f1` broadcasts, `05 07`, `50 0a`, `50 10`, `ff 00`, `ff 02`, `07 00`, `07 fe`, `07 ff`, `fe 01`,
  and `09 03` of registers 118 and 120, buffer top and bottom; receive dispatcher `0x645460`).
  A WCM-COM's `50 22` reads and `50 23` writes are not among them. An existence query `07 fe` or a
  sign of life `07 ff` from it would appear as one log line.
- **Answers to the tool.** The vendor's adapter runs each bus transaction and returns its answer to
  the PC (analysis record: the adapter is passive between requests); the tool does not pick
  answers off the bus itself. So a WCM-COM's traffic between the tool's requests is not mistaken
  for an answer. *Inferred from the protocol, the matching inside the adapter not read.*
- **One clash.** The tool sends as master `ff` (its default PC address; `00` is offered too). A
  WCM-COM also sends as `ff` (section 4): both on one bus collide in arbitration, as with ebusd's
  default address.

**Verdict (from the code; step C9 of [the simulator campaign](../docs/vendor-tool-simulator-campaign-2026-12.md) would confirm it).** A simulated WCM-COM would change nothing the tool shows: no window, no entry in the
scan list, no decoded value. Its only effects are on the bus: the master-address clash at `ff` and
the extra load. For the simulator this means:
- nothing to emulate at slave `04` (the tool never asks it);
- to show the clash and that the tool ignores the traffic: a second master sending with source `ff`
  between the tool's requests, for example the `50 22` read `ff 75 50 22 03 70 05 00` of section 3 and a
  `50 23` write in the 9-byte form of section 3, at the rate of section 5;
- optionally one `07 ff` from `ff`, to see the tool's log line.

## Equipment

No WCM-COM on this project's bus. Third-party installations: a WTC-60 with three circuits and a
WCM-COM Home; a WTC-OB 18-B with a WCM-FS and a WCM-COM, later removed. No scan answer of a
WCM-COM is published.

## Date

Manuals read and ebusd run on 2026-12-17; section 6 read in the tool's code on 2026-12-22.

## Not verified

- The WCM-COM's master address on any bus seen by this project; the identification it answers at
  its slave address (`07 04`), if any.
- That it keeps `ff` on every installation ("automatic" address).
- The meaning of the tail `5d 01 00 00`; the nine mode telegrams themselves (described, not
  published).
- Whether the room unit takes a mode write from ebusd in this project's 4-byte form to the slave,
  from `31` or from `ff`. A write test belongs to the operator of an installation (rule 7).
- The presence override `0x006d` on this project's room units, and its effect outside scheduled
  normal operation.
- How many registers a page reads, in what grouping, and at what rate the WCM-COM reads when no
  page is open and no data log or monitoring runs.
- Whether `info` of ebusd lists a foreign master `ff` on a real bus.
- The third-party claim of one web user at a time.
