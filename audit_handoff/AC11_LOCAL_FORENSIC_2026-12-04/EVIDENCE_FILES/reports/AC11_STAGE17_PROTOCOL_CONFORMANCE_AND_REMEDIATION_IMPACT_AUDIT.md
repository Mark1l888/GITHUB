# HYBRID 3.0 — STAGE 17: V1.4.0-AC11 CONFORMANCE AND REMEDIATION IMPACT AUDIT

**Project:** HYBRID 3.0 — Phase AC-11 CI Coverage Confirmatory Validation  
**Report (local):** `D:\ft_userdata\AC11_STAGE17_PROTOCOL_CONFORMANCE_AND_REMEDIATION_IMPACT_AUDIT.md`  
**Report (GitHub target):** `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_STAGE17_PROTOCOL_CONFORMANCE_AND_REMEDIATION_IMPACT_AUDIT.md`  
**Package under audit:** `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\`  
**Repository:** `Mark1l888/GITHUB` (audited local clone: `D:\ft_userdata\GITHUB_CLONE\`)  
**Designated RC2 source tree (T1):** `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\`  
**Frozen preregistration v1.4.0-AC11:** `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_PREREGISTRATION_V1_4_0_AC11.md`  
**Frozen preregistration SHA-256:** `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` (VERIFIED by primary recomputation)  
**Frozen RC2 manifest hash:** `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`  
**Date:** 2026-12-03  
**Mode:** STRICT READ-ONLY technical feasibility and impact audit.  
**Stage relationship:** Stage 16 resolved canonical code identity (D1 = T1). Stage 17 audits T1 against frozen v1.4.0-AC11. NO implementation, NO simulation, NO owner decisions, NO code changes.

---

## 1. Executive verdict

**Designated T1 does NOT implement frozen v1.4.0-AC11 today.** The designated RC2 code identity (T1, manifest `28913cf6…`) is built for and bound to superseded preregistration v1.3.0-AC11. The statistical method set, parameters, block lengths, CI construction, task inventory structure (278 tasks), and Reading B exclusions already match frozen v1.4.0-AC11 based on static source inspection. The discrepancies are concentrated in version/seed/protocol binding and Gate/Registry/runtime-provenance wiring — i.e. execution/governance plumbing plus one protocol-mandated seed correction.

**Protocol-preserving remediation is technically feasible (PARTIALLY established):** every change needed to bind T1 to frozen v1.4.0-AC11 either implements an already-frozen requirement (seed `555774268`, version `v1.4.0-AC11`, protocol filename `AC11_PREREGISTRATION_V1_4_0_AC11.md`) or corrects execution/governance plumbing (Gate/Registry wiring, preregistration-hash binding, runtime-dependency closure). None of the identified changes alters frozen statistical or experimental rules. Numerical equivalence cannot be confirmed in this stage because execution is prohibited; that confirmation is deferred to a later, authorized stage.

The remediation **necessarily creates a new code identity**: any byte modification to a manifest-listed executable file changes the eight-file manifest hash (`28913cf6…`) and therefore the designated RC2 identity under D1/D7. A new identity designation is an owner decision (OD-C), not something this audit decides.

**Original AC-11 PASS objective remains intact:** the evidence supports continuing toward genuine PASS under frozen v1.4.0-AC11 without changing frozen criteria, provided the owner completes the OD-A through OD-F decisions and the corrected dependency graph (Section 14) is followed.

---

## 2. Repository and source identity provenance

### 2.1 Git state (verified by primary `git` inspection)

| Item | Value |
|---|---|
| Repository (audited clone) | `D:\ft_userdata\GITHUB_CLONE\` |
| Remote `origin` | `https://github.com/Mark1l888/GITHUB.git` |
| `origin/main` (fetched) | `fa67063670075f2a9a8bfd6f078a821241599fe9` |
| Local `main` | `dda4b9f51c8bf5fa6554c46f00eeedc59a79906d` (Stage 13) |
| Local main vs origin/main | behind by 3 commits |
| Working tree | clean (no modifications) |
| Intervening commits (Stage 14→15→16) | `2d5c5b8` (Stage 14 report), `67c5d26` (Stage 15 report), `fa67063` (Stage 16 report) — **audit reports only** |
| Source/governance/preregistration changes since Stage 16 | **NONE** — origin/main IS the Stage 16 commit; no source, governance, or preregistration file changed since Stage 16 |
| Stage 16 present? | **YES** — commit `fa67063670075f2a9a8bfd6f078a821241599fe9`, message "Add AC11 Stage 16 Canonical RC2 Identity and Remediation Authority Audit report" |

### 2.2 Source trees and identity (from Stage 16 primary recomputation, corroborated)

