import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

cmd = r'''powershell -Command "
$bytes = [System.IO.File]::ReadAllBytes('C:\TIA Projects\PI 9 Vinicius\PI 9 Vinicius\System\PEData.plf')
$text = [System.Text.Encoding]::UTF8.GetString($bytes)
$pos = $text.IndexOf('MB_CLIENT_DB_5')
if ($pos -ge 0) {
    $start = [Math]::Max(0, $pos - 200)
    $len = [Math]::Min(1000, $text.Length - $start)
    $sub = $text.Substring($start, $len) -replace '[\x00-\x1F\x7F-\x9F]', ' '
    Write-Host 'Found MB_CLIENT_DB_5:'
    Write-Host $sub
} else {
    Write-Host 'Not found in PEData.plf'
}
"'''
stdin, stdout, stderr = c.exec_command(cmd)
print("OUT:", stdout.read().decode('latin-1'))
c.close()
