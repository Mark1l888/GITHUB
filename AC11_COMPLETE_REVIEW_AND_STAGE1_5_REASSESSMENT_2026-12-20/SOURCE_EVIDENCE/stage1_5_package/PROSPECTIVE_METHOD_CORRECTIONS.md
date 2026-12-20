# Prospective Method Corrections — NOT APPROVED / NOT ELIGIBLE

Every item below is a **reference design only**. None was applied to the frozen
source mirror, none is used in any test as an acceptance criterion, and none may
back-apply to Stage 8 V2 results. Realizing any of them requires a new
preregistration, fresh independent seeds, and owner + critic + governance
authorization.

## 1. `hac_andrews` — per-replication bandwidth

**Defect (VERIFIED):** `stats_ac.py:202-219` `_andrews_bandwidth()` implements
`alpha_hat = 4*rho_hat**2 / (1.0 - rho_hat**2)**2` and then
`L_opt = 1.1447 * (n * alpha_hat**2) ** (1.0/3.0)`. The documented Andrews
Bartlett bandwidth is `L = 1.1447 * (T * alpha(1)) ** (1.0/3.0)` (SAS ETS
Autoreg documentation, p. 72). The frozen mirror therefore applies an **extra
square to `alpha_hat`**, so it is NOT a valid Andrews procedure. `hac_andrews`
is a defective, non-validated implementation; it must not be described as a
valid Andrews bandwidth selector.

Additional defects (VERIFIED): lag is selected from **replication 0** residuals
and reused across the entire batch; the selection is based on **raw residuals**
rather than the regression score process; and the `x` argument of
`_andrews_bandwidth(resid, x, n, k)` is unused.

**Consequence:** bandwidth of replication r is a function of another
replication's data; coverage indicators are unconditionally dependent,
`Var(X) > R c(1−c)`, and the frozen binomial band premise fails.

**Size-validity limitation:** any `size_valid` result obtained with this
defective `hac_andrews` establishes nothing about the validity of a correctly
implemented Andrews method. The frozen `size_valid` label is historical evidence
for the defective implementation only; it cannot be transferred to a corrected
Andrews procedure without a fresh prospective analysis and owner authorization.

**Reference design:**
```
for r in 1..R:
    solve β_r (rank check / pinv), resid_r = y_r − X_r β_r
    score_r,t = x_c,r,t · resid_r,t
    L_r = Andrews_AR1_bandwidth(score_r)
L_max = max(L_r)
for r: Bartlett weights w_l = (1 − l/(L_r+1))·1{l ≤ L_r}, l=1..L_max
       compute β_r, se_r, t_r with its own L_r
```

**Status:** code defect unambiguous; acceptance use BLOCKED. Singular `X'X`
must be handled by rank-revealing pinv or explicit invalidation, never NaN
residuals into the selector. At n=300, ρ̂→1 can push L to n−1; data-dependent L
under fixed-b has a nonstandard limit (see the KV module at `stats_ac.py:250-299`).

## 2. `hac_prewhiten` — two independent defects

**Defect 1 (VERIFIED):** `stats_ac.py:1307` `r_all = resid_ols.ravel()` pools all
R×n residuals into one φ. `ar_order` is never used. Same cross-replication
coupling as §1; fix by estimating φ_r from replication r alone (preferably on
the score series for the tested coefficient).

**Defect 2 (VERIFIED algebra):** after quasi-differencing
`z_t = z_t − φ z_{t−1}` (first observation unchanged), the code applies
`lr_factor = 1/(1−φ)²` and `se *= sqrt(lr_factor)` a second time. The AR scale is
**already embedded** in `(X*'X*)^{-1}`: for an intercept column, `x*_t = 1−φ`
for t≥1, so the sandwich variance `σ²(X*'X*)^{-1}` already contains
`1/(1−φ)²`. Step 4 double-counts it.

Correct variance after differencing (stationary start, `Var(ε)=σ²`):
`Cov(Du) = diag(σ²/(1−φ)², σ², …, σ²)`; GLS uses
`Ω*^{-1}=diag((1−φ)²,1,…,1)`, giving
`Var(β̂)=σ² (X*'Ω*^{-1}X*)^{-1}` (dropping the first observation gives exactly
`σ²(X*'X*)^{-1}`). Keeping the first row is O(1/n) inefficient but consistent.
There is **no general justification** for recolouring the slope: β is invariant
to the filter and the post-filter error variance is σ².

