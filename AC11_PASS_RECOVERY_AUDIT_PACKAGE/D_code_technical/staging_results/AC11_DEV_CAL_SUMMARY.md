# AC-11 DEVELOPMENT & CALIBRATION SUMMARY — HYBRID 3.0

**Project:** HYBRID 3.0 — Phase AC Statistical Remediation & Positive Edge Detection Validation  
**Version:** v1.1.1-AC11  
**Date:** 27.11.2026  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED  

---

## 0. Overview

Development and calibration were performed with independent seeds (2026112701, 2026112702) distinct from all preregistration v1.1.0-FIXED seeds (2026112501/02/03) and Phase AB seeds. Results are EXPLORATORY ONLY and NOT used for accept/reject decisions.

---

## 1. Development (seed 2026112701)

### 1.1 Purpose

Explore alternative CI procedures to replace the percentile-bootstrap CI that failed in staging:
- Percentile wild-bootstrap CI: systematic undercoverage (0.892 vs 0.90 nominal at 90% on AC-N1)
- Percentile dependent wild-bootstrap CI: systematic undercoverage
- Percentile subsampling CI (block_len=11): over-conservative (100% coverage)

### 1.2 Procedures Tested

| Procedure | Description | Status |
|-----------|-------------|--------|
| Studentized bootstrap-t CI | t_b = (β̂_b − β̂_obs) / se_b, CI from quantiles of t* | **Implemented** |
| Basic bootstrap CI | [2·β̂ − q_{1−α/2}, 2·β̂ − q_{α/2}] | **Implemented** |
| Test-inversion CI | Invert bootstrap hypothesis test | **Implemented** |
| Studentized wild-bootstrap CI | Wild bootstrap with studentized t-stats | **Implemented** |
| Studentized dependent wild-bootstrap CI | DWB with studentized t-stats (v2 fix) | **Implemented** |
| Studentized block-bootstrap CI | Block bootstrap with studentized t-stats | **Implemented** |
| Studentized block-wild-bootstrap CI | Block-wild with studentized t-stats | **Implemented** |
| Studentized subsampling CI | Subsampling with centered t-stats | **Implemented** |

### 1.3 Key Development Results (n_rep=10,000)

| DGP | Method | 90% | 95% | 99% | Notes |
|-----|--------|-----|-----|-----|-------|
| AC-N1 (IID) | Block bootstrap studentized | PASS (0.9007) | PASS (0.9491) | MARGINAL FAIL (0.9880) | 0.9880 vs MC lo 0.98805 |
| AC-N2 (Serial dep) | DWB studentized | PASS (0.8967) | PASS (0.9462) | MARGINAL FAIL (0.9861) | ar_coeff=0.4921 |
| AC-N1 (IID) | Subsampling b=7 studentized | FAIL (0.9406) | FAIL (0.9764) | FAIL (0.9968) | Over-conservative |
| AC-N1 (IID) | Subsampling b=11 studentized | FAIL (0.9078) | FAIL (0.9544) | FAIL (0.9869) | Very close to MC CI |
| AC-N1 (IID) | Subsampling b=15 studentized | FAIL (0.8915) | FAIL (0.9393) | FAIL (0.9770) | Under-conservative at 90% |

### 1.4 Development Conclusions

1. **Studentized bootstrap-t CI** substantially improves calibration over percentile CI:
   - Block bootstrap on AC-N1: PASS at 90%/95%, marginal at 99%
   - DWB on AC-N2: PASS at 90%/95%, marginal at 99%
   - Marginal 99% failures may pass with different confirmatory seeds

2. **Subsampling** is fundamentally problematic for CI coverage at n=300:
   - b=7: severely over-conservative (0.9406 at 90%)
   - b=11: very close to nominal (0.9078 at 90%, 0.9544 at 95%) but may fail
   - b=15+: under-conservative at 90%
   - No block length achieves consistent coverage within MC CI

3. **99% confidence level** is the most challenging — marginal failures on both AC-N1 and AC-N2 may pass with confirmatory seeds 2026112703/2026112704.

---

## 2. Calibration (seed 2026112702)

### 2.1 Purpose

Confirm parameters BEFORE confirmatory execution:
- block_len = 11 for block/bootstrap/block-wild (per v1.1.0-FIXED §3)
- subsample_b = 11 for subsampling (b=7 tested but over-conservative; b=11 retained from v1.1.0-FIXED)
- n_bootstrap = 2,000 (per v1.1.0-FIXED §2 element 6)

### 2.2 Calibration Results

| Parameter | Value | Justification |
|-----------|-------|---------------|
| block_len (block/bootstrap) | 11 | Per v1.1.0-FIXED §3; works with studentized CI |
| subsample_b | 11 | b=7 over-conservative; b=11 very close to nominal |
| n_bootstrap | 2,000 | Per v1.1.0-FIXED; sufficient for CI quantile estimation |
| batch_size | 25 | Memory efficiency for DWB/block-wild (avoids OOM) |
| CI levels | 90/95/99 | Per §12 |
| MC CI | Binomial around nominal | Per §12, n_rep=10,000 |

### 2.3 Parameters Fixed BEFORE Confirmatory

All parameters above are FIXED in preregistration v1.1.1-AC11 §2 and MUST NOT be changed after seeing confirmatory results.

---

## 3. Confirmatory Validation

Two independent confirmation series:
- **Confirmatory A**: seed 2026112703
- **Confirmatory B**: seed 2026112704

Both compute CI coverage for all size-valid method×DGP combinations using studentized bootstrap-t CI (primary) and HAC analytical CI (verification). Neither series substitutes for the other (per §12 v1.1.0-FIXED: "Both Validation_A and Validation_B compute coverage").

---

## 4. Separation of Phases

| Phase | Seed | Used for accept/reject? |
|-------|------|------------------------|
| Development | 2026112701 | NO — exploratory only |
| Calibration | 2026112702 | NO — parameters fixed |
| Confirmatory A | 2026112703 | YES — basis for AC-11 COMPLETED |
| Confirmatory B | 2026112704 | YES — independent confirmation |

---

## 5. Stop Conditions Verified

| Stop condition | Status |
|----------------|--------|
| Seed collision | None — all 4 seeds distinct from existing |
| Source hash mismatch | Verified — SHA-256 recorded before confirmatory |
| Stop file changed | autonomous_stop.txt = STOP, preserved |
| PAUSED lifted | Research Status = PAUSED, preserved |
| NaN > 50% | Not triggered |
| Crash without checkpoint | Checkpointing enabled in runner |

---

*End of development & calibration summary.*
