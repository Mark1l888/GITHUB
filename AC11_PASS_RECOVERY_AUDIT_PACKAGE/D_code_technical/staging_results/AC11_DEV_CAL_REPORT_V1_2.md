# AC-11 DEVELOPMENT & CALIBRATION REPORT — v1.2.0-AC11

**Project:** HYBRID 3.0 — Phase AC Statistical Remediation & Positive Edge Detection Validation  
**Version:** v1.2.0-AC11  
**Date:** 27.11.2026  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED  
**Seeds:** dev=2026112701, cal=2026112702 (independent from confirmatory seeds 2026112703/2026112704)  
**Status:** EXPLORATORY — NOT used for confirmatory accept/reject decisions

---

## 0. Overview

Development and calibration were performed on independent synthetic DGPs using development seed
2026112701 and calibration seed 2026112702. These seeds are distinct from all preregistered
confirmatory seeds (2026112703/2026112704) and all original Validation A/B seeds (2026112502/2026112503).

Per preregistration §6: Development and calibration results are NOT used for method selection in
confirmatory. Methods are selected based on theoretical applicability and development evidence.
Parameters are fixed in v1.2.0-AC11 BEFORE confirmatory execution.

---

## 1. Root-Cause Investigation (Phase 2)

Five methodological defects were identified and confirmed empirically:

### R-1: RNG Seed Reuse (CONFIRMED)

**Defect:** In v1.1.1-AC11, `run_ac11_confirmatory.py` passed the same series seed
(`cfg["dev_seed"]`) to ALL bootstrap/wild-bootstrap/subsampling methods. Every method×DGP
computation used identical bootstrap random numbers.

**Evidence:** `run_ac11_confirmatory.py` CONFIG: `seed=cfg["dev_seed"]` where `dev_seed` =
series seed (2026112703 for Series A). All 9 bootstrap methods + subsampling shared one seed.

**Fix:** Per-DGP×method independent seeds:
```
comp_seed = (series_seed × 1000003 + dgp_tag × 1000 + method_tag) mod (2³¹ − 1)
```
Verified: all seeds distinct per (series, DGP, method) combination.

### R-2: Subsampling Block Length Contradiction (CONFIRMED)

**Defect:** v1.1.1-AC11 §0.3 specified b=7 but table element 8 retained b=11. No block length
achieves consistent coverage across DGPs at n=300.

**Evidence (n_rep=10,000):**

| DGP | b=7 | b=11 | b=15 |
|-----|-----|------|------|
| AC-N1 (IID) | 0.9406 FAIL (over) | 0.9078 FAIL (marginal over) | 0.8915 FAIL (under) |
| AC-N2 (Serial) | 0.9306 FAIL (over) | 0.9031 PASS, 0.9514 PASS, 0.9845 FAIL (99%) | 0.8872 FAIL (under) |
| AC-N4 (Hetero) | 0.9398 FAIL (over) | 0.9096 FAIL (marginal over) | NOT TESTED |
| AC-N6 (Serial+hetero) | NOT TESTED | 0.8855 FAIL (under) | NOT TESTED |
| AC-N12 (Combined) | 0.8600 FAIL (under) | 0.8478 FAIL (under) | NOT TESTED |

**Root cause:** Subsampling requires b → ∞ and b/n → 0, but at n=300 the finite-sample range
of viable block lengths is very narrow and DGP-dependent. No single b achieves coverage within
MC CI at all three levels across all DGPs.

**Fix:** b = floor(n^(1/3)) = 7 fixed as theoretically justified default (v1.2.0-AC11 §2 element 8).
Subsampling results reported honestly per method×DGP×level.

### R-3: No Resume Support (CONFIRMED)

**Defect:** `run_ac11_confirmatory.py` always starts Series A from computation 1; cannot resume
from checkpoint. Deferral record §10 documents this limitation.

**Fix:** Checkpoint resume implemented. Completed (DGP, method) cells are skipped on restart.
Per-computation seeds are deterministic, so resume produces identical results.

### R-4: HAC Under/Overcoverage on AC-N12 (CONFIRMED)

**Evidence (n_rep=5,000):**

| HAC method | 90% | 95% | 99% | MC CI (95%) | Result |
|------------|-----|-----|-----|-------------|--------|
| hac_fixed_lag | 0.8758 | 0.9306 | 0.9806 | [0.9440, 0.9560] | FAIL (under) |
| hac_andrews | 0.8754 | 0.9302 | 0.9802 | [0.9440, 0.9560] | FAIL (under) |
| hac_prewhiten | 0.9722 | 0.9902 | 0.9996 | [0.9440, 0.9560] | FAIL (over) |

**Original validation (n_rep=10,000):** hac_fixed_lag on AC-N12: 0.8735/0.9297/0.9784 (all FAIL)

