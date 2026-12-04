        ORG    #C000
        INCBIN "7.m"
DATALEN EQU    $-#C000
        ORG    #6000
        LD     HL,#C000
        LD     DE,#8000
        LD     BC,DATALEN
        LD     A,4
        CALL   HRUST
        RET 
;$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$
;$                                                             $
;$ HRUST LIBRARY v2.03 by Dmitry Pyankov ReMix by Dr.Lion/RSM  $
;$                                                             $
;$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$
;Редактирован: 2.08.2004
;IN:    HL-адрес исходного блока;
;       BC-длина исходного блока;
;       DE-адрес упакованного блока;
;       A -длина дополнительной информации заголовка.
;------ Параметры упаковщика: ------
USEBNK0 EQU  #10                ;Если установить:
USEBNK1 EQU  #13                ;USEBNK2=USEBNK1
USEBNK2 EQU  #14                ;OKNO=#2000
USEBNK3 EQU  #16                ;То будет использовано
OKNO    EQU  #4000              ;только две страницы!
;------ Начало упаковки блока+параметры ------
HRUST   JR   PackIT
FSPEED  DB   255                ;Скорость (качество) упаковки
CHKPOIN DW   0
FROM    DW   0                  ;Копия входных параметров
TO      DW   0
TOPACK2 DW   0
MAXONE  EQU  8                  ;Системные параметры
MAXNOT  EQU  42
BIGKOL  DW   0
TEKADR  DW   0
HEADER  DB   "Hrst2"            ;Начальные данные заголовка
FLAGS   DB   %00000110
FLENGTH DW   0
PACKLEN DW   0
DOPINFO DB   0
LHEADER EQU  $-HEADER
PACKCRC DW   0                  ;Дополнительные данные для
ISHCRC  DW   0                  ;заголовка
;;NAME  DS   14
;;DIR   DB   0
;;MEMO  DS   VARIABLE
;------ Собственно процесс упаковки ------
PackIT  DI 
        LD   (FLENGTH),BC
        LD   (FROM),HL
        LD   (TO),DE
        LD   (DOPINFO),A
        LD   (TEKADR),HL
        LD   (NACHADR),HL
        CP   4
        JR   C,NOISHCR
        PUSH HL
        PUSH BC
        CALL CRCINIT
        POP  BC
        POP  HL
        CALL CRCCALC
        LD   (ISHCRC),DE
NOISHCR CALL INIT
        CALL PERCINI
        CALL CHECINI
        LD   A,(FSPEED)
        LD   (FSPEED2),A
        LD   HL,#0FFF
        LD   (MAXPOSL),HL
        XOR  A
        LD   (NOTKOL),A
        LD   D,0
        LD   A,(DOPINFO)
        ADD  A,LHEADER
        LD   E,A;
        LD   HL,(TO)            ;Оставим место под заголовок
        ADD  HL,DE
        LD   (TOPACK2),HL       ;Начало упакованных данных
        EX   DE,HL
        LD   HL,(FROM)          ;6 Last Bytes
        LD   BC,(FLENGTH)
        ADD  HL,BC
        LD   BC,6
        AND  A
        SBC  HL,BC              ;На этом адресе закончить
        LD   (LSTBYTE),HL       ;упаковку
        LDIR 
        LD   (PUTBITB),DE
        LD   A,1
        LD   (PUTBITC),A
        CALL POISK
        LD   HL,(TEKADR)
        LD   A,(HL)
        CALL PUTBYTE
        INC  HL
        LD   (TEKADR),HL
        JR   CRUN2
CRUN1   CALL POISK
        CALL PUT
        CALL CHECK
        JR   C,CRUNEEE
CRUN2   LD   DE,(TEKADR)

        LD   A,D                ;Вывод процентовки в процессе
        CP   0                  ;упаковки данных
SKIP    EQU  $-1                ;
        CALL NZ,PERCENT         ;

        LD   HL,0
LSTBYTE EQU  $-2
        OR   A
        SBC  HL,DE
        JR   Z,CRUNEND
        LD   A,H
        CP   16
        JR   NC,CRUN1
        LD   (MAXPOSL),HL
        JR   CRUN1
CRUNEND CALL PUTNOTT
        LD   B,6
        LD   A,%01100110
        ADD  A,A
        CALL PB
        DJNZ $-4
        LD   A,0
        CALL PUTBYTE
        CALL NC,PB0
        JR   NC,$-3
        CALL CHECK2
        JR   C,CRUNEEE
        LD   A,%00000110
        JR   $+2+2
