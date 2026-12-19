# D5 / D4 / D8 / D10 CRITICAL REVIEW — HYBRID_AB_POSITIVE_CONTROLS_EXTENSION

**Project:** HYBRID 3.0 — Phase AB Positive Controls Extension  
**Audit Mode:** READ-ONLY  
**Review Date:** 2026-11-24

---

## D5 — HAC power 0.9537 at β=0.10

### 1. Verification of reported power

**Reported:** HAC power = 0.9537 at β₁=0.10 (Seed A), 0.9581 (Seed B).
**Recalculated:** 9537/10000 = 0.9537 (Seed A), 9581/10000 = 0.9581 (Seed B).
**Source:** `results/seed_a/cell_D5_b0.1_hac.json` (rejects=9537, denominator=10000), `results/cell_D5_b0.1_hac.json` (rejects=9581).
**Verdict:** **CONFIRMED.** Power matches exactly.

### 2. Type I error calibration for D5/HAC null DGP

**Source:** `results/size_baseline.json`, D5/HAC entry.
- Rejects: 528, Denominator: 10,000, Rate: 0.0528
- Primary MC CI: [0.04573, 0.05427]
- Pass primary AC-1: **YES** (0.0457 ≤ 0.0528 ≤ 0.0543)
- MC SE: 0.00224, 95% CI: [0.04842, 0.05718]

**Verdict:** D5/HAC is **size-valid**. The Type I error is correctly calibrated at nominal α=0.05. Power of 0.9537 is interpretable as level-α power.

### 3. Predictor persistence, error dependence, effect scaling

From `dgp_phase_ab.py` lines 121-131 (`dgp_D5_persistent_predictor`):

```python
def dgp_D5_persistent_predictor(n, R, beta1=0.0, beta0=0.0, rho_x=0.9, seed=None):
    """D5: Persistent predictor.
    x = AR(1) rho_x=0.9; eps ~ iid N(0,1).
    """
    rng = np.random.default_rng(seed)
    innov = rng.standard_normal((R, n))
    sd_innov = np.sqrt(max(1e-12, 1.0 - rho_x ** 2))
    x = _ar1_vectorized(n, R, rho_x, innov, 1.0, seed)
    eps = rng.standard_normal((R, n))
    y = beta0 + beta1 * x + eps
    return y, _make_X(n, R, x)
```

**Predictor persistence:** x follows AR(1) with ρ_x=0.9. Stationary variance:
Var(x) = 1 / (1 − ρ²) = 1 / (1 − 0.81) = 1 / 0.19 ≈ 5.26

Compared to iid N(0,1) (Var=1), the persistent predictor has ~5.3× the variance. This dramatically reduces the standard error of β̂₁:
SE(β̂₁) ≈ σ_ε / √(n · Var(x)) = 1 / √(300 × 5.26) ≈ 1 / 39.7 ≈ 0.025

Cell file confirms: `beta_sd = 0.0269` (Seed A), matching the theoretical calculation.

**Effect scaling:** β₁=0.10 on a predictor with SD(x) ≈ 2.29 yields:
- Signal variance: β₁² · Var(x) = 0.01 × 5.26 ≈ 0.0526
- Noise variance: σ² = 1.0
- Signal-to-noise ratio: 0.0526 / 1.0 ≈ 0.053
- Non-centrality: β₁ / SE(β̂₁) ≈ 0.10 / 0.025 ≈ 4.0

A t-statistic of ~4.0 with df=298 gives power ≈ 0.95 at α=0.05. This exactly matches the observed 0.9537.

**Error dependence:** eps ~ iid N(0,1). No serial dependence, no heteroskedasticity. HAC with lag=4 is slightly conservative but correctly sized (0.0528 ≈ 0.05).

### 4. Genuine or artifact?

**Verdict: GENUINE, not an artifact.**

The power of 0.9537 at β=0.10 is a real statistical consequence of:
1. Highly persistent predictor (AR(1) ρ=0.9) → high Var(x) → low SE(β̂₁)
2. Correctly sized HAC test (Type I error 0.0528 within [0.0457, 0.0543])
3. iid errors → no dependence-induced size distortion

The "weak effect" label (β=0.10) is misleading for D5 because the effective signal-to-noise ratio is high due to predictor persistence. A β=0.10 effect on a highly persistent regressor is statistically easy to detect.

**Important caveat:** Bootstrap and permutation on D5 are size-INVALID (under-reject at 0.0437/0.0447, below the [0.0457, 0.0543] AC-1 band), yet show near-perfect power (0.9482–1.0000). Their results are uninterpretable per AC-1 despite appearing powerful. Only HAC on D5 provides valid inference.

