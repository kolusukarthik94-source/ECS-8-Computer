"""ECS-8 Web API + static UI server.

Run:
    python -m uvicorn server:app --reload --port 8000

Endpoints:
    GET /api/programs      -> available programs
    GET /api/run/{id}      -> full pipeline run with per-cycle snapshots
    GET /                  -> built React UI (ui/dist) when available
"""

import contextlib
import io
import os
import shutil
import sys
import tempfile

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.assembler import Assembler
from src.cpu_simulator import CPU
from src.vm_translator import VMTranslator

OPCODE_NAMES = {
    0b0000: "HLT",
    0b0001: "LDI",
    0b0010: "ADD",
    0b0011: "SUB",
    0b0100: "AND",
    0b0101: "OR",
    0b0110: "NOT",
    0b0111: "LW",
    0b1000: "SW",
    0b1001: "BEQ",
    0b1010: "JMP",
    0b1011: "BGT",
}

PROGRAMS = {
    "demo": {
        "name": "Arithmetic Demo",
        "description": "LDI R1,5 · LDI R2,3 · ADD R3,R1,R2 → R3 = 8",
        "kind": "asm",
        "asm": "programs/demo.asm",
    },
    "add_demo": {
        "name": "Full-Stack Add",
        "description": "Stack VM → Assembly → Machine code → R1 = 10",
        "kind": "vm",
        "vm": "programs/add_demo.vm",
    },
    "fib": {
        "name": "Fibonacci",
        "description": "Computes the first Fibonacci numbers into data RAM",
        "kind": "asm",
        "asm": "programs/fib.asm",
    },
    "prime": {
        "name": "Prime Checker",
        "description": "Tests whether N = 7 is prime and stores the result",
        "kind": "asm",
        "asm": "programs/prime.asm",
    },
}

