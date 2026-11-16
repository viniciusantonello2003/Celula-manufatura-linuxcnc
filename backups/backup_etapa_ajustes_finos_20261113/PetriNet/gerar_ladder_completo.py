import sys
import re

from gerar_expansao_completa import (
    main_nodes, ok1_nodes, nok1_nodes, ok2_nodes, nok2_nodes, coords, view_width
)

# 1. GERAÇÃO DE LADDER PI4_teste.rungs
# Regra do Selo:
# M[n] = (M[n-1] * T[n-1] + M[n]) * NOT(M[n+1])

ladder_content = """version: 6
origin: studio
aoi:
  name: PI4_teste
  description: "Rede de Petri Espelho 1:1 para Ladder Completo (Sem Sub-rotinas)"
  parameters:
    - name: EnableIn
      dataType: BOOL
      usage: input
      defaultValue: 1
      description: Enable Input - System Defined Parameter
    - name: EnableOut
      dataType: BOOL
      usage: output
      description: Enable Output - System Defined Parameter
    - name: S0
      description: Sensor de peca na entrada (T_In)
      usage: input
      dataType: BOOL
    - name: T_Start
      description: Botao Start / Habilita entrada (T_In)
      usage: input
      dataType: BOOL
    - name: M0
      description: Memoria P0 (Peca Detectada)
      usage: output
      dataType: BOOL
    - name: M1
      description: Memoria P1 (Robo Livre)
      usage: output
      dataType: BOOL
  localTags:
    # Recursos
    - name: M2
      description: Robo Operando
      dataType: BOOL
    - name: M3
      description: Torno Livre
      dataType: BOOL
    - name: M7
      description: Insp 1 Livre
      dataType: BOOL
    - name: M12
      description: Fresa Livre
      dataType: BOOL
    - name: M16
      description: Insp 2 Livre
      dataType: BOOL
    # Transicoes (Sensores e Condicoes)
    - name: T0
      description: Condicao inicio carga torno
      dataType: BOOL
    - name: T0_1
      description: Sensores Porta/Castanha Torno Abertas
      dataType: BOOL
    - name: T0_2
      description: Sensor Robo posicionou no torno
      dataType: BOOL
    - name: T1
      description: Sensores Torno Fechado + Robo Home
      dataType: BOOL
    - name: T2
      description: Fim torneamento M30 + Porta Aberta
      dataType: BOOL
    - name: T3
      description: Condicao inicio descarga torno
      dataType: BOOL
    - name: T3_1
      description: Castanha Torno Aberta + Peca Pega
      dataType: BOOL
    - name: T3_2
      description: Peca no berco Insp 1
      dataType: BOOL
    - name: T4
      description: Robo Home pos-Insp 1
      dataType: BOOL
    - name: T5
      description: Decisao NOK 1 (OpenCV)
      dataType: BOOL
    - name: T5_1
      description: Robo segura refugo 1
      dataType: BOOL
    - name: T5_2
      description: Robo sobre Sucata 1
      dataType: BOOL
    - name: T6
      description: Robo Home pos-Sucata 1
      dataType: BOOL
    - name: T7
      description: Decisao OK 1 (OpenCV)
      dataType: BOOL
    - name: T7_1
      description: Sensores Porta/Morsa Fresa Abertas
      dataType: BOOL
    - name: T7_2
      description: Sensor Robo posicionou na fresa
      dataType: BOOL
    - name: T8
      description: Sensores Fresa Fechada + Robo Home
      dataType: BOOL
    - name: T9
      description: Fim fresamento M30 + Porta Aberta
      dataType: BOOL
    - name: T10
      description: Condicao inicio descarga fresa
      dataType: BOOL
    - name: T10_1
      description: Morsa Fresa Aberta + Peca Pega
      dataType: BOOL
    - name: T10_2
      description: Peca na mesa Insp 2
      dataType: BOOL
    - name: T11
      description: Robo Home pos-Insp 2
      dataType: BOOL
    - name: T12
      description: Decisao OK 2 (OpenCV)
      dataType: BOOL
    - name: T12_1
      description: Peca boa segura pelo robo
      dataType: BOOL
    - name: T12_2
      description: Robo sobre Palete OK
      dataType: BOOL
    - name: T13
      description: Robo Home pos-Palete OK
      dataType: BOOL
    - name: T14
      description: Decisao NOK 2 (OpenCV)
      dataType: BOOL
    - name: T14_1
      description: Robo segura refugo 2
      dataType: BOOL
    - name: T14_2
      description: Robo sobre Sucata 2
      dataType: BOOL
    - name: T15
      description: Robo Home pos-Sucata 2
      dataType: BOOL
    # Memorias de Estados
    - name: M4_1
      dataType: BOOL
    - name: M4_2
      dataType: BOOL
    - name: M4_3
      dataType: BOOL
    - name: M5
      dataType: BOOL
    - name: M6
      dataType: BOOL
    - name: M8_1
      dataType: BOOL
    - name: M8_2
      dataType: BOOL
    - name: M8_3
      dataType: BOOL
    - name: M9
      dataType: BOOL
    - name: M10_1
      dataType: BOOL
    - name: M10_2
      dataType: BOOL
    - name: M10_3
      dataType: BOOL
    - name: M11
      dataType: BOOL
    - name: M13_1
      dataType: BOOL
    - name: M13_2
      dataType: BOOL
    - name: M13_3
      dataType: BOOL
    - name: M14
      dataType: BOOL
    - name: M15
      dataType: BOOL
    - name: M17_1
      dataType: BOOL
    - name: M17_2
      dataType: BOOL
    - name: M17_3
      dataType: BOOL
    - name: M18
      dataType: BOOL
    - name: M19_1
      dataType: BOOL
    - name: M19_2
      dataType: BOOL
    - name: M19_3
      dataType: BOOL
    - name: M20
      dataType: BOOL
    - name: M21_1
      dataType: BOOL
    - name: M21_2
      dataType: BOOL
    - name: M21_3
      dataType: BOOL
    - name: M22
      dataType: BOOL
    # Saidas Fisicas
    - name: P0
      dataType: BOOL
    - name: P4_1
      dataType: BOOL
    - name: P4_2
      dataType: BOOL
    - name: P4_3
      dataType: BOOL
    - name: P5
      dataType: BOOL
    - name: P6
      dataType: BOOL
    - name: P8_1
      dataType: BOOL
    - name: P8_2
      dataType: BOOL
    - name: P8_3
      dataType: BOOL
    - name: P9
      dataType: BOOL
    - name: P10_1
      dataType: BOOL
    - name: P10_2
      dataType: BOOL
    - name: P10_3
      dataType: BOOL
    - name: P11
      dataType: BOOL
    - name: P13_1
      dataType: BOOL
    - name: P13_2
      dataType: BOOL
    - name: P13_3
      dataType: BOOL
    - name: P14
      dataType: BOOL
    - name: P15
      dataType: BOOL
    - name: P17_1
      dataType: BOOL
    - name: P17_2
      dataType: BOOL
    - name: P17_3
      dataType: BOOL
    - name: P18
      dataType: BOOL
    - name: P19_1
      dataType: BOOL
    - name: P19_2
      dataType: BOOL
    - name: P19_3
      dataType: BOOL
    - name: P20
      dataType: BOOL
    - name: P21_1
      dataType: BOOL
    - name: P21_2
      dataType: BOOL
    - name: P21_3
      dataType: BOOL
    - name: P22
      dataType: BOOL
  routines:
    Logic:
      type: ld
      content: |-
        // ========================================================
        // 1. RECURSOS COMPARTILHADOS E CONDICOES GLOBAIS
        // ========================================================
        [XIC(T_Start)XIC(S0),XIC(M0)]XIO(M4_1)OTE(M0);
        [XIO(M4_1)XIO(M4_2)XIO(M4_3)XIO(M5)XIO(M6)XIO(M8_1)OTE(M3),XIO(M8_2)XIO(M8_3)XIO(M9)XIO(M10_1)XIO(M13_1)OTE(M7)];
        [XIO(M13_1)XIO(M13_2)XIO(M13_3)XIO(M14)XIO(M15)XIO(M17_1)OTE(M12),XIO(M17_2)XIO(M17_3)XIO(M18)XIO(M19_1)XIO(M21_1)OTE(M16)];
        [XIC(M4_1),XIC(M4_2),XIC(M4_3),XIC(M8_1),XIC(M8_2),XIC(M8_3),XIC(M10_1),XIC(M10_2),XIC(M10_3),XIC(M13_1),XIC(M13_2),XIC(M13_3),XIC(M17_1),XIC(M17_2),XIC(M17_3),XIC(M19_1),XIC(M19_2),XIC(M19_3),XIC(M21_1),XIC(M21_2),XIC(M21_3)]OTE(M2);
        XIO(M2)OTE(M1);

        // ========================================================
        // 2. ETAPA 1: CARGA E USINAGEM DO TORNO MIRAC
        // ========================================================
        [XIC(M0)XIC(M1)XIC(M3)XIC(T0),XIC(M4_1)]XIO(M4_2)OTE(M4_1);
        [XIC(M4_1)XIC(T0_1),XIC(M4_2)]XIO(M4_3)OTE(M4_2);
        [XIC(M4_2)XIC(T0_2),XIC(M4_3)]XIO(M5)OTE(M4_3);
        [XIC(M4_3)XIC(T1),XIC(M5)]XIO(M6)OTE(M5);
        [XIC(M5)XIC(T2),XIC(M6)]XIO(M8_1)OTE(M6);

        // ========================================================
        // 3. ETAPA 2: DESCARGA TORNO -> INSPECÃO 1
        // ========================================================
        [XIC(M6)XIC(M1)XIC(M7)XIC(T3),XIC(M8_1)]XIO(M8_2)OTE(M8_1);
        [XIC(M8_1)XIC(T3_1),XIC(M8_2)]XIO(M8_3)OTE(M8_2);
        [XIC(M8_2)XIC(T3_2),XIC(M8_3)]XIO(M9)OTE(M8_3);
        [XIC(M8_3)XIC(T4),XIC(M9)]XIO(M10_1)XIO(M13_1)OTE(M9);

        // ========================================================
        // 4. BIFURCAÇÃO 1: SUCATA TORNO (NOK 1)
        // ========================================================
        [XIC(M9)XIC(M1)XIC(T5),XIC(M10_1)]XIO(M10_2)OTE(M10_1);
        [XIC(M10_1)XIC(T5_1),XIC(M10_2)]XIO(M10_3)OTE(M10_2);
        [XIC(M10_2)XIC(T5_2),XIC(M10_3)]XIO(M11)OTE(M10_3);
        [XIC(M10_3)XIC(T6),XIC(M11)]OTE(M11);

        // ========================================================
        // 5. ETAPA 3: CARGA E USINAGEM DA FRESADORA TRIAC (OK 1)
        // ========================================================
        [XIC(M9)XIC(M1)XIC(M12)XIC(T7),XIC(M13_1)]XIO(M13_2)OTE(M13_1);
        [XIC(M13_1)XIC(T7_1),XIC(M13_2)]XIO(M13_3)OTE(M13_2);
        [XIC(M13_2)XIC(T7_2),XIC(M13_3)]XIO(M14)OTE(M13_3);
        [XIC(M13_3)XIC(T8),XIC(M14)]XIO(M15)OTE(M14);
        [XIC(M14)XIC(T9),XIC(M15)]XIO(M17_1)OTE(M15);

        // ========================================================
        // 6. ETAPA 4: DESCARGA FRESA -> INSPECÃO 2
        // ========================================================
        [XIC(M15)XIC(M1)XIC(M16)XIC(T10),XIC(M17_1)]XIO(M17_2)OTE(M17_1);
        [XIC(M17_1)XIC(T10_1),XIC(M17_2)]XIO(M17_3)OTE(M17_2);
        [XIC(M17_2)XIC(T10_2),XIC(M17_3)]XIO(M18)OTE(M17_3);
        [XIC(M17_3)XIC(T11),XIC(M18)]XIO(M19_1)XIO(M21_1)OTE(M18);

        // ========================================================
        // 7. BIFURCAÇÃO 2: PALETE APROVADO (OK 2)
        // ========================================================
        [XIC(M18)XIC(M1)XIC(T12),XIC(M19_1)]XIO(M19_2)OTE(M19_1);
        [XIC(M19_1)XIC(T12_1),XIC(M19_2)]XIO(M19_3)OTE(M19_2);
        [XIC(M19_2)XIC(T12_2),XIC(M19_3)]XIO(M20)OTE(M19_3);
        [XIC(M19_3)XIC(T13),XIC(M20)]OTE(M20);

        // ========================================================
        // 8. BIFURCAÇÃO 2: SUCATA FRESA (NOK 2)
        // ========================================================
        [XIC(M18)XIC(M1)XIC(T14),XIC(M21_1)]XIO(M21_2)OTE(M21_1);
        [XIC(M21_1)XIC(T14_1),XIC(M21_2)]XIO(M21_3)OTE(M21_2);
        [XIC(M21_2)XIC(T14_2),XIC(M21_3)]XIO(M22)OTE(M21_3);
        [XIC(M21_3)XIC(T15),XIC(M22)]OTE(M22);

        // ========================================================
        // 9. MAPEMENTO DIRETO DE SAIDAS (1 ESTADO = 1 ACAO)
        // ========================================================
        XIC(M0)OTE(P0);
        XIC(M4_1)OTE(P4_1);
        XIC(M4_2)OTE(P4_2);
        XIC(M4_3)OTE(P4_3);
        XIC(M5)OTE(P5);
        XIC(M6)OTE(P6);
        XIC(M8_1)OTE(P8_1);
        XIC(M8_2)OTE(P8_2);
        XIC(M8_3)OTE(P8_3);
        XIC(M9)OTE(P9);
        XIC(M10_1)OTE(P10_1);
        XIC(M10_2)OTE(P10_2);
        XIC(M10_3)OTE(P10_3);
        XIC(M11)OTE(P11);
        XIC(M13_1)OTE(P13_1);
        XIC(M13_2)OTE(P13_2);
        XIC(M13_3)OTE(P13_3);
        XIC(M14)OTE(P14);
        XIC(M15)OTE(P15);
        XIC(M17_1)OTE(P17_1);
        XIC(M17_2)OTE(P17_2);
        XIC(M17_3)OTE(P17_3);
        XIC(M18)OTE(P18);
        XIC(M19_1)OTE(P19_1);
        XIC(M19_2)OTE(P19_2);
        XIC(M19_3)OTE(P19_3);
        XIC(M20)OTE(P20);
        XIC(M21_1)OTE(P21_1);
        XIC(M21_2)OTE(P21_2);
        XIC(M21_3)OTE(P21_3);
        XIC(M22)OTE(P22);
"""

with open("c:/Users/compu/Documents/Vinicius/SSH_linuxCNC/documentacao/Ladder/PI4_teste.rungs", "w", encoding="utf-8") as f:
    f.write(ladder_content)

print("Ladder PI4_teste.rungs gerado com sucesso!")
