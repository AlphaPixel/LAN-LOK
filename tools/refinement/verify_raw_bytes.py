#!/usr/bin/env python3
"""Strict raw-byte verifier: walks the ALIGNED (equal) instruction pairs
between the original and our build (same SequenceMatcher alignment used by
diff_bytelen.py, which already confirms 0 real diff blocks), and compares
RAW INSTRUCTION BYTES directly -- not just normalized shape.

The only bytes allowed to differ are the target-address bytes of CALL/
CALLF/jump instructions (since those point into the QuickBASIC runtime
library, whose absolute layout is expected to shift between builds and is
already deliberately excluded by this project's whole diffing methodology).
Everything else -- opcodes, data-memory addresses, immediates, NOPs,
padding -- must match byte-for-byte with zero exceptions.
"""
import re
import sys
import difflib

CALL_JMP_MNEMS = {
    'JMP', 'JA', 'JB', 'JC', 'JNC', 'JZ', 'JNZ', 'JBE', 'JNBE', 'JAE', 'JNAE',
    'JG', 'JL', 'JGE', 'JLE', 'JS', 'JNS', 'JO', 'JNO', 'JP', 'JNP', 'JCXZ',
    'LOOP', 'LOOPZ', 'LOOPNZ', 'CALL', 'CALLF',
}


def parse(path, end_addr=None):
    """Returns list of (addr, raw_bytes, mnem, operand, norm_token)."""
    toks = []
    line_re = re.compile(r'^1000:([0-9a-f]{4})\s+((?:[0-9a-f]{2} ?)+)\s+(\S+)\s*(.*)$')
    hexnum_re = re.compile(r'0x[0-9a-f]+', re.I)
    labelref_re = re.compile(r'\b(?:SUB|FUN|LAB)_[0-9a-fA-F]{4}_[0-9a-fA-F]+(?:\+\d+)?\b')
    with open(path, 'r', errors='ignore') as f:
        for line in f:
            m = line_re.match(line)
            if not m:
                continue
            addr = int(m.group(1), 16)
            if addr < 0x30:
                continue
            if end_addr is not None and addr > end_addr:
                break
            mnem = m.group(3)
            bytehex = bytes.fromhex(m.group(2).strip().replace(' ', ''))
            operand = m.group(4).strip()
            operand = re.split(r'\s{2,}', operand)[0].strip()
            if mnem == '??':
                continue
            if mnem in CALL_JMP_MNEMS:
                norm = '<TARGET>'
            else:
                norm = labelref_re.sub('<ADDR>', operand)
                norm = hexnum_re.sub('<IMM>', norm)
            toks.append((addr, bytehex, mnem, operand, f"{mnem} {norm}"))
    return toks


def opcode_prefix_len(mnem, raw):
    """How many leading bytes of this instruction are the fixed opcode
    (not part of the address/immediate operand) -- used to know which
    trailing bytes to excuse for CALL/CALLF/Jcc targets."""
    if mnem == 'CALLF':
        return 1   # 9A + 4-byte far ptr
    if mnem == 'CALL':
        return 1   # E8 + 2-byte near rel, OR far variants; near is common here
    if mnem in CALL_JMP_MNEMS:
        # short Jcc (2 bytes: opcode+rel8) or near JMP (3 bytes: E9+rel16)
        if raw[0] == 0xE9:
            return 1
        return 1
    return len(raw)  # no exception -- everything must match


def main():
    new_listing = sys.argv[1] if len(sys.argv) > 1 else 'lanlokre_blindpatched_listing83.asm'

    orig_toks = parse('lanlok_blindpatched_listing2.asm', end_addr=0xbd2d)
    new_toks = parse(new_listing)

    orig_norm = [t[4] for t in orig_toks]
    new_norm = [t[4] for t in new_toks]
    sm = difflib.SequenceMatcher(None, orig_norm, new_norm, autojunk=False)

    total_pairs = 0
    byte_exact = 0
    target_only_diff = 0
    real_mismatch = []

    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != 'equal':
            continue
        for k in range(i2 - i1):
            oi = i1 + k
            ni = j1 + k
            oaddr, oraw, omnem, oop, _ = orig_toks[oi]
            naddr, nraw, nmnem, nop, _ = new_toks[ni]
            total_pairs += 1
            if oraw == nraw:
                byte_exact += 1
                continue
            if len(oraw) != len(nraw):
                real_mismatch.append((oaddr, naddr, omnem, oop, oraw.hex(), nmnem, nop, nraw.hex(), "LENGTH_DIFFERS"))
                continue
            prefix = opcode_prefix_len(omnem, oraw)
            if oraw[:prefix] == nraw[:prefix] and omnem in CALL_JMP_MNEMS:
                target_only_diff += 1
            else:
                real_mismatch.append((oaddr, naddr, omnem, oop, oraw.hex(), nmnem, nop, nraw.hex(), "NON_TARGET_BYTES_DIFFER"))

    print(f"Total aligned instruction pairs checked: {total_pairs}")
    print(f"Byte-for-byte identical:                 {byte_exact}")
    print(f"Differ ONLY in call/jump target bytes:    {target_only_diff}")
    print(f"REAL mismatches (non-target bytes):       {len(real_mismatch)}")
    print()
    for oaddr, naddr, omnem, oop, ohex, nmnem, nop, nhex, reason in real_mismatch[:50]:
        print(f"  [{reason}] orig 1000:{oaddr:04x} {omnem} {oop} ({ohex})  vs  new 1000:{naddr:04x} {nmnem} {nop} ({nhex})")


if __name__ == '__main__':
    main()
