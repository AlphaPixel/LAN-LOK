import ghidra.app.script.GhidraScript;
import ghidra.program.model.reloc.Relocation;
import ghidra.program.model.reloc.RelocationTable;
import java.util.Iterator;

public class DumpRelocs extends GhidraScript {
    @Override
    public void run() throws Exception {
        RelocationTable rt = currentProgram.getRelocationTable();
        Iterator<Relocation> it = rt.getRelocations();
        int n = 0;
        while (it.hasNext() && n < 400) {
            Relocation r = it.next();
            println(r.getAddress() + "  type=" + r.getType() + "  values=" + java.util.Arrays.toString(r.getValues()));
            n++;
        }
        println("Total printed: " + n);
    }
}
