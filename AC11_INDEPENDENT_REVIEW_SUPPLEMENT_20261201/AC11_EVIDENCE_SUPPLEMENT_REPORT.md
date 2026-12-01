# AC-11 Evidence Supplement Report

**Supplement:** `AC11_INDEPENDENT_REVIEW_SUPPLEMENT_20261201`  
**Date:** 2026-12-01  
**Source repository:** `Mark1l888/GITHUB` (private)  
**Base branch:** `ac11-independent-review-evidence-20261201`  
**Original commit:** `cfed793a12d4e32590887f1433c7e8a131b0b8c2`  
**Supplement branch:** `ac11-independent-review-supplement-20261201`  

**Methodology:** Read-only evidence collection. All files copied byte-for-byte from original sources. SHA-256 verified for every file. No computations reproduced, no code modified, no experiments run.

---

## 1. Variant A — primary diagnostic run results

### Claimed run parameters
- **Run ID:** `ac11_20261129T230625Z_55ad658e`
- **Seed:** `5449285038804078282`
- **N_REP:** 10,000
- **Claimed volume:** 275 tasks / 825 coverage observations

### Files found and verified

| File | Original path | SHA-256 | Size | Role | Verification |
|---|---|---|---|---|---|
| `ci_coverage_confirmatory_confirm_A.json` | `...\results\confirmatory\confirm_A\ac11_20261129T230625Z_55ad658e\ci_coverage_confirmatory_confirm_A.json` | `82e027e0...2888` | 584,351 B | Final JSON results | Matches primary execution evidence |
| `ci_coverage_confirm_A_resume_checkpoint.json` | `...\results\confirmatory\confirm_A\ci_coverage_confirm_A_resume_checkpoint.json` | `33bd43c2...9ce7` | 615,057 B | Checkpoint / task manifest | Matches primary execution evidence |
| `ac11_diagnostic_run.log` | `...\ac11_diagnostic_run.log` | `7be46386...3627` | 36,337 B | Full execution log | Matches primary execution evidence |
| `ac11_bg_monitor.log` | `...\ac11_bg_monitor.log` | `a28546ad...769` | 1,891 B | Background monitor log | Matches primary execution evidence |
| `ac11_supervision.log` | `...\ac11_supervision.log` | `eb4d7ac6...398` | 2,218 B | Supervision log | Matches primary execution evidence |
| `ci_diagnostic_confirm_a_current.json` | `...\ac11_20261129T230625Z_55ad658e\ci_diagnostic_confirm_a_current.json` | `e80a3fce...2459` | 419 B | Canonical path pointer | Matches primary execution evidence |

### Key findings from primary evidence

1. **Seed confirmation:** `base_seed: 5449285038804078282` — matches claimed seed exactly.
2. **Run ID confirmation:** Log states `Run ID: ac11_20261129T230625Z_55ad658e` — matches claimed Run ID.
3. **Execution mode:** All results show `"execution_mode": "diagnostic"` and `"variant": "A"`.
4. **Task completion:** Checkpoint shows `completed_count: 275`. Log ends with `Diagnostic confirm_A: DIAGNOSTIC_RUN_COMPLETED - 275/275 tasks.`
5. **Coverage observations:** 275 tasks × 3 CI levels (90%, 95%, 99%) = 825 coverage observations — matches claimed volume.
6. **Completion timestamp:** `completed_at: 2026-11-30T13:23:51Z`.
7. **Code version:** `v1.4.1-rc4`.
8. **Runner source hash:** Log records `Source hash: c5e23c93d6da2431...` (truncated in log).

### Missing files
- `AC11_AUDIT_CELL_RESULTS.csv` — not found anywhere in workspace
- Row-level reconstruction CSV — not found
- Runtime source manifest (separate provenance file) — not found
- Standalone task manifest — not found (task list is embedded in checkpoint JSON)

### Status: PARTIALLY VERIFIED
All primary JSON, checkpoint, and log files are present and hash-verified. The runner hash in the log (`c5e23c93...`) is truncated and cannot be fully compared to the source file hash (`ce6d99ad...`) without the complete log value.

---

## 2. STOP and runtime provenance contradiction

### Code analysis: `enforce_stop()` and `stop_path()`

From `ac11_runner_common.py` (RC4 canonical, hash `ce6d99ad...`):

```python
def stop_path():
    """Absolute path to the autonomous STOP file."""
    return os.path.join(hybrid_root(), "user_data", "autonomous_stop.txt")
```

