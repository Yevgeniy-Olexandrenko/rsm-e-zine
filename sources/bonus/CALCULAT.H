;------ Арифметические процедуры ------

;------ Умножение: HL=DE*HL ------
Multip  PUSH BC
        LD   B,#10
        LD   A,H
        LD   C,L
        LD   HL,0
Mul1    ADD  HL,HL
        JR   C,Mul3
        RL   C
        RLA 
        JR   NC,Mul2
        ADD  HL,DE
        JR   C,Mul3
Mul2    DJNZ Mul1
Mul3    POP  BC
        RET 

;------ Деление: HL=HL/DE, DE=HL mod DE ------
Divide  PUSH    BC
        LD      B,D
        LD      C,E
        LD      DE,#0000
        LD      A,#10
Div1    ADD     HL,HL
        JR      C,Div3
        DEC     A
        JR      NZ,Div1
        POP     BC
        RET 
Div2    ADD     HL,HL
Div3    PUSH    AF
        RL      E
        RL      D
        LD      A,E
        SUB     C
        LD      A,D
        SBC     A,B
        JP      M,Div4
        LD      D,A
        LD      A,E
        SUB     C
        LD      E,A
        INC     L
Div4    POP     AF
        DEC     A
        JR      NZ,Div2
        POP     BC
        RET 

