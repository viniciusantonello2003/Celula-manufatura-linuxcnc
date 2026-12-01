$path = 'C:\TIA Projects\PI 9\System\PEData.plf'
$bytes = [System.IO.File]::ReadAllBytes($path)
$text = [System.Text.Encoding]::UTF8.GetString($bytes)

$clients = @('MB_CLIENT_DB', 'MB_CLIENT_DB_1', 'MB_CLIENT_DB_2', 'MB_CLIENT_DB_3', 'Main')

foreach ($c in $clients) {
    Write-Host "================== BUSCA POR: $c =================="
    $pos = 0
    $count = 0
    while (($pos = $text.IndexOf($c, $pos)) -ge 0) {
        $start = [Math]::Max(0, $pos - 150)
        $len = [Math]::Min(600, $text.Length - $start)
        $sub = $text.Substring($start, $len) -replace '[\x00-\x1F\x7F-\x9F]', ' '
        Write-Host "--- Encontrado em $pos ---"
        Write-Host $sub
        $pos += $c.Length
        $count++
        if ($count -ge 3) { break }
    }
}
