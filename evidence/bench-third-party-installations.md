# Bench profiles of third-party installations

## What

Where the bytes of the bench profiles `wtc45a-1200-fs` and `wtc32-0424-two-fs-em` come from, and
what release 3.2.3 does on them (`scripts/bench.py`, stock `john30/ebusd:v26.1` and the fork's
build). **Third-party data, read here only**: every identification answer and telegram was
published by the owner of another installation; nothing was sent on any bus, nobody was
contacted. By rule 3 of `AGENTS.md` a profile adds no definition; it runs existing ones on a bus
built from these bytes. People are named by their public GitHub handle only where the source
record already does.

Date: 2026-12-17 (profiles written and run). Release under test: `weishaupt-ebusd-config-3.2.3.tar.gz`,
sha256 checked against `sha256sums-3.2.3.txt` of the release (OK).

## `wtc45a-1200-fs`: WTC 45-A, automat 12.00, room unit, no manager

Source record: [wtc45a-third-party-data.md](wtc45a-third-party-data.md) (repository
`jdanion/Weishaupt-WTC-ebusd-Home-Assistant`, MIT, capture of 2026-10-22).

| Profile item | Bytes | Where in the record |
|---|---|---|
| `08` identification | `0a 50 57 2d 00 2d 31 12 00 04 01` | "The installation, from the capture", row `08` |
| `f6` identification | `0a 50 57 57 53 54 31 12 00 04 01` | same table, row `f1` / `f6` |
| status from `f1` | the `ga12/Status` readings of `fixtures.toml` (block `wtc45a-third-party-data`) | section "Status broadcast `50 0a`" |
| `30 f1 05 07` | `bb ff 3d 02 00 80 ff ff ff` | section "Heat demand `05 07`", 05:53:18 |
| `30 08 07 04`, `30 f6 07 04` | the two answers above | replay table, "scan answers" |

Left out, each for want of bytes or of an answer: the room unit's slave `35` (no `07 04` to it in
the capture), `07`'s `09 02` to `f6` and `50` and `30`'s `50 14` to `50` (never answered: a
profile telegram to a slave carries an answer), the `30 fe 07 00` time broadcast (the record gives
its decoded values only). The status comes every 30 s on record and every 20 s in the profile:
the bench asks for the holder of the status once, about 15 s after the scan settles, and with
30 s the first broadcast after the boiler file loads came too late in a trial run (the run
reported "held by nothing"). A limit of the bench, not of the definitions.

Result on 3.2.3, both builds: `08` loads `kromschroeder/08.w.ga12.SW1200.csv`, `f6` none,
the status is held by `ga12/Status` only; `35` times out (allowed, not modelled). The room unit's
`05 07` stays an unknown telegram: `35.w.fs1` loads only once `35` answers, which the capture
does not show.

## `wtc32-0424-two-fs-em`: WTC 32, automat 04.24, two room units, a WCM-EM, no manager

Source record: [upstream-issues-third-party-data.md](upstream-issues-third-party-data.md),
section "WTC 32 of ebusd#1814" (log attached to
[john30/ebusd#1814](https://github.com/john30/ebusd/issues/1814) on 2026-10-29).

| Profile item | Bytes | Where |
|---|---|---|
| `08`, `f6`, `35`, `51` identifications | `0a 50 57 3c 00 3c 31 04 24 04 00`, `0a 50 57 57 53 54 31 04 24 04 00`, `0a 50 57 02 00 08 00 96 31 ff ff`, `0a 50 57 03 00 08 00 23 04 ff ff` | record, "Scan lines", raw answers |
| `70 fe 07 04` | `0a 50 57 02 00 08 80 96 33 ff ff` | same table, last row |
| status from `f1` | `01 00 47 0a 00 34 ff ff 00 0a 5f 07 3a` | record, status table, burner off |
| `70 f1 05 07`, `30 f1 05 07` | `bb ff a0 03 00 80 ff ff ff`, `bb ff 70 01 00 80 ff ff ff` | record, "Heat demand and room-unit exchange" |
| `70 51 50 14` | `07 03 00 38 00 15 00 ff` / `09 00 01 1a 16 00 9c 04 96 10` | the attached log, line `2026-10-29 14:37:32.696`, `received unknown MS cmd: 7051501407030038001500ff / 0900011a16009c049610` (the record gives the master part and the range of the 56 answers) |
| `30 08 07 04`, `70 08 07 04`, every 10 min | the `08` answer above | the attached log, `received scan-read scan.08 QQ=30` at 13:12:22, 13:22:22 … and `QQ=70` at 13:13:24, 13:23:26 … |

Left out: what `75` answers (the issue's text and the log disagree, the record leaves it open),
`30 50 50 14` to `50` (unanswered), the `09 02` / `09 03` exchanges of `70` with `51` (no
definition).

Result on 3.2.3, both builds: `08` loads upstream's `kromschroeder/08..hc.csv` (software 04.24 has
no Weishaupt boiler file), `35.w.fs1`, `51.w.em2`, and `75.w.fs2` from `70`'s broadcast
identification without a request to `75`; `f6` none; the status is held by
`broadcast/KaStatus`, as [status-broadcast-owner.md](status-broadcast-owner.md) says for a
boiler without a file of its own and no manager.

A first version of the profile had no `07 04` requests to `08`: ebusd then never scanned `08`
and loaded no file there, the case of `wtc-ob-alone`. On the installation of record, both room
units ask `08` for its identification every ten minutes, so `--scanconfig` finds it there.
Whether the WCM-FS of the WTC-OB of `wtc-ob-alone` does the same is not on record.

## Not verified

- The bench's answers are instant and every telegram is clean: the arbitration failures that are
  the subject of ebusd#1814 are not reproduced.
- No read of the boiler files is run on these two profiles: no `50 22` reading of these automats
  is on record (`08..hc` and `ga12` reads are not answered).
