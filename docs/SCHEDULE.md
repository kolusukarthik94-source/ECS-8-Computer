# ECS Full-Stack Computer Project — 7-Day Execution Plan
**Goal:** Build a demonstrable, syllabus-complete 8-bit computer system (ECS-8) with zero wasted effort. Every hour maps directly to an exam/viva topic.

---

## Philosophy (Read This First)
- **No "theory review" without code.** If you are reading about Karnaugh maps, you are simultaneously writing the ALU truth-table validator.
- **Deliverable-first:** Each day ends with a runnable artifact. If it doesn't run, the day isn't done.
- **Viva-ready narrative:** By Day 7, you can explain *every* abstraction layer from NAND → Machine Code in one continuous story.

---

## Day 1: Boolean Foundation & ISA Architecture
**Topics Covered:** Number Systems, Signed Magnitude, Boolean Algebra, Karnaugh Maps, Logic Gates, ALU Design

### Morning Block (2.5 hrs)
1. **Number Systems Review (30 min)**
   - Convert 8-bit signed-magnitude: `-5` → `10000101`. Write a quick Python helper in `src/utils.py` that prints binary/hex/signed-magnitude for any integer. You will use this to debug memory later.
   - **Deliverable:** A script that takes a decimal input and prints 8-bit binary, hex, and signed-magnitude representation.

2. **Boolean Algebra → Gate Minimization (45 min)**
   - On paper, derive the minimal logic for a **Half Adder** and **Full Adder** using Boolean algebra.
   - Then derive the truth table for your ALU's core: `Result = (A+B) & 0xFF`. Notice this is just XOR for sum and AND for carry. Connect this to why your `cpu_simulator.py` uses `& 0xFF` (8-bit overflow = carry discard).
   - **Deliverable:** Add a comment block inside `src/cpu_simulator.py` above the ALU execute function explaining the Boolean derivation of ADD (Sum = A ⊕ B, Carry = A · B) and why SUB uses 2's-complement addition.

3. **Karnaugh Map Practice (45 min)**
   - Draw K-maps for a 2-bit MUX selector: `OUT = (S'·A) + (S·B)`. Realize your simulator's `ALUSrc` control signal *is* this MUX.
   - **Deliverable:** Add a `MUX` helper function in `src/cpu_simulator.py` (used by the control unit) and document the K-map in a comment. This proves you know combinational logic synthesis.

4. **Finalize ISA (30 min)**
   - Lock your `docs/ISA.md`. Do not change it after today. Every future day depends on this contract.
   - Ensure you have: 4 registers, 16-bit instruction format, all ALU ops, branch logic, memory ops.
   - **Deliverable:** `docs/ISA.md` committed (saved).

### Evening Block (2 hrs)
5. **ALU Unit Tests (60 min)**
   - Expand `tests/test_alu.py` to cover ALL operations: `ADD`, `SUB`, `AND`, `OR`, `NOT`, `XOR`.
   - Include edge cases: overflow (`200+60`), zero flag (`10-10`), AND as masking (`0b1010 & 0b1100`).
   - **Deliverable:** `python3 tests/test_alu.py` prints 100% pass rate.

6. **Gate-Level Justification (60 min)**
   - Write a short note (`docs/DAY1_GATES.md`) explaining:
     - How NAND gates can build AND, OR, NOT (De Morgan’s theorem).
     - How your ALU’s `ADD` could theoretically be built from NANDs alone (carry chain logic).
   - **Why:** This directly answers the "Realization of basic gates using NAND gate" syllabus point.

**Day 1 Checklist:**
- [ ] `docs/ISA.md` finalized
- [ ] `src/utils.py` number-system helper
- [ ] K-map documented in `cpu_simulator.py` for MUX/ALUSrc
- [ ] `tests/test_alu.py` expanded and passing
- [ ] `docs/DAY1_GATES.md` written

---

## Day 2: Combinational & Sequential Logic — The CPU Core
**Topics Covered:** Combinational Logic (MUX, Adder), Sequential Logic (Flip-Flops, PC, Registers), Von Neumann Architecture

### Morning Block (2.5 hrs)
1. **Implement Datapath Visualization (60 min)**
   - Polish the `cpu_simulator.py` print format. Every cycle must clearly show:
     - **Fetch:** PC → Memory → IR
     - **Decode:** Opcode → Control Signals (RegWrite, ALUSrc, etc.)
     - **Execute:** ALU inputs → ALU result → Flags (Zero, Positive)
     - **Writeback:** Which register was updated
   - **Deliverable:** Run a hardcoded `LDI R1, 5; LDI R2, 3; ADD R1, R2` and the output must be readable enough to show your lecturer without editing.

