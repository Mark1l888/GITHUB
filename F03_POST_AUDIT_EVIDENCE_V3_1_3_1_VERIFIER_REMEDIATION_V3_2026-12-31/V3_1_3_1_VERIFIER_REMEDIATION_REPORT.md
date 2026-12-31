# F-F03-01 V3.1.3.1 — Verifier Remediation Report (Defects A–G)

**Repository:** https://github.com/Mark1l888/GITHUB  
**Branch:** `main`  
**Pre-publication HEAD:** `3c1eda5717ea10deeb07b60baac09635eab08327`  
**Package directory:** `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V3_2026-12-31/`  
**Date:** 2026-12-31  
**Status:** Additive-only corrective publication (NOT a new Candidate or evidence release)

---

## 1. Mission and Scope

This report documents the adversarial remediation of defects A–G discovered in
the V2 immutable-commit fetch-back verifier. The goal is not to increase the
number of PASS results, but to ensure trustworthy verification: fail-closed
semantics, mandatory inventory binding, correct tree entry handling, Git blob
SHA verification, and exact ZIP entry count enforcement.

The correction is published additively in a new directory and does **not**
modify, delete, rename, or replace any existing file.

---

## 2. Pre-publication State (Evidence)

| Item | Value |
|------|-------|
| Repository | `Mark1l888/GITHUB` |
| Branch | `main` |
| Pre-publication HEAD | `3c1eda5717ea10deeb07b60baac09635eab08327` |
| HEAD parent | `e3ebb2fd58b2cee7b72afee62697a1fdc30cde47` |
| V2 package directory | `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_RECONCILIATION_CORRECTION_2026-12-31/` |
| V2 verifier | `fetchback_verify_immutable_commit_v2.py` (19 tests) |
| V2 test result | 19 passed, 1 warning (per published report) |

---

## 3. Defect A — Tree Entry Handling (Wrong Size Requirement)

### Root Cause

`build_package_inventory()` and `run_verification()` in V2 required `size` on
all tree entries, including directory entries. The GitHub Data API does not
provide `size` for tree entries. This caused normal tree entries to be
misclassified as defective, and a truncated tree could be mistaken for complete.

For immutable commit `c17c0fad150a9ed92574c54d2352c93783bbf9c2` and package
directory `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31`, the real
GitHub recursive tree contains:
- 444 blob entries (all with `size`)
- 28 tree entries (all **without** `size`)
- `truncated = false`

### Correction

1. For `type=blob`: require valid full blob SHA, valid size, valid path.
2. For `type=tree`: require valid tree SHA, valid type, valid path. Do **not**
   require `size`.
3. Separately preserve blob inventory and tree/directory inventory.
4. When comparing against expected inventory, consider only blob entries, but
   when checking recursive tree structure, do not skip tree entries.
5. Added test: 28 tree entries without `size` + 444 blob entries → PASS at
   inventory stage.
6. Added negative test: tree entry with missing SHA or wrong type → FAIL.

---

## 4. Defect B — Expected Inventory Mandatory for Full PASS

### Root Cause

V2 verifier issued a WARN when `expected_inventory` was missing, skipped the
full comparison, but could still end with `PASSED`. This is unacceptable —
absence of independent inventory must not result in PASS.

### Correction

Result semantics changed:
- `VERIFIED` / `PASS`: only if all mandatory checks pass **and** a valid
  expected inventory is present and matches.
- `PARTIAL`: some technical checks passed, but no full independent inventory.
- `NOT VERIFIED`: missing mandatory evidence, API unavailable, or incomplete check.
- `FAIL`: actual mismatch detected.

If expected inventory is absent, empty, malformed, or not bound to the target
commit/package directory:
- No full PASS is issued.
- Non-zero exit code for full verification mode.
- Explicit `NOT VERIFIED` or `PARTIAL` result.
- Never prints `IMMUTABLE COMMIT FETCH-BACK V3 PASSED`.

Added `--allow-partial` flag for diagnostic runs only. Even with this flag,
the result is never called PASS.

Added test: no expected inventory, no other errors → result is NOT VERIFIED /
PARTIAL, non-zero exit, never PASS.

---

## 5. Defect C — Inventory Metadata Binding

### Root Cause

`V3_1_3_1_CORRECTED_EXTERNAL_INVENTORY.json` had `target_commit = "pending"`,
`git_blob_sha = null` for all entries, and `package_directory` pointing to the
correction package. The verifier did not validate that `target_commit`,
`package_directory`, or `repository` matched the CLI arguments, nor that each
file had complete `git_blob_sha`, `size_bytes`, and `sha256`.

### Correction

Mandatory inventory metadata:
- `repository` — must match `--repo`
- `package_directory` — must match `--package-dir`
- `target_commit` — full 40-char SHA, must match `--target-commit`
- `hash_algorithm` — must be present
- `files` — must be present and non-empty

