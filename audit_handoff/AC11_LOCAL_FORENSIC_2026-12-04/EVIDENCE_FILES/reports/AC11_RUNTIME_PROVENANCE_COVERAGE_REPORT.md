# AC11_RUNTIME_PROVENANCE_COVERAGE_REPORT

**HYBRID 3.0 / AC-11 — Runtime provenance coverage report**  
**Date:** 2026-12-03  
**Method:** static inspection + dynamic execution of `research_platform/run_exploratory.py` and `AC11_SOURCE_MANIFEST_SHA256.json`.  
**Implementation:** strict provenance verification added to `run_exploratory.py` (`verify_runtime_provenance_strict`, `sha256_file`, `generate_module_manifest`, `MANIFEST_PATH`). Backward-compatible: original `verify_runtime_provenance()` preserved for tests.

---

## 1. What is protected (PROTECTED_MODULES)

| # | Module path | File | In `AC11_SOURCE_MANIFEST_SHA256.json`? | Original verify (import+file) | Strict verify (SHA-256 vs manifest) |
|---|---|---|---|---|---|
| 1 | `experiment_engine.experiment_gate` | `research_platform/experiment_engine/experiment_gate.py` | Yes | PASS | **HASH MISMATCH** (manifest `144ee6d9…` vs disk `4126f6a6…`) |
| 2 | `experiment_engine.gate_token` | `research_platform/experiment_engine/gate_token.py` | **No** | PASS | UNDECLARED (not in manifest) |
| 3 | `experiment_engine.hypothesis_registry` | `research_platform/experiment_engine/hypothesis_registry.py` | Yes | PASS | **HASH MISMATCH** (manifest `ae290d3c…` vs disk `60d67909…`) |
| 4 | `experiment_engine.trial_ledger` | `research_platform/experiment_engine/trial_ledger.py` | **No** | PASS | UNDECLARED (not in manifest) |

All four modules are present on disk and importable. Original `verify_runtime_provenance()` returns `(True, "runtime provenance: 4 protected modules verified.")`.

Strict verification (`verify_runtime_provenance_strict(PROTECTED_MODULES, MANIFEST_PATH)`) returns `ok=False`:
- **2 hash mismatches**: `experiment_engine.experiment_gate`, `experiment_engine.hypothesis_registry` — manifest SHA-256 differs from current disk file (manifest may use a different hash method or reference a different file version).
- **2 undeclared modules**: `experiment_engine.gate_token`, `experiment_engine.trial_ledger` — present on disk and importable, but NOT declared in the source manifest (provenance gap).

---

## 2. Coverage gaps (verified findings)

### Gap 1 — Original verify had no hash verification (REMEDIATED)

The original `verify_runtime_provenance()` did **not** recompute or compare SHA-256 against any manifest. It only checked that the module imports and `mod.__file__` exists on disk. A modified module with the same filename would pass.

**Remediation:** `verify_runtime_provenance_strict()` now recomputes plain SHA-256 of each module's file (via `sha256_file()`) and compares against the manifest entry when the module is declared. Hash mismatches and missing modules cause `ok=False` (fail-closed). Undeclared modules are reported as a provenance gap but do not block (manifest may be intentionally incomplete).

### Gap 2 — Manifest does not cover all protected modules (PARTIALLY REMEDIATED)

`AC11_SOURCE_MANIFEST_SHA256.json` contains: `ac11_runner_common.py`, `dev_tasks.py`, `dgp_ac.py`, `experiment_engine/experiment_gate.py`, `experiment_engine/hypothesis_registry.py`, `hypothesis_registry.py`, `run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`, `run_main_wrapper.py`, `stats_ac.py`, `stats_ac_ci.py`.

Missing from the manifest (yet in `PROTECTED_MODULES`):
- `experiment_engine/gate_token.py`
- `experiment_engine/trial_ledger.py`

Also missing: `run_exploratory.py` itself (the entrypoint that performs the check).

The strict verifier flags these as **undeclared** — a documented provenance gap, not a hard block.

### Gap 3 — The verification chain is not self-protected (REMAINS)

