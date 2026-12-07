;Исходник автоматически сконвертирован в синтаксис sjasmplus.
;$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$
;$                                                             $
;$       Просмотрщик текстов 32+16KB формата TEXT MAKER        $
;$                                                             $
;$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$
;редактирование:31.01.2005 21:47 v0.3
;файл исходника:RSMView3
;разработчик:   Dr.Lion/RSM (c) 2005
;------ Распределение памяти при работе листалки: ------
;Page:  Adress: Lenght: Comment:
;#10 B  #C000   12288   Страница дополнительных данных и буферов
;       #F000   4096    Шрифт двойной высоты (4096 байт)
;#11 S  #C000   16384   Буфер спрайтов текста
;#12 T  #8000   16384   Основной буфер под текст (1-я половина)
;#13 T  #C000   16384   Основной буфер под текст (2-я половина)
;#14 A  #C000   16384   Дополнительный буфер под текст
;#15    #4000   6912    Рабочая экранная область
;       #6000   8192    Область кода листалки
;#16 M  #C000   16384   Область плеера с мелодией
;#17 X  #C000   6912    Дополнительная экранная область
;       #DB00   3328    Таблица адресов строк (более 1500 стр.)
;       #E800   6144    Три шрифта по 2048 байт

B_Page  EQU  #10        ;Дополнительная область общего назнач.
T_Page  EQU  #13        ;2-я половина буфера под текст (#C000)
A_Page  EQU  #14        ;Дополнительный буфер под текст
S_Page  EQU  #11        ;Буфер спрайтов текста
X_Page  EQU  #17        ;Системные данные листалки
M_Page  EQU  #16        ;Плеер с мелодией

TextAdr EQU  #9000,T_Page       ;Основной буфер текста
AddText EQU  #C000,A_Page       ;Дополнительный буфер текста
Sprites EQU  #C000,S_Page       ;Буфер спрайтов текста

Lines_B EQU  #DB00              ;Адрес таблицы адресов строк
LnBuf_L EQU  1664               ;Максимальное число строк текста
X_Base  EQU  #E800
FONT42  EQU  X_Base             ;Набор шрифтов листалки
FONT32  EQU  X_Base+2048
FONT64  EQU  X_Base+4096
FONTdb  EQU  #F000              ;Шрифт двойной высоты

Page_YP EQU  2                  ;Y позиция окна листалки
PG_Size EQU  21                 ;Размер окна по Y

;------ Основные точки входа в листалку ------
;Vinstal - инсталляция (настройка на новый текст)
;Line_DW - скролл текста на строку вниз
;Line_UP - скролл текста на строку вверх
;Page_DW - скролл текста на страницу вниз
;Page_UP - скролл текста на страницу вверх
;FillMem - заполнение памяти заданным байтом
;PDouble - печать строки буквами двойной высоты
;Open_PG - открыть страницу памяти если она не открыта
;Refr_PG - открыть страницу памяти без всяких условий
;SChange - сменить текущий экран на противоположный
;Get_SAd - получить по координатам адрес в экране
;ScrATTR - ардес экрана переводится в адрес ATTR
;Down_DE - вычислить адрес следующей линии экрана
;FreezeS - "замораживание" экрана для перестройки

;------ Инициализация листалки ------
;IN:    HL-адрес текста бегущей строки, DE-адрес атрибутов 2-х
;       верхних строк экрана
VInstal PUSH HL
        PUSH DE
        LD   HL,SB_Spri
        LD   DE,#50E0
        LD   BC,32
        CALL Spr2Scr
        CALL MK_Ln_A
        CALL Init_SB
        POP  DE
        POP  HL

;------ Обновление параметров при смене режима ------
;IN:    аналогично VInstal
VSetMod EX   DE,HL
        PUSH DE
        LD   DE,#5800
        LD   BC,2*32
        LDIR 
        POP  HL
        JP   InitMov

;------ Подключение новой страницы памяти ------
;IN:    A-номер страницы памяти 128К
Open_PG CP   #00            ;выход если уже подключена
Pres_PG EQU  $-1
        RET  Z
Refr_PG LD   (Pres_PG),A
        OR   #00
Activ_S EQU  $-1
        PUSH BC
        LD   BC,#7FFD
        OUT  (C),A
        POP  BC
        RET 

;------ Смена активного экрана ------
SChange LD   A,(Activ_S)
        XOR  #08
        LD   (Activ_S),A
        LD   A,(Pres_PG)
        JR   Refr_PG

