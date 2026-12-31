# AC-11 Source Lineage Decision — HYBRID 3.0 Phase AC-11

**Project:** HYBRID 3.0 — Phase AC-11  
**Phase:** 1 — Post-Audit Reconciliation and Prospective Specification (DOCUMENTATION MODE ONLY)  
**Research Status:** PAUSED | **STOP:** ACTIVE | **can_run_confirmatory:** NOT ALLOW | **Experiment Gate:** BLOCK | **D9:** PENDING | **VALID_LOCK:** NOT PROVISIONED  
**Baseline repository:** `D:\ft_userdata\r4_work\evidence\r4_source`, branch `ac11-governance-technical-remediation-2026-12-20`, HEAD `907b9ac988bae13f6c3898ddd52505e7e3ce3679`

## Purpose

Determine the canonical source lineage for the AC-11 statistical/governance modules. **No source files are altered in this phase.** This is a recommendation and analysis document only. The canonical lineage must be selected by content, commit ancestry, manifest references, handoff reports, actual runtime imports, tests, behavioral differences, and unresolved defects — NOT by newest timestamp.

## Methodology

- File hashes computed over raw bytes (SHA-256).
- Manifest pin read from `code/SHA256_MANIFEST.json`.
- Working-tree hashes computed for modified files.
- Behavior inspected by reading source (no execution).
- No confirmatory runner executed; no seeds generated; no holdout accessed.

## A. Per-module lineage table

| Module | Canonical candidate | Current repository version (SHA-256) | Manifest-pinned version (SHA-256) | Handoff version (SHA-256) | Match? | Material behavioral differences | Unresolved defects | Required remediation |
|--------|---------------------|--------------------------------------|-----------------------------------|---------------------------|--------|--------------------------------|--------------------|----------------------|
| `code/stats_ac_ci.py` | `code/stats_ac_ci.py` (single copy present) | `A9626F58828269AFC97EDDC8181C333D0ADED5B4B2CBC121178A5E2683D8F078` | `A9626F58828269AFC97EDDC8181C333D0ADED5B4B2CBC121178A5E2683D8F078` | Not separately located in tree | YES | None (single copy; matches pin) | Cross-path consistency with `stats_ac.py` HAC CI (Inf SE not rejected) | Confirm HAC/non-finite handling; add tests for NaN/±Inf SE and bounds |
| `code/ac11_runner_common.py` | Undecided: manifest-pinned vs working-tree | `27731495AD9A1C28564BD518B5ACA6DFBA063028F4458836E80C422EFCBAD9AE` (modified) | `02be3980d4b39ab554713cb6dc5db34d03d56965dbacc117a78044bf43fd0924` | Not separately located | NO | Working tree differs from manifest pin (145 lines changed per git diff) | Which version is canonical not determined | Reconcile: restore manifest-pinned OR update manifest to working-tree, with documented rationale |
| `gate/experiment_gate.py` | Undecided | `ED50733678EE29CCAED35BA828868E9B41398C159337810F2691E87C46F9C8E7` (modified) | NOT in `code/SHA256_MANIFEST.json` (gate/ not covered) — UNMANIFESTED | Not separately located | N/A (unmanifested) | Hard-coded `multiplicity_family_size == 441` (legacy constant); placeholder parameters | Unmanifested Gate; hard-coded 441 not derived from E_cell | Add to source manifest OR explicitly de-manifest with rationale; replace hard-coded 441 with E_cell from frozen membership list |
| `code/stats_ac.py` | `code/stats_ac.py` | Not independently hashed (not modified per git status) | `0314f36e658641d20f21f0cea3313f73d6777e1e6d6e0d8bb976f5f9c3a821f4` | Not separately located | Not confirmed | `hac_confidence_intervals` validity mask `(~np.isnan(se)) & (se > 0)` does NOT reject ±Inf SE | Inf SE → infinite CI bounds counted as valid/covered (silent-coverage bug) | Fix: reject ±Inf SE; NaN SE → invalid; non-finite lo/hi → non-covered; add tests |
| `code/dgp_ac.py` | `code/dgp_ac.py` | Not independently hashed (not modified per git status) | `9e9fa5f728376ee7691fb09739f595074aa194cd4f1ee43b3ec1d72dda8aa680` | Not separately located | Not confirmed | Positive-control DGPs delegate to AC-N* with same seed; beta equivalence holds for AC-P1..P8, P10; AC-P9 regime case not equivalent | Bootstrap seed wiring across beta variants runner-dependent, not confirmed | Confirm bootstrap-seed wiring; document AC-P9 exclusion |
| `code/run_ac11_confirmatory.py` | Not canonical (confirmatory; must not execute) | `51db490b69e812ebbd2d0c7090da2443587b3a6d5f142eba9236f874fe288e3c` (manifest pin) | `51db490b69e812ebbd2d0c7090da2443587b3a6d5f142eba9236f874fe288e3c` | Not separately located | Not confirmed (not modified per git) | Confirmatory runner — must not be executed in this phase | Not executed; no confirmatory path authorized | Do not execute; hash must be bound in VALID_LOCK when signed |
| `code/ac11_governance.py` | `code/ac11_governance.py` | Not independently hashed (not modified per git status) | `bbf286dd90d54c5cb3ee06b19a53a5a8af249b3296617572a07cb2d9f81007da` | Not separately located | Not confirmed | Not behaviorally inspected in depth | Not inspected | Inspect if governance behavior is relied upon |
| `code/ac11_release_lock.py` | `code/ac11_release_lock.py` | Not independently hashed (not modified per git status) | `5645ea3de067885d14f5a87c33af4756bd76f5301f18461702c212d78b15b632` | Not separately located | Not confirmed | Not behaviorally inspected in depth | Not inspected | Inspect if release-lock behavior is relied upon |

