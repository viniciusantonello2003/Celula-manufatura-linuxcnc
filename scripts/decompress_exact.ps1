$path = 'C:\TIA Projects\PI 9\System\PEData.plf'
$bytes = [System.IO.File]::ReadAllBytes($path)

function Find-Bytes($patternBytes, $startOffset = 0) {
    for ($i = $startOffset; $i -le ($bytes.Length - $patternBytes.Length); $i++) {
        $match = $true
        for ($j = 0; $j -lt $patternBytes.Length; $j++) {
            if ($bytes[$i + $j] -ne $patternBytes[$j]) {
                $match = $false
                break
            }
        }
        if ($match) { return $i }
    }
    return -1
}

function Decompress-Zlib($offset) {
    # Procura cabeçalho zlib 0x78 0x9C, 0xDA, 0x01 nos próximos 400 bytes
    for ($k = $offset; $k -lt ($offset + 400); $k++) {
        if ($bytes[$k] -eq 0x78 -and ($bytes[$k+1] -eq 0x9C -or $bytes[$k+1] -eq 0xDA -or $bytes[$k+1] -eq 0x01)) {
            try {
                $ms = New-Object System.IO.MemoryStream($bytes, $k + 2, $bytes.Length - ($k + 2))
                $ds = New-Object System.IO.Compression.DeflateStream($ms, [System.IO.Compression.CompressionMode]::Decompress)
                $sr = New-Object System.IO.StreamReader($ds, [System.Text.Encoding]::UTF8)
                $out = $sr.ReadToEnd()
                if ($out -and $out.Length -gt 20) {
                    return @{ Text = $out; Offset = $k }
                }
            } catch {}
        }
    }
    return $null
}

$patterns = @('Read ABB', 'Write ABB', 'Read MIRAC', 'Write MIRAC')

foreach ($p in $patterns) {
    Write-Host "Buscando $p..."
    $pBytes = [System.Text.Encoding]::ASCII.GetBytes($p)
    $idx = Find-Bytes $pBytes 0
    if ($idx -ge 0) {
        Write-Host "Encontrado em byte offset: $idx"
        $res = Decompress-Zlib $idx
        if ($res) {
            Write-Host "Descompactado com sucesso! Tamanho: $($res.Text.Length)"
            $safe = $p -replace ' ', '_'
            [System.IO.File]::WriteAllText("C:\TIA Projects\PI 9 Vinicius\$safe.xml", $res.Text, [System.Text.Encoding]::UTF8)
            Write-Host "Salvo em C:\TIA Projects\PI 9 Vinicius\$safe.xml"
            # Extrair valores de constantes e nomes
            $matches = [regex]::Matches($res.Text, '(?<=<ConstantValue>)[^<]+|(?<=<Component Name=")[^"]+')
            foreach ($m in $matches) { Write-Host "   -> $($m.Value)" }
        } else {
            Write-Host "Nao encontrou bloco compactado valido apos offset $idx"
        }
    } else {
        Write-Host "Padrao nao encontrado: $p"
    }
}
