# Test bench: installations we do not have, run end to end

The per-piece checks (`--checkconfig`, the fixtures, `scripts/scancheck.py`) load the definitions
without a bus, with every scan answer injected. The defects that reached users came from what
they skip: which devices ebusd discovers on a real bus, the duplicate check of a real scan, the
requests ebusd itself sends, the clients on top. The bench runs whole installations instead: a
simulated bus, the release, stock or fork ebusd, and optionally the MQTT bridge.

```sh
scripts/bench.sh out/release/weishaupt-ebusd-config-X.Y.Z.tar.gz     # stock and fork ebusd
scripts/bench.py <archive or tree> --ebusd stock --profile wtc-ob-alone --logs out/bench
scripts/bench.py <archive> --ebusd stock --ebusd fork --jobs 4       # both builds, one pool
scripts/bench.py <archive> --bridge ~/dev/weishaupt2mqtt              # + bridge and Mosquitto
BENCH=1 scripts/integrate.sh                                          # the runs the change reaches
BENCH=full scripts/integrate.sh                                       # every run, on out/cfg
```

The checks of `scripts/check.sh` have a result cache of their own, on the same rule (`docs/check.md`).

`scripts/release.sh` runs `scripts/bench.sh` on the English archive last, always the full bench;
a failure there means the archives are not to be published (`BENCH=0` skips it, for a trial
build only). It needs Docker; the bridge stage needs `mosquitto` and a checkout of the bridge
with its `.venv`. Nothing is sent to a real bus or broker (rule 7): the adapter is a TCP server
on the loopback interface, ebusd runs in a container, Mosquitto on a loopback port.

Each run removes its container when it ends, also when the bench is stopped (SIGTERM, SIGHUP).
A run killed outright (SIGKILL) cannot clean up: its container carries the label
`weishaupt-bench.started` (the start time), and the next bench removes the labelled containers
older than 6 hours. Younger ones may belong to a run of another session and are left alone.
Every container also carries `weishaupt-bench.session` (one value per `bench.py` invocation):
when the bench ends or is stopped, it removes the containers of its own session, never another's.

## Speed: parallel runs, cache, selection, settle

A full bench is 15 profiles, 24 runs, on two builds: 48 runs, each a whole ebusd start, scan and
read-out at the bus's real 2400 baud (the three test-site runs read 700 to 860 messages each).
Run one after the other this took about 20 minutes per build pair. What makes it shorter, without
any check less:

- **Parallel runs.** One job per (build, profile, run), in a pool of worker processes
  (`--jobs`, `BENCH_JOBS`; default half the processors, at most 6), both builds in one pool
  (`--ebusd` given twice; `scripts/bench.sh` does). Each simulated bus is in its own process, so
  that its timing (SYN every 40 ms, the bus released after 300 ms) shares no interpreter lock with
  another's. Each run has its own adapter port (chosen by the system) and its own ebusd container
  (unique name, command port published by Docker on a free loopback port), so a concurrent bench
  of another session cannot clash with it. The longest runs (most reads) start first. Each run
  prints its line when it ends (with its duration), then its problems; the scan retries stay
  inside the run, as before; the JSON lists the runs in a fixed order (build, profile, run). Log
  files of `--logs` carry the build (`<profile>-<run>-<build>-bus.log`).
- **Result cache** (`scripts/bench_cache.py`, under `out/bench-cache/`, `BENCH_CACHE_DIR`). The key
  of a run: the CSV tree under test (path and content of every `*.csv`, the lot folder as
  `kromschroeder/`, so that `out/cfg` and the archive made from it hash the same), the profile
  file and the run's index in it, `evidence/fixtures.toml`, the ebusd build (stock: the image ID;
  fork: the binary's hash and the Debian image's ID) and the bench code (`bench.py`, `busim.py`,
  `bench_cache.py`, `metadata.py`, `fixtures.py`). A run whose key passed before is not run again:
  its line ends `[cached: passed <time>, not run again]`, its JSON entry carries `cached` (key and
  time), the summary counts it. Only a run that passed is stored; a failed, skipped or bridge run
  never. `--no-cache` or `BENCH_CACHE=0` runs everything again (and stores what passes). With no
  image ID (the stock image not pulled yet) nothing of that build is cached.
