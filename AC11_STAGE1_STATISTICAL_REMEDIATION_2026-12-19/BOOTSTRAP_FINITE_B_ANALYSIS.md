# Finite-B Bootstrap Quantile Analysis (Sonnet F-07) — independent derivation

**Status: MATHEMATICALLY PROVEN under idealized assumptions; INFERRED for real
bootstrap procedures; EMPIRICAL STATUS UNKNOWN and forbidden to obtain.**

No change to `B = 2000`, `np.quantile` interpolation or the frozen preregistration
was made. No RNG, Monte Carlo or confirmatory computation was used.

## 1. Code and frozen constants

`stats_ac_ci.py:785-815` `bootstrap_t_ci_from_t_samples()` uses
`np.quantile(t_boot, lo_q, axis=0)` and `np.quantile(t_boot, hi_q, axis=0)` with
default `method="linear"` = **Type 7**, on `B` bootstrap t-statistics.
Frozen constants: `B = 2000` (prereg §2 element 6), `N = n_rep = 10,000`,
levels 90/95/99, band `nominal ± 1.96√(nominal(1−nominal)/N)`.

## 2. Exact order-statistic derivation

Let `t_1 … t_B` be i.i.d. draws from a continuous CDF `F` with quantile `Q=F^{-1}`
(twice differentiable), and `U_(1)<…<U_(B)` the order statistics of `B` i.i.d.
Uniform(0,1) variables. Then `U_(j) ~ Beta(j, B+1−j)` and

  **E[U_(j)] = j/(B+1)  exactly**,  Var[U_(j)] = j(B+1−j)/[(B+1)²(B+2)].

Type-7 quantile at probability `p`: with `h=(B−1)p+1`, `k=floor(h)`, `g=h−k`,

  Q̂_p = (1−g)·t_(k) + g·t_(k+1).

Hence the **effective plotting probability**

  **p_eff(p) = (k+g)/(B+1) = (1+(B−1)p)/(B+1).**

For the uniform/PIT pivot (`Q` = identity) this is exact:
`E[Q̂_p] = (1+(B−1)p)/(B+1)`. For a general smooth continuous pivot,
Taylor expansion about `p_eff` gives linear interpolation terms that cancel
exactly:

  (1−g)(−g Q′) + g(1−g) Q′ = 0,

and the remaining term is `O(B^{-2})`:

  E[Q̂_p] − Q(p_eff) = ½ Q″(p_eff)/(B+1)² · [g(1−g)+p_eff(1−p_eff)] + O(B^{-3}).

So Sonnet's formula is **exactly correct for an exact/uniform pivot**, and its
first-order shrinkage is universal for any smooth continuous pivot; the
`O(B^{-2})` correction is method-dependent.

## 3. Coverage deviation

Two-sided bootstrap-t tails use `α/2` and `1−α/2`, so effective tail levels are
`p_lo=(1+(B−1)α/2)/(B+1)`, `p_hi=(1+(B−1)(1−α/2))/(B+1)`. Under an exact pivot,

  E[Coverage] = p_hi − p_lo + O(B^{-2}) = C·(B−1)/(B+1) + O(B^{-2}),

with `C = 1−α`. Therefore

  **ΔC = −2C/(B+1).**

Sanity check at B=2, C=0.95: effective tails 0.3417/0.6583 give coverage
0.3167 = 0.95/3 — two draws cannot deliver 95% coverage, and the direction is
CI-too-narrow. This confirms the sign and mechanism.

## 4. Exact numbers at B = 2000

| Nominal C | ΔC = −2C/2001 | Hypothetical true coverage | p_eff(α/2) | p_eff(1−α/2) |
|---|---:|---:|---:|---:|
| 90% | −0.000899550 | 0.899100450 | 0.050449775 | 0.949550225 |
| 95% | −0.000949525 | 0.949050475 | 0.025474763 | 0.974525237 |
| 99% | −0.000989505 | 0.989010495 | 0.005494753 | 0.994505247 |

