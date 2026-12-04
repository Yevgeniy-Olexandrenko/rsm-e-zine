;Hrust2.4 by Hrumer+Alone
KUDA=#6000
pgTEXT=#10
pgKEYS=#11
;#13,#14,#16,#17 - ссылки по ключам

;почему пакует лучше Хрумерского?
;1.словарь 32K (а не 16!)
;2.ошибка оригинала:граница длинной ссылки
;3.lazy evaluation, как в RARе
;последний пункт отключабельный (см.ниже)

FILELEN=#5DFB
        ORG -FILELEN
        INCBIN "0.m",-$


        ORG #6000
WASPACK DISP #4000

;HL=SIZE
;файл приткнут к концу памяти

PACKING PUSH HL
        PUSH HL
        DI 
        LD   BC,#7FFD
        LD   HL,pgKEYS*256+pgTEXT
        LD   DE,#02EC
        LD   A,#13
        CALL CLPG
        LD   A,#14
        CALL CLPG
        LD   A,#16
        CALL CLPG
        LD   A,#17
        CALL CLPG
        LD   A,H
        CALL CLPG
        OUT  (C),L
        EXX 
        POP  DE
        XOR  A
        LD   H,A
        LD   L,A
        SBC  HL,DE
        LD   (TEKADR),HL
        LD   (FILEbeg),HL
        LD   HL,#FFF
        LD   (MAXPOSL),HL
        LD   (NOTKOL),A
        LD   DE,KUDA
        LD   HL,hr21
        LD   BC,4
        LDIR 
        POP  HL
        EX   DE,HL
        LD   (HL),E
        INC  HL
        LD   (HL),D
        INC  HL
        INC  HL
        INC  HL
        EX   DE,HL

        LD   C,6
        LD   HL,-6
        LDIR 
        LD   (PUTBITB),DE
        LD   A,1
        LD   (PUTBITC),A
        CALL POISK
        LD   HL,(TEKADR)
        LD   A,(HL)
        CALL PUTBYTE
        INC  HL                 ;
        CALL CRUNGO             ;CRUN1

CRUNEND CALL PUTNOTT
        LD   B,6
        LD   A,#66
        ADD  A,A                ;$-4
        CALL PUTBIT
        DJNZ $-4
        LD   A,B
        CALL PUTBYTE
        CALL NC,PUT0
        JR   NC,$-3
        LD   HL,(PUTBITB)
        LD   DE,-KUDA-8
        ADD  HL,DE
        LD   (KUDA+6),HL
        RET 

;no lazy evaluation
CRUN1   LD   (TEKADR),HL
        EX   DE,HL
        LD   HL,-6
        OR   A
        SBC  HL,DE
        RET  Z
        LD   A,H
        CP   #10
        JR   NC,$+5
        LD   (MAXPOSL),HL
        CALL POISK
        CALL NACH3
        JR   CRUN1

;lazy evaluation
CRUN0   CALL POISK
        LD   HL,(TEKADR)
        INC  HL
        EX   DE,HL
        LD   HL,-6
        OR   A
        SBC  HL,DE
        JP   Z,NACH3
        LD   (TEKADR),DE ;!
        LD   A,H
        CP   #10
        JR   NC,$+5
        LD   (MAXPOSL),HL
        LD   A,(KOLODIN)        ;$+5
        CP   2
        JR   C,NLQ
        LD   IX,(LZfulln)
        LD   BC,(LZafter)
        LD   HL,(SMESH)
        PUSH BC
        PUSH HL
        PUSH IX
        PUSH AF
        CALL POISK
        POP  BC
        POP  IX
        POP  HL
        POP  DE
        LD   A,(KOLODIN)
        SCF 
        SBC  A,B
        JR   Z,LONGn2
        JP   NC,LONGER
NOLONGE LD   A,B
        LD   (KOLODIN),A
        LD   (SMESH),HL
        LD   (LZafter),DE
        LD   (LZfulln),IX
        EXX 
        OUT  (C),H
        EXX 
