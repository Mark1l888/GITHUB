# HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 — Reconciliation Correction V2

**Repository:** https://github.com/Mark1l888/GITHUB  
**Branch:** `main`  
**Package directory:** `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_RECONCILIATION_CORRECTION_2026-12-31/`  
**Date:** 2026-12-31  
**Status:** Additive-only corrective publication (NOT a new Candidate or evidence release)

---

## Purpose

This corrective package addresses defects R-06, R-07 and R-08 discovered in the
published reconciliation package V3.1.3.1 (commit `e3ebb2f…`,
directory `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_PUBLICATION_RECONCILIATION_2026-12-31/`).

It is published **additively** in a new directory. It does **not** modify,
delete, rename, or replace any existing file, including the reconciliation
package V1 and its artifacts.

---

## Corrected defects

| Finding | Title | Severity | Correction |
|---|---|---|---|
| R-06 | Stale SHA-256 manifest entry for `V3_1_3_1_RECURSIVE_TREE_DIFF.json` | High | Corrected manifest entry: size 360436 bytes, SHA-256 `59db972a…`, Git blob SHA `fd1cf0a0…` |
| R-07 | Manifest sidecar checksum mismatch; wrong blob SHA attribution in prior report | High | Sidecar recomputed from final manifest bytes; blob SHA attribution corrected (`15fa751c…` is the manifest blob, `2068e374…` is a `__pycache__` `.pyc`) |
| R-08 | Incomplete recursive inventory validation in fetch-back verifier | High | New verifier `fetchback_verify_immutable_commit_v2.py` with `truncated` check, full inventory comparison, per-file SHA-256 verification, and 15 adversarial unit tests |

---

## What this package contains

| File | Purpose |
|---|---|
| `README.md` | This overview |
| `V3_1_3_1_RECONCILIATION_CORRECTION_REPORT.md` | Full corrective report (R-06, R-07, R-08 root cause, correction, evidence) |
| `V3_1_3_1_CORRECTION_FINDINGS.md` | Finding-by-finding defect inventory and remediation status |
| `V3_1_3_1_CORRECTED_EXTERNAL_INVENTORY.json` | Machine-readable external inventory of all package files (paths, sizes, SHA-256, Git blob SHAs) |
| `V3_1_3_1_CORRECTED_ARTIFACT_MANIFEST.json` | SHA-256 manifest for all package files except itself and its sidecar |
| `V3_1_3_1_CORRECTED_ARTIFACT_MANIFEST.json.sha256` | SHA-256 sidecar for the manifest |
| `fetchback_verify_immutable_commit_v2.py` | Corrected immutable-commit fetch-back verifier (R-08 fix) |
| `test_fetchback_immutable_commit_v2.py` | Deterministic unit tests for the V2 verifier (15 tests) |

---

## Immutable artifact note

No report in this package embeds its own commit SHA. The pre-publication HEAD
is `e3ebb2fd58b2cee7b72afee62697a1fdc30cde47`; the new commit SHA is recorded
only in the final publication message after push.

---

## Verification labels used

- `VERIFIED_FROM_GITHUB` — confirmed against GitHub bytes / Git Data API
- `VERIFIED_FROM_BYTES` — confirmed from local inspected bytes
- `VERIFIED_FROM_TEST_EXECUTION` — confirmed by unit test execution
- `NOT_TESTED` — not yet tested
- `OWNER DECISION REQUIRED` — requires owner decision
- `EXTERNAL AUDIT OUTSTANDING` — external auditor has not approved

---

## Governance invariants (unchanged)

- `STOP = ACTIVE`; `Research Status = PAUSED`; `can_run_confirmatory = NOT ALLOW`
- `G-02 = BLOCKED BY OWNER`; `H-09 = BLOCKED BY OWNER`; `owner_approval = false`
- `F-M02 = OWNER DECISION REQUIRED`; `D9 = NOT VERIFIED`
- No confirmatory research, no protected holdout access, no real/paper orders, no production changes.

---

## Disclaimer

This is exploratory research documentation only. No external auditor has
approved F-F03-01. No real, demo, or paper orders are executed. No production
configuration is modified.