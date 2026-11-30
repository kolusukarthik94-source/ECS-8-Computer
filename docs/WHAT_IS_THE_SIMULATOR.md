# What Is the CPU Simulator?

## Definition

A **CPU simulator** is a **software program that imitates the behavior of a real CPU**, one clock cycle at a time. It models the same components a real processor has — registers, ALU, memory, program counter — and runs machine code on them, just in Python instead of silicon.

**Your ECS-8 simulator** (`src/cpu_simulator.py`) does exactly this for your custom 8-bit ISA. It reads your `.hex` machine code and executes it, printing the state of every component at every cycle.

---

## What It Actually Does (Plain English)

Your simulator is a **virtual CPU** that:

1. **Loads** a `.hex` file (compiled assembly) into its memory
2. **Fetches** the next instruction from memory (one per cycle)
3. **Decodes** it to figure out what operation to perform
4. **Executes** it using a software ALU
5. **Prints** everything that happened: PC, instruction, control signals, registers, ALU result, memory accesses
6. **Repeats** until it hits `HLT` or a cycle limit

That's it. It's a faithful, functional model of a real processor — just slower and visible.

---

## The Big Picture: What It Models

A real CPU has these physical blocks. Your simulator has matching Python objects:

| Hardware Block (Real CPU) | Your Simulator (Python) | Purpose |
|---|---|---|
| **256-byte SRAM** | `self.memory = [0] * 256` | Stores instructions AND data (Von Neumann) |
| **Register file** (4 × 8-bit flip-flops) | `self.regs = [0, 0, 0, 0]` | R0, R1, R2, R3 — fast scratchpad |
| **Program Counter** (8-bit counter) | `self.pc = 0` | Points to next instruction |
| **ALU** (Full Adders + AND/OR/NOT gates) | `def alu(a, b, op)` | Performs arithmetic and logic |
| **Control Unit** (decoder logic) | `def decode(opcode)` | Opcode → control signals |
| **MUX** (ALUSrc selector) | `def mux(a, b, sel)` | Picks register value vs immediate |
| **Clock signal** | `step()` function call | Drives sequential elements |
| **Logic analyzer probe** | `_print_datapath()` | Shows live state on every cycle |

---

## The 5 Stages of Every Instruction

Every cycle, your simulator walks through these 5 stages — the same ones a real CPU executes:

### 1. FETCH

```python
low = self.memory[self.pc]
high = self.memory[self.pc + 1]
instr = (high << 8) | low
```

**What happens:** Reads 2 bytes from memory at the PC's address, combines them into a 16-bit instruction. The PC points to where the next instruction lives.

**Real CPU equivalent:** RAM puts instruction bits on the data bus, the Instruction Register latches them.

---

### 2. DECODE

```python
opcode = (instr >> 12) & 0xF      # top 4 bits = which instruction
rd     = (instr >> 10) & 0x3      # bits 11-10 = destination register
rs1    = (instr >> 8)  & 0x3      # bits 9-8 = first source register
field  = instr & 0xFF             # bottom 8 bits = immediate or Rs2+padding
```

**What happens:** Extracts the fields from the 16-bit instruction. Then the control unit generates signals:

```python
c = decode(opcode)
# c.RegWrite, c.ALUSrc, c.ALUOp, c.MemRead, c.MemWrite, c.Branch, c.Jump
```

**Real CPU equivalent:** Hardwired decoder gates set control wires HIGH or LOW based on the opcode bits.

---

### 3. EXECUTE

```python
val_rs1 = self.regs[rs1]
val_rs2 = self.regs[rs2]
alu_b = imm8 if c.ALUSrc else val_rs2
alu_result, z, s = alu(val_rs1, alu_b, c.ALUOp)
```

**What happens:** Reads register values, picks the right operand (register or immediate) via the ALUSrc MUX, then runs the ALU operation. Gets back `(result, zero_flag, sign_flag)`.

**Real CPU equivalent:** Combinational logic — gates compute the result within ~nanoseconds. No clock involved here.

---

### 4. MEMORY

```python
if c.MemRead:
    mem_addr = alu_result
    mem_val = self.memory[mem_addr]
    alu_result = mem_val
if c.MemWrite:
    mem_addr = alu_result
    self.memory[mem_addr] = self.regs[rd]
```

**What happens:** For `LW`, reads from memory. For `SW`, writes to memory. Otherwise, nothing.

**Real CPU equivalent:** RAM's read-enable or write-enable pin is asserted, data flows on the bus.

---

### 5. WRITEBACK + PC UPDATE

```python
if c.RegWrite:
    self.regs[rd] = alu_result   # clock edge: register latches new value

next_pc = (self.pc + 2) & 0xFF
if c.Branch:
    if (branch_condition_met):
        next_pc = (self.pc + 2 + signed_offset) & 0xFF
if c.Jump:
    next_pc = imm8
self.pc = next_pc
```

**What happens:** If `RegWrite=1`, the destination register gets the ALU result (this is the "clock edge" — sequential behavior). Then PC advances: either `PC+2`, branch target, or jump target.

**Real CPU equivalent:** Flip-flops capture their D inputs on the rising clock edge.

---

## The Live Datapath Visualization (The Star Feature!)

Here's what makes your simulator **special** for viva demos. Every cycle prints:

```
--- Cycle 5 ---
FETCH   : PC=0x08  IR=0x1401  (LDI)
DECODE  : opcode=0001 rd=R1 rs1=R0 rs2=R0 imm8=0x01(1)
CONTROL : RegWrite=1 ALUSrc=1 ALUOp=0 MemRead=0 MemWrite=0 Branch=0 Jump=0
EXECUTE : ALU result=0x01(1)  Z=0 S=0
REGS    : R0=0 R1=1 R2=68 R3=1
NEXT PC : 0x0A
```

