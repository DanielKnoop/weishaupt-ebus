# Metadata of a definitions release

For developers of a user interface built on the definitions (the Home Assistant integration
`aghulas/ha-weishaupt` is the first). A release of the definitions carries, beside the CSV
archives:

| Asset | Content |
|---|---|
| `weishaupt-metadata-<version>.json` | this document |
| `weishaupt-fixtures-<version>.json` | telegrams from the evidence records and the values ebusd decodes them to, as test data (last section) |
| `sha256sums-<version>.txt` | checksums of the archives and of the two files |

The CSV says how to read and decode a message. The metadata says what the CSV cannot: which
device a message belongs to, where it sits in a menu, a short label in English and French
(and German and Dutch from 3.0.1), a label for each entry of a value list, what kind of value it is, how the vendor tool polls it, under which conditions a setting
may be written, the number a vendor manual prints for it (vendor code, from 1.4.0), and what a
fault number a field reads means (code lists, from 1.6.0). Everything the CSV says is copied into the JSON, so that a consumer needs no
CSV parser; nothing is retyped by hand.

## Where it comes from

- **Source**: `metadata/weishaupt.toml` on the `weishaupt` branch of the configuration fork.
  The same commit pins definitions, translations and metadata. No upstream pull request carries it.
- **Generator**: `scripts/metadata.py build`, run by `scripts/release.sh` on the CSV the
  check has just compiled, English and every release language.
- **Schemas**: formal JSON Schemas (Draft 2020-12) live under `schemas/metadata.schema.json`
  (schema 1) and `schemas/fixtures.schema.json` (schema 2) in this repository, validated by
  `scripts/validate-schema.py` during `scripts/release.sh`.
- **Check**: `scripts/metadata.py check`, step 7 of `scripts/check.sh`. It fails when a
  message of the lot files has no entry or two, when an entry names a message that does not
  exist or a pattern does not match the stated number of messages, when a field of a
  multi-field message has no metadata, when a written setting has no write conditions or its
  evidence records do not name it, when a label lacks a language, when a menu or an evidence
  record does not exist, when an entry of a value list has no label in every language or a
  label names an entry no value list has, or when a vendor code breaks one of the rules of
  "Vendor codes" below. A renamed, removed or added message therefore stops the check until
  the sidecar follows.

## Keys

A message is identified by `<circuit>/<name>`, for example `ka/BlockingTime`: the circuit is
the part of the CSV file name after the identification (`15.w.ka` gives `ka`; `08.w.bc1.SW1104`
gives `bc1`, as ebusd ignores the software qualifier `SW1104` for the circuit; `broadcast` for
the broadcast file), the name is the ebusd message name. These are the names `read -c <circuit> <name>` and
`write -c <circuit> <name>` take. The read line and the write line of a setting are one
message. A field is identified by its ebusd field name inside the message.

Names are the interface: an entity id must be built from circuit, message and field, never
from a label or a description.

## Structure (schema 1)

```
schema         1
definitions    version, commit of the integration branch, messages (528; from 4.1.0 with
               the `alternates`), csv_lines (545),
               loaded_by_ebusd (605: with the files of the official configuration that the
               archive also holds, which have no metadata), sidecar_sha256
languages      ["en", "fr"], or ["en", "fr", "de"] from the first release with German comments,
               ["en", "fr", "de", "nl"] from the first release with Dutch comments,
               ["en", "fr", "de", "nl", "pl", "it"] from 4.0.0. A client takes any further
               two-letter code as it comes, and shows English where it has no text of its own
               in a language
status         { menus, labels, values }: "proposed" or "accepted", and the date of the
               acceptance (all three accepted by the owner of the project on 2026-11-18;
               `values`, the labels of the value-list entries, from release 0.5.0 on); they
               are the status of the en and fr labels. From 3.0.1, `languages`: for each
               label language beyond en and fr, { status: "proposed" | "accepted", date }
devices        <id>: type, label, circuits [{circuit, address, file}]; file: the CSV file name
               without `.csv` (`08.w.bc1.SW1104`; `08.w.bc1` up to 1.3.2)
menus          <device type>: [{id, parent, label, source}]
vendor_schemes (from 1.4.0) <scheme>: {label, document}, the numberings of the vendor codes
vendor_code_lists (from 1.6.0) <list>: {scheme, label, source, status, entries}, the fault
               codes a field may read, see "Code lists"
curve_formulas (from 3.0.1) <id>: how a controller computes its flow setpoint, see "Curves"
curves         (from 3.0.1) <circuit>: the formula and the inputs of a circuit's curve
subset_files   (from the first release with such a file) <file>: {circuit, address, holds,
               writes}, a second file of a circuit that holds part of its messages, see
               "A file that holds part of its circuit"
alternates     (from 4.1.0) <circuit>/<name>: a message as below plus `level` ("service")
               and `alternate`, a proven second path to a value of `messages`, see "Access
               levels"; never in `messages`
messages       <circuit>/<name>: see below
groups         [{family, circuit, device, id, label, members}]
open           { poll, range, step }: keys of the messages that lack one (see "Left empty");
               value_labels: names of the value-list entries whose label is provisional;
               vendor_codes (from 1.4.0): keys of the messages whose vendor code is not
               established yet
```

`description` has one entry per item of `languages`: `en` and `fr` always, `de` and `nl` when
`languages` has them. Up to 3.0.0 `label` is always `{ "en": …, "fr": … }`. From 3.0.1 every
label has every language of `languages` as well: devices, menus, messages, fields, groups,
`value_labels`, vendor schemes and code lists (their list label and each entry). The
generator refuses to build a file where they differ.

A consumer picks the user's language when the label has it and falls back to `en` otherwise
(a file up to 3.0.0, or a language the file does not have); it never falls back to a name.
The status of a language beyond `en` and `fr` is `status.languages.<lang>`: the owner of the
project accepts the English and French labels but reads neither German nor Dutch, so their
labels are `proposed` until a reader of the language accepts them, and may change in a
release of the third number. `status.menus`, `status.labels`, `status.values` and the
`status` of a code list say nothing about them. A consumer may mark such labels as proposed
translations; it should not refuse them. A consumer that validates the file against a copy
of the schema older than 3.0.1 rejects `status.languages`: take the current schema, or
validate with unknown keys of `status` allowed. The schema accepts any two-letter language.

### Device

One per controller, not per bus address: `manager` has the circuits `ka` (address `15`) and
`em1` (address `50`), which are one device. `type` selects the menu tree: `boiler`,
`oil_boiler` (from 2.4.0, the oil automat WTC-OB, circuit `ob`), `gas_boiler_a` (from 3.1.0, the
gas automats of the WTC-A series, circuits `ga12` and `ga315`, of which a scan loads one),
`manager`, `module`, `room`, `solar` (from 3.4.0, the WRSol 2.0 solar controller, circuit `wrsol`, `sol` up to 3.6.x,
file `tem/15..wrsol.SW2522`; from 3.7.0 also the WRSol 2.40, the same circuit `wrsol` at `fc`, file
`tem/fc..wrsol.SW2422`, of which a scan loads one: `circuits` then lists `wrsol` twice, once per
address and file; its `file` names the CSV without its folder, `tem/` here and `kromschroeder/` for every other device), `system`. A device whose address is absent from the scan of ebusd gets no device in the
interface. A consumer should show the device of a type it does not know with no type-specific
handling rather than refuse the file; the oil boiler has no write line.

