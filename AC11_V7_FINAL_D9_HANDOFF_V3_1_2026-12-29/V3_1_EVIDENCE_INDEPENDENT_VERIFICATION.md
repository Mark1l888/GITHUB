# V3.1 Evidence Independent Verification

**Project:** HYBRID 3.0 — AC-11 V7 Final Independent Post-Remediation Audit  
**Date:** 2026-12-29

---

## 1. Evidence ZIP Existence

**The V3.1 Evidence ZIP did NOT previously exist as a standalone release artifact.** The prior state had only individual evidence artifacts:
- `evidence/v31_audit_run.log` (raw stdout/stderr log)
- `evidence/v31_audit_run.xml` (JUnit XML)
- `scratch/n02_confinement/logs/n02_confinement_results.json` (N-02 canary results)
- Individual reports in `reports/`

There was no `release/*.evidence.zip` or standalone Evidence ZIP. This audit **constructed** the complete V3.1 Evidence ZIP from the actual verified run artifacts (no placeholder files, no stale reports presented as current).

---

## 2. Evidence ZIP Identity

| Attribute | Value |
|---|---|
| Filename | `AC11_V3_1_EVIDENCE_2026-12-29.zip` |
| Path | `D:\ft_userdata\ac11-v7-audit-2026-12-29\final_d9_handoff\AC11_V3_1_EVIDENCE_2026-12-29.zip` |
| Size | 95,408 bytes |
| SHA-256 | `0f0cbf4d93c806c42baaf6ca188c720fea00a6175404c51c206925e34d5907e3` |
| Internal files | 30 |
| Internal SHA256SUMS | Included (`SHA256SUMS.txt` with 29 file entries) |

The V3.1 Candidate is referenced **by identity and SHA-256 only** (not embedded):
- Candidate: `AC11_PHASE2_3_2_4_2_FINAL_REMEDIATED_V3_CANDIDATE_V31_2026-12-29.zip`
- Candidate SHA-256: `b7243ff8f740eb33203739981bde848c696cc15221210f78ccd09495da7320ac`
- Candidate size: 605,668 bytes
- Candidate reference path: `D:\ft_userdata\ac11-v7-full-validation-and-closure-2026-12-28\release\AC11_PHASE2_3_2_4_2_FINAL_REMEDIATED_V3_CANDIDATE_V31_2026-12-29.zip`

---

## 3. Independent Extraction + Internal Hash Verification

The Evidence ZIP was extracted into a **new independent directory** and verified:

| Check | Result |
|---|---|
| ZIP CRC / integrity (`testzip`) | PASS — no bad files |
| Independent extraction | PASS — extracted to fresh directory |
| Internal file count | 30 files |
| Duplicate paths | PASS — none |
| Unsafe paths (absolute/drive/traversal) | PASS — none |
| Internal file hashes vs SHA256SUMS.txt | PASS — all 29 file hashes match |
| Required evidence files present | PASS — all required files present |

---

## 4. JUnit Validation

`junit/v31_audit_run.xml` parsed and validated:

| Attribute | Value | Required | Result |
|---|---|---|---|
| tests | 659 | 659 | PASS |
| failures | 0 | 0 | PASS |
| errors | 0 | 0 | PASS |
| skipped | 3 | 3 | PASS |
| implied passed | 656 | 656 | PASS |

3 skips: `test_v16_required_package_files_exist`, `test_v16_no_unexpected_files`, `test_v16_no_private_keys_in_package` — v16-only profile tests, correctly skipped under `--package-profile=ac11`.

---

## 5. TEST_INDEX Validation

`test_index/TEST_INDEX.json` parsed and validated:

| Campaign | Total | Passed | Failed | Skipped | Exit Code | Result |
|---|---|---|---|---|---|---|
| V3.1 remediated | 659 | 656 | 0 | 3 | 0 | PASS |

TEST_INDEX V3.1 archive SHA-256 matches mandated candidate hash (`b7243ff8...`).

---

## 6. Test Count Comparison (Raw Logs vs JUnit vs TEST_INDEX)

| Source | Total | Passed | Failed | Skipped | Errors | Exit Code |
|---|---|---|---|---|---|---|
| Raw log (`v31_audit_run.log`) | 659 | 656 | 0 | 3 | 0 | 0 |
| JUnit XML (`v31_audit_run.xml`) | 659 | 656 | 0 | 3 | 0 | — |
| TEST_INDEX.json (V3.1 campaign) | 659 | 656 | 0 | 3 | 0 | 0 |