**Scaling:** φ=0.5 ⇒ 2× SE / 4× variance; φ=−0.5 ⇒ 0.667× SE (anti-conservative);
φ=0.9 ⇒ 10× SE. Sign-asymmetric. The returned `vcov` is unrecolored while `se`
is recolored — an internal inconsistency.

**Status:** prospective; do not remove one line and call it a bug fix.

## 3. DWB — multiplier kernel and null path

**VERIFIED:** AR(1) multipliers from unit-variance innovations have
`Var(v_t)=1`, `Cov(v_t,v_{t+h})=ρ^h` exactly; RMS normalization is algebraically
inert in the studentized t path (β_diff and se_b both scale by the same `c_r`).

**INFERRED / NOT PROVEN:** residual autocorrelation is squared
(`Cov(u*_t,u*_{t+h}) ≈ γ_e(h)²` when ρ≈γ_e(1)/γ_e(0)) rather than matched to a
Shao DWB kernel. No proof of long-run-variance consistency under the 12 DGPs.

**VERIFIED defect in null path:** `stats_ac.py:774-787` pools ρ across
replications; `:822-823` applies one global RMS divisor, coupling all
replications through one random scalar and altering unstudentized β_b.

**Status:** no "standard Shao DWB" label without mathematical correspondence.
Realized validity UNKNOWN (forbidden to test).

## 4. Block-wild — covariance proof and block-level fix

**VERIFIED proof:** with independent per-time multipliers `v_t`, for `t≠s`,
`E[u*_t u*_s | starts] = r*_t r*_s E[v_t]E[v_s] = 0`. Averaging over starts
gives 0 for all `t≠s`, even inside the same resampled block. The Bartlett
long-run variance collapses to `Var(u*_t)` — the method degenerates to iid wild
bootstrap in its second-order structure.

**Correct construction (prospective):** one multiplier `v_b` per resampled
block, iid across blocks, `E[v_b]=0`, `E[v_b²]=1`, applied to every offset in
block b. Then for offsets in the same block
`E[u*_t u*_{t+h}] = γ_e(h)` is preserved; cross-block terms vanish because
`E[v_b]=0`. Apply to both `stats_ac_ci.py:1238-1244` and `stats_ac.py:951-957`.

## 5. Ordinary wild bootstrap — bounded conclusion

Mammen weights `(1∓√5)/2` with probabilities `(√5±1)/(2√5)` have exact moments
`E[v]=0, E[v²]=1, E[v³]=1` (VERIFIED); Rademacher `P(±1)=1/2` is correct.
Residual centering, bootstrap-t centering at `β_obs`, and the studentized pivot
are correctly implemented for the homoskedastic/iid regime.

Both `se_obs` and `se_b` are **classical homoskedastic** OLS standard errors, not
HC robust. Under hetero-only DGPs this is a genuine implementation limitation
(PARTIAL), **not** a blanket statement that wild bootstrap is invalid. HC3
studentization would be the standard robust construction in a new protocol.

## 6. N11 design (owner decision, not a method patch)

`dgp_AC_N11_dependent_hypotheses` pools two dependent hypotheses sharing x into
600 observations. Options: separate multiple-hypothesis design; separate n=600
design; report-only; exclusion from CI-coverage family. Not chosen here.

## 7. Eligibility restoration (owner decision)

No automated re-inclusion of any method is permitted. The AC-N1 `hac_fixed_lag`
entry and the other 152 mismatched rows must be dispositioned by the owner. A
deterministic test prevents re-admitting a primary-failing method into an
acceptance-bearing set without an explicit authorizing record.

## 8. Unified status for this section

| Item | Code defect | Acceptance use |
|---|---|---|
| Andrews bandwidth | VERIFIED | BLOCKED — prospective |
| Prewhiten pooled φ | VERIFIED | BLOCKED — prospective |
| Prewhiten recolouring | VERIFIED algebra | BLOCKED — prospective |
| DWB null path | VERIFIED | BLOCKED — prospective |
| DWB Shao consistency | NOT PROVEN | BLOCKED |
| Block-wild covariance | VERIFIED by proof | BLOCKED — prospective |
| Wild studentization | PARTIAL | UNPROVEN for hetero DGPs |
