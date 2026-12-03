# REPRODUCIBILITY MATRIX — AC-11 CI Coverage Results

**Package:** `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\`  
**Generated:** 2026-12-03  
**Basis:** Preregistration v1.4.0-AC11 §2, §16

---

## 0. Legend

| Status | Meaning |
|--------|---------|
| **COMPUTED** | Result was calculated and stored in primary artifact |
| **PASS** | Coverage within MC CI acceptance band at all three levels |
| **FAIL** | Coverage outside MC CI acceptance band at one or more levels |
| **NOT COMPUTED** | CI coverage was never calculated for this method×DGP |
| **NOT CREDITABLE** | Result exists but cannot be credited under v1.4.0-AC11 (wrong b, wrong seed, wrong code version) |
| **METHOD INAPPLICABLE** | Method assumptions violated for this DGP structure (per §3.7) |

**MC CI acceptance bands (§2 эл.13, n_rep = 10 000):**
- 90%: [0.8941, 0.9059] (exact: [0.89412, 0.90588])
- 95%: [0.9457, 0.9543] (exact: [0.94570, 0.95430])
- 99%: [0.9880, 0.9920] (exact: [0.98800, 0.99200])

---

## 1. Validation A (seed 2026112502) — Type I Error, Power, Multiple Testing

**Primary files:** `C_statistical_evidence/validation_A/` (48 files including all 42 per-DGP JSON)  
**Aggregate:** `aggregate_negative.json`, `aggregate_positive.json`  
**Multiple testing:** `multiple_testing_negative.json`, `multiple_testing_positive.json`  
**Manifest:** `manifest.json`  
**Status:** VERIFIED_VALID — all 42 per-DGP files present, clean-room reproduction 128/128 matched

| Result category | Count | Status | Primary evidence |
|-----------------|-------|--------|------------------|
| Type I error (12 null DGPs) | 12 | COMPUTED | per-DGP JSON files |
| Power (10 positive DGPs × 3 effects) | 30 | COMPUTED | per-DGP JSON files |
| Multiple testing | 2 files | COMPUTED | multiple_testing_*.json |
| CI coverage: hac_fixed_lag (all 42 DGPs) | 42 | COMPUTED but FAIL on most | ci_coverage section in per-DGP JSON |
| CI coverage: bootstrap/wild/bootstrap/subsampling | 0 | NOT COMPUTED | Never in original validation |

**hac_fixed_lag CI coverage on null DGPs (Validation A):**
| DGP | 90% | 95% | 99% | Overall | Source |
|-----|-----|-----|-----|---------|--------|
| AC-N1 | 0.8899 FAIL | 0.9424 FAIL | 0.9876 FAIL | FAIL | dgp_AC-N1.json |
| AC-N2 | 0.8952 PASS | 0.9426 FAIL | 0.9855 FAIL | FAIL | dgp_AC-N2.json |
| AC-N3 | 0.8801 FAIL | 0.9350 FAIL | 0.9855 FAIL | FAIL | dgp_AC-N3.json |
| AC-N4 | 0.8947 PASS | 0.9462 PASS | 0.9885 PASS | **PASS** | dgp_AC-N4.json |
| AC-N5 | 0.8874 FAIL | 0.9385 FAIL | 0.9865 FAIL | FAIL | dgp_AC-N5.json |
| AC-N6 | 0.8917 FAIL | 0.9383 FAIL | 0.9842 FAIL | FAIL | dgp_AC-N6.json |
| AC-N7 | 0.8791 FAIL | 0.9358 FAIL | 0.9837 FAIL | FAIL | dgp_AC-N7.json |
| AC-N8 | 0.8911 FAIL | 0.9442 FAIL | 0.9869 FAIL | FAIL | dgp_AC-N8.json |
| AC-N9 | 0.8908 FAIL | 0.9423 FAIL | 0.9865 FAIL | FAIL | dgp_AC-N9.json |
| AC-N10 | 0.8909 FAIL | 0.9459 PASS | 0.9878 FAIL | FAIL | dgp_AC-N10.json |
| AC-N11 | 0.8995 PASS | 0.9472 PASS | 0.9892 PASS | **PASS** | dgp_AC-N11.json |
| AC-N12 | 0.8735 FAIL | 0.9297 FAIL | 0.9784 FAIL | FAIL | dgp_AC-N12.json |

**Summary:** 2 of 12 null DGPs pass all 3 levels for hac_fixed_lag (AC-N4, AC-N11). 10 FAIL. AC-N12 is Reading B blocker — coverage not required.

---

## 2. Validation B (seed 2026112503) — Type I Error, Power, Multiple Testing

**Primary files:** `C_statistical_evidence/validation_B/` (48 files including all 42 per-DGP JSON)  
**Status:** VERIFIED_VALID — reproduces Validation A detection status

**hac_fixed_lag CI coverage on key DGPs (Validation B):**
| DGP | 90% | 95% | 99% | Overall | Source |
|-----|-----|-----|-----|---------|--------|
| AC-N12 | 0.8691 FAIL | 0.9268 FAIL | 0.9799 FAIL | FAIL | dgp_AC-N12.json |
| AC-P10 β₁=0.4 | 0.8713 FAIL | 0.931 FAIL | 0.9817 FAIL | FAIL | dgp_AC-P10_beta1_0.4.json |

AC-P10 is Reading B blocker — coverage not required.

---

## 3. Confirmatory A (seed 2026112703) — PARTIAL / NOT CREDITABLE

**Primary file:** `E_defects_contradictions/ci_coverage_confirmatory_confirm_a_checkpoint.json`  
**SHA-256:** `0F4D5679E11C11D635D39EB12803A61E9BA29B5782C2DAEEBCA83748D146218E`  
**Execution log:** `E_defects_contradictions/confirmatory_run.log` (SHA-256: `214019E5597864A60BA34C70A3CC5244FA7E8E45C3C4115CA619A9D7A4F364CD`)

| Parameter | Value |
|-----------|-------|
| Seed | 2026112703 (CONSUMED — 26/304 computations performed) |
| Block length for subsampling | b=7 (arithmetic error; canonical b=6 per §2 эл.8) |
| Code version | v1.1.1-AC11 (not v1.3.0-AC11 / RC2) |
| comp_seed | Not used (defect R-1) |
| Computations completed | 26 / 304 |
| Remaining | 278 / 304 |
| Status | **NOT CREDITABLE** under v1.4.0-AC11 |

**Reason for non-creditability:**
1. b=7 ≠ b=6 (required by v1.3.0-AC11 §2 эл.8)
2. Seed 2026112703 physically consumed — fresh status not restored
3. Code version v1.1.1-AC11 ≠ v1.3.0-AC11 / RC2

---

## 4. Confirmatory B (seed 2026112704) — NOT STARTED

| Parameter | Value |
|-----------|-------|
| Seed | 2026112704 (RESERVED, UNUSED) |
| Computations planned | 304 |
| Checkpoint file | Does not exist |
| Status | **NOT STARTED** |

---

## 5. Staging Results (Exploratory — NOT Confirmatory, NOT Creditable)

**Primary files:** `D_code_technical/staging_code/`, `D_code_technical/staging_results/`

| Method | DGP | β₁ | 90% | 95% | 99% | Status | Notes |
|--------|-----|-----|-----|-----|-----|--------|-------|
| block_bootstrap_studentized (percentile) | AC-N1 | 0.0 | 0.8950 PASS | 0.9465 PASS | 0.9884 PASS | PASS | 1 DGP only — INSUFFICIENT EVIDENCE |
| wild_bootstrap_studentized_rademacher (percentile) | AC-N1 | 0.0 | 0.8918 FAIL | 0.9437 FAIL | 0.9871 FAIL | FAIL | 1 DGP — undercovers |
| dependent_wild_bootstrap_studentized_rademacher (percentile) | AC-N1 | 0.0 | 0.8915 FAIL | 0.9436 FAIL | 0.9871 FAIL | FAIL | 1 DGP — undercovers |
| dependent_wild_bootstrap_studentized_rademacher (percentile) | AC-N6 | 0.0 | FAIL | FAIL | FAIL | FAIL | 1 DGP — undercovers |
| subsampling_percentile (block_len=11) | AC-N1 | 0.0 | 1.0000 FAIL | 1.0000 FAIL | 1.0000 FAIL | FAIL | 100% over-conservative |
| subsampling_percentile (block_len=11) | AC-N12 | 0.0 | 1.0000 FAIL | 1.0000 FAIL | 1.0000 FAIL | FAIL | 100% over-conservative |
| subsampling_percentile (block_len=11) | AC-P10 × 0.2 | 0.2 | 1.0000 FAIL | 1.0000 FAIL | 1.0000 FAIL | FAIL | 100% over-conservative |
| hac_fixed_lag (analytical) | AC-N1 | 0.0 | FAIL | FAIL | PASS | PARTIAL | Verification with 20261125 seed |
| hac_fixed_lag (analytical) | AC-N12 | 0.0 | FAIL | FAIL | FAIL | FAIL | Reading B blocker |

**Critical:** Staging results are based on 1–2 DGP each — INSUFFICIENT EVIDENCE for general conclusions. Cannot be used to claim PASS for any method family.

---

## 6. Method × Family Applicability (§3.7 matrix)

| # | Method | Family | Applicable DGP structures | Inapplicable for |
|---|--------|--------|---------------------------|------------------|
| 1 | hac_fixed_lag | HAC | IID, hetero-only | Serial dep DGPs |
| 2 | hac_andrews | HAC | IID | All except IID |
| 3 | hac_prewhiten | HAC | Serial dependence | IID-only DGPs |
| 4 | block_bootstrap_studentized | Bootstrap | IID, hetero-only | Serial dep DGPs |
| 5 | stationary_bootstrap_studentized | Bootstrap | IID, hetero-only | Serial dep DGPs |
| 6 | wild_bootstrap_studentized_rademacher | Wild Bootstrap | IID, hetero-only, heavy tails | Serial dep DGPs |
| 7 | wild_bootstrap_studentized_mammen | Wild Bootstrap | IID, hetero-only, heavy tails | Serial dep DGPs |
| 8 | dependent_wild_bootstrap_studentized_rademacher | DWB | All 12 structures | None |
| 9 | dependent_wild_bootstrap_studentized_mammen | DWB | All 12 structures | None |
| 10 | block_wild_bootstrap_studentized_rademacher | Block Wild | Serial + heteroskedasticity | IID-only DGPs |
| 11 | block_wild_bootstrap_studentized_mammen | Block Wild | Serial + heteroskedasticity | IID-only DGPs |
| 12 | subsampling_studentized | Subsamping | Simple structures only | AC-N6, AC-N8, AC-N12 |

---

## 7. Summary by §16 Condition

| §16 Condition | Required | Computed | PASS | FAIL | NOT COMPUTED | NOT CREDITABLE | Status |
|---------------|----------|----------|------|------|--------------|----------------|--------|
| #1 — CI coverage HAC+bootstrap+wild-bootstrap on size-valid DGPs | All size-valid DGPs × applicable methods | hac_fixed_lag only | AC-N4, AC-N11 | 10 null DGPs + AC-N12 + AC-P10 | Bootstrap/wild/bootstrap/subsampling ~700 units | — | NOT SATISFIED |
| #2 — All 3 levels within MC CI | Each passing method×DGP | hac_fixed_lag on AC-N4, AC-N11 | 2 DGPs | 10 DGPs | Bootstrap/wild unknown | — | NOT SATISFIED |
| #3 — Confirmatory A + B | 608 method×DGP pairs | 0 creditable | 0 | 0 | 608 | 26 (old seed, b=7) | NOT SATISFIED |
| #4 — Methods fixed before confirmatory | — | — | — | — | — | — | SATISFIED |
| #5 — SHA-256 fixed before confirmatory | — | — | — | — | — | — | SATISFIED |
| #6 — Independent self-audit | — | — | — | — | — | — | NOT SATISFIED |
| #7 — Each family ≥1 passing | HAC, bootstrap, wild-bootstrap | HAC: 2 DGPs | 2 | — | Bootstrap: unknown; Wild: unknown | — | NOT SATISFIED (uncertain) |
| #8 — Genuine failures documented | Subsamping, AC-N12/AC-P10 | Documented | — | — | — | — | SATISFIED |
| #9 — Reading B recorded and honored | — | — | — | — | — | — | SATISFIED |

---

## 8. Unresolved Provenance Issues

| Item | Description | Impact |
|------|-------------|--------|
| COMPUTATION_MATRIX §3.2 (0.8747/0.9310/0.9793) | Values do not match any primary artifact (Val A: 0.8735/0.9297/0.9784; Val B: 0.8691/0.9268/0.9799) | Cannot be used as evidence |
| Subsampling_percentile (b=11) → 1.0000/1.0000/1.0000 | No primary JSON artifact; only COMPUTATION_MATRIX summary | Cannot be used as evidence; b=11 non-canonical |
| Seed 2026112703 labeled "Confirmatory A" in some reports | Factually incorrect — Confirmatory A = 555774268 | Must be corrected in new documents |

---

## 9. Files Required for Full Reproducibility

| Category | Files in Package | Missing (at original path only) |
|----------|-----------------|---------------------------------|
| Validation A primary JSON | 48 files (all 42 DGP + aggregates + manifest + multiple testing) | None |
| Validation B primary JSON | 48 files (all 42 DGP + aggregates + manifest + multiple testing) | None |
| RC2 canonical code | 10 files | None |
| Staging code | 44 files | None |
| Release Lock + provenance | 11 files | None |
| Confirmatory A checkpoint | 1 JSON + 1 log + 2 deferral copies | None |
| Confirmatory B | Does not exist | Not started |

**Note:** `all_results.json` (~29.6 MB each for A and B) is included in the package under `C_statistical_evidence/validation_A/` and `C_statistical_evidence/validation_B/`.
