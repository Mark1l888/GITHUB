# F-F03-01 V3.1.3.1 — Verifier Remediation Findings (Defects R-09 through R-15)

**Repository:** https://github.com/Mark1l888/GITHUB  
**Branch:** `main`  
**Date:** 2026-12-31  
**Status:** Remediated; corrective package published additively

---

## Summary of Findings

| Defect | Title | Severity | Status | Correction |
|--------|-------|----------|--------|------------|
| R-09 | D1 tree inventory not compared by verifier | High | REMEDIATED | `compare_inventories()` enforces exact tree path sets, SHA, type; never VERIFIED if tree comparison skipped |
| R-10 | ZIP tests are fixture tests, not verifier tests | High | REMEDIATED | `verify_zip_payload()` production function; all 5 ZIP tests invoke it; valid fixture accepted |
| R-11 | D1 inventory test does not execute comparison | High | REMEDIATED | Production comparator exercised against real 444 blobs + 28 trees; negative cases for blob & tree paths/SHAs/sizes/types/malformed |
| R-12 | Git blob SHA verification incomplete | High | REMEDIATED | Git blob SHA-1 for every raw-downloaded file; Git Data API blob calls fully validated (base64, size, response SHA, independent SHA-1) |
| R-13 | D2 skips manifest and sidecar raw fetch-back | High | REMEDIATED | Manifest + sidecar fetched via raw URLs; verified vs expected SHA-256/size/git-blob-SHA; sidecar == SHA-256 of manifest |
| R-14 | Invalid tree entry types silently ignored | High | REMEDIATED | Reject unknown types, missing path/SHA, invalid SHA, duplicate path; `commit` type tracked explicitly; malformed structure rejected |
| R-15 | Verification stage completion not explicit | High | REMEDIATED | Explicit final VERIFIED: all applicable mandatory stages True; ZIP = NOT APPLICABLE for D2; no unverified mandatory stage |

---

## Defect R-09 — D1 Tree Inventory Comparison

### Defect

V3 compared only expected blob files; the 28 D1 trees were not compared for
path/SHA/type equality.

### Evidence

D1 inventory (commit `c17c0fa`): 444 blobs + 28 trees, `truncated=false`.

### Correction

Tree comparison added to `inventory_match`; missing/extra tree, incorrect tree
SHA, invalid tree type rejected; VERIFIED blocked if tree comparison skipped.

---

## Defect R-10 — ZIP Tests Are Fixture Tests

### Defect

Five ZIP tests only constructed malformed ZIP fixtures and asserted fixture
properties; they did not call the verifier or production ZIP validation.

### Correction

`verify_zip_payload()` extracted as reusable production function. All five ZIP
negative tests invoke it and assert real failure status/diagnostic. One valid
synthetic fixture accepted.

---

## Defect R-11 — D1 Inventory Test Does Not Execute Comparison

### Defect

`test_d1_inventory_structure_matches` only validated JSON counts/fields, not
the verifier's comparison.

### Correction

`compare_inventories()` tested against real D1 inventory (444 blobs + 28 trees)
plus all negative cases. Metadata validation separated from verifier behavior.

---

## Defect R-12 — Git Blob SHA Verification Incomplete

### Defect

Raw-file fetch-back computed SHA-256/size but not Git blob SHA-1 for each
downloaded file. D2 had no Git Data API blob cross-check.

### Correction

Every raw-downloaded file: SHA-256, size, Git blob SHA-1 compared to expected.
Git Data API blob calls: response SHA, base64, size, independent SHA-1, separate
SHA-256 all validated.

---

## Defect R-13 — D2 Skips Manifest and Sidecar Raw Fetch-Back

### Defect

V3 per-file section skipped the manifest and sidecar (2 of 8 D2 files).

### Correction

Manifest + sidecar fetched via raw URLs; verified vs expected SHA-256/size/git
blob SHA-1; sidecar == SHA-256 of manifest bytes; manifest matches other files.

---

## Defect R-14 — Invalid Tree Entry Types Silently Ignored

### Defect

`build_package_inventory()` only handled `blob`/`tree`; other types omitted.

### Correction

Reject unknown types, missing path/SHA, invalid SHA, duplicate path; `commit`
type tracked explicitly; malformed structure rejected.

---

## Defect R-15 — Verification Stage Completion Not Explicit

### Defect

Stage flags not all required for VERIFIED; a stage could remain unverified.

### Correction

Explicit final VERIFIED condition requiring every applicable mandatory stage
True; ZIP = NOT APPLICABLE for D2; all 8 D2 files still raw fetched and verified.

---

## Test Results

| Metric | Value |
|--------|-------|
| Tests collected | 70 |
| Tests passed | 70 |
| Tests failed | 0 |
| Exit code | 0 |

Every verifier test invokes actual production logic.

---

## Governance Invariants (unchanged)

- `STOP = ACTIVE`; `Research Status = PAUSED`; `can_run_confirmatory = NOT ALLOW`
- `G-02 = BLOCKED BY OWNER`; `H-09 = BLOCKED BY OWNER`; `owner_approval = false`
- `F-M02 = OWNER DECISION REQUIRED`; `D9 = NOT VERIFIED`
- No confirmatory research; no protected holdout access; no real/paper orders; no production changes.

---

## Residual Notes

- External auditor approval of F-F03-01 is **OUTSTANDING**; not claimed.
- `F-M02 = OWNER DECISION REQUIRED`; `D9 = NOT VERIFIED` — unchanged.
- Live E2E: NOT VERIFIED due to GitHub API rate limit; exact HTTP response
  preserved in `live_e2e_attempt_v4.log`.
