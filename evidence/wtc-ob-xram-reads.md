# Oil boiler WTC-OB: how the vendor tool reads XRAM outside page `0xf0`

## What

The oil form of the vendor diagnosis program reads its info values i19 (system pressure), i16,
i30, i31, i36, i37, i11, i21 and i22 as XRAM bytes (`50 00`, area 3), not as `50 22` registers
([wtc-ob-history-statistics.md](wtc-ob-history-statistics.md), section 5). On the gas automats
every XRAM item sits in page `0xf0` and the request carries the low address byte only
([service-tool-log.md](service-tool-log.md), [docs/ebus-protocol.md](../docs/ebus-protocol.md)).
The oil table `WH04370` spreads its XRAM list over `0xe0xx` … `0xffxx`, so that record left open
how the tool addresses an XRAM byte such as i19 at `0xe31b`. This record answers it from the
code of the tool, and proposes one read-only request to the owner of a WTC-OB to confirm it.

*Confirmed on a bus (2026-12-16, 16:03 UTC):* the owner sent the request; the automat (05.20)
answered with the seven bytes of this layout, each matching the panel or the registers
([wtc-ob-third-party-reads.md](wtc-ob-third-party-reads.md), section "XRAM block"). Defined
read only as `SensorValues` of `08.w.ob.HW5103`. The "Not verified" list below is the state
before that answer; byte 4 (`0xe31a`) stays open. *Optional reads (16:11 UTC):* i22 at
`0xe245` matched the panel (raw byte; defined as `PumpLoad`); `0xfdba`–`0xfdbb` (i11 / i21 by the
04.xx table) did not match on 05.20 (same record, section "i22 and `0xfdba`").

**Vendor files only, nothing read on a bus, no definition changed.** Method and tools:
[vendor-software-analysis.md](vendor-software-analysis.md) (the intact executable of the
installer, version 5.5.19; code named by its address in that executable). Request grammar:
[docs/ebus-protocol.md](../docs/ebus-protocol.md), section on `50 00`.

Short answer:

1. **The page byte is sent in the request, as a `06 <high>` item, the same item as for EEPROM
   above `0xff`.** It is not set by an earlier command and it is not another area code. The
   area stays 3. The tool decides per symbol table: an XRAM address whose high byte equals the
   table's constant `XRAM_PAGE_DEFAULT` is reduced to its low byte (no page item); any other
   keeps its full address and gets a page item. `WH11928` (gas) has `XRAM_PAGE_DEFAULT = 0xf0`,
   `WH04370` (oil, 04.xx) has `0xe0`, so i19 at `0xe31b` is sent with `06 e3`.
2. **The block `0xe316`–`0xe31c` is one request:** `50 00` to `08`, ID `4e 06 e3 63 16`
   (7 bytes of area 3 from `0xe316`). Expected answer: status byte, then flow, flue gas, return,
   combustion air, water pocket (signed °C), i19 (× 0.1 bar), i16 (× 0.1 mbar).
3. **No state change:** the tool builds this request in its read path, which knows only the
   read areas 1, 2, 3, 4, 5 and the page item; writes go through another routine with other
   letters and another page code. The request uses area 3 and the page item only, never area 0
   (refused by the gas automat), 7 or 8.

## How it was established

### 1. From symbol to address: the XRAM page constant

The routine that resolves a symbol name of a boiler item (`0x48a870`) tries the lists of the
symbol file in turn and stores, in the item, an address and three letters: the access letter
used for reading, the same letter again, and the letter used for writing. Read from the code:

| List (in the order tried) | Letters stored (read, read, write) | Address stored |
|---|---|---|
| an extra list, when the file has one | `H H I` | as listed |
| RAM | `D D S` | as listed |
| XRAM | `X X Y` | **low byte only if the high byte equals the table's XRAM page, else the full address** |
| bits | (RAM byte `0x20` + n / 8, with a mask) | |
| `BASE__SUFFIX` or `BASE.SUFFIX` names | mask from the constants | |
| constants named `EEA…` | `R R W` | the value, minus the table's EEPROM page × 256 |
| special function registers | `G G P` | as listed |

The XRAM test, at `0x48a984`–`0x48a9a1`: the high byte of the address is compared with a word
of the symbol-table object; equal, the address is replaced by its low byte; different, the full
16-bit address is kept. The symbol-table loader (`0x48c34e`–`0x48c36c`) sets that word from the
constant `XRAM_PAGE_DEFAULT` of the file, and the EEPROM offset from `EEA_PAGE_DEFAULT` (exact
name compare, then the same name in upper case). The constants of the files that matter here:

