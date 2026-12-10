;2026 edition: интро №2 - первая часть найденного 3B2C, вторая
;("Decrunch part 2": Rubber Bar и титры) отрезана. Исходников
;нет: код с #6000 включён как найден (intro.C) с заплатками,
;помеченными "2026 edition". Блоки, которые в 3B2C были сжаты
;самораспаковщиками Hrust 1, здесь сжаты Hrust 2: сборка
;пакует их (ключ pack в манифесте, title.C -> title.C.hr2),
;интро распаковывает DeHrust (копия из DeHripV1.asm). Картинки
;- PNG (title.C.png и др.), сборка переводит их в блоки .C.
;Плеер - PT3x0A, как у оболочки (PT3x0A.asm); в найденном был
;свой плеер на 3 КБ.
;
;Включается в 3BIT_02.asm (MODULE intro): в файле "3BIT #02"
;за сектором BASIC - интро с #6000 (IntroSec секторов: код и
;упакованные блоки), затем оболочка. Адрес в файле - #6000,
;его задаёт 3BIT_02.asm. Загрузчик в REM читает
;интро и вызывает Begin с DE - позицией интро на диске (D -
;дорожка, E - сектор); интро распаковывает блоки в страницы,
;показывается и возвращается с DE - позицией оболочки.

;Точки в коде intro.C
SetPage    EQU #654E       ;A - страница в #C000 (с ПЗУ 48)
ClrScr     EQU #6004       ;очистка экранов, бордюр уже чёрный
Spread     EQU #6033       ;раскладка блоков по страницам
PlayIni    EQU #60BA       ;CALL #C000 - инициализация плеера
Part2      EQU #61CD       ;запуск второй части
LastWait   EQU #61BD       ;LD B,#1E: CALL Wait - 30 кадров
PlayCall   EQU #657C       ;CALL #C005 в обработчике IM2
Wait       EQU #61F6       ;B кадров ожидания
CodeE      EQU #661A       ;конец кода, дальше были блоки

Begin
        ASSERT Begin == #6000
;2026 edition: сначала распаковка блоков в страницы, пока на
;экране то, что было.
        JP   Start
        INCBIN "intro.C",3,Spread-#6003
;2026 edition: здесь блоки копировались в страницы и
;распаковывались. Это уже сделано (Start);
;как в конце раскладки - страница 0 с плеером.
        XOR  A
        CALL SetPage
        JP   PlayIni
        DS   PlayIni-$,0
        INCBIN "intro.C",PlayIni-#6000,LastWait-PlayIni
;2026 edition: последнее ожидание перед выключением звука - до
;конца первого прохода мелодии (WaitEnd), а не 30 кадров.
        CALL WaitEnd
        NOP
        NOP
        INCBIN "intro.C",LastWait+5-#6000,Part2-LastWait-5
;2026 edition: вместо второй части - возврат в загрузчик.
        JP   Finish
        DS   Wait-$,0
        INCBIN "intro.C",Wait-#6000,PlayCall-Wait
;2026 edition: проигрывание со счётом вызовов (PlayCnt)
        CALL PlayCnt
        INCBIN "intro.C",PlayCall+3-#6000,CodeE-PlayCall-3
        ASSERT $ == CodeE

;2026 edition: распаковка блоков (таблица Blocks) в страницы,
;затем начало интро как в найденном.
Start   DI
        PUSH DE                 ;позиция интро на диске
        XOR  A                  ;плеер - в страницу 0
        CALL SetPage
        LD   HL,PlaySrc
        LD   DE,#C000
        LD   BC,PlayLen
        LDIR
        LD   HL,Blocks
UnpLoop LD   A,(HL)             ;страница, #FF - конец
        INC  A
        JR   Z,UnpEnd
        DEC  A
        INC  HL
        LD   E,(HL)             ;куда
        INC  HL
        LD   D,(HL)
        INC  HL
        LD   C,(HL)             ;блок Hrst2
        INC  HL
        LD   B,(HL)
        INC  HL
        PUSH HL
        PUSH DE
        PUSH BC
        CALL SetPage
        POP  HL
        POP  DE
        CALL DeHrust
        POP  HL
        JR   UnpLoop
