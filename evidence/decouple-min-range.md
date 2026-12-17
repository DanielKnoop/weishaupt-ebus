# ka — `DeCoupleMinTemp` (`e7 fd`, parameter 552): range 8.0 to 78.0

## What

The system manager's minimum temperature at the de-couple sensor (B22), `DeCoupleMinTemp`,
register `e7 fd`, value UIN/10 in °C, written by `50 23` from `ff`
([settings-writes.md](settings-writes.md), [register-write-crc.md](register-write-crc.md)).
Up to definitions 3.1.2 its range was 0 to 50, step 0.5. This record sets it to **8.0 to 78.0,
step 0.5**, from the manual, and gives the bus write that checked the part above 50: 50.5 was
taken (section 4).

## How it was established

### 1. The manual

Installation manual of the system manager WCM-KA 3.0, 83258404 (edition 1/2013-04), read on the
vendor's partner portal on 2026-12-16:

- p. 66, menu "Casse-pression / Echangeur": 552 "Min Temp", factory setting 8.0 °C, beside 553
  "Max Temp", 78.0 °C.
- p. 91, section 6.7.24 "Réglage de la température de départ minimale (Sonde B22)": the
  parameter's screen shows 552, standard 8.0 °C, range **8.0 °C – 78.0 °C**; on heat demand the
  cascade raises the flow at least to this value; with a remote demand on input N1 it is the
  flow for 3 V or 6 mA.

The range is the one the same manual gives 553 (p. 92), which the definitions 3.1.0 took for
`DeCoupleMaxTemp` ([service-tool-control-variation-decouple-max.md](service-tool-control-variation-decouple-max.md),
section 3).

An older manual of the first WCM-KA (83240604, edition 03/2006, p. 33, parameters 332 and 333,
"min collect" and "Max collect") prints the minimum as 8 °C to the maximum's value and the
maximum as the minimum's value to 78 °C, factory 8.0 and 78.0. The 3.0 manual prints fixed
bounds; whether the manager 3.0 still keeps the minimum at or below the maximum is not known.

### 2. Where 0 to 50 came from

The range 0 to 50 was that of the table the operator of the installation keeps for the first
settings ([settings-writes.md](settings-writes.md), notes on the ranges). It was never put to the
device: the refusal of 55 on 2026-11-22 happened at the entity, from the definition's own
`@maxValue(50)`, before any telegram was sent. [terms.md](terms.md) noted the mismatch with the
manual already.

### 3. What the bus shows

From `ff` (record [settings-writes.md](settings-writes.md)): read 8.0 (`50 00`, the factory
setting of p. 66), 8.5 taken on 2026-11-15 (`00 e7 fd 55 00`), 10.0 taken on 2026-11-22, each
restored to 8.0 (`70 e7 fd 50 00`). So the step 0.5 is the device's. No value above 10.0 and none
below 8.0 has been written.

The lower bound moves from 0 to 8.0 on the manual alone (a narrower range, the factory value as
its end), as the lower bound of `DeCoupleMaxTemp` did. The upper bound moves from 50 to 78 on
the manual; the write below checks it on the bus.

### 4. Write test by the operator (2026-12-16)

Rule 7: the operator of the installation runs it; nothing here sends to the bus. Same set-up as
section 4 of the `DeCoupleMaxTemp` record: ebusd with the run-time checksum (fork release
`v26.1-weishaupt.2`, the Home Assistant add-on "eBUSd (Weishaupt CRC)"), loaded with the
compiled files of the branch that carries this range, in the layout of a release (the 3.1.2
files would refuse 50.5 before the bus); the bridge stopped for the window, the vendor service
tool off the bus.

Test value **50.5**: the smallest value the old range refused and the new one allows.
Effect while it is set: on heat demand the cascade raises the flow at the separator to at least
50.5 °C. Keep the window to a few minutes.

