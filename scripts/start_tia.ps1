$tiaExe = "C:\Program Files\Siemens\Automation\Portal V15\Bin\Siemens.Automation.Portal.exe"
$proj = "C:\TIA Projects\PI 9 Vinicius\PI 9 Vinicius.ap15"
$action = "`"$tiaExe`" `"$proj`""

& schtasks /create /tn TiaStart /tr $action /sc once /st 00:00 /it /f
Write-Host "Iniciando TiaStart..."
& schtasks /run /tn TiaStart