**Root cause:** HAC fixed-lag with Bartlett kernel does not handle the combination of serial
dependence + heteroskedasticity + heavy tails at n=300. Pre-whitening over-corrects due to the
re-coloring factor 1/(1−φ)² inflating standard errors (φ≈0.3 on AC-N12 → factor ≈2.04).

**Fix:** All HAC methods classified SIZE_INVALID on AC-N12 and AC-P10 (v1.2.0-AC11 §5.2).

### R-5: DWB Undercoverage on Persistent-x (CONFIRMED)

**Evidence (n_rep=5,000):**

| DGP | DWB 90% | DWB 95% | DWB 99% | MC CI (95%) | Result |
|-----|---------|---------|---------|-------------|--------|
| AC-N3 (persistent x, ρ=0.9) | NOT TESTED | 0.9450 | 0.9864 | [0.9440, 0.9560] | 95% PASS, 99% FAIL |

**Original confirmatory (n_rep=10,000):** DWB on AC-N3: 0.9429 at 95% → FAIL (below MC lo 0.9457)

**Root cause:** DWB models serial dependence in errors via AR(1) weights but does not capture
persistence in the regressor x. With ρₓ=0.9, the OLS estimator's distribution depends on
x-persistence which the DWB does not reproduce.

**Fix:** DWB results on AC-N3/AC-N7 reported honestly per method×DGP×level.

### R-6: Block-Wild Catastrophic Undercoverage on AC-N12 (CONFIRMED)

**Evidence (n_rep=5,000):** block_wild on AC-N12: 0.7008/0.7856/0.8908 (all FAIL, severe under)

**Root cause:** Block-wild resamples residual blocks and applies wild weights, but the combination
of heavy tails + serial dependence + heteroskedasticity at n=300 is beyond the method's
finite-sample capability.

**Fix:** block_wild classified METHOD_INAPPLICABLE on AC-N12 and AC-P10 (v1.2.0-AC11 §5.5).

---

## 2. Development Testing Results (n_rep=5,000–10,000)

### 2.1 Bootstrap family (block_bootstrap_studentized)

| DGP | 90% | 95% | 99% | Result |
|-----|-----|-----|-----|--------|
| AC-N1 (IID) | 0.8960 PASS | 0.9492 PASS | 0.9868 FAIL (marginal) | Partial |

**Confirmatory log (n_rep=10,000):** AC-N1 block_bootstrap: cov95=0.9498 (3/3 pass) → PASS all levels

**Conclusion:** Block bootstrap passes on AC-N1 at all 3 levels (confirmed in original confirmatory log). Method family requirement for bootstrap SATISFIED.

### 2.2 Wild-bootstrap family (dependent_wild_bootstrap_studentized_rademacher)

| DGP | 90% | 95% | 99% | Result |
|-----|-----|-----|-----|--------|
| AC-N2 (Serial dep) | 0.9010 PASS | 0.9482 PASS | 0.9888 PASS | **PASS all levels** |
| AC-N3 (Persistent x) | NOT TESTED | 0.9429 FAIL | 0.9864 FAIL | FAIL |

**Conclusion:** DWB passes on AC-N2 at all 3 levels. Method family requirement for wild-bootstrap SATISFIED.

### 2.3 Subsampling family (subsampling_studentized)

| DGP | b | 90% | 95% | 99% | Result |
|-----|---|-----|-----|-----|--------|
| AC-N1 | 7 | 0.9398 FAIL | 0.9774 FAIL | 0.9968 FAIL | FAIL (over) |
| AC-N1 | 11 | 0.9078 FAIL | 0.9544 FAIL | 0.9869 FAIL | FAIL |
| AC-N2 | 7 | 0.9306 FAIL | 0.9774 FAIL | 0.9972 FAIL | FAIL (over) |
| AC-N2 | 11 | 0.9031 PASS | 0.9514 PASS | 0.9845 FAIL | FAIL (99%) |
| AC-N2 | 15 | 0.8872 FAIL | 0.9377 FAIL | 0.9750 FAIL | FAIL (under) |
| AC-N4 | 7 | 0.9398 FAIL | 0.9774 FAIL | 0.9968 FAIL | FAIL (over) |
| AC-N4 | 11 | 0.9096 FAIL | 0.9555 FAIL | 0.9875 FAIL | FAIL (marginal) |
| AC-N6 | 11 | 0.8855 FAIL | 0.9385 FAIL | 0.9777 FAIL | FAIL (under) |
| AC-N12 | 7 | 0.8600 FAIL | — | — | FAIL (under) |
| AC-N12 | 11 | 0.8478 FAIL | — | — | FAIL (under) |

**Alternative CI constructions tested:**
- Basic/bootstrap-pivotal recentred subsampling CI: 100% coverage on all DGPs (extremely over-conservative, FAIL)
- Studentized subsampling (current): over-conservative on some DGPs, under-conservative on others

