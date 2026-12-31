# HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 — Verifier Remediation V4

**Repository:** https://github.com/Mark1l888/GITHUB  
**Branch:** `main`  
**Package directory:** `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V4_2026-12-31/`  
**Date:** 2026-12-31  
**Status:** Additive-only corrective publication (NOT a new Candidate or evidence release)

---

## Purpose

This corrective package addresses defects **R-09 through R-15** discovered in the
V3 immutable-commit fetch-back verifier
(`fetchback_verify_immutable_commit_v3.py`). It is published **additively** in a
new directory. It does **not** modify, delete, rename, or replace any existing
file, including the V3 corrective package.

The goal is not to increase the number of PASS results, but to ensure
trustworthy verification: fail-closed semantics, mandatory inventory binding,
tree inventory comparison, production-backed ZIP tests, Git blob SHA-1 for every
raw-downloaded file, manifest/sidecar raw fetch-back, strict tree entry types,
and an explicit final VERIFIED condition.

---

## Defects Corrected (R-09 through R-15)

| Defect | Title | Severity | Correction |
|--------|-------|----------|------------|
| R-09 | D1 tree inventory not compared by verifier | High | `compare_inventories()` now validates expected tree structure, compares exact tree path sets, rejects missing/unexpected tree paths, incorrect tree SHA and invalid tree type, folds tree comparison into `inventory_match`, and never allows VERIFIED if tree comparison was skipped. |
| R-10 | ZIP tests are fixture tests, not verifier tests | High | Extracted reusable production function `verify_zip_payload(...)`. All five ZIP negative tests invoke it and assert real failure status/diagnostic. One valid synthetic fixture is accepted by the same function. Fixture-only assertions are excluded from verifier coverage. |
| R-11 | D1 inventory test does not execute comparison | High | Production inventory comparator exercised against the real D1 inventory (444 blobs + 28 trees): exact paths, blob sizes, blob SHAs, tree paths, tree SHAs; plus missing/unexpected blob & tree paths, incorrect blob & tree SHA, incorrect sizes, invalid types, malformed tree entries. |
| R-12 | Git blob SHA verification incomplete | High | Every raw-downloaded expected file: download bytes from raw URL pinned to commit; compute SHA-256, size, and Git blob SHA-1 `SHA1(b"blob " + len + NUL + data)`; compare all three to the independent expected inventory; fail on any mismatch. Git Data API blob calls: require response sha == expected, base64 encoding (reject malformed), require+verify size field, independent git blob SHA-1, separate SHA-256, reject mismatches. |
| R-13 | D2 skips manifest and sidecar raw fetch-back | High | Manifest (`V3_1_3_1_CORRECTED_ARTIFACT_MANIFEST.json`) and sidecar are fetched via raw URLs pinned to the target commit; each verified against expected SHA-256, size and Git blob SHA-1; sidecar content == SHA-256 of manifest bytes; manifest contents match the other files. Not skipped merely because they are the outer manifest/sidecar. |
| R-14 | Invalid tree entry types silently ignored | High | `build_package_inventory()` rejects unexpected entry types under the package directory; rejects missing path, missing SHA, invalid SHA format, duplicate path; treats Git submodule `commit` type explicitly (tracked, never silently ignored); rejects malformed recursive tree response structure. |
| R-15 | Verification stage completion not explicit | High | Final VERIFIED requires every applicable mandatory stage to be True: target commit, parent (when requested), main ancestry (when requested), recursive tree exists & truncated=false, blob inventory exact, tree inventory exact (where expected), every expected raw file fetched & verified, Git blob SHA-1 independently verified for every downloaded raw file, ZIP checks passed (when package contains ZIP; NOT APPLICABLE for D2 which has no ZIP), manifest & sidecar verified, no failures, no unverified mandatory stage. |

---

## What This Package Contains

| File | Purpose |
|------|---------|
| `README.md` | This overview |
| `V4_REMEDIATION_REPORT.md` | Full remediation report (root cause, corrections, evidence) |
| `V4_FINDINGS.md` | Finding-by-finding defect inventory and remediation status |
| `fetchback_verify_immutable_commit_v4.py` | Remediated immutable-commit fetch-back verifier V4 |
| `test_fetchback_immutable_commit_v4.py` | Deterministic unit tests for V4 verifier (70 tests) |
| `test_results_v4.xml` | JUnit XML results from `py -m pytest test_fetchback_immutable_commit_v4.py -v` |
| `test_stdout_v4.txt` | Actual test stdout |
| `test_stderr_v4.txt` | Actual test stderr |
| `live_e2e_attempt_v4.log` | Live E2E attempt log (E2E-A / E2E-B) |
| `V3_1_3_1_EXPECTED_INVENTORY_C17.json` | D1 expected inventory copy: commit c17c0fa, 444 blobs + 28 trees (provenance: V3) |
| `V3_1_3_1_EXPECTED_INVENTORY_V2_PACKAGE.json` | D2 expected inventory copy: commit 3c1eda5, 8 files (provenance: V3) |
| `V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json` | SHA-256 manifest for all package files (except manifest + sidecar) |
| `V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json.sha256` | SHA-256 sidecar for the manifest |

**Inventory provenance:** The D1 and D2 expected inventories are exact copies of
the independently-established V3 inventories, which were obtained from the local
Git object database using `git show <commit>:<path>` and `git ls-tree -r -t`,
with SHA-256 and git blob SHA-1 independently computed from raw bytes, and
verified against the GitHub Data API recursive tree and immutable raw URLs. They
are bound to their exact commits and package directories and are not mixed.

---

## Immutable Artifact Note

No report in this package embeds its own commit SHA. The pre-publication HEAD is
`4d0ca6469a692b7d1f825cd4c38e498afddd9af6`; the new commit SHA is recorded
only in the final publication message (and the post-publication addendum) after
push.

---

## Verification Method

D1 inventory obtained independently from local Git object database using
`git show <commit>:<path>` and `git ls-tree -r -t`, with SHA-256 and git blob
SHA-1 independently computed from raw bytes. Verified against GitHub Data API
recursive tree and immutable raw URLs. D2 inventory obtained from local Git
object database at commit 3c1eda5, including all 8 files (manifest and sidecar
included).

---

## Test Results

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
logic (`verify_zip_payload`, `compare_inventories`, `verify_raw_file`,
`fetch_blob_by_sha`, `build_package_inventory`, `run_verification`, ...) and
asserts the resulting status. The five ZIP tests now exercise `verify_zip_payload`
rather than merely asserting fixture properties.

---

## Live E2E

See `live_e2e_attempt_v4.log`. The GitHub API was rate-limited for the local
OpenCode session (11 core requests remaining), so full live E2E (E2E-A requires
~446 API calls) could not be completed. E2E status is recorded honestly as NOT
VERIFIED with the exact HTTP response preserved. Live E2E is NOT substituted
with mocks.

---

## Governance Invariants (unchanged)

- `STOP = ACTIVE`; `Research Status = PAUSED`; `can_run_confirmatory = NOT ALLOW`
- `G-02 = BLOCKED BY OWNER`; `H-09 = BLOCKED BY OWNER`; `owner_approval = false`
- `F-M02 = OWNER DECISION REQUIRED`; `D9 = NOT VERIFIED`
- No confirmatory research, no protected holdout access, no real/paper orders, no production changes.

---

## Disclaimer

This is exploratory research documentation only. No external auditor has
approved F-F03-01. No real, demo, or paper orders are executed. No production
configuration is modified.
