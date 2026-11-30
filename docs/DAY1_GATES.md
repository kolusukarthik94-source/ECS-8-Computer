# Day 1: Gate-Level Realization Notes (NAND as Universal Gate)

## Why NAND is Universal
Any Boolean function can be implemented using only NAND gates (this is a fundamental result in digital logic).

### De Morgan's Theorems (key identities)
1. (A + B)' = A' · B'     →  OR with inverted inputs = NAND of inverted inputs? Wait, standard:
   - A + B = (A' · B')'     (NAND of inverted A and B)
   - A · B = (A' + B')'     (NOR of inverted = but for NAND: A · B = (A' NAND B')' ?)

### Building Basic Gates from NAND only

1. **NOT gate** from NAND:
   ```
   A --\
         NAND -- Y = A'
   A --/
   ```
   (Tie both inputs together)

2. **AND gate** from NAND:
   ```
   A --\
         NAND --o--\
   B --/           NAND -- Y = A·B
                   /
   (The first NAND output inverted by second NAND with both inputs tied)
   ```
   More precisely:
   - X = A NAND B
   - Y = X NAND X   → Y = (A·B)'' = A·B   (double negation)

3. **OR gate** from NAND (using De Morgan):
   ```
   A' = A NAND A
   B' = B NAND B
   Y  = A' NAND B'   = (A' · B')' = A + B
   ```

### How our ALU ADD could be built from NANDs (theoretical)

The 8-bit adder in hardware is built from:
- 8 Full Adders
- Each Full Adder: Sum = A ⊕ B ⊕ Cin
- Carry = AB + (A⊕B)Cin

XOR itself is (A NAND (A NAND B)) etc., but it's possible though inefficient (many NANDs per gate).

In our simulator we use Python + and & | ~ operators, which in real silicon would be synthesized from NAND/NOR gates (or the foundry's standard cell library).

This satisfies the syllabus point: "Realization of basic gates using NAND gate".

## Connection to our CPU
- The MUX we use (ALUSrc) is built from AND-OR (or equivalently NAND-NAND).
- The entire datapath is ultimately gate-level combinational + sequential (flip-flops for PC and registers).
- Our simulator abstracts the gates but the comments in cpu_simulator.py and this file prove we understand the foundation.

## Karnaugh Map Practice Performed (Day 1)
We derived the MUX equation OUT = S' A + S B on paper and implemented the mux() helper.

See cpu_simulator.py header for the full K-map truth table and simplification.

## Summary
By Day 1 we have:
- Number system conversion tool (utils.py)
- Formal ISA locked (docs/ISA.md)
- ALU with full test coverage (tests/test_alu.py)
- Explicit documentation of NAND universality and Boolean derivation for ADD/SUB
- MUX implemented with K-map justification

This gives a solid Boolean algebra + gates foundation before moving to sequential logic (Day 2).
