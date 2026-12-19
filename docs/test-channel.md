# Test channel: hypotheses for contributors to check

The vendor's service tool (its code and forms), the simulator that replays a recorded bus to it,
and the vendor's memory maps tell what the tool asks for and how it decodes the answer. They do
not tell what a device answers, nor whether the tool's form means what it says on another
installation. Rule 3 keeps such a message off `weishaupt` until an evidence record establishes
it. The test channel publishes it before that, as a **hypothesis**, for the owners whose
installations can settle it: they read it, compare it with their panel, and report.

The stable channel is unchanged: `weishaupt`, its releases `weishaupt-<x.y.z>` (Latest), and
their metadata. Nothing on it carries a hypothesis, and the checks refuse one there.

## What may enter

A hypothesis is a message that

- is **read only**: a read the bus answers (no write line in the CSV, no write conditions in the
  sidecar, not a passive message), so that reading it on any installation is as safe as the
  stable definitions (AGENTS.md rule 7);
- reads **one register** with `50 22` (the service `09 02` answers the same, evidence
  `ebusd-test-session-2026-12-18`);
- needs **no prior write**: never the history selector 2970 nor the entries 2971–2979 it
  selects (room unit, system manager, WRSol), nor the WRSol's daily and monthly yields 1620 and
  1640, which the tool reads only after writing a selector (`scripts/hypotheses.py`,
  `NEEDS_WRITE`);
- names its **source**: the vendor tool's code or forms (`vendor-tool`), the tool on the
  simulated bus (`simulator`), or the vendor's memory map (`vendor-memory-map`). A bus read
  of this project (`bus-read`), a manual page (`manual`) or an installation report (`report`)
  supports a hypothesis but is not enough on its own;
- is **not established otherwise**: a message an evidence record already establishes goes to
  `weishaupt` directly.

Memory bytes of the boiler automats (`50 00`, RAM and EEPROM) are left for a later batch: the
checks know single registers only, and a byte of a block needs a record format of its own
(address, area, byte within the answer).

## Where things live

| What | Where |
|---|---|
| The records | `hypotheses/test-channel.toml` of this repository |
| The definitions | branch `weishaupt-test` of the configuration fork, on top of `weishaupt` |
| Templates | `src/wolf/hypotheses_inc.tsp` on `weishaupt-test` |
| Messages | in the circuit file of their address, in a block at the start of the namespace (a second file at one address would break the scan selection) |
| Sidecar entries | `metadata/weishaupt.toml` on `weishaupt-test`, block "test channel only", each with `status = "hypothesis"` and `hypothesis = "<id>"` |

Every hypothesis message carries a comment that ends with "hypothesis of the test channel, not
established", so that a user of plain ebusd sees it too; its value labels are `provisional`.

`weishaupt-test` is rebased on `weishaupt` whenever `weishaupt` moves, like `weishaupt` on
upstream. Keeping the hypotheses at the start of each namespace, the value labels at the start of
`[values]` and the entries before the boiler section keeps the rebase free of conflicts with
work appended at the ends of the files.

## The record

One `[[hypothesis]]` per hypothesis in `hypotheses/test-channel.toml`:

