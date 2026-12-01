using System;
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
