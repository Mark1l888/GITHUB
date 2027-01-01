# F-01 Regression Test Execution Report (V2)

**Candidate:** AC11_F01_HAC_FINITE_CI_REMEDIATION_CANDIDATE_V2_2027-01-01
**Test file:** `tests/test_f01_hac_finite_ci.py`
**Date:** 2027-01-01

---

## Execution status: NOT EXECUTED — interpreter unavailable

**Runtime verification result:** No working Python interpreter is available in
this environment.

- `D:\ft_userdata\.venv\Scripts\python.exe` references
  `C:\Users\ADMINCHIK\AppData\Local\Programs\Python\Python312\python.exe`,
  which does not exist (broken venv).
- `C:\Users\ADMINCHIK\AppData\Local\Programs\Python\Python312\python3.exe`
  exists as a file but fails to start: exit code -1073741515
  (0xC0000135 STATUS_DLL_NOT_FOUND) — a broken Python installation, not a
  usable interpreter. This is not used as evidence of Python execution.
- No system `python` or `python3` on PATH that starts successfully.
- No alternative Python interpreter found.

Per the task's runtime verification rules:

- Runtime tests are **NOT EXECUTED — interpreter unavailable**.
- No claim is made that any test passed.
- No PASS/FAIL is inferred from static review or from any IEEE-754 reasoning
  trace.
- The complete test suite is preserved for later execution against a working
  interpreter with `numpy` and `pytest`.
- Static review and exact reproduction instructions are provided below.

Do not use Windows Store stubs or a broken virtual environment as evidence of
Python execution.

---

## Test-function count (mechanically determined)

Every actual `test_*` function in `tests/test_f01_hac_finite_ci.py` was
counted mechanically (pattern `^def test_`): **23 functions**.

V1 documentation stated varying counts (V1 README: "15 cases"; V1
TEST_EXECUTION_REPORT table: 19 rows); the V1 file actually contained 22
`test_*` functions including a vacuous assertion and one genuinely redundant
test. V2 agrees everywhere on **23**.

## Test inventory (all 23 functions, status = Written)

| # | Test function | Function under test | Required F-01 case? | Status |
|---|---------------|---------------------|---------------------|--------|
| 1 | test_finite_beta_finite_se_valid_interval | hac_ci_from_stats | Yes (1) | Written |
| 2 | test_se_pos_inf_invalid | hac_ci_from_stats | Yes (2) | Written |
| 3 | test_se_neg_inf_invalid | hac_ci_from_stats | Yes (3) | Written |
| 4 | test_se_nan_invalid | hac_ci_from_stats | Yes (4) | Written |
| 5 | test_se_zero_invalid | hac_ci_from_stats | Yes (5) | Written |
| 6 | test_se_negative_finite_invalid | hac_ci_from_stats | Yes (6) | Written |
| 7 | test_beta_inf_invalid | hac_ci_from_stats | Yes (7) | Written |
| 8 | test_beta_nan_invalid | hac_ci_from_stats | Yes (8) | Written |
| 9 | test_endpoint_overflow_invalid | hac_ci_from_stats | Yes (9) | Written |
| 10 | test_coverage_explicit_mask_inf_bounds_still_invalid | _coverage_from_ci | Yes (10) | Written |
| 11 | test_coverage_explicit_mask_nan_bounds_still_invalid | _coverage_from_ci | Yes (11) | Written |
| 12 | test_lo_gt_hi_invalid | _coverage_from_ci | Yes (12) | Written |
| 13 | test_finite_interval_containing_true_beta_covered | _coverage_from_ci | Yes (13) | Written |
| 14 | test_finite_interval_not_containing_true_beta_noncovered | _coverage_from_ci | Yes (14) | Written |
| 15 | test_invalid_interval_remains_in_denominator | _coverage_from_ci | Yes (15) | Written |
| 16 | test_coverage_from_ci_non_finite_true_beta_rejected | _coverage_from_ci | Additional | Written |
| 17 | test_critical_regression_coverage_from_ci_beta_point5_se_pos_inf | _coverage_from_ci | Regression property | Written |
| 18 | test_se_pos_inf_all_conf_levels_invalid | hac_ci_from_stats | Regression property | Written |
| 19 | test_hac_ci_from_stats_to_coverage_chain_se_pos_inf | hac_ci_from_stats + _coverage_from_ci | End-to-end regression | Written |
| 20 | test_hac_confidence_intervals_se_pos_inf_invalid | hac_confidence_intervals | Additional | Written |
| 21 | test_hac_confidence_intervals_finite_valid | hac_confidence_intervals | Additional | Written |
| 22 | test_coverage_from_ci_explicit_true_mask_inf_bounds | _coverage_from_ci | Additional | Written |
| 23 | test_imports_from_candidate_modules | Import guard | Additional | Written |

