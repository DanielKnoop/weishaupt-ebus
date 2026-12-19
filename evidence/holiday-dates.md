# fs1, fs2, fs3 — holiday dates of the room units (50 22 / 50 23)

## What

Lot C, branch `weishaupt-C` of the ebusd-configuration fork: six settings on each room unit,
read with `50 22` and written with `50 23` from source address `ff`, the checksum of the write
computed by ebusd at run time (see [register-write-crc.md](register-write-crc.md)); files
`src/wolf/35.w.fs1.tsp`, `75.w.fs2.tsp`, `f5.w.fs3.tsp`.

| message | register | read request | content |
|---|---|---|---|
| `HolidayStartDay` | `1b 01` | `0d 1b 01` | day of the month the holiday period starts, 1 to 31 |
| `HolidayStartMonth` | `1c 01` | `c5 1c 01` | month it starts, 1 to 12 |
| `HolidayStartThird` | `1d 01` | `99 1d 01` | third register of the start date, meaning not established |
| `HolidayEndDay` | `1e 01` | `7d 1e 01` | day of the month it ends |
| `HolidayEndMonth` | `1f 01` | `21 1f 01` | month it ends |
| `HolidayEndThird` | `20 01` | `3d 20 01` | third register of the end date, meaning not established |

Each value is two bytes, low byte first, an unsigned number (`UIN`).

## Correction (2026-12-19): `35` and `75` keep one holiday period

`35` (`fs1`) and `75` (`fs2`) are the two bus identities of one room unit, the unit for heating
circuits 1 and 2 ([room-units-shared-store.md](room-units-shared-store.md)); `f5` (`fs3`) is a
unit of its own. The unit keeps **one** holiday period, answered at both addresses, as its
display has one *Vacances* menu (P141, [vendor-codes.md](vendor-codes.md)). `f5` keeps its own.

Batch D below could not show it: it wrote and restored the same values unit by unit, `35` first
and `75` ten seconds later, each change restored before the next unit, and no read of one
address fell while the other held a change. Each address read back what was written to it,
which is also what one shared store gives. The reading "three units, each its own period" was
wrong for `35` and `75`; the bytes and the codec below stand.

### What shows it

Reads from `31`, writes from `ff`, by the deployment session through the bridge on the owner's
go (definitions 3.9.0). **Window 1**, 17:57 to 18:08, from the bridge's results on MQTT (the raw telegrams of
this window are no longer in the add-on's log):

| time | action | result |
|---|---|---|
| 17:57:55–17:58:57 | four writes through `fs1` (`35`): both years to 0, start 19.12 and end 3.1, end year 27, start year 26 | each read back at `35` |
| 17:59:21 | write through `fs2` (`75`): both years to 0 | before 26, after 0 |
| 17:59:37 | write of the day and month through `fs2` | not sent: the bridge's read of `75` just before gave 19, the day written to `35` at 17:58:21 (its last value of `fs2` was 27) |
| 18:07:56 | forced read of the 18 date registers | `35` and `75`: 19.12.0 to 3.1.0; `f5`: 30.10.0 to 1.11.0 |

No write went to `35` after 17:58:57, yet `35` read both years 0 at 18:07: the write to `75` of
17:59:21 moved `35`. Day and month written only to `35` were read at `75`.

