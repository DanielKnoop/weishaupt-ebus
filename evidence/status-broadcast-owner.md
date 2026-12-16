# Who decodes the status broadcast from 0xf1, and the system manager file cut short

## What

Several lot files define a passive message for the same telegram: the status `50 0a` that
0xf1 broadcasts to 0xfe.

| Message | File | Sent by, on the installations on record |
|---|---|---|
| `ka/Status` | `15.w.ka` | the system manager, under which it carries the manager's state |
| `ob/Status` | `08.w.ob.HW5103` (from 2.4.0) | a WTC-OB automat without manager |
| `ga12/Status`, `ga315/Status` | `08.w.ga12.SW1200`, `08.w.ga315.SW0315` (from 3.1.0) | a WTC-A automat, software 12.00 or 03.15, without manager |
| `KaStatus` | `broadcast.csv` (no fixed source) | any 0xf1 when none of the above is loaded |

The four messages with source 0xf1 have the same key in ebusd (source, target, ID). This record
says what ebusd does when two of them would be loaded together (a system manager and one of
those automats on one bus), what was changed for 3.1.0, and what a client can rely on.

Checked offline: no bus, nothing sent.

## How it was established

**ebusd's code** (ebusd 26.1, `src/lib/ebus/message.cpp`):

- `Message::createKey` builds the key of a passive message from its ID, its target and the
  master number of its source; `KaStatus` (no source) has another key than the four messages
  above, which share one.
- `MessageMap::add` refuses a message whose key is already loaded, unless the map was asked to
  take everything (`m_addAll`, which is how `--checkconfig` and `--scanconfig=off` load), or the
  loaded one is unavailable (a condition not met). On a refusal, the file being read stops at that
  line: the messages above it stay, the ones below are not loaded.
- `MessageMap::find` for a received passive telegram looks first for a message with that source,
  then for one without: where one of the four is loaded, it gets the telegram, and `KaStatus`
  stays empty.

**Runs.** The 3.1.0 candidate archive (English, fork branch `next-310` before the change below)
was loaded in a stock ebusd 26.1 (`john30/ebusd:v26.1`) and in the build `v26.1-weishaupt.2`,
each in Docker, with `--scanconfig -d /dev/null --inject`. The scan answers were injected as
received (`ff<ZZ>070400/<answer>`), then `ebusctl info` and `ebusctl find -c ka` were read. Both
builds gave the same lines.

| Scan answers injected | Files loaded | Messages of `ka` |
|---|---|---|
| `15` `W ;3000;0301`, `08` `W ;1104;0501` (WTC-GB) | `08.w.bc1.SW1104`, `15.w.ka` | 51 |
| `15`, `08` `W ;0315;0301` (WTC-A) | `08.w.ga315.SW0315`; `15.w.ka`: `error reading scan config file … 15.w.ka.csv:9: ERR: duplicate entry, duplicate ID` | 4 |
| `15`, `08` `W-;1200;0401` (WTC-A) | `08.w.ga12.SW1200`; `15.w.ka` cut at line 9, same error | 4 |
| `15`, `08` `W#;0520;5103` (WTC-OB) | `08.w.ob.HW5103`; `15.w.ka` cut at line 9, same error | 4 |
| `08` `W ;0315;0301` alone | `08.w.ga315.SW0315` | – |

The order of the answers did not matter: ebusd loaded the file of `08` first each time, then the
one of `15`. Line 9 of `15.w.ka.csv` was `ka/Status`; the 4 messages above it
(`Boiler1Status`, `Boiler1Power`, `Boiler2Status`, `Boiler2Power`) loaded, the other 47 did not.

**So, up to the 3.1.0 candidate:** on a bus with a system manager and a WTC-OB automat (from
2.4.0), or a WTC-A automat with software 12.00 or 03.15 (3.1.0 candidate), the manager's file was
cut to 4 messages, and the f1 status (the manager's) was decoded as `ob/Status` or `ga*/Status`,
with the meaning of the boiler's automat. No check saw it: `--checkconfig` and the fixtures load
with `--scanconfig=off`, where ebusd does not refuse duplicates.

**Change in 3.1.0** (fork commit "the status broadcast of the system manager is the last message
of its file"): `ka/Status` is the last message of `15.w.ka`, definition unchanged. The same runs
on a copy of the archive with that line moved last: `15.w.ka.csv:71: ERR: duplicate entry`, 50
of the 51 messages of `ka` loaded, only `ka/Status` refused. The WTC-GB case is unchanged (51).

**Check added.** `scripts/scancheck.py`, run by `scripts/check.sh` (step 5, local mode): for
every combination of the lot files that share an address, it injects one scan answer per
address, built from the file names (`Kromschroeder`, `W`, software and hardware of the name),
and fails when a file is not loaded for its own answer or is cut short, except a refusal on the
last line of its file listed as known (`15.w.ka.csv`, `Status`). On the tree before the change
it reported the three cut files above; after it, it passes with the known refusal.

## What a client can rely on (3.1.0)

| Installation | The f1 status `50 0a` is | Empty |
|---|---|---|
| System manager, boilers WTC-GB (`bc1`, `bc2`) | `ka/Status`, the manager's state | `KaStatus` |
| No manager, WTC-A 12.00 / 03.15 | `ga12/Status` / `ga315/Status` | `KaStatus` |
| No manager, WTC-OB (hardware 5103) | `ob/Status` | `KaStatus` |
| No manager, another boiler (`08..hc` or `bc1`) | `KaStatus` | – |
| System manager and a WTC-A 12.00 / 03.15 or WTC-OB | `ga12/Status`, `ga315/Status` or `ob/Status`, though the sender is the manager: decoded with the boiler's meaning | `ka/Status` (not loaded), `KaStatus` |

## Not done, proposed

- **A status that belongs to one file only** (proposal B): a condition on `Status` of the boiler
  files that makes them unavailable when a system manager answers the scan would let `ka/Status`
  load (ebusd skips an unavailable message in its duplicate check). Whether an ebusd condition
  can test that a scan answer is absent is not known; not tried.
- **`08..hc`**: upstream's Wolf file, loaded at `08` for any automat software without a file of
  its own. The definitions cannot narrow that; see the companion contract for what a client can
  do.

## Equipment

None: ebusd in Docker without a bus, scan answers built from the file names and from the scan
answers on record ([bc-automat-software.md](bc-automat-software.md),
[wtc-ob-third-party-reads.md](wtc-ob-third-party-reads.md),
[wtc25a-sw0315-third-party-reads.md](wtc25a-sw0315-third-party-reads.md)). The answer of the
system manager (`W`, software 3000) is made up: `15.w.ka` has no software condition.

## Date

2026-12-16.

## Not verified

- No installation with a system manager and a WTC-A or WTC-OB automat is on record: whether such
  an automat still broadcasts its own status from another address there, and what the manager's
  status means when decoded with the boiler's layout, is not known.
- The telegram itself was not injected after the scan load (ebusd runs the injected commands
  before it loads the scan files); who gets it follows from `MessageMap::find`, read in the
  code, and from the fixtures, which load with `--scanconfig=off`.
