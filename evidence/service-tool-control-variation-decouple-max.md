# Service-tool tests: control variation values 2 and 3, de-couple maximum below 78.0

## What

Two short tests on 2026-12-01, each change made by the operator in the vendor service tool, the
bridge's ebusd listening only:

1. `ControlVariation` (register `41 01`, room unit of circuit 3, slave `f5`): which of the raw
   values 2 and 3 is "room" and which "outside and room".
2. `DeCoupleMaxTemp` (register `e6 fd`, system manager, slave `15`): whether the manager takes a
   value below 78.0 °C.

No definition was changed by the tests themselves. Nothing was written from the workbench.
Section 3 adds the range of the de-couple maximum from the manual and section 4 the operator's
`50 23` write of 2026-12-16 that makes `DeCoupleMaxTemp` a setting (definitions 3.1).

## How it was established

The tool reads with its own service `09 02` (`<register> 02`, answer `02 <low> <high>`) and writes
with `09 03` (`<register> <low> <high>`, acknowledged `00`), from source `ff`. The telegrams below
are from the log of the bridge's ebusd (lines "received unknown MS cmd"); the times are those of
that log, local time (UTC+1).

### 1. Control variation (`41 01` on `f5`)

Window of the single-circuit room unit, tab "Engineer HC", line "318 Control variation" (the tool
numbers the setting 318; the room-unit display and the manual number it 315). The open list has
four entries, in this order (screenshot kept outside the repository):

1. Constant supply
2. Weather compensated duct
3. Weather/room compensated duct
4. Room compensated duct

| Time | Chosen in the tool | Write `ff f5 09 03 04 41 01 ..` | Read `ff f5 09 02 03 41 01 02` |
|---|---|---|---|
| 11:26:40 | (before) Weather compensated | | `01 00` |
| 11:29:38 | Room compensated | `03 00`, acknowledged | `03 00` (11:29:41) |
| 11:30:08 | Weather compensated (chosen by mistake for the third entry) | `01 00`, acknowledged | `01 00` (11:30:10) |
| 11:31:27 | Weather/room compensated | `02 00`, acknowledged | `02 00` (11:31:33) |
| 11:32:25 | Weather compensated (restore) | `01 00`, acknowledged | `01 00` (11:32:28) |

So the list index is the raw value: 0 constant flow, 1 outside temperature, **2 outside and room,
3 room**. This is the order of the operator's client table quoted in
[room-units-control-variation.md](room-units-control-variation.md), not the order of the list in
the manual (83277504: constant flow, outside, room, outside and room).

What the circuit did meanwhile (the room sensor read 29.1 °C for a room setpoint of 21.0 °C):

| Time | Raw value | `fs3` `PowerDemand` (status; demand) | `em3` `HcMode` (state; flow setpoint) |
|---|---|---|---|
| until 11:29:34 | 1 | 187; 63.12 °C | on; 61.0 °C |
| 11:29:53 | 3 | 85; 7.00 °C | off; 5.0 °C |
| 11:30:13 to 11:31:14 | 1 | 187; 63.12 °C | on; 61.0 °C |
| 11:31:33 to 11:32:21 | 2 | 85; 7.00 °C | off; 5.0 °C |
| from 11:32:33 | 1 | 187; 63.12 °C | on; 61.0 °C |

With 2 and with 3 the unit withdrew its demand within 20 s, the room being 8 K above its
setpoint, and gave it again within 10 s of the restore. Both values therefore use the room
temperature; the capture does not tell them apart (see "Not verified"). The circuit stayed
about 30 s on 3 and 60 s on 2.

The room unit copies the register to its heating module about every ten minutes (`f0` to `52`,
`09 03`, `41 01`): `01 00` at 11:22:18, `02 00` at 11:32:15 (ten seconds before the restore),
`01 00` again at 11:42:19.