All three sources agree: **659 total, 656 passed, 0 failed, 3 skipped, exit code 0.** No inconsistency.

---

## 7. Candidate Bytes Comparison

The V3.1 Candidate is referenced (not embedded) in the Evidence ZIP. The candidate identity record (`candidate_identity/candidate_identity.json`) was verified against the **actual V3.1 Candidate file**:

| Check | Result |
|---|---|
| Actual candidate SHA-256 | `b7243ff8f740eb33203739981bde848c696cc15221210f78ccd09495da7320ac` |
| Matches mandated hash | PASS |
| Matches candidate identity reference | PASS |
| Candidate size | 605,668 bytes (matches reference) |

The V3.1 Candidate was **never modified** during this audit. Baseline archives (V2 Candidate, V2 Evidence, V3 Candidate, V3 Evidence) verified by SHA-256 before and after; all unmodified.

---

## 8. Evidence References in Final Report

All evidence references in the final audit report (`reports/V3_1_FINAL_INDEPENDENT_POST_REMEDIATION_AUDIT.md`) were verified against the actual evidence artifacts packaged in the Evidence ZIP. No stale labels, no missing files, no wrong archive hashes.

---

## 9. Independent Verification Log

The independent verification was executed via `verify_evidence_zip.py` and produced **77 passed, 0 failed out of 77 checks** (recorded in `verify_output.txt`).

Verification covered: ZIP existence/hash, CRC integrity, independent extraction, duplicate/unsafe path checks, all internal file hashes vs SHA256SUMS.txt, required-file presence, JUnit validation, TEST_INDEX validation, raw-log vs JUnit vs TEST_INDEX count reconciliation, candidate reference vs actual candidate hash.

---

## 10. Evidence ZIP Contents Inventory

| Category | Artifact | Path (in ZIP) |
|---|---|---|
| Candidate identity | V3.1 Candidate identity + SHA-256 | `candidate_identity/candidate_identity.json` |
| Environment | Environment inventory | `environment/ENVIRONMENT_INVENTORY.txt` |
| Test invocation | Exact test invocation | `test_invocation/test_invocation.txt` |
| Test results | Raw stdout/stderr log | `raw_log/v31_audit_run.log` |
| Test results | JUnit XML | `junit/v31_audit_run.xml` |
| Test index | TEST_INDEX.json | `test_index/TEST_INDEX.json` |
| Test collection | All 659 test nodes | `test_collection/test_nodes.json` |
| Test-node differences | V2 vs V3 vs V3.1 | `test_node_differences/V2_V3_TEST_NODE_DIFFERENCE.csv` |
| Comparison | 23-vs-22 failure reconciliation | `comparisons/V3_HISTORICAL_FAILURE_COUNT_RECONCILIATION.md` |
| Comparison | Main audit report | `comparisons/V3_1_FINAL_INDEPENDENT_POST_REMEDIATION_AUDIT.md` |
| Package diff | V3→V3.1 change inventory | `package_diff/V3_V3_1_PACKAGE_DIFF.md` |
| F-01 | Package layout evidence + original spec | `f01/` |
| F-02 | Pre-import trust verification | `f02/F02_PREIMPORT_TRUST_VERIFICATION.md` |
| F-03 | Per-mutation records | `f03/F03_MUTATION_INDEPENDENT_VERIFICATION.csv` |
| N-01 | Launcher subprocess evidence | (in test suite + reports) |
| N-02 | Confinement results + junction test | `n02/` |
| N-03 | PowerShell 5.1 detection | `n03/N03_POWERSHELL_DETECTION_EVIDENCE.md` |
| AC-9 | Technical vs owner gate split | `ac9/AC9_TECHNICAL_VS_OWNER_GATE_SPLIT.md` |
| AC-15 | Independent extraction manifests | `ac15/AC15_INDEPENDENT_EXTRACTION_MANIFEST.json` |
| Statistics | RuntimeValidation + RuntimeWarning | `statistics/STATISTICAL_VALIDATION_AND_RUNTIMEWARNING_EVIDENCE.md` |
| Acceptance matrix | Final criteria status | `acceptance/FINAL_ACCEPTANCE_MATRIX.csv` |
| Defect ledger | All defects | `defects/FINAL_DEFECT_LEDGER.csv` |
| Change ledger | All changes | `changes/FINAL_CHANGE_LEDGER.csv` |
| Owner handoff | Owner trust handoff reference | `owner_handoff/OWNER_TRUST_HANDOFF_REFERENCE.md` |
| Internal hashes | SHA256SUMS | `SHA256SUMS.txt` |

No sensitive secrets or private keys included.
