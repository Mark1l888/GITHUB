# AC11 C06 Scale Estimator Audit — `scale_flexible_bic` Defects

**Project:** HYBRID 3.0 — AC-11  
**Component:** C06-B scale estimation (`scale_flexible_bic` function)  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED  
**Date:** 30.11.2026  
**Task:** Investigation of two pre-existing defects identified in the independent audit
and their status in the isolated development copy vs. the frozen production source.

---

## 0. Executive Summary

Two defects were identified in `scale_flexible_bic`:

1. **Intercept effectively removed during standardization** (frozen production code).
2. **Cross-replication feature selection** (frozen production code).

**Status distinction (read carefully):**

| Defect | A. Historical frozen production source | B. Current isolated development copy |
|--------|----------------------------------------|--------------------------------------|
| Intercept removal | **DEFECT PRESENT** — the constant column was standardized to zero, the intercept was not identified, and mean fitted log(σ²) was forced to zero. | **CORRECTED** — the constant column is kept as a raw column of ones (identified free intercept); only non-constant features are standardized; the fitted log-variance has a free mean. |
| Cross-replication selection | **DEFECT PRESENT** — feature entry order was computed from `corrs.mean(axis=0)`, pooling correlations over the replication axis, so one replication's selection depended on other replications' data. | **CORRECTED** — feature entry order and forward selection are computed independently per replication (no pooling over axis=0); changing replication B cannot affect replication A. |

**Neither defect exists in the frozen production source**, which is byte-identical to the original and remains unchanged. Both defects are corrected **only** in the isolated development copy
`c06_feasible_variants_dev_corrected.py`. Historical findings about the frozen source are preserved as historical findings and are not rewritten as if the production source had been fixed.

These defects are separate from the sandwich covariance correction and persist in the frozen production code. They affect C06-B (and C06-A/C06-C only insofar as they share scale-estimation machinery).

---

## 1. Source Code Location

**Frozen production source (unchanged, byte-identical):**
`research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\code\c06_feasible_variants.py`
Function `scale_flexible_bic` (historical lines 408-496).
SHA-256: `2E0052193C99241F58C45A0C02FD7D5555E9E820CD946EEC54050F9202F598C3`
(also packaged as `c06_feasible_variants_frozen_original.py`).

**Isolated development copy (corrected):**
`c06_feasible_variants_dev_corrected.py`, function `scale_flexible_bic` (lines 553-657).

---

## 2. Defect 1: Intercept Handling (historical frozen production)

### 2.1 Code analysis (frozen source)

The historical implementation standardized **all** features, including the constant column:

```python
# Historical frozen code (NOT the development copy)
z_mean = z.mean(axis=1, keepdims=True)
z_std = z.std(axis=1, keepdims=True)
z_std = np.maximum(z_std, 1e-12)
z_sc = (z - z_mean) / z_std
```

Column 0 is constant 1.0, so `z_std[:, :, 0] = 0.0` (clipped to 1e-12) and the
standardized intercept column `(1.0 - 1.0) / 1e-12 = 0.0` is identically zero.

### 2.2 Consequence (frozen source)

The intercept column is always in the selected set but carries no information
(standardized to zero), so `gamma[:, 0]` is not identified by the regression.
With the minimum-norm/pinv solution it is effectively 0, and the unstandardized
intercept becomes:

```
raw_inter = 0 - Σ(raw_coef_j * mean_j)
```

so the fitted model is:

```
log(σ̂ₜ²) = Σ raw_coef_j · (z_j - mean_j)
```

**Mean fitted log(σ̂²) = 0 by construction.** The scale model cannot capture a
non-zero average log-variance; the intercept (average log-variance) is absorbed
into the feature coefficients.

### 2.3 Deterministic proof (frozen source)

With a target `log(u²)` having a non-zero mean, the frozen implementation yields
`mean(log(σ̂²)) ≈ 0` instead of `≠ target_mean`. This confirms the intercept is
forced to zero in the frozen production code.

---

## 3. Defect 2: Cross-Replication Feature Selection (historical frozen production)

### 3.1 Code analysis (frozen source)

The historical implementation computed marginal correlations per replication and
then **averaged over the replication axis** to determine a single feature entry
order:

```python
# Historical frozen code (NOT the development copy)
corrs = np.stack(corrs, axis=1)  # (R, p-1)
order = [j for _, j in sorted(zip(corrs.mean(axis=0), order), reverse=True)]
```

The feature entry order was therefore determined by `corrs.mean(axis=0)` — the
average absolute correlation across ALL Monte Carlo replications (R = 5000 in
production).

### 3.2 Why this is a defect (frozen source)

**Independent replication principle:** each replication's estimator must depend
only on that replication's data. With pooled correlations:

- The feature entry order is identical for all replications.
- If replication B's data changes, `corrs.mean(axis=0)` changes, which changes
  the feature entry order — and hence the selected features, scale estimate,
  and sandwich SE — for replication A.

