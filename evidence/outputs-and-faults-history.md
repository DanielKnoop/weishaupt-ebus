# Outputs, faults and the second byte of `05 07`, from the recorded history of spring 2026

## What

- `ka` `OutputMFA1State`, register 65010 (`f2 fd`), and `OutputVAState`, register 65008 (`f0 fd`):
  states of two outputs of the system manager, 0 off, 1 on.
- `fs1`, `fs2`, `fs3` `ErrorStatus`, register 1 (`01 00`): fault code of the room unit, 0 when none.
- `PowerDemand` (`05 07`), byte 2 (`Ukn2`), as the cascade manager sends it to the boilers.
- `OperatingPhase` of the boiler status `50 0a` while the error bit is set.

The first three were hypotheses (h011, h013, h023, [hypotheses.md](../docs/hypotheses.md)), confirmed
on the owner's word on 2026-12-23.

## Source and its limits

The Home Assistant history of the test site: three saved databases, recovered after a corruption
(2026-03-08 to 04-12, 04-12 to 05-10, 06-14 to 07-12; installation data, not versioned), read
offline on 2026-12-23. No bus read was made for this record.

- The values were decoded by the earlier hand-written CSV files
  ([old-csv-hypotheses.md](../docs/old-csv-hypotheses.md)), which used the same register numbers and
  byte positions. The history keeps decoded values, not telegrams: there is no raw telegram to cite.
- A state is stored when it changes (or after a restart), so the counts below are recorded states,
  not reads. A register was read about every three hours, the broadcasts every 10 s.
- Times are local.

## The outputs of the manager, against its broadcast

The manager answers the same two registers at `15`, `50` and `f6`. Each recorded state is compared
with the bit its own broadcast (`KaStatus`, `f1` → `fe`) showed at that moment. VA is set to "DHW
pump" and MFA 1 to "feed pump" ([ebusd-test-session-2026-12-18.md](ebusd-test-session-2026-12-18.md)).

| Register | Broadcast bit | Read at `50` and `f6`: agree | off / on among them | Read at `15`: agree |
|---|---|---|---|---|
| 65008, VA | `DHWPump` | 95 of 95 | 57 / 38 | 96 of 118 |
| 65010, MFA 1 | `Pump` | 164 of 165 | 88 / 77 | 96 of 112 |

The 38 differences at `15` all lie 4 to 11 s before the next change of the broadcast bit: the
register had already changed and the broadcast, sent every 10 s, had not yet said so. The one difference at
`50` / `f6` (MFA 1 off, pump bit on for 944 s) is not explained.

No other pump bit fits: against `DHWPump`, MFA 1 differs in half of its "on" states; against `Pump`,
VA is off in many states where that bit is on.

## The fault code of the room units

F36 (system pressure too low) was pending several times. The boiler sent phase 36 with the error bit
set, and the registers read:

| Fault, from the broadcast of the manager | `35` | `75` | `f5` | Manager (`15`, `50`, `f6`) |
|---|---|---|---|---|
| 03-14 02:22 to 03-15 03:10 | 36 at 05:14, 0 at 04:59 the next day | 36 at 03:44, 0 at 03:29 | 36 at 04:06, 0 at 03:51 | 36 at 02:38, 04:52, 04:28 |
| 03-15 13:29 to 03-16 06:17 | 36 at 13:53, 0 at 07:42 | 36 at 15:21, 0 at 09:10 | 36 at 15:43, 0 at 06:33 | 36 at 14:15, 13:31, 16:05 |
| 04-22 00:32 to 15:50 | 36 at 03:35, 0 at 18:28 | 36 at 00:58, 0 at 06:55, 36 at 09:54, 0 at 12:52 | 36 at 01:20, 0 at 13:14 | 36 at 01:42, 02:29, 02:04; 0 from 16:35 |

At every other recorded state the three units read 0. The register therefore carries the number of
the pending fault, as register 1 of the manager does. On 04-22 `75` and `f5` read 0 while the fault
was still pending at the manager: why is not known. The displays of the units were not noted.

## The phase of `50 0a` while the error bit is set

Each boiler status and the manager's broadcast showed a phase of 36 or 80 exactly when the error bit
was set at the same change (none of the 7 121 recorded phase changes disagrees):

| Sender | 36 | 80 |
|---|---|---|
| first boiler | 0 | 8 |
| second boiler | 6 | 8 |
| manager, broadcast | 6 | 8 |

