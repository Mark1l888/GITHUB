# AC11 C06 Nuisance Parameter Estimation Procedure — Complete Mathematical Analysis

**Project:** HYBRID 3.0 — AC-11  
**Component:** C06 sandwich covariance — full nuisance parameter treatment  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED  
**Date:** 30.11.2026  
**Task:** Mathematical investigation of whether the plug-in sandwich covariance is first-order valid when nuisance parameters (σₜ, df, ρ) are estimated from the same data.

---

## 0. Executive Summary

**CONCLUSION:** The conditional Student-t score used in C06 **is not automatically orthogonal** to all nuisance parameter estimation errors in the current C06-B implementation. The "PHASE20 first-order orthogonality argument" **does not fully cover** the actual estimation procedure because:

1. **Scale model selection (BIC forward selection)** introduces data-dependent model selection that invalidates the standard smooth-estimator argument
2. **df estimation by method of moments** uses the same residuals that enter the beta score
3. **AR(1) estimation** uses OLS residuals from the same model
4. **Iterative re-estimation** (scale → df → t-IRLS → scale → df → t-IRLS) creates complex dependencies

The plug-in sandwich using the conditional score Jacobian and S'S meat **is not guaranteed to be first-order asymptotically valid** for the full C06-B procedure as implemented. Additional terms would be required in the estimating equation system to account for nuisance parameter estimation effects.

---

## 1. Complete C06-B Estimation Procedure Reconstruction

### 1.1 Full Estimating Equation System

The C06-B variant estimates the following parameters **from the same data**:

| Parameter | Symbol | Estimation Method | Data Dependency |
|-----------|--------|-------------------|-----------------|
| AR(1) coefficient | ρ | OLS on full-model residuals | y, X |
| Conditional scale | σₜ | Flexible BIC: forward selection on log(u²) ~ features(x) | u, x |
| Degrees of freedom | df | Method of moments on r = u/σ | u, σ |
| Regression coefficients | β | t-IRLS with quasi-differencing | y, X, ρ, σ, df |

**Call sequence (per replication):**
```
1. OLS on full data → residuals → ρ̂
2. Quasi-difference: y*, X*, x_level using ρ̂
3. Initial OLS on quasi-differenced data → u_init
4. σ̂ = scale_flexible_bic(u_init, x_level) [BIC forward selection]
5. df̂ = estimate_df_mom(u_init / σ̂) [MoM on standardized residuals]
6. t-IRLS: β, u = _t_irls_and_scores(y*, X*, σ̂, df̂)
7. σ̂ = scale_flexible_bic(u, x_level) [re-estimate]
8. df̂ = estimate_df_mom(u / σ̂) [re-estimate]
9. t-IRLS: β, u = _t_irls_and_scores(y*, X*, σ̂, df̂) [final]
10. Sandwich: V = A⁻¹ M A⁻¹ with M = S'S, A = -∑∂s/∂β'
```

### 1.2 Iteration Structure

The procedure performs **3 full iterations** of (scale → df → t-IRLS) before the final pass:
- Iteration 1: σ̂¹ from u_init, df̂¹ from u_init/σ̂¹, β¹ from t-IRLS
- Iteration 2: σ̂² from u¹, df̂² from u¹/σ̂², β² from t-IRLS
- Iteration 3: σ̂³ from u², df̂³ from u²/σ̂³, β³ from t-IRLS
- Final: β_final from t-IRLS with σ̂³, df̂³

This is **not** a standard two-step estimator where nuisance parameters are estimated once and then treated as fixed.

---

## 2. Conditional Score and Its Properties

### 2.1 Score Definition

For the quasi-differenced model (dropping t=1, n★ = n-1):

```
u*ₜ = y*ₜ - β₀ - β₁x*ₜ
Dₜ = df·σ̂ₜ² + u*ₜ²
sₜ(β, σ̂, df) = (df + 1) · u*ₜ · X*ₜ / Dₜ  ∈ ℝ²
```

**This score is conditional on (σ̂, df)** — it treats the estimated nuisance parameters as fixed.

### 2.2 First-Order Condition