These match Sonnet's stated −0.00090/−0.00095/−0.00099 to the quoted precision.

## 5. Exact binomial acceptance probabilities

The band center and variance use **nominal** `l`; acceptance is
`Σ_{k=ceil(N(l−hw))}^{floor(N(l+hw))} C(N,k) c^k (1−c)^{N−k}` with `hw=1.96√(l(1−l)/N)`.
Computed with exact binomial CDFs (`scipy.stats.binom`) and independently
reproduced by a log-gamma PMF sum in `docs/INDEPENDENT_QUANT_ANALYSIS_EVIDENCE.md`.

| Nominal | Integer band | P(accept | c=nominal) | P(accept | c=nominal+ΔC) | Shift in binomial σ | Shift / half-band |
|---|---:|---:|---:|---:|---:|
| 90% | [8942, 9058] | 0.948850 | 0.937177 | 0.2999 | 0.1530 |
| 95% | [9458, 9542] | 0.948884 | 0.923991 | 0.4357 | 0.2223 |
| 99% | [9881, 9919] | 0.950272 | **0.820617** | **0.9945** | **0.5074** |

At 99% the mean shift consumes essentially one full binomial standard deviation
(9.895 counts against σ≈9.95), i.e. about half the ±1.96σ half-band. Remaining
lower-side margin is only ≈0.966σ (vs 1.96σ under the unbiased benchmark);
expected coverage 0.989010 sits only ≈0.000961 above the 0.988049 lower bound.
About 18% of replications would fall below the band purely from this effect.

**Conclusion:** Sonnet's claim that F-07 can reduce frozen MC acceptance even for
an ideal bootstrap is **VERIFIED as exact arithmetic under the stated model**,
and is materially important at 99%. The 90%/95% effects are smaller but still
lower acceptance from ≈0.949 to ≈0.937/0.924.

## 6. Evidentiary tiers (strict separation)

**(i) Mathematically proven (VERIFIED).** The order-statistic formula, the
`O(1/B)` cancellation, ΔC, and the exact binomial sums above — given i.i.d.
continuous pivots, Type-7 quantiles, and i.i.d. Bernoulli coverage indicators.

**(ii) Idealized only.** The equality `E[Q̂_p]=(1+(B−1)p)/(B+1)` is exact for a
PIT/uniform pivot; for a general t-pivot it holds to `O(1/B)` with an
`O(B^{-2})` method-dependent remainder. The bootstrap-t pivot here is only
asymptotically pivotal: `se_b` is estimated, residuals are reused, n=300, and
DWB/block-wild multipliers alter dependence. Direction (coverage below nominal)
is plausible; magnitude is an extrapolation.

**(iii) Not transferable without care.** Residual bootstrap, ordinary wild,
dependent wild and block-wild have different dependence and studentization
paths. DWB's RMS normalization is algebraically inert in the studentized t path,
while block-wild's destroyed serial covariance is a separate first-order defect
that dominates this tiny finite-B term. No blanket claim for all four procedures
is made.

**(iv) Requires forbidden empirical confirmation (UNKNOWN / BLOCKED).** The
realized deviation for any method×DGP×level would require Monte Carlo or
confirmatory computation with protected seeds — prohibited here.

## 7. Owner options (NOT chosen here)

1. Keep B and add an analytically justified finite-B allowance (changes frozen criterion).
2. Increase B in a new preregistration.
3. Use a different quantile convention (e.g. plotting-position `(k)/(B+1)`) in a new preregistration.
4. Keep the procedure but strictly limit interpretation to descriptive reporting.

No option was selected; see `OWNER_DECISIONS_REQUIRED.md` item 11.

## 8. Tests using no RNG

`test_E01` verifies the exact order-statistic algebra for B∈{1999,2000,5000}.
`test_E02` recomputes ΔC and the acceptance probabilities with exact binomial
CDFs. `test_E04` confirms `np.quantile` default is Type-7. No test samples data.
