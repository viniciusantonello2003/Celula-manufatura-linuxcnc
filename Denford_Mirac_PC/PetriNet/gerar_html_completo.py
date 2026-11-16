import sys
import re
import os

from gerar_expansao_completa import (
    main_nodes, ok1_nodes, nok1_nodes, ok2_nodes, nok2_nodes, coords, view_width
)

# Gerador do HTML interativo atualizado com todos os nós e transições
# Lendo a base do HTML atual para manter design e funções
base_dir = os.path.dirname(os.path.abspath(__file__))
backup_html = os.path.join(base_dir, "backup_antiga_etapa1", "Visualizador_Simulador_Celula.html")
if not os.path.exists(backup_html):
    backup_html = os.path.join(base_dir, "Visualizador_Simulador_Celula.html")

with open(backup_html, "r", encoding="utf-8") as f:
    html_src = f.read()

# Construção dos elementos SVG: Arcos, Lugares, Transições

# 1. Arcos do Fluxo Principal e Ramificações
flow_lines = []

# T_In -> P0
flow_lines.append(f'<line x1="{coords["T_In"][0]+10}" y1="275" x2="{coords["P0"][0]-2}" y2="275" />')

def connect_sequence(node_list, y_coord=275):
    lines = []
    for i in range(len(node_list) - 1):
        n1 = node_list[i][0]
        n2 = node_list[i+1][0]
        c1 = coords[n1]
        c2 = coords[n2]
        # Se for Transição, largura = 10, se for Lugar, raio = 16 (largura = 30)
        # x start
        x1 = c1[0] + (10 if node_list[i][1] == 'T' else 30)
        x2 = c2[0] - 2
        lines.append(f'<line x1="{x1}" y1="{y_coord}" x2="{x2}" y2="{y_coord}" />')
    return lines

flow_lines.extend(connect_sequence(main_nodes))

# De P9 para NOK 1 (desce para y=430)
c_p9 = coords['P9']
c_t5 = coords['T5']
flow_lines.append(f'<path d="M {c_p9[0]+30} 275 L {c_p9[0]+60} 275 L {c_p9[0]+60} 430 L {c_t5[0]-2} 430" />')
flow_lines.extend(connect_sequence(nok1_nodes, y_coord=430))

# De P9 para OK 1 (segue em y=275)
c_t7 = coords['T7']
flow_lines.append(f'<line x1="{c_p9[0]+30}" y1="275" x2="{c_t7[0]-2}" y2="275" />')
flow_lines.extend(connect_sequence(ok1_nodes, y_coord=275))

# De P18 para OK 2 (sobe para y=160)
c_p18 = coords['P18']
c_t12 = coords['T12']
flow_lines.append(f'<path d="M {c_p18[0]+30} 275 L {c_p18[0]+60} 275 L {c_p18[0]+60} 160 L {c_t12[0]-2} 160" />')
flow_lines.extend(connect_sequence(ok2_nodes, y_coord=160))

# De P18 para NOK 2 (desce para y=390)
c_t14 = coords['T14']
flow_lines.append(f'<path d="M {c_p18[0]+30} 275 L {c_p18[0]+60} 275 L {c_p18[0]+60} 390 L {c_t14[0]-2} 390" />')
flow_lines.extend(connect_sequence(nok2_nodes, y_coord=390))

# 2. Arcos das Máquinas
# Torno P3: entrega ficha em T0, recebe em T3_1 (quando robô segura peça e abre a placa)
# Insp 1 P7: entrega em T3, recebe em T5_2 ou T7 (quando peça sai da estação)
# Fresa Triac P12: entrega em T7, recebe em T10_1
# Insp 2 P16: entrega em T10, recebe em T12_2 ou T14_2
mach_lines = [
    # Torno P3
    f'<path d="M {coords["P3"][0]} 85 L {coords["T0"][0]+5} 50 L {coords["T0"][0]+5} 258" />',
    f'<path d="M {coords["T3_1"][0]+5} 260 L {coords["T3_1"][0]+5} 85 L {coords["P3"][0]+32} 85" />',
    # Insp 1 P7
    f'<path d="M {coords["P7"][0]} 85 L {coords["T3"][0]+5} 50 L {coords["T3"][0]+5} 258" />',
    f'<path d="M {coords["T7"][0]+5} 260 L {coords["T7"][0]+5} 85 L {coords["P7"][0]+32} 85" />',
    f'<path d="M {coords["T5_2"][0]+5} 415 L {coords["T5_2"][0]+5} 50 L {coords["P7"][0]+20} 50 L {coords["P7"][0]+20} 68" />',
    # Fresa Triac P12
    f'<path d="M {coords["P12"][0]} 85 L {coords["T7"][0]+5} 50 L {coords["T7"][0]+5} 258" />',
    f'<path d="M {coords["T10_1"][0]+5} 260 L {coords["T10_1"][0]+5} 85 L {coords["P12"][0]+32} 85" />',
    # Insp 2 P16
    f'<path d="M {coords["P16"][0]} 85 L {coords["T10"][0]+5} 50 L {coords["T10"][0]+5} 258" />',
    f'<path d="M {coords["T12_2"][0]+5} 145 L {coords["T12_2"][0]+5} 85 L {coords["P16"][0]+32} 85" />',
    f'<path d="M {coords["T14_2"][0]+5} 375 L {coords["T14_2"][0]+5} 50 L {coords["P16"][0]+20} 50 L {coords["P16"][0]+20} 68" />'
]

