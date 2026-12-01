$path = 'C:\TIA Projects\PI 9\System\PEData.plf'
$bytes = [System.IO.File]::ReadAllBytes($path)

function Decompress-ZlibChunk($startIndex) {
    # Pula os 2 bytes do cabeçalho zlib (0x78 0x9C / 0x78 0xDA / 0x78 0x01)
    $ms = New-Object System.IO.MemoryStream($bytes, $startIndex + 2, $bytes.Length - ($startIndex + 2))
    $ds = New-Object System.IO.Compression.DeflateStream($ms, [System.IO.Compression.CompressionMode]::Decompress)
    $sr = New-Object System.IO.StreamReader($ds, [System.Text.Encoding]::UTF8)
    try {
        $decomp = $sr.ReadToEnd()
        return $decomp
    } catch {
        return $null
    }
}

$patterns = @(
    'Read ABB outputs',
    'Write ABB inputs',
    'Read MIRAC Holding Registers',
    'Write MIRAC Holding Registers'
)

foreach ($pat in $patterns) {
    Write-Host "================== DESCOMPACTANDO REDE: $pat =================="
    $text = [System.Text.Encoding]::UTF8.GetString($bytes)
    $pos = $text.IndexOf($pat)
    if ($pos -ge 0) {
        # Procura os bytes 0x78 0x9C nos próximos 300 bytes
        for ($i = $pos; $i -lt ($pos + 500); $i++) {
            if ($bytes[$i] -eq 0x78 -and ($bytes[$i+1] -eq 0x9C -or $bytes[$i+1] -eq 0xDA -or $bytes[$i+1] -eq 0x01)) {
                $xml = Decompress-ZlibChunk $i
                if ($xml -ne $null -and $xml.Length -gt 10) {
                    Write-Host "--- XML DESCOMPACTADO COM SUCESSO (Tamanho: $($xml.Length)) ---"
                    # Salva em arquivo
                    $safe = $pat -replace '[^A-Za-z0-9]', '_'
                    $outPath = "C:\TIA Projects\PI 9 Vinicius\Network_$safe.xml"
                    [System.IO.File]::WriteAllText($outPath, $xml, [System.Text.Encoding]::UTF8)
                    Write-Host "Salvo em: $outPath"
                    # Mostra as primeiras 25 linhas
                    $lines = $xml -split "`r`n|`n"
                    $lines | Select-Object -First 30 | ForEach-Object { Write-Host $_ }
                    break
                }
            }
        }
    }
}
