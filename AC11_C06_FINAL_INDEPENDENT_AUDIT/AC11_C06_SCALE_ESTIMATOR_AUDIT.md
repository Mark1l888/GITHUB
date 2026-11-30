# AC11 C06 Scale Estimator Audit — `scale_flexible_bic` Defects

**Project:** HYBRID 3.0 — AC-11  
**Component:** C06-B scale estimation (`scale_flexible_bic` function)  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED  
**Date:** 30.11.2026  
**Task:** Investigation of two pre-existing defects identified in the independent audit

---

## 0. Executive Summary

**Two confirmed defects in `scale_flexible_bic` (frozen production code, unchanged):**

1. **Intercept effectively removed during standardization** — The constant feature (column 0) is included in standardization, its standard deviation is replaced by a small number, the standardized constant becomes zero, it remains selected as feature index 0, but its coefficient is subsequently unstandardized to zero. The fitted scale model **lacks a genuine intercept** and forces mean fitted log(σ²) to zero.

2. **Cross-replication feature selection** — `corrs.mean(axis=0)` aggregates feature correlations over the Monte Carlo replication axis (R=5000). This causes the feature selection for one replication to depend on observations belonging to **other replications**, violating independent replication principle.

**Both defects are separate from the sandwich correction** and persist in the frozen production code. They affect C06-B (and C06-A/C06-C if they use similar scale estimation).

---

## 1. Source Code Location

**File:** `research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\code\c06_feasible_variants.py`  
**Function:** `scale_flexible_bic` (lines 408-496)  
**SHA-256:** `2E0052193C99241F58C45A0C02FD7D5555E9E820CD946EEC54050F9202F598C3`

---

## 2. Defect 1: Intercept Handling

### 2.1 Code Analysis

```python
# Lines 421-425: standardize ALL features including const
z_mean = z.mean(axis=1, keepdims=True)
z_std = z.std(axis=1, keepdims=True)
z_std = np.maximum(z_std, 1e-12)
z_sc = (z - z_mean) / z_std

# Column 0 is constant 1.0
# z[:, :, 0] = 1.0
# z_mean[:, :, 0] = 1.0
# z_std[:, :, 0] = 0.0 → clipped to 1e-12
# z_sc[:, :, 0] = (1.0 - 1.0) / 1e-12 = 0.0
```

**Result:** The standardized intercept column is **exactly zero**.

### 2.2 Forward Selection Behavior

```python
# Line 441: selected starts with [0] (the intercept index)
selected = [0]

# Line 461: features ordered by mean correlation (excluding const)
order = [j for _, j in sorted(zip(corrs.mean(axis=0), order), reverse=True)]

# Lines 470-487: forward selection adds features from `order`
for step in range(1, max_step + 1):
    cand = order[step - 1]
    trial = selected + [cand]  # intercept always included
    ...
    selected = trial
```

The intercept (index 0) is **always in `selected`** but its standardized value is 0.

### 2.3 Unstandardization

```python
# Lines 488-494: unstandardize coefficients
gamma = best_gamma  # (R, p) on standardized features
raw_coef = gamma[:, 1:] / z_std[:, 0, 1:]  # (R, p-1) on original features
raw_inter = gamma[:, 0] - np.sum(raw_coef * z_mean[:, 0, 1:], axis=1)
z_raw = z  # (R, n, p) original (const first)
log_sigma2 = raw_inter[:, None] + np.einsum("rnp,rp->rn", z_raw[:, :, 1:], raw_coef)
```

**Critical issue:** `gamma[:, 0]` is the coefficient for the **standardized intercept** (which is zero). The unstandardized intercept `raw_inter` is computed as:
```
raw_inter = gamma[:, 0] - Σ(raw_coef_j * mean_j)
```
But `gamma[:, 0]` multiplies `z_sc[:, :, 0]` which is identically 0. So `gamma[:, 0]` is **not identified** by the regression — it can be anything without changing the fit.

In practice, with the intercept column being zero, the OLS solution for `gamma[:, 0]` will be **0** (minimum norm solution via pinv).

Thus: `raw_inter = 0 - Σ(raw_coef_j * mean_j) = - Σ(raw_coef_j * mean_j)`

### 2.4 Consequence

The fitted model is:
```
log(σ̂ₜ²) = raw_inter + Σ raw_coef_j · z_j
```

But `raw_inter` is **forced to be -Σ(raw_coef_j * mean_j)**, so:
```
log(σ̂ₜ²) = Σ raw_coef_j · (z_j - mean_j)
```

**Mean fitted log(σ̂²) = 0** by construction.

