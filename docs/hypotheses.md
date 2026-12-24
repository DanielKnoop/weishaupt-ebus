# Hypotheses for contributors to check

The vendor's service tool (its code and forms), the simulator that replays a recorded bus to it,
and the vendor's memory maps tell what the tool asks for and how it decodes the answer. They do
not tell what a device answers, nor whether the tool's form means what it says on another
installation. Such a message is published as a **hypothesis**, for the owners whose
installations can settle it: they read it, compare it with their panel, and report.

A hypothesis is on `weishaupt` and in its releases `weishaupt-<x.y.z>`, at the ebusd user level
`NOT_YET_CONFIRMED` on every line of its message (AGENTS.md rule 3, the one exception to "no
evidence, no definition"): ebusd hides it from every client not granted that level (`find`,
`read`, MQTT, Home Assistant discovery), so an installation sees nothing of it unless its owner
asks for it. The name is upstream's: the Vaillant files hide their unconfirmed definitions the
same way.

**Transition.** Until the access levels, hypotheses lived on a test channel only: the branch
`weishaupt-test` of the fork and its pre-releases `weishaupt-<x.y.z>-test.<n>` (batch 1, h001 to
h005, prepared on `weishaupt-test`; no test pre-release was published). The transition release
is the first stable release with the levels (4.0.0, 2026-12-21): it carries batch 1 at the level,
and the branch retired with it (deleted the same day; it was never pushed). The checks still take
an unleveled hypothesis on a branch `*-test` (`DEFS_CHANNEL=test`), a path no branch uses now.

## What may enter

A hypothesis is a message that

- is **read only**: a read the bus answers (no write line in the CSV, no write conditions in the
  sidecar, not a passive message), so that reading it on any installation is as safe as the
  stable definitions (AGENTS.md rule 7);
- reads **one register** with `50 22` (the service `09 02` answers the same, evidence
  `ebusd-test-session-2026-12-18`), or from 4.0.0 **one range of a boiler automat's memory**
  with `50 00` in one telegram (record key `memory`: area, first address, length, and a bit mask
  when the claim is about bits of one byte; the checks compare the bytes the message's ID asks
  for with the range), or from 4.1.0 **several registers in one grouped `50 22` read** (record
  key `registers`, in request order, the first being `register`; the check recomputes the check
  byte, a CRC-8 with polynomial 0x5C over the addresses, and compares the registers);
  From 4.4.0 also **one range of the solar controller WRSol's RAM** with `09 00`
  (record key `memory`, area `ram`);
- needs **no prior write**: never the history selector 2970 nor the entries 2971–2979 it
  selects (room unit, system manager, WRSol), nor the WRSol's daily and monthly yields 1620 and
  1640, which the tool reads only after writing a selector (`scripts/hypotheses.py`,
  `NEEDS_WRITE`);
- names its **source**: the vendor tool's code or forms (`vendor-tool`), the tool on the
  simulated bus (`simulator`), or the vendor's memory map (`vendor-memory-map`; it also
  covers the vendor's register lists, such as the one of the WCM-COM gateway in
  `evidence/wcm-com.md`, ruled a vendor source on 2026-12-22). A bus read
  of this project (`bus-read`), a manual page (`manual`) or an installation report (`report`)
  supports a hypothesis but is not enough on its own;
- is **not established otherwise**: a message an evidence record already establishes goes to
  `weishaupt` directly, without a level;
