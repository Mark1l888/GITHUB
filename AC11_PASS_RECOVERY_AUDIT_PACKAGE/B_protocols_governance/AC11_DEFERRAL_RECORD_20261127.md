# AC-11 FORMAL DEFERRAL RECORD — HYBRID 3.0 Phase AC

**Record date:** 2026-11-27  
**Record type:** Append-only deferral record (do not modify or delete prior entries)  
**Status:** DEFERRED — scientifically INCOMPLETE, RESUMABLE  

---

## 1. Owner Authorization

- **Authorization:** Owner decision (AC-11 full confirmatory validation DEFERRED).  
- **Authority:** Owner of the HYBRID 3.0 project.  
- **Explicit authorization:** Safe termination of verified AC-11 execution processes after the next completed and durably persisted computation checkpoint.  
- **NOT a cancellation:** AC-11 remains resumable and scientifically incomplete.  
- **Preregistration:** Frozen preregistration v1.1.1-AC11 is NOT rewritten. No additional owner decisions are invented here.

---

## 2. Reason for Deferral

- Preserve completed research (Series A 26/304 computations completed and checkpointed).  
- Release computational resources (PID 12104 + child 18512 consuming ~2 GB RAM and ~1.4 CPU-hours).  
- Avoid spending approximately 40 additional hours on a non-urgent infrastructure acceptance task.  
- Deferral does NOT authorize resuming research; all project restrictions remain intact.

---

## 3. Formal Operational Status

| Field | Value |
|-------|-------|
| AC11_EXECUTION_STATUS | DEFERRED |
| AC11_CONFIRMATORY_STATUS | INCOMPLETE |
| AC11_RESUMABLE | TRUE |
| AC_FINAL_STATUS | PENDING |
| READY_FOR_AF_OWNER_REVIEW | NOT SET |

AC-11 is NOT marked COMPLETED or PASS.

---

## 4. Process Identity and Termination Evidence

