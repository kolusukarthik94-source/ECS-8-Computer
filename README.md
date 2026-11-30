# ECS Full-Stack Computer Project

## Goal
Design, build, and demonstrate a complete 8-bit educational computer system from the ground up. This project ties together every major topic from ECS Semester 1 and Semester 2 into a single efficient, demonstrable pipeline.

## What You Will Build
1. **Custom ISA (Instruction Set Architecture)** — A small MIPS-inspired 8-bit CPU with 16-bit instructions.
2. **Single-Cycle Datapath Simulator** — A Python simulator that prints the live state of the PC, Registers, ALU, Control Unit, and Memory at every clock cycle.
3. **Assembler** — A Python tool that converts human-readable assembly (`.asm`) into machine code (`.bin`/`.hex`).
4. **Tiny VM Translator** — A stack-based VM-to-Assembly translator (like the Jack VM) that proves you understand compilation and abstraction layers.
5. **Demo Program** — A running assembly program (e.g., Prime Checker or Factorial) that you can execute step-by-step in your simulator.

## Why This Impresses
- **Full Stack:** You did not just write code; you built the *entire abstraction hierarchy*: HLL concept → VM → Assembly → Machine Code → CPU microarchitecture.
- **Visual & Interactive:** The simulator prints the datapath state, making it a fantastic live demo during a viva/presentation.
- **Academically Rigorous:** You explicitly map each module to ECS syllabus topics (see below).

## Syllabus Coverage Map
| Topic (ECS-1 / ECS-2) | Where It Appears in This Project |
|-----------------------|----------------------------------|
| Number Systems / Signed Magnitude | Immediate encoding in ISA; register displays in simulator |
| Boolean Algebra / Gates / ALU | ALU module inside the CPU (`cpu_simulator.py`) |
| Combinational Logic (MUX, Adder) | Datapath multiplexing; Half/Full Adder logic in ALU |
| Sequential Logic / Flip-Flops / PC | PC register, clock cycle loop, register file |
| Von Neumann / Hack CPU / RAM, ROM | Unified memory model, instruction fetch vs data access |
| Machine Language / MIPS Instructions | Your custom ISA: ADD, SUB, AND, OR, NOT, LW, SW, LDI, BEQ, JMP |
| Assembler | `assembler.py` |
| Single-Cycle Datapath / CPI | Simulator prints control signals and datapath per cycle (CPI = 1 by design) |
| VM Stack Arithmetic / Program Control | `vm_translator.py` (push, pop, add, sub, eq, if-goto, goto) |
| Syntax Analysis / Code Generation | VM commands are parsed and mapped to assembly templates |

## Repository Layout
```
ECS_Computer_Project/
├── README.md                 # This file
├── docs/
│   └── ISA.md                # Your formal ISA specification (submit this too!)
├── src/
│   ├── cpu_simulator.py      # The single-cycle CPU simulator with datapath viz
│   ├── assembler.py          # Assembler: .asm -> .hex / .bin
│   └── vm_translator.py      # Tiny VM translator: .vm -> .asm
├── programs/
│   ├── demo.asm              # Hand-written assembly demo
│   └── demo.vm               # Tiny high-level program translated to VM code
└── tests/
    └── test_alu.py           # Unit tests for ALU (shows Boolean correctness)
```

## Quick Start (Suggested Roadmap)
### Phase 1: ISA Design (1 day)
- Define 8-bit registers, 16-bit instruction format, opcodes, and ALU operations.
- Write `docs/ISA.md` first. This proves architectural planning.

### Phase 2: Core Simulator (2-3 days)
- Implement memory, register file, ALU, and control unit in `cpu_simulator.py`.
- Add a step-mode that prints the datapath. **This is your visual wow-factor.**

### Phase 3: Assembler (1 day)
- Write the two-pass assembler. It is smaller than you think (~150 lines).

### Phase 4: VM & Demo (2 days)
- Implement a tiny stack language (arithmetic + if/while + goto).
- Translate it down to assembly and run it in the simulator.

### Phase 5: Polish (1 day)
- Add comments, write a project report mapping everything to syllabus, record a short terminal demo video/gif.

**Total realistic time:** ~1 week of focused work.

## Demo Ideas (Pick One)
1. **Prime Number Tester** — Input a number in memory; output 1 if prime, 0 if not.
2. **Fibonacci Generator** — Compute first N Fibonacci numbers into an array.
3. **Simple Calculator** — Input two numbers and an operation code; run the VM translator to produce assembly that calculates it.

Tip: Since this is a simulator, you can easily "show memory dumps" and step through loops to explain branches and the datapath.

---

## Running the Implementation

The full stack is implemented in `src/` and can be driven three ways.

### 1. Command line
```bash
python3 src/vm_translator.py programs/add_demo.vm programs/add_demo.asm
python3 src/assembler.py programs/demo.asm programs/demo.hex
python3 src/cpu_simulator.py programs/demo.hex
```

### 2. React dashboard (recommended)
```bash
cd ui
npm install
npm run build
cd ..
python3 -m uvicorn server:app --port 8000
# open http://127.0.0.1:8000
```

**One-click launch (Windows):** double-click the **ECS-8 Computer** shortcut on your Desktop, or `start_ecs8.bat` in this folder. It starts the server (building the UI first if needed) and opens the dashboard. Use `stop_ecs8.bat` to stop the server.
`server.py` exposes `GET /api/programs` and `GET /api/run/{id}`. Each run returns the VM source, generated assembly, machine code, and a per-cycle snapshot of registers, ALU flags, control signals, and memory writes, so the UI can replay execution cycle by cycle. For development run `npm run dev` inside `ui/` (Vite proxies `/api` to port 8000). The sidebar's **Write your own** button opens an assembly playground backed by `POST /api/run-source`, which assembles and executes custom `.asm` or VM source in the browser.

The dashboard uses an opcode-colored 16×16 memory map (hover any byte for its address/value/region, with PC and write highlights), an ISA reference, syntax-highlighted VM/ASM/HEX views, and staggered entrance animations. Deep-link a program with `?program=fib` (or `demo`, `add_demo`, `prime`).

![ECS-8 dashboard](docs/dashboard.png)

### 3. Streamlit quick demo
```bash
streamlit run app.py
```

### Current layout
```text
src/          VM translator, assembler, single-cycle CPU
programs/     demo.asm, add_demo.vm, fib.asm, prime.asm
tests/        unit tests
scripts/      end-to-end pipeline runner
docs/         ISA, design notes, reports
ui/           React + TypeScript + Tailwind dashboard
server.py     FastAPI API + static UI host
app.py        Streamlit UI
```

