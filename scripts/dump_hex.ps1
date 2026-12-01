$path = 'C:\TIA Projects\PI 9\System\PEData.plf'
$bytes = [System.IO.File]::ReadAllBytes($path)

function Dump-Region($start, $len) {
    Write-Host "--- Dump de $start a $($start+$len) ---"
    $sub = $bytes[$start..($start+$len)]
    $chars = @()
    foreach ($b in $sub) {
        if ($b -ge 32 -and $b -le 126) {
            $chars += [char]$b
        } else {
            $chars += '.'
        }
    }
    # Agrupa em linhas de 64 caracteres
    for ($i = 0; $i -lt $chars.Count; $i += 64) {
        $slice = $chars[$i..([Math]::Min($chars.Count - 1, $i + 63))] -join ''
        Write-Host "$($start + $i): $slice"
    }
}

Dump-Region 381400 800
Dump-Region 382500 800
Dump-Region 383500 800
Dump-Region 384500 800
