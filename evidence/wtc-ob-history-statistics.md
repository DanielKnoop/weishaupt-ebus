# Oil boiler WTC-OB: fault history, fault counters and info values in the vendor tool

## What

The owner of an oil boiler WTC-OB 35-B (automat scan `W`, software `0520`, hardware `5103`, no
system manager; third party, `aghulas/weishaupt-ebus#2`) asked where the fault history, the
per-code fault counters (W12 in particular) and the info values i19 (system pressure), i22 (pump
set rate) and i48 (flame losses) live on the bus. This record answers from the oil form of the
vendor diagnosis program and from the oil symbol table `WH04370`, as
[oil-series-vendor-table.md](oil-series-vendor-table.md) did for the parameters.

**Vendor files only, not read on a bus. No definition is changed by this record.** Method:
[vendor-software-analysis.md](vendor-software-analysis.md); request format:
[bc-fault-history.md](bc-fault-history.md). Addresses are those of `WH04370` (software 04.xx); the
table of software 05.xx (`WH05370`) is not shipped. The third-party read of the parameter block
on a 05.20 automat matched `WH04370` exactly ([wtc-ob-third-party-reads.md](wtc-ob-third-party-reads.md)),
which makes the same layout likely for the areas below, but does not prove it.

**Checked since on a 05.20 automat, by the reporter (third-party data, not read here):** on
2026-12-14 (answer of 13:39 UTC) the reporter sent the reads proposed at the end of this record,
burner off, with the panel values noted first. The statistics (`0x33e`–`0x351`), the F12 / W12
counters, the history pointer and history entry 5 answered with the `WH04370` layout: every
counter with a panel value matched it, the pointer read 5, entry 5 matched the panel's fault
memory 1 byte for byte, and its code byte read `0c` for a W12 (bit 7 clear = W, as read from the
tool's code below). The page item and the split read across `0x200` both worked. Raw answers and
what they leave open: [wtc-ob-third-party-reads.md](wtc-ob-third-party-reads.md), section "Raw
answers". The sections below are unchanged: they remain the static reading of the vendor files.

Short answer:

- **Fault history:** 16 entries of 16 bytes in EEPROM `0x1bc`–`0x2bb`, plus a one-byte pointer at
  EEPROM `0x2bc` that the tool uses as an entry number (1 … 16); that it is the most recent entry
  is inferred. Read with `50 00`, area 2. **The oil form shows a code byte above `0x80` as a fault
  (F) and the others as warnings (W), the opposite of the gas automat** (read from the tool's
  display code, not seen on a bus): a W12 should read `0c`.
- **Fault counters:** one 16-bit counter (low byte first) per fault or warning **name**, not per
  number, in EEPROM `0x352`–`0x3c9`. **W12 is at `0x356`**, F12 at `0x354`.
- **Operating statistics** (burner starts and hours, oil counter, flame losses, hours since
  service, mains-on count and hours) are in EEPROM `0x336`–`0x351`. **i48 is most likely the
  16-bit counter at `0x340`** (inferred from the meaning, see section 4).
- **Info values: the oil form reads none of them as a `50 22` register.** It reads them as
  memory (`50 00`, XRAM). i19 and i22 are XRAM bytes; their `50 22` numbers, if the firmware has
  any, are **not determinable from the tool**.

## How it was established

### 1. How the oil form reads the history and the statistics

The oil form (the one the dispatch opens for hardware `0x51`, see
[oil-series-vendor-table.md](oil-series-vendor-table.md), section 1) has a statistics tab and a
fault-history tab, each with a read button. Read from the code of the two button handlers:

- **History read** (handler at `0x5010e8`): the address of `EEA_HIST_ADR_MERKER` is resolved and
  one byte item created for it; then one byte item is created for every address from
  `EEA_HIST_ANF` to `EEA_HIST_END` (helper `0x489cd0`), all with the EEPROM area, and the list is
  sent. In `WH04370` that is `0x2bc` (1 byte) and `0x1bc`–`0x2bb` (256 bytes).
- **Statistics read** (handler at `0x500810`): one byte item for every address from
  `EEA_OPER_ANF` to `EEA_ERR_STATI_END`, `0x336`–`0x3db` (166 bytes), EEPROM area.
- The gas form of the WTC-GB uses the same helper with the same area code for its history
  (`EEA_F_Hist_Ptr_low` … `EEA_F_Hist_END`, `0x200`–`0x231`); there the tool was seen to send the
  range as five 10-byte requests `<crc> 06 02 92 <low>` ([bc-fault-history.md](bc-fault-history.md)).
  **Inferred:** the oil form packs its byte items the same way (the packing routine was not
  traced for the oil form).
- Symbol names are looked up without regard to case (the gas form asks for `EEA_F_Hist_Ptr_low`,
  the table holds `EEA_F_HIST_PTR_LOW`); some statistics items of the oil form are spelled in lower
  case and resolve the same way.

### 2. The history entry

All rows: vendor files only, not read on a bus.

`WH04370` names the entries `EEA_HIST_ENTRY_00` (`0x1bc`) … `EEA_HIST_ENTRY_15` (`0x2ac`), 16 bytes
apart, and an XRAM structure `history_info_st` of 16 bytes (`0xe36e`–`0xe37d`) whose fields are the
entry's. The form sets the entry length to 16 (`mov [form+0x2240], 0x10`) and fills a grid of 16
columns (one per entry) and 14 rows (a running number, then bytes 0–12 of the entry). The row
captions of the form are in the same order as the fields of the structure. Bytes 13–15 are
reserve fields and are not shown.

| Byte | Field (`history_info_st`) | Row caption (our words) | Display, read from the code |
|---|---|---|---|
| 0 | `f_code_u8` | fault code | above `0x80`: F (value − `0x80`); otherwise W (value); `00` (and an F 0) = empty column, all rows `--` |
| 1 | `phase_u8` | i10 operating phase | raw |
| 2 | `laststellung_u8` | i11 load, kW | raw × 0.5, one decimal |
| 3 | `z_bron_till_error_u8` | i14 burner run time before the fault | seconds; `ff` shown as more than 4 min 15 s; from 60 s shown as minutes and seconds |
| 4 | `p_feuer_u8` | i16 combustion-chamber pressure, mbar | raw / 10 |
| 5 | `usv_stellung_u8` | i20 diverter valve | 0 = heating, otherwise hot water |
| 6 | `mv2_stellung_u8` | i21 oil solenoid valves | raw |
| 7 | `t_vl_estb2_s8` | i30 flow temperature, °C | signed; `c4`, `ce`, `d8` (−60, −50, −40) shown as `--` |
| 8 | `t_abg_estb2_s8` | i31 flue-gas temperature, °C | same |
| 9 | `t_aussen_s8` | i33 outside temperature, °C | same; `--` also when the form's outside-sensor option is off |
| 10 | `t_ww_s8` | i34 hot-water temperature, °C | same |
| 11 | `t_vt_s8` | i37 combustion-air temperature, °C | same |
| 12 | `n_bron_since_last_error_u8` | burner starts since the previous fault | raw |
| 13–15 | `res1`–`res3` | – | not shown |

**Bit 7 of the code is the opposite of the WTC-GB.** On the gas automat, `8c` is W12 and `0b` F11,
established against the tool's screen ([bc-fault-history.md](bc-fault-history.md)). The oil
form's code shows a code byte above `0x80` as a fault and the others as warnings. So a W12 in an
oil history should read `0c` in byte 0, an F12 `8c`. **Read from the code; not seen on a bus.**

**Order.** The pointer byte at `0x2bc` is used as a number, not an address: entry number *p*
(1-based, `EEA_HIST_ENTRY_{p−1}`) goes to the first column, labelled 1, entry *p* − 1 to the
second, and so on, wrapping from entry 1 to entry 16. A pointer above 16 is replaced by 1.
**Inferred:** that the first column is the most recent fault, as on the gas form, where this was
seen. The manual agrees in shape (83314005, p. 104, fault memory): the panel keeps the last 16
faults with the state of the installation when each occurred, and shows the latest as fault 1. The symbol `EEA_HIST_RELEASE`
(`0x2bd`) follows the pointer; the form does not read it.

### 3. The fault counters

All rows: vendor files only, not read on a bus.

The statistics tab has a list of 53 fault rows and 8 counter rows. The form binds each counter
symbol to one row of that list (items 334–395 of the oil form in the decoded item list), type 7
(16-bit, low byte first), factor 1. The rows carry the vendor's code number in the caption, so the
row gives the number:

| Code | Meaning (our words) | Symbol | EEPROM (`WH04370`) |
|---|---|---|---|
| F11 | flow safety limiter, over-temperature | `EEA_FC_VL_STB_OT` | `0x352` |
| **W12** | **flow temperature above its limit** (manual 83314005 p. 106: flow sensor above 95 °C, lockout after 12 warnings) | `EEA_FC_VL_WT_STW_OT_W` | **`0x356`** |
| F12 | the same, as a fault | `EEA_FC_VL_WT_STW_OT` | `0x354` |
| F13 | flue-gas safety limiter, over-temperature | `EEA_FC_ABGAS_STB_OT` | `0x358` |
| W14 | water-pocket temperature rises too fast | `EEA_FC_MAX_GRAD_WT` | `0x35a` |
| W15 / F15 | flow / return difference | `EEA_FC_DT_VL_RL_W` / `_RL` | `0x35e` / `0x35c` |
| W16 / F16 | flue-gas over-temperature | `EEA_FC_ABGAS_STW_OT_W` / `_OT` | `0x362` / `0x360` |
| W17 / F17 | combustion-air over-temperature | `EEA_FC_VT_STB_OT_W` / `_OT` | `0x366` / `0x364` |
| W19 / F19 | combustion-chamber over-pressure | `EEA_FC_P_FEUER_OP_W` / `_OP` | `0x36a` / `0x368` |
| W21 / F21 | no flame at start | `EEA_FC_NO_FL_SZA_W` / `_SZA` | `0x370` / `0x36e` |
| **W22 / F22** | **flame lost in operation** | `EEA_FC_NO_FL_BETRIEB_W` / `_BETRIEB` | **`0x374` / `0x372`** |
| F23 | flame signal without a flame | `EEA_FC_FREMDLICHT` | `0x376` |
| W24 | emergency stop | `EEA_FC_NOT_AUS` | `0x378` |
| W25 | condensate pump alarm | `EEA_FC_ALARM_KOPU` | `0x37a` |
| W27 | combustion-chamber pressure sensor defective | `EEA_FC_P_FEUER_DEFEKT` | `0x37c` |
| W28 | system-pressure / return sensor defective | `EEA_FC_RLT_AP_DEFEKT` | `0x37e` |
| F29 | water-pocket sensor defective | `EEA_FC_TWT_DEFEKT` | `0x380` |
| F30 | flow sensor defective | `EEA_FC_VL_ESTB2_DEFEKT` | `0x382` |
| F31 | flue-gas sensor defective | `EEA_FC_ABG_ESTB2_DEFEKT` | `0x384` |
| F32 | air pressure switch not at rest | `EEA_FC_NO_LDW_RUHE` | `0x386` |
| W33 | outside sensor defective | `EEA_FC_AF_DEFEKT` | `0x388` |
| W34 | hot-water sensor B3 defective | `EEA_FC_B3_DEFEKT` | `0x38a` |
| W35 | hot-water outlet sensor B12 defective | `EEA_FC_B12_DEFEKT` | `0x38c` |
| W36 / F36 | system pressure too low | `EEA_FC_MIN_P_ANLAGE_W` / `_ANLAGE` | `0x390` / `0x38e` |
| F37 | combustion-air sensor defective | `EEA_FC_VT_DEFEKT` | `0x392` |
| F38 / F39 | buffer sensors B10 / B11 defective | `EEA_FC_B10_DEFEKT` / `_B11_DEFEKT` | `0x394` / `0x396` |
| F41 | flue-gas damper fault | `EEA_FC_AK_DEFEKT` | `0x398` |
| W42 | PWM pump defective | `EEA_FC_PWM_PUMPE_DEFEKT` | `0x39a` |
| W43 / F43 | fan fault in operation | `EEA_FC_W_NG_ERR` / `EEA_FC_NG_ERR` | `0x36c` / `0x39c` |
| F44 | fan fault at standstill | `EEA_FC_NO_NG_RUHE` | `0x39e` |
| F45 | air pressure switch does not switch | `EEA_FC_NO_LDW` | `0x3a0` |
| F47 | ignition unit defective | `EEA_FC_NO_ZUEND` | `0x3a2` |
| F48 | oil / air mixture deviation | `EEA_FC_OLV_ERR` | `0x3a4` |
| F50 | unknown fault | `EEA_FC_UNKNOWN_ERROR` | `0x3a6` |
| F51 / F52 | check error, installer / manufacturer parameters | `EEA_FC_NFS_CRC_ERR` / `EEA_FC_FS_CRC_ERR` | `0x3a8` / `0x3aa` |
| F53 | supply voltage | `EEA_FC_VOLTAGE_ERR` | `0x3ac` |
| F54 | internal defect | `EEA_FC_ELEKTRONIK_ERR` | `0x3ae` |
| F55 | EEPROM faulty | `EEA_FC_EEPROM_ERR` | `0x3b0` |
| F56 | relay read-back faulty | `EEA_FC_REL_ERR` | `0x3b2` |
| F57 | internal communication | `EEA_FC_K1_MCC_MCB_ERR` (the form also offers `EEA_FC_COM_MCC_CUI_ERR` for that row, absent from `WH04370`) | `0x3b4` |
| F58 | reset remotely too often | `EEA_FC_TFE_LIMITER` | `0x3b6` |
| F70 / F71 | oil-nozzle heater too cold / contact stuck | `EEA_FC_TDHZ_COLD` / `_HOT` | `0x3c6` / `0x3c8` |

Not on the form but in the table, in the same area: `EEA_FC_4_20MA_ERR` (`0x3b8`), six
`EEA_FC_BCC_*` counters (`0x3ba`–`0x3c4`), and the bus-communication counters
`EEA_FC_EBUS_COM_TO_*` up to `0x3da`.

- **Read from the code:** the row index of each symbol, the type, the address in `WH04370`.
- **Checked:** for each of the nine numbers that have both a W row and an F row (12, 15, 16, 17,
  19, 21, 22, 36, 43), the symbol bound to the W row is the warning one (`…_W`, or `EEA_FC_W_NG_ERR`)
  and the symbol bound to the F row the fault one; every other row's symbol name fits its
  caption. A shift by one row would break this. The meaning of W12 matches the manual's alarm
  list (83314005, 1/2024-06, p. 106).
- Unlike the gas automat (`EEA_FC_<nn>`, one counter per number, [bc-fault-counters.md](bc-fault-counters.md)),
  the oil automat keeps **separate counters for the warning and the fault** of the same number.

### 4. Operating statistics and the info values i40–i48

All rows: vendor files only, not read on a bus.

The last eight rows of the statistics list are bound to the symbols below (row index counted from
the end of the list, read from the code); types from the items (7 = 16-bit, 8 = 24-bit, low byte
first). Two more symbols of the area are not on the form.

| EEPROM (`WH04370`) | Symbol | Size | Row (our words) | Panel value (manual 83314005, pp. 45–46) |
|---|---|---|---|---|
| `0x336` | `EEA_N_SHUT_OFF1` | 2 | not on the form | – |
| `0x338` | `EEA_N_SHUT_OFF2` | 2 | not on the form | – |
| `0x33a` | `EEA_N_WARMSTART` | 2 | not on the form | – |
| `0x33c` | `EEA_N_KALTSTART` | 2 | not on the form | – |
| `0x33e` | `EEA_N_BAD_ZUEND` | 2 | number of failed ignitions | – |
| **`0x340`** | **`EEA_N_FLAUSFALL`** | **2** | **number of flame losses** | **i48, "flame losses (0 … 999)", resettable** (inferred) |
| `0x342` | `EEA_H_WART_BON` | 2 | time since the last service | i45, "time since service, h × 10" (unit of the counter not established) |
| `0x344` | `EEA_N_OEL` | 3 | oil consumption, litres | i46 / i47, oil counter (× 1000 l / 0 … 999 l) |
| `0x347` | `EEA_H_BON` | 3 | burner hours | i42 / i43, burner hours (× 1000 / 0 … 999) |
| `0x34a` | `EEA_N_BON` | 3 | number of ignitions | i40 / i41, burner starts (× 1000 / 0 … 999) |
| `0x34d` | `EEA_H_PON` | 3 | boiler hours (mains on) | – |
| `0x350` | `EEA_N_PON` | 2 | number of mains-on | – |

**i48 is inferred from the meaning only:** the manual's "flame losses" and the form's "number of
flame losses" are the same words, and both are resettable. The W22 counter (`0x374`, flame lost in
operation, section 3) counts a related event and is the alternative. A read of `0x340` against
the panel's i48 decides it.