| Symbol file | `XRAM_PAGE_DEFAULT` | `EEA_PAGE_DEFAULT` | High bytes of its XRAM list |
|---|---|---|---|
| `WH11928` (gas, 11.xx) | `0xf0` | absent (0) | `f0` only |
| `WH04370` (oil, 04.xx) | `0xe0` | absent (0) | `e0`–`e9`, `eb`–`ed`, `ef`, `f0`, `fc`, `fd`, `ff` |

`WH04370` also holds `XRAM_PAGE_DEFAULT_MC_X = 0xf0`; the loader does not read it. Either value
differs from `0xe3` and `0xfd`, so it changes nothing below.

So on the gas automat every XRAM item keeps the low byte only, which is what the bus captures
show (`03 b2`, `03 d5`, `03 de`, no `06 f0`, [service-tool-log.md](service-tool-log.md)). On the
oil automat the info values of the form keep their full address: `0xe316`–`0xe31c`, `0xe245`,
`0xfdba`, `0xfdbb`. Only an oil item in page `0xe0` would be sent without a page item.

### 2. From items to bytes: the read request

Each item of a form becomes one-byte transfer items (letter, 16-bit address, data byte; list
class `TXChgBytes`): the routine at `0x63fc4c` resolves the item, then `0x63fb00` creates one
transfer item for every address from the item's start to its end address, **with the full
16-bit address as resolved** (no masking there). The list is grouped by letter in the order
`R D X C G W S Y P` (table at `0x652798`, routine `0x489e2c`) and, within a letter, sorted by
address (`0x489d20`, a bubble sort that swaps neighbours). Before sending, the letter of the
first transfer item decides the packer (`0x489c94`): `C`, `D`, `G`, `R` or `X` mark the list
readable and it is packed by the routine at `0x647cb8`; otherwise by a second routine at
`0x648010` (caller `0x643f5b`–`0x643f9a`).

The read packer (`0x647cb8`), read from the code:

- **Area code from the letter** (byte table at `0x647e15`): `D` → 1 (RAM), `R` → 2 (EEPROM),
  `X` → 3 (XRAM), `G` → 4, `C` → 5. A transfer item with any other letter is skipped.
- **Page item:** the current page starts at 0 for each request. Before an item whose
  `address & 0xff00` differs from the current page, the packer appends byte `06` and the
  **raw high byte** of the address (`shr 8`, not relative to `XRAM_PAGE_DEFAULT`), and makes it
  the current page. Its debug text names it "Page".
- **Item:** the area code, then the low address byte.
- **Merging:** the next transfer item with the same letter, the next address and the same page
  adds `0x10` to the code byte instead of a new item, up to 16 bytes (code `f3`).
- **Size:** the packer goes on only while request bytes + answer bytes + 2 < 16
  (`0x647f74`–`0x647f8a`). With a page item that allows 10 data bytes, which is the size of the
  five history requests of the gas tool seen on a bus (4 + 10 + 2 = 16); without one, 12. The
  proposal below stays inside it (4 + 7 + 2 = 13).

This reproduces every `50 00` request already seen from the tool or confirmed on a bus: the
gas EEPROM history `06 02 92 00` (10 bytes at `0x200`), the gas XRAM reads `03 b2`, `03 d5`
(no page item, page `0xf0` default), and the oil EEPROM reads `06 03 12 40`, `06 02 02 bc`,
`06 01 32 fc` that the WTC-OB answered ([wtc-ob-third-party-reads.md](wtc-ob-third-party-reads.md)).

For the oil block, `0xe316` … `0xe31c` are seven one-byte items with letter `X` and
consecutive addresses in page `0xe3`; by the packer's rules they make `06 e3 63 16`. The form's
own telegram differs, because the form reads other `X` items with them (i10 at `0xe314`, i22
at `0xe245`, …) and the size limit splits the list: the proposed request is built by the same
rules, not copied from a capture.

**The page does not carry over between requests, inferred:** the packer resets it to 0 for each
request, so the tool sends an address of page 0 (the parameter block, EEPROM `0x1b`…) with no
page item even right after a read of `0x340`. A tool that works on the automat implies that the
automat starts each request in page 0 too. Not observed on a bus.

### 3. The write side is a different routine

