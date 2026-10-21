MODULE Modulo_Robo_Direto
    ! =========================================================================
    ! PROJETO: CELULA DE MANUFATURA FLEXIVEL IFSC - DENFORD & ABB IRB 140
    ! OPCAO 1: ACIONAMENTO DIRETO (1 FIO / SINAL DIGITAL POR ROTINA)
    ! =========================================================================
    ! Mapeamento das 7 Entradas Digitais (Placa DSQC / CLP Mestre):
    ! DI10_9  -> Rotina 1: Carga do Torno Mirac             (P0 -> P4)
    ! DI10_10 -> Rotina 2: Torno Mirac -> Inspecao 1 OpenCV (P6 -> P8 -> P9)
    ! DI10_11 -> Rotina 3: Descarte Sucata Torno            (P9 -> P10 -> P11)
    ! DI10_12 -> Rotina 4: Inspecao 1 -> Carga Fresa Triac  (P9 -> P13)
    ! DI10_13 -> Rotina 5: Fresa Triac -> Inspecao 2 OpenCV (P15 -> P17 -> P18)
    ! DI10_14 -> Rotina 6: Paletizacao Peca Boa (Final)     (P18 -> P19 -> P20)
    ! DI10_15 -> Rotina 7: Descarte Sucata Fresa            (P18 -> P21 -> P22)
    !
    ! Saidas Digitais para o CLP / Elipse:
    ! DO10_1  -> Fim de Ciclo (Pulso de 0.5s para avancar a Rede de Petri)
    ! DO10_2  -> Robo Livre no Home (Lugar P1 da Rede de Petri)
    ! DO10_3  -> Robo Operando (Lugar P2 da Rede de Petri)
    ! =========================================================================

    ! Pontos de Posicao (Gravar no Teach Pendant via Jogging)
    CONST robtarget pHome           := [[400, 0, 300],[1, 0, 0, 0],[0, 0, 0, 0],[9E9, 9E9, 9E9, 9E9, 9E9, 9E9]];
    CONST robtarget pBancadaEntrada := [[350, -250, 150],[1, 0, 0, 0],[0, 0, 0, 0],[9E9, 9E9, 9E9, 9E9, 9E9, 9E9]];
    CONST robtarget pPlacaTorno     := [[450, -200, 200],[1, 0, 0, 0],[0, 0, 0, 0],[9E9, 9E9, 9E9, 9E9, 9E9, 9E9]];
    CONST robtarget pMesaInsp1      := [[500, 0, 150],[1, 0, 0, 0],[0, 0, 0, 0],[9E9, 9E9, 9E9, 9E9, 9E9, 9E9]];
    CONST robtarget pSucata1        := [[400, 300, 100],[1, 0, 0, 0],[0, 0, 0, 0],[9E9, 9E9, 9E9, 9E9, 9E9, 9E9]];
    CONST robtarget pMorsaFresa     := [[450, 200, 200],[1, 0, 0, 0],[0, 0, 0, 0],[9E9, 9E9, 9E9, 9E9, 9E9, 9E9]];
    CONST robtarget pCabineInsp2    := [[520, -100, 150],[1, 0, 0, 0],[0, 0, 0, 0],[9E9, 9E9, 9E9, 9E9, 9E9, 9E9]];
    CONST robtarget pPaleteFinal    := [[350, 250, 120],[1, 0, 0, 0],[0, 0, 0, 0],[9E9, 9E9, 9E9, 9E9, 9E9, 9E9]];
    CONST robtarget pSucata2        := [[400, 350, 100],[1, 0, 0, 0],[0, 0, 0, 0],[9E9, 9E9, 9E9, 9E9, 9E9, 9E9]];

    ! -------------------------------------------------------------------------
    ! PROGRAMA PRINCIPAL
    ! -------------------------------------------------------------------------
    PROC main()
        ! 1. Inicializa o robo na posicao segura Home
        MoveJ pHome, v300, fine, tool0;
        SetDO DO10_2, 1;  ! Robo Livre (P1 = 1)
        SetDO DO10_3, 0;  ! Robo Operando (P2 = 0)
        SetDO DO10_1, 0;  ! Limpa Fim de Ciclo

        WHILE TRUE DO
            ! Garante status de repouso enquanto aguarda comando
            SetDO DO10_2, 1;
            SetDO DO10_3, 0;

            ! 2. Aguarda QUALQUER UMA das 7 entradas digitais ir para nivel alto (1)
            WaitUntil (DI10_9 = 1 OR DI10_10 = 1 OR DI10_11 = 1 OR DI10_12 = 1 
                       OR DI10_13 = 1 OR DI10_14 = 1 OR DI10_15 = 1);

            ! 3. Entra em estado de operacao (P1 = 0, P2 = 1)
            SetDO DO10_2, 0;
            SetDO DO10_3, 1;

            ! 4. Executa a rotina solicitada pelo CLP e aguarda o CLP desligar o sinal
            IF DI10_9 = 1 THEN
                rCargaTorno;
                WaitDI DI10_9, 0;

            ELSEIF DI10_10 = 1 THEN
                rTornoParaInsp1;
                WaitDI DI10_10, 0;

            ELSEIF DI10_11 = 1 THEN
                rDescarteSucata1;
                WaitDI DI10_11, 0;

            ELSEIF DI10_12 = 1 THEN
                rCargaFresa;
                WaitDI DI10_12, 0;

            ELSEIF DI10_13 = 1 THEN
                rFresaParaInsp2;
                WaitDI DI10_13, 0;

            ELSEIF DI10_14 = 1 THEN
                rPaletizarFinal;
                WaitDI DI10_14, 0;

            ELSEIF DI10_15 = 1 THEN
                rDescarteSucata2;
                WaitDI DI10_15, 0;
            ENDIF

            ! 5. Retorna obrigatoriamente para a posicao Home
            MoveJ pHome, v300, fine, tool0;

            ! 6. Sinaliza ao CLP que a rotina foi concluida com sucesso
            SetDO DO10_3, 0;
            PulseDO \PLength:=0.5, DO10_1;

        ENDWHILE
    ENDPROC

    ! -------------------------------------------------------------------------
    ! ROTINAS DE MOVIMENTACAO (PONTOS DE TRABALHO)
    ! -------------------------------------------------------------------------
    PROC rCargaTorno()
        ! Tarugo da Bancada para o Torno Mirac (P4)
        MoveL pBancadaEntrada, v200, fine, tool0;
        WaitTime 0.5; ! Pega tarugo
        MoveJ pHome, v300, z50, tool0;
        MoveL pPlacaTorno, v200, fine, tool0;
        WaitTime 0.5; ! Insere na placa
    ENDPROC

    PROC rTornoParaInsp1()
        ! Flange torneada do Torno para a Inspecao 1 (P8)
        MoveL pPlacaTorno, v200, fine, tool0;
        WaitTime 0.5; ! Retira peca
        MoveJ pHome, v300, z50, tool0;
        MoveL pMesaInsp1, v200, fine, tool0;
        WaitTime 0.5; ! Deposita no prisma de visao
    ENDPROC

    PROC rDescarteSucata1()
        ! Peca reprovada na Inspecao 1 para Sucata 1 (P10)
        MoveL pMesaInsp1, v200, fine, tool0;
        WaitTime 0.5; ! Pega refugo
        MoveJ pHome, v300, z50, tool0;
        MoveL pSucata1, v200, fine, tool0;
        WaitTime 0.5; ! Solta na sucata 1
    ENDPROC

    PROC rCargaFresa()
        ! Peca aprovada da Inspecao 1 para a Fresa Triac (P13)
        MoveL pMesaInsp1, v200, fine, tool0;
        WaitTime 0.5; ! Pega peca aprovada
        MoveJ pHome, v300, z50, tool0;
        MoveL pMorsaFresa, v200, fine, tool0;
        WaitTime 0.5; ! Fixa na morsa
    ENDPROC

    PROC rFresaParaInsp2()
        ! Peca furada da Fresa Triac para a Inspecao 2 (P17)
        MoveL pMorsaFresa, v200, fine, tool0;
        WaitTime 0.5; ! Retira da morsa
        MoveJ pHome, v300, z50, tool0;
        MoveL pCabineInsp2, v200, fine, tool0;
        WaitTime 0.5; ! Posiciona sob a camera 2
    ENDPROC

    PROC rPaletizarFinal()
        ! Flange final aprovada para o Palete de Saida (P19)
        MoveL pCabineInsp2, v200, fine, tool0;
        WaitTime 0.5; ! Pega peca boa
        MoveJ pHome, v300, z50, tool0;
        MoveL pPaleteFinal, v200, fine, tool0;
        WaitTime 0.5; ! Deposita no palete
    ENDPROC

    PROC rDescarteSucata2()
        ! Peca com defeito de furacao para Sucata 2 (P21)
        MoveL pCabineInsp2, v200, fine, tool0;
        WaitTime 0.5; ! Pega refugo
        MoveJ pHome, v300, z50, tool0;
        MoveL pSucata2, v200, fine, tool0;
        WaitTime 0.5; ! Solta na sucata 2
    ENDPROC

ENDMODULE
