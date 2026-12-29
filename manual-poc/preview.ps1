param([switch]$Rebuild, [switch]$SplitPreview, [int]$Port = 8765)
$ErrorActionPreference = 'Stop'
$python = "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if (-not (Test-Path $python)) { $python = 'python' }
$site = Join-Path $PSScriptRoot '..\.tools\manual-poc\site'
$buildOptions = @()
if ($SplitPreview) {
    if (-not $PSBoundParameters.ContainsKey('Port')) { $Port = 8769 }
    $site = Join-Path $PSScriptRoot '..\.tools\manual-poc\split\site'
    $buildOptions += '--split-preview'
}
if ($Rebuild -or -not (Test-Path "$site\full-build.txt")) {
    & $python "$PSScriptRoot\build.py" @buildOptions
    if ($LASTEXITCODE -ne 0) { throw 'Quarto build failed. See the first error above.' }
}
Write-Host "http://127.0.0.1:$Port/manual/   http://127.0.0.1:$Port/fr/manuel/"
if ($SplitPreview) {
    Write-Host "http://127.0.0.1:$Port/primer/   http://127.0.0.1:$Port/fr/precis/"
}
& $python "$PSScriptRoot\serve.py" $site $Port