**Window 2**, 22:51 to 22:55 (the same session, the period activated on the owner's go), from the add-on's ebusd log, which prints every write ebusd sends
as raw hex (source, target, `50 23`, length, data) and the result of each read:

| time | telegram or read | value |
|---|---|---|
| 22:51:59.086 / .785 | read `fs2` start year / end year | 0 / 0 |
| 22:53:26.188 | write `ff 35 50 23 05 ec 20 01 1b 00` | end year 27 at `35` |
| 22:53:36.846 | write `ff 35 50 23 05 04 1d 01 1a 00` | start year 26 at `35` |
| 22:53:49.294 / 22:53:50.051 | read `fs2` start year / end year | 26 / 27 |
| 22:54:23.672–22:55:05.705 | six writes `ff f5 50 23 05 …` (`1b 01` 19, `1c 01` 12, `1e 01` 3, `1f 01` 1, `20 01` 27, `1d 01` 26) | `f5` read each back |
| 22:55:22 | read `fs2` start year / end year; `fs3` all six | 26 / 27; 19.12.26 to 3.1.27 |

Between the read of 22:51:59 and that of 22:53:49 the log holds no write to `75`: the two
writes went to `35`, and `75` answered the new years 13 s later. `f5` kept 0 until its own
writes. The log shows ebusd's own sends only; that no other master wrote these registers in
the window is not shown here (the ten-day telegram log of 2026-11 had none from `30`, `70` or
`f1` to a room unit: room-units-shared-store, section 3).

### Not an addressing artefact

The holiday rows of the compiled `75.w.fs2.csv` leave `ZZ` empty, read and write lines alike,
and so do the file's default rows (`*r,` and `*w,` with no address): in an ebusd file that is the
file's address, `75`, for the reads and the writes through the definitions, e.g.
`w,,,HolidayStartDay,…,,,5023,0d1b01,…`. Batch D's raw write telegrams to `75` (table below)
are addressed so.
Through the same file, in the same state of 22:55, `fs2` reads `GradientCurve` 20.0 and
`HeatingCircuitType` `Radiator70`, `fs1` 19.0 and `Radiator60`: the `fs2` rows reach another
address than the `fs1` rows. And the period entered on the unit's own display on 2026-11-29
read the same at both addresses, with no bus write at all
([on-site-displays-2026-11-29.md](on-site-displays-2026-11-29.md), section 8).

### Use in the definitions

After 3.9.0: the six date messages of `fs2` carry `shared_with = "fs1/<same name>"` in the
metadata and no write conditions, so that a client shows one period for the unit and writes it
on `fs1`; their write lines stay in the CSV (a write at `75` is kept, in the same store). `fs3`
keeps its own writable period. `HolidayTempLevel` (`3d 01`) carries no marker: no write on one
address read on the other is on record.

## How it was established

Batch D of [choice-date-program-writes.md](choice-date-program-writes.md), section "Ready to
run", sent on site on 2026-11-19 from 13:55:45 to 13:56:19 by the deployment session on the
owner's go, the vendor service tool disconnected: raw `hex` through ebusd, each write from
`ff`, each read from ebusd's own address `31`. Before: the stored period 30.10 to 01.11, both
third registers 0, holiday level `3d 01` 0 (frost protection) on the three units. Order per
unit: start day changed and restored; start month to 9 and kept while the end month went to
10 and back, then restored; end day changed and restored; end third to 24 and kept while the
start third went to 24 and back, then restored. Every intermediate period lay in the past, the
start before the end.

Every write was acknowledged `00`, and the read that followed it gave the value written: 18
changes and 18 restores, 36 of 36. The holiday level read 0 before and after on each unit.
Room unit 2 (`75`), which keeps no program-slot write, takes these. From the telegram log of
the installation, exported read only (`2026-11-19-batch-D.csv`): the write as master data of
`50 23` (the log keeps a write sent from `ff` without its source byte), its acknowledgement,
then the read and its answer.

| unit | time | register | write `50 23` | ack | value | read `50 22` | answer |
|---|---|---|---|---|---|---|---|
| `35` | 13:55:47 | start day | `fc 1b 01 1d 00` | `00` | 29 | `0d 1b 01` | `1d 00` |
| `35` | 13:55:47 | start day | `18 1b 01 1e 00` | `00` | 30 | `0d 1b 01` | `1e 00` |
| `35` | 13:55:47 | start month | `58 1c 01 09 00` | `00` | 9 | `c5 1c 01` | `09 00` |
| `35` | 13:55:48 | end month | `a4 1f 01 0a 00` | `00` | 10 | `21 1f 01` | `0a 00` |
| `35` | 13:55:48 | end month | `f8 1f 01 0b 00` | `00` | 11 | `21 1f 01` | `0b 00` |
| `35` | 13:55:48 | start month | `bc 1c 01 0a 00` | `00` | 10 | `c5 1c 01` | `0a 00` |
| `35` | 13:55:49 | end day | `f4 1e 01 02 00` | `00` | 2 | `7d 1e 01` | `02 00` |
| `35` | 13:55:49 | end day | `10 1e 01 01 00` | `00` | 1 | `7d 1e 01` | `01 00` |
| `35` | 13:55:50 | end, third | `08 20 01 18 00` | `00` | 24 | `3d 20 01` | `18 00` |
| `35` | 13:55:50 | start, third | `bc 1d 01 18 00` | `00` | 24 | `99 1d 01` | `18 00` |
| `35` | 13:55:51 | start, third | `54 1d 01 00 00` | `00` | 0 | `99 1d 01` | `00 00` |
| `35` | 13:55:51 | end, third | `e0 20 01 00 00` | `00` | 0 | `3d 20 01` | `00 00` |
| `75` | 13:55:57 | start day | `fc 1b 01 1d 00` | `00` | 29 | `0d 1b 01` | `1d 00` |
| `75` | 13:55:57 | start day | `18 1b 01 1e 00` | `00` | 30 | `0d 1b 01` | `1e 00` |
| `75` | 13:55:58 | start month | `58 1c 01 09 00` | `00` | 9 | `c5 1c 01` | `09 00` |
| `75` | 13:55:58 | end month | `a4 1f 01 0a 00` | `00` | 10 | `21 1f 01` | `0a 00` |
| `75` | 13:55:59 | end month | `f8 1f 01 0b 00` | `00` | 11 | `21 1f 01` | `0b 00` |
| `75` | 13:55:59 | start month | `bc 1c 01 0a 00` | `00` | 10 | `c5 1c 01` | `0a 00` |
| `75` | 13:56:00 | end day | `f4 1e 01 02 00` | `00` | 2 | `7d 1e 01` | `02 00` |
| `75` | 13:56:00 | end day | `10 1e 01 01 00` | `00` | 1 | `7d 1e 01` | `01 00` |
| `75` | 13:56:01 | end, third | `08 20 01 18 00` | `00` | 24 | `3d 20 01` | `18 00` |
| `75` | 13:56:01 | start, third | `bc 1d 01 18 00` | `00` | 24 | `99 1d 01` | `18 00` |
| `75` | 13:56:02 | start, third | `54 1d 01 00 00` | `00` | 0 | `99 1d 01` | `00 00` |
| `75` | 13:56:02 | end, third | `e0 20 01 00 00` | `00` | 0 | `3d 20 01` | `00 00` |
| `f5` | 13:56:13 | start day | `fc 1b 01 1d 00` | `00` | 29 | `0d 1b 01` | `1d 00` |
| `f5` | 13:56:13 | start day | `18 1b 01 1e 00` | `00` | 30 | `0d 1b 01` | `1e 00` |
| `f5` | 13:56:14 | start month | `58 1c 01 09 00` | `00` | 9 | `c5 1c 01` | `09 00` |
| `f5` | 13:56:14 | end month | `a4 1f 01 0a 00` | `00` | 10 | `21 1f 01` | `0a 00` |
| `f5` | 13:56:15 | end month | `f8 1f 01 0b 00` | `00` | 11 | `21 1f 01` | `0b 00` |
| `f5` | 13:56:15 | start month | `bc 1c 01 0a 00` | `00` | 10 | `c5 1c 01` | `0a 00` |
| `f5` | 13:56:16 | end day | `f4 1e 01 02 00` | `00` | 2 | `7d 1e 01` | `02 00` |
| `f5` | 13:56:16 | end day | `10 1e 01 01 00` | `00` | 1 | `7d 1e 01` | `01 00` |
| `f5` | 13:56:17 | end, third | `08 20 01 18 00` | `00` | 24 | `3d 20 01` | `18 00` |
| `f5` | 13:56:17 | start, third | `bc 1d 01 18 00` | `00` | 24 | `99 1d 01` | `18 00` |
| `f5` | 13:56:17 | start, third | `54 1d 01 00 00` | `00` | 0 | `99 1d 01` | `00 00` |
| `f5` | 13:56:18 | end, third | `e0 20 01 00 00` | `00` | 0 | `3d 20 01` | `00 00` |

## What the third register is

*Settled on 2026-11-29: it is the year on two digits, 0 = no period (read 26 and 27 for a period over two years, and shown as the year by the vendor service tool; `on-site-displays-2026-11-29.md`, section 8). What follows is the state of 2026-11-19.*

*Range 0 to 99 from definitions 3.9.0 (owner's decision of 2026-12-19): the two digits of the year, 0 for no period. The writes of this record (24 and 0, on the three units) are the proof of the codec; the range adds no value that was not already one of two digits.*

*Renamed for definitions 3.0.0 (prepared 2026-12-15, owner's decision): `HolidayStartThird` and
`HolidayEndThird` become `HolidayStartYear` and `HolidayEndYear`, and the field `third` of the
two grouped reads `HolidayStart` and `HolidayEnd` becomes `year`. Register, bytes and type do not
change. The names below are those of the definitions of 2026-11-19.*

Not settled. Both third registers took 24 (`18 00`) and 0 and read them back on the three
units, with the dates of a period in the past. Nothing seen tells a year, a year offset or any
other unit apart: the values 0 and 24 are all that was written. The operator's log of
2026-11-07 reports the third register set back to 0 when the start written is the day of the
write; that was not tried here. The messages are named `...Third` and carry no unit and no
range.

## Day and month

The ranges 1 to 31 and 1 to 12 are those of a calendar date; the values written and read here
(1, 2, 9 to 11, 29, 30) lie inside them. Whether a unit refuses a day that the month does not
have was not tried.

## Equipment

Kromschröder WCM-FS room units at `35`, `75` and `f5` (`SW=2726`): one unit for circuits 1 and 2 at `35` and `75`, one for circuit 3 at `f5`, of a system with a WCM-KA
system manager, two WCM-EM heating modules and two WTC-GB boilers.

## Date

2026-11-19; correction 2026-12-19.

## Not verified

- The meaning of the third register of each date, and its range (settled since: the year on
  two digits, range 0 to 99 from 3.9.0, see above).
- The effect of a period that covers the day (not written: the batch kept every period in the
  past). The holiday level decides what the circuit does during a period (`HolidayTempLevel`).
- A day the month does not have.
- Whether `HolidayTempLevel` is shared between `35` and `75` like the dates.
- The full telegram log of the 2026-12-19 windows (other masters' telegrams).
