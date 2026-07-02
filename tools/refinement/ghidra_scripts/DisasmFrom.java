import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.*;

public class DisasmFrom extends GhidraScript {
    @Override
    public void run() throws Exception {
        Address start = currentProgram.getAddressFactory().getAddress(getScriptArgs()[0]);
        int count = getScriptArgs().length > 1 ? Integer.parseInt(getScriptArgs()[1]) : 60;
        disassemble(start);
        Listing listing = currentProgram.getListing();
        InstructionIterator it = listing.getInstructions(start, true);
        CodeUnitFormat cuf = CodeUnitFormat.DEFAULT;
        int n = 0;
        while (it.hasNext() && n < count) {
            Instruction insn = it.next();
            StringBuilder ops = new StringBuilder();
            for (int i = 0; i < insn.getNumOperands(); i++) {
                if (i > 0) ops.append(",");
                ops.append(cuf.getOperandRepresentationString(insn, i));
            }
            println(insn.getAddress() + "  " + insn.getMnemonicString() + " " + ops);
            n++;
        }
    }
}
