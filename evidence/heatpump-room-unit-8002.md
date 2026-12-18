# Room unit 8002 with a Weishaupt heat pump (third party, 2026-10)

Source: a pull request on its author's own fork,
[rouzbeh/ebusd-configuration#1](https://github.com/rouzbeh/ebusd-configuration/pull/1)
(2026-10-30, branch `weishaupt-heatpump`). This project's contact session read it on 2026-12-18 and
compared it with the 3.5.0 files. Nothing here was read on this project's bus. The author published
the definitions he checked against the display, but no telegrams.

## Equipment

- Room unit `Kromschroeder;W;8002` at `35`.
- A Weishaupt heat pump at `f6` (manufacturer byte `0x00`), model not named.
  john30/ebusd-configuration#461 shows the same 8002 with a WWP L7.
- 26 read-only `50 22` messages. The author states that each value equals the display.

## Check bytes

- **All 26 requests carry the check byte of our routine** ([register-crc.md](register-crc.md)).
- **The author reports that a read gave the same answer with the right check byte, with `00` and
  with a wrong byte,** on both the 8002 and the heat pump. This is his statement; no telegrams were
  published.
- **This is a counterpoint to the WTC 25-A**, which did not answer a `50 00` read with a wrong
  byte. The rule may differ by device family.

## Against `35.w.fs1` (3.5.0)

- **Shared:**
  - 13 registers: `0x0112`, `0x0116`, `0x0181`, `0x028a`, the six holiday dates, `0x013d`,
    `0x0b9a` and `0x0b9b`;
  - the seven program-1 day registers `0x1410`–`0x1470`. His reads skip the enabled bit 7.
- **Not in our files:**
  - `0x006d`, presence;
  - `0x06a7`, active room target;
  - `0x06a8`, room temperature;
  - `0x06b1`, DHW target;
  - `0x06bf`, normal setpoint (P112);
  - `0x06c1`, setback setpoint (P113).

  `0x06a7`, `0x06a8` and `0x06b1` are also among the WWP writes to `f1` on
  john30/ebusd-configuration#461.
- **Conflict on `0x028a`:** he reads it as the DHW minimum (P573); our file has the reduced DHW
  setpoint (P133). Open.
- **Mode 20:** he names it "standbyWtc", without evidence. Our `OperatingMode` has no value 20.
- **Coverage:** `35.w.fs1` loads for `W;8002` at `35`. Its room temperature and setpoint
  registers (`0x0005`, `0x0008`, `0x0011`–`0x0013`) probably answer `0x8000` on this unit, so
  3.5.0 covers only the shared registers there. Not verified.

## Presence `0x006d`

This is the third independent source, after the esp-ebus WTC-60 writes and the WCM-COM's ID 109
([wcm-com.md](wcm-com.md)). The polarity is the same: 1 = absent. It is the first source tied to
the physical absence button on the unit. While absent, `0x06a7` drops to the setback setpoint.

**Not established:** whether pressing the button puts a `50 23` write on the bus.

## Not verified

- No telegram or answer byte is published.
- The heat pump model is not named.