Side effects of the tool's "Write" on this tab. The tool rewrites the whole tab with each
"Write", not the changed line only. With each of the four writes it also sent, all acknowledged:
`af 06` `00 00`, `12 0a` `00 00`, `bb 01` `fa 00`, `bc 01` `03 00`, `9c 08` `c2 01`, `9d 08`
`04 00`, `9e 08` `04 00`, `9f 08` `03 00`, `a0 08` `26 02`, `a1 08` `0d 00`, `a2 08` `03 00`,
`71 09` `ff 00` (the greyed screed fields as displayed, and fillers), and `28 01` `00 80` with
three of the four; with the first write only, `3b 01` `ff ff`. Read back by the tool afterwards:
`af 06`, `12 0a`, `bb 01`, `bc 01`, `9c 08` to `a2 08`, `71 09` answer `00 80` (no value: not
taken), `28 01` answers `01 00` (not taken). **`3b 01` answered `15 00` (21) at 11:26:50 and
`ff ff` from 11:29:50 on**: the start optimisation in effect
([service-tool-pass-2026-11-29.md](service-tool-pass-2026-11-29.md)), a value the unit computes,
took the filler "none". It is not a setting and cannot be set back from the tool; it read `ff ff`
on 2026-11-19 and 24 on 2026-11-29, so the unit has computed it anew before. This differs from
the note of the same morning in
[switchonruntime-quarter-hours.md](switchonruntime-quarter-hours.md), where `3b 01` read `15 00`
after such a write.

### 2. De-couple maximum (`e6 fd` on `15`)

Window of the system manager, tab "Engineer HC", line "553 De-couple Max" (same number as on the
display). On this tab "Write" sent the changed register only.

