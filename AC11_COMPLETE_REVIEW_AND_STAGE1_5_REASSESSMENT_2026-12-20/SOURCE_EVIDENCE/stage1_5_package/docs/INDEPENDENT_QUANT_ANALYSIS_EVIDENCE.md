# AC-11 Stage 8 V2 — Quant-Analyst Statistical Methodology Review

**Role:** Quant Analyst subagent (HYBRID 3.0), authorized *remediation* of AC-11.
**Scope:** STRICTLY ANALYTIC, READ-ONLY methodology review of the frozen Stage 8 V2 historical baseline.
**Date:** 2026-12-19.

## 0. Compliance, evidence base, and claim-status convention

### 0.1 Hard constraints observed (VERIFIED)
- No confirmatory pipeline, `runner.main()`, `generate_confirmatory_data`, `compute_ci_coverage_for_dgp_method`, Monte Carlo coverage experiment, or any random-number-generating research computation was run.
- No confirmatory seed (555774268, 2026112704, 2026112703) was used in any computation. The scratch script `AC11_STAGE1_ANALYSIS_WORK/_quant_calc.py` uses only `math`/`fractions` deterministic algebra and no RNG of any kind.
- No source file, manifest, lock, preregistration, governance file, or STOP file was modified. The only file created is this report plus the local deterministic scratch script.
- No B change and no quantile-convention change is proposed. B = 2000 and Type-7 (`np.quantile` default) are treated as frozen.

### 0.2 Files read (evidence paths)
- `D:\ft_userdata\GITHUB\AC11_STAGE8_FINAL_TEST_CORRECTION_V2_2026-12-19\corrected_candidate\stats_ac.py` (abbrev. **SC**)
- `D:\ft_userdata\GITHUB\AC11_STAGE8_FINAL_TEST_CORRECTION_V2_2026-12-19\corrected_candidate\stats_ac_ci.py` (abbrev. **SCI**)
- `D:\ft_userdata\GITHUB\AC11_STAGE8_FINAL_TEST_CORRECTION_V2_2026-12-19\manifests\AC11_PREREGISTRATION_V1_4_0_AC11.md` (abbrev. **PR**)
- Deterministic calculations: `D:\ft_userdata\AC11_STAGE1_ANALYSIS_WORK\_quant_calc.py`

### 0.3 Claim statuses
- **VERIFIED** — proven from source code by direct reading, or proven by exact algebra/arithmetic performed here.
- **REPORTED** — stated in code comments or preregistration but not independently validated here.
- **INFERRED** — mathematically plausible extrapolation beyond the proven idealized model; not established for the actual DGP/method combination.
- **UNKNOWN** — cannot be determined without running forbidden empirical/Monte Carlo work.
- **BLOCKED** — cannot be adjudicated under the frozen protocol without new preregistration/authorization.

### 0.4 Verdict summary

| Item | Core finding | Verdict |
|---|---|---|
| A | Finite-B Type-7 quantile shrinks effective coverage by ΔC = −2C/(B+1); at B=2000 ≈ −0.00099; 99% MC acceptance collapses to 0.821 | VERIFIED (idealized + arithmetic); INFERRED for real bootstrap; UNKNOWN empirically |
| B | Bandwidth fixed from replication 0 and reused for all R — cross-replication coupling | VERIFIED (code); fix requires prospective preregistration for acceptance |
| C | Pooled AR(1) phi + spurious 1/|1−φ| SE re-color (φ=0.5 ⇒ 2× SE, 4× variance) | VERIFIED (code + algebra); prospective |
| D | DWB multiplier AR(1) kernel not Shao-matched; RMS normalization cancels in studentized path but couples the null-test path | VERIFIED/INFERRED as separated below |
| E | Block resampling + independent per-time multipliers ⇒ E[u*_t u*_s]=0 for t≠s; serial covariance destroyed | VERIFIED (proof); prospective fix |
| F | Mammen/Rademacher weights and probabilities exactly correct; classical (homoskedastic) studentization limits hetero-DGP validity — not a blanket invalidation | VERIFIED (exact moments) / PARTIAL |

---

