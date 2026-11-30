;Восстановлен до версии с диска "3BiT" #01 (2005): таблица статей,
;окна и меню переписаны по данным с диска.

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
        DB   05,"printsym","Print symbols...",tend
        DB   06,"anekdot ","Анекдотики :)",tend
        DB   07,"pt_play ","Могучий коротышка",tend
        DB   08,"car     ","Машина",tend
        DB   09,"konkurs ","Конкурс от P7S",tend
        DB   10,"dune    ","Dune на Speccy",tend
        DB   11,"intervu1","Asman",tend
        DB   12,"random  ","Random/CC'04",tend
        DB   13,"arhivar ","Последняя авантюра",tend
        DB   14,"wolf    ","Wolfenstein 2004",tend
        DB   15,"pcnews  ","Новости PC мира",tend
        DB   16,"spextrem","Украинское Party",tend
        DB   17,"icoder  ","Совершенство кодинга",tend
        DB   18,"gasman  ","Gasman/CC'04",tend
        DB   19,"viznut  ","Viznut/CC'04",tend
        DB   20,"gsayemul","Новая роль GS",tend
        DB   21,"mnenie  ","Есть мнение",tend
        DB   22,"coding  ","Кодинг...",tend
        DB   23,"rabstol ","Конвертер графики",tend
        DB   24,"hardware","Опять CMOS часы",tend
        DB   25,"otredakt","От нас, любимых",tend
        DB   26,"axor41  ","Контроллеры В.Н.И.",tend
        DB   27,"reklama ","Реклама",tend
        DB   28,"credits ","Авторы проэкта",tend
        DB   29,"gamemak1","Игроделье",tend
        DB   30,"starosti","Старости",tend
        DB   31,"mail    ","Финальная переписка",tend
        DB   #B0,"ptfinder","PT 3.x Mod Finder",tend
        DB   #B1,"gsprog  ","Программирование GS",tend
        DB   #B2,"news    ","Speccy новости",tend
TxtDLen EQU  $-TxtDATA

;------ Вектор окна "Содержание" ------
MainWIN DB   04,02,14,14
        DB   %01000110,%01000001
        DB   #00,#00
        DW   MainOBJ
        DW   NotUsed
        DW   MainOPN
        DW   NotUsed
        DB   1,"Содержание",tend
MainOPN LD   HL,MainMNU
        JP   PriMenu
MainMNU DB   attr,%00000111
        DB   "От редакции",LF
        DB   "Speccy News",LF
        DB   "Программинг",LF
        DB   "Hacker Zone",LF
        DB   "Перспектива",LF
        DB   "Есть мнение",LF
        DB   "Work Table",LF
        DB   "Игромания",LF
        DB   "Железячки",LF
        DB   "Веселуха",LF
        DB   "Иной мир",LF
        DB   "Разное",LF
        DB   tend
MainOBJ DB   08,00,00,00,01,12,%11000111,0
        DB   01,#B2,01,00,01,12,%01000111,0
        DB   03,00,02,00,01,12,%11000111,0
        DB   01,02,03,00,01,12,%01000111,0
        DB   01,10,04,00,01,12,%01000111,0
        DB   01,21,05,00,01,12,%01000111,0
        DB   06,00,06,00,01,12,%11000111,0
        DB   05,00,07,00,01,12,%11000111,0
        DB   07,00,08,00,01,12,%11000111,0
        DB   04,00,09,00,01,12,%11000111,0
        DB   01,15,10,00,01,12,%01000111,0
        DB   02,00,11,00,01,12,%11000111,0
        DB   tend
        DW   NotUsed
        DW   ReadTXT
        DW   OpnRazn
        DW   OpnCOD
        DW   OpnUmor
        DW   OpnGame
        DW   OpnStol
        DW   OpnHard
        DW   OpnReda

OpnRazn LD   IX,RaznWIN
        JR   OpnWJmp
OpnCOD  LD   IX,CODWIN
        JR   OpnWJmp
OpnUmor LD   IX,UmorWIN
        JR   OpnWJmp
OpnGame LD   IX,GameWIN
        JR   OpnWJmp
OpnStol LD   IX,StolWIN
        JR   OpnWJmp
OpnHard LD   IX,HardWIN
        JR   OpnWJmp
OpnReda LD   IX,RedaWIN
OpnWJmp JP   OpenWin

;------ Вектор окна "От редакции" ------
RedaWIN DB   04,11,05,13
        DB   %01000011,%00000100
        DB   #00,#00
        DW   RedaOBJ
        DW   NotUsed
        DW   RedaOPN
        DW   NotUsed
        DB   "От редакции",tend         ;Без байта позиции X (так на диске)
RedaOPN LD   HL,RedaMNU
        JP   PriMenu
RedaMNU DB   attr,%00000111
        DB   "От редакции",LF
        DB   "Накануне",LF
        DB   "Credits",LF
        DB   tend
RedaOBJ DB   01,25,00,00,01,11,%01000111,0
        DB   01,31,01,00,01,11,%01000111,0
        DB   01,28,02,00,01,11,%01000111,0
        DB   tend
        DW   NotUsed
        DW   ReadTXT

