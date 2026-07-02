// Exports the current program's listing (functions, labels, instructions, data) as a plain
// text disassembly similar in spirit to lanlok.asm, for diffing recompiled builds.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.*;
import ghidra.program.model.symbol.*;

import java.io.PrintWriter;
import java.io.File;
import java.util.Iterator;

public class ExportListingText extends GhidraScript {
    @Override
    public void run() throws Exception {
        String outPath = getScriptArgs().length > 0 ? getScriptArgs()[0]
                : currentProgram.getName() + ".listing.txt";
        File outFile = new File(outPath);

        Listing listing = currentProgram.getListing();
        SymbolTable symTab = currentProgram.getSymbolTable();
        ReferenceManager refMgr = currentProgram.getReferenceManager();
        CodeUnitFormat cuf = CodeUnitFormat.DEFAULT;

        try (PrintWriter w = new PrintWriter(outFile, "UTF-8")) {
            Iterator<CodeUnit> it = listing.getCodeUnits(true);
            while (it.hasNext()) {
                if (monitor.isCancelled()) break;
                CodeUnit cu = it.next();
                Address addr = cu.getAddress();

                Function func = currentProgram.getFunctionManager().getFunctionAt(addr);
                if (func != null) {
                    w.println();
                    w.println("**************************************************************");
                    w.println("*                          FUNCTION                          *");
                    w.println("**************************************************************");
                    w.println(func.getPrototypeString(false, false));
                    w.println(func.getName() + "  " + addr);
                }

                Symbol[] symbols = symTab.getSymbols(addr);
                for (Symbol s : symbols) {
                    if (s.getSymbolType() == SymbolType.LABEL) {
                        StringBuilder xref = new StringBuilder();
                        java.util.List<Reference> refs = new java.util.ArrayList<>();
                        ReferenceIterator refIt = refMgr.getReferencesTo(addr);
                        while (refIt.hasNext()) refs.add(refIt.next());
                        if (!refs.isEmpty()) {
                            xref.append("  XREF[").append(refs.size()).append("]:");
                            for (Reference r : refs) {
                                xref.append(" ").append(r.getFromAddress())
                                    .append("(").append(r.getReferenceType().isCall() ? "c" : r.getReferenceType().isJump() ? "j" : "r")
                                    .append(")");
                            }
                        }
                        w.println(s.getName() + xref);
                    }
                }

                StringBuilder hex = new StringBuilder();
                try {
                    byte[] bytes = cu.getBytes();
                    for (byte b : bytes) hex.append(String.format("%02x ", b));
                } catch (Exception e) {
                    hex.append("??");
                }

                String mnem;
                StringBuilder ops = new StringBuilder();
                try {
                    mnem = cuf.getMnemonicRepresentation(cu);
                    for (int i = 0; i < cu.getNumOperands(); i++) {
                        if (i > 0) ops.append(",");
                        ops.append(cuf.getOperandRepresentationString(cu, i));
                    }
                } catch (Exception e) {
                    mnem = "??";
                }

                String comment = cu.getComment(CommentType.EOL);
                w.printf("%-12s %-24s %-10s %-30s %s%n",
                        addr.toString(), hex.toString(), mnem, ops.toString(),
                        comment == null ? "" : comment);
            }
        }
        println("Export complete: " + outFile.getAbsolutePath());
    }
}