## A. Sonnet F-07: finite-B Type-7 quantile bias

### A.1 Code evidence (VERIFIED)
`SCI:785-815`, specifically `SCI:806-807`:
```
t_lo = np.quantile(t_boot, lo_q, axis=0)   # lo_q = alpha/2
t_hi = np.quantile(t_boot, hi_q, axis=0)   # hi_q = 1-alpha/2
lo = beta_obs - t_hi * se_obs
hi = beta_obs - t_lo * se_obs
```
`np.quantile` default `method="linear"` is **Type 7**. B = 2000 is fixed by `PR:61`; conf levels 90/95/99 by `SCI:786` and `PR:66-67`; N = n_rep = 10,000 by `PR:57,66`.

### A.2 Exact order-statistic derivation

Let the bootstrap pivot statistics be t₁,…,t_B, i.i.d. from a continuous CDF F with quantile function Q = F^{-1} (twice differentiable). Let U_(1)<…<U_(B) be the order statistics of B i.i.d. Uniform(0,1) variables. Standard fact: U_(j) ~ Beta(j, B+1−j), hence

**E[U_(j)] = j/(B+1) exactly**,  Var[U_(j)] = j(B+1−j)/[(B+1)²(B+2)].

Taylor-expand t_(j) = Q(U_(j)) about j/(B+1):
E[t_(j)] = Q(j/(B+1)) + ½ Q''(j/(B+1))·Var[U_(j)] + O(B^{-2}).

For probability p, the Type-7 quantile is
Q̂_p = (1−g)·t_(k) + g·t_(k+1),  k = floor((B−1)p)+1,  g = (B−1)p − floor((B−1)p).

Define the **effective plotting probability**
**p_eff(p) = (k+g)/(B+1) = (1+(B−1)p)/(B+1).**

Expand Q(k/(B+1)) and Q((k+1)/(B+1)) about p_eff:
k/(B+1) = p_eff − g/(B+1),  (k+1)/(B+1) = p_eff + (1−g)/(B+1).
The O(1/B) linear-interpolation terms cancel exactly:
(1−g)[−g Q'] + g[(1−g) Q'] = 0.
The surviving bias is O(B^{-2}):
E[Q̂_p] − Q(p_eff) = ½ Q''(p_eff)/(B+1)² · [g(1−g) + p_eff(1−p_eff)] + O(B^{-3}).

**Therefore, under the assumptions** (i) t_b i.i.d. from continuous F, (ii) Q twice differentiable, (iii) Type-7 interpolation, (iv) finite B:
- For the **Uniform/PIT pivot** (F(u)=u, Q=identity, e.g. U=F(T)) the equality is **exact**: E[Q̂_p] = (1+(B−1)p)/(B+1).
- For a general smooth continuous pivot: E[F(Q̂_p)] = p_eff + O(B^{-2}), equivalently E[Q̂_p] = F^{-1}(p_eff) + O(B^{-2}). The first-order O(1/B) shrinkage is universal and independent of F.

### A.3 Coverage deviation ΔC (VERIFIED under the idealized model)
Two-sided bootstrap-t CI uses tail levels α/2 and 1−α/2. Their effective levels are
p_lo = (1+(B−1)α/2)/(B+1),  p_hi = (1+(B−1)(1−α/2))/(B+1).
Under an exact pivot, coverage = F(q_hi) − F(q_lo); taking expectations and using A.2,
E[Coverage] = p_hi − p_lo + O(B^{-2}) = C·(B−1)/(B+1) + O(B^{-2}), where C = 1−α.

**ΔC = C(B−1)/(B+1) − C = −2C/(B+1).**

Independent sanity check B=2, C=0.95: p_eff tails 0.3417 / 0.6583 ⇒ coverage 0.3167 = 0.95/3 ✓ (a 2-draw bootstrap cannot deliver 95% coverage; direction = CI too narrow).

### A.4 Numbers at B = 2000 (exact arithmetic, VERIFIED)

