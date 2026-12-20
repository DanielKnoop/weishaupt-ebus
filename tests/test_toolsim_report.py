"""Report of a batch run on the tool simulator (scripts/toolsim_report.py), on a log written as
scripts/toolsim.py writes it."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import toolsim_report as tr  # noqa: E402

LOG = """\
2026-12-18 16:00:00.000 [-] tool connected from 127.0.0.1
2026-12-18 16:00:01.000 [-] --- step 1 start: FS#1+2 Engineer HC: 341 8.0 -> 23.4
2026-12-18 16:00:02.000 [step 1: FS#1+2 Engineer HC: 341 8.0 -> 23.4] ff 35 0903 04 2b 01 ea 00  / 00   WRITE 299 (0x012b) = 234 (0x00ea) (09 03), was 0050
2026-12-18 16:00:02.100 [step 1: FS#1+2 Engineer HC: 341 8.0 -> 23.4] ff 35 0903 04 3b 01 ff ff  / 00   WRITE 315 (0x013b) = 65535 (0xffff) (09 03), was -
2026-12-18 16:00:02.200 [step 1: FS#1+2 Engineer HC: 341 8.0 -> 23.4] cyclic ka/Status (ka-status)
2026-12-18 16:00:03.000 [step 1: FS#1+2 Engineer HC: 341 8.0 -> 23.4] ff 35 0902 03 0f 01 02  / 02 00 80  read 271 (09 02); unknown register 271 (0x010f) answered 8000
2026-12-18 16:00:03.100 [step 1: FS#1+2 Engineer HC: 341 8.0 -> 23.4] ff 35 0902 03 0f 01 02  / 02 00 80  read 271 (09 02); unknown register 271 (0x010f) answered 8000
2026-12-18 16:00:04.000 [step 1: FS#1+2 Engineer HC: 341 8.0 -> 23.4] --- step 1 end:\x20
2026-12-18 16:00:05.000 [-] ff 35 0903 04 2b 01 50 00  / 00   WRITE 299 (0x012b) = 80 (0x0050) (09 03), was 00ea
2026-12-18 16:00:06.000 [-] --- step 2 start: FS#1+2 Heating 1: Mon 1 on 06:30 -> 12:30
2026-12-18 16:00:07.000 [step 2: FS#1+2 Heating 1: Mon 1 on 06:30 -> 12:30] ff 35 0903 04 10 14 48 32  / 00   WRITE 5136 (0x1410) = 12872 (0x3248) (09 03), was 1a48
2026-12-18 16:00:08.000 [step 2: FS#1+2 Heating 1: Mon 1 on 06:30 -> 12:30] link stalled: 3 symbols dropped
2026-12-18 16:00:09.000 [-] --- step 3 start: FS#3 User: read only
"""

DEFS = {
    (0x35, 299): {"name": "fs1/SupplyMinTemp", "write": "5023",
                  "fields": ["value", "", "UIN", "10", "", "°C", "", ""]},
    (0x35, 0x1410): {"name": "fs1/HCProgram1Mon1", "write": "5023",
                     "fields": ["totime", "", "TTQ", "", "", "", "", "", "toenabled", "", "BI7", "0=Enabled;1=Disabled"]},
    (0x35, 274): {"name": "fs1/OperatingMode", "write": None,
                  "fields": ["value", "", "UIN", "1=Standby;11=HeatingProgram1;12=HeatingProgram2"]},
}


class Report(unittest.TestCase):
    def setUp(self):
        self.steps = tr.parse_steps(LOG.splitlines(True))

    def test_steps_and_boundaries(self):
        self.assertEqual([s["n"] for s in self.steps], [1, 2, 3])
        self.assertTrue(self.steps[0]["ended"])
        self.assertFalse(self.steps[1]["ended"])
        # the write between steps 1 and 2 belongs to no step
        writes, unknown, trouble = tr.step_events(self.steps[0])
        self.assertEqual([(w["reg"], w["val"], w["was"]) for w in writes], [(299, 234, "0050"), (315, 65535, "-")])
        self.assertEqual(writes[0]["data"], ["2b", "01", "ea", "00"])
        self.assertEqual(unknown, [("35", 271)])
        self.assertEqual(trouble, [])
        self.assertEqual(tr.step_events(self.steps[1])[2], ["link stalled: 3 symbols dropped"])

    def test_summary(self):
        md = tr.summary(self.steps)
        self.assertIn("| 1 | FS#1+2 Engineer HC: 341 8.0 -> 23.4 | 3 s | 2 | 1 |  |", md)
        self.assertIn("| 2 | FS#1+2 Heating 1: Mon 1 on 06:30 -> 12:30 | interrupted | 1 | 0 |  |", md)

    def test_coverage(self):
        lines = LOG.splitlines(True) + [
            "2026-12-18 16:01:00.000 [-] --- step 4 start: boiler 08 Statistic\n",
            "2026-12-18 16:01:01.000 [step 4: boiler 08 Statistic] ff 08 5022 05 9a 01 01 00  / 04 00 00 10 00"
            "  read 410,1\n",
            "2026-12-18 16:01:02.000 [step 4: boiler 08 Statistic] ff 08 5000 05 09 a2 0e 02 2d  EEPROM 0x000e+11;"
            " unknown bytes, not answered: 2:000e 2:000f 2:0010 2:0018: no answer\n",
            "2026-12-18 16:01:03.000 [step 4: boiler 08 Statistic] ff 26 0704 00  no device at 26: no answer\n",
            "2026-12-18 16:01:04.000 [step 4: boiler 08 Statistic] --- step 4 end: \n",
        ]
        md = tr.coverage(tr.parse_steps(lines), DEFS)
        self.assertIn("| 1 | FS#1+2 Engineer HC: 341 8.0 -> 23.4 | 35 | 4 | 1 | 271 | — |", md)
        self.assertIn("| 4 | boiler 08 Statistic | 08 | 2 | 2 | — | 4 |", md)
        self.assertIn("- `35`: 1 registers: 271", md)
        self.assertIn("- `08`: 4 memory bytes: 2:000e-0010, 2:0018", md)
        self.assertIn("- no device in the profile at: 26", md)
        self.assertEqual(tr.coverage(tr.parse_steps(lines), DEFS, {4}).count("| 35 |"), 0)

    def test_decode(self):
        self.assertEqual(tr.decode(DEFS[(0x35, 299)]["fields"], [0xEA, 0x00]), "23.4")
        self.assertEqual(tr.decode(DEFS[(0x35, 0x1410)]["fields"], [0x48, 0x32]), "to 18:00, from 12:30")
        self.assertEqual(tr.decode(DEFS[(0x35, 0x1410)]["fields"], [0x80, 0x80]), "to unused, from unused")
        self.assertEqual(tr.decode(DEFS[(0x35, 274)]["fields"], [0x0C, 0x00]), "12 (HeatingProgram2)")
        self.assertEqual(tr.decode(DEFS[(0x35, 274)]["fields"], [0x0E, 0x00]), "14 (not in the list)")

    def test_markdown(self):
        md = tr.report(self.steps, DEFS)
        self.assertIn("### Step 1: FS#1+2 Engineer HC: 341 8.0 -> 23.4", md)
        self.assertIn("| 35 | 299 (0x012b) | `2b 01 ea 00` (09 03) | 23.4 | 0x0050 → 0x00ea | fs1/SupplyMinTemp | 50 23 |", md)
        self.assertIn("| 35 | 315 (0x013b) | `3b 01 ff ff` (09 03) |  | - → 0xffff | none | — |", md)
        self.assertIn("Not available in the state (answered 0x8000): 35 register 271.", md)
        self.assertIn("*No end marker: the step was interrupted.*", md)
        self.assertIn("### Step 3: FS#3 User: read only\n\n*No end marker", md)
        self.assertNotIn("0x0050 → 0x0050", md)
        self.assertEqual(tr.report(self.steps, DEFS, {2}).count("### Step"), 1)

    def test_definitions_from_a_tree(self):
        tree = os.environ.get("BENCH_TREE")
        if not tree:
            self.skipTest("BENCH_TREE: a release CSV tree")
        defs = tr.load_definitions(tree)
        self.assertEqual(defs[(0x35, 299)]["write"], "5023")
        self.assertEqual(defs[(0x35, 0x1410)]["name"].split("/")[1], "HCProgram1Mon1")



class MemoryWrites(unittest.TestCase):
    def test_memory_write_in_the_step_table(self):
        lines = [
            "2026-12-19 10:00:00.000 [-] --- step 1 start: boiler menu write",
            "2026-12-19 10:00:01.000 [step 1: boiler menu write] ff 03 5001 04 48 02 45 64  ACK  MEM WRITE 2:0045=64 (was 2a)",
            "2026-12-19 10:00:02.000 [step 1: boiler menu write] --- step 1 end: ",
        ]
        steps = tr.parse_steps(lines)
        writes, _, _ = tr.step_events(steps[0])
        self.assertEqual(writes, [{"dst": "03", "svc": "5001", "mem": "2:0045=64 (was 2a)",
                                   "data": ["48", "02", "45", "64"]}])
        self.assertIn("| 03 (master) | memory | `48 02 45 64` (50 01) | 2:0045=64 (was 2a) |",
                      tr.report(steps, {}))


if __name__ == "__main__":
    unittest.main()
