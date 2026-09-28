"""
petri_validator.py
Script utilitário em Python Puro (apenas biblioteca padrão) para validar e analisar
arquivos PNML / PIPE XML de Redes de Petri sem dependências externas.
"""

import sys
import xml.etree.ElementTree as ET

def parse_petri_net(xml_file):
    tree = ET.parse(xml_file)
    root = tree.getroot()
    net = root.find('net')
    if net is None:
        raise ValueError("Tag <net> não encontrada no arquivo XML.")

    places = []
    initial_marking = {}
    for p in net.findall('place'):
        p_id = p.attrib.get('id')
        name_elem = p.find('name/value')
        name = name_elem.text.strip() if (name_elem is not None and name_elem.text) else p_id
        marking_elem = p.find('initialMarking/value')
        marking = int(marking_elem.text.strip()) if (marking_elem is not None and marking_elem.text) else 0
        places.append((p_id, name))
        initial_marking[p_id] = marking

    transitions = []
    for t in net.findall('transition'):
        t_id = t.attrib.get('id')
        name_elem = t.find('name/value')
        name = name_elem.text.strip() if (name_elem is not None and name_elem.text) else t_id
        transitions.append((t_id, name))

    place_idx = {p[0]: i for i, p in enumerate(places)}
    trans_idx = {t[0]: i for i, t in enumerate(transitions)}

    n_places = len(places)
    n_trans = len(transitions)

    # Matrizes n_places x n_trans
    D_minus = [[0] * n_trans for _ in range(n_places)]
    D_plus = [[0] * n_trans for _ in range(n_places)]

    for arc in net.findall('arc'):
        source = arc.attrib.get('source')
        target = arc.attrib.get('target')
        val_elem = arc.find('inscription/value')
        weight = int(val_elem.text.strip()) if (val_elem is not None and val_elem.text) else 1

        if source in place_idx and target in trans_idx:
            D_minus[place_idx[source]][trans_idx[target]] += weight
        elif source in trans_idx and target in place_idx:
            D_plus[place_idx[target]][trans_idx[source]] += weight

    D = [[D_plus[i][j] - D_minus[i][j] for j in range(n_trans)] for i in range(n_places)]
    M0 = [initial_marking[p[0]] for p in places]

    return {
        'places': places,
        'transitions': transitions,
        'M0': M0,
        'D_minus': D_minus,
        'D_plus': D_plus,
        'D': D
    }

def print_summary(data):
    print("=" * 60)
    print(" ANÁLISE FORMAL DA REDE DE PETRI (PIPE PNML)")
    print("=" * 60)
    print(f"Lugares ({len(data['places'])}): {[p[1] for p in data['places']]}")
    print(f"Transições ({len(data['transitions'])}): {[t[1] for t in data['transitions']]}")
    print(f"Marcação Inicial M0: {data['M0']}")
    
    print("\nMatriz de Incidência D (Linhas: Lugares, Colunas: Transições):")
    header = "       " + "".join(f"{t[1]:>6}" for t in data['transitions'])
    print(header)
    for i, p in enumerate(data['places']):
        row = f"{p[1]:<6} " + "".join(f"{data['D'][i][j]:>6}" for j in range(len(data['transitions'])))
        print(row)

    # Verificar transições habilitadas em M0
    enabled = []
    for j, (t_id, t_name) in enumerate(data['transitions']):
        is_en = all(data['M0'][i] >= data['D_minus'][i][j] for i in range(len(data['places'])))
        if is_en:
            enabled.append(t_name)

    print(f"\nTransições habilitadas em M0: {enabled if enabled else 'NENHUMA (DEADLOCK IMEDIATO!)'}")
    print("=" * 60)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python petri_validator.py <caminho_arquivo.xml>")
        sys.exit(1)
    net_data = parse_petri_net(sys.argv[1])
    print_summary(net_data)
