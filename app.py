import io
import os
import contextlib
import sys

import streamlit as st

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.cpu_simulator import CPU
from src.assembler import Assembler
from src.vm_translator import VMTranslator

st.set_page_config(page_title="ECS-8 Computer", page_icon="🖥️", layout="wide")

st.markdown(
    """
<style>
    .stApp { background-color: #0d1117; color: #c9d1d9; }
    [data-testid="stHeader"] { background-color: #161b22; }
    [data-testid="stSidebar"] { background-color: #161b22; }
    .block-container { padding-top: 1rem; }
    h1, h2, h3 { color: #e6edf3; }
    .ecs-card {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
    }
</style>
""",
    unsafe_allow_html=True,
)

st.title("🖥️ ECS-8 — Full-Stack Computer")
st.caption("Build · Assemble · Simulate · Visualize — an 8-bit computer from scratch in Python")

PROGRAMS = {
    "Demo — LDI R1,5 + LDI R2,3 → ADD R3 → HLT": {
        "kind": "asm",
        "asm": "programs/demo.asm",
        "hex": "programs/demo.hex",
        "summary": "R3 = 5 + 3 = 8",
    },
    "Add Demo — VM → ASM → HEX → R1 = 10": {
        "kind": "vm",
        "vm": "programs/add_demo.vm",
        "hex": "programs/add_demo.hex",
        "summary": "R1 = 10 via full stack pipeline",
    },
    "Fibonacci — fib.asm → fib.hex": {
        "kind": "asm",
        "asm": "programs/fib.asm",
        "hex": "programs/fib.hex",
        "summary": "Compute Fibonacci sequence into memory",
    },
    "Prime Checker — prime.asm → prime.hex": {
        "kind": "asm",
        "asm": "programs/prime.asm",
        "hex": "programs/prime.hex",
        "summary": "Check primality in simulated memory",
    },
}

selected_name = st.sidebar.selectbox("Choose a program", list(PROGRAMS.keys()))
selected = PROGRAMS[selected_name]
run_full_stack = st.sidebar.checkbox("Run full stack (VM → ASM → HEX → Execute)", value=selected["kind"] == "vm")

if st.sidebar.button("▶ Run ECS-8", type="primary"):
    if selected["kind"] == "vm":
        asm_out = os.path.join(BASE_DIR, "programs", "demo_generated.asm")
        vm_path = os.path.join(BASE_DIR, selected["vm"])
        t = VMTranslator()
        t.translate_file(vm_path, asm_out)
        asm_path = asm_out
        hex_out = os.path.join(BASE_DIR, selected["hex"])
        a = Assembler()
        code = a.assemble_file(asm_path, hex_out)
        cpu = CPU(max_cycles=5000)
        cpu.load_hex_file(hex_out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cpu.run(delay=0)
        trace = buf.getvalue()
        st.session_state["result"] = (cpu, trace, "vm")
    else:
        asm_path = os.path.join(BASE_DIR, selected["asm"])
        hex_out = os.path.join(BASE_DIR, selected["hex"])
        a = Assembler()
        code = a.assemble_file(asm_path, hex_out)
        cpu = CPU(max_cycles=5000)
        cpu.load_hex_file(hex_out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cpu.run(delay=0)
        trace = buf.getvalue()
        st.session_state["result"] = (cpu, trace, "asm")

if "result" in st.session_state:
    cpu, trace, mode = st.session_state["result"]

    st.markdown('<div class="ecs-card">', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Cycles", cpu.cycle_count)
    with col2:
        st.metric("Final PC", f"0x{cpu.pc:02X}")
    with col3:
        st.metric("CPI", "1.0")
    with col4:
        st.metric("Halted", cpu.halted)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="ecs-card">', unsafe_allow_html=True)
    cols = st.columns(4)
    labels = ["R0", "R1", "R2", "R3"]
    for i, c in enumerate(cols):
        with c:
            st.markdown(
                f'<div class="ecs-card" style="text-align:center; padding:8px;"><div style="font-size:24px;">{labels[i]}</div>'
                f'<div style="font-size:30px; font-weight:bold;">{cpu.regs[i]}</div>'
                f'<div style="font-size:12px;">reg</div></div>',
                unsafe_allow_html=True,
            )
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="ecs-card">', unsafe_allow_html=True)
    m1, m2 = st.columns(2)
    with m1:
        st.metric("ALU Result", cpu.alu_result)
    with m2:
        st.metric("Zero Flag", cpu.zero_flag)
    with st.expander("Execution Trace"):
        st.code(trace, language="text")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="ecs-card">', unsafe_allow_html=True)
    mem = cpu.memory
    st.metric("Memory Used", f"{len([b for b in mem if b != 0])} / 256 bytes")
    st.bar_chart(mem)
    st.markdown("</div>", unsafe_allow_html=True)
else:
    st.info("Select a program and press **Run ECS-8** to execute it on the simulated CPU.")

st.caption("ECS-8 Full-Stack Computer · Single-cycle simulator · Built with Streamlit")
