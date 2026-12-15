# bc1, bc2 — bits `02` and `20` of the third status byte follow the manager's demand

## What

`Boiler1Status` and `Boiler2Status` (the boilers' own status telegrams, `03` → `10` and `13` →
`10`, `50 0a`, 13 data bytes, about every 30 s) carry two bit bytes after the operating phase.
In the second of them, the fourth data byte of the telegram ("byte 3" below, as in the other
records), the definitions name bit `02` `burnerstatus` and bit `20` `fan`, with the labels
"Burner" and "Fan" in the metadata.

**On this installation the two bits are on while the system manager asks the boiler for power
and off while it does not, whatever the burner and the fan do.** They are on with the burner
off before a start, and off with the burner still firing and during post-purge. Bit `40`
(`circpump`) does not behave so: it stays on through the pump run-on.

Up to 2.x this record changed no definition (comments and labels only). From 3.0.0 the two
fields are named `powerrequested` (bit `20`) and `powerrequesttaken` (bit `02`), after the read
of the fan speed of 2026-12-15 below; accepted by the owner ([terms](terms.md)).

## Equipment

Two WTC 250 condensing boilers with WCM-CPU automats (scan `SW=1104;HW=0501`) in cascade under
a WCM-KA system manager (`SW=6618`), which sends each boiler its demand (`05 07`, `10` → `03`
and `10` → `13`, about every 10 s). ebusd on the same bus, listening.

## How it was established

Offline, on 2026-12-01, from the telegram log ebusd kept on the installation: every `05 07` and
`50 0a` telegram from 2026-11-09 15:17 to 2026-11-19 15:37 (local time), exported read-only on
2026-11-19 ([heat-demand.md](heat-demand.md) uses the same export; the file is kept outside the
repository). Passive telegrams only: nothing was sent for this record.

Used: the 57 158 status telegrams of the two boilers and the 171 165 demand telegrams of the
manager to them. **Excluded: 39 status telegrams** that are not a status: 37 with no data
bytes (logged without an answer part), one whose phase reads `ff` and one whose first byte is
not `01` and whose bytes are shifted (both garbled). That leaves 57 119, each compared with the
last demand telegram to the same boiler before it.

"Demand" below is byte 1 of that telegram: `66` (to boiler 1) or `ee` (to boiler 2) is a power
request, `55` or `00` is none ([heat-demand.md](heat-demand.md)); the modulation byte of the
same telegram is above 0 with the first and 0 with the second.

### The two bits against the demand

| Boiler | Status telegrams | Bit `02` equal to the demand | Bit `20` equal to the demand | Bit `40` equal to the demand |
|---|---|---|---|---|
| 1 (`03`) | 28 526 | 28 512 | 28 520 | 27 531 |
| 2 (`13`) | 28 593 | 28 583 | 28 589 | 27 917 |
| both | 57 119 | 57 095 | 57 109 | 55 448 |

The 24 telegrams where bit `02` or bit `20` differs from the demand:

- 22 were sent within one second of a change of the demand (the boiler sends a status at once
  when the demand changes; with timestamps one second apart the order of the two telegrams is
  not sure). In 14 of them only bit `02` differs: it turns a moment after bit `20`, in both
  directions (`00 07 20` at a request, `06 7f 42` at its end).
- 2 follow a gap in the log: the last demand telegram before them is 206 s and 40 s old, where
  the manager sends one every 10 s (2026-11-11 23:25:31 and 2026-11-18 16:07:56). The demand
  at their time is not known.

None of the 24 is a steady state.

### The states, by phase

Phase, bit byte 2, bit byte 3 of the 57 119 telegrams (byte 2: `07` the three unnamed bits,
`08` flame, `10` and `20` gas valves, `40` pump; byte 3: `02`, `20`, `40`):

