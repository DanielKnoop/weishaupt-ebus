#!/usr/bin/env python3
"""Fixtures of a release: telegrams the evidence records hold, with the value each decodes to.

  scripts/fixtures.py check <fixtures.toml> <english csv tree> [--sidecar <sidecar.toml>]
                            [--ebusd <binary>] [--require-ebusd] [--examples <tsp folder>]
  scripts/fixtures.py build <fixtures.toml> <english csv tree> <out.json> --version V
                            --sidecar <sidecar.toml> --ebusd <binary> [--release NAME] [--commit C]
  scripts/fixtures.py load  <english csv tree> --ebusd <binary>

load starts the same ebusd on the same files, one run per set of files a scan loads together,
injects nothing and fails (exit 1) when ebusd reports an error reading the configuration, such
as two messages with the same source, target and ID ("duplicate ID"). --checkconfig skips that
check (ebusd builds its message map with addAll there), so a second message on the bytes of an
established one, at whatever level, passes step 5 and is refused by every real ebusd, which
then loads no file at all.

The source (evidence/fixtures.toml) is a transcription: every reading names the evidence record
it was copied from and the day of the capture, and carries the bytes as the record has them.
Nothing is invented and nothing is adjusted: a reading that does not decode to its value is a
finding about the record or about the definition.

check fails (exit 1) when a reading
  - names a message that is not in the lot files, or a record that is not under evidence/;
  - carries bytes, or a day, that its record does not have (`where = "row"`: request and
    answer on one line of the record, the row of a table; `"text"`: each somewhere in it);
  - has a request that is not the ID of the definition (read), is not to the register of the
    definition (write), or does not come from the source the definition names (passive);
  - sits on a line of its record that writes the request out from its source address
    (QQ ZZ PB SB ...), and that request is not the one the message sends, QQ ZZ PB SB NN and
    the data as ebusd builds them (a length byte taken as data, in the reading or in the ID);
  - is not recognised by ebusd as this message, or decodes to another value than `expect`;
  - belongs to a complete parameter block of a boiler (InstallerParameters1 to 5 of one circuit
    in one block of the source) whose check byte, EEPROM 0x51, is not the one the 54 bytes
    before it give (evidence/bc-parameter-block-check-byte.md);
  - carries `error` (ebusd refuses the telegram with the definitions as they are, a known
    defect) and ebusd decodes it, or refuses it for another reason;
  - names a message whose sidecar entry is a hypothesis (docs/hypotheses.md);
  - carries `without` (circuits of lot files the installation of the capture does not have,
    such as ["ka"] for a boiler without a system manager) naming a circuit no lot file has, or
    its own circuit. Those files are left out when ebusd decodes the reading;
  - (with --examples, the lot folder of the TypeSpec source) an `@example` of a message is not
    one of its readings here: its query must be PB SB and the master bytes, its answer the slave
    bytes, both without the length byte. An example is thus a copy of a recorded telegram, which
    ebusd decodes as the reading (docs/typespec-decorators.md); the library and ebusd ignore it.

Decoding is done by ebusd itself, not by this script: the binary given with --ebusd (the
release scripts/check.sh uses) is started without a bus, loaded with the lot files of the tree
only (one run per set of files a scan loads together, where an address has several files),
and each telegram is injected (--inject=stop) and read back from its cache (`read -v`,
`find -w -d -v` for a write). ebusd says which message it took the telegram for and what every
field reads; both are compared. Without --ebusd only the structure is checked and single
16-bit registers are decoded by this script, which the output says; --require-ebusd makes the
missing binary a failure. On Linux the binary is run directly, elsewhere in Docker
(debian:trixie-slim), as scripts/check.sh does.

build runs the same check and writes the fixtures file; format in docs/companion-contract.md.

The ebusd runs (one per set of files, and one per 100 readings within a set) go at most
CHECK_JOBS at a time (default the processors, at most 8), each with a configuration folder of its
own under out/; their logs are read in the order of the readings, as one after the other.

EVIDENCE_DIR  folder of the evidence records (default: evidence/ of the workbench)
"""
import concurrent.futures
import csv
import functools
import glob
import json
import itertools
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import tomllib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import metadata as md  # noqa: E402

ROOT = md.ROOT
SCHEMA = 2
TYPES = {"read": "read", "write": "write", "passive": "update-read"}
HEXRE = re.compile(r"[0-9a-f]{2}( [0-9a-f]{2})*")
DATERE = re.compile(r"\d{4}-\d\d-\d\d")
NOTICE = re.compile(r"\[update notice\] received (\S+) (\S+) (\S+?)(?: QQ=([0-9a-f]{2}))?: (.*)$")
DONE = re.compile(r'\[main notice\] executed command "(.*?)": (.*)$')
REFUSED = re.compile(r"\[update error\] unable to parse (\S+) (\S+) (\S+) from [0-9a-f /]+: (.*)$")
FAILED = re.compile(r'\[main error\] executing command "(.*?)" failed: (.*)$')
# ebusd field types whose value is text, not a number
TEXT_TYPES = ("HEX", "STR", "NTS", "BDA", "BTI", "HDA", "HTI", "HTM", "VTI", "VTM", "MIN", "TTM", "TTH", "TTQ",
              "BDY", "HDY", "PIN", "DAY")
