import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

ps_script = '''
$items = Get-ChildItem -Path 'C:\\Users\\Aluno' -Recurse -Depth 4 -ErrorAction SilentlyContinue | Where-Object { $_.Name -match 'inspec|visao|opencv|camera|modbus|sln|py|csproj' }
foreach ($i in $items) {
    Write-Output "$($i.FullName)"
}
'''

stdin, stdout, stderr = client.exec_command(f'powershell -NoProfile -ExecutionPolicy Bypass -Command "{ps_script.strip().replace(chr(10), "; ")}"')
out = stdout.read().decode('cp1252', errors='replace')
err = stderr.read().decode('cp1252', errors='replace')
client.close()

print("RESULTS:")
print(out)
if err.strip():
    print("ERRORS:", err)
