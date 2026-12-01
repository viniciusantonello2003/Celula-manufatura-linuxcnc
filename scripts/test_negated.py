import subprocess
import time

def test_negated(part_xml):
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
                <Access Scope="GlobalVariable" UId="10"><Symbol><Component Name="Circuito_Seguranca_OK" /></Symbol></Access>
                {part_xml}
                <Access Scope="GlobalVariable" UId="12"><Symbol><Component Name="P1" /></Symbol></Access>
                <Part Name="Coil" UId="13" />
              </Parts>
              <Wires>
                <Wire UId="14"><Powerrail /><NameCon UId="11" Name="in" /></Wire>
                <Wire UId="15"><IdentCon UId="10" /><NameCon UId="11" Name="operand" /></Wire>
                <Wire UId="16"><IdentCon UId="12" /><NameCon UId="13" Name="operand" /></Wire>
                <Wire UId="17"><NameCon UId="11" Name="out" /><NameCon UId="13" Name="in" /></Wire>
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
                  <Text>Rede de Teste</Text>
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
    print(f"=== TESTE COM: {part_xml} ===")
    print(out)
    return "SUCESSO" in out

if __name__ == '__main__':
    tests = [
        '<Part Name="Contact" UId="11"><Negated Name="operand" /></Part>',
        '<Part Name="Contact" UId="11"><Negated Name="in" /></Part>',
        '<Part Name="Contact" UId="11" Negate="true" />',
        '<Part Name="Contact" UId="11" Inverted="true" />',
        '<Part Name="Not" UId="11" />'
    ]
    for t in tests:
        if test_negated(t):
            print(f">>> SINTAXE NEGADA CORRETA: {t}")
            break
