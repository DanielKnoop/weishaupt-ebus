# Changelog

Release history of the Weishaupt / Kromschröder ebusd definitions published from
`aghulas/ebusd-configuration`.

## 4.5.0 (2026-12-24)

4.5.0: nothing public is renamed or removed; every read and write that worked with 4.4.0 still works, and no
write is added. Heating circuit 4 can be read at `1c`, and one value of the WRSol 2.40 on software 2422
becomes public. One hidden hypothesis, `CollectorPowerRaw`, is gone: it is that value.

- **Solar controller WRSol 2.40 (`wrsol` at `fc`, software 2422): `CollectorPower` in kW, read only**, found
  by DanielKnoop ([record](evidence/sol-identification.md)): the hypothesis `CollectorPowerRaw` (h442) of
  4.4.0 is confirmed, in tenths of a kW, from the yield counters of that unit. It takes the name, scale and
  label it has on software 2522. `CollectorPowerRaw` is gone: only a client granted the level
  `NOT_YET_CONFIRMED` could read it. `ErrorBits` (h443) stays a hypothesis. The metadata file no longer has
  `subset_files`: that file now holds every message of the circuit.
- **Heating circuit 4 at the room-unit address `1c` (`1c.w.fs4`, circuit `fs4`), read only**, from the
  readings of guido4096 ([record](evidence/wtc60-sw1200-third-party-log.md)). On a WTC-60 whose circuit 4 has
  no room unit, its heating module answers at `1c`, where ebusd finds it by itself, unlike `53`. Eleven
  messages are available whatever answers: flow setpoint, room setpoint in effect, operating mode, normal,
  setback and frost protection room temperatures, slope, summer / winter changeover, setpoint reduction with
  solar yield, version, and the heat demand the circuit sends. The other messages of a room unit are
  available only where the scan finds no module: none was read at this address, they are those of circuits
  1 to 3 ([record](evidence/larger-cascades.md)).
- **Room units (`fs1`, `fs2`, `fs3`): one shared source.** The three files are compiled from the same parts,
  in `room_inc.tsp`. They hold the same messages as before, in another order. Only the comment of 107 hidden
  WCM-FB reads of `fs2` changes: it no longer says that the value is that of the unit at `35`.

## 4.4.0 (2026-12-24)

4.4.0: nothing is renamed or removed; every read and write that worked with 4.3.0 still works, and no
write is added. One more setting can be read on `fs1`, and two hypotheses join the hidden ones. All three
messages are contributed by DanielKnoop.

