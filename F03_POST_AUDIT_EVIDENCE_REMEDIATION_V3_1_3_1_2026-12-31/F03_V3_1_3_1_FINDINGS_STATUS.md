# F03 V3.1.3.1 Finding-by-Finding Status

**Package:** `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31`
**Date:** 2026-12-31

---

## Status Definitions

| Status | Meaning |
|---|---|
| `CLOSED — VERIFIED` | Defect fully corrected and independently verified from bytes |
| `PARTIALLY CLOSED` | Partially corrected; residual work remains |
| `OPEN` | Not corrected; known issue persists |
| `OWNER DECISION REQUIRED` | Blocked on owner decision (governance) |
| `NOT REPRODUCED` | Previously reported but not independently reproduced in this cycle |
| `NOT TESTED` | Not tested in this cycle |

---

## ZIP Identity History (D-02)

The following table distinguishes three identities and never silently replaces a
historical value. Each historical identity is explicitly labelled historical /
superseded.

| Identity | Label | Commit | ZIP SHA-256 | ZIP Size | Source |
|---|---|---|---|---|---|
| V3.1.2 | Historical / superseded | `007bf69634cf7f9798603d1103a2ce32a7e2d83a` | superseded by V3.1.3 | superseded by V3.1.3 | V3.1.2 baseline |
| V3.1.3 | Historical / superseded | `9e358334cc2a176187fa178778c02bfe60f257e1` (package) | `1267a3ebad207c30a6b0aee566eed4352a487e9bbd16e887a2da27f42f6721d4` | 1,708,138 bytes | Detached sidecar + git blob |
| V3.1.3.1 | Current | See package commit (external) | See detached sidecar (external) | See detached sidecar (external) | `F03_V3_1_3_1_FINAL_RECONCILED.zip.sha256` |

**Notes:**
- The V3.1.3.1 current ZIP identity is **not embedded** in this in-archive document
  (C-05 — no self-referential archive identity). It is anchored externally by the
  detached sidecar and the external publication report.
- Stale V3.1.3 findings-status values C-02 (`f647114e...` / 1,698,590 bytes) and
  A-07 (`d7137342...` / 1,708,112 bytes) neither identify the published V3.1.3 ZIP
  nor the V3.1.3.1 ZIP. They are corrected above and the stale values are removed
  from current-state claims.

---

## D-01 through D-06 (V3.1.3.1 Documentation / Packaging Defects)

| Finding | V3.1.3 Status | V3.1.3.1 Status | Evidence | Notes |
|---|---|---|---|---|
| D-01 Incorrect payload and ZIP entry counts (432/434 used as current) | Obsolete 432/434 in current claims | **CLOSED — VERIFIED** | Actual archive: 435 payload / 2 manifests / 437 total; both manifests list identical 435 payload paths | Historical 432/434 retained only where labelled historical |
| D-02 Incorrect ZIP identities in Findings Status | C-02 `f647114e...`/1,698,590; A-07 `d7137342...`/1,708,112 | **CLOSED — VERIFIED** | Three identities distinguished above; V3.1.3 historical `1267a3eb...`/1,708,138 labelled historical/superseded | Stale values removed from current-state claims |
| D-03 Publication Report still says pending | `Prepared locally (pending GitHub publication and fetch-back verification)` | **CLOSED — VERIFIED** | External publication report uses exact status wording; reflects actual two-stage publication | Does not claim independent external audit |
| D-04 Incorrect final commit identity in FINAL_REPORT | `a1104b4...` (verification scripts commit) labelled final | **CLOSED — VERIFIED** | Package commit, verification scripts commit, final report commit, current main, and parents distinguished | No intermediate commit labelled final main; no self-referential commit identity |
| D-05 Fetch-back script pinned to wrong Git state | V3.1.3 defect (historical/superseded): `COMMIT_SHA = "9e35833"` abbreviated; fetches `/commits/main` | **CLOSED — VERIFIED** | New verifier requires full `--target-commit` SHA; fetches exact immutable commit; rejects abbreviated SHAs | Reproducible test against V3.1.3.1 package commit after later report-only commit |
| D-06 Sidecar size discrepancy | FINAL_REPORT said 99 bytes | **CLOSED — VERIFIED** | Actual V3.1.3 sidecar Git blob is 98 bytes; all sizes recalculated from final bytes | V3.1.3.1 sidecar size recalculated from final bytes |

---

