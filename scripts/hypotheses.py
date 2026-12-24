#!/usr/bin/env python3
"""Hypotheses (docs/hypotheses.md): their records, and the gate that keeps them at the ebusd
user level NOT_YET_CONFIRMED.

  scripts/hypotheses.py check [<hypotheses.toml>]     the records alone (structure, sources)
  scripts/hypotheses.py list  [<hypotheses.toml>]     one line per record

A hypothesis is a read-only message whose meaning comes from the vendor's software (the service
tool's code and forms, the simulator replaying a recorded bus, the vendor's memory map) and that
no display comparison or established reading has confirmed. It is published on `weishaupt` at
the ebusd user level NOT_YET_CONFIRMED, hidden from every client not granted that level (before
the transition release 4.0.0, the first stable one with the levels, they were meant for a test
channel, the branch `weishaupt-test` of the fork, retired with it).

The records live in hypotheses/records.toml of this repository; a sidecar entry of `weishaupt`
names one by `hypothesis = "<id>"` and carries `status = "hypothesis"`. scripts/metadata.py
uses this module:

  - on every run, the records are checked (keys, status, sources that exist in this
    repository, at least one primary source, and an answer on record: a source of kind bus-read
    or simulator, or a report that gives the bytes (`answer`), or for a memory record of an automat never read, `unread`, the established
    `50 00` read of the same file that shows the automat answers that service, or for a grouped
    `50 22` record (`registers`, from 4.1.0), `unread` naming the proven single reads of each of
    its registers, which also stands in for the primary source);
  - an entry with status "hypothesis" must name an open record of the same message and
    circuits, read only (no write line, no write conditions, not passive), and not one of the
    registers that need a write first (HISTORY_SELECTOR and the WRSol yield reads); every open
    record must be on an entry (when the sidecar has at least one hypothesis entry), and a
    confirmed or refuted one on none;
  - on every run, a line with NOT_YET_CONFIRMED belongs to a hypothesis, and every line of a
    hypothesis message must carry NOT_YET_CONFIRMED, so that only a client granted that level
    sees it (AGENTS.md rule 3);
  - the level install sits only on the write line of a setting of risk class regulation;
  - the level service marks an alternate path (docs/hypotheses.md,
    "Alternate paths"): a proven read-only message that reads, by another request, a value a
    public message already reads. It sits on every line of a message whose sidecar entry names
    that public message and its field (`alternate`), and only there.

HYPOTHESES_FILE  the records (default: hypotheses/records.toml of the workbench)
"""
import os
import re
import sys
import tomllib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_FILE = os.path.join(ROOT, "hypotheses", "records.toml")
STATUSES = ("open", "confirmed", "refuted")
# Where the meaning comes from. The first three are the sources a hypothesis may rest on; the
# others only support one (the bytes a device answered, a manual page).
PRIMARY = ("vendor-tool", "simulator", "vendor-memory-map")
SUPPORT = ("bus-read", "manual", "report")
KEYS = {"id", "status", "batch", "circuits", "message", "register", "registers", "memory", "unread", "claim", "sources",
        "expect", "compare", "targets", "outcome", "note"}
REQUIRED = ("id", "status", "circuits", "message", "claim", "sources", "expect", "compare", "targets")
# What a hypothesis reads: one register (`register`), or from 4.1.0 several registers in one
# grouped 50 22 read (`registers`, the first being `register`), or a range of a boiler automat's
# memory (`memory`, from 4.0.0: area, first address, length, and a bit mask when the claim is
# about bits of a single byte), read with 50 00 in one telegram.
AREAS = {"ram": 1, "eeprom": 2, "xram": 3}
ID_RE = re.compile(r"h[0-9]{3}")
# ebusd user levels of the definitions (a line's level column; a client sees a line only when
# granted its level): install on the write line of a setting the panel shows only on its
# installer level, NOT_YET_CONFIRMED on every line of a hypothesis, service on every line of an
# alternate path (a proven read of a value a public message reads or receives, by another request). All three
# are upstream names (service: the Vaillant files' service-technician reads and writes).
INSTALL = "install"
UNCONFIRMED = "NOT_YET_CONFIRMED"
SERVICE = "service"
LEVELS = ("", INSTALL, UNCONFIRMED, SERVICE)
# What an alternate path reads of its public twin's field: all of it, or one part of a counter
# the device keeps in two registers (the remainder below 1000, the thousands), or the value in
# coarser steps (tens).
ALTERNATE_PARTS = ("whole", "remainder", "thousands", "tens")
# Registers a device answers only after a write of the tool: the history entry selector 2970
# and the entries 2971-2979 it selects (room unit, system manager, WRSol), the WRSol's daily and
# monthly yields 1620 and 1640 (evidence vendor-tool-simulator-2026-12-18, batch 5).
HISTORY_SELECTOR = 2970
NEEDS_WRITE = frozenset(range(2970, 2980)) | {1620, 1640}


