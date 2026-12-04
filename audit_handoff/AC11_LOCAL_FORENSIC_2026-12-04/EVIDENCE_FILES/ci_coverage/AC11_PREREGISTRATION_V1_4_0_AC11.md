# HYBRID 3.0 — PHASE AC PREREGISTRATION v1.4.0-AC11 (CI COVERAGE CONFIRMATORY VALIDATION)

**Project:** HYBRID 3.0 — Phase AC Statistical Remediation & Positive Edge Detection Validation  
**Workspace:** `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\` (canonical RC2 code)  
**Date:** 2026-11-29  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED; stop files = STOP  
**Version:** v1.4.0-AC11  
**Status:** **FROZEN — approved normative preregistration. Not a draft. SHA-256 fixed before any confirmatory calculation.**  
**Canonical code:** RC2 (`AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\`); ZIP SHA-256 `80b6f12bc2204202155b5e56508284ee1c7c02598795a47dc65806b031ecea8c`; code manifest hash `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`.  
**Base preregistration:** `AC_PREREGISTRATION_FINAL.md` v1.1.0-FIXED (unchanged, not replaced).  
**Supersedes:** `AC11_PREREGISTRATION_V1_3_0_AC11.md` (v1.3.0-AC11) for the future confirmatory experiment.  
**Owner decisions:** Recorded in `AC11_OWNER_DECISIONS_LOG.md` (D1–D9).

---

## 0. Purpose and relationship to prior versions

This preregistration v1.4.0-AC11 **supplements** the base preregistration v1.1.0-FIXED (which remains unchanged and not replaced) and **supersedes** v1.3.0-AC11 for the purpose of the future confirmatory AC-11 experiment (Series A + Series B).

It is **FROZEN**: no element may be changed after seeing confirmatory results. All changes vs v1.1.0-FIXED–v1.3.0-AC11 are enumerated in §17 (historical changelog) with reason and normative status. Every change is prospective, versioned and transparent. No change is represented as having been part of the original preregistration unless it genuinely was.

### 0.1 Why a new version is needed (owner decisions D1–D6)

1. **Seed `2026112703` (confirm_A) is physically consumed.** Series A executed 26/304 computations under v1.1.1-AC11 with block length b=7 (arithmetic error; canonical b=6) and without per-DGP×method `comp_seed()` (defect R-1). `2026112703` is CONSUMED, not fresh. Its fresh status is not restored by renaming a checkpoint. A **new independent Series A seed** (`555774268`) is allocated per mission D6 via OS cryptographic randomness.
2. **Series B seed `2026112704` is RESERVED, UNUSED.** Preserved for Series B. The two-series principle requires Confirmatory A AND Confirmatory B with independent fresh seeds (new Series A `555774268` + reserved Series B `2026112704`).
3. **Block-length contradiction resolved.** `block_len=11` governs block/bootstrap/block-wolf and stationary (p=1/11); `b=6 = floor(300^(1/3))` governs subsampling only. `b=7` was an arithmetic error, not canonical.
4. **Method-family change after results recorded explicitly.** Subsampling family cannot be met at n=300 (documented blocker, D5), not silently carried forward.
5. **Canonical code RC2 designated** (D1); residual DEFECT-015 (stale top-level manifest) fixed in RC2.
6. **Multiple-testing policy formalized** (separate document `AC11_MULTIPLE_TESTING_POLICY.md`), resolving the v1.4.0-DRAFT §10 ambiguity.

No criterion is changed silently. Every difference vs v1.3.0-AC11 is enumerated in §17 with reason and normative status.

---

## 1. Governing constraints (all honored, read-only)

- Read-only on AA/AB/AC/remediation/audit staging; no source changes to historical code.
- No production changes; no deployment; no STOP-file changes; `Research Status = PAUSED` remains until owner + critic + governance lift it.
- No market data; synthetic-only RNG (NumPy SeedSequence hierarchy).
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
| 20 | Per-computation RNG seed | comp_seed = (series_seed × 1000003 + dgp_tag × 1000 + method_tag) mod (2³¹ − 1), independent per (series, DGP, method) |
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

All stochastic methods use comp_seed per §2 element 20. No unseeded RNG (`_make_rng` requires a mandatory seed; `_ar1_vectorized` unseeded RNG removed).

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

### 4.1 Reading A (rejected for v1.4.0-AC11)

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

Negative controls (β₁=0): CI coverage computed per §4 matrix on size-valid DGPs with constant β₁ (except AC-P9 descriptive). AC-N12/AC-P10: no coverage per Reading B. Positive controls inherit size-validity from the corresponding null DGP; AC-P9 descriptive only.

Method family requirement: HAC AND bootstrap AND wild-bootstrap must each have ≥1 passing method×DGP combination. Subsampling family: CANNOT BE MET at n=300 (documented blocker).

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

MC CI acceptance evaluated at fixed n_rep = 10,000 (not n_valid):
- 90%: [0.8941, 0.9059]; 95%: [0.9457, 0.9543]; 99%: [0.9880, 0.9920]
- All three levels must lie within the MC CI of nominal for a method×DGP to count as PASS.
- Type I error gate: ∈ [0.0457, 0.0543] at n_rep=10,000.

---

## 10. Multiple-testing policy

Formalized in the separate document `AC11_MULTIPLE_TESTING_POLICY.md` (v1.4.0-AC11-mt), resolved per mission §3.

**Summary:** The Holm-Bonferroni policy of v1.1.0-FIXED §13 applies to the original Validation A/B detection family; its applicability to the AC-11 CI-coverage acceptance family is not established and is not silently imported. Cell-level coverage = covered/total vs the fixed MC CI band is reported as diagnostic; the family-level claim is "HAC AND bootstrap AND wild-bootstrap each have ≥1 passing method×DGP (all 3 levels)." No arbitrary tolerance margin; no band expansion; no "not rejected ⇒ PASS" as proof of validity; no criteria change after results. False acceptance is not formally controlled by the fixed-band rule; an equivalence margin (TOST) is an open item for the independent critic / pre-confirmatory review and is not invented here.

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

Fresh, independent, generated via OS cryptographic randomness. Verified collision-free against all known base seeds; derive_dgp_seed / comp_seed independence verified against Series B (153 compute cells; cross-series value spaces fully disjoint). Recorded in `AC11_FINAL_SEED_ALLOCATION.md` and `AC11_SEED_HISTORY.md`.

### 11.3 Series B (seed 2026112704)

Never used, collision-free, reserved for Series B. Paired with fresh Series A seed `555774268` to satisfy the two-series principle.

### 11.4 Restrictions

- `2026112701`/`2026112702` are COMPLETED (dev/cal); must NOT be repurposed for confirmatory.
- Confirmatory seeds (`555774268`, `2026112704`) must not be reused across confirmatory executions.
- No new seeds generated after this preregistration is frozen; any future seed requires a separate governance action and a new preregistration version.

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

SHA-256 of this preregistration document (v1.4.0-AC11) is computed and recorded **before** any confirmatory calculation, stored in the execution manifest (`AC11_PREREGISTRATION_SHA256.txt`) and in the SHA-256 manifest.

The code SHA-256 manifest (`code\SHA256_MANIFEST.json`) matches the actual RC2 source files (verified by `test_manifest_gate.py`). The top-level `AC11_SOURCE_MANIFEST_SHA256.json` is consistent with `code\SHA256_MANIFEST.json` (RC2 fixed the residual DEFECT-015). All 8 executable modules are covered, including `ac11_runner_common.py` and both runners.

A proof of timestamp is recorded in `AC11_TIMESTAMP_PROOF.md` (generated at fixation, before any confirmatory calculation). No external fixation is claimed without real confirmation.

---

## 15. Independent reproduction rules

- Full source SHA-256 manifest recorded; per-DGP checkpointing; independent recomputation of aggregates from per-DGP files.
- Confirmatory B is the confirmation run of Confirmatory A (neither substitutes).
- Clean-room independent reproduction by a separate reviewer/auditor (different model provider — ChatGPT/OpenAI); external pre-results timestamp on the preregistration; independent re-verification.
- Serial vs parallel equivalence verified (exact float match, rtol=1e-12, atol=1e-15).

---

## 16. Conditions: PASS, FAIL, BLOCKED, COMPLETED

### PASS
- Method×DGP: coverage within MC CI of nominal at all three levels (90/95/99), on a size-valid DGP.
- Series: all required method×DGP cells computed and PASS per the completion criterion.

### FAIL
- A method×DGP that fails coverage at any level is reported FAIL, not forced to PASS.
- A required combination that objectively cannot achieve coverage is documented as a blocker (§4, §5), not forced to PASS.

### BLOCKED
- Governance block: `can_run_confirmatory ≠ ALLOW`, critic signoff ≠ APPROVED, Research Status = PAUSED, stop files = STOP, preregistration SHA-256 not recorded, seed governance unresolved.
- Technical block: source hash mismatch, seed collision, checkpoint incompatibility, crash without checkpoint.

### COMPLETED (AC-11)
AC-11 is COMPLETED only if:
1. CI coverage computed for HAC AND bootstrap AND wild-bootstrap on all size-valid DGPs with constant β₁ (except AC-P9 descriptive), per §6 matrix;
2. All three confidence levels within MC CI of nominal for each passing method×DGP;
3. **Both** Confirmatory A (seed 555774268) and Confirmatory B (seed 2026112704) computed — two independent series;
4. Methods and parameters fixed in this preregistration BEFORE confirmatory calculation;
5. SHA-256 of this preregistration fixed BEFORE confirmatory calculations (§14);
6. Independent self-audit confirms implementation correctness;
7. HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP combination;
8. Genuine failures (subsampling family, AC-N12/AC-P10) documented as blockers with evidence, not forced to PASS;
9. The Reading B selection for AC-N12/AC-P10 is recorded and honored.

If any required combination objectively cannot achieve coverage within MC CI of nominal, a precise blocker with evidence is documented instead (§4, §5).

---

## 17. Changes vs v1.1.0-FIXED–v1.3.0-AC11 — historical changelog

| Element | v1.1.0-FIXED → v1.3.0-AC11 | v1.4.0-AC11 (this document) | Reason | Normative status |
|---------|---------------------------|-----------------------------|--------|------------------|
| Base preregistration | v1.1.0-FIXED unchanged | v1.1.0-FIXED unchanged (supplemented) | — | FIXED |
| Active AC-11 preregistration | v1.3.0-AC11 | **v1.4.0-AC11 (FROZEN)** | New confirmatory cycle with fresh Series A seed | FROZEN |
| confirm_A seed | 2026112703 ("new, independent") | **555774268 (NEW, fresh)** | 2026112703 physically consumed (26/304, b=7, no comp_seed) | D6 — OWNER DECISION |
| confirm_B seed | 2026112704 ("new, independent") | **2026112704 (RESERVED, UNUSED)** | Reserved for Series B; paired with fresh Series A | D6 — OWNER DECISION |
| Subsampling block length | b=6 (floor) | b=6, confirmed by floor(n^(1/3)) | Remove b=6 vs b=7 ambiguity; b=7 was arithmetic error | FIXED (confirmed) |
| AC-N12 / AC-P10 | Reading B (blocker) | **Reading B (adopted)** | Owner decision D3; no method achieves coverage at n=300 | D3 — OWNER DECISION |
| Method set | 12 methods | **12 methods** | Statistically coherent, implemented set | D4 — OWNER DECISION |
| Documented blockers | Subsampling + AC-N12 documented | **Subsampling + AC-N12/P10 documented** | Honest failure reporting, not forced to PASS | D5 — OWNER DECISION |
| Multiple testing | Not stated for AC-11 acceptance | **Formal policy (separate doc)** | Resolve v1.4.0-DRAFT §10 ambiguity | Mission §3 — POLICY |
| Code version | rc1-fixed | **RC2** | RC2 fixes DEFECT-015 (top-level manifest); code byte-identical to rc1 | D1 — OWNER DECISION |
| Top-level SHA-256 manifest | STALE (rc1) | **Consistent (rc2)** | REGENERATED; matches code\SHA256_MANIFEST.json | D7 — TECHNICAL FIX |

---

## 18. Versioning

| Document | Version | Status |
|----------|---------|--------|
| Base preregistration | v1.1.0-FIXED | FIXED, unchanged |
| AC-11 preregistration (superseded) | v1.1.1-AC11 | FIXED, superseded by v1.2.0-AC11 |
| AC-11 preregistration (superseded) | v1.2.0-AC11 | FIXED, superseded by v1.3.0-AC11 |
| AC-11 preregistration (superseded) | v1.3.0-AC11 | FIXED, superseded by v1.4.0-AC11 |
| AC-11 preregistration (this document) | v1.4.0-AC11 | **FROZEN — SHA-256 fixed before confirmatory** |

---

## 19. Prohibited actions (during v1.4.0-AC11)

- No market data; no backtests; no forward-return regressions; no Protected Holdout; no Phase G.
- No real/demo/paper orders; no API keys.
- No parameter optimization after seeing results (block length, n_bootstrap fixed in advance).
- No changing acceptance criteria, effect sizes, DGPs, seeds, or thresholds after seeing confirmatory results.
- No declaring CI coverage PASS without both Confirmatory A and B computed.
- No post-hoc method selection based on confirmatory results.
- No Python built-in `hash()` for seeds.
- No changes to stop files or Research Status.
- No NOT TESTED reported as PASS.
- No forcing a FAIL to PASS where theory does not support applicability.
- No declaring a blocker resolved without evidence.
- No declaring `2026112703` fresh; no reusing confirmatory seeds; no switching Reading A↔B after seeing results.

---

## 20. Governance and critic preconditions (before confirmatory)

| Precondition | Required | Status |
|--------------|----------|--------|
| Research Status lifted from PAUSED | Yes | NOT DONE |
| `autonomous_stop.txt` addressed per governance | Yes | NOT DONE (STOP) |
| `can_run_confirmatory = ALLOW` | Yes | NOT DONE |
| Independent critic signoff = APPROVED | Yes | PENDING (external critic) |
| Preregistration v1.4.0-AC11 SHA-256 recorded | Yes | DONE (at fixation) |
| Canonical code RC2 designated | Yes | DONE |
| Seed allocation resolved (555774268 A / 2026112704 B) | Yes | DONE |

**No confirmatory execution may proceed until ALL conditions are met. This preregistration does NOT authorize, create, or simulate any approval.**

*End of preregistration v1.4.0-AC11 (FROZEN). Confirmatory execution requires independent critic APPROVED + successful preflight.*