This violates independent replication, artificially reduces cross-replication
variability in the selected model, and invalidates the per-replication sandwich
covariance assumption that σ̂ is estimated independently.

### 3.3 Deterministic proof (frozen source)

Running replication A alone vs. A stacked with B yields different `σ̂_A`, and
changing only B's data changes `σ̂_A`. Confirmed structural (not numerical
noise) in the frozen production code.

---

## 4. Corrected implementation (isolated development copy)

The development copy `scale_flexible_bic` corrects both defects:

**Intercept (free, identified):**
- Column 0 (constant ones) is kept as a raw column and is **not** standardized.
- Only non-constant features (columns 1..p-1) are standardized per replication
  over the time axis.
- The design is `[raw intercept (ones) | standardized non-constant features]`.
- The unstandardized intercept is recovered as
  `raw_inter = gamma[:, 0] - Σ(raw_coef_j * feat_mean_j)`,
  so the fitted log-variance has a **free mean** equal to `gamma[:, 0]`, which
  is identified (not forced to zero).

**Independent replication (no pooling):**
- Feature entry order is determined by marginal |correlation| with
  `log(u²)` computed **separately for each replication** (loop over `R`, stored
  in `order_per_rep`). No pooling over axis=0.
- Forward selection and the BIC subset choice are performed independently per
  replication. Changing replication B's data cannot affect replication A's
  selected features or coefficients.

The deterministic tests `test_scale_flexible_bic_intercept_recovery`,
`test_scale_flexible_bic_predictor_scale_invariance` and
`test_scale_flexible_bic_independent_replication` verify:
- fitted mean of log(σ²) equals the non-zero target mean (free intercept);
- predictor-scale invariance (standardization makes results invariant to rescaling x);
- replication A's results are identical whether run alone, with B, or with a
  completely different B (no cross-replication dependence).

---

## 5. Impact assessment

| Aspect | Affected by frozen defects? | Severity (frozen) |
|--------|----------------------------|-------------------|
| Point estimates β | Indirect (via σ̂) | Medium |
| Scale estimates σ̂ | Direct | High |
| Sandwich SE | Indirect (via σ̂, and replication dependence) | High |
| Monte Carlo Type I / coverage | Indirect (via SE) | High |
| Replication independence | **Direct violation** | Critical |

### 5.1 Historical results affected

All C06-B results (Phases 17-19) and any variant using the frozen `scale_flexible_bic`:

- Phase 17/18 C06-B: Type I = 0.0494, SE/empSD = 1.0156, coverage ≈ nominal
- Phase 19 C06-B reproduction: Type I = 0.0500, SE/empSD = 1.0133

These results used a scale estimator that (1) forced mean log-variance to zero
(intercept defect) and (2) shared feature selection across replications
(cross-replication defect). The apparent Type I ≈ 0.05 is therefore not
validated by theory for the full procedure.

---

## 6. Status and recommendations

### 6.1 Current status

| Defect | Fixed in Development Copy? | Fixed in Frozen Production? |
|--------|---------------------------|-----------------------------|
| Sandwich double-X (meat) | ✓ Yes | ✗ No (frozen) |
| Sandwich bread ≠ Jacobian | ✓ Yes | ✗ No (frozen) |
| Scale intercept removal | ✓ Yes (development copy) | ✗ No (frozen) |
| Cross-replication selection | ✓ Yes (development copy) | ✗ No (frozen) |

### 6.2 Recommendations

1. **For confirmatory work:** Both scale defects must be fixed in a development
   branch before any confirmatory execution. The frozen production source must
   remain unchanged.
2. **Intercept fix (done in development copy):** keep the constant as a raw,
   identified intercept; standardize only non-constant features.
3. **Cross-replication fix (done in development copy):** perform feature entry
   order and forward selection independently per replication; no pooling over
   the replication axis.
4. **Consider alternative scale estimators:** the parametric `scale_parametric`
   (log-linear with |x|) does not have these defects and may be more appropriate
   for confirmatory work.
5. **Document as separate issues:** these are distinct from the sandwich
   covariance defects and have independent impact.

---

## 7. Evidence paths

- Production source (frozen, unchanged):
  `research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\code\c06_feasible_variants.py`
  (packaged as `c06_feasible_variants_frozen_original.py`, SHA-256
  `2E005219...`).
- Development correction (isolated copy):
  `c06_feasible_variants_dev_corrected.py`, function `scale_flexible_bic`.
- Deterministic tests: `test_sandwich_correction.py` (TEST 12-14).
- Nuisance parameter analysis: `AC11_C06_NUISANCE_PARAMETER_ANALYSIS.md`.
- Historical impact register: `AC11_C06_HISTORICAL_EVIDENCE_IMPACT_FINAL.md`.

---

**END OF AUDIT**

Both defects are confirmed in the frozen production code and are corrected in
the isolated development copy. They are mathematically distinct from the
sandwich covariance defects and require separate fixes.