| Phase | Byte 2 | Byte 3 | Telegrams | Reading |
|---|---|---|---|---|
| 0 burner off | `07` | `00` | 42 218 | idle |
| 0 | `07` | `22` | 190 | demand just received: both bits on, pump and burner off |
| 0 | `07` | `20` | 6 | the same, bit `02` not yet on |
| 0 | `47` | `62` | 297 | demand, pump on, burner off |
| 1, 2, 3 (fan check, pre-purge) | `47` | `62` | 431 | |
| 4, 5 (ignition) | `47`, `67`, `77`, `7f` | `62` | 247 | |
| 6 burner in operation | `7f` | `62` | 12 242 | firing with a demand |
| 6 | `7f` | `40` | 165 | **firing, flame and both gas valves on, the two bits off** |
| 6 | `7f` | `42` | 7 | the same, bit `02` not yet off |
| 7 (gas valve check) | `5f`, `6f` | `62` | 4 | |
| 8 post-purge | `47` | `40` | 296 | **post-purge, the two bits off** |
| 8 | `47` | `62` | 16 | post-purge with the demand kept |
| 0 | `47` | `40` | 998 | pump run-on after a stop |
| 0 | `47` | `42` | 1 | |
| 7 | `00` | `00` | 1 | one telegram of 2026-11-19, not explained |

Against the names:

- `fan` (bit `20`): off in 296 of the 312 post-purge telegrams and in 172 telegrams of phase 6,
  where a fan runs by the nature of the phase; on in 493 telegrams of phase 0 with the burner
  off, 196 of them before the pump even starts.
- `burnerstatus` (bit `02`): on in 488 telegrams of phase 0 (burner off, no flame, valves
  shut), off in 165 telegrams of phase 6.

With the demand instead: of the 12 414 telegrams of phase 6, 12 238 have a request, and both
bits are on in all of them but the one after a gap in the log; the 176 without a request have
both bits off (164), bit `02` alone still on (7), or were sent within a second of the change
(5). A boiler keeps firing for one telegram after the
manager withdraws its request, then stops.

### One start and one stop, boiler 1, 2026-11-12

Demand telegrams (`10` → `03`, `05 07`) and status telegrams (`03` → `10`, `50 0a`), data bytes
after the length byte, some demand telegrams left out:

```
00:48:00  03 10 500a  01 00 07 00 00 5a ff ff 00 0b fe 0c 08    idle
00:48:14  10 03 0507  55 03 6b 03 00 80 00 10 ff                no request
00:48:24  10 03 0507  66 05 78 03 00 80 04 10 ff                request, modulation 2 %
00:48:29  03 10 500a  01 00 07 22 00 5a ff ff 00 0b fe 0c ff    phase 0, pump off: bits 02 and 20 on
00:48:59  03 10 500a  01 04 47 62 2b 46 ff ff 00 0b fd 0c ff    phase 4, pump on
00:49:29  03 10 500a  01 06 7f 62 1c 54 ff ff 00 0b fd 0c ff    phase 6, flame
  …
01:09:21  03 10 500a  01 06 7f 62 19 62 ff ff 00 0b f9 0c ff    phase 6, load 25 %
01:09:35  10 03 0507  66 03 3a 03 00 80 04 10 ff                request
01:09:45  10 03 0507  55 05 36 03 00 80 00 10 ff                request withdrawn
01:09:51  03 10 500a  01 06 7f 40 19 66 ff ff 00 0b f8 0c 08    phase 6, flame, valves, load 25 %: bits 02 and 20 off
01:10:21  03 10 500a  01 00 47 40 00 60 ff ff 00 0b f8 0c 08    phase 0, pump run-on
01:10:51  03 10 500a  01 00 47 40 00 5c ff ff 00 0b f8 0c 08
01:11:20  03 10 500a  01 00 07 00 00 5c ff ff 00 0b f8 0c 08    idle
```

The last byte of the status (`supplysettemp`) changes with the two bits as well: `ff` with a
request, `08` without.

### What the first status after a change of demand shows

Counted on both boilers (the status that follows each change of byte 1 of the demand):

| Change | First status after it (phase, byte 2, byte 3) | Times |
|---|---|---|
| request starts (647) | `00 07 22` or `00 07 20` (pump still off) | 196 |
| | `00 47 62` | 206 |
| | phase 1 to 4, `47 62` | 239 |
| | `06 7f 62` (already firing) | 3 |
| | `00 07 00` (within a second) | 3 |
| request ends (648) | `06 7f 40` or `06 7f 42` (still firing) | 171 |
| | `08 47 40` | 296 |
| | `00 47 40` or `00 47 42` | 176 |
| | `06 7f 62` (within a second) | 5 |

### Other observations that fit

- The record of 2026-12-01 ([bridge-reads-2026-12-01.md](bridge-reads-2026-12-01.md)) saw
  `62` on the firing boiler and `00` on the idle one for 56 minutes and could not separate the
  three bits: no start or stop fell in its window. This export has 647 starts and 648 stops.
