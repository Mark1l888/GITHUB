# AC11 C06 Sandwich Defect — Development Correction and Deterministic Verification

**Project:** HYBRID 3.0 — AC-11  
**Component:** C06 sandwich covariance (C06-B, C06-A, C06-SIMPLE, C06-ORACLE, C06-C)  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED  
**Date:** 30.11.2026  
**Task:** Development correction and deterministic verification ONLY — no Monte Carlo, no Validation A/B, no new seeds, no governance changes, no frozen production modifications.

---

## 0. Executive Verdict

**FINAL VERDICT: DEVELOPMENT_CORRECTION_VERIFIED**

The corrected sandwich estimator (meat = S′S from full per-observation score vectors; bread = Jacobian A = −∑∂s/∂β′) has been implemented in an isolated development copy and verified against an independent reference implementation on 99 deterministic checks across three fixtures (base, correlated regressors, HAC with nonzero autocovariances). All checks pass.

The production implementation has two confirmed defects:
1. **Double-X in meat:** `score_slope` already contains the regressor xᵢ, but `_white_sandwich`/`_hac_sandwich` multiply by X again, producing x⁴ instead of x² for the slope element and incorrect values for all meat elements.
2. **Bread ≠ Jacobian:** Production Bread B = X′WX (IRLS weights) is not the estimating-equation Jacobian A = −∑∂s/∂β′ and is not proportional to it.

Point estimates β are unaffected (they come from t-IRLS, separate from the sandwich). Covariance, SE, t-statistics, p-values, Type I error, CI coverage — all invalidated for all C06 variants using this sandwich logic.

---

## 1. Preserved Frozen State

Before any development work, the following was verified:

| Item | Path | SHA-256 | Status |
|------|------|---------|--------|
| Production source | `research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\code\c06_feasible_variants.py` | `2E0052193C99241F58C45A0C02FD7D5555E9E820CD946EEC54050F9202F598C3` | Matches frozen reference ✓ |
| Independent reproduction | `research_staging\PHASE19_C06B_FINAL_QUALIFICATION\code\c06b_independent_reproduction.py` | `7FF02F1BC76F06A668A3535BE7614AC21085BBC724DFABE8E8867F2BC83AF1C8` | Matches frozen reference ✓ |
| Microtest code | `ac11_sandwich_microtest.py` | `5CAC894945369AAC856373D352BEFD26B007C50EF9EE9995C0F6E46B20C132D8` | Recorded ✓ |

- No frozen production source was modified.
- No preregistration or governance files were modified.
- No Monte Carlo, Validation A/B, confirmatory experiments, or new seeds were used.
- All work is in an isolated development copy: `ac11_c06_dev_correction/`

---

## 2. Estimating-Equation Reconstruction

### 2.1 Per-observation score vector

After quasi-differencing (drop first observation, n★ = n − 1), for each observation t:

- Residual: u*ₜ = y*ₜ − β₀ − β₁x*ₜ
- Conditional scale: σ̂ₜ (estimated from data), df̂ (estimated by MoM)
- Denominator: Dₜ = df̂·σ̂ₜ² + u*ₜ²
- Design row: X*ₜ = [1, x*ₜ] (k = 2)

**Full score vector (k = 2):**

sₜ = (df̂ + 1) · u*ₜ · X*ₜ / Dₜ,   shape (k,)

Component form:
- sₜ[0] = (df̂+1)·u*ₜ·1 / Dₜ  (intercept component)
- sₜ[1] = (df̂+1)·u*ₜ·x*ₜ / Dₜ  (slope component)

The full score matrix S has shape (n★, k) with S[t, :] = sₜ.

The scalar `score_slope` in the production code is **already** sₜ[1] — it contains x*ₜ. This was confirmed by the microtest: `score_slope == S[:, 1]` → True.

### 2.2 Jacobian of the score

u*ₜ = y*ₜ − β₀ − β₁x*ₜ, so ∂u*ₜ/∂β′ = −X*ₜ (row vector).

