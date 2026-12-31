# AC-11 Phase 2 Baseline Record — Technical Implementation

**Date:** 2026-12-21  
**Mode:** DEVELOPMENT + NON-CONFIRMATORY VALIDATION (confirmatory execution NOT AUTHORIZED)  
**Research Status:** PAUSED | **STOP:** ACTIVE | **can_run_confirmatory:** NOT ALLOW | **Experiment Gate:** BLOCK | **D9:** PENDING | **VALID_LOCK:** NOT PROVISIONED

## 1. Repository baseline (pre-modification)

| Item | Value |
|------|-------|
| Repository path | `D:\ft_userdata\r4_work\evidence\r4_source` |
| Git branch | `ac11-governance-technical-remediation-2026-12-20` |
| HEAD SHA | `907b9ac988bae13f6c3898ddd52505e7e3ce3679` |
| Working-tree status | DIRTY (2 modified, many untracked) |

## 2. Preserved pre-existing working-tree modifications (NOT reset/cleaned/stashed)

| File | Working-tree SHA-256 | Note |
|------|----------------------|------|
| `code/ac11_runner_common.py` | `27731495AD9A1C28564BD518B5ACA6DFBA063028F4458836E80C422EFCBAD9AE` | Differs from manifest-pinned `02be3980d4b39ab554713cb6dc5db34d03d56965dbacc117a78044bf43fd0924` |
| `gate/experiment_gate.py` | `ED50733678EE29CCAED35BA828868E9B41398C159337810F2691E87C46F9C8E7` | Not present in `code/SHA256_MANIFEST.json` (unmanifested Gate) |

## 3. git status (untracked-files=all) — recorded at baseline

Modified: `code/ac11_runner_common.py`, `gate/experiment_gate.py`.
Untracked: `governance/` (entire directory incl. `rc2/`), `AC11_DQ2_SUCCESSOR_DRAFT.json`, `AC11_HISTORICAL_REPORT_ERRATUM_2026-12-21.md`, `AC11_OWNER_DECISIONS_ADDENDUM_2026-12-21_REV2.md`, `AC11_PHASE1_REMAINING_BLOCKERS.md`, `AC11_PHASE1_SHA256_MANIFEST.json`, `AC11_POST_AUDIT_FINDINGS_RECONCILIATION_2026-12-21.md`, `AC11_PREREGISTRATION_V1_5_0_DRAFT.md`, `AC11_SOURCE_LINEAGE_DECISION.md`, `BASELINE_RECORD_PHASE1_2026-12-21.md`, `tests/test_ac11_od5b_od5c.py`, `tests/test_ac11_rc2_od5_runtime_compatibility.py`, `tests/test_ac11_v2_*.ps1` (6 files).

## 4. Key pre-existing artifacts (baseline hashes)

| Artifact | Path | SHA-256 | Size | Status |
|----------|------|---------|------|--------|
| DQ1 task manifest | `DQ1_OWNER_APPROVAL/AC11_DQ1_TASK_MANIFEST.json` | `1E68D34E51EC762244E73B69511A3B84527BAFDB94A811DDC0EB41A2D5508D41` | 238,557 | EXISTS |
| DQ2 family artifact | `AC11_DQ2_FAMILY_MEMBERSHIP_F.json` | `E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855` | 0 | EMPTY |
| Release manifest | `AC11_RELEASE_MANIFEST_v1.4.0-AC11.json` | `8C2059B36862FB7455310A8B104692A7D08EA20BAF7BF286EE7DDEB843577A99` | 226 | EXISTS |
| VALID_LOCK | `VALID_LOCK.json` | `664BCAD2691D953C5DAE9DD56568D7B1CDAF28181037AFA9D17721A79869125F` | — | UNSIGNED TEMPLATE |
| Code source manifest | `code/SHA256_MANIFEST.json` | (pins 13 code files; gate/ NOT covered) | — | Present |
| stats_ac_ci.py | `code/stats_ac_ci.py` | `A9626F58828269AFC97EDDC8181C333D0ADED5B4B2CBC121178A5E2683D8F078` | 51,813 | Matches pin |
| ac11_runner_common.py | `code/ac11_runner_common.py` | `27731495AD9A1C28564BD518B5ACA6DFBA063028F4458836E80C422EFCBAD9AE` | 30,567 | DIFFERS from pin |
| experiment_gate.py | `gate/experiment_gate.py` | `ED50733678EE29CCAED35BA828868E9B41398C159337810F2691E87C46F9C8E7` | 8,833 | UNMANIFESTED |

## 5. Recomputed DGP universe (from DQ1 manifest primary source)

| Quantity | Value |
|----------|-------|
| task_identities | 211 (83 negative + 128 positive) |
| series_executions | 422 (211 Series A + 211 Series B) |
| Unique DGP IDs in manifest | 19 (AC-N1..N11 negative; AC-P1..P8 positive) |
| Unique (dgp_id, beta1) pairs | 27 (11×0.0 + 8×0.2 + 8×0.4) |
| Unique (dgp_id, method) beta-collapsed | 147 (83 negative + 64 positive) |
| Unique methods | 12 |
| Grand total E_cell | 147 |
| Absent from claim universe | AC-N12, AC-P9, AC-P10 |

## 6. Confirmed defects (from Phase 1 audit / blockers)

| # | Defect | Location | Status |
|---|--------|----------|--------|
| D-1 | `hac_confidence_intervals` validity mask `(~np.isnan(se)) & (se > 0)` accepts +Inf SE; infinite CI bounds counted as valid/covered | `code/stats_ac.py:1383` | NOT FIXED |
| D-2 | `hac_ci_from_stats` same Inf-SE acceptance | `code/stats_ac_ci.py:650` | NOT FIXED |
| D-3 | `_coverage_from_ci` uses passed `valid` mask as-is; an Infinite-se passage can mark -Inf<=true<=+Inf as covered | `code/stats_ac_ci.py:151-158` | NOT FIXED |
| D-4 | `stop_invalid_fraction_max` present in `quality_validate_results` but wiring into runtime call path UNCONFIRMED | `code/ac11_runner_common.py:368` | UNCONFIRMED |
| D-5 | Gate hard-codes `multiplicity_family_size == 441`, `multiplicity_method="none"` | `gate/experiment_gate.py:118,92` | NOT FIXED |
| D-6 | `experiment_gate.py` unmanifested (no source hash) | `gate/experiment_gate.py` | NOT FIXED |
| D-7 | `ac11_runner_common.py` working tree differs from manifest pin; canonical version not selected | `code/ac11_runner_common.py` | NOT RESOLVED |
| D-8 | DQ2 successor is DRAFT with UNRESOLVED implementation hashes | `AC11_DQ2_SUCCESSOR_DRAFT.json` | DRAFT |
| D-9 | Delta δ and global power UNRESOLVED | `AC11_PREREGISTRATION_V1_5_0_DRAFT.md` | UNRESOLVED |

## 7. Python environment

| Item | Value |
|------|-------|
| Python | 3.12.10 (`C:\Program Files\Python312\python.exe`) |
| numpy | 2.5.4 |
| scipy | 1.18.1 |
| pytest | 9.2.0 |

## 8. Governing constraints (unchanged)

- No confirmatory execution; no protected holdout; no confirmatory seeds; STOP active; Gate BLOCK; D9 PENDING; VALID_LOCK UNSIGNED; no commit/push without owner instruction.
- `user_data/autonomous_stop.txt` not touched.
