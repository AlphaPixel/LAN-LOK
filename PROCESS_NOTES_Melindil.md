1. Initial look
  Identified as BASIC dialect from error messages
  Frequent software INT instructions with non-instruction parameter bytes following - sign of a runtime (in this case, floating point emulation)

2. Used QB3 disassembly/runtime ID tool from prior project - it wasn't able to read it. Used embedded runtime via standard CALLF - newer than prior projects. Probably QB4.0/4.5 based on date of release.

3. Ralf's interrupt list - identified INT 34 - INT 3D as FPU emulation. Researched - found that each INT corresponds to a specific x87 starting opcode, and parameters are the remainder of the x87 instruction - can just substitute a FWAIT + the right opcode each time.

4. DosBox dump - good for two reasons: 1. Can use DosBox debugger to identify code segments (separate runtime from compiled BASIC code). 2. Get a full copy of data segment, as it's easier to look through as compared to trying to map what's in the executable to where DS will end up.

5. First decompilation - single step through. Identify runtime functions by seeing parameters (string? Probably a PRINT.), or by checking the function behavior (INT 10 blanking the screen? CLS.). Later went to BCOM40.LIB to find the specific function signature.

6. Long slog to decompile the full thing line at a time? Not really. As you see and learn patterns, it goes faster.

7. 25% done - introduce Claude. We have most important runtime functions identified, and example code for it to reference - it's able to do the rest of the work itself, with only info about later discovered runtime functions.

8. Eventually fully done. Test - buggy. Display artifacts, some just annoying, one fairly game breaking (escaped PAINT). LAN-LOK is small enough - decide to work towards a byte-perfect recompile

9. Difficulties:
  Code addresses (ours and runtime) won't line up perfectly until we're almost done. Basically have to ignore them.
  Same with data addresses - typical BASIC code treats everything as global. Until accesses are all in right order, and all definitions checked, these won't line up either.

10. As before, did the first part manually to prove the concept works. Then set up Claude to run. Gave it everything: original executable with disassembly, first-pass reverse engineered BASIC source, memory dump, plus a working DosBox setup with an autoexec to run the QuickBasic compiler, and also a Ghidra 12.0 setup.

11. Claude set up its own iterative process:
  Start DosBox to build the source into an executable
  Run a Python script to convert all found FPU emulation INT calls to the corresponding x87 instructions
  Run Ghidra to produce a full disassembly.
  Pass the disassembly through another Python script to anonymize addresses for instructions
  Feed the result to a diff engine to find strings of instructions that don't match up.
  Finally, examine some difference from the list, apply a code change to try to resolve it, then re-run everything from the beginning.

12. Took just under a day to get to the point where the instruction "shape" was a near-complete match. At this point, it's finally possible for addresses to start lining up. Next step was to move DIM commands and other references around to get variable addresses to line up. This already found a couple bugs, including a missing LINE call that led to the PAINT leak.

13. After that finished, there were still a lot of differences. The runtime wouldn't line up properly. Claude considered declaring that out of scope, but I pointed out we could still have bugs without it - what if we're calling the wrong BASIC command? Asked Claude why the runtime wasn't lining up - after one false start, it finally offered that maybe the runtime library itself was wrong.

14. Switched to QB 4.0 instead of 4.5. After that, *everything* lined up. There were just a few remaining single-byte errors - mistakes on LOCATE parameters, a couple of inverted conditionals, and a mispositioned label. After fixing these, everything was byte exact.

Lessons learned:
1. Not always about "AI is faster or better". Some sections need multiple passes to get right. But it wins on persistence and asynchronicity - can have it always running in the background during the day, and just feed an occasional prompt to keep it moving- or tell it to move to another task if it gets stuck, until I can come back to check the case it's stuck on.

2. Does much better with a case where "correct" can be tested and validated. It struggled a bit with the initial decompilation pass, as it doesn't have a (realistic) way to know it hasn't introduced a bug. Working toward exactness on instruction shape, variable addresses, and finally all bytes allows it to self-correct repeatedly until it is finished, and it can confirm it is always making progress (or back out right away if it made things worse).


