#!/usr/bin/env python3
"""
run_pipeline.py
Ties the whole project together:
1. Assemble programs/demo.asm -> programs/demo.hex
2. Run the ECS_8 simulator on demo.hex

Optional:
3. Translate programs/demo.vm -> programs/demo_generated.asm
"""

import os
import sys

SRC_DIR = os.path.join(os.path.dirname(__file__), "src")
PROG_DIR = os.path.join(os.path.dirname(__file__), "programs")
sys.path.insert(0, SRC_DIR)

from assembler import assemble
from cpu_simulator import CPU

def main():
    asm_path = os.path.join(PROG_DIR, "demo.asm")
    hex_path = os.path.join(PROG_DIR, "demo.hex")

    # Step 1: Assemble
    with open(asm_path, "r") as f:
        lines = f.readlines()
    code = assemble(lines)
    with open(hex_path, "w") as f:
        for instr in code:
            f.write(f"{instr:04X}\n")
    print(f"[Pipeline] Assembled {len(code)} instructions -> {hex_path}\n")

    # Step 2: Simulate
    cpu = CPU()
    cpu.load_hex_file(hex_path)
    print("[Pipeline] Starting ECS_8 CPU Simulator...\n")
    cpu.run(verbose=True, delay=0.3)

    # Optional Step 3: VM Translator demo
    vm_path = os.path.join(PROG_DIR, "demo.vm")
    if os.path.exists(vm_path):
        from vm_translator import VMTranslator
        with open(vm_path, "r") as f:
            vm = f.readlines()
        t = VMTranslator()
        asm_out = t.translate(vm)
        asm_out_path = os.path.join(PROG_DIR, "demo_generated.asm")
        with open(asm_out_path, "w") as f:
            f.write("\n".join(asm_out) + "\n")
        print(f"\n[Pipeline] VM Translation -> {asm_out_path}")
        print("[Pipeline] You can now assemble and run demo_generated.asm too!")

if __name__ == "__main__":
    main()
