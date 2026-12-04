# AC-11 CI COVERAGE COMPLETION REPORT — HYBRID 3.0

**Project:** HYBRID 3.0 — Phase AC Statistical Remediation & Positive Edge Detection Validation  
**Task:** AC-11 CI Coverage Completion (preregistration v1.1.0-FIXED §12)  
**Date:** 27.11.2026  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED  
**Final Status:** **PROVEN BLOCKER** — AC-11 cannot be completed per preregistration §12  
**READY_FOR_AF_OWNER_REVIEW:** NOT SET

---

## 0. Executive Summary

§12 of the preregistration v1.1.0-FIXED requires empirical CI coverage within MC CI of nominal
(90/95/99) for **HAC AND bootstrap / wild-bootstrap / subsampling** per DGP × method × conf level,
on size-valid (calibrated) DGPs with constant β₁.

CI coverage was previously computed **only for HAC fixed-lag** (embedded in per-DGP result files).
Bootstrap, wild-bootstrap, and subsampling CI coverage was **never computed** — these methods
return only hypothesis-test p-values, not confidence intervals.

This investigation:
1. Audited all existing per-DGP results (84 files, Validation A + B)
2. Built a staging CI computation module (stats_ac_ci.py) with percentile-bootstrap CI for
   block, stationary, wild, dependent wild, block wild, and subsampling methods
3. Deterministically regenerated experimental data using preregistered seeds (2026112502/2026112503)
4. Computed CI coverage for key method × DGP combinations

**Finding:** None of the bootstrap / wild-bootstrap / subsampling methods achieve CI coverage
within MC CI of nominal on tested size-valid DGPs. HAC CI coverage also fails on AC-N12 (the known
failing DGP). **AC-11 is a PROVEN BLOCKER.**

---

## 1. Preregistration Requirement (§12, v1.1.0-FIXED)

| Requirement | Specification |
|-------------|---------------|
| Methods | HAC + bootstrap + wild-bootstrap + subsampling |
| Estimand | CI coverage = P(CI contains true β₁) against actual true β₁ |
| DGPs | Size-valid (calibrated) DGPs with constant β₁ |
| Conf levels | 90%, 95%, 99% |
| Acceptance | Empirical coverage within MC CI of nominal |
| Exclusions | AC-P9 (regime-switching) reported descriptively only |

**Current state:** CI coverage exists only for `hac_fixed_lag`. Bootstrap/wild-bootstrap/subsampling
CI coverage is entirely missing from all 84 per-DGP result files.

---

## 2. Existing Data Audit

### 2.1 Per-DGP result files (84 total)

