;Исходник mMAIN!.H с диска "3BiT" #01 (sources/found/), переведён в синтаксис sjasmplus.
;Редактирован: 28.12.2004

        ORG  #6000

;------ Некоторые системные определения ------
PageAdr EQU  #C000
InitMod EQU  PageAdr+0
PlayMod EQU  PageAdr+5
MuteMod EQU  PageAdr+8
ModAdrP EQU  PageAdr+1
ModNumb EQU  32
SS_Time EQU  2*60*50

;------ Процедура начального запуска журнала ------
E_ZINE  DI 
        LD   HL,#5E00
        LD   SP,HL
        LD   BC,257
        LD   A,H
        LD   I,A
        INC  A
        CALL FillMem
        LD   A,#C3
        LD   HL,IntProc
        LD   (#5F5F),A
        LD   (#5F60),HL
        LD   HL,#4000
        PUSH HL
        LD   BC,6912
        PUSH BC
        XOR  A
        OUT  (#FE),A
        CALL FillMem
        LD   HL,HrpName
        CALL OpenHrp
        LD   A,M_Page
        CALL Refr_PG
        LD   HL,PT3Name
        LD   DE,PageAdr
        CALL HrpRead
        LD   A,X_Page
        CALL Open_PG
        LD   HL,FntName
        LD   DE,X_Base
        CALL HrpRead
        CALL M_Intro            ;;;;
        LD   A,B_Page
        CALL Open_PG
        LD   DE,#04FF
        CALL RNDCalc
        ADD  A,"0"
        LD   (WalName+7),A
        LD   HL,WalName
        LD   DE,#4000
        CALL HrpRead
        CALL NextMus
        LD   HL,CurSTab
        LD   A,10
        CALL CurInit
        LD   B,50
FstWait LD   DE,#10FF
        CALL RNDCalc
        HALT 
        DJNZ FstWait
        INC  A
        LD   IX,MainWIN
        LD   (IX+1),A
        LD   HL,PageAdr
        JP   Windows

;------ Процедура "случайной" загрузки мелодии ------
NextMus LD   DE,ModNumb*256+#FF ;Вычисление номера мелодии
        CALL RNDCalc
LoadMus LD   (NextMus+1),A
        LD   C,A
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
        LD   A,#08
        CALL ChMFlag
        LD   A,M_Page           ;Загрузка музыкального модуля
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
        LD   DE,SngComp
        LD   C,4
        ADD  HL,BC
        LD   C,32
        LDIR 
PlayMus CALL InitMod
        LD   A,#05              ;Разрешение проигрывания
ChMFlag LD   (MusFlag),A
        EI 
        HALT 
        RET 
Hex2Sym ADD  A,"0"
        CP   "9"+1
        RET  C
        ADD  A,"A"-"9"-1
        RET 

;------ Процедура отключения звука ------
MuteMus LD   A,#08
        LD   (MusFlag),A
        HALT 
        RET 

;------ Рабочие имена файлов журнала ------
HrpName DB   "3bitdata","hrp",0         ;имя архива данных
PT3Name DB   "PT3Play!","C",0           ;проигрыватель
FntName DB   "FntNabor","C",0           ;экран шрифтов
WalName DB   "wallpap0","scr",0         ;текущий файл картинки
MusName DB   "music00 ","m",0           ;текущий файл мелодии
TxtName DB   "????????","t",0           ;текущий файл текста

;------ Процедуры обращения к разархиватору DeHrip ------
HrpRead DI 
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
SSWorks LD   A,M_Page
        CALL Open_PG
        CALL MuteMod
MusFlag EQU  $-2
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
CLSView LD   HL,#5840
        LD   DE,#02A0
ScrnCLS LD   B,8
ECLS_L1 HALT 
        HALT 
        HALT 
        PUSH HL
        PUSH DE
ECLS_L0 LD   A,(HL)
        AND  #07
        DEC  A
        JP   M,ECLS_C0
        LD   (HL),A
ECLS_C0 INC  HL
        DEC  DE
        LD   A,D
        OR   E
        JR   NZ,ECLS_L0
        POP  DE
        POP  HL
        DJNZ ECLS_L1
        RET 

;------ Вектор и подпрограммы окна просмотра ------
ViewWIN DB   00,00,22,32
        DB   %00000000,%00000000
        DB   #20,#80
        DW   ViewOBJ
        DW   ViewCYK
        DW   ViewOPN
        DW   ViewCLS
TxtHead DB   "3BIT E-ZINE System 1",tend
ViewOBJ DB   01,06,-2,20,02,02,%01000101,#00    ;EXIT
        DB   02,00,-2,22,02,02,%01000101,#00    ;SAVE SCREEN
        DB   03,04,-2,24,02,02,%01000101,#00    ;PAGE UP
        DB   03,03,-2,26,02,02,%01000101,#00    ;PAGE DOWN
        DB   03,02,-2,28,02,02,%01000101,#00    ;LINE UP
        DB   03,01,-2,30,02,02,%01000101,#00    ;LINE DOWN
        DB   04,04,00,00,10,06,%00000000,#81    ;PAGE UP
        DB   04,03,10,00,11,06,%00000000,#82    ;PAGE DOWN
        DB   04,02,00,06,10,20,%00000000,#84    ;LINE UP
        DB   04,01,10,06,11,20,%00000000,#83    ;LINE DOWN
        DB   04,04,00,26,10,06,%00000000,#81    ;PAGE UP
        DB   04,03,10,26,11,06,%00000000,#82    ;PAGE DOWN
        DB   05,00,-2,00,02,20,%00000000,#80    ;SCREEN SAVER
        DB   06,00,21,31,01,01,%00000000,#80    ;SYSTEM INFO
        DB   tend
        DW   NotUsed                            ;00
        DW   ExitKey                            ;01
        DW   OpnMenu                            ;02
        DW   KeyMove                            ;03
        DW   ScrMove                            ;04
        DW   SS_Work                            ;05
        DW   OpnSyst                            ;06
OpnMenu LD   IX,MenuWIN
        JP   OpenWin
OpnSyst LD   IX,SystWIN
        JP   OpenWin

;------ Дополнительная настройка просмотрщика ------
ViewOPN LD   A,20
        LD   (FlashSZ+1),A
        RET  C
        LD   HL,HD_ATTR
        LD   DE,#5800
        LD   BC,2*32
        LDIR 
        LD   A,6
PR_AllB PUSH AF
        CALL Butt_UP
        POP  AF
        DEC  A
        JR   NZ,PR_AllB
        CALL SChange
        LD   HL,Service
        CALL VInstal
        LD   A,(G_V_Col)
        JP   PR_Page

;------ Атрибуты 2-х верхних строк листалки ------
HD_ATTR DEFS 20,%01000111
        DUP  06
        DB   %00000101,%01000101
        EDUP
        DEFS 20,%00000101
        DUP  06
        DB   %00000101,%01000101
        EDUP

;------ Текст бегущей строчки ------
Service DB   "Музыка:"
SngName DS   32+1," "
        DB   "Композитор:"
SngComp DS   32+1," "
        DB   "Управление:QAOPSp, Sinclair Left/Right, Kempston "
        DB   "Joystick/Mouse - управление стрелкой, Cursor Keys"
        DB   "/C/M/E - управление вьювером. (c) R.S.M 2005   ",0

;------ Процедура выхода из просмотрщика ------
ViewCLS CALL CLSView
        JP   MovLnOF
ExitKey CALL Butt_DW
        JP   PrevWin

;------ Процедура запуска скринсейвера ------
SS_Work CALL SS_SRUN
        CALL ScrSave
        JP   SS_SOFF

;------ Подпрограмма листания клавиатурой ------
ViewCYK CALL Rd_Curs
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

;------ Автоматическая смена нузыки ------
Chg_MUS LD   HL,MusFlag
        LD   A,#08
        CP   (HL)
        LD   (HL),A
        CALL Z,NextMus
        JP   Repper

;------ Скролл текста графическими кнопками ------
KeyMove LD   HL,(Curs_YX)
        PUSH HL
        PUSH AF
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
        POP  AF
        CALL Butt_UP
KeyMLab POP  HL
        LD   (Curs_YX),HL
        RET 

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
Butt_DW CALL FindPic
        LD   (DE),A
        INC  E
        LD   (DE),A
        DEC  E
        INC  D
        LD   B,16-1
        JR   Butt_L0

;------ Печать отжатой кнопки ------
Butt_UP CALL FindPic
        LD   B,16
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
        AND  A
        RET 

;------ Поиск спрайта кнопки и ее адреса в экране ---
;IN:  A-номер кнопки (0-4)
FindPic LD   HL,Buttons
        LD   DE,#401E
        LD   BC,32
FPic_LP DEC  A
        RET  Z
        ADD  HL,BC
        DEC  E
        DEC  E
        JR   FPic_LP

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
        ;LD  A,M_Page
        ;CALL Open_PG
        ;CALL MuteMod
         CALL MuteMus
        LD   DE,TextAdr
        LD   A,T_Page
        LD   B,"t"
        CALL BlockRD
        LD   A,A_Page
        LD   B,"a"
        CALL RDBlock
        LD   A,S_Page
        LD   B,"s"
        CALL RDBlock
        CALL NextMus
NotLoad CALL FreezeS
        LD   IX,ViewWIN
        JP   OpenWin

;------ Загрузка одного файла статьи ------
RDBlock LD   DE,PageAdr
BlockRD CALL Open_PG
        LD   A,B
        LD   (TxtName+8),A
        LD   HL,TxtName
        JP   HrpRead

;------ Параметры окна "Сервис" ------
MenuWIN DB   03,07,05,23
        DB   %01000100,%01000101
        DB   #00,#00
        DW   MenuOBJ
        DW   NotUsed
        DW   MenuOPN
        DW   NotUsed
        DB   7,"Сервис",tend
MenuOPN LD   HL,MenuTXT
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
        DW   NEXTMus

VIEWChg LD   A,(PG_Flag)
        CPL 
        LD   (PG_Flag),A
        JP   PrevWin

INK_Chg CALL PrevWin
        CALL Chg_INK
        JP   OpnMenu

NEXTMus LD   A,(NextMus+1)
        INC  A
        CP   ModNumb
        JR   C,NextML0
        XOR  A
NextML0 LD   (NextMus+1),A
        JP   LoadMus

;------ Параметры окна "Info" ------
SystWIN DB   08,06,04,20
        DB   %00111001,%01000110
        DB   #21,#81
        DW   EmpObjT
        DW   NotUsed
        DW   SystOPN
        DW   NotUsed
        DB   "System info",tend

SystOPN LD   HL,TxtName
        LD   DE,SystTXT+10
        LD   BC,8
        LDIR 
        LD   HL,MusName
        LD   DE,SystTXT+29
        LD   C,8
        LDIR 
        LD   HL,SystTXT
        JP   PriMenu

SystTXT DB   "Text file:????????",LF
        DB   "Song file:????????",tend

        INCLUDE "DeHripV1.asm"
        INCLUDE "mWinData.asm"
        INCLUDE "mWindows.asm"
        INCLUDE "RSMMous1.asm"
        INCLUDE "mCursors.asm"
        INCLUDE "mScrSave.asm"
        INCLUDE "RSMView2.asm"
Buttons INCBIN  "Buttons.C"
        INCLUDE "mIntro.asm"

        DISPLAY "Start:",E_ZINE," Lenght:",$-E_ZINE

;Alasm: адрес запуска (ORG E_ZINE), в sjasmplus не нужен