### 5. The info values on the oil form: memory, not `50 22`

The oil form creates 202 items. **24 are `50 22` register items: the eight P registers, the
fifteen A registers ([oil-series-vendor-table.md](oil-series-vendor-table.md)) and register 4157
(`0x103d`, the variant group). None of them is an info value.** Every info value of the form is a
symbol item, and every one of those symbols is in the XRAM list of `WH04370`. All rows: vendor
files only, not read on a bus.

| i (form caption) | Symbol | XRAM (`WH04370`) | Type, factor |
|---|---|---|---|
| i19 water / system pressure, bar | `USER_B_K1_USER_C_st.K1_p_anlage_u8` | `0xe31b` | unsigned byte, × 0.1 |
| i22 PWM pump set value, % | `WBV_DA_st.hydrsoll_s8` | `0xe245` | signed byte; two items: 100 − raw, and raw (which one is shown depends on a condition not traced) |
| i16 combustion-chamber pressure, mbar | `USER_B_K1_USER_C_st.K1_p_feuer_u8` | `0xe31c` | unsigned byte, × 0.1 |
| i30 flow (eSTB), °C | `USER_B_K1_USER_C_st.K1_t_vl_estb2_s8` | `0xe316` | signed byte |
| i31 flue gas, °C | `USER_B_K1_USER_C_st.K1_t_abg_estb2_s8` | `0xe317` | signed byte |
| i36 return, °C | `USER_B_K1_USER_C_st.K1_t_rl_s8` | `0xe318` | signed byte |
| i37 combustion air, °C | `USER_B_K1_USER_C_st.K1_t_vt_estb2_s8` | `0xe319` | signed byte |
| i11 load, kW | `I11_Laststellung_kW_u8` | `0xfdba` | unsigned byte; two items, × 0.2 and × 0.5 |
| i21 solenoid valves | `I21_Magnetventile_u8` | `0xfdbb` | unsigned byte |
| i10 phase | `USER_B_K1_USER_C_st.K1_vpa_phase_u8` | `0xe314` | unsigned byte |

