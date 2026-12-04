# AC-11 Seed History — HYBRID 3.0 (Updated v1.4.0-AC11)

**Project:** HYBRID 3.0 — Phase AC-11 CI Confirmatory Validation  
**Package:** `D:\ft_userdata\research_staging\AC11_FINAL_EXECUTION_PACKAGE\`  
**Date:** 2026-11-29  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED; stop files = STOP  
**Status:** DOCUMENTATION ONLY — seeds allocated and documented; no confirmatory computation executed.  
**Normative basis:** Mission D6; preregistration v1.4.0-AC11 §11 seed policy. Supersedes the v1.4.0-DRAFT seed-history position ("no new seeds generated") per owner decision D6 (a new Series A seed is required).

---

## 0. Purpose

Complete, physically evidenced seed history for AC-11 confirmatory seeds, including the newly allocated Series A seed. Establishes provenance, selection algorithm, and timestamp for the new seed. All prior seeds preserved read-only; none overwritten or deleted.

---

## 1. Seed inventory (normative status)

| Seed | Declared purpose | Physical status | Normative status | Basis |
|------|------------------|-----------------|------------------|-------|
| 2026112501 | Original Validation A (dev) | COMPLETED (historical, 2026-11-25) | Consumed / historical | AC_PREREGISTRATION_FINAL.md v1.1.0-FIXED §2 element 9 |
| 2026112502 | Original Validation A (primary) | COMPLETED (historical, 2026-11-25) | Consumed / historical | AC_PREREGISTRATION_FINAL.md v1.1.0-FIXED §2 element 9 |
| 2026112503 | Original Validation B (confirmation) | COMPLETED (historical, 2026-11-25) | Consumed / historical | AC_PREREGISTRATION_FINAL.md v1.1.0-FIXED §2 element 9 |
| 2026112203 | AB/Phase base seed | Historical | Consumed / historical | HYBRID_PHASE_AB_STATISTICAL_VALIDATION_20261122 |
| 2026112301 | stats_ac.py default kv_seed; AB/Phase listing | Historical | Consumed / historical | stats_ac.py default parameter; AB/Phase listings |
| 2026112302 | AB/Phase base seed | Historical | Consumed / historical | HYBRID_PHASE_AB_STATISTICAL_VALIDATION_20261122 |
| 2026112701 | AC-11 Development (exploratory) | COMPLETED | Consumed / dev-cal, not confirmatory | v1.1.1-AC11 §6, v1.3.0-AC11 §6 |
| 2026112702 | AC-11 Calibration (parameters fixed) | COMPLETED | Consumed / dev-cal, not confirmatory | v1.1.1-AC11 §6, v1.3.0-AC11 §6 |
| **2026112703** | AC-11 Confirmatory Series A | **PHYSICALLY USED — 26/304 computations** | **CONSUMED; NOT fresh; re-use prohibited** | AC11_DEFERRAL_RECORD_20261127.md §5; checkpoint + log |
| **2026112704** | AC-11 Confirmatory Series B | **NOT STARTED (no checkpoint, no log)** | **RESERVED, UNUSED — for Series B** | AC11_DEFERRAL_RECORD_20261127.md §6 |
| **555774268** | **AC-11 Confirmatory Series A (NEW)** | **ALLOCATED, UNUSED** | **FRESH, INDEPENDENT — Series A** | Mission D6; `secrets` (OS crypto); verified collision-free |

**No integer collisions** detected among the base seeds. `555774268` is distinct from all prior base seeds.

---

## 2. New Series A seed — provenance and selection (mission D6)

### 2.1 Generation

| Field | Value |
|-------|-------|
| Selected seed | **555774268** |
| Algorithm | `secrets.randbelow(2^31 − 2) + 1` |
| Entropy source | OS cryptographic randomness (`os.urandom` via Python `secrets` module) |
| Modulus domain | [1, 2^31 − 2] (fits the comp_seed modulus 2^31 − 1) |
| Selection timestamp | 2026-11-29 (UTC) |
| Selection rule | Single candidate generated once; no multiple seeds generated or compared for result-shopping; candidate documented regardless of collision outcome |

### 2.2 What was NOT used (per D6)

- NOT date or current time.
- NOT Python built-in `hash()`.
- NOT an arbitrary constant.
- NOT a development/calibration seed (`2026112701` / `2026112702`).
- NOT the consumed confirmatory seed `2026112703`.

---

## 3. Series A (physically used seed 2026112703) — evidence preserved

Per `AC11_SEED_HISTORY.md` (v1.4.0-DRAFT, finalization package) and `AC11_DEFERRAL_EVIDENCE_20261127`:

- 26/304 computations executed under v1.1.1-AC11, block length b=7 (arithmetic error; canonical b=6), **no per-DGP×method `comp_seed()`** (all methods shared series seed — defect R-1).
- Checkpoint: `ci_coverage_confirmatory_confirm_a_checkpoint.json`, SHA-256 `0F4D5679E11C11D635D39EB12803A61E9BA29B5782C2DAEEBCA83748D146218E`.
- Execution log SHA-256 `214019E5597864A60BA34C70A3CC5244FA7E8E45C3C4115CA619A9D7A4F364CD`.
- Preregistration used: v1.1.1-AC11 (FROZEN, superseded).
- **Not reusable** as confirmatory under v1.4.0-AC11 (wrong block length, no comp_seed, superseded preregistration, seed consumed). Preserved as stale historical evidence only.

---

## 4. Series B (reserved seed 2026112704)

- Never used: no `ci_coverage_confirmatory_confirm_b_checkpoint.json`, no Series B execution log.
- Status: NOT STARTED (QUEUED). Reserved for Series B.
- Collision-free with all known base seeds.
- Not independently confirmatory-admissible as a standalone pair until paired with the fresh Series A seed `555774268` (two-series principle: Confirmatory A AND B with independent fresh seeds).

---

## 5. Seed derivation (canonical, v1.4.0-AC11 §2 elements 19–20)

- DGP seed: `derive_dgp_seed(base_seed, tag) = (base_seed × 1000003 + tag) mod (2^31 − 1)`; tags AC-N1→1 … AC-P10→22.
- Computation seed: `comp_seed(series_seed, dgp_id, method) = (series_seed × 1000003 + dtag × 1000 + mtag) mod (2^31 − 1)`; independent per (series, DGP, method); no seed reuse across cells.
- Separate RNG streams: data generation vs resampling; `_make_rng(seed)` requires a mandatory seed (no unseeded path).

---

## 6. Collision and independence verification (Series A 555774268 vs Series B 2026112704)

Compute cells verified: **153** (all size-valid method × DGP cells, Reading B; AC-N12/AC-P10/AC-P9 excluded).

| Check | Result |
|-------|--------|
| Integer uniqueness: 555774268 vs all 10 known base seeds | PASS (no collision) |
| derive_dgp_seed spaces disjoint A vs B (tags 1–22) | PASS |
| comp_seed within Series A: 153 values distinct | PASS |
| comp_seed within Series B: 153 values distinct | PASS |
| comp_seed cross-series, same cell: A ≠ B for all 153 cells | PASS |
| comp_seed cross-series value spaces: fully disjoint | PASS |

**Conclusion:** Series A (555774268) and Series B (2026112704) generate different, independent per-DGP×method RNG streams. No seed reuse; no collision.

---

## 7. Seed-collision rule (normative)

Any seed collision with existing seeds (`2026112501/02/03`, AB/Phase seeds, dev/cal/confirmatory seeds) halts execution. Re-using `2026112703` regenerates identical `comp_seed` values (seed-reuse, not collision) and is prohibited for confirmatory freshness.

---

## 8. Evidence preservation (nothing overwritten or deleted)

- Deferral record (append-only): `user_data\AC11_DEFERRAL_EVIDENCE_20261127\AC11_DEFERRAL_RECORD_20261127.md`
- Series A checkpoint JSON + evidence copy: SHA-256 `0F4D5679E11C11D635D39EB12803A61E9BA29B5782C2DAEEBCA83748D146218E`
- Series A execution log + evidence copy: SHA-256 `214019E5597864A60BA34C70A3CC5244FA7E8E45C3C4115CA619A9D7A4F364CD`
- Stale task manifest: `AC11_CI_COVERAGE_STAGING\SERIES_A_STALE_TASK_MANIFEST.md`
- All source files, manifests, and checkpoints preserved read-only.
- New Series A seed allocation recorded in `AC11_FINAL_SEED_ALLOCATION.md`.

*End of AC-11 Seed History (Updated v1.4.0-AC11). This document allocates/documents seeds only; it does not execute any confirmatory computation.*
