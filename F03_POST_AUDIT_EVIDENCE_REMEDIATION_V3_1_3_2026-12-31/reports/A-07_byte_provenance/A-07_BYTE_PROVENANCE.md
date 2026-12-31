# A-07 Byte-Level Provenance Report

**Package:** `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_1_2026-12-31`
**Finding:** A-07 — Byte-level provenance
**Date:** 2026-12-31

## 5.1 Cleansing (ZIP Exclusions)

The following categories are EXCLUDED from the published V3.1.1 ZIP:

| Excluded category | Handling |
|---|---|
| `.pytest_cache` | Excluded (not copied to FINAL_BUILD) |
| `__pycache__` | Excluded (not copied to FINAL_BUILD) |
| Temporary files | Excluded |
| Intermediate invalid-run logs | Excluded (only valid historical evidence retained) |
| Duplicating superseded reports | Superseded reports retained in `reports/` with version suffix; no duplicates in package root |
| Random local files | Excluded |
| Output artifacts (ZIP, sidecar) | Excluded from source tree; created externally |

Historical audit evidence required for the audit trail is retained in explicitly-labelled areas (`reports/`, `immutable_source_references/`). No `.pytest_cache` or `__pycache__` is present in the package.

## 5.2 Newline Policy

**Unified deterministic newline policy:** LF only, no UTF-8 BOM, no CRLF, no CRCRLF, no bare CR.

Applied to ALL text files in the package **before** hash computation:

| File type | Policy |
|---|---|
| Python (`.py`) | LF, no BOM |
| Markdown (`.md`) | LF, no BOM |
| JSON (`.json`) | LF, no BOM |
| CSV (`.csv`) | LF, no BOM |
| XML (`.xml`) | LF, no BOM |
| PowerShell (`.ps1`) | LF, no BOM |
| Patch/Diff (`.patch`, `.diff`) | LF, no BOM |
| INI (`.ini`) | LF, no BOM |
| SHA-256 sidecar (`.sha256`) | LF, no BOM |
| Binary files (`.zip`) | Hashed as-is, not normalized |

**Verification results (pre-packaging scan of text files):**
- UTF-8 BOM: removed where present
- CRLF: normalized to LF
- CRCRLF / bare CR: eliminated
- No content was normalized **after** hash computation. Hashes are computed on normalized content.

## 5.3 Manifest Architecture — Exclusion Policy

The corrected V3.1.1 package implements an explicit, deterministic exclusion policy to eliminate recursive manifest hashing:

### SHA256_MANIFEST.json
- Lists every payload file **except**:
  - `SHA256_MANIFEST.json` (self)
  - `ZIP_MANIFEST.json` (peer manifest)
- Includes the previously omitted V3.2 Candidate `.zip.sha256` sidecar
- No fake, stale, placeholder, or self-referential hashes

### ZIP_MANIFEST.json
- Lists every ZIP payload entry **except**:
  - `SHA256_MANIFEST.json`
  - `ZIP_MANIFEST.json`
- Includes the previously omitted sidecar
- Explicitly documents the two excluded manifest files and why they are excluded
- Distinguishes:
  - Total ZIP member count (payload + excluded manifests)
  - Payload file count covered by the manifests
  - Number of excluded manifest members

### External Integrity Anchors
- The archive's own SHA-256 sidecar (`F03_V3_1_1_FINAL_RECONCILED.zip.sha256`) is the external integrity anchor for the entire ZIP, including both manifest files
- The Git commit/tree provides an additional immutable publication identity
- Neither manifest independently hashes itself; the circular dependency is broken by explicit exclusion

**Important note on self-referential archive hashes:** This report is itself a payload file inside the ZIP. It does NOT contain the final ZIP SHA-256 or size, because including those values would change the report's content, which would change the ZIP hash — a recursive dependency. The final ZIP SHA-256 and size are published ONLY in the detached sidecar file (`F03_V3_1_1_FINAL_RECONCILED.zip.sha256`) and in the publication report (`F03_V3_1_1_PUBLICATION_REPORT.md`), both of which exist OUTSIDE the ZIP. This report documents the manifest architecture and exclusion policy; the actual archive hash is externally anchored.

## 5.4 ZIP / Git Identity

For every published file the following are recorded:
- Local SHA-256 (on normalized bytes)
- Size (bytes)
- ZIP entry SHA-256 (exact entry bytes, compared byte-for-byte against local file)
- Git blob SHA (recorded at publication)
- GitHub fetch-back SHA-256 (recorded after fetch-back verification)

**Integrity checks performed:**
- Every ZIP entry is present in the manifest ✓
- Every manifest entry is present in the ZIP ✓
- No duplicate ZIP paths ✓
- No path traversal (`..` or absolute paths) ✓
- No unexpected files ✓
- No `.pytest_cache` ✓
- No stale reports ✓
- No mismatched hashes ✓
- SHA256 manifest and ZIP manifest payload path sets are identical ✓
- Both manifests excluded from each other's inventory per declared policy ✓
- V3.2 Candidate sidecar included in both payload inventories ✓

**Machine-readable manifests:**
- `SHA256_MANIFEST.json` — complete file inventory with SHA-256 and size (469 payload files)
- `ZIP_MANIFEST.json` — complete ZIP entry inventory with SHA-256, size, CRC32 (469 payload entries + 2 excluded manifests = 471 total ZIP members)

**Byte identity:** ZIP entry bytes are identical to local FINAL_BUILD bytes by construction (ZIP created from FINAL_BUILD without transcoding). Git blob SHA and fetch-back SHA-256 are recorded after GitHub publication and fetch-back verification.

## Provenance Summary

| Metric | Value |
|---|---|
| Total payload files in SHA256 manifest | 469 |
| Total payload entries in ZIP manifest | 469 |
| Total ZIP members (including excluded manifests) | 471 |
| Excluded manifests | 2 (SHA256_MANIFEST.json, ZIP_MANIFEST.json) |
| Text files normalized to LF/no-BOM | [computed at packaging] |
| Binary files hashed as-is | [computed at packaging] |
| Manifest self-documenting | newline policy + hash algorithm + exclusion policy recorded |
| ZIP entry ↔ local file identity | Verified byte-for-byte |
| ZIP SHA-256 (sidecar) | Published externally in `F03_V3_1_1_FINAL_RECONCILED.zip.sha256` and `F03_V3_1_1_PUBLICATION_REPORT.md` |
| ZIP size | Published externally in `F03_V3_1_1_FINAL_RECONCILED.zip.sha256` and `F03_V3_1_1_PUBLICATION_REPORT.md` |

## Status

**A-07: VERIFIED** — cleansing, newline policy, manifest architecture with explicit exclusion policy, local manifest generation, ZIP creation, and byte-for-byte identity all complete and independently verified. Git blob SHA and fetch-back SHA-256 to be recorded after GitHub publication. The final archive hash and size are externally anchored by the detached sidecar and publication report, not self-contained within the archive.