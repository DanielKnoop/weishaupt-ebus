"""Tests for scripts/toolsim_statediff.py: the check of a write batch and of its restore."""
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import toolsim_statediff as sd  # noqa: E402

BEFORE = {"35": {"regs": {"5": 210, "274": 11}, "mem": {}},
          "08": {"regs": {}, "mem": {"2:0010": 0x2a}}}


class StateDiff(unittest.TestCase):
    def test_identical(self):
        self.assertEqual(sd.diff(BEFORE, json.loads(json.dumps(BEFORE))), [])

    def test_changes(self):
        after = json.loads(json.dumps(BEFORE))
        after["35"]["regs"]["5"] = 215          # written
        after["35"]["regs"]["2970"] = 0         # a register the state did not hold
        after["08"]["mem"]["2:0010"] = 0x2b
        self.assertEqual(sd.diff(BEFORE, after), [
            "08 mem 2:0010: 2a -> 2b",
            "35 reg 5 (0x0005): 00d2 -> 00d7",
            "35 reg 2970 (0x0b9a): - -> 0000",
        ])

    def test_exit_status(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = os.path.join(d, "a.json"), os.path.join(d, "b.json")
            for p, s in ((a, BEFORE), (b, BEFORE)):
                with open(p, "w") as f:
                    json.dump(s, f)
            self.assertEqual(sd.main(["x", a, b]), 0)
            changed = json.loads(json.dumps(BEFORE))
            changed["35"]["regs"]["274"] = 12
            with open(b, "w") as f:
                json.dump(changed, f)
            self.assertEqual(sd.main(["x", a, b]), 1)

    def test_restore_commands(self):
        after = json.loads(json.dumps(BEFORE))
        after["35"]["regs"]["5"] = 215
        after["35"]["regs"]["2970"] = 0
        after["08"]["mem"]["2:0010"] = 0x2b
        after["08"]["mem"]["2:0011"] = 0x01
        self.assertEqual(sd.restore(BEFORE, after), [
            "set 08 mem 2 0x0010 2a",
            "unset 08 mem 2 0x0011",
            "set 35 reg 5 0x00d2",
            "unset 35 reg 2970",
        ])


class RestoreOnTheSimulator(unittest.TestCase):
    """The commands, run by the simulator's console, give back the first state exactly."""

    def test_round_trip(self):
        import toolsim

        class Bus:
            def note(self, text):
                pass

        dev = toolsim.SimDevice.__new__(toolsim.SimDevice)
        dev.slave, dev.regs, dev.mem = 0x35, {5: 210, 274: 11}, {(2, 0x10): 0x2a}
        before = {"35": dev.state()}
        dev.regs.update({5: 215, 2970: 0})
        dev.mem[(2, 0x11)] = 1
        for line in sd.restore(before, {"35": dev.state()}):
            toolsim.console_command(Bus(), {0x35: dev}, line.split())
        self.assertEqual(sd.diff(before, {"35": dev.state()}), [])


if __name__ == "__main__":
    unittest.main()
