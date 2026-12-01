$path = 'C:\TIA Projects\PI 9\System\PEData.plf'
$bytes = [System.IO.File]::ReadAllBytes($path)
$text = [System.Text.Encoding]::UTF8.GetString($bytes)

$pos = $text.IndexOf('OB_Main')
Write-Host "OB_Main encontrado em $pos"

$sub = $text.Substring($pos, [Math]::Min(12000, $text.Length - $pos))
$lines = $sub -split "[\r\n\x00]+"
foreach ($l in $lines) {
    if ($l.Length -gt 2 -and $l -match '[A-Za-z0-9_#%]') {
        Write-Host $l
    }
}
