# Vendor codes: the number a vendor document prints for a value

## What

The metadata of a release names every value by circuit, message and field, and gives it a
label. The vendor manuals and the controller displays name the same value by a number:
parameter 535 on the system manager, P112 on a room unit, P31 or i35 on a boiler. This record
is the source (rule 3) of the vendor codes of the metadata sidecar (`metadata/weishaupt.toml`,
tables `[vendor_schemes]`, `[[vendor_code]]` and `[[vendor_open]]` on the `weishaupt` branch of
the configuration fork), lots 1 and 2 of the study `docs/design-vendor-codes.md`, decided by
the owner on 2026-11-27. Format in `docs/companion-contract.md`, "Vendor codes".

Lot 1: **136 messages**, 44 of their fields among them, **164 codes**:

| Device | Circuits | Messages | Codes on the message | Codes on fields |
|---|---|---|---|---|
| boilers | `bc1`, `bc2` | 17 each | 9 each (i-codes of the register reads) | 22 each, on 8 memory reads |
| system manager | `ka` | 26 | 26 | — |
| room units | `fs1`, `fs3`; `fs2` | 23 each; 22 | 23 each; 22 | — |
| heating modules | `em2`, `em3` | 4 each | 4 each | — |

Lot 2 (from 1.4.1, prepared 2026-11-27): **77 more messages**, 2 more fields, **79 codes**, in
section "Codes of lot 2":

| Device | Circuits | Messages | Codes on the message | Codes on fields |
|---|---|---|---|---|
| boilers | `bc1`, `bc2` | — | — | 1 each (`Operation.pumpspeed`, i22) |
| system manager | `ka` | 16 | 16 | — |
| its direct circuit | `em1` | 15 | 15 | — |
| room units | `fs1`, `fs2`, `fs3` | 14 each | 14 each | — |
| heating modules | `em2`, `em3` | 2 each | 2 each | — |

Display pass (2026-11-29): **24 more messages**, a second code on `ka/HeatDemandTemp` and 1 field
on each boiler, **27 codes**, read on the displays of the installation, in section "Codes of the
display pass"; 24 messages stay open.

Service tool form (2026-12-18, for 3.7.0): **13 more codes on 13 messages** of the room units
and modules, from the vendor tool's form where the manual agrees, without a screen reading, in
section "Codes of the service tool form"; 11 messages stay open.

Lot 3 (fault codes, prepared 2026-11-28): two code lists, `wtc-gb-faults` (44 numbers) and
`wcm-faults` (36), on 17 fields of 17 messages, in section "Codes of lot 3 (fault codes)".

## Schemes

The vendor numbers parameters per product and per manual, not across the range: the same
number names other settings on other devices (601: outside temperature info on the manager,
hot-water maximum on a room unit; 315: control type on a room unit, modulation minimum in an
earlier manager form), and on other boiler series (P42 is the hot-water pump run-on here, the
minimum pump rating on a WTC 25-A, `second-installation-ebus2mqtt.md`). A code is therefore
always given with its scheme, and the scheme names the document whose parameter table the code
is copied from.

| Scheme | Devices | Document | How the manual prints a code | Pattern in the sidecar |
|---|---|---|---|---|
| `wcm-ka-3` | system manager WCM-KA 3.0 | 83258404, 1/2013-04 (French) | three digits, no letter: `535` | `[0-9]{3}` |
| `wcm-fs-2` | room unit WCM-FS 2.0 and heating module WCM-EM 2.1 | 83277504, 3/2012-10 (French) | `P` and three digits: `P112` | `P[0-9]{3}` |
| `wtc-gb` | boiler automat of the WTC-GB 120 … 300-A | 83251704, 1/2020-08 (French); fault codes 1/2025-01 | `P` and two digits (parameters), `i` and two digits (info values), printed with a space: `P 31`, `i 35`; `W` or `F` and two digits (warning and fault codes, from lot 3): `W12`, `F36` | `[PiWF][0-9]{2}` |
| `wcm` | fault codes of the WCM controllers: system manager, room unit, heating module (lot 3) | 83277504, 3/2012-10, and 83258404, 1/2013-04 (French) | three digits: `181` | `[0-9]{3}` |
| `wtc-ob` | oil boiler automat of the WTC-OB 20 … 35-B (code list `wtc-ob-faults`, record [wtc-ob-fault-codes.md](wtc-ob-fault-codes.md)) | 83314005, 1/2024-06 (French) | `W` or `F` and two digits: `W22`, `F43` | `[PiWF][0-9]{2}` |

