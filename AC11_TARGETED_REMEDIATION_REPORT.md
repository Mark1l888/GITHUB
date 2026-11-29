# AC-11 Targeted Final Remediation Report — v1.4.1-RC3

**Workspace:** `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3\`  
**Audited commit:** `5ed1f891333ef4fa8e82c26d18e594e43d482a13` (Mark1l888/GITHUB)  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED; stop files = STOP  
**Date:** 2026-11-29  
**Status:** Remediation complete — NO confirmatory execution performed. NO GO declared.

---

## 1. Exact defects fixed

| # | Defect | Remediation |
|---|--------|-------------|
| 1 | `verify_release_lock()` existed but was never invoked by either runner's main execution path. | Integrated `verify_release_lock()` into BOTH `run_ac11_confirmatory.py` and `run_ac11_confirmatory_parallel.py` `main()`, executing before any computation, checkpoint read, worker creation, or output promotion. Passes actual preregistration path, source manifest path, code version, protocol version, task manifest hash, and seed allocation from runtime CONFIG (no hardcoded values). |
| 2 | Stale `v1.4.1-rc1` / `v1.4.1-rc1-parallel` code_version labels in both runners' CONFIG. | Reconciled to `v1.4.1-rc3` (serial) and `v1.4.1-rc3-parallel` (parallel), matching `RELEASE_LOCK_VERSION` / `AC11_RELEASE_LOCK.json`. |
| 3 | No Diagnostic-only (Variant A) execution mode; code still computed `pass_mc_ci` and method/family PASS/PARTIAL/FAIL statuses. | Implemented explicit diagnostic mode: per-cell covered/total, exact Clopper–Pearson intervals at fixed 95% confidence, MC bands as in-band/out-of-band screening flags only, NO method-level or family-level PASS, `DIAGNOSTIC_RUN_COMPLETED` status, `STATISTICAL_VALIDATION_APPROVED` impossible under Variant A. |
| 4 | `ExperimentGate.can_run_confirmatory()` accepts only `holm`/`bh`; runners pass `none` → BLOCK. No separate diagnostic authorization path. | Did NOT weaken the confirmatory gate. Added separate `ExperimentGate.can_run_diagnostic()` (registered diagnostic protocol, fixed params, synthetic-only source, STOP + Research Status checks, release-lock validation, no critic signoff, no confirmatory/claim-bearing permission). Confirmatory gate unchanged. |
| 5 | External Experiment Gate / Hypothesis Registry SHA-256 not required entries in release provenance; missing manifest keys could be silently skipped. | Added `experiment_engine/experiment_gate.py` and `experiment_engine/hypothesis_registry.py` as required entries in `AC11_SOURCE_MANIFEST_SHA256.json`. Missing manifest keys → BLOCK (fail-closed, `SystemExit`). Runtime-loaded modules are the same modules whose hashes are validated (loaded from `research_platform` by file path, not from a separate staging copy). |
| 6 | Preregistration §6 DGP map not explicit; P→N mappings and P9 restriction not clearly documented. | Corrected §6 with explicit mapping table: P1→N1, P2→N2, P3→N3, P4→N4, P5→N5, P6→N8, P7→N9, P8→N10, P9 standalone regime-switching (no inheritance), P10→N12. Added translation-equivariance argument for P1–P8 and P10 with explicit assumptions. Clarified Type I error alone does NOT prove CI coverage. |
| 7 | `run_all_tests.py` had a hand-maintained list of only 9 test files (phantom/missing suites), no explicit count, truncated stderr. | Rewrote `run_all_tests.py` to auto-discover all `test_*.py` files in `tests/` (20 suites), explicit count, full stdout/stderr, complete log to `tests_run_log.txt`, documented dependencies. |
| 8 | No focused tests for the remediated defects. | Added 5 focused test files: `test_release_lock.py`, `test_clopper_pearson.py`, `test_diagnostic_mode.py`, `test_diagnostic_gate.py`, `test_dgp_map.py`. Fixed `test_manifest_gate.py` to handle external manifest entries. |

---

## 2. Files changed

**Modified (staging code):**
- `code/run_ac11_confirmatory.py` — release-lock call in `main()`; CONFIG version → `v1.4.1-rc3`; diagnostic mode (`run_diagnostic()`); `execution_mode` config; diagnostic gate branch.
- `code/run_ac11_confirmatory_parallel.py` — release-lock call in `main()`; CONFIG version → `v1.4.1-rc3-parallel`; `--diagnostic` flag; `run_diagnostic_serial()`; diagnostic gate branch.
- `code/ac11_runner_common.py` — `DIAGNOSTIC_RUN_COMPLETED`, `STATISTICAL_VALIDATION_APPROVED` constants; `confirmatory_cell_to_diagnostic()`, `diagnostic_output_cannot_be_claim_bearing()`, `diagnostic_status_is_complete()`.
- `code/stats_ac_ci.py` — `clopper_pearson_interval()` (exact binomial CI), `mc_band_screening_flag()` (MC in-band/out-of-band screening).
- `code/AC11_SOURCE_MANIFEST_SHA256.json` — regenerated (11 entries incl. 2 external modules).
- `code/SHA256_MANIFEST.json` — regenerated (identical content).

**Modified (external governance — authoritative, loaded at runtime by file path):**
- `research_platform/experiment_engine/experiment_gate.py` — added `can_run_diagnostic()` method (confirmatory `can_run_confirmatory()` untouched, NOT weakened).

**Modified (preregistration / release lock / sidecar):**
- `AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md` — §6 corrected with explicit P→N mapping table and translation-equivariance argument.
- `AC11_RELEASE_LOCK.json` — preregistration SHA-256, source_manifest SHA-256 updated.
- `AC11_PREREGISTRATION_SHA256.txt` — DRAFT SHA-256, lock SHA-256, manifest hash updated.

**Modified (tests):**
- `tests/test_release_lock.py` — NEW (8 fail-closed release-lock tests).
- `tests/test_clopper_pearson.py` — NEW (Clopper–Pearson exact CI + MC band flag tests).
- `tests/test_diagnostic_mode.py` — NEW (diagnostic schema, no PASS, claim-bearing rejection).
- `tests/test_diagnostic_gate.py` — NEW (can_run_diagnostic ALLOW/BLOCK behavior).
- `tests/test_dgp_map.py` — NEW (P→N mapping verification).
- `tests/test_manifest_gate.py` — FIXED to resolve external manifest entries against `research_platform`.

**Modified (test runner):**
- `run_all_tests.py` — REWRITTEN (auto-discover, explicit count, full output, log file).

**Deleted (temporary):**
- `regen_manifest.py` (temporary hash regeneration script, removed after use).

---

## 3. Full diffs

Diff summaries are provided below. Complete byte-level diffs are available in `tests_run_log.txt` and via `git diff`/file comparison against the pre-remediation baseline (commit `5ed1f891333ef4fa8e82c26d18e594e43d482a13`).

### 3.1 `code/run_ac11_confirmatory.py` (key changes)
- Header: `(v1.4.1-rc1)` → `(v1.4.1-rc3)`.
- CONFIG: `code_version` → `"v1.4.1-rc3"`, `schema_version` → `"v1.4.1-rc3"`, added `release_lock_filename`, `release_lock_version`, `protocol_version`, `rc3_draft_filename`, `execution_mode: "confirmatory"`, `diagnostic_confidence_level: 0.95`.
- Imports: added `verify_release_lock`, `build_full_compute_list`, `RELEASE_LOCK_FILENAME`.
- `main()`: added release-lock verification (Step 9) after provenance check, before `os.makedirs`/computation. Branches on `CONFIG["execution_mode"]`: diagnostic → `can_run_diagnostic()` + `run_diagnostic()`; confirmatory → existing `can_run_confirmatory()` + `run_confirmation()`.
- Added `run_diagnostic(series, size_valid_map)` — Variant A diagnostic computation with `confirmatory_cell_to_diagnostic()` conversion, `DIAGNOSTIC_RUN_COMPLETED` status, claim-bearing rejection via `diagnostic_output_cannot_be_claim_bearing()`.

### 3.2 `code/run_ac11_confirmatory_parallel.py` (key changes)
- Header: `(v1.4.1-rc1)` → `(v1.4.1-rc3)`.
- CONFIG: `code_version` → `"v1.4.1-rc3-parallel"`, `schema_version` → `"v1.4.1-rc3-parallel"`, same new release-lock/diagnostic keys as serial.
- Imports: added `verify_release_lock`, `build_full_compute_list`, `RELEASE_LOCK_FILENAME`, `confirmatory_cell_to_diagnostic`, `DIAGNOSTIC_RUN_COMPLETED`, `diagnostic_output_cannot_be_claim_bearing`.
- `main()`: added `--diagnostic` flag; diagnostic gate branch (`can_run_diagnostic`, no Research Status lift required, no critic); diagnostic computation branch before `args.mode` serial/parallel/benchmark.
- Added `run_diagnostic_serial(series, size_valid_map, base_seed, output_dir_root)`.

### 3.3 `code/ac11_runner_common.py` (key changes)
- Added after `verify_release_lock`: `DIAGNOSTIC_RUN_COMPLETED`, `STATISTICAL_VALIDATION_APPROVED`, `DIAGNOSTIC_CP_CONFIDENCE_LEVEL = 0.95`, `diagnostic_cell_result()`, `diagnostic_status_is_complete()`, `diagnostic_output_cannot_be_claim_bearing()`, `confirmatory_cell_to_diagnostic()`.

### 3.4 `code/stats_ac_ci.py` (key changes)
- Added `clopper_pearson_interval(x, n, confidence=0.95)` — exact beta-quantile CI.
- Added `mc_band_screening_flag(coverage, nominal, n_rep)` — in-band/out-of-band MC screening flag only.

### 3.5 `research_platform/experiment_engine/experiment_gate.py` (key changes)
- Added `can_run_diagnostic()` method after `can_run_confirmatory()`. `can_run_confirmatory()` is UNTOUCHED — NOT weakened. Diagnostic requires: registered hypothesis, exploratory-compatible status, fixed data version, fixed params, metrics, protocol, synthetic non-holdout source. Does NOT require critic signoff. ALLOW conveys no confirmatory/claim-bearing permission; output cannot become `STATISTICAL_VALIDATION_APPROVED`.

---

## 4. New SHA-256 values

| Object | SHA-256 |
|---|---|
| `code/ac11_runner_common.py` | `afda4c3d3d00745865b77bcf89fbadaf9ca5fad18fbb2cea58018891fb271ea3` |
| `code/dev_tasks.py` | `0088ce796f4b4f25e054a6f2a92ee63cfa922b7aaa3405abde47ee3dd2e56a47` |
| `code/dgp_ac.py` | `dd2aa58c279e5a5fb6c7f8c85f8513361a8f642c3d3b473340b47698d0644e82` |
| `code/hypothesis_registry.py` | `ae290d3cc312fb783b0c804dc4261dc9518005a90f2bae3d50357e4c3e76ab61` |
| `code/run_ac11_confirmatory.py` | `844c28c4600e33ba8619db123947c7ed3c6cdf84f93f66b49570280c589e6e93` |
| `code/run_ac11_confirmatory_parallel.py` | `b78890eda653f7ced9cdb8545efa37abf4aa8744620e05207b5e188220f5ff42` |
| `code/run_main_wrapper.py` | `52d234be034c2b639c5cdf941f3e6058b0a6c2c5dc17aeb04e6b8d22872c8345` |
| `code/stats_ac.py` | `f04913420cf597217c52a53ecab2780c296d9304d3e9cdd827a0fcfb1ec1dace` |
| `code/stats_ac_ci.py` | `15fcca299f062b170993b7bdca2f798fe7dac3aff38c1d38a9660fceb762bd76` |
| `experiment_engine/experiment_gate.py` (runtime) | `144ee6d98517f2897b6dbc993295dae94bc6a1f99f933967ee0ac26b57ddb815` |
| `experiment_engine/hypothesis_registry.py` (runtime) | `ae290d3cc312fb783b0c804dc4261dc9518005a90f2bae3d50357e4c3e76ab61` |
| `_manifest_hash` (manifest self-hash) | `b7cb6203d06737518c1f00e5fe6d0c1c60d4966472c7eb13dfacb2084733a749` |
| `AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md` | `01b9982a14c3c47b2c5c35c085a0fa39d14eac617631c4bde484d78d07587c48` |
| `AC11_RELEASE_LOCK.json` | `b73e32a0b5586e62eea4a1fddd0e9053ad30b6e649406abd42c809a18c5d30c4` |
| `AC11_PREREGISTRATION_V1_4_0_AC11.md` (frozen, unchanged) | `f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e` |

---

## 5. Release-lock verification call sites in both runners

### `run_ac11_confirmatory.py` — `main()`, Step 9
Located after Step 8 (`verify_runtime_provenance_against_manifest()`) and before `os.makedirs(CONFIG["output_dir"], ...)` — i.e., before any computation, checkpoint read (resume happens inside `run_confirmation()`), worker creation, or output promotion.

```python
lock_path = os.path.join(..., RELEASE_LOCK_FILENAME)              # workspace-root AC11_RELEASE_LOCK.json
rc3_draft_path = os.path.join(..., CONFIG["rc3_draft_filename"])  # AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md
manifest_path = os.path.join(..., "AC11_SOURCE_MANIFEST_SHA256.json")

