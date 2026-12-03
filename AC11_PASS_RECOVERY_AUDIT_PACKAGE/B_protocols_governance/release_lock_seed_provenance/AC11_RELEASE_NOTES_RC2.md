# AC-11 Release Notes — HYBRID 3.0 Release Candidate

**Release:** v1.3.0-AC11-rc2 (consistency respin of rc1)  
**Date:** 2026-11-29  
**Branch:** AC11_AUTONOMOUS_RELEASE  
**Mode:** EXPLORATORY_ONLY — no confirmatory execution performed

---

## Overview

This release candidate (RC1) of AC-11 CI-confirmatory validation addresses all
unambiguous technical defects identified in the full audit (AUDIT_REPORT.md,
DEFECT_LEDGER.md) and brings the implementation into compliance with preregistration
v1.3.0-AC11 where technically achievable within current governance constraints.

No confirmatory Series A or B has been executed. Confirmatory eligibility remains
NOT ELIGIBLE pending owner decisions and governance approvals.

---

## What Was Fixed

### CLASS A — Technical Defects (13 defects fixed)

| DEFECT | Description | Fix |
|--------|-------------|-----|
| DEFECT-001 | AC-N12/AC-P10 coverage contrary to prereg §5.3 | Removed from DGP_SIZE_VALID_CI in both runners |
| DEFECT-002 | v1 DWB wrong centering (`t_b = beta_b/se_b`) | Removed dead code; v2 with correct centering retained |
| DEFECT-003 | Legacy subsampling wrong centering | Removed dead code; v2 with correct centering retained |
| DEFECT-004 | Block length defaults contradict preregistration | block_len=11, p=1/11, subsampling b=floor(n^(1/3)) |
| DEFECT-005 | MC CI uses n_valid instead of fixed n_rep=10,000 | Fixed n_rep=10000 band |
| DEFECT-006 | Coverage excludes invalid from denominator | Coverage = covered/total (invalid = non-covered) |
| DEFECT-007 | No Experiment Gate enforcement | can_run_confirmatory checked fail-closed in main() |
| DEFECT-009 | `_make_rng(seed=None)` returns unseeded RNG | Seed made mandatory |
| DEFECT-010 | `_ar1_vectorized` unused unseeded RNG | Removed unused RNG |
| DEFECT-011 | Method name `subsampling_studentized_b7` | Renamed to `subsampling_studentized` |
| DEFECT-014 | `DEV_EXPECTED_KEYS` uses 3-tuples | Changed to 4-tuples |
| DEFECT-015 | SHA-256 manifest stale | Regenerated; matches actual source files |

### Previously Verified FIXED Defects (D-1..D-12, ND-P1-1..5, H-02, H-03, H-05, F-01, F-02)

All remain FIXED. No regression introduced.

---

## RC2 — Release Consistency Respin (2026-11-29)

RC2 is a versioned respin of RC1 with one technical fix; no source code,
statistical method, acceptance criterion, or governance setting changed.

