#!/usr/bin/env python3
"""
ECS-8 Full-Stack Pipeline
=========================
One command: VM -> ASM -> HEX -> Execute

Usage:
  python3 run_full_stack.py programs/add_demo.vm --summary
"""

import sys
import subprocess
import os


def run(cmd):
    """Run a shell command and stream output."""
    print("")
    print(">>> " + " ".join(cmd))
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.stdout:
        print(result.stdout)
    if result.returncode != 0:
        print("ERROR: command failed (exit " + str(result.returncode) + ")")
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
    print("STEP 1: VM Translator  (VM -> Assembly)")
    print("=" * 60)
    run(["python3", "src/vm_translator.py", vm_path, asm_path])

    # Step 2: ASM -> HEX
    print("=" * 60)
    print("STEP 2: Assembler     (Assembly -> Machine Code)")
    print("=" * 60)
    run(["python3", "src/assembler.py", asm_path, hex_path])

    # Step 3: HEX -> Execute
    print("=" * 60)
    print("STEP 3: CPU Simulator  (Execute on CPU)")
    print("=" * 60)
    run(["python3", "src/cpu_simulator.py", hex_path, "0"])

    if show_summary:
        print("")
        print("=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print("VM source:      " + vm_path)
        print("Generated ASM:  " + asm_path)
        print("Generated HEX:  " + hex_path)
        print("Pipeline ran end-to-end successfully!")


if __name__ == "__main__":
    main()