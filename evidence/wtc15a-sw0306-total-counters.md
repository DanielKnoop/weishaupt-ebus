# WTC 15-A SW0306 HW0301 – total burner counters

Read-only observations on one WTC 15-A, identified at 08 with software
03.06 and hardware 03.01, answering memory reads at f6. The October
capture was taken around 09:29. The first two December B2 reads were at 11:59:05
and 11:59:11 respectively (local time). Bus CRCs are omitted.
Each reply below includes the length (0d) and status (00) before 12 data bytes.

| Date | Request | Reply |
| --- | --- | --- |
| 2026-10-31 | 31 f6 50 00 03 20 b2 e4 | 0d 00 09 00 c0 0a 00 09 00 0e a3 02 54 63 |
| 2026-12-24 | 31 f6 50 00 03 20 b2 e4 | 0d 00 09 00 d3 0a 00 09 00 1c a8 02 81 64 |
| 2026-10-31 | 31 f6 50 00 03 34 b2 f0 | 0d 00 dc fb 03 ff ff ff ff ff ff ff ff ff |
| 2026-12-24 | 31 f6 50 00 03 34 b2 f0 | 0d 00 b2 03 04 ff ff ff ff ff ff ff ff ff |

Counting from zero after the status byte, use offsets 10–11 of the E4 block
for hours and offsets 0–2 of the F0 block for starts. Ignore the remaining bytes.

B2 EE–EF as unsigned little-endian hours gives 25428 and 25729.
B2 F0–F2 as unsigned little-endian starts gives 261084 and 263090.
The panel showed I42/I43 of 254/254 in October and 256/257 on Dec 24
at 11:42, before the 11:59 reads. Integer division by 1024 and 100
respectively reproduces those coarse readings. Expose both raw totals.

The increases of 2006 starts and 301 hours agree with I40 changing from
853 to 859 modulo 1000 and I41 from 210 to 255 modulo 256.
This comparison does not establish the precise instant of rollover.
Do not add the resettable counters to the totals.

## Independent check after loading the definitions

On 2026-12-24 at 12:18, the ebusd cache and Home Assistant both showed
263091 starts and 25729 h. I40 in the ebusd cache had advanced to 860,
one more start than at 11:59, and I41 was still 255. This is a check of
the same two reads through both consumers. The table above contains the
first four recorded replies used for replay.

## I41 at the byte boundary on 2026-12-24

These two complete replies come from the ebusd cache. The first is an
earlier reading with I40 at 841 and I41 at 255 h, confirmed for I41 on
the panel. Only the decoded values survive for the 13:20:45 poll below.
The second reply shows 863 starts and 0 h after the rollover.

| Date | Request | Reply |
| --- | --- | --- |
| 2026-12-24 | 31 f6 50 00 03 68 b3 f0 | 0d 00 03 ff 35 03 03 49 ff 36 0f 00 ff 00 |
| 2026-12-24 | 31 f6 50 00 03 68 b3 f0 | 0d 00 ff ff 36 03 03 5f 00 0a ff 00 ff 00 |

In the reply after the length byte, bytes 5 and 6 give I40 in big-endian
order (zero-based, including status at byte 0). Byte 7 gives I41. Here
`ff` means 255 h. Using `UCH` would lose that reading, so the fixture
checks that `U1L` preserves it.

## I43 across the I41 rollover on 2026-12-24

The last I43 reading before the rollover and the first one afterwards
bracket the change in I41. Times are local (CET). A dash means that the
counter was not sampled in that observation.

| Time | I40 starts | I41 hours | I43 hours | Source |
| --- | ---: | ---: | ---: | --- |
| 13:17:56 | — | — | 25729 | Home Assistant integration, original reading timestamp |
| 13:20:45 | 863 | 255 | — | ebusd Counters poll |
| 13:29:46 | 863 | 0 | — | ebusd Counters poll |
| 13:33:56 | 863 | 0 | — | ebusd Counters poll after restart |
| 13:45:35 | — | — | 25730 | ebusd TotalBurnerHours read |

I40 remained at 863 across the two polls that bound the rollover.
The first zero preceded the ebusd restart at 13:33:35. The value of
25729 h shown again in Home Assistant after reconnection was the earlier
reading. A fresh read at 13:45:35 returned the following block.

| Date | Request | Reply |
| --- | --- | --- |
| 2026-12-24 | 31 f6 50 00 03 20 b2 e4 | 0d 00 09 00 d3 0a 00 09 00 1e a8 02 82 64 |

The last two bytes at B2 EE–EF changed from `81 64` in the 11:59:05
capture to `82 64` here. Decoded little-endian, I43 advanced by one
whole hour from 25729 to 25730 across the observed I41 rollover.
The sampling intervals leave the exact time of the I43 increment open.

This mapping is specific to SW0306. Only the two recorded block requests
are covered. No write operation is involved.
