;$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$
;$                                                             $
;$         SLOW CRC CALCULATION ReMix by Dr.Lion/RSM           $
;$                                                             $
;$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$
;Редактирован: 2.08.2004
;------ Инсталляция процедуры вычисления CRC ------
CRCINIT RET 
;------ Процедура вычисления CRC блока ------
;IN:    HL-адрес блока данных;
;       BC-длина блока данных;
;OUT:   DE-CRC блока.
CRCCALC LD   DE,0
CRCUPD  EX   DE,HL
        INC  C
        DEC  C
        JR   Z,$+3
        INC  B
        PUSH BC
        POP  IX
        LD   C,#10
CRC16C  LD   A,(DE)
        XOR  H
        LD   H,A
        LD   B,8
CRC16A  ADD  HL,HL
        JR   NC,CRC16B
        LD   A,L
        XOR  #21
        LD   L,A
        LD   A,H
        XOR  C
        LD   H,A
CRC16B  DJNZ CRC16A
        INC  DE
        DEC  LX
        JR   NZ,CRC16C
        DEC  HX
        JR   NZ,CRC16C
        EX   DE,HL
        RET 