- **decodes**: the record cites an answer of a device or of the simulator to that request (a
  bus read of this project, the simulator's log), so that a hypothesis that cannot decode does
  not ship hidden. The check asks for a source of kind `bus-read` or `simulator`, or for a
  `report` whose owner gives the bytes their device answered to that very request (source key
  `answer`; owner, 2026-12-24): a hypothesis on a device this project does not have.

  **Exception, memory items of an automat no one has read** (owner, 2026-12-20, "B, en
  expérimental"): a memory record (`50 00`) may stand without an answer when the automat file it
  belongs to already has an established, public `50 00` read. The record then carries
  `unread = { established, evidence, note }`: the name of that read in the same circuit, the
  evidence record its entry cites, and a note saying that no answer is on record. The check
  verifies all three: the read exists on every circuit of the record, reads memory, carries no
  level and no write line, is no hypothesis, and its entry cites that evidence. It also refuses
  `unread` on a register record, and on a record that cites an answer. This shows the automat
  answers the service, not that the byte means what the tool says: the release notes say these
  have no recorded bytes and ask for reports. First use: batch 4, the automats 03.xx and 12.xx
  (`ga315`, `ga12`); the automat 04.xx and the controller at `f6` have no definition file and
  stay out.

  **Exception, a grouped register read whose registers are proven one by one** (owner,
  2026-12-22, option a): a record with `registers` may stand without an answer when each of its
  registers is read on its own by a proven message of the same circuit. The record then carries
  `unread = { established = [<messages>], evidence, note }`: the single-register `50 22` reads
  (public, or alternate paths at `service`), the evidence record their entries cite, and a note
  saying that no answer to the grouped form is on record. The check verifies that each named
  read exists, reads one register with `50 22`, has no write line and no level other than
  `service`, is no hypothesis, that its entry cites that evidence, and that together they cover
  exactly the record's registers. The meaning of every value is then established; what is
  assumed is only that the device answers the grouped form, so such a record needs **no primary
  source** (it names its vendor source where one exists). First use: batch 7.

**A field of an established register.** A level covers a message, not a field, and ebusd
refuses a second message on the same source, target and ID ("duplicate ID", the whole
configuration then fails to load; the plain load of `scripts/check.sh` step 5 catches it). A
hypothesis about a byte of a register that an established message already reads (`50 22`) uses
the service read `09 02 03 <lo> <hi> 02` of the same register instead, which the WCM devices
answer like `50 22` (evidence `ebusd-test-session-2026-12-18`) under another ID: the established
message stays unchanged and public, the twin carries the level. Only for the registers of the
system manager, the modules and the room units, where that equivalence is established; not for
the boilers' memory (`50 00`).

Memory bytes of the boiler automats (`50 00`, RAM, EEPROM, XRAM) enter from 4.0.0 with the record
key `memory`, on the same conditions; a byte of a block an established message already reads
stays out (a level covers a message, and there is no twin form for memory).

## Where things live

| What | Where |
|---|---|
| The records | `hypotheses/records.toml` of this repository |
| The definitions | branch `weishaupt` of the configuration fork |
| Templates | `src/wolf/hypotheses_inc.tsp` |
| Messages | in the circuit file of their address, in a block at the start of the namespace (a second file at one address would break the scan selection), each with `@auth("NOT_YET_CONFIRMED")`; the remote controls WCM-FB (batch 5) add a condition: their hypotheses `Fb<name>` follow in the room-unit files `35.w.fs1` / `75.w.fs2`, each with `@condition(Id.Id.hw, "0")` (available only where the scan answer gives hardware `0000`, so an FS 2.0 room unit, `ff ff`, does not list them; up to 4.0.0-rc.3 a file of their own keyed `HW0000`), read with the service `09 02` (another ID than the public `50 22` read of the same register) |
| Sidecar entries | `metadata/weishaupt.toml`, block "hypotheses, level NOT_YET_CONFIRMED", each with `status = "hypothesis"` and `hypothesis = "<id>"` |

Every hypothesis message carries a comment that ends with "hypothesis, not established", so
that a user of plain ebusd who grants the level sees it too; its value labels are `provisional`.

## The record

One `[[hypothesis]]` per hypothesis in `hypotheses/records.toml`:

| Key | Content |
|---|---|
| `id` | `h` and three digits, never reused |
| `status` | `open` (published at the level `NOT_YET_CONFIRMED`), `confirmed` (promoted), `refuted` (dropped) |
| `batch` | the batch that introduced it |
| `circuits`, `message` | the ebusd message on `weishaupt` |
| `register` | the register it reads |
| `claim` | what is assumed, in one sentence |
| `sources` | `[{kind, ref, note}]` (and `answer`, the bytes, on a `report`): `kind` one of the sources above, `ref` a file of this repository, `note` what it says; at least one of `vendor-tool`, `simulator`, `vendor-memory-map` |
| `expect` | `range = [min, max]` with `unit`, or `values = {raw = meaning}`; `read_here`: what this project's installation answered, if it was read |
| `compare` | `what`: the value on the panel to compare with; `level`, `menu`, `code` (the parameter number of the manual or the tool's form) where known |
| `targets` | `devices` (equipment, never a site), `software` (`["any"]` when not known), `note`: which installation settles it |
| `outcome` | on a confirmed or refuted hypothesis: `date`, `evidence` (the record under `evidence/`), `by` (`owner`, or the contributor's public GitHub account), `summary` |

A release publishes, on the message, `status: "hypothesis"` and `hypothesis` with `id`,
`claim`, `register`, `expect`, `compare`, `targets` and the sources' kinds and notes
([companion-contract.md](companion-contract.md), "Hypotheses").

## The checks

- `scripts/hypotheses.py check` checks the records (keys, status, sources that exist here, a
  primary source, outcome of a closed record). Step 7 of `scripts/check.sh` runs it.
- `scripts/metadata.py` takes an entry with `status = "hypothesis"` only when its record is
  `open`, names the same message, circuits and register, and the message is read only and needs
  no prior write; every `open` record must be on an entry (on a branch that carries at least one
  hypothesis), a closed one on none. Only a
  hypothesis entry may have no evidence record (batch 1 cites the bus read of 2026-12-18 on
  each).
- Levels: every line of a hypothesis message carries `NOT_YET_CONFIRMED`, and a line with that
  level belongs to a hypothesis; `install` sits only on the write line of a setting of risk class
  `regulation`. (`DEFS_CHANNEL=test`, which took a hypothesis without the level for the
  transition, went with the test channel.)
- Step 5 loads every set of files a scan loads together without `--checkconfig`
  (`scripts/fixtures.py load`): a twin on the ID of an established message fails there.
- A hypothesis has no fixture: `scripts/fixtures.py` refuses a reading of a hypothesis message.
  A reading is an established value; it comes with the promotion.
- The test bench (`BENCH=1`) runs the profiles on the release with its hypotheses at the level.

## Releases

A stable release carries the open hypotheses at the level; its notes list them with what to
compare, and how to grant the level. The test pre-releases below ended with the transition release
(4.0.0); none was published. The rest of this section describes them as they were.

A test release is a **GitHub pre-release** of the fork named `weishaupt-<x.y.z>-test.<n>`, where
`<x.y.z>` is the stable version that follows the one it builds on (on 3.9.0:
`weishaupt-3.10.0-test.1`, then `-test.2` …), so that it sorts after the stable it builds on and
before the next one; never marked Latest. `scripts/release.sh 3.10.0-test.1` with
`INTEGRATION=weishaupt-test` builds
it; it refuses a test version from another branch and a stable version from `weishaupt-test`. The
assets have the usual names with that version; its metadata has `definitions.channel = "test"`.
Publishing stays with the owner (rule 8), as for any release: `gh release create … --prerelease
--latest=false`. The release notes list the open hypotheses with what to compare.

## Reading a hypothesis on an installation

An owner of plain ebusd adds `NOT_YET_CONFIRMED` to the levels of the client that reads
(`--accesslevel=install;NOT_YET_CONFIRMED`, or `NOT_YET_CONFIRMED` alone), reads the message,
and compares it with the panel.

The add-on Weishaupt2MQTT (from the release that knows the levels) grants it with an option for
experimental reads, which replaces the channel option (`definitions_channel`, `stable` by
default; with `test` it ran ebusd on the test archive, until the transition release). Its
installation report then adds a section `hypotheses`: for each hypothesis message on a device
the installation has, the request, the raw answer and the decoded value, read through the
definition (no `--enablehex`), read only, labelled as unverified. The contributor adds the panel
value named by `compare` and posts the report (installation-report issue form of this
repository). The bridge does not poll or publish hypothesis messages in normal operation.

## Promotion and refutation

**Confirmed** (the panel shows the value the hypothesis predicts, on at least one installation,
or two values for a value list or a scale where one is ambiguous):

1. an evidence record under `evidence/` quotes the report or the reading: request, answer,
   panel value, equipment, date; an outside contributor is credited by public account where the
   record says who reported (rule 4);
2. on `weishaupt`: the message loses `@auth("NOT_YET_CONFIRMED")`, the template moves to
   `wtc_inc.tsp` (or the circuit file), the message to the circuit's ordinary section with its
   comment without the hypothesis part, the sidecar entry without `status` and `hypothesis` and
   with the record, value labels no longer provisional once the owner accepts them, a fixture of
   the reading in `evidence/fixtures.toml`; one commit, as any definition. A `09 02` twin is
   removed instead, and the established message gets the field;
3. the record gets `status = "confirmed"` and its `outcome`.

**Coding from the vendor's tool** (owner, 2026-12-23). For a **setting**, a panel reading is not
needed to confirm the coding (scale, sign, unit, value list) when the vendor's tool, run on the
simulator, showed the predicted value for known bytes and sent the predicted bytes for a chosen value.
The record quotes both. Limits: this never confirms the state of a real valve, pump or input, nor that a
device takes a write, nor an address: the device itself must have answered the register at the address of
the message.

**Scale from a counter of the same device** (owner, 2026-12-24, h442). Without a panel reading, the
scale of a power is confirmed when the power, added up over time, gives the increase of the device's own
energy counters in at least two periods, and the other candidate scales are far off. The record gives the
method, the figures and what stays unexplained.

**Refuted** (the panel shows another value, or the device answers in a way the claim excludes):
the record gets `status = "refuted"` and an `outcome` that names the evidence record of the
reading; the message, its entry, template and translations leave `weishaupt` in the next
release. A corrected guess is a new hypothesis with a new id.

**Neither** (no installation answers after a few test releases): the hypothesis stays open; the
owner may drop it as refuted with the reason "no installation answers".

## Alternate paths (level `service`, from 4.1.0)

A value that a public message reads can sometimes be read by another request as well: the oil
automat's counters, which `OperatingStatistics1` and `2` read from EEPROM, are also registers
the panel's info values show (owner's decision, 2026-12-22: keep both paths). One value has one
public definition; a second path, once proven, enters as an **alternate path** at the ebusd
user level `service` on every line, so that no client sees it unless granted that level. The
name is upstream's (the Vaillant files put their service-technician reads and writes at
`service`); here it means only this: a proven second path to a public value.

An alternate path

- is **proven**: an evidence record shows each of its values against the panel or the public
  message, and the fixtures carry those readings (no hypothesis is an alternate path: a
  hypothesis stays at `NOT_YET_CONFIRMED`);
- is **read only**: no write line, no write conditions, not passive;
- names its **twin** in its sidecar entry, `alternate = { circuit, message, field, part }`: the
  public message and the field it duplicates, and what it reads of it (`whole`;
  `remainder` and `thousands` for a counter the device keeps in two registers, the remainder
  below 1000 and the thousands; `tens` for the value in coarser steps). The twin is an
  established message without a level, with evidence, that ebusd reads or receives (a passive
  broadcast: then the alternate path is the one path a client can poll for the value). Its
  comment names the twin too. `circuit` is optional: without it the twin is in the alternate's
  own circuit, with it in the circuit named (from 4.1.0, owner's decision of 2026-12-22: the
  system manager's programs at `15`, twins in `em1` at `50`). `message` may be a template on
  the groups of the entry's pattern (`DHWProgram{day}{slot}`), as `part_of` is. `field` may be
  left out for `part = "whole"`: the alternate then reads the whole twin, field by field, and its
  fields (names and types) are the twin's.

ebusd decodes each register as a message of its own and cannot add two of them: a counter in
two registers is two messages, the thousands scaled by 1000 so that the counter is their sum.

The checks (`scripts/hypotheses.py`, `alternate_problems`) refuse the level `service` on a
message without `alternate`, an `alternate` without the level on every line, a write line, a
passive message, a hypothesis, and a twin that is missing, leveled, neither read nor passive (a
written line only), a hypothesis, another alternate, without evidence, or without the field
(without `field`: other fields than the alternate's). The metadata file publishes these messages
under the top-level key `alternates`, never under `messages`
([companion-contract.md](companion-contract.md), "Access levels").

A client that wants them adds `service` to its levels (`--accesslevel=install;service`).
Weishaupt2MQTT 0.7.1 does not grant it.

First use (4.1.0): the seven counter registers of the oil automat (`ob/BurnerStartsRemainder`,
`BurnerStartsThousands`, `BurnerHoursRemainder`, `BurnerHoursThousands`,
`OilConsumptionThousands`, `OilConsumptionRemainder`, `BurnerServiceHours`), evidence
`wtc-ob-18b-owner-reads`. The read of both registers of a pair in one telegram was a
hypothesis there (batch 7 below) and is an alternate path since 2026-12-23
(`ob/BurnerStartsPair`, `BurnerHoursPair`, `OilConsumptionPair`): `part = "whole"` with the
twin's `field`, the value being the sum of the two fields of the pair.

Second use (4.1.0, owner's go of 2026-12-22): `ob/OperatingPhaseRegister` (register `0x0175`,
twin `Status` field `operatingphase`) and `ob/FlameSignal` (register `0x0051`, twin `Status`
field `flame`), whose twin is the broadcast ebusd receives and cannot poll, and where a system
manager answers the scan `ka/Status` takes that telegram and `ob/Status` stays empty;
`ob/SupplyTempRegister` (register `0x0c1d`, twin `SupplyTemp`), all three with evidence
`wtc-ob-18b-owner-reads`; `bc1/BurnerHoursRegister` and `bc2/BurnerHoursRegister` (register
`0x022a`, twin `Counters` field `burnerhours`), evidence `register-survey-findings` and
`automat-statistics-inventory`.

Third use (4.1.0, owner's decision of 2026-12-22, which also relaxed the rule to a twin in
another circuit): the hot-water and circulation programs read at the system manager `15`,
`ka/DHWProgramMon1` … `ka/CircProgramSun3`, 42 read-only slots, twins `em1/DHWProgram…` and
`em1/CircProgram…` (the same device's circuit at `50`, read and written there), the same bytes on
42 of 42 slots, evidence `modules-programs`.

## Batch 8 (2026-12-23)

Three output states of the heating modules, asked by the vendor tool's process values window and
answered in the register survey of 2026-11-19 (all 0, burners off):

| Id | Message | Register | Read here | To compare |
|---|---|---|---|---|
| h439 | `em2`, `em3` `MixerPumpPWM` | 645 | 0 % | speed of the mixer-circuit pump, against `PumpSpeedMin` / `PumpSpeedMax` |
| h440 | `em2`, `em3` `ChargingPump` | 83 | 0 | the hot-water charging pump running |
| h441 | `em2`, `em3` `CirculationPump` | 100 | 0 | the circulation pump running |

Left out: register 14 at the room units (`35`, `75`, `f5`), captioned as the hot-water temperature. The
units answer `00 00` = 0.0 °C, neither the tank's temperature nor the "no sensor" value -100.0, so a
message there would show a false temperature. Register 645 at the room units: they answer 0 and drive
no pump; the module holds it.

## Batch 7 (2026-12-22; confirmed 2026-12-23)

**Outcome.** The owner of a WTC-OB 18-B (software 05.10) sent the three grouped requests: each
answered the bytes of the two single reads made just before it
([record](../evidence/wtc-ob-18b-owner-reads.md)). h436 to h438 are confirmed and the messages are
alternate paths at the level `service`. What follows is the batch as it was written.

The oil automat's counter pairs in one telegram (owner's ruling, 2026-12-22, option a), under the
exception for grouped register reads above, leaning on the seven proven single reads:

| Id | Message | Registers | Request | To compare |
|---|---|---|---|---|
| h436 | `ob/BurnerStartsPair` | 3196, 3197 | `50 22 05 0c 7c 0c 7d 0c` | i41 and i40; `OperatingStatistics2` burner starts |
| h437 | `ob/BurnerHoursPair` | 3198, 3199 | `50 22 05 a4 7e 0c 7f 0c` | i43 and i42; `OperatingStatistics1` burner hours |
| h438 | `ob/OilConsumptionPair` | 3792, 3793 | `50 22 05 82 d0 0e d1 0e` | i46 and i47; `OperatingStatistics1` oil consumption |

Fields in request order: remainder then thousands for starts and hours, thousands then remainder
for oil; the thousands scaled by 1000, the counter is the sum. Starts and hours have no vendor
source (the vendor tool's oil form reads the EEPROM counters); the oil pair cites the WCM-COM list
(litres = 3793 + 3792 × 1000).

**Form.** The grouped `50 22` read: the oil automat answers `50 22` (every register message of
its file, this check byte and these register numbers), and the grouped form is the same service
with a list of addresses, which the WCM modules and room units answered in the register survey
(`evidence/register-survey/README.md`). On the room units the running configuration reads three
or four slot registers per grouped telegram, each answer the bytes of the single read of the same
register ([room-units-programs.md](../evidence/room-units-programs.md), item 5 of "How it was
established"): support for the grouped form on WCM devices, not on a boiler automat. The service read `09 02` of four bytes
(`09 02 03 <lo> <hi> 04`) was answered by the WCM devices only; no boiler automat has ever
answered `09 02`, so it is the less likely form. **Untested**, and not defined: the `09 02` form.
A raw read of the grouped request on a WTC-OB settles a record: four bytes equal to the two single
reads confirm it; no answer or an error refutes the form, not the registers.

## Batch 1 (2026-12-19)

Registers the vendor tool asks for on the system manager, the modules and the room units
(simulator record of 2026-12-18), read through ebusd on 2026-12-18 without a meaning established
(evidence `ebusd-test-session-2026-12-18`, "Not proposed"):

| Id | Message | Register | Read here | To compare |
|---|---|---|---|---|
| h001 | `ka/OperatingMode` | 274 | 11 | confirmed 2026-12-23: operating mode of the system manager, 11 shown "Automatic" by the vendor's service tool on the device |
| h002 | `em2`, `em3` `RoomThermostatFunction` | 2588 | 1.0 | closed 2026-12-23: tenths of a kelvin, 1.0 is 1 K, 0 day off, -1.0 off |
| h003 | `fs1`–`fs3` `InputH1Function` | 2651 | 0 (on 75) | confirmed 2026-12-23: function of input H1, P401 |
| h004 | `fs1`–`fs3` `WTCDelay` | 1556 | 0 s (on 75) | confirmed 2026-12-23: delay WTC, P430 / P470, seconds |
| h005 | `fs1`–`fs3` `ScreedDryingFunction` | 282 | 0 (on 75) | confirmed 2026-12-23: screed drying function, P441 / P481 |

Left out of batch 1: the registers of the branches `tool-reads` and `fs-296-306`
(385, 5106, 65011, 64932, 65009, 65007, 64962, 65005, 297, 298, 306, 857, 1710, 16, 296), stable
messages since 3.9.0; 2418 (switch-on advance, unit unknown, close to
`SwitchOnRuntime`), 65019 ("voltage", no panel value to compare), 2585 (no form text), the
output and input states (one moment, no panel), the "no value" registers of the room units, and
the boilers' memory bytes.

## Batch 6 (2026-12-22)

h420 to h435 and the extension of h021, h022, h023 and h025: registers of the WCM-COM list and the
vendor tool's forms that the register survey of 2026-11-19 answered (`evidence/register-survey/`).
The survey asked the boilers one register at a time (the message's own request) and the room
units and modules four registers at a time; a record says which. The list is in `docs/plan.md`.
