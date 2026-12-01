# -*- coding: utf-8 -*-
"""
Extrator das variaveis de MB_DB e chamadas do OB1
"""
import os
import re

PE_PATH = r"C:\TIA Projects\PI 9 Vinicius\System\PEData.plf"

def parse_blocks():
    with open(PE_PATH, "rb") as f:
        data = f.read()

    # Procurar declaracoes de variaveis dentro do MB_DB
    print("=" * 60)
    print("EXTRACAO DE VARIAVEIS DO MB_DB:")
    print("=" * 60)
    
    # Procurar por strings de texto com nomes legíveis
    strings = re.findall(b'[\x20-\x7e]{4,}', data)
    
    mb_db_vars = []
    capture = False
    for s in strings:
        s_txt = s.decode('latin-1')
        if "MB_DB" in s_txt:
            capture = True
        if capture:
            if any(term in s_txt for term in ['REQ', 'DISCONNECT', 'MB_MODE', 'MB_DATA_ADDR', 'MB_DATA_LEN', 'MB_DATA_PTR', 'CONNECT', 'STATUS', 'ERROR', 'DONE']):
                mb_db_vars.append(s_txt)
    
    for v in set(mb_db_vars):
        print("  •", v)

    print("\n" + "=" * 60)
    print("TRECHOS COM NOMES DE TAGS E COMENTARIOS:")
    print("=" * 60)
    relevant_tags = set()
    for s in strings:
        s_txt = s.decode('latin-1')
        if any(w in s_txt.lower() for w in ['torno', 'fresa', 'robo', 'linux', 'castanha', 'porta', 'morsa', 'start', 'peca', 'sensor', 'status', 'ip_']):
            relevant_tags.add(s_txt)
            
    for t in sorted(list(relevant_tags))[:50]:
        print("  [TAG/TEXTO]:", t)

if __name__ == "__main__":
    parse_blocks()