- **Remote control WCM-FB (`fs1`): `RoomSensorCorrection`, read only**, contributed by DanielKnoop
  ([pull request](https://github.com/aghulas/ebusd-configuration/pull/6),
  [record](evidence/wcm-fb-sw9634-2026-12-23.md)): correction of the room sensor in tenths of a kelvin, read on
  software 96.34. The file is shared with the room units WCM-FS, which answer 0 on the test installation; that
  they use the setting is not shown.
- **Solar controller WRSol 2.40 (`wrsol` at `fc`, software 2422): two hypotheses, read only**, at the level
  `NOT_YET_CONFIRMED` ([pull request](https://github.com/aghulas/ebusd-configuration/pull/5),
  [record](evidence/sol-identification.md)): `CollectorPowerRaw` (h442) and `ErrorBits` (h443). Both
  answered zero on the one unit read: the unit of the power and the meaning of the bits are open.

## 4.3.0 (2026-12-24)

4.3.0: nothing public is renamed or removed; every read and write that worked with 4.2.0 still works, and no
write is added. 21 more installer settings can be read: thirteen on the WTC-GB, eight on the WTC 15-A
with automat 03.06. There, the places of three existing fields move (below).

- **Gas boiler automat 03.06 (`ga306`): eight more installer settings, read only**, contributed by
  DanielKnoop ([pull request](https://github.com/aghulas/ebusd-configuration/pull/4),
  [record](evidence/wtc15a-sw0306-third-party-reads.md)): `InstallerParameters6` also reads P32, P34, P36
  and P37, `InstallerParameters7` P20, P38, P50 and P53. The requests are unchanged. **The places of the
  existing fields move**: `pumprunonheating` and `dhwswitchdiff` are now the 6th and 7th value of
  `InstallerParameters6` (they were the 2nd and 3rd), `dhwloadtimemax` the 3rd of `InstallerParameters7`
  (it was the only one). Names, types and values are unchanged: only a client of this
  automat that reads by position is concerned.
- **WTC-GB (`bc1` to `bc4`): six more installer settings, read only**
  ([record](evidence/bc-packed-parameters.md)): new messages `InstallerParameters6` (P49 pump control interval,
  P40 continuous run of the pump, P51 hot-water switching difference) and `InstallerParameters7` (P23 frost
  protection, P14 and P15 functions of outputs MFA2 and VA1). No existing message
  changes. Read on two boilers.
- **WTC-GB (`bc1` to `bc4`): seven further installer settings, read only** (same record):
  `InstallerParameters8` (P11 gas type and flue gas damper, P20 outside sensor correction, P43 pump control mode,
  P71 eBUS supply) and `InstallerParameters9` (P13, P16 and P17, functions of MFA1, H1 and H2). With a flue gas
  damper the boiler imposes P13, P16 and P17, so `InstallerParameters9` is available only without one. To know,
  ebusd reads `InstallerParameters8` by itself, about one request every 6 s for the whole bus. Read on two
  boilers, both with a damper.
- **Second byte of `PowerDemand` from a room unit without a cascade manager** (comment only; values unchanged): `03` / `04` is
  the circulation request off / on, daily program included, reported by DanielKnoop over 32 days
  ([record](evidence/wtc15a-sw0306-third-party-reads.md)).
- **`burnerrunning` of the WTC-A `Status`** (comment and label; name and values unchanged): "Burner
  in operation (heating)". One owner of a WTC 15-A (automat 12.00) reports the bit off while the
  burner ran for hot water. "For heating" is the best fit of what is on record, not established.
- **RAM reads of the automat 12.00 (`ga12`, h044 to h055) reported to answer**, by the same owner
  ([record](evidence/wtc15a-sw1200-third-party-reads.md)). They stay at the level
  `NOT_YET_CONFIRMED`: no raw bytes and no panel comparison yet.

## 4.2.0 (2026-12-23)

4.2.0: nothing public is renamed, moved or removed; every read and write that worked with 4.1.0 still
works. 42 read-only messages leave the level `NOT_YET_CONFIRMED` and are now visible to every client:
Home Assistant discovery may offer them as new entities. No write is added.

- **Room units named by heating circuit** (metadata): "Room unit – heating circuit 1" (2, 3) in
  place of "Room unit 1" (2, 3), in the six languages. One WCM-FS 2.0 answers at `35` and `75` for
  circuits 1 and 2, and the former names read as two units. Device keys (`room1` … `room3`) and
  circuits unchanged: a client shows the new names, and Home Assistant keeps its entity IDs.

**The operating mode of the system manager confirmed** (`ka/OperatingMode`, h001), now public, read
only: the vendor's service tool shows "Automatic" for the 11 (`HeatingProgram1`) the device answers. The
other values of the list were seen on a simulated bus only.

**Two hypotheses confirmed**, now public messages, read only: `CurrentStartOptimisation` (`fs1` to
`fs3`, h025), the start optimisation in effect, in minutes, equal to the room-unit display (503,
"Réel" 00:24 h); `FlowDifferential` (`bc1`, `bc2`, h420), P32 in K, equal to the boiler display at the
factory value 4 (no second value read yet).

**Three more hypotheses confirmed**, now public messages, read only: `OutputMFA1State` and
`OutputVAState` (`ka`, h011, h013), states of two outputs of the system manager, equal to the pump bits
of its own broadcast; `ErrorStatus` (`fs1` to `fs3`, h023), fault code of the room unit, seen at 36
during three F36 faults.

**Fourteen settings, read only, now public** (h002 to h005, h014 to h018, h024, h424 to h426, h431). Their
coding was checked in the vendor's service tool, shown and written on a simulated bus (h024 on the
room-unit display), and the devices answered each register at the address of the message:
- modules `em2`, `em3`: `FrostProtectionTemp`, `PumpSpeedMax`, `PumpSpeedMin`, `ScreedDryingDay`,
  `RoomThermostatFunction`, `SolarSetpointReduction`, `RoomInfluenceP`, `Adaptation`,
  `OutsideSensorCorrection`, `PumpSpeedVariant`;
- room units `fs1` to `fs3`: `InputH1Function`, `WTCDelay`, `ScreedDryingFunction`; `fs1`, `fs2`:
  `SwitchOnAdvance`.
Two of them were decoded wrongly at the hypothesis level: `SwitchOnAdvance` is in minutes (it was
divided by 5, 4 in place of 20), and `RoomThermostatFunction` is in K (1.0 is 1 K, 0 day off, -1.0
off). No setting of this list can be written with these definitions.

**Three hypotheses confirmed, now alternate paths** (level `service`, h436 to h438):
`ob/BurnerStartsPair`, `BurnerHoursPair` and `OilConsumptionPair` read both registers of a counter in
one request, so that both halves come from the same moment. The owner of a WTC-OB 18-B (software
05.10) read each pair with the bytes of the two single reads. Read them with
`--accesslevel=service`; at `NOT_YET_CONFIRMED` they are no longer listed.

**Comments**: `PowerDemand` `ukn2` from the cascade manager is two commands in turn, 5 / 6 being the
heating of its direct circuit off / on and 3 / 4 the circulation of the legionella protection
off / on; a room unit sends 0xff, or 3 / 4 seen on buses without a cascade manager;
`OperatingPhase` carries the fault number while the error bit is set (36 and 80 seen). Names, types and positions are unchanged.

**Hypotheses, batch 8** (level `NOT_YET_CONFIRMED`, read only): h439 to h441, three output states of
the heating modules `em2` and `em3`: `MixerPumpPWM` (645, speed of the mixer-circuit pump in %),
`ChargingPump` (83) and `CirculationPump` (100). All answered 0 here with the burners off.

## 4.1.0 (2026-12-22)

4.1.0: nothing established changes and nothing is renamed or removed; every read that worked with
4.0.0 still works, with the same names, values and access levels. New messages are hidden behind
ebusd access levels that an installation does not grant unless its owner asks.

**Alternate paths, level `service` (new).** A proven, read-only second path to a value a public
message already reads now enters at the ebusd access level `service` on every line, naming its
public twin (rule and checks: `docs/hypotheses.md`, "Alternate paths"). 54 messages:
- oil boiler automat (`ob`): the counter registers of burner starts, burner hours and oil
  consumption (thousands and remainder, one message each: the counter is their sum) and the time
  since service, twins `OperatingStatistics1` / `2`, each matched against the panel's i40 to i47
  and i45 on a WTC-OB 18-B with software 05.10; the operating phase (i10) and flame (i32)
  registers, twins the fields of the `Status` broadcast (the only path a client can poll); the
  flow temperature register `0x0c1d`, twin `SupplyTemp`;
- gas boiler automats (`bc1`, `bc2`): the burner hours register (i43), twin `Counters`;
- system manager (`ka`): the 42 hot-water and circulation program slots read at `15`, twins the
  same slots of `em1` (identical on 42 of 42), which stay the public and written path.
The metadata file lists them under a new top-level key `alternates`, never in `messages`:
consumers that do not know the key ignore it (the integration 2.7.0 and the bridge 0.5.2 were
checked against it); nothing to do. To read them: `--accesslevel=service` (with any other level
you use).

**Oil automat statistics confirmed on software 05.10.** A second WTC-OB (18-B, software 05.10)
answered the statistics reads with the same memory layout as the tested 05.20; its service
counter, oil consumption, burner hours and burner starts matched the panel (comments only, three
fixtures).

**Hypotheses, batch 7** (level `NOT_YET_CONFIRMED`): h436 to h438, the oil automat's three counter
pairs (starts, hours, oil) in one grouped register read, so that both halves of a counter come
from the same moment. Each rests on the two proven single reads; the grouped form was answered by
the WCM devices, never yet by a boiler automat. Your raw read on a WTC-OB settles it.

**Hypotheses, batch 6** (level `NOT_YET_CONFIRMED`, seen only by a client granted it): 16
new messages (h420 to h435) from the vendor's register list and the service tool's forms, each
with an answer of the register survey of 2026-11-19 (now versioned, `evidence/register-survey/`):
P32, P34 and P38 of the boiler automat (`bc1`, `bc2`); hot-water switching differential P602
(room units and modules); frost protection, pump speed limits, maximum hot-water charging time,
circulation and hot-water temperature, input H1 function and screed drying day of the modules
(`em2`, `em3`); hot-water setpoint enable, hot-water circuit flag (bit `0x40` of register 104),
legionella start time P607 and presence override of the room units. Four earlier hypotheses
reach more circuits: h021 and h022 (`em2`), h023 (`fs2`), h025 (`fs1`, `fs2`). Nothing established
changes.

## 4.0.0 (2026-12-21; candidates 4.0.0-rc.1 to 4.0.0-rc.4)

4.0.0: breaking, so a major version. The definitions carry ebusd access levels: the installer
settings are written only by a client granted the level `install`, and the hypotheses (read-only
messages whose meaning comes from the vendor service tool alone) are seen only by a client
granted `NOT_YET_CONFIRMED`. Two risk classes of the metadata change sides. Nothing is renamed or
removed; every read that worked with 3.9.0 still works without a level. The test channel
(`weishaupt-test`, pre-releases `weishaupt-<x.y.z>-test.<n>`) ends with this release: none was
published, and its hypotheses are here at the level. Built with the library
`v0.31.0-weishaupt.4` of the `ebus-typespec` fork (from 4.0.0-rc.4): `v0.31.0-weishaupt.3` and
the three-bit field type `BI0_3`, emitted as ebusd's `BI0:3`.

The Home Assistant integration up to 2.6.0 and the MQTT bridge up to 0.4.7 accept definitions
below 4.0 only. The add-on Weishaupt2MQTT 0.6.0 (bridge 0.5.0) was the first to grant its ebusd
`install` and accept 4.x; with this release, the add-on 0.7.0 (bridge 0.5.1) runs 4.0.0 as its
stable set and the integration 2.7.0 accepts it and carries its metadata.

What a user or client must change:

| With 3.9.0 | From 4.0.0 | Who |
|---|---|---|
| any ebusd client writes the installer settings | ebusd started with `--accesslevel=install` (or an ACL granting `install`); without it `find -w` and `write` answer `ERR: element not found` for these 41 write lines and nothing is sent, by name or as `write -h` | plain ebusd, the ebusd add-on, the MQTT bridge's ebusd |
| Home Assistant discovery of ebusd (`mqtt-hassio.cfg`) announces the write lines once `filter-direction` takes `w` | it also needs `filter-level` to take `install` (`^$\|install`); the stock `filter-level = ^$` leaves the installer settings read only | stock ebusd with MQTT discovery |
| holiday dates and level (`Holiday*` of `fs1`–`fs3`) are risk `regulation`: the bridge writes them on `<circuit>/installer/set`, behind its installer switch and a confirmation | risk `comfort`: written on `<circuit>/set`; the bridge refuses the installer topic for them | MQTT bridge, Home Assistant integration, automations that write holidays |
| `ka/DHWSetpoint` is risk `comfort`, written on `ka/set` | risk `regulation` and level `install`: behind the installer switch, on `ka/installer/set` with a confirmation | MQTT bridge, Home Assistant integration |
| the hypotheses are on the test channel only | in the release, at `NOT_YET_CONFIRMED`: no client sees them unless granted that level | anyone who wants to check one against a panel |

- **Installer settings at level `install` (breaking).** The settings the room unit, the heating
  module and the system manager show only on their installer level (menu key held 3 s; manuals
  83277504 p. 30 and 34, 83258404) have their write line at the ebusd level `install`: the 17
  writes of `ka` (with `DHWSetpoint`), `SupplyMaxTemp` and `SupplyMinTemp` of `em1`–`em3` and
  `fs1`–`fs3`, and `BoilerMCBoostTemp`, `ControlVariation`, `FrostProtectionLimitTemp` and
  `SwitchOnRuntime` of `fs1`–`fs3`: 41 write lines. Their read lines carry no level, so every
  reading is unchanged. The settings of the user level (slope, room frost protection, summer /
  winter changeover, holidays, date and time) keep no level. Measured on the test bench with
  stock `ebusd 26.1` and the fork's build: without a level, `find -w` and `write` of
  `ka/SupplyMaxTemp` give `ERR: element not found` and no telegram; with `install` the write is
  sent; the user-level writes are sent in both cases.
- **Risk classes follow the panels' levels (metadata).** The holiday dates and level of
  `fs1`–`fs3` (P141, P142 on the user level) are `comfort`; the system manager's hot-water
  setpoint `ka/DHWSetpoint` (installer level) is `regulation`. Same registers and bytes.
- **Room units: one holiday period for heating circuits 1 and 2 (metadata, from 4.0.0-rc.2).** The
  room unit of circuits 1 and 2 answers at 35 and 75 and keeps one holiday period: writes from
  `ff` to 35 were read at 75 13 s later with no write to 75, and a write to 75 moved 35; the
  unit at `f5` (`fs3`) kept its own period (`evidence/room-units-shared-store.md`). The six date
  messages of `fs2` (`HolidayStartDay` … `HolidayEndYear`) now carry `shared_with = "fs1/{name}"`
  and no write conditions, so that a client shows one period and writes it on `fs1`. The CSV is
  unchanged (a write at 75 still lands in the same store); `fs2/HolidayTempLevel` keeps its
  write. A client that offered the `fs2` dates as settings shows them read only, as copies of
  `fs1` (the integration's six `room_unit_2_holiday_*` number entities go).
- **WTC 15-A with automat software 03.06 (new file, from 4.0.0-rc.3).** `08.w.ga306.SW0306`,
  circuit `ga306`, read only, for the gas automat that scans with software 0306 and hardware 0301,
  in place of upstream's `08..hc`; its reads go to the automat's second participant `f6`, where
  they were read. Three memory reads, each the request a WTC 15-A
  owner sent, every field compared with the panel by a change made there and restored
  (`evidence/wtc15a-sw0306-third-party-reads.md`, third-party data): `InstallerParameters6` (P31
  maximum flow temperature at `0x17`, P41 pump run-on in `0x1f`, P51 hot-water switching
  difference in `0x22`, shown as the panel shows it, -3 to -10 K; from 4.0.0-rc.4 read from the
  three bits the automat's table masks, `BI0:3`, bits 3 to 7 no longer read),
  `InstallerParameters7` (P52 maximum hot-water load time at `0x27`), `Counters` (I40 burner starts and I41 burner hours,
  both since a reset). No status broadcast of that software is on record, so the file has none.
  Same device in the metadata as the other WTC-A automats.
- **Hypotheses at level `NOT_YET_CONFIRMED`.** 41 read-only messages (records h001 to h025 of
  `hypotheses/test-channel.toml`) whose meaning comes from the vendor service tool's forms, each
  answered on the bus through ebusd, none established by a display comparison: on `ka` the
  operating mode, the buffer temperatures, the N1 voltage and current, the states of H1,
  MFA 1, MFA 2 and VA; on `em2` / `em3` the room thermostat function, the setpoint reduction with
  solar yield, room influence P, adaptation, the outside sensor correction, the pump speed
  variant, mixer opening and closing (and on `em3` the switched output and the module's outside
  sensor input); on the room units the input H1 function, the WTC delay, the screed drying
  function, the fault code, the switch-on advance and the current start optimisation. Every line
  of each carries `NOT_YET_CONFIRMED`, as upstream's unconfirmed definitions do: ebusd hides them
  from `find`, `read`, MQTT and Home Assistant discovery unless the client is granted that level.
  The metadata marks each `status: "hypothesis"` with what to compare on the panel; value labels
  are provisional. A confirmed one loses the level in a later release, a refuted one is removed.
  Also at the level, on `bc1`–`bc4` (software 1104): five memory reads (`50 00`) of the WTC-GB
  automat R5 (records h026 to h030), named by the vendor tool's symbol table and answered by both
  test boilers: the hot-water demand and heating release bits, the current fault code, the
  hot-water temperature, and the manufacturer settings (S codes, EEPROM 0x02 to 0x17, raw).
  And, never read anywhere, on the older gas automats `ga315` (software 03.15) and `ga12`
  (12.00): 25 RAM bytes of the vendor tool's boiler window (records h031 to h055): inputs H1,
  H2 and flame, gas valves, pump, outputs MFA and VA, ignition, demand and release bits,
  outside, flue gas, flow and buffer temperatures. No installation of ours has these automats;
  the only ground is the vendor's symbol files and the automats' answers to established `50 00`
  reads of their EEPROM. **Owners of a WTC with automat 03.xx or 12.xx: please grant the level,
  compare with the display, and send what you see through the add-on 0.6.0 GitHub report.**
- **Remote controls WCM-FB (software 26xx) get reads of their own.** They scan with hardware
  `0000`: the room-unit files `35.w.fs1` / `75.w.fs2`, which ebusd loads for them as before, add
  120 hidden reads each under `Fb` names in the service form `09 02`, at `NOT_YET_CONFIRMED`
  (records h300 to h419), on the condition that the scan answer gives that hardware. Up to
  4.0.0-rc.3 these reads came in two files of their own, `35.w.fs1.HW0000` / `75.w.fs2.HW0000`;
  from 4.0.0-rc.4 they are conditional lines of the room-unit files, the reads unchanged. Every other
  message is unchanged (a remote control sees what it saw before). **No remote control has ever answered
  these reads:** they rest on the vendor tool's remote-control form, on a third-party note that
  26xx units are read with `09 02`, and on FS 2.0 room units answering `09 02` like `50 22`. FS 2.0
  units (hardware `ffff`) load the same files and never list these reads. **Owners of a WCM-FB:
  please grant the level and send what it reads through the add-on 0.6.0 GitHub report.**
- **Metadata: two optional keys** (schema still 1, `docs/companion-contract.md`): `write.level`
  (`install`) on a write line that carries it, and the message's `level`
  (`NOT_YET_CONFIRMED`) on a hypothesis. The published `hypothesis` object names what it reads:
  `register`, or for a memory read `memory` (`area`, `address`, `length`, `mask`).
- **Polish and Italian.** Two more archives, `-pl` and `-it`, with the comments in Polish and
  Italian (`src/pl.yaml`, `src/it.yaml` on the integration branch), and every label of the
  metadata in both: `languages` is `["en", "fr", "de", "nl", "pl", "it"]`, `status.languages`
  gives both as `proposed`. Written by the project in ordinary heating vocabulary: no Polish or
  Italian edition of the vendor's manuals was read and no Polish- or Italian-speaking reader has
  checked them yet; the terms are in `evidence/terms.md`. Compatible for clients: a client shows
  English where it has no text of its own in a language (the integration up to 2.6.0 knows en,
  fr, de and nl; the bridge names its topics in English).

## 3.9.0 (2026-12-19)

3.9.0: compatible with 3.8.0, with one rename. 27 read-only messages are added (17 names) on the
system manager, the room units, the heating modules and the WRSol, each read on the bus through
ebusd; one message is renamed (`ErrorId` → `HistorySelector`, with `renamed_from`); two write
ranges change, and the room units' frost protection limit reads "off". Nothing is removed or
moved. Same library as 3.8.0 (`v0.31.0-weishaupt.3`).

- **Room units: the holiday years can be written.** `HolidayStartYear` and `HolidayEndYear`
  (registers 285 and 288 of `fs1`, `fs2`, `fs3`) get the range 0 to 99: the year on two digits,
  0 = no period. They had write conditions but no range, so no client offered them. Writes of
  24 and 0 read back on the three units (`holiday-dates`, 2026-11-19); the meaning from a
  period entered on the unit and the vendor service tool (`on-site-displays-2026-11-29`,
  section 8).
- **System manager: the calorifier switching differential stops at 7 K.** `ka/CalorifierSwitchDiff`
  was 1 to 20 K; it is 1 to 7 K, the vendor service tool's own range: on the simulator it refused
  8.0 K with a dialog reading "1-7K" and sent nothing, and its writes of 2.5 and 2.0 K carried the
  definition's value bytes (`vendor-tool-write-tests-2026-12-19`, W3). A client that wrote above
  7 K is refused from 3.9.0 on; the bytes and the lower bound do not change.
- **Room units: the frost protection limit reads "off".** The vendor service tool lists "off"
  below 0 °C for `FrostProtectionLimitTemp` (register 702, P502, of `fs1`, `fs2`, `fs3`) and
  stores it as +1.0 °C: its write of "off" sent `be 02 0a 00` and nothing else, and its read
  answered `0a 00` with the field showing "Off" (simulator, W2 steps 3 and 4). Up to 3.8.0 the
  read line's range (-20 to 0) made ebusd refuse that answer, so a unit set to "off" gave no
  value. From 3.9.0 the read line takes -20 to 1 (stock and fork ebusd decode 1.0), the write
  line keeps -20 to 0, and the metadata says `off = 1.0`, a new optional key (schema still 1;
  `docs/companion-contract.md`): a client shows "off" for that reading and does not write it
  (`frost-limit-off`).
- **System manager and room units: register 2970 is the history selector.** `ErrorId` of `em1`,
  `fs1`, `fs2` and `fs3` is renamed `HistorySelector` (`renamed_from` in the metadata; label
  "History selector (entry shown)"). The vendor service tool's History tab writes it 0 to 9 as
  soon as the tab is shown and leaves it at 9 (simulator, W5): a read gives the position the
  history was last browsed to, not a fault. Still read only; register and bytes do not change
  (`em1-fault-log`). MQTT topics and entities named after `ErrorId` change name.
- **WRSol: average pump speed and collector power.** `wrsol/CollectorPumpAverageSpeed` (%, 0 to
  100) at `0xf53e` and `wrsol/CollectorPower` (kW) at `0xf542` on the WRSol 2.0
  (`tem/15..wrsol.SW2522`), read with `09 00` next to the controller's display: 287, 298, 317,
  325 beside 29, 30, 32, 33 %, and 9, 8, 7 beside 0.9, 0.8, 0.7 kW, both in tenths
  (`ThomasPietrzak`, `sol-identification`). The average speed also on the WRSol 2.40
  (`tem/fc..wrsol.SW2422`, `0xf532`, from the vendor's map, not read on a 2.40); the collector
  power not there, its scale on 2.40 being open. Labels proposed: "Solar pump average speed" /
  "Vitesse moyenne pompe solaire" / "Mittlere Drehzahl Solarpumpe" / "Gemiddeld toerental
  zonnepomp", "Collector power" / "Puissance capteurs" / "Kollektorleistung" /
  "Collectorvermogen".

- **Room units: reduced operation and building construction.** `ReducedOperation` (register
  306, parameter 501: `Antifreeze` / `Setback`) and `BuildingConstruction` (register 296,
  parameter 504: `Heavy` / `Light`) on `fs1` and `fs3`. Which register holds which parameter
  comes from the vendor service tool's room-unit forms; every unit read so far answers 1
  (`Setback`, `Light`). Labels accepted: "Reduced operation" / "Fonctionnement en réduit" /
  "Absenkart" / "Verlaagde werking", "Building construction" / "Type de construction" /
  "Bauweise" / "Bouwwijze". `Heavy` / `Light` rest on the tool's code alone until a reading of
  parameter 504 on the room unit's display.
- **The settings the vendor tool reads on its screens**, read through ebusd with the tool's own
  `09 02` in two read-only windows on 2026-12-18 and 2026-12-19 (where also read with the
  definitions' `50 22`, the answers are equal):
  - system manager `ka`: `DHWMaxTemp` (385), `DHWMaxLoad` (5106), `OutputMFA1Function`,
    `OutputMFA2Function`, `OutputVAFunction`, `InputH1Function`, `InputN1Signal`,
    `SequenceChange`;
  - heating modules `em2` and `em3`: `NormalSupplyTemp` (297), `SetbackSupplyTemp` (298),
    `ReducedOperation` (306), `PumpControl` (857), `SolarYieldHC` (1710);
  - room units: `RoomSensorConfig` on `fs1` and `fs3`, `ReducedOperation` on `fs2`.

  Labels of these are proposed (French, German, Dutch), not yet accepted; a reading on a panel
  can still change a name or a value list.

## 3.8.0 (2026-12-18)

3.8.0: compatible with 3.7.0. Nothing is renamed, removed or moved; two messages are added, the
oil automat gets its own list of warning and fault codes, and one comment changes. Same library
as 3.7.0 (`v0.31.0-weishaupt.3`).

- **WRSol: the solar pump speed.** New message `wrsol/CollectorPumpSpeed` (%, read only), in both
  WRSol files: at `0xf53c` on the WRSol 2.0 (`tem/15..wrsol.SW2522`), read with `09 00` next to
  the pump speed PS on the controller's main screen while the pump started (40.0, 60.4 … 100.0,
  then 40.0 and 0.0; `ThomasPietrzak`); at `0xf530` on the WRSol 2.40 (`tem/fc..wrsol.SW2422`),
  from the vendor's RAM map at the same shift as the other values of that file, not read on a
  2.40 yet. Label "Solar pump speed" / "Vitesse pompe solaire" / "Drehzahl Solarpumpe" /
  "Toerental zonnepomp".
- **WTC-OB: warning and fault codes of the oil automat.** The fault history of `08.w.ob` gives a
  number and a letter; the metadata now says what the number means: list `wtc-ob-faults` (scheme
  `wtc-ob`, 55 numbers, from the oil boiler manual 83314005, chapters 10.3 and 10.4), on the field
  `number` of `ob/FaultHistoryEntry1`–`16`. Do not look an oil code up in the gas list
  `wtc-gb-faults`: F30, W35, F37, F38, F41, F47 and F55 mean other things there. Metadata only,
  the CSV does not change. A client that does not know the scheme shows the number without a
  label, as before.
- **WTC-OB: service counter and burner hours are two counters.** A WTC-OB 18-B H-O (automat
  05.20) read the service counter at 903 and the burner hours at 3661 (`EOSSCHFRE`); the 35-B had
  shown 340 for both. Only the comment of `ob/ServiceCounter` changes.

## 3.7.0 (2026-12-18)

3.7.0: a WRSol file is added, and every WRSol message moves to a new circuit, two of them under
new names. **Not compatible with 3.6.0 for clients of the WRSol 2.0** (below). Elsewhere nothing
is renamed, removed or moved: the WTC-A automats 12.00 and 03.15 gain read-only messages of their
own, the room units and modules gain value 20 of their operating mode and 13 vendor codes, and
some messages gain comments. Builds with the library `v0.31.0-weishaupt.3` of the `ebus-typespec`
fork (bit ranges `BI0:4`, `BI4:2`).

- **WRSol owners: every `sol/...` message is now `wrsol/...`, and the two tank values have new
  names.** The file `tem/15..sol.SW2522` becomes `tem/15..wrsol.SW2522`, circuit `wrsol`:

  | Up to 3.6.x | From 3.7.0 |
  |---|---|
  | `sol/BufferTopTemp` | `wrsol/StorageTopTemp` |
  | `sol/BufferBottomTemp` | `wrsol/StorageBottomTemp` |
  | `sol/CollectorTemp`, `sol/CollectorMaxTemp`, `sol/YieldPartial`, `sol/YieldTotal`, `sol/CollectorPumpHours` | the same names under `wrsol/` |

  Requests (`09 00` at the same addresses) and values are unchanged. **Why the circuit:** a
  Kromschröder WCM-SOL solar module also exists and answers at the same address `15`; `sol` did
  not say which device it is, `wrsol` does (a future WCM-SOL file will have its own circuit).
  **Why the tank names:** they are the storage tank's sensors TSO / TSU, not the buffer tank's
  TPO / TPU as 3.4.0 assumed. Three sources agree: the vendor's RAM map (TSO / TSU, the buffer
  at other addresses), the WRSol 2.0 manual 83258305 (p. 10: hydraulic variant 54 has TSO and
  TSU and no buffer sensor; p. 37: variant 54 is the multifunction energy store WES), and the
  controller's display on the unit the file was built on (variant 54, "lower tank temperature"
  on the main screen; `ThomasPietrzak`, `aghulas/weishaupt-ebus#8`). Comments: "storage tank
  temperature, top (sensor TSO; on hydraulic variant 54 the WES energy store)", the same for
  the bottom with TSU. **What to do:** every metadata entry of `wrsol` carries `renamed_from`
  with its 3.6.x key (`sol/BufferTopTemp`, `sol/CollectorTemp`, …), so an integration that
  follows `renamed_from` moves the entities and keeps their history. A client that reads the
  old names directly must switch: the ebusd MQTT topics move from `ebusd/sol/<name>` to
  `ebusd/wrsol/<name>`, an ebusd poll names `wrsol`, and an automation or dashboard on a `sol`
  topic or entity must follow. Labels of the five other values are unchanged; the tank labels
  accepted by the owner on 2026-12-18: "Storage tank top / bottom temperature", "Température
  haut / bas ballon", "Speichertemperatur oben / unten", "Temperatuur opslagvat boven / onder".

- **WRSol solar controller at internal version 2.40: `tem/fc..wrsol.SW2422`, from a vendor
  document, not yet read on such a unit.** The controller answers the scan at `fc` (master `f7`)
  with `TEM;WRSol;2422;1112` (two units on record, DanielKnoop and kneschi2). The file holds the
  seven values of `tem/15..wrsol.SW2522` under the same names and circuit, read only, with `09 00`, at the
  addresses the vendor document "Implementierte eBUS-Befehle der Weishaupt-Geräte" (2007,
  chapter 11) gives for internal version 2.40: tank top and bottom `0xf484` / `0xf488`,
  collector `0xf51c`, partial and total yield `0xf53a` / `0xf53e`, solar pump hours `0xf540`,
  collector maximum `0xf58a`. Each of the seven 2522 values read next to the display sits in
  that map with the same meaning, at a constant shift (`0x0c` in the `0xf5xx` range, 6 for the
  tank pair), and the two published files for software 2422 use the same addresses. No unit
  with software 2422 has been read next to its display yet. The vendor names the tank pair TSO /
  TSU (storage tank); the file uses the new names `StorageTopTemp` / `StorageBottomTemp` and
  the comments of the 2522 file ([record](evidence/sol-identification.md), "Vendor RAM map",
  "Naming" and "Software 2422 file").
- **Metadata:** the 2422 file has circuit `wrsol` too, the same message names and comments, so
  the same entries and labels cover it; the device `solar` lists `wrsol` at `15`
  (`15..wrsol.SW2522`) and at `fc` (`fc..wrsol.SW2422`). A message keeps the `address` of the 2522
  file (`15`): a consumer that needs the address of a WRSol message takes it from the device's
  circuit whose address answered on the bus (WRSol messages are read only; clients read them by
  circuit and name). The two tank comment strings replace the buffer ones in fr, de and nl.
- **Gas boilers with automat software 12.00 (`ga12`): P34, P11 and P43 read from memory.**
  `InstallerParameters2` (`50 00`, `dd b2 19`, twelve bytes from EEPROM `0x19`), read only:
  `BurnerBlockingTime` (P34, low nibble of `0x19`, minutes), `GasType` (P11, bits 4–5 of `0x19`:
  liquefied gas, natural gas, natural gas with flue-gas damper) and `PumpLoadMax` (P43, `0x21`,
  %). P34 changed with the panel in the memory dumps of one WTC 45-A; P11 and P43 rest on the
  vendor tool's table for that software (`0012366`), which places every changed byte of those
  dumps right, and one unchanged value each. The request has not been seen answered by a 12.00
  automat. P36, P37 and P38 are not in this message: their scale (0.390625 per step plus 0.39) has
  no integer divisor in ebusd; they are read in a message of their own
  ([record](evidence/wtc45a-third-party-data.md), last section).
- **Metadata:** one entry, "Burner lock, gas type and pump", with "Burner short-cycle lock (P34)"
  and "Maximum pump speed (P43)" as accepted for the oil and 03.15 files; "Gas type (P11)", its three
  values and the entry label accepted by the owner (2026-12-18).
- **Gas boilers of the WTC-A series: the boiler ratings P36, P37 (and P38 on `ga12`) read from
  memory, as the display shows them.** `ga12/InstallerParameters3` (`50 00`, `54 82 1c`: P36
  `LoadMin` at EEPROM `0x1c`, P37 `LoadMaxHeating` at `0x1e`, P38 `LoadMaxDHW` at `0x24`) and
  `ga315/InstallerParameters5` (`98 22 1c`: P36, P37), read only; no existing message changes.
  The automat stores a rating as raw × 0.390625 + 0.39 %, a scale with no integer divisor in
  ebusd, so the fields take a value list that names each of the 256 raw values: by its whole
  percent where the panel sets it (the panel stores percent × 2.55 rounded down: `252` → `99`),
  by the vendor formula to one decimal elsewhere (`253` → `99.2`). The value is the name, as
  text; in the metadata each name is labelled by its number (decimal comma in fr, de, nl), under
an entry "Boiler ratings" (« Puissances de la chaudière »). On the
  WTC 25-A both equalled the display (32 and 60 %); on the WTC 45-A P37 followed a change on the
  panel (100 → 99 %), P36 and P38 rest on the vendor table. None of the three requests has been
  seen answered yet ([record](evidence/vendor-tool-against-new-data.md), section 7;
  [record](evidence/second-installation-ebus2mqtt.md), section 7).
- **Room unit's `50 14` (`HcMode`), comments only:** the room temperature is truncated to whole
  degrees; byte 6, from a WCM-FS without a system manager, is twice the hot-water setpoint in
  force (`ff` where `50` answers); byte 0 bit 4 a comfort-period candidate. Fields unchanged
  ([record](evidence/wtc15a-sw0315-third-party-data.md), section 3).
- **Status of the gas WTC-A (`GasAStatus`), comments only:** byte 3 bit `02` (`Ukn3_2`) is set
  on single boilers except after a restart of the room unit and once with burner and pump off;
  bit `20` (`Ukn3_6`) was never set without a system manager. On a WTC-GB both follow the
  manager's demand. Meanings not established; fields unchanged.
- **Fixtures and bench:** seven status broadcasts of a WTC 15-A with automat 03.15, and a bench
  profile `wtc15a-0315-fs` (WCM-FS, no system manager).
- **Room units and modules: 13 vendor codes from the vendor service tool's form, metadata
  only.** `fs1` `SupplyMaxTemp` P422 and `BoilerMCBoostTemp` P424; `fs2`, `em2` `SupplyMaxTemp`
  P462 and `SupplyMinTemp` P461; `fs3`, `em3` `GradientCurve` P117 and
  `SummerWinterChangeOverTemp` P119; `fs1`, `fs3`, `em3` `OperatingMode` P111. Each is the number
  the tool's room-unit form (`TfrmWCMFS20`, room-unit software 27xx) prints beside the register,
  where the manual 83277504 prints the same number for the same setting; none was read on a
  screen (owner's decision of 2026-12-18, a change of the display-pass rule for these codes).
  The open list drops from 24 to 11 messages; `DHWLoadingPriority` of `fs1` / `fs2`,
  `fs3/HeatingCircuitType` and `OperatingMode` of `fs2` / `em2` wait for a screen. No message or
  field changes ([record](evidence/vendor-codes.md), "Codes of the service tool form").
- **Operating mode 20 named.** `OperatingMode` of the room units and heating modules (`12 01`,
  register 274, read only) names value 20 `BoilerStandby`, "Boiler standby (WTC)" (« Veille
  chaudière (WTC) »). From the vendor service tool's system-manager list and a third party's
  name on a heat-pump room unit (software 8002); outside the range of the gateway manual for
  these devices and never read on this project's bus, so it only names a 20 if one is sent.
  The other values and the message are unchanged ([record](evidence/operating-mode.md)).

## 3.6.0 (2026-12-18)

3.6.0 rather than 3.5.1: two messages and two metadata entries are added, new content a client
sees. Compatible with 3.5.0: no existing message or field is renamed, removed or changed.

- **Gas boilers with automat software 03.15 (`ga315`): P31 and P41 read from memory.**
  `InstallerParameters0` (`50 00`, `23 32 17`, field `SupplyMaxTemp`, P31 at EEPROM `0x17`) and
  `InstallerParameters4` (`a7 02 1f`, field `PumpRunOnHeating`, P41 in the low six bits of
  `0x1f`), read only; `InstallerParameters` keeps exactly its fields of 3.5.0.
  On one WTC 25-A both equal the display (44 °C, 3 min), placed by the vendor tool's table, whose
  two check bytes of the block (`0x3c`, `0x43`) the same unit's EEPROM dump confirms. The requests
  `23 32 17` and `a7 02 1f` have not been seen answered yet. On that installation P31 is moved
  several times a day by a room-led control. P36 and P37 equal the display too but are left out: their scale has
  no integer divisor in ebusd. EEPROM dump and display values given by `turbolooser` on
  `aghulas/weishaupt-ebus#1` ([record](evidence/second-installation-ebus2mqtt.md), section 7).
- **Metadata:** two entries, "Maximum flow temperature (P31)" and "Pump run-on, heating (P41)",
  with the labels already accepted for the WTC 45-A file (`ga12`).

## 3.5.0 (2026-12-18)

3.5.0 rather than 3.4.1: two messages and two metadata entries are added, new content a client
sees. Compatible with 3.4.0: no message or field renamed or removed.

- **`HcMode` (`50 14`) of the heating modules: the room unit's setpoint and room temperature
  are read one byte later.** The master part is a flag byte, a byte not interpreted, the flow
  setpoint in whole degrees then 1/256, the room temperature in signed whole degrees, a flag
  byte and a byte not interpreted. Up to 3.4.0 bytes 1–2 and 3–4 were read as two `D2B`: the
  setpoint came out truncated to whole degrees and the room temperature carried the setpoint's
  fraction (a room unit without room temperature gave −99.2 to −99.9 in place of −100). On the
  test site's three room units the fraction byte equals the tenth of each unit's own
  `SupplyHCSetTemp` register read in the same snapshot. Field names are unchanged, and
  `absent_below` of `roomtemp` stays, so clients keep working. Spotted by `Acemach1ne` on
  `aghulas/ebusd-configuration#3` and checked against this project's own reads
  ([record](evidence/hcmode-layout.md)).

- **Gas boilers with automat software 03.15 (`ga315`): P20 and P30 read from memory too.**
  `InstallerParameters2` (`50 00`, `e3 b2 27`, field `OutsideTempCorrection`, P20 at EEPROM
  `0x2e`) and `InstallerParameters3` (`f7 b2 33`, field `SupplyMinTemp`, P30 at `0x37`), read
  only, next to the display slot reads `OutsideTempCorrection` and `SupplyMinTemp` that read the
  same parameters. On one WTC 25-A both bytes equal the display and the slot reads (−1 K,
  41 °C), the bytes the vendor tool's table predicted; the other 22 bytes of the two blocks stay
  unnamed. Third-party data given by `turbolooser` on `aghulas/weishaupt-ebus#1`
  ([record](evidence/second-installation-ebus2mqtt.md), section 7).
- **Metadata:** two entries under the WTC-A device, menu "specialist", labels "Outside sensor
  correction (P20, EEPROM)" and "Minimum flow temperature (P30, EEPROM)" in four languages,
  accepted by the owner on 2026-12-18. Clients show them once they bundle the new metadata.

## 3.4.0 (2026-12-17)

3.4.0 rather than 3.3.1: a file and a metadata device type are added, new content a client sees.
Compatible with 3.3.0: no message renamed or removed, and an installation without a WRSol at `15`
loads exactly what it loaded before.

- **WRSol 2.0 solar controller (`tem/15..sol.SW2522`, circuit `sol`).** Seven values, read only,
  with service `09 00` (the controller gives zeros to `09 02`): buffer top and bottom, collector,
  collector maximum (reset at midnight, manual 83258305 p. 57), partial and total yield, collector
  pump hours. Each was read with `read -f` next to the controller's display, which showed the
  same values; reported by `ThomasPietrzak` on `aghulas/weishaupt-ebus#8`
  ([record](evidence/sol-identification.md)). Pump speed and collector power are not placed yet:
  their display values (1 %, 0.0 kW) match too many bytes; a read with the pump running would.
- **Metadata:** device type `solar` ("Solar controller WRSol" / "Régulation solaire WRSol"), one
  menu, seven entries; labels accepted by the owner of the project on 2026-12-17. Clients show
  the device once they bundle the 3.4.0 metadata.

## 3.3.0 (2026-12-17)

3.3.0 rather than 3.2.4: seven files and nine circuits are added, and the metadata gains seven
devices (`boiler3`, `boiler4`, `module4` to `module8`). That is new content a client sees, the
way 3.1.0 added the WTC-A files, not a correction. Compatible with 3.2.3: no message renamed or
removed, and an installation without the new addresses loads exactly what it loaded before. The
new device labels follow the accepted ones ("Boiler 3", "Heating module 4", …) and were accepted
by the owner of the project on 2026-12-17. Clients, as read in their sources: the bridge Weishaupt2MQTT
(main `44b73b8`) takes the boiler circuits it never writes from the metadata's device types, so
`bc3` and `bc4` are covered; its "Boiler cascade" view watches `bc1` and `bc2` only, and shows
boilers C and D only as devices. The Home Assistant integration builds its entities per device
type (`boiler`, `module`); no list of circuit names was found in it.

- **Boilers C and D of a cascade (`38.w.bc3.SW1104`, `78.w.bc4.SW1104`).** The system manager
  drives up to four boilers, addresses A to D; the vendor's manuals give their masters (`03`,
  `13`, `33`, `73`) and its service tool names them by the slaves `08`, `18`, `38`, `78`. The two
  files are those of boiler 2, loaded only for an automat with software 1104 at `38` / `78`; the
  heat demand of the cascade manager is addressed to `33` / `73`
  ([record](evidence/larger-cascades.md)).
- **Heating modules EM#4 to EM#8 (`53.w.em4` … `57.w.em8`).** A module is set to #2 … #8 on its
  address switch; the manuals place #2 … #8 at `51` … `57`, each with the room unit of the same
  number (masters `70`, `f0`, `17`, `37`, `77`, `f7`, `1f`). A module at `53` was seen in a
  third-party scan. The files are those of module 3, with the settings read only: no write was
  tried on these module numbers.
- **Not read on a bus.** No device at `38`, `78` or `54` … `57` has been read, and `53` only
  scanned; the requests are the ones read on boilers 1 and 2 and modules 2 and 3, which do not
  depend on the bus address. The test bench runs an installation with all of them
  (`four-wtc-gb-manager-seven-em`).
- **Not covered:** a fifth boiler (address E, `f8`), documented only without a system manager;
  automats with other software in a cascade; room units #4 to #8.

## 3.2.3 (2026-12-17)

Compatible with 3.2.2: no message added, renamed or removed; two requests corrected. No client
has to change: the metadata of the two messages is the same (no entry changes in
`weishaupt-metadata-3.2.3.json` besides the version); the Home Assistant integration and the
bridge / add-on Weishaupt2MQTT read the right values once they vendor 3.2.3.

- **Gas boilers with automat software 03.15 (`08.w.ga315.SW0315`): `SupplyMinTemp` (P30) and
  `OutsideTempCorrection` (P20) read the right slot.** From 3.1.0 to 3.2.2 both sent two data
  bytes, `01` and the slot, where the automat takes one, the slot: the `01` of the telegrams they
  were built from is the length byte. A second WTC 25-A answered that request with
  `06 30 ff 49 0b 00 00` for both, shown as `-` for P30 and −1 for P20, while the same slots
  read with one byte gave 8 and 0, its display values
  ([record](evidence/wtc25a-sw0315-third-party-reads.md), section 8). The IDs are `1e` and `14`;
  both messages now rest on two boilers. The fixtures had copied the same `01`; the release
  check now compares the whole request a message sends, length byte included, with the request
  its record writes out.

## 3.2.2 (2026-12-17)

Compatible with 3.2.1. One file removed, which no installation ever loaded: nothing changes for
a running ebusd. No client has to change: the Home Assistant integration and the bridge / add-on
Weishaupt2MQTT never saw the WRSol file (no metadata entry, no translation, no fixture), and
since ebusd refused it, the messages it loads are the same with 3.2.1 and 3.2.2.

- **WRSol solar controller: `tem/15..sol.SW2522` removed (no `tem/` folder any more).** The file
  of 3.1.0 to 3.2.1 held only the identification read (`07 04`). ebusd adds that read itself for
  every address it scans, before it loads the file the scan selects, so it refused the file on
  every installation (`tem/15..sol.SW2522.csv:3: ERR: duplicate entry, duplicate ID`, reported
  from a WRSol 2.0 with 3.1.0 and reproduced with stock ebusd 26.1 on 3.2.1). The scan result
  still names the controller; no value of it is defined yet
  ([record](evidence/sol-identification.md)). `--checkconfig` scans nothing and had accepted
  the file; the release check now loads every file outside the boiler folder with its own scan
  answer, and refuses an identification read in a per-device file.

## 3.2.1 (2026-12-17)

Compatible with 3.2.0: two messages added on each gas boiler (`Inputs`, `Outputs`), nothing
renamed or removed; one range changed (`DeCoupleMinTemp`). No client has to change: the Home
Assistant integration and the bridge / add-on Weishaupt2MQTT keep working with 3.2.1 as they
are. They pick up the new range and the two new messages (not polled by default, read on
demand) only once they vendor 3.2.1; until then they keep the 3.2.0 range and messages. When
they do, the add-on goes first or with the integration, not after it: an integration on 3.2.1
over an ebusd still loading 3.2.0 lists the four new messages as missing in its "definitions
mismatch" repair, and its own bounds would offer `DeCoupleMinTemp` values the add-on's write
guard, still on 0 to 50, refuses.

- **Gas boilers WTC-GB (`bc1`, `bc2`): input and output bits, read only, `Inputs` (RAM `0x27`)
  and `Outputs` (RAM `0x2b`).** The bytes the vendor tool plots as inputs and outputs in its graph
  window, one bit per field. Named from a start, a run and a stop of a burner read byte by byte
  (2026-12-17, [record](evidence/automat-statistics-inventory.md), sections 5 and 6): air pressure
  switch and flame; the gas valve group (three bits that switch together, not told
  apart), the ignition and MFA1. The other bits keep a neutral name (`ukn…`) and are not shown;
  the bit order of the tool's own table proved wrong and is not used. Not polled by default
  (diagnostic). One-item requests already seen on the bus; the tool's own grouped request is
  longer than a stock ebusd accepts. Labels accepted by the owner on 2026-12-17
  ([terms](evidence/terms.md)).
- **System manager: `DeCoupleMinTemp` (parameter 552) is 8.0 to 78.0 °C, step 0.5, in place of
  0 to 50.** The range is the manual's (83258404 p. 91, factory 8.0), the same as 553
  `DeCoupleMaxTemp`. The old bounds came from an operator's table and were enforced by the
  definition only. The operator's `50 23` write of 50.5 from `ff`, above the old bound, was
  taken, held 30 s and read back, then restored to 8.0 (2026-12-16,
  [record](evidence/decouple-min-range.md)).

## 3.2.0 (2026-12-16)

Two names of the oil boiler WTC-OB change (breaking for anyone who reads them by name), and the
system manager's status broadcast is decoded next to any automat. Everything else as in 3.1.2
(same registers, labels and comments). A minor version, not a major one: the owner chose it on
2026-12-16 because the rename affects only third-party users of ebusd's own MQTT or of its TCP
interface, and the stock Home Assistant discovery had refused both values, so no stock entity
exists to migrate. Clients: a release of the Home Assistant integration and of the bridge /
add-on Weishaupt2MQTT that ship 3.2.0 goes out with it (see `docs/plan.md`); with an older client
stay on 3.1.2.

- **Breaking, WTC-OB: water pressure, not system pressure.** The field `systempressure` of
  `ob/SensorValues` (i19) is `waterpressure`, the message `ob/SystemPressureMin` (P39) is
  `ob/WaterPressureMin`. ebusd's stock Home Assistant discovery (`mqtt-hassio.cfg`) matches its
  rules against message name, field name and unit, and its first number rule, "temp"
  anywhere, matched "sys**temp**ressure" before the rule for `bar`: both were announced as
  temperatures in bar, and Home Assistant refused them, as the owner of a WTC-OB 35-B reported.
  With the new names the same rules give the class pressure (checked offline against ebusd
  26.1, [record](evidence/ha-discovery-pressure-names.md)). Register, type, unit, comments and
  labels do not change; the metadata names the former field and message in `renamed_from`.
  Renaming even if it breaks installations was the owner's decision of 2026-12-16; names
  accepted by the owner the same day ([terms](evidence/terms.md)).
- **System manager: its status broadcast is decoded as `ka/Status` next to any automat
  ("proposal B", [record](evidence/status-broadcast-owner.md)).** Up to 3.1.2, under a system
  manager with a WTC-OB or a WTC-A 12.00 / 03.15 at `08`, ebusd loaded the boiler's file first,
  refused `ka/Status` (same source `f1`, target and ID as the boiler's `Status`) and decoded the
  manager's broadcast with the boiler's meaning. An ebusd condition cannot test that a device is
  absent, so the boilers' `Status` cannot be switched off under a manager; instead `ka/Status`
  moves to `broadcast.csv`, which ebusd reads before any scan file, with the condition that `15`
  answered the scan with manufacturer Kromschröder (0x50). The `Status` of `08.w.ob.HW5103`,
  `08.w.ga12.SW1200` and `08.w.ga315.SW0315` gets the condition that `08` answered the same way,
  true wherever the file loads: two conditional messages with one key are both kept, so no file
  is cut in either load order (a boiler file loaded after the manager's would otherwise stop at its
  `Status` and not be listed as loaded). Checked offline in stock ebusd 26.1, every combination
  with and without a manager, the broadcast injected after the load. ebusd prints the circuit of
  this one message as `Ka` (the circuit name of `broadcast.csv` is taken from its own spelling);
  ebusd TCP and `-c ka` match it without regard to case, but a topic built from ebusd's spelling
  (ebusd's own MQTT) reads `ebusd/Ka/Status` instead of `ebusd/ka/Status`.
- **New checks.** `scripts/hassio-classes.py` (step 5 of `scripts/check.sh`) runs the stock
  discovery rules of ebusd 26.1 over every field and fails where a field with a unit would get a
  device class that unit does not fit. Seventeen fields without a unit get a class they do not
  carry (`PowerDemand.status`, `.ukn2`, `.ukn9`; `Temperatures.firstbyte`): listed in the
  record, not renamed. `scripts/scancheck.py` checks who decodes the broadcast, with and
  without the manager, and accepts no refusal; `scripts/fixtures.py` and `scripts/metadata.py`
  read the conditions.

What a user must change:

| Where | Up to 3.1.2 | From 3.2.0 |
|---|---|---|
| ebusd MQTT (stock), topic `ebusd/ob/SensorValues` | JSON key `systempressure` | `waterpressure` (same topic) |
| ebusd MQTT (stock) | topic `ebusd/ob/SystemPressureMin` | `ebusd/ob/WaterPressureMin` |
| ebusd MQTT (stock), system manager present | topic `ebusd/ka/Status` | `ebusd/Ka/Status` |
| ebusd TCP / `ebusctl` | `read -c ob SystemPressureMin`, field `systempressure` | `read -c ob WaterPressureMin`, field `waterpressure` |
| Home Assistant, stock ebusd discovery | refused (class temperature, unit bar): no entity existed, none to migrate | i19 a pressure sensor (a new entity); `WaterPressureMin` (P39) is outside the stock `filter-name` (it passed before only through "temp"; widen the filter to have it) |
| Bridge Weishaupt2MQTT, `weishaupt/ob/state` | keys `/SensorValues/systempressure`, `/SystemPressureMin` | `/SensorValues/waterpressure`, `/WaterPressureMin` |
| Integration ha-weishaupt | entities of the former names | moved by `renamed_from` (the integration's release for 3.2.0) |

Automations, templates or dashboards that name the former keys or topics are to be edited by
hand.

## 3.1.2 (2026-12-16)

Compatible with 3.1.1: one message added, nothing renamed or removed. Clients as for 3.1.0. The integration
2.1.1 and the add-on 0.2.2, released the same day, ship 3.1.2 and show the oil boiler's new values.

- **Oil boiler WTC-OB: heating pump rating i22, read only (`ob/PumpLoad`), third-party data.**
  The vendor tool's oil form reads i22, the set value of the variable-speed heating pump in
  percent, as XRAM `0xe245` (page item `06 e2`, [record](evidence/wtc-ob-xram-reads.md)). The
  owner of the WTC-OB 35-B read it twice with `50 00`, ID `e5 06 e2 03 45`: 0 with the pump off,
  35 just after it started with the burner off, the boiler's P44; the panel's i22 showed the
  same ([record](evidence/wtc-ob-third-party-reads.md), section "i22 and `0xfdba`"). The panel
  shows the byte itself, not the table's other item (100 − byte). The i11 / i21 addresses of the
  same table (`0xfdba`–`0xfdbb`) did not match on that automat (software 05.20) and are not
  defined. Name and labels accepted by the owner on 2026-12-16 (German and Dutch without a
  native speaker's reading).

## 3.1.1 (2026-12-16)

Compatible with 3.1.0: one message added, nothing renamed or removed. Clients as for 3.1.0.

- **Oil boiler WTC-OB: system pressure i19 and five other info values, read only
  (`ob/SensorValues`), third-party data.** The vendor tool's oil form reads i19 (system
  pressure), i16 (combustion-chamber pressure), i30, i31, i36 and i37 as one XRAM block,
  `0xe316`–`0xe31c`, not as registers. How the tool addresses XRAM outside its default page
  (a `06 e3` page item before area 3) was traced from its code
  ([record](evidence/wtc-ob-xram-reads.md)); the owner of a WTC-OB 35-B (automat software
  05.20) sent that one read-only request (`50 00`, ID `4e 06 e3 63 16`) and every byte with a
  reference matched the owner's panel or the registers read at the same moment, i19 1.9 bar included
  ([record](evidence/wtc-ob-third-party-reads.md), section "XRAM block"). Fields:
  `systempressure` (i19, 0.1 bar; it moves by 0.1–0.2 bar with the pump on or off, which is
  not a leak), `combustionchamberpressure` (i16, 0.1 mbar), `combustionairtemp` (i37), and
  `supplytemp`, `fluegastemp`, `returntemp` in whole degrees from the automat's memory, next
  to the existing registers `SupplyTemp`, `FlueGasTemp`, `ReturnTemp` in tenths (labelled
  "…, whole degrees" so a client tells them apart). Byte 4 of the block, named after a
  water-pocket sensor in the tool's table, read `d8` and is ignored. Name and labels accepted
  by the owner on 2026-12-16 (German and Dutch without a native speaker's reading).

## 3.1.0 (2026-12-16)

Clients: ha-weishaupt 2.1.0 and the bridge / add-on Weishaupt2MQTT 0.2.1 or later, released
the same day. With an
older client stay on 3.0.2: the status field `fluegastemp` is gone (below), and on gas boilers
with automat software 12.00 or 03.15 the status moves to a device of the new type `gas_boiler_a`.

- **Day of the week of the room unit clock (`fs1`).** `SystemWeekday` (register 289, `21 01`),
  read only, next to the five clock registers: Monday = 1 to Sunday = 7, the value list of the
  system manager's message on the same register; read 4, 2 and 3 on a Thursday, a Tuesday and a
  Wednesday, Sunday not yet seen on the bus ([record](evidence/raw-probe-2026-12-16.md)). Not on
  `fs2`, `fs3`: not read there.
- **WRSol solar controller (new file, `tem/`).** `tem/15..sol.SW2522`, for the WRSol 2.0 with
  software 2522 (version 2.51) at `15`: the identification read only (`sol/Id`). The archives get
  a `tem/` folder, the one ebusd searches for a device that scans as manufacturer TEM. The file is
  chosen by the software version because two units of that version answer with different device
  IDs (19146, 17929). No value of the controller yet: the two published register lists disagree
  on the addresses and neither was read against the controller's display
  ([record](evidence/sol-identification.md)). Not in the metadata file (no entry for `tem/`).
- **Breaking: the boiler status's `fluegastemp` is removed; byte 6 is `storagetemp`, in half
  degrees.** Boilers whose flue gas sensor works send no value in byte 6 of the status `50 0a`,
  on five boiler series and firing included (on the test site i31 read 49 °C while the byte read
  `ff`; 142 657 status telegrams of ten days all `ff`). Four installations send a value, each
  with a storage tank or possibly one; the one compared with a display, `60`, is the panel's
  "Calorifer 48.0" in half degrees, where 3.0.2 showed 96 °C. The field is now `storagetemp`,
  type `D1C` (half degrees), label "Storage tank temperature" (« Température du réservoir de
  stockage », „Speichertemperatur", "Temperatuur opslagvat"), in `KaStatus`, `ka/Boiler1Status`,
  `ka/Boiler2Status`, `ka/Status`, `ob/Status` and the new `ga12/Status`, `ga315/Status`. Which
  sensor it is (buffer B10 or B11 on a WTC 15-A to 32-A, vendor manual 83053005 p. 40) is not
  established; the comment says so in four languages. The metadata file has no `renamed_from` for it: an entity of `fluegastemp`
  is retired, not moved. The flue gas of the boilers stays `FlueGasTemp` of `bc1` / `bc2`
  (i31). Name and label chosen by the owner on 2026-12-16
  ([record](evidence/boiler-status-byte6.md)).
- **Two read-only boiler files for the WTC-A series (gas WTC 15-A to 45-A), third-party data.**
  A scan answer `W` with automat software `1200` loads `08.w.ga12.SW1200`, with software `0315`
  `08.w.ga315.SW0315`, in place of upstream's controller file `08..hc` (not meant for these
  boilers; checked offline with the scan answers on record). One device of a new type,
  `gas_boiler_a`, with the menus of the manual of the WTC 15-A to 32-A (83053005); the
  schema copy of 3.1.0 lists the type. Both files take the status broadcast from `KaStatus` with
  `Status` (model `GasAStatus`): the phases of the manual (7 and 8 the checks of gas valves V1
  and V2, 9 the post-purge; new values `GasValve1Check`, `GasValve2Check`) and `BurnerRunning`
  (the bit `CircPump` of `KaStatus`, on in phase 6). `ga12/InstallerParameters` (`ef 92 17`, EEPROM `0x17`–`0x20`) reads
  P31, P32, P41 and P42, each seen to change with one panel change on a WTC 45-A
  ([record](evidence/wtc45a-third-party-data.md)); `ga315/InstallerParameters` reads P42 and P43,
  `ga315/SupplyMinTemp` (P30) and `ga315/OutsideTempCorrection` (P20, through the display slots
  `50 03`), each equal to the display of a WTC 25-A
  ([record](evidence/second-installation-ebus2mqtt.md),
  [record](evidence/wtc25a-sw0315-third-party-reads.md), section 7). Left out until a value
  backs them: P34, P37 and the other bytes of both blocks. Labels accepted by the owner on
  2026-12-16 (German and Dutch without a native speaker's reading).

  | Before (3.0.2) | From 3.1.0 | Where |
  |---|---|---|
  | `broadcast/KaStatus` on a single gas boiler with automat software 1200 or 0315 | `ga12/Status` or `ga315/Status` (`KaStatus` stays empty there) | those boilers only |

- **Comment of `PowerRequestTaken` corrected (WTC-A).** 3.0.2 said that on a single gas boiler
  WTC 25-A or 45-A this bit is on in every telegram; a second WTC 25-A sent it off, with burner
  and pump off ([record](evidence/wtc25a-sw0315-third-party-reads.md)). The comment at
  `CircPump` and the description of `PowerRequestTaken` now say that what the bit follows on a
  single boiler without manager is not established (four languages). Bit and name unchanged.
- **The system manager's file is no longer cut short next to a WTC-OB or a WTC-A.** After a
  scan, ebusd refuses a message whose source, target and ID are already loaded and stops reading
  the file there. With a system manager and a WTC-OB (since 2.4.0), or a WTC-A with software 12.00
  or 03.15, the boiler's file is loaded first with its own status from `f1`, and `15.w.ka` stopped
  at `ka/Status`, line 9: `ka` had 4 messages instead of 51. `ka/Status` is now the last message
  of the file, unchanged: only it is left out there, and the manager's status is decoded with the
  boiler's meaning (a known limit). Checked offline in ebusd 26.1 with the scan answers on record
  ([record](evidence/status-broadcast-owner.md)); `scripts/check.sh` now loads every combination
  of lot files as after a scan (`scripts/scancheck.py`) and fails on a file cut short.
- **System manager: `DeCoupleMaxTemp` is a setting (`ka`).** Register `e6 fd` (parameter 553,
  de-couple maximum) becomes writable from source `ff`, 8.0 to 78.0 °C in steps of 0.5, range
  of the manual (83258404 p. 92). A `50 23` write of 77.5 from `ff` was taken and read back,
  and the restore to 78.0 taken; 78.5 is acknowledged and not taken
  ([record](evidence/service-tool-control-variation-decouple-max.md), section 4). Metadata:
  `write` from `ff`, risk regulation, proof change observed; the notice lists one setting more.
  A client offers it as a number once it reads 3.1.0; name, ID and read are those of 3.0.2.
  Fixtures: the two `50 23` telegrams (77.5, 78.0) and the read of 77.5.

## 3.0.2 (2026-12-16)

Compatible with 3.0.1: no name, type, value list, ID or file changes; the CSV changes in two
comments only.

- **"None sent" below a threshold (metadata).** A new optional key on a field, `absent_below`:
  a decoded value strictly below it means that the device sent no value. `roomtemp` of `HcMode`
  (`em1`–`em3`) carries -50.0: a room unit that sends no room temperature puts about -100
  there, not one exact value (-99.2 to -99.9 on two other installations), so `absent` could not
  say it ([record](evidence/em-hcmode.md)). A client checks `absent`, then `absent_below`; see
  "Fields" in the [contract](docs/companion-contract.md). The integration 2.0.0 already treats
  that field so by its own code; the bridge 0.2.0 publishes the number. The schema number stays
  1; a validator needs the 3.0.2 copy of the schema.
- **The boiler status on the WTC-A series (comments).** The comment of `OperatingPhase` of the
  boiler status (`KaStatus`, and `ka/Boiler1Status`, `ka/Boiler2Status` under a manager) says that on a WTC-A boiler (WTC 15-A to 32-A, vendor manual) phases 7 and 8 are the checks of gas
  valves V1 and V2 and 9 the post-purge, after the manual of the WTC 15-A to 32-A; the value
  list keeps the WTC-GB's names (`GasValveCheck`, `PostPurge`, `ForcedVenting`) and labels. The
  comment of `CircPump` says that on a WTC-GB it equals `Pump` and on a single gas boiler
  WTC 25-A or 45-A it is on while the burner fires, not a circulation pump. The WTC-A
  observations are third-party data of two installations
  ([record](evidence/wtc45a-third-party-data.md)); wording and translations accepted by the owner on 2026-12-16
  ([terms](evidence/terms.md)); the 45-A reading of phase 8 is third-party data.

## 3.0.1 (2026-12-16)

The final of 3.0. Published first without the Latest mark; Latest the same day, with `weishaupt`
fast-forwarded, once the Home Assistant integration 2.0.0 and the MQTT bridge 0.2.0 (add-on
0.2.0), which read 3.x, were released. Everything of 3.0.0 below, and:

- **German and Dutch labels (metadata).** Every label of the metadata file (devices, menus,
  messages, fields, groups, value-list entries, fault codes) has a German and a Dutch text
  beside the English and French, so that an interface can show the installation in German or
  Dutch. Terms from the vendor's German and Dutch manuals where they print one
  ([terms](evidence/terms.md), "German and Dutch labels of the metadata"); German 352 of the
  473 label texts, Dutch 345, the others proposed in the same vocabulary. Both languages are
  `proposed` (`status.languages`): not read yet by a German- or Dutch-speaking reader. Labels
  only: no message, field or value name changes, and the CSV archives are unchanged by this.
- **Heating curve of the room units (metadata).** How the room units compute their flow
  setpoint: room setpoint + c0 + slope × (a·x + b·x² + c·x³), x = room setpoint − mixed
  outside temperature ([record](evidence/heating-curve.md)). The formula is empirical: fitted
  to 87 bus pairs of three room units (slopes 19–21, residual within 0.17 K) and to the vendor
  chart. `curve_formulas` gives the coefficients, the range established on the bus, the range
  only the chart supports, and what is not established; `curves` names, for `fs1`–`fs3`, the
  messages of the inputs. An interface can draw the curve and preview a change. No message
  changes.
- **`HcMode` decodes when the room unit sends no room temperature.** A room unit WCM-FS that
  has no room temperature to send puts about -100 into the room-temperature field of its
  exchange with the heating module, and ebusd refused the whole message ("argument value out of
  valid range"). The field `roomtemp` of `em1`–`em3` loses its range, as `outsidetemp` did in
  0.5.0 ([record](evidence/em-hcmode.md)); name, position and type (`D2B`) are unchanged, so a
  value read before reads the same. An interface should treat a room temperature below -50 as
  "none sent".
- **Test telegrams from two more installations.** Seven telegrams of a gas WTC 45-A (automat
  software 12.00) from a public repository join the fixtures file, decoded with these files
  ([record](evidence/wtc45a-third-party-data.md)); a second WTC-OB (18-B) from another public
  repository is compared with them, without a fixture
  ([record](evidence/wtc-ob-18b-public-repository.md)). No definition changes.
- **Metadata format.** `status.languages` (new, optional): the status of the labels of each
  language beyond English and French. A consumer falls back to `en` where a label lacks its
  language. `curve_formulas` and `curves` (new, optional top-level keys), see "Curves" in the
  [contract](docs/companion-contract.md). A consumer that validates against an older copy of
  the schema must take the new one.

## 3.0.0 (2026-12-15, pre-release)

Published as a pre-release on the owner's word, so that the owner of a WTC-OB can check
`ob/Status` on his boiler; from the branch `next-300` of the configuration fork (`weishaupt`
stays at 2.5.1 until the final 3.x). Breaking, so a major version: a client that reads or writes
the names below must change with it. The Home Assistant integration and the MQTT bridge accept
definitions below 3.0 only; releases that accept 3.x come first, then a final 3.0.x as Latest
(see `docs/plan.md`).

What a client must change:

| Before (2.x) | From 3.0.0 | Where |
|---|---|---|
| `ControlVariation` a number 0 to 3 | `ConstantFlow`, `Outside`, `OutsideAndRoom`, `Room` (read and write) | `fs1`, `fs2`, `fs3` |
| `HolidayStartThird`, `HolidayEndThird` | `HolidayStartYear`, `HolidayEndYear` | `fs1`, `fs2`, `fs3` |
| field `third` of `HolidayStart`, `HolidayEnd` | `year` | `fs1`, `fs2`, `fs3` (grouped reads) |
| `broadcast/KaStatus` on a WTC-OB | `ob/Status` (`KaStatus` stays empty there) | WTC-OB only |
| fields `burnerstatus`, `fan` of `Boiler1Status`, `Boiler2Status`, `KaStatus` | `powerrequesttaken`, `powerrequested` (`renamed_from` in the metadata) | boilers WTC |
| `broadcast/KaStatus` under a system manager | `ka/Status`; `flame` → `boilerdemand`, `dhwpump` → `dhwload`, `burnerstatus` / `fan` → as above, `supplytemp` → `decoupletemp`, `supplysettemp` → `heatdemandtemp` (`KaStatus` stays empty there) | installations with a WCM-KA |

- **Boiler status bits named after what they follow (breaking).** Bits `20` and `02` of the third
  status byte, `fan` and `burnerstatus` up to 2.x, are `powerrequested` and `powerrequesttaken`.
  Both follow the power request of the system manager, not the fan or the burner: ten days of
  telegrams (2026-12-01), and on 2026-12-15 one start and one stop of a boiler read against its
  fan speed, where the post-purge telegram reports the fan phase with both bits off
  ([record](evidence/boiler-status-demand-bits.md)). Labels unchanged ("Power requested",
  "Power request taken"); the metadata names the former fields in `renamed_from`. `ka/Status`
  takes the same names; under a manager they were never set. Accepted by the owner on
  2026-12-15 ([terms](evidence/terms.md)).

- **Status broadcast of the system manager: `ka/Status` (breaking under a manager).** Under a
  system manager the broadcast `f1 fe 50 0a` is sent by the manager and carries its state, not a
  boiler's ([record](evidence/kastatus-manager-fields.md): 85 534 telegrams over ten days, the
  manager's registers at the same minutes). A passive message `Status` with the fixed source
  `f1` in `15.w.ka` takes it where the manager answers the scan, as `ob/Status` does on a
  WTC-OB; `KaStatus` keeps the boiler's names for a boiler without a manager and is empty under
  a manager. Four fields take the manager's meaning: `boilerdemand` (was `flame`: the power
  request to at least one boiler, in 99.3 % of the telegrams), `dhwload` (was `dhwpump`: the
  hot-water load), `decoupletemp` (was `supplytemp`: sensor B22), `heatdemandtemp` (was
  `supplysettemp`: the manager's `HeatDemandTemp` in whole degrees). The other fields keep their names;
  phase, load and flue gas never carried a value there. `Boiler1Status` and `Boiler2Status` do not
  change. Names and labels accepted by the owner on 2026-12-15 ([terms](evidence/terms.md)).
  Metadata: a new entry with its own field set; no `renamed_from` (the message is new, and
  `KaStatus` stays for other installations). Fixtures: the capture of 2026-11-18 decodes as
  `ka/Status`; the WTC-OB telegrams are decoded without the manager's file, a new block key
  `without` (contract and fixtures schema).

- **Holiday year registers renamed (breaking): `HolidayStartYear`, `HolidayEndYear`.** The third
  register of each holiday date of the room units (`1d 01` and `20 01`) holds the year on two
  digits, 0 = no period: read 26 and 27 for a period over the turn of the year, and the year the
  room-unit display and the vendor service tool show
  ([record](evidence/on-site-displays-2026-11-29.md), section 8;
  [holiday dates](evidence/holiday-dates.md)). `HolidayStartThird` and `HolidayEndThird` become
  `HolidayStartYear` and `HolidayEndYear`; the field `third` of the grouped reads `HolidayStart`
  and `HolidayEnd` (not published by the bridge) becomes `year`. Register, bytes, type, labels
  ("Holiday start year" / « Année de début des vacances », already in 2.x) and write conditions
  do not change. Metadata: each entry carries `renamed_from` with the former key of its circuit
  (`fs1/HolidayStartThird` …), so a client can move an entity of the former name to the new one.
  Fixtures: the readings of 2026-11-19 and the grouped reads use the new names.

- **WTC-OB: status broadcast with the oil meaning of its bytes (breaking on a WTC-OB).**
  Prepared on 2026-12-15 (top commit of `next-300`); the owner decided the same day that it
  waits for 3.0.0, together with releases of the integration and of the bridge that read it.
  `ob/Status` decodes the `50 0a` telegram from `f1`: phase of the oil list, flame and oil
  solenoid valves, the W12 cutoff bit, heating release from H1, diverter valve on heating / hot
  water. It has a fixed source and lives in `08.w.ob.HW5103`, so ebusd takes it before
  `KaStatus` only where that file is loaded (hardware 5103); WTC-GB and other installations
  decode `KaStatus` as before (checked offline with injected scan answers). **On a WTC-OB,
  `KaStatus` no longer receives the telegram**, nor does a user's own `50 0a` definition without
  a source: an interface reading `broadcast/KaStatus` there sees no value. 26 fixtures (the two
  blocks of workbench commit `5c6f902`, to be re-applied with it). Labels accepted by the owner
  on 2026-12-15. Notice at release: a known limit (one boiler without manager, source `f1`),
  and that `KaStatus` is empty on a WTC-OB.

- **Breaking, so a major version: `ControlVariation` (`fs1`, `fs2`, `fs3`) is a value list.**
  Prepared locally on 2026-12-01 on the owner's decision (branch `next-300` of the local clone,
  rebased on 2.5.0 on 2026-12-15, below the WTC-OB status commit). The field was a number (0 to 3, all four named in the comment since 2.5.0); it is now the
  list `ConstantFlow` (0), `Outside` (1), `OutsideAndRoom` (2), `Room` (3). ebusd returns the
  name and a write takes the name: a client that read or wrote 0 or 1 must use `ConstantFlow` or
  `Outside`. Register `41 01`, check bytes and telegram bytes do not change. 2 and 3 were set
  with the vendor service tool on the room unit of circuit 3 and read back on 2026-12-01
  ([record](evidence/service-tool-control-variation-decouple-max.md)); the tool lists the four
  entries in the order of the values, the manual lists room before outside and room. Metadata:
  four value labels (accepted by the owner on 2026-12-01, [terms](evidence/terms.md)), the evidence list
  names the record, the write conditions no longer carry `open = ["meaning"]`. Fixtures: the
  twelve readings of 2026-11-19 expect the names. Not verified: the names against the room-unit
  display with 2 or 3 set; what tells 2 from 3 in regulation. Builds on 2.5.0, which already
  names the four values in the comment and notice: at release, the notice and the comment
  move from the numbers to the names.

## 2.5.1 (2026-12-15)

Compatible with 2.5.0: one comment and nine fixtures. Built on the workbench branch
`release-2.5.1` (`weishaupt` at `3fea758`); 3.0.0 builds on it. No message, field, type, label or value name changes; the archives differ from
2.5.0 only in the comment of `ob/PumpStatus` (one CSV line per language) and the notice.

- **WTC-OB: `PumpStatus` names its pump (comment only).** Register 466 is the boiler's only
  pump: on in heating and while hot water is loaded (through the diverter valve), off without
  demand, as the owner of the WTC-OB states from their logs
  ([record](evidence/wtc-ob-third-party-reads.md), section "Raw answers of the nine
  registers"). English, French, German and Dutch comments; the metadata description is the
  comment. Wording proposed for the owner ([terms](evidence/terms.md)). Name, type, register
  and label unchanged.
- **Fixtures: the nine WTC-OB registers of 2.5.0.** The same owner posted the raw answers of
  i11, i12, i13, i31, i33, i34, register 466, register 1 and P31 (2026-12-15, `ebusctl hex`)
  with the panel values; each replays in `fixtures.toml` and ebusd decodes it to the reported
  value (25.5 kW, 9.6, 49.0, 44.0, 10.0, 54.0 °C, 1, 0, 75.0 °C). The panel, read a minute or
  two after the bus, differs for i11 and i31 because the burner had stopped; it shows whole
  degrees.
- **Notice:** two known limits are settled and removed (no raw answer of the nine registers;
  which pump register 466 reports). `ErrorStatus` stays a raw value: no fault seen.

## 2.5.0 (2026-12-15)

Compatible with 2.4.1: nine new read-only messages on the oil boiler WTC-OB, two changed labels,
comments, metadata descriptions and write conditions. No existing message, field, type or value name changes; `KaStatus` is as in 2.4.1
for every boiler.

- **WTC-OB: nine more registers, read only.** i11 burner load (`Load`), i12 weighted outside
  temperature (`OutsideWeightedTemp`), i13 flow setpoint (`HeatDemandTemp`), i31 flue gas, i33
  outside and i34 hot-water temperature (`FlueGasTemp`, `OutsideTemp`, `DHWTemp`), register 466
  (`PumpStatus`, a pump 0 / 1, which pump not established), register 1 (`ErrorStatus`, fault
  code, raw) and P31 (`SupplyMaxTemp`, `0x0027`). Asked for by the owner of a WTC-OB, who polls
  them with a definition of their own, each compared with the panel
  ([record](evidence/wtc-ob-third-party-reads.md), section of 2026-12-15). The temperatures use
  the registers the WTC-GB answers for the same info values. Decoded values only, no raw answer
  yet: no fixture. Labels accepted by the owner on 2026-12-15 ([terms](evidence/terms.md)).
- **WTC-OB: two labels changed (labels only).** Phase 7 of the oil list (`ControlRelease`, name
  unchanged) reads "Control release (burner in operation)" / « Libération du régulateur (brûleur
  en service) »; the field `flamelosses` of `ob/OperatingStatistics1` reads "Flame losses" /
  « Disparitions de flamme » (manual 83314005 p. 46, i48) instead of "… (by the symbol)".
  Accepted by the owner on 2026-12-15. In Home Assistant the friendly name follows with a
  companion release; an entity id already registered stays as it is.

- **`ControlVariation` (`fs1`, `fs2`, `fs3`): the comment names the four values.** 0 constant
  flow temperature, 1 outside temperature, 2 outside and room temperature, 3 room temperature.
  2 and 3 were set with the vendor service tool on the room unit of circuit 3 and read back on
  2026-12-01 ([record](evidence/service-tool-control-variation-decouple-max.md)); the tool lists
  the four entries in the order of the values. The field stays a number 0 to 3, so a client that
  reads or writes it keeps working; the value list is the 3.0.0 change. English and French
  wording from the labels the owner accepted on 2026-12-01; German and Dutch from the table of
  settings of the room-unit manuals 83277501 and 83277507, p. 48 ([terms](evidence/terms.md)).
  Not verified: the names against the room-unit display with 2 or 3 set; what tells 2 from 3 in
  regulation.
- **Metadata:** the write conditions of the three fields no longer carry `open = ["meaning"]`;
  the evidence lists name the service-tool record; the descriptions (the comment in each
  language) carry the four meanings. No value labels: the field is not a value list.
- **Notice:** the settings to treat with care, the legend of the settings table and the count of
  the written settings no longer say the values have no established meaning; a known limit
  keeps what is not verified.

## 2.4.1 (2026-12-15)

Compatible with 2.4.0: comments only. The English, French and German archives are those of 2.4.0;
the Dutch archive and the Dutch descriptions of the metadata change.

- **Dutch comments of the oil boiler WTC-OB, as printed in the vendor's Dutch manual.** A
  Dutch-speaking owner of a WTC-OB reviewed the WTC-OB strings against the Belgian Dutch manual
  83314007 (contributed as [aghulas/ebusd-configuration#2](https://github.com/aghulas/ebusd-configuration/pull/2),
  merged under its author): P10 "toestelconfiguratie" (p. 46), P40 and P41 "pompwerkingsstand
  verwarming" / "pompnalooptijd verwarming" (p. 48), P49 "traagheid
  verschiltemperatuurregeling" (p. 49), the flame-loss counter "teller vlamuitval" (i48, p. 45),
  and the wording of 18 more strings. The counts of the notice do not change (359 strings with
  vendor terms only, 247 with at least one provisional term).
- **Notice:** a "Contributors" section credits the two owners of other installations whose
  reads and reviews the definitions use.
- **Fixtures:** two readings more, entry 6 of the WTC-OB fault history (third-party read, the
  W12 of 2026-12-14).

## 2.4.0 (2026-12-14)

Compatible on top of 2.3.0: 65 messages added in one new file, no existing message, field,
type or value changes; a Dutch archive besides the French and German ones. The new device type
below was accepted by the owner on 2026-12-14.

- **Oil boiler WTC-OB, read only, `08.w.ob.HW5103`.** A first file for the oil automat WTC-OB
  (hardware `5103`; ebusd loads it for that hardware only, and the WTC-GB keeps
  `08.w.bc1.SW1104`): flow and return temperature (registers `0x000d`, `0x0016`); the eight
  heating-specialist parameters the vendor tool reads as registers (P33, P36, P37, P39, P62,
  P63, P77, P78) and the four memory blocks of the other P values (`InstallerParameters1` to
  `4`, P12 left out), the fifteen manufacturer parameters as raw values; the statistics
  (burner starts and hours, oil consumption, service counter, mains hours and switch-ons), the
  F12 / W12 counters, the history pointer and the 16 fault-history entries, each read in two
  messages (`FaultHistoryEntry<n>`, `FaultHistoryEntry<n>Values`). Nothing is written. **All of
  it is third-party data:** the reads of one WTC-OB 35-B with automat software 05.20 reported on
  [issue 2](https://github.com/aghulas/weishaupt-ebus/issues/2), compared with its panel
  ([record](evidence/wtc-ob-third-party-reads.md)), and the vendor tool's oil tables
  ([history and statistics](evidence/wtc-ob-history-statistics.md),
  [parameters](evidence/oil-series-vendor-table.md)); this project has no oil boiler. Labels
  accepted by the owner on 2026-12-14. The German comments of this file are provisional (the
  German manual of the WTC-OB, 83314001, was not read). The service counter is in hours (the
  reporter corrected the panel value of i45 to 34, tens of hours, against 340 in memory); it is
  not yet told apart from the burner hours. The phase byte of a history entry reads the oil
  automat's list of i10 (`_oilOperatingPhase`: 1 to 9 from the manual 83314005 p. 45, 0 idle, 12
  the cutoff of a W12 seen in the status broadcast; seven new value labels,
  accepted by the owner on 2026-12-14). The comments say that the entries are numbered in memory order: entry 1 is not the
  most recent, the pointer names it. The boiler's status broadcast decodes with `KaStatus`,
  unchanged: the names of its phase and of byte 3 describe the WTC-GB under a manager; the oil
  meaning of each byte is in the record.
- **Dutch comments, a new archive `-nl`.** Besides `-fr` and `-de`, the release carries a
  third archive with Dutch comments (`src/nl.yaml` of the fork, `fbbc508`, on the owner's word;
  the release script builds `fr de nl` by default). Every comment string of the lot files has a
  key, the WTC-OB file included. 359 strings use only terms printed in the vendor's Belgian
  Dutch editions (83258407, 83277507, 83277707, 83251707, 83314007); 247 contain at least one
  provisional term (19 rows of the glossary, [terms](evidence/terms.md), section "Dutch
  terms"): no Dutch-speaking reader has checked them. Definitions and names are the same in
  all archives.
- **Metadata:** the oil boiler is a device of a new type, `oil_boiler`, with its own menus
  (the boiler menus' labels, the pages of its manual), because consumers name an entity by
  device type and message and the oil automat gives the same names other info values
  (`SupplyTemp` is i30, i35 on the WTC-GB). New optional message key `part_of`: a
  `FaultHistoryEntry<n>Values` is part of entry n, not a member of the history group. The
  history pointer of `ob` gives the newest entry by its number (`base` 0, `step` 1). The
  contract's pointer formula loses a `+ 1` that neither the evidence nor the consumers
  followed; what `bc1` and `bc2` publish does not change. Schema stays 1; 772 messages
  (707 in 2.3.0). The model code of `ha-weishaupt` and of `weishaupt2mqtt` (current heads)
  loads the file, and refused the first draft of the branch (two labels under one name); neither
  reads `part_of` yet.
- **Fixtures:** 1 098 readings (44 of the WTC-OB: parameter blocks, statistics, counters,
  pointer, entry 5, and 24 status broadcasts through a W12 cutoff and a radiator run, third-party).
- **Checks (workbench):** `scripts/metadata.py check` fails when one name key (device type and
  message, or field, or group id) would get two labels, which both consumers refuse; and checks
  `part_of` (same circuit, family, group and position as the member it names).

## 2.3.0 (2026-12-14)

Compatible on top of 2.2.0: same 1 119 messages, same CSV apart from comments; the English and
French archives do not change apart from their notice.

- **German comments, `weishaupt-ebusd-config-2.3.0-de`.** Every comment of the Weishaupt and
  Kromschröder messages has a German translation: 485 keys added at the end of `src/de.yaml` of
  the fork, no existing entry of the official file changed (its 8 keys that the lots already
  used keep their values). Terms from the vendor's German manuals (system manager 83258401,
  room unit and heating module 83277501 and 83277701, gas boiler 83251701), cited by document
  and page in [`evidence/terms.md`](evidence/terms.md); 271 strings use printed terms only,
  214 hold a provisional term (among them `Zeitfenster` for the hot-water and circulation slots
  and `Speicherplatz` for the fault history), not read by a German speaker yet. Wolf messages
  and the general files carry the German of the official translation file where it has a key;
  three keys added here (`percent`, `return temperature`, `room temperature`) also translate
  matching comments of other manufacturers.
- **Metadata:** German descriptions, `languages` `["en", "fr", "de"]`; labels stay English and
  French. Backward compatible with the contract of 2.x.
- **Checks (workbench):** a translated language must have a key for every lot comment, and a
  key the fork adds to the official German file must match a comment.

## 2.2.0 (2026-12-02)

Compatible on top of 2.1.1: same 1 119 messages and 707 in metadata; no name, type, ID, divisor,
range or decoded value changes. The CSV changes in the unit column of six lines, English and
French. A minor version and not a patch, because consumers compare that column (below). The
3.0.0 draft (`next-300`) is to be rebased on top of this change.

- **Units on six boiler fields (`bc1`, `bc2`).** `Operation.ionisation` is in `µA`;
  `FanOperation.fanspeedset` and `FanOperation.fanspeedactual` are in `1/s`. The ionisation
  rests on info value i 32 of the boiler display (205 where the field reads 20.5) and on the
  manual (83251704, p. 44: i 32 in µA, expected ranges that hold every reading); the actual
  speed on i 23 (six times the field in four exact pairs, the manual giving i 23 in
  1/min × 10); the set speed, which no display shows, on its equality with the actual speed
  at three steady speeds and on the vendor tool's channel table (same type and gain)
  ([record](evidence/bc-live-value-units.md)). Decision of the owner on 2026-12-02. `1/s` is
  written as the comments, the records and the manual (`1/min`) write speeds; the unit of the
  fault-history slots' `Ionisation` is left open. Metadata: the two entries name the record.
- **For whom.** A consumer that compares, field by field, the units of its metadata with what
  ebusd loaded marks `Operation` and `FanOperation` of both boilers as differing when the two
  are of different releases (metadata 2.1.1 with the CSV 2.2.0, or the reverse), and drops
  their six values (burner load, pump speed and fan PWM included): the Home Assistant
  integration in ebusd mode does. Take the CSV and the metadata of the same release. The
  MQTT bridge does not compare, and its build bundles both of one release (`DEFS_VERSION`);
  its descriptor takes the unit from its metadata. The values are the same numbers as
  before, now with a unit.

## 2.1.1 (2026-12-01)

Compatible on top of 2.1.0: same 1 119 messages and 707 in metadata; no name, type, ID, range,
step or factor change. The CSV changes in comments; the metadata changes two labels.

- **`InstallerParameters5` (`bc1`, `bc2`): the byte at EEPROM `0x51` is the check byte of the
  parameter block.** The comment of the message, English and French, now says that the seventh
  data byte of its answer is computed from the 54 bytes `0x1b` to `0x50` that
  `InstallerParameters1` to `5` read. The rule is written in the
  [record](evidence/bc-parameter-block-check-byte.md) and reproduces the byte of all 13 recorded
  reads of the block (five different contents, both boilers, software 11.04). The byte stays
  inside the ignored field: no field is added. What the automat does with a wrong byte is not
  known, and nothing was written. Metadata: the description of the message follows the comment
  and its evidence list names the record. The wording was accepted by the owner on
  2026-12-01 ([terms](evidence/terms.md), last section).
- **Fixtures: the check byte is recomputed.** `scripts/fixtures.py` rebuilds the block from the
  five recorded answers of each boiler and fails when the byte at `0x51` is not the one the rule
  gives, so a transcription error in any of the 54 bytes is caught. No change to the fixtures
  file of a release.

- **Boiler status (`Boiler1Status`, `Boiler2Status`, `KaStatus`): `burnerstatus` and `fan` follow
  the manager's power request.** Comment and labels:
  the two fields now say that they are on from the request of the cascade manager to its end,
  also with the burner off, and off in post-purge; three CSV lines change in two field
  comments, English and French. No name, type, ID or field changes. Established on ten days of
  telegrams, 647 starts and 648 stops ([record](evidence/boiler-status-demand-bits.md)): equal
  to the request in 57 095 and 57 109 of 57 119 status telegrams. What each bit is exactly is
  not established. Metadata: the three entries name the record, and the labels of the two fields
  change from "Burner" / "Fan" to "Power request taken" / "Power requested" (« Demande de
  puissance prise en compte » / « Puissance demandée »); comments and labels accepted
  by the owner on 2026-12-01 ([terms](evidence/terms.md), last section). A consumer that shows
  the labels shows other words for the same two values.
  The notice carries a known limit.

## 2.1.0 (2026-12-01)

Compatible on top of 2.0.2:
1 119 messages (15 more) and 707 in metadata (15 more); no existing name, type, ID, range, step
or factor changes; the metadata schema stays 1.

- **Clock of the room units, read only (`fs1`, `fs2`, `fs3`).** Five new messages per unit:
  `SystemDay` (`22 01`), `SystemMonth` (`23 01`, month list), `SystemYear` (`24 01`, two digits),
  `SystemHour` (`25 01`), `SystemMinute` (`26 01`), the same registers and check bytes as the
  clock of the system manager. Read with raw telegrams on 2026-12-01 on the three units, the
  minute following the clock of the reading host over two passes
  ([record](evidence/raw-probe-2026-12-01.md)). The order of day, month, year and hour rests on
  their values against the date of the read. Registers 288, 289, 295 and 296 are not defined;
  whether the clock can be written was not looked at. Metadata: kind `diagnostic`, menu `info`,
  labels "Clock, day of the month" / "Horloge, jour du mois" and so on, accepted by the owner
  ([terms](evidence/terms.md), last section); 15 fixtures.

## 2.0.2 (2026-12-01)

Compatible on top of 2.0.1: same 1 104 messages and 692 in metadata; no name, type, ID, range,
step or factor change; the CSV changes in the comment of three lines.

- **`SwitchOnRuntime` (`10 01`, `fs1`, `fs2`, `fs3`): 0 switches the start optimisation off.**
  The installation manual of the room unit (83277504, p. 80, P503) gives the settings as off or
  00:15 to 04:00; raw 0 chosen in the vendor service tool on 2026-12-01 was taken and returned by a
  room unit, and the owner states that 0 and the manual's off are the same setting
  ([record](evidence/switchonruntime-quarter-hours.md)). The room-unit display was not read with 0
  set. The comment now reads "lead time of the optimised switch-on, in minutes (steps of 15);
  0 = off", in French "durée d'anticipation de l'optimisation au démarrage, en minutes (par pas de
  15) ; 0 = arrêt"; the metadata carries it as the `description` of the three messages. Labels,
  evidence lists and fixtures are unchanged.

## 2.0.1 (2026-11-29)

Notice only; the definitions are those of 2.0.0 (same CSV, same 1 104 messages, same metadata schema):
the version in the names of the files and in `weishaupt-metadata-2.0.1.json` is the only difference. The
2.0.0 pre-release said to stay on 1.6.0 with the Home Assistant integration and the MQTT bridge; their
releases that read the 2.x definitions are published, **ha-weishaupt 1.6.0** and **weishaupt2mqtt 0.1.5**,
and the notice now says so. 2.0.0 stays published, as a pre-release, for the record.

## 2.0.0 (pre-release, 2026-11-29)

Published as a **pre-release**: the Home Assistant integration and the MQTT bridge do not read it
yet (see below), so 1.6.0 stays the release to use with them. Breaking on top of 1.6.0, in one place. Same 1 104 messages and 692 in metadata; no name, type or
ID change; the metadata schema stays 1.

### Breaking

- **`SwitchOnRuntime` (`10 01`, `fs1`, `fs2`, `fs3`): the value read or written is multiplied by
  15.** The register counts quarter hours (raw 3 is 45 min on the vendor service tool and on the
  room-unit display, whose range for the setting is 00:15 to 04:00, raw 1 to 16;
  [record](evidence/switchonruntime-quarter-hours.md)). Until 1.6.0 the field published the raw
  value with the unit minute and the range 0 to 10; it now publishes minutes: factor 15 (CSV
  divisor `-15`), range 0 to 240, step 15. For whom: anyone who reads the field (3 reads 45, was 3),
  writes it (write 45 to set raw 3; a 3 written as before asks for 3 min, which is not a multiple of
  15: ebusd does not refuse it, it rounds to the nearest quarter hour, so 3 sets raw 0 and 50 sets
  raw 3; a client must keep to the step of the metadata) or stores it. The telegrams on the bus do not change. A consumer that computes `raw = value x
  divisor` must handle the negative divisor (a multiplier). A client that accepts only definitions
  below 2.0 refuses this release by design. Raw 0 stays in the range as published (the display
  starts at 15 min).
- **Everything else is compatible:** the other messages, names, types, IDs, the metadata
  structure and schema are as in 1.6.0.

### Compatible changes since 1.6.0

- **Metadata, vendor codes read on the displays (2026-11-29).** 27 codes whose number was read
  in the title line of a screen of the installation, each compared with the bus where the
  screen shows a value. Room units and modules (`wcm-fs-2`): slope and summer / winter
  changeover (`P117`, `P119` on `fs1`; `P124`, `P125` on `fs2` and `em2`), heating circuit type
  `P313` / `P314`, control type `P316` on `fs2`, minimum flow temperature `P421` (`fs1`, `fs3`,
  `em3`), maximum `P422` and hot-water priority `P423` (unit for circuit 3), boost `P424` /
  `P464`, mixer parameter `P425` / `P465`, flow setpoint `P526` (`fs1`) / `P527` (`fs2`).
  `P337` on `ka/HeatDemandTemp`, which now carries two codes (602 of `wcm-ka-3` and `P337`).
  `513` on `ka/ConfigStatus`. `i23` on the field `fanspeedactual` of `FanOperation` (`bc1`,
  `bc2`). A room unit numbers its own circuit P421–P430 and the second circuit of a unit for
  two circuits P461–P470.
- **`P124` / `P125` follow the display, not the manual**: the unit (software 327.26) shows the
  second circuit's slope as 124 and its changeover as 125; the manual 83277504 (3/2012-10,
  p. 32) prints P123 and P124. The `source` of the two codes says so.
- **`open.vendor_codes`: 53 → 24 messages.** Left: 14 settings whose screen was not opened
  (P461–P463 are inferred from 464, 465, 470 and not published), the flow values of the
  modules, `OperatingMode` (its screen has no number), `ka/DHWLoadingPriority`. The
  `HeatDemandTemp` of the three room units has no number and leaves the list.
- **`FanOperation` (`bc1`, `bc2`): the actual fan speed is in revolutions per second.** Info
  value i23 of the boiler display shows six times the bus value (138 with 23, 210 with 35; the
  manual gives i23 in 1/min × 10). Comments and their French translation; no unit on the field.
- **`H1Status` (`em2`, `em3`): on while the contact is closed.** With the function of H1 set to
  standby, the closed contact put both circuits of the room unit in standby at the frost
  setpoint. **Room-unit `PowerDemand` status**: `0xbb` while the unit asks for heat (setback
  included), `0x55` in standby; the earlier reading of `0x55` as setback is withdrawn.
  Comments only.
- **Comments, second part of the visit (2026-11-29).** `OperatingMode` (`12 01`) holds the mode
  selected on the unit, not the state of the circuit: 11 in setback and in standby by H1. The
  status byte of a room unit's `PowerDemand` is a release of heating and hot water (the vendor
  tool shows 85 as "Release HC" unchecked, 187 as checked), not a standby as such; its
  modulation field is the boiler's info value i13 while the boiler is driven by the manager.
  The last status bit of `KaStatus` (`DHWPump`) is the hot-water load. The third register of a
  holiday date is the year on two digits, 0 = no period (`HolidayStartThird`, `HolidayEndThird`;
  names and labels unchanged). Boiler info value i42 is the start counter divided by 1024. Boiler
  parameters: P41 is EEPROM `0x38` (`PumpRunOnHeating`), P49 the low nibble of `0x33` in steps of
  2 s and P32 the low nibble of `0x1d`, not exposed; data byte 7 of the fifth parameter block is
  a checksum. Comments and their French translation only.
- **Holiday dates: the third register is the year.** The two registers `HolidayStartThird` /
  `HolidayEndThird` are labelled "Holiday start year" / "Holiday end year" (« Année de début /
  de fin des vacances ») instead of "third register", and their write conditions no longer carry
  `open = ["meaning"]`: a period over two years read 26 and 27 and the vendor tool shows them as
  the year; 0 = no period. Metadata only; names unchanged. An interface that warned on `meaning`
  for these two settings stops doing so.
- Workbench: record `evidence/on-site-displays-2026-11-29.md`; `evidence/vendor-codes.md`,
  "Codes of the display pass" and "Left open"; correction in `evidence/heat-demand.md`.

## 1.6.0 (2026-11-28)

Compatible release on top of 1.5.0 (no breaking changes; same 1 104 messages and 692 in
metadata; definitions and CSV unchanged, only the metadata sidecar):

- **Metadata, fault code lists (vendor codes, lot 3).** New top-level key `vendor_code_lists`
  and a field key `code_lists`: a field that reads a fault number names the lists its raw value
  is read in, and a list maps the number to the codes the manual prints and a label.
  `wtc-gb-faults`: the 44 warning and fault numbers 11–89 of the WTC-GB boiler (83251704,
  1/2025-01, pp. 84–87; five numbers are both W and F, `W15` / `F15`). `wcm-faults`: the 36
  codes 130–202 of the system manager, room units and heating modules (83258404 p. 119,
  83277504 pp. 106–108). Used on `number` of `FaultHistorySlot1`–`6` (`bc1`, `bc2`, boiler list
  only) and on `ErrorCode` of `em1`, `fs1`–`fs3` and `ErrorStatus` of `ka` (both lists; the
  ranges are disjoint). Scheme `wtc-gb` now also spells `W12`, `F36`; new scheme `wcm`. The
  labels of the 80 entries were accepted by the owner (`status: "accepted"`). The record
  `vendor-codes` joins the `evidence` of the 12 history slots and `ka/ErrorStatus`.
- Not given: the meaning of `ErrorDevice` and `ErrorType` (one fault on the bus is needed), and
  any list for a WTC 15-A … 32-A, whose codes partly differ and moved between automat
  generations (addenda 83172004).
- Workbench: contract section "Code lists", `schemas/metadata.schema.json`, checks in
  `scripts/metadata.py`, `tests/test_code_lists.py`; record `evidence/vendor-codes.md`,
  "Codes of lot 3"; labels in `evidence/terms.md`; design section 8 of
  `docs/design-vendor-codes.md`.

## 1.5.0 (2026-11-28)

Compatible release on top of 1.4.1 (no breaking changes; 1 104 messages, 692 in metadata; no
existing name, type or ID changes):

- **New: `OperatingMode` (register `12 01`, read only)** on the three room units `fs1`–`fs3` and
  the modules `em2`, `em3`: the operating mode, with the value list of the vendor's eBUS /
  Modbus gateway manual (83272304, p. 46): `Standby` 1, `HeatingOperation` 3,
  `SetbackOperation` 4, `HolidaySummer` 5, `HeatingProgram1`–`3` 11–13. Read 11 on the room
  units (heating program 1, shown on the bus) and 12 on the modules (the mode a module would
  apply without a room unit). That the gateway's list is the list of this register rests on the
  value 11; one read of a unit in standby or setback confirms it. Not defined on `ka` and
  `em1`. Metadata: menu `settings`, label "Operating mode" / "Mode de fonctionnement", labels of
  the seven entries (the gateway manual's words), five readings in
  the fixtures. Record: `evidence/operating-mode.md`.
- **`open.vendor_codes`: 48 → 53 messages.** The five `OperatingMode` messages, reason
  `display`: candidate P111 *Mode Fct Chauf* (83277504, p. 32), not published until a display
  shows it (`docs/owner-checklist-room-units.md`, item 12).
- **`ForcedVenting` (operating phase 9) has a source**: phase 9 of the oil boiler WTC-OB
  (83314005, p. 45); a WTC-GB lists 0 to 8, a WTC 15-A … 32-A uses 9 for its post-purge.
  Comments of the value list and of the label, the notice's known limit, and
  `evidence/broadcast-kastatus.md` (sources for phases 0–9, fault codes from 11 in the same
  byte). The compiled value list is unchanged.
- Workbench only: vendor address classes and cyclic telegrams in `docs/ebus-protocol.md`; the
  WTC 15-A … 32-A parameter ranges in `evidence/automat-firmware-tables.md`; scheme notes
  (WCM-KA 2.0, WCM-FS 1.x) in `evidence/vendor-codes.md`.

## 1.4.1 (2026-11-27)

Compatible release on top of 1.4.0 (no breaking changes, same 1 099 messages and 687 in metadata;
definitions and CSV unchanged, only the metadata sidecar):

- **Metadata, vendor codes (lot 2).** 79 more codes, from the manuals alone: 77 messages and the
  field `Operation.pumpspeed` of each boiler (i22). System manager `ka` (16): the system info
  601–605 and 609, the cascade orders 533 / 534, and 112, 113, 342 of its direct circuit, whose
  registers it answers. Its direct circuit `em1` (15): 112, 113, 116–118, 341, 342 of the
  direct-circuit levels and 608, the manager's fault history, on the eight fault-log registers,
  in scheme `wcm-ka-3` (the direct circuit numbers slope, frost protection and changeover 116,
  117, 118, unlike a room unit). Room units `fs1`–`fs3` (14 each): P331 on the three outside
  values, P522 room temperature, P338 on the fault log, P339 on the version. Modules `em2`,
  `em3`: P341 on the version. 213 messages and 46 fields now carry codes.
- **`open.vendor_codes`: 141 → 48 messages.** 37 circuit pairs (the 34 of 1.4.0 and the flow
  setpoint of the three room units, P526 / P527); 10 whose candidate number only a display can
  confirm (room-unit heat demand, module flow values, the boiler fan speeds against i23, the
  manager's configuration status against 513); `ka/DHWLoadingPriority`, where the manual's 571 is
  the hot-water tank position, another register. 16 messages have no number in any menu of the
  manuals and are no longer listed open (no vendor code). In the sidecar, `[[vendor_open]]`
  takes two more reasons, `display` and `mismatch` (not published).
- The record `vendor-codes` is added to the `evidence` of the 77 newly coded messages; nothing
  else in the metadata changes. Source: `evidence/vendor-codes.md`, "Codes of lot 2"; what the
  displays still have to show: `docs/owner-checklist-room-units.md`, items 7 to 11.

## 1.4.0 (2026-11-27)

Compatible release on top of 1.3.2 (no breaking changes, same 1 099 messages and 687 in metadata;
circuit, message and field names, types, IDs and CSV contents unchanged):

- **Boiler automat files for software 1104 only.** `08.w.bc1` and `18.w.bc2` are renamed
  `08.w.bc1.SW1104` and `18.w.bc2.SW1104`. With `--scanconfig` ebusd now loads them only for an
  automat that answers the scan with identification `W` and software `1104`, the software every
  message of them was established on; the circuit names stay `bc1` and `bc2`. An automat with
  another software (a WTC 25-A scans as `W`, `0315`, and answers the memory reads of
  `InstallerParameters1`–`5` with other contents) gets the upstream Wolf file `08..hc` at `08`
  and no file at `18`, instead of definitions of another firmware's memory layout
  (`evidence/bc-automat-software.md`, checked with injected scan answers).
- **Metadata:** `devices.boiler1` / `boiler2`, `circuits[].file` name the new files.
- **Metadata, vendor codes (lot 1).** New optional keys under schema 1: `vendor_schemes` (the
  numbering of a vendor document: label, document number), `vendor_codes` on a message or on a
  field (code as the manual prints it, scheme, source) and `open.vendor_codes`. 164 codes on 136
  messages, 44 fields among them: the boilers' i-codes and P-parameters (`wtc-gb`, 17 messages
  each), the system manager's parameters 532–594 (`wcm-ka-3`, 26), the room units' and modules'
  P112–P610 (`wcm-fs-2`, 23 on `fs1` and `fs3`, 22 on `fs2`, 4 on `em2` and `em3`). The
  14 manager registers for which the service tool prints a 3xx and a 5xx take the manual's 5xx;
  the three legionella parameters the tool numbers one off take the manual's 581–583. 141
  messages are listed open: 34 with one number per heating circuit, until the display of the unit
  for circuits 1 and 2 shows which it uses, and 107 whose manual pages are not read yet.
  Numberings known only from third parties are left out. The record `vendor-codes` is added to
  the `evidence` of the coded messages; nothing else changes. Source:
  `evidence/vendor-codes.md`; format: `docs/companion-contract.md`, "Vendor codes"; schema:
  `schemas/metadata.schema.json`. A consumer that ignores unknown keys is not affected.
- **Installation notice (`docs/release-readme.md`):** the known limit on `InstallerParameters1`–`5`
  becomes "boiler automats: software 1104 only", with what another software gets. It adds what the
  vendor service tool's symbol tables say of other software versions (static analysis, no such
  automat read; `evidence/automat-firmware-tables.md`): one memory layout for every 11.xx of this
  automat generation, 10.xx differing in three live values, earlier versions in more, a WTC 25-A
  in another layout altogether.

## 1.3.2 (2026-11-27)

Compatible maintenance release on top of 1.3.1 (no breaking changes, same 1 099 messages and 687 in
metadata; names, types, IDs and fields unchanged). Wording only, after the comparison with the
captures a second installation publishes (`evidence/second-installation-ebus2mqtt.md`, a WTC 25-A
with one room unit):

- **Comment of `PowerDemand`** of the three room units (`fs1`, `fs2`, `fs3`), in English and in
  French: the heat demand is sent to master `0xf1`, which is the cascade manager where one is
  fitted; the same telegram is reported on an installation without one.
- **Installation notice (`docs/release-readme.md`), known limits:** `InstallerParameters1`–`5` of
  the boiler automats were established on a WTC-GB, and a WTC 25-A answers the same requests with
  other contents; the room-unit registers and weekly programs were compared on a second
  installation.

## 1.3.1 (2026-11-24)

Compatible maintenance release on top of 1.3.0 (no breaking changes, same 1 099 messages and 687 in
metadata):

- **Metadata (`copy-in-use` cleared):** removed all 50 `open = ["copy-in-use"]` markers from
  `metadata/weishaupt.toml` following the 2026-11-23 active-heating test on circuit 2 establishing
  that the regulation loop follows the room-unit (`fs`) copy while the heating module (`em`) holds
  an independent local store (`evidence/settings-writes.md`).
- **Installation notice (`docs/release-readme.md`):** aligned *Use*, *Write* and *Known limits*
  with the stock `ebusd 26.1` write results, `75.w.fs2` heating program 3 sharing, `copy-in-use`
  resolution and `@EBUSD@` (`v26.1-weishaupt.2`); parameterized the metadata message count
  (`@META_COUNT@`) in `scripts/release.sh` so it no longer drifts.

## 1.3.0 (2026-11-22)

Compatible additions on top of 1.2.0 (no breaking changes): two re-added read-only messages and a
sharing clarification. 1 099 messages, 687 in metadata; loaded on both `v26.1-weishaupt.1` (stock)
and `v26.1-weishaupt.2`.

- **`FloorDryingTemp` / `RoomThermostatTemp` (re-added reads):** the floor-drying (`13 0a`) and
  room-thermostat (`1d 0a`) temperatures on the room unit `fs1` and the heating module `em2`,
  read-only, 16-bit (`otemp10`). Raw reads on `35` and `51` answered `02 0080` (`0x8000`, the
  no-value code a device returns when the sensor is not connected), settling the width against the
  former #717 one-byte typing that had caused them to be dropped
  (`evidence/room-thermostat-floor-drying.md`).
- **`75.w.fs2` heating program 3 shared:** shown shared with `35.w.fs1` the same way as programs 1
  and 2 (a slot written to `35` was read at `75` within 3 s) and documented read-only, written
  through `35.w.fs1` (`evidence/room-units-shared-store.md`, section 5). All five `fs2` program
  stores (heating 1/2/3, hot water, circulation) now carry the `shared_with` marker.
- **`DeCoupleMinTemp` write path confirmed (no definition change):** writable from `ff`, a
  regulation-class setting (two-screen confirmation), with its 0–50 °C bound enforced before the
  bus; `DeCoupleMaxTemp` stays read-only (`evidence/settings-writes.md`).
- **`copy-in-use` refined (no definition change):** a disambiguating write showed the room-unit and
  heating-module copies of the shared setting registers independent in both directions; the
  `open = ["copy-in-use"]` marker stays until the copy the regulation follows is identified.
- **Fixtures:** `weishaupt-fixtures-1.3.0.json` — 1 025 readings of 683 messages, verified against
  `v26.1-weishaupt.2`.

## 1.2.0 (2026-11-22)

Compatible additions on top of 1.1.0 (no breaking changes): ten read-only messages. 1 095
messages, 683 in metadata; loaded on both `v26.1-weishaupt.1` (stock) and `v26.1-weishaupt.2`.

- **`InstallerParameters1`–`5` (new reads):** the heating-specialist parameters of the boiler
  automat on `bc1` and `bc2`, five memory reads of EEPROM `0x1b` to `0x51`, 17 fields: P12 boiler
  address, P18, P30, P31, P33, P35–P38, P41, P42, P44–P46, P48, P50, P70. Established with the
  vendor service tool on both boilers (`evidence/bc-installer-parameters.md`); the other
  parameters of that level are left out until their byte is established. New metadata menu
  `specialist` for the boilers.
- **Participant at master `00` / slave `05`:** identified as the bus interface of the vendor's
  service tool (`evidence/master-00-slave-05.md`); the notice's *Known limits* say so.
- **Fixtures:** `weishaupt-fixtures-1.2.0.json` — 1 021 readings of 679 messages.

## 1.1.0 (2026-11-22)

Compatible additions on top of 1.0.0 (no breaking changes): two new reads and a documentation
clarification. 1 085 messages, 673 in metadata; loaded on both `v26.1-weishaupt.1` (stock) and
`v26.1-weishaupt.2`, with the published archive re-verified on stock ebusd.

- **`FanOperation` (new read):** the boiler fan speeds (set, actual, PWM) read while the burner
  fires, on `bc1` and `bc2` (`@ext` composite read, 7-byte ID), captured on a heating cycle
  (`evidence/boiler-firing-values.md`); `i11` / `i22` / `i32` confirmed with a live flame.
- **`H1Status` (new read):** the heating modules' H1 digital input (`29 0a`) on `em2` / `em3`,
  on/off, renamed from the former (wrong) "solar collector" label.
- **`75.w.fs2` sharing clarified:** heating program 2 and the stored hot-water and circulation
  programs are documented read-only, written through `35.w.fs1` (a direct write to `75` is not kept).
- **Fixtures:** `weishaupt-fixtures-1.1.0.json` — 1 011 readings of 669 messages, including the
  `FanOperation` firing captures, verified against `v26.1-weishaupt.2`.

## 1.0.0 (2026-11-22)

**First stable release.** Message names, field names, types, and the companion metadata / fixtures
JSON Schemas (schema 1 and schema 2) are stable; breaking changes require a new major version.

- **Definitions (1 081 messages, 669 in metadata):** identical to `0.8.0`, validated live on the
  test installation with `v26.1-weishaupt.2` and `ha-weishaupt` `v0.13.0` (all eight 3-register
  composite-read carriers verified distributing to their single-register targets on the bus).
- **100% readable fixture coverage:** 1 008 bus-captured readings covering all 668 readable
  messages across all 9 devices (`evidence/remaining-reads.md`, `evidence/fixtures.toml`); only
  the write-only `broadcast/Datetime` has no read fixture.
- **Installation notice (`docs/release-readme.md`):** updated *Known limits* to reflect that
  `75.w.fs2` `HCProgram2`, `DHWProgram` and `CircProgram` are proven shared with `35.w.fs1`.

## 0.8.0 (2026-11-22)

Unified single CSV tree and completed metadata contract (schema 1).

- **Unified composite-read carriers (1 081 messages):** replaced the separate 4-register extension
  variant (`src/main-ext.tsp`, 9-byte IDs rejected by stock ebusd) with the eight proven
  3-register composite-read carriers (7-byte IDs, `@crc(0x5c, ...)` + `@fills`) in `src/main.tsp`:
  `HolidayStart` and `HolidayEnd` on `fs1`, `fs2`, `fs3`, and `InfoTemperatures` (`OutsideTemp`,
  `SupplyTemp`, `DHWTemp`) on `bc1`, `bc2`. One single pair of archives (English and French) now
  loads cleanly on both stock `ebusd 26.1` / `v26.1-weishaupt.1` and `v26.1-weishaupt.2`.
- **Metadata contract additions (backward-compatible in schema 1, 669 messages):**
  - Linked bounds `write.below` / `write.above` on writable bound pairs (`ModulationMax` /
    `ModulationMin` on `ka`; `RoomNormalTemp` / `RoomSetbackTemp` and `SupplyMaxTemp` /
    `SupplyMinTemp` on `em1`–`em3`, `fs1`–`fs3`).
  - `stored_only: true` on the room units' stored `DHWProgram` and `CircProgram` groups
    (`fs1`, `fs2`, `fs3`).
  - `pointer` metadata (`FaultHistoryPointer`, field `value`, base `513`, step `8`) on the boiler
    `fault_history` groups (`bc1`, `bc2`).
  - `shared_with: "fs1/{name}"` extended to `fs2` `HCProgram2`, `DHWProgram` and `CircProgram`
    (84 shared program slots total).
- **Schema validation:** `weishaupt-metadata-0.8.0.json` and `weishaupt-fixtures-0.8.0.json` are
  validated against `schemas/metadata.schema.json` and `schemas/fixtures.schema.json`.

## 0.7.0 (2026-11-21)

Composite reads: one telegram can answer several registers and update each register's own message,
so a grouped read keeps one MQTT topic per value instead of adding a combined one under a separate
name. Three-register carriers (the holiday start date of a room unit) are in the standard set,
which still loads on a standard ebusd — 1 074 messages, verified on upstream ebusd 26.1.

- Four-register carriers (a boiler information block on each boiler; a survey read on each room
  unit) use message IDs longer than 7 bytes and ship in a separate extension variant
  (`weishaupt-ebusd-config-extension-0.7.0`, 1 078 messages) that needs the fork ebusd build
  v26.1-weishaupt.2 or the matching add-on; a standard ebusd refuses them.
- Every message now carries a `crc` column (the register checksum), ignored by a standard ebusd.
- Names, types and the metadata structure are unchanged; the metadata asset is unchanged in content
  (669 messages, the carriers excluded).

## 0.6.2 (2026-11-20)

Documentation only: the same definitions as 0.6.1, 1 073 messages loaded by ebusd. Changes to the
installation notice after a second cold read:

- No live write command as an example: placeholders, and a table "What can be written" of the 92
  settings by circuit and name with values, step, unit and source address, generated from the
  metadata by `scripts/settings-table.py`; what ebusd enforces (the CSV range and the value
  lists, not the step, not a range kept only in the metadata), verified with the build and no bus.
- One way to a shell in the add-on (Advanced SSH & Web Terminal, protection mode off, `docker
  exec`); the dry check as its own step before the restart.
- The add-on repository's store address next to its browsable one; start with the
  write-capable add-on when you mean to write; nothing carries over between two add-ons.
- The date and time broadcast no longer given as a command: what the controllers other than the
  clock master do with its outside temperature is not established; the integration sends it.
- Plain ebusd with the build: executable bit, 64-bit ARM and x86 only, packaged ebusd replaced by
  its updates, the official Docker image.
- Where to report a problem (issues of `aghulas/weishaupt-ebus`), and more terms in the glossary.

## 0.6.1 (2026-11-20)

First release not flagged pre-release. No message, field or type changes: 1 073 messages loaded
by ebusd, as in 0.6.0.

- Installation notice rewritten after a cold read by someone without context: use with a plain
  ebusd and with the Home Assistant add-on, each ending in a check with its expected answer; the
  write-capable ebusd and how to tell which one runs; how to write; known limits; counts with
  their origin; glossary.
- Label of operating phase 9 (`ForcedVenting`) accepted for its wording; nothing is provisional.
- Stated as not established: whether the other programs of `75.w.fs2` are shared with `35.w.fs1`,
  and what the participant at master `00` / slave `05` is.

## 0.6.0 (2026-11-20, pre-release)

**Last breaking release before 1.0.** Names of messages and fields, types and metadata schema are
frozen towards 1.0. 1 073 messages loaded by ebusd (669 in metadata, 949 fixtures).

- **`75.w.fs2` `RoomSetbackTemp`, `RoomFrostProtectionTemp`**: write lines removed (read only;
  shared with `35.w.fs1` on the test installation).
- **`51.w.em2`, `52.w.em3` `MixerPump`**: retyped from `UIN` (`0` / `1`) to value list
  `0=off;1=on`.
- **`15.w.ka` `LegionellaStartTime`**: retyped from `UIN` (quarter-hour count) to `TTQ` (`hh:mm`).
- **`15.w.ka` `DHWExceeded` → `DHWExcessTemp`**: renamed, unit `°C` → `K`, `renamed_from` in
  metadata.
- **`HcMode` (`50.w.em1`, `51.w.em2`, `52.w.em3`)**: 18 unknown bits renamed to `ukn<byte>_<bit>`
  (`ink1_*` → `ukn1_*`, `ink2_*` → `ukn2_*`, `opmode_4..7` → `ukn3_4..7`), with field-level
  `renamed_from` in metadata (schema stays 1).

## 0.5.15 (2026-11-20, pre-release)

- Added `shared_with` in metadata on the 21 slots of heating program 1 and the setback / frost
  setpoints of `75.w.fs2` (pointing to `35.w.fs1`); updated comments in English and French.
- Corrected `CalorifierExcessTemp` comment to name buffer storage (parameter 561).
- 1 075 messages (unchanged from 0.5.14).

## 0.5.14 (2026-11-19, pre-release)

- Added 99 read-only messages established by the register survey + vendor service tool / manual
  (system manager, room units, heating modules, boiler `EventCounters`). 1 075 messages.
- Removed duration units (`h`, `min`, `s`) from the five clock / timestamp fields of `50.w.em1`.

## 0.5.13 (2026-11-19, pre-release)

- Comments only: settled `PowerDemand` request state values from ten days of telegrams and
  `ControlVariation` values 0 and 1 from the room-unit manual (parameter 315). 976 messages.

## 0.5.12 (2026-11-19, pre-release)

- Metadata only (CSV identical to 0.5.11): added `absent` marker on 22 temperature fields (-40.0
  boilers, -100.0 system manager and heating modules); updated modulation limit labels.

## 0.5.11 (2026-11-19, pre-release)

- Added writable holiday dates and `ControlVariation` of the three room units, plus cascade
  modulation limits (`ModulationMax`, `ModulationMin`, P535/P536) on `15.w.ka` (94 writable
  settings, 976 messages).
- Included metadata step 0.5.10 (room-unit `PowerDemand` unused fields marked `skip`).

## 0.5.9 (2026-11-19, pre-release)

- Added five passive `PowerDemand` (`05 07`) messages (`bc1`, `bc2`, `fs1`, `fs2`, `fs3`).
  930 messages.

## 0.5.8 (2026-11-19, pre-release)

- Added write lines for the remaining four programs of `f5.w.fs3` and the hot-water and
  circulation programs of `50.w.em1` (252 writable program slots in all). 925 messages.

## 0.5.7 (2026-11-19, pre-release)

- Added write lines for heating program 1 of `f5.w.fs3` (21 slots). 799 messages.

## 0.5.6 (2026-11-18, pre-release)

- Added write lines for the five weekly programs of `35.w.fs1` (105 slots), five choice settings
  (`DHWLegionellaDay`, `CircWithLegionella`, `HolidayTempLevel`), and `Broadcast/Datetime`.
  778 messages.

## 0.5.5 (2026-11-18, pre-release)

- Metadata only (CSV identical to 0.5.4): added write ranges for setback setpoints and heating
  curves, unified `comfort` risk class on room and hot-water setpoints.

## 0.5.4 (2026-11-18, pre-release)

- Added writable flow limits (`SupplyMaxTemp`, `SupplyMinTemp`) of `50.w.em1` from source `ff`
  (66 writable settings). 662 messages.

## 0.5.3 (2026-11-18, pre-release)

- Added 42 writable settings captured on site (64 in all) and 5 reads across `15.w.ka`, `50.w.em1`,
  `52.w.em3` and the three room units. 660 messages.

## 0.5.2 (2026-11-18, pre-release)

- Added `RoomFrostProtectionTemp` (`fs1`) and `GradientCurve` (`em3`) writes (22 in all).
  613 messages.

## 0.5.1 (2026-11-18, pre-release)

- Added `RegulationP`, `RegulationI` (`ka`) and `BoilerMCBoostTemp` (`fs1`) writes (20 in all).
  611 messages.

## 0.5.0 (2026-11-18, pre-release)

- Breaking: renamed `ka/DHWOperationMode` to `ka/DHWLoadingPriority` (with `renamed_from`).
- Fixed `HcMode` decoding when a heating module has no outside sensor (-100.0).
- Added `value_labels` in metadata and full ebusd-verified fixtures (schema 2, 566 readings).
  605 messages.

## 0.4.0 – 0.4.3 (2026-11-18, superseded and deleted online)

- `0.4.3`: first release carrying `weishaupt-metadata.json` (schema 1) and `weishaupt-fixtures.json`.
- `0.4.2`: added boiler info values i39, i44, i45 (605 messages).
- `0.4.1`: added boiler info values i31, i33, i34, i35, i37; fixed `BurnerServiceHours` ×10 factor
  (599 messages).
- `0.4.0`: exposed `FirstByte` validity guard on all `50 00` memory reads (588 messages).

## 0.1.0 – 0.3.2 (2026-11-17 – 2026-11-18, superseded and deleted online)

- `0.3.2`: boiler fault counters as seven ≤10-byte reads with `FirstByte`.
- `0.3.0` / `0.3.1`: first French archive (`src/fr.yaml`), vendor terminology and owner wording.
- `0.1.0` – `0.2.0`: initial compiled CSV archives from TypeSpec (`src/wolf/`).