CRUNEEE LD   A,%00000111
        LD   (FLAGS),A

        CALL PERCENT            ;Процентовка после упаковки

        LD   HL,(PUTBITB)
        LD   DE,(TOPACK2)
        OR   A
        SBC  HL,DE              ;Длина блока без заголовка
        LD   (PACKLEN),HL
        LD   A,(DOPINFO)
        CP   2
        JR   C,NOPACKC
        LD   HL,(ISHCRC)
        LD   (PACKCRC),HL
        LD   A,(FLAGS)
        RRA 
        JR   C,NOPACKC
        CALL CRCINIT
        LD   HL,(TOPACK2)
        LD   BC,(PACKLEN)
        CALL CRCCALC
        LD   (PACKCRC),DE
NOPACKC LD   HL,HEADER
        LD   DE,(TO)
        LD   A,(DOPINFO)
        ADD  A,LHEADER
        LD   C,A
        LD   B,0
        LDIR 
        LD   HL,(PUTBITB)
        LD   DE,(TO)
        OR   A
        SBC  HL,DE              ;Полная длина блока
        PUSH HL
        POP  BC
        EXX 
        LD   HL,#2758
        EXX 
        EI 
        RET 
;======
POISK   LD (OLDSP2),SP

        LD HL,FROMJ; 2 powtorow eshe
        LD (JUMP1),HL;   ne bilo

        LD HL,SKACH2+2;posl. mozet bit'
        LD (SKACH2),HL;  bolshe 2

        XOR A
        LD (KOLODIN),A
        LD HL,#FF
        LD (BIGKOL),HL

        LD HL,(MAXPOSL)
        DEC HL
        DEC HL
        LD (MAXPSL),HL
        INC HL
        INC HL
        LD A,H
        OR A
        JR NZ,PSK2
        LD A,L
        DEC A
        JP Z,KONETS; iskat' nechego
        DEC A
        JP NZ,PSK2
        LD HL,KONETS
        LD (SKACH2),HL; max len=2
        JR PSK2

PSK2    LD HL,(TEKADR)
        LD D,H
        LD E,L

        LD BC,OKNO; mozno izmenit'
        OR A
        SBC HL,BC
        INC HL
        PUSH HL

        LD BC,(PUTBITB)
        OR A
        SBC HL,BC
        JR NC,$+4
        POP HL
        PUSH BC

        POP IX

;MIN_ADRESS+1: ST.B.=C ML.B.=LX

        LD A,(DE)
        LD L,A
        INC DE
        LD A,(DE)
        DEC DE
        OR %11100000
        LD H,A
        ADD HL,HL;adres tabl1

        EXX 
        OUT (C),H
        EXX 

        LD SP,HL
        EX DE,HL
        INC HL
        POP DE;iz tabl1,adres w
;                 fajle predyd.baita
        PUSH HL;polozili w tabl1 tekushi

        LD (OLDSP21),HL
        LD (TOSP),DE;polozili w tabl2

        EXX 
        OUT (C),L
        EXX 

        LD HL,(TEKADR)
        INC HL
        LD (NEXTADR),HL
        LD A,(HL)
        LD (POISK5+1),A

        EX DE,HL

;HL=PRED_ADR+1 ;DE=TEK_ADR+1

        INC DE
;HL=PRED_ADR+1 ;DE=TEK_ADR+2
        LD (POISK81),DE
        JP POISK52

POISKA1
        JP NZ,KONETS
        LD A,L
        CP LX
        JP NC,POISK5
        JP KONETS

POISK8  LD DE,0; (TEKADR)+2
POISK81 EQU $-2
        LD HL,0
ADRFILE EQU $-2
        LD B,#60