Spelling: as the manual prints it, without the space (`P31`, `i35`); consumers compare without
case and spaces (owner's decision 4). A module has no display: its values are set and numbered
on the room unit, so modules and room units share one scheme.

**Other editions (survey of the vendor's portal, 2026-11-27,
[vendor-documentation.md](../docs/vendor-documentation.md), sections 1 and 3).**

- `wcm-ka-3` also holds for a **WCM-KA 2.0**: in its manual (83258405, 03/2009) the four numbers
  checked have the same meaning as in the 3.0 manual: 513 *Conf WCM-KA* (p. 63), 535 *Modul Min*
  (pp. 63, 80), 571 *Variante ECS* (pp. 64, 89), 604 *Info KA* (p. 65). Four of the 3.0 numbers
  were compared, not the whole table; a consumer may show a `wcm-ka-3` code on a WCM-KA 2.0 with
  that reserve. The portal lists one edition of the 3.0 manual, the one used.
- `wcm-fs-2` does **not** hold for a **WCM-FS 1.x**: its manual (83251205, WCM-FS and WCM-EM 2.0,
  05/2009) prints the numbers without the `P` and partly shifted (p. 28: 114 and 115 the flow
  setpoints, 116 the slope, 117 the frost protection, 118 the summer / winter changeover, where
  83277504 p. 32 has P115, P116, P117, P118, P119; no 111 and no 114 acceptance; the second
  circuit's 121–124 and 132, 133, 141, 151–154 keep their numbers). A `wcm-fs-2` code must not
  be shown for a 1.x room unit; such a unit would need its own scheme, which this project has
  no unit to check against.
- The boiler scheme `wtc-gb` does not hold for a WTC 15-A … 32-A (83053005), whose P42–P45
  mean other settings ([automat-firmware-tables.md](automat-firmware-tables.md), section 5).

## How the codes were established

- **Manual pages, read on 2026-11-27** through the document store, French editions, text of
  the parameter tables: system manager 83258404 pp. 65–67 (installer menus *Cascade*,
  *Casse-pression / Echangeur*, *Tampon*, *E C S*, *Date*, *Info système*); room unit and module
  83277504 pp. 31–39 (user menus *Réglage#1*, *Réglage#2*, *E C S*, *Vacances*, *Date*; installer
  menus *Mise en service*, *Info système*, *Circuit chauffage*, *Comport. régul*, *E C S*);
  boiler 83251704 pp. 46–51 (menu *Info* i10–i46, menu *Paramètres* P10–P71). Each code below
  is the number the table prints beside the setting whose meaning matches the message (its
  description, its range and its factory value), not only a number from one source.
- **Vendor service tool form**: the number the form prints beside a register,
  `register-candidates.csv` (column `vendor_param`, joined on device and register), from the
  analysis in `vendor-software-analysis.md`. It agrees with the manual for every code below
  except the conflicts settled in the next section.
- **Records of the messages**: the record that established the register or the memory read
  (last column), where the code often already appears in the description (`info value i35`,
  `parameter P31`, `parameter 551`).

## Conflicts, and how they were settled

1. **3xx and 5xx on the system manager** (14 messages: `ChangeOverTime`, `ModulationMin`,
   `ModulationMax`, `BlockingTime`, `ModulationDiffTemp`, `DeCoupleExcessTemp`,
   `DeCoupleMinTemp`, `DeCoupleMaxTemp`, `CalorifierExcessTemp`, `CalorifierSwitchDiff`,
   `DHWSetpoint`, `DHWSwitchDiff`, `DHWExcessTemp`, `DHWLegionellaDay`). The service tool's
   form prints two numbers per register, for example 315 / 535 for `ModulationMin`. The
   manual of the WCM-KA 3.0 lists these settings as 531–594 (pp. 65–66); its 3xx numbers are
   the installer level of the direct circuit #1 (pp. 51–53) and mean other settings (341 is
   the minimum flow temperature of that circuit, not the calorifier excess). The 5xx is kept;
   the 3xx of the form is probably the numbering of an earlier KA and is not published.
2. **Three hot-water parameters one off.** The form prints 580 for `LegionellaStartTime`, 581
   for `CircWithLegionella` and 582 for `LegionellaCirculationTime`. The manual (p. 66) prints
   580 *Cons.temp.antilég.* (setpoint, = `LegionellaSetpoint`, form 580 as well), 581 *Tps fct
   légion.* (start time, factory 22:00), 582 *Circ.Légion.* (circulation pump during the
   protection, factory Arrêt) and 583 *Temps circul.* (circulation time, factory 03:00 min).
   The meanings, the factory values and the types of the registers (a time, an on/off, a
   duration) follow the manual: 581, 582, 583. The description of `LegionellaStartTime`
   already said 581. Two messages carrying 580 in the form is itself the sign of the shift.
3. **`ControlVariation` on the room units**: the form prints 315 / 316, one per heating circuit
   (*Ty régul#1*, *Ty régul#2*, p. 36). `fs1` and `fs3` take P315 (circuit 1 of their unit,
   `room-units-control-variation.md`); `fs2`, the second circuit of the unit for circuits 1
   and 2, is left open (below).
4. **One code on several messages** is not a conflict: P141 (*Vacances, Durée*) covers the six
   holiday-date registers of a room unit, 593 / 594 and P153 / P154 the day and the month of
   the summer-time dates, i31 the register `FlueGasTemp` and the field `fluegastemp` of the
   memory read `Temperatures`.
5. **Room-unit numbers on the heating modules**: a module has no display; P112, P113, P118 and
   P610 are the numbers the room unit shows for the module's circuit (p. 32 and 39). The
   module messages whose number differs by circuit are open (below).

## Codes of lot 1

### WCM-KA 3.0 system manager (`wcm-ka-3`, document 83258404)

| Circuit | Message | Code | Manual (page, menu) | Form register (numbers the form prints) | Record of the message |
|---|---|---|---|---|---|
| `ka` | ChangeOverTime | 532 | p. 65, Cascade | 65004 (312 / 532) | `settings-writes`, `register-write-crc` |
| `ka` | ModulationMin | 535 | p. 65, Cascade | 65003 (315 / 535) | `ka-modulation-limits` |
| `ka` | ModulationMax | 536 | p. 65, Cascade | 65002 (316 / 536) | `ka-modulation-limits` |
| `ka` | BlockingTime | 537 | p. 65, Cascade | 37 (317 / 537) | `settings-writes`, `register-write-crc` |
| `ka` | ModulationDiffTemp | 538 | p. 65, Cascade | 65001 (318 / 538) | `survey-reads` |
| `ka` | RegulationP | 539 | p. 65, Cascade | 671 (539) | `settings-writes`, `register-write-crc` |
| `ka` | RegulationI | 540 | p. 65, Cascade | 670 (540) | `settings-writes`, `register-write-crc` |
| `ka` | DeCoupleExcessTemp | 551 | p. 66, Hydraulic separator / exchanger | 65000 (331 / 551) | `survey-reads` |
| `ka` | DeCoupleMinTemp | 552 | p. 66, Hydraulic separator / exchanger | 64999 (332 / 552) | `settings-writes`, `register-write-crc` |
| `ka` | DeCoupleMaxTemp | 553 | p. 66, Hydraulic separator / exchanger | 64998 (333 / 553) | `survey-reads` |
| `ka` | CalorifierExcessTemp | 561 | p. 66, Buffer | 64995 (341 / 561) | `survey-reads` |
| `ka` | CalorifierSwitchDiff | 562 | p. 66, Buffer | 64994 (342 / 562) | `settings-writes`, `register-write-crc` |
| `ka` | DHWSetpoint | 572 | p. 66, Hot water | 19 (351 / 572) | `settings-writes`, `ka-reads` |
| `ka` | DHWSetbackTemp | 573 | p. 66, Hot water | 650 (573) | `survey-reads` |
| `ka` | DHWSwitchDiff | 575 | p. 66, Hot water | 320 (354 / 575) | `settings-writes`, `register-write-crc` |
| `ka` | DHWExcessTemp | 576 | p. 66, Hot water | 45 (355 / 576) | `ka-reads` |
| `ka` | DHWLoadTime | 577 | p. 66, Hot water | 384 (577) | `settings-writes`, `register-write-crc` |
| `ka` | DHWLegionellaDay | 579 | p. 66, Hot water | 257 (356 / 579) | `choice-date-program-writes` |
| `ka` | LegionellaSetpoint | 580 | p. 66, Hot water | 1415 (580) | `settings-writes`, `register-write-crc` |
| `ka` | LegionellaStartTime | 581 | p. 66, Hot water | 65012 (580) | `survey-reads` |
| `ka` | CircWithLegionella | 582 | p. 66, Hot water | 5107 (581) | `choice-date-program-writes` |
| `ka` | LegionellaCirculationTime | 583 | p. 66, Hot water | 2481 (582) | `settings-writes`, `register-write-crc` |
| `ka` | SummerTimeStartDay | 593 | p. 66, Date | 64990 (593) | `survey-reads` |
| `ka` | SummerTimeStartMonth | 593 | p. 66, Date | 64991 (593) | `survey-reads` |
| `ka` | SummerTimeEndDay | 594 | p. 66, Date | 64992 (594) | `survey-reads` |
| `ka` | SummerTimeEndMonth | 594 | p. 66, Date | 64993 (594) | `survey-reads` |

### WCM-FS 2.0 room unit and WCM-EM 2.1 module (`wcm-fs-2`, document 83277504)

| Circuits | Message | Code | Manual (page, menu) | Form register | Record of the message |
|---|---|---|---|---|---|
| `fs1`, `fs2`, `fs3`, `em2`, `em3` | RoomNormalTemp | P112 | p. 32, Réglage#1 | 5 | `settings-writes`, `room-units-reads`, `heating-modules-reads` |
| `fs1`, `fs2`, `fs3`, `em2`, `em3` | RoomSetbackTemp | P113 | p. 32, Réglage#1 | 8 | `settings-writes`, `room-units-reads`, `room-units-shared-store`, `heating-modules-reads` |
| `fs1`, `fs2`, `fs3`, `em2`, `em3` | RoomFrostProtectionTemp | P118 | p. 32, Réglage#1 | 2580 | `settings-writes`, `room-units-reads`, `room-units-shared-store`, `heating-modules-reads` |
| `fs1`, `fs2`, `fs3` | DHWSetpoint | P132 | p. 32, ECS | 19 | `settings-writes` |
| `fs1`, `fs2`, `fs3` | DHWSetbackTemp | P133 | p. 32, ECS | 650 | `survey-reads` |
| `fs1`, `fs2`, `fs3` | HolidayStartDay | P141 | p. 32, Vacances | 283 | `holiday-dates` |
| `fs1`, `fs2`, `fs3` | HolidayStartMonth | P141 | p. 32, Vacances | 284 | `holiday-dates` |
| `fs1`, `fs2`, `fs3` | HolidayStartYear (`HolidayStartThird` up to 2.x) | P141 | p. 32, Vacances | 285 | `holiday-dates` |
| `fs1`, `fs2`, `fs3` | HolidayEndDay | P141 | p. 32, Vacances | 286 | `holiday-dates` |
| `fs1`, `fs2`, `fs3` | HolidayEndMonth | P141 | p. 32, Vacances | 287 | `holiday-dates` |
| `fs1`, `fs2`, `fs3` | HolidayEndYear (`HolidayEndThird` up to 2.x) | P141 | p. 32, Vacances | 288 | `holiday-dates` |
| `fs1`, `fs2`, `fs3` | HolidayTempLevel | P142 | p. 32, Vacances | 317 | `choice-date-program-writes` |
| `fs1`, `fs2`, `fs3` | SummerTimeStartDay | P153 | p. 32, Date | 64990 | `survey-reads` |
| `fs1`, `fs2`, `fs3` | SummerTimeStartMonth | P153 | p. 32, Date | 64991 | `survey-reads` |
| `fs1`, `fs2`, `fs3` | SummerTimeEndDay | P154 | p. 32, Date | 64992 | `survey-reads` |
| `fs1`, `fs2`, `fs3` | SummerTimeEndMonth | P154 | p. 32, Date | 64993 | `survey-reads` |
| `fs1`, `fs3` | ControlVariation | P315 | p. 36, Mise en service | 321 | `room-units-control-variation` |
| `fs1`, `fs2`, `fs3` | FrostProtectionLimitTemp | P502 | p. 38, Comport. régul | 702 | `settings-writes`, `room-units-reads` |
| `fs1`, `fs2`, `fs3` | SwitchOnRuntime | P503 | p. 38, Comport. régul | 272 | `settings-writes`, `room-units-reads` |
| `fs1`, `fs2`, `fs3` | DHWMaxTemp | P601 | p. 39, ECS | 385 | `survey-reads` |
| `fs1`, `fs2`, `fs3` | DHWLegionellaDay | P605 | p. 39, ECS | 257 | `survey-reads` |
| `fs1`, `fs2`, `fs3` | LegionellaSetpoint | P606 | p. 39, ECS | 1415 | `survey-reads` |
| `fs1`, `fs2`, `fs3` | LegionellaCirculationTime | P609 | p. 39, ECS | 2481 | `survey-reads` |
| `em2`, `em3` | CirculationReturnSetTemp | P610 | p. 39, ECS | 1193 | `survey-reads` |

### WTC-GB boiler automat (`wtc-gb`, document 83251704)

| Circuits | Message | Field | Code | Manual (page, menu) | Form row | Record of the message |
|---|---|---|---|---|---|---|
| `bc1`, `bc2` | SupplyTemp | — | i35 | p. 46, Info | — | `bc-info-values` |
| `bc1`, `bc2` | ReturnTemp | — | i37 | p. 47, Info | — | `bc-info-values` |
| `bc1`, `bc2` | FlueGasTemp | — | i31 | p. 46, Info | — | `bc-info-values` |
| `bc1`, `bc2` | OutsideTemp | — | i33 | p. 46, Info | — | `bc-info-values` |
| `bc1`, `bc2` | DHWTemp | — | i34 | p. 46, Info | — | `bc-info-values` |
| `bc1`, `bc2` | HydraulicSeparatorTemp | — | i39 | p. 47, Info | — | `bc-info-values` |
| `bc1`, `bc2` | SoftwareVersionCPU | — | i44 | p. 47, Info | — | `bc-info-values` |
| `bc1`, `bc2` | SoftwareVersionCUI | — | i45 | p. 47, Info | — | `bc-info-values` |
| `bc1`, `bc2` | BurnerServiceHours | — | i46 | p. 47, Info | — | `bc-counters` |
| `bc1`, `bc2` | Counters | burnerstarts | i42 | p. 47, Info | I42 | `bc-counters` |
| `bc1`, `bc2` | Counters | burnerhours | i43 | p. 47, Info | I43 | `bc-counters` |
| `bc1`, `bc2` | Operation | load | i11 | p. 46, Info | I11 | `bc-live-values` |
| `bc1`, `bc2` | Operation | ionisation | i32 | p. 46, Info | I32 | `bc-live-values` |
| `bc1`, `bc2` | Temperatures | fluegastemp | i31 | p. 46, Info | I31 | `bc-live-values` |
| `bc1`, `bc2` | InstallerParameters1 | supplymaxtemp | P31 | p. 49, Parameters | — | `bc-installer-parameters` |
| `bc1`, `bc2` | InstallerParameters1 | supplymintemp | P30 | p. 49, Parameters | — | `bc-installer-parameters` |
| `bc1`, `bc2` | InstallerParameters1 | specialleveltemp | P18 | p. 49, Parameters | — | `bc-installer-parameters` |
| `bc1`, `bc2` | InstallerParameters1 | serviceinterval | P70 | p. 51, Parameters | — | `bc-installer-parameters` |
| `bc1`, `bc2` | InstallerParameters1 | ignitionload | P35 | p. 49, Parameters | — | `bc-installer-parameters` |
| `bc1`, `bc2` | InstallerParameters2 | fluegassafetytemp | P33 | p. 49, Parameters | — | `bc-installer-parameters` |
| `bc1`, `bc2` | InstallerParameters2 | loadmin | P36 | p. 50, Parameters | — | `bc-installer-parameters` |
| `bc1`, `bc2` | InstallerParameters2 | loadmaxheating | P37 | p. 50, Parameters | — | `bc-installer-parameters` |
| `bc1`, `bc2` | InstallerParameters2 | pumploadmin | P44 | p. 50, Parameters | — | `bc-installer-parameters` |
| `bc1`, `bc2` | InstallerParameters2 | pumploadmax | P45 | p. 50, Parameters | — | `bc-installer-parameters` |
| `bc1`, `bc2` | InstallerParameters3 | flowreturndifftemp | P48 | p. 51, Parameters | — | `bc-installer-parameters` |
| `bc1`, `bc2` | InstallerParameters3 | pumprunonheating | P41 | p. 50, Parameters | — | `bc-installer-parameters` |
| `bc1`, `bc2` | InstallerParameters3 | dhwboosttemp | P50 | p. 51, Parameters | — | `bc-installer-parameters` |
| `bc1`, `bc2` | InstallerParameters4 | loadmaxdhw | P38 | p. 50, Parameters | — | `bc-installer-parameters` |
| `bc1`, `bc2` | InstallerParameters4 | pumploaddhw | P46 | p. 50, Parameters | — | `bc-installer-parameters` |
| `bc1`, `bc2` | InstallerParameters4 | pumprunondhw | P42 | p. 50, Parameters | — | `bc-installer-parameters` |
| `bc1`, `bc2` | InstallerParameters5 | boileraddress | P12 | p. 48, Parameters | — | `bc-installer-parameters` |

## Codes of lot 2

Lot 2 took the 107 messages that `weishaupt-1.4.0` listed open for an unread manual page (the
34 circuit pairs were out of scope) and read the pages the study names, through the document
store, French editions, on 2026-11-27: system manager 83258404 pp. 33–46 (standard info
display, user level of the direct circuit #1), 50–62 (installer level of the direct circuit
#1), 65–71 (installer menu tables, configuration views), 82–86 and 92–98 (cascade orders, hot
water) and 105–110 (system info, fault history); room unit and module 83277504 pp. 35–39
(installer menu tables) and the chapters they point to (6.5.9 *Info système*, pp. 52–53; the
module menus pp. 99–100; the standard display p. 28); boiler 83251704 pp. 46–47 (menu
*Info*). The service tool's form prints no number for any register of lot 2 except the one
named under `DHWLoadingPriority` below.

Outcome: **77 messages and 2 fields coded** (79 codes), **14 messages still open** (3 circuit
pairs, 10 for the display, 1 mismatch), and **16 found to have no number in any menu** of the
manuals, so no longer listed open.

### The direct circuit of the system manager

The direct circuit #1 of the WCM-KA has its own user level (`Utilisateur #1`, 111–118, 141,
142, pp. 37–46) and installer level (`Installateur #1`, 311–413, pp. 51–62), both in document
83258404, so its codes are in scheme `wcm-ka-3`; no new scheme is needed. They are set on the
manager's display, not on a room unit's: address `50` (`em1`) is that circuit (same device as
`15`, `heating-modules-reads.md`, `em1-clock-program.md`), and address `15` (`ka`) answers the
same registers 5, 8 and 0x0028 with the same values. The direct circuit numbers its settings
differently from a room unit (scheme `wcm-fs-2`): 116 is its slope, 117 its frost protection
room temperature and 118 its summer / winter changeover, where a room unit has P117 slope,
P118 frost protection and P119 changeover. The scheme keeps them apart.

