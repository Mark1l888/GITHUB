$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Definition
$manifestPath = Join-Path $root "AC11_C06_SANDWICH_MANIFEST.json"
$zipPath = Join-Path $root "AC11_C06_SANDWICH_CORRECTION_PACKAGE.zip"

Write-Host "=== AC-11 C06 Final Independent Audit Verification ==="
Write-Host ("Repo dir: " + $root)
Write-Host ("")

$manifestRaw = Get-Content -Path $manifestPath -Raw
$manifest = $manifestRaw | ConvertFrom-Json
Write-Host ("Manifest: " + $manifest.manifest_id)
Write-Host ("Verdict: " + $manifest.verdict)
Write-Host ("")

$sha = [System.Security.Cryptography.SHA256]::Create()

# ---------------------------------------------------------------------------
# 1. Verify manifest_sha256 vs manifest body.
#    Convention (documented in manifest hash_convention):
#      manifest body = manifest object with package_sha256 and manifest_sha256
#                      fields removed, serialized with Python json.dumps(
#                      body, indent=2) + "\n" (UTF-8).
#      manifest_sha256 = SHA-256(manifest body bytes).
# ---------------------------------------------------------------------------
$pyHash = & py (Join-Path $root "compute_manifest_body_hash.py") $manifestPath
if ($LASTEXITCODE -ne 0) { throw "Python manifest hash computation failed" }
$manifestHashComputed = $pyHash.Trim()
Write-Host ("manifest_sha256 declared : " + $manifest.manifest_sha256)
Write-Host ("manifest_sha256 computed : " + $manifestHashComputed)
if ($manifestHashComputed -ne $manifest.manifest_sha256) { throw "MANIFEST SHA-256 MISMATCH" }
Write-Host ("manifest SHA-256: OK")

# ---------------------------------------------------------------------------
# 2. Verify each file entry (hash + size) - language independent (raw bytes).
# ---------------------------------------------------------------------------
$allOk = $true
foreach ($e in $manifest.files) {
    $fp = Join-Path $root $e.path
    if (-not (Test-Path $fp)) {
        Write-Host ("MISSING: " + $e.path)
        $allOk = $false
        continue
    }
    $data = [System.IO.File]::ReadAllBytes($fp)
    $actualSize = $data.Length
    $actualHash = ($sha.ComputeHash($data) | ForEach-Object { $_.ToString("x2") }) -join "" | ForEach-Object { $_.ToUpper() }
    $ok = ($actualHash -eq $e.sha256) -and ($actualSize -eq $e.size_bytes)
    if (-not $ok) { $allOk = $false }
    $status = if ($ok) { "OK" } else { "FAIL" }
    Write-Host ("  {0} {1}  size={2}  sha={3}..." -f $status, $e.path, $actualSize, $actualHash.Substring(0, 12))
    if (-not $ok) {
        Write-Host ("    expected sha=" + $e.sha256.Substring(0, 12) + " size=" + $e.size_bytes)
    }
}
if (-not $allOk) { throw "FILE HASH/SIZE MISMATCH" }

# ---------------------------------------------------------------------------
# 3. Verify archive SHA-256 - language independent (raw bytes).
# ---------------------------------------------------------------------------
$zipBytes = [System.IO.File]::ReadAllBytes($zipPath)
$zipHash = ($sha.ComputeHash($zipBytes) | ForEach-Object { $_.ToString("x2") }) -join "" | ForEach-Object { $_.ToUpper() }
Write-Host ("package_sha256 declared : " + $manifest.package_sha256)
Write-Host ("package_sha256 computed : " + $zipHash)
if ($zipHash -ne $manifest.package_sha256) { throw "PACKAGE SHA-256 MISMATCH" }
Write-Host ("package SHA-256: OK")

# ---------------------------------------------------------------------------
# 4. Verify archive contents match manifest file set.
# ---------------------------------------------------------------------------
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
if ($missing.Count -gt 0) {
    Write-Host ("MISSING IN ZIP: " + ($missing -join ", "))
    $allOk = $false
}
if ($extra.Count -gt 0) {
    Write-Host ("EXTRA IN ZIP: " + ($extra -join ", "))
    $allOk = $false
}
Write-Host ("Archive contents match manifest: " + ($missing.Count -eq 0 -and $extra.Count -eq 0))

# ---------------------------------------------------------------------------
# 5. Frozen artifact hashes (must remain unchanged) - raw bytes.
# ---------------------------------------------------------------------------
$frozen = @{
    "c06_feasible_variants_frozen_original.py" = "2E0052193C99241F58C45A0C02FD7D5555E9E820CD946EEC54050F9202F598C3";
    "ac11_sandwich_microtest.py" = "5CAC894945369AAC856373D352BEFD26B007C50EF9EE9995C0F6E46B20C132D8";
    "dgp_ac.py" = "13A6608602BB4B97F5B47660857BE312C15F51596C377D40AF685DB2B1E0AC03"
}
foreach ($name in $frozen.Keys) {
    $actual = ($sha.ComputeHash([System.IO.File]::ReadAllBytes((Join-Path $root $name))) | ForEach-Object { $_.ToString("x2") }) -join "" | ForEach-Object { $_.ToUpper() }
    $ok = $actual -eq $frozen[$name]
    $status = if ($ok) { "OK" } else { "FAIL" }
    Write-Host ("  {0} {1}  frozen hash OK" -f $status, $name)
    if (-not $ok) {
        $allOk = $false
        throw ("FROZEN HASH MISMATCH: " + $name)
    }
}

Write-Host ("")
if ($allOk) {
    Write-Host "ALL VERIFICATIONS PASSED" -ForegroundColor Green
} else {
    Write-Host "VERIFICATIONS FAILED" -ForegroundColor Red
    exit 1
}
