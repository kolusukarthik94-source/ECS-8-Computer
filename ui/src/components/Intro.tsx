import { useCallback, useEffect, useState } from 'react'
import { ArrowRight } from 'lucide-react'

const GREETING = 'Hello, user.'

const PARTICLES = Array.from({ length: 12 }, (_, i) => ({
  left: `${(i * 41) % 100}%`,
  top: `${55 + ((i * 17) % 40)}%`,
  delay: `${(i % 6) * 0.9}s`,
  duration: `${5 + (i % 5)}s`,
  size: i % 3 === 0 ? 3 : 2,
}))

export function Intro({ onStart }: { onStart: () => void }) {
  const [leaving, setLeaving] = useState(false)
  const [count, setCount] = useState(() =>
    typeof window !== 'undefined' &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches
      ? GREETING.length
      : 0,
  )

  useEffect(() => {
    if (count >= GREETING.length) return
    const id = window.setTimeout(() => setCount((c) => c + 1), 65)
    return () => window.clearTimeout(id)
  }, [count])

  const start = useCallback(() => {
    if (leaving) return
    setLeaving(true)
    window.setTimeout(onStart, 700)
  }, [leaving, onStart])

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault()
        start()
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [start])

  const done = count >= GREETING.length

  return (
    <div
      className={`intro-screen${leaving ? ' is-leaving' : ''}`}
      role="dialog"
      aria-modal="true"
      aria-label="Welcome to ECS-8"
    >
      <div className="intro-grid" aria-hidden />
      <div className="intro-scan" aria-hidden />
      <div className="intro-particles" aria-hidden>
        {PARTICLES.map((p, i) => (
          <span
            key={i}
            className="intro-particle"
            style={{
              left: p.left,
              top: p.top,
              width: p.size,
              height: p.size,
              animationDelay: p.delay,
              animationDuration: p.duration,
            }}
          />
        ))}
      </div>

      <div className="intro-orb" aria-hidden>
        <span className="orb-ring" />
        <span className="orb-ring" />
        <span className="orb-ring" />
        <span className="orb-core" />
        <span className="orb-sat" />
        <span className="orb-sat orb-sat-alt" />
      </div>

      <div className="intro-content">
        <div className="intro-kicker">
          <span className="intro-kicker-line" />
          ECS-8 · Full-Stack Computer
          <span className="intro-kicker-line" />
        </div>

        <h1 className="intro-title" aria-label={GREETING}>
          {GREETING.slice(0, count)}
          <span className={`intro-caret${done ? ' is-done' : ''}`} aria-hidden />
        </h1>

        <p className="intro-sub">
          An 8-bit machine built from first principles — a stack VM, a two-pass assembler, and a
          single-cycle CPU you can replay cycle by cycle.
        </p>

        <div className="intro-chips">
          <span className="intro-chip">VM → ASM → HEX → CPU</span>
          <span className="intro-chip">8-bit ISA</span>
          <span className="intro-chip">256 B RAM</span>
          <span className="intro-chip">4 registers</span>
        </div>

        <div className="intro-cta-wrap">
          <span className="intro-cta-shell">
            <span className="intro-cta-ring" aria-hidden />
            <button type="button" onClick={start} className="btn-primary intro-cta">
              Enter the machine
              <ArrowRight className="h-4 w-4" />
            </button>
          </span>
        </div>

        <span className="intro-hint">
          press <kbd className="kbd">Enter</kbd> to begin
        </span>
      </div>

      <div className="intro-footer">
        <span>React + FastAPI</span>
        <span>·</span>
        <span>cycle-accurate simulation</span>
        <span>·</span>
        <span>single-cycle CPU</span>
      </div>
    </div>
  )
}