| Tree | Path | Identity | Matches RC2 manifest `28913cf6…`? |
|---|---|---|---|
| **T1 — designated RC2** | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\` | RC2 (D1 designation) | **YES — all 8 files, raw LF bytes** |
| T2 — `rc2_canonical_code/` mirror | `D:\ft_userdata\GITHUB_CLONE\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\` | RC2 content mirror (CRLF checkout of T1) | YES — all 8 files, LF-normalized |
| T3 — `02_SOURCE_CODE/` (tracked, active on local main) | `D:\ft_userdata\GITHUB_CLONE\02_SOURCE_CODE\` | **DIFFERENT identity** | NO — 4 of 8 files diverge |

D1 (binding owner decision) designates **T1 only**. T3 is NOT part of RC2 and must not be substituted. T1 is external to the `GITHUB_CLONE` git repository and has no Git blob SHA; its identity is established solely by content hash = manifest digest.

### 2.3 The eight designated RC2 files (T1) — raw SHA-256 = manifest digest

| # | File | SHA-256 (T1 raw = manifest) | Manifest entry |
|---|---|---|---|
| 1 | `ac11_runner_common.py` | `df4ca44cd03b13cdf6060959b3f0616971725ba29fa855f1e1edbb9716197da2` | matches |
| 2 | `dev_tasks.py` | `0088ce796f4b4f25e054a6f2a92ee63cfa922b7aaa3405abde47ee3dd2e56a47` | matches |
| 3 | `dgp_ac.py` | `dd2aa58c279e5a5fb6c7f8c85f8513361a8f642c3d3b473340b47698d0644e82` | matches |
| 4 | `run_ac11_confirmatory.py` | `f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec` | matches |
| 5 | `run_ac11_confirmatory_parallel.py` | `88e1d4f4ccff43dcd8bf5732b523b4df7626a799f4ed2c22aad21df8760ee9f0` | matches |
| 6 | `run_main_wrapper.py` | `52d234be034c2b639c5cdf941f3e6058b0a6c2c5dc17aeb04e6b8d22872c8345` | matches |
| 7 | `stats_ac.py` | `f04913420cf597217c52a53ecab2780c296d9304d3e9cdd827a0fcfb1ec1dace` | matches |
| 8 | `stats_ac_ci.py` | `c2840c370518109c43d58e69a2ac214d32c8469e58c9dbd9ae82c8c0e6c2436e` | matches |
| | Aggregate `_manifest_hash` | `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` | matches |

`make_manifest.py` is present in T1/T2 but correctly excluded from the 8-file manifest (legacy helper, D1/D7).

### 2.4 Immutable governance restrictions (confirmed unchanged)

| Restriction | Current state |
|---|---|
| Research Status | PAUSED |
| `autonomous_stop.txt` | `STOP` (6 bytes), unmodified |
| `can_run_confirmatory` | NOT ALLOW |
| Independent critic signoff | PENDING |
| §16 #6 self-audit | NOT SATISFIED |
| §16 #7 | SCIENTIFICALLY UNCERTAIN |
| §16 #9 | SATISFIED, subject to prior normative reconciliation |
| Confirmatory A seed `555774268` | reserved and unused |
| Confirmatory B seed `2026112704` | reserved and unused |
| Historical seed `2026112703` | consumed and prohibited |

---

## 3. Frozen v1.4.0 versus designated T1 discrepancy inventory (Audit A)

The table below lists every technical discrepancy found between T1 and frozen v1.4.0-AC11, with exact source locations. Semantic-impact classes: 1 = No discrepancy, 2 = Structural/naming-only, 3 = Execution plumbing, 4 = Numerical implementation discrepancy, 5 = Statistical-method discrepancy, 6 = Frozen protocol discrepancy, 7 = Unknown. Identity impact: whether the change alters the eight-file RC2 manifest identity.

| ID | Frozen v1.4.0 requirement | Current T1 implementation | Exact source location | Required correction | Semantic impact | Identity impact |
|---|---|---|---|---|---|---|
| A1-1 | Active preregistration = v1.4.0-AC11; SHA `F79AFAF6…` | `data_version="v1.3.0-AC11"` passed to Gate | `run_ac11_confirmatory.py:1148` (serial); `run_ac11_confirmatory_parallel.py:1896` (parallel) | Bind to `v1.4.0-AC11` | 3 — execution plumbing | YES (manifest-listed file) |
| A1-2 | Protocol filename = `AC11_PREREGISTRATION_V1_4_0_AC11.md` | `protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md"` | `run_ac11_confirmatory.py:1154`; `run_ac11_confirmatory_parallel.py:1902` | Use v1.4.0 filename | 3 — execution plumbing | YES |
| A1-3 | `code_version`/`schema_version` reflect v1.4.0-AC11 | `code_version="v1.3.0-AC11-rc1"`, `schema_version="v1.3.0-AC11-rc2"` | `run_ac11_confirmatory.py:145-146`; `run_ac11_confirmatory_parallel.py:149-150` | Re-pin to v1.4.0-AC11 | 3 — execution plumbing | YES |
| A1-4 | Docstring identifies v1.4.0-AC11 | Serial runner docstring: "v1.1.1-AC11" | `run_ac11_confirmatory.py:2` | Update docstring | 2 — naming-only | YES |
| A1-5 | Preregistration SHA-256 `F79AFAF6…` bound and checked at launch/resume | `source_content_hash_preregistration()` hashes `AC11_PREREGISTRATION_V1_3_0_AC11.md` (the WRONG, superseded document); no comparison to `F79AFAF6…`; no `preregistration_sha256` field in CONFIG | `run_ac11_confirmatory_parallel.py:318-331` (line 326 path); `run_ac11_confirmatory.py:903-904` (calls both hash functions) | Point hash function at v1.4.0-AC11; add `preregistration_sha256 = "F79AFAF6…"` to CONFIG; compare at launch/resume | 6 — frozen protocol discrepancy (wrong document hashed) | YES |
| A1-6 | Release Lock / manifest reference v1.4.0-AC11 + RC2 | Release Lock binds to `v1.4.1-rc3`, `v1.4.1-RC3-DRAFT`, top-level manifest `e86c052e…` (not RC2 `28913cf6…`) | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\release_lock_seed_provenance\AC11_RELEASE_LOCK.json` (Stage 16 E6) | Regenerate after remediation (owner decision) | 3 — execution plumbing | N/A (metadata, not executable) |
| A2-1 | `confirm_A = 555774268` (fresh, unused) | `confirm_A = 2026112703` (CONSUMED — 26/304 Series A under v1.1.1-AC11, b=7, no comp_seed; re-use prohibited) | `run_ac11_confirmatory.py:126`; `run_ac11_confirmatory_parallel.py:153`; docstring `run_ac11_confirmatory_parallel.py:1812` | Replace with `555774268` | 6 — frozen protocol discrepancy (consumed seed embedded) | YES |
| A2-2 | `confirm_B = 2026112704` (reserved, unused) | `confirm_B = 2026112704` (correct, reserved) | `run_ac11_confirmatory.py:127`; `run_ac11_confirmatory_parallel.py:154` | No change needed | 1 — no discrepancy | NO |
| A2-3 | Seed-collision rule halts on collision with `2026112703` | `resolve_confirmatory_base_seed()` enforces match to CONFIG["seeds"][series] but CONFIG still holds `2026112703` for confirm_A; no explicit collision list including `2026112703` | `run_ac11_confirmatory_parallel.py:1806-1843` | After seed replacement, ensure `2026112703` remains prohibited (collision list) | 6 — frozen protocol discrepancy | YES |
| A2-4 | `dev_seed=2026112701` (dev/cal only, never confirmatory) | `dev_seed=2026112701` present; used only in dev mode (correct) | `run_ac11_confirmatory_parallel.py:134` | No change needed | 1 — no discrepancy | NO |
| A3-1 | Task inventory = 278 per series (35 DGP×effect keys × methods; 83 negative-control + 195 positive-control; AC-N12/AC-P10 excluded per Reading B; AC-P9 descriptive only) | `DGP_SIZE_VALID_CI` identical in serial and parallel runners; counted statically: negative 83 + positive 195 = **278**; AC-N12 and AC-P10 omitted; AC-P9 not in coverage map | `run_ac11_confirmatory.py:237-550`; `run_ac11_confirmatory_parallel.py:421-731` | No change needed (inventory already matches v1.4.0) | 1 — no discrepancy | NO |
| A3-2 | Serial and parallel task builders produce same ordered 4-tuple list | `build_full_compute_list()` (common) / `build_compute_list()` (parallel) both iterate `DGP_SIZE_VALID_CI`, skip AC-P9, filter to ci_methods + hac_methods, emit `(dgp_id, kind, beta1_true, method_name)` | `ac11_runner_common.py:118-132`; `run_ac11_confirmatory_parallel.py:1207-1228`; serial `run_confirmation():892-898` | No change needed | 1 — no discrepancy | NO |
| A4-1 | 12 CI methods: HAC (hac_fixed_lag, hac_andrews, hac_prewhiten) + 9 bootstrap/wild/subsampling studentized | `ci_methods` (9) + `hac_methods` (3) exactly match prereg §6 | `run_ac11_confirmatory.py:130-142`; `run_ac11_confirmatory_parallel.py:135-146` | No change needed | 1 — no discrepancy | NO |
| A4-2 | `block_len = 11` (block/bootstrap/block-wild/stationary); `subsample_b = 6 = floor(300^(1/3))`; `p = 1/11` | `block_len=11`, `subsample_b=6`; stationary `p = 1.0/block_len = 1/11`; subsampling `block_len` default `floor(n^(1/3)) = 6` | `run_ac11_confirmatory.py:121-122`; `run_ac11_confirmatory_parallel.py:129-130`; `stats_ac_ci.py:256,317,560,791,1126,1216` | No change needed | 1 — no discrepancy | NO |
| A4-3 | `n_rep = 10,000`; `n_bootstrap = 2,000`; `alpha = 0.05`; `n = 300`; CI levels 90/95/99 | `n_rep=10000`, `n_bootstrap=2000`, `alpha=0.05`, `n=300`, `ci_levels=[0.90,0.95,0.99]` | `run_ac11_confirmatory.py:117-123`; `run_ac11_confirmatory_parallel.py:125-131` | No change needed | 1 — no discrepancy | NO |
| A4-4 | CI construction = studentized bootstrap-t per §3.1: `[β̂ − q_{1−α/2}(t*)·se, β̂ − q_{α/2}(t*)·se]`, `t* = (β̂_b − β̂_obs)/se_b` | `bootstrap_t_ci_from_t_samples()` computes exactly this; runners call studentized variants (`block_bootstrap_studentized_ci_samples`, `stationary_bootstrap_studentized_ci_samples`, `wild_bootstrap_studentized_ci_samples`, `dependent_wild_bootstrap_studentized_ci_samples_v2`, `block_wild_bootstrap_studentized_ci_samples`, `subsampling_studentized_ci_samples`) | `stats_ac_ci.py:707-737` (CI from t samples); `stats_ac_ci.py:770, 847, 921, 993, 1107, 1194` (studentized sample generators); runner calls `run_ac11_confirmatory.py:700-801` | No change needed | 1 — no discrepancy | NO |
| A4-5 | HAC analytical CI: `β̂ ± crit·se_HAC`, crit = t-dist df=n−k | `newey_west_regression`, `newey_west_regression_andrews`, `hac_prewhiten_regression` with `use_t=True`, `finite_sample_correction=True`, `df=n-k`; `hac_ci_from_stats()` uses `t.ppf` | `stats_ac.py:123-199, 222-243, 1269+`; `stats_ac_ci.py:638-656` | No change needed | 1 — no discrepancy | NO |
| A4-6 | Coverage = covered/total; invalid (NaN/Inf, lo>hi) counted as non-covered (DEFECT-006); MC CI at fixed n_rep (DEFECT-005) | `_coverage_from_ci()` counts invalid as non-covered, denominator = total; `_mc_ci_coverage()` uses fixed n_rep=10,000, z=1.96 | `stats_ac_ci.py:130-174, 177-189` | No change needed | 1 — no discrepancy | NO |
| A4-7 | Per-computation RNG `comp_seed = (series_seed×1000003 + dgp_tag×1000 + method_tag) mod (2³¹−1)`; no unseeded RNG | `comp_seed()` identical formula; `_make_rng(seed)` mandatory seed; `_ar1_vectorized` unseeded RNG removed | `run_ac11_confirmatory.py:223-231`; `run_ac11_confirmatory_parallel.py:408-412`; `dgp_ac.py:38-59` | No change needed | 1 — no discrepancy | NO |
| A4-8 | NaN handling; method-specific convergence; failure handling | `_safe_se_from_var()`; NaN t → p NaN; invalid replications non-covered; method returns NaN >50% → stop | `stats_ac.py:78-107, 110-116`; `stats_ac_ci.py:42-65`; prereg §8 | No change needed | 1 — no discrepancy | NO |
| A5-1 | Serial/parallel: same task inventory, parameters, seeds, DGP construction, method dispatch, result schema, CI coverage, checkpoint/resume, stopping, aggregation, output ordering, reproducibility | Serial `run_confirmation()` and parallel `worker_process()`/`merge_results()` use identical `compute_ci_coverage_for_dgp_method`, `comp_seed`, `DGP_SIZE_VALID_CI`, `DGP_TAGS`, `METHOD_TAGS`, 4-tuple identity, `quality_validate_results`, `canonical_allowed`, `merge_blocker_decision`; benchmark equivalence rtol=1e-12, atol=1e-15 (matches prereg §15) | `run_ac11_confirmatory.py:614-806, 863-1121`; `run_ac11_confirmatory_parallel.py:793-987, 1037-1201, 1242-1533, 2093-2140` | No change needed | 1 — no discrepancy (plumbing differs: worker/merge vs direct loop) | NO |

**Discrepancy summary:** The only genuine discrepancies are A1-1 through A1-6 (version/protocol/prereghash binding), A2-1/A2-3 (consumed seed embedded), and A1-5/A1-6 (preregistration hash wrong + Release Lock stale). All statistical methods, parameters, task inventory, CI construction, and serial/parallel logic match frozen v1.4.0-AC11 based on static inspection (impact class 1). No statistical-method discrepancy (class 5) was found.

---

## 4. Preregistration / version / seed audit (A1, A2)

### 4.1 Every version/prereghash occurrence in T1

| Location | File:line | Value | Frozen v1.4.0 requirement | Discrepancy? |
|---|---|---|---|---|
| `CONFIG["code_version"]` | `run_ac11_confirmatory.py:145` | `"v1.3.0-AC11-rc1"` | v1.4.0-AC11 | YES (A1-3) |
| `CONFIG["schema_version"]` | `run_ac11_confirmatory.py:146` | `"v1.3.0-AC11-rc2"` | v1.4.0-AC11 | YES (A1-3) |
| `CONFIG["code_version"]` | `run_ac11_confirmatory_parallel.py:149` | `"v1.3.0-AC11-parallel-rc1"` | v1.4.0-AC11 | YES (A1-3) |
| `CONFIG["schema_version"]` | `run_ac11_confirmatory_parallel.py:150` | `"v1.3.0-AC11-parallel-rc2"` | v1.4.0-AC11 | YES (A1-3) |
| Docstring (serial) | `run_ac11_confirmatory.py:2` | "v1.1.1-AC11" | v1.4.0-AC11 | YES (A1-4, naming) |
| Docstring (parallel) | `run_ac11_confirmatory_parallel.py:1` | "v1.3.0-AC11-parallel-r1" | v1.4.0-AC11 | YES (A1-4, naming) |
| `data_version` (Gate call) | `run_ac11_confirmatory.py:1148`; parallel:1896 | `"v1.3.0-AC11"` | `"v1.4.0-AC11"` | YES (A1-1) |
| `protocol` (Gate call) | `run_ac11_confirmatory.py:1154`; parallel:1902 | `"AC11_PREREGISTRATION_V1_3_0_AC11.md"` | `"AC11_PREREGISTRATION_V1_4_0_AC11.md"` | YES (A1-2) |
| Prereghash file path | `run_ac11_confirmatory_parallel.py:326` | `AC11_PREREGISTRATION_V1_3_0_AC11.md` | `AC11_PREREGISTRATION_V1_4_0_AC11.md` | YES (A1-5) |
| `confirm_A` seed | `run_ac11_confirmatory.py:126`; parallel:153 | `2026112703` (CONSUMED) | `555774268` | YES (A2-1) |
| `confirm_B` seed | `run_ac11_confirmatory.py:127`; parallel:154 | `2026112704` (reserved) | `2026112704` | NO (correct) |
| Seed docstring | `run_ac11_confirmatory_parallel.py:1812` | `confirm_A = 2026112703` | `555774268` | YES (A2-3) |
| `preregistration_sha256` in CONFIG | both runners | **ABSENT** | `"F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E"` | YES (A1-5) |
| Prereghash identity check | both runners | **NONE** — hash computed but never compared to frozen value | Compare at launch + resume | YES (A1-5) |
| `run_main_wrapper.py` paths | `run_main_wrapper.py:3-4` | Hardcodes `AC11_CI_COVERAGE_STAGING\code` and `HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code` (external dirs, not T1) | Should reference T1 / controlled tree | YES (execution plumbing, C-category) |

**Determination:** T1 hashes the old v1.3.0 preregistration (`source_content_hash_preregistration()` line 326), reads the wrong preregistration filename in the Gate call, uses stale protocol string `v1.3.0-AC11`, binds the runner to the wrong version (`code_version`/`schema_version`), and omits the required preregistration identity check against `F79AFAF6…`. No value was edited.

### 4.2 Seed allocation (A2)

- **Serial runner:** `confirm_A = 2026112703` (line 126), `confirm_B = 2026112704` (line 127). `2026112703` is the **historical consumed seed**, physically used (26/304 Series A computations under v1.1.1-AC11, b=7, no comp_seed). Re-use prohibited by frozen §11/§12.
- **Parallel runner:** `confirm_A = 2026112703` (line 153), `confirm_B = 2026112704` (line 154); docstring at line 1812 explicitly documents `confirm_A = 2026112703`.
- **comp_seed derivation:** `(series_seed × 1000003 + dgp_tag × 1000 + method_tag) mod (2³¹ − 1)` — matches frozen §2 element 20 exactly. No discrepancy in derivation.
- **dev_seed:** `2026112701` (parallel line 134), dev/cal only, never confirmatory (correct).
- **Seed collision protection:** `resolve_confirmatory_base_seed()` (parallel lines 1806-1843) enforces `--seed` must match `CONFIG["seeds"][series]`; no explicit collision list referencing `2026112703`. After replacing `confirm_A` with `555774268`, the consumed seed `2026112703` must remain prohibited (it would no longer be in CONFIG, so cannot be selected as a series seed; explicit collision list is optional trust hardening).
- **Checkpoint/resume:** `validate_checkpoint_provenance()` (common lines 180-261) validates `base_seed`, `series_seed`, `task_manifest_hash`, `source_content_hash`, `prereg_hash`, and config params (`n_rep`, `n`, `n_bootstrap`, `block_len`, `subsample_b`, `alpha`, `ci_levels`, `batch_size`). Replacing the seed changes `configuration_hash` and `base_seed`, so old checkpoints are correctly REJECTED (fail-closed). This is correct behavior — no additional change required beyond the seed value itself.
- **Determination:** Replacing `2026112703` → `555774268` is a **configuration correction** (Category 2 — correcting a deviation from frozen v1.4.0, which mandates `555774268`). Checkpoint/resume and seed provenance require no structural changes beyond the value substitution; fail-closed resume correctly rejects stale checkpoints. No seed is generated, consumed, or tested in this stage.

---

## 5. Task inventory and Reading B audit (A3)

### 5.1 Static task count (verified from source bytes, no execution)

`DGP_SIZE_VALID_CI` is **identical** in `run_ac11_confirmatory.py` (lines 237-550) and `run_ac11_confirmatory_parallel.py` (lines 421-731).

**Negative controls (β₁ = 0, kind="negative"):** AC-N12 omitted (Reading B).
| DGP | Methods | Count |
|---|---|---|
| AC-N1 | 11 (block, stationary, wild-rad, wild-mam, dep-wild-rad, dep-wild-mam, block-wild-rad, block-wild-mam, subsampling, hac_fixed_lag, hac_andrews) | 11 |
| AC-N2 | 6 (dep-wild-rad, dep-wild-mam, block-wild-rad, block-wild-mam, subsampling, hac_prewhiten) | 6 |
| AC-N3 | 6 | 6 |
| AC-N4 | 9 | 9 |
| AC-N5 | 9 | 9 |
| AC-N6 | 5 | 5 |
| AC-N7 | 6 | 6 |
| AC-N8 | 8 | 8 |
| AC-N9 | 9 | 9 |
| AC-N10 | 6 | 6 |
| AC-N11 | 8 | 8 |
| AC-N12 | 0 (omitted) | 0 |
| **Negative subtotal** | | **83** |

**Positive controls (β₁ ∈ {0.10, 0.20, 0.40}, kind="positive"):** AC-P9 descriptive only (0 coverage tasks); AC-P10 omitted (Reading B).
| DGP | Methods per effect | ×3 effects | Count |
|---|---|---|---|
| AC-P1 | 11 | 3 | 33 |
| AC-P2 | 6 | 3 | 18 |
| AC-P3 | 6 | 3 | 18 |
| AC-P4 | 9 | 3 | 27 |
| AC-P5 | 9 | 3 | 27 |
| AC-P6 | 9 | 3 | 27 |
| AC-P7 | 9 | 3 | 27 |
| AC-P8 | 6 | 3 | 18 |
| AC-P9 | 0 (descriptive) | — | 0 |
| AC-P10 | 0 (omitted) | — | 0 |
| **Positive subtotal** | | | **195** |

**Grand total: 83 + 195 = 278 tasks per series.** This exactly equals the frozen v1.4.0-AC11 required inventory.

### 5.2 Reading B exclusions

- AC-N12 and AC-P10: ALL METHODS SIZE_INVALID per prereg §5.3; entries intentionally omitted from `DGP_SIZE_VALID_CI` (lines 332-335 serial, 514-517 parallel). No CI coverage computed. **Reading B adopted** (matches frozen §4, D3).
- AC-P9: regime-switching, descriptive only; `generate_confirmatory_data()` returns `None` and task is skipped (serial line 849-852, parallel line 1025-1026). Not in coverage acceptance. **Matches frozen §18 element 17.**
- DGP_SIZE_VALID_CI maps `(dgp_id, kind, beta1_true)` → method list; positive controls inherit size-validity from corresponding null DGP. **Matches frozen §6.**

### 5.3 Serial vs parallel task builders

- `build_full_compute_list(DGP_SIZE_VALID_CI, ci_methods, hac_methods)` in `ac11_runner_common.py:118-132` — independent of `dev_tasks.DEV_TASKS` (D-7).
- `build_compute_list(size_valid_map, base_seed, dev_mode)` in `run_ac11_confirmatory_parallel.py:1207-1228` — same logic; `dev_mode` returns the 18-task `DEV_TASKS` subset (development only, never confirmatory).
- Serial `run_confirmation()` builds compute list inline (lines 892-898) with identical filtering.
- Both emit the canonical 4-tuple `(dgp_id, kind, beta1_true, method_name)`. **No discrepancy.**

### 5.4 dev_tasks.py (development subset, NOT confirmatory)

`DEV_TASKS` = 18 entries, `DEV_SEED = 2026112701`, `DEV_EXPECTED_MANIFEST` declared independently (18 entries). Used only for development benchmark (seed 2026112701). **Not part of confirmatory inventory; no discrepancy.**

**Determination (A3):** T1 constructs the exact frozen v1.4.0 task inventory (278 tasks: 83 negative-control + 195 positive-control), Reading B exclusions (AC-N12/AC-P10 omitted, AC-P9 descriptive), 35 DGP×effect keys, and identical serial/parallel builders. The inventory matches v1.4.0. Exact count 278 is **VERIFIED statically** (not by execution).

---

## 6. Statistical method and parameter parity (A4)

### 6.1 Method identifiers (exact match to frozen §6)

| Family | Frozen methods | T1 `ci_methods` / `hac_methods` | Match? |
|---|---|---|---|
| HAC (3) | hac_fixed_lag, hac_andrews, hac_prewhiten | `hac_methods` = [hac_fixed_lag, hac_andrews, hac_prewhiten] | YES |
| Bootstrap/wild/subsampling (9) | block_bootstrap_studentized, stationary_bootstrap_studentized, wild_bootstrap_studentized_rademacher, wild_bootstrap_studentized_mammen, dependent_wild_bootstrap_studentized_rademacher, dependent_wild_bootstrap_studentized_mammen, block_wild_bootstrap_studentized_rademacher, block_wild_bootstrap_studentized_mammen, subsampling_studentized | `ci_methods` = all 9, in same order | YES |

### 6.2 Parameter values (exact match to frozen §2)

| Parameter | Frozen v1.4.0-AC11 | T1 | Match? |
|---|---|---|---|
| n_rep | 10,000 | 10000 (both runners) | YES |
| alpha | 0.05 two-sided | 0.05 | YES |
| n | 300 | 300 | YES |
| n_bootstrap | 2,000 | 2000 | YES |
| block_len | 11 | 11 | YES |
| subsample_b | 6 = floor(300^(1/3)) | 6 | YES |
| stationary p | 1/11 | `1.0 / block_len` | YES |
| CI levels | 90/95/99% | [0.90, 0.95, 0.99] | YES |
| comp_seed formula | `(seed×1000003 + dgp_tag×1000 + method_tag) mod (2³¹−1)` | identical | YES |
| MC CI bands (n_rep=10,000) | 90%=[0.8941,0.9059]; 95%=[0.9457,0.9543]; 99%=[0.9880,0.9920] | `_mc_ci_coverage` z=1.96, fixed n_rep | YES |
| Type I error gate | [0.0457, 0.0543] | `_coverage_pass` MC CI at n_rep=10,000 | YES |

### 6.3 CI construction (frozen §3.1 studentized bootstrap-t)

- `bootstrap_t_ci_from_t_samples(t_boot, beta_obs, se_obs, conf_levels)` computes `[β̂ − t_hi·se, β̂ − t_lo·se]` where `t* = (β̂_b − β̂_obs)/se_b` — **exact match to §3.1** (`stats_ac_ci.py:707-737`).
- All six studentized CI sample generators feed `bootstrap_t_ci_from_t_samples`. HAC uses analytical `hac_ci_from_stats()` (t-dist crit, df=n−k) — match to §3.5.
- Invalid replications (NaN/Inf t-stat) → CI bounds NaN → counted non-covered (`_coverage_from_ci`, denominator = total). Match to §8 (DEFECT-006).
- `_coverage_pass` uses fixed n_rep=10,000 (not n_valid). Match to §9 (DEFECT-005).

### 6.4 RNG and studentization

- `_make_rng(seed)` mandatory (no unseeded RNG); `_ar1_vectorized` unseeded call removed (DEFECT-009/010). Match to §3.6.
- Per-replication AR(1) rho estimation in dependent wild bootstrap v2 (H-03 fix) — per-replication, no cross-replication mixing. Match to §2/§3 intent.
- `_compute_studentized_t_stats()` computes `s2_b` without materializing full (B,R,n) array; `t_boot = (β̂_b − β̂_obs)/se_b`. Match to §3.1.

### 6.5 Classification of discrepancies (A4)

All method/parameter comparisons = **Class 1 (No discrepancy)** based on static source inspection. The statistical methods and parameters in T1 already match frozen v1.4.0-AC11. **Numerical equivalence cannot be confirmed in this stage** (execution prohibited); that remains NOT ESTABLISHED until an authorized non-confirmatory regression run. No statistical-method discrepancy (class 5) or numerical implementation discrepancy (class 4) was identified from source.

### 6.6 Minimum evidence required to confirm numerical equivalence

A later authorized stage must:
1. Run the dev benchmark (seed 2026112701, 18 tasks) serially and in parallel; verify exact float match rtol=1e-12, atol=1e-15 (already coded in parallel benchmark mode, lines 2093-2140).
2. Confirm MC CI bands and coverage Pass/Fail logic against frozen §9/§13 tables.
3. Verify `comp_seed` produces the intended per-(series,DGP,method) seeds.

These are **non-confirmatory, exploratory-only** and permitted after remediation; not executed here.

---

## 7. Serial/parallel equivalence (A5)

### 7.1 Equivalence determination: VERIFIED (statistical logic), with plumbing differences

| Aspect | Serial (`run_ac11_confirmatory.py`) | Parallel (`run_ac11_confirmatory_parallel.py`) | Equivalent? |
|---|---|---|---|
| Task inventory | `run_confirmation()` builds from `DGP_SIZE_VALID_CI` | `build_compute_list()` + `distribute_tasks()` round-robin | YES (same 4-tuple list) |
| Parameter values | `CONFIG` (n_rep=10000, block_len=11, subsample_b=6, n_bootstrap=2000, ci_levels) | Same `CONFIG` | YES |
| Seeds | `CONFIG["seeds"][series]` | `resolve_confirmatory_base_seed()` → same | YES |
| DGP construction | `generate_confirmatory_data()` (identical) | `generate_confirmatory_data()` (identical, duplicated) | YES |
| Method dispatch | `compute_ci_coverage_for_dgp_method()` (identical) | `compute_ci_coverage_for_dgp_method()` (identical, duplicated) | YES |
| Result schema | `{dgp_id: {kind, methods: {method::beta1=X: {90%/95%/99%: {...}}}}}` | Same (merge_results) | YES |
| CI coverage calc | `stats_ac_ci._coverage_pass` (via own `coverage_pass`/`mc_ci_coverage`, identical logic) | `stats_ac_ci._coverage_pass` / `_mc_ci_coverage` | YES (identical logic) |
| Checkpoint/resume | Provenance envelope per series; `validate_checkpoint_provenance()` | Worker files + `merge_results()` + `validate_resume_compatibility()` | YES (same fail-closed checks) |
| Stopping conditions | `canonical_allowed()` + `merge_blocker_decision()` | `merge_blocker_decision()` + worker exit codes | YES |
| Exception handling | Failed task recorded, loop continues | Failed task recorded, loop continues | YES |
| Aggregation | Direct accumulation | `merge_results()` deterministic merge | YES |
| Output ordering | Deterministic list order | Round-robin distribution, deterministic merge | YES |
| Reproducibility | comp_seed deterministic | comp_seed deterministic; benchmark equivalence rtol=1e-12, atol=1e-15 | YES |

### 7.2 Differences that are execution plumbing (NOT statistical)

- Serial runner runs both Series A and B in `main()`; parallel runner runs one series selected by `--series`.
- Parallel has `worker_process`, `distribute_tasks`, `merge_results`, multiprocessing; serial has direct loop + `run_serial` baseline.
- Serial runner defines its own `mc_ci_coverage`/`coverage_pass` (lines 165-184); parallel calls `stats_ac_ci._mc_ci_coverage`/`_coverage_pass` (lines 818, 997) — **logic identical**.
- Parallel `main()` prints `source_hash()[:16]` (deprecated path-dependent hash, line 1989) — diagnostic only, not used for decisions.

### 7.3 Determination

No difference could cause different statistical outputs. Serial and parallel are **equivalent** (Class 1) for the confirmatory compute path. The equivalence check (rtol=1e-12, atol=1e-15) matches prereg §15. **Not executed in this stage** (execution prohibited).

---

## 8. Gate and Registry remediation scope (Audit B)

### 8.1 B1 — Gate

T1 points to the **external Gate**:
- Path: `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py`
- Resolves via `_GATE_MODULE_PATH` = `os.path.abspath(join(__file__, "..","..","..", "research_platform", "experiment_engine", "experiment_gate.py"))` → `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` (**exists**)
- SHA-256: `4126F6A68C89DAEFEA8BE8C5A107A4DA351CAB80098FCD64F7A3DE4C72F739CD`
- Version-controlled? **NO** — outside any git repository.
- In any approved manifest? **NO** — not in the 8-file RC2 manifest, not in the top-level `e86c052e…` manifest.
- Binds to v1.4.0? **NO** — no version binding.
- Binds to designated code identity? **NO** — no code/manifest hash binding.
- Validates critic review correctly? Gate logic is sound (check 3 requires `critic_signoff=="APPROVED"` + `critic_id` matching an APPROVED review), **but** T1 calls `gate = ExperimentGate()` with **no registry**, so `self.registry = None`.

**Why `gate = ExperimentGate()` provides no registry:** `ExperimentGate.__init__(registry=None, ...)` defaults `registry` to `None` (Gate lines 558-566). T1's serial `main()` (line 1145) and parallel `main()` (line 1893) instantiate `ExperimentGate()` with zero arguments. Consequently `self.registry is None`, so Gate check 1 (`hypothesis_registered`) returns `(False, "no registry configured")` (Gate lines 632-633) → the verdict is BLOCK regardless of any other argument.

**Trace of Gate arguments and checks (T1 serial `main()`, lines 1145-1164):**
`gate.can_run_confirmatory(hypothesis_id="AC-11-CI-COVERAGE", data_version="v1.3.0-AC11", params={...}, data_source="synthetic", protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md", metrics={"primary_metric":"ci_coverage"}, critic_signoff=None, critic_id=None, n_eff=10000.0, mde=0.10, expected_power=0.80, hypothesis_family_id="AC-11-CI-FAMILY", multiplicity_method="holm", family_size_m=len(ci_methods)+len(hac_methods))`

| Gate check | T1 outcome | Reason |
|---|---|---|
| 1. hypothesis_registered | **FAIL** | `self.registry = None` → "no registry configured" |
| 2. status_permits_confirmatory | FAIL | no hypothesis |
| 3. critic_signoff_approved | FAIL | `critic_signoff=None`, `critic_id=None`, no reviews |
| 4. data_version_fixed_and_matched | FAIL | no hypothesis (also data_version="v1.3.0-AC11" wrong) |
| 5. params_fixed_and_matched | FAIL | no hypothesis |
| 6. metrics_defined | PASS | `primary_metric="ci_coverage"` |
| 7. protocol_approved | PASS (weak) | `protocol.strip() != ""` only — does NOT validate version |
| 8. data_source_permitted_not_holdout | depends | `permitted_data_sources` empty → `data_source="synthetic"` not in set → FAIL unless sources added |
| 9-14. Phase A | PASS (advisory) | all provided and valid |

**Result:** Gate always BLOCKs under current T1 wiring. Distinct failure causes: (a) missing Registry argument, (b) missing hypothesis (`AC-11-CI-COVERAGE` not registered), (c) missing critic review/signoff, (d) wrong preregistration version (`v1.3.0-AC11`), (e) wrong protocol filename, (f) unversioned external dependency. No Gate call is made in this stage.

### 8.2 B2 — Hypothesis Registry

External Registry implementation: `D:\ft_userdata\research_platform\experiment_engine\hypothesis_registry.py`
- SHA-256: `60D679092055BCD0774FCF8864139E76799022C2912917F6403FFF2CAE737979`
- Version-controlled? **NO** (outside git).
- Constructor contract: `HypothesisRegistry(path)` — path to JSONL storage; creates file if missing; append-only, immutable.
- Storage path: `D:\ft_userdata\research_platform\experiment_engine\hypotheses.jsonl`
- Lookup: `get_hypothesis(hypothesis_id)` returns latest version by `version` field; `get_version(id, version)`; `list_versions(id)`.
- Review schema (stored in `independent_reviews`): `{"critic_id", "verdict", "comment", "at"}` — **only 4 fields**. No code SHA-256, no preregistration SHA, no manifest hash, no signature.
- Review persistence: `add_review()` appends via `update_status()` (new version line) — review stored on hypothesis entry; `verify_immutability()` checks entry_hash chain.
- Fields required to register `AC-11-CI-COVERAGE`: `economic_idea`, `h0`, `h1`, `mechanism`, `required_data`, `pre_registered_params`, `primary_metric`, `control_groups`, `success_criteria`, `rejection_criteria`, plus `status="REGISTERED"` or `"VALIDATION_PENDING"` (CONFIRMATORY_STATUSES), `data_version="v1.4.0-AC11"`.
- Fields checked by Gate: `status`, `independent_reviews[].verdict=="APPROVED"`, `independent_reviews[].critic_id`, `data_version`, `pre_registered_params`.

**Existing external Registry data (`hypotheses.jsonl`):** Contains only crypto-trading hypotheses (HYP-XSM-001, HYP-ROBUST-001, HYP-CAL-001, HYP-LEADLAG-001, HYP-TAIL-002, HYP-NM-001…008, etc.), all `status="EXPLORATORY"`, all `independent_reviews=[]`, none APPROVED. **`AC-11-CI-COVERAGE` is NOT present** (primary read confirmed). Not version-controlled in git.

**Tracked Registry** (`GITHUB_CLONE\02_SOURCE_CODE\hypothesis_registry.py`): blob `899ce2ab95a6ad0e28f49d499d33a2e03eca07e`, SHA `776257065E1647A62AA04C92BF7BD7182943ADF5E54CE99FF215557DC7F61B08`. Version-controlled but **not wired** by T1; differs from external copy (`60D67909…`).

**Determination:** The existing external Registry is technically compatible with T1's code (same class interface), BUT it is unversioned, outside git, not on T1's load path, its data store lacks `AC-11-CI-COVERAGE`, and its review schema lacks code/preregistration/manifest binding. Compatibility ≠ authorization (see B3).

### 8.3 B3 — Registry and Gate authority (authority matrix)

D1–D9 and Trust Root documents designate:
- **D1:** Canonical code = external T1 directory (binding).
- **D9:** Independent critic signoff = APPROVED mandatory; OpenCode cannot self-approve.
- **OD-3 (referenced):** owner appoints independent critic.

**No document designates the external Gate or external Registry as authoritative for AC-11.** A dependency reference in T1 establishes what the code attempts to load; it does **not** establish owner authorization for that external dependency. The tracked Gate (`D906F28B…`) and tracked Registry (`77625706…`) are version-controlled but not referenced by T1's resolved load path.

| Component | Current referenced implementation | Version-controlled? | Explicitly owner-designated? | Remediation authority |
|---|---|---|---|---|
| Experiment Gate | External `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` (`4126F6A6…`) | NO | NO | Owner decision (OD-D) |
| Tracked Gate | `GITHUB_CLONE\02_SOURCE_CODE\gate\experiment_gate.py` (`D906F28B…`) | YES | NO | Owner decision (OD-D) |
| Hypothesis Registry | External `D:\ft_userdata\research_platform\experiment_engine\hypothesis_registry.py` (`60D67909…`) | NO | NO | Owner decision (OD-D) |
| Tracked Registry | `GITHUB_CLONE\02_SOURCE_CODE\hypothesis_registry.py` (`899ce2ab…`) | YES | NO | Owner decision (OD-D) |
| Registry data store | External `D:\ft_userdata\research_platform\experiment_engine\hypotheses.jsonl` (not hashed) | NO | NO | Owner + governance |
| HoldoutGuard | `HoldoutGuard()` default (instantiated inside Gate) | N/A (class in Gate) | NO | Part of Gate decision |

**Determination:** The owner must designate which Gate and which Registry are authoritative (external unversioned vs tracked version-controlled) before remediation. This audit does not appoint or connect anything.

### 8.4 B4 — Minimum Gate/Registry remediation (technically sufficient)

Minimum changes to make Gate functional for confirmatory:
1. Load one authoritative Gate (owner-designated: external or tracked).
2. Load one authoritative Registry (owner-designated).
3. Supply the Registry instance to `ExperimentGate(registry=registry)`.
4. Register `AC-11-CI-COVERAGE` hypothesis (through an authorized registry operation) with `data_version="v1.4.0-AC11"`, `pre_registered_params` matching the runner's params, `status` in `{"REGISTERED","VALIDATION_PENDING"}`.
5. Dynamically obtain `critic_signoff="APPROVED"` and `critic_id` from a genuine APPROVED review record in the registry (independent critic issues verdict; runner supplies both).
6. Validate frozen v1.4.0 data version (`v1.4.0-AC11`) and protocol filename (`AC11_PREREGISTRATION_V1_4_0_AC11.md`) — these are runner→Gate arguments, corrected in A1.
7. Fail closed when any dependency/identity check fails (Gate already fail-closed; `ExperimentGate()` with no registry must be replaced).

**Binding frozen/governance requirements (must be done):**
- Registry supplied to Gate; hypothesis registered; critic APPROVED with matching critic_id; data_version and params match; protocol non-empty.

**Optional trust-architecture hardening (Classify separately, NOT mandatory frozen criteria):**
- Review-to-code SHA-256 binding (review schema currently lacks code SHA).
- Review-to-preregistration SHA-256 binding (lacks prereg SHA).
- Review-to-manifest hash binding (lacks manifest hash).
- Signed critic review artifacts (review schema lacks signature).
- Stronger attestation.

**Do not** introduce a code-hash-bound critic review requirement unless a binding document requires it. **Do not** create a review or set APPROVED.

---

## 9. Complete runtime provenance closure (Audit C)

### 9.1 Static dependency closure of T1

| Dependency | Exact path | SHA-256 | Version-controlled? | In RC2 8-file manifest? | Loaded at runtime? | Affects results/governance? | Must be in provenance? | Owner decision needed? |
|---|---|---|---|---|---|---|---|---|
| ac11_runner_common.py | T1 code\ | `df4ca44c…` | Yes (T1) | YES | YES | Results (orchestration) | YES | OWNER (D1) |
| dev_tasks.py | T1 code\ | `0088ce79…` | Yes | YES | YES (dev subset import) | Dev only | YES | OWNER |
| dgp_ac.py | T1 code\ | `dd2aa58c…` | Yes | YES | YES | Results (DGP) | YES | OWNER |
| run_ac11_confirmatory.py | T1 code\ | `f9601335…` | Yes | YES | YES | Results (serial) | YES | OWNER |
| run_ac11_confirmatory_parallel.py | T1 code\ | `88e1d4f4…` | Yes | YES | YES | Results (parallel) | YES | OWNER |
| run_main_wrapper.py | T1 code\ | `52d234be…` | Yes | YES | YES (entrypoint) | Results | YES | OWNER |
| stats_ac.py | T1 code\ | `f0491342…` | Yes | YES | YES | Results (HAC) | YES | OWNER |
| stats_ac_ci.py | T1 code\ | `c2840c37…` | Yes | YES | YES | Results (CI) | YES | OWNER |
| numpy, scipy | Python env | — | No (env) | No | YES | Results | YES (env record) | OWNER |
| Experiment Gate | External `research_platform\experiment_engine\experiment_gate.py` | `4126F6A6…` | **NO** | **NO** | YES | Governance (hard precondition) | YES | OWNER (OD-D) |
| Hypothesis Registry | External `research_platform\experiment_engine\hypothesis_registry.py` | `60D67909…` | **NO** | **NO** | YES | Governance | YES | OWNER (OD-D) |
| Registry data (hypotheses.jsonl) | External `research_platform\experiment_engine\hypotheses.jsonl` | not hashed | **NO** | **NO** | YES | Governance | YES | Owner + governance |
| gate_token.py | `research_platform\experiment_engine\gate_token.py` | — | NO | NO | YES (Gate HMAC) | Governance | YES | OWNER (OD-D) |
| AC2025_CODE | `D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code` | — | NO | No | YES (sys.path fallback; stats_ac/dgp_ac may resolve here) | Results | YES | OWNER |
| STOP file | `user_data\autonomous_stop.txt` | STOP (6 bytes) | — | No | YES (guard) | Governance | YES | Governance |

**Distinction:** Executable source (8 T1 files + wrapper), runtime configuration (CONFIG dict in runners), governance state (STOP file, Gate/Registry), input data (synthetic, generated in-memory), test artifacts (not runtime), documentation (preregistration, Release Lock).

### 9.2 C1 — Runtime identity comparison

| Function | File:line | What it hashes | Bytes | Gate/Registry included? | run_main_wrapper included? | Compared to RC2 manifest? |
|---|---|---|---|---|---|---|
| `source_content_hash_manifest()` | parallel:268-315 | 6-7 modules from `sys.modules` (ac11_runner_common, dgp_ac, stats_ac_ci, stats_ac, dev_tasks, run_ac11_confirmatory_parallel, + run_ac11_confirmatory if imported) | **raw** (no CRLF normalization) | **NO** | **NO** | **NO** |
| `source_content_hash_preregistration()` | parallel:318-331 | `AC11_PREREGISTRATION_V1_3_0_AC11.md` (WRONG doc) | raw | N/A | N/A | NO |
| `source_content_hash_full()` | parallel:334-378 | same modules as manifest (dict form) | raw | NO | NO | NO (not called) |
| `source_content_hash_files()` | common:617-631 | caller-supplied paths | raw | depends | depends | NO |
| `source_hash()` (deprecated) | parallel:243-265 | 4 files, path-dependent | raw | NO | NO | NO |

**Determined:**
- Actual file set hashed: 6 modules always, 7th (serial runner) conditionally; `run_main_wrapper.py` **omitted**.
- Raw LF/CRLF behavior: **raw bytes, no normalization** — on a CRLF checkout this diverges from the LF-normalized manifest digests.
- Module resolution: via `module.__file__` (actual import source), not hardcoded paths — a stale copy imported first (e.g. from AC2025_CODE) would be hashed instead of RC2 (sys.modules poisoning risk).
- Serial runner imported from parallel: `run_ac11_confirmatory` included **only if** already in `sys.modules` (parallel line 297-298).
- Wrong module in `sys.modules`: yes, any imported module matching an expected name is hashed; stale copy risk (ND-P1-4).
- Gate/Registry omitted: **YES**.
- `run_main_wrapper.py` omitted: **YES**.
- Preregistration hash is v1.3.0: **YES** (hashes the superseded document).
- Runtime digest compared to `28913cf6…`: **NEVER** — no runtime comparison exists.
- `verify_runtime_provenance_against_manifest()`: **does not exist in T1** (confirmed, ac11_runner_common.py is 635 lines, contains `import_provenance_manifest`/`source_content_hash_files` but no verify function; that function exists only in T3).

### 9.3 Minimal architecture proposal for complete provenance closure (no manifest generated/modified)

Components and trust anchors required:
1. **Eight executable RC2 modules** (already manifest-hashed) + `run_main_wrapper.py`.
2. **Gate** (owner-designated, version-controlled copy) — hashed and recorded.
3. **Registry** (owner-designated, version-controlled copy) — hashed and recorded.
4. **Registry data store** (`hypotheses.jsonl`) — hashed and recorded (governance state).
5. **Preregistration v1.4.0-AC11** — SHA `F79AFAF6…` recorded and checked at launch/resume.
6. **RC2 code manifest** `28913cf6…` — compared at runtime (fail-closed).
7. **Complete dependency closure manifest** — single aggregate over all of the above, generated once after remediation, compared at runtime.
8. **CRLF normalization policy** — hash function must normalize line endings or reject CRLF, so LF-native T1 and CRLF checkouts agree.
9. **sys.modules guard** — hash the RC2-resolved path (`module.__file__` verified against expected RC2 directory), not any imported namesake.

No manifest may be generated or modified in this stage (read-only). This is an architecture proposal for the owner to approve.

---

## 10. Test and regression evidence inventory (Audit D)

### 10.1 Test files inspected (static only, none executed)

| # | Test path | Source identity tested | Fixture path | Target exists? | Applicable to T1? | Covers frozen v1.4.0 requirement? | Safe to run later? | What it does NOT prove |
|---|---|---|---|---|---|---|---|---|
| T1 | `GITHUB_CLONE\06_TESTS\test_manifest_gate.py` | SHA256_MANIFEST.json consistency + Gate import | `06_TESTS/../code` (= `GITHUB_CLONE/code`) | Partial (CODE_DIR may not exist for T1) | **NO** — CODE_DIR resolves to `GITHUB_CLONE/code`, not T1; Gate path uses relative `..\..\..\research_platform\…` (works only from T1 layout) | Manifest consistency (DEFECT-015) — partially | YES (static/hash only) | Does not verify T1 against v1.4.0; does not verify RC2 identity; T1 path mismatch |
| T2 | `GITHUB_CLONE\06_TESTS\test_provenance.py` | v1.4.1-rc1 provenance + release lock | `06_TESTS/../code` | Partial | **NO** — expects `preregistration_sha256`, `preregistration_version`, `multiplicity_method=="none"` in CONFIG (ABSENT in T1); tests `AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md` and `AC11_RELEASE_LOCK.json` (RC3, not RC2/v1.4.0) | v1.4.1-rc3 provenance, not v1.4.0-AC11/RC2 | NO — imports T1 modules with side effects; references RC3 artifacts | Does not prove RC2/v1.4.0 conformance; tests wrong prereg version and wrong manifest |
| T3 | `GITHUB_CLONE\06_TESTS\test_experiment_gate.py` | Experiment Gate | Gate module file | YES | Partially (Gate logic) | Gate checks | YES (instantiates Gate, no confirmatory run) | Does not test T1 wiring (`ExperimentGate()` with no registry); does not prove critic APPROVED |
| T4 | `GITHUB_CLONE\06_TESTS\test_d*.py` (d10, d1, d3-d4, d5, d6-d9, d7, d8-d11-d12, defect_fixes, e2e_dev_serial, preflight, seed_routing) | Various orchestration defects | Various | Mixed | Partially | Orchestration integrity (D-2…D-12) | Mostly YES | Do not prove statistical correctness or v1.4.0 conformance |
| T5 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\staging_code\dev_test_*.py` | Development/calibration | Various | YES | NO (dev/cal only) | Exploratory only | YES | Not confirmatory; dev seeds only |
| T6 | `GITHUB_CLONE\release_lock_seed_provenance\test_release_lock.py` | Release Lock (RC3/RC4) | Lock files | YES | NO (RC3/RC4, not RC2/v1.4.0) | Release integrity | YES | Tests wrong release version |

### 10.2 Separation of concerns

- **Test existence:** tests exist in `GITHUB_CLONE\06_TESTS\`.
- **Test path correctness:** `test_manifest_gate.py`/`test_provenance.py` use `CODE_DIR = 06_TESTS/../code` = `GITHUB_CLONE/code`, which does NOT equal T1 (`…-rc2-fixed\code\`). Paths incorrect for T1.
- **Test code correctness:** not assessed by execution (static only).
- **Prior execution evidence:** none available; no tests run in this stage.
- **Applicability to designated T1:** LOW — tests target `02_SOURCE_CODE/`/T3 layout, RC3 release lock, and v1.4.1-rc3 config fields absent from T1.

### 10.3 Determination

No test in the repository verifies designated T1 against frozen v1.4.0-AC11. `test_provenance.py` explicitly expects `preregistration_sha256 == F79AFAF6…`, `preregistration_version == "v1.4.0-AC11"`, `multiplicity_method == "none"` — **none of these exist in T1's CONFIG**, confirming the test targets a different (T3/v1.4.1-rc3) code identity. Tests are **NOT applicable to T1** without path and expectation changes. **No test passed** (none executed; none applicable). No PASS claimed.

---

## 11. Protocol-preserving feasibility verdict (Audit E)

### 11.1 Change categories

**Category 1 — Pure execution/governance plumbing (no statistical effect):**
- A1-1: `data_version` v1.3.0 → v1.4.0-AC11 in Gate call.
- A1-2: `protocol` filename → `AC11_PREREGISTRATION_V1_4_0_AC11.md`.
- A1-3/A1-4: `code_version`/`schema_version` re-pin; docstring update.
- A1-5: `source_content_hash_preregistration()` path → v1.4.0-AC11; add `preregistration_sha256 = "F79AFAF6…"` to CONFIG; compare at launch/resume.
- A1-6: Release Lock regeneration (metadata, post-remediation).
- Gate/Registry wiring: supply Registry to Gate; register hypothesis; obtain critic signoff (B4).
- Runtime dependency closure: include Gate/Registry/hypotheses.jsonl/run_main_wrapper.py in provenance (C).
- Test path corrections (D).
These do **not** change statistical outputs, DGP definitions, task inventory, methods, parameters, or acceptance criteria.

**Category 2 — Protocol-bound implementation corrections (implement already-frozen requirements / correct deviations):**
- A2-1/A2-3: `confirm_A` seed `2026112703` (consumed) → `555774268` (frozen v1.4.0 mandates `555774268`). This corrects a deviation from the frozen requirement; it does **not** change the frozen rule.
- No statistical correction needed: methods, parameters, block lengths, CI construction, task inventory, Reading B exclusions already match v1.4.0 (Class 1 in A4/A5).
- No change to frozen statistical/experimental rules is required or proposed.

**Category 3 — Optional trust-architecture hardening (not mandatory frozen criteria):**
- Review-to-code SHA binding, review-to-prereg SHA binding, review-to-manifest hash binding, signed critic reviews, stronger attestation.
Classified separately; not silently mandatory.

### 11.2 E1 — Can original v1.4.0 remain the governing preregistration?

**PARTIALLY — plumbing can be corrected, and statistical methods/task inventory already match v1.4.0, but particular items require owner adjudication and numerical equivalence is unconfirmed.**

Supporting evidence:
- YES direction: All statistical methods (12), parameters (block_len=11, subsample_b=6, p=1/11, n_bootstrap=2000, n_rep=10000, CI levels), comp_seed formula, CI construction (studentized bootstrap-t), coverage/MC-CI logic, task inventory (278), and Reading B exclusions match frozen v1.4.0-AC11 (Sections 6-7, Class 1). The changes needed are version/seed/protocol binding (A1), the consumed-seed correction (A2), Gate/Registry wiring (B), and provenance closure (C) — none alter frozen statistical/experimental rules.
- PARTIAL direction: (i) Numerical equivalence cannot be confirmed without execution (prohibited in this stage) — NOT ESTABLISHED until an authorized regression run. (ii) Gate/Registry authority (which implementation is authoritative) requires owner decision OD-D; this is a governance/plumbing item but the choice is not made here. (iii) The seed correction is protocol-mandated (Category 2) but is a byte change to manifest-listed files, hence a new code identity (OD-C).

Answer: **PARTIALLY** — protocol-preserving implementation remediation is technically feasible; plumbing is correctable; statistical conformance is established by static inspection but numerical equivalence remains unconfirmed pending authorized execution; Gate/Registry authority and new-code-identity designation require owner adjudication.

### 11.3 E2 — Can the existing RC2 identity survive remediation?

| Change type | Identity consequence under D1/D7 |
|---|---|
| Byte modification to any of the 8 manifest-listed executable files (version pins, seed, protocol, docstring) | **Changes code identity** — manifest hash `28913cf6…` changes; cannot be described as preserving original RC2 identity |
| Moving external Gate/Registry into a controlled tree (adding to dependency closure) | Adds to dependency closure; may or may not change the 8-file manifest hash (they are not in it) — identity consequence depends on owner's closure definition |
| Changes to registry data (`hypotheses.jsonl` register `AC-11-CI-COVERAGE`) | Governance state, not code identity |
| Changes only to tests | No code identity change |
| Changes only to release metadata (Release Lock) | No code identity change |

**Determination:** A byte modification to a manifest-listed executable file **must not** be described as preserving the original RC2 manifest identity. Remediation necessarily creates a new code identity for the executable files. Whether this requires a new D1/D7 designation is an owner decision (OD-C); this audit does not decide.

### 11.4 E3 — Smallest coherent remediation scope

File-by-file and dependency-by-dependency (plan only, not implemented):

| Item | Why necessary | Exact location | Intended correction | Frozen requirement | Semantic risk? | Required tests | Changes identity? | Owner decision |
|---|---|---|---|---|---|---|---|---|
| Re-pin code_version/schema_version | Bind runner to v1.4.0-AC11 | `run_ac11_confirmatory.py:145-146`; `parallel:149-150` | Set to v1.4.0-AC11 values | §0, §20 (RC2 designated for v1.4.0) | No (label only) | Manifest hash re-verification | YES | OD-C |
| Update docstrings | Naming accuracy | `run_ac11_confirmatory.py:2`; `parallel:1` | v1.4.0-AC11 | — | No | None | YES | OD-C |
| data_version in Gate call | Correct protocol version | `serial:1148`; `parallel:1896` | `"v1.4.0-AC11"` | §20, Gate check 4 | No | Gate test | YES | OD-C |
| protocol filename in Gate call | Correct preregistration file | `serial:1154`; `parallel:1902` | `"AC11_PREREGISTRATION_V1_4_0_AC11.md"` | §14, Gate check 7 | No | Gate test | YES | OD-C |
| confirm_A seed | Replace consumed seed | `serial:126`; `parallel:153`; docstring `parallel:1812` | `555774268` | §2 element 14, §11-12 | No (seed value, derivation unchanged) | Seed provenance test | YES | OD-C (already D6) |
| confirm_B seed | Already correct | `serial:127`; `parallel:154` | keep `2026112704` | — | No | None | NO | none |
| Prereghash path + CONFIG field + check | Hash correct document; compare to frozen SHA | `parallel:318-331`; `serial:903-904`; CONFIG both | Point to v1.4.0-AC11; add `preregistration_sha256="F79AFAF6…"`; compare at launch/resume | §14, §20 | No | Provenance test | YES | OD-C |
| Gate/Registry wiring | Fail-closed confirmatory gate | `serial:1145`; `parallel:1893` | `ExperimentGate(registry=registry)` with owner-designated Registry | §20, D9 | No | Gate test | YES | OD-D |
| Register `AC-11-CI-COVERAGE` | Gate check 1 | External/tracked `hypotheses.jsonl` (owner op) | Add hypothesis, data_version=v1.4.0-AC11, params match | Gate check 1 | No | Registry test | N/A (data) | Owner + governance |
| Critic signoff | Gate check 3 | Registry `independent_reviews` | APPROVED review from independent critic | §20 row 4, D9 | No | None | N/A | OD-E (critic; verdict independent) |
| Provenance closure | Complete runtime dependency hash | `parallel:268-378`; common `617-631` | Include Gate/Registry/hypotheses.jsonl/wrapper; CRLF normalization; compare to manifest | §14 | No | Provenance test | YES | OD-C |
| run_main_wrapper paths | Points to external dirs, not T1 | `run_main_wrapper.py:3-4` | Reference controlled T1 tree | — | No | Wrapper test | YES | OD-C |
| Statistical code | None needed | `stats_ac.py`, `stats_ac_ci.py`, `dgp_ac.py` | No change | §3-6 | N/A | Regression (authorized later) | NO | none |

**This plan is complete enough for the owner to authorize or reject.** It does not implement anything.

---

## 12. Owner decision docket (Audit F) — OD-A through OD-F

No owner decision is made or recorded here. Each decision is presented with question, evidence, options, consequences, reversibility, and what remains blocked.

### OD-A — Remediation authorization

- **Question:** Does the owner authorize protocol-preserving remediation of designated T1 against frozen v1.4.0-AC11, with the scope boundary that no frozen statistical/experimental rule may change?
- **Evidence:** T1 is bound to v1.3.0-AC11 (A1), embeds consumed seed `2026112703` (A2), Gate/Registry unwired (B), provenance incomplete (C). Statistics already match v1.4.0 (A4).
- **Options:** Authorize remediation / defer / reject.
- **Technical consequences:** If authorized, byte changes to manifest-listed files proceed (new identity). If deferred, T1 remains non-conformant; PASS blocked.
- **Protocol consequences:** Remediation implements frozen requirements; does not alter them.
- **Identity consequences:** New code identity for changed executable files (OD-C linked).
- **Reversibility:** Pre-remediation bytes preserved read-only (RC1/T1 archived per D1).
- **Blocked until decision:** All technical remediation (Section 14 Phase B).

### OD-B — Canonical code identity

- **Question:** Should the owner retain external T1 as the starting source, or designate a version-controlled controlled copy with the same exact bytes before remediation?
- **Evidence:** D1 designates external T1 (outside git). T1 raw bytes = RC2 manifest for all 8 files (verified). T1 has no Git blob SHA.
- **Options:** Retain T1 (external, no Git identity) / create version-controlled copy with identical bytes (new Git identity, same content hash) / redesignate.
- **Do not** silently substitute T2 or T3 (T3 is a different identity; 4/8 files diverge).
- **Technical consequences:** Version-controlled copy enables Git blob SHAs, branching, audit trail; T1 remains external with content-hash identity only.
- **Identity consequences:** Content hash unchanged if bytes identical; Git identity new if copied into repo.
- **Reversibility:** Copy is byte-identical; reversible.
- **Blocked until decision:** Remediation cannot target a confirmed canonical tree.

### OD-C — New code identity

- **Question:** Which proposed changes necessarily alter the eight-file manifest or executable dependency closure, and do these require a new code identity designation under D1/D7?
- **Evidence:** Any byte change to the 8 manifest-listed files changes `_manifest_hash` `28913cf6…`. Remediation changes version pins, seed, docstrings, preregistration-hash logic (all in manifest-listed runners).
- **Consequences of preserving existing designation:** Misstates the actual code (manifest hash would no longer match executed bytes).
- **Consequences of designating new version:** Clear, auditable identity; requires re-verification of manifest and provenance; critic review must target the new identity.
- **Do not decide for the owner.**
- **Blocked until decision:** Manifest regeneration, Release Lock, critic review target.

### OD-D — Gate and Registry authority

- **Question:** Which Gate and Registry implementation is authoritative for AC-11: the external unversioned copies (loaded by T1) or the tracked version-controlled copies (not on T1's load path)? Should they be moved into the version-controlled tree?
- **Evidence:** External Gate `4126F6A6…`, external Registry `60D67909…`, external `hypotheses.jsonl` (no `AC-11-CI-COVERAGE`); tracked Gate `D906F28B…`, tracked Registry `899ce2ab…`; none owner-designated.
- **Source identity/provenance consequences:** External unversioned = no Git SHA, no audit trail, tamper-evidence limited; tracked version-controlled = Git blob SHA, auditable, but requires path re-pointing and registry data migration.
- **Do not appoint or connect anything.**
- **Blocked until decision:** Gate/Registry wiring (B4), provenance closure (C).

### OD-E — Independent critic appointment

- **Question:** Owner appoints the independent critic (critic independently determines the verdict; owner cannot guarantee APPROVED; OpenCode cannot self-approve).
- **Evidence:** D9 prohibits self-approval; Gate requires registry-backed APPROVED review with matching `critic_id`; critic signoff PENDING.
- **Options:** Appoint external critic / defer.
- **Technical consequences:** Critic reviews final frozen source identity + frozen preregistration; issues APPROVED/REQUIRES_REVISION/REFUTED.
- **Protocol consequences:** §16 #6 (self-audit) and critic APPROVED are §20 preconditions for Gate ALLOW.
- **Identity consequences:** Review must target the exact final frozen source identity; source changes after review invalidate it.
- **Reversibility:** Appointment reversible; verdict independent.
- **Blocked until decision:** Critic review; Gate ALLOW; Confirmatory A/B.

### OD-F — Trust architecture scope

- **Question:** Is optional review/code/preregistration hash binding (Class 3) adopted as hardening, and is any part actually mandated by a binding governance artifact?
- **Evidence:** Review schema stores only `{"critic_id","verdict","comment","at"}` — no code/prereg/manifest/hash/signature binding. Frozen §20 does not require hash binding of reviews.
- **Options:** Adopt hardening separately / defer / reject.
- **Do not** promote optional controls into frozen acceptance criteria (§16/§20).
- **Blocked until decision:** Whether review schema is extended (post-remediation, optional).

---

## 13. Corrected dependency graph (Section 10 of task)

**Phase A — Owner authority (no technical change)**

| Step | Depends on | Task | Authority |
|---|---|---|---|
| A1 | None | Determine whether protocol-preserving remediation is authorized | Owner (OD-A) |
| A2 | A1 | Confirm canonical starting source (T1) or version-controlled identical-bytes copy | Owner (OD-B) |
| A3 | A2 | Determine whether byte changes require a new code identity designation | Owner (OD-C) |
| A4 | A2 | Appoint independent critic (verdict not determined by owner) | Owner (OD-E) |
| A5 | A2 | Designate authoritative Gate and Registry (external vs tracked) | Owner (OD-D) |
| A6 | A2 | Decide trust-architecture scope (optional hash binding) | Owner (OD-F) |

**Phase B — Technical remediation (after owner authorization)**

| Step | Depends on | Task |
|---|---|---|
| B1 | A1-A6 | Implement approved technical changes on one canonical source tree (OpenCode, authorized scope only) |
| B2 | B1 | Confirm single canonical tree (T1 or identical-bytes copy) |
| B3 | B1 | Wire Gate(registry=Registry) with owner-designated implementations |
| B4 | B3 | Register `AC-11-CI-COVERAGE` via authorized registry operation (data_version=v1.4.0-AC11) |
| B5 | B2 | Fix provenance closure and test paths within approved scope |
| B6 | B5 | Run permitted non-confirmatory regression tests (dev benchmark, serial/parallel parity) |
| B7 | B6 | Freeze final source bytes |

**Phase C — Final source identity**

| Step | Depends on | Task |
|---|---|---|
| C1 | B7 | Generate the final manifest exactly once after all source changes |
| C2 | C1 | Independently verify all source hashes and aggregate hash |
| C3 | C2 | Verify every executable dependency represented (incl. Gate, Registry, hypotheses.jsonl, wrapper) |
| C4 | C3 | Record the final source identity |
| C5 | C4 | Obtain owner designation of final identity if required (A3/OD-C) |

**Phase D — Independent review and self-audit**

| Step | Depends on | Task |
|---|---|---|
| D1 | C5 | Independent self-audit confirms implementation correctness (§16 #6) |
| D2 | D1, A4 | Independent critic reviews exact final source identity + frozen preregistration |
| D3 | D2 | Critic independently issues APPROVED / REQUIRES_REVISION / REFUTED |
| D4 | D3 | Store the actual review record without altering its verdict |
| D5 | D4 | Verify critic identity and review provenance |

Critic review must occur **after** final source identity is fixed. Source changes after review invalidate the review for the changed identity.

**Phase E — Release and governance**

| Step | Depends on | Task |
|---|---|---|
| E1 | D4, C5 | Create Release Lock only after final source identity and required reviews complete |
| E2 | E1 | Independently verify Release Lock against frozen preregistration and final manifest |
| E3 | E2 | Perform formal §20 preflight (7 preconditions) |
| E4 | E3 | Evaluate Gate (`can_run_confirmatory`) |
| E5 | E4 | Gate must return ALLOW |

**Phase F — Execution authorization (separate owner authorizations)**

| Step | Depends on | Task |
|---|---|---|
| F1 | E5 | Separate owner authorization for Confirmatory A |
| F2 | F1 | Confirmatory A execution (seed `555774268`) |
| F3 | F2 | Separate owner authorization for Confirmatory B |
| F4 | F3 | Confirmatory B execution (seed `2026112704`) |

**Phase G — Final adjudication**

| Step | Depends on | Task |
|---|---|---|
| G1 | F4 | Independent review of all results |
| G2 | G1 | Resolve condition #7 interpretation under frozen protocol |
| G3 | G2 | Adjudicate all nine §16 criteria |
| G4 | G3 | Claim AC-11 PASS only if every conjunctive criterion is genuinely satisfied |

**No circular dependencies:** §20 preflight (E3) precedes Gate evaluation (E4); §20 #3 (`can_run_confirmatory=ALLOW`) closed only after Gate returns ALLOW; complete §20 preflight verified as separate final checkpoint; Gate ALLOW is not a prerequisite for evaluating the Gate itself.

---

## 14. Updated blocker inventory

| ID | Blocker | Frozen requirement? | Governance requirement? | Implementation discrepancy? | Owner decision required? | Blocks Gate? | Blocks execution? | Blocks original PASS? | Evidence to close |
|---|---|---|---|---|---|---|---|---|---|
| BLK-01 | Canonical source identity (external T1, no Git identity) | Yes (§20 RC2) | Yes | Yes (T1 external) | Yes (OD-B) | Indirectly | Yes | Yes | Confirm T1 or identical-bytes copy; Git blob SHAs if copied |
| BLK-02 | RC2 bound to v1.3.0-AC11, not frozen v1.4.0-AC11 | Yes (§2, §14, §20) | Yes | Yes (A1-1…A1-5) | Yes (OD-C) | Yes (wrong data_version/protocol) | Yes | Yes | Re-pin versions; prereghash to `F79AFAF6…` |
| BLK-03 | Incomplete provenance closure (Gate, Registry, wrapper omitted) | Yes (§14 SHA-256, checkpoint/resume) | Yes | Yes (C1) | Yes (OD-C) | Yes | Yes | Yes | Include all runtime deps; compare to manifest |
| BLK-04 | Runtime hash not compared to frozen RC2 manifest | Yes (§14) | Yes | Yes (C1) | Yes | Yes | Yes | Yes | Runtime comparison to `28913cf6…` |
| BLK-05 | Missing registry hypothesis `AC-11-CI-COVERAGE` | Yes (Gate check 1) | Yes | Yes (B2) | Yes (Owner+governance) | Yes | Yes | Yes | Authorized registry registration |
| BLK-06 | Missing critic approval (APPROVED) | Yes (§20 row 4) | Yes (D9) | Yes (B4) | Yes (OD-E) | Yes (check 3) | Yes | Yes | Independent critic APPROVED review record |
| BLK-07 | Missing independent self-audit (§16 #6) | Yes (§16 element 6) | No | No | No | Yes (produce artifact) | Yes | Yes | Self-audit artifact against final source |
| BLK-08 | Gate/Registry authority unresolved (external vs tracked; unversioned) | Yes (Gate hard precondition) | Yes | Yes (B3) | Yes (OD-D) | Yes | Yes | Yes | Owner designates authoritative Gate/Registry |
| BLK-09 | Release Lock binds to RC3 draft, not v1.4.0-AC11/RC2 | Yes (release identity) | Yes | Yes (E6) | Yes | Yes | Yes | Yes | Regenerate lock after remediation (RC2/v1.4.0) |
| BLK-10 | Test paths not applicable to T1 (`CODE_DIR` mismatch) | No (verification artifact) | No | No (D) | No | No | Indirectly | Indirectly | Re-point tests to T1; update expectations |
| BLK-11 | Uncertain condition #7 interpretation | Yes (§16 element 7) | Yes (critic/owner adjudication) | No | Yes | No | No | Yes | Critic/owner adjudication |
| BLK-12 | Governance PAUSED / STOP / NOT ALLOW | Yes (§20 rows 1-3) | Yes | No | Yes | Yes | Yes | Yes | Lift PAUSED; address STOP; `can_run_confirmatory=ALLOW` |
| BLK-13 | Incomplete §20 preconditions (3 of 7 NOT DONE) | Yes (§20) | Yes | No | Yes | Yes | Yes | Yes | All 7 §20 preconditions satisfied |
| BLK-14 | `AC11_SOURCE_MANIFEST_SHA256.json` absent from code dirs | Yes (runtime provenance) | Yes | Yes (C1) | Yes | Yes | Yes | Yes | Place correct manifest (RC2 `28913cf6…`) |

Blockers are distinct; not collapsed into a generic Gate failure.

---

## 15. Answers to the 20 required questions

| # | Question | Verdict | Basis |
|---|---|---|---|
| 1 | Does designated T1 implement frozen v1.4.0-AC11 today? | **CONTRADICTED** | Version pins `v1.3.0-AC11` (A1-3), `confirm_A=2026112703` consumed seed (A2-1), wrong protocol/data_version (A1-1/A1-2), wrong preregistration document hashed (A1-5), Gate/Registry unwired (B), provenance incomplete (C) |
| 2 | Which exact files contain v1.3.0 pins? | **VERIFIED** | `run_ac11_confirmatory.py` (lines 126-127, 145-146, 1148, 1154); `run_ac11_confirmatory_parallel.py` (lines 149-150, 153-154, 1896, 1902, docstring 1812) |
| 3 | Which exact files embed the historical consumed seed? | **VERIFIED** | `run_ac11_confirmatory.py:126` (`confirm_A=2026112703`); `run_ac11_confirmatory_parallel.py:153` (`confirm_A=2026112703`) and docstring `:1812` |
| 4 | Is the task inventory exactly 278 in T1? | **VERIFIED (static)** | Negative 83 + positive 195 = 278; AC-N12/AC-P10 omitted per Reading B; AC-P9 descriptive; serial and parallel builders identical (A3) |
| 5 | Are serial and parallel implementations equivalent? | **VERIFIED (statistical logic)** | Identical `compute_ci_coverage_for_dgp_method`, `comp_seed`, `DGP_SIZE_VALID_CI`, 4-tuple identity, CI logic; equivalence rtol=1e-12/atol=1e-15 coded; plumbing differs (worker/merge vs loop) (A5) |
| 6 | Do statistical methods and parameters match frozen v1.4.0? | **VERIFIED (static)** | 12 methods match §6; block_len=11, subsample_b=6, p=1/11, n_bootstrap=2000, n_rep=10000, CI levels match §2; studentized bootstrap-t CI matches §3.1; coverage/MC-CI matches §8-9; comp_seed matches §2 element 20 (A4) |
| 7 | Can protocol-preserving remediation be done without changing the preregistration? | **PARTIALLY** | Plumbing correctable; statistics match; seed correction is protocol-mandated (Category 2); numerical equivalence unconfirmed (execution prohibited); Gate/Registry authority needs owner decision (E1) |
| 8 | Which technical changes are purely plumbing? | **VERIFIED** | Version pins, protocol filename, data_version, docstrings, Gate/Registry wiring, preregistration-hash binding, test paths, provenance closure, run_main_wrapper paths (Category 1) |
| 9 | Which changes could alter statistical semantics? | **NOT VERIFIED (none identified statically)** | No statistical-method discrepancy found in source; numerical equivalence unconfirmed pending authorized execution (A4) |
| 10 | Does the eight-file manifest represent the complete runtime dependency closure? | **CONTRADICTED** | Omits Gate, Registry, hypotheses.jsonl, run_main_wrapper.py (and env numpy/scipy, AC2025_CODE fallback) (C1) |
| 11 | Which external components must be controlled and versioned? | **VERIFIED** | Experiment Gate, Hypothesis Registry, registry data store (hypotheses.jsonl), gate_token.py (OD-D) |
| 12 | Can the old RC2 identity survive any source changes? | **CONTRADICTED** | Byte changes to manifest-listed files change `_manifest_hash` `28913cf6…`; cannot be described as preserving original RC2 identity (E2) |
| 13 | Which changes require a new source identity? | **VERIFIED** | Changes to any of the 8 manifest-listed executable files (version pins, seed, protocol, docstring, preregistration-hash logic, wrapper paths) (E2) |
| 14 | What is the minimum coherent remediation scope? | **VERIFIED (plan)** | Version/seed/protocol/prereghash binding + Gate/Registry wiring + provenance closure + wrapper paths; no statistical changes (E3 plan) |
| 15 | What owner decisions are needed before code changes? | **VERIFIED (docket)** | OD-A (authorize), OD-B (confirm starting source), OD-C (new identity if bytes change), OD-D (Gate/Registry authority), OD-E (critic appointment), OD-F (trust architecture scope) (Section 12) |
| 16 | What exact evidence must be frozen before critic review? | **VERIFIED** | Final source bytes + final manifest + complete dependency closure (all runtime dependencies represented and hashed) (Phase C, D1-D2 dependency) |
| 17 | What must be verified before Release Lock? | **VERIFIED** | Final source identity + required reviews (critic APPROVED) + Release Lock verified against frozen preregistration and final manifest (E1-E2) |
| 18 | What must be verified before Gate ALLOW? | **VERIFIED** | Complete §20 preflight (all 7 preconditions) + critic APPROVED + registered `AC-11-CI-COVERAGE` hypothesis + data_version/params match (E4-E5) |
| 19 | What exact conditions remain before Confirmatory A and B? | **VERIFIED** | Separate owner authorization for A and B; Gate ALLOW (E5); all §20 preconditions; seeds reserved/unused (555774268 A, 2026112704 B); no seed reuse (F1-F4) |
| 20 | Does the evidence support continuing toward original AC-11 PASS without changing frozen criteria? | **YES** | Gaps are governance/plumbing/seed-binding, not statistical rule changes; all frozen statistical elements already match v1.4.0; original objective intact |

---

## 16. Updated §16 and §20 status

### §16 conditions matrix

| # | Condition | Status | Evidence |
|---|---|---|---|
| 1 | CI coverage computed for HAC + bootstrap + wild-bootstrap on all size-valid DGPs | NOT SATISFIED | Confirmatory A/B not executed; blocked by Gate/governance |
| 2 | All three CI levels within MC CI of nominal for each passing method×DGP | NOT SATISFIED | No confirmatory results exist |
| 3 | Both Confirmatory A (555774268) and B (2026112704) computed | NOT SATISFIED | Seeds reserved, unused; execution blocked |
| 4 | Methods and parameters fixed BEFORE confirmatory | SATISFIED | Prereg §2 elements fixed; RC2 code pins v1.3.0 (version mismatch is BLK-02, not a criteria change) |
| 5 | SHA-256 fixed BEFORE confirmatory | SATISFIED | Prereg SHA `F79AFAF6…` recorded before confirmatory (VERIFIED) |
| 6 | Independent self-audit confirms implementation correctness | NOT SATISFIED | No self-audit artifact (BLK-07) |
| 7 | HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP | SCIENTIFICALLY UNCERTAIN | Depends on unexecuted confirmatory results; per-series vs pooled ambiguous (BLK-11) |
| 8 | Genuine failures documented as blockers with evidence | SATISFIED | Reading B documented (§4/§5); subsampling blocker (§5.2) |
| 9 | Reading B selection for AC-N12/AC-P10 recorded and honored | SATISFIED | Recorded (§4, §5.3, D3); honored prospectively (`DGP_SIZE_VALID_CI` excludes AC-N12/AC-P10) |

**§16 overall: 4 SATISFIED (#4, #5, #8, #9), 3 NOT SATISFIED (#1, #2, #3), 1 NOT SATISFIED (#6), 1 SCIENTIFICALLY UNCERTAIN (#7). PASS not achievable until #1, #2, #3, #6 resolved and #7 determined.**

### §20 preconditions matrix

| # | Precondition | Required | Status | Evidence |
|---|---|---|---|---|
| 1 | Research Status lifted from PAUSED | Yes | NOT DONE | Status = PAUSED |
| 2 | `autonomous_stop.txt` addressed per governance | Yes | NOT DONE | File = `STOP` (6 bytes) |
| 3 | `can_run_confirmatory = ALLOW` | Yes | NOT DONE | Gate returns BLOCK (no registry, no critic, wrong pins) |
| 4 | Independent critic signoff = APPROVED | Yes | PENDING | No critic appointed; no `AC-11-CI-COVERAGE` review |
| 5 | Preregistration v1.4.0-AC11 SHA-256 recorded | Yes | DONE | `F79AFAF6…` recorded (VERIFIED) |
| 6 | Canonical code RC2 designated | Yes | DONE (but version-mismatched) | D1 designates T1; RC2 built for v1.3.0-AC11 (BLK-02) |
| 7 | Seed allocation resolved (555774268 A / 2026112704 B) | Yes | DONE (prereg) / NOT in code | Seeds reserved per D6; RC2 code uses consumed `2026112703` (BLK-02) |

**§20 overall: 2 DONE (#5, #6 nominally), 3 NOT DONE (#1, #2, #3), 1 PENDING (#4). Gate cannot return ALLOW until all 7 are satisfied and BLK-02 resolved.**

**Current overall status: NO-GO.**

---

## 17. Evidence index with exact paths, SHA-256, Git blob SHAs, line/function locations

| # | Evidence | Path | SHA-256 / blob | What it confirms | Lines |
|---|---|---|---|---|---|
| E1 | Frozen preregistration v1.4.0-AC11 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_PREREGISTRATION_V1_4_0_AC11.md` | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` (VERIFIED) | §4 Reading B; §5 classifications; §16 conditions; §20 preconditions; §0 RC2 designation; §14 SHA fixation | §4 line 131; §5 line 147; §16 lines 285-309; §20 lines 362-372; §0 line 9 |
| E2 | Owner Decisions Log | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_OWNER_DECISIONS_LOG.md` | tracked, append-only | D1 RC2 designation; D6 seeds; D9 critic; D8 conditional authorization; governance summary | D1 lines 19-36; D6 lines 110-129; D9 lines 168-183; summary lines 186-201 |
| E3 | RC2 code manifest (T1 designated) | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\SHA256_MANIFEST.json` | `_manifest_hash = 28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` | RC2 8-file manifest; all 8 per-file digests | All lines |
| E4 | RC2 code manifest (T2 mirror) | `GITHUB_CLONE\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\SHA256_MANIFEST.json` | blob `0aefbcf6fc41d51870408435f7aff50a0d642714`; `_manifest_hash = 28913cf6…` | Same RC2 manifest content tracked in GITHUB_CLONE | All lines |
| E5 | Top-level source manifest | `GITHUB_CLONE\05_SEEDS_AND_MANIFESTS\AC11_SOURCE_MANIFEST_SHA256.json` | `_manifest_hash = e86c052e35cf85eba42896e3cf97ba4567f38a86622c7b89e8f7083784ceca2b` | 9-file manifest representing T3; distinct from RC2 manifest | All lines |
| E6 | Release Lock (RC3/RC4) | `GITHUB_CLONE\AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\release_lock_seed_provenance\AC11_RELEASE_LOCK.json` / RC3 / RC4 | not individually hashed | `code_version=v1.4.1-rc3`; `protocol=v1.4.1-RC3-DRAFT`; prereg `AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md`; `source_manifest.sha256=e86c052e…` (not RC2) | Lines 2-27 |
| E7 | T1 serial runner | `…-rc2-fixed\code\run_ac11_confirmatory.py` | raw `f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec` (= manifest) | `_GATE_MODULE_PATH` 81-84 → external Gate; `gate = ExperimentGate()` 1145 (no registry); `data_version="v1.3.0-AC11"` 1148; `protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md"` 1154; `critic_signoff=None, critic_id=None` 1156-1157; `confirm_A=2026112703` 126; `code_version`/`schema_version` 145-146; `DGP_SIZE_VALID_CI` 237-550; `compute_ci_coverage_for_dgp_method` 614-806; `main()` 1124-1214 | As noted |
| E8 | T1 parallel runner | `…-rc2-fixed\code\run_ac11_confirmatory_parallel.py` | raw `88e1d4f4ccff43dcd8bf5732b523b4df7626a799f4ed2c22aad21df8760ee9f0` (= manifest) | `source_content_hash_manifest()` 268-315 (6-7 sys.modules modules, raw bytes, no compare); `source_content_hash_preregistration()` 318-331 (v1.3.0 file); `source_content_hash_full()` 334-378; `confirm_A=2026112703` 153; `code_version`/`schema_version` 149-150; `build_compute_list` 1207-1228; `merge_results` 1242-1533; `main()` 1849-2208 | As noted |
| E9 | T1 common module | `…-rc2-fixed\code\ac11_runner_common.py` | raw `df4ca44cd03b13cdf6060959b3f0616971725ba29fa855f1e1edbb9716197da2` (= manifest) | `build_full_compute_list` 118-132; `validate_checkpoint_provenance` 180-261; `merge_blocker_decision` 273-312; `canonical_allowed` 319-336; `quality_validate_results` 367-465; `enforce_stop` 540-580; `source_content_hash_files` 617-631; NO `verify_runtime_provenance_against_manifest` | As noted |
| E10 | T1 dev tasks | `…-rc2-fixed\code\dev_tasks.py` | raw `0088ce796f4b4f25e054a6f2a92ee63cfa922b7aaa3405abde47ee3dd2e56a47` (= manifest) | `DEV_TASKS` 18 dev-only entries; `DEV_SEED=2026112701`; `DEV_EXPECTED_MANIFEST` | Lines 13-47 |
| E11 | T1 DGP registry | `…-rc2-fixed\code\dgp_ac.py` | raw `dd2aa58c279e5a5fb6c7f8c85f8513361a8f642c3d3b473340b47698d0644e82` (= manifest) | 12 negative + 10 positive DGPs; `_make_rng` mandatory seed; NEGATIVE_CONTROL_DGPS/POSITIVE_CONTROL_DGPS | Lines 38-399 |
| E12 | T1 HAC stats | `…-rc2-fixed\code\stats_ac.py` | raw `f04913420cf597217c52a53ecab2780c296d9304d3e9cdd827a0fcfb1ec1dace` (= manifest) | HAC methods; `newey_west_regression` (lag=4); `newey_west_regression_andrews`; `hac_prewhiten_regression`; `_safe_se_from_var`; KV fixed-b | Lines 123-393, 1269+ |
| E13 | T1 CI methods | `…-rc2-fixed\code\stats_ac_ci.py` | raw `c2840c370518109c43d58e69a2ac214d32c8469e58c9dbd9ae82c8c0e6c2436e` (= manifest) | `_coverage_from_ci` (covered/total, invalid non-covered); `_mc_ci_coverage` (fixed n_rep); `bootstrap_t_ci_from_t_samples` (studentized); all 6 studentized CI generators; `hac_ci_from_stats` | Lines 130-174, 177-203, 638-656, 707-737, 770-1406 |
| E14 | T1 wrapper | `…-rc2-fixed\code\run_main_wrapper.py` | raw `52d234be034c2b639c5cdf941f3e6058b0a6c2c5dc17aeb04e6b8d22872c8345` (= manifest) | Hardcodes external `AC11_CI_COVERAGE_STAGING\code` and `HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code` paths | Lines 3-4 |
| E15 | External Gate | `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` | `4126F6A68C89DAEFEA8BE8C5A107A4DA351CAB80098FCD64F7A3DE4C72F739CD` | `ExperimentGate.__init__(registry=None)`; check 1 "no registry configured"; check 3 critic APPROVED+critic_id match; check 7 protocol non-empty only | Lines 558-813 |
| E16 | External Registry | `D:\ft_userdata\research_platform\experiment_engine\hypothesis_registry.py` | `60D679092055BCD0774FCF8864139E76799022C2912917F6403FFF2CAE737979` | `REGISTRY_FIELDS` (28 fields); review schema `{"critic_id","verdict","comment","at"}`; `get_hypothesis`; `add_review`; `verify_immutability` | Lines 43-68, 129-501 |
| E17 | Registry data | `D:\ft_userdata\research_platform\experiment_engine\hypotheses.jsonl` | not hashed (external) | `AC-11-CI-COVERAGE` NOT present; only crypto-trading hypotheses, all EXPLORATORY, no APPROVED reviews | Primary read |
| E18 | Tracked Gate | `GITHUB_CLONE\02_SOURCE_CODE\gate\experiment_gate.py` | blob `7361ea9d5da197e2e112d01523f0f5faa3fed5d3`; SHA `D906F28B…` | Version-controlled, not on T1 load path | Section 7.1 |
| E19 | Tracked Registry | `GITHUB_CLONE\02_SOURCE_CODE\hypothesis_registry.py` | blob `899ce2ab95a6ad0e28f49d499d33a2e03eca07e`; SHA `77625706…` | Version-controlled, not wired; differs from external | Section 7.3 |
| E20 | Stop file | `D:\ft_userdata\user_data\autonomous_stop.txt` | `STOP` (6 bytes) | Unmodified; governance STOP | — |
| E21 | Prereghash record | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_PREREGISTRATION_SHA256.txt` | `F79AFAF6…` | Date fixed 2026-11-29; bound to RC2 manifest `28913cf6…` | — |
| E22 | Git state | `GITHUB_CLONE` | origin/main `fa67063670075f2a9a8bfd6f078a821241599fe9` (Stage 16); local main `dda4b9f51c8bf5fa6554c46f00eeedc59a79906d` (Stage 13), behind by 3 report-only commits | No source/governance/preregistration changes since Stage 16 | `git log`, `git status`, `git rev-parse` |
| E23 | Tests (not applicable to T1) | `GITHUB_CLONE\06_TESTS\test_manifest_gate.py`; `test_provenance.py` | — | Expect `preregistration_sha256`, `preregistration_version`, `multiplicity_method=="none"` (absent in T1); CODE_DIR mismatch; RC3 artifacts | Lines noted in Audit D |

---

## 18. Explicit read-only compliance statement

This Stage 17 audit was conducted strictly read-only. Confirmed:

1. No Confirmatory A or B executed; seeds `555774268` and `2026112704` NOT consumed, NOT generated, NOT spent.
2. Protected Holdout not opened; Phase G not accessed.
3. `autonomous_stop.txt` NOT modified (content `STOP`, 6 bytes).
4. No source code edited, created, or modified in `…-rc2-fixed\code\`, `02_SOURCE_CODE/`, `rc2_canonical_code/`, or any other code directory.
5. No Release Lock created, activated, or modified.
6. No Research Status changed; `can_run_confirmatory` not changed.
7. No `critic_signoff` or `critic_id` changed in any runner.
8. No manifest generated, regenerated, or modified.
9. No statistical methods, acceptance criteria, DGP inventory, seeds, or thresholds changed.
10. No owner decisions OD-A through OD-F made or adjudicated; no new owner decision created.
11. No confirmatory or development simulations executed.
12. No new code identity created.
13. Stage 8-16 reports NOT edited.
14. Frozen preregistration v1.4.0-AC11 NOT edited.
15. No critic review created; no critic appointed; no owner decision recorded.
16. This Stage 17 report is the only new artifact created.
17. Hash computation, Git history inspection, static dependency analysis, and source reading only — no code execution.
18. No Gate call made; no Registry record read for modification (read-only inspection of `hypotheses.jsonl` only).

**After this report is complete and its publication independently verified, STOP. Do not start Stage 18. Do not implement remediation. Do not change T1, T2, T3, Gate, Registry, manifests, tests, Release Lock, preregistration, governance, or seeds. Do not run simulations or confirmatory calculations. Do not make owner decisions.**

*End of Stage 17 report. Original AC-11 PASS under frozen v1.4.0-AC11 remains the objective. No PASS manufactured; no acceptance criteria altered.*
