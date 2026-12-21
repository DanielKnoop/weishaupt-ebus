# Definition files by device family: what ebusd can separate, and a proposal

Status: proposal, 2026-12-18. Prototype on the local fork branch `file-layout` (one commit on
top of the 3.8.0 preparation, not pushed). The owner decides what goes into a release. Update
2026-12-21: from 4.0.0 the remote control WCM-FB has no file of its own; its hypotheses are in
`35.w.fs1` / `75.w.fs2` on a hardware condition ([typespec-decorators.md](typespec-decorators.md)).
The `HW0000` files below are the layout up to 4.0.0-rc.3.

Source: the vendor tool's bus scan ([vendor-tool-bus-scan.md](../evidence/vendor-tool-bus-scan.md),
workbench branch `vendor-tool-bus-scan`) and its register catalogue
([register-candidates.csv](../evidence/register-candidates.csv)).

## Résumé pour le propriétaire

- **ebusd ne voit que l'adresse, l'identifiant `w` et les numéros SW/HW exacts.** Les octets
  « type » et « configuration » qu'utilise l'outil Weishaupt ne lui parviennent pas : la chaîne
  d'identification s'arrête au premier octet `00`, qui suit le type sur tous les appareils
  connus. Un `SW` ou un `HW` dans le nom de fichier doit être égal à la valeur de l'appareil
  (pas de plage). Un HW `ff ff` est lu comme 65535 et ne peut figurer dans aucun nom de fichier.
- **Bonne nouvelle : les familles se ressemblent plus que la liste de l'outil ne le laisse
  croire.** D'après les propres tableaux de registres de l'outil, les FS 1.x utilisent les mêmes
  registres, types et facteurs que les FS 2.0 pour tout ce que nos fichiers `fs` définissent. Le
  module solaire WCM-SOL partage la partie eau chaude du manager. Les télécommandes FB partagent
  les consignes et les programmes. Charger « le mauvais fichier » donne donc surtout des valeurs
  manquantes, rarement des valeurs fausses.
- **Un vrai risque d'écriture : la télécommande FB (logiciel 26xx).** Elle charge `fs1`/`fs2`,
  avec toutes leurs écritures, alors qu'aucune lecture ni écriture n'a jamais été faite sur une
  télécommande. Certains de ces réglages ne figurent pas dans le formulaire « télécommande » de
  l'outil (année des vacances, niveau vacances, variante de régulation, limite hors-gel) ou y
  ont une autre échelle (avance à l'enclenchement). Or elle répond un HW `0000`, que les FS 2.0
  n'ont jamais : un fichier `35.w.fs1.HW0000` la sépare d'un coup, toutes versions confondues.
- **Prototype fait** sur la branche locale `file-layout` du fork : `35.w.fs1.HW0000` et
  `75.w.fs2.HW0000`, **en lecture seule**. Même circuit (`fs1`, `fs2`), donc aucun renommage
  pour les clients. Ils gardent seulement les messages dont le registre figure dans ce
  formulaire avec le même type et le même facteur (120 messages sur 165). Contrôles complets et
  banc d'essai au vert (ebusd d'origine et fork, 23 passages chacun), métadonnées de version
  identiques. Un nouveau profil de banc (deux télécommandes, trois modules) accompagne le
  commit du fork.
- **Effet sur l'intégration :** jusqu'à la 2.5.0, chez un propriétaire de télécommande, les
  messages retirés (45 pour `fs1`, 42 pour `fs2`) apparaîtraient « manquants », avec une
  réparation permanente et sans nettoyage des entités obsolètes (§3). La branche locale
  `file-keyed-subset` de l'intégration corrige cela : les métadonnées nomment le fichier réduit
  (`subset_files`), l'intégration ne lit plus ce qu'il laisse de côté, retire ces entités et
  n'ouvre pas de réparation. Aucune écriture n'est proposée : ebusd la refuse d'ailleurs avant
  d'émettre (vérifié sur le bus simulé). Aucun propriétaire connu n'utilise nos définitions avec
  une télécommande.
