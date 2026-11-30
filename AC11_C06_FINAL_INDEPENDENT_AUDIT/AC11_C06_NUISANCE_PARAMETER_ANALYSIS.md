# AC11 C06 Nuisance Parameter Estimation Procedure — Complete Mathematical Analysis

**Project:** HYBRID 3.0 — AC-11  
**Component:** C06 sandwich covariance — full nuisance parameter treatment  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED  
**Date:** 30.11.2026  
**Task:** Mathematical investigation of whether the plug-in sandwich covariance is first-order valid when nuisance parameters (σₜ, df, ρ) are estimated from the same data, and reconciliation with `AC11_C06_MATHEMATICAL_DERIVATIONS.md`.

---

## 0. Executive Summary and authoritative conclusion

**The conditional sandwich covariance computed by the development-corrected code is mathematically correct as a conditional plug-in estimator.** The bread `A = -∑∂sₜ/∂β'` and the meat `M = S'S` (White) or `M_HAC = Γ₀ + ∑wₗ(Γₗ + Γₗ')` (HAC) are correctly implemented and independently verified against first-principles references.

**Full nuisance-parameter inferential validity is NOT established.** The orthogonality that justifies plugging in estimated nuisance parameters holds only for the conditional, fixed-nuisance symmetric Student-t model (expected cross-information between the β-score and the scale/df scores is zero by odd/even symmetry). It does **not** survive the actual C06 estimation procedure, because:

1. scale is estimated by data-dependent BIC forward selection (not a smooth, fixed-dimension estimator);
2. df and scale are re-estimated iteratively from the same residuals (not a single two-step);
3. ρ enters the quasi-differencing transformation, and no orthogonality result for ρ is established;
4. BIC/Lasso selection invalidates standard smooth-estimator asymptotics (post-selection assumptions required).

Therefore the sandwich is a **conditional plug-in estimator**, first-order consistent under the Student-t orthogonality argument (Newey & McFadden 1994 two-step QMLE) **conditional on fixed nuisance parameters**, NOT a claim of full nuisance-parameter inferential validity. This limitation is preserved, documented, and not overstated.

This document is consistent with `AC11_C06_MATHEMATICAL_DERIVATIONS.md`: both agree that orthogonality holds in expectation for the conditional symmetric Student-t model, and both agree that full validity for the actual data-driven procedure is unproven.

---

## 1. Complete C06-B estimation procedure reconstruction

The C06-B variant estimates the following parameters from the same data:

| Parameter | Symbol | Estimation method | Data dependency |
|-----------|--------|-------------------|-----------------|
| AR(1) coefficient | ρ | OLS on full-model residuals | y, X |
| Conditional scale | σₜ | Flexible BIC: forward selection on log(u²) ~ features(x) | u, x |
| Degrees of freedom | df | Method of moments on r = u/σ̂ | u, σ̂ |
| Regression coefficients | β | t-IRLS with quasi-differencing | y, X, ρ̂, σ̂, df̂ |

Call sequence (per replication):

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

The procedure performs **3 full iterations** of (scale → df → t-IRLS) before the final pass. This is **not** a standard two-step estimator where nuisance parameters are estimated once and then treated as fixed.

---

## 2. Conditional score and its properties

For the quasi-differenced model (dropping t=1, n★ = n-1):

```
u*ₜ = y*ₜ - β₀ - β₁x*ₜ
Dₜ = df·σ̂ₜ² + (u*ₜ)²
sₜ(β, σ̂, df) = (df + 1) · u*ₜ · X*ₜ / Dₜ   ∈ ℝ²
```

This score is **conditional on (σ̂, df)** — it treats the estimated nuisance parameters as fixed. The t-IRLS estimator β̂ solves approximately `∑ₜ sₜ(β̂, σ̂, df̂) ≈ 0`.

The conditional Jacobian (sensitivity matrix), holding (σ̂, df) fixed:

```
A(β, σ̂, df) = -∑ₜ ∂sₜ/∂β' = ∑ₜ (df+1)(df·σ̂ₜ² - (u*ₜ)²)/Dₜ² · X*ₜX*ₜ'
```

This is verified by central finite differences on the actual score function (test suite TEST 3).

---

## 3. Orthogonality analysis — scale and df

### 3.1 Log-likelihood and scores (conditional model)

The conditional Student-t log-likelihood contribution (up to a constant), with ηₜ = log σₜ²:

```
ℓₜ(β, η, df) = C + (df/2)·ηₜ - ½(df+1)·log(Dₜ) + ½(df+1)·log df,
Dₜ = df·e^{ηₜ} + uₜ²,   uₜ = y*ₜ - x*'ₜβ
```

The β-score:
```
sₜ = ∂ℓₜ/∂β = (df+1)·uₜ·x*ₜ / Dₜ
```

The scale score (w.r.t. ηₜ = log σₜ²):
```
∂ℓₜ/∂ηₜ = (df/2)·(uₜ² - σₜ²)/Dₜ
```

The df score:
```
∂ℓₜ/∂df = -½ log(1+vₜ) + ½(df+1)·vₜ/[df(1+vₜ)],
   vₜ = uₜ²/(df·σₜ²)
```

### 3.2 Pointwise cross-derivatives vs. expected cross-information

**Cross-derivative of the β-score w.r.t. scale (ηₜ):** since uₜ does not depend on ηₜ and ∂Dₜ/∂ηₜ = df·σₜ²,

```
∂sₜ/∂ηₜ = -(df+1)·df·σₜ²·uₜ·x*ₜ / Dₜ²
```

**Cross-derivative of the β-score w.r.t. df:**

```
∂sₜ/∂df = uₜ·x*ₜ·(uₜ² - σₜ²)/Dₜ²
```

**Pointwise:** both cross-derivatives are generally NONZERO for any given uₜ ≠ 0. Per the audit mandate, a nonzero pointwise cross-derivative is NOT by itself evidence of non-orthogonality.

**Expected cross-information:** the relevant quantity for orthogonality is E[∂sₜ/∂ηₜ] and E[∂sₜ/∂df] (the cross-derivative of the score), equivalently -E[∂²ℓₜ/∂β∂ηₜ] and -E[∂²ℓₜ/∂β∂df].

Both cross-derivatives are **odd functions of uₜ**: each is `uₜ` multiplied by an even function of uₜ (Dₜ, uₜ², σₜ² are even in uₜ; x*ₜ is fixed given X).

**Distributional assumptions required for odd/even symmetry:**
1. Correct specification: β at the true value, so uₜ | X has the innovation distribution.
2. Symmetric innovations: uₜ | X ~ symmetric about 0 (scaled Student-t satisfies this).
3. σₜ and x*ₜ are fixed/conditional on X (plug-in, exogenous), so they do not break the odd/even symmetry in uₜ.

Under these assumptions, for any even function g(uₜ), E[uₜ·g(uₜ²) | X] = 0. Hence:

```
E[∂sₜ/∂ηₜ | X] = 0
E[∂sₜ/∂df | X] = 0
```

**Population cross-information is ZERO** between the β-score and the (scale, df) scores under the correctly specified symmetric Student-t model with fixed nuisance parameters. This is the Newey & McFadden (1994) two-step QMLE orthogonality: plugging in a √n-consistent nuisance estimate does not affect the first-order asymptotic variance of β̂.

### 3.3 Does orthogonality survive the actual data-driven scale estimation?

**No.** The zero expected cross-information is a property of the conditional model with fixed nuisance parameters. The actual C06 procedure violates the conditions needed for it to carry over:

- **Scale by BIC selection:** `scale_flexible_bic` selects a subset of features by forward selection minimizing BIC. The selected model is a random, discrete function of the data. Standard two-step asymptotics require a fixed, smooth, √n-consistent nuisance estimator; BIC selection is none of these.
- **df from the same residuals:** `estimate_df_mom` is computed from `u/σ̂`, the same residuals entering the β-score, inducing finite-sample dependence.
- **Iterative re-estimation:** scale and df are re-estimated three times (steps 4-8), so the final β depends on the full iteration path, not on a single plug-in.

