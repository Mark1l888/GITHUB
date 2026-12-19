# AC-11 Stage 8 Final Test Correction — V2 (Additive)

Directory: `AC11_STAGE8_FINAL_TEST_CORRECTION_V2_2026-12-19/`
Parent commit: `bb46c427b92d36a261d03281cb3f78c845c523b3` (verified main HEAD on `origin/main`)
Branch: `ac11-stage8-final-test-correction-v2`

## What this package contains

This is an **additive** publication directory. It adds a new package alongside
the existing `AC11_STAGE8_FINAL_TEST_CORRECTION_2026-12-19/` package and does
not modify any existing repository files. All previous package directories
(Stage 7, Stage 8 Integrity Remediation, and the first Final Test Correction)
remain unchanged.

Contents:

- `corrected_candidate/` — the corrected AC-11 CI-only confirmatory serial
  candidate source (runner + support modules).
- `tests/test_ac11_remediation.py` — 13 deterministic remediation tests.
- `manifests/` — release lock, source manifest, task manifest, preregistration.
- `governance/` — Owner Decisions Log (ratified + historical).
- `test_outputs/remediation_test_out.txt` — exact test output from the exact
  published test source.
- `SHA256SUMS.txt` — SHA-256 integrity checksums for every file in this package.
- `FINAL_TEST_CORRECTION_REPORT.md` — concise correction report.
- `README.md` — this file.

## Correction summary

The independently reviewed Stage 8 Final Test Correction package
(`AC11_STAGE8_FINAL_TEST_CORRECTION_2026-12-19/`, published at commit
`bb46c427`) was found **not** to contain the claimed final correction:

- The runner did **not** contain `preflight_authorize()`.
- The test source did **not** contain the explicit RNG/computation/context
  zero-invocation assertions.
- The Series A/B test calculated the same semantic hash twice from the same
  records without creating and checking distinct execution contexts.
- The published test output (22 old Stage 7 tests) did not match the published
  test source (13 Stage 8 tests).
- In fact, the published tests did **not** pass: the release lock was stale
  (task-manifest file-hash binding did not match the actual manifest file),
  causing `test_correct_manifest_passes_structural_integrity` and the Series A/B
  context test to fail.

This V2 package implements the narrowly scoped correction on top of the
verified main HEAD `bb46c427`:

1. **Corrected production preflight path** — extracted the existing
   pre-computation authorization sequence into `preflight_authorize()`; `main()`
   calls this exact helper. All gate order and semantics preserved:
   release lock, STOP, global research status, owner authorization, governance
   anchor, preregistration, task-manifest validation and DQ-1 approval,
   Experiment Gate, Hypothesis Registry, runtime provenance, execution
   authorization. Fail-closed: every failure rejects before any RNG or
   confirmatory computation; no execution context is issued on failure. No
   approval flag is set to True.

2. **Corrected fail-closed production-path test** — calls the actual
   `preflight_authorize()` production helper and covers the four rejection
   scenarios independently (STOP-active, Research Status PAUSED, DQ-1 OPEN /
   unapproved manifest, Release Lock mismatch). All RNG and computation entry
   points are monkeypatched and recorded; each rejection scenario explicitly
   asserts zero invocations of every entry point and zero execution-context
   issuance. No real STOP or governance state is modified.

3. **Corrected Series A/B test** — replaces the duplicate hash calculation.
   Uses the actual production execution-context builder (`authorize_execution()`)
   to issue series-specific contexts. Proves both series bind the same validated
   manifest identity, Series A binds `confirm_A` and its configured seed,
   Series B binds `confirm_B` and its configured seed, Series A cannot be used
   for Series B, Series B cannot be used for Series A, and same-series
   validation succeeds. No confirmatory computation; no protected/reserved
   seeds consumed.

4. **Release-lock refresh** — the release lock's stale
   `task_manifest_file_sha256` binding was refreshed to match the actual
   task-manifest file hash (documented source-manifest refresh). No other
   lock fields were changed; no dispositions, preregistration, or governance
   state was modified.

## Test results

Command: `python -m pytest tests/test_ac11_remediation.py -v`
Environment: Windows, Python 3.12.10, pytest 9.2.0, pluggy 1.7.0

Result: **13 passed** (all 13 tests from the exact published test source).

See `test_outputs/remediation_test_out.txt` for the exact output.

## Boundaries preserved

- No AC-11 main confirmatory execution was run.
- No Monte Carlo computation was performed.
- No protected/reserved seeds (555774268, 2026112704) were consumed for
  computation or RNG; they appear only as inert provenance fixture values.
- No frozen preregistration was changed.
- No task-manifest dispositions were changed.
- No Release Lock v2 bindings were changed except the stale
  `task_manifest_file_sha256` refresh documented above.
- STOP and governance state were not modified.
- DQ-1–DQ-5 were not closed.
- CANONICAL, MANIFEST_APPROVED, RELEASE_LOCK_APPROVED were not set to True.
- No R6 or unrelated work was undertaken.
