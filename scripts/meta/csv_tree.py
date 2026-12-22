"""CSV tree parsing for compiled ebusd definitions."""
import csv
import glob
import os
import re
import sys

RANGE_RE = re.compile(r"^(-?[\d.]+)-(-?[\d.]+)(?::([\d.]+))?$")


def num(s):
    f = float(s)
    return int(f) if f == int(f) else f


def is_carrier(m):
    """A composite-read carrier: a message at least one of whose fields fills another message
    (attribute `fills`). Carriers are not published values, so they are kept out of the metadata
    and the companion contract."""
    return any("fills" in f for f in m["fields"])


def strip_condition(kind):
    """The type of a CSV row without its conditions (`[id_15_mf=80]u` -> `u`)."""
    return re.sub(r"^(\[[^\]]*\])+", "", kind)


def own_files(tree, own):
    """The compiled OWN files of the tree, sorted, each a per-address file ZZ.<ID>.<circuit>...csv."""
    return sorted({f for stem in own for f in glob.glob(os.path.join(tree, stem + ".csv"))})


def subset_files(msgs):
    """The second files of a circuit that hold part of its messages: file -> circuit, address,
    the names it holds and those it writes. A second file is any file of the circuit but the one
    of its first message: one that repeats messages of the first (`also`, as the WRSol's at
    `fc`), or one with messages of its own (as the remote control WCM-FB's files beside 35.w.fs1
    and 75.w.fs2 were until 4.0.0, which hold its hypotheses by a hardware condition). A second
    file with every message of its circuit is not listed, nor a file that is no device file of the
    circuit (`broadcast`, where a message of `ka` is defined). A top-level key, so that a consumer
    of `devices` before it reads the file unchanged."""
    of, primary, files = {}, {}, {}

    def add(file, circuit, address, name, ids):
        parts = file.rsplit("/", 1)[-1].split(".")
        if len(parts) < 3 or parts[2] != circuit:  # not a device file of the circuit (broadcast)
            return
        f = files.setdefault(file, {"circuit": circuit, "address": address, "holds": set(), "writes": set()})
        f["holds"].add(name)
        if "w" in ids:
            f["writes"].add(name)

    for m in msgs.values():
        c = m["circuit"]
        of.setdefault(c, set()).add(m["name"])
        primary.setdefault(c, m["file"])
        if m["file"] != primary[c]:
            add(m["file"], c, m["address"], m["name"], m["ids"])
        for x in m.get("also", []):
            add(x["file"], c, x["address"], m["name"], x["ids"])
    return {file: {"circuit": f["circuit"], "address": f["address"], "holds": sorted(f["holds"]),
                   "writes": sorted(f["writes"])}
            for file, f in sorted(files.items()) if not of[f["circuit"]] <= f["holds"]}


