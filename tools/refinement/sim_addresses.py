#!/usr/bin/env python3
"""Simulate BC.EXE's DGROUP scalar/array allocation order to predict our
build's variable addresses, for comparison against the ground-truth
original addresses recorded in lanlokre-annotated.bas's glossary.

Model (established empirically over this whole project):
  - Addresses are assigned in strict TEXTUAL first-use order (source scan
    order), not execution order.
  - A DIM for a fixed-length string (`DIM x AS STRING * N`) allocates N
    bytes in DGROUP at that exact point.
  - A DIM for a float array `(d1,d2)` allocates (d1+1)*(d2+1)*4 bytes
    (OPTION BASE 0, single-precision), at that exact point -- but ONLY
    if the array hasn't already been auto-dimensioned by an earlier
    reference (not expected here; all arrays here have explicit DIM
    before first use).
  - A bare scalar name ending in `!` (single) is 4 bytes, first time seen.
  - A bare scalar name ending in `#` (double) is 8 bytes, first time seen.
  - A bare scalar name ending in `$` (string) is a 4-byte descriptor,
    first time seen (actual chars live in a separate far heap, not DGROUP).
  - Integer (%) / long (&) sigils not used in this file (checked, none found).
  - Known BASIC keywords/builtins that happen to end in a sigil (CHR$,
    INKEY$, MID$, LEFT$, RIGHT$, STR$, SPACE$, TIME$, DATE$, STRING$ as a
    function) must be excluded -- they are not variables.
"""
import re
import sys

KEYWORDS_DOLLAR = {
    'CHR$', 'INKEY$', 'MID$', 'LEFT$', 'RIGHT$', 'STR$', 'SPACE$',
    'TIME$', 'DATE$', 'STRING$', 'HEX$', 'OCT$', 'LTRIM$', 'RTRIM$',
    'INPUT$', 'UCASE$', 'LCASE$', 'ENVIRON$', 'COMMAND$',
}

START_ADDR = 0x36  # empirically confirmed: TSTART! (first-ever scalar) lands here

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else 'lanlokre.bas'
    with open(path, 'r', errors='ignore') as f:
        lines = f.readlines()

    addr = START_ADDR
    seen = {}
    order = []

    tok_re = re.compile(r"[A-Za-z_][A-Za-z0-9_]*[!#$]?")
    dim_re = re.compile(
        r'^\s*DIM\s+([A-Za-z_][A-Za-z0-9_]*[!#$]?)\s*'
        r'(?:AS\s+STRING\s*\*\s*(\d+)|\(\s*(\d+)\s*,\s*(\d+)\s*\))',
        re.IGNORECASE
    )

    for lineno, raw in enumerate(lines, 1):
        line = raw.rstrip('\n')
        in_str = False
        blanked = []
        for ch in line:
            if ch == '"':
                in_str = not in_str
                blanked.append(' ')
            elif in_str:
                blanked.append(' ')
            else:
                blanked.append(ch)
        code = ''.join(blanked)
        if "'" in code:
            code = code[:code.index("'")]

        m = dim_re.match(code)
        if m:
            name = m.group(1)
            if m.group(2):
                size = int(m.group(2))
                if name not in seen:
                    seen[name] = (addr, size, 'STRING*%d' % size, lineno)
                    order.append(name)
                    addr += size
            else:
                d1, d2 = int(m.group(3)), int(m.group(4))
                size = (d1 + 1) * (d2 + 1) * 4
                if name not in seen:
                    seen[name] = (addr, size, 'ARRAY(%d,%d)' % (d1, d2), lineno)
                    order.append(name)
                    addr += size
            continue

        for tok in tok_re.findall(code):
            if not tok:
                continue
            up = tok.upper()
            if tok[-1] == '$':
                if up in KEYWORDS_DOLLAR:
                    continue
                size = 4
            elif tok[-1] == '!':
                size = 4
            elif tok[-1] == '#':
                size = 8
            else:
                continue
            if tok in seen:
                continue
            seen[tok] = (addr, size, 'scalar', lineno)
            order.append(tok)
            addr += size

    for name in order:
        a, size, kind, lineno = seen[name]
        print(f"{name:15s} predicted=0x{a:04x}  size={size:6d}  {kind:12s} line={lineno}")

if __name__ == '__main__':
    main()
