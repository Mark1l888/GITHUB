# HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 — Post-Publication Reconciliation Package

**Repository:** https://github.com/Mark1l888/GITHUB  
**Branch:** `main`  
**Package directory:** `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_PUBLICATION_RECONCILIATION_2026-12-31/`  
**Date:** 2026-12-31  
**Status:** Additive-only publication reconciliation (NOT a new Candidate or evidence release)

---

## Purpose

This package performs a post-publication reconciliation of the HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 release. It corrects publication-history documentation, recursive Git tree statistics, and the immutable fetch-back verification methodology. It is published **additively** relative to the current `main` snapshot and does **not** modify, delete, rename, or replace any existing V1–V3.1.3.1 artifact.

The underlying V3.1.3.1 ZIP archive is preserved byte-for-byte and is **not** rebuilt or modified.

## What this package contains

| File | Purpose |
|---|---|
| `V3_1_3_1_CORRECTED_COMMIT_HISTORY.md` | Corrected commit roles, parents, and publication chronology (Finding R-01) |
| `V3_1_3_1_PUBLICATION_RECONCILIATION_REPORT.md` | Full reconciliation report (R-01 … R-05) |
| `V3_1_3_1_RECONCILIATION_FINDINGS.md` | Finding-by-finding defect inventory and remediation status |
| `V3_1_3_1_RECURSIVE_TREE_DIFF.json` | Machine-readable complete recursive Git tree comparison (R-02) |
| `fetchback_verify_immutable_commit.py` | Corrected immutable-commit fetch-back verifier (R-03, R-04) |
| `test_fetchback_immutable_commit.py` | Deterministic unit tests for immutable commit pinning (R-03 tests) |
| `V3_1_3_1_RECONCILIATION_MANIFEST.json` | SHA-256 sidecar manifest for the new reconciliation artifacts |
| `V3_1_3_1_RECONCILIATION_MANIFEST.json.sha256` | SHA-256 sidecar for the manifest |

## Verified V3.1.3.1 ZIP identity (preserved, unchanged)

- **Archive:** `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31/F03_V3_1_3_1_FINAL_RECONCILED.zip`
- **SHA-256:** `8e8d50a28631550a5140efb2e5dfe7f07fb8541270fd1d7c2dfb8c7cc871ae6b`
- **Size:** 1,718,025 bytes
- **Git blob SHA:** `0ed9f96b3ebf1259fc7fe31ae9223c8f688cc43c`
- **Sidecar Git blob SHA:** `3086ddb0b4c7b4ecf42e59231e37f423d226b171` (sidecar size: 100 bytes)
- **Structure:** 435 payload entries + 2 manifests = 437 total entries
- **Status:** PRESERVED byte-for-byte; not rebuilt or modified by this reconciliation

## Corrected commit history (summary)

| Role | Commit SHA | Parent | Description |
|---|---|---|---|
| V3.1.3 baseline | `3b805a62048fde6337b7b4adbc4774358a5ff980` | — | Pre-existing baseline |
| **Initial package publication** | `ffca312510ec05ad0c9dba1b1fd2c219d54e037a` | `3b805a6…` | Added 449 files (incl. 5 accidental `__pycache__`) |
| **Cleanup** | `c17c0fad150a9ed92574c54d2352c93783bbf9c2` | `ffca312…` | Deleted 5 `__pycache__` files |
| External reports | `c1e6cfdf1bafd0d70cc7ae4c20530bc4067a2808` | `c17c0fa…` | Added publication report + final report |
| Adversarial verifier fix | `1e174a13a14f6271b472cbec67d5d2d34a9116c3` | `c1e6cfd…` | Modified `adversarial_docs_v313_1.py` |
| Current main (task start / pre-publication) | `1e174a13a14f6271b472cbec67d5d2d34a9116c3` | `c1e6cfd…` | Snapshot observed before this reconciliation |

## Recursive tree statistics (complete recursive snapshots)

| Snapshot | Blob count |
|---|---:|
| V3.1.3 baseline `3b805a6…` | 3,537 |
| Initial package `ffca312…` | 3,986 |
| Cleanup snapshot `c17c0fa…` | 3,981 |
| External report snapshot `c1e6cfd…` | 3,983 |
| Current main `1e174a1…` | 3,983 |

**Net baseline → current main:** 446 additions, 0 modifications, 0 deletions, 0 renames; all additions confined to the newly introduced V3.1.3.1 directory.

## Governance invariants (unchanged)

- `STOP = ACTIVE`; `Research Status = PAUSED`; `can_run_confirmatory = NOT ALLOW`
- `G-02 = BLOCKED BY OWNER`; `H-09 = BLOCKED BY OWNER`; `owner_approval = false`
- `F-M02 = OWNER DECISION REQUIRED`; `D9 = NOT VERIFIED`
- No confirmatory research, no protected holdout access, no real/paper orders, no production changes.

## Verification labels used

- `VERIFIED_FROM_GITHUB` — confirmed against GitHub bytes / Git Data API
- `VERIFIED_FROM_BYTES` — confirmed from local inspected bytes
- `VERIFIED_FROM_TEST_EXECUTION` — confirmed by test execution
- `NOT_TESTED` — not yet tested
- `OWNER DECISION REQUIRED` — requires owner decision
- `EXTERNAL AUDIT OUTSTANDING` — external auditor has not approved

## Disclaimer

This is exploratory research documentation only. No external auditor has approved F-F03-01. No real, demo, or paper orders are executed. No production configuration is modified.
