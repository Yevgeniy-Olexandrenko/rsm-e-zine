;Исходник автоматически сконвертирован в синтаксис sjasmplus.
;------ Скрин сейвер "IN MATRIX" для журнала 3Bit ------
ScrSave LD   A,X_Page
        CALL Open_PG
        LD   HL,#4000
        LD   DE,#C000
        CALL SS_Ldir
        CALL SSavCLS
        LD   A,A_Page
        CALL Open_PG
        CALL MatInit            ;Инициализация эффекта
Matrix  CALL MEngine            ;Главный цикл эффекта
        HALT 
        HALT 
        CALL Any_Act
        JR   Z,Matrix
        CALL SysPage
        LD   BC,#0B0B           ;Выход из скринсейвера
        CALL Get_SAd
        LD   HL,SSprite
        LD   BC,#0A02
        SCF 
        CALL PrinSPR
        LD   B,75
SS_Wait HALT 
        DJNZ SS_Wait
        CALL AddLoad
        CALL PlayMus
        CALL SSavCLS
        LD   A,X_Page
        CALL Open_PG
        LD   HL,#C000
        LD   DE,#4000
SS_Ldir LD   BC,6912
        LDIR 
        RET 
SSavCLS LD   DE,#4000           ;Эффект очистки экрана
        LD   A,192
        JP   ScrnCLS

;------ Инициаллизация эффекта ------
SSBase  EQU  #DA
MatInit LD   HL,SSBase*256      ;очистка всей памяти доконца
        LD   D,H
        LD   E,1
        LD   BC,#2600
        LD   (HL),L
        LDIR 
        LD   DE,256*(SSBase+1)+1;формирование нового шрифта
        LD   HL,#3D00+1
        PUSH DE
l8975   LD   A,(HL)
        SLA  A
        OR   (HL)
        LD   (DE),A
        INC  HL
        INC  DE
        BIT  6,H
        JR   Z,l8975
        POP  HL                 ;формирование спецтаблицы адре-
        LD   C,8                ;сов каждого символа в шрифте
        LD   DE,256*(SSBase+4)+32
l8986   EX   DE,HL
        LD   (HL),E
        INC  H
        LD   (HL),D
        DEC  H
        EX   DE,HL
        ADD  HL,BC
        INC  E
        JR   NZ,l8986
        LD   C,L                ;дополнительная настройка буфе-
        LD   L,B                ;ров
l8992   LD   DE,l8b24
l8995   LD   H,SSBase+6
l8997   LD   A,(DE)
        BIT  0,H
        JR   Z,l899f
        XOR  #10
        INC  DE
l899f   CP   L
        JR   NC,l89a9
        PUSH HL
        SET  6,L
        LD   A,C
        OR   (HL)
        LD   (HL),A
        POP  HL
l89a9   INC  H
        BIT  3,H
        JR   Z,l8997
        RLC  C
        JR   NC,l8995
        INC  L
        BIT  5,L
        JR   Z,l8992
        LD   H,SSBase+6         ;начальное заполнение буферов
l89b9   LD   L,#00
        LD   A,#20
        CALL l89e3
        CALL l89df
        INC  H
        LD   A,H
;2026 edition: low - Alasm молча усекал #100 до #00
        CP   low (SSBase+38)
        JR   NZ,l89b9
        LD   H,SSBase           ;заполнение цветовыми составляю-
        LD   A,#04              ;щими
        CALL l89e5
        LD   L,#5A
        LD   A,#44
        CALL l89db
        INC  A
        CALL l89db
l89db   LD   B,#02
        JR   l89e5
l89df   LD   L,#80
        LD   A,#5F
l89e3   LD   B,24
l89e5   LD   (HL),A
        INC  L
        DJNZ l89e5
        INC  A
        RET 