# 3. Barramento Robô Operando P2 e Robô Livre P1
# P2 recebe ficha no início de cada movimento e entrega ao fim (Home)
# Inícios de movimento do Robô: T0, T3, T5, T7, T10, T12, T14
# Finais de movimento (Robô em Home -> P1=1): T1, T4, T6, T8, T11, T13, T15
start_trans = ['T0', 'T3', 'T5', 'T7', 'T10', 'T12', 'T14']
end_trans = ['T1', 'T4', 'T6', 'T8', 'T11', 'T13', 'T15']

rob_start_lines = []
rob_end_lines = []

p2_x, p2_y = coords['P2']
p1_x, p1_y = coords['P1']

for t in start_trans:
    tx, ty = coords[t]
    # Arco de T disparando -> coloca em P2
    rob_start_lines.append(f'<path d="M {tx+5} {ty+30} L {tx+5} 470 L {p2_x} 485" />')

for t in end_trans:
    tx, ty = coords[t]
    # Arco de T disparando -> tira de P2 / coloca em P1
    rob_end_lines.append(f'<path d="M {tx+5} {ty+30} L {tx+5} 560 L {p1_x} 575" />')
    # Arco de P1 alimentando as transições de início
for t in start_trans:
    tx, ty = coords[t]
    rob_end_lines.append(f'<path d="M {p1_x} 575 L {tx-5} 560 L {tx-5} {ty+15} L {tx-2} {ty+15}" />')

# Construção dos Elementos SVG dos Lugares
place_svgs = []
# Máquinas e Robô
place_svgs.append(f'''<g id="gp_P3" transform="translate({coords['P3'][0]}, {coords['P3'][1]})">
  <circle cx="15" cy="15" r="16" fill="#0f172a" stroke="#38bdf8" stroke-width="2.5" />
  <circle id="tk_P3" cx="15" cy="15" r="5.5" fill="#38bdf8" class="token-dot" />
  <text x="15" y="-12" font-size="12" font-weight="700" text-anchor="middle" fill="#38bdf8">P3: Torno Mirac Livre</text>
</g>''')

place_svgs.append(f'''<g id="gp_P7" transform="translate({coords['P7'][0]}, {coords['P7'][1]})">
  <circle cx="15" cy="15" r="16" fill="#0f172a" stroke="#38bdf8" stroke-width="2.5" />
  <circle id="tk_P7" cx="15" cy="15" r="5.5" fill="#38bdf8" class="token-dot" />
  <text x="15" y="-12" font-size="12" font-weight="700" text-anchor="middle" fill="#38bdf8">P7: Estação Inspeção 1 Livre</text>
</g>''')

place_svgs.append(f'''<g id="gp_P12" transform="translate({coords['P12'][0]}, {coords['P12'][1]})">
  <circle cx="15" cy="15" r="16" fill="#0f172a" stroke="#38bdf8" stroke-width="2.5" />
  <circle id="tk_P12" cx="15" cy="15" r="5.5" fill="#38bdf8" class="token-dot" />
  <text x="15" y="-12" font-size="12" font-weight="700" text-anchor="middle" fill="#38bdf8">P12: Fresa Triac Livre</text>
</g>''')

place_svgs.append(f'''<g id="gp_P16" transform="translate({coords['P16'][0]}, {coords['P16'][1]})">
  <circle cx="15" cy="15" r="16" fill="#0f172a" stroke="#38bdf8" stroke-width="2.5" />
  <circle id="tk_P16" cx="15" cy="15" r="5.5" fill="#38bdf8" class="token-dot" />
  <text x="15" y="-12" font-size="12" font-weight="700" text-anchor="middle" fill="#38bdf8">P16: Cabine Inspeção 2 Livre</text>
</g>''')

place_svgs.append(f'''<g id="gp_P2" transform="translate({coords['P2'][0]}, {coords['P2'][1]})">
  <circle cx="15" cy="15" r="18" fill="#431407" stroke="#fb923c" stroke-width="3" />
  <circle id="tk_P2" cx="15" cy="15" r="6" fill="#fb923c" class="token-dot hidden" />
  <text x="15" y="48" font-size="12" font-weight="700" text-anchor="middle" fill="#fb923c">P2: Robô ABB Operando</text>
</g>''')

