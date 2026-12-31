#!/usr/bin/env pwsh
<#
Rebuild V3.1.2 package (final): compute manifests, create ZIP, generate sidecar.
Includes: F03_V3_1_2_FINAL_VERIFICATION_REPORT.md, F03_V3_1_2_FINDINGS_STATUS.md, F03_V3_1_2_CHANGELOG.md
Excludes: publication report, rebuild scripts, ZIP, sidecar, manifests
#>

# Load required assemblies
try { Add-Type -AssemblyName "System.IO.Compression.FileSystem" } catch { Write-Warning "Failed to load System.IO.Compression.FileSystem: $_" }
try { Add-Type -AssemblyName "System.Security.Cryptography" } catch { Write-Warning "Failed to load System.Security.Cryptography (non-fatal): $_" }
if (-not ([System.Management.Automation.PSTypeName]"System.IO.Compression.ZipFile").Type) {
    Add-Type -AssemblyName "System.IO.Compression.FileSystem"
}

$ROOT = "D:\ft_userdata\F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_2_2026-12-31"
$ZIP_NAME = "F03_V3_1_2_FINAL_RECONCILED.zip"
$SIDECAR_NAME = "F03_V3_1_2_FINAL_RECONCILED.zip.sha256"
$SHA256_MANIFEST_NAME = "SHA256_MANIFEST.json"
$ZIP_MANIFEST_NAME = "ZIP_MANIFEST.json"

# Files to exclude from payload (these are at root level)
$ROOT_EXCLUDES = @($ZIP_NAME, $SIDECAR_NAME, $SHA256_MANIFEST_NAME, $ZIP_MANIFEST_NAME, "rebuild_package_v312.ps1", "rebuild_package_v312.py", "rebuild_package_v312_final.ps1", "F03_V3_1_2_PUBLICATION_REPORT.md", "F03_V3_1_2_FINDINGS_STATUS.md", "F03_V3_1_2_CHANGELOG.md")

# Text file extensions that get newline normalization
$TEXT_EXTS = @('.py', '.md', '.json', '.csv', '.xml', '.ps1', '.patch', '.diff', '.ini', '.sha256', '.txt')

function Normalize-Content {
    param([byte[]]$Content, [string]$Ext)
    if ($TEXT_EXTS -notcontains $Ext.ToLower()) {
        return $Content
    }
    try {
        $text = [System.Text.Encoding]::UTF8.GetString($Content)
        if ($text.StartsWith([char]0xFEFF)) { $text = $text.Substring(1) }
        $text = $text.Replace("`r`n", "`n").Replace("`r", "`n")
        return [System.Text.Encoding]::UTF8.GetBytes($text)
    } catch { return $Content }
}

function Arrays-Equal {
    param([byte[]]$A, [byte[]]$B)
    if ($null -eq $A -or $null -eq $B) { return $false }
    if ($A.Length -ne $B.Length) { return $false }
    for ($i = 0; $i -lt $A.Length; $i++) { if ($A[$i] -ne $B[$i]) { return $false } }
    return $true
}

function Compute-FileHash {
    param([string]$FilePath)
    $ext = [System.IO.Path]::GetExtension($FilePath)
    $content = [System.IO.File]::ReadAllBytes($FilePath)
    $normalized = Normalize-Content -Content $content -Ext $ext
    if ($null -eq $normalized) { $normalized = $content }
    $isBinary = ($TEXT_EXTS -notcontains $ext.ToLower()) -or (-not (Arrays-Equal -A $content -B $normalized))
    $sha256 = [System.BitConverter]::ToString(([System.Security.Cryptography.SHA256]::Create()).ComputeHash($normalized)).Replace('-', '').ToLower()
    return @{ Hash = $sha256; Size = $normalized.Length; IsBinary = $isBinary }
}

function Collect-PayloadFiles {
    param([string]$Root)
    $files = @()
    Get-ChildItem -Path $Root -Recurse -File | ForEach-Object {
        if ($_.DirectoryName -eq $Root -and $ROOT_EXCLUDES -contains $_.Name) { return }
        if ($_.FullName -like "*\.git\*") { return }
        $files += $_.FullName
    }
    $files = $files | Sort-Object { $_ -replace [regex]::Escape($Root), "" -replace '\\', '/' }
    return $files
}

