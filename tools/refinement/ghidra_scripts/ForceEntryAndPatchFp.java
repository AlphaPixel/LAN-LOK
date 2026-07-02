// Step 1: force-create the ENTRY function at CODE_0+0x30 (real program start; the preceding
// 0x30 bytes are QB compiler metadata that Ghidra cannot reach via static entry-point tracing
// -- see project memory project_code_segment_header_offset.md).
//
// Step 2: find every QuickBasic 8087-emulation INT (34h-3Bh, 3Dh) instruction reachable in the
// disassembly, patch it in-memory to the real FWAIT+ESC encoding so Ghidra's own x86 decoder
// can correctly compute instruction lengths from then on, and re-disassemble forward to recover
// alignment -- see project memory project_fp_emulation_int_patch.md. Patches are also written to
// a CSV (address,oldHex,newHex) so a separate tool can apply them to the real EXE file on disk.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.*;
import ghidra.program.model.mem.Memory;
import ghidra.program.model.mem.MemoryBlock;
import ghidra.program.model.scalar.Scalar;

import java.io.PrintWriter;
import java.io.File;

public class ForceEntryAndPatchFp extends GhidraScript {
    @Override
    public void run() throws Exception {
        Memory memory = currentProgram.getMemory();
        Listing listing = currentProgram.getListing();

        MemoryBlock code0 = memory.getBlock("CODE_0");
        if (code0 == null) {
            println("ERROR: no CODE_0 block found");
            return;
        }
        Address entryAddr = code0.getStart().add(0x30);

        println("Forcing ENTRY function at " + entryAddr);
        clearListing(entryAddr, code0.getEnd());
        disassemble(entryAddr);
        Function f = createFunction(entryAddr, "ENTRY");
        if (f == null) {
            println("WARNING: createFunction failed at " + entryAddr + " (may already exist)");
        }

        println("Running auto-analysis for maximum initial coverage...");
        analyzeAll(currentProgram);

        String csvPath = getScriptArgs().length > 0 ? getScriptArgs()[0]
                : "fp_patch_list.csv";
        PrintWriter csv = new PrintWriter(new File(csvPath), "UTF-8");
        csv.println("address,old_bytes,new_bytes");

        int patched = 0;
        int maxIterations = 20000;

        for (MemoryBlock block : new MemoryBlock[] { memory.getBlock("CODE_0"), memory.getBlock("CODE_1") }) {
            if (block == null) continue;
            Address searchFrom = block.getStart();
            if (block.getName().equals("CODE_0")) searchFrom = entryAddr;
            Address blockEnd = block.getEnd();

            for (int iter = 0; iter < maxIterations; iter++) {
                if (monitor.isCancelled()) break;
                Instruction target = findNextFpInt(listing, searchFrom, blockEnd);
                if (target == null) break;

                Address a = target.getAddress();
                byte b1 = memory.getByte(a);
                byte b2 = memory.getByte(a.add(1));
                int opByte = b2 & 0xFF;
                byte newB1, newB2;
                newB1 = (byte) 0x90; // NOP
                if (opByte == 0x3D) {
                    newB2 = (byte) 0x9B; // FWAIT
                } else {
                    newB2 = (byte) (0xD8 + (opByte - 0x34)); // ESC opcode D8..DF
                }

                csv.printf("%s,%02X%02X,%02X%02X%n", a, b1 & 0xFF, b2 & 0xFF, newB1 & 0xFF, newB2 & 0xFF);

                clearListing(a, blockEnd);
                memory.setByte(a, newB1);
                memory.setByte(a.add(1), newB2);
                disassemble(a);

                patched++;
                searchFrom = a;

                if (patched % 100 == 0) {
                    println("...patched " + patched + " so far, currently at " + a);
                }
            }
        }

        csv.close();
        println("DONE. Total FP-emulation INT instructions patched: " + patched);
        println("Patch list written to: " + new File(csvPath).getAbsolutePath());

        // Ghidra's auto-analysis (Non-Returning Functions, etc.) sometimes stops linear
        // disassembly after a CALLF it (wrongly) infers never returns, leaving real code as
        // undefined "??" bytes downstream. Walk CODE_0 linearly and force-disassemble any gap.
        println("Force-disassembling any undefined gaps in CODE_0...");
        Address gapAddr = entryAddr;
        int gapsFixed = 0;
        while (gapAddr != null && gapAddr.compareTo(code0.getEnd()) <= 0) {
            CodeUnit cu = listing.getCodeUnitAt(gapAddr);
            if (!(cu instanceof Instruction)) {
                // A multi-byte instruction here can fail to materialize if bytes just past
                // gapAddr are still claimed by a stale (wrong) code unit from earlier analysis --
                // clearListing(gapAddr, gapAddr) alone doesn't free those. Widen the clear range
                // progressively (max real-mode x86 instruction length is 15 bytes) until
                // disassembly succeeds, instead of silently falling back to a single-byte skip.
                boolean ok = false;
                for (int clearLen = 1; clearLen <= 16 && !ok; clearLen++) {
                    clearListing(gapAddr, gapAddr.add(clearLen - 1));
                    disassemble(gapAddr);
                    cu = listing.getCodeUnitAt(gapAddr);
                    ok = cu instanceof Instruction;
                }
                if (!ok) {
                    // genuinely undecodable here (e.g. mid-instruction byte) -- skip one byte
                    gapAddr = gapAddr.add(1);
                    continue;
                }
                gapsFixed++;
            }
            gapAddr = cu.getAddress().add(cu.getLength());
        }
        println("Force-disassembled " + gapsFixed + " gap(s) in CODE_0");
    }

    private Instruction findNextFpInt(Listing listing, Address from, Address end) {
        InstructionIterator it = listing.getInstructions(from, true);
        while (it.hasNext()) {
            if (monitor.isCancelled()) return null;
            Instruction insn = it.next();
            if (insn.getAddress().compareTo(end) > 0) return null;
            if (!insn.getMnemonicString().equals("INT")) continue;
            Object[] opObjs = insn.getOpObjects(0);
            if (opObjs.length != 1 || !(opObjs[0] instanceof Scalar)) continue;
            long opVal = ((Scalar) opObjs[0]).getUnsignedValue();
            if ((opVal >= 0x34 && opVal <= 0x3B) || opVal == 0x3D) {
                return insn;
            }
        }
        return null;
    }
}