place_svgs.append(f'''<g id="gp_P1" transform="translate({coords['P1'][0]}, {coords['P1'][1]})">
  <circle cx="15" cy="15" r="18" fill="#064e3b" stroke="#22c55e" stroke-width="3" />
  <circle id="tk_P1" cx="15" cy="15" r="6" fill="#4ade80" class="token-dot" />
  <text x="15" y="48" font-size="12" font-weight="700" text-anchor="middle" fill="#4ade80">P1: Robô ABB Livre</text>
</g>''')

def generate_places(node_list, y_offset=46):
    res = []
    for item in node_list:
        if item[1] == 'P':
            p_id = item[0]
            label = item[2]
            text_color = item[3]
            stroke_color = item[4]
            cx, cy = coords[p_id]
            # y_text
            yt = -10 if y_offset < 0 else y_offset
            res.append(f'''<g id="gp_{p_id}" transform="translate({cx}, {cy})">
  <circle cx="15" cy="15" r="16" fill="#0f172a" stroke="{stroke_color}" stroke-width="2" />
  <circle id="tk_{p_id}" cx="15" cy="15" r="5.5" fill="{text_color}" class="token-dot hidden" />
  <text x="15" y="{yt}" font-size="10.5" font-weight="600" text-anchor="middle" fill="{text_color}">{label}</text>
</g>''')
    return res

place_svgs.extend(generate_places(main_nodes))
place_svgs.extend(generate_places(nok1_nodes))
place_svgs.extend(generate_places(ok1_nodes))
place_svgs.extend(generate_places(ok2_nodes, y_offset=46))
place_svgs.extend(generate_places(nok2_nodes))

# Construção dos Elementos SVG das Transições
trans_svgs = []
# T_In
trans_svgs.append(f'''<g id="tr_T_In" class="t-node enabled" onclick="userFire('T_In')" transform="translate({coords['T_In'][0]}, {coords['T_In'][1]})">
  <rect x="0" y="0" width="10" height="30" rx="2" fill="#0f172a" />
  <text x="5" y="-10" font-size="10" font-weight="700" text-anchor="middle" fill="#818cf8">T_In: Sensor Peça</text>
</g>''')

def generate_transitions(node_list):
    res = []
    for item in node_list:
        if item[1] == 'T':
            t_id = item[0]
            label = item[2]
            color = item[3]
            tx, ty = coords[t_id]
            res.append(f'''<g id="tr_{t_id}" class="t-node disabled" onclick="userFire('{t_id}')" transform="translate({tx}, {ty})">
  <rect x="0" y="0" width="10" height="30" rx="2" fill="#0f172a" />
  <text x="5" y="-10" font-size="10" font-weight="600" text-anchor="middle" fill="{color}">{label}</text>
</g>''')
    return res

trans_svgs.extend(generate_transitions(main_nodes))
trans_svgs.extend(generate_transitions(nok1_nodes))
trans_svgs.extend(generate_transitions(ok1_nodes))
trans_svgs.extend(generate_transitions(ok2_nodes))
trans_svgs.extend(generate_transitions(nok2_nodes))

# Montagem do bloco SVG
svg_full = f'''      <svg id="svgPetri" viewBox="-120 0 {view_width} 700" class="w-full h-full select-none" style="transform-origin: 0 0;">
        <defs>
          <marker id="arr-flow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#94a3b8" />
          </marker>
          <marker id="arr-mach" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#38bdf8" />
          </marker>
          <marker id="arr-rob-start" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#4ade80" />
          </marker>
          <marker id="arr-rob-end" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#fb923c" />
          </marker>
          <pattern id="grid" width="30" height="30" patternUnits="userSpaceOnUse">
            <circle cx="15" cy="15" r="0.9" fill="#1e293b" />
          </pattern>
        </defs>

        <rect x="-120" y="0" width="{view_width}" height="700" fill="url(#grid)" />

        <!-- ==================== ARCOS COM ROTEAMENTO ORTOGONAL PCB ==================== -->
        <g id="arcs">
          <g stroke="#94a3b8" stroke-width="2.2" fill="none" marker-end="url(#arr-flow)">
            {' '.join(flow_lines)}
          </g>
          <g stroke="#38bdf8" stroke-width="2" fill="none" marker-end="url(#arr-mach)">
            {' '.join(mach_lines)}
          </g>
          <g stroke="#4ade80" stroke-width="1.9" fill="none" marker-end="url(#arr-rob-start)">
            {' '.join(rob_start_lines)}
          </g>
          <g stroke="#fb923c" stroke-width="1.9" fill="none" marker-end="url(#arr-rob-end)">
            {' '.join(rob_end_lines)}
          </g>
        </g>

        <!-- ==================== LUGARES ==================== -->
        <g id="places">
          {' '.join(place_svgs)}
        </g>

        <!-- ==================== TRANSIÇÕES INTERATIVAS ==================== -->
        <g id="transitions">
          {' '.join(trans_svgs)}
        </g>
      </svg>'''

print("SVG gerado com sucesso!")
