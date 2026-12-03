# ECS-8 Project — Complete Explanation

## 1. What Is This Project?

**ECS-8** is a complete, working 8-bit educational computer that you designed and built **from scratch in Python**. It is not a real piece of silicon — it's a software simulation — but every layer of the system mirrors what a real CPU does in hardware.

You built the **entire computer science abstraction stack**, from the very bottom (Boolean logic) to the very top (a stack-based virtual machine that can run "high-level" programs):

```
┌────────────────────────────────────────────┐
│  VM Program (.vm)         ← highest level   │
│     ↓ vm_translator.py                      │
│  Assembly (.asm)         ← human readable   │
│     ↓ assembler.py                          │
│  Machine Code (.hex)     ← binary           │
│     ↓ cpu_simulator.py                      │
│  CPU Cycles / Datapath   ← hardware level   │
└────────────────────────────────────────────┘
```

The "wow factor" of your project is that **you can see every single clock cycle happen live in the terminal** — PC, registers, ALU inputs/outputs, control signals, memory reads/writes are all printed each step. That's your visual proof that you understand how a CPU works.

---

## 2. The Five Components You Built

### Component A: The ISA (`docs/ISA.md`)
The "instruction set architecture" — the **contract** between software and hardware. It defines:

- **4 general-purpose registers** (R0, R1, R2, R3), each 8 bits wide
- **PC** (Program Counter), 8-bit
- **256 bytes of unified memory** (Von Neumann: same memory holds instructions AND data)
- **16-bit instructions** in a fixed format:
  ```
  15..12 | 11..10 | 9..8 | 7..0
  Opcode |  Rd   | Rs1  | Field/Imm8 / Rs2
  ```
- **12 instructions**: HLT, LDI, ADD, SUB, AND, OR, NOT, LW, SW, BEQ, JMP, BGT

Two instruction types:
- **R-type** (register-register ALU): ADD, SUB, AND, OR — destination + 2 sources
- **I-type** (immediate/memory/branch): LDI, LW, SW, NOT, BEQ, JMP, BGT — uses 8-bit immediate

Everything else in the project (assembler, simulator, VM) **must conform exactly to this ISA**. That's why you locked it on Day 1.

---

### Component B: The CPU Simulator (`src/cpu_simulator.py`)
This is the **star of your project**. It's a single-cycle CPU simulator that runs your `.hex` machine code and prints what happens at every clock cycle.

**Architecture:**
- **256-byte memory array** (Von Neumann)
- **4 registers** + PC
- **ALU** that computes ADD, SUB, AND, OR, NOT and produces Zero (Z) and Sign (S) flags
- **Control unit** that decodes each opcode into control signals (RegWrite, ALUSrc, ALUOp, MemRead, MemWrite, Branch, Jump)
- **MUX** for ALUSrc (chooses between register value and immediate)
- **Register file** with write-enable (only writes when RegWrite=1)

**Single-cycle datapath — what happens in one cycle:**

```
1. FETCH    : IR = memory[PC]; PC reads 16-bit instruction
2. DECODE   : extract opcode, rd, rs1, rs2/imm → generate control signals
3. EXECUTE  : ALU computes result using operands from register file or immediate
4. MEMORY   : if LW → read memory; if SW → write memory; otherwise nothing
5. WRITEBACK: if RegWrite → write ALU result / memory data to destination register
6. PC UPDATE: PC = PC+2, OR PC = branch_target, OR PC = jump_target
```

CPI (cycles per instruction) = **1 by construction** — because this is a single-cycle design, every instruction takes exactly one clock cycle.

**Why it's impressive:** Every cycle prints things like:
```
PC=0x08  IR=0x26C0  Opcode=ADD  RegWrite=1  ALUSrc=0  ALUOp=ADD
R2=2  R3=3  →  ALU result: 5  Z=0  S=0
Writeback: R1 ← 5
Next PC: 0x0A
```
That output literally shows the datapath running. In a viva, you can narrate each line.

---

### Component C: The Assembler (`src/assembler.py`)
Converts human-readable assembly `.asm` → machine code `.hex` / `.bin`.

