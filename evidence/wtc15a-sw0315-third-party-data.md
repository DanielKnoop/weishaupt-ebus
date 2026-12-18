# Gas boiler WTC 15-A, automat 03.15: status broadcasts and the room unit's `50 14`, from a third party

## What

Third-party data, read here only. It comes from one gas condensing boiler WTC 15-A, automat
software 03.15 / hardware 03.01, with one WCM-FS room unit (master `30`, slave `35`), no system
manager, no heating module and no WCM-COM. It is a third installation with this automat, after
the two WTC 25-A of [wtc25a-sw0315-third-party-reads.md](wtc25a-sw0315-third-party-reads.md) and
[second-installation-ebus2mqtt.md](second-installation-ebus2mqtt.md). Nothing was sent to any bus
for this record.

The owner posted the data to this project's own tracker for use in the definitions:
`aghulas/ebusd-configuration#3` (opened 2026-12-17; comments of 2026-12-18 07:42 and 09:06 UTC).
They agreed to be credited. The bus access was an eBUS adapter (enhanced protocol) at the WCM-FS
terminals, with the owner's own listener, and ebusd on 22 Nov only.

| File | sha256 (first 16 hex digits) | Content |
|---|---|---|
| `d_acts_tabelle.txt` (attachment of the 09:06 UTC comment) | `88b83a58ced1eea0` | every boiler broadcast `f1 fe 50 0a` the owner could reconstruct, 22 Nov to 17 Dec 2026, with the room unit's values beside each |

Reception on this bus is poor. Outside about one minute after a restart of the room unit, the
listener receives the boiler's acknowledges but rarely its data (the owner's three earlier
captures, same issue, 07:42 UTC). So broadcasts are few, and only the rows below with a verified
check byte count as received telegrams.

## 1. Status broadcast `50 0a` (`ga315/Status`, model `GasAStatus`)

### Identification

`f6` answered `07 04` with `0a 50 57 57 53 54 b1 03 15 03 01`, seven times with a valid check
byte on 10 Dec 17:44:34–17:45:04. That is manufacturer `0x50`, id `WWST` + `0xb1`, software
0315, hardware 0301; the WTC 25-A shows `WWST1` (`0x31`) there. `08` was decoded by ebusd on
22 Nov as `Kromschroeder;W   ;0315;0301`; no raw answer was kept. So `08.w.ga315.SW0315`
applies.

### Telegrams

Check byte: all eleven rows end in the standard eBUS CRC (polynomial `0x9b`), computed here
over the bytes as sent, escapes `a9 00` / `a9 01` included. That is the usual eBUS rule, not
a Weishaupt one. Two rows hold an escape and fail the check if it is resolved first.
"verified" = the bytes as received; "computed" = the owner rebuilt header and check byte from
stored data (22 Nov: ebusd log without check byte; 11 Dec 22:31: data bytes only). Those four
rows are the owner's reconstruction, not received telegrams.

| Local time (CET) | Telegram | Check byte |
|---|---|---|
| 22 Nov 13:43:22 | `f1 fe 50 0a 0d 01 00 47 1a 00 5a ff 6a 00 02 b8 02 31 e7` | computed |
| 22 Nov 13:43:52 | `f1 fe 50 0a 0d 01 00 47 1a 00 50 ff 6a 00 02 b8 02 31 0c` | computed |
| 22 Nov 13:45:52 | `f1 fe 50 0a 0d 01 00 47 1a 00 46 ff 6a 00 02 b8 02 31 76` | computed |
| 10 Dec 17:44:29 | `f1 fe 50 0a 0d 01 00 47 08 3c 62 ff 5e 00 07 a9 01 05 08 65` | verified |
| 10 Dec 17:44:59 | `f1 fe 50 0a 0d 01 00 47 08 00 5c ff 5e 00 07 a9 01 05 2b 8d` | verified |
| 11 Dec 22:31:48 | `f1 fe 50 0a 0d 01 00 47 1a 00 38 ff 80 00 ff 0e 03 1e fa` | computed |
| 12 Dec 08:06:35 | `f1 fe 50 0a 0d 01 06 7f 5a 29 50 ff 70 00 ff 75 01 28 bf` | verified |
| 14 Dec 08:27:30 | `f1 fe 50 0a 0d 01 06 7f 5a 20 4e ff 5e 00 03 1b 04 26 c8` | verified |
| 16 Dec 17:13:32 | `f1 fe 50 0a 0d 01 06 7f 4a 29 48 ff 56 00 05 29 07 24 7c` | verified |
| 17 Dec 10:21:49 | `f1 fe 50 0a 0d 01 06 7f 4a 21 4c ff 5c 00 05 78 05 24 2f` | verified |
| 17 Dec 15:28:29 | `f1 fe 50 0a 0d 01 06 7f 4a 20 4c ff 5e 00 07 e0 05 23 3c` | verified |

