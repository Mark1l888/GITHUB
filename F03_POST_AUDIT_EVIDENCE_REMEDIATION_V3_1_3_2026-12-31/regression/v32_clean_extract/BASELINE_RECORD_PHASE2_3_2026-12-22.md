# AC-11 Phase 2.3.2.3 Baseline Record — D9 Remediation

**Date:** 2026-12-22  
**Mode:** DEVELOPMENT + NON-CONFIRMATORY VALIDATION (confirmatory execution NOT AUTHORIZED)  
**Research Status:** PAUSED | **STOP:** ACTIVE | **can_run_confirmatory:** NOT ALLOW | **Experiment Gate:** BLOCK | **D9:** PENDING | **VALID_LOCK:** UNSIGNED CANDIDATE

## 1. Repository baseline (pre-modification, this phase)

| Item | Value |
|------|-------|
| Repository path | `D:\ft_userdata\r4_work\evidence\r4_source` |
| Git branch | `ac11-governance-technical-remediation-2026-12-20` |
| HEAD SHA | `907b9ac988bae13f6c3898ddd52505e7e3ce3679` |
| Working-tree status | DIRTY (23 modified tracked, many untracked) |
| git status (tracked modified) | `D9_REMEDIATION_PACKAGE_V16.zip`, `D9_REMEDIATION_PACKAGE_V16.zip.sha256`, `code/SHA256_MANIFEST.json`, `code/ac11_release_lock.py`, `code/ac11_runner_common.py`, `code/run_ac11_confirmatory.py`, `code/stats_ac.py`, `code/stats_ac_ci.py`, `code/ta_coordinator.py`, `code/trust_bootstrap.py`, `gate/experiment_gate.py`, `pytest.ini`, `tests/conftest.py`, `tests/test_dep10_external_checkpoint.py`, `tests/test_functional_completeness.py`, `tests/test_governance_race.py`, `tests/test_package_layout.py`, `tests/test_r4_remediation.py`, `tests/v15/test_execution_context.py`, `tests/v15/test_final_claim_ordering.py`, `tests/v15/test_trust_anchor_runtime.py`, `tests/v17/test_trust_bootstrap_mutations.py`, `update_manifest.py` (deleted) |

## 2. Key pre-existing artifacts (baseline hashes, recomputed 2026-12-22)

| Artifact | Path | SHA-256 | Size | Status |
|----------|------|---------|------|--------|
| Gate source | `gate/experiment_gate.py` | `4BEECFB64E8ACA5CCDD659B6FBC884CC35C56E6ECCA26622C802C53700241726` | ~9.3KB | MODIFIED vs manifest pin |
| Runner | `code/run_ac11_confirmatory.py` | `A76F4E8E812DAD58C7C61053EF98C6A92682E5864B9795B861B00FA1882E8D48` | 64,643 | Matches release-lock runner_sha256 |
| stats_ac.py | `code/stats_ac.py` | `30796DB5CC6438ABFBF7B31E55497B1066B38302FA64AD655AEF5A57E5B5391D` | 69,703 | Corrected prospective |
| stats_ac_ci.py | `code/stats_ac_ci.py` | `D25DBCFF5B7D171CC0E18A12D5551842295E78B691C550FB50E5578CD54EE045` | 59,579 | Corrected prospective |
| Frozen stats_ac.py | `code/frozen_v1_4_0_AC11/stats_ac.py` | `0314F36E658641D20F21F0CEA3313F73D6777E1E6D6E0D8BB976F5F9C3A821F4` | 69,661 | FROZEN (must remain) |
| Frozen stats_ac_ci.py | `code/frozen_v1_4_0_AC11/stats_ac_ci.py` | `A9626F58828269AFC97EDDC8181C333D0ADED5B4B2CBC121178A5E2683D8F078` | 51,813 | FROZEN (must remain) |
| Source manifest | `code/SHA256_MANIFEST.json` | `BBB253A72F369132030076C10F9C1987EEFB155B5AF9F1FA7ABF874A0CF6F9A2` | — | Present; pins gate as `4beecfb6...` |
| DQ2 successor | `AC11_DQ2_SUCCESSOR_DRAFT.json` | `3346A5995D96A2BEAD9276CC98D825D6EEC8348AE4EEBCC7F49B9BC118940A07` | — | DRAFT |
| DQ2 legacy artifact | `AC11_DQ2_FAMILY_MEMBERSHIP_F.json` | `E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855` | 0 | EMPTY (= SHA-256 of empty input) |
| Release lock candidate | `AC11_RELEASE_LOCK_v1_5_CANDIDATE.json` | — | — | UNSIGNED; gate_sha256=`092639ca...` (MISMATCH vs actual `4beecfb6...`) |
| VALID_LOCK template | `VALID_LOCK.json` | — | — | UNSIGNED template with placeholders; f_size=441 (legacy) |
| Release manifest | `AC11_RELEASE_MANIFEST_v1.4.0-AC11.json` | `8C2059B36862FB7455310A8B104692A7D08EA20BAF7BF286EE7DDEB843577A99` | 226 | EXISTS |

## 3. Test baseline (2026-12-22, `py -m pytest tests/ -p no:cacheprovider -q`)

- Full suite: **448 passed, 7 skipped** (governance/ excluded by pytest.ini `norecursedirs`)
- `tests/test_ac11_implementation.py`: 49 passed
- `tests/test_package_layout.py`: 24 passed, 7 skipped (profile-specific tests SKIPPED without --archive-path/--package-profile; do NOT validate the exact AC11 archive)

## 4. Confirmed D9 defects (this phase)

| # | Finding | Location | Status |
|---|---------|----------|--------|
| F-1 | `decide_statistical_claim()` fail-open: circular `required_cell_ids`, no independent witness universe, one-char provenance passes, tautological identity hashes | `gate/experiment_gate.py:541` | OPEN |
| F-2 | Runner integration stub: `result_artifacts_authenticated=False`, `component_result_provenance=None`, tautological identity hashes, placeholder-driven BLOCK | `code/run_ac11_confirmatory.py:3639` | OPEN |
| F-3 | Gate does not enforce `family_size == sum(E_cell) == 147`; only `!=441` and `>=1` | `gate/experiment_gate.py:443-445` | OPEN |
| F-4 | Package-layout tests skip profile-specific contract checks without --archive-path/--package-profile; stale logs/metadata | `tests/test_package_layout.py` | OPEN |
| F-5 | `gate_sha256` in release-lock candidate (`092639ca...`) != actual gate (`4beecfb6...`); legacy empty-input DQ2 artifact hash (`E3B0C44...`) used as active trust anchor; CONFIG `dq2_hash` (`1C6A1105...`) != actual DQ2 file (`3346A599...`) | `AC11_RELEASE_LOCK_v1_5_CANDIDATE.json`, `code/ac11_release_lock.py`, `code/run_ac11_confirmatory.py` | OPEN |

## 5. Governing constraints (unchanged)

- No confirmatory execution; no protected holdout; no confirmatory seeds; STOP active; Gate BLOCK; D9 PENDING; VALID_LOCK UNSIGNED; no commit/push without owner instruction.
- `user_data/autonomous_stop.txt` not touched.
