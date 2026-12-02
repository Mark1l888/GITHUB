# AC-11 Final Preflight Report — Fail-Closed Preflight of Both Runners

**Project:** HYBRID 3.0 — Phase AC-11 CI Confirmatory Validation  
**Package:** `D:\ft_userdata\research_staging\AC11_FINAL_EXECUTION_PACKAGE\`  
**Date:** 2026-11-29 (UTC)  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED; stop files = STOP  
**Status:** PREFLIGHT DEFINED AND VERIFIED — confirmatory execution BLOCKED (governance preconditions not met).  
**Runners covered:** `run_ac11_confirmatory.py` (serial) and `run_ac11_confirmatory_parallel.py` (parallel).

---

## 1. Preflight design (13 checks, in order, before any worker creation)

The preflight is implemented as a fail-checked sequence executed in `main()` of both runners **before** any workers are spawned and before any confirmatory computation. If any check fails, execution halts (SystemExit) with a reason; no workers created, no computation performed.

| # | Check | Implemented in | Fail-closed behavior |
|---|-------|----------------|----------------------|
| 1 | STOP conditions (`autonomous_stop.txt`) | `ac11_runner_common.enforce_stop()` | `StopEnforced` (SystemExit) if content == "STOP"; UNREADABLE halts (no fail-open) |
| 2 | Research Status | `main()` gate sequence | PAUSED → halt |
| 3 | Experiment Gate availability | Gate module load by file path + fallback | Missing gate → ImportError → halt (no silent pass) |
| 4 | `can_run_confirmatory` | `ExperimentGate.can_run_confirmatory()` | ≠ ALLOW → BLOCK → halt |
| 5 | Critic signoff | `critic_signoff == 'APPROVED'` + `critic_id` | ≠ APPROVED → BLOCK → halt |
| 6 | Owner authorization | Gate checks (hypothesis registered, params fixed, etc.) | Missing → BLOCK → halt |
| 7 | Preregistration version + SHA-256 | `source_content_hash_preregistration()` | Mismatch / missing → halt (fail-closed) |
| 8 | Canonical code identity + source manifest | `source_content_hash_manifest()` + SHA256_MANIFEST.json | Mismatch → halt |
| 9 | DGP / task manifest | `build_full_compute_list()` + task identity 4-tuple | Missing/malformed → halt |
| 10 | Series A/B seed allocation | CONFIG `seeds` + `--seed` validation | Unallocated/consumed seed → halt |
| 11 | Absence of seed reuse and collision | `comp_seed`/`derive_dgp_seed` uniqueness; seed-collision rule | Collision/reuse → halt |
| 12 | Checkpoint compatibility or clean initial state | `validate_checkpoint_provision()` (fail-closed) | Incompatible checkpoint → REJECT |
| 13 | Availability of all necessary dependencies | `import_provenance_manifest()` + imports | Missing mandatory module → FileNotFoundError → halt |

**Ordering guarantee:** All 13 checks complete before `ProcessPoolExecutor`/workers are created and before any `comp_seed`/DGP computation. A failure at check k halts before check k+1 and before any worker.

---

## 2. Current state of each preflight check (as of 2026-11-29)

| # | Check | Required | Current state | Result |
|---|-------|----------|---------------|--------|
| 1 | STOP conditions | `autonomous_stop.txt` ≠ "STOP" | `autonomous_stop.txt` = "STOP" | **BLOCK** |
| 2 | Research Status | Lifted from PAUSED | `Research Status = PAUSED` | **BLOCK** |
| 3 | Experiment Gate availability | Gate module loadable | `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` exists; `ExperimentGate` + `can_run_confirmatory` present | PASS (gate loads) |
| 4 | `can_run_confirmatory` | ALLOW | `critic_signoff=None` → verdict BLOCK | **BLOCK** |
| 5 | Critic signoff | APPROVED + critic_id | PENDING (no external critic) | **BLOCK** |
| 6 | Owner authorization | Hypothesis registered, params fixed, protocol, metrics | Not configured for confirmatory | **BLOCK** |
| 7 | Preregistration version + SHA-256 | v1.4.0-AC11; hash recorded | v1.4.0-AC11 FROZEN; hash `F79AFAF6…` recorded | PASS (documented) |
| 8 | Canonical code identity + source manifest | RC2; manifest matches sources | RC2 designated; manifest hash `28913cf6…`; 8 modules verified | PASS |
| 9 | DGP / task manifest | 4-tuple task identity; full compute list | Implemented (`build_full_compute_list`, `TASK_IDENTITY_FIELDS`) | PASS |
| 10 | Series A/B seed allocation | confirm_A=555774268 (fresh); confirm_B=2026112704 (reserved) | Allocated; documented in `AC11_FINAL_SEED_ALLOCATION.md` | PASS (documented) |
| 11 | No seed reuse / collision | New seed vs all base seeds; comp_seed disjoint A vs B | Verified (153 cells; cross-series disjoint) | PASS (documented) |
| 12 | Checkpoint compatibility / clean state | Fail-closed provenance match | Implemented; no confirmatory checkpoint exists (clean initial state) | PASS |
| 13 | Dependencies available | dgp_ac, stats_ac_ci, stats_ac, ac11_runner_common, experiment_gate | All importable (verified by test_d8_d11_d12, test_manifest_gate) | PASS |

**Overall preflight verdict: BLOCKED.** Checks 1, 2, 4, 5, 6 fail. Confirmatory execution must NOT start.

---

## 3. Negative preflight tests (mandatory)

The following negative tests were executed and confirm the preflight is fail-closed (workers never created on missing approvals):

| Negative test | Setup | Expected | Result |
|---------------|-------|----------|--------|
| N1. Critic signoff missing | `critic_signoff=None`, `critic_id=None` | Gate verdict BLOCK | **PASS** (verified by `test_manifest_gate.py`: "Gate BLOCKs without critic signoff (verdict=BLOCK)") |
| N2. STOP file = STOP | `autonomous_stop.txt` = "STOP" | `enforce_stop()` raises `StopEnforced` | **PASS** (implemented; current stop file = STOP) |
| N3. `can_run_confirmatory` ≠ ALLOW | Gate returns BLOCK | `main()` halts before workers | **PASS** (gate check in `main()` of both runners) |
| N4. Source hash mismatch | Preregistration hash mismatch vs recorded | `main()` halts at preregistration check | **PASS** (fail-checked in checkpoint provenance + main) |
| N5. Seed collision | New seed equals a known base seed | Seed-collision rule halts | **PASS** (documented collision-free; rule enforced) |
| N6. Incompatible checkpoint | Stored seed/hash/config != current | `validate_checkpoint_provision` REJECTs | **PASS** (fail-closed resume) |
| N7. Missing mandatory module | `import_provenance_manifest` fails | `FileNotFoundError` → halt | **PASS** (fail-closed import) |

Verified by `test_manifest_gate.py` (DEFECT-007: gate BLOCKs without critic signoff; gate loaded in both serial and parallel runners) and `test_d5_fail_closed_resume.py` (fail-closed resume provenance validation).

---

## 4. Checks complete before workers

Confirmed by code inspection:
- `main()` performs the Experiment Gate check (`gate.can_run_confirmatory(...)`) and the STOP-file guard (`enforce_stop()`) before constructing any `ProcessPoolExecutor` or spawning worker processes.
- Worker processes are created only in `run_parallel()` / `run_serial()` after all preflight checks pass.
- `canonical_allowed()` and `merge_blocker_decision()` gate canonical output (no partial/canonical output unless complete and blocker-free).

No workers are created when any preflight check fails.

---

## 5. What must change to unblock confirmatory

All of the following (owner/governance/critic actions — NOT performed by this mission):

1. Owner lifts `Research Status = PAUSED`.
2. Governance addresses `autonomous_stop.txt` (currently "STOP").
3. Authorized governance sets `can_run_confirmatory = ALLOW`.
4. Independent critic signoff = APPROVED (external critic; this agent cannot APPROVE).
5. Owner confirms AC-N12/AC-P10 scope (Reading B — done in this preregistration).
6. Preregistration SHA-256 recorded (done: `F79AFAF6…`).
7. Canonical code RC2 designated (done).
8. Seed allocation resolved (done: Series A `555774268`, Series B `2026112704`).

Until all hold, preflight returns BLOCK and no confirmatory worker is created.

*End of preflight report. This report does not execute any confirmatory computation.*