| C | ΔC = −2C/2001 | true coverage C+ΔC | p_eff(α/2) | p_eff(1−α/2) |
|---|---|---|---|---|
| 0.90 | −0.000899550 | 0.899100450 | 0.050449775 | 0.949550225 |
| 0.95 | −0.000949525 | 0.949050475 | 0.025474763 | 0.974525237 |
| 0.99 | −0.000989505 | 0.989010495 | 0.005494753 | 0.994505247 |

All three p_eff differences reproduce C+ΔC to 9 decimals (`_quant_calc.py`).

### A.5 Exact binomial acceptance at N = 10,000

Band per `PR:66-67`: [N·l − 1.96√(N l(1−l)), N·l + 1.96√(N l(1−l))], l = **nominal** (the band center and variance use nominal, not c_true). Acceptance = Σ_{k=ceil(lo)}^{floor(hi)} C(10000,k) c^k (1−c)^{10000−k}, computed exactly with log-gamma PMFs (no approximation, no RNG).

| C | band (coverage) | integer k range | σ_nom (counts) | N·\|ΔC\| (counts) | shift/σ | shift / half-band | P(accept \| c=C+ΔC) | P(accept \| c=C, unbiased) |
|---|---|---|---|---|---|---|---|---|
| 0.90 | [0.89412, 0.90588] | [8942, 9058] | 30.000 | 8.9955 | 0.2999 | 0.1530 | **0.937177** | 0.948850 |
| 0.95 | [0.94573, 0.95427] | [9458, 9542] | 21.794 | 9.4953 | 0.4357 | 0.2223 | **0.923991** | 0.948884 |
| 0.99 | [0.98805, 0.99195] | [9881, 9919] | 9.950 | 9.8951 | **0.9945** | **0.5074** | **0.820617** | 0.950272 |

(The unbiased acceptance is ≈0.95 up to integer-boundary/discreteness effects — benchmark confirmed.)

**Monte-Carlo band units at 99% (exact):** the finite-B bias shifts the binomial mean by **0.9945 binomial standard deviations** — essentially one full σ — which is **0.507 of the ±1.96σ half-band**. Remaining lower-side margin from the true mean to the lower critical bound is only **0.966σ** (vs 1.96σ under the unbiased benchmark); equivalently the expected coverage 0.989010 sits just 0.000961 above the 0.988049 lower bound, i.e. ≈0.97 coverage-σ. Consequently ≈18% of 99%-level replications would fall *below* the acceptance band purely from this finite-B effect. At 90%/95% the shift is 0.30σ / 0.44σ and acceptance falls to ≈0.937 / ≈0.924 — milder but still material. This is the exact quantitative content of the Sonnet F-07 concern.

### A.6 Strict separation of evidentiary tiers

**(i) Mathematically proven under idealized assumptions (VERIFIED).** A.2–A.5 hold exactly for i.i.d. continuous exact pivots with Type-7 quantiles and for i.i.d. Bernoulli(c) coverage indicators. These are exact formulas and exact binomial sums, not simulations.

**(ii) Conditional extrapolation to real residual/wild/DWB/block-wild bootstrap (INFERRED).** In the actual code the pivot is only asymptotically pivotal: se_b is estimated (`SCI:747-782`), residuals are reused (`SCI:1017-1044`), block/DWB multipliers alter dependence (`SCI:1071-1265`), and n = 300 (`PR:26`). The direction (coverage below nominal) is plausibly preserved, but the magnitude ΔC = −2C/(B+1) is a *leading-order idealized* term; O(B^{-2}) and O(1/n) terms, studentization error, and DGP dependence can shift it either way. In particular DWB's RMS normalization (D below) and block-wild's destroyed serial covariance (E below) are separate first-order defects that dominate the tiny finite-B term at the 99% level. No claim of exact realized coverage for any real method×DGP is made here.

**(iii) Requires forbidden empirical confirmation (UNKNOWN / BLOCKED).** Determining the *realized* coverage deviation for any of the 12 methods × DGPs × 3 levels would require running the Monte Carlo / confirmatory pipelines with protected seeds — explicitly forbidden. This review therefore does **not** assert that any specific method passes or fails AC-11 acceptance. **No change to B or to the quantile convention is proposed** (frozen per `PR:349`).

---

## B. hac_andrews — single bandwidth shared across all R replications

