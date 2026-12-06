# TRACK S TASK 3 - verify SHA256SUMS.txt and CI_COVERAGE_ARTIFACT_MANIFEST.json
# Read-only: Get-FileHash only, no writes to audited trees.
$base = 'D:\ft_userdata\AC11_LOCAL_FORENSIC_PUBLISH\audit_handoff\AC11_LOCAL_FORENSIC_2026-12-04'
$sums = Join-Path $base 'SHA256SUMS.txt'
$manifest = Join-Path $base 'CI_COVERAGE_ARTIFACT_MANIFEST.json'
$report = @()
$report += "# TRACK S - Manifest Verification (Task 3)"
$report += "Base: " + $base
$report += "Verification method: Get-FileHash -Algorithm SHA256 (raw bytes, EOL-sensitive)"
$report += ""

# ---------- 1. SHA256SUMS.txt ----------
$report += "## 1. SHA256SUMS.txt entries"
$lines = Get-Content $sums
$report += "Total lines in SHA256SUMS.txt: " + $lines.Count
$nOK=0; $nBAD=0; $nMISS=0
foreach ($ln in $lines) {
  $t = $ln.Trim()
  if ($t.Length -eq 0 -or $t.StartsWith('#')) { continue }
  $parts = $t -split '\s+', 2
  $sum = $parts[0].Trim()
  $rel = $parts[1].Trim()
  $target = Join-Path $base $rel
  $entry = [ordered]@{ File=$rel; ListedSHA=$sum; Exists=$false; ActualSHA=''; ActualBytes=''; Result='MISSING' }
  if (Test-Path $target -PathType Leaf) {
    $fi = Get-Item $target
    $h = (Get-FileHash $target -Algorithm SHA256).Hash
    $entry.Exists=$true
    $entry.ActualSHA=$h
    $entry.ActualBytes=$fi.Length
    if ($h -eq $sum) { $entry.Result='MATCH'; $nOK++ } else { $entry.Result='MISMATCH'; $nBAD++ }
  } else { $nMISS++ }
  $report += "| " + $entry.Result + " | " + $rel + " | listed=" + $sum + " | actual=" + $entry.ActualSHA + " | actual_bytes=" + $entry.ActualBytes + " |"
}
$report += "SHA256SUMS summary: MATCH=" + $nOK + " MISMATCH=" + $nBAD + " MISSING=" + $nMISS
$report += ""

# ---------- 2. CI manifest copied_artifacts ----------
$report += "## 2. CI_COVERAGE_ARTIFACT_MANIFEST.json - copied_artifacts verification"
$mj = Get-Content $manifest -Raw | ConvertFrom-Json
$copied = $mj.copied_artifacts
$report += "copied_artifacts count: " + $copied.Count
$nOK=0; $nBAD=0; $nMISS=0
$ev = Join-Path $base 'EVIDENCE_FILES'
$evc = Join-Path $ev 'ci_coverage'
foreach ($a in $copied) {
  $fn = $a.filename
  $target = Join-Path $evc $fn
  $entry = [ordered]@{ File=$fn; ListedSHA=$a.sha256; ListedBytes=$a.bytes; Exists=$false; ActualSHA=''; ActualBytes=''; Result='MISSING' }
  if (Test-Path $target -PathType Leaf) {
    $fi = Get-Item $target
    $h = (Get-FileHash $target -Algorithm SHA256).Hash
    $entry.Exists=$true
    $entry.ActualSHA=$h
    $entry.ActualBytes=$fi.Length
    $shaOk = ($h -eq $a.sha256)
    $bytesOk = ($fi.Length -eq $a.bytes)
    if ($shaOk -and $bytesOk) { $entry.Result='MATCH'; $nOK++ } else { $entry.Result='MISMATCH'; $nBAD++ }
  } else { $nMISS++ }
  $report += "| " + $entry.Result + " | " + $fn + " | listed_sha=" + $a.sha256 + " | actual_sha=" + $entry.ActualSHA + " | listed_bytes=" + $a.bytes + " | actual_bytes=" + $entry.ActualBytes + " |"
}
$report += "CI manifest copied_artifacts summary: MATCH=" + $nOK + " MISMATCH=" + $nBAD + " MISSING=" + $nMISS
$report += ""

# ---------- 3. Hashes of nested evidence .py copies under audit_handoff (task-1 supplement) ----------
$report += "## 3. Nested *.py copies under audit_handoff - raw SHA-256 (read-only)"
$pys = Get-ChildItem -Recurse -Filter *.py -Path $base | Sort-Object FullName
foreach ($p in $pys) {
  $h = (Get-FileHash $p.FullName -Algorithm SHA256).Hash
  $report += "| " + $h + " | " + $p.Length + " | " + $p.FullName + " |"
}
$report += ""

# ---------- 4. Cross-check: audit_handoff nested runner copies vs extracted_baseline ----------
$report += "## 4. Comparison: nested audit_handoff runner copies vs extracted_baseline canonical hashes"
$eb = 'D:\ft_userdata\tmp_ac11_verify_final_20261202_004626\02_RC2_CANONICAL_BASELINE\extracted_baseline\code'
$ref = @{
  'run_ac11_confirmatory.py' = 'F9601335AE5C56BE0E6DF4899203F0FD3766D9D0E3CEE9A12E67CD33C4F353EC';
  'run_ac11_confirmatory_parallel.py' = '88E1D4F4CCFF43DCD8BF5732B523B4DF7626A799F4ED2C22AAD21DF8760EE9F0'
}
foreach ($p in $pys) {
  $fn = [System.IO.Path]::GetFileName($p.FullName)
  if ($ref.ContainsKey($fn)) {
    $h = (Get-FileHash $p.FullName -Algorithm SHA256).Hash
    $match = if ($h -eq $ref[$fn]) { 'IDENTICAL_TO_EXTRACTED_BASELINE' } else { 'DIFFERS' }
    $report += "| " + $fn + " | " + $match + " | audit_handoff_hash=" + $h + " | extracted_baseline_hash=" + $ref[$fn] + " |"
  }
}
$report += ""
Set-Content -Path 'D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\02_MANIFEST_VERIFICATION.md' -Value $report -Encoding ASCII
Write-Host "Verification report written."
$report | Out-String | Write-Host
