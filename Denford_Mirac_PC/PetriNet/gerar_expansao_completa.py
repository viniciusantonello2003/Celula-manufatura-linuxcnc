import os

# Script completo para gerar os arquivos do projeto com a expansão total:
# 1. Denford_Mirac_PC/PetriNet/Visualizador_Simulador_Celula.html
# 2. Denford_Mirac_PC/PetriNet/Legenda_Lugares_e_Transicoes.md
# 3. documentacao/Ladder/PI4_teste.rungs

main_nodes = [
    ('P0', 'P', 'P0: Peça Detectada', '#f8fafc', '#94a3b8'),
    ('T0', 'T', 'T0: Inicia Carga Torno', '#94a3b8'),
    ('P4_1', 'P', 'P4_1: Abre Porta/Castanha', '#7dd3fc', '#38bdf8'),
    ('T0_1', 'T', 'T0_1: Porta/Castanha Abertas', '#38bdf8'),
    ('P4_2', 'P', 'P4_2: Robô Alimenta Torno', '#7dd3fc', '#38bdf8'),
    ('T0_2', 'T', 'T0_2: Peça na Placa Torno', '#38bdf8'),
    ('P4_3', 'P', 'P4_3: Fecha Castanha/Porta', '#7dd3fc', '#38bdf8'),
    ('T1', 'T', 'T1: Castanha/Porta OK + Home', '#94a3b8'),
    ('P5', 'P', 'P5: Torneando', '#cbd5e1', '#64748b'),
    ('T2', 'T', 'T2: Fim Torneamento M30 (Porta Abre)', '#94a3b8'),
    ('P6', 'P', 'P6: Torno Concluído', '#cbd5e1', '#64748b'),
    ('T3', 'T', 'T3: Porta Aberta + Robô Livre', '#94a3b8'),
    ('P8_1', 'P', 'P8_1: Robô Engata Garra', '#7dd3fc', '#38bdf8'),
    ('T3_1', 'T', 'T3_1: Garra Travada (DO10_1)', '#38bdf8'),
    ('P8_2', 'P', 'P8_2: Placa Abre + Leva Visão 1', '#7dd3fc', '#38bdf8'),
    ('T3_2', 'T', 'T3_2: Placa Aberta (Timer) + Peça Visão 1', '#38bdf8'),
    ('P8_3', 'P', 'P8_3: Robô Solta + Home', '#7dd3fc', '#38bdf8'),
    ('T4', 'T', 'T4: Robô Home -> Inicia Insp 1', '#94a3b8'),
    ('P9', 'P', 'P9: Inspecionando 1 (OpenCV)', '#cbd5e1', '#64748b')
]

ok1_nodes = [
    ('T7', 'T', 'T7: Aprovado Torno (OK 1) ➔ Fresa', '#22c55e'),
    ('P13_1', 'P', 'P13_1: Fresa Abre Porta/Morsa', '#fcd34d', '#f59e0b'),
    ('T7_1', 'T', 'T7_1: Fresa Aberta', '#f59e0b'),
    ('P13_2', 'P', 'P13_2: Robô Alimenta Fresa', '#fcd34d', '#f59e0b'),
    ('T7_2', 'T', 'T7_2: Peça na Morsa Fresa', '#f59e0b'),
    ('P13_3', 'P', 'P13_3: Fresa Fecha Morsa/Porta', '#fcd34d', '#f59e0b'),
    ('T8', 'T', 'T8: Morsa/Porta OK + Home', '#94a3b8'),
    ('P14', 'P', 'P14: Fresando', '#cbd5e1', '#64748b'),
    ('T9', 'T', 'T9: Fim Fresamento M30 (Porta Abre)', '#94a3b8'),
    ('P15', 'P', 'P15: Fresa Concluída', '#cbd5e1', '#64748b'),
    ('T10', 'T', 'T10: Porta Aberta + Robô Livre', '#94a3b8'),
    ('P17_1', 'P', 'P17_1: Robô Engata Garra', '#fcd34d', '#f59e0b'),
    ('T10_1', 'T', 'T10_1: Garra Travada (DO10_1)', '#f59e0b'),
    ('P17_2', 'P', 'P17_2: Morsa Abre + Leva Visão 2', '#fcd34d', '#f59e0b'),
    ('T10_2', 'T', 'T10_2: Morsa Aberta (Timer) + Peça Visão 2', '#f59e0b'),
    ('P17_3', 'P', 'P17_3: Robô Solta + Home', '#fcd34d', '#f59e0b'),
    ('T11', 'T', 'T11: Robô Home -> Inicia Insp 2', '#94a3b8'),
    ('P18', 'P', 'P18: Inspecionando 2 (OpenCV)', '#cbd5e1', '#64748b')
]

