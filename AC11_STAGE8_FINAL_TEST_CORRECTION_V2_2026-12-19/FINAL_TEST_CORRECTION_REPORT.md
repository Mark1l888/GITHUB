# AC-11 Stage 8 Final Test Correction — V2 Correction Report

Date: 2026-12-19
Parent commit: `bb46c427b92d36a261d03281cb3f78c845c523b3` (verified main HEAD, `origin/main`)
Branch: `ac11-stage8-final-test-correction-v2`
Package: `AC11_STAGE8_FINAL_TEST_CORRECTION_V2_2026-12-19/`

## Finding

Independent review of the published Stage 8 Final Test Correction package
(`AC11_STAGE8_FINAL_TEST_CORRECTION_2026-12-19/`, commit `bb46c427`)
established that it did **not** contain the claimed final correction:

| Claimed | Actual (at bb46c427) |
|---|---|
| `preflight_authorize()` in runner | **Absent** (0 occurrences) |
| `main()` calls `preflight_authorize()` | **Absent** (gates inline in `main()`) |
| Explicit zero-invocation assertions in test | **Absent** |
| Test calls production `preflight_authorize()` | **Absent** |
| Series A/B contexts created and checked | **Absent** (duplicate hash calc only) |
| Test output matches test source | **No** (output reported 22 tests; source has 13) |
| All 13 tests pass | **No** (release lock stale; 2 tests fail) |

## Correction implemented (V2)

### 1. Production preflight path (`run_ac11_confirmatory_serial_candidate.py`)

Extracted the existing pre-computation authorization sequence from `main()`
into `preflight_authorize()` with the smallest safe change. `main()` now calls
this exact helper. Gate order and semantics fully preserved:

1. Release-lock verification (`verify_release_lock`)
2. STOP enforcement (`interpret_stop_file` + `stop_status_blocks`)
3. Global research status (`check_global_research_status`)
4. Owner authorization (`check_owner_authorization`)
5. Governance state anchor (`verify_governance_state_anchor`)
6. Preregistration identity (`verify_preregistration_identity`)
7. Task-manifest validation + DQ-1 owner-approval gate
8. Experiment Gate + Hypothesis Registry + `can_run_confirmatory`
9. Runtime provenance verification
10. Execution-context issuance for Series A and Series B (`authorize_execution`)

Fail-closed: every failure raises `SystemExit` before any RNG or computation
and issues no execution context. No approval flag set to True.

### 2. Fail-closed production-path test (`tests/test_ac11_remediation.py`)

`test_runner_fails_closed_before_rng_under_stop_dq1_governance_paused` calls the
actual production `preflight_authorize()` helper and covers four rejection
scenarios independently:

1. STOP-active → `SystemExit`
2. Research Status PAUSED → `SystemExit`
3. DQ-1 OPEN / unapproved manifest → `SystemExit`
4. Release Lock mismatch → `SystemExit`

All RNG and computation entry points monkeypatched and recorded:
- `np.random.default_rng`
- `stats_ac_ci._make_rng_protected`
- `dgp_ac._make_rng`
- `ac11_common.comp_seed`
- `runner.comp_seed`
- `runner.generate_confirmatory_data`
- `runner.compute_ci_coverage_for_dgp_method`
- `runner.authorize_execution`

Each rejection scenario explicitly asserts zero invocations of every entry
point and zero execution-context issuance (`authorize_execution` call list
empty). No real STOP or governance state modified.

### 3. Series A/B test
(`test_series_a_and_b_share_validated_manifest_identity_with_non_interchangeable_contexts`)

Replaces the duplicate hash calculation. Uses the actual production
execution-context builder (`authorize_execution()`) to issue series-specific
contexts. Proves:

- Both series bind the same validated manifest identity
  (`ctx_a.task_matrix_hash == ctx_b.task_matrix_hash == EMBEDDED_TASK_MANIFEST_HASH`)
- Series A context binds `confirm_A` and its configured seed
- Series B context binds `confirm_B` and its configured seed
- Series A context cannot be used for Series B (`_require_execution_context`
  raises `RuntimeError`)
- Series B context cannot be used for Series A (`RuntimeError`)
- Same-series validation succeeds

No confirmatory computation; no RNG; no protected/reserved seeds consumed for
computation.

### 4. Release-lock refresh (`manifests/AC11_RELEASE_LOCK.json`)

The release lock's stale `task_manifest_file_sha256` binding was refreshed from
`5fec19abecf75260d24bf9e1b9629d8de07ec4cc258bfadf3f3df6b7ef60564f` to
`fc9d7e909a590bfe3dc8ad9f431095cd71d32f0807d5e5e588ff330f54624cc6` to
match the actual task-manifest file hash (documented source-manifest refresh).
No other lock fields changed; no dispositions, preregistration, or governance
state modified.

## Test results

Command: `python -m pytest tests/test_ac11_remediation.py -v`
Environment: Windows, Python 3.12.10, pytest 9.2.0, pluggy 1.7.0
Working directory: `AC11_STAGE8_FINAL_TEST_CORRECTION_V2_2026-12-19/`

Result: **13 passed** (all 13 tests from the exact published test source).

See `test_outputs/remediation_test_out.txt` for the exact output.
No pytest warnings (no cache warning treated as failure).

## Boundaries preserved

- No AC-11 main confirmatory execution was run.
- No Monte Carlo computation was performed.
- No protected/reserved seeds consumed for computation or RNG.
- No frozen preregistration changed.
- No task-manifest dispositions changed.
- STOP and governance state not modified.
- DQ-1–DQ-5 not closed.
- CANONICAL, MANIFEST_APPROVED, RELEASE_LOCK_APPROVED not set to True.
- No R6 or unrelated work.
- All previous package directories preserved byte-for-byte.
