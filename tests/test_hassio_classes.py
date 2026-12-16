"""Unit tests for scripts/hassio-classes.py: the port of ebusd's pattern matching and the device
class the stock Home Assistant rules of ebusd 26.1 give a field.

Run with:
  python3 -m unittest discover -s tests -v
"""
import importlib.util
import os
import subprocess
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("hassio_classes",
                                              os.path.join(HERE, "..", "scripts", "hassio-classes.py"))
hc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hc)
RULES = hc.parse_rules(hc.RULES_26_1)


def device_class(name, field, unit, kind="r"):
    return (hc.resolve(RULES, kind, f"{name}{field},{unit}").split(",") + ["", ""])[1]


class Matches(unittest.TestCase):
    def test_partial_alternatives_and_case(self):
        self.assertTrue(hc.matches("SupplyTempvalue,°C", "temp|,°C$"))
        self.assertTrue(hc.matches("x,°C", "temp|,°C$"))
        self.assertFalse(hc.matches("x,°Cx", "temp|,°C$"))
        self.assertTrue(hc.matches("Countvalue,", "poweron|count,|countvalue,"))

    def test_anchors(self):
        self.assertTrue(hc.matches("load", "^load$"))
        self.assertFalse(hc.matches("loads", "^load$"))
        self.assertFalse(hc.matches("unload", "^load$"))
        self.assertTrue(hc.matches("", "^$"))
        self.assertTrue(hc.matches("anything", ""))

    def test_star(self):
        self.assertTrue(hc.matches("powerdemandmodulation,%", "power*%"))
        self.assertFalse(hc.matches("modulation,%", "power*%"))
        self.assertTrue(hc.matches("humidityvalue,%", "humid*%$"))
        self.assertFalse(hc.matches("humidityvalue,%x", "humid*%$"))
        self.assertTrue(hc.matches("startsvalue,", "starts*,$"))
        self.assertTrue(hc.matches("totalvalue,Wh", "total*,Wh$"))
        self.assertFalse(hc.matches("totalvalue,kWh", "total*,Wh$"))  # as in ebusd


class Classes(unittest.TestCase):
    def test_system_pressure_is_taken_for_a_temperature(self):
        # the case of 3.1.1: "systempressure" contains "temp"
        self.assertEqual(device_class("SensorValues", "systempressure", "bar"), "temperature")
        self.assertEqual(device_class("SystemPressureMin", "value", "bar"), "temperature")
        self.assertEqual(device_class("SystemPressureMin", "value", "bar", "w"), "temperature")

    def test_water_pressure_is_a_pressure(self):
        self.assertEqual(device_class("SensorValues", "waterpressure", "bar"), "pressure")
        self.assertEqual(device_class("WaterPressureMin", "value", "bar"), "pressure")
        self.assertEqual(device_class("WaterPressureMin", "value", "bar", "w"), "pressure")
        self.assertEqual(device_class("SensorValues", "combustionchamberpressure", "mbar"), "pressure")

    def test_other_classes(self):
        self.assertEqual(device_class("SupplyTemp", "value", "°C"), "temperature")
        self.assertEqual(device_class("BurnerLoadStage1", "value", "kW"), "power")
        self.assertEqual(device_class("PowerDemand", "modulation", "%"), "power_factor")
        self.assertEqual(device_class("BurnerStarts", "value", ""), "")

    def test_stock_filters(self):
        self.assertTrue(hc.announced("SensorValues", "r"))
        self.assertTrue(hc.announced("SystemPressureMin", "r"))  # only through "temp"
        self.assertFalse(hc.announced("WaterPressureMin", "r"))
        self.assertFalse(hc.announced("SupplyTemp", "w"))


class Rules(unittest.TestCase):
    def test_parsed_lists(self):
        self.assertEqual(len(RULES["number"]), 16)
        self.assertEqual(len(RULES["w-number"]), 11)
        self.assertEqual(RULES["number"][-1], ("sensor,,", ""))
        self.assertEqual(RULES["number"][3], ("sensor,power_factor,measurement", "power*%"))

    def test_embedded_rules_are_those_of_ebusd_26_1(self):
        repo = os.path.join(HERE, "..", "repos", "ebusd")
        try:
            text = subprocess.run(["git", "-C", repo, "show", "26.1:contrib/etc/ebusd/mqtt-hassio.cfg"],
                                  capture_output=True, text=True, check=True).stdout
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("no ebusd checkout with tag 26.1 under repos/")
        parsed = hc.parse_rules(text)
        self.assertEqual(parsed["number"], RULES["number"])
        self.assertEqual(parsed["w-number"], RULES["w-number"])
        self.assertIn(f"filter-name = {hc.FILTER_NAME}\n", text)
        self.assertIn(f"filter-direction = {hc.FILTER_DIRECTION}\n", text)


if __name__ == "__main__":
    unittest.main()
