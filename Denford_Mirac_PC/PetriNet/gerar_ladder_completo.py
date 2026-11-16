import sys
import os

# Script gerador sincronizado do ladder PI4_teste.rungs

output_path = os.path.join(os.path.dirname(__file__), '..', '..', 'documentacao', 'Ladder', 'PI4_teste.rungs')
os.makedirs(os.path.dirname(output_path), exist_ok=True)

ladder_content = r"""version: 6
origin: studio
aoi:
  name: PI4_teste
  description: Rede de Petri Espelho 1:1 Selo, Anti-Colisao Porta e Disparo Unico de Rotinas Robo (IFSC)
  parameters:
    - name: EnableIn
      description: Enable Input - System Defined Parameter
      usage: input
      dataType: BOOL
      defaultValue: 1
    - name: EnableOut
      description: Enable Output - System Defined Parameter
      usage: output
      dataType: BOOL
    # --- COMANDO GERAL DE CICLO ---
    - name: T_Start
      description: Botao de Partida / Start do Ciclo
      usage: input
      dataType: BOOL
    # --- SENSOR DE BANCADA E ALIMENTACAO ---
    - name: Sensor_Tarugo_Entrada
      description: Sensor optico de peca presente na bancada de entrada
      usage: input
      dataType: BOOL
    # --- SENSORES DO TORNO CNC DENFORD MIRAC PC ---
    - name: Sensor_PortaTorno_Aberta
      description: Fim de curso indutivo da porta aberta do Torno Mirac
      usage: input
      dataType: BOOL
    - name: Sensor_PortaTorno_Fechada
      description: Fim de curso indutivo da porta fechada do Torno Mirac
      usage: input
      dataType: BOOL
    - name: LinuxCNC_FimTorneamento_M30
      description: Retorno LinuxCNC fim de torneamento M30 (halui.program.is-idle)
      usage: input
      dataType: BOOL
    # --- SENSORES DA FRESADORA CNC DENFORD TRIAC ---
    - name: Sensor_PortaFresa_Aberta
      description: Fim de curso indutivo da porta aberta da Fresadora Triac
      usage: input
      dataType: BOOL
    - name: Sensor_PortaFresa_Fechada
      description: Fim de curso indutivo da porta fechada da Fresadora Triac
      usage: input
      dataType: BOOL
    - name: LinuxCNC_FimFresamento_M30
      description: Retorno LinuxCNC fim de furacao M30 (halui.program.is-idle)
      usage: input
      dataType: BOOL
    # --- RETORNOS FISICOS DO ROBO ABB IRC5 (MODULO DSQC 652 / HANDSHAKE) ---
    - name: Robo_Handshake_DO10_1
      description: Retorno fisico DO10_1 do Robo ABB (entrada %I0.1 do CLP) confirmando fim da movimentacao programada
      usage: input
      dataType: BOOL
    - name: Robo_Em_Home_DO10_2
      description: Retorno fisico DO10_2 do Robo ABB (entrada %I0.2 do CLP) confirmando robo em posicao segura Home
      usage: input
      dataType: BOOL
    # --- FLAGS DAS ESTACOES DE VISAO COMPUTACIONAL OPENCV ---
    - name: OpenCV_Torno_Aprovado_OK1
      description: Flag OpenCV Inspecao 1 Aprovada (diametros e tolerancias OK)
      usage: input
      dataType: BOOL
    - name: OpenCV_Torno_Reprovado_NOK1
      description: Flag OpenCV Inspecao 1 Reprovada (fora de cota -> Sucata 1)
      usage: input
      dataType: BOOL
    - name: OpenCV_Final_Aprovado_OK2
      description: Flag OpenCV Inspecao 2 Aprovada (4 furos conformes -> Palete OK)
      usage: input
      dataType: BOOL
    - name: OpenCV_Final_Reprovado_NOK2
      description: Flag OpenCV Inspecao 2 Reprovada (defeito furacao -> Sucata 2)
      usage: input
      dataType: BOOL
    # ==============================================================================
    # SAIDAS FISICAS E COMANDOS DE ATUADORES DA CELULA DE MANUFATURA
    # ==============================================================================
    # --- ATUADORES DO TORNO CNC DENFORD MIRAC PC ---
    - name: Out_Torno_AbrePorta
      description: Comando eletrovalvula pneumatica para abrir porta do Torno Mirac
      usage: output
      dataType: BOOL
    - name: Out_Torno_FechaPorta
      description: Comando eletrovalvula pneumatica para fechar porta do Torno Mirac (Intertravado com Robo em Home)
      usage: output
      dataType: BOOL
    - name: Out_Torno_AbreCastanha
      description: Comando eletrovalvula pneumatica para abrir placa de castanhas
      usage: output
      dataType: BOOL
    - name: Out_Torno_FechaCastanha
      description: Comando eletrovalvula pneumatica para fechar e travar castanhas
      usage: output
      dataType: BOOL
    - name: Out_LinuxCNC_Torneamento_Start
      description: Disparo de inicio de usinagem G-code no LinuxCNC do Torno
      usage: output
      dataType: BOOL
    # --- ATUADORES DA FRESADORA CNC DENFORD TRIAC ---
    - name: Out_Fresa_AbrePorta
      description: Comando eletrovalvula pneumatica para abrir porta da Fresadora
      usage: output
      dataType: BOOL
    - name: Out_Fresa_FechaPorta
      description: Comando eletrovalvula pneumatica para fechar porta da Fresadora (Intertravado com Robo em Home)
      usage: output
      dataType: BOOL
    - name: Out_Fresa_AbreMorsa
      description: Comando eletrovalvula pneumatica para abrir morsa da Fresadora
      usage: output
      dataType: BOOL
    - name: Out_Fresa_FechaMorsa
      description: Comando eletrovalvula pneumatica para travar morsa da Fresadora
      usage: output
      dataType: BOOL
    - name: Out_LinuxCNC_Fresamento_Start
      description: Disparo de inicio de furacao G-code no LinuxCNC da Fresadora
      usage: output
      dataType: BOOL
    # --- INTERFACE DE I/O FISICO COM ROBO ABB IRC5 (DSQC 652: %Q0.2 a %Q0.6) ---
    - name: Out_Robo_Bit0_Q0_2
      description: Saida fisica %Q0.2 (DI10_9 no Robo) - Bit 0 de selecao de rotina
      usage: output
      dataType: BOOL
    - name: Out_Robo_Bit1_Q0_3
      description: Saida fisica %Q0.3 (DI10_10 no Robo) - Bit 1 de selecao de rotina
      usage: output
      dataType: BOOL
    - name: Out_Robo_Bit2_Q0_4
      description: Saida fisica %Q0.4 (DI10_11 no Robo) - Bit 2 de selecao de rotina
      usage: output
      dataType: BOOL
    - name: Out_Robo_Bit3_Q0_5
      description: Saida fisica %Q0.5 (DI10_12 no Robo) - Bit 3 de selecao de rotina
      usage: output
      dataType: BOOL
    - name: Out_Robo_Start_Q0_6
      description: Saida fisica %Q0.6 (DI10_13 no Robo) - Habilitacao / Start de Rotina
      usage: output
      dataType: BOOL
    # --- GATILHOS DAS ESTACOES DE VISAO COMPUTACIONAL OPENCV ---
    - name: Out_OpenCV_Trigger_Insp1
      description: Gatilho de disparo de captura e analise na Estacao de Visao 1
      usage: output
      dataType: BOOL
    - name: Out_OpenCV_Trigger_Insp2
      description: Gatilho de disparo de captura e analise na Cabine de Visao 2
      usage: output
      dataType: BOOL
    # --- SAIDAS DE MONITORAMENTO DOS PRINCIPAIS RECURSOS E ETAPAS ---
    - name: M0
      description: Memoria P0 (Peca Detectada na Entrada)
      usage: output
      dataType: BOOL
    - name: M1
      description: Memoria P1 (Robo ABB Livre / Standby em Home)
      usage: output
      dataType: BOOL
    - name: M2
      description: Memoria P2 (Robo ABB Operando / Em Movimento)
      usage: output
      dataType: BOOL
    - name: M3
      description: Memoria P3 (Torno Mirac Livre / Aguardando Carga)
      usage: output
      dataType: BOOL
    - name: M5
      description: Memoria P5 (Torneamento em Andamento no LinuxCNC)
      usage: output
      dataType: BOOL
    - name: M6
      description: Memoria P6 (Torneamento Concluido / Aguarda Descarga)
      usage: output
      dataType: BOOL
    - name: M7
      description: Memoria P7 (Estacao Inspecao 1 Livre)
      usage: output
      dataType: BOOL
    - name: M9
      description: Memoria P9 (Inspecao Dimensional 1 OpenCV em Andamento)
      usage: output
      dataType: BOOL
    - name: M11
      description: Memoria P11 (Caixa de Sucata 1 do Torno)
      usage: output
      dataType: BOOL
    - name: M12
      description: Memoria P12 (Fresadora Triac Livre / Aguardando Carga)
      usage: output
      dataType: BOOL
    - name: M14
      description: Memoria P14 (Fresamento dos 4 Furos em Andamento)
      usage: output
      dataType: BOOL
    - name: M15
      description: Memoria P15 (Fresamento Concluido / Aguarda Descarga)
      usage: output
      dataType: BOOL
    - name: M16
      description: Memoria P16 (Cabine Inspecao 2 Livre)
      usage: output
      dataType: BOOL
    - name: M18
      description: Memoria P18 (Inspecao Final 2 OpenCV em Andamento)
      usage: output
      dataType: BOOL
    - name: M20
      description: Memoria P20 (Palete de Pecas Aprovadas Conformes)
      usage: output
      dataType: BOOL
    - name: M22
      description: Memoria P22 (Caixa de Sucata 2 da Fresa)
      usage: output
      dataType: BOOL
  localTags:
    # --- TEMPORIZADORES DE 2s PARA ATUADORES SEM SENSOR DE CURSO FISICO ---
    - name: Timer_Castanha_Abre
      description: Temporizador 2s para abertura completa da placa do Torno
      dataType: TIMER
    - name: Timer_Castanha_Fecha
      description: Temporizador 2s para aperto seguro da peca nas castanhas
      dataType: TIMER
    - name: Timer_Castanha_Descarga
      description: Temporizador 2s para desaperto das castanhas na descarga
      dataType: TIMER
    - name: Timer_Morsa_Abre
      description: Temporizador 2s para abertura completa da morsa da Fresa
      dataType: TIMER
    - name: Timer_Morsa_Fecha
      description: Temporizador 2s para aperto seguro da peca na morsa da Fresa
      dataType: TIMER
    - name: Timer_Morsa_Descarga
      description: Temporizador 2s para desaperto da morsa na descarga da Fresa
      dataType: TIMER
    # --- TAGS BOOLEANAS DAS CONDICOES DE TRANSICAO (COMPOSICAO DE SENSORES) ---
    - name: T0
      description: Transicao T0 (Partida de ciclo com peca na entrada)
      dataType: BOOL
    - name: T0_1
      description: Transicao T0_1 (Porta Torno aberta + Castanha aberta via Timer 2s)
      dataType: BOOL
    - name: T0_2
      description: Transicao T0_2 (Robo posicionou peca nas castanhas via DO10_1)
      dataType: BOOL
    - name: T1
      description: Transicao T1 (Castanha fechada via Timer 2s + Porta fechada + Robo Home DO10_2)
      dataType: BOOL
    - name: T2
      description: Transicao T2 (Fim Torneamento LinuxCNC M30 + Porta Torno aberta)
      dataType: BOOL
    - name: T3
      description: Transicao T3 (Torno pronto para descarga + Porta aberta)
      dataType: BOOL
    - name: T3_1
      description: Transicao T3_1 (Robo travou garra via DO10_1 + Castanha aberta via Timer 2s)
      dataType: BOOL
    - name: T3_2
      description: Transicao T3_2 (Robo posicionou peca no berco da Visao 1 via DO10_1)
      dataType: BOOL
    - name: T4
      description: Transicao T4 (Robo recuado em Home DO10_2 -> Dispara Inspecao 1)
      dataType: BOOL
    - name: T5
      description: Transicao T5 (Decisao NOK 1 -> Peca reprovada no Torno)
      dataType: BOOL
    - name: T5_1
      description: Transicao T5_1 (Robo travou garra sobre Refugo 1 via DO10_1)
      dataType: BOOL
    - name: T5_2
      description: Transicao T5_2 (Robo posicionado sobre calha Sucata 1 via DO10_1)
      dataType: BOOL
    - name: T6
      description: Transicao T6 (Refugo solto + Robo em Home DO10_2 -> Libera Insp 1)
      dataType: BOOL
    - name: T7
      description: Transicao T7 (Decisao OK 1 -> Peca aprovada no Torno para Fresa)
      dataType: BOOL
    - name: T7_1
      description: Transicao T7_1 (Morsa Fresa aberta via Timer 2s + Porta Fresa aberta)
      dataType: BOOL
    - name: T7_2
      description: Transicao T7_2 (Robo posicionou peca na morsa da Fresa via DO10_1)
      dataType: BOOL
    - name: T8
      description: Transicao T8 (Morsa travada via Timer 2s + Porta Fresa fechada + Robo Home DO10_2)
      dataType: BOOL
    - name: T9
      description: Transicao T9 (Fim Fresamento LinuxCNC M30 + Porta Fresa aberta)
      dataType: BOOL
    - name: T10
      description: Transicao T10 (Fresa pronta para descarga + Porta aberta)
      dataType: BOOL
    - name: T10_1
      description: Transicao T10_1 (Robo travou garra via DO10_1 + Morsa aberta via Timer 2s)
      dataType: BOOL
    - name: T10_2
      description: Transicao T10_2 (Robo posicionou peca na mesa da Visao 2 via DO10_1)
      dataType: BOOL
    - name: T11
      description: Transicao T11 (Robo recuado em Home DO10_2 -> Dispara Inspecao 2)
      dataType: BOOL
    - name: T12
      description: Transicao T12 (Decisao OK 2 -> Peca aprovada final para Palete)
      dataType: BOOL
    - name: T12_1
      description: Transicao T12_1 (Robo travou garra sobre peca aprovada via DO10_1)
      dataType: BOOL
    - name: T12_2
      description: Transicao T12_2 (Robo posicionado sobre o Palete OK via DO10_1)
      dataType: BOOL
    - name: T13
      description: Transicao T13 (Peca entregue + Robo em Home DO10_2 -> Concluido)
      dataType: BOOL
    - name: T14
      description: Transicao T14 (Decisao NOK 2 -> Peca reprovada na furacao)
      dataType: BOOL
    - name: T14_1
      description: Transicao T14_1 (Robo travou garra sobre Refugo 2 via DO10_1)
      dataType: BOOL
    - name: T14_2
      description: Transicao T14_2 (Robo posicionado sobre calha Sucata 2 via DO10_1)
      dataType: BOOL
    - name: T15
      description: Transicao T15 (Refugo 2 solto + Robo em Home DO10_2 -> Libera Insp 2)
      dataType: BOOL
    # --- FLAGS LOCAIS DE ROTINAS DO ROBO ABB ---
    - name: Rotina1_Carga_Torno
      description: Flag ativa durante a tarefa de carga do Torno Mirac
      dataType: BOOL
    - name: Rotina2_Descarga_Torno
      description: Flag ativa durante a tarefa de descarregamento do Torno p/ Visao 1
      dataType: BOOL
    - name: Rotina3_Descarte_Sucata1
      description: Flag ativa durante o descarte de peca reprovada na Sucata 1
      dataType: BOOL
    - name: Rotina4_Carga_Fresa
      description: Flag ativa durante a tarefa de carga da Fresadora Triac
      dataType: BOOL
    - name: Rotina5_Descarga_Fresa
      description: Flag ativa durante o descarregamento da Fresa p/ Visao 2
      dataType: BOOL
    - name: Rotina6_Entrega_Palete_OK
      description: Flag ativa durante a entrega no Palete de Pecas Aprovadas
      dataType: BOOL
    - name: Rotina7_Descarte_Sucata2
      description: Flag ativa durante o descarte de peca defeituosa na Sucata 2
      dataType: BOOL
    # --- MEMORIAS DE ESTADOS DO PROCESSO (SELO M_n) ---
    - name: M4_1
      description: Memoria P4_1 (Torno - Abre Porta e Castanha)
      dataType: BOOL
    - name: M4_2
      description: Memoria P4_2 (Torno - Robo Alimenta Peca)
      dataType: BOOL
    - name: M4_3
      description: Memoria P4_3 (Torno - Fecha Castanha e Porta)
      dataType: BOOL
    - name: M8_1
      description: Memoria P8_1 (Torno - Robo Pega e Abre Placa)
      dataType: BOOL
    - name: M8_2
      description: Memoria P8_2 (Descarga Torno - Leva p/ Insp 1)
      dataType: BOOL
    - name: M8_3
      description: Memoria P8_3 (Descarga Torno - Solta no Berco e Home)
      dataType: BOOL
    - name: M10_1
      description: Memoria P10_1 (Sucata 1 - Robo Pega Refugo)
      dataType: BOOL
    - name: M10_2
      description: Memoria P10_2 (Sucata 1 - Robo Leva p/ Descarte)
      dataType: BOOL
    - name: M10_3
      description: Memoria P10_3 (Sucata 1 - Robo Solta e Volta Home)
      dataType: BOOL
    - name: M13_1
      description: Memoria P13_1 (Fresa - Abre Porta e Morsa)
      dataType: BOOL
    - name: M13_2
      description: Memoria P13_2 (Fresa - Robo Alimenta Peca)
      dataType: BOOL
    - name: M13_3
      description: Memoria P13_3 (Fresa - Fecha Morsa e Porta)
      dataType: BOOL
    - name: M17_1
      description: Memoria P17_1 (Fresa - Robo Pega e Abre Morsa)
      dataType: BOOL
    - name: M17_2
      description: Memoria P17_2 (Descarga Fresa - Leva p/ Insp 2)
      dataType: BOOL
    - name: M17_3
      description: Memoria P17_3 (Descarga Fresa - Solta na Mesa e Home)
      dataType: BOOL
    - name: M19_1
      description: Memoria P19_1 (Palete OK - Robo Pega Peca Aprovada)
      dataType: BOOL
    - name: M19_2
      description: Memoria P19_2 (Palete OK - Robo Leva ao Palete)
      dataType: BOOL
    - name: M19_3
      description: Memoria P19_3 (Palete OK - Robo Solta e Volta Home)
      dataType: BOOL
    - name: M21_1
      description: Memoria P21_1 (Sucata 2 - Robo Pega Refugo)
      dataType: BOOL
    - name: M21_2
      description: Memoria P21_2 (Sucata 2 - Robo Leva p/ Descarte)
      dataType: BOOL
    - name: M21_3
      description: Memoria P21_3 (Sucata 2 - Robo Solta e Volta Home)
      dataType: BOOL
  routines:
    Logic:
      type: ld
      content: |-
        // ==============================================================================
        // 1. TEMPORIZADORES DE 2s PARA ATUADORES PNEUMATICOS SEM SENSOR DE CURSO FISICO
        // ==============================================================================
        XIC(M4_1)TON(Timer_Castanha_Abre,2000,0);
        XIC(M4_3)TON(Timer_Castanha_Fecha,2000,0);
        XIC(M8_1)TON(Timer_Castanha_Descarga,2000,0);
        XIC(M13_1)TON(Timer_Morsa_Abre,2000,0);
        XIC(M13_3)TON(Timer_Morsa_Fecha,2000,0);
        XIC(M17_1)TON(Timer_Morsa_Descarga,2000,0);
        // ==============================================================================
        // 2. RUNGS DE AVALIACAO DAS TRANSIÇÕES (SENSORES REAIS + HANDSHAKE ROBO ABB)
        // ==============================================================================
        [XIC(T_Start)XIC(Sensor_Tarugo_Entrada)]OTE(T0);
        [XIC(Timer_Castanha_Abre.DN)XIC(Sensor_PortaTorno_Aberta)]OTE(T0_1);
        XIC(Robo_Handshake_DO10_1)OTE(T0_2);
        [XIC(Timer_Castanha_Fecha.DN)XIC(Sensor_PortaTorno_Fechada)XIC(Robo_Em_Home_DO10_2)]OTE(T1);
        [XIC(LinuxCNC_FimTorneamento_M30)XIC(Sensor_PortaTorno_Aberta)]OTE(T2);
        XIC(Sensor_PortaTorno_Aberta)OTE(T3);
        [XIC(Robo_Handshake_DO10_1)XIC(Timer_Castanha_Descarga.DN)]OTE(T3_1);
        XIC(Robo_Handshake_DO10_1)OTE(T3_2);
        XIC(Robo_Em_Home_DO10_2)OTE(T4);
        XIC(OpenCV_Torno_Reprovado_NOK1)OTE(T5);
        XIC(Robo_Handshake_DO10_1)OTE(T5_1);
        XIC(Robo_Handshake_DO10_1)OTE(T5_2);
        XIC(Robo_Em_Home_DO10_2)OTE(T6);
        XIC(OpenCV_Torno_Aprovado_OK1)OTE(T7);
        [XIC(Timer_Morsa_Abre.DN)XIC(Sensor_PortaFresa_Aberta)]OTE(T7_1);
        XIC(Robo_Handshake_DO10_1)OTE(T7_2);
        [XIC(Timer_Morsa_Fecha.DN)XIC(Sensor_PortaFresa_Fechada)XIC(Robo_Em_Home_DO10_2)]OTE(T8);
        [XIC(LinuxCNC_FimFresamento_M30)XIC(Sensor_PortaFresa_Aberta)]OTE(T9);
        XIC(Sensor_PortaFresa_Aberta)OTE(T10);
        [XIC(Robo_Handshake_DO10_1)XIC(Timer_Morsa_Descarga.DN)]OTE(T10_1);
        XIC(Robo_Handshake_DO10_1)OTE(T10_2);
        XIC(Robo_Em_Home_DO10_2)OTE(T11);
        XIC(OpenCV_Final_Aprovado_OK2)OTE(T12);
        XIC(Robo_Handshake_DO10_1)OTE(T12_1);
        XIC(Robo_Handshake_DO10_1)OTE(T12_2);
        XIC(Robo_Em_Home_DO10_2)OTE(T13);
        XIC(OpenCV_Final_Reprovado_NOK2)OTE(T14);
        XIC(Robo_Handshake_DO10_1)OTE(T14_1);
        XIC(Robo_Handshake_DO10_1)OTE(T14_2);
        XIC(Robo_Em_Home_DO10_2)OTE(T15);
        // ==============================================================================
        // 3. RECURSOS COMPARTILHADOS E INTERTRAVAMENTOS DA CELULA (REDE DE PETRI)
        // ==============================================================================
        [XIC(T0),XIC(M0)]XIO(M4_1)OTE(M0);
        [XIO(M4_1)XIO(M4_2)XIO(M4_3)XIO(M5)XIO(M6)XIO(M8_1)OTE(M3),XIO(M8_2)XIO(M8_3)XIO(M9)XIO(M10_1)XIO(M13_1)OTE(M7)];
        [XIO(M13_1)XIO(M13_2)XIO(M13_3)XIO(M14)XIO(M15)XIO(M17_1)OTE(M12),XIO(M17_2)XIO(M17_3)XIO(M18)XIO(M19_1)XIO(M21_1)OTE(M16)];
        // Comutação do Robô: Operando M2 e Livre M1 (Invariante M1 + M2 = 1)
        [XIC(M4_1),XIC(M4_2),XIC(M4_3),XIC(M8_1),XIC(M8_2),XIC(M8_3),XIC(M10_1),XIC(M10_2),XIC(M10_3),XIC(M13_1),XIC(M13_2),XIC(M13_3),XIC(M17_1),XIC(M17_2),XIC(M17_3),XIC(M19_1),XIC(M19_2),XIC(M19_3),XIC(M21_1),XIC(M21_2),XIC(M21_3)]OTE(M2);
        XIO(M2)OTE(M1);
        // ==============================================================================
        // 4. ETAPA 1: CARGA E USINAGEM DO TORNO MIRAC (METODO DO SELO)
        // ==============================================================================
        [XIC(M0)XIC(M1)XIC(M3)XIC(T0),XIC(M4_1)]XIO(M4_2)OTE(M4_1);
        [XIC(M4_1)XIC(T0_1),XIC(M4_2)]XIO(M4_3)OTE(M4_2);
        [XIC(M4_2)XIC(T0_2),XIC(M4_3)]XIO(M5)OTE(M4_3);
        [XIC(M4_3)XIC(T1),XIC(M5)]XIO(M6)OTE(M5);
        [XIC(M5)XIC(T2),XIC(M6)]XIO(M8_1)OTE(M6);
        // ==============================================================================
        // 5. ETAPA 2: DESCARGA TORNO -> INSP 1 (LIBERA TORNO P3 NO PASSO M8_2)
        // ==============================================================================
        [XIC(M6)XIC(M1)XIC(M7)XIC(T3),XIC(M8_1)]XIO(M8_2)OTE(M8_1);
        [XIC(M8_1)XIC(T3_1),XIC(M8_2)]XIO(M8_3)OTE(M8_2);
        [XIC(M8_2)XIC(T3_2),XIC(M8_3)]XIO(M9)OTE(M8_3);
        [XIC(M8_3)XIC(T4),XIC(M9)]XIO(M10_1)XIO(M13_1)OTE(M9);
        // ==============================================================================
        // 6. BIFURCACAO 1: REPROVADO NO TORNO -> SUCATA 1 (NOK 1)
        // ==============================================================================
        [XIC(M9)XIC(M1)XIC(T5),XIC(M10_1)]XIO(M10_2)OTE(M10_1);
        [XIC(M10_1)XIC(T5_1),XIC(M10_2)]XIO(M10_3)OTE(M10_2);
        [XIC(M10_2)XIC(T5_2),XIC(M10_3)]XIO(M11)OTE(M10_3);
        [XIC(M10_3)XIC(T6),XIC(M11)]OTE(M11);
        // ==============================================================================
        // 7. ETAPA 3: APROVADO TORNO -> CARGA E USINAGEM FRESA TRIAC (OK 1)
        // ==============================================================================
        [XIC(M9)XIC(M1)XIC(M12)XIC(T7),XIC(M13_1)]XIO(M13_2)OTE(M13_1);
        [XIC(M13_1)XIC(T7_1),XIC(M13_2)]XIO(M13_3)OTE(M13_2);
        [XIC(M13_2)XIC(T7_2),XIC(M13_3)]XIO(M14)OTE(M13_3);
        [XIC(M13_3)XIC(T8),XIC(M14)]XIO(M15)OTE(M14);
        [XIC(M14)XIC(T9),XIC(M15)]XIO(M17_1)OTE(M15);
        // ==============================================================================
        // 8. ETAPA 4: DESCARGA FRESA -> INSP 2 (LIBERA FRESA P12 NO PASSO M17_2)
        // ==============================================================================
        [XIC(M15)XIC(M1)XIC(M16)XIC(T10),XIC(M17_1)]XIO(M17_2)OTE(M17_1);
        [XIC(M17_1)XIC(T10_1),XIC(M17_2)]XIO(M17_3)OTE(M17_2);
        [XIC(M17_2)XIC(T10_2),XIC(M17_3)]XIO(M18)OTE(M17_3);
        [XIC(M17_3)XIC(T11),XIC(M18)]XIO(M19_1)XIO(M21_1)OTE(M18);
        // ==============================================================================
        // 9. BIFURCACAO 2: APROVADO FINAL -> PALETE DE PECAS BOAS (OK 2)
        // ==============================================================================
        [XIC(M18)XIC(M1)XIC(T12),XIC(M19_1)]XIO(M19_2)OTE(M19_1);
        [XIC(M19_1)XIC(T12_1),XIC(M19_2)]XIO(M19_3)OTE(M19_2);
        [XIC(M19_2)XIC(T12_2),XIC(M19_3)]XIO(M20)OTE(M19_3);
        [XIC(M19_3)XIC(T13),XIC(M20)]OTE(M20);
        // ==============================================================================
        // 10. BIFURCACAO 2: REPROVADO NA FRESA -> SUCATA 2 (NOK 2)
        // ==============================================================================
        [XIC(M18)XIC(M1)XIC(T14),XIC(M21_1)]XIO(M21_2)OTE(M21_1);
        [XIC(M21_1)XIC(T14_1),XIC(M21_2)]XIO(M21_3)OTE(M21_2);
        [XIC(M21_2)XIC(T14_2),XIC(M21_3)]XIO(M22)OTE(M21_3);
        [XIC(M21_3)XIC(T15),XIC(M22)]OTE(M22);
        // ==============================================================================
        // 11. MAPEAMENTO DE SAIDAS FISICAS E ATUADORES REAIS DA CELULA
        // ==============================================================================
        // --- BLOCO A: ATUADORES DO TORNO CNC DENFORD MIRAC PC ---
        [XIC(M4_1),XIC(M6)]OTE(Out_Torno_AbrePorta);
        // A porta do Torno SÓ fecha com robo confirmado fora em Home (Intertravamento de Seguranca):
        [XIC(M4_3)XIC(Robo_Em_Home_DO10_2),XIC(M5)]OTE(Out_Torno_FechaPorta);
        [XIC(M4_1),XIC(M8_1)]OTE(Out_Torno_AbreCastanha);
        [XIC(M4_3),XIC(M5)]OTE(Out_Torno_FechaCastanha);
        [XIC(M5)XIC(Sensor_PortaTorno_Fechada)]OTE(Out_LinuxCNC_Torneamento_Start);
        // --- BLOCO B: ATUADORES DA FRESADORA CNC DENFORD TRIAC ---
        [XIC(M13_1),XIC(M15)]OTE(Out_Fresa_AbrePorta);
        // A porta da Fresa SÓ fecha com robo confirmado fora em Home (Intertravamento de Seguranca):
        [XIC(M13_3)XIC(Robo_Em_Home_DO10_2),XIC(M14)]OTE(Out_Fresa_FechaPorta);
        [XIC(M13_1),XIC(M17_1)]OTE(Out_Fresa_AbreMorsa);
        [XIC(M13_3),XIC(M14)]OTE(Out_Fresa_FechaMorsa);
        [XIC(M14)XIC(Sensor_PortaFresa_Fechada)]OTE(Out_LinuxCNC_Fresamento_Start);
        // --- BLOCO C: IDENTIFICACAO MODULAR DE ROTINAS DO ROBO (DISPARO UNICO + PORTA ABERTA) ---
        // Rotina 1: Carga Torno (Disparo unico condicionado a porta do Torno ABERTA)
        [XIC(M4_2)XIC(Sensor_PortaTorno_Aberta)]OTE(Rotina1_Carga_Torno);
        // Rotina 2: Descarga Torno p/ Visao 1 (Disparo unico condicionado a porta do Torno ABERTA)
        [XIC(M8_2)XIC(Sensor_PortaTorno_Aberta)]OTE(Rotina2_Descarga_Torno);
        // Rotina 3: Descarte Sucata 1 (Disparo unico fora das maquinas)
        XIC(M10_2)OTE(Rotina3_Descarte_Sucata1);
        // Rotina 4: Carga Fresa (Disparo unico condicionado a porta da Fresa ABERTA)
        [XIC(M13_2)XIC(Sensor_PortaFresa_Aberta)]OTE(Rotina4_Carga_Fresa);
        // Rotina 5: Descarga Fresa p/ Visao 2 (Disparo unico condicionado a porta da Fresa ABERTA)
        [XIC(M17_2)XIC(Sensor_PortaFresa_Aberta)]OTE(Rotina5_Descarga_Fresa);
        // Rotina 6: Entrega Palete OK (Disparo unico fora das maquinas)
        XIC(M19_2)OTE(Rotina6_Entrega_Palete_OK);
        // Rotina 7: Descarte Sucata 2 (Disparo unico fora das maquinas)
        XIC(M21_2)OTE(Rotina7_Descarte_Sucata2);
        // --- BLOCO D: ACIONAMENTO DOS 5 PINOS FISICOS DA PLACA DSQC 652 (%Q0.2 a %Q0.6) ---
        // %Q0.2 (Bit 0): Rotinas com codigo binario impar (1, 3, 5 e 7)
        [XIC(Rotina1_Carga_Torno),XIC(Rotina3_Descarte_Sucata1),XIC(Rotina5_Descarga_Fresa),XIC(Rotina7_Descarte_Sucata2)]OTE(Out_Robo_Bit0_Q0_2);
        // %Q0.3 (Bit 1): Rotinas 2, 3, 6 e 7
        [XIC(Rotina2_Descarga_Torno),XIC(Rotina3_Descarte_Sucata1),XIC(Rotina6_Entrega_Palete_OK),XIC(Rotina7_Descarte_Sucata2)]OTE(Out_Robo_Bit1_Q0_3);
        // %Q0.4 (Bit 2): Rotinas 4, 5, 6 e 7
        [XIC(Rotina4_Carga_Fresa),XIC(Rotina5_Descarga_Fresa),XIC(Rotina6_Entrega_Palete_OK),XIC(Rotina7_Descarte_Sucata2)]OTE(Out_Robo_Bit2_Q0_4);
        // %Q0.5 (Bit 3): Reservado
        XIO(EnableIn)OTE(Out_Robo_Bit3_Q0_5);
        // %Q0.6 (Strobe / Start): Habilita o robo enquanto houver tarefa ativa
        XIC(M2)OTE(Out_Robo_Start_Q0_6);
        // --- BLOCO E: GATILHOS DAS ESTACOES DE VISAO COMPUTACIONAL OPENCV ---
        [XIC(M9)XIC(Robo_Em_Home_DO10_2)]OTE(Out_OpenCV_Trigger_Insp1);
        [XIC(M18)XIC(Robo_Em_Home_DO10_2)]OTE(Out_OpenCV_Trigger_Insp2);
"""

with open(output_path, 'w', encoding='utf-8') as f:
    f.write(ladder_content)

print(f"Ladder salvo com sucesso em: {output_path}")
