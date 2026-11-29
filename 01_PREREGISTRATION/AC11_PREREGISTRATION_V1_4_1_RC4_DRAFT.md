# HYBRID 3.0 — PHASE AC PREREGISTRATION v1.4.1-RC4-DRAFT (CI COVERAGE CONFIRMATORY VALIDATION)

**Project:** HYBRID 3.0 — Phase AC Statistical Remediation & Positive Edge Detection Validation  
**Workspace:** `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc4\` (canonical RC4 code)  
**Date:** 2026-11-30  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED; stop files = STOP  
**Version:** v1.4.1-RC4-DRAFT  
**Status:** **DRAFT — NOT FROZEN. Not an approved preregistration. Not authoritative for confirmatory execution.**  
**Canonical code:** RC4 (`AC11_AUTONOMOUS_RELEASE_v1.4.1-rc4\code\`); source manifest `_manifest_hash = ba9b164195c4a5a8bd7dde55898cfd7bc1900e69c3a6711258eb8978d51d5cb8`; `code\SHA256_MANIFEST.json` and `code\AC11_SOURCE_MANIFEST_SHA256.json` identical, **11 pinned module entries** covered (see §14); `_manifest_hash` is the manifest self-hash over module entries (computed over module hash values, excluding itself), NOT an executable module. Release-lock anchor: workspace-root `AC11_RELEASE_LOCK.json` (see §14), binding preregistration SHA-256, source manifest hash, code version, protocol version, task manifest hash and seed allocation identity — acyclic, not included in the hashable source-module set. This RC4 DRAFT supersedes the RC3 DRAFT; all RC3 hashes are historical (see §17 changelog).  
**Base preregistration:** `AC_PREREGISTRATION_FINAL.md` v1.1.0-FIXED (unchanged, not replaced).  
**Supersedes (proposed):** `AC11_PREREGISTRATION_V1_4_0_AC11.md` (v1.4.0-AC11, FROZEN) — amendments below.  
**Owner decisions:** Recorded in `AC11_OWNER_DECISIONS_LOG.md` (D1–D9) and `AC11_OWNER_DECISION_MEMO.md` (D1'–D9').

---

## 0. Purpose and relationship to prior versions

This preregistration v1.4.1-RC4-DRAFT **supplements** the base preregistration v1.1.0-FIXED (which remains unchanged and not replaced) and **proposes amendments** to v1.4.0-AC11 and to the RC3 DRAFT required to make the preregistration exactly match the RC4 code and the RC4 remediation:

1. **comp_seed includes beta1_true** (RC4 code `run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`): positive-control effect-size variants (0.10/0.20/0.40) get distinct bootstrap streams; v1.4.0-AC11's comp_seed formula omitted beta1_true — this DRAFT corrects it.
2. **Confirmatory seeds match RC4 CONFIG:** Series A = 555774268 (NEW, fresh), Series B = 2026112704 (RESERVED, UNUSED); consumed 2026112703 remains prohibited. No new seed allocation is created by RC4; diagnostic-only mode is fail-closed without an owner-approved seed allocation (see §7).
3. **AC-N2 stationary AR(1) initialization fix (RC4):** `dgp_AC_N2_ar1_errors` now uses `init = rng.standard_normal(R) * sigma`, consistent with the stationary AR(1) innovation SD `sigma*sqrt(1-rho²)`. The previous over-dispersing multiplier `1/sqrt(1-rho²)` on the initial draw is removed. `_ar1_vectorized` takes pre-drawn `init_draws`/`innov` and has no internal RNG/seed parameter. This implementation is byte-identical across all active copies of the DGP (see §14.2).
4. **AC-P6 → AC-N8 eligibility matrix (RC4):** the positive control AC-P6 now delegates to the heavy-tail null AC-N8 (`dgp_AC_P6_heavy_tails` → `dgp_AC_N8_heavy_tails`, NOT N6). The eligible-method set for AC-P6 at β₁ = 0.10/0.20/0.40 is **exactly equal** to AC-N8's size-valid set (wild/dependent-wild/block-wild bootstrap Rademacher+Mammen + HAC fixed-lag/Andrews), and **`subsampling_studentized` is absent** from all three AC-P6 entries. Serial and parallel matrices are identical. AC-P9 (regime-switching, descriptive only) and AC-N12 / AC-P10 (all methods SIZE_INVALID) remain excluded from coverage eligibility.
5. **RC4 source identity:** code manifest `_manifest_hash = ba9b1641…` (11 pinned module entries + `_manifest_hash` self-hash), replacing the RC3 identity (historical: `e86c052e…` in the RC3 DRAFT, then `ee77ae1e…`). Runtime provenance is bound to the actually-imported files (staging `code/` for runner modules and DGP; `research_platform/experiment_engine/` for the authoritative Experiment Gate and Hypothesis Registry, which are byte-identical to the local `code/gate` and `code` copies). THE SAME absolute path is used for load, provenance and manifest verification — no split load (see §14.2).
6. **Factual task count / task manifest hash (RC4):** the confirmatory compute list is recomputed from the real `DGP_SIZE_VALID_CI` matrix after removing P6 subsampling: **275 tasks** (not the RC3 value 278); `task_manifest_hash = 959504f0ab7ef8e92c7272f752d7507a44df21076e620b43f1bd1634e9f6e340` (see §14.1).
7. **Timestamp:** no external trusted timestamp obtained for this DRAFT (see §15) — status NOT OBTAINED, an unresolved precondition to freeze, not a claim of external fixation.

It is **NOT FROZEN**: no element may be treated as authoritative for confirmatory execution until this document is independently reviewed, approved, frozen, and its SHA-256 recorded. v1.4.0-AC11 remains FROZEN and unchanged; this document does **not** edit v1.4.0-AC11 and does **not** reuse its SHA-256 (`F79AFAF6…`). The SHA-256 of this DRAFT is computed only after this text is finalized (§13).

All changes vs v1.4.0-AC11 are enumerated in §17 (historical changelog) with reason and normative status. Every change is prospective, versioned and transparent.

---

## 1. Governing constraints (all honored, read-only)

- Read-only on AA/AB/AC/remediation/audit staging; no source changes to historical code.
- No production changes; no deployment; no STOP-file changes; `Research Status = PAUSED` remains until owner + critic + governance lift it.
- No market data; synthetic-only RNG (NumPy `default_rng`, seeded per computation via the comp_seed integer; there is **no SeedSequence hierarchy** in the code — `comp_seed` is a closed-form integer fed straight to `default_rng`).
- No backtests, outcome tests, forward-return regressions.
- No Protected Holdout access; Phase G not accessed.
- No real/demo/paper orders; no API keys.
- Python built-in `hash()` prohibited for seed creation.
- Validation results NOT used to tune code or criteria (frozen validation).
- No confirmatory research without `can_run_confirmatory = ALLOW` + independent critic signoff APPROVED.
- Stop conditions: seed collision; source hash mismatch vs recorded manifest; stop file changed; PAUSED lifted; method returns NaN for >50% of replications on a DGP; crash without checkpoint.
- No post-hoc method selection; no parameter optimization after seeing results.

---

## 2. Elements fixed in advance (MUST NOT change after seeing results)

| # | Element | Fixed value |
|---|---------|-------------|
| 1 | Full DGP list | 12 negative controls AC-N1…N12 (β₁=0) + 10 positive controls AC-P1…P10 × 3 effect sizes {0.10 weak, 0.20 medium, 0.40 strong} = 42 DGP×effect cells |
| 2 | Exact DGP configurations | y = β₀ + β₁·x + ε; tested coefficient index = 1 (slope); β₀=0; k=2 regressors; n=300 observations per replication. DGP structures per `dgp_ac.py` canonical registry. |
| 3 | Replications & alpha | n_rep = 10,000; α = 0.05 two-sided |
| 4 | Estimands | Negative: Type I error = P(reject H₀ \| β₁=0). Positive: Power = P(reject H₀ \| β₁=effect). CI coverage = P(CI contains true β₁) against actual true β₁ of the DGP |
| 5 | Null & positive controls | Null: β₁=0 exactly (12 DGPs). Positive: β₁∈{0.10, 0.20, 0.40} (10 DGPs × 3). β₁=0.10 exploratory (report only) |
| 6 | CI methods (12) | **HAC (3):** hac_fixed_lag, hac_andrews, hac_prewhiten. **Bootstrap/wild/bootstrap/subsampling (9):** block_bootstrap_studentized, stationary_bootstrap_studentized, wild_bootstrap_studentized_rademacher, wild_bootstrap_studentized_mammen, dependent_wild_bootstrap_studentized_rademacher, dependent_wild_bootstrap_studentized_mammen, block_wild_bootstrap_studentized_rademacher, block_wild_bootstrap_studentized_mammen, subsampling_studentized. Sieve bootstrap NOT implemented (investigation only; FAILS AC-N12). |
| 7 | Bootstrap replicates | n_bootstrap = 2,000 (per v1.1.0-FIXED §2 element 6) |
| 8 | Subsampling block length | **b = floor(300^(1/3)) = 6** for n=300, confirmed by the normative formula floor(n^(1/3)). Default only; subsampling results reported honestly per DGP×level. |
| 9 | Block/bootstrap block length | **block_len = 11** (per v1.1.0-FIXED §3) for block_bootstrap, block_wild_bootstrap, stationary_bootstrap |
| 10 | Stationary bootstrap probability | **p = 1/11** (= 1/block_len) |
| 11 | CI levels | 90%, 95%, 99% |
| 12 | MC CI acceptance (fixed n_rep) | Empirical coverage ∈ [nominal − 1.96·√(nominal(1−nominal)/n_rep), nominal + 1.96·√(nominal(1−nominal)/n_rep)], evaluated at fixed n_rep = 10,000 |
| 13 | MC CI bands at n_rep=10,000 | 90%=[0.8941, 0.9059]; 95%=[0.9457, 0.9543]; 99%=[0.9880, 0.9920] |
| 14 | Seeds (AC-11) | dev=2026112701 (consumed, dev/cal only), cal=2026112702 (consumed, dev/cal only), **confirm_A=555774268 (NEW, fresh)**, **confirm_B=2026112704 (RESERVED, UNUSED)**. Seed `2026112703` (prior Series A) is CONSUMED; re-use prohibited. |
| 15 | Seed-collision rule | Any seed collision with existing seeds (2026112501/02/03, AB/Phase seeds, dev/cal/confirmatory seeds) halts execution. Confirmatory seeds are not reused (see §11). |
| 16 | Size-validity gate | Method×DGP eligible for CI coverage only if size-valid (Type I error ∈ [0.0457, 0.0543]) per Validation A/B per-DGP results |
| 17 | Method applicability | Per §3 method × DGP mapping and §5 classifications (SIZE_VALID / SIZE_INVALID / METHOD_INAPPLICABLE / INCONCLUSIVE) |
| 18 | AC-P9 | Regime-switching, descriptive only; coverage acceptance NOT gated on AC-P9 |
| 19 | Two validation series | Confirmatory A AND Confirmatory B both compute CI coverage — neither substitutes for the other |
| 20 | Per-computation RNG seed | **comp_seed(series_seed, dgp_id, method_name, beta1_true) = (series_seed × 1000003 + dtag × 1000 + mtag + btag) mod (2³¹ − 1)**, where dtag = DGP_TAGS[dgp_id] (AC-N1→1 … AC-N12→12, AC-P1→13 … AC-P10→22), mtag = METHOD_TAGS[method_name] (1–9 for the 9 ci_methods, 20–22 for the 3 HAC methods), btag = int(round(beta1_true × 1000)) (0.0→0, 0.10→100, 0.20→200, 0.40→400). Independent per (series, DGP, method, beta1_true); beta1_true is included so positive-control effect-size variants get distinct bootstrap streams. RNG: **comp_seed is a plain deterministic integer passed directly to `np.random.default_rng(int(seed))`** (`dgp_ac._make_rng` and runner `_make_rng` require a mandatory seed; unseeded RNG removed); **there is NO SeedSequence hierarchy in the code — comp_seed is not derived through `SeedSequence.spawn`/`generate_state`; it is computed by the closed-form formula above and fed straight into `default_rng`**; Python built-in `hash()` prohibited for seed creation. |
| 21 | Resume support | Checkpoint after each computation; completed (DGP, method) cells skipped on restart; fail-closed provenance validation (seed, source hash, preregistration hash, task manifest hash, config) |

---

## 3. CI construction procedures (FIXED)

### 3.1 Studentized bootstrap-t CI (primary for all bootstrap/wild-bootstrap/subsampling)

For each bootstrap replicate b:
1. Draw bootstrap sample (residuals/blocks/subsample) under the method's resampling scheme
2. Compute bootstrap slope β̂_b* and bootstrap standard error se_b*
3. Compute bootstrap t-statistic: t_b* = (β̂_b* − β̂_obs) / se_b*
4. The (1−α) CI is: [β̂_obs − q_{1−α/2}(t*)·se_obs, β̂_obs − q_{α/2}(t*)·se_obs]
   where q_{1−α/2}(t*) is the empirical (1−α/2) quantile of the bootstrap t-statistics

### 3.2 Sieve Bootstrap with AR Pre-whitening (investigation only, NOT implemented)

Described in v1.3.0-AC11 §3.2; not implemented because it FAILS AC-N12 at n_rep=10,000. Not part of the 12-method confirmatory set.

### 3.3 Basic bootstrap CI (secondary)

CI: [2·β̂_obs − q_{1−α/2}(β̂*), 2·β̂_obs − q_{α/2}(β̂*)]

### 3.4 Test-inversion CI (secondary, where applicable)

CI = {β₀ : the bootstrap hypothesis test of H₀: β₁ = β₀ does not reject at level α}

### 3.5 HAC analytical CI (verification only)

CI: β̂ ± crit·se_HAC, where crit is the t-distribution critical value with df=n−k.

### 3.6 Per-computation RNG seed

All stochastic methods use comp_seed per §2 element 20. No unseeded RNG (`_make_rng` requires a mandatory seed; `_ar1_vectorized` unseeded RNG removed). comp_seed is independent per (series, DGP, method, beta1_true) because btag separates effect-size variants and dtag/mtag separate DGP/method streams.

### 3.7 Method × CI procedure mapping

| Method | CI procedure | Levels | Applicable DGP structures |
|--------|-------------|--------|--------------------------|
| hac_fixed_lag | Analytical | 90/95/99 | IID, hetero-only |
| hac_andrews | Analytical (Andrews) | 90/95/99 | IID |
| hac_prewhiten | Analytical (pre-whiten) | 90/95/99 | Serial dependence |
| block_bootstrap_studentized | Studentized bootstrap-t | 90/95/99 | IID, hetero-only |
| stationary_bootstrap_studentized | Studentized bootstrap-t | 90/95/99 | IID, hetero-only |
| wild_bootstrap_studentized_rademacher | Studentized bootstrap-t | 90/95/99 | IID, hetero-only, heavy tails |
| wild_bootstrap_studentized_mammen | Studentized bootstrap-t | 90/95/99 | IID, hetero-only, heavy tails |
| dependent_wild_bootstrap_studentized_rademacher | Studentized bootstrap-t | 90/95/99 | All 12 structures |
| dependent_wild_bootstrap_studentized_mammen | Studentized bootstrap-t | 90/95/99 | All 12 structures |
| block_wild_bootstrap_studentized_rademacher | Studentized bootstrap-t | 90/95/99 | Serial + heteroskedasticity |
| block_wild_bootstrap_studentized_mammen | Studentized bootstrap-t | 90/95/99 | Serial + heteroskedasticity |
| subsampling_studentized | Studentized subsampling (b=6) | 90/95/99 | Simple structures only; NOT AC-N6, AC-N8, AC-N12 at n=300 |

---

## 4. Reading A / Reading B — AC-N12 and AC-P10 status (Decision D3)

**Reading B is adopted.** AC-N12 and AC-P10 are documented statistical limitations (blockers): ALL METHODS SIZE_INVALID or METHOD_INAPPLICABLE. No CI coverage is computed for AC-N12/AC-P10. AC-11 can complete with the blocker documented with evidence, not forced to PASS.

### 4.1 Reading A (rejected for v1.4.1-RC4-DRAFT)

AC-N12 treated as a required size-valid DGP for which CI coverage must be computed and must pass. Evidence shows no CI method achieves valid coverage on AC-N12 at n=300. Reading A would make AC-11 infeasible at n=300 (requires an owner-approved redesign — outside this preregistration). **Not adopted.**

### 4.2 Reading B (adopted)

AC-N12 / AC-P10 documented as genuine blockers with evidence (§5). No coverage computed. No claim of universal mathematical impossibility for any future method is made without a corresponding proof.

---

## 5. Method applicability classifications and known limitations

### 5.1 Classification definitions

| Classification | Meaning | Action |
|---------------|---------|--------|
| SIZE_VALID | Type I error ∈ [0.0457, 0.0543] per Validation A/B | Eligible for CI coverage computation |
| SIZE_INVALID | Type I error outside [0.0457, 0.0543] | NOT eligible for CI coverage; documented blocker |
| METHOD_INAPPLICABLE | Method assumptions violated for this DGP structure | NOT computed; documented in matrix |
| INCONCLUSIVE | Evidence insufficient to classify | Further development required |

### 5.2 Subsampling limitations (Blocker 1, Decision D5)

Subsampling at n=300 cannot achieve consistent coverage across all DGPs. No single b achieves coverage within MC CI at all three levels across all DGPs; on AC-N6, AC-N8, AC-N12 no b works at any level (tested b=4–30). b=6 (= floor(300^(1/3))) is the theoretically justified default, but subsampling works only on simple DGPs (IID, AR, hetero-only) with DGP-appropriate b (8–15).

**Action:** b=6 fixed as default. Subsampling results reported honestly per DGP×level. The subsampling method-family requirement (≥1 passing method×DGP at all 3 levels) **CANNOT BE MET** at n=300 — documented blocker, not forced to PASS.

### 5.3 AC-N12 / AC-P10 limitations (Blocker 2, Decision D3)

No CI method achieves valid coverage on AC-N12 at n=300. All methods classified SIZE_INVALID or METHOD_INAPPLICABLE on AC-N12 and AC-P10. No CI coverage computed for these DGPs. Documented blocker with evidence, not forced to PASS.

### 5.4 Other documented limitations

- DWB undercovers on AC-N3 (persistent x) at 99% — reported honestly.
- Block-wild catastrophically undercovers on AC-N12 — METHOD_INAPPLICABLE.

---

## 6. Method × DGP × Estimand × Confidence Level Matrix (FIXED)

### 6.1 Explicit DGP mapping (positive controls → null counterparts)

The positive-control DGPs are generated from the same structural DGP as their
null counterpart with only β₁ changed (verified in `dgp_ac.py`):

| Positive control | Null counterpart | DGP function relationship | Inherits size-validity? |
|------------------|------------------|---------------------------|--------------------------|
| AC-P1 | AC-N1 | `dgp_AC_P1_iid` → `dgp_AC_N1_iid` | Yes |
| AC-P2 | AC-N2 | `dgp_AC_P2_ar1_errors` → `dgp_AC_N2_ar1_errors` | Yes |
| AC-P3 | AC-N3 | `dgp_AC_P3_persistent_x` → `dgp_AC_N3_persistent_x` | Yes |
| AC-P4 | AC-N4 | `dgp_AC_P4_hetero_time` → `dgp_AC_N4_hetero_time` | Yes |
| AC-P5 | AC-N5 | `dgp_AC_P5_x_dependent_variance` → `dgp_AC_N5_x_dependent_variance` | Yes |
| AC-P6 | AC-N8 | `dgp_AC_P6_heavy_tails` → `dgp_AC_N8_heavy_tails` | Yes |
| AC-P7 | AC-N9 | `dgp_AC_P7_structural_break` → `dgp_AC_N9_structural_break` | Yes |
| AC-P8 | AC-N10 | `dgp_AC_P8_overlapping` → `dgp_AC_N10_overlapping` | Yes |
| AC-P9 | — (standalone) | `dgp_AC_P9_regime_effect` (regime-switching β₁(t)) | **No** — different structure |
| AC-P10 | AC-N12 | `dgp_AC_P10_combination` → `dgp_AC_N12_combination` | Yes (but N12 is SIZE_INVALID) |

**Restriction:** AC-P9 does NOT inherit size-validity. AC-P9 is regime-switching
(β₁(t) = β_weak for t ≤ n/2, β_strong for t > n/2), a different DGP structure
from its negative control (there is no AC-N9 counterpart with regime switching;
AC-N9 is a structural-break DGP). AC-P9 is descriptive only and is excluded
from coverage acceptance (Reading B, §4 / §18).

AC-N12 and AC-P10: no CI coverage computed per Reading B (§4). All methods are
SIZE_INVALID or METHOD_INAPPLICABLE on AC-N12 / AC-P10.

### 6.2 Translation-equivariance argument (P1–P8, P10)

For each positive control AC-Pj that is structurally identical to its null
counterpart AC-Ni with only β₁ changed (P1→N1, P2→N2, P3→N3, P4→N4, P5→N5,
P6→N8, P7→N9, P8→N10, P10→N12), the studentized-pivot CI construction is
equivariant to a constant shift in β₁:

Let the OLS slope estimator be β̂₁ = β₁ + (XᵀX)⁻¹Xᵀε / (x_cᵀx_c) and let its
bootstrap/wild/bootstrap/subsampling/HAC analogue reproduce the same sampling
distribution shifted by the true β₁. The studentized pivot is

    T = (β̂₁ − β₁) / se(β̂₁)

Under the null (β₁ = 0) and under the alternative (β₁ = β₁* > 0), the
distribution of T is identical because:

    β̂₁(β₁*) − β₁* = β̂₁(0) − 0

when the same innovations ε and the same regressor X are used, since β₁ enters
the DGP additively (y = β₀ + β₁·x + ε) and the studentization divides by the
estimated standard error, which is invariant to a constant shift in the mean of
y. The CI is constructed as

    CI = [β̂₁ − q_{1−α/2}(T*)·se(β̂₁), β̂₁ − q_{α/2}(T*)·se(β̂₁)]

and contains β₁* iff T ∈ [q_{α/2}(T*), q_{1−α/2}(T*)]. Since the distribution
of T is invariant to the constant shift β₁ → β₁*, the coverage probability

    P(β₁* ∈ CI | β₁ = β₁*) = P(0 ∈ CI | β₁ = 0)

is identical. Therefore size-validity (Type I error within [0.0457, 0.0543] at
β₁ = 0) carries to β₁ > 0 for these cells.

**Assumptions:**
1. The DGP is linear in β₁ with additive error: y = β₀ + β₁·x + ε. The
   coefficient β₁ enters only through the conditional mean, not through the
   error distribution or the regressor distribution.
2. The studentized pivot uses the same standard-error estimator under null and
   alternative (SE depends on residuals, which are shift-invariant).
3. The bootstrap/resampling scheme is conditional on the observed X and
   resamples centered residuals, so the bootstrap distribution of the pivot is
   invariant to a constant β₁ shift.
4. The same random innovations ε are used for the null and alternative
   comparisons (coupled design), so the shift cancels exactly in the pivot.
5. HAC methods: the spectral density estimator is shift-invariant (depends on
   residuals only); the critical value is from the t-distribution with fixed df.

**Important caveat:** Type I error validity at β₁ = 0 by itself does NOT prove
CI coverage under the alternative. The equivariance argument above is what
justifies inheritance — not Type I error alone. Type I error controls the
rejection frequency of H₀: β₁ = 0; CI coverage controls P(CI contains β₁).
These are different estimands. The inheritance claim rests on the
studentized-pivot equivariance (Assumptions 1–5), not on Type I error alone.

AC-P9 is excluded from this argument because its β₁(t) is time-varying
(regime-switching), violating Assumption 1 (constant β₁). AC-P9 is descriptive
only.

### 6.3 Method family requirement

Method family requirement: HAC AND bootstrap AND wild-bootstrap must each have
≥1 passing method×DGP combination. Subsampling family: CANNOT BE MET at n=300
(documented blocker).

---

## 7. Development, calibration, and confirmatory phases (FIXED)

| Phase | Purpose | Data | Seeds | Can be used for accept/reject? |
|-------|---------|------|-------|--------------------------------|
| Development | Explore CI procedures; verify applicability | Synthetic, independent from confirmatory | ac11_dev_seed = 2026112701 | No — exploratory only |
| Calibration | Confirm parameters (b=6, n_bootstrap=2000) on separate data | Synthetic, independent from confirmatory | ac11_cal_seed = 2026112702 | No — parameters fixed BEFORE confirmatory |
| Confirmatory A | Final CI coverage check | Synthetic, independent | confirm_A = 555774268 (NEW, fresh) | **Yes** — basis for AC-11 COMPLETED |
| Confirmatory B | Independent confirmation of A | Synthetic, independent | confirm_B = 2026112704 (RESERVED) | **Yes** — basis for AC-11 COMPLETED |

Development and calibration results are NOT used for method selection in confirmatory. Parameters fixed in this preregistration BEFORE confirmatory execution.

---

## 8. Coverage estimand and invalid replication handling

- Coverage estimand: P(CI contains true β₁), computed as **covered / total** where total includes all replications.
- Invalid CIs (NaN/Inf bounds, lo > hi) count as **non-covered** (conservative, statistically correct). Invalid replications are never excluded from the denominator (DEFECT-006 fix).
- NaN CI bounds or lo > hi → replication counted as invalid/non-covered.
- Method returns NaN for >50% of replications on a DGP → stop condition; method×DGP marked FAILED.
- Missing replicate-level results → NOT TESTED — never reported as PASS.

---

## 9. Monte Carlo confidence intervals at fixed n_rep

MC CI bands evaluated at fixed n_rep = 10,000 (not n_valid):
- 90%: [0.8941, 0.9059]; 95%: [0.9457, 0.9543]; 99%: [0.9880, 0.9920]
- **Variant B (claim-bearing):** all three levels must lie within the MC CI of nominal for a method×DGP to count as PASS (see §10 Variant B).
- **Variant A (diagnostic-only):** coverage within the MC CI band is a per-cell in-band screening flag only — NOT a PASS, NOT an equivalence claim, NOT a validity statement (see §10 Variant A).
- Type I error gate: ∈ [0.0457, 0.0543] at n_rep=10,000.

---

## 10. Multiple-testing policy — Variant A (Diagnostic-only) vs Variant B (Claim-bearing)

The DRAFT defines **two** clearly separated policies. The owner selects one; until a choice is recorded, the default working mode is **Variant A (Diagnostic-only)**. No family-level PASS, equivalence claim, or validity statement is ever produced under Variant A.

---

### 10.1 Variant A — Diagnostic-only (recommended working mode)

This is the recommended variant for obtaining results **without** making a false claim of statistical validity.

- **fixed MC bands — screening indicators only**, not a criterion of equivalence to nominal coverage. Coverage within the MC CI band is a per-cell pass/fail screening flag (`pass_mc_ci`), not statistical proof.
- **per-cell coverage published as covered/total** (covered replications / total replications, n_rep = 10,000; invalid CIs count as non-covered).
- **exact binomial Clopper–Pearson intervals published per cell** with an explicitly stated confidence level (e.g. 95% Clopper–Pearson for the coverage proportion).
- intervals are **per-cell only**; no claim of simultaneous family-wise coverage across the family F.
- **Forbidden:** family-level PASS; equivalence claims; statements of confirmed method validity; interpreting "coverage not outside the MC band" as proof of correctness.
- results and conclusions for each method / DGP / level are published independently of the desired outcome (no post-hoc selection of favourable cells).

**Statuses under Variant A:**
- `DIAGNOSTIC_RUN_COMPLETED` — means only that all computations are complete and reported (covered/total, per-cell Clopper–Pearson intervals, in-band flags). It signifies completeness of calculation and reporting, **not** statistical validity.
- `STATISTICAL_VALIDATION_APPROVED` — **NOT activated** under Variant A. The first status does **not** automatically activate the second.

---

### 10.2 Variant B — Claim-bearing validation (future option)

Variant B describes the requirements for a future claim-bearing validation in which CI-coverage validity is asserted as evidence. It is **not** the active policy of this DRAFT until the owner records a decision to adopt it.

Requirements for Variant B:
- a scientifically justified equivalence margin **δ**, fixed **before** launch (δ is NOT chosen by this document and NOT fitted to any existing results);
- a predefined family **F** of (method × DGP × confidence-level) cells;
- an equivalence-testing procedure, e.g. TOST (two one-sided tests) of H₀: \|p − nominal\| ≥ δ vs H₁: \|p − nominal\| < δ;
- a predefined family-wise error rate control over F (e.g. Holm-Bonferroni, declared prospectively);
- **no post-hoc selection** of successful cells; all cells in F computed and reported honestly.

The owner decision on adopting Variant B remains **PROPOSED / PENDING** until the owner explicitly approves it. This document does not record an owner decision on the owner's behalf.

---

### 10.3 Relationship to Holm-Bonferroni and false acceptance

- The Holm-Bonferroni policy of v1.1.0-FIXED §13 applies to the original Validation A/B **detection** family. Its applicability to the AC-11 CI-coverage acceptance family is **not established** and is **not silently imported**. `multiplicity_method="none"` (Holm-Bonferroni is NOT automatically applied to the CI-coverage family).
- Cell-level coverage = covered/total vs the fixed MC CI band is reported as diagnostic (Variant A) or feeds the family rule (Variant B).
- No arbitrary tolerance margin; no band expansion; no "not rejected ⇒ PASS" as proof of validity; no criteria change after results.
- **False acceptance is not formally controlled** by the fixed-band rule: failing to reject H₀: p = nominal is not evidence that p = nominal. An equivalence margin (TOST) and/or explicit FWER control over F is an open item for the independent critic / pre-confirmatory review and is **not invented here**.

---

## 11. Seed policy and independence of Series A / B

### 11.1 Seed inventory

| Seed | Purpose | Physical status |
|------|---------|-----------------|
| 2026112501/02/03 | Original Validation A/B | COMPLETED (historical) |
| 2026112701 | AC-11 Development | COMPLETED (consumed; dev/cal only) |
| 2026112702 | AC-11 Calibration | COMPLETED (consumed; dev/cal only) |
| **555774268** | **Confirmatory Series A** | **NEW, fresh, unused — allocated via `secrets` (OS crypto)** |
| **2026112704** | **Confirmatory Series B** | **RESERVED, UNUSED** |

`2026112703` (prior Series A) is CONSUMED; re-use prohibited.

### 11.2 Series A (seed 555774268)

Fresh, independent, generated via OS cryptographic randomness. Verified collision-free against all known base seeds; derive_dgp_seed / comp_seed independence verified between Series A and Series B (cross-series value spaces fully disjoint; 0 comp_seed collisions across all compute cells per series). Recorded in `AC11_FINAL_SEED_ALLOCATION.md` and `AC11_SEED_HISTORY.md`.

### 11.3 Series B (seed 2026112704)

Never used, collision-free, reserved for Series B. Paired with fresh Series A seed `555774268` to satisfy the two-series principle.

### 11.4 Restrictions

- `2026112701`/`2026112702` are COMPLETED (dev/cal); must NOT be repurposed for confirmatory.
- Confirmatory seeds (`555774268`, `2026112704`) must not be reused across confirmatory executions.
- No new seeds generated after this preregistration is frozen; any future seed requires a separate governance action and a new preregistration version.
- RNG independence: comp_seed (element 20) derives an independent seed per (series, DGP, method, beta1_true); no two compute cells share a bootstrap stream.

---

## 12. Prohibition on reusing confirmatory seeds

Confirmatory seeds (`555774268`, `2026112704`) must not be reused across confirmatory executions: re-use regenerates identical comp_seed values (deterministic in series seed), destroying the independent-replication guarantee between Series A and B. A consumed confirmatory seed may not be re-presented as fresh. Seed-collision rule halts execution on any collision with existing seeds.

---

## 13. Checkpoint / resume and provenance

- Checkpoint saved after each computation (`ci_coverage_confirmatory_<series>_checkpoint.json`).
- On restart, completed (DGP, method) cells skipped; no completed batch repeated.
- Resume validation is **fail-closed**: seed, source-code SHA-256, preregistration SHA-256, task-manifest hash, and configuration must all match; incompatible checkpoints are REJECTED, never silently accepted.
- Preregistration SHA-256 is checked at a completely new A/B launch (before any computation) as well as at resume (`source_content_hash_preregistration()` called in `main()`).
- Every result linked to a specific code version (SHA-256), DGP, effect size, method, seed, series.
- Task identity is the canonical 4-tuple (dgp_id, kind, beta1_true, method_name) — not a simplified 2-/3-tuple.

---

## 14. SHA-256 fixation (preregistration and code)

SHA-256 of this preregistration document (v1.4.1-RC4-DRAFT) is computed **after this text is finalized** and recorded here:

| Object | SHA-256 |
|--------|---------|
| AC11_PREREGISTRATION_V1_4_1_RC4_DRAFT.md | Computed at finalization; recorded in `AC11_PREREGISTRATION_SHA256.txt` (review record); NOT `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` (v1.4.0-AC11) |

The code SHA-256 manifest (`code\SHA256_MANIFEST.json`, identical to `code\AC11_SOURCE_MANIFEST_SHA256.json`) matches the actual RC4 source files:

| Module | SHA-256 |
|--------|---------|
| ac11_runner_common.py | b58646555b75e1374e32976e4c87a94a7ac084ca6e43e51ef3d238af68b6f193 |
| dev_tasks.py | 0088ce796f4b4f25e054a6f2a92ee63cfa922b7aaa3405abde47ee3dd2e56a47 |
| dgp_ac.py | c4a33499155a0bcc1c4fb82c315e2a2492a8498cda86674a921b1841187a61e6 |
| experiment_engine/experiment_gate.py | 144ee6d98517f2897b6dbc993295dae94bc6a1f99f933967ee0ac26b57ddb815 |
| experiment_engine/hypothesis_registry.py | ae290d3cc312fb783b0c804dc4261dc9518005a90f2bae3d50357e4c3e76ab61 |
| hypothesis_registry.py | ae290d3cc312fb783b0c804dc4261dc9518005a90f2bae3d50357e4c3e76ab61 |
| run_ac11_confirmatory.py | 950b45736afa60c1e152b21993fb98cd486d3f9c510feeb107f7eddea2018c8c |
| run_ac11_confirmatory_parallel.py | 4cf4ccfc0e1e6ceab118fd8de241979bdf3a68f8e87de4cd77879db33ab5827a |
| run_main_wrapper.py | 52d234be034c2b639c5cdf941f3e6058b0a6c2c5dc17aeb04e6b8d22872c8345 |
| stats_ac.py | f04913420cf597217c52a53ecab2780c296d9304d3e9cdd827a0fcfb1ec1dace |
| stats_ac_ci.py | 15fcca299f062b170993b7bdca2f798fe7dac3aff38c1d38a9660fceb762bd76 |
| `_manifest_hash` (manifest self-hash over module entries; NOT an executable module) | ba9b164195c4a5a8bd7dde55898cfd7bc1900e69c3a6711258eb8978d51d5cb8 |

Count: **11 pinned module entries** (10 distinct executable source modules + the local `hypothesis_registry.py` / runtime `experiment_engine/hypothesis_registry.py` duplicate, both byte-identical) + `_manifest_hash` self-hash. `_manifest_hash` is not counted as an executable module (§6 header).

### 14.2 Runtime provenance / canonical source resolution (RC4)

- Runner modules and DGPs import from the staging `code/` directory (forced FIRST on `sys.path` in both serial and parallel runners even when already present), so `dgp_ac.py`, `ac11_runner_common.py`, `stats_ac*.py`, `dev_tasks.py` and the two runner modules are the byte-identical files whose hashes are pinned in the manifest. The stale `HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code` directory remains on `sys.path` only as a fallback for modules not present in staging; it must never shadow a staging module (RC4 provenance fix).
- The authoritative Experiment Gate (`research_platform/experiment_engine/experiment_gate.py`, with `can_run_diagnostic()`) and Hypothesis Registry (`research_platform/experiment_engine/hypothesis_registry.py`) are resolved via the single unified `hybrid_root()` (`D:\ft_userdata` for both the GITHUB and RC-staging layouts). These runtime files are byte-identical to the local `code/gate/experiment_gate.py` and `code/hypothesis_registry.py` copies, and their hashes are pinned under keys `experiment_engine/experiment_gate.py` and `experiment_engine/hypothesis_registry.py`.
- `verify_runtime_provenance_against_manifest()` loads and hashes the SAME absolute file paths as `load_real_experiment_gate()` / `get_runtime_provenance()` — no "load one file, verify another" split. A missing or mismatched mandatory module raises `SystemExit` (fail-closed). `04_GOVERNANCE/experiment_gate.py` and `03_STATISTICAL_METHODS/dgp_ac.py` are historical RC3 snapshots, NOT active runtime sources; they are not imported by the runners.

### 14.1 Release lock (acyclic integrity anchor)

The workspace-root file `AC11_RELEASE_LOCK.json` binds, in a single acyclic anchor:
- preregistration SHA-256 (`AC11_PREREGISTRATION_V1_4_1_RC4_DRAFT.md`);
- full source manifest hash (`_manifest_hash` = `ba9b1641…`);
- code version (`v1.4.1-rc4`);
- protocol version (`v1.4.1-RC4-DRAFT`);
- task manifest hash (`959504f0ab7ef8e92c7272f752d7507a44df21076e620b43f1bd1634e9f6e340`, SHA-256 of the sorted canonical 4-tuple task keys) and factual task count **275** (RC3 value 278 is historical);
- seed allocation identity (confirm_A = 555774268; confirm_B = 2026112704; 2026112703 consumed/prohibited; dev=2026112701, cal=2026112702 — no new allocation in RC4).

**Acyclicity:** `AC11_RELEASE_LOCK.json` is NOT part of the hashable source-module set (it is absent from `AC11_SOURCE_MANIFEST_SHA256.json`). Its content references the hashes of the source modules, but no source module or the manifest references the lock. The lock is verified by the pinned code (`ac11_runner_common.verify_release_lock`, fail-closed). There is no self-referential cycle:

```
prereg doc  -> its own SHA  (recorded in sidecar, not inside the doc)
lock file   -> its own SHA  (recorded in sidecar, not inside the lock)
lock        -> {prereg SHA, source manifest hash, code version, ...}
source manifest -> {source module hashes}  (lock NOT included)
```

The lock file's own integrity is anchored externally in `AC11_PREREGISTRATION_SHA256.txt` (sidecar), which records both the preregistration SHA-256 and the lock file SHA-256. Neither document contains the other's hash.

SHA-256 of this preregistration document (v1.4.1-RC4-DRAFT) is computed **after this text is finalized** and recorded in `AC11_PREREGISTRATION_SHA256.txt` (review record); it is **not** `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` (v1.4.0-AC11), which belongs to the frozen v1.4.0-AC11 and is not reused here. The document does **not** contain its own SHA-256 (no self-hash); the hash is verified externally against the sidecar and against `AC11_RELEASE_LOCK.json`.

---

## 15. Timestamp status (external trusted timestamp)

**Status: NOT OBTAINED — external trusted timestamp NOT obtained.**

- No `AC11_TIMESTAMP_PROOF.md` exists in the RC3 workspace (`D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3\`). No such proof is created by this document (no fabricated timestamp proof).
- The existing timestamp proofs (`__audit_bundle\AC11_TIMESTAMP_PROOF.md` and `AC11_FINAL_EXECUTION_PACKAGE\AC11_TIMESTAMP_PROOF.md`) cover only v1.4.0-AC11 (FROZEN, hash F79AFAF6…), state "TIMESTAMP RECORDED (local); external TSA confirmation NOT obtained — no external fixation claimed," and explicitly decline to claim external fixation.
- **Local time is not external fixation.** A local generation timestamp is not a trusted third-party timestamp (OpenTimestamps calendar attestation or RFC3161 TSA time-stamp token).
- **Two owner options (owner chooses; this document does not choose):**
  1. **Mandatory external timestamp:** obtain an external trusted timestamp (RFC3161 TSA token or OpenTimestamps calendar attestation) on the preregistration SHA-256 and record it before freeze.
  2. **Explicit owner waiver:** the owner explicitly accepts the absence of external timestamping as a residual condition, documented with the residual risk (no third-party fixation of the preregistration time).
- Until option 1 is executed or option 2 is recorded by the owner: **external timestamp = NOT OBTAINED; an unresolved precondition to freeze.** Research Status remains PAUSED; `can_run_confirmatory` remains ≠ ALLOW; critic approval remains PENDING.

---

## 16. Independent reproduction rules

- Full source SHA-256 manifest recorded; per-DGP checkpointing; independent recomputation of aggregates from per-DGP files.
- Confirmatory B is the confirmation run of Confirmatory A (neither substitutes).
- Clean-room independent reproduction by a separate reviewer/auditor (different model provider — ChatGPT/OpenAI); external pre-results timestamp on the preregistration; independent re-verification.
- Serial vs parallel equivalence verified (exact float match, rtol=1e-12, atol=1e-15).

---

## 17. Conditions: PASS, FAIL, BLOCKED, COMPLETED — Variant A vs Variant B

There are **two** distinct status concepts. They are **never** conflated, and neither is defined twice for the same mode.

### 17.1 Variant A (Diagnostic-only) — statuses

- `DIAGNOSTIC_RUN_COMPLETED`: means only that all computations are complete and reported — per-cell covered/total, per-cell Clopper–Pearson intervals with stated confidence level, and in-band/out-of-band MC flags. It signifies **completeness of calculation and reporting only**. It does **not** imply statistical validity, does **not** confer family-level PASS, and does **not** activate `STATISTICAL_VALIDATION_APPROVED`.
- There is **no `PASS`** under Variant A: a cell within the MC band is an in-band screening flag, not a PASS. No family-level PASS exists under Variant A.

### 17.2 Variant B (Claim-bearing) — statuses

- **PASS** (method×DGP): coverage within MC CI of nominal at all three levels (90/95/99), on a size-valid DGP. All three levels must pass for (method, DGP) to count.
- **PASS** (series): all required method×DGP cells computed and PASS per the completion criterion.
- `STATISTICAL_VALIDATION_APPROVED`: activated **only** under Variant B, when the claim-bearing family rule holds (HAC ∧ bootstrap ∧ wild-bootstrap each have ≥1 passing method×DGP at all three levels) and the owner has approved Variant B.

### 17.3 FAIL (both variants)

- A method×DGP that fails coverage at any level is reported FAIL, not forced to PASS.
- A required combination that objectively cannot achieve coverage is documented as a blocker (§4, §5), not forced to PASS.
- Under Variant A, a cell outside the MC band is an out-of-band screening flag (reported honestly), not a statistical refutation.

### 17.4 BLOCKED (both variants)

- Governance block: `can_run_confirmatory ≠ ALLOW`, critic signoff ≠ APPROVED, Research Status = PAUSED, stop files = STOP, preregistration SHA-256 not recorded, seed governance unresolved, external timestamp NOT OBTAINED (§15).
- Technical block: source hash mismatch, seed collision, checkpoint incompatibility, crash without checkpoint.
- Release-lock verification failure (source manifest / preregistration / version / seed mismatch per `verify_release_lock`).

### 17.5 COMPLETED (AC-11)

AC-11 is COMPLETED only under **Variant B (claim-bearing)**, and only if ALL of:

1. CI coverage computed for HAC AND bootstrap AND wild-bootstrap on all size-valid DGPs with constant β₁ (except AC-P9 descriptive), per §6 matrix;
2. All three confidence levels within MC CI of nominal for each passing method×DGP;
3. **Both** Confirmatory A (seed 555774268) and Confirmatory B (seed 2026112704) computed — two independent series;
4. Methods and parameters fixed in this preregistration BEFORE confirmatory calculation;
5. SHA-256 of this preregistration fixed BEFORE confirmatory calculations (§14);
6. Independent self-audit confirms implementation correctness;
7. HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP combination;
8. Genuine failures (subsampling family, AC-N12/AC-P10) documented as blockers with evidence, not forced to PASS;
9. The Reading B selection for AC-N12/AC-P10 is recorded and honored.

Under **Variant A**, AC-11 may reach `DIAGNOSTIC_RUN_COMPLETED` (completeness of diagnostics) but **not** COMPLETED and **not** `STATISTICAL_VALIDATION_APPROVED`. Variant A never yields a family-level PASS or a validity claim.

If any required combination objectively cannot achieve coverage within MC CI of nominal, a precise blocker with evidence is documented instead (§4, §5).

---

## 18. Changes vs v1.4.0-AC11 (RC2) — transparent changelog

| Element | v1.4.0-AC11 (RC2, FROZEN) | v1.4.1-RC4-DRAFT (this document) | Reason | Normative status |
|---------|---------------------------|----------------------------------|--------|------------------|
| Document version / status | v1.4.0-AC11, **FROZEN** | **v1.4.1-RC4-DRAFT, DRAFT (NOT FROZEN)** | RC3 remediation requires preregistration amendment; not yet independently re-approved | DRAFT |
| confirm_A seed | 555774268 (NEW, fresh) | 555774268 (NEW, fresh) | Matches RC3 CONFIG; no change | No change |
| confirm_B seed | 2026112704 (RESERVED, UNUSED) | 2026112704 (RESERVED, UNUSED) | Matches RC3 CONFIG; no change | No change |
| **comp_seed formula** | `(series_seed × 1000003 + dgp_tag × 1000 + method_tag) mod (2³¹ − 1)`, **without** beta1_true (element 20) | **`(series_seed × 1000003 + dtag × 1000 + mtag + btag) mod (2³¹ − 1)` WITH beta1_true (btag = int(round(beta1_true × 1000)))** | RC3 code includes beta1_true so positive-control variants (0.10/0.20/0.40) get distinct bootstrap streams; v1.4.0 formula mismatched RC3 code | Remediation — bug fix |
| RNG independence statement | per (series, DGP, method) | **per (series, DGP, method, beta1_true)** | Matches RC3 comp_seed | Remediation — bug fix |
| Code identity | RC2; code manifest hash `28913cf6…`; 8 modules | **RC4 (this document); `_manifest_hash = ba9b1641…`; 11 pinned module entries + `_manifest_hash` self-hash** | RC4 is the canonical code base for this DRAFT. Historical (RC3, changelog only): `_manifest_hash = e86c052e…` (9 modules, then `ee77ae1…` after an interim edit) — RC3 hashes are NOT current. `AC11_RELEASE_LOCK.json` binds preregistration SHA, source manifest hash, code version, protocol version, task manifest hash (275 tasks) and seed allocation identity — acyclic, not in the hashable source-module set | Versioning |
| Preregistration identity pinned in code (`ac11_runner_common.py`) | v1.4.0-AC11, SHA F79AFAF6… | **Still v1.4.0-AC11 in RC4 code (governance anchor). The RC4 DRAFT (v1.4.1-RC4-DRAFT) is bound to RC4 code via `AC11_RELEASE_LOCK.json`, verified fail-closed by `ac11_runner_common.verify_release_lock`; re-pinning of `PREREGISTRATION_VERSION` requires a separate governance action.** | Release-lock breaks the former cyclic SHA dependency (prereg → manifest → ac11_runner_common.py → pinned SHA → prereg) | Open alignment item (see §18 note) |
| Multiple testing | Fixed MC band only; Holm not auto-applied; multiplicity_method="none"; TOST δ open | **Variant A (Diagnostic-only): MC bands as screening indicators, no family-level PASS, no validity claim; Variant B (Claim-bearing): δ, family F, TOST, FWER control — owner decision PROPOSED/PENDING** | Policy split into two clearly separated variants; no δ invented | Open decision |
| Timestamp | External TSA not obtained; local only (v1.4.0 §14) | **External trusted timestamp NOT obtained (§15); two owner options — mandatory external TSA/OpenTimestamps timestamp, or explicit owner waiver with documented residual risk — waiver NOT chosen by this document** | No AC11_TIMESTAMP_PROOF.md in RC4 workspace; local time ≠ external fixation | NOT OBTAINED |
| SHA-256 of this document | F79AFAF6… (v1.4.0-AC11, fixed before confirmatory) | **Computed at finalization of this DRAFT text (placeholder above)** | New version → new hash; v1.4.0's SHA not reused | DRAFT |

**Note on code preregistration pin:** RC4's `ac11_runner_common.py` still pins `PREREGISTRATION_VERSION = "v1.4.0-AC11"` with `PREREGISTRATION_PINNED_SHA256 = F79AFAF6…` (the governance anchor — unchanged by this DRAFT). The cyclic SHA dependency that formerly tied preregistration → source manifest → `ac11_runner_common.py` → `PREREGISTRATION_PINNED_SHA256` → preregistration is broken by the separate release-lock `AC11_RELEASE_LOCK.json`: the lock binds the RC4 DRAFT's SHA-256, the RC4 source manifest hash (`ba9b1641…`), code version (`v1.4.1-rc4`), protocol version (`v1.4.1-RC4-DRAFT`), task manifest hash (`959504f0…`, 275 tasks) and seed allocation identity, is verified fail-closed by `ac11_runner_common.verify_release_lock`, and is deliberately **excluded** from the hashable source-module set (so no module or manifest references the lock). Upon formal approval, the code pin and this document's SHA-256 may be aligned in a single governance action; this DRAFT does not itself change code.

---

## 19. Versioning

| Document | Version | Status |
|----------|---------|--------|
| Base preregistration | v1.1.0-FIXED | FIXED, unchanged |
| AC-11 preregistration (superseded) | v1.1.1-AC11 | FIXED, superseded by v1.2.0-AC11 |
| AC-11 preregistration (superseded) | v1.2.0-AC11 | FIXED, superseded by v1.3.0-AC11 |
| AC-11 preregistration (superseded) | v1.3.0-AC11 | FIXED, superseded by v1.4.0-AC11 |
| AC-11 preregistration (frozen) | v1.4.0-AC11 | FROZEN — SHA-256 F79AFAF6…; unchanged by this DRAFT |
| AC-11 preregistration (this document) | v1.4.1-RC4-DRAFT | **DRAFT — NOT FROZEN; SHA-256 to be computed at finalization** |

---

## 20. Prohibited actions (during v1.4.1-RC4-DRAFT)

- No market data; no backtests; no forward-return regressions; no Protected Holdout; no Phase G.
- No real/demo/paper orders; no API keys.
- No parameter optimization after seeing results (block length, n_bootstrap fixed in advance).
- No changing acceptance criteria, effect sizes, DGPs, seeds, or thresholds after seeing confirmatory results.
- No declaring CI coverage PASS without both Confirmatory A and B computed.
- **Under Variant A (Diagnostic-only): no family-level PASS, no equivalence claim, no statement of confirmed method validity; `DIAGNOSTIC_RUN_COMPLETED` is not a PASS and does not activate `STATISTICAL_VALIDATION_APPROVED`.**
- No post-hoc method selection based on confirmatory results.
- No Python built-in `hash()` for seeds.
- No changes to stop files or Research Status.
- No NOT TESTED reported as PASS.
- No forcing a FAIL to PASS where theory does not support applicability.
- No declaring a blocker resolved without evidence.
- No declaring `2026112703` fresh; no reusing confirmatory seeds; no switching Reading A↔B after seeing results.
- No calling this DRAFT "FROZEN"; no confirmatory execution until this DRAFT is independently reviewed, approved, frozen, and SHA-256 recorded; no external timestamp claimed without real confirmation.

---

## 21. Governance and critic preconditions (before confirmatory)

| Precondition | Required | Status (this DRAFT) |
|--------------|----------|---------------------|
| Independent critic signoff = APPROVED (on v1.4.1-RC4-DRAFT + RC3 code) | Yes | PENDING (external critic) |
| Research Status lifted from PAUSED | Yes | NOT DONE |
| `can_run_confirmatory = ALLOW` | Yes | NOT DONE |
| Preregistration v1.4.1-RC4-DRAFT FROZEN + SHA-256 recorded | Yes | NOT DONE (this is DRAFT) |
| External trusted timestamp on preregistration SHA-256 | Yes | NOT OBTAINED (§15: owner must either obtain external TSA/OpenTimestamps timestamp, or explicitly record an owner waiver with documented residual risk — waiver NOT chosen by this document) |
| Canonical code RC3 designated | Yes | DONE (this DRAFT) |
| Seed allocation resolved (555774268 A / 2026112704 B) | Yes | DONE |
| Source manifest vs pinned manifest verified (RC3) | Yes | DONE (code) |
| Release-lock `AC11_RELEASE_LOCK.json` present and verified by `verify_release_lock` | Yes | DONE (lock created; verification fail-closed) |

**No confirmatory execution may proceed until ALL conditions are met. This preregistration does NOT authorize, create, or simulate any approval.**

*End of preregistration DRAFT v1.4.1-RC4. Confirmatory execution requires independent critic APPROVED + successful preflight.*