Thus the orthogonality result establishes conditional consistency only; it does **not** establish first-order validity for the full data-driven procedure.

---

## 4. Orthogonality analysis — AR(1) coefficient ρ

### 4.1 Score dependence on ρ

ρ enters through quasi-differencing:

```
y*ₜ = yₜ - ρ·yₜ₋₁,    x*ₜ = xₜ - ρ·xₜ₋₁,    u*ₜ = y*ₜ - β'x*ₜ
```

Both the dependent variable and the regressor depend on ρ, so the score `sₜ(β, ρ) = (df+1)·u*ₜ·x*ₜ/Dₜ` depends on ρ.

Differentiating (holding β, σ, df fixed):

```
∂u*ₜ/∂ρ = -yₜ₋₁ + β'xₜ₋₁ = -(yₜ₋₁ - β'xₜ₋₁) = -eₜ₋₁   (lagged AR residual)
∂x*ₜ/∂ρ = -xₜ₋₁
∂Dₜ/∂ρ  = 2uₜ·∂u*ₜ/∂ρ = -2uₜ·eₜ₋₁

∂sₜ/∂ρ = (df+1)/Dₜ · [∂u*ₜ/∂ρ·x*ₜ + u*ₜ·∂x*ₜ/∂ρ]
         - (df+1)·u*ₜ·x*ₜ/Dₜ² · ∂Dₜ/∂ρ
```

This derivative is generally **nonzero pointwise** and involves yₜ, yₜ₋₁, xₜ, xₜ₋₁ and the residuals.

### 4.2 Expected cross-derivative

Per the mandate, a nonzero derivative is not equated with non-orthogonality without evaluating its expectation. The expectation `E[∂sₜ/∂ρ]` depends on the joint distribution of `(yₜ, xₜ, eₜ)`. Under strict exogeneity and a consistent ρ̂ one may obtain `E[∂sₜ/∂ρ] = 0`, but this requires explicit assumptions (e.g., ρ estimated at √n-rate from a separate equation, quasi-differencing orthogonal to the score in expectation) that are **not verified** in this implementation.

ρ is estimated by OLS on full-model residuals (`ρ̂ = ∑eₜeₜ₋₁/∑eₜ₋₁²`) from the same model whose residuals enter the β-score, so ρ̂ and the β-score share data. No orthogonality result for ρ is established here. ρ is therefore treated as an additional, unaddressed source of dependence between nuisance estimation and the β-score.

---

## 5. Iterative estimation

The standard two-step orthogonality result (Newey & McFadden 1994) applies to a **single** nuisance estimation step followed by β estimation treating the nuisance as fixed, provided:

- `√n(η̂ - η₀) = Oₚ(1)` (√n-consistent nuisance estimate),
- the cross-derivatives vanish in expectation (orthogonality).

C06 does **not** match this structure:

- scale and df are updated repeatedly (3 iterations of scale → df → t-IRLS);
- each update conditions on the previous iteration's estimates;
- the final β is a function of the entire iteration path.

Repeated scale/df updates mean the conditional orthogonality argument at one plug-in point does not automatically extend through the iteration. Without analyzing the joint estimating equations or the iteration as a fixed point, first-order validity through repeated re-estimation is **not established**.

---

## 6. BIC / Lasso model selection

Standard smooth-estimator asymptotics (Newey & McFadden two-step QMLE) require:

- a fixed, pre-specified parametric nuisance model,
- a smooth √n-consistent estimator,
- fixed dimension.

`scale_flexible_bic` (BIC forward selection over a rich feature set) and `scale_lasso_bic` (Lasso + BIC lambda selection) violate all three:

