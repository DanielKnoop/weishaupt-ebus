# Read-only ebusd window of 2026-12-23: 16 reads

Run on 2026-12-23: results in
[ebusd-test-session-2026-12-23.md](../../evidence/ebusd-test-session-2026-12-23.md). Plan item: the 94 registers of
[vendor-tool-simulator-2026-12-22.md](../../evidence/vendor-tool-simulator-2026-12-22.md) and the 142
fields without an answer of
[vendor-tool-window-catalogue-2026-12-22.md](../../evidence/vendor-tool-window-catalogue-2026-12-22.md).

## What is left to read

Checked against every read on record, both lists are nearly empty:

- **The 94 registers.** They are what the *simulator* did not hold. 42 are the hot-water and
  circulation programmes of `15`, read on all slots
  ([modules-programs.md](../../evidence/modules-programs.md)); 320 at `15` is defined
  (`ka/DHWSwitchDiff`); the other 51 were read by the survey or the windows of 2026-12-18 and
  2026-12-19. None is left.
- **The 142 fields.** 84 are the same programmes of `15`. 11 at the room units: 3 at `35` was read on
  2026-12-19, so 10 registers are left, 1193 and 1257 at `35` and 3, 45, 303, 304, 443, 444, 2560,
  2578 at `f5`. 47 at `08`: the End user block was read on 2026-12-19, and RAM `0x5e`, `0x6e` and XRAM
  `0x7c` are on record ([automat-statistics-inventory.md](../../evidence/automat-statistics-inventory.md));
  six items are left, read at `08` and `18`.

| File | Reads | Content |
|---|---|---|
| `probe/h-room-units.csv` | 10 | the registers above, `09 02` |
| `probe/i-boilers.csv` | 6 | RAM `0x6f`, `0x71`, `0x72`, `0x74`, XRAM `0x77`, `0xb3`–`0xb4`, `50 00`, at `08` and `18` |

**Left out:** the RAM block `0x2f`–`0x45` (34 fields, Manufacturer tab). It is likely the image of the
EEPROM block already read, and a raw read of page 0 restarted a contributor's boiler
([third-party-forum-and-repositories.md](../../evidence/third-party-forum-and-repositories.md)): not
worth the risk. Never: register 2970 and any read that needs a write first.

## Checks made

`mkprobe.py` gives back four identifiers on record. Stock ebusd v26.1 loads 16 messages, none of them a
write. On the simulated bus it sent these 16 requests and no other.

## Steps

Those of 2026-12-19, on the owner's word: stock eBUSd add-on, files compared with `probe/SHA256SUMS`,
`--configpath=/config/<folder> --pollinterval=1 --mqtthost=localhost --device=<the bridge's>`, never
`--enablehex`, `--mqttport`, `--scanconfig` or a port. Bridge stopped for two full rounds (about
32 s each by the pace of 2026-12-18), so an outage of about 2 to 3 minutes. The boilers must be on.

**Stop rule.** `00 80`, `18 fc` and `ff ff` are answers; a send error is noted and the read taken from
the other round. Anything else (a write, a device scan by ebusd, a lost signal, a boiler that restarts
or shows a fault): stop ebusd at once and start the bridge. If it is not `online` in 2 minutes, restart
that add-on once, then call the owner. The stock add-on is uninstalled in every case. Afterwards all
10 circuits must be back, `bc1` and `bc2` included.
