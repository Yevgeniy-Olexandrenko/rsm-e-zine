;Исходник автоматически сконвертирован в синтаксис sjasmplus.
;------ Простейшая универсальная оконно-стрелочная система -----
;Структура описателя окна:
;+00,1 - координата позиции окна по оси Y
;+01,1 - координата позиции окна по оси X
;+02,1 - длина окна по оси Y
;+03,1 - длина окна по оси X
;+04,1 - атрибут-заполнитель заголовка окна
;+05,1 - атрибут-заполнитель рабочей области окна
;+06,1 - табуляция печати в окне по оси Y (биты 0-3), бит 7 флаг
;        помещения стрелки в область окна (1-помещать)
;+07,1 - табуляция печати в окне по оси X (биты 0-3), бит 7 флаг
;        разрешения печати рамки окна (1-запрещено)
;+08,2 - адрес таблицы элементов управления (обьектов) + таблицы
;        подпрограмм по каждому элементу (обьекту)
;+10,2 - адрес дополн. процедуры в основном цикле окна
;+12,2 - адрес дополн. процедуры при открытии окна
;+14,2 - адрес дополн. процедуры при закрытии окна
;+16,N - текст заголовка окна (0 - конец текста)
;
;Примечамие:
;1.Если по смещению +06 бит 7=1, то стрелка  принудительно поме-
;  щается в область окна (для предотвращения автозакрытия окна).
;2.Если по смещению +07 бит 7=1, то графическая часть окна не ри
;  суется.
;3.В таблице +10 подпрограмма обработки 0-го обьекта вызывается
;  при клике не на обьекте но в области окна.
;4.Подложка нового окна всегда сохраняется.
;
;Формат хранения блока данных подложки текущего окна:
;1.Адрес материнского вектора окна;
;2.Битмап подложки в виде спрайта (линейный формат);
;3.Атрибуты подложки (линейный формат);
;4.Указатель начала данного блока подложки (для восстановления).

MainVec EQU WinVars+#00 ;Адрес вектора материнского окна
PresWin EQU WinVars+#02 ;Адрес вектора текущего окна
Free_WM EQU WinVars+#04 ;Указатель свободной области
WinYLen EQU WinVars+#06 ;Полная высота окна с заголовком
YPrnPos EQU WinVars+#07 ;Текущая позиция печати по Y
XPrnPos EQU WinVars+#08 ;Текущая позиция печати по X
YPrnTab EQU WinVars+#09 ;Табуляция печати в окне по Y
XPrnTab EQU WinVars+#0A ;Табуляция печати в окне по X
NewObjB EQU WinVars+#0B

;------ Процедура главного цикла окна ------
Windows LD   (MainVec),HL       ;Открытие корневого окна
        LD   (PresWin),HL
        LD   (Free_WM),DE
        CALL OpenWin
WinLoop HALT 
        LD A,(SS_Flag)          ;Запуск скринсейвера при его
        CP   #C3                ;автоматическоя активации
        JR   NZ,WinCont
        CALL DelCurs
        CALL SS_Work
        CALL PutCurs
WinCont LD   IX,(PresWin)       ;Обработка основного цикла
        LD   L,(IX+10)          ;окна
        LD   H,(IX+11)
        CALL WinFunc
;2026 edition: автонажатие отключено - пункт с битом 7 в номере
;обработчика срабатывал сам, если стрелка задержалась на нём.
;       CALL AutFire
        LD   A,(CurKeys)
        BIT  4,A
        JR   NZ,WinFire
        BIT  5,A
        JR   Z,WinLoop
ClosWin CALL PrevWin
KeyWait CALL Repper
        LD   A,#C8
        LD   (AFFixer),A
        JR   WinLoop

;------ Автонажатие на кнопку "огонь" ------
AutFire LD   A,(PG_Flag)
        AND  A
        RET  NZ
        LD   HL,(ObjTAdr)
        OR   (HL)
