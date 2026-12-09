;Исходник автоматически сконвертирован в синтаксис sjasmplus.
;Редактирован: 1.07.2005
;Разобраться с отключением музыки при загрузке (оптимизировать)

;------ Некоторые системные определения ------
PageAdr EQU  #C000
InitMod EQU  #C000
PlayMod EQU  #C005
MuteMod EQU  #C008
ModAdrP EQU  #C001
PosPAdr EQU  #C526
LopPAdr EQU  #C52D
RegPAdr EQU  #C100
ModNumb EQU  32
SS_Time EQU  2*60*50
TimeCon EQU  30

AllBase EQU  #6000
WinVars EQU  #5B00
IntVect EQU  AllBase-512
IntVLen EQU  257
IntJump EQU  IntVect+IntVLen+high IntVect
PlaySta EQU  IntVect+IntVLen

        ORG  AllBase

;------ Процедура начального запуска журнала ------
BEGIN   DI                      ;Установка обработчика INT
        LD   SP,AllBase
        LD   HL,IntVect
        LD   BC,257
        LD   A,H
        LD   I,A
        INC  A
        CALL FillMem
        LD   A,#C3
        LD   HL,IntProc
        LD   (IntJump),A
        LD   (IntJump+1),HL

        LD   HL,#4000           ;Очистка экрана
        PUSH HL
        LD   BC,6912
        XOR  A
        OUT  (#FE),A
        CALL FillMem

;2026 edition: страница плеера заполняется RET (#C9). Плеер
;собран без мелодии, а до загрузки первой прерывание вызывает
;MuteMod и AutoMus читает позицию (PosPAdr) в пустой памяти:
;байт #FF там запустил бы загрузку мелодии из прерывания.
        LD   A,M_Page
        CALL Open_PG
        LD   HL,PageAdr
        LD   BC,#4000
        LD   A,#C9
        CALL FillMem

        LD   DE,#04FF           ;Расчет случайных величин
        CALL RNDCalc
        ADD  A,"0"
        LD   (WalName+7),A

        LD   HL,HrpName         ;Открытие архива
        CALL OpenHrp
        LD   HL,WalName         ;Загрузка фоновой картинки
        POP  DE
        CALL ReadHrp
        LD   A,X_Page           ;Загрузка шрифтов виевера
        CALL Refr_PG
        LD   HL,FntName
        LD   DE,X_Base
        CALL ReadHrp
        LD   A,M_Page           ;Загрузка плеера PT3x0A
        CALL Open_PG
        LD   HL,PT3Name
        LD   DE,PageAdr
        CALL ReadHrp
        CALL NextMus            ;Загрузка мелодии
        CALL SysPage
        LD   HL,DB_FNT
        LD   DE,FONTdb
        LD   BC,#1000
        LDIR 
        LD   HL,CurSTab         ;Запуск оболочки
        LD   A,10
        CALL CurInit
        CALL GetMain
        LD   HL,WallWIN
        LD   DE,PageAdr
        JP   Windows
WallWIN DB   00,00,24,32
        DW   NotUsed
        DB   #00,#80
        DW   WallOBJ
        DW   NotUsed
        DW   NotUsed
        DW   NotUsed
WallOBJ DB   tend
        DW   OpnMAIN
OpnMAIN CALL GetMain
        JP   OpenWin
SysPage LD   A,B_Page
        JP   Refr_PG
GetMain LD   IX,MainWIN
        LD   DE,#10FF
        CALL RNDCalc
        INC  A
        LD   (IX+1),A
        RET 

;------ Рабочие имена файлов журнала ------
HrpName DB   "3bitdata","hrp",0         ;имя архива данных
PT3Name DB   "PT3Play!","C",0           ;проигрыватель
FntName DB   "FntNabor","C",0           ;экран шрифтов
WalName DB   "wallpap0","scr",0         ;текущий файл картинки
MusName DB   "track00 ","m",0           ;текущий файл мелодии
TxtName DB   "????????","t",0           ;текущий файл текста

;------ Процедура "случайной" загрузки мелодии ------
NextMus LD   BC,0               ;Цикл по статистике загрузки
NextML0 LD   DE,ModNumb*256+#FF
        PUSH BC
        CALL RNDCalc
        POP  BC
        LD   DE,PlaySta         ;Уже играл, или нет?
        LD   L,A
        LD   H,C
        ADD  HL,DE
        RRC  (HL)               ;#00-трэк уже играл
        JR   C,LoadMus          ;#FF-трэк еще не играл
        DJNZ NextML0
        LD   BC,ModNumb*256+#FF
        EX   DE,HL
NextML1 LD   (HL),C
        INC  HL
        DJNZ NextML1
        JR   NextMus
LoadMus LD   (HL),C             ;Фиксируем проигрывание
        LD   C,A                ;Загрузка трэка по номеру
        AND  #0F
        CALL Hex2Sym
        LD   (MusName+6),A
        LD   A,C
        DUP  4
        RRCA 
        EDUP 
        AND  #0F
        CALL Hex2Sym
        LD   (MusName+5),A
        LD   A,M_Page
        CALL Open_PG
        LD   HL,MusName
        LD   DE,(ModAdrP)
        PUSH DE
        CALL HrpRead
        POP  HL
        LD   DE,SngName
        LD   BC,30
        ADD  HL,BC
        LD   C,32
        LDIR 
        LD   C,4
        ADD  HL,BC
        LD   DE,SngComp
        LD   C,32
        LDIR 
        CALL InitMod
PlayMus LD   A,#05              ;Разрешение проигрывания
ChMFlag LD   (MusFlag),A
        EI 
        HALT 
        RET 
MuteMus LD   A,#08
        JR   ChMFlag
Hex2Sym ADD  A,"0"
        CP   "9"+1
        RET  C
        ADD  A,"A"-"9"-1
        RET 

;------ Автозагрузка следующей мелодии ------
AutoMus LD   A,M_Page
        CALL Open_PG
        LD   HL,(PosPAdr)
        LD   A,(HL)
        INC  A
        RET  NZ
        LD   HL,RegPAdr+8
        OR   (HL)
        INC  HL
        OR   (HL)
        INC  HL
        OR   (HL)
        RET  NZ
        LD   HL,IntJump
        LD   (HL),#C9
        PUSH HL
        CALL NextMus
        POP  HL
        LD   A,(MovLine)
        CP   (HL)
        LD   (HL),#C3
        RET  Z
        CALL ModePar
        JP   InitMov

;------ Процедуры обращения к разархиватору DeHrip ------
HrpRead CALL MuteMus
ReadHrp DI 
        IM   1
        CALL DeHrip
        IM   2
        EI 
        RET 

;------ Процедура обработки прерываний ------
IntProc PUSH IX
        PUSH IY
        PUSH HL
        PUSH DE
        PUSH BC
        PUSH AF
        EXX 
        EXA 
        PUSH HL
        PUSH DE
        PUSH BC
        PUSH AF
        LD   A,(Pres_PG)
        PUSH AF
        CALL CurWork
SS_Flag LD   HL,SSWorks
        CALL MovLine
        CALL PriCurs
        CALL Flash_T
        CALL SS_TEST
SSWorks LD A,M_Page
        CALL Open_PG
        CALL MuteMod
MusFlag EQU  $-2
        CALL AutoMus
        POP  AF
        CALL Open_PG
        POP  AF
        POP  BC
        POP  DE
        POP  HL
        EXA 
        EXX 
        POP  AF
        POP  BC
        POP  DE
        POP  HL
        POP  IY
        POP  IX
        EI 
        RET 

;------ Процедуры включения/выключения Screen Saver ------
SS_TEST LD   BC,SS_Time         ;Проверка на авт.включение
SS_Coun EQU  $-2
        DEC  BC
        CALL Any_Act            ;Жмет ли user кнопки?
        JR   Z,SS_NoMV
SS_SOFF LD   BC,SS_Time         ;Принудительное отключение
SS_NoMV LD   (SS_Coun),BC
        LD   A,B
        OR   C
        LD   A,#21              ;Команда LD HL,nn
        JR   NZ,SS_SetF
SS_SRUN LD   A,#C3              ;Команда JP nn
SS_SetF LD   (SS_Flag),A
        RET 

;------ Проверка воздействия на клаву и мышь ------
Any_Act CALL Any_Key
        OR   E
        RET 

;------ Определение удержания кнопок ------
Any_Key LD   A,(CurKeys)
        LD   E,A
        AND  %00110000
        LD   D,A
        XOR  A
        IN   A,(#FE)
        CPL 
        AND  %00011111
        OR   D
        RET 

;------ Проверка отпускания клавиши ------
Repper  CALL Any_Key
        JR   NZ,Repper
        RET 

;------ Процедура вычисления псевдо-случайного числа ------
RNDCalc LD   HL,#2100
Seed0   EQU  $-2
RNDRept INC  L
        LD   (Seed0),HL
        LD   A,R
        XOR  (HL)
        RRCA 
        LD   R,A
        CP   D
        JR   NC,RNDRept
        CP   E                  ;Предыдущее RND число
        JR   Z,RNDRept
        RET 

;------ Плавная очистка области экрана ------
CLSView LD   DE,#4040
        LD   A,168
ScrnCLS LD   (MAP_Adr+1),DE
        LD   C,A
        LD   B,0
        SLA  C
        RL   B
        SLA  C
        RL   B
        RRCA 
        LD   (MAP_Hei+1),A
        LD   (ATR_Hei+1),BC
        CALL ScrATTR
        LD   (ATR_Adr+1),DE
        LD   B,8
CLS_LP  PUSH BC
        CALL MAP_Adr
        POP  BC
        DJNZ CLS_LP
        RET 
MAP_Adr LD   HL,0
MAP_Hei LD   C,0
MCLS_L2 LD   B,31
MCLS_L0 AND  A
        RL   (HL)
        INC  L
        DJNZ MCLS_L0
        AND  A
        RL   (HL)
        INC  H
        LD   B,31
MCLS_L1 AND  A
        RR   (HL)
        DEC  L
        DJNZ MCLS_L1
        AND  A
        RR   (HL)
        CALL Down_HL
        DEC  C
        JR   NZ,MCLS_L2
ATR_Adr LD   HL,#5840
ATR_Hei LD   BC,#02A0
        LD   DE,#0801
        HALT 
ACLS_L0 LD   A,(HL)
        AND  %00111111
        CP   D
        JR   C,ACLS_C1
        SUB  D
ACLS_C1 SUB  E
        JR   C,ACLS_C0
        LD   (HL),A
ACLS_C0 INC  HL
        DEC  BC
        LD   A,B
        OR   C
        JR   NZ,ACLS_L0
        RET 

;------ Загрузка файлов статьи и запуск просмотрщика ------
ReadTXT CP   #FF
LastTXT EQU  $-1
        JR   Z,NotLoad
        LD   (LastTXT),A
        LD   HL,TxtDATA
        LD   BC,TxtDLen
        CPIR 
        RET  NZ
        LD   DE,TxtName
        LD   BC,8
        LDIR 
        LD   DE,TxtHead
        LD   C,20
        LDIR 
        LD   DE,TextAdr
        LD   A,T_Page
        LD   B,"t"
        CALL BlockRD
        CALL LoadAdd
        LD   A,S_Page
        LD   B,"s"
        CALL RDBlock
        CALL NextMus
NotLoad CALL FreezeS
        LD   IX,ViewWIN
        JP   OpenWin
LoadAdd LD   HL,AddLoad
        LD   (HL),#3E
        PUSH HL
        CALL AddLoad
        POP  HL
        RET  NC
        LD   (HL),#C9
        RET 
AddLoad LD   A,A_Page
        LD   B,"a"

;------ Загрузка одного файла статьи ------
RDBlock LD   DE,PageAdr
BlockRD CALL Open_PG
        LD   A,B
        LD   (TxtName+8),A
        LD   HL,TxtName
        JP   HrpRead

;====== Вектор и подпрограммы окна виевера =====================
ViewWIN DB   00,00,22,32
        DB   %00000000,%00000000
        DB   #20,#80
        DW   ViewOBJ
        DW   ViewCYK
        DW   ViewOPN
        DW   ViewCLS
TxtHead DB   "3BIT E-ZINE System 2",tend
ViewOBJ DB   #81,06,-2,20,02,02,%01000110,#00   ;BUTT EXIT
        DB   #82,05,-2,22,02,02,%01000110,#00   ;BUTT SERVICE
        DB   #03,04,-2,24,02,02,%01000110,#00   ;BUTT PAGE UP
        DB   #03,03,-2,26,02,02,%01000110,#00   ;BUTT PAGE DOWN
        DB   #03,02,-2,28,02,02,%01000110,#00   ;BUTT LINE UP
        DB   #03,01,-2,30,02,02,%01000110,#00   ;BUTT LINE DOWN
        DB   #04,04,00,00,10,06,%00000000,#82   ;PAGE UP
        DB   #04,03,10,00,10,06,%00000000,#83   ;PAGE DOWN
        DB   #04,02,00,06,10,20,%00000000,#85   ;LINE UP
        DB   #04,01,10,06,10,20,%00000000,#84   ;LINE DOWN
        DB   #04,04,00,26,10,06,%00000000,#82   ;PAGE UP
        DB   #04,03,10,26,10,06,%00000000,#83   ;PAGE DOWN
        DB   #87,01,20,00,01,32,%00000000,#81   ;LINE DOWN AUTO
        DB   #05,00,-2,00,02,19,%00000000,#80   ;SCREEN SAVER
        DB   #86,00,21,31,01,01,%00000000,#80   ;SYSTEM INFO
        DB   tend
        DW   NotUsed                            ;00
        DW   ExitKey                            ;01
        DW   OpnMenu                            ;02
        DW   KeyMove                            ;03
        DW   ScrMove                            ;04
        DW   SS_Work                            ;05
        DW   OpnSyst                            ;06
        DW   Auto_LD
OpnMenu LD   IX,MenuWIN
        JP   OpenWin
OpnSyst LD   IX,SystWIN
        JP   OpenWin

;====== Вспомагательные процедуры окна виевера =================
;------ Дополнительная настройка просмотрщика ------
ViewOPN LD   A,20
        LD   (FlashSZ+1),A
        PUSH AF
        LD   A,(PG_Flag)
        AND  A
        JR   Z,HdFL_ON
        XOR  A
        LD   (Flash_C),A
HdFL_ON POP  AF
        RET  C
        LD   HL,(Curs_YX)
        LD   (Save_YX),HL
        LD   (CenHdWH+1),A
        LD   A,(CenHdPX)
        SUB  6*16/2
        CALL CenHdSE
        LD   BC,#063E
PR_AllB PUSH BC
        LD   (Butt_UP),BC
        CALL Butt_UP
        POP  BC
        DJNZ PR_AllB
        CALL SChange
        CALL ModePar
        CALL VInstal
        LD   A,(G_V_Col)
        JP   PR_Page

;------ Выбор параметров листалки по текущему режиму ------
ModePar LD   A,(PG_Flag)
        AND  A
        LD   HL,Service
        LD   DE,HD_ATTR
        RET  Z
        LD   HL,EZineNO
        LD   DE,HD_STAT
        RET 

;------ Цвет заголовка и текст строки для режима 0 ------
HD_ATTR DEFS 20,%01000111
        DUP  06
        DB   %00000111,%01000111
        EDUP
        DEFS 20,%00000101
        DUP  06
        DB   %00000101,%01000101
        EDUP
Service DB   "Музыка:"
SngName DS   32+1," "
        DB   "Композитор:"
SngComp DS   32+1," "
        DB   "Управление:QAOPSp, Sinclair Left/Right, Kempston "
        DB   "Joystick/Mouse - управление стрелкой, Cursor Keys"
        DB   "/C/M/E - управление вьювером. (c) R.S.M 2005   ",0

;------ Цвет заголовка и текст строки для режима 1 ------
HD_STAT DEFS 20,%01000010
        DUP  06
        DB   %00000011,%01000011
        EDUP
        DEFS 20,%01000010
        DUP  06
        DB   %00000011,%01000011
        EDUP
EZineNO DB   " 3BIT #2 R.S.M 2005 ",0

;------ Процедура выхода из просмотрщика ------
ViewCLS LD   HL,0
Save_YX EQU  $-2
        LD   (Curs_YX),HL
        CALL CLSView
        JP   MovLnOF

;====== Управление виевером гарячими кнопками ==================
;------ Подпрограмма листания клавиатурой ------
ViewCYK LD   A,(CurNumb)        ;автоубирание стрелки с текста
        AND  A
        JR   Z,VCYK_CX
        HALT 
        CALL Any_Act
        CALL NZ,PutCurs
        LD   A,TimeCon
        JR   NZ,C_SetVL
        LD   A,TimeCon
C_VTime EQU  $-1
        DEC  A
        JP   M,VCYK_CX
        CALL Z,DelCurs
C_SetVL LD   (C_VTime),A
VCYK_CX CALL Rd_Curs            ;обработка как в 3Bit#01
        XOR  A
        ADD  A,C
        RET  Z
        CALL DelCurs
        RRA 
        CALL C,MoLn_DW
        RRA 
        CALL C,MoLn_UP
        RRA 
        CALL C,MoPg_DW
        RRA 
        CALL C,MoPg_UP
        RRA 
        JP   C,PrevWin
        RRA 
        CALL C,Chg_INK
        RRA 
        CALL C,Chg_MUS
        JP   PutCurs

;------ Чтение управляющих клавиш ------
Rd_Curs LD   C,0
        LD   A,#7F              ;
        IN   A,(#FE)            ;клавиша "M"
        BIT  2,A                ;
        JR   NZ,Rd_CurX
        SET  6,C
Rd_CurX LD   A,#FB              ;
        IN   A,(#FE)            ;клавиша "E"
        BIT  2,A                ;
        JR   NZ,Rd_Cur0
        SET  4,C
Rd_Cur0 LD   A,#FE              ;
        IN   A,(#FE)            ;клавиша "C"
        BIT  3,A                ;
        JR   NZ,Rd_Cur1
        SET  5,C
Rd_Cur1 RRA 
        RET  C
        LD   A,#EF              ;
        IN   A,(#FE)            ;клавиша "8"
        RRA                     ;
        RRA                     ;
        RRA                     ;
        JR   C,Rd_Cur2
        SET  2,C
Rd_Cur2 RRA                     ;клавиша "7"
        JR   C,Rd_Cur3
        SET  1,C
Rd_Cur3 RRA                     ;клавиша "6"
        JR   C,Rd_Cur4
        SET  0,C
Rd_Cur4 LD   A,#F7              ;
        IN   A,(#FE)            ;клавиша "5"
        BIT  4,A                ;
        RET  NZ
        SET  3,C
        RET 

;------ Смена глобального цвета текста ------
Chg_INK LD   A,(G_V_Col)
        INC  A
        AND  %00000011
        OR   %00000100
        CALL PR_Page
        JP   Repper

;------ Автоматическая смена музыки ------
Chg_MUS LD   HL,MusFlag
        LD   A,#08
        CP   (HL)
        LD   (HL),A
        CALL Z,MusNext
        JP   Repper

;------ Смена мелодии и имени в строке ------
MusNext CALL NextMus
        CALL ModePar
        RET  NZ
        JP   InitMov

;====== Управление виевером при помощи мыши ====================
;------ Процедура запуска скринсейвера ------
SS_Work CALL SS_SRUN
        CALL ScrSave
        JP   SS_SOFF

;------ цедура выхода из просмотрщика ------
ExitKey CALL Butt_DW
        JP   PrevWin

;------ Скролл текста графическими кнопками ------
KeyMove LD   HL,(Curs_YX)
        PUSH HL
        PUSH AF
        CALL Butt_DW
        POP  AF
        DEC  A
        CALL Z,MoLn_DW
        DEC  A
        CALL Z,MoLn_UP
        DEC  A
        CALL Z,MoPg_DW
        DEC  A
        CALL Z,MoPg_UP
        CALL Butt_UP
KeyMLab POP  HL
        LD   (Curs_YX),HL
        RET 

;------ Автоскролл текста вниз (SS=OFF,Cur=NOTHIDE) -----
Auto_LD CALL ScrMove
        LD   A,TimeCon
        LD   (C_VTime),A
        JP   SS_SOFF

;------ Скролл текста областями скролирования ------
ScrMove LD   HL,(Curs_YX)
        PUSH HL
        DEC  A
        CALL Z,MoLn_DW
        DEC  A
        CALL Z,MoLn_UP
        DEC  A
        CALL Z,MoPg_DW
        DEC  A
        CALL Z,MoPg_UP
        JR   KeyMLab

;------ Процедуры циклического скролирования ------
MoPg_UP CALL Page_UP
        CALL Any_Key
        JR   NZ,MoPg_UP
        RET 
MoPg_DW CALL Page_DW
        CALL Any_Key
        JR   NZ,MoPg_DW
        RET 
MoLn_UP CALL Line_UP
        CALL Any_Key
        JR   NZ,MoLn_UP
        RET 
MoLn_DW CALL Line_DW
        CALL Any_Key
        JR   NZ,MoLn_DW
        RET 

;------ Печать нажатой кнопки ------
Butt_DW LD   (Butt_UP+1),A
        CALL FindPic
        LD   (DE),A
        INC  E
        LD   (DE),A
        DEC  E
        INC  D
        LD   B,16-1
        JR   Butt_PR

;------ Печать отжатой кнопки ------
Butt_UP LD   A,0
        CALL FindPic
        LD   B,16
Butt_PR CALL SysPage
Butt_L0 LD   A,(HL)
        LD   (DE),A
        INC  HL
        INC  E
        LD   A,(HL)
        LD   (DE),A
        INC  HL
        DEC  E
        CALL Down_DE
        DJNZ Butt_L0
        RET 

;------ Поиск спрайта кнопки и ее адреса в экране ---
;IN:  A-номер кнопки (0-6)
FindPic LD   HL,Buttons
        LD   DE,#401E
        LD   BC,32
FPic_LP DEC  A
        RET  Z
        ADD  HL,BC
        DEC  E
        DEC  E
        JR   FPic_LP

;====== Другие подокна просмотрщика ============================
;------ Параметры окна "Сервис" ------
MenuWIN DB   03,07,05,23
        DB   %01000101,%01000001
        DB   #00,#00
        DW   MenuOBJ
        DW   NotUsed
        DW   MenuOPN
        DW   Butt_UP
        DB   "Сервис",tend
MenuOPN LD   A,5
        CALL Butt_DW
        LD   HL,MenuTXT
        JP   PriMenu
MenuTXT DB   attr,%00000111
        DB   "Другой режим листалки",LF
        DB   "Сменить цвет текста",LF
        DB   "Следующая мелодия",LF
        DB   tend
MenuOBJ DB   01,00,00,00,01,21,%01000111,#00
        DB   02,00,01,00,01,21,%01000111,#00
        DB   03,00,02,00,01,21,%01000111,#00
        DB   tend
        DW   NotUsed
        DW   VIEWChg
        DW   INK_Chg
        DW   MusNext

VIEWChg LD   A,(PG_Flag)
        CPL 
        LD   (PG_Flag),A
        CALL ModePar
        CALL VSetMod
        JP   PrevWin

INK_Chg CALL PrevWin
        CALL Chg_INK
        JP   OpnMenu

;------ Параметры окна "Info" ------
SystWIN DB   08,05,07,22
        DB   %00111011,%01001110
        DB   #01,#81
        DW   EmpObjT
        DW   NotUsed
        DW   SystOPN
        DW   NotUsed
        DB   "System info",tend

SystOPN LD   DE,SystTXT+31
        LD   HL,TxtName
        LD   BC,8
        LDIR 
        LD   DE,SystTXT+51
        LD   HL,MusName
        LD   C,8
        LDIR 
        LD   DE,SystTXT+11
        LD   HL,MDNames
        LD   A,(PG_Flag)
        AND  %00001000
        LD   C,A
        ADD  HL,BC
        LD   C,8
        LDIR 
        LD   HL,SystTXT
        JP   PriMenu

SystTXT DB   01,"View mode:????????",LF
        DB   01,"Text file:????????",LF
        DB   01,"Song file:????????",LF
        DB   LF,#10,%01001111
        DB   "Shell by Dr.Lion/RSM",tend
MDNames DB   "Animated","Standart"

        INCLUDE "DeHripV1.asm"
        INCLUDE "mWinData.asm"
        INCLUDE "mWindows.asm"
        INCLUDE "RSMMous1.asm"
        INCLUDE "mCursors.asm"
        INCLUDE "mScrSave.asm"
        INCLUDE "RSMView3.asm"
DB_FNT  INCBIN  "DoublFnt.C",0,#B00
;2026 edition: Alasm собирает в память, и бинарные блоки после
;ORG DB_FNT+#B00 ложились поверх элементов шрифта. sjasmplus
;пишет файл подряд, поэтому шрифт включён двумя частями.
        DISP    FONTdb+#B00
Buttons INCBIN  "Buttons.C"
SSprite INCBIN  "SSprite.C"
WindSPR INCBIN  "MenuBord.C"
Win_LUP EQU     WindSPR
Win_RUP EQU     Win_LUP+(3*3*8)
Win_LDW EQU     Win_RUP+(3*3*8)
Win_RDW EQU     Win_LDW+(3*3*8)
Win_SLF EQU     Win_RDW+(3*3*8)
Win_SRG EQU     Win_SLF+8
Win_SUP EQU     Win_SRG+8
Win_SDW EQU     Win_SUP+8
        DISPLAY "ADD Data Len:",$-Buttons
        ENT 
;2026 edition: остаток шрифта
        INCBIN  "DoublFnt.C",$-DB_FNT
        DISPLAY "Start:",BEGIN," Lenght:",$-BEGIN
;Alasm: адрес запуска (ORG BEGIN), в sjasmplus не нужен