| Circuits | Message | Code | Manual (page, menu) | Fit with the definition |
|---|---|---|---|---|
| `ka`, `em1` | RoomNormalTemp | 112 | pp. 37, 39, *Réglage #1* | *Ambiance normale*, 16.0–35.0 °C, factory 21.5: the range of `em1` |
| `ka`, `em1` | RoomSetbackTemp | 113 | pp. 37, 40, *Réglage #1* | *Ambiance réduite*, 10.0–21.5 °C, factory 16.0: the range noted in `50.w.em1.tsp` |
| `em1` | GradientCurve | 116 | pp. 37, 44, *Réglage #1* | *Pente*, 2.5–40.0 (type *Universel*), factory 10.0: the range noted in `50.w.em1.tsp` |
| `em1` | RoomFrostProtectionTemp | 117 | pp. 37, 45, *Réglage #1* | *Ambiance antigel*, 4.0–16.0 °C, factory 10.0: same range |
| `em1` | SummerWinterChangeOverTemp | 118 | pp. 37, 46, *Réglage #1* | *Commut. Été/hiver*, 8.0–30.0 °C or off, factory 20.0: same range |
| `em1` | SupplyMinTemp | 341 | pp. 53, 57, *Circuit direct #1* | *min départ*, factory 8.0 °C; the manual bounds it by 342 (8.0–75.0 on the screen), the definition by 8–82 |
| `ka`, `em1` | SupplyMaxTemp | 342 | pp. 53, 55, 57, *Circuit direct #1* | *Max départ*, 8.0–82.0 °C (upper bound by circuit type, p. 55), factory 75.0: same range |
| `em1` | ErrorCode | 608 | pp. 67, 110, *Info système* | *Historique défauts*: ten entries with origin, code, date and time; code 00 when a fault clears |
| `em1` | ErrorType | 608 | pp. 67, 110, *Info système* | the same entry (the selector `ErrorId` has no number: it is the scroll of the display) |
| `em1` | ErrorDevice | 608 | pp. 67, 110, *Info système* | origin of the entry (`KA#` in the manual's example) |
| `em1` | ErrorMinute | 608 | pp. 67, 110, *Info système* | time of the entry |
| `em1` | ErrorHour | 608 | pp. 67, 110, *Info système* | time of the entry |
| `em1` | ErrorDay | 608 | pp. 67, 110, *Info système* | date of the entry |
| `em1` | ErrorMonth | 608 | pp. 67, 110, *Info système* | date of the entry |
| `em1` | ErrorYear | 608 | pp. 67, 110, *Info système* | date of the entry |

The fault log of `em1` (`em1-fault-log.md`) is the manager's: `50` is the manager itself, and
the manual keeps one history, under 608 of the manager's installer menu. The direct-circuit
level has no fault history of its own.

### System info and cascade of the system manager

| Circuit | Message | Code | Manual (page, menu) | Fit with the definition |
|---|---|---|---|---|
| `ka` | HeatDemandTemp | 602 | pp. 67, 109, *Info système* | *T° cons*, the system setpoint temperature; the form names register 2 the same way; read 59.6 and 35.7 °C (`ka-reads.md`) |
| `ka` | OutsideTemp | 601 | pp. 67, 109, *Info système* | *Extérieur, actuel*: the current outside temperature (sensor B1) |
| `ka` | OutsideWeightedTemp | 601 | pp. 67, 109, *Info système* | *Extérieur, pondéré*: the weighted outside temperature |
| `ka` | ModulationStatus | 603 | pp. 67, 109, *Info système* | *Modulation*: the current modulation degree, % |
| `ka` | DeCoupleTemp | 604 | pp. 67, 109, *Info système* | *Info KA, Casse pression* / *Secondaire échangeur*: sensor B22 |
| `ka` | PlateExchangerPrimaryTemp | 604 | pp. 67, 109, *Info système* | *Info KA, Primaire échangeur*: sensor B24 (p. 109; see the conflict below) |
| `ka` | DHWTemp | 605 | pp. 67, 109, *Info système* | *E C S*: the hot-water temperature |
| `ka` | VersionMajor | 609 | pp. 67, 109, *Info système* | *Version WCM-KA*: software version, one code on its two parts |
| `ka` | VersionMinor | 609 | pp. 67, 109, *Info système* | the same version, minor part |
| `ka` | BoilerSequence1First | 533 | pp. 65, 82, *Cascade* | *Ordre casc 1*, factory `A B C D`: the boilers in their order, one code on its positions |
| `ka` | BoilerSequence1Second | 533 | pp. 65, 82, *Cascade* | the same order, second position |
| `ka` | BoilerSequence2First | 534 | pp. 65, 83, *Cascade* | *Ordre casc 2*, factory `D C B A` |
| `ka` | BoilerSequence2Second | 534 | pp. 65, 83, *Cascade* | the same order, second position |

The outside values are shown a second time on the direct-circuit level (411, *Extérieur*, p.
62), and the circuit and system setpoints under 413 (*Info HK*). Those numbers are the same
values seen from the direct circuit; only the manager's own 6xx are published, one code per
message.

### Room units and modules

| Circuits | Message | Code | Manual (page, menu) | Fit with the definition |
|---|---|---|---|---|
| `fs1`, `fs2`, `fs3` | OutsideTemp | P331 | pp. 36, 52, *Info système* | *Extérieur, Actuel*: current outside temperature |
| `fs1`, `fs2`, `fs3` | OutsideWeightedTemp | P331 | pp. 36, 52, *Info système* | *Extérieur, Pondéré*: the weighted value used as reference |
| `fs1`, `fs2`, `fs3` | OutsideMixedTemp | P331 | pp. 36, 52, *Info système* | *Extérieur, Mélangé*: outside temperature with the building's characteristics |
| `fs1`, `fs2`, `fs3` | RoomTemp | P522 | p. 39, *Info CircuitChauf.* | *T. Ambiance*, °C, also the main line of the standard display (p. 28); one room sensor per unit, so the same number on both circuits of the unit for circuits 1 and 2 |
| `fs1`, `fs2`, `fs3` | VersionMajor | P339 | pp. 36, 52, *Info système* | *Version WCM-FS*: software version of the unit, one code on its two parts |
| `fs1`, `fs2`, `fs3` | VersionMinor | P339 | pp. 36, 52, *Info système* | the same version, minor part |
| `fs1`, `fs2`, `fs3` | ErrorCode | P338 | pp. 36, 52–53, *Info système* | *Historique des défauts*: ten entries with origin, code, date and time |
| `fs1`, `fs2`, `fs3` | ErrorType | P338 | pp. 36, 52–53, *Info système* | the same entry |
| `fs1`, `fs2`, `fs3` | ErrorDevice | P338 | pp. 36, 52–53, *Info système* | origin of the entry (`WTC-G#1` in the example) |
| `fs1`, `fs2`, `fs3` | ErrorMinute | P338 | pp. 36, 52–53, *Info système* | time of the entry |
| `fs1`, `fs2`, `fs3` | ErrorHour | P338 | pp. 36, 52–53, *Info système* | time of the entry |
| `fs1`, `fs2`, `fs3` | ErrorDay | P338 | pp. 36, 52–53, *Info système* | date of the entry |
| `fs1`, `fs2`, `fs3` | ErrorMonth | P338 | pp. 36, 52–53, *Info système* | date of the entry |
| `fs1`, `fs2`, `fs3` | ErrorYear | P338 | pp. 36, 52–53, *Info système* | date of the entry |
| `em2`, `em3` | VersionMajor | P341 | pp. 36, 52, *Info système* of the room unit | *Version WCM-EM* (p. 99: *Version EM-Chauff.#X*): software version of the module |
| `em2`, `em3` | VersionMinor | P341 | pp. 36, 52, *Info système* of the room unit | the same version, minor part |

P331, P338 and P339 are values of the unit, not of a circuit: the unit for circuits 1 and 2
shows them once, so `fs2` takes the same number as `fs1` (unlike the circuit pairs).

### Boiler

| Circuits | Message | Field | Code | Manual (page, menu) | Fit with the definition |
|---|---|---|---|---|---|
| `bc1`, `bc2` | Operation | pumpspeed | i22 | p. 46, *Info* | *Puissance circulateur*, %: the pump speed, 50–51 % while firing (`boiler-firing-values.md`) |

`Operation` was coded on its fields in lot 1 (i11, i32); i22 completes it.

### Conflicts found in lot 2

1. **`ka/DHWLoadingPriority` and 571** (mismatch, stays open). The study pointed at 571 for
   it. 571 is *Variante ECS* (p. 94): where the hot-water tank sits (after the hydraulic
   separator, the plate exchanger or the buffer), factory *Casse-pression*; our message reads
   register 0x0023 with the values Priority / Sliding / Parallel. The service tool's form gives
   571 (*DHW variant*) to another register, 309 (`35 01`, `register-candidates.csv`). The
   direct-circuit menus (111–118, 311–413) have no hot-water priority. No number fits.
2. **Sensor letters of the plate exchanger.** The direct-circuit system info (412, p. 62)
   prints the primary side as B22 and the secondary as B24; the manager's system info (604,
   p. 109) prints primary B24 and secondary B22, as does the configuration view (513, p. 70:
   "sensors B22 and B24"). The definitions follow p. 109 (`DeCoupleTemp` B22,
   `PlateExchangerPrimaryTemp` B24); the code, 604, is the same either way.
3. **`em1/SupplyMinTemp` range.** The manual bounds 341 by 342 (screen 8.0–75.0 °C, p. 57);
   the definition carries the fixed range 8–82. The meaning and the factory value agree; the
   upper bound of the definition is the wider one. Not changed in this lot (a range is a
   definition matter, `settings-writes.md`).

### Still open after lot 2

State of 2026-11-27. The display pass of 2026-11-29 settled `SupplyHCSetTemp` of `fs1` and `fs2`,
`HeatDemandTemp` of the room units (no number), `FanOperation` and `ConfigStatus`: "Codes of the
display pass" and "Left open" below give the current state.

| Circuits | Message | Reason | Why |
|---|---|---|---|
| `fs1`, `fs2`, `fs3` | SupplyHCSetTemp | circuit-pair | *Temp. Consigne* of P526 (circuit 1) or P527 (circuit 2), p. 39: one number per heating circuit, settled with the 34 pairs at the display of the unit for circuits 1 and 2 |
| `fs1`, `fs2`, `fs3` | HeatDemandTemp | display | P337 *Temp Cons syst* (p. 36, "current system setpoint temperatures") or the *Temp Cons syst* of P526 / P527 (p. 39); neither is described further. Compare with the display |
| `em2`, `em3` | SupplyHCSetTemp | display | P526 / P527 *Temp. Consigne*, or the unnumbered *Temp. Consigne#X* of a module without a room unit (p. 99); not described |
| `em2`, `em3` | SupplyHCTemp | display | P523 *Départ#2* (p. 39; *Départ#X*, p. 99) is very likely the flow temperature of the module's circuit (sensor B6), but the manual does not say so |
| `bc1`, `bc2` | FanOperation | display | i23 *Vitesse du ventilateur*, 1/min x 10 (p. 46): one speed, where the message carries set speed, actual speed and PWM; the raw value (23 while firing) is on no stated scale. Compare i23 with the fields while a boiler fires |
| `ka` | ConfigStatus | display | candidate 513 *Conf WCM-KA* (p. 70), a view of the cascade configuration (separator or exchanger, hot water by the cascade or one boiler, buffer with one or two sensors, N1 as 4–20 mA or 2–10 V); the read value 76 is not compared with that view |
| `ka` | DHWLoadingPriority | mismatch | conflict 1 above |
| `fs1`, `fs2`, `fs3`, `em2`, `em3` | OperatingMode | display | added 2026-11-27 with the definition: candidate P111 *Mode Fct Chauf* (83277504 p. 32; the second circuit's heating function also shows 111, p. 98); the tie of register `12 01` to that setting rests on the value 11 ([operating-mode.md](operating-mode.md)). Compare at the display (item 12 of the owner's checklist) |

### No number in any menu (no longer open)

The study listed these as covered by a manual menu. The full menu tables of the three manuals
(83258404 pp. 37, 53, 65–67; 83277504 pp. 32, 36–39; 83251704 pp. 46–51) give them no number:

- `ka/ErrorStatus` (the pending fault, shown as *Défaut* on the standard info display, p. 33,
  without a number; 608 is the history) and `ka/DHWSetValue` (the hot-water setpoint in
  effect; the menus number only the settings 572 and 573).
- `em1/BoilerMCBoostTemp`: the direct circuit has no mixer and its menus no boost; the room
  unit's P424 / P464 (*Elév. Circ mélan*) belong to a mixer circuit (they are among the
  circuit pairs of `em2`, `em3`, `fs1`–`fs3`).
