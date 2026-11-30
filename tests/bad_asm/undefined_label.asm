BEQ R1, R0, END   ; forward ref to undefined label
LDI R1, 1
END: HLT
; Wait, this one is valid actually. Make one with no END
BEQ R1, R0, NEVER_DEFINED
LDI R1, 99
HLT
