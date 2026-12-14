# Oil boiler WTC-OB: where the vendor tool finds the heating-specialist parameters

## What

The owner of an oil boiler WTC-OB 35-B (automat scan `W`, software `0520`, hardware `5103`, no
system manager; third party, `aghulas/weishaupt-ebus#2`) asked where its parameters P10–P78 live
on the bus, without sweeping the register range. This record answers from the vendor service
tool alone: the oil form of the diagnosis program, its oil symbol tables, and nothing else.

**No definition is changed by this record, and nothing here was read on a bus.** It is static
analysis of vendor files ([vendor-software-analysis.md](vendor-software-analysis.md) for the
method), extending [automat-firmware-tables.md](automat-firmware-tables.md).

Short answer:

- The tool shows a hardware `0x51` automat with a form of its own, the **OB form**. It lists
  P10–P23, P30–P34, P36–P54, P62, P63, P70, P71, P77, P78 by number, plus the A parameters.
- **Eight of them are `50 22` registers**, whose numbers are in the program's code and do not
  depend on any symbol table: **P33 `0x1003`, P36 `0x1033`, P37 `0x1034`, P39 `0x0033`, P62
  `0x0c48`, P63 `0x102d`, P77 `0x1036`, P78 `0x1037`.** These are the reads worth trying first.
- **All the others, P12 and P42–P45 among them, are memory**: one 42-byte EEPROM block whose
  start comes from the symbol table of the firmware. The table of a software 05.xx automat
  (`WH05370`) is not shipped, so their addresses on the 05.20 automat are **not determinable from
  the files**. Under the nearest table (`WH04370`) the block is EEPROM `0x43`–`0x6c`; under the
  five older oil tables it is `0x3a`–`0x63`.
- The form has no P35. Its range (3 … 30 K) and meaning match the OB form's A18, also memory
  (inferred from range and meaning only).

## How it was established

### 1. The scan answer, the label and the tables

From the dispatch routine of the main form (`dispatch.asm`, extracted disassembly; section 1 of
[automat-firmware-tables.md](automat-firmware-tables.md)). The hardware major byte is compared
with `0x50` and `0x51`: for `0x50` the program puts "WTO" in the boiler's label, for `0x51` "OB",
otherwise "WTC". For `0x51` the table is `00SS370` when the software major byte is below 4, else
`WHSS370`. Software `05` therefore asks for `WH05370`.

**`WH05370` is not shipped.** The installer holds 36 tables; the oil `…370` ones are
`0001370`, `0002370`, `0003370`, `0095370`, `0098370` and `WH04370`. The vendor software folder
was searched for any other `…370` file or `.SYC` file outside the installer: there is none (36
`.SYC` files, the same set). What the tool does when the named table is missing was not traced.

**The OB form matches these tables.** Of the 178 symbol items of the OB form, `WH04370`, `0002370`
and `0003370` resolve 176, `0001370` 172, `0098370` 171, `0095370` 163. No gas table resolves
more than 20. Table and form agree on the "OB" label and on symbols no other table has (the
`MCC_P_PARA_st`, `MCC_A_PARA_st`, `BEDIEN_PARA_st` structures). **Read from the code:** the label
and the table name. **Inferred:** that the "OB" label goes with the OB form (the form
instantiation for `0x51` was not followed; the symbol match makes any other form unlikely).

### 2. Which control is which P number

The OB form has, on its service tab, a group of 36 edit rows. Its caption list in the form
resource gives, in row order, the P numbers P18, P19, P20, P21, P22, P23, P30, P31, P32, P33,
P34, P36, P37, P38, P39, P40, P41, P42, P43, P44, P45, P46, P47, P48, P49, P50, P51, P52, P53,
P54, P62, P63, P70, P71, P77, P78 (rows 0 to 35). Separate controls of the same tab carry
P10–P17 (their component names contain the number: `CbBxP13`, `RGrpP12`, …). A second group of
25 rows on the system tab lists A4 … A43.

The item-creation function of the form (`0x4f3d06`) binds every item to a control with a call
that takes the group component and a row index. The group components were identified from the
class table of the form (field offset `0x4d4` = the P group, `0x4d0` = the A group, `0x3b8` =
`RGrpP12`, `0x2f4`, `0x4b8`, `0x2f8`, `0x2fc`, `0x300` = the P13, P14, P15, P16, P17 boxes). So
the row index gives the P number. **Read from the code** (the 3 447 decoded item calls of
[vendor-software-analysis.md](vendor-software-analysis.md), `items-joined.json`).

Two checks that the index is aligned with the captions:

