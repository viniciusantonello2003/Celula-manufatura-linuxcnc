import sqlite3

conn = sqlite3.connect(r'C:\TIA Projects\PI 9\XRef\XRef.db')
cur = conn.cursor()

print("--- Tabela parts ---")
for row in cur.execute("SELECT * FROM parts"):
    print(row)

print("\n--- Tabela addrs ---")
for row in cur.execute("SELECT * FROM addrs"):
    print(row)
