;Исходник mIntro.H с диска "3BiT" #01 (sources/found/), переведён в синтаксис sjasmplus.
;------ Micro Intro For 3Bit #01 ------
Period0 EQU  111
Period1 EQU  11
IntroY  EQU  11
M_Intro LD   A,M_Page
        CALL Open_PG
        CALL PlayMus
        LD   A,%01000111
        LD   (SymATTR),A
        LD   HL,IntText
        LD   B,InLines-1
Int_LP0 PUSH BC
        CALL InPrint
        PUSH HL
        LD   HL,Period0
        CALL WaitMUS
        CALL CLSLINE
        LD   HL,Period1
        CALL WaitMUS
        POP  HL
        POP  BC
        DJNZ Int_LP0
        CALL InPrint
Int_LP1 LD   HL,BrigTab
        LD   C,15
ANY_LP0 LD   A,(HL)
        INC  HL
        LD   DE,IntroY*32+#5800
        LD   B,32
ANY_LP1 LD   (DE),A
        INC  E
        DJNZ ANY_LP1
        HALT 
        HALT 
        CALL Any_Key
        JR   Z,ANY_CN0
        CALL CLSLINE
        CALL MuteMus
        JP   SS_SOFF
ANY_CN0 DEC  C
        JR   NZ,ANY_LP0
        JR   Int_LP1

BrigTab DB   %00000111,%01000101,%00000101
        DB   %01000001,%00000001,%00000000
        DB   %00000001,%01000001,%00000101
        DB   %01000101,%00000111,%00000111
        DB   %01000111,%01000111,%01000111

InPrint CALL InClear
        LD   B,(HL)
InPrLP0 INC  HL
        LD   A,(HL)
        CP   32
        RET  C
        PUSH HL
        PUSH BC
        CALL PriSymb
        POP  BC
        INC  B
        POP  HL
        JR   InPrLP0

InClear LD   BC,IntroY
        CALL Get_SAd
        LD   B,16
        XOR  A
InCleLP PUSH DE
        DUP  31
        LD   (DE),A
        INC  E
        EDUP 
        LD   (DE),A
        POP  DE
        INC  D
        DJNZ InCleLP
        RET 

CLSLINE LD   HL,BrigTab
CLS_LP0 LD   A,(HL)
        INC  HL
        LD   DE,IntroY*32+#5800
        LD   B,32
CLS_LP1 LD   (DE),A
        INC  E
        DJNZ CLS_LP1
        HALT 
        CP   B
        JR   NZ,CLS_LP0
        RET 

WaitMUS HALT 
        DEC  HL
        LD   A,H
        OR   L
        JR   NZ,WaitMUS
        RET 

InLines EQU  9
IntText DB   08,"Real Soft Makers"
        DB   14,"and"
        DB   12,"PATRIOTS"
        DB   12,"presents"
        DB   13,"a new"
        DB   06,"electronic magazine"
        DB   12,"3BIT #01"
        DB   12,"(C) 2005"
        DB   09,"PRESS ANY KEY"
        DB   tend