;------ Вычисление по координатам адреса в экране ------
;IN:    B-X координата, C-Y координата
;OUT:   DE-адрес в экране
Get_SAd LD   A,C
        AND  #07
        RRCA 
        RRCA 
        RRCA 
        OR   B
        LD   E,A
        LD   A,C
        AND  #18
        OR   #40
        LD   D,A
        RET 

;------ Преобразование адреса SCREEN в адрес ATTR ------
;IN/OUT:DE-адрес в экране (BITMAP)/в атрибутах (ATTR)
ScrATTR LD   A,D
        RRCA 
        RRCA 
        RRCA 
        AND  #03
        OR   #58
        LD   D,A
        RET 

;------ Вычисление адреса следующей линии экрана ------
;IN/OUT:DE-старый/новый адрес в BITMAP
Down_DE INC  D
        LD   A,D
        AND  7
        RET  NZ
        LD   A,E
        ADD  A,32
        LD   E,A
        RET  C
        LD   A,D
        SUB  8
        LD   D,A
        RET 

;------ Заполнение памяти заданным байтом ------
;IN:    HL-адрес, BC-длина блока, A-байт заполнитель
FillMem LD   D,H
        LD   E,L
        INC  DE
        DEC  BC
        LD   (HL),A
        LDIR 
        RET 

;------ Печать текста двойной высоты ------
;IN:    DE-адрес печати в экране, HL-строка текста
;OUT:   C-кол-во напечатаных символов
PDouble LD   A,B_Page
        CALL Open_PG
        LD   C,0
Titt_L2 XOR  A
        CP   (HL)
        RET  Z
Titt_C0 PUSH HL
        PUSH DE
        LD   L,(HL)
        LD   H,A
        LD   A,high FONTdb
        ADD  HL,HL
        ADD  HL,HL
        ADD  HL,HL
        ADD  HL,HL
        ADD  A,H
        LD   H,A
        LD   B,8
Titt_L0 LD   A,(HL)
        INC  HL
        LD   (DE),A
        INC  D
        DJNZ Titt_L0
        DEC  D
        CALL Down_DE
        LD   B,8
Titt_L1 LD   A,(HL)
        INC  HL
        LD   (DE),A
        INC  D
        DJNZ Titt_L1
        POP  DE
        INC  E
        POP  HL
        INC  HL
        INC  C
        JR   Titt_L2

;------ Определение адресов строк (текст до 32K+16K) ------
MK_Ln_A LD   DE,TextAdr         ;Адрес основного текста
        LD   HL,Lines_B         ;Адрес буфера указателей
        LD   BC,LnBuf_L         ;Длина буфера указателей
        LD   A,X_Page
        CALL Open_PG
        LD   (HL),0
        INC  HL
        LD   (HL),0
        INC  HL
        LD   (H_Point),HL       ;Первая строка текста
        LD   A,#3E              ;LD A,n
        LD   (AdrMark),A        ;Работа с основным текстом
        CALL Set_Ad1
        DEC  BC                 ;Учитывание верхнего и нижнего
        DEC  BC                 ;маркеров конца текста
        LD   A,T_Page           ;Основной текст
SetT_PG LD   (Text_PS),A
MK_LA_L LD   A,0                ;Возможно T_Page или A_Page
Text_PS EQU  $-1
        CALL Open_PG
MK_LA_0 LD   A,(DE)             ;Код из строки текста
        INC  DE
        AND  A
        JP   Z,Set_End
        CP   #10
        JP   NZ,NoColor
MK_LA_1 INC  DE                 ;Пропустить код атрибута
        JR   MK_LA_0
NoColor CP   #18
        JP   NZ,NoSprit
        INC  DE
        INC  DE                 ;Пропустить код спрайта
        JR   MK_LA_0
NoSprit CP   #03
        JP   NZ,NoAdTxt
        LD   A,#CB              ;Переключение на обработку
        LD   (AdrMark),A        ;дополнительного текста
        LD   DE,AddText
        DEC  HL                 ;Модификация последнего
        DEC  HL                 ;указателя
        INC  BC
        CALL Set_Ad0
        LD   A,A_Page           ;Дополнительный текст
        JR   SetT_PG
NoAdTxt CP   #0D
        CALL Z,Set_Ad0
        LD   A,B
        OR   C
        JP   NZ,MK_LA_L
