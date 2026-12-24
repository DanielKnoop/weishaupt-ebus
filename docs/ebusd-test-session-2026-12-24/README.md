# Read-only ebusd window of 2026-12-24: 8 reads

Run on 2026-12-24, all answered with the bytes expected: results in
[bc-packed-parameters.md](../../evidence/bc-packed-parameters.md). What follows is the plan as written before. The requests of `InstallerParameters6` to `9` of `bc1` and `bc2`
([bc-packed-parameters.md](../../evidence/bc-packed-parameters.md)) have never been seen answered. ebusd will poll
`InstallerParameters8` by itself, so its answer is needed before the next release. `InstallerParameters9` is read
raw here: the condition on the flue gas damper is not in this file.

`probe/j-installer-parameters.csv`: four memory reads (`50 00`, EEPROM) at `08` and `18`, all bytes of which are
already read by the established `InstallerParameters1` to `5`.

## Expected, from the answers of 2026-11-22

| Request | `08` | `18` |
|---|---|---|
| `f4 b2 30` | `00 32 32 64 62 25 14 28 19 01 3c 1e 50` | the same, with `63` for `62` if P49 is still 6 s |
| `fa b2 3e` | `00 17 64 64 03 09 08 0d 21 a1 41 22 a7` | the same |
| `f3 32 4b 02 23` | `00 c2 01 15 55 00` | `00 c2 02 15 45 00` |
| `4f 12 47` | `00 41 22` | `00 41 22` |

The first byte may also be the number of bytes asked for (a rule seen when the data read 0). Another data byte is
a setting changed since, to compare with the display, or a wrong request.

## Steps

As on 2026-12-23 ([README](../ebusd-test-session-2026-12-23/README.md), "Steps" and "Stop rule"), on the owner's
word: bridge stopped, stock eBUSd add-on with this file only and
`--configpath=/config/<folder> --pollinterval=1 --mqtthost=localhost --device=<the bridge's>`, two full rounds
(about 16 s each), stock add-on stopped and uninstalled, bridge started, all 10 circuits back. Outage about 2
minutes. Heating need not run: these are settings.

**Outcome.** All four answered on both boilers: record and fixtures, the release may go. `f3 32 4b 02 23` not
answered: the condition is withdrawn before the release.
