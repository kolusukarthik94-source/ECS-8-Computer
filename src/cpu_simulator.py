#!/usr/bin/env python3
"""
ECS-8 Single-Cycle CPU Simulator
================================
This is the heart of the project: a Python implementation of the ECS-8 CPU
that simulates the complete single-cycle datapath.

Educational Goals (directly mapping to ECS syllabus):
- Demonstrates Boolean algebra in the ALU (see comments below)
- Shows combinational logic (MUX, adder) and sequential logic (PC, registers)
- Visualizes the full datapath every cycle: Fetch -> Decode -> Execute -> Memory -> Writeback
- Proves Von Neumann architecture with unified memory
- CPI = 1 by design (single-cycle)

Key Components:
- Memory: 256-byte array (unified instruction + data)
- Register File: 4 x 8-bit registers (R0-R3)
- PC: 8-bit program counter (byte-addressed, steps by 2 for 16-bit instr)
- ALU: Performs arithmetic/logic, produces Zero and Sign flags
- Control Unit: Decodes 4-bit opcode into control signals
- Datapath Visualization: Pretty-printed state after every instruction

Usage:
    python3 src/cpu_simulator.py programs/demo.hex
    # or with delay for demo: python3 src/cpu_simulator.py programs/demo.hex 0.5

The simulator stops on HLT or after max_cycles.

Author: ECS Student Project (built following the 7-day plan)
"""

import sys
import time
from typing import List, Optional, Dict, Tuple


# ============================================================================
# ISA CONSTANTS (must match docs/ISA.md exactly)
# ============================================================================
OP_HLT = 0b0000
OP_LDI = 0b0001
OP_ADD = 0b0010
OP_SUB = 0b0011
OP_AND = 0b0100
OP_OR  = 0b0101
OP_NOT = 0b0110
OP_LW  = 0b0111
OP_SW  = 0b1000
OP_BEQ = 0b1001
OP_JMP = 0b1010
OP_BGT = 0b1011

REG_NAMES = ['R0', 'R1', 'R2', 'R3']

# ALU operation codes (internal)
ALU_ADD = 0
ALU_SUB = 1
ALU_AND = 2
ALU_OR  = 3
ALU_NOT = 4
ALU_PASS = 5  # for LW/SW (just pass the value, e.g. for address calc or store data)


# ============================================================================
# BOOLEAN ALGEBRA & GATE-LEVEL COMMENTS (Day 1 requirement)
# ============================================================================
"""
BOOLEAN ALGEBRA DERIVATION FOR THE ALU (Day 1)
Half Adder (for 1-bit sum):
  Sum   = A XOR B   = A'B + AB'     (from truth table: 01,10 ->1)
  Carry = A AND B   = AB

Full Adder (for multi-bit with carry-in):
  Sum   = A XOR B XOR Cin
  Carry = (A AND B) OR ( (A XOR B) AND Cin )

In our 8-bit ALU for ADD:
  result = (A + B) & 0xFF
  This is exactly the sum bits; the final carry-out is discarded (modulo 256).
  In hardware this would be a ripple-carry adder built from 8 full adders.

For SUB:
  We use two's complement: A - B = A + (~B + 1)
  In Python: (A - B) & 0xFF works directly because of how negative numbers
  are represented in the language, but the bit pattern is identical to
  hardware two's complement addition.

Why & 0xFF everywhere:
  - Enforces 8-bit wraparound.
  - Simulates the physical reality that our data bus is only 8 wires.

Karnaugh Map for 2-to-1 MUX (used for ALUSrc control signal):
  MUX selects between two inputs (A=reg value, B=immediate) based on select S.
  Truth table:
    S | A | B | OUT
    0 | 0 | 0 |  0
    0 | 0 | 1 |  0
    0 | 1 | 0 |  1
    0 | 1 | 1 |  1   -> OUT = A when S=0
    1 | 0 | 0 |  0
    1 | 0 | 1 |  1
    1 | 1 | 0 |  0
    1 | 1 | 1 |  1   -> OUT = B when S=1

  Simplified Boolean for OUT:
    OUT = S'.A + S.B     (exactly the MUX equation)

This proves we understand combinational logic synthesis from K-maps / Boolean algebra.
"""


