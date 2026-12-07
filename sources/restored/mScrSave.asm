;Исходник mScrSave.H с диска "3BiT" #01 (sources/found/), переведён в синтаксис sjasmplus.
;------ Скрин сейвер "DIGITAL WATERFALL" для журнала ------
ScrSave LD   A,X_Page
        CALL Open_PG
        LD   HL,#4000
        LD   DE,#C000
        LD   BC,6912
        LDIR 
        CALL SSavCLS
        LD   HL,#4000
        LD   BC,6144
        XOR  A
        CALL FillMem
        LD   HL,#5800
        LD   BC,768
        LD   A,%01000100
        CALL FillMem
SS_Loop LD   HL,LineBuf
        PUSH HL
        LD   C,16
SS_Lop1 LD   B,4
        PUSH HL
        LD   DE,#FF00
        CALL RNDCalc
        POP  HL
SS_Lop0 RLCA 
        JR   NC,SS_Lab1
        LD   (HL),#20
        RLCA 
        JR   SS_Lab0
SS_Lab1 RLCA 
        LD   (HL),"0"
        JR   NC,SS_Lab0
        INC  (HL)
SS_Lab0 INC  HL
        DJNZ SS_Lop0
        DEC  C
        JR   NZ,SS_Lop1
        LD   HL,#50C0
        LD   DE,#50E0
        LD   BC,23*256+#58
SS_Lop2 PUSH BC
        PUSH HL
        PUSH DE
        CALL Copy_LN
        POP  DE
        POP  HL
        CALL UPPosHL
        CALL UPPosDE
        POP  BC
        DJNZ SS_Lop2
        LD   HL,#4000
        POP  DE
        CALL Print64
        HALT 
        CALL Any_Act
        JR   Z,SS_Loop
        LD   BC,#0B0B
        CALL Get_SAd
        LD   HL,SSprite
        LD   BC,#0A02
        SCF 
        CALL PrinSPR
        LD   B,100
SS_Lop3 HALT 
        DJNZ SS_Lop3
        CALL SSavCLS
        LD   A,X_Page
        CALL Open_PG
        LD   HL,#C000
        LD   DE,#4000
        LD   BC,6912
        LDIR 
        RET 

SSavCLS LD   HL,#5800
        LD   DE,#0300
        JP   ScrnCLS

SSprite INCBIN "SSprite.C"