def path():
    return os.environ.get("HYPOTHESES_FILE", DEFAULT_FILE)


def load(file=None):
    """{id: record}, and the problems of the file (a missing file has no records)."""
    file = file or path()
    if not os.path.exists(file):
        return {}, []
    with open(file, "rb") as f:
        doc = tomllib.load(f)
    out, bad = {}, []
    for n, h in enumerate(doc.get("hypothesis", []), 1):
        hid = h.get("id")
        where = f"hypothesis {n} ({hid})"
        if not isinstance(hid, str) or not ID_RE.fullmatch(hid):
            bad.append(f"{where}: id must be h and three digits (h001)"); continue
        if hid in out:
            bad.append(f"{where}: id used twice"); continue
        out[hid] = h
        bad += [f"{where}: {p}" for p in record_problems(h)]
    return out, bad


def record_problems(h):
    bad = []
    for k in REQUIRED:
        if k not in h:
            bad.append(f"no {k}")
    for k in sorted(set(h) - KEYS):
        bad.append(f"unknown key {k}")
    if h.get("status") not in STATUSES:
        bad.append(f"status must be one of {', '.join(STATUSES)}")
    if not isinstance(h.get("circuits"), list) or not h.get("circuits") or \
            not all(isinstance(c, str) and c for c in h["circuits"]):
        bad.append("circuits: a list of circuit names")
    if not isinstance(h.get("message"), str) or not h.get("message"):
        bad.append("message: the ebusd message name")
    if ("register" in h) == ("memory" in h):
        bad.append("register or memory: one of the two, what the message reads")
    elif "register" in h:
        reg = h.get("register")
        if isinstance(reg, bool) or not isinstance(reg, int) or not 0 <= reg <= 0xffff:
            bad.append("register: the register number (0-65535)")
        elif reg in NEEDS_WRITE:
            bad.append(f"register {reg} is answered only after a write of the tool: not a hypothesis")
        regs = h.get("registers")
        if regs is not None and (not isinstance(regs, list) or len(regs) < 2 or len(set(map(str, regs))) != len(regs)
                                 or not all(isinstance(r, int) and not isinstance(r, bool) and 0 <= r <= 0xffff
                                            for r in regs) or regs[0] != reg):
            bad.append("registers: two or more register numbers of one grouped 50 22 read, in request order, "
                       "the first being register")
        elif regs is not None and set(regs) & NEEDS_WRITE:
            bad.append("registers: a register answered only after a write of the tool")
    else:
        bad += memory_problems(h["memory"])
    if not isinstance(h.get("claim"), str) or len(h.get("claim", "").split()) < 4:
        bad.append("claim: what is assumed, in a sentence")
    sources = h.get("sources")
    if not isinstance(sources, list) or not sources:
        bad.append("sources: a list of {kind, ref, note}")
        sources = []
    kinds, answered = set(), False
    for i, s in enumerate(sources, 1):
        if not isinstance(s, dict) or s.get("kind") not in PRIMARY + SUPPORT or not s.get("ref") or not s.get("note"):
            bad.append(f"sources[{i}]: {{kind = {' | '.join(PRIMARY + SUPPORT)}, ref, note}}"); continue
        kinds.add(s["kind"])
        if "answer" in s:
            if s["kind"] != "report" or not re.fullmatch(r"[0-9a-f]{2}( [0-9a-f]{2})*", str(s["answer"])):
                bad.append(f"sources[{i}].answer: the slave bytes (\"00 00\"), on a source of kind report")
            else:
                answered = True
        ref = s["ref"].split("#", 1)[0]
        if os.path.isabs(ref) or ".." in ref.split("/") or not os.path.exists(os.path.join(ROOT, ref)):
            bad.append(f"sources[{i}]: {ref} is not a file of this repository")
    unread = h.get("unread")
    # a grouped read leaning on proven single reads of its registers (owner, 2026-12-22): the
    # meaning is established, only the telegram form is assumed, so no vendor source is required
    pair = "registers" in h and unread is not None
    if sources and not kinds & set(PRIMARY) and not pair:
        bad.append(f"sources: none of {', '.join(PRIMARY)}")
    # decodes: an answer to the request on record (docs/hypotheses.md); for a memory item of an
    # automat no one has read, the established 50 00 read of its file stands in (owner, 2026-12-20);
    # for a grouped register read, the proven single reads of each of its registers (2026-12-22)
    if unread is not None:
        if "memory" not in h and "registers" not in h:
            bad.append("unread: only on a memory record (50 00) or a grouped register record (registers)")
        elif "registers" in h:
            if not isinstance(unread, dict) or set(unread) != {"established", "evidence", "note"} or \
                    not isinstance(unread["established"], list) or not unread["established"] or \
                    not all(isinstance(x, str) and x for x in unread["established"]) or \
                    not all(isinstance(unread[k], str) and unread[k] for k in ("evidence", "note")):
                bad.append("unread: {established = [<single-register reads of the same circuit, one per register>], "
                           "evidence, note}")
            elif not os.path.exists(os.path.join(ROOT, "evidence", unread["evidence"] + ".md")):
                bad.append(f"unread.evidence: evidence/{unread['evidence']}.md does not exist")
        elif not isinstance(unread, dict) or set(unread) != {"established", "evidence", "note"} or \
                not all(isinstance(unread[k], str) and unread[k] for k in unread):
            bad.append("unread: {established = <message of the same file read with 50 00>, evidence, note}")
        elif not os.path.exists(os.path.join(ROOT, "evidence", unread["evidence"] + ".md")):
            bad.append(f"unread.evidence: evidence/{unread['evidence']}.md does not exist")
        if answered or kinds & {"bus-read", "simulator"}:
            bad.append("unread: the record cites an answer, so it is read: drop unread")
    elif sources and not answered and not kinds & {"bus-read", "simulator"}:
        bad.append("sources: no answer on record (a bus-read or simulator source, or a report with its answer), "
                   "and no unread")
    expect = h.get("expect")
    if not isinstance(expect, dict) or not ({"range", "values"} & set(expect)):
        bad.append("expect: a table with range = [min, max] (and unit) or values = {raw = meaning}")
    elif "range" in expect and (not isinstance(expect["range"], list) or len(expect["range"]) != 2
                                or not all(isinstance(x, (int, float)) and not isinstance(x, bool)
                                           for x in expect["range"]) or expect["range"][0] > expect["range"][1]):
        bad.append("expect.range: [min, max], min not above max")
    compare = h.get("compare")
    if not isinstance(compare, dict) or not compare.get("what"):
        bad.append("compare: a table with what (the panel value to compare with), menu or code where known")
    targets = h.get("targets")
    if not isinstance(targets, dict) or not targets.get("devices") or not isinstance(targets.get("software"), list):
        bad.append("targets: a table with devices (list) and software (list; [\"any\"] when not known)")
    outcome = h.get("outcome")
    if h.get("status") in ("confirmed", "refuted"):
        if not isinstance(outcome, dict) or not re.fullmatch(r"\d{4}-\d\d-\d\d", str(outcome.get("date", ""))) \
                or not outcome.get("evidence"):
            bad.append("outcome: {date, evidence} (the record that confirms or refutes it)")
        elif not os.path.exists(os.path.join(ROOT, "evidence", outcome["evidence"] + ".md")):
            bad.append(f"outcome.evidence: evidence/{outcome['evidence']}.md does not exist")
    elif outcome is not None:
        bad.append("outcome: only on a confirmed or refuted hypothesis")
    return bad