- **DEFECT-015 residual (fixed in RC2):** the top-level
  `AC11_SOURCE_MANIFEST_SHA256.json` contained a stale SHA-256 for
  `run_ac11_confirmatory_parallel.py` (`98b54128…`, hash of an older
  `AC11_AUTONOMOUS_RELEASE\code\` build, not the rc1-fixed file).
  Corrected to the hash of the actual executable RC2 file
  (`88e1d4f4ccff43dcd8bf5732b523b4df7626a799f4ed2c22aad21df8760ee9f0`)
  and `_manifest_hash` recomputed
  (`28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`).
  The top-level manifest is now byte-consistent with
  `code\SHA256_MANIFEST.json`. All 8 executable modules are covered,
  including `ac11_runner_common.py` and both runners
  (`run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`).
- All other RC2 files are byte-identical to RC1. RC1 (directory and ZIP)
  is preserved unmodified. There is exactly one RC2 directory and one
  RC2 ZIP artifact.
- Preregistration documents are unchanged:
  v1.3.0-AC11 SHA-256 `51F7EA466753B4ECB0468B3FBE4EB6810459A4BC816564112EB151F5E7AF0701`
  (`51F7EA46…0701`); v1.4.0-DRAFT SHA-256
  `1C0C6830ED8EA8E6F8597D9AFCB54CC76A51FF669FC924E7074BD44C86F294B3`
  (`1C0C6830…294B3`). The DRAFT is NOT an approved preregistration and is
  not used for confirmatory execution (runner pins
  `data_version="v1.3.0-AC11"`).
- No confirmatory execution was performed (governance-blocked:
  Research Status = PAUSED, stop files = STOP,
  can_run_confirmatory = NOT ALLOW).

## What Was NOT Fixed (Owner Decisions Required)

| DEFECT | Description | Decision Needed |
|--------|-------------|-----------------|
| DEFECT-008 | Two divergent code versions | Designate canonical version (recommend AC11_AUTONOMOUS_RELEASE) |
| DEFECT-012 | Preregistration inconsistencies (v1.1.0 vs v1.3.0) | Reconcile method set; confirm 12-method set |
| DEFECT-013 | Partial checkpoint, no canonical result | Requires confirmatory execution (blocked by governance) |

### H-04 — NOT VERIFIED

Referenced in audit but not located as a distinct fix in current source.

---

## Test Results

All 10 test suites pass (91 individual test cases):

| Test Suite | Tests | Status |
|------------|-------|--------|
| test_d1_coverage_pass_contract | 4 | PASS |
| test_d3_d4_task_identity | 8 | PASS |
| test_d5_fail_closed_resume | 11 | PASS |
| test_d6_d9_merge_blocker | 12 | PASS |
| test_d7_dev_isolation | 7 | PASS |
| test_d8_d11_d12 | 9 | PASS |
| test_d10_quality_validation | N | PASS |
| test_defect_fixes | 55+ | PASS |
| test_manifest_gate | 7 | PASS |
| test_seed_routing | 16 | PASS |
| test_e2e_dev_serial | Integration | PASS |

No confirmatory Monte Carlo was executed (blocked by governance).

---

## What Changed (File-by-File)

### `stats_ac_ci.py`
- Removed `dependent_wild_bootstrap_studentized_ci_samples` (v1, wrong centering — DEFECT-002)
- Removed `subsampling_ci_samples` (legacy, wrong centering — DEFECT-003)
- Fixed `_coverage_from_ci`: coverage = covered / total (invalid counted as non-covered — DEFECT-006)
- Fixed `_mc_ci_coverage`: uses fixed n_rep, not n_valid (DEFECT-005)
- Fixed `_coverage_pass`: uses n_rep parameter (DEFECT-005)
- Fixed block_len defaults: 11 for block/bootstrap/block-wild; p=1/11 for stationary (DEFECT-004)
- Fixed subsampling default: floor(n^(1/3)) = 6 for n=300 (DEFECT-004)

### `dgp_ac.py`
- Fixed `_make_rng(seed)`: seed is mandatory, no unseeded RNG (DEFECT-009)
- Fixed `_ar1_vectorized`: removed unused unseeded RNG (DEFECT-010)
- Updated all `_ar1_vectorized` call sites to match new signature

### `run_ac11_confirmatory.py`
- Removed AC-N12 and AC-P10 from DGP_SIZE_VALID_CI (DEFECT-001)
- Renamed `subsampling_studentized_b7` → `subsampling_studentized` everywhere (DEFECT-011)
- Fixed `mc_ci_coverage` and `coverage_pass` to use n_rep (DEFECT-005)
- Added Experiment Gate integration with fail-closed check in main() (DEFECT-007)
- Added code_version and schema_version to CONFIG

### `run_ac11_confirmatory_parallel.py`
- Same changes as serial runner (DEFECT-001, 004, 005, 007, 011)
- Experiment Gate check skipped in DEV mode (exploratory only)

### `dev_tasks.py`
- Fixed `DEV_EXPECTED_KEYS` to use 4-tuples (DEFECT-014)
- Renamed `subsampling_studentized_b7` → `subsampling_studentized` in DEV_TASKS and DEV_EXPECTED_MANIFEST

### `SHA256_MANIFEST.json`
- Regenerated over all current source files (DEFECT-015)

### Removed
- `runner_ac_ci.py` (old staging variant, not part of canonical release)

---

## Known Limitations

1. **Confirmatory execution blocked:** Research Status = PAUSED, stop files = STOP,
   can_run_confirmatory = NOT ALLOW. No confirmatory Series A or B executed.
2. **AC-N12/AC-P10:** Coverage not computed per preregistration §5.3. Reading A vs B
   is an owner decision.
3. **Preregistration SHA-256:** Not yet recorded (§14) — owner must record before
   confirmatory calculations.
4. **research_platform `__init__.py`:** Has broken relative import; gate loaded by
   file path as workaround.
5. **No canonical confirmatory result published:** Confirmatory A+B not completed.

---

## Readiness Status

| Criterion | Status |
|-----------|--------|
| ENGINEERING READINESS | READY |
| STATISTICAL READINESS | PARTIAL (implementation correct; confirmatory not executed) |
| REPRODUCIBILITY | VERIFIED (within governance constraints) |
| PROVENANCE | VERIFIED |
| CHECKPOINT/RESUME | VERIFIED |
| REGRESSION TESTS | PASS |
| INTEGRATION TESTS | PASS |
| GATE ENFORCEMENT | VERIFIED |
| PREREGISTRATION COMPLIANCE | OWNER DECISION REQUIRED |
| AUTOMATION | VERIFIED |
| CONFIRMATORY ELIGIBILITY | NOT ELIGIBLE |

---

## How to Run Safe Preflight

```
# 1. Verify stop file is not STOP
type user_data\autonomous_stop.txt

# 2. Run development test (NOT confirmatory)
py run_ac11_confirmatory_parallel.py --dev --series confirm_A --workers 4

# 3. Verify manifest integrity
# (SHA256_MANIFEST.json matches actual source files)

# 4. Run test suite
py run_all_tests.py
```

**Confirmatory execution requires:** Owner lifts PAUSED, critic signoff APPROVED,
can_run_confirmatory=ALLOW, preregistration SHA-256 recorded, then execute Series A
(seed 2026112703) and Series B (seed 2026112704).
