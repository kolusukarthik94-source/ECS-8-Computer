import { Binary, Braces, Cpu, TerminalSquare } from 'lucide-react'
import type { ProgramKind } from '../lib/types'

const STAGES = [
  { id: 'vm', label: 'VM', hint: 'Stack language', icon: TerminalSquare, color: 'text-violet-300' },
  { id: 'asm', label: 'Assembly', hint: '.asm source', icon: Braces, color: 'text-cyan-300' },
  { id: 'hex', label: 'Machine Code', hint: '.hex bytes', icon: Binary, color: 'text-emerald-300' },
  { id: 'cpu', label: 'ECS-8 CPU', hint: 'Single-cycle', icon: Cpu, color: 'text-amber-300' },
] as const

interface Props {
  kind: ProgramKind | null
  ready: boolean
  cycle: number
  total: number
}

export function PipelineStrip({ kind, ready, cycle, total }: Props) {
  return (
    <div className="card flex flex-wrap items-center gap-2 p-3">
      {STAGES.map((stage, i) => {
        const skipped = stage.id === 'vm' && kind !== 'vm'
        const active = ready && !skipped

        return (
          <div key={stage.id} className="flex flex-1 items-center gap-2">
            <div
              className={[
                'stage-card flex min-w-0 flex-1 items-center gap-2.5 rounded-xl border px-3 py-2',
                skipped
                  ? 'border-white/[0.05] bg-transparent opacity-35'
                  : active
                    ? 'is-active border-white/[0.12] bg-white/[0.05]'
                    : 'border-white/[0.06] bg-white/[0.015]',
              ].join(' ')}
            >
              <stage.icon className={`h-4 w-4 shrink-0 ${skipped ? 'text-white/30' : stage.color}`} />
              <div className="min-w-0">
                <div className="truncate text-[12px] font-semibold text-white/90">{stage.label}</div>
                <div className="truncate text-[10px] text-white/45">{stage.hint}</div>
              </div>
              {active && (
                <div className="live-dot ml-auto h-1.5 w-1.5 shrink-0 rounded-full bg-emerald-400 shadow-[0_0_8px_rgba(52,211,153,0.9)]" />
              )}
            </div>
            {i < STAGES.length - 1 && (
              <div className={`pipe-link ${active ? 'is-active' : ''}`} aria-hidden />
            )}
          </div>
        )
      })}
      {ready && total > 0 && (
        <div className="ml-auto hidden shrink-0 rounded-lg border border-white/10 bg-white/[0.03] px-2.5 py-1 font-mono text-[10px] text-white/55 xl:block">
          {Math.round((cycle / total) * 100)}%
        </div>
      )}
    </div>
  )
}
