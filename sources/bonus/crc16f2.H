;$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$
;$                                                             $
;$    VERY FAST CRC16 WITH TABLE #200 ReMix by Dr.Lion/RSM     $
;$                                                             $
;$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$
;Редактирован: 2.08.2004
;------ Инсталляция процедуры вычисления CRC ------
CRCINIT LD   HL,CRCTBL
        LD   C,#10
CRCINI0 LD   D,L
        LD   E,0
        LD   B,8
        EX   DE,HL
CRCINI1 ADD  HL,HL
        JR   NC,CRCINI2
        LD   A,C
        XOR  H
        LD   H,A
        LD   A,#21
        XOR  L
        LD   L,A
CRCINI2 DJNZ CRCINI1
        EX   DE,HL
        LD   (HL),D
        INC  H
        LD   (HL),E
        DEC  H
        DEC  L
        JR   NZ,CRCINI0
        RET 
;------ Процедура вычисления CRC блока ------
;IN:    HL-адрес блока данных;
;       BC-длина блока данных;
;OUT:   DE-CRC блока.
CRCCALC LD   DE,0
CRCUPD  LD   A,C
        LD   C,B
        LD   B,A
        OR   A
        JR   Z,$+3
        INC  C
        LD   A,D
        XOR  (HL)
        EXX 
        LD   H,'CRCTBL+1
        LD   B,'CRCTBL
        LD   C,A
        LD   A,(BC)
        EXX 
        XOR  E
        EXX 
        JR   CRCTO
CRCLOOP XOR  (HL)
        EXX 
        LD   C,A
        LD   A,(BC)
        XOR  (HL)
CRCTO   LD   L,C
        EXX 
        INC  HL
        DJNZ CRCLOOP
        DEC  C
        JR   NZ,CRCLOOP
        EXX 
        LD   E,(HL)
        LD   D,A
        RET 
        DEFS ('$+1)*256-$
CRCTBL  DEFS #200