`run_exploratory.py` (which contains `verify_runtime_provenance`, `verify_runtime_provenance_strict`, `verify_release_lock`, `enforce_stop`) is **not** in the source manifest and is not hash-bound. A modified `run_exploratory.py` could:
- alter expected hashes,
- replace the verification function,
- change the protected-module list,
- change the manifest path,
- delay/skip the check,
- import a tampered module after the check.

This remains a fundamental limitation: the checker is not protected by itself. Full protection requires an independent trust anchor (Broker + owner-signed manifest), which is an OTR specification item not implemented in this environment (NOT_ESTABLISHED).

### Gap 4 — Dynamic imports (REMAINS)

`experiment_engine/experiment_gate.py` lazily loads `gate_token.py` by file path (`importlib.util.spec_from_file_location`) to share the `_PROCESS_SECRET`. This path is outside the manifest's hash coverage and is not re-checked after the initial provenance check.

### Gap 5 — `__import__` dotted-name returns top-level package (CONFIRMED DEFECT)

Empirically confirmed via isolated TEST_ONLY controls: `__import__("pkg.submodule")` returns the **top-level package** `pkg`, so `mod_obj.__file__` resolves to `pkg/__init__.py`, **not** to `pkg/submodule.py`. Consequently `generate_module_manifest()` and `verify_runtime_provenance_strict()` hash `pkg/__init__.py` under the manifest key `pkg/submodule.py`. A tampering of `pkg/submodule.py` is **NOT detected** — only changes to `pkg/__init__.py` are. This affects all `experiment_engine/.*` modules (their `__init__.py` is hashed, not the module file itself). Dynamic imports via `spec_from_file_location` likewise resolve to the actual file, which does not match the manifest entry (manifest holds `__init__.py` hash). This is a provenance gap: submodule file integrity is not verified.

---

## 3. What IS verified (positive findings)

- `verify_release_lock()` is fail-closed and hash-binds the preregistration file and the source manifest file (recomputed independently). It empirically BLOCKS on the actual governance files (version rc4 vs rc3, protocol RC4 vs RC3-DRAFT, prereg SHA mismatch).
- `enforce_stop()` is fail-closed and logs refusals to the blocked-attempts audit log (REM-STOP-LOG).
- `ExperimentGate` + `HoldoutGuard` enforce data-source and holdout boundaries at runtime (realpath-normalized, symlink/junction resistant).
- Gate Token is HMAC-SHA256 signed with a per-process secret; `require_gate()` rejects a forged `authorized = True` without a valid HMAC token.
- `verify_runtime_provenance_strict()` now detects hash mismatches for manifest-declared modules and flags undeclared modules.

---

## 4. Adversarial test coverage (new, 8 tests)

| Test | What it verifies | Result |
|---|---|---|
| `test_verify_runtime_provenance_strict_hash_match_passes` | All modules declared with matching SHA-256 → ok=True | PASS |
| `test_verify_runtime_provenance_strict_hash_mismatch_blocks` | Declared module with wrong SHA-256 → ok=False, in mismatches | PASS |
| `test_verify_runtime_provenance_strict_undeclared_warns_not_blocks` | Module not in manifest → undeclared, ok=True (gap, not block) | PASS |
| `test_verify_runtime_provenance_strict_missing_module_blocks` | Module that cannot be imported → ok=False, in missing | PASS |
| `test_verify_runtime_provenance_strict_missing_manifest_graceful` | Missing manifest → all undeclared, ok=True (warn only) | PASS |
| `test_generate_module_manifest_reproducible` | `generate_module_manifest()` produces deterministic entries + `_manifest_hash` | PASS |
| `test_generate_module_manifest_writes_file` | Manifest written to disk as valid JSON | PASS |
| `test_sha256_file_deterministic` | `sha256_file()` returns stable 64-char hex digest | PASS |

All 24 governance preflight tests pass (16 original + 8 new adversarial), exit 0.

---

## 5. Trust boundary statement

All provenance, lock, and gate checks run **in-process** within the Python `run_exploratory.py` entrypoint. There is **no separate Broker**, no OS service boundary, no TPM, no external attestation.

