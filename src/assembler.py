#!/usr/bin/env python3
"""
ECS_8 Two_Pass Assembler
========================

Converts human_readable .asm into machine code (.hex or raw bytes).

Features:
- Labels (forward and backward references)
- PC_relative offset calculation for BEQ / BGT (critical for branches)
- Immediate value parsing (decimal, hex 0x, negative)
- Error checking: unknown mnemonics, undefined labels, out_of_range immediates
- R_type vs I_type encoding exactly per docs/ISA.md

Usage:
    python3 src/assembler.py programs/demo.asm programs/demo.hex
    # Then run: python3 src/cpu_simulator.py programs/demo.hex

This proves understanding of:
- Machine language encoding
- Symbol table / two_pass assembly (syntax analysis + code generation)
- How assemblers resolve forward references (labels defined after use)

"""

import sys
import re
from typing import List, Dict, Tuple, Optional

# ============================================================================
# ISA DEFINITIONS (must stay in sync with ISA.md and cpu_simulator.py)
# ============================================================================

OPCODE_MAP = {
    'HLT': 0b0000,
    'LDI': 0b0001,
    'ADD': 0b0010,
    'SUB': 0b0011,
    'AND': 0b0100,
    'OR':  0b0101,
    'NOT': 0b0110,
    'LW':  0b0111,
    'SW':  0b1000,
    'BEQ': 0b1001,
    'JMP': 0b1010,
    'BGT': 0b1011,
}

REG_MAP = {
    'R0': 0, 'R1': 1, 'R2': 2, 'R3': 3,
    'r0': 0, 'r1': 1, 'r2': 2, 'r3': 3,
}

# Instructions that are R_type (use 3 registers, rs2 in field[7:6])
R_TYPE_OPS = {'ADD', 'SUB', 'AND', 'OR'}

# Instructions that are I_type (use 8_bit immediate / offset)
I_TYPE_OPS = {'LDI', 'LW', 'SW', 'BEQ', 'BGT', 'JMP', 'NOT'}

class AssemblerError(Exception):
    pass

class SymbolError(AssemblerError):
    pass

class SyntaxError(AssemblerError):
    pass

# ============================================================================
# ASSEMBLER CLASS
# ============================================================================

