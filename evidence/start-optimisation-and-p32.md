# Current start optimisation (315) and flow temperature differential P32 (34), display against bus

## What

- `fs1`, `fs2`, `fs3` `CurrentStartOptimisation`, register 315 (`3b 01`), UIN, minutes, `ff ff` = none.
- `bc1`, `bc2` `FlowDifferential`, register 34 (`22 00`), SIN, tenths of a kelvin (parameter P32).

Both were hypotheses (h025, h420, [hypotheses.md](../docs/hypotheses.md)). Confirmed on the owner's
word on 2026-12-23, from readings already on record; nothing was read for this record.

## How it was established

**315.** The room-unit display shows under 503 the longest lead time (the setting, register 272,
`SwitchOnRuntime`) and, as "Réel", the one in effect.

| Date | Unit | Request | Answer | Bus | Display, 503 "Réel" | Source |
|---|---|---|---|---|---|---|
| 2026-11-29 | `f5` | `3b 01`, by the vendor tool | `18 00` | 24 | 00:24 h | [service-tool-pass-2026-11-29.md](service-tool-pass-2026-11-29.md), [on-site-displays-2026-11-29.md](on-site-displays-2026-11-29.md) |
| 2026-11-29 | `35` | `3b 01`, by the vendor tool | `18 00` | 24 | 00:24 h | the same |

The register moves as a computed value does: `f5` answered 13 on 2026-12-16, 14 on 2026-12-18 and 21
after a write of the vendor tool, and `ff ff` when it holds none (the tool's form shows it as "--").
The register that holds the setting, 272, read 3 = 45 min on the same evening, so the two are not the
same value. The vendor tool's form names 315 "current start optimisation", parameter 503.

**34.** The WCM-COM register list names 34 as P32, in tenths ([wcm-com.md](wcm-com.md)).

| Date | Boiler | Request | Answer | Bus | P32 |
|---|---|---|---|---|---|
| 2026-11-19 | `08` | `08 50 22 03 84 22 00` | `28 00` | 4.0 K | 4 °C in the vendor tool's window ([bc-installer-parameters.md](bc-installer-parameters.md)) |
| 2026-11-19 | `18` | `18 50 22 03 84 22 00` | `28 00` | 4.0 K | 4 on the boiler display, 2026-11-29 ([on-site-displays-2026-11-29.md](on-site-displays-2026-11-29.md), section 12); 4 °C in the tool's window |

The survey rows are in [register-survey/](register-survey/README.md), passes 1 and 2.

## Equipment

Two WTC-GB 250 (automat software 1104), a WCM-KA 3.0, two WCM-EM, two WCM-FS room units: one for
circuits 1 and 2 (`35`, `75`), one for circuit 3 (`f5`).

## Date

Readings of 2026-11-19 and 2026-11-29; record written on 2026-12-23.

## Not verified

- **34 at another value.** 4 is the factory value of P32 and also what P49 and other parameters show,
  so the match on its own does not single out P32: the name rests on the WCM-COM list. The bus read
  and the display are ten days apart. P32 was set to 5 for a moment on 2026-11-29, but register 34 was
  not read then. A boiler set to another P32 would settle it.
- **315 against the display at a second value**: one value, on one evening, on two units.
- 315 at `75` answered only `ff ff` (none); it is the same unit as `35`.
- No single `50 22` read of 315 is on record (the tool's reads and `09 02`; the survey read it in a
  group), so it has no fixture. The WCM devices answer both services alike
  ([ebusd-test-session-2026-12-18.md](ebusd-test-session-2026-12-18.md)).
