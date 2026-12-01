$path = 'C:\TIA Projects\PI 9\System\PEData.plf'
$bytes = [System.IO.File]::ReadAllBytes($path)

$pos = 368709
for ($i = $pos; $i -lt ($pos + 1000); $i++) {
    if ($bytes[$i] -eq 0x78) {
        Write-Host "Candidato zlib em offset $i (Byte seguinte: 0x$([Convert]::ToString($bytes[$i+1], 16)))"
        try {
            $ms = New-Object System.IO.MemoryStream($bytes, $i + 2, $bytes.Length - ($i + 2))
            $ds = New-Object System.IO.Compression.DeflateStream($ms, [System.IO.Compression.CompressionMode]::Decompress)
            $sr = New-Object System.IO.StreamReader($ds, [System.Text.Encoding]::UTF8)
            $res = $sr.ReadToEnd()
            if ($res.Length -gt 20) {
                Write-Host "SUCESSO no offset $i! Tamanho: $($res.Length)"
                [System.IO.File]::WriteAllText("C:\TIA Projects\PI 9 Vinicius\Symbol_Table_$i.xml", $res, [System.Text.Encoding]::UTF8)
                $res.Substring(0, [Math]::Min(500, $res.Length)) | Write-Host
                break
            }
        } catch {}
    }
}
