#!/usr/bin/env python3
"""Map BASIC variable names to their compiled memory addresses in a specific
LANLOKRE build, using literal-constant assignments in lanlokre.bas as anchors.

Rationale: the compiled .EXE has no symbol table, so there is no direct way
to ask "what address is drawX! at in this build?". But QuickBASIC compiles
`var! = <literal>` (and the initializing half of `FOR var! = <literal> TO
...`) to a fixed, recognizable shape:

    FLD  float ptr [addr_of_literal_constant]
    FSTP float ptr [addr_of_var]

(with `90` NOP padding bytes interspersed, from the FP-emulation INT patch --
see project_fp_emulation_int_patch.md). If we already know a literal's value
from the source, we can find its constant address via LANLOKDS.BIN (same
technique as extract_float.py), then search the compiled .EXE for an FLD of
that exact address immediately followed by an FSTP -- whose operand is the
variable's address in *this* build.

This only anchors variables that have at least one literal assignment
somewhere in the source (or are a FOR-loop control variable). It does not
resolve arrays (indexed via computed base+offset, not a fixed address) or
pure accumulators that are only ever incremented/compared, never assigned a
literal.

Ambiguity: common literals (0, 1) match many source assignments and often
many FLD sites in the binary, so a given variable may come back with several
candidate addresses. Prefer anchors with rarer literal values (the two
LPause loop-count fixes were only findable/confirmable because 1.0 and 4.0
happened to be searched together with the surrounding call context -- for
bulk mapping here we just surface all candidates and let the caller
cross-check with a second, independent anchor for the same variable when the
first one is ambiguous).
"""
import re
import struct
import sys

HEADER_SIZE = 0x200
CODE0_FILE_START = HEADER_SIZE
CODE0_SIZE = 0x19380
CODE0_FILE_END = CODE0_FILE_START + CODE0_SIZE

ASSIGN_RE = re.compile(r'^\s*([A-Za-z_]\w*!)\s*=\s*(-?\d+(?:\.\d+)?)\s*$')
FOR_RE = re.compile(r'\bFOR\s+([A-Za-z_]\w*!?)\s*=\s*(-?\d+(?:\.\d+)?)\s+TO\s+(-?\d+(?:\.\d+)?)', re.IGNORECASE)


def parse_anchors(bas_path):
    """Return list of (var_name, literal_value, source_line_no, source_text)."""
    anchors = []
    with open(bas_path, "r", errors="ignore") as f:
        for lineno, line in enumerate(f, 1):
            code = line.split("'", 1)[0]  # strip BASIC comments
            for segment in code.split(":"):
                m = ASSIGN_RE.match(segment)
                if m:
                    name, lit = m.group(1), float(m.group(2))
                    anchors.append((name, lit, lineno, line.strip()))
                m = FOR_RE.search(segment)
                if m:
                    name, start, _end = m.group(1), float(m.group(2)), float(m.group(3))
                    if not name.endswith("!"):
                        name += "!"
                    anchors.append((name, start, lineno, line.strip()))
    return anchors


def find_constant_addrs(ds_data: bytes, value: float):
    target = struct.pack("<f", value)
    addrs = []
    start = 0
    while True:
        idx = ds_data.find(target, start)
        if idx < 0:
            break
        addrs.append(idx)
        start = idx + 1
    return addrs


