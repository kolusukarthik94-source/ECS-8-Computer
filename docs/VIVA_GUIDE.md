
 we built a project that maps to every topic in our ECS syllabus. From Boolean algebra to virtual machines ,we implemented each layer myself. The ALU is built from XOR/AND/OR gates. The control unit decodes opcodes into control signals. There's a Von Neumann memory, an assembler that resolves labels with PC-relative offsets, and a stack-based VM. Let me show you the live datapath running.we designed the instruction set, implemented a single-cycle datapath with live visualization, wrote a two-pass assembler, created a stack-based VM translator, and integrated the entire pipeline. The whole thing runs end-to-end.


Part 1: The Headline :

"we designed and implemented a complete 8-bit educational computer system — every abstraction layer from Boolean gates up to a stack-based virtual machine."

 Part 2: The Architecture Map :
 5 layers:


High-level (VM)  →  vm_translator.py  →  Assembly  →  assembler.py  →  Machine Code  →  cpu_simulator.py  →  CPU Cycles


"It's the same hierarchy as a real computer, just implemented in Python instead of silicon."



Part 3: The Syllabus Mapping:

*"This project touches every topic in our syllabus:"*

| Topic | Where it lives |
|---|---|
| Boolean Algebra / NAND | ALU implementation, DAY1_GATES.md |
| Combinational/Sequential Logic | MUX, ALU, PC, register file |
| Von Neumann Architecture | Single 256-byte unified memory |
| Machine Language / ISA | docs/ISA.md (12 instructions) |
| Assembler | src/assembler.py (two-pass) |
| VM / Code Generation | src/vm_translator.py |

Part 4: The Live Demo :


python3 src/cpu_simulator.py programs/fib.hex 0.4


Narrate as it runs:

> "Here, PC=0x00 fetches the first instruction. Opcode `0001` is LDI. Control unit sets RegWrite=1, ALUSrc=1. ALU computes R0 + 0 = 0. R1 gets 0 on the clock edge. PC advances to 0x02."
>
> "Next instruction — SW stores R1 to memory[64] — you can see the MEM WRITE line: address 0x40, value 0."
>
> "The Fibonacci sequence builds up: 0, 1, 1, 2, 3, 5 — all stored at memory addresses 0x40 through 0x45."
>
> "This entire trace is the datapath running live — exactly what a logic analyzer would show on real hardware."

Part 5: Show the Full Stack :


python3 run_full_stack.py programs/add_demo.vm --summary


"Here is the complete pipeline in one command: VM source → VM translator → assembly → assembler → machine code → execution. R1 = 10, which is 7 + 3."*



 Part 6: 

"Every layer was implemented from scratch. The simulator trace is proof that it actually works. The ALU has 13 unit tests passing. The Fibonacci output is verified. The full pipeline runs end-to-end."*




> "I built a complete 8-bit educational computer with five working components:
> 1. A custom ISA with 12 instructions
> 2. A single-cycle CPU simulator that prints the datapath every cycle
> 3. A two-pass assembler with label resolution
> 4. A stack-based VM translator
> 5. End-to-end pipeline integration
>
> The simulator is the proof — I can step through any instruction and show you exactly what the ALU, registers, and memory are doing. The Fibonacci program and prime checker both run correctly end-to-end."

 "What is CPI and how do you calculate it?"

> "CPI is Cycles Per Instruction. In my single-cycle design, every instruction completes in exactly one clock cycle, so CPI = 1. You can verify this by running any program and counting cycles — the cycle count equals the instruction count. A multi-cycle design would have CPI > 1 because instructions like multiplication or memory loads take multiple cycles."

###"Explain the single-cycle datapath."

> "Each instruction goes through 5 stages in one cycle: Fetch reads the instruction from memory at the PC. Decode extracts the opcode and generates control signals via the control unit. Execute runs the ALU. Memory accesses RAM if it's a load or store. Writeback latches the result into the destination register if RegWrite is high. Then PC updates — either PC+2, branch target, or jump target."

Then point to a line in your live trace:


###"How does your assembler work?"

> "It's a two-pass assembler. Pass 1 walks the file and builds a symbol table — every label gets mapped to its byte address. Pass 2 walks again and encodes each instruction. For branches, I compute PC-relative offset using the formula `offset = target_address - (branch_address + 2)`. The `+2` accounts for the PC having already advanced past the branch instruction. The offset is sign-extended so both forward and backward branches work."

###"Why Von Neumann and not Harvard?"

> "Von Neumann uses one memory for both instructions and data — simpler to implement and demonstrates the unified memory model. Harvard would use separate instruction and data memories, which is faster but more complex. My ISA doc defines the memory map: 0x00–0x3F for program, 0x40–0x7F for data — but they all live in the same 256-byte array."

###"What is the role of the ALU?"

> "The ALU is the combinational logic that performs all arithmetic and bitwise operations — ADD, SUB, AND, OR, NOT. It produces two flags: Zero (Z) and Sign (S), used by branches. The Boolean derivation is in DAY1_GATES.md: ADD uses Sum = A XOR B XOR Cin and Carry = AB + (A XOR B)Cin. SUB is implemented as A + (~B + 1) using two's complement — so it reuses the same adder hardware as ADD."

###"Show me how your VM translates to assembly."

> "My VM uses a register-stack model — R1 is top of stack, R2 is second element. So `push constant 7` becomes `ADD R2, R1, R0; LDI R1, 7` — shift down old top, put new value on top. `add` becomes `ADD R1, R2, R1` — add the top two elements. For comparisons like `eq`, it generates a template with BEQ and JMP branches."

Run this to demo:


python3 run_full_stack.py programs/add_demo.vm


###"Why did you choose single-cycle instead of pipelined?"

> "Single-cycle is the simplest possible design — every instruction finishes in one cycle. It makes the simulator trace easy to follow (each cycle shows the complete datapath) and the control unit trivial. For a 7-day educational project, it was the right trade-off. Pipelining would require handling hazards, stalls, and branch prediction — which would obscure the core concepts I'm trying to demonstrate."

---

##The Demo:

```bash
# Step 1: Show the ALU tests pass
python3 tests/test_alu.py
# "13 passed, 0 failed - all ALU operations verified"
```

```bash
# Step 2: Run Fibonacci with slow trace
python3 src/cpu_simulator.py programs/fib.hex 0.4
# Narrate: "Here's PC fetching LDI R1, 0..."
#          "ALU computes, R1 gets 0 on clock edge..."
#          "Memory[0x40] = 0 written..."
#          "The Fibonacci sequence builds up..."
#          "After 19 cycles, sequence [0,1,1,2,3,5] is stored at 0x40-0x45"
```

```bash
# Step 3: Show the full pipeline
python3 run_full_stack.py programs/add_demo.vm --summary
# "VM source 'push 7, push 3, add' → ASM → HEX → CPU → result R1=10"
# "This is the entire computer science abstraction stack, in one command"
```





> "This project demonstrates my understanding of the entire computer architecture stack — from Boolean gates to high-level abstraction. Every component was implemented from scratch, and the live simulator makes it verifiable. The ALU has 100% test coverage, the Fibonacci program produces the correct sequence, and the full VM-to-execution pipeline runs flawlessly. I'm happy to walk through any specific part in more detail."
-


