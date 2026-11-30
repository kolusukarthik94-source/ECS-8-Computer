# ECS-8 Instructions Explained

## How Instructions Are Encoded

Every instruction in my ISA is exactly 16 bits long. The bit layout is divided into four fields. The top four bits are the opcode, which tells the CPU which instruction this is. The next two bits are the destination register, called Rd. The two bits after that are the first source register, called Rs1. The bottom eight bits are a field that gets interpreted differently depending on what kind of instruction it is.

For R-type instructions like ADD and SUB, the bottom eight bits hold the second source register Rs2 packed into the upper two bits of the field, with the lower six bits set to zero. For I-type instructions like LDI or BEQ, the bottom eight bits hold an immediate value or an offset directly.

## The Twelve Instructions

Now I will go through each instruction and explain what it does, how it is encoded, and what hardware it activates.

### HLT

HLT is the simplest instruction. It has no operands. When the CPU fetches an HLT, it stops executing. The simulator breaks out of its main loop and the program is done. In hardware terms, this instruction does not activate any control signals because the main loop check is what catches it. The opcode is 0000 in binary.

### LDI

LDI stands for load immediate. The format is LDI followed by a register and an immediate value. For example, LDI R1, 5 loads the value 5 into register R1. The encoding works like this: the opcode is 0001, the Rd field contains the destination register, the Rs1 field is unused and set to zero, and the bottom eight bits contain the immediate value. So LDI R1, 5 encodes to 0001 01 00 00000101 in binary, which is 0x1405 in hex. In little-endian byte order, that becomes the bytes 05 followed by 14.

What happens on the hardware side is that the control unit sets RegWrite to 1, ALUSrc to 1 (which means use the immediate value rather than a register), and ALUOp to ADD. The ALU then computes R0 plus the immediate value. Since R0 is always zero by convention, the result is just the immediate value. That result gets written into the destination register on the clock edge.

### ADD

ADD takes three register operands and adds the second and third, storing the result in the first. The format is ADD Rd, Rs1, Rs2. So ADD R1, R2, R3 means R1 gets R2 plus R3. The opcode is 0010. Because this is an R-type instruction, the second source register Rs2 is packed into the upper two bits of the bottom field.

For example, ADD R1, R2, R3 encodes as follows: opcode is 0010, Rd is 01, Rs1 is 10 (which is R2), and the field is 11 followed by six zeros, giving 11000000. The full binary is 0010 01 10 11000000, which is 0x26C0. In bytes, that is C0 followed by 26.

On the hardware side, RegWrite goes high, ALUSrc stays at zero (use the second register, not an immediate), and ALUOp selects ADD. The ALU computes the sum. Two flags get produced as side effects: the Zero flag Z is set if the result is zero, and the Sign flag S is set if the most significant bit of the result is one. These flags are used by branch instructions later.

One thing to note about overflow is that since registers are only eight bits wide, any addition that produces a result larger than 255 simply wraps around. For example, 200 plus 60 equals 260, but the result stored in the register is 4 because the high bits are discarded.

### SUB

SUB subtracts the third register from the second and stores the result in the first. The format is SUB Rd, Rs1, Rs2. The opcode is 0011. Just like ADD, it is an R-type instruction.

The interesting thing about SUB is how it is implemented in hardware. Real subtractors do not exist as separate circuits. Instead, subtraction is performed by negating the second operand using two's complement and then using the same adder that ADD uses. The formula is Rs1 plus the bitwise NOT of Rs2 plus one. This means my ALU reuses the exact same adder circuit for both ADD and SUB, which is a nice example of hardware efficiency.

For edge cases, when Rs1 and Rs2 are equal, the result is zero and the Zero flag goes high. When Rs1 is smaller than Rs2, the result wraps around. For example, 5 minus 10 gives 251 in eight-bit representation, which is the two's complement of negative 5, and the Sign flag goes high because bit 7 is set.

### AND