NA = "-"  # ebusd prints this for a replacement value


def load(path):
    """Readings of the source, the keys of their block filled in."""
    with open(path, "rb") as f:
        doc = tomllib.load(f)
    if doc.get("schema") != SCHEMA:
        sys.exit(f"{os.path.basename(path)}: schema is {doc.get('schema')}, this script knows {SCHEMA}")
    out = []
    for b, block in enumerate(doc.get("block", []), 1):
        common = {k: v for k, v in block.items() if k != "readings"}
        for r in block.get("readings", []):
            item = dict(common)
            item.update(r)
            item["block"] = b
            out.append(item)
    return out


@functools.lru_cache(maxsize=None)
def _record_lines(name, evidence_dir):
    p = os.path.join(evidence_dir, name + ".md")
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        return [re.sub(r"\s+", " ", re.sub(r"[`|]", " ", line)).strip() for line in f]


def record_lines(name):
    """Lines of an evidence record, table bars and code marks removed."""
    return _record_lines(name, md.EVIDENCE)


record_lines.cache_clear = _record_lines.cache_clear


def holds(text, hexbytes):
    """The bytes are in the text, written with or without spaces, not inside a longer run."""
    for form in (hexbytes, hexbytes.replace(" ", "")):
        if re.search(rf"(?<![0-9a-f]){re.escape(form)}(?![0-9a-f])", text):
            return True
    return False


def request_lines(lines, master, slave):
    """Lines of a record that hold the telegram of a reading: the master bytes, and the answer
    when there is one. On such a line a request written out from its source address (QQ ZZ PB SB
    ...) has to be the one the message sends; a master that carries the length byte, or an ID
    that does, gives a request the record does not have."""
    if not master:
        return []
    return [line for line in lines if holds(line, master) and (not slave or holds(line, slave))]


def nn(hexbytes):
    return f"{len(hexbytes.split()):02x}" + hexbytes.replace(" ", "")


def structure(readings, msgs):
    """Checks that need no ebusd. Returns the readings completed (zz, pbsb, telegram) and problems."""
    bad, items = [], []
    for n, r in enumerate(readings, 1):
        key = f"{r.get('circuit')}/{r.get('message')}"
        where = f"reading {n} ({key}, block {r['block']})"
        m = msgs.get(key)
        if m is None:
            bad.append(f"{where}: no such message in the lot files"); continue
        typ = r.get("type", "read")
        if typ not in TYPES:
            bad.append(f"{where}: type must be one of {', '.join(TYPES)}"); continue
        master, slave = r.get("master", ""), r.get("slave")
        if not HEXRE.fullmatch(master) or (slave not in (None, "") and not HEXRE.fullmatch(slave)):
            bad.append(f"{where}: master and slave are lists of hex bytes"); continue
        expect = r.get("expect", {})
        if not isinstance(expect, dict) or bool(expect) == ("error" in r):
            bad.append(f"{where}: needs expect, or error when ebusd refuses the telegram"); continue
        if not DATERE.fullmatch(str(r.get("date", ""))):
            bad.append(f"{where}: date is the day of the capture, YYYY-MM-DD"); continue
        lines = record_lines(r.get("evidence", ""))
        if lines is None:
            bad.append(f"{where}: evidence record '{r.get('evidence')}' not found"); continue
        text = " ".join(lines)
        parts = [b for b in (master, slave) if b]
        if r.get("where", "text") == "row":
            if not any(all(holds(line, b) for b in parts) for line in lines):
                bad.append(f"{where}: no line of evidence/{r['evidence']}.md holds {' and '.join(parts)}")
        elif r.get("where", "text") == "text":
            for b in parts:
                if not holds(text, b):
                    bad.append(f"{where}: the bytes {b} are not in evidence/{r['evidence']}.md")
        else:
            bad.append(f"{where}: where must be row or text")
        if r["date"] not in text:
            bad.append(f"{where}: evidence/{r['evidence']}.md does not name the day {r['date']}")
        kind = {"read": "r", "write": "w", "passive": "u"}[typ]
        if kind not in m["ids"]:
            bad.append(f"{where}: the lot has no {typ} line for this message"); continue
        pbsb, mid = m["ids"][kind][:4], m["ids"][kind][4:]
        qq = str(r.get("qq", "31" if typ == "read" else "")).lower()
        if not re.fullmatch(r"[0-9a-f]{2}", qq):
            bad.append(f"{where}: qq, the source address of the telegram, is needed"); continue
        if m["qq"] and qq != m["qq"]:
            bad.append(f"{where}: the definition takes this message from {m['qq']}, not from {qq}")
        flat = master.replace(" ", "")
        if typ == "read":
            if flat != mid:
                bad.append(f"{where}: master is not the ID of the definition ({mid})")
            if not slave:
                bad.append(f"{where}: a read needs the answer (slave)")
        elif typ == "write":
            # the first ID byte of a written register is a checksum over address and value
            if flat[2:len(mid)] != mid[2:]:
                bad.append(f"{where}: master is not a write to the register of the definition ({mid[2:]})")
            slave = slave or ""
        elif not flat.startswith(mid):
            bad.append(f"{where}: master does not start with the ID of the definition ({mid})")
        fields = {f["name"]: f for f in m["fields"] if not f["type"].startswith("IGN")}
        for name in expect:
            if name not in fields:
                bad.append(f"{where}: field {name} is not in the message")
        telegram = qq + m["zz"] + pbsb + nn(master)
        head = f"{qq} {m['zz']} {pbsb[:2]} {pbsb[2:]}"
        # what ebusd sends: for a read the ID of the definition, otherwise the bytes of the reading
        data = nn(" ".join(mid[i:i + 2] for i in range(0, len(mid), 2)) if typ == "read" and mid else master)
        sent = head + " " + " ".join(data[i:i + 2] for i in range(0, len(data), 2))
        for line in request_lines(lines, master, slave):
            if holds(line, head) and not holds(line, sent):
                bad.append(f"{where}: evidence/{r['evidence']}.md has the request {head} … on the line of these "
                           f"bytes, and not {sent}, the request this message sends (QQ ZZ PB SB NN data): "
                           f"is the length byte NN in master, or in the ID of the definition?")
                break
        telegram += "/" + (nn(slave) if slave is not None else "")  # no slave part: sent to a master or to all
        item = {"n": n, "where": where, "key": key, "circuit": r["circuit"], "message": r["message"], "type": typ,
                "qq": qq, "zz": m["zz"], "pbsb": pbsb, "master": master, "slave": slave, "telegram": telegram,
                "expect": expect, "evidence": r["evidence"], "date": r["date"], "fields": fields}
        for k in ("case", "note", "error"):
            if k in r:
                item[k] = r[k]
        if "without" in r:
            w = r["without"]
            lotc = {k.split("/")[0] for k in msgs}
            if not (isinstance(w, list) and w and all(isinstance(c, str) and c in lotc for c in w)):
                bad.append(f"{where}: without lists circuits of the lot files"); continue
            if r["circuit"] in w:
                bad.append(f"{where}: without names the circuit of the reading"); continue
            item["without"] = sorted(w)
        items.append(item)
    return items, bad