Set_End LD   A,X_Page           ;Установка маркера конца текста
        CALL Open_PG
        DEC HL
        LD   (HL),0
        DEC  HL
        LD   (HL),0
        RET 
Set_Ad0 LD   A,X_Page           ;Установка адреса в указателе
        CALL Open_PG
Set_Ad1 LD   (HL),E
        INC  HL
        LD   (HL),D
AdrMark RES  7,(HL)             ;Пометка адреса как адреса
        INC  HL                 ;строки дополнительного текста
        DEC  BC
        RET 

;------ Скролл на строку вниз ------
Down_YP EQU  Page_YP+PG_Size-1
Line_DW LD   A,X_Page
        CALL Open_PG
        LD   DE,(H_Point)
        INC  DE
        INC  DE
        LD   HL,PG_Size*2-1
        ADD  HL,DE
        XOR  A
        CP   (HL)
        RET  Z
        LD   (H_Point),DE
        DEC  HL
        PUSH HL
        CALL ScrollU
        LD   C,Down_YP
Line_PR POP  HL
        LD   E,(HL)
        INC  HL
        LD   D,(HL)
        CALL PR_Line
PR_SBar LD   HL,(H_Point)
        JP   PrintSB

;------ Скролл на строку вверх ------
Line_UP LD   A,X_Page
        CALL Open_PG
        LD   HL,(H_Point)
        DEC  HL
        XOR  A
        CP   (HL)
        RET  Z
        DEC  HL
        LD   (H_Point),HL
        PUSH HL
        CALL ScrollD
        LD   C,Page_YP
        JR   Line_PR

;------ Скролл на страницу вниз ------
Page_DW LD   A,(PG_Flag)
        AND  A
        JR   NZ,OLDP_DW
        LD   B,20
PgDW_L0 PUSH BC
        CALL Line_DW
        POP  BC
        DJNZ PgDW_L0
        RET 
OLDP_DW LD   A,X_Page
        CALL Open_PG
        LD   IX,(H_Point)
        LD   DE,PG_Size*2
        ADD  IX,DE
        LD   (H_Point),IX
        XOR  A
        LD   B,PG_Size
PgDW_L1 CP   (IX+1)
        JR   Z,Go_Back
        INC  IX
        INC  IX
        DJNZ PgDW_L1
Page_PR CALL PR_Page
        JR   PR_SBar
Go_Back LD   DE,-(PG_Size*2)
        ADD  IX,DE
Set_H_P LD   (H_Point),IX
        JR   Page_PR

;------ Скролл на страницу вверх ------
Page_UP LD   A,(PG_Flag)
        AND  A
        JR   NZ,OLDP_UP
        LD   B,20
PgUP_L0 PUSH BC
        CALL Line_UP
        POP  BC
        DJNZ PgUP_L0
        RET 
OLDP_UP LD   A,X_Page
        CALL Open_PG
        LD   IX,(H_Point)
        XOR  A
        LD   B,PG_Size
PgUP_L1 CP   (IX-1)
        JR   Z,Set_H_P
        DEC  IX
        DEC  IX
        DJNZ PgUP_L1
        JR   Set_H_P

;------ Печать 22 строк текста (одной страницы) ------
PR_Page LD   HL,(H_Point)       ;Указатель в тексте
        PUSH HL
        AND  A
        JR   Z,PR_PG_0
        LD   (G_V_Col),A        ;Глобальный цвет листалки
PR_PG_0 CALL FreezeS
        POP  HL                 ;Печать в рабочий экран 22
        LD   C,Page_YP          ;строк текста
        LD   B,PG_Size
PR_PG_1 LD   A,X_Page
        CALL Open_PG
        LD   E,(HL)             ;Адрес строки
        INC  HL
        LD   D,(HL)
        INC  HL
        PUSH BC
        PUSH HL
        CALL PR_Line            ;Печать строки
        POP  HL
        POP  BC
        INC  C                  ;На строку вниз
        DJNZ PR_PG_1
        CALL SChange            ;Активизировать раб. экран
        JP   MovLnON

;------ Процедура "замораживания" экрана ------
FreezeS CALL MovLnOF
        LD   A,X_Page           ;Страница с дополнительным
        CALL Open_PG            ;неактивным экраном
        LD   HL,#4000           ;Скопировать рабочий экран
        LD   DE,#C000           ;в дополнительный
        LD   B,24
        LD   BC,24*256+#D8
