        ORG  #6000
        LD   HL,#0000
        LD   DE,#4000
        LD   BC,6144
        LDIR 
        EI 
        LD   HL,#4000
        CALL XX0
        ;LD HL,#4000
        ;CALL MBlackR
        ;LD  HL,#4004
        ;CALL MBlackL
        RET 

Mover_B

        LD   DE,0
BCoords EQU  $-2
        LD   A,0
LastMov EQU  $-1
        LD   C,(HL)
        SRL  C
        JR   NC,NoMoveL
        CP   1
        JR   Z,NoMoveL
        LD   A,E
        CP   7
        JR   NC,Try_New
        INC  E
        CALL PositDE
        CALL MBlackL
        JR   MovDone


NoMoveL SRL  C
        JR   NC,NoMoveR
        CP   2
        JR   Z,NoMoveR
        LD   A,E
        AND  A
        JR   Z,

NoMoveR SRL  C
        JR   NC,NoMoveU
        CP   3
        JR   Z,NoMoveU


NoMoveU SRL  C
        JR   NC,NoMoveD
        CP   4
        JR   Z,NoMoveD


XX0
Clear_B LD   B,32
ClB_LP0 PUSH HL
        XOR  A
        LD   (HL),A
        INC  L
        LD   (HL),A
        INC  L
        LD   (HL),A
        INC  L
        LD   (HL),A
        POP  HL
        CALL Down_HL
        DJNZ ClB_LP0
        RET 

MBlackD LD   E,L
        LD   D,H
        CALL UP_DE
        LD   B,32
MBD_LP0 HALT 
        PUSH BC
        PUSH HL
        PUSH DE
        LD   BC,32*256+255
MBD_LP1 PUSH HL
        PUSH DE
        LDI 
        LDI 
        LDI 
        LDI 
        POP  DE
        POP  HL
        CALL Down_HL
        CALL Down_DE
        DJNZ MBD_LP1
        XOR  A
        LD   (DE),A
        INC  E
        LD   (DE),A
        INC  E
        LD   (DE),A
        INC  E
        LD   (DE),A
        POP  DE
        POP  HL
        POP  BC
        DJNZ MBD_LP0
        RET 


MBlackU LD   E,L
        LD   D,H
        CALL Down_DE
        LD   B,31
MBU_LP0 CALL Down_HL
        CALL Down_DE
        DJNZ MBU_LP0
        LD   B,32
MBU_LP1 HALT 
        PUSH BC
        PUSH HL
        PUSH DE
        LD   BC,32*256+255
MBU_LP2 PUSH HL
        PUSH DE
        LDI 
        LDI 
        LDI 
        LDI 
        POP  DE
        POP  HL
        CALL UP_HL
        CALL UP_DE
        DJNZ MBU_LP2
        XOR  A
        LD   (DE),A
        INC  E
        LD   (DE),A
        INC  E
        LD   (DE),A
        INC  E
        LD   (DE),A
        POP  DE
        POP  HL
        POP  BC
        DJNZ MBU_LP1
        RET 


MBlackR LD   A,L
        ADD  A,7
        LD   L,A
        LD   C,32
MBR_LP1 HALT 
        PUSH HL
        LD   B,32
MBR_LP0 PUSH HL
        SLA  (HL)
        DUP  7
        DEC  L
        RL   (HL)
        EDUP 
        POP  HL
        CALL Down_HL
        DJNZ MBR_LP0
        POP  HL
        DEC  C
        JR   NZ,MBR_LP1
        RET 

;IN:  HL-адрес пустого блока в экране
MBlackL LD   A,L
        SUB  4
        LD   L,A
        LD   C,32
MBL_LP1 HALT 
        PUSH HL
        LD   B,32               ;Высота - 32 строчки
MBL_LP0 PUSH HL
        SRL  (HL)
        DUP  7
        INC  L
        RR   (HL)
        EDUP 
        POP  HL
        CALL Down_HL
        DJNZ MBL_LP0
        POP  HL
        DEC  C
        JR   NZ,MBL_LP1
        RET 

Down_DE EX   DE,HL
        CALL Down_HL
        EX   DE,HL
        RET 

UP_DE   EX   DE,HL
        CALL UP_HL
        EX   DE,HL
        RET 




Down_HL INC  H
        LD   A,H
        AND  #07
        RET  NZ
        LD   A,L
        ADD  A,#20
        LD   L,A
        RET  C
        LD   A,H
        SUB  #08
        LD   H,A
        RET 

UP_HL   DEC H
        LD A,H
        CPL 
        AND %00000111
        RET NZ
        LD A,L
        SUB 32
        LD L,A
        RET C
        LD A,H
        ADD A,8
        LD H,A
        RET 

