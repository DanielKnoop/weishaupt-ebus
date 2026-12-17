# Installation reports for the tests of `scripts/report_to_profile.py`

No user has attached a report yet (2026-12-17). These are made by the code that makes users'
reports, on installations the workbench has on record:

| File | Made by | Installation |
|---|---|---|
| `wtc-ob-nohex.json`, `wtc-ob-hex.json` | `scripts/bench_report.py` (bench profile `wtc-ob-alone`, run 2, `--scanconfig=08`), `report_core.py` of ha-weishaupt 2.3.1 run on its own; `-hex`: ebusd with `--enablehex` | WTC-OB 35-B, bytes of `evidence/wtc-ob-third-party-reads.md` |
| `wtc25a-nohex.json`, `wtc25a-hex.json` | as above, profile `wtc25a-0315-wrsol`, run 1 | WTC 25-A 03.15 with WRSol, bytes of `evidence/wtc25a-sw0315-third-party-reads.md` and `second-installation-ebus2mqtt.md` |
| `integration-nohex.json` | the integration's `async_prepare_report` in its own test harness (`tests/fake_ebusd.py` of ha-weishaupt 2.3.1): the integration's form, with summary and diagnostics | the fake ebusd of those tests (test installation), answers are the fake's |

`*.supplement.toml`: what those reports cannot give (traffic, runs), as the hand-written profiles
assume it.

`release-3.2.3/`: unmodified files of the definitions release 3.2.3 (the root `broadcast.csv` and
four files of `kromschroeder/`), the release the converter is tested against.

To make one again (Docker; ha-weishaupt's `report_core.py` copied into an empty folder):

```sh
scripts/bench_report.py <release archive> wtc-ob-alone <folder>/report_core.py --run 2 --output wtc-ob-nohex.json
```