PR_PG_2 PUSH BC
        CALL Copy_LN
        CALL DWposHL
        CALL DWposDE
        POP  BC
        DJNZ PR_PG_2
        JP   SChange            ;Активизировать доп. экран

;------ Адрес указателя строки в таблице адресов строк ------
H_Point DEFW 0
PG_Flag DEFB 0
;------ Формирование и печать одной строки текста ------
;IN:    DE-адрес строки текста, C-Y координата печати
PR_Line LD   A,T_Page
        BIT  7,D
        JR   NZ,NotAddT
        LD   A,A_Page
        SET  7,D
NotAddT CALL Open_PG
        LD   HL,LineBuf         ;Буфер символов строки
        LD   B,64
        PUSH HL
        LD   A,#C9              ;Команда RET
        LD   (PrtSprt),A        ;Отключение печати спрайтов
        EXX 
        LD   HL,Print42         ;Режим печати по умолчанию
        LD   (PrtProc),HL
        LD   HL,ATTR_42
        LD   (ATTRTab),HL
        LD   BC,#0400
G_V_Col EQU  $-1                ;Глобальный цвет листалки
        LD   D,C
PR_LN_0 EXX 
PR_LN_1 LD   A,(DE)             ;Байт из строки текста
        INC  DE
        CP   #10                ;Код аттрибутов (цвета)?
        JR   NZ,NotATTR
        LD   A,(DE)             ;Цвет из кода
        INC  DE
        EXX 
        CP   #04
G_T_Col EQU  $-1                ;Глобальный цвет текста
        JR   NZ,NotGlCl
        LD   A,(G_V_Col)        ;Замена глобального цвета
NotGlCl LD   B,A
        JR   PR_LN_0
NotATTR CP   #18                ;Код спрайта?
        JR   NZ,NotSprt
        LD   A,(DE)
        INC  DE
        CP   #FF                ;Отлов спрайтов с номером #0D
        JR   NZ,NotSp0D
        LD   A,#0D
NotSp0D LD   (SprNumb),A        ;Номер спрайта
        LD   A,(DE)
        INC  DE
        DEC  A
        LD   (SprXPos),A        ;Позиция X спрайта
        LD   A,#3E              ;Команда LD A,n
        LD   (PrtSprt),A
        JR   PR_LN_1
NotSprt CP   #01                ;Код печати шрифтом 8x8?
        JR   NZ,NotPR32
        EXX 
        LD   HL,Print32
        LD   (PrtProc),HL
        LD   HL,ATTR_32
        LD   (ATTRTab),HL
        JR   PR_LN_0
NotPR32 CP   #02                ;Код печати шрифтом 4x8?
        JR   NZ,NotPR64
        EXX 
        LD   HL,Print64
        LD   (PrtProc),HL
        LD   HL,ATTR_64
        LD   (ATTRTab),HL
        JR   PR_LN_0
NotPR64 CP   #0A                ;Код перевода каретки?
        JR   Z,PR_LN_1          ;Пропускаем
        CP   #0D                ;Код конца строки?
        JR   NZ,NotLEND
PR_LN_2 LD   (HL)," "           ;Дозаполняем буфер пробелами
        INC  HL
        CALL PutATTR            ;Атрибуты продолжаем ставить
        DJNZ PR_LN_2
        JR   PR_LN_3
NotLEND LD   (HL),A             ;Помещаем символ в буфер
        INC  HL
        CALL PutATTR            ;Устанавливаем атрибуты
        DJNZ PR_LN_1
PR_LN_3 LD   A,X_Page
        CALL Open_PG
        CALL Get_SAd            ;Координаты в адрес
        PUSH DE
        CALL PrtATTR            ;Печатаем атрибуты строки
        POP  HL
        POP  DE
        PUSH HL
        CALL Print42            ;Печатаем символы строки
PrtProc EQU  $-2
        POP  DE
        CALL PrtSprt            ;Накладываем спрайт
        RET 
PutATTR EXX                     ;Помещение цвета в буфер
        LD   HL,ATTR_42         ;Таблица X позиций
ATTRTab EQU  $-2
        LD   A,C
        CP   (HL)
        JR   NC,NoMoreA
        INC  C
        LD   E,C                ;Виртуальная позиция
        ADD  HL,DE
        LD   E,(HL)             ;Реальная позиция
        LD   HL,ATTRBuf
        ADD  HL,DE
        LD   (HL),B             ;Текущий цвет
NoMoreA EXX 
        RET 

