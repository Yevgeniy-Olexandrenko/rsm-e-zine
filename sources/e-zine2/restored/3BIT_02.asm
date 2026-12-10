;2026 edition: сектор BASIC-загрузчика + интро + оболочка
;(mMAIN!.asm). Устроен аналогично "3BIT #01.B", отличия - авто-
;запуск со строки 1 и интро перед оболочкой.
;
;  1 REM <код>*************************************************
;  2 CLEAR VAL "24575": RANDOMIZE USR VAL "23872"
;
;Код в REM читает с позиции за сектором BASIC IntroSec секторов
;кода интро в #6000 и вызывает его с этой позицией в DE; интро
;распаковывает свои блоки и возвращает в DE позицию оболочки
;(intro.asm). Код читает оттуда CodeSec секторов в
;BEGIN и переходит туда.

TRDOS      EQU #3D13       ;вход в TR-DOS, C - номер функции
TRDOS_Pos  EQU #5CF4       ;сектор/дорожка после операции
BasicProg  EQU 23867       ;PROG при подключённом TR-DOS

        ORG  AllBase-256
        DISP BasicProg
Basic
;------ 1 REM
        DB   0,1
        DW   Line1E-Line1
Line1   DB   #EA                ;REM
Loader  DI
        LD   DE,(TRDOS_Pos)
        PUSH DE
        LD   BC,intro.IntroSec*256+5 ;C=5: чтение
        LD   HL,intro.Begin
        CALL TRDOS
        POP  DE
        CALL intro.Begin
        DI
        LD   BC,CodeSec*256+5
        LD   HL,BEGIN
        PUSH HL
        JP   TRDOS
        DS   49,"*"
        DB   #0D
Line1E
;------ 2 CLEAR VAL "24575": RANDOMIZE USR VAL "23872"
        DB   0,2
        DW   Line2E-Line2
Line2   DB   #FD,#B0,'"24575"',":"
        DB   #F9,#C0,#B0,'"23872"',#0D
Line2E
BasicE
;2026 edition: автозапуск - за программой #80,#AA и номер строки
        DB   #80,#AA
        DW   1
;Длина программы - START и LENGTH в манифесте
        ASSERT BasicE-Basic == 110
;Числа в строке 2 записаны текстом
        ASSERT Loader == 23872
        ASSERT BEGIN-1 == 24575
        DS   256-(BasicE+4-Basic),0
        ENT

;------ Интро: с #6000, сразу за сектором BASIC (код и
;упакованные блоки, ниже #C000). Перед оболочкой адрес в файле
;снова ставится на AllBase.
        MODULE intro
        INCLUDE "intro.asm"
        ENDMODULE
        ORG  AllBase            ;fileorg-ok

;------ Оболочка
        INCLUDE "mMAIN!.asm"
CodeE
CodeSec EQU  (CodeE-BEGIN+255)/256
;2026 edition: код оболочки кончается до буфера текста статьи:
;шрифт двойной высоты (DB_FNT) копируется в FONTdb при запуске,
;и его место текст может занять.
        ASSERT DB_FNT <= TextAdr
        DS   CodeSec*256-(CodeE-BEGIN),0
