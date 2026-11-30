import type { ReactNode } from 'react'
import { Cpu } from 'lucide-react'

function Pill({ children }: { children: ReactNode }) {
  return (
    <span className="hidden rounded-lg border border-white/[0.12] bg-white/[0.03] px-2.5 py-1 text-[11px] font-medium text-white/65 sm:inline-block">
      {children}
    </span>
  )
}

interface Props {
  cycle: number
  pc: number
}

export function TopBar({ cycle, pc }: Props) {
  return (
    <header className="rise flex flex-wrap items-center justify-between gap-4 border-b border-white/[0.08] px-5 py-4 lg:px-8">
      <div className="flex items-center gap-3">
        <div className="logo-ring grid h-11 w-11 place-items-center rounded-2xl border border-white/10 bg-gradient-to-br from-blue-500/30 to-amber-300/15 shadow-[0_0_30px_-8px_rgba(91,124,250,0.55)]">
          <Cpu className="h-6 w-6 text-amber-200" />
          <span className="orbit-dot" aria-hidden />
          <span className="orbit-dot orbit-dot-alt" aria-hidden />
        </div>
        <div>
          <h1 className="text-[17px] font-bold leading-tight tracking-tight">
            ECS-8 <span className="gradient-text">Full-Stack Computer</span>
          </h1>
          <p className="text-[11px] text-white/50">VM · Assembler · Single-cycle CPU simulator</p>
        </div>
      </div>

      <div className="flex items-center gap-2">
        <Pill>8-bit ISA</Pill>
        <Pill>256 B unified RAM</Pill>
        <Pill>CPI 1.0</Pill>
        <div
          className="ml-1 flex items-center gap-2 rounded-xl border border-white/10 bg-white/[0.03] px-3 py-1.5 font-mono text-[11px] tabular"
          aria-live="polite"
        >
          <span className="live-dot h-1.5 w-1.5 rounded-full bg-emerald-400" />
          <span className="text-white/45">cycle </span>
          <span className="text-blue-300">{cycle}</span>
          <span className="mx-1 text-white/20">·</span>
          <span className="text-white/45">PC </span>
          <span className="text-emerald-300">0x{pc.toString(16).toUpperCase().padStart(2, '0')}</span>
        </div>
      </div>
    </header>
  )
}
