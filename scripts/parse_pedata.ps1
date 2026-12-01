$bytes = [System.IO.File]::ReadAllBytes('C:\TIA Projects\PI 9\System\PEData.plf')
$str = [System.Text.Encoding]::ASCII.GetString($bytes)

Write-Host "=== Símbolos Modbus e Redes no PEData.plf do Professor ==="
$matches = [regex]::Matches($str, 'MB_[A-Za-z0-9_]+|Modbus[A-Za-z0-9_]*|Robo[A-Za-z0-9_]*|LinuxCNC[A-Za-z0-9_]*|TCON_[A-Za-z0-9_]+|172\.16\.[0-9\.]+')
$results = @()
foreach ($m in $matches) {
    $results += $m.Value
}
$results | Select-Object -Unique | ForEach-Object { Write-Host $_ }

Write-Host "`n=== Variáveis do Bloco MB_DB ==="
$dbMatches = [regex]::Matches($str, '(?<=MB_DB\.)[A-Za-z0-9_]+')
foreach ($m in $dbMatches) {
    Write-Host $m.Value
}
