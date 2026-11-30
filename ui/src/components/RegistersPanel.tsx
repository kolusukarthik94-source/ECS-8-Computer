import { bin, hex, REG_NAMES } from '../lib/types'

interface Props {
  regs: number[]
  previous: number[] | null
}

export function RegistersPanel({ regs, previous }: Props) {
  return (
    <div className="card p-4">
      <div className="mb-3 flex items-center justify-between">
        <span className="section-label">Register File</span>
        <span className="font-mono text-[10px] text-white/30">4 × 8-bit</span>
      </div>

      <div className="grid grid-cols-2 gap-2.5">
        {regs.map((value, i) => {
          const changed = previous !== null && previous[i] !== value
          return (
            <div
              key={i}
              className={[
                'rounded-xl border p-2.5 transition-colors duration-200',
                changed
                  ? 'border-emerald-400/60 bg-emerald-400/[0.08]'
                  : 'border-white/[0.07] bg-white/[0.02]',
              ].join(' ')}
            >
              <div className="flex items-baseline justify-between">
                <span className="font-mono text-[11px] font-semibold text-white/45">{REG_NAMES[i]}</span>
                <span className="font-mono text-[10px] text-white/30">{bin(value)}</span>
              </div>
              <div
                key={`${i}-${value}`}
                className={[
                  'mt-0.5 font-mono text-2xl font-bold leading-none',
                  changed ? 'animate-[pulse_0.6s_ease-out_1] text-emerald-200' : 'text-white/90',
                ].join(' ')}
              >
                {value}
              </div>
              <div className="mt-1 font-mono text-[10px] text-cyan-300/80">0x{hex(value)}</div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