app = FastAPI(title="ECS-8 Web API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _read(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def _disassemble(opcode: int, rd: int, rs1: int, field: int) -> str:
    name = OPCODE_NAMES.get(opcode, "???")
    if opcode == 0b0000:
        return "HLT"
    if opcode == 0b0001:
        return f"LDI R{rd}, {field}"
    if opcode in (0b0010, 0b0011, 0b0100, 0b0101):
        rs2 = (field >> 6) & 0x3
        return f"{name} R{rd}, R{rs1}, R{rs2}"
    if opcode == 0b0110:
        return f"NOT R{rd}, R{rs1}"
    if opcode in (0b0111, 0b1000):
        return f"{name} R{rd}, R{rs1}, {field}"
    if opcode in (0b1001, 0b1011):
        return f"{name} R{rd}, R{rs1}, {field}"
    if opcode == 0b1010:
        return f"JMP {field}"
    return name


def _execute(asm_path: str):
    """Assemble and run, returning sources, initial memory, snapshots, and final state."""
    work_dir = tempfile.mkdtemp(prefix="ecs8_run_")
    try:
        hex_path = os.path.join(work_dir, "program.hex")
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                Assembler().assemble_file(asm_path, hex_path)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Assembly failed: {exc}") from exc

        asm_source = _read(asm_path)
        hex_source = _read(hex_path)

        cpu = CPU(max_cycles=5000)
        with contextlib.redirect_stdout(io.StringIO()):
            cpu.load_hex_file(hex_path)
        initial_memory = cpu.memory[:]

        snapshots = []
        try:
            while True:
                before_mem = cpu.memory[:]
                with contextlib.redirect_stdout(io.StringIO()):
                    alive = cpu.step()

                writes = [
                    [addr, cpu.memory[addr]]
                    for addr in range(256)
                    if cpu.memory[addr] != before_mem[addr]
                ]

                is_halt = cpu.opcode == 0

                snapshots.append(
                    {
                        "cycle": cpu.cycle_count,
                        "pc": cpu.prev_pc,
                        "next_pc": cpu.pc,
                        "instr": cpu.current_instr,
                        "mnemonic": _disassemble(cpu.opcode, cpu.rd, cpu.rs1, cpu.rs2_or_imm),
                        "opcode": cpu.opcode,
                        "rd": cpu.rd,
                        "rs1": cpu.rs1,
                        "field": cpu.rs2_or_imm,
                        "control": {k: int(v) for k, v in cpu.control.items()},
                        "alu_result": 0 if is_halt else cpu.alu_result,
                        "zero": 0 if is_halt else cpu.zero_flag,
                        "sign": 0 if is_halt else cpu.sign_flag,
                        "regs": cpu.regs[:],
                        "writes": writes,
                        "halted": cpu.halted,
                    }
                )

                if not alive or cpu.cycle_count >= 5000:
                    break
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Execution failed: {exc}") from exc

        final = {
            "cycles": cpu.cycle_count,
            "halted": cpu.halted,
            "pc": cpu.pc,
            "regs": cpu.regs[:],
        }
        return asm_source, hex_source, initial_memory, snapshots, final
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


def _run(pid: str) -> dict:
    meta = PROGRAMS.get(pid)
    if meta is None:
        raise HTTPException(status_code=404, detail=f"Unknown program '{pid}'")

    vm_source = None
    if meta["kind"] == "vm":
        vm_path = os.path.join(BASE_DIR, meta["vm"])
        vm_source = _read(vm_path)
        work_dir = tempfile.mkdtemp(prefix="ecs8_vm_")
        try:
            asm_path = os.path.join(work_dir, "program.asm")
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    VMTranslator().translate_file(vm_path, asm_path)
            except Exception as exc:
                raise HTTPException(status_code=400, detail=f"VM translation failed: {exc}") from exc
            asm_source, hex_source, initial_memory, snapshots, final = _execute(asm_path)
        finally:
            shutil.rmtree(work_dir, ignore_errors=True)
    else:
        asm_path = os.path.join(BASE_DIR, meta["asm"])
        asm_source, hex_source, initial_memory, snapshots, final = _execute(asm_path)

    return {
        "id": pid,
        "name": meta["name"],
        "description": meta["description"],
        "kind": meta["kind"],
        "sources": {"vm": vm_source, "asm": asm_source, "hex": hex_source},
        "initial_memory": initial_memory,
        "snapshots": snapshots,
        "final": final,
    }


@app.get("/api/programs")
def list_programs():
    return [
        {
            "id": pid,
            "name": p["name"],
            "description": p["description"],
            "kind": p["kind"],
        }
        for pid, p in PROGRAMS.items()
    ]


@app.get("/api/run/{pid}")
def run_program(pid: str):
    return _run(pid)


class SourceRequest(BaseModel):
    source: str
    kind: str = "asm"


MAX_SOURCE_CHARS = 20000


@app.post("/api/run-source")
def run_source(req: SourceRequest):
    kind = req.kind.strip().lower()
    if kind not in ("asm", "vm"):
        raise HTTPException(status_code=400, detail="kind must be 'asm' or 'vm'")
    if not req.source.strip():
        raise HTTPException(status_code=400, detail="source is empty")
    if len(req.source) > MAX_SOURCE_CHARS:
        raise HTTPException(status_code=400, detail=f"source exceeds {MAX_SOURCE_CHARS} characters")

    work_dir = tempfile.mkdtemp(prefix="ecs8_custom_")
    try:
        vm_source = None
        if kind == "vm":
            vm_path = os.path.join(work_dir, "custom.vm")
            with open(vm_path, "w", encoding="utf-8") as f:
                f.write(req.source)
            asm_path = os.path.join(work_dir, "custom.asm")
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    VMTranslator().translate_file(vm_path, asm_path)
            except Exception as exc:
                raise HTTPException(status_code=400, detail=f"VM translation failed: {exc}") from exc
            vm_source = req.source
        else:
            asm_path = os.path.join(work_dir, "custom.asm")
            with open(asm_path, "w", encoding="utf-8") as f:
                f.write(req.source)

        asm_source, hex_source, initial_memory, snapshots, final = _execute(asm_path)
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)

    return {
        "id": "custom",
        "name": "Custom Program",
        "description": "Executed from the assembly playground",
        "kind": kind,
        "sources": {"vm": vm_source, "asm": asm_source, "hex": hex_source},
        "initial_memory": initial_memory,
        "snapshots": snapshots,
        "final": final,
    }


DIST_DIR = os.path.join(BASE_DIR, "ui", "dist")
if os.path.isdir(DIST_DIR):
    app.mount("/", StaticFiles(directory=DIST_DIR, html=True), name="ui")
else:

    @app.get("/")
    def ui_missing():
        return {
            "message": "UI not built yet.",
            "build": "cd ui && npm install && npm run build",
            "dev": "cd ui && npm run dev (proxies /api to this server)",
        }
