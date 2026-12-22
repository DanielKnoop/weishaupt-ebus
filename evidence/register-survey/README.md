# Register survey of 2026-11-19: raw answers

The read-only survey of [register-survey-plan.md](../register-survey-plan.md), as the script
logged it, unchanged from the files it wrote. Checked for AGENTS.md rule 4 on 2026-12-22: the files
hold bus addresses, register numbers, request and answer bytes, local times and the burner state
only; no name, IP address, host name or serial number. The survey ran on one installation of two
WTC 250 boilers with a WCM-KA system manager, two WCM-EM modules and WCM-FS room units.

| File | Holds |
|---|---|
| `register-survey-pass1-requests.csv`, `-results.csv`, `-progress.log` | pass 1: `08` one register per request, `15`, `51`, `35` four registers per request |
| `register-survey-pass2-requests.csv`, `-results.csv`, `-progress.log` | pass 2: the registers that answered in pass 1, asked of `18`, `52`, `75`, `f5`, plus two memory reads |

How to read a results row: `zz` is the target address, `reg_dec` / `reg_hex` the register (low byte
first), `request` the telegram sent, `raw` the answer's data bytes (`lo hi`, `00 80` = not
available), `status` `ok` or `error` (no answer). Two request forms:

- **Single** (`hex 08502203<crc><lo><hi>`, the boilers): the answer is the two bytes of that
  register.
- **Grouped** (`hex 15502209<crc><r1><r2><r3><r4>`, the `50 22` read of four registers): one
  answer of eight bytes, in request order. The results file has one row per register with the same
  `chunk`, `seq`, time and `request`; its `raw` is that register's two bytes of the grouped answer.
  The rows of a request are consecutive, in the order of `registers` in the requests file.

A record that cites an answer of this survey quotes the register, the request form and the bytes.
