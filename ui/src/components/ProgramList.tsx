import { AlertTriangle, CheckCircle2, Loader2, Play, SquareTerminal } from 'lucide-react'
import { hex, type ProgramInfo, type RunResult } from '../lib/types'

interface Props {
  programs: ProgramInfo[]
  selected: string | null
  onSelect: (id: string) => void
  onRun: () => void
  onOpenPlayground: () => void
  loading: boolean
  error: string | null
  data: RunResult | null
}

function Stat({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="rounded-lg border border-white/[0.08] bg-white/[0.02] px-2 py-1.5 text-center transition-colors hover:border-white/[0.16] hover:bg-white/[0.04]">
      <div className="text-[9px] uppercase tracking-wider text-white/40">{label}</div>
      <div className="mt-0.5 font-mono text-[13px] font-semibold tabular text-white/90">{value}</div>
    </div>
  )
}

export function ProgramList({
  programs,
  selected,
  onSelect,
  onRun,
  onOpenPlayground,
  loading,
  error,
  data,
}: Props) {
  const initialLoading = programs.length === 0 && !error

  return (
    <div className="card p-3">
      <div className="mb-2 flex items-center justify-between px-1">
        <span className="section-label">Programs</span>
        <span className="font-mono text-[10px] tabular text-white/35">
          {initialLoading ? 'loading…' : `${programs.length} loaded`}
        </span>
      </div>

      {initialLoading ? (
        <div className="space-y-1.5" aria-hidden>
          {[0, 1, 2, 3].map((i) => (
            <div key={i} className="skeleton h-[54px]" />
          ))}
        </div>
      ) : (
        <div className="space-y-1.5">
          {programs.map((p) => {
            const active = p.id === selected
            return (
              <button
                key={p.id}
                type="button"
                onClick={() => onSelect(p.id)}
                aria-pressed={active}
                className={`program-card w-full rounded-xl px-3 py-2 text-left ${active ? 'program-active' : 'program-idle'}`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className={`text-[12.5px] font-semibold ${active ? 'text-white' : 'text-white/80'}`}>
                    {p.name}
                  </span>
                  <span
                    className={[
                      'rounded px-1.5 py-0.5 font-mono text-[9px] font-bold',
                      p.kind === 'vm'
                        ? 'bg-violet-400/15 text-violet-300'
                        : 'bg-cyan-400/15 text-cyan-300',
                    ].join(' ')}
                  >
                    {p.kind.toUpperCase()}
                  </span>
                </div>
                <p className="mt-0.5 text-[10.5px] leading-snug text-white/45">{p.description}</p>
              </button>
            )
          })}
        </div>
      )}

      <button
        type="button"
        onClick={onRun}
        disabled={!selected || loading}
        className="btn-primary mt-3 flex w-full items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-[13px] font-bold disabled:cursor-not-allowed disabled:opacity-40"
      >
        {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
        {loading ? 'Running pipeline…' : 'Run pipeline'}
      </button>

      <button
        type="button"
        onClick={onOpenPlayground}
        className="btn-ghost mt-2 flex w-full items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-[12px] font-semibold"
      >
        <SquareTerminal className="h-4 w-4" />
        Write your own
      </button>

      {error && (
        <div className="mt-3 flex items-start gap-2 rounded-lg border border-rose-400/30 bg-rose-400/[0.08] px-2.5 py-2 text-[11px] text-rose-200">
          <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {data && (
        <>
          <div className="mt-3 flex items-center justify-between gap-2 px-1 text-[10px]">
            <span className="flex items-center gap-1.5 text-emerald-300/90">
              <CheckCircle2 className="h-3 w-3" />
              Pipeline completed
            </span>
            <span className="truncate text-white/40">{data.name}</span>
          </div>
          <div className="mt-1.5 grid grid-cols-3 gap-1.5">
            <Stat label="Cycles" value={data.final.cycles} />
            <Stat label="Halted" value={data.final.halted ? 'Yes' : 'No'} />
            <Stat label="Final PC" value={`0x${hex(data.final.pc)}`} />
          </div>
        </>
      )}
    </div>
  )
}
