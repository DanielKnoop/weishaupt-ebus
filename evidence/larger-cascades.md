# Larger installations: boilers C and D of a cascade, heating modules #4 to #8

## What

Files for the bus addresses a larger installation of the same family uses, beyond the two boilers
and two heating modules of the test site:

| File | Circuit | Slave | Master it pairs with | Contents |
|---|---|---|---|---|
| `38.w.bc3.SW1104` | `bc3` | `38` | boiler master `33` (address C) | the messages of `18.w.bc2.SW1104`, `PowerDemand` addressed to `33` |
| `78.w.bc4.SW1104` | `bc4` | `78` | boiler master `73` (address D) | the same, `PowerDemand` addressed to `73` |
| `53.w.em4` … `57.w.em8` | `em4` … `em8` | `53` … `57` | room unit #4 … #8, masters `17`, `37`, `77`, `f7`, `1f` | the messages of `52.w.em3`; the seven settings read only |

Message names, IDs, codecs and value lists are those of `bc2` and `em3`: every request of these
files is a register (`50 22`) or memory (`50 00`) request whose check byte is computed over the
register or memory address alone, not over the bus address ([register-crc.md](register-crc.md)),
so the same request is valid at any address. Only the bus address and, for the two passive
messages, the partner master change: `PowerDemand` (`05 07`, from the system manager `10` to the
boiler's master) and `HcMode` (`50 14`, from the room unit's master to the module).

No file is added for boiler address E, for automats with other software in a cascade, or for room
units #4 … #8: see "Open" below.

## How it was established

From the vendor's documentation, read through the partner portal on 2026-12-17 (French editions),
with the scans and records already on file. Nothing was read from or sent to a bus.

### 1. How many boilers, at which addresses

| Statement | Source |
|---|---|
| The gateway reads 1 to 5 WCM-CPU (boiler automats); maximum configuration: boiler 1 to 5 at `03h` (P12 = A), `13h` (B), `33h` (C), `73h` (D), `F3h` (E) | eBUS / Modbus gateway 2.0, 83272304 (1/2024-05), p. 7 |
| Register ranges per device: WTC address A `03h`, B `13h`, C `33h`, D `73h`, E `F3h` | 83272304, p. 40 |
| The WCM-KA system manager drives **up to 4** gas WTC boilers in cascade | WCM-KA 3.0, 83258404 (1/2013-04), p. 8 |
| Boilers are addressed in alphabetical order #A, #B, #C, #D (figure: four boilers #A … #D, modules EM #2 … #8) | 83258404, p. 115 |
| The *Cascade* menu: switching orders 533 / 534, factory values `A B C D` and `D C B A` (four places) | 83258404, pp. 65, 80–82 |
| Boiler parameter P12: `1` single boiler; `A` first boiler of a cascade or DDC system; `b` … `E` further boilers of a cascade or DDC system | WTC-GB 210 … 300-A, 83251704 (1/2025-01), p. 46 |
| The same setting on the other automats: `1, A … E` (WTC 15-A … 32-A, 83053005, p. 42); `A … E` cascade or DDC system (WTC-OB, 83314005, p. 47) | as cited |
| Without a system manager or solar controller the gateway takes `10h` and drives boilers A … E itself (power and setpoint registers 100 … 500) | 83272304, pp. 8, 39 |

**Slave addresses.** The manuals give boiler automats as masters only. The slave addresses come
from three agreeing sources:

- the vendor's service tool names the boiler automats by their slave address, `08`, `18`, `38`,
  `78`, `f8` for automats A to E (static reading of the program,
  [vendor-software-analysis.md](vendor-software-analysis.md), "How the program picks the form");
- every master of the test site answers as a slave at its master address plus 5: `03` / `08`,
  `13` / `18`, `10` / `15`, `f1` / `f6`, `30` / `35`, `70` / `75`, `f0` / `f5`
  ([docs/ebus-protocol.md](../docs/ebus-protocol.md), section 1);
- ebusd pairs them the same way (`getSlaveAddress` in `src/lib/ebus/symbol.cpp`: a master's slave
  address is the master plus 5), which is how it sends a read to a boiler at `38`.

So: under the system manager, **four boilers, slaves `08`, `18`, `38`, `78`** (documented). The
fifth address, E (`f3` / `f8`), is documented for a cascade or DDC system driven without the
system manager (the gateway), not for the WCM-KA.

### 2. How many heating modules, at which addresses

