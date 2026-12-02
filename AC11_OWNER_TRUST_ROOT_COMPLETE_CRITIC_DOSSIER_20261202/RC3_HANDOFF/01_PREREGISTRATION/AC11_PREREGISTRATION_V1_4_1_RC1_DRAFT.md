# HYBRID 3.0 — PHASE AC PREREGISTRATION v1.4.1-RC1-DRAFT (CI COVERAGE CONFIRMATORY VALIDATION)

**Project:** HYBRID 3.0 — Phase AC Statistical Remediation & Positive Edge Detection Validation  
**Workspace:** `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc1\` (release candidate RC1)  
**Date:** 2026-11-29  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED; stop files = STOP  
**Version:** v1.4.1-RC1-DRAFT  
**Status:** **DRAFT — NOT FROZEN. Not an approved preregistration. Not authoritative for confirmatory execution.**  
**Canonical code:** RC1 (`AC11_AUTONOMOUS_RELEASE_v1.4.1-rc1\code\`); code manifest hash recorded in `AC11_SOURCE_MANIFEST_SHA256.json`.  
**Base preregistration:** `AC_PREREGISTRATION_FINAL.md` v1.1.0-FIXED (unchanged, not replaced).  
**Supersedes (proposed):** `AC11_PREREGISTRATION_V1_4_0_AC11.md` (v1.4.0-AC11, FROZEN) — amendments below.  

---

## 0. Purpose and relationship to prior versions

This document is a **DRAFT** preregistration for AC-11 v1.4.1-RC1. It supplements the base preregistration
v1.1.0-FIXED (which remains unchanged and not replaced) and proposes amendments to v1.4.0-AC11
based on the critic review findings and subsequent technical remediation.

It is **NOT FROZEN** and confirmatory execution remains **NOT ELIGIBLE** until this document is
independently reviewed, approved, frozen, and all governance preconditions are satisfied.

### 0.1 Why a new version is needed (critic remediation)

The independent critic review of `AC11_FINAL_INDEPENDENT_REVIEW_BUNDLE.zip` (RC2 / v1.4.0-AC11)
found critical technical defects incompatible with the preregistration. This DRAFT records the
remediation:

1. **Seed routing defect:** Both runners had `CONFIG["seeds"]["confirm_A"] = 2026112703` (the
   consumed Series A seed) instead of the preregistered fresh seed `555774268`. Fixed in RC1:
   `confirm_A = 555774268`, `confirm_B = 2026112704`. Seed `2026112703` remains CONSUMED.
2. **comp_seed missing beta1:** `comp_seed()` did not include `beta1_true`, causing positive-control
   variants (0.10/0.20/0.40) to share bootstrap streams. Fixed: `comp_seed` now takes `beta1_true`.
3. **Preregistration identity:** `source_content_hash_preregistration()` pointed to v1.3.0-AC11.
   Fixed: points to v1.4.0-AC11 (`AC11_PREREGISTRATION_V1_4_0_AC11.md`).
4. **Experiment Gate:** `ExperimentGate()` was created with no registry, no permitted data sources,
   `critic_signoff=None`, `critic_id=None`. Fixed: loads real Hypothesis Registry,
   `permitted_data_sources=["synthetic"]`, critic_id matched against approved reviews.
5. **HAC invalid-CI:** `hac_ci_from_stats()` used `(~np.isnan(se)) & (se > 0)`, allowing se=+Inf to
   pass and produce [-Inf,+Inf] intervals counted as covering. Fixed: finite beta, finite positive se,
   finite bounds, lo<=hi required; `_coverage_from_ci()` re-validates independently.
6. **Provenance:** Source hash was not compared against pinned release manifest. Fixed: fail-closed
   comparison against `AC11_SOURCE_MANIFEST_SHA256.json` before any worker starts.
7. **Multiple-testing metadata:** Gate passed `multiplicity_method="holm"` though the CI-coverage
   family does not automatically apply Holm-Bonferroni. Fixed: `multiplicity_method="none"`.

All changes vs v1.4.0-AC11 are enumerated in §17 with reason and normative status.

---

## 1. Governing constraints (all honored, read-only)

- Read-only on AA/AB/AC/remediation/audit staging; no source changes to historical code.
- No production changes; no deployment; no STOP-file changes; `Research Status = PAUSED` remains.
- No market data; synthetic-only RNG (NumPy SeedSequence hierarchy).
- No backtests, outcome tests, forward-return regressions.
- No Protected Holdout access; Phase G not accessed.
- No real/demo/paper orders; no API keys.
- Python built-in `hash()` prohibited for seed creation.
- Validation results NOT used to tune code or criteria (frozen validation).
- No confirmatory research without `can_run_confirmatory = ALLOW` + independent critic signoff APPROVED.
- Stop conditions: seed collision; source hash mismatch vs recorded manifest; stop file changed;
  PAUSED lifted; method returns NaN for >50% of replications on a DGP; crash without checkpoint.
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
| 7 | Bootstrap replicates | n_bootstrap = 2,000 |
| 8 | Subsampling block length | **b = floor(300^(1/3)) = 6** for n=300 |
| 9 | Block/bootstrap block length | **block_len = 11** for block_bootstrap, block_wild_bootstrap, stationary_bootstrap |
| 10 | Stationary bootstrap probability | **p = 1/11** (= 1/block_len) |
| 11 | CI levels | 90%, 95%, 99% |
| 12 | MC CI acceptance (fixed n_rep) | Empirical coverage ∈ [nominal − 1.96·√(nominal(1−nominal)/n_rep), nominal + 1.96·√(nominal(1−nominal)/n_rep)], evaluated at fixed n_rep = 10,000 |
| 13 | MC CI bands at n_rep=10,000 | 90%=[0.8941, 0.9059]; 95%=[0.9457, 0.9543]; 99%=[0.9880, 0.9920] |
| 14 | Seeds (AC-11) | dev=2026112701 (consumed, dev/cal only), cal=2026112702 (consumed, dev/cal only), **confirm_A=555774268 (NEW, fresh)**, **confirm_B=2026112704 (RESERVED, UNUSED)**. Seed `2026112703` (prior Series A) is CONSUMED; re-use prohibited. |
| 15 | Seed-collision rule | Any seed collision with existing seeds halts execution. Confirmatory seeds are not reused. |
| 16 | Size-validity gate | Method×DGP eligible for CI coverage only if size-valid (Type I error ∈ [0.0457, 0.0543]) |
| 17 | Method applicability | Per §3 method × DGP mapping and §5 classifications |
| 18 | AC-P9 | Regime-switching, descriptive only; coverage acceptance NOT gated on AC-P9 |
| 19 | Two validation series | Confirmatory A AND Confirmatory B both compute CI coverage — neither substitutes |
| 20 | Per-computation RNG seed | comp_seed(series_seed, dgp_id, method, beta1_true) = (series_seed × 1000003 + dtag × 1000 + mtag + btag) mod (2³¹ − 1), where btag = int(round(beta1_true × 1000)). Independent per (series, DGP, method, beta1). |
| 21 | Resume support | Checkpoint after each computation; fail-closed provenance validation |

---

## 3. CI construction procedures (FIXED)

Same as v1.4.0-AC11: studentized bootstrap-t CI (primary), HAC analytical CI (verification),
basic bootstrap CI and test-inversion CI (secondary). Sieve bootstrap NOT implemented.

Key fix (HAC invalid-CI): `hac_ci_from_stats()` requires finite beta, finite positive se,
finite lo/hi, and lo<=hi. `_coverage_from_ci()` re-validates independently of caller-supplied mask.

---

## 4. Reading B — AC-N12 and AC-P10 status (unchanged from v1.4.0-AC11)

**Reading B is adopted.** AC-N12 and AC-P10 are documented statistical limitations (blockers):
ALL METHODS SIZE_INVALID or METHOD_INAPPLICABLE. No CI coverage is computed for AC-N12/AC-P10.

---

## 5. Method applicability classifications (unchanged from v1.4.0-AC11)

SIZE_VALID / SIZE_INVALID / METHOD_INAPPLICABLE / INCONCLUSIVE. Subsampling family:
CANNOT BE MET at n=300 (documented blocker). AC-N12/AC-P10: all methods SIZE_INVALID /
METHOD_INAPPLICABLE (documented blocker).

---

## 6. Method × DGP × Estimand × Confidence Level Matrix

Same as v1.4.0-AC11 §6. AC-N12/AC-P10 excluded (Reading B). AC-P9 descriptive only.

---

## 7. Development, calibration, and confirmatory phases

| Phase | Purpose | Seeds | Can be used for accept/reject? |
|-------|---------|-------|--------------------------------|
| Development | Explore CI procedures | 2026112701 | No — exploratory only |
| Calibration | Confirm parameters | 2026112702 | No — parameters fixed BEFORE confirmatory |
| Confirmatory A | Final CI coverage check | **555774268 (NEW, fresh)** | **Yes** |
| Confirmatory B | Independent confirmation | **2026112704 (RESERVED)** | **Yes** |

---

## 8. Coverage estimand and invalid replication handling

Coverage = covered / total (invalid counted as non-covered). Invalid CIs never excluded
from denominator. Method returns NaN for >50% of replications → stop condition.

---

## 9. Monte Carlo confidence intervals at fixed n_rep

Same fixed bands as v1.4.0-AC11 §9 (n_rep=10,000).

---

## 10. Multiple-testing policy

Formalized in `AC11_MULTIPLE_TESTING_POLICY.md`. Open decisions carried to
`AC11_MULTIPLE_TESTING_OPEN_DECISION.md`. The Gate passes `multiplicity_method="none"`
(Holm-Bonferroni is NOT automatically applied to the CI-coverage family).

---

## 11. Seed policy and independence of Series A / B

Same as v1.4.0-AC11 §11, with updated seeds: confirm_A=555774268 (NEW), confirm_B=2026112704
(RESERVED). comp_seed includes beta1_true so positive-control effect-size variants get
distinct bootstrap streams.

---

## 12. Checkpoint / resume and provenance

Same as v1.4.0-AC11 §13. Additionally: runtime provenance verifies actual source SHA-256
against pinned `AC11_SOURCE_MANIFEST_SHA256.json` before any worker starts (fail-closed).

---

## 13. SHA-256 fixation (preregistration and code)

This DRAFT is NOT FROZEN. SHA-256 will be computed when the document is approved and frozen.
The code SHA-256 manifest (`code\SHA256_MANIFEST.json`) matches the actual RC1 source files.

---

## 14. Independent reproduction rules

Same as v1.4.0-AC11 §15.

---

## 15. Conditions: PASS, FAIL, BLOCKED, COMPLETED

Same as v1.4.0-AC11 §16.

---

## 16. Governance and critic preconditions (before confirmatory)

| Precondition | Required | Status (this DRAFT) |
|--------------|----------|---------------------|
| Independent critic signoff = APPROVED | Yes | PENDING (external critic) |
| Research Status lifted from PAUSED | Yes | NOT DONE |
| `can_run_confirmatory = ALLOW` | Yes | NOT DONE |
| Preregistration FROZEN + SHA-256 recorded | Yes | NOT DONE (this is DRAFT) |
| Canonical code designated | Yes | RC1 designated (DRAFT) |
| Seed allocation resolved | Yes | DONE (555774268 A / 2026112704 B) |

---

## 17. Changes vs v1.4.0-AC11 (RC2) — transparent changelog

| Element | v1.4.0-AC11 (RC2) | v1.4.1-RC1-DRAFT | Reason | Normative status |
|---------|-------------------|-------------------|--------|------------------|
| confirm_A seed | 2026112703 (CONSUMED) | **555774268 (NEW, fresh)** | Critic: old seed physically used | Remediation — OWNER DECISION |
| confirm_B seed | 2026112704 | 2026112704 (unchanged) | Reserved, unused | No change |
| comp_seed signature | (series_seed, dgp_id, method) | **(series_seed, dgp_id, method, beta1_true)** | Positive-control beta1 variants shared streams | Remediation — bug fix |
| Preregistration path | v1.3.0-AC11 (wrong) | **v1.4.0-AC11** | Identity mismatch | Remediation — bug fix |
| Experiment Gate registry | None (ExperimentGate()) | **Real Hypothesis Registry** | No real registration/critic check | Remediation — bug fix |
| Gate permitted_data_sources | [] (empty) | **["synthetic"]** | No source authorization | Remediation — bug fix |
| Gate critic_id matching | Not checked | **critic_id matched vs approved reviews** | Wrong critic_id would pass | Remediation — bug fix |
| HAC validity mask | (~isnan(se)) & (se > 0) | **finite beta, finite se>0, finite bounds, lo<=hi** | se=+Inf produced covering [-Inf,+Inf] | Remediation — bug fix |
| _coverage_from_ci re-validation | None | **Independent re-validation of bounds** | Upstream defects could bypass | Remediation — bug fix |
| Provenance vs pinned manifest | Not checked | **Fail-closed comparison** | Code changes undetected | Remediation — bug fix |
| multiplicity_method | "holm" | **"none"** | Holm not auto-applied to CI-coverage family | Policy alignment — see open decision |
| Code version | v1.3.0-AC11-rc1 / parallel-rc1 | **v1.4.1-rc1** | New release candidate | Versioning |
| Status | FROZEN | **DRAFT** | Not yet independently re-approved | Not frozen |

---

## 18. Versioning

| Document | Version | Status |
|----------|---------|--------|
| Base preregistration | v1.1.0-FIXED | FIXED, unchanged |
| AC-11 preregistration (superseded) | v1.3.0-AC11 | FIXED, superseded |
| AC-11 preregistration (superseded) | v1.4.0-AC11 | FROZEN |
| AC-11 preregistration (this document) | v1.4.1-RC1-DRAFT | **DRAFT — NOT FROZEN** |

---

## 19. Prohibited actions

Same as v1.4.0-AC11 §19. Additionally: no calling this DRAFT "FROZEN"; no confirmatory
execution until this DRAFT is independently reviewed, approved, frozen, and SHA-256 recorded.

*End of preregistration DRAFT v1.4.1-RC1. This document does not authorize confirmatory execution.*