### B.1 Code evidence (VERIFIED)
`SC:202-219` `_andrews_bandwidth(resid, x, n, k)`: AR(1) ρ̂ from `resid.ravel()`, `alpha_hat = 4ρ̂²/(1−ρ̂²)²`, `c=1.1447`, `L_opt = max(1, int(round(c·(n·α̂²)^{1/3})))`, capped at n−1. Note the `x` argument is **never used** in the body.

`SC:222-243` `newey_west_regression_andrews`:
```
XtX0 = X[0].T @ X[0]; beta0 = XtX0_inv @ (X[0].T @ y[0])
resid0 = y[0] - X[0] @ beta0                  # SC:239
lag = _andrews_bandwidth(resid0, X[0], n, k)  # SC:240 -- ONCE, from replication 0
return newey_west_regression(y, X, lag=lag, ...)   # SC:242 -- scalar reused for all R
```
The downstream `newey_west_regression(y, X, lag, ...)` (`SC:123-199`) is itself correctly vectorized across R: β, residuals, scores U, meat S, and vcov are computed per replication (`SC:149-178`). The **only** cross-replication coupling is the single scalar `lag`.

### B.2 Why this violates the single-sample Andrews procedure (VERIFIED)
Andrews (1991) automatic bandwidth is a *sample-specific* data-dependent selector: for sample r the bandwidth must be L̂_r = L̂(data_r). With R independent Monte Carlo replications, the correct object is a vector (L̂_1,…,L̂_R), each computed from that replication's own residuals/score series. The code instead sets L̂_r ≡ L̂_0 for all r, so the bandwidth of replication r≠0 is a function of replication 0's residuals — data from a statistically independent sample. This is cross-sample contamination (a form of tuning leakage across replications) and contradicts the preregistered definition of `hac_andrews` as "Analytical (Andrews)" HAC (`PR:115`).

Additionally (REPORTED defect): the bandwidth is computed from raw residuals `resid0`, not from the HAC score series u_t = x_t·e_t. Andrews' AR(1) parametric approximation should target the series whose long-run variance is being estimated (the score for β₁); with persistent x_t the score's autocorrelation differs from e_t's. The unused `x` argument confirms this was not implemented.

