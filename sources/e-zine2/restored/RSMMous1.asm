;Исходник автоматически сконвертирован в синтаксис sjasmplus.
;$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$
;$                                                             $
;$                    Стрелочный интерфейс                     $
;$                                                             $
;$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$
;редактирование: 9.01.2005 v0.2
;файл исходника: RSMMous1
;разработчик:    Dr.Lion/RSM (c) 2004
;------ Основные точки входа ------
;CurInit - настройка интерфейса;
;PutCurs - поместить на экран курсор (включение);
;DelCurs - убрать курсор с экрана (выключение);
;CurWork - обработка перемещения курсора;
;PriCurs - напечатать курсор на экране;
;Atr2Adr - вернуть адрес в атрибутах по координатам;
;Down_HL - перейти на следующую строку экрана.

;------ Первый запуск и настройка интерфейса ------
CurInit JR   CurIniC
CurKeys DEFB 0
ObjMTab DEFW ZeroLab
ObjTAdr DEFW 0
CurSAdr DEFW #5800
Curs_YX DEFB 128                ;начальные координаты, если есть
Curs_YP DEFB 96                 ;мышь, то другие значения!
CurNumb DEFB 0
GBorder DEFB 0
        DEFB 254
VBorder DEFB 0
        DEFB 190
ZeroLab DEFB 0
CurIniC LD   (CuFlash),A
        LD   (CurTAdr),HL
        CALL KMJ_TST

;------ Установить курсор & сохранить подложку ------
PutCurs LD     A,(K_ONOF)
        AND    A
        RET    NZ
        HALT 
        LD     C,A
        INC    A
        LD     (K_ONOF),A
        JP     LODSAV

;------ Удалить курсор & восстановить подложку ------
DelCurs EXA 
        LD      A,(K_ONOF)
        AND     A
        JR      Z,No_Curs
        XOR     A
        LD      (K_ONOF),A
        CALL    RestMnu
PriBuff LD      C,#80
        CALL    LODSAV
No_Curs EXA 
        RET 

;------ Обработка перемещения курсора ------
CurWork LD   A,(K_ONOF)         ;курсор есть?
        OR   A
        JR   Z,OnlyCon          ;нет
        LD   IX,(ObjMTab)
        LD   HL,(Curs_YX)
        LD   DE,8
        SRL  H
        SRL  H
        SRL  H
        SRL  L
        SRL  L
        SRL  L
ChkNext LD   A,(IX+0)
        AND  A
        JR   Z,SetObjM
        LD   A,L
        SUB  (IX+3)
        JR   C,NextObj
        SUB  (IX+5)
        JR   NC,NextObj
        LD   A,H
        SUB  (IX+2)
        JR   C,NextObj
        SUB  (IX+4)
        JR   NC,NextObj
SetObjM CALL RestMnu
        CALL DrawMnu
        LD   HL,TIMER           ;Процедура мигания курсора
        DEC  (HL)
        JR   NZ,SkipChg
        LD   (HL),8
CuFlash EQU  $-1
        LD   A,(IX+0)
        AND  A
        JR   Z,Default
        LD   A,(IX+7)
        AND  #0F
        LD   (CurNumb),A
Default LD   HL,TABKUR
CurTAdr EQU  $-2
        ADD  A,A
        ADD  A,A
        LD   E,A
        LD   D,0
        ADD  HL,DE
        LD   E,(HL)             ;1 cursor
        INC  HL
        LD   D,(HL)
        INC  HL
        LD   A,(HL)             ;2 cursor
        INC  HL
        LD   H,(HL)
        LD   L,A
        LD   A,0
NOSPKU  EQU  $-1                ;номер курсора
        AND  A
        LD   A,1
        JR   Z,SetNewC
        XOR  A
        EX   DE,HL
SetNewC LD   (ADSPKU),HL
        LD   (NOSPKU),A
SkipChg CALL PriBuff
OnlyCon CALL Control
        CALL K_Mouse
        JP   RAZGON