SPoldky EQU  $+1
        LD   HL,0
        LD   DE,(LZoldky)
        LD   (HL),E
        INC  L
        LD   (HL),D
        EXX 
        OUT  (C),L
        EXX 
NLQ     LD   HL,(TEKADR)
        DEC  HL
        LD   (TEKADR),HL
;запись в output на основе KOLODIN и SMESH
NOLONGQ CALL NACH3
CRUNGO  LD   (TEKADR),HL
        EX   DE,HL
        LD   HL,-6
        OR   A
        SBC  HL,DE
        RET  Z
        LD   A,H
        CP   #10
        JR   NC,$+5
        LD   (MAXPOSL),HL
        JP   CRUN0              ;$+5
LONGn2  LD   A,H
        CP   #E2
        JR   C,LONGER
        LD   A,(SMESH+1)
        CP   #E2
        JR   C,NOLONGE
LONGER  LD   HL,(TEKADR)
        DEC  HL
        LD   (TEKADR),HL
        CALL NEPAK
        LD   (TEKADR),HL
        JR   NOLONGQ

POISK   LD   (POISKSP),SP       ;DE=TEKADR
        LD   A,62
        LD   (LZjump),A
        LD   HL,LZ3CP
        LD   (LZexit),HL
        XOR  A
        LD   (KOLODIN),A
        LD   HL,255
        LD   (LZfulln),HL
        LD   HL,(MAXPOSL)
        OR   H
        DEC  HL
        DEC  HL
        LD   (MAXPOSLm2),HL
        JR   NZ,pOISKU
        INC  L
        JP   Z,LZnfnd
        DEC  L
        JR   NZ,pOISKU
        LD   HL,LZnfnd
        LD   (LZexit),HL
pOISKU  LD   BC,(PUTBITB)
        LD   HL,#8001           ;
        ADD  HL,DE              ;арифметич. начало окна
        JR   NC,pushbc          ;может получиться отрицательным!
        PUSH HL
        SBC  HL,BC
        JR   NC,$+4             ;HL>BC
        POP  HL
pushbc  PUSH BC
        POP  IX                 ;$+4 реальное начало окна
        LD   A,(DE)
        RLCA 
        LD   C,A
        INC  DE
        LD   A,(DE)
        LD   (LZbyte2),A
        RRCA 
        XOR  C
        LD   L,A
        XOR  C
        OR   #E0
        LD   H,A
        ADD  HL,HL
        LD   (SPoldky),HL
        EXX 
        OUT  (C),H
        EXX 
        LD   SP,HL
        POP  HL
        PUSH DE
        LD   (LZoldky),HL
        EXX 
        OUT  (C),L
        EXX 
        EX   DE,HL
        LD   (LZnxadr),HL
        LD   (LZafter),HL
        INC  HL
        LD   (LZadol3),HL
        EX   DE,HL
        JR   LZGO

;сравниваем 3-й байт
LZ3CP   LD   A,(DE)
        CP   (HL)
        JR   NZ,LZbad3
        LD   (LZadr3),HL
MAXPOSLm2=$+1
        LD   BC,0
LZCPI   LD   A,(DE)
        CPI 
        JR   NZ,LZCPIQ
        INC  DE
        JP   PE,LZCPI
        JR   LZCPImx
LZCPIQ  DEC  HL
        INC  BC
LZCPImx LD   (LZcurad),HL
MAXPOSL=$+1
        LD   HL,0
        XOR  A
        SBC  HL,BC
        OR   H
        JR   NZ,LZbig
        LD   A,L
        DEC  A
KOLODIN=$+1
        CP   0
        JR   C,LZcont
        JR   NZ,LZM
        LD   B,A
        LD   A,(SMESH+1)
        CP   #E2
        JR   C,LZmE
        LD   HL,(LZcurad)
        OR   A
        SBC  HL,DE
        LD   A,H
        CP   #E2
        JR   C,LZcont
