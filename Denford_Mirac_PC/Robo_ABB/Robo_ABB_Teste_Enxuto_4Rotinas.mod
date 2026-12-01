MODULE TesteEnxuto4Rotinas
    ! =========================================================================
    ! PROVA DE CONCEITO ULTRA-ENXUTA - ABB IRB 140
    ! 4 ROTINAS DIRETAS (1 FIO POR ROTINA)
    ! =========================================================================
    ! DI10_9  -> Rotina 1
    ! DI10_10 -> Rotina 2
    ! DI10_11 -> Rotina 3
    ! DI10_12 -> Rotina 4
    ! DO10_10 -> Pulso de Fim de Ciclo (0.5s) -> %I0.1 do Twido
    ! =========================================================================

    ! Pontos base (no pendant basta ir no Jogging e dar ModPos em cada um)
    VAR robtarget pHome := [[400,0,300],[1,0,0,0],[0,0,0,0],[9E9,9E9,9E9,9E9,9E9,9E9]];
    VAR robtarget p1    := [[400,-150,250],[1,0,0,0],[0,0,0,0],[9E9,9E9,9E9,9E9,9E9,9E9]];
    VAR robtarget p2    := [[500,0,250],[1,0,0,0],[0,0,0,0],[9E9,9E9,9E9,9E9,9E9,9E9]];
    VAR robtarget p3    := [[400,150,250],[1,0,0,0],[0,0,0,0],[9E9,9E9,9E9,9E9,9E9,9E9]];
    VAR robtarget p4    := [[350,0,150],[1,0,0,0],[0,0,0,0],[9E9,9E9,9E9,9E9,9E9,9E9]];

    PROC main()
        MoveJ pHome, v200, fine, tool0;

        WHILE TRUE DO
            ! Aguarda o CLP/Elipse ativar qualquer um dos 4 comandos
            WaitUntil (DI10_9 = 1 OR DI10_10 = 1 OR DI10_11 = 1 OR DI10_12 = 1);

            IF DI10_9 = 1 THEN
                rRotina1;
                WaitDI DI10_9, 0;

            ELSEIF DI10_10 = 1 THEN
                rRotina2;
                WaitDI DI10_10, 0;

            ELSEIF DI10_11 = 1 THEN
                rRotina3;
                WaitDI DI10_11, 0;

            ELSEIF DI10_12 = 1 THEN
                rRotina4;
                WaitDI DI10_12, 0;
            ENDIF

            ! Retorna ao Home e da o pulso de confirmacao para o CLP (%I0.1)
            MoveJ pHome, v200, fine, tool0;
            PulseDO \PLength:=0.5, DO10_10;

        ENDWHILE
    ENDPROC

    PROC rRotina1()
        MoveL p1, v150, fine, tool0;
        WaitTime 1.0;
    ENDPROC

    PROC rRotina2()
        MoveL p2, v150, fine, tool0;
        WaitTime 1.0;
    ENDPROC

    PROC rRotina3()
        MoveL p3, v150, fine, tool0;
        WaitTime 1.0;
    ENDPROC

    PROC rRotina4()
        MoveL p4, v150, fine, tool0;
        WaitTime 1.0;
    ENDPROC

ENDMODULE