AFFixer RET  Z
        XOR  A
        LD   (AFFixer),A
        OR   (HL)
        JR   Z,AFClose
        RET  P
AFClose INC  HL
        XOR  (HL)
        CPL 
        CP   #00
AFParam EQU  $-1
        LD   (AFParam),A
        LD   A,TimeCon
        JR   NZ,AFWtSet
        LD   A,0
AFWaitP EQU  $-1
        DEC  A
        RET  M
AFWtSet LD   (AFWaitP),A
        RET  NZ
        LD   (AFParam),A
        POP  HL

;------ Запуск процедуры по кнопке "огонь" ------
WinFire LD   HL,(ObjTAdr)       ;Вектор обьекта
        LD   A,(HL)
        AND  %01111111
        DEC  A
        JP   M,ClosWin
        CALL JumpObj
        CALL PutCurs
        JR   KeyWait

;------ Запуск обработчика обьекта ------
;При запуске обработчика обьекта курсор удаляется!
JumpObj LD   C,A                ;Запуск обработчика обьекта
        LD   B,0                ;C-номер обьекта
        INC  HL
        LD   A,(HL)             ;A-параметр обьекта
        LD   HL,0
JumpTab EQU  $-2
        ADD  HL,BC
        ADD  HL,BC
        LD   B,A
        LD   A,(HL)
        INC  HL
        LD   H,(HL)
        LD   L,A
        OR   H                  ;HL-адрес обработчика/функции
        RET  Z                  ;Выход если не используется
        PUSH BC
        PUSH HL
        CALL DelCurs            ;Убрать курсор
        POP  HL
        POP  BC
        LD   A,B
        JP   (HL)

;------ Запуск функции окна ------
;При запуске функции окна видимость курсора не изменяется!
WinFunc EXA                     ;Запуск функции окна
        LD   A,L                ;HL-адрес функции
        OR   H                  ;Выход если не используется
        RET  Z
        EXA 
        JP   (HL)

;------ Процедура открытия рабочего окна ------
;IN:  IX-вектор нового окна
OpenWin LD   A,(HdHeigh)
        ADD  A,(IX+2)
        LD   (WinYLen),A
        XOR  A
        LD   (Flash_C),A
        CALL DelCurs
        CALL SaveClr
        CALL PrinWin
        CALL WinTurn
        PUSH DE
        PUSH BC
        CALL PrintHd
        AND  A
        LD   L,(IX+12)
        LD   H,(IX+13)
        CALL WinFunc
        CALL HdCentr
        POP  BC
        POP  DE
;2026 edition: перенос стрелки в окно с битом 7 в +6 отключён,
;стрелка управления больше не перепрыгивает при открытии окна.
;       BIT  7,(IX+6)           ;курсор внутри окна
;       JR   Z,No_Plac
;       LD   A,B
;       RRA 
;       ADD  A,D
;       DEC  A
;       ADD  A,A
;       ADD  A,A
;       ADD  A,A
;       LD   (Curs_YX),A
;       LD   A,C
;       ADD  A,E
;       ADD  A,A
;       ADD  A,A
;       ADD  A,A
;       DEC  A
;       LD   (Curs_YP),A
No_Plac JP   PutCurs

;------ Процедура возврата на материнское окно ------
PrevWin LD   DE,(MainVec)
        PUSH IX
        POP  HL
        XOR  A
        SBC  HL,DE
        RET  Z
        LD   (Flash_C),A
        CALL DelCurs
        LD   L,(IX+14)
        LD   H,(IX+15)
        CALL WinFunc
        CALL RestScr
        LD   A,(HdHeigh)
        ADD  A,(IX+2)
        LD   (WinYLen),A
        CALL WinTurn
        SCF 
New_Win LD   L,(IX+12)
        LD   H,(IX+13)
        CALL WinFunc
        JP   PutCurs

