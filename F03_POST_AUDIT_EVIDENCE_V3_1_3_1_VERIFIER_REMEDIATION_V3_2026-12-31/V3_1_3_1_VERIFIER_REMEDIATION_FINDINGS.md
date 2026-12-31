# F-F03-01 V3.1.3.1 — Verifier Remediation Findings (Defects A–G)

**Repository:** https://github.com/Mark1l888/GITHUB  
**Branch:** `main`  
**Date:** 2026-12-31  
**Status:** Remediated; corrective package published additively

---

## Summary of Findings

| Defect | Title | Severity | Status | Correction |
|--------|-------|----------|--------|------------|
| A | Tree entries without `size` mishandled | High | REMEDIATED | Blobs and trees handled separately; trees don't require `size` |
| B | Expected inventory not mandatory for PASS | Critical | REMEDIATED | Full VERIFIED requires valid expected inventory; `--allow-partial` for diagnostics only |
| C | Inventory metadata not bound to commit/package | Critical | REMEDIATED | Validates repository, package_directory, target_commit; all file fields mandatory |
| D | Inventories mixed across commit snapshots | High | REMEDIATED | Separate D1 (c17c0fa, 444 blobs + 28 trees) and D2 (3c1eda5, 8 files) inventories |
| E | Git Data API blob SHA not verified | High | REMEDIATED | `fetch_blob_by_sha()` verifies response SHA, encoding, size, independent git SHA-1 |
| F | ZIP entry count not enforced | High | REMEDIATED | EXPECTED_TOTAL=437, EXPECTED_PAYLOAD=435, EXPECTED_MANIFESTS=2; both manifests vs payload |
| G | Test count documentation inconsistent | Medium | REMEDIATED | V3 documentation states actual test count (39) |

---

## Defect A — Tree Entry Handling

### Defect

V2 `build_package_inventory()` required `size` on all tree entries. The GitHub
Data API does not provide `size` for tree entries. Normal tree entries were
misclassified as defective.

### Evidence

For commit `c17c0fa`, package `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31`:
- 444 blob entries (all with `size`)
- 28 tree entries (all **without** `size`)
- `truncated = false`

### Correction

Blobs require sha+size+path. Trees require sha+type+path (no `size`).
Separate blob and tree inventories. Tests added for tree entries without size
and tree entries with missing SHA.

---

## Defect B — Expected Inventory Mandatory

### Defect

V2 issued WARN for missing expected inventory but could still end with PASSED.

### Correction

Result semantics: VERIFIED/PASS only with valid expected inventory. Without it:
NOT VERIFIED or PARTIAL, non-zero exit, never prints PASSED.
`--allow-partial` for diagnostics only (never PASS).

---

## Defect C — Inventory Metadata Binding

### Defect

`V3_1_3_1_CORRECTED_EXTERNAL_INVENTORY.json` had `target_commit = "pending"`,
`git_blob_sha = null` for all entries. Verifier did not validate bindings.

### Correction

Mandatory: `repository`, `package_directory`, `target_commit` (full 40-char SHA),
`hash_algorithm`, `files`. Each file requires `size_bytes`, `sha256`,
`git_blob_sha` (not null). All values validated against CLI args and actual data.

---

## Defect D — Separate Inventories

### D1: Original Clean V3.1.3.1

Target: `c17c0fad150a9ed92574c54d2352c93783bbf9c2`
Parent: `ffca312510ec05ad0c9dba1b1fd2c219d54e037a`
Directory: `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31`
Files: `V3_1_3_1_EXPECTED_INVENTORY_C17.json` (444 blobs + 28 trees)

### D2: V2 Corrective Package

Target: `3c1eda5717ea10deeb07b60baac09635eab08327`
Parent: `e3ebb2fd58b2cee7b72afee62697a1fdc30cde47`
Directory: `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_RECONCILIATION_CORRECTION_2026-12-31`
Files: `V3_1_3_1_EXPECTED_INVENTORY_V2_PACKAGE.json` (8 files including manifest + sidecar)

D1 and D2 not mixed.

---

## Defect E — Git Data API Blob SHA Verification

### Defect

V2 `fetch_blob_by_sha()` did not verify `response["sha"] == expected`, did not
check encoding, size, or independently compute git blob SHA-1.

### Correction

All verifications added. Negative tests for SHA mismatch, content mismatch,
size mismatch, invalid base64, wrong object type.

---

## Defect F — ZIP Entry Count

### Defect

V2 did not enforce exact ZIP entry count (437/435/2).

### Correction

Constants added. Exact count verification, path hygiene, both manifests vs
payload, no silent skips. Negative tests for 436/438 entries, extra/missing
paths, SHA/CRC/size mismatches.

---

## Defect G — Test Documentation

### Defect

V2 documents stated 15 tests; actual test file had 19 methods.

### Correction

V3 documentation states actual test count: 39 tests. Historical V2 documents
not modified; discrepancy explained in this package.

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
- This remediation does **not** claim F-F03-01 fully closed or D9 VERIFIED.
