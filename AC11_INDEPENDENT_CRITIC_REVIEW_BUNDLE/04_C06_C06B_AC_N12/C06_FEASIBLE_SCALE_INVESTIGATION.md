# C06_FEASIBLE_SCALE_INVESTIGATION.md

**Project:** HYBRID 3.0 Phase 17 — C06 Feasible Variance Model  
**Campaign directory:** `D:\ft_userdata\research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\`  
**Agent:** C — C06 Feasible Variance Research Specialist  
**Date:** 2026-11-28  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED

**Deliverable:** Phase 17 deliverable #5  
**Code:** `code/c06_feasible_variants.py`  
**Results:** `results/development/c06_feasible_variants_results.json`

---

## 0. Executive Summary

**C06 can become feasible without oracle information.** Variant C06-B (flexible observable scale model) passes all acceptance criteria at n=300, N_REP=5000:

| Variant | SE/emp SD | t_SD | Type I | Cov 90/95/99 | Pass? |
|---|---|---|---|---|---|
| C06-ORACLE | 1.0086 | 0.9968 | 0.0478 ✓ | 0.9050/0.9522/0.9894 ✓✓✓ | PASS (reference) |
| C06-SIMPLE | 0.8131 | 1.2527 | 0.1130 ✗ | 0.8210/0.8870/0.9600 ✗✗✗ | FAIL |
| C06-A | 0.7545 | 1.3482 | 0.1412 ✗ | 0.7812/0.8588/0.9470 ✗✗✗ | FAIL |
| **C06-B** | **1.0156** | **1.0514** | **0.0494 ✓** | **0.9074/0.9506/0.9878 ✓✓✓** | **PASS** |
| C06-C | 0.7035 | 3.1385 | 0.1892 ✗ | 0.7374/0.8108/0.9028 ✗✗✗ | FAIL |

**Base seed:** 2026112801 (fresh Phase 17 development; 2026112701 consumed by Phase 15/16)  
**DGP seed:** comp_seed(2026112801, 12, 60) = 270660668  
**N_REP:** 5000, **N:** 300, **t-crit df:** 298

---

## 1. Diagnosis — Why Simple Feasible σ_t Failed (Task 1)

Phase 16's simple feasible C06 (rolling mean of |residuals|, window=11, df fixed at 5) produced Type I = 0.097 with all coverage failing (SE/emp SD = 0.8467, t_SD = 1.2034). Root-cause decomposition:

### 1.1 Scale-model misspecification (dominant)

The simple estimator estimates E|u_t| **locally in time** (rolling window over calendar t). The true DGP σ_t = 0.5 + 0.5|x_t| is a **function of the contemporaneous regressor x_t**, not of recent residual history. For AC-N12, x_t is AR(1) with ρ_x=0.5; |x_t| is weakly predictable from recent |u| (which reflect ε history, independent of x). So the plug-in σ̂_t is essentially **uncorrelated with the true σ_t**. Weighting by an uncorrelated scale destroys t-IRLS efficiency and mis-scales the sandwich SE.

### 1.2 Scale vs. variance modelling

The t-IRLS / sandwich machinery needs the **conditional scale σ_t** (so that r_t = u_t/σ_t is the Student-t pivot). Modelling σ_t via rolling |u| estimates a time-local level, whereas the correct object is σ_t(x_t) = g(x_t). Because u_t ⟂ x_t (exogeneity), E|u_t| given past u is constant in t, so rolling |u| cannot recover σ_t(x_t). One must regress a scale proxy on **observable features of x** (variance regression), not smooth residuals over time.

### 1.3 Positivity / floor artifacts

The simple estimator floors σ̂ at 0.05. With true σ_t ∈ [0.5, ∞) this floor rarely binds, but where |x_t| is small the rolling |u| underestimates σ_t; where |x_t| is large it overestimates. The ratio σ̂/σ is noisy and far from 1, inflating the sandwich meat relative to the bread (t_SD = 1.20 > 1, SE/emp SD = 0.85 < 1 → anti-conservative SE → over-rejection Type I = 0.097).

### 1.4 df estimation (NOT the blocker)

Phase 16 showed: with oracle σ_t, df_est (MoM kurtosis) ≈ 4.76 and all criteria pass. df estimation by excess-kurtosis moment (df = 4 + 6/excess_kurtosis) is adequate at n=300 for t(5). The blocker is σ_t, not df.

### 1.5 Joint vs sequential estimation, overfitting controls

Sequential estimation (scale → df → t-IRLS → re-estimate) with 3 re-estimation passes. Overfitting risk controlled by BIC subset selection (data-driven, not DGP-label driven).

### 1.6 Sandwich covariance & nuisance uncertainty

The White sandwich V = B⁻¹MB⁻¹ with t scores and IRLS bread is first-order consistent for nuisance-uncertainty propagation because for symmetric Student-t, the β-score is orthogonal to (scale, df) scores. The sandwich does NOT capture second-order nuisance-uncertainty inflation; at n=300 this can remain slightly anti-conservative. C06-C's HAC correction was intended to mitigate this but actually worsened it (§4).

**Bottom line:** feasible σ_t must be modelled as σ_t(x_t) via observable features (variance regression), not as a time-smoothed residual level.

---

## 2. Variants Implemented

| Variant | Scale σ_t | df | SE | Oracle? | Result |
|---|---|---|---|---|---|
| C06-ORACLE | 0.5 + 0.5|x_t| (true DGP) | fixed 5 | White | YES | PASS |
| C06-SIMPLE | rolling mean |u|, window 11 | fixed 5 | White | NO | FAIL |
| C06-A | log σ_t² = γ₀ + γ₁|x_t|, OLS on log(u²) | MoM (kurtosis) | White | NO | FAIL |
| C06-B | log σ_t² = γ'z, forward selection + BIC over {const, x, \|x\|, x², \|x\|³, x³, x\|x\|, 1{x>0}, ..., x⁴} | MoM | White | NO | **PASS** |
| C06-C | Lasso (coord. descent) log σ_t² on same features, λ by BIC | MoM | HAC/Newey-West (L=7) | NO | FAIL |

### C06-A — Fully estimated parametric scale (FAIL)

Regresses log(u²) on [1, |x_t|] by OLS. The intercept absorbs E[log(w²)]; the slope identifies how conditional variance scales with |x_t|. Nothing hardcoded to DGP values. **Fails** because true log σ_t² = const + log(1+2|x|+x²) is NOT linear in |x| → functional-form misspecification → SE/emp SD = 0.75, Type I = 0.141. df_est (7.97, sd 9.10) destabilized by scale misspecification.

### C06-B — Flexible observable scale model (PASS)

Builds a rich observable feature set of x (nonlinear + basis transformations) and selects the subset by forward entry ordered by marginal correlation with log(u²), choosing subset size by BIC = n·log(SSR/n) + p·log(n). **Never uses the known DGP label** (|x| is one candidate among many). df by MoM. White sandwich. **Passes all criteria.**

### C06-C — Adaptive variance estimation (FAIL catastrophically)

Lasso log σ_t² on rich feature set, λ by BIC. df by MoM. **HAC/Newey-West sandwich with L = ⌊n^(1/3)⌋ = 7** ("2026 serial-correlation correction") applied to the t score. **Fails catastrophically:** SE/emp SD = 0.703, t_SD = 3.139, Type I = 0.189.

**Critical negative finding:** Quasi-differencing with ρ̂ already removes serial dependence (filtered scores ≈ martingale difference). Newey-West lagged cross-products s_t·s_{t-l} average to ~0 and inject heavy-tailed noise (product of two t(5)-heavy-tailed scores) into the sandwich meat. **Do not add HAC lags to quasi-differenced t-scores.** White SE (C06-B) is correct.

---

## 3. Comparison Summary

| Method | SE/emp SD | Type I | Pass? | Oracle? |
|---|---|---|---|---|
| C06-ORACLE | 1.0086 | 0.0478 | PASS | YES (sigma_t + df=5) |
| C06-SIMPLE | 0.8131 | 0.1130 | FAIL | NO |
| C06-A | 0.7545 | 0.1412 | FAIL | NO |
| **C06-B** | **1.0156** | **0.0494** | **PASS** | **NO** |
| C06-C | 0.7035 | 0.1892 | FAIL | NO |
| C08_FCH_FEASIBLE | 0.9823 | 0.0508 | PASS | NO |
| C01 | 0.9749 | 0.0532 | PASS | NO |

---

## 4. Feasibility Assessment

**C06 is deployable without oracle information — via C06-B.**

C06-B estimates conditional scale and df from the sample, accounts for nuisance uncertainty via the White sandwich (first-order consistent under score orthogonality), and passes all acceptance criteria at n=300.

**Recommendation:** Deploy C06-B as the feasible (non-oracle) C06 variant.

**Do not:** Add HAC/Newey-West serial-correlation corrections to quasi-differenced t-scores (C06-C failure).
