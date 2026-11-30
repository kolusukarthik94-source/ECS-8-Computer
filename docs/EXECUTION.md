# ECS-8 Complete Commands Reference Guide

## About This File

This file contains every command you need to run your ECS-8 project, what each command does, what output to expect, and how to explain that output. Use this as your reference for viva preparation and project demonstration.

---

# SECTION 1: SETUP AND VERIFICATION

## Step 1: Verify Python is Installed

**Command:**
```
python3 --version
```

**What it does:**
Checks that Python 3 is installed on your system and shows the version number.

**Expected output:**
```
Python 3.x.x
```
(where x.x is the version, like 3.10 or 3.14)

**Explanation:**
If you see a Python version number, your system is ready. If you get an error saying "python3 is not recognized", try just `python` instead.

---

## Step 2: Navigate to Your Project Folder

**Command:**
```
cd C:\Users\chara\Downloads\ECS_Computer_Project
```

**What it does:**
Changes the current directory to your ECS-8 project folder. All subsequent commands must be run from this folder.

**Expected output:**
The command prompt should change to show:
```
C:\Users\chara\Downloads\ECS_Computer_Project>
```

**Explanation:**
The path in your prompt should end with `ECS_Computer_Project`. If it shows a different path, you are in the wrong folder.

---

## Step 3: List All Files in the Project

**Command:**
```
dir /S /B
```

**What it does:**
Lists every file in your project folder and all subdirectories. The `/S` flag includes subdirectories and `/B` gives a bare format with just file paths.

**Expected output:**
A list of files like:
```
C:\Users\chara\Downloads\ECS_Computer_Project\run_full_stack.py
C:\Users\chara\Downloads\ECS_Computer_Project\src\assembler.py
C:\Users\chara\Downloads\ECS_Computer_Project\src\cpu_simulator.py
C:\Users\chara\Downloads\ECS_Computer_Project\src\utils.py
C:\Users\chara\Downloads\ECS_Computer_Project\src\vm_translator.py
C:\Users\chara\Downloads\ECS_Computer_Project\programs\add_demo.vm
C:\Users\chara\Downloads\ECS_Computer_Project\programs\fib.asm
C:\Users\chara\Downloads\ECS_Computer_Project\programs\fib.hex
C:\Users\chara\Downloads\ECS_Computer_Project\tests\test_alu.py
```

**Explanation:**
You should see at least 9 files: 4 in `src\`, 2-3 in `programs\`, 1 in `tests\`, and 1 at the root (`run_full_stack.py`). If any file is missing, you need to create it.

---

# SECTION 2: RUNNING THE ALU TESTS

## Step 4: Run the ALU Unit Tests

**Command:**
```
python3 tests\test_alu.py
```

**What it does:**
Runs 13 test cases that verify the ALU (Arithmetic Logic Unit) operations work correctly. The ALU is the heart of the CPU that performs all arithmetic and bitwise operations.

**Expected output:**
```
  PASS: ADD basic  -> r=8 z=0 s=0
  PASS: ADD overflow  -> r=4 z=0 s=0
  PASS: ADD zero result  -> r=0 z=1 s=0
  PASS: ADD max+1  -> r=0 z=1 s=0
  PASS: SUB basic  -> r=7 z=0 s=0
  PASS: SUB zero flag  -> r=0 z=1 s=0
  PASS: SUB negative  -> r=251 z=0 s=1
  PASS: AND mask  -> r=8 z=0 s=0
  PASS: AND zero  -> r=0 z=1 s=0
  PASS: OR basic  -> r=14 z=0 s=0
  PASS: OR max  -> r=255 z=0 s=1
  PASS: NOT basic  -> r=240 z=0 s=1
  PASS: NOT zero  -> r=0 z=1 s=0