LZmE    LD   A,B
LZM     INC  A
LZcurad=$+1
        LD   HL,0
        OR   A
        SBC  HL,DE
        CP   4
        JR   NC,LZb4
        LD   B,A
        LD   A,H
        CP   #E3
        JR   C,LZcont
        LD   A,B
LZb4    LD   (KOLODIN),A
        LD   (SMESH),HL
        LD   (LZafter),DE
LZadol3=$+1                     ;
LZcont  LD   DE,0               ;адрес старого 3-го байта
LZadr3=$+1
        LD   HL,0               ;адрес 3-го байта
LZbad3  DEC  HL
LZbad2  ADD  HL,HL
        LD   A,H
        RLCA 
        RLCA 
        AND  3
        SET  7,H
        SET  6,H
        EXX 
        CP   D
        SBC  A,E
        OUT  (C),A
        EXX 
        LD   SP,HL
        POP  HL
        EXX 
        OUT  (C),L
        EXX 
LZGO    LD   A,HX
        CP   H
        JR   NC,LZokno7         ;м.б.кончилось окно?
LZbyte2=$+1
LZwokne LD   A,0                ;проверка 2-го байта, т.к.
        CP   (HL)               ;он был маскирован в ключе
        JP   NZ,LZbad2
        INC  HL
LZjump  JR   LZEXIT
LZ2CP   SBC  HL,DE
        LD   A,H
        INC  A
        JR   NZ,lznshor
        LD   A,2
        LD   (KOLODIN),A
        LD   (SMESH),HL
        LD   (LZafter),DE
lznshor LD   A,24
        LD   (LZjump),A
        ADD  HL,DE
LZexit=$+1
LZEXIT  JP   LZ3CP

LZbig   LD   (LZfulln),HL
        LD   HL,(LZcurad)
        XOR  A
        SBC  HL,DE
        DEC  A
        LD   (KOLODIN),A
        LD   (SMESH),HL
        LD   (LZafter),DE
        JR   LZnfnd

LZokno7 JR   NZ,LZnfnd
        LD   A,L
        CP   LX
        JP   NC,LZwokne
LZnxadr=$+1
LZnfnd  LD   HL,0
LZoldky=$+1
        LD   DE,0
        ADD  HL,HL
        LD   A,H
        RLCA 
        RLCA 
        AND  3
        SET  7,H
        SET  6,H
        EXX 
        CP   D
        SBC  A,E
        OUT  (C),A
        EXX 
        LD   SP,HL
        POP  HL
        PUSH DE
        EXX 
        OUT  (C),L
        EXX 
POISKSP=$+1
        LD   SP,0
        LD   A,(KOLODIN)
        OR   A
        RET  NZ
        LD   A,(NOTKOL)
        CP   #C
        RET  NC
        LD   HL,(TEKADR)
        LD   D,H
        LD   E,L
        LD   A,(HL)
        DEC  HL
        LD   BC,8
        CPDR 
        RET  NZ
        INC  HL
FILEbeg=$+1
        LD   BC,0
        XOR  A
        SBC  HL,BC
        RET  C
        ADD  HL,BC
        SBC  HL,DE
        INC  A
        LD   (KOLODIN),A
        LD   (SMESH),HL
        RET 

FILLPOI LD   A,(KOLODIN)
        CP   -1
        RET  NC
        LD   (FILLSP),SP
        DEC  A
        LD   LX,A
TEKADR=$+1
        LD   BC,0
FILPO1  INC  BC
        LD   H,B
        LD   L,C
        LD   A,(HL)
        RLCA 
        LD   D,A
        INC  HL
        LD   A,(HL)
        RRCA 
        XOR  D
        LD   E,A
        XOR  D
        OR   #E0
        LD   D,A
        EX   DE,HL
        ADD  HL,HL
        EXX 
        OUT  (C),H
        EXX 
        LD   SP,HL
        POP  HL
        PUSH DE
        EX   DE,HL
        ADD  HL,HL
        LD   A,H
        RLCA 
        RLCA 
        AND  3
        SET  7,H
        SET  6,H
        EXX 
        CP   D
        SBC  A,E
        OUT  (C),A
        EXX 
        LD   SP,HL
        POP  HL
        PUSH DE
        EXX 
        OUT  (C),L
        EXX 
        DEC  LX
        JR   NZ,FILPO1