def memory_problems(mem):
    """Problems of a record's `memory` table: {area, address, length[, mask]}."""
    if not isinstance(mem, dict) or set(mem) - {"area", "address", "length", "mask"}:
        return ["memory: a table {area, address, length, mask}"]
    bad = []
    if mem.get("area") not in AREAS:
        bad.append(f"memory.area: one of {', '.join(AREAS)}")
    ints = {k: mem.get(k) for k in ("address", "length")}
    if any(isinstance(v, bool) or not isinstance(v, int) for v in ints.values()):
        return bad + ["memory.address, memory.length: integers"]
    if not 0 <= ints["address"] <= 0xffff or not 1 <= ints["length"] <= 64 or ints["address"] + ints["length"] > 0x10000:
        bad.append("memory: address 0-0xffff, length 1-64, within the area")
    if "mask" in mem:
        m = mem["mask"]
        if isinstance(m, bool) or not isinstance(m, int) or not 1 <= m <= 0xff or ints["length"] != 1:
            bad.append("memory.mask: a bit mask 0x01-0xff, on a range of one byte")
    return bad


def memory_bytes(mem):
    """The (area code, address) of every byte of a record's `memory` table."""
    return {(AREAS[mem["area"]], mem["address"] + i) for i in range(mem["length"])}


