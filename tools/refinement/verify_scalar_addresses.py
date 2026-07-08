#!/usr/bin/env python3
"""Ground-truth scalar/array address verifier.

Rather than predicting addresses from source order (sim_addresses.py's
approach, now known to be unreliable), this walks the ACTUAL aligned
instruction stream between the original and our current build (using the
same SequenceMatcher technique as diff_bytelen.py, which already confirms
0 real diff blocks / near-perfect alignment) and extracts a direct
address-to-address mapping from every 'equal' (matched) instruction pair
that references a data memory operand.

For each glossary-listed variable (whose target address is by definition
an address in the ORIGINAL), this looks up what address our build's
corresponding aligned instruction actually references. If they match, the
variable is confirmed byte-exact. If not, this reports the REAL address
in our build directly from disassembly -- no prediction/simulation involved.
"""
import re
import sys
from collections import Counter

DATA_MEM_RE = re.compile(r'\[(?:SI \+ |BX \+ |BP \+ -?)?(0x[0-9a-f]+)\]')
IMM_ADDR_RE = re.compile(r'^(?:MOV|PUSH)\s+(?:AX|BX|CX|DX|SI|DI|BP),(0x[0-9a-f]+)$')


def parse(path, end_addr=None):
    """Returns list of (addr, nbytes, mnem, raw_operand, norm_token)."""
    toks = []
    line_re = re.compile(r'^1000:([0-9a-f]{4})\s+((?:[0-9a-f]{2} ?)+)\s+(\S+)\s*(.*)$')
    hexnum_re = re.compile(r'0x[0-9a-f]+', re.I)
    labelref_re = re.compile(r'\b(?:SUB|FUN|LAB)_[0-9a-fA-F]{4}_[0-9a-fA-F]+(?:\+\d+)?\b')
    jump_mnems = {'JMP','JA','JB','JC','JNC','JZ','JNZ','JBE','JNBE','JAE','JNAE',
                  'JG','JL','JGE','JLE','JS','JNS','JO','JNO','JP','JNP','JCXZ',
                  'LOOP','LOOPZ','LOOPNZ','CALL','CALLF'}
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
            bytehex = m.group(2).strip()
            nbytes = len(bytehex.split())
            operand = m.group(4).strip()
            operand = re.split(r'\s{2,}', operand)[0].strip()
            if mnem == '??':
                continue
            if mnem in jump_mnems:
                norm = '<TARGET>'
            else:
                norm = labelref_re.sub('<ADDR>', operand)
                norm = hexnum_re.sub('<IMM>', norm)
            toks.append((addr, nbytes, mnem, operand, f"{mnem} {norm}"))
    return toks


def extract_data_addr(mnem, operand):
    """Return the data memory address referenced by this instruction, or None."""
    if mnem in ('MOV', 'PUSH'):
        m = IMM_ADDR_RE.match(f"{mnem} {operand}")
        if m:
            return int(m.group(1), 16)
    m = DATA_MEM_RE.search(operand)
    if m:
        return int(m.group(1), 16)
    return None


def build_address_map(orig_toks, new_toks):
    """Align via SequenceMatcher on normalized tokens, return dict
    orig_addr -> Counter(new_addr -> count) for every equal-block pair
    where both sides reference a data address."""
    import difflib
    orig_norm = [t[4] for t in orig_toks]
    new_norm = [t[4] for t in new_toks]
    sm = difflib.SequenceMatcher(None, orig_norm, new_norm, autojunk=False)
    addr_map = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != 'equal':
            continue
        for k in range(i2 - i1):
            oi = i1 + k
            ni = j1 + k
            _, _, omnem, oop, _ = orig_toks[oi]
            _, _, nmnem, nop, _ = new_toks[ni]
            oaddr = extract_data_addr(omnem, oop)
            naddr = extract_data_addr(nmnem, nop)
            if oaddr is not None and naddr is not None:
                addr_map.setdefault(oaddr, Counter())[naddr] += 1
    return addr_map


def main():
    new_listing = sys.argv[1] if len(sys.argv) > 1 else 'lanlokre_blindpatched_listing82.asm'

    orig_toks = parse('lanlok_blindpatched_listing2.asm', end_addr=0xbd2d)
    new_toks = parse(new_listing)

    addr_map = build_address_map(orig_toks, new_toks)

    glossary_re = re.compile(r"^'\s+([A-Za-z_][A-Za-z0-9_]*[!$#]?)\s*=([FS])([0-9a-f]+)([!$#]?)\s")
    targets = {}
    with open('lanlokre-annotated.bas', errors='ignore') as f:
        for line in f:
            m = glossary_re.match(line)
            if m:
                name, kind, hexaddr, sigil = m.groups()
                targets[name] = int(hexaddr, 16)

    matched = 0
    mismatched = 0
    no_data = 0
    print(f"{'name':15s} {'target':>10s} {'real(new)':>10s} {'occurrences':>12s}  status")
    for name in sorted(targets, key=lambda n: targets[n]):
        target = targets[name]
        if target not in addr_map:
            no_data += 1
            print(f"{name:15s} 0x{target:08x} {'(no data)':>10s} {'':>12s}  NO_REFERENCE_FOUND")
            continue
        counter = addr_map[target]
        best_addr, best_count = counter.most_common(1)[0]
        total = sum(counter.values())
        status = "EXACT" if best_addr == target else "MISMATCH"
        if status == "EXACT":
            matched += 1
        else:
            mismatched += 1
        conflict = "" if len(counter) == 1 else f"  (CONFLICTING: {dict(counter)})"
        print(f"{name:15s} 0x{target:08x} 0x{best_addr:08x} {best_count:4d}/{total:<4d}      {status}{conflict}")

    print(f"\nmatched={matched} mismatched={mismatched} no_reference_found={no_data} total_glossary={len(targets)}")


if __name__ == '__main__':
    main()
