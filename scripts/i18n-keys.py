#!/usr/bin/env python3
"""Lists the comment strings of the lot files and compares them with a translation file.

  scripts/i18n-keys.py <english csv tree> list
  scripts/i18n-keys.py <english csv tree> check <translation.yaml> [--strict] [--complete]
                       [--base=<translation.yaml of the base ref>] [--missing]
  scripts/i18n-keys.py <english csv tree> compare <translated csv tree>

<english csv tree> is the folder a compile without translations wrote, the one that holds
broadcast.csv and the lot folder (out/csv/@ebusd/ebus-typespec after scripts/check.sh).

The lot files are those named with the identification of the devices, ZZ.w.<circuit>.csv, and
broadcast.csv, in the lot folder (LOT_DIR, default wolf). The strings are the message comments
and the field comments of these files, as the emitter looks them up: whole string, exact,
without the "[WCRC] " marker it puts in front after translation. In broadcast.csv only the
messages of the lots count (LOT_BROADCAST, default KaStatus and Datetime): the others are the Wolf messages
of the official configuration, which stay in English.

check prints the coverage (strings with a key, strings without) and the keys of the file that
match no comment of the whole tree. With --strict, such a key is an error (exit 1): it is a
comment that changed or went away. Without it, keys that match another file of the tree are
reported apart: keys are global, a shared translation file may hold them (de.yaml of upstream).
With --base=<file>, the same file as the base ref has it (upstream's): only the keys the base
lacks, the ones the fork added, must match a comment, and the base's own keys are counted, not
checked. With --complete, a comment string of the lot files without a key is an error, unless
the file has no key of the lot files at all (a language the fork does not translate).

compare checks that a tree compiled with a translation file differs from the English one only
in the comments: same files, same lines, every other column identical, the "[WCRC] " marker
kept. It prints how many lines of the lot files changed.
"""
import csv
import glob
import os
import re
import sys

LOT = os.environ.get("LOT_DIR", "wolf")
LOT_BROADCAST = set(os.environ.get("LOT_BROADCAST", "KaStatus Datetime").split())
MARKER = "[WCRC] "
KEY_RE = re.compile(r"""^(?:"((?:[^"\\]|\\.)*)"|'((?:[^']|'')*)'|([^#'"].*?))\s*:(?:\s+(.*))?$""")


def comment_cols(header):
    """From the CSV header: (message comment index, first field comment index, field stride).
    Read from the header so the optional message-level `crc` column and the optional per-field
    `fills` column (which shift the field groups) are handled."""
    fstart = next((i for i, h in enumerate(header) if h.startswith("*")), 9)
    group = header[fstart:]
    stride = len(group) if group else 7
    cmt = group.index("comment") if "comment" in group else stride - 1
    return 4, fstart + cmt, stride


def comments(path, only=None):
    """Message and field comments of one CSV file, in order; of the named messages if given."""
    out = []
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    mc, fc, stride = comment_cols(rows[0]) if rows else (4, 15, 7)
    for row in rows[1:]:
        if not row or row[0].startswith(("*", "#")) or len(row) < 9:
            continue
        if only is not None and row[3] not in only:
            continue
        cells = [row[mc]] + row[fc::stride]
        for c in cells:
            c = c.strip()
            if c.startswith(MARKER):
                c = c[len(MARKER):]
            if c:
                out.append(c)
    return out


# The fork's own files outside the lot folder (OWN_FILES of scripts/check.sh, default the WRSol's
# tem/15..wrsol.* and tem/fc..wrsol.*): their comments count as the lot's. OWN_FILES= for none.
OWN = os.environ.get("OWN_FILES", "tem/15..wrsol.* tem/fc..wrsol.*").split()


def lot_files(tree):
    files = glob.glob(os.path.join(tree, LOT, "??.w.*.csv"))
    if not files:
        return []
    own = {f for stem in OWN for f in glob.glob(os.path.join(tree, stem + ".csv"))}
    return sorted(files + glob.glob(os.path.join(tree, LOT, "broadcast.csv")) + list(own))


def lot_comments(tree):
    """Comments of the lot files; of broadcast.csv, those of the messages of the lots only."""
    out = []
    for f in lot_files(tree):
        out += comments(f, LOT_BROADCAST if os.path.basename(f) == "broadcast.csv" else None)
    return out


def tree_files(tree):
    return sorted(glob.glob(os.path.join(tree, "**", "*.csv"), recursive=True))


def keys(path):
    """Keys of a flat YAML map, in order, with value and line number. No YAML library needed:
    one "key: value" per line, key plain or quoted; indented lines continue the value above."""
    out = []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if not line.strip() or line.lstrip().startswith("#") or line[0] in " \t":
                continue
            m = KEY_RE.match(line)
            if not m:
                sys.exit(f"{path}:{n}: not a 'key: value' line: {line}")
            if m.group(1) is not None:
                k = re.sub(r"\\(.)", r"\1", m.group(1))
            elif m.group(2) is not None:
                k = m.group(2).replace("''", "'")
            else:
                k = m.group(3)
            out.append((k, m.group(4) or "", n))
    return out


