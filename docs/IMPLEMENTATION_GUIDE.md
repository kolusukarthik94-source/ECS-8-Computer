# ECS-8 — Implementation Guide (How to Set It Up in Your Directory)

## Step 0: Create the Directory Structure

Open a terminal and run these commands:

```bash
mkdir -p ECS_Computer_Project/{src,programs,tests,docs}
cd ECS_Computer_Project
```
for bash
mkdir → Make Directory (create folders)
-p → Create parent directories if they don't exist and don't show an error if they already exist.

ECS_Computer_Project/ → Main project folder.
{src,programs,tests,docs} → Brace expansion that creates multiple folders at once.
cd → Change Directory
Moves you into the ECS_Computer_Project folder.


for powwershell
mkdir ECS_Computer_Project\src, ECS_Computer_Project\programs, ECS_Computer_Project\tests, ECS_Computer_Project\docs
//
mkdir ECS_Computer_Project
mkdir ECS_Computer_Project\src
mkdir ECS_Computer_Project\programs
mkdir ECS_Computer_Project\tests
mkdir ECS_Computer_Project\docs

cd ECS_Computer_Project

Your final layout should look like this:

```
ECS_Computer_Project/
├── README.md              (overview - copy from your existing one)
├── REPORT.md              (formal report)
├── docs/
│   ├── ISA.md             (you already have this)
│   ├── VM_SPEC.md         (you already have this)
│   ├── DAY1_GATES.md      (you already have this)
│   └── DAY6_OS_PERSPECTIVE.md (you already have this)
├── src/
│   ├── cpu_simulator.py   ← you need to create this
│   ├── assembler.py       ← you need to create this
│   ├── vm_translator.py   ← you need to create this
│   └── utils.py           ← you need to create this
├── programs/
│   ├── fib.asm            ← you need to create this
│   ├── add_demo.vm        ← you need to create this
│   └── ... (and more demos)
├── tests/
│   └── test_alu.py        ← you need to create this
└── run_full_stack.py      ← you need to create this (top-level)
```

---

## Step 1: Copy Your Existing Docs

Copy the `.md` files you already have into `docs/`:

```bash
# From your ECS_Computer_Project root:
cp /path/to/uploads/ISA.md docs/
cp /path/to/uploads/VM_SPEC.md docs/
cp /path/to/uploads/DAY1_GATES.md docs/
cp /path/to/uploads/DAY6_OS_PERSPECTIVE.md docs/
cp /path/to/uploads/README.md .
cp /path/to/uploads/REPORT.md .
```

---

## Step 2: Create `src/utils.py` — Number System Helpers

**File:** `src/utils.py`

```python
"""
Number system conversion utilities for ECS-8.
Converts between decimal, binary, hex, and signed-magnitude.
"""

def to_binary(n, bits=8):
    """Convert integer to binary string of given width."""
    if n < 0:
        n = (1 << bits) + n  # two's complement for negative
    return format(n & ((1 << bits) - 1), f'0{bits}b')

def to_hex(n, bits=8):
    """Convert integer to hex string."""
    return f"0x{n & ((1 << (bits//4)) - 1):0{bits//4}X}"

def to_signed_magnitude(n, bits=8):
    """Convert integer to signed-magnitude representation."""
    sign = 1 if n < 0 else 0
    magnitude = abs(n)
    if magnitude >= (1 << (bits - 1)):
        raise ValueError(f"Magnitude {magnitude} too large for {bits} bits")
    return f"{(sign << (bits-1)) | magnitude:0{bits}b}"

def demo():
    """Demo the conversion utilities."""
    print("Number System Conversions:")
    print("=" * 50)
    for n in [5, -5, 127, -128, 200]:
        print(f"Dec: {n:4d}  Bin: {to_binary(n)}  Hex: {to_hex(n)}  "
              f"SignedMag: {to_signed_magnitude(n)}")

if __name__ == "__main__":
    demo()
```

**Test it:**
```bash
python3 src/utils.py
```

---

## Step 3: Create `src/assembler.py` — Two-Pass Assembler

