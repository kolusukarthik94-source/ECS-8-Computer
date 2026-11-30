# ECS-8 Instruction Set — All 12 Instructions Explained

## The Encoding Format (Review)

Every instruction is **16 bits**, packed like this:

```
Bit positions:  15 14 13 12 | 11 10 | 9 8 | 7 6 5 4 3 2 1 0
Content:        Opcode      | Rd   | Rs1 |  Field (8 bits)
```

The **Field** is interpreted differently per instruction type:

- **R-type** (ADD, SUB, AND, OR): `bits[7:6] = Rs2`, `bits[5:0] = 000000`
- **I-type** (everything else): `bits[7:0] = Imm8` (immediate/offset)

---

## 1. HLT — Halt

**Opcode:** `0000`  
**Type:** Control  
**Format:** `HLT`

**What it does:** Stops the CPU. The simulator's main loop breaks; no more cycles execute.

**Encoding:** Any 16-bit value with opcode `0000` works (e.g., `0x0000`).

**Activates in hardware:** Nothing. The control unit simply signals the main loop to exit.

**Example:**
```asm
HLT            ; machine code: 0x0000
```

**Real-world analogy:** x86 `HLT`, ARM `WFI` (Wait For Interrupt).

---

## 2. LDI — Load Immediate

**Opcode:** `0001`  
**Type:** I-type  
**Format:** `LDI Rd, Imm8`  
**Operation:** `Rd ← Imm8` (zero-extended)

**What it does:** Loads a constant 8-bit value directly into a register. The "I" stands for **Immediate** (a value in the instruction itself, not from memory).

**Encoding:**

- `Rd` = which register (0–3)
- `Imm8` = the 8-bit value (0–255)

**Example:**
```asm
LDI R1, 5      ; R1 ← 5
               ; Binary: 0001 01 00 00000101 = 0x1405
               ; Bytes (little-endian): 05 14
```

```asm
LDI R2, 0x40   ; R2 ← 64
               ; Binary: 0001 10 00 01000000 = 0x1840
               ; Bytes: 40 18
```

**Activates in hardware:**

- `RegWrite = 1` (write to register)
- `ALUSrc = 1` (use immediate, not register)
- `ALUOp = ADD` (compute `R0 + imm = imm`, exploiting R0=0 convention)
- PC advances by 2

**Real-world analogy:** MIPS `addi $t0, $zero, 5` (load immediate using zero register).

---

## 3. ADD — Add Registers

**Opcode:** `0010`  
**Type:** R-type (register-register)  
**Format:** `ADD Rd, Rs1, Rs2`  
**Operation:** `Rd ← (Rs1 + Rs2) & 0xFF` (modulo 256)

**What it does:** Adds two registers, stores result in a third. Updates **Zero (Z)** and **Sign (S)** flags.

**Encoding:**

- `Rd` = destination register
- `Rs1` = first source
- `Rs2` = packed in upper 2 bits of field; lower 6 bits are 0

**Example:**
```asm
ADD R1, R2, R3     ; R1 ← R2 + R3
                   ; Opcode=0010, Rd=01, Rs1=10, Rs2=11
                   ; Field = 11000000 = 0xC0
                   ; Binary: 0010 01 10 11000000 = 0x26C0
                   ; Bytes: C0 26
```

**Activates in hardware:**

- `RegWrite = 1`
- `ALUSrc = 0` (use Rs2 from register file)
- `ALUOp = ADD`
- ALU produces result, Z flag, S flag
- Carry is discarded (8-bit overflow = wraparound)

**Edge cases:**

- `200 + 60 = 260` → wraps to `4` (Z=0, S=0)
- `255 + 1 = 0` → (Z=1, S=0)

**Real-world analogy:** MIPS `add $t0, $t1, $t2`, x86 `ADD EAX, EBX`.

---

## 4. SUB — Subtract Registers

