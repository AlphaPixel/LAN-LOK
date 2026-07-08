# LAN-LOK Reverse Engineering — Tools & Scripts Historical Record

This document catalogs every tool/script created over the course of reconstructing
`lanlok.bas` to a byte-exact recompile of the original `LANLOK.EXE`. It's organized
by role in the overall pipeline. See `lanlok.bas` for the final reconstructed source
and the project's `MEMORY.md`-linked notes for the detailed narrative of how each bug
was found and fixed; this file is just the tool inventory.

## The end-to-end pipeline

1. Edit `lanlok.bas`.
2. Compile + link under DOSBox with the QuickBASIC 4.0 toolchain (`dosbox.conf`'s
   `[autoexec]`, driving `qb40\bc.exe` and `qb40\link.exe` against `link.txt`) →
   produces `LANLOKRE.EXE`.
3. Patch the FP-emulation `INT` opcodes so Ghidra can disassemble cleanly
   (`patch_fp_emulation.py`) → `LANLOKRE_QB40_PATCHED.EXE`.
4. Run Ghidra headless (`analyzeHeadless.bat`) with `ForceEntryAndPatchFp.java` (forces
   the real entry point, verifies the FP patch, force-disassembles gaps) followed by
   `ExportListingText.java` (dumps a diffable text listing) → `lanlokre_qb40_listing.asm`.
5. Diff that listing against the original's listing (`lanlok_blindpatched_listing2.asm`)
   using `diff_listings2.py` / `diff_bytelen.py` for an instruction-shape comparison,
   **and separately** do a raw byte-for-byte comparison of the two `.EXE` files directly
   (ad hoc Python, see "Raw byte diffing" below) — the instruction-shape diff alone is
   *not* sufficient, since it normalizes away CALL/JMP targets and can hide "called the
   wrong function" bugs.
6. Investigate any flagged difference by cross-referencing addresses against
   `LANLOKDS.BIN` (string/float constant lookup) and the annotated source, then fix
   `lanlok.bas` and repeat from step 2.

## Python scripts

### Build & patch pipeline
- **`patch_fp_emulation.py`** — `python patch_fp_emulation.py <input.exe> <output.exe>`.
  Blind linear scan over the `CODE_0` segment's file-offset range, rewriting QuickBASIC's
  software floating-point emulation opcodes (`INT 34h`-`3Bh` → `WAIT+ESC`, `INT 3Dh` →
  `NOP+WAIT`) in place so Ghidra's x86 disassembler can walk FP instructions correctly.
  This is a **patched-copy-only** transform for disassembly purposes — it is never applied
  to the "real" EXE used for the final byte-for-byte comparison against the original.
- **`apply_fp_patch.py`** — earlier variant that applies a patch list (CSV of
  `SEGMENT:OFFSET` addresses from `ForceEntryAndPatchFp.java`'s in-Ghidra verification
  pass) to an on-disk EXE copy, mapping Ghidra segment addresses to file offsets across
  two contiguous code blocks (`CODE_0`/`CODE_1`). Superseded by `patch_fp_emulation.py`'s
  simpler direct-scan approach for routine use, kept for reference/cross-verification.

### Diffing / comparison
- **`diff_listings2.py`** — the main instruction-shape diff. Parses Ghidra listing text
  lines, normalizes operands (strips all `CALL`/`CALLF`/jump targets to `<TARGET>`,
  immediates/addresses to `<IMM>`/`<ADDR>`), then runs `difflib.SequenceMatcher` over the
  two token streams and reports diff blocks sized above a threshold, with the corresponding
  original/new address ranges. **Known blind spot:** because it strips call/jump targets
  entirely, it cannot detect "jumped/called to the wrong (but structurally similar) place"
  bugs — always follow up a clean instruction-shape diff with a raw byte-level `.EXE`
  comparison (see below) before declaring byte-exactness.
- **`diff_full.py`** / **`diff_bytelen.py`** — earlier/alternate versions of the same
  normalize-and-diff approach; `diff_bytelen.py` also tracks instruction byte lengths.
  Superseded by `diff_listings2.py` for routine use but the normalization logic is shared.
- **`verify_raw_bytes.py`** — a stricter checker: walks the *aligned* (`equal`-tagged)
  instruction pairs from the same `SequenceMatcher` alignment, then compares the actual
  raw instruction bytes (not just normalized shape) between original and current build,
  allowing only CALL/CALLF/jump target-address bytes to legitimately differ (since those
  point into the runtime library, whose absolute addresses can shift). Used to confirm a
  "0 diff blocks" instruction-shape result is a genuine byte match and not two different
  instructions that happen to normalize to the same token.
- **Raw byte diffing (no dedicated script — ad hoc, but load-bearing)**: a direct
  `open(...).read()` byte-for-byte comparison of `LANLOK.EXE` vs `LANLOKRE.EXE`, bucketing
  differences into contiguous clusters and mapping file offsets to `CS:xxxx` addresses via
  `cs_offset = file_offset - 512` (MZ header size, confirmed identical between builds).
  This is what caught the "wrong PRINT runtime entry point" and "backward JMP target off by
  17 bytes" bugs that the instruction-shape diff missed entirely — worth formalizing into a
  standalone script if this project resumes.

