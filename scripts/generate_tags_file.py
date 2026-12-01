import re
import csv

# Lê o PI4_teste.rungs e extrai todas as tags
tags = []
with open(r'c:\Users\compu\Documents\Vinicius\SSH_linuxCNC\documentacao\Ladder\PI4_teste.rungs', 'r', encoding='utf-8') as f:
    content = f.read()

# Procura nos parâmetros e localTags
param_matches = re.findall(r'- name:\s*([A-Za-z0-9_]+)\s*(?:description:\s*([^\n]+))?\s*(?:usage:\s*([^\n]+))?\s*dataType:\s*([A-Za-z0-9_]+)', content)
for m in param_matches:
    name, desc, usage, dtype = m
    tags.append({
        'Name': name,
        'DataType': dtype if dtype else 'Bool',
        'Comment': desc.strip() if desc else ''
    })

# Também procura ocorrências de XIC, XIO, OTE na lógica
logic_tags = re.findall(r'(?:XIC|XIO|OTE)\(([A-Za-z0-9_]+)\)', content)
existing_names = set(t['Name'] for t in tags)
for lt in logic_tags:
    if lt not in existing_names:
        tags.append({
            'Name': lt,
            'DataType': 'Bool',
            'Comment': f'Tag do Ladder {lt}'
        })
        existing_names.add(lt)

print(f"Total de tags extraídas: {len(tags)}")

# Atribui endereços de memória %M sequenciais
m_byte = 10
m_bit = 0
for t in tags:
    t['Address'] = f"%M{m_byte}.{m_bit}"
    m_bit += 1
    if m_bit >= 8:
        m_bit = 0
        m_byte += 1

# Gera arquivo CSV compatível com importação do TIA Portal (SDF / CSV padrão Siemens)
csv_path = r'c:\Users\compu\Documents\Vinicius\SSH_linuxCNC\documentacao\Ladder\Tags_PI4_TiaPortal.csv'
with open(csv_path, 'w', encoding='utf-8-sig', newline='') as f:
    writer = csv.writer(f, delimiter=';')
    writer.writerow(['Name', 'Path', 'Data Type', 'Logical Address', 'Comment'])
    for t in tags:
        writer.writerow([t['Name'], 'Default tag table', t['DataType'], t['Address'], t['Comment']])

print(f"Arquivo CSV de tags gerado em: {csv_path}")

# Gera arquivo XML SimaticML de TagTable para o TIA Portal
xml_tags = [
    '<?xml version="1.0" encoding="utf-8"?>',
    '<Document>',
    '  <Engineering version="V15" />',
    '  <SW.Tags.PlcTagTable ID="0">',
    '    <AttributeList>',
    '      <Name>Tags_PI4_Celula</Name>',
    '    </AttributeList>',
    '    <ObjectList>'
]

for idx, t in enumerate(tags, 1):
    xml_tags.append(f'      <SW.Tags.PlcTag ID="{idx}" CompositionName="Tags">')
    xml_tags.append('        <AttributeList>')
    xml_tags.append(f'          <DataTypeName>{t["DataType"]}</DataTypeName>')
    xml_tags.append(f'          <LogicalAddress>{t["Address"]}</LogicalAddress>')
    xml_tags.append(f'          <Name>{t["Name"]}</Name>')
    xml_tags.append(f'          <Comment><MultiLanguageText Lang="pt-BR">{t["Comment"]}</MultiLanguageText></Comment>')
    xml_tags.append('        </AttributeList>')
    xml_tags.append('      </SW.Tags.PlcTag>')

xml_tags.append('    </ObjectList>')
xml_tags.append('  </SW.Tags.PlcTagTable>')
xml_tags.append('</Document>')

xml_path = r'c:\Users\compu\Documents\Vinicius\SSH_linuxCNC\documentacao\Ladder\Tags_PI4_Celula.xml'
with open(xml_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(xml_tags))

print(f"Arquivo XML de tags gerado em: {xml_path}")