def compare(tree, other):
    a = {os.path.relpath(f, tree) for f in tree_files(tree)}
    b = {os.path.relpath(f, other) for f in tree_files(other)}
    bad = [f"only in one tree: {f}" for f in sorted(a ^ b)]
    lot = {os.path.relpath(f, tree) for f in lot_files(tree)}
    changed = total = 0
    for rel in sorted(a & b):
        with open(os.path.join(tree, rel), newline="", encoding="utf-8") as f:
            ra = list(csv.reader(f))
        with open(os.path.join(other, rel), newline="", encoding="utf-8") as f:
            rb = list(csv.reader(f))
        if len(ra) != len(rb):
            bad.append(f"{rel}: {len(ra)} lines in English, {len(rb)} translated")
            continue
        mc, fc, stride = comment_cols(ra[0]) if ra else (4, 15, 7)
        for n, (x, y) in enumerate(zip(ra, rb, strict=False), 1):
            if x == y:
                total += rel in lot
                continue
            data = n > 1 and x and not x[0].startswith(("*", "#")) and len(x) >= 9
            where = {mc} | set(range(fc, max(len(x), len(y)), stride)) if data else set()
            if len(x) != len(y) or any(p != q and i not in where for i, (p, q) in enumerate(zip(x, y, strict=False))):
                bad.append(f"{rel}:{n}: differs outside the comment columns")
            elif any(x[i].startswith(MARKER) != y[i].startswith(MARKER) for i in where if i < len(x)):
                bad.append(f"{rel}:{n}: {MARKER.strip()} marker lost or added")
            elif any(bool(x[i]) != bool(y[i]) for i in where if i < len(x)):
                bad.append(f"{rel}:{n}: a comment appeared or went away")
            if rel in lot:
                total += 1
                changed += 1
    if bad:
        print(f"compare: FAIL, {len(bad)} differences")
        for line in bad[:20]:
            print(f"  {line}")
        sys.exit(1)
    print(f"compare: ok, {len(a)} files, same lines, only comments differ "
          f"({changed} of {total} lines of the lot files translated)")


def with_stop(strings):
    """The emitter also matches a key without its final full stop."""
    s = set(strings)
    return s | {x[:-1] for x in s if x.endswith(".")}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--") and "=" not in a}
    opts = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    if len(args) < 2 or args[1] not in ("list", "check", "compare") or (args[1] != "list" and len(args) < 3):
        sys.exit(__doc__)
    tree = args[0]
    if args[1] == "compare":
        return compare(tree, args[2])
    files = lot_files(tree)
    if not files:
        sys.exit(f"no {LOT}/??.w.*.csv under {tree}")
    lot = lot_comments(tree)
    distinct = sorted(set(lot))
    if args[1] == "list":
        print("\n".join(distinct))
        return
    pairs = keys(args[2])
    name = os.path.basename(args[2])
    seen, dup = set(), []
    for k, _, n in pairs:
        if k in seen:
            dup.append(f"{n}: {k}")
        seen.add(k)
    have = with_stop(seen)
    everything = set()
    for f in tree_files(tree):
        everything |= set(comments(f))
    missing = [s for s in distinct if s not in have]
    inlot = [k for k in seen if k in set(distinct) or k + "." in set(distinct)]
    nowhere = sorted(k for k in seen if k not in everything and k + "." not in everything)
    base = {k for k, _, _ in keys(opts["base"])} if "base" in opts else None
    added = [k for k in nowhere if base is not None and k not in base]
    elsewhere = len(seen) - len(inlot) - len(nowhere)
    print(f"{name}: {len(seen)} keys, {len(inlot)} for the {len(distinct)} comment strings of "
          f"the lot files, {len(missing)} strings without a key"
          + (f", {elsewhere} keys of other files" if elsewhere else ""))
    if "--missing" in flags:
        for s in missing:
            print(f"  no key: {s}")
    bad = 0
    if missing and inlot and "--complete" in flags:
        print(f"{name}: FAIL, {len(missing)} comment strings of the lot files without a key"); bad = 1
        for s in missing[:20]:
            print(f"  no key: {s}")
    if dup:
        print(f"{name}: FAIL, {len(dup)} duplicate keys"); bad = 1
        for d in dup:
            print(f"  line {d}")
    if nowhere and "--strict" in flags:
        print(f"{name}: FAIL, {len(nowhere)} keys match no comment"); bad = 1
        for k in nowhere:
            print(f"  {k}")
    elif added:
        print(f"{name}: FAIL, {len(added)} keys added to the base's file match no comment"); bad = 1
        for k in added:
            print(f"  {k}")
    if nowhere and "--strict" not in flags and len(nowhere) > len(added):
        print(f"{name}: {len(nowhere) - len(added)} keys match no comment of the tree "
              f"(not checked: {'keys of the base' if base is not None else 'shared file'})")
    sys.exit(bad)


if __name__ == "__main__":
    main()
