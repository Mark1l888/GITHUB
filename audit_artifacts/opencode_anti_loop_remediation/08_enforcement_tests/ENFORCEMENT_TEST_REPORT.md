# Anti-Loop enforcement tests — rerun from published remediation source

## Isolation

The published suite hardcodes **live** paths. To avoid touching active Research
state, exact copies were made under:

```
C:\Users\HYBRID_Research\AppData\Local\Temp\opencode\al_tests_isolated
```

Patched variables (isolated copies only; published source unchanged):

```
$GUARD      = ...\al_tests_isolated\loop-guard\loop-guard.ps1
$OUTDIR     = ...\al_tests_isolated\results
$STATE_FILE = ...\al_tests_isolated\loop-guard\loop_guard_state.json
backup scan = ...\al_tests_isolated\loop-guard
```

The guard was copied from
`audit_artifacts/opencode_anti_loop_remediation/01_loop-guard/loop-guard.ps1`
on the published remediation commit.

## Command and result

```
powershell.exe -NoProfile -ExecutionPolicy Bypass -File run_comprehensive_tests.ps1
```

- Exit code: **0**
- Tests passed: **25 / 25**
  - 20 comprehensive scenarios (Tests 1–20)
  - 5 regression tests (A-reg, B-reg, C-reg, D-reg, F-reg)
- stdout/stderr and per-test JSON results are in `clean/`.
- `OVERALL: ALL TESTS PASSED`

Scenarios covered include: repeated identical assistant messages; whitespace/
timestamp-only changes; identical tool calls and errors; distinct errors from the
same tool; same error from different tools; successful and failed recovery; new
cycle after `LOOP_RESOLVED`; parent→child A→child B cycles; legitimate background
polling; worker completion; owner STOP priority; concurrent sessions; nested tool
input canonicalization; corrupt/empty state backup; next-independent-task
transition.

## Bug injection proof

An isolated copy of the guard was deliberately modified:

```
$ERROR_RETRY_LIMIT = 3  ->  99   # INJECTED BUG
```

Same suite, isolated bug copy:

- Exit code: **1**
- Failed assertion: `e3 at_limit=true` expected `True`, actual `False`
- Test 5 reported `FAIL (exit 1)`, `OVERALL: SOME TESTS FAILED`

Artifacts in `bug_injected/`. This establishes that a required assertion failure
produces a non-zero exit code and that the suite detects a deliberately introduced
defect rather than always passing.

## Note on enforcement scope

These tests exercise the detector functions directly (no mocks for guard logic)
and deliberately do **not** rely on manually calling `Block-Subtask` as proof of
automatic blocking, nor on manually calling `Record-Progress` on every monitoring
tick as proof that background monitoring cannot trigger false positives. Runtime
enforcement via host hooks is evidenced separately in `../07_live_runtime/`.
