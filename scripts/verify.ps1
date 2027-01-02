param(
    [string]$TargetDir = "",
    [string]$BaselineFile = ""
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot

if (-not $TargetDir) { $TargetDir = Join-Path $RepoRoot "examples" }
if (-not $BaselineFile) { $BaselineFile = Join-Path $RepoRoot "baseline.json" }

$PythonBin = Get-Command python -ErrorAction SilentlyContinue
if (-not $PythonBin) {
    $PythonBin = Get-Command python3 -ErrorAction SilentlyContinue
}
if (-not $PythonBin) {
    Write-Error "Python 3 is not installed or not in PATH."
    exit 1
}

& $PythonBin.Source (Join-Path $RepoRoot "src/main.py") init --dir $TargetDir --baseline $BaselineFile
& $PythonBin.Source (Join-Path $RepoRoot "src/main.py") verify --dir $TargetDir --baseline $BaselineFile --json
