import re

with open(r'c:\Users\compu\Documents\Vinicius\SSH_linuxCNC\documentacao\Ladder\PI4_teste.rungs', 'r', encoding='utf-8') as f:
    text = f.read()

logic_match = re.search(r'content:\s*\|-\s*\n([\s\S]+)', text)
raw_logic = logic_match.group(1)

rungs = []
lines = raw_logic.split('\n')
current_comment = ""
for line in lines:
    line = line.strip()
    if not line:
        continue
    if line.startswith('//'):
        current_comment = line.lstrip('/ ').strip()
        continue
    
    sub_rungs = [r.strip() for r in line.split(';') if r.strip()]
    for r in sub_rungs:
        rungs.append({
            'comment': current_comment,
            'code': r
        })
        current_comment = ""

compile_units = []
uid = 10

def parse_rung_to_flgnet(rung_code, title_text, cu_id):
    global uid
    parts = []
    wires = []
    
    branch_match = re.search(r'\[([^\]]+)\](.*)', rung_code)
    
    if not branch_match:
        tokens = re.findall(r'(XIC|XIO|OTE)\(([A-Za-z0-9_]+)\)', rung_code)
        
        last_out_uid = None
        coil_uid = None
        coil_tag_uid = None
        
        contact_nodes = []
        for op, tag in tokens:
            if op in ('XIC', 'XIO'):
                tag_uid = uid; uid += 1
                part_uid = uid; uid += 1
                parts.append(f'<Access Scope="GlobalVariable" UId="{tag_uid}"><Symbol><Component Name="{tag}" /></Symbol></Access>')
                if op == 'XIO':
                    parts.append(f'<Part Name="Contact" UId="{part_uid}"><Negated Name="operand" /></Part>')
                else:
                    parts.append(f'<Part Name="Contact" UId="{part_uid}" />')
                contact_nodes.append((tag_uid, part_uid))
            elif op == 'OTE':
                coil_tag_uid = uid; uid += 1
                coil_uid = uid; uid += 1
                parts.append(f'<Access Scope="GlobalVariable" UId="{coil_tag_uid}"><Symbol><Component Name="{tag}" /></Symbol></Access>')
                parts.append(f'<Part Name="Coil" UId="{coil_uid}" />')
        
        if contact_nodes:
            w_uid = uid; uid += 1
            wires.append(f'<Wire UId="{w_uid}"><Powerrail /><NameCon UId="{contact_nodes[0][1]}" Name="in" /></Wire>')
            
            for t_uid, p_uid in contact_nodes:
                w_uid = uid; uid += 1
                wires.append(f'<Wire UId="{w_uid}"><IdentCon UId="{t_uid}" /><NameCon UId="{p_uid}" Name="operand" /></Wire>')
                
            for k in range(len(contact_nodes) - 1):
                w_uid = uid; uid += 1
                wires.append(f'<Wire UId="{w_uid}"><NameCon UId="{contact_nodes[k][1]}" Name="out" /><NameCon UId="{contact_nodes[k+1][1]}" Name="in" /></Wire>')
                
            last_out_uid = contact_nodes[-1][1]
        else:
            last_out_uid = None
            
        if coil_uid:
            w_uid = uid; uid += 1
            wires.append(f'<Wire UId="{w_uid}"><IdentCon UId="{coil_tag_uid}" /><NameCon UId="{coil_uid}" Name="operand" /></Wire>')
            w_uid = uid; uid += 1
            if last_out_uid:
                wires.append(f'<Wire UId="{w_uid}"><NameCon UId="{last_out_uid}" Name="out" /><NameCon UId="{coil_uid}" Name="in" /></Wire>')
            else:
                wires.append(f'<Wire UId="{w_uid}"><Powerrail /><NameCon UId="{coil_uid}" Name="in" /></Wire>')

    else:
        branch_content = branch_match.group(1)
        rest_content = branch_match.group(2)
        
        branches = branch_content.split(',')
        
        branch_parts = []
        for b in branches:
            b_tokens = re.findall(r'(XIC|XIO)\(([A-Za-z0-9_]+)\)', b)
            b_nodes = []
            for op, tag in b_tokens:
                tag_uid = uid; uid += 1
                part_uid = uid; uid += 1
                parts.append(f'<Access Scope="GlobalVariable" UId="{tag_uid}"><Symbol><Component Name="{tag}" /></Symbol></Access>')
                if op == 'XIO':
                    parts.append(f'<Part Name="Contact" UId="{part_uid}"><Negated Name="operand" /></Part>')
                else:
                    parts.append(f'<Part Name="Contact" UId="{part_uid}" />')
                b_nodes.append((tag_uid, part_uid))
            branch_parts.append(b_nodes)
            
        rest_tokens = re.findall(r'(XIC|XIO|OTE)\(([A-Za-z0-9_]+)\)', rest_content)
        series_nodes = []
        coil_uid = None
        coil_tag_uid = None
        for op, tag in rest_tokens:
            if op in ('XIC', 'XIO'):
                tag_uid = uid; uid += 1
                part_uid = uid; uid += 1
                parts.append(f'<Access Scope="GlobalVariable" UId="{tag_uid}"><Symbol><Component Name="{tag}" /></Symbol></Access>')
                if op == 'XIO':
                    parts.append(f'<Part Name="Contact" UId="{part_uid}"><Negated Name="operand" /></Part>')
                else:
                    parts.append(f'<Part Name="Contact" UId="{part_uid}" />')
                series_nodes.append((tag_uid, part_uid))
            elif op == 'OTE':
                coil_tag_uid = uid; uid += 1
                coil_uid = uid; uid += 1
                parts.append(f'<Access Scope="GlobalVariable" UId="{coil_tag_uid}"><Symbol><Component Name="{tag}" /></Symbol></Access>')
                parts.append(f'<Part Name="Coil" UId="{coil_uid}" />')
                
        w_uid = uid; uid += 1
        pw_wire = f'<Wire UId="{w_uid}"><Powerrail />'
        for b_nodes in branch_parts:
            if b_nodes:
                pw_wire += f'<NameCon UId="{b_nodes[0][1]}" Name="in" />'
        pw_wire += '</Wire>'
        wires.append(pw_wire)
        
        for b_nodes in branch_parts:
            for t_uid, p_uid in b_nodes:
                w_uid = uid; uid += 1
                wires.append(f'<Wire UId="{w_uid}"><IdentCon UId="{t_uid}" /><NameCon UId="{p_uid}" Name="operand" /></Wire>')
            for k in range(len(b_nodes) - 1):
                w_uid = uid; uid += 1
                wires.append(f'<Wire UId="{w_uid}"><NameCon UId="{b_nodes[k][1]}" Name="out" /><NameCon UId="{b_nodes[k+1][1]}" Name="in" /></Wire>')
                
        w_uid = uid; uid += 1
        conv_wire = f'<Wire UId="{w_uid}">'
        for b_nodes in branch_parts:
            if b_nodes:
                conv_wire += f'<NameCon UId="{b_nodes[-1][1]}" Name="out" />'
        
        if series_nodes:
            conv_wire += f'<NameCon UId="{series_nodes[0][1]}" Name="in" />'
            conv_wire += '</Wire>'
            wires.append(conv_wire)
            
            for t_uid, p_uid in series_nodes:
                w_uid = uid; uid += 1
                wires.append(f'<Wire UId="{w_uid}"><IdentCon UId="{t_uid}" /><NameCon UId="{p_uid}" Name="operand" /></Wire>')
            for k in range(len(series_nodes) - 1):
                w_uid = uid; uid += 1
                wires.append(f'<Wire UId="{w_uid}"><NameCon UId="{series_nodes[k][1]}" Name="out" /><NameCon UId="{series_nodes[k+1][1]}" Name="in" /></Wire>')
                
            last_out_uid = series_nodes[-1][1]
        else:
            if coil_uid:
                conv_wire += f'<NameCon UId="{coil_uid}" Name="in" />'
            conv_wire += '</Wire>'
            wires.append(conv_wire)
            last_out_uid = None
            
        if coil_uid:
            w_uid = uid; uid += 1
            wires.append(f'<Wire UId="{w_uid}"><IdentCon UId="{coil_tag_uid}" /><NameCon UId="{coil_uid}" Name="operand" /></Wire>')
            if last_out_uid:
                w_uid = uid; uid += 1
                wires.append(f'<Wire UId="{w_uid}"><NameCon UId="{last_out_uid}" Name="out" /><NameCon UId="{coil_uid}" Name="in" /></Wire>')

    cu_xml = f'''      <SW.Blocks.CompileUnit ID="{cu_id}" CompositionName="CompileUnits">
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
    return cu_xml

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
      <Name>FB_Ladder_Visual_Celula</Name>
      <Number>10</Number>
      <ProgrammingLanguage>LAD</ProgrammingLanguage>
    </AttributeList>
    <ObjectList>
'''

cu_id_counter = 100
for idx, r in enumerate(rungs, 1):
    comment_clean = r['comment'].replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;') if r['comment'] else ''
    title = f"Rede {idx}: {comment_clean if comment_clean else r['code'][:35]}"
    cu = parse_rung_to_flgnet(r['code'], title, cu_id_counter)
    compile_units.append(cu)
    cu_id_counter += 10

xml_footer = '''
    </ObjectList>
  </SW.Blocks.FB>
</Document>
'''

full_xml = xml_header + '\n'.join(compile_units) + xml_footer

out_path = r'c:\Users\compu\Documents\Vinicius\SSH_linuxCNC\documentacao\Ladder\FB_Ladder_Visual_Celula.xml'
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(full_xml)

print(f"Gerado com sucesso! Total de redes: {len(rungs)} em: {out_path}")