FILLSP=$+1
        LD   SP,0
        RET 

NACH3   LD   A,(KOLODIN)
        AND  A
        JP   Z,NEPAK
        CALL PUTNOTT
        LD   A,(KOLODIN)
        CP   2
        JR   Z,LZPUT2
        JR   NC,LZPUTb2
        CALL PUT000
        LD   A,(SMESH)
        RRA 
        RRA 
        RRA 
        CALL PUTBIT
        RLA 
        CALL PUTBIT
        RLA 
        CALL PUTBIT
        LD   HL,(TEKADR)
        INC  HL
        RET 

LZPUT2  CALL PUT0
        CALL PUT01
        LD   A,(SMESH)
        CALL PUTBYTE
        JP   l468e

LZPUTb2 LD   A,(KOLODIN)
        CP   3
        JR   NZ,LZPUTb3
        CALL PUT01
        CALL PUT0
        JR   l45ee

LZPUTb3 CP   #F
        JR   NC,LZPUTbF
        CALL PUT0
        SUB  3
_45a5   CALL PUT1
        CALL PUT1
        SUB  3
        JR   NC,_45a5
        ADD  A,3
        RRA 
        RRA 
        CALL PUTBIT
        RLA 
        CALL PUTBIT
        JR   l45ee

LZPUTbF JR   NZ,LZPUTnF
        CALL PUT0
        LD   B,#A
        CALL PUT1               ;$-3
        DJNZ $-3
        JR   l45ee

LZPUTnF LD   A,#66
        ADD  A,A
        CALL PUTBIT
        ADD  A,A
        JR   NZ,$-4
        LD   A,(KOLODIN)
        CP   -1
        JR   Z,_45df
        CALL PUTBYTE
        JR   l45ee

LZfulln=$+1
_45df   LD   BC,0
        LD   A,B
        OR   A
        CALL NZ,PUTBYTE
        LD   A,C
        CALL PUTBYTE
SMESH=$+1
l45ee   LD   HL,0
        LD   A,H
        INC  A
        JR   NZ,_45ff
        CALL PUT1
        LD   A,L
        CALL PUTBYTE
        JP   l468e

_45ff   CALL PUT0
        LD   A,H
        CP   #FD
        JR   NC,_4611
        CP   #F9
        JR   NC,_461f
        CP   #F1
        JR   NC,_463c
        JR   l4654

_4611   CALL PUT1
        CALL PUT1
        ADD  A,1
        RRA 
        CALL PUTBIT
        JR   l468a

_461f   CALL PUT1
        CALL PUT0
        ADD  A,3
        RRA 
        RRA 
        CALL PUTBIT
        RLA 
        CALL PUTBIT

        LD   HL,(TEKADR+1)
        LD   H,#5A
        LD   (HL),36

        LD   HL,(SMESH)
        JR   l468a

_463c   CALL PUT01
        ADD  A,7
        RRA 
        RRA 
        RRA 
        JR   put3bit
                                ;
l4654   CP   #E2                ;WAS E3
        JR   C,l4675
        CALL PUT00
        ADD  A,#F
        RRA 
        RRA 
        RRA 
        RRA 
        CALL PUTBIT
        RLA 
put3bit CALL PUTBIT
        RLA 
        CALL PUTBIT
        RLA 
        CALL PUTBIT
        JR   l468a

l4675   CALL PUT000
        CALL PUT000
        CALL PUTBYTE
l468a   LD   A,L
        CALL PUTBYTE
l468e   CALL FILLPOI
LZafter=$+1
        LD   HL,0
        RET 

NOTKOL=$+1
NEPAK   LD   A,0
        OR   A
        JR   NZ,_46a1
        LD   HL,(TEKADR)
        LD   (l46b6),HL
