# Design: the WCM-COM gateway, replaced or alongside

Facts and their classes are in [evidence/wcm-com.md](../evidence/wcm-com.md); this file draws
the consequences for the Home Assistant stack: the bridge Weishaupt2MQTT, the add-on that bundles
ebusd, the definitions and the bridge, and the integration `aghulas/ha-weishaupt`. Nothing here
is implemented. Each proposal names its repository; none changes a definition.

## 0. What the WCM-COM is, in short

- Two models, both 2012: **home** (network port) and **expert** (adds USB, GSM / SMS, M-Bus,
  pulse inputs, relay outputs). Documented, 83279304 and 83270004.
- A **local web server** over plain HTTP. Remote access means opening the router, or mobile data
  on the expert. Documented, 83279304 pp. 16–18.
- **Not** the WEM portal or app, which serve the later WEM controller generation. The vendor's
  Modbus and KNX paths are separate products: the Unigate eBUS / Modbus gateway for WCM, WEM-KNX
  for WEM. Documented by their manuals, which do not name the WCM-COM.
- On the eBUS:
  - a master without SYN generator;
  - its address is "automatic" (documented); seen at **`ff`** on two installations (observed,
    third party; on the second with its telegrams, 2026-12-24);
  - it reads the same registers as our files;
  - it writes room setpoints to the room unit's **master** address in a 9-byte form (observed,
    third party).

## A. Replacement: what the stack would need for an owner to do without a WCM-COM

Columns: **Bus** = how the feature reaches the bus; **Today** = in the released stack (bridge
0.4.x, add-on 0.4.x, integration 2.3.x, definitions 3.3.0); **Class** = of the WCM-COM side
(documented with the page of 83279304, "expert" for 83270004; observed; inferred). Effort and
risk are for closing the gap.