- **Pour le reste, je propose de ne rien changer** tant qu'un contributeur n'a pas fourni de
  lecture : FS 1.x, unité 8002 de pompe à chaleur, WCM-SOL (déjà décidé : option B), WTC-A 03.06,
  WTC-OB 04 contre 05. Chaque cas a son contact ou sa demande ci-dessous.
- **À décider :** intégrer ou non le prototype dans une version (3.8.0 ou la suivante). Si oui,
  il faut aussi décider pour le module à `f5`.

## 1. What ebusd can and cannot separate

### How ebusd picks a file

From the sources of the ebusd fork (`repos/ebusd`, v26.1 with the Weishaupt CRC):

- `src/ebusd/scan.cpp`, `ScanHelper::loadScanConfigFile`, lines 360–530. It reads the answer to
  `07 04` with the identification fields of `src/lib/ebus/data.cpp` (lines 1041–1044): the
  manufacturer `UCH`, the ID `STR:5`, the software and hardware `PIN`.
  - **ID.** `StringDataType::readSymbols` (`src/lib/ebus/datatype.cpp`, 173–216) stops at the
    first `00` and shows bytes below `0x20` as spaces. `scan.cpp` (416–424) then drops every
    character that is not a letter, digit or `_` and lowercases the rest.
  - **Software and hardware.** `PIN` is BCD, most significant byte first, with replacement
    `0xffff` (`datatype.cpp` 1295, 894–897). A byte `ff` anywhere gives 65535. An invalid BCD
    byte makes `scan.cpp` fall back to a hex value of more than 9999 (398–409).
- `src/lib/ebus/message.cpp`, `MessageMap::extractDefaultsFromFilename`, 2358–2440: the name is
  `ZZ.[ID.][circuit.][HWxxxx.][SWxxxx.]csv`, with four decimal digits after `SW` / `HW`.
- `scan.cpp` 452–489: a file is a candidate when its address is the device's and its `SW` /
  `HW`, when present, are equal to the device's. Its ID must equal the device's ID, or that ID
  less trailing digits. The score is 1 plus the length of the matched ID; **`SW` / `HW` add
  nothing to it**. At an equal score the longer file name wins (upstream relies on this for
  `vaillant/08.hmu.HW5103` beside `08.hmu`).

`guidelines.md` of `ebusd-configuration` says nothing about `SW` / `HW` or file selection.

### What that means for the bytes the tool uses

| Byte of the answer | Tool | ebusd |
|---|---|---|
| 1, first ID byte `57` | Weishaupt check | `w` |
| 2, type (`00`/`01` manager, `02` room unit, `03` module, `04` solar, `57` own controller at `f6`) | family | only `57` survives (as `w`, giving `wwst` at `f6`); the others are control characters, dropped |
| 3 | not used | `00` on every room unit, module and manager on record, so **it ends the ID** |
| 4, configuration (`00`, `08`, `18`, `48`) | circuits | never reached on those devices (after the `00`) |
| 5, variant | not traced | never reached on those devices |
| 6–7, software | family and version | `SWxxxx`, exact value only |
| 8–9, hardware | boiler generation and board | `HWxxxx`, exact value only; `ff` in either byte gives 65535, unusable |

A type or configuration byte could only count if it were a printable letter or digit before the
first `00`. No device on record has that, except the `f6` controllers (`WWST`).

### Observed: the file ebusd 26.1 loads today

Offline, one `--inject` per recorded answer, with the fork's ebusd binary (release
`v26.1-weishaupt.2`) and the tree of the 3.8.0 preparation (fork `8945928`). Nothing was sent on
a bus. Where the record gives only the scan result, the answer is composed (`W` and four spaces).

