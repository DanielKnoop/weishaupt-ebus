#!/usr/bin/env python3
"""Runs the field type rules of ebusd's stock Home Assistant discovery (mqtt-hassio.cfg) over
the lot files and fails where a field would be announced with a device class its unit does
not fit, the way Home Assistant then refuses the entity (a pressure in bar announced as a
temperature because "systempressure" contains "temp").

    scripts/hassio-classes.py <csv tree>            check the lot files of a compiled tree
    scripts/hassio-classes.py --dump <ebusd.json>   same, from `ebusd --dumpconfig=json`
    options: --cfg <mqtt-hassio.cfg>  rules of another ebusd release (default: 26.1, below)
             --list                   print the class every numeric field resolves to

ebusd builds `type_switch-by = %name%field,%unit` (message name, field name, a comma, the
unit) and walks `type_switch-<dir>-number`, then `type_switch-number`, top to bottom; the first
pattern that matches sets the entity's device class. Matching is ebusd's own
(FileReader::matches: case-insensitive, `|` alternatives, `^` / `$` anchors, one `*`), ported
below. A field the stock filters leave out (`filter-name`, `filter-direction`) is checked
anyway: an owner may widen them, and a later name may pass them.
"""
import argparse
import importlib.util
import json
import os
import sys

# Field type switches of contrib/etc/ebusd/mqtt-hassio.cfg in ebusd 26.1, number fields only
# (the list, time and date switches set no device class).
RULES_26_1 = """
type_switch-w-number =
    number,temperature, = temp|,°C$
    number,temperature, = temp|,K$
    number,, = integral|,°min$
    number,power_factor, = power*%%
    number,power, = power|,kW$|,W$
    number,voltage, = volt|,V$
    number,current, = current,|currentvalue,|,A$
    number,pressure, = bar$
    number,gas, = gas*/min$
    number,humidity, = humid*%%$
    number,, = curve,|curvevalue,

type_switch-number =
    sensor,,total_increasing = poweron|count,|countvalue,
    sensor,temperature,measurement = temp|,°C$
    sensor,temperature,measurement = temp|,K$
    sensor,power_factor,measurement = power*%%
    sensor,power,measurement = power|,kW$|,W$
    sensor,voltage,measurement = volt|,V$
    sensor,current,measurement = current,|currentvalue,|,A$
    sensor,,measurement = integral|,°min$
    sensor,energy,total_increasing = energy|,Wh$
    sensor,yield,total_increasing = total*,Wh$
    sensor,,total_increasing = hours|,h$
    sensor,,total_increasing = starts*,$
    sensor,pressure,measurement = bar$
    sensor,gas,measurement = gas*/min$
    sensor,humidity,measurement = humid*%%$
    sensor,, =
"""

# Message filters of the same file: a message whose name matches none of these words, or that
# is written only, is not announced at all (an owner may widen them with --mqttvar).
FILTER_NAME = "status|temp|humidity|yield|count|energy|power|runtime|hours|starts|mode|curve|^load$|^party$|sensor|timer"
FILTER_DIRECTION = "r|u"


def announced(name, kind):
    """Whether the stock filters let a message of this name and direction (r, u, w) through."""
    return matches(name, FILTER_NAME) and matches(kind, FILTER_DIRECTION)


# Units Home Assistant accepts for the device classes the rules can set (sensor and number
# share them). `None` is a field without a unit.
CLASS_UNITS = {
    "temperature": {"°C", "°F", "K"},
    "pressure": {"Pa", "kPa", "hPa", "bar", "cbar", "mbar", "mmHg", "inHg", "psi", "inH₂O", "mmH₂O"},
    "power": {"mW", "W", "kW", "MW", "GW", "TW", "BTU/h"},
    "power_factor": {"%", None},
    "voltage": {"µV", "mV", "V", "kV", "MV"},
    "current": {"mA", "A"},
    "energy": {"mWh", "Wh", "kWh", "MWh", "GWh", "TWh", "J", "kJ", "MJ", "GJ", "cal", "kcal", "Mcal", "Gcal"},
    "humidity": {"%"},
    "gas": {"m³", "ft³", "CCF", "L"},
}