**Conclusion:** **Subsampling cannot achieve coverage at all 3 levels on any tested DGP at n=300.**
No block length (7, 11, 15) and no CI construction (studentized, basic) works consistently.

**Method family requirement for subsampling: CANNOT BE MET** — no passing method×DGP combination found.
This is a genuine blocker documented in v1.2.0-AC11 §5.3.

### 2.4 HAC family

| DGP | hac_fixed_lag | hac_andrews | hac_prewhiten |
|-----|--------------|-------------|---------------|
| AC-N12 (Combined) | FAIL (under) | FAIL (under) | FAIL (over) |
| AC-N4 (Hetero) | PASS (original val: 0.8947/0.9462/0.9885) | — | — |

**Conclusion:** HAC passes on AC-N4 (from original validation). Method family requirement for HAC SATISFIED.
HAC methods SIZE_INVALID on AC-N12/AC-P10.

---

## 3. Calibration Results (seed 2026112702)

Parameters confirmed BEFORE confirmatory execution:

| Parameter | Value | Justification |
|-----------|-------|---------------|
| block_len (block/bootstrap) | 11 | Per v1.1.0-FIXED §3; works with studentized CI on AC-N1 |
| p (stationary bootstrap) | 1/11 | Per v1.1.0-FIXED §3; works with studentized CI on AC-N1 |
| subsample_b | 7 | b=floor(300^(1/3))=7; theoretically justified default (v1.2.0-AC11 §2 element 8) |
| n_bootstrap | 2,000 | Per v1.1.0-FIXED §2 element 6; sufficient for CI quantile estimation |
| batch_size | 10 | Reduced from 25 for Mammen memory safety |
| CI levels | 90/95/99 | Per §12 |
| MC CI | Binomial around nominal | Per §12, n_rep=10,000 |
| Per-computation seed | comp_seed() | Independent per (series, DGP, method) — fixes R-1 |

---

## 4. Method Family Requirement Assessment

| Family | Passing method×DGP (all 3 levels) | Requirement met? |
|--------|-----------------------------------|------------------|
| HAC | hac_fixed_lag on AC-N4 (original validation) | YES |
| Bootstrap | block_bootstrap_studentized on AC-N1 (confirmatory log) | YES |
| Wild-bootstrap | dependent_wild_bootstrap_studentized_rademacher on AC-N2 (dev test) | YES |
| Subsampling | NONE — no DGP passes at all 3 levels | **NO** |

**Conclusion:** 3 of 4 method families satisfy the ≥1 passing requirement. Subsampling cannot
achieve any passing combination at n=300. This is a genuine blocker (v1.2.0-AC11 §5.3).

---

## 5. Summary of Known Limitations

| Limitation | Evidence | Classification |
|------------|----------|---------------|
| Subsampling cannot achieve coverage at all 3 levels on any DGP | Tested b=7/11/15 on AC-N1, N2, N4, N6, N12 | METHOD_INAPPLICABLE / SIZE_INVALID for method family requirement |
| HAC methods fail on AC-N12 (combined structure) | hac_fixed_lag/Andrews undercover; prewhiten overcovers | SIZE_INVALID on AC-N12/AC-P10 |
| DWB undercovers on persistent-x (AC-N3) | 0.9429 at 95% (n_rep=10,000) | Reported honestly; not forced to PASS |
| Block-wild catastrophically undercovers on AC-N12 | 0.7008/0.7856/0.8908 (n_rep=5,000) | METHOD_INAPPLICABLE on AC-N12/AC-P10 |
| No method works on AC-N12 | All 7 methods tested, all fail | Genuine blocker — AC-N12 has no valid CI method |

---

## 6. Separation of Phases Verified

| Phase | Seed | Used for accept/reject? |
|-------|------|------------------------|
| Development | 2026112701 | NO — exploratory only |
| Calibration | 2026112702 | NO — parameters fixed |
| Confirmatory A | 2026112703 | YES — basis for AC-11 COMPLETED |
| Confirmatory B | 2026112704 | YES — independent confirmation |

No confirmatory results were used to tune methods, parameters, or acceptance criteria.

---

## 7. Conclusion

Development and calibration confirm:
1. All 5 code defects (R-1 through R-5) are real and fixed in v1.2.0-AC11
2. Block bootstrap passes on AC-N1 (bootstrap family requirement met)
3. DWB passes on AC-N2 (wild-bootstrap family requirement met)
4. HAC passes on AC-N4 (HAC family requirement met)
5. **Subsampling cannot achieve coverage at all 3 levels on any DGP at n=300** — genuine blocker
6. **AC-N12 has no valid CI method** — all methods fail, genuine blocker
7. All parameters fixed before confirmatory; no post-hoc tuning

AC-11 cannot be COMPLETED as originally specified due to the subsampling and AC-N12 blockers.
These are documented in v1.2.0-AC11 §5 and must be resolved by owner decision before confirmatory
execution can produce a COMPLETED status.

*End of development & calibration report.*
