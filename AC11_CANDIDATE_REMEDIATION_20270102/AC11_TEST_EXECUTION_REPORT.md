# HYBRID AC-11 — Test Execution Report (AC11_TEST_EXECUTION_REPORT.md)

**Program:** AC-11 Comprehensive Remediation and Reconciliation
**Date:** 2027-01-02
**Repository:** https://github.com/Mark1l888/GITHUB
**Base commit:** `20fa8437` (parent `c37545c3` = reviewed F-01 HEAD)
**Candidate:** `AC11_CANDIDATE_REMEDIATION_20270102/` (non-canonical; canonical trees unmodified)

## 1. Execution environment (verbatim)

| Item | Value |
|------|-------|
| Interpreter | Python 3.12.10 (via Windows `py` launcher, `C:\Program Files\Python312\python.exe`) |
| Implementation | CPython (MSC v.1943 64 bit AMD64) |
| Platform | win32 |
| pytest | 9.2.0 |
| NumPy | 2.5.5 |
| SciPy | 1.18.1 |
| Working directory (run) | `D:\ft_userdata\GITHUB` |
| Bytecode | `-B` / `PYTHONDONTWRITEBYTECODE=1` (no `__pycache__` or `.pyc` created) |

The project `.venv` at `D:\ft_userdata\.venv` was NOT used
(`Scripts\python.exe` references a non-existent `python.exe`). The AppData
`python3.exe` was NOT used (STATUS_DLL_NOT_FOUND, exit 0xC0000135). No packages
were installed or repaired.

## 2. Command executed

```
py -m pytest <candidate_dir>\tests\ -v
```

Run from `D:\ft_userdata\GITHUB` with `AC11_CANDIDATE_REMEDIATION_20270102` as
the candidate directory (test modules insert `../source` and `../02_SOURCE_CODE`
into `sys.path` for the candidate and canonical-read-only modules respectively).

## 3. Results (verbatim from pytest)

```
========================= 53 passed, 1 warning in 3.58s =========================
```

- Collected: 53
- Passed: 53
- Failed: 0
- Errors: 0
- Skipped: 0
- Process exit code: 0

Warning: `PytestRemovedIn10Warning: _pytest.python.CallSpec2 has been renamed
to CallSpec` (pytest plugin deprecation notice; unrelated to the code under
test).

## 4. Per-file results

| Test file | Cases | Status |
|-----------|-------|--------|
| `tests/test_aud08_non_finite_se.py` | 12 | PASSED |
| `tests/test_aud08_production_path.py` | 10 | PASSED |
| `tests/test_aud09_infinite_bounds.py` | 9 | PASSED |
| `tests/test_aud10_shape_broadcasting.py` | 11 | PASSED |
| `tests/test_f02_quality_validation.py` | 4 | PASSED |
| `tests/test_f05_gate_import_identity.py` | 3 | PASSED |
| `tests/test_f06_seed_policy.py` | 5 | PASSED |
| **Total** | **53** | **PASSED** |

Full captured output: `AC11_RUNTIME_EVIDENCE/test_execution_full_out.txt`.

## 5. Scope discipline (what was NOT executed)

Consistent with the assignment constraints:
- No AC-11 confirmatory / serial / parallel runner execution.
- No Monte Carlo, calibration, or power simulations.
- No Experiment Gate, Hypothesis Registry, or HoldoutGuard invocation.
- No confirmatory seeds generated, allocated, or printed.
- No Protected Holdout access.
- No orders or exchange API activity.
- No production configuration changes.

Tests use manually supplied synthetic arrays only (isolated helper and
function-level behavior), matching the targeted-audit synthetic-check approach.

## 6. External-CWD (path-independence) note

The AUD-08/AUD-09/AUD-10 tests import the candidate `source/` modules via
`__file__`-based `sys.path` insertion, so they execute correctly from a CWD
outside the package directory (verified by running from `D:\ft_userdata\GITHUB`).
The F-05 gate loader uses `__file__`-based path resolution (CWD-independent).
No test depends on the current working directory.

## 7. Evidence

- `AC11_RUNTIME_EVIDENCE/test_execution_full_out.txt` — complete captured pytest
  output (command, counts, exit code).
- Source under test: `source/stats_ac.py` (SHA-256
  `D14995CC010555C6D1BBE167CF077D609FD085342C52022926E42AB4C6D490FD`) and
  `source/stats_ac_ci.py` (SHA-256
  `89AF3B28E2D901C8A44B6A14C6E080527DD02470B20DD7D7D76E4E87A97A9206`).
