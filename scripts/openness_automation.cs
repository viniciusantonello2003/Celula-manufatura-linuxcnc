using System;
using System.IO;
using System.Reflection;
using System.Collections.Generic;
using Siemens.Engineering;
using Siemens.Engineering.HW;
using Siemens.Engineering.HW.Features;
using Siemens.Engineering.SW;
using Siemens.Engineering.SW.Blocks;

public class TiaAutomationApp
{
    public static void Main(string[] args)
    {
        AppDomain.CurrentDomain.AssemblyResolve += (s, e) => {
            string p = Path.Combine(@"C:\Program Files\Siemens\Automation\Portal V15\PublicAPI\V15", new AssemblyName(e.Name).Name + ".dll");
            return File.Exists(p) ? Assembly.LoadFrom(p) : null;
        };
        try
        {
            Run();
        }
        catch (Exception ex)
        {
            Console.WriteLine("ERRO GERAL: " + ex.ToString());
        }
    }

    public static void Run()
    {
        Console.WriteLine("=== IMPORTANDO BLOCO LADDER VISUAL (LAD) NO TIA PORTAL ===");
        IList<TiaPortalProcess> procs = TiaPortal.GetProcesses();
        foreach (TiaPortalProcess proc in procs)
        {
            TiaPortal tia = proc.Attach();
            foreach (Project proj in tia.Projects)
            {
                foreach (Device dev in proj.Devices)
                {
                    foreach (DeviceItem item in dev.DeviceItems)
                    {
                        SoftwareContainer swc = item.GetService<SoftwareContainer>();
                        if (swc != null)
                        {
                            PlcSoftware plc = swc.Software as PlcSoftware;
                            if (plc != null)
                            {
                                string ladXml = @"C:\TIA Projects\PI 9 Vinicius\FB_Ladder_Visual_Celula.xml";
                                if (File.Exists(ladXml))
                                {
                                    Console.WriteLine("Importando Bloco LAD: " + ladXml);
                                    try
                                    {
                                        IList<PlcBlock> blocks = plc.BlockGroup.Blocks.Import(new FileInfo(ladXml), ImportOptions.Override);
                                        Console.WriteLine(">>> BLOCO LADDER VISUAL IMPORTADO COM SUCESSO! Total de blocos: " + blocks.Count);
                                        foreach (var b in blocks)
                                        {
                                            Console.WriteLine(" - " + b.Name + " (" + b.GetType().Name + ")");
                                        }
                                    }
                                    catch (Exception ex)
                                    {
                                        Console.WriteLine("ERRO AO IMPORTAR XML LAD: " + ex.ToString());
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        Console.WriteLine("=== CONCLUIDO ===");
    }
}
