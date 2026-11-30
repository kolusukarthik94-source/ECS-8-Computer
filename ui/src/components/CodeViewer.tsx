import { useMemo, useState } from 'react'
import type { ReactNode } from 'react'
import { Check, Copy } from 'lucide-react'

interface Props {
  sources: {
    vm: string | null
    asm: string
    hex: string
  }
  activeHexLine: number
}

type Tab = 'vm' | 'asm' | 'hex'

const TABS: { id: Tab; label: string }[] = [
  { id: 'vm', label: 'VM' },
  { id: 'asm', label: 'Assembly' },
  { id: 'hex', label: 'Machine Code' },
]

const ASM_KEYWORDS = new Set([
  'HLT',
  'LDI',
  'ADD',
  'SUB',
  'AND',
  'OR',
  'NOT',
  'LW',
  'SW',
  'BEQ',
  'JMP',
  'BGT',
])

const VM_KEYWORDS = new Set([
  'push',
  'pop',
  'add',
  'sub',
  'eq',
  'gt',
  'lt',
  'and',
  'or',
  'not',
  'neg',
  'if-goto',
  'goto',
  'label',
  'function',
  'call',
  'return',
])

function renderCode(line: string): ReactNode {
  const commentIdx = line.search(/;|\/\//)
  const code = commentIdx >= 0 ? line.slice(0, commentIdx) : line
  const comment = commentIdx >= 0 ? line.slice(commentIdx) : ''
  const parts = code.split(/(\s+|,)/)

  return (
    <>
      {parts.map((part, i) => {
        const token = part.trim()
        if (!token) return <span key={i}>{part}</span>

        let cls = 'tok-plain'
        if (token === ',') cls = 'tok-plain'
        else if (/^R[0-3]$/i.test(token)) cls = 'tok-reg'
        else if (/^0x[0-9a-f]+$/i.test(token) || /^\d+$/.test(token)) cls = 'tok-num'
        else if (/^[A-Za-z_][A-Za-z0-9_]*:$/.test(token)) cls = 'tok-label'
        else if (ASM_KEYWORDS.has(token.toUpperCase()) || VM_KEYWORDS.has(token.toLowerCase())) {
          cls = 'tok-mnemonic'
        }

        return (
          <span key={i} className={cls}>
            {part}
          </span>
        )
      })}
      {comment && <span className="tok-comment">{comment}</span>}
    </>
  )
}

export function CodeViewer({ sources, activeHexLine }: Props) {
  const [tab, setTab] = useState<Tab>('asm')
  const [copied, setCopied] = useState(false)

  const available = TABS.filter((t) => (t.id === 'vm' ? sources.vm !== null : true))
  const current = available.some((t) => t.id === tab) ? tab : (available[0]?.id ?? 'asm')

  const content = current === 'vm' ? (sources.vm ?? '') : current === 'asm' ? sources.asm : sources.hex
  const lines = useMemo(() => content.replace(/\r/g, '').split('\n'), [content])

  const copySource = async () => {
    try {
      await navigator.clipboard.writeText(content)
      setCopied(true)
      window.setTimeout(() => setCopied(false), 1600)
    } catch {
      setCopied(false)
    }
  }

  return (
    <div className="card overflow-hidden">
      <div className="flex items-center justify-between gap-3 border-b border-white/[0.06] px-4 py-2.5">
        <div className="flex items-center gap-1">
          {available.map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => setTab(t.id)}
              aria-pressed={current === t.id}
              className={[
                'rounded-md px-2.5 py-1 text-[11px] font-medium transition-colors',
                current === t.id
                  ? 'bg-white/[0.08] text-white shadow-[0_0_18px_-10px_rgba(34,211,238,0.9)] ring-1 ring-white/10'
                  : 'text-white/45 hover:bg-white/[0.04] hover:text-white/75',
              ].join(' ')}
            >
              {t.label}
            </button>
          ))}
        </div>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => void copySource()}
            aria-label="Copy source to clipboard"
            className="btn-ghost flex items-center gap-1.5 rounded-md px-2 py-1 text-[10px] font-medium text-white/50 hover:text-white/85"
          >
            {copied ? <Check className="h-3 w-3 text-emerald-300" /> : <Copy className="h-3 w-3" />}
            {copied ? 'Copied' : 'Copy'}
          </button>
          <span className="font-mono text-[10px] tabular text-white/35">{lines.length} lines</span>
        </div>
      </div>

      <div className="code-scroll py-2">
        {lines.map((line, i) => {
          const isActive = current === 'hex' && i === activeHexLine
          return (
            <div key={i} className={`code-line ${isActive ? 'is-active' : ''}`}>
              <span className="code-gutter">{i + 1}</span>
              {current === 'hex' ? (
                <span className="tok-hex">{line || ' '}</span>
              ) : (
                <span>{renderCode(line)}</span>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}