Dₜ = df·σ̂ₜ² + u*ₜ², so ∂Dₜ/∂β′ = −2u*ₜX*ₜ.

∂sₜ/∂β′ = (df+1) · X*ₜ · ∂(u/D)/∂β′

∂(u/D)/∂β′ = ((∂u)D − u(∂D)) / D²
            = ((−X′)D − u(−2uX′)) / D²
            = X′ · (2u² − D) / D²
            = X′ · (u² − df·σ²) / D²

**Per-observation Jacobian (k × k):**

∂sₜ/∂β′ = (df+1) · (u*ₜ² − df·σ̂ₜ²) / Dₜ² · X*ₜ · X*ₜ′

### 2.3 Sensitivity matrix A (with implementation sign convention)

A = −∑ₜ ∂sₜ/∂β′

**A = ∑ₜ (df+1) · (df·σ̂ₜ² − u*ₜ²) / Dₜ² · X*ₜ · X*ₜ′**, shape (k, k)

This is the estimating-equation Jacobian (sensitivity matrix) used as the sandwich bread.

### 2.4 Production Bread (defective)

B = X*′ W X* = ∑ₜ wₜ · X*ₜ · X*ₜ′, where wₜ = (df+1)/Dₜ

**B = ∑ₜ (df+1)/Dₜ · X*ₜ · X*ₜ′**, shape (k, k)

### 2.5 Bread ≠ Jacobian

Comparing coefficients at X*ₜX*ₜ′:
- Bread:      (df+1) / Dₜ
- Jacobian A: (df+1)·(df·σ² − u²) / Dₜ²

Ratio A/B = (df·σ² − u²)/Dₜ — observation-dependent, not constant. **B ≠ A and B is not proportional to A.**

Numerical confirmation (base fixture): B/A element-wise = [[1.227, 1.426],[1.426, 1.197]], not constant.

### 2.6 Correct White Meat

M[j,l] = ∑ₜ sₜ[j] · sₜ[l] = S′S, where S is the full (n★, k) score matrix.

**M_correct = S′S**, shape (k, k)

For the slope element (j=l=1): M[1,1] = ∑ₜ [(df+1)·uₜ/Dₜ]² · x*ₜ² — correct power x².

### 2.7 Correct HAC Meat

M_HAC = ∑ₜ sₜ·sₜ′ + 2·∑_{l=1}^{L} (1 − l/(L+1)) · ∑ₜ sₜ·sₜ₋ₗ′

where sₜ are full k-dimensional score vectors. Shape (k, k).

Boundary observations: for lag l, only pairs (t, t−l) with both indices in range are included (standard Newey-West treatment). The weight (1 − l/(L+1)) downweights higher lags.

### 2.8 Production Meat (defective)

M_bug[j,l] = ∑ₜ score_slopeₜ² · X*ₜ[j] · X*ₜ[l]

where score_slopeₜ = sₜ[1] = (df+1)·u*ₜ·x*ₜ/Dₜ (already contains x*).

Therefore: M_bug[j,l] = ∑ₜ [(df+1)·uₜ/Dₜ]² · x*ₜ² · X*ₜ[j] · X*ₜ[l]

- Slope element (1,1): ∑ₜ [(df+1)·u/D]² · x⁴ — **x⁴ instead of x²** (double multiplication by x)
- Intercept element (0,0): ∑ₜ [(df+1)·u/D]² · x² — uses slope score instead of intercept score, plus extra x²
- Cross element (0,1): ∑ₜ [(df+1)·u/D]² · x³ — instead of correct ∑ₜ [(df+1)·u/D]² · x

### 2.9 Resulting covariance estimator

**Corrected:** V = A⁻¹ · M · A⁻¹′ where A = Jacobian, M = S′S (White) or M_HAC (HAC)

Since A and M are symmetric: V = A⁻¹ · M · A⁻¹

Normalization: Both A and M are sums over n observations (not means), so V scales correctly as 1/n. When n doubles, A and M both double, so V halves — correct for estimator variance.

---

## 3. Old versus Corrected Formulas

