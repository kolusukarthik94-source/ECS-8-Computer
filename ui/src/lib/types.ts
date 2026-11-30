export type ProgramKind = 'asm' | 'vm'

export interface ProgramInfo {
  id: string
  name: string
  description: string
  kind: ProgramKind
}

export interface ControlSignals {
  RegWrite: number
  ALUSrc: number
  ALUOp: number
  MemRead: number
  MemWrite: number
  Branch: number
  Jump: number
  PCSrc: number
}

export interface Snapshot {
  cycle: number
  pc: number
  next_pc: number
  instr: number
  mnemonic: string
  opcode: number
  rd: number
  rs1: number
  field: number
  control: ControlSignals
  alu_result: number
  zero: number
  sign: number
  regs: number[]
  writes: [number, number][]
  halted: boolean
}

export interface RunResult {
  id: string
  name: string
  description: string
  kind: ProgramKind
  sources: {
    vm: string | null
    asm: string
    hex: string
  }
  initial_memory: number[]
  snapshots: Snapshot[]
  final: {
    cycles: number
    halted: boolean
    pc: number
    regs: number[]
  }
}

export const ALU_NAMES: Record<number, string> = {
  0: 'ADD',
  1: 'SUB',
  2: 'AND',
  3: 'OR',
  4: 'NOT',
  5: 'PASS',
}

export const REG_NAMES = ['R0', 'R1', 'R2', 'R3']

export const OPCODE_COLORS = [
  '148,163,184',
  '56,189,248',
  '52,211,153',
  '251,113,133',
  '167,139,250',
  '232,121,249',
  '129,140,248',
  '251,191,36',
  '251,146,60',
  '163,230,53',
  '244,114,182',
  '45,212,191',
]

export const OPCODE_NAMES = ['HLT', 'LDI', 'ADD', 'SUB', 'AND', 'OR', 'NOT', 'LW', 'SW', 'BEQ', 'JMP', 'BGT']

export const OPCODE_DESCRIPTIONS: Record<string, string> = {
  HLT: 'Halt execution',
  LDI: 'Load immediate',
  ADD: 'Add registers',
  SUB: 'Subtract registers',
  AND: 'Bitwise AND',
  OR: 'Bitwise OR',
  NOT: 'Bitwise NOT',
  LW: 'Load word from memory',
  SW: 'Store word to memory',
  BEQ: 'Branch if equal',
  JMP: 'Jump to address',
  BGT: 'Branch if greater',
}

export function hex(n: number, width = 2): string {
  return n.toString(16).toUpperCase().padStart(width, '0')
}

export function bin(n: number, width = 8): string {
  return (n & 0xff).toString(2).padStart(width, '0')
}