- `bc1/EventCounters`, `bc2/EventCounters`: hours and ignitions of the day, switch-ons, resets
  and shut-offs are not in the boiler's *Info* menu (i10–i46), which counts only starts (i42)
  and hours (i43).
- `fs1/RoomSetpointTemp`, `fs2/RoomSetpointTemp`, `fs3/RoomSetpointTemp` (the room setpoint
  in effect), `fs1/FloorDryingTemp`, `em2/FloorDryingTemp` (P442 shows the floor-drying day and
  its setpoint, not a measured temperature, p. 72), `fs1/RoomThermostatTemp`,
  `em2/RoomThermostatTemp` (P505 / P506 are switching differentials), `em2/MixerPump`,
  `em3/MixerPump` (the pump state appears only on the output test screen P403 and on the
  module's LEDs) and `em2/H1Status`, `em3/H1Status` (P401 sets the function of H1; its state is
  not shown).

## Codes of lot 3 (fault codes)

Prepared 2026-11-28 from the manuals, through the vendor's partner portal (read only), French
editions; no bus was read for it. Design: `docs/design-vendor-codes.md`, "Lot 3". Two code
lists in the metadata, `wtc-gb-faults` (scheme `wtc-gb`, whose spelling widens to the letters
W and F) and `wcm-faults` (new scheme `wcm`), and the fields that carry a fault number. Labels
are our own words, accepted by the owner on 2026-11-28 (`terms.md`, "Labels of the fault codes");
the lists carry `status = "accepted"`.

