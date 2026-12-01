Get-ChildItem 'C:\TIA Projects\PI 9' -Recurse -File | 
    Select-Object FullName, Length | 
    Sort-Object Length -Descending | 
    Select-Object -First 30 | 
    Format-Table -AutoSize
