#!/usr/bin/env python3
"""Compare sim_addresses.py's predicted addresses (our current source, in
first-use textual order) against the ground-truth original addresses
recorded in lanlokre-annotated.bas's glossary (drawX!=Fa22e! etc.)."""
import re
import subprocess

glossary_re = re.compile(r"^'\s+([A-Za-z_][A-Za-z0-9_]*[!$#]?)\s*=([FS])([0-9a-f]+)([!$#]?)\s")

targets = {}
with open('lanlokre-annotated.bas', errors='ignore') as f:
    for line in f:
        m = glossary_re.match(line)
        if m:
            name, kind, hexaddr, sigil = m.groups()
            targets[name] = int(hexaddr, 16)

out = subprocess.run(['python', 'sim_addresses.py', 'lanlokre.bas'], capture_output=True, text=True).stdout
predicted = {}
for line in out.splitlines():
    parts = line.split()
    name = parts[0]
    addr = int(parts[1].split('=')[1], 16)
    predicted[name] = addr

print(f"{'name':15s} {'predicted':>10s} {'target':>10s} {'diff':>10s}")
matched = 0
mismatched = 0
missing = []
for name, target in targets.items():
    if name in predicted:
        p = predicted[name]
        diff = p - target
        flag = "" if diff == 0 else "  <-- MISMATCH"
        print(f"{name:15s} 0x{p:08x} 0x{target:08x} {diff:+10d}{flag}")
        if diff == 0:
            matched += 1
        else:
            mismatched += 1
    else:
        missing.append(name)

print(f"\nmatched={matched} mismatched={mismatched} missing_from_our_source={len(missing)}")
if missing:
    print("missing:", missing)
