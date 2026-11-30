# ECS Full-Stack Computer Project — Quick Start & Summary

## What Was Built
A complete 8-bit educational computer (ECS-8) covering the full stack:
- Custom 16-bit instruction ISA (MIPS-inspired, 4 registers, Von Neumann)
- Single-cycle CPU simulator with live datapath visualization (the best demo part)
- Two-pass assembler (.asm → .hex)
- Tiny stack VM translator (VM → .asm)
- End-to-end pipeline script
- Demo programs: simple add, Fibonacci, etc.
- Unit tests + error handling demos
- Extensive documentation mapping to syllabus

## Directory Structure (as built)
```
/
├── README.md, SCHEDULE.md, PROJECT_SUMMARY.md
├── docs/
│   ├── ISA.md (locked architecture contract)
│   ├── VM_SPEC.md
│   └── DAY1_GATES.md (NAND, Boolean, K-maps)
├── src/
│   ├── cpu_simulator.py   # The star: full single-cycle viz + all instructions
│   ├── assembler.py       # Two-pass, labels, offsets, errors
│   ├── vm_translator.py   # Stack VM (R1/R2 model)
│   └── utils.py           # Number systems (binary/hex/signed-mag)
├── programs/
│   ├── demo.asm / .hex
│   ├── fib.asm / .hex     # Computes & stores 0 1 1 2 3 5 in mem[0x40..]
│   ├── add_demo.vm / .asm / .hex
│   └── ...
├── tests/
│   ├── test_alu.py
│   ├── test_assembler.py
│   └── bad_asm/ (for error testing)
├── run_full_stack.py      # One-command VM→ASM→HEX→SIM
└── uploads/ (original docs)
```

## How to Run (Key Commands)
1. **Run a program in the simulator (with live datapath trace)**:
   ```
   python3 src/cpu_simulator.py programs/fib.hex 0.3
   ```
   (The 0.3 adds delay so you can watch each cycle. Remove for fast run.)

2. **Assemble from .asm**:
   ```
   python3 src/assembler.py programs/fib.asm programs/fib.hex
   ```

3. **Full stack from VM**:
   ```
   python3 run_full_stack.py programs/add_demo.vm --summary
   ```

4. **Run unit tests**:
   ```
   python3 tests/test_alu.py
   python3 tests/test_assembler.py
   ```


