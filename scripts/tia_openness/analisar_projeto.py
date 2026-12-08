# -*- coding: utf-8 -*-
"""
Script de Analise do Projeto TIA Portal PI 9 (Professor)
"""
import os
import sys
import sqlite3
import re

PROJECT_DIR = r"C:\TIA Projects\PI 9 Vinicius"

def inspect_xref():
    db_path = os.path.join(PROJECT_DIR, "XRef", "XRef.db")
    if not os.path.exists(db_path):
        print(f"XRef.db nao encontrado em {db_path}")
        return
    
    print("=" * 60)
    print("ANALISE DO BANCO SQLITE XRef.db:")
    print("=" * 60)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    
    tables = cur.execute("SELECT name FROM sqlite_master WHERE type='table';").fetchall()
    print("Tabelas encontradas:", [t[0] for t in tables])
    
    for t in tables:
        t_name = t[0]
        try:
            cols = [c[1] for c in cur.execute(f"PRAGMA table_info({t_name});").fetchall()]
            rows = cur.execute(f"SELECT * FROM {t_name} LIMIT 50;").fetchall()
            print(f"\n--- Tabela: {t_name} ({len(rows)} linhas amostradas) ---")
            print("Colunas:", cols)
            for r in rows[:15]:
                # Filtrar valores interessantes
                r_str = str(r)
                if any(k in r_str.lower() for k in ['mb', 'modbus', 'client', 'linux', 'robo', 'ob', 'fb', 'db', 'fc', 'data', 'block']):
                    print("  [MATCH]:", r)
        except Exception as e:
            print(f"Erro ao ler {t_name}: {e}")
            
    conn.close()

def scan_strings():
    print("\n" + "=" * 60)
    print("VARREDURA DE STRINGS NO PEData.plf e ARQUIVOS DO PROJETO:")
    print("=" * 60)
    
    targets = [
        os.path.join(PROJECT_DIR, "System", "PEData.plf"),
        os.path.join(PROJECT_DIR, "PI 9 Vinicius.ap15")
    ]
    
    keywords = [
        r'MB_CLIENT', r'MB_DATA_PTR', r'MB_ADDR', r'MB_MODE', r'MB_DATA_ADDR', r'MB_DATA_LEN',
        r'TCON_IP_v4', r'TCON_Configured', r'172\.16\.\d+\.\d+', r'192\.168\.\d+\.\d+',
        r'LinuxCNC', r'Robo', r'ABB', r'Mirac', r'Triac', r'DB\d+', r'Data_block',
        r'FB\d+', r'FC\d+', r'OB\d+', r'Modbus'
    ]
    pattern = re.compile('|'.join(keywords), re.IGNORECASE)
    
    for t_path in targets:
        if not os.path.exists(t_path):
            continue
        print(f"\nVasculhando: {t_path} ({os.path.getsize(t_path)} bytes)...")
        try:
            with open(t_path, "rb") as f:
                content = f.read()
            
            # Buscar strings ASCII
            ascii_matches = set()
            for m in pattern.finditer(content.decode('latin-1', errors='ignore')):
                start = max(0, m.start() - 30)
                end = min(len(content), m.end() + 50)
                snippet = content[start:end].decode('latin-1', errors='ignore')
                clean_snippet = re.sub(r'[\x00-\x1f\x7f-\x9f]', ' ', snippet).strip()
                if len(clean_snippet) > 5:
                    ascii_matches.add(clean_snippet)
            
            print(f"Total de ocorrencias encontradas: {len(ascii_matches)}")
            for item in sorted(list(ascii_matches))[:40]:
                print("  •", item)
                
        except Exception as e:
            print(f"Erro ao vasculhar {t_path}: {e}")

if __name__ == "__main__":
    inspect_xref()
    scan_strings()