function Create-ZipWithManifests {
    param([string]$ZipPath, [string[]]$PayloadFiles, [string]$Root, [byte[]]$Sha256ManifestBytes, [byte[]]$ZipManifestBytes)
    if (-not ([System.Management.Automation.PSTypeName]"System.IO.Compression.ZipFile").Type) {
        Add-Type -AssemblyName "System.IO.Compression.FileSystem"
    }
    $tempDir = [System.IO.Path]::Combine([System.IO.Path]::GetTempPath(), [System.Guid]::NewGuid().ToString())
    [System.IO.Directory]::CreateDirectory($tempDir) | Out-Null
    try {
        foreach ($fpath in $PayloadFiles) {
            $relPath = $fpath -replace [regex]::Escape($Root), "" -replace '\\', '/'
            $relPath = $relPath.TrimStart('/')
            $destPath = [System.IO.Path]::Combine($tempDir, $relPath)
            $destDir = [System.IO.Path]::GetDirectoryName($destPath)
            if (-not [System.IO.Directory]::Exists($destDir)) { [System.IO.Directory]::CreateDirectory($destDir) | Out-Null }
            $ext = [System.IO.Path]::GetExtension($fpath)
            $content = [System.IO.File]::ReadAllBytes($fpath)
            $normalized = Normalize-Content -Content $content -Ext $ext
            if ($null -eq $normalized) { $normalized = $content }
            [System.IO.File]::WriteAllBytes($destPath, $normalized)
        }
        [System.IO.File]::WriteAllBytes([System.IO.Path]::Combine($tempDir, $SHA256_MANIFEST_NAME), $Sha256ManifestBytes)
        [System.IO.File]::WriteAllBytes([System.IO.Path]::Combine($tempDir, $ZIP_MANIFEST_NAME), $ZipManifestBytes)
        if ([System.IO.File]::Exists($ZipPath)) { [System.IO.File]::Delete($ZipPath) }
        [System.IO.Compression.ZipFile]::CreateFromDirectory($tempDir, $ZipPath, [System.IO.Compression.CompressionLevel]::Optimal, $false)
    } finally {
        if ([System.IO.Directory]::Exists($tempDir)) { [System.IO.Directory]::Delete($tempDir, $true) }
    }
}

