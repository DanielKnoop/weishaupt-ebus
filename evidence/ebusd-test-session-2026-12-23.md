# Read-only ebusd window: the last unread fields of the vendor tool (2026-12-23)

## What

The third read-only register window through a stock ebusd on the installation's bus: **16 reads, all
answered**. The choice of the reads, and what was left out, is in
[the session's plan](../docs/ebusd-test-session-2026-12-23/README.md). With it, every register the
vendor tool's windows ask at this installation's addresses has an answer on record; the only memory
fields left are those of the boiler's Manufacturer tab (RAM `0x2f`–`0x45`), left out on purpose.

No answer calls for a new definition.

## Equipment

Kromschröder WCM system: two WTC-GB boilers (`08`, `18`, automat software 11.04) in cascade behind a
system manager (`15`); WCM-FS room units at `35`, `75`, `f5`; heating modules at `50`, `51`, `52`.
Burners off without demand during the window. Bus adapter in enhanced mode; ebusd 26.1 (the store's
eBUSd add-on, stock image).

## How it was established

- **Files.** `docs/ebusd-test-session-2026-12-23/probe/`, SHA-256 compared after the copy; ebusd's log:
  16 messages, 16 poll, 0 update. No write line, no `--enablehex`, no `--scanconfig`.
- **Window.** 11:18:12 to 11:22:13, five full rounds and part of a sixth. The bridge was stopped for
  4 min 26 s.
- **Errors.** Seven reads failed (wrong symbol, NAK, read timeout), all of the boilers' `50 00` form.
  Each was answered in other rounds, always with the same bytes.
- **Boilers.** Power-on, reset and shut-off counters and the fault pointer were the same before and
  after: no restart, no fault.

## Room units (`09 02`)

| Address | Registers | Answer, every round |
|---|---|---|
| `35` | 1193, 1257 | `00 80` (no value) |
| `f5` | 3, 45, 303, 304, 443, 444, 2560, 2578 | `00 80` (no value) |

The room units do not hold these settings. In the register survey of 2026-11-19 the heating modules
`51` and `52` answered values for 45 (150), 303 (100), 304 (50), 1193 (300), 2560 (50) and 2578 (0),
"no sensor" (`18 fc`) for 1257; `51` had no value for 3, 443 and 444.

## Boilers (`50 00`)

The first byte is the status, `00`.

| Items | ID | `08` | `18` |
|---|---|---|---|
| RAM `0x6f`, `0x71` | `31 01 6f 01 71` | `00 08 04` | `00 08 d8` |
| RAM `0x72`, `0x74` | `2c 01 72 01 74` | `00 00 00` | `00 00 00` |
| XRAM `0x77`, `0xb3`–`0xb4` | `07 03 77 13 b3` | `00 ff 00 00` | `00 ff 00 00` |

- **`0x6f`, hot-water setpoint (`TWWSOLL_HS`):** 8 °C on both. The manager's heat demand to boiler 1
  carried a hot-water setpoint of 8 °C (`bc1/PowerDemand`) and `ka/DHWSetValue` read 8.0 within ten
  minutes of the window. A copy of a value already defined.
- **`0x71`, outside temperature (`TAUSS_HS`):** 4 °C on `08`, where `bc1/OutsideTemp` read 4.0; `d8` =
  −40, no sensor, on `18`. A second path to `OutsideTemp`.
- **`0x72`, `0x74`, state bytes; `0xb3`, anti-cycling time:** 0 on both, burners off. Says nothing of
  their codes or unit.
- **`0x77`, input 0–10 V:** `ff` on both. The tool masks it with `0x7f`; whether `ff` means an unused
  input is not established.

## What this does not prove

One moment, with the burners off: the matches of `0x6f` and `0x71` rest on one value each. The names are
those of the tool's symbol table.

## Date

2026-12-23.