There is no item for i48 on the form's info tab: it is on the statistics tab (section 4). The
form has no item for i40–i47 either outside the statistics tab.

What this means, and what it does not:

- **The tool gives no `50 22` number for i19, i22 or i48.** Whether the oil firmware answers one
  is not determinable from the tool. The tool's absence proves nothing: the reporter's automat
  answers `0x000d` (flow, i30) and `0x0016` (return) ([wtc-ob-third-party-reads.md](wtc-ob-third-party-reads.md)),
  and the oil form reads neither. The gas form does not read its pump rate as a register either
  (RAM `0xed`, [boiler-firing-values.md](boiler-firing-values.md)).
- **How the tool would address these XRAM bytes on the oil automat is not determined.** On the
  gas automat the area-3 read carries the low byte only and the whole XRAM list sits in one page,
  `0xf0xx` ([automat-firmware-tables.md](automat-firmware-tables.md)). The oil XRAM list spans
  `0xe1xx` to `0xfdxx`, so the low byte alone is ambiguous, and whether the tool adds a page item
  was not traced. No XRAM read is proposed below for that reason.
  *Traced since (2026-12-16):* the tool sends the high byte as a `06 <high>` page item, because
  `WH04370` sets `XRAM_PAGE_DEFAULT` to `0xe0`; the read of the block `0xe316`–`0xe31c` and its
  check are in [wtc-ob-xram-reads.md](wtc-ob-xram-reads.md).

