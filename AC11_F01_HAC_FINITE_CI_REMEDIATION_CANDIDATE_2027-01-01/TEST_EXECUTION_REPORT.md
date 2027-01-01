# F-01 Regression Test Execution Report

**Candidate:** AC11_F01_HAC_FINITE_CI_REMEDIATION_CANDIDATE_2027-01-01
**Test file:** `tests/test_f01_hac_finite_ci.py`
**Date:** 2027-01-01

---

## Execution status: NOT EXECUTED — interpreter unavailable

**Runtime verification result:** Python interpreter is NOT available in this
environment.

- `D:\ft_userdata\.venv\Scripts\python.exe` references
  `C:\Users\ADMINCHIK\AppData\Local\Programs\Python\Python312\python.exe`,
  which does not exist (broken venv).
- No system `python` or `python3` on PATH.
- No alternative Python interpreter found.

Per the task's runtime verification rules (§8):
- Runtime tests are **NOT EXECUTED — interpreter unavailable**.
- No claim is made that tests passed.
- The complete test suite is preserved for later execution.
- Static review and exact reproduction instructions are provided below.

---

## Test cases included (15 required cases + critical regression property)

| # | Test | Function under test | Status |
|---|------|---------------------|--------|
| 1 | Finite coefficient and finite positive SE: valid interval | `hac_ci_from_stats` | Written |
| 2 | SE = +Inf: invalid interval | `hac_ci_from_stats` | Written |
| 3 | SE = -Inf: invalid interval | `hac_ci_from_stats` | Written |
| 4 | SE = NaN: invalid interval | `hac_ci_from_stats` | Written |
| 5 | SE = 0: invalid interval | `hac_ci_from_stats` | Written |
| 6 | Negative finite SE: invalid interval | `hac_ci_from_stats` | Written |
| 7 | Infinite coefficient with finite SE: invalid interval | `hac_ci_from_stats` | Written |
| 8 | NaN coefficient: invalid interval | `hac_ci_from_stats` | Written |
| 9 | Finite values whose computed endpoint overflows: invalid interval | `hac_ci_from_stats` | Written |
| 10 | Explicit valid_mask=True with [-Inf, +Inf]: still invalid | `_coverage_from_ci` | Written |
| 11 | Explicit valid_mask=True with NaN bounds: still invalid | `_coverage_from_ci` | Written |
| 12 | lo > hi: invalid interval | `_coverage_from_ci` | Written |
| 13 | Ordinary finite interval containing true parameter: covered | `_coverage_from_ci` | Written |
| 14 | Ordinary finite interval not containing true parameter: non-covered | `_coverage_from_ci` | Written |
| 15 | Invalid interval remains in denominator: coverage = covered/total | `_coverage_from_ci` | Written |
| 16 | Critical regression property: beta=0.5, SE=+Inf → valid=0, covered=0, invalid=1, coverage=0.0 | `hac_ci_from_stats` + `_coverage_from_ci` | Written |
| 17 | SE=+Inf invalid at all three confidence levels | `hac_ci_from_stats` | Written |
| 18 | `hac_confidence_intervals()` (stats_ac.py) mirrors the same fix | `hac_confidence_intervals` | Written |
| 19 | Import guard: tests import from candidate modules, not canonical code | N/A | Written |

All tests test all three confidence levels (90/95/99) where relevant.

---

## Static review summary

The test file was reviewed statically for correctness:

1. **All 15 required test cases are present** (F-01 §4.2 items 1–15).
2. **Critical regression property tested**: beta=0.5, SE=+Inf → valid=0,
   covered=0, invalid=1, coverage=0.0, at all three confidence levels.
3. **`_coverage_from_ci()` tested independently** with an explicitly true
   supplied validity mask and infinite bounds (tests 10, 11, 16, 19).
4. **`hac_confidence_intervals()` from stats_ac.py tested** with the same SE=+Inf
   case (tests 18, 19), confirming the duplicated API fix.
5. **No DGP functions, bootstrap methods, seeds, runners, or production
   services** are used — only synthetic values and `numpy`.
6. **Tests are deterministic** — no randomness, no timestamps, no external data.

---

## Expected results (when executed)

For the critical regression case (beta=0.5, SE=+Inf):

| Quantity | Expected value |
|----------|----------------|
| valid count | 0 |
| covered count | 0 |
| invalid count | 1 |
| coverage | 0.0 |

For the mixed case (one valid [0.3, 0.7] covering 0.5 + one invalid [-Inf, +Inf]):

| Quantity | Expected value |
|----------|----------------|
| total | 2 |
| valid | 1 |
| invalid | 1 |
| covered | 1 |
| coverage | 0.5 |

---

## Exact reproduction instructions

### Prerequisites

1. A working Python 3.12 interpreter with `numpy` and `pytest` installed.
   (The project venv at `D:\ft_userdata\.venv` is currently broken — its
   `python.exe` references a non-existent path.)

2. The candidate directory must be accessible:
   ```
   D:\ft_userdata\AC11_F01_HAC_FINITE_CI_REMEDIATION_CANDIDATE_2027-01-01\
   ```

3. The `ac11_common` module must be importable (it is a dependency of
   `stats_ac_ci.py` and `stats_ac.py`). It exists locally in the project
   workspace.

### Run command

From the candidate directory:

```powershell
Set-Item -Path env:PYTHONDONTWRITEBYTECODE -Value "1"
python -B -m pytest tests/test_f01_hac_finite_ci.py -v
```

Or using the project venv (once repaired):

```powershell
D:\ft_userdata\.venv\Scripts\python.exe -B -m pytest tests/test_f01_hac_finite_ci.py -v
```

### Verification checklist after execution

- [ ] All 19 test functions collected and executed.
- [ ] Zero failures, zero errors.
- [ ] `tests/test_f01_hac_finite_ci.py` passes at all three confidence levels
      (90/95/99) where relevant.
- [ ] No `__pycache__` or `.pyc` files created in the source tree
      (enforced by `-B` and `PYTHONDONTWRITEBYTECODE=1`).
- [ ] Temporary outputs kept outside the repository.

---

## Notes

- The candidate `stats_ac_ci.py` and `stats_ac.py` import `ac11_common` at
  module level. The test file adds `candidate/` to `sys.path` before importing,
  ensuring the candidate copies are tested (not the RC2 canonical code).
- `scipy.stats` is imported lazily via `_LazyStatsProxy` in both modules; if
  `scipy` is unavailable, normal-approximation critical values are used as a
  fallback (documented limitation in the source).
- No bytecode/cache directories should be created in the source tree when run
  with `python -B` and `PYTHONDONTWRITEBYTECODE=1`.
