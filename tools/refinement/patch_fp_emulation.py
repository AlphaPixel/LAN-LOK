#!/usr/bin/env python3
"""Blind linear scan-and-replace of QuickBasic 8087-emulation INT opcodes with their real
NOP+ESC encoding, so Ghidra's x86 decoder can disassemble the code segment without desyncing.

INT 34h-3Bh (CD 34..CD 3B) -> NOP (90) + ESC opcode D8..DF (one of the 8 real 8087 ESC
    opcodes the emulator interrupt stands in for). Confirmed against lanlok.asm: e.g. CD 35 04
    (INT 35h, modrm 04 for [SI]) disassembles as separate NOP / FLD float ptr [SI] lines, i.e.
    raw bytes 90 D9 04 -- NOP first, not FWAIT.
INT 3Dh (CD 3D) -> standalone FWAIT trap (no ESC opcode follows) -> NOP (90) + FWAIT (9B).
INT 3Ch is intentionally left untouched -- not part of either confirmed pattern.

This is a same-length, position-preserving replacement (2 bytes -> 2 bytes), so it never shifts
any other offset in the file. Restricted to the CODE_0 segment (the user's compiled BASIC
program, file offset 0x200 to 0x200+0x19380) since CODE_1 is QB runtime startup glue that
doesn't contain floating point code. See project memory project_fp_emulation_int_patch.md.
"""
import sys

HEADER_SIZE = 0x200
CODE0_FILE_START = HEADER_SIZE
CODE0_SIZE = 0x19380
CODE0_FILE_END = CODE0_FILE_START + CODE0_SIZE
ENTRY_OFFSET = 0x30  # skip the QB compiler metadata block; real code starts here


def patch_range(data: bytearray, start: int, end: int) -> int:
    count = 0
    i = start
    while i < end - 1:
        if data[i] == 0xCD and 0x34 <= data[i + 1] <= 0x3D and data[i + 1] != 0x3C:
            op = data[i + 1]
            data[i] = 0x90  # NOP
            if op == 0x3D:
                data[i + 1] = 0x9B  # FWAIT
            else:
                data[i + 1] = 0xD8 + (op - 0x34)  # ESC opcode D8..DF
            count += 1
            i += 2
        else:
            i += 1
    return count


def main():
    if len(sys.argv) != 3:
        print("usage: patch_fp_emulation.py <input.exe> <output.exe>")
        sys.exit(1)

    in_path, out_path = sys.argv[1], sys.argv[2]
    with open(in_path, "rb") as f:
        data = bytearray(f.read())

    start = CODE0_FILE_START + ENTRY_OFFSET
    end = min(CODE0_FILE_END, len(data))
    count = patch_range(data, start, end)

    with open(out_path, "wb") as f:
        f.write(data)

    print(f"Patched {count} INT 34h-3Bh/3Dh occurrences in range "
          f"[{hex(start)}, {hex(end)}). Wrote {out_path}")


if __name__ == "__main__":
    main()