PARAMETER_BLOCK = [f"InstallerParameters{n}" for n in range(1, 6)]


def check_byte(block):
    """Check byte of the boilers' parameter block (evidence/bc-parameter-block-check-byte.md).

    block: the 54 bytes at EEPROM 0x1b to 0x50, in address order; returns the byte stored at 0x51.
    """
    v = 0
    for b in block:
        v *= 2
        if v > 0xFF:
            v = (v - 0x100) ^ 0x21
        v ^= b
    return 0xFF - v


def parameter_blocks(readings):
    """Recomputes the check byte of every complete parameter block of the source.

    A block is the five answers InstallerParameters1 to 5 of one circuit in one block of the
    source: 4 x 12 bytes from EEPROM 0x1b, then the 7 bytes 0x4b to 0x51, each after the first
    answer byte. Returns the number of blocks checked and the problems.
    """
    groups = {}
    for r in readings:
        if r.get("message") in PARAMETER_BLOCK and r.get("type", "read") == "read" and "error" not in r:
            groups.setdefault((r["block"], r.get("circuit")), {})[r["message"]] = r.get("slave") or ""
    done, bad = 0, []
    for (b, circuit), got in sorted(groups.items(), key=lambda kv: (kv[0][0], str(kv[0][1]))):
        if len(got) < len(PARAMETER_BLOCK):
            continue  # a single answer says nothing about the block
        where = f"parameter block of {circuit} (block {b})"
        data, short = [], False
        for n, name in enumerate(PARAMETER_BLOCK):
            if not HEXRE.fullmatch(got[name]):
                short = True; break
            part = [int(x, 16) for x in got[name].split()][1:]
            want = 7 if n == 4 else 12
            if len(part) < want:
                short = True; break
            data += part[:want]
        if short:
            bad.append(f"{where}: an answer is too short to rebuild EEPROM 0x1b to 0x51"); continue
        done += 1
        want = check_byte(data[:-1])
        if want != data[-1]:
            bad.append(f"{where}: the byte at EEPROM 0x51 reads {data[-1]:02x}, the 54 bytes before it give "
                       f"{want:02x}: a transcription error, or a bad read")
    return done, bad


def typed(text, field):
    """A value as ebusd prints it, as a JSON value: null, a number, or the text."""
    if text == NA:
        return None
    if "values" in field or field["type"].split(":")[0] in TEXT_TYPES:
        return text
    try:
        return int(text)
    except ValueError:
        try:
            return float(text)
        except ValueError:
            return text