| Time | Entered in the tool | Write `ff 15 09 03 04 e6 fd ..` | Read `ff 15 09 02 03 e6 fd 02` |
|---|---|---|---|
| 11:12:23 | | | 78.0 (ebusd's own read, `DeCoupleMaxTemp`) |
| 11:34:00 | (before) 78,0 | | `0c 03` (78.0) |
| 11:35:06 | 77,5 | `07 03`, acknowledged | `07 03` (77.5), 11:35:41 |
| 11:36:06 | 78,0 (restore) | `0c 03`, acknowledged | `0c 03` (78.0), 11:36:11 |

The manager takes and returns 77.5 and 78.0. With the write of 78.5 acknowledged and not taken
on 2026-11-17 ([settings-writes.md](settings-writes.md), [survey-reads.md](survey-reads.md)),
78.0 is the upper bound and the register is a setting that can be written, by the tool's service
`09 03`. The value stayed at 77.5 for one minute.

### 3. Range of the de-couple maximum in the manual

Manual of the system manager WCM-KA 3.0, 83258404 (edition 1/2013-04), read on the vendor's
partner portal on 2026-12-16:

- p. 66, menu "Casse-pression / Echangeur": 553 "Max Temp", factory setting 78.0 °C;
- p. 92, section 6.7.25 "Réglage de la température de départ maximale (Sonde B22)": the
  parameter's screen shows 553, standard 78.0 °C, range **8.0 °C – 78.0 °C**; set with the
  rotary knob, saved with OK.

The upper end agrees with the bus (78.5 not taken, 78.0 and 77.5 taken). The lower end, 8.0, is
the manual's only: no value near it was written. The step of 0.5 is that of the other
temperature settings of the manager; on this register only 77.5 and 78.0 were seen.

The same manual gives 552 "Min Temp" (`DeCoupleMinTemp`, `e7 fd`) the range 8.0 °C – 78.0 °C
(p. 91, section 6.7.24), not the 0 – 50 of its definition. Not changed here.

### 4. A `50 23` write from `ff` (operator's test, 2026-12-16)

The definition of the branch makes `DeCoupleMaxTemp` a setting with range 8.0 – 78.0. What it
needed from the bus was one write by the definition's own service, `50 23` from `ff`, of a value
at or below 78.0, taken and read back, then the restore. Test value: 77.5, the one step already
taken through the tool.

Run by the operator on 2026-12-16, service tool off the bus (no telegram from `ff` but these),
the bridge stopped for the window. ebusd was the build with the run-time checksum (fork release
`v26.1-weishaupt.2`, in Home Assistant the add-on "eBUSd (Weishaupt CRC)"), loaded with the
compiled files of the branch in the layout of a release (root files and `kromschroeder/`), scan
configuration on: the scan of `15` loaded `15.w.ka.csv`, and `find` listed the read and the write
line of `DeCoupleMaxTemp`. Commands through `ebusctl`:

```
read -f -c ka DeCoupleMaxTemp            # 78.0
write -s ff -c ka DeCoupleMaxTemp 77.5   # done
read -f -c ka DeCoupleMaxTemp            # 77.5
write -s ff -c ka DeCoupleMaxTemp 78.0   # done
read -f -c ka DeCoupleMaxTemp            # 78.0
```

Telegrams from `grab result all` (`ff` or `31` → `15`; checksum of
[register-write-crc.md](register-write-crc.md) over `e6 fd <low> <high>`):

| Time | Step | Master data | Answer |
|---|---|---|---|
| 15:49 | read before | `50 22 03 dd e6 fd` | `02 0c 03` (78.0) |
| 15:49 | write 77.5 | `50 23 05 7b e6 fd 07 03` | `00` |
| 15:49 | read after, and again 35 s later | `50 22 03 dd e6 fd` | `02 07 03` (77.5) |
| 15:50 | restore 78.0 | `50 23 05 c7 e6 fd 0c 03` | `00` |
| 15:50 | read after | `50 22 03 dd e6 fd` | `02 0c 03` (78.0) |
| 16:02 | write 77.5 again, grabbed before the restore | `50 23 05 7b e6 fd 07 03` | `00` |
| 16:02 | read after | `50 22 03 dd e6 fd` | `02 07 03` (77.5) |
| 16:02 | restore 78.0 | `50 23 05 c7 e6 fd 0c 03` | `00` |
| 16:02 | read after | `50 22 03 dd e6 fd` | `02 0c 03` (78.0) |

The grab of the first run kept one line per message, the last write (the restore), so the write
of 77.5 was made a second time at 16:02 and grabbed before its restore. Both writes are the
telegrams computed before the test, byte for byte.

**Result: the manager takes a `50 23` write from `ff` of 77.5, keeps it (still 77.5 after 35 s)
and returns it; the restore to 78.0 is taken too.** With the write of 78.5 acknowledged and not
taken on 2026-11-17, `DeCoupleMaxTemp` is a setting written by the definition's service, upper
bound 78.0.

## State at the end

`41 01` on `f5`: `01 00` (11:32:28). `e6 fd` on `15`: `0c 03`, 78.0 °C (11:36:11). Both are the
values read before the tests. After section 4, `e6 fd` on `15`: `0c 03`, 78.0 °C (16:02), as
before it.

## Equipment

One WCM-FS room unit for circuit 3 (`f5`, software 327.26) with its heating module (`52`); a
WCM-KA system manager (`15`, software 266.18); vendor service tool with the vendor's bus
interface (source `ff`); bridge with ebusd 26.1 and definitions 2.1.0, listening. Section 4: ebusd `v26.1-weishaupt.2`
with the compiled files of the branch, bridge stopped, service tool off the bus.

## Date

2026-12-01, 11:26 to 11:37; manual read 2026-12-16 (section 3); `50 23` write 2026-12-16,
15:49 to 16:02 (section 4).

## Not verified

- The names of 2 and 3 are the tool's list entries. The room-unit display was not read while 2
  or 3 was set, so the French names "Exté./Amb." and "Ambiance" are tied to the values through
  the tool's English entries only.
- 2 and 3 were set on one unit (`f5`), for a minute each, with the room well above its
  setpoint: both switched the demand off. What tells them apart in regulation (the heating curve
  with room influence against the room alone) was not observed.
- `DeCoupleMaxTemp` was written by `50 23` with 77.5 and 78.0 only (section 4); no other value
  of the range, and from source `ff` only.
- The lower bound 8.0 of `DeCoupleMaxTemp` is the manual's (section 3); no value near it was
  written. Whether the manager keeps the maximum at or above `DeCoupleMinTemp` is not known.
- Whether `3b 01` on `f5` comes back to a number, and when.
- The times of the earlier record of the same day are given there as UTC; the bridge's log
  agrees with local time in this session.
