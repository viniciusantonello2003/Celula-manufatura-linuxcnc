import subprocess
import time

def test_wire_combos(wire_content, desc):
    xml = f'''<?xml version="1.0" encoding="utf-8"?>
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
      <Name>FB_Test_LAD</Name>
      <Number>15</Number>
      <ProgrammingLanguage>LAD</ProgrammingLanguage>
    </AttributeList>
    <ObjectList>
      <SW.Blocks.CompileUnit ID="100" CompositionName="CompileUnits">
        <AttributeList>
          <NetworkSource>
            <FlgNet xmlns="http://www.siemens.com/automation/Openness/SW/NetworkSource/FlgNet/v2">
              <Parts>
                <Access Scope="GlobalVariable" UId="21"><Symbol><Component Name="Botao_Reset_Rearme" /></Symbol></Access>
                <Part Name="Contact" UId="22" />
                <Access Scope="GlobalVariable" UId="23"><Symbol><Component Name="Circuito_Seguranca_OK" /></Symbol></Access>
                <Part Name="Contact" UId="24" />
                <Access Scope="GlobalVariable" UId="25"><Symbol><Component Name="Circuito_Seguranca_OK" /></Symbol></Access>
                <Part Name="Coil" UId="26" />
              </Parts>
              <Wires>
                {wire_content}
              </Wires>
            </FlgNet>
          </NetworkSource>
          <ProgrammingLanguage>LAD</ProgrammingLanguage>
        </AttributeList>
        <ObjectList>
          <MultilingualText ID="101" CompositionName="Title">
            <ObjectList>
              <MultilingualTextItem ID="102" CompositionName="Items">
                <AttributeList>
                  <Culture>en-US</Culture>
                  <Text>Teste Paralelo Simples</Text>
                </AttributeList>
              </MultilingualTextItem>
            </ObjectList>
          </MultilingualText>
        </ObjectList>
      </SW.Blocks.CompileUnit>
    </ObjectList>
  </SW.Blocks.FB>
</Document>'''
    with open('test_block.xml', 'w', encoding='utf-8') as f:
        f.write(xml)
        
    subprocess.run(['scp', 'test_block.xml', 'ChefeLab@172.16.144.187:C:/TIA Projects/PI 9 Vinicius/FB_Ladder_Visual_Celula.xml'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    subprocess.run(['ssh', 'ChefeLab@172.16.144.187', 'schtasks /run /tn RunAuto'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    time.sleep(3)
    p3 = subprocess.run(['ssh', 'ChefeLab@172.16.144.187', 'type "C:\\TIA Projects\\automation_out.log"'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out = p3.stdout.decode('cp1252', errors='ignore')
    print(f"=== {desc} ===")
    print(out)
    return "SUCESSO" in out

if __name__ == '__main__':
    # Caso mais simples possivel: Dois contatos em paralelo direto na bobina:
    # [Botao_Reset_Rearme, Circuito_Seguranca_OK] OTE(Circuito_Seguranca_OK)
    
    # Tentativa 1: Wire de entrada com Powerrail para ambos, Wire de saida ligando ambos a Coil in
    t1 = '''
        <Wire UId="30"><Powerrail /><NameCon UId="22" Name="in" /><NameCon UId="24" Name="in" /></Wire>
        <Wire UId="31"><IdentCon UId="21" /><NameCon UId="22" Name="operand" /></Wire>
        <Wire UId="32"><IdentCon UId="23" /><NameCon UId="24" Name="operand" /></Wire>
        <Wire UId="33"><IdentCon UId="25" /><NameCon UId="26" Name="operand" /></Wire>
        <Wire UId="34"><NameCon UId="22" Name="out" /><NameCon UId="24" Name="out" /><NameCon UId="26" Name="in" /></Wire>
    '''
    
    # Tentativa 2: Ordem invertida no wire 34: NameCon in primeiro, depois os out
    t2 = '''
        <Wire UId="30"><Powerrail /><NameCon UId="22" Name="in" /><NameCon UId="24" Name="in" /></Wire>
        <Wire UId="31"><IdentCon UId="21" /><NameCon UId="22" Name="operand" /></Wire>
        <Wire UId="32"><IdentCon UId="23" /><NameCon UId="24" Name="operand" /></Wire>
        <Wire UId="33"><IdentCon UId="25" /><NameCon UId="26" Name="operand" /></Wire>
        <Wire UId="34"><NameCon UId="26" Name="in" /><NameCon UId="22" Name="out" /><NameCon UId="24" Name="out" /></Wire>
    '''

    for t, d in [(t1, "t1: out antes de in"), (t2, "t2: in antes de out")]:
        if test_wire_combos(t, d):
            print("SUCESSO: " + d)
            break
