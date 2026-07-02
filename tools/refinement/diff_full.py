import re, difflib

hexnum_re = re.compile(r'0x[0-9a-f]+', re.I)
labelref_re = re.compile(r'\b(?:SUB|FUN|LAB)_[0-9a-fA-F]{4}_[0-9a-fA-F]+(?:\+\d+)?\b')

def normalize_operand(mnem, operand):
    if mnem in ('JMP','JA','JB','JC','JNC','JZ','JNZ','JBE','JNBE','JAE','JNAE','JG','JL','JGE','JLE','JS','JNS','JO','JNO','JP','JNP','JCXZ','LOOP','LOOPZ','LOOPNZ','CALL','CALLF'):
        return '<TARGET>'
    operand = labelref_re.sub('<ADDR>', operand)
    operand = hexnum_re.sub('<IMM>', operand)
    return operand

def parse(path, end_addr=None):
    toks = []
    addrs = []
    line_re = re.compile(r'^1000:([0-9a-f]{4})\s+((?:[0-9a-f]{2} ?)+)\s+(\S+)\s*(.*)$')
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
            operand = m.group(4).strip()
            operand = re.split(r'\s{2,}', operand)[0].strip()
            if mnem == '??':
                continue
            norm = normalize_operand(mnem, operand)
            toks.append(f"{mnem} {norm}")
            addrs.append(addr)
    return toks, addrs

import sys
new_listing = sys.argv[1] if len(sys.argv) > 1 else 'lanlokre_blindpatched_listing47.asm'

orig_toks, orig_addrs = parse('lanlok_blindpatched_listing2.asm', end_addr=0xbd2d)
new_toks, new_addrs = parse(new_listing)

sm = difflib.SequenceMatcher(None, orig_toks, new_toks, autojunk=False)
ratio = sm.ratio()
print(f"Match ratio: {ratio:.4f}")
print(f"orig tokens: {len(orig_toks)}, new tokens: {len(new_toks)}")

blocks = []
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal':
        continue
    size = max(i2-i1, j2-j1)
    blocks.append((size, tag, i1, i2, j1, j2))

print(f"\nTotal diff blocks (ANY size, no filter): {len(blocks)}\n")

# sort by orig address for sequential triage
def orig_addr_of(b):
    _, _, i1, i2, j1, j2 = b
    return orig_addrs[i1] if i1 < len(orig_addrs) else (orig_addrs[i1-1]+1 if i1 > 0 else 0)

blocks.sort(key=orig_addr_of)

for size, tag, i1, i2, j1, j2 in blocks:
    orig_addr_start = orig_addrs[i1] if i1 < len(orig_addrs) else None
    orig_addr_end = orig_addrs[i2-1] if i2-1 < len(orig_addrs) else None
    new_addr_start = new_addrs[j1] if j1 < len(new_addrs) else None
    new_addr_end = new_addrs[j2-1] if j2-1 < len(new_addrs) else None
    oa = f"1000:{orig_addr_start:04x}-1000:{orig_addr_end:04x}" if orig_addr_start is not None else "<none>"
    na = f"1000:{new_addr_start:04x}-1000:{new_addr_end:04x}" if new_addr_start is not None else "<none>"
    print(f"[{tag:7s}] size={size:3d}  orig {oa}  new {na}")
    o_snip = orig_toks[i1:min(i1+8,i2)]
    n_snip = new_toks[j1:min(j1+8,j2)]
    print(f"    orig: {o_snip}")
    print(f"    new : {n_snip}")
