# Finding-by-Finding Status A-01 – A-14

**Package:** `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_1_2026-12-31`
**Date:** 2026-12-31
**Status basis:** Primary artefacts verified independently (validator execution, adversarial test suite, SHA-256 recomputation, GitHub fetch-back, fresh regression execution).

## Status Definitions

- `VERIFIED` — independently confirmed from primary artefacts.
- `PARTIALLY VERIFIED` — confirmed on available platforms / with disclosed limitation.
- `NOT VERIFIED` — blocker identified; cannot confirm.
- `NOT APPLICABLE` — not relevant to this package state.
- `OWNER DECISION REQUIRED` — owner action needed; task does not select.

## Finding-by-Finding Table

| Finding | Scope | Status | Evidence / Notes |
|---|---|---|---|
| **A-01** | Adversarial-resistant validator (`validate_records.py`) | `VERIFIED` | Validator exit code 0; 9/9 VALID_KILL, 9/9 baseline, 9/9 neutral; 59/59 adversarial tests pass (37 + 22). Independently recomputes all hashes, parses JUnit XML, no cached-JUnit trust. |
| **A-02** | P-07 clean-workspace recapture | `VERIFIED` | Two variants (python_launcher_hash, ps_launcher_file_hash); baseline PASS rc=0, mutant FAIL rc=1, neutral PASS rc=0; separate disposable workspaces; tree hashes before/after; no shadow-file contamination from P-11. |
| **A-03** | V1/V2 56-record reconciliation | `VERIFIED` | 56 V1 records all disposed: 27 superseded by V2, 22 repeat attempts excluded, 3 failed neutral controls excluded. Full record-by-record table in `reports/F03_V1_V2_RECONCILIATION.md`. |
| **A-04** | Dependency re-pinning provenance | `VERIFIED` | Candidate manifest `code/method_implementation_dependencies.json` SHA-256 `5ef52b61aa62095e...` UNCHANGED; re-pinning only inside disposable copies; original Candidate manifest never modified. |
| **A-05** | Candidate regression (fresh run) | `VERIFIED` | Fresh regression executed on clean extraction of exact Candidate ZIP (SHA `85638f789fd9014672f4dc5e0ac071a384e1488494b93f7ea91b248add52b5bb`, size 609,812). Result: 661 collected, 658 passed, 3 skipped, 0 failed, 0 errors, exit code 0. Artifacts: `regression/A05_FRESH_JUNIT.xml`, `regression/A05_FRESH_REGRESSION_LOG.txt`, `regression/node_inventory.json`. Stale logs NOT used. |
| **A-06** | Portability / GIT_EXE | `VERIFIED` (Windows) | `GIT_EXE = os.environ.get("F03_GIT_EXE", "git")`; no hard-coded path; git 2.55.0.windows.2; `core.autocrlf=false`, `core.eol=lf`. Linux not available — cross-platform NOT claimed. |
| **A-07** | Byte-level provenance | `VERIFIED` | Newline policy LF/no-BOM established; manifest architecture with explicit exclusion policy implemented; SHA256 and ZIP manifests payload sets identical (469 entries); V3.2 Candidate sidecar included; no stale/self-referential hashes; ZIP byte-for-byte identity verified; outer sidecar matches. Final archive hash and size externally anchored by detached sidecar and publication report (not self-contained in archive). |
| **A-08** | P-11 semantics | `VERIFIED` | P-11 mutant FAIL rc=1 with `BootstrapTrustError` "DID NOT RAISE" signature; baseline PASS, neutral PASS; dependency graph re-pinned in disposable copy. |
| **A-09** | Byte identity (embedded vs standalone) | `VERIFIED` | 27/27 records: embedded stdout/stderr/junit_xml SHA-256 == actual decoded content hash (0 mismatches). Execution records manifest == disk (27/27). |
| **A-10** | Owner decision document | `VERIFIED` (complete, not selected) | `owner_decision_material/F03_OWNER_DECISION_REQUIRED.md` presents Option A and Option B, neither selected; lists immutable historical artifacts; governance invariants unchanged. |
| **A-12** | PowerShell wording | `VERIFIED` | P-07 PS variant = Python file-hash (`EXECUTED_AND_VERIFIED`); PowerShell 5.1 runtime tests = `NOT_EXECUTED`/`NOT_VERIFIED`. Categories never mixed. |
| **A-13** | F-M02 owner decision | `OWNER DECISION REQUIRED` | Historical M-ID CSV vs corrected P-ID CSV; neither Option A nor B selected; corrected P-ID evidence supplemental, not authoritative. |
| **A-14** | Regression consistency | `VERIFIED` | Internal consistency confirmed: exact Candidate identity verified (archive SHA-256, size, sidecar), fresh regression executed (661/658/3/0/0), raw log/JUnit/node inventory internally consistent. Independent external reproduction NOT performed (limitation documented). Evidence-pipeline suite (22 tests) reported separately in F-M03. |