2. **Sequential Logic Deep-Dive (90 min)**
   - Implement the **Program Counter (PC)** as a true sequential element. In code, this just means `self.pc` updates only at the *end* of the clock cycle (which it already does), but add a `prev_pc` log to show the "state hold" behavior.
   - Add a **Register File** with explicit write-enable. Even though Python variables always update, add an `if self.control.RegWrite:` guard and print `"Register Write Enabled: R{ra} <- {value}"`. This mirrors the actual hardware clock edge.
   - **Deliverable:** Run a program with 3 back-to-back `LDI`s. The trace must show the PC incrementing by 2 each cycle and registers latching values only when `RegWrite` is high.

### Evening Block (2 hrs)
3. **Von Neumann Proof (60 min)**
   - Write a program where instruction bytes and data bytes live in the *same* memory array. For example, place a data constant at address `20`, then have an instruction at address `0` that loads from address `20`.
   - **Deliverable:** Run it in the simulator and point to the unified `memory` array. Take a screenshot/terminal capture showing that `memory[0..1]` is an instruction and `memory[20]` is data. This proves you understand Von Neumann vs Harvard.

4. **Clock Cycle & CPI Concept (60 min)**
   - Add a `cycle_count` print at the end of execution. For every program you run, calculate CPI manually (it should be 1 because your design is single-cycle).
   - Write a note in `docs/DAY2_CPI.md`: "Why is CPI = 1 in our design? What would change in a multi-cycle or pipelined design?"
   - **Deliverable:** `docs/DAY2_CPI.md` + simulator shows `Cycles: X` at termination.

**Day 2 Checklist:**
- [ ] Datapath visualization is viva-ready
- [ ] PC/Register file behave like sequential elements (print enable signals)
- [ ] Von Neumann unified memory demonstrated with a mixed program
- [ ] CPI documented

---

## Day 3: Control Flow & Memory — Making It Turing-Complete
**Topics Covered:** Branches (MIPS-style), Program Counter manipulation, RAM/ROM concepts, Hack CPU influences

### Morning Block (2.5 hrs)
1. **Branch Logic Implementation (90 min)**
   - Implement and test `BEQ`, `BGT`, and `JMP` in the simulator. Do not just copy code; understand the PC-relative offset math.
   - **Exercise:** If `LOOP` is at address `6` and the `BEQ` is at address `10`, what is the offset? `(6 - (10 + 2)) = -6`. Verify this in the assembler later. For now, hardcode a branch and step through it.
   - **Deliverable:** A runnable assembly program that counts down from 5 to 0 using a `BGT` loop. The simulator trace must show the PC jumping back.

2. **Memory Map Design (60 min)**
   - Define a memory map in `docs/ISA.md`:
     - `0x00–0x3F`: Program ROM/Instructions
     - `0x40–0x7F`: Data RAM
     - `0x80–0xFF`: Stack / I/O (future)
   - Update `cpu_simulator.py` to initialize memory with this conceptual split. Print a warning if a `SW` writes into the instruction zone.
   - **Deliverable:** Memory map documented; simulator enforces it (soft warning).

### Evening Block (2 hrs)
3. **Hack CPU Comparison (60 min)**
   - Write `docs/DAY3_HACK_COMPARISON.md`. Compare your ECS-8 CPU to the Hack CPU from Nand2Tetris:
     - Similarities: Von Neumann, 16-bit instructions (yours), PC, A/D registers (your R0-R3).
     - Differences: You have general-purpose registers; Hack is more CISC-style with memory addressing baked in.
   - **Why:** Shows you completed the Nand2Tetris portion of the syllabus critically, not passively.

4. **Fibonacci in Assembly (60 min)**
   - Write `programs/fib.asm`: Compute first 6 Fibonacci numbers and store them starting at memory address `50`.
   - Registers: `R1=prev`, `R2=curr`, `R3=counter/addr`.
   - Use: `LDI`, `ADD`, `SW`, `LW` (if needed for temp), `BEQ`/`BGT`, `HLT`.
   - **Deliverable:** Hand-assemble or write the `.asm`, then run it by hardcoding machine code into the simulator. Verify `memory[50]` holds `0, 1, 1, 2, 3, 5`.

**Day 3 Checklist:**
- [ ] `BEQ`, `BGT`, `JMP` tested with visible PC jumps
- [ ] Memory map defined and respected
- [ ] `docs/DAY3_HACK_COMPARISON.md` written
- [ ] `programs/fib.asm` written and simulated successfully