| Address | Device (answer) | File loaded | ebusd read |
|---|---|---|---|
| `35` | FS 2.0 2726 (raw) | `35.w.fs1` | SW2726, HW65535 |
| `35` | FS 1.x 9634 (raw, dnai92) | `35.w.fs1` | SW9634, HW65535 |
| `35` | remote control 2634 / 0000 | `35.w.fs1` | SW2634, HW0000 |
| `75` | remote control 2635 / 0000 | `75.w.fs2` | SW2635, HW0000 |
| `35` | remote control 2621 with an empty ID | none | ID "" matches no `w` file |
| `35` | heat-pump room unit 8002 (HW not on record, `ff ff` assumed) | `35.w.fs1` | SW8002 |
| `51` | module 7203 (raw) | `51.w.em2` | SW7203, HW65535 |
| `51` | module of a remote control 3234 / 0001 | `51.w.em2` | SW3234, HW0001 |
| `f5` | module 3234 answering at `f5` | `f5.w.fs3` | SW3234, HW0001 |
| `15` | system manager 6618 / ff 01 (raw) | `15.w.ka` | SW6618, HW65535 |
| `15` | `W` 4241 / 5100 (Tiff1112) | `15.w.ka` | SW4241, HW5100 |
| `15` | a solar module, type `04` (invented: no WCM-SOL on record) | `15.w.ka` | — |
| `08` | WTC-GB 11.04 / 05.01 (raw) | `08.w.bc1.SW1104` | |
| `08` | WTC-GB 10.03 / 05.01 (no record) | upstream `08..hc` | |
| `08` | WTC-A 03.15 / 03.01 (raw) | `08.w.ga315.SW0315` | |
| `08` | WTC-A 03.06 / 03.01 | upstream `08..hc` | |
| `08` | WTC-A 12.00 / 03.02 | `08.w.ga12.SW1200` | |
| `08` | WTC 32 04.24 / 04.00, WCM 02.16 / 01.01, oil WTO 04.10 / 50.00 | upstream `08..hc` | |
| `08` | WTC-OB 04.05 / 51.03 and 05.20 / 51.03 (raw) | `08.w.ob.HW5103` | |
| `08` | WTC-OB 05.10 / 51.01 | upstream `08..hc` | |

### The six cases of the task

| Family | Can `SW` / `HW` alone give it a file of its own? |
|---|---|
| FS 1.x (software 96xx, also 67xx / 66xx) against FS 2.0 | **Only per version.** Both answer hardware `ff ff` (65535). Software 9631, 9633, 9634 are on record, so one file per version is needed. An unlisted 96xx would still load the FS 2.0 file. |
| FB remote controls (26xx) and their modules (32xx) | **Yes, as a family.** Remote controls answer hardware `00 00`, their modules `00 01`. No FS 2.0 unit or module does (they answer `ff ff`). `HW0000` / `HW0001` cover every version. Remote controls with an empty ID (2621, 2633) match no `w` file, before and after. |
| Heat-pump room unit 8002 at `35` | **Yes, for that one version** (`SW8002`). Its hardware is not on record. |
| WCM-SOL at `15` against the KA | **No, not today.** Type `04` against `01` is lost, and no WCM-SOL identification is on record. A KA `15.w.ka.SW6618` would drop every other KA version (decided 2026-12-18: option B, no change). |
| WTC-A 03.xx on hardware 03.01 | **Yes**: `HW0301` covers 03.06 and 03.15, as the tool does (one symbol file `0003362` for all 03.xx). |
| WTC-OB 04 against 05 | **Only per version** (`SW0405`, `SW0520`, …). Both are on hardware 51.03. |

## 2. Proposal per family, ranked by risk of a wrong file on a real installation

"Wrong" is measured against the tool's own tables: for each message of our file, is its
register on the tool's form for that family, with the same type and factor? The tables are in
[register-candidates.csv](../evidence/register-candidates.csv). The comparison for the room-unit
families is in [remote-control-registers.md](../evidence/remote-control-registers.md). A write
to a register the device does not have, or has at another scale, ranks above a read.

