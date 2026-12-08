$source = @"
using System;
using System.IO;
using System.Linq;
using Siemens.Engineering;
using Siemens.Engineering.HW;
using Siemens.Engineering.HW.Features;
using Siemens.Engineering.SW;
using Siemens.Engineering.SW.Blocks;
using Siemens.Engineering.SW.ExternalSources;

public class TiaOpennessHelper
{
    public static void Run()
    {
        Console.WriteLine("Procurando processos do TIA Portal...");
        var processes = TiaPortal.GetProcesses();
        Console.WriteLine("Total de processos: " + processes.Count);

        foreach (var proc in processes)
        {
            Console.WriteLine("ID: " + proc.Id + " | Path: " + proc.ProjectPath);
            try
            {
                var tia = proc.Attach();
                Console.WriteLine("Conectado ao TIA Portal com sucesso!");
                var proj = tia.Projects.FirstOrDefault();
                if (proj != null)
                {
                    Console.WriteLine("Projeto: " + proj.Name);
                    foreach (var dev in proj.Devices)
                    {
                        Console.WriteLine("Dispositivo: " + dev.Name);
                        foreach (var item in dev.DeviceItems)
                        {
                            var swc = item.GetService<SoftwareContainer>();
                            if (swc != null && swc.Software is PlcSoftware plcSw)
                            {
                                Console.WriteLine("  PLC Software: " + plcSw.Name);
                                Console.WriteLine("  Blocos encontrados:");
                                foreach (var blk in plcSw.BlockGroup.Blocks)
                                {
                                    Console.WriteLine("    - " + blk.Name + " (" + blk.GetType().Name + ")");
                                    // Exportar para XML para podermos ler o codigo
                                    string outXml = @"C:\TIA Projects\PI 9 Vinicius\" + blk.Name + ".xml";
                                    try {
                                        blk.Export(new FileInfo(outXml), ExportOptions.WithDefaults);
                                        Console.WriteLine("      [Exportado XML]: " + outXml);
                                    } catch (Exception ex) {
                                        Console.WriteLine("      [Falha ao exportar XML]: " + ex.Message);
                                    }
                                }
                            }
                        }
                    }
                }
            }
            catch (Exception ex)
            {
                Console.WriteLine("Erro ao conectar ao processo: " + ex.Message);
            }
        }
    }
}
"@

Add-Type -TypeDefinition $source -ReferencedAssemblies "C:\Program Files\Siemens\Automation\Portal V15\PublicAPI\V15\Siemens.Engineering.dll"
[TiaOpennessHelper]::Run()
