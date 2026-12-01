$path = 'C:\TIA Projects\PI 9\System\PEData.plf'
$bytes = [System.IO.File]::ReadAllBytes($path)

# Extrai strings UTF-8 e Unicode
$textUtf8 = [System.Text.Encoding]::UTF8.GetString($bytes)
$textUnicode = [System.Text.Encoding]::Unicode.GetString($bytes)

Write-Host "=== PESQUISANDO STRINGS RELEVANTES EM PEDATA.PLF ==="

$patterns = @(
    'MB_CLIENT',
    'MB_DB',
    'Main',
    'FC1',
    'FC5',
    'FC15',
    '172\.16\.',
    'Robo',
    'Linux',
    'Denford',
    'CNC',
    'Torneamento',
    'Alimentador',
    'Buffer'
)

foreach ($pat in $patterns) {
    $m1 = [regex]::Matches($textUtf8, ".{0,40}$pat.{0,60}")
    $m2 = [regex]::Matches($textUnicode, ".{0,40}$pat.{0,60}")
    Write-Host "--- Padrao: $pat ---"
    $all = @()
    foreach ($m in $m1) { $all += $m.Value }
    foreach ($m in $m2) { $all += $m.Value }
    $all | Select-Object -Unique | Select-Object -First 5 | ForEach-Object { 
        # remove caracteres de controle
        $clean = $_ -replace '[\x00-\x1F\x7F-\x9F]', ' '
        Write-Host "  $clean"
    }
}