expected_keys_for_lock = set(build_full_compute_list(
    size_valid_map, CONFIG["ci_methods"], CONFIG["hac_methods"]))
task_manifest_hash_for_lock = hashlib.sha256(
    json.dumps(sorted([task_key_str(k) for k in expected_keys_for_lock]),
               sort_keys=True).encode("utf-8")).hexdigest()

seed_allocation_for_lock = {
    "confirm_A": int(CONFIG["seeds"]["confirm_A"]),
    "confirm_B": int(CONFIG["seeds"]["confirm_B"]),
    "consumed_prohibited": [2026112703],
}

lock_ok, lock_detail = verify_release_lock(
    lock_path=lock_path,
    preregistration_path=rc3_draft_path,
    manifest_path=manifest_path,
    code_version=CONFIG["code_version"],           # v1.4.1-rc3 (runtime CONFIG)
    task_manifest_hash=task_manifest_hash_for_lock,
    seed_allocation=seed_allocation_for_lock,      # from runtime CONFIG
)
if not lock_ok:
    raise SystemExit(f"RELEASE-LOCK BLOCK: {lock_detail} — refusing to start (fail-closed).")
print(f"Release lock: {lock_detail}")
```

### `run_ac11_confirmatory_parallel.py` — `main()`, Step 9
Same structure, gated on `not args.dev` (dev mode is exploratory-only, no release lock). Located after `_verify_provenance_against_pinned_manifest()` and before output-directory setup / worker creation.

Both call sites pass runtime CONFIG values (`code_version`, `seeds`, task manifest hash computed from the live `DGP_SIZE_VALID_CI`) — no hardcoded expected values different from CONFIG. Protocol version is checked internally by `verify_release_lock()` against `RELEASE_LOCK_PROTOCOL = "v1.4.1-RC3-DRAFT"`.

The frozen `v1.4.0-AC11` remains the governance anchor for confirmatory identity (preregistration identity check `verify_preregistration_identity` against `F79AFAF6…`). The RC3 DRAFT + RC3 release lock are described as runtime-verified **only because** `main()` actually calls `verify_release_lock()` against the live files.

---

## 6. Diagnostic-only schema and status behavior

### Schema (Variant A, per cell)
Each diagnostic cell contains:
```
{
  "dgp_id": str,              # e.g. "AC-N1"
  "method": str,              # e.g. "hac_fixed_lag"
  "conf_level": float,        # 0.90 / 0.95 / 0.99
  "covered": int,             # covered replications
  "total": int,               # = n_rep (10,000; invalid CIs counted as non-covered)
  "coverage": float,          # covered / total
  "true_beta": float,
  "nominal": float,
  "mc_in_band": bool,         # MC band screening flag ONLY — never PASS
  "mc_ci_lo": float,          # fixed MC CI lower bound (screening)
  "mc_ci_hi": float,          # fixed MC CI upper bound (screening)
  "cp_lo": float,             # exact Clopper–Pearson lower bound
  "cp_hi": float,             # exact Clopper–Pearson upper bound
  "cp_confidence_level": float,  # fixed 0.95
  "execution_mode": "diagnostic",
  "variant": "A",
  "status": "DIAGNOSTIC_RUN_COMPLETED"
}
```

### Status behavior
- **`DIAGNOSTIC_RUN_COMPLETED`**: set only when all expected tasks complete and the diagnostic report is written and passes `diagnostic_output_cannot_be_claim_bearing()`.
- **`STATISTICAL_VALIDATION_APPROVED`**: impossible under Variant A. The constant is defined but never emitted by diagnostic code; `diagnostic_output_cannot_be_claim_bearing()` rejects any payload carrying it.
- **No method-level PASS**: no `pass_mc_ci` field in diagnostic cells; `diagnostic_output_cannot_be_claim_bearing()` rejects any `pass_mc_ci` key.
- **No family-level PASS**: `family_status == "PASS"` rejected.
- **No equivalence claim / validity claim**: `equivalence_claim` / `validity_claim` keys rejected.
- **MC bands**: shown only as `mc_in_band` in-band/out-of-band screening flags (never acceptance criteria).

### Execution
- Serial runner: `CONFIG["execution_mode"] = "diagnostic"` → `run_diagnostic()` for both series.
- Parallel runner: `--diagnostic` flag → `run_diagnostic_serial()` (serial by construction, no claim-bearing parallel output).

---

## 7. Clopper–Pearson implementation and explicit confidence level

Implemented in `code/stats_ac_ci.py`:

```python
def clopper_pearson_interval(x: int, n: int, confidence: float = 0.95):
    """Exact (Clopper–Pearson) two-sided CI for binomial proportion p = x/n.
    lower = Beta(alpha/2; x, n-x+1)   (0 if x == 0)
    upper = Beta(1-alpha/2; x+1, n-x) (1 if x == n)
    where alpha = 1 - confidence.
    """
