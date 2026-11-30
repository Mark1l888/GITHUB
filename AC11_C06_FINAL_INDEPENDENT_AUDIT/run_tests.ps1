# run_tests.ps1 — Run the AC-11 C06 deterministic test suite.
#
# Package-relative: works from any clean extracted directory. No absolute
# D:\ft_userdata paths. No Monte Carlo, no Validation A/B, no new seeds.
$ErrorActionPreference = "Stop"
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
Push-Location $scriptDir
try {
    py test_sandwich_correction.py
    $exit = $LASTEXITCODE
} finally {
    Pop-Location
}
if ($exit -ne 0) {
    Write-Host "TEST SUITE FAILED (exit $exit)" -ForegroundColor Red
    exit $exit
}
Write-Host "TEST SUITE PASSED" -ForegroundColor Green