| Rank | Family | What our file does there today | Proposal | Renames |
|---|---|---|---|---|
| 1 | **Remote control WCM-FB** at `35`, `75` (26xx, HW 0000) | `fs1` / `fs2`, with every write of the room unit (124 write lines in `fs1`, 17 in `fs2`), though no read or write on a remote control is on record. The settings and programs are on the FB form. Some written registers are not: the holiday years, `HolidayTempLevel`, `ControlVariation`, `FrostProtectionLimitTemp`; `SwitchOnRuntime` has factor 1/15 there (×15 min in ours). Five values are signed where the form is unsigned (one of them, `BoilerMCBoostTemp`, written). | **Narrow, new file under the same circuit, read only:** `35.w.fs1.HW0000`, `75.w.fs2.HW0000`, with only the messages the form shows with the same type and factor. Writes come back message by message once a remote control's answers are on record. **Prototyped.** | none: same circuit, same message names; release metadata unchanged |
| 2 | **Module answering at `f5`** (3234 / 0001, misc2000) | the room-unit file `f5.w.fs3`, with all its writes, on a module | Same mechanism: `f5.w.fs3.HW0001`, the subset confirmed by the module rows of the FB form. Or leave it, since the tool reads that module at `52`, not at `f5`. Ask a contributor (J0EK3R or misc2000) what `f5` answers. | none |
| 3 | **WTC-OB 04.xx** (0405 / 51.03, dnai92) | `08.w.ob.HW5103`, established on 05.20. Its memory reads use the `WH04370` layout, which matches on 05.20 except i11 / i21 ([wtc-ob-third-party-reads.md](../evidence/wtc-ob-third-party-reads.md)). | **Leave.** Narrowing to `SW0520` would take the file away from the 04.05 unit of a known contact, and the file is if anything closer to 04.xx. Ask dnai92 for a memory read of the `WH04370` block. | (narrowing would rename the file) |
| 4 | **Heat-pump room unit 8002** at `35` | `fs1`: 13 registers and the programs agree with the third-party reads. `0x028a` conflicts. The temperatures probably read `0x8000`. Its hardware is not on record: if it answers `00 00`, the prototype gives it the remote-control file (reads only). | **Leave** until telegrams are on record. Then a narrower `35.w.fs1.SW8002`, same circuit, as for the remote control. | none |
| 5 | **Solar module WCM-SOL** at `15` | `15.w.ka`: hot-water, legionella and buffer registers fit. Cascade registers are not on the SOL form. Two reads differ in sign or meaning (`HeatDemandTemp`, `ConfigStatus`). | **Leave** (decided 2026-12-18, option B). A future `15.w.wcmsol.SW<its software>` wins by length. Needs Tiff1112's raw `07 04` answer or another owner's scan. | none |
| 6 | **FS 1.x** (96xx) at `35` / `75` / `f5` | `fs1`/`fs2`/`fs3`: every register our files define is on the FS 1.x form with the same type and factor, except `VersionMajor` (409, not shown) | **Leave.** The file fits, by the tool's own table. Ask dnai92 (9634) to confirm a few reads. | none |
| 7 | **WTC-A 03.06** (03.01) | upstream `08..hc` (no Weishaupt file) | **Rename the file key** `08.w.ga315.SW0315` → `08.w.ga315.HW0301` once a 03.06 owner confirms the reads (the tool uses one symbol file for both). Same circuit. | file name only (as `08.w.bc1` → `08.w.bc1.SW1104` in 1.4.0) |
| 8 | **Module of a remote control** at `51`, `52` (3234 / 0001) | `em2` / `em3`: every setting they write is on the FB form with the same type and factor. Two flow reads are signed where the form is unsigned. | **Leave.** A `HW0001` file would only drop reads. | none |

Rejected:

