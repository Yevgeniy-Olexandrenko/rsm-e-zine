;Исходник автоматически сконвертирован в синтаксис sjasmplus.
;------ Рабочие определения кодов и адресов ------
attr    EQU  #10
tend    EQU  #00
LF      EQU  #0D
RD      EQU  #01
M0      EQU  #82
M1      EQU  #83
M2      EQU  #84
M3      EQU  #85
M4      EQU  #86
M5      EQU  #87
M6      EQU  #88
M7      EQU  #89
NotUsed EQU  #0000
EmpObjT DB   tend
        DW   NotUsed

;------ Таблица описателей названий и файлов статей ------
TxtDATA DB   01,"ubufrle ","Unbuffered RLE",tend
        DB   02,"zahvat0 ","Захват звука на ZX",tend
        DB   03,"recenzia","3Bit #01 рецензия",tend
        DB   04,"scene0  ","Взгляд со стороны",tend
        DB   05,"gs_progr","GS Direct coding",tend
TxtDLen EQU  $-TxtDATA

;------ Вектор окна "Содержание" ------
MainWIN DB   04,02,14,14
        DB   %01000110,%01000001
        DB   #80,#00
        DW   MainOBJ
        DW   NotUsed
        DW   MainOPN
        DW   NotUsed
        DB   "Содержание",tend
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
MainOBJ DB   M6,00,00,00,01,12,%11000111,0
        DB   RD,01,01,00,01,12,%01000111,0
        DB   M1,00,02,00,01,12,%11000111,0
        DB   RD,02,03,00,01,12,%01000111,0
        DB   RD,03,04,00,01,12,%01000111,0
        DB   RD,04,05,00,01,12,%01000111,0
        DB   M4,00,06,00,01,12,%11000111,0
        DB   M3,00,07,00,01,12,%11000111,0
        DB   M5,00,08,00,01,12,%11000111,0
        DB   M2,00,09,00,01,12,%11000111,0
        DB   RD,05,10,00,01,12,%01000111,0
        DB   M0,00,11,00,01,12,%11000111,0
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
        JR   OpnX
OpnCOD  LD   IX,CodWIN
        JR   OpnX
OpnUmor LD   IX,UmorWIN
        JR   OpnX
OpnGame LD   IX,GameWIN
        JR   OpnX
OpnStol LD   IX,StolWIN
        JR   OpnX
OpnHard LD   IX,HardWIN
        JR   OpnX
OpnReda LD   IX,RedaWIN
OpnX    JP   OpenWin

;------ Вектор окна "От редакции" ------
RedaWIN DB   04,11,5,13
        DB   %01000011,%00000100
        DB   #00,#00
        DW   RedaOBJ
        DW   NotUsed
        DW   RedaOPN
        DW   NotUsed
        DB   "От редакции",tend
RedaOPN LD   HL,RedaMNU
        JP   PriMenu
RedaMNU DB   attr,%00000111
        DB   "От редакции",LF
        DB   "Накануне",LF
        DB   "Credits",LF
        DB   tend
RedaOBJ DB   RD,01,00,00,01,11,%01000111,0
        DB   RD,01,01,00,01,11,%01000111,0
        DB   RD,01,02,00,01,11,%01000111,0
        DB   tend
        DW   NotUsed
        DW   ReadTXT

;------ Вектор окна "Железячки" ------
HardWIN DB   12,10,4,18
        DB   %01000101,%01000011
        DB   #00,#00
        DW   HardOBJ
        DW   NotUsed
        DW   HardOPN
        DW   NotUsed
        DB   "Железяки",tend
HardOPN LD   HL,HardMNU
        JP   PriMenu
HardMNU DB   attr,%00000111
        DB   "Заметки про часы",LF
        DB   "ZX-Контроллеры",LF
        DB   tend
HardOBJ DB   RD,01,00,00,01,16,%01000111,0
        DB   RD,01,01,00,01,16,%01000111,0
        DB   tend
        DW   NotUsed
        DW   ReadTXT

;------ Вектор окна "Work Table" ------
StolWIN DB   10,04,5,24
        DB   %01000001,%00000010
        DB   #00,#00
        DW   StolOBJ
        DW   NotUsed
        DW   StolOPN
        DW   NotUsed
        DB   "Рабочий стол",tend
StolOPN LD   HL,StolMNU
        JP   PriMenu
StolMNU DB   attr,%00000111
        DB   "Pro Tracker 3.x Finder",LF
        DB   "General Sound AY Emul",LF
        DB   "JPEG/GIF laboratory",LF
        DB   tend
StolOBJ DB   RD,01,00,00,01,22,%01000111,0
        DB   RD,01,01,00,01,22,%01000111,0
        DB   RD,01,02,00,01,22,%01000111,0
        DB   tend
        DW   NotUsed
        DW   ReadTXT

