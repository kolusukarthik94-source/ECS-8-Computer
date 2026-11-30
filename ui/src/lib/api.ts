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
