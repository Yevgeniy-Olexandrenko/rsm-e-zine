;------ Рабочие определения кодов и адресов ------
LF      EQU  #0D
attr    EQU  #10
tend    EQU  #00
EmpObjT DB   tend
        DW   NotUsed
NotUsed EQU  #0000

;------ Таблица описателей названий и файлов статей ------
TxtDATA DB   01,"intervu0","Desalex/XPJ",tend
        DB   02,"xzone0  ","Халява FOREVER!!!",tend
        DB   03,"sisadmin","Сисадминов день",tend
        DB   04,"design  ","Дизайн исходников",tend
        DB   05,"printsym","Symbols print...",tend
        DB   06,"anekdot ","Анекдотики :)",tend
        DB   07,"pt_play ","Могучий коротышка",tend
        DB   08,"car     ","Машина",tend
        DB   09,"konkurs ","Конкурс от P7S",tend
        DB   10,"dune    ","Dune на Speccy",tend
        DB   11,"intervu1","Asman",tend
        DB   12,"random  ","Random/CC'04",tend
        DB   13,"arhivar ","Последняя авантюра",tend
        DB   14,"wolf    ","Wolfenstein",tend
        DB   15,"pcnews  ","Новости PC мира",tend
        DB   16,"spextrem","Украинское Party",tend
        DB   17,"icoder  ","Концепция совершенства",tend
        DB   18,"gasman  ","Gasman/CC'04",tend
        DB   19,"viznut  ","Viznut/CC'04",tend
        DB   20,"gsayemul","Новая роль GS",tend
TxtDLen EQU  $-TxtDATA

;------ Вектор окна "Содержание" ------
MainWIN DB   05,02,15,14
        DB   %01000110,%01000001
        DB   #00,#00
        DW   MainOBJ
        DW   NotUsed
        DW   MainOPN
        DW   NotUsed
        DB   1,"Содержание",tend
MainMNU DB   attr,%00000111
        DB   "От редакции",LF
        DB   "Новости ZX",LF
        DB   "Программинг",LF
        DB   "Hacker Zone!",LF
        DB   "Перспектива",LF
        DB   "Рабочий стол",LF
        DB   "Игромания",LF
        DB   "Есть мнение",LF
        DB   "HardWare",LF
        DB   "Веселуха",LF
        DB   "Иной мир",LF
        DB   "Разное",LF
        DB   "В приложении",LF
        DB   tend
MainOBJ ;DB  00,00,00,00,01,12,%01000111,0
        ;DB  01,00,01,00,01,12,%01000111,0
        DB   03,00,02,00,01,12,%01000111,0
        DB   01,02,03,00,01,12,%01000111,0
        DB   01,10,04,00,01,12,%01000111,0
        DB   06,00,05,00,01,12,%01000111,0
        DB   05,00,06,00,01,12,%01000111,0
        ;DB  00,00,07,00,01,12,%01000111,0
        ;DB  00,00,08,00,01,12,%01000111,0
        DB   04,00,09,00,01,12,%01000111,0
        DB   01,15,10,00,01,12,%01000111,0
        DB   02,00,11,00,01,12,%01000111,0
        ;DB  00,00,12,00,01,12,%01000111,0
        DB   tend
        DW   NotUsed
        DW   ReadTXT
        DW   OpnRazn
        DW   OpnCOD
        DW   OpnUmor
        DW   OpnGame
        DW   OpnStol

MainOPN LD   HL,MainMNU
        JP   PriMenu

OpnRazn LD   IX,RaznWIN
        JP   OpenWin
OpnCOD  LD   IX,CODWIN
        JP   OpenWin
OpnUmor LD   IX,UmorWIN
        JP   OpenWin
OpnGame LD   IX,GameWIN
        JP   OpenWin
OpnStol LD   IX,StolWIN
        JP   OpenWin

;------ Вектор окна "Рабочий стол" ------
StolWIN DB   10,04,4,24
        DB   %01000011,%01000010
        DB   #00,#00
        DW   StolOBJ
        DW   NotUsed
        DW   StolOPN
        DW   NotUsed
        DB   5,"Рабочий стол",tend
StolMNU DB   attr,%00000111
        DB   "Pro Tracker 3.x Finder",LF
        DB   "General Sound AY Emul",LF
        DB   tend
StolOBJ ;DB  01,13,00,00,01,22,%01000111,0
        DB   01,20,01,00,01,22,%01000111,0
        DB   tend
        DW   NotUsed
        DW   ReadTXT
