# Frost protection limit: "off" is +1.0

## What

Register 702 (`be 02`) of the room units, `FrostProtectionLimitTemp` of `fs1`, `fs2` and `fs3`
(signed tenths, °C; parameter P502). The settings run from −20 to 0 °C. Below them, the vendor
service tool lists "off", and stores it as **+1.0 °C**, raw `0a 00` (+10 tenths). From
definitions 3.9.0, a reading of +1.0 is "off" (metadata key `off`), and the write range stays −20
to 0.

## How it was established

- **The tool's write of "off"** (simulator write test W2, run again on 2026-12-19, steps 3 and 4,
  [vendor-tool-write-tests-2026-12-19.md](vendor-tool-write-tests-2026-12-19.md)). Field 382 of
  the Engineer HC tab of room unit `35`, from −5 to "off": the tool sent one write, `be 02 0a 00`
  (702 = +10), and nothing else; after its Read the field showed "Off". Then from "off" to 0: one
  write, `be 02 00 00`. The writes of −5 and 0 carry our value bytes (`ce ff`, `00 00`).
- **The tool reads it back as +1.0.** The simulator's trace of step 3 (the tool's own read, `09 02`,
  not a request of these definitions): `ff 35 0902 03 be 02 02 / 02 0a 00`, twice (11:34:13 and
  11:34:21), with the field showing "Off".
- **Our read refused it until 3.9.0.** With the read line's range −20 to 0 (the lot files of the
  3.9.0 candidate before this change, as in 3.8.0), ebusd v26.1, stock `john30/ebusd:v26.1` and the
  fork's `v26.1-weishaupt.2`, refused the injected answer `31 35 50 22 03 b2 be 02` / `02 0a 00`
  (and the same at `f5`) with `ERR: argument value out of valid range` (2026-12-19), so a unit set
  to "off" gave no value at all.
- **3.9.0 decodes it.** The read line takes −20 to 1 (step 0.5), the write line keeps −20 to 0.
  Decoding test on 2026-12-19 with the compiled 3.9.0 lot files, `scripts/fixtures.py` decoding
  injected telegrams (record bytes check left out, see "Fixtures"): `b2 be 02` → `0a 00` reads
  `value=1.0` on `fs1` and `fs3`, and `ce ff` reads −5.0, with stock `john30/ebusd:v26.1` and with
  the fork's `v26.1-weishaupt.2`.

## Definitions

`fs1`, `fs2`, `fs3` `FrostProtectionLimitTemp`: one TypeSpec model with a read-only field
(`@in(false)`, −20 to 1) and a write-only field (`@out(true)`, −20 to 0), both `value` in the CSV.
Metadata: the field keeps the write range (−20 to 0) and carries `off = 1.0`;
`scripts/metadata.py` refuses a read line wider than its write line except by `off`. The bridge
weishaupt2mqtt 0.4.7 passes `off` in its descriptor and refuses a write of +1.0 (out of range).

Register 702 is defined on the room units only. `wtc_inc.tsp` still holds an older read-only
model of it (`FrostProtectionLimitTemp is CrcRead<otemp10>`), which no lot file uses: it emits
nothing (the translation check of 2026-12-19 found its comment in no CSV). To remove after 3.9.0.

## Fixtures

None. No request of these definitions (`50 22`, `b2 be 02`) answering `0a 00` is on record: the
tool reads with its own `09 02`, and no unit of the test installation is set to "off". A reading
composed from the two would not be a transcription. The first capture of a unit set to "off" goes
into `fixtures.toml`.

## Equipment

Vendor service tool on the simulator (room unit `35`, Engineer HC tab), simulated bus; ebusd v26.1
stock and fork, without a bus, for the decoding test.

## Date

2026-12-19.

## Not verified

- A real room unit set to "off": its read through `50 22` (expected `0a 00`), and its display.
- Writing "off" (+1.0) through ebusd: the write line refuses it; whether to allow it is a separate
  decision about the write guard.
