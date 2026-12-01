using System;
using System.IO;
using System.IO.Compression;
using System.Text;

public class ZlibExtractor
{
    public static string TryDecompress(byte[] data, int startOffset, int searchRange)
    {
        for (int i = startOffset; i < startOffset + searchRange && i < data.Length - 10; i++)
        {
            if (data[i] == 0x78)
            {
                try
                {
                    using (MemoryStream ms = new MemoryStream(data, i + 2, data.Length - (i + 2)))
                    using (DeflateStream ds = new DeflateStream(ms, CompressionMode.Decompress))
                    using (StreamReader sr = new StreamReader(ds, Encoding.UTF8))
                    {
                        string res = sr.ReadToEnd();
                        if (res.Contains("FlgNet") || res.Contains("xmlns"))
                        {
                            return res;
                        }
                    }
                }
                catch { }
            }
        }
        return null;
    }

    public static void Main(string[] args)
    {
        string path = @"C:\TIA Projects\PI 9\System\PEData.plf";
        byte[] bytes = File.ReadAllBytes(path);

        string[] searchTags = new string[] {
            "Read ABB outputs",
            "Write ABB inputs",
            "Read MIRAC Holding Registers",
            "Write MIRAC Holding Registers"
        };

        string[] names = new string[] {
            "Network_1_Read_ABB",
            "Network_2_Write_ABB",
            "Network_3_Read_MIRAC",
            "Network_4_Write_MIRAC"
        };

        for (int i = 0; i < searchTags.Length; i++)
        {
            string tag = searchTags[i];
            string name = names[i];
            byte[] tagBytes = Encoding.UTF8.GetBytes(tag);

            // Achar offset da tag
            int tagPos = -1;
            for (int k = 0; k <= bytes.Length - tagBytes.Length; k++)
            {
                bool match = true;
                for (int m = 0; m < tagBytes.Length; m++)
                {
                    if (bytes[k + m] != tagBytes[m]) { match = false; break; }
                }
                if (match) { tagPos = k; break; }
            }

            Console.WriteLine("Tag: " + tag + " encontrada no offset: " + tagPos);
            if (tagPos >= 0)
            {
                string xml = TryDecompress(bytes, tagPos, 400);
                if (xml != null)
                {
                    Console.WriteLine("SUCESSO descompactando " + name + "! Tamanho: " + xml.Length);
                    string outFile = @"C:\TIA Projects\PI 9 Vinicius\" + name + ".xml";
                    File.WriteAllText(outFile, xml, Encoding.UTF8);
                    Console.WriteLine("Salvo: " + outFile);
                }
                else
                {
                    Console.WriteLine("Falha ao descompactar " + name);
                }
            }
        }
    }
}
