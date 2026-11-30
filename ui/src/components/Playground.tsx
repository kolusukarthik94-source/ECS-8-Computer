import { useEffect, useRef, useState } from 'react'
import { AlertTriangle, Loader2, Play, TerminalSquare, X } from 'lucide-react'

type Kind = 'asm' | 'vm'

const ASM_SAMPLE = `; Custom ECS-8 program — edit and run
LDI R1, 6
LDI R2, 7
ADD R3, R1, R2      ; R3 = 13
LDI R0, 0x40
SW R3, R0, 0        ; store 13 at address 0x40
HLT`

const VM_SAMPLE = `// Tiny stack VM program (result stays in R1)
push constant 5
push constant 6
add`

interface Props {
  open: boolean
  onClose: () => void
  onRun: (source: string, kind: Kind) => Promise<void>
}

export function Playground({ open, onClose, onRun }: Props) {
  const [kind, setKind] = useState<Kind>('asm')
  const [source, setSource] = useState(ASM_SAMPLE)
  const [error, setError] = useState<string | null>(null)
  const [running, setRunning] = useState(false)
  const editorRef = useRef<HTMLTextAreaElement>(null)

  useEffect(() => {
    if (open) editorRef.current?.focus()
  }, [open])

  useEffect(() => {
    if (!open) return
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose()
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [open, onClose])

  if (!open) return null

  const switchKind = (next: Kind) => {
    setKind(next)
    setSource(next === 'asm' ? ASM_SAMPLE : VM_SAMPLE)
    setError(null)
  }

  const submit = async () => {
    setRunning(true)
    setError(null)
    try {
      await onRun(source, kind)
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e))
    } finally {
      setRunning(false)
    }
  }

  return (
    <div
      className="overlay-fade fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4 backdrop-blur-sm"
      onClick={onClose}
      role="dialog"
      aria-modal="true"
      aria-label="Assembly playground"
    >
      <div
        className="card card-strong modal-pop modal-glow w-full max-w-3xl overflow-hidden shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/[0.08] px-4 py-3">
          <div className="flex items-center gap-2.5">
            <div className="grid h-9 w-9 place-items-center rounded-xl border border-white/10 bg-gradient-to-br from-cyan-400/20 to-emerald-400/10">
              <TerminalSquare className="h-5 w-5 text-cyan-300" />
            </div>
            <div>
              <div className="text-sm font-semibold text-white/90">Assembly Playground</div>
              <div className="text-[10px] text-white/45">Write ECS-8 code, assemble it, replay every cycle</div>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <div className="flex rounded-lg border border-white/10 bg-black/30 p-0.5">
              {(['asm', 'vm'] as Kind[]).map((k) => (
                <button
                  key={k}
                  type="button"
                  onClick={() => switchKind(k)}
                  className={
                    kind === k
                      ? 'rounded-md bg-white/[0.12] px-2.5 py-1 text-[11px] font-semibold text-white shadow-[0_0_18px_-8px_rgba(34,211,238,0.9)]'
                      : 'rounded-md px-2.5 py-1 text-[11px] text-white/50 hover:text-white/75'
                  }
                >
                  {k.toUpperCase()}
                </button>
              ))}
            </div>
            <button
              type="button"
              onClick={onClose}
              aria-label="Close playground"
              className="grid h-8 w-8 place-items-center rounded-lg text-white/50 hover:bg-white/[0.06] hover:text-white"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        </div>

        <div className="p-4">
          <textarea
            ref={editorRef}
            value={source}
            onChange={(e) => setSource(e.target.value)}
            onKeyDown={(e) => {
              if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') void submit()
            }}
            spellCheck={false}
            aria-label="Program source"
            className="editor h-72 w-full resize-none rounded-xl border border-white/10 bg-black/50 p-4 font-mono text-[12.5px] leading-relaxed text-white/85 outline-none"
          />

          {error && (
            <div className="mt-3 flex items-start gap-2 rounded-lg border border-rose-400/30 bg-rose-400/[0.08] px-3 py-2 text-[11.5px] text-rose-200">
              <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0" />
              <span className="whitespace-pre-wrap">{error}</span>
            </div>
          )}

          <div className="mt-3 flex flex-wrap items-center justify-between gap-3">
            <div className="flex flex-wrap items-center gap-x-2.5 gap-y-1.5 text-[10.5px] text-white/45">
              <span className="tabular">
                {source.split('\n').length} lines · {source.length} chars
              </span>
              <span className="text-white/15">·</span>
              <span className="flex items-center gap-1">
                <kbd className="kbd">Ctrl</kbd>
                <span>+</span>
                <kbd className="kbd">Enter</kbd>
                <span>run</span>
              </span>
              <span className="flex items-center gap-1">
                <kbd className="kbd">Esc</kbd>
                <span>close</span>
              </span>
            </div>
            <button
              type="button"
              onClick={() => void submit()}
              disabled={running || !source.trim()}
              className="btn-primary flex items-center gap-2 rounded-xl px-4 py-2 text-[12.5px] font-bold disabled:cursor-not-allowed disabled:opacity-40"
            >
              {running ? <Loader2 className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
              {running ? 'Assembling…' : 'Assemble & run'}
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
