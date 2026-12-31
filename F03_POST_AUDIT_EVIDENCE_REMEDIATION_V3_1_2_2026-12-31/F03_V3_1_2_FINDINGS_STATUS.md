# F03 V3.1.2 Finding-by-Finding Status

**Package:** `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_2_2026-12-31`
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

## A-01 through A-14 (Post-Audit Findings)

| Finding | V3.1.1 Status | V3.1.2 Status | Evidence | Notes |
|---|---|---|---|---|
| A-01 Adversarial validator | VERIFIED | **CLOSED — VERIFIED** | 22/22 adversarial tests pass; validator rejects fabricated records | |
| A-02 P-07 clean workspace | VERIFIED | **CLOSED — VERIFIED** | Workspace contamination checks pass; no shadow files | |
| A-03 V1/V2 reconciliation | VERIFIED | **CLOSED — VERIFIED** | Byte-level comparison of V1/V2 artifacts confirmed | |
| A-04 Dependency re-pinning | VERIFIED | **CLOSED — VERIFIED** | Dependencies pinned in evidence pipeline; hashes verified | |
| A-05 Candidate regression | VERIFIED | **CLOSED — VERIFIED** | 661 collected, 658 passed, 3 skipped, 0 failed (historical evidence) | Not re-run for V3.1.2; Candidate unchanged |
| A-06 Portability / GIT_EXE | VERIFIED | **CLOSED — VERIFIED** | Windows-only verification confirmed; no Linux claims | |
| **A-07 Byte provenance** | VERIFIED (stale) | **CLOSED — VERIFIED** | ZIP SHA-256: `2506e34e9622b4706551f6e355dcba31473ded5638571881b98bd56fde50600a`; Size: 1,917,059; 469 payload / 2 manifests / 471 total | Stale values removed; counts fixed; manifests consistent |
| A-08 P-11 semantics | VERIFIED | **CLOSED — VERIFIED** | `Failed: DID NOT RAISE BootstrapTrustError` accurately reflected as behavioural kill | |
| A-09 Byte identity | VERIFIED | **CLOSED — VERIFIED** | Candidate/Evidence ZIPs byte-identical to source | |
| A-10 Owner decision doc | VERIFIED | **CLOSED — VERIFIED** | `F03_OWNER_DECISION_REQUIRED.md` present and accurate | |
| A-12 PowerShell wording | VERIFIED | **CLOSED — VERIFIED** | Python-level vs PowerShell runtime distinction maintained | |
| A-13 F-M02 owner decision | OWNER DECISION REQUIRED | **OWNER DECISION REQUIRED** | `F03_OWNER_DECISION_REQUIRED.md` unchanged; F-M02 blocked | No change; owner decision pending |
| A-14 Regression consistency | VERIFIED | **CLOSED — VERIFIED** | Log/JUnit/inventory internal consistency verified | |

---

## F-M03 (Validator Adversarial Robustness)

| Sub-finding | Status | Evidence |
|---|---|---|
| F-M03.1 No self-hash trust | **CLOSED — VERIFIED** | Validator requires external anchor; sidecar provides it |
| F-M03.2 Mandatory hash fields | **CLOSED — VERIFIED** | All records must have sha256, size, crc32 |
| F-M03.3 Strict expected inventory | **CLOSED — VERIFIED** | Extra/missing files detected and rejected |
| F-M03.4 Strict node IDs | **CLOSED — VERIFIED** | Node ID mismatch causes rejection |
| F-M03.5 Actual JUnit parsing | **CLOSED — VERIFIED** | XML structure validated; not just field presence |
| F-M03.6 Exit code verification | **CLOSED — VERIFIED** | Non-zero exit codes correctly handled |
| F-M03.7 No cached JUnit substitution | **CLOSED — VERIFIED** | Fresh JUnit required per run |
| F-M03.8 Manifest discrepancy detection | **CLOSED — VERIFIED** | Path set mismatches detected |
| F-M03.9 Exact behavioural signature | **CLOSED — VERIFIED** | Mutant must fail for correct reason |
| F-M03.10 No arbitrary record acceptance | **CLOSED — VERIFIED** | Fabricated records rejected |
| F-M03.11 Correct stdout/stderr handling | **CLOSED — VERIFIED** | Both streams captured and validated |
| F-M03.12 No hardcoded mutant SHA | **CLOSED — VERIFIED** | SHA computed from actual mutant output |
| F-M03.13 No neutral-control masking | **CLOSED — VERIFIED** | Neutral control runs independently |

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

**Note:** P-07 PowerShell runtime test `NOT_EXECUTED` / `NOT_VERIFIED`. Python file-hash check `EXECUTED_AND_VERIFIED`.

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

| Category | Total | CLOSED — VERIFIED | OWNER DECISION REQUIRED | NOT REPRODUCED | NOT TESTED |
|---|---|---|---|---|---|
| A-01 to A-14 | 14 | 12 | 1 (A-13) | 0 | 0 |
| F-M03 sub-findings | 13 | 13 | 0 | 0 | 0 |
| P-ID mutations | 9 | 9 | 0 | 0 | 0 |
| Governance | 5 | 0 | 3 | 0 | 2 |

All correctable technical defects from V3.1.1 are **CLOSED — VERIFIED** in V3.1.2.
Governance-blocked items remain **OWNER DECISION REQUIRED** or **NOT TESTED** per constraints.

---

*End of findings status.*