### B.3 Binomial independence of coverage indicators (VERIFIED theorem-level)
Let I_r = 1{CI_r covers β_true}. Conditional on L̂_0, the I_r are independent (given the rest of each replication's data); unconditionally I_r depends on L̂_0 for every r. Hence
Cov(I_r, I_s) = Var_{L̂_0}( E[I_r | L̂_0] ) > 0 whenever coverage depends on the bandwidth (which it does — L enters the Bartlett weights 1−l/(L+1) in `SC:166-169`).
Therefore the coverage count X = Σ_{r=1}^R I_r is **not** Binomial(R, c) but an over-dispersed mixture:
Var(X) = R c(1−c) + R(R−1)·Cov(I_r,I_s) > R c(1−c).
The preregistration's acceptance band ±1.96√(nominal(1−nominal)/N) (`PR:66`) assumes binomial variance; under this coupling its nominal 95% coverage is invalid (both over- and under-acceptance are possible depending on the sign of the L-dependence). This is a genuine violation of the independence premise used in §A's binomial arithmetic — but §A's arithmetic is about a *hypothetical* unbiased benchmark and remains exact as such.

### B.4 Correct per-replication implementation (prospective, not applied)
```
for r in range(R):
    solve beta_r (pinv/rank check), resid_r = y[r]-X[r]@beta_r
    L[r] = _andrews_bandwidth(score_{r,j}, X[r], n, k)   # per-sample, on score
Lmax = max(L)
for each r: w_l = (1 - l/(L[r]+1)) * 1{l <= L[r]}, l=1..Lmax   # masked Bartlett weights
compute beta/se/t/p per r with its own L[r]
```
Singular X'X: current code uses `np.linalg.inv` and on `LinAlgError` fills NaN (`SC:150-154`) which propagates to β/se, and the Andrews wrapper silently falls back to `lag=1` (`SC:233-237`). A correct version should use rank-revealing `pinv` or explicitly flag that replication invalid, and must never feed NaN residuals to the bandwidth selector. Finite-sample behavior: at n=300, ρ̂→1 gives L_opt up to n−1, producing severe size distortion; the AR(1) approximation is misspecified for MA/long-memory DGPs; and data-dependent L under fixed-b asymptotics has a nonstandard (Kiefer–Vogelsang) limit distribution — see the separate KV module at `SC:250-299`. Per-replication L restores independence but adds one more source of per-replication SE variability.

### B.5 Bug fix or prospective change? (BLOCKED for acceptance)
The coding defect (reusing L̂_0) is unambiguous and, in isolation, is an implementation correction restoring the preregistered single-sample Andrews method. **However**, because it changes the inferential distribution of a confirmatory method on the frozen Stage 8 V2 baseline, applying it to AC-11 acceptance would be a **prospective method change requiring new preregistration and fresh independent seeds**; it cannot be used to rehabilitate frozen results (`PR:350`: no criteria change after results). Verdict: code defect VERIFIED; acceptance impact BLOCKED.

---

## C. hac_prewhiten — pooled AR(1) and spurious re-coloring

### C.1 Defect 1 — pooled φ across replications (VERIFIED)
`SC:1304-1319`: comment "per replication, but we use a pooled estimate for stability"; `r_all = resid_ols.ravel()` (line 1307) pools all R×n residuals; a single scalar φ is computed from `Σ r_{t+1}r_t / Σ r_t²` (line 1319), clipped to [−0.99, 0.99]. Exactly the same cross-replication coupling as §B.3: all R vcov estimates share one φ estimated partly from *other* replications' residuals; coverage indicators become unconditionally dependent and the binomial band premise fails. A correct implementation estimates φ_r from `resid_ols[r]` alone (Yule–Walker on the score series for the tested coefficient is preferable). Minor additional defect (REPORTED): the `ar_order` parameter is never used — only AR(1) differencing is implemented.

### C.2 Defect 2 — the 1/|1−φ| SE re-color (VERIFIED algebra)
`SC:1329-1340`: quasi-difference y and X: first row unchanged, `z_t ← z_t − φ z_{t−1}` for t≥1; then `newey_west_regression(y_pw, X_pw, ...)`.
`SC:1342-1347`: `lr_factor = 1/max(1e-12,(1−φ)²)`; `se_recolored = se_pw * sqrt(lr_factor)`.

**Correct variance after quasi-differencing.** Write D for the differencing operator: (Dy)_0=y_0, (Dy)_t=y_t−φ y_{t−1}. Under u_t = φu_{t−1}+ε_t, Var(ε)=σ², stationary start: Cov(Du) = diag(σ²/(1−φ)², σ², …, σ²). The GLS estimator is
β̂ = [X'D'Ω^{-1}DX]^{-1} X'D'Ω^{-1}Dy, Ω^{-1} ∝ diag((1−φ)²,1,…,1),
with Var(β̂) = σ² [X'D'Ω*^{-1}DX]^{-1}, Ω*^{-1}=diag((1−φ)²,1,…,1).
If the first observation is dropped, Ω*|_{t≥1} = σ²I and the OLS-on-differenced-data variance σ²[(X*'X*)^{-1}] is exactly correct. Keeping the first row unchanged (as the code does) makes OLS on differenced data slightly inefficient by O(1/n) but still consistent; the correct sandwich is σ²(X*'X*)^{-1} X*'Ω* X* (X*'X*)^{-1}.

Crucially, the scale factor (1−φ)² **is already embedded in X*'X*** — e.g. for an intercept column x_t=1, x*_t = 1−φ for t≥1, and (X*'X*)^{-1} acquires the 1/(1−φ)² factor automatically; for a trending regressor x*_t ≈ (1−φ)x_t and similarly. Since `newey_west_regression(y_pw, X_pw, ...)` computes vcov = (X_pw'X_pw)^{-1} S_pw (X_pw'X_pw)^{-1} (`SC:177-178`), the returned `out["se"]` already contains the correct scale. **Step 4 multiplies by the same factor a second time — double counting.**