def find_fld_fstp_pairs(exe_data: bytes, const_addr: int, max_gap: int = 16):
    """Find every `FLD [const_addr]` in CODE_0, and for each, look ahead up
    to max_gap bytes for a clean `FSTP [addr]` with no arithmetic (FADD/FSUB/
    FMUL/FDIV -- opcodes D8/DC) in between, i.e. a plain copy, not a compound
    expression. Returns list of FSTP target addresses (the variable)."""
    pattern = bytes([0xD9, 0x06]) + struct.pack("<H", const_addr)
    results = []
    start = CODE0_FILE_START
    while True:
        idx = exe_data.find(pattern, start, CODE0_FILE_END)
        if idx < 0:
            break
        window = exe_data[idx + 4: idx + 4 + max_gap]
        i = 0
        found_fstp = None
        clean = True
        while i < len(window) - 1:
            b = window[i]
            if b == 0x90:  # NOP padding
                i += 1
                continue
            if b == 0x9B:  # WAIT
                i += 1
                continue
            if b == 0xD9 and i + 1 < len(window) and window[i + 1] == 0x1E:
                if i + 3 < len(window):
                    var_addr = window[i + 2] | (window[i + 3] << 8)
                    found_fstp = var_addr
                break
            if b in (0xD8, 0xDC):  # FADD/FSUB/FMUL/FDIV etc -- compound expr
                clean = False
                break
            # anything else unexpected -- stop looking in this window
            break
        if found_fstp is not None and clean:
            results.append(found_fstp)
        start = idx + 1
    return results


def build_table(exe_path, ds_path, bas_path):
    with open(exe_path, "rb") as f:
        exe_data = f.read()
    with open(ds_path, "rb") as f:
        ds_data = f.read()
    anchors = parse_anchors(bas_path)

    table = {}  # var_name -> set of candidate addrs
    provenance = {}  # var_name -> list of (lineno, text, literal)
    for name, value, lineno, text in anchors:
        if abs(value) < 2:
            # 0 and 1 are extremely common both as constants and as the
            # default/initial value of unrelated variables (which read back
            # byte-identical to the constant via FLD) -- essentially no
            # signal, only noise, so skip them as anchors entirely
            continue
        const_addrs = find_constant_addrs(ds_data, value)
        candidates = set()
        for ca in const_addrs:
            candidates.update(find_fld_fstp_pairs(exe_data, ca))
        if candidates:
            table.setdefault(name, set()).update(candidates)
            provenance.setdefault(name, []).append((lineno, text, value))
    return table, provenance


def main():
    if len(sys.argv) < 4:
        print("usage: build_var_table.py <exe> <LANLOKDS.BIN> <lanlokre.bas> "
              "[--var NAME | --addr 0xADDR]")
        sys.exit(1)
    exe_path, ds_path, bas_path = sys.argv[1], sys.argv[2], sys.argv[3]
    args = sys.argv[4:]

    table, provenance = build_table(exe_path, ds_path, bas_path)

    if "--var" in args:
        name = args[args.index("--var") + 1]
        if not name.endswith("!"):
            name += "!"
        addrs = table.get(name)
        if not addrs:
            print(f"{name}: no anchors found")
            return
        confidence = "HIGH (unique)" if len(addrs) == 1 else f"AMBIGUOUS ({len(addrs)} candidates)"
        print(f"{name}: {[hex(a) for a in sorted(addrs)]}  [{confidence}]")
        for lineno, text, value in provenance[name]:
            print(f"    anchor: line {lineno}: {text!r} (literal={value})")
        return

    if "--addr" in args:
        addr = int(args[args.index("--addr") + 1], 16)
        matches = [name for name, addrs in table.items() if addr in addrs]
        if not matches:
            print(f"0x{addr:04x}: no variable resolved to this address")
        for name in matches:
            confidence = "HIGH (unique)" if len(table[name]) == 1 else f"AMBIGUOUS ({len(table[name])} candidates)"
            print(f"0x{addr:04x}  ->  {name}  [{confidence}]")
        return

    unique = {n: a for n, a in table.items() if len(a) == 1}
    ambiguous = {n: a for n, a in table.items() if len(a) > 1}
    print(f"# {len(table)} variables anchored ({len(unique)} unique, {len(ambiguous)} ambiguous)\n")
    print("## Unique (high confidence)")
    for name in sorted(unique):
        addr = next(iter(unique[name]))
        print(f"0x{addr:04x}  {name}")
    print("\n## Ambiguous (need a second anchor to disambiguate)")
    for name in sorted(ambiguous):
        print(f"{name}: {[hex(a) for a in sorted(ambiguous[name])]}")


if __name__ == "__main__":
    main()
