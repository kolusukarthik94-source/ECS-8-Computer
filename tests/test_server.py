#!/usr/bin/env python3
"""API tests for the ECS-8 FastAPI backend (server.py)."""

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from server import app  # noqa: E402

client = TestClient(app)

SNAPSHOT_FIELDS = {
    "cycle",
    "pc",
    "next_pc",
    "instr",
    "mnemonic",
    "opcode",
    "rd",
    "rs1",
    "field",
    "control",
    "alu_result",
    "zero",
    "sign",
    "regs",
    "writes",
    "halted",
}

CONTROL_SIGNALS = {
    "RegWrite",
    "ALUSrc",
    "ALUOp",
    "MemRead",
    "MemWrite",
    "Branch",
    "Jump",
    "PCSrc",
}


def test_program_list():
    res = client.get("/api/programs")
    assert res.status_code == 200
    programs = res.json()
    assert [p["id"] for p in programs] == ["demo", "add_demo", "fib", "prime"]
    assert all({"id", "name", "description", "kind"} <= set(p) for p in programs)


@pytest.mark.parametrize(
    "pid,kind,expected_regs",
    [
        ("demo", "asm", [0, 5, 3, 8]),
        ("add_demo", "vm", [0, 10, 7, 0]),
    ],
)
def test_builtin_run(pid, kind, expected_regs):
    res = client.get(f"/api/run/{pid}")
    assert res.status_code == 200
    body = res.json()
    assert body["id"] == pid
    assert body["kind"] == kind
    assert len(body["initial_memory"]) == 256
    assert body["final"]["regs"] == expected_regs
    assert body["final"]["halted"] is True
    assert len(body["snapshots"]) == body["final"]["cycles"]

    snap = body["snapshots"][0]
    assert SNAPSHOT_FIELDS <= set(snap)
    assert len(snap["regs"]) == 4
    assert set(snap["control"]) == CONTROL_SIGNALS


def test_fib_snapshots_track_memory_writes():
    res = client.get("/api/run/fib")
    assert res.status_code == 200
    body = res.json()
    assert body["final"]["halted"] is True

    memory = list(body["initial_memory"])
    for snap in body["snapshots"]:
        for addr, value in snap["writes"]:
            memory[addr] = value
    assert memory[0x40:0x46] == [0, 1, 1, 2, 3, 5]


def test_unknown_program_returns_404():
    res = client.get("/api/run/nope")
    assert res.status_code == 404


def test_custom_assembly_run():
    source = "LDI R1, 6\nLDI R2, 7\nADD R3, R1, R2\nLDI R0, 0x40\nSW R3, R0, 0\nHLT"
    res = client.post("/api/run-source", json={"source": source, "kind": "asm"})
    assert res.status_code == 200
    body = res.json()
    assert body["id"] == "custom"
    assert body["kind"] == "asm"
    assert body["final"]["regs"] == [64, 6, 7, 13]
    assert body["final"]["halted"] is True
    assert body["sources"]["vm"] is None
    assert "SW R3" in body["sources"]["asm"]

    all_writes = [w for snap in body["snapshots"] for w in snap["writes"]]
    assert [0x40, 13] in all_writes


def test_custom_vm_run():
    source = "push constant 5\npush constant 6\nadd"
    res = client.post("/api/run-source", json={"source": source, "kind": "vm"})
    assert res.status_code == 200
    body = res.json()
    assert body["kind"] == "vm"
    assert body["final"]["regs"][1] == 11
    assert body["sources"]["vm"] is not None
    assert "push constant 5" in body["sources"]["vm"]


@pytest.mark.parametrize(
    "payload,fragment",
    [
        ({"source": "BOGUS R1", "kind": "asm"}, "Unknown mnemonic"),
        ({"source": "  \n", "kind": "asm"}, "source is empty"),
        ({"source": "HLT", "kind": "python"}, "kind must be"),
        ({"source": "LDI R9, 1", "kind": "asm"}, "Invalid register"),
    ],
)
def test_custom_run_errors(payload, fragment):
    res = client.post("/api/run-source", json=payload)
    assert res.status_code == 400
    assert fragment in res.json()["detail"]