- **Empty "guard" files** (a file with no messages that only blocks the wrong one). The
  TypeSpec emitter writes no CSV for a namespace without messages (`csv_emitter.js`, `sourceFile`:
  `shouldEmit = false`). A new circuit (`fb1`) would also need a device, menus and labels in
  four languages. It would remove the values that do fit.
- **Conditions on the scan's software in every message** (`@conditionExt(Id.Id.sw, …)`, as
  `ga12/Status` does for the manufacturer). This would cover a software range without one file
  per version. But it changes every line of `fs1`–`fs3` and `em1`–`em8`, and it leaves the
  messages listed but unavailable for clients. Keep it in reserve for FS 1.x if its reads ever
  differ.
- **Narrowing the generic files** (`35.w.fs1` → `35.w.fs1.SW2726` …). Every FS 2.0 version not
  on record (only 2724, 2726, 2730 are) would lose its file.

## 3. Effects

### Bench profiles (`bench/profiles/`)

| Profile | Effect of the prototype |
|---|---|
| every existing profile | none: all room units and modules there answer hardware `ff ff`, so they keep `fs1`/`fs2`/`fs3`/`em*` |
| `wtc25a-0216-two-fb-modules` (new) | two remote controls (2634 / 00 00) at `35`, `75` and modules (3234 / 00 01) at `51`, `52`, `f5`, composed from misc2000's scan results. Asserts `35.w.fs1.HW0000`, `75.w.fs2.HW0000`, `51.w.em2`. It also asserts `f5.w.fs3` as a known limit (rank 2). No reads: none on record. |

`scripts/scancheck.py` now answers hardware `ff ff`, the FS 2.0 answer, for a file without
`HW` in its name, instead of `00 00`. Otherwise the remote-control file would take the scan
answer built for `35.w.fs1`.

### Clients

- **Circuits and message names: unchanged.** The new files carry the circuits `fs1` and `fs2`
  (empty circuit column, circuit from the file name, as `tem/fc..wrsol.SW2422`). Their messages
  have the same names and definitions as in `35.w.fs1` / `75.w.fs2`. Every line is copied, and
  the metadata check accepts a second file of a message only when it defines it the same way.
- **Metadata.** `devices` and `messages` are unchanged: the release metadata built from the
  `rel-380` and the `file-layout` trees differ only by a new top-level key, `subset_files`
  (`35.w.fs1.HW0000` and `75.w.fs2.HW0000`, each with the 120 names it `holds` and the empty
  list it `writes`; companion contract, "A file that holds part of its circuit"). A top-level
  key, because the integration and the bridge build each device's circuit entry with all its
  keys (`Circuit(**c)`): a new key there would stop them building the model. They ignore an
  unknown top-level key. `scripts/metadata.py` also puts a file keyed by `SW`/`HW` after the
  file of its circuit without a key; without that, `HW0000` (sorted before `fs1.csv` by name)
  would have become the messages' file and the check would have refused the write lines of
  `35.w.fs1`. Neither the bridge nor the integration keys anything on `file`. Both take the
  circuit from the loaded file name as its third part (`loaded_circuits` in the bridge's
  `model.py`) or from ebusd's circuit list (the integration's `hub.py`), so
  `35.w.fs1.HW0000.csv` counts as `fs1`.
