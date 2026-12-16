# Who decodes the status broadcast from 0xf1, and the system manager file cut short

## What

Several lot files define a passive message for the same telegram: the status `50 0a` that
0xf1 broadcasts to 0xfe.

| Message | File | Sent by, on the installations on record |
|---|---|---|
| `ka/Status` | `15.w.ka` up to 3.1.2, `broadcast` from 3.2.0 | the system manager, under which it carries the manager's state |
| `ob/Status` | `08.w.ob.HW5103` (from 2.4.0) | a WTC-OB automat without manager |
| `ga12/Status`, `ga315/Status` | `08.w.ga12.SW1200`, `08.w.ga315.SW0315` (from 3.1.0) | a WTC-A automat, software 12.00 or 03.15, without manager |
| `KaStatus` | `broadcast.csv` (no fixed source) | any 0xf1 when none of the above is loaded |

The four messages with source 0xf1 have the same key in ebusd (source, target, ID). This record
says what ebusd does when two of them would be loaded together (a system manager and one of
those automats on one bus), what was changed for 3.1.0 (option A) and for 3.2.0 (proposal B), and
what a client can rely on.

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

## Proposal B, for 3.2.0

**What an ebusd condition can test** (ebusd 26.1, `src/lib/ebus/message.cpp`:
`Condition::create`, `SimpleCondition::resolve`, `isTrue`, `checkValue`; `src/ebusd/scan.cpp`).
A condition names a message, or the scan answer of an address, and optionally values of one of
its fields; several conditions on one row must all hold. It holds only once that message has
data: a condition on the scan answer of 15 is false wherever 15 never answered, whatever its
values. There is no negation, so "no system manager answered" cannot be written. The proposal of
3.1.0 (make the boiler files' `Status` unavailable under a manager) is therefore not possible as
stated.

**What can be written instead.** Three facts of the same code:

- `MessageMap::add` refuses a message whose key is taken only when the new message or the one
  already loaded and available is unconditional (`!conditional || !other->isConditional()`):
  two conditional messages with one key are both kept.
- A received telegram goes to the first available message of its key, in the order the
  messages were added (`getFirstAvailable`, `findByKeyOf`).
- After a scan, ebusd reads the common files of a manufacturer folder (any file not named
  `ZZ.…`, here `kromschroeder/broadcast.csv`) just before the first scan file of that folder
  (`ScanHelper::loadScanConfigFile`, log line "read common config file"), and resolves the
  conditions after each file it loads (`executeInstructions`).

So `ka/Status` moves to the broadcast file, with the condition that 15 answered the scan with
manufacturer 0x50 (Kromschroeder): `[id_15_mf=80]`. It is added before any boiler file's
`Status` and takes the telegram wherever the manager answered. The `Status` of the three boiler
files gets the condition that 08 answered with manufacturer 0x50, `[id_08_mf=80]`: it holds
wherever such a file is loaded (the file is selected by that answer), and it makes the message
conditional, so that ebusd keeps it next to `ka/Status` in either load order. Field layouts,
names and comments are unchanged; the TypeSpec writes the conditions with `@conditionExt(Id.Id.mf,
0x15, "80")` and `@conditionExt(Id.Id.mf, 0x08, "80")`.

**Runs.** The compiled tree of fork branch `defs-propb-status` (English) was loaded in a stock
ebusd 26.1 (`john30/ebusd:v26.1`) in Docker, `--scanconfig -d /dev/null --enablehex --inject`
with the scan answers below (`ff<ZZ>070400/0a505720202020<SW><HW>`). Once the files were loaded,
`ebusctl inject f1fe500a0d010000420054ff6c0009b30733/` fed one status broadcast (the WTC-OB
telegram of [wtc-ob-third-party-reads.md](wtc-ob-third-party-reads.md)), then `ebusctl find -d
-e Status`, `info` and `read -c ka Status` were read.

| Scan answers injected | Files loaded | Refused | The broadcast went to |
|---|---|---|---|
| `15` (SW 3000), `08` WTC-OB (HW 5103) | `08.w.ob.HW5103`, `15.w.ka` | none | `ka/Status` |
| `08` WTC-OB alone | `08.w.ob.HW5103` | none | `ob/Status` |
| `15`, `08` WTC-A (SW 1200) | `08.w.ga12.SW1200`, `15.w.ka` | none | `ka/Status` |
| `08` WTC-A (SW 1200) alone | `08.w.ga12.SW1200` | none | `ga12/Status` |
| `15`, `08` WTC-A (SW 0315) | `08.w.ga315.SW0315`, `15.w.ka` | none | `ka/Status` |
| `08` WTC-A (SW 0315) alone | `08.w.ga315.SW0315` | none | `ga315/Status` |
| `15`, `08` WTC-GB (SW 1104) | `08.w.bc1.SW1104`, `15.w.ka` | none | `ka/Status` |
| `08` WTC-GB alone | `08.w.bc1.SW1104` | none | `KaStatus` |
| `15`, a device of another manufacturer (0xb5) at `15`, `08` WTC-OB | `08.w.ob.HW5103` | none | `ob/Status` |

`ka` had all its messages wherever 15 answered (the 51 of `15.w.ka` and `Status`). Without a
manager, `find -c ka` answered "element not found": the unavailable `ka/Status` is listed only
with `find -a` ("message not available due to condition").

**Load order.** ebusd scans the addresses it has seen, in ascending order, so a boiler that
shows itself on the bus after the manager has its file loaded after `15.w.ka`. That order was
run by giving a copy of the WTC-OB file the address 18 (`18.w.ob.HW5103`, its condition on 18),
loaded after 15:

| Variant | Result |
|---|---|
| Boiler `Status` unconditional (as up to 3.1.2) | `18.w.ob.HW5103.csv:17: ERR: duplicate entry`: the boiler file cut at its `Status`, and `info` lists no file loaded for 18 |
| Boiler `Status` unconditional, moved last | refused on the last line only, `info` still lists no file loaded for 18 |
| Boiler `Status` conditional (3.2.0) | both files loaded, no refusal; the broadcast went to `ka/Status`; with 18 alone to `ob/Status` |

The condition on the boiler files is what keeps them whole in that order; it is not a test of
anything else.

**A manufacturer test, not a "seen" test.** The value `80` (0x50) keeps a device of another
manufacturer answering at 15 from making `ka/Status` available (last row of the first table). A
string value would depend on ebusd's spelling of the manufacturer (`Kromschroeder`), which
differs from the name in the TypeSpec library (`Kromschröder`).

**Checks.** `scripts/scancheck.py` now runs every combination of the lot files that share an
address with and without the system manager (8 runs), injects the status broadcast after the
load and fails when it does not go to the manager's `Status` where the manager answered, else to
the `Status` of the automat's file, else to `KaStatus`; every refusal is a failure (no refusal is
accepted as known any more). On the 3.1.0 archive it reports the three cut files and, for the
same three installations, the broadcast decoded as `ob/Status`, `ga12/Status` or `ga315/Status`
instead of `ka/Status`; on the 3.2.0 tree it passes. `--checkconfig` (stock and extension
build) counts 1207 messages, one more than 3.1.2: `scan.08`, the scan message ebusd derives for
the condition on 08. The full `--dumpconfig=csv` of both archives differs only in the four
`Status` rows (now conditional), that `scan.08`, and `sol/Id` of the TEM solar controller at 15
dumped with poll priority 5: with every file added, that message answers the scan key at 15, so
the condition on 15 marks it; ebusd does not add an unnamed (scan) condition's message to the
poll list, and in scan mode the file of a TEM controller is only loaded where 15 is not a
Kromschroeder device. `scripts/fixtures.py` loads with `--scanconfig=off
--inject=stop`, where ebusd resolves no condition; it now applies the conditions of the lot to
the files of each set as a scan would (a row kept without its conditions where the address
answered, left out otherwise; a boiler file's `Status` left out where `ka/Status` is kept), and
every reading of `Status` decodes as before.

**Note for ebusd without a scan.** With `--scanconfig=off` (all files loaded from the
configuration path) ebusd resolves the conditions in its main loop once the bus has a signal, and
the scan answers stay empty unless a scan is made: `ka/Status` and the boilers' `Status` are then
unavailable and `KaStatus` decodes the broadcast. Such a setup is not what the lot is made for
(several files at 08 would load at once).

## What a client can rely on (3.2.0)

| Installation | The f1 status `50 0a` is | Empty |
|---|---|---|
| System manager, any automat at 08 (WTC-GB, WTC-OB, WTC-A 12.00 / 03.15, or one without a file) | `ka/Status`, the manager's state | the boiler's `Status` where its file has one, `KaStatus` |
| No manager, WTC-A 12.00 / 03.15 | `ga12/Status` / `ga315/Status` | `KaStatus` |
| No manager, WTC-OB (hardware 5103) | `ob/Status` | `KaStatus` |
| No manager, another boiler (`08..hc` or `bc1`) | `KaStatus` | – |

The message keeps its key `ka/Status`, its fields and its place in the metadata; ebusd loads the
whole of `15.w.ka` in every case. ebusd spells the circuit of this one message `Ka` (`find`
prints `Ka Status`): the TypeSpec emitter writes a circuit named in a row with a capital, and a
row of the broadcast file must name it. ebusd matches circuits without regard to case (`read -c
ka Status`), so a client that reads through ebusd's commands sees no change; a topic built from
ebusd's spelling (ebusd's own MQTT) reads `Ka/Status`. Checked on the 3.2.0 archive with stock
ebusd 26.1 in scan mode, a system manager at 15 and a WTC-OB at 08 answering, the telegram above
injected: `info` lists both files loaded, `find -f -c ka` lists `u,Ka,Status` with the `ka`
rows, `read -m 300 -c ka Status` and `-c Ka` return the decoded values, `read -m 300 -c ob
Status` returns "no data stored". The 3.1.2 archive, same run: `read -m 300 -c ka Status`
"element not found", the values under `ob/Status`.

Up to 3.1.0 (option A, `ka/Status` last in `15.w.ka`), the last row read: "System manager and a
WTC-A 12.00 / 03.15 or WTC-OB: `ga12/Status`, `ga315/Status` or `ob/Status`, though the sender is
the manager: decoded with the boiler's meaning; `ka/Status` not loaded".

## Not done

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

2026-12-16 (3.1.0 option A and 3.2.0 proposal B).

## Not verified

- No installation with a system manager and a WTC-A or WTC-OB automat is on record: whether such
  an automat still broadcasts its own status from another address there, and what the manager's
  status means when decoded with the boiler's layout, is not known.
- On a bus, the manager's file may load before or after a boiler's, and the scan of 15 may
  come before or after the first status broadcast: until ebusd has the manager's scan answer, the
  broadcast goes to the boiler's `Status` (or `KaStatus`). Both orders were run offline only.
- In the runs for 3.1.0 the telegram was not injected after the scan load (`--inject=stop` runs
  the injected commands before it loads the scan files); the 3.2.0 runs inject it afterwards
  through `ebusctl inject`.