```
read -f -c ka DeCoupleMinTemp            # expect 8.0
write -s ff -c ka DeCoupleMinTemp 50.5   # expect done
read -f -c ka DeCoupleMinTemp            # expect 50.5; wait >= 30 s, read again
write -s ff -c ka DeCoupleMinTemp 8.0    # restore, expect done
read -f -c ka DeCoupleMinTemp            # expect 8.0
grab result all                          # grab before the restore too, or write 50.5 twice
```

Telegrams `ff → 15` (checksum of [register-write-crc.md](register-write-crc.md) over
`e7 fd <low> <high>`; computed, not captured):

| Step | Master data | Answer |
|---|---|---|
| read before | `50 22 03 81 e7 fd` | `02 50 00` (8.0) |
| write 50.5 | `50 23 05 b9 e7 fd f9 01` | `00` |
| read after | `50 22 03 81 e7 fd` | `02 f9 01` (50.5) |
| restore 8.0 | `50 23 05 70 e7 fd 50 00` | `00` |
| read after | `50 22 03 81 e7 fd` | `02 50 00` (8.0) |

The restore is byte for byte the write of 2026-11-22 already in the fixtures. Checked offline on
2026-12-16 with `scripts/fixtures.py` and ebusd `v26.1-weishaupt.2` loaded with the compiled
files of the branch: `b9 e7 fd f9 01` is taken as the write of `DeCoupleMinTemp` 50.5, and the
answer `f9 01` to `81 e7 fd` reads 50.5.

- **Success:** `00`, then 50.5 read, still 50.5 after 30 s. The range 8.0 to 78.0 stands.
- **Acknowledged, not taken** (8.0 read after `00`, as 78.5 on `e6 fd`): the device's upper
  bound is lower than the manual's; the definition takes 8.0 to 50.0 and the bound is narrowed
  further only by another write.
- **No acknowledgement:** stop, read, restore 8.0 if needed; the range stays 0 to 50 until it is
  understood.

Run by the operator on 2026-12-16 at about 20:49, through `ebusctl` on the add-on above,
loaded with the compiled files of the branch in the layout of a release (the scan of `15`
loaded `15.w.ka.csv`); the bridge stopped for the window, no telegram from `ff` but these (the
vendor tool off the bus). Readings in order: 8.0; write 50.5 `done`; 50.5; 50.5 again 30 s
later; restore 8.0 `done`; 8.0. The value was 50.5 for about 34 s.

Telegrams from `grab result all` (`31` or `ff` → `15`):

| Time | Step | Source | Master data | Answer |
|---|---|---|---|---|
| 20:49 | write 50.5 | `ff` | `50 23 05 b9 e7 fd f9 01` | `00` |
| 20:49 | read while set | `31` | `50 22 03 81 e7 fd` | `02 f9 01` (50.5) |
| 20:49 | restore 8.0 | `ff` | `50 23 05 70 e7 fd 50 00` | `00` |
| 20:49 | read after the restore | `31` | `50 22 03 81 e7 fd` | `02 50 00` (8.0) |

Both writes are the telegrams computed before the test, byte for byte.

**Result: the manager takes a `50 23` write from `ff` of 50.5, above the former bound 50, keeps
it (still 50.5 after 30 s) and returns it; the restore to 8.0 is taken too.** The range 8.0 to
78.0 of the manual stands; the definitions take it.

## Equipment

Section 4: ebusd `v26.1-weishaupt.2` with the compiled files of the branch, at `31`; bridge
stopped, vendor service tool off the bus.

WCM-KA system manager at `15` (software 266.18), two condensing boilers in cascade, a hydraulic
separator with its sensor; no calorifier or buffer sensor.

## Date

Manuals read 2026-12-16; bus writes of 2026-11-15 and 2026-11-22 from
[settings-writes.md](settings-writes.md); operator's write test 2026-12-16, about 20:49
(section 4).

## Not verified

- Any value above 50.5 on the bus, up to 78.0 (only 50.5 was written, section 4).
- The lower bound 8.0 on the bus: 7.5 was not written.
- Whether the manager 3.0 keeps `DeCoupleMinTemp` at or below `DeCoupleMaxTemp` (the 2006
  manual links them; the 3.0 manual does not).