**No general justification for re-coloring the slope.** The long-run variance σ²/(1−φ)² is the variance of the *level* error u_t; after the (1−φB) filter the error is ε_t with variance σ², and the coefficient β is invariant to the filter. Re-coloring is justified only if one had deliberately rescaled the *regressor* back to its original units and needed the corresponding variance inflation — the code does not do that.

### C.3 Scaling/dimensional implications (VERIFIED arithmetic)
`lr_factor = 1/(1−φ)²`, `SE multiplier = 1/|1−φ|`:
- φ = 0.5 → lr_factor = 4, **2× SE, 4× variance** (the exact case in the task).
- φ = −0.5 → lr_factor = 0.4444, SE ×0.667 (under-inflation; anti-conservative).
- φ = 0.9 → lr_factor = 100, SE ×10; φ = −0.9 → SE ×0.526.
The factor is asymmetric in sign (using (1−φ)², not (1+φ)² or |1−φ²|), so negative-φ DGPs get *smaller* SEs — a directional size error, not merely a conservative one. Values near φ→1 can inflate SE by orders of magnitude.

### C.4 Recommendation and status
Remove Step 4 entirely; estimate φ per replication; use HAC on the differenced data with a small lag (or plain OLS robust SE if residuals are whitened); handle the first observation by the exact GLS weight (1−φ)² or by dropping it; set df = n_eff − k. Marked **prospective**: a frozen-protocol change; it must go through new preregistration and cannot be back-applied (BLOCKED for acceptance). Defects themselves: **VERIFIED**.

---

## D. Dependent wild bootstrap — multiplier construction

### D.1 Code evidence
- `SCI:1071-1178` `dependent_wild_bootstrap_studentized_ci_samples_v2`: ρ̂ estimated **per replication** from `resid_c[r]` lag-1 autocorrelation (H-03 fix, `SCI:1102-1114`); σ_w = √(1−ρ²) per r (`SCI:1117`); AR(1) recursion `v[:,:,t] = ρ v[:,:,t−1] + σ_w·innov[:,:,t]`, v₀ = innov₀ (`SCI:1142-1147`); **RMS normalization per replication** `v /= sqrt(mean(v², axis=(0,2)))` (`SCI:1149-1152`).
- `SC:717-845` `dependent_wild_bootstrap_null_vectorized`: ρ̂ **pooled** across replications (`SC:774-787`, `r_all = resid_null.ravel()`); same AR(1) recursion (`SC:816-820`); **global RMS normalization** `v /= sqrt(mean(v**2))` over the whole (batch,R,n) array (`SC:822-823`).

### D.2 Proven statements (VERIFIED)
1. **AR(1) moments.** With unit-variance innovations (Rademacher: Var=1; Mammen: E[v²]=1) and stationary start v₀=innov₀, the recursion has Var(v_t)=1 for all t and Cov(v_t,v_{t+h})=ρ^h exactly — elementary AR(1) algebra. This is conditional on ρ, i.e. a *multiplier-process* covariance, not a data covariance.
2. **RMS normalization is exactly inert in the studentized CI path.** Let c_r = 1/√(mean_{b,t} v_{b,r,t}²) > 0. Since (a) `boot_resid_c` is linear in v (`SCI:1154-1155`), (b) `beta_boot − b_obs` is linear in v (`SCI:272-287`), and (c) s2_b in `_compute_studentized_t_stats` is a sum of squares of terms each linear in v (`SCI:767-778`), we have β_diff → c_r·β_diff and se_b → c_r·se_b, hence **t_boot = β_diff/se_b is invariant** to the normalization. The H-05 "fix" at `SCI:1149-1152` neither helps nor harms the studentized CI; it is algebraically a no-op there.
3. **Per-replication ρ in the v2 CI path** removes the cross-replication pooling present in the v1/null path (`SC:774-787`). VERIFIED.

