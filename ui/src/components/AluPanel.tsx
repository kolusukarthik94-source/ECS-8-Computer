import { ALU_NAMES, hex, type Snapshot } from '../lib/types'

interface Props {
  snapshot: Snapshot | null
}

function Flag({ label, on }: { label: string; on: boolean }) {
  return (
    <div className={`flag-pill ${on ? 'is-on' : ''}`}>
      <span className="flag-dot" />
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
          <span className="font-mono text-[10px] tabular text-white/40">0x{hex(snapshot.instr, 4)}</span>
        )}
      </div>

      <div className="alu-screen p-3">
        <div className="relative z-10 flex items-center justify-between gap-3">
          <div className="min-w-0">
            <div className="mnemonic truncate font-mono text-lg font-semibold">
              {snapshot ? snapshot.mnemonic : '—'}
            </div>
            <div className="mt-0.5 font-mono text-[10px] tabular text-white/45">
              {snapshot ? snapshot.instr.toString(2).padStart(16, '0') : 'waiting for execution'}
            </div>
          </div>
          <div className="shrink-0 text-right">
            <div className="text-[10px] uppercase tracking-wider text-white/40">ALU result</div>
            <div className="font-mono text-xl font-bold tabular text-amber-200 text-glow">
              {snapshot ? snapshot.alu_result : '—'}
            </div>
          </div>
        </div>
      </div>

      <div className="mt-3 flex items-center gap-2">
        <Flag label="ZERO" on={!!snapshot?.zero} />
        <Flag label="SIGN" on={!!snapshot?.sign} />
        <div className="ml-auto font-mono text-[10px] tabular text-white/45">
          ALUOp:{' '}
          <span className="text-amber-300">
            {snapshot ? ALU_NAMES[snapshot.control.ALUOp] : '—'}
          </span>
        </div>
      </div>

      <div className="mt-3">
        <div className="mb-1.5 text-[10px] uppercase tracking-wider text-white/40">Control signals</div>
        <div className="grid grid-cols-4 gap-1.5">
          {signals.map(({ key, label }) => {
            const raw = control ? control[key] : 0
            const on = raw !== 0
            return (
              <div
                key={key}
                className={`signal-pill ${on ? 'is-on' : ''}`}
                title={`${label} = ${raw}`}
              >
                <div className="truncate">{label}</div>
                <div className={on ? 'text-cyan-300' : 'text-white/20'}>{raw}</div>
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}
