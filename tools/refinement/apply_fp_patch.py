#!/usr/bin/env python3
"""Apply the FP-emulation INT->FWAIT/ESC patch list (from ForceEntryAndPatchFp.java) to a
real copy of an EXE file on disk.

Address format in the CSV is Ghidra's "SEGMENT:OFFSET" (hex, e.g. "1000:0037"). CODE_0 and
CODE_1 map 1:1 onto file offsets via file_offset = HEADER_SIZE + segment_relative_offset,
where segment_relative_offset = (address_offset - block_start_offset) + block_file_base.
This holds because both blocks are stored contiguously in the file immediately after the
512-byte MZ header with no gaps (confirmed: 512 + CODE_0 size + CODE_1 size == file size).
"""
import sys
import csv

HEADER_SIZE = 512


def main():
    if len(sys.argv) != 4:
        print("usage: apply_fp_patch.py <input.exe> <patch_list.csv> <output.exe>")
        sys.exit(1)

    in_path, csv_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]

    with open(in_path, "rb") as f:
        data = bytearray(f.read())

    # CODE_0 starts at file offset HEADER_SIZE (segment 0x1000, offset 0x0000).
    # CODE_1 starts immediately after CODE_0 in the file (segment 0x2938, offset 0x0000).
    code0_seg = 0x1000
    code1_seg = 0x2938
    code0_file_base = HEADER_SIZE
    code0_size = code1_file_base_minus_header = None

    applied = 0
    skipped = 0
    with open(csv_path, newline="") as cf:
        reader = csv.DictReader(cf)
        rows = list(reader)

    # Determine CODE_0 size from the highest CODE_0 offset isn't reliable; instead compute
    # CODE_1's file base directly from the known file layout established during analysis:
    # file size = 512 (header) + CODE_0 size + CODE_1 size, with CODE_0 size read from the
    # Ghidra memory block report (103296 bytes / 0x19380) captured during tracing.
    code0_size = 0x19380
    code1_file_base = HEADER_SIZE + code0_size

    for row in rows:
        addr = row["address"].strip()
        seg_str, off_str = addr.split(":")
        seg = int(seg_str, 16)
        off = int(off_str, 16)

        if seg == code0_seg:
            file_off = code0_file_base + off
        elif seg == code1_seg:
            file_off = code1_file_base + off
        else:
            print(f"WARNING: unexpected segment {seg_str} at {addr}, skipping")
            skipped += 1
            continue

        old_bytes = bytes.fromhex(row["old_bytes"])
        new_bytes = bytes.fromhex(row["new_bytes"])

        actual = bytes(data[file_off:file_off + len(old_bytes)])
        if actual != old_bytes:
            print(f"WARNING: byte mismatch at {addr} (file offset {hex(file_off)}): "
                  f"expected {old_bytes.hex()}, found {actual.hex()} -- skipping")
            skipped += 1
            continue

        data[file_off:file_off + len(new_bytes)] = new_bytes
        applied += 1

    with open(out_path, "wb") as f:
        f.write(data)

    print(f"Applied {applied} patches, skipped {skipped}. Wrote {out_path}")


if __name__ == "__main__":
    main()
