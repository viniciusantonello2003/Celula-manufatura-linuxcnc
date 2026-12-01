$xml = Get-Content 'C:\TIA Projects\PI 9 Vinicius\Network_Write_MIRAC.xml' -Raw
Write-Host "Tamanho: $($xml.Length)"
Write-Host ($xml.Substring(0, [Math]::Min(1500, $xml.Length)))
