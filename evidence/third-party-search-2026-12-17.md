# Third-party data found on 2026-12-17: a WTC-60 with three circuits, and other bytes

## What

The bus data of Weishaupt installations published since the earlier collections
([third-party-forum-and-repositories.md](third-party-forum-and-repositories.md),
[upstream-issues-third-party-data.md](upstream-issues-third-party-data.md)), found by a search of
GitHub, the Home Assistant forum, Reddit and German, Dutch and French forums on 2026-12-17.
**Third-party data, read here only**: nothing was sent on any bus, nobody was contacted, no page
needed a login. By rule 3 of `AGENTS.md` it adds no definition. Sources are cited by link; their
authors are not named here.

None of the sources below publishes the identification answer (`07 04`) of its boiler, so none of
them can be a bench profile yet (`docs/bench.md`).

## 1. WTC-60 with three heating circuits and a WCM-COM

Source: repository [esp-ebus/esp-ebus-firmware](https://github.com/esp-ebus/esp-ebus-firmware)
(GPL-3.0), `config/wtc60/README.md`, `doc/weishaupt-writes.md`, `test_host/app/command_tests.cpp`,
added by [PR #418](https://github.com/esp-ebus/esp-ebus-firmware/pull/418) (2026-10-25) and
[PR #429](https://github.com/esp-ebus/esp-ebus-firmware/pull/429) (2026-10-31); read with `gh api`
on 2026-12-17. Used as facts with citations; no file is copied.

Equipment, as the repository states it: a WTC-60, three heating circuits, each with a WCM-FS and a
WCM-EM 2.1, and a WCM-COM Home:

| Circuit | Write address | Read address | Mixer module |
|---|---|---|---|
| 2 | `70` | `75` | `51` |
| 3 | `f0` | `f5` | `52` |
| 4 | `17` | `1c` | `53` |

The text of `doc/weishaupt-writes.md` says "three WCM-EM 2.1 circuits and two WCM-FS 2.0
controllers" while the table gives a read address for each circuit; not settled. No scan answer
and no automat version are published.

**Writes from the WCM-COM**, "captured on this installation", kept by the repository as test
fixtures (`command_tests.cpp`, lines 367–372). The repository writes telegrams without the source
address: target, `50 23`, length, data.

| Telegram | Register | Value (repository) | Check byte (routine of `scripts/register-survey.py` over the 8 bytes after it) |
|---|---|---|---|
| `70 50 23 09 60 05 00 d2 00 5d 01 00 00` | `0x0005` | 21 | `60`, matches |
| `70 50 23 09 e0 08 00 a0 00 5d 01 00 00` | `0x0008` | 16 | `e0`, matches |
| `f0 50 23 09 d0 05 00 aa 00 5d 01 00 00` | `0x0005` | 17 | `d0`, matches |
| `f0 50 23 09 94 08 00 82 00 5d 01 00 00` | `0x0008` | 13 | `94`, matches |
| `17 50 23 09 c4 05 00 fa 00 5d 01 00 00` | `0x0005` | 25 | `c4`, matches |
| `17 50 23 09 cc 08 00 be 00 5d 01 00 00` | `0x0008` | 19 | `cc`, matches |

The values are tenths of a degree (`d2 00` = 210), registers `0x0005` and `0x0008` the normal and
setback room temperatures, as `RoomNormalTemp` / `RoomSetbackTemp` of `fs1`/`fs2`/`fs3`. Read
prefixes at `75` (`75 50 22 03 70 05 00`, `58 08 00`, `09 12 01`, `6c 6d 00`, `08 12 00`) pass the
routine as well.

What it adds to what is on record:

- The same eight-byte write form with the tail `5d 01 00 00`, sent by a WCM-COM, as in
  [wtc-ob-18b-public-repository.md](wtc-ob-18b-public-repository.md) (section 2) and
  [register-write-crc.md](register-write-crc.md) (section 2). Here the target is the room unit's
  **master** address (`70`, `f0`, `17`), and the read goes to its slave address (`75`, `f5`, `1c`).
  The `50 23` writes of `fs1`–`fs3` in release 3.2.3 go to the slave address with the four-byte form
  (check byte, register, value). Which target and form the room units accept is in
  [write-methods.md](write-methods.md); this source does not show the room unit's acknowledgement.
- **A fourth room-unit pair, master `17` / slave `1c`.** Release 3.2.3 has room-unit files for
  `35`, `75` and `f5` only; a scan of `1c` would load nothing. `17` + 5 = `1c`, as `70` + 5 = `75`.
- **Three heating modules `51`, `52`, `53`.** The release has files for `50`, `51`, `52`.

## 2. Room unit to module exchanges of another installation

Source: [john30/ebusd-configuration#9, comment of 2024-11-22](https://github.com/john30/ebusd-configuration/issues/9#issuecomment-2494741183)
(an ebusd log; the boiler model and automat version are not given; a WRSol answers at slave `06`
as `"wrsol", SW0201, HW6521`, with the same identification as on record from 2018). Lines as
posted (`unknown MS cmd`, master part / answer, with the length bytes):

| Telegram | Reading | Known |
|---|---|---|
| `70 51 09 02 03 0f 00 02` / `02 19 01` | `0x0119` = 281, 28.1 °C in tenths | `0f 00`: module flow temperature (upstream-issues-third-party-data) |
| `70 51 09 02 03 0c 0a 02` / `02 30 00` | 48 = 4.8 | `0c 0a`: the weighted outside temperature in tenths there |
| `70 51 09 02 03 29 0a 02` / `02 00 00` | 0 | `29 0a`: `H1Status` of `em2` |
| `70 51 09 02 03 0e 00 02` / `02 18 fc` | −1000 | `0e 00`: −100.0, no sensor |
| `70 51 09 03 04 20 0a 00 00` / `00` | write 0 | the same write every 20 s on the test site |
| `70 51 09 03 04 85 02 00 00` / `00` | write 0 | the same |

The same registers, register for register, as the room unit / module exchange of the WTC 32 in
[upstream-issues-third-party-data.md](upstream-issues-third-party-data.md) and of the test site.

## 3. Status broadcasts and heat demands without an identification

| Source | Telegram | Note |
|---|---|---|
| [HA forum topic 352824](https://community.home-assistant.io/t/ebus-integration-to-control-heating/352824), 2021-11 | `f1 fe 50 0a 0d 01 06 7f ca 5a 5a ff 56 00 07 59 05 38` | phase 6, load 90, flow 45.0, flue gas `ff`, hot water `56`; byte 3 `ca` (bits `80`, `40`, `08`, `02`) |
| same | `30 f1 05 07 09 bb 03 8e 03 00 80 ff 65 ff`, `30 f1 05 07 09 55 03 50 02 00 80 ff 65 ff` | heat demand with second byte `03`, as on ebusd#1294 |
| same | `30 fe 07 00 09 00 08 ff 34 17 14 11 07 21` | date and time, decoded by ebusd there as 8.000; 17:34; 14.11.2021 |
| [a blog post on a WTC-15A, Nov 2025](https://federicob.github.io/posts/20251115-heating-automation) | `30 f1 05 07 09 aa 03 2d 02 00 80 ff ff ff` | heat demand, status `aa`, second byte `03` |

Not replayed through ebusd for this record. The decoded values in the first row are read by hand
from the field layout of `KaStatus`; the bus did not confirm them.

## Not verified

- Every byte comes from a third party; none was seen on a bus here.
- The WTC-60 automat version, and whether its room units are WCM-FS 2.0 at all three addresses.
- Which room-unit address the WCM-COM writes are acknowledged at.