## Proposal: reads the WTC-OB owner could try

A proposal for the third party, not sent. Read-only (`50 00`, EEPROM, area 2), burner off, one
request at a time, a few seconds apart, the panel value written down first. IDs computed with the
check-byte routine of `scripts/register-survey.py` (`crc`), which reproduces `ec 06 02 92 00` and
`87 b2 43`. Each answer starts with the status byte (`00` so far), left out below. All reads are
12 bytes or fewer, the largest size already answered by this automat.

**The `06 <high>` page item has not been used on this automat yet** (every oil read so far was
below `0x100`). The first command is therefore a 2-byte read; if it does not answer, stop there.

| # | What | Command | Compare with |
|---|---|---|---|
| 1 | flame-loss counter, `0x340`, 2 bytes | `ebusctl hex 08500005e006031240` | panel i48: the two bytes, low first, should equal it |
| 2 | statistics `0x33e`–`0x349`, 12 bytes | `ebusctl hex 08500005520603b23e` | bytes 2–3 = i48 again; bytes 6–8 = oil counter (i46 × 1000 + i47 litres); bytes 9–11 = burner hours (i42 × 1000 + i43); bytes 4–5 = hours since service (against i45) |
| 3 | statistics `0x34a`–`0x351`, 8 bytes | `ebusctl hex 08500005ae0603724a` | bytes 0–2 = burner starts (i40 × 1000 + i41); then mains-on hours (3 bytes) and mains-on count (2 bytes), no panel value |
| 4 | F12 and W12 counters, `0x354`–`0x357` | `ebusctl hex 08500005c806033254` | bytes 0–1 = F12 count, bytes 2–3 = W12 count; at least the number of W12 / F12 in the panel's fault memory (p. 104) |
| 5 | history pointer, `0x2bc`, 1 byte | `ebusctl hex 0850000510060202bc` | a number 1 … 16 (*p*); outside that range, stop and report the byte: the layout differs |
| 6 | newest history entry, entry *p*, 12 + 4 bytes | the two commands of row *p* below | the panel's fault memory, fault 1: byte 0 = code (W12 expected as `0c`, an F code as `80` + number; `00` = empty entry, stop there), byte 1 = phase, byte 2 = load × 0.5 kW, bytes 7–11 = flow, flue gas, outside, hot water, combustion air (signed °C) |