;------ Печать буфера атрибутов на экран ------
PrtATTR LD   HL,ATTRBuf
        LD   C,32               ;LD BC,32 надежней
FilATTR CALL ScrATTR
        LDIR 
        RET 

;------ Печать строкового спрайта ------
PrtSprt LD   A,S_Page
        CALL Open_PG
        LD   A,E                ;Модифицировать X печати
        ADD  A,0
SprXPos EQU  $-1
        LD   E,A
        LD   HL,Sprites         ;Поиск спрайта по номеру
FindNew LD   A,(HL)
        INC  HL
        AND  A
        RET  Z                  ;Конец блока данных
        SUB  #00
SprNumb EQU  $-1
        JR   Z,SpFound          ;Спрайт найден?
        LD   A,(HL)             ;Нет, взять адрес
        INC  HL                 ;следующего спрайта
        LD   H,(HL)
        LD   L,A
        JP   FindNew
SpFound INC  HL                 ;Спрайт найден
        INC  HL
        LD   C,(HL)             ;Длина спрайта по X
        INC  HL
        LD   B,A
        INC  HL
Spr2Scr PUSH BC                 ;Непосредственная печать
        PUSH DE
        LD   A,8                ;Печать графики спрайта
PrtSpL0 PUSH DE
        PUSH BC
        LDIR 
        POP  BC
        POP  DE
        INC  D
        DEC  A
        JP   NZ,PrtSpL0
        POP  DE                 ;Печать атрибутов спрайта
        POP  BC
        JR   FilATTR

;------ Печаталка строки шрифтом 6x8 ------
;IN:    DE-строка печатаемого текста
Print42 LD   B,high FONT42
PR_42_0 PUSH DE
        LD   (HL),0
PR_42_1 LD   A,(DE)
        INC  DE
        LD   C,A
        LD   A,(BC)
        RRA 
        RRA 
        OR   (HL)
        LD   (HL),A
        LD   A,(DE)
        INC  DE
        LD   C,A
        LD   A,(BC)
        INC  L
        LD   (HL),A
        LD   A,L
        CPL 
        AND #1F
        JR   Z,PR_42_2
        LD   A,(DE)
        INC  DE
        LD   C,A
        LD   A,(BC)
        RLA 
        LD   C,A
        LD   A,0
        RLA 
        RL   C
        RLA 
        OR   (HL)
        LD   (HL),A
        INC  L
        LD   (HL),C
        LD   A,(DE)
        INC  DE
        LD   C,A
        LD   A,(BC)
        LD   C,0
        RRA 
        RRA 
        RRA 
        RR   C
        RRA 
        RR   C
        OR   (HL)
        LD   (HL),A
        INC  L
        LD   (HL),C
        JP   PR_42_1
PR_42_2 POP  DE
        LD   A,L
        AND  #E0
        LD   L,A
        INC  H
        INC  B
        LD   A,H
        AND  #07
        JR   NZ,PR_42_0
        RET 

;------ Печаталка строки шрифтом 8x8 ------
;IN:    DE-строка печатаемого текста
Print32 LD   B,32
PR_32_0 LD   A,(DE)
        INC  DE
        PUSH DE
        PUSH HL
        LD   D,high FONT32
        LD   E,A
        LD   C,8
PR_32_1 LD   A,(DE)
        LD   (HL),A
        INC  D
        INC  H
        DEC  C
        JP   NZ,PR_32_1
        POP  HL
        INC  L
        POP  DE
        DJNZ PR_32_0
        RET 

;------ Печаталка строки шрифтом 4x8 ------
;IN:    DE-строка печатаемого текста
Print64 LD   B,64/2
PR_64_0 LD   A,(DE)
        INC  DE
        PUSH DE
        CALL Prt64_1
        POP  DE
        LD   A,(DE)
        INC DE
        PUSH DE
        CALL Prt64_2
        POP  DE
        DJNZ PR_64_0
        RET 
Prt64_1 LD   D,high FONT64
        LD   E,A
        DUP  7
        LD   A,(DE)
        AND  #F0
        LD   (HL),A
        INC  H
        INC  D
        EDUP 
        LD   A,(DE)
        AND  #F0
        LD   (HL),A
        LD   A,H
        SUB  7
        LD   H,A
        RET 
