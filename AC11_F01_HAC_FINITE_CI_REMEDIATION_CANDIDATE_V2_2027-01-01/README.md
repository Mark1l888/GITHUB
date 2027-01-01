# HYBRID AC-11 — F-01 HAC Finite-CI Remediation Candidate (V2)

**Candidate directory:** `AC11_F01_HAC_FINITE_CI_REMEDIATION_CANDIDATE_V2_2027-01-01/`
**Baseline commit:** `d2ab82175bac9b627cfbc2919ad9b48f469b6ea0` (RC2 canonical code)
**Repository:** https://github.com/Mark1l888/GITHUB
**Implementation-origin branch:** `ac11-f01-hac-finite-ci-candidate-v2-20270101` at
`f9c9a1e8bd30e5d95765cd2fda2221322468e934` (V2 implementation origin;
preserved as provenance, not the current package revision)
**V1 branch retained unchanged:** `ac11-f01-hac-finite-ci-candidate-20270101` at
`38460ee0b34bc0310a157172d93e2eb8d126f577`
**Previous integrity-correction package base:** branch
`ac11-f01-hac-finite-ci-v2-integrity-fix-20270102` at
`0989cc079af22ff97563332a2ead3783b16857f9`
**Current audit-remediation branch:** `ac11-f01-hac-finite-ci-v2-audit-remediation-20270102`,
created from `0989cc079af22ff97563332a2ead3783b16857f9` (final commit SHA recorded
in the remediation report after publication)
**Date:** 2027-01-01

---

## Purpose

This is a **candidate only** technical remediation (V2 targeted corrections) for
the verified F-01 defect in HYBRID AC-11: `hac_ci_from_stats()` (and the mirrored
`hac_confidence_intervals()` in `stats_ac.py`) use a naive validity check
`valid = (~np.isnan(se)) & (se > 0)` that accepts `se = +Inf`, allowing a
`[-Inf, +Inf]` interval to be counted as covering the true parameter when an
explicit `valid_mask` is supplied to `_coverage_from_ci()`.

V2 corrects the independently verified defects in the published V1 remediation
package (patch-fidelity gap in `F01_REMEDIATION.diff`, regression-test defects,
F-02 call-site miscount, incomplete SHA-256 manifest, and unsupported
dependency claims). See Section "V2 corrections" below.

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
computed bounds are re-validated before being accepted:
`valid = base_valid & bounds_valid`.

### Fix B — `hac_confidence_intervals()` (`stats_ac.py`)

Equivalent validity behavior applied to this separate public helper so the
duplicated API does not retain the same defect. Documented that this helper is
not the direct function called by the current RC2 serial/parallel HAC execution
paths. One coherent calculation path (no redundant double computation).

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
| `F01_REMEDIATION.diff` | Unified diff against the exact RC2 baseline (regenerated from baseline vs V2 candidate files; not hand-edited) |
| `candidate/stats_ac.py` | Corrected candidate copy of stats_ac.py |
| `candidate/stats_ac_ci.py` | Corrected candidate copy of stats_ac_ci.py |
| `candidate/rc2_baseline_stats_ac.py` | Original RC2 reference copy of stats_ac.py (byte-identical to baseline blob) |
| `candidate/rc2_baseline_stats_ac_ci.py` | Original RC2 reference copy of stats_ac_ci.py (byte-identical to baseline blob) |
| `tests/test_f01_hac_finite_ci.py` | Isolated synthetic regression tests (27 `test_*` functions: 15 required F-01 cases + 12 additional regression/guard/import/fallback cases) |
| `F02_NORMATIVE_THRESHOLD_RECONCILIATION.md` | F-02 clarification note (no implementation) |
| `SOURCE_BASELINE_IDENTITIES.csv` | Original Git blob identities and SHA-256 hashes |
| `CANDIDATE_MANIFEST_SHA256.txt` | SHA-256 manifest of all candidate package payload files |
| `CANDIDATE_MANIFEST_SHA256.txt.sha256` | Detached manifest sidecar (SHA-256 of the manifest file) |
| `TEST_EXECUTION_REPORT.md` | Test execution status and reproduction instructions |

---

## V2 corrections (vs V1 candidate)