```python
def read_stop_status(stop_path):
    """Returns one of: "STOP", "ABSENT", "UNREADABLE"."""
    if not os.path.exists(stop_path):
        return "ABSENT"
    try:
        with open(stop_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
    except Exception:
        return "UNREADABLE"
    return content

def enforce_stop(stop_path, context="execution"):
    """Exact comparison: only the literal string "STOP" halts execution.
    Any other content -> allowed (not STOP)."""
    status = read_stop_status(stop_path)
    if status == "STOP":
        raise StopEnforced(...)
    if status == "UNREADABLE":
        raise StopEnforced(...)
    # ABSENT or other content: allowed to proceed.
    return status
```

**Key behavior:** Only the literal string `"STOP"` halts execution. `"CLEAR_DIAGNOSTIC_ONLY"`, `""`, or any other content is allowed.

### STOP file evidence

| Property | Value |
|---|---|
| Path | `D:\ft_userdata\user_data\autonomous_stop.txt` |
| Current content | `STOP` (6 bytes) |
| SHA-256 | `61178bce3fe449d77fb07ecac554330754dd70765362506d08579df57128d796` |
| LastWriteTime | 2026-11-30 16:26:36 (AFTER run completion at 13:23:51Z) |
| CreationTime | 2026-10-31 21:19:05 |

### Supervision log claims

The supervision log (`ac11_supervision.log`) records:
- `STOP SHA-256: 61178BCE3FE449D77FB07ECAC554330754DD70765362506D08579DF57128D796` — **this matches the hash of "STOP"**
- `STOP=CLEAR_DIAGNOSTIC_ONLY (correct for active run)` — **claims content was CLEAR_DIAGNOSTIC_ONLY**
- Constraint: `STOP file = CLEAR_DIAGNOSTIC_ONLY during run; restore to "STOP" on completion/abort`

### Contradiction

The STOP SHA-256 recorded in the supervision log (`61178bce...`) is the hash of the string `"STOP"`, NOT `"CLEAR_DIAGNOSTIC_ONLY"`. This means:

