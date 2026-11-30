import type { ReactNode } from 'react'
import { ChevronLeft, ChevronRight, FastForward, Pause, Play, RotateCcw } from 'lucide-react'

const SPEEDS = [0.5, 1, 2, 4]

interface Props {
  index: number
  total: number
  playing: boolean
  speed: number
  onIndex: (i: number) => void
  onToggle: () => void
  onReset: () => void
  onSpeed: (s: number) => void
  disabled: boolean
}

function IconButton({
  onClick,
  disabled,
  label,
  children,
}: {
  onClick: () => void
  disabled?: boolean
  label: string
  children: ReactNode
}) {
  return (
    <button
      type="button"
      aria-label={label}
      onClick={onClick}
      disabled={disabled}
      className="btn-ghost grid h-9 w-9 place-items-center rounded-lg disabled:cursor-not-allowed disabled:opacity-30"
    >
      {children}
    </button>
  )
}

export function Timeline({
  index,
  total,
  playing,
  speed,
  onIndex,
  onToggle,
  onReset,
  onSpeed,
  disabled,
}: Props) {
  const max = Math.max(total - 1, 0)
  const pct = max > 0 ? (Math.min(index, max) / max) * 100 : 0

  return (
    <div className="card p-4">
      <div className="mb-3 flex items-center justify-between">
        <span className="section-label">Cycle Timeline</span>
        <span className="font-mono text-[11px] tabular text-white/55">
          cycle <span className="text-blue-300">{total === 0 ? 0 : index + 1}</span>
          <span className="text-white/25"> / </span>
          {total}
        </span>
      </div>

      <input
        type="range"
        min={0}
        max={max}
        value={Math.min(index, max)}
        onChange={(e) => onIndex(Number(e.target.value))}
        disabled={disabled || total === 0}
        className="w-full"
        aria-label="Cycle position"
        style={{
            background: `linear-gradient(90deg, rgba(91,124,250,.95) 0%, rgba(227,191,122,.95) ${pct}%, rgba(255,255,255,.08) ${pct}%, rgba(255,255,255,.08) 100%)`,
        }}
      />

      <div className="mt-1 flex justify-between font-mono text-[9px] text-white/25">
        <span>0</span>
        <span>{max}</span>
      </div>

      <div className="mt-2 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-1.5">
          <IconButton
            label="Previous cycle"
            onClick={() => onIndex(Math.max(0, index - 1))}
            disabled={disabled || index <= 0}
          >
            <ChevronLeft className="h-4 w-4" />
          </IconButton>
          <button
            type="button"
            onClick={onToggle}
            disabled={disabled || total === 0}
            className="btn-primary flex h-9 items-center gap-2 rounded-lg px-4 text-[12px] font-semibold disabled:cursor-not-allowed disabled:opacity-30"
          >
            {playing ? <Pause className="h-4 w-4" /> : <Play className="h-4 w-4" />}
            {playing ? 'Pause' : 'Play'}
          </button>
          <IconButton
            label="Next cycle"
            onClick={() => onIndex(Math.min(max, index + 1))}
            disabled={disabled || index >= max}
          >
            <ChevronRight className="h-4 w-4" />
          </IconButton>
          <IconButton
            label="Jump to final cycle"
            onClick={() => onIndex(max)}
            disabled={disabled || index >= max}
          >
            <FastForward className="h-4 w-4" />
          </IconButton>
          <IconButton label="Reset" onClick={onReset} disabled={disabled}>
            <RotateCcw className="h-4 w-4" />
          </IconButton>
        </div>

        <div className="flex items-center gap-1">
          <span className="mr-1 text-[10px] uppercase tracking-wider text-white/40">speed</span>
          {SPEEDS.map((s) => (
            <button
              key={s}
              type="button"
              onClick={() => onSpeed(s)}
              className={[
                'rounded-md px-2 py-1 font-mono text-[11px] transition-colors',
                speed === s
                  ? 'bg-blue-400/15 text-blue-200 ring-1 ring-blue-400/40 shadow-[0_0_14px_-6px_rgba(91,124,250,0.9)]'
                  : 'text-white/40 hover:bg-white/[0.06] hover:text-white/70',
              ].join(' ')}
            >
              {s}x
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}
