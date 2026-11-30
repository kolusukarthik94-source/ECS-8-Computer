import { OPCODE_COLORS, OPCODE_DESCRIPTIONS, OPCODE_NAMES } from '../lib/types'

export function IsaCard() {
  return (
    <div className="card p-4">
      <div className="mb-3 flex items-center justify-between">
        <span className="section-label">ISA Reference</span>
        <span className="font-mono text-[10px] text-white/35">12 opcodes</span>
      </div>

      <div className="grid grid-cols-3 gap-1.5">
        {OPCODE_NAMES.map((name, i) => (
          <div
            key={name}
            title={OPCODE_DESCRIPTIONS[name]}
            className="flex items-center gap-1.5 rounded-lg border border-white/[0.06] bg-white/[0.02] px-2 py-1.5 font-mono text-[10px] text-white/70 transition-all duration-200 hover:-translate-y-0.5 hover:border-white/[0.16] hover:bg-white/[0.05] hover:text-white"
          >
            <span
              className="h-1.5 w-1.5 shrink-0 rounded-full"
              style={{
                background: `rgb(${OPCODE_COLORS[i]})`,
                boxShadow: `0 0 8px rgba(${OPCODE_COLORS[i]},0.8)`,
              }}
            />
            {name}
          </div>
        ))}
      </div>

      <div className="mt-3 flex flex-wrap gap-x-3 gap-y-1 border-t border-white/[0.06] pt-2.5 font-mono text-[9.5px] text-white/40">
        <span>16-bit instr</span>
        <span>·</span>
        <span>4 × 8-bit regs</span>
        <span>·</span>
        <span>256 B RAM</span>
      </div>
    </div>
  )
}