- On a second installation, one boiler of another type without a system manager, bit `02` was
  set in three samples, burner off included
  ([second-installation-ebus2mqtt.md](second-installation-ebus2mqtt.md), third-party data, not
  evidence here). A demand flag would explain it; a burner flag would not.
- In the manager's own broadcast (`KaStatus`, `f1` → `fe`, same layout) neither bit is ever set:
  byte 3 is `00` in 78 619 telegrams of the same ten days and `80` in 6 918.

## Read of the fan against the bits (proposal 4), 2026-12-15: no cycle in the window

Read only, through the topics the MQTT bridge publishes (subscriptions, nothing sent):
`bc1/state` and `bc2/state` (with `FanOperation`, `PowerDemand`, `Operation`) and `ka/state`
(with `Boiler1Status` and `Boiler2Status`, the passive status telegrams).

- **Sampling the bridge gives.** From 19:18 to 19:25 `bc1/state` came every 15 to 30 s and
  `ka/state` about every 25 s. The bridge reads `FanOperation` as one of the boiler's polled
  values, not among the values it watches more often: a sample of the fan speed is at best
  15 s old. A stop (phase 6 without the bits, then post-purge, about 30 s each in the telegram
  log above) can therefore be caught but not timed to the second.
- **What would decide.** One pair of samples with `_updated` a few seconds apart: bit `20`
  (`fan`) on with `fanspeedactual` 0 (phase 0 before a start), or bit `20` off with
  `fanspeedactual` above 0 (phase 6 after the request ends, or post-purge). Either rules the
  fan out; the bit on with the fan running and off with the fan stopped in every pair would
  keep it open.
- **What was seen.** Both boilers idle (phase 0, bits off, fan speed 0, no power request,
  `ignitionstoday` 0 on both), decoupler 48 °C against a demand of 34.7 °C. The three heating
  programs and the hot-water program of the installation are off on Wednesdays and on from
  06:30 (heating) and 09:00 (hot water) on Monday, Tuesday, Thursday and Friday: no burner start
  is expected before Thursday 2026-12-17, 06:30, unless the setback temperature calls for one.
  Nothing decided.

## Read of the fan against the bits (proposal 4), 2026-12-15: one start and one stop of boiler 2

Same method as the attempt above, later the same evening. The operator of the installation
opened a hot-water window in the manager's program for two minutes (21:40:41 to 21:42:41, then
restored as captured); boiler 2 started and stopped once, boiler 1 stayed idle (fan 0, bits
off, power demand status `55`). Read only here: one line per new publication of `bc1/state`,
`bc2/state` and `ka/state`. Below, boiler 2: `_updated` of `bc2/state` (fan, power demand) and
of `ka/state` (phase and bits of `Boiler2Status`, from the status telegram itself).

| bc2 / ka `_updated` | `fanspeedset` / `fanspeedactual` / PWM | Power demand status, modulation | Phase | Flame | Bit `02` | Bit `20` |
|---|---|---|---|---|---|---|
| 21:40:57 / 21:40:57 | 0 / 0 / 0 | `ee`, 58 | 0 burner off | off | off | off |
| 21:41:02 / 21:41:00 | 0 / 24 / 30 | `ee`, 58 | 0 | off | off | off |
| 21:41:22 / 21:41:22 | 0 / 24 / 30 | `ee`, 60 | 0 | off | on | on |
| 21:41:52 / 21:41:52 | 0 / 24 / 30 | `ee`, 60 | 4 ignition speed | off | on | on |
| 21:42:32 / 21:42:32 | 56 / 53 / 91 | `ee`, 66 | 6 in operation | on | on | on |
| 21:43:02 / 21:43:02 | 56 / 53 / 91 | `ee`, 10 | 6 | on | on | on |
| 21:44:31 / 21:44:29 | 23 / 23 / 27 | `ee`, 2 | 6 | on | on | on |
| 21:44:50 / 21:44:50 | 23 / 23 / 27 (sample of 21:44:31) | 0, 0 | **8 post-purge** | off | **off** | **off** |
| 21:45:20 | | 0, 0 | 0, pump run-on | off | off | off |

