import { bin, hex, REG_NAMES } from '../lib/types'

interface Props {
  regs: number[]
  previous: number[] | null
}

const REG_BARS = [
  'linear-gradient(90deg, #22d3ee, #38bdf8)',
  'linear-gradient(90deg, #34d399, #a3e635)',
  'linear-gradient(90deg, #a78bfa, #e879f9)',
  'linear-gradient(90deg, #fbbf24, #fb7185)',
]

export function RegistersPanel({ regs, previous }: Props) {
  return (
    <div className="card p-4">
      <div className="mb-3 flex items-center justify-between">
        <span className="section-label">Register File</span>
        <span className="font-mono text-[10px] text-white/40">4 × 8-bit</span>
      </div>

      <div className="grid grid-cols-2 gap-2.5">
        {regs.map((value, i) => {
          const changed = previous !== null && previous[i] !== value
          return (
            <div
              key={i}
              className={[
                'reg-card rounded-xl border p-2.5',
                changed
                  ? 'border-emerald-400/60 bg-emerald-400/[0.08] shadow-[0_0_24px_-10px_rgba(52,211,153,0.9)]'
                  : 'border-white/[0.07] bg-white/[0.02]',
              ].join(' ')}
            >
              <div className="flex items-baseline justify-between">
                <span className="font-mono text-[11px] font-semibold text-white/55">{REG_NAMES[i]}</span>
                <span className="font-mono text-[10px] tabular text-white/40">{bin(value)}</span>
              </div>
              <div
                key={`${i}-${value}`}
                className={`reg-value mt-0.5 font-mono text-2xl font-bold leading-none tabular ${changed ? 'is-changed' : ''}`}
              >
                {value}
              </div>
              <div className="mt-1 font-mono text-[10px] tabular text-cyan-300/90">0x{hex(value)}</div>
              <div className="reg-bar mt-2">
                <div style={{ width: `${(value / 255) * 100}%`, background: REG_BARS[i] }} />
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
