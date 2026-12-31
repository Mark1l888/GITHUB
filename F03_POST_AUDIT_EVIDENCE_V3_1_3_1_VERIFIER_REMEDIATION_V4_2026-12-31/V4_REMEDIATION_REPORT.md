# F-F03-01 V3.1.3.1 — Verifier Remediation Report (Defects R-09 through R-15)

**Repository:** https://github.com/Mark1l888/GITHUB  
**Branch:** `main`  
**Pre-publication HEAD:** `4d0ca6469a692b7d1f825cd4c38e498afddd9af6`  
**Package directory:** `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V4_2026-12-31/`  
**Date:** 2026-12-31  
**Status:** Additive-only corrective publication (NOT a new Candidate or evidence release)

---

## 1. Mission and Scope

This report documents the adversarial remediation of defects R-09 through R-15
discovered in the V3 immutable-commit fetch-back verifier
(`fetchback_verify_immutable_commit_v3.py`). The goal is not to increase the
number of PASS results, but to ensure trustworthy verification: fail-closed
semantics, mandatory inventory binding, tree inventory comparison,
production-backed ZIP tests, Git blob SHA-1 for every raw-downloaded file,
manifest/sidecar raw fetch-back, strict tree entry types, and an explicit final
VERIFIED condition.

The correction is published additively in a new directory and does **not**
modify, delete, rename, or replace any existing file.

---

## 2. Pre-publication State (Evidence)

| Item | Value |
|------|-------|
| Repository | `Mark1l888/GITHUB` |
| Branch | `main` |
| Pre-publication HEAD | `4d0ca6469a692b7d1f825cd4c38e498afddd9af6` |
| HEAD parent | `3c1eda5717ea10deeb07b60baac09635eab08327` |
| V3 package directory | `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V3_2026-12-31/` |
| V3 verifier | `fetchback_verify_immutable_commit_v3.py` (39 tests) |
| V3 test result | 39 passed, 0 failed (exit code 0) |

Established facts (independently confirmed, not repeated or weakened here):
- V3 commit exists and is current `main`; parent is exactly `3c1eda5...`.
- Commit diff: 11 additions, 0 modifications, 0 deletions.
- V3 recursive tree has `truncated=false`.
- V3 package has exactly 11 files and no `.pyc`.
- All nine manifest-listed files match actual sizes and SHA-256.
- Manifest SHA-256 matches sidecar.
- D1 actual GitHub tree: 444 blobs + 28 trees.
- D2 actual GitHub tree: 8 blobs + 0 trees.
- D1/D2 inventories match GitHub tree paths, sizes, blob SHAs, tree paths and tree SHAs.
- Original V3.1.3.1 ZIP blob SHA: `0ed9f96b3ebf1259fc7fe31ae9223c8f688cc43c`.

---

## 3. Defect R-09 — D1 Tree Inventory Comparison

### Root Cause

V3 `run_verification()` compared only expected blob files
(`expected_inventory["files"]`) against actual blob paths, sizes and blob SHAs.
The D1 inventory contains 28 trees, but V3 only validated their
presence/structure, not equality of paths and SHA values.

### Correction

`compare_inventories(expected_files, expected_trees, actual_blobs, actual_trees)`
now:
1. Validates expected tree inventory structure.
2. Compares exact expected vs actual tree path sets.
3. Rejects missing tree paths.
4. Rejects unexpected tree paths.
5. Rejects incorrect tree SHA.
6. Rejects invalid tree type.
7. Folds tree comparison into `inventory_match`.
8. Never allows VERIFIED if tree comparison was skipped when trees are expected.

Tests added:
- one missing expected tree → rejected
- one extra tree → rejected
- one incorrect tree SHA → rejected
- one invalid tree type → rejected
- valid 28-tree inventory → passes

---

## 4. Defect R-10 — ZIP Tests Invoke Production Logic

### Root Cause

V3 tests `test_zip_436_entries_fail`, `test_zip_438_entries_fail`,
`test_extra_path_in_both_manifests_fail`, `test_missing_path_in_one_manifest_fail`,
`test_payload_sha_mismatch_fail` only constructed malformed ZIP fixtures and
asserted properties about those fixtures. They did not call the verifier or the
actual ZIP validation function.

### Correction

Extracted reusable production function `verify_zip_payload(zip_bytes,
expected_total, expected_payload, expected_manifests,
sha256_manifest, zip_manifest)` that performs the full ZIP central-directory
verification (entry counts, path hygiene, testzip, manifest path-set equality,
manifest-vs-payload equality, every payload entry vs both manifests).

All five ZIP negative tests now invoke `verify_zip_payload(...)` and assert:
- failure status (`ok is False`)
- non-zero failures
- relevant diagnostic

A valid synthetic fixture (1 payload + 2 manifests = 3 entries) is accepted by
the same function (`ok is True`, no failures). Fixture-construction assertions
that do not call the production function are excluded from claimed verifier
coverage.

Test count documentation updated to the actual executed count: 70 tests.

---

## 5. Defect R-11 — D1 Inventory Comparator Exercised

### Root Cause

V3 `test_d1_inventory_structure_matches` only opened the JSON and validated
counts/fields. It did not test the actual verifier's comparison of D1
tree/blob inventories.

### Correction

The production inventory comparator `compare_inventories(...)` is tested against
the real D1 expected inventory (`V3_1_3_1_EXPECTED_INVENTORY_C17.json`, 444
blobs + 28 trees):
- exact expected paths, blob sizes, blob SHAs, tree paths, tree SHAs
- missing and unexpected blob paths
- missing and unexpected tree paths
- incorrect blob SHA
- incorrect tree SHA
- incorrect sizes
- invalid types
- malformed tree entries

