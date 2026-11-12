# Script de Sincronizacao Inteligente entre Local e Google Drive (Antigravity)
param (
    [string]$Mode = "sync" # "sync", "push" (Local -> Drive), "pull" (Drive -> Local)
)

# Diretorio Local do Projeto (Dinamico)
$localDir = if ($PSScriptRoot) { $PSScriptRoot } else { "C:\Users\Vinicius\Desktop\10° Semestre\Celula-manufatura-linuxcnc-main" }

function Get-AntigravityDrivePath {
    $driveLetters = (Get-PSDrive -PSProvider FileSystem).Root
    foreach ($root in $driveLetters) {
        $candidates = @((Join-Path $root "Meu Drive"), (Join-Path $root "My Drive"), $root)
        foreach ($base in $candidates) {
            if (Test-Path -LiteralPath $base) {
                # Busca direta nos caminhos conhecidos
                $directPaths = @(
                    (Join-Path $base "Mecatrônica 1.0\10°Semestre\PI 4\PI da automação da manufatura\Antigravity"),
                    (Join-Path $base "RPG\Mecatrônica 1.0\10°Semestre\PI 4\PI da automação da manufatura\Antigravity")
                )
                foreach ($dp in $directPaths) {
                    if (Test-Path -LiteralPath $dp) { return $dp }
                }

                # Busca dinamica por padroes se houver variacao de acentuacao ou letras
                $mecList = @(Get-ChildItem -LiteralPath $base -Directory -Filter "*Mecatr*" -ErrorAction SilentlyContinue)
                $rpg = Join-Path $base "RPG"
                if (Test-Path -LiteralPath $rpg) {
                    $mecList += @(Get-ChildItem -LiteralPath $rpg -Directory -Filter "*Mecatr*" -ErrorAction SilentlyContinue)
                }

                foreach ($mec in $mecList) {
                    $sem = (Get-ChildItem -LiteralPath $mec.FullName -Directory -Filter "*10*Semestre*" -ErrorAction SilentlyContinue | Select-Object -First 1).FullName
                    if ($sem) {
                        $pi = (Get-ChildItem -LiteralPath $sem -Directory -Filter "*PI 4*" -ErrorAction SilentlyContinue | Select-Object -First 1).FullName
                        if ($pi) {
                            $aut = (Get-ChildItem -LiteralPath $pi -Directory -Filter "*automa*" -ErrorAction SilentlyContinue | Select-Object -First 1).FullName
                            if ($aut) {
                                $target = Join-Path $aut "Antigravity"
                                if (Test-Path -LiteralPath $target) { return $target }
                            }
                        }
                    }
                }
            }
        }
    }
    return $null
}

$driveDir = Get-AntigravityDrivePath

if (-not $driveDir -or -not (Test-Path -LiteralPath $driveDir)) {
    Write-Warning "[Google Drive] Pasta 'Antigravity' nao encontrada nos drives do sistema."
    Write-Warning "[Google Drive] Certifique-se de que o Google Drive para Desktop esta instalado e conectado."
    exit 1
}

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "     SINCRONIZACAO INTELIGENTE COM O GOOGLE DRIVE        " -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  Local: $localDir" -ForegroundColor Gray
Write-Host "  Drive: $driveDir" -ForegroundColor Gray
Write-Host "  Modo : $Mode" -ForegroundColor Gray
Write-Host "----------------------------------------------------------" -ForegroundColor Gray

# Exclusoes criticas:
# NUNCA sincronizar a pasta .git (para nao corromper o banco do git na nuvem)
# NUNCA sincronizar ambientes virtuais pesados (venv)
# Excluir ponteiros de arquivos proprietarios do Google Docs (.gdoc, .gsheet, etc.) que nao sao baixaveis via robocopy
$excludeDirs = @(".git", ".venv", "venv*", "*venv*", "__pycache__", ".pytest_cache")
$excludeFiles = @("desktop.ini", "Thumbs.db", "*.tmp", "*.crswap", "*.gdoc", "*.gsheet", "*.gslides", "*.gform")

$robocopyBaseArgs = @(
    "/E",           # Copia subdiretorios, inclusive vazios
    "/XO",          # Exclui arquivos mais antigos
    "/R:2",         # Maximo 2 tentativas
    "/W:1",         # Espera 1s entre tentativas
    "/NDL",         # Oculta listagem de diretorios
    "/NP"           # Oculta percentual individual
)

$xdArgs = @("/XD") + $excludeDirs
$xfArgs = @("/XF") + $excludeFiles

function Execute-Robocopy($src, $dst, $label) {
    Write-Host "`n[$label] Sincronizando..." -ForegroundColor Yellow
    $allArgs = @($src, $dst) + $robocopyBaseArgs + $xdArgs + $xfArgs
    & robocopy @allArgs
    $rc = $LASTEXITCODE
    if ($rc -le 3) {
        Write-Host "[$label] Concluido com sucesso (Codigo Robocopy: $rc)." -ForegroundColor Green
    } elseif ($rc -lt 8) {
        Write-Host "[$label] Concluido com avisos (Codigo Robocopy: $rc)." -ForegroundColor Yellow
    } else {
        Write-Host "[$label] Falha na sincronizacao (Codigo Robocopy: $rc)." -ForegroundColor Red
    }
    return $rc
}

if ($Mode -eq "pull" -or $Mode -eq "sync") {
    # 1. Puxa do Drive arquivos novos ou mais recentes para o Local
    Execute-Robocopy $driveDir $localDir "DRIVE -> LOCAL"
}

if ($Mode -eq "push" -or $Mode -eq "sync") {
    # 2. Envia do Local arquivos novos ou mais recentes para o Drive
    Execute-Robocopy $localDir $driveDir "LOCAL -> DRIVE"
}

Write-Host "`n==========================================================" -ForegroundColor Cyan
Write-Host " [SUCESSO] Sincronizacao com o Google Drive concluida!   " -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