```

**Explicit confidence level:** `DIAGNOSTIC_CP_CONFIDENCE_LEVEL = 0.95` (95%), defined in `ac11_runner_common.py` and passed via `CONFIG["diagnostic_confidence_level"]`. Fixed, not inferred from results.

**MC band screening flag** (separate from CP):
```python
def mc_band_screening_flag(coverage, nominal, n_rep):
    mc_lo, mc_hi, _ = _mc_ci_coverage(nominal, n_rep)  # fixed n_rep=10000 band
    return (mc_lo <= coverage <= mc_hi), mc_lo, mc_hi
```
Band: 90%=[0.8941,0.9059], 95%=[0.9457,0.9543], 99%=[0.9880,0.9920] at n_rep=10,000. Used only as `mc_in_band` screening flag under Variant A.

Tests verify CP against `scipy.stats.beta.ppf` (exact match), edge cases (x=0 → lo=0; x=n → hi=1), confidence-level ordering (99% > 95% > 90% width), and invalid input rejection.

---

## 8. Negative Gate tests

`test_diagnostic_gate.py` (8 tests, all PASS):
1. Registered diagnostic protocol + synthetic source → `can_run_diagnostic` ALLOW (no critic required).
2. Missing registry → BLOCK.
3. Unregistered hypothesis → BLOCK.
4. Non-synthetic (holdout) data source → BLOCK.
5. Empty params → BLOCK.
6. Diagnostic ALLOW does NOT imply confirmatory ALLOW (`can_run_confirmatory` still BLOCKs without critic).
7. Confirmatory `multiplicity_method="none"` still BLOCKS (gate NOT weakened).

`test_release_lock.py` (8 tests, all PASS):
1. Correct release → PASS.
2. Altered preregistration → BLOCK.
3. Altered source manifest → BLOCK.
4. Missing lock field → BLOCK.
5. Wrong code version → BLOCK.
6. Wrong task manifest hash → BLOCK.
7. Wrong seed allocation → BLOCK.
8. Missing lock file → BLOCK.

`test_experiment_gate.py` (7 tests, all PASS): confirmatory gate negative tests — missing registry, missing synthetic authorization, missing critic approval, wrong critic ID, wrong protocol version, critic APPROVED but no critic_id, all BLOCK. Fully-aligned isolated test fixture → ALLOW (test fixture only, not real governance approval).

---

## 9. Runtime Gate/Registry provenance proof

`verify_runtime_provenance_against_manifest()` (called in both runners' `main()` before any worker starts) verifies:
- Every required runner module's actual SHA-256 (from `module.__file__`) against the pinned manifest. Missing module or missing manifest key → `SystemExit` (BLOCK, never silently skip).
- Experiment Gate module (`experiment_engine/experiment_gate.py`) SHA-256 if present in manifest.
- Hypothesis Registry module loaded from `research_platform/experiment_engine/hypothesis_registry.py` via `get_runtime_provenance()`; `missing: True` → BLOCK.

The exact imported modules are the same modules whose hashes are validated: both runners load the gate and registry by file path from `D:\ft_userdata\research_platform\experiment_engine\`, and those paths' SHA-256 values are required entries in `AC11_SOURCE_MANIFEST_SHA256.json`. No separate staging copy is trusted (`code/gate/experiment_gate.py` and `code/hypothesis_registry.py` are staging copies but runtime loads from `research_platform`).

`AC11_SOURCE_MANIFEST_SHA256.json` now includes 11 entries (9 staging modules + 2 external runtime modules), with `_manifest_hash = b7cb6203…`. `verify_release_lock()` binds `source_manifest.sha256` to this value.

---

## 10. Corrected DGP map

Verified in `dgp_ac.py` (positive-control functions delegate to their null counterparts with only β₁ changed):

| Positive | Null | Relationship | Inherits size-validity? |
|---|---|---|---|
| AC-P1 | AC-N1 | `dgp_AC_P1_iid` → `dgp_AC_N1_iid` | Yes |
| AC-P2 | AC-N2 | `dgp_AC_P2_ar1_errors` → `dgp_AC_N2_ar1_errors` | Yes |
| AC-P3 | AC-N3 | `dgp_AC_P3_persistent_x` → `dgp_AC_N3_persistent_x` | Yes |
| AC-P4 | AC-N4 | `dgp_AC_P4_hetero_time` → `dgp_AC_N4_hetero_time` | Yes |
| AC-P5 | AC-N5 | `dgp_AC_P5_x_dependent_variance` → `dgp_AC_N5_x_dependent_variance` | Yes |
| AC-P6 | AC-N8 | `dgp_AC_P6_heavy_tails` → `dgp_AC_N8_heavy_tails` | Yes |
| AC-P7 | AC-N9 | `dgp_AC_P7_structural_break` → `dgp_AC_N9_structural_break` | Yes |
| AC-P8 | AC-N10 | `dgp_AC_P8_overlapping` → `dgp_AC_N10_overlapping` | Yes |
| AC-P9 | — | `dgp_AC_P9_regime_effect` (regime-switching β₁(t)) | **No** — different structure |
| AC-P10 | AC-N12 | `dgp_AC_P10_combination` → `dgp_AC_N12_combination` | Yes, but N12 is SIZE_INVALID |

P9 and AC-N12/AC-P10 are absent from `DGP_SIZE_VALID_CI` (no coverage computed). AC-P10 maps to N12 (SIZE_INVALID), so P10 is also not eligible.

### Translation-equivariance argument (P1–P8, P10)
For P1→N1 … P8→N10 and P10→N12, the DGP is linear in β₁ with additive error (y = β₀ + β₁·x + ε). The studentized pivot T = (β̂₁ − β₁)/se(β̂₁) is invariant to a constant β₁ shift under Assumptions 1–5 (linear additive DGP; shift-invariant SE; residual-centered bootstrap conditional on X; coupled innovations; shift-invariant HAC spectral density). Therefore P(CI contains β₁* \| β₁=β₁*) = P(CI contains 0 \| β₁=0), and size-validity at β₁=0 carries to β₁>0.

**Caveat:** Type I error at β₁=0 by itself does NOT prove CI coverage. Inheritance rests on the equivariance argument, not on Type I error alone. AC-P9 (time-varying β₁(t)) violates the constant-β₁ assumption and is excluded from inheritance (descriptive only).

---

## 11. Exact test command, count, output and environment

**Command:**
```
py run_all_tests.py
```
**Working directory:** `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3\`
**Environment:** Python 3.12.10, numpy 2.5.4, scipy 1.18.1, Windows PowerShell.

**Test count:** 20 test suites auto-discovered from `tests/`:
1. test_clopper_pearson.py
2. test_d10_quality_validation.py
3. test_d1_coverage_pass_contract.py
4. test_d3_d4_task_identity.py
5. test_d5_fail_closed_resume.py
6. test_d6_d9_merge_blocker.py
7. test_d7_dev_isolation.py
8. test_d8_d11_d12.py
9. test_defect_fixes.py
10. test_dgp_map.py
11. test_diagnostic_gate.py
12. test_diagnostic_mode.py
13. test_e2e_dev_serial.py
14. test_experiment_gate.py
15. test_hac_invalid_ci.py
16. test_manifest_gate.py
17. test_preflight.py
18. test_provenance.py
19. test_release_lock.py
20. test_seed_routing.py

**Result:** ALL 20 TEST SUITES PASSED.

**Full stdout/stderr log:** `tests_run_log.txt` (workspace root) — complete output of every suite, exact command, environment versions.

No Confirmatory A/B executed. No seeds 555774268 or 2026112704 consumed. No new seeds generated.

---

## 12. Remaining owner decisions

| # | Decision | Status |
|---|----------|--------|
| 1 | Equivalence margin δ for TOST (Variant B false-acceptance control) | OPEN — not selected, not invented |
| 2 | FWER control (Holm-Bonferroni) over family F | OPEN — not auto-applied |
| 3 | Whether AC-11 acceptance is descriptive-only or claim-bearing | OPEN — owner + independent critic |
| 4 | Independent critic signoff = APPROVED on v1.4.1-RC3-DRAFT + RC3 code | PENDING (external critic) |
| 5 | Research Status lifted from PAUSED | NOT DONE (currently PAUSED) |
| 6 | `can_run_confirmatory = ALLOW` | NOT DONE |
| 7 | Preregistration v1.4.1-RC3-DRAFT FROZEN + SHA-256 recorded | NOT DONE (currently DRAFT) |
| 8 | External trusted timestamp on preregistration SHA-256 | NOT OBTAINED — owner must obtain external TSA/OpenTimestamps timestamp or record explicit waiver |

No confirmatory execution may proceed until all governance preconditions are met.

---

## 13. Current STOP, PAUSED and Gate state

- `user_data/autonomous_stop.txt`: **STOP** (unchanged, not modified)
- `user_data/data_acquisition_stop.txt`: **STOP** (unchanged)
- Research Status: **PAUSED** (not lifted)
- `user_data/exploratory_only_state.json`: `mode=EXPLORATORY_ONLY`, `active=true`, `authorized_by=owner`, `confirmatory_status=BLOCKED`
- `can_run_confirmatory`: **≠ ALLOW** (BLOCKED — requires critic APPROVED, Research Status lifted, multiplicity policy approved)
- Independent critic signoff: **PENDING**
- Protected Holdout: **closed** (not accessed)
- Production: **unchanged**

---

## Completion criterion

The targeted remediation is complete: the actual runner implements the exact behavior promised by the v1.4.1-RC3-DRAFT preregistration (release-lock verified fail-closed before any computation; diagnostic-only Variant A mode with Clopper–Pearson intervals, no PASS, `DIAGNOSTIC_RUN_COMPLETED`, `STATISTICAL_VALIDATION_APPROVED` impossible; separate non-weakened confirmatory gate; external gate/registry provenance pinned; corrected DGP map P1→N1…P10→N12 with P9 restriction). All negative checks demonstrate fail-closed behavior (20/20 test suites pass).

**No Confirmatory A/B executed. No GO declared.**
