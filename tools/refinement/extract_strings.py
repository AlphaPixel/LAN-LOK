#!/usr/bin/env python3
"""Extract QuickBASIC string literals from LANLOKDS.BIN, the game's separate
64K far-string data segment (NOT embedded in the .EXE).

Confirmed layout (verified byte-for-byte against known strings, e.g. the
"PLAYER FILE FULL..." message, and cross-checked against a real `MOV AX,imm`
reference found in the ORIGINAL disassembly at 1000:b99c):

    addr ->  [length:u16 LE][self_offset:u16 LE][length bytes of text]

`addr` is exactly the immediate value code loads via `MOV AX, addr` right
before pushing it and calling a print/input routine -- i.e. `addr` is the
offset of the LENGTH field itself, not of self_offset or the text. This is
what a disassembly reference should be looked up against.

`self_offset` is redundant/self-referential: it always equals `addr + 4`
(the text's own start position), which gives a strong, essentially
false-positive-free validation check -- far more reliable than the earlier
heuristics (chain-adjacency / MOV-AX cross-reference against the .EXE) used
before LANLOKDS.BIN's existence was known.

IMPORTANT: lookups must use addresses taken from the ORIGINAL executable's
disassembly (e.g. lanlok_blindpatched_listing2.asm), not the current
reconstructed build's listing -- the new build still has instruction
misalignment in places, so its string-reference addresses aren't reliable
yet. This tool is meant to help pin down what a given original-build
reference actually prints, as an anchor for fixing lanlokre.bas.
"""
import sys

MAX_LEN = 250


def find_strings(data: bytes):
    """Return {addr: (length, text)} for every position that satisfies the
    self_offset == addr + 4 invariant."""
    results = {}
    n = len(data)
    for addr in range(0, n - 4):
        length = data[addr] | (data[addr + 1] << 8)
        if not (1 <= length <= MAX_LEN):
            continue
        self_offset = data[addr + 2] | (data[addr + 3] << 8)
        if self_offset != addr + 4:
            continue
        text_start = addr + 4
        text_end = text_start + length
        if text_end > n:
            continue
        results[addr] = (length, data[text_start:text_end])
    return results


def main():
    if len(sys.argv) < 2:
        print("usage: extract_strings.py <LANLOKDS.BIN> [--lookup 0xADDR] [--dump]")
        sys.exit(1)
    path = sys.argv[1]
    args = sys.argv[2:]

    with open(path, "rb") as f:
        data = f.read()

    strings = find_strings(data)

    if "--lookup" in args:
        idx = args.index("--lookup")
        addr = int(args[idx + 1], 16)
        if addr in strings:
            length, text = strings[addr]
            clean = text.decode("latin1").replace("\r", "\\r").replace("\n", "\\n")
            print(f"0x{addr:04x}  len={length}  text={clean!r}")
        else:
            print(f"0x{addr:04x}: no valid string descriptor at this address "
                  f"(not a length-field position, or self_offset check failed)")
        return

    print(f"# {len(strings)} confirmed string descriptors in {path}\n")
    for addr in sorted(strings):
        length, text = strings[addr]
        clean = text.decode("latin1").replace("\r", "\\r").replace("\n", "\\n")
        print(f"0x{addr:04x}  len={length:3d}  text={clean!r}")


if __name__ == "__main__":
    main()