- **On a remote control** (no owner known to use one with these definitions): the dropped
  messages disappear: the outside, room and flow readings, the clock, the fault log, the
  holiday years and the lead time.
  - Integration (`ha-weishaupt`) up to 2.5.0: `model.compare` lists the dropped messages as
    `missing` (45 at `35`, 42 at `75`). `__init__.py` then keeps a repair issue
    `definitions_mismatch` open (warning) for as long as the file is loaded, and `_remove_stale`
    stops removing stale entities while any message is `missing`. Writes are already safe: it
    offers a write only where ebusd loaded the write line, so the kept settings stay read only,
    each with a warning in the log.
  - Integration, branch `file-keyed-subset` (`4655495`, local): it reads `subset_files` (below);
    where `info` shows `35.w.fs1.HW0000` loaded at `35`, the messages left out are not compared,
    not read, and their entities are removed as stale; no repair; the settings read only are
    not offered for writing, logged at debug level with that reason. Tests: 579 passed.
  - ebusd itself refuses a write to a message its loaded file has no write line for, before
    sending (stock and fork, simulated bus:
    [remote-control-registers.md](../evidence/remote-control-registers.md)).
  - Bridge (`weishaupt2mqtt`): a read of a message ebusd does not know raises
    `EbusdNotFound`, which `poll_messages` skips without a log line, each cycle. The bridge does
    not run `compare`.
- **Add-on:** no change. The files are in the archive. `--scanconfig` picks them.
- **No `renamed_from`** is needed: no message or circuit changes name.

## 4. Prototype

Fork branch `file-layout` (local, from `rel-380` at `8945928`, the 3.8.0 preparation), one
commit: `wolf: remote controls WCM-FB at 35 and 75 keyed by hardware 0000, read only`.

- `src/wolf/35.w.fs1.HW0000.tsp`: namespace `fs1_HW0000` with no `@zz` (circuit and address from
  the file name). 120 of the 165 messages of `35.w.fs1`, copied block by block and made read
  only: each setting and program slot read with its precomputed checksum (`@ext`), as the
  read-only messages of `75.w.fs2`. No write line.
- `src/wolf/75.w.fs2.HW0000.tsp`: likewise, 120 of the 162 messages of `75.w.fs2`, read only.
- The doc comments are those of the room-unit files, so no new label is needed; some describe
  what was seen on FS 2.0 units (recorded in the evidence).
- About 1,000 lines repeat `35.w.fs1`. Before an upstream proposal, the shared setting models
  would move to `wtc_inc.tsp` and be referenced with `is`.
- Workbench, in two parts. Neutral without the fork commit (checked on `rel-380`, see below):
  `scripts/scancheck.py` (synthetic answer `ff ff`) and its test, `scripts/fixtures.py` (a
  reading goes to a file of its circuit that has its message), `scripts/metadata.py` (file
  order). Only with the fork commit: `bench/profiles/wtc25a-0216-two-fb-modules.toml` and its
  row in `docs/bench.md`, which assert the `HW0000` files.

Checked (2026-12-18, fork commit `2aa515b`):

- `INTEGRATION=file-layout BENCH=1 scripts/integrate.sh`: all seven check steps pass (fixtures:
  1223 readings decoded, the room-unit writes still in `35.w.fs1` / `75.w.fs2`); bench 23 runs
  with stock ebusd and 23 with the fork, 0 failed, the new profile included.
- `INTEGRATION=rel-380 scripts/integrate.sh` with the workbench scripts and without the bench
  profile: all seven steps pass, so the script changes can land before the fork commit.
- The release metadata built from both trees: identical.
- `python3 -m unittest discover -s tests`: OK.

Not done, for the owner: whether this goes into 3.8.0 or a later release, the `f5` module
(rank 2), the contributor requests of ranks 3–7.

## Requests to contributors (for the contact sessions; the owner approves each post)

- **J0EK3R or misc2000** (remote controls 2633 / 2635 / 2634, modules 3233 / 3234): a few reads
  of the kept settings on a remote control (`5`, `8`, `40`, `270`), the answer of `f5`, and of
  the dropped `272`.
- **dnai92** (FS 1.x 9634, WTC-OB 04.05): three reads on the 9634 (`5`, `270`, `274`), and the
  WTC-OB `WH04370` block read on 04.05.
- **Tiff1112 / FHEM 61017**: the raw `07 04` answer at `15` (already in the plan).
- **A WTC-A 03.06 owner** (mwolle, Trony, DanielKnoop): the reads that established `ga315` on
  03.15.
