import { ALU_NAMES, hex, type Snapshot } from '../lib/types'

interface Props {
  snapshot: Snapshot | null
}

function Flag({ label, on }: { label: string; on: boolean }) {
  return (
    <div
      className={[
        'flex items-center gap-1.5 rounded-lg border px-2 py-1 font-mono text-[10px] font-semibold transition-colors',
        on
          ? 'border-emerald-400/50 bg-emerald-400/10 text-emerald-300'
          : 'border-white/[0.07] bg-white/[0.02] text-white/30',
      ].join(' ')}
    >
      <span
        className={`h-1.5 w-1.5 rounded-full ${on ? 'bg-emerald-400 shadow-[0_0_6px_rgba(52,211,153,0.9)]' : 'bg-white/20'}`}
      />
      {label}
    </div>
  )
}

export function AluPanel({ snapshot }: Props) {
  const control = snapshot?.control
  const signals: { key: keyof NonNullable<typeof control>; label: string }[] = [
    { key: 'RegWrite', label: 'RegWrite' },
    { key: 'ALUSrc', label: 'ALUSrc' },
    { key: 'ALUOp', label: 'ALUOp' },
    { key: 'MemRead', label: 'MemRead' },
    { key: 'MemWrite', label: 'MemWrite' },
    { key: 'Branch', label: 'Branch' },
    { key: 'Jump', label: 'Jump' },
    { key: 'PCSrc', label: 'PCSrc' },
  ]

  return (
    <div className="card p-4">
      <div className="mb-3 flex items-center justify-between">
        <span className="section-label">Datapath · ALU · Control</span>
        {snapshot && (
          <span className="font-mono text-[10px] text-white/30">
            0x{hex(snapshot.instr, 4)}
          </span>
        )}
      </div>

      <div className="rounded-xl border border-white/[0.07] bg-black/30 p-3">
        <div className="flex items-center justify-between gap-3">
          <div className="min-w-0">
            <div className="truncate font-mono text-lg font-semibold text-white/90">
              {snapshot ? snapshot.mnemonic : '—'}
            </div>
            <div className="mt-0.5 font-mono text-[10px] text-white/35">
              {snapshot ? `${snapshot.instr.toString(2).padStart(16, '0')}` : 'waiting for execution'}
            </div>
          </div>
          <div className="shrink-0 text-right">
            <div className="text-[10px] uppercase tracking-wider text-white/30">ALU result</div>
            <div className="font-mono text-xl font-bold text-cyan-300">
              {snapshot ? snapshot.alu_result : '—'}
            </div>
          </div>
        </div>
      </div>

      <div className="mt-3 flex items-center gap-2">
        <Flag label="ZERO" on={!!snapshot?.zero} />
        <Flag label="SIGN" on={!!snapshot?.sign} />
        <div className="ml-auto font-mono text-[10px] text-white/35">
          ALUOp: <span className="text-amber-300">{snapshot ? ALU_NAMES[snapshot.control.ALUOp] : '—'}</span>
        </div>
      </div>

      <div className="mt-3">
        <div className="mb-1.5 text-[10px] uppercase tracking-wider text-white/30">Control signals</div>
        <div className="grid grid-cols-4 gap-1.5">
          {signals.map(({ key, label }) => {
            const raw = control ? control[key] : 0
            const on = raw !== 0
            return (
              <div
                key={key}
                className={[
                  'rounded-md border px-1.5 py-1 text-center font-mono text-[9.5px] transition-colors',
                  on
                    ? 'border-cyan-400/40 bg-cyan-400/10 text-cyan-200'
                    : 'border-white/[0.06] bg-white/[0.015] text-white/25',
                ].join(' ')}
                title={`${label} = ${raw}`}
              >
                <div className="truncate">{label}</div>
                <div className={on ? 'text-cyan-300' : 'text-white/20'}>{key === 'ALUOp' ? raw : raw}</div>
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}
