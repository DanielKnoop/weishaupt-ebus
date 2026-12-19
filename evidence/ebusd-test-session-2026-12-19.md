# Read-only ebusd window: the vendor tool's registers still unread (2026-12-19)

## What

The second read-only window through a stock ebusd on the installation's bus, planned in
`docs/plan.md` ("Second read-only ebusd window"): **59 register reads, all answered**, in the
vendor tool's own two-byte form (`09 02 03 <lo> <hi> 02`). Together with the window of 2026-12-18
([ebusd-test-session-2026-12-18.md](ebusd-test-session-2026-12-18.md)), every register of the
tool's batch-5 list (the tool simulator record of 2026-12-18,
[vendor-tool-simulator-2026-12-18.md](vendor-tool-simulator-2026-12-18.md), "Asked by the tool and on no record") at `15`, `35`, `52`, `75` and `f5` is now read through
ebusd, except the hot-water and circulation programmes of `15`, on record in
[modules-programs.md](modules-programs.md).

- 29 reads at the addresses the tool asked (`f-asked`): every one answers "no value" (`00 80`) or
  "no sensor" (`18 fc`, −100.0), as in the register survey of 2026-11-19 by `50 22`.
- 30 reads of the same settings at the heating modules `51` and `52`, which hold the room units'
  circuits (`g-modules`): real values for 86, 87, 129, 271, 277, 857, 1710, 1711, 3103, 3105;
  "no value" for the screed-drying registers 2204–2210.

## Equipment