- **Selection** (`--select affected`, `BENCH=1 scripts/integrate.sh`). For each run, the last tree
  it passed on (same key but the tree) is compared with the tree under test, file by file. A
  scan file (`<address>.….csv`, in any folder) added, removed or changed reaches the runs whose
  bus has that address: a device, its master, a sender or receiver of the profile's traffic, the
  slave of a sending master, the run's scan address, an address its checks name. Any other file
  (root files, templates, common files of the lot) reaches every run. A run no changed file
  reaches is skipped (`skip … not affected: …`, `skipped` in the JSON, counted apart from passed
  and cached); a run with no passing record of its own (new profile, new fixtures, new bench code,
  another build) runs. Selection reads only the cache: the release bench never selects.
  `scripts/release.sh` gets cached runs only where the same tree passed in full before, that is
  after `BENCH=full scripts/integrate.sh` on the same commit; after `BENCH=1` only the runs that ran.
- **Settle.** A run whose every expectation shows up (each address of `files` with a file, each of
  `scanned` identified by its manufacturer, the status held by the message named, or no status
  expectation) stops waiting once all of it is there and ebusd's addresses have not changed for
  5 s, no sooner than 5 s after the last first telegram of the profile's traffic (by then ebusd has
  seen every participant it will see and started their scans; never later than the 25 s minimum).
  A run that expects no file at some address, or no status holder (known limits, a WRSol
  identified with no file), keeps the 25 s minimum and the 15 s of quiet, so that a late load is
  still seen. `BENCH_EARLY_SETTLE=0` turns the early stop off. Runs whose status broadcast comes
  every 20 s still wait for the broadcast after their file loaded: the gain is mostly elsewhere.

## Pieces

| Piece | What it does |
|---|---|
| `scripts/busim.py` | Simulated eBUS adapter speaking ebusd's enhanced protocol over TCP (`--device=enh:…`), so stock `john30/ebusd:v26.1` and the fork connect unchanged. Behind it, the bus of a profile: AUTO-SYN, arbitration, echo, escaping, the slaves' ACK and answers, NAK and repeat on a bad CRC, the identification broadcasts that answer ebusd's inquiry of existence (`07 fe`), periodic telegrams of the other participants, faults per request. Derived from the add-on's end-to-end `fake_bus.py`. |
| `bench/profiles/*.toml` | One installation each: devices (slave address, identification answer, circuits whose fixtures answer, faults), periodic telegrams, and the runs with what each expects. |
| `scripts/bench.py` | Runner: per profile and run, starts the adapter and ebusd (scan mode of the run), waits until the scan settles, checks; `--json` writes the results. |
| `scripts/bench_bridge.py` | Bridge stage: the test site's profile, Mosquitto, the bridge of a checkout; a fresh start and two upgrade scenarios. |
| `scripts/bench.sh` | Both ebusd builds in one pool, for `release.sh` and `integrate.sh`. |
| `scripts/bench_cache.py` | Result cache and selection of affected runs (see "Speed"). |
| `tests/test_bench.py` | The simulator without ebusd: CRC and escaping, the enhanced framing, an identification answer, a NAK fault, an unknown request, the inquiry of existence; the profiles load and name no site; the cache key and what is stored, the selection rule, the early settle. |

**Where the answers come from.** Register and memory answers are the readings of
`evidence/fixtures.toml` of the circuits a profile gives a device (rule 3: each has its record),
never the release's built fixtures, so that the release is not checked against itself. The
release under test gives only the ID of each message, to find the reading by the request ebusd
puts on the bus. Identification answers are copied from the record named next to each in the
profile; where a record has only a scan result, the profile says the answer is composed.

## Checks of a run

- **Files.** The scan file ebusd loaded at each address the run names (`""`: none), read from
  `info` once the addresses and their files have not changed for 15 s (5 s for a run that stops
  early, see "Settle" above).
- **Scanned.** Each address of `scanned` must show an identification in `info`, from the
  manufacturer given (`"16" = "TEM"`): a file `""` passes also for a device ebusd never scanned.