This literally **shows the datapath running**. You can narrate each line in a viva:

> *"Here PC is at 0x08, fetching instruction 0x1401. The opcode is `0001` which is LDI. Control unit sets `RegWrite=1`, `ALUSrc=1` (use immediate), and `ALUOp=ADD`. The ALU computes `R0 + 1 = 1`. Since RegWrite is high, on the clock edge R1 gets the value 1. PC advances by 2 to 0x0A."*

A real logic analyzer hooked to a real CPU would show **the same information** on its screen. Your simulator just does it in text instead of waveforms.

---

## The Delay Parameter (Demo Magic)

```bash
python3 src/cpu_simulator.py programs/fib.hex 0.4
```

The `0.4` argument adds a **400 ms pause between cycles**. This lets a human **read** each line as it appears.

- **Without delay** (`programs/fib.hex`): Runs as fast as Python allows (~1000 cycles per second). Use for verification.
- **With delay** (`programs/fib.hex 0.4`): Each cycle takes 400 ms. Use for **live demos** — examiner can read each line.

---

## Single-Cycle Datapath — What "CPI = 1" Means

Your simulator is **single-cycle**: every instruction finishes in exactly **one** call to `step()`. That means:

- **CPI (Cycles Per Instruction) = 1**
- Total cycles = total instructions
- No pipelining, no stalls, no hazards

This is the simplest possible CPU design. Real CPUs use multi-cycle or pipelined designs for higher performance, but single-cycle is perfect for teaching — every instruction's complete datapath fits in one trace.

---

## What's Different From a Real CPU?

| Feature | Real CPU (silicon) | Your Simulator (Python) |
|---|---|---|
| **Speed** | 3 GHz (3 billion cycles/sec) | ~1000 cycles/sec (Python overhead) |
| **Substrate** | Transistors on silicon | Python objects in memory |
| **Propagation delay** | ~nanoseconds | Instantaneous (Python is sequential) |
| **Pipeline** | 5–20 stages, overlapped | 1 stage (CPI=1) |
| **Branch prediction** | Yes (sophisticated) | No (always correct prediction needed) |
| **Caches** | L1/L2/L3 (MB to GB) | Single 256-byte memory |
| **Out-of-order** | Yes (modern CPUs) | No (strict in-order) |
| **Interrupts** | Yes | No (only HLT) |

But — and this is the key insight — **the logical behavior is identical**. Your simulator runs the same ISA, produces the same results, demonstrates the same 5-stage datapath. It's just slower.

---

## How It Integrates With the Rest of Your Project

The simulator is the **final stage** of your pipeline:

```
.asm  →  assembler.py  →  .hex  →  cpu_simulator.py  →  cycle-by-cycle trace
                                              ↓
                                    "Look, here's the datapath
                                     running live!"
```

It's also called by the full-stack pipeline:

```bash
python3 run_full_stack.py programs/add_demo.vm --summary
# internally calls:
#   vm_translator.py → assembler.py → cpu_simulator.py
```

---

## The Bigger Picture — Why This Matters

A CPU simulator is **the bridge between your code and your understanding**. When you write `ADD R1, R2, R3` and run it, you see:

- **The instruction fetched** from memory (PC→RAM)
- **The opcode decoded** into control signals
- **The ALU doing real Boolean math** (XOR for sum, AND for carry)
- **The result written back** to the register file on the clock edge

Without a simulator, assembly is abstract text. **With** a simulator, every instruction becomes a **visible mechanical process**. That's why your project is strong for a viva — you're not just saying "I know how a CPU works", you're **showing** it.

---

## The Code Structure at a Glance

```python
class CPU:
    def __init__(self):
        self.memory = [0] * 256      # 256-byte unified memory (Von Neumann)
        self.regs = [0, 0, 0, 0]     # R0, R1, R2, R3 (8-bit each)
        self.pc = 0                  # Program counter
        self.cycle = 0               # Cycle counter
        self.halted = False          # Has HLT been executed?

    def load_hex(self, path):
        # Load .hex file into memory, reset PC to 0

    def step(self, verbose=True):
        # FETCH → DECODE → EXECUTE → MEMORY → WRITEBACK → PC UPDATE
        # Returns True if continuing, False if halted

    def run(self, delay=0, max_cycles=1000):
        # Loop: step until HLT or max cycles
        # delay: seconds to pause between cycles (for demos)

    def _print_datapath(self, ...):
        # Pretty-print the cycle's full state
```

The **CPU class** is your entire CPU. `step()` is one clock cycle. `run()` is the main execution loop. `_print_datapath()` is your visualization.

---

## TL;DR

Your CPU simulator is:

- **A software CPU** that runs your custom 8-bit ISA
- **Single-cycle** with **CPI = 1** (one instruction = one cycle)
- **Models all 5 stages**: Fetch → Decode → Execute → Memory → Writeback
- **Prints the datapath live** every cycle — the unique feature that makes your viva demo strong
- **Supports all 12 instructions** (HLT, LDI, ADD, SUB, AND, OR, NOT, LW, SW, BEQ, JMP, BGT)
- **Has a delay parameter** so you can watch each cycle happen at human-readable speed

It sits at the end of your pipeline: `.asm → assembler → .hex → simulator → live trace`. It's the **proof** that everything in your project actually works.