=== 13 passed, 0 failed ===
```

**Explanation of output:**

Each test case shows the operation being tested and the result. The letters mean:
- **r** = result of the operation
- **z** = Zero flag (1 if result is zero, 0 otherwise)
- **s** = Sign flag (1 if the result's most significant bit is set, indicating a negative number in two's complement)

The test cases cover:
- **ADD basic**: Simple addition (5 + 3 = 8)
- **ADD overflow**: When result exceeds 8 bits (200 + 60 = 260, wraps to 4)
- **ADD zero result**: Zero plus zero (0 + 0 = 0)
- **ADD max+1**: Maximum value overflow (255 + 1 = 0)
- **SUB basic**: Simple subtraction (10 - 3 = 7)
- **SUB zero flag**: Subtraction that gives zero (10 - 10 = 0)
- **SUB negative**: Result is negative (5 - 10 = -5 = 251 in 8-bit two's complement)
- **AND mask**: Bitwise AND for masking (0b1010 AND 0b1100 = 0b1000)
- **AND zero**: Bitwise AND with zero
- **OR basic**: Bitwise OR (0b1010 OR 0b1100 = 0b1110)
- **OR max**: Bitwise OR with maximum value
- **NOT basic**: Bitwise NOT (NOT 0x0F = 0xF0)
- **NOT zero**: Bitwise NOT of maximum value (NOT 0xFF = 0x00)

The final line "13 passed, 0 failed" proves that every ALU operation works correctly, including all edge cases.

**What to say in viva:**
"The ALU has 13 unit tests covering all operations and edge cases. All tests pass, proving the Boolean algebra implementation is correct."

---

# SECTION 3: ASSEMBLING THE FIBONACCI PROGRAM

## Step 5: Assemble the Fibonacci Program

**Command:**
```
python3 src\assembler.py programs\fib.asm programs\fib.hex
```

**What it does:**
Runs the two-pass assembler on your hand-written Fibonacci assembly program. It reads `programs\fib.asm` and produces machine code in `programs\fib.hex`.

**Expected output:**
```
[Assembler] Wrote 21 instructions (42 bytes) to programs\fib.hex
```

Or similar message indicating successful assembly. The exact number of instructions may vary slightly depending on your fib.asm content.

**Explanation:**
The assembler translates each assembly instruction (like `LDI R1, 0`) into its 16-bit machine code equivalent. The output file contains all the bytes that the CPU will execute.

**What to say in viva:**
"The assembler converts my hand-written assembly into machine code. It uses two passes: the first pass builds a symbol table of labels, and the second pass encodes each instruction into 16 bits."

---

## Step 6: View the Hex File Contents

**Command:**
```
type programs\fib.hex
```

**What it does:**
Prints the contents of the hex file to the screen, showing the machine code bytes.

**Expected output:**
```
00 14
40 18
00 86
01 14
01 1C
... (more lines, one per instruction)
```

**Explanation:**
Each line represents one 16-bit instruction written as two bytes in little-endian order. The first byte is the low 8 bits and the second byte is the high 8 bits. For example:
- `00 14` = 16-bit value `0x1400` = instruction `LDI R1, 0`
- `40 18` = 16-bit value `0x1840` = instruction `LDI R2, 64`

**What to say in viva:**
"Each line shows two bytes in little-endian order. When the CPU reads them, it combines them into a 16-bit instruction and decodes the opcode to determine what operation to perform."

---

# SECTION 4: RUNNING THE CPU SIMULATOR

## Step 7: Run Fibonacci on the CPU Simulator (Fast)

**Command:**
```
python3 src\cpu_simulator.py programs\fib.hex 0
```

**What it does:**
Runs the CPU simulator on the Fibonacci machine code with no delay (the `0` at the end). The simulator executes each instruction one cycle at a time and prints the datapath state.

**Expected output:**
```
[CPU] Loaded 40 bytes starting at 0x00

======================================================================
ECS-8 CPU SIMULATOR - SINGLE-CYCLE DATAPATH VISUALIZATION
======================================================================
Starting at PC=0x00. Delay between cycles: 0.0s

======================================================================
CYCLE    1   |   PC=0x00 -> next=0x02
INSTR: 0x1400   (binary: 0001010000000000)
  Opcode: 0001 (LDI)
  Fields: Rd=1(R1)  Rs1=0(R0)  Field=0x00

--- CONTROL SIGNALS (Control Unit output) ---
  RegWrite  : 1
  ALUSrc    : 1
  ALUOp     : 5
  MemRead   : 0
  MemWrite  : 0
  Branch    : 0
  Jump      : 0
  PCSrc     : 0

--- DATAPATH ---
  Regs before: R0=  0(0x00)  R1=  0(0x00)  R2=  0(0x00)  R3=  0(0x00)
  ALU inputs: A=  0(0x00)   B=  0(0x00)   (ALUSrc=1)
  ALU result:   0(0x00)   Zero=1   Sign=0
  WRITEBACK: R1 <-   0(0x00)
  Regs after : R0=  0(0x00)  R1=  0(0x00)  R2=  0(0x00)  R3=  0(0x00)
  Memory[0x40..0x47] (data area sample): ['0x0', '0x0', '0x0', '0x0', '0x0', '0x0', '0x0', '0x0']