POISK7
;;      XOR   A
;;      OUT   (#fe),A
        DEC HL
POISK61
        ADD HL,HL
        SET 7,H
        BIT 6,H
        SET 6,H

        EXX 
        JR Z,BNK1
        OUT (C),D
        JR BNK2
BNK1    OUT (C),E
BNK2
        EXX 

        LD SP,HL
        POP HL
POISK51
        EXX 
        OUT (C),L
        EXX 
POISK52
        LD A,HX
        CP H
        JR NC,POISKA1
POISK5
        LD A,0
        CP (HL)
        JP NZ,POISK61
;   2 powtora est'
POISK04 EQU $-2
;;      LD    A,7
;;      OUT   (#fe),A

        INC HL
JUMP1   EQU $+1
        JP $+3;OR POISK72
FROMJ
;;      AND   A
        SBC HL,DE
        LD A,H
        INC A
        JR NZ,TWO1
        LD A,2
        LD (KOLODIN),A
        LD (SMESH),HL
        LD (NEXTADR),DE
TWO1
        LD A,.POISK72
        LD (JUMP1),A
        LD A,'POISK72
        LD (JUMP1+1),A

        ADD HL,DE
POISK72

        JP $+3
SKACH2  EQU $-2

        LD A,(DE)
        CP (HL)
        JP NZ,POISK7

;   dwa powtora zafiksirowano
POISK71 LD (ADRFILE),HL
        LD BC,0;  -2
MAXPSL  EQU $-2
        LD A,(DE)
        CPI 
        INC DE
        JR NZ,$+7
        JP PE,$-6
        JR $+5

        DEC HL
        DEC DE
        INC BC

        LD (SM1),HL
        LD HL,0
MAXPOSL EQU $-2
        OR A
        SBC HL,BC
        LD A,H
        OR A
        JR NZ,PSK1

        LD A,L
        DEC A
        CP 0
KOLODIN EQU $-1
        JP C,POISK8
        JR NZ,PSK1B
        LD B,A
        LD A,(SMESH+1)
        CP #FF-30+1
        JR C,PSK1C
        LD HL,(SM1)
        OR A
        SBC HL,DE
        LD A,H
        CP #FF-30+1
        JP C,POISK8

PSK1C   LD A,B
PSK1B   INC A
        LD HL,0
SM1     EQU $-2
        OR A
        SBC HL,DE
        CP 4
        JR NC,PSK1A

        LD B,A
        LD A,H
        CP #FF-29+1
        JP C,POISK8
        LD A,B

PSK1A   LD (KOLODIN),A
        LD (SMESH),HL
        LD (NEXTADR),DE
        JP POISK8

PSK1    LD (BIGKOL),HL
        LD A,#FF
        LD (KOLODIN),A
        LD HL,(SM1)
        OR A
        SBC HL,DE
        LD (SMESH),HL
        LD (NEXTADR),DE

KONETS
OLDSP21 EQU $+1
        LD HL,0
TOSP    EQU $+1
        LD DE,0

        ADD HL,HL
        SET 7,H
        BIT 6,H
        SET 6,H

        EXX 
        JR Z,BNK1A
        OUT (C),D
        JR BNK2A
BNK1A   OUT (C),E
BNK2A
        EXX 
        LD SP,HL
        POP HL
        PUSH DE

        EXX 
        OUT (C),L
        EXX 

OLDSP2  EQU $+1
        LD SP,0
        LD A,(KOLODIN)

        OR A
        RET NZ

        LD A,(NOTKOL)
        CP 12
        RET NC

        LD HL,(TEKADR)
        LD D,H
        LD E,L
        LD A,(HL)
        DEC HL
        LD BC,8
        CPDR 
        RET NZ
        INC HL
        LD BC,0
NACHADR EQU $-2
        OR A
        SBC HL,BC
        RET C
        ADD HL,BC

        SBC HL,DE
        LD A,1
        LD (KOLODIN),A
        LD (SMESH),HL

        RET 
NEXTADR DW 0
SMESH   DW 0
;=======
FILLPOI LD A,(KOLODIN)
        CP #FF
FSPEED2 EQU $-1
        RET NC
        LD (OLDSP4),SP
        DEC A
        LD LX,A
        LD HL,(TEKADR)
        LD B,H
        LD C,L
FILPO1  INC BC
        LD H,B
        LD L,C

        LD E,(HL)
        INC HL
        LD A,(HL)
        OR %11100000
        LD D,A
        EX DE,HL; DE=TEKADR+1
        ADD HL,HL; ADR TABL1

        EXX 
        OUT (C),H
        EXX 

        LD SP,HL
        POP HL
        PUSH DE
        EX DE,HL

        ADD HL,HL
        SET 7,H
        BIT 6,H
        SET 6,H

        EXX 
        JR Z,BNK1B
        OUT (C),D
        JR BNK2B
BNK1B   OUT (C),E
BNK2B
        EXX 

        LD SP,HL
        POP HL
        PUSH DE

        EXX 
        OUT (C),L
        EXX 

        DEC LX
        JR NZ,FILPO1

OLDSP4  EQU $+1
        LD SP,0
        RET 
;=======
PUT     CALL NACH3
        LD (TEKADR),HL
        RET 

NACH3   LD A,(KOLODIN)
        AND A
        JP Z,NOTCOMP
        CALL PUTNOTT
COMPYES
        LD A,(KOLODIN)
        CP 2
        JR Z,DWA
        JR NC,TRI
;;ODIN
        CALL PB0
        CALL PB0
        CALL PB0
        LD A,(SMESH)
        RRA 
        RRA 
        RRA 
        CALL PB
        RLA 
        CALL PB
        RLA 
        CALL PB
        LD HL,(TEKADR)
        INC HL
        RET 
DWA
        CALL PB0
        CALL PB0
        CALL PB1
        LD A,(SMESH)
        CALL PUTBYTE
        JP TRI5;WSE

TRI     LD A,(KOLODIN)
        CP 3
        JR NZ,BOLEE3
        CALL PB0
        CALL PB1
        CALL PB0
        JR TRI1

BOLEE3  CP 15
        JR NC,BOLEE14
        CALL PB0
        SUB 3
BOL1    CALL PB1
        CALL PB1
        SUB 3
        JR NC,BOL1
        ADD A,3
        RRA 
        RRA 
        CALL PB
        RLA 
        CALL PB
        JR TRI1

BOLEE14 JR NZ,BOLE15
        CALL PB0
        LD B,10
        CALL PB1
        DJNZ $-3
        JR TRI1

BOLE15  LD A,%01100110
        ADD A,A
        CALL PB
        ADD A,A
        JR NZ,$-4
        LD A,(KOLODIN)
        CP #FF
        JR Z,BOLE15A
        CALL PUTBYTE
        JR TRI1

BOLE15A LD BC,(BIGKOL)
        LD A,B
        OR A
        JR Z,BOLE15B
        CALL PUTBYTE

BOLE15B LD A,C
        CALL PUTBYTE
;kodirowka distantsijdlja stringow>=3;
TRI1    LD HL,(SMESH)
        LD A,H
TRI11   INC A
        JR NZ,TRI2
        CALL PB1
        LD A,L
        CALL PUTBYTE
        JP TRI5

TRI2    CALL PB0

        LD A,H
        CP #FF-2
        JR NC,TRI3A
        CP #FF-6
        JR NC,TRI3B
        CP #FF-14
        JR NC,TRI3C
        JR TRI3D

TRI3A   CALL PB1
        CALL PB1
        ADD A,1
        RRA 
        CALL PB
        JR TRI4

TRI3B   CALL PB1
        CALL PB0
        ADD A,3
        RRA 
        RRA 
        CALL PB
        RLA 
        CALL PB

        LD HL,(SMESH)
        JR TRI4

TRI3C   CALL PB0
        CALL PB1
        ADD A,7
        RRA 
        RRA 
        RRA 
        CALL PB
        RLA 
        CALL PB
        RLA 
        CALL PB
        JR TRI4

TRI3D   CP #FF-29+1
        JR C,TRI3E

        CALL PB0
        CALL PB0
        ADD A,15
        RRA 
        RRA 
        RRA 
        RRA 
        CALL PB
        RLA 
        CALL PB
        RLA 
        CALL PB
        RLA 
        CALL PB
        JR TRI4

TRI3E   CALL PB0
        CALL PB0

        CALL PB0
        CALL PB0
        CALL PB0
        CALL PB0
        CALL PUTBYTE

TRI4    LD A,L
        CALL PUTBYTE
;WSE
TRI5    CALL FILLPOI
        LD HL,(NEXTADR)
        RET 
;=====
NOTCOMP LD A,0
NOTKOL  EQU $-1
        OR A
        JP NZ,$+9
        LD HL,(TEKADR)
        LD (ADRNOT),HL

        INC A
        LD (NOTKOL),A
        CP MAXNOT
        CALL Z,PUTNOT
        LD HL,(TEKADR)
        INC HL
        RET 

PUTNOTT LD A,(NOTKOL)
        OR A
        RET Z
PUTNOT  LD B,A
        LD HL,0
ADRNOT  EQU $-2
        CP 12
        JR C,PUTNOT2
        LD A,%01100010
        ADD A,A
PUTNOT3 CALL PB;6 RAZ
        ADD A,A
        JR NZ,PUTNOT3
        LD A,B
        SUB 12
        RRA 
        RRA 
        RRA 
        RRA 
        RRA 
        CALL PB
        RLA 
        CALL PB
        RLA 
        CALL PB
        RLA 
        CALL PB
        RLA 
        PUSH AF

PUTNOT1 RES 0,B
PUTNOT4 LD A,(HL)
        CALL PUTBYTE
        INC HL
        DJNZ PUTNOT4
        XOR A
        LD (NOTKOL),A
        POP AF
        RET NC
        CALL PB1
        LD A,(HL)
        CALL PUTBYTE
        RET 
PUTNOT2
        CALL PB1
        LD A,(HL)
        CALL PUTBYTE
        INC HL
        DJNZ PUTNOT2
        XOR A
        LD (NOTKOL),A
        RET 

;=====
PB0     OR A
        JR $+3
PB1     SCF 
PB      PUSH HL
        LD HL,PUTBITC
        DEC (HL)
        JR Z,PUTBIT2
        INC (HL)
        RL (HL)
        JR NC,PUTBIT3
        PUSH AF
        LD A,0
PUTBITC EQU $-1
        LD (0),A
PUTBITA EQU $-2
        LD A,1
        LD (PUTBITC),A
        POP AF
        POP HL
        RET ;CF=1
PUTBIT2
        INC (HL)
        RL (HL)
        LD HL,(PUTBITB)
        LD (PUTBITA),HL
        INC HL
        LD (PUTBITB),HL
PUTBIT3 POP HL
        RET ; CF=0

PUTBYTE PUSH HL
        LD HL,0
PUTBITB EQU $-2
        LD (HL),A
        INC HL
        LD (PUTBITB),HL
        POP HL
        RET 
;=====
INIT    EXX 
        LD BC,#7FFD
        LD D,USEBNK1
        LD E,USEBNK2
        LD H,USEBNK3
        LD L,USEBNK0
        EXX 

;        EXX
;        OUT (C),E
;        EXX
;        CALL OBNUL

;        EXX
;        OUT (C),D
;        EXX
;        CALL OBNUL

        EXX 
        OUT (C),H
        EXX 
        CALL OBNUL
        EXX 
        OUT (C),L
        EXX 
        RET 

OBNUL   XOR A
        LD HL,#C000
        LD (HL),A
        INC L
        JR NZ,$-2
        INC H
        JR NZ,$-5
        RET 


CHECINI XOR A
        LD (CHECK_S),A
        LD (CHECK+1),A

        LD HL,(CHKPOIN)
        LD A,H
        OR L
        JR NZ,$+2+2+3
        LD A,#C9
        LD (CHECK_S),A

        LD DE,(FROM)
        ADD HL,DE
        EX DE,HL
        LD HL,0
        SBC HL,DE
        LD (CHKADR),HL

        RET 

CHECK_S NOP 
        LD HL,(TEKADR)
        LD DE,0
CHKADR  EQU $-2
        ADD HL,DE
        RET NC;do tochki prowerki eshe
;                            ne doshli.
        LD A,#C9
        LD (CHECK_S),A
        JR CHECKS

CHECK   OR A
        NOP 
        LD HL,(FROM)
        LD DE,64
        SBC HL,DE
        LD DE,(PUTBITB)
        SBC HL,DE
        JR NC,CHECK_S
;                prowerjat poka ne nado.

        LD A,#C9
        LD (CHECK+1),A

CHECKS  LD HL,(TOPACK2)
        LD DE,(PUTBITB)
        AND A
        SBC HL,DE
        DEC HL
        DEC HL
        DEC HL
        DEC HL
        DEC HL
        DEC HL
        PUSH HL
        LD HL,(TEKADR)
        LD DE,(FROM)
        AND A
        SBC HL,DE
        POP DE
        AND A; HL - bilo, DE -stalo.
        SBC HL,DE
        RET NC; wse normalno.

; FAJL ne pakuetsa!

LDIRNP
        LD HL,(FROM)
        LD DE,(TOPACK2)
        LD BC,(FLENGTH)
        LDIR 
        LD (PUTBITB),DE
        SCF 
        RET 

;prowerka posle pakowki.

CHECK2
        LD HL,(PUTBITB)
        LD DE,(FROM)
        OR A
        SBC HL,DE
        RET NC;ishodnij fajl poporchen.

        LD HL,(PUTBITB)
        LD DE,(TOPACK2)
        OR A
        SBC HL,DE; pack len.
        EX DE,HL
        LD HL,(FLENGTH)
        OR A
        DEC HL
        SBC HL,DE
        JR C,LDIRNP
        RET 

        INCLUDE "crc16f2"
        INCLUDE "percent"


