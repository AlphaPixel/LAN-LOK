#!/usr/bin/env python3
import re
import subprocess

out = subprocess.run(['python', 'sim_addresses.py', 'lanlokre.bas'], capture_output=True, text=True).stdout
predicted = {}
for line in out.splitlines():
    parts = line.split()
    name = parts[0]
    addr = int(parts[1].split('=')[1], 16)
    predicted[name] = addr

glossary_re = re.compile(r"^'\s+([A-Za-z_][A-Za-z0-9_]*[!$#]?)\s*=([FS])([0-9a-f]+)([!$#]?)\s")
targets = {}
with open('lanlokre-annotated.bas', errors='ignore') as f:
    for line in f:
        m = glossary_re.match(line)
        if m:
            name, kind, hexaddr, sigil = m.groups()
            targets[name] = int(hexaddr, 16)

rows = []
for name, target in targets.items():
    if name in predicted:
        rows.append((target, name, predicted[name], predicted[name] - target))
rows.sort()
for target, name, pred, diff in rows:
    flag = '' if diff == 0 else f'  <-- {diff:+d}'
    print(f'{name:15s} target=0x{target:05x} predicted=0x{pred:05x}{flag}')

missing = sorted(set(targets) - set(predicted))
print("missing:", missing)