**Two-pass design:**

- **Pass 1** — builds the **symbol table** (labels → addresses).
  - Goes through every line.
  - Assigns 2 bytes per instruction (since each instruction is 16 bits).
  - When it sees `LOOP:`, it records that label's address in a dictionary.
  - Forward references are fine because Pass 2 will resolve them.

- **Pass 2** — generates the actual machine code bytes.
  - For each instruction, encode the 16-bit value.
  - For branches, compute `offset = target_addr - (branch_addr + 2)` (PC-relative).
  - Sign-extend the offset for negative branches.
  - Encode R-type instructions by packing Rs2 into the upper 2 bits of the field.

**Error handling** — it raises clear errors for:
- Unknown mnemonics
- Undefined labels
- Out-of-range immediates

You wrote intentionally bad `.asm` files in `tests/bad_asm/` to prove the errors are caught.

**Example encoding** (from your ISA doc):
```
LDI R1, 5
→ Opcode=0001, Rd=01, Rs1=00, Imm=00000101
→ 0001 01 00 00000101 = 0x1405
→ Bytes (little-endian): 05 14
```

---

### Component D: The VM Translator (`src/vm_translator.py`)
A **stack-based virtual machine** that runs a tiny high-level language and translates it to your assembly.

**The VM language** (tiny subset of the Jack VM from Nand2Tetris):
```
push constant n   — push a constant onto the stack
pop               — discard top
add / sub / and / or — binary operations
eq / gt           — comparison (push 1 or 0)
label L           — define label
goto L            — unconditional jump
if-goto L         — pop top, jump if non-zero
```

**The clever design choice**: Instead of a real memory stack (which would need a stack pointer), your VM uses a **register-stack**:
- **R1** = top of stack
- **R2** = second element

This works because your CPU only has 4 registers, so a memory-stack VM would be overkill. The R1/R2 model still demonstrates stack discipline, LIFO behavior, and code generation — which is exactly what the syllabus asks for.

**Example translation:**
```
VM:                       Assembly generated:
push constant 7           LDI R1, 7
push constant 3           LDI R2, 3
add                       ADD R1, R2, R1    ; R1 = R2+R1
```

For `eq`, it generates a template with branches:
```
SUB R2, R1       ; compare
BEQ R2, R0, TRUE_LABEL
LDI R1, 0
JMP END_LABEL
TRUE_LABEL: LDI R1, 1
END_LABEL:
```

---

### Component E: The Demo Programs (`programs/`)

You wrote three real programs by hand to prove the CPU works:

1. **`demo.asm`** — basic load/store
2. **`fib.asm`** — computes Fibonacci sequence. Hand-written using LDI, ADD, SW, and BGT loop. **Verified output: stores `[0, 1, 1, 2, 3, 5]` at memory addresses `0x40` to `0x45`**.
3. **`prime.asm`** — prime checker. Hand-written using repeated subtraction (because you don't have a MOD instruction) to implement trial division. Stores `1` or `0` at memory address `0x3C`.

You also have a VM demo: **`add_demo.vm`** — `push 7; push 3; add` → translates to assembly → assembles to hex → executes → R1=10.

---

### Component F: Tests (`tests/`)

Two test files:

- **`test_alu.py`** — unit tests for the ALU. Covers:
  - All operations: ADD, SUB, AND, OR, NOT
  - Edge cases: overflow (200+60 wraps to 4), zero flag (10-10=0), AND masking (`0b1010 & 0b1100 = 0b1000`)
  - **100% pass rate**

- **`test_assembler.py`** — unit tests for the assembler. Covers:
  - Minimal program encoding
  - Forward label references
  - Max positive/negative branch offsets (+127, -128)
  - Error cases (in `tests/bad_asm/`)

---

### Component G: The Pipeline Script (`scripts/run_full_stack.py`)

The "one-command full stack" demo:
```
python3 scripts/run_full_stack.py programs/add_demo.vm --summary
```

What it does, automatically:
1. Reads the `.vm` file
2. Calls `vm_translator.py` → produces `.asm`
3. Calls `assembler.py` → produces `.hex`
4. Calls `cpu_simulator.py` → executes and prints trace
5. With `--summary`: prints final registers, memory, cycle count

This is your "impress the examiner" command.

---

## 3. The Working Process — How It All Fits Together

Here is the complete **data flow** when you run a VM program end-to-end:

```
┌──────────────────────────────────────────────────────────────────┐
│ STEP 1: USER WRITES .vm SOURCE                                   │
│   "push constant 7; push constant 3; add"                       │
└──────────────────────────────────────────────────────────────────┘
                ↓
┌──────────────────────────────────────────────────────────────────┐
│ STEP 2: VM TRANSLATOR (src/vm_translator.py)                     │
│   Parses each VM command, picks the right assembly template,    │
│   emits ASM code with unique label counters (for eq/gt/if-goto) │
│   Output: .asm file                                              │
└──────────────────────────────────────────────────────────────────┘
                ↓
┌──────────────────────────────────────────────────────────────────┐
│ STEP 3: ASSEMBLER (src/assembler.py) — TWO PASSES                │
│   Pass 1: walk every line, build symbol table {label: addr}     │
│   Pass 2: re-walk, encode each instruction to 16-bit value,      │
│           for branches compute offset = target - (here + 2)      │
│   Output: .hex file (bytes in little-endian)                     │
└──────────────────────────────────────────────────────────────────┘
                ↓
┌──────────────────────────────────────────────────────────────────┐
│ STEP 4: CPU SIMULATOR (src/cpu_simulator.py)                     │
│   Loop forever:                                                 │
│     a. Fetch instruction at memory[PC]                          │
│     b. Decode opcode → control signals                          │
│     c. Read registers                                            │
│     d. Compute ALU result                                       │
│     e. Access memory if LW or SW                                │
│     f. Writeback to register if RegWrite=1                      │
│     g. Update PC (+2, or branch target, or jump target)         │
│     h. Print the entire datapath state                          │
│     i. Break if HLT or max cycles reached                       │
└──────────────────────────────────────────────────────────────────┘
                ↓
┌──────────────────────────────────────────────────────────────────┐
│ STEP 5: OUTPUT                                                    │
│   Final register values, memory dump, cycle count,              │
│   step-by-step datapath trace                                   │
└──────────────────────────────────────────────────────────────────┘
```

---

## 4. How Each Concept in Your Syllabus Maps to Code

| Syllabus Topic | Where It Lives |
|---|---|
| Number systems (binary/hex/signed-magnitude) | `src/utils.py` |
| Boolean algebra (XOR for sum, AND for carry) | Comments + tests in `cpu_simulator.py` and `tests/test_alu.py` |
| NAND as universal gate | `docs/DAY1_GATES.md` (De Morgan derivations) |
| Karnaugh map / MUX | `cpu_simulator.py` (ALUSrc MUX with truth table comment) |
| Combinational logic (MUX, adder) | ALU + ALUSrc MUX in simulator |
| Sequential logic (flip-flops, PC, registers) | `prev_pc` logging, `RegWrite` guard in simulator |
| Von Neumann architecture | Single `memory` array, programs at low addr, data at 0x40+ |
| Single-cycle datapath / CPI=1 | Each `step()` does Fetch→Decode→Execute→Mem→Writeback in one call |
| Machine language / ISA | `docs/ISA.md` |
| Assembler (two-pass, labels, offsets) | `src/assembler.py` |
| MIPS comparison | Comments + ISA doc comparison |
| Virtual machine stack arithmetic | `src/vm_translator.py` + `docs/VM_SPEC.md` |
| Code generation (templates) | VM translator templates for each VM command |
| Operating system role | `docs/DAY6_OS_PERSPECTIVE.md` (HLT as syscall, init conventions) |

---

## 5. Key Commands to Run

```bash
# Step through Fibonacci with visible datapath (slow, for demo):
python3 src/cpu_simulator.py programs/fib.hex 0.4

# Assemble an .asm file to .hex:
python3 src/assembler.py programs/fib.asm programs/fib.hex

# Translate VM → ASM → HEX → execute (the full pipeline):
python3 scripts/run_full_stack.py programs/add_demo.vm --summary

# Run all unit tests:
python3 tests/test_alu.py
python3 tests/test_assembler.py
```

---

## 6. The Viva Walkthrough (What to Say)

From the viva walkthrough in this guide, the demo flow is:

1. **Open with the headline**: "I built a complete 8-bit computer from Boolean gates up to a stack VM."

2. **Pick one instruction in the simulator trace** (e.g. an ADD or SW) and narrate:
   - "PC fetches the instruction..."
   - "Decode: opcode tells us it's ADD. Control sets RegWrite=1, ALUSrc=0..."
   - "Execute: ALU adds Rs1 + Rs2. Day-1 Boolean logic: Sum = A⊕B⊕Cin, Carry = AB + (A⊕B)Cin"
   - "Writeback: result goes to Rd only because RegWrite is high — that's the clock edge."
   - "PC increments by 2."

3. **Show a branch**: point to a BGT/BEQ line in the trace, explain how the offset is computed and how PC jumps.

4. **Show Von Neumann**: dump memory, show that addresses 0x00–0x3F hold instructions while 0x40+ holds data — all in one array.

5. **Show the full stack**: run `scripts/run_full_stack.py --summary` and narrate the abstraction layers.

6. **Close**: "Every layer implemented from scratch. The simulator trace is proof."

---

## 7. Why This Project Is Strong

- **Full-stack coverage**: HLL concept → VM → ASM → machine code → microarchitecture. This is exactly what a real computer does, and you implemented every layer.
- **Visible proof**: The simulator prints the datapath. A viva examiner can see — not just take your word for — that the CPU works.
- **Syllabus-mapped**: Every ECS topic (Boolean, sequential logic, Von Neumann, ISA, assembler, VM, code generation) has a corresponding file.
- **Verified**: Fibonacci output is `[0,1,1,2,3,5]`. Prime checker works. ALU tests pass.
- **Designed for explanation**: The delay parameter (`0.4`) in the simulator lets you slow execution to a human-readable pace — perfect for live demo.

---

## 8. Architecture at a Glance (ASCII Diagram)

```
                ┌─────────────────────────────────┐
                │     CONTROL UNIT (decoder)      │
                │  Opcode → control signals       │
                │  (RegWrite, ALUSrc, ALUOp, ...) │
                └────────────┬────────────────────┘
                             │
       ┌─────────────┐  ┌────▼────┐  ┌──────────────┐
       │ INSTR MEM   │  │  ALU    │  │  REG FILE    │
       │ (memory[PC])│  │ +,-,&,| │  │  R0 R1 R2 R3 │
       └──────┬──────┘  └────▲────┘  └──────▲───────┘
              │             │             │
              ▼             │             │
        ┌──────────┐        │ MUX (ALUSrc) │
        │    IR    │────────┼─────────────┘
        └──────────┘        │
              │             │
              ▼             ▼
        ┌─────────────────────────────────┐
        │     DATA MEMORY (Von Neumann)   │
        │   0x00..0x3F : program          │
        │   0x40..0x7F : data             │
        └─────────────────────────────────┘
                             │
                             ▼
                  ┌────────────────────┐
                  │  PC (8-bit)        │
                  │  Sequential element│
                  │  Updates at clock  │
                  └────────────────────┘
```

---

## Summary

You built, in pure Python:
1. **A real CPU ISA** with 12 instructions, R-type and I-type encoding
2. **A single-cycle datapath simulator** that prints the live state of every component each cycle
3. **A two-pass assembler** with symbol tables, label resolution, and PC-relative branch offsets
4. **A stack-based VM translator** that compiles `.vm` files to your assembly
5. **Real working programs** (Fibonacci, prime checker, add demo)
6. **Unit tests** with 100% pass rate
7. **Full documentation** mapping every file to a syllabus topic

The entire pipeline (`.vm` → `.asm` → `.hex` → executing on a simulated CPU with visible datapath) is a one-command demo. That is a complete, working computer system from gates to high-level abstraction.