... (more cycles) ...

======================================================================
EXECUTION COMPLETE
  Total cycles: 21
  Final PC: 0x28
  Final regs: R0=1 (0x01) R1=3 (0x03) R2=5 (0x05) R3=70 (0x46)
  CPI = 1.0 (single-cycle design)
======================================================================
```

**Detailed explanation of cycle output:**

For each cycle, the simulator prints seven sections:

**1. The CYCLE header:**
```
CYCLE    1   |   PC=0x00 -> next=0x02
```
Shows the cycle number, the current Program Counter (where the instruction was fetched from), and what the next PC will be.

**2. The INSTR line:**
```
INSTR: 0x1400   (binary: 0001010000000000)
```
Shows the 16-bit instruction value in hexadecimal and binary. `0x1400` decodes to opcode `0001` (LDI), Rd=`01` (R1), Rs1=`00` (R0), Imm8=`00000000` (0).

**3. The Opcode and Fields:**
```
  Opcode: 0001 (LDI)
  Fields: Rd=1(R1)  Rs1=0(R0)  Field=0x00
```
Human-readable decoding of the instruction. The opcode `0001` is LDI, the destination register is R1, and the immediate value is 0.

**4. CONTROL SIGNALS:**
```
  RegWrite  : 1
  ALUSrc    : 1
  ALUOp     : 5
  MemRead   : 0
  MemWrite  : 0
  Branch    : 0
  Jump      : 0
```
The control unit output. These signals tell the hardware what to do this cycle:
- `RegWrite=1` means write to a register this cycle
- `ALUSrc=1` means use the immediate value (not a register) for the ALU's B input
- `ALUOp=5` means PASS through the immediate value
- All memory and branch signals are 0 (no memory access, no branch)

**5. The DATAPATH section:**
Shows the registers before the cycle, what the ALU sees as inputs, what the ALU produces, and the registers after the cycle.

**6. The EXECUTION COMPLETE section:**
```
  Total cycles: 21
  Final PC: 0x28
  Final regs: R0=1 (0x01) R1=3 (0x03) R2=5 (0x05) R3=70 (0x46)
  CPI = 1.0 (single-cycle design)
```
The summary showing total cycles run, final PC, and final register values. CPI = 1.0 means every instruction took exactly one cycle.

**What to say in viva:**
"This is the complete datapath running live. Each cycle shows the PC fetching an instruction, the control unit decoding it, the ALU computing the result, and the registers updating. The CPI of 1.0 confirms the single-cycle design."

---

## Step 8: Run Fibonacci with Slow Trace (For Viva Demo)

**Command:**
```
python3 src\cpu_simulator.py programs\fib.hex 0.5
```

**What it does:**
Same as above, but with a 0.5 second delay between cycles. This makes each cycle take half a second, which lets you (and your examiner) read every line of the datapath trace as it appears.

**Expected output:**
Same output as Step 7, but each cycle takes 0.5 seconds to display. The total run time will be about 10-11 seconds for 21 cycles.

**Explanation:**
This is the command you should use during your viva demonstration. The delay parameter makes the simulator run at human-readable speed, so you can narrate each cycle as it appears.

**What to say in viva:**
"With this 0.5 second delay, I can narrate each cycle as it executes. Watch the PC fetch an instruction, the control unit assert signals, the ALU compute, and the registers update on the clock edge."

---

## Step 9: Verify Fibonacci Sequence in Memory

**Command:**
```
python3 src\cpu_simulator.py programs\fib.hex 0 | findstr "MEM WRITE"
```

**What it does:**
Runs the simulator quickly (no delay) and filters the output to show only the memory write operations. The `|` symbol pipes the simulator output to the `findstr` command (Windows version of grep).

**Expected output:**
```
    MEM WRITE addr=0x40 <- value=0x00
    MEM WRITE addr=0x41 <- value=0x01
    MEM WRITE addr=0x42 <- value=0x01
    MEM WRITE addr=0x43 <- value=0x02
    MEM WRITE addr=0x44 <- value=0x03
    MEM WRITE addr=0x45 <- value=0x05
