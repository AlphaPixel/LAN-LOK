import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.symbol.*;
import ghidra.program.model.listing.*;

public class DumpEntryInfo extends GhidraScript {
    @Override
    public void run() throws Exception {
        println("Image base: " + currentProgram.getImageBase());
        println("Min address: " + currentProgram.getMinAddress());
        println("Max address: " + currentProgram.getMaxAddress());

        AddressIterator entries = currentProgram.getSymbolTable().getExternalEntryPointIterator();
        while (entries.hasNext()) {
            Address a = entries.next();
            println("External entry point: " + a);
        }

        // Dump all memory blocks
        for (var block : currentProgram.getMemory().getBlocks()) {
            println("Block: " + block.getName() + " start=" + block.getStart() + " end=" + block.getEnd()
                    + " size=" + block.getSize() + " perms=" + (block.isExecute() ? "X" : "")
                    + (block.isRead() ? "R" : "") + (block.isWrite() ? "W" : ""));
        }

        // dump bytes 0x00-0x3F of each block's start
        for (var block : currentProgram.getMemory().getBlocks()) {
            Address start = block.getStart();
            StringBuilder sb = new StringBuilder();
            try {
                for (int i = 0; i < 0x40 && i < block.getSize(); i++) {
                    sb.append(String.format("%02x ", currentProgram.getMemory().getByte(start.add(i))));
                }
            } catch (Exception e) {
                sb.append("ERR:" + e.getMessage());
            }
            println(block.getName() + " @ " + start + " bytes: " + sb);
        }
    }
}
