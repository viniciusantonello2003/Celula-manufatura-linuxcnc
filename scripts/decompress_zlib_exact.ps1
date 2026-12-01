$path = 'C:\TIA Projects\PI 9\System\PEData.plf'
$bytes = [System.IO.File]::ReadAllBytes($path)

function Decompress-ZlibRaw($start) {
    # Em .NET DeflateStream, pula os 2 bytes do cabeçalho zlib RFC 1950 (0x78 0x5E)
    $ms = New-Object System.IO.MemoryStream($bytes, $start + 2, $bytes.Length - ($start + 2))
    $ds = New-Object System.IO.Compression.DeflateStream($ms, [System.IO.Compression.CompressionMode]::Decompress)
    $sr = New-Object System.IO.StreamReader($ds, [System.Text.Encoding]::UTF8)
    try {
        return $sr.ReadToEnd()
    } catch {
        return $_.Exception.Message
    }
}

$offsets = @(381656, 382696, 383724, 384756)
$names = @('Read_ABB_outputs', 'Write_ABB_inputs', 'Read_MIRAC', 'Write_MIRAC')

for ($i = 0; $i -lt $offsets.Count; $i++) {
    $off = $offsets[$i]
    $name = $names[$i]
    Write-Host "================== DESCOMPACTANDO $name EM OFFSET $off =================="
    $xml = Decompress-ZlibRaw $off
    Write-Host "Resultado tamanho: $($xml.Length)"
    if ($xml.Length -gt 100) {
        $outFile = "C:\TIA Projects\PI 9 Vinicius\Network_$name.xml"
        [System.IO.File]::WriteAllText($outFile, $xml, [System.Text.Encoding]::UTF8)
        Write-Host "Salvo em: $outFile"
        $lines = $xml -split "`r`n|`n"
        $lines | Select-Object -First 25 | ForEach-Object { Write-Host $_ }
    } else {
        Write-Host "Falha: $xml"
    }
}