**A file that holds part of its circuit.** A circuit can have a second file, at the same
address keyed by software or hardware, or at another address, that ebusd loads in place of the
first for one kind of device. Such a file has the circuit's name, so `devices` does not change:
the device lists the first file only. When the second file lacks messages of the circuit,
`subset_files` names it, with `holds`, the messages it has, and `writes`, those it writes. Where
`info` shows that ebusd loaded that file at that address, a message of the circuit not in
`holds` is left out on purpose: the consumer does not read it, does not count it as missing in
its comparison with `find -f`, and its entities are gone on that installation. A setting not in
`writes` is not offered for writing: ebusd has no write line for it, and refuses a write. In
4.0.0 one file is listed: the WRSol's at `fc` (`fc..wrsol.SW2422`), which lacks `CollectorPower`.
From 4.5.0 that file holds `CollectorPower` too: no file is listed, and the key is absent.
The remote control WCM-FB (software 26xx, hardware `00 00`) has no file of its own: ebusd loads
`35.w.fs1` / `75.w.fs2` for it as for the FS 2.0 room unit (hardware `ff ff`), and its hidden
hypotheses (`Fb<name>`, status `hypothesis`, level `NOT_YET_CONFIRMED`) are messages of that
file on the condition that the scan answer gives hardware `0000`: ebusd lists them (`find`, without
`-a`) only for a remote control. A consumer tells the two by the hardware of the scan answer in
`info`, not by the file name. `subset_files` is a top-level key, so a
consumer that does not know it reads the rest of the file as before; the schema lists it.

Devices of one type share their names: a message name (and a field name in it) has one label
on every device of a type, and so has a group id. A consumer may build a name key from the
device type and the message (`boiler_supplytemp`); `scripts/metadata.py check` fails when a
key would get two labels. Where one automat gives a message name another meaning, its device
gets a type of its own: the WTC-OB reads info value i30 as `SupplyTemp`, the WTC-GB i35.

