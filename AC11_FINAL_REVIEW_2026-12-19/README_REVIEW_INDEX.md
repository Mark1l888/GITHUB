# AC-11 Final Review Package — README / Review Index

**Package:** `AC11_FINAL_REVIEW_2026-12-19/`  
**Repository:** `Mark1l888/GITHUB`, branch `main`  
**Prepared by:** OpenCode (autonomous research agent, HYBRID 3.0)  
**Date:** 2026-12-19  
**Status:** Evidence package ready for independent review. NOT an audit, NOT a fix, NOT a confirmation of correctness.

---

## 1. Package Purpose and Scope

This package is a complete, self-contained evidence bundle so that an independent reviewer (e.g. ChatGPT) can inspect the actual AC-11 serial candidate implementation, frozen methodology, task classifications, governance decisions, and latest engineering corrections directly from GitHub.

It contains **only new files** under `AC11_FINAL_REVIEW_2026-12-19/`. No existing repository file was modified, deleted, renamed, or overwritten. No confirmatory computation was performed. No protected or consumed seeds (`2026112703`, `555774268`, `2026112704`) were used. No Monte Carlo or confirmatory statistical execution occurred.

**What is in scope:**
- Exact current bytes of the AC-11 serial candidate and its dependency closure
- All manifests, release lock, and runtime configuration artifacts
- Frozen preregistration v1.4.0-AC11 and multiple-testing policy
- Task disposition matrix, task inventory, task sets
- M-04 supporting record variants and M-13 erratum/forensic reconstruction
- Controlling Owner Decisions Log (D1–D9) and amendments/governance state
- Deterministic test source files and actual test outputs/reports
- SHA-256 integrity manifest for every included file

**What is explicitly out of scope:**
- R6 documentation or any R6 work
- Unrelated datasets, market-data files, or the full unrelated project
- Confirmatory computation, Series A/B execution, or seed consumption
- Private keys, credentials, access tokens, or personal information (none included; any file found to contain such would be excluded and reported)

---

## 2. Complete File Inventory with Original Source Path