| Statement | Source |
|---|---|
| The gateway reads 1 to 7 WCM-EM; maximum configuration EM #2 at `51h` … EM #8 at `57h` | 83272304, p. 7 |
| Register ranges: EM #2 `51h`, #3 `52h`, #4 `53h`, #5 `54h`, #6 `55h`, #7 `56h`, #8 `57h`, each next to room unit #n: FS #2 `70h`, #3 `F0h`, #4 `17h`, #5 `37h`, #6 `77h`, #7 `F7h`, #8 `1Fh` | 83272304, p. 40 |
| Bit list of detected devices: "2. FS / 2. EM" … "8. FS / 8. EM" | 83272304, p. 41 |
| Address switch of the WCM-EM: positions 2 … 8 = EM #2 … #8 (heating circuit 2 … 8); 1 and B … E undefined, A reset, F emergency function | WCM-FS 2.0 / WCM-EM 2.1, 83277504 (3/2012-10), p. 103 |
| The room unit's address EM-Chauff.#2 … #8 must equal the address of its module | 83277504, pp. 103, 105 |
| Up to 7 mixed circuits; a module may also run without a room unit ("modules WCM-EM without an associated WCM-FS") | 83277504, pp. 10, 13, 33, 40 |

On the bus: the test site has EM #2 and #3 at `51` and `52`, their room units sending `50 14`
from `70` and `f0` ([em-hcmode.md](em-hcmode.md), [heating-modules-reads.md](heating-modules-reads.md));
a second installation (third-party scan posted on `aghulas/weishaupt-ebus#8`, 2026-12-16) has a
WCM-EM answering at `53` (`MF=Kromschroeder;ID=W ;SW=2305`), next to one at `51`
([discoveries](../docs/discoveries.md), 2026-12-16). Circuit 1 is the system manager's own
direct circuit (`50`, [docs/ebus-protocol.md](../docs/ebus-protocol.md), section 1).

A third installation is described in a public firmware repository: a WTC-60 with three heating
circuits, each with a WCM-FS and a WCM-EM 2.1, and a WCM-COM, the modules at `51`, `52`, `53`, and
the module of circuit 4 polled at `53` with the request `50 22 03 90 0f 00`, our `SupplyHCTemp`
([esp-ebus/esp-ebus-firmware](https://github.com/esp-ebus/esp-ebus-firmware), `config/wtc60/README.md`
and `config/wtc60/wtc60-hc4.json`, added by its pull requests #418 and #429, October 2026; read
2026-12-17 with `gh api`). That is a configuration, not a capture: no answer and no scan result
are published.

So: **seven modules, slaves `51` … `57`, circuits 2 … 8** (documented by the manuals; `53`
also seen on a bus, and configured at `53` on a third installation).

### 3. Room units and solar controller

- **Room units** go with the modules: room unit #n has the address of module #n (83277504,
  p. 105), masters `30`, `70`, `f0`, `17`, `37`, `77`, `f7`, `1f` for #1 … #8 (83272304, p. 40).
  These masters are what the `HcMode` messages of `em4` … `em8` listen to. The slave addresses of
  units #4 … #8 would be `1c`, `3c`, `7c`, `fc`, `24` by the plus-5 pairing above; no manual and no
  scan shows them.
- **Room unit #4 at `17` / `1c`, third-party configuration.** The WTC-60 repository above gives
  circuit 4 the room unit "read slave `1c`, write master `17`", next to `75` / `70` and `f5` / `f0`
  for circuits 2 and 3, and polls `1c` with the requests of our room-unit files (`50 22 03` and
  `ec 11 00` room temperature, `08 12 00` active setpoint, `70 05 00`, `58 08 00`, `09 12 01`,
  `6c 6d 00`, `2c 04 00`). The writes of its WCM-COM it records go to the masters `70`, `f0`, `17` in
  an eight-byte form (the record `third-party-search-2026-12-17.md`, section 1, on a workbench
  branch not merged on 2026-12-17). This moves `1c` from inferred to seen in a third-party
  configuration, with its limits: no scan answer (type and software of the unit not known), no
  answer value published, and the same repository's `doc/weishaupt-writes.md` speaks of "two
  WCM-FS 2.0 controllers" for three circuits. `3c`, `7c`, `fc`, `24` stay inferred.
- **Added 2026-12-23: `1c` there is most likely not a room unit.** Its owner's scan gives the identification of
  the modules (72.03), and only two room units (`75`, `f5`): most likely module #4 answering for the
  room unit it does not have, and `53` answered its flow temperature
  ([wtc60-sw1200-third-party-log.md](wtc60-sw1200-third-party-log.md)). On 2026-12-24 the owner
  confirmed that circuit 4 has no room unit, and a second log shows the version of a module (372) at
  `1c` and thirteen registers answered there.
