# Input H1 and the demand relays, outputs MFA 1 / MFA 2, from recorded histories

## What

- What drives input H1 of the heating modules `51` and `52` (`H1Status`, register 2601) on this
  installation: the demand relay of the thermostatic valves of the module's circuit.
- What is wired to the outputs MFA 1 and MFA 2 of the system manager (owner), and what the
  electrical power of the boiler room shows of it.
- What is wired to output VA of boiler 1 (owner).
- Register 645 of the modules (h439) over a spring of operation.

No definition changes. Nothing here confirms or refutes a hypothesis.

## Sources and their limits

- **Spring 2026**: the three saved Home Assistant databases described in
  [outputs-and-faults-history.md](outputs-and-faults-history.md) (03-08 to 05-10, 06-14 to 07-12), read
  offline. Values decoded by the earlier hand-written CSV files, no raw telegram. Besides the bus
  they hold the power of the boiler room per phase (averages of one minute, a value every one to
  three minutes) and the opening of each thermostatic valve.
- **November 2026**: saved lists of all entity states, with the time of the last change of each.
- **2026-12-05 to 12-23**: the history of the test site's Home Assistant, read on 2026-12-24,
  nothing written. The relay of circuit 2 comes from a cloud service asked about every three
  minutes, so its times are late by up to that much.
- Installation data, not versioned. Times are local, except in the November table (UTC).

## H1 follows the demand relay of the circuit

Relay on: heat wanted. H1 0 (open): heating released; 1 (closed): standby, the function set at P401.

**The relay and H1 themselves**, circuit 2, two switches in the lists of November (UTC):

| Relay off | H1 to 1 | Apart |
|---|---|---|
| 11-06 16:17:33.6 | 16:17:15.5 | 18 s |
| 11-11 16:18:19.5 | 16:18:22.5 | 3 s |

The relay was then read every 45 s, which explains H1 first on 11-06. In every list with both values
(circuits 2 and 3) relay on goes with H1 0 and relay off with H1 1.

**The relay and the pump of the module** (`HcMode`), December. A switch of the relay counts as followed when the pump
switches the same way within 10 minutes:

| Relay | Switches | Pump of its own circuit | Pump of the other circuit |
|---|---|---|---|
| circuit 2 | 169 | 164 | 3 |
| circuit 3 | 35 | 29 | 4 |

Median distance 57 to 106 s. H1 itself has almost no value in that history: it was not read
regularly then.

**The valves**, spring: with no valve of either relay's zone open more than 5 %, H1 of `51` was 1 at 288 of
312 instants, that of `52` at 290 of 311. H1 going to 0 does not coincide with valves
opening: the relay follows the demand of the rooms, not the reported opening.

This answers the open point of
[boiler-room-readings-2026-12-23.md](boiler-room-readings-2026-12-23.md). Limits: the wire was not traced; on
2026-12-23 the relay was offline at both switches of H1 (16:45:42, 16:49:25), so that run adds nothing.

## MFA 2: no pump connected

`05 07` byte 2 shows the circulation of the legionella protection in 13 windows of ten minutes. In
five of them no pump bit of the bus changed from the fifth minute to six minutes after the end. Median power
in W, during (minute 5 to the end) and after (1.5 to 6 min past the end):

| Window | Phase a | Phase b | Phase c |
|---|---|---|---|
| 04-06 09:06 | 48.3 / 48.9 | 18.6 / 18.8 | 22.8 / 22.8 |
| 04-20 09:04 | 73.8 / 112.9 | 56.2 / 55.8 | 23.7 / 23.1 |
| 04-27 09:20 | 49.5 / 49.5 | 19.9 / 20.2 | 23.4 / 23.5 |
| 06-15 09:23 | 46.7 / 46.1 | 19.3 / 19.7 | 22.5 / 23.3 |
| 06-22 09:07 | 26.0 / 26.0 | 18.9 / 19.7 | 22.9 / 23.2 |

Nothing stops at the end of a window (on 04-20 phase a rises, for another reason). The reason is known: the
installation has no circulation loop, and the circulation pump meant for this output is not connected
(owner, 2026-12-24). The setting "circulation pump" stands without effect. For h012 (2702) it follows
that a pump cannot serve as the comparison here; the relay, heard in the output test, or the `04`
window can.

## MFA 1: the sludge separator pump

The output is set to "feed pump"; what is wired to it is the pump of the sludge separator (owner, 2026-12-24).

Five switches of the manager's `Pump` bit, which MFA 1 follows, came with no other pump bit changing within four
minutes. Change of phase b: +18, +21 and +15 W at the start, −19 and −14 W at the stop. In three of them phase
c changed by about 100 W too, so something else switched as well; the pair of 06-18 (+15, −14 W) is clean. This
fits a small pump of about 15 W that starts and stops with the output.

Not seen on site: in the output test of 2026-12-23 the question was about a "feed pump" and the answer that
nothing ran; the separator pump was not named or looked at, so the test says nothing about it. Later
that day the operator noted that this pump already ran before heating was started again, which is not
explained. To see it: MFA 1 on, then off, at screen 527, looking at that pump.

## VA of boiler 1: the pump of heating circuit 1

The pump of heating circuit 1 is wired to output VA of boiler 1 (owner, 2026-12-24). The setting agrees:
P15 is 7 on both boilers ([bc-installer-parameters.md](bc-installer-parameters.md)), which the boiler manual
(document 83251704, pages 47 and 58) gives as the heating pump by way of the room unit #1 or #1+2, switched by the
cascade manager when the boiler has a cascade address (P12 A to E), as both have here. What is
wired to VA of boiler 2, set alike, was not said. The output was not watched on site.

## Register 645 of the modules

The earlier files read 645 at `51` and `52` about every three hours. In all three databases the only value is 0, while the
circuit pumps switched some 250 and 150 times. The pumps here run on or off
([boiler-room-readings-2026-12-23.md](boiler-room-readings-2026-12-23.md)), so 0 fits a module without a
speed-controlled pump; it does not say what another value means. h439 cannot be settled on
this installation.

## Not found in these histories

86 and 87 (h019, h020), 315, the presence register 109 and the memory fields of the boilers
were not recorded. 2600 (h010) shows one closed period, on 03-09, with nothing beside it.

## Date

Values of 2026-03-08 to 2026-12-23; record written on 2026-12-24.