def read_tree(tree, *, lot, lot_broadcast, own, marker):
    """Messages of the lot files: {key: message}, key = <circuit>/<name>, in file order.
    The read and the write line of a setting are one message."""
    files = sorted(glob.glob(os.path.join(tree, lot, "??.w.*.csv")),
                   key=lambda f: (os.path.basename(f).split(".")[:3], os.path.basename(f).count("."), f))
    if not files:
        sys.exit(f"no {lot}/??.w.*.csv under {tree}")
    files += own_files(tree, own)
    bc = os.path.join(tree, lot, "broadcast.csv")
    if os.path.exists(bc):
        files.append(bc)
    out, lines, problems = {}, 0, []
    addr_of = {os.path.basename(f).split(".")[2]: os.path.basename(f)[:2] for f in files
               if os.path.basename(f) != "broadcast.csv"}
    for path in files:
        base = os.path.basename(path)
        if base == "broadcast.csv":
            circuit, address = "broadcast", "fe"
        else:
            parts = base[:-4].split(".")
            address, circuit = parts[0], parts[2]
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.reader(f))
        header = rows[0] if rows else []
        fstart = next((i for i, h in enumerate(header) if h.startswith("*")), 9)
        o_crc = header.index("crc") if "crc" in header and header.index("crc") < fstart else None
        group = header[fstart:] or ["*name", "part", "type", "divisor/values", "range", "unit", "comment"]
        stride = len(group)

        def _off(name, default, group=group):
            return group.index(name) if name in group else default

        o_type = _off("type", 2)
        o_div = _off("divisor/values", 3)
        o_rng = _off("range", 4)
        o_unit = _off("unit", 5)
        o_cmt = _off("comment", stride - 1)
        o_fills = group.index("fills") if "fills" in group else None
        for row in rows[1:]:
            if not row or row[0].startswith(("*", "#")) or len(row) < 9:
                continue
            row = [strip_condition(row[0])] + row[1:]
            circuit_here, address_here = circuit, address
            if base == "broadcast.csv" and row[1].lower() in addr_of:
                circuit_here, address_here = row[1].lower(), addr_of[row[1].lower()]
            elif base == "broadcast.csv" and row[3] not in lot_broadcast:
                continue
            lines += 1
            comment = row[4].strip()
            wcrc = comment.startswith(marker)
            if wcrc:
                comment = comment[len(marker):]
            has_crc = o_crc is not None and len(row) > o_crc and bool(row[o_crc].strip())
            fields = []
            for i in range(fstart, len(row), stride):
                c = (row[i:i + stride] + [""] * stride)[:stride]
                if not c[0] and not c[o_type]:
                    continue
                fld = {"name": c[0], "type": c[o_type]}
                if "=" in c[o_div]:
                    fld["values"] = dict(p.split("=", 1) for p in c[o_div].split(";"))
                elif c[o_div]:
                    fld["divisor"] = num(c[o_div])
                m = RANGE_RE.match(c[o_rng])
                if m:
                    fld["min"], fld["max"] = num(m.group(1)), num(m.group(2))
                    if m.group(3):
                        fld["step"] = num(m.group(3))
                elif c[o_rng]:
                    problems.append(f"{base}: {row[3]}.{c[0]}: range '{c[o_rng]}' not understood")
                if c[o_unit]:
                    fld["unit"] = c[o_unit]
                if o_fills is not None and c[o_fills]:
                    fld["fills"] = c[o_fills]
                fld["comment"] = c[o_cmt].strip()
                fields.append(fld)
            key = f"{circuit_here}/{row[3]}"
            kind = row[0][0]
            if key in out and out[key]["file"] != base[:-4]:
                first = out[key]
                alt = next((a for a in first.setdefault("also", []) if a["file"] == base[:-4]), None)
                if alt is None:
                    alt = {"address": address_here, "file": base[:-4], "ids": {},
                           "zz": (row[6] or address).lower()}
                    first["also"].append(alt)
                alt["ids"][kind] = row[7] + row[8]

                def same(fs):
                    return [(f["name"], f["type"], f.get("divisor"), f.get("values"), f.get("unit"),
                             f["comment"]) for f in fs]

                if same(fields) != same(first["fields"]) or comment != first["comment"]:
                    problems.append(f"{key}: {base} defines it otherwise than {first['file']}.csv")
                if kind not in first["ids"]:
                    problems.append(f"{key}: {base} has a {kind} line that {first['file']}.csv has not")
                continue
            msg = out.setdefault(key, {
                "circuit": circuit_here, "address": address_here, "file": base[:-4], "name": row[3],
                "comment": comment, "fields": fields, "read": False, "write": False,
                "passive": False, "wcrc": False, "ids": {},
                "qq": row[5].lower(), "zz": (row[6] or address).lower(),
            })
            msg["ids"][kind] = row[7] + row[8]
            msg.setdefault("levels", {})[kind] = row[2].strip()
            msg.setdefault("ranges", {})[kind] = [(f.get("min"), f.get("max"), f.get("step")) for f in fields]
            shape = [(f["name"], f["type"]) for f in fields]
            if shape != [(f["name"], f["type"]) for f in msg["fields"]]:
                problems.append(f"{key}: read and write lines have different fields")
            if kind == "w":
                msg["write"] = True
            elif kind == "u":
                msg["passive"] = True
            else:
                msg["read"] = True
            msg["wcrc"] = msg["wcrc"] or wcrc or (kind == "w" and has_crc)
    for msg in out.values():
        ranges = msg.pop("ranges", {})
        if "r" in ranges and "w" in ranges and ranges["r"] != ranges["w"]:
            msg["read_ranges"] = ranges["r"]
            for fld, (lo, hi, st) in zip(msg["fields"], ranges["w"], strict=False):
                for k, v in (("min", lo), ("max", hi), ("step", st)):
                    if v is None:
                        fld.pop(k, None)
                    else:
                        fld[k] = v
    return out, lines, problems