| Component | Production (defective) | Corrected (development) |
|-----------|----------------------|------------------------|
| Score input to sandwich | Scalar `score_slope` = sₜ[1] (contains x) | Full vector sₜ (k-vector, contains x) |
| Meat (White) | M = X′ diag(score_slope²) X | M = S′S = ∑ₜ sₜ·sₜ′ |
| Meat (HAC) | M = X′diag(slope²)X + 2∑ wₗ∑ s_t·s_{t-l}·x_t·x_{t-l}′ | M = ∑ₜ sₜ·sₜ′ + 2∑ wₗ∑ₜ sₜ·sₜ₋ₗ′ (full vectors) |
| Bread | B = X′WX (IRLS weights w=(df+1)/D) | A = −∑∂s/∂β′ = ∑(df+1)(dfσ²−u²)/D²·xx′ |
| Sandwich | V = B⁻¹ M_bug B⁻¹ | V = A⁻¹ M A⁻¹′ |
| SE extraction | sqrt(V[1,1]) only | sqrt(diag(V)) all coefficients |

---

## 4. Implementation Changes (Development Copy)

**File:** `ac11_c06_dev_correction/c06_feasible_variants_dev.py` (isolated copy of frozen source)

### 4.1 `_t_irls_and_scores`
- Now returns 6 values instead of 5: `(beta, u, w_final, score, bread_irls, jac_bread)`
- `bread_irls` = X′WX (kept for reference, not used in corrected sandwich)
- `jac_bread` = A = −∑∂s/∂β′ = ∑(df+1)(dfσ²−u²)/D²·xx′ (new, used as sandwich bread)
- Full `score` matrix (n★, k) was already computed; now returned and used

### 4.2 `_white_sandwich`
- Signature changed: `(X_star, score, jac_bread)` instead of `(X_star, score_slope, bread)`
- Meat: `S′S` from full score matrix (no X multiplication)
- Bread: `jac_bread` (Jacobian) instead of IRLS bread
- Returns SE for all k coefficients (not just slope)

### 4.3 `_hac_sandwich`
- Signature changed: `(X_star, score, jac_bread, lag)` instead of `(X_star, score_slope, bread, lag)`
- Meat: full k-dimensional score vectors in all cross-products, including lag terms
- Boundary: for lag l, only pairs with both indices in range (standard Newey-West)
- Bread: `jac_bread` (Jacobian)
- Returns SE for all k coefficients

### 4.4 `run_c06_feasible_core`
- Uses `score` (full matrix) and `jac_bread` from `_t_irls_and_scores`
- Removed redundant `score_slope` recomputation (was duplicating `score[:, :, 1]`)
- Passes full score and jac_bread to sandwich functions

### 4.5 `_c06_oracle_pipeline`
- Same corrections: full score vector, Jacobian bread, S′S meat
- Removed scalar `score_slope` and `X′diag(score²)X` construction

### 4.6 `run_c06_simple_feasible`
- Updated to use new 6-tuple return from `_t_irls_and_scores`
- Uses `_white_sandwich` with full score and jac_bread

### 4.7 Unchanged
- Point estimation (t-IRLS beta computation) — unchanged
- Scale estimators (oracle, simple, parametric, flexible BIC, Lasso) — unchanged
- df estimation (MoM) — unchanged
- AR(1) estimation — unchanged
- Quasi-differencing — unchanged
- Core metrics (compute_core_metrics) — unchanged
- Variant runners (run_c06_oracle, run_c06_a, run_c06_b, run_c06_c) — unchanged interfaces

---

## 5. Deterministic Test Methodology and Results

### 5.1 Test file

`ac11_c06_dev_correction/test_sandwich_correction.py`

### 5.2 Fixtures (all deterministic, no RNG)

| Fixture | n | k | df | sigma2 | x values | Purpose |
|---------|---|---|----|--------|----------|---------|
| Base | 8 | 2 | 5.0 | 1.0 | [−2.5, −1.5, −0.5, 0.5, 1.0, 1.5, 2.0, 3.0] | Primary defect verification (Var(x) = 2.96 ≠ 1) |
| Correlated | 10 | 2 | 5.0 | 1.0 | [1, 2, ..., 10] | Correlated regressor, non-trivial design |
| HAC | 12 | 2 | 4.0 | 1.5 | [−3, −2, ..., 8] | Nonzero HAC autocovariances, different df/sigma2 |