The second packer (`0x648010`), used for any list that is not readable, maps other letters:
`S` → 1, `W` → 2, `Y` → 3, `P` → 4, `O` → 6, with a page byte `05` instead of `06` (byte table
at `0x648182`, string at `0x6483a0`). These are the write letters the resolver stores (`S`
for RAM, `W` for EEPROM, `Y` for XRAM, `P` for the special registers). The proposed request
contains none of them. Which telegram the write packer's bytes go into was not traced here; the
service-tool writes seen on a bus are in [write-methods.md](write-methods.md).

### 4. What the bytes of the block are

`WH04370`, XRAM list, structure `user_b_K1_user_c_st` (`0xe310`–`0xe320`):

| Byte of the answer (after the status byte) | Address | Symbol field | Form caption | Type |
|---|---|---|---|---|
| 0 | `0xe316` | `K1_t_vl_estb2_s8` | i30 flow (eSTB), °C | signed byte |
| 1 | `0xe317` | `K1_t_abg_estb2_s8` | i31 flue gas, °C | signed byte |
| 2 | `0xe318` | `K1_t_rl_s8` | i36 return, °C | signed byte |
| 3 | `0xe319` | `K1_t_vt_estb2_s8` | i37 combustion air, °C | signed byte |
| 4 | `0xe31a` | `K1_t_wt_s8` | water-pocket temperature (not on the form's info tab) | signed byte, inferred from the name |
| 5 | `0xe31b` | `K1_p_anlage_u8` | i19 system pressure, bar | unsigned byte × 0.1 |
| 6 | `0xe31c` | `K1_p_feuer_u8` | i16 combustion-chamber pressure, mbar | unsigned byte × 0.1 |

## Proposal for the WTC-OB owner

A proposal for the third party, not sent. Read only, one request, the burner in any state. The
self-check is in the answer itself: bytes 0 and 2 against the flow and return registers the
owner already reads, byte 1 against the flue-gas register, byte 5 against the panel's i19
(2.0 bar burner just stopped, 2.1 bar at stage 1, by the owner on 2026-12-16).

| # | What | Command | Compare with |
|---|---|---|---|
| 1 | XRAM `0xe316`–`0xe31c`, 7 bytes | `ebusctl hex 085000054e06e36316` | answer `08 00 b0 b1 b2 b3 b4 b5 b6` (length, status, 7 bytes): b0 ≈ flow register `0x000d` / 10 (`28 0d 00`), b1 ≈ flue gas `0x0145` / 10 (`09 45 01`), b2 ≈ return `0x0016` / 10 (`24 16 00`), whole °C, signed; b3 ≈ panel i37; b5 = i19 × 10 (`14` for 2.0 bar, `15` for 2.1); b6 = i16 × 10 (0 with the burner off) |

Check byte `4e` from the routine of `scripts/register-survey.py` (`crc`), which gives the known
`ec` (`06 02 92 00`), `e0` (`06 03 12 40`), `ee` (`06 03 32 72`), `44` (`06 01 32 fc`) and `56`
(`03 b2`). For best agreement, read the three registers right before or after the request; the
registers are tenths, the XRAM bytes whole degrees.

If bytes 0, 2 and 5 match: the page item works for area 3 on 05.20 and the `WH04370` layout of
this block holds there; definitions follow in 3.1.x. If they do not match, report the bytes and
stop: either the 05.20 layout differs from 04.xx in this area, or the automat does not apply the
page item to area 3. No second request is proposed before that answer.

Only if read 1 matches, two optional reads of the same kind (computed, same routine):

| # | What | Command |
|---|---|---|
| 2 | i11 load and i21 solenoid valves, `0xfdba`–`0xfdbb` | `ebusctl hex 085000059606fd13ba` |
| 3 | i22 pump set value, `0xe245`, 1 byte | `ebusctl hex 08500005e506e20345` |

## Equipment

- Vendor diagnosis program 5.5.19 (installer copy), symbol files `WH04370` and `WH11928`;
  nothing run.
- Third party, the target of the proposal: one oil boiler WTC-OB 35-B, automat scan `W`,
  software `0520`, hardware `5103`. Nothing of this record was read on it.

## Date

2026-12-16.

## Not verified

- **Anything on a bus.** No XRAM byte of an oil automat has been read; that the automat applies
  `06 <high>` to area 3 rests on the tool sending it that way (the tool is made for this
  automat), not on a capture.
- **Software 05.20:** the addresses are those of `WH04370` (04.xx); the 05.xx table is not
  shipped. The EEPROM layout of 04.xx held on 05.20 for every area read so far.
- **The page reset per request** (inferred from the packer, section 2).
- Which telegram the write packer's bytes are sent in, and the byte at `0xe31a` (its meaning is
  from the field name only).