- The item ranges fit the captions and the WTC-OB manual (83314005, 1/2024-06, pp. 47–51, read on
  the vendor's partner portal on 2026-12-14): row 9 (P33, flue-gas safety temperature) 80 …
  120; rows 11 and 12 (P36 / P37, burner rating stage 1 / 2) 10 … 70 with one decimal; rows 17
  to 20 (P42–P45, pump ratings) a minimum of 23 %; row 32 (P70, service interval) 1000 … 5000 h.
- The range texts of rows 11 and 12 name each other: row 11 runs "10 … P37", row 12 "P36 … 70";
  rows 34 and 35 do the same with P78 and P77.

The firmware confirms nine numbers on its own. `WH04370` names backup copies of single
parameters in XRAM with the number in the symbol (`bak_P11_opt_ak_b8`, `bak_P12_km_adr_u8`,
`bak_P13_konfi_mfa1_u8`, `bak_P14_konfi_mfa2_u8`, `bak_P15_konfi_va_u8`, `bak_P17_konfi_h2_u8`,
`bak_P19_konfi_wwpu_weiche_b8`, `bak_P46_konfi_pu_reg_u8`, `bak_P71_opt_ebus_speisung_b8`), and
one constant `EEA_MCC_P_PARA_KONFI_P10`. Each lands on the field the form binds to that number.

### 3. Registers versus memory

The function creates two kinds of item ([vendor-software-analysis.md](vendor-software-analysis.md)):
symbol items (memory, `50 00`, address from the table) and register items (a 16-bit number, the
`50 22` read). In the P group, rows 9, 11, 12, 14, 30, 31, 34, 35 are register items; the 28
other rows and P10–P17 are symbol items in the structure `MCC_P_PARA_st`.

- The register numbers are immediate operands in the code (`mov ecx, 0x1003` before the
  constructor call at `0x4f4efb`, and so on), so they **do not depend on the symbol table**.
- None of these eight register items is under a condition. The function tests one form field
  (a value compared with 2, 4, `0x3c`, `0x5a`, `0x5d`; probably the software byte, not traced) in
  six places only: around P19, around four A items (A6, A15, two variants of A16), around
  register 520 (A28) and around register 4157 (the variant group). The P registers and P12,
  P42–P45 are created unconditionally.
- The register items use the constructor without an explicit bus address, as the other boiler
  forms do. **Inferred:** they are read from the boiler the form is open on (`08` for a single
  boiler), not from a module.
- For each memory block the function stores, in the item list, the difference between the XRAM
  address of the structure and the EEPROM start constant of the same table (`mcc_p_para_st` −
  `EEA_MCC_P_PARA_ANF`; likewise `mcc_a_para_st` − `EEA_MCC_ANLAGEN_PARA_ANF`,
  `bedien_para_st` − `EEA_BEDIEN_PARA_ANF`, `ident_para_st` − `EEA_IDENT_PARA_ANF`). **Read from
  the code:** the subtraction and where it is stored. **Inferred:** that the tool reads these
  parameters from EEPROM, as it does on the WTC-GB, where this was established
  ([bc-installer-parameters.md](bc-installer-parameters.md)).

### 4. The P block in the oil tables

In `WH04370` the structure `mcc_p_para_st` is XRAM `0xe2ac`–`0xe2d5` (42 bytes, last byte
`crc_u8`) and the EEPROM block `EEA_MCC_P_PARA_ANF` … `EEA_MCC_P_PARA_CRC` is `0x43`–`0x6c`
(42 bytes); a second copy follows at `0x6d`–`0x96`. Same length, and `EEA_MCC_P_PARA_KONFI_P10`
= `0x4a` lands on `konfi_km_u8` under the rule `EEPROM = XRAM − 0xe2ac + 0x43`. The A block
(`0x97`–`0xac`, 22 bytes) and the user block (`0xc3`–`0xce`, 12 bytes) match their structures
the same way. In the five `00SS370` tables the EEPROM block starts at `0x3a` (`KONFI_P10` at
`0x41`), nine bytes lower; the field order is the same in all six.

This also explains the two earlier reads of the owner: `b2 1b` and `b2 27` (EEPROM `0x1b`–`0x32`)
fall, in all six oil tables, in the system status and identification area
(`EEA_SYS_STATI_ANF` `0x18` … `EEA_APPL_IDF_END` `0x30`), not in a parameter block. That they
answered zeros says nothing against the layout below.

### 5. The table

All rows: **vendor files only, not read on a bus.** "Register": `50 22` number, 16 bits, low
byte first in the request and in the answer, shown value = raw × factor + offset, factor and
offset from the item. "Memory": one byte, the field of `MCC_P_PARA_st` (EEPROM address under
`WH04370`; under the older oil tables subtract 9; for 05.20 unknown). Meanings are our short
descriptions of the form captions; ranges are the item limits.

| P | Meaning | Access | Number / field | EEPROM (`WH04370`) | Factor, offset | Range |
|---|---|---|---|---|---|---|
| P10 | configuration (device type) | memory | `konfi_km_u8` | `0x4a` | 1 | 0 … 255 |
| P11 | flue-gas damper | memory | `opt_ak_b8` | `0x45` | 1 | 0 / 1 |
| **P12** | **boiler address** | **memory** | `km_adr_u8` | **`0x4b`** | 1 | 0 … 5 |
| P13 | function of MFA1 | memory | `konfi_mfa1_u8` | `0x4c` | 1 | 0 … 7 |
| P14 | function of MFA2 | memory | `konfi_mfa2_u8` | `0x4d` | 1 | 0 … 7 |
| P15 | function of output VA1 | memory | `konfi_va_u8` | `0x4e` | 1 | 0 … 7 |
| P16 | function of input H1 | memory | `konfi_h1_u8` | `0x4f` | 1 | 0 … 3 |
| P17 | function of input H2 | memory | `konfi_h2_u8` | `0x50` | 1 | 0 … 4 |
| P18 | special level, heating | memory | `hz_sonder_u8` | `0x51` | 1 | 8 … 85 °C |
| P19 | hot-water pump after the separator | memory | `konfi_wwpu_weiche_b8` | `0x48` | 1 | 0 / 1 |
| P20 | outside sensor correction | memory | `t_aussen_korr_s8` | `0x52` | 1, signed | −4 … 4 K |
| P21 | building type | memory | `pnl_hz_haus_u8` | `0x53` | 1 | 0 / 1 |
| P22 | heating curve slope | memory | `hk_s_u8` | `0x54` | 0.5 | 2.5 … 40 |
| P23 | system frost protection | memory | `t_frs_anlage_s8` | `0x55` | 1, signed | −10 … 10 °C |
| P30 | minimum flow temperature | memory | `t_min_vl_u8` | `0x56` | 1 | 8 … 85 °C |
| P31 | maximum flow temperature | memory | `t_max_vl_u8` | `0x57` | 1 | 8 … 85 °C |
| P32 | flow switching difference | memory | `t_vl_hys_u8` | `0x58` | 1 | 1 … 15 K |
| **P33** | **flue-gas safety temperature** | **register** | **`0x1003`** | – | 0.1 | 80 … 120 °C |
| P34 | burner short-cycle lock | memory | `z_br_off_u8` | `0x5b` | 1 | 1 … 15 min |
| (P35) | end of the short-cycle lock, difference (the form's A18) | memory | `MCC_A_PARA_st.dt_br_off_u8` | `0xa3` | 1 | 3 … 30 K |
| **P36** | **burner rating, stage 1** | **register** | **`0x1033`** | – | 0.1 | 10 … P37 kW |
| **P37** | **burner rating, stage 2** | **register** | **`0x1034`** | – | 0.1 | P36 … 70 kW |
| P38 | burner stage mode | memory | `konfi_betr_u8` | `0x5c` | 1 | 0 … 2 |
| P39 | minimum system pressure for a warning | register | `0x0033` | – | 0.1 | 0.5 … 3.0 bar |
| P40 | pump continuous run | memory | `opt_pu_dl_b8` | `0x46` | 1 | 0 / 1 |
| P41 | pump run-on | memory | `z_pu_nl_u8` | `0x5d` | 1 | 1 … 60 min |
| **P42** | **heating pump rating, burner on, stage 1** | **memory** | `p_pu_hz_stufe1_u8` | **`0x5e`** | 1 | 23 … 100 % |
| **P43** | **heating pump rating, burner on, stage 2** | **memory** | `p_pu_hz_stufe2_u8` | **`0x5f`** | 1 | 23 … 100 % |
| **P44** | **heating pump rating, burner off** | **memory** | `q_pu_broff_hz_u8` | **`0x63`** | 1 | 23 … 100 % |
| **P45** | **hot-water pump rating** | **memory** | `q_pu_ww_u8` | **`0x62`** | 1 | 23 … 100 % |
| P46 | variable-speed pump mode | memory | `konfi_pu_reg_u8` | `0x59` | 1 | 0 … 2 |
| P47 | separator control difference | memory | `dt_weiche_reg_u8` | `0x60` | 1 | 1 … 7 K |
| P48 | flow / return control difference | memory | `dt_vl_rl_reg_u8` | `0x61` | 1 | 5 … 30 K |
| P49 | pump control inertia | memory | `z_traegheit_pu_reg_u8` | `0x5a` | 1 | 1 … 62 s |
| P50 | flow excess for a hot-water load | memory | `t_ww_plus_s8` | `0x64` | 1, signed | 5 … 30 K |
| P51 | hot-water switching difference | memory | `t_ww_hys_u8` | `0x65` | −1 | −10 … −3 K |
| P52 | maximum hot-water load time | memory | `z_ww_lade_u8` | `0x66` | 1 | 10 … 60 min |
| P53 | hot-water reduction in setback | memory | `t_ww_absenk_u8` | `0x67` | −1 | −40 … −5 K |
| P54 | circulation pump run-on | memory | `z_pu_nachlauf_u8` | `0x68` | 1 | 0 … 20 min |
| P62 | post-ventilation time | register | `0x0c48` | – | 1 | 0 … 250 s |
| P63 | ignition point threshold | register | `0x102d` | – | 1 | 0 … 100 |
| P70 | service interval | memory | `t_wart_h_u8` | `0x69` | 100 | 1000 … 5000 h |
| P71 | eBUS supply option | memory | `opt_ebus_speisung_b8` | `0x47` | 1 | 0 / 1 |
| P77 | fan speed, stage 2 | register | `0x1036` | – | 20, + 3500 | (P78 + 200) … 8600 rpm |
| P78 | fan speed, stage 1 | register | `0x1037` | – | 20, + 2700 | 2700 … (P77 − 200) rpm |

Not in the form: P35 (see the row in brackets), P73 (commissioning programs) and any number the
05.20 software added after the tool was built (the program dates from 2009). The P42–P45 order in memory is
stage 1, stage 2, two control bytes, hot water, burner off: P44 and P45 are **not** in number
order.

The A group, for completeness (manufacturer level; registers in the same way): A17 `0x1043`,
A23 `0x1044`, A24 `0x1045`, A25 `0x1046`, A26 `0x026c`, A27 `0x1047`, A28 `0x0208` (only under
a version test), A32 `0x1048`, A35 `0x1049`, A36 `0x104a`, A37 `0x104b`, A38 `0x104c`, A39
`0x104d`, A41 `0x104e`, A43 `0x104f`; the other A rows are fields of `MCC_A_PARA_st`.

### 6. Against the WTC-OB manual

Installation manual WTC-OB 20 … 35-B, 83314005, 1/2024-06, pp. 47–51 (P list), read on the
vendor's partner portal on 2026-12-14. It lists P10–P23, P30–P54, P62, P63, P70, P71, P73, P77,
P78 with ranges and factory values.

- **Every P number of the form is in the manual with the same meaning**, and every range of the
  form is the manual's range once the form's factor is applied: P18 8 °C … P31; P22 2.5 … 40;
  P33 80 … 120 °C; P34 1 … 15 min; P36 / P37 10 … 70 kW; P39 0.5 … 3.0 bar; P42–P45 23 … 100 %;
  P47 1 … 7 K; P48 5 … 30 K; P49 1 … 62 s; P51 −3 … −10 K; P53 −5 … −40 K; P62 0 … 250 s; P63
  0 … 100; P70 100 … 500 (h × 10, the form's 1000 … 5000 h); P77 / P78 350 … 860 / 270 … 780
  (rpm × 10, the form's 3500 … 8600 / 2700 … 7800). This is the strongest check of the
  row-to-number alignment of section 2: a shift by one row would break most of these.
- **The manual has two numbers the form lacks:** P35, the temperature difference that ends the
  short-cycle lock, 3 … 30 K, factory 5 (the form's A18 has that range: inferred to be the same
  setting, moved from the A list to the P list), and P73, the commissioning programs.
- **Factory values** used for the proposal below: P33 120 °C; P36 / P37 25.5 / 35.0 kW on a WTC 35
  (WTC 20: 15.0 / 21.0, WTC 25: 15.0 / 25.0, WTC 30: 22.0 / 30.5); P39 1.0 bar; P62 30 s; P63 70;
  P12 1 (single boiler); P42 / P43 70 %, P44 35 %, P45 80 %.
- **The P numbering of the WTC-OB is not that of the WTC-GB.** Only P12, P31 and P33 have the same
  meaning on both ([bc-installer-parameters.md](bc-installer-parameters.md)); the WTC-GB
  registers `0x0209` (its P35) and `0x015a` (its P36) are other settings, and an OB has no reason
  to answer them.
- Gateway manual 83272304, 1/2024-05, p. 44: the boiler registers it lists follow the i list and
  include no P parameter, which fits P parameters being mostly memory.
- Board replacement sheet 83554104, 05/2022: the WCM-OB-CPU board is parameterised by a coding key
  tied to the burner rating, and software 5.1 adds a commissioning program. So the 05.xx software
  of the third party postdates the tool, in line with the missing `WH05370`.

## Proposal: reads the WTC-OB owner could try

A proposal for the third party, not sent. Read-only, burner off, one request at a time, a few
seconds apart, the panel value of each parameter written down first. The IDs follow the CRC
routine of [register-crc.md](register-crc.md), which reproduces the captured IDs `74 0c 00`,
`cc 0e 00`, `94 1d 0c`, `df b2 1b`, `e3 b2 27`, `ec 06 02 92 00`.

**First: the three registers with a distinctive factory value** (manual 83314005: P33 120 °C;
on a WTC 35, P36 25.5 kW and P37 35.0 kW):

| P | Command | Expected answer at the factory value |
|---|---|---|
| P33 | `ebusctl hex 08502203f40310` | `b0 04` (1200 × 0.1 = 120.0 °C) |
| P36 | `ebusctl hex 08502203783310` | `ff 00` (255 × 0.1 = 25.5 kW) |
| P37 | `ebusctl hex 08502203b03410` | `5e 01` (350 × 0.1 = 35.0 kW) |

**Then, if those three answer:** P39 `ebusctl hex 08502203683300` (factory 1.0 bar: `0a 00`),
P62 `ebusctl hex 085022032c480c` (factory 30 s: `1e 00`), P63 `ebusctl hex 08502203042d10`
(factory 70: `46 00`), P77 `ebusctl hex 08502203083610`, P78 `ebusctl hex 08502203543710`
(factory-set per boiler); compare each with the panel.

An answer `00 80` (no value) or a value unlike the panel for all three would mean the 05.20
firmware no longer serves the numbers of this tool.

**Optional, and only if the owner accepts the risk he quoted himself** (a memory read reported to
restart another automat in another project): one `50 00` read of the start of the P block under
the `WH04370` layout, `ebusctl hex 0850000387b243` (12 bytes from EEPROM `0x43`). The answer
starts with one status byte (`00` on the WTC-GB), then the 12 bytes. If the layout holds, the
8th of them (`0x4a`) is P10 and the 9th (`0x4b`) P12, to compare with the panel. If not, the
same read nine bytes lower, under the older oil tables: `ebusctl hex 08500003feb23a`. P42–P45 would then be at `0x5e`, `0x5f`, `0x63`, `0x62` (or nine lower), in
the read `ebusctl hex 085000039fb25b` (12 bytes from `0x5b`), or nine lower
`ebusctl hex 0850000396b252`. For 05.20 these addresses are a
guess from the nearest table, not a finding.

## Fault history, fault counters, info values

The same oil form and table give the fault history (EEPROM `0x1bc`–`0x2bc`), the fault counters
(W12 at `0x356`), the operating statistics (i40–i48) and show that the form reads no info value
as a `50 22` register: [wtc-ob-history-statistics.md](wtc-ob-history-statistics.md).

## Equipment

- Third party: one oil boiler WTC-OB 35-B, automat scan `W`, software `0520`, hardware `5103`.
  Nothing of this record was read on it.
- Vendor diagnosis program 5.5.19 (installer copy, intact) and its six oil `…370` tables;
  nothing run.
- WTC-OB 20 … 35-B installation manual 83314005, 1/2024-06, pp. 47–51; gateway manual 83272304,
  1/2024-05, p. 44; board replacement sheet 83554104, 05/2022 (section 6).

## Date

2026-12-14.

## Not verified

- **Anything on a bus.** No read of any WTC-OB backs this record.
- **Software 05.20.** Its table is not shipped; the register numbers come from a 2009 program
  and may have changed; the memory layout is unknown. The P35 of the 2024 manual is absent from
  the form, so the firmware changed at least its numbering since.
- **The bus address of the register items** (inferred: the boiler), and **EEPROM rather than
  XRAM** for the memory items (inferred from the stored difference and from the WTC-GB).
- **Which form the dispatch opens for `0x51`** (inferred from the "OB" label and the symbol
  match), and what the tested form field at `0x1554` holds.
- **The caption-to-row alignment** rests on the order of the caption list and on the checks of
  section 2; no screen of the tool showing an OB was seen.