---

## D4 — Volatility formula unrecoverable

### 1. Why the volatility formula is unrecoverable

From `dgp_phase_ab.py` lines 94-118 (`dgp_D4_hetero_plus_ar1`):

```python
def dgp_D4_hetero_plus_ar1(n, R, beta1=0.0, beta0=0.0, rho=0.4, seed=None):
    """D4: Heteroskedastic + autocorrelated.
    x ~ iid N(0,1); eps ~ AR(1) rho=0.4 x stochastic volatility.
    Phase Y protocol: "AR(1) rho=0.4 x stochastic volatility | rho=0.4, vol trend".
    The volatility trend is underspecified in Phase Y (no exact formula given).
    Implementation: eps_t = rho*eps_{t-1} + sd_innov*sigma_t*z_t with
    sigma_t = 0.5 + |x_t| (heteroskedasticity linked to x, matching the spirit
    of "hetero + ar1"). The exact vol-trend formula is UNRECOVERABLE from the
    Phase Y protocol and is documented as such in DGP_MAPPING.md."""
    rng = np.random.default_rng(seed)
    x = rng.standard_normal((R, n))
    sigma_t = 0.5 + np.abs(x)  # volatility linked to x
    sd_innov = np.sqrt(max(1e-12, 1.0 - rho ** 2))
    innov_e = rng.standard_normal((R, n))
    eps = np.empty((R, n))
    eps[:, 0] = rng.standard_normal(R) * sigma_t[:, 0]
    for t in range(1, n):
        eps[:, t] = rho * eps[:, t - 1] + sd_innov * sigma_t[:, t] * innov_e[:, t]
    y = beta0 + beta1 * x + eps
    return y, _make_X(n, R, x)
```

**Search of existing sources for original definition:**
- `AB_EXTENSION_SOURCE_MANIFEST.json` D4 entry: `"source": "Phase Y base set — CAUTION: UNRECOVERABLE volatility formula"`
- Source code comment: "The exact vol-trend formula is UNRECOVERABLE from the Phase Y protocol"
- No `DGP_MAPPING.md` found in the workspace (referenced in code comment but not present)
- No Phase Y protocol document found in the extension workspace

**The implementation uses `sigma_t = 0.5 + |x_t|` as an implementation choice** — not the original Phase Y formula. The code explicitly documents this as "matching the spirit of hetero + ar1" rather than the exact specification.

### 2. Do NOT reconstruct or replace

**Confirmed:** No attempt was made to recover or replace the original volatility formula. The implementation-choice formula (`sigma_t = 0.5 + |x_t|`) is retained as-is. This is correct per the audit instructions.

### 3. Size calibration (from size_baseline.json)

| Method | Rejects | Rate | AC-1 pass? |
|--------|---------|------|------------|
| HAC | 572 | 0.0572 | FAIL (>0.0543) |
| Bootstrap | 1,779 | 0.1779 | FAIL (catastrophic, ~3.56× nominal) |
| Permutation | 1,785 | 0.1785 | FAIL (catastrophic, ~3.57× nominal) |

All methods are severely size-distorted on D4.

### 4. Conclusions that are unverifiable

All D4 power figures are **implementation-choice results only**, not level-α power:

| β | HAC power | Bootstrap power | Permutation power | Status |
|---|-----------|-----------------|-------------------|--------|
| 0.10 | 0.1525 | 0.3241 | 0.3177 | Uninterpretable |
| 0.20 | 0.4008 | 0.6268 | 0.6235 | Uninterpretable |
| 0.40 | 0.9069 | 0.9736 | 0.9742 | Uninterpretable |

**Unverifiable conclusions:**
- Any claim about "D4 power at β=0.40" — depends on the unrecoverable volatility formula
- Any claim that bootstrap/permutation "detect" effects on D4 — size is catastrophically distorted (0.178)
- Any comparison of D4 results to the original Phase AB implementation — the DGP itself is not the original
- Any conclusion about whether effects exist on D4 — cannot distinguish true power from size-distortion artifacts

**Verdict: D4 conclusions must be classified as unverifiable.** The DGP is not the original Phase Y specification, and all methods are size-invalid.

---

## D8/D9/D10 — Effect injection, statistical assumptions, non-detection

### 1. Effect injection verified

From `dgp_phase_ab.py` (addendum DGPs, lines 174-216):

**D8** — x-dependent variance (`dgp_D8_x_dependent_variance`):
```python
sigma_t = 0.5 + 0.5 * np.abs(x)
eps = rng.standard_normal((R, n)) * sigma_t
y = beta0 + beta1 * x + eps
```
Effect β₁ is injected via `beta1 * x`. Error variance depends on |x| (heteroskedasticity linked to regressor).

