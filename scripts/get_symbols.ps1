$path = 'C:\TIA Projects\PI 9\System\PEData.plf'
$bytes = [System.IO.File]::ReadAllBytes($path)
$text = [System.Text.Encoding]::UTF8.GetString($bytes)

# Vamos procurar pelas strings próximas aos blocos descompactados
# Ex: 380000 a 386000
$start = 380000
$len = 8000
$sub = $text.Substring($start, $len)
$tokens = [regex]::Matches($sub, '[A-Za-z0-9_#%]+(?:\.[A-Za-z0-9_#%]+)*|\d+\.\d+\.\d+\.\d+|\b\d+\b')
$results = @()
foreach ($t in $tokens) {
    if ($t.Value.Length -gt 1) {
        $results += $t.Value
    }
}
$results | Select-Object -Unique | ForEach-Object { Write-Host $_ }