| Key | Content |
|---|---|
| `id` | `h` and three digits, never reused |
| `status` | `open` (published on the test channel), `confirmed` (promoted), `refuted` (dropped) |
| `batch` | the batch that introduced it |
| `circuits`, `message` | the ebusd message on `weishaupt-test` |
| `register` | the register it reads |
| `claim` | what is assumed, in one sentence |
| `sources` | `[{kind, ref, note}]`: `kind` one of the sources above, `ref` a file of this repository, `note` what it says; at least one of `vendor-tool`, `simulator`, `vendor-memory-map` |
| `expect` | `range = [min, max]` with `unit`, or `values = {raw = meaning}`; `read_here`: what this project's installation answered, if it was read |
| `compare` | `what`: the value on the panel to compare with; `level`, `menu`, `code` (the parameter number of the manual or the tool's form) where known |
| `targets` | `devices` (equipment, never a site), `software` (`["any"]` when not known), `note`: which installation settles it |
| `outcome` | on a confirmed or refuted hypothesis: `date`, `evidence` (the record under `evidence/`), `by` (`owner`, or the contributor's public GitHub account), `summary` |

A release publishes, on the message, `status: "hypothesis"` and `hypothesis` with `id`,
`claim`, `register`, `expect`, `compare`, `targets` and the sources' kinds and notes
([companion-contract.md](companion-contract.md), "Hypotheses").

## The checks

- `scripts/hypotheses.py check` checks the records (keys, status, sources that exist here, a
  primary source, outcome of a closed record). Step 7 of `scripts/check.sh` runs it on every
  channel.
- `DEFS_CHANNEL` (`stable` or `test`) decides whether a sidecar entry may be a hypothesis.
  `scripts/integrate.sh` sets it from the branch: `test` for a branch named `*-test`, `stable`
  otherwise, and stops when it is set against the branch. Unset, it is `stable`: an entry with
  `status = "hypothesis"` that reaches `weishaupt` by a merge or a cherry-pick stops the check,
  `scripts/metadata.py build` and therefore `scripts/release.sh`.
- On the test channel, `scripts/metadata.py` takes an entry with `status = "hypothesis"` only
  when its record is `open`, names the same message, circuits and register, and the message is
  read only and needs no prior write; every `open` record must be on an entry, a closed one on
  none. Only a hypothesis entry may have no evidence record (batch 1 cites the bus read of
  2026-12-18 on each).
- A hypothesis has no fixture: `scripts/fixtures.py` refuses a reading of a hypothesis message.
  A reading is an established value; it comes with the promotion.
- The test bench (`BENCH=1`) runs the profiles with the test archive as with a stable one.

Run `CFG_REPO=… INTEGRATION=weishaupt-test BENCH=1 scripts/integrate.sh`; a stable check of
`weishaupt` must stay green and its metadata identical.

## Releases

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

The add-on Weishaupt2MQTT offers the channel as an option (`definitions_channel`, `stable` by
default): with `test` it runs ebusd on the test archive and its metadata, and its installation
report adds a section `hypotheses`: for each hypothesis message on a device the installation
has, the request, the raw answer and the decoded value, read through the definition (no
`--enablehex`), read only, labelled as test. The contributor adds the panel value named by
`compare` and posts the report (installation-report issue form of this repository). The bridge
does not poll or publish hypothesis messages in normal operation.

## Promotion and refutation

**Confirmed** (the panel shows the value the hypothesis predicts, on at least one installation,
or two values for a value list or a scale where one is ambiguous):

1. an evidence record under `evidence/` quotes the report or the reading: request, answer,
   panel value, equipment, date; an outside contributor is credited by public account where the
   record says who reported (rule 4);
2. on `weishaupt`: the template moves to `wtc_inc.tsp` (or the circuit file), the message to
   the circuit's ordinary section with its comment without the hypothesis part, the sidecar
   entry without `status` and `hypothesis` and with the record, value labels no longer
   provisional once the owner accepts them, a fixture of the reading in `evidence/fixtures.toml`;
   one commit, as any definition;
3. the record gets `status = "confirmed"` and its `outcome`;
4. `weishaupt-test` is rebased on `weishaupt` and loses the hypothesis block of that message.

**Refuted** (the panel shows another value, or the device answers in a way the claim excludes):
the record gets `status = "refuted"` and an `outcome` that names the evidence record of the
reading; the message, its entry, template and translations leave `weishaupt-test` in the next
test release. A corrected guess is a new hypothesis with a new id.

**Neither** (no installation answers after a few test releases): the hypothesis stays open; the
owner may drop it as refuted with the reason "no installation answers".

## Batch 1 (2026-12-19)

Registers the vendor tool asks for on the system manager, the modules and the room units
(simulator record of 2026-12-18), read through ebusd on 2026-12-18 without a meaning established
(evidence `ebusd-test-session-2026-12-18`, "Not proposed"):

| Id | Message | Register | Read here | To compare |
|---|---|---|---|---|
| h001 | `ka/OperatingMode` | 274 | 11 | operating mode of the system manager: the heating circuits' list (11 heating program 1, "automatic") |
| h002 | `em2`, `em3` `RoomThermostatFunction` | 2588 | 1.0 | room thermostat function P505 / P506 (off, day off, 1 K, 2 K, 3 K) |
| h003 | `fs1`–`fs3` `InputH1Function` | 2651 | 0 (on 75) | function of input H1, P401 |
| h004 | `fs1`–`fs3` `WTCDelay` | 1556 | 0 s (on 75) | delay WTC, P430 / P470, seconds |
| h005 | `fs1`–`fs3` `ScreedDryingFunction` | 282 | 0 (on 75) | screed drying function, P441 / P481 |

Left out of batch 1: the registers of the unmerged local branches `tool-reads` and `fs-296-306`
(385, 5106, 65011, 64932, 65009, 65007, 64962, 65005, 297, 298, 306, 857, 1710, 16, 296), whose
names would collide when they land; 2418 (switch-on advance, unit unknown, close to
`SwitchOnRuntime`), 65019 ("voltage", no panel value to compare), 2585 (no form text), the
output and input states (one moment, no panel), the "no value" registers of the room units, and
the boilers' memory bytes.
