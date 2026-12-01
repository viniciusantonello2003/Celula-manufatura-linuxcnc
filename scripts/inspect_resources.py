import subprocess

cs_code = r'''using System;
using System.IO;
using System.Reflection;

public class SchemaInspector
{
    public static void Main()
    {
        string dir = @"C:\Program Files\Siemens\Automation\Portal V15\PublicAPI\V15";
        foreach (string file in Directory.GetFiles(dir, "*.dll"))
        {
            try
            {
                Assembly asm = Assembly.LoadFrom(file);
                foreach (string res in asm.GetManifestResourceNames())
                {
                    if (res.EndsWith(".xsd", StringComparison.OrdinalIgnoreCase))
                    {
                        Console.WriteLine(Path.GetFileName(file) + " -> " + res);
                        using (Stream s = asm.GetManifestResourceStream(res))
                        using (StreamReader r = new StreamReader(s))
                        {
                            string content = r.ReadToEnd();
                            if (content.Contains("FlgNet") || content.Contains("Contact"))
                            {
                                File.WriteAllText(@"C:\TIA Projects\" + res, content);
                                Console.WriteLine("SALVOU: " + res);
                            }
                        }
                    }
                }
            }
            catch {}
        }
    }
}
'''

with open('SchemaInspector.cs', 'w', encoding='utf-8') as f:
    f.write(cs_code)

subprocess.run(['scp', 'SchemaInspector.cs', 'ChefeLab@172.16.144.187:C:/TIA Projects/SchemaInspector.cs'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
csc = r'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /out:"C:\TIA Projects\SchemaInspector.exe" "C:\TIA Projects\SchemaInspector.cs"'
subprocess.run(['ssh', 'ChefeLab@172.16.144.187', csc], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
p = subprocess.run(['ssh', 'ChefeLab@172.16.144.187', r'C:\TIA Projects\SchemaInspector.exe'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
print(p.stdout.decode('cp1252', errors='ignore'))