| Field | Value |
|-------|-------|
| Parent PID | 12104 (`py.exe`, `run_main_wrapper.py`) |
| Child PID | 18512 (`python.exe`, `run_ac11_confirmatory.py`) |
| Working directory | `D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\code\` |
| Process start | 2026-11-27 17:21:36 local (14:21:36 UTC) |
| Stop time | 2026-11-27 ~18:52 local (after checkpoint at 18:50:04) |
| Stop method | Graceful `Stop-Process` on child 18512, then parent 12104 |
| Child exited | VERIFIED ✅ (Get-Process returns nothing) |
| Parent exited | VERIFIED ✅ (Get-Process returns nothing) |
| Other python/py processes | NONE remaining ✅ |
| Unrelated processes affected | NONE ✅ |

Termination was performed only after computation #26/304 completed and its checkpoint was durably persisted (18:50:04). No active computation was interrupted mid-write.

---

## 5. Series A Progress (Confirmatory A — seed 2026112703)

| Field | Value |
|-------|-------|
| Total computations | 304 (243 bootstrap/wild/subsampling + 61 HAC) |
| Completed | 26 / 304 |
| Remaining | 278 / 304 |
| Latest completed computation | [26/304] AC-N4 dependent_wild_bootstrap_studentized_rademacher |
| Latest coverage (95%) | cov95=0.9455 (0/3 pass) — FAIL |
| Checkpointing | After each computation (durable) |
| Series A status | IN PROGRESS — halted at 26/304, resumable from checkpoint |

Series A per-DGP summary (from checkpoint `ci_coverage_confirmatory_confirm_a_checkpoint.json`):

| DGP | Methods completed | Results (coverage 90/95/99) |
|-----|-------------------|------------------------------|
| AC-N1 | block_bs, stationary_bs, wild_rad, wild_mam, DWB_rad, DWB_mam, block_wild_rad, block_wild_mam, subsampling, hac_fixed_lag, hac_andrews | Mixed PASS/PARTIAL/FAIL across levels |
| AC-N2 | DWB_rad, DWB_mam, block_wild_rad, block_wild_mam, subsampling, hac_prewhiten | Mixed |
| AC-N3 | DWB_rad, DWB_mam, block_wild_rad, block_wild_mam, subsampling, hac_prewhiten | Mostly FAIL (undercoverage) |
| AC-N4 | wild_rad, wild_mam, DWB_rad (in progress at stop) | wild_rad FAIL, wild_mam FAIL, DWB_rad FAIL |

Full per-replication detail is preserved in the checkpoint JSON.

---

## 6. Series B Status (Confirmatory B — seed 2026112704)

| Field | Value |
|-------|-------|
| Series B status | NOT STARTED (QUEUED) |
| Seed | 2026112704 |
| Total computations planned | 304 (same as Series A) |
| Checkpoint file | `ci_coverage_confirmatory_confirm_b_checkpoint.json` — does not exist (Series B never launched) |
| Series B dependency | Must run AFTER Series A completes (per preregistration §6 element 18: neither series substitutes for the other) |

---

## 7. Seed Manifest

| Seed | Value | Purpose | Status |
|------|-------|---------|--------|
| ac11_dev_seed | 2026112701 | Development (exploratory only) | COMPLETED |
| ac11_cal_seed | 2026112702 | Calibration (parameters fixed) | COMPLETED |
| ac11_confirm_A | 2026112703 | Confirmatory Series A | IN PROGRESS (26/304) |
| ac11_confirm_B | 2026112704 | Confirmatory Series B | NOT STARTED |

No seed collision occurred. Seeds are independent and recorded in `manifests/SHA256_MANIFEST.json`. Avoid accidental seed reuse on resumption.

---

## 8. Latest Checkpoint

| Field | Value |
|-------|-------|
| Path | `D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\code\results\ci_coverage_confirmatory_confirm_a_checkpoint.json` |
| Evidence copy | `D:\ft_userdata\user_data\AC11_DEFERRAL_EVIDENCE_20261127\ci_coverage_confirmatory_confirm_a_checkpoint.json` |
| SHA-256 | `0F4D5679E11C11D635D39EB12803A61E9BA29B5782C2DAEEBCA83748D146218E` |
| Size | 34,793 bytes |
| Last write | 2026-11-27 18:50:04 local |
| Valid JSON | VERIFIED ✅ (PowerShell `ConvertFrom-Json` parsed successfully) |
| Computations included | 26 / 304 (Series A computations 1–26) |
| Latest result in checkpoint | [26/304] AC-N4 dependent_wild_bootstrap_studentized_rademacher |

Final execution log:
| Field | Value |
|-------|-------|
| Path | `D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\results\confirmatory_run.log` |
| Evidence copy | `D:\ft_userdata\user_data\AC11_DEFERRAL_EVIDENCE_20261127\confirmatory_run.log` |
| SHA-256 | `214019E5597864A60BA34C70A3CC5244FA7E8E45C3C4115CA619A9D7A4F364CD` |
| Size | 3,615 bytes |
| Last entry | [26/304] AC-N4 dependent_wild_bootstrap_studentized_rademacher cov95=0.9455 (0/3 pass) [371.5s] FAIL |

---

## 9. Remaining Estimated Work

| Item | Estimate |
|------|----------|
| Series A remaining computations | 278 / 304 (221 bootstrap/wild/subsampling + 57 HAC) |
| Series A remaining time | ~18–19 hours (~5 min/computation bootstrap; HAC negligible) |
| Series B full time | ~20 hours |
| **Total remaining computational cost** | **~38–40 hours** |
| Wall-clock if resumed serially (A then B) | ~2 more days |

Note: This matches the original ~40-hour estimate in the AC-11 preregistration / progress report. The runner does NOT implement automatic resume (see §10).

---

## 10. Resume Limitations (Documented)

- **The current runner does NOT implement automatic resume.** `run_ac11_confirmatory.py` always starts Series A from computation 1 and writes checkpoints only for crash recovery; it does not read an existing checkpoint to skip completed work.
- On future authorized resumption:
  1. Inspect existing checkpoints (`ci_coverage_confirmatory_confirm_a_checkpoint.json`).
  2. Reconcile completed computations against the checkpoint (26/304 done for Series A).
  3. Avoid accidental seed reuse (confirm_A=2026112703, confirm_B=2026112704 already assigned).
  4. Preserve the original preregistered methodology (v1.1.1-AC11, studentized bootstrap-t CI).
  5. Do NOT silently skip incomplete or failed computations.
  6. Any change to execution logic must be separately documented and audited.
- Series B must NOT be started until Series A is fully complete (preregistration §6 element 18).
- Both Series A and Series B must complete before AC-11 can be marked COMPLETED (preregistration §12 completion criterion).

---

## 11. Outstanding Scientific Limitations

- AC-11 is scientifically INCOMPLETE: neither Series A nor Series B has finished; no PASS/FAIL verdict can be declared.
- Early Series A results show several method×DGP combinations FAILING the MC CI coverage acceptance (e.g., AC-N4 wild-bootstrap and subsampling, AC-N3 DWB/block-wild/subsampling/hac_prewhiten). These are exploratory signals, not conclusions.
- The preregistration §12 element 5 anticipates: "If any required combination objectively cannot achieve coverage within MC CI of nominal, a precise blocker with evidence is documented instead." No such blocker has been established yet.
- AC-P9 is descriptive only (regime-switching); coverage acceptance is not gated on it.

---

## 12. Preserved Evidence (all present, nothing overwritten or deleted)

- `AC11_PREREGISTRATION_V1_1_1_AC11.md` — frozen preregistration v1.1.1-AC11 (SHA-256: 635182FC87CA4A3ED37D9CD2595945FBA0CAFBBCDB5E16F89247AEBC16896679)
- Original `AC_PREREGISTRATION_FINAL.md` v1.1.0-FIXED — unchanged, not replaced
- `AC11_DEV_CAL_SUMMARY.md` — development & calibration results (seed 2026112701/2026112702)
- Series A results: checkpoint + execution log (26/304 computations)
- All existing checkpoints in `code\results\`
- Confirmatory seed assignments (2026112701/02/03/04)
- `manifests\SHA256_MANIFEST.json` — SHA-256 manifest (status historically "CONFIRMATORY_VALIDATION_RUNNING"; this deferral record supersedes operationally)
- Execution logs (`confirmatory_run.log`, `.err`)
- Source code and runner versions (`run_ac11_confirmatory.py`, `stats_ac_ci.py`, `dgp_ac.py`, `run_main_wrapper.py`)
- SHA-256 of all source files recorded in `manifests\SHA256_MANIFEST.json`

---

## 13. Project Restrictions Verified Unchanged

| Restriction | Value | Verified |
|-------------|-------|----------|
| `user_data\autonomous_stop.txt` | STOP | ✅ |
| `user_data\data_acquisition_stop.txt` | STOP | ✅ |
| Research Status | PAUSED | ✅ |
| Production changes | NONE | ✅ |
| Market data acquisition | NONE | ✅ |
| Backtests | NONE | ✅ |
| Orders (real/demo/paper) | NONE | ✅ |
| Strategy implementation | NONE | ✅ |
| Protected Holdout access | NONE | ✅ |
| Phase G access | NONE | ✅ |
| Changes to statistical acceptance criteria | NONE | ✅ |

Deferring AC-11 does NOT authorize resuming research.

---

## 14. Resume Procedure (Future, Owner-Authorized Only)

1. Confirm owner authorization and `can_run_confirmatory` + critic signoff APPROVED (per preregistration §1 governing constraints).
2. Verify `autonomous_stop.txt` = STOP and `data_acquisition_stop.txt` = STOP remain (they block autonomous execution; owner must explicitly lift).
3. Verify Research Status = PAUSED.
4. Inspect existing checkpoints in `code\results\`; reconcile completed computations (Series A: 26/304).
5. Resume Series A from the checkpoint boundary (requires runner modification to support resume — document and audit any such change).
6. On Series A completion, run Series B (seed 2026112704).
7. Compare Series A vs B for consistency.
8. Complete final documents (method×DGP matrix, confirmatory results, self-audit, acceptance).
9. Compute SHA-256 of all result files; update manifest.
10. Only then consider AC-11 COMPLETED (preregistration §12) and set `READY_FOR_AF_OWNER_REVIEW`.

---

*End of deferral record. This is an append-only record — do not modify or delete.*