---

## Day 4: The Assembler — Machine Language Mastery
**Topics Covered:** Instruction Set, Machine Language, Assembler, MIPS-style syntax, Syntax Analysis

### Morning Block (2.5 hrs)
1. **Two-Pass Assembler Completion (90 min)**
   - Finish `src/assembler.py`. Ensure it handles:
     - Labels (e.g., `LOOP:`)
     - PC-relative offset calculation for `BEQ`/`BGT`
     - Immediate value resolution for `LDI`, `LW`, `SW`
   - **Debugging tip:** If a branch jumps wrong, print the symbol table. Verify: `offset = target_addr - (branch_instr_addr + 2)`.
   - **Deliverable:** Assemble `programs/fib.asm` into `programs/fib.hex`. Compare hand-calculated hex for the first 2 instructions to confirm correctness.

2. **Syntax Analysis Mini-Lecture (60 min)**
   - Add error handling to the assembler:
     - Unknown mnemonics → `SyntaxError`
     - Undefined labels → `SymbolError`
     - Immediate out of 8-bit range → `ValueError`
   - **Deliverable:** Write 3 intentionally broken `.asm` files in `tests/bad_asm/` and show that your assembler catches each error with a meaningful message. This proves you understand Compiler I (Syntax Analysis).

### Evening Block (2 hrs)
3. **Assembler Test Suite (60 min)**
   - Create `tests/test_assembler.py` that:
     - Assembles a minimal program and checks hex output byte-by-byte.
     - Tests label resolution: forward reference (`BEQ R1, R2, END` where `END:` appears later).
     - Tests boundary branches: max positive offset (+127), max negative offset (-128).
   - **Deliverable:** `python3 tests/test_assembler.py` passes all cases.

4. **MIPS vs ECS-8 Syntax Note (60 min)**
   - Write `docs/DAY4_MIPS_COMPARE.md`: Compare your `ADD R1, R2` to MIPS `add $t0, $t1, $t2`. Discuss register conventions, immediate limits, and why your ISA is "accumulator-like" vs MIPS being "3-address".
   - **Deliverable:** Document saved.

**Day 4 Checklist:**
- [ ] Assembler correctly handles labels and PC-relative offsets
- [ ] Syntax error suite catches real mistakes
- [ ] `tests/test_assembler.py` passing
- [ ] MIPS comparison note written

---

## Day 5: Virtual Machine — Abstraction & Stack Logic
**Topics Covered:** VM Stack Arithmetic, VM Program Control, Compilation/Code Generation, Jack VM concepts

### Morning Block (2.5 hrs)
1. **VM Translator Architecture (90 min)**
   - Design your VM language. Keep it tiny but complete:
     - `push constant n`
     - `pop` (discard)
     - `add`, `sub`, `and`, `or`
     - `eq`, `gt`
     - `label L`, `goto L`, `if-goto L`
   - Write the spec in `docs/VM_SPEC.md`.
   - **Key insight:** Your VM uses a register-stack model (R1=top, R2=second) to avoid complex memory addressing. This is a valid and efficient design choice—document why.

2. **Implement VM Translator (90 min)**
   - Complete `src/vm_translator.py`.
   - Every VM command must map to a **template** of assembly instructions. For example:
     ```
     eq:
        SUB R2, R1      ; compare second - top
        BEQ R2, R0, TRUE_LABEL
        LDI R1, 0       ; false
        JMP END_LABEL
        TRUE_LABEL:
        LDI R1, 1       ; true
        END_LABEL:
     ```
   - **Deliverable:** `src/vm_translator.py` can translate a `.vm` file to `.asm`.

### Evening Block (2 hrs)
3. **Stack Arithmetic Deep-Dive (60 min)**
   - Write `docs/DAY5_STACK_ARITHMETIC.md`. Explain:
     - Why stack machines are easy to generate code for (no register allocation).
     - How `add` pops two operands and pushes one result.
     - How this relates to the Jack OS / VM Specification from ECS-2.
   - Include a diagram: `VM Stack` → `Translator` → `ECS-8 Assembly`.

4. **Program Control Demo (60 min)**
   - Write `programs/prime.vm`: A tiny VM program that checks if a number (e.g., 7) is prime by trial division.
   - Translate it to ASM, assemble it, run it in the simulator.
   - **Deliverable:** End-to-end `prime.vm` → `prime.asm` → `prime.hex` → `Mem[result] = 1` (if prime).

