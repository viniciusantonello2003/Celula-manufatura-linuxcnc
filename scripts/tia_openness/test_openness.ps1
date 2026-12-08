# -*- coding: utf-8 -*-
[System.Reflection.Assembly]::LoadFrom("C:\Program Files\Siemens\Automation\Portal V15\PublicAPI\V15\Siemens.Engineering.dll") | Out-Null

Write-Host "--- TIA PORTAL OPENNESS PROCESS CHECK ---"
$processes = [Siemens.Engineering.TiaPortal]::GetProcesses()
Write-Host "Processos TIA Portal encontrados: $($processes.Count)"

foreach ($proc in $processes) {
    Write-Host "Process ID: $($proc.Id)"
    Write-Host "Project Path: $($proc.ProjectPath)"
    
    try {
        $tia = $proc.Attach()
        Write-Host "Conectado ao TIA Portal com sucesso!"
        $proj = $tia.Projects[0]
        Write-Host "Nome do Projeto Aberto: $($proj.Name)"
        Write-Host "Caminho do Projeto: $($proj.Path.FullName)"
        
        # Listar dispositivos no projeto
        foreach ($dev in $proj.Devices) {
            Write-Host "  Dispositivo: $($dev.Name) ($($dev.TypeIdentifier))"
            foreach ($item in $dev.DeviceItems) {
                # Procurar CPU / Software
                $softwareContainer = [Siemens.Engineering.Substance.DeviceItemExtensions]::GetService[Siemens.Engineering.HW.Features.SoftwareContainer]($item)
                if ($softwareContainer -ne $null) {
                    $software = $softwareContainer.Software
                    Write-Host "    Software: $($software.Name)"
                    Write-Host "    Blocos de Programa:"
                    foreach ($blk in $software.BlockGroup.Blocks) {
                        Write-Host "      • Bloco: $($blk.Name) (Tipo: $($blk.GetType().Name))"
                    }
                }
            }
        }
    } catch {
        Write-Host "Erro ao conectar/inspecionar processo: $_"
    }
}