**Note on `stats_ac.py` hash:** `code/stats_ac.py` is not listed as modified in `git status` (only `ac11_runner_common.py` and `experiment_gate.py` are modified), so its working-tree bytes equal HEAD. It was not separately hashed in this phase but its manifest pin is recorded above for reference.

## B. Non-finite CI handling — required behavior (intended, not yet implemented in canonical source)

| Situation | Required behavior | Current status (`stats_ac.py` `hac_confidence_intervals`) | Current status (`stats_ac_ci.py` `_coverage_from_ci`) |
|-----------|-------------------|----------------------------------------------------------|------------------------------------------------------|
| NaN standard error | Invalid replicate | Rejected (`~np.isnan(se)` false) | Marked invalid; non-covered |
| +Inf standard error | **Invalid** (must be rejected) | **NOT rejected** (`se > 0` is true for Inf) → infinite bounds counted as valid | Marked invalid; non-covered |
| −Inf standard error | **Invalid** (must be rejected) | **NOT rejected** → infinite bounds counted as valid | Marked invalid; non-covered |
| Non-finite CI lower bound | Non-covered / invalid | Not explicitly checked | Checked (`np.isfinite(ci_lo)`) |
| Non-finite CI upper bound | Non-covered / invalid | Not explicitly checked | Checked (`np.isfinite(ci_hi)`) |
| lo > hi | Invalid | Not checked | Checked (`ci_lo <= ci_hi`) |
| Invalid replicate | Counted as non-covered; denominator = total n_rep | Not applied (Inf counted as valid/covered) | Applied (invalid counted as non-covered) |

**Confirmed defect:** `hac_confidence_intervals` accepts ±Inf SE and produces infinite CI bounds that count as valid and would count as coverage (since −Inf ≤ true_beta ≤ +Inf is true). This contradicts the required behavior. It must be fixed in canonical source with tests before any source is pinned.

**Cross-path inconsistency:** `stats_ac_ci.py` `_coverage_from_ci` correctly handles non-finite bounds; `stats_ac.py` `hac_confidence_intervals` does not reject ±Inf SE. The two paths are inconsistent.

## C. stop_invalid_fraction_max wiring

| Item | Status | Evidence |
|------|--------|----------|
| `stop_invalid_fraction_max` referenced | Reported by audit | Audit finding G |
| Wired into runtime | **UNCONFIRMED** | Not located in `gate/experiment_gate.py` or inspected portions of `code/ac11_runner_common.py` |
| Required | Must be wired into runtime with fail-closed behavior | Preregistration rule |

**Status:** Not confirmed wired. Recommend wiring + test, or explicitly document as unwired with rationale. Do not assume it is enforced.

## D. Runtime hash coverage

| Coverage item | Status | Evidence |
|---------------|--------|----------|
| `code/` modules (13 files) | Covered by `code/SHA256_MANIFEST.json` | Manifest present |
| `gate/experiment_gate.py` | **NOT covered** (gate/ not in manifest) | Manifest keys lack gate/ |
| Full runner dependency coverage | **INCOMPLETE** | VALID_LOCK source_manifest fields are placeholders |
| VALID_LOCK source manifest hash | Placeholder | `PLACEHOLDER_VERIFY_AGAINST_ACTUAL_MANIFEST_BYTES` |

**Status:** Runtime hash coverage is incomplete. Gate modules and full runner coverage are missing; VALID_LOCK placeholders are explicitly rejected by `verify_lock_signature()`.

## E. Lineage decision (recommendation; not yet effected)

1. **stats_ac_ci.py:** Canonical candidate is the single present copy (matches manifest pin). Retain, subject to HAC cross-path consistency fix.
2. **ac11_runner_common.py:** Do NOT select by timestamp. Reconcile the manifest-pinned version (`02be3980…`) vs the working-tree version (`27731495…`) by content/behavior; document rationale for the chosen canonical version.
3. **experiment_gate.py:** Either add to the source manifest (with its actual hash `ED507336…`) or explicitly de-manifest with rationale. Replace hard-coded `multiplicity_family_size == 441` with E_cell from the frozen membership list.
4. **stats_ac.py / hac_confidence_intervals:** Fix the ±Inf SE acceptance defect; align with `stats_ac_ci.py` `_coverage_from_ci` behavior; add tests for NaN/±Inf SE and non-finite bounds.
5. **stop_invalid_fraction_max:** Wire into runtime or document as unwired.
6. **Runtime hash coverage:** Extend to gate/ modules and full runner dependencies; replace VALID_LOCK placeholders with actual hashes when the lock is signed.

**Explicitly NOT done:** No source file altered, created, or deleted in this phase. No canonical version finally effected pending the above reconciliation. The source manifest and protocol must not point to conflicting lineages.

## F. Open verification items

- `stats_ac.py` working-tree SHA-256 not independently computed in this phase (not modified per git status, but hash not recorded).
- `ac11_governance.py` and `ac11_release_lock.py` behavior not inspected in depth.
- Handoff versions of modules not separately located in this tree.
- Bootstrap-seed identity across beta variants not confirmed from runner source.