**Day 5 Checklist:**
- [ ] `docs/VM_SPEC.md` written
- [ ] `src/vm_translator.py` complete with templates
- [ ] Stack arithmetic document written
- [ ] Prime checker (or equivalent) runs end-to-end via VM

---

## Day 6: Integration & Advanced Program — The Full Stack
**Topics Covered:** Compiler/Code Generation (end-to-end), Operating System perspective (memory map, HALT), Data path design, Single-clock implementation

### Morning Block (3 hrs)
1. **Prime Number Checker in ASM (90 min)**
   - Write `programs/prime.asm` from scratch (do NOT rely on VM translator for this one; write it natively to show machine-language mastery).
   - Algorithm: Input number in `R1`. Loop `i` from `2` to `n-1`. If `n % i == 0`, not prime. Store `1` at `Mem[60]` if prime, else `0`.
   - **Challenge:** You don't have a `MOD` instruction. Implement modulo using repeated subtraction (`SUB` in a loop).
   - **Deliverable:** `prime.asm` assembled and simulated. `Mem[60]` is correct for test inputs `7` (prime=1) and `8` (not prime=0).

2. **End-to-End Pipeline Script (90 min)**
   - Create `run_full_stack.py` that accepts a `.vm` file and does:
     1. `vm_translator.py` → `.asm`
     2. `assembler.py` → `.hex`
     3. `cpu_simulator.py` → execution trace
   - Add a `--summary` flag that prints:
     - Total instructions
     - Total clock cycles
     - Final register state
     - Memory dump of result region
   - **Deliverable:** `python3 run_full_stack.py programs/prime.vm --summary` runs flawlessly.

### Evening Block (2 hrs)
3. **Operating System & Abstraction Note (60 min)**
   - Write `docs/DAY6_OS_PERSPECTIVE.md`. Explain:
     - Your "OS" is the initialization convention (R0=0, stack pointer convention, memory map).
     - `HLT` is the system call that returns control to the "OS" (simulator host).
     - How this mirrors the Jack OS's role in Nand2Tetris (math, memory, I/O).
   - **Deliverable:** Document saved.

4. **Datapath Walkthrough Video Script (60 min)**
   - Prepare exactly what you will say during the demo. For a single instruction (e.g., `BEQ R2, R0, LOOP`), write a sentence for each stage:
     - **Fetch:** "PC points to address 8, memory outputs the 16-bit instruction `0xC8FA`."
     - **Decode:** "Opcode `1100` means BGT. Control unit sets `Branch=1`, `ALUOp=SUB`."
     - **Execute:** "ALU computes `R2 - R0 = 4`. Zero flag is 0, Positive flag is 1."
     - **Memory:** "No memory access for branches."
     - **Writeback:** "No register write. PC updates to `PC + offset = 4`."
   - **Deliverable:** A `.txt` or `.md` script in `docs/VIVA_SCRIPT.md`.

**Day 6 Checklist:**
- [ ] `prime.asm` working natively (hand-coded)
- [ ] `run_full_stack.py` integration script working
- [ ] OS perspective document written
- [ ] Viva script for one full datapath walkthrough written

---

## Day 7: Hardening, Report & Demo Recording
**Topics Covered:** Validation, Documentation, Presentation, Syllabus Mapping

### Morning Block (3 hrs)
1. **Stress Testing (90 min)**
   - Create `tests/test_suite.py` that runs:
     - ALU tests
     - Assembler tests
     - 3 assembly programs (sum, fib, prime)
     - 1 VM program (stack arithmetic + if-goto)
   - Each test must assert final memory/registers.
   - **Deliverable:** `python3 tests/test_suite.py` prints all green.

2. **Syllabus Mapping Report (90 min)**
   - Write `REPORT.md`. Structure it as:
     - **Abstract:** One paragraph: "We built a complete 8-bit computer system..."
     - **Module 1: Digital Logic & Number Systems** → ALU, K-maps, Boolean proofs.
     - **Module 2: Combinational & Sequential Logic** → MUX, PC, Register file, clocked behavior.
     - **Module 3: Computer Architecture** → Von Neumann, single-cycle datapath, CPI=1.
     - **Module 4: Machine Language & Assembler** → ISA, two-pass assembly, MIPS comparison.
     - **Module 5: Virtual Machine** → Stack arithmetic, program control, code generation.
     - **Module 6: Integration** → Full pipeline, OS perspective.
     - **Screenshots:** Insert terminal outputs of simulator traces.
   - **Deliverable:** `REPORT.md` is comprehensive enough to submit as a project report.

