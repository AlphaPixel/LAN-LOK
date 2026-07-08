// Exports the current program's full disassembly listing as plain text (Ascii exporter),
// for diffing against lanlok.asm to validate recompiled builds.
import ghidra.app.script.GhidraScript;
import ghidra.app.util.exporter.AsciiExporter;
import ghidra.program.model.address.AddressSetView;

import java.io.File;

public class ExportAsciiListing extends GhidraScript {
    @Override
    public void run() throws Exception {
        String outPath = getScriptArgs().length > 0 ? getScriptArgs()[0]
                : currentProgram.getName() + ".asm.txt";
        File outFile = new File(outPath);
        AsciiExporter exporter = new AsciiExporter();
        AddressSetView addrs = currentProgram.getMemory();
        boolean ok = exporter.export(outFile, currentProgram, addrs, monitor);
        println("Export " + (ok ? "succeeded" : "FAILED") + ": " + outFile.getAbsolutePath());
    }
}
