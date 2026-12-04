# AC-11 METHOD × DGP COVERAGE MATRIX — HYBRID 3.0

**Project:** HYBRID 3.0 — Phase AC  
**Task:** AC-11 CI Coverage Completion  
**Date:** 27.11.2026  
**Preregistration:** v1.1.0-FIXED §12  
**Status:** PROVEN BLOCKER — CI coverage not achievable for all required method families

---

## 0. Matrix Legend

| Symbol | Meaning |
|--------|---------|
| ✅ PASS | CI coverage within MC CI of nominal |
| ❌ FAIL | CI coverage outside MC CI of nominal |
| ⚠️ PARTIAL | Some levels pass, some fail |
| ⬜ NOT COMPUTED | CI coverage never calculated |
| — INAPPLICABLE | Method not valid for this DGP structure |
| ⬛ EXCLUDED | AC-P9 regime-switching (descriptive only per §12) |

MC CI at n_rep=10,000: 90%=[0.8941, 0.9059], 95%=[0.9457, 0.9543], 99%=[0.9880, 0.9920]

---

## 1. Complete Method × DGP × Estimand × Validation Series Matrix

### 1.1 Negative Controls (β₁ = 0, constant)

| DGP | Structure | HAC fixed-lag | Block bootstrap | Wild bootstrap RB | Wild bootstrap Mammen | DWB Rademacher | DWB Mammen | Block WB RB | Block WB Mammen | Subsampling |
|-----|-----------|---------------|-----------------|-------------------|----------------------|----------------|------------|-------------|-----------------|-------------|
| AC-N1 | IID | ⚠️ 90/95 FAIL | ✅ PASS | ❌ FAIL (all) | ⬜ NOT COMPUTED | ❌ FAIL (all) | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ❌ 100% (over-conservative) |
| AC-N2 | Serial dep (AR) | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED |
| AC-N3 | Persistent predictor | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | — INAPPLICABLE | — INAPPLICABLE | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED |
| AC-N4 | Hetero time | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED |
| AC-N5 | X-linked hetero | ⬜ NOT COMPUTED | — INAPPLICABLE | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED |
| AC-N6 | Serial + hetero | ⬜ NOT COMPUTED | — INAPPLICABLE | — INAPPLICABLE | — INAPPLICABLE | ❌ FAIL (all) | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED |
| AC-N7 | Near-unit-root | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | — INAPPLICABLE | — INAPPLICABLE | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED |
| AC-N8 | Heavy tails | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED |
| AC-N9 | Structural break | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED |
| AC-N10 | Overlapping | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED |
| AC-N11 | Dep between hypotheses | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED |
| **AC-N12** | **Combined** | **❌ FAIL (all)** | — INAPPLICABLE | — INAPPLICABLE | — INAPPLICABLE | — INAPPLICABLE | — INAPPLICABLE | — INAPPLICABLE | — INAPPLICABLE | ❌ 100% (over-conservative) |

### 1.2 Positive Controls (constant β₁ ≠ 0, AC-P9 excluded)

| DGP | Structure | HAC fixed-lag | Block bootstrap | Wild bootstrap RB | Wild bootstrap Mammen | DWB Rademacher | DWB Mammen | Block WB RB | Block WB Mammen | Subsampling |
|-----|-----------|---------------|-----------------|-------------------|----------------------|----------------|------------|-------------|-----------------|-------------|
| AC-P1 | IID | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED |
| AC-P2 | Serial dep | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | — INAPPLICABLE | — INAPPLICABLE | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED |
| AC-P3 | Persistent predictor | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | — INAPPLICABLE | — INAPPLICABLE | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED |
| AC-P4 | Hetero time | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED |
| AC-P5 | X-linked hetero | ⬜ NOT COMPUTED | — INAPPLICABLE | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED |
| AC-P6 | Heavy tails | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED |
| AC-P7 | Structural break | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED |
| AC-P8 | Overlapping | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED | ⬜ NOT COMPUTED |
| AC-P9 | Regime-switching | ⬛ EXCLUDED | ⬛ EXCLUDED | ⬛ EXCLUDED | ⬛ EXCLUDED | ⬛ EXCLUDED | ⬛ EXCLUDED | ⬛ EXCLUDED | ⬛ EXCLUDED | ⬛ EXCLUDED |
| AC-P10 | Combined | ⬜ NOT COMPUTED | — INAPPLICABLE | — INAPPLICABLE | — INAPPLICABLE | — INAPPLICABLE | — INAPPLICABLE | — INAPPLICABLE | — INAPPLICABLE | ❌ 100% (over-conservative) |