### Boiler codes, W / F 11–89 (`wtc-gb-faults`, scheme `wtc-gb`)

WTC-GB 210 … 300-A, 83251704 edition 1/2025-01: alarm (warning) codes pp. 84–85, fault codes
pp. 86–87. One number space: a number is a W, an F or both (the warning that locks the boiler
out as the fault of the same number after repeated occurrences). The earlier editions cited by
`bc-fault-counters.md` (83251702 1/2011-02, 83251704 1/2020-08) give the same numbers and
meanings, the 2011 edition without W48 and F49.

| Number | Codes | Page | Meaning (our words) |
|---|---|---|---|
| 11 | F11 | 86 | safety limiter above 105 °C |
| 12 | W12 | 84 | limiter, flow or return sensor above 95 °C |
| 14 | W14 | 84 | limiter temperature rising too fast |
| 15 | W15, F15 | 84, 86 | flow / return difference too large (F after 30 warnings) |
| 16 | W16 | 84 | flue gas temperature too high |
| 18 | W18, F18 | 84, 86 | limiter / flow difference too large (F after 30 warnings) |
| 21 | W21, F21 | 84, 86 | no flame at burner start (F after 5 starts) |
| 22 | W22 | 84 | flame lost in operation (F21 after a second failed start) |
| 23 | F23 | 86 | flame signal without a flame |
| 24 | W24 | 84 | input H2 closed, set as burner lockout |
| 30 | F30 | 86 | safety limiter sensor |
| 31 | F31 | 86 | flue gas sensor |
| 32 | F32 | 86 | air pressure switch not at rest |
| 33 | W33 | 84 | outside sensor |
| 34 | W34 | 84 | hot-water sensor |
| 35 | F35 | 86 | flow sensor |
| 36 | F36 | 86 | system water pressure too low |
| 37 | F37 | 86 | return sensor |
| 38 | F38 | 86 | flue gas pressure switch does not switch during the fan standstill check |
| 39 | W39 | 84 | hydraulic separator sensor |
| 41 | F41 | 86 | gas valve leaking |
| 43 | F43 | 86 | fan speed not reached |
| 44 | F44 | 87 | fan rest position faulty |
| 45 | F45 | 87 | air pressure switch does not switch on |
| 46 | F46 | 87 | pressure on the flue gas side too high |
| 47 | W47 | 84 | gas pressure too low |
| 48 | W48, F48 | 84, 87 | run time of the flue gas damper exceeded (F after 5 tries) |
| 49 | F49 | 87 | input H2 closed, set for a condensate lifting unit |
| 51 | F51 | 87 | boiler data error |
| 52 | F52 | 87 | burner data error |
| 53 | F53 | 87 | supply voltage out of tolerance |
| 54 | F54 | 87 | electronic fault |
| 55 | F55 | 87 | reset too often |
| 57 | W57, F57 | 84, 87 | communication between the automat and the boiler control panel |
| 80 | W80 | 85 | communication with the system manager |
| 81 | W81 | 85 | communication with the room unit |
| 82 | W82 | 85 | communication with module EM#2 |
| 83 | W83 | 85 | communication with module EM#3 |
| 84 | W84 | 85 | communication with module EM#4 |
| 85 | W85 | 85 | communication with module EM#5 |
| 86 | W86 | 85 | communication with module EM#6 |
| 87 | W87 | 85 | communication with module EM#7 |
| 88 | W88 | 85 | communication with module EM#8 |
| 89 | W89 | 85 | remote setpoint (input N1) failed |