| # | WCM-COM feature | Bus | Today | Missing | Effort | Risk | Class |
|---|---|---|---|---|---|---|---|
| 1 | Process values of boilers, system manager, circuits | `50 22` reads (observed); `50 0a`, `05 07` heard | yes: sensors, binary sensors, status broadcast | room unit #4–#8 pairs (`17`/`1c` …): no file | small per pair, needs a scan answer | none (read) | documented p. 21; observed reads |
| 2 | Room setpoints normal / setback, hot-water setpoints | `50 23` (observed, 9-byte form to the master) | yes: a number entity for each proven setting, written from the source it is taken from, read back | — | — | — | documented p. 27; observed |
| 3 | **Operating mode of a circuit** (standby, normal, reduced, summer, program 1–3) | `50 23` of register `0x0112` (`12 01`) to the room unit's **master** address, 9-byte form; all seven values taken and read back at the slave (third party) | **read only** (`OperatingMode`, `09 12 01`, value list from 83272304 p. 46, the same seven values) | a write from ebusd: the operator's write test (rule 7) of the 4-byte form to the slave, from `31` and `ff`; then `[WCRC]` write + metadata write conditions + a select entity | small after the test | medium: standby switches heating off | documented p. 27, expert p. 21 (SMS); bus path observed (third-party description, telegrams not published) |
| 3b | Temporary presence override ("away" until the next switch) | `50 23` of `0x006d` to the master (third party) | **no**: `0x006d` is in no file | a read first (`6c 6d 00` at a room unit), then the same write path; its effect outside scheduled normal operation is not known | small | low | observed (third-party description); not in the manuals read |
| 4 | Time programs 1–3, hot water, circulation, 15-min steps | inferred `50 23` per slot | yes: 12 weekly programs, written slot by slot through the bridge's guard; the integration's `set_program` service and panel editor | — | — | — | documented p. 22 |
| 5 | Date and time page | broadcast `fe 07 00` from the clock master | yes: clock read, guarded clock broadcast by the bridge | — | — | — | documented p. 30 |
| 6 | Installer pages (selected parameters per device) | `50 23` | partly: installer-level writes with `/installer/set` + `confirm`, the proven subset | the rest of the installer settings, each with its proof | per setting | per setting | documented pp. 21–22, 27 |
| 7 | Fault history (device + code) | fault memories read | yes: fault memories, vendor code lists, repairs, logbook | — | — | — | documented p. 24 |
| 8 | Fault messages by e-mail / SMS | none (HA side) | HA-native: notify services and automations on our fault entities | a shipped blueprint "Weishaupt fault → notify" would match the WCM-COM out of the box | small | none | documented p. 24, expert p. 30 |
| 9 | Monitoring of 8 values against limits | reads | HA-native: threshold helpers / automations | nothing in the stack | — | — | documented p. 25 |
| 10 | Data log, graphs, CSV | reads | HA-native: recorder, history, statistics; no 8-value limit | — | — | — | documented pp. 25–26 |
| 11 | Remote access | none (network) | HA-native (HA's own remote access or a VPN, with TLS, which the WCM-COM lacks) | — | — | — | documented pp. 16–18 |
| 12 | Users and roles (user / installer / admin) | none | mapped: HA users; writes `writes_enabled`, `installer_writes_enabled`, `/set` vs `/installer/set` + confirm | — | — | — | documented p. 27 |
| 13 | Circuit names | none | HA device and entity names | — | — | — | documented p. 22 |
| 14 | Configuration page (devices and versions) | identification `07 04` | yes: ebusd scan, the bridge's installation report, device entries with software | — | — | — | documented p. 22 |
| 15 | Solar yields per day / month (WCM-SOL) | reads of the WCM-SOL | **no**: no WCM-SOL file (the WRSol files are another device) | WCM-SOL definitions: registers 20–49 of the Unigate list (83272304) give names; a scan and reads of a WCM-SOL are needed (rule 3) | medium | none (read) | documented p. 21 |
| 16 | SMS commands (expert) | as rows 2–3 | HA-native via an SMS or messaging integration, once row 3 exists | row 3 | — | — | documented expert p. 21 |
| 17 | M-Bus meters, pulse meters, inputs H1/H2, relay outputs (expert) | not eBUS | out of scope: HA hardware (M-Bus adapter, pulse counter, relay) | — | — | — | documented expert pp. 13–15, 28–29, 33 |
| 18 | Fault "bus fault" on a relay (expert) | — | HA-native: the bridge's `bridge/state` and the integration's repairs drive any HA switch | — | — | — | documented expert p. 29 |

Replacement gaps, ranked:

1. **Operating-mode write** (row 3): the one user function of the WCM-COM, and of its SMS
   control, that the stack cannot do. The bus path is now observed on a third-party WTC-60: the
   WCM-COM writes `0x0112` to the room unit's master address in the 9-byte form, and each of the
   seven values was read back at the slave (evidence, section 3). Still not proven: that the
   room unit takes the same write from ebusd in our 4-byte form to the slave. That needs the
   operator's write test (rule 7): a value away from the current one and back, from `ff` and
   from `31`, with a read of `09 12 01` after each. If the 4-byte form is refused, the
   alternative is a write template in the WCM-COM's form to the master, which needs the
   run-time check byte over eight bytes.
   A select would also need the mode a third-party HTTP integration of the WCM-COM offers as
   "as the system manager" (follow the central unit), which has no value in our list (1, 3, 4, 5,
   11–13): its value needs a read on a unit set that way.
2. **Room units #4–#8** (row 1): an owner with four or more circuits, as the WTC-60 behind the
   WCM-COM writes, loses circuits 4+ (no file at `1c`, checked offline). Needs a scan answer of `1c`.
3. **WCM-SOL** (row 15): solar yields; needs an installation with one.
4. **Notification blueprint** (row 8): convenience only.

Everything else is either present or better done by Home Assistant itself.

## B. Coexistence: a WCM-COM on the same bus as ebusd

### Risks, ranked

| # | Risk | Evidence | Effect | Severity |
|---|---|---|---|---|
| 1 | **HA stale after a WCM-COM write.** Its writes go to the master address in the 9-byte form: ebusd does not decode them (offline run: `unknown MM cmd`). Settings are polled hourly (`POLL_PROGRAM_INTERVAL` 3600 s) | observed offline | at every WCM-COM write, HA may show the old setpoint or mode for up to an hour; a WCM-COM page read of the same register refreshes it earlier (below) | high: every write it makes |
| 2 | **Same master address `ff`.** The bridge writes from `ff` every setting proven from `ff`; the WCM-COM sits at `ff` (one installation). Two senders of the same first byte collide past arbitration | observed (third-party address) + inferred (arbitration) | when both send at once, at least one sees a wrong echo and stops; the slave never takes a broken telegram (eBUS CRC); ebusd repeats the send (2 retries) and the acquisition (3). A write fails only when the retries run out, more likely while the WCM-COM is busy. Not a silent wrong value: the bridge reads back | medium: rare per write, but on most of our writes |
| 3 | **Last writer wins**, in both directions. A WCM-COM user and an HA user (or an HA automation) overwrite each other; neither side shows who | inferred | fights, e.g. an automation that resets a setpoint every morning | medium |
| 4 | **Combined write rate.** The bridge's guard counts only its own writes (30 per hour, 10 s per register); the WCM-COM writes uncounted | inferred | more EEPROM writes than either side plans | low |
| 5 | **Bus load.** Up to about 5 % from a 10 s data log, bursts at page opening and up to 3 min at the WCM-COM's start | inferred from documented bounds | longer waits for our reads, more arbitration losses | low |
| 6 | **Its own address may differ** ("automatic") | documented | a detector keyed to `ff` alone misses it | low |

No clash with ebusd's own `31` / `36`, none with a file address (no file at `04`), no second clock
master (the WCM-COM is not one, 83279304 p. 24).

What helps, observed offline: **its reads feed ebusd for free.** A WCM-COM read at a room unit's
slave address is decoded by ebusd as our message (`received read fs2 RoomNormalTemp QQ=ff`), the
cache is updated, and ebusd's poller skips a message updated within the poll interval
(`docs/ebusd-extension-spec.md`). So the WCM-COM does not double the read load for what both
read, and its page reads after its own writes shorten risk 2.

### Detecting a WCM-COM

| Signal | How | Reliability |
|---|---|---|
| **Its write form**: a `50 23` with length `09` to a room unit's master address (`30`, `70`, `f0`, `17`, …), ending in `5d 01 00 00` | ebusd keeps unknown telegrams in `grab result` (after `grab` is switched on); the bridge asks over ebusd's TCP port. The same form comes from a room unit writing to a heat pump (third party), never seen on a WCM boiler bus otherwise | good: two installations show it; seen only when someone writes |
| Reads with `QQ=ff` the bridge did not send | the same, or ebusd's update log; the bridge sends no read from `ff` and its writes from `ff` are its own (time window around each) | good, but the vendor service tool reads from `ff` too: show "a vendor device at `ff`", not "a WCM-COM" |
| `ff` (or another unknown master) in `info` | the engine already reads `info.addresses` | not established: the offline run did not list `ff`; to be checked on a real bus |
| A scan answer at its slave address | ebusd scans `04` if it answers | unknown: no identification of a WCM-COM is published |

### Proposals

**Bridge (`weishaupt2mqtt`).**

1. *Foreign-master watch.* Every `poll_passive_interval`, read `grab result` (once grab is on) and
   classify the telegrams not sent by ebusd: the 9-byte room-unit write (WCM-COM), other traffic
   from `ff` (vendor device), other masters. Publish in `bridge/info`:
   `foreign_masters: [{"address": "ff", "kind": "wcm-com" | "vendor-tool-or-gateway" | "unknown", "last_seen": …}]`
   (an addition to `weishaupt/bridge/info` in `docs/mqtt-contract.md`).
2. *Refresh after a foreign write.* When a WCM-COM write to master `70` of register `0x0005` is
   seen, map the target master to the room unit's slave (`70` → `75`, + 5) and the register to our
   message (`fs2` `RoomNormalTemp`), and read it at once (`read -f`). HA shows the WCM-COM's
   change within seconds instead of an hour. The map comes from the definitions, never written
   by hand, but not by the ID: the check byte of the WCM-COM's write covers the value too, so it
   never equals the check byte of our read ID (`70 05 00`). Match the register (data bytes 2–3),
   ignore byte 1, and take the target master + 5 as the slave.
3. *Shorter settings poll while a foreign writer is seen*: room setpoints, `OperatingMode`,
   hot-water setpoints every 5 min instead of 60 (`poll_foreign_writer_interval`, default 300 s).
   Lowering the rest of the polling is not needed: what both read is read once, since the
   WCM-COM's reads fill ebusd's cache (above), and the shorter poll costs little (15 settings of
   about 16 bytes every 300 s is about 0.3 % of the bus).
4. *Writes from `ff` while a foreign `ff` master is seen*: keep the read before and the read back
   (they exist); rely on ebusd's own retries (`--sendretries`, `--acquireretries`) and journal a
   write that still fails with a bus error as `foreign_master_busy`. Option `foreign_writer_policy`:
   - `warn` (default): write, and flag the result;
   - `refuse`: refuse writes from `ff`; writes taken from `31` stay allowed;
   - `ignore`.
5. *Guard*: count foreign writes seen to the same register in the hourly budget, so two writers
   together stay within 30 per hour.

**Integration (`ha-weishaupt`).**

1. A **repair** (warning, not error) when `foreign_masters` holds a WCM-COM: says that two
   writers share the setpoints, that `ff` writes may need a retry, and which policy the bridge
   applies. No action button beyond "learn more".
2. A **diagnostic sensor** "Other bus masters" (count, attributes from `bridge/info`), and a
   logbook entry "setpoint changed outside Home Assistant" when the refresh of bridge proposal 2
   shows a new value not written by the bridge.
3. Number and select entities stay as they are; their state follows the refreshed reads.

**Add-on.**

1. Expose `foreign_writer_policy` and the shorter interval in the add-on options (with the
   bridge's defaults); nothing else: ebusd's own address stays `31`, which the WCM-COM does not use.
2. Its documentation: a short "With a WCM-COM on the bus" section (risks 1–3, the policy, and
   that the WCM-COM's own web access is unencrypted HTTP).

**Definitions (fork).** Nothing now. The 9-byte write is not decoded and should not be given a
message: it is not proven which register it sets (evidence, section 3), and a passive message
for it would need the master-address target (`70`), which is not a slave our files address.

### Bench

No WCM-COM profile: neither its identification answer nor the identification of the WTC-60 or the
WTC-OB 18-B behind it is on record, and a profile needs both (`docs/bench.md`). The
captures that would allow one, from an installation with a WCM-COM, read only:

1. the scan answers (`07 04`) of the boiler, the room units and the WCM-COM's slave address;
2. a passive grab of 10 min with the WCM-COM idle (no page open, no data log): its background
   rate;
3. the same while a circuit page is open: its read set and grouping;
4. one setpoint change made in the WCM-COM by the owner, with the room unit's acknowledgement,
   and a read of the register at the slave address afterwards (does the 9-byte form take; what
   `0x015d` holds);
5. the source byte of each, so that `ff` is seen, not assumed.

With 1–3 a profile could carry the WCM-COM as periodic telegrams (`busim.py` already plays other
participants' telegrams) and check proposals 1–3 of the bridge end to end.

## Order

1. Bridge proposals 1–2 (detection, refresh), integration repair: they need no bus write and fix
   the stale state.
2. Replacement gap 1 (mode write): the operator's write test of the 4-byte form first (rule 7);
   the WCM-COM's own path is observed (third party).
3. The captures of the bench section, through the contact sessions of owners who have a WCM-COM.
4. Bridge proposals 3–5 and the add-on options.