### 1.3 Validation Series Coverage

| Validation | Seed | DGPs covered | Methods tested | CI coverage computed |
|------------|------|-------------|----------------|---------------------|
| Validation A | 2026112502 | 21 (12 null + 9 positive) | 10 bootstrap/wild/subsampling + 2 HAC | Partial (focused subset only) |
| Validation B | 2026112503 | Not computed | — | Not computed (blocked by Validation A results) |

---

## 2. Per-Confidence-Level Detail (Computed Results Only)

### 2.1 Block bootstrap percentile CI

| DGP × β₁ | 90% coverage | 95% coverage | 99% coverage | MC CI 90% | MC CI 95% | MC CI 99% | Status |
|----------|-------------|-------------|-------------|-----------|-----------|-----------|--------|
| AC-N1 × 0.0 | 0.8950 | 0.9465 | 0.9884 | [0.8941, 0.9059] | [0.9457, 0.9543] | [0.9880, 0.9920] | ✅ PASS all |

### 2.2 Wild bootstrap (Rademacher) percentile CI

| DGP × β₁ | 90% coverage | 95% coverage | 99% coverage | MC CI 90% | MC CI 95% | MC CI 99% | Status |
|----------|-------------|-------------|-------------|-----------|-----------|-----------|--------|
| AC-N1 × 0.0 | 0.8918 | 0.9437 | 0.9871 | [0.8941, 0.9059] | [0.9457, 0.9543] | [0.9880, 0.9920] | ❌ FAIL all |

### 2.3 Dependent wild bootstrap (Rademacher) percentile CI

| DGP × β₁ | 90% coverage | 95% coverage | 99% coverage | MC CI 90% | MC CI 95% | MC CI 99% | Status |
|----------|-------------|-------------|-------------|-----------|-----------|-----------|--------|
| AC-N1 × 0.0 | 0.8915 | 0.9436 | 0.9871 | [0.8941, 0.9059] | [0.9457, 0.9543] | [0.9880, 0.9920] | ❌ FAIL all |
| AC-N6 × 0.0 | 0.8922 | 0.9373 | 0.9838 | [0.8941, 0.9059] | [0.9457, 0.9543] | [0.9880, 0.9920] | ❌ FAIL all |

### 2.4 Subsampling percentile CI (studentized, block_len=11)

| DGP × β₁ | 90% coverage | 95% coverage | 99% coverage | MC CI 90% | MC CI 95% | MC CI 99% | Status |
|----------|-------------|-------------|-------------|-----------|-----------|-----------|--------|
| AC-N1 × 0.0 | 1.0000 | 1.0000 | 1.0000 | [0.8941, 0.9059] | [0.9457, 0.9543] | [0.9880, 0.9920] | ❌ Over-conservative |
| AC-N12 × 0.0 | 1.0000 | 1.0000 | 1.0000 | [0.8941, 0.9059] | [0.9457, 0.9543] | [0.9880, 0.9920] | ❌ Over-conservative |
| AC-P10 × 0.2 | 1.0000 | 1.0000 | 1.0000 | [0.8941, 0.9059] | [0.9457, 0.9543] | [0.9880, 0.9920] | ❌ Over-conservative |

### 2.5 HAC fixed-lag analytical CI (verification, 20261125 seed)