36 agrees with register 1 of six addresses (table above); 80 with registers 1 at `f6` and `50`,
which read 80 on 04-24 during a W80. The gateway manual says the same of its own value
([broadcast-kastatus.md](broadcast-kastatus.md)); it is now seen on the bus, for these two numbers.
On 05-08, from 19:27 to 21:23, register 1 of the manager read 181 (no communication with a room
unit): the error bit of its broadcast was set and the phase showed no fault number. The phase thus
carries a boiler's fault, not one of the manager.

## Byte 2 of `05 07` from the manager

The value alternates from one telegram to the next between two pairs, `03` / `04` and `05` / `06`.

**`05` / `06`: heating of the manager's direct circuit, off / on.** Compared with the `Heating` flag
of `HcMode` on circuit 1 (`30` → `50`; `50` is the manager's own circuit):

| Telegrams to | Agree | Switches within 30 s of the flag's |
|---|---|---|
| first boiler | 315 282 of 315 299 | 663 of 669 |
| second boiler | 316 703 of 316 856 | 666 of 669 |

The same flag of circuit 2 agrees in 93 to 98 % of the telegrams of the heating season and at 252 of
the 669 switches (first boiler), that of circuit 3 in 80 to 95 % and at 17: circuits 1 and 2 often heat together, which is why
[old-csv-hypotheses.md](../docs/old-csv-hypotheses.md) had tied the pair to both.

**`03` / `04`: circulation of the legionella protection, off / on.** `04` came in 13 windows, each of ten minutes: 11 on a
Monday between 09:04 and 09:31, one on Sunday 05-03 at 03:35, one on Thursday 06-25 at 22:38. In the
ten windows of March to May the tank was at 59.5 or 60.0 °C and the hot-water pump had stopped
within 20 s of the start. The hot-water charge of Monday 09:00 is the anti-legionella cycle of
the installation (owner, 2026-12-23), so `04` follows that charge. Output MFA 2 (register 2702, set
to "circulation pump") was recorded on inside two of the windows (03-23 09:19, 05-03 03:35), the only
ones in which it was read.

The settings of the manager give the same run ([service-tool-pass-2026-12-20.md](service-tool-pass-2026-12-20.md)
and [service-tool-pass-2026-11-29.md](service-tool-pass-2026-11-29.md)): the protection starts at 08:30 (581,
register 65012), on Monday (579), and its circulation time (583, register 2481,
`LegionellaCirculationTime`) is 10:00 min, 600 s. The 13 windows last 599 or 600 s. The room units and
modules hold 180 s in the same register, so the value is the manager's own. `03` / `04` is therefore
the circulation of the legionella protection, off / on. Limits: the settings were read in November and
December, the windows are of March to June; the time was not changed to see the window follow; the
two windows on another day (Sunday 05-03, Thursday 06-25) are not explained; whether `04` also comes
with the daily circulation programme is not known (none seen).

The field keeps its name `ukn2` and its type; its comment says what is established.

## Equipment

Two WTC-GB 250 (automat software 1104), a WCM-KA 3.0, two WCM-EM, two WCM-FS room units: one for
circuits 1 and 2 (`35`, `75`), one for circuit 3 (`f5`).

## Date

Values of 2026-03-08 to 2026-07-12; record written on 2026-12-23.

## Not established

- **2702, output MFA 2 (h012)**: also recorded on for about 10 s on 05-06 and 05-08 at 12:00, outside
  any `04` window. A read during a run of the pump that something else shows would settle it.
- **2600, input H1 of the manager (h010)**: closed on 03-09 between 07:36 and 10:32, nothing recorded
  beside it to compare with.
- **`20 0a` of the modules**, written by the room unit every 20 s: 0, 1, 3, 4 and 5 were recorded.
  3 came with the mixer opening in 17 of 22 states and a flow below its setpoint, 4 with the
  mixer closing in 13 of 13, mostly just after the end of heating, 5 with a flow above the setpoint
  (11 states); 0 and 1 share the ordinary states. It looks like a state of the mixer control; no name is claimed.
  Later ([boiler-room-readings-2026-12-23.md](boiler-room-readings-2026-12-23.md)): bits 0, 1 and 2 are pump, open
  and close in the unit's output test; the register stayed 0 in a normal heating run.
- The other values of byte 1 and bytes 5, 6 and 9 of `05 07`: not looked at here.