Prt64_2 LD   D,high FONT64
        LD   E,A
        DUP  7
        LD   A,(DE)
        AND  #0F
        OR   (HL)
        LD   (HL),A
        INC  H
        INC  D
        EDUP 
        LD   A,(DE)
        AND  #0F
        OR   (HL)
        LD   (HL),A
        LD   A,H
        SUB  7
        LD   H,A
        INC  L
        RET 

;------ Таблицы соответствия виртуальных координат реальным ----
ATTR_42 DEFB 42
        DEFB 00,01,02,02,03,04,05,05
        DEFB 06,07,08,08,09,10,11,11
        DEFB 12,13,14,14,15,16,17,17
        DEFB 18,19,20,20,21,22,23,23
        DEFB 24,25,26,26,27,28,29,29
        DEFB 30,31
ATTR_32 DEFB 32
        DEFB 00,01,02,03,04,05,06,07
        DEFB 08,09,10,11,12,13,14,15
        DEFB 16,17,18,19,20,21,22,23
        DEFB 24,25,26,27,28,29,30,31
ATTR_64 DEFB 64
        DEFB 00,00,01,01,02,02,03,03
        DEFB 04,04,05,05,06,06,07,07
        DEFB 08,08,09,09,10,10,11,11
        DEFB 12,12,13,13,14,14,15,15
        DEFB 16,16,17,17,18,18,19,19
        DEFB 20,20,21,21,22,22,23,23
        DEFB 24,24,25,25,26,26,27,27
        DEFB 28,28,29,29,30,30,31,31

;------ Рабочие буфера строки на 64 символа ------
LineBuf DEFS 64         ;буфер символов строки
ATTRBuf DEFS 32         ;буфер атрибутов строки

;------ Скролл экрана на одно знакоместо вверх ------
ScrollU LD   HL,#4060
        LD   DE,#4040
        LD   BC,20*256+#58
Scrl_L0 PUSH BC
        CALL Copy_LN
        CALL DWposHL
        CALL DWposDE
        POP  BC
        DJNZ Scrl_L0
        RET 

;------ Скролл экрана на одно знакоместо вниз ------
ScrollD LD   HL,#50A0
        LD   DE,#50C0
        LD   BC,20*256+#58
Scrl_L1 PUSH BC
        PUSH HL
        PUSH DE
        CALL Copy_LN
        POP  DE
        POP  HL
        CALL UPPosHL
        CALL UPPosDE
        POP  BC
        DJNZ Scrl_L1
        RET 

;------ Скролл экрана на одну строку ------
Copy_LN PUSH HL
        PUSH DE
        LD   A,H
        RRCA 
        RRCA 
        RRCA 
        AND  #03
        OR   #58
        LD   H,A
        LD   A,D
        RRCA 
        RRCA 
        RRCA 
        AND  #03
        OR   C
        LD   D,A
        DUP  32
        LDI 
        EDUP 
        POP  DE
        POP  HL
        LD   BC,#00F8
LL69B5  DUP  31
        LDI 
        EDUP 
        LD   A,(HL)
        LD   (DE),A
        INC  H
        INC  D
        DUP  31
        LDD 
        EDUP 
        LD   A,(HL)
        LD   (DE),A
        RET  PO
        INC  H
        INC  D
        JP   LL69B5
UPPosHL LD   A,L
        SUB  #20
        LD   L,A
        RET  NC
        LD   A,H
        SUB  #08
        LD   H,A
        RET 
UPPosDE LD   A,E
        SUB  #20
        LD   E,A
        RET  NC
        LD   A,D
        SUB  #08
        LD   D,A
        RET 
DWposHL INC  H
DWPosHL LD   A,L
        SUB  #E0
        LD   L,A
        RET  NC
        LD   A,H
        SUB  #08
        LD   H,A
        RET 
DWposDE INC  D
DWPosDE LD   A,E
        SUB  #E0
        LD   E,A
        RET  NC
        LD   A,D
        SUB  #08
        LD   D,A
        RET 

;------ Инициализация строки-подсказки ------
;IN:    HL-текст бегущей строки-подсказки
InitMov LD   (TxtLBeg),HL       ;Настройка строки на текст
        LD   (SvTxtAd),HL
        LD   H,#50
        LD   B,8
InitM_1 LD   C,10
        LD   L,#F5
InitM_0 LD   (HL),0
        INC  L
        DEC  C
        JR   NZ,InitM_0
        INC  H
        DJNZ InitM_1
        CALL SetSymb
;------ Включение/Отключение строки ------
MovLnON LD   A,#3E              ;LD A,n
        JR   OnOff00
