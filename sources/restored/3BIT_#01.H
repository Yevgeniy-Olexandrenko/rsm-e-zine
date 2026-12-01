;Файл "3BIT #01.B": сектор BASIC-загрузчика + оболочка (mMAIN!.H).
;
;  1 REM <код>*************************************************
;  2 CLEAR VAL "24575": RANDOMIZE USR VAL "23872"
;
;Код в REM читает CodeSec секторов, идущих за BASIC, в StartEZ
;и переходит туда.

TRDOS      EQU #3D13            ;вход в TR-DOS, C - номер функции
TRDOS_Pos  EQU #5CF4            ;сектор/дорожка после последней операции
BasicProg  EQU 23867            ;PROG при подключённом TR-DOS

        ORG  StartEZ-256
        DISP BasicProg
Basic
;------ 1 REM
        DB   0,1
        DW   Line1E-Line1
Line1   DB   #EA                ;REM
Loader  DI
        LD   DE,(TRDOS_Pos)
        LD   BC,CodeSec*256+5   ;C=5: чтение B секторов
        LD   HL,StartEZ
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
;Числа в строке 2 записаны текстом
        ASSERT Loader == 23872
        ASSERT StartEZ-1 == 24575
        DS   256-(BasicE-Basic),0
        ENT

;------ Оболочка
        INCLUDE "mMAIN!.H"
CodeE
CodeSec EQU  (CodeE-StartEZ+255)/256
        DS   CodeSec*256-(CodeE-StartEZ),0
