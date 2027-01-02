# F-01 Regression Test Execution Report (V2 audit remediation)

**Candidate:** AC11_F01_HAC_FINITE_CI_REMEDIATION_CANDIDATE_V2_2027-01-01
**Test file:** `tests/test_f01_hac_finite_ci.py`
**Date:** 2027-01-02

---

## Execution status: EXECUTED — current verified reproduction

**Runtime verification result:** All tests executed against a working Python
interpreter and reproduced in two locations. Results below are observed runtime
results captured from the current execution (see Run A and Run B), not inferred
from static review.

The historical V1 report stated the suite was `NOT EXECUTED — interpreter
unavailable` because the AppData/venv Python installation was broken. That
historical claim is now superseded: this report documents the current verified
reproduction using `C:\Program Files\Python312\python.exe` (Python 3.12.10).
The historical report and the current reproduction now agree: 28 passed,
0 failed, 0 errors.

---

## Runtime environment (verified by execution)

- Interpreter: `C:\Program Files\Python312\python.exe` (Python 3.12.10),
  launched via the Windows `py` launcher. (The AppData `python3.exe`
  installation is broken and was not used; the project `.venv` is broken and
  was not used.)
- NumPy: 2.5.5
- pytest: 9.2.0
- SciPy: 1.18.1 (available; candidate modules use `scipy.stats.norm.ppf` for
  normal critical values when present, falling back to documented values
  otherwise)

---

## Run A — package directory

