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

### Data bytes of the received broadcasts

The seven verified rows above, as data bytes after the length `0d` (the escape `a9 01` resolved
to `aa`), for the fixtures. The four computed rows are left out.

| Day | Time (CET) | Data bytes |
|---|---|---|
| 2026-12-10 | 17:44:29 | `01 00 47 08 3c 62 ff 5e 00 07 aa 05 08` |
| 2026-12-10 | 17:44:59 | `01 00 47 08 00 5c ff 5e 00 07 aa 05 2b` |
| 2026-12-12 | 08:06:35 | `01 06 7f 5a 29 50 ff 70 00 ff 75 01 28` |
| 2026-12-14 | 08:27:30 | `01 06 7f 5a 20 4e ff 5e 00 03 1b 04 26` |
| 2026-12-16 | 17:13:32 | `01 06 7f 4a 29 48 ff 56 00 05 29 07 24` |
| 2026-12-17 | 10:21:49 | `01 06 7f 4a 21 4c ff 5c 00 05 78 05 24` |
| 2026-12-17 | 15:28:29 | `01 06 7f 4a 20 4c ff 5e 00 07 e0 05 23` |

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

## 3. Raw `50 14` frames of the room unit (second file)

On request, the owner posted 20 raw frames (comment of 2026-12-18 10:45 UTC on
`aghulas/ebusd-configuration#3`). These are the first frames sent as on the wire.

| File | sha256 (first 16 hex digits) | Content |
|---|---|---|
| `e_5014_testdaten.txt` (attachment of the 10:45 UTC comment) | `7561dc2e08161a61` | 20 frames `30 50 50 14 07 …` from the owner's raw log of 12–17 Dec 2026, each with the room unit's values from the owner's Home Assistant |

The 20 frames contain:

- 5 by day and 5 at night;
- a pair on each side of a switch of byte 6 (12 Dec 21:59:54 / 22:00:15, 13 Dec 05:59:54 / 06:00:15);
- the five frames around a phase with the heating bit clear (14 Dec 05:00–05:18);
- one frame with byte 0 = `11`.

Checked here:

- **Check byte.** All 20 frames carry the standard eBUS CRC (`0x9b`) over the bytes as sent.
  In one frame (12 Dec 22:00:15) the check byte is `a9`, sent as `a9 00`.
- **Flow setpoint** (bytes 2–3, `SupplyHCSetTemp`) equals the room unit's register 2 to
  0.002 K in all 20 frames. It is within 1/16 K of the flow setpoint of the room unit's own
  `05 07` (the owner's column). This is a third installation for the layout of 3.5.0.
- **Room temperature** (byte 4, `RoomTemp`):
  - **Truncated, not rounded.** It equals the room unit's register 17, rounded down, in
    19 of 20 frames. Rounding is ruled out by 17.8, 17.6, 15.9 and 16.7, sent as 17, 17, 15
    and 16.
  - **Read earlier.** The exception (13 Dec 02:00:14: 16 against 17.0) is the owner's polling
    lag. The frame changes 2 to 4 min before the register as read, in the three cases the
    owner lists.
- **Byte 6**:
  - `5a` in every frame by day and `3c` in every frame at night.
  - In both pairs the switch falls between two frames 20 s apart, at 22:00 and at 06:00, the
    edges of the time program.
  - The owner gives the room unit's night hot-water setpoint (FS No. 650) as 30.0 and its
    set hot-water setpoint as 45 throughout. So `5a` / `3c` are 45 / 30 °C in half degrees:
    the hot-water setpoint in force.
  - The owner also lists the nine switches of 12–17 Dec, at 21–22 h and 05–06 h, with one
    switch lost in a gap in the log.
- **Byte 5**:
  - `08` exactly in the four frames where bit 1 of byte 0 (heating) is clear (14 Dec, three
    frames; 13 Dec 11:45:15) and `00` in the 16 others.
  - It is bit 3 of byte 5, already `DHW`.
  - The owner's count over 43 133 frames: 12 phases of 3 to 34 min, mostly just after the
    switch to the day hot-water setpoint. That fits hot-water charging; not shown here.
- **Byte 0, bit 4**:
  - Set in one frame only: 13 Dec 11:45:15, byte 0 = `11`.
  - The owner ties it to the comfort times of the room unit's program.
  - On the test site the room units send `01` and `03` only (all frames of
    [em-hcmode.md](em-hcmode.md) and [hcmode-layout.md](hcmode-layout.md)).
  - Bit 0 of byte 0 is set in all 20.
- **No fixture possible.** No frame of this installation can be a fixture:
  - `50` never answers here, and each frame is sent twice and dropped, as on the WTC 45-A.
  - ebusd refuses an `HcMode` telegram without its answer part ("invalid position",
    [hcmode-layout.md](hcmode-layout.md)).
  - Where `50` answers (the test site), byte 6 is `ff`.

## Not verified

- Byte 6 against the room unit's hot-water setpoint in 43 133 of 43 133 frames: the owner's
  statement. Here, 20 raw frames follow the day / night edges, and the owner's FS No. 650 is
  30.0. No register read of the hot-water setpoint sits beside a frame; the `05 07` frames
  carrying it are not in the files.
- Byte 0 bit 4 as comfort period: one frame and the owner's reading.
- The 22 Nov and 11 Dec 22:31 rows are reconstructions. Only the seven "verified" rows can serve
  as fixtures.
- Equipment, room-unit values and times as reported by the owner.
