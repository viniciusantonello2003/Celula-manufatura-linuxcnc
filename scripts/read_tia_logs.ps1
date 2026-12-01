Get-ChildItem 'C:\TIA Projects\PI 9 Vinicius\Logs' -Recurse -File | 
    Sort-Object LastWriteTime -Descending | 
    Select-Object -First 5 | 
    ForEach-Object {
        Write-Host "=== Log: $($_.FullName) ($($_.LastWriteTime)) ==="
        Get-Content $_.FullName | Select-Object -Last 20
    }