_46a1   INC  A
        LD   (NOTKOL),A
        CP   #2A
        CALL Z,l46b4
        LD   HL,(TEKADR)
        INC  HL
        RET 

PUTNOTT LD   A,(NOTKOL)
        OR   A
        RET  Z
l46b4   LD   B,A
l46b6=$+1
        LD   HL,0
        CP   #C
        JR   C,l46f5
        LD   A,#62
        ADD  A,A
_46bf   CALL PUTBIT
        ADD  A,A
        JR   NZ,_46bf
        LD   A,B
        SUB  #C
        RRA 
        RRA 
        RRA 
        RRA 
        RRA 
        CALL PUTBIT
        RLA 
        CALL PUTBIT
        RLA 
        CALL PUTBIT
        RLA 
        CALL PUTBIT
        RLA 
        PUSH AF
        RES  0,B
_46e0   LD   A,(HL)
        CALL PUTBYTE
        INC  HL
        DJNZ _46e0
        XOR  A
        LD   (NOTKOL),A
        POP  AF
        RET  NC
        CALL PUT1
        LD   A,(HL)

PUTBYTE PUSH HL
PUTBITB=$+1
        LD   HL,0
        LD   (HL),A
        INC  HL
        LD   (PUTBITB),HL
        POP  HL
        RET 

l46f5   CALL PUT1
        LD   A,(HL)
        CALL PUTBYTE
        INC  HL
        DJNZ l46f5
        XOR  A
        LD   (NOTKOL),A
        RET 

PUT000  CALL PUT0
PUT00   CALL PUT0
PUT0    OR   A
        JR   PUTBIT
PUT01   CALL PUT0
PUT1    SCF 
PUTBIT  PUSH HL
        LD   HL,PUTBITC
        DEC  (HL)
        JR   Z,PUTBITZ
        INC  (HL)
        RL   (HL)
        POP  HL
        RET  NC
        PUSH AF
PUTBITC=$+1
        LD   A,0
BITADR=$+1
        LD   (0),A
        LD   A,1
        LD   (PUTBITC),A
        POP  AF
        RET 

PUTBITZ INC  (HL)
        RL   (HL)
        LD   HL,(PUTBITB)
        LD   (BITADR),HL
        INC  HL
        LD   (PUTBITB),HL
        POP  HL
        RET 

CLPG    OUT  (C),A
        XOR  A
        EXX 
        LD   HL,#C000
_479e   LD   (HL),A
        INC  L
        JR   NZ,$-2
        INC  H
        JR   NZ,_479e
        EXX 
        RET 
hr21    DB   "hr21
SIZE=$-PACKING
        ENT 
PAKEND
DISPLAY /T,PAKEND
;---------------------------------------------------------------
        ORG  #5B00
        LD   HL,WASPACK
        LD   DE,PACKING
        LD   BC,SIZE
        LDIR 
        LD   HL,FILELEN
        CALL PACKING
        LD   DE,#4800
PRNUM
        LD   BC,10000
        CALL PRDIG
        LD   BC,1000
        CALL PRDIG
PRNUM3  LD   BC,100
        CALL PRDIG
        LD   BC,10
        CALL PRDIG
        LD   BC,1
PRDIG
        LD   A,"0"-1
        OR   A
        INC  A
        SBC  HL,BC
        JR   NC,$-4
        ADD  HL,BC
PRTHI
        PUSH BC
        PUSH DE
        PUSH HL
        ADD  A,A
        CP   32*2
        JR   NC,$+4
        LD   A,"?"*2
        LD   L,A
        LD   H,15
        ADD  HL,HL
        ADD  HL,HL
        LD   B,8
PRTHI0  LD   A,(HL)
        RRCA 
        OR   (HL)
        LD   (DE),A
        INC  L
        INC  D
        DJNZ PRTHI0
        POP  HL
        POP  DE
        POP  BC
        INC  E
        RET 

