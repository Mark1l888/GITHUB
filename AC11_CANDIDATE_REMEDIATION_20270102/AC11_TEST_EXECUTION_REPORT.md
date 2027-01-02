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
| Working directory (run) | `D:\ft_userdata\ac11_align_work\GITHUB` |
| Bytecode | `-B` / `PYTHONDONTWRITEBYTECODE=1` (no `__pycache__` or `.pyc` created) |

The project `.venv` at `D:\ft_userdata\.venv` was NOT used
(`Scripts\python.exe` references a non-existent `python.exe`). The AppData
`python3.exe` was NOT used (STATUS_DLL_NOT_FOUND, exit 0xC0000135). No packages
were installed or repaired.

## 2. Command executed

```
py -m pytest <candidate_dir>\tests\ -v
```

Run from `D:\ft_userdata\ac11_align_work\GITHUB` with `AC11_CANDIDATE_REMEDIATION_20270102` as
the candidate directory (test modules insert `../source` and `../02_SOURCE_CODE`
into `sys.path` for the candidate and canonical-read-only modules respectively).

## 3. Results (verbatim from pytest)

```
================= 1 failed, 52 passed, 1 warning in 4.60s ==================
```

- Collected: 53
- Passed: 52
- Failed: 1
- Errors: 0
- Skipped: 0
- Process exit code: 1

NOTICE: This run did NOT pass (exit code 1). One test failed:
  `AC11_CANDIDATE_REMEDIATION_20270102/tests/test_f05_gate_import_identity.py::test_load_real_experiment_gate_is_deterministic_and_fail_closed`
Reason: `load_real_experiment_gate()` resolved the real
`ac11_experiment_gate.ExperimentGate` class because
`D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` exists
outside the cloned repo, instead of returning `None` as the fail-closed
assertion expects. This makes the F-05 import-identity test
environment-dependent; it is recorded honestly and NOT remediated and NOT
claimed as a pass. The complete raw output is captured in
`AC11_RUNTIME_EVIDENCE/test_execution_53_out.utf8.txt` (authoritative).

Warning: `PytestRemovedIn10Warning: _pytest.python.CallSpec2 has been renamed
to CallSpec` (pytest plugin deprecation notice; unrelated to the code under
test).

## 4. Per-file results

| Test file | Cases | Status |
|-----------|-------|--------|
| `tests/test_aud08_non_finite_se.py` | 13 | PASSED |
| `tests/test_aud08_production_path.py` | 10 | PASSED |
| `tests/test_aud09_infinite_bounds.py` | 10 | PASSED |
| `tests/test_aud10_shape_broadcasting.py` | 9 | PASSED |
| `tests/test_f02_quality_validation.py` | 4 | PASSED |
| `tests/test_f05_gate_import_identity.py` | 3 | 2 PASSED / 1 FAILED |
| `tests/test_f06_seed_policy.py` | 4 | PASSED |
| **Total** | **53** | **52 PASSED / 1 FAILED** |

Full captured output: `AC11_RUNTIME_EVIDENCE/test_execution_53_out.utf8.txt` (authoritative 53-test runtime output; UTF-8, no BOM).

## 4.5 Captured-output artifact distinction

The following three runtime-evidence artifacts exist under
`AC11_RUNTIME_EVIDENCE/`, and they are NOT interchangeable:

1. `AC11_RUNTIME_EVIDENCE/test_execution_full_out.txt` — the historical
   43-test baseline log (UTF-16 LE with BOM, 13751 bytes). Preserved
   byte-for-byte as historical evidence; NOT relabelled as the 53-test run.
2. `AC11_RUNTIME_EVIDENCE/test_execution_full_out.utf8.txt` — the UTF-8
   readability derivative (no BOM, 14016 bytes) of the historical 43-test log
   above; labelled as a decoded copy.
3. `AC11_RUNTIME_EVIDENCE/test_execution_53_out.utf8.txt` — the new actual
   53-test runtime output (UTF-8, no BOM, 12566 bytes). This is the
   authoritative runtime artifact for the current 53-test result and is the
   capture referenced by this report.

Independent-critic reproduction: NOT claimed. Re-running the same local test
suite in this environment is not independent reproduction; the independent
critic's own verification is documented separately in the critic's report and
is not reproduced here.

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
outside the package directory (verified by running from `D:\ft_userdata\ac11_align_work\GITHUB`).
The F-05 gate loader uses `__file__`-based path resolution (CWD-independent).
No test depends on the current working directory.

## 7. Evidence

- `AC11_RUNTIME_EVIDENCE/test_execution_full_out.txt` — historical 43-test
  baseline log (UTF-16 LE with BOM, 13751 bytes), preserved byte-for-byte;
  NOT the current 53-test run.
- `AC11_RUNTIME_EVIDENCE/test_execution_full_out.utf8.txt` — UTF-8 readability
  derivative (no BOM, 14016 bytes) of the historical 43-test log above;
  labelled as a decoded copy.
- `AC11_RUNTIME_EVIDENCE/test_execution_53_out.utf8.txt` — new actual 53-test
  runtime output (UTF-8, no BOM, 12566 bytes); the authoritative runtime
  artifact for the current test result (SHA-256
  `DB33528B9A8CB58644B2A63E58DAAEC4533760538481D215E3E25F7FDFB2D242`).
- Source under test: `source/stats_ac.py` (SHA-256
  `D14995CC010555C6D1BBE167CF077D609FD085342C52022926E42AB4C6D490FD`) and
  `source/stats_ac_ci.py` (SHA-256
  `89AF3B28E2D901C8A44B6A14C6E080527DD02470B20DD7D7D76E4E87A97A9206`).