;------ Вектор окна "Игромания" ------
GameWIN DB   11,08,4,13
        DB   %01000101,%01000100
        DB   #00,#00
        DW   GameOBJ
        DW   NotUsed
        DW   GameOPN
        DW   NotUsed
        DB   "Игромания",tend
GameOPN LD   HL,GameMNU
        JP   PriMenu
GameMNU DB   attr,%00000111
        DB   "Архивариус",LF
        DB   "WOLF 2004",LF
        DB   tend
GameOBJ DB   RD,01,00,00,01,11,%01000111,0
        DB   RD,01,01,00,01,11,%01000111,0
        DB   tend
        DW   NotUsed
        DW   ReadTXT

;------ Вектор окна "Разное" ------
RaznWIN DB   15,03,7,16
        DB   %01000011,%00000110
        DB   #00,#00
        DW   RaznOBJ
        DW   NotUsed
        DW   RaznOPN
        DW   NotUsed
        DB   "Разное",tend
RaznOPN LD   HL,RaznMNU
        JP   PriMenu
RaznMNU DB   attr,%00000111
        DB   "Конкурс от P7S",LF
        DB   "SpeXtream'04",LF
        DB   "Интервью",LF
        DB   "Старости",LF
        DB   "Реклама",LF
        DB   tend
RaznOBJ DB   RD,01,00,00,01,14,%01000111,0
        DB   RD,01,01,00,01,14,%01000111,0
        DB   M0,00,02,00,01,14,%11000111,0
        DB   RD,01,03,00,01,14,%01000111,0
        DB   RD,01,04,00,01,14,%01000111,0
        DB   tend
        DW   NotUsed
        DW   ReadTXT
        DW   OpnInte
OpnInte LD   IX,InteWIN
        JP   OpenWin

;------ Вектор окна "Интервью" ------
InteWIN DB   13,07,7,14
        DB   %01000110,%01000101
        DB   #00,#00
        DW   InteOBJ
        DW   NotUsed
        DW   InteOPN
        DW   NotUsed
        DB   "Интервью",tend
InteOPN LD   HL,InteMNU
        JP   PriMenu
InteMNU DB   attr,%00000111
        DB   "Random/CC'04",LF
        DB   "Viznut/CC'04",LF
        DB   "Gasman/CC'04",LF
        DB   "Desalex/XPJ",LF
        DB   "Asman",LF
        DB   tend
InteOBJ DB   RD,01,00,00,01,12,%01000111,0
        DB   RD,01,01,00,01,12,%01000111,0
        DB   RD,01,02,00,01,12,%01000111,0
        DB   RD,01,03,00,01,12,%01000111,0
        DB   RD,01,04,00,01,12,%01000111,0
        DB   tend
        DW   NotUsed
        DW   ReadTXT

;------ Вектор окна "Программинг" ------
CodWIN  DB   6,03,9,20
        DB   %01000100,%01000110
        DB   #00,#00
        DW   CodOBJ
        DW   NotUsed
        DW   CodOPN
        DW   NotUsed
        DB   "Программирование",tend
CodOPN  LD   HL,CodMNU
        JP   PriMenu
CodMNU  DB   attr,%00000111
        DB   "Могучий коротышка",LF
        DB   "Дизайн исходников",LF
        DB   "Печатаем символы",LF
        DB   "Истинный кодер",LF
        DB   "Сборник кодов",LF
        DB   "Game Making",LF
        DB   "GS Coding",LF
        DB   tend
CodOBJ  DB   RD,01,00,00,01,18,%01000111,0
        DB   RD,01,01,00,01,18,%01000111,0
        DB   RD,01,02,00,01,18,%01000111,0
        DB   RD,01,03,00,01,18,%01000111,0
        DB   RD,01,04,00,01,18,%01000111,0
        DB   RD,01,05,00,01,18,%01000111,0
        DB   RD,01,06,00,01,18,%01000111,0
        DB   tend
        DW   NotUsed
        DW   ReadTXT

;------ Вектор окна "Веселуха" ------
UmorWIN DB   11,05,5,16
        DB   %01000110,%01000101
        DB   #00,#00
        DW   UmorOBJ
        DW   NotUsed
        DW   UmorOPN
        DW   NotUsed
        DB   "Веселуха:)",tend
UmorOPN LD   HL,UmorMNU
        JP   PriMenu
UmorMNU DB   attr,%00000111
        DB   "Тридцатое июля",LF
        DB   "Анекдоты",LF
        DB   "Машина",LF
        DB   tend
UmorOBJ DB   RD,01,00,00,01,14,%01000111,0
        DB   RD,01,01,00,01,14,%01000111,0
        DB   RD,01,02,00,01,14,%01000111,0
        DB   tend
        DW   NotUsed
        DW   ReadTXT


