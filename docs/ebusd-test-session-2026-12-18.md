# Read-only test session through ebusd: the registers the vendor tool asks for (plan, 2026-12-18)

Status: **plan, not run.** Nothing in this document has touched the real bus. It waits for the
owner's word (rule 7: read only; rule 8: anything on the installation goes through the owner).

## Résumé pour le propriétaire

- **But.** L'outil de diagnostic, branché sur le simulateur, a montré quels registres chaque
  fenêtre lit. Une partie n'a jamais été lue sur la vraie installation ; une autre a été lue en
  novembre (balayage du 2026-11-19), mais sans comparaison avec un afficheur. Cette séance lit
  **79 valeurs**, en lecture seule, pour en faire des preuves de nouveaux paramètres (lecture
  seule eux aussi).
- **Comment.** Même méthode que le 2026-12-16 à 12:06, qui a marché (1 erreur sur 74
  lectures) : on installe le module complémentaire eBUSd standard, on y dépose un fichier de
  79 lectures, on arrête Weishaupt2MQTT, on laisse eBUSd lire deux tours, on l'arrête et on
  relance Weishaupt2MQTT. Aucune écriture possible : pas de `--enablehex`, aucun message
  d'écriture, aucun port ouvert, MQTT coupé.
- **Coût.** Weishaupt2MQTT arrêté **environ 7 à 8 minutes** (les entités de Home Assistant passent
  « indisponible » pendant ce temps ; le chauffage continue normalement). Le bus est occupé
  moins de 5 % du temps par ces lectures. Variante : deux fenêtres de 4 et 5,5 minutes.
- **Ce que je vous demande.**
  1. Votre accord, et une heure pour la fenêtre.
  2. Le même jour, relever sur les afficheurs (ou dans l'outil de diagnostic, onglets en lecture
     seule, **sans** onglet Historique ni bouton Écrire) les valeurs de la colonne « panel » du
     tableau plus bas : surtout le gestionnaire de système (eau chaude max., charge max. eau
     chaude, fonctions des sorties MFA1, MFA2, VA, de l'entrée H1, mode de changement de
     séquence), les unités d'ambiance 2 et 3 (pompe max./min., protection antigel, séchage de
     chape, thermostat d'ambiance) et, pour les trois circuits, les consignes de départ normale
     et réduite, le mode réduit et la fonction thermostat d'ambiance (point (e)2 du plan,
     ajouté à la même fenêtre). Les réglages ne bougent pas : l'heure du relevé
     importe peu.
  3. Rien à faire sur place pendant la fenêtre.
- **Ensuite.** Les réponses brutes vont dans une fiche de preuve ; les nouveaux paramètres
  sont proposés sur une branche locale du fork (libellés « proposed »), vérifiés par le banc
  d'essai. Rien n'est poussé ni publié.

## Inputs

- The simulator record `evidence/vendor-tool-simulator-2026-12-18.md`, section "Batch 5", and
  the batch-5 part of its log (`out/toolsim/toolsim-6.log`, 18:35 to 19:07). The record is on
  `main` since 2026-12-19; the log stays local, under `out/`.
- `scripts/toolsim_report.py --coverage` on that log. "On no record" there means *the simulator
  had nothing to answer from*, not that no evidence exists: most of those registers were read
  with `50 22` in the register survey of 2026-11-19 (`out/register-survey-pass{1,2}-results.csv`),
  and the programme registers are in [modules-programs.md](../evidence/modules-programs.md).
- Meanings: `evidence/register-candidates.csv` (the item lists of the tool's forms: type,
  factor, unit, range, value list, level) and `evidence/vendor-software-analysis.md` (on the
  same branch).
- Definitions: the compiled tree of the fork's `weishaupt` (`out/cfg`, release 3.7.0 content).

## How reads reach ebusd on this installation

