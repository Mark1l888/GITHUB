# HYBRID AC-11 — F-01 HAC Finite-CI Remediation Candidate

**Candidate directory:** `AC11_F01_HAC_FINITE_CI_REMEDIATION_CANDIDATE_2027-01-01/`
**Baseline commit:** `d2ab82175bac9b627cfbc2919ad9b48f469b6ea0` (RC2 canonical code)
**Repository:** https://github.com/Mark1l888/GITHUB
**Candidate branch:** `ac11-f01-hac-finite-ci-candidate-20270101`
**Date:** 2027-01-01

---

## Purpose

This is a **candidate only** technical remediation for the verified F-01 defect
in HYBRID AC-11: `hac_ci_from_stats()` (and the mirrored
`hac_confidence_intervals()` in `stats_ac.py`) use a naive validity check
`valid = (~np.isnan(se)) & (se > 0)` that accepts `se = +Inf`, allowing a
`[-Inf, +Inf]` interval to be counted as covering the true parameter when an
explicit `valid_mask` is supplied to `_coverage_from_ci()`.

This candidate must **not** replace, modify, or supersede the D1-designated RC2
source. It is published as a separate branch containing only new candidate files
for review.

---

## Defect summary (F-01)

| Location | Defect |
|----------|--------|
| `stats_ac_ci.py::hac_ci_from_stats()` | `valid = (~np.isnan(se)) & (se > 0)` accepts `se = +Inf`, producing `[-Inf, +Inf]` intervals |
| `stats_ac.py::hac_confidence_intervals()` | Same permissive validity logic in the separate public helper |
| `stats_ac_ci.py::_coverage_from_ci()` | Caller-supplied `valid_mask` used as-is; no re-validation of finite bounds |

When a caller passes `valid_mask=True` with `[-Inf, +Inf]` bounds,
`_coverage_from_ci()` counts it as covered because `-Inf <= true_beta <= +Inf`
is true, and infinite bounds are not rejected.

---

## Remediation (three fixes)

### Fix A — `hac_ci_from_stats()` (`stats_ac_ci.py`)

A valid HAC interval now requires:
- finite coefficient estimate (`np.isfinite(beta)`)
- finite standard error (`np.isfinite(se)`)
- strictly positive standard error (`se > 0`)
- finite critical value (`np.isfinite(crit)`)
- finite computed lower and upper bounds (`np.isfinite(lo) & np.isfinite(hi)`)
- `lo <= hi`

The base validity mask replaces `(~np.isnan(se)) & (se > 0)` with
`np.isfinite(beta) & np.isfinite(se) & (se > 0) & np.isfinite(crit)`, and the
computed bounds are re-validated before being accepted.

### Fix B — `hac_confidence_intervals()` (`stats_ac.py`)

Equivalent validity behavior applied to this separate public helper so the
duplicated API does not retain the same defect. Documented that this helper is
not the direct function called by the current RC2 serial/parallel HAC execution
paths.

### Fix C — `_coverage_from_ci()` (`stats_ac_ci.py`)

The coverage function itself is now defensive:
- Mandatory interval validity (finite lo, finite hi, lo <= hi, finite true
  parameter) is computed independently.
- If a caller supplies `valid_mask`, it is **intersected** with the mandatory
  bounds validity: `valid_mask = asarray(valid_mask) & bounds_valid`.
- A caller-supplied mask must never override the finite-bound contract.
- Invalid intervals remain in the total denominator and contribute zero to
  `covered`. Invalid observations are never silently dropped.

---

## Package structure

| File | Description |
|------|-------------|
| `README.md` | This file |
| `F01_ROOT_CAUSE_AND_REMEDIATION.md` | Detailed root cause and corrected behavior |
| `F01_REMEDIATION.diff` | Unified diff against the exact RC2 baseline |
| `candidate/stats_ac.py` | Corrected candidate copy of stats_ac.py |
| `candidate/stats_ac_ci.py` | Corrected candidate copy of stats_ac_ci.py |
| `tests/test_f01_hac_finite_ci.py` | Isolated synthetic regression tests (15 cases) |
| `F02_NORMATIVE_THRESHOLD_RECONCILIATION.md` | F-02 clarification note (no implementation) |
| `SOURCE_BASELINE_IDENTITIES.csv` | Original Git blob identities and SHA-256 hashes |
| `CANDIDATE_MANIFEST_SHA256.txt` | SHA-256 manifest of all candidate files |
| `TEST_EXECUTION_REPORT.md` | Test execution status and reproduction instructions |

---

## Prohibitions honored (this candidate does NOT)

- No changes to D1 RC2 source files in canonical repository paths
- No changes to the frozen v1.4.0 preregistration
- No merge into `main`
- No confirmatory research or Series A/B execution
- No Monte Carlo, calibration, power, or confirmatory simulations
- No Experiment Gate, Registry, HoldoutGuard, or production lifecycle invocation
- No Protected Holdout access
- No orders or exchange API activity
- No production configuration changes
- No changes to STOP files, owner decisions, or governance flags
- No fabrication of critic identity, signoff, VALID_LOCK, or owner approval

---

## Test status

Python interpreter is **not available** in this environment (`.venv` python.exe
points to a non-existent path). Runtime tests are marked
`NOT EXECUTED — interpreter unavailable`. See `TEST_EXECUTION_REPORT.md` for
static review and exact reproduction instructions.

---

## GitHub publication

Published on branch `ac11-f01-hac-finite-ci-candidate-20270101` rooted at
commit `d2ab82175bac9b627cfbc2919ad9b48f469b6ea0`. Contains only new candidate
directory additions; no pre-existing files modified.

---

## Final status

`F-01 candidate prepared — NOT YET OWNER-APPROVED OR CANONICAL.`
`F-02 implementation remains pending semantic clarification.`
`AC-11 CONFIRMATORY EXECUTION REMAINS NOT AUTHORIZED.`
