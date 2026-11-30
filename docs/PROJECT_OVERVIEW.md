# ECS-8 Full-Stack Computer Project — Overview

## Project Goal
Design, build, and demonstrate a complete 8-bit educational computer system from the ground up. Ties together ECS Semester 1 and Semester 2 topics into a single demonstrable pipeline.

## The Big Idea
Built a tiny 8-bit CPU ("ECS-8") in Python and connected the entire computing stack:
**High-level concept → Tiny Stack VM → Assembly → Machine Code → Single-Cycle CPU**

## The CPU (ECS-8)
- 8-bit data path, 16-bit instructions, 4 registers (R0–R3), 256-byte unified memory
- Single-cycle execution, CPI = 1
- ISA: HLT, LDI, ADD, SUB, AND, OR, NOT, LW, SW, BEQ, JMP, BGT
- Flags: Zero (Z), Sign (S)

## Tools
- `src/vm_translator.py` — .vm → .asm (stack VM → assembly)
- `src/assembler.py` — .asm → .hex (two-pass assembler)
- `src/cpu_simulator.py` — .hex → run (single-cycle datapath visualization)

## Pipeline
- `scripts/run_full_stack.py` — VM → ASM → HEX → Execute (`--summary`)

## Web Dashboard (React + FastAPI)
- `ui/` — React 19 + TypeScript + Tailwind v4 + Vite dashboard
- `server.py` — FastAPI API and static host for the built UI
- `GET /api/programs` — available demo programs
- `GET /api/run/{id}` — full pipeline result with per-cycle snapshots (PC, instruction, registers, ALU result, flags, control signals, memory writes)
- `POST /api/run-source` — assemble and execute custom `.asm` or VM source (powers the in-browser playground)
- `app.py` — Streamlit quick demo (alternative UI)

The dashboard visualizes the pipeline (VM → ASM → HEX → CPU), the register file, the ALU/control signals, an opcode-colored 16×16 memory map (hover a byte for its address/value/region; PC and fresh writes are highlighted), an ISA reference, a cycle timeline with playback speeds, and syntax-highlighted VM/ASM/HEX sources with live instruction highlighting. **Write your own** opens an editor to run custom code in the same visualization. Programs can be deep-linked with `?program=fib`; append `intro=0` to skip the welcome screen. The opening screen is a cinematic "Hello, user." sequence with an animated CPU core and a one-click start into the live dashboard.

![ECS-8 welcome screen](intro.png)

![ECS-8 dashboard](dashboard.png)

## Programs / Tests / Docs
See repository layout. API tests live in `tests/test_server.py` (run with `python3 -m pytest tests/test_server.py -q`).

## How to Run
- `python3 scripts/run_full_stack.py programs/add_demo.vm --summary`
- `python3 src/cpu_simulator.py programs/demo.hex`
- `python3 src/utils.py`
- Dashboard: `cd ui && npm install && npm run build`, then `python3 -m uvicorn server:app --port 8000` and open http://127.0.0.1:8000
- Streamlit: `streamlit run app.py`

## How to Explain to Friends
"Full stack of computing, built in Python: a language → compiler steps → simulated chip."
