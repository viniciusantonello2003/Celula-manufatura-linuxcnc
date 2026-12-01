using System;
using System.IO;
using System.Reflection;
using System.Collections.Generic;
using Siemens.Engineering;
using Siemens.Engineering.HW;
using Siemens.Engineering.HW.Features;
using Siemens.Engineering.SW;
using Siemens.Engineering.SW.Blocks;
using Siemens.Engineering.SW.Tags;

public class TiaOpennessHelper
{
    public static void ExportBlockGroup(PlcBlockGroup group, string targetDir)
    {
        foreach (PlcBlock blk in group.Blocks)
        {
            Console.WriteLine("    [Bloco]: " + blk.Name + " (" + blk.GetType().Name + ")");
            string safeName = string.Join("_", blk.Name.Split(Path.GetInvalidFileNameChars()));
            string outXml = Path.Combine(targetDir, safeName + ".xml");
            try
            {
                blk.Export(new FileInfo(outXml), ExportOptions.WithDefaults);
                Console.WriteLine("      -> Exportado: " + safeName + ".xml");
            }
            catch (Exception ex)
            {
                Console.WriteLine("      -> Erro ao exportar bloco " + blk.Name + ": " + ex.Message);
            }
        }
        foreach (PlcBlockGroup sub in group.Groups)
        {
            Console.WriteLine("  [Grupo]: " + sub.Name);
            ExportBlockGroup(sub, targetDir);
        }
    }

    public static void ExportTagTableGroup(PlcTagTableGroup group, string targetDir)
    {
        foreach (PlcTagTable tbl in group.TagTables)
        {
            Console.WriteLine("    [TagTable]: " + tbl.Name);
            string safeName = string.Join("_", tbl.Name.Split(Path.GetInvalidFileNameChars()));
            string outXml = Path.Combine(targetDir, "Tags_" + safeName + ".xml");
            try
            {
                tbl.Export(new FileInfo(outXml), ExportOptions.WithDefaults);
                Console.WriteLine("      -> Exportado: " + outXml);
            }
            catch (Exception ex)
            {
                Console.WriteLine("      -> Erro ao exportar tag table " + tbl.Name + ": " + ex.Message);
            }
        }
        foreach (PlcTagTableGroup sub in group.Groups)
        {
            ExportTagTableGroup(sub, targetDir);
        }
    }

    public static void InspectPlc(PlcSoftware plcSw, string targetDir)
    {
        Console.WriteLine("  PLC Software: " + plcSw.Name);
        ExportBlockGroup(plcSw.BlockGroup, targetDir);
        ExportTagTableGroup(plcSw.TagTableGroup, targetDir);
    }

    public static void RunInspector()
    {
        string targetDir = @"C:\TIA Projects\PI 9 Vinicius\ExportProfessor";
        if (!Directory.Exists(targetDir))
        {
            Directory.CreateDirectory(targetDir);
        }

        Console.WriteLine("Procurando processos TIA Portal em execucao...");
        IList<TiaPortalProcess> processes = TiaPortal.GetProcesses();
        Console.WriteLine("Processos encontrados: " + processes.Count);

        if (processes.Count > 0)
        {
            foreach (TiaPortalProcess proc in processes)
            {
                Console.WriteLine("Processo ID: " + proc.Id + " | Caminho Projeto: " + proc.ProjectPath);
                try
                {
                    TiaPortal tia = proc.Attach();
                    Console.WriteLine("Conexao Openness estabelecida com processo " + proc.Id);
                    foreach (Project proj in tia.Projects)
                    {
                        Console.WriteLine("Projeto aberto: " + proj.Name + " (" + proj.Path.FullName + ")");
                        foreach (Device dev in proj.Devices)
                        {
                            Console.WriteLine("Dispositivo: " + dev.Name);
                            foreach (DeviceItem item in dev.DeviceItems)
                            {
                                SoftwareContainer swc = item.GetService<SoftwareContainer>();
                                if (swc != null)
                                {
                                    PlcSoftware plcSw = swc.Software as PlcSoftware;
                                    if (plcSw != null)
                                    {
                                        InspectPlc(plcSw, targetDir);
                                    }
                                }
                            }
                        }
                    }
                }
                catch (Exception ex)
                {
                    Console.WriteLine("Erro ao anexar ao processo " + proc.Id + ": " + ex.Message);
                }
            }
        }
        else
        {
            Console.WriteLine("Nenhum processo em execucao detectado. Tentando abrir headless...");
            string projPath = @"C:\TIA Projects\PI 9 Vinicius\PI 9 Vinicius.ap15";
            using (TiaPortal tia = new TiaPortal(TiaPortalMode.WithoutUserInterface))
            {
                Console.WriteLine("TIA Portal iniciado. Abrindo projeto: " + projPath);
                Project proj = tia.Projects.Open(new FileInfo(projPath));
                Console.WriteLine("Projeto aberto: " + proj.Name);
                foreach (Device dev in proj.Devices)
                {
                    Console.WriteLine("Dispositivo: " + dev.Name);
                    foreach (DeviceItem item in dev.DeviceItems)
                    {
                        SoftwareContainer swc = item.GetService<SoftwareContainer>();
                        if (swc != null)
                        {
                            PlcSoftware plcSw = swc.Software as PlcSoftware;
                            if (plcSw != null)
                            {
                                InspectPlc(plcSw, targetDir);
                            }
                        }
                    }
                }
                proj.Close();
            }
        }
        Console.WriteLine("Concluido!");
    }

    public static Assembly ResolveSiemensAssembly(object sender, ResolveEventArgs args)
    {
        string assemblyName = new AssemblyName(args.Name).Name + ".dll";
        string opennessDir = @"C:\Program Files\Siemens\Automation\Portal V15\PublicAPI\V15";
        string assemblyPath = Path.Combine(opennessDir, assemblyName);
        if (File.Exists(assemblyPath))
        {
            return Assembly.LoadFrom(assemblyPath);
        }
        return null;
    }

    public static void Main(string[] args)
    {
        AppDomain.CurrentDomain.AssemblyResolve += new ResolveEventHandler(ResolveSiemensAssembly);
        try
        {
            RunInspector();
        }
        catch (Exception ex)
        {
            Console.WriteLine("Erro geral na execucao: " + ex.ToString());
        }
    }
}
