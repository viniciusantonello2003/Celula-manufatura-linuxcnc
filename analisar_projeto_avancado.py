# -*- coding: utf-8 -*-
"""
Extrator Avancado de Logica e Variaveis do PEData.plf
"""
import os
import re

PE_PATH = r"C:\TIA Projects\PI 9 Vinicius\System\PEData.plf"

def extract_detailed_info():
    with open(PE_PATH, "rb") as f:
        data = f.read()
    
    # 1. Procurar por XMLs embutidos (muitos blocos do TIA ficam em XML compactado/texto)
    xml_chunks = re.findall(b'<[A-Za-z0-9_:]+[^>]*>.*?</[A-Za-z0-9_:]+>', data, re.DOTALL)
    print(f"Chunks XML encontrados: {len(xml_chunks)}")
    for chunk in xml_chunks[:20]:
        try:
            s = chunk.decode('utf-8', errors='ignore')
            if any(k in s.lower() for k in ['mb_client', 'modbus', 'db', 'ob1', '172.16']):
                print("\n[XML MATCH]:", s[:500])
        except:
            pass

    # 2. Procurar por trechos contendo 172.16.145
    print("\n--- DETALHES DE REDE (IPs) ---")
    for m in re.finditer(b'172\\.16\\.[0-9]+\\.[0-9]+', data):
        start = max(0, m.start() - 100)
        end = min(len(data), m.end() + 100)
        snippet = data[start:end]
        clean = re.sub(rb'[\x00-\x1f\x7f-\xff]', b' ', snippet).decode('latin-1')
        print("IP Contexto:", re.sub(r'\s+', ' ', clean))

    # 3. Procurar por variáveis e símbolos do OB1 e DBs
    print("\n--- VARIAVEIS E SIMBOLOS DE BLOCOS ---")
    symbol_matches = set()
    # Buscar nomes de tags típicas
    for m in re.finditer(rb'([A-Za-z0-9_]{3,30})\x00+(Bool|Int|Word|DWord|Real|Time)', data):
        symbol_matches.add(f"{m.group(1).decode('latin-1')}: {m.group(2).decode('latin-1')}")
    
    print(f"Total de variaveis encontradas: {len(symbol_matches)}")
    for sym in sorted(list(symbol_matches)):
        print("  •", sym)

    # 4. Procurar por blocos e chamadas de MB_CLIENT
    print("\n--- PARAMETROS DO MB_CLIENT ---")
    mb_snippets = set()
    for m in re.finditer(rb'MB_CLIENT[A-Za-z0-9_]*', data):
        start = max(0, m.start() - 80)
        end = min(len(data), m.end() + 150)
        snip = data[start:end]
        clean = re.sub(rb'[\x00-\x1f\x7f-\xff]', b' ', snip).decode('latin-1')
        clean = re.sub(r'\s+', ' ', clean).strip()
        mb_snippets.add(clean)
    for ms in sorted(list(mb_snippets))[:15]:
        print("  •", ms)

if __name__ == "__main__":
    extract_detailed_info()