Kromschröder WCM system: two condensing boilers (`08`, `18`) in cascade behind a system manager
(`15`); room units at `35`, `75`, `f5`; heating modules at `50`, `51`, `52`; a system heat control
at `f6`. Bus adapter in enhanced mode; ebusd 26.1 (the store's eBUSd add-on, stock image).

## How it was established

- **Files.** Two CSV files of `r1` read messages made by
  `docs/ebusd-test-session-2026-12-19/mkprobe.py`; `--checkconfig` in `john30/ebusd:v26.1` with
  the window's arguments: 59 messages, 59 poll. Every line is `r1` on `09 02`; no ID holds `a9`
  or `aa`; register 2970 (the History selector) is in neither file. Their SHA-256 were checked on
  the host against `probe/SHA256SUMS` before the run.
- **Arguments.** `--configpath` (a fresh folder holding the two files only), `--pollinterval=1`,
  `--mqtthost=localhost` (MQTT off), the adapter as `--device`; the add-on added `--foreground
  --updatecheck=off`. No `--enablehex`, no `--scanconfig`, no port. Run and uninstalled by the
  session that installs on the host, on the owner's word.
- **The record** is the add-on's log, filtered to start, poll answers, bus errors and scan
  notices, kept beside the plan in the sessions' notes. Round 1 is kept whole (59 answers);
  round 2 is kept as a sample of lines, with the running session's note that it reproduced every
  round-1 answer; the sample agrees.

| Time (CET) | Step |
|---|---|
| 03:56:41 | bridge add-on stopped |
| 03:56:53 | stock ebusd started; signal acquired 03:56:58 |
| 03:56:58 to 03:58:54 | round 1 (59 reads, one every 2 s) |
| 03:58:56 to 04:00:52 | round 2; then part of round 3 until 04:01:42 |
| 04:01:42 | ebusd stopped |
| 04:01:51 | bridge started; `online` on MQTT 04:02:22 |

The bridge was stopped **5 min 41 s** (planned: 5 to 6 minutes). Its options came back unchanged.

**Errors: 12, all in the partial round 3** (04:00:56 to 04:01:40), on `51` and `52`: `SYN
received` (6), `read timeout` (4), `wrong symbol received` (2), in a row of polls. Every one of
those reads had been answered in rounds 1 and 2. The 2026-12-18 window had 3 errors in about 200
polls, spread out; this cluster was not explained and is noted for the next window.

**Other masters' reads, seen passively.** ebusd also logged two reads of its own messages by other
masters: `f0` read `52` register 12 (`18 fc`) at 03:57:09 and `70` read `51` register 857
(`00 00`) at 03:59:56. They match the pairing already on record (room unit `75`, master `70`, on
module `51`; room unit `f5`, master `f0`, on module `52`: [em-hcmode.md](em-hcmode.md)), and show
that a room unit reads these registers from its module with the same `09 02` request as the tool.
The scan notices at 03:59:52–54 (`f6`, `08`, `51`) are the system manager's own scan, as on
2026-12-18; ebusd did not scan.

## Answers at the addresses the tool asked (`f-asked`)

Hypotheses: `evidence/vendor-tool-hypotheses-2026-12-19.toml` (the catalogue's records, by id;
not merged yet).

| Dev | Reg | Request (`09 02`) | Round 1 | Round 2 | Form says | Value | Hypothesis |
|---|---|---|---|---|---|---|---|
| `15` | 118 | `03 76 00 02` | `18 fc` | `18 fc` | buffer temperature top, SIN ×0.1 °C | −100.0: no sensor | b5-15-118: expected `0x8000`; **refuted**, the manager answers its "no sensor" code |
| `15` | 120 | `03 78 00 02` | `18 fc` | `18 fc` | buffer temperature bottom, SIN ×0.1 °C | −100.0: no sensor | b5-15-120: as 118 |
| `15` | 309 | `03 35 01 02` | `00 80` | `00 80` | not captioned | no value | b5-15-309: **confirmed** |
| `15` | 65006 | `03 ee fd 02` | `00 80` | `00 80` | special level (P304 / P524), UIN ×0.1 °C, 8.0–110.0 | no value | b5-15-65006: expected 8.0–110.0; **refuted** at `15`, the setting is not held there |
| `52` | 12 | `03 0c 00 02` | `18 fc` | `18 fc` | outside temperature, SIN ×0.1 °C | −100.0: no sensor | b5-52-12: expected `0x8000`; **refuted**, "no sensor" code |
| `f5` | 1711 | `03 af 06 02` | `00 80` | `00 80` | not captioned | no value | b5-f5-1711: **confirmed** at `f5`; `51`/`52` hold 0 |
| `75` | 2204 | `03 9c 08 02` | `00 80` | `00 80` | P485 maximum temperature, functional heating, 35.0–60.0 °C | no value | b5-75-2204: expected a value; **refuted** at `75` |
| `75` | 2205 | `03 9d 08 02` | `00 80` | `00 80` | P486 days at maximum, functional heating, 1–30 | no value | b5-75-2205: expected a value; **refuted** at `75` |
| `75` | 2206 | `03 9e 08 02` | `00 80` | `00 80` | P487 cooling days, functional heating, 2–30 | no value | b5-75-2206: expected a value; **refuted** at `75` |
| `75` | 2207 | `03 9f 08 02` | `00 80` | `00 80` | P488 heating-up days, curing heating, 3–30 | no value | b5-75-2207: expected a value; **refuted** at `75` |
| `75` | 2208 | `03 a0 08 02` | `00 80` | `00 80` | P489 maximum temperature, curing heating, 35.0–60.0 °C | no value | b5-75-2208: expected a value; **refuted** at `75` |
| `75` | 2209 | `03 a1 08 02` | `00 80` | `00 80` | P490 days at maximum, curing heating, 7–60 | no value | b5-75-2209: expected a value; **refuted** at `75` |
| `75` | 2210 | `03 a2 08 02` | `00 80` | `00 80` | P491 cooling days, curing heating, 3–30 | no value | b5-75-2210: expected a value; **refuted** at `75` |
| `75` | 3103 | `03 1f 0c 02` | `00 80` | `00 80` | P405 outside sensor correction, ×0.1 K, −4.0–4.0 | no value | b5-75-3103: expected a value; **refuted** at `75` |
| `75` | 3105 | `03 21 0c 02` | `00 80` | `00 80` | P469 pump speed variant: 0 by operating level, 1 by curve | no value | b5-75-3105: expected a value; **refuted** at `75` |

`35`, registers 3, 13, 82, 86, 87, 129, 271, 277, 297, 298, 857, 1710, 2588, 2601: **all `00 80` in both rounds**, as in the survey of 2026-11-19.
The hypotheses `b5-35-*` that expected `0x8000` (3, 13, 82, 86, 87, 271, 277, 857, 1710, 2588,
2601) are **confirmed**; those that expected a value (129: 0.0–10.0; 297: 8.0–85.0; 298:
8.0–80.0) are **refuted** at `35`: the room unit keeps these settings on its module `51`, where
297 and 298 read 75.0 and 45.0 (2026-12-18) and 129 reads 0 (below).

## Answers at the modules (`g-modules`)

Round 2 is marked "—" where the kept sample has no line for it; the running session reports it
identical.

| Reg | Form says (room-unit tab) | `51` | `52` | Value |
|---|---|---|---|---|
| 86 | mixer opening | `00 00` | `00 00` | 0, a live state |
| 87 | mixer closing | `00 00` | — | 0, a live state |
| 129 | P114 setpoint reduction while solar yield, ×0.1 K, 0 = off | `00 00` | `00 00` | 0 (off); the scale is not settled by a 0 |
| 271 | P508 room influence P, a list of 20 entries | `05 00` | `05 00` | 5; which entry of the list it is needs a panel reading |
| 277 | P507 adaptation: 0 off, 1 on | `00 00` | `00 00` | 0 (off, by the form) |
| 857 | pump: 0 stepped, 1 PWM | `00 00` | — | 0 = stepped (as `52` on 2026-12-18) |
| 1710 | solar yield heating circuit: 0 off, 1 Prog 3, 2 flow max | `00 00` | — | 0 = off (as `52` on 2026-12-18) |
| 1711 | not captioned | `00 00` | `00 00` | 0; meaning unknown |
| 2204–2210 | screed drying (functional and curing heating), P485–P491 | `00 80` | `00 80` | no value at both modules |
| 3103 | P405 outside sensor correction, ×0.1 K | `00 00` | `00 00` | 0.0 K by the form; the scale is not settled by a 0 |
| 3105 | P469 pump speed variant: 0 by operating level, 1 by curve | `00 00` | `00 00` | 0 = by operating level, by the form |

For the hypotheses: `b5-75-3103` and `b5-75-3105` (expected a value) are answered at the modules,
0 in both, inside the forms' ranges; `b5-75-2204` to `b5-75-2210` (expected 35.0–60.0 °C or a
number of days) are **refuted** at the room unit and at both modules: on this installation the
screed-drying settings answer "no value" everywhere (no screed-drying sensor is fitted:
[room-thermostat-floor-drying.md](room-thermostat-floor-drying.md)). `b5-35-271` and `b5-35-277`
are answered at the modules (5, 0). `b5-f5-1711` has a value at the modules (0) but no caption.