def agrees(want, got):
    """expect against what ebusd decoded. A number of the record is compared at the precision
    the record gives it (11.3 agrees with 11.301); "-" in the source is the replacement value."""
    if want == NA:
        return got is None
    if isinstance(want, bool) or got is None:
        return False
    if isinstance(want, int):
        return isinstance(got, (int, float)) and got == want
    if isinstance(want, float):
        if not isinstance(got, (int, float)):
            return False
        text = repr(want)
        return round(got, len(text.split(".")[1]) if "." in text else 0) == want
    return got == want


COND_DEF = re.compile(r"^\*\[([^\]=]+)\],scan,,,,MF,([0-9a-f]{2})$", re.I)
COND_USE = re.compile(r"\[([^\]=]+)=([^\]]*)\]")


def apply_conditions(lot, present):
    """Has the lot files of a set say what ebusd makes of their conditions after a scan.

    A condition of the lot tests the manufacturer in the scan answer of an address (from 3.2.0:
    ka/Status of the broadcast file, available with a system manager at 15; the Status of the boiler
    files, with an automat at 08). ebusd resolves conditions only when it loads a file after a
    scan, which these runs (--scanconfig=off, --inject=stop) do not: a conditional message would
    stay unavailable. So a row whose conditions hold for the addresses of the set (a device of
    the lot, Kromschroeder, answers there) loses them, the others are left out; and a passive row
    of a scan file whose key a kept conditional row of the broadcast file has is left out, as ebusd
    decodes a telegram with the first available message and reads the broadcast file first.
    scripts/scancheck.py checks the conditions themselves, in ebusd's scan mode."""
    taken = set()
    names = sorted(os.listdir(lot), key=lambda n: (n != "broadcast.csv", n))
    for name in names:
        path = os.path.join(lot, name)
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        where = {m.group(1).lower(): m.group(2).lower() for m in map(COND_DEF.match, lines) if m}
        out = []
        for line in lines:
            if COND_DEF.match(line):
                continue
            m = re.match(r"^((?:\[[^\]]*\])+)(.*)$", line)
            if m:
                conds = COND_USE.findall(m.group(1))
                if not all(where.get(c.lower()) in present and v == "80" for c, v in conds):
                    continue
                line = m.group(2)
            if line.startswith("u,"):
                cells = next(csv.reader([line]))
                key = (cells[5].lower(), cells[6].lower(), (cells[7] + cells[8]).lower())
                if name == "broadcast.csv" and m:
                    taken.add(key)
                elif name != "broadcast.csv" and key in taken:
                    continue
            out.append(line)
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(out) + "\n")


def jobs():
    try:
        return max(1, int(os.environ.get("CHECK_JOBS", "")))
    except ValueError:
        return min(8, os.cpu_count() or 2)


_slots = threading.BoundedSemaphore(jobs())  # ebusd processes at a time, over all threads
_cfgs = set()  # config folders of the runs under way, removed if the check is stopped


def _exit_on_signal(signum, _frame):
    for d in list(_cfgs):
        shutil.rmtree(d, ignore_errors=True)
    os._exit(128 + signum)


def run_ebusd(binary, tree, args, exclude=()):
    """Starts ebusd without a bus on the lot files of the tree, less exclude, and injects args.
    Returns its log."""
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    cfg = tempfile.mkdtemp(prefix="cfg.fixtures.", dir=os.path.join(ROOT, "out"))
    _cfgs.add(cfg)
    try:
        return _run_ebusd(binary, tree, args, exclude, cfg)
    finally:
        shutil.rmtree(cfg, ignore_errors=True)
        _cfgs.discard(cfg)


def _run_ebusd(binary, tree, args, exclude, cfg):
    os.makedirs(os.path.join(cfg, md.LOT))
    for name in os.listdir(tree):
        if name.endswith(".csv"):
            shutil.copy(os.path.join(tree, name), cfg)
    lot = os.path.join(tree, md.LOT)
    present = set()
    for name in os.listdir(lot):
        if re.fullmatch(r"..\.w\..*\.csv|broadcast\.csv", name) and name not in exclude:
            shutil.copy(os.path.join(lot, name), os.path.join(cfg, md.LOT))
            if name != "broadcast.csv":
                present.add(name[:2])
    apply_conditions(os.path.join(cfg, md.LOT), present)
    # The fork's own files outside the lot folder (md.OWN, the WRSol's tem/15..wrsol.* and tem/fc..wrsol.*), same layout.
    # One file per circuit, the first: a circuit in two files at two addresses (wrsol, one file per
    # software) has the same message names in both, which ebusd refuses with --scanconfig=off
    # ("duplicate name") and then loads no file at all; a scan loads one of them. The readings are
    # those of the first file (md.read_tree keeps its IDs).
    own_circuits = set()
    for path in md.own_files(tree):
        circuit = os.path.basename(path).split(".")[2]
        if circuit in own_circuits:
            continue
        own_circuits.add(circuit)
        rel = os.path.relpath(path, tree)
        os.makedirs(os.path.join(cfg, os.path.dirname(rel)), exist_ok=True)
        shutil.copy(path, os.path.join(cfg, rel))
    # every access level: the check decodes the write rows of an installer level too (@auth)
    opts = ["-f", "--scanconfig=off", "-d", "/dev/null", "--inject=stop", "--log=all:notice", "--accesslevel=*"]
    binary = os.path.abspath(binary)
    if sys.platform.startswith("linux") and os.access(binary, os.X_OK):
        cmd = [binary, f"--configpath={cfg}"] + opts
    else:
        cmd = ["docker", "run", "--rm", "-v", f"{binary}:/ebusd:ro", "-v", f"{cfg}:/cfg:ro",
               "debian:trixie-slim", "/ebusd", "--configpath=/cfg"] + opts

    def chunk(i):  # two arguments per reading; one run with none
        with _slots:
            p = subprocess.run(cmd + args[i:i + 200], capture_output=True, text=True, timeout=300)
        return p.stdout + p.stderr

    starts = list(range(0, max(len(args), 1), 200))
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, len(starts))) as pool:
        return "".join(pool.map(chunk, starts))