### D.3 What is NOT proven / is defective
- **Not Shao-matched (INFERRED).** Standard Shao (2010) DWB requires a multiplier process with specified long-run covariance/kernel (or a smooth kernel-weighted construction) and moment/mixing conditions, applied to a suitably whitened series. The code uses ρ̂ = lag-1 autocorr of the *residuals themselves* and multiplies already serially dependent residuals: with e_t dependent, Cov(u*_t,u*_{t+h}) = E[e_t e_{t+h}]·ρ^h ≈ γ_e(h)² when ρ≈γ_e(1)/γ_e(0) — the residual autocorrelation is effectively **squared**, not matched to a DWB kernel. No proof is offered that this reproduces the long-run variance of the studentized slope under the 12 preregistered DGPs.
- **Null-test path is genuinely altered by normalization (VERIFIED defect).** In `SC:822-833` β_b is compared to b_obs *without studentization*, so scaling v by the random factor c changes β_b → c·β_b and hence the rejection indicator |β_b| ≥ |b_obs|. Moreover c is a single **global** divisor over all (batch,R,n) multipliers (`SC:823`), coupling every replication through one random scalar — the same binomial-independence violation as §B. The pooled ρ in `SC:776` adds a second coupling. Neither is repaired in the null path.
- **Mammen's E[v³]=1** is an iid wild-bootstrap third-moment property; for dependent multipliers the required cumulant structure differs — not established here.
- **Finite-sample validity at n=300, B=2000 under serial dependence + heteroskedasticity: UNKNOWN / BLOCKED** (would require forbidden Monte Carlo).

Verdict: multiplier AR(1) algebra and invariance of studentized t — VERIFIED; Shao consistency — NOT PROVEN (INFERRED at best); null-path normalization/pooling — VERIFIED defect.

---

## E. Block-wild — independent per-time multipliers destroy serial covariance

### E.1 Code evidence
- `SCI:1232-1236`: overlapping blocks of `resid_c` resampled with replacement (block_len=11 per `PR:63`, default `SCI:1203-1205`).
- `SCI:1238-1244`: `v = rng.choice([-1,1], size=(b_count,R,n))` — **one independent multiplier per time point**, then `boot_resid_c = boot_resid_c * v`.
- `SC:940-957`: identical construction in the null-test path (independent v of size (b_count,R,n) at line 952, applied at line 957).

### E.2 Proof (VERIFIED)
Let block starts s_b be drawn, so the resampled residual at time t is r*_t = e_{s_{b(t)}+offset(t)} (deterministic given s). Let v_t be independent across t with E[v_t]=0, E[v_t²]=1, independent of the resampling. Define u*_t = r*_t·v_t. For t≠s:

E[u*_t u*_s | starts] = r*_t r*_s · E[v_t v_s] = r*_t r*_s · E[v_t]E[v_s] = 0,

since v_t ⟂ v_s and both are centered. Taking expectations over starts, **E[u*_t u*_s] = 0 for all t≠s**, even when t,s lie in the same resampled block (where r*_t r*_s ≠ 0 in expectation). Hence the entire lag-h>0 covariance structure of the bootstrap residual is annihilated: the Bartlett long-run variance Σ_h (1−h/(L+1))Cov(u*_t,u*_{t+h}) collapses to Var(u*_t) alone. Block resampling then only changes the *marginal* heteroskedasticity pattern (which original residual lands where); it contributes nothing to serial dependence. The method degenerates to an iid wild bootstrap in its second-order structure and cannot deliver valid long-run-variance inference under serially dependent DGPs. ∎

### E.3 Correct block-level multiplier (prospective)
Draw **one multiplier per resampled block** (or per original block), v_b iid across blocks with E[v_b]=0, E[v_b²]=1, and set u*_{b,j} = e_{start_b+j}·v_b for every offset j in block b. Then for t,t+h in the same resampled block, E[u*_t u*_{t+h}] = E[e_t e_{t+h}]E[v_b²] = γ_e(h) (serial covariance preserved); for different blocks the cross term vanishes because E[v_b]=0. Equivalently, use a dependent multiplier at the block level. Apply the same fix to both `SCI:1238-1244` and `SC:951-957`.

Verdict: defect VERIFIED by proof; fix is a prospective method change (BLOCKED for frozen acceptance).

---

## F. Ordinary wild bootstrap + studentization