## Mutation Results (9/9 VALID_KILL)

| PID / variant | Baseline | Mutant | Neutral | Status |
|---|---|---|---|---|
| P-01 | PASS rc=0 | FAIL rc=1 | PASS rc=0 | VALID_KILL |
| P-02 | PASS rc=0 | FAIL rc=1 | PASS rc=0 | VALID_KILL |
| P-03 | PASS rc=0 | FAIL rc=1 | PASS rc=0 | VALID_KILL |
| P-04 | PASS rc=0 | FAIL rc=1 | PASS rc=0 | VALID_KILL |
| P-05 | PASS rc=0 | FAIL rc=1 | PASS rc=0 | VALID_KILL |
| P-06 | PASS rc=0 | FAIL rc=1 | PASS rc=0 | VALID_KILL |
| P-11 | PASS rc=0 | FAIL rc=1 | PASS rc=0 | VALID_KILL |
| P-07 python_launcher_hash | PASS rc=0 | FAIL rc=1 | PASS rc=0 | VALID_KILL |
| P-07 ps_launcher_file_hash | PASS rc=0 | FAIL rc=1 | PASS rc=0 | VALID_KILL |

All nine verified by `validate_records.py` (exit code 0) and confirmed by `generated_evidence/F03_MUTATION_EVIDENCE_REGENERATED.csv`.

## Regression Evidence Summary (A-05 / A-14)

| Check | Result |
|---|---|
| Candidate archive SHA-256 | `85638f789fd9014672f4dc5e0ac071a384e1488494b93f7ea91b248add52b5bb` ✓ |
| Candidate archive size | 609,812 bytes ✓ |
| Sidecar present and correct | lowercase hash ✓ |
| Fresh regression collected | 661 |
| Fresh regression passed | 658 |
| Fresh regression skipped | 3 (v16-only profile tests) |
| Fresh regression failed | 0 |
| Fresh regression errors | 0 |
| Exit code | 0 |
| Duration | 822.61s (0:13:42) |
| Raw log preserved | `regression/A05_FRESH_REGRESSION_LOG.txt` (136,252 bytes) |
| JUnit XML preserved | `regression/A05_FRESH_JUNIT.xml` (83,602 bytes) |
| Node inventory preserved | `regression/node_inventory.json` (118,774 bytes) |
| Internal consistency (log/JUnit/inventory) | Verified |
| Independent external reproduction | NOT performed (limitation documented) |

## Governance Invariants (unchanged)

| Invariant | Value |
|---|---|
| STOP | ACTIVE |
| Research Status | PAUSED |
| can_run_confirmatory | NOT ALLOW |
| G-02 | BLOCKED BY OWNER |
| H-09 | BLOCKED BY OWNER |
| owner_approval | false |

D9 remains `NOT VERIFIED`. No confirmatory research, no protected holdout access, no production trust provisioning, no deployment, no live trading.