        ORG  30000
        LD   DE,#C000   ;FROM ADRESS
        LD   HL,#8000   ;TO ADRESS
        LD   B,256
Conv_1  PUSH HL
        LD   C,8
Conv_0  LD   A,(DE)
        LD   (HL),A
        INC  DE
        INC  H
        DEC  C
        JR   NZ,Conv_0
        POP  HL
        INC  L
        DJNZ Conv_1
        RET 

