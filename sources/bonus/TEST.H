        ORG  #C000
PLAYER  INCLUDE "PT3Play"
MUSIC   EQU  $

        ORG  #6000
        LD   HL,NAME0
        CALL OpenHrp
        LD   HL,NAME1
        LD   DE,MUSIC
        CALL DeHrip
        CALL PLAYER
LOOOP   EI 
        HALT 
        CALL PLAYER+5
        XOR  A
        IN   A,(#FE)
        CPL 
        AND  #1F
        JR   Z,LOOOP
        JP   PLAYER+8

NAME0   DEFB "MUSICA  ","hrp",0
NAME1   DEFB "music01 ","m",0

        INCLUDE "DeHripV1"