StolOPN LD   HL,StolMNU
        JP   PriMenu

;------ Вектор окна "Игромания" ------
GameWIN DB   11,08,4,13
        DB   %01000011,%01000100
        DB   #00,#00
        DW   GameOBJ
        DW   NotUsed
        DW   GameOPN
        DW   NotUsed
        DB   1,"Игромания",tend
GameMNU DB   attr,%00000111
        DB   "Архивариус",LF
        DB   "WOLF",LF
        DB   tend
GameOBJ DB   01,13,00,00,01,11,%01000111,0
        DB   01,14,01,00,01,11,%01000111,0
        DB   tend
        DW   NotUsed
        DW   ReadTXT
GameOPN LD   HL,GameMNU
        JP   PriMenu

;------ Вектор окна "Разное" ------
RaznWIN DB   14,03,5,16
        DB   %01000011,%01000100
        DB   #00,#00
        DW   RaznOBJ
        DW   NotUsed
        DW   RaznOPN
        DW   NotUsed
        DB   4,"Разное",tend
RaznMNU DB   attr,%00000111
        DB   "Конкурс от P7S",LF
        DB   "SpeXtream'04",LF
        DB   "Интервью",LF
        DB   tend
RaznOBJ DB   01,09,00,00,01,14,%01000111,0
        DB   01,16,01,00,01,14,%01000111,0
        DB   02,00,02,00,01,14,%01000111,0
        DB   tend
        DW   NotUsed
        DW   ReadTXT
        DW   OpnInte
RaznOPN LD   HL,RaznMNU
        JP   PriMenu
OpnInte LD   IX,InteWIN
        JP   OpenWin

;------ Вектор окна "интервью" ------
InteWIN DB   13,07,7,14
        DB   %01000110,%01000101
        DB   #00,#00
        DW   InteOBJ
        DW   NotUsed
        DW   InteOPN
        DW   NotUsed
        DB   2,"Интервью",tend

InteOPN LD   HL,InteMNU
        JP   PriMenu

InteMNU DB   attr,%00000111
        DB   "Random/CC'04",LF
        DB   "Viznut/CC'04",LF
        DB   "Gasman/CC'04",LF
        DB   "Desalex/XPJ",LF
        DB   "Asman",LF
        DB   tend

InteOBJ DB   01,12,00,00,01,12,%01000111,0
        DB   01,19,01,00,01,12,%01000111,0
        DB   01,18,02,00,01,12,%01000111,0
        DB   01,01,03,00,01,12,%01000111,0
        DB   01,11,04,00,01,12,%01000111,0
        DB   tend

        DW   NotUsed
        DW   ReadTXT


;------ Вектор окна "программинг" ------
CODWIN  DB   7,01,7,23
        DB   %01000011,%01000110
        DB   #00,#00
        DW   CODOBJ
        DW   NotUsed
        DW   CODOPN
        DW   NotUsed
        DB   2,"Программирование",tend
CODMNU  DB   attr,%00000111
        DB   "Сборник кодов",LF
        DB   "Все о печати символов",LF
        DB   "Могучий коротышка",LF
        DB   "Дизайн исходников",LF
        DB   "Истинный кодер",LF
        DB   tend
CODOBJ  DB   01,20,00,00,01,21,%01000111,0      ;CHANGE!
        DB   01,05,01,00,01,21,%01000111,0
        DB   01,07,02,00,01,21,%01000111,0
        DB   01,04,03,00,01,21,%01000111,0
        DB   01,17,04,00,01,21,%01000111,0
        DB   tend
        DW   NotUsed
        DW   ReadTXT
CODOPN  LD   HL,CODMNU
        JP   PriMenu

;------ Вектор окна "Веселуха" ------
UmorWIN DB   12,05,5,16
        DB   %01000110,%01000101
        DB   #00,#00
        DW   UmorOBJ
        DW   NotUsed
        DW   UmorOPN
        DW   NotUsed
        DB   1,"Протащись!!!",tend
UmorMNU DB   attr,%00000111
        DB   "Тридцатое июля",LF
        DB   "Анекдоты",LF
        DB   "Машина",LF
        DB   tend
UmorOBJ DB   01,03,00,00,01,14,%01000111,0
        DB   01,06,01,00,01,14,%01000111,0
        DB   01,08,02,00,01,14,%01000111,0
        DB   tend
        DW   NotUsed
        DW   ReadTXT
UmorOPN LD   HL,UmorMNU
        JP   PriMenu


