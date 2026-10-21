MODULE Modulo_Robo_Binario
    ! =========================================================================
    ! PROJETO: CELULA DE MANUFATURA FLEXIVEL IFSC - DENFORD & ABB IRB 140
    ! OPCAO 2: SELECAO POR COMBINACAO BINARIA (3 BITS DE SELECAO + 1 START)
    ! =========================================================================
    ! Mapeamento das Entradas Digitais (Apenas 4 Fios para 7 Rotinas):
    ! DI10_1 -> Bit 0 (Peso 1: 2^0)
    ! DI10_2 -> Bit 1 (Peso 2: 2^1)
    ! DI10_3 -> Bit 2 (Peso 4: 2^2)
    ! DI10_4 -> Gatilho de Disparo / Start (Enviado pelo Elipse / CLP)
    !
    ! Tabela da Verdade das 7 Rotinas (DI10_3 / DI10_2 / DI10_1):
    ! 1 (0 0 1) -> Rotina 1: Carga do Torno Mirac             (P0 -> P4)
    ! 2 (0 1 0) -> Rotina 2: Torno Mirac -> Inspecao 1 OpenCV (P6 -> P8 -> P9)
    ! 3 (0 1 1) -> Rotina 3: Descarte Sucata Torno            (P9 -> P10 -> P11)
    ! 4 (1 0 0) -> Rotina 4: Inspecao 1 -> Carga Fresa Triac  (P9 -> P13)
    ! 5 (1 0 1) -> Rotina 5: Fresa Triac -> Inspecao 2 OpenCV (P15 -> P17 -> P18)
    ! 6 (1 1 0) -> Rotina 6: Paletizacao Peca Boa (Final)     (P18 -> P19 -> P20)
    ! 7 (1 1 1) -> Rotina 7: Descarte Sucata Fresa            (P18 -> P21 -> P22)
    !
    ! Saidas Digitais para o CLP / Elipse:
    ! DO10_1 -> Fim de Ciclo (Pulso de 0.5s para avancar a Rede de Petri)
    ! DO10_2 -> Robo Livre no Home (Lugar P1 da Rede de Petri)
    ! DO10_3 -> Robo Operando (Lugar P2 da Rede de Petri)
    ! =========================================================================

    ! Variavel numerica para armazenar o valor decodificado
    VAR num nRotina := 0;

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
            ! Status de repouso enquanto aguarda comando do Elipse
            SetDO DO10_2, 1;
            SetDO DO10_3, 0;

            ! 2. Aguarda o pulso de disparo (Start) do supervisorio
            WaitDI DI10_4, 1;

            ! 3. Entra em estado de operacao (P1 = 0, P2 = 1)
            SetDO DO10_2, 0;
            SetDO DO10_3, 1;

            ! 4. DECODIFICA A TABELA DA VERDADE (Soma dos pesos binarios)
            nRotina := DI10_1 + (DI10_2 * 2) + (DI10_3 * 4);

            ! 5. Despacha a rotina correspondente
            TEST nRotina
                CASE 1:
                    rCargaTorno;
                CASE 2:
                    rTornoParaInsp1;
                CASE 3:
                    rDescarteSucata1;
                CASE 4:
                    rCargaFresa;
                CASE 5:
                    rFresaParaInsp2;
                CASE 6:
                    rPaletizarFinal;
                CASE 7:
                    rDescarteSucata2;
                DEFAULT:
                    ! Se vier valor 0 ou invalido
                    WaitTime 0.2;
            ENDTEST

            ! 6. Retorna obrigatoriamente para a posicao Home
            MoveJ pHome, v300, fine, tool0;

            ! 7. Sinaliza conclusao ao CLP e aguarda o desligamento do Start
            SetDO DO10_3, 0;
            PulseDO \PLength:=0.5, DO10_1;

            WaitDI DI10_4, 0;  ! Aguarda o CLP/Elipse soltar o botao Start

        ENDWHILE
    ENDPROC

    ! -------------------------------------------------------------------------
    ! ROTINAS DE MOVIMENTACAO (PONTOS DE TRABALHO)
    ! -------------------------------------------------------------------------
    PROC rCargaTorno()
        MoveL pBancadaEntrada, v200, fine, tool0;
        WaitTime 0.5;
        MoveJ pHome, v300, z50, tool0;
        MoveL pPlacaTorno, v200, fine, tool0;
        WaitTime 0.5;
    ENDPROC

    PROC rTornoParaInsp1()
        MoveL pPlacaTorno, v200, fine, tool0;
        WaitTime 0.5;
        MoveJ pHome, v300, z50, tool0;
        MoveL pMesaInsp1, v200, fine, tool0;
        WaitTime 0.5;
    ENDPROC

    PROC rDescarteSucata1()
        MoveL pMesaInsp1, v200, fine, tool0;
        WaitTime 0.5;
        MoveJ pHome, v300, z50, tool0;
        MoveL pSucata1, v200, fine, tool0;
        WaitTime 0.5;
    ENDPROC

    PROC rCargaFresa()
        MoveL pMesaInsp1, v200, fine, tool0;
        WaitTime 0.5;
        MoveJ pHome, v300, z50, tool0;
        MoveL pMorsaFresa, v200, fine, tool0;
        WaitTime 0.5;
    ENDPROC

    PROC rFresaParaInsp2()
        MoveL pMorsaFresa, v200, fine, tool0;
        WaitTime 0.5;
        MoveJ pHome, v300, z50, tool0;
        MoveL pCabineInsp2, v200, fine, tool0;
        WaitTime 0.5;
    ENDPROC

    PROC rPaletizarFinal()
        MoveL pCabineInsp2, v200, fine, tool0;
        WaitTime 0.5;
        MoveJ pHome, v300, z50, tool0;
        MoveL pPaleteFinal, v200, fine, tool0;
        WaitTime 0.5;
    ENDPROC

    PROC rDescarteSucata2()
        MoveL pCabineInsp2, v200, fine, tool0;
        WaitTime 0.5;
        MoveJ pHome, v300, z50, tool0;
        MoveL pSucata2, v200, fine, tool0;
        WaitTime 0.5;
    ENDPROC

ENDMODULE