;------ Процедура настройки системы на новое окно ------
;IN :   IX-вектор нового окна, A-высота заголовка в печати окна
;OUT:   DE-координаты печати заголовка, BC-размеры заголовка,
HdFTime EQU  8                  ;Скорость мигания заголовка
WinTurn LD   HL,0
        LD   (YPrnPos),HL       ;Начальные координаты печати
        LD   E,(IX+0)           ;Координаты заголовка
        LD   D,(IX+1)
        LD   B,(IX+3)           ;Ширина заголовка
        LD   A,(HdHeigh)
        LD   C,A                ;Высота заголовка
        LD   A,(IX+6)
        AND  #0F
        LD   L,A                ;Начальная табуляция печати Y
        LD   A,(IX+7)
        AND  #0F
        LD   H,A                ;Начальная табуляция печати X
        BIT  7,(IX+7)
        JR   NZ,No_Skin
        INC  E
        INC  D
        INC  L
        INC  H
        DEC  B
        DEC  B
No_Skin XOR  A
        CP   (IX+16)
        JR   Z,No_Head
        LD   A,L
        ADD  A,C
        LD   L,A
        LD   A,HdFTime
No_Head LD   (YPrnTab),HL
        LD   (Flash_S),A
        LD   (Flash_C),A
        CALL Atr2Adr
        LD   (FlashAd),HL
        LD   (FlashSZ),BC
        PUSH DE
        PUSH BC
        CALL MKObjXY
        POP  BC
        POP  DE
        RET 

;------ Формирование списка обьектов для нового окна ------
MKObjXY LD   DE,NewObjB
        LD   (ObjMTab),DE
        LD   L,(IX+8)
        LD   H,(IX+9)
MKObLop LD   A,(HL)
        INC  HL
        AND  A
        JR   Z,MKObEnd
        INC  A
        LD   (DE),A
        INC  DE
        LDI 
        LD   A,(YPrnTab)
        ADD  A,(HL)
        INC  HL
        ADD  A,(IX+0)
        LD   (DE),A
        INC  DE
        LD   A,(XPrnTab)
        ADD  A,(HL)
        INC  HL
        ADD  A,(IX+1)
        LD   (DE),A
        INC  DE
        DUP  4
        LDI 
        EDUP 
        JR   MKObLop
MKObEnd LD   (JumpTab),HL
        EX   DE,HL
        INC  A
        LD   (HL),A
        INC  HL
        LD   (HL),A
        INC  HL
        LD   A,(IX+0)
        LD   (HL),A
        INC  HL
        LD   A,(IX+1)
        LD   (HL),A
        INC  HL
        LD   A,(WinYLen)
        LD   (HL),A
        INC  HL
        LD   A,(IX+3)
        LD   (HL),A
        INC  HL
        LD   (HL),%10000001;#00
        INC  HL
        LD   (HL),#80
        INC  HL
        LD   (HL),#00
        RET 

;------ Сохранение подложки и очистка области окна ------
SaveClr CALL SysPage            ;Включить страницу с подложками
        LD   HL,(Free_WM)       ;Указатель свободной памяти
        PUSH HL
        LD   DE,(PresWin)
        LD   (HL),E             ;Сохраняем вектор текущего окна
        INC  HL
        LD   (HL),D
        INC  HL
        LD   C,(IX+00)          ;координата окна Y
        LD   B,(IX+01)          ;координата окна X
        CALL Get_SAd
        EX   DE,HL              ;Адреса:HL-экрана, DE-буфера
        LD   A,(WinYLen)        ;Высота окна в знакоместах
        PUSH AF                 ;Сохрамяем для атрибутов
        PUSH HL
        ADD  A,A
        ADD  A,A
        ADD  A,A
        LD   B,A                ;Высота окна в пикселах
SvCl_L1 PUSH HL
        LD   C,(IX+03)          ;Длина окна в знакоместах