Commands for row 6 (entry *p* at `0x1bc` + 16 × (*p* − 1)); entry 5 crosses `0x200` and is split
at the boundary into 4 + 12 bytes, a split not tried on this automat:

| *p* | First part | Second part |
|---|---|---|
| 1 | `ebusctl hex 08500005f40601b2bc` | `ebusctl hex 0850000570060132c8` |
| 2 | `ebusctl hex 08500005840601b2cc` | `ebusctl hex 0850000560060132d8` |
| 3 | `ebusctl hex 08500005940601b2dc` | `ebusctl hex 0850000550060132e8` |
| 4 | `ebusctl hex 08500005a40601b2ec` | `ebusctl hex 0850000540060132f8` |
| 5 | `ebusctl hex 0850000544060132fc` (4 bytes) | `ebusctl hex 08500005d00602b200` (12 bytes) |
| 6 | `ebusctl hex 08500005dc0602b20c` | `ebusctl hex 085000053806023218` |
| 7 | `ebusctl hex 08500005cc0602b21c` | `ebusctl hex 085000050806023228` |
| 8 | `ebusctl hex 08500005fc0602b22c` | `ebusctl hex 085000051806023238` |
| 9 | `ebusctl hex 08500005ec0602b23c` | `ebusctl hex 085000056806023248` |
| 10 | `ebusctl hex 085000059c0602b24c` | `ebusctl hex 085000057806023258` |
| 11 | `ebusctl hex 085000058c0602b25c` | `ebusctl hex 085000054806023268` |
| 12 | `ebusctl hex 08500005bc0602b26c` | `ebusctl hex 085000055806023278` |
| 13 | `ebusctl hex 08500005ac0602b27c` | `ebusctl hex 08500005a806023288` |
| 14 | `ebusctl hex 085000055c0602b28c` | `ebusctl hex 08500005b806023298` |
| 15 | `ebusctl hex 085000054c0602b29c` | `ebusctl hex 0850000588060232a8` |
| 16 | `ebusctl hex 085000057c0602b2ac` | `ebusctl hex 0850000598060232b8` |

