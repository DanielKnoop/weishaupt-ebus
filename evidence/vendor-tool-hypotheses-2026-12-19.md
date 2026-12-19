# Vendor tool: what it asks for and no record holds, read against its code (2026-12-19)

## What

The tool simulator record of 2026-12-18 ([vendor-tool-simulator-2026-12-18.md](vendor-tool-simulator-2026-12-18.md))
lists what the vendor tool asked for and no record holds. Two lists
are used here: batch 5 (registers at `15`, `35`, `52`, `75`, `f5`; boiler memory at `08`, `18`)
and the bench-profile table (older WTC automats, `f6`, WCM-FS 96.31/96.33). Each item is crossed
with the window catalogue ([vendor-tool-window-catalogue.toml](vendor-tool-window-catalogue.toml)).
Where the catalogue had no address or no field, the code of the installer build 5.5.19 and its
symbol files were read. The result is 267 hypothesis records in
[vendor-tool-hypotheses-2026-12-19.toml](vendor-tool-hypotheses-2026-12-19.toml). Each record gives:

- the item and the field it feeds in the tool, with type, scale, unit and value list;
- the source (code address, symbol file, simulator step);
- the expected value or range;
- what to compare it with on the panel;
- the device types and automat versions it applies to.

Nothing here is a definition, and no record asks for a write.

## Counts

| Items of the two lists | Covered by the catalogue | Filled by code reading | Still unknown |
|---|---|---|---|
| Batch 5, registers (126) | 126 | – | 0 |
| Batch 5, boiler memory, R5 (26 per boiler) | 3 (RAM `0x21`, `0x25`, `0x6a`) | 23 (RAM `0x65`, EEPROM `0x02`–`0x17`) | 0 |
| Older WTC automats, boiler RAM (13 addresses) | fields only, no address | 13 | 0 (one open question, below) |
| `f6`, XRAM (10 addresses) | symbols only, no address | 10 | 0 |
| WCM-FS 96.31/96.33, registers (48 and the programmes) | 48 and the programmes | – | 0 |
| **Total** | **177** | **46** | **0 without a field; 5 open questions on a meaning** |

The table counts items of the two lists. The record file counts records: 267 in all. 141 come
from the catalogue, 58 from code reading and 68 from symbol-file addresses. A bit or a masked
field of one byte is a record of its own, and the three older automat files each have their own
records.

The FS 96.31/96.33 records use the FS 1.x form, established from the simulator logs. All 147
(96.33) and 105 (96.31) registers the tool asked at `35` are items of that form. Register 2414 is
not an item of the FS 2.0 form. The circulation programme registers 6736–6770 were asked but are
not items of the FS 1.x form.

Eight batch-5 registers at `35` (82, 86, 87, 645, 857, 1710, 2601, 65019) are catalogue fields
whose target is the heating module. The tool asked them at the unit itself, as the catalogue's
rule says for a unit without a module of its own. Their records say so.

Status of the batch-5 items on our own bus:

- 29 registers are being read by the 2026-12-19 read-only window (`tool-reads-2`, `f-asked.csv`, `g-modules.csv`).
- 53 registers and the 26 R5 memory bytes of each boiler were read by the 2026-12-18 window. Its
  raw log is in the shared notes and is not yet a record. Its EEPROM bytes stay there until they
  are checked for serial-like content (rule 4).
- 44 registers stay open: at `15`, registers 320 and 671 and the 42 DHW and circulation programme registers.

The records of the other device types are open, for a contributor.

## What the code reading added

**Boiler window of the older WTC automats** (software 03.xx, 04.xx, 12.xx; symbol files `0003362`,
`0004364`, `0012366`; forms TFrmWCM362FW1 and TFrmWCM364).

- The 12 RAM bytes the tool polls are the process-value fields of the catalogue:
  - bits at `0x20`–`0x22` and `0x27`, `0x28`, `0x2b`, `0x2c`: standby, DHW demand, release, flame,
    gas valves, pump, ignition;
  - signed-byte temperatures in °C: `0x5b` hydraulic separator, `0x5f` outside, `0x60` flue gas,
    `0x64` flow at B12, `0x66` buffer, `0x68` flow at the eSTB.
- `0012366` has no B12 flow symbol, so on 12.00 the tool polls `0x68` instead of `0x64`.
- Two bit masks differ in `0012366`: the heating release (`0x22` mask 04 instead of 08) and the
  frost bits (`0x22` masks 20/40 instead of 40/80).