SvCl_L0 LD   A,(HL)             ;Сохраняем в буфер
        LD   (DE),A
        LD   (HL),0             ;Стираем на экране
        INC  DE
        INC  L
        DEC  C
        JR   NZ,SvCl_L0
        POP  HL
        CALL Down_HL            ;Следующая строка
        DJNZ SvCl_L1
        POP  HL
        CALL ScrAttr
        POP  BC                 ;Высота окна в знакоместах
SvCl_L3 PUSH BC
        PUSH HL
        LD   C,(IX+03)          ;Длина окна в знакоместах
SvCl_L2 LD   A,(HL)
        LD   (DE),A
        LD   A,(IX+05)          ;Заполняем оконным атрибутом
        LD   (HL),A
        INC  DE
        INC  L
        DEC  C
        JR   NZ,SvCl_L2
        POP  HL
        LD   BC,32              ;Следующая строка
        ADD  HL,BC
        POP  BC
        DJNZ SvCl_L3
        POP  HL                 ;Адрес блока данных подложки
        EX   DE,HL
        LD   (HL),E             ;Запихиваем в конец блока
        INC  HL
        LD   (HL),D
        INC  HL
        LD   (Free_WM),HL       ;Новый указатель свобод. памяти
        LD   (PresWin),IX       ;Делаем новое окно текущим
        RET 

;------ Восстановление подложки и материнского вектора ------
RestScr CALL SysPage            ;Включить страницу с подложками
        LD   HL,(Free_WM)       ;Указатель свободной памяти
        DEC  HL
        LD   A,(HL)
        DEC  HL
        LD   L,(HL)
        LD   H,A                ;HL-адрес начала блока подложки
        LD   (Free_WM),HL       ;Уменьшеный указатель памяти
        LD   E,(HL)
        INC  HL
        LD   D,(HL)
        INC  HL
        PUSH DE                 ;DE-адрес материнского вектора
        LD   C,(IX+00)          ;Координаты текущего окна
        LD   B,(IX+01)
        CALL Get_SAd            ;Адрес в экране
        LD   A,(WinYLen)
        LD   C,A                ;Размеры текущего окна
        LD   B,(IX+03)
        SCF 
        CALL PrinSPR            ;Восстанавливаем подложку
        POP  IX                 ;Назначить материнский вектор
        LD   (PresWin),IX       ;текущим!
        RET 

;------ Процедура печати заголовка окна ------
;IN:    DE-координаты печати, BC-размеры
PrintHd LD   HL,(HdPrint)
        LD   (HdPri+1),HL
        PUSH BC
        PUSH IX
        LD   (CenHdWH),BC
        CALL Atr2Adr            ;Координаты в адрес атрибутов
        LD   A,(IX+04)          ;Цвет заголовка
        CALL ATTRWin            ;Закрасили
        LD   C,E                ;Координаты для печати строки
        LD   B,D                ;текста заголовка
        CALL Get_SAd
        LD   (CenHdAD),DE
        POP  HL
        LD   BC,16
        ADD  HL,BC              ;Адрес текста заголовка
HdPri   CALL 0
        POP  AF
        SUB  C
        ADD  A,A
        ADD  A,A
CenHdSE LD   (CenHdPX),A
        CP   3*8
        LD   A,#76
        JR   C,SlowCen
        XOR  A
SlowCen LD   (CenHdSP),A
        RET 

HdCentr LD   B,0
CenHdPX EQU  $-1
HDCen_0 DEC  B
        RET  M
        PUSH BC
        LD   HL,0
CenHdAD EQU  $-2
        LD   BC,0
CenHdWH EQU  $-2
HDCen_1 DUP  7
        LD   D,B
        LD   E,L
        AND  A
        RR   (HL)
        INC  HL
        DJNZ $-3
        LD   B,D
        LD   L,E
        INC  H
        EDUP 
        LD   D,B
        LD   E,L
        AND  A
        RR   (HL)
        INC  HL
        DJNZ $-3
        LD   B,D
        LD   L,E
        CALL Down_HL
        DEC  C
        JR   NZ,HDCen_1
        POP  BC