l8b24   DEFB #1E,#1B,#1E,#1A
        DEFB #07,#03,#06,#03
        DEFB #19,#1D,#18,#1C
        DEFB #01,#05,#00,#04
        DEFB #1D,#19,#1E,#1A
        DEFB #05,#01,#06,#02
        DEFB #17,#1B,#18,#1C
        DEFB #00,#03,#01,#04

;------ Процедуры движка эффекта матрицы ------
MScroll LD   (l8a3b),DE
        LD   BC,0
l89fc   EQU  $-2
l89fe   LD   A,R
        ADD  A,C
        RRCA 
        LD   C,A
        SBC  A,B
        RRCA 
        LD   B,A
        JR   C,l8a3f
        PUSH HL
        LD   D,H
        LD   E,L
        DEC  E
        DUP  23
        LDI 
        EDUP 
        CALL #0000
l8a3b   EQU  $-2
        LD   (DE),A
        POP  HL
l8a3f   INC  H
        LD   A,H
;2026 edition: low - Alasm молча усекал #100 до #00
        CP   low (SSBase+38)
        JR   NZ,l89fe
        LD   (l89fc),BC
        RET 
l8a4a   AND  #7F
        CP   #21
        RET  NC
        ADD  A,#40
        RET 
l8a55   AND  #01
        INC  A
        LD   C,A
        LD   A,(DE)
        SUB  C
        CP   #40
        RET  NC
l8a5e   LD   A,#20
        RET 

MEngine LD   HL,256*(SSBase+6)+#01
        LD   DE,l8a4a
        CALL MScroll
        LD   HL,256*(SSBase+6)+#81 ;#A080+1
        LD   DE,l8a55
        CALL MScroll
        CALL MBuild
        LD   L,#97
        LD   BC,#5800
        LD   D,SSBase   ;#9A
l8a8a   LD   H,SSBase+6 ;#A0
l8a8c   LD   E,(HL)
        LD   A,(DE)
l8a96   LD   (BC),A
        INC  C
        INC  H
        LD   A,H
;2026 edition: low - Alasm молча усекал #100 до #00
        CP   low (SSBase+38) ;#C0
        JR   NZ,l8a8c
        LD   A,C
        OR   A
        JR   NZ,l8aa7
        INC  B
l8aa7   DEC  L
        JP   M,l8a8a
        RET 

MBuild  LD   A,(l8a5e)
        XOR  #F8
l8ab0   EQU  $-1
        LD   (l8a5e),A
        LD   L,23
        LD   A,(l8ae1)
        XOR  #1C
        LD   (l8ae1),A
        RRCA 
        RRCA 
        AND  #01
        ADD  A,SSBase+8 ;#A2
        LD   (l8aea),A
        AND  #01
        ADD  A,#41
        LD   B,A
        LD   C,0
l8ad2   LD   H,SSBase+6 ;#A0
l8ad4   PUSH HL
        LD   L,(HL)
        LD   H,SSBase+4 ;#9E
        LD   E,(HL)
l8ae1   NOP 
        INC  H
        LD   D,(HL)
        POP  HL
        PUSH HL
        SET  7,L
        LD   L,(HL)
        LD   H,SSBase+6 ;#A0
l8aea   EQU  $-1
        LD   A,(DE)
        AND  (HL)
        LD   (BC),A
        INC  B
        INC  B
        INC  E
        INC  E
        INC  H
        INC  H
        LD   A,(DE)
        AND  (HL)
        LD   (BC),A
        INC  B
        INC  B
        INC  E
        INC  E
        INC  H
        INC  H
        LD   A,(DE)
        AND  (HL)
        LD   (BC),A
        POP  HL
        LD   A,-4
        INC  C
        JR   NZ,l8b0b
        NEG 
l8b0b   ADD  A,B
        LD   B,A
l8b0d   INC  H
        LD   A,H
;2026 edition: low - Alasm молча усекал #100 до #00
        CP   low (SSBase+38) ;#C0
        JR   NZ,l8ad4
        DEC  L
        JP   P,l8ad2
        RET 