- **No room-unit file is added**, not even at `1c`: the room-unit files differ per unit on the test
  site (`35` and `75` one unit for circuits 1 and 2, `f5` a unit for circuit 3, each with registers
  and programs read on that unit), and no register of a unit at `1c` has been read with its
  answer. A file `1c.w.fs4` would take `f5.w.fs3` as its model (a unit for one module circuit);
  it needs a scan answer of `1c` and a few reads with their answers first. *2026-12-24:* both are on
  record for the module at `1c` (above).
- **Added 2026-12-24: `1c.w.fs4`, read only** (owner's decision). It is built from the shared source of the room
  units (`room_inc.tsp`). What the module answered at `1c` is available whatever answers. The messages of a
  room unit are available only where the scan answer is not that of a module (72xx, 32xx): no room unit was
  read at `1c`, and they rest on circuits 1 to 3, whose requests do not depend on the bus address, as for
  modules #4 to #8. Not taken: the grouped reads of the holiday dates (read one by one instead) and
  `FrostProtectionLimitTemp`. No write line.
- **Solar controller**: one at most, WCM-SOL at `10h` / `F1h`, the same addresses as the system
  manager, "either device" (83272304, p. 7 footnote, p. 40). A larger cascade does not change it.

### 4. What the new files load for

ebusd loads a file for an address that answers the scan with a matching identification
([bc-automat-software.md](bc-automat-software.md)): `38.w.bc3.SW1104` and `78.w.bc4.SW1104` only
for an automat at `38` / `78` with software 1104, the module files for any Kromschröder `W` device
at `53` … `57`, as `51.w.em2` and `52.w.em3` already do. An installation without these addresses
loads nothing more.

**Layout.** The boiler files are those of the first two boilers, which were read at `08` and `18`
with the same software (records cited in [bc-automat-software.md](bc-automat-software.md)): the
automat's registers and memory do not depend on its cascade address. The module files are those
of `52.w.em3`, read on modules #2 and #3 of the same type and software (72.03), which answer the
same registers with the same codecs ([heating-modules-reads.md](heating-modules-reads.md),
[settings-writes.md](settings-writes.md)). A module with software 23.05 at `51` answered
`SupplyHCTemp`, `SupplyHCSetTemp` and `OperatingMode` of `em2` with its display values
([wtc25a-sw0315-third-party-reads.md](wtc25a-sw0315-third-party-reads.md), section 2).

**Writes.** The seven settings that `em2` and `em3` write (room setpoints, curve, changeover,
flow limits) are read only on `em4` … `em8`: a write is in the metadata with its proof on the
circuit where it was captured and read back, and none was on modules #4 … #8.

**Test bench.** `bench/profiles/four-wtc-gb-manager-seven-em.toml`: the test site with boilers C
and D and modules #4 … #8 added, their identification answers borrowed from boiler B and from
module #3. The bench checks that every new file loads at its address after a scan and that the
messages read through it decode, the answers being the recorded ones of `bc1` and `em3` (same
requests).

## Equipment

The family of the test site: WTC-GB gas condensing boilers (automat WCM-CPU, software 11.04), a
WCM-KA 3.0 system manager (66.18), WCM-EM 2.1 heating modules (72.03), WCM-FS 2.0 room units
(27.26). Field reference for module #4: a WCM-EM with software 23.05 (third-party scan).

## Date

2026-12-17.

## Not verified (open, in `docs/discoveries.md`)

- No boiler at `38` or `78` and no module at `54` … `57` has been read on a bus; `53` has been
  scanned (third-party), not read.
- Boiler address E (`f3` / `f8`): documented for a cascade without the system manager; no file,
  since the only boiler files in a cascade are the ones read under the system manager, whose
  `PowerDemand` comes from it.
- Automats with other software (`ga12`, `ga315`, `ob`) at `18`, `38`, `78`: the manuals allow them
  in a cascade (P12 = A … E), but their files were established on single boilers at `08`, and they
  carry the status broadcast from `f1`, which in a cascade is the system manager.
- Room units #4 … #8: addresses of the masters documented; no unit #4 read at `1c`, whose file rests on
  circuits 1 to 3; `3c`, `7c`, `fc`, `24` inferred; the contents
  of their files not established.
- Writes of the settings on modules #4 … #8.
- The two passive messages with a new partner address, `PowerDemand` to `33` / `73` and `HcMode`
  from `17` … `1f`, are not replayed by the bench; only the reads are.
