param(
    [string]$TargetDir = "",
    [string]$BaselineFile = ""
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot

if (-not $TargetDir) { $TargetDir = Join-Path $RepoRoot "examples" }
if (-not $BaselineFile) { $BaselineFile = Join-Path $RepoRoot "baseline.json" }

$PythonBin = Get-Command python -ErrorAction SilentlyContinue
if (-not $PythonBin) { $PythonBin = Get-Command python3 -ErrorAction SilentlyContinue }
if (-not $PythonBin) {
    Write-Error "Python 3 is not installed or not in PATH."
    exit 1
}

$MainScript = Join-Path $RepoRoot "src/main.py"

& $PythonBin.Source $MainScript init --dir "$TargetDir" --baseline "$BaselineFile"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

& $PythonBin.Source $MainScript verify --dir "$TargetDir" --baseline "$BaselineFile" --json
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
