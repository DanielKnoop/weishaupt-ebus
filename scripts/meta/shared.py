"""Shared label names and shared-store checks across circuits and bench profiles."""
import glob
import os
import re
import tomllib


def shared_names(data):
    """Names that devices of one type share. An interface names an entity by device type and message
    (`boiler_supplytemp`, `boiler_installerparameters4_pumploaddhw`) or by device type and group
    (`boiler_fault_history`; `program_<id>` for every type): one key must give one label. Checked on
    the values an interface shows (no same_as, not a program slot or history entry, read or passive)
    and on the groups, fault counters left out. Stricter than needed where a label is composed."""
    bad, seen = [], {}
    types = {dev: d["type"] for dev, d in data["devices"].items()}

    def note(key, label, what):
        known = seen.setdefault(key, (label, what))
        if known[0] != label:
            bad.append(f"{what}: name {key} is {label.get('en')!r} here and {known[0].get('en')!r} on {known[1]}"
                       " (devices of one type share it; give this device its own type or the same label)")

    for key, m in data["messages"].items():
        if m.get("same_as") or m.get("family") in ("program", "fault_history") or not (m["read"] or m["passive"]):
            continue
        shown = [f for f in m["fields"] if not f.get("skip") and not f.get("guard")]
        typ = types[m["device"]]
        for f in shown:
            if len(shown) == 1:
                note(f"{typ}_{m['name'].lower()}", m["label"], key)
            else:
                label = dict(f.get("label") or m["label"])
                if m.get("compose"):
                    label = {lang: f"{m['label'].get(lang)} / {t}" for lang, t in label.items()}
                note(f"{typ}_{m['name'].lower()}_{f['name'].lower()}", label, f"{key}.{f['name']}")
    for g in data["groups"]:
        if g["family"] == "fault_counter":
            continue
        prefix = "program" if g["family"] == "program" else types[g["device"]]
        note(f"{prefix}_{g['id']}", g["label"], f"group {g['circuit']}/{g['id']}")
    return bad


def register_of(m):
    """The register a single-register read asks for (`50 22`: CRC byte, then two register bytes),
    as four hex digits low byte first, as on the bus (`1b01`); None for any other read."""
    rid = m["ids"].get("r", "").lower()
    if len(rid) == 10 and rid.startswith("5022"):
        return rid[6:]
    return None


def shared_stores(msgs, resolved, *, profiles_dir, evidence_dir):
    """Problems of the [[shared_store]] tables of the bench profiles."""
    bad = []
    for path in sorted(glob.glob(os.path.join(profiles_dir, "*.toml"))):
        with open(path, "rb") as f:
            prof = tomllib.load(f)
        pname = os.path.basename(path)[:-5]
        for n, st in enumerate(prof.get("shared_store", [])):
            where = f"bench profile {pname}, shared_store {n + 1}"
            a, b = str(st.get("answers", "")).lower(), str(st.get("store_of", "")).lower()
            regs = [re.compile(r) for r in st.get("registers", [])]
            ev = st.get("evidence", [])
            if not (a and b and regs and ev):
                bad.append(f"{where}: needs answers, store_of, registers and evidence"); continue
            if not any(m["zz"] == a for m in msgs.values()):
                continue
            for rec in ev:
                if not os.path.isfile(os.path.join(evidence_dir, rec + ".md")):
                    bad.append(f"{where}: evidence record {rec} is not under evidence/")
            hits = 0
            for key, m in sorted(msgs.items()):
                reg = register_of(m)
                if m["zz"] != a or reg is None or not any(r.fullmatch(reg) for r in regs):
                    continue
                hits += 1
                r = resolved.get(key)
                target = r["e"].get("shared_with", "").format(circuit=m["circuit"], name=m["name"]) if r else ""
                t = msgs.get(target)
                if not target:
                    bad.append(f"{key}: register {reg} is answered at {a} from the store of {b} "
                               f"({where}): the entry needs shared_with, or a client shows two settings for one value")
                elif t is None or t["zz"] != b or register_of(t) != reg:
                    bad.append(f"{key}: shared_with {target} is not the message read at {b} from register {reg} ({where})")
            if not hits:
                bad.append(f"{where}: no message is read at {a} from these registers")
    return bad