### 5.3 Test coverage (all 12 required test types)

| # | Test | Status |
|---|------|--------|
| 1 | Full score-vector comparison vs independent reference | PASS |
| 2 | Full Jacobian vs central finite differences | PASS |
| 3 | White meat comparison (all diagonal + off-diagonal) | PASS |
| 4 | HAC meat comparison (nonzero lags + off-diagonals) | PASS |
| 5 | Bread vs independently calculated Jacobian | PASS |
| 6 | Final covariance vs independent reference | PASS |
| 7 | Standard error for every coefficient | PASS |
| 8 | Positive-definiteness / symmetry | PASS |
| 9 | Parameterization and normalization (1/n scaling) | PASS |
| 10 | Scale transformation (x→0.5x, x→2x, multi-regressor) | PASS |
| 11 | Old implementation reproduces defect | PASS (defect confirmed) |
| 12 | Corrected implementation eliminates defect | PASS (defect eliminated) |

### 5.4 Complete results

**99 total checks, 99 passed, 0 failed** across all 3 fixtures.

Key numerical results (base fixture):

| Quantity | Production (buggy) | Corrected (reference) |
|----------|-------------------|----------------------|
| M[0,0] | 13.6643977671 | 4.8081000456 |
| M[0,1] | 15.1255734890 | 3.1818267018 |
| M[1,1] | 72.8003965639 | 13.6643977671 |
| Bread B | [[8.658, 3.551],[3.551, 27.713]] | A = [[7.056, 2.491],[2.491, 23.158]] |
| SE(intercept) | 0.4039949012 | 0.3048441834 |
| SE(slope) | 0.3015604925 | 0.1556009638 |
| Cov(intercept,slope) | 0.0045832457 | 0.0008980404 |

Scale transformation (slope SE):
- c=0.5: corrected SE = 0.3112019277 (= 0.1556/0.5 ✓); production SE = 0.3015604925 (invariant ✗)
- c=1.0: corrected SE = 0.1556009638; production SE = 0.3015604925
- c=2.0: corrected SE = 0.0778004819 (= 0.1556/2.0 ✓); production SE = 0.3015604925 (invariant ✗)

Full test output captured in: `ac11_c06_dev_correction/test_output.txt`

---

## 6. Variant-Level Impact

All five C06 variants use the defective sandwich construction:

| Variant | File / Function | cov_method | Defective White? | Defective HAC? | Bread affected? | Point estimates independent? | Outputs invalidated |
|---------|----------------|------------|------------------|----------------|-----------------|------------------------------|---------------------|
| C06-B | `run_c06_b` → `run_c06_feasible_core` → `_white_sandwich` | white | Yes | N/A | Yes (B≠A) | Yes (t-IRLS separate) | Cov, SE, t, p, Type I, CI, coverage |
| C06-A | `run_c06_a` → `run_c06_feasible_core` → `_white_sandwich` | white | Yes | N/A | Yes (B≠A) | Yes (t-IRLS separate) | Cov, SE, t, p, Type I, CI, coverage |
| C06-SIMPLE | `run_c06_simple_feasible` → `_white_sandwich` | white | Yes | N/A | Yes (B≠A) | Yes (t-IRLS separate) | Cov, SE, t, p, Type I, CI, coverage |
| C06-ORACLE | `_c06_oracle_pipeline` (inline logic) | white | Yes | N/A | Yes (B≠A) | Yes (t-IRLS separate) | Cov, SE, t, p, Type I, CI, coverage |
| C06-C | `run_c06_c` → `run_c06_feasible_core` → `_hac_sandwich` | hac (L=7) | N/A | Yes | Yes (B≠A) | Yes (t-IRLS separate) | Cov, SE, t, p, Type I, CI, coverage |

