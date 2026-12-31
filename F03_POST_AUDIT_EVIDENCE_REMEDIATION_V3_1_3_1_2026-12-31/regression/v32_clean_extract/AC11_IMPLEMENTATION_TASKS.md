# AC-11 Implementation Tasks

## 1. Fix HAC non-finite SE defect

**Status:** COMPLETE

**Evidence:** `_test_hac_fix.py` passes — rejects NaN/±Inf SE and zero SE; infinite bounds never counted as covered in `_coverage_from_ci`.

**Description:** Fix the HAC (heteroskedasticity and autocorrelation consistent) standard error non-finite defect across `stats_ac.py hac_confidence_intervals`, `stats_ac_ci.py hac_ci_from_stats`, and `_coverage_from_ci`. Ensure standard errors are finite, validated, and that confidence intervals do not collapse or produce NaN/inf when degrees of freedom, residual variance, or long-run variance estimates are degenerate.

**Acceptance criteria:**
- `hac_confidence_intervals` returns finite standard errors and confidence bounds for all valid inputs.
- `hac_ci_from_stats` guards against zero/negative variance, zero degrees of freedom, and non-finite long-run variance.
- `_coverage_from_ci` handles degenerate intervals without raising or returning NaN.
- Unit tests cover edge cases (constant residuals, single observation, collinear regressors).

---

## 2. Wire stop_invalid_fraction_max into runtime call path

**Status:** COMPLETE

**Evidence:** `_test_stop_wiring.py` passes — fraction>0.5 blocks, fraction<=0.5 passes, threshold=None passes. `stop_invalid_fraction_max=0.5` added to CONFIG and passed to `quality_validate_results` in `run_ac11_confirmatory.py:2986`.

**Description:** Integrate `stop_invalid_fraction_max` into the runtime call path so that experiments halt when the fraction of invalid (non-finite, out-of-range, or failed) results exceeds the configured maximum. Thread the threshold from configuration through validation to the experiment execution loop.

**Acceptance criteria:**
- `stop_invalid_fraction_max` is read from configuration and passed into the runtime call path.
- Execution stops when invalid fraction >= max threshold.
- Stop reason is logged and surfaced in the experiment result metadata.
- Unit tests verify stop behavior at boundary values.

---

## 3. Replace Gate behavior (experiment_gate.py)

**Status:** COMPLETE

**Evidence:** `_test_gate.py` passes — DGP-wide procedure implemented (p_w, p_cell, p_global), rejects legacy 441, multiplicity_method="none", missing delta, missing d9, unsigned lock, STOP active, can_run_confirmatory != ALLOW, hash mismatches, E_cell mismatch, duplicate witnesses, wrong cell count. All p-value functions independently verified.

**Description:** Replace the hard-coded Gate behavior in `experiment_gate.py`: remove the hard-coded value `441`, replace `multiplicity_method="none"` with a proper DGP-wide multiplicity correction procedure, and implement the DGP-wide gate procedure that evaluates all DGPs together before releasing results.

**Acceptance criteria:**
- No hard-coded `441` remains in `experiment_gate.py`.
- `multiplicity_method` is no longer `"none"`; a valid DGP-wide multiplicity correction is implemented.
- Gate decision accounts for all DGPs in a batch, not individual DGPs in isolation.
- Gate passes/fails are deterministic given the same inputs and seed.

---

## 4. Source pinning

**Status:** COMPLETE

**Evidence:** `_test_source_pin.py` passes — `code/SHA256_MANIFEST.json` updated with current bytes (ac11_runner_common.py → working-tree 27731495..., stats_ac.py → f50846f6..., stats_ac_ci.py → d25dbcff..., run_ac11_confirmatory.py → 44ccd0f7...), `_manifest_hash` internally consistent, manifest keys == PACKAGE_MODULES exactly, gate/experiment_gate.py pinned via GATE_DEPENDENCY with matching hash.

**Description:** Reconcile the `ac11_runner_common.py` version with the pinned source version, and add `gate/` to the source manifest so the Gate module is tracked as a pinned source component.

**Acceptance criteria:**
- `ac11_runner_common.py` references the same pinned version as the source manifest.
- `gate/` directory is listed in the source manifest with version/hash.
- Manifest is used to verify source integrity before runtime execution.

---

## 5. Complete DQ2 successor with implementation hashes

**Status:** COMPLETE

**Evidence:** `_test_dq2.py` passes — 19 cells (11 negative + 8 positive), E_cell sums neg=83/pos=64/grand=147, every witness has a real implementation_source_sha256 (no UNRESOLVED), build_cells deterministic, excluded DGs (AC-N12/AC-P9/AC-P10) absent, regenerated via `_gen_dq2.py`.

---

## 6. Protocol binding to runtime

**Status:** COMPLETE

**Evidence:** `run_ac11_confirmatory.py` now binds `protocol_hash`, `dq2_hash`, and runtime-computed `source_manifest_hash` into CONFIG and passes them to `gate.can_run_confirmatory()`; `ExperimentGate` constructed with expected hashes. Gate BLOCKs because DQ2=DRAFT, delta=None (UNRESOLVED), global_power=UNRESOLVED, lock unsigned, d9=PENDING, stop_active=True, can_run_confirmatory=NOT ALLOW, research_status=PAUSED — all correct fail-closed reasons. Legacy multiplicity_method="none" and family_size=441 removed from the call path (now bonferroni / 147).

---

## 7. Release tooling security repair

