import re

with open(r'documentacao\Ladder\PI4_teste.rungs', 'r', encoding='utf-8') as f:
    text = f.read()

logic_match = re.search(r'content:\s*\|-\s*\n([\s\S]+)', text)
raw_logic = logic_match.group(1)

rungs = []
lines = raw_logic.split('\n')
current_comment = ""
for line in lines:
    line = line.strip()
    if not line: continue
    if line.startswith('//'):
        current_comment = line.lstrip('/ ').strip()
        continue
    for r in line.split(';'):
        if r.strip():
            rungs.append({
                'comment': current_comment,
                'code': r.strip()
            })
            current_comment = ""

def generate_network_xml(title_text, cu_id, contacts_list, coil_tag, coil_type='Coil'):
    # contacts_list: list of (tag, is_negated)
    # coil_tag: string
    uid = 21
    parts = []
    wires = []
    
    contact_parts = []
    for tag, is_neg in contacts_list:
        tag_uid = uid; uid += 1
        part_uid = uid; uid += 1
        parts.append(f'<Access Scope="GlobalVariable" UId="{tag_uid}"><Symbol><Component Name="{tag}" /></Symbol></Access>')
        if is_neg:
            parts.append(f'<Part Name="Contact" UId="{part_uid}"><Negated Name="operand" /></Part>')
        else:
            parts.append(f'<Part Name="Contact" UId="{part_uid}" />')
        contact_parts.append((tag_uid, part_uid))
        
    coil_tag_uid = uid; uid += 1
    coil_uid = uid; uid += 1
    parts.append(f'<Access Scope="GlobalVariable" UId="{coil_tag_uid}"><Symbol><Component Name="{coil_tag}" /></Symbol></Access>')
    parts.append(f'<Part Name="{coil_type}" UId="{coil_uid}" />')
    
    # Wires
    # 1. Powerrail to first contact
    w_uid = uid; uid += 1
    wires.append(f'<Wire UId="{w_uid}"><Powerrail /><NameCon UId="{contact_parts[0][1]}" Name="in" /></Wire>')
    
    # 2. Tag operands to contacts
    for tag_uid, part_uid in contact_parts:
        w_uid = uid; uid += 1
        wires.append(f'<Wire UId="{w_uid}"><IdentCon UId="{tag_uid}" /><NameCon UId="{part_uid}" Name="operand" /></Wire>')
        
    # 3. Serial chain between contacts
    for k in range(len(contact_parts) - 1):
        w_uid = uid; uid += 1
        wires.append(f'<Wire UId="{w_uid}"><NameCon UId="{contact_parts[k][1]}" Name="out" /><NameCon UId="{contact_parts[k+1][1]}" Name="in" /></Wire>')
        
    # 4. Coil operand
    w_uid = uid; uid += 1
    wires.append(f'<Wire UId="{w_uid}"><IdentCon UId="{coil_tag_uid}" /><NameCon UId="{coil_uid}" Name="operand" /></Wire>')
    
    # 5. Last contact out to Coil in
    w_uid = uid; uid += 1
    wires.append(f'<Wire UId="{w_uid}"><NameCon UId="{contact_parts[-1][1]}" Name="out" /><NameCon UId="{coil_uid}" Name="in" /></Wire>')
    
    xml = f'''      <SW.Blocks.CompileUnit ID="{cu_id}" CompositionName="CompileUnits">
        <AttributeList>
          <NetworkSource>
            <FlgNet xmlns="http://www.siemens.com/automation/Openness/SW/NetworkSource/FlgNet/v2">
              <Parts>
                {''.join(parts)}
              </Parts>
              <Wires>
                {''.join(wires)}
              </Wires>
            </FlgNet>
          </NetworkSource>
          <ProgrammingLanguage>LAD</ProgrammingLanguage>
        </AttributeList>
        <ObjectList>
          <MultilingualText ID="{cu_id+1}" CompositionName="Title">
            <ObjectList>
              <MultilingualTextItem ID="{cu_id+2}" CompositionName="Items">
                <AttributeList>
                  <Culture>en-US</Culture>
                  <Text>{title_text}</Text>
                </AttributeList>
              </MultilingualTextItem>
            </ObjectList>
          </MultilingualText>
        </ObjectList>
      </SW.Blocks.CompileUnit>'''
    return xml

compile_units = []
cu_id_counter = 100
net_idx = 1

for r in rungs:
    code = r['code']
    comment = r['comment'].replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;') if r['comment'] else ''
    
    branch_match = re.search(r'\[([^\]]+)\](.*)', code)
    if not branch_match:
        # Puramente serial
        tokens = re.findall(r'(XIC|XIO|OTE)\(([A-Za-z0-9_]+)\)', code)
        contacts = []
        coil = None
        for op, tag in tokens:
            if op == 'XIC': contacts.append((tag, False))
            elif op == 'XIO': contacts.append((tag, True))
            elif op == 'OTE': coil = tag
        if contacts and coil:
            title = f"Rede {net_idx}: {comment if comment else code[:35]}"
            cu = generate_network_xml(title, cu_id_counter, contacts, coil)
            compile_units.append(cu)
            cu_id_counter += 10
            net_idx += 1
    else:
        # Com paralelo: expande ramos
        branch_content = branch_match.group(1)
        rest_content = branch_match.group(2)
        
        rest_tokens = re.findall(r'(XIC|XIO|OTE)\(([A-Za-z0-9_]+)\)', rest_content)
        rest_contacts = []
        coil = None
        for op, tag in rest_tokens:
            if op == 'XIC': rest_contacts.append((tag, False))
            elif op == 'XIO': rest_contacts.append((tag, True))
            elif op == 'OTE': coil = tag
            
        branches = branch_content.split(',')
        for b_idx, b in enumerate(branches, 1):
            b_tokens = re.findall(r'(XIC|XIO)\(([A-Za-z0-9_]+)\)', b)
            b_contacts = [(tag, op == 'XIO') for op, tag in b_tokens]
            full_contacts = b_contacts + rest_contacts
            if full_contacts and coil:
                title = f"Rede {net_idx} (Ramo {b_idx}): {comment if comment else code[:30]}"
                cu = generate_network_xml(title, cu_id_counter, full_contacts, coil)
                compile_units.append(cu)
                cu_id_counter += 10
                net_idx += 1

xml_header = '''<?xml version="1.0" encoding="utf-8"?>
<Document>
  <Engineering version="V15" />
  <SW.Blocks.FB ID="0">
    <AttributeList>
      <Interface>
        <Sections xmlns="http://www.siemens.com/automation/Openness/SW/Interface/v3">
          <Section Name="Input" />
          <Section Name="Output" />
          <Section Name="InOut" />
          <Section Name="Static" />
          <Section Name="Temp" />
          <Section Name="Constant" />
        </Sections>
      </Interface>
      <MemoryLayout>Optimized</MemoryLayout>
      <Name>Block_1</Name>
      <Number>1</Number>
      <ProgrammingLanguage>LAD</ProgrammingLanguage>
    </AttributeList>
    <ObjectList>
'''

xml_footer = '''
    </ObjectList>
  </SW.Blocks.FB>
</Document>
'''

full_xml = xml_header + '\n'.join(compile_units) + xml_footer

out_path = r'documentacao\Ladder\FB_Ladder_Visual_Celula.xml'
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(full_xml)

print(f"Gerado com sucesso! Total de redes gráficas LAD geradas: {net_idx-1}")