;------ Вектор окна "Железяки" ------
HardWIN DB   12,10,04,18
        DB   %01000101,%01000011
        DB   #00,#00
        DW   HardOBJ
        DW   NotUsed
        DW   HardOPN
        DW   NotUsed
        DB   4,"Железяки",tend
HardOPN LD   HL,HardMNU
        JP   PriMenu
HardMNU DB   attr,%00000111
        DB   "Заметки про часы",LF
        DB   "ZX-Контроллеры",LF
        DB   tend
HardOBJ DB   01,24,00,00,01,16,%01000111,0
        DB   01,26,01,00,01,16,%01000111,0
        DB   tend
        DW   NotUsed
        DW   ReadTXT

;------ Вектор окна "Рабочий стол" ------
StolWIN DB   10,04,05,24
        DB   %01000001,%00000010
        DB   #00,#00
        DW   StolOBJ
        DW   NotUsed
        DW   StolOPN
        DW   NotUsed
        DB   5,"Рабочий стол",tend
StolOPN LD   HL,StolMNU
        JP   PriMenu
StolMNU DB   attr,%00000111
        DB   "Pro Tracker 3.x Finder",LF
        DB   "General Sound AY Emul",LF
        DB   "JPEG/GIF laboratory",LF
        DB   tend
StolOBJ DB   01,#B0,00,00,01,22,%01000111,0
        DB   01,20,01,00,01,22,%01000111,0
        DB   01,23,02,00,01,22,%01000111,0
        DB   tend
        DW   NotUsed
        DW   ReadTXT

;------ Вектор окна "Игромания" ------
GameWIN DB   11,08,04,13
        DB   %01000101,%01000100
        DB   #00,#00
        DW   GameOBJ
        DW   NotUsed
        DW   GameOPN
        DW   NotUsed
        DB   1,"Игромания",tend
GameOPN LD   HL,GameMNU
        JP   PriMenu
GameMNU DB   attr,%00000111
        DB   "Архивариус",LF
        DB   "WOLF 2004",LF
        DB   tend
GameOBJ DB   01,13,00,00,01,11,%01000111,0
        DB   01,14,01,00,01,11,%01000111,0
        DB   tend
        DW   NotUsed
        DW   ReadTXT

;------ Вектор окна "Разное" ------
RaznWIN DB   15,03,07,16
        DB   %01000011,%00000110
        DB   #00,#00
        DW   RaznOBJ
        DW   NotUsed
        DW   RaznOPN
        DW   NotUsed
        DB   4,"Разное",tend
RaznOPN LD   HL,RaznMNU
        JP   PriMenu
RaznMNU DB   attr,%00000111
        DB   "Конкурс от P7S",LF
        DB   "SpeXtream'04",LF
        DB   "Интервью",LF
        DB   "Старости",LF
        DB   "Реклама",LF
        DB   tend
RaznOBJ DB   01,09,00,00,01,14,%01000111,0
        DB   01,16,01,00,01,14,%01000111,0
        DB   02,00,02,00,01,14,%11000111,0
        DB   01,30,03,00,01,14,%01000111,0
        DB   01,27,04,00,01,14,%01000111,0
        DB   tend
        DW   NotUsed
        DW   ReadTXT
        DW   OpnInte
OpnInte LD   IX,InteWIN
        JP   OpenWin

;------ Вектор окна "интервью" ------
InteWIN DB   13,07,07,14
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
CODWIN  DB   06,03,09,20
        DB   %01000100,%01000110
        DB   #00,#00
        DW   CODOBJ
        DW   NotUsed
        DW   CODOPN
        DW   NotUsed
        DB   1,"Программирование",tend
CODOPN  LD   HL,CODMNU
        JP   PriMenu
CODMNU  DB   attr,%00000111
        DB   "Могучий коротышка",LF
        DB   "Дизайн исходников",LF
        DB   "Печатаем символы",LF
        DB   "Истинный кодер",LF
        DB   "Сборник кодов",LF
        DB   "Game Making",LF
        DB   "GS Coding",LF
        DB   tend
CODOBJ  DB   01,07,00,00,01,18,%01000111,0
        DB   01,04,01,00,01,18,%01000111,0
        DB   01,05,02,00,01,18,%01000111,0
        DB   01,17,03,00,01,18,%01000111,0
        DB   01,22,04,00,01,18,%01000111,0
        DB   01,29,05,00,01,18,%01000111,0
        DB   01,#B1,06,00,01,18,%01000111,0
        DB   tend
        DW   NotUsed
        DW   ReadTXT

;------ Вектор окна "Веселуха" ------
UmorWIN DB   11,05,05,16
        DB   %01000110,%01000101
        DB   #00,#00
        DW   UmorOBJ
        DW   NotUsed
        DW   UmorOPN
        DW   NotUsed
        DB   2,"Веселуха:)",tend
UmorOPN LD   HL,UmorMNU
        JP   PriMenu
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