The t-IRLS estimator β̂ solves (approximately):
```
∑ₜ sₜ(β̂, σ̂, df̂) ≈ 0
```

### 2.3 Jacobian (Sensitivity Matrix)

```
A(β, σ̂, df) = -∑ₜ ∂sₜ/∂β' = ∑ₜ (df+1)(df·σ̂ₜ² - u*ₜ²)/Dₜ² · X*ₜX*ₜ'
```

This is the **conditional** Jacobian — derivatives holding (σ̂, df) fixed.

---

## 3. Orthogonality Analysis for Each Nuisance Parameter

### 3.1 Scale Parameters (σₜ or γ in scale model)

**Standard argument (Newey & McFadden 1994, two-step QMLE):**
If the conditional score sₜ(β, σ) is orthogonal to the score for σ, then plugging in σ̂ does not affect the first-order asymptotic variance of β̂.

**Orthogonality condition:** E[∂sₜ/∂σ · ∂log f/∂β] = 0 or equivalently, the cross-derivative of the log-likelihood vanishes in expectation.

For the Student-t log-likelihood:
```
ℓₜ = const - ½ log σₜ² + log Γ((df+1)/2) - log Γ(df/2) - ½(df+1) log(1 + uₜ²/(df·σₜ²))
```

The score for β is sₜ(β, σ, df) = ∂ℓₜ/∂β = (df+1)uₜXₜ/Dₜ.
The score for σ (or log σ²) involves ∂ℓₜ/∂σ².

**Cross-derivative:**
```
∂²ℓₜ/∂β∂σ² = ∂/∂σ² [(df+1)uₜXₜ/Dₜ]
```
where Dₜ = df·σₜ² + uₜ², and uₜ = yₜ - β'Xₜ (so ∂uₜ/∂σ² = 0).

Since uₜ does not depend on σ²:
```
∂sₜ/∂σ² = (df+1)uₜXₜ · (-1/Dₜ²) · df = -(df+1)df·uₜXₜ/Dₜ²
```

**Expectation:** E[uₜ|X] = 0 under correct specification (if β is the true parameter). But β̂ ≠ β, and the estimation error in σ̂ correlates with u.

**Key issue:** The scale model in C06-B is **not** the true conditional variance model. It's a flexible BIC-selected approximation from a rich feature set. The orthogonality argument requires:
1. The scale model to be correctly specified (or at least the score to be orthogonal under the true model)
2. No data-dependent model selection

**C06-B violates both conditions.**

### 3.2 Degrees of Freedom (df)

**Estimation:** Method of moments on standardized residuals rₜ = uₜ/σ̂ₜ:
```
df̂ = 4 + 6 / (kurtosis(r) - 3), clipped to [4.05, 200]
```

**Dependency:** df̂ uses the **same residuals** uₜ that enter the β score.

**Orthogonality check:** The df score is:
```
∂ℓₜ/∂df = ½[ψ((df+1)/2) - ψ(df/2)] - ½ log(1 + uₜ²/(df·σₜ²)) + ½(df+1)(uₜ²/(df·σₜ²))/(1 + uₜ²/(df·σₜ²))
```
where ψ is the digamma function.

The cross-derivative ∂²ℓₜ/∂β∂df = ∂sₜ/∂df involves uₜ and is not generally mean-zero.

**Conclusion:** df estimation **is not first-order orthogonal** to β estimation in this implementation.

### 3.3 AR(1) Coefficient (ρ)

**Estimation:** OLS on full-model residuals: ρ̂ = ∑eₜeₜ₋₁/∑eₜ₋₁².

**Dependency:** ρ̂ affects the quasi-differencing: y*ₜ = yₜ - ρ̂yₜ₋₁, x*ₜ = xₜ - ρ̂xₜ₋₁.

This changes both the dependent variable and the regressor in the estimating equation.

**Score impact:** The quasi-differenced score is:
```
sₜ(β, ρ) = (df+1)(y*ₜ - β'X*ₜ)X*ₜ/Dₜ
```
where y*ₜ and X*ₜ depend on ρ.

The derivative ∂sₜ/∂ρ is non-zero and involves yₜ, yₜ₋₁, xₜ, xₜ₋₁.