class Assembler:
    def __init__(self):
        self.symbol_table: Dict[str, int] = {}   # label -> byte address
        self.instructions: List[Tuple[int, str, List[str]]] = []  # (line_no, mnemonic, operands)
        self.current_pc: int = 0  # byte address (increments by 2 per instr)

    def reset(self):
        self.symbol_table.clear()
        self.instructions.clear()
        self.current_pc = 0

    def assemble_file(self, input_path: str, output_path: Optional[str] = None) -> List[int]:
        """
        Main entry: read .asm, assemble to list of bytes, optionally write .hex
        Returns the flat byte list (little_endian 16_bit words as two bytes each).
        """
        self.reset()
        
        # Read source
        with open(input_path, 'r') as f:
            lines = f.readlines()
        
        # Pass 1: Collect labels and instructions
        self._pass1(lines)
        
        # Pass 2: Generate machine code
        machine_code = self._pass2()
        
        # Write output if requested
        if output_path:
            self._write_hex(output_path, machine_code)
            print(f"[Assembler] Wrote {len(machine_code)//2} instructions ({len(machine_code)} bytes) to {output_path}")
        
        return machine_code

    def _pass1(self, lines: List[str]):
        """First pass: build symbol table, record instructions (strip labels & comments)."""
        self.current_pc = 0
        line_no = 0
        
        for raw_line in lines:
            line_no += 1
            line = raw_line.split(';')[0].strip()  # remove comments
            if not line:
                continue
            
            # Label detection: LABEL:   or LABEL :
            label_match = re.match(r'^([A_Za_z_][A_Za_z0_9_]*)\s*:\s*(.*)$', line)
            if label_match:
                label = label_match.group(1).upper()
                rest = label_match.group(2).strip()
                if label in self.symbol_table:
                    raise SymbolError(f"Line {line_no}: Duplicate label '{label}'")
                self.symbol_table[label] = self.current_pc
                if not rest:
                    continue
                line = rest  # continue with the instruction after label
            
            # Now parse instruction
            parts = re.split(r'[\s,]+', line.strip())
            if not parts or not parts[0]:
                continue
            
            mnemonic = parts[0].upper()
            operands = parts[1:]
            
            if mnemonic not in OPCODE_MAP:
                raise SyntaxError(f"Line {line_no}: Unknown mnemonic '{mnemonic}'")
            
            self.instructions.append((line_no, mnemonic, operands))
            self.current_pc += 2  # each instruction is 2 bytes

    def _pass2(self) -> List[int]:
        """Second pass: encode each instruction using symbol table for labels/offsets."""
        self.current_pc = 0  # reset for address tracking during encoding
        bytes_out: List[int] = []
        
        for line_no, mnemonic, operands in self.instructions:
            try:
                word = self._encode_instruction(mnemonic, operands, self.current_pc)
            except Exception as e:
                raise AssemblerError(f"Line {line_no}: {e}") from e
            
            # Little_endian: low byte first
            bytes_out.append(word & 0xFF)
            bytes_out.append((word >> 8) & 0xFF)
            
            self.current_pc += 2
        
        return bytes_out

    def _encode_instruction(self, mnemonic: str, operands: List[str], instr_addr: int) -> int:
        """Encode one instruction to 16_bit word."""
        opcode = OPCODE_MAP[mnemonic]
        rd = rs1 = field = 0
        
        if mnemonic == 'HLT':
            if operands:
                raise SyntaxError("HLT takes no operands")
            return opcode << 12
        
        elif mnemonic == 'LDI':
            if len(operands) != 2:
                raise SyntaxError("LDI requires Rd, Imm8")
            rd = self._parse_reg(operands[0])
            imm = self._parse_imm(operands[1])
            if not (0 <= imm <= 255):
                raise ValueError(f"Immediate {imm} out of 8_bit range (0_255) for LDI")
            field = imm
            return (opcode << 12) | (rd << 10) | (0 << 8) | field
        
        elif mnemonic in R_TYPE_OPS:
            if len(operands) != 3:
                raise SyntaxError(f"{mnemonic} requires Rd, Rs1, Rs2")
            rd = self._parse_reg(operands[0])
            rs1 = self._parse_reg(operands[1])
            rs2 = self._parse_reg(operands[2])
            field = (rs2 << 6) | 0   # rs2 in [7:6], rest 0
            return (opcode << 12) | (rd << 10) | (rs1 << 8) | field
        
        elif mnemonic == 'NOT':
            if len(operands) != 2:
                raise SyntaxError("NOT requires Rd, Rs1")
            rd = self._parse_reg(operands[0])
            rs1 = self._parse_reg(operands[1])
            field = 0
            return (opcode << 12) | (rd << 10) | (rs1 << 8) | field
        
        elif mnemonic in ('LW', 'SW'):
            if len(operands) != 3:
                raise SyntaxError(f"{mnemonic} requires Rdest/Rsrc, Rbase, Imm8")
            # For LW: Rd, Rs, Imm
            # For SW: Rt (source), Rs (base), Imm
            rd_or_rt = self._parse_reg(operands[0])
            rs = self._parse_reg(operands[1])
            imm = self._parse_imm(operands[2])
            if not (-128 <= imm <= 255):  # allow negative for offsets
                # For LW/SW we treat as unsigned 8_bit address calc, but allow signed input
                imm = imm & 0xFF
            field = imm & 0xFF
            return (opcode << 12) | (rd_or_rt << 10) | (rs << 8) | field
        
        elif mnemonic in ('BEQ', 'BGT'):
            if len(operands) != 3:
                raise SyntaxError(f"{mnemonic} requires Rs1, Rs2, label_or_offset")
            rs1 = self._parse_reg(operands[0])
            rs2 = self._parse_reg(operands[1])
            target = operands[2]
            
            if target.upper() in self.symbol_table:
                target_addr = self.symbol_table[target.upper()]
                # offset = target - (current_instr_addr + 2)
                offset = target_addr - (instr_addr + 2)
            else:
                # Direct numeric offset (for advanced use)
                offset = self._parse_imm(target)
            
            if not (-128 <= offset <= 127):
                raise ValueError(f"Branch offset {offset} out of 8_bit signed range (-128..127)")
            
            field = offset & 0xFF   # will be sign_extended in simulator
            return (opcode << 12) | (rs1 << 10) | (rs2 << 8) | field
        
        elif mnemonic == 'JMP':
            if len(operands) != 1:
                raise SyntaxError("JMP requires target (label or absolute addr)")
            target = operands[0]
            
            if target.upper() in self.symbol_table:
                target_addr = self.symbol_table[target.upper()]
                # For JMP we use absolute addressing (simple for educational ISA)
                imm = target_addr & 0xFF
            else:
                imm = self._parse_imm(target) & 0xFF
            
            field = imm
            return (opcode << 12) | (0 << 10) | (0 << 8) | field
        
        else:
            raise SyntaxError(f"Unhandled mnemonic {mnemonic}")

    def _parse_reg(self, token: str) -> int:
        token = token.strip().upper()
        if token not in REG_MAP:
            raise SyntaxError(f"Invalid register '{token}'. Use R0_R3")
        return REG_MAP[token]

    def _parse_imm(self, token: str) -> int:
        token = token.strip()
        try:
            if token.lower().startswith('0x'):
                return int(token, 16)
            return int(token, 0)  # handles decimal, 0b binary, etc.
        except ValueError:
            raise SyntaxError(f"Invalid immediate '{token}'")

    def _write_hex(self, path: str, bytes_out: List[int]):
        """Write one 16_bit instruction per line as 4 uppercase hex digits."""
        with open(path, 'w') as f:
            for i in range(0, len(bytes_out), 2):
                if i + 1 < len(bytes_out):
                    low = bytes_out[i]
                    high = bytes_out[i+1]
                    word = (high << 8) | low
                    f.write(f"{word:04X}\n")
                else:
                    f.write(f"{bytes_out[i]:02X}\n")

# ============================================================================
# STANDALONE CLI + ERROR DEMOS
# ============================================================================

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 src/assembler.py <input.asm> [output.hex]")
        print("If no output, prints the hex words to stdout.")
        sys.exit(1)
    
    asm_file = sys.argv[1]
    out_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    asm = Assembler()
    try:
        bytes_out = asm.assemble_file(asm_file, out_file)
        if not out_file:
            # Print hex words
            for i in range(0, len(bytes_out), 2):
                low = bytes_out[i]
                high = bytes_out[i+1]
                print(f"{(high<<8)|low:04X}")
    except AssemblerError as e:
        print(f"ASSEMBLER ERROR: {e}")
        sys.exit(2)

if __name__ == "__main__":
    main()
