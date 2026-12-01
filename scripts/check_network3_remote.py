import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

cmd = r'''powershell -Command "
$bytes = [System.IO.File]::ReadAllBytes('C:\TIA Projects\PI 9 Vinicius\PI 9 Vinicius\System\PEData.plf')
$text = [System.Text.Encoding]::UTF8.GetString($bytes)
$pos = $text.IndexOf('MB_CLIENT_DB_2')
while ($pos -ge 0) {
    $start = [Math]::Max(0, $pos - 150)
    $len = [Math]::Min(800, $text.Length - $start)
    $sub = $text.Substring($start, $len) -replace '[\x00-\x1F\x7F-\x9F]', ' '
    Write-Host '--- ENCONTRADO EM' $pos '---'
    Write-Host $sub
    $pos = $text.IndexOf('MB_CLIENT_DB_2', $pos + 15)
    if ($count++ -ge 2) { break }
}
"'''
stdin, stdout, stderr = c.exec_command(cmd)
print("OUT:\n", stdout.read().decode('latin-1'))
c.close()
