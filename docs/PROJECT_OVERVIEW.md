# ECS-8 Full-Stack Computer Project — Overview

## Project Goal
Design, build, and demonstrate a complete 8-bit educational computer system from the ground up. Ties together ECS Semester 1 and Semester 2 topics into a single demonstrable pipeline.

## The Big Idea
Built a tiny 8-bit CPU ("ECS-8") in Python and connected the entire computing stack:
**High-level concept → Tiny Stack VM → Assembly → Machine Code → Single-Cycle CPU**

## The CPU (ECS-8)
- 8-bit data path, 16-bit instructions, 4 registers (R0–R3), 256-byte unified memory
- Single-cycle execution, CPI = 1
- ISA: HLT, LDI, ADD, SUB, AND, OR, NOT, LW, SW, BEQ, JMP, BGT
- Flags: Zero (Z), Sign (S)

## Tools
- `src/vm_translator.py` — .vm → .asm (stack VM → assembly)
- `src/assembler.py` — .asm → .hex (two-pass assembler)
- `src/cpu_simulator.py` — .hex → run (single-cycle datapath visualization)

## Pipeline
- `scripts/run_full_stack.py` — VM → ASM → HEX → Execute (`--summary`)

## Programs / Tests / Docs
See repository layout.

## How to Run
- `python3 scripts/run_full_stack.py programs/fib.vm --summary`
- `python3 src/cpu_simulator.py programs/demo.hex`
- `python3 src/utils.py`

## How to Explain to Friends
"Full stack of computing, built in Python: a language → compiler steps → simulated chip."