**D9** — Structural breaks (`dgp_D9_structural_breaks`):
```python
eps[:, shift_at:] += delta  # delta=1.0 mean shift at n/2
y = beta0 + beta1 * x + eps
```
Effect β₁ injected via `beta1 * x`. Errors have a mean shift (structural break) at mid-sample.

**D10** — Heavy tails (`dgp_D10_heavy_tails`):
```python
scale = np.sqrt(df / (df - 2.0))  # df=5, scale to unit variance
eps = rng.standard_t(df, size=(R, n)) / scale
y = beta0 + beta1 * x + eps
```
Effect β₁ injected via `beta1 * x`. Errors follow Student-t(df=5), scaled to unit variance (heavy-tailed, finite variance, infinite kurtosis).

**Verdict: Effects ARE genuinely injected in all three DGPs.** β₁ ≠ 0 is present in the data generation.

### 2. Statistical assumptions violated

| DGP | Assumption violated | Consequence |
|-----|---------------------|-------------|
| D8 | Homoskedasticity; error variance depends on |x| | Standard errors inconsistent; test size distorted |
| D9 | Stationarity; error mean shift at n/2 | OLS biased/inconsistent; test size distorted |
| D10 | Normality (finite kurtosis) | Heavy tails; t-tests may be size-distorted |

Additionally, permutation test validity requires exchangeability of errors under H0. D8 (variance depends on x), D9 (mean shift), and D10 (heavy tails) all violate exchangeability in different ways.

### 3. Why no effects were "detected"

**Raw power is HIGH on all three DGPs:**

Seed A, β=0.20 medium effect:
- D8: HAC 0.7332, Bootstrap 0.8816, Permutation 0.8801
- D9: HAC 0.8690, Bootstrap 0.8678, Permutation 0.8655
- D10: HAC 0.9301, Bootstrap 0.9299, Permutation 0.9281

Seed A, β=0.40 strong effect:
- D8: HAC 0.9989, Bootstrap 1.0000, Permutation 0.9999
- D9: HAC 0.9999, Bootstrap 0.9999, Permutation 1.0000
- D10: HAC 0.9999, Bootstrap 1.0000, Permutation 0.9999

**BUT: ALL methods are size-invalid (size_valid=false/null) on D8/D9/D10.**

No negative-control baseline was ever computed for D8/D9/D10 (they are new addendum DGPs). `size_baseline.json` has no entries for them. Per AC-1, power is uninterpretable where Type I error is not established within [0.0457, 0.0543].

### 4. Low power vs invalid testing — critical distinction

| Question | Answer |
|----------|--------|
| Were effects injected? | YES (β₁ ≠ 0 in all three DGPs) |
| Is raw power low? | NO — raw power is 0.73–1.00 at medium/strong effects |
| Are tests size-valid? | NO — no baseline established; all flagged size-invalid/unknown |
| Is this low power? | NO — this is INVALID TESTING |
| Can we conclude "no effect detected"? | NO — cannot distinguish true null from size-distorted alternative |

**Verdict:** The "non-detection" on D8/D9/D10 is **NOT** evidence of low power. It is a consequence of the AC-1 size-validity precondition not being met. High raw power (0.88–1.00) combined with unknown size distortion means the results are uninterpretable. The correct statement is: "we cannot validly detect effects on D8/D9/D10 because no size-valid test has been established," NOT "there are no effects to detect."

**Do not treat failure to detect as evidence of absence.** Effects were injected; the tests are simply not calibrated.

---

## Summary Table

| DGP | Effect injection genuine? | Type I error calibrated? | Power interpretable? | Primary issue |
|-----|--------------------------|-------------------------|---------------------|---------------|
| D5 | YES (β₁ in y = β₀ + β₁x + ε) | YES (HAC: 0.0528) | YES (HAC only) | Genuine high power from persistent x |
| D4 | YES (β₁ in y = β₀ + β₁x + ε) | NO (all methods fail) | NO | Volatility formula unrecoverable; size-distorted |
| D8 | YES (β₁ in y = β₀ + β₁x + ε) | UNKNOWN (no baseline) | NO | x-dependent variance; no size baseline |
| D9 | YES (β₁ in y = β₀ + β₁x + ε) | UNKNOWN (no baseline) | NO | Structural breaks; no size baseline |
| D10 | YES (β₁ in y = β₀ + β₁x + ε) | UNKNOWN (no baseline) | NO | Heavy tails; no size baseline |

**End of D5_D4_D8_D10_REVIEW.md**