- **Bit `20` is not the fan.** At 21:44:50 the status telegram itself reports phase 8,
  post-purge, with bits `02` and `20` off: the automat says its fan runs and clears the bit in
  the same telegram. Before the start, the fan ran at 24 (PWM 30) at 21:41:02 while the status
  of 21:41:00 had both bits off; the two samples are two seconds apart, so this pair alone would
  not decide, the post-purge does.
- **Both bits follow the power demand as the boiler receives it.** They came on between 21:41:00
  and 21:41:22, after the demand (status `ee` already at 21:40:57), before ignition, and went off
  in the first status after the demand fell to 0 (21:44:50). The manager ended its hot-water
  load at 21:42:54 (operator's log), but the demand to boiler 2 kept status `ee` with a falling
  modulation (10 to 2) until about 21:44:30; the bits stayed on and the burner kept firing at
  minimum load (25 %) for that time. This matches the ten days above: on with the request, off
  at its end, whatever the burner and the fan do.
- **The two bits were not told apart.** They changed in the same sample both times; the samples
  are 15 to 25 s apart, and the telegram log above shows bit `02` a moment after bit `20`.
- **Side observation.** Before ignition the fan ran (24) with `fanspeedset` 0.

## Date

Computed 2026-12-01 from telegrams of 2026-11-09 to 2026-11-19; fan read 2026-12-15 (one cycle).

## Not verified

- **What each bit is.** They follow the demand; that they are the boiler's acknowledgement of
  it, a release of the burner, or two different things (bit `20` turns before bit `02`) is not established. No vendor document read names the bits of this telegram.
- **The fan, measured once.** Read against the bit over one start and one stop of boiler 2
  (2026-12-15, section above), sampled every 15 to 25 s; the decisive point is the post-purge
  telegram with bit `20` off. One boiler, one cycle, a hot-water demand.
- **A demand that is not the manager's.** Every request in the ten days came from the manager
  with a modulation above 0. A boiler running on its own (hot water of its own, chimney-sweep
  function, frost protection, no manager) was not seen: whether the bits come on then is not
  known.
- **Hot-water demand by the boiler's own sensor**, a fault, a lockout, the manual start
  (`manualstartup`) and the service state: none occurred.
- **Other software and other boilers.** Automats 11.04 with a system manager 66.18 only.
- **Bit `40` (`circpump`)**: it equals the pump bit of byte 2 (`40`) in every one of the
  57 119 telegrams, so nothing here contradicts its name; nothing independent confirms it, and
  why the telegram would carry the pump twice is not known.
- The export is outside the repository; the counts above cannot be recomputed from this record
  alone, only the start and stop printed.

## Proposals

Prepared locally on 2026-12-01 on the owner's word, not released: proposal 1 (the two comments,
`bdec4cd` on `weishaupt`) and proposal 3 (known limit in `docs/release-readme.md`). Proposal 2,
the labels, was accepted by the owner the same day and is in the metadata (`f8d9a57`): "Power
request taken" for `burnerstatus`, "Power requested" for `fan`.

1. **Comments.** Say in the comment of the two fields of the `Status` model what was seen: "on
   while the cascade manager requests power from the boiler, whatever the burner does" for
   `burnerstatus`, the same for `fan`, each with "the name is historical". Comment only; no
   name, type or ID changes. It also touches `KaStatus`, which shares the model and never sets
   the bits here.
2. **Labels in the metadata.** "Burner" / « Brûleur » and "Fan" / « Ventilateur » are what a
   user of the companion reads; they say the wrong thing here. A label is not a name and can
   change in a compatible release, with the owner's wording: for example "Power requested" /
   « Puissance demandée » for bit `20` and "Power request taken" / « Demande de puissance prise
   en compte » for bit `02`, or one neutral pair until the two are told apart.
3. **A known limit in the notice** until then: the two values named burner and fan of the
   boiler status do not show the burner or the fan; the burner is `operatingphase` 6 and
   `flame`, the fan is `FanOperation`.
4. **One read to close the fan question**, read only: `FanOperation` of a boiler every few
   seconds across one stop (bridge MQTT, an evening), against bit `20`.
5. Not proposed: renaming the fields. That is a breaking change for a next major version, and
   the meaning should be settled first.
   Done for 3.0.0 (2026-12-15): proposal 4 read one cycle, and the owner accepted
   `powerrequested` and `powerrequesttaken`, also for `ka/Status`.