Fixture metadata validation (counts/fields) is separated from verifier behavior
tests (production comparator).

---

## 6. Defect R-12 — Git Blob SHA-1 for Every Raw-Downloaded File

### Root Cause

V3 compared expected Git blob SHAs to recursive tree entries, but raw-file
fetch-back computed SHA-256 and size without independently recomputing Git blob
SHA-1 for each downloaded file. `fetch_blob_by_sha()` was only called for ZIP
files. D2 (no ZIP) had no Git Data API blob cross-check.

### Correction

For every raw-downloaded expected file:
1. Download bytes from immutable raw URL pinned to target commit.
2. Compute SHA-256.
3. Compute size.
4. Compute Git blob SHA-1: `SHA1(b"blob " + str(len(data)).encode() + b"\0" + data)`.
5. Compare all three values to the independent expected inventory.
6. Fail on any mismatch.

Manifest and sidecar are included (not skipped).

For Git Data API blob calls:
- require response SHA to equal expected blob SHA
- require base64 encoding; reject malformed base64
- verify decoded size; require size field
- compute Git blob SHA-1 independently
- compute SHA-256 separately
- reject mismatches

Tests added for malformed base64, missing/wrong size, incorrect response SHA,
and contents that do not hash to the requested blob SHA.

Git blob SHA-1 is distinguished from SHA-256 throughout.

---

## 7. Defect R-13 — D2 Manifest and Sidecar Raw Fetch-Back

### Root Cause

V3 per-file section skipped `V3_1_3_1_CORRECTED_ARTIFACT_MANIFEST.json` and its
`.sha256` sidecar (two of eight files in D2 inventory).

### Correction

Both files are now fetched using raw URLs pinned to the target commit. Each is
verified against its expected inventory SHA-256, size and Git blob SHA-1. Sidecar
content is verified to match SHA-256 of manifest bytes. Manifest contents are
verified to match the other six files. Their bytes are not skipped merely
because they are the outer manifest and sidecar. The expected inventory is the
external trust anchor for those two files.

D2 proves all eight files were independently fetched and verified.

---

## 8. Defect R-14 — Invalid Tree Entry Types Rejected

### Root Cause

V3 `build_package_inventory()` handled entries whose type was `blob` or `tree`.
Other types could be silently omitted.

### Correction

- Reject unexpected entry types under the package directory.
- Reject missing path, missing SHA, invalid SHA format, duplicate path.
- Treat Git submodule `commit` type explicitly; it is tracked, never silently ignored.
- Reject malformed recursive tree response structure.

Negative tests added for unknown types and malformed entries.

---

## 9. Defect R-15 — Explicit Final VERIFIED Condition

### Root Cause

V3 stage flags (`tree_fetch_ok`, `per_file_verified`, `zip_payload_verified`,
`inventory_match` and blob verification flags) were established, but not all
were required for VERIFIED. A stage could silently remain `False` or
`NOT VERIFIED` while the final result was VERIFIED.

### Correction

The final VERIFIED condition is now explicit. VERIFIED requires all applicable
mandatory stages to be True:
- immutable target commit verified
- expected parent verified when requested
- main ancestry verified when requested
- recursive tree exists and `truncated=false`
- blob inventory complete and exact
- tree inventory complete and exact where expected
- every expected raw file fetched and verified
- Git blob SHA-1 independently verified for every downloaded raw file
- required ZIP checks passed when target package contains ZIP
- manifest and sidecar verified
- no failures
- no unverified mandatory stage

For a package with no ZIP (D2), ZIP validation is marked `NOT APPLICABLE`, but
all eight package files must still be raw fetched and verified. No fictitious ZIP
is required for D2.

---

## 10. Test Results

Command: `py -m pytest test_fetchback_immutable_commit_v4.py -v`

| Metric | Value |
|--------|-------|
| Tests collected | 70 |
| Tests passed | 70 |
| Tests failed | 0 |
| Exit code | 0 |
| Results file | `test_results_v4.xml` (JUnit XML) |
| Stdout | `test_stdout_v4.txt` |
| Stderr | `test_stderr_v4.txt` |

Every test counted as a verifier test invokes the actual production validation
logic and asserts the resulting status. The 39 V3 scenarios are preserved where
correct; new adversarial scenarios cover R-09 through R-15.

---

## 11. Governance Invariants (unchanged)

- `STOP = ACTIVE`; `Research Status = PAUSED`; `can_run_confirmatory = NOT ALLOW`
- `G-02 = BLOCKED BY OWNER`; `H-09 = BLOCKED BY OWNER`; `owner_approval = false`
- `F-M02 = OWNER DECISION REQUIRED`; `D9 = NOT VERIFIED`
- No confirmatory research; no protected holdout access; no real/paper orders; no production changes.

---

## 12. Residual Notes

- External auditor approval of F-F03-01 is **OUTSTANDING**; not claimed.
- `F-M02 = OWNER DECISION REQUIRED`; `D9 = NOT VERIFIED` — unchanged by this remediation.
- This remediation does **not** claim F-F03-01 fully closed or D9 VERIFIED.
- Independent external audit remains required.
- Live E2E: NOT VERIFIED due to GitHub API rate limit (11 core requests
  remaining); exact HTTP response preserved in `live_e2e_attempt_v4.log`.
