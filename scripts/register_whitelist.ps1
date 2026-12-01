$exePath = "C:\Users\ChefeLab\TiaInspector.exe"
$keyPath = "HKLM:\SOFTWARE\Siemens\Automation\Openness\15.0\Whitelist\TiaInspector.exe\Entry"

if (-not (Test-Path $keyPath)) {
    New-Item -Path $keyPath -Force | Out-Null
}

$file = Get-Item $exePath
$hash = (Get-FileHash -Path $exePath -Algorithm SHA256).Hash

# Converte hash hex string para byte array
$bytes = [byte[]]@()
for ($i = 0; $i -lt $hash.Length; $i += 2) {
    $bytes += [Convert]::ToByte($hash.Substring($i, 2), 16)
}

Set-ItemProperty -Path $keyPath -Name "Path" -Value $exePath
Set-ItemProperty -Path $keyPath -Name "DateModified" -Value ($file.LastWriteTimeUtc.ToString("yyyy/MM/dd HH:mm:ss"))
Set-ItemProperty -Path $keyPath -Name "FileHash" -Value $bytes -Type Binary

Write-Host "TiaInspector.exe registrado com sucesso na Whitelist do Openness!"
Get-ItemProperty -Path $keyPath