MovLnOF LD   A,#C9              ;RET
OnOff00 LD   (MovLine),A
        RET 
;------ Прокрутка строки подсказки ------
MovLine RET                     ;Прокрутка текста строки
SymbWid DEFB 0
        DEC  A
        JP   NZ,ContScr
SetSymb LD   HL,0
SvTxtAd EQU  $-2
        LD   A,(HL)
        INC  HL
        AND  A
        JP   NZ,NoLLoop
        LD   A,(PG_Flag)
        AND  A
        JR   NZ,MovLnOF
        LD   HL,0
TxtLBeg EQU  $-2
NoLLoop LD   (SvTxtAd),HL
        LD   D,high FONT64
        LD   E,A
        LD   A,X_Page
        CALL Open_PG
        LD   HL,SBuffer
        DUP  7
        LD   A,(DE)
        LD   (HL),A
        INC  D
        INC  HL
        EDUP 
        LD   A,(DE)
        LD   (HL),A
        LD   A,4
ContScr LD   (SymbWid),A
        LD   HL,SBuffer
        LD   DE,#50FE
        LD   B,8
SLN_LP0 LD   C,E
        SLA  (HL)
        EX   DE,HL
        DUP  9
        RL   (HL)
        DEC  L
        EDUP 
        RL   (HL)
        EX   DE,HL
        LD   E,C
        INC  HL
        INC  D
        DJNZ SLN_LP0
        RET 
SBuffer DS   8

;------ Просчет одного элемента SCROLL BAR ------
;IN:    HL-адрес конца таблицы адресов строк (конец текста)
SBAdres EQU  #53E1
SBarLen EQU  80
ValBLen EQU  12
MaxMult EQU  14
Init_SB LD   DE,Lines_B+2+(PG_Size*2)
        LD   BC,256*ValBLen+MaxMult
        AND  A
        SBC  HL,DE
        PUSH HL
I_SB_0  SRL  H
        RR   L
        LD   A,H
        OR   L
        JR   Z,I_SB_1
        DEC  C
        DJNZ I_SB_0
I_SB_1  LD   A,C
        LD   B,C
        POP  HL
I_SB_2  ADD  HL,HL
        DJNZ I_SB_2
        LD   D,B
        LD   E,B
        LD   BC,-SBarLen
I_SB_3  ADD  HL,BC
        DEC  DE
        JR   C,I_SB_3
        INC  DE
        LD   (Perc0+1),A
        LD   (Perc1+1),DE
        RET 
;------ Просчет и распечатка SCROLL BAR ------
PrintSB LD   DE,Lines_B+2
        XOR  A
        SBC  HL,DE
Perc0   LD   B,0
Perc_L0 ADD  HL,HL
        DJNZ Perc_L0
Perc1   LD   DE,0
Perc_L1 ADD  HL,DE
        INC  A
        JP   C,Perc_L1
        DEC  A
        CP   SBarLen
        JR   C,SB_PR
        LD   A,SBarLen-1
SB_PR   CP   #FF
        RET  Z
        LD   (SB_PR+1),A
        LD   HL,SBAdres
        PUSH HL
        ADD  A,A
        LD   C,A
        LD   B,0
        DUP  9
        LD   (HL),B
        INC  L
        EDUP 
        LD   (HL),B
        INC  H
        DUP  9
        LD   (HL),B
        DEC  L
        EDUP 
        LD   (HL),B
        LD   HL,SBTable
        ADD  HL,BC
        LD   A,(HL)
        INC  HL
        LD   C,(HL)
        POP  HL
PR_SB_L AND  A
        JR   Z,PutMask
        LD   (HL),#FF
        INC  H
        LD   (HL),#FF
        DEC  H
        INC  L
        DEC  A
        JP   PR_SB_L
PutMask LD   (HL),C
        INC  H
        LD   (HL),C
        RET 
;------ Табличка заполняемости линии SB ------
SBTable
Index=0
        DUP  10
        DB   Index,%00000000
        DB   Index,%10101010
        DB   Index,%11101010
        DB   Index,%11101010
        DB   Index,%11111010
        DB   Index,%11111010
        DB   Index,%11111110
        DB   Index,%11111110
Index=Index+1
        EDUP 
;------ Спрайт нижней служебной строки ------
SB_Spri INCBIN  "Line3bit.C"
        DISPLAY "Viewer Size is:",$-VInstal