44 numbers, 49 codes (24 W, 25 F; five numbers are both). Every number of the fault counters
(`bc-fault-counters.md`, 33 counters) is in the list; 54 and 80–89 have no counter.

### WCM device codes, 130–202 (`wcm-faults`, scheme `wcm`)

System manager WCM-KA 3.0, 83258404 1/2013-04, p. 119; room unit WCM-FS 2.0 and module
WCM-EM 2.1, 83277504 3/2012-10, pp. 106–108, which also names the device that raises each
code. Where both manuals list a number they agree in meaning; the sensor letter of a code
depends on the device (134 is B23 on the system manager, B3 on a hot-water module).

| Number | Code | Manual (page) | Raised by (83277504) | Meaning (our words) |
|---|---|---|---|---|
| 130 | 130 | 83277504 p. 106 | heating module | flow sensor (B6) |
| 131 | 131 | 83258404 p. 119 | — | plate exchanger primary sensor (B24) |
| 132 | 132 | both (p. 119, p. 106) | system manager / automat | hydraulic separator sensor (B22) |
| 133 | 133 | 83277504 p. 106 | heating module | outside sensor (B1) |
| 134 | 134 | both (p. 119, p. 106) | hot-water module | hot-water sensor (B23 on the manager, B3 on a module) |
| 135 | 135 | 83277504 p. 106 | hot-water module | hot-water circulation sensor |
| 136 | 136 | 83277504 p. 106 | heating module | external room sensor |
| 137 | 137 | 83277504 p. 106 | heating module | internal room sensor |
| 138 | 138 | 83258404 p. 119 | — | buffer sensor, top (B20) |
| 139 | 139 | 83258404 p. 119 | — | buffer sensor, bottom (B21) |
| 142 | 142 | 83277504 p. 106 | module / automat | PWM pump |
| 149 | 149 | 83258404 p. 119 (also p. 75) | — | safety switch of the condensate lifting unit at input H1 |
| 154 | 154 | both (p. 119, p. 106) | — | internal EEPROM fault |
| 180 | 180 | both (p. 119, p. 107) | room unit | no communication with the system manager |
| 181 … 188 | 181, 182, 183, 184, 185, 186, 187, 188 | both (p. 119, p. 107) | system manager | no communication with a room unit |
| 189 | 189 | both (p. 119, p. 107) | system manager | input N1 fault |
| 190 | 190 | both (p. 119, p. 107) | room unit | no communication with a heating module |
| 191 … 199 | 191, 192, 193, 194, 195, 196, 197, 198, 199 | 83258404 p. 119 (191 … 199); 83277504 p. 107 (191 … 198) | room unit | no communication with a boiler automat (WCM-CPU) |
| 200 | 200 | both (p. 119, p. 108) | — | bus address already taken |
| 201 | 201 | both (p. 119, p. 108) | — | device address inside the cascade system |
| 202 | 202 | both (p. 119, p. 108) | — | room unit address assigned to a hot-water loading circuit |

36 codes. The ranges 181 … 188 and 191 … 199 are printed as ranges, one meaning for the whole
range; which number stands for which unit or automat is not printed, so each number of a range
takes the range's label. The room-unit manual stops 191 … 198; the system manager's 199 is kept.

### The fields, and how a value is read

| Circuits | Message | Field | Lists | Why |
|---|---|---|---|---|
| `bc1`, `bc2` | FaultHistorySlot1, FaultHistorySlot2, FaultHistorySlot3, FaultHistorySlot4, FaultHistorySlot5, FaultHistorySlot6 | number | `wtc-gb-faults` | the boiler's own history: 7 bits of number, the letter in the field `kind` (`bc-fault-history.md`) |
| `em1` | ErrorCode | value | `wtc-gb-faults`, `wcm-faults` | the system manager's fault history (608): origin, code, date, time (83258404 p. 110; `em1-fault-log.md`) |
| `fs1`, `fs2`, `fs3` | ErrorCode | value | `wtc-gb-faults`, `wcm-faults` | the room unit's fault history (P338): the same entry, the manual's example a boiler code 15 with origin *WTC-G#1* (83277504 p. 53) |
| `ka` | ErrorStatus | value | `wtc-gb-faults`, `wcm-faults` | the pending fault; the vendor service tool's form captions register `01 00` of the system manager "fault code", 0 shown blank (`register-candidates.csv`, row 2); the manager's display shows the faults of the boilers as well as its own (83258404 pp. 31, 33) |

- **The two ranges are disjoint** (11–89, 130–202), so a fault-log code is looked up in both
  lists and lands in one at most; the origin field of the entry is not needed for that. The
  manuals support it: the room-unit history shows a boiler code with the boiler as origin
  (p. 53), the system-manager history a WCM code with the manager as origin (p. 110).
- **On the bus, through the vendor service tool** (`service-tool-ui-exploration.md`, "Second
  visit", 2026-11-20): the history of the system manager shows code 80 with origin *WTC 1* and
  *WTC 2*, and 181, 191, 192 with origin *KA*; the histories of the room units `35` and `f5`
  show 191 and 181. 80 is W80 (a boiler lost the system manager), 181 … 199 the manager's or a
  unit's lost partners: each code fits its origin. The tool read them with its own service
  (`09 02`), not with the reads of the definitions, so they are not fixtures.
- **Code 0** is the end of a fault in a history (83258404 p. 110, 83277504 p. 53) and "none
  pending" in `ErrorStatus`; it is in neither list. Through ebusd only 0 was read (entry 0 of
  `em1`, `fs1`, `fs3`; `ErrorStatus` of `ka`), so no fixture shows a coded value.
- **The letter.** The boiler history stores it (field `kind`); a WCM fault log stores the bare
  number (the tool shows 80, not W80), so a consumer shows both codes of a number that has two
  (W15 / F15) or the number with the label. Of the boiler-history values read, W12, F11
  (`bc1`) and F36 (`bc2`) match the letters the manual gives those numbers.

### Left open in lot 3

- **`ErrorDevice`**: no value list. The tool shows device 0 as *KA* in the window of `35` and
  as *WTC* in the window of `f5` for the same register value, and device 1 on `em1` beside its
  *WTC 1* / *WTC 2* rows; the text is not derived from the register alone. One fault on the bus,
  read through ebusd with the tool's text beside it, settles the pairing.
- **`ErrorType`** (3, 9, 10 read): no manual names it.
- **The status broadcast's phase byte** (fault number when the alarm bit is set, gateway
  manual 83272304 p. 45, `broadcast-kastatus.md`): the field keeps its phase value list; a code
  list beside a value list on one field is not in the format, and the tie of the gateway's
  register to the byte is inferred.
- **Fault counters** (`Code11` … `Code57`): their `group.n` is a number of `wtc-gb-faults`; no
  field carries a code (a counter is not a code). A consumer may join them.
- **WTC 15-A … 32-A**: not in `wtc-gb-faults` (below).

### WTC-A: codes that moved between automat generations

The WTC 15-A … 32-A (83053005 pp. 55–58) uses the same W / F 11–89 space with partly other
meanings (13, 38, 39, 42, 56, 61–67, section 4 of `docs/vendor-documentation.md`), and its
sensor codes moved between automat generations. The addenda 83172004 (WCM-CPU version 3.x,
edition 1/2006, p. 4; version 12.0, edition 1/2012, p. 4) give the old and the new table: up to
version 2.x, 30 boiler sensor, 31 flue gas sensor, 33 outside sensor, 34 hot-water sensor,
37 flow meter; from version 3.x, 31 boiler sensor, 32 flue gas sensor, 33 hot-water sensor,
34 outside sensor, 35 flow meter. So 33 and 34 are swapped against the WTC-GB, and 31 means
another sensor in each generation. A WTC-A boiler needs its own scheme and list, per automat
generation; `wtc-gb-faults` must not be shown for it.

## Codes of the display pass (2026-11-29)

