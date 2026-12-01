import subprocess
import time

def test_syntax(part_elements, wires_elements, name):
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
                {part_elements}
              </Parts>
              <Wires>
                {wires_elements}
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
                  <Text>Teste</Text>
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
    print(f"=== {name} ===")
    print(out)
    return "SUCESSO" in out

if __name__ == '__main__':
    # Teste 1: Wire com NameCon apontando para outro Wire: <Connection><WireCon ...>
    # Teste 2: Wire com sub-conexoes
    # Teste 3: Part Name="Branch"
    parts1 = '''
        <Access Scope="GlobalVariable" UId="21"><Symbol><Component Name="Botao_Reset_Rearme" /></Symbol></Access>
        <Part Name="Contact" UId="22" />
        <Access Scope="GlobalVariable" UId="23"><Symbol><Component Name="Circuito_Seguranca_OK" /></Symbol></Access>
        <Part Name="Contact" UId="24" />
        <Part Name="Branch" UId="25" />
        <Access Scope="GlobalVariable" UId="26"><Symbol><Component Name="Circuito_Seguranca_OK" /></Symbol></Access>
        <Part Name="Coil" UId="27" />
    '''
    wires1 = '''
        <Wire UId="28"><Powerrail /><NameCon UId="22" Name="in" /><NameCon UId="24" Name="in" /></Wire>
        <Wire UId="29"><IdentCon UId="21" /><NameCon UId="22" Name="operand" /></Wire>
        <Wire UId="30"><IdentCon UId="23" /><NameCon UId="24" Name="operand" /></Wire>
        <Wire UId="31"><NameCon UId="22" Name="out" /><NameCon UId="25" Name="in1" /></Wire>
        <Wire UId="32"><NameCon UId="24" Name="out" /><NameCon UId="25" Name="in2" /></Wire>
        <Wire UId="33"><NameCon UId="25" Name="out" /><NameCon UId="27" Name="in" /></Wire>
        <Wire UId="34"><IdentCon UId="26" /><NameCon UId="27" Name="operand" /></Wire>
    '''
    test_syntax(parts1, wires1, "Part Branch")
