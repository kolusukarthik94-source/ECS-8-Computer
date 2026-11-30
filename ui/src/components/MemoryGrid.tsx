import { hex } from '../lib/types'

interface Props {
  memory: number[]
  written: number[]
  pc: number
}

const REGIONS = [
  { label: 'Program', range: '0x00–0x3F', rgb: '34,211,238' },
  { label: 'Data RAM', range: '0x40–0x7F', rgb: '167,139,250' },
  { label: 'Stack / IO', range: '0x80–0xFF', rgb: '251,191,36' },
]

function regionOf(addr: number): string {
  if (addr < 0x40) return '34,211,238'
  if (addr < 0x80) return '167,139,250'
  return '251,191,36'
}

export function MemoryGrid({ memory, written, pc }: Props) {
  const writtenSet = new Set(written)

  return (
    <div className="card flex h-full flex-col p-4">
      <div className="mb-3 flex items-center justify-between">
        <span className="section-label">Unified Memory</span>
        <span className="font-mono text-[10px] text-white/30">256 bytes · 16×16</span>
      </div>

      <div
        className="grid flex-1 content-start gap-[3px]"
        style={{ gridTemplateColumns: 'repeat(16, minmax(0, 1fr))' }}
      >
        {memory.map((value, addr) => {
          const rgb = regionOf(addr)
          const intensity = value === 0 ? 0.06 : 0.2 + (value / 255) * 0.6
          const isWritten = writtenSet.has(addr)
          const isPc = addr === pc
          return (
            <div
              key={addr}
              className={`mem-cell ${isWritten ? 'is-written' : ''} ${isPc ? 'is-pc' : ''}`}
              style={{ backgroundColor: `rgba(${rgb},${intensity})` }}
              title={`0x${hex(addr)} · ${value} (0x${hex(value)})`}
            />
          )
        })}
      </div>

      <div className="mt-4 flex flex-wrap items-center gap-x-4 gap-y-1.5 border-t border-white/[0.06] pt-3">
        {REGIONS.map((r) => (
          <div key={r.label} className="flex items-center gap-1.5">
            <span
              className="h-2 w-2 rounded-sm"
              style={{ backgroundColor: `rgba(${r.rgb},0.8)` }}
            />
            <span className="text-[10px] text-white/45">{r.label}</span>
            <span className="font-mono text-[9px] text-white/25">{r.range}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