**Statistic, Error history, Io-Parameter** (older automats). Each tab sends only when its Read
button is pressed, and only if that tab's busy flag is clear. Its requests go into the same queue
as those of the other tabs. On the profiles, End user, Heating engineer and Manufacturer asked
for memory the simulator does not answer, so an unanswered request was already in that queue.
This explains why the three tabs stayed empty: it is not evidence that they read nothing.

What each tab would read, all EEPROM, with the addresses identical in the three files:

- **Statistic:** `0x9c`–`0xf2`, then one more block.
- **Error history:** the write pointer at `0x13c`, then the buffer at `0x100`–`0x13b`.
- **Io-Parameter:** `0x48`–`0x58`.

**System heat control window** (`f6`, form TfrmWST).

- The window loads the boiler's symbol file and sends its memory reads to `f6`: on the
  simulator, `50 00` area 3 from `0xb4` (8 bytes) and from `0xa5` (2 bytes). Without a symbol file it
  builds no items, so on the R5 WTC-GB (`WH11928` has none of these symbols) it shows only
  register 3.
- Per heating circuit 1–8 (symbols for masters 3, 4, 5, 17, 18, 19, 20, 22) it shows:
  - a heat demand in °C: XRAM `0xb4`–`0xbb`, unsigned byte;
  - the time since the circuit's last setpoint command in minutes: XRAM `0xa5`–`0xac`, low
    nibble, mask `NM_TI_MASK` = `0x0f`, maximum 15;
  - a DHW release flag: mask `0x40`;
  - a heating-circuit release flag: mask `0x80`.
- The simulator polled circuits 1 and 2 only.

**R5 boiler memory** (`WH11928`).

- RAM `0x65` is `F_CODE`, the current fault code. It is not an item of any tab.
- Observed in the 2026-12-18 window on both boilers, given in the records as checks:
  - `0x65` = 0 (no fault);
  - `0x6a` = −40, below the field's minimum, consistent with no DHW sensor fitted;
  - the DHW demand bit and the heating release bit = 0.
- EEPROM `0x02`–`0x17` is the constants block (`EEA_CONST_ANF` to `EEA_CONST_CRC` at `0x18`). It is
  22 bytes long, the same length as the manufacturer fields at RAM `0x2f`–`0x44`.
- Hypothesis: EEPROM address = RAM address − `0x2d` for this block, as the installer parameters
  are RAM − `0x90`. The records list the manufacturer field of each byte. A read of the same field
  in RAM and in EEPROM during one session would settle it.

**History selector, register 2970** (room unit FS 2.0, form TfrmWCMFS20; the same pattern in the
system manager and solar forms). This describes the tool and is not something to reproduce (rule 7).

- The History Read button clears the grid, sets an index to 0 and writes 2970 = 0 (`09 03`, four bytes).
- The answer handler runs as follows:
  - once the write is acknowledged, it reads the entry registers one after another (`09 02`,
    word form), choosing the next one by a switch on the register just read;
  - after the last one it stores the row, increments the index and writes 2970 = index, until the index reaches 10.
- 2974 is never asked.
- The tab's Reset button writes register 634 = 1. It is a write to the room unit: never used here.

## Build 5.5.19 against the b build

The code read is from 5.5.19. The simulator ran the b build, which exists only on the Windows PC,
so no byte comparison was made. At the request level the two agree on:

- the 12 boiler RAM bytes;
- the 10 `f6` XRAM bytes;
- the 2970 selector writes and the entry reads.

One difference is open. In `0003362` and `0004364` the 5.5.19 items also resolve the eSTB flow
temperature to `0x68`, but the b build did not poll `0x68` on 03.15 and 04.24, only on 12.00.
Either the b build differs, or the field is filled another way when B12 exists.

## Open questions

1. `0x68` on 03.xx/04.xx (above).
2. The tool labels the byte at `0x5b` (symbol `MENU_NR`) as the hydraulic separator sensor.
   The symbol name does not match that label, so a panel comparison is needed.
3. Circuits 1–8 of the `f6` window are tied to the symbols for masters 3, 4, 5, 17, 18, 19, 20,
   22. Whether those are eBUS master indices (`30`, `70`, `f0`, …) is not established.
4. The two floating-point constants of the timeout field (offset −1.0, or −0.5 when the mask is
   `0x1f`) were not traced to the display.
5. The R5 EEPROM-to-RAM offset of the manufacturer block (above).
