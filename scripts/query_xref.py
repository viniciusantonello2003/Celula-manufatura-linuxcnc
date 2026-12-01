import sqlite3

conn = sqlite3.connect(r'C:\TIA Projects\PI 9\XRef\XRef.db')
cur = conn.cursor()

print("Tabelas no XRef.db:")
for row in cur.execute("SELECT name FROM sqlite_master WHERE type='table'"):
    print(" -", row[0])

print("\nConteudo da tabela rels / objs:")
try:
    for row in cur.execute("SELECT * FROM objs LIMIT 20"):
        print("OBJS:", row)
except Exception as e:
    print("Erro objs:", e)

try:
    for row in cur.execute("SELECT * FROM rels LIMIT 20"):
        print("RELS:", row)
except Exception as e:
    print("Erro rels:", e)
