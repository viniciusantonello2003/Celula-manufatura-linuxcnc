$path = 'C:\TIA Projects\PI 9\XRef\XRef.db'
if (Test-Path $path) {
    $bytes = [System.IO.File]::ReadAllBytes($path)
    $magic = [System.Text.Encoding]::ASCII.GetString($bytes[0..15])
    Write-Host "XRef.db Magic: $magic"
    $str = [System.Text.Encoding]::UTF8.GetString($bytes)
    $matches = [regex]::Matches($str, '[A-Za-z0-9_#%]+(?:\.[A-Za-z0-9_#%]+)*|172\.16\.[0-9\.]+')
    $items = @()
    foreach ($m in $matches) {
        if ($m.Value.Length -gt 2) { $items += $m.Value }
    }
    $items | Select-Object -Unique | ForEach-Object { Write-Host $_ }
}