NextObj ADD  IX,DE
        JR   ChkNext
TIMER   DEFB 4
ADSPKU  DEFW STNOR1
K_ONOF  DEFB 0

;------ Рисование курсора на экране ------
PriCurs LD   A,(K_ONOF)
        AND  A
        RET  Z
        LD   C,0
        CALL LODSAV
        RET  Z                  ;достиг низа scr.
        RET  C
        LD   IX,(ADSPKU)        ;вид курсора
        LD   HL,(CurSAdr)
        LD   BC,(Curs_YX)
        LD   B,A                ;высота курсора
LEC70   PUSH BC
        PUSH HL
        PUSH HL
        LD   A,C                ;колонка в пикс.
        LD   HL,#00FF
        LD   B,(IX+0)           ;курсор
        LD   D,(IX+1)
        LD   C,(IX+32)          ;маска
        LD   E,(IX+33)
        AND  #07                ;колонка=знаком.?
        JR   Z,LECA8
LEC98   SRL  B
        RR   D
        RR   H
        SCF 
        RR   C
        RR   E
        RR   L
        DEC  A
        JP   NZ,LEC98
LECA8   EX   (SP),HL            ;HL=scradr
        LD   A,C                ;маска
        AND  (HL)
        OR   B                  ;курсор
        LD   (HL),A
        INC  L
        LD   A,L
        AND  #1F
        JR   Z,LECC3
        LD   A,E
        AND  (HL)
        OR   D
        LD   (HL),A
        INC  L
        LD   A,L
        AND  #1F
        JR   Z,LECC3
        POP  DE
        PUSH DE
        LD   A,E
        AND  (HL)
        OR   D
        LD   (HL),A
LECC3   INC  IX
        INC  IX
        POP  DE
        POP  HL
        CALL Down_HL
        POP  BC
        DJNZ LEC70
        RET 

;------ Тест на наличие KEMPSTON MOUSE & JOYSTICK ------
KMJ_TST LD      HL,#0A00
        LD      DE,0
        LD      BC,#FADF
