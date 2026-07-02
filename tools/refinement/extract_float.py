#!/usr/bin/env python3
"""Read a 32-bit IEEE-754 float constant out of LANLOKDS.BIN at a given
address.

LANLOKDS.BIN holds both string descriptors (see extract_strings.py) and raw
float constants referenced directly by FLD/FADD/FSTP/etc as `float ptr
[addr]` operands in the disassembly. Unlike strings, float constants have no
header/self-describing structure -- the address just is the start of 4 raw
bytes, little-endian IEEE-754 single precision.

As with string lookups, addresses should come from the ORIGINAL executable's
disassembly, not the current reconstructed build's (which still has
instruction misalignment in places).
"""
import struct
import sys


def read_float(data: bytes, addr: int) -> float:
    chunk = data[addr:addr + 4]
    if len(chunk) < 4:
        raise ValueError(f"address 0x{addr:04x} + 4 bytes runs past end of file "
                          f"(file size {len(data)})")
    return struct.unpack("<f", chunk)[0]


def main():
    if len(sys.argv) < 3:
        print("usage: extract_float.py <LANLOKDS.BIN> 0xADDR [0xADDR ...]")
        sys.exit(1)
    path = sys.argv[1]
    with open(path, "rb") as f:
        data = f.read()

    for arg in sys.argv[2:]:
        addr = int(arg, 16)
        try:
            value = read_float(data, addr)
            raw = data[addr:addr + 4]
            print(f"0x{addr:04x}  bytes={raw.hex()}  float={value!r}")
        except ValueError as e:
            print(f"0x{addr:04x}  ERROR: {e}")


if __name__ == "__main__":
    main()