The Pi runs the Weishaupt2MQTT add-on 0.5.0. Its ebusd is internal: loopback only, no port
mapped, no `ebusctl` from outside, started without `--enablehex` (`report_raw_reads: false`,
the owner's choice of 2026-12-17). Its definitions are baked into the image (3.7.0). Routes:

| Route | What it takes | Verdict |
|---|---|---|
| **1. Stock eBUSd add-on with a read-only probe folder, bridge stopped for the window** (method A of [raw-probe-2026-12-16.md](../evidence/raw-probe-2026-12-16.md)) | install the store's eBUSd add-on, one folder of `r1` read messages, polling; the bridge add-on stopped while it holds the adapter | **Proposed.** Proven on this bus on 2026-12-16 (74 polls, 1 send error retried). Cannot write: read messages only, no `--enablehex`, no command port. |
| 2. The integration's installation report | its request list ships in the integration (`report_core.py`); a new list is a release; raw reads need `report_raw_reads` (= `--enablehex` on the bridge's ebusd) | Not proposed: a release and a hex option for a one-off read. Its read check also refuses telegrams holding `a9`/`aa`, so registers 425 and 426 (`a9 01`, `aa 01`) could never go that way. |
| 3. Bridge pointed at an external stock ebusd (`ebusd_external`) | changes the bridge's configuration; stock ebusd lacks the fork's runtime check bytes the bridge's definitions need | Not proposed. |
| 4. `ebusctl hex` from the workbench through the tunnel | — | Never: the tunnel caused 7 send errors in 8 on 2026-12-16. |