CenHdSP HALT 
        JR   HDCen_0


;------ Мигание заголовка окна (вызывается на прерываниях) -----
Flash_T LD   A,0                ;Задержка мигания
Flash_C EQU  $-1
        DEC  A
        RET  M
        JR   NZ,Flash_2
        LD   HL,0               ;Адрес начала в атрибутах
FlashAd EQU  $-2
        LD   BC,0               ;Размеры области атрибутов
FlashSZ EQU  $-2
Flash_1 PUSH BC
        LD   C,L
Flash_0 LD   A,(HL)
        XOR  #40
        LD   (HL),A
        INC  L
        DJNZ Flash_0
        LD   L,C
        LD   C,32
        ADD  HL,BC
        POP  BC
        DEC  C
        JP   NZ,Flash_1
        LD   A,0
Flash_S EQU  $-1
Flash_2 LD   (Flash_C),A
        RET 

;------ Печать атрибутного окошка ------
;IN:    HL-адрес в экране, C-длина по Y, B-длина по X
;REM:   DE-не изменяется
ATTRWin PUSH BC
        LD   C,L
PrATR_0 LD   (HL),A
        INC  L
        DJNZ PrATR_0
        LD   L,C
        LD   C,32
        ADD  HL,BC
        POP  BC
        DEC  C
        JP   NZ,ATTRWin
        RET 

;------ Печать спрайта с/без атрибутов ------
;IN:    DE-адрес в экране, HL-адрес спрайта, CF=1-цветная печать
PrinSPR EX   DE,HL
        PUSH AF
        PUSH HL
        PUSH BC
        LD   A,C
        ADD  A,A
        ADD  A,A
        ADD  A,A
        LD   C,A
PrSPR_1 PUSH BC
        CALL CopyDAT
        CALL Down_HL
        POP  BC
        DEC  C
        JP   NZ,PrSPR_1
        POP  BC
        POP  HL
        POP  AF
        RET  NC
        CALL ScrAttr
PrSPR_2 PUSH BC
        CALL CopyDAT
        LD   BC,32
        ADD  HL,BC
        POP  BC
        DEC  C
        JP   NZ,PrSPR_2
        RET 
CopyDAT LD   C,L
PrSPR_0 LD   A,(DE)
        LD   (HL),A
        INC  DE
        INC  L
        DJNZ PrSPR_0
        LD   L,C
        RET 

;------ Процедура печати списка в окне (для меню) ------
;IN:    HL-адрес списка, IX-вектор окна (после печати скина)
;Процедура обрабатывает коды:
;#00    - маркер конца текста
;#01-#0C- приращение по X (табуляция)
;#0D    - перевод каретки (новая строка)
;#10,N  - установить атрибут печати N
PriMenu LD   BC,(YPrnPos)
        LD   A,(IX+5)           ;Задаем начальный цвет печати
        JR   PriMn_1
PriMn_0 LD   A,(HL)
        INC  HL
        AND  A
        JR   NZ,PriMn_A
        LD   (YPrnPos),BC       ;Текущие координаты
        RET 
PriMn_A CP   #10                ;Цвет печати
        JR   NZ,PriMn_2
        LD   A,(HL)
        INC  HL
PriMn_1 LD   (SymATTR),A
        JR   PriMn_0
PriMn_2 CP   #0D                ;Новая строка
        JR   Z,PriMn_3
        JR   NC,PriMn_4
        ADD  A,B                ;Табуляция
        LD   B,A
        JR   PriMn_0
PriMn_3 LD   B,0
        INC  C
        JR   PriMn_0
