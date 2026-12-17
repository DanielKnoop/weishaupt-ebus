# Test bench: installations we do not have, run end to end

The per-piece checks (`--checkconfig`, the fixtures, `scripts/scancheck.py`) load the definitions
without a bus, with every scan answer injected. The defects that reached users came from what
they skip: which devices ebusd discovers on a real bus, the duplicate check of a real scan, the
requests ebusd itself sends, the clients on top. The bench runs whole installations instead: a
simulated bus, the release, stock or fork ebusd, and optionally the MQTT bridge.

```sh
scripts/bench.sh out/release/weishaupt-ebusd-config-X.Y.Z.tar.gz     # stock and fork ebusd
scripts/bench.py <archive or tree> --ebusd stock --profile wtc-ob-alone --logs out/bench
scripts/bench.py <archive> --bridge ~/dev/weishaupt2mqtt              # + bridge and Mosquitto
BENCH=1 scripts/integrate.sh                                          # after the checks, on out/cfg
```

`scripts/release.sh` runs `scripts/bench.sh` on the English archive last; a failure there means
the archives are not to be published (`BENCH=0` skips it, for a trial build only). It needs
Docker; the bridge stage needs `mosquitto` and a checkout of the bridge with its `.venv`.
Nothing is sent to a real bus or broker (rule 7): the adapter is a TCP server on the loopback
interface, ebusd runs in a container, Mosquitto on a loopback port.

## Pieces

| Piece | What it does |
|---|---|
| `scripts/busim.py` | Simulated eBUS adapter speaking ebusd's enhanced protocol over TCP (`--device=enh:…`), so stock `john30/ebusd:v26.1` and the fork connect unchanged. Behind it, the bus of a profile: AUTO-SYN, arbitration, echo, escaping, the slaves' ACK and answers, NAK and repeat on a bad CRC, the identification broadcasts that answer ebusd's inquiry of existence (`07 fe`), periodic telegrams of the other participants, faults per request. Derived from the add-on's end-to-end `fake_bus.py`. |
| `bench/profiles/*.toml` | One installation each: devices (slave address, identification answer, circuits whose fixtures answer, faults), periodic telegrams, and the runs with what each expects. |
| `scripts/bench.py` | Runner: per profile and run, starts the adapter and ebusd (scan mode of the run), waits until the scan settles, checks; `--json` writes the results. |
| `scripts/bench_bridge.py` | Bridge stage: the test site's profile, Mosquitto, the bridge of a checkout; a fresh start and two upgrade scenarios. |
| `scripts/bench.sh` | Both ebusd builds, for `release.sh` and `integrate.sh`. |
| `tests/test_bench.py` | The simulator without ebusd: CRC and escaping, the enhanced framing, an identification answer, a NAK fault, an unknown request, the inquiry of existence; the profiles load and name no site. |

**Where the answers come from.** Register and memory answers are the readings of
`evidence/fixtures.toml` of the circuits a profile gives a device (rule 3: each has its record),
never the release's built fixtures, so that the release is not checked against itself. The
release under test gives only the ID of each message, to find the reading by the request ebusd
puts on the bus. Identification answers are copied from the record named next to each in the
profile; where a record has only a scan result, the profile says the answer is composed.

## Checks of a run

- **Files.** The scan file ebusd loaded at each address the run names (`""`: none), read from
  `info` once the addresses and their files have not changed for 15 s.
- **No file cut short.** Any `error reading scan config file` line fails the run, with the line.
- **Reads.** Every message a profile can answer (one reading per message, the last of
  `fixtures.toml`), read by ebusd itself (`read -f -v`) and compared field by field with the
  record's `expect`, as `scripts/fixtures.py` does.
- **Status broadcast.** The message that holds the status from `f1` (`find -d -p Status`), the
  one the run names and no other (`""`: none).
- **No ERR line.** Every error line of ebusd fails the run, unless the run lists it in
  `allowed_errors` (regular expressions, each with its reason in the profile).
- The requests the bus did not know are counted (`unmatched_requests` in the JSON, each with the
  nearest known request in the bus log of `--logs`).

## Profiles

