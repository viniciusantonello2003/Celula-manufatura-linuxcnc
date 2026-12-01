$path = 'C:\TIA Projects\PI 9 Vinicius\System\PEData.plf'
$fs = New-Object System.IO.FileStream($path, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::ReadWrite)
$ms = New-Object System.IO.MemoryStream
$fs.CopyTo($ms)
$fs.Close()
$bytes = $ms.ToArray()
$text = [System.Text.Encoding]::UTF8.GetString($bytes)

Write-Host "Procurando MESTRE em PEData.plf..."
$pos = $text.IndexOf('MESTRE')
while ($pos -ge 0) {
    Write-Host "Encontrado em $pos"
    $start = [Math]::Max(0, $pos - 100)
    $len = [Math]::Min(300, $text.Length - $start)
    $sub = $text.Substring($start, $len) -replace '[\x00-\x1F\x7F-\x9F]', ' '
    Write-Host $sub
    $pos = $text.IndexOf('MESTRE', $pos + 6)
}