### Evening Block (2 hrs)
3. **Demo Recording / Live Rehearsal (90 min)**
   - Run `python3 src/cpu_simulator.py programs/prime.hex 0.4` (the `0.4` adds a 400ms delay between cycles so viewers can read).
   - Record your screen/terminal (use `asciinema`, `ttyrec`, or simple screen recording).
   - Narrate using your `VIVA_SCRIPT.md`.
   - **Deliverable:** A 2–3 minute demo file (GIF or video) showing the CPU stepping through the prime checker. This is your ace card.

4. **Final Polish (30 min)**
   - Add a `PROJECT_SUMMARY.md` at the root: "How to run this project in 3 commands."
   - Clean up stray comments, ensure all files have headers explaining their purpose.
   - **Final Directory Check:**
     ```
     ECS_Computer_Project/
     ├── README.md
     ├── REPORT.md
     ├── SCHEDULE.md (this file)
     ├── docs/
     │   ├── ISA.md
     │   ├── VM_SPEC.md
     │   ├── DAY1_GATES.md
     │   ├── DAY2_CPI.md
     │   ├── DAY3_HACK_COMPARISON.md
     │   ├── DAY4_MIPS_COMPARE.md
     │   ├── DAY5_STACK_ARITHMETIC.md
     │   ├── DAY6_OS_PERSPECTIVE.md
     │   └── VIVA_SCRIPT.md
     ├── src/
     │   ├── cpu_simulator.py
     │   ├── assembler.py
     │   ├── vm_translator.py
     │   └── utils.py
     ├── programs/
     │   ├── demo.asm / .hex
     │   ├── fib.asm / .hex
     │   ├── prime.asm / .hex
     │   └── prime.vm
     ├── tests/
     │   ├── test_alu.py
     │   ├── test_assembler.py
     │   └── test_suite.py
     └── run_full_stack.py
     ```

**Day 7 Checklist:**
- [ ] `tests/test_suite.py` all passing
- [ ] `REPORT.md` written with syllabus mapping
- [ ] Demo recorded/rehearsed
- [ ] Repository cleaned and documented

---

## Daily Time Budget
| Day | Morning | Evening | Total |
|-----|---------|---------|-------|
| 1   | 2.5 hrs | 2 hrs   | 4.5 hrs |
| 2   | 2.5 hrs | 2 hrs   | 4.5 hrs |
| 3   | 2.5 hrs | 2 hrs   | 4.5 hrs |
| 4   | 2.5 hrs | 2 hrs   | 4.5 hrs |
| 5   | 2.5 hrs | 2 hrs   | 4.5 hrs |
| 6   | 3 hrs   | 2 hrs   | 5 hrs |
| 7   | 3 hrs   | 1.5 hrs | 4.5 hrs |

**Total: ~32 focused hours over 7 days.** This is aggressive but absolutely doable if you treat it like an exam-cram week.

---

## Viva Questions You Will Crush
Because you built the stack, you can answer these with **live code evidence**:

1. **"Explain the single-cycle datapath."**
   → Open `cpu_simulator.py`, run it, and point to Fetch/Decode/Execute/Writeback in the terminal output.

2. **"How do you convert a NAND gate to an AND gate?"**
   → Open `docs/DAY1_GATES.md` and draw the De Morgan equivalence.

3. **"What is CPI and how do you calculate it?"**
   → Run any program; total cycles = total instructions = CPI of 1. Explain why multi-cycle would differ.

4. **"How does a stack-based VM work?"**
   → Show `docs/VM_SPEC.md` and the translation template for `add` in `vm_translator.py`.

5. **"What is Von Neumann architecture?"**
   → Show the `memory` array in `cpu_simulator.py` and the program where data and instructions share it.

6. **"How does an assembler resolve forward references?"**
   → Show the two-pass logic in `assembler.py`: Pass 1 builds `symbol_table`, Pass 2 uses it.

7. **"Why do we need an ALU?"**
   → Run `tests/test_alu.py` and explain that every arithmetic/bitwise operation in the CPU flows through it.

---

## Final Advice: The "Impress" Factor
- **Show, don't tell.** A 3-minute terminal recording of the CPU stepping through the Prime Checker with your voice explaining the datapath beats a 30-page report.
- **Own the abstraction layers.** When your lecturer asks "What did you do?", your answer is: *"I designed the ISA, built the ALU from Boolean logic, implemented the single-cycle datapath, wrote the assembler, created a stack VM translator, and ran a prime-checker end-to-end."*
- **Know your trade-offs.** If asked "Why only 4 registers?" or "Why single-cycle?", answer confidently: "To keep the design verifiable in a one-week sprint while covering every syllabus topic."

Now start Day 1. No delays.