## Readings

1. The tool's register list for these windows is fully answered on this bus through ebusd; no
   register of it needs a write to be read.
2. A room unit answers "no value" for the circuit settings it shows; the values are on its
   module (`35` and `75` on `51`, `f5` on `52`). A definition of such a setting belongs on the
   module (`em2`, `em3`), as for 297, 298 and 306 on 2026-12-18.
3. The manager's "no sensor" for the buffer temperatures (118, 120) and the module's for the
   outside temperature (12) is `18 fc` (−100.0), not `00 80`.
4. `51` answers 857 = 0 and 1710 = 0, as `52` did on 2026-12-18: the same registers with the same
   form meaning on the other module.

## Proposals (read only)

On the fork branch `tool-reads-2` (on top of `tool-reads`), landed on `weishaupt` on 2026-12-19 for release 3.9.0:
`PumpControl` (857) and `SolarYieldHC` (1710), proposed on 2026-12-18 for `em3`, are referenced
on `em2` as well (reading 4). No other message is proposed: 271 (a list whose mapping needs a
panel reading), 129 and 3103 (a 0 does not settle a scale), 277 and 3105 (a 0 fits any list; a
panel reading of P507 and P469 names them), 1711 (no caption), 86 and 87 (live states), 2204–2210
and the "no value" and "no sensor" registers.

No fixture: `evidence/fixtures.toml` takes readings made with the definition's own request
(`50 22`), and this window read only `09 02`.

## Not verified

- The panel values of P508 (room influence P), P507 (adaptation), P114, P405 and P469 on the room
  units: they would name 271, 277, 129, 3103 and 3105.
- The cause of the send-error cluster in round 3.

## Date

2026-12-19.
