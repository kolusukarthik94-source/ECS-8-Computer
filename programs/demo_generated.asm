; --- VM Bootstrap ---
LDI R1, 0        ; clear top
LDI R2, 0        ; clear second
; push constant 7
MOV R2, R1       ; R2 = old top
LDI R1, 7      ; R1 = new top
; push constant 5
MOV R2, R1       ; R2 = old top
LDI R1, 5      ; R1 = new top
; add
ADD R1, R2       ; R1 = top + second
; push constant 12
MOV R2, R1       ; R2 = old top
LDI R1, 12      ; R1 = new top
; gt
MOV R3, R2       ; R3 = x
SUB R3, R1       ; R3 = x - y
BGT R3, R0, TRUE_0
LDI R1, 0         ; false
JMP END_1
TRUE_0:
LDI R1, 1         ; true
END_1:
BEQ R1, R0, SKIP_2
JMP IS_GREATER
SKIP_2:
; push constant 0
MOV R2, R1       ; R2 = old top
LDI R1, 0      ; R1 = new top
; pop
MOV R1, R2
JMP END
IS_GREATER:
; push constant 1
MOV R2, R1       ; R2 = old top
LDI R1, 1      ; R1 = new top
; pop
MOV R1, R2
END:
HLT
