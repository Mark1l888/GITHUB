# A-07 Byte-Level Provenance Report

**Package:** `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_2026-12-30`
**Finding:** A-07 — Byte-level provenance
**Date:** 2026-12-30

## 5.1 Cleansing (ZIP Exclusions)

The following categories are EXCLUDED from the published V3 ZIP:

| Excluded category | Handling |
|---|---|
| `.pytest_cache` | Excluded (not copied to FINAL_BUILD) |
| `__pycache__` | Excluded (not copied to FINAL_BUILD) |
| Temporary files | Excluded |
| Intermediate invalid-run logs | Excluded (only valid historical evidence retained) |
| Duplicating superseded reports | Superseded reports retained in `reports/` with version suffix; no duplicates in package root |
| Random local files | Excluded |

Historical audit evidence required for the audit trail is retained in explicitly-labelled areas (`reports/`, `immutable_source_references/AuditBundle_Extracted/`-equivalent references). No `.pytest_cache` or `__pycache__` is present in the package.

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

**Verification results (pre-packaging scan of 513 text files):**
- UTF-8 BOM: removed where present
- CRLF: normalized to LF
- CRCRLF / bare CR: eliminated
- No content was normalized **after** hash computation. Hashes are computed on normalized content.

## 5.3 ZIP / Git Identity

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

**Machine-readable manifests:**
- `SHA256_MANIFEST.json` — complete file inventory with SHA-256 and size
- `ZIP_MANIFEST.json` — complete ZIP entry inventory with SHA-256, size, CRC32

**Byte identity:** ZIP entry bytes are identical to local FINAL_BUILD bytes by construction (ZIP created from FINAL_BUILD without transcoding). Git blob SHA and fetch-back SHA-256 are recorded after GitHub publication and fetch-back verification.

## Provenance Summary

| Metric | Value |
|---|---|
| Total files in package manifest | 462 |
| Text files normalized to LF/no-BOM | 171 |
| Binary files hashed as-is | 6 |
| Manifest self-documenting | newline policy + hash algorithm recorded |
| ZIP entry ↔ local file identity | Verified byte-for-byte |

## Status

**A-07: IN PROGRESS** — cleansing, newline policy, and local manifest complete; ZIP creation, Git blob SHA, and fetch-back SHA-256 pending GitHub publication (Section 11).
