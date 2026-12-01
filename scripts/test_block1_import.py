import subprocess
import time

xml = '''<?xml version="1.0" encoding="utf-8"?>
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
      <SW.Blocks.CompileUnit ID="100" CompositionName="CompileUnits">
        <AttributeList>
          <NetworkSource>
            <FlgNet xmlns="http://www.siemens.com/automation/Openness/SW/NetworkSource/FlgNet/v2">
              <Parts>
                <Access Scope="GlobalVariable" UId="21"><Symbol><Component Name="Circuito_Seguranca_OK" /></Symbol></Access>
                <Part Name="Contact" UId="22" />
                <Access Scope="GlobalVariable" UId="23"><Symbol><Component Name="P1" /></Symbol></Access>
                <Part Name="Coil" UId="24" />
              </Parts>
              <Wires>
                <Wire UId="25"><Powerrail /><NameCon UId="22" Name="in" /></Wire>
                <Wire UId="26"><IdentCon UId="21" /><NameCon UId="22" Name="operand" /></Wire>
                <Wire UId="27"><IdentCon UId="23" /><NameCon UId="24" Name="operand" /></Wire>
                <Wire UId="28"><NameCon UId="22" Name="out" /><NameCon UId="24" Name="in" /></Wire>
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
                  <Text>Rede 1: Seguranca</Text>
                </AttributeList>
              </MultilingualTextItem>
            </ObjectList>
          </MultilingualText>
        </ObjectList>
      </SW.Blocks.CompileUnit>
    </ObjectList>
  </SW.Blocks.FB>
</Document>'''

with open('test_block1.xml', 'w', encoding='utf-8') as f:
    f.write(xml)

subprocess.run(['scp', 'test_block1.xml', 'ChefeLab@172.16.144.187:C:/TIA Projects/PI 9 Vinicius/FB_Ladder_Visual_Celula.xml'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
subprocess.run(['ssh', 'ChefeLab@172.16.144.187', 'schtasks /run /tn RunAuto'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
time.sleep(3)
p = subprocess.run(['ssh', 'ChefeLab@172.16.144.187', 'type "C:\\TIA Projects\\automation_out.log"'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
print(p.stdout.decode('cp1252', errors='ignore'))
