import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
import csv

# Ler o CSV gerado
tags = []
with open(r'c:\Users\compu\Documents\Vinicius\SSH_linuxCNC\documentacao\Ladder\Tags_PI4_TiaPortal.csv', 'r', encoding='utf-8-sig') as f:
    reader = csv.reader(f, delimiter=';')
    header = next(reader)
    for row in reader:
        if len(row) >= 5:
            tags.append({
                'Name': row[0],
                'Path': row[1],
                'DataType': row[2],
                'Address': row[3],
                'Comment': row[4]
            })

# Criar workbook Excel no padrão exato do TIA Portal
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "PLC Tags"

# Cabeçalhos do TIA Portal
headers = ["Name", "Path", "Data Type", "Logical Address", "Comment", "Hmi Visible", "Hmi Accessible", "Hmi Writeable"]
ws.append(headers)

# Estilização básica
for col_num, h in enumerate(headers, 1):
    cell = ws.cell(row=1, column=col_num)
    cell.font = Font(bold=True)

# Inserir tags
for t in tags:
    ws.append([
        t['Name'],
        'Default tag table',
        t['DataType'],
        t['Address'],
        t['Comment'],
        'True',
        'True',
        'True'
    ])

# Ajustar larguras
ws.column_dimensions['A'].width = 35
ws.column_dimensions['B'].width = 20
ws.column_dimensions['C'].width = 15
ws.column_dimensions['D'].width = 18
ws.column_dimensions['E'].width = 50

xlsx_path = r'c:\Users\compu\Documents\Vinicius\SSH_linuxCNC\documentacao\Ladder\Tags_PI4_Celula.xlsx'
wb.save(xlsx_path)
print(f"Planilha Excel TIA Portal gerada com sucesso: {xlsx_path} ({len(tags)} tags)")