AND performs bitwise AND between two registers. The opcode is 0100. The format is AND Rd, Rs1, Rs2. The ALU uses the AND operation on each pair of corresponding bits.

The main use of AND is masking. If you want to keep only certain bits and clear the rest, you AND the register with a mask. For example, if R1 contains 10101011 and you want to extract just the lower four bits, you can do LDI R2, 0x0F to set up a mask of 00001111, then AND R1, R2, R3 if R3 also contains R1, and the result will be 00001011.

On the hardware side, ALUOp selects the AND operation. No addition is involved, just the bitwise AND gates.

### OR

OR performs bitwise OR between two registers. The opcode is 0101. The format is OR Rd, Rs1, Rs2. Like AND, it operates on each pair of bits independently.

OR is useful for setting specific bits to one without affecting other bits. For example, if you want to force bit 7 of a register to be one, you OR it with 10000000 (which is 0x80). Other bits stay the same because OR with zero leaves them unchanged.

### NOT

NOT flips every bit in a register. The opcode is 0110. The format is NOT Rd, Rs1, which means R1 in the assembly syntax actually represents the source, and Rd is the destination. So NOT R1, R2 means R1 gets the bitwise NOT of R2.

Although NOT is technically an I-type instruction, the immediate field is not used. The instruction just uses Rd and Rs1.

On the hardware side, ALUOp selects the NOT operation, and the ALU inverts each bit. Each bit goes through an inverter gate, also called a NOT gate.

### LW

LW stands for load word. It reads a byte from memory and puts it into a register. The format is LW Rd, Rs, Imm8. The address to read from is calculated as the contents of Rs plus the immediate offset. So LW R1, R2, 5 means read from memory at address R2 plus 5 and store the result in R1.

The opcode is 0111. This is an I-type instruction, so the bottom eight bits are the immediate offset directly.

On the hardware side, the control unit sets RegWrite to 1, ALUSrc to 1, and ALUOp to ADD. The ALU computes the address by adding Rs to the immediate. Then MemRead goes high, which causes the memory to output the byte at that address. That byte overwrites the ALU result, and on the clock edge, it gets written into the destination register.

### SW

SW stands for store word. It writes a register's value to memory. The format is SW Rt, Rs, Imm8. The first register Rt is the value to be stored, and the second register Rs is the base address. The actual address is Rs plus the immediate offset.

An important detail is that the first register field is called Rt rather than Rd because this instruction does not have a destination. The hardware repurposes the Rd field to hold the source register whose value is being stored.

The opcode is 1000. The control unit does not set RegWrite because nothing gets written to a register. Instead, it sets MemWrite to 1, which tells the memory to latch the data value on the next clock edge.

### BEQ

BEQ is branch if equal. It compares two registers and if they are equal, it jumps to a new address. The format is BEQ Rs1, Rs2, Offset. The offset is a signed eight-bit value, so it can range from negative 128 to positive 127.

The opcode is 1001. When the CPU executes BEQ, the control unit does not enable register writing. Instead, it enables the branch path. The ALU performs a subtraction of Rs1 minus Rs2, and the Zero flag tells us whether they were equal. If Z is 1, the PC gets updated to the current PC plus 2 plus the sign-extended offset. The plus 2 accounts for the fact that the PC has already moved past the branch instruction by the time it executes.

If the two registers are not equal, the branch is not taken, and execution continues with the next sequential instruction.

### JMP

JMP is an unconditional jump. It always takes the branch. The format is JMP Imm8. The immediate value is an absolute target address, not a relative offset.

The opcode is 1010. When the CPU fetches a JMP, the control unit sets the Jump signal high. The PC gets loaded with the immediate value directly. There is no condition to check.

### BGT

BGT is branch if greater than. It compares two registers as unsigned values, and if the first is greater than the second, it jumps to a new address. The format is BGT Rs1, Rs2, Offset.

