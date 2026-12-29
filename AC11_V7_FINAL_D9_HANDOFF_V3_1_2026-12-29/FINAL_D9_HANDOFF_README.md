# FINAL D9 HANDOFF — AC-11 V7

**Project:** HYBRID 3.0 — Phase AC-11  
**Task:** AC-11 V7 — Final Release Evidence Completion, N-02 Junction Resolution and Acceptance-ID Reconciliation  
**Date:** Tue Dec 29 2026  
**Mode:** Autonomous, read-only wherever possible, targeted testing only when necessary  
**Workspace:** `D:\ft_userdata\ac11-v7-audit-2026-12-29\`  
**Handoff directory:** `D:\ft_userdata\ac11-v7-audit-2026-12-29\final_d9_handoff\`

---

## 1. Purpose

This is a complete, independent D9 auditor handoff package for the AC-11 V3.1 technical validation. It finalizes the V3.1 evidence, resolves the N-02 Windows junction test, reconciles acceptance criterion IDs (especially F-01), verifies F-03 individual mutation evidence, separates F-02/F-04 trust boundaries, documents AC-9 status, verifies AC-15, and performs a final consistency verification.

**This handoff is read-only evidence.** No source Candidate, baseline, or prior report was modified. Nothing is published to GitHub. No confirmatory research was executed.

---

## 2. V3.1 Candidate (Referenced Only)

The V3.1 Candidate is **NOT copied into this handoff**; it is referenced by identity and SHA-256. The original release is preserved unmodified.

| Attribute | Value |
|---|---|
| Filename | `AC11_PHASE2_3_2_4_2_FINAL_REMEDIATED_V3_CANDIDATE_V31_2026-12-29.zip` |
| SHA-256 | `b7243ff8f740eb33203739981bde848c696cc15221210f78ccd09495da7320ac` |
| Size | 605,668 bytes |
| Phase | 2.3.2.4.2 |
| Reference path | `D:\ft_userdata\ac11-v7-full-validation-and-closure-2026-12-28\release\AC11_PHASE2_3_2_4_2_FINAL_REMEDIATED_V3_CANDIDATE_V31_2026-12-29.zip` |
| Hash verified | YES (before and after this task) |
| Modified during this task | NO |

The V3.1 Candidate hash matches the mandated value exactly. V3.1 was never modified during this audit. V2/V3/V3.1 baseline archives were all verified unmodified.

---

## 3. V3.1 Evidence ZIP (Included)

A complete, independently verified V3.1 Evidence ZIP is included (it did not previously exist as a standalone artifact):

| Attribute | Value |
|---|---|
| Filename | `AC11_V3_1_EVIDENCE_2026-12-29.zip` |
| SHA-256 | `0f0cbf4d93c806c42baaf6ca188c720fea00a6175404c51c206925e34d5907e3` |
| Size | 95,408 bytes |
| Internal files | 30 (plus SHA256SUMS.txt) |
| Independent extraction | PASS |
| Internal hash verification | PASS (all 29 file hashes vs SHA256SUMS.txt) |
| JUnit validation | PASS (659/0/0/3) |
| TEST_INDEX validation | PASS (659/656/0/3/0) |
| Candidate reference vs actual | PASS |

The Evidence ZIP contains: candidate identity, environment inventory, test invocation, raw logs, JUnit XML, TEST_INDEX, test collection, test-node differences, V2/V3/V3.1 comparison, 23-vs-22 reconciliation, V3-to-V3.1 package diff, F-01/F-02/F-03 evidence, N-01/N-02/N-03 evidence, AC-9 results, AC-15 manifests, statistical validation + RuntimeWarning evidence, acceptance matrix, defect ledger, change ledger, owner trust handoff reference, and internal SHA256SUMS. No sensitive secrets or private keys included.

The V3.1 Candidate is referenced by identity/SHA-256 only (not embedded); its hash was verified against the actual release file.

---

## 4. V3.1 Test Results (Independently Reproduced)

| Version | Total | Passed | Failed | Skipped | Errors | Exit Code |
|---|---:|---:|---:|---:|---:|---:|
| V2 baseline | 639 | 636 | 0 | 3 | 0 | 0 |
| V3 baseline | 659 | 634 | 22 | 3 | 0 | 1 |
| V3.1 remediated | **659** | **656** | **0** | **3** | **0** | **0** |

V3.1 invocation: `python -m pytest -v --junitxml <junit> --archive-path=<ZIP> --package-profile=ac11 --expected-phase=2.3.2.4.2`

3 skips: v16-only profile tests, correctly skipped under `--package-profile=ac11`.

6 RuntimeWarnings at deliberate 1e308 boundary inputs (test_ci_nonfinite) — expected, documented, NOT suppressed, covered by assertions.

**23-vs-22 historical discrepancy:** Reconciled as a prior-report counting error. All primary evidence (JUnit `failures="22"`, raw log "22 failed", TEST_INDEX `failed=22`) consistently reports 22 failures. No 23rd failure exists. Classified as D-05 (prior-report classification/reporting discrepancy), not a code defect.

All 22 V3 failures assigned to two root-cause classes, both remediated in V3.1:
- Class A — Package layout (18 failures): missing root PACKAGE_MANIFEST.json → restored in V3.1
- Class B — Import shadowing (4 failures): root .py duplicate files shadowing code/ modules → removed in V3.1

**V3→V3.1 change:** 29 files removed, 1 file added (root PACKAGE_MANIFEST.json), 0 common files modified. Pure package-layout remediation; no source/test/logic changes.

---

## 5. N-02 — Filesystem Confinement (Junction Resolution)

**Final status: 21/21 PASS, 0 blocked, 0 failed.**

The original N-02 acceptance requirement is filesystem confinement generally (all destructive operations confined to disposable directories; resolved destination contained within authorized root), verified via adversarial filesystem tests with canary directories. Junction/reparse-point containment is one adversarial vector, not a standalone mandatory condition.

The prior report blocked the junction test (`CreateSymbolicLinkW` error 2). Independent investigation showed **Windows junctions ARE supported on this host** — the block was a test-method limitation (the prior suite's junction-creation method), not an OS limitation and not a Candidate defect.

Independent junction test (safe, disposable scratch, non-elevated):
- `cmd /c mklink /J` succeeded (return code 0)
- Junction escape rejected by `ac11_release_tooling._is_path_safe()` (`os.path.realpath()` + `_starts_with()` containment)
- Contained junction allowed
- Outside canary SHA-256 byte-identical before and after

**N-02 is technically verified; no longer deferred or blocked.**

---

## 6. Acceptance-ID Reconciliation

See `FINAL_ACCEPTANCE_ID_RECONCILIATION.csv`.

Key findings:
- **F-01:** Original and latest definitions are CONSISTENT (package-profile/phase downgrade paths + exact file-set + production package-layout verification). PASS. The "launcher-dependent test-integrity / external workspaces / false-positive" characterization does NOT match the original F-01 definition; those concerns are covered under N-01/H-02/H-04, not F-01. No criteria renamed.
- **F-03 discrepancy:** The acceptance criteria matrix defines F-03 as "8 behavioural mutations (P-01..P-07, P-11)". The findings register (AC11_TECHNICAL_REMEDIATION_REPORT_2026-12-23.md) differently defines F-03 as "DQ2 hash and membership digest" (PARTIAL). The acceptance criteria matrix is authoritative; the DQ2 membership digest is a SEPARATE documented open item, NOT part of the F-03 mutation criterion, and was not fabricated. All 8 mutations DETECTED.
- All other IDs (F-02, F-04, F-05..F-13, N-01, N-02, N-03, AC-9, AC-15) consistent between original and latest.

---

## 7. F-03 — Individual Mutation Evidence

All 8 mutations (P-01, P-02, P-03, P-04, P-05, P-06, P-07, P-11) independently verified DETECTED. Each has a per-mutation record: patch applied, correct target changed, mutated code executed, relevant test exercised, test failed due to intended change, raw output captured, return code captured, reproducible. No aggregate "8/8 PASS" accepted without per-mutation records. See `F03_MUTATION_EVIDENCE_RECONCILIATION.csv`.

---

## 8. F-02 / F-04 — Trust Boundary Separation

Strictly separated:
- **F-02 technical pre-import mechanism:** PASS (TEST-ONLY) — `bootstrap_launcher.py` imports `cryptography` under `-I -S -B`, fails closed with `RuntimeError` if absent. `test_f02_authenticated_launcher.py` 6/6 PASS.
- **F-02 production dependency authentication:** BLOCKED — requires owner-provisioned `cryptography_sha256` pins; none exist; none fabricated.
- **F-04 owner trust bundle:** BLOCKED — owner trust anchor, root trust, signed bootstrap bundle, signed receipt not supplied; none fabricated.

F-02 PASS does NOT imply F-04 PASS. File-level hashes (not the ZIP hash) are used for trust pins. See `F02_F04_TRUST_BOUNDARY_RECONCILIATION.md`.

---

## 9. AC-9 — Status

- **Technical PS→Python chain:** TECHNICALLY VERIFIED (TEST-ONLY synthetic fixtures). All 10 technical elements verified.
- **Production E2E:** BLOCKED — OWNER AUTHORIZATION. Requires Authenticode signature, WDAC/AppLocker, Layer-0 anchor, root trust, bootstrap bundle, signed receipt, pinned `AC11_PYTHON_EXE`. None provisioned; none fabricated.

AC-9 cannot be marked entirely PASS. See `AC9_FINAL_STATUS.md`.

---

## 10. AC-15 — Independent Clean Extraction

**PASS — INDEPENDENTLY VERIFIED.**

Two independent clean extractions of the exact V3.1 Candidate (`b7243ff8...`) into two brand-new directories (ac15_verify_a, ac15_verify_b) produced **byte-identical trees (96 files each)** — identical relative paths, file sizes, and SHA-256 values. Source ZIP hash matches release hash. Both directories started empty; neither reused the other; no unexpected files; no unsafe paths. Extracted bytes == ZIP bytes. Manifest file_count=95, zip_member_count=95, consistent.

Both independent manifests included in the Evidence ZIP (`ac15/AC15_INDEPENDENT_EXTRACTION_MANIFEST.json`).

---

## 11. Owner-Blocked Criteria (Preserved)

| Criterion | Status | Required from owner |
|---|---|---|
| F-04 Owner trust bundle | BLOCKED | Trust anchor, root trust, signed bootstrap bundle, signed receipt |
| AC-9 Production E2E | BLOCKED | Authenticode signature, WDAC/AppLocker, Layer-0 anchor, root trust, bootstrap bundle, receipt, pinned AC11_PYTHON_EXE |

No owner keys, fingerprints, or signatures generated, inferred, or fabricated.

---

## 12. Governance (PRESERVED, UNCHANGED)

| Setting | Value |
|---|---|
| STOP | ACTIVE |
| Research Status | PAUSED |
| can_run_confirmatory | NOT ALLOW |
| G-02 | BLOCKED BY OWNER |
| H-09 | BLOCKED BY OWNER |
| owner_approval | false |

No confirmatory research executed; no protected holdout accessed; no official seeds; no production changes; nothing deployed; nothing published to GitHub. A PASS on technical tests does NOT authorize confirmatory research.

---

## 13. Final Verdict

**D9 HANDOFF READY WITH DISCLOSED TECHNICAL LIMITATION**

All technically closable criteria independently verified. The only limitations are owner-gated (F-04 production trust, AC-9 production E2E), which are disclosed and NOT claimed as PASS. N-02 junction resolved (verified PASS, not blocked). F-03 individual mutation evidence complete. F-02/F-04 separation maintained. AC-15 verified. Acceptance IDs reconciled (with the F-03 findings-register discrepancy honestly disclosed).

**Do not claim D9 VERIFIED.** The next D9 audit must be performed independently by the external auditor. **Do not claim AC-11 governance closure or permission to run confirmatory research.**

---

## 14. Deliverables

| # | File | Description |
|---|---|---|
| 1 | `FINAL_D9_HANDOFF_README.md` | This document — handoff overview |
| 2 | `FINAL_ACCEPTANCE_ID_RECONCILIATION.csv` | Acceptance-ID reconciliation table (F-01..F-13, N-01..N-03, AC-9, AC-15) |
| 3 | `N02_JUNCTION_LIMITATION_FINAL_STATUS.md` | N-02 junction resolution and final status |
| 4 | `F03_MUTATION_EVIDENCE_RECONCILIATION.csv` | F-03 per-mutation evidence (P-01..P-07, P-11) |
| 5 | `F02_F04_TRUST_BOUNDARY_RECONCILIATION.md` | F-02/F-04 trust boundary separation |
| 6 | `AC9_FINAL_STATUS.md` | AC-9 technical vs owner-gate status |
| 7 | `V3_1_EVIDENCE_INDEPENDENT_VERIFICATION.md` | Evidence ZIP independent verification |
| 8 | `FINAL_D9_HANDOFF_SHA256SUMS.txt` | SHA-256 of all deliverables |
| 9 | `AC11_V3_1_EVIDENCE_2026-12-29.zip` | Independently verified V3.1 Evidence ZIP |

See `FINAL_D9_HANDOFF_SHA256SUMS.txt` for exact file hashes.