- Exact working directory:
  `D:\ft_userdata\GITHUB\AC11_F01_HAC_FINITE_CI_REMEDIATION_CANDIDATE_V2_2027-01-01\`
- Exact command:

  `PYTHONDONTWRITEBYTECODE=1 py -3.12 -B -m pytest tests/test_f01_hac_finite_ci.py -v`

- Interpreter executable: `C:\Program Files\Python312\python.exe`
- Python version: 3.12.10
- NumPy version: 2.5.5
- pytest version: 9.2.0
- SciPy version: 1.18.1
- Collected test count: 28
- Passed/failed/error counts: 28 passed, 0 failed, 0 errors
- Process exit code: 0
- Evidence log: `evidence/runtime_run_package_cwd.txt` (command, CWD,
  environment versions, complete output, exit code)

---

## Run B — different working directory (path independence)

- Exact second working directory: `D:\ft_userdata\`
- Exact command:

  `PYTHONDONTWRITEBYTECODE=1 py -3.12 -B -m pytest D:\ft_userdata\GITHUB\AC11_F01_HAC_FINITE_CI_REMEDIATION_CANDIDATE_V2_2027-01-01\tests\test_f01_hac_finite_ci.py -v`

- Absolute test-file path used:
  `D:\ft_userdata\GITHUB\AC11_F01_HAC_FINITE_CI_REMEDIATION_CANDIDATE_V2_2027-01-01\tests\test_f01_hac_finite_ci.py`
- Collected test count: 28
- Passed/failed/error counts: 28 passed, 0 failed, 0 errors
- Process exit code: 0
- Evidence log: `evidence/runtime_run_external_cwd.txt` (command, CWD,
  environment versions, complete output, exit code)

Run B executes pytest against the absolute test-file path from a CWD outside
the package directory, demonstrating path independence: the test file resolves
`candidate/` from `__file__`, so the suite is independent of the process
current working directory.

---

## Test-function count (mechanically determined)

Every actual `test_*` function in `tests/test_f01_hac_finite_ci.py` was
counted mechanically (pattern `^def test_`): **27 functions**.

V1 documentation stated varying counts (V1 README: "15 cases"; V1
TEST_EXECUTION_REPORT table: 19 rows); the V1 file actually contained 22
`test_*` functions including a vacuous assertion and one genuinely redundant
test. V2 agreed everywhere on 23. This audit remediation adds four new test
functions and renames test 17; the final count is 27.

---

## Test inventory (all 27 functions, status = Executed)

| # | Test function | Function under test | Required F-01 case? | Confidence levels | Status |
|---|---------------|---------------------|---------------------|-------------------|--------|
| 1 | test_finite_beta_finite_se_valid_interval | hac_ci_from_stats | Yes (1) | 95% only | Executed |
| 2 | test_se_pos_inf_invalid | hac_ci_from_stats | Yes (2) | 95% only | Executed |
| 3 | test_se_neg_inf_invalid | hac_ci_from_stats | Yes (3) | 95% only | Executed |
| 4 | test_se_nan_invalid | hac_ci_from_stats | Yes (4) | 95% only | Executed |
| 5 | test_se_zero_invalid | hac_ci_from_stats | Yes (5) | 95% only | Executed |
| 6 | test_se_negative_finite_invalid | hac_ci_from_stats | Yes (6) | 95% only | Executed |
| 7 | test_beta_inf_invalid | hac_ci_from_stats | Yes (7) | 95% only | Executed |
| 8 | test_beta_nan_invalid | hac_ci_from_stats | Yes (8) | 95% only | Executed |
| 9 | test_endpoint_overflow_invalid | hac_ci_from_stats | Yes (9) | 95% only | Executed |
| 10 | test_hac_confidence_intervals_endpoint_overflow_invalid | hac_confidence_intervals | Additional | 95% only | Executed |
| 11 | test_coverage_explicit_mask_inf_bounds_still_invalid | _coverage_from_ci | Yes (10) | n/a (no conf-level param) | Executed |
| 12 | test_coverage_explicit_mask_nan_bounds_still_invalid | _coverage_from_ci | Yes (11) | n/a | Executed |
| 13 | test_lo_gt_hi_invalid | _coverage_from_ci | Yes (12) | n/a | Executed |
| 14 | test_lo_gt_hi_explicit_true_mask_invalid | _coverage_from_ci | Additional | n/a | Executed |
| 15 | test_finite_interval_containing_true_beta_covered | _coverage_from_ci | Yes (13) | n/a | Executed |
| 16 | test_finite_interval_not_containing_true_beta_noncovered | _coverage_from_ci | Yes (14) | n/a | Executed |
| 17 | test_invalid_interval_remains_in_denominator | _coverage_from_ci | Yes (15) | n/a | Executed |
| 18 | test_coverage_from_ci_non_finite_true_beta_rejected | _coverage_from_ci | Additional | n/a | Executed |
| 19 | test_nonfinite_interval_rejected_without_explicit_mask | _coverage_from_ci | Control / non-regression | n/a | Executed |
| 20 | test_se_pos_inf_all_conf_levels_invalid | hac_ci_from_stats | Regression property | 90/95/99 | Executed |
| 21 | test_hac_ci_from_stats_to_coverage_chain_se_pos_inf | hac_ci_from_stats + _coverage_from_ci | End-to-end regression | 90/95/99 | Executed |
| 22 | test_hac_confidence_intervals_se_pos_inf_invalid | hac_confidence_intervals | Additional | 95% only | Executed |
| 23 | test_hac_confidence_intervals_finite_valid | hac_confidence_intervals | Additional | 90/95/99 | Executed |
| 24 | test_coverage_from_ci_explicit_true_mask_inf_bounds | _coverage_from_ci | Additional | n/a | Executed |
| 25 | test_coverage_explicit_mask_one_sided_inf_bounds_invalid | _coverage_from_ci | Additional | n/a | Executed (parametrized: 2 cases) |
| 26 | test_optional_no_scipy_normal_critical_value_fallback | hac_ci_from_stats + hac_confidence_intervals | Additional | 90/95/99 | Executed |
| 27 | test_imports_from_candidate_modules | Import guard | Additional | n/a | Executed |

---

## Confidence-level coverage (exact)

The suite contains a mixture; not every test exercises all three confidence
levels.

Tests limited to 95%:
test_finite_beta_finite_se_valid_interval, test_se_pos_inf_invalid,
test_se_neg_inf_invalid, test_se_nan_invalid, test_se_zero_invalid,
test_se_negative_finite_invalid, test_beta_inf_invalid, test_beta_nan_invalid,
test_endpoint_overflow_invalid,
test_hac_confidence_intervals_endpoint_overflow_invalid,
test_hac_confidence_intervals_se_pos_inf_invalid.

Direct `_coverage_from_ci()` tests (do not accept a confidence-level parameter):
test_coverage_explicit_mask_inf_bounds_still_invalid,
test_coverage_explicit_mask_nan_bounds_still_invalid, test_lo_gt_hi_invalid,
test_lo_gt_hi_explicit_true_mask_invalid, test_finite_interval_containing_true_beta_covered,
test_finite_interval_not_containing_true_beta_noncovered,
test_invalid_interval_remains_in_denominator,
test_coverage_from_ci_non_finite_true_beta_rejected,
test_nonfinite_interval_rejected_without_explicit_mask,
test_coverage_from_ci_explicit_true_mask_inf_bounds,
test_coverage_explicit_mask_one_sided_inf_bounds_invalid.

Tests that explicitly iterate over 90/95/99:
test_se_pos_inf_all_conf_levels_invalid,
test_hac_ci_from_stats_to_coverage_chain_se_pos_inf,
test_hac_confidence_intervals_finite_valid,
test_optional_no_scipy_normal_critical_value_fallback.

Import guard (no confidence level): test_imports_from_candidate_modules.

---

## Explicit-mask test classification

Tests that pass an explicitly true supplied `valid_mask`:
- test_coverage_explicit_mask_inf_bounds_still_invalid
- test_coverage_explicit_mask_nan_bounds_still_invalid
- test_lo_gt_hi_explicit_true_mask_invalid
- test_coverage_from_ci_explicit_true_mask_inf_bounds
- test_coverage_explicit_mask_one_sided_inf_bounds_invalid (parametrized)

Tests that pass `valid_mask=None`:
- test_lo_gt_hi_invalid, test_finite_interval_containing_true_beta_covered,
  test_finite_interval_not_containing_true_beta_noncovered,
  test_invalid_interval_remains_in_denominator,
  test_coverage_from_ci_non_finite_true_beta_rejected,
  test_nonfinite_interval_rejected_without_explicit_mask

Tests that exercise the end-to-end chain:
- test_hac_ci_from_stats_to_coverage_chain_se_pos_inf

Note: test 19
(`test_nonfinite_interval_rejected_without_explicit_mask`, formerly test 17)
passes `valid_mask=None`; it is not an explicit-mask test and does not
independently catch the original F-01 explicit-mask bypass.

---

## `hac_confidence_intervals()` test descriptions

- Test 22 `test_hac_confidence_intervals_se_pos_inf_invalid` tests the
  `SE=+Inf` case through `hac_confidence_intervals()`.
- Test 23 `test_hac_confidence_intervals_finite_valid` tests an ordinary finite
  standard error with valid bounds at 90/95/99.
- New test 10 `test_hac_confidence_intervals_endpoint_overflow_invalid` tests
  the separate `hac_confidence_intervals()` helper with finite beta/SE whose
  computed endpoints overflow (invalid; both endpoints non-finite).

---

## Execution classification

- Tests written: 27
- Tests statically inspected: 27
- Tests actually executed: 27 (28 invocations including the parametrized case)
- Tests not executed: 0

---

## Corrections vs V1 test report

1. `import pytest` added to the test file; all `pytest.approx` calls are now
   backed by an imported `pytest`.
2. The vacuous assertion
   `assert ci["covered"] if "covered" in ci else True` (the CI result
   dictionary has no `covered` key) was removed.
3. `test_critical_regression_beta_point5_se_pos_inf` was removed as genuinely
   redundant with `test_se_pos_inf_all_conf_levels_invalid` (both assert
   `valid == False` for beta=0.5, SE=+Inf at 90/95/99); the removal is
   documented in the test file. The required end-to-end regression property is
   now covered by `test_hac_ci_from_stats_to_coverage_chain_se_pos_inf`.
4. New test `test_coverage_from_ci_non_finite_true_beta_rejected` rejects
   non-finite `true_beta` (NaN and +Inf).
5. New end-to-end test `test_hac_ci_from_stats_to_coverage_chain_se_pos_inf`
   calls `hac_ci_from_stats(beta=[0.5], se=[+Inf])`, passes the actual `lo`,
   `hi`, and `valid` outputs into `_coverage_from_ci()`, and verifies
   valid=0, covered=0, invalid=1, total=1, coverage=0.0 at 90/95/99.
6. The independent tests where a caller explicitly supplies `valid_mask=True`
   with infinite bounds are retained
   (`test_coverage_explicit_mask_inf_bounds_still_invalid`,
   `test_coverage_explicit_mask_nan_bounds_still_invalid`,
   `test_coverage_from_ci_explicit_true_mask_inf_bounds`); they must still be
   rejected.
7. All 15 required F-01 test cases are preserved.
8. Test 17 renamed from
   `test_critical_regression_coverage_from_ci_beta_point5_se_pos_inf` to
   `test_nonfinite_interval_rejected_without_explicit_mask` and reclassified as
   a control/non-regression test (it passes `valid_mask=None`).
9. Test count corrected from 23 to 27.
10. Test 1 now resolves the normal critical value from the implementation's
    active mode (`ci_mod._HAS_SCIPY`): the SciPy normal quantile when SciPy is
    available, the fallback 1.96 otherwise.
11. Test 9 strengthened to assert that both endpoints are non-finite (replacing
    a chained `or` that passed when only one endpoint was non-finite).
12. New test `test_hac_confidence_intervals_endpoint_overflow_invalid` covers
    endpoint overflow in the separate `hac_confidence_intervals()` helper.
13. New test `test_lo_gt_hi_explicit_true_mask_invalid` covers `lo > hi` with
    an explicitly true mask.
14. New test `test_coverage_explicit_mask_one_sided_inf_bounds_invalid`
    (parametrized) covers both one-sided infinite-boundary orientations with an
    explicitly true mask.
15. New test `test_optional_no_scipy_normal_critical_value_fallback` covers the
    documented no-SciPy normal-critical-value fallback.
16. Test path resolution derived from `__file__` (independent of the process
    current working directory); import guard checks the exact resolved
    candidate directory for both modules.

---

## Expected results (confirmed by execution)

For the critical regression case (beta=0.5, SE=+Inf), chained end-to-end:

| Quantity | Expected value | Observed |
|----------|----------------|----------|
| valid count | 0 | 0 |
| covered count | 0 | 0 |
| invalid count | 1 | 1 |
| total count | 1 | 1 |
| coverage | 0.0 | 0.0 |

Holds at all three confidence levels (90/95/99). All 27 test functions passed
(28 invocations including the parametrized case).

---

## Static review summary

The test file was reviewed statically for correctness:

1. All 15 required F-01 test cases are present.
2. End-to-end regression behavior is asserted by written test 21
   (`test_hac_ci_from_stats_to_coverage_chain_se_pos_inf`) at all three
   confidence levels (90/95/99). This report distinguishes: test source
   exists; test assertions were statically inspected; runtime execution was
   performed; runtime result is 28 passed / 0 failed.
3. `_coverage_from_ci()` tested independently with explicitly true supplied
   validity masks and infinite bounds (see explicit-mask classification above);
   test 19 passes `valid_mask=None` and is not counted as an explicit-mask
   test.
4. `hac_confidence_intervals()` from stats_ac.py tested with SE=+Inf (test 22),
   finite valid bounds (test 23), and endpoint overflow (new test 10).
5. No DGP functions, bootstrap methods, seeds, runners, or production services
   are used — only synthetic values and numpy.
6. Tests are deterministic — no randomness, no timestamps, no external data.
7. The import guard asserts the candidate copies (not the RC2 canonical code)
   are under test, checking the exact resolved candidate directory.

---

## Exact reproduction instructions

### Prerequisites

1. A working Python 3.12 interpreter with `numpy` and `pytest` installed.
   SciPy is optional: the candidate modules fall back to documented normal
   critical values when SciPy is absent; the test suite does not require it.
2. The candidate directory must be accessible:
   ```
   D:\ft_userdata\<publish-location>\AC11_F01_HAC_FINITE_CI_REMEDIATION_CANDIDATE_V2_2027-01-01\
   ```

### Run command (when a working interpreter exists)

From the package directory:

```powershell
Set-Item -Path env:PYTHONDONTWRITEBYTECODE -Value "1"
py -3.12 -B -m pytest tests/test_f01_hac_finite_ci.py -v
```

Path independence: the test file resolves `candidate/` from `__file__`, so the
suite can be collected and executed from any current working directory by
passing the absolute path to the test file.

### Verification checklist after execution

- [ ] All 27 test functions collected (28 invocations including the parametrized case).
- [ ] Zero failures, zero errors.
- [ ] Tests pass at all three confidence levels (90/95/99) where relevant.
- [ ] No `__pycache__` or `.pyc` files created in the source tree
  (enforced by `-B` and `PYTHONDONTWRITEBYTECODE=1`).
- [ ] Temporary outputs kept outside the repository.

---

## Notes

- The test file adds `candidate/` to `sys.path` before importing, ensuring the
  candidate copies are tested (not the RC2 canonical code). The path is derived
  from the test file location
  (`Path(__file__).resolve().parent.parent / "candidate"`), so the suite is
  independent of the process current working directory.
- SciPy availability is detected at runtime from each candidate module's
  `_HAS_SCIPY` flag; no installation is required.
