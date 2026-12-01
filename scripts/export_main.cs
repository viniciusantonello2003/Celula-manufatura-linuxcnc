using System;
using System.IO;
using System.Reflection;
using System.Collections.Generic;
using Siemens.Engineering;
using Siemens.Engineering.HW;
using Siemens.Engineering.HW.Features;
using Siemens.Engineering.SW;
using Siemens.Engineering.SW.Blocks;

public class ExportMainApp
{
    public static void Main(string[] args)
    {
        AppDomain.CurrentDomain.AssemblyResolve += (s, e) => {
            string p = Path.Combine(@"C:\Program Files\Siemens\Automation\Portal V15\PublicAPI\V15", new AssemblyName(e.Name).Name + ".dll");
            return File.Exists(p) ? Assembly.LoadFrom(p) : null;
        };

        foreach (var proc in TiaPortal.GetProcesses())
        {
            var tia = proc.Attach();
            foreach (var proj in tia.Projects)
            {
                foreach (var dev in proj.Devices)
                {
                    foreach (var item in dev.DeviceItems)
                    {
                        var swc = item.GetService<SoftwareContainer>();
                        if (swc != null)
                        {
                            PlcSoftware plc = swc.Software as PlcSoftware;
                            if (plc != null)
                            {
                                var main = plc.BlockGroup.Blocks.Find("Main");
                                if (main != null)
                                {
                                    string outXml = @"C:\TIA Projects\PI 9 Vinicius\Main_Export.xml";
                                    main.Export(new FileInfo(outXml), ExportOptions.WithDefaults);
                                    Console.WriteLine("EXPORTADO COM SUCESSO: " + outXml);
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
