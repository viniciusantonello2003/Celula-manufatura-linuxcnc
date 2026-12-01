param(
    [Parameter(Mandatory=$true)]
    [string]$Command
)

$bytes = [System.Text.Encoding]::Unicode.GetBytes($Command)
$b64 = [Convert]::ToBase64String($bytes)
& ssh -o BatchMode=yes ChefeLab@172.16.144.187 powershell -NoProfile -ExecutionPolicy Bypass -EncodedCommand $b64
