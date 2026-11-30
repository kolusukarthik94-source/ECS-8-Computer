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

export function hex(n: number, width = 2): string {
  return n.toString(16).toUpperCase().padStart(width, '0')
}

export function bin(n: number, width = 8): string {
  return (n & 0xff).toString(2).padStart(width, '0')
}