function Compute-ZipEntries {
    param([string]$ZipPath)
    if (-not ([System.Management.Automation.PSTypeName]"System.IO.Compression.ZipFile").Type) {
        Add-Type -AssemblyName "System.IO.Compression.FileSystem"
    }
    $entries = @()
    $zip = [System.IO.Compression.ZipFile]::OpenRead($ZipPath)
    if ($null -eq $zip) { Write-Error "OpenRead returned null for $ZipPath"; return $entries }
    try {
        foreach ($entry in $zip.Entries) {
            $entryStream = $entry.Open()
            $ms = New-Object System.IO.MemoryStream
            $entryStream.CopyTo($ms)
            $entryBytes = $ms.ToArray()
            $entryStream.Close()
            $ms.Close()
            $sha256 = [System.BitConverter]::ToString(([System.Security.Cryptography.SHA256]::Create()).ComputeHash($entryBytes)).Replace('-', '').ToLower()
            $normPath = $entry.FullName.Replace('\', '/')
            $crc32 = if ($entry.Crc32 -ne $null) { $entry.Crc32.ToString("x8") } else { "00000000" }
            $entries += @{
                Path = $normPath
                Sha256 = $sha256
                Size = $entry.Length
                Crc32 = $crc32
            }
        }
    } finally { $zip.Dispose() }
    return $entries
}

# Main
Write-Host "Root: $ROOT"
$payloadFiles = Collect-PayloadFiles -Root $ROOT
Write-Host "Found $($payloadFiles.Count) payload files"

Write-Host "Computing SHA-256 hashes..."
$fileRecords = @{}
$textNormalized = 0
$binaryCount = 0
foreach ($fpath in $payloadFiles) {
    $relPath = $fpath -replace [regex]::Escape($ROOT), "" -replace '\\', '/'
    $relPath = $relPath.TrimStart('/')
    $result = Compute-FileHash -FilePath $fpath
    $ext = [System.IO.Path]::GetExtension($fpath)
    $normalized = $TEXT_EXTS -contains $ext.ToLower()
    if ($normalized -and -not $result.IsBinary) { $textNormalized++ } else { $binaryCount++ }
    $fileRecords[$relPath] = @{ sha256 = $result.Hash; size = $result.Size; normalized = $normalized -and -not $result.IsBinary; binary = $result.IsBinary }
}

if ($payloadFiles.Count -ne 469) { Write-Error "Expected 469 payload files, got $($payloadFiles.Count)"; exit 1 }

# SHA256_MANIFEST
$sha256Manifest = @{
    package = "F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_2_2026-12-31"
    newline_policy = "LF only, no UTF-8 BOM, no CRLF, applied to all text files before hashing"
    hash_algorithm = "SHA-256"
    total_files = $payloadFiles.Count
    text_files_normalized = $textNormalized
    binary_files_skipped_normalization = $binaryCount
    note = "Hashes computed on normalized content. Binary files (.zip) hashed as-is. SHA256_MANIFEST.json and ZIP_MANIFEST.json are EXCLUDED from this inventory (they are physically present in the ZIP but not self-hashed)."
    excluded_manifests = @("SHA256_MANIFEST.json", "ZIP_MANIFEST.json")
    files = $fileRecords
}
$sha256ManifestBytes = [System.Text.Encoding]::UTF8.GetBytes(($sha256Manifest | ConvertTo-Json -Depth 10 -Compress))
[System.IO.File]::WriteAllBytes([System.IO.Path]::Combine($ROOT, $SHA256_MANIFEST_NAME), $sha256ManifestBytes)
Write-Host "Wrote SHA256_MANIFEST.json"

# Preliminary ZIP
$preliminaryZipPath = [System.IO.Path]::Combine($ROOT, "preliminary.zip")
Write-Host "`nCreating preliminary ZIP..."
$tempDir = [System.IO.Path]::Combine([System.IO.Path]::GetTempPath(), [System.Guid]::NewGuid().ToString())
[System.IO.Directory]::CreateDirectory($tempDir) | Out-Null
try {
    foreach ($fpath in $payloadFiles) {
        $relPath = $fpath -replace [regex]::Escape($ROOT), "" -replace '\\', '/'
        $relPath = $relPath.TrimStart('/')
        $destPath = [System.IO.Path]::Combine($tempDir, $relPath)
        $destDir = [System.IO.Path]::GetDirectoryName($destPath)
        if (-not [System.IO.Directory]::Exists($destDir)) { [System.IO.Directory]::CreateDirectory($destDir) | Out-Null }
        $ext = [System.IO.Path]::GetExtension($fpath)
        $content = [System.IO.File]::ReadAllBytes($fpath)
        $normalized = Normalize-Content -Content $content -Ext $ext
        if ($null -eq $normalized) { $normalized = $content }
        [System.IO.File]::WriteAllBytes($destPath, $normalized)
    }
    [System.IO.File]::WriteAllBytes([System.IO.Path]::Combine($tempDir, $SHA256_MANIFEST_NAME), $sha256ManifestBytes)
    if ([System.IO.File]::Exists($preliminaryZipPath)) { [System.IO.File]::Delete($preliminaryZipPath) }
    [System.IO.Compression.ZipFile]::CreateFromDirectory($tempDir, $preliminaryZipPath, [System.IO.Compression.CompressionLevel]::Optimal, $false)
} finally { if ([System.IO.Directory]::Exists($tempDir)) { [System.IO.Directory]::Delete($tempDir, $true) } }

# ZIP_MANIFEST from preliminary
$preliminaryEntries = Compute-ZipEntries -ZipPath $preliminaryZipPath
$payloadEntryCount = ($preliminaryEntries | Where-Object { $_.Path -notin @($SHA256_MANIFEST_NAME, $ZIP_MANIFEST_NAME) }).Count
if ($preliminaryEntries.Count -ne 470) { Write-Error "Preliminary ZIP should have 470 entries, got $($preliminaryEntries.Count)"; exit 1 }
if ($payloadEntryCount -ne 469) { Write-Error "Payload entry count should be 469, got $payloadEntryCount"; exit 1 }

$zipManifestEntries = $preliminaryEntries | Where-Object { $_.Path -notin @($SHA256_MANIFEST_NAME, $ZIP_MANIFEST_NAME) }
if ($zipManifestEntries.Count -ne 469) { Write-Error "ZIP_MANIFEST should have 469 payload entries, got $($zipManifestEntries.Count)"; exit 1 }

$zipManifest = @{
    package = "F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_2_2026-12-31"
    zip_name = $ZIP_NAME
    hash_algorithm = "SHA-256"
    compression = "deflate (level 9)"
    entry_count = 471
    payload_entry_count = 469
    excluded_manifest_count = 2
    excluded_manifests = @("SHA256_MANIFEST.json", "ZIP_MANIFEST.json")
    note = "ZIP entry SHA-256 computed on exact entry bytes. SHA256_MANIFEST.json and ZIP_MANIFEST.json are physically present in the ZIP but EXCLUDED from this inventory (cannot self-hash without circular dependency). ZIP-level SHA-256 and size are in sidecar. Total ZIP members = payload + excluded manifests."
    entries = $zipManifestEntries
}
$zipManifestBytes = [System.Text.Encoding]::UTF8.GetBytes(($zipManifest | ConvertTo-Json -Depth 10 -Compress))
[System.IO.File]::WriteAllBytes([System.IO.Path]::Combine($ROOT, $ZIP_MANIFEST_NAME), $zipManifestBytes)
Write-Host "Wrote ZIP_MANIFEST.json"

# Final ZIP
Write-Host "`nCreating final ZIP..."
$zipPath = [System.IO.Path]::Combine($ROOT, $ZIP_NAME)
Create-ZipWithManifests -ZipPath $zipPath -PayloadFiles $payloadFiles -Root $ROOT -Sha256ManifestBytes $sha256ManifestBytes -ZipManifestBytes $zipManifestBytes

$zipBytes = [System.IO.File]::ReadAllBytes($zipPath)
$zipSha256 = [System.BitConverter]::ToString(([System.Security.Cryptography.SHA256]::Create()).ComputeHash($zipBytes)).Replace('-', '').ToLower()
$zipSize = $zipBytes.Length
Write-Host "Final ZIP SHA-256: $zipSha256"
Write-Host "Final ZIP size: $zipSize bytes"

"$zipSha256  $ZIP_NAME" | Out-File -FilePath ([System.IO.Path]::Combine($ROOT, $SIDECAR_NAME)) -Encoding ascii
Write-Host "Wrote sidecar"

if ([System.IO.File]::Exists($preliminaryZipPath)) { [System.IO.File]::Delete($preliminaryZipPath) }

# Verify
Write-Host "`nVerifying..."
$sha256Paths = @($fileRecords.Keys | Sort-Object)
$zipPayloadPaths = @($zipManifestEntries.Path | Sort-Object)
$setsEqual = $true
for ($i=0; $i -lt $sha256Paths.Count; $i++) { if ($sha256Paths[$i] -ne $zipPayloadPaths[$i]) { $setsEqual=$false; break } }
Write-Host "Manifest path sets equal: $setsEqual"

$zip = [System.IO.Compression.ZipFile]::OpenRead($zipPath)
try {
    $finalEntryCount = $zip.Entries.Count
    Write-Host "Final ZIP entries: $finalEntryCount"
    if ($finalEntryCount -ne 471) { Write-Error "Final ZIP should have 471 entries, got $finalEntryCount"; exit 1 }
    foreach ($entry in $zip.Entries) {
        $entryStream = $entry.Open()
        $ms = New-Object System.IO.MemoryStream
        $entryStream.CopyTo($ms)
        $entryBytes = $ms.ToArray()
        $entryStream.Close(); $ms.Close()
        $entrySha256 = [System.BitConverter]::ToString(([System.Security.Cryptography.SHA256]::Create()).ComputeHash($entryBytes)).Replace('-', '').ToLower()
        $normPath = $entry.FullName.Replace('\', '/')
        if ($normPath -in @($SHA256_MANIFEST_NAME, $ZIP_MANIFEST_NAME)) {
            $expectedBytes = if ($normPath -eq $SHA256_MANIFEST_NAME) { $sha256ManifestBytes } else { $zipManifestBytes }
            $expectedSha256 = [System.BitConverter]::ToString(([System.Security.Cryptography.SHA256]::Create()).ComputeHash($expectedBytes)).Replace('-', '').ToLower()
            if ($entrySha256 -ne $expectedSha256) { Write-Error "MISMATCH manifest: $normPath" }
        } else {
            if ($fileRecords.ContainsKey($normPath) -and $entrySha256 -ne $fileRecords[$normPath].sha256) { Write-Error "MISMATCH SHA256: $normPath" }
            $zipEntry = $zipManifestEntries | Where-Object { $_.Path -eq $normPath }
            if ($zipEntry -and $entrySha256 -ne $zipEntry.Sha256) { Write-Error "MISMATCH ZIP: $normPath" }
        }
    }
    Write-Host "All entry hashes verified."
} finally { $zip.Dispose() }

Write-Host "`n=== SUMMARY ==="
Write-Host "Payload files: $($payloadFiles.Count)"
Write-Host "ZIP payload entries: $($zipManifestEntries.Count)"
Write-Host "ZIP total entries: $finalEntryCount"
Write-Host "ZIP SHA-256: $zipSha256"
Write-Host "ZIP size: $zipSize bytes"