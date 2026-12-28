param([switch]$Rebuild, [int]$Port = 8765)
$ErrorActionPreference = 'Stop'
$python = "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if (-not (Test-Path $python)) { $python = 'python' }
$site = Join-Path $PSScriptRoot '..\.tools\manual-poc\site'
if ($Rebuild -or -not (Test-Path "$site\full-build.txt")) {
    & $python "$PSScriptRoot\build.py"
    if ($LASTEXITCODE -ne 0) { throw 'Quarto build failed. See the first error above.' }
}
Write-Host "http://127.0.0.1:$Port/manual/   http://127.0.0.1:$Port/fr/manuel/"
& $python -m http.server $Port --bind 127.0.0.1 --directory $site
