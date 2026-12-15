$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
$Prefix = if ($env:CRYOPGSQL_VENV) { $env:CRYOPGSQL_VENV } else { Join-Path $env:LOCALAPPDATA 'CryoPGSQL\venv' }
python -m venv $Prefix
if ($LASTEXITCODE -ne 0) { throw 'Virtual environment creation failed' }
$Python = Join-Path $Prefix 'Scripts\python.exe'
& $Python -m pip install $Root
if ($LASTEXITCODE -ne 0) { throw 'Install failed' }
Write-Host "Run: $Prefix\Scripts\cryopgsql.exe studio"
