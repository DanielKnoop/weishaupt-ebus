# weishaupt-ebus

Workbench for eBUS message definitions of Weishaupt heating systems for
[ebusd](https://github.com/john30/ebusd): they are published from a fork and proposed to the
official project in parallel.

**In Home Assistant**, the recommended way is the MQTT bridge
[weishaupt2mqtt](https://github.com/aghulas/weishaupt2mqtt): one add-on (**Weishaupt2MQTT**, from
the add-on repository `https://github.com/aghulas/ha-addons#weishaupt`) that holds ebusd, the
definitions and guarded writes, and publishes the heating system on MQTT; the integration
[ha-weishaupt](https://github.com/aghulas/ha-weishaupt) turns that into devices and entities. Start
with the bridge's README: it gives the installation, the checks, how to write a setting and how to
undo, and its limits. Nothing has to be downloaded from here for that way (integration 1.5.0 or
later; earlier versions create their entry against an ebusd add-on only).

**To use the definitions with ebusd alone**, go to the latest release
[weishaupt-2.5.1](https://github.com/aghulas/ebusd-configuration/releases/tag/weishaupt-2.5.1)
of the fork (2.0.0 is the pre-release of the 2.x definitions): its notice (also the `README.md` inside each archive) explains how to install them
with ebusd or the Home Assistant ebusd add-on, how to write settings, and their limits. From 1.0.0
the message and field names, types and the metadata structure are stable (they change only with a
new first number): 2.0.x is that new first number, for one value only (`SwitchOnRuntime` is now in minutes, raw times 15; see the changelog); the Home Assistant integration reads it from 1.6.0 and the MQTT bridge from 0.1.5. A stock ebusd 26.1 writes the settings published here end to end (they are all
on non-boiler controllers, which take a placeholder checksum); the write-capable build is for the
composite reads, not required to write. Problems and reports from
other installations: [issues](https://github.com/aghulas/weishaupt-ebus/issues) of this repository, or
[issues](https://github.com/aghulas/ebusd-configuration/issues) of the configuration fork, where the
releases are.

The definitions cover Weishaupt WTC condensing boilers and their Kromschröder WCM controllers:
the system manager (WCM-KA, also called cascade manager), the heating modules (WCM-EM) and the
room units (WCM-FS). They are developed and checked on one installation: two WTC-GB 250 boilers
in cascade, a WCM-KA 3.0, two WCM-EM heating modules and two WCM-FS room units (one addressed for
heating circuits 1 and 2), three heating circuits.

## What is here

- `docs/plan.md` — current state, road to 1.0, conventions
- `CHANGELOG.md` — release history
- `docs/upstream-checklist.md` — what a change must satisfy before it enters the fork or is proposed upstream
- `docs/discoveries.md` — findings from the field that are not yet in definitions
- `evidence/` — how each definition was established, and `evidence/fixtures.toml`
- `docs/companion-contract.md` — the metadata and fixtures files released with the definitions
- `docs/mqtt-contract.md` — the MQTT topics and payloads of the bridge `weishaupt2mqtt`
- `schemas/` — JSON Schemas (Draft 2020-12) for metadata (schema 1) and fixtures (schema 2)
- `scripts/` — setup, checks (commit hygiene, format, compile, `ebusd --checkconfig`, translations, metadata, fixtures, schema validation), integration worktree check, release archive
- `tests/` — unit tests for the workbench scripts and schemas
- `AGENTS.md` — instructions for coding agents working in this repository

The definitions themselves are not here. They are written in TypeSpec on the `weishaupt` branch
of a fork of [ebusd-configuration](https://github.com/john30/ebusd-configuration), from which
releases are published and upstream pull requests are cut on demand.

## Releases

| Release | Content |
|---|---|
| [weishaupt-3.9.0](https://github.com/aghulas/ebusd-configuration/releases/tag/weishaupt-3.9.0) (latest; compatible with 3.8.0: 25 read-only settings of the system manager, the heating modules and the room units; 3.8.0 added the WRSol solar pump speed, the WTC-OB warning and fault codes in the metadata; 3.7.0 added the WRSol 2.40 file and moves every WRSol message from circuit `sol` to `wrsol`, the two tank values renamed `StorageTopTemp` / `StorageBottomTemp` — **not compatible with 3.6.0 for WRSol 2.0 clients**, see the changelog; elsewhere compatible with 3.6.0: the WTC-A 12.00 and 3.15 gain P34, P11, P43 and P36–P38 in messages of their own, the room units and modules value 20 of their operating mode and 13 vendor codes; 3.6.0 read P31 and P41 of the WTC-A 3.15 from memory; 3.5.0, where `HcMode` of the heating modules reads the room unit's setpoint and room temperature one byte later and the WTC-A 3.15 reads P20 and P30 from memory; 3.4.0, which added the WRSol 2.0 solar controller; 3.3.0, which added cascades of up to four boilers and heating modules 4 to 8; 3.2.3, which read P30/P20 of the WTC-A 3.15 again; 3.2.2 dropped the WRSol file ebusd refused; compatible with 3.2.1; 3.2.0 renames the WTC-OB water pressures, see the changelog) | the definitions: compiled ebusd CSV in English, French, German and Dutch with the installation notice, and the metadata file (labels in four languages, heating curves); 3.1 and 3.2 need integration 2.1.0 and bridge / add-on 0.2.1 or later (the boiler status byte 6 is now `storagetemp`); with an earlier client stay on 3.0.2, and before integration 2.0.0 / bridge 0.2.0 on 2.5.1 |
| [weishaupt-2.5.1](https://github.com/aghulas/ebusd-configuration/releases/tag/weishaupt-2.5.1) (last of 2.x, for clients before 3.x) | the definitions: compiled ebusd CSV in English, French, German and Dutch with the installation notice, and the metadata file the Home Assistant integration reads (integration 1.6.0 and later, bridge 0.1.5 and later read the 2.x files) |
| [ebusd v26.1-weishaupt.2](https://github.com/aghulas/ebusd/releases/tag/v26.1-weishaupt.2) | ebusd with the run-time checksum (john30/ebusd#1825), composite reads and IDs longer than 7 bytes; it computes the checksum, but a stock ebusd 26.1 writes the settings here end to end, so it is not required for writing; two static executables. For Home Assistant the same build is the add-on "eBUSd (Weishaupt CRC)": add `https://github.com/aghulas/ha-addons#weishaupt` in the add-on store (that form is for the store only; to read it in a browser, open [`/tree/weishaupt`](https://github.com/aghulas/ha-addons/tree/weishaupt)) |
| [weishaupt2mqtt](https://github.com/aghulas/weishaupt2mqtt) 0.2.1, reads the definitions 2.x and 3.x (Home Assistant add-on 0.2.2: the bridge 0.2.1 and the definitions 3.1.2) | the MQTT bridge: ebusd v26.1-weishaupt.2, the definitions (2.1.1 in the add-on; 1.3.1 by default in an image built from the repository) and the write guards in one container; a Home Assistant add-on (**Weishaupt2MQTT**, same add-on repository as above) or a Docker image built from the repository; topics in `docs/mqtt-contract.md` |
| [ha-weishaupt](https://github.com/aghulas/ha-weishaupt/releases) 2.6.0 (definitions 3.9.0) | the Home Assistant integration, over the MQTT bridge or over ebusd; it reads the 3.x definitions from 2.0.0 (3.1 from 2.1.0) (1.6.0 to 1.8.0 read 2.x), in English, French, German and Dutch |
| [ebus-typespec 0.31.0-weishaupt.2](https://github.com/aghulas/ebus-typespec/releases/tag/v0.31.0-weishaupt.2) | library build with the `@crc`, `@wcrc` and `@fills` decorators, needed only to compile the definitions from source |

## Open pull requests

| Pull request | Subject |
|---|---|
| [john30/ebusd#1825](https://github.com/john30/ebusd/pull/1825) | CRC calculated at runtime for Weishaupt memory and register messages |
| [john30/ebusd-configuration#717](https://github.com/john30/ebusd-configuration/pull/717) | Kromschröder/Weishaupt WTC read definitions in `src/wolf` |
| [john30/ebus-typespec#8](https://github.com/john30/ebus-typespec/pull/8) | `@crc` and `@wcrc` decorators for message IDs with a leading CRC-8 |

## Getting started

```sh
scripts/setup.sh   # clones the forks under repos/
scripts/check.sh   # commit hygiene, format check, compile, ebusd --checkconfig, i18n, metadata, fixtures
scripts/integrate.sh   # checks `weishaupt` in a clean worktree (out/integration); jobs, timing and caches: docs/check.md
scripts/release.sh <version>   # builds reproducible CSV archives, JSON assets and checksums under out/release/
python3 -m unittest discover -s tests -v   # unit tests for workbench scripts and schemas
```

Requires Node.js (LTS major pinned in `.nvmrc`), Docker and the GitHub CLI.

## Related

- [weishaupt2mqtt](https://github.com/aghulas/weishaupt2mqtt) — the MQTT bridge (ebusd, definitions and guarded writes in one add-on or container)
- [ha-weishaupt](https://github.com/aghulas/ha-weishaupt) — Home Assistant integration built on these definitions, over the bridge or over ebusd
- [ha-addons, branch `weishaupt`](https://github.com/aghulas/ha-addons/tree/weishaupt) — the fork ebusd add-on (run-time checksum and composite-read distribution)

## Contributors

Besides the owner of the test installation, these people contributed earlier work, and data and
reviews from their own installations; what they provided is marked as third-party data in
`evidence/`:

- [@J0EK3R](https://github.com/J0EK3R): the 2016–2018 ebusd files for WTC boilers
  ([ebusd-configuration-weishaupt](https://github.com/J0EK3R/ebusd-configuration-weishaupt))
  that most Weishaupt setups started from, and the check byte of the Weishaupt requests
  (CRC-8, polynomial `0x5C`), found on the FHEM forum in January 2017; every request of
  these definitions uses it.
- [@francisdb](https://github.com/francisdb): reads and checks on an oil boiler WTC-OB 35-B
  (automat software 05.20) against its panel, which the WTC-OB file rests on, and a review of
  the Dutch terms against the vendor's Dutch WTC-OB manual
  ([issue 2](https://github.com/aghulas/weishaupt-ebus/issues/2)).
- [@turbolooser](https://github.com/turbolooser): the captures of a WTC 25-A with a WCM-FS
  published with [ebus2mqtt](https://github.com/turbolooser/ebus2mqtt), the identification of
  `f6`, heat-demand and memory-block samples, compared with these definitions
  ([issue 1](https://github.com/aghulas/weishaupt-ebus/issues/1)); the memory blocks and display
  values the file for automat software 03.15 rests on.
- [@ThomasPietrzak](https://github.com/ThomasPietrzak): the scan answers and a status
  broadcast of a second WTC 25-A (automat software 03.15) with its display values, which showed
  byte 6 of the status to be a temperature in half degrees, and the reads of a WRSol 2.0 solar
  controller compared with its display (temperatures, yields, pump speeds, collector power),
  which the WRSol file rests on
  ([issue 8](https://github.com/aghulas/weishaupt-ebus/issues/8)).
- [@Acemach1ne](https://github.com/Acemach1ne): the captures of a WTC 15-A (automat software
  03.15) with a WCM-FS, and the reading of the room unit's `HcMode` telegram that showed its
  setpoint and room temperature to sit one byte later than defined
  ([issue 3](https://github.com/aghulas/ebusd-configuration/issues/3)).
- [@EOSSCHFRE](https://github.com/EOSSCHFRE): the first installation report, from an oil
  boiler WTC-OB 18-B H-O (automat software 05.20) with WCM-FS room units, a WCM-EM and no system
  manager, which became a bench profile and showed the service counter apart from the burner
  hours and the oil automat's fault codes in its fault history
  ([issue 9](https://github.com/aghulas/weishaupt-ebus/issues/9)).
- [@DanielKnoop](https://github.com/DanielKnoop): the scan result of a WRSol 2.40 solar
  controller (software 2422) at `fc` and a file of its values
  ([ebusd-configuration-weishaupt](https://github.com/DanielKnoop/ebusd-configuration-weishaupt)),
  compared with the vendor's RAM map, which the identification of the WRSol 2.40 file rests on;
  and notes on the parameter block of a WTC 15-A (automat software 03.06), compared with the
  vendor's parameter table.
- [@kneschi2](https://github.com/kneschi2): the scan result of a second WRSol 2.40 solar
  controller (software 2422) at `fc` and a file of its values
  ([issue 635](https://github.com/john30/ebusd-configuration/issues/635)), compared with the
  vendor's RAM map and with the first 2422 file, which the identification of the WRSol 2.40
  file rests on.
- [@B-o-r-i-s-M](https://github.com/B-o-r-i-s-M): the scan answers of an oil boiler WTC-OB 18-B
  (automat software 05.10, the second software on record for the WTC-OB file) and its flow
  temperature read against the panel's i30, compared with these definitions
  ([issue 2](https://github.com/B-o-r-i-s-M/Weishaupt-WTC-OB-ebusd-Home-Assistant/issues/2)).

## License

GPL-3.0, like the upstream ebusd-configuration repository. See `LICENSE`.
