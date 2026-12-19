# C06-B / C01 / C08 / AC-N12 — static evidence audit (no new Monte Carlo)

**Status: EVIDENCE ONLY. No alternative promoted. No new experiment run.**

This document closes the part of the original mandate (§14) that the first
package had registered only at headline level (finding F-20). All work here is
read-only source inspection plus deterministic algebra on tiny hand-built
arrays. No RNG, no seeds, no DGP, no coverage computation.

## 1. C06-B — frozen vs corrected implementation

Evidence copies: `docs/c06_evidence/c06_feasible_variants_frozen_original.py`
and `c06_feasible_variants_dev_corrected.py`, extracted read-only from
`AC11_C06_SANDWICH_CORRECTION_PACKAGE.zip` (already in the repository).

### 1.1 Score and bread/meat (VERIFIED defect in the frozen version)

Frozen `_t_irls_and_scores` returns the full per-observation score
`s_t = (df+1)·u·x*/D` **and** `bread = X′WX` from final IRLS. But frozen
`_white_sandwich()` receives only the **scalar slope score** `s_t,slope` and
then computes

  `meat = X′ diag(s_slope²) X`.

Since `s_t,slope` already contains `x*_slope`, the regressor is multiplied a
second time — effectively `x*⁴` where the sandwich requires `x*²`. The bread
is the IRLS weight matrix `X′WX`, not the estimating-equation Jacobian. Both
are mathematically wrong for the t-IRLS M-estimator.

Corrected version:

  `s_t = (df+1)·u·x*/D` (full k-vector, `x*` already inside),
  `M = Σ_t s_t s_t′ = S′S` (no second X multiplication),
  `A = −Σ_t ∂s_t/∂β′ = Σ_t (df+1)(df·σ² − u²)/D² · x*_t x*_t′`,
  `V = A⁻¹ M A⁻¹′`, `SE = √V[1,1]`.

HAC version additionally uses boundary-safe lag pairs
`M_l = Σ_t s_t s_{t−l}′` with Bartlett weight `1 − l/(L+1)`. The IRLS bread is
retained only as a reference output. This is the correct sandwich structure.

### 1.2 Dimensional / numerical consequence (VERIFIED by deterministic test)

On identical hand-built data (R=2, n=30, x=sin(0.4t), y=0.5cos(0.3t), σ=1,
df=5), frozen slope SE ≈ **0.03827**, corrected slope SE ≈ **0.98618** — a
factor of ≈25.8 difference. Rescaling x and y together by 3 (fixed β) changes
the frozen SE to 0.11008 and the corrected SE to 0.89495; the behaviours are
not equivalent. This is not evidence that the corrected number is "right" for any
DGP; it establishes that the frozen covariance-dependent outputs cannot be
reused after the correction.

### 1.3 Intercept treatment and first observation (VERIFIED residual defect)

`quasi_difference()` drops the first observation (`y[:,1:]`, `X[:,1:,1]`) and
sets `X_star[:,:,0] = 1.0`. A full quasi-difference of an intercept column
should give `1 − ρ`, not 1. Both frozen and corrected versions keep 1.0, so
the intercept is treated as unfiltered. This is a residual implementation
issue in the *corrected* development version too, not a fix achieved by it.

### 1.4 Failed-fit handling and denominators (VERIFIED)

`valid = ~isnan(beta) & ~isnan(se) & se > 0`; `convergence_rate = mean(valid)`
uses all R replications in the denominator, and `n_valid = valid.sum()` is
reported alongside `n_total = N_REP`. This part is transparent.

However `compute_core_metrics()` computes `coverage = mean(covered)` over
**valid only** (`bv`, `sv`), and `type_i = mean(reject)` over valid only. That
conflicts with frozen prereg §8 (coverage = covered/total, invalid counted as
non-covered in the full denominator, never excluded). Therefore even the
corrected development implementation uses a **different coverage estimand**
from the frozen AC-11 protocol. Yet another reason historical C06 coverage
numbers cannot be transferred.

### 1.5 Cross-sample feature-ranking leakage (VERIFIED residual defect)

In both versions `scale_flexible_bic()` ranks features by
`corrs.mean(axis=0)` — an average of marginal correlations **across all R
replications** — then applies one global `order` to every replication. The
feature selection for replication r therefore depends on other replications'
data. This is cross-replication leakage of the same family as the HAC pooled
bandwidth/φ defects (F-10/F-11), and it is **not repaired** in the corrected
development implementation. The same caution applies to `scale_lasso_bic`
lambda selection if it uses batch-level information (not re-audited here).

### 1.6 Absence of Monte Carlo evidence for the corrected version (VERIFIED)

The development package's own `AC11_C06_HISTORICAL_EVIDENCE_IMPACT.md`
classifies Phase 15 C06-ORACLE, Phase 16 C06-SIMPLE, Phase 17/18 C06 variants
(including C06-B coverage 0.9074/0.9506/0.9878), Phase 19 independent
reproduction and Phase 20 mathematical verification as
**"Covariance-dependent invalidated"** — because all used the defective meat
or bread. Point estimates from t-IRLS are reusable; every SE/t-stat/Type-I/
coverage number is not. No new Monte Carlo coverage result for the corrected
implementation is present in the package. Running one is forbidden here.

**Conclusion:** C06-B is `NOT VALIDATED / NOT FEASIBLE / NOT DEPLOYABLE`, and
previous Phase 15–20 coverage results must not be carried over.

## 2. C01 / C08 (UNVERIFIED — primary evidence absent)

A recursive inventory of the repository found **no primary code or result
files named for C01 or C08**. Their only appearances are narrative mentions
(`07_AUDIT_HISTORY/AC11_AUDIT_FINAL_REPORT.md`,
`INDEPENDENT_REVIEWS/R6_REVIEW_B_AC11_STATISTICAL_GITHUB_ONLY.md`, critic
handoff documents). Per the mandate, narrative summaries are not proof of
results. Status remains `UNVERIFIED / NOT ELIGIBLE FOR PROMOTION`. No new
result was created.

## 3. AC-N12 / AC-P10 (blocked by frozen Reading B)

Frozen preregistration §4: **Reading B adopted** — AC-N12 and AC-P10 are
documented blockers; ALL methods SIZE_INVALID or METHOD_INAPPLICABLE; **no CI
coverage computed** for these DGPs. §5.2: subsampling family requirement cannot
be met at n=300; §5.3: no CI method achieves valid coverage on AC-N12.
Sieve bootstrap was not implemented because it fails AC-N12.

The historical fact that `subsampling_regression` was size-valid on some DGP
does **not** prove correctness of the frozen studentized subsampling CI. No
new N12 series was started and no algorithm was added to the frozen protocol.

## 4. Deterministic tests added

`tests/test_remediation.py` group I:
* I01 — frozen vs corrected sandwich non-equivalence on identical tiny arrays.
* I02 — static check: frozen meat has the extra X multiplication and IRLS
  bread; corrected meat is `S′S` with Jacobian bread.
* I03 — static check: intercept set to 1.0 after quasi-differencing;
  `corrs.mean(axis=0)` cross-replication ranking remains in both versions.
* I04 — static check: `compute_core_metrics` uses valid-only coverage
  denominator; no new Monte Carlo evidence for corrected C06-B.

None of these tests imports a confirmatory runner or consumes a seed. The two
C06 modules are imported only to call pure sandwich helpers on hand-built
arrays; their `main()` is guarded by `if __name__ == "__main__"`.