All files below were copied byte-for-byte from their original locations under `D:\ft_userdata\`. SHA-256 values are listed in `SHA256SUMS.txt`.

### Source files — root level (`D:\ft_userdata\`)

| Included path in package | Original source path | Description |
|---|---|---|
| `source/root/ac11_common.py` | `D:\ft_userdata\ac11_common.py` | Stage 7 pure core: seed formula, task identity, dispositions, STOP interpreter |
| `source/root/ac11_inventory.py` | `D:\ft_userdata\ac11_inventory.py` | Frozen DGP tags, method tags, DGP_SIZE_VALID_CI (278-task raw inventory) |
| `source/root/dgp_ac.py` | `D:\ft_userdata\dgp_ac.py` | Canonical DGPs (root copy; differs from staging copy) |
| `source/root/stats_ac.py` | `D:\ft_userdata\stats_ac.py` | Statistical inference methods (root copy; differs from staging copy) |
| `source/root/stats_ac_ci.py` | `D:\ft_userdata\stats_ac_ci.py` | CI coverage computation extensions |
| `source/root/ac11_release_lock.py` | `D:\ft_userdata\ac11_release_lock.py` | Strict draft release-lock verification |
| `source/root/ac11_execution_gate.py` | `D:\ft_userdata\ac11_execution_gate.py` | Execution gate (CHILD_OPERATIONS, RUN_OPERATION, ExecutionBlocked) |
| `source/root/ac11_governance.py` | `D:\ft_userdata\ac11_governance.py` | Governance module |
| `source/root/ac11_protected_entry.py` | `D:\ft_userdata\ac11_protected_entry.py` | Protected entry point |
| `source/root/ac11_checkpoint.py` | `D:\ft_userdata\ac11_checkpoint.py` | Checkpoint load/save |
| `source/root/ac11_dispatcher.py` | `D:\ft_userdata\ac11_dispatcher.py` | Serial/parallel dispatcher (compare_serial_parallel, run_parallel_spawn, run_serial) |
| `source/root/ac11_capability.py` | `D:\ft_userdata\ac11_capability.py` | Capability module |
| `source/root/ac11_broker.py` | `D:\ft_userdata\ac11_broker.py` | Broker module |
| `source/root/ac11_broker_client.py` | `D:\ft_userdata\ac11_broker_client.py` | Broker client module |
| `source/root/experiment_gate.py` | `D:\ft_userdata\experiment_gate.py` | Root-level experiment gate copy |

### Source files — AC-11 serial candidate directory (`D:\ft_userdata\AC11_RUNNER_CANDIDATE\`)

| Included path in package | Original source path | Description |
|---|---|---|
| `source/AC11_RUNNER_CANDIDATE/run_ac11_confirmatory_serial_candidate.py` | `D:\ft_userdata\AC11_RUNNER_CANDIDATE\run_ac11_confirmatory_serial_candidate.py` | **ACTUAL CURRENT SERIAL CANDIDATE RUNNER** |
| `source/AC11_RUNNER_CANDIDATE/ac11_runner_common.py` | `D:\ft_userdata\AC11_RUNNER_CANDIDATE\ac11_runner_common.py` | Shared orchestration helpers (release-lock verify, provenance, checkpoint, gate loading) |
| `source/AC11_RUNNER_CANDIDATE/dev_tasks.py` | `D:\ft_userdata\AC11_RUNNER_CANDIDATE\dev_tasks.py` | Development task subset (staging-only, NOT confirmatory) |
| `source/AC11_RUNNER_CANDIDATE/dgp_ac.py` | `D:\ft_userdata\AC11_RUNNER_CANDIDATE\dgp_ac.py` | Canonical DGPs (same bytes as staging copy) |
| `source/AC11_RUNNER_CANDIDATE/stats_ac.py` | `D:\ft_userdata\AC11_RUNNER_CANDIDATE\stats_ac.py` | Statistical methods (same bytes as staging copy) |
| `source/AC11_RUNNER_CANDIDATE/stats_ac_ci.py` | `D:\ft_userdata\AC11_RUNNER_CANDIDATE\stats_ac_ci.py` | CI coverage extensions (same bytes as staging copy) |
| `source/AC11_RUNNER_CANDIDATE/candidate_source_manifest.json` | `D:\ft_userdata\AC11_RUNNER_CANDIDATE\candidate_source_manifest.json` | Serial candidate source manifest (differs from root copy) |
| `source/AC11_RUNNER_CANDIDATE/candidate_runtime_config.json` | `D:\ft_userdata\AC11_RUNNER_CANDIDATE\candidate_runtime_config.json` | Serial candidate runtime config (differs from root copy) |
| `source/AC11_RUNNER_CANDIDATE/task_disposition_matrix.json` | `D:\ft_userdata\AC11_RUNNER_CANDIDATE\task_disposition_matrix.json` | Task disposition matrix (same bytes as staging copy) |

### Source files — AC-11 candidate staging directory (`D:\ft_userdata\AC11_CANDIDATE_STAGING\`)

| Included path in package | Original source path | Description |
|---|---|---|
| `source/AC11_CANDIDATE_STAGING/run_ac11_confirmatory_serial_candidate.py` | `D:\ft_userdata\AC11_CANDIDATE_STAGING\run_ac11_confirmatory_serial_candidate.py` | Staging copy of serial runner (differs from runner-candidate copy) |
| `source/AC11_CANDIDATE_STAGING/ac11_runner_common.py` | `D:\ft_userdata\AC11_CANDIDATE_STAGING\ac11_runner_common.py` | Staging copy (differs from runner-candidate copy) |
| `source/AC11_CANDIDATE_STAGING/ac11_common.py` | `D:\ft_userdata\AC11_CANDIDATE_STAGING\ac11_common.py` | Same bytes as root copy |
| `source/AC11_CANDIDATE_STAGING/ac11_inventory.py` | `D:\ft_userdata\AC11_CANDIDATE_STAGING\ac11_inventory.py` | Same bytes as root copy |
| `source/AC11_CANDIDATE_STAGING/dgp_ac.py` | `D:\ft_userdata\AC11_CANDIDATE_STAGING\dgp_ac.py` | Staging copy (differs from root copy) |
| `source/AC11_CANDIDATE_STAGING/stats_ac.py` | `D:\ft_userdata\AC11_CANDIDATE_STAGING\stats_ac.py` | Staging copy (differs from root copy) |
| `source/AC11_CANDIDATE_STAGING/stats_ac_ci.py` | `D:\ft_userdata\AC11_CANDIDATE_STAGING\stats_ac_ci.py` | Same bytes as root copy |
| `source/AC11_CANDIDATE_STAGING/dev_tasks.py` | `D:\ft_userdata\AC11_CANDIDATE_STAGING\dev_tasks.py` | Same bytes as runner-candidate copy |
| `source/AC11_CANDIDATE_STAGING/candidate_source_manifest.json` | `D:\ft_userdata\AC11_CANDIDATE_STAGING\candidate_source_manifest.json` | Staging source manifest (Stage8 development candidate; differs from root/runner copies) |
| `source/AC11_CANDIDATE_STAGING/candidate_runtime_config.json` | `D:\ft_userdata\AC11_CANDIDATE_STAGING\candidate_runtime_config.json` | Staging runtime config (differs from root/runner copies) |
| `source/AC11_CANDIDATE_STAGING/candidate_task_manifest.json` | `D:\ft_userdata\AC11_CANDIDATE_STAGING\candidate_task_manifest.json` | Staging task manifest (differs from root copy) |
| `source/AC11_CANDIDATE_STAGING/candidate_task_manifest_corrected.json` | `D:\ft_userdata\AC11_CANDIDATE_STAGING\candidate_task_manifest_corrected.json` | Corrected task manifest variant |
| `source/AC11_CANDIDATE_STAGING/AC11_RELEASE_LOCK.json` | `D:\ft_userdata\AC11_CANDIDATE_STAGING\AC11_RELEASE_LOCK.json` | Release lock (not present at root) |
| `source/AC11_CANDIDATE_STAGING/AC11_SOURCE_MANIFEST_SHA256.json` | `D:\ft_userdata\AC11_CANDIDATE_STAGING\AC11_SOURCE_MANIFEST_SHA256.json` | Source manifest SHA-256 anchor (not present at root) |
| `source/AC11_CANDIDATE_STAGING/task_disposition_matrix.json` | `D:\ft_userdata\AC11_CANDIDATE_STAGING\task_disposition_matrix.json` | Same bytes as runner-candidate copy |

### Source files — Experiment Gate and Hypothesis Registry (`D:\ft_userdata\research_platform\experiment_engine\`)

| Included path in package | Original source path | Description |
|---|---|---|
| `source/research_platform/experiment_engine/experiment_gate.py` | `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` | ExperimentGate, HoldoutGuard, GateVerdict (canonical; differs from root copy) |
| `source/research_platform/experiment_engine/hypothesis_registry.py` | `D:\ft_userdata\research_platform\experiment_engine\hypothesis_registry.py` | HypothesisRegistry (append-only JSONL registry) |
| `source/research_platform/experiment_engine/gate_token.py` | `D:\ft_userdata\research_platform\experiment_engine\gate_token.py` | Gate token HMAC module (lazily imported by experiment_gate) |

### Manifests and execution configuration

| Included path in package | Original source path | Description |
|---|---|---|
| `manifests/root/candidate_source_manifest.json` | `D:\ft_userdata\candidate_source_manifest.json` | Root source manifest (Stage8 development candidate) |
| `manifests/root/candidate_task_manifest.json` | `D:\ft_userdata\candidate_task_manifest.json` | Root task manifest (278 tasks, all PENDING_OWNER_DECISION except classified) |
| `manifests/root/candidate_runtime_config.json` | `D:\ft_userdata\candidate_runtime_config.json` | Root runtime config (dev subset config) |
| `manifests/AC11_CANDIDATE_STAGING/candidate_source_manifest.json` | `D:\ft_userdata\AC11_CANDIDATE_STAGING\candidate_source_manifest.json` | Staging source manifest (differs from root) |
| `manifests/AC11_CANDIDATE_STAGING/candidate_task_manifest.json` | `D:\ft_userdata\AC11_CANDIDATE_STAGING\candidate_task_manifest.json` | Staging task manifest (differs from root) |
| `manifests/AC11_CANDIDATE_STAGING/candidate_task_manifest_corrected.json` | `D:\ft_userdata\AC11_CANDIDATE_STAGING\candidate_task_manifest_corrected.json` | Corrected task manifest variant (same hash as candidate_task_manifest.json) |
| `manifests/AC11_CANDIDATE_STAGING/candidate_runtime_config.json` | `D:\ft_userdata\AC11_CANDIDATE_STAGING\candidate_runtime_config.json` | Staging runtime config (differs from root) |
| `manifests/AC11_CANDIDATE_STAGING/AC11_RELEASE_LOCK.json` | `D:\ft_userdata\AC11_CANDIDATE_STAGING\AC11_RELEASE_LOCK.json` | Release lock (binds preregistration, source manifest, task manifest, seed allocation) |
| `manifests/AC11_CANDIDATE_STAGING/AC11_SOURCE_MANIFEST_SHA256.json` | `D:\ft_userdata\AC11_CANDIDATE_STAGING\AC11_SOURCE_MANIFEST_SHA256.json` | Source manifest SHA-256 anchor (referenced by verify_runtime_provenance_against_manifest) |

### Frozen statistical and methodological documents

| Included path in package | Original source path | Description |
|---|---|---|
| `documents/AC11_PREREGISTRATION_V1_4_0_AC11.md` | `D:\ft_userdata\AC11_PREREGISTRATION_V1_4_0_AC11.md` | Frozen preregistration v1.4.0-AC11 (SHA-256 pinned: F79AFAF6…EA2E) |
| `documents/AC11_MULTIPLE_TESTING_POLICY.md` | `D:\ft_userdata\wt_stage20\04_GOVERNANCE\AC11_MULTIPLE_TESTING_POLICY.md` | Formal multiple-testing policy for CI-coverage acceptance |
| `documents/AC11_MULTIPLE_TESTING_OPEN_DECISION.md` | `D:\ft_userdata\wt_stage20\04_GOVERNANCE\AC11_MULTIPLE_TESTING_OPEN_DECISION.md` | Open decision on false acceptance under fixed MC CI band |
| `documents/AC11_D10_TASK_INVENTORY.csv` | `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_TASK_INVENTORY.csv` | Raw task inventory (278 rows) |
| `documents/AC11_D10_TASK_SETS.json` | `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_TASK_SETS.json` | Task set identities (278/275/64/211/23/188/3) |
| `documents/AC11_D10_M04_FINAL_VERIFICATION_REPORT.md` | `D:\ft_userdata\AC11_D10_M04_FINAL_VERIFICATION_REPORT.md` | M-04 final independent verification and closure report |
| `documents/AC11_D10_M13_APPEND_ONLY_ERRATUM_DRAFT.md` | `D:\ft_userdata\AC11_D10_M13_APPEND_ONLY_ERRATUM_DRAFT.md` | M-13 append-only erratum draft (PROPOSED, NOT APPROVED) |
| `documents/AC11_D10_M13_FORENSIC_RECONSTRUCTION_REPORT.md` | `D:\ft_userdata\AC11_D10_M13_FORENSIC_RECONSTRUCTION_REPORT.md` | M-13 forensic reconstruction report |
| `documents/D5_D4_D8_D10_REVIEW.md` | `D:\ft_userdata\D5_D4_D8_D10_REVIEW.md` | D5/D4/D8/D10 critical review |

### D10 M-04 supporting record variants

| Included path in package | Original source path |
|---|---|
| `documents/AC11_D10_M04_OWNER_DECISION_RECORD.md` | `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_M04_OWNER_DECISION_RECORD.md` |
| `documents/AC11_D10_PROPOSED_OWNER_DECISION_ENTRY.md` | `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_PROPOSED_OWNER_DECISION_ENTRY.md` |
| `documents/AC11_D10_FORMAL_AMENDMENT_DRAFT.md` | `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_FORMAL_AMENDMENT_DRAFT.md` |
| `documents/AC11_D10_OWNER_DECISION_DRAFT.md` | `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_OWNER_DECISION_DRAFT.md` |
| `documents/AC11_D10_UNIFIED_OWNER_DECISION_MATRIX.md` | `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_UNIFIED_OWNER_DECISION_MATRIX.md` |
| `documents/AC11_D10_MINIMUM_COMPLETION_PATH.md` | `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_MINIMUM_COMPLETION_PATH.md` |
| `documents/AC11_D10_OWNER_DECISION_IMPLEMENTATION_PACKAGE.md` | `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_OWNER_DECISION_IMPLEMENTATION_PACKAGE.md` |
| `documents/AC11_D10_AUDIT_ADJUDICATION_AND_CORRECTIONS.md` | `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_AUDIT_ADJUDICATION_AND_CORRECTIONS.md` |
| `documents/AC11_D10_ACP6_SUBSAMPLING_DECISION_NOTE.md` | `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_ACP6_SUBSAMPLING_DECISION_NOTE.md` |
| `documents/AC11_D10_TASK_SET_HASHes.json` | `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_TASK_SET_HASHes.json` |
| `documents/AC11_D10_INDEPENDENT_MATRIX_AUDIT.md` | `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_INDEPENDENT_MATRIX_AUDIT.md` |
| `documents/AC11_D10_FINAL_CLOSURE_AUDIT.md` | `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_FINAL_CLOSURE_AUDIT.md` |
| `documents/AC11_D10_148_PAIRS.csv` | `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_148_PAIRS.csv` |
| `documents/AC11_D10_148_PAIRS.json` | `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_148_PAIRS.json` |
| `documents/AC11_D10_153_VS_148_RECONCILIATION.md` | `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_153_VS_148_RECONCILIATION.md` |
| `documents/AC11_D10_153_VS_148_SETS.json` | `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_153_VS_148_SETS.json` |
| `documents/AC11_D10_153_VS_148_HASHES.json` | `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_153_VS_148_HASHES.json` |
| `documents/AC11_D10_35_KEYS.json` | `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_35_KEYS.json` |

### Governance evidence

| Included path in package | Original source path | Description |
|---|---|---|
| `governance/AC11_OWNER_DECISIONS_LOG.md` | `D:\ft_userdata\wt_stage20\04_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md` | Complete controlling Owner Decisions Log (D1–D9) |
| `governance/AC11_CRITIC_REVIEW_PACKAGE.md` | `D:\ft_userdata\AC11_CRITIC_REVIEW_PACKAGE.md` | Critic review package |
| `governance/AC11_EXTERNAL_CRITIC_REPORT_RECONCILIATION.md` | `D:\ft_userdata\AC11_EXTERNAL_CRITIC_REPORT_RECONCILIATION.md` | External critic report reconciliation |
| `governance/user_data/exploratory_only_state.json` | `D:\ft_userdata\user_data\exploratory_only_state.json` | Governance state: confirmatory BLOCKED, can_run_confirmatory = NOT ALLOW |
| `governance/user_data/exploratory_only_state.json.sha256` | `D:\ft_userdata\user_data\exploratory_only_state.json.sha256` | State file integrity anchor |

### Deterministic tests (source)

| Included path in package | Original source path |
|---|---|
| `tests/test_01_import_smoke.py` | `D:\ft_userdata\test_01_import_smoke.py` |
| `tests/test_02_cli_validation.py` | `D:\ft_userdata\test_02_cli_validation.py` |
| `tests/test_03_capability_security.py` | `D:\ft_userdata\test_03_capability_security.py` |
| `tests/test_04_gate_policy.py` | `D:\ft_userdata\test_04_gate_policy.py` |
| `tests/test_05_stop_matrix.py` | `D:\ft_userdata\test_05_stop_matrix.py` |
| `tests/test_06_experiment_gate_adapter.py` | `D:\ft_userdata\test_06_experiment_gate_adapter.py` |
| `tests/test_07_release_lock.py` | `D:\ft_userdata\test_07_release_lock.py` |
| `tests/test_08_manifest_population.py` | `D:\ft_userdata\test_08_manifest_population.py` |
| `tests/test_09_protected_seeds.py` | `D:\ft_userdata\test_09_protected_seeds.py` |
| `tests/test_10_checkpoint_resume.py` | `D:\ft_userdata\test_10_checkpoint_resume.py` |
| `tests/test_11_serial_parallel.py` | `D:\ft_userdata\test_11_serial_parallel.py` |
| `tests/test_12_direct_library_entry.py` | `D:\ft_userdata\test_12_direct_library_entry.py` |
| `tests/test_13_static_rng_audit.py` | `D:\ft_userdata\test_13_static_rng_audit.py` |
| `tests/test_14_b1_contradiction.py` | `D:\ft_userdata\test_14_b1_contradiction.py` |
| `tests/test_15_b2_broker_security.py` | `D:\ft_userdata\test_15_b2_broker_security.py` |
| `tests/test_16_b2_cross_process.py` | `D:\ft_userdata\test_16_b2_cross_process.py` |

### Test outputs/reports

| Included path in package | Original source path |
|---|---|
| `test_outputs/pytest_out.txt` | `D:\ft_userdata\pytest_out.txt` |
| `test_outputs/opencode_ac11_pytest_out.txt` | `D:\ft_userdata\opencode_ac11_pytest_out.txt` |
| `test_outputs/opencode_ac11_pytest_out2.txt` | `D:\ft_userdata\opencode_ac11_pytest_out2.txt` |
| `test_outputs/verify_chain_out.txt` | `D:\ft_userdata\verify_chain_out.txt` |
| `test_outputs/check_imports_out.txt` | `D:\ft_userdata\check_imports_out.txt` |
| `test_outputs/ac11_microtest_out.txt` | `D:\ft_userdata\ac11_microtest_out.txt` |
| `test_outputs/baseline_test_out.txt` | `D:\ft_userdata\baseline_test_out.txt` |
| `test_outputs/debug_out.txt` | `D:\ft_userdata\debug_out.txt` |
| `test_outputs/compile_out.txt` | `D:\ft_userdata\compile_out.txt` (empty) |
| `test_outputs/clone_out.txt` | `D:\ft_userdata\clone_out.txt` |
| `test_outputs/idem_out.txt` | `D:\ft_userdata\idem_out.txt` |

### Integrity

| Included path | Description |
|---|---|
| `SHA256SUMS.txt` | One SHA-256 entry per package file (excludes itself) |

---

## 3. Full SHA-256 for Every Included File

See `SHA256SUMS.txt` (110 entries, one per file, excluding the checksum file itself). All hashes were computed over raw file bytes using `Get-FileHash -Algorithm SHA256` and verified against the original source bytes before publication.

---

## 4. Actual Current Runner and Its SHA-256

**Actual current runner:** `run_ac11_confirmatory_serial_candidate.py`

Two copies exist that differ in bytes:

| Copy | Original path | SHA-256 |
|---|---|---|
| Runner-candidate copy | `D:\ft_userdata\AC11_RUNNER_CANDIDATE\run_ac11_confirmatory_serial_candidate.py` | `36337D9939B851899C5C66EC28B66EFC1232140CD68432EDE5E72C7CAAAB1907` |
| Staging copy | `D:\ft_userdata\AC11_CANDIDATE_STAGING\run_ac11_confirmatory_serial_candidate.py` | `A7C237F3A82EE5E2C0B8176163AD2F988F7ED0B0A822CFB86D3A289931F73625` |

The runner-candidate copy (`36337D99…`) is the one referenced by `AC11_RUNNER_CANDIDATE\candidate_source_manifest.json` (serial candidate manifest, candidate `AC11_SERIAL_TECHNICAL_CANDIDATE_v0.1`). Both copies are included in the package preserving their original paths.

**Runner status:** TECHNICAL CANDIDATE / NOT APPROVED. Confirmatory execution is BLOCKED by current governance (Research Status = PAUSED, STOP = STOP, can_run_confirmatory = NOT ALLOW, critic signoff = PENDING). No Series A (`555774268`) or Series B (`2026112704`) seeds are consumed by this candidate; test-only seeds are used exclusively.

---

## 5. Exact Manifest Loaded by the Runner and Its Hashing Algorithm

The runner `run_ac11_confirmatory_serial_candidate.py` loads:

- **Source manifest:** `candidate_source_manifest.json` (in `AC11_RUNNER_CANDIDATE\`)
  - Candidate: `AC11_SERIAL_TECHNICAL_CANDIDATE_v0.1`
  - Schema: `ac11-serial-candidate-source-manifest-v1`
  - `_manifest_hash`: `b3e6a322aadcdb27d898524cd25864f4056387049d39bae60acc9ececb703539`
  - Source files listed: `ac11_runner_common.py`, `dev_tasks.py`, `dgp_ac.py`, `run_ac11_confirmatory_serial_candidate.py`, `stats_ac.py`, `stats_ac_ci.py`
  - Per-file SHA-256 hashes recorded in `source_hashes` map
  - **Hashing algorithm:** SHA-256 over raw file bytes; `_manifest_hash` = SHA-256 over sorted module hash values (each as UTF-8 + null byte), deliberately excluding `_manifest_hash` itself (acyclic)

- **Task manifest hash** computed in `main()` via `task_key_str()` serialization:
  ```python
  task_manifest_hash_main = hashlib.sha256(
      json.dumps(sorted([task_key_str(k) for k in expected_keys_main]),
                 sort_keys=True).encode("utf-8")).hexdigest()
  ```
  where `task_key_str(d, k, b, m) = f"{d}|{k}|beta1={b}|{m}"`

- **Release lock:** `AC11_RELEASE_LOCK.json` (in `AC11_CANDIDATE_STAGING\`), verified by `verify_release_lock()` as the FIRST governance action in `main()`, fail-closed before any computation or RNG.

- **Runtime config:** `candidate_runtime_config.json` (in `AC11_RUNNER_CANDIDATE\`)

- **Preregistration:** `AC11_PREREGISTRATION_V1_4_0_AC11.md` (resolved via `..\..\..\` from staging root), SHA-256 pinned: `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`

**Manifest loading order in `main()`:**
1. `verify_release_lock()` — fail-closed, before ALL computation and RNG
2. `enforce_stop(STOP_FILE)` — STOP file guard
3. `check_global_research_status()` — Research Status must be lifted from PAUSED
4. `check_owner_authorization()` — owner authorization required
5. `verify_governance_state_anchor()` — state file integrity anchor
6. `verify_preregistration_identity()` — preregistration SHA-256 vs pinned
7. `load_real_experiment_gate()` — ExperimentGate from research_platform
8. `load_real_hypothesis_registry()` — HypothesisRegistry from research_platform
9. `gate.can_run_confirmatory()` — must return ALLOW (critic signoff APPROVED required)
10. `get_runtime_provenance()` + `verify_runtime_provenance_against_manifest()` — runtime module hashes vs `AC11_SOURCE_MANIFEST_SHA256.json`

---

## 6. Release-Lock → Manifest → Source Modules → Preregistration → Task Manifest Binding Chain

```
AC11_RELEASE_LOCK.json (AC11_CANDIDATE_STAGING/)
  SHA-256: BDE2903BB572009189C356AFE3E6EF70072B2C7B6D6F5100F852025D078939EC
  ├─ preregistration.sha256 → F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E
  │     → AC11_PREREGISTRATION_V1_4_0_AC11.md (root, SHA-256 F79AFAF6…EA2E — matches pinned value)
  ├─ source_manifest.sha256 → 40e3c5f7b4c08ebc184290ee38a3b3f0702c84f26981a0b481372cdb9be4c1b6
  │     → candidate_source_manifest.json (AC11_CANDIDATE_STAGING/, file SHA-256 a6df20ae276a516688a544ef09a73f79c5298604f2de72e6e9b80203473ea139)
  │     └─ source_hashes map → per-file SHA-256 of each source module
  ├─ source_manifest.file_sha256 → a6df20ae276a516688a544ef09a73f79c5298604f2de72e6e9b80203473ea139
  ├─ code_version → v1.4.0-AC11
  ├─ protocol_version → v1.4.0-AC11
  ├─ task_manifest_hash → 65137700747d99aa0e78b44ffd2612384e392fd070b551afa17cafbd8bd02a6a
  │     → candidate_task_manifest.json (AC11_CANDIDATE_STAGING/, SHA-256 5FEC19ABECF75260D24BF9E1B9629D8DE07EC4CC258BFADF3F3DF6B7EF60564F)
  ├─ task_count → 278
  └─ seed_allocation → confirm_A: 555774268, confirm_B: 2026112704, consumed_prohibited: [2026112703]