If reads 1–3 match the panel, the `WH04370` layout holds for the statistics area of 05.20 as it
did for the parameter block, and the history and counter addresses become likely too.

## Equipment

- Third party: one oil boiler WTC-OB 35-B, automat scan `W`, software `0520`, hardware `5103`.
  Nothing of this record was read on it.
- Vendor diagnosis program 5.5.19 (installer copy) and the oil table `WH04370`; nothing run.
- WTC-OB 20 … 35-B installation manual 83314005, 1/2024-06: info list pp. 45–46, alarm W12 p. 106,
  read on the vendor's partner portal on 2026-12-14.

## Date

2026-12-14.

### Second proposal (2026-12-14, after the reporter's answer of 13:39 UTC)

A proposal for the third party, not sent. Read-only, same conditions as above. The reads of the
first proposal answered (see the top of this record); two questions remain that a read can
settle:

| # | What | Command | Compare with |
|---|---|---|---|
| 7 | F22 and W22 counters (flame lost in operation), `0x372`–`0x375` | `ebusctl hex 08500005ee06033272` | bytes 0–1 = F22 count, bytes 2–3 = W22 count; if both are 0 as i48 and `0x340`, the read does not separate them, and a later read after a flame loss would |
| 8 | the status broadcast through one burner run | `ebusctl grab result all` (or ebusd's log of `50 0a`), with the time of each telegram | the phase (byte 1) and the flame / valve bits (byte 2) from the start to the end of a run; the panel's i10 at the same moments |

The check byte `ee` comes from the same routine (`06 03 32 72`); it reproduces `e0` of read 1.

## Reads of the definitions

`08.w.ob.HW5103` reads every history entry in two parts, bytes 0–3 and bytes 4–15, the split the
reporter used for entry 5 (the only entry read), rather than the 12 + 4 split of the proposal
above. Check bytes computed with `scripts/register-survey.py` (`crc`); entry 5 gives the two
requests the reporter sent.

| Entry | Address | Bytes 0–3 (`50 00` to `08`) | Bytes 4–15 |
|---|---|---|---|
| 1 | `0x1bc` | `04 06 01 32 bc` | `88 06 01 b2 c0` |
| 2 | `0x1cc` | `74 06 01 32 cc` | `98 06 01 b2 d0` |
| 3 | `0x1dc` | `64 06 01 32 dc` | `a8 06 01 b2 e0` |
| 4 | `0x1ec` | `54 06 01 32 ec` | `b8 06 01 b2 f0` |
| 5 | `0x1fc` | `44 06 01 32 fc` | `d0 06 02 b2 00` |
| 6 | `0x20c` | `2c 06 02 32 0c` | `c0 06 02 b2 10` |
| 7 | `0x21c` | `3c 06 02 32 1c` | `f0 06 02 b2 20` |
| 8 | `0x22c` | `0c 06 02 32 2c` | `e0 06 02 b2 30` |
| 9 | `0x23c` | `1c 06 02 32 3c` | `90 06 02 b2 40` |
| 10 | `0x24c` | `6c 06 02 32 4c` | `80 06 02 b2 50` |
| 11 | `0x25c` | `7c 06 02 32 5c` | `b0 06 02 b2 60` |
| 12 | `0x26c` | `4c 06 02 32 6c` | `a0 06 02 b2 70` |
| 13 | `0x27c` | `5c 06 02 32 7c` | `50 06 02 b2 80` |
| 14 | `0x28c` | `ac 06 02 32 8c` | `40 06 02 b2 90` |
| 15 | `0x29c` | `bc 06 02 32 9c` | `70 06 02 b2 a0` |
| 16 | `0x2ac` | `8c 06 02 32 ac` | `60 06 02 b2 b0` |

Only the requests of entry 5 were sent on a bus (by the reporter); the others are computed.

## Not verified

- **Anything on a bus here.** No read of any WTC-OB was made from this project; the reporter's
  reads of 13:39 UTC (third-party data) cover the statistics `0x33e`–`0x351`, the F12 / W12
  counters, the pointer and entry 5 only.
- **Software 05.20:** all addresses are those of `WH04370`; the 05.xx table is not shipped. The
  reporter's reads confirm the areas they cover; every other address (the other fault counters,
  `0x336`–`0x33d`) rests on the 04.xx table only.
- **The meaning of bit 7 of the history code for a fault** (a W12 read `0c`, bit 7 clear; no F
  code seen).
- **The order of the history** (first column = most recent: one reading, pointer 5 = the panel's
  fault 1) and the meaning of the pointer when no fault was ever stored.
- **How the oil form packs its byte items into requests** (inferred from the gas form's 10-byte
  requests).
- **i48 = `EEA_N_FLAUSFALL`** (from meaning; the reporter's read gives 0 against i48 0, which does
  not tell it from the W22 counter, nor does `0x372` read 0 since), the unit of `EEA_H_WART_BON`
  (340, equal to the burner hours; hours, since the reporter corrected i45 to 34 on 2026-12-14,
  [wtc-ob-third-party-reads.md](wtc-ob-third-party-reads.md)), and which of the two i22 items the form shows.
- **Any `50 22` number for i19, i22, i48.** How the oil XRAM is addressed by a `50 00` read was
  traced from the tool since ([wtc-ob-xram-reads.md](wtc-ob-xram-reads.md)); not read on a bus.