def memory_of(msg):
    """The (area code, address) of every byte a memory read (50 00) of the CSV asks for, or None.
    Its ID is a check byte followed by items "code, address": the code's high nibble is the
    number of bytes minus one, its low nibble the area; code 0x06 sets the high byte of the
    addresses that follow (src/wolf/wtc_inc.tsp, model memr). Also a RAM read of the solar
    controller WRSol (09 00, data <address low> <address high> <length>)."""
    rid = msg.get("ids", {}).get("r", "").lower()
    if rid.startswith("0900") and len(rid) == 10:
        lo, hi, n = bytes.fromhex(rid[4:])
        return {(AREAS["ram"], (hi << 8) + lo + i) for i in range(n)}
    if not rid.startswith("5000") or len(rid) < 10 or len(rid) % 2:
        return None
    data = bytes.fromhex(rid[6:])
    if len(data) % 2:
        return None
    out, high = set(), 0
    for code, addr in zip(data[0::2], data[1::2], strict=False):
        if code == 0x06:
            high = addr; continue
        area, n = code & 0x0f, (code >> 4) + 1
        if area not in AREAS.values():
            return None
        out |= {(area, (high << 8) + addr + i) for i in range(n)}
    return out


def crc8(data):
    """The check byte of a 50 22 read: CRC-8 (polynomial 0x5C) over the register addresses, the
    first byte as start value (src/wolf/wtc_inc.tsp; scripts/tools/register-survey.py)."""
    c = data[0]
    for b in data[1:]:
        for _ in range(8):
            c = ((c << 1) ^ 0x5C) & 0xFF if c & 0x80 else (c << 1) & 0xFF
        c ^= b
    return c


def registers_of(msg):
    """The registers a grouped 50 22 read of the CSV asks for, in request order (check byte, then
    two or more addresses low byte first), when its check byte is right; None otherwise."""
    rid = msg.get("ids", {}).get("r", "").lower()
    if not rid.startswith("5022") or len(rid) < 14 or (len(rid) - 6) % 4:
        return None
    data = bytes.fromhex(rid[4:])
    if crc8(data[1:]) != data[0]:
        return None
    return [data[i] + (data[i + 1] << 8) for i in range(1, len(data), 2)]


def register_of(msg):
    """The register a single-register read (50 22 or 09 02) of the CSV asks for, or None."""
    rid = msg.get("ids", {}).get("r", "").lower()
    if rid.startswith("5022") and len(rid) == 10:
        return int(rid[8:10] + rid[6:8], 16)
    if rid.startswith("0902") and len(rid) == 10 and rid[8:10] == "02":
        # 09 02, data <lo> <hi> 02 (the length byte 03 is not part of the ID)
        return int(rid[6:8] + rid[4:6], 16)
    return None