# ============================================================================
# HELPER FUNCTIONS (MUX, etc.)
# ============================================================================
def mux(sel, a, b):
    """
    2-to-1 Multiplexer.
    sel=0 -> a, sel=1 -> b
    This is pure combinational logic (no state).
    """
    return a if sel == 0 else b


def sign_extend(val, bits=8):
    """Sign-extend an 'bits'-bit value to a Python int (for negative offsets)."""
    if val & (1 << (bits - 1)):
        return val - (1 << bits)
    return val


# ============================================================================
# CPU SIMULATOR CLASS
# ============================================================================
class CPU:

    def __init__(self, memory_size=256, max_cycles=10000):
        self.memory = [0] * memory_size
        self.regs = [0, 0, 0, 0]          # R0, R1, R2, R3
        self.pc = 0
        self.cycle_count = 0
        self.max_cycles = max_cycles
        self.halted = False

        # Current instruction state (for visualization)
        self.current_instr = 0
        self.opcode = 0
        self.rd = 0
        self.rs1 = 0
        self.rs2_or_imm = 0

        # Control signals (printed every cycle for education)
        self.control = {}

        # ALU results
        self.alu_result = 0
        self.zero_flag = 0
        self.sign_flag = 0

        # For sequential logic demo (Day 2)
        self.prev_pc = 0

    def load_program(self, program_bytes, start_addr=0):
        """Load a flat list of bytes into memory starting at start_addr."""
        for i, byte in enumerate(program_bytes):
            addr = (start_addr + i) & 0xFF
            self.memory[addr] = byte & 0xFF
        print("[CPU] Loaded " + str(len(program_bytes)) + " bytes starting at 0x" + format(start_addr, '02X'))

    def load_hex_file(self, filename):
        """Load a .hex file. Supports:
           - One 16-bit instruction per line as 4 hex digits (e.g. 1405)
           - Or space/comma separated bytes (e.g. 05 14  ... or 0x05,0x14)
        """
        program = []
        with open(filename, 'r') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith(';') or line.startswith('#'):
                    continue
                # Try as 4-char hex word first (most common for assemblers)
                if len(line) == 4 and all(c in '0123456789ABCDEFabcdef' for c in line):
                    word = int(line, 16)
                    # Little endian: low byte first
                    program.append(word & 0xFF)
                    program.append((word >> 8) & 0xFF)
                else:
                    # Space or comma separated bytes
                    tokens = line.replace(',', ' ').split()
                    for tok in tokens:
                        tok = tok.strip().lower().replace('0x', '')
                        if tok:
                            program.append(int(tok, 16) & 0xFF)
        self.load_program(program)
        return len(program) // 2  # approx num instructions

    def fetch(self):
        """Fetch 16-bit instruction from memory[pc : pc+2], little-endian."""
        addr = self.pc & 0xFF
        low = self.memory[addr]
        high = self.memory[(addr + 1) & 0xFF]
        instr = (high << 8) | low
        self.current_instr = instr
        return instr

    def decode(self, instr):
        """Decode 16-bit instruction into fields and set control signals."""
        self.opcode = (instr >> 12) & 0xF
        self.rd = (instr >> 10) & 0x3
        self.rs1 = (instr >> 8) & 0x3
        field = instr & 0xFF
        self.rs2_or_imm = field

        # Reset control
        self.control = {
            'RegWrite': 0,
            'ALUSrc': 0,
            'ALUOp': ALU_PASS,
            'MemRead': 0,
            'MemWrite': 0,
            'Branch': 0,
            'Jump': 0,
            'PCSrc': 0,
        }

        # Control signal generation (the "Control Unit" - combinational logic)
        if self.opcode == OP_HLT:
            self.halted = True
            self.control['RegWrite'] = 0
        elif self.opcode == OP_LDI:
            self.control['RegWrite'] = 1
            self.control['ALUSrc'] = 1
            self.control['ALUOp'] = ALU_PASS
        elif self.opcode in (OP_ADD, OP_SUB, OP_AND, OP_OR):
            self.control['RegWrite'] = 1
            self.control['ALUSrc'] = 0
            if self.opcode == OP_ADD: self.control['ALUOp'] = ALU_ADD
            elif self.opcode == OP_SUB: self.control['ALUOp'] = ALU_SUB
            elif self.opcode == OP_AND: self.control['ALUOp'] = ALU_AND
            elif self.opcode == OP_OR:  self.control['ALUOp'] = ALU_OR
        elif self.opcode == OP_NOT:
            self.control['RegWrite'] = 1
            self.control['ALUSrc'] = 0
            self.control['ALUOp'] = ALU_NOT
        elif self.opcode == OP_LW:
            self.control['RegWrite'] = 1
            self.control['ALUSrc'] = 1
            self.control['ALUOp'] = ALU_ADD
            self.control['MemRead'] = 1
        elif self.opcode == OP_SW:
            self.control['RegWrite'] = 0
            self.control['ALUSrc'] = 1
            self.control['ALUOp'] = ALU_ADD
            self.control['MemWrite'] = 1
        elif self.opcode == OP_BEQ:
            self.control['RegWrite'] = 0
            self.control['ALUSrc'] = 1
            self.control['ALUOp'] = ALU_SUB
            self.control['Branch'] = 1
        elif self.opcode == OP_BGT:
            self.control['RegWrite'] = 0
            self.control['ALUSrc'] = 1
            self.control['ALUOp'] = ALU_SUB
            self.control['Branch'] = 1
        elif self.opcode == OP_JMP:
            self.control['RegWrite'] = 0
            self.control['ALUSrc'] = 0
            self.control['Jump'] = 1
            self.control['PCSrc'] = 1

    def execute_alu(self, a, b):
        """
        Execute the ALU operation.
        Returns (result, zero_flag, sign_flag)
        """
        alu_op = self.control.get('ALUOp', ALU_PASS)
        result = 0

        if alu_op == ALU_ADD:
            result = (a + b) & 0xFF
        elif alu_op == ALU_SUB:
            result = (a - b) & 0xFF
        elif alu_op == ALU_AND:
            result = (a & b) & 0xFF
        elif alu_op == ALU_OR:
            result = (a | b) & 0xFF
        elif alu_op == ALU_NOT:
            result = (~a) & 0xFF
        elif alu_op == ALU_PASS:
            result = b & 0xFF
        else:
            result = 0

        zero = 1 if result == 0 else 0
        sign = 1 if (result & 0x80) != 0 else 0

        self.alu_result = result
        self.zero_flag = zero
        self.sign_flag = sign
        return result, zero, sign

    def get_rs2_from_rtype(self):
        """For R-type, rs2 is in bits [7:6] of the 8-bit field."""
        return (self.rs2_or_imm >> 6) & 0x3

    def step(self):
        """
        Execute ONE full clock cycle (single-cycle datapath).
        Returns False if halted or max cycles reached.
        """
        if self.halted or self.cycle_count >= self.max_cycles:
            return False

        self.prev_pc = self.pc
        self.cycle_count += 1

        # Capture state BEFORE any changes this cycle
        regs_before = self.regs[:]

        # 1. FETCH
        instr = self.fetch()

        # 2. DECODE + CONTROL
        self.decode(instr)

        if self.halted:
            print("")
            print("[CPU] HLT instruction fetched at PC=0x" + format(self.prev_pc, '02X') + ". Halting.")
            return False

        # 3. READ REGISTERS (combinational)
        val_rs1 = regs_before[self.rs1]
        val_rs2 = 0
        imm = self.rs2_or_imm

        if self.opcode in (OP_ADD, OP_SUB, OP_AND, OP_OR):
            val_rs2 = regs_before[self.get_rs2_from_rtype()]

        # 4. EXECUTE (ALU)
        alu_b = mux(self.control['ALUSrc'], val_rs2, imm)
        alu_a = val_rs1

        # Special for SW: the store value is in 'rd' field
        store_value = regs_before[self.rd] if self.opcode == OP_SW else 0

        alu_result, z, s = self.execute_alu(alu_a, alu_b)

        # 5. MEMORY ACCESS
        mem_addr = alu_result & 0xFF
        mem_read_data = 0
        if self.control['MemRead']:
            mem_read_data = self.memory[mem_addr]
        if self.control['MemWrite']:
            self.memory[mem_addr] = store_value & 0xFF

        # 6. WRITEBACK
        write_value = 0
        if self.control['RegWrite']:
            if self.opcode == OP_LW:
                write_value = mem_read_data
            else:
                write_value = alu_result
            self.regs[self.rd] = write_value & 0xFF

        # 7. PC UPDATE
        next_pc = (self.pc + 2) & 0xFF

        if self.control.get('Jump', 0):
            next_pc = imm & 0xFF
        elif self.control.get('Branch', 0):
            rs1_val = regs_before[self.rs1]
            rs2_field = (self.rs2_or_imm >> 6) & 0x3
            rs2_val = regs_before[rs2_field]

            take_branch = False
            if self.opcode == OP_BEQ:
                take_branch = (rs1_val == rs2_val)
            elif self.opcode == OP_BGT:
                take_branch = (rs1_val > rs2_val)

            if take_branch:
                offset = sign_extend(self.rs2_or_imm)
                next_pc = (self.pc + 2 + offset) & 0xFF

        self.pc = next_pc

        # 8. VISUALIZATION
        self.print_datapath_state(mem_addr, mem_read_data, store_value, write_value, regs_before)

        return True

    def print_datapath_state(self, mem_addr, mem_read, store_val, wb_val, regs_before):
        """Print a clean, educational view of the entire datapath this cycle."""
        print("")
        print("=" * 70)
        print("CYCLE " + str(self.cycle_count).rjust(4) + "   |   PC=0x" + format(self.prev_pc, '02X') + " -> next=0x" + format(self.pc, '02X'))
        print("INSTR: 0x" + format(self.current_instr, '04X') + "   (binary: " + format(self.current_instr, '016b') + ")")
        print("  Opcode: " + format(self.opcode, '04b') + " (" + self._op_name() + ")")
        print("  Fields: Rd=" + str(self.rd) + "(" + REG_NAMES[self.rd] + ")  Rs1=" + str(self.rs1) + "(" + REG_NAMES[self.rs1] + ")  Field=0x" + format(self.rs2_or_imm, '02X'))

        print("")
        print("--- CONTROL SIGNALS (Control Unit output) ---")
        for k in self.control:
            print("  " + k.ljust(10) + ": " + str(self.control[k]))

        print("")
        print("--- DATAPATH ---")
        print("  Regs before: " + "  ".join(REG_NAMES[i] + "=" + str(regs_before[i]).rjust(3) + "(0x" + format(regs_before[i], '02X') + ")" for i in range(4)))

        rs2_display = self.get_rs2_from_rtype() if self.opcode in (OP_ADD, OP_SUB, OP_AND, OP_OR) else '-'
        alu_a = regs_before[self.rs1]
        alu_b_src = regs_before[rs2_display] if isinstance(rs2_display, int) else 0
        alu_b = mux(self.control.get('ALUSrc', 0), alu_b_src, self.rs2_or_imm)
        print("  ALU inputs: A=" + str(alu_a).rjust(3) + "(0x" + format(alu_a, '02X') + ")   B=" + str(alu_b).rjust(3) + "(0x" + format(alu_b, '02X') + ")   (ALUSrc=" + str(self.control.get('ALUSrc')) + ")")
        print("  ALU result: " + str(self.alu_result).rjust(3) + "(0x" + format(self.alu_result, '02X') + ")   Zero=" + str(self.zero_flag) + "   Sign=" + str(self.sign_flag))

        if self.control.get('MemRead'):
            print("  MEM READ : addr=0x" + format(mem_addr, '02X') + " -> data=" + str(mem_read).rjust(3) + "(0x" + format(mem_read, '02X') + ")")
        if self.control.get('MemWrite'):
            print("  MEM WRITE: addr=0x" + format(mem_addr, '02X') + " <- data=" + str(store_val).rjust(3) + "(0x" + format(store_val, '02X') + ")  [from " + REG_NAMES[self.rd] + "]")

        if self.control.get('RegWrite'):
            print("  WRITEBACK: " + REG_NAMES[self.rd] + " <- " + str(wb_val).rjust(3) + "(0x" + format(wb_val, '02X') + ")")

        print("  Regs after : " + "  ".join(REG_NAMES[i] + "=" + str(self.regs[i]).rjust(3) + "(0x" + format(self.regs[i], '02X') + ")" for i in range(4)))
        print("  Memory[0x40..0x47] (data area sample): " + str([hex(self.memory[i]) for i in range(0x40, 0x48)]))

    def _op_name(self):
        names = {
            OP_HLT: 'HLT', OP_LDI: 'LDI', OP_ADD: 'ADD', OP_SUB: 'SUB',
            OP_AND: 'AND', OP_OR: 'OR', OP_NOT: 'NOT', OP_LW: 'LW',
            OP_SW: 'SW', OP_BEQ: 'BEQ', OP_JMP: 'JMP', OP_BGT: 'BGT'
        }
        return names.get(self.opcode, '???')

    def run(self, delay=0.0):
        """Run until halt or max cycles."""
        print("")
        print("=" * 70)
        print("ECS-8 CPU SIMULATOR - SINGLE-CYCLE DATAPATH VISUALIZATION")
        print("=" * 70)
        print("Starting at PC=0x" + format(self.pc, '02X') + ". Delay between cycles: " + str(delay) + "s")
        print("")

        while self.step():
            if delay > 0:
                time.sleep(delay)

        print("")
        print("=" * 70)
        print("EXECUTION COMPLETE")
        print("  Total cycles: " + str(self.cycle_count))
        print("  Final PC: 0x" + format(self.pc, '02X'))
        print("  Final regs: " + " ".join(REG_NAMES[i] + "=" + str(self.regs[i]) + " (0x" + format(self.regs[i], '02X') + ")" for i in range(4)))
        print("  CPI = 1.0 (single-cycle design)")
        print("=" * 70)
        print("")

    def dump_memory(self, start=0, length=32):
        """Helper to dump memory region."""
        print("Memory dump 0x" + format(start, '02X') + "-0x" + format(start+length-1, '02X') + ":")
        for i in range(start, min(start + length, 256)):
            if i % 8 == 0:
                print("  0x" + format(i, '02X') + ": ", end="")
            print(format(self.memory[i], '02X') + " ", end="")
            if (i + 1) % 8 == 0:
                print()
        print()


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================
def main():
    if len(sys.argv) < 2:
        print("Usage: python3 src/cpu_simulator.py <program.hex> [delay_seconds]")
        print("Example: python3 src/cpu_simulator.py programs/demo.hex 0.3")
        sys.exit(1)

    hex_file = sys.argv[1]
    delay = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0

    cpu = CPU(max_cycles=5000)
    num_instr = cpu.load_hex_file(hex_file)
    cpu.run(delay=delay)


if __name__ == "__main__":
    main()