**Whether a device is there.** A scan answer at an address is not enough: at `08` ebusd loads
upstream's Wolf file `08..hc` for any automat software that has no file of its own (it decodes
nothing of a Weishaupt automat), and a file can be cut short (up to 3.1.2, below). A consumer
treats a device as present only when ebusd loaded the file of its circuit at its address
(`info`, or `find` listing messages of that circuit), and shows no Weishaupt device for a
circuit `hc` at `08`: an automat there is one the definitions do not cover yet (see "Known
limits" of the release notice). From 3.2.0 one message of `ka`, `ka/Status`, is defined in the
broadcast file with a condition on the scan answer at `15`: without a manager ebusd holds it as
unavailable and lists it only with `find -a`, never with `find` or `find -f`; `info` is
unchanged. A consumer that lists a circuit with `find -a` must not take that for a device.

From 4.3.0, `InstallerParameters9` of `bc1` to `bc4` has a condition on a value: ebusd lists it with `find -f`
only once `InstallerParameters8` has been read and gives no flue gas damper. A consumer must not count it as
missing, and may see it appear some seconds after the start.

**Who decodes the status broadcast from `f1`** (`50 0a` to `fe`, from 3.1.0;
`evidence/status-broadcast-owner.md`). `ka/Status`, `ob/Status`, `ga12/Status` and
`ga315/Status` take the same telegram, and ebusd gives it to one of them; `broadcast/KaStatus`
gets it only when none is available. From 3.2.0:

| Installation | Decoded as | Empty |
|---|---|---|
| System manager, any automat at `08` (WTC-GB, WTC-OB, WTC-A 12.00 / 03.15, or `08..hc`) | `ka/Status`, the manager's state | the boiler's `Status` where its file has one, `KaStatus` |
| No manager, WTC-A software 12.00 / 03.15 | `ga12/Status` / `ga315/Status` | `KaStatus` |
| No manager, WTC-OB (hardware 5103) | `ob/Status` | `KaStatus` |
| No manager, any other boiler | `KaStatus` | – |

`ka/Status` is available once ebusd has the scan answer of a Kromschröder device at `15`: in
the seconds after ebusd starts, before that answer, the boiler's `Status` (or `KaStatus`) may
take a broadcast the manager sent. Every message of `ka` loads in every case. ebusd prints the
circuit of `ka/Status` as `Ka` (it is named in a row of the broadcast file); its commands match
circuits without regard to case, so `read -c ka Status` and the key `ka/Status` are unchanged.

Up to 3.1.2, with a system manager and a WTC-A 12.00 / 03.15 or a WTC-OB, ebusd refused
`ka/Status` when it loaded the manager's file after the scan, and the broadcast was decoded as
`ga12/Status`, `ga315/Status` or `ob/Status`, with the boiler's meaning; from 3.1.0 only
`ka/Status` was missing, up to 3.0.2 `ka` stopped at 4 messages (with a WTC-OB since 2.4.0). A
consumer still serving those releases should not read the manager's state from the boiler's
status message in that case.

### Menu

A tree per device type, as a flat list with `parent` (empty at the root). `source` names the
menu of the vendor manual or the tab of the vendor service tool the grouping follows.

### Message

| Key | Meaning |
|---|---|
| `circuit`, `name`, `address` | as in the CSV. A circuit in two files at two addresses (from 3.7.0, `wrsol` at `15` and `fc`, one per software, of which a scan loads one) has one message per name, with the address of its first file; the device's `circuits` lists every address |
| `device`, `menu` | where it belongs |
| `kind` | `live`, `state`, `counter`, `diagnostic`, `setting`, `program_slot` |
| `label` | short label, a name for an entity or a table row |
| `description` | the comment of the CSV, in each language |
| `read`, `passive` | it has a read line; it is a passive message (never requested) |
| `poll` | `passive`, `cyclic`, `on_demand`, or `null` |
| `poll_basis` | `passive`; `record`: the vendor service tool was seen to read it this way; `default`: no record, the class decided for its kind; `null` with `poll` null |
| `evidence` | records under `evidence/` of this repository |
| `write` | only on a setting a lot writes, see below |
| `same_as` | key of a message of the same device that reads the same register |
| `shared_with` | (from 0.5.15) key (`<circuit>/<name>`) of the message on another device that keeps the value: this device answers the message from that device's store: a write there is read here within seconds, and a write here is either not kept or lands in the same store (holiday dates, after 3.9.0), so that the two show one value. Set on each member of a family, not on the group; only where an evidence record shows a write on the other device read back here with no telegram in between. A message carrying it has no `write`: the value is written on the message it names, even where the CSV keeps a write line for it (the device accepts that write; an interface does not offer it). Cases: `fs2/HCProgram1<day><slot>`, `fs2/HCProgram2<day><slot>`, `fs2/DHWProgram<day><slot>` and `fs2/CircProgram<day><slot>` → the same names on `fs1` (84 slots, no write line); `fs2/RoomSetbackTemp`, `fs2/RoomFrostProtectionTemp` → the same names on `fs1` (write line kept in the CSV). After 3.9.0: `fs2/HolidayStartDay`, `HolidayStartMonth`, `HolidayStartYear`, `HolidayEndDay`, `HolidayEndMonth`, `HolidayEndYear` → the same names on `fs1` (write lines kept in the CSV; a write at `fs2` is kept and moves `fs1`, one holiday period for the unit); `HolidayTempLevel` carries no marker (not established). Seen on one installation; a consumer may check that both read the same before relying on it |
| `family`, `group`, `position` | for a message of a family, see "Families" |
| `part_of` | (from 2.4.0) key of the member of a family this message continues, see "Families" |
| `compose` | for a message with several fields, see "Fields" |
| `vendor_codes` | (from 1.4.0) the numbers a vendor manual prints for this value, see "Vendor codes". Absent where none is established, and on a message whose codes sit on its fields |
| `renamed_from` | former key (`<circuit>/<name>`), when a release renames a message. Kept in later releases. First case: `ka/DHWLoadingPriority`, `ka/DHWOperationMode` up to 0.4.3; second: `ka/DHWExcessTemp`, `ka/DHWExceeded` up to 0.5.15; from 3.0.0 `fs1`–`fs3` `HolidayStartYear` and `HolidayEndYear`, `HolidayStartThird` and `HolidayEndThird` up to 2.x (in the sidecar `"{circuit}/HolidayStartThird"`, the circuit of each match); from 3.2.0 `ob/WaterPressureMin`, `ob/SystemPressureMin` up to 3.1.2; from 3.7.0 every `wrsol/<name>` has `sol/<name>` up to 3.6.x, the first rename across circuits (in the sidecar `"sol/{name}"`), with `wrsol/StorageTopTemp` and `wrsol/StorageBottomTemp` from `sol/BufferTopTemp` and `sol/BufferBottomTemp` |
| `fields` | list, in the order of the telegram |

`kind` on the message is the default for its fields; a field may carry its own.

### Fields

Each field has `name`, `type` and, when the CSV has them, `divisor`, `unit`, `values` (the
value list, raw value to ebusd name), `value_labels` (see below), `min`, `max`, `step`,
`description`. Fields of type `IGN` are left out.

`divisor` is the CSV's divisor column as a number. A **negative** divisor is a multiplier: ebusd
shows the raw register value times its absolute value and writes the value divided by it. From
definitions 2.0.0 the three `SwitchOnRuntime` fields carry `divisor: -15` with `min` 0, `max` 240
and `step` 15 (the register counts quarter hours; the field is in minutes). Before 2.0.0 only
read-only fields had a negative divisor (`serviceinterval`, -100). A consumer that turns a
value into a register value as `round(value x divisor)` must use `round(value / -divisor)` for a
negative one, and read back with `raw x -divisor`. The schema number stays 1; a client states
the definitions versions it reads (the first number changes with a breaking change; one exception,
the owner's choice: 3.2.0 renames two WTC-OB names, `renamed_from` given, because only third-party
users of stock ebusd MQTT or TCP read them by name).

- A message with one field is one value: its label is the message's.
- A message with several fields has per field a `label` and a `kind`, or `skip: true` for a
  bit without a known meaning or a field the devices of the entry never fill (they always
  send the replacement value; from 0.5.10, `modulation` and `dhwsettemp` of the room units'
  `PowerDemand`). `compose: true` on the message means a field label needs the
  message label in front to be unique on the device ("Boiler 1 status" + "Flame");
  `compose: false` means the field label stands alone.
- `guard: true` (the field `firstbyte` of the memory reads): the reading is valid only when
  this field reads 0. Otherwise every value of that reading must be discarded.
- `absent` (from 0.5.12): the decoded value this field reads when its sensor is not fitted,
  -40.0 on the boilers, -100.0 on the system manager and the heating modules. The device sends
  it as an ordinary number, not the eBUS replacement value (which ebusd prints as `-` and the
  fixtures as `null`), so ebusd cannot mark it: an interface shows "no sensor" for a reading
  equal to `absent`, and not a temperature. Present only where an evidence record shows or
  states that value for that read.
- `absent_below` (from 3.0.2): a threshold. A decoded value strictly below it means that the
  sender gave no value (no sensor, or none sent), though it varies from telegram to telegram,
  so `absent` cannot name it. ebusd decodes it as an ordinary number; an interface shows "none
  sent" (or nothing) for it, and not a temperature, and keeps it out of statistics. A client
  checks `absent` first (equal), then `absent_below` (below); a value equal to the threshold is
  a reading. Present only on a field whose CSV has no lower bound at or above it, and only
  where an evidence record shows such values. First case: `roomtemp` of `HcMode` (`em1` to
  `em3`), -50.0: a room unit that sends no room temperature puts about -100 there (-99.2 to
  -99.9 seen, record `em-hcmode`), and no room is colder than -50 °C. The key is optional: a
  client that reads metadata before 3.0.2 keeps its own rule (the integration 2.0.0 treats a
  `roomtemp` of `HcMode` below -50 as "none sent" by its own code), and a client that does not
  know the key shows the number. The bridge `weishaupt2mqtt` 0.2.0 maps `absent` to `null` on
  MQTT and publishes a value below `absent_below` as the number: an MQTT consumer applies the
  threshold itself from the metadata until a bridge maps it. The schema number stays 1; a
  validator with a copy of `schemas/metadata.schema.json` older than 3.0.2 rejects the key
  (fields allow no other key), the two clients above do not validate against it.
- `off` (from 3.9.0): the decoded value that means the function is off, not a setting: an
  interface shows "off" for a reading equal to it, and not the number. First case: `value` of
  the room units' `FrostProtectionLimitTemp` (`fs1` to `fs3`), 1.0: the vendor service tool lists
  "off" below 0 and stores it as +1.0 °C (`0a 00`). The CSV's read line takes the field's range
  widened to `off` (-20 to 1), so that ebusd decodes it; the write line, and the field's `min` /
  `max` here, keep the range of the settings (-20 to 0): `off` is not written through these
  definitions, and a client must not offer it for writing unless a later release says so. Only
  on a message of one field, set in the sidecar entry; `scripts/metadata.py` refuses a read line
  wider than the write line except by `off`, at one end of the read range. A client that does not
  know the key shows 1.0 (before 3.9.0 ebusd refused that reading as out of range); it keeps the
  write range, so it does not write it either. The schema number stays 1.
- A field matched by a pattern carries `group`, the numbers of its name (`code57` gives
  `{ "n": 57 }`).
- `vendor_codes` (from 1.4.0) on a field: the numbers a vendor manual prints for this field,
  on a message that carries several numbered values (`bc1/InstallerParameters1` holds P31,
  P30, P18, P70 and P35). See "Vendor codes".
- `code_lists` (from 1.6.0) on a field: ids of `vendor_code_lists` in which its raw value is
  read (a fault number), see "Code lists".
- `renamed_from` (from 0.6.0) on a field: its former name, when a release renames a field and
  keeps the message. Kept in later releases. A consumer that identifies an entity by circuit,
  message and field moves the entity of the former field name to the new one. In the sidecar
  it is a template on the key of the field set, `\1`, `\2` for the groups of the key's pattern
  (`"ukn([12])_(\d)" = { …, renamed_from = "ink\1_\2" }`); `scripts/metadata.py` checks that
  it gives a field name the message no longer has. First case: the 18 unknown bits of
  `HcMode` (`em1`, `em2`, `em3`), `ink1_n` → `ukn1_n`, `ink2_n` → `ukn2_n`, `opmode_n` →
  `ukn3_n`, all `skip: true`. From 3.2.0 `waterpressure` of `ob/SensorValues`, `systempressure` up to
  3.1.2 (a value a client shows: its entity moves).

**Labels of the value-list entries** (from release 0.5.0 on). A field that has `values` also
has `value_labels`, with the same raw values as keys:

```
"values":       { "0": "Priority", "1": "Sliding", "2": "Parallel" }
"value_labels": { "0": { "en": "Priority", "fr": "Priorité" },
                  "1": { "en": "Sliding",  "fr": "Mobile" },
                  "2": { "en": "Parallel", "fr": "Parallèle" } }
```

- The label is only what an interface shows. ebusd returns the name (`Priority`), a write
  takes the name, an MQTT payload carries the name: a consumer maps name to label for
  display and never sends a label.
- Every entry of every value list has a label in each language of the file (the check fails
  otherwise): 7 lists, 38 entries, 793 fields in release 0.5.0. One name has one label
  wherever it is used (`on` is "On" / "Marche" on every bit).
- An entry named by a number (from 3.7.0: `_ratingPercent` of `ga12/InstallerParameters3`, a
  rating in % whose scale, raw × 0.390625 + 0.39, has no integer divisor in ebusd, so each raw
  value is named by its percentage: whole as the panel shows it, `252` → `99`, or with decimals
  where the panel does not set it, `253` → `99.2`) is labelled by that number, with a decimal
  comma in French, German and Dutch (`99,2`). The name is the value: a consumer
  may show it as a number in the unit of the field rather than as a choice.
- `open.value_labels` names the entries whose label is provisional because no source says
  what the entry is (`ForcedVenting` in 0.5.0); such a label may change in a release of the
  third number.
- In the sidecar the labels are the table `[values]`, keyed by ebusd name; the weekdays are
  not repeated there and take their label from `[days]`, which also names the days of the
  program slots.
- The on / off list labels outputs well ("Pump: On") and facts badly ("Fault: On"): for the
  bits that are facts an interface is better served by its own wording per kind of bit.
- A key added to a field without a change of `schema`: a consumer that ignores unknown keys
  is not affected.

### Write conditions

Present only when a lot defines the write and an evidence record names the message. A
message without `write` must not be written, whatever its kind. From 0.5.6 a write may sit on
a message of kind `setting` or `program_slot`; the keys are the same.

| Key | Meaning |
|---|---|
| `source` | source address of the captured write. `ff`: the setting is taken over only from the address of the vendor service tool, send with `write -s ff`. `31`: captured from ebusd's own address; not proven from another one |
| `runtime_checksum` | `true`: the telegram needs the register checksum computed at run time, that is an ebusd build with john30/ebusd#1825. A stock ebusd loads the message and sends a wrong checksum |
| `risk` | `comfort`: may be written directly once writes are enabled. `regulation`: only after a confirmation that shows current value, new value and range. Structural settings are never writable and never appear here |
| `level` | (from the access levels, see "Access levels") `install`: the write line carries the ebusd user level `install`; ebusd writes it only for a client granted that level (`--accesslevel=install`, or an ACL user with it), and refuses it to any other as if the write did not exist. Only with `risk` `regulation`. Absent: every client may write it |
| `proof` | `captured`: write telegram captured, acknowledged, and the register read back with the same value. `change-observed`: in addition a change of value was seen on the bus and read back. `family` (program slots only, from 0.5.6): a change was observed on another slot of the same program and device, named by `proof_slot`; same codec and register scheme. The captured slot itself shows `change-observed` |
| `proof_slot` | with `family`: the name of the captured slot |
| `open` | questions that may still remove or qualify the setting; `copy-in-use` (used through 1.3.0, cleared in 1.3.1 once active-heating tests established that regulation follows the room-unit `fs` copy): a room unit and its heating module both answer this register as independent stores; `meaning` (from 0.5.11): the write is proven but what the value holds is not (the control variation of the room units, a number whose values have no established name; the third register of the holiday dates carried it until its meaning, the year, was established on 2026-11-29), so an interface should not offer it without saying so |
| `min`, `max`, `step` | (from 0.5.5) range of the write where the field has none: the definitions cannot carry a fractional bound on an integer register (setback room setpoint 10.0 to 21.5, heating curve 2.5 to 40.0). Never present when the field has them |
| `range_source` | with `min` / `max` / `step`: the document and page the range comes from |
| `below`, `above` | (from 0.8.0) name of a sibling message on the same circuit whose current value dynamically bounds this setting (`below`: this setting must stay at or below the sibling's value; `above`: at or above). Pairs: `ModulationMax` / `ModulationMin` on `ka`; `RoomNormalTemp` / `RoomSetbackTemp` and `SupplyMaxTemp` / `SupplyMinTemp` on `em1`, `em2`, `em3`, `fs1`, `fs3` (and `RoomNormalTemp` `above: "RoomSetbackTemp"`, `SupplyMaxTemp` / `SupplyMinTemp` on `fs2`) |

Range and step are those of the field (`min`, `max`, `step`), or of the write conditions when
the field has none. Nothing is written while the vendor service tool is connected: it uses
the same source address.

Risk class `comfort`: the normal and setback room setpoints, the hot-water setpoint of the room
units, the program slots and the holiday dates and level (the panel's user menu), on every device
that writes them; every other written setting is `regulation` (with the access levels, the
system manager's hot-water setpoint, on its installer level, moves from `comfort` to
`regulation`, and the holiday dates and level from `regulation` to `comfort`).
A program slot is written whole (end, start and their enable flags, one telegram per slot) and
bounded by its type; it never appears in `open.range` or `open.step`.

### Families

Weekly-program slots, fault-history slots and fault-counter blocks are described by a
pattern in the sidecar and expanded in the JSON: each message is listed, with `family`
(`program`, `fault_history`, `fault_counter`), `group` and `position` (for a program slot
`{ "day": 1…7, "slot": 1…3 }`, Monday = 1, plus `p` for a heating program). `groups` lists,
per circuit, each group with its label and its members in order: one weekly program is one
group of 21 messages. An interface shows a group as one object, not one entity per member.

From 0.8.0, a group object in `groups` may carry two optional family-specific keys:
- `stored_only: true` (on `program` groups): the device stores and answers this weekly program,
  but the installation does not follow it (the room units' stored `DHWProgram` and
  `CircProgram`, `dhw_stored` and `circulation_stored` on `fs1`, `fs2`, `fs3`, whereas hot water
  and circulation follow `em1`).
- `pointer: { "message", "field", "base", "step" }` (on `fault_history` groups): which member
  holds the most recent fault, from the pointer message on the same circuit:
  `slot = (value - base) / step`, the `n` of the member's `position`, when the division is exact
  and the slot is between 1 and the number of members; otherwise the order is unknown. Members
  older than the most recent one follow downwards, wrapping from 1 to the last.
  - `bc1`, `bc2` (and `bc3`, `bc4` from 3.3.0): `{ "message": "FaultHistoryPointer", "field": "value", "base": 513, "step": 8 }`.
    The pointer is the address of the last byte written; slot n ends at `0x0201 + 8 n` (`0x0209`,
    521, is slot 1).
  - `ob` (from 2.4.0): `{ "message": "FaultHistoryPointer", "field": "value", "base": 0, "step": 1 }`.
    The pointer is the number of the most recent entry, 1 to 16.

  Up to 2.3.0 this text gave `((value - base) / step) + 1`, one slot too far for the values of
  `bc1` and `bc2`: the formula above is the one the evidence and the consumers follow, and what
  `bc1` and `bc2` publish does not change.

From 2.4.0, a member may be continued by other messages, when one entry of a history is read in
two telegrams (an `ob` entry of 16 bytes is read as 4 + 12, the split read on the bus). Such a message carries
`part_of`, the key of the member, and the member's `family`, `group` and `position`; it is not in
the group's `members`. An interface shows its fields with the entry of that member: the
`FaultHistoryEntry<n>Values` of `ob` hold the values the automat stored with entry n (pressure,
temperatures, starts since the previous fault). A consumer that ignores `part_of` loses only
these values: the members, the order and the pointer are as before.

### Vendor codes

From 1.4.0. The number a vendor document prints for a value: parameter 535 on the system
manager, P112 on a room unit, P31 or i35 on a boiler. Installers search by it, and other tools
for this equipment put it in their value names.

```
"vendor_schemes": {
  "wcm-ka-3": { "label": { "en": "WCM-KA 3.0 system manager", "fr": "Manager de cascade WCM-KA 3.0" },
                "document": "83258404" }
},
"messages": {
  "ka/ModulationMin": { …, "vendor_codes": [ { "code": "535", "scheme": "wcm-ka-3",
      "source": "system manager manual 83258404, p. 65, menu Cascade; service tool form, register 65003" } ] },
  "bc1/InstallerParameters1": { …, "fields": [ …, { "name": "supplymaxtemp", …,
      "vendor_codes": [ { "code": "P31", "scheme": "wtc-gb", "source": "boiler manual 83251704, p. 49, menu Parameters" } ] } ] }
},
"open": { …, "vendor_codes": [ "fs1/GradientCurve", … ] }
```

| Key | Meaning |
|---|---|
| `code` | as the manual's parameter table prints it, without a space: `535`, `P112`, `P31`, `i35` (the boiler manual prints `P 31`, `i 35`). Compare without case and spaces: other tools write `113` for P113 or `I33` for i33 |
| `scheme` | key of `vendor_schemes`: the numbering the code belongs to |
| `source` | document and page, and the vendor service tool's form where it prints the number too |

- **A code is meaningful only with its scheme.** The vendor numbers parameters per product and
  per manual: 601 is the outside temperature info on the system manager and the hot-water
  maximum on a room unit; P42 is the hot-water pump run-on on a WTC-GB and the minimum pump
  rating on a WTC 25-A. Match a code from another source only within one scheme.
- A scheme has `label` and `document` (the vendor document number). Schemes of 1.4.0:
  `wcm-ka-3` (system manager WCM-KA 3.0, 83258404), `wcm-fs-2` (room unit WCM-FS 2.0 and heating
  module WCM-EM 2.1, 83277504; a module has no display, its values are numbered on the room
  unit), `wtc-gb` (boiler automat of the WTC-GB, 83251704; from 1.6.0 also its warning and
  fault codes, `W12`, `F36`). From 1.6.0, `wcm` (fault codes 130–202 of the WCM devices,
  83277504 and 83258404), used by a code list only. The direct circuit of the system
  manager (`em1`, from 1.4.1) is numbered in `wcm-ka-3`: its levels are in the same manual, and
  they number some settings differently from a room unit (116 slope, 117 frost protection, 118
  changeover, where a room unit has P117, P118, P119).
- **Level.** A message of one value carries its codes on the message; a message that carries
  several numbered values carries them on its fields, and the message has none. Never both on
  one message. A consumer looks at the field first.
- **Many to one.** One code may sit on several messages: P141 (holiday) on the six holiday-date
  registers of a room unit, 593 on the day and the month of the start of summer time, i31 on
  `FlueGasTemp` and on the field `fluegastemp` of `Temperatures`; from 1.4.1 also 608 / P338
  (fault history) on the eight registers of one fault-log entry, 609 / P339 / P341 (version) on
  its two parts. A code is not a key: map
  `(scheme, code)` to a list of messages and fields.
- `vendor_codes` is a list: one value may have codes in several schemes or menus; in 1.4.0 and
  1.4.1 each coded value has one. After 1.6.0, `ka/HeatDemandTemp` has two (602 on the system
  manager, P337 on a room unit), and some codes come from a display, not from a manual page:
  their `source` names the screen. Where the display and the manual differ (P124 / P125,
  slope and changeover of the second circuit; the manual prints P123 / P124), the code is the
  display's and the `source` gives the manual's.
- The evidence record of the codes (`vendor-codes`) is added to the message's `evidence`.
- Numberings known only from a third party (a vendor gateway, another boiler series) are not
  published.
- In the sidecar: `[vendor_schemes.<id>]` (`label`, `document`, `pattern`: the spelling of the
  scheme, checked, not published), `[[vendor_code]]` (`circuits`, `message`, optional `field`,
  `code`, `scheme`, `source`, `evidence`) and `[[vendor_open]]` (`circuits`, `messages`,
  `reason`: `circuit-pair`, `display` (from 1.4.1: a candidate number only the display can
  confirm), `mismatch` (from 1.4.1: the number the manual prints at that place means another
  setting) or `manual`, and a `note`; the reason is not published). `scripts/metadata.py check` fails when a code names a
  scheme, circuit, message or field that does not exist, has no source or no evidence record,
  is not spelled as its scheme's pattern says, or its record does not name the message, the
  field and the code; when a message carries codes on itself and on a field, or a single-field
  message a field code; when a code sits on a message listed open.
- A consumer that ignores unknown keys is not affected (schema 1 unchanged).

### Code lists

From 1.6.0. Some fields read a **fault number**: the code field of a fault-log entry, the
pending fault of the system manager, the number of a boiler fault-history slot. The vendor
manuals list what each number means. A code list maps the raw value to the codes the manual
prints for it and a label; the field names the lists its value is read in.

```
"vendor_code_lists": {
  "wtc-gb-faults": { "scheme": "wtc-gb", "label": { "en": "WTC-GB boiler warning and fault codes", … },
    "source": "boiler manual 83251704 (1/2025-01), pp. 84-85 (warnings W), pp. 86-87 (faults F)",
    "status": "proposed",
    "entries": { "11": { "codes": ["F11"], "label": { "en": "Safety limiter above 105 °C", … } },
                 "15": { "codes": ["W15", "F15"], "label": { "en": "Flow/return difference too large", … } }, … } },
  "wcm-faults": { "scheme": "wcm", …, "entries": { "181": { "codes": ["181"], … }, … } }
},
"messages": {
  "em1/ErrorCode": { …, "fields": [ { "name": "value", "type": "UIN", …,
      "code_lists": ["wtc-gb-faults", "wcm-faults"] } ] }
}
```

| Key | Meaning |
|---|---|
| `scheme` | key of `vendor_schemes`: the numbering of the codes |
| `label`, `source` | what the list is, and the document and pages it is taken from |
| `status` | `proposed`: the en and fr labels of the entries have not been accepted by the owner of the project yet and may change in a release of the third number; `accepted`. The labels of the other languages (de, nl, pl, it) follow `status.languages` |
| `entries` | keyed by the raw value as a decimal string; `codes` lists every code the manual prints for that number (a boiler number may be both a warning W and a fault F: `["W15", "F15"]`), `label` says what it means |

- **Lookup.** Look the raw value up in each list of the field's `code_lists`, in order; the
  lists of one field share no number (checked). A number in no list is shown as the number.
- **0** is in no list: in a fault history it marks the end of a fault, in `ErrorStatus` that
  none is pending.
- **Lists of 1.6.0.** `wtc-gb-faults` (scheme `wtc-gb`, 44 numbers 11–89: the WTC-GB boiler's
  warnings and faults) and `wcm-faults` (scheme `wcm`, 36 numbers 130–202: the system
  manager's, room units' and heating modules' codes). Fields: `number` of
  `FaultHistorySlot1`–`6` on `bc1`, `bc2` (`bc3`, `bc4` from 3.3.0; boiler list only; the letter is the slot's field
  `kind`); `value` of `ErrorCode` on `em1`, `fs1`, `fs2`, `fs3` and of `ErrorStatus` on `ka`
  (both lists: a history entry from a boiler carries a boiler number, one from a WCM device a
  WCM number). A WCM fault log does not store the letter of a boiler code: show both codes of a
  number that has two, or the number and the label.
- Not given: what the origin field `ErrorDevice` and the field `ErrorType` mean, and which unit
  or automat a number of a range (181 … 188, 191 … 199) stands for. The fault counters'
  `group.n` (`Code36`: 36) is a number of `wtc-gb-faults`; a consumer may join them.
- `wtc-gb-faults` holds for a WTC-GB only: a WTC 15-A … 32-A gives some numbers other meanings.
- **List of 3.8.0** (labels accepted 2026-12-18). `wtc-ob-faults` (scheme `wtc-ob`, 55
  numbers 11–89: the oil automat WTC-OB's warnings and faults, manual 83314005) on `number` of
  `FaultHistoryEntry1`–`16` on `ob`; the letter is the entry's field `kind` (bit 7 set = F, the
  opposite of the WTC-GB). Several numbers mean other things than in `wtc-gb-faults` (F30, W35,
  F37, F38, F41, F47, F55): never look an oil code up in the gas list. Not on `ob/ErrorStatus`.
- In the sidecar: `[vendor_code_lists.<id>]` (`scheme`, `label`, `source`, `evidence`,
  `status`, `entries`) and `[[vendor_code_list_use]]` (`circuits`, `messages`, `field`,
  `lists`, `evidence`); the record is added to the message's `evidence`. The CSV is not
  changed: the fields stay numbers in ebusd and MQTT.
- A consumer that ignores unknown keys is not affected (schema 1 unchanged).

### Curves

From 3.0.1. A room unit computes the flow setpoint of its circuit from its heating-curve
settings. `curves` names, for each circuit whose computation is established, the formula it
follows and the messages that hold its inputs. With it an interface can draw the curve, place
the operating point on it and preview a change of slope or room setpoint. The record is
[`evidence/heating-curve.md`](../evidence/heating-curve.md).

**`curve_formulas.<id>`**

| Key | Meaning |
|---|---|
| `label` | name of the curve, in every language of `languages` |
| `expression` | the formula as text: `flow = room + c0 + slope * (a*x + b*x^2 + c*x^3), x = room - outside` |
| `c0` | `{below_slope_10, from_slope_10}`: the constant, 0 under slope 10 and 6.99 K from slope 10 on |
| `a`, `b`, `c` | the coefficients |
| `established` | `{slope: [low, high], x: [low, high]}`: what the bus established (slopes 19–21, x from −3.8 to 18.8 K) |
| `chart` | `{slope, x, flow_max}`: what only the vendor chart supports (slopes 2.5–22.5, x from 5 to 55 K, flow up to 90 °C, the top of the chart) |
| `not_established` | ids of what neither source shows, listed below |
| `evidence`, `status`, `date` | the records; `proposed` or `accepted`, with the day of the acceptance |

The formula is **empirical**. It was fitted to the bus pairs of three room units (residual
within 0.17 K) and to the vendor chart (read at ±1 K). No vendor document gives a formula.

`not_established` of `wcm_curve_empirical_1`:

| Id | What is not established |
|---|---|
| `x_beyond_established` | x outside `established.x`. The bus covers outside temperatures down to about +2 °C at a room setpoint of 21; beyond that, only the chart. |
| `slope_scaling` | Slopes other than 19–21. That the bent part scales with the slope while `c0` does not rests on the chart. |
| `jump_slope_9_5_to_10` | The jump of about 7 K between slopes 9.5 and 10, drawn in the chart. No circuit here runs under slope 10. |
| `circuit_type` | Circuit types other than radiator 60 and radiator 70 (floor, convector, universal). |
| `changeover` | The summer/winter changeover, never reached. The manuals compare it with the averaged outside temperature and give no hysteresis. |
| `flow_max` | Whether the published setpoint is clamped at the flow maximum; 68 °C was the highest seen. |
| `room_influence` | The effect of room influence, which is off on every unit here. |
| `module_and_manager_curves` | The own curves of the heating modules and of the system manager (slope 10.0 there), which did not run: with a room unit fitted, they follow its setpoint. |
| `mixing_ratio` | How the 0.75 / 0.25 mixing of the outside temperatures in `OutsideMixedTemp` depends on the building type. |

**`curves.<circuit>`** holds `device`, `formula` (a key of `curve_formulas`), and message keys
(`<circuit>/<name>`, each a message of one field):

| Input | Role |
|---|---|
| `slope` | the slope (`GradientCurve`), as displayed |
| `outside` | the outside temperature the formula takes (`OutsideMixedTemp`) |
| `room` | the room setpoint in force (`RoomSetpointTemp`): normal, setback or frost protection |
| `computed` | the flow setpoint the controller published (`SupplyHCSetTemp`) |
| `room_normal`, `room_setback`, `room_frost` | the three room setpoints, to draw one curve each (optional) |
| `flow_min`, `flow_max`, `changeover` | the flow limits and the summer/winter limit, as reference lines (optional) |
| `boost` | added to the heat demand of a mixed circuit, not to the flow setpoint (optional). Given only where it was seen added: `fs2` and `fs3`, not `fs1`, whose circuit is direct |

In 3.0.1, `fs1`, `fs2` and `fs3` each have a curve, all with `wcm_curve_empirical_1`. `em1`–`em3`
and `ka` have none (`module_and_manager_curves`).

**What a consumer does**

- **Compute.** It evaluates the formula with the live values of the inputs. c0 is
  `below_slope_10` when the slope is under 10, `from_slope_10` otherwise.
- **Draw.** It draws the flow against the outside temperature, with x = room − outside, for
  `room_normal` and `room_setback` (and `room_frost` if it wants). It marks the operating point
  (`outside`, `computed`).
- **Preview.** It previews a change by evaluating with the new slope or setpoint.
- **Range.** A point is established only when both its slope is within `established.slope`
  and its x within `established.x`: the bus saw slopes 19 to 21 only.
  - Established (slope and x): it draws the curve as established (solid, for example).
  - Covered by the chart (slope within `chart.slope`, x within `chart.x`) but not established:
    it draws the curve as taken from the chart (dashed, for example) and says so.
  - Neither (a slope outside `established.slope` at an x below `chart.x`, or a slope beyond
    `chart.slope` inside `established.x`): it may draw the formula carried over, marked as an
    assumption (dotted, for example), or leave it out. Slopes 25 to 40 are drawn in the vendor
    chart but were not read.
  - It draws nothing beyond the upper end of `chart.x` and nothing above `chart.flow_max`.
  - It shows each item of `not_established` it can place, apart from the curve (hatched, for
    example: the step of c0 between slopes 9.5 and 10), and names the others in words. An id it
    does not know it shows as it is.
- **Limits.** It does not clamp the curve at `flow_min`, because the published setpoint goes
  under it (5.2 °C with a minimum of 8.0 °C, in frost mode). It may draw `flow_min`,
  `flow_max` and `changeover` as reference lines, since their effect is not established.
- **Check.** Because the formula is empirical, it compares its value at the operating point
  with `computed` and shows the difference when it exceeds 0.5 K.

**Validation.** The top level of the schema allows no unknown key. A consumer that validates
the metadata file against a copy of the schema older than 3.0.1 therefore rejects
`curve_formulas` and `curves`, as it rejects `status.languages`. It must take the 3.0.1 copy,
or validate with unknown top-level keys allowed. A consumer that ignores unknown keys is not
affected (schema 1 unchanged).

**In the sidecar:**

- `[curve_formulas.<id>]` holds the keys above.
- `[curves.<circuit>]` holds `formula` and the inputs, with keys written in full
  (`"fs1/GradientCurve"`).

`scripts/metadata.py check` refuses:

- a formula with a missing part, a range out of order, or an evidence record that does not
  name it;
- a curve with an unknown circuit, formula or input, or an input that is not a published
  message of one field.

## Left empty

Where no record establishes a value, the metadata has none; `open` lists the keys.

- **Polling class.** With `poll_basis: "record"`, the session log of the vendor service tool
  shows how the tool reads the value: polled while a tab is open (`cyclic`), or read once
  when it is opened (`on_demand`). With `"default"`, no record says anything and the class
  is the one decided for the kind of the message: live values `cyclic`; settings, program
  slots and diagnostics `on_demand`. Counters and states have no default, which leaves the
  service-hours counter of the boilers without a class. No interval is given anywhere: the
  load a bus accepts has not been measured, and choosing intervals is the consumer's.
- **Vendor code** (from 1.4.0). `open.vendor_codes` lists the messages a manual menu covers
  whose code is not established yet. In 1.4.1: 37 messages of the room units and modules with
  one number per heating circuit (P117 / P123 …, P526 / P527), until the display of a unit for
  circuits 1 and 2 shows which it uses, 10 whose candidate number only a display can confirm,
  and 1 whose manual number means another setting (in 1.4.0: 34 pairs and 107 messages whose
  manual pages were not read yet). A message neither coded nor listed open has no vendor code
  (status broadcasts, heat-demand telegrams, pointers, values no manual menu numbers, program
  slots, fault counters and history).
- **Step** of the integer registers whose range has no step (`BlockingTime`,
  `ChangeOverTime`, `RegulationP`, `RegulationI`, `SwitchOnRuntime`): one unit of the
  register.

## Access levels

ebusd hides a CSV line that carries a user level from every client not granted that level
(`--accesslevel=<list>`, `;`-separated, whole names; or an ACL user). The definitions use three
upstream names, no hierarchy between them:

| Level | On | Meaning | Client list |
|---|---|---|---|
| none | every read, the comfort settings and the settings of the panel's user level | every client | — |
| `install` | the write line of the settings the panel shows only on its installer level (menu key held 3 s): `write.level` | installer writes | `install` |
| `NOT_YET_CONFIRMED` | every line of a hypothesis: the message's `level` | experimental reads | `install;NOT_YET_CONFIRMED` (or `NOT_YET_CONFIRMED` alone) |
| `service` | (from 4.1.0) every line of an alternate path: a message of `alternates`, never of `messages` | proven second paths to a public value | `install;service` |

The read of an `install` setting stays public. A client without `install` does not see the
write line (`write` by name fails as if it were read only); one without `NOT_YET_CONFIRMED` does
not see the message at all (`find`, `read`, MQTT, Home Assistant discovery). A consumer that
starts ebusd itself passes the list matching its switches; `*` would also grant levels added
later, and is not for an installation. A consumer that does not know the keys `write.level` and
`level` ignores them: it then offers an `install` setting that its ebusd refuses unless granted
the level.

**Alternate paths** (from 4.1.0, [hypotheses.md](hypotheses.md), "Alternate paths"). A
proven, read-only message that reads by another request a value a public message already reads or receives
(the oil automat's counter registers beside the EEPROM statistics) is published under the
top-level key `alternates`, keyed like `messages`, with the keys of a message plus `level`
(`"service"`) and `alternate`: `message` (key of the public twin in `messages`, possibly of
another circuit), `field` (its field; absent when the alternate reads the whole twin, field by
field, with the same field names) and `part` (`whole`; `remainder`, below 1000, and `thousands`, scaled by 1000, for a
counter kept in two registers, the value being their sum; `tens`, the value in steps of 10).
Such a message is never in `messages`, `groups` or `open`. Additive: a consumer that does not
know the key compares and polls `messages` as before and sees nothing of these messages, which
its ebusd, not granted `service`, does not list either; one that validates with a copy of the
schema older than 4.1.0 rejects the key (as for `curve_formulas`). A consumer that grants
`service` may show an alternate beside its twin, or check one against the other; it should
not show it as a value of its own.

## Hypotheses

A message whose meaning is a **hypothesis** (read only, taken from the vendor's software, not
established; [hypotheses.md](hypotheses.md)) is in the stable release at level
`NOT_YET_CONFIRMED`. Before the transition release (the first stable release with the levels),
a pre-release `weishaupt-<x.y.z>-test.<n>` of the branch `weishaupt-test` could carry one without
the level. The file has:

- `definitions.channel`: `"test"` on a test pre-release only.
- on each such message `status: "hypothesis"`, `level: "NOT_YET_CONFIRMED"` (on the stable
  release), and `hypothesis`: `id` (`h001` …), `claim` (one
  sentence, English), what it reads: `register` (from 4.1.0 with `registers`, the registers of
  one grouped `50 22` read in request order, the first being `register`), or from 4.0.0 `memory` (`area` `ram`,
  `eeprom` or `xram`, `address`, `length`, and `mask` when the claim is about bits of one byte:
  a range of a boiler automat's memory read with `50 00`, or, from 4.4.0, of the solar controller's RAM read with `09 00`), `expect` (`range` with `unit`, or `values` raw → meaning;
  `read_here`: what the test installation answered), `compare` (`what` to compare on the panel,
  with `level`, `menu`, `code` where known), `targets` (`devices`, `software`, `note`), and
  `sources` (`kind`: `vendor-tool`, `simulator`, `vendor-memory-map`, `bus-read`, `manual`,
  `report`; `note`). `evidence` may be empty on such a message, and it never has `write`.
- `open.hypotheses`: the keys of those messages.

A consumer that knows the key shows such a message as unverified ("à vérifier"), disabled by
default, never as a setting it can write, and asks for the panel value of `compare`. One that does
not know the key sees nothing of it as long as its ebusd is not granted `NOT_YET_CONFIRMED`. The
schema accepts the keys from the release that introduced them; an older copy of the schema
rejects a file that has them.

## Compatibility

The rule is in `docs/plan.md`, "Conventions", "Versions". In short: the second number of a
definitions version changes when a message or a field is renamed, removed, retyped or
inserted, or when `schema` changes; the third for additions. A consumer states the range it
accepts and still compares, message by message, with what ebusd loaded (`find -f`), because
ebusd cannot tell which release it runs.

## Fixtures

`weishaupt-fixtures-<version>.json` holds telegrams captured on the bus of the test
installation, for every message of the definitions, with the values they decode to. Two
uses: test data for a consumer that has no boiler (a simulated ebusd can answer from it), and
a regression test of the definitions (a recorded answer must keep decoding to the recorded
value).

### Where it comes from

- **Source**: `evidence/fixtures.toml` of this repository. A transcription: every reading
  names the evidence record that holds its telegram and the day of the capture. Nothing is
  invented or completed; a telegram is written into its record first.
- **Check**: `scripts/fixtures.py check`, in step 7 of `scripts/check.sh`. It fails when a
  reading names a message that does not exist, carries bytes or a day its record does not
  have, has a request that is not the one of the definition, or no longer decodes to the
  recorded value.
- **Decoding is ebusd's.** The ebusd release the check uses is started without a bus, loaded
  with the compiled lot files only, and fed each telegram (`--inject=stop`); it says which
  message it takes the telegram for and what every field reads (`read -v`, and
  `find -w -d -v` for a write). `decoded` and `text` are its output, not a computation of the
  generator. A release is built only with this verification (`verified.by` is `ebusd`).

### Structure (schema 2)

```
schema       2
definitions  version, commit, messages (528)
verified     { by: "ebusd", release: the ebusd build, loaded: "lot files only, no scan" }
coverage     messages, covered, readings, by_kind and by_device ({messages, covered}),
             not_covered [keys], refused_by_ebusd [keys]
readings     list, see below
```

| Key | Meaning |
|---|---|
| `circuit`, `message` | key of the message, as in the metadata: in `messages`, or from 4.1.0 in `alternates` (an alternate path, which an ebusd not granted `service` does not read) |
| `device` | device id of the metadata (`boiler1`, `manager`, …) |
| `type` | `read`: a `50 22` register read or a `50 00` memory read, request and answer. `write`: a captured `50 23` telegram, acknowledged. `passive`: a telegram between other devices |
| `qq`, `zz`, `pbsb` | source address, target address, command; `zz` says which boiler or device the telegram was captured on |
| `master` | data bytes the source sent, after the length byte. For a read this is the ID of the definition, that is the request exactly as ebusd sends it; for a write: checksum, address, value |
| `slave` | data bytes of the answer, after the length byte; `""` for an acknowledged write; absent when the target is a master or the telegram a broadcast |
| `telegram` | the same as one string in the form ebusd takes with `--inject` and prints in its log: `QQZZPBSBNN<master>/NN<slave>` |
| `expect` | value per field as the evidence record states it, at the precision of the record (a record that says 11.3 agrees with 11.301). Only the fields the record states; `null` is the replacement value |
| `decoded` | value of every field as ebusd decodes it: a number, the name of a value-list entry or a text (time, hex), `null` for the replacement value (ebusd prints `-`). Field names as in the metadata |
| `text` | the values as ebusd returns them to `read -c <circuit> <message>`: joined by `;`, in field order |
| `without` | (from 3.0.0, optional) circuits of lot files the installation of the capture does not have, for example `["ka"]` for a boiler without a system manager: ebusd decoded the telegram with those files left out, as a scan of that installation would load them. A simulated ebusd that replays the reading must leave them out too |
| `error` | in place of `expect`, `decoded` and `text`: ebusd refuses this telegram with the definitions of this release and returns this error. A known defect, see below; none in 0.5.0 |
| `evidence`, `date` | record under `evidence/` of this repository, day of the capture |
| `case` | what the reading is an example of, see below |
| `note` | a remark |

Several readings may name the same message (a boiler idle and firing, a setting read and
written). The order of the list has no meaning.

### Cases a consumer must handle

- `first-byte-not-zero` (two readings of the fault counters of the first boiler): the answer
  of a memory read came without data, its first byte being the number of bytes asked for.
  `firstbyte` is not 0 and the counters read 0 although they are not. The reading must be
  discarded (`guard` in the metadata).
- `not-available`: a field holds the eBUS replacement value, `null` in `decoded`, `-` in
  `text` (outside temperature of the second boiler in its status, flow temperature of a
  circuit without mixer).
- `no-sensor`: a temperature reads the value the device gives for a sensor that is not
  fitted: -40 or -40.0 on a boiler, -100.0 on a heating module (`outsidetemp` of
  `em2/HcMode` and `em3/HcMode`). It decodes as a number; nothing in the telegram marks it.
- `refused`: ebusd rejects the telegram with the definitions of the release, and the reading
  carries `error`. No reading of 0.5.0 is in this case. In the fixtures built on 0.4.3 the
  two `HcMode` readings above were: -100.0 lay outside the range the field then had, and
  ebusd gave `ERR: argument value out of valid range` for the whole message. Corrected in
  0.5.0 (`evidence/em-hcmode.md`); with the definitions of 0.4.3 these two messages still
  give that error on an installation whose module has no outside sensor.

### What a consumer may rely on

- Every reading was decoded by the named ebusd build from the CSV of the same release, and
  `expect` agreed with it. `telegram` injected into that ebusd gives `text`.
- Keys and field names are those of the metadata of the same release; `coverage` says which
  messages have a reading (`not_covered` is empty in 0.5.0: 528 of 528).
- The bytes are real captures of one installation: two boilers in cascade, a system manager,
  two heating modules, two room units (one of them addressed for circuits 1 and 2, so three
  room-unit addresses). They show what these devices answered on the day
  given, not what another installation holds, and not the whole range of a value.
- Not to rely on: the number of readings per message, their order, the values of `note`.
  New readings are added without a change of schema; `schema` changes when a key is renamed,
  removed or changes meaning. Schema 1 (release 0.4.3 only) had one entry per setting with
  the keys `read`, `answer`, `write`: now `master` and `slave` of two readings of type `read`
  and `write`.

## Installation report (issue form)

The companion's *Prepare an installation report* (ha-weishaupt 2.2.0 and later) and its stand-alone script
`report_core.py` read a fixed list of read requests once and write a JSON file; the notification links to
`issues/new?template=installation-report.yml&title=…&summary=…` on this repository.
`.github/ISSUE_TEMPLATE/installation-report.yml` is that form: its file name and the field id `summary` are part of
the link and stay (tests/test_issue_forms.py). The list itself lives in the companion (and in a copy in the bridge
Weishaupt2MQTT), not in the metadata: it holds requests that no definition covers yet, so it changes with what is
being investigated here, and each change of it is a release of the companion. A report is third-party data (rule 3):
it backs a definition only through an evidence record that quotes it.
