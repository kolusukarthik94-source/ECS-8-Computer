# 📐 ECS-8 Instruction Set Architecture (ISA) Specification

## 📘 Overview

The ECS-8 is a simple 8-bit CPU with a 16-bit fixed-length instruction format. It is MIPS-inspired but heavily simplified for educational purposes to cover Boolean algebra, combinational/sequential logic, Von Neumann architecture, machine language, and control flow.

**Key Design Choices (with rationale):**
- **8-bit data path**: All registers, ALU, memory data are 8 bits wide. This keeps the design small and verifiable.
- **16-bit instructions**: Allows rich immediate values (8-bit) and multiple register fields while keeping memory byte-addressed.
- **4 general-purpose registers** (R0–R3): Enough for simple programs (Fibonacci, prime checker) without complex register allocation. R0 is conventional zero register but writable for simplicity.
- **Von Neumann architecture**: Single unified memory for instructions and data (256 bytes total). Instructions are 2 bytes each.
- **Single-cycle datapath**: Every instruction completes in exactly 1 clock cycle (CPI=1). This simplifies control unit and makes the simulator's trace easy to follow.
- **Memory map**:
  - 0x00–0x3F (0-63): Program area (instructions). Writing here is allowed in sim but warned.
  - 0x40–0x7F (64-127): Data RAM.
  - 0x80–0xFF (128-255): Stack / I/O / future expansion (not used in base project).
- **No interrupts, no privileged mode**: Purely educational.

## 🧮 Registers

- R0, R1, R2, R3 (8-bit each, unsigned by default; signed interpretation for branches when needed).
- PC: 8-bit Program Counter (byte address, always even in normal execution).
- No dedicated status register; flags (Zero, Sign) computed on-the-fly in ALU and used for branches.

## 💾 Memory

- 256 bytes (address 0x00 to 0xFF).
- Byte-addressable.
- Instructions stored as two consecutive bytes (little-endian for 16-bit value: low byte first).
- When loading programs, assembler produces a flat byte stream.

## 🧩 Instruction Format

All instructions are 16 bits (2 bytes).

**Bit layout:**
```
15 14 13 12 | 11 10 | 9 8 | 7 6 5 4 3 2 1 0
   Opcode   |  Rd   | Rs1 |      Field/Imm8 / Rs2
```

- **Opcode**: 4 bits (0–15)
- **Rd / Rt**: 2 bits (destination or source for store)
- **Rs1 / Rs**: 2 bits (source 1 or base)
- **Field**: 8 bits. Interpreted differently by instruction type.

### ➕ R-Type (ALU register-register)

Used for ADD, SUB, AND, OR.
- Rd = result destination
- Rs1 = first operand
- Rs2 = second operand (encoded in bits [7:6] of the 8-bit field; upper 6 bits must be 0)
- Example encoding: bits [7:6] = Rs2, [5:0]=000000

### ⚡ I-Type (Immediate / Memory / Branch)

Used for LDI, LW, SW, BEQ, BGT, JMP, NOT (NOT uses I but ignores some fields).
- Rd/Rt or Rs1/Rs2 fields as appropriate
- Imm8 / Offset: signed or unsigned 8-bit value (sign-extend for branches and offsets)

## 📋 Instruction Set