**Conclusion:** ρ estimation **is not first-order orthogonal** to β estimation.

---

## 4. The Model Selection Problem (Critical)

### 4.1 What C06-B Does

The `scale_flexible_bic` function:
1. Constructs 11 features of x: [1, x, |x|, x², |x|³, x³, x|x|, 1{x>0}, 1{x>0}|x|, 1{x<0}|x|, x⁴]
2. Standardizes non-constant features
3. Orders features by marginal |correlation| with log(u²) **pooled across replications** (see Scale Estimator Audit)
4. Performs forward selection: starts with intercept, adds features one by one
5. Selects subset size minimizing BIC = n·log(SSR/n) + p·log(n)
6. Returns σ̂ from the selected model

### 4.2 Why This Breaks Standard Asymptotics

**Standard two-step estimator theory (Newey & McFadden, Theorem 6.1):**
- Nuisance parameter η̂ estimated in first step
- β̂ estimated in second step treating η̂ as fixed
- Requires: √n(η̂ - η₀) = Oₚ(1) and cross-derivatives vanish

**Model selection violates this because:**
1. The selected model is a **random variable** depending on the data
2. The distribution of σ̂ is **not asymptotically normal** with fixed dimension (model selection is discrete)
3. Post-selection inference requires different theory (Leeb & Pötscher, 2005, 2008)
4. The "orthogonality" argument assumes a fixed parametric model for the nuisance

**Specifically for C06-B:**
- The feature set includes the true DGP feature |x| among many candidates
- BIC selection chooses based on **in-sample fit**
- The selected features vary across Monte Carlo replications
- This introduces **additional variability** in σ̂ not captured by the plug-in sandwich

### 4.3 Cross-Replication Feature Selection (Additional Defect)

As documented in the Scale Estimator Audit, `scale_flexible_bic` computes:
```python
corrs = np.stack(corrs, axis=1)  # (R, p-1)
order = [j for _, j in sorted(zip(corrs.mean(axis=0), order), reverse=True)]
```

This **pools correlations across all Monte Carlo replications** (R=5000) to determine the feature entry order. This means:
- The feature selection for replication r depends on data from ALL other replications
- This is a **fundamental violation of independent replication** principle
- It artificially reduces variability in the selected model across replications
- The sandwich covariance computed per-replication assumes independent σ̂ estimation, which is false

---

## 5. Complete Estimating Equation System

For the sandwich to be valid for the **full procedure**, we need to consider the joint estimating equations:

```
Ψₜ(β, σ, df, ρ) = [sₜ(β, σ, df),  sₜ^σ(σ, β, df),  sₜ^df(df, β, σ),  sₜ^ρ(ρ, β, σ)]' = 0
```

Where:
- sₜ(β, σ, df) = (df+1)u*ₜX*ₜ/Dₜ (β score, 2×1)
- sₜ^σ(σ, β, df) = score for scale parameters (depends on scale model)
- sₜ^df(df, β, σ) = score for df (MoM estimating equation)
- sₜ^ρ(ρ, β, σ) = score for ρ (OLS estimating equation on residuals)

The joint sensitivity matrix:
```
A_joint = -E[∂Ψₜ/∂(β, σ, df, ρ)']
```

The asymptotic variance of β̂ is the top-left 2×2 block of A_joint⁻¹ Var(Ψ) A_joint⁻¹'.

**The current C06-B sandwich computes:**
```
V_current = A_ββ⁻¹ M_ββ A_ββ⁻¹
```
where A_ββ = -∑∂sₜ/∂β' (conditional on σ, df, ρ) and M_ββ = ∑sₜsₜ'.

**This IGNORES:**
- Cross-derivatives ∂sₜ/∂σ', ∂sₜ/∂df, ∂sₜ/∂ρ
- Variability from σ̂, df̂, ρ̂ estimation
- Model selection effects

---

## 6. What Would Be Needed for First-Order Validity

### 6.1 Option A: Full Joint Estimating Equations
Stack all estimating equations and compute the full sandwich:
```
V_full = (A_joint⁻¹ M_joint A_joint⁻¹')_{ββ}
```
Requires: analytical or numerical derivatives of all scores wrt all parameters.

