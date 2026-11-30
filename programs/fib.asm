; ECS-8 Fibonacci (unrolled for 6 numbers, stores at 0x40-0x45)
; Sequence: 0, 1, 1, 2, 3, 5
; R0 = constant 1 (for increments)
; R1 = prev
; R2 = curr
; R3 = memory address pointer

LDI R0, 1      ; constant ONE (never overwrite R0)
LDI R1, 0      ; prev = F0
LDI R2, 1      ; curr = F1
LDI R3, 0x40

SW R1, R3, 0   ; [0x40] = 0
ADD R3, R3, R0 ; addr++
SW R2, R3, 0   ; [0x41] = 1
ADD R3, R3, R0

ADD R1, R1, R2 ; prev = 0+1 = 1
SW R1, R3, 0   ; [0x42] = 1
ADD R3, R3, R0

ADD R2, R2, R1 ; curr = 1+1 = 2
SW R2, R3, 0   ; [0x43] = 2
ADD R3, R3, R0

ADD R1, R1, R2 ; prev = 1+2 = 3
SW R1, R3, 0   ; [0x44] = 3
ADD R3, R3, R0

ADD R2, R2, R1 ; curr = 2+3 = 5
SW R2, R3, 0   ; [0x45] = 5
ADD R3, R3, R0

HLT
