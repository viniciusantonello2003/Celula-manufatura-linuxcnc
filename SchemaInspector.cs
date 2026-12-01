using System;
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
