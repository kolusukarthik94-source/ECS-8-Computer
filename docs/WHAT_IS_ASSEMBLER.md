# What Is an Assembler?

## Definition

An **assembler** is a program that translates **human-readable assembly language** (`.asm` files using mnemonics like `ADD`, `LDI`, `BEQ`) into **machine code** (binary/hex bytes that the CPU can actually execute).

Humans can't easily write `0x1405 0x26C0 0x94FC` — that's why we write `LDI R1, 5; ADD R1, R2, R3; BEQ ...`. The assembler bridges that gap.

---

## Why We Need It

| Layer | What humans write | What CPU executes |
|---|---|---|
| High-level (VM) | `push constant 7` | — |
| Assembly | `LDI R1, 7` ← **assembler's input** | — |
| Machine code | — | `0x1405` ← **assembler's output** |

The CPU has no idea what `LDI` means. It only understands raw 16-bit numbers. The assembler is the translator between **what programmers write** and **what hardware executes**.

---

## How YOUR Assembler Works (`src/assembler.py`)

You built a **two-pass assembler** — meaning it reads the `.asm` file twice. This is the classic and most important design pattern for assemblers.

### Why Two Passes?

Because of **labels and forward references**. Consider this code:

```asm
LDI R1, 5       ; address 0x00
BEQ R1, R0, END ; address 0x02 → jumps forward to a label not yet seen
LDI R2, 10      ; address 0x04
END:            ; address 0x06  ← defined LATER
HLT             ; address 0x06
```

When the assembler reaches `BEQ ... END`, it doesn't yet know where `END` is — that's 4 bytes later. If it tried to compute the branch offset on the first read, it would fail.

**Solution:** read the file twice.

---

### Pass 1 — Build the Symbol Table

Walk through every line, instruction by instruction:

- Assign each instruction a byte address (starting at 0, incrementing by 2 since each instruction is 16 bits = 2 bytes).
- When you see a label like `END:`, record its address in a dictionary (the **symbol table**).

```
Symbol table after Pass 1:
{
  "END":  0x06
}
```

Forward references are now fine because Pass 2 will use this table.

---

### Pass 2 — Generate Machine Code

Walk through again, this time encoding each instruction:

**1. For non-branch instructions** (`LDI`, `ADD`, `SUB`, `LW`, `SW`, `AND`, `OR`, `NOT`, `JMP`, `HLT`):

- Pack opcode, register fields, and immediate into a 16-bit value
- For R-type (ADD, SUB, AND, OR): the 8-bit field encodes Rs2 in its upper 2 bits + 6 zeros
- For I-type: the 8-bit field is the immediate directly

**2. For branch instructions** (`BEQ`, `BGT`):

- Look up the target label in the symbol table
- Compute the **PC-relative offset**:
  ```
  offset = target_address - (branch_instruction_address + 2)
  ```
- The `+2` is because the PC has already advanced past the branch instruction by the time it executes (each instruction is 2 bytes)
- **Sign-extend** the offset (treat as signed `-128` to `+127`) so backward branches work
- Pack opcode + registers + offset into 16 bits

**3. Output bytes** in **little-endian** order (low byte first, high byte second).

---

## Concrete Example from Your ISA

Take this line:

```asm
LDI R1, 5
```

Encoding it:

- Opcode = `0001` (LDI)
- Rd = `01` (R1)
- Rs1 = `00` (unused for LDI, but reserved)
- Imm8 = `00000101` (decimal 5)

Concatenated: `0001 01 00 00000101` = `0x1405`

Output bytes (little-endian): `05 14`

---

Take this branch:

```asm
BEQ R1, R0, END     ; at address 0x04, END is at 0x0A
```

- Opcode = `1001` (BEQ)
- Rs1 = `01` (R1), Rs2 = `00` (R0)
- Offset = `0x0A - (0x04 + 2) = 0x0A - 0x06 = 0x04`

Binary: `1001 01 00 00000100` = `0x9404`
Output bytes: `04 94`

For a **backward** branch:

```asm
LOOP:                ; at address 0x10
  ...
  BEQ R1, R0, LOOP    ; at address 0x04, LOOP at 0x10
```

- Offset = `0x10 - (0x04 + 2) = 0x0A`
- Binary: `1001 01 00 00001010` = `0x940A`

For a **negative** offset (jumping backwards):

```asm
  BEQ R1, R0, BACK   ; at address 0x10, BACK at 0x06
```

- Offset = `0x06 - (0x10 + 2) = -12 = 0xF4` (sign-extended)
- Binary: `1001 01 00 11110100` = `0x94F4`

---

## Error Handling

Your assembler doesn't just blindly translate — it catches mistakes with meaningful errors:

| Error | When it happens |
|---|---|
| `SyntaxError` | Unknown mnemonic like `FOO R1, R2` |
| `SymbolError` | Undefined label like `BEQ R1, R0, NONEXISTENT` |
| `ValueError` | Immediate out of 8-bit range like `LDI R1, 999` |

You have intentionally bad `.asm` files in `tests/bad_asm/` that prove each error type is caught. This demonstrates you understand **syntax analysis** from your compiler-theory syllabus.

---

## Where It Fits in Your ECS-8 Pipeline

```
┌──────────────────────────────────────────┐
│ .vm (VM code)                            │
└────────────────┬─────────────────────────┘
                 ↓ vm_translator.py
┌──────────────────────────────────────────┐
│ .asm (assembly)                          │ ← ASSEMBLER READS THIS
└────────────────┬─────────────────────────┘
                 ↓ assembler.py  ◀── YOU ARE HERE
┌──────────────────────────────────────────┐
│ .hex (machine code)                      │ ← ASSEMBLER WRITES THIS
└────────────────┬─────────────────────────┘
                 ↓ cpu_simulator.py
┌──────────────────────────────────────────┐
│ CPU executes cycle by cycle              │
└──────────────────────────────────────────┘
```

---

## How to Run It

```bash
# Translate fib.asm into fib.hex:
python3 src/assembler.py programs/fib.asm programs/fib.hex

# Then run the hex file on the CPU:
python3 src/cpu_simulator.py programs/fib.hex 0.4
```

---

## MIPS Comparison (from your syllabus notes)

Your assembler is for ECS-8 (4 registers, 16-bit instructions), but the principles are identical to a MIPS assembler:

| | ECS-8 (yours) | MIPS |
|---|---|---|
| Registers | R0–R3 (4 total) | `$t0–$t9` etc. (32 total) |
| Instruction size | 16 bits fixed | 32 bits fixed |
| ADD syntax | `ADD R1, R2, R3` | `add $t0, $t1, $t2` |
| Branch offset | `target - (here+2)` | `target - (here+4)` |
| Passes | 2 (symbol table, then emit) | 2 (same pattern) |

The two-pass approach is **universal** — every real assembler (GAS, NASM, MASM) uses it.

---

## TL;DR

An **assembler** is the translator that converts your readable assembly (`.asm`) into the raw 16-bit numbers (`.hex`) that your CPU can fetch and execute.

Your assembler is:

- **Two-pass** → handles forward references via a symbol table
- **PC-relative** → branch offsets computed relative to current PC
- **Sign-extended** → supports both forward and backward branches
- **Error-aware** → catches unknown mnemonics, undefined labels, bad immediates
- **Little-endian** → emits low byte first, high byte second

It's the bridge between human-written assembly and the binary your simulator can execute — and it sits exactly in the middle of your full-stack pipeline.
