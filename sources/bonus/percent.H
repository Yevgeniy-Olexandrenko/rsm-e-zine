;=======
;для правильного показа процентовки:
;(если пакуем один блок, то здесь нули)
BLOCKP  DW 0;исх.длина уже упаков.блока
BLOCKNP DW 0;длина непакованного блока
BLOCKPP DW 0;упак.длина уже упак.блока
;-------
;ИНИЦИАЛИЗАЦИЯ ПРОЦЕНТОВКИ
PERCINI
        LD HL,(BLOCKP)
        LD DE,(BLOCKNP)
        ADD HL,DE
        LD DE,(FLENGTH)
        ADD HL,DE;ДЛИНА ФАЙЛА
;-ОДИН ПРОЦЕНТ ОТ ДЛИНЫ
        XOR A
        LD BC,-100
        LD D,A,E,A
        ADD HL,BC
        DEC DE
        JR C,$-1-1
        INC DE
        LD (PERC1A),DE

        LD HL,(FROM)
        LD DE,(BLOCKP)
;;      AND A
        SBC HL,DE
        LD (PERC1B),HL
        LD HL,(TO)
        LD DE,(BLOCKPP)
        AND A
        SBC HL,DE
        LD (PERC1C),HL
        RET 
;-------
PERCENT
        LD (SKIP),A

        PUSH DE
        CALL PERC1
        CALL PERC5
        CALL PERC3
        POP DE
        RET 

PERC1   ;НА ВЫХОДЕ:C - % OUTPUT
;                  A - % INPUT FILES.
        LD HL,(PUTBITB)
        LD DE,0
PERC1C  EQU $-2;
        CALL PERC2
        LD C,A
        LD HL,(TEKADR)
        LD DE,0
PERC1B  EQU $-2;"ПСЕВДО НАЧАЛО ФАЙЛА"

PERC2   XOR A
        SBC HL,DE
        LD DE,0
PERC1A  EQU $-2
        ADD HL,DE
        INC A
        JP C,$-1-1
        CP 101
        RET C
        LD A,100
        RET 

PERC5   PUSH AF,BC
        LD HL,#5AE3
        LD B,25
        SRL C
        SRL C
        SRL A
        SRL A
PERC5A1
        LD (HL),7*8
        INC A
        DEC A
        JR Z,$+2+1+2
        DEC A
        LD (HL),5*8
        INC C
        DEC C
        JR Z,$+2+1+2
        DEC C
        LD (HL),1*8
        INC L
        DJNZ PERC5A1
        POP BC,AF
        RET 

PERC3   PUSH BC
        LD DE,#50D7
        CALL PERC4
        POP BC
        LD A,C
        LD DE,#50C1
;;      CALL PERC4
;;      RET

PERC4
PDEC_B  LD HL,DECTB_B
        LD BC,3*256+"0"-1+128
LP_PDB1
        INC C
        SUB (HL)
        JR NC,$-1-1
        ADD A,(HL)
        PUSH AF
        LD A,C

        LD C,"0"-1
        CP "0"+128
        JR NZ,L1

        DEC B
        JR Z,$+2+2+2
        LD A," "
        LD C,"0"-1+128
        INC B
L1
        CALL PRINTA
        POP AF
        INC HL
        DJNZ LP_PDB1
        LD A,"%"

PRINTA  PUSH HL,BC
        ADD A,A
        LD L,A
        LD H,#0F
        ADD HL,HL
        ADD HL,HL
        LD C,D
        INC E
        LD B,8
PRINTA1 LD A,(HL)
        SRL A
        OR (HL)
        LD (DE),A
        INC L,D
        DJNZ PRINTA1
        LD D,C
        POP BC,HL
        RET 
DECTB_B DB 100,10,1