A. **Patch fidelity**: `F01_REMEDIATION.diff` regenerated directly from the
   immutable RC2 baseline and the final V2 candidate files (not hand-edited).
   The regenerated diff includes the previously missing `base_valid`
   definition in `stats_ac_ci.py::hac_ci_from_stats()` (V1 diff added
   `valid = base_valid & bounds_valid` without defining `base_valid`, so the
   diff and source disagreed). The redundant double computation in
   `stats_ac.py::hac_confidence_intervals()` (bounds computed once with the
   old mask, then arrays recreated and recomputed with `base_valid`) is
   removed: one coherent calculation path remains. Verified with
   `git apply --check` against a temporary copy of the exact RC2 baseline;
   patched modules are byte-for-byte equal to the V2 candidate modules.

B. **Regression-test defects**: `import pytest` added (all `pytest.approx`
   calls now resolved); the vacuous assertion
   `assert ci["covered"] if "covered" in ci else True` removed; every actual
   `test_*` function mechanically counted (23); README and
   TEST_EXECUTION_REPORT agree on the count; all 15 required F-01 test cases
   preserved; a new test rejects non-finite `true_beta`; the genuinely
   redundant `test_critical_regression_beta_point5_se_pos_inf` was removed
   (documented in the test file); the required end-to-end regression test was
   added: `hac_ci_from_stats(beta=[0.5], se=[+Inf])` outputs chained into
   `_coverage_from_ci()`, verifying valid=0, covered=0, invalid=1, total=1,
   coverage=0.0 at 90/95/99; the independent `valid_mask=True` + infinite
   bounds rejection test is retained.

C. **F-02 call-site map**: corrected to 3 actual calls — 1 serial (line 1054)
   and 2 parallel (lines 1405, 1727); appearances at serial line 59 and
   parallel line 45 are imports, not calls. `F02_NORMATIVE_THRESHOLD_RECONCILIATION.md`
   corrected accordingly.

D. **Complete SHA-256 manifest**: every package payload file hashed exactly
   once, including both candidate modules, both original RC2 reference
   modules, tests, CSV, reports, README, F-02 note, and diff; detached sidecar
   `CANDIDATE_MANIFEST_SHA256.txt.sha256` created and verified against the
   manifest bytes.

E. **Dependency and test-report accuracy**: actual module-level imports of the
   candidate source are `from __future__ import annotations`, `import math`,
   `import numpy as np`, plus SciPy imported at module initialization through an
   optional guarded import (`from scipy import stats as _stats` inside `try/except`);
   no `ac11_common` module-level import exists, so the unsupported dependency
   claim was removed. TEST_EXECUTION_REPORT distinguishes tests written,
   statically inspected, actually executed, and not executed.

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

No working Python interpreter is available in this environment:

- `D:\ft_userdata\.venv\Scripts\python.exe` references
  `C:\Users\ADMINCHIK\AppData\Local\Programs\Python\Python312\python.exe`,
  which does not exist (broken venv).
- `C:\Users\ADMINCHIK\AppData\Local\Programs\Python\Python312\python3.exe`
  exists but fails to start (STATUS_DLL_NOT_FOUND, exit 0xC0000135) — a
  broken Python installation, not a usable interpreter.
- No alternative Python interpreter found.

Runtime tests are marked `NOT EXECUTED — interpreter unavailable`. See
`TEST_EXECUTION_REPORT.md` for the static review, the written/inspected/executed
breakdown, and exact reproduction instructions. No claim is made that any test
passed.

---

## GitHub publication

Implementation origin: V2 candidate branch `ac11-f01-hac-finite-ci-candidate-v2-20270101`
at commit `f9c9a1e8bd30e5d95765cd2fda2221322468e934`, rooted at baseline commit
`d2ab82175bac9b627cfbc2919ad9b48f469b6ea0`. Contains only new candidate
directory additions; no pre-existing files modified. V1 branch and commit retain
unchanged.

Current package revision: this audit-remediation package is published on branch
`ac11-f01-hac-finite-ci-v2-audit-remediation-20270102`, created from commit
`0989cc079af22ff97563332a2ead3783b16857f9` (the previous
integrity-correction package base). The resulting commit SHA is recorded in the
final remediation report after publication; it is not known before the commit
exists.

The implementation-origin V2 branch is preserved explicitly as provenance and is
not relabelled or removed.

---

## Final status

`F-01 V2 CANDIDATE PUBLISHED — NOT YET OWNER-APPROVED OR CANONICAL.`
`F-01 RUNTIME TESTS: NOT EXECUTED` (no working interpreter).
`F-02 IMPLEMENTATION REMAINS PENDING OWNER SEMANTIC CLARIFICATION.`
`AC-11 CONFIRMATORY EXECUTION REMAINS NOT AUTHORIZED.`
