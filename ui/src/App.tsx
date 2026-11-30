import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { AluPanel } from './components/AluPanel'
import { CodeViewer } from './components/CodeViewer'
import { Intro } from './components/Intro'
import { MemoryGrid } from './components/MemoryGrid'
import { PipelineStrip } from './components/PipelineStrip'
import { Playground } from './components/Playground'
import { IsaCard } from './components/IsaCard'
import { ProgramList } from './components/ProgramList'
import { RegistersPanel } from './components/RegistersPanel'
import { Timeline } from './components/Timeline'
import { TopBar } from './components/TopBar'
import { fetchPrograms, runProgram, runSource } from './lib/api'
import type { ProgramInfo, RunResult } from './lib/types'

export default function App() {
  const [programs, setPrograms] = useState<ProgramInfo[]>([])
  const [selected, setSelected] = useState<string | null>(null)
  const [data, setData] = useState<RunResult | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [index, setIndex] = useState(0)
  const [playing, setPlaying] = useState(false)
  const [speed, setSpeed] = useState(1)
  const [playgroundOpen, setPlaygroundOpen] = useState(false)
  const [introOpen, setIntroOpen] = useState(() => {
    if (new URLSearchParams(window.location.search).get('intro') === '0') return false
    try {
      return window.sessionStorage.getItem('ecs8-intro') !== '1'
    } catch {
      return true
    }
  })

  const dismissIntro = useCallback(() => {
    setIntroOpen(false)
    try {
      window.sessionStorage.setItem('ecs8-intro', '1')
    } catch {}
  }, [])

  useEffect(() => {
    if (!introOpen) return
    const previous = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    return () => {
      document.body.style.overflow = previous
    }
  }, [introOpen])

  useEffect(() => {
    const requested = new URLSearchParams(window.location.search).get('program')
    fetchPrograms()
      .then((list) => {
        setPrograms(list)
        const initial = list.find((p) => p.id === requested) ?? list[0]
        if (initial) setSelected(initial.id)
      })
      .catch((e: unknown) => setError(e instanceof Error ? e.message : String(e)))
  }, [])

  const run = useCallback(async (id: string) => {
    setLoading(true)
    setError(null)
    try {
      const result = await runProgram(id)
      setData(result)
      setIndex(0)
      setPlaying(true)
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : String(e))
    } finally {
      setLoading(false)
    }
  }, [])

  const runCustom = useCallback(async (source: string, kind: 'asm' | 'vm') => {
    const result = await runSource(source, kind)
    setData(result)
    setSelected(null)
    setError(null)
    setIndex(0)
    setPlaying(true)
    setPlaygroundOpen(false)
  }, [])

  const autoRan = useRef(false)
  useEffect(() => {
    if (!introOpen && !autoRan.current && selected && !data && !loading) {
      autoRan.current = true
      void run(selected)
    }
  }, [selected, data, loading, run, introOpen])

  useEffect(() => {
    if (!playing || !data) return
    const id = window.setInterval(() => {
      setIndex((i) => {
        if (i >= data.snapshots.length - 1) {
          setPlaying(false)
          return i
        }
        return i + 1
      })
    }, 650 / speed)
    return () => window.clearInterval(id)
  }, [playing, speed, data])

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (playgroundOpen || !data) return
      const target = e.target as HTMLElement | null
      if (
        target &&
        (target.tagName === 'INPUT' ||
          target.tagName === 'TEXTAREA' ||
          target.tagName === 'SELECT' ||
          target.tagName === 'BUTTON' ||
          target.tagName === 'A' ||
          target.isContentEditable)
      ) {
        return
      }

      const max = data.snapshots.length - 1
      if (max < 0) return

      if (e.key === 'ArrowLeft') {
        e.preventDefault()
        setPlaying(false)
        setIndex((i) => Math.max(0, Math.min(i, max) - 1))
      } else if (e.key === 'ArrowRight') {
        e.preventDefault()
        setPlaying(false)
        setIndex((i) => Math.min(max, Math.min(i, max) + 1))
      } else if (e.key === ' ') {
        e.preventDefault()
        if (!playing && index >= max) {
          setIndex(0)
          setPlaying(true)
        } else {
          setPlaying((p) => !p)
        }
      }
    }

    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [data, playgroundOpen, playing, index])

  useEffect(() => {
    const root = document.documentElement
    let raf = 0
    let card: HTMLElement | null = null
    let px = 0
    let py = 0

    const apply = () => {
      raf = 0
      root.style.setProperty('--mx', `${px}px`)
      root.style.setProperty('--my', `${py}px`)
      if (!card) return
      const rect = card.getBoundingClientRect()
      card.style.setProperty('--cx', `${px - rect.left}px`)
      card.style.setProperty('--cy', `${py - rect.top}px`)
    }

    const onMove = (e: PointerEvent) => {
      px = e.clientX
      py = e.clientY

      const target = e.target as HTMLElement | null
      const next = (target?.closest('.card') as HTMLElement | null) ?? null
      if (next !== card) {
        if (card) {
          card.style.removeProperty('--cx')
          card.style.removeProperty('--cy')
        }
        card = next
      }

      if (!raf) raf = window.requestAnimationFrame(apply)
    }

    window.addEventListener('pointermove', onMove, { passive: true })
    return () => {
      window.removeEventListener('pointermove', onMove)
      if (raf) window.cancelAnimationFrame(raf)
    }
  }, [])

  const snapshots = data?.snapshots ?? []
  const total = snapshots.length
  const safeIndex = total > 0 ? Math.min(index, total - 1) : 0
  const snapshot = total > 0 ? snapshots[safeIndex] : null
  const previousRegs = safeIndex > 0 ? snapshots[safeIndex - 1].regs : null

  const memory = useMemo(() => {
    if (!data) return Array<number>(256).fill(0)
    const mem = [...data.initial_memory]
    for (let i = 0; i <= safeIndex; i++) {
      for (const [addr, value] of data.snapshots[i].writes) mem[addr] = value
    }
    return mem
  }, [data, safeIndex])

  const written = snapshot?.writes.map(([addr]) => addr) ?? []
  const cycle = snapshot?.cycle ?? 0
  const pc = snapshot?.pc ?? 0
  const activeHexLine = snapshot ? Math.floor(pc / 2) : -1

  return (
    <>
      <div className="app-bg" />
      <div className="spotlight" aria-hidden />
      <div className="min-h-screen" key={introOpen ? 'intro' : 'live'} inert={introOpen}>
        <TopBar cycle={cycle} pc={pc} />

        <main className="mx-auto max-w-[1560px] px-4 py-5 lg:px-8">
          <div className="grid grid-cols-1 gap-5 xl:grid-cols-[310px_minmax(0,1fr)]">
            <aside className="rise space-y-4" style={{ animationDelay: '60ms' }}>
              <ProgramList
                programs={programs}
                selected={selected}
                onSelect={(id) => {
                  setSelected(id)
                  window.history.replaceState(null, '', `?program=${id}`)
                  void run(id)
                }}
                onRun={() => selected && void run(selected)}
                onOpenPlayground={() => setPlaygroundOpen(true)}
                loading={loading}
                error={error}
                data={data}
              />
              <IsaCard />
            </aside>

            <section className="min-w-0 space-y-4">
              <div className="rise" style={{ animationDelay: '100ms' }}>
                <PipelineStrip kind={data?.kind ?? null} ready={!!data} cycle={cycle} total={total} />
              </div>

              <div className="grid gap-4 lg:grid-cols-[minmax(0,1fr)_minmax(0,1.05fr)]">
                <div className="rise space-y-4" style={{ animationDelay: '150ms' }}>
                  <RegistersPanel regs={snapshot?.regs ?? [0, 0, 0, 0]} previous={previousRegs} />
                  <AluPanel snapshot={snapshot} />
                </div>
                <div className="rise h-full" style={{ animationDelay: '190ms' }}>
                  <MemoryGrid memory={memory} written={written} pc={pc} />
                </div>
              </div>

              <div className="rise" style={{ animationDelay: '230ms' }}>
                <Timeline
                  index={safeIndex}
                  total={total}
                  playing={playing}
                  speed={speed}
                  onIndex={(i) => {
                    setPlaying(false)
                    setIndex(i)
                  }}
                  onToggle={() => setPlaying((p) => !p)}
                  onReset={() => {
                    setPlaying(false)
                    setIndex(0)
                  }}
                  onSpeed={setSpeed}
                  disabled={!data}
                />
              </div>

              {data && (
                <div className="rise" style={{ animationDelay: '270ms' }}>
                  <CodeViewer sources={data.sources} activeHexLine={activeHexLine} />
                </div>
              )}
            </section>
          </div>
        </main>

        <footer className="mx-auto flex max-w-[1560px] flex-wrap items-center justify-between gap-2 px-4 pb-8 pt-1 text-[10px] text-white/35 lg:px-8">
          <span>ECS-8 · VM → ASM → HEX → CPU</span>
          <span className="flex items-center gap-1.5">
            <kbd className="kbd">←</kbd>
            <kbd className="kbd">→</kbd>
            <span className="mr-2">step</span>
            <kbd className="kbd">space</kbd>
            <span>play / pause</span>
          </span>
        </footer>
      </div>

      {introOpen && <Intro onStart={dismissIntro} />}

      <Playground
        open={playgroundOpen}
        onClose={() => setPlaygroundOpen(false)}
        onRun={runCustom}
      />
    </>
  )
}