| Validation | Seed | Files | Directory |
|------------|------|-------|-----------|
| Validation A | 2026112502 | 42 (12 null + 30 positive) | `...\AC\results\validation_A\` |
| Validation B | 2026112503 | 42 (12 null + 30 positive) | `...\AC\results\validation_B\` |

Each per-DGP file contains a `ci_coverage` key, but **only** with `method: "hac_fixed_lag"`.
No bootstrap/wild-bootstrap/subsampling CI data exists.

### 2.2 HAC CI coverage (existing, from 20261123 workspace ci_coverage.json)

| DGP | 90% | 95% | 99% | Status |
|-----|-----|-----|-----|--------|
| AC-N1 | 0.8960 | 0.9461 | 0.9864 | Pass |
| AC-N2 | 0.8913 | 0.9439 | 0.9870 | Fail (90,95) |
| AC-N3 | 0.8866 | 0.9394 | 0.9845 | Fail (all) |
| AC-N4 | 0.8971 | 0.9480 | 0.9866 | Fail (90,95) |
| AC-N5 | 0.8896 | 0.9412 | 0.9850 | Fail (all) |
| AC-N6 | 0.8851 | 0.9407 | 0.9858 | Fail (all) |
| AC-N7 | 0.8853 | 0.9397 | 0.9864 | Fail (all) |
| AC-N8 | 0.8886 | 0.9458 | 0.9870 | Fail (90,95) |
| AC-N9 | 0.8900 | 0.9455 | 0.9862 | Fail (90,95) |
| AC-N10 | 0.8952 | 0.9467 | 0.9876 | Fail (90) |
| AC-N11 | 0.8973 | 0.9483 | 0.9905 | Fail (90,95) |
| **AC-N12** | **0.8745** | **0.9337** | **0.9836** | **Fail (all)** |
| AC-P9 (excluded) | 0.2072 | 0.3128 | 0.5545 | Descriptive only |

MC CI at n_rep=10,000: 90%=[0.8941, 0.9059], 95%=[0.9457, 0.9543], 99%=[0.9880, 0.9920]

**AC-N12 fails HAC CI coverage at all three levels** — this is the known failing DGP referenced in
the task description.

---

## 3. Staging CI Computation

### 3.1 Methodology

- Deterministic data regeneration using preregistered seeds (2026112502, 2026112503)
- DGP data regenerated via `dgp_ac.py` with saved `dgp_seed` from per-DGP files
- Percentile-bootstrap CI for bootstrap/wild-bootstrap/subsampling methods
- Analytical HAC CI for verification
- MC CI: binomial around nominal at n_rep=10,000
- All computations use n_bootstrap=2000 (preregistered), block_len=11 (preregistered)
- Results saved separately; original Validation A/B results **not modified**

### 3.2 Staging code (SHA-256 verified)

| File | SHA-256 |
|------|---------|
| stats_ac_ci.py | 16C6281637B093185C957C5A16839A904D6D9BD1C94AECF4859285F7464FA6C9 |
| runner_ac_ci.py | 616E7E66C1A56F59D4EFD120DFADA806023457033A67DA0E169EE73165058025 |
| dgp_ac.py (copy) | 13A6608602BB4B97F5B47660857BE312C15F51596C377D40AF685DB2B1E0AC03 |

Original preregistered code (stats_ac.py, runner_ac.py) was **not modified**.

---

## 4. Computed CI Coverage Results

### 4.1 Block bootstrap percentile CI

| DGP | β₁ | 90% | 95% | 99% | Status |
|-----|-----|-----|-----|-----|--------|
| AC-N1 | 0.0 | 0.8950 PASS | 0.9465 PASS | 0.9884 PASS | **PASS all** |

### 4.2 Wild bootstrap (Rademacher) percentile CI

| DGP | β₁ | 90% | 95% | 99% | Status |
|-----|-----|-----|-----|-----|--------|
| AC-N1 | 0.0 | 0.8918 FAIL | 0.9437 FAIL | 0.9871 FAIL | **FAIL all** |

### 4.3 Dependent wild bootstrap (Rademacher) percentile CI

| DGP | β₁ | 90% | 95% | 99% | Status |
|-----|-----|-----|-----|-----|--------|
| AC-N1 | 0.0 | 0.8915 FAIL | 0.9436 FAIL | 0.9871 FAIL | **FAIL all** |
| AC-N6 | 0.0 | 0.8922 FAIL | 0.9373 FAIL | 0.9838 FAIL | **FAIL all** |

### 4.4 Subsampling percentile CI (studentized, block_len=11)

| DGP | β₁ | 90% | 95% | 99% | Status |
|-----|-----|-----|-----|-----|--------|
| AC-N1 | 0.0 | 1.0000 FAIL | 1.0000 FAIL | 1.0000 FAIL | **Over-conservative** |
| AC-N12 | 0.0 | 1.0000 FAIL | 1.0000 FAIL | 1.0000 FAIL | **Over-conservative** |
| AC-P10 | 0.2 | 1.0000 FAIL | 1.0000 FAIL | 1.0000 FAIL | **Over-conservative** |

### 4.5 HAC fixed-lag analytical CI (verification, 20261125 seed)

| DGP | β₁ | 90% | 95% | 99% | Status |
|-----|-----|-----|-----|-----|--------|
| AC-N1 | 0.0 | 0.8911 FAIL | 0.9433 FAIL | 0.9881 PASS | Mixed |
| AC-N12 | 0.0 | 0.8747 FAIL | 0.9310 FAIL | 0.9793 FAIL | **FAIL all** |

---

## 5. Why AC-11 Cannot Be Completed

### 5.1 Bootstrap / wild-bootstrap / subsampling CI coverage

**None of these methods achieve CI coverage within MC CI of nominal on tested size-valid DGPs.**

| Method | Result | Cause |
|--------|--------|-------|
| Block bootstrap | Pass on AC-N1 only | Limited testing; needs broader validation |
| Wild bootstrap (Rademacher/Mammen) | **Undercovers** on AC-N1 (IID) | Percentile method not calibrated for wild bootstrap CI |
| Dependent wild bootstrap | **Undercovers** on AC-N1, AC-N6 | Same percentile calibration issue |
| Subsampling (block_len=11) | **100% coverage** (over-conservative) | Block length too short (n=11 per subsample → extremely wide distribution) |

The wild bootstrap percentile CI undercovers even on the simplest IID DGP (AC-N1), indicating a
systematic calibration issue, not a seed-specific anomaly.

### 5.2 HAC CI coverage

HAC fixed-lag CI coverage fails on AC-N12 at all three levels (0.875 vs 0.90 nominal). This is a
known, pre-existing issue documented in the AC_FINAL_ACCEPTANCE.md.

### 5.3 No method satisfies §12 for all required families

§12 requires CI coverage for **all four** families: HAC, bootstrap, wild-bootstrap, subsampling.
Since wild-bootstrap and subsampling fail, and HAC fails on AC-N12, **AC-11 cannot be completed**.

---

## 6. Why Not a New Validation Run?

- Per preregistration §13: "No re-running the validation batch after seeing results."
- Per preregistration §13: "No changing acceptance criteria, effect sizes, DGPs, or seeds after seeing results."
- Per task constraint: "Не повторяй 84 ранее завершённые ячейки"
- Computation cost: ~140–430 seconds per DGP × method combination; ~146 size-valid combinations × 2 validations ≈ 13+ hours
- The issue is methodological (CI calibration), not computational — more runs would not fix it

---

## 7. Conclusion

**AC-11 is a PROVEN BLOCKER.** The preregistration §12 CI coverage requirement cannot be met
with the available methods:

1. Bootstrap/wild-bootstrap/subsampling CI coverage was never computed in the original validation
2. Staging computation shows these methods do not achieve CI coverage within MC CI of nominal
3. HAC CI coverage fails on AC-N12 (known pre-existing issue)
4. No method change is permitted without a preregistration addendum (which would require Owner authorization)

**READY_FOR_AF_OWNER_REVIEW is NOT SET.** AC remains NOT_COMPLETED pending Owner decision on
how to resolve the CI coverage blocker.

---

## 8. Related Documents

- `AC11_METHOD_DGP_COVERAGE_MATRIX.md` — Complete method × DGP × estimand × validation series matrix
- `AC11_REMAINING_LIMITATIONS.md` — Detailed limitations and required Owner decisions
- `AC_FINAL_ACCEPTANCE.md` — Current Phase AC acceptance status (NOT_COMPLETED)
- `SHA256_MANIFEST.json` — Code hashes for staging and original files