**Opcode:** `0011`  
**Type:** R-type  
**Format:** `SUB Rd, Rs1, Rs2`  
**Operation:** `Rd ← (Rs1 - Rs2) & 0xFF` (two's complement subtraction)

**What it does:** Subtracts Rs2 from Rs1, stores in Rd. Updates Z and S flags.

**Why it works in hardware:** Internally implemented as `Rs1 + (~Rs2 + 1)` — two's complement negation plus addition. So `SUB` uses the **same adder hardware** as `ADD`!

**Example:**
```asm
SUB R1, R2, R3     ; R1 ← R2 - R3
                   ; Opcode=0011, Rd=01, Rs1=10, Rs2=11
                   ; Field = 11000000 = 0xC0
                   ; Binary: 0011 01 10 11000000 = 0x36C0
```

**Edge cases:**

- `10 - 10 = 0` → (Z=1, S=0)
- `5 - 10 = -5` → as 8-bit: `251` (0xFB) → (Z=0, S=1, because MSB is set)

**Activates in hardware:** Same as ADD but `ALUOp = SUB`. ALU's combinational logic flips bits and adds 1 internally.

**Real-world analogy:** MIPS `sub $t0, $t1, $t2`, x86 `SUB EAX, EBX`.

---

## 5. AND — Bitwise AND

**Opcode:** `0100`  
**Type:** R-type  
**Format:** `AND Rd, Rs1, Rs2`  
**Operation:** `Rd ← Rs1 & Rs2` (bitwise AND)

**What it does:** Performs bitwise AND between two registers. Used for **masking** — keeping only certain bits and clearing the rest.

**Example:**
```asm
AND R1, R2, R3     ; R1 ← R2 & R3
```

```asm
; Mask out the upper 4 bits of R1:
LDI R2, 0x0F       ; R2 = 00001111
LDI R3, 0xAB       ; R3 = 10101011
AND R1, R2, R3     ; R1 = 00001011 = 0x0B  (only lower 4 bits kept)
```

**Activates in hardware:**

- `RegWrite = 1`, `ALUSrc = 0`, `ALUOp = AND`
- ALU uses AND gates (no addition needed)

**Real-world analogy:** x86 `AND EAX, EBX`, used for masking flags and bit-fields.

---

## 6. OR — Bitwise OR

**Opcode:** `0101`  
**Type:** R-type  
**Format:** `OR Rd, Rs1, Rs2`  
**Operation:** `Rd ← Rs1 | Rs2` (bitwise OR)

**What it does:** Performs bitwise OR between two registers. Used for **setting bits** — forcing specific bits to 1 while leaving others unchanged.

**Example:**
```asm
OR R1, R2, R3      ; R1 ← R2 | R3
```

```asm
; Set bit 7 of R1 without changing others:
LDI R2, 0x80       ; R2 = 10000000
LDI R3, 0x05       ; R3 = 00000101
OR  R1, R2, R3     ; R1 = 10000101 = 0x85
```

**Activates in hardware:** `RegWrite = 1`, `ALUSrc = 0`, `ALUOp = OR`.

**Real-world analogy:** x86 `OR EAX, EBX`, used for setting flags and combining bit patterns.

---

## 7. NOT — Bitwise NOT (Complement)

**Opcode:** `0110`  
**Type:** I-type  
**Format:** `NOT Rd, Rs1`  
**Operation:** `Rd ← (~Rs1) & 0xFF`

**What it does:** Flips every bit in Rs1 and stores in Rd.

**Example:**
```asm
NOT R1, R2         ; R1 ← ~R2
                   ; If R2 = 00001111 = 0x0F
                   ; Then R1 = 11110000 = 0xF0
```

**Note:** Even though it's I-type, the immediate field is ignored (or 0). It only uses Rd and Rs1 fields.

**Activates in hardware:**

- `RegWrite = 1`, `ALUSrc = 0`, `ALUOp = NOT`
- ALU inverts each bit using NOT gates (= inverters)

**Real-world analogy:** x86 `NOT EAX` (single-operand).

---

## 8. LW — Load Word (from Memory)

**Opcode:** `0111`  
**Type:** I-type  
**Format:** `LW Rd, Rs, Imm8`  
**Operation:** `addr ← (Rs + Imm8) & 0xFF; Rd ← memory[addr]`

**What it does:** Reads a byte from memory at address `(Rs + Imm8)` and loads it into Rd. This is how you access data RAM.

**Example:**
```asm
LW R1, R2, 0       ; R1 ← memory[R2 + 0]
                   ; If R2 = 100, then R1 ← memory[100]
```

```asm
LW R1, R2, 5       ; R1 ← memory[R2 + 5]
```

**Activates in hardware:**

- `RegWrite = 1`, `ALUSrc = 1`, `ALUOp = ADD` (compute address)
- `MemRead = 1` (assert RAM read enable)
- After ALU computes address, memory is read, value overwrites alu_result
- Writeback stores loaded value in Rd

**The flow:**

1. ALU computes `Rs + Imm8` → address
2. RAM is read at that address → data byte
3. Data byte is written to Rd

**Real-world analogy:** MIPS `lw $t0, 0($t1)`, x86 `MOV EAX, [EBX+5]`.

---

## 9. SW — Store Word (to Memory)

**Opcode:** `1000`  
**Type:** I-type  
**Format:** `SW Rt, Rs, Imm8`  
**Operation:** `addr ← (Rs + Imm8) & 0xFF; memory[addr] ← Rt`

**What it does:** Writes a register's value to memory at address `(Rs + Imm8)`. This is how you save data to RAM.

**Important detail:** The first register is **Rt (the value to store)**, not Rd (destination). Since there's no destination for a store, the rd field is repurposed to hold Rt.

**Example:**
```asm
SW R1, R2, 0       ; memory[R2 + 0] ← R1
                   ; If R2 = 100 and R1 = 42, then memory[100] = 42
```

```asm
; Store Fibonacci number at address 0x40:
LDI R1, 5          ; R1 = 5
LDI R2, 0x40       ; R2 = 64 (base address)
SW  R1, R2, 0      ; memory[64] = 5
```

**Activates in hardware:**

- `RegWrite = 0` (no register write)
- `ALUSrc = 1`, `ALUOp = ADD` (compute address)
- `MemWrite = 1` (assert RAM write enable)
- At clock edge, RAM latches the data byte

**Real-world analogy:** MIPS `sw $t0, 0($t1)`, x86 `MOV [EBX+5], EAX`.

---

## 10. BEQ — Branch if Equal

**Opcode:** `1001`  
**Type:** I-type  
**Format:** `BEQ Rs1, Rs2, Offset`  
**Operation:** `if (Rs1 == Rs2): PC ← (PC + 2 + sign_extend(Offset)) & 0xFF`

**What it does:** Compares two registers. If they're equal, jumps to a new address relative to the current PC. Otherwise, falls through to the next instruction.

**Encoding:**

- `Rs1`, `Rs2` = registers to compare
- `Offset` = signed 8-bit value (-128 to +127 bytes)

**Example:**
```asm
LOOP:
  LDI R1, 5
  LDI R2, 5
  BEQ R1, R2, END      ; if R1 == R2, jump to END (5 == 5, so branch taken)
  LDI R3, 99           ; skipped
END:
  HLT
```

**Backward branch example** (loop):
```asm
       LDI R1, 3          ; counter
LOOP:  ; ... do stuff ...
       BEQ R1, R0, EXIT   ; if R1 == 0, exit loop
       SUB R1, R1, R0     ; decrement R1 (pseudo)
       ; jump back to LOOP -- offset = LOOP_addr - (here + 2)
       BEQ R0, R0, LOOP   ; unconditional branch trick (always taken)
EXIT:  HLT
```

**Activates in hardware:**

- `ALUSrc = 0`, `ALUOp = SUB` (compare via subtraction)
- `Branch = 1`
- ALU produces Z flag = 1 if Rs1 == Rs2
- PC MUX selects branch target instead of PC+2 when Z=1
- Offset is **sign-extended** (bit 7 set = negative offset)

**The PC-relative offset math:**
```
offset = target_address - (branch_instruction_address + 2)
```
The `+2` is because the PC has already advanced past the branch by the time it executes (each instruction is 2 bytes).

**Real-world analogy:** MIPS `beq $t0, $t1, label`, x86 `JE label`.

---

## 11. JMP — Unconditional Jump

**Opcode:** `1010`  
**Type:** I-type  
**Format:** `JMP Imm8`  
**Operation:** `PC ← Imm8` (absolute jump)

**What it does:** Jumps directly to a fixed address. Always taken (no condition).

**Encoding:** The 8-bit immediate is the **absolute target address** (not relative).

**Example:**
```asm
       LDI R1, 1
       JMP  8          ; jump to address 8 (absolute)
       ; code at 4-6 is skipped
addr 8:
       LDI R2, 2
       HLT
```

**Activates in hardware:**

- `Jump = 1`
- PC MUX selects immediate value as next PC
- All other controls are 0

**Real-world analogy:** MIPS `j target`, x86 `JMP target`.

---

## 12. BGT — Branch if Greater Than

**Opcode:** `1011`  
**Type:** I-type  
**Format:** `BGT Rs1, Rs2, Offset`  
**Operation:** `if (Rs1 > Rs2): PC ← (PC + 2 + sign_extend(Offset)) & 0xFF` (unsigned compare)

**What it does:** Compares two registers (unsigned). If Rs1 is greater, jumps to the offset target.

**Encoding:** Same as BEQ — `Rs1`, `Rs2`, and signed 8-bit offset.

**Example:**
```asm
       LDI R1, 5          ; counter = 5
LOOP:  ; ... do stuff ...
       BGT R1, R0, LOOP   ; if R1 > 0, jump back to LOOP
       HLT
```

**Activates in hardware:**

- `ALUSrc = 0`, `ALUOp = SUB` (do Rs1 - Rs2)
- `Branch = 1`
- ALU produces Z and S flags
- **BGT condition:** `Z = 0 AND S = 0` (result is positive and not zero)
- PC MUX selects branch target when condition met

**Why unsigned?** Your ISA treats registers as 8-bit unsigned (0–255) by default. There's no separate signed-compare instruction.

**Real-world analogy:** MIPS `bgt $t0, $t1, label` (actually MIPS uses `slt` + `bne`), x86 `JA label` (jump if above, unsigned).

---

## Quick Reference Table

| Opcode (binary) | Mnemonic | Type | Format | What it does |
|---|---|---|---|---|
| `0000` | **HLT** | — | `HLT` | Stop the CPU |
| `0001` | **LDI** | I | `LDI Rd, Imm8` | `Rd ← constant` |
| `0010` | **ADD** | R | `ADD Rd, Rs1, Rs2` | `Rd ← Rs1 + Rs2` |
| `0011` | **SUB** | R | `SUB Rd, Rs1, Rs2` | `Rd ← Rs1 - Rs2` |
| `0100` | **AND** | R | `AND Rd, Rs1, Rs2` | `Rd ← Rs1 & Rs2` |
| `0101` | **OR** | R | `OR Rd, Rs1, Rs2` | `Rd ← Rs1 \| Rs2` |
| `0110` | **NOT** | I | `NOT Rd, Rs1` | `Rd ← ~Rs1` |
| `0111` | **LW** | I | `LW Rd, Rs, Imm8` | `Rd ← mem[Rs + Imm8]` |
| `1000` | **SW** | I | `SW Rt, Rs, Imm8` | `mem[Rs + Imm8] ← Rt` |
| `1001` | **BEQ** | I | `BEQ Rs1, Rs2, Offset` | if `Rs1==Rs2`, branch |
| `1010` | **JMP** | I | `JMP Imm8` | `PC ← Imm8` (absolute) |
| `1011` | **BGT** | I | `BGT Rs1, Rs2, Offset` | if `Rs1>Rs2` (unsigned), branch |

---

## Instruction Categories

### Data Movement (4 instructions)

- **LDI** — load immediate into register
- **LW** — load from memory into register
- **SW** — store register to memory
- *(HLT is technically control, not data movement)*

### Arithmetic (2 instructions)

- **ADD** — register + register
- **SUB** — register - register

### Logical (3 instructions)

- **AND** — bitwise AND (masking)
- **OR** — bitwise OR (setting bits)
- **NOT** — bitwise complement

### Control Flow (3 instructions)

- **BEQ** — conditional branch (equal)
- **BGT** — conditional branch (greater)
- **JMP** — unconditional jump

### System (1 instruction)

- **HLT** — halt execution

---

## Instruction Type Summary

**R-type (4 instructions):** ADD, SUB, AND, OR

- All take 3 register operands
- Field encodes Rs2 in upper 2 bits, lower 6 bits are 0
- Format: `[Opcode 4 | Rd 2 | Rs1 2 | Rs2 2 | 000000]`

**I-type (7 instructions):** LDI, NOT, LW, SW, BEQ, JMP, BGT

- Mix of register + immediate operands
- Field is 8-bit immediate/offset (sign-extended for branches)
- Format: `[Opcode 4 | Rd/Rs1 2 | Rs1/Rs2 2 | Imm8 8]`

**No-operand (1 instruction):** HLT

- Format: `[Opcode 4 | 0000 | 0000 | 00000000]`

---

## Worked Examples — Full Encoding Walkthroughs

### Example 1: `LDI R1, 10`

```
Opcode = 0001  (LDI)
Rd     = 01    (R1)
Rs1    = 00    (unused for LDI)
Imm8   = 00001010  (10)

Binary: 0001 01 00 00001010
Hex:    0x140A
Bytes:  0A 14  (little-endian)
```

### Example 2: `ADD R1, R2, R3`

```
Opcode = 0010  (ADD)
Rd     = 01    (R1)
Rs1    = 10    (R2)
Field  = 11 000000  (Rs2=R3 in upper 2 bits, lower 6 = 0)
       = 0xC0

Binary: 0010 01 10 11000000
Hex:    0x26C0
Bytes:  C0 26
```

### Example 3: `BEQ R1, R0, +4` (forward branch by 4 bytes)

Suppose the BEQ is at address 0x10. Target = 0x10 + 2 + 4 = 0x16.

```
Opcode = 1001  (BEQ)
Rs1    = 01    (R1)
Rs2    = 00    (R0)
Offset = 00000100  (+4)

Binary: 1001 01 00 00000100
Hex:    0x9404
Bytes:  04 94
```

### Example 4: `BEQ R1, R0, -6` (backward branch by 6 bytes)

Suppose BEQ is at address 0x10. Target = 0x10 + 2 + (-6) = 0x0C.

```
Offset = -6 = 11111010 (signed) = 0xFA (unsigned)

Binary: 1001 01 00 11111010
Hex:    0x94FA
Bytes:  FA 94
```

---

## How Each Instruction Maps to Control Signals

| Mnemonic | RegWrite | ALUSrc | ALUOp | MemRead | MemWrite | Branch | Jump |
|---|---|---|---|---|---|---|---|
| HLT | 0 | 0 | — | 0 | 0 | 0 | 0 |
| LDI | 1 | 1 | ADD | 0 | 0 | 0 | 0 |
| ADD | 1 | 0 | ADD | 0 | 0 | 0 | 0 |
| SUB | 1 | 0 | SUB | 0 | 0 | 0 | 0 |
| AND | 1 | 0 | AND | 0 | 0 | 0 | 0 |
| OR | 1 | 0 | OR | 0 | 0 | 0 | 0 |
| NOT | 1 | 0 | NOT | 0 | 0 | 0 | 0 |
| LW | 1 | 1 | ADD | 1 | 0 | 0 | 0 |
| SW | 0 | 1 | ADD | 0 | 1 | 0 | 0 |
| BEQ | 0 | 0 | SUB | 0 | 0 | 1 | 0 |
| JMP | 0 | 0 | — | 0 | 0 | 0 | 1 |
| BGT | 0 | 0 | SUB | 0 | 0 | 1 | 0 |