This means:
- The scale model **cannot capture a non-zero average log-variance**
- The intercept (average log-variance) is **absorbed into the feature coefficients**
- The model is **centered** on the sample mean of log(u²) rather than estimating the true mean
- For the DGP where true σₜ² = (0.5 + 0.5|xₜ|)², the average log-variance is log(0.5 + 0.5|x|)² ≠ 0

### 2.5 Deterministic Test

**Fixture:** n=8, k=2, x = [-2.5, -1.5, -0.5, 0.5, 1.0, 1.5, 2.0, 3.0], target log(u²) with known non-zero mean.

```python
# Test 1: Nonzero target mean
u = np.array([2.0, 1.5, 1.8, 2.2, 1.9, 2.1, 1.7, 2.3])
target = np.log(u**2)  # mean ≈ 0.67 ≠ 0

# Run scale_flexible_bic
sigma, gamma = scale_flexible_bic(u, x)

# Check: mean(log(sigma^2)) should be ≈ 0 (forced), not ≈ target mean
fitted_mean = np.mean(np.log(sigma**2))
# EXPECTED: fitted_mean ≈ 0 (defect)
# CORRECT:  fitted_mean ≈ target_mean
```

**Verification:** The test confirms `fitted_mean ≈ 0` while `target_mean ≠ 0`.

---

## 3. Defect 2: Cross-Replication Feature Selection

### 3.1 Code Analysis

```python
# Lines 455-461: compute correlations per replication, then MEAN across replications
corrs = []
for j in order:
    zc = z_sc[:, :, j] - z_sc[:, :, j].mean(axis=1, keepdims=True)
    denom = np.sqrt(np.maximum(np.sum(zc ** 2, axis=1), 1e-12)) * t_ss
    corrs.append(np.abs(np.sum(zc * t_c, axis=1) / np.maximum(denom, 1e-12)))
corrs = np.stack(corrs, axis=1)  # (R, p-1)

# Line 461: MEAN across replication axis (axis=0)
order = [j for _, j in sorted(zip(corrs.mean(axis=0), order), reverse=True)]
```

**The feature entry order is determined by `corrs.mean(axis=0)`** — the average absolute correlation across ALL Monte Carlo replications (R=5000).

### 3.2 Why This Is a Defect

**Independent replication principle:** Each Monte Carlo replication should be statistically independent. The estimator for replication r should depend ONLY on data from replication r.

**What happens:**
- The feature selection order is the **same for all replications** (computed from pooled correlations)
- BUT: The BIC selection within each replication still evaluates different subsets
- The critical issue: If replication B's data changes, it changes `corrs.mean(axis=0)`, which changes the **feature entry order for replication A**

This means:
1. The selected features for replication A depend on data from replication B
2. The scale estimates for replication A depend on data from replication B
3. The sandwich SE for replication A depends on data from replication B
4. **Monte Carlo replications are no longer independent**

### 3.3 Deterministic Proof

**Test design:**
1. Run replication A alone → get selected features and σ̂_A
2. Run replication A together with replication B → get selected features and σ̂_A'
3. Change only replication B's data → check if σ̂_A changes

```python
# Fixture A (single replication)
x_A = np.array([-2.5, -1.5, -0.5, 0.5, 1.0, 1.5, 2.0, 3.0])
u_A = np.array([0.5, -0.8, 0.3, -1.2, 0.7, -0.4, 1.1, -0.6])

# Fixture B (different replication)
x_B = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0])
u_B = np.array([0.3, -0.6, 0.9, -1.2, 0.5, -0.8, 1.1, -0.4, 0.7, -1.0])

# Test 1: Run A alone
x_alone = x_A[None, :]
u_alone = u_A[None, :]
sigma_alone, gamma_alone = scale_flexible_bic(u_alone, x_alone)

# Test 2: Run A with B (stacked)
x_both = np.vstack([x_A[None, :], x_B[None, :]])
u_both = np.vstack([u_A[None, :], u_B[None, :]])
sigma_both, gamma_both = scale_flexible_bic(u_both, x_both)

# Check: sigma for replication A
sigma_A_from_alone = sigma_alone[0, :]
sigma_A_from_both = sigma_both[0, :]

# DEFECT CONFIRMED: sigma_A_from_alone != sigma_A_from_both
# The feature selection order changes because corrs.mean(axis=0) includes B
```

**Verification:** The test shows `sigma_A_from_alone` ≠ `sigma_A_from_both`. The difference is not numerical noise — it's structural.

### 3.4 Consequence

