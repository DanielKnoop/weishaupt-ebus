#!/usr/bin/env python3
"""What a batch changed in the simulator's state, and whether a restore is exact.

    scripts/toolsim_statediff.py <state before> <state after> [--restore]

Both files are states saved by scripts/toolsim.py (`save` at the console, `--state`). Prints
each register and memory byte that differs, per device, with its value before and after (`-`
where one side does not hold it), and exits 0 when the two states are identical, 1 otherwise.
A write batch on the simulator is checked twice with it: after the batch (the writes it made,
to compare with the tool's screens and the log), and after the restore (no line, exit 0).

With `--restore` it prints instead the console commands of scripts/toolsim.py that bring the
running simulator from the second state back to the first (`set` for a changed value, `unset`
for one the first state did not hold), so that a batch is undone without a restart (a restart
leaves the tool on a dead connection). Send them, then `save`, then check again without it.
"""
import json
import sys


def load(path):
    with open(path) as f:
        return json.load(f)


def show(v, width):
    return "-" if v is None else f"{v:0{width}x}"


def diff(before, after):
    """Lines `<device> reg <n>: <before> -> <after>` and `<device> mem <area>:<addr>: ...`."""
    out = []
    for dev in sorted(set(before) | set(after)):
        a, b = before.get(dev, {}), after.get(dev, {})
        if dev not in before or dev not in after:
            out.append(f"{dev}: only in the {'second' if dev not in before else 'first'} state")
            continue
        ra, rb = a.get("regs", {}), b.get("regs", {})
        for k in sorted(set(ra) | set(rb), key=int):
            if ra.get(k) != rb.get(k):
                reg = int(k)
                out.append(f"{dev} reg {reg} (0x{reg:04x}): {show(ra.get(k), 4)} -> {show(rb.get(k), 4)}")
        ma, mb = a.get("mem", {}), b.get("mem", {})
        for k in sorted(set(ma) | set(mb)):
            if ma.get(k) != mb.get(k):
                out.append(f"{dev} mem {k}: {show(ma.get(k), 2)} -> {show(mb.get(k), 2)}")
    return out


def restore(before, after):
    """Console commands that turn `after` back into `before`."""
    out = []
    for dev in sorted(set(before) & set(after)):
        a, b = before[dev], after[dev]
        ra, rb = a.get("regs", {}), b.get("regs", {})
        for k in sorted(set(ra) | set(rb), key=int):
            if ra.get(k) != rb.get(k):
                out.append(f"set {dev} reg {k} 0x{ra[k]:04x}" if k in ra else f"unset {dev} reg {k}")
        ma, mb = a.get("mem", {}), b.get("mem", {})
        for k in sorted(set(ma) | set(mb)):
            if ma.get(k) != mb.get(k):
                area, _, addr = k.partition(":")
                out.append(f"set {dev} mem {area} 0x{addr} {ma[k]:02x}" if k in ma
                           else f"unset {dev} mem {area} 0x{addr}")
    return out


def main(argv):
    args = [x for x in argv[1:] if x != "--restore"]
    if len(args) != 2:
        sys.exit(__doc__.strip().splitlines()[2].strip())
    if "--restore" in argv:
        print("\n".join(restore(load(args[0]), load(args[1]))))
        return 0
    lines = diff(load(args[0]), load(args[1]))
    print("\n".join(lines) if lines else "identical")
    return 1 if lines else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