## A-01 through A-14 (Post-Audit Findings — Carried Forward from V3.1.2)

| Finding | V3.1.1 Status | V3.1.2 Status | V3.1.3 Status | V3.1.3.1 Status | Evidence |
|---|---|---|---|---|---|
| A-01 Adversarial validator | VERIFIED | CLOSED — VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | 22/22 adversarial tests pass |
| A-02 P-07 clean workspace | VERIFIED | CLOSED — VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | Workspace contamination checks pass |
| A-03 V1/V2 reconciliation | VERIFIED | CLOSED — VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | Byte-level comparison confirmed |
| A-04 Dependency re-pinning | VERIFIED | CLOSED — VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | Dependencies pinned; hashes verified |
| A-05 Candidate regression | VERIFIED | CLOSED — VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | 661 collected, 658 passed, 3 skipped (historical) |
| A-06 Portability / GIT_EXE | VERIFIED | CLOSED — VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | Windows-only; no Linux claims |
| A-07 Byte provenance | VERIFIED (stale) | CLOSED — VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | ZIP identity corrected above; V3.1.3 historical `1267a3eb...`/1,708,138 |
| A-08 P-11 semantics | VERIFIED | CLOSED — VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | Behavioural kill accurately reflected |
| A-09 Byte identity | VERIFIED | CLOSED — VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | Candidate/Evidence ZIPs byte-identical to source |
| A-10 Owner decision doc | VERIFIED | CLOSED — VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | `F03_OWNER_DECISION_REQUIRED.md` present |
| A-12 PowerShell wording | VERIFIED | CLOSED — VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | Python-level vs PS runtime distinction maintained |
| A-13 F-M02 owner decision | OWNER DECISION REQUIRED | OWNER DECISION REQUIRED | OWNER DECISION REQUIRED | **OWNER DECISION REQUIRED** | Owner decision pending |
| A-14 Regression consistency | VERIFIED | CLOSED — VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | Log/JUnit/inventory internal consistency verified |

---

## P-ID Mutation Taxonomy (Preserved)

| PID | Variant | Status | Behavioural Signature |
|---|---|---|---|
| P-01 | baseline | VALID_KILL | Test fails when mutation applied |
| P-02 | baseline | VALID_KILL | Test fails when mutation applied |
| P-03 | baseline | VALID_KILL | Test fails when mutation applied |
| P-04 | baseline | VALID_KILL | Test fails when mutation applied |
| P-05 | baseline | VALID_KILL | Test fails when mutation applied |
| P-06 | baseline | VALID_KILL | Test fails when mutation applied |
| P-07 | python_launcher_hash | VALID_KILL | Launcher hash check disabled → test fails |
| P-07 | ps_launcher_file_hash | VALID_KILL | Launcher file hash check disabled → test fails |
| P-11 | baseline | VALID_KILL | `DID NOT RAISE BootstrapTrustError` — error type changed |

**Note:** P-07 PowerShell runtime test `NOT_EXECUTED` / `NOT_VERIFIED`. Python file-hash
check `EXECUTED_AND_VERIFIED`. Preserve the distinction between Python-level P-07
checks and an actual PowerShell runtime test.

---

## Governance Findings (Unchanged)

| Finding | Status | Evidence |
|---|---|---|
| G-02 | BLOCKED BY OWNER | `user_data/autonomous_stop.txt` = STOP |
| H-09 | BLOCKED BY OWNER | Holdout access denied |
| F-M02 | OWNER DECISION REQUIRED | Option A/B not selected |
| D9 | NOT VERIFIED | Confirmatory research not authorized |
| can_run_confirmatory | NOT ALLOW | Governance constraint |

---

## Summary

| Category | Total | CLOSED — VERIFIED | OWNER DECISION REQUIRED | NOT TESTED |
|---|---|---|---|---|
| D-01 to D-06 (V3.1.3.1 packaging) | 6 | 6 | 0 | 0 |
| A-01 to A-14 (post-audit) | 14 | 13 | 1 (A-13) | 0 |
| P-ID mutations | 9 | 9 | 0 | 0 |
| Governance | 5 | 0 | 3 | 2 |

All correctable technical defects from V3.1.3 are **CLOSED — VERIFIED** in V3.1.3.1.
Governance-blocked items remain **OWNER DECISION REQUIRED** or **NOT TESTED** per
constraints. External independent D9 audit remains outstanding.

---

*End of findings status.*