def file_sets(tree):
    """The sets of lot files a scan can load together. ebusd loads one file per address after a
    scan; with --scanconfig=off it loads them all and refuses two files of one address that
    share an ID (08.w.bc1.SW1104 and 08.w.ob.HW5103, which select by the scan answer). Returns
    [(excluded file names, circuits of the chosen files)], one entry per combination of the
    addresses that have more than one file."""
    lot = os.path.join(tree, md.LOT)
    by_addr = {}
    for name in sorted(os.listdir(lot)):
        if re.fullmatch(r"..\.w\..*\.csv", name):
            by_addr.setdefault(name[:2], []).append(name)
    multi = [fs for fs in by_addr.values() if len(fs) > 1]
    every = {n for fs in multi for n in fs}
    out = []
    for pick in itertools.product(*multi):
        out.append((every - set(pick), {n.split(".")[2] for n in pick}))
    return out, {n.split(".")[2] for n in every}


def decode(items, binary, tree):
    """Has ebusd decode every telegram, one run per set of files a scan loads together."""
    sets, shared = file_sets(tree)
    bad, left = [], list(items)
    lot = os.path.join(tree, md.LOT)
    names = [n for n in os.listdir(lot) if re.fullmatch(r"..\.w\..*\.csv", n)]
    # A circuit can have two files at one address (ZZ.w.<circuit> and ZZ.w.<circuit>.HWxxxx, one per hardware),
    # the second with part of the messages of the first: a reading goes to a set whose file of its
    # circuit has its message, of the same kind (read, write or passive).
    held = {}
    for n in names:
        with open(os.path.join(lot, n), encoding="utf-8") as f:
            # the type may follow a condition, as in "[id_08_mf=80]u" (the oil boiler's broadcast)
            held[n] = {(re.sub(r"^\[[^]]*\]", "", row[0])[:1], row[3]) for row in csv.reader(f)
                       if len(row) > 3 and row[0] and not row[0].startswith("*")}

    def fits(it, exclude):
        if it["circuit"] not in shared:
            return True
        key = ({"read": "r", "write": "w", "passive": "u"}[it["type"]], it["message"])
        return any(n.split(".")[2] == it["circuit"] and key in held[n] for n in names if n not in exclude)

    runs = []
    for exclude, _chosen in sets:
        group = [it for it in left if fits(it, exclude)]
        left = [it for it in left if it not in group]
        for without in sorted({tuple(it.get("without", ())) for it in group}):
            sub = [it for it in group if tuple(it.get("without", ())) == without]
            gone = {n for n in names if n.split(".")[2] in without}
            runs.append((sub, set(exclude) | gone))
    # The sets hold different readings: they are decoded at once, the problems kept in their order.
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, len(runs))) as pool:
        for found in pool.map(lambda r: decode_set(r[0], binary, tree, r[1]), runs):
            bad += found
    # A reading no set takes would go unchecked: name it.
    bad += [f"{it['where']}: no file of circuit {it['circuit']} has the {it['type']} message {it['message']}"
            for it in left]
    return bad