```

**Acyclicity rule:** The lock file is NOT part of the hashable source-module set (absent from `AC11_SOURCE_MANIFEST_SHA256.json`). Its content references the hashes of modules, but no module or manifest references the lock, so there is no self-referential/cyclic SHA dependency.

**Source module binding:**
- `ac11_common.canonical_task_manifest_hash()` — schema + normalized tasks + dispositions (ac11-stage7-task-manifest-v1)
- `ac11_common.disposition_hash()` — disposition assigned to each task identity
- `ac11_common.file_sha256()` / `ac11_runner_common.source_content_hash_files()` — raw file bytes hashing
- `ac11_runner_common._manifest_content_hash()` — manifest content hash (excludes `_manifest_hash`)

---

## 7. Task Disposition Classifications

From `ac11_common.py` and `candidate_task_manifest.json` / `task_disposition_matrix.json`:

| Classification | Count | Criteria | Example |
|---|---|---|---|
| `METHOD_INAPPLICABLE` | 3 | M-04 Option 1: AC-P6 × subsampling_studentized at beta1 = 0.10, 0.20, 0.40. Excluded from computation and PASS; remains traceable in raw inventory. | `AC-P6|positive|beta1=0.10|subsampling_studentized` |
| `REPORT_ONLY` | 64 | beta1 = 0.10 positive controls (preregistration Element 5); exploratory / report-only, not acceptance-bearing. | `AC-P1|positive|beta1=0.10|block_bootstrap_studentized` |
| `APPLICABLE` | 0 | No tasks are currently APPLICABLE; all non-classified tasks await owner-approved manifest (DQ-1). | — |
| `PENDING_OWNER_DECISION` | 211 | All remaining recognized tasks after D10 and report-only removal. Non-executable and not PASS-eligible until owner decision. | `AC-N1|negative|beta1=0.00|block_bootstrap_studentized` |

**Inventory totals (from `population_summary()`):**
- Raw inventory: 278
- D10 inapplicable: 3
- Recognized after D10: 275
- Report-only: 64
- Pending owner decision: 211
- Execution eligible: 0 (execution blocked)
- PASS eligible: 0 (DQ-3 open)
- Actual execution count: 0

**Authorized disposition sources:**
1. Owner Decisions Log Entry D10 (M-04 Option 1)
2. Preregistration v1.4.0-AC11 Element 5

---

## 8. Controlling Owner Decisions Log Identity and SHA-256

**File:** `AC11_OWNER_DECISIONS_LOG.md`  
**Original path:** `D:\ft_userdata\wt_stage20\04_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md`  
**SHA-256:** `29ED178CAFF260DF1DDFE5C6DF023F4E5226E9C10DA063749DE72A2F7575A8AC`  
**Status:** DECISIONS RECORDED — confirmatory execution remains NOT ELIGIBLE until governance preconditions are met.

**Entries:** D1 (canonical code RC2), D2 (preregistration v1.4.0-AC11), D3 (AC-N12/AC-P10 Reading B), D4 (12-method set), D5 (documented blockers), D6 (seed allocation: 555774268 Series A, 2026112704 Series B reserved, 2026112703 consumed), D7 (SHA-256 code + preregistration), D8 (conditional confirmatory authorization), D9 (independent critic signoff required).

**Governance preconditions summary (all must hold before confirmatory):**

| Precondition | Required state | Current (this log) |
|---|---|---|
| Canonical code version | RC2 designated | DONE (RC2) |
| Preregistration | v1.4.0-AC11 FROZEN, SHA-256 recorded | In progress |
| AC-N12 / AC-P10 scope | Reading B confirmed | DONE (Reading B) |
| Method set | 12 methods confirmed | DONE (12 methods) |
| Documented blockers | Subsampling + AC-N12/P10 documented | DONE |
| Seed allocation | New Series A (555774268) + Series B (2026112704) reserved | DONE |
| SHA-256 | Code + preregistration hashes recorded | In progress |
| Confirmatory authorization | Conditional, all preconditions | DONE (conditional) |
| Critic signoff | APPROVED (independent) | PENDING |
| Research Status | Lifted from PAUSED | NOT DONE (PAUSED) |
| can_run_confirmatory | ALLOW | NOT DONE (NOT ALLOW) |
| autonomous_stop.txt | Addressed per governance | NOT DONE (STOP) |

---

## 9. Current Governance and Critic Status

**Governance state file:** `governance/user_data/exploratory_only_state.json` (SHA-256: `7483244E232333A181A8372F97B3729AF53F8A96FD8DF3BAACFFF2DF65ECA72A`, anchor verified)

| Setting | Value |
|---|---|
| mode | EXPLORATORY_ONLY |
| active | true |
| authorized_by | owner |
| confirmatory_status | BLOCKED |
| confirmatory_authorized_at | 2026-12-15 |
| can_run_confirmatory | NOT ALLOW |
| research_status | PAUSED |
| critic_status | PENDING |
| d9_approval_status | PENDING |
| d9_blocker | external_independent_critic_approval |
| target_state | READY_FOR_EXTERNAL_D9_REVIEW |
| stop_file_status | STOP (unmodified) |
| owner_actions_remaining | [] |

**Experiment Gate:** `can_run_confirmatory` requires ALL of: registered hypothesis, confirmatory-permitting status, independent critic signoff APPROVED, fixed data version, fixed params, defined metrics, approved protocol, permitted data source (not holdout), Phase A statistical feasibility. Current verdict: BLOCK (critic_signoff not APPROVED, research status PAUSED).

**Hypothesis Registry:** Append-only JSONL at `research_platform/experiment_engine/hypotheses.jsonl`. Hypothesis `AC-11-CI-COVERAGE` registration status and independent_reviews determine critic signoff. Currently no APPROVED review → gate BLOCKS.

**Stop file:** `user_data/autonomous_stop.txt` = STOP (unmodified, per project hard constraint).

---

## 10. Which Tests Were Actually Executed and Which Were Not

### Deterministic tests included (source files):

| Test | What it verifies | Executed? |
|---|---|---|
| `test_01_import_smoke.py` | Import smoke test | NOT executed (packaging only) |
| `test_02_cli_validation.py` | CLI validation | NOT executed |
| `test_03_capability_security.py` | Capability security | NOT executed |
| `test_04_gate_policy.py` | Gate policy | NOT executed |
| `test_05_stop_matrix.py` | STOP matrix | NOT executed |
| `test_06_experiment_gate_adapter.py` | Experiment gate adapter | NOT executed |
| `test_07_release_lock.py` | Release-lock false-positive rejection (verify_release_lock, call order, acyclic binding) | NOT executed |
| `test_08_manifest_population.py` | Manifest population | NOT executed |
| `test_09_protected_seeds.py` | Protected seed rejection (2026112703, 555774268, 2026112704; modulo aliases; malformed types) | NOT executed |
| `test_10_checkpoint_resume.py` | Checkpoint/resume provenance validation | NOT executed |
| `test_11_serial_parallel.py` | Serial/parallel ExecutionContext isolation (spawn context, distinct mechanisms, equal values) | NOT executed |
| `test_12_direct_library_entry.py` | Direct library entry | NOT executed |
| `test_13_static_rng_audit.py` | Static RNG audit | NOT executed |
| `test_14_b1_contradiction.py` | B1 contradiction | NOT executed |
| `test_15_b2_broker_security.py` | B2 broker security | NOT executed |
| `test_16_b2_cross_process.py` | B2 cross-process | NOT executed |

**Test outputs included:** `pytest_out.txt`, `opencode_ac11_pytest_out.txt`, `opencode_ac11_pytest_out2.txt`, `verify_chain_out.txt`, `check_imports_out.txt`, `ac11_microtest_out.txt`, `baseline_test_out.txt`, `debug_out.txt`, `compile_out.txt` (empty), `clone_out.txt`, `idem_out.txt`.

**Distinction:** These are deterministic unit/integration tests. No Monte Carlo or confirmatory computation was performed. No confirmatory seeds (`555774268`, `2026112704`) or consumed seed (`2026112703`) were used.

---

## 11. Unavailable Source, Omitted Artifact, or Unresolved Ambiguity

### Files excluded (with reasons)

| Item | Reason |
|---|---|
| `user_data/autonomous_stop.txt` | Contains "STOP" — project hard constraint; not modified or included |
| Private keys, credentials, access tokens, passwords | None found in selected files; none included |
| `AC11_MULTIPLE_TESTING_POLICY.md` at root level | Not present at root; using `wt_stage20\04_GOVERNANCE\` copy instead |
| `AC11_OWNER_DECISIONS_LOG.md` at root level | Not present at root; using `wt_stage20\04_GOVERNANCE\` copy instead |
| `AC11_SOURCE_MANIFEST_SHA256.json` at root level | Not present at root; using `AC11_CANDIDATE_STAGING\` copy instead |
| `AC11_RELEASE_LOCK.json` at root level | Not present at root; using `AC11_CANDIDATE_STAGING\` copy instead |
| R6 documentation | Explicitly excluded per task instructions |
| Unrelated datasets, market data, full project | Explicitly excluded |
| Large ZIP files in repo root | Not part of review package |

### Unresolved ambiguities (documented, not resolved by this package)

1. **M-13 / DQ-5:** Serial-runner identity mismatch in the M-04 supporting record — two copies (`ddb5e58c…` R1 vs `f9601335…` R2) cite different `run_ac11_confirmatory.py` identities and line numbers. Errata draft is PROPOSED, NOT APPROVED, NOT EFFECTIVE.
2. **DQ-1:** Final task manifest NOT APPROVED; 275 is a working count, not an approved denominator.
3. **DQ-2:** No approved multiplicity denominator; Holm-Bonferroni not automatically applied.
4. **DQ-3:** Report-only beta1=0.10 task treatment pending manifest decision.
5. **DQ-4:** 148 vs 153 compute-cell discrepancy unresolved.
6. **OD-1/OD-2:** Canonical runner identity and RC2 manifest identity remain open.
7. **OD-3:** No release lock recognized as authoritative for any owner-approved runner.
8. **OD-4:** Seed-formula conflict (3-arg vs 4-arg) noted as unresolved.
9. **Critic signoff:** PENDING — external independent critic has not APPROVED.
10. **Governance:** Research Status = PAUSED; can_run_confirmatory = NOT ALLOW; STOP file = STOP.

---

## 12. Integrity Verification Summary

- All 110 package files were copied byte-for-byte from original sources.
- SHA-256 of every copied file matches its original source bytes.
- `SHA256SUMS.txt` contains one entry per file (excluding itself).
- No duplicate filenames create source-identity ambiguity (each included file has a unique package path preserving its original directory).
- Every artifact referenced by this README is present in the package.
- No confirmatory computation or seed consumption occurred.
- No existing repository files were modified, deleted, renamed, or overwritten.

---

**End of review index.** This package is prepared by OpenCode for external independent review. No claim of independent verification by any AI system is made or implied.