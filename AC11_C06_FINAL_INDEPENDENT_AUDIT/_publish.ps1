$ErrorActionPreference = "Stop"
$src = "D:\ft_userdata\AC11_C06_REMEDIATION"
$dst = "D:\ft_userdata\GITHUB\AC11_C06_FINAL_INDEPENDENT_AUDIT"

# Clean and recreate destination
if (Test-Path $dst) { Remove-Item -Recurse -Force $dst }
New-Item -ItemType Directory -Force -Path $dst | Out-Null

$files = @(
    "AC11_C06_SANDWICH_CORRECTION_PACKAGE.zip",
    "AC11_C06_SANDWICH_MANIFEST.json",
    "AC11_C06_MATHEMATICAL_DERIVATIONS.md",
    "AC11_C06_DEVELOPMENT_DIFF.md",
    "AC11_C06_PROVENANCE_REPORT.md",
    "README.md",
    "test_output.txt",
    "run_tests.ps1",
    "compute_hashes.ps1",
    "ac11_sandwich_microtest.py",
    "c06_feasible_variants_dev_corrected.py",
    "c06_feasible_variants_frozen_original.py",
    "dgp_ac.py",
    "test_sandwich_correction.py"
)

foreach ($f in $files) {
    Copy-Item -Path (Join-Path $src $f) -Destination (Join-Path $dst $f) -Force
    Write-Host ("COPIED: " + $f)
}

# Independent verification script for ChatGPT auditors
$verify = @"
`$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Definition
$manifest = Get-Content -Path (Join-Path $root "AC11_C06_SANDWICH_MANIFEST.json") -Raw | ConvertFrom-Json
$zipPath = Join-Path $root "AC11_C06_SANDWICH_CORRECTION_PACKAGE.zip"

Write-Host "=== AC-11 C06 Final Independent Audit Verification ==="
Write-Host ("Repo dir: " + $root)
Write-Host ("Manifest: " + $manifest.manifest_id)
Write-Host ("Verdict: " + $manifest.verdict)
Write-Host ("")

# 1. Verify manifest SHA-256 vs manifest body
$manifestBytes = [System.IO.File]::ReadAllBytes((Join-Path $root "AC11_C06_SANDWICH_MANIFEST.json"))
$manifestObj = $manifest | ConvertTo-Json -Depth 10
# Recompute body hash (without package_sha256/manifest_sha256)
$body = @{}
foreach ($k in $manifest.PSObject.Properties.Name) {
    if ($k -ne "package_sha256" -and $k -ne "manifest_sha256") { $body[$k] = $manifest.$k }
}
$bodyBytes = [System.Text.Encoding]::UTF8.GetBytes(($body | ConvertTo-Json -Depth 10))
$sha = [System.Security.Cryptography.SHA256]::Create()
$bodyHash = ($sha.ComputeHash($bodyBytes) | ForEach-Object { $_.ToString("x2") }) -join "" | ForEach-Object { $_.ToUpper() }
Write-Host ("manifest_sha256 declared : " + $manifest.manifest_sha256)
Write-Host ("manifest_sha256 computed : " + $bodyHash)
if ($bodyHash -ne $manifest.manifest_sha256) { throw "MANIFEST SHA-256 MISMATCH" }
Write-Host ("manifest SHA-256: OK")

# 2. Verify each file entry
$allOk = $true
foreach ($e in $manifest.files) {
    $fp = Join-Path $root $e.path
    if (-not (Test-Path $fp)) { Write-Host ("MISSING: " + $e.path); $allOk = $false; continue }
    $data = [System.IO.File]::ReadAllBytes($fp)
    $actualSize = $data.Length
    $actualHash = ($sha.ComputeHash($data) | ForEach-Object { $_.ToString("x2") }) -join "" | ForEach-Object { $_.ToUpper() }
    $ok = ($actualHash -eq $e.sha256) -and ($actualSize -eq $e.size_bytes)
    if (-not $ok) { $allOk = $false }
    Write-Host (("  {0} {1}  size={2}  sha={3}...") -f (if ($ok) { "OK" } else { "FAIL" }), $e.path, $actualSize, $actualHash.Substring(0,12))
    if (-not $ok) { Write-Host ("    expected sha=" + $e.sha256.Substring(0,12) + " size=" + $e.size_bytes) }
}
if (-not $allOk) { throw "FILE HASH/SIZE MISMATCH" }

# 3. Verify archive SHA-256
$zipBytes = [System.IO.File]::ReadAllBytes($zipPath)
$zipHash = ($sha.ComputeHash($zipBytes) | ForEach-Object { $_.ToString("x2") }) -join "" | ForEach-Object { $_.ToUpper() }
Write-Host ("package_sha256 declared : " + $manifest.package_sha256)
Write-Host ("package_sha256 computed : " + $zipHash)
if ($zipHash -ne $manifest.package_sha256) { throw "PACKAGE SHA-256 MISMATCH" }
Write-Host ("package SHA-256: OK")

# 4. Verify archive contents match manifest
Add-Type -AssemblyName System.IO.Compression.FileSystem
$zip = [System.IO.Compression.ZipFile]::OpenRead($zipPath)
$zipNames = New-Object System.Collections.Generic.List[string]
foreach ($e in $zip.Entries) { $zipNames.Add($e.Name) }
$zip.Dispose()
$expected = New-Object System.Collections.Generic.List[string]
foreach ($e in $manifest.files) { $expected.Add($e.path) }
$expected.Add("AC11_C06_SANDWICH_MANIFEST.json")
$missing = $expected | Where-Object { $zipNames -notcontains $_ }
$extra = $zipNames | Where-Object { $expected -notcontains $_ }
if ($missing.Count -gt 0) { Write-Host ("MISSING IN ZIP: " + ($missing -join ", ")); $allOk = $false }
if ($extra.Count -gt 0) { Write-Host ("EXTRA IN ZIP: " + ($extra -join ", ")); $allOk = $false }
Write-Host ("Archive contents match manifest: " + ($missing.Count -eq 0 -and $extra.Count -eq 0))

# 5. Frozen hashes
$frozen = @{
    "c06_feasible_variants_frozen_original.py" = "2E0052193C99241F58C45A0C02FD7D5555E9E820CD946EEC54050F9202F598C3";
    "ac11_sandwich_microtest.py" = "5CAC894945369AAC856373D352BEFD26B007C50EF9EE9995C0F6E46B20C132D8";
    "dgp_ac.py" = "13A6608602BB4B97F5B47660857BE312C15F51596C377D40AF685DB2B1E0AC03"
}
foreach ($name in $frozen.Keys) {
    $actual = ($sha.ComputeHash([System.IO.File]::ReadAllBytes((Join-Path $root $name))) | ForEach-Object { $_.ToString("x2") }) -join "" | ForEach-Object { $_.ToUpper() }
    $ok = $actual -eq $frozen[$name]
    Write-Host (("  {0} {1}  frozen hash OK") -f (if ($ok) { "OK" } else { "FAIL" }), $name)
    if (-not $ok) { $allOk = $false; throw ("FROZEN HASH MISMATCH: " + $name) }
}

Write-Host ("")
if ($allOk) { Write-Host "ALL VERIFICATIONS PASSED" -ForegroundColor Green } else { Write-Host "VERIFICATIONS FAILED" -ForegroundColor Red; exit 1 }
"@
$verifyPath = Join-Path $dst "verify_published_files.ps1"
$verify | Out-File -FilePath $verifyPath -Encoding UTF8
Write-Host ("VERIFICATION SCRIPT WRITTEN: " + $verifyPath)

Get-ChildItem -Path $dst | Select-Object Name, Length