def matches(text, search):
    """FileReader::matches of ebusd 26.1 with ignoreCase (input and pattern lower case)."""
    text, search = text.lower(), search.lower()
    if not search:
        return True
    start, found = 0, False
    while True:
        end = search.find("|", start)
        if end < 0:
            end = len(search)
        else:
            found = True
        if start == end:
            return True
        nxt = end + 1
        anchor_start = search[start] == "^"
        if anchor_start:
            start += 1
        anchor_end = start < end and search[end - 1] == "$"
        if anchor_end:
            end -= 1
        if anchor_end and anchor_start and start == end:
            if not text:
                return True
        else:
            prefix = search[start:end]
            star = prefix.find("*")
            check_end = len(text)
            if star >= 0:
                suffix = prefix[star + 1:]
                prefix = prefix[:star]
                if suffix:
                    if check_end < len(suffix):
                        check_end = -1
                    else:
                        check_end -= len(suffix)
                        if anchor_end:
                            if text.find(suffix, check_end) < 0:
                                check_end = -1
                        else:
                            check_end = text.rfind(suffix, 0, check_end + len(suffix))
                anchor_end = False
            if check_end >= 0:
                if not prefix:
                    return True
                if len(prefix) <= check_end:
                    if anchor_start:
                        if text[:len(prefix)] == prefix and (not anchor_end or len(prefix) == check_end):
                            return True
                    else:
                        remain = text[:check_end]
                        if anchor_end:
                            if remain.find(prefix, check_end - len(prefix)) >= 0:
                                return True
                        elif prefix in remain:
                            return True
        start = nxt
        if not start < len(search) + (1 if found else 0):
            return False


def parse_rules(text):
    """{suffix: [(left, pattern)]} of the type_switch-* variables of a mqtt-hassio.cfg."""
    rules, current = {}, None
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            if not line.strip():
                current = None
            continue
        if not line[0].isspace():
            current = None
            name, _, value = line.partition("=")
            name = name.strip()
            if name.startswith("type_switch-") and name not in ("type_switch-by", "type_switch-names") \
                    and not value.strip():
                current = rules.setdefault(name[len("type_switch-"):], [])
            continue
        if current is not None:
            left, _, right = line.strip().partition(" = ")
            if not _ and line.strip().endswith(" ="):
                left, right = line.strip()[:-2], ""
            current.append((left.strip(), right.strip().replace("%%", "%")))
    return rules


def resolve(rules, kind, by):
    """The left side of the first matching line, direction list first (ebusd's order)."""
    for key in ([f"{kind}-number"] if kind != "r" else []) + ["number"]:
        for left, pattern in rules.get(key, []):
            if matches(by, pattern):
                return left
    return ""


def fields_from_tree(tree):
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location("metadata", os.path.join(here, "metadata.py"))
    md = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(md)
    msgs, _, _ = md.read_tree(tree)
    for key, m in msgs.items():
        kinds = [k for k, on in (("r", m["read"]), ("u", m["passive"]), ("w", m["write"])) if on]
        for f in m["fields"]:
            t = f["type"]
            if "values" in f or t.startswith(("IGN", "HEX", "STR", "NTS", "TTM", "TTH", "TTQ", "HTM",
                                               "HTI", "BTI", "VTI", "BDA", "HDA", "VDA", "DAY")):
                continue
            yield key, m["name"], f["name"], f.get("unit", ""), kinds


def fields_from_dump(path):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    for m in data["messages"]:
        if not m.get("filename", "").startswith("wolf/") or ".w." not in m["filename"]:
            continue
        kind = "u" if m.get("passive") else ("w" if m.get("write") else "r")
        for f in m["fielddefs"]:
            if f.get("result") != "number" or "values" in f or f.get("isignored"):
                continue
            yield f"{m['circuit']}/{m['name']}", m["name"], f["name"], f.get("unit", ""), [kind]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("tree", nargs="?")
    ap.add_argument("--dump")
    ap.add_argument("--cfg")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--strict", action="store_true", help="also fail on a field without a unit")
    a = ap.parse_args()
    if not a.tree and not a.dump:
        ap.error("a CSV tree or --dump is needed")
    text = RULES_26_1
    if a.cfg:
        with open(a.cfg, encoding="utf-8") as fh:
            text = fh.read()
    rules = parse_rules(text)
    fields = fields_from_dump(a.dump) if a.dump else fields_from_tree(a.tree)
    problems, notes, seen, count = [], [], set(), 0
    for key, name, field, unit, kinds in fields:
        by = f"{name}{field},{unit}"
        for kind in kinds:
            left = resolve(rules, kind, by)
            cls = (left.split(",") + ["", ""])[1]
            count += 1
            if a.list:
                shown = "" if announced(name, kind) else " (not announced by the stock filters)"
                print(f"{key}.{field} [{kind}] {unit or '-'}: {cls or '(none)'}{shown}")
            allowed = CLASS_UNITS.get(cls)
            if allowed is not None and (unit or None) not in allowed:
                line = f"{key}.{field}: unit '{unit}' announced as {cls} ('{by}')"
                if line not in seen:
                    seen.add(line)
                    # Without a unit the stock template sends no unit_of_measurement and Home
                    # Assistant takes the entity with a warning; with a unit it refuses it.
                    (problems if unit or a.strict else notes).append(line)
    for p in notes:
        print(f"note: {p} (no unit: accepted by Home Assistant with a warning)")
    for p in problems:
        print(f"FAIL: {p}")
    if problems:
        print(f"stock HA discovery: {len(problems)} field(s) with a device class their unit does not fit")
        return 1
    print(f"stock HA discovery: ok, {count} numeric field announcements, every device class fits its unit")
    return 0


if __name__ == "__main__":
    sys.exit(main())
