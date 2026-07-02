import re, difflib, sys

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
    lens = []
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
            bytehex = m.group(2).strip()
            nbytes = len(bytehex.split())
            operand = m.group(4).strip()
            operand = re.split(r'\s{2,}', operand)[0].strip()
            if mnem == '??':
                continue
            norm = normalize_operand(mnem, operand)
            toks.append(f"{mnem} {norm}")
            addrs.append(addr)
            lens.append(nbytes)
    return toks, addrs, lens

new_listing = sys.argv[1] if len(sys.argv) > 1 else 'lanlokre_blindpatched_listing47.asm'

orig_toks, orig_addrs, orig_lens = parse('lanlok_blindpatched_listing2.asm', end_addr=0xbd2d)
new_toks, new_addrs, new_lens = parse(new_listing)

sm = difflib.SequenceMatcher(None, orig_toks, new_toks, autojunk=False)

blocks = []
running_delta = 0
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal':
        continue
    orig_bytes = sum(orig_lens[i1:i2])
    new_bytes = sum(new_lens[j1:j2])
    delta = new_bytes - orig_bytes
    running_delta += delta
    blocks.append((delta, running_delta, tag, i1, i2, j1, j2))

print(f"Total blocks: {len(blocks)}, final cumulative byte delta: {running_delta}\n")

for delta, cum, tag, i1, i2, j1, j2 in blocks:
    if delta == 0:
        continue  # skip byte-neutral diffs for this report
    orig_addr_start = orig_addrs[i1] if i1 < len(orig_addrs) else None
    orig_addr_end = orig_addrs[i2-1] if i2-1 < len(orig_addrs) else None
    new_addr_start = new_addrs[j1] if j1 < len(new_addrs) else None
    new_addr_end = new_addrs[j2-1] if j2-1 < len(new_addrs) else None
    oa = f"1000:{orig_addr_start:04x}-1000:{orig_addr_end:04x}" if orig_addr_start is not None else "<none>"
    na = f"1000:{new_addr_start:04x}-1000:{new_addr_end:04x}" if new_addr_start is not None else "<none>"
    print(f"[{tag:7s}] byte_delta={delta:+4d}  cumulative={cum:+5d}  orig {oa}  new {na}")
    o_snip = orig_toks[i1:min(i1+8,i2)]
    n_snip = new_toks[j1:min(j1+8,j2)]
    print(f"    orig: {o_snip}")
    print(f"    new : {n_snip}")
