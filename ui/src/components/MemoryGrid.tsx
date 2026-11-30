import { Fragment, useState } from 'react'
import { hex, OPCODE_COLORS, OPCODE_NAMES } from '../lib/types'

interface Props {
  memory: number[]
  written: number[]
  pc: number
}

function mix(a: string, b: string, t: number): string {
  const pa = a.split(',').map(Number)
  const pb = b.split(',').map(Number)
  return pa.map((v, i) => Math.round(v + (pb[i] - v) * t)).join(',')
}

function cellVisual(addr: number, memory: number[], maxValue: number): { background: string; tip: string } {
  const value = memory[addr]

  if (addr < 0x40) {
    const base = addr & 0xfe
    const word = memory[base] | (memory[base + 1] << 8)
    if (word === 0) {
      return { background: 'rgba(148,163,184,0.05)', tip: `0x${hex(addr)} · empty` }
    }
    const opcode = (memory[base + 1] >> 4) & 0xf
    const rgb = OPCODE_COLORS[opcode] ?? OPCODE_COLORS[0]
    const alpha = addr % 2 === 0 ? 0.66 : 0.36
    return {
      background: `linear-gradient(180deg, rgba(255,255,255,.16), rgba(${rgb},${alpha}) 55%, rgba(${rgb},${alpha * 0.6}))`,
      tip: `0x${hex(addr)} · ${OPCODE_NAMES[opcode] ?? '???'} (0x${hex(value)})`,
    }
  }

  const t = value / maxValue
  const isData = addr < 0x80
  if (value === 0) {
    return {
      background: 'rgba(148,163,184,0.04)',
      tip: `0x${hex(addr)} · 0 · ${isData ? 'data' : 'stack'}`,
    }
  }
  const rgb = isData ? mix('167,139,250', '244,114,182', t) : mix('251,191,36', '251,113,133', t)
  const alpha = 0.18 + t * 0.64
  return {
    background: `rgba(${rgb},${alpha})`,
    tip: `0x${hex(addr)} · ${value} (0x${hex(value)}) · ${isData ? 'data' : 'stack'}`,
  }
}

export function MemoryGrid({ memory, written, pc }: Props) {
  const [hovered, setHovered] = useState<number | null>(null)
  const writtenSet = new Set(written)
  const maxValue = Math.max(1, ...memory.slice(0x40))
  const rows = Array.from({ length: 16 }, (_, i) => i)
  const cols = Array.from({ length: 16 }, (_, i) => i)

  const hoveredRegion =
    hovered === null ? '' : hovered < 0x40 ? 'program' : hovered < 0x80 ? 'data' : 'stack'

  return (
    <div className="card flex h-full flex-col p-4">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <span className="section-label">Unified Memory</span>
        <span className="font-mono text-[10px] tabular text-white/45">
          {hovered !== null
            ? `0x${hex(hovered)} · ${memory[hovered]} (0x${hex(memory[hovered])}) · ${hoveredRegion}`
            : 'hover a byte to inspect'}
        </span>
      </div>

      <div
        className="mem-grid"
        onMouseLeave={() => setHovered(null)}
        role="img"
        aria-label="16 by 16 memory map showing program, data, and stack regions"
      >
        <div className="mem-label" aria-hidden />
        {cols.map((c) => (
          <div key={`c${c}`} className="mem-label" aria-hidden>
            {hex(c, 1)}
          </div>
        ))}

        {rows.map((r) => (
          <Fragment key={r}>
            <div className="mem-label" aria-hidden>
              {hex(r * 16)}
            </div>
            {cols.map((c) => {
              const addr = r * 16 + c
              const visual = cellVisual(addr, memory, maxValue)
              const region = addr < 0x40 ? 'program' : addr < 0x80 ? 'data' : 'stack'
              const isRow = hovered !== null && hovered >> 4 === r
              const isCol = hovered !== null && (hovered & 0xf) === c

              return (
                <div
                  key={addr}
                  className={[
                    'mem-cell',
                    `region-${region}`,
                    writtenSet.has(addr) ? 'is-written' : '',
                    addr === pc ? 'is-pc' : '',
                    isRow ? 'is-row' : '',
                    isCol ? 'is-col' : '',
                  ]
                    .filter(Boolean)
                    .join(' ')}
                  style={{ background: visual.background }}
                  data-tip={visual.tip}
                  onMouseEnter={() => setHovered(addr)}
                />
              )
            })}
          </Fragment>
        ))}
      </div>

      <div className="mt-4 flex flex-wrap items-center gap-x-4 gap-y-2 border-t border-white/[0.06] pt-3">
        <div className="flex items-center gap-1.5">
          <span
            className="legend-swatch"
            style={{ background: 'linear-gradient(120deg, #38bdf8, #34d399, #a78bfa, #fb7185)' }}
          />
          <span className="text-[10px] text-white/55">Program</span>
          <span className="font-mono text-[9px] text-white/35">0x00–0x3F</span>
        </div>
        <div className="flex items-center gap-1.5">
          <span className="legend-swatch" style={{ background: 'linear-gradient(120deg, #a78bfa, #f472b6)' }} />
          <span className="text-[10px] text-white/55">Data</span>
          <span className="font-mono text-[9px] text-white/35">0x40–0x7F</span>
        </div>
        <div className="flex items-center gap-1.5">
          <span className="legend-swatch" style={{ background: 'linear-gradient(120deg, #fbbf24, #fb7185)' }} />
          <span className="text-[10px] text-white/55">Stack / IO</span>
          <span className="font-mono text-[9px] text-white/35">0x80–0xFF</span>
        </div>
        <div className="ml-auto flex items-center gap-3">
          <div className="flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 rounded-[3px] border border-cyan-300/80 shadow-[0_0_8px_rgba(34,211,238,.8)]" />
            <span className="text-[10px] text-white/45">PC</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 rounded-full bg-emerald-400/80 shadow-[0_0_8px_rgba(52,211,153,.8)]" />
            <span className="text-[10px] text-white/45">write</span>
          </div>
        </div>
      </div>
    </div>
  )
}
