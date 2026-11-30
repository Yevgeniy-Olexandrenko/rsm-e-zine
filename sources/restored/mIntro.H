;------ Заставка журнала ------
;Тип исходника: модуль оболочки (включается в mMAIN!)
;Восстановлен по коду с диска "3BiT" #01 (2005): исходник этого
;модуля не сохранился, имена меток и комментарии даны заново.

;------ Точка входа ------
;Запускает плеер, по очереди выводит строки текста в строке экрана
;11 и ждёт нажатия клавиши/кнопки. На выходе музыка выключена.
Intro   LD   A,M_Page           ;Запуск плеера (см. MusPlay)
        CALL Open_PG
        CALL MusPlay
        LD   A,%01000111        ;Цвет печати текста
        LD   (SymATTR),A
        LD   HL,IntrTXT
        LD   B,8                ;Число строк до последней
Intr_L0 PUSH BC
        CALL IntLine            ;Печать строки
        PUSH HL
        LD   HL,111             ;Показ строки
        CALL IntWait
        CALL IntFade            ;Гашение строки
        LD   HL,11
        CALL IntWait
        POP  HL
        POP  BC
        DJNZ Intr_L0
        CALL IntLine            ;Последняя строка: "PRESS ANY KEY"
Intr_L1 LD   HL,IntCols         ;Цикл переливания цвета строки
        LD   C,15
Intr_L2 LD   A,(HL)
        INC  HL
        LD   DE,#5960
        LD   B,32
Intr_L3 LD   (DE),A
        INC  E
        DJNZ Intr_L3
        HALT 
        HALT 
        CALL Any_Key
        JR   Z,Intr_L4
        CALL IntFade            ;Нажата клавиша/кнопка: выход
        CALL MusStop
        JP   SS_SOFF            ;Сброс таймера скринсейвера и возврат
Intr_L4 DEC  C
        JR   NZ,Intr_L2
        JR   Intr_L1

;------ Таблица цветов гашения/переливания строки ------
IntCols DB   #07,#45,#05,#41,#01,#00,#01,#41
        DB   #05,#45,#07,#07,#47,#47,#47

;------ Печать строки текста заставки ------
;IN:    HL-адрес строки (байт позиции X, затем символы)
;OUT:   HL-адрес следующей строки
IntLine CALL IntClr
        LD   B,(HL)             ;Позиция X
IntLn_0 INC  HL
        LD   A,(HL)
        CP   #20                ;Конец строки: код меньше пробела
        RET  C
        PUSH HL
        PUSH BC
        CALL PriSymb
        POP  BC
        INC  B
        POP  HL
        JR   IntLn_0

;------ Очистка пикселей строки экрана 11 ------
;16 проходов с INC D: после 8-й линии адрес переходит в следующую
;треть экрана, поэтому заодно очищается и строка 19.
IntClr  LD   BC,#000B
        CALL Get_SAd
        LD   B,16
        XOR  A
IntCl_0 PUSH DE
        DUP  31
        LD   (DE),A
        INC  E
        EDUP 
        LD   (DE),A
        POP  DE
        INC  D
        DJNZ IntCl_0
        RET 

;------ Гашение строки по таблице цветов до чёрного ------
IntFade LD   HL,IntCols
IntFd_0 LD   A,(HL)
        INC  HL
        LD   DE,#5960
        LD   B,32
IntFd_1 LD   (DE),A
        INC  E
        DJNZ IntFd_1
        HALT 
        CP   B                  ;Цвет #00 - строка погашена
        JR   NZ,IntFd_0
        RET 

;------ Пауза: HL-число прерываний ------
IntWait HALT 
        DEC  HL
        LD   A,H
        OR   L
        JR   NZ,IntWait
        RET 

;------ Текст заставки ------
IntrTXT DB   8,"Real Soft Makers"
        DB   14,"and"
        DB   12,"PATRIOTS"
        DB   12,"presents"
        DB   13,"a new"
        DB   6,"electronic magazine"
        DB   12,"3BIT #01"
        DB   12,"(C) 2005"
        DB   9,"PRESS ANY KEY",tend
;[гипотеза] Последний tend добавлен при восстановлении: на диске код
;кончается на "Y", а следом в файле и так идут нули.