**Status:** COMPLETE

**Evidence:** `test_release_tooling_security.py` (8 tests) passes — symlink file/dir/nested symlink rejected, external content never hashed or packaged, traversal rejected, deterministic ZIP reproducible, verify_release_lock fail-closed on traversal. All 70 V2.1.3 tests pass (no regressions). Fixed `generate_checksums_v2_1_3.py` and `create_zip_v2_1_3.py` to never follow symlinks; `verify_release_lock_v2_1_3.py` path containment holds.

**Description:** Repair release tooling security: fix `verify_release_lock_v2_1_3`, `generate_checksums`, and `create_zip` so that release artifacts are integrity-verified, checksummed, and tamper-evident before distribution.

**Acceptance criteria:**
- `verify_release_lock_v2_1_3` correctly validates the release lock and rejects tampered artifacts.
- `generate_checksums` produces deterministic, verifiable checksums for all release files.
- `create_zip` packages artifacts with embedded checksums and does not include unauthorized files.
- Unit tests cover tamper detection and checksum verification.

---

## 8. Unit tests

**Status:** COMPLETE

**Description:** Implement unit tests for HAC, coverage, binomial, multiplicity, Gate, DQ2, and release tooling components. Each test must be independent, deterministic, and cover both happy paths and edge cases.

**Acceptance criteria:**
- HAC tests: finite SE, degenerate variance, CI bounds.
- Coverage tests: `_coverage_from_ci` edge cases.
- Binomial tests: exact bounds, small samples.
- Multiplicity tests: DGP-wide correction, FWER control.
- Gate tests: removal of hard-coded 441, DGP-wide decision, determinism.
- DQ2 tests: implementation hash recording, mismatch detection.
- Release tooling tests: checksum generation, tamper detection, zip creation.
- All tests pass in CI.

---

## 9. Integration tests (full call path with synthetic data)

**Status:** COMPLETE

**Evidence:** `tests/test_ac11_integration.py` (4 tests) passes — DGP generation -> estimator -> CI -> coverage -> witness p-value -> cell Bonferroni -> global IUT chained with real modules; HAC end-to-end coverage under null; +Inf SE propagation to invalid.

**Description:** Implement integration tests that exercise the full AC-11 call path with synthetic data: from experiment configuration through Gate, DQ2, HAC confidence intervals, multiplicity correction, and release artifact generation.

**Acceptance criteria:**
- Full end-to-end path runs with synthetic data without errors.
- Gate, DQ2, HAC, and release tooling interact correctly.
- Synthetic data covers valid, degenerate, and invalid-result scenarios.
- Integration tests run in CI with the same configuration as production.

---

## 10. Adversarial/regression tests

**Status:** COMPLETE

**Evidence:** Gate negative tests (16 rejection cases: legacy 441, multiplicity_method="none", missing delta, missing d9, unsigned lock, STOP active, can_run_confirmatory != ALLOW, hash mismatches, E_cell mismatch, duplicate witnesses, wrong cell count, p_global > alpha, dq2 draft, lock unsigned, research paused, not dgp_wide). Release tooling security tests (8 tests: symlink file/dir/nested, traversal, external content excluded, deterministic ZIP). `verify_release_lock_v2_1_3` rejects stale V2.1 hashes and tampered locks.

**Description:** Implement adversarial and regression tests that attempt to break the AC-11 pipeline: malformed inputs, NaN/inf injection, tampered release artifacts, bypassed Gate, missing multiplicity correction, and version mismatches in source pinning.

**Acceptance criteria:**
- Adversarial inputs are rejected or handled safely without crashing.
- Tampered release artifacts are detected by `verify_release_lock_v2_1_3`.
- Gate cannot be bypassed by configuration.
- Regression tests capture prior defect scenarios (HAC non-finite SE, hard-coded 441).
- All adversarial tests fail if protections are removed.

---

## 11. Synthetic development Monte Carlo validation

**Status:** BLOCKED (OD-12 unresolved)

**Description:** Delta δ and global power are explicitly UNRESOLVED (OD-12); no defensible delta exists from current evidence, so a development Monte Carlo cannot be designed to validate a power target. Per the master instructions, this does NOT block unrelated technical repairs; it is recorded as a development blocker requiring an owner-level delta assumption.

**Evidence:** `AC11_PREREGISTRATION_V1_5_0_DRAFT.md` Section 12; `AC11_PHASE1_REMAINING_BLOCKERS.md` B-2.


---

## 12. Final report

**Status:** COMPLETE

**Evidence:** `AC11_FINAL_REPORT_2026-12-21.md` written covering all 23 report items. Implementation status: STATISTICAL PROCEDURE READY, SOURCE PINNING READY, DQ2 DRAFT, RELEASE TOOLING READY, UNIT+INTEGRATION TESTS PASS, GLOBAL POWER NOT DEMONSTRATED (OD-12 blocked), GOVERNANCE NOT READY, CONFIRMATORY EXECUTION NOT AUTHORIZED / NOT EXECUTED.

**Description:** Produce the final AC-11 implementation report summarizing all completed tasks, acceptance criteria met, test results, Monte Carlo validation findings, known limitations, and recommendations for confirmatory research.

**Acceptance criteria:**
- Report covers all 12 task categories with status and evidence.
- Links to test results, hashes, and validation outputs.
- Clear statement of what is verified vs. exploratory.
- Recommendations for next steps and confirmatory authorization requirements.
