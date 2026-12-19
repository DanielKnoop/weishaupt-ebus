# Vendor tool write tests on the simulator, 2026-12-19

The batches of [vendor-tool-write-tests.md](../docs/vendor-tool-write-tests.md), run one at a time
on the owner's go. The vendor service tool (version 5.5.19) ran on a PC with no eBUS adapter,
connected over TCP ("Mobile") to the simulator on our installation's profile
(`two-wtc-gb-manager-two-em`). No real bus took part. Times are the simulator's.

## Restart onto the new code

The simulator was restarted onto the code with `unset` and the `50 01` handling. The reloaded state
was `identical` to the state saved before the restart; it listened on one address for the PC only
and held no serial device.

## W0: connection proof (no write)

- First run: the test value was set on register 12 at `35`, which the first room unit's Process
  values tab does not read. The tool showed 11.2 °C, the recorded mixed outside temperature
  (register 2586) answered by the simulator, read from the PC between the step markers. Not the
  planned proof: run again.
- Second run: test value −33.0 °C (`0xfeb6`) on register 2586. The tool showed "Mixed external
  temperature" −33.0 °C; the log holds `ff 35 09 02 03 1a 0a 02` answered `b6 fe` between the
  markers. The tool's options showed interface W-EA/Modem, connection Mobile, no COM port. No
  write in the log. Restored: `identical`.

## W1: room unit `35`, User, field 112 (normal room temperature, register 5)

| Step | Action | Tool shows | Frame in the log | As planned |
|---|---|---|---|---|
| 0 | connection proof, test value −33.1 °C (`0xfeb5`) on 2586 | −33.1 °C | `09 02` reads of 2586 answered `b5 fe`; no write | yes |
| 1 | User, Read | 112 = 21.0 °C | reads only | yes |
| 2 | 112: 21.0 → 21.5, Write, Read | no dialog; 21.5 °C read back | `ff 35 09 03 04 05 00 d7 00`, the only write (register 5: 210 → 215) | yes |
| 3 | 112: 21.5 → 21.0, Write, Read | 21.0 °C | `ff 35 09 03 04 05 00 d2 00`, the only write (215 → 210) | yes |

After step 3 the state was `identical` to the state saved before the batch, with no restore
command needed.

Against ours: the tool writes register 5 of `35` with the value bytes of our write message
(`ff 35 50 23 05 <check> 05 00 d7 00` for 21.5 °C), unsigned tenths; the User tab writes only the
changed field (no extra write, unlike the Engineer HC tab of batch 1). Confirms the comparison's
row for this register.