The opcode is 1011. Like BEQ, the ALU performs a subtraction to compare. The branch is taken when the result is positive and not zero, which means S equals 0 and Z equals 0. If both conditions are met, the PC gets updated with the PC-relative offset.

The comparison is unsigned, which means values from 0 to 255 are compared as-is. There is no separate signed comparison instruction in this ISA.

## Worked Examples

Let me walk through a few full encodings to make this concrete.

For LDI R1, 10: the opcode is 0001, Rd is 01, Rs1 is 00, and the immediate is 00001010. Combined, this gives 0001 01 00 00001010, which is 0x140A in hex. In little-endian byte order, the bytes are 0A followed by 14.

For ADD R1, R2, R3: the opcode is 0010, Rd is 01, Rs1 is 10, and the field packs Rs2 as 11 followed by six zeros, giving 11000000 or 0xC0. The full instruction is 0010 01 10 11000000, which is 0x26C0. In bytes, that is C0 followed by 26.

For BEQ R1, R0, plus 4: assume the BEQ is at address 0x10. The target is 0x10 plus 2 plus 4, which equals 0x16. The opcode is 1001, Rs1 is 01, Rs2 is 00, and the offset is 00000100. The full instruction is 1001 01 00 00000100, which is 0x9404. In bytes, that is 04 followed by 94.

For BEQ R1, R0, minus 6: again assume the BEQ is at address 0x10. The target is 0x10 plus 2 plus negative 6, which equals 0x0C. The offset in binary is 11111010, which is 0xFA when treated as unsigned. The full instruction is 1001 01 00 11111010, which is 0x94FA. In bytes, that is FA followed by 94.

## Instruction Categories

I grouped my twelve instructions into a few categories for clarity.

There are three instructions for data movement: LDI loads a constant into a register, LW loads from memory into a register, and SW stores a register into memory.

There are two instructions for arithmetic: ADD and SUB.

There are three instructions for bitwise logic: AND, OR, and NOT.

There are three instructions for control flow: BEQ and BGT are conditional branches, and JMP is an unconditional jump.

And there is one system instruction: HLT, which stops the CPU.

## How Instructions Map to Control Signals

Each instruction activates a specific combination of control signals in the datapath.

For LDI, the control unit sets RegWrite to 1, ALUSrc to 1, and ALUOp to ADD. The ALU computes R0 plus the immediate, giving the immediate value itself, and writes it to the destination register.

For ADD, RegWrite is 1, ALUSrc is 0, and ALUOp is ADD. The ALU adds the two source registers.

For SUB, the same control signals as ADD, except ALUOp is SUB.

For AND, ALUOp is AND. For OR, ALUOp is OR. For NOT, ALUOp is NOT.

For LW, the control unit sets RegWrite, ALUSrc, and ALUOp to ADD. It also sets MemRead to 1. The ALU computes the address, memory is read, and the loaded value is written to the destination register.

For SW, the control unit sets MemWrite to 1, ALUSrc to 1, and ALUOp to ADD. The ALU computes the address, and the value in the source register is written to memory.

For BEQ, the control unit sets ALUOp to SUB and Branch to 1. The ALU performs the comparison subtraction. If the Zero flag is set, the PC gets updated with the branch target.

For JMP, the control unit sets Jump to 1. The PC gets loaded with the immediate value.

For BGT, the control unit sets ALUOp to SUB and Branch to 1. If the result of the subtraction is positive and not zero, the branch is taken.

For HLT, no control signals are active. The main loop in the simulator simply checks the opcode and breaks out.

## Summary

In total, my ISA has 12 instructions. Four of them are R-type (ADD, SUB, AND, OR), seven are I-type (LDI, NOT, LW, SW, BEQ, JMP, BGT), and one is a no-operand instruction (HLT). Together, they are enough to write meaningful programs including loops, conditionals, arithmetic, and memory access. The Fibonacci program, for example, uses LDI to load values, ADD to compute the next number, SW to store results, and HLT to end the program.