1. The selected model is a **random variable** depending on the data (discrete selection).
2. The selection rule is **non-smooth** (the active set changes discontinuously with the data).
3. The dimension of the selected model is **data-dependent**, not fixed.

Consequently, standard post-selection inference theory applies instead (e.g., Leeb & Pötscher 2005/2008; selective inference Lee et al. 2016). Valid post-selection inference requires additional assumptions such as selection consistency (the true model is selected with probability → 1) and beta-min conditions, none of which are verified here. The plug-in sandwich does **not** capture post-selection variability.

---

## 7. Classification of the current C06-B implementation

| Aspect | Status |
|--------|--------|
| Conditional score Jacobian A | ✓ Correctly implemented (development copy) |
| White/HAC meat S'S / Γₗ + Γₗ' | ✓ Correctly implemented (development copy) |
| Conditional covariance V = A⁻¹M A⁻¹ | ✓ Correct for the **conditional** model |
| Population cross-info β vs (scale, df) | = 0 under symmetric Student-t + fixed nuisance (orthogonality) |
| Scale/df orthogonality survives BIC selection | ✗ No (model selection breaks smooth asymptotics) |
| Iterative re-estimation (scale → df → t-IRLS × 3) | ✗ Not a single two-step; validity not established |
| ρ estimation orthogonality | ✗ Not established (quasi-differencing depends on ρ) |
| Cross-replication contamination in scale selection | ✗ **Fixed in development copy** (per-replication selection, no pooling) |
| Full procedure first-order validity | ✗ **Not established** |

---

## 8. Authoritative verdict

The development-corrected sandwich (fixed symmetric HAC meat, Jacobian bread, fail-closed validation) computes the **conditional covariance correctly**. This conditional covariance equals the asymptotic variance of β **only** under the stronger assumptions of fixed, consistently estimated, orthogonal nuisance parameters — which the actual C06 procedure does not satisfy because of BIC/Lasso scale selection, iterative re-estimation, and ρ-dependent quasi-differencing.

**No claim of full nuisance-parameter inferential validity can be made for the full C06-B procedure as implemented.** The limitation is preserved and documented; it is not concealed.

For confirmatory work, one of the following is required: (a) derive and verify the full joint estimating-equation sandwich including nuisance scores; (b) bootstrap the entire estimation procedure including model selection; or (c) fix the scale model (no data-driven selection) and verify the post-selection assumptions.

---

## 9. Impact on historical results

Since full procedure asymptotic validity is not established:

- All historical Type I error and coverage claims for C06-B (and by extension C06-A, C06-C which share the procedure) are **not validated by theory**.
- The apparent "success" in Phases 15-19 (Type I ≈ 0.05, coverage ≈ nominal) could be due to finite-sample coincidences at n=300, compensating errors, or reduced SE variability.

**No claim of asymptotic correctness can be made for the full C06-B procedure as implemented.**

---

## 10. Evidence paths

- Production source (frozen): `research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\code\c06_feasible_variants.py`
  - `_t_irls_and_scores`, `scale_flexible_bic`, `run_c06_feasible_core`, `estimate_df_mom`, `estimate_ar1_from_residuals`.
- Development correction: `c06_feasible_variants_dev_corrected.py` (isolated copy).
- Independent verification: `AC11_C06_SANDWICH_INDEPENDENT_VERIFICATION.md` (historical package copy).
- Scale estimator audit: `AC11_C06_SCALE_ESTIMATOR_AUDIT.md` (separate document).
- Mathematical derivations: `AC11_C06_MATHEMATICAL_DERIVATIONS.md` (consistent with this document).
- Test suite: `test_sandwich_correction.py` (deterministic, no Monte Carlo).

---

**END OF ANALYSIS**

This document and `AC11_C06_MATHEMATICAL_DERIVATIONS.md` no longer contradict: both establish orthogonality in expectation for the conditional symmetric Student-t model, and both preserve the limitation that full nuisance-parameter inferential validity for the actual data-driven procedure is unproven.
