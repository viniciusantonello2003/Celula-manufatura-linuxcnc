$path = 'C:\TIA Projects\PI 9\System\PEData.plf'
$bytes = [System.IO.File]::ReadAllBytes($path)
$text = [System.Text.Encoding]::UTF8.GetString($bytes)

$pos = $text.IndexOf('<IDS>6,7,8,71')
Write-Host "Tag IDS encontrada em $pos"

# Procurar byte 0x78 nos próximos 200 bytes
for ($i = $pos; $i -lt ($pos + 200); $i++) {
    if ($bytes[$i] -eq 0x78) {
        Write-Host "Zlib stream encontrado em offset $i"
        try {
            $ms = New-Object System.IO.MemoryStream($bytes, $i + 2, $bytes.Length - ($i + 2))
            $ds = New-Object System.IO.Compression.DeflateStream($ms, [System.IO.Compression.CompressionMode]::Decompress)
            $sr = New-Object System.IO.StreamReader($ds, [System.Text.Encoding]::UTF8)
            $res = $sr.ReadToEnd()
            Write-Host "SUCESSO! Tamanho descompactado: $($res.Length)"
            [System.IO.File]::WriteAllText("C:\TIA Projects\PI 9 Vinicius\Main_SymbolTable.xml", $res, [System.Text.Encoding]::UTF8)
            Write-Host "Salvo em: C:\TIA Projects\PI 9 Vinicius\Main_SymbolTable.xml"
            # Mostrar primeiras 50 linhas
            $lines = $res -split "`r`n|`n"
            $lines | Select-Object -First 50 | ForEach-Object { Write-Host $_ }
            break
        } catch {
            Write-Host "Erro: $($_.Exception.Message)"
        }
    }
}
