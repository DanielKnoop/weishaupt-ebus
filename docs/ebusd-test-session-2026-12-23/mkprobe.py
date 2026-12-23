"""Generate the read-only probe files of the ebusd test session of 2026-12-23.

Every message is a read of the vendor tool's own form: a two-byte register read (09 02) or a
memory read of the automat (50 00, area 1 RAM or 3 XRAM); nothing here can write. Register 1193 holds the byte a9, which ebusd
escapes on the bus, as for 425 and 426 on 2026-12-18.
Run: python3 mkprobe.py <output folder>
"""
import sys

H = "# type,circuit,name,comment,QQ,ZZ,PBSB,ID,field,part,type,divider,values,unit,comment\n"
# (address, register): in the tool's windows, no answer in any record
REGISTERS = [("35", r) for r in (1193, 1257)] \
    + [("f5", r) for r in (3, 45, 303, 304, 443, 444, 2560, 2578)]
# (name, items (area, address, bytes)): single values the tool's process tabs read
MEMORY = [
    ("ram_6f_71", [(1, 0x6F, 1), (1, 0x71, 1)]),  # hot-water setpoint, outside temperature
    ("ram_72_74", [(1, 0x72, 1), (1, 0x74, 1)]),  # state bytes HZZUSTBM, WWZUSTBM
    ("xram_77_b3", [(3, 0x77, 1), (3, 0xB3, 2)]),  # input 0-10 V, anti-cycling time
]


def crc(data):
    """The service's check byte (evidence/register-crc.md): polynomial 0x5C, init = first byte."""
    c = data[0]
    for b in data[1:]:
        for _ in range(8):
            c = ((c << 1) ^ 0x5C) & 0xFF if c & 0x80 else c << 1
        c ^= b
    return c


def memory_id(items):
    body = [x for area, address, n in items for x in ((n - 1) << 4 | area, address)]
    return bytes([crc(body), *body])


def register_line(zz, r):
    lo, hi = r & 0xFF, r >> 8
    return f"r1,probe{zz},r0902_{r:04x},reg {r},,{zz},0902,{lo:02x}{hi:02x}02,value,s,HEX:2,,,,"


def memory_line(zz, name, items):
    ident = memory_id(items)
    n = 1 + sum(i[2] for i in items)  # the status byte first
    return f"r1,probe{zz},r5000_{name},{name},,{zz},5000,{ident.hex()},value,s,HEX:{n},,,,"


def write(folder, name, lines):
    with open(f"{folder}/{name}.csv", "w") as f:
        f.write(H + "\n".join(lines) + "\n")
    return len(lines)


if __name__ == "__main__":
    # identifiers on record (sessions of 2026-12-18 and 2026-12-19)
    for want, items in (("3501210125", [(1, 0x21, 1), (1, 0x25, 1)]), ("9e0165016a", [(1, 0x65, 1), (1, 0x6A, 1)]),
                        ("c6b202", [(2, 0x02, 12)]), ("09a20e022d", [(2, 0x0E, 11), (2, 0x2D, 1)])):
        assert memory_id(items).hex() == want, want
    out = sys.argv[1]
    print(write(out, "h-room-units", [register_line(*x) for x in REGISTERS])
          + write(out, "i-boilers", [memory_line(zz, *m) for zz in ("08", "18") for m in MEMORY]), "reads")
