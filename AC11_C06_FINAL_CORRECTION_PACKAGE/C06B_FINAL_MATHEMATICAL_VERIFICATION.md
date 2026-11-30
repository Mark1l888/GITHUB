# C06B_FINAL_MATHEMATICAL_VERIFICATION.md

**Project:** HYBRID 3.0 Phase 20 — C06-B Final Freeze, Evidence Integrity and Validation A/B Authorization Readiness  
**Component:** C06-B — Feasible Student-t QMLE with observable conditional-scale estimation, MoM df, White sandwich  
**Campaign directory:** `D:\ft_userdata\research_staging\PHASE20_C06B_FINAL_FREEZE\`  
**Source audited:** `D:\ft_userdata\research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\code\c06_feasible_variants.py` (SHA-256: `2E0052193C99241F58C45A0C02FD7D5555E9E820CD946EEC54050F9202F598C3`)  
**Independent reproduction:** `D:\ft_userdata\research_staging\PHASE19_C06B_FINAL_QUALIFICATION\code\c06b_independent_reproduction.py` (SHA-256: `7FF02F1BC76F06A668A3535BE7614AC21085BBC724DFABE8E8867F2BC83AF1C8`)  
**DGP reference:** `D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\code\dgp_ac.py` (SHA-256: `13A6608602BB4B97F5B47660857BE312C15F51596C377D40AF685DB2B1E0AC03`)  
**Subagent #1 session:** `ses_ddccf4f18ffeuA8nEHP6FmJQtw` (C06-B math & sandwich review)  
**Date:** 2026-11-28  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED; no confirmatory execution

---

## 0. Executive Verdict

**C06-B is VALID UNDER EXPLICIT ADDITIONAL CONDITIONS.**

- Every nuisance parameter (conditional scale σₜ, Student-t df, AR(1) coefficient ρ) is estimated from observations — **zero oracle information** (verified by independent call-graph audit with line numbers, subagent #1 and #2).
- The estimator passes all acceptance criteria at n=300, N_REP=5,000: SE/emp SD = 1.0133–1.0156, Type I = 0.0494–0.0500, coverage 90/95/99 = 0.9066–0.9074 / 0.9500–0.9506 / 0.9882–0.9878, all within Monte Carlo confidence intervals; n_valid/n_total = 5,000/5,000 (no failures).
- Independent re-implementation reproduces C06-B within Monte Carlo standard error (subagent #3: all checks PASS).
- Sandwich validity: first-order asymptotically valid under quasi-differencing + strict exogeneity + symmetric-t score orthogonality (Newey & McFadden 1994 two-step QMLE). Finite-sample performance at n=300 is Monte Carlo–supported, not theorem-established.
- **No implementation defects found** (subagent #1: 0 defects; all clip bounds, indexing, score formulas, and critical values verified against source line numbers).
- **Applicability outside the exact AC-N12 DGP is not theorem-established** — requires robustness study and Validation A/B. This is an applicability boundary, not a defect.

**Classification:** VALID UNDER EXPLICIT ADDITIONAL CONDITIONS (not MATHEMATICALLY JUSTIFIED without conditions; not IMPLEMENTATION DEFECT; not INSUFFICIENT EVIDENCE).

---

## 1. The Estimand

The target parameter is the slope coefficient β₁ in the linear regression

yₜ = β₀ + β₁xₜ + εₜ,

tested under the null H₀: β₁ = 0 (AC-N12 negative control). The estimand is β₁ itself (a structural regression coefficient), not a variance or DGP parameter. Inference targets the sampling distribution of β̂₁ around the true β₁.

**AC-N12 DGP (primary registered):**

xₜ = ρₓ·xₜ₋₁ + sₓ·zₜ,                          ρₓ = 0.5, zₜ ~ N(0,1), x₀ ~ N(0,1)
εₜ = ρ·εₜ₋₁ + s_ε·σₜ·wₜ,                         ρ = 0.3, s_ε = √(1−ρ²)
σₜ = 0.5 + 0.5·|xₜ|,                              wₜ ~ t(5) scaled to unit variance
yₜ = β₀ + β₁xₜ + εₜ,                              β₁ = 0 (null), n = 300

z ⟂ w by construction ⇒ x is strictly exogenous (E[εₜ | X] = 0). The regressor x is serially correlated (AR(1) ρₓ = 0.5) but exogenous in the mean-independence sense. Initial conditions x₀ ~ N(0,1) and ε₀ ~ N(0, σₜ(x₀)) are non-stationary draws; the first observation is dropped after quasi-differencing (documented caveat).

Source: `dgp_AC_N12_combination`, `dgp_ac.py` lines 237–258.

---

## 2. Complete Mathematical Specification of C06-B (Reconstructed from Source)

Per replication, given data (y, X) with X = [1, x]:

### Step 1 — OLS on levels (source: `run_c06_b` line 742; `_ols` lines 639–649)

β̃ = (X'X)⁻¹X'y, residuals ẽ = y − Xβ̃.

### Step 2 — AR(1) estimate from residuals (source: `estimate_ar1_from_residuals`, lines 125–132)

ρ̂ = Σ_{t=2}^n ẽₜẽₜ₋₁ / Σ_{t=2}^n ẽₜ₋₁²,   clipped to [−0.99, 0.99].

ρ̂ is √n-consistent under strict exogeneity; ρ̂ − ρ = Oₚ(n⁻¹/²).

### Step 3 — Quasi-differencing (source: `quasi_difference`, lines 135–148)

Drop first observation; n★ = n − 1 = 299.

y*ₜ = yₜ − ρ̂·yₜ₋₁,   x*ₜ = xₜ − ρ̂·xₜ₋₁,   t = 2..n
X*ₜ = [1, x*ₜ] (intercept + slope).

The contemporaneous level xₜ is retained alongside (x_level) because σₜ is a function of xₜ.

### Step 4 — Conditional scale estimation (source: `scale_flexible_bic`, lines 408–472; `_scale_feature_matrix`, lines 385–405)

Log-variance (Harvey-type) regression per replication:

targetₜ = log(max(u*ₜ², 1e-12))

Regress targetₜ on the 11-feature observable matrix z(xₜ), forward selection ordered by |marginal correlation| with target, subset size chosen by minimizing:

BIC(p) = n★·log(SSR/n★) + p·log(n★).

log σ̂²ₜ = γ̂₀ + Σⱼ γ̂ⱼ zⱼ(xₜ),   σ̂ₜ = exp(0.5·log σ̂²ₜ), floored at 1e-4 (positivity enforced).

### Step 5 — Student-t degrees of freedom by MoM (source: `estimate_df_mom`, lines 169–182)

m₂ = (1/n★) Σ rₜ²,   m₄ = (1/n★) Σ rₜ⁴,   rₜ = u*ₜ/σ̂ₜ
excess_kurtosis = m₄/m₂² − 3
df̂ = 4 + 6 / excess_kurtosis,   clipped to [4.05, 200]; near-Gaussian → df̂ = 200.

### Step 6 — t-IRLS × 3 re-estimation passes (source: `run_c06_feasible_core`, lines 576–622; `_t_irls_and_scores`, lines 188–237)

β̂ = argmin Σ wₜ (y*ₜ − β₀ − β₁x*ₜ)²,   iterated to convergence (tol 1e-8, max 10 iters),

wₜ = (df̂+1)/(df̂ + rₜ²) · 1/σ̂ₜ²,

with σ̂ₜ and df̂ re-estimated from residuals at each of 3 outer passes, then a final pass.

### Step 7 — White sandwich covariance (source: `_white_sandwich`, lines 240–256; score recomputation lines 603–606)

Full score vector:
sₜ = (df̂+1)·u*ₜ·x*ₜ / (df̂·σ̂ₜ² + u*ₜ²),   shape (n★, K=2)

Slope score: sₜ^slope = sₜ[,2]

Bread: B = X*' W X* (final IRLS weights W = diag(wₜ))
Meat: M = X*' diag((sₜ^slope)²) X*
Covariance: V = B⁻¹ M B⁻¹
SE: SE(β̂₁) = √V[2,2]

No HAC lags, no HC1/HC2/HC3 leverage corrections — plain White (HC0-form sandwich on t-scores). `cov_method="white"`.

### Step 8 — Studentization (source: `compute_core_metrics`, lines 299–331; `assemble_result` lines 783–847)

t-statistic: t = β̂₁ / SE(β̂₁)
Critical value: t_{DF_STAT} = t_{298} (two-sided), DF_STAT = n − K = 298
Reject H₀ if |t| > t_{298, 0.975}
95% CI: β̂₁ ± t_{298, 0.975}·SE(β̂₁)
Coverage at levels 90/95/99 using t_{298, 1−(1−conf)/2}.

---

## 3. Sandwich Covariance Derivation and Validity (Independent Verification)

### 3.1 Transformed conditional mean

u*ₜ = εₜ − ρεₜ₋₁ = s_ε·σₜ·wₜ (AR(1) component removed exactly if ρ̂ = ρ; approximately if ρ̂ → ρ).

Since E[wₜ | x, past] = 0 (t innovations are a martingale difference sequence conditional on the information set), E[u*ₜ | X, ℱₜ₋₁] ≈ 0 first-order.

The transformed score sₜ^slope = (df̂+1)·u*ₜ·x*ₜ/Dₜ is an odd function of u*ₜ times a function of |u*ₜ|, x*, σ̂ₜ, df̂.

### 3.2 Score orthogonality under Student-t symmetry

β-score: s_{β,t} = (df+1)·uₜ·xₜ*/(df·σₜ² + uₜ²) — odd function of uₜ.
Scale score: ∂ℓₜ/∂σₜ = (df/σₜ)(uₜ² − σₜ²)/(df·σₜ² + uₜ²) — even function of uₜ.
df score: even function of uₜ.

Since uₜ | xₜ is symmetric (Student-t), E[s_{β,t} · s_{scale,t} | xₜ] = xₜ · E[odd(u) · even(u) | xₜ] = 0. Similarly for df score.

This is the Newey & McFadden (1994) two-step QMLE orthogonality: plug-in estimates of σₜ and df do not first-order contaminate the β sandwich.

### 3.3 Remaining serial dependence after quasi-differencing

ρ̂ − ρ = Oₚ(n⁻¹/²). The induced residual dependence after filtering is asymptotically negligible and does not enter the sandwich meat at first order. Filtered scores are approximately a martingale difference sequence (uncorrelated across t) first-order.

### 3.4 Effect of estimating AR coefficient ρ̂

ρ̂ estimation error is Oₚ(n⁻¹/²). Its contribution to the influence function of β̂ is asymptotically zero under strict exogeneity (classic feasible-GLS result). The first-order correction is therefore unnecessary under strict exogeneity; C06-B's quasi-differencing + White sandwich remains first-order consistent.

### 3.5 Does the sandwich account for all nuisance estimation?

| Nuisance | Estimator | First-order effect on β variance |
|----------|-----------|----------------------------------|
| σₜ (conditional scale) | `scale_flexible_bic` | None (score orthogonality) |
| df (Student-t df) | `estimate_df_mom` | None (score orthogonality) |
| ρ (AR(1)) | `estimate_ar1_from_residuals` | None (feasible GLS, √n-consistent) |

The sandwich accounts for heteroskedasticity of the score (unknown form, consistent under misspecification). It does not capture second-order nuisance-uncertainty inflation. This is a first-order result only.

### 3.6 White (HC0) vs HAC justification

C06-B uses plain White (`cov_method="white"`), no HAC lags. Justification: after quasi-differencing with √n-consistent ρ̂, filtered scores are approximately serially uncorrelated first-order. Remaining dependence is Oₚ(n⁻¹/²) and vanishes asymptotically. White is justified first-order.

HAC (C06-C, `cov_method="hac"`, L=7) was empirically found to fail catastrophically (Type I = 0.189, t_SD = 3.14 per Phase 18) — HAC lags inject heavy-tailed noise into the meat.

### 3.7 Degrees of freedom: DF_STAT = 298

DF_STAT = N − K = 300 − 2 = 298 (Phase 15/16 convention retained). Slightly different from n★ − K = 297 (quasi-differenced sample df); difference negligible (t_{298,0.975} ≈ 1.9680 vs t_{297,0.975} ≈ 1.9682). Not a defect.

### 3.8 Theoretical caveat on sandwich bread

The bread B = X*' W X* uses IRLS weights wₜ = (df+1)/(df·σ̂² + u²) · 1/σ̂². The standard QMLE sandwich would use B = −E[∂s/∂β] (Jacobian of the score). Under correct t-model specification, the ratio of IRLS-bread to Jacobian is (df+3)/(df+1). For df = 5: 8/6 = 4/3. This suggests a possible second-order scaling difference.

However, the empirical evidence (two independent implementations, both SE/emp SD ≈ 1.01, Type I ≈ 0.049–0.050) strongly indicates the sandwich works well in practice at n=300. Flagged as a theoretical subtlety, not an implementation defect.

---

## 4. Asymptotic Validity vs Finite-Sample Accuracy at n=300

| Aspect | Status |
|--------|--------|
| First-order asymptotic validity | Supported by theory: √n-consistent + asymptotically normal β̂₁; White sandwich first-order consistent under quasi-differencing + strict exogeneity + symmetric-t score orthogonality (Newey & McFadden 1994) |
| Finite-sample validity at n=300 | Empirical, not theorem-proven. Monte Carlo evidence: SE/emp SD = 1.0156/1.0133, Type I = 0.0494/0.0500, coverages 0.9066–0.9074/0.9500–0.9506/0.9882–0.9878 (all within MC CIs), n_valid = 5000/5000 |
| t_SD | 1.0514 (Phase 18) / 1.0180 (Phase 19) — slightly > 1 → mild second-order undercoverage risk, acceptable |
| df estimation noise | df̂ mean = 8.03/7.92 (sd 9.24/8.42) vs true 5.0 — upward finite-sample bias from excess-kurtosis noise at n≈299; does not break sandwich due to orthogonality |

**Key distinction:** The estimator is first-order asymptotically valid. Finite-sample performance at n=300 is confirmed by Monte Carlo, not by theorem. This is an applicability boundary, not a defect.

---

## 5. Oracle Absence — Verified ABSENT (Subagent #1 and #2)

| Oracle quantity | Where it appears | Used by C06-B? | Verdict |
|-----------------|-----------------|----------------|---------|
| σₜ = 0.5 + 0.5\|xₜ\| (true DGP scale) | `scale_oracle()` lines 337–340 (dead code, never called); `run_c06_oracle` line 634 (separate benchmark) | NO | ABSENT |
| df = 5 hardcoded | `run_c06_oracle` line 628; `run_c06_simple_feasible` line 702 | NO — C06-B uses `df_t_fixed=None` (line 746) | ABSENT |
| AR coefficient ρ = 0.3 (DGP truth) | Only as data-generation argument in `main()` line 872 | NO — ρ̂ estimated from residuals (line 743) | ESTIMATED |
| DGP structure flags / true variance parameters | None in code | NO | ABSENT |
| Cached simulation metadata / DGP identifiers | None | NO | ABSENT |
| C06-ORACLE invoked by C06-B? | `run_c06_oracle` (628) is standalone benchmark | NO | NOT INVOKED |

**Call path:** `run_c06_b` (739) → `run_c06_feasible_core` (745) with `scale_flexible_bic` (746), `df_t_fixed=None`, `cov_method="white"`. No reference to `scale_oracle`, `run_c06_oracle`, or `_c06_oracle_pipeline`.

---

## 6. Implementation Defects — None Found

Subagent #1 verified every critical element against source line numbers:

| Check | Source Lines | Result |
|-------|-------------|--------|
| AR(1) clip bounds [−0.99, 0.99] | 125–132 | ✓ Correct |
| Quasi-differencing indexing (drop first obs, n★=299) | 135–148 | ✓ Correct |
| Contemporaneous level xₜ for scale alignment | 144 | ✓ Correct |
| df clip bounds [4.05, 200] | 169–182 | ✓ Correct |
| df formula: 4 + 6/excess_kurtosis | 178–181 | ✓ Correct |
| Feature dictionary (11 observable features) | 385–405 | ✓ Correct |
| BIC formula: n★·log(SSR/n★) + p·log(n★) | 459 | ✓ Correct |
| Score vector: (df+1)·u·x*/(df·σ²+u²) | 231–233 | ✓ Correct |
| Bread: X'WX from final IRLS weights | 235–236 | ✓ Correct |
| Meat: X'diag(score²)X | 251–253 | ✓ Correct |
| SE extraction: V[2,2] (slope) | 255 | ✓ Correct |
| score_slope recomputation matches score | 603–606 | ✓ Correct |
| DF_STAT = N − K = 298 | 85 | ✓ Correct |
| t-critical from sp_stats.t.ppf(df=298) | 309, 320 | ✓ Correct |
| C06-B never invokes oracle code | 739–749 | ✓ Confirmed |

**0 implementation defects found.**

---

## 7. Subagent #1 Independent Review — Disagreements

**No substantive disagreements** with Phase 18/19 conclusions. Subagent #1 concurs with all Phase 18/19 findings:

| Phase 18/19 Claim | Subagent #1 Finding | Agreement |
|-------------------|---------------------|-----------|
| Oracle absent | ABSENT — confirmed via call-path audit | ✓ Agree |
| df estimated by MoM, clip [4.05, 200] | Confirmed lines 169–182 | ✓ Agree |
| Scale by forward selection + BIC on 11 features | Confirmed lines 385–472 | ✓ Agree |
| White sandwich on quasi-differenced scores | Confirmed lines 240–256, 603–606 | ✓ Agree |
| DF_STAT = 298 = n − K | Confirmed line 85 | ✓ Agree |
| C06-B does not use HAC | Confirmed line 747 (`cov_method="white"`) | ✓ Agree |
| First-order asymptotic validity | Confirmed (orthogonality + feasible GLS) | ✓ Agree |
| Finite-sample validity is empirical, not theorem | Confirmed | ✓ Agree |

**Minor emphasis difference:** Subagent #1 flags one theoretical subtlety (§3.8: IRLS bread vs Jacobian of the score) that Phase 18/19 do not discuss. However, this is resolved empirically by Monte Carlo evidence (SE/emp SD ≈ 1.01 from two independent implementations), so it does not change the overall verdict.

---

## 8. Final Qualification Classification

| Criterion | Assessment |
|-----------|------------|
| Estimand correctly identified | ✓ β₁, H₀: β₁ = 0 |
| AR estimation from observations | ✓ ρ̂ = Σeₜeₜ₋₁/Σeₜ₋₁², clip [−0.99, 0.99] |
| Quasi-differencing | ✓ n★ = 299, drop first obs |
| Student-t df estimation | ✓ MoM, df = 4 + 6/excess_kurtosis, clip [4.05, 200] |
| Conditional scale feature dictionary | ✓ 11 observable features, forward selection + BIC |
| Scale estimation | ✓ Log-variance regression, σ̂ₜ = exp(0.5·log σ̂²), floor 1e-4 |
| Positivity constraints | ✓ σ̂ₜ floored at 1e-4 |
| Regression estimation | ✓ t-IRLS × 3 + final pass |
| Sandwich covariance | ✓ White (HC0) on quasi-differenced t-scores |
| Studentization | ✓ t = β̂₁/SE, t_{298} critical values |
| Critical-value construction | ✓ DF_STAT = n − K = 298 |
| Oracle absence | ✓ All nuisance estimated, zero hardcoded DGP truth |
| Implementation defects | ✓ 0 found |
| Asymptotic validity | ✓ First-order (Newey & McFadden 1994) |
| Finite-sample validity at n=300 | ✓ Monte Carlo–supported (SE/emp SD ≈ 1.01, Type I ≈ 0.05) |

**OVERALL CLASSIFICATION: VALID UNDER EXPLICIT ADDITIONAL CONDITIONS**

**Explicit conditions:**
1. First-order asymptotic validity only — not a finite-sample theorem; valid under strict exogeneity (E[εₜ|X] = 0) and symmetric Student-t innovations.
2. Quasi-differencing removes AR(1) first-order — requires √n-consistent ρ̂ (satisfied).
3. Finite-sample performance at n=300 is Monte Carlo–supported, not guaranteed outside the AC-N12 DGP — requires robustness study + Validation A/B.
4. Theoretical bread subtlety (§3.8) noted; empirically resolved at n=300.
5. df estimation is noisy at n=300 (df̂ mean ~8 vs true 5); breaks down for t(df) with df ≤ 4 (4th moment infinite).
6. Protected Holdout remains closed — exploratory evidence only.

---

## 9. Source Integrity

| File | SHA-256 | Role |
|------|---------|------|
| `c06_feasible_variants.py` (Phase 17 source) | `2E0052193C99241F58C45A0C02FD7D5555E9E820CD946EEC54050F9202F598C3` | C06-B estimator under test |
| `c06b_independent_reproduction.py` (Phase 19) | `7FF02F1BC76F06A668A3535BE7614AC21085BBC724DFABE8E8867F2BC83AF1C8` | Independent reproduction |
| `dgp_ac.py` (AC-11 staging) | `13A6608602BB4B97F5B47660857BE312C15F51596C377D40AF685DB2B1E0AC03` | DGP (data generation only) |

Phase 17 source artifacts were NOT modified during Phase 20.

---

*End of C06B_FINAL_MATHEMATICAL_VERIFICATION.md. Coordinator work incorporating subagent #1 (session ses_ddccf4f18ffeuA8nEHP6FmJQtw) and subagent #2 (feature dictionary/oracle audit) findings.*