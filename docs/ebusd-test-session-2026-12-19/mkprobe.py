"""Generate the read-only probe files of the ebusd test session of 2026-12-19.

Every message is an r1 read (09 02, the vendor tool's own two-byte register read); nothing
here can write. Run: python3 mkprobe.py <output folder>
"""
import sys
H = "# type,circuit,name,comment,QQ,ZZ,PBSB,ID,field,part,type,divider,values,unit,comment\n"
# (address, register): asked by the vendor tool, "no value" or "no sensor" in the survey of 2026-11-19
ASKED = [('15', r) for r in (118, 120, 309, 65006)] \
    + [('35', r) for r in (3, 13, 82, 86, 87, 129, 271, 277, 297, 298, 857, 1710, 2588, 2601)] \
    + [('52', 12)] \
    + [('75', r) for r in (2204, 2205, 2206, 2207, 2208, 2209, 2210, 3103, 3105)] \
    + [('f5', 1711)]
# the same settings at the modules that hold the room units' circuits
MODULES = [('51', r) for r in (86, 87, 129, 271, 277, 857, 1710, 1711,
                               2204, 2205, 2206, 2207, 2208, 2209, 2210, 3103, 3105)] \
    + [('52', r) for r in (129, 271, 277, 1711, 2204, 2205, 2206, 2207, 2208, 2209, 2210,
                           3103, 3105)]


def line(zz, r):
    lo, hi = r & 0xff, r >> 8
    assert 0xa9 not in (lo, hi) and 0xaa not in (lo, hi)
    return f"r1,probe{zz},r0902_{r:04x},reg {r},,{zz},0902,{lo:02x}{hi:02x}02,value,s,HEX:2,,,,"


def write(folder, name, items):
    with open(f"{folder}/{name}.csv", "w") as f:
        f.write(H + "\n".join(line(*x) for x in items) + "\n")
    return len(items)


if __name__ == "__main__":
    out = sys.argv[1]
    n = write(out, "f-asked", ASKED) + write(out, "g-modules", MODULES)
    print(n, "reads")