All tests test all three confidence levels (90/95/99) where relevant.

## Execution classification

- Tests written: 23
- Tests statically inspected: 23
- Tests actually executed: 0 (no working interpreter)
- Tests not executed: 23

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
6. The independent test where a caller explicitly supplies `valid_mask=True`
   with infinite bounds is retained (`test_coverage_explicit_mask_inf_bounds_still_invalid`,
   `test_coverage_explicit_mask_nan_bounds_still_invalid`,
   `test_coverage_from_ci_explicit_true_mask_inf_bounds`); it must still be
   rejected.
7. All 15 required F-01 test cases are preserved.

## Expected results (when executed)

For the critical regression case (beta=0.5, SE=+Inf), chained end-to-end:

| Quantity | Expected value |
|----------|----------------|
| valid count | 0 |
| covered count | 0 |
| invalid count | 1 |
| total count | 1 |
| coverage | 0.0 |

Holds at all three confidence levels (90/95/99).

For the mixed case (one valid [0.3, 0.7] covering 0.5 + one invalid [-Inf, +Inf]):

| Quantity | Expected value |
|----------|----------------|
| total | 2 |
| valid | 1 |
| invalid | 1 |
| covered | 1 |
| coverage | 0.5 |

## Actual imports and dependencies (verified against source)

The candidate modules `candidate/stats_ac.py` and
`candidate/stats_ac_ci.py` import at module level:

- `from __future__ import annotations`
- `import math`
- `import numpy as np`

`scipy.stats` is imported lazily under a name guard
(`from scipy import stats as _stats` inside try/except, flag `_HAS_SCIPY`);
when scipy is unavailable, normal-approximation critical values are used as a
fallback (documented limitation in the source).

**There is NO module-level `import ac11_common` in either candidate module.**
The V1 claim that both modules import `ac11_common` at module level is not
supported by the source and has been removed from this report.

## Static review summary

The test file was reviewed statically for correctness:

1. All 15 required F-01 test cases are present.
2. Critical regression property tested end-to-end at all three confidence
   levels (test 19).
3. `_coverage_from_ci()` tested independently with explicitly true supplied
   validity masks and infinite bounds (tests 10, 11, 17, 22).
4. `hac_confidence_intervals()` from stats_ac.py tested with the same SE=+Inf
   case (tests 20, 21), confirming the duplicated API fix.
5. No DGP functions, bootstrap methods, seeds, runners, or production
   services are used — only synthetic values and numpy.
6. Tests are deterministic — no randomness, no timestamps, no external data.
7. The import guard asserts the candidate copies (not the RC2 canonical code)
   are under test.

## Exact reproduction instructions

### Prerequisites

1. A working Python 3.12 interpreter with `numpy` and `pytest` installed.
   The environment above has no working interpreter; this step is blocked
   until one is available. Do not substitute the broken venv or a Windows
   Store stub.
2. The candidate directory must be accessible:
   ```
   D:\ft_userdata\<publish-location>\AC11_F01_HAC_FINITE_CI_REMEDIATION_CANDIDATE_V2_2027-01-01\
   ```

### Run command (when a working interpreter exists)

From the candidate directory:

```powershell
Set-Item -Path env:PYTHONDONTWRITEBYTECODE -Value "1"
python -B -m pytest tests/test_f01_hac_finite_ci.py -v
```

### Verification checklist after execution

- [ ] All 23 test functions collected and executed.
- [ ] Zero failures, zero errors.
- [ ] Tests pass at all three confidence levels (90/95/99) where relevant.
- [ ] No `__pycache__` or `.pyc` files created in the source tree
  (enforced by `-B` and `PYTHONDONTWRITEBYTECODE=1`).
- [ ] Temporary outputs kept outside the repository.

## Notes

- The test file adds `candidate/` to `sys.path` before importing, ensuring the
  candidate copies are tested (not the RC2 canonical code).
- No bytecode/cache directories should be created in the source tree when run
  with `python -B` and `PYTHONDONTWRITEBYTECODE=1`.
