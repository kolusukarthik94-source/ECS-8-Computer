import { useMemo, useState } from 'react'

interface Props {
  sources: {
    vm: string | null
    asm: string
    hex: string
  }
  activeHexLine: number
}

type Tab = 'vm' | 'asm' | 'hex'

const TABS: { id: Tab; label: string; file: string }[] = [
  { id: 'vm', label: 'VM', file: '.vm' },
  { id: 'asm', label: 'Assembly', file: '.asm' },
  { id: 'hex', label: 'Machine Code', file: '.hex' },
]

export function CodeViewer({ sources, activeHexLine }: Props) {
  const [tab, setTab] = useState<Tab>('asm')

  const available = TABS.filter((t) => (t.id === 'vm' ? sources.vm !== null : true))
  const current = available.some((t) => t.id === tab) ? tab : available[0]?.id ?? 'asm'

  const content = current === 'vm' ? (sources.vm ?? '') : current === 'asm' ? sources.asm : sources.hex
  const lines = useMemo(() => content.replace(/\r/g, '').split('\n'), [content])

  return (
    <div className="card overflow-hidden">
      <div className="flex items-center justify-between gap-3 border-b border-white/[0.06] px-4 py-2.5">
        <div className="flex items-center gap-1">
          {available.map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => setTab(t.id)}
              className={[
                'rounded-md px-2.5 py-1 text-[11px] font-medium transition-colors',
                current === t.id
                  ? 'bg-white/[0.08] text-white'
                  : 'text-white/40 hover:bg-white/[0.04] hover:text-white/70',
              ].join(' ')}
            >
              {t.label}
            </button>
          ))}
        </div>
        <span className="font-mono text-[10px] text-white/25">
          {lines.length} lines
        </span>
      </div>

      <div className="code-scroll py-2">
        {lines.map((line, i) => {
          const isActive = current === 'hex' && i === activeHexLine
          return (
            <div key={i} className={`code-line ${isActive ? 'is-active' : ''}`}>
              <span className="code-gutter">{i + 1}</span>
              <span className={line.trim().startsWith(';') ? 'text-white/30' : 'text-white/80'}>
                {line || ' '}
              </span>
            </div>
          )
        })}
      </div>
    </div>
  )
}