### Address / variable identification
- **`sim_addresses.py`** — simulates BC.EXE's DGROUP scalar/array allocation order
  (strict textual first-use order in `lanlok.bas`) to *predict* each BASIC variable's
  compiled memory address, for comparison against ground truth. Later found to be
  unreliable on its own (allocation order has edge cases the model didn't capture) —
  superseded by `verify_scalar_addresses.py`'s approach of reading real addresses
  directly out of the aligned disassembly instead of predicting them.
- **`verify_scalar_addresses.py`** — ground-truth address verifier: walks the same
  aligned-instruction-pair technique as `verify_raw_bytes.py`/`diff_bytelen.py` and
  extracts a direct address-to-address mapping from every matched instruction pair that
  references a data memory operand, then checks each glossary-listed variable's address
  in the current build against the original — no prediction/simulation involved, so it
  can't be wrong the way `sim_addresses.py` could.
- **`build_var_table.py`** — maps BASIC variable names to compiled addresses using
  literal-constant assignments (`var! = <literal>`) as anchors: finds the literal's
  constant address in `LANLOKDS.BIN`, then searches the compiled EXE for the
  `FLD [literal_addr] ... FSTP [var_addr]` shape to read off the variable's address in a
  specific build.
- **`compare_glossary.py`** — cross-checks `sim_addresses.py`'s predictions against the
  ground-truth addresses recorded in `lanlokre-annotated.bas`'s inline glossary comments
  (the `' name=Faddr!` annotations from the earlier independent RE effort).

### Data extraction
- **`extract_strings.py`** — parses `LANLOKDS.BIN` (the game's separate far-string data
  segment) for QuickBASIC string descriptors, using the confirmed layout
  `[length:u16][self_offset:u16][text]` where `self_offset` always equals `addr+4` — a
  reliable, essentially false-positive-free validity check. Supports `--lookup 0xADDR` to
  decode a single string, or a full dump.
- **`extract_float.py`** — reads a raw 32-bit IEEE-754 float constant directly out of
  `LANLOKDS.BIN` at a given address (float constants have no self-describing header
  unlike strings — the address is just the start of 4 raw little-endian bytes).
- **`check_gaps.py`** — small utility to check for undefined/gap regions in a Ghidra
  listing (used while iterating on the gap-filling fix in `ForceEntryAndPatchFp.java`).

## Ghidra headless scripts (`ghidra_scripts/`)

- **`ForceEntryAndPatchFp.java`** — the workhorse post-analysis script, run via
  `analyzeHeadless.bat ... -postScript ForceEntryAndPatchFp.java <verify.csv>`.
  Three jobs in one pass:
  1. Forces a function named `ENTRY` at `CODE_0`'s `+0x30` offset before `analyzeAll()`
     runs (the true entry point; the first 48 bytes are QB compiler metadata Ghidra
     otherwise gets confused by).
  2. Verifies the FP-emulation `INT` patch is complete (in-memory check, reports a count
     of any remaining unpatched instructions to the given CSV — should always be 0 when
     run against an already-`patch_fp_emulation.py`-patched EXE).
  3. Force-disassembles any gaps in `CODE_0` left by Ghidra's "Non-Returning Functions"
     analyzer incorrectly halting linear disassembly after certain `CALLF` targets
     (progressively widens the clear-range 1→16 bytes before falling back to a 1-byte
     skip, to avoid corrupting multi-byte instructions that conflicted with stale code
     units from the wrong initial analysis).
- **`ExportListingText.java`** — the disassembly-listing exporter actually used for
  diffing. Walks `Listing.getCodeUnits()` plus the function manager/symbol
  table/reference manager and writes function banners, XREF-annotated labels, and
  per-instruction address/bytes/mnemonic/operand lines — structured to be
  line-diffable against the original. Wraps byte/mnemonic/operand reads in try/catch
  since some memory regions throw on read (uninitialized blocks).
- **`ExportAsciiListing.java`** — earlier attempt using Ghidra's built-in `AsciiExporter`;
  despite the name this produces a raw hexdump, not a real disassembly listing — a dead
  end, kept only as a documented "don't use this" reference.
- **`DumpEntryInfo.java`** — diagnostic: dumps the program's image base, min/max address,
  external entry points, and memory block list. Used while tracing the entry-point/header
  offset issue; not needed for routine use.
- **`DisasmFrom.java`** — diagnostic: force-disassembles and prints N instructions
  starting from an arbitrary address, for manually inspecting a specific spot without a
  full re-export.
- **`DumpRelocs.java`** — diagnostic: dumps Ghidra's parsed relocation table. Came back
  empty for this MZ executable (its own relocation table is unused, `crlc=0`), which
  helped rule out relocation-related explanations for early confusion.

## Notes for future use

- Always regenerate listings through the full pipeline (steps 2-4 above) after any
  `lanlok.bas` change before trusting a diff — stale listings were a repeated source of
  false leads early in the project.
- Treat the instruction-shape diff (`diff_listings2.py`) as necessary but not sufficient.
  A clean raw byte-for-byte `.EXE` comparison is the only real proof of byte-exactness.
- `LANLOKDS.BIN` and the two extraction scripts (`extract_strings.py`, `extract_float.py`)
  are the fastest way to identify what an unlabeled address actually is — always prefer
  them over guessing from code shape alone.
