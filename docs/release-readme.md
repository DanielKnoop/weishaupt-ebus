# Weishaupt / Kromschröder definitions for ebusd — @VERSION@

eBUS message definitions for Weishaupt WTC condensing boilers and their Kromschröder WCM
controllers, compiled to ebusd CSV: the system manager (WCM-KA, also called cascade manager),
the heating modules (WCM-EM) and the room units (WCM-FS). These devices identify themselves on
the bus as manufacturer `Kromschroeder`. Unofficial: not made or endorsed by Weishaupt or
Kromschröder.

**Clients.** 3.0 renames values a client reads or writes ("Changes" at the end of this notice
says which). The Home Assistant integration [ha-weishaupt](https://github.com/aghulas/ha-weishaupt)
reads 3.x from 2.0.0 on, the MQTT bridge [weishaupt2mqtt](https://github.com/aghulas/weishaupt2mqtt)
from 0.2.0 on; with an earlier integration or bridge, stay on 2.5.1. **3.1 needs ha-weishaupt
2.1.0 and the bridge / add-on Weishaupt2MQTT 0.2.1, or later.** With an older integration or
bridge, stay on 3.0.2: otherwise the "flue gas temperature" of the boiler status (key
`fluegastemp`) disappears and its entity goes unavailable without a replacement, because 3.1
reads that byte as `storagetemp`. On a gas boiler of the WTC-A series whose automat has software
12.00 or 03.15, the boiler status moves from `KaStatus` to `ga12/Status` or `ga315/Status`, in a
device of the new type `gas_boiler_a`, which only those versions know. On an oil boiler WTC-OB,
the status it broadcasts is decoded as `ob/Status` with the meaning of the oil automat (see
"Known limits").
**3.2 renames two values of the oil boiler WTC-OB** (`systempressure` → `waterpressure`,
`SystemPressureMin` → `WaterPressureMin`): use it with the ha-weishaupt and Weishaupt2MQTT
releases that ship 3.2.0, which move the entities; with an older client stay on 3.1.2. With plain
ebusd, scripts that name the former keys or topics are to be changed ("Changes").

**Checked on one installation:** two Weishaupt WTC-GB 250 condensing boilers in cascade
(automat software 11.04), a WCM-KA 3.0 system manager, two WCM-EM heating modules and two WCM-FS
room units, one of them addressed for heating circuits 1 and 2; three heating circuits. Other
equipment may answer differently. The file of the oil boiler WTC-OB (`08.w.ob.HW5103`, from
2.4.0, read only) rests on third-party data: the reads one owner of a WTC-OB 35-B reported, see
"Known limits". So do the files of the gas boilers of the WTC-A series (`08.w.ga12.SW1200`,
`08.w.ga315.SW0315`, from 3.1.0, and `08.w.ga306.SW0306`, from 4.0.0, read only): captures and
reads of four other installations.

**Your responsibility.** Reading changes nothing. Writing changes the settings of a gas heating
appliance: do it only if you understand the setting, note its value first, and expect no help
from the manufacturer for an installation changed this way. When in doubt, leave settings to
your heating installer.

<!-- RC-BEGIN -->
## Testing the release candidate

This is a release candidate, @VERSION@: a GitHub pre-release, not the Latest release. The Latest
release stays the previous stable one until the final release of the same number, which follows
when the candidates bring no report that needs a change (a second candidate otherwise). Nothing
updates to a candidate by itself; each of the three ways below is a choice, and undone the same way.

- **Stock ebusd** (or the Home Assistant ebusd add-on): download the archive of this pre-release
  from its release page,
  `https://github.com/aghulas/ebusd-configuration/releases/tag/weishaupt-@VERSION@`, and point
  `--configpath` at the unpacked folder, as described in "Read with a plain ebusd" and "Read with
  the Home Assistant ebusd add-on" below. Back: point `--configpath` at the folder of the Latest
  release again.
- **Add-on Weishaupt2MQTT 0.6.1 or later** (0.6.0 carries no candidate): switch its option
  `definitions_preview` on (off by default) and restart the add-on: it then runs the release
  candidate it bundles instead of the stable definitions; the log's first lines say which set runs.
  Each add-on release bundles one candidate and its release notes name it: take the one that
  names @VERSION@. Back: switch the option off and restart.
- **Home Assistant integration**: the candidate's metadata comes with a beta of the integration
  (2.7.0b1 and later; each beta's release notes name the candidate it carries): show the beta
  versions of the integration in the Marketplace and install the one that names @VERSION@.

Reports on a candidate, good or bad, are what decide the final release: see "Report a problem"
(the add-on's GitHub report gathers everything a report needs).
<!-- RC-END -->

## Use

Two ways. In Home Assistant, the MQTT bridge described first below, which needs nothing from this
archive. Anywhere, ebusd with the files of this archive, described after it.

What you need for the second: an eBUS adapter connected to the bus of the WCM controllers, and
ebusd (any 26.1 build both reads and writes the settings here — see "Write"; the fork build only
adds the composite-read distribution). In Home Assistant that is the add-on **eBUSd** (stock) or
**eBUSd (Weishaupt CRC)** (the fork build); either writes these settings.

The files are installed by pointing ebusd at the unpacked folder with `--configpath`. ebusd then
uses these files instead of the definitions it would fetch online: message and entity names
change for an installation that used other definitions before (MQTT topics, automations).

### Home Assistant: the MQTT bridge (recommended)

For Home Assistant the recommended way is the add-on **Weishaupt2MQTT**
([aghulas/weishaupt2mqtt](https://github.com/aghulas/weishaupt2mqtt)): one add-on with ebusd, these
definitions and a bridge that publishes the heating system as JSON on MQTT (`weishaupt/…`) and
takes guarded write commands, off by default. For MQTT alone (your own MQTT sensors, another
tool) you then need **nothing from this archive**: the add-on downloads the definitions itself
when it is built, and no `--configpath`, no `ebusctl` and no copy into an add-on folder is
involved. The same holds with the integration ha-weishaupt from its version 1.5.0 (step 5).

1. An eBUS adapter reachable over the network, and the **Mosquitto broker** add-on with the MQTT
   integration. Stop any ebusd add-on that uses the adapter.
2. In the add-on store, ⋮ → Repositories, add `https://github.com/aghulas/ha-addons#weishaupt`
   (see "Write" below for what that address is) and install **Weishaupt2MQTT**; it is built on your
   machine, which takes several minutes.
3. Set its option `ebus_device` to your adapter (ebusd's form, for example `ens:<address>:9999`)
   and start it.
4. Check: *Settings → Devices & services → MQTT → Configure → Listen to a topic*, `weishaupt/#`.
   `weishaupt/bridge/state` reads `online`, `weishaupt/bridge/info` lists the devices found, and
   one `weishaupt/<device code>/state` per device follows.
5. For entities, the panel and confirmed writes, the integration
   [ha-weishaupt](https://github.com/aghulas/ha-weishaupt), **1.5.0 or later**: *Settings →
   Devices & services → Add integration → Weishaupt → Weishaupt2MQTT (MQTT bridge)*, with the
   base topic `weishaupt`. Earlier versions cannot create their entry with the bridge alone; an
   entry that already exists against an ebusd add-on is switched from its *⋮ → Reconfigure* menu
   (1.4.0 or later). Its README, "With Weishaupt2MQTT (MQTT)", says what differs in that mode.

The bridge's README is the manual: the options, the first start, the topics, how to write a
setting or a program over MQTT, how to undo, and its own limits (read them; take the bridge
0.1.4 or later: in 0.1.3 the clock option stopped all reading and `online` did not follow the
bus). The
bundled definitions are those of the add-on's version, which may be older than this archive:
`weishaupt/bridge/info` gives `definitions_version`. Checked on the same single installation.

The rest of "Use" is the other way: ebusd alone, with these files, for use without Home Assistant
or with ebusd's own MQTT or `ebusctl`.

### Read with a plain ebusd

1. Download `@BASE@.tar.gz` (English comments) or the same name ending in `-fr` (French comments)
   or `-de` (German comments) or `-nl` (Dutch comments) or `-pl` (Polish comments) or `-it` (Italian comments) and `sha256sums-@VERSION@.txt` from the release page, check and unpack (this notice uses
   `@NAME@`, the archive it came in):

   ```sh
   sha256sum -c --ignore-missing sha256sums-@VERSION@.txt    # macOS: shasum -a 256 -c --ignore-missing …
   tar xzf @NAME@.tar.gz
   ```

2. Optional dry check, without a bus: `ebusd -f --checkconfig --configpath=/path/to/@NAME@`
   prints `found messages: @COUNT@ (…)` and no error.

3. Start ebusd on the folder, with a scan so that each device gets its file (the scan asks every
   device for its identification), and keep your other options (adapter, MQTT, and `--address`
   if you set one):

   ```sh
   ebusd --scanconfig --configpath=/path/to/@NAME@ --device=<your adapter> …
   ```

4. Check, once the scan has run (a minute or two):

   ```sh
   ebusctl scan result                 # one line per device: address;manufacturer;ID;software;hardware
   ebusctl info                        # version, signal, then one "address …" line per device
   ebusctl read -c ka OutsideTemp      # a temperature in °C
   ebusctl read -c ka LegionellaStartTime   # a time, e.g. 08:30
   ```

   On the test installation `scan result` lists twelve addresses, for example
   `15;Kromschroeder;W ;6618;-` (system manager) and `08;Kromschroeder;W?;1104;0501` (boiler
   automat; ebusd prints the identification as the devices send it, `W` and a second character
   that differs): nine get a file (`08`, `18`, `15`, `50`, `51`, `52`, `35`, `75`, `f5`), three none
   (`05`, `0c`, `f6`), which is expected. `ERR: element not found` on a read means the file of
   that device was not loaded (see "Device identification" under Known limits).

### Read with the Home Assistant ebusd add-on

The steps are the same for the stock add-on "eBUSd" and for "eBUSd (Weishaupt CRC)" (see
"Write"). The add-on's `/config` is a folder of its own, `/addon_configs/<prefix>_ebusd/` on the
host (the prefix depends on the add-on repository; `ls /addon_configs/` shows it): not the
`/config` folder of Home Assistant.

**A shell inside the add-on**, for the checks below: install the add-on **Advanced SSH & Web
Terminal** (community add-ons), switch its **Protection mode** off on its own Info page, open it,
then `docker ps` shows the ebusd add-on's container (`app_<prefix>_ebusd` on the test
installation); every command below runs as `docker exec <container> <command>` (prefix both with
`sudo` if your user needs it). This is the route used on the test installation. The ebusd add-on's
own documentation also offers a terminal under **Open Web UI**; that page was not opened there.

1. Copy the unpacked folder `@NAME@` into `/addon_configs/<prefix>_ebusd/` (Samba share
   `addon_configs`, the Studio Code Server add-on, or SSH).
2. In the add-on's **Configuration**, **Additional ebusd options (one flag per entry)**, add two
   entries, each in a field of its own, and keep the others (`--mqttjson`, and `--address=…` if
   one is there):

   ```text
   --scanconfig
   --configpath=/config/@NAME@
   ```

3. Dry check, before the restart: `docker exec <container> ebusd -f --checkconfig
   --configpath=/config/@NAME@` prints `found messages: @COUNT@ (…)` and exits; it reads the
   files only and opens no adapter.
4. Restart the add-on and wait for the scan (a minute or two).
5. Check with the `ebusctl` commands of step 4 above, each as `docker exec <container> ebusctl …`,
   with the same expected answers.

Home Assistant integrations reach the add-on's ebusd by its internal host name (`<prefix>-ebusd`,
port 8888) without publishing a port. Publishing 8888 on the add-on's **Network** page opens
ebusd's command port, writes included, to your whole network.

With the MQTT integration file the add-on seeds (`mqtt-hassio.cfg`, `filter-direction = r|u`),
Home Assistant gets read-only entities; writable messages become entities only if you change
that filter (see "Write" below before enabling writes), and from 4.0.0 the installer settings
only if `filter-level` takes `install` too (see "Access levels" under "Write").

### Write

**The ebusd build and the checksum.** Each write telegram carries a checksum over its register and
value. The official `ebusd 26.1` does not compute it yet (john30/ebusd#1825) and sends a
placeholder; the build [@EBUSD@](https://github.com/aghulas/ebusd/releases/tag/@EBUSD@) computes
it. Every setting in the table below is on a non-boiler controller — the system manager (`ka`), the
heating modules (`em1`–`em3`) and the room units (`fs1`–`fs3`) — and these accept the placeholder
and take the value, so a stock `ebusd 26.1` writes them all end to end (established on the system
manager, a room unit and a heating module, sources `ff` and `31`; the boiler automats are never
written). The build stays useful for reads — it distributes the composite reads and
loads message IDs longer than 7 bytes — but it is not required to write the settings here. To run
it anyway (for the composite reads, or by preference):

- **Home Assistant:** in the add-on store, ⋮ → Repositories, add
  `https://github.com/aghulas/ha-addons#weishaupt`. That form is for the add-on store only: in a
  browser it opens the default branch `main`, not this add-on; the page to read is
  `https://github.com/aghulas/ha-addons/tree/weishaupt`. Install **eBUSd (Weishaupt CRC)**; it is
  built on your machine at install (there is no prebuilt image), so the install takes a while.
  If the stock eBUSd runs, stop it (one adapter, one add-on) and set the new one up as above: its
  folder, options and host name are its own, nothing carries over, so copy the definitions and
  enter the options again.
- **Plain ebusd:** the release holds two static executables, `ebusd-aarch64` (64-bit ARM) and
  `ebusd-amd64` (64-bit x86); no other machine is built for (no 32-bit ARM). They have MQTT, no
  TLS, no KNX. Check yours against its `sha256sums.txt`, make it executable (`chmod +x`), and
  start it by its own path with your usual options. Keep it apart from a packaged ebusd (for
  example `/usr/local/bin/ebusd-weishaupt`, with the service pointed at it): an update of the
  package replaces a packaged `ebusd` with the stock build. In Docker, mount it into the official
  image and start it as the entry point: `docker run --entrypoint /ebusd-weishaupt -v
  /path/to/ebusd-amd64:/ebusd-weishaupt:ro … john30/ebusd:v26.1 <your options>`.

**Which ebusd runs.** The first line of `ebusctl info` is the version of the running ebusd: the
build shows `version: ebusd 26.1.p20261120`; a stock 26.1 shows another string (for example
`26.1.26.1`). Which one you started: in Home Assistant, the add-on's Info page names **eBUSd
(Weishaupt CRC)** with a version matching `@EBUSD@`; on a plain install, the executable
you start is the one whose checksum matches the release's `sha256sums.txt`
(`sha256sum /path/to/ebusd`). The Home Assistant integration tells the two builds apart by
itself, without sending anything: the attribute `run_time_checksum` of its write switch reads
`present` with the build and `absent` with a stock ebusd.

**Access levels (from 4.0.0).** The settings the room unit, the heating module and the system
manager show only on their installer level (menu key held 3 s) have their write line at the
ebusd access level `install`: the column *Level* of the table below, 41 write lines. ebusd
hides a line with a level from every client not granted it, so without it `ebusctl find -w`
does not list these settings and `ebusctl write` answers `ERR: element not found` and sends
nothing (also `write -h` with the bytes). Reading them needs no level. To write them, start
ebusd with `--accesslevel=install` (plain ebusd, or one more entry in the add-on's **Additional
ebusd options**), or grant `install` to one user in an ACL file (`--aclfile`) and use that user.
Home Assistant discovery (`mqtt-hassio.cfg`) also filters on the level: with
`filter-level = ^$` (the file's default) it announces no line with a level, so to get these
settings as entities change it to `filter-level = ^$|install`, besides `filter-direction`. The
MQTT bridge's add-on (Weishaupt2MQTT) grants its ebusd `install` from 0.6.0 (bridge 0.5.0), the
first version to take definitions 4.x; its installer switch stays the gate.

**How to write.**

- **Before:** read the value and note it (`ebusctl read -f -c ka BlockingTime`). **After:** read it
  again with `-f` (from the device, not ebusd's cache); only that read shows that the value was
  taken. To restore, write the noted value.
- **The command** is `ebusctl write -s ff -c <circuit> <name> <value>`, with the circuit, name
  and range of the table "What can be written" below. `ebusctl find -w -c <circuit>` lists the
  writable names of a circuit, without their range.
- **Source address.** The devices acknowledge a write from any address but take most settings
  only from `ff`, the address of the vendor's service tool, hence `-s ff`. Taken from ebusd's own
  address (no `-s`): the flow limits `SupplyMaxTemp` and `SupplyMinTemp` of `51.w.em2` and
  `52.w.em3` (the column "Source" of the table) and every program slot. A wrong source is
  acknowledged and not taken: only the read-back shows it.
- **Not while the vendor's service tool is connected** to the bus: it uses `ff` too.
- **Program slots** (`ebusctl write -c <circuit> <HCProgram…> "<end>;Enabled;<start>;Enabled"`)
  take four values, end first: the field order of the message is `totime`, `toenabled`,
  `fromtime`, `fromenabled`, times in quarter hours (`06:30`, `18:00`). Written programs: the five
  of `35.w.fs1` and of `f5.w.fs3`, the hot-water and circulation programs of `50.w.em1`.
- **Date and time** (`Broadcast/Datetime`): not given here as a command. Its first field is an
  outside temperature; the clock master replaces it with its own sensor within a minute, but what
  the other controllers do with the value sent meanwhile is not established. The Home Assistant
  integration sends it, with the outside temperature the clock master last sent, at second 00 of
  the minute it carries: a late broadcast sets the installation late until the next one.
- **Settings to treat with care:** `ControlVariation` of the room units, one of `ConstantFlow`
  (constant flow temperature), `Outside` (outside temperature, the factory setting),
  `OutsideAndRoom` (outside and room temperature) and `Room` (room temperature) (while
  `ConstantFlow` was set on site, the heating modules raised their flow setpoint, on one circuit
  to its maximum; with `OutsideAndRoom` or `Room` set and the room above its setpoint, the room
  unit withdrew its heat demand); the holiday years `HolidayStartYear` and `HolidayEndYear` (the
  year on two digits, 0 = no period; range 0 to 99 since 3.9.0, before which no client offered
  them);
  the settings of `15.w.ka`, which act on the whole cascade.
- **Write sparingly.** The devices keep their settings over a power cut; how many writes their
  memory bears is not known.
- **A stock ebusd is enough for these writes.** The system manager, the room units and the heating
  modules take a write with a placeholder checksum (established 2026-11-22/23 on `15`, `35` and
  `51`, sources `ff` and `31`), so the build's run-time checksum is not needed for them. The boiler
  automats are never written; whether one would check the checksum is untested, so do not write a
  boiler with a stock ebusd.

The MQTT bridge (see "Home Assistant: the MQTT bridge" above) and the Home Assistant integration
[ha-weishaupt](https://github.com/aghulas/ha-weishaupt) do all this for you (build check, source
address, read-back, a confirmation for the settings that act on the regulation).

### What can be written

The 87 settings by circuit and message name (the six holiday dates of `fs2` are those of `fs1`,
one period for both, written on `fs1`; their write lines stay in the CSV). *Values*: the range ebusd refuses to leave (`ERR:
argument value out of valid range`, nothing sent), or the value list (an unknown entry: `ERR:
element not found`). `*`: the range is in the metadata only (the CSV cannot carry it); ebusd does
not refuse a value outside it. Until 3.8.0 the holiday years had no range (`none`); the Home
Assistant integration did not offer these six in its 2.x versions. *Step*: the step of
the setting; ebusd does not refuse a value off the step. *Source*: `ff` = `-s ff`, `31` = ebusd's
own address. *Level*: `install` = written only by an ebusd client granted that access level (see
"Access levels" under "Write"). Generated from `weishaupt-metadata-@VERSION@.json` by `scripts/settings-table.py` of
the workbench.

<!-- SETTINGS-TABLE-BEGIN -->
| Circuits | Message | Values | Step | Unit | Source | Level |
|---|---|---|---|---|---|---|
| ka | `BlockingTime` | 0 to 30 | 1 | min | `ff` | `install` |
| ka | `CalorifierSwitchDiff` | 1 to 7 | 0.5 | K | `ff` | `install` |
| ka | `ChangeOverTime` | 0 to 250 | 1 | h | `ff` | `install` |
| ka | `CircWithLegionella` | off, on |  |  | `ff` | `install` |
| ka | `DHWLegionellaDay` | off, Monday, Tuesday, Wednesday, Thursday, Friday, Saturday, Sunday |  |  | `ff` | `install` |
| ka | `DHWLoadTime` | 0 to 180 | 10 | min | `ff` | `install` |
| ka | `DHWSetpoint` | 40 to 60 | 0.5 | °C | `ff` | `install` |
| ka | `DHWSwitchDiff` | -10 to -1 | 0.5 | K | `ff` | `install` |
| ka | `DeCoupleMaxTemp` | 8 to 78 | 0.5 | °C | `ff` | `install` |
| ka | `DeCoupleMinTemp` | 8 to 78 | 0.5 | °C | `ff` | `install` |
| ka | `LegionellaCirculationTime` | 180 to 1200 | 60 | s | `ff` | `install` |
| ka | `LegionellaSetpoint` | 40 to 80 | 0.5 | °C | `ff` | `install` |
| ka | `ModulationMax` | 30 to 100 | 1 | % | `ff` | `install` |
| ka | `ModulationMin` | 30 to 100 | 1 | % | `ff` | `install` |
| ka | `RegulationI` | 10 to 200 | 1 |  | `ff` | `install` |
| ka | `RegulationP` | 10 to 300 | 1 |  | `ff` | `install` |
| ka, em1, fs1, fs2, fs3 | `SupplyMaxTemp` | 8 to 82 | 0.5 | °C | `ff` | `install` |
| em1, em2, em3, fs1, fs2, fs3 | `GradientCurve` | 2.5 to 40 * | 0.5 |  | `ff` |  |
| em1, em2, em3, fs1, fs3 | `RoomFrostProtectionTemp` | 4 to 16 | 0.5 | °C | `ff` |  |
| em1, em2, em3, fs1, fs2, fs3 | `RoomNormalTemp` | 16 to 35 | 0.5 | °C | `ff` |  |
| em1, em2, em3, fs1, fs3 | `RoomSetbackTemp` | 10 to 21.5 * | 0.5 | °C | `ff` |  |
| em1, em2, em3, fs1, fs2, fs3 | `SummerWinterChangeOverTemp` | 8 to 30 | 0.5 | °C | `ff` |  |
| em1, fs1, fs2, fs3 | `SupplyMinTemp` | 8 to 82 | 0.5 | °C | `ff` | `install` |
| em2, em3 | `SupplyMaxTemp` | 8 to 82 | 0.5 | °C | `31` | `install` |
| em2, em3 | `SupplyMinTemp` | 8 to 82 | 0.5 | °C | `31` | `install` |
| fs1, fs2, fs3 | `BoilerMCBoostTemp` | 0 to 20 | 0.5 | K | `ff` | `install` |
| fs1, fs2, fs3 | `ControlVariation` | ConstantFlow, Outside, OutsideAndRoom, Room |  |  | `ff` | `install` |
| fs1, fs2, fs3 | `DHWSetpoint` | 40 to 60 | 0.5 | °C | `ff` |  |
| fs1, fs2, fs3 | `FrostProtectionLimitTemp` | -20 to 0 | 0.5 | °C | `ff` | `install` |
| fs1, fs3 | `HolidayEndDay` | 1 to 31 | 1 |  | `ff` |  |
| fs1, fs3 | `HolidayEndMonth` | 1 to 12 | 1 |  | `ff` |  |
| fs1, fs3 | `HolidayEndYear` | 0 to 99 | 1 |  | `ff` |  |
| fs1, fs3 | `HolidayStartDay` | 1 to 31 | 1 |  | `ff` |  |
| fs1, fs3 | `HolidayStartMonth` | 1 to 12 | 1 |  | `ff` |  |
| fs1, fs3 | `HolidayStartYear` | 0 to 99 | 1 |  | `ff` |  |
| fs1, fs2, fs3 | `HolidayTempLevel` | Antifreeze, Setback |  |  | `ff` |  |
| fs1, fs2, fs3 | `SwitchOnRuntime` | 0 to 240 | 15 | min | `ff` | `install` |
<!-- SETTINGS-TABLE-END -->

### Hypotheses (level NOT_YET_CONFIRMED)

Some read-only messages are in the archive at the ebusd access level `NOT_YET_CONFIRMED`: their
meaning comes from the vendor's service tool alone (its forms and symbol files), and no display
comparison has established it. Most answered on the test installation. The RAM bytes of the older
gas automats (`ga315`, software 03.15; `ga12`, 12.00) have **no recorded bytes behind them**: no test
installation has these automats, and the ground is that they answer the established `50 00`
reads of their EEPROM. One owner of a WTC 15-A reports that those of `ga12` answer, most of them in step
with the status broadcast; those of `ga315` were never read. If you own one, your raw bytes beside the
panel are wanted. The same holds for the `Fb` reads of
the remote controls WCM-FB (in `35.w.fs1` and `75.w.fs2`, for hardware `0000` only): no remote control has
answered them; the FS 2.0 room units answer the same `09 02` requests. ebusd hides them from every client
not granted that level (`find`, `read`, MQTT, Home Assistant discovery), so an installation sees
nothing of them unless its owner asks. Their comments end with "hypothesis, not established";
the metadata gives each one `status: "hypothesis"` and what to compare on the panel.

To check one against your panel: start ebusd with `--accesslevel=install;NOT_YET_CONFIRMED`
(or `NOT_YET_CONFIRMED` alone), read the message (`ebusctl read -f -c em2 Adaptation`), compare
with the value the panel shows, and report it (see "Report a problem"; with the add-on 0.6.0, its
GitHub report carries the experimental reads). A confirmed hypothesis
loses the level in a later release; a refuted one is removed. Name, list and scale may change.

### Alternate paths (level service)

From 4.1.0, some read-only messages are a second, proven path to a value another message already
publishes: the oil automat's counter registers (thousands and remainder of burner starts, burner
hours and oil consumption, from 4.2.0 also both halves in one read, and the time since
service), its operating phase, flame and flow
temperature registers, the gas automats' burner hours register, and the system manager's
hot-water and circulation program slots read at `15`. They carry the ebusd access level `service`
on every line and are hidden from every client not granted it; the metadata lists them under
`alternates`, each naming its public twin. Read them with `--accesslevel=service` (added to any
level you already use), for example to compare a panel value with the register the panel reads.

### Report a problem

On https://github.com/aghulas/weishaupt-ebus/issues (or https://github.com/aghulas/ebusd-configuration/issues, beside the releases), with: the release you use, the output of
`ebusctl scan result` and of `ebusctl info` (replace the adapter's address and any host name),
what you ran and what it answered. A device that answers another identification than those
above, or gets no file, is worth a report: it is how the definitions reach another installation.

### Build from the sources

The archives are compiled from the branch `weishaupt` of
https://github.com/aghulas/ebusd-configuration (each release is the tag `weishaupt-X.Y.Z`). The
branch holds TypeSpec sources only, no CSV. To build them, in a fresh clone (a current Node.js LTS):

```sh
npm install   # not "npm ci": the branch has no lock file
npx tsp compile --emit @ebusd/ebus-typespec --option @ebusd/ebus-typespec.translations=src/fr.yaml src/main.tsp --output-dir outcsv.fr
```

(`npm run compile-en` builds English into `outcsv`; `src/de.yaml`, `src/nl.yaml`, `src/pl.yaml`,
`src/it.yaml` the other languages.) Then point ebusd's `--configpath` at the `@ebusd/ebus-typespec` folder of the output,
after copying its folder `wolf` to `kromschroeder` next to it: the devices identify as manufacturer
Kromschröder, so ebusd looks for their files in `kromschroeder/`, while the sources keep them in the
Wolf folder of upstream (the release archives hold the copy already).
`npm install` must fetch the library build named in `package.json` (`0.31.0-weishaupt.x`, with the
decorators `crc`, `wcrc` and `fills`): an error "Unknown decorator" on one of them means a
`node_modules` holding the stock library, for example copied from a clone of john30's repository;
delete `node_modules` and run `npm install` again. The same applies to an existing clone when a
release pins a newer library build (3.7.0 pins `0.31.0-weishaupt.3`): an error such as "Unknown
type" on `BI0_4` or `BI4_2` means `node_modules` still holds the previous build; delete
`node_modules` (and `package-lock.json` if one was created) and run `npm install` again. The branch is rebased on the upstream
repository from time to time: update a clone with `git fetch` and `git reset --hard origin/weishaupt`,
not `git pull`. Between releases it may hold changes that passed our checks but no real bus yet.

## Known limits

- **One installation checked** (see the top). Other models and software versions may differ.
  Compared since with the captures another project publishes from a second installation (one
  WTC 25-A, one room unit at `35`; third-party data, not a read of this project): the room-unit
  registers it reads and the three heating programs of `35.w.fs1` decode to its own values.
- **Boiler automats: software 1104 only.** The files of the two boiler automats
  (`08.w.bc1.SW1104`, `18.w.bc2.SW1104`) were established on WTC-GB automats that answer the
  scan with software `1104`; `SW1104` in the name makes ebusd load them for that software only.
  A WTC 25-A (software `0315`) is reported to answer the memory reads of `InstallerParameters1`
  to `5` with other contents, and the registers of other software are not established. An
  automat with another software (except 1200, 0315 and 0306, below) gets, at `08`, the upstream Wolf file `08..hc` (Wolf
  definitions, which decode nothing of a Weishaupt automat), at `18` no file. Renaming the file
  to drop `SW1104` loads it again, unchecked: compare each value with the boiler's display first,
  and report it (see "Report a problem"). From the vendor service tool's symbol tables (static
  analysis, no such automat read): the tool uses one memory layout for every software 11.xx of
  this automat generation; 10.xx differs in three live values of `Operation` and `FanOperation`;
  earlier versions also in the first fault counters and two temperatures; a WTC 25-A uses another
  layout altogether. Registers (`50 22`) are not covered by those tables.
- **Boilers C and D, heating modules #4 to #8: from the manuals, not read.** The system manager
  drives up to four boilers (addresses A to D, slaves `08`, `18`, `38`, `78`); heating modules
  EM#2 to EM#8 answer at `51` to `57`. The files of `38`, `78` and `53` to `57` repeat those of
  boiler 2 and module 3, whose requests do not depend on the bus address; no device at these
  addresses has been read (one module at `53` has been seen in a scan). On `em4` to `em8` the
  settings are read only: no write was tried on a module #4 to #8. Not covered: a fifth boiler
  (address E, `f8`, only without a system manager), automats with other software than 1104 in a
  cascade, room units #5 to #8. **Room unit #4 (`1c.w.fs4`), read only**: read on one installation, where
  the heating module of circuit 4 answers at `1c` because no room unit is fitted; ebusd then lists only the
  messages of the module. The messages of a real room unit are those of circuits 1 to 3, not read there.
- **Gas boilers of the WTC-A series (`08.w.ga12.SW1200`, `08.w.ga315.SW0315`), read only,
  third-party data.** This project has no such boiler. ebusd loads the first for an automat that
  answers the scan with software `1200` (seen on WTC 15-A, 25-A and 45-A), the second for
  software `0315` (WTC 15-A and 25-A); other software of this series still gets upstream's
  `08..hc`. Both read the status broadcast, with the phase names of the vendor manual of the
  WTC 15-A to 32-A. The 1200 file reads P31, P32, P41 and P42 from memory: established from
  memory dumps of one WTC 45-A taken around changes on its panel; the request itself was never
  seen answered by a 1200 automat. After 3.6.0 it also reads P34 (changed with the panel in the
  same dumps), P11 and P43 (placed by the vendor tool's table, one unchanged value each), with a
  request never seen answered by a 1200 automat either. The 0315 file reads P42 and P43 from memory, compared with
  the display of one WTC 25-A; P30 and P20 through the display, compared with the displays of
  two WTC 25-A (from 3.2.3; before, the two reads sent a wrong request and showed a wrong value);
  and, from 3.5.0, P20 and P30 from memory too, compared with the display of one WTC 25-A; from
  3.6.0 also P31 and P41 from memory, compared with the same display (the requests for P31 and
  P41 have not been seen answered yet). The flue gas byte of the broadcast is not established on these boilers.
- **Gas boiler automat software 03.06 (`08.w.ga306.SW0306`, from 4.0.0), read only, third-party
  data.** Loaded at `08` for software `0306` (seen on WTC 15-A), in place of upstream's `08..hc`;
  its reads go to `f6`, the automat's second participant. It sends only the three memory
  reads one WTC 15-A owner sent to `f6`, and reads only what that owner compared with the panel:
  P31, P41, P51, P52, from 4.3.0 also P20, P32, P34, P36, P37, P38, P50 and P53, and the counters
  I40 / I41 (both since a reset; I40 runs to 999, I41 was not seen above 255). No status broadcast of this
  software is on record, so it has none. On a single boiler without a device that addresses `08`,
  ebusd may not scan `08` at all and so not load the file: start it with `--scanconfig=08` there
  (the same holds for the other WTC-A files).
- **Oil boiler WTC-OB (`08.w.ob.HW5103`), read only, third-party data.** This project has no
  oil boiler. The file rests on the reads that the owner of one WTC-OB 35-B (automat software
  05.20, hardware 5103, single boiler without system manager) reported on
  https://github.com/aghulas/weishaupt-ebus/issues/2 and compared with the boiler's panel, and on
  the oil tables of the vendor service tool (static analysis). ebusd loads it for hardware
  `5103` only. Established that way: flow and return temperature, the heating-specialist
  parameters (P12 left out: it read 0 where the panel showed 1), the statistics, the F12 / W12
  counters, the history pointer and one history entry (entry 5, a W12, equal to the panel's
  fault memory 1). The fifteen manufacturer parameters are raw values without an established
  meaning. The phase of a history entry reads the oil automat's list (1 to 9 from its manual, 0
  idle, 12 seen once during a W12 cutoff; the labels of the new names follow the manual); the service
  counter is in hours and is a counter of its own: a WTC-OB 18-B H-O read 903 against 3661
  burner hours. History entries are numbered
  in memory order: the most recent is the one `FaultHistoryPointer` names, not entry 1. The
  other history entries share the layout of entry 5 but no F code was read yet. The nine
  registers added in 2.5.0 (i11 load, i12, i13, i31, i33, i34, register 466, register 1, P31)
  rest on one raw answer each from the same boiler, compared with its panel. So does
  `SensorValues` (3.1.1: i19 system pressure, field `waterpressure` from 3.2.0, i16, i30, i31,
  i36, i37 from the automat's memory), one answer with burner and pump off; the system pressure
  moves by 0.1–0.2 bar with the pump on or off. And `PumpLoad` (3.1.2: i22, the heating pump's set value in percent), two
  answers, pump off and pump just started with the burner off; not read while firing. `ErrorStatus` is
  the raw value of register 1, read 0 only: no fault has been pending there, so how the oil
  automat codes a pending fault is not known. The status this
  boiler broadcasts (`50 0a` from `f1`) decodes, from 3.0.0, as `ob/Status` with the oil
  meaning of its bytes: phase of the oil list, `flame`, `solenoidvalve1` / `solenoidvalve2`,
  `cutoff` (W12), `heatingrelease` (input H1), `diverterheating` / `diverterdhw`. **On a
  WTC-OB, `broadcast/KaStatus` therefore stays empty**, as does an own definition of `50 0a`
  without a source. Established on one boiler without system manager, source `f1`: a WTC-OB
  under a manager, or at another address, is not known; the bits not named were never seen set. Nothing is written, and no
  write of an oil boiler was captured. The German comments of this file are provisional (the
  German manual of the WTC-OB was not read); the Dutch ones follow the Dutch WTC-OB manual. A WTC-OB with another hardware gets no file from
  this folder: report it (see "Report a problem").
- **Device identification.** The files are named after the identification the devices answer to
  the scan: address, `W`, name (`15.w.ka`), and for the boiler automats the software
  (`08.w.bc1.SW1104`). A device that answers another identification gets no
  file from this folder, or the upstream Wolf file of the same address (`08..hc`, `50..mc`): its
  values are then decoded with another manufacturer's definitions. `ebusctl info` shows which file
  each address got.
- **Room unit 2 (`75.w.fs2`).** On the test installation one room unit is addressed for circuits
  1 and 2 and answers at `35` and `75`. `75` answers heating programs 1, 2 and 3, the stored
  hot-water and circulation programs, and the setback and frost setpoints from the store of `35`:
  they are read only in `75.w.fs2` and written through `35.w.fs1`. A room unit at `75` addressed
  for circuit 2 alone may keep its own.
- **Two copies of each circuit setting.** A room unit and its heating module answer the same
  setting registers as independent stores, sometimes with different values. On the test
  installation (active-heating test on circuit 2), the regulation loop follows the room-unit
  (`fs`) copy, while changing the heating-module (`em`) copy does not move the flow setpoint.
- **`ControlVariation` (`41 01`) of the room units.** Raw 0 to 3 are `ConstantFlow`, `Outside`,
  `OutsideAndRoom` and `Room`: 0 and 1 were written and read back through ebusd, 2 and 3 set
  with the vendor service tool on one room unit and read back; the tool lists its entries in
  the order of the values. Not verified: the names of 2 and 3 against the room-unit display, and
  what tells 2 from 3 in regulation (with either, the room above its setpoint, the room unit
  withdrew its heat demand).
- **Status broadcast of the system manager (`ka/Status`).** Established on one manager
  (software 66.18) with two WTC-GB, over ten days of telegrams compared with the manager's own
  registers. `boilerdemand` matched the power request to at least one boiler in 99.3 % of the
  telegrams; `pump` was off exactly while the three room units sent no heat demand; phase, load
  and flue gas never carried a value (phase 0, `load` and `fluegastemp` empty); `powerrequested`
  and `powerrequesttaken` were never set there (names and labels are those of the boiler status), and the bits not
  named were never seen set or are not explained. Not known: another manager software, one
  boiler or more than two under a manager.
- **System manager with a WTC-A (software 12.00 or 03.15) or a WTC-OB.** The status broadcast
  from `f1` goes to `ka/Status`, the manager's, whichever automat sits at `08`, once ebusd has the
  manager's scan answer; before that, and on a bus without a manager, to the boiler's `Status`
  (or `KaStatus`). Checked offline in ebusd 26.1 with the scan answers on record, both load
  orders; no such installation was read
  ([record](https://github.com/aghulas/weishaupt-ebus/blob/main/evidence/status-broadcast-owner.md)).
  `ka/Status` is defined in `broadcast.csv` with a condition on the scan answer at `15`, and
  ebusd prints its circuit `Ka`; it reads `-c ka` as before.
- **Room-unit hot-water and circulation programs** are stored only: on the test installation hot
  water follows the system manager's program (`50.w.em1`).
- **Boiler status: `powerrequested` and `powerrequesttaken`** (`fan` and `burnerstatus` up to
  2.x). In `Boiler1Status` and `Boiler2Status` the two values follow the power request the
  system manager sends to the boiler: on from the request to its end, also with the burner off,
  and off during post-purge (ten days of telegrams on the test installation, two WTC-GB under a
  system manager, and one start and one stop read against the fan speed). What tells the two
  apart is not established (`powerrequested` turns a moment first), nor what they do on a boiler
  without a manager. For the burner, read `operatingphase` (6 = burner in operation) and `flame`;
  for the fan, `FanOperation` of `bc1` / `bc2`.
- **`SwitchOnRuntime` (`10 01`):** published in minutes, 0 to 240 in steps of 15; the register
  counts quarter hours. 0 switches the start optimisation off (the manual's "off" below 00:15;
  a room unit took and returned 0, but its display was not read with 0 set). The upper limit:
  4 h set in the vendor service tool read raw 16 (240 min); through ebusd, raw values above 10 (150 min)
  were not written on the test installation.
- **`OperatingMode` (`12 01`), read only:** the value list is the one the vendor's eBUS /
  Modbus gateway manual gives for the operating mode (83272304, p. 46). That it is the list of
  this register rests on the value 11 (heating program 1), seen on the bus; the other values
  have not been read. Not defined on `15.w.ka` and `50.w.em1`.
- **`DHWLoadingPriority`:** `0` (`Priority`) and `2` (`Parallel`) are established; `1`
  (`Sliding`) follows by elimination. Read only.
- **`DHWExcessTemp`:** which vendor parameter it is, is not established.
- **`ForcedVenting` (operating phase 9):** never seen on the bus. The name is the phase 9 of the
  oil boiler WTC-OB (its manual, 83314005); a WTC-GB lists phases 0 to 8 only, and a WTC 15-A …
  32-A uses 9 for its post-purge.
- **Participant at master `00` / slave `05`:** answers the scan as Kromschröder with an empty ID
  (software `0120`) and scans the bus from master `00`. On the test installation it is the bus
  interface of the vendor's service tool, left connected (its version registers hold the version
  the tool displays for its interface); it is not a part of the heating system and no file is
  defined for it.
- **WRSol 2.40 (`tem/fc..wrsol.SW2422`, from 3.7.0): from a vendor document, not read.** Its
  seven addresses are those of the RAM map the vendor document "Implementierte eBUS-Befehle der
  Weishaupt-Geräte" (2007, chapter 11) gives for internal version 2.40. Each holds the value of
  the same name in the WRSol 2.0 file (software 2522), compared there with the display, at a
  constant shift between the two maps, and two published files for software 2422 use the same
  addresses; but no unit with software 2422 has been read next to its display. The two tank
  values are the storage tank's sensors TSO / TSU (`StorageTopTemp` / `StorageBottomTemp`); on
  other hydraulic variants than 54 which tank they measure is not established. Compare each
  value with the controller's display before relying on it, and report the result (see "Report
  a problem").
- **`storagetemp` of the boiler status:** a storage tank temperature in half degrees, compared
  with a display once (third-party data). Which sensor it is (buffer top B10 or bottom B11 on a
  WTC 15-A … 32-A) is not established; without such a sensor it is not available.
- **Absent temperature sensors** read as an ordinary number (-100.0 on the system manager and the
  modules, -40.0 on the boilers), not the eBUS replacement value.
- **Memory reads (`50 00`), field `firstbyte`:** `0` in a normal answer. Rarely the boiler returns
  the number of bytes asked for in `firstbyte` and zeros for the data: when `firstbyte` is not 0,
  discard the reading.

## Content and counts

- `kromschroeder/` — one file per device address: `08.w.bc1.SW1104`, `18.w.bc2.SW1104` (boiler
  automats 1 and 2, software 1104), `38.w.bc3.SW1104`, `78.w.bc4.SW1104` (boiler automats 3 and
  4 of a cascade, addresses C and D, from 3.3.0), `08.w.ob.HW5103` (oil boiler automat WTC-OB, hardware 5103,
  read only, from 2.4.0), `08.w.ga12.SW1200` and `08.w.ga315.SW0315` (gas boiler automats of the
  WTC-A series, software 12.00 and 03.15, read only, third-party data, from 3.1.0),
  `08.w.ga306.SW0306` (gas boiler automat of the WTC-A series, software 03.06, its reads sent to
  the second participant `f6`, read only, third-party data, from 4.0.0), `15.w.ka`
  (system manager), `50.w.em1` (heating circuit 1, the system manager's own direct
  circuit), `51.w.em2`, `52.w.em3` (heating modules EM#2 and EM#3, circuits 2 and 3), `53.w.em4` to
  `57.w.em8` (heating modules EM#4 to EM#8, circuits 4 to 8, settings read only, from 3.3.0), `35.w.fs1`,
  `75.w.fs2`, `f5.w.fs3`, `1c.w.fs4` (the room-unit addresses of circuits 1 to 4, circuit 4 read only), and
  `broadcast.csv`.
  The numbers are the vendor's circuit numbers. The folder also holds the upstream Wolf files that
  share it (the official configuration keeps Kromschröder and Wolf definitions in one folder).
- `tem/15..wrsol.SW2522` (from 3.4.0; `15..sol.SW2522` up to 3.6.x) — the WRSol 2.0 solar
  controller (circuit `wrsol`, `sol` up to 3.6.x), which answers the scan at `15` as
  manufacturer TEM with software 2522 (display version 2.51), whatever its device ID: storage
  tank top and bottom (named buffer tank up to 3.6.x), collector and collector maximum
  temperatures, partial and total yield, solar pump hours; read only, with `09 00`, third-party
  data. `tem/fc..wrsol.SW2422` (from 3.7.0) — the WRSol at internal version 2.40 (circuit
  `wrsol`, as the 2.0), which answers the scan at `fc` (master `f7`) as `TEM;WRSol;2422;1112`: the same
  seven values, at the addresses of the vendor's RAM map for that version, **not yet read on a
  unit with software 2422** (see "Known limits"). Only the upstream TEM files are left out of the
  folder. A WRSol with other software (the 2.1, software 0201) or at another address than `15`
  and `fc` is identified by the scan and gets no file:
  ebusd logs `no file from tem with prefix … found` or `unable to load scan config …` for it, as
  for any device without a file. 3.1.0 to 3.2.1 shipped a file of that name holding only the
  identification read, which ebusd refused after a scan; 3.2.2 to 3.3.x had no `tem/` folder.
- `broadcast.csv`, `memory.csv` — general files of the official configuration.
- `sha256sums.txt` — checksums of the files of the archive.

Counts, and where each comes from:

- **@COUNT@ messages** loaded by ebusd (`--checkconfig`): every read, write and passive line of the
  folders, the Wolf and general files included.
- **@META_COUNT@ messages** in the metadata file: the Weishaupt messages by name, a read and a write line of
  the same name counting once.
- **Written: 93 settings** of `15.w.ka`, `35.w.fs1`, `75.w.fs2`, `f5.w.fs3`, `50.w.em1`,
  `51.w.em2` and `52.w.em3` (88 numbers, 5 choices), **252 program slots** (the five programs of
  `35.w.fs1` and of `f5.w.fs3`, the hot-water and circulation programs of `50.w.em1`) and the
  date and time broadcast. Each of the 93 settings was changed by one step on the test
  installation, read back with the new value and restored; for the programs, one slot of each of
  the 12 was, the others follow the same register scheme. These writes went through ebusd with
  the files loaded, which sent each telegram only after matching it to a write line of the files.
  With the 2.x definitions the Home Assistant integration offered 83 of the 92: it left out
  `ControlVariation`, then a number, and the two holiday years of the three room units; which
  of them its 3.x versions offer, their release says. `ControlVariation` is a value list of four
  names, all four set (two through ebusd, two with
  the vendor service tool) and read back. Not verified: these names against the room-unit display
  with 2 or 3 set, and what tells 2 from 3 in regulation.

The release also holds `weishaupt-metadata-@VERSION@.json` and `weishaupt-fixtures-@VERSION@.json`
for user interfaces built on these definitions (labels, menus, write conditions; captured
telegrams with their decoded values), and `sha256sums-@VERSION@.txt`. ebusd needs none of them.

## Languages

One archive per language, with the same files, message, field and circuit names, value-list
entries (e.g. `BurnerInOperation`) and units: `@BASE@.tar.gz` with English comments, the same
name ending in `-fr` with French comments, `-de` with German comments, `-nl` with Dutch
comments, and from 4.0.0 `-pl` with Polish and `-it` with Italian comments. `read`, `write`, MQTT topics and automations work the same with any of them. French,
German and Dutch terms follow the vendor's manuals in that language where they print one; the
Dutch ones are those of the vendor's Belgian Dutch editions ("vertrektemperatuur",
"stookkring"). Polish and Italian are written by the project in ordinary heating vocabulary: no
Polish or Italian edition of the manuals was read.@PROVISIONAL_SENTENCE@ Wolf messages and the general files carry the comments of
the official configuration: English in `-fr`, German in `-de` where its German translation file
has a key for them, English in `-nl`, `-pl` and `-it` except where a key of that language's
file equals their comment ("temperature", "date", "time", "hours", "minutes", "outside temperature", "percent":
one line of `broadcast.csv`, a few lines of `kromschroeder/broadcast.csv` and of
`kromschroeder/08..hc.csv`).

The metadata file has every label (devices, menus, messages, fields, value-list entries, fault
codes) in the same languages: English, French, German and Dutch since 3.0.1, Polish and Italian
since 4.0.0. German, Dutch, Polish and Italian labels are proposed (`status.languages`): the
German and Dutch ones follow the same manuals, the Polish and Italian ones no manual; no German-,
Dutch-, Polish- or Italian-speaking reader has checked them yet; corrections are welcome as an
issue or a pull request. A client without texts of its own in a language shows English there
(the Home Assistant integration up to 2.6.0 knows en, fr, de and nl).

## Glossary

- **Device codes** (circuit names in ebusd, `-c`): `bc1` to `bc4` boiler automats; `ka` system
  manager; `em1` heating circuit 1 (the system manager's direct circuit), `em2` to `em8` heating
  modules; `fs1`–`fs4` room units by circuit. Elsewhere "circuit" means a heating circuit.
- **Addresses** are hexadecimal bus addresses: `08`, `15`, `35` … are devices; `ff` is the address
  of the vendor's service tool; `31` is ebusd's usual own address (option `--address`).
- **Vendor's service tool:** Weishaupt's installer software (WCM-Diagnose) with its bus interface.
- **The build** (with the run-time checksum): ebusd @EBUSD@. **Stock ebusd:** any official build.
  `[WCRC]` at the start of a comment marks a message whose checksum the build computes.
- **Register:** a numbered value inside a device that ebusd reads (`50 22`) or writes (`50 23`); a
  setting is one register. **Scan:** ebusd asks each device for its identification and, with
  `--scanconfig`, loads the file named after it. **Master / slave:** a device that sends
  requests on the bus (ebusd at `31`, the tool at `ff`) / one that answers them (`08`, `15` …).
  **Wolf file:** a file of the official configuration for Wolf devices, which share the folder.
- **Protection mode:** a switch on the Info page of a Home Assistant add-on; off, the add-on may
  run `docker` commands. **MQTT integration file** (`mqtt-hassio.cfg`): tells ebusd which values to
  publish as Home Assistant entities; its `filter-direction` says reads only or writes too.
- **Telegram:** one exchange on the bus. **Slot:** one period of a weekly program (three per day).
  **Store:** the memory a device answers a value from. **Acknowledged / taken:** a device
  acknowledges every well-formed write and takes (stores) the value only from the right source.
  **Passive:** a message ebusd only listens to. **Clock master:** the device whose clock the
  others follow. **Memory read (`50 00`):** a read of the boiler automat's memory rather than of a
  register. **Replacement value:** the eBUS code for "no value", shown as `-`.

## Changes in @VERSION@

The history of every release is in
[`CHANGELOG.md`](https://github.com/aghulas/weishaupt-ebus/blob/main/CHANGELOG.md).

- **New in 4.5.0, compatible with 4.4.0:** nothing public is renamed or removed, and no write is added.
  **Heating circuit 4 at `1c`** (`1c.w.fs4`, circuit `fs4`), read only, from the readings of guido4096:
  on a WTC-60 whose circuit 4 has no room unit, its heating module answers there, and ebusd loads the
  file by itself from the scan. Eleven messages are then available: flow setpoint, room setpoint in
  effect, operating mode, normal, setback and frost protection room temperatures, slope, summer / winter
  changeover, setpoint reduction with solar yield, version and the heat demand. A room unit at `1c` was
  not read on any installation: see "Known limits". On the **WRSol 2.40, software 2422**,
  `wrsol/CollectorPower` in kW is public, read only, confirmed from the yield counters of one unit by
  DanielKnoop; the hidden hypothesis `CollectorPowerRaw` is gone. The files of the room units `fs1` to
  `fs3` hold the same messages as before, in another order.
- **New in 4.4.0, compatible with 4.3.0:** nothing is renamed or removed, and no write is added.
  `fs1/RoomSensorCorrection`, the correction of the room sensor of a remote control WCM-FB, in
  tenths of a kelvin, read only: read by an owner on software 96.34. The file `35.w.fs1` also serves
  the room units WCM-FS. Those of the test installation answer 0; whether a WCM-FS uses this
  setting is not known. On the WRSol 2.40 (`wrsol` at `fc`), two hypotheses, hidden like the others:
  `CollectorPowerRaw` and `ErrorBits` answered zero on the one unit read. If you have such a
  controller, its display while the collector delivers, or while it shows a fault, would settle them.
- **New in 4.3.0, compatible with 4.2.0:** nothing public is renamed or removed, and no write is
  added. 21 more installer settings can be read, so Home Assistant discovery may offer them as
  new entities. On the WTC-GB (`bc1` to `bc4`), four new messages: `InstallerParameters6` (P49, P40,
  P51), `InstallerParameters7` (P23, P14, P15), `InstallerParameters8` (P11 gas type and flue gas
  damper, P20, P43, P71) and `InstallerParameters9` (P13, P16, P17). With a flue gas damper the boiler
  imposes P13, P16 and P17 itself, so `InstallerParameters9` exists only on a boiler without one: with
  a damper, ebusd does not offer it, which is not a fault. To know, ebusd reads
  `InstallerParameters8` by itself, about one request every 6 s for the whole bus. Both boilers
  read here have a damper: `InstallerParameters9` was never seen in use on a real boiler.
  On the WTC 15-A with automat 03.06 (`ga306`), eight settings contributed by an owner: P32, P34,
  P36 and P37 in `InstallerParameters6`, P20, P38, P50 and P53 in `InstallerParameters7`. **If you read
  these two messages by position** (a script on the raw output, not by field name):
  `pumprunonheating` and `dhwswitchdiff` are now the 6th and 7th value (they were the 2nd and 3rd),
  `dhwloadtimemax` the 3rd of the other message (it was the only one). Two descriptions are
  corrected from owners' reports, names and values unchanged: `burnerrunning` of the WTC-A status
  reads "Burner in operation (heating)", since it stayed off while a burner ran for hot water; the
  second byte of `PowerDemand` from a room unit without a cascade manager is the circulation
  request (`03` off, `04` on).
- **New in 4.2.0, compatible with 4.1.0:** nothing public is renamed, moved or removed, and no write
  is added. 42 read-only messages that were hypotheses are now public, so Home Assistant
  discovery may offer them as new entities: on the heating modules `em2` / `em3` the frost
  protection temperature, maximum and minimum pump speed, pump speed variant, screed drying day, room
  thermostat function, setpoint reduction with solar yield, room influence, adaptation and outside
  sensor correction; on the room units the function of input H1, delay WTC, screed drying function,
  start optimisation in effect, fault code and (`fs1`, `fs2`) switch-on advance; on the boilers
  `bc1` / `bc2` the flow differential P32; on the system manager the operating mode and the
  states of outputs MFA 1 and VA. The coding of the settings was checked in the vendor's service
  tool, on a simulated bus, and the devices answered each register; most were not changed on a
  real device to see the value follow. Two were decoded wrongly while they were hypotheses:
  `SwitchOnAdvance` is in minutes, `RoomThermostatFunction` in K. The oil automat's counter
  pairs are alternate paths (level `service`). Three new hypotheses on `em2` / `em3`: mixer pump
  speed, charging pump and circulation pump. In the metadata the room units are named by heating
  circuit ("Room unit – heating circuit 1"), since one unit can serve two circuits.
- **Since 4.0.0, access levels (breaking).** The 41 installer settings are written only by an
  ebusd client granted `install` (`--accesslevel=install`; Home Assistant discovery also needs
  `filter-level = ^$|install`); reading them needs nothing. 41 read-only hypothesis messages
  are in the archive at `NOT_YET_CONFIRMED`, hidden unless granted (see "Hypotheses"). In the
  metadata the room units' holiday dates and level are a comfort setting (the MQTT bridge takes
  them on `<circuit>/set`, no longer on `installer/set`), and the system manager's
  `DHWSetpoint` is a regulation setting behind the installer switch; new optional keys
  `write.level` and `level`. Clients that accept definitions below 4.0 only (Home Assistant
  integration up to 2.6.0, MQTT bridge up to 0.4.7) need their next release: the add-on
  Weishaupt2MQTT 0.6.0 (bridge 0.5.0) and the integration 2.7.0. The test channel
  ends here: its hypotheses are in this release. Polish and Italian: an archive each (`-pl`,
  `-it`) and labels in the metadata file (`languages` gains `pl` and `it`), proposed.
  A new read-only file for the gas automat with software 03.06, `08.w.ga306.SW0306` (from
  4.0.0-rc.3; see "Known limits").
- **Since 3.9.0, 25 read-only settings** the vendor service tool reads on its screens: on the
  system manager `ka` (hot-water maximum and maximum load, the functions of outputs MFA 1, MFA 2,
  VA and inputs H1, N1, the cascade's sequence change), the heating modules `em2` / `em3` (normal
  and setback flow setpoints, reduced operation, pump control, solar yield) and the room units
  (reduced operation, building construction, room sensor). None of them writes. Two write
  ranges change: the room units' holiday years take 0 to 99 (none before, so no client wrote
  them), and the system manager's `CalorifierSwitchDiff` stops at 7 K (20 before), the vendor
  service tool's own bound. The room units' frost protection limit reads +1.0 as "off" (the
  metadata key `off`; it is not written), `ErrorId` (register 2970) is renamed
  `HistorySelector`, the position of the fault history last browsed, not a fault, and the WRSol
  2.0 adds `wrsol/CollectorPumpAverageSpeed` (%) and `wrsol/CollectorPower` (kW).
- **Since 3.8.0, the WRSol solar pump speed** `wrsol/CollectorPumpSpeed` (%), in both WRSol
  files, and **the WTC-OB warning and fault codes** in the metadata (list `wtc-ob-faults`, on
  the fault history of `ob`; never the gas list `wtc-gb-faults` for an oil automat).
- **Since 3.7.0, the WRSol messages are in circuit `wrsol` and the tank values are renamed:**
  the file is `tem/15..wrsol.SW2522` (`15..sol.SW2522` up to 3.6.x), every `sol/<name>` is
  `wrsol/<name>` (MQTT topics `ebusd/wrsol/...`), and `sol/BufferTopTemp` /
  `sol/BufferBottomTemp` are `wrsol/StorageTopTemp` / `wrsol/StorageBottomTemp`, with the labels
  "Storage tank top / bottom temperature" ("Température haut / bas ballon"). The circuit says
  the device: a Kromschröder WCM-SOL solar module also answers at `15`. The tank pair is the
  storage tank's sensors TSO / TSU, not a buffer: the vendor's RAM map, the WRSol 2.0 manual's
  sensor table for hydraulic variant 54 (no buffer sensor) and the controller's display agree.
  Same addresses, same values; a client that reads the old names gets nothing from 3.7.0 on.
  The metadata file names each old message in `renamed_from`, so an integration that follows it
  can move the entities and keep their history.
- **Since 3.7.0, the WRSol at internal version 2.40:** `tem/fc..wrsol.SW2422` (circuit
  `wrsol`, at `fc`; the same messages, device and labels as the 2.0 in the metadata) with the
  seven values of the WRSol 2.0 file, read only, with `09 00`. From the vendor document and the
  2522 display comparison, not yet read on a unit with software 2422 (see "Known limits"). An
  installation without a WRSol at `fc` loads exactly what it loaded before.
- **Since 3.7.0, the gas boilers of the WTC-A series read their ratings from memory:**
  `ga12/InstallerParameters3` (P36 `LoadMin`, P37 `LoadMaxHeating`, P38 `LoadMaxDHW`) and
  `ga315/InstallerParameters5` (P36, P37), read only, with a value list that names each raw value
  by its percentage as the display shows it (ebusd has no factor for the automat's scale). The
  12.00 automat also reads P34 (`BurnerBlockingTime`), P11 (`GasType`) and P43 (`PumpLoadMax`)
  in `ga12/InstallerParameters2`. None of these requests has been seen answered yet; no existing
  message changes.
- **Since 3.7.0, on the room units and heating modules:** `OperatingMode` names value 20
  `BoilerStandby` ("Boiler standby (WTC)"), and the metadata gains 13 vendor codes from the
  service tool's room-unit form. Comments only on `HcMode` (room temperature truncated; byte 6
  the hot-water setpoint in force where no system manager answers) and on bits `02` / `20` of
  the WTC-A status. No field changes.
- **Since 3.6.0, on the gas boilers with automat software 03.15 (`ga315`):** P31 and P41 are
  also read from memory (`InstallerParameters0`, `InstallerParameters4`), read only.
- **Since 3.5.0, `HcMode` (`50 14`) of the heating modules:** the room unit's flow setpoint is
  read in whole degrees and 1/256 (bytes 2–3) and its room temperature in signed whole degrees
  (byte 4), one byte later than up to 3.4.0, which truncated the setpoint and gave the room
  temperature the setpoint's fraction. Field names are unchanged. **On the gas boilers with
  automat software 03.15 (`ga315`):** P20 and P30 are also read from memory
  (`InstallerParameters2`, `InstallerParameters3`), read only, next to the display reads.
- **Since 3.4.0, the WRSol 2.0 solar controller:** `tem/15..sol.SW2522` (circuit `sol`, device
  type `solar` in the metadata; from 3.7.0 `tem/15..wrsol.SW2522`, circuit `wrsol`) with seven values compared with the controller's display: buffer
  tank top and bottom, collector, collector maximum (reset at midnight), partial and total yield,
  solar pump hours. Read only, with `09 00`. An installation without a WRSol at `15` loads
  exactly what it loaded before.
- **Since 3.3.0, larger installations:** files for boilers C and D of a cascade under the
  system manager (`38.w.bc3.SW1104`, `78.w.bc4.SW1104`, circuits `bc3`, `bc4`) and for heating
  modules EM#4 to EM#8 (`53.w.em4` to `57.w.em8`, circuits `em4` to `em8`), at the addresses the
  vendor's manuals give. ebusd loads them only where a device answers at that address, so an
  installation without them loads exactly what it loaded before. None of them has been read on a
  bus yet (see "Known limits").
- **Since 3.2.3, on the gas boilers with automat software 03.15 (`ga315`):** `SupplyMinTemp`
  (P30) and `OutsideTempCorrection` (P20) send the slot as the only data byte. Up to 3.2.2 they
  sent one byte too many, and the boiler answered with a value that is not the parameter's
  (`-` for P30, −1 for P20, whatever the display shows).
- **Since 3.2.2, no WRSol file (`tem/` removed).** ebusd refused the solar controller's file of
  3.1.0 to 3.2.1 after every scan ("duplicate ID"), so it never loaded: nothing an installation
  read changes. See "Content and counts".
- **Since 3.2.1, on the system manager:** `ka/DeCoupleMinTemp` (parameter 552) takes 8.0 to
  78.0 °C, the range of the manual, in place of 0 to 50. A value below 8.0 is no longer written.
- **Since 3.2.1, on the gas boilers WTC-GB:** `bc1/Inputs` and `bc2/Inputs` (air pressure
  switch, flame) and `bc1/Outputs` / `bc2/Outputs` (gas valves, ignition, MFA1),
  read only, on demand. Bits named `ukn…` have no established meaning; the three gas valve bits
  switch together and which valve each drives is not known.
- **Breaking in 3.2.0, on the oil boiler WTC-OB: water pressure, not system pressure.** The
  field `systempressure` of `ob/SensorValues` (i19) is `waterpressure`, and
  `ob/SystemPressureMin` (P39) is `ob/WaterPressureMin`. ebusd's stock Home Assistant discovery
  read "temp" in "systempressure" and announced both as temperatures in bar, which Home
  Assistant refused (so no entity of the former names exists to migrate); with the new names it
  announces i19 as a pressure. Its stock filters leave `WaterPressureMin` out (widen
  `filter-name` to have it). With plain ebusd or MQTT, a script or automation that names
  `systempressure`, `SystemPressureMin` or the topic `ebusd/ob/SystemPressureMin` is to be
  changed to the new name; with the integration ha-weishaupt, its release for 3.2.0 moves the
  entities. Nothing else changes: same registers, labels and comments ([record](https://github.com/aghulas/weishaupt-ebus/blob/main/evidence/ha-discovery-pressure-names.md)).
- **Since 3.2.0, the system manager's status broadcast is decoded as `ka/Status` next to any
  automat.** Up to 3.1.2, with a WTC-OB or a WTC-A 12.00 / 03.15 at `08`, ebusd kept the
  boiler's `Status` and left `ka/Status` out: the manager's broadcast was read with the
  boiler's meaning. `ka/Status` now sits in `broadcast.csv`, available where a Kromschröder
  device answers the scan at `15`, and the boilers' `Status` carry a condition that keeps both
  loaded in either order (see "Known limits"). Fields unchanged; ebusd spells the circuit of
  this one message `Ka`, so ebusd's own MQTT publishes it as `ebusd/Ka/Status` (ebusd TCP and
  `-c ka` match it without regard to case).
- **Since 3.1.2, on the oil boiler WTC-OB:** `ob/PumpLoad`, read only, one message more: the
  set value of the heating pump in percent (i22), read from the automat's memory as the vendor
  tool does (see "Known limits"). Nothing else changes; compatible with 3.1.1.
- **Since 3.1.1, on the oil boiler WTC-OB:** `ob/SensorValues`, read only, one message more: the
  system pressure (i19), the combustion-chamber pressure (i16), the combustion air temperature
  (i37), and flow, flue gas and return in whole degrees (i30, i31, i36) beside the registers
  `SupplyTemp`, `FlueGasTemp` and `ReturnTemp`, read from the automat's memory as the vendor
  tool does (see "Known limits"). Nothing else changes; compatible with 3.1.0.
- **Breaking in 3.1.0: the field `fluegastemp` of the boiler status is removed.** It never
  carried the flue gas: boilers whose flue gas sensor works send no value in that byte, firing
  or not. The same byte is now `storagetemp`, a storage tank temperature in half degrees
  (`D1C`), in `KaStatus`, `ka/Boiler1Status`, `ka/Boiler2Status`, `ka/Status` and `ob/Status`.
  Where it was not available it still is not; where a value came, 3.0.2 showed twice the tank
  temperature (96 for 48.0). The boiler's flue gas is `FlueGasTemp` of `bc1` / `bc2` (info value
  i31), unchanged. In Home Assistant an entity of the old field is to be removed, not moved to
  the new one ([record](https://github.com/aghulas/weishaupt-ebus/blob/main/evidence/boiler-status-byte6.md)).
- **Since 3.1.0, new files:** `08.w.ga12.SW1200` and `08.w.ga315.SW0315`, read only, for the gas
  boilers of the WTC-A series with automat software 1200 or 0315 (see "Known limits"). They
  replace upstream's `08..hc` at `08` for those automats. On such a boiler the status broadcast
  is decoded as `ga12/Status` or `ga315/Status`, and `KaStatus` stays empty there, as on a
  WTC-OB since 3.0.0. In the metadata file, a device of a new
  type `gas_boiler_a`: a client that validates against a copy of the JSON Schema needs the 3.1.0
  copy.
- **Since 3.1.0, the system manager's file is no longer cut short next to a WTC-OB or a WTC-A.**
  Up to 3.0.2, with a system manager and a WTC-OB (since 2.4.0), ebusd stopped reading
  `15.w.ka` at `ka/Status` after a scan, and `ka` had 4 messages instead of 51. `ka/Status` is now
  the last message of the file: only it is left out there (see "Known limits"). Nothing else
  changes.
- **Since 3.1.0, `DeCoupleMaxTemp` of the system manager (`ka`) is a setting**, 8.0 to 78.0 °C
  in steps of 0.5, written from `ff` (it was read only). The manager took a `50 23` write of
  77.5 and returned it; 78.5 is not taken. Name, ID and read are unchanged: a client offers it
  as a number from 3.1.0 on.
- **Since 3.0.2, in the metadata file:** `absent_below` (new, optional, on a field): a reading
  below it means that the device sent no value. `roomtemp` of `HcMode` (`em1`–`em3`) carries
  -50: a room unit that sends no room temperature puts about -100 there. A client that
  validates the metadata file against a copy of its JSON Schema needs the 3.0.2 copy.
- **Since 3.0.2, in the CSV (comments only):** the boiler status (`KaStatus`, and `ka/Boiler1Status`,
  `ka/Boiler2Status` under a manager) says what its
  phases 7 to 9 and its bit `circpump` mean on a boiler of the WTC-A series (WTC 15-A to 32-A, vendor manual):
  7 and 8 are the checks of gas valves V1 and V2, 9 the post-purge (vendor manual of the
  WTC 15-A to 32-A); `circpump` follows the burner there, not a circulation pump (third-party
  data of two installations). Names, value lists, types and IDs are those of 3.0.1.
- **Since 3.0.1, compatible with 3.0.0:** German and Dutch labels in the metadata file, proposed
  (see "Languages"), and their status in `status.languages`: a client that validates the
  metadata file against a copy of its JSON Schema needs the 3.0.1 copy.
- **Since 3.0.1, in the CSV:** `HcMode` of `em1`–`em3` decodes when the room unit sends no room
  temperature: the field `roomtemp` reads about -100 then, where ebusd refused the whole
  message; it has no range any more. Names, types, IDs and every other value are those of 3.0.0.
- **Since 3.0.1, in the metadata file:** the heating curve of the room units (`curve_formulas`,
  `curves`): how `fs1`–`fs3` compute their flow setpoint from slope, room setpoint and mixed
  outside temperature, so that an interface can draw the curve. The formula is empirical
  (fitted to the bus and to the vendor chart); the file gives the range the bus established,
  the range only the chart supports, and what is not established.
- **Breaking in 3.0.0:** names a client reads or writes change; a client must accept
  definitions 3.x first (see the top).
  - `ControlVariation` (`fs1`, `fs2`, `fs3`) is a value list: ebusd reads and writes
    `ConstantFlow`, `Outside`, `OutsideAndRoom` or `Room` instead of 0 to 3. Register and telegram
    bytes are unchanged.
  - `HolidayStartThird` and `HolidayEndThird` (`fs1`, `fs2`, `fs3`) are named
    `HolidayStartYear` and `HolidayEndYear`; the field `third` of the grouped reads
    `HolidayStart` and `HolidayEnd` is named `year`. Same registers, same values. The metadata
    file names the former key of each in `renamed_from`; in Home Assistant an entity of a
    former name must be moved or recreated (the integration's release says which).
  - WTC-OB (`08.w.ob.HW5103`): the status broadcast is decoded as `ob/Status`, with the oil
    meaning of its bytes; `broadcast/KaStatus` no longer receives it on a WTC-OB.
  - Under a system manager (`15.w.ka`): the status broadcast is decoded as `ka/Status`, the
    manager's own state; `broadcast/KaStatus` no longer receives it there. Four fields carry
    the manager's meaning under new names: `boilerdemand` (was `flame`: power requested from
    at least one boiler), `dhwload` (was `dhwpump`), `decoupletemp` (was `supplytemp`: sensor
    B22), `heatdemandtemp` (was `supplysettemp`: the manager's heat demand, whole degrees). A boiler
    without a manager decodes `KaStatus` as before.
  - Boiler status (`Boiler1Status`, `Boiler2Status`, `KaStatus`, and `ka/Status`): the bits
    `fan` and `burnerstatus` are named `powerrequested` and `powerrequesttaken`; they follow the
    power request, not the fan or the burner (see "Known limits"). Labels unchanged; the
    metadata file names the former fields in `renamed_from`.
- **New in 2.5.1, compatible with 2.5.0:** comments and test telegrams only. The comment of
  `PumpStatus` (WTC-OB, register 466) says which pump it is, in every language: the boiler's
  only pump, on in heating and while hot water is loaded (through the diverter valve), off
  without demand; the metadata description follows. The nine WTC-OB registers of 2.5.0 have a
  test telegram each in the fixtures file, from raw answers the owner of the boiler read with
  the panel values. No message, field, type, label or value name changes.
- **New in 2.5.0, compatible with 2.4.1:** nine read-only messages on the oil boiler WTC-OB
  (`08.w.ob.HW5103`): burner load (`Load`, i11), weighted outside temperature
  (`OutsideWeightedTemp`, i12), flow setpoint (`HeatDemandTemp`, i13), flue gas, outside and
  hot-water temperature (`FlueGasTemp`, `OutsideTemp`, `DHWTemp`, i31, i33, i34), a pump
  (`PumpStatus`, register 466), the fault code (`ErrorStatus`, register 1) and the maximum flow
  temperature (`SupplyMaxTemp`, P31), on third-party data (see "Known limits"). Two labels of
  the metadata file change, no name: phase 7 of the oil automat (`ControlRelease`) reads
  "Control release (burner in operation)", and `flamelosses` of the WTC-OB statistics reads
  "Flame losses" (the manual's term for i48) instead of "Flame losses (by the symbol)"; in Home
  Assistant an entity already registered keeps its id. The comment of `ControlVariation` (`fs1`, `fs2`, `fs3`) names its four
  values, 0 to 3, in every language; the field stays a number, so a client that reads or writes
  0 to 3 keeps working. In the metadata its write conditions no longer mark the meaning open.
- **New in 2.4.1, compatible with 2.4.0:** comments only. The Dutch comments of the oil boiler
  WTC-OB follow the vendor's Dutch manual (83314007), after a review by a Dutch-speaking owner of a
  WTC-OB; the other archives are those of 2.4.0. This notice now names its contributors.
- **New in 2.4.0, compatible with 2.3.0:** an archive with Dutch comments (`-nl`), besides the
  French and German ones: the terms of the vendor's Belgian Dutch manuals where they print one,
  provisional elsewhere (in 247 of the 606 strings). And a read-only file for the oil boiler WTC-OB,
  `08.w.ob.HW5103` (65 messages: flow and return temperature, heating-specialist and
  manufacturer parameters, statistics, F12 / W12 counters, fault history), on third-party data
  (see "Known limits"). No existing message changes. The metadata file gives the oil boiler a
  device type of its own, `oil_boiler`, and adds one optional key, `part_of` (the second message
  of a fault-history entry). The current code of the Home Assistant integration and of the MQTT
  bridge loads this metadata file; neither reads `part_of` yet, so a history entry shows without
  the values stored with it, and the bridge reads the fault history of `bc1` and `bc2` only.
- **Since 2.3.0, compatible with 2.2.0:** an archive with German comments, ending in `-de`.
  The English and French archives are unchanged apart from their notice: same files, lines,
  names, types, units and values. German terms follow the vendor's German manuals where they
  print one; the others are provisional (see "Languages"). The metadata file adds German
  descriptions (`de`); its labels stay English and French.
- **Since 2.2.0, compatible with 2.1.1:** units on six boiler fields of `bc1` and `bc2`, no
  message, name, type, divisor or value changes. `Operation.ionisation` is in `µA`;
  `FanOperation.fanspeedset` and `FanOperation.fanspeedactual` are in `1/s`. The set speed rests
  on its equality with the actual speed and on the vendor tool, not on a display. Take the CSV
  and the metadata file of the same release: a client that compares the unit of each field with
  what ebusd loaded (the Home Assistant integration in ebusd mode) drops `Operation` and
  `FanOperation` of both boilers when they come from different releases.
- **Since 2.1.1, compatible with 2.1.0:** comments and two labels, no message or field
  changes. `burnerstatus` and `fan` of the boiler status say that they follow the power request
  of the system manager, not the burner or the fan (see "Known limits"); their metadata labels
  become "Power request taken" and "Power requested". The comment of `InstallerParameters5`
  says that its seventh data byte is the check byte of the parameter block.
- **Since 2.1.0, compatible with 2.0.2:** the clock of the room units, read only. Five
  messages on each of `fs1`, `fs2`, `fs3`: `SystemDay`, `SystemMonth`, `SystemYear` (two
  digits), `SystemHour`, `SystemMinute` (registers `22 01` to `26 01`). Read on the three units
  of the test installation, the minute following the real time; whether they can be written was
  not looked at. 15 messages more; no existing message changes.
- **Since 2.0.2, compatible with 2.0.1:** the comment of `SwitchOnRuntime` says that 0 switches
  the start optimisation off (English "0 = off", French "0 = arrêt"), and the metadata carries
  it as the description of the three messages. The CSV changes in the comment of three lines;
  no name, type, ID, range, step or factor change.
- **Breaking since 2.0.0, in one place: `SwitchOnRuntime` (`10 01`, `fs1`–`fs3`) is in minutes.** The
  register counts quarter hours (3 shows as 45 min on the room-unit display and the vendor tool).
  Until 1.6.0 the value read and written was the raw one (3, unit minute, range 0 to 10); it is
  now multiplied by 15 (CSV divisor `-15`): 3 reads 45, range 0 to 240, step 15. The telegrams on
  the bus do not change. A reader or writer of this one field must change; a client that
  accepts only definitions below 2.0 refuses this release.
- **Everything else is compatible with 1.6.0** (@COUNT@ messages, @META_COUNT@ in metadata; no
  name, type or ID change; the metadata structure is the same): comments of the room units and
  the boiler broadcast corrected after the on-site visit of 2026-11-29, 27 vendor codes read on
  the displays, the holiday year labelled as such, and a French translation of the new comments.
  The full list is in the changelog.

Source: branch `weishaupt` of https://github.com/aghulas/ebusd-configuration at @COMMIT@
(TypeSpec, `src/wolf`). How each definition was established:
[`evidence/`](https://github.com/aghulas/weishaupt-ebus/tree/main/evidence) of the workbench. The definitions are proposed to the official ebusd
configuration as well; this archive lets them be used meanwhile.

## Contributors

Besides the owner of the test installation, these people contributed earlier work, and data and
reviews from their own installations; what they provided is marked as third-party data in the
[`evidence/`](https://github.com/aghulas/weishaupt-ebus/tree/main/evidence) of the workbench:

- [J0EK3R](https://github.com/J0EK3R): the 2016–2018 ebusd files for WTC boilers
  ([ebusd-configuration-weishaupt](https://github.com/J0EK3R/ebusd-configuration-weishaupt))
  that most Weishaupt setups started from, and the check byte of the Weishaupt requests
  (CRC-8, polynomial `0x5C`), found on the FHEM forum in January 2017; every request of
  these definitions uses it.
- [francisdb](https://github.com/francisdb): reads and checks on an oil boiler WTC-OB 35-B
  (automat software 05.20) against its panel, which the WTC-OB file rests on, and a review of
  the Dutch terms against the vendor's Dutch WTC-OB manual
  ([issue 2](https://github.com/aghulas/weishaupt-ebus/issues/2)).
- [turbolooser](https://github.com/turbolooser): the captures of a WTC 25-A with a WCM-FS
  published with [ebus2mqtt](https://github.com/turbolooser/ebus2mqtt), the identification of
  `f6`, heat-demand and memory-block samples, compared with these definitions
  ([issue 1](https://github.com/aghulas/weishaupt-ebus/issues/1)); the memory blocks and display
  values the file for automat software 03.15 rests on.
- [ThomasPietrzak](https://github.com/ThomasPietrzak): the scan answers and a status
  broadcast of a second WTC 25-A (automat software 03.15) with its display values, which showed
  byte 6 of the status to be a temperature in half degrees, and the reads of a WRSol 2.0 solar
  controller compared with its display (temperatures, yields, pump speeds, collector power),
  which the WRSol file rests on
  ([issue 8](https://github.com/aghulas/weishaupt-ebus/issues/8)).
- [Acemach1ne](https://github.com/Acemach1ne): the captures of a WTC 15-A (automat software
  03.15) with a WCM-FS, and the reading of the room unit's `HcMode` telegram that showed its
  setpoint and room temperature to sit one byte later than defined
  ([issue 3](https://github.com/aghulas/ebusd-configuration/issues/3)).
- [EOSSCHFRE](https://github.com/EOSSCHFRE): the first installation report, from an oil
  boiler WTC-OB 18-B H-O (automat software 05.20) with WCM-FS room units, a WCM-EM and no system
  manager, which became a bench profile and showed the service counter apart from the burner
  hours and the oil automat's fault codes in its fault history
  ([issue 9](https://github.com/aghulas/weishaupt-ebus/issues/9)).
- [DanielKnoop](https://github.com/DanielKnoop): the scan result of a WRSol 2.40 solar
  controller (software 2422) at `fc` and a file of its values
  ([ebusd-configuration-weishaupt](https://github.com/DanielKnoop/ebusd-configuration-weishaupt)),
  compared with the vendor's RAM map, which the identification of the WRSol 2.40 file rests on;
  and notes on the parameter block of a WTC 15-A (automat software 03.06), compared with the
  vendor's parameter table, then the definitions of eight more of its installer settings; and
  the room sensor correction of a WCM-FB remote control (software 96.34), and the collector power
  and error words of the WRSol 2.40.
- [kneschi2](https://github.com/kneschi2): the scan result of a second WRSol 2.40 solar
  controller (software 2422) at `fc` and a file of its values
  ([issue 635](https://github.com/john30/ebusd-configuration/issues/635)), compared with the
  vendor's RAM map and with the first 2422 file, which the identification of the WRSol 2.40
  file rests on.
- [B-o-r-i-s-M](https://github.com/B-o-r-i-s-M): the scan answers of an oil boiler WTC-OB 18-B
  (automat software 05.10, the second software on record for the WTC-OB file) and its flow
  temperature read against the panel's i30, compared with these definitions; then, beside his panel,
  the statistics memory of software 05.10 (service counter, oil consumption, burner hours and starts,
  confirmed in 4.1.0) and the counter, operating phase and flame registers that became alternate
  paths in 4.1.0, and the grouped reads of the three counter pairs, alternate paths in 4.2.0 ([issue 2](https://github.com/B-o-r-i-s-M/Weishaupt-WTC-OB-ebusd-Home-Assistant/issues/2)).
- [RobinSkoge](https://github.com/RobinSkoge): the first reads of the memory of a WTC 15-A with
  automat software 12.00, compared with its status broadcast, which corrected the description of
  the status bit `burnerrunning`
  ([issue 17](https://github.com/aghulas/weishaupt-ebus/issues/17)).
- [guido4096](https://github.com/guido4096): the scan answers and two bus logs of a WTC-60
  (automat software 12.00) with three mixed circuits and a WCM-COM, which became a bench profile;
  the first answers of a module at `53`; the module that answers at `1c` for a circuit without room
  unit; and the writes of a WCM-COM with its address
  ([issue 18](https://github.com/aghulas/weishaupt-ebus/issues/18)).

## Checked with

- ebusd: @EBUSD@ and the official 26.1 (`--checkconfig`: @COUNT@ messages, no error)
- TypeSpec library: @LIB@
