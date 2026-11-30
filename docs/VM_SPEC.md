# ECS-8 Tiny Virtual Machine Specification (Day 5)

## Design Philosophy
This is a **register-stack** VM (not a full memory stack like the real Jack VM in Nand2Tetris).
- Uses only R1 (top of stack) and R2 (second element) as the "stack".
- This avoids needing a stack pointer and complex memory addressing in our tiny 4-register CPU.
- Perfectly valid for a minimal educational VM that still demonstrates:
  - Stack arithmetic (push/pop + binary ops)
  - Program control (labels, goto, if-goto)
  - Code generation (templates)

## VM Language (tiny subset of Jack VM)

### Arithmetic / Logical
- `push constant n`     — push 8-bit constant n onto stack (top = n)
- `pop`                 — discard top of stack
- `add`                 — pop y, pop x, push (x + y)
- `sub`                 — pop y, pop x, push (x - y)
- `and`                 — pop y, pop x, push (x & y)
- `or`                  — pop y, pop x, push (x | y)
- `eq`                  — pop y, pop x, push 1 if x==y else 0
- `gt`                  — pop y, pop x, push 1 if x > y else 0   (unsigned)

### Program Control
- `label L`             — define label L (for goto / if-goto)
- `goto L`              — unconditional jump to label L
- `if-goto L`           — pop top; if top != 0 then goto L

### Notes
- All values are 8-bit (0-255 unsigned).
- The "stack" is virtual: after push, top is in R1, previous top in R2.
- Translation uses temporary labels (e.g. TRUE_123, END_123) for if-goto / eq / gt.
- No function calls, no local/argument segments (too complex for 1-week project).
- This still proves the full abstraction layer: high-level concept → VM code → Assembly → Machine code → CPU datapath.

## Example Translation (add)

VM:
```
push constant 7
push constant 3
add
```

Generated Assembly (template):
```
LDI R1, 7
LDI R2, 3
ADD R1, R2, R1     ; R1 = R2 + R1  (note order: second + top)
```

For comparison (eq):
```
push constant 5
push constant 5
eq
```
→
```
LDI R1, 5
LDI R2, 5
SUB R2, R1, R2     ; R2 = R2 - R1   (second - top? wait careful in code)
BEQ R2, R0, TRUE_xx
LDI R1, 0
JMP END_xx
TRUE_xx:
LDI R1, 1
END_xx:
```

(The actual templates are in vm_translator.py with proper register management.)

## Why This Design?
- Easy code generation (no register allocation needed beyond R1/R2).
- Still requires understanding of stack discipline (LIFO).
- Directly maps to ECS-2 topics: VM stack arithmetic, program control, code generation.
- The full pipeline (vm → asm → hex → sim) is the "full stack" impress factor.

See vm_translator.py for the exact mapping templates.
