# 🖥️ ECS-8 — Full-Stack Computer

An 8-bit educational computer built end-to-end: a stack VM, a two-pass assembler, and a single-cycle CPU simulator with a live React dashboard.

![ECS-8 welcome screen](docs/intro.png)

![ECS-8 dashboard](docs/dashboard.png)

## ✨ Highlights

What makes this educational computer distinct.

- **Cinematic entry screen** — a typewriter greeting, animated CPU core, and a one-click transition into the live machine.
- **Complete abstraction stack** — VM → assembly → machine code → CPU datapath.
- **Single-cycle CPU** — 8-bit data path, 16-bit instructions, 4 registers, 256-byte unified memory.
- **Live dashboard** — cycle-by-cycle replay, register file, ALU and control signals, opcode-colored memory map, syntax-highlighted sources.
- **Assembly playground** — write `.asm` or VM code in the browser and replay it immediately.
- **Three ways to run** — one-click launcher, web dashboard, or command line.

## 🚀 Quick start

Three supported ways to launch the computer.

### One-click (Windows)

Double-click the **ECS-8 Computer** desktop shortcut, or run `start_ecs8.bat`. It builds the UI if needed, starts the server, and opens http://127.0.0.1:8000. Stop it with `stop_ecs8.bat`.

### Web dashboard (manual)

```bash
cd ui
npm install
npm run build
cd ..
python3 -m uvicorn server:app --port 8000
# open http://127.0.0.1:8000
```

For UI development, run `npm run dev` inside `ui/` (Vite proxies `/api` to port 8000).

### Command line

```bash
python3 src/vm_translator.py programs/add_demo.vm programs/add_demo.asm
python3 src/assembler.py programs/demo.asm programs/demo.hex
python3 src/cpu_simulator.py programs/demo.hex
```

### Streamlit

```bash
streamlit run app.py
```

## 🏗️ Architecture

How source files flow from VM code to the CPU and dashboard.

```text
programs/*.vm ──▶ vm_translator.py ──▶ programs/*.asm ──▶ assembler.py ──▶ *.hex
                                                                         │
                                                              cpu_simulator.py
                                                                         │
                                             server.py (FastAPI) ◀────────┘
                                                     │
                                              ui/ (React dashboard)
```

## 🔌 API

Endpoints the dashboard uses to run and inspect programs.

| Endpoint | Purpose |
| --- | --- |
| `GET /api/programs` | Demo program catalogue |
| `GET /api/run/{id}` | VM/ASM/HEX sources plus per-cycle snapshots |
| `POST /api/run-source` | Assemble and run custom `.asm` or VM source |

Deep-link a program with `?program=fib` (also `demo`, `add_demo`, `prime`). Append `intro=0` to skip the welcome screen.

## 🧪 Tests

Run the API regression suite before making changes.

```bash
python3 -m pytest tests/test_server.py -q
```

## 🗂️ Layout

Where each part of the project lives.

```text
src/          VM translator, assembler, single-cycle CPU
programs/     demo.asm, add_demo.vm, fib.asm, prime.asm
tests/        unit and API tests
scripts/      end-to-end pipeline runners
docs/         ISA, VM spec, execution trace, report, project explained guide
ui/           React + TypeScript + Tailwind dashboard
server.py     FastAPI API and static UI host
app.py        Streamlit UI
```

## 📚 Documentation

Specifications, walkthroughs and reports for deeper study.

- [ISA specification](docs/ISA.md)
- [VM specification](docs/VM_SPEC.md)
- [Execution walkthrough](docs/EXECUTION.md)
- [Project report](docs/REPORT.md)
- [Viva walkthrough](docs/PROJECT_EXPLAINED.md)
- [Project overview](docs/PROJECT_OVERVIEW.md)
