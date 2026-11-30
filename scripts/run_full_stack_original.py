#!/usr/bin/env python3
import sys
import subprocess
import os

def run(cmd):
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
    print("=" * 60)
    print("STEP 1: VM Translator")
    print("=" * 60)
    run(["python3", "src/vm_translator.py", vm_path, asm_path])
    print("=" * 60)
    print("STEP 2: Assembler")
    print("=" * 60)
    run(["python3", "src/assembler.py", asm_path, hex_path])
    print("=" * 60)
    print("STEP 3: CPU Simulator")
    print("=" * 60)
    run(["python3", "src/cpu_simulator.py", hex_path, "0"])
    if show_summary:
        print("")
        print("=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print("Pipeline ran end-to-end successfully!")

if __name__ == "__main__":
    main()