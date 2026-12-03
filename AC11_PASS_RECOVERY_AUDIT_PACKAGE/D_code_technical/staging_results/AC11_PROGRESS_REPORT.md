# AC-11 PROGRESS REPORT — HYBRID 3.0

**Project:** HYBRID 3.0 — Phase AC Statistical Remediation & Positive Edge Detection Validation  
**Version:** v1.1.1-AC11 (SHA-256: 635182FC…)  
**Date:** 27.11.2026  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED  

---

## 0. Executive Summary

AC-11 remediation is in execution phase. v1.1.1-AC11 preregistration FIXED with SHA-256 recorded. Studentized bootstrap-t CI implemented and replacing the failed percentile method. Confirmatory CI-only validation IN PROGRESS (PID 12104, started 2026-11-27T14:21:38Z).

**Key change:** CI construction changed from percentile to studentized bootstrap-t per v1.1.1-AC11 §3. Development testing confirmed substantial calibration improvement over percentile CI.

---

## 1. Milestones Completed

| Milestone | Status | Details |
|-----------|--------|---------|
| Preregistration v1.1.1-AC11 drafted | ✅ FIXED | SHA-256: 635182FC87CA4A3ED37D9CD2595945FBA0CAFBBCDB5E16F89247AEBC16896679 |
| Preregistration SHA-256 fixed | ✅ | Before any confirmatory calculations |
| Studentized bootstrap-t CI implemented | ✅ | stats_ac_ci.py SHA-256: 84378AF7… |
| Basic bootstrap CI implemented | ✅ | stats_ac_ci.py |
| Test-inversion CI implemented | ✅ | stats_ac_ci.py |
| Correct DWB studentized CI (v2 fix) | ✅ | Fixed centering bug from v1 |
| Memory-efficient s2_b computation | ✅ | Avoids OOM on large n_rep |
| Subsampling centered t-statistics | ✅ | Fixed from uncentered β_sub/se_sub |
| Development testing (seed 2026112701) | ✅ | n_rep=10,000 on AC-N1, AC-N2, AC-N4, AC-N6, AC-N8, AC-N12 |
| Calibration summary | ✅ | Results/AC11_DEV_CAL_SUMMARY.md |
| Confirmatory validation launched | ✅ | PID 12104, seeds 2026112703/2026112704 |
| SHA-256 manifest updated | ✅ | manifests/SHA256_MANIFEST.json |
| Final document templates | ✅ | All 6 final documents created |

---

## 2. Confirmatory Validation Status (in progress)

**Process:** PID 12104, started 2026-11-27T14:21:38Z  
**Series A:** seed 2026112703 (304 computations: 243 bootstrap/wild/subsampling + 61 HAC)  
**Series B:** seed 2026112704 (queued after A completes)  
**Checkpointing:** ✅ Results saved after each computation  
**Batch size:** 10 (reduced from 25 for Mammen memory safety)

### 2.1 Series A Progress (as of last log check)

| Computation | DGP | Method | Coverage (95%) | Result |
|-------------|-----|--------|----------------|--------|
| 1/304 | AC-N1 | block_bootstrap_studentized | 0.9498 (3/3) | ✅ PASS |
| 2/304 | AC-N1 | stationary_bootstrap_studentized | 0.9501 (3/3) | ✅ PASS |
| 3/304 | AC-N1 | wild_bootstrap_studentized_rademacher | 0.9477 (2/3) | ⚠️ PARTIAL |
| 4/304 | AC-N1 | wild_bootstrap_studentized_mammen | 0.9483 (2/3) | ⚠️ PARTIAL |
| 5/304 | AC-N1 | DWB_studentized_rademacher | 0.9477 (2/3) | ⚠️ PARTIAL |
| 6/304 | AC-N1 | DWB_studentized_mammen | 0.9483 (2/3) | ⚠️ PARTIAL |
| 7/304 | AC-N1 | block_wild_rademacher | 0.9510 (3/3) | ✅ PASS |
| 8/304 | AC-N1 | block_wild_mammen | 0.9493 (2/3) | ⚠️ PARTIAL |
| 9/304 | AC-N1 | subsampling_studentized | 0.9553 (0/3) | ❌ FAIL |
| 10/304 | AC-N1 | hac_fixed_lag | 0.9449 (0/3) | ❌ FAIL |
| 11/304 | AC-N1 | hac_andrews | 0.9484 (1/3) | ⚠️ PARTIAL |
| 12/304 | AC-N2 | DWB_rademacher | 0.9477 (3/3) | ✅ PASS |
| 13/304 | AC-N2 | DWB_mammen | 0.9473 (2/3) | ⚠️ PARTIAL |
| 14/304 | AC-N2 | block_wild_rademacher | 0.9506 (3/3) | ✅ PASS |
| 15/304 | AC-N2 | block_wild_mammen | 0.9510 (3/3) | ✅ PASS |
| 16/304 | AC-N2 | subsampling_studentized | 0.9512 (2/3) | ⚠️ PARTIAL |
| 17/304 | AC-N2 | hac_prewhiten | 0.9995 (0/3) | ❌ FAIL |
| 18/304 | AC-N3 | DWB_rademacher | 0.9429 (0/3) | ❌ FAIL |
| 19/304 | AC-N3 | DWB_mammen | 0.9417 (0/3) | ❌ FAIL |

### 2.2 Key Observations

1. **Studentized bootstrap-t substantially improves over percentile:** Block bootstrap on AC-N1 went from 0/3 pass (percentile) to 3/3 pass (studentized).
2. **99% confidence level is most challenging:** Most PARTIAL results are 2/3 pass with 99% failing.
3. **Seed sensitivity confirmed:** Block_wild rademacher on AC-N1 was PARTIAL with dev seed, PASS with confirmatory seed.
4. **Subsampling remains problematic:** FAIL on AC-N1, PARTIAL on AC-N2 (b=7).
5. **HAC prewhiten over-conservative:** 0.9995 on AC-N2.

---

## 3. Estimated Completion Time

- Rate: ~5 min/computation (bootstrap/wild-bootstrap), ~0.5s/computation (HAC)
- Series A: ~243 bootstrap computations × 5 min ≈ 20 hours + ~61 HAC × 0.5s ≈ negligible
- Series A total: ~20 hours
- Series B: ~20 hours
- **Total estimated: ~40 hours**
- Expected completion: ~28.11.2026

---

## 4. Documents Status

| Document | Location | Status |
|----------|----------|--------|
| Preregistration v1.1.1-AC11 | `AC11_PREREGISTRATION_V1_1_1_AC11.md` | ✅ FIXED |
| Development & Calibration Summary | `results/AC11_DEV_CAL_SUMMARY.md` | ✅ Complete |
| SHA-256 Manifest | `manifests/SHA256_MANIFEST.json` | ✅ Updated |
| SHA-256 Results Manifest | `SHA256_MANIFEST_RESULTS.md` | ⬜ Pending results |
| Final Method × DGP Matrix | `AC11_FINAL_METHOD_DGP_MATRIX.md` | ⬜ Template created |
| Final Confirmatory Results | `AC11_FINAL_CONFIRMATORY_RESULTS.md` | ⬜ Template created |
| Final Self-Audit | `AC11_FINAL_SELF_AUDIT.md` | ⬜ Template created |
| Final Acceptance | `AC11_FINAL_ACCEPTANCE.md` | ⬜ Template created |
| Phase AC Final Acceptance | `AC_FINAL_ACCEPTANCE.md` | ✅ Updated |
| AF Owner Review Package | `AF_PACKAGE_README.md` | ✅ Updated |

---

## 5. Stop Conditions (All Preserved)

| Condition | Status |
|-----------|--------|
| autonomous_stop.txt = STOP | ✅ Preserved |
| data_acquisition_stop.txt = STOP | ✅ Preserved |
| Research Status = PAUSED | ✅ Preserved |
| No production changes | ✅ |
| No market data | ✅ Synthetic-only |
| No backtests/orders | ✅ Not performed |
| Protected Holdout closed | ✅ Not accessed |

---

## 6. Next Steps (after Series A completes)

1. Review Series A results for all 304 computations
2. Run Series B (seed 2026112704) for independent confirmation
3. Compare Series A vs B for consistency
4. Fill in AC11_FINAL_METHOD_DGP_MATRIX.md with actual results
5. Complete AC11_FINAL_CONFIRMATORY_RESULTS.md
6. Complete AC11_FINAL_SELF_AUDIT.md
7. Complete AC11_FINAL_ACCEPTANCE.md
8. Complete AC_FINAL_ACCEPTANCE.md
9. Complete AF_PACKAGE_README.md
10. Compute SHA-256 of all result files
11. Set READY_FOR_AF_OWNER_REVIEW if AC-11 COMPLETED

---

## 7. Seed Manifest

| Seed | Value | Purpose |
|------|-------|---------|
| ac11_dev_seed | 2026112701 | Development (exploratory only) |
| ac11_cal_seed | 2026112702 | Calibration (parameters fixed) |
| ac11_confirm_A | 2026112703 | Confirmatory Series A (IN PROGRESS) |
| ac11_confirm_B | 2026112704 | Confirmatory Series B (QUEUED) |

---

*End of progress report. Confirmatory validation running in background (PID 12104).*