For each blob entry: `size_bytes`, `sha256`, and `git_blob_sha` are mandatory.
`git_blob_sha = null` is not acceptable in full verification mode.

Added tests for: target commit mismatch, package directory mismatch,
repository mismatch, `target_commit=pending`, missing git_blob_sha, incorrect
size, incorrect SHA-256, incorrect Git blob SHA.

---

## 6. Defect D — Separate Inventories for Different Commit Snapshots

### D1: Original Clean V3.1.3.1 Package

| Field | Value |
|-------|-------|
| Target commit | `c17c0fad150a9ed92574c54d2352c93783bbf9c2` |
| Expected parent | `ffca312510ec05ad0c9dba1b1fd2c219d54e037a` |
| Package directory | `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31` |
| Blob count | 444 |
| Tree count | 28 |

Inventory file: `V3_1_3_1_EXPECTED_INVENTORY_C17.json`

Obtained independently from local Git object database at the exact immutable
commit, using `git show <commit>:<path>` and `git ls-tree -r -t`. SHA-256 and
git blob SHA-1 independently computed from raw bytes. All 444 git blob SHAs
verified against stored SHAs (0 mismatches).

### D2: V2 Corrective Package

| Field | Value |
|-------|-------|
| Target commit | `3c1eda5717ea10deeb07b60baac09635eab08327` |
| Expected parent | `e3ebb2fd58b2cee7b72afee62697a1fdc30cde47` |
| Package directory | `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_RECONCILIATION_CORRECTION_2026-12-31` |
| File count | 8 (includes manifest and sidecar) |

Inventory file: `V3_1_3_1_EXPECTED_INVENTORY_V2_PACKAGE.json`

D1 and D2 inventories are **not mixed**. Each is bound to its exact commit and
package directory.

---

## 7. Defect E — Git Data API Blob SHA Verification

### Root Cause

V2 `fetch_blob_by_sha()` fetched and decoded blobs but did not verify that
`response["sha"]` matched the requested blob SHA, did not verify encoding,
size, or independently compute the git blob SHA-1.

### Correction

`fetch_blob_by_sha()` now:
1. Passes expected blob SHA.
2. Fetches Git Data API object.
3. Verifies `response["sha"] == expected_blob_sha`.
4. Verifies encoding is `base64`.
5. Verifies decoded byte size matches API `size` field.
6. Independently computes git blob SHA-1:
   `SHA-1(b"blob " + str(len(data)).encode() + b"\0" + data)`.
7. Verifies computed SHA-1 matches expected SHA.
8. Separately computes SHA-256 of content.
9. Any mismatch → FAIL.

Added negative tests: API returns different `sha`, content doesn't match blob
SHA, size mismatch, invalid base64, wrong object type.

---

## 8. Defect F — ZIP Entry Count and Manifest Verification

### Root Cause

V2 did not enforce the exact ZIP entry count of 437 (435 payload + 2
manifests). It also did not verify that manifest path sets exactly match
actual payload paths, or that missing entries are not silently skipped.

### Correction

Constants: `EXPECTED_TOTAL = 437`, `EXPECTED_PAYLOAD = 435`,
`EXPECTED_MANIFESTS = 2`.

Verification:
1. ZIP contains exactly 437 entries.
2. Payload entries exactly 435.
3. Internal manifests exactly 2.
4. No duplicate paths.
5. No backslashes, absolute paths, drive paths, UNC, or traversal.
6. `zipfile.testzip()` returns `None`.
7. `SHA256_MANIFEST` and `ZIP_MANIFEST` path sets are identical.
8. Path sets exactly match actual payload paths.
9. No extra paths in either manifest.
10. Each payload entry: recompute SHA-256, size, CRC32; verify against both
    manifests.
11. No missing entry is silently skipped via `if sm_entry`.

Added tests: 436 entries → FAIL, 438 entries → FAIL, extra path in both
manifests → FAIL, missing payload path → FAIL, SHA mismatch only in
SHA256_MANIFEST → FAIL, CRC mismatch → FAIL, size mismatch → FAIL.

---

## 9. Defect G — Test Documentation Consistency

### Root Cause

V2 published documents (`V3_1_3_1_RECONCILIATION_CORRECTION_REPORT.md`,
`V3_1_3_1_CORRECTION_FINDINGS.md`) stated 15 tests, but the actual test file
contained 19 test methods. The discrepancy was not resolved.

### Correction

V3 documentation states the actual test count: **39 tests**. The number is
derived from the actual test execution result. Historical V2 documents are **not**
modified; the discrepancy is explained in this new package.

---

## 10. Test Results

Command: `py -m pytest test_fetchback_immutable_commit_v3.py -v`

| Metric | Value |
|--------|-------|
| Tests collected | 39 |
| Tests passed | 39 |
| Tests failed | 0 |
| Exit code | 0 |
| Results file | `test_results_v3.xml` (JUnit XML) |

All 39 test scenarios pass, covering defects A–G and preserving the 19 V2
scenarios where correct.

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