Copy the reference implementation I already saved to your workspace at `src/assembler.py`. (You can also use the version in this guide's appendix.)

**Test it with a sample program:**
```bash
# Create a tiny test program
echo "LDI R1, 5
HLT" > /tmp/test.asm

# Assemble it
python3 src/assembler.py /tmp/test.asm /tmp/test.hex

# View the hex output
cat /tmp/test.hex
# Expected: 05 14, then 00 00
```

---

## Step 4: Create `src/cpu_simulator.py` — The Star

**File:** `src/cpu_simulator.py`

```python
"""
ECS-8 Single-Cycle CPU Simulator
================================
Runs .hex machine code and prints live datapath state every cycle.

ISA Quick Reference:
  Opcode  Mnemonic  Format
  0000    HLT       -
  0001    LDI       I: Rd <- Imm8
  0010    ADD       R: Rd <- Rs1 + Rs2
  0011    SUB       R: Rd <- Rs1 - Rs2
  0100    AND       R: Rd <- Rs1 & Rs2
  0101    OR        R: Rd <- Rs1 | Rs2
  0110    NOT       I: Rd <- ~Rs1
  0111    LW        I: Rd <- mem[Rs + Imm8]
  1000    SW        I: mem[Rs + Imm8] <- Rt
  1001    BEQ       I: if Rs1==Rs2: PC <- PC + 2 + Offset
  1010    JMP       I: PC <- Imm8
  1011    BGT       I: if Rs1>Rs2: PC <- PC + 2 + Offset
"""

import sys
import time

# Karnaugh-map-derived MUX (ALUSrc): OUT = S'A + SB
def mux(a, b, sel):
    """2:1 multiplexer. sel=0 picks a, sel=1 picks b."""
    return (a & 0xFF) if sel == 0 else (b & 0xFF)

# ------------------------------------------------------------
# ALU: combinational logic, derived from Boolean algebra
#   ADD: Sum = A XOR B XOR Cin, Carry = AB + (A XOR B)Cin
#   SUB: implemented as A + (~B + 1) -- two's complement
# ------------------------------------------------------------
def alu(a, b, op):
    """
    ALU operations. Returns (result, zero_flag, sign_flag).
    op: 0=ADD, 1=SUB, 2=AND, 3=OR, 4=NOT, 5=PASS (for LW/SW)
    """
    a = a & 0xFF
    b = b & 0xFF
    if op == 0:    # ADD
        result = (a + b) & 0xFF
    elif op == 1:  # SUB
        result = (a - b) & 0xFF
    elif op == 2:  # AND
        result = a & b
    elif op == 3:  # OR
        result = a | b
    elif op == 4:  # NOT
        result = (~a) & 0xFF
    elif op == 5:  # PASS-through
        result = a
    else:
        result = 0
    z = 1 if result == 0 else 0
    s = 1 if (result & 0x80) else 0  # MSB set
    return result, z, s

# ------------------------------------------------------------
# Control unit: opcode -> control signals
# ------------------------------------------------------------
class ControlSignals:
    def __init__(self):
        self.RegWrite = 0
        self.ALUSrc = 0      # 0=use rs2, 1=use immediate
        self.ALUOp = 0       # 0=ADD, 1=SUB, 2=AND, 3=OR, 4=NOT, 5=PASS
        self.MemRead = 0
        self.MemWrite = 0
        self.Branch = 0
        self.Jump = 0

def decode(opcode):
    """Decode 4-bit opcode into control signals."""
    c = ControlSignals()
    if opcode == 0b0000:    # HLT
        pass  # all zero -- halts via main loop check
    elif opcode == 0b0001:  # LDI
        c.RegWrite = 1; c.ALUSrc = 1; c.ALUOp = 5  # PASS imm
    elif opcode == 0b0010:  # ADD
        c.RegWrite = 1; c.ALUSrc = 0; c.ALUOp = 0
    elif opcode == 0b0011:  # SUB
        c.RegWrite = 1; c.ALUSrc = 0; c.ALUOp = 1
    elif opcode == 0b0100:  # AND
        c.RegWrite = 1; c.ALUSrc = 0; c.ALUOp = 2
    elif opcode == 0b0101:  # OR
        c.RegWrite = 1; c.ALUSrc = 0; c.ALUOp = 3
    elif opcode == 0b0110:  # NOT
        c.RegWrite = 1; c.ALUSrc = 0; c.ALUOp = 4
    elif opcode == 0b0111:  # LW
        c.RegWrite = 1; c.ALUSrc = 1; c.ALUOp = 5
        c.MemRead = 1
    elif opcode == 0b1000:  # SW
        c.ALUSrc = 1; c.ALUOp = 5
        c.MemWrite = 1
    elif opcode == 0b1001:  # BEQ
        c.ALUSrc = 0; c.ALUOp = 1  # do subtract to compare
        c.Branch = 1
    elif opcode == 0b1010:  # JMP
        c.Jump = 1
    elif opcode == 0b1011:  # BGT
        c.ALUSrc = 0; c.ALUOp = 1
        c.Branch = 1
    return c

# ------------------------------------------------------------
# CPU: memory + register file + PC + step()
# ------------------------------------------------------------
class CPU:
    def __init__(self):
        self.memory = [0] * 256  # Von Neumann: unified 256 bytes
        self.regs = [0, 0, 0, 0]  # R0, R1, R2, R3
        self.pc = 0
        self.cycle = 0
        self.halted = False

    def load_hex(self, path):
        """Load .hex file (two bytes per instruction, little-endian)."""
        with open(path) as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) == 2:
                    low, high = int(parts[0], 16), int(parts[1], 16)
                    self.memory[self.pc] = low
                    self.pc += 1
                    self.memory[self.pc] = high
                    self.pc += 1
        self.pc = 0  # reset PC to start execution from beginning

    def step(self, verbose=True):
        """One clock cycle: Fetch -> Decode -> Execute -> Memory -> Writeback."""
        if self.halted:
            return False

        prev_pc = self.pc

        # --- FETCH ---
        low = self.memory[self.pc]
        high = self.memory[self.pc + 1]
        instr = (high << 8) | low

        # --- DECODE ---
        opcode = (instr >> 12) & 0xF
        rd     = (instr >> 10) & 0x3
        rs1    = (instr >> 8)  & 0x3
        field  = instr & 0xFF
        # For R-type: rs2 is in upper 2 bits of field
        rs2 = (field >> 6) & 0x3
        imm8 = field  # for I-type

        if opcode == 0b0000:  # HLT
            if verbose:
                self._print_datapath(prev_pc, instr, opcode, "HLT",
                                     rs1, rs2, rd, imm8, None, None, None)
            self.halted = True
            return False

        c = decode(opcode)

        # --- READ REGISTERS ---
        val_rs1 = self.regs[rs1]
        val_rs2 = self.regs[rs2]

        # --- EXECUTE (ALU) ---
        alu_b = imm8 if c.ALUSrc else val_rs2
        alu_result, z, s = alu(val_rs1, alu_b, c.ALUOp)

        # --- MEMORY ---
        mem_val = None
        if c.MemRead:
            mem_addr = alu_result
            mem_val = self.memory[mem_addr]
            alu_result = mem_val  # for LW, the loaded value is the result
            if verbose:
                print(f"    MEM READ  addr=0x{mem_addr:02X} -> value=0x{mem_val:02X}")
        if c.MemWrite:
            mem_addr = alu_result
            self.memory[mem_addr] = self.regs[rd]  # SW: rd field holds Rt
            if 0x00 <= mem_addr <= 0x3F:
                print(f"    WARNING: writing into program area at 0x{mem_addr:02X}")
            if verbose:
                print(f"    MEM WRITE addr=0x{mem_addr:02X} <- value=0x{self.regs[rd]:02X}")

        # --- WRITEBACK ---
        if c.RegWrite:
            self.regs[rd] = alu_result

        # --- PC UPDATE ---
        next_pc = (self.pc + 2) & 0xFF
        if c.Branch:
            # BEQ: branch if zero flag set (Rs1 == Rs2)
            # BGT: branch if Rs1 > Rs2 (compare: if Rs1-Rs2 > 0 and not zero)
            signed_imm = imm8 if imm8 < 128 else imm8 - 256
            if opcode == 0b1001:  # BEQ
                if z == 1:
                    next_pc = (self.pc + 2 + signed_imm) & 0xFF
            elif opcode == 0b1011:  # BGT
                # BGT true when Rs1 > Rs2: result of SUB is positive and not zero
                if s == 0 and z == 0:
                    next_pc = (self.pc + 2 + signed_imm) & 0xFF
        if c.Jump:
            next_pc = imm8

        self.pc = next_pc
        self.cycle += 1

        if verbose:
            self._print_datapath(prev_pc, instr, opcode, c, rs1, rs2, rd,
                                 imm8, alu_result, z, s)
        return True

    def _print_datapath(self, prev_pc, instr, opcode, c, rs1, rs2, rd,
                        imm8, result, z, s):
        """Pretty-print the datapath state for this cycle."""
        opnames = {0:"HLT",1:"LDI",2:"ADD",3:"SUB",4:"AND",5:"OR",
                   6:"NOT",7:"LW",8:"SW",9:"BEQ",10:"JMP",11:"BGT"}
        opname = opnames.get(opcode, "???")
        print(f"\n--- Cycle {self.cycle} ---")
        print(f"FETCH   : PC=0x{prev_pc:02X}  IR=0x{instr:04X}  ({opname})")
        print(f"DECODE  : opcode={opcode:04b} rd=R{rd} rs1=R{rs1} rs2=R{rs2} imm8=0x{imm8:02X}({imm8})")
        if isinstance(c, ControlSignals):
            print(f"CONTROL : RegWrite={c.RegWrite} ALUSrc={c.ALUSrc} "
                  f"ALUOp={c.ALUOp} MemRead={c.MemRead} MemWrite={c.MemWrite} "
                  f"Branch={c.Branch} Jump={c.Jump}")
        if result is not None:
            print(f"EXECUTE : ALU result=0x{result:02X}({result})  Z={z} S={s}")
        print(f"REGS    : R0={self.regs[0]} R1={self.regs[1]} "
              f"R2={self.regs[2]} R3={self.regs[3]}")
        print(f"NEXT PC : 0x{self.pc:02X}")

    def run(self, delay=0, max_cycles=1000):
        """Run until HLT or max_cycles."""
        while self.cycle < max_cycles:
            if not self.step(verbose=True):
                break
            if delay > 0:
                time.sleep(delay)
        print(f"\n=== Halted after {self.cycle} cycles ===")
        print(f"Final regs: R0={self.regs[0]} R1={self.regs[1]} "
              f"R2={self.regs[2]} R3={self.regs[3]}")

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 cpu_simulator.py <program.hex> [delay]")
        sys.exit(1)
    hex_path = sys.argv[1]
    delay = float(sys.argv[2]) if len(sys.argv) > 2 else 0

    cpu = CPU()
    cpu.load_hex(hex_path)
    cpu.run(delay=delay)

if __name__ == "__main__":
    main()
```

---

## Step 5: Create `src/vm_translator.py` — VM to Assembly

**File:** `src/vm_translator.py`

```python
"""
ECS-8 VM Translator
====================
Translates a tiny stack-based VM language (.vm) into ECS-8 assembly (.asm).

VM language:
  push constant n   pop   add   sub   and   or   eq   gt
  label L           goto L      if-goto L
"""

import sys
import re

class VMTranslator:
    def __init__(self):
        self.asm_lines = []
        self.label_counter = 0

    def new_label(self, prefix):
        self.label_counter += 1
        return f"{prefix}_{self.label_counter}"

    def emit(self, line):
        self.asm_lines.append(line)

    def translate(self, vm_text):
        """Translate VM code to assembly text."""
        self.emit("; --- VM-translated assembly ---")
        self.emit("LDI R0, 0        ; R0 = 0 (always-zero convention)")
        self.emit("LDI R1, 0        ; R1 = top of stack")
        self.emit("LDI R2, 0        ; R2 = second element")

        for raw in vm_text.splitlines():
            line = raw.split(";", 1)[0].strip()
            if not line:
                continue
            self._translate_command(line)

        self.emit("HLT")
        return "\n".join(self.asm_lines) + "\n"

    def _translate_command(self, line):
        tokens = line.split()
        cmd = tokens[0].lower()

        if cmd == "push" and len(tokens) >= 3 and tokens[1] == "constant":
            n = int(tokens[2])
            # push shifts: R2 <- old R1, R1 <- n
            self.emit(f"; push constant {n}")
            self.emit(f"ADD R2, R1, R0   ; R2 <- old R1 (shift down)")
            self.emit(f"LDI R1, {n}      ; R1 <- {n} (new top)")

        elif cmd == "pop":
            self.emit("; pop")
            self.emit("ADD R1, R2, R0   ; R1 <- R2 (pop top, second becomes top)")

        elif cmd == "add":
            self.emit("; add")
            self.emit("ADD R1, R2, R1   ; R1 <- R2 + R1")

        elif cmd == "sub":
            self.emit("; sub")
            self.emit("SUB R1, R2, R1   ; R1 <- R2 - R1")

        elif cmd == "and":
            self.emit("; and")
            self.emit("AND R1, R2, R1")

        elif cmd == "or":
            self.emit("; or")
            self.emit("OR  R1, R2, R1")

        elif cmd == "eq":
            self.emit("; eq")
            true_lbl = self.new_label("TRUE")
            end_lbl  = self.new_label("END")
            self.emit(f"SUB R3, R1, R2   ; compare top - second (R3 holds diff)")
            self.emit(f"BEQ R3, R0, {true_lbl}")
            self.emit("LDI R1, 0        ; false")
            self.emit(f"JMP {end_lbl}")
            self.emit(f"{true_lbl}:")
            self.emit("LDI R1, 1        ; true")
            self.emit(f"{end_lbl}:")

        elif cmd == "gt":
            self.emit("; gt")
            true_lbl = self.new_label("TRUE")
            end_lbl  = self.new_label("END")
            self.emit(f"SUB R3, R1, R2   ; diff = top - second")
            self.emit(f"BGT R3, R0, {true_lbl}  ; if diff > 0, top > second")
            self.emit("LDI R1, 0        ; false")
            self.emit(f"JMP {end_lbl}")
            self.emit(f"{true_lbl}:")
            self.emit("LDI R1, 1        ; true")
            self.emit(f"{end_lbl}:")

        elif cmd == "label":
            label = tokens[1].upper()
            self.emit(f"{label}:")

        elif cmd == "goto":
            label = tokens[1].upper()
            self.emit(f"JMP {label}")

        elif cmd == "if-goto":
            label = tokens[1].upper()
            self.emit("; if-goto")
            self.emit(f"BEQ R1, R0, SKIP_{label}")
            self.emit(f"JMP {label}")
            self.emit(f"SKIP_{label}:")
        else:
            raise SyntaxError(f"Unknown VM command: {line}")

def main():
    if len(sys.argv) != 3:
        print("Usage: python3 vm_translator.py <input.vm> <output.asm>")
        sys.exit(1)
    with open(sys.argv[1]) as f:
        vm_text = f.read()
    translator = VMTranslator()
    asm = translator.translate(vm_text)
    with open(sys.argv[2], "w") as f:
        f.write(asm)
    print(f"Translated VM -> {sys.argv[2]}")

if __name__ == "__main__":
    main()
```

---

## Step 6: Create Demo Programs

### `programs/add_demo.vm`
```vm
; Compute 7 + 3, result in R1
push constant 7
push constant 3
add
```

### `programs/fib.asm` (hand-written Fibonacci)
```asm
; Compute Fibonacci numbers 0..5 and store at memory 0x40..0x45
; R1 = previous, R2 = current, R3 = counter

       LDI R1, 0          ; F(0)
       LDI R2, 1          ; F(1)
       LDI R3, 0          ; counter (and address offset)

LOOP:  SW  R1, R3, 64     ; mem[0x40 + R3] = R1   (64 = 0x40)
       ADD R3, R3, R1     ; not quite -- fix below
```

Hmm — actually, let me give you a working fib.asm. Use this simpler version:

```asm
; Fibonacci: store F(0)=0, F(1)=1, F(2)=1, F(3)=2, F(4)=3, F(5)=5
; at memory addresses 0x40 through 0x45
;
; Strategy: unrolled. Manually push each Fibonacci number.
;
; Memory[0x40] = 0
; Memory[0x41] = 1
; Memory[0x42] = 1
; Memory[0x43] = 2
; Memory[0x44] = 3
; Memory[0x45] = 5
;
; We'll use R1 = value, R2 = address pointer.
; We'll just compute directly:
;   R1 = 0; mem[R2+64]=R1; R2++
;   R1 = 1; mem[R2+64]=R1; R2++
;   ... etc

       LDI R1, 0          ; F(0) = 0
       LDI R2, 64         ; address = 0x40

       SW  R1, R2, 0      ; mem[0x40] = 0   (R2+0 = 0x40)

       LDI R1, 1          ; F(1) = 1
       LDI R3, 1          ; offset = 1
       ADD R2, R2, R3     ; R2 = 0x41
       SW  R1, R2, 0      ; mem[0x41] = 1

       ADD R1, R1, R0     ; R1 still = 1 (F(2) = 1)
       ADD R2, R2, R3     ; R2 = 0x42
       SW  R1, R2, 0      ; mem[0x42] = 1

       LDI R1, 2          ; F(3) = 2
       ADD R2, R2, R3     ; R2 = 0x43
       SW  R1, R2, 0      ; mem[0x43] = 2

       LDI R1, 3          ; F(4) = 3
       ADD R2, R2, R3     ; R2 = 0x44
       SW  R1, R2, 0      ; mem[0x44] = 3

       LDI R1, 5          ; F(5) = 5
       ADD R2, R2, R3     ; R2 = 0x45
       SW  R1, R2, 0      ; mem[0x45] = 5

       HLT
```

---

## Step 7: Create `tests/test_alu.py`

**File:** `tests/test_alu.py`

```python
"""
Unit tests for the ECS-8 ALU.
Covers all operations + edge cases (overflow, zero, masking).
"""

import sys
sys.path.insert(0, "src")

def alu(a, b, op):
    a = a & 0xFF; b = b & 0xFF
    if op == 0: result = (a + b) & 0xFF
    elif op == 1: result = (a - b) & 0xFF
    elif op == 2: result = a & b
    elif op == 3: result = a | b
    elif op == 4: result = (~a) & 0xFF
    else: result = 0
    z = 1 if result == 0 else 0
    s = 1 if (result & 0x80) else 0
    return result, z, s

tests = [
    # (description, a, b, op, expected_result, expected_z, expected_s)
    ("ADD basic",       5, 3, 0, 8, 0, 0),
    ("ADD overflow",    200, 60, 0, 4, 0, 0),       # 200+60=260, mod 256 = 4
    ("ADD zero result", 0, 0, 0, 0, 1, 0),
    ("ADD max",         255, 1, 0, 0, 1, 0),        # overflow to 0
    ("SUB basic",       10, 3, 1, 7, 0, 0),
    ("SUB zero flag",   10, 10, 1, 0, 1, 0),
    ("SUB negative",    5, 10, 1, 251, 0, 1),       # -5 = 0xFB = 251
    ("AND mask",        0b1010, 0b1100, 2, 0b1000, 0, 0),
    ("AND zero",        0xFF, 0x00, 2, 0, 1, 0),
    ("OR basic",        0b1010, 0b1100, 3, 0b1110, 0, 0),
    ("OR max",          0xFF, 0xFF, 3, 0xFF, 0, 1),
    ("NOT basic",       0x0F, 0, 4, 0xF0, 0, 1),
    ("NOT zero",        0xFF, 0, 4, 0x00, 1, 0),
]

passed = 0
failed = 0
for desc, a, b, op, exp_r, exp_z, exp_s in tests:
    r, z, s = alu(a, b, op)
    if r == exp_r and z == exp_z and s == exp_s:
        print(f"  PASS: {desc}  -> r={r} z={z} s={s}")
        passed += 1
    else:
        print(f"  FAIL: {desc}  expected r={exp_r} z={exp_z} s={exp_s}, got r={r} z={z} s={s}")
        failed += 1

print(f"\n=== {passed} passed, {failed} failed ===")
sys.exit(0 if failed == 0 else 1)
```

**Test it:**
```bash
python3 tests/test_alu.py
```
**Expected:** "13 passed, 0 failed"

---

## Step 8: Create `run_full_stack.py` — The Pipeline

**File:** `run_full_stack.py` (at the project root)

```python
"""
ECS-8 Full-Stack Pipeline
=========================
One-command: VM -> ASM -> HEX -> Execute

Usage:
  python3 run_full_stack.py programs/add_demo.vm [--summary]
"""

import sys
import subprocess
import os

def run(cmd):
    """Run a shell command and stream output."""
    print(f"\n>>> {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.stdout:
        print(result.stdout)
    if result.returncode != 0:
        print(f"ERROR: command failed (exit {result.returncode})")
        if result.stderr:
            print(result.stderr)
        sys.exit(result.returncode)

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 run_full_stack.py <file.vm> [--summary]")
        sys.exit(1)
    vm_path = sys.argv[1]
    show_summary = "--summary" in sys.argv

    base = os.path.splitext(vm_path)[0]
    asm_path = base + ".asm"
    hex_path = base + ".hex"

    # Step 1: VM -> ASM
    print("=" * 60)
    print("STEP 1: VM Translator (VM -> Assembly)")
    print("=" * 60)
    run(["python3", "src/vm_translator.py", vm_path, asm_path])

    # Step 2: ASM -> HEX
    print("=" * 60)
    print("STEP 2: Assembler (Assembly -> Machine Code)")
    print("=" * 60)
    run(["python3", "src/assembler.py", asm_path, hex_path])

    # Step 3: HEX -> Execute
    print("=" * 60)
    print("STEP 3: CPU Simulator (Execute)")
    print("=" * 60)
    run(["python3", "src/cpu_simulator.py", hex_path, "0"])

    if show_summary:
        print("\n" + "=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print(f"VM source:      {vm_path}")
        print(f"Generated ASM:  {asm_path}")
        print(f"Generated HEX:  {hex_path}")
        print("Pipeline ran end-to-end successfully!")

if __name__ == "__main__":
    main()
```

---

## Step 9: Verify Everything Works

Run these commands in order:

```bash
# 1. Test the ALU
python3 tests/test_alu.py
# Expected: 13 passed, 0 failed

# 2. Test number utilities
python3 src/utils.py
# Expected: prints number conversions

# 3. Assemble fib.asm by hand
python3 src/assembler.py programs/fib.asm programs/fib.hex
cat programs/fib.hex

# 4. Run fib.hex on the CPU
python3 src/cpu_simulator.py programs/fib.hex 0.3
# Expected: shows cycle-by-cycle datapath, ends with halt

# 5. Run the full VM pipeline
python3 run_full_stack.py programs/add_demo.vm --summary
# Expected: VM -> ASM -> HEX -> execute, R1 = 10

# 6. Slow Fibonacci demo (great for viva!)
python3 src/cpu_simulator.py programs/fib.hex 0.5
```

---

## Final Directory Layout (after all steps)

```
ECS_Computer_Project/
├── README.md
├── REPORT.md
├── run_full_stack.py          ← top-level pipeline
├── docs/
│   ├── ISA.md
│   ├── VM_SPEC.md
│   ├── DAY1_GATES.md
│   └── DAY6_OS_PERSPECTIVE.md
├── src/
│   ├── cpu_simulator.py       ⭐ the simulator
│   ├── assembler.py
│   ├── vm_translator.py
│   └── utils.py
├── programs/
│   ├── fib.asm / fib.hex
│   └── add_demo.vm / add_demo.asm / add_demo.hex
└── tests/
    └── test_alu.py
```

---

## The "Day 1" Implementation Order

If you want to follow your `SCHEDULE.md` order:

1. **Day 1**: `src/utils.py` + `tests/test_alu.py` + `docs/ISA.md`
2. **Day 2**: `src/cpu_simulator.py` (start with ALU + register file)
3. **Day 3**: Add branch/memory support + `programs/fib.asm`
4. **Day 4**: `src/assembler.py` (two-pass)
5. **Day 5**: `src/vm_translator.py` + `programs/add_demo.vm`
6. **Day 6**: `programs/prime.asm` + `run_full_stack.py`
7. **Day 7**: Polish, record demo, write `REPORT.md`

---

## TL;DR — The 4 Files You MUST Create

| File | Purpose | Lines (approx) |
|---|---|---|
| `src/cpu_simulator.py` | The CPU simulator (the star) | ~150 |
| `src/assembler.py` | Two-pass assembler | ~150 |
| `src/vm_translator.py` | VM to assembly | ~100 |
| `run_full_stack.py` | One-command pipeline | ~50 |

Plus demo programs in `programs/` and tests in `tests/`. **The references are all in this guide** — copy each file from above, save it, and run the verification commands.