1. Either the STOP file contained `"STOP"` during the run (and the log's claim of `CLEAR_DIAGNOSTIC_ONLY` is incorrect)
2. Or the hash recorded in the log is wrong

The current STOP file contains `"STOP"` with this same hash, and was last modified after the run completed. **No historical evidence exists of the STOP file's actual content at the run start time (2026-11-29T23:06:25Z).**

### Can Variant A complete if STOP contained "STOP"?

No. `enforce_stop()` raises `StopEnforced` when status == `"STOP"`. If the STOP file contained `"STOP"` at run start, the diagnostic run could not have started.

### Status: CONTRADICTION
The hash evidence (STOP file hash matches "STOP") contradicts the log claim (STOP was CLEAR_DIAGNOSTIC_ONLY). The actual STOP state at run start time cannot be verified. **Do not conclude STOP was bypassed without knowing the actual state at launch time.**

---

## 3. Validation A/B — per-DGP evidence

### Validation A
- **Seed:** 2026112502
- **N_REP:** 10,000
- **DGPs:** 42 (12 null AC-N1:N12, β₁=0.0 + 30 positive AC-P1:P10 × 3 effect sizes {0.10, 0.20, 0.40})
- **dgp_ac.py SHA-256:** `13a6608602bb4b97f5b47660857be312c15f51596c377d40af685db2b1e0ac03` — **matches expected hash**
- **Status:** All 42 per-DGP JSON files present, manifest, aggregate, and multiple-testing outputs present

### Validation B
- **Seed:** 2026112503
- **N_REP:** 10,000
- **DGPs:** 42 (same structure as Validation A)
- **dgp_ac.py SHA-256:** `13a6608602bb4b97f5b47660857be312c15f51596c377d40af685db2b1e0ac03` — **matches expected hash**
- **Status:** All 42 per-DGP JSON files present, manifest, aggregate, and multiple-testing outputs present

### Historical dgp_ac.py
Found at `D:\ft_userdata\AC11_C06_CLEAN_RUN\dgp_ac.py` (also in `AC11_C06_ARCHIVE_VERIFY` and `AC11_C06_FINAL_PACKAGE`):
- **SHA-256:** `13a6608602bb4b97f5b47660857be312c15f51596c377d40af685db2b1e0ac03` — **matches expected hash exactly**
- This is NOT the RC4 canonical version (RC4 canonical dgp_ac.py hash: `c4a33499...`)

### Status: VERIFIED
All 42 Validation A and 42 Validation B per-DGP results found. Historical dgp_ac.py matches expected SHA-256. However, Validation A/B used dgp_ac.py hash `13a66086...` (historical), while RC4 canonical uses `c4a33499...` — different source versions.

---

## 4. 275 vs 304 task reconciliation

### 304 original tasks
Source: Confirmatory execution log (`confirmatory_run.log` from `AC11_CI_COVERAGE_STAGING`):
- `CI coverage computations: 304 (243 bootstrap/wild/subsampling, 61 HAC)`
- Seed: 2026112703 (confirmatory_A)
- Log is truncated — shows tasks 1-26 of 304 only

### 275 Variant A tasks
Source: Checkpoint `ci_coverage_confirm_A_resume_checkpoint.json`:
- `completed_count: 275`
- Run ID: `ac11_20261129T230625Z_55ad658e`
- Seed: 5449285038804078282
- Mode: diagnostic, variant: A

### Task breakdown from checkpoint

**Null DGPs (β₁=0.0): 83 tasks**
| DGP | Methods |
|---|---|
| AC-N1 | 11 (block_bs, stationary_bs, wild_rad, wild_mam, DWB_rad, DWB_mam, block_wild_rad, block_wild_mam, subsampling, hac_fixed_lag, hac_andrews) |
| AC-N2 | 6 (block_wild_rad, block_wild_mam, DWB_rad, DWB_mam, hac_prewhiten, subsampling) |
| AC-N3 | 6 |
| AC-N4 | 9 |
| AC-N5 | 9 |
| AC-N6 | 5 |
| AC-N7 | 6 |
| AC-N8 | 8 |
| AC-N9 | 9 |
| AC-N10 | 6 |
| AC-N11 | 8 |
| AC-N12 | **NOT IN VARIANT A** |

**Positive DGPs (β₁ ∈ {0.1, 0.2, 0.4}): 192 tasks**
| DGP | Methods × 3 β₁ values |
|---|---|
| AC-P1 | 11 × 3 = 33 |
| AC-P2 | 6 × 3 = 18 |
| AC-P3 | 6 × 3 = 18 |
| AC-P4 | 9 × 3 = 27 |
| AC-P5 | 9 × 3 = 27 |
| AC-P6 | 8 × 3 = 24 |
| AC-P7 | 9 × 3 = 27 |
| AC-P8 | 6 × 3 = 18 |
| AC-P9 | **NOT IN VARIANT A** |
| AC-P10 | **NOT IN VARIANT A** |

### 29 excluded tasks
304 − 275 = 29 tasks missing from Variant A. Candidates for exclusion:
- AC-N12 (all methods) — DGP documented as blocker
- AC-P9 (all methods × 3 β₁) — DGP documented as descriptive only
- AC-P10 (all methods × 3 β₁) — linked to AC-N12 blocker

However, **the exclusion reason for each individual task cannot be established** from the available evidence because:
1. No standalone 304-task manifest exists for comparison
2. The confirmatory execution log is truncated (shows only 26 of 304 tasks)
3. No document maps each of the 304 tasks to an inclusion/exclusion rule

**Per instructions: "Не выводи причину исключения из разницы 304−275. Если задача не имеет доказанного основания исключения, пометь её EXCLUSION NOT VERIFIED."**

### Status: PARTIALLY VERIFIED
275 Variant A tasks identified from checkpoint. 304 original tasks identified from execution log (truncated). 29-task difference identified but individual exclusion reasons NOT VERIFIED.

---

## 5. RC4 source manifest and stale copies

### Release lock (`AC11_RELEASE_LOCK.json`)
- **SHA-256:** `7f6988b6416ca6248ec899e6da2e817ea198ef928c0f6c08226beb2266dd382f`
- **code_version:** v1.4.1-rc4
- **source_manifest filename:** `code/AC11_SOURCE_MANIFEST_SHA256.json`
- **source_manifest SHA-256:** `0ab566bf2e0b7de1f2f44bd02d74d775394ba5693a24b891acf91601e240c794`
- **task_count:** 275
- **task_manifest_hash:** `959504f0ab7ef8e92c7272f752d7507a44df21076e620b43f1bd1634e9f6e340`
- **diagnostic_allocation:** seed 5449285038804078282, id AC-11-CI-DIAGNOSTIC-ALLOC-1, mode diagnostic_variant_A, single_use
- **preregistration:** filename `AC11_PREREGISTRATION_V1_4_1_RC4_DRAFT.md`, SHA-256 `663be968...` (NOTE: RC4 DRAFT, not frozen v1.4.0-AC11)
- **protocol_version:** v1.4.1-RC4-DRAFT

### Source manifest (`AC11_SOURCE_MANIFEST_SHA256.json`, RC4)
- **_manifest_hash:** `0ab566bf2e0b7de1f2f44bd02d74d775394ba5693a24b891acf91601e240c794` — matches release lock
- **ac11_runner_common.py:** `ce6d99ade18591ee713e4cac89f760a407ee9b8e1d3046345ece6efbf8780390` — matches RC4 file hash
- **dgp_ac.py:** `c4a33499155a0bcc1c4fb82c315e2a2492a8498cda86674a921b1841187a61e6` — matches RC4 file hash
- **experiment_gate.py:** `144ee6d98517f289...` — matches RC4 file hash
- **hypothesis_registry.py:** `ae290d3cc312fb78...` — matches RC4 file hash

### Comparison of dgp_ac.py versions

| File | Path | SHA-256 | Version | Canonical? |
|---|---|---|---|---|
| `dgp_ac.py` (RC4) | `...\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc4\code\dgp_ac.py` | `c4a33499...61e6` | v1.4.1-rc4 | **YES** — matches source manifest |
| `dgp_ac.py` (historical) | `...\AC11_C06_CLEAN_RUN\dgp_ac.py` | `13a66086...0ac03` | RC3 or earlier | NO — HISTORICAL / NON-CANONICAL |
| `dgp_ac.py` (historical) | `...\AC11_C06_ARCHIVE_VERIFY\dgp_ac.py` | `13a66086...0ac03` | RC3 or earlier | NO — HISTORICAL / NON-CANONICAL |
| `dgp_ac.py` (historical) | `...\AC11_C06_FINAL_PACKAGE\dgp_ac.py` | `13a66086...0ac03` | RC3 or earlier | NO — HISTORICAL / NON-CANONICAL |
| `dgp_ac.py` (RC1/RC2) | `...\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\dgp_ac.py` | `dd2aa58c...4e82` | RC1/RC2 | NO — HISTORICAL / NON-CANONICAL |

### Comparison of ac11_runner_common.py versions

| File | Path | SHA-256 | Version | Canonical? |
|---|---|---|---|---|
| `ac11_runner_common.py` (RC4) | `...\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc4\code\ac11_runner_common.py` | `ce6d99ad...8390` | v1.4.1-rc4 | **YES** — matches source manifest |
| `ac11_runner_common.py` (RC1/RC2) | `...\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\ac11_runner_common.py` | `444338fd...1e03` | RC1/RC2 | NO — HISTORICAL / NON-CANONICAL |

### Release lock contents
The release lock binds: preregistration SHA-256, full source manifest hash (`0ab566bf...`), code version (v1.4.1-rc4), diagnostic allocation (seed bound), task count (275), task manifest hash (`959504f0...`). It explicitly states it is "NOT part of the hashable source-module set" and contains "NO lock/manifest hash (no cycle)."

### Preregistration correspondence
The release lock references `AC11_PREREGISTRATION_V1_4_1_RC4_DRAFT.md` (SHA-256 `663be968...`), NOT the frozen v1.4.0-AC11 (SHA-256 `f79afaf6...`). The runner code pins `PREREGISTRATION_VERSION = "v1.4.0-AC11"` with `PREREGISTRATION_PINNED_SHA256 = "F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E"`. **The release lock references a DRAFT preregistration, while the code pins a frozen version — potential mismatch.**

### Status: PARTIALLY VERIFIED
RC4 source manifest hash matches release lock. RC4 canonical files match manifest entries. Historical dgp_ac.py (`13a66086...`) matches expected hash but is NOT the RC4 canonical. Release lock references RC4 DRAFT preregistration, not frozen v1.4.0-AC11. **RC4 PROVENANCE NOT VERIFIED** for the preregistration-reference discrepancy.

---

## 6. β₁=0.10 — diagnostic-only boundary

### Where β₁=0.10 appears

| Location | β₁=0.10 present? | Evidence |
|---|---|---|
| Preregistration v1.4.0-AC11 | YES | Positive controls: β₁∈{0.10, 0.20, 0.40} (10 DGPs × 3) |
| Validation A | YES | AC-P1 through AC-P10, each with β₁=0.1, 0.2, 0.4 (30 positive DGPs) |
| Validation B | YES | Same as Validation A |
| Variant A diagnostic run | YES | AC-P1 through AC-P8 with β₁=0.1 (64 tasks total at β₁=0.1 across all positive DGPs) |
| `can_run_diagnostic()` (experiment_gate.py) | NOT ADDRESSED | Gate checks hypothesis registration and status, not β₁ values |
| `DGP_SIZE_VALID_CI` | NOT FOUND | No such function or constant found in source code |
| `build_full_compute_list()` | NOT FOUND | No such function found in source code |

### Claim boundary analysis

1. **Where β₁=0.10 is declared exploratory/report-only:** No explicit declaration found. Preregistration lists it as a positive control effect size without labeling it exploratory vs claim-bearing.

2. **Does β₁=0.10 appear in Variant A diagnostic run:** YES — confirmed in checkpoint (64 tasks at β₁=0.1 across AC-P1 through AC-P8).

3. **Does β₁=0.10 appear in claim-bearing confirmatory family:** YES — Validation A/B include β₁=0.10 positive controls.

4. **Explicit diagnostic/report-only vs claim-bearing separation:** NO explicit separation found in code. `can_run_diagnostic()` states "diagnostic conveys NO confirmatory or claim-bearing permission" but does not filter tasks by β₁ value. The same β₁=0.10 tasks appear in both diagnostic and confirmatory families.

5. **Config vs runner contradiction:** No direct contradiction found, but no enforcement mechanism exists to prevent β₁=0.10 diagnostic tasks from being treated as claim-bearing.

### Status: CLAIM BOUNDARY NOT ENFORCED
β₁=0.10 appears in both Variant A diagnostic and Validation A/B confirmatory families. No code-level separation between diagnostic/report-only and claim-bearing tasks exists.

---

## 7. Hypothesis Registry — actual state

### AC-11-CI-DIAGNOSTIC entry (from `hypotheses.jsonl`)

| Field | Value |
|---|---|
| hypothesis_id | AC-11-CI-DIAGNOSTIC |
| status | EXPLORATORY |
| registrant | build_coordinator |
| created_at | 2026-11-29T22:00:59.398207+00:00 |
| updated_at | 2026-11-29T22:00:59.398207+00:00 |
| version | 1 |
| data_version | v1.4.0-AC11 |
| entry_hash | 235d9cca49d8da9dc8a154aa2415779e69fd0d9263e0d6f16bbe2d7193742ad4 |
| independent_reviews | [] (empty) |
| num_previous_experiments | 0 |
| num_variants | 1 |

### Additional Registry evidence

| Item | Value |
|---|---|
| Registry module hash | `ae290d3cc312fb783b0c804dc4261dc9518005a90f2bae3d50357e4c3e76ab61` (matches source manifest) |
| hypotheses.jsonl hash | `e4f031c3b2e6ccec437fad809b0793b69ec607d7f5d640637b111f94b0327583` |
| Trial records linking to AC-11-CI-DIAGNOSTIC | NONE found in `trials.jsonl` |
| Blocked attempts for AC-11-CI-DIAGNOSTIC | NONE found in `blocked_attempts.jsonl` |
| Connection to Run ID `ac11_20261129T230625Z_55ad658ed` | NOT documented in Registry entry |
| Connection to diagnostic results | NOT documented in Registry entry |

### Status: PARTIALLY VERIFIED
The Hypothesis Registry entry for AC-11-CI-DIAGNOSTIC exists with status EXPLORATORY, created Nov 29, 2026 (about 1 hour before the Variant A run start). However, no trial records link the hypothesis to the Run ID or diagnostic results. The entry does not document permissible claims or connection to specific diagnostic outputs.

---

## Final status summary

| # | Direction | Status |
|---|---|---|
| 1 | Variant A provenance | PARTIALLY VERIFIED |
| 2 | STOP/runtime contradiction | CONTRADICTION |
| 3 | Validation A/B per-DGP completeness | VERIFIED |
| 4 | 275/304 reconciliation | PARTIALLY VERIFIED |
| 5 | Canonical RC4 manifest | PARTIALLY VERIFIED |
| 6 | β₁=0.10 boundary | CLAIM BOUNDARY NOT ENFORCED |
| 7 | Actual Hypothesis Registry | PARTIALLY VERIFIED |

### Confirmation of project immutability
No source code, preregistration, gate, registry, ledger, STOP file, or production configuration was modified. All files in this supplement are byte-for-byte copies of originals. The original repository remains unchanged.