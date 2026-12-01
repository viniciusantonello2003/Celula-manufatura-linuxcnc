$csc = "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
$dll = "C:\Program Files\Siemens\Automation\Portal V15\PublicAPI\V15\Siemens.Engineering.dll"
$src = "C:\Users\ChefeLab\openness_inspector.cs"
$out = "C:\Users\ChefeLab\TiaInspector.exe"

& $csc /target:exe /out:$out "/reference:$dll" $src
Write-Host "CSC ExitCode: $LASTEXITCODE"
if (Test-Path $out) {
    Write-Host "Compilado com sucesso: $out"
} else {
    Write-Host "Falha na compilacao"
}