**All variants are affected** — both White and HAC use the same defective `score_slope × X′diag(…)X` construction. No variant has a distinct implementation requiring separate analysis; all share the same helper functions with the same defect.

**Invalidated outputs:** covariance matrix, standard errors, t-statistics, p-values, Type I error rates, confidence interval coverage, SE/empSD ratio, t_SD — everything derived from the sandwich covariance.

**Not invalidated:** point estimates β̂ (from t-IRLS), scale estimation, df estimation, AR(1) estimation, quasi-differencing — these are logically separate from the sandwich defect.

---

## 7. Mathematical Correctness Summary

### 7.1 Corrected formulas

**Score:** sₜ = (df+1)·u*ₜ·X*ₜ/Dₜ, Dₜ = df·σ̂ₜ² + u*ₜ²

**Jacobian bread:** A = ∑ₜ (df+1)·(df·σ̂ₜ² − u*ₜ²)/Dₜ² · X*ₜ·X*ₜ′

**White meat:** M = S′S = ∑ₜ sₜ·sₜ′

**HAC meat:** M = ∑ₜ sₜ·sₜ′ + 2·∑_{l=1}^{L}(1−l/(L+1))·∑ₜ sₜ·sₜ₋ₗ′

**Covariance:** V = A⁻¹·M·A⁻¹′

**SE:** SE(j) = √V[j,j]

### 7.2 Verification evidence

- Analytic Jacobian matches central finite differences (all 4 elements, tol 1e-4)
- Dev meat S′S matches reference element-by-element
- Dev V matches reference V element-by-element
- Dev SE matches reference SE for both coefficients
- V is symmetric and positive definite (all eigenvalues > 0)
- V scales as 1/n when sample doubles (correct normalization)
- SE scales as 1/c when x → c·x (correct slope parameterization); intercept SE unchanged
- Multi-regressor scaling: each coefficient's SE scales inversely with its regressor's scale
- Production (buggy) SE differs from corrected SE on all elements (defect confirmed)
- Corrected SE matches reference on all elements (defect eliminated)

### 7.3 Limitations

- Verification is deterministic on small fixed fixtures (n=8, 10, 12). It proves the mathematical defect and the correctness of the correction, but does not quantify bias magnitude in full Monte Carlo at n=300 (Monte Carlo is outside this task's scope).
- The choice of Jacobian bread vs IRLS bread is a theoretical decision; the corrected implementation uses the Jacobian as the theoretically correct sandwich bread. The empirical impact on finite-sample SE/empSD at n=300 is not quantified here.
- HAC with L=7 (C06-C) was previously found to fail catastrophically (Type I = 0.189 per Phase 18); the corrected HAC implementation fixes the double-X defect but does not address the broader HAC noise issue noted in PHASE20 §3.6.

---

## 8. Deliverables

| # | Deliverable | Path |
|---|-------------|------|
| 1 | Development correction document | `AC11_C06_SANDWICH_DEVELOPMENT_CORRECTION.md` (this file) |
| 2 | Historical evidence impact | `AC11_C06_HISTORICAL_EVIDENCE_IMPACT.md` |
| 3 | Deterministic test suite | `ac11_c06_dev_correction/test_sandwich_correction.py` |
| 4 | Test output capture | `ac11_c06_dev_correction/test_output.txt` |
| 5 | Machine-readable manifest | `AC11_C06_SANDWICH_MANIFEST.json` |

---

## 9. Final Verdict

**DEVELOPMENT_CORRECTION_VERIFIED**

- Mathematical correctness of corrected formulas: VERIFIED (first-principles derivation + finite-difference confirmation)
- Correctness of development implementation: VERIFIED (99/99 deterministic checks pass across 3 fixtures)
- Historical evidence invalidation: DOCUMENTED (see separate impact register)
- Eligibility for future confirmatory work: NOT AUTHORIZED by this task (no confirmatory execution permitted)

This task does NOT approve C06-B as a remedy, reopen AC-11, authorize fresh-seed replication, or authorize confirmatory execution.
