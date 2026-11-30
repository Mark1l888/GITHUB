$ErrorActionPreference = "Stop"
$src = "D:\ft_userdata\AC11_C06_REMEDIATION"
$dst = "D:\ft_userdata\GITHUB\AC11_C06_FINAL_INDEPENDENT_AUDIT"
$files = @(
    "AC11_C06_SANDWICH_CORRECTION_PACKAGE.zip",
    "AC11_C06_SANDWICH_MANIFEST.json",
    "verify_published_files.ps1",
    "compute_manifest_body_hash.py"
)
foreach ($f in $files) {
    Copy-Item -Path (Join-Path $src $f) -Destination (Join-Path $dst $f) -Force
    Write-Host ("SYNCED: " + $f)
}
Get-ChildItem -Path $dst | Select-Object Name, Length
