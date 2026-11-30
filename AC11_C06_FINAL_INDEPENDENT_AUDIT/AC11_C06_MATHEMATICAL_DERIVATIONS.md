# AC-11 C06 — Mathematical Derivations and Reassessment

Project: HYBRID 3.0 AC-11
Component: C06 sandwich covariance (Student-t QMLE + robust sandwich SE)
Mode: EXPLORATORY_ONLY — Research Status PAUSED
Date: 2026-11-30

This document re-derives and reassesses every mathematical ingredient of the
C06 sandwich estimator, following the rejection of the previous
`DEVELOPMENT_CORRECTION_VERIFIED` verdict. It is a derivation document only;
it does not execute Monte Carlo, Validation A/B, or any confirmatory experiment.

---

## 1. Model and score

Quasi-differenced Student-t regression (per replication r):

    y_t^* = x_t^{*'} beta + u_t^*,      t = 2..n
    u_t^* ~ scaled t(df),   D_t = df * sigma_t^2 + (u_t^*)^2

The conditional log-likelihood contribution (up to a constant) for observation t:

    ell_t(beta) = -0.5*(df+1) * log(D_t)

with sigma_t treated as plug-in (estimated from data, held fixed) and df
treated as plug-in (estimated from data, held fixed).

Score for beta (k-vector), observation t:

    s_t = d ell_t / d beta
        = (df+1) * u_t * x_t^* / D_t                      (k,)

where x_t^* is the quasi-differenced regressor (k-vector including intercept).
The score ALREADY contains the regressor x_t^*; it must NOT be multiplied by X
again when forming the meat.

Stacking observations: S = [s_1, ..., s_n]' is (n, k).

---

## 2. Bread — estimating-equation Jacobian (conditional on fixed nuisance params)

The bread is the negative Jacobian of the score, evaluated at the plug-in
(sigma_t, df):

    A = - sum_t d s_t / d beta'

Differentiating s_t = (df+1) u x_t^* / D_t with u = y_t^* - x_t^{*'} beta
(so d u / d beta' = -x_t^{*'} ) and D_t = df sigma_t^2 + u^2:

    d s_t / d beta'
      = (df+1) * [ (d u / d beta') x_t^*' D_t - u x_t^* (d D_t / d beta') ] / D_t^2
    d D_t / d beta' = 2 u (d u / d beta') = -2 u x_t^{*'

    d s_t / d beta'
      = (df+1) * [ -x_t^* x_t^*' D_t + 2 u^2 x_t^* x_t^*' ] / D_t^2
      = (df+1) * (u^2 - df*sigma_t^2) / D_t^2 * x_t^* x_t^*'        (k,k)

Therefore

    A = - sum_t d s_t / d beta'
      = sum_t (df+1) * (df*sigma_t^2 - u^2) / D_t^2 * x_t^* x_t^*'

This is the Jacobian bread used by the corrected sandwich. It is symmetric
(each term x_t^* x_t^*' is symmetric) and conditional on the plug-in scale
sigma_t and df.

**Verified by central finite differences** on the actual score function
returned by `_t_irls_and_scores`: mean d s / d beta' = -A / n, to ~1e-9.

---

## 3. Meat

### 3.1 White (HC0) meat

    M_0 = Gamma_0 = sum_t s_t s_t' = S' S                         (k,k)

The score s_t already contains x_t^*, so M_0 = S' S — no second multiplication
by X. The previous defective implementation multiplied by X again
(X' diag(s_slope^2) X), which re-weights by x^2 and is wrong.

### 3.2 HAC / Newey-West meat (C06-C)

Define the lag cross-product

    Gamma_l = sum_{t=l+1}^{n} s_t s_{t-l}'                        (k,k)

which is generally NON-symmetric (Gamma_l != Gamma_l'). The exact symmetric
Newey-West meat is

    M_HAC = Gamma_0 + sum_{l=1}^{L} w_l (Gamma_l + Gamma_l'),
    w_l = 1 - l/(L+1)                                            (Bartlett weight)

Both directions of every lag cross-product are added (Gamma_l AND Gamma_l'),
so M_HAC is symmetric BY MATHEMATICAL CONSTRUCTION, not by ad-hoc
symmetrisation.

Boundary handling (standard Newey-West): for lag l, only pairs (t, t-l) with
both indices in range are included; pairs at the boundary are dropped, NOT
padded with zeros.

The previous defective implementation used `meat = meat + 2.0 * w * Gamma_l`,
i.e. a single non-symmetric Gamma_l. This made M_HAC non-symmetric and wrong.

**The independent test-suite reference derives Gamma_l + Gamma_l' from first
principles and never calls the development HAC helper.**

---

## 4. Sandwich covariance

    V = A^{-1} M A^{-1}'                                        (k,k)

with A the Jacobian bread and M the (White or HAC) meat. Slope SE:

    se(beta_1) = sqrt(V[1, 1])

Under the Newey-West construction with Bartlett weights, M_HAC is positive
semi-definite (Bartlett is a valid PSD kernel), so V is PSD when A is
non-singular. This was verified numerically (eigenvalues >= -tol) on
deterministic fixtures with demonstrably non-symmetric Gamma_l.

---

## 5. Normalization and scaling

Both bread A and meat M are sums over observations, so:

    doubling n  =>  A ~ n,  M ~ n  =>  V = A^{-1} M A^{-1}' ~ (1/n)(1/n)(n) = 1/n

Hence SE ~ 1/sqrt(n). Verified: doubling the sample halves V and halves SE
(by 1/sqrt(2)).

Parameter scaling: scaling the j-th regressor by c scales the corresponding
SE by 1/c and leaves other SEs unchanged. Verified for slope and intercept.

---

## 6. Nuisance-parameter limitation (PRESERVED, not claimed resolved)

The Jacobian A above is CONDITIONAL on the plug-in (fixed) scale σₜ and df.
Orthogonality must be stated precisely, because a nonzero pointwise
cross-derivative is NOT by itself evidence of non-orthogonality.

For the symmetric Student-t log-likelihood (ηₜ = log σₜ²):

    ℓₜ = C + (df/2)·ηₜ - ½(df+1)·log(Dₜ) + ½(df+1)·log df,
    Dₜ = df·σₜ² + uₜ²,   uₜ = y*ₜ - x*'ₜβ

The β-score is sₜ = (df+1)·uₜ·x*ₜ/Dₜ. The pointwise cross-derivatives are:

    ∂sₜ/∂ηₜ = -(df+1)·df·σₜ²·uₜ·x*ₜ / Dₜ²
    ∂sₜ/∂df  =  uₜ·x*ₜ·(uₜ² - σₜ²) / Dₜ²

Both are ODD functions of uₜ (uₜ times an even function of uₜ; σₜ and x*ₜ are
fixed conditional on X). Under the distributional assumptions required for
odd/even symmetry — correct specification (β at the true value) and symmetric
innovations uₜ | X ~ scaled-t(df) — the EXPECTED cross-information is zero:

    E[∂sₜ/∂ηₜ | X] = 0,     E[∂sₜ/∂df | X] = 0

so the population cross-information between the β-score and the (scale, df)
scores is ZERO under the correctly specified symmetric Student-t model with
fixed nuisance parameters. This is the Newey & McFadden (1994) two-step QMLE
orthogonality: plugging in a √n-consistent nuisance estimate does not affect
the first-order asymptotic variance of β̂.

**This orthogonality result does NOT survive the actual data-driven estimation
procedure:**

- scale is estimated by BIC forward selection (discrete, non-smooth,
  data-dependent model selection — standard smooth-estimator asymptotics do not
  apply; post-selection assumptions are required);
- df is estimated by method of moments from the same residuals entering the
  β-score;
- scale and df are re-estimated iteratively (scale → df → t-IRLS × 3), not in a
  single two-step;
- ρ enters the quasi-differencing transformation, and no orthogonality result
  for ρ is established.

Therefore the sandwich is a CONDITIONAL plug-in estimator. This is
SOFTWARE-level correctness of the conditional sandwich (verified by derivation +
central finite differences + deterministic tests), NOT a claim of FULL
nuisance-parameter inferential validity. The full nuisance-parameter Jacobian —
derivatives w.r.t. σ and df including iterative re-estimation, BIC/Lasso subset
selection in C06-B/C06-C, and the Lasso penalty/lambda selection in C06-C —
has NOT been established. The limitation is preserved and documented; it is NOT
concluded resolved.

See `AC11_C06_NUISANCE_PARAMETER_ANALYSIS.md` for the complete, consistent
nuisance-parameter analysis.

---

## 7. Claims summary (kept separate, never conflated)

| Claim | Status |
|---|---|
| Mathematical correctness of the CONDITIONAL sandwich (fixed σ, df) | Verified by derivation + FD + deterministic tests |
| Software correctness of the implementation | Verified by deterministic test suite (214 checks, all pass) |
| Full nuisance-parameter inferential validity | NOT established — documented limitation |
| Historical evidence validity | Not re-adjudicated here; frozen artifacts unchanged |
| AC-11 governance status | Research Status PAUSED; no governance, gate, or holdout changes |

---

## 8. What was NOT done (per restrictions)

- No Monte Carlo execution.
- No Validation A/B execution.
- No new seed generation or reservation.
- No confirmatory experiment.
- No protected holdout access.
- No change to frozen production source, preregistration, governance, Experiment Gate, HoldoutGuard, or STOP controls.
