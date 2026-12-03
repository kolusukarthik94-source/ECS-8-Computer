# Day 6: Operating System & Abstraction Perspective

## Our "OS" in the ECS-8 Project
Our simulator acts as a very minimal "operating system":

- **Initialization convention**:
  - R0 is conventionally kept as 0 (we LDI R0, 0 at the start of many programs and VM translations).
  - Memory map is respected (program in low addresses, data in 0x40+).
  - Stack pointer is not needed because our tiny VM uses a register-stack model (R1/R2).

- **HALT as system call**:
  - The HLT instruction is the only way to return control to the host (the Python simulator).
  - In a real system this would be a syscall or trap.

- **Memory management**:
  - The simulator "owns" the memory initialization and the warning if code writes into the program area (0x00-0x3F).
  - No dynamic allocation — all programs use fixed addresses.

This mirrors the role of the Jack OS in Nand2Tetris (which provides math, memory, I/O, and string libraries on top of the VM).

## Abstraction Layers We Built
1. Boolean gates / ALU (Day 1)
2. Single-cycle datapath + sequential elements (Day 2)
3. Machine language + assembler (Day 4)
4. Virtual machine + code generation (Day 5)
5. "OS" / runtime conventions (this day)

The full pipeline (scripts/run_full_stack.py) demonstrates how a high-level idea flows all the way down to the CPU stepping through cycles.

## Why This Matters for the Syllabus
You can now answer "What is the role of an OS?" with a concrete example from your own code: "In my system the OS is the simulator host + the initialization conventions + the HLT 'syscall' that returns control."

This is much stronger than a theoretical answer.
