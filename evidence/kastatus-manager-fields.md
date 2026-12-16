# broadcast — what each field of the status broadcast carries under a system manager

## What

The status broadcast `f1 fe 50 0a` (`KaStatus` of `broadcast`, fields of the shared model
`Status` in `src/wolf/wtc_inc.tsp`) is the boiler's status where a boiler holds `f1` (one
boiler without a system manager: the WTC 25-A of
[second-installation-ebus2mqtt.md](second-installation-ebus2mqtt.md), section 3, third-party
data; the WTC-OB, decoded as `ob/Status` from 3.0.0). On an installation with a system manager
it is sent by the manager ([broadcast-kastatus.md](broadcast-kastatus.md)) and carries the
manager's state ([bridge-reads-2026-12-01.md](bridge-reads-2026-12-01.md), section 2). This
record takes each field in turn for the second case, to decide which names a major version can
correct. It changes no definition.

The model `Status` is shared by three messages: `KaStatus` (the broadcast) and `Boiler1Status`,
`Boiler2Status` of `15.w.ka` (each boiler's own telegram `03` / `13` → `10`, the boiler's
state). A field renamed in `Status` is renamed in all three. Upstream `john30/ebusd-configuration`
has neither `wtc_inc.tsp` nor `KaStatus` (checked against `upstream/master` `9c3ed3a`): the
model is the fork's own.

## Equipment

Two WTC-GB 250 (automats `SW=1104`) in cascade under a WCM-KA system manager (`SW=6618`), two
WCM-EM heating modules, room units at `35`, `75`, `f5`; ebusd on the same bus, listening.

## How it was established

1. **Ten days of telegrams**, read only (the export of 2026-11-09 15:17 to 2026-11-19 15:37 used
   by [boiler-status-demand-bits.md](boiler-status-demand-bits.md); kept outside the
   repository). 85 534 broadcasts from `f1`, each compared with the last status telegram of
   each boiler, the last demand telegram of the manager to each boiler (`05 07`, byte 1: `66` /
   `ee` power requested, `55` / `00` not) and the last demand telegram of each room unit to the
   manager (`05 07`, byte 1: `bb` heating released, `55` not). Computed on 2026-12-15.
2. **The manager's own registers at the same minute**, through the MQTT bridge, read only:
   2026-12-01 (bridge-reads record, section 2) and 2026-12-15 19:35–19:38 (`broadcast/state`
   against `ka/state`).

### Over the ten days

| Field (byte, bit) | What the 85 534 broadcasts read |
|---|---|
| `status1` (0) | 1 in all |
| `operatingphase` (1) | 0 (`BurnerOff`) in all, burners firing or not |
| byte 2 | `40` 42 508, `48` 37 258, `00` 5 768: only `flame` (`08`) and `pump` (`40`) are ever set |
| byte 3 | `00` 78 619, `80` 6 915: only `dhwpump` (`80`) is ever set |
| `load` (4) | `ff` (not available) in all |
| `fluegastemp` (6) | `ff` (not available) in all |

**`flame` (byte 2, bit `08`) follows the manager's power request to the boilers, not a flame.**

| | the manager requests power from at least one boiler | from none |
|---|---|---|
| `flame` on | 36 977 | 281 |
| `flame` off | 332 | 47 944 |

99.3 % agree. Against the flame bits of the two boilers' own telegrams it agrees in 92.8 %
only: `flame` is on in 4 429 broadcasts with neither burner lit (before a start, between the
request and the flame) and off in 1 773 with a burner still lit (after the request ends). The
613 broadcasts that differ from the request are not explained (not all are within one exchange
of a change of the request).

**`pump` (byte 2, bit `40`) is off exactly while no room unit releases heating.** Off in 5 768
broadcasts, all with the three room units sending `55`; on in 79 707 with at least one sending
`bb`, and in 59 with all three at `55` (21 changes in ten days). Whether the bit is a pump the
manager runs while a circuit is released, or the release itself, is not separated.

**`dhwpump` (byte 3, bit `80`)**: on in 6 915 broadcasts. On 2026-12-01 it was on from the start
to the end of a hot-water load of the manager (on at setpoint − 5, off at the setpoint), while
the same bit of the firing boiler's own telegram stayed off; on 2026-11-29 it came on with the
one-time load started on the manager's display (discoveries of those days). The load pump or
the load request: not separated; both last the load.

### The temperatures against the manager's registers

| Date | Broadcast | Manager register |
|---|---|---|
| 2026-12-01 10:09 | `supplytemp` 70.0, `dhwtemp` 46.5, `supplysettemp` 70 | `DeCoupleTemp` 70.2, `DHWTemp` 46.9, `HeatDemandTemp` 70.4 (boiler 1 flow 73.0) |
| 2026-12-01 10:16 | `supplytemp` 67.0 | `DeCoupleTemp` 67.0 |
| 2026-12-15 19:22 | `supplytemp` 47.5, `supplysettemp` 35 | `DeCoupleTemp` 48.5 (read 25 s apart), `HeatDemandTemp` 34.7 |
| 2026-12-15 19:35 | `supplytemp` 45.0, `dhwtemp` 40, `supplysettemp` 35 | `DeCoupleTemp` 45.1, `DHWTemp` 40.2, `HeatDemandTemp` 34.7 (both boilers idle, flow 53) |

`supplytemp` is the de-coupling sensor of the manager (B22), not a boiler flow; `supplysettemp`
is the manager's heat demand in whole degrees; `dhwtemp`, `outsidetemp` and
`outsideweightedtemp` are the manager's tank and outside values, as their names say.

## Field by field

(a) the name is wrong under a manager and the meaning is established; (b) the meaning is not
established; (c) the name fits.

| Field | Under a system manager | Class |
|---|---|---|
| `status1` | always 1 | (c) |
| `operatingphase` | always 0; whether it carries a fault number when the manager has a fault is not known | (b) |
| `ukn2_1`–`ukn2_3` | never set | (b), unnamed |
| `flame` | the manager requests power from at least one boiler (99.3 %) | (a) |
| `gasvalve1`, `gasvalve2` | never set | (b) |
| `pump` | off exactly while no circuit is released; pump or release not separated | (b) |
| `error` | never set (`ka/ErrorStatus` read 0) | (b) |
| `manualstartup`, `burnerstatus`, `service`, `fan`, `circpump`, `ukn3_*` | never set | (b) |
| `dhwpump` | the manager's hot-water load, from setpoint − 5 to the setpoint | (a), as a load; pump or request not separated |
| `load` | never available | (b) |
| `supplytemp` | the de-coupling temperature (B22) | (a) |
| `fluegastemp` | never available | (b) |
| `dhwtemp` | the tank temperature | (c) |
| `outsidetemp`, `outsideweightedtemp` | the manager's outside values | (c) |
| `supplysettemp` | the manager's heat demand, whole degrees | (a) |

On a boiler without a system manager the same names describe the boiler and agree with the
other installation's readings (load, flow temperature, flame, gas valve, pump; section 3 of its
record): renaming the fields of `KaStatus` itself would make them wrong there.

## Decision (2026-12-15)

The owner chose, for 3.0.0, a message of its own for the manager's broadcast rather than
renaming `KaStatus` or the shared `Status`: `ka/Status` in `15.w.ka`, with the fixed source `f1`,
taken where the manager answers the scan (the precedence `ob/Status` uses,
[wtc-ob-third-party-reads.md](wtc-ob-third-party-reads.md)); `BoilerDemand`, `DHWLoad`,
`DeCoupleTemp` and `HeatDemandTemp` for the four fields of class (a), the other names kept
([terms.md](terms.md)). `KaStatus`, `Boiler1Status` and `Boiler2Status` do not change. The
fixtures decode the capture of 2026-11-18 as `ka/Status`, and the WTC-OB telegrams with the
manager's file left out (`without = ["ka"]`).


2026-12-15 (telegrams of 2026-11-09 to 2026-11-19, bridge reads of 2026-12-01 and 2026-12-15).

## Not verified

- A fault of the manager: what `operatingphase` and `error` carry then.
- Why 613 broadcasts differ from the power request (timing of the two telegrams, or another
  condition such as a hot-water request).
- `pump` as a pump or as the heating release; which pump.
- `dhwpump` as the load pump or the load request.
- Other manager software than 66.18, other cascades (one boiler under a manager, three or more).
- A WTC-OB under a system manager: both `ka/Status` and `ob/Status` take `f1` with a fixed
  source. ebusd keeps `ob/Status` and refuses `ka/Status` after a scan (from 3.1.0 only that
  message of `15.w.ka` is lost, see [status-broadcast-owner.md](status-broadcast-owner.md)); who
  sends the status there is not known.
- The precedence of `ka/Status` over `KaStatus` was checked through the fixtures (ebusd with the
  manager's file loaded or left out), not with a scan answer injected as for `ob/Status`.
