import subprocess

cs_code = r'''using System;
using System.IO;
using System.Reflection;
using System.Text.RegularExpressions;

public class FindSimaticMLTags
{
    public static void Main()
    {
        string dll = @"C:\Program Files\Siemens\Automation\Portal V15\PublicAPI\V15\Siemens.Engineering.dll";
        byte[] bytes = File.ReadAllBytes(dll);
        string text = System.Text.Encoding.ASCII.GetString(bytes);
        
        MatchCollection matches = Regex.Matches(text, @"[A-Za-z0-9_]*Con\b");
        Console.WriteLine("Conexoes encontradas:");
        var set = new System.Collections.Generic.HashSet<string>();
        foreach (Match m in matches)
        {
            if (m.Value.Length > 3 && m.Value.Length < 20) set.Add(m.Value);
        }
        foreach (var s in set) Console.WriteLine(" - " + s);
    }
}
'''

with open('FindSimaticMLTags.cs', 'w', encoding='utf-8') as f:
    f.write(cs_code)

subprocess.run(['scp', 'FindSimaticMLTags.cs', 'ChefeLab@172.16.144.187:C:/TIA Projects/FindSimaticMLTags.cs'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
csc = r'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /out:"C:\TIA Projects\FindSimaticMLTags.exe" "C:\TIA Projects\FindSimaticMLTags.cs"'
subprocess.run(['ssh', 'ChefeLab@172.16.144.187', csc], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
p = subprocess.run(['ssh', 'ChefeLab@172.16.144.187', r'C:\TIA Projects\FindSimaticMLTags.exe'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
print(p.stdout.decode('cp1252', errors='ignore'))