def check_entries(side, msgs, resolved):
    """Problems of the sidecar's hypotheses (see the module's docstring)."""
    bad = []
    records, rbad = load()
    bad += [f"{os.path.relpath(path(), ROOT)}: {b}" for b in rbad]
    used = {}
    for n, e in enumerate(side.get("entry", []), 1):
        if "status" not in e and "hypothesis" not in e:
            continue
        where = f"entry {n} ({e.get('message') or e.get('pattern')})"
        if e.get("status") != "hypothesis":
            bad.append(f"{where}: status, when present, is \"hypothesis\""); continue
        hid = e.get("hypothesis")
        h = records.get(hid)
        if h is None:
            bad.append(f"{where}: hypothesis {hid!r} is not a record of {os.path.relpath(path(), ROOT)}"); continue
        used.setdefault(hid, []).append(n)
        if h.get("status") != "open":
            bad.append(f"{where}: hypothesis {hid} is {h.get('status')}: promote or drop the entry")
        if "message" not in e or e.get("message") != h.get("message") or \
                sorted(e.get("circuits", [])) != sorted(h.get("circuits", [])):
            bad.append(f"{where}: names {e.get('circuits')}/{e.get('message')}, hypothesis {hid} "
                       f"{h.get('circuits')}/{h.get('message')}")
        if "write" in e:
            bad.append(f"{where}: a hypothesis is read only: no write conditions")
        for c in e.get("circuits", []):
            key = f"{c}/{e.get('message')}"
            m = msgs.get(key)
            if m is None:
                continue  # resolve() reports it
            if m["write"]:
                bad.append(f"{key}: a hypothesis with a write line in the CSV")
            if m["passive"] or not m["read"]:
                bad.append(f"{key}: a hypothesis is a read the bus answers, not a passive message")
            if any(lv != UNCONFIRMED for lv in m.get("levels", {}).values()):
                bad.append(f"{key}: a hypothesis needs the level {UNCONFIRMED} on every line, "
                           "so that only a client granted it sees the message (docs/hypotheses.md)")
            if "unread" in h and isinstance(h["unread"], dict) and "registers" in h:
                bad += [f"{key}: {b}" for b in unread_register_problems(side, msgs, c, h, hid)]
            elif "unread" in h and isinstance(h["unread"], dict):
                bad += [f"{key}: {b}" for b in unread_problems(side, msgs, c, h["unread"], hid)]
            if "memory" in h:
                got = memory_of(m)
                if got is None:
                    bad.append(f"{key}: hypothesis {hid} reads memory, the message is no memory read (50 00, 09 00)")
                elif not memory_problems(h["memory"]) and got != memory_bytes(h["memory"]):
                    bad.append(f"{key}: reads other memory bytes than hypothesis {hid} names")
                continue
            if "registers" in h:
                got = registers_of(m)
                if got is None:
                    bad.append(f"{key}: hypothesis {hid} reads registers {h['registers']}, the message is no grouped "
                               "50 22 read with its check byte")
                elif got != h["registers"]:
                    bad.append(f"{key}: reads registers {got}, hypothesis {hid} says {h['registers']}")
                continue
            reg = register_of(m)
            if reg is None:
                bad.append(f"{key}: a hypothesis reads one register (50 22 or 09 02)")
            elif reg != h.get("register"):
                bad.append(f"{key}: reads register {reg}, hypothesis {hid} says {h.get('register')}")
            elif reg in NEEDS_WRITE:
                bad.append(f"{key}: register {reg} needs a write of the tool first")
    # every open record on an entry when the sidecar carries hypotheses
    if used:
        for hid, h in records.items():
            if h.get("status") == "open" and hid not in used:
                bad.append(f"hypothesis {hid} is open and on no entry of the sidecar")
    bad += level_problems(side, msgs, resolved)
    for hid, ns in used.items():
        if len(ns) > 1:
            bad.append(f"hypothesis {hid} is on entries {', '.join(map(str, ns))}: one entry per hypothesis")
    return bad


def unread_problems(side, msgs, circuit, unread, hid):
    """The established read an `unread` record leans on: a public 50 00 read of the same circuit
    (the same automat file), with the evidence the record names."""
    key = f"{circuit}/{unread.get('established')}"
    m = msgs.get(key)
    if m is None:
        return [f"hypothesis {hid} leans on {key}, which is no message"]
    bad = []
    if memory_of(m) is None:
        bad.append(f"hypothesis {hid} leans on {key}, which is no memory read (50 00)")
    if any(m.get("levels", {}).values()) or m["write"]:
        bad.append(f"hypothesis {hid} leans on {key}, which is not an established public read")
    entries = [e for e in side.get("entry", []) if e.get("message") == unread.get("established")
               and circuit in e.get("circuits", [])]
    if not entries or any(e.get("status") == "hypothesis" for e in entries):
        bad.append(f"hypothesis {hid} leans on {key}, which has no established entry")
    elif not any(unread.get("evidence") in e.get("evidence", []) for e in entries):
        bad.append(f"hypothesis {hid} leans on {key}, whose entry does not cite {unread.get('evidence')}")
    return bad