def decode_set(items, binary, tree, exclude):
    """Has ebusd decode every telegram. Fills decoded and text; returns problems."""
    args = []
    for it in items:
        if it["type"] == "write":
            query = f"find -w -e -d -v -c {it['circuit']} {it['message']}"
        else:
            query = f"read -m 1000 -v -c {it['circuit']} {it['message']}"
        it["query"] = query
        args += [it["telegram"], query]
    log = run_ebusd(binary, tree, args, exclude)
    bad, pos, seen = [], 0, None
    for line in log.splitlines():
        if pos >= len(items):
            break
        it = items[pos]
        m = NOTICE.search(line)
        if m:
            seen = m.groups(); continue
        m = REFUSED.search(line)
        if m:
            seen = ("error",) + m.groups(); continue
        m = FAILED.search(line)
        if m and m.group(1) == it["telegram"]:
            bad.append(f"{it['where']}: ebusd does not take the telegram {it['telegram']}: {m.group(2)}")
            seen = "refused"; continue
        if m and m.group(1) == it["query"]:
            if seen and seen[0] == "error":
                same = (seen[1], seen[2].lower(), seen[3]) == (TYPES[it["type"]], it["circuit"].lower(), it["message"])
                if "error" not in it:
                    bad.append(f"{it['where']}: ebusd cannot decode the telegram {it['telegram']}: {seen[4]}")
                elif not same or it["error"] not in seen[4]:
                    bad.append(f"{it['where']}: ebusd refuses {seen[1]} {seen[2]} {seen[3]} with '{seen[4]}', "
                               f"the reading says '{it['error']}'")
                else:
                    it["error"] = seen[4]
            elif seen != "refused":
                bad.append(f"{it['where']}: ebusd has no value after {it['telegram']}: {m.group(2)}"
                           + ("" if seen else " (telegram not recognised as a message)"))
            pos, seen = pos + 1, None; continue
        m = DONE.search(line)
        if not (m and m.group(1) == it["query"]):
            continue
        pos += 1
        got, seen = seen, None
        if not got or got == "refused":
            bad.append(f"{it['where']}: ebusd did not recognise the telegram {it['telegram']}"); continue
        if "error" in it:
            bad.append(f"{it['where']}: ebusd decodes the telegram, the reading says it refuses it "
                       f"('{it['error']}'): the defect is gone, give the reading its expect"); continue
        if (got[0], got[1].lower(), got[2]) != (TYPES[it["type"]], it["circuit"].lower(), it["message"]):
            bad.append(f"{it['where']}: ebusd takes the telegram for {got[0]} {got[1]} {got[2]}"); continue
        body = m.group(2).split(" ", 2)[2]
        body = body[2:] if body.startswith("= ") else body
        pairs = [p.split("=", 1) for p in body.split(";")]
        names = [p[0] for p in pairs]
        if names != list(it["fields"]) or any(len(p) != 2 for p in pairs):
            bad.append(f"{it['where']}: ebusd gives the fields {', '.join(names)}, the CSV has {', '.join(it['fields'])}")
            continue
        it["text"] = ";".join(p[1] for p in pairs)
        if it["text"] != got[4]:
            bad.append(f"{it['where']}: ebusd decoded '{got[4]}' on reception and reads back '{it['text']}'"); continue
        it["decoded"] = {k: typed(v, it["fields"][k]) for k, v in pairs}
        for name, want in it["expect"].items():
            if name in it["decoded"] and not agrees(want, it["decoded"][name]):
                bad.append(f"{it['where']}: {name} decodes to {pairs[names.index(name)][1]}, "
                           f"evidence/{it['evidence']}.md says {want}")
    if pos < len(items):
        bad.append(f"ebusd answered for {pos} of {len(items)} readings; end of its log:\n    "
                   + "\n    ".join(log.splitlines()[-5:]))
    return bad


def decode16(items):
    """Without ebusd: single 16-bit registers only, decoded by this script. Returns problems."""
    bad, done = [], 0
    for it in items:
        if "error" in it:
            continue
        fields = list(it["fields"].values())
        raw = it["slave"] if it["type"] == "read" else " ".join(it["master"].split()[3:5]) if it["type"] == "write" else ""
        if len(fields) != 1 or fields[0]["type"] not in ("UIN", "SIN") or "values" in fields[0] or len(raw.split()) != 2:
            continue
        lo, hi = (int(x, 16) for x in raw.split())
        v = lo | hi << 8
        f = fields[0]
        if v == (0x8000 if f["type"] == "SIN" else 0xffff):
            got = None
        else:
            if f["type"] == "SIN" and v >= 0x8000:
                v -= 0x10000
            d = f.get("divisor", 1)
            got = v / d if d > 0 else v * -d
        done += 1
        want = it["expect"].get(f["name"])
        if want is not None and not agrees(want, got):
            bad.append(f"{it['where']}: {f['name']} decodes to {got} (this script), the record says {want}")
    return bad, done


EXAMPLE = re.compile(r'@(?:Ebus\.)?example\(\s*"((?:[^"\\]|\\.)*)"\s*,\s*"([0-9a-fA-F ]*)"\s*(?:,\s*"([0-9a-fA-F ]*)"\s*)?\)')
ANY_EXAMPLE = re.compile(r"@(?:Ebus\.)?example\(")
NAMESPACE = re.compile(r"^\s*namespace\s+([A-Za-z_][A-Za-z0-9_]*)\s*\{", re.M)
MODEL = re.compile(r"^\s*model\s+([A-Za-z_][A-Za-z0-9_]*)", re.M)


def examples_of(folder):
    """(file, line, circuit/message, desc, query, answer) of every @example in the .tsp files of
    folder. The message is the next model after the decorator, the circuit the innermost
    `namespace x {` before it (a circuit namespace of the lot, as in the file names)."""
    found = []
    for path in sorted(glob.glob(os.path.join(folder, "*.tsp"))):
        text = open(path, encoding="utf-8").read()
        # an example the pattern cannot read (symbol arrays, a constant) is reported, not skipped
        for m in ANY_EXAMPLE.finditer(text):
            if not EXAMPLE.match(text, m.start()):
                found.append((os.path.basename(path), text.count("\n", 0, m.start()) + 1, None, "", "", ""))
        for m in EXAMPLE.finditer(text):
            model = MODEL.search(text, m.end())
            spaces = list(NAMESPACE.finditer(text, 0, m.start()))
            line = text.count("\n", 0, m.start()) + 1
            key = f"{spaces[-1].group(1) if spaces else '?'}/{model.group(1) if model else '?'}"
            found.append((os.path.basename(path), line, key, m.group(1),
                          m.group(2).replace(" ", "").lower(), (m.group(3) or "").replace(" ", "").lower()))
    return found


PART = re.compile(r"^\s*(?:@condition\([^)]*\)\s*)?(?:\w+\s*:\s*)?(\w+_inc)\s*[,;]", re.M)


def parts_of(folder):
    """Shared part (a `namespace x_inc`) -> the circuits whose file lists it in a union."""
    users = {}
    for path in sorted(glob.glob(os.path.join(folder, "*.tsp"))):
        text = open(path, encoding="utf-8").read()
        for m in PART.finditer(text):
            spaces = list(NAMESPACE.finditer(text, 0, m.start()))
            if spaces:
                users.setdefault(m.group(1), set()).add(spaces[-1].group(1))
    return users


def check_examples(items, folder):
    """Problems of the @example decorators of folder: each must be a reading of items. An example in
    a shared part must be a reading of one of the circuits that take the part."""
    users = parts_of(folder)
    told = {(it["key"].lower(), (it["pbsb"] + it["master"].replace(" ", "")).lower(),
             (it["slave"] or "").replace(" ", "").lower()) for it in items}
    bad = []
    for name, line, key, desc, query, answer in examples_of(folder):
        if key is None:
            bad.append(f"{name}:{line} @example: not in the form @Ebus.example(\"text\", \"hex\", \"hex\"), "
                       f"which this check reads")
        elif not any((f"{c}/{key.split('/')[1]}".lower(), query, answer) in told
                     for c in users.get(key.split("/")[0], [key.split("/")[0]])):
            bad.append(f"{name}:{line} @example \"{desc}\" of {key}: not a reading of the fixtures "
                       f"(query PB SB master, answer slave, without length bytes)")
    return bad, len(told)


def coverage(items, msgs, resolved):
    """Messages with a reading against all messages, by kind and by device."""
    covered = {it["key"] for it in items}
    by_kind, by_device = {}, {}
    for key in msgs:
        r = resolved.get(key)
        kind, dev = (r["e"].get("kind", "?"), r["device"]) if r else ("?", "?")
        for table, k in ((by_kind, kind), (by_device, dev)):
            t = table.setdefault(k, {"messages": 0, "covered": 0})
            t["messages"] += 1
            t["covered"] += key in covered
    decodes = {it["key"] for it in items if "error" not in it}
    return {"messages": len(msgs), "covered": len(covered & set(msgs)), "readings": len(items),
            "by_kind": by_kind, "by_device": by_device,
            "not_covered": [k for k in msgs if k not in covered],
            "refused_by_ebusd": sorted(covered - decodes)}


LOAD_ERROR = re.compile(r"error reading config|ERR: duplicate|\[main error\]")


def load_check(tree, binary):
    """Problems of a plain load (no --checkconfig) of every set of files a scan loads together."""
    sets, _ = file_sets(tree)
    bad = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, len(sets))) as pool:
        logs = list(pool.map(lambda x: run_ebusd(binary, tree, [], x[0]), sets))
    for (_exclude, chosen), log in zip(sets, logs, strict=True):
        if "ebusd stopped" not in log and "started" not in log:
            bad.append(f"files of {', '.join(sorted(chosen)) or 'the lot'}: ebusd did not run ({log.strip()[-200:]})")
        bad += [f"files of {', '.join(sorted(chosen)) or 'the lot'}: {line.strip()}"
                for line in log.splitlines() if LOAD_ERROR.search(line)]
    return sorted(set(bad)), len(sets)


def main():
    for sig in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, _exit_on_signal)
    pos, opt = md.args_of([a for a in sys.argv[1:] if a != "--require-ebusd"])
    require = "--require-ebusd" in sys.argv
    if pos[:1] == ["load"]:
        binary = opt.get("ebusd", [None])[0]
        if len(pos) < 2 or not binary or not os.path.exists(binary):
            sys.exit(__doc__)
        bad, runs = load_check(pos[1], binary)
        if bad:
            print(f"plain load: FAIL, {len(bad)} problems")
            for b in bad[:40]:
                print(f"  {b}")
            sys.exit(1)
        print(f"plain load: ok, {runs} sets of files loaded without --checkconfig, no duplicate and no load error")
        return
    if len(pos) < 3 or pos[0] not in ("check", "build") or (pos[0] == "build" and (
            len(pos) < 4 or not all(k in opt for k in ("version", "sidecar", "ebusd")))):
        sys.exit(__doc__)
    name = os.path.relpath(os.path.abspath(pos[1]), ROOT)
    msgs, _, _ = md.read_tree(pos[2])
    readings = load(pos[1])
    items, bad = structure(readings, msgs)
    blocks, pbad = parameter_blocks(readings)
    bad += pbad
    examples = None
    if "examples" in opt:
        ebad, _ = check_examples(items, opt["examples"][0])
        examples = len(examples_of(opt["examples"][0]))
        bad += ebad
    binary = opt.get("ebusd", [None])[0]
    how = ""
    if not bad:
        if binary and os.path.exists(binary):
            bad = decode(items, binary, pos[2])
            how = f"decoded by ebusd {opt.get('release', [os.path.basename(binary)])[0]}"
        elif require or pos[0] == "build":
            bad = [f"no ebusd binary ({binary}): the readings were not decoded"]
        else:
            bad, done = decode16(items)
            how = f"NOT decoded by ebusd (no binary): {done} single registers decoded by this script, the others unchecked"
    if bad:
        print(f"{name}: FAIL, {len(bad)} problems")
        for b in bad[:40]:
            print(f"  {b}")
        if len(bad) > 40:
            print(f"  ... and {len(bad) - 40} more")
        sys.exit(1)
    # Carrier readings are validated above (structure + decode), but carriers are not published
    # values: drop them before metadata resolution, coverage and the companion asset.
    msgs = {k: v for k, v in msgs.items() if not md.is_carrier(v)}
    resolved = {}
    if "sidecar" in opt:
        side = md.load(opt["sidecar"][0])
        resolved, sbad = md.resolve(side, msgs)
        if sbad:
            sys.exit(f"{opt['sidecar'][0]}: {len(sbad)} problems, run scripts/metadata.py check")
        # A fixture is an established reading: none on a message whose meaning is a hypothesis
        # (level NOT_YET_CONFIRMED, docs/hypotheses.md). Promotion adds the reading with its record.
        hyp = sorted({it["key"] for it in items if resolved.get(it["key"], {}).get("e", {}).get("status") == "hypothesis"})
        if hyp:
            print(f"{name}: FAIL, readings of hypotheses (promote them first): {', '.join(hyp)}")
            sys.exit(1)
    cov = coverage(items, msgs, resolved)
    print(f"{name}: ok, {cov['readings']} readings of {cov['covered']} messages out of {cov['messages']}, {how}")
    if resolved:
        for title, table in (("kind", cov["by_kind"]), ("device", cov["by_device"])):
            print(f"  by {title}: " + ", ".join(f"{k} {v['covered']}/{v['messages']}" for k, v in table.items()))
    if blocks:
        print(f"  parameter blocks: check byte recomputed in {blocks}")
    if examples is not None:
        print(f"  @example: {examples} in {opt['examples'][0]}, each a reading above")
    if cov["refused_by_ebusd"]:
        print(f"  KNOWN DEFECT, ebusd refuses every recorded telegram of: {', '.join(cov['refused_by_ebusd'])}")
    if cov["not_covered"]:
        print(f"  no reading: {', '.join(cov['not_covered'][:12])}"
              + (f" and {len(cov['not_covered']) - 12} more" if len(cov["not_covered"]) > 12 else ""))
    if pos[0] == "check":
        return
    out = []
    for it in items:
        if it["key"] not in resolved:  # carrier reading: validated, but not part of the asset
            continue
        o = {k: it[k] for k in ("circuit", "message", "type", "qq", "zz", "pbsb", "master")}
        if it["slave"] is not None:
            o["slave"] = it["slave"]
        o["telegram"] = it["telegram"]
        o["device"] = resolved[it["key"]]["device"]
        if "error" in it:
            o["error"] = it["error"]
        else:
            o["expect"] = {k: (None if v == NA else v) for k, v in it["expect"].items()}
            o["decoded"], o["text"] = it["decoded"], it["text"]
        for k in ("evidence", "date", "case", "note", "without"):
            if k in it:
                o[k] = it[k]
        out.append(o)
    doc = {
        "schema": SCHEMA,
        "definitions": {"version": opt["version"][0], "commit": opt.get("commit", [None])[0],
                        "messages": len(msgs)},
        "verified": {"by": "ebusd", "release": opt.get("release", [os.path.basename(binary)])[0],
                     "loaded": "lot files only, no scan"},
        "coverage": cov,
        "readings": out,
    }
    with open(pos[3], "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"fixtures: {os.path.relpath(pos[3], ROOT)}, schema {SCHEMA}")


if __name__ == "__main__":
    main()
