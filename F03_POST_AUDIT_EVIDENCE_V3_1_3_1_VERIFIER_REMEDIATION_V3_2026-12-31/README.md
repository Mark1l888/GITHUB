# HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 — Verifier Remediation V3

**Repository:** https://github.com/Mark1l888/GITHUB  
**Branch:** `main`  
**Package directory:** `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V3_2026-12-31/`  
**Date:** 2026-12-31  
**Status:** Additive-only corrective publication (NOT a new Candidate or evidence release)

---

## Purpose

This corrective package addresses defects A–G discovered in the V2 immutable-commit
fetch-back verifier (`fetchback_verify_immutable_commit_v2.py`). It is published
**additively** in a new directory. It does **not** modify, delete, rename, or
replace any existing file, including the V2 corrective package.

## Defects Corrected

| Defect | Title | Severity | Correction |
|--------|-------|----------|------------|
| A | Tree entries without `size` mishandled | High | Blobs and trees handled separately. Blobs require sha+size+path. Trees require sha+type+path (no `size` required). |
| B | Expected inventory not mandatory for PASS | Critical | Full VERIFIED/PASS requires valid expected inventory. Without it → NOT VERIFIED or PARTIAL, non-zero exit. `--allow-partial` for diagnostics only (never PASS). |
| C | Inventory metadata not bound to commit/package | Critical | Validates `repository`, `package_directory`, `target_commit` match CLI args. Each file requires `size_bytes`, `sha256`, `git_blob_sha` (not null). `target_commit` must be full 40-char SHA, not `pending`. |
| D | Inventories mixed across commit snapshots | High | Two separate expected inventories: D1 (c17c0fa, 444 blobs + 28 trees) and D2 (3c1eda5, 8 files). Never mixed. |
| E | Git Data API blob SHA not verified | High | `fetch_blob_by_sha()` verifies response `sha` == expected, encoding=base64, size matches, independent git blob SHA-1 computation matches, SHA-256 computed separately. |
| F | ZIP entry count not enforced | High | Constants EXPECTED_TOTAL=437, EXPECTED_PAYLOAD=435, EXPECTED_MANIFESTS=2. Verifies exact counts, no duplicates, no traversal/absolute/drive/UNC paths, testzip(), both manifests vs payload, every entry vs both manifests. |
| G | Test count documentation inconsistent | High | Test count in documentation matches actual executed tests (39 tests). |

## What This Package Contains

| File | Purpose |
|------|---------|
| `README.md` | This overview |
| `V3_1_3_1_VERIFIER_REMEDIATION_REPORT.md` | Full remediation report (root cause, corrections, evidence) |
| `V3_1_3_1_VERIFIER_REMEDIATION_FINDINGS.md` | Finding-by-finding defect inventory and remediation status |
| `V3_1_3_1_EXPECTED_INVENTORY_C17.json` | D1 expected inventory: commit c17c0fa, 444 blobs + 28 trees |
| `V3_1_3_1_EXPECTED_INVENTORY_V2_PACKAGE.json` | D2 expected inventory: commit 3c1eda5, 8 files |
| `fetchback_verify_immutable_commit_v3.py` | Remediated immutable-commit fetch-back verifier V3 |
| `test_fetchback_immutable_commit_v3.py` | Deterministic unit tests for V3 verifier (39 tests) |
| `test_results_v3.xml` | JUnit XML results from `py -m pytest test_fetchback_immutable_commit_v3.py -v` |
| `V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json` | SHA-256 manifest for all package files (except manifest + sidecar) |
| `V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json.sha256` | SHA-256 sidecar for the manifest |

## Immutable Artifact Note

No report in this package embeds its own commit SHA. The pre-publication HEAD
is `3c1eda5717ea10deeb07b60baac09635eab08327`; the new commit SHA is recorded
only in the final publication message after push.

## Verification Method

D1 inventory obtained independently from local Git object database using
`git show <commit>:<path>` and `git ls-tree -r -t`, with SHA-256 and git blob
SHA-1 independently computed from raw bytes. Verified against GitHub Data API
recursive tree and immutable raw URLs.

D2 inventory obtained from local Git object database at commit 3c1eda5, including
all 8 files (manifest and sidecar included).

## Test Results

- **39 tests** executed via `py -m pytest test_fetchback_immutable_commit_v3.py -v`
- **39 passed, 0 failed**
- Exit code: 0
- Full results in `test_results_v3.xml` (JUnit XML)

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
