; ECS-8 Prime Checker (simple reliable hand-written)
; N hardcoded in R1 (7 = prime, 8 = not)
; Checks div by 2 and by 3 using repeated sub (unrolled for small N)
; Result at mem[0x3C]

LDI R0, 0
LDI R1, 7          ; N (change to 8 to test not-prime)
LDI R2, 2          ; for div by 2
LDI R3, 0x3C

; Check div by 2: subtract 2 up to 4 times (enough for N<=9)
SW R1, R0, 0x50
LW R0, R0, 0x50
SUB R0, R0, R2
SW R0, R0, 0x50
LW R0, R0, 0x50
SUB R0, R0, R2
SW R0, R0, 0x50
LW R0, R0, 0x50
SUB R0, R0, R2
SW R0, R0, 0x50
LW R0, R0, 0x50
SUB R0, R0, R2
SW R0, R0, 0x50

; If any remainder was 0, it would have been even. For simplicity we check final rem after 4 subs
LW R0, R0, 0x50
BEQ R0, R0, NOT_PRIME

; Check div by 3 (subtract 3 a few times)
LDI R2, 3
SW R1, R0, 0x50
LW R0, R0, 0x50
SUB R0, R0, R2
SW R0, R0, 0x50
LW R0, R0, 0x50
SUB R0, R0, R2
SW R0, R0, 0x50
LW R0, R0, 0x50
SUB R0, R0, R2
SW R0, R0, 0x50

LW R0, R0, 0x50
BEQ R0, R0, NOT_PRIME

; If we got here, prime
LDI R0, 1
SW R0, R3, 0
JMP END

NOT_PRIME:
LDI R0, 0
SW R0, R3, 0

END:
HLT