| Profile | Equipment | Runs |
|---|---|---|
| `two-wtc-gb-manager-two-em` | 2 x WTC-GB (11.04), system manager, 2 x WCM-EM, WCM-FS room units: the test installation | `--scanconfig`: 9 files, ~700 reads, status by `ka/Status` |
| `wtc-ob-alone` | WTC-OB 35-B (05.20 / HW 51.03), no system manager | `--scanconfig`: nothing loads at `08` (known limit, asserted); `--scanconfig=08`: `08.w.ob.HW5103`, its reads, `ob/Status` |
| `wtc25a-0315-wrsol` | WTC 25-A (03.15), WRSol 2.0 (TEM), WCM-EM, WCM-FS, no system manager | `--scanconfig`: `08.w.ga315.SW0315`, room unit and module files, `ga315/Status`; every file found for `15` loads whole |
| `wtc45a-1200-fs` | WTC 45-A (12.00 / HW 04.01), WCM-FS (master `30`), no system manager; third-party capture | `--scanconfig`: `08.w.ga12.SW1200`, `ga12/Status`; `35` not on record (timeout allowed) |
| `wtc32-0424-two-fs-em` | WTC 32 (04.24 / HW 04.00), two WCM-FS, WCM-EM, no system manager; third-party log | `--scanconfig`: upstream `08..hc` (no file for 04.24), `35.w.fs1`, `51.w.em2`, `75.w.fs2` from `70`'s broadcast; `broadcast/KaStatus` |

Profile format: comments in the files. A device: `slave`, `ident` (the `07 04` answer, length byte
first), `circuits` (fixtures that answer), `inquiry` (its master broadcasts its identification
after `07 fe`), `master` (default: slave − 5), `unmatched` (`silent`, `nak`, `badcrc`, `ff`: what
an unknown request gets), `answers` and `faults` (`request` as `pb sb nn data`). Traffic:
`fixture` (a passive reading, `circuit/Message`, optional `evidence`), `telegram`
(`qqzzpbsbnn…[/nn…]`) or `scan_cycle` (a master that asks every slave for its identification),
with `every` and `first` in seconds. A run: `scan` (`""` or an address), `files`, `status`,
`allowed_errors`, `known_limit` (a field limitation the run asserts on purpose).

## What it catches that the per-piece checks did not

Established with the archives of `out/release/` (results in the hand-over of 2026-12-17):

- **WRSol file refused after a scan (3.2.1).** `wtc25a-0315-wrsol` fails on 3.2.1 with ebusd's own
  line, `tem/15..sol.SW2522.csv:3: ERR: duplicate entry`; passes on 3.2.2. `--checkconfig` never
  sees it (no duplicate check), the fixtures load no `tem/`.
- **Lone WTC-OB needs `--scanconfig=08`.** `wtc-ob-alone` reproduces it on a bus where nothing
  addresses `08` (an assumption of the profile: the installation on record got `08` scanned, by
  traffic its record does not give): ebusd never scans `08` with `--scanconfig`, and does with
  `--scanconfig=08`. `scancheck.py` injects the scan answer and cannot see discovery.
- **ebusd's own requests.** Every read is ebusd's `read`, not a raw telegram: a request ebusd builds
  differently from the recorded one gets no answer and the run lists it with the nearest known one.

## Not yet

- **Bridge upgrade.** Both upgrade scenarios fail on bridge 0.3.0 (main `44b73b8`): the state file
  an older version left beats the add-on option, and a retained `bridge/config/set` with writes on
  is applied at the start (`docs/mqtt-contract.md` says clients publish it unretained; the bridge
  does not refuse a retained one). They turn green with the bridge's write-guard fix, if it covers
  both paths.
- **Home Assistant integration stage.** `pytest-homeassistant` in `~/dev/ha-weishaupt` already
  replays ebusd captures; the next stage records the bench's ebusd answers (or the bridge's MQTT
  topics) and feeds them to the integration's tests. Not built.
- **Installation reports as profiles.** The integration's installation report holds a user's raw
  reads with their requests: a converter to a profile (identification answers, `answers`) would
  add each reporting installation to the bench, with its own record under `evidence/`.
- **Client CI.** The bench runs locally (Docker, ~4 minutes per build). The bridge and add-on
  repositories could run the bridge stage on their pull requests against the latest release.
- **Timing and noise faults.** Answers come at once; a profile cannot yet delay an answer, drop
  symbols mid-telegram or lose arbitration.
