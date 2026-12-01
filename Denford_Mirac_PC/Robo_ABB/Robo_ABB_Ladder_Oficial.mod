MODULE Modulo_Robo_Ladder_Oficial
    ! =========================================================================
    ! PROJETO: CELULA DE MANUFATURA FLEXIVEL IFSC - LADDER OFICIAL (PI4_teste)
    ! MAPEAMENTO FISICO RIGOROSO: CLP TWIDO / SIEMENS <-> ROBO ABB IRB 140
    ! =========================================================================
    ! ENTRADAS DIGITAIS NO ROBO (SAIDAS %Q DO CLP):
    ! %Q0.2 -> DI10_9  : Bit 0 de selecao de rotina (Peso 1: 2^0)
    ! %Q0.3 -> DI10_10 : Bit 1 de selecao de rotina (Peso 2: 2^1)
    ! %Q0.4 -> DI10_11 : Bit 2 de selecao de rotina (Peso 4: 2^2)
    ! %Q0.5 -> DI10_12 : Permissao de soltura/avanco do robo (Castanha/Morsa confirmada pelo CLP Mestre)
    ! %Q0.6 -> DI10_13 : Start / Strobe de Execucao (Ativo enquanto M2=1 no Ladder)
    !
    ! SAIDAS DIGITAIS DO ROBO (ENTRADAS %I DO CLP):
    ! DO10_10 -> %I0.1 : Fim de Ciclo (Pulso de 0.5s para transicoes T0_2, T4, T6, etc.)
    ! DO10_11 -> %I0.2 : Robo em Home Seguro (Intertravamento de porta e cameras)
    ! =========================================================================
    ! TABELA DA VERDADE DEFINIDA NO LADDER (PI4_teste.rungs):
    ! Codigo 1 (0 0 1) -> Rotina 1: Carga do Torno Mirac             (P0 -> P4)
    ! Codigo 2 (0 1 0) -> Rotina 2: Torno Mirac -> Inspecao 1 OpenCV (P6 -> P8 -> P9)
    ! Codigo 3 (0 1 1) -> Rotina 3: Descarte Sucata Torno            (P9 -> P10 -> P11)
    ! Codigo 4 (1 0 0) -> Rotina 4: Inspecao 1 -> Carga Fresa Triac  (P9 -> P13)
    ! Codigo 5 (1 0 1) -> Rotina 5: Fresa Triac -> Inspecao 2 OpenCV (P15 -> P17 -> P18)
    ! Codigo 6 (1 1 0) -> Rotina 6: Paletizacao Peca Conforme (Final)(P18 -> P19 -> P20)
    ! Codigo 7 (1 1 1) -> Rotina 7: Descarte Sucata Fresa            (P18 -> P21 -> P22)
    ! =========================================================================

    ! Variavel numerica para armazenar o codigo decodificado
    VAR num nRotina := 0;

    ! Ponto inicial seguro (basta mover o robo no Jogging e dar ModPos)
    VAR robtarget pHome := [[400,0,300],[1,0,0,0],[0,0,0,0],[9E9,9E9,9E9,9E9,9E9,9E9]];

    ! -------------------------------------------------------------------------
    ! PROGRAMA PRINCIPAL
    ! -------------------------------------------------------------------------
    PROC main()
        ! 1. Leva o robo para a posicao Home
        MoveJ pHome, v200, fine, tool0;
        SetDO DO10_11, 1; ! Confirma %I0.2 = 1 (Robo em Home Seguro)
        SetDO DO10_10, 0; ! Limpa %I0.1 (Fim de Ciclo)

        WHILE TRUE DO
            ! Garante que o robo sinaliza que esta no Home seguro enquanto aguarda
            SetDO DO10_11, 1;

            ! 2. Aguarda a ordem de partida vinda do CLP (%Q0.6 / DI10_13 = 1)
            WaitDI DI10_13, 1;

            ! Robo sai de Home e entra em operacao (desliga %I0.2)
            SetDO DO10_11, 0;

            ! 3. Decodifica os 3 bits binarios conforme o Ladder:
            !    DI10_9 (peso 1) + DI10_10 (peso 2) + DI10_11 (peso 4)
            nRotina := DI10_9 + (DI10_10 * 2) + (DI10_11 * 4);

            ! 4. Despacha a rotina correspondente
            TEST nRotina
                CASE 1:
                    rRotina1_CargaTorno;
                CASE 2:
                    rRotina2_TornoParaInsp1;
                CASE 3:
                    rRotina3_DescarteSucata1;
                CASE 4:
                    rRotina4_CargaFresa;
                CASE 5:
                    rRotina5_FresaParaInsp2;
                CASE 6:
                    rRotina6_PaletizarFinal;
                CASE 7:
                    rRotina7_DescarteSucata2;
                DEFAULT:
                    ! Se vier valor 0 ou desconhecido, aguarda seguranca
                    WaitTime 0.2;
            ENDTEST

            ! 5. Retorna obrigatoriamente para a posicao Home
            MoveJ pHome, v200, fine, tool0;
            SetDO DO10_11, 1; ! Confirma retorno ao Home (%I0.2)

            ! 6. Dispara o pulso de Handshake de Fim de Ciclo (0.5s na saida DO10_10 / %I0.1 do CLP)
            PulseDO \PLength:=0.5, DO10_10;

            ! 7. Aguarda o CLP desativar o sinal de Start (%Q0.6 / DI10_13 = 0)
            WaitDI DI10_13, 0;

        ENDWHILE
    ENDPROC

    ! -------------------------------------------------------------------------
    ! AS 7 ROTINAS DE MOVIMENTACAO (Insira os pontos de movimento manualmente)
    ! -------------------------------------------------------------------------
    PROC rRotina1_CargaTorno()
        ! Rotina 1: Bancada de Entrada -> Torno Mirac
        ! 1. Translada peca bruta da entrada ate a placa do Torno Mirac
        ! 2. Intertravamento: Aguarda confirmacao do CLP de que a castanha fechou
        WaitDI DI10_12, 1;
        ! 3. Abre a garra e recua com seguranca para Home
        WaitTime 0.5;
    ENDPROC

    PROC rRotina2_TornoParaInsp1()
        ! Rotina 2: Torno Mirac -> Estacao de Inspecao 1 OpenCV
        ! 1. Entra no torno e engata/fecha a garra na peca usinada
        ! 2. Intertravamento: Aguarda confirmacao do CLP de que a castanha abriu
        WaitDI DI10_12, 1;
        ! 3. Puxa a peca da placa e translada com seguranca ate a Inspecao 1
        WaitTime 0.5;
    ENDPROC

    PROC rRotina3_DescarteSucata1()
        ! Rotina 3: Inspecao 1 -> Caixa de Sucata 1
        WaitTime 1.0;
    ENDPROC

    PROC rRotina4_CargaFresa()
        ! Rotina 4: Inspecao 1 -> Fresadora Triac
        ! 1. Translada peca da Inspecao 1 ate a morsa da Fresadora Triac
        ! 2. Intertravamento: Aguarda confirmacao do CLP de que a morsa fechou
        WaitDI DI10_12, 1;
        ! 3. Abre a garra e recua com seguranca para Home
        WaitTime 0.5;
    ENDPROC

    PROC rRotina5_FresaParaInsp2()
        ! Rotina 5: Fresadora Triac -> Cabine de Inspecao 2 OpenCV
        ! 1. Entra na fresa e engata/fecha a garra na peca fresada
        ! 2. Intertravamento: Aguarda confirmacao do CLP de que a morsa abriu
        WaitDI DI10_12, 1;
        ! 3. Puxa a peca da morsa e translada com seguranca ate a Inspecao 2
        WaitTime 0.5;
    ENDPROC

    PROC rRotina6_PaletizarFinal()
        ! Rotina 6: Inspecao 2 -> Palete de Pecas Aprovadas
        WaitTime 1.0;
    ENDPROC

    PROC rRotina7_DescarteSucata2()
        ! Rotina 7: Inspecao 2 -> Caixa de Sucata 2
        WaitTime 1.0;
    ENDPROC

ENDMODULE