```

**Explanation:**
These six lines prove that the Fibonacci program correctly stored the sequence at memory addresses:
- Address 0x40: value 0 (F(0))
- Address 0x41: value 1 (F(1))
- Address 0x42: value 1 (F(2))
- Address 0x43: value 2 (F(3))
- Address 0x44: value 3 (F(4))
- Address 0x45: value 5 (F(5))

The canonical Fibonacci sequence [0, 1, 1, 2, 3, 5] has been correctly computed and stored in memory.

**What to say in viva:**
"The Fibonacci sequence 0, 1, 1, 2, 3, 5 is correctly stored in memory at addresses 0x40 through 0x45. This proves the program ran correctly and the SW (store word) instruction works."

---

# SECTION 5: RUNNING THE FULL PIPELINE

## Step 10: Run the Full VM-to-Execution Pipeline

**Command:**
```
python3 run_full_stack.py programs\add_demo.vm --summary
```

**What it does:**
Runs the entire computer science abstraction stack in one command:
1. Translates the VM code (`push 7`, `push 3`, `add`) into assembly
2. Assembles the assembly into machine code
3. Executes the machine code on the CPU simulator

**Expected output:**
Three labeled sections showing each step, followed by a summary. The simulator section should show 7 cycles with the final R1 value being 10.

**Detailed breakdown of output:**

**Section 1: VM Translator (VM to Assembly)**
```
============================================================
STEP 1: VM Translator  (VM -> Assembly)
============================================================

>>> python3 src/vm_translator.py programs\add_demo.vm programs\add_demo.asm
Translated VM -> programs\add_demo.asm
```

This shows the VM translator converting the high-level VM code into assembly language.

**Section 2: Assembler (Assembly to Machine Code)**
```
============================================================
STEP 2: Assembler     (Assembly -> Machine Code)
============================================================

>>> python3 src/assembler.py programs\add_demo.asm programs\add_demo.hex
Assembled X instructions -> programs\add_demo.hex
```

This shows the assembler converting the assembly into machine code.

**Section 3: CPU Simulator (Execute on CPU)**
```
============================================================
STEP 3: CPU Simulator  (Execute on CPU)
============================================================

>>> python3 src/cpu_simulator.py programs\add_demo.hex 0
[CPU] Loaded X bytes starting at 0x00
...
EXECUTION COMPLETE
  Total cycles: 7
  Final regs: R0=0 (0x00) R1=10 (0x0A) R2=7 (0x07) R3=0 (0x00)
  CPI = 1.0 (single-cycle design)
```

The CPU executes the machine code in 7 cycles and the result R1=10 is correct (7 + 3 = 10).

**Section 4: Summary**
```
============================================================
SUMMARY
============================================================
VM source:      programs\add_demo.vm
Generated ASM:  programs\add_demo.asm
Generated HEX:  programs\add_demo.hex
Pipeline ran end-to-end successfully!
```

**Explanation of the result:**
The VM program `push 7; push 3; add` was:
1. Translated into assembly by the VM translator
2. Assembled into machine code by the assembler
3. Executed by the CPU simulator

The final value in R1 is 10, which proves that 7 + 3 was computed correctly all the way through the entire abstraction stack from high-level VM code down to CPU execution.

**What to say in viva:**
"This single command demonstrates the entire computer science abstraction hierarchy. The VM source is translated to assembly, the assembly is assembled to machine code, and the machine code is executed on the CPU. R1 equals 10, which is 7 plus 3. This proves every layer of the computer works correctly."

---

# SECTION 6: ADDITIONAL UTILITY COMMANDS

## Step 11: View the Generated Assembly File

**Command:**
```
type programs\add_demo.asm
```

**What it does:**
Shows the assembly code that the VM translator generated from the VM source.

**Expected output:**
Something like:
```
LDI R0, 0
LDI R1, 0
LDI R2, 0
ADD R2, R1, R0   ; R2 <- old R1 (shift down)
LDI R1, 7
ADD R2, R1, R0   ; R2 <- old R1
LDI R1, 3
ADD R1, R2, R1   ; R1 <- R2 + R1
HLT
```

**Explanation:**
This is the assembly translation of the VM code. You can see how `push constant 7` becomes `LDI R1, 7`, and `add` becomes `ADD R1, R2, R1`.

---

## Step 12: View the Generated Hex File

**Command:**
```
type programs\add_demo.hex
```

**What it does:**
Shows the machine code that the assembler generated from the assembly.

**Expected output:**
Lines of two-byte hex values like:
```
00 10
00 14
00 18
...
```

**Explanation:**
Each line is one 16-bit instruction in little-endian byte order.

---

# SECTION 7: RECOMMENDED VIVA DEMO SEQUENCE

Here is the recommended order for demonstrating your project during your viva. Each step builds on the previous one.

## Demo Step 1: Show ALU Tests (30 seconds)

**Command:** `python3 tests\test_alu.py`

**What to say:**
"The foundation of my CPU is the ALU. Here are 13 unit tests covering all operations including edge cases like overflow and zero flags. All tests pass, proving the Boolean algebra is correctly implemented."

## Demo Step 2: Show Fibonacci Execution (2-3 minutes)

**Command:** `python3 src\cpu_simulator.py programs\fib.hex 0.5`

**What to say:**
"Now let me show the CPU running my Fibonacci program. I'll use a half-second delay so each cycle is readable. Here the PC is at 0x00. It fetches instruction 0x1400 which is LDI R1, 0. The control unit sets RegWrite and ALUSrc. The ALU computes 0. R1 gets 0 on the clock edge. The PC advances to 0x02."

Continue narrating as each cycle scrolls past. Point out SW instructions when they write to memory.

## Demo Step 3: Verify Fibonacci Output (30 seconds)

**Command:** `python3 src\cpu_simulator.py programs\fib.hex 0 | findstr "MEM WRITE"`

**What to say:**
"This confirms the Fibonacci sequence 0, 1, 1, 2, 3, 5 was correctly stored at memory addresses 0x40 through 0x45."

## Demo Step 4: Show Full Pipeline (1 minute)

**Command:** `python3 run_full_stack.py programs\add_demo.vm --summary`

**What to say:**
"This demonstrates the entire computer science abstraction stack in one command. The VM source is translated to assembly, assembled to machine code, and executed on the CPU. R1 equals 10, proving 7 + 3 was computed correctly."

## Demo Step 5: Answer Questions

Be ready to answer questions about:
- What is CPI and why is it 1?
- How does the two-pass assembler work?
- What is Von Neumann architecture?
- How does the ALU perform subtraction?
- What is the role of the control unit?
- How do branches work?

---

# SECTION 8: TROUBLESHOOTING

If any command produces an error, here are common issues and fixes:

## Error: "python3 is not recognized"

**Fix:** Try using `python` instead of `python3`. If that does not work, reinstall Python with the "Add to PATH" option.

## Error: "No such file or directory"

**Fix:** You are not in the right folder. Use `cd C:\Users\chara\Downloads\ECS_Computer_Project` to navigate to the project folder.

## Error: "SyntaxError" in any Python file

**Fix:** The file has corrupted content. Replace it with the correct version. Most common issue is hyphens instead of underscores in variable names (like `OP-HLT` instead of `OP_HLT`).

## Error: "UnicodeEncodeError" with arrow characters

**Fix:** Run `chcp 65001` before running the simulator. This switches Windows CMD to UTF-8 encoding.

## Error: "ModuleNotFoundError"

**Fix:** A Python file is trying to import a module that does not exist or is in a different folder. Check the file paths and Python paths.

---

# SECTION 9: KEY NUMBERS TO REMEMBER

These are important numbers you should memorize for your viva:

- **4** registers (R0, R1, R2, R3)
- **12** instructions (HLT, LDI, ADD, SUB, AND, OR, NOT, LW, SW, BEQ, JMP, BGT)
- **16** bits per instruction
- **256** bytes of memory
- **13** ALU test cases
- **21** instructions in the Fibonacci program
- **0x40 to 0x45** = memory addresses where Fibonacci is stored
- **0, 1, 1, 2, 3, 5** = Fibonacci sequence
- **CPI = 1.0** for single-cycle design
- **7 + 3 = 10** in R1 from the VM pipeline demo

---

# SECTION 10: COMPLETE COMMAND LIST (Quick Reference)

Here are all the commands in one place, in the order you should run them:

```bash
# Setup verification
python3 --version
cd C:\Users\chara\Downloads\ECS_Computer_Project
dir /S /B

# ALU tests
python3 tests\test_alu.py

# Assemble Fibonacci
python3 src\assembler.py programs\fib.asm programs\fib.hex
type programs\fib.hex

# Run Fibonacci on CPU (fast)
python3 src\cpu_simulator.py programs\fib.hex 0

# Run Fibonacci with slow trace (for viva)
python3 src\cpu_simulator.py programs\fib.hex 0.5

# Verify Fibonacci in memory
python3 src\cpu_simulator.py programs\fib.hex 0 | findstr "MEM WRITE"

# Full VM pipeline
python3 run_full_stack.py programs\add_demo.vm --summary

# View generated files
type programs\add_demo.asm
type programs\add_demo.hex
```

---

This file is your complete reference for running, explaining, and demonstrating your ECS-8 project. Keep it accessible during your viva preparation and presentation.