PriMn_4 PUSH HL                 ;Печать символа
        PUSH BC
        LD   HL,(YPrnTab)
        LD   E,(IX+0)           ;Вычисляем абсолютные координаты
        LD   D,(IX+1)
        ADD  HL,BC
        ADD  HL,DE
        LD   C,L
        LD   B,H
        CALL PriSymb
        POP  BC
        INC  B
        POP  HL
        JR   PriMn_0

;------ Печать цветного символа 8x8 ------
;IN:    A-код символа, BC-абсолютная XY позиция печати,
;       SymATTR-цвет печати
PriSymb LD   H,high FONT32          ;Адрес символа в шрифте
        LD   L,A
        CALL Get_SAd
        LD   A,X_Page           ;Включаем страницу со шрифтами
        CALL Open_PG
        LD   B,7                ;Печатаем символ
PriMn_5 LD   A,(HL)
        INC  H
        LD   (DE),A
        INC  D
        DJNZ PriMn_5
        LD   A,(HL)
        LD   (DE),A
        EX   DE,HL
        CALL ScrAttr
        LD   (HL),0             ;Ставим атрибут
SymATTR EQU  $-1
        RET 

;------ Перевод адреса экрана в адрес атрибутов ------
ScrAttr LD   A,H
        RRCA 
        RRCA 
        RRCA 
        AND  #03
        OR   #58
        LD   H,A
        RET 

;------ Печать скина окна (можно заменить на свою) ------
PrinWin JR   Pri_Win
HdHeigh DB   2                  ;Высота заголовка окна
HdPrint DW   PDouble            ;Процедура печати текста загол.
Pri_Win BIT  7,(IX+7)
        RET  NZ
        PUSH HL
        LD   L,(IX+00)
        LD   H,(IX+01)
        LD   C,L
        LD   B,H
        CALL Get_SAd
        PUSH DE
        LD   A,H
        ADD  A,(IX+3)
        SUB  3
        LD   B,A
        LD   C,L
        PUSH AF
        CALL Get_SAd
        POP  BC
        PUSH DE
        LD   A,(HdHeigh)
        ADD  A,L
        ADD  A,(IX+02)
        SUB  3
        LD   C,A
        LD   L,C
        CALL Get_SAd
        PUSH DE
        LD   C,L
        LD   B,H
        CALL Get_SAd
        PUSH DE
        LD   C,(IX+00)
        LD   B,(IX+01)
        CALL Get_SAd
        EX   DE,HL
        PUSH HL
        LD   DE,Win_SLF
        CALL DrawVER
        LD   DE,Win_SDW
        CALL DrawGOR
        POP  HL
        LD   DE,Win_SUP
        CALL DrawGOR
        LD   DE,Win_SRG
        CALL DrawVER
        LD   HL,Win_LDW
        POP  DE
        CALL PCorner
        LD   HL,Win_RDW
        POP  DE
        CALL PCorner
        LD   HL,Win_RUP
        POP  DE
        CALL PCorner
        LD   HL,Win_LUP
        POP  DE
        CALL PCorner
        POP  HL
        RET 
PCorner LD   BC,#0303
        AND  A
        JP   PrinSPR
DrawVER LD   A,(HdHeigh)
        ADD  A,(IX+2)
        DEC  A
        LD   B,A
DVER_LP PUSH DE
        DUP  7
        LD   A,(DE)
        LD   (HL),A
        INC  DE
        INC  H
        EDUP 
        LD   A,(DE)
        LD   (HL),A
        CALL Down_HL
        POP  DE
        DJNZ DVER_LP
        RET 
DrawGOR LD   B,(IX+03)
        DEC  B
DGOR_LP PUSH DE
        LD   C,H
        DUP  7
        LD   A,(DE)
        LD   (HL),A
        INC  DE
        INC  H
        EDUP 
        LD   A,(DE)
        LD   (HL),A
        LD   H,C
        INC  L
        POP  DE
        DJNZ DGOR_LP
        RET 