Numbers read by the operator in the title line of the screens of the two room units (software
327.26), of the system manager and of one boiler, with the bus value of the same minute where
the screen shows a value: [on-site-displays-2026-11-29.md](on-site-displays-2026-11-29.md),
sections 1 to 4. The first codes of this record that come from a display and not from a
document. A number is given only where a screen showed it; a number that follows from the rule
below without having been seen stays open. (For 3.7.0 the owner relaxed this rule for the 13
codes of the next section, on which the service tool's form and the manual agree.)

**Rule read from the screens.** A room unit numbers the installer settings of its own circuit
P421–P430 and those of the second circuit of a unit for two circuits P461–P470 (seen: 421 on
both units, 422–425 and 430 on the unit for circuit 3, 464, 465 and 470 on the unit for circuits
1 and 2). The manual prints the same split (83277504, p. 37 *Réglage#X*, p. 38 *Réglage #2 (pour
WCM-FS#1+2)*). A module has no display and takes the number the room unit shows for its circuit
(conflict 5 above): `em2` those of circuit 2, `em3` those of the unit for circuit 3.

| Circuits | Message | Code | Screen (unit) | Compared with the bus |
|---|---|---|---|---|
| `fs1` | GradientCurve | P117 | 117 *Pente*, circuit 1 (unit for circuits 1 and 2) | — |
| `fs2`, `em2` | GradientCurve | P124 | 124 *Pente*, circuit 2 (same unit) | — |
| `fs1` | SummerWinterChangeOverTemp | P119 | 119 *Commut. Été/hiver*, circuit 1 | — |
| `fs2`, `em2` | SummerWinterChangeOverTemp | P125 | 125 *Commut. Été/hiver*, circuit 2 | — |
| `fs1` | HeatingCircuitType | P313 | 313 *Ty chauf* #1 | text *Radiateur60* |
| `fs2` | HeatingCircuitType | P314 | 314 *Ty chauf* #2 | text *Radiateur70* |
| `fs2` | ControlVariation | P316 | 316 *Ty régul* #2 | text *Extérieur* |
| `fs1` | SupplyMinTemp | P421 | 421 *min départ*, *Réglage #1* (unit for circuits 1 and 2) | — |
| `fs3`, `em3` | SupplyMinTemp | P421 | 421 *min départ* (unit for circuit 3) | — |
| `fs3`, `em3` | SupplyMaxTemp | P422 | 422 *Max départ* (unit for circuit 3) | — |
| `fs3` | DHWLoadingPriority | P423 | 423 *Service ECS* (unit for circuit 3) | text *Parall* |
| `fs3`, `em3` | BoilerMCBoostTemp | P424 | 424 *Elév. Circ mélan* (unit for circuit 3) | 2.0 K = `HeatDemandTemp` − `SupplyHCSetTemp` of `fs3` |
| `fs2`, `em2` | BoilerMCBoostTemp | P464 | 464 *Elév. Circ mélan*, *Réglage #2* | 2.0 K = the same difference on `fs2` |
| `em3` | MixerParameter | P425 | 425 *Param mélang.* (unit for circuit 3) | — |
| `em2` | MixerParameter | P465 | 465 *Param mélang.*, *Réglage #2* | — |
| `fs1` | SupplyHCSetTemp | P526 | 526 *Cons. circ.chauff#1*, line *Temp. Consigne* | 16.9 = `fs1/SupplyHCSetTemp` (and `HeatDemandTemp`: does not separate) |
| `fs2` | SupplyHCSetTemp | P527 | 527 *Cons. circ.chauff#2*, line *Temp. Consigne* | 17.0 = `fs2/SupplyHCSetTemp`; `HeatDemandTemp` read 19.0 |
| `ka` | HeatDemandTemp | P337 | 337 *Temp Cons syst* (both room units; also the third line of 526 / 527) | 46.0 against 45.9 and 45.7; the status broadcast carried 46 |
| `ka` | ConfigStatus | 513 | 513 *Conf WCM-KA* (system manager) | 76 before and after; the screen lists *Echan. à plaq* and *ECS KA* |

| Circuits | Message | Field | Code | Screen | Compared with the bus |
|---|---|---|---|---|---|
| `bc1`, `bc2` | FanOperation | fanspeedactual | i23 | i 23, menu *Info* of the boiler (code 11) | 138 with 23 and 210 with 35 on the bus: six times the actual speed, so the bus value is in 1/s; the set speed (34) and the PWM (47) do not fit 210 |

Confirmed without a new code: P331 (*Extérieur*: *Actuel*, *Pondéré*, *Mélangé* equal
`OutsideTemp`, `OutsideWeightedTemp`, `OutsideMixedTemp` to the tenth on both units), P522
(`fs1/RoomTemp`), P341 (372.03 = `em3` `VersionMajor` 372, `VersionMinor` 3).

Notes on these codes:

1. **The display and the manual differ for the second circuit at user level.** The manual
   (83277504, 3/2012-10, p. 32, *Réglage#2*) prints P123 *Pente* and P124 *Commut. Eté/hiver*;
   the unit (327.26) shows the slope as 124 and the changeover as 125. The codes follow the
   screen. So P124 is the changeover in the manual and the slope on this display: the `source`
   of the two codes says so, and a consumer that matches a number taken from the manual finds
   the neighbouring setting. Which software version moved the numbers is not known. Kept as
   published, by the owner's decision of 2026-11-29.
2. **P337 sits on `ka/HeatDemandTemp`**, beside its 602 of scheme `wcm-ka-3`: the room unit's
   *Temp Cons syst* is the system setpoint of the manager, not the unit's own
   `HeatDemandTemp` (16.9 and 19.0 at that time). First value with two codes. The three
   `HeatDemandTemp` of the room units therefore have no number (the candidate of lot 2 is
   settled against them) and leave the open list.
3. **i23 on both boilers** from the display of one; the two automats run the same software
   (1104). The scale rests on two exact pairs.
4. **513 is the screen of the value, not its decoding**: which bit of 76 is which option is not
   established (one configuration seen).
5. `em2` takes the circuit-2 numbers and `em3` those of the unit for circuit 3 by conflict 5;
   the screens show the room unit's copy of a setting (`fs2`, `fs3`), which may hold another
   value than the module's (`docs/discoveries.md`, 2026-11-17).

## Codes of the service tool form (2026-12-18)

**Decision.** The owner decided on 2026-12-18 (relayed from his main session: "Oui, dans la
3.7.0") to publish in 3.7.0 the vendor codes of room-unit settings that the vendor service tool's
form gives, without a screen reading, where the form's number and the manual 83277504 agree. It
changes the rule of the display pass above ("a number is given only where a screen showed it")
for these 13 codes, and only for them. Asked for by an installer who sets these units by their
numbers (`aghulas/weishaupt2mqtt#16`).

**The new source.** The number the tool's room-unit form prints beside a register:
`register-candidates.csv`, column `vendor_param`, rows of the device "room unit FS 2.0 with its
modules", the form `TfrmWCMFS20`. The tool gives that form to room-unit software of the families
27, 72 and 23 ([vendor-tool-against-new-data.md](vendor-tool-against-new-data.md), §3); the units
here report software 2726. The other room-unit form (`TfrmWCMFS1`, "room unit FS, earlier form" in
the CSV) numbers the same registers as the 1.x manual 83251205 (116 the slope, 118 the
changeover, 341–344 the flow limits) and is not used. The form has two rows for a register that
exists per circuit: the unit's own circuit, then the second circuit of a unit for circuits 1 and 2
(read at address `0x70`). A module takes the number of its circuit (conflict 5). No vendor
software was run for this section: the CSV is that of [vendor-software-analysis.md](vendor-software-analysis.md).

**Checks.** For each code: the form row is the `TfrmWCMFS20` one; the manual prints the same
number beside the same setting; its meaning, factory value and, where it prints one, range fit
the definition (as for lot 1). Where the display pass of 2026-11-29 saw a number of the same
kind, the form agrees with it (117, 119, 421, 422, 423, 424 on an own circuit; 464, 465 on the
second). Manual 83277504 read again on 2026-12-18, pp. 32, 37, 38, 55–60 and 97–98.

| Circuits | Message | Code | Form (register: own / second) | Manual 83277504 | Definition |
|---|---|---|---|---|---|
| `fs1` | SupplyMaxTemp | P422 | 40: 422 / 462 | p. 37 *Réglage#X*, *Max départ*, factory 75 °C; p. 58 range 8.0–82.0 °C | maximum flow temperature, 8–82 °C |
| `fs2`, `em2` | SupplyMaxTemp | P462 | 40: 422 / 462 | p. 38 *Réglage #2 (pour WCM-FS#1+2)*, *Max départ*, factory 75 °C; p. 58 the setting's screen shows 462, range 8.0–82.0 °C | the same, second circuit |
| `fs2`, `em2` | SupplyMinTemp | P461 | 299: 421 / 461 | p. 38 *min départ*, factory 8 °C; p. 57 the setting's screen shows 461, from 8.0 °C up to the maximum flow temperature (75.0 there) | minimum flow temperature, 8–82 °C |
| `fs1` | BoilerMCBoostTemp | P424 | 273: 424 / 464 | p. 37 *Elév. Circ mélan*, factory 2 K; p. 60 range 0.0–20.0 K | boiler boost above the mixer circuit, 0–20 K |
| `fs3`, `em3` | GradientCurve | P117 | 270: 117 / 123 | p. 32 *Réglage#1*, *Pente*, factory 10.0; p. 56 range 2.5–40 | slope of the heating curve, 2.5–40 |
| `fs3`, `em3` | SummerWinterChangeOverTemp | P119 | 278: 119 / 124 | p. 32 *Réglage#1*, *Commut. Eté/hiver*, factory 20.0 °C; no range printed | changeover outside temperature, 8–30 °C (the form's range) |
| `fs1`, `fs3`, `em3` | OperatingMode | P111 | 274: 111 (131 is the hot-water mode; no second-circuit row) | p. 32 *Réglage#1*, *Mode Fct Chauf*; p. 98 a module's *Fct Chauffage#2* shows 111 | operating mode, register 274 (`12 01`) |

The form ties register 274 to 111: the tie that [operating-mode.md](operating-mode.md) inferred from
the value 11 now has the tool beside it; the meaning of each value still rests on that record.

Notes:

1. The form's second-circuit numbers at user level are those of the manual (123 the slope, 124
   the changeover), not those of the display (124, 125: note 1 of the display pass). The form is
   therefore not a screen: the user-level codes of the second circuit keep the display's
   numbers, and none of the 13 codes is a second-circuit user-level one. At installer level the
   form, the manual and the screens agree (464 and 465 seen; 461 and 462 here).
2. 13 codes: 3 + 2 + 1 + 2 + 2 + 3 circuit messages (the request counted 12). All 13 passed the
   checks; none was dropped.

**Left open by the decision** (a screen reading on site with the owner): `fs1` and `fs2`
`DHWLoadingPriority` (register 35: the form gives 423 / 463, and 423 was seen on the unit for
circuit 3; 343 / 363 are numbers of the earlier form), `fs3/HeatingCircuitType`, `OperatingMode`
of `fs2` and `em2` (no second-circuit number for register 274 in the form, no mode in
*Réglage#2* on p. 32), and `ka/DHWLoadingPriority` (mismatch, conflict 1 of lot 2).
`fs3/SupplyHCSetTemp` and the flow values of `em2` and `em3` are unchanged.

## Left open

`open.vendor_codes` of the metadata lists the messages a manual menu covers but whose code is
not established. No code may sit on them (the check fails). After the display pass of
2026-11-29: **24 messages** (53 before it); after the service tool form (3.7.0): **11**.

- **Settings of a circuit whose screen was not opened (4 messages, reason `display`).**
  `fs1/DHWLoadingPriority`, `fs2/DHWLoadingPriority` (P423, P463 expected; the form agrees, kept
  for a screen by the owner's decision of 2026-12-18), `fs3/HeatingCircuitType`,
  `fs3/SupplyHCSetTemp` (P313, P526 expected; *Mise en service* and 526 were not opened on the
  unit for circuit 3).
- **Other display candidates (6 messages, reason `display`).** `em2/SupplyHCSetTemp`,
  `em3/SupplyHCSetTemp` (the module's copy of the flow setpoint was not compared with 526 /
  527), `em2/SupplyHCTemp`, `em3/SupplyHCTemp` (523 *Départ#2* read 26.3 between two bus reads
  of `em2`, 26.7 and 26.2, five minutes apart: bracketed, not matched; not read for circuit 3),
  and `OperatingMode` of `fs2` and `em2` (candidate P111; the form gives no second-circuit
  number for register 274).
- **Mismatch (1).** `ka/DHWLoadingPriority`, conflict 1 of lot 2.
- Not open, no vendor code (27): status broadcasts, the standard heat demand `05 07`, the
  boiler status telegrams of the manager, the mode bit fields, the fault-log pointers and the
  clock registers of `em1`: `bc1/PowerDemand`, `bc1/FaultHistoryPointer`, `ka/Boiler1Status`, `ka/Boiler1Power`, `ka/Boiler2Status`, `ka/Boiler2Power`, `bc2/PowerDemand`, `bc2/FaultHistoryPointer`, `fs1/PowerDemand`, `fs1/ErrorId`, `em1/HcMode`, `em1/SystemWeekday`, `em1/SystemDay`, `em1/SystemMonth`, `em1/SystemYear`, `em1/SystemHour`, `em1/SystemMinute`, `em1/SystemSecond`, `em1/ErrorId`, `em2/HcMode`, `em3/HcMode`, `fs2/PowerDemand`, `fs2/ErrorId`, `fs3/PowerDemand`, `fs3/ErrorId`, `broadcast/KaStatus`, `broadcast/Datetime`. Program slots, fault counters and fault history
  are outside lots 1 and 2 (fault numbers are another numbering; lot 3 gives the fault
  numbers their code lists, not vendor codes). Lot 2 adds 16 messages
  with no number in any menu ("No number in any menu" above) and the display pass the three
  `HeatDemandTemp` of the room units (note 2 of "Codes of the display pass"), 46 in all.

## Left out

Numberings known only from a third party are not published (owner's decision 6): the
WcmToMqtt gateway names room-unit registers 5, 4 and 2586 `413`, `416` and `412` (the
room-unit manual numbers register 5 P112); the WTC 25-A numbers our P44 / P45 P42 / P43. They
are recorded in `second-installation-ebus2mqtt.md`, not here.

## Equipment and date

Two WTC-GB boilers in cascade (automat software 1104), a system manager WCM-KA 3.0, two heating
modules WCM-EM 2.1 and two room units WCM-FS 2.0 (one of them for circuits 1 and 2, so three
room-unit addresses). The codes come from documents and the service tool's form, not from a
bus read; the bus reads that established each message are in the records of the last column.
Manual pages read 2026-11-27; for lot 3, 83251704 pp. 83–87, 83258404 pp. 31, 33, 110, 119,
83277504 pp. 53, 106–108 and the addenda 83172004 (1/2006 and 1/2012, pp. 3–4), read
2026-11-28. Display pass: 2026-11-29, equipment and versions in
`on-site-displays-2026-11-29.md`; 83277504 pp. 32 and 36–39 read again the same day. Service tool
form: the CSV of the vendor software analysis, 83277504 pp. 32, 37, 38, 55–60, 97–98 read again 2026-12-18.

## Not verified

- Service tool form (3.7.0): the 13 codes were not seen on a screen. They rest on the form and
  the manual agreeing; the display showed that a form number can differ from the screen for the
  second circuit at user level (note 1 of that section), which none of the 13 is.

- Lot 3: no coded fault value was read through ebusd; the codes 80, 181, 191 and 192 were seen
  only through the vendor tool. Which `ErrorDevice` value means which device is not known.

- Display pass: the numbers of the 14 settings whose screen was not opened (P461–P463 among
  them, inferred), the flow values of the modules against 523 and 526 / 527, and P111 against
  `OperatingMode` ("Left open"). One installation and one software version of each device
  (room units 327.26); the user-level numbers of the second circuit differ from the manual
  there. i23 was read on one boiler, two exact pairs.
- Lot 2 reads the manuals only: no display was looked at and no bus was read for it. The fit
  of each code rests on the meaning, range and factory value printed in the manual against
  the definition and its record.
- The codes on the boilers are those of the WTC-GB manual 83251704. Another boiler series that
  answers the same reads may number them differently (scheme `wtc-gb` only).
- Only the French editions were read for this record; the English editions were not compared
  parameter by parameter.