### F.1 Weights and probabilities (VERIFIED — exact moments)
`SCI:1027-1030, 1037-1041` and `SC:802-805, 810-814`:
- Rademacher: `choice([-1,1])` ⇒ P(±1)=1/2 each; E[v]=0, E[v²]=1, E[v³]=0.
- Mammen: v₁=(1−√5)/2 ≈ −0.618034, v₂=(1+√5)/2 ≈ 1.618034, p₁=(√5+1)/(2√5) ≈ 0.723607, p₂≈0.276393. Exact moment check (`_quant_calc.py`): **E[v]=0, E[v²]=1, E[v³]=1** to 12 decimals. This is the correct Mammen two-point distribution — weights and probabilities are **correct**.

### F.2 Construction (VERIFIED)
`SCI:1017-1018` centers OLS residuals per replication; `SCI:1043-1044` multiplies by v and re-centers; `SCI:1046` computes β_b = b_obs + Σx_c·u*/Σx_c² (centered at observed estimate, correct for bootstrap-t); `SCI:747-782` computes s2_b = Σ(u* − (β_b−b_obs)x_c)²/(n−k) and se_b = √(s2_b/Σx_c²), giving **t_b = (β_b−b_obs)/se_b** — the correct studentized pivot. The CI (`SCI:785-815`) uses these quantiles. Under homoskedasticity this is a proper studentized wild bootstrap; applicability requires finite variance, correct model/centering, and the usual iid-error (or hetero-only) regime for which wild bootstrap was designed (`PR:119-120`).

### F.3 Studentization limitation — carefully bounded (PARTIAL)
Both `se_obs` (`SCI:120-124`) and `se_b` (`SCI:775-778`) are **classical homoskedastic OLS** standard errors (Σe²/(n−k) divided by Σx_c²), not HC robust. Under heteroskedasticity the classical se is not consistent for the asymptotic variance of β̂, so the studentized pivot's limiting scale can be wrong and second-order coverage need not hold for the hetero-only DGPs. That is a genuine limitation of *this implementation*. It is **not** a claim that classical studentization invalidates the wild bootstrap as a method: wild bootstrap with HC (e.g. HC3) studentization remains the standard heteroskedasticity-robust construction. Under homoskedastic DGPs the present construction is valid. Verdict: weights/mechanism VERIFIED; studentization choice PARTIAL (hetero-DGP validity unproven); realized coverage UNKNOWN (forbidden to test).

---

## G. Cross-cutting conclusions and disposition

1. **Proven code defects (all VERIFIED):** B (shared bandwidth), C (pooled φ + spurious re-color), E (per-time multipliers destroy serial covariance), D-null path (global normalization + pooled ρ). Each violates replication independence and therefore invalidates the binomial-variance premise of `PR:66` for the affected methods, *to the extent those methods enter the coverage count* — whether any given method×DGP is actually used is UNKNOWN without the frozen result artifacts.
2. **Quantitative F-07 result:** at B=2000, ΔC ≈ −0.0009 to −0.001; the 99% acceptance probability drops from 0.9503 (unbiased) to **0.8206** because the mean shift is ≈0.9945 binomial σ (≈half the 1.96σ band). This is exact arithmetic under the stated idealized Bernoulli model.
3. **Correctly implemented components (VERIFIED):** Mammen/Rademacher weights and probabilities; bootstrap-t pivot centering; per-replication ρ in DWB-v2 CI; algebraic invariance of the DWB RMS normalization in the studentized path.
4. **No acceptance claim is made.** All realized coverage/size statements for the frozen baseline are UNKNOWN or BLOCKED because confirmation would require forbidden computations with protected seeds. Remedies in B/C/E are prospective and require new preregistration; they must not be back-applied to Stage 8 V2.
5. **Self-review:** every numerical claim in this report was recomputed by an independent deterministic script (`_quant_calc.py`); the ΔC formula was cross-checked against the small-B (B=2) limiting case and against the p_eff tail-level difference; the binomial acceptance was checked against a normal-approximation estimate at 99% (≈0.819 vs 0.821 exact). No protected seed, RNG, source file, or governance artifact was touched.

**Status: analysis COMPLETE (analytic scope only); empirical validation BLOCKED by mandate.**