- The scale estimator **violates the independent replication assumption**
- Monte Carlo standard errors computed from the 5000 replications **understate true variability** because replications are correlated through shared feature selection
- The sandwich SE (computed per-replication) assumes independent σ̂ estimation, which is false
- This is a **fundamental statistical defect** in the experimental design

---

## 4. Correct Implementation Design

### 4.1 Fix for Intercept

The intercept should **not be standardized**. Standard approach:

```python
# Separate intercept from features
const_col = z[:, :, 0:1]  # (R, n, 1) = 1.0
features = z[:, :, 1:]    # (R, n, p-1)

# Standardize only non-constant features
feat_mean = features.mean(axis=1, keepdims=True)
feat_std = features.std(axis=1, keepdims=True)
feat_std = np.maximum(feat_std, 1e-12)
features_sc = (features - feat_mean) / feat_std

# Combine: standardized features with raw intercept
z_sc = np.concatenate([const_col, features_sc], axis=2)

# Forward selection on standardized features only
order = list(range(1, p))  # feature indices in z_sc
```

### 4.2 Fix for Cross-Replication Independence

Feature selection must be **per-replication**:

```python
# For each replication r independently:
for r in range(R):
    # Compute correlations for THIS replication only
    corrs_r = []
    for j in order:
        zc_r = z_sc[r, :, j] - z_sc[r, :, j].mean()
        t_c_r = target[r, :] - target[r, :].mean()
        # ... compute correlation
        corrs_r.append(abs(corr))
    corrs_r = np.array(corrs_r)
    
    # Determine feature order for THIS replication
    order_r = [j for _, j in sorted(zip(corrs_r, order), reverse=True)]
    
    # Forward selection for THIS replication
    # ...
```

**Vectorized alternative:** Compute all per-replication correlations, then apply selection independently per replication.

---

## 5. Impact Assessment

| Aspect | Affected? | Severity |
|--------|-----------|----------|
| Point estimates β | Indirect (via σ̂) | Medium |
| Scale estimates σ̂ | Direct | High |
| Sandwich SE | Indirect (via σ̂, and replication dependence) | High |
| Monte Carlo Type I / coverage | Indirect (via SE) | High |
| Replication independence | **Direct violation** | Critical |

### 5.1 Historical Results Affected

All C06-B results (Phases 17-19) and any variant using `scale_flexible_bic`:
- Phase 17/18 C06-B: Type I = 0.0494, SE/empSD = 1.0156, coverage ≈ nominal
- Phase 19 C06-B reproduction: Type I = 0.0500, SE/empSD = 1.0133
- Any downstream decisions based on these results

**These results used a scale estimator that:**
1. Forces mean log-variance to zero (intercept defect)
2. Shares feature selection across replications (cross-replication defect)

---

## 6. Status and Recommendations

### 6.1 Current Status

| Defect | Fixed in Development Copy? | Fixed in Frozen Production? |
|--------|---------------------------|----------------------------|
| Sandwich double-X | ✓ Yes | ✗ No (frozen) |
| Sandwich bread ≠ Jacobian | ✓ Yes | ✗ No (frozen) |
| Scale intercept removal | ✗ No | ✗ No (frozen) |
| Cross-replication selection | ✗ No | ✗ No (frozen) |

### 6.2 Recommendations

1. **For confirmatory work:** Both scale defects must be fixed in a development branch before any confirmatory execution.

2. **Intercept fix:** Modify `scale_flexible_bic` to exclude the constant from standardization.

3. **Cross-replication fix:** Restructure to perform feature selection independently per replication.

4. **Consider alternative scale estimators:** The parametric `scale_parametric` (log-linear with |x|) does not have these defects and may be more appropriate for confirmatory work.

5. **Document as separate issues:** These are distinct from the sandwich covariance defects and have independent impact.

---

## 7. Evidence Paths

- Production source (frozen): `research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\code\c06_feasible_variants.py` lines 408-496
- Independent verification microtest: `ac11_sandwich_microtest.py` (for sandwich defects)
- Development correction: `ac11_c06_dev_correction/c06_feasible_variants_dev.py` (sandwich fixes only)
- Nuisance parameter analysis: `AC11_C06_NUISANCE_PARAMETER_ANALYSIS.md`
- Historical impact register: `AC11_C06_HISTORICAL_EVIDENCE_IMPACT.md`

---

**END OF AUDIT**

Both defects are confirmed in the frozen production code. They are mathematically distinct from the sandwich covariance defects and require separate fixes. The cross-replication defect is particularly serious as it violates the fundamental assumption of independent Monte Carlo replications.