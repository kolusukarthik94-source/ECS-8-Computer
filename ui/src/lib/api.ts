import type { ProgramInfo, RunResult } from './types'

const BASE = '/api'

export async function fetchPrograms(): Promise<ProgramInfo[]> {
  const res = await fetch(`${BASE}/programs`)
  if (!res.ok) throw new Error(`Failed to load programs (${res.status})`)
  return res.json()
}

export async function runProgram(id: string): Promise<RunResult> {
  const res = await fetch(`${BASE}/run/${encodeURIComponent(id)}`)
  if (!res.ok) throw new Error(`Failed to run '${id}' (${res.status})`)
  return res.json()
}

export async function runSource(source: string, kind: 'asm' | 'vm'): Promise<RunResult> {
  const res = await fetch(`${BASE}/run-source`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ source, kind }),
  })
  if (!res.ok) {
    let detail = `Run failed (${res.status})`
    try {
      const body = (await res.json()) as { detail?: string }
      if (body.detail) detail = body.detail
    } catch {
      // keep the default message
    }
    throw new Error(detail)
  }
  return res.json()
}