def unread_register_problems(side, msgs, circuit, h, hid):
    """The proven single reads a grouped register record leans on: messages of the same circuit,
    each reading one register (50 22) with no write line, not a hypothesis, with an entry that
    cites the record's evidence (public, or an alternate path at service), together covering every
    register of the record."""
    unread = h["unread"]
    if not isinstance(unread.get("established"), list):
        return []  # record_problems reports it
    bad, covered = [], set()
    for name in unread["established"]:
        key = f"{circuit}/{name}"
        m = msgs.get(key)
        if m is None:
            bad.append(f"hypothesis {hid} leans on {key}, which is no message"); continue
        reg = register_of(m)
        if reg is None or not m.get("ids", {}).get("r", "").lower().startswith("5022"):
            bad.append(f"hypothesis {hid} leans on {key}, which is no single-register 50 22 read"); continue
        covered.add(reg)
        if m["write"] or any(lv not in ("", SERVICE) for lv in m.get("levels", {}).values()):
            bad.append(f"hypothesis {hid} leans on {key}, which is not a proven read (no level, or {SERVICE})")
        entries = [e for e in side.get("entry", []) if e.get("message") == name and circuit in e.get("circuits", [])]
        if not entries or any(e.get("status") == "hypothesis" for e in entries):
            bad.append(f"hypothesis {hid} leans on {key}, which has no established entry")
        elif not any(unread.get("evidence") in e.get("evidence", []) for e in entries):
            bad.append(f"hypothesis {hid} leans on {key}, whose entry does not cite {unread.get('evidence')}")
    if covered != set(h.get("registers", [])):
        bad.append(f"hypothesis {hid}: the reads it leans on cover registers {sorted(covered)}, "
                   f"not {sorted(h.get('registers', []))}")
    return bad


def level_problems(side, msgs, resolved):
    """Problems of the ebusd levels of the lines (see LEVELS)."""
    bad = []
    hyp = {f"{c}/{e['message']}" for e in side.get("entry", []) if e.get("status") == "hypothesis" and "message" in e
           for c in e.get("circuits", [])}
    for key, m in msgs.items():
        lv = m.get("levels", {})
        for kind, level in sorted(lv.items()):
            if level not in LEVELS:
                bad.append(f"{key}: level {level!r} on the {kind} line: none, {INSTALL}, {UNCONFIRMED} or {SERVICE}")
        if UNCONFIRMED in lv.values():
            if key not in hyp:
                bad.append(f"{key}: level {UNCONFIRMED} on a message that is no hypothesis: an established message "
                           "has no level on its read line")
            elif any(level != UNCONFIRMED for level in lv.values()):
                bad.append(f"{key}: level {UNCONFIRMED} on some lines only: on every line of a hypothesis")
        for kind in ("r", "u"):
            if lv.get(kind) == INSTALL:
                bad.append(f"{key}: level {INSTALL} on the {kind} line: only a write line carries it, reads stay public")
        if lv.get("w") == INSTALL:
            w = resolved.get(key, {}).get("e", {}).get("write")
            if w is not None and w.get("risk") != "regulation":
                bad.append(f"{key}: level {INSTALL} on the write line of a setting of risk class {w.get('risk')}: "
                           "an installer setting is regulation")
    bad += alternate_problems(msgs, resolved)
    return bad


def alternate_shape(a):
    """None when `alternate` is well formed, else what is wrong: {circuit, message, field, part},
    circuit optional (default: the circuit of the alternate path), message a name or a template on
    the groups of the entry's pattern, field optional for part whole (then the whole message,
    field by field)."""
    if not isinstance(a, dict) or set(a) - {"circuit", "message", "field", "part"} or \
            not isinstance(a.get("message"), str) or a.get("part") not in ALTERNATE_PARTS or \
            ("circuit" in a and not isinstance(a["circuit"], str)) or \
            ("field" in a and not isinstance(a["field"], str)) or ("field" not in a and a["part"] != "whole"):
        return (f"alternate is {{circuit, message, field, part}}: circuit optional, field optional for part "
                f"whole only, part one of {', '.join(ALTERNATE_PARTS)}")
    return None


def twin_of(m, r):
    """The key of an alternate path's twin: the named circuit (default the path's own), the message
    with the groups of the entry's pattern put in."""
    a = r["e"]["alternate"]
    return f"{a.get('circuit', m['circuit'])}/{a['message'].format(**r.get('groups', {}))}"


