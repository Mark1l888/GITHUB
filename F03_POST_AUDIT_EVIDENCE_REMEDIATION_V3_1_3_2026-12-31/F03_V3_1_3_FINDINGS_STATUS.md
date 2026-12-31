# F03 V3.1.3 Finding-by-Finding Status

**Package:** `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_2026-12-31`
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

## C-01 through C-05 (V3.1.2 Packaging Defects)

| Finding | V3.1.2 Status | V3.1.3 Status | Evidence | Notes |
|---|---|---|---|---|
| C-01 Incorrect CRC32 metadata | All 469 CRC32 = `00000000` | **CLOSED — VERIFIED** | Python `zlib.crc32` per entry; verified against ZIP central directory; all 432 payload CRC32 match | Zero retained only where actual CRC is zero; no fallback |
| C-02 Stale ZIP identity in Changelog | Stale SHA-256 `de1c29...` / size 1,917,253 | **CLOSED — VERIFIED** | All V3.1.3 documents reconciled to actual ZIP: `f647114e...` / 1,698,590 bytes | Historical V3.1.1 values preserved only where labelled historical |
| C-03 Non-portable ZIP path separators | Backslash in 468 of 469 payload paths | **CLOSED — VERIFIED** | Central directory inspected; all 434 entries use `/`; no backslashes; manifest paths equal archive paths | No post-hoc normalization needed |
| C-04 Build-script/documentation contradiction | Comment listed files that `$ROOT_EXCLUDES` excluded | **CLOSED — VERIFIED** | Explicit package-boundary contract defined; build script, manifests, and archive contents align | All substantive evidence inside ZIP; publication report outside |
| C-05 Prevent self-referential archive identity | Risk of ZIP hash/size inside archive | **CLOSED — VERIFIED** | No ZIP SHA-256 or byte size inside any in-archive document; identity externally anchored by sidecar + publication report + Git commit | In-archive report explains external anchoring |

---

## A-01 through A-14 (Post-Audit Findings — Carried Forward from V3.1.2)

| Finding | V3.1.1 Status | V3.1.2 Status | V3.1.3 Status | Evidence |
|---|---|---|---|---|
| A-01 Adversarial validator | VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | 22/22 adversarial tests pass |
| A-02 P-07 clean workspace | VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | Workspace contamination checks pass |
| A-03 V1/V2 reconciliation | VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | Byte-level comparison confirmed |
| A-04 Dependency re-pinning | VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | Dependencies pinned; hashes verified |
| A-05 Candidate regression | VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | 661 collected, 658 passed, 3 skipped (historical) |
| A-06 Portability / GIT_EXE | VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | Windows-only; no Linux claims |
| A-07 Byte provenance | VERIFIED (stale) | CLOSED — VERIFIED | **CLOSED — VERIFIED** | ZIP SHA-256: `d7137342...`; Size: 1,708,112; 435 payload / 2 manifests / 437 total |
| A-08 P-11 semantics | VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | Behavioural kill accurately reflected |
| A-09 Byte identity | VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | Candidate/Evidence ZIPs byte-identical to source |
| A-10 Owner decision doc | VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | `F03_OWNER_DECISION_REQUIRED.md` present |
| A-12 PowerShell wording | VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | Python-level vs PS runtime distinction maintained |
| A-13 F-M02 owner decision | OWNER DECISION REQUIRED | OWNER DECISION REQUIRED | **OWNER DECISION REQUIRED** | Owner decision pending |
| A-14 Regression consistency | VERIFIED | CLOSED — VERIFIED | **CLOSED — VERIFIED** | Log/JUnit/inventory internal consistency verified |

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

| Category | Total | CLOSED — VERIFIED | OWNER DECISION REQUIRED | NOT TESTED |
|---|---|---|---|---|
| C-01 to C-05 (V3.1.3 packaging) | 5 | 5 | 0 | 0 |
| A-01 to A-14 (post-audit) | 14 | 12 | 1 (A-13) | 0 |
| P-ID mutations | 9 | 9 | 0 | 0 |
| Governance | 5 | 0 | 3 | 2 |

All correctable technical defects from V3.1.2 are **CLOSED — VERIFIED** in V3.1.3.
Governance-blocked items remain **OWNER DECISION REQUIRED** or **NOT TESTED** per constraints.

---

*End of findings status.*