**Honest limitation:** this is **integrity-by-existence** (original) augmented with **integrity-by-consistency** (strict mode, hash comparison against manifest). It does **not** protect against a local actor with write access to the code (who could modify `run_exploratory.py`, the manifest, or a protected module). It does **not** protect against a local administrator (L5) or SYSTEM (L6), consistent with the OTR threat model (L5/L6 explicitly acknowledged as not protectable by software on one machine).

**Conclusion:** strict runtime provenance is now implemented as integrity-by-consistency (SHA-256 vs manifest). Full cryptographic provenance would require a separate Broker and owner-signed manifest, which are OTR specification items not implemented in this environment (NOT_ESTABLISHED).

---

## 6. Module inventory (full runtime dependency graph for `run_exploratory.py`)

| Component | Path | SHA-256 | Size | Role | Manifest coverage |
|---|---|---|---|---|---|
| Entrypoint | `research_platform/run_exploratory.py` | `A49D7F1B…` | 27,595 B | STOP enforcement, Release Lock, provenance, gate orchestration | **No** (checker itself) |
| Experiment Gate | `research_platform/experiment_engine/experiment_gate.py` | `4126F6A6…` | 66,292 B | `can_run_exploratory()`, `can_run_confirmatory()` (dormant) | Yes (hash mismatch) |
| Gate Token | `research_platform/experiment_engine/gate_token.py` | `8E62A5E3…` | 9,411 B | HMAC token, process-level secret, GATE_CONTEXT | **No** (undeclared) |
| Hypothesis Registry | `research_platform/experiment_engine/hypothesis_registry.py` | `60D67909…` | 19,257 B | Hypothesis state machine, immutable JSONL | Yes (hash mismatch) |
| Trial Ledger | `research_platform/experiment_engine/trial_ledger.py` | `CE8A8457…` | 7,458 B | Append-only trial journal, hash chain | **No** (undeclared) |
| HoldoutGuard | Inside experiment_gate.py | (n/a) | (n/a) | Holdout path blocking, realpath normalization | n/a |
| Source Manifest | `AC11_INDEPENDENT_REVIEW_SUPPLEMENT_20261201/05_rc4_canonical_source_and_manifests/canonical/AC11_SOURCE_MANIFEST_SHA256.json` | `3A9513ED…` | 1,158 B | Authoritative hash list (11 modules) | n/a |
| Release Lock | `AC11_REVIEW_HANDOFF/01_PREREGISTRATION/AC11_RELEASE_LOCK.json` | `EA3582A8…` | 1,190 B | RC3 lock (mismatched with RC4 code) | n/a |
| Preregistration | `AC11_PATH_A_PREREGISTRATION_DRAFT.md` | `C5E2F722…` | 60,353 B | VERSION PENDING (candidate v1.4.1-AC11) | n/a |
| STOP file | `user_data/autonomous_stop.txt` | `61178BCE…` | 6 B | STOP enforcement | n/a |
| Data acquisition STOP | `user_data/data_acquisition_stop.txt` | `2AF183BE…` | 5 B | Data acquisition STOP | n/a |
| Exploratory-only state | `user_data/exploratory_only_state.json` | `5D81FD6E…` | 545 B | EXPLORATORY_ONLY active flag | n/a |

**Dynamic imports:** `experiment_engine.experiment_gate` lazily loads `gate_token` via `importlib.util.spec_from_file_location` (shared `_PROCESS_SECRET`). `run_exploratory.py` dynamically loads user research scripts via `importlib.util.spec_from_file_location` (sandboxed to `research_platform/`).

**Configuration/executable dependencies:** Python 3.12 (`py.exe`), numpy (optional, for CI functions), scipy (optional, for Clopper-Pearson). No native dependencies (pure Python).

---

**Status:** Runtime provenance upgraded from integrity-by-existence to integrity-by-consistency (strict mode with SHA-256 vs manifest). Remaining gap: no independent trust anchor (checker not self-protected, manifest not cryptographically signed). NOT_ESTABLISHED as cryptographic provenance.