def alternate_problems(msgs, resolved):
    """Problems of the alternate paths: the level service on every line of a proven, read-only
    message whose entry names (`alternate`) the public message and field it duplicates, and on no
    other message. The public message is read or passive (received, a broadcast), in the same
    circuit or in the one `alternate` names."""
    bad = []
    for key, m in msgs.items():
        lv = m.get("levels", {})
        r = resolved.get(key, {})
        e = r.get("e", {})
        if SERVICE not in lv.values() and "alternate" not in e:
            continue
        if SERVICE in lv.values() and "alternate" not in e:
            bad.append(f"{key}: level {SERVICE} on a message without `alternate` in its entry: only an alternate "
                       "path of a public message carries it")
            continue
        if any(level != SERVICE for level in lv.values()):
            bad.append(f"{key}: an alternate path carries the level {SERVICE} on every line")
        if m["write"] or "write" in e:
            bad.append(f"{key}: an alternate path is read only: no write line, no write conditions")
        if m["passive"] or not m["read"]:
            bad.append(f"{key}: an alternate path is a read the bus answers, not a passive message")
        if e.get("status") == "hypothesis":
            bad.append(f"{key}: a hypothesis is no alternate path: a proven message only (level {UNCONFIRMED})")
        a = e["alternate"]
        shape = alternate_shape(a)
        if shape:
            bad.append(f"{key}: {shape}")
            continue
        try:
            twin = twin_of(m, r)
        except (KeyError, IndexError, ValueError) as err:
            bad.append(f"{key}: alternate message {a['message']!r} uses {err}, which the pattern does not give")
            continue
        t = msgs.get(twin)
        te = resolved.get(twin, {}).get("e", {})
        if t is None or twin == key:
            bad.append(f"{key}: alternate names {twin}, which is no other message"
                       + ("" if "circuit" in a else " of the circuit"))
            continue
        # the twin is read, or received (a broadcast ebusd cannot poll: then the alternate is the
        # one path a client can ask for)
        if any(t.get("levels", {}).values()) or not (t["read"] or t["passive"]) or \
                te.get("status") == "hypothesis" or "alternate" in te:
            bad.append(f"{key}: alternate names {twin}, which is no established public read or passive message")
        if not te.get("evidence"):
            bad.append(f"{key}: alternate names {twin}, which has no evidence record")
        names = [f["name"] for f in t["fields"]]
        if "field" in a:
            if a["field"] not in names:
                bad.append(f"{key}: alternate names the field {a['field']} that {twin} does not have")
        else:  # the whole message: every field of the path is a field of the twin, with its type
            mine = [(f["name"], f["type"]) for f in m["fields"]]
            theirs = [(f["name"], f["type"]) for f in t["fields"]]
            if mine != theirs:
                bad.append(f"{key}: alternate without field reads the whole of {twin}, whose fields differ "
                           f"({[n for n, _ in mine]} against {names})")
    return bad


def published(h):
    """The part of a record a release carries on its message (docs/companion-contract.md)."""
    out = {"id": h["id"], "claim": h["claim"], "expect": h["expect"],
           "compare": h["compare"], "targets": h["targets"],
           "sources": [{"kind": s["kind"], "note": s["note"]} for s in h["sources"]]}
    if "memory" in h:
        out["memory"] = dict(h["memory"])
    else:
        out["register"] = h["register"]
        if "registers" in h:
            out["registers"] = list(h["registers"])
    return out


def main():
    args = sys.argv[1:]
    if not args or args[0] not in ("check", "list"):
        sys.exit(__doc__)
    file = args[1] if len(args) > 1 else None
    records, bad = load(file)
    name = os.path.relpath(file or path(), ROOT)
    if bad:
        print(f"{name}: FAIL, {len(bad)} problems")
        for b in bad:
            print(f"  {b}")
        sys.exit(1)
    if args[0] == "list":
        for hid, h in records.items():
            print(f"{hid} {h['status']:9} {'/'.join(h['circuits'])} {h['message']} ({'register ' + str(h['register']) if 'register' in h else 'memory ' + h['memory']['area'] + ' ' + hex(h['memory']['address'])})")
    counts = {s: sum(1 for h in records.values() if h["status"] == s) for s in STATUSES}
    print(f"{name}: ok, {len(records)} hypotheses ({', '.join(f'{v} {k}' for k, v in counts.items())})")


if __name__ == "__main__":
    main()