KMJ_LP0 IN      A,(C)
        CPL 
        OR      E
        LD      E,A
        XOR     A
        IN      A,(#1F)
        OR      D
        LD      D,A
        DEC     HL
        LD      A,H
        OR      L
        JR      NZ,KMJ_LP0
        LD      A,E
        OR      A
        LD      A,201
        JR      NZ,KMJ_LP1
        LD      B,#FB
        IN      L,(C)
        LD      B,#FF
        IN      H,(C)
        LD      (MK_B),HL
        LD      A,195
KMJ_LP1 LD      (K_Mouse),A
        LD      A,D
        AND     #1F
        LD      A,195
        JR      Z,KMJ_LP2
        LD      A,201
KMJ_LP2 LD      (K_Joyst),A
        RET 
K_Joyst JP      R_Joyst
K_Mouse JP      R_Mouse

;------ Опрос мышки ------
LL6C53  AND     3               ;Настройка на тип
        JR      Z,KMK3          ;кнопки FIRE: ле-
        RRA                     ;вая/правая кноп.
        JR      C,LL6C64
        LD      A,#EB           ;set 5,e
        LD      (KMK1-1),A
        LD      A,#E3           ;set 4,e
        LD      (KMK2-1),A
LL6C64  LD      HL,0
        LD      (LL6C87),HL
R_Mouse LD      BC,#FADF
        IN      A,(C)           ;кнопки
        RET     Z               ;not control
        LD      E,0
        CPL 
LL6C87  JR      LL6C53
        RRA 
        JR      NC,KMK1
        SET     4,E             ;fire
KMK1    RRA 
        JR      NC,KMK2
        SET     5,E             ;undo
KMK2    RRA 
        JR      NC,KMK3
        SET     6,E             ;центр
KMK3    PUSH    DE
        LD      HL,(Curs_YX)
        LD      DE,0
MK_A    EQU     $-1
MK_B    EQU     $-2
        LD      B,#FB
        IN      A,(C)           ;канал Б
        LD      (MK_B),A
        SUB     E
        JR      Z,LL6CC1
        JP      P,LL6CB3
        ADD     A,L
        JR      C,LL6CB0
        XOR     A
LL6CB0  LD      L,A
        JR      LL6CC1
LL6CB3  ADD     A,L
        JR      C,LL6CBE
        CP      #FE
        JR      C,LL6CC0
LL6CBE  LD      A,#FE
LL6CC0  LD      L,A
LL6CC1  LD      B,#FF
        IN      A,(C)           ;канал А
        LD      (MK_A),A
        SUB     D
        JR      Z,LL6CE9
        NEG 
        JP      P,LL6CDB
        ADD     A,H
        JR      C,LL6CD8
        XOR     A
LL6CD8  LD      H,A
        JR      LL6CE9
LL6CDB  ADD     A,H
        JR      C,LL6CE6
        CP      #BE
        JR      C,LL6CE8
LL6CE6  LD      A,#BE
LL6CE8  LD      H,A
LL6CE9  LD      (Curs_YX),HL
        POP     DE
        LD      A,(CurKeys)
        OR      E
        LD      DE,#FFFF
Last_XY EQU     $-2
        EX      DE,HL
        SBC     HL,DE
        JR      Z,No_Move
        LD      (Last_XY),DE
        OR      #80
No_Move LD      (CurKeys),A
        RET 

;------ Опрос управляющих клавиш ------
Control XOR     A
        LD      BC,#FEFE
        IN      B,(C)           ;клавиша "CS"
        BIT     0,B
        JR      Z,CrashCS
        CALL    KEYB
        LD      H,A
        CALL    K_Joyst
        LD      D,A
        CALL    SINL
        LD      E,A
        CALL    SINR
        OR      E
        OR      D
        OR      H
CrashCS LD      (CurKeys),A
        RET 

;------ Опрос keyboard ------
KEYB    LD      A,#7F           ;
        IN      A,(#FE)         ;space
        RRCA 
        RL      C
        LD      A,#FB
        IN      A,(#FE)         ;Q
        RRCA 
        RL      C
        LD      A,#FD
        IN      A,(#FE)         ;A
        RRCA 
        RL      C
        LD      A,#DF
        IN      A,(#FE)         ;O
KEYB1   RRCA 
        RRCA 
        RL      C
        RLCA 
        RLCA 
KEYB2   RL      C               ;P
        LD      A,C
        CPL 
        AND     #1F
        RET 

;------ Опрос кемпстон джойстика ------
R_Joyst XOR     A
        IN      A,(#1F)
        AND     #1F
        RET 

;------ Опрос sinclair left ------
SINL    LD      A,#F7
        IN      A,(#FE)
        RRCA 
        PUSH    AF
        RRCA 
        LD      C,A
        POP     AF
        RL      C
        RRCA 
        JR      KEYB2

;------ Опрос sinclair right ------
SINR    LD      A,#EF
        IN      A,(#FE)
        LD      B,3
RKJ_LP0 RRCA 
        RL      C
        DJNZ    RKJ_LP0
        JR      KEYB1

;------ Разгон курсора
RAZGON  LD      A,(CurKeys)
        PUSH    AF
        CALL    LL6D34
        POP     AF
        LD      C,A
        RRCA 
        AND     #05
        XOR     C
        LD      B,A
        RRCA 
        LD      HL,GBorder         ;горизонт.граница
        LD      DE,Curs_YX
        PUSH    BC
        CALL    C,LL6D53
        POP     BC
        RRC     C
        RRC     C
        LD      A,B
        RRCA 
        RRCA 
        RRCA 
        INC     DE
        RET     NC
        LD      HL,VBorder         ;вертикальная
LL6D53  LD      A,C
        RRCA 
        LD      A,(LL6E34)
        LD      C,A
        LD      A,(DE)
        JR      C,LL6D64
        SUB     C
        JR      C,LL6D6B
        LD      (DE),A
        CP      (HL)
        JR      C,LL6D6B
        RET 
LL6D64  ADD     A,C
        INC     HL
        JR      C,LL6D6B
        LD      (DE),A
        CP      (HL)
        RET     C
LL6D6B  LD      A,(HL)
        LD      (DE),A
        RET 
LL6D34  LD      BC,(LL6E35)
        LD      (LL6E35),A
        CP      C
        JR      NZ,LL6CFF
        AND     #0F
        JR      Z,LL6CFF
        LD      HL,LL6E32
        DEC     (HL)
        RET     NZ
        LD      A,(LL6E2F)
        LD      (HL),A
        INC     HL
        LD      A,(HL)
        DEC     A
        RET     Z
        LD      (HL),A
        INC     HL
        INC     (HL)
        RET 
LL6CFF  LD      HL,LL6E2F
        LD      DE,LL6E32
        LD      BC,3
        LDIR 
        RET 

LL6E2F  DEFB    #03     ;разгон курсора
        DEFB    #0A
        DEFB    #01
LL6E32  DEFW    0       ;рабочая копия
LL6E34  DEFB    0       ;разгона
LL6E35  DEFB    0       ;копия CurKeys

;------ Сохран./восстан. экрана под курс. ------
;IN:    C=0 в буфер; C=#80 из буфера
LODSAV  LD   HL,(Curs_YX)
        LD   A,#C0
        SUB  H
        RET  Z                  ;достиг низа scr
        RET C
        CP   16
        JR   C,FullHig
        LD   A,16
FullHig LD   B,A                ;высота фрагмента
        PUSH AF
        LD   A,L                ;колонка
        RRCA 
        RRCA 
        RRCA 
        AND  #1F
        LD   L,A
        LD   A,H                ;строка
        RLCA 
        RLCA 
        AND  %11100000
        OR   L
        LD   L,A
        LD   A,H
        AND  %11000111
        LD   H,A
        RRCA 
        RRCA 
        RRCA 
        OR   H
        AND  %00011111
        OR   #40
        LD   H,A
        LD   (CurSAdr),HL
        LD   DE,BUFKUR          ;буфер курсора
        BIT  7,C
        JR   Z,Scr2Buf
Buf2Scr PUSH BC
        PUSH HL
        EX   DE,HL
        LD   A,(HL)
        INC  HL
        LD   B,(HL)
        INC  HL
        LD   C,(HL)
        INC  HL
        EX   DE,HL
        LD   (HL),A
        INC  L
        LD   A,L
        AND  #1F
        JR   Z,Scr_End
        LD   (HL),B
        INC  L
        LD   A,L
        AND  #1F
        JR   Z,Scr_End
        LD   (HL),C
Scr_End POP  HL
        CALL Down_HL
        POP  BC
        DJNZ Buf2Scr
        JR   LDSVExt
Scr2Buf PUSH BC
        PUSH HL
        LDI 
        LDI 
        LDI 
        POP  HL
        CALL Down_HL
        POP  BC
        DJNZ Scr2Buf
LDSVExt POP  AF
        AND  A
        RET 

;------ Восстановление атрибутов под менюшкой ------
RestMnu LD   A,0
ObjLigh EQU  $-1
        AND  A
        RET  Z
        PUSH IX
        LD   IX,(ObjTAdr)
        LD   E,(IX+2)
        LD   D,(IX+3)
        CALL Atr2Adr
        LD   DE,ATRBuff
        LD   C,32
        LD   B,(IX+4)
Rest_L1 PUSH BC
        LD   B,(IX+5)
        PUSH HL
Rest_L0 LD   A,(DE)
        LD   (HL),A
        INC  DE
        INC  HL
        DJNZ Rest_L0
        POP  HL
        ADD  HL,BC
        POP  BC
        DJNZ Rest_L1
        XOR  A
        LD   (ObjLigh),A
        POP  IX
        RET 

;------ Сохранение подложки и рисование меню ------
DrawMnu LD   (ObjTAdr),IX
        XOR  A
        CP   (IX+0)
        JR   Z,Draw_C0
        BIT  7,(IX+7)
        JR   NZ,Draw_C0
        LD   E,(IX+2)
        LD   D,(IX+3)
        CALL Atr2Adr
        LD   DE,ATRBuff
        LD   C,(IX+6)
        LD   B,(IX+4)
Draw_L1 PUSH BC
        LD   B,(IX+5)
        PUSH HL
Draw_L0 LD   A,(HL)
        LD   (DE),A
        LD   (HL),C
        INC  HL
        INC  DE
        DJNZ Draw_L0
        POP  HL
        LD   C,32
        ADD  HL,BC
        POP  BC
        DJNZ Draw_L1
        CPL 
Draw_C0 LD   (ObjLigh),A
        RET 

;------ Вычисление по координатам адреса в атрибутах ------
Atr2Adr PUSH DE
        LD   L,E
        LD   H,0
        LD   E,D
        LD   D,#58
        DUP  5
        ADD  HL,HL
        EDUP 
        ADD  HL,DE
        POP  DE
        RET 

;------ Переход на следующую линию экрана ------
Down_HL INC     H
        LD      A,H
        AND     7
        RET     NZ
        LD      A,L
        ADD     A,32
        LD      L,A
        RET     C
        LD      A,H
        SUB     8
        LD      H,A
        RET 

;------ Начальная табличка и буфера ------
TABKUR  DEFW STNOR1,STNOR2
BUFKUR  EQU  #5F5F-48 ;DEFS 48
ATRBuff EQU  #5F5F+3  ;DEFS 256

;------ начертабия курсора ------
STNOR1  ;нормальная

 DB %00000000,%00000000
 DB %01000000,%00000000
 DB %01100000,%00000000
 DB %01010000,%00000000
 DB %01001000,%00000000
 DB %01000100,%00000000
 DB %01000110,%00000000
 DB %01011000,%00000000
 DB %01100000,%00000000
 DB %00000000,%00000000
 DB %00000000,%00000000
 DB %00000000,%00000000
 DB %00000000,%00000000
 DB %00000000,%00000000
 DB %00000000,%00000000
 DB %00000000,%00000000

 DB %00011111,%11111111
 DB %00001111,%11111111
 DB %00000111,%11111111
 DB %00000011,%11111111
 DB %00000001,%11111111
 DB %00000000,%11111111
 DB %00000000,%11111111
 DB %00000000,%11111111
 DB %00000011,%11111111
 DB %00001111,%11111111
 DB %11111111,%11111111
 DB %11111111,%11111111
 DB %11111111,%11111111
 DB %11111111,%11111111
 DB %11111111,%11111111
 DB %11111111,%11111111

STNOR2
 DB %00000000,%00000000
 DB %01000000,%00000000
 DB %01100000,%00000000
 DB %01110000,%00000000
 DB %01111000,%00000000
 DB %01111100,%00000000
 DB %01111110,%00000000
 DB %01111000,%00000000
 DB %01100000,%00000000
 DB %00000000,%00000000
 DB %00000000,%00000000
 DB %00000000,%00000000
 DB %00000000,%00000000
 DB %00000000,%00000000
 DB %00000000,%00000000
 DB %00000000,%00000000

 DB %00011111,%11111111
 DB %00001111,%11111111
 DB %00000111,%11111111
 DB %00000011,%11111111
 DB %00000001,%11111111
 DB %00000000,%11111111
 DB %00000000,%11111111
 DB %00000000,%11111111
 DB %00000011,%11111111
 DB %00001111,%11111111
 DB %11111111,%11111111
 DB %11111111,%11111111
 DB %11111111,%11111111
 DB %11111111,%11111111
 DB %11111111,%11111111
 DB %11111111,%11111111



