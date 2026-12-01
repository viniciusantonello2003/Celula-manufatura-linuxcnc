import sys
import os

# Script gerador sincronizado do ladder PI4_teste.rungs

output_path = os.path.join(os.path.dirname(__file__), '..', '..', 'documentacao', 'Ladder', 'PI4_teste.rungs')
os.makedirs(os.path.dirname(output_path), exist_ok=True)

ladder_content = r"""version: 6
origin: studio
aoi:
  name: PI4_teste
  description: Rede de Petri Espelho 1:1 Selo, Anti-Colisao Porta e Rotinas Modulares Robo (IFSC)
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
    # --- BOTOES E COMANDOS DE SEGURANCA E PAUSA (NR-12 / IEC 60204-1) ---
    - name: Botao_Emergencia_NF
      description: Botao de Parada de Emergencia Cogumelo (Contato NF - Normal Fechado, 1 = Seguro, 0 = Acionado)
      usage: input
      dataType: BOOL
    - name: Botao_Reset_Rearme
      description: Botao de Rearme / Reset do Circuito de Seguranca (Contato NA - Normal Aberto)
      usage: input
      dataType: BOOL
    - name: Botao_Pausa
      description: Botao de Pausa de Ciclo Operacional (Contato NA - Normal Aberto)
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
    # --- RETORNOS FISICOS DO ROBO ABB (PLACA DSQC 652: %I0.1 E %I0.2) ---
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
    # --- CONFIRMACOES MANUAIS DE TEMPO / FIM DE CURSO PNEUMATICO ---
    - name: Timer_Castanha_Abre
      description: Confirmacao manual / Fim de curso placa do Torno Aberta
      usage: input
      dataType: BOOL
    - name: Timer_Castanha_Fecha
      description: Confirmacao manual / Fim de curso placa do Torno Fechada
      usage: input
      dataType: BOOL
    - name: Timer_Castanha_Descarga
      description: Confirmacao manual / Fim de curso placa do Torno Aberta na Descarga
      usage: input
      dataType: BOOL
    - name: Timer_Morsa_Abre
      description: Confirmacao manual / Fim de curso morsa da Fresa Aberta
      usage: input
      dataType: BOOL
    - name: Timer_Morsa_Fecha
      description: Confirmacao manual / Fim de curso morsa da Fresa Fechada
      usage: input
      dataType: BOOL
    - name: Timer_Morsa_Descarga
      description: Confirmacao manual / Fim de curso morsa da Fresa Aberta na Descarga
      usage: input
      dataType: BOOL
    # ==============================================================================
    # SAIDAS FISICAS E COMANDOS DE ATUADORES DA CELULA DE MANUFATURA
    # ==============================================================================
    # --- ATUADORES DO TORNO CNC DENFORD MIRAC PC ---
    - name: Out_Sinalizacao_Emergencia
      description: Saida fisica de alarme / torre luminosa indicando Parada de Emergencia ativa
      usage: output
      dataType: BOOL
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
    # --- FLAG DO CIRCUITO DE SEGURANCA ARMADO ---
    - name: Circuito_Seguranca_OK
      description: Flag interna de seguranca armada e ciclo autorizado (NR-12 / IEC 60204-1)
      dataType: BOOL
    # --- TAGS BOOLEANAS DAS CONDICOES DE TRANSICAO COMPOSTAS (COMPOSICAO DE SENSORES) ---
    - name: T0
      description: Transicao T0 (Partida de ciclo com peca na entrada)
      dataType: BOOL
    - name: T0_1
      description: Transicao T0_1 (Porta Torno aberta + Castanha aberta via Timer 2s)
      dataType: BOOL
    - name: T1
      description: Transicao T1 (Castanha fechada via Timer 2s + Porta fechada + Robo Home DO10_2)
      dataType: BOOL
    - name: T3_2
      description: Transicao T3_2 (Placa aberta via Timer 2s + Robo posicionou na Visao 1 via DO10_1)
      dataType: BOOL
    - name: T7_1
      description: Transicao T7_1 (Morsa Fresa aberta via Timer 2s + Porta Fresa aberta)
      dataType: BOOL
    - name: T8
      description: Transicao T8 (Morsa travada via Timer 2s + Porta Fresa fechada + Robo Home DO10_2)
      dataType: BOOL
    - name: T10_2
      description: Transicao T10_2 (Morsa aberta via Timer 2s + Robo posicionou na Visao 2 via DO10_1)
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
      description: Memoria P8_1 (Torno - Robo Engata Garra na Peca)
      dataType: BOOL
    - name: M8_2
      description: Memoria P8_2 (Descarga Torno - Placa Abre e Leva p/ Insp 1)
      dataType: BOOL
    - name: M8_3
      description: Memoria P8_3 (Descarga Torno - Solta no Berco e Home)
      dataType: BOOL
    - name: M10
      description: Memoria P10 (Sucata 1 - Robo Descarta Refugo do Torno)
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
      description: Memoria P17_1 (Fresa - Robo Engata Garra na Peca)
      dataType: BOOL
    - name: M17_2
      description: Memoria P17_2 (Descarga Fresa - Morsa Abre e Leva p/ Insp 2)
      dataType: BOOL
    - name: M17_3
      description: Memoria P17_3 (Descarga Fresa - Solta na Mesa e Home)
      dataType: BOOL
    - name: M19
      description: Memoria P19 (Palete OK - Robo Paletiza Peca Aprovada)
      dataType: BOOL
    - name: M21
      description: Memoria P21 (Sucata 2 - Robo Descarta Refugo da Fresa)
      dataType: BOOL
  routines:
    Logic:
      type: ld
      content: |-
        // ==============================================================================
        // 0. GESTAO DO CIRCUITO DE SEGURANCA, PAUSA E REARME (NR-12 / IEC 60204-1)
        // ==============================================================================
        [XIC(Botao_Reset_Rearme),XIC(Circuito_Seguranca_OK)]XIC(Botao_Emergencia_NF)XIO(Botao_Pausa)OTE(Circuito_Seguranca_OK);
        XIO(Circuito_Seguranca_OK)OTE(Out_Sinalizacao_Emergencia);

        // ==============================================================================
        // 1. AVALIACAO DAS TRANSICOES COMPOSTAS (CONDICIONADAS AO CIRCUITO DE SEGURANCA)
        // ==============================================================================
        XIC(Circuito_Seguranca_OK)XIC(T_Start)XIC(Sensor_Tarugo_Entrada)OTE(T0);
        XIC(Circuito_Seguranca_OK)XIC(Timer_Castanha_Abre)XIC(Sensor_PortaTorno_Aberta)OTE(T0_1);
        XIC(Circuito_Seguranca_OK)XIC(Timer_Castanha_Fecha)XIC(Sensor_PortaTorno_Fechada)XIC(Robo_Em_Home_DO10_2)OTE(T1);
        XIC(Circuito_Seguranca_OK)XIC(Timer_Castanha_Descarga)XIC(Robo_Handshake_DO10_1)OTE(T3_2);
        XIC(Circuito_Seguranca_OK)XIC(Timer_Morsa_Abre)XIC(Sensor_PortaFresa_Aberta)OTE(T7_1);
        XIC(Circuito_Seguranca_OK)XIC(Timer_Morsa_Fecha)XIC(Sensor_PortaFresa_Fechada)XIC(Robo_Em_Home_DO10_2)OTE(T8);
        XIC(Circuito_Seguranca_OK)XIC(Timer_Morsa_Descarga)XIC(Robo_Handshake_DO10_1)OTE(T10_2);

        // ==============================================================================
        // 2. RECURSOS COMPARTILHADOS E ROBÔ LIVRE/OPERANDO
        // ==============================================================================
        [XIC(T0),XIC(M0)]XIO(M4_1)OTE(M0);
        [XIO(M4_1)XIO(M4_2)XIO(M4_3)XIO(M5)XIO(M6)XIO(M8_1)OTE(M3),XIO(M8_2)XIO(M8_3)XIO(M9)XIO(M10)XIO(M13_1)OTE(M7)];
        [XIO(M13_1)XIO(M13_2)XIO(M13_3)XIO(M14)XIO(M15)XIO(M17_1)OTE(M12),XIO(M17_2)XIO(M17_3)XIO(M18)XIO(M19)XIO(M21)OTE(M16)];
        // Comutação do Robô: Operando M2 e Livre M1 (Invariante M1 + M2 = 1)
        [XIC(M4_1),XIC(M4_2),XIC(M4_3),XIC(M8_1),XIC(M8_2),XIC(M8_3),XIC(M10),XIC(M13_1),XIC(M13_2),XIC(M13_3),XIC(M17_1),XIC(M17_2),XIC(M17_3),XIC(M19),XIC(M21)]OTE(M2);
        XIO(M2)OTE(M1);

        // ==============================================================================
        // 3. ETAPA 1: CARGA E USINAGEM DO TORNO MIRAC (MÉTODO DO SELO)
        // ==============================================================================
        [XIC(M0)XIC(M1)XIC(M3)XIC(T0),XIC(M4_1)]XIO(M4_2)OTE(M4_1);
        [XIC(M4_1)XIC(T0_1),XIC(M4_2)]XIO(M4_3)OTE(M4_2);
        [XIC(M4_2)XIC(Robo_Handshake_DO10_1),XIC(M4_3)]XIO(M5)OTE(M4_3);
        [XIC(M4_3)XIC(T1),XIC(M5)]XIO(M6)OTE(M5);
        [XIC(M5)XIC(LinuxCNC_FimTorneamento_M30),XIC(M6)]XIO(M8_1)OTE(M6);

        // ==============================================================================
        // 4. ETAPA 2: DESCARGA TORNO -> VISÃO 1 (LIBERA TORNO P3 NO PASSO M8_2)
        // ==============================================================================
        [XIC(M6)XIC(M1)XIC(M7)XIC(Sensor_PortaTorno_Aberta),XIC(M8_1)]XIO(M8_2)OTE(M8_1);
        [XIC(M8_1)XIC(Robo_Handshake_DO10_1),XIC(M8_2)]XIO(M8_3)OTE(M8_2);
        [XIC(M8_2)XIC(T3_2),XIC(M8_3)]XIO(M9)OTE(M8_3);
        [XIC(M8_3)XIC(Robo_Em_Home_DO10_2),XIC(M9)]XIO(M10)XIO(M13_1)OTE(M9);

        // ==============================================================================
        // 5. BIFURCAÇÃO 1: REPROVADO NO TORNO -> SUCATA 1 (NOK 1 - ROTINA DIRETA)
        // ==============================================================================
        [XIC(M9)XIC(M1)XIC(OpenCV_Torno_Reprovado_NOK1),XIC(M10)]XIO(M11)OTE(M10);
        [XIC(M10)XIC(Robo_Handshake_DO10_1),XIC(M11)]OTE(M11);

        // ==============================================================================
        // 6. ETAPA 3: APROVADO TORNO -> CARGA E USINAGEM FRESA TRIAC (OK 1)
        // ==============================================================================
        [XIC(M9)XIC(M1)XIC(M12)XIC(OpenCV_Torno_Aprovado_OK1),XIC(M13_1)]XIO(M13_2)OTE(M13_1);
        [XIC(M13_1)XIC(T7_1),XIC(M13_2)]XIO(M13_3)OTE(M13_2);
        [XIC(M13_2)XIC(Robo_Handshake_DO10_1),XIC(M13_3)]XIO(M14)OTE(M13_3);
        [XIC(M13_3)XIC(T8),XIC(M14)]XIO(M15)OTE(M14);
        [XIC(M14)XIC(LinuxCNC_FimFresamento_M30),XIC(M15)]XIO(M17_1)OTE(M15);

        // ==============================================================================
        // 7. ETAPA 4: DESCARGA FRESA -> VISÃO 2 (LIBERA FRESA P12 NO PASSO M17_2)
        // ==============================================================================
        [XIC(M15)XIC(M1)XIC(M16)XIC(Sensor_PortaFresa_Aberta),XIC(M17_1)]XIO(M17_2)OTE(M17_1);
        [XIC(M17_1)XIC(Robo_Handshake_DO10_1),XIC(M17_2)]XIO(M17_3)OTE(M17_2);
        [XIC(M17_2)XIC(T10_2),XIC(M17_3)]XIO(M18)OTE(M17_3);
        [XIC(M17_3)XIC(Robo_Em_Home_DO10_2),XIC(M18)]XIO(M19)XIO(M21)OTE(M18);

        // ==============================================================================
        // 8. BIFURCAÇÃO 2: APROVADO FINAL -> PALETE DE PEÇAS BOAS (OK 2 - ROTINA DIRETA)
        // ==============================================================================
        [XIC(M18)XIC(M1)XIC(OpenCV_Final_Aprovado_OK2),XIC(M19)]XIO(M20)OTE(M19);
        [XIC(M19)XIC(Robo_Handshake_DO10_1),XIC(M20)]OTE(M20);

        // ==============================================================================
        // 9. BIFURCAÇÃO 2: REPROVADO NA FRESA -> SUCATA 2 (NOK 2 - ROTINA DIRETA)
        // ==============================================================================
        [XIC(M18)XIC(M1)XIC(OpenCV_Final_Reprovado_NOK2),XIC(M21)]XIO(M22)OTE(M21);
        [XIC(M21)XIC(Robo_Handshake_DO10_1),XIC(M22)]OTE(M22);

        // ==============================================================================
        // 10. MAPEAMENTO DE SAÍDAS FÍSICAS E ATUADORES DA CÉLULA
        // ==============================================================================
        // Atuadores do Torno CNC Denford Mirac PC
        [XIC(M4_1),XIC(M6)]OTE(Out_Torno_AbrePorta);
        // Trava de segurança: porta só fecha se o robô estiver confirmado em Home
        [XIC(M4_3)XIC(Robo_Em_Home_DO10_2),XIC(M5)]OTE(Out_Torno_FechaPorta);
        [XIC(M4_1),XIC(M8_2)]OTE(Out_Torno_AbreCastanha);
        [XIC(M4_3),XIC(M5)]OTE(Out_Torno_FechaCastanha);
        XIC(M5)XIC(Sensor_PortaTorno_Fechada)OTE(Out_LinuxCNC_Torneamento_Start);

        // Atuadores da Fresadora CNC Denford Triac
        [XIC(M13_1),XIC(M15)]OTE(Out_Fresa_AbrePorta);
        // Trava de segurança: porta só fecha se o robô estiver confirmado em Home
        [XIC(M13_3)XIC(Robo_Em_Home_DO10_2),XIC(M14)]OTE(Out_Fresa_FechaPorta);
        [XIC(M13_1),XIC(M17_2)]OTE(Out_Fresa_AbreMorsa);
        [XIC(M13_3),XIC(M14)]OTE(Out_Fresa_FechaMorsa);
        XIC(M14)XIC(Sensor_PortaFresa_Fechada)OTE(Out_LinuxCNC_Fresamento_Start);

        // Identificação das rotinas do robô (com porta aberta para segurança nas máquinas)
        XIC(M4_2)XIC(Sensor_PortaTorno_Aberta)OTE(Rotina1_Carga_Torno);
        [XIC(M8_1),XIC(M8_2)]XIC(Sensor_PortaTorno_Aberta)OTE(Rotina2_Descarga_Torno);
        XIC(M10)OTE(Rotina3_Descarte_Sucata1);
        XIC(M13_2)XIC(Sensor_PortaFresa_Aberta)OTE(Rotina4_Carga_Fresa);
        [XIC(M17_1),XIC(M17_2)]XIC(Sensor_PortaFresa_Aberta)OTE(Rotina5_Descarga_Fresa);
        XIC(M19)OTE(Rotina6_Entrega_Palete_OK);
        XIC(M21)OTE(Rotina7_Descarte_Sucata2);

        // Saídas físicas para a placa DSQC 652 do robô (%Q0.2 a %Q0.6)
        [XIC(Rotina1_Carga_Torno),XIC(Rotina3_Descarte_Sucata1),XIC(Rotina5_Descarga_Fresa),XIC(Rotina7_Descarte_Sucata2)]OTE(Out_Robo_Bit0_Q0_2);
        [XIC(Rotina2_Descarga_Torno),XIC(Rotina3_Descarte_Sucata1),XIC(Rotina6_Entrega_Palete_OK),XIC(Rotina7_Descarte_Sucata2)]OTE(Out_Robo_Bit1_Q0_3);
        [XIC(Rotina4_Carga_Fresa),XIC(Rotina5_Descarga_Fresa),XIC(Rotina6_Entrega_Palete_OK),XIC(Rotina7_Descarte_Sucata2)]OTE(Out_Robo_Bit2_Q0_4);
        XIO(EnableIn)OTE(Out_Robo_Bit3_Q0_5);
        [XIC(Rotina1_Carga_Torno),XIC(Rotina2_Descarga_Torno),XIC(Rotina3_Descarte_Sucata1),XIC(Rotina4_Carga_Fresa),XIC(Rotina5_Descarga_Fresa),XIC(Rotina6_Entrega_Palete_OK),XIC(Rotina7_Descarte_Sucata2)]OTE(Out_Robo_Start_Q0_6);

        // Gatilhos das estações de visão OpenCV
        XIC(M9)XIC(Robo_Em_Home_DO10_2)OTE(Out_OpenCV_Trigger_Insp1);
        XIC(M18)XIC(Robo_Em_Home_DO10_2)OTE(Out_OpenCV_Trigger_Insp2);"""

with open(output_path, 'w', encoding='utf-8') as f:
    f.write(ladder_content)

print(f"Ladder gerado com sucesso em: {output_path}")
