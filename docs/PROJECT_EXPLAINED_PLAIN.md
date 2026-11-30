# ECS-8 Project — Explained in My Own Words

## What I Built

I built a complete 8-bit educational computer system called ECS-8. The whole thing is written in Python. It is not real hardware — it is a software simulation — but every part of it works the same way a real processor does. The project covers the entire computer science stack from the lowest level (Boolean logic and gates) all the way up to a stack-based virtual machine that can run simple programs.

## Why I Built It

The reason I did this project is that our ECS syllabus covers a lot of different topics — Boolean algebra, combinational and sequential logic, Von Neumann architecture, machine language, assemblers, virtual machines, and code generation. I wanted to actually implement all of those layers myself instead of just reading about them. So I designed every piece, from the instruction set down to the ALU.

## The Five Main Components

The project has five working pieces that fit together.

First, I designed a custom instruction set architecture. This is the contract between software and hardware. My ISA has 12 instructions, four general purpose registers (R0 through R3), and 16-bit fixed-length instructions. The memory is 256 bytes total, using Von Neumann architecture where instructions and data live in the same memory. You can read the full specification in docs/ISA.md.

Second, I built a CPU simulator. This is the most important part of the project. It is a single-cycle CPU simulator written in Python that runs machine code and prints the entire datapath state every cycle. When an instruction executes, you can see the PC fetching from memory, the control unit generating signals, the ALU computing the result, and the registers getting updated. It literally shows you the CPU working one step at a time. This is the part I am most proud of because it makes everything visible.

Third, I wrote a two-pass assembler. It takes assembly code in .asm files and converts it to machine code in .hex files. Pass one builds a symbol table that maps every label to its byte address. Pass two walks the code again and encodes each instruction into 16 bits. For branches, it calculates the PC-relative offset using the formula offset equals target address minus branch address plus 2. The plus 2 accounts for the PC having already moved past the branch instruction.

Fourth, I built a VM translator. This is a stack-based virtual machine with a small language that includes push, pop, add, sub, and, or, eq, gt, label, goto, and if-goto. My VM uses a register-stack model where R1 is the top of the stack and R2 is the second element. This was a design choice — instead of using a full memory stack with a stack pointer, I just used two registers. It still demonstrates stack discipline and code generation, which is what the syllabus wants. The translator reads .vm files and outputs .asm files.

Fifth, I wrote end-to-end demo programs. I have a hand-written Fibonacci program that computes and stores the sequence 0, 1, 1, 2, 3, 5 at memory addresses 0x40 through 0x45. I have a VM-based add demo that computes 7 plus 3. I also wrote unit tests for the ALU with 13 test cases covering all operations including overflow, zero flags, and bitwise masking.

## How the Pipeline Works

When you run the full pipeline, here is what happens. You start with a .vm file. The VM translator reads it and produces a .asm file. The assembler reads that and produces a .hex file. The CPU simulator loads the hex file and executes it cycle by cycle, printing the datapath as it goes.

I also wrote a single Python script called run_full_stack.py that does all three steps automatically. You can run one command and see the entire abstraction hierarchy in action. That is the most impressive part of the demo.

## How Each Instruction Works

My ISA has 12 instructions. Let me explain what each one does.

HLT stops the CPU. The simulator exits its main loop.

LDI loads an immediate value into a register. The syntax is LDI followed by the register and the value. For example, LDI R1, 5 puts 5 into R1.

ADD adds two registers and stores the result in a third. It uses R-type encoding where the second source register is packed into the upper bits of the instruction.

SUB subtracts one register from another. It is implemented in hardware using two's complement, so internally it negates the second operand and uses the same adder as ADD.

AND does bitwise AND between two registers. This is useful for masking — keeping only certain bits.

OR does bitwise OR. This is useful for setting specific bits without affecting others.

NOT flips every bit in a register.

LW loads a byte from memory into a register. The address is calculated as the contents of one register plus an 8-bit immediate offset.

SW stores a register into memory. The destination address is computed the same way as LW.

BEQ is branch if equal. It compares two registers and if they match, it jumps to a target address given by a PC-relative offset. The offset is sign-extended so you can branch forward or backward.

JMP is an unconditional jump. It jumps to an absolute address.

BGT is branch if greater than. It compares two registers as unsigned values and branches if the first is greater than the second.

## The Single-Cycle Datapath

Every instruction in my CPU completes in exactly one clock cycle. That means CPI equals 1. The reason I chose single-cycle design is simplicity — every instruction fits in one trace, the control unit is trivial, and the whole datapath is easy to understand. Real CPUs use pipelining for speed, but for an educational project, single-cycle is the right choice.

Each cycle goes through five stages. First is fetch — the PC provides an address, memory returns two bytes, and they are combined into a 16-bit instruction. Second is decode — the opcode is extracted, and the control unit sets signals like RegWrite, ALUSrc, ALUOp, MemRead, MemWrite, Branch, and Jump. Third is execute — the ALU computes the result using either register values or the immediate. Fourth is memory — if the instruction is LW or SW, memory is accessed. Fifth is writeback — if RegWrite is high, the destination register gets the ALU result. Then the PC updates.

## The Live Visualization

The simulator prints all of this every cycle. You see lines like "PC equals 0x08, instruction register equals 0x1401, opcode is LDI, control signals are RegWrite=1 ALUSrc=1, ALU result is 1, registers are R0=0 R1=1, next PC is 0x0A." That is the entire datapath on one screen. When I run it with a delay parameter like 0.4 seconds, each cycle takes 400 milliseconds, which lets a human read every line. That is how I do my viva demo.

## How It Maps to the Syllabus

Every topic in our syllabus has a corresponding piece in my project. Boolean algebra and gates are demonstrated in the ALU implementation. I documented how NAND can build any gate using De Morgan's theorem in docs/DAY1_GATES.md. Combinational logic is in the ALU and MUX. Sequential logic is in the program counter and register file, where you can see values only update when write enable is high. Von Neumann architecture is in the unified 256-byte memory. Machine language and the ISA are documented in docs/ISA.md. The assembler is in src/assembler.py. The virtual machine and code generation are in src/vm_translator.py and docs/VM_SPEC.md.

## How I Built It

I followed a seven-day plan. On day one I locked down the ISA design and built the ALU with unit tests. On day two I built the CPU core with the register file and program counter. On day three I added branches and memory access. On day four I wrote the two-pass assembler. On day five I built the VM translator. On day six I integrated everything and wrote the prime checker. On day seven I polished, tested, and recorded demos. The total time was about 32 hours of focused work.

## How to Run It

The main commands are these. To run the ALU tests, you type python3 tests/test_alu.py. To run the Fibonacci program on the CPU with a slow trace, you type python3 src/cpu_simulator.py programs/fib.hex 0.4. To run the full pipeline from VM to execution, you type python3 run_full_stack.py programs/add_demo.vm followed by --summary.

## Why This Project Matters

This project shows that I understand how a computer works from the bottom up. Every layer was implemented by hand. The visual demo makes everything verifiable — I am not just claiming I understand it, I can show it. The ALU has 100 percent test coverage. The Fibonacci output is correct. The full pipeline runs end-to-end. For a viva, this is much stronger than just answering theoretical questions because I have working code that proves every concept.