nok1_nodes = [
    ('T5', 'T', 'T5: Reprovação Torno (NOK 1)', '#ef4444'),
    ('P10_1', 'P', 'P10_1: Robô Pega Refugo 1', '#f87171', '#ef4444'),
    ('T5_1', 'T', 'T5_1: Refugo Seguro', '#ef4444'),
    ('P10_2', 'P', 'P10_2: Robô Leva p/ Sucata 1', '#f87171', '#ef4444'),
    ('T5_2', 'T', 'T5_2: Robô sobre Sucata 1', '#ef4444'),
    ('P10_3', 'P', 'P10_3: Robô Solta + Home', '#f87171', '#ef4444'),
    ('T6', 'T', 'T6: Robô Home -> Fim Sucata 1', '#ef4444'),
    ('P11', 'P', 'P11: Caixa Sucata Torno', '#fca5a5', '#ef4444')
]

ok2_nodes = [
    ('T12', 'T', 'T12: Aprovação Final (OK 2)', '#22c55e'),
    ('P19_1', 'P', 'P19_1: Robô Pega Peça Conforme', '#4ade80', '#22c55e'),
    ('T12_1', 'T', 'T12_1: Peça Segura', '#22c55e'),
    ('P19_2', 'P', 'P19_2: Robô Leva p/ Palete OK', '#4ade80', '#22c55e'),
    ('T12_2', 'T', 'T12_2: Robô sobre Palete OK', '#22c55e'),
    ('P19_3', 'P', 'P19_3: Robô Solta + Home', '#4ade80', '#22c55e'),
    ('T13', 'T', 'T13: Robô Home -> Concluído', '#22c55e'),
    ('P20', 'P', 'P20: Palete Peças Aprovadas', '#86efac', '#22c55e')
]

nok2_nodes = [
    ('T14', 'T', 'T14: Reprovação Final (NOK 2)', '#ef4444'),
    ('P21_1', 'P', 'P21_1: Robô Pega Refugo 2', '#f87171', '#ef4444'),
    ('T14_1', 'T', 'T14_1: Refugo Seguro', '#ef4444'),
    ('P21_2', 'P', 'P21_2: Robô Leva p/ Sucata 2', '#f87171', '#ef4444'),
    ('T14_2', 'T', 'T14_2: Robô sobre Sucata 2', '#ef4444'),
    ('P21_3', 'P', 'P21_3: Robô Solta + Home', '#f87171', '#ef4444'),
    ('T15', 'T', 'T15: Robô Home -> Fim Sucata 2', '#ef4444'),
    ('P22', 'P', 'P22: Caixa Sucata Fresa', '#fca5a5', '#ef4444')
]

coords = {}
y_main = 275

# Sensor T_In antes de P0
coords['T_In'] = (-40, y_main - 15)
coords['P0'] = (60, y_main - 15)

x = 160
for item in main_nodes[1:]:
    node_id = item[0]
    coords[node_id] = (x, y_main - 15)
    x += 100

x_p9 = coords['P9'][0]

x_nok1 = x_p9 + 120
y_nok1 = 430
for item in nok1_nodes:
    node_id = item[0]
    coords[node_id] = (x_nok1, y_nok1 - 15)
    x_nok1 += 100

x_ok1 = x_p9 + 120
for item in ok1_nodes:
    node_id = item[0]
    coords[node_id] = (x_ok1, y_main - 15)
    x_ok1 += 100

x_p18 = coords['P18'][0]

x_ok2 = x_p18 + 120
y_ok2 = 160
for item in ok2_nodes:
    node_id = item[0]
    coords[node_id] = (x_ok2, y_ok2 - 15)
    x_ok2 += 100

x_nok2 = x_p18 + 120
y_nok2 = 390
for item in nok2_nodes:
    node_id = item[0]
    coords[node_id] = (x_nok2, y_nok2 - 15)
    x_nok2 += 100

coords['P3'] = (coords['P5'][0], 70)
coords['P7'] = (coords['P9'][0], 70)
coords['P12'] = (coords['P14'][0], 70)
coords['P16'] = (coords['P18'][0], 70)

mid_x = (coords['P0'][0] + coords['P20'][0]) / 2
coords['P1'] = (mid_x - 120, 560)
coords['P2'] = (mid_x + 120, 480)

view_width = coords['P20'][0] + 250

print("Coordenadas prontas. Gerando SVG elements...")