| Opcode (binary) | Mnemonic | Type | Syntax                  | Operation                                                                 | Flags Affected |
|-----------------|----------|------|-------------------------|---------------------------------------------------------------------------|----------------|
| 0000            | HLT      | -    | HLT                     | Stop execution (simulator exits loop)                                     | None           |
| 0001            | LDI      | I    | LDI Rd, Imm8            | Rd ← Imm8 (zero-extended)                                                 | None           |
| 0010            | ADD      | R    | ADD Rd, Rs1, Rs2        | Rd ← (Rs1 + Rs2) & 0xFF                                                   | Z, S           |
| 0011            | SUB      | R    | SUB Rd, Rs1, Rs2        | Rd ← (Rs1 - Rs2) & 0xFF (two's complement subtraction via addition)       | Z, S           |
| 0100            | AND      | R    | AND Rd, Rs1, Rs2        | Rd ← Rs1 & Rs2                                                            | Z, S           |
| 0101            | OR       | R    | OR  Rd, Rs1, Rs2        | Rd ← Rs1 \| Rs2                                                           | Z, S           |
| 0110            | NOT      | I    | NOT Rd, Rs1             | Rd ← (~Rs1) & 0xFF                                                        | Z, S           |
| 0111            | LW       | I    | LW  Rd, Rs, Imm8        | addr ← (Rs + Imm8) & 0xFF; Rd ← memory[addr]                              | None           |
| 1000            | SW       | I    | SW  Rt, Rs, Imm8        | addr ← (Rs + Imm8) & 0xFF; memory[addr] ← Rt                              | None           |
| 1001            | BEQ      | I    | BEQ Rs1, Rs2, Offset    | if (Rs1 == Rs2) PC ← (PC + 2 + sign_extend(Offset)) & 0xFF                | None           |
| 1010            | JMP      | I    | JMP Imm8                | PC ← Imm8 (absolute jump)                                                 | None           |
| 1011            | BGT      | I    | BGT Rs1, Rs2, Offset    | if (Rs1 > Rs2)  (unsigned compare) PC ← (PC + 2 + sign_extend(Offset)) & 0xFF | None      |

**Notes on encoding:**
- For R-type instructions, the 8-bit field is: bits[7:6] = Rs2, bits[5:0] = 000000. Assembler must enforce this.
- For I-type, the 8-bit field is the immediate/offset directly.
- For NOT: treated as I-type with Rd in [11:10], Rs1 in [9:8], Imm ignored (or 0).
- For JMP: Rd and Rs1 fields ignored (set to 00).
- For SW: The "Rd" field (bits 11:10) holds the register whose value is to be stored (Rt).
- Branch offsets are in **bytes** (not words). Sign-extend the 8-bit offset (treat as signed -128 to +127).
- All arithmetic wraps around modulo 256 (8-bit).

## 🎛️ Control Signals (for Datapath)

The control unit decodes opcode and produces:
- RegWrite: 1 for LDI, ALU ops, NOT, LW
- ALUSrc: 1 for LDI, LW, SW, branches (use imm), 0 for R-type (use rs2)
- ALUOp: 3-bit code selecting ADD, SUB, AND, OR, NOT, PASS (for LW/SW)
- MemRead: 1 for LW
- MemWrite: 1 for SW
- Branch: 1 for BEQ/BGT
- Jump: 1 for JMP
- PCSrc: select for next PC (PC+2, branch target, jump target)

In the simulator, these are computed explicitly and printed for educational value.

## ⚙️ ALU Operations & Flags

ALU always computes result and two flags:
- Zero (Z): result == 0
- Sign (S): (result & 0x80) != 0   (MSB set → negative in two's complement)

For SUB: implemented as Rs1 + (~Rs2 + 1) internally, but in Python we use direct subtraction then & 0xFF.

## 🔢 Example Instruction Encodings (hand-calculated)

Assume registers R0=0, R1=1, R2=2, R3=3.

1. `LDI R1, 5`
   - Opcode 0001, Rd=01 (R1), Rs1=00, Imm=00000101
   - Binary: 0001 01 00 00000101 = 0x1405
   - Bytes (little-endian): 05 14

2. `ADD R1, R2, R3`
   - Opcode 0010, Rd=01, Rs1=10 (R2), Rs2=11 (R3) → field = 0b11 000000 = 0xC0
   - Binary: 0010 01 10 11000000 = 0x26C0
   - Bytes: C0 26

3. `BEQ R1, R0, -4` (example backward branch)
   - Opcode 1001, Rs1=01, Rs2=00, Offset=-4 (0xFC signed)
   - Binary: 1001 01 00 11111100 = 0x94FC
   - Bytes: FC 94

## 🧾 Assembler Directives / Syntax

- Labels: `LOOP:`
- Comments: `; comment`
- Numbers: decimal or 0x hex
- Case insensitive mnemonics and regs (but use uppercase in examples)

## 🛑 HLT Behavior

The simulator runs until HLT is fetched or a maximum cycle limit. HLT does not write registers or memory.

## 🔭 Future Extensions (not implemented)

- More registers
- Shift instructions
- Subroutine call/return (JAL/RET)
- I/O ports at high memory

This ISA is locked after Day 1. All tools (assembler, simulator, VM translator) must conform to this specification exactly.
