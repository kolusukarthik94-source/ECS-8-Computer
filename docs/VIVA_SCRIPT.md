# Viva / Demo Script (2-3 minute terminal demo)

## Opening (30 sec)
"Today I built a complete 8-bit computer from the ground up — from Boolean algebra all the way to a stack-based VM. The star of the show is the single-cycle CPU simulator that shows you the full datapath live."

## Walkthrough of One Cycle (use fib.hex or prime.hex with delay 0.4)
Run: python3 src/cpu_simulator.py programs/fib.hex 0.4

Pick one instruction, e.g. an ADD or SW:

"Here the PC is at 0xXX. The simulator fetches the 16-bit instruction 0xYYYY.

Decode: Opcode tells us it's ADD. Control unit sets RegWrite=1, ALUSrc=0, ALUOp=ADD.

Read registers: Rs1 and Rs2 values come from the register file.

Execute: The MUX (ALUSrc) chooses the register value. ALU computes A + B using the Boolean logic we derived on Day 1 (Sum = A XOR B, Carry = A AND B). Flags are generated combinationally.

Memory: No access for this ALU op.

Writeback: Result is written back to the destination register only because RegWrite is high — this is the clock edge behavior of sequential logic.

PC is updated to PC+2 for the next instruction."

## Show a Branch (if time)
Point to a BGT or BEQ in the trace:
"The branch condition is evaluated in the ALU (we did a SUB). If the condition is true, the PC is updated with the sign-extended offset instead of PC+2. You can see the PC jump in the trace."

## Show Memory / Von Neumann
After the program runs:
"Look — instructions lived at low addresses (0x00+), data at 0x40+. Both in the same memory array. This is Von Neumann architecture. The assembler and simulator treat them uniformly."

## Show the Full Stack (run_full_stack.py --summary)
"Here is the complete abstraction hierarchy in one command:
VM program → VM translator (code generation) → Assembly → Assembler (machine language) → Hex → CPU simulator (datapath).

This is exactly what the syllabus asks for: HLL concept → VM → Assembly → Machine Code → Microarchitecture."

## Closing
"I implemented every layer myself. The simulator is the proof — you can step through any instruction and see the control signals, ALU, and memory in action. All tests pass, and the Fibonacci and prime checkers run end-to-end."

(Practice with actual delay so the trace is readable. Have the fib memory dump ready as a screenshot.)