Five more broadcasts exist only as the owner's old decoding (raw bytes rotated away): 10 Dec
14:46:36 / 14:47:06 / 14:47:36 and 11 Dec 09:09:32 / 09:30:05 / 09:50:37. They are not used here.
The owner withdraws an older decoding of 10 Dec 17:44:29 (an escape bug in their listener). The
telegram above decodes to phase 0.

### Decoded with `GasAStatus`, against the room unit

Data bytes counted from 0 after the length byte. "FS" = what the room unit reported, from the
owner's table: register 13 (boiler flow, the last value read before the broadcast, polled about
every 45 s), outside temperature, active hot-water setpoint.

| Time | Phase | byte 2 | byte 3 | Load | Flow | FS flow | DHW | Outside | FS outside | Weighted | Setpoint |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 22 Nov 13:43:22 | 0 | `0100 0111` | `0001 1010` | 0 | 45.0 | – | 53.0 | 2.00 | – | 2.72 | 49 |
| 22 Nov 13:43:52 | 0 | `0100 0111` | `0001 1010` | 0 | 40.0 | – | 53.0 | 2.00 | – | 2.72 | 49 |
| 22 Nov 13:45:52 | 0 | `0100 0111` | `0001 1010` | 0 | 35.0 | – | 53.0 | 2.00 | – | 2.72 | 49 |
| 10 Dec 17:44:29 | 0 | `0100 0111` | `0000 1000` | 60 | 49.0 | 43 | 47.0 | 7.00 | 7 | 5.66 | 8 |
| 10 Dec 17:44:59 | 0 | `0100 0111` | `0000 1000` | 0 | 46.0 | 43 | 47.0 | 7.00 | 7 | 5.66 | 43 |
| 11 Dec 22:31:48 | 0 | `0100 0111` | `0001 1010` | 0 | 28.0 | 55 | 64.0 | −1.00 | −1 | 3.05 | 30 |
| 12 Dec 08:06:35 | 6 | `0111 1111` | `0101 1010` | 41 | 40.0 | 40 | 56.0 | −1.00 | −1 | 1.46 | 40 |
| 14 Dec 08:27:30 | 6 | `0111 1111` | `0101 1010` | 32 | 39.0 | 39 | 47.0 | 3.00 | 3 | 4.11 | 38 |
| 16 Dec 17:13:32 | 6 | `0111 1111` | `0100 1010` | 41 | 36.0 | 36 | 43.0 | 5.00 | 5 | 7.16 | 36 |
| 17 Dec 10:21:49 | 6 | `0111 1111` | `0100 1010` | 33 | 38.0 | 37 | 46.0 | 5.00 | 5 | 5.47 | 36 |
| 17 Dec 15:28:29 | 6 | `0111 1111` | `0100 1010` | 32 | 38.0 | 38 | 47.0 | 7.00 | 7 | 5.88 | 35 |

What holds on this third boiler with automat 03.15:

- **Layout.** Every field decodes inside its range, with the length `0d` of the two WTC 25-A.
- **Outside temperature** (bytes 8–9) equals the room unit's in all 8 rows that have both.
- **Flow** (byte 5, half degrees) equals the room unit's register 13 within 1 K in all five
  phase-6 rows. With the burner off it can differ widely (22:31: 28.0 against 55). Register 13
  is the last value read before the broadcast, up to about 45 s old, so the gap is not
  explained. Left open.
- **`BurnerRunning`** (byte 3, bit 6) is set in exactly the five phase-6 rows and clear in the
  six phase-0 rows, as on the WTC 45-A and the WTC 25-A.
- **`Flame`, `GasValve1`, `GasValve2`** (byte 2, bits 3–5) are set in the phase-6 rows and clear
  in the phase-0 rows. **`Pump`** (bit 6) is set in all eleven, burner off included. Bits 0–2 of
  byte 2 are set in all eleven.
- **`StorageTemp`** (byte 6) is `ff` in all eleven: no sensor, as on the WTC 45-A.
- **`Status1`** (byte 0) is `01` in all eleven.

Not established, kept as recorded:

- **Byte 3, bit 1** (`Ukn3_2`) is set in nine rows and clear in the two of 10 Dec 17:44:29 /
  17:44:59. Those two came within about 1.5 min of a restart of the room unit (17:43). They also
  carry load 60 in phase 0 and a setpoint of 8, then 43 thirty seconds later. The owner's own
  name for the bit is "winter". Outside temperature does not separate the rows (7.0 °C both with
  the bit clear and with it set). It may follow the room unit's demand being established, but
  one restart is not enough.
- **Byte 3, bit 4** (`Ukn3_5`) is set on 22 Nov, 11, 12 and 14 Dec, and clear on 10, 16 and
  17 Dec. It follows nothing visible here.
- **Byte 3, bit 3** is set in all eleven. **Bit 7** is set in none of the received rows. The
  owner reads it as "hot-water mode" from one old decoding (11 Dec 09:50, during a hot-water
  charge), whose raw bytes are gone.
- No bit was found for the diverter valve.
- **Setpoint** (byte 12): 30 at 22:31 on 11 Dec, when the room unit's active hot-water setpoint
  was 30 (night). One row only, and it may be chance.

## 2. Room unit's `50 14` to `50` (`HcMode` of `em1`, master part)

Layout as since 3.5.0 ([hcmode-layout.md](hcmode-layout.md)). This installation's frame
`30 50 50 14 07 03 00 23 80 11 00 5a 8a` (2026-12-17, issue body) reads as flags `03`, setpoint
35.5, room 17, flags `00`, byte 6 `5a`. Nothing answers at `50` here (no module, no manager), as
on the WTC 45-A.

The owner's counts over 43 133 telegrams (comment of 09:06 UTC), not re-checked here:

- **Byte 6** has only two values, `5a` and `3c` (90 and 60). That is twice the active hot-water
  setpoint of the room unit: 45 °C by day, 30 °C at night, switching around 21–22 h and 05–06 h
  with its time program. The stored setpoint stayed 45 throughout. Candidate:
  **hot-water setpoint in force, ×0.5 °C**. Where the room unit sends `ff` (our test site), it
  would mean "none"; not checked.
- **Byte 0, bit 4** is set during the comfort times of the time program. Candidate: comfort
  period.
- In twelve phases of 3 to 34 min the heating bit (byte 0, bit 1) is clear and byte 5 is `08`.
  The timing fits hot-water charging, which agrees with bit 3 of byte 5, already read as hot
  water (`DHW`). The evidence is timing only.

## Not verified

- No raw telegram here backs the `50 14` counts: they are the owner's statement. A few raw
  frames with byte 6 = `3c` at night and `5a` by day, beside the room unit's display, would make
  byte 6 a fixture.
- The 22 Nov and 11 Dec 22:31 rows are reconstructions. Only the seven "verified" rows can serve
  as fixtures.
- Equipment, room-unit values and times as reported by the owner.