### 6.2 Option B: Bootstrap
Resample the entire estimation procedure (including model selection) to capture full variability. Valid under mild conditions but computationally intensive.

### 6.3 Option C: Fixed Model (No Selection)
If the scale model were pre-specified (e.g., log σ² = γ₀ + γ₁|x| with known |x| feature), and if orthogonality held, the plug-in sandwich would be valid. But C06-B explicitly avoids this by using data-driven selection.

### 6.4 Option D: Post-Selection Inference Framework
Use selective inference techniques (Lee et al. 2016, Tibshirani et al. 2016) to condition on the selected model. Extremely complex for this setting.

---

## 7. Classification of Current C06-B Implementation

| Aspect | Status |
|--------|--------|
| Conditional score Jacobian A | ✓ Correctly implemented in development copy |
| White/HAC meat S'S | ✓ Correctly implemented in development copy |
| Conditional covariance V = A⁻¹M A⁻¹ | ✓ Correct for **conditional** model |
| Full procedure first-order validity | ✗ **Not established** — model selection breaks standard theory |
| df estimation orthogonality | ✗ Not orthogonal (uses same residuals) |
| ρ estimation orthogonality | ✗ Not orthogonal (quasi-differencing depends on ρ) |
| Cross-replication contamination in scale selection | ✗ **Confirmed defect** (see Scale Estimator Audit) |
| Iterative re-estimation effects | ? Unknown — not analyzed |

**VERDICT:** The development-corrected sandwich (fixed double-X and bread) computes the **conditional covariance correctly**, but this conditional covariance **does not equal** the asymptotic variance of the full C06-B estimator because the standard orthogonality conditions do not hold for the actual nuisance parameter estimation procedure.

---

## 8. Impact on Historical Results

Since the **full procedure** asymptotic validity is not established:
- All historical Type I error and coverage claims for C06-B (and by extension C06-A, C06-C which share the procedure) are **not validated by theory**
- The apparent "success" in Phases 15-19 (Type I ≈ 0.05, coverage ≈ nominal) could be due to:
  - Finite-sample coincidences at n=300
  - Compensating errors (as shown for the sandwich defect)
  - The cross-replication contamination artificially reducing SE variability

**No claim of asymptotic correctness can be made for the full C06-B procedure as implemented.**

---

## 9. Recommendations

1. **For confirmatory work:** The full estimating equation system must be derived and verified, OR bootstrap must be used, OR the scale model must be fixed (no data-driven selection).

2. **For the current development correction:** The sandwich defect fix (double-X, bread) is **mathematically correct for the conditional model**. This is a necessary but not sufficient condition for overall validity.

3. **The scale_flexible_bic defects** (intercept removal, cross-replication pooling) are **separate issues** that further invalidate the procedure. These are documented in the Scale Estimator Audit.

4. **The PHASE20 claim** that "orthogonality solves nuisance estimation" is **overstated** and not supported by the actual implementation details.

---

## 10. Evidence Paths

- Production source (frozen): `research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\code\c06_feasible_variants.py`
  - `_t_irls_and_scores` (lines 188-237)
  - `scale_flexible_bic` (lines 408-496)
  - `run_c06_feasible_core` (lines 576-622)
  - `estimate_df_mom` (lines 169-182)
  - `estimate_ar1_from_residuals` (lines 125-132)
- Development correction: `ac11_c06_dev_correction/c06_feasible_variants_dev.py`
- Independent verification: `AC11_C06_SANDWICH_INDEPENDENT_VERIFICATION.md`
- Scale estimator audit: `AC11_C06_SCALE_ESTIMATOR_AUDIT.md` (separate document)

---

**END OF ANALYSIS**

This document establishes that the plug-in sandwich covariance, while now correctly computed for the conditional score, **does not automatically achieve first-order asymptotic validity for the full C06-B estimation procedure** due to: (1) data-dependent model selection in scale estimation, (2) non-orthogonal df and ρ estimation, (3) iterative re-estimation dependencies, and (4) cross-replication contamination in feature selection.