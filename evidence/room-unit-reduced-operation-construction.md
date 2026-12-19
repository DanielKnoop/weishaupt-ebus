# Room unit: reduced operation (register 306) and building construction (register 296)

## What

Two installer settings of the WCM-FS room unit, read only, on `fs1` (`35`) and `fs3` (`f5`):

| Message | Register | ID | Codec | Values | Room-unit parameter |
|---|---|---|---|---|---|
| `ReducedOperation` | 306 | `35 32 01` | UIN | 0 `Antifreeze`, 1 `Setback` (the list of `holidayLevel`) | 501 (381 on the earlier FS window, 350 on the remote control FB) |
| `BuildingConstruction` | 296 | `65 28 01` | UIN | 0 `Heavy`, 1 `Light` | 504 (385 on the earlier FS window, 371 on the FB) |

`ReducedOperation` says what the heating circuit does in its reduced periods: frost protection
only, or the setback room temperature. `BuildingConstruction` is the building's construction,
heavy or light.

Until this record, the two registers were a pair whose split was open: the service tool showed
parameter 381 "reduce" and parameter 385 on a tab that reads both registers. Both registers read
1 on two room units, so their values did not tell them apart
([service-tool-pass-2026-11-29.md](service-tool-pass-2026-11-29.md),
[service-tool-ui-exploration.md](service-tool-ui-exploration.md),
[register-survey-findings.md](register-survey-findings.md)).

## How it was established

**Which register is which parameter: the vendor service tool's code.** Each room-unit window of
the tool builds its items from a register number, a type, and the control that shows the value.
The control's name carries the parameter number:

| Window | Register 306 goes to the control of | Register 296 goes to the control of | Tab |
|---|---|---|---|
| FS 2.0 | parameter 501 | parameter 504 | Engineer, heating circuit 1 |
| FS, earlier form | parameter 381 | parameter 385 | Engineer, heating circuit 1 |
| remote control FB | parameter 350 | parameter 371 | Engineer |

Each control is a two-entry list:
- **parameter 501, 381 and 350:** frost protection, then setback (temperature);
- **parameter 504, 385 and 371:** heavy, then light.

These are our glosses of the entries. The value is the index of the entry: the screens confirm
this for other lists of the same windows (`DHWLoadingPriority`, value 2 "parallel").

The same pairs are in [register-candidates.csv](register-candidates.csv):
- room unit FS 2.0: 296 as parameter 504 and 306 as parameter 501;
- earlier FS: 385 and 381;
- FB: 371 and 350.

They are also in the per-window catalogue of the tool's reads ([vendor-tool-window-catalogue.toml](vendor-tool-window-catalogue.toml)):
- window `room-unit-fs20`, tab "engineer, heating circuit 1": register 306, param 501, "reduced operation", values frost protection / setback;
- same tab: register 296, param 504, "building construction", values heavy / light;
- both read at `unit`.

**Agreement with the screens and a third party.**
- **Service tool screen (2026-11-29):** the screen showed parameter 381 as "reduce" while register 306 read 1. That agrees with index 1 = setback.
- **Third-party bridge:** a bridge for the vendor's gateway, published by a third party (`turbolooser/ebus2mqtt`, [second-installation-ebus2mqtt.md](second-installation-ebus2mqtt.md)), gives register 306 as parameter 501, "reduced operation", with 0 frost and 1 setback. It is an independent source for 306; it has no entry for 296.

**The tool asks for both registers at the unit's address.**
- **Simulator, 2026-12-18:** the tool read both at `35` and at `f5`, in the Engineer heating-circuit tab (`vendor-tool-simulator-2026-12-18.md`, step "engineer-hc"; simulator branch).
- **Real bus, 2026-11-29:** in the service-tool pass it read them at `f5` and at `35`.

**Bytes recorded** (answers without the length byte):