UnpEnd  POP  DE
        LD   B,IntroSec
        CALL Advance
        LD   (Pos),DE           ;позиция оболочки
        DI
        XOR  A
        OUT  (#FE),A
        JP   ClrScr

;2026 edition: длина интро - по мелодии. Обработчик IM2
;вызывает плеер через PlayCnt, и последнее ожидание длится,
;пока вызовов не станет SongLen - первый проход intro.m в
;кадрах. Так звук выключается в конце мелодии, сколько бы
;прерываний ни пришло, пока код занят. Мелодия короче
;найденных эффектов (2079 кадров) зациклится.
SongLen    EQU 2128

PlayCnt CALL #C005
        LD   HL,(Count)
        INC  HL
        LD   (Count),HL
        RET

WaitEnd EI
        HALT
        LD   HL,(Count)
        LD   DE,SongLen
        OR   A
        SBC  HL,DE
        JR   C,WaitEnd
        RET

Count   DW   0                  ;вызовов плеера

;DE (D - дорожка, E - сектор 0..15) += B секторов
Advance LD   A,E
        ADD  A,B
AdvLoop CP   16
        JR   C,AdvEnd
        SUB  16
        INC  D
        JR   AdvLoop
AdvEnd  LD   E,A
        RET

;2026 edition: возврат в загрузчик. Код интро уже выключил
;звук, DI и IM 1. Страница 0, экран 5, IY - как ждут ПЗУ
;(прерывание IM 1) и TR-DOS.
Finish  LD   A,#10
        LD   BC,#7FFD
        OUT  (C),A
        LD   IY,#5C3A
        LD   DE,(Pos)           ;позиция оболочки
        EI
        RET

Pos     DW   0

;2026 edition: копия DeHrust из DeHripV1.asm (Dr.Lion/RSM,
;2004): оболочки при показе интро ещё нет в памяти.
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

;Блоки: страница, куда, блок Hrst2. Адреса - те, что ждёт
;найденный код (в 3B2C блоки раскладывались туда же).
Blocks  DB   1
        DW   #C000,BTitle
        DB   1
        DW   #D300,BLogo
        DB   3
        DW   #C000,BPhoto0
        DB   3
        DW   #D080,BPhoto1
        DB   3
        DW   #E100,BPhoto2
        DB   4
        DW   #C000,BPhoto3
        DB   4
        DW   #D080,BPhoto4
        DB   4
        DW   #E100,BName0
        DB   4
        DW   #E400,BName1
        DB   4
        DW   #E700,BName2
        DB   4
        DW   #EA00,BName3
        DB   4
        DW   #ED00,BName4
        DB   0
        DW   module,BMusic
        DB   #FF
CodeEnd
;Буферы найденного кода - с #6F00: код до них, упакованные
;блоки за ним после распаковки не нужны
        ASSERT CodeEnd <= #6F00

;Страница 1 (с #C000). "Real Soft Makers und Triumph show":
;256x152, строки по 32 байта; копируется в #7100.
BTitle  INCBIN "title.C.hr2"
;Логотип "3bit #2", 20x14 знакомест: 112 строк по 20 байт,
;затем атрибуты
BLogo   INCBIN "logo.C.hr2"
;Страницы 3 и 4: фото авторов, 176x192, строки по 22 байта
;(#1080); код читает их подряд, после #F100 страницы 3 - с
;#C000 страницы 4
BPhoto0 INCBIN "photo0.C.hr2"
BPhoto1 INCBIN "photo1.C.hr2"
BPhoto2 INCBIN "photo2.C.hr2"
BPhoto3 INCBIN "photo3.C.hr2"
BPhoto4 INCBIN "photo4.C.hr2"
;Подписи к фото, 32x192, строки по 4 байта, по #300 на фото
BName0  INCBIN "name0.C.hr2"
BName1  INCBIN "name1.C.hr2"
BName2  INCBIN "name2.C.hr2"
BName3  INCBIN "name3.C.hr2"
BName4  INCBIN "name4.C.hr2"
;Страница 0: мелодия - сразу за плеером (module). 2026
;edition: "11" (Karbofos); в найденном - dreame.dance
;(Voxel/Triumph, 2006)
BMusic  INCBIN "intro.m.hr2"
;2026 edition: плеер PT3x0A (#C000 - инициализация, #C005 -
;проигрывание из прерывания, #C008 - выключение звука). Start
;копирует его в страницу 0. ORG #C000 в PT3x0A.asm внутри DISP
;меняет только адрес исполнения, о чём sjasmplus предупреждает.
PlaySrc
        OPT  push -Wno-displacedorg
        DISP #C000
        INCLUDE "PT3x0A.asm"
        ENT
        OPT  pop
PlayLen EQU  $-PlaySrc
        ASSERT module == #C000+PlayLen
IntroE
IntroSec EQU (IntroE-Begin+255)/256
;Страницы распаковываются с #C000: интро целиком ниже
        ASSERT IntroE <= #C000
        IF   (IntroE-Begin) & 255
        DS   IntroSec*256-(IntroE-Begin),0
        ENDIF