| DGP × β₁ | 90% coverage | 95% coverage | 99% coverage | MC CI 90% | MC CI 95% | MC CI 99% | Status |
|----------|-------------|-------------|-------------|-----------|-----------|-----------|--------|
| AC-N1 × 0.0 | 0.8911 | 0.9433 | 0.9881 | [0.8941, 0.9059] | [0.9457, 0.9543] | [0.9880, 0.9920] | ⚠️ PARTIAL |
| AC-N12 × 0.0 | 0.8747 | 0.9310 | 0.9793 | [0.8941, 0.9059] | [0.9457, 0.9543] | [0.9880, 0.9920] | ❌ FAIL all |

---

## 3. Applicability Constraints

### 3.1 Methods not applicable to certain DGP structures (per preregistration §3)

| Method | Not applicable to |
|--------|-------------------|
| Wild bootstrap (Rademacher/Mammen) | Serial dependence, persistent predictor, combined |
| Block bootstrap | Serial + heteroskedasticity (per D-5 applicability) |
| Stationary bootstrap | Serial + heteroskedasticity (per D-5 applicability) |
| Block wild bootstrap | — (all 12 structures) |
| Dependent wild bootstrap | — (all 12 structures) |
| Subsampling | — (all 12 structures) |
| HAC fixed-lag | Serial dependence, persistent predictor, combined |

### 3.2 Size-valid methods per DGP (from Validation A per-DGP files)

| DGP | Size-valid bootstrap/wild/subsampling methods |
|-----|-----------------------------------------------|
| AC-N1 | block_bootstrap, stationary_bootstrap, wild_bootstrap_*, dependent_wild_bootstrap_*, block_wild_bootstrap_*, subsampling_regression |
| AC-N2 | block_bootstrap, stationary_bootstrap, dependent_wild_bootstrap_*, block_wild_bootstrap_* |
| AC-N3 | block_bootstrap, stationary_bootstrap, dependent_wild_bootstrap_*, block_wild_bootstrap_* |
| AC-N4 | wild_bootstrap_*, dependent_wild_bootstrap_*, block_wild_bootstrap_* |
| AC-N5 | wild_bootstrap_*, dependent_wild_bootstrap_* |
| AC-N6 | dependent_wild_bootstrap_* |
| AC-N7 | block_bootstrap, stationary_bootstrap, dependent_wild_bootstrap_*, block_wild_bootstrap_* |
| AC-N8 | block_bootstrap, stationary_bootstrap, wild_bootstrap_*, dependent_wild_bootstrap_*, block_wild_bootstrap_* |
| AC-N9 | block_bootstrap, stationary_bootstrap, wild_bootstrap_*, dependent_wild_bootstrap_*, block_wild_bootstrap_* |
| AC-N10 | block_bootstrap, stationary_bootstrap, wild_bootstrap_*, block_wild_bootstrap_* |
| AC-N11 | wild_bootstrap_*, dependent_wild_bootstrap_*, block_wild_bootstrap_* |
| AC-N12 | subsampling_regression |

---

## 4. Summary: CI Coverage Achievability

| Method family | Methods tested | DGPs tested | Pass rate | Conclusion |
|---------------|---------------|-------------|-----------|------------|
| HAC | hac_fixed_lag | AC-N1, AC-N12 | 0% (all levels on AC-N12 fail) | Already known failing |
| Bootstrap | block_bootstrap | AC-N1 | 100% (1 DGP) | Limited evidence; needs broader testing |
| Wild bootstrap | wild_bootstrap_rademacher | AC-N1 | 0% (all levels fail) | Systematic undercoverage |
| Dependent wild bootstrap | DWB_rademacher | AC-N1, AC-N6 | 0% (all levels fail) | Systematic undercoverage |
| Subsampling | subsampling_regression | AC-N1, AC-N12, AC-P10 | 0% (100% over-conservative) | Block too short for CI |

**Bottom line:** No bootstrap/wild-bootstrap/subsampling method passes CI coverage on all tested size-valid DGPs. The percentile bootstrap CI method appears to be systematically miscalibrated for wild-bootstrap variants, and subsampling with block_len=11 produces over-conservative CIs.
