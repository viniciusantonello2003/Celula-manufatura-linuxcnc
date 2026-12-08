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
        try { Run(); }
        catch (Exception ex) { Console.WriteLine("ERRO GERAL: " + ex.ToString()); }
    }

    private static PlcSoftware FindPlcInDevice(Device dev)
    {
        foreach (DeviceItem item in dev.DeviceItems)
        {
            SoftwareContainer container = item.GetService<SoftwareContainer>();
            if (container != null && container.Software is PlcSoftware)
                return (PlcSoftware)container.Software;
            foreach (DeviceItem sub in item.DeviceItems)
            {
                SoftwareContainer subC = sub.GetService<SoftwareContainer>();
                if (subC != null && subC.Software is PlcSoftware)
                    return (PlcSoftware)subC.Software;
            }
        }
        return null;
    }

    public static void Run()
    {
        Console.WriteLine("=== CONECTANDO AO PROCESSO ESPECIFICO DO TIA PORTAL ===");
        IList<TiaPortalProcess> procs = TiaPortal.GetProcesses();
        Console.WriteLine("Total de processos: " + procs.Count);
        foreach (TiaPortalProcess proc in procs)
        {
            string projPath = proc.ProjectPath != null ? proc.ProjectPath.FullName : "Nenhum";
            Console.WriteLine("PID: " + proc.Id + " | Projeto: " + projPath);
            if (projPath.IndexOf("Vinicius", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                Console.WriteLine("-> Anexando ao processo PID: " + proc.Id);
                TiaPortal tia = proc.Attach();
                Console.WriteLine("-> Anexado com sucesso!");
                foreach (Project proj in tia.Projects)
                {
                    Console.WriteLine("-> Projeto: " + proj.Name);
                    foreach (Device dev in proj.Devices)
                    {
                        PlcSoftware plc = FindPlcInDevice(dev);
                        if (plc != null)
                        {
                            Console.WriteLine("-> PLC: " + plc.Name);
                            string ladXml = @"C:\TIA Projects\PI 9 Vinicius\FB_Ladder_Visual_Celula.xml";
                            if (File.Exists(ladXml))
                            {
                                Console.WriteLine("-> Importando bloco LAD: " + ladXml);
                                try
                                {
                                    IList<PlcBlock> blocks = plc.BlockGroup.Blocks.Import(new FileInfo(ladXml), ImportOptions.Override);
                                    Console.WriteLine(">>> SUCESSO! BLOCO LADDER VISUAL IMPORTADO! Total: " + blocks.Count);
                                    foreach (var b in blocks)
                                    {
                                        Console.WriteLine("   + " + b.Name + " (" + b.GetType().Name + ")");
                                    }
                                }
                                catch (Exception ex)
                                {
                                    Console.WriteLine("ERRO IMPORT: " + ex.ToString());
                                }
                            }
                        }
                    }
                }
            }
        }
        Console.WriteLine("=== FIM DA EXECUCAO ===");
    }
}
