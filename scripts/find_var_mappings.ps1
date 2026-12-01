$path = 'C:\TIA Projects\PI 9\System\PEData.plf'
$bytes = [System.IO.File]::ReadAllBytes($path)
$text = [System.Text.Encoding]::UTF8.GetString($bytes)

$vars = @('ABB_INPUTS', 'ABB_OUTPUTS', 'HR_MIRAC', 'HR_MIRAC_WRITE')

foreach ($v in $vars) {
    Write-Host "================== BUSCA POR: $v =================="
    $pos = 0
    $count = 0
    while (($pos = $text.IndexOf($v, $pos)) -ge 0) {
        $start = [Math]::Max(0, $pos - 150)
        $len = [Math]::Min(500, $text.Length - $start)
        $sub = $text.Substring($start, $len) -replace '[\x00-\x1F\x7F-\x9F]', ' '
        Write-Host "--- Encontrado em $pos ---"
        Write-Host $sub
        $pos += $v.Length
        $count++
        if ($count -ge 3) { break }
    }
}
