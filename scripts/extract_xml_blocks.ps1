$path = 'C:\TIA Projects\PI 9\System\PEData.plf'
$bytes = [System.IO.File]::ReadAllBytes($path)
$text = [System.Text.Encoding]::UTF8.GetString($bytes)

# Regex para encontrar blocos XML ou tags
$pattern = '<\?xml[\s\S]*?<\/Document>|<[A-Za-z0-9_:]+[\s\S]*?<\/[A-Za-z0-9_:]+>'
$matches = [regex]::Matches($text, '(?<=<)[A-Za-z0-9_:]+(?=[\s>])')

Write-Host "Tags XML encontradas em PEData.plf:"
$tags = @()
foreach ($m in $matches) {
    if ($m.Value -notmatch '^[0-9]' -and $m.Value.Length -gt 2) {
        $tags += $m.Value
    }
}
$tags | Select-Object -Unique | Select-Object -First 40 | ForEach-Object { Write-Host $_ }

# Extrair trechos em torno de "MB_DB"
Write-Host "`nTrecho detalhado do MB_DB:"
$dbPos = $text.IndexOf('MB_DB')
while ($dbPos -ge 0) {
    $start = [Math]::Max(0, $dbPos - 200)
    $len = [Math]::Min(1000, $text.Length - $start)
    $sub = $text.Substring($start, $len) -replace '[\x00-\x1F\x7F-\x9F]', ' '
    Write-Host "--- OCORRENCIA MB_DB em $dbPos ---"
    Write-Host $sub
    $dbPos = $text.IndexOf('MB_DB', $dbPos + 1)
    if ($dbPos -gt 0 -and $dbPos -gt ($start + 2000)) { break }
}
