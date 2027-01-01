# F-01 Root Cause and Remediation (V2 candidate)

**Defect ID:** F-01 — HAC finite-CI validity bypass
**Baseline commit:** `d2ab82175bac9b627cfbc2919ad9b48f469b6ea0` (RC2 canonical code)
**Candidate:** AC11_F01_HAC_FINITE_CI_REMEDIATION_CANDIDATE_V2_2027-01-01
**Branch:** `ac11-f01-hac-finite-ci-candidate-v2-20270101` (implementation-origin
V2 branch at `f9c9a1e8bd30e5d95765cd2fda2221322468e934`; not the current
package revision)
**Package base:** `ac11-f01-hac-finite-ci-v2-integrity-fix-20270102` at
`0989cc079af22ff97563332a2ead3783b16857f9`
**Audit-remediation branch:** `ac11-f01-hac-finite-ci-v2-audit-remediation-20270102`,
created from `0989cc079af22ff97563332a2ead3783b16857f9`
**Affected files:** `stats_ac_ci.py`, `stats_ac.py`

**V2 note:** The accompanying `F01_REMEDIATION.diff` was regenerated directly
from the immutable RC2 baseline and the final V2 candidate files (not
hand-edited). It includes the `base_valid` definition in
`stats_ac_ci.py::hac_ci_from_stats()` that was missing from the V1 diff, and
removes the redundant double computation in
`stats_ac.py::hac_confidence_intervals()` so that one coherent calculation
path remains.

---

## 1. Root cause

### 1.1 Permissive SE validity check

`hac_ci_from_stats()` in `stats_ac_ci.py` (and the mirrored
`hac_confidence_intervals()` in `stats_ac.py`) compute the validity mask as:

```python
valid = (~np.isnan(se)) & (se > 0)
```

This predicate is true for `se = +Inf` because:
- `~np.isnan(+Inf)` → `True` (Inf is not NaN)
- `(+Inf > 0)` → `True`

So `se = +Inf` passes the validity check even though it is not a finite,
usable standard error.

### 1.2 Consequence: [-Inf, +Inf] intervals counted as covered

When `se = +Inf` and `beta` is finite, the computed bounds are:

```
lo = beta - crit * (+Inf) = -Inf
hi = beta + crit * (+Inf) = +Inf
```

The interval `[-Inf, +Inf]` contains any finite `true_beta`, so the coverage
check `ci_lo <= true_beta <= ci_hi` evaluates to `True`.

### 1.3 Explicit-mask bypass in `_coverage_from_ci()`

The serial and parallel runners pass an explicit `valid` mask from
`hac_ci_from_stats()` / `hac_confidence_intervals()` into
`_coverage_from_ci()`. In the RC2 baseline, `_coverage_from_ci()` uses the
caller-supplied mask as-is when provided:

```python
if valid_mask is None:
    valid_mask = (np.isfinite(ci_lo) & np.isfinite(ci_hi) & (ci_lo <= ci_hi))
# When valid_mask is supplied: used AS-IS — no re-validation
```

Because the caller-supplied mask is `True` for the `se = +Inf` case, and
`-Inf <= true_beta <= +Inf` is true, the interval is counted as **covered**,
even though it is an invalid `[-Inf, +Inf]` interval.

### 1.4 Same defect in the separate public helper

`stats_ac.py::hac_confidence_intervals()` contains the identical permissive
validity logic (`valid = (~np.isnan(se)) & (se > 0)`), so the duplicated API
retains the same defect.

---

## 2. Corrected behavior

### 2.1 `hac_ci_from_stats()` — Fix A

A valid HAC interval now requires all of:
1. finite coefficient estimate (`np.isfinite(beta)`)
2. finite standard error (`np.isfinite(se)`)
3. strictly positive standard error (`se > 0`)
4. finite critical value (`np.isfinite(crit)`)
5. finite computed lower bound (`np.isfinite(lo)`)
6. finite computed upper bound (`np.isfinite(hi)`)
7. `lo <= hi`

Implementation:

```python
base_valid = np.isfinite(beta) & np.isfinite(se) & (se > 0) & np.isfinite(crit)
lo = np.full(beta.shape, np.nan)
hi = np.full(beta.shape, np.nan)
lo[base_valid] = beta[base_valid] - crit * se[base_valid]
hi[base_valid] = beta[base_valid] + crit * se[base_valid]
bounds_valid = np.isfinite(lo) & np.isfinite(hi) & (lo <= hi)
valid = base_valid & bounds_valid
```

`se = +Inf` is now excluded by `np.isfinite(se)`. Endpoint overflow from
`beta +/- crit * se` is caught by `bounds_valid`.

### 2.2 `hac_confidence_intervals()` — Fix B

Equivalent validity behavior applied to `stats_ac.py::hac_confidence_intervals()`.
This helper is **not** the direct function called by the current RC2 serial/
parallel HAC execution paths; it is a separate public API that must not retain
the same defect.

### 2.3 `_coverage_from_ci()` — Fix C

The coverage function is now defensive:

```python
# Mandatory interval validity (independent of caller-supplied mask)
bounds_valid = (
    np.isfinite(ci_lo) & np.isfinite(ci_hi) & (ci_lo <= ci_hi) & np.isfinite(true_beta)
)

if valid_mask is None:
    valid_mask = bounds_valid
else:
    # Caller-supplied mask must never override the finite-bound contract.
    valid_mask = np.asarray(valid_mask, dtype=bool) & bounds_valid
```

- A caller-supplied `valid_mask=True` with `[-Inf, +Inf]` bounds is intersected
  with `bounds_valid`, which is `False` for infinite bounds → interval marked
  invalid.
- Invalid intervals remain in the total denominator and contribute zero to
  `covered`. Coverage = `covered / total`.
- Invalid observations are never silently dropped.

---

## 3. What is unchanged

- Unrelated algorithm behavior preserved.
- Bootstrap and subsampling methodology unchanged.
- Confidence levels (90/95/99) unchanged.
- Statistical acceptance bands unchanged.
- Frozen preregistration v1.4.0-AC11 unchanged.
- No new CI acceptance criterion invented.
- Invalid replications are NOT removed from the denominator.
- Output schema unchanged (the `valid` key remains in the result dict; only
  its values change for previously-invalid inputs).

---

## 4. Why the correction closes the explicit-mask bypass

Before the fix:
1. `hac_ci_from_stats()` marks `se = +Inf` as `valid = True`.
2. The caller passes `valid_mask = [True]` to `_coverage_from_ci()`.
3. `_coverage_from_ci()` uses the mask as-is: `valid_mask = [True]`.
4. `covered = [True] & (-Inf <= 0.5 <= +Inf)` = `[True]` → counted as covered.

After the fix:
1. `hac_ci_from_stats()` marks `se = +Inf` as `base_valid = False` (fails
   `np.isfinite(se)`). `lo` and `hi` remain `NaN`.
2. Even if a caller passes `valid_mask = [True]`, `_coverage_from_ci()` computes
   `bounds_valid = [False]` (bounds are NaN, not finite) and intersects:
   `valid_mask = [True] & [False]` = `[False]`.
3. `covered = [False] & ...` = `[False]` → not counted as covered.
4. `invalid = 1`, `coverage = 0.0`.

The explicit mask can no longer override the finite-bound contract.

---

## 5. Critical regression property — test written; runtime execution pending

For a single replication with finite `beta=0.5` and `SE=+Inf`, the regression
property is implemented in test `test_hac_ci_from_stats_to_coverage_chain_se_pos_inf`
(see `tests/test_f01_hac_finite_ci.py`). The values below are the behavior
asserted by that test; they are expected values, not observed runtime results,
because the test suite has not been executed (no working Python interpreter in
this environment; see TEST_EXECUTION_REPORT.md).

| Quantity | Expected (asserted by written test) |
|----------|-------------------------------------|
| valid count | 0 |
| covered count | 0 |
| invalid count | 1 |
| coverage | 0.0 |
| Interval reported as successful coverage event? | No |

This holds at all three confidence levels (90/95/99) in the written test.
Runtime execution and observed results: pending.
