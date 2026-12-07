;Исходник DeHripV1.H с диска "3BiT" #01 (sources/found/), переведён в синтаксис sjasmplus.
;$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$
;$                                                             $
;$          Процедуры извлечения файла из архива Hrip          $
;$                                                             $
;$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$
;редактирование: 18.08.2004 v0.1
;файл исходника: DeHripV1
;разработчик:    Dr.Lion/RSM (c) 2004
;---------------------------------------------------------------
;Порядок работы с разархиватором DeHrip:
;1.Открыть архив (процедура OpenHrp),HL-имя необходимого архива;
;2.Прочитать и распаковать файл из архива (процедура DeHrip),HL-
;  имя необходимого файла в архиве, DE-адрес для распаковки.
;ВНИМАНИЕ: Hrip архив должен иметь в конце каталог файлов. Если
;          архив или файл в архиве не найден, то на выходе CF=1.
;          Данный DeHrip извлекает файлы размером до 40 Кб.
;---------------------------------------------------------------
        DISPLAY "DeHrip Adress:",$
ACatBLn EQU  6  ;Максимальная длина Hrip-каталога в секторах:1-8
;------ Поиск на диске и открытие aрхива Hrip ------
;IN:    HL-адрес имени архива
OpenHrp LD   (Hrip_SP),SP
        PUSH HL
        XOR  A                  ;Чтение каталога TR-DOS диска
        LD   E,A
        LD   D,A
        LD   B,8
        CALL ToEndRd
        POP  DE                 ;Поиск архива по его имени
        CALL FndFile
        LD   BC,14
        ADD  HL,BC
        LD   E,(HL)             ;Координаты начала архива Hrip
        INC  HL
        LD   D,(HL)
        CALL AbsSect
        LD   (HrpBegn),HL       ;Абсолютный начальный сектор
        PUSH HL                 ;архива Hrip
        LD   A,5
        CALL Rd_Sect            ;Читаем первый сектор архива
        LD   E,(HL)             ;Смещение начала каталога в
        INC  HL                 ;секторах
        LD   D,(HL)
        POP  HL
        ADD  HL,DE
        CALL GetTrSe            ;Координаты начала каталога
        PUSH DE
        LD   A,5
        CALL Rd_Sect            ;Читаем первый сектор каталога
        POP  DE
        LD   B,(HL)             ;SECLEN
        LD   A,6
        CALL ToEndRd            ;Чтение каталога в память
        LD   DE,ACatBuf
        LD   BC,ACatBLn*256
        LDIR 
        JR   OK_Exit

;------ Загрузка файлов из архива Hrip (FAST DeHrip) ------
;IN:    HL-адрес имени файла, DE-адрес для распаковки файла
DeHrip  LD   (Hrip_SP),SP
        PUSH DE
        LD   DE,ACatBuf         ;Поиск файла в каталоге Hrip
        EX   DE,HL
        CALL FndFile
        LD   BC,11
        ADD  HL,BC
        LD   E,(HL)             ;Смещение начала файла в
        INC  HL                 ;секторах
        LD   D,(HL)
        INC  HL
        LD   C,(HL)             ;Смещение начала в 1-ом секторе
        INC  HL
        LD   B,(HL)             ;Длина упакованого файла WARRING
        LD   HL,0
HrpBegn EQU  $-2
        ADD  HL,DE
        CALL GetTrSe            ;Абсолютные координаты файла
        LD   A,C
        CALL RdToEnd            ;Чтение файла в конец памяти
        POP  DE
        LD   IX,SHeader
DePack0 PUSH DE                 ;Куда распаковывать
        PUSH HL                 ;Откуда распаковывать
        LD   DE,SHeader         ;Сохраняем заголовок
        LD   BC,29              ;текущего блока
        LDIR 
        POP  HL
        POP  DE
        PUSH HL
        PUSH DE
        CALL DeHrust
        POP  HL
        LD   C,(IX+6)
        LD   B,(IX+7)
        ADD  HL,BC
        POP  DE
        EX   DE,HL
        LD   C,(IX+8)
        LD   B,(IX+9)
        ADD  HL,BC
        LD   BC,29
        ADD  HL,BC
        BIT  1,(IX+5)
        JR   Z,DePack0
OK_Exit AND  A
No_File LD   SP,0               ;Выход если искомый файл отсут-
Hrip_SP EQU  $-2                ;ствует в архиве
        RET 

;------ Поиск файла в каталоге по его имени ------
FndFile LD   A,(HL)
        SUB  1
        JR   C,No_File          ;Конец каталога?
        PUSH HL
        LD   B,11
        PUSH DE
        CALL CheckS
        POP  DE
        POP  HL
        RET  NC
        LD   BC,16
        ADD  HL,BC              ;Следующая запись каталога
        JR   FndFile

;------ Сравнение двух строк в памяти ------
CheckS  LD   A,(DE)
        AND  A
        RET  Z
        CP   (HL)
        INC  DE
        INC  HL
        SCF 
        RET  NZ
        DJNZ CheckS
        AND  A
        RET 

;------ Перевод трек/сектор в абсолютный сектор ------
;IN:    DE-трек/сектор
;OUT:   HL-абсолютный сектор
AbsSect LD   A,E
        LD   L,D
        LD   H,0
        ADD  HL,HL
        ADD  HL,HL
        ADD  HL,HL
        ADD  HL,HL
        ADD  A,L
        LD   L,A
        RET 

;------ Перевод абсолютного сектора в трек/сектор ------
;IN:    HL-абсолютный сектор
;OUT:   DE-трек/сектор
GetTrSe LD   A,L
        AND  #0F
        LD   E,A
        DUP  4
        SRL  H
        RR   L
        EDUP 
        LD   D,L
        RET 

;------ Стандартная распаковка блока Hrust2 (DeHrip RMX) ------
;IN:    HL-адрес упакованого Hrust2 блока;
;       DE-адрес для распаковки (в DeHrip DE<HL)
DeHrust PUSH DE
        LD   BC,5
        ADD  HL,BC
        LD   A,(HL)
        INC  HL
        LD   C,(HL)
        INC  HL
        LD   B,(HL)
        INC  HL
        DEC  BC
        EX   DE,HL
        ADD  HL,BC
        EX   DE,HL
        LD   C,(HL)
        INC  HL
        LD   B,(HL)
        INC  HL
        PUSH BC
        PUSH BC
        LD   C,(HL)
        LD   B,0
        ADD  HL,BC
        POP  BC
        ADD  HL,BC
        SBC  HL,DE
        ADD  HL,DE
        JR   C,$+4
        LD   D,H
        LD   E,L
        LDDR 
        POP  BC
        EX   DE,HL
        INC  HL
        RRA 
        JR   NC,DPCYES
        POP  DE
        LDIR 
        RET 
DPCYES  LD   DE,6
        ADD  HL,DE
        PUSH HL
        EXX 
        POP  HL
        POP  DE
        LD   B,6
        DEC  HL
        LD   A,(HL)
        PUSH AF
        INC  SP
        DJNZ $-4
        EXX 
        LD   DE,#1003
        LD   C,#80
DPC1    LD   A,(HL)
        INC  HL
        EXX 
        LD   (DE),A
        INC  DE
DPC0    EXX 
DPC0A   SLA  C
        JR   NZ,$+6
        LD   C,(HL)
        INC  HL
        RL   C
        JR   C,DPC1
        LD   B,#01
DPC4    LD   A,%01000000
DPC2    SLA  C
        JR   NZ,$+6
        LD   C,(HL)
        INC  HL
        RL   C
        RLA 
        JR   NC,DPC2
        CP   E
        JR   C,DPC3
        ADD  A,B
        LD   B,A
        XOR  D
        JR   NZ,DPC4
DPC3    ADD  A,B
        CP   4
        JR   Z,DPC5
        ADC  A,#FF
DPC8A   CP   2
DPC8    EXX 
        LD   C,A
        LD   H,#FF
        EXX 
        JR   C,DPC9
        JR   Z,DPC12
        SLA  C
        JR   NZ,$+6
        LD   C,(HL)
        INC  HL
        RL   C
        JR   C,DPC12
        LD   A,%01111111
        LD   B,E
        DJNZ DPC9A1
DPC9A2  DJNZ DPC5A2
        LD   B,A
        SBC  A,A
DPC9B   SLA  C
        JR   NZ,$+6
        LD   C,(HL)
        INC  HL
        RL   C
        RLA 
        DEC  A
        INC  B
        JR   NZ,DPC9B
        CP   #FF-30
        JR   NZ,$+4
        LD   A,(HL)
        INC  HL
        EXX 
        LD   H,A
        EXX 
DPC12   LD   A,(HL)
        INC  HL
DPC11   EXX 
        LD   L,A
        ADD  HL,DE
        LDIR 
        JR   DPC0
DPC5A2  ADD  A,6
        RLA 
        LD   B,A
DPC5C   LD   A,(HL)
        INC  HL
        EXX 
        LD   (DE),A
        INC  DE
        EXX 
        DJNZ DPC5C
        JR   DPC0A
DPC5    SLA  C
        JR   NZ,$+6
        LD   C,(HL)
        INC  HL
        RL   C
        LD   A,D;%00010000
        JR   NC,DPC5A1
        LD   A,(HL)
        INC  HL
        CP   D
        JR   NC,DPC8A
        OR   A
        JR   Z,DPC6
        EXX 
        LD   B,A
        EXX 
        LD   A,(HL)
        INC  HL
        JR   DPC8
DPC9    LD   A,%00111111
DPC5A1  ;B=4
DPC9A1  ;B=2
DPC10   SLA  C
        JR   NZ,$+6
        LD   C,(HL)
        INC  HL
        RL   C
        RLA 
        JR   NC,DPC10
        DJNZ DPC9A2
        JR   DPC11
DPC6    LD   HL,#2758
        EXX 
        LD   B,6
        DEC  SP
        POP  AF
        LD   (DE),A
        INC  DE
        DJNZ $-4
        RET 

;------ Чтение блока секторов в конец памяти ------
;IN:    DE-трек/сектор начала, B-длина в секторах
;OUT:   HL-реальный адрес загруженых данных
Rd_Sect LD   B,-1       ;Чтение одного сектора
RdToEnd INC  B          ;Чтение секторов с запасом
        INC  B
ToEndRd PUSH AF         ;Простое чтение секторов
        XOR  A
        LD   L,A
        SUB  B
        LD   H,A
DOS_TR  CALL TR_DOS
        POP  AF
        LD   L,A        ;HL-Реальный адрес загруженого блока
        RET 

;------ Функция чтения секторов TR-DOS диска ------
TR_DOS  PUSH HL
        LD   C,#05
        CALL #3D13      ;<= Процедыра чтения секторов, которую
        POP  HL         ;   можно заменить своей!
        LD   DE,(23796)
        RET 

;------ Рабочие буфера и данные ------
SHeader DEFS 29
ACatBuf DEFS 256*ACatBLn
        DISPLAY "DeHrip Lenght:",$-OpenHrp