- **No file cut short.** Any `error reading scan config file` line fails the run, with the line.
- **Reads.** Every message a profile can answer (one reading per message, the last of
  `fixtures.toml`), read by ebusd itself (`read -f -v`) and compared field by field with the
  record's `expect`, as `scripts/fixtures.py` does. ebusd is started with
  `--accesslevel=service` (from 4.1.0), so that the alternate paths, hidden from an
  installation's clients, are read as well ([hypotheses.md](hypotheses.md), "Alternate
  paths").
- **Finds.** Each `finds` entry of a run: an ebusd `find` query and the number of messages it
  must list (an `ERR` answer counts as none), for what a condition makes available or not.
- **Status broadcast.** The message that holds the status from `f1` (`find -d -p Status`), the
  one the run names and no other (`""`: none).
- **No ERR line.** Every error line of ebusd fails the run, unless the run lists it in
  `allowed_errors` (regular expressions, each with its reason in the profile).
- **Scan retries.** A run whose only fault is an expected file that ebusd's scan did not load
  (`address XX: no file loaded`, with at most its consequences: the status held by another
  message, ebusd's error lines about the scan of that address) is run again, twice at most.
  Seen intermittently on 2026-12-18 at `78`, `15` and `18` of three profiles, each loaded on a
  rerun. Each retry is a new run checked in full, printed with its cause (`retry … (1/2): scan
  missed the file at 78: …`) and counted (`scan retries` in the run's line, the summary and
  the JSON with `scan_retry_causes`); a file still missing after the second retry fails the
  run. A wrong file, a read, a cut file or any other error line is never retried.
- The requests the bus did not know are counted (`unmatched_requests` in the JSON, each with the
  nearest known request in the bus log of `--logs`).

## Profiles

| Profile | Equipment | Runs |
|---|---|---|
| `two-wtc-gb-manager-two-em` | 2 x WTC-GB (11.04), system manager, 2 x WCM-EM, WCM-FS room units: the test installation | `--scanconfig`: 9 files, ~700 reads, status by `ka/Status` |
| `wtc-ob-alone` | WTC-OB 35-B (05.20 / HW 51.03), no system manager | `--scanconfig`: nothing loads at `08` (known limit, asserted); `--scanconfig=08`: `08.w.ob.HW5103`, its reads, `ob/Status` |
| `four-wtc-gb-manager-seven-em` | 4 x WTC-GB (11.04), system manager, 7 x WCM-EM, WCM-FS room units: the test installation with boilers C, D and modules #4 to #8 at the vendor's addresses | `--scanconfig`: 16 files, ~860 reads, the new ones answering with the readings of `bc1`, `bc2`, `em3` |
| `wtc25a-0315-wrsol` | WTC 25-A (03.15), WRSol 2.0 (TEM), WCM-EM, WCM-FS, no system manager | `--scanconfig`: `08.w.ga315.SW0315`, room unit and module files, `ga315/Status`; at `15` the WRSol's `tem/15..wrsol.SW2522` (from 3.4.0; `15..sol` up to 3.6.x) and its seven reads |
| `wtc25a-0315-wrsol240-fc` | `wtc25a-0315-wrsol` with a WRSol 2.40 (software 2422) at `fc` in place of the 2.0 at `15`; composed (identification from the scan result and the vendor document) | `--scanconfig`: `fc` scanned as TEM and `tem/fc..wrsol.SW2422` loaded (from 3.7.0), no read answered (none on record) |
| `two-wtc-gb-one-damper` | 2 x WTC-GB (11.04), one without and one with a flue gas damper; those of the first composed | `--scanconfig`: 2 files; `InstallerParameters9` listed for the first boiler only |
| `two-wtc-gb-manager-two-em-wrsol-16` | the test installation plus a WRSol 2.0 at `16` (setting 7, inferred: `evidence/sol-identification.md`, "eBUS address") | `--scanconfig`: the 9 files of the test installation, the WRSol identified at `16` with no file, `ka/Status` |
| `wtc45a-1200-fs` | WTC 45-A (12.00 / HW 04.01), WCM-FS (master `30`), no system manager; third-party capture | `--scanconfig`: `08.w.ga12.SW1200`, `ga12/Status`; `35` not on record (timeout allowed) |
| `wtc60-1200-three-em` | WTC-60 (12.00 / HW 04.01), modules 72.03 at `51`, `52`, `53`, room units 27.26 at `75`, `f5`, module #4 also at `1c`, no system manager; third-party scan and log (`aghulas/weishaupt-ebus#18`) | `--scanconfig`: `08.w.ga12.SW1200`, `51.w.em2`, `52.w.em3`, `75.w.fs2`, `f5.w.fs3`, `ga12/Status`; `1c.w.fs4` with only the 11 messages of a module (`finds`), `53` not found (known limit); `--scanconfig=53`: `53.w.em4` |
| `wcm-fs-circuit-4` | a room unit WCM-FS 27.26 at `1c` (circuit 4), alone; composed | `--scanconfig=1c`: `1c.w.fs4` with its 173 messages (`finds`), the reads answered with the readings of `fs3` |
| `wtc32-0424-two-fs-em` | WTC 32 (04.24 / HW 04.00), two WCM-FS, WCM-EM, no system manager; third-party log | `--scanconfig`: upstream `08..hc` (no file for 04.24), `35.w.fs1`, `51.w.em2`, `75.w.fs2` from `70`'s broadcast; `broadcast/KaStatus` |
| `report-issue-9` | WTC-OB 18-B H-O (05.20 / HW 51.03), room-unit addresses `35` and `75` (27.30), WCM-EM at `51` (72.03), no system manager; the first installation report (`aghulas/weishaupt-ebus#9`), converted with a supplement: status from `f1` with the 35-B's bytes, a scan cycle of `00` assumed | `--scanconfig` (the add-on's): `08.w.ob.HW5103`, `35.w.fs1`, `51.w.em2`, `75.w.fs2`, 46 reads, `ob/Status` |
| `wtc-ob-5101-w4241-fs-em` | oil boiler 05.10 / HW 51.01, a Kromschröder `W` 42.41 / HW 51.00 at `15` and `f6`, room unit 27.30, `W` 72.03 at `75`; third-party log (forum msg1330261) | `--scanconfig`: upstream `08..hc` (no file for 51.01), `15.w.ka` for the 42.41 device (no software condition), `35.w.fs1`, `75.w.fs2`, `ka/Status`; `03` → `10` decodes as `ka/Boiler1Status` |
| `wtc15a-1200-em2305` | WTC 15-A 12.00 / HW 03.02, module 23.05 at `51`, room unit at `75`; third-party scan results and one status broadcast (msg1369309) | `--scanconfig`: only `f6` scanned, nothing loads (known limit: no traffic of the other masters on record); `--scanconfig=08`: `08.w.ga12.SW1200`, `ga12/Status`; `--scanconfig=51`: `51.w.em2` |
| `wtc-ow-0410-fs` | "WTC-OW 15-A" 04.10 / HW 50.00 (at `f6`), WCM-FS 27.26; third-party log (msg1329664) | `--scanconfig`: `35.w.fs1`, `f6` none, `broadcast/KaStatus` with phases 13, 14, 16; `08` not on record |
| `wtc25a-0216-two-fb-modules` | two remote controls WCM-FB 26.34 (HW 00.00) at `35`, `75`, modules 32.34 (HW 00.01) at `51`, `52`, `f5`; composed from third-party scan results (msg565978, msg566995) | `--scanconfig=<address>`: `35.w.fs1`, `75.w.fs2` with their 120 `Fb` hypotheses each (`finds`, hardware `0000`), `51.w.em2`; `f5.w.fs3` for the module at `f5` (known limit, `docs/file-layout-proposal.md`); no reads |
| `wtc15a-0306` | WTC 15-A (03.06 / HW 03.01), single boiler; third-party memory reads at `f6` beside the panel (`aghulas/weishaupt-ebus#5`), identification composed | `--scanconfig=08`: `08.w.ga306.SW0306` (from 4.0.0), its three reads answered at `f6` |
| `wtc32a-em-hcmode` | WTC 32-A, WCM-EM 2.1 at `51` (placeholder identification), WCM-FS; third-party log (msg1334012) | `--scanconfig`: `51.w.em2`; the `70` → `51` `50 14` exchange decodes with no error (3.0.0 refuses it: fails there) |
| `wrsol21-0201-at-06` | WRSol 2.1 (TEM, 02.01 / 65.21) at `06`, alone; third-party log (john30/ebusd-configuration#9) | `--scanconfig=06`: identified as TEM, no file |

Profile format: comments in the files. A device: `slave`, `ident` (the `07 04` answer, length byte
first), `circuits` (fixtures that answer; `bc3=bc1`: circuit `bc3` answered with the readings of
`bc1`, for an address with no reading of its own whose requests are the same), `evidence_only`
(only the readings of these records answer), `inquiry` (its master broadcasts its identification
after `07 fe`), `master` (default: slave − 5), `unmatched` (`silent`, `nak`, `badcrc`, `ff`: what
an unknown request gets), `answers` and `faults` (`request` as `pb sb nn data`). Traffic:
`fixture` (a passive reading, `circuit/Message`, optional `evidence`), `telegram`
(`qqzzpbsbnn…[/nn…]`) or `scan_cycle` (a master that asks every slave for its identification),
with `every` and `first` in seconds. `[[shared_store]]` (from 2026-12-19): `answers` answers the `registers` (regular expressions over the two register bytes of a `50 22` read, as on the bus) from the store of `store_of`, with its `evidence`; `scripts/metadata.py check` requires every such message to carry `shared_with` naming the message read at `store_of` from the same register, so that a client does not show two independent settings for one value (3.9.0 fails it on the six holiday dates of `fs2`). A run: `scan` (`""` or an address), `files`, `scanned`, `status`,
`allowed_errors`, `known_limit` (a field limitation the run asserts on purpose).

## What it catches that the per-piece checks did not

Established with the archives of `out/release/` (results in the hand-over of 2026-12-17):

- **WRSol file refused after a scan (3.2.1).** `wtc25a-0315-wrsol` fails on 3.2.1 with ebusd's own
  line, `tem/15..sol.SW2522.csv:3: ERR: duplicate entry`; passes on 3.2.2. `--checkconfig` never
  sees it (no duplicate check), and the fixtures loaded no `tem/` then (they do from 3.4.0).
- **Lone WTC-OB needs `--scanconfig=08`.** `wtc-ob-alone` reproduces it on a bus where nothing
  addresses `08` (an assumption of the profile: the installation on record got `08` scanned, by
  traffic its record does not give): ebusd never scans `08` with `--scanconfig`, and does with
  `--scanconfig=08`. `scancheck.py` injects the scan answer and cannot see discovery.
- **ebusd's own requests.** Every read is ebusd's `read`, not a raw telegram: a request ebusd builds
  differently from the recorded one gets no answer and the run lists it with the nearest known one.

## Installation reports

Every installation that sends a report (button *Prepare an installation report* of ha-weishaupt
2.2.0 and later, or `report_core.py` on its own) becomes a profile, so that it is replayed before
each release.

| Piece | What it does |
|---|---|
| `schemas/installation-report.schema.json` | The report as the integration (report 1, request list 1) and the stand-alone script write it; the bridge's raw part is the same. |
| `scripts/report_to_profile.py` | Report → `bench/profiles/<name>.toml`, `evidence/<name>.md` (the requests and answers on table rows, versions, what the report cannot say), new readings appended to `evidence/fixtures.toml` (reads through a definition, with the value the user's ebusd decoded). |
| `scripts/report_from_issue.py` | The link of the report attached to an issue (label `installation report`, the author's or the owner's last `.json` file). |
| `.github/workflows/report-to-bench.yml` | By hand, with an issue number: downloads the report, makes the profile against the latest definitions release, checks the new readings (`scripts/fixtures.py check` with the fork's ebusd), runs the bench with stock and fork ebusd, pushes `report/issue-<n>` and opens a **draft** pull request with the converter's and the bench's output; with the default `--assume scan-cycle` its title and first line say the traffic is assumed. No comment, no secret beyond the job's token. |
| `scripts/bench_report.py` | A report made on the bench: a profile, ebusd, and the integration's own `report_core.py` (`tests/data/reports/`). |

```sh
scripts/report_to_profile.py report.json --release <archive> --issue 12 --supplement s.toml
scripts/report_to_profile.py report.json --release <archive> --issue 12 --assume scan-cycle
```

**Untrusted data.** The report is parsed as JSON only, size-capped, checked against the schema,
and only the fields the converter needs are read, each against a strict pattern (addresses, hex,
four-digit versions, printable five-character IDs, known manufacturers, file and definition names,
field values). Free text (ebusd's errors, labels, a decoded text that is not values) is never
copied; what is dropped is listed by kind, not by value (rule 4). The workflow takes the issue
number as a checked input, passes every value through the environment, and runs no text of the
issue.

**What a report (version 1) gives**: the devices of ebusd's scan (manufacturer, ID, software,
hardware, circuits), the identification answer of each (through ebusd's scan message, also without
`--enablehex`), the reads of the request list with their raw answers, the files ebusd loaded
(integration only: the diagnostics), the versions. Identification answers missing from a report
are composed from the scan text (flagged: an ID byte the text does not show, such as the WTC 25-A's
`0f 00 0f b1`, cannot be recovered).

**What it cannot give, and what the converter does about it**:

- *The traffic of the other participants.* ebusd scans a slave only once it has seen it or its
  master: with no traffic, nothing loads under `--scanconfig`. The converter refuses to make a
  profile that leaves a reported device unreachable, and says so, unless a supplement gives the
  traffic and runs (each with its reason, written into the profile's header), or
  `--assume scan-cycle` (the workflow's default) assumes a master 00 that scans every device, so
  that every reported file is loaded. The status broadcast is then not checked, nor a discovery
  limit: a lone WTC-OB's report passes with it, where `wtc-ob-alone` asserts that `08` is not
  scanned. Whether the workflow should default to `none` instead (then a v1 report needs a
  supplement) is the owner's call.
- *The scan option of the user's ebusd.* Runs default to `--scanconfig`; a supplement adds others.
- *ebusd's error lines.* A run allows only what follows from the profile itself (an address
  scanned with no device there, a device the report shows without a file); any other line fails.
- *Bytes ebusd sent otherwise.* A read whose `sent` bytes differ from the list's is kept out (the
  answer belongs to ebusd's bytes), and so is a read whose definition in the release under test
  sends other bytes: both go to the reviewer.
- *Files of the add-on's folder.* The add-on loads the release from a folder of its own
  (`weishaupt2mqtt/`): a reported file absent from the release whose name is in the lot folder is
  expected there (with a note); any other stays for the reviewer.
- *Files of an older release.* A file the user's ebusd loaded that the release under test no
  longer has (the WRSol's `tem/` after 3.2.2) is expected as none, for the reviewer.
- Readings already on record are not repeated; `--link-evidence <record>` replays that record's
  readings too.

**Acceptance (2026-12-17).** Reports of the two hand-written profiles' installations, made by
ha-weishaupt 2.3.1's `report_core.py` against the bench (`tests/data/reports/`), with the
supplements of `tests/data/reports/` (the traffic those profiles assume) and the records linked:
on 3.2.3 the profiles give the same results as `wtc-ob-alone` and `wtc25a-0315-wrsol`, with stock
and fork ebusd (files per address, 33 and 3 reads, status `ob/Status` and `ga315/Status`, no
error, the known limit). The same report-made WTC 25-A profile fails on 3.2.1, stock and fork, with both
defects users met that day: the WRSol file (`tem/15..sol.SW2522.csv:3: duplicate entry`) and the 03.15
`SupplyMinTemp` / `OutsideTempCorrection` request one byte too long (no answer to ebusd's read).
With `--assume scan-cycle` the three sample reports (the integration's included) pass on 3.2.3.
The workflow's shell steps were run locally with `gh`, `curl` and the push stubbed (no `act`); its
first run on GitHub is untested: see below.

**Before the first run on GitHub**: the repository setting *Allow GitHub Actions to create and
approve pull requests* must be on, or `gh pr create` is refused; a pull request opened with the
job's token starts no other workflow (`ci.yml` runs once the PR is updated by hand, or re-run);
whether `user-attachments` files of a public repository download without a session is not
verified (no report has been attached yet).

## Report version 2 (design, not built)

What the report must add so that a whole installation can be replayed without a supplement:

1. **A short passive listen.** Who talks to whom, which masters inquire: ebusd's `grab result all`
   at the end of the report (ebusd collects while the requests are sent, two to three minutes),
   giving each telegram seen with its count, and the masters of `info` in the raw part. Converted:
   each periodic telegram a `[[traffic]]` `telegram` (period = listen time / count), a master seen
   sending `07 04` to the slaves a `scan_cycle`, the broadcast from `f1` the run's status. To check
   on a real ebusd first: whether grabbing is on by default, and whether turning it on and off
   again is a change the report may make.
2. **ebusd's load result per address and its error lines.** The files per address in the raw
   part (the bridge's report has no diagnostics), the scan option and `--enablehex` ebusd runs
   with, and ebusd's own error lines since its start (`[… error]` and `ERR` lines, the
   `scan config` and `error reading scan config file` lines first), scrubbed of addresses and
   host names. Converted: the runs' scan option; the error lines into the record, and the expected
   files where ebusd refused one (for the reviewer: an error of the user's release is what the
   bench should catch on the next one).
3. **The schema version.** `report_version: 2` in both forms (the stand-alone one has none today),
   `raw.list_version` unchanged while the request list is; the converter keeps reading version 1.

Two defects of `report_core.py` 2.3.1 seen on the bench, for the same change: the identification
goes through ebusd's scan message, whose name is empty, so `read -f -c scan.08 ` returns ebusd's
usage text as `decoded` (the bytes from `find -h` are right); and `raw_reads` stays `not needed`
when ebusd takes `hex` but every `hex` request gets another error (no answer).

Minimal changes per repository (for the main session to plan; nothing is changed yet):

| Repository | Change |
|---|---|
| `report_core.py` (ha-weishaupt, byte-identical copy in weishaupt2mqtt) | `grab result all` after the requests (and `grab enable` before them if it is off), parsed into `raw.listen` (`telegram`, `count`, `seconds`); `raw.masters` from `info`; `files` per device; no `read -f` for a definition with an empty name; `raw_reads` "enabled" once ebusd took a `hex` request; `TcpEbusd` admits `grab`; `REPORT_VERSION = 2` in `standalone()`. |
| ha-weishaupt (`report.py`) | `report_version: 2`; `ebusd.options` (scan option, `--enablehex`) and `ebusd.errors` (filtered error lines) where ebusd is a Home Assistant add-on, through the Supervisor (add-on info and logs), else absent. |
| weishaupt2mqtt (bridge, add-on `run.sh`) | ebusd's log to a file the bridge reads (a ring of lines); the bridge adds `ebusd.options` (the arguments it started ebusd with) and `ebusd.errors` to its `report` answer. |
| weishaupt-ebus | Schema version 2 beside 1; the converter reads `listen` into traffic, the options into runs, the errors into the record; a test per new part. |

## Not yet

- **Bridge upgrade.** Both upgrade scenarios fail on bridge 0.3.0 (main `44b73b8`): the state file
  an older version left beats the add-on option, and a retained `bridge/config/set` with writes on
  is applied at the start (`docs/mqtt-contract.md` says clients publish it unretained; the bridge
  does not refuse a retained one). They turn green with the bridge's write-guard fix, if it covers
  both paths.
- **Home Assistant integration stage.** `pytest-homeassistant` in `~/dev/ha-weishaupt` already
  replays ebusd captures; the next stage records the bench's ebusd answers (or the bridge's MQTT
  topics) and feeds them to the integration's tests. Not built.
- **Client CI.** The bench runs locally (Docker). The bridge and add-on
  repositories could run the bridge stage on their pull requests against the latest release.
- **Timing and noise faults.** Answers come at once; a profile cannot yet delay an answer, drop
  symbols mid-telegram or lose arbitration.