So each read below is a polled read message in a stock ebusd, not an `ebusctl hex` command.
The equivalent hex form is given for reference only (`31` is ebusd's source address).

## Read list

Tiers: **N** never answered at this address by any service; **P** answered in the survey of
2026-11-19 (`50 22`), meaning not compared with a display: read again only with a panel
reading beside it; **X** a `50 22` copy of a `09 02` read, to compare the two services at the
same moment (only `35` has been shown equal, on 2026-12-16). Settles: **bytes** (the answer
alone decides: a value against the form's range, "no value" `00 80`, a known state) or
**panel** (a display or tool screen reading is needed).

The tool's own form of each register read is `09 02 03 <lo> <hi> 02` (two bytes), as in the
simulator log; that is the ID used (`<lo><hi>02`). Answers are two data bytes, low first.

### A. System manager `15` (file `a-manager.csv`, 16 reads)

| Reg | ID (`09 02`) | Tier | Survey 11-19 | Tool tab | Form says | Fork | Settles |
|---|---|---|---|---|---|---|---|
| 274 | `12 01 02` | P | `0b 00` (11) | Process values, Engineer | operating mode, list of 21 | — | panel |
| 385 | `81 01 02` | P | `58 02` (60.0) | Engineer DHW | DHW maximum, UIN ×0.1 °C | — | panel |
| 425 | `a9 01 02` | P | `00 00` | Process values | control voltage, ×0.1 V | — | bytes (N1 unused) |
| 426 | `aa 01 02` | P | `00 00` | Process values | control current, ×0.1 mA | — | bytes (N1 unused) |
| 2600 | `28 0a 02` | P | `00 00` | Process values | H1 (input state) | — | panel, live |
| 2702 | `8e 0a 02` | P | `00 00` | Process values | MFA 2 (output state) | — | panel, live |
| 5105 | `f1 13 02` | P | `00 00` | Engineer DHW | check box "Solar" | — | panel |
| 5106 | `f2 13 02` | P | `64 00` (100) | Engineer DHW | max load for DHW, %, 10–100 | — | panel |
| 64932 | `a4 fd 02` | P | `02 00` | Engineer heat. | output MFA 2: 0 fault, 1 DHW pump, 2 circulation pump, 3 feed pump, 4 neutralisation pump | — | panel |
| 64962 | `c2 fd 02` | P | `00 00` | Engineer heat. | input N1: 0 = 2–10 V, 1 = 4–20 mA | — | panel |
| 65005 | `ed fd 02` | P | `02 00` | Engineer heat. | sequence change: 0 seq. 1, 1 seq. 2, 2 by time, 3 load | — | panel |
| 65007 | `ef fd 02` | P | `03 00` | Engineer heat., Configuration | input H1: 0 heating release, 1 DHW release, 2 system standby, 3 special level | — | panel |
| 65008 | `f0 fd 02` | P | `00 00` | Process values | VA (output state) | — | panel, live |
| 65009 | `f1 fd 02` | P | `01 00` | Engineer heat. | output VA: 0 fault, 1 DHW pump, 2 circulation pump, 3 feed pump | — | panel |
| 65010 | `f2 fd 02` | P | `01 00` | Process values | MFA 1 (output state) | — | panel, live |
| 65011 | `f3 fd 02` | P | `03 00` | Engineer heat. | output MFA 1: same list as VA | — | panel |

### B. Room unit `35` and module `52` (file `b-fs1-em3.csv`, 11 reads)

| Dev | Reg | ID | Tier | Survey | Tool tab | Form says | Settles |
|---|---|---|---|---|---|---|---|
| 35 | 65019 | `fb fd 02` | N | — | Configuration | "voltage": 0 manual off, 1 manual on, 2 Auto off, 3 Auto on | bytes (against `52`'s 2) |
| 35 | 1 | `01 00 02` | P | `00 00` | Process values | fault | bytes (0 = none) |
| 35 | 16 | `10 00 02` | P | `02 00` | Configuration | configuration FS: 1 external, 2 internal room sensor, 4 in the boiler | panel |
| 35 | 645 | `85 02 02` | P | `00 00` | Process values | mixer PWM (no caption) | bytes |
| 35 | 2418 | `72 09 02` | P | `14 00` (20) | User | switch-on advance, 0 = off, factor given as 0.2 | panel (scale) |
| 52 | 86, 87 | `56 00 02`, `57 00 02` | P | `00 00` | Process values | mixer opening, closing | panel, live |
| 52 | 645 | `85 02 02` | P | `00 00` | Process values | mixer PWM | bytes |
| 52 | 857 | `59 03 02` | P | `00 00` | Configuration | pump: 0 stepped, 1 PWM | panel |
| 52 | 1710 | `ae 06 02` | P | `00 00` | Engineer heat. | solar yield heating circuit: 0 off, 1 Prog 3, 2 flow max | panel |
| 52 | 65019 | `fb fd 02` | P | `02 00` | Configuration | "voltage": as above (2 = Auto off) | panel |

### C. Room units `75` and `f5` (file `c-fs2-fs3.csv`, 26 reads)

| Dev | Reg | ID | Tier | Survey | Tool tab | Form says | Settles |
|---|---|---|---|---|---|---|---|
| 75 | 15 | `0f 00 02` | N | — | Process values | flow temperature, SIN ×0.1 °C | bytes (against the bridge's flow value) |
| 75 | 297, 298 | `29 01 02`, `2a 01 02` | N | — | User, Engineer | normal / setback flow setpoint, ×0.1 °C | panel |
| 75 | 303, 304 | `2f 01 02`, `30 01 02` | N | — | Engineer heat. 2 | pump speed max / min, % | panel (module `51`: 100, 50) |
| 75 | 443, 444 | `bb 01 02`, `bc 01 02` | N | — | Engineer heat. 2 | screed drying: start temperature (15–30 °C), days at minimum (2–30) | panel |
| 75 | 2560 | `00 0a 02` | N | — | Engineer heat. 2 | frost protection, SIN ×0.1 °C, −10–10 | panel |
| 75 | 2578 | `12 0a 02` | N | — | Engineer heat. 2 | screed drying day, 0–7 | bytes (0, function off) |
| 75 | 2588 | `1c 0a 02` | N | — | Engineer heat. 2 | room thermostat function: 0 off, 1 day off, 2 1 K, 3 2 K, 4 3 K | panel (`51` read 10) |
| 75 | 282 | `1a 01 02` | P | `00 00` | Engineer heat. 2 | screed drying function: 0 off … 3 | panel |
| 75 | 1556 | `14 06 02` | P | `00 00` | Engineer heat. 2 | delay WTC, list 0 s … 240 s | panel |
| 75 | 2651 | `5b 0a 02` | P | `00 00` | Engineer heat. 2 | function of input H1: 0 standby with frost protection, 1 setback, 2 normal | panel |
| f5 | 13 | `0d 00 02` | N | — | Process values | flow temperature of the heat source, ×0.1 °C | bytes |
| f5 | 129 | `81 00 02` | N | — | User | setpoint reduction while solar yield, ×0.1 K, 0 = off | panel |
| f5 | 271 | `0f 01 02` | N | — | Engineer heat. | room influence P, 1–20 | panel (`51` read 5) |
| f5 | 277 | `15 01 02` | N | — | Engineer heat. | adaptation, 0 off / 1 on | panel |
| f5 | 297, 298 | `29 01 02`, `2a 01 02` | N | — | User, Engineer | normal / setback flow setpoint | panel |
| f5 | 2417 | `71 09 02` | N | — | Engineer heat. | room influence I (`ff 00` after the tool's write of 2026-12-01) | panel |
| f5 | 2588 | `1c 0a 02` | N | — | Engineer heat. | room thermostat function | panel |
| f5 | 1 | `01 00 02` | P | `00 00` | Process values | fault | bytes |
| f5 | 16 | `10 00 02` | P | `02 00` | Configuration | configuration FS | panel |
| f5 | 296 | `28 01 02` | P | `01 00` | Engineer heat. | building construction: 0 heavy, 1 light | panel |
| f5 | 306 | `32 01 02` | P | `01 00` | Engineer heat. | reduced operation: 0 frost protection, 1 setback | panel |
| f5 | 315 | `3b 01 02` | P | `ff ff`; 13 on 12-16 | Engineer heat. | current start optimisation (minutes) | bytes |

### D. Boilers `08` and `18` (file `d-boilers.csv`, 8 reads, `50 00`)

| Read | ID | Answer | Tool screen | What the code says |
|---|---|---|---|---|
| EEPROM `0x02`+12 | `c6 b2 02` | status + 12 bytes | boiler window, Manufacturer | first part of the constant block `EEA_CONST_ANF` (`0x02`) … `EEA_CONST_CRC` (`0x18`) of `WH11928`; fields S0–S64 |
| EEPROM `0x0e`+11 and `0x2d` | `09 a2 0e 02 2d` | status + 12 bytes | same | rest of the block, its check byte at `0x18`, and `0x2d` (on record) |
| RAM `0x21`, `0x25` | `35 01 21 01 25` | status + 2 bytes | system manager, Process values (the tool reads it from each boiler) | not named in the record yet |
| RAM `0x65`, `0x6a` | `9e 01 65 01 6a` | status + 2 bytes | same | same |

The tool sent the four RAM bytes in one request with XRAM `0xb2` (`0b 1a 03 b2 01 21 01 25 01 65
01 6a`). ebusd refuses an ID that long ("max message ID length exceeded"), so it is split in two;
the check bytes `35` and `9e` were computed with the CRC of
[register-crc.md](../evidence/register-crc.md) and pass the installation report's read check.
The answer length (status byte, then the bytes) is the one of the recorded EEPROM read `df b2 1b`
in `evidence/fixtures.toml`. All boiler reads settle from the bytes: the constant block is
checked by its own check byte (algorithm in `vendor-software-analysis.md`, "EEPROM check bytes").

**Rule 4 for the constant block.** `EEA_SERIAL_NO` is not in it (page 1, `0x1f3`, by the
symbol tables in `out/vendor-analysis`), and that address is not read. The block's 22 bytes
still stay in the shared notes folder, not in the repository, until checked that no run of
them reads as a serial number or a date; only then are they copied into a record.

### E. Plan item (e)2, same window (file `e-plan-e2.csv`, 14 reads)

`docs/plan.md`, roadmap (e) item 2, asks for 297 / 298 / 306 / 2588 / 2418 / 2585 at the room
units and the modules, each beside a display. Those not already above, all tier P (answered in
the survey), all **panel**:

| Dev | Regs (ID `<lo> <hi> 02`) | Survey 11-19 |
|---|---|---|
| 51 | 297, 298, 306, 2588 | `ee 02` (75.0 °C), `c2 01` (45.0 °C), `01 00`, `0a 00` |
| 52 | 297, 298, 306, 2588 | `ee 02`, `c2 01`, `01 00`, `0a 00` |
| 75 | 306, 2418, 2585 | `01 00`, `14 00`, `00 00` |
| 35 | 306, 2585 | `01 00`, `00 00` |
| f5 | 2585 | `00 00` |

Not taken: 2585 at `51` and 2418 at `f5` (`00 80`). Item (e)1 (presence `0x006d` with the
absence key pressed and cancelled) needs the operator's hands in the window; it is not in this
one.

### X. Service check (file `x-service-check.csv`, 4 reads, `50 22`)

`15` register 274 (`09 12 01`, the ID of the published `OperatingMode` of the room units),
`15` register 385 (`ad 81 01`), `75` register 297 (`39 29 01`), `f5` register 296
(`65 28 01`, the ID of the probe of 2026-12-16). Same round as their `09 02` reads above.

### Left out, with the reason

- **`15` 320 and 671** (`ka/DHWSwitchDiff`, `ka/RegulationP`): defined and on record
  (`evidence/fixtures.toml`, the writes of [settings-writes.md](../evidence/settings-writes.md)).
- **Hot-water and circulation programmes of `15`** (5904–6002, 6672–6770, 42 registers): all
  42 slots are on record ([modules-programs.md](../evidence/modules-programs.md)), the
  programmes are defined at `50` (`em1`), and that record decided against defining them again
  at `15`.
- **Registers that answered `00 80` (no value) in the survey** at `15` (309, 65006), `35` (3, 13,
  82, 86, 87, 129, 271, 277, 297, 298, 857, 1710, 2588, 2601), `75` (2204–2210, 3103, 3105) and
  `f5` (1711): the tool's screen shows a setting the device does not hold here. On record as
  "no value"; nothing to compare. `35` (circuits 1 and 2) keeps these settings on its module
  `51`, read on 2026-12-16.
- **`15` 118 and 120** (buffer temperatures top and bottom): `18 fc` (−1000, "no sensor") in
  the survey; a definition needs an installation with the sensors.
- **`52` register 12** (outside temperature): `18 fc` in the survey, no sensor on the module.
- **`f6` and `05`**: the coverage report of the whole log also lists them; they come from
  steps outside batch 5 or other profiles, not from this installation's batch-5 list.

## Batches, pace and bus time

One window, the six files together: **79 polled reads**. ebusd 26.1 with `--pollinterval=1`
polled one message every 2 s on 2026-12-16, so a round takes about 160 s; two rounds
**about 5.5 minutes**, plus about 2 minutes to stop and start the add-ons: **the bridge is
stopped about 7 to 8 minutes**. The installation report's limits are kept: under 80 requests, at
least 2 s between two of them.

| File | Reads | Per round | Bus time per round (approx.) |
|---|---|---|---|
| a-manager | 16 | 32 s | 16 × 70 ms ≈ 1.1 s |
| b-fs1-em3 | 11 | 22 s | 0.8 s |
| c-fs2-fs3 | 26 | 52 s | 1.8 s |
| d-boilers | 8 | 16 s | 8 × 120 ms ≈ 1.0 s |
| e-plan-e2 | 14 | 28 s | 1.0 s |
| x-service-check | 4 | 8 s | 0.3 s |
| **total** | **79** | **≈ 160 s** | **≈ 6 s (under 4 % of the round)** |

A `09 02` read is about 16 symbols with acknowledgements (≈ 70 ms at 2400 Bd); a `50 00` read of
12 bytes about 28 (≈ 120 ms). The cost that matters is the bridge outage, not the bus.

Variant (owner's choice): two windows, **W1** = `a` + `d` + `x` (28 reads, about 2 minutes of
reads, 4 minutes of outage) and **W2** = `b` + `c` + `e` (51 reads, about 3.5 minutes of reads, 5.5 of outage). Each window then needs its
own folder (ebusd loads every CSV of its configuration path).

**Stop rule** (as on 2026-12-16): `00 80` and `ff ff` are answers; a read timeout or a send
error retried by ebusd is noted and the read is taken from the other round. The add-on is
stopped after two full rounds, or at once if its log shows anything else.

## Steps (after the owner's word)

The connector calls of the 2026-12-16 runbook, with its lessons:

1. `ha_taches`: no lock held by another session (shared Home Assistant; "ha-deploy-tests" is the
   standing session for installs on the Pi: whoever runs it, one writer at a time).
2. Install the store's eBUSd add-on, not started; then uninstall after the run (the installer
   left start at boot on last time).
3. Write the six files under `probe/` in its configuration folder; compare the checksums with
   the files in the shared notes folder (`ebusd-test-session-2026-12-18/probe/`).
4. Options: `commandline_options` = `--configpath=/config/probe`, `--pollinterval=1`,
   `--mqtthost=localhost` (MQTT off), and the adapter as `--device=<the bridge's ebus_device>`.
   No `--mqttport`, no `--scanconfig`, no `--enablehex`, no port. These arguments were run
   locally in `john30/ebusd:v26.1` with `--checkconfig`: 79 messages, 79 poll, no error.
5. Window: stop the Weishaupt2MQTT add-on; start eBUSd; follow its log (`poll|bus error|signal`)
   for two rounds; stop it; start the bridge; check `weishaupt/bridge/state` = `online`.
6. Keep the eBUSd add-on's log of the window (it is the raw evidence); uninstall the add-on.

## What the owner does

- **Before:** the word, and a time. Whether the add-on's watchdog is on does not matter (a
  manual stop is not restarted).
- **During:** nothing. Home Assistant shows the Weishaupt entities unavailable for about
  8 minutes; heating and hot water run as usual.
- **Same day, any time** (settings do not move): the panel column above, on the devices'
  displays, or in the vendor tool on the real interface with read-only tabs only. Not the
  History tabs (each Read there writes the selector, register 2970) and not Write.
- **Live states** (`15` 2600, 2702, 65008, 65010; `52` 86, 87): only if a display is read in
  the window; otherwise they settle as plausible states and are not proposed.

## Expected output

1. **Evidence record** `evidence/ebusd-test-session-<day of the run>.md`: equipment, method,
   timeline, then one table row per read: target, service, request as on the bus
   (`31 15 09 02 03 40 01 02`), answer data bytes of each round, value by the form's type and
   factor, the panel reading beside it, and what it settles. Raw log lines quoted for the
   rows used by a definition.
2. **Fixtures** (`evidence/fixtures.toml`): a reading becomes a fixture only once a message
   defines it, so for a proposed message in the commit that adds its TypeSpec (readings of no
   message stay in the record only, as the simulator record says). Shape, as the existing
   blocks:

   ```toml
   # ebusd-test-session-<day>: <what>, 09 02 read of the system manager
   [[block]]
   evidence = "ebusd-test-session-<day>"
   date = "<day>"
   circuit = "ka"
   where = "row"
   readings = [
     { message = "<Name>", master = "<ID of the definition>", slave = "<two bytes>", expect = { value = <value> } },
   ]
   ```

3. **Proposals:** read-only messages for what a panel reading confirms, as TypeSpec on a local
   branch of the fork made from `weishaupt` in its own worktree (the `weishaupt` branch and the
   3.8.0 preparation are left alone), metadata labels "proposed", then
   `BENCH=1 scripts/integrate.sh`. Committed locally only.

## Not established by this plan

- Whether `15`, `75` and `f5` answer `09 02` as `50 22` (the X reads decide it).
- Whether the room unit `75` holds the circuit-2 settings itself or answers `00 80` like `35`
  (then they are on its module, as for `35`).
- The meaning of the boiler RAM bytes `0x21`, `0x25`, `0x65`, `0x6a` beyond the screen that
  asks for them.
