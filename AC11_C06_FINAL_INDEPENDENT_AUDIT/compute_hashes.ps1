# compute_hashes.ps1 — Compute SHA-256 + size for every package file.
#
# Package-relative: works from any clean extracted directory. Outputs a JSON
# list of {path, sha256, size_bytes} for all content files (the manifest
# itself is excluded to avoid a circular self-referential hash).
$ErrorActionPreference = "Stop"
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$manifestName = "AC11_C06_SANDWICH_MANIFEST.json"
$exclude = @($manifestName, $MyInvocation.MyCommand.Name, "compute_hashes.py", "_build_manifest.py", "_gen_diff.py", "_compute_hashes.py", "_smoke_import.py", "_verify_hac.py", "_verify_e2e.py", "_list_zip.py")
Push-Location $scriptDir
try {
    $files = Get-ChildItem -File | Where-Object { $exclude -notcontains $_.Name }
    $result = New-Object System.Collections.ArrayList
    foreach ($f in $files) {
        $bytes = [System.IO.File]::ReadAllBytes($f.FullName)
        $sha = [System.Security.Cryptography.SHA256]::Create()
        $hash = ($sha.ComputeHash($bytes) | ForEach-Object { $_.ToString("x2") }) -join "" | ForEach-Object { $_.ToUpper() }
        $result.Add([ordered]@{
            path = $f.Name
            sha256 = $hash
            size_bytes = $bytes.Length
        })
    }
    $result | ConvertTo-Json -Depth 3
} finally {
    Pop-Location
}