| Address | Register | Request ID | Answer | Value | Record | Date |
|---|---|---|---|---|---|---|
| `35` | 296 | `65 28 01` | `01 00` | 1, Light | [raw-probe-2026-12-01.md](raw-probe-2026-12-01.md) (row 296) | 2026-12-01 |
| `35` | 306 | `35 32 01` | `01 00` | 1, Setback | [second-installation-ebus2mqtt.md](second-installation-ebus2mqtt.md) (the third party's room unit, register 306) | 2026-11-23 |
| `35` | 296, 306 | | `01 00`, `01 00` | 1, 1 | [raw-probe-2026-12-16.md](raw-probe-2026-12-16.md) (two rounds) and the register survey of 2026-11-19 in the same table | 2026-12-16 |
| `f5` | 296, 306 | | `01 00`, `01 00` | 1, 1 | [service-tool-pass-2026-11-29.md](service-tool-pass-2026-11-29.md) (the tool's reads) | 2026-11-29 |
| `51` (module of circuit 2) | 296, 306 | | `01 00`, `01 00` | 1, 1 | [raw-probe-2026-12-16.md](raw-probe-2026-12-16.md) | 2026-12-16 |

The first two rows are transcribed into `fixtures.toml` (see "Fixtures" below).

**Cross-check on the vendor tool (2026-12-19).** The simulator's write test W2 and the real
installation read against it ([vendor-tool-write-tests-2026-12-19.md](vendor-tool-write-tests-2026-12-19.md),
sections "W2" and "The real installation against W2 and W3") place the pair the same way round:
the tool's Write of the Engineer HC tab wrote 296 for its one empty field, 385 "Type of
construction", so **296 = field 385 (building construction, P504)** and **306 = field 381
(reducing operation, P501)**. One source, and it agrees with the tool's code above and with its
catalogue. The definitions already have it so (`BuildingConstruction` `65 28 01`, register 296;
`ReducedOperation` `35 32 01`, register 306): nothing changes.

## Equipment

- Room units WCM-FS 2.0, software 327.26, at `35` (circuit 1, with circuit 2 at `75`) and at `f5`.
- Heating module WCM-EM at `51`.
- For register 306 only: a second installation's room unit at `35`, from the third-party data.

## Definitions

- `Wolf.ReducedOperation` and `Wolf.BuildingConstruction` in `wtc_inc.tsp`. They are used by:
  - `fs1` (`35.w.fs1.tsp`);
  - `fs3` (`f5.w.fs3.tsp`).
- Both are read only. No write was looked at.
- `ReducedOperation` uses the existing value list `Antifreeze` / `Setback` (scalar `reducedOperation`, same enum as `holidayLevel`). Its labels are already accepted.
- `BuildingConstruction` has a new list, `Heavy` / `Light`. Its labels were accepted by the owner on 2026-12-18 (see [terms.md](terms.md), "Reduced operation and building construction").
- Not defined:
  - **`BuildingConstruction` on `fs2` (`75`) and on the heating modules:** `51` answers 296 with 1; no file defines it there.
- `ReducedOperation` on `fs2`, `em2` and `em3` came with a separate step, the tool-register reads of 2026-12-18 ([ebusd-test-session-2026-12-18.md](ebusd-test-session-2026-12-18.md)), landed with this one.

## Fixtures

Both readings waited in `fixtures-pending.toml` while the messages existed only on the fork branch `fs-296-306`; they moved into `fixtures.toml` when the branch landed on `weishaupt` (2026-12-19).

## Date

- 2026-12-18: register-to-parameter mapping from the tool's code; definitions written.
- 2026-12-19: the same mapping from the tool's Write (simulator W2) and the real tab read against it.
- Bytes: 2026-11-23 to 2026-12-16, as the table gives.

## Not verified

- **Labels of 296's list:** they rest on the tool's code alone.
  - On 2026-11-29 the service tool showed parameter 385 empty while register 296 read 1, and the reason is not known.
  - What settles it: read parameter 504 on the room-unit display (installer menu, regulation behaviour) beside a read of `65 28 01`. Heavy should go with 0, light with 1.
- **Value 0 of either register:** never read. Every unit read so far gives 1.
- **The physical effect:** what each setting changes in the room unit's regulation is not described here. The meanings are the parameter names.
