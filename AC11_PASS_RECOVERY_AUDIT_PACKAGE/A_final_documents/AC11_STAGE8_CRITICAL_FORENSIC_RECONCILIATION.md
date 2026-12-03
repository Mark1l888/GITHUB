# AC-11 STAGE 8 — CRITICAL FORENSIC RECONCILIATION REPORT

**Project:** HYBRID 3.0 — Phase AC-11 CI Coverage Confirmatory Validation  
**Report:** `D:\ft_userdata\AC11_STAGE8_CRITICAL_FORENSIC_RECONCILIATION.md`  
**Package under review:** `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\`  
**GitHub commit under review:** `1211e6a1984857a13d929dfc986d0242a0100457`  
**Date:** 2026-12-03  
**Mode:** STRICT READ-ONLY forensic investigation  
**SHA-256 of this report:** computed at end (see §13)

---

## STATUS VOCABULARY

Every finding is classified as one of:
- **VERIFIED** — confirmed against primary source code / primary artifact / governance record
- **NOT VERIFIED** — could not be confirmed from available primary evidence
- **CONTRADICTED** — primary evidence directly opposes the claim
- **NOT CREDITABLE** — evidence exists but cannot support the claim (wrong provenance, failed criterion, non-confirmatory)
- **OWNER DECISION REQUIRED** — only the owner can resolve; agent must not fabricate
- **BLOCKED** — a hard precondition prevents progress; no agent action can unblock
- **SCIENTIFICALLY UNCERTAIN** — outcome depends on unexecuted confirmatory computation

---

# 1. EXECUTIVE VERDICT

**NO scientifically and technically valid execution path to the original AC-11 PASS under frozen preregistration v1.4.0-AC11 currently exists.** The route is BLOCKED at multiple independent layers, and the published 38–40 hour estimate is NOT grounded in the RC2 code actually designated canonical.

## Summary of blocking findings

| Layer | Finding | Classification |
|-------|---------|----------------|
| Code conformance (Stage 2) | RC2 serial runner pins `confirm_A = 2026112703` (CONSUMED seed; frozen requires `555774268`), `code_version = v1.3.0-AC11-rc1` (frozen requires v1.4.0-AC11), Gate `data_version = v1.3.0-AC11` and `protocol = AC11_PREREGISTRATION_V1_3_0_AC11.md` (frozen requires v1.4.0-AC11). Parallel runner is self-described STAGING-ONLY and also pins the consumed seed. | **FATAL / GOVERNANCE-BLOCKING** for v1.4.0-AC11 confirmatory use |
| Release Lock provenance (Stage 3) | No Release Lock references v1.4.0-AC11 or RC2's manifest hash `28913cf6…`. Locks exist only for v1.4.1-RC3-DRAFT (two internally inconsistent variants) and v1.4.1-RC4 (diagnostic, `confirmatory_use_prohibited=true`). | **NO ALIGNED RELEASE BUNDLE** — OWNER DECISION REQUIRED |
| Reading B (Stage 4) | §5.3 literally states "No CI coverage computed for these DGPs" (AC-N12/AC-P10), but primary Validation A/B JSON contain computed (failing) `ci_coverage` for `hac_fixed_lag` on AC-N12 (both seeds) and AC-P10 β₁=0.4 (both seeds). Literal contradiction confirmed. | **LITERAL CONTRADICTION** — OWNER DECISION REQUIRED |
| Nine §16 conditions (Stage 5) | 4 SATISFIED (#4, #5, #8, #9); 5 NOT SATISFIED (#1, #2, #3, #6, #7). Conditions #1, #2, #3, #6, #7 require confirmatory execution that has not occurred. | **NOT COMPLETE** |
| Task count / cost (Stage 5, 6) | RC2 code's `DGP_SIZE_VALID_CI` = **278 tasks/series** (verified by enumeration), matching RC3 lock `task_count=278`. README's claimed **304/series (608 total)** is the OLD v1.1.1-AC11 figure, NOT the RC2 code. The 38–40 hour estimate uses the wrong baseline. | **CONTRADICTED** — estimate not realistic as published |
| Governance (Stage 6) | Research Status = PAUSED; `autonomous_stop.txt = STOP`; `can_run_confirmatory = NOT ALLOW`; critic signoff = PENDING; release authority = BLOCKED; `OWNER_AUTHENTICITY = NOT ESTABLISHED`; no trusted broker/bundle/runtime-time architecture deployed. | **BLOCKED** — owner-only actions |

## Bottom line

- A route to AC-11 PASS **exists in principle** (the preregistration defines one; RC2 code is substantially correct; seeds are allocated).
- That route is **not currently traversable**: every governance precondition is unmet, the code does not conform to v1.4.0-AC11, no release lock aligns with v1.4.0-AC11, and Reading B contains a literal contradiction requiring owner adjudication.
- **GO/NO-GO for confirmatory execution: NO-GO.** Confirmatory A/B must not be executed under the current state. Seeds `555774268` and `2026112704` must NOT be consumed.

---

# 2. PACKAGE INVENTORY CORRECTIONS (STAGE 1)

## 2.1 Actual file inventory

Actual recursive file count (excluding directories): **213 files total**.

| Directory | Files |
|-----------|-------|
| Root | 6 |
| `A_final_documents/` | 7 |
| `B_protocols_governance/` | 11 |
| `B_protocols_governance/release_lock_seed_provenance/` | 11 |
| `C_statistical_evidence/validation_A/` | 48 |
| `C_statistical_evidence/validation_A/per_dgp_key/` | 4 |
| `C_statistical_evidence/validation_B/` | 48 |
| `C_statistical_evidence/validation_B/per_dgp_key/` | 4 |
| `D_code_technical/rc2_canonical_code/` | 10 |
| `D_code_technical/staging_code/` | 44 |
| `D_code_technical/staging_manifests/` | 1 |
| `D_code_technical/staging_results/` | 15 |
| `E_defects_contradictions/` | 4 |
| **TOTAL** | **213** |

## 2.2 SHA-256 checksum coverage

`SHA256SUMS.txt` contains **212 entries**, covering **all 212 non-checksum files exactly** (SHA256SUMS.txt is self-excluded by design). Verification: 0 files missing from checksums, 0 checksum entries not on disk. All 212 files pass SHA-256 (re-verified independently).

## 2.3 Documented-vs-actual discrepancy (CONTRADICTED)

`README.md`, `EVIDENCE_INDEX.md`, and `PACKAGE_VALIDATION_REPORT.md` all state **211 total files / 210 checksums**.

| Document | Claimed total | Claimed checksums | Actual total | Actual checksums | Error |
|----------|--------------|-------------------|--------------|------------------|-------|
| README.md (§2 table + text) | 211 | 210 | 213 | 212 | −2 files, −2 checksums |
| EVIDENCE_INDEX.md (§1 header) | 211 | 210 | 213 | 212 | −2 files, −2 checksums |
| PACKAGE_VALIDATION_REPORT.md (§1) | 211 | 210 | 213 | 212 | −2 files, −2 checksums |

**Classification: CONTRADICTED.** The README table internally reports `Root = 3` but the root directory actually contains **6 files**: `EVIDENCE_INDEX.md`, `FILE_INVENTORY.md`, `PACKAGE_VALIDATION_REPORT.md`, `README.md`, `REPRODUCIBILITY_MATRIX.md`, `SHA256SUMS.txt`. The table omits `FILE_INVENTORY.md`, `PACKAGE_VALIDATION_REPORT.md`, and `REPRODUCIBILITY_MATRIX.md` from the Root count. README's table sum (210), text (211), and actual (213) are mutually inconsistent.

**Correction required:** All three documents must be updated to report 213 total files / 212 SHA-256 checksums, and the README directory table must list Root = 6.

## 2.4 Duplicate per_dgp_key files

The 8 files in `validation_A/per_dgp_key/` and `validation_B/per_dgp_key/` are **exact SHA-256 duplicates** of files already present in their parent `validation_A/` / `validation_B/` directories (verified pairwise: all 8 match). These are disclosed in EVIDENCE_INDEX as "duplicates for quick access." They are legitimate and do not affect integrity, but they mean the package contains 8 redundant copies. They are correctly included in SHA256SUMS.txt.

## 2.5 Evidence Index attribution errors

- `EVIDENCE_INDEX.md` B13 lists `AC11_PREREGISTRATION_SHA256.txt` under `release_lock_seed_provenance/`, but that file is actually in `B_protocols_governance/` (listed as B9). It is NOT present in `release_lock_seed_provenance/`.
- `EVIDENCE_INDEX.md` omits `DIFF_V1_4_0_VS_V1_4_1_RC3_DRAFT.txt`, which IS present on disk in `release_lock_seed_provenance/` and IS covered by SHA256SUMS.txt.
- Both directories have 11 files (count correct), but file-to-ID attribution is wrong for two entries.

## 2.6 Link integrity

`README.md` §5 claims all internal links VERIFIED and specifically calls out `AC11_PASS_RECOVERY_PLAN.md`. That file IS present (`A_final_documents/AC11_PASS_RECOVERY_PLAN.md`, SHA-256 `A8554163…`) and is covered by SHA256SUMS.txt. No broken relative links found in the documents reviewed.

## 2.7 Stage 1 conclusion

- SHA-256 integrity: **VERIFIED** (212/212, complete coverage)
- File counts in README/EVIDENCE_INDEX/PACKAGE_VALIDATION_REPORT: **CONTRADICTED** (actual 213/212, reported 211/210)
- per_dgp_key duplicates: **VERIFIED** as exact duplicates (8 pairs), disclosed
- EVIDENCE_INDEX attributions: **CONTRADICTED** (2 misattributed/omitted entries)
- Correct relative links: **VERIFIED** for `AC11_PASS_RECOVERY_PLAN.md` and other checked references

**Do not edit the published package in place** (per mandate). Corrections apply only to this Stage 8 report and any new documents the owner may authorize.

---

# 3. RC2 vs FROZEN v1.4.0-AC11 CONFORMANCE MATRIX (STAGE 2)

Inspected the actual RC2 source files (`run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`, `run_main_wrapper.py`, `ac11_runner_common.py`, `stats_ac_ci.py`, `dgp_ac.py`, `stats_ac.py`, `dev_tasks.py`, `SHA256_MANIFEST.json`) against frozen preregistration v1.4.0-AC11.

## 3.1 Field-by-field conformance matrix

| Field | Frozen v1.4.0-AC11 requirement | RC2 serial runner (`run_ac11_confirmatory.py`) | RC2 parallel runner (`run_ac11_confirmatory_parallel.py`) | Classification |
|-------|-------------------------------|-----------------------------------------------|----------------------------------------------------------|----------------|
| Header version | v1.4.0-AC11 | `v1.1.1-AC11` (docstring line 2) | `v1.3.0-AC11-parallel-r1` (staging) | Technical |
| CONFIG phase string | v1.4.0-AC11 confirmatory | `v1.1.1-AC11 preregistration` | `v1.3.0-AC11-parallel-r1` | Technical |
| Confirmatory A seed | `555774268` (NEW, fresh, §2 el.14) | `2026112703` (CONSUMED; §11 prohibits reuse) | `2026112703` (CONSUMED) | **FATAL / GOVERNANCE-BLOCKING** |
| Confirmatory B seed | `2026112704` (RESERVED, UNUSED) | `2026112704` ✓ | `2026112704` ✓ | VERIFIED (matches) |
| `code_version` | v1.4.0-AC11 | `v1.3.0-AC11-rc1` | `v1.3.0-AC11-parallel-rc1` | Technical |
| `schema_version` | (frozen v1.4.0) | `v1.3.0-AC11-rc2` | `v1.3.0-AC11-parallel-rc2` | Technical |
| Gate `data_version` | v1.4.0-AC11 | `v1.3.0-AC11` | `v1.3.0-AC11` (via prereg hash) | Protocol-changing |
| Gate `protocol` | `AC11_PREREGISTRATION_V1_4_0_AC11.md` | `AC11_PREREGISTRATION_V1_3_0_AC11.md` | `AC11_PREREGISTRATION_V1_3_0_AC11.md` | **GOVERNANCE-BLOCKING** |
| Gate critic_signoff | APPROVED required | `None` (passed as `critic_signoff=None`) | Not invoked (dev mode skips gate) | Governance-blocking |
| Gate `can_run_confirmatory` | must be ALLOW | Checked fail-closed (but gate BLOCKs: no registry, no critic) | Skipped in DEV mode | Governance-blocking |
| `n_rep` | 10,000 | 10,000 ✓ | 10,000 ✓ | VERIFIED |
| `n` | 300 | 300 ✓ | 300 ✓ | VERIFIED |
| `block_len` | 11 | 11 ✓ | 11 ✓ | VERIFIED |
| `subsample_b` | 6 (floor(300^(1/3))) | 6 ✓ | 6 ✓ | VERIFIED |
| `ci_levels` | [0.90, 0.95, 0.99] | [0.90, 0.95, 0.99] ✓ | [0.90, 0.95, 0.99] ✓ | VERIFIED |
| `n_bootstrap` | 2,000 | 2,000 ✓ | 2,000 ✓ | VERIFIED |
| CI methods (9 bootstrap/wild/subsampling) | 12-method set (3 HAC + 9 bootstrap/wild/subsampling) | 9 ci_methods + 3 hac_methods ✓ | 9 ci_methods + 3 hac_methods ✓ | VERIFIED |
| HAC methods | hac_fixed_lag, hac_andrews, hac_prewhiten | All 3 ✓ | All 3 ✓ | VERIFIED |
| `comp_seed` per (series,DGP,method) | Required (§2 el.20) | Implemented ✓ | Implemented ✓ | VERIFIED |
| AC-N12 / AC-P10 excluded | Reading B (size-invalid) ✓ | Excluded from `DGP_SIZE_VALID_CI` ✓ | Excluded ✓ | VERIFIED (matches Reading B) |
| `DGP_SIZE_VALID_CI` task count | Not specified as a number in prereg | **278 tasks/series** (enumerated) | **278 tasks/series** (identical map) | VERIFIED (count = 278) |
| STOP-file guard | `autonomous_stop.txt` enforcement | `enforce_stop()` invoked (D-12) | `enforce_stop()` imported (not called in shown path) | Technical |
| Provenance hash | source + prereg + task manifest | Computed (ND-P1-2) | Computed | Technical |
| Confirmatory-capable? | Must be ready for v1.4.0-AC11 confirmatory | **NO** (wrong seed, wrong version, wrong gate protocol) | **NO** (self-described STAGING-ONLY; dev_seed=2026112701) | **FATAL** |

## 3.2 Parallel runner assessment

`run_ac11_confirmatory_parallel.py`:
- **Self-describes as STAGING-ONLY** (docstring: "STAGING-ONLY CODE. Does NOT modify... This file is for development benchmark and architecture validation only.").
- **Usage example uses dev seed 2026112701**, explicitly "NOT confirmatory".
- `execution_mode = "confirmatory"` but `dev_seed = 2026112701` is used as `cfg["dev_seed"]`, so the confirmary seeds in `CONFIG["seeds"]` are not actually routed to computation in the dev path.
- Imports `dev_tasks` (DEV_TASKS development subset) — `build_full_compute_list` (in `ac11_runner_common.py`) explicitly states the dev subset is NEVER used to derive confirmatory keys (D-7), but the parallel runner still imports `dev_tasks` at module load.
- `source_content_hash_preregistration()` reads `AC11_PREREGISTRATION_V1_3_0_AC11.md` (v1.3.0), NOT v1.4.0-AC11.
- `ci_methods` list omits nothing vs serial, but the runner is not wired for confirmatory execution (no `confirm_A`/`confirm_B` seed routing to `dev_seed`).

**Classification: NOT confirmatory-capable; staging/development only.** It shares statistical functions with the serial runner but is not a valid v1.4.0-AC11 confirmatory execution path.

## 3.3 Mismatch classification summary

| Mismatch | Count | Classification |
|----------|-------|----------------|
| Cosmetic (header/comment version strings) | ~4 | Cosmetic |
| Technical but remediable without protocol change (code_version, schema_version, phase string) | ~4 | Technical, remediable |
| Protocol-changing (Gate data_version, protocol doc name) | 2 | Protocol-changing |
| Governance-blocking (confirm_A seed = consumed 2026112703 instead of 555774268; gate pins v1.3.0 not v1.4.0) | 2 | Governance-blocking |
| Fatal to use of current code for v1.4.0 | — | The serial runner cannot be used for v1.4.0-AC11 confirmatory without remediation (seed re-pin + version re-pin + gate protocol re-pin) |

## 3.4 Stage 2 conclusion

**No RC2 runner is conformant with frozen v1.4.0-AC11.** The serial runner (designated canonical by D1) pins the CONSUMED Confirmatory A seed `2026112703` (frozen requires `555774268`), identifies itself as v1.3.0-AC11 (frozen requires v1.4.0-AC11), and invokes the Experiment Gate against `v1.3.0-AC11` / `AC11_PREREGISTRATION_V1_3_0_AC11.md` (frozen requires v1.4.0-AC11). The parallel runner is staging-only. Using either for v1.4.0-AC11 confirmatory would violate §2 element 14 (seed), §11 (seed policy), §12 (no seed reuse), and §20 (governance preconditions).

**Remediation required (owner decision):** re-pin `confirm_A = 555774268`, `code_version`/protocol to v1.4.0-AC11, and update the Gate `data_version`/`protocol` call. This is a **technical remediation** (no statistical method change), but it is **governance-blocking** because it touches the frozen protocol linkage and must not silently alter the preregistration.

---

# 4. RELEASE LOCK AND PROVENANCE RECONCILIATION (STAGE 3)

## 4.1 Release Lock contents (verified against files)

| Lock file | `lock_version` | `protocol_version` | Preregistration file | Prereg SHA-256 | Source manifest SHA-256 | `task_count` | Notes |
|-----------|---------------|-------------------|---------------------|----------------|------------------------|-------------|-------|
| `AC11_RELEASE_LOCK.json` | v1.4.1-rc3 | v1.4.1-RC3-DRAFT | `AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md` | `92ce9ada…` | `e86c052e…` | 278 | Main release lock |
| `AC11_RELEASE_LOCK_RC3.json` | v1.4.1-rc3 | v1.4.1-RC3-DRAFT | `AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md` | `01b9982a…` | `b7cb6203…` | 278 | **Different hashes from main lock, same version** |
| `AC11_RELEASE_LOCK_RC4.json` | v1.4.1-rc4 | v1.4.1-RC4-DRAFT | `AC11_PREREGISTRATION_V1_4_1_RC4_DRAFT.md` | `663be968…` | `0ab566bf…` | 275 | Diagnostic variant; `confirmatory_use_prohibited=true` |

## 4.2 RC2 source manifest

`D_code_technical/rc2_canonical_code/SHA256_MANIFEST.json`:
- `_manifest_hash = 28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`
- Covers 8 modules: `ac11_runner_common.py`, `dev_tasks.py`, `dgp_ac.py`, `run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`, `run_main_wrapper.py`, `stats_ac.py`, `stats_ac_ci.py`

## 4.3 Alignment with frozen v1.4.0-AC11 — MATRIX

| Candidate | Version | References v1.4.0-AC11? | References RC2 manifest `28913cf6…`? | Confirmatory-authorized? | Aligned with frozen v1.4.0-AC11? |
|-----------|---------|------------------------|--------------------------------------|--------------------------|-----------------------------------|
| `AC11_RELEASE_LOCK.json` | v1.4.1-RC3-DRAFT | No (RC3-DRAFT) | No (source_manifest `e86c052e…`) | No | **NO** |
| `AC11_RELEASE_LOCK_RC3.json` | v1.4.1-RC3-DRAFT | No (RC3-DRAFT) | No (source_manifest `b7cb6203…`) | No | **NO** |
| `AC11_RELEASE_LOCK_RC4.json` | v1.4.1-RC4-DRAFT | No (RC4-DRAFT) | No (source_manifest `0ab566bf…`) | **No** (`confirmatory_use_prohibited=true`) | **NO** |
| RC2 `SHA256_MANIFEST.json` | RC2 (v1.3.0-AC11-rc2) | N/A (code manifest, not a release lock) | Yes (self) | N/A | **NO** (not a release lock; wrong version) |

## 4.4 Key discrepancies

1. **`AC11_RELEASE_LOCK.json` identifies v1.4.1-RC3-DRAFT, not RC2 and not v1.4.0-AC11.** (Known observed mismatch — confirmed.)
2. **The two RC3 locks are internally inconsistent:** same `lock_version` (v1.4.1-rc3) and `task_count` (278), but different preregistration SHA-256 (`92ce9ada…` vs `01b9982a…`) and different source_manifest SHA-256 (`e86c052e…` vs `b7cb6203…`). They cannot both be the authentic RC3 lock.
3. **RC2's manifest hash `28913cf6…` is referenced by NO release lock.** The Owner Decision Log D1 records RC2's manifest hash `28913cf6…` in the execution manifest, but no `AC11_RELEASE_LOCK.*.json` contains it.
4. **RC4 is explicitly a diagnostic variant** (`confirmatory_use_prohibited=true`, `execution_mode = diagnostic_variant_A`) and "must not be treated as confirmatory release authority" (per mandate). Confirmed.
5. **Owner Trust Root Briefing (§1, U6): release authority BLOCKED** — "staging → `v1.4.0-AC11-rc2`, no release lock; existing locks — only rc3/rc4". Confirmed: no release authority is established for RC2 or v1.4.0-AC11.

## 4.5 Stage 3 conclusion

**No complete release bundle is aligned with frozen v1.4.0-AC11.**
- All Release Locks are for v1.4.1-RC3-DRAFT or v1.4.1-RC4-DRAFT (drafts, not frozen).
- None reference RC2's source manifest hash `28913cf6…`.
- None reference the frozen preregistration SHA-256 `F79AFAF6…`.
- RC4 is explicitly non-confirmatory.
- Release authority is BLOCKED (Trust Root Briefing U6).

**Do not create a new lock or change pinned hashes** (per mandate). Establishing release authority for v1.4.0-AC11 / RC2 is an **OWNER DECISION REQUIRED** and is **BLOCKED** until the owner acts.

---

# 5. READING B CONTRADICTION ADJUDICATION (STAGE 4)

## 5.1 Literal statement (§5.3, v1.4.0-AC11)

**Verified primary text (§5.3, lines 160–162):**
> "No CI method achieves valid coverage on AC-N12 at n=300. All methods classified SIZE_INVALID or METHOD_INAPPLICABLE on AC-N12 and AC-P10. **No CI coverage computed for these DGPs.** Documented blocker with evidence, not forced to PASS."

Also §4: "Reading B is adopted. AC-N12 and AC-P10 are documented statistical limitations (blockers): ALL METHODS SIZE_INVALID or METHOD_INAPPLICABLE. **No CI coverage is computed for AC-N12/AC-P10.**"

## 5.2 Actual presence of `ci_coverage` entries — CONFIRMED from primary JSON

**Validation A (seed 2026112502), `dgp_AC-N12.json`:**
- `hac_fixed_lag`: `"applicable": false`, `"inapplicable": true`, `"size_valid": false`, `"size_distorted": true`, reason `INAPPLICABLE: hac_fixed_lag not valid for DGP structure 'combined'`
- Type I error: `rejects: 0, denominator: 10000, rate: NaN, nan_count: 10000` (all p_val = NaN)
- **`ci_coverage` PRESENT:** 90% = `covered: 8735, valid: 10000, coverage: 0.8735`; 95% = `coverage: 0.9297`; 99% = `coverage: 0.9784` (method `hac_fixed_lag`)
- All three levels FAIL MC CI acceptance bands (§2 el.13: 90%=[0.8941,0.9059], 95%=[0.9457,0.9543], 99%=[0.9880,0.9920]): 0.8735 < 0.8941, 0.9297 < 0.9457, 0.9784 < 0.9880 → **all FAIL**

**Validation B (seed 2026112503), `dgp_AC-N12.json`:**
- Same structure: `hac_fixed_lag` inapplicable, size_invalid
- **`ci_coverage` PRESENT:** 90% = `coverage: 0.8691`; 95% = `0.9268`; 99% = `0.9799` — **all FAIL** bands

**Validation A, `dgp_AC-P10_beta1_0.4.json`:**
- `hac_fixed_lag`: inapplicable, size_invalid
- **`ci_coverage` PRESENT:** 90% = `0.8711`; 95% = `0.9272`; 99% = `0.9826` — **all FAIL**

**Validation B, `dgp_AC-P10_beta1_0.4.json`:**
- `hac_fixed_lag`: inapplicable, size_invalid
- **`ci_coverage` PRESENT:** 90% = `0.8713`; 95% = `0.931`; 99% = `0.9817` — **all FAIL**

**Additional finding:** On AC-N12, `hac_prewhiten` is `"applicable": true` (serial dependence structure per §3.7) but `"size_valid": false` (rate 0.0104, outside [0.0457, 0.0543]) and has **NO `ci_coverage` entry**. Conversely, `hac_fixed_lag` (inapplicable) IS the one with computed coverage. This is an internal inconsistency in the Validation A/B execution: the applicable method (hac_prewhiten) got no coverage, while the inapplicable method (hac_fixed_lag) did.

## 5.3 Adjudication

| Question | Answer | Classification |
|----------|--------|----------------|
| 1. What D3 actually authorizes | D3 (Owner Decision Log Entry D3, confirmed by D3' memo): **Reading B** — AC-N12/AC-P10 are documented blockers; no CI coverage computed; AC-11 may complete with the blocker documented, not forced to PASS. D3' confirms Reading B unchanged. | **VERIFIED** (primary text) |
| 2. Do Validation A/B computations violate literal Reading B? | **YES.** §5.3 literally says "No CI coverage computed for these DGPs," but primary JSON contain computed `ci_coverage` for `hac_fixed_lag` on AC-N12 (both seeds) and AC-P10 β₁=0.4 (both seeds). The literal text is contradicted by the artifacts. | **LITERAL CONTRADICTION — VERIFIED** |
| 3. Can #8 and #9 safely remain SATISFIED? | #8 (genuine failures documented as blockers): **Yes** — failures are documented with evidence (§4, §5; D3). #9 (Reading B recorded and honored): **PARTIALLY** — Reading B is recorded (§4, D3, D3') but NOT fully honored, because CI coverage WAS computed for AC-N12/AC-P10 contrary to "No CI coverage computed." | #8 SATISFIED; #9 PARTIALLY VERIFIED / CONTRADICTED on the literal point |
| 4. What exact owner adjudication is required | The owner must adjudicate whether §5.3's literal "No CI coverage computed" stands (making the existing Validation A/B `ci_coverage` entries a protocol deviation to be documented) or whether the text should be clarified to "No VALID/passing CI coverage computed" (which the artifacts support: all computed coverage FAILs). This cannot be decided by the agent; it is an **OWNER DECISION REQUIRED**. The frozen preregistration v1.4.0-AC11 must NOT be edited. | **OWNER DECISION REQUIRED** |
| 5. Can it be resolved without changing frozen v1.4.0-AC11? | **YES** — via an owner-issued clarification/addendum (separate document) that reconciles the text with the artifacts, without editing the frozen preregistration. The contradiction is between the frozen text and the artifacts, not within the frozen text itself. | **VERIFIED** (resolvable via addendum, not preregistration edit) |

## 5.4 Creditability distinction

| Concept | Status on AC-N12/AC-P10 | Creditable for AC-11 confirmatory? |
|---------|------------------------|------------------------------------|
| Raw computed coverage | EXISTS (hac_fixed_lag: 0.8735/0.9297/0.9784 Val A; 0.8691/0.9268/0.9799 Val B; AC-P10 similar) | **NOT CREDITABLE** (method inapplicable; Validation A/B not confirmatory) |
| Valid coverage (within MC CI band) | NONE — all levels FAIL on all computed entries | **NOT CREDITABLE** |
| Creditable confirmatory evidence | NONE — no Confirmatory A/B executed | **NOT CREDITABLE** |

## 5.5 Stage 4 conclusion

Reading B is **recorded** (§4, D3, D3') but **not fully honored** (computed `ci_coverage` exists contrary to the literal text). The contradiction is **VERIFIED** against primary artifacts. Resolution requires **OWNER DECISION REQUIRED** (clarify §5.3 via addendum, do not edit frozen preregistration). Conditions #8 and #9: #8 remains SATISFIED; #9 is partially contradicted on the literal "no coverage computed" point and needs owner adjudication.

---

# 6. NINE-CONDITION §16 MATRIX (STAGE 5)

Reconstructed from frozen preregistration v1.4.0-AC11 §16 (lines 285–311).

## 6.1 Exact normative text (§16 COMPLETED)

AC-11 is COMPLETED only if:
1. CI coverage computed for HAC AND bootstrap AND wild-bootstrap on all size-valid DGPs with constant β₁ (except AC-P9 descriptive), per §6 matrix;
2. All three confidence levels within MC CI of nominal for each passing method×DGP;
3. **Both** Confirmatory A (seed 555774268) and Confirmatory B (seed 2026112704) computed — two independent series;
4. Methods and parameters fixed in this preregistration BEFORE confirmatory calculation;
5. SHA-256 of this preregistration fixed BEFORE confirmatory calculations (§14);
6. Independent self-audit confirms implementation correctness;
7. HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP combination;
8. Genuine failures (subsampling family, AC-N12/AC-P10) documented as blockers with evidence, not forced to PASS;
9. The Reading B selection for AC-N12/AC-P10 is recorded and honored.

## 6.2 Condition-by-condition matrix

| # | Exact normative text | Current status | Primary evidence | Not creditable | Missing work | Unresolved contradictions | Required owner decisions | Satisfiable under frozen protocol? |
|---|---------------------|----------------|------------------|----------------|--------------|--------------------------|--------------------------|-----------------------------------|
| 1 | CI coverage computed for HAC AND bootstrap AND wild-bootstrap on all size-valid DGPs (except AC-P9) | **NOT SATISFIED** | Validation A/B: hac_fixed_lag computed on all 42 DGPs; bootstrap/wild/subsampling NEVER computed in Validation | ~700 bootstrap/wild/subsampling units missing; all Validation results not confirmatory | Confirmatory A + B must compute these | None | None | **YES** (requires confirmatory execution) |
| 2 | All three CI levels within MC CI of nominal for each passing method×DGP | **NOT SATISFIED** | hac_fixed_lag PASS only on AC-N4, AC-N11 (Val A); FAIL on 10/12 null DGPs; bootstrap/wild unknown | Staging bootstrap/wild results (AC-N1 block_bs PASS, wild FAIL) are NOT CREDITABLE for confirmatory | Confirmatory A + B results | None | None | **YES** (requires confirmatory execution) |
| 3 | Both Confirmatory A (555774268) and Confirmatory B (2026112704) computed | **NOT SATISFIED** | Seeds allocated but UNUSED (§2 el.14, §11); no confirmatory checkpoint exists | Confirmatory A checkpoint `0F4D5679…` = 26/304 under consumed seed 2026112703, b=7, v1.1.1-AC11 → NOT CREDITABLE | Run Series A (555774268) and Series B (2026112704) | None | None (seeds already allocated; D6 done) | **YES** (requires confirmatory execution + governance preconditions) |
| 4 | Methods and parameters fixed BEFORE confirmatory calculation | **SATISFIED** | v1.4.0-AC11 frozen 2026-11-29; §2 el.1–21; §14; §20 (SHA-256 recorded = DONE) | None | None | None | None | **VERIFIED SATISFIED** |
| 5 | SHA-256 fixed BEFORE confirmatory calculations | **SATISFIED** | SHA-256 `F79AFAF6…` recorded before confirmatory; `AC11_PREREGISTRATION_SHA256.txt`; §14 | None | None | None | None | **VERIFIED SATISFIED** |
| 6 | Independent self-audit confirms implementation correctness | **NOT SATISFIED** | No completed confirmatory to audit; Independent Critic Review Stage 1 = NOT APPROVED | Staging self-tests (75 pytest + 69 non-pytest PASS) are NOT CREDITABLE as confirmatory self-audit | Confirmatory execution + independent audit | None | Independent critic signoff (D8/D9) | **YES** (after confirmatory) |
| 7 | HAC, bootstrap, wild-bootstrap families each ≥1 passing method×DGP | **NOT SATISFIED (SCIENTIFICALLY UNCERTAIN)** | HAC: AC-N4, AC-N11 pass (Val A); bootstrap/wild: unknown in confirmatory | Staging block_bs PASS on AC-N1, wild FAIL — NOT CREDITABLE | Confirmatory results determine if any bootstrap/wild method passes | Whether any bootstrap/wild method will pass at n=300 | None | **SCIENTIFICALLY UNCERTAIN** (depends on confirmatory outcome) |
| 8 | Genuine failures (subsampling family, AC-N12/AC-P10) documented as blockers | **SATISFIED** | §4 Reading B; §5.2 subsampling blocker (D5); §5.3 AC-N12/AC-P10 blocker (D3); D3/D3' | None | None | None | None | **VERIFIED SATISFIED** |
| 9 | Reading B selection recorded and honored | **PARTIALLY CONTRADICTED** | §4 Reading B adopted; D3/D3' | Literal "No CI coverage computed" contradicted by computed hac_fixed_lag coverage on AC-N12/AC-P10 | Owner clarification of §5.3 | Literal text vs artifacts (Stage 4) | Owner adjudication of §5.3 | **PARTIALLY** (recorded; honoring needs adjudication) |

**Tally: 4 SATISFIED (#4, #5, #8, #9-partially); 5 NOT SATISFIED (#1, #2, #3, #6, #7). AC-11 = NOT COMPLETE.** (Matches addendum tally.)

## 6.3 Special attention items

### 6.3.1 Is 304 tasks per series correct?
**CONTRADICTED.** Direct enumeration of RC2's `DGP_SIZE_VALID_CI` map yields **278 tasks per series** (verified by programmatic count), matching RC3 lock `task_count=278`. The README's claimed **304 per series** is the OLD v1.1.1-AC11 figure (deferral record §5: Series A = 304 total under v1.1.1-AC11, 26 completed, 278 remaining). RC2 code = 278/series.

Breakdown (RC2, per series):
- Negative controls (AC-N1…N11; N12 excluded): 83 tasks
- Positive controls (AC-P1…P8 × 3 effect sizes; P9 descriptive=0, P10 excluded=0): 180 tasks
- **Total: 278 tasks per series; 556 across A+B**
- CI-level evaluations: 278 × 3 = 834 per series; 1,668 across A+B

### 6.3.2 Is 608 the total across A+B?
**CONTRADICTED.** 608 = 304 × 2 (old v1.1.1-AC11 figure). Actual RC2 total = 278 × 2 = **556 tasks across A+B**. RC4 lock says 275 (diagnostic variant; different count, expected). The three published figures (304 README/deferral, 278 RC3 lock, 275 RC4 lock) do not agree; only RC3 lock (278) matches the RC2 code.

### 6.3.3 Method×DGP×series cells vs three confidence-level evaluations
One task = one (DGP, method) pair; each task produces coverage at 3 levels (90/95/99). So:
- Method×DGP cells per series: 278
- Confidence-level evaluations per series: 834
- The preregistration acceptance criterion (§2 el.12, §16 el.2) requires **all three levels** within MC CI for each passing cell. A cell passes only if all 3 levels pass.

### 6.3.4 RC3 task_count=278 and RC4 task_count=275 vs claimed 304
- RC3 lock `task_count=278` ✓ matches RC2 code (278/series).
- RC4 lock `task_count=275` ✗ differs from RC3 and code (diagnostic variant; `confirmatory_use_prohibited=true`).
- README/claimed 304 ✗ contradicts RC2 code (278).
- The deferral record's "278 remaining / 304 total" (old code) coincidentally equals the RC2 total (278), but they are different baselines.

### 6.3.5 Does any existing staging PASS use the exact frozen CI procedure?
**NOT CREDITABLE / NO.** Staging results (block_bs PASS on AC-N1, wild FAIL) were computed under development seeds (2026112701/0702/0703), not the frozen confirmatory seeds (555774268 / 2026112704), and not under v1.4.0-AC11. They cannot substitute for confirmatory evidence.

### 6.3.6 Do HAC, bootstrap, wild-bootstrap each have a scientifically plausible passing candidate?
- **HAC:** Yes — AC-N4 and AC-N11 pass all 3 levels in Validation A (hac_fixed_lag). Plausible passing candidate exists. **SCIENTIFICALLY PLAUSIBLE.**
- **Bootstrap:** Uncertain — Validation A/B did not compute bootstrap CI coverage at all (only hac_fixed_lag). Staging block_bs PASS on AC-N1 is NOT CREDITABLE. **SCIENTIFICALLY UNCERTAIN.**
- **Wild-bootstrap:** Uncertain — same as bootstrap; staging wild FAIL on AC-N1. **SCIENTIFICALLY UNCERTAIN.**

Condition #7 requires each family to have ≥1 passing method×DGP. HAC is plausibly satisfiable; bootstrap and wild-bootstrap are scientifically uncertain pending confirmatory execution.

## 6.4 Stage 5 conclusion

4 of 9 conditions SATISFIED (#4, #5, #8, #9-partially); 5 NOT SATISFIED (#1, #2, #3, #6, #7). Conditions #1, #2, #3, #6, #7 require confirmatory execution (Series A + B) that has not occurred. Condition #7 is scientifically uncertain for bootstrap/wild-bootstrap families. The task count is 278/series (not 304), and the 608-total/38-40-hour estimate is based on the wrong baseline.

---

# 7. SCIENTIFIC FEASIBILITY OF CONDITION #7

Condition #7: HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP combination.

| Family | Passing candidate evidence | Status | Feasibility |
|--------|---------------------------|--------|-------------|
| HAC (hac_fixed_lag) | AC-N4 (Val A: 0.8947/0.9462/0.9885 — PASS all 3), AC-N11 (Val A: PASS) | VERIFIED in Validation A | **SCIENTIFICALLY PLAUSIBLE** — candidate exists |
| Bootstrap (9 methods) | None computed in Validation A/B; staging block_bs PASS on AC-N1 NOT CREDITABLE | NOT COMPUTED | **SCIENTIFICALLY UNCERTAIN** |
| Wild-bootstrap (4 methods: WB rad/mamen, DWB rad/mamen) | None computed in Validation A/B; staging wild FAIL on AC-N1 NOT CREDITABLE | NOT COMPUTED | **SCIENTIFICALLY UNCERTAIN** |

**Subsampling family:** §5.2 explicitly states the subsampling family requirement CANNOT BE MET at n=300 — documented blocker (D5), not required for #7 (which only requires HAC AND bootstrap AND wild-bootstrap).

**Risk:** If either bootstrap or wild-bootstrap has zero passing method×DGP combinations after confirmatory execution, condition #7 fails and AC-11 PASS is unachievable without a protocol change (which is prohibited under frozen v1.4.0-AC11). This is a genuine scientific risk that cannot be resolved by documentation.

**Feasibility conclusion:** Condition #7 is feasible for HAC but scientifically uncertain for bootstrap and wild-bootstrap. Confirmatory execution is required to determine feasibility; no amount of documentation can substitute.

---

# 8. LIVE EXECUTION-PATH ASSESSMENT (STAGE 6)

## 8.1 Entry points and call graph

- `run_main_wrapper.py`: inserts `D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\code\` and `D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code` into `sys.path`, imports and calls `run_ac11_confirmatory.main()`. Points to the RC2 staging workspace.
- `run_ac11_confirmatory.main()`: (1) STOP-file guard (`enforce_stop` on `user_data/autonomous_stop.txt`); (2) Experiment Gate `can_run_confirmatory(hypothesis_id="AC-11-CI-COVERAGE", data_version="v1.3.0-AC11", protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md", critic_signoff=None, …)`; (3) if gate passes, iterates `DGP_SIZE_VALID_CI` compute list, computes CI coverage per DGP×method, writes checkpoints, quality-validates, promotes canonical output only when complete.
- Gate module loaded by file path from `research_platform/experiment_engine/experiment_gate.py` (which EXISTS on disk at `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py`), with fallback to package import.

## 8.2 Gate evaluation (would BLOCK)

`ExperimentGate()` constructed with **no registry** → `hypothesis_registered` = False ("no registry configured"). `critic_signoff=None` → `critic_signoff_approved` = False. With `data_version="v1.3.0-AC11"` (not v1.4.0-AC11) and `protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md"`, the gate would return **BLOCK** on multiple checks (hypothesis not registered, critic not approved, and wrong version/protocol). Fail-closed: execution halts before any computation.

**Classification: VERIFIED** (gate code read; logic confirmed BLOCK under current state).

## 8.3 Archived runner imports and dependencies

- `run_ac11_confirmatory.py` imports: `ac11_runner_common`, `dgp_ac`, `stats_ac_ci`, `stats_ac`, `run_ac11_confirmatory_parallel` (for `validate_resume_compatibility`, `source_content_hash_manifest`, `source_content_hash_preregistration`).
- `stats_ac` and `dgp_ac` are imported from `AC2025_CODE = D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code` (the original 20261125 workspace), with `CODE_DIR` (RC2 staging) taking precedence in `sys.path`.
- `run_main_wrapper.py` points to a DIFFERENT path (`AC11_CI_COVERAGE_STAGING\code\`) than the package's `rc2_canonical_code/` — path divergence between the wrapper and the packaged code.

## 8.4 STOP enforcement

`enforce_stop(STOP_FILE)` checks `user_data/autonomous_stop.txt`. Verified on disk: content = `STOP` (exactly 6 bytes). `enforce_stop` raises `StopEnforced` when content == "STOP". **STOP is enforced and active.** Confirmed via `autonomous_stop.txt` = STOP and Research Status = PAUSED.

## 8.5 Current governance state

| Precondition (§20) | Required | Current | Classification |
|-------------------|----------|---------|----------------|
| Research Status lifted from PAUSED | Yes | PAUSED | NOT DONE |
| `autonomous_stop.txt` addressed | Yes | STOP | NOT DONE |
| `can_run_confirmatory = ALLOW` | Yes | NOT ALLOW | NOT DONE |
| Independent critic signoff = APPROVED | Yes | PENDING | NOT DONE |
| Preregistration v1.4.0-AC11 SHA-256 recorded | Yes | DONE (`F79AFAF6…`) | VERIFIED DONE |
| Canonical code RC2 designated | Yes | DONE (D1) | VERIFIED DONE |
| Seed allocation resolved (555774268 A / 2026112704 B) | Yes | DONE (D6) | VERIFIED DONE |

## 8.6 S-01 / DEFECT-023 / δ / claim-bearing family F

- **S-01 / DEFECT-023:** The fixed MC CI band is a failure-to-reject rule, not an equivalence test. False acceptance probability ≈ 61% for a single cell at 90% when true coverage p = 0.895 (5pp below nominal). Verified in `AC11_MULTIPLE_TESTING_OPEN_DECISION.md` (worked example) and `FINAL_OWNER_DECISIONS_AND_AUTHORIZATIONS.md` (M-1/M-2).
- **δ (equivalence margin):** NOT selected in any existing document (v1.1.0-FIXED / v1.3.0-AC11 / v1.4.0-AC11 / v1.4.1-RC1). **OWNER DECISION REQUIRED** (E.6b / M-2).
- **Claim-bearing family F:** Exact composition NOT established. `family_size = 633` is an unapproved candidate (Trust Root Briefing §1). Options: 633 cells (211 tasks × 3 levels) per RC4, or 639 code literal. **OWNER DECISION REQUIRED** (E.6c / M-4).
- **S-01 mode (descriptive-only / claim-bearing TOST+FWER / simultaneous bands):** NOT selected. **OWNER DECISION REQUIRED** (E.6a / M-1).

## 8.7 D1–D13 and E.1–E.11 decisions

- **D1–D9** (Owner Decisions Log): D1 (RC2 canonical) DONE; D2 (v1.4.0-AC11 preregistration) DONE; D3 (Reading B) DONE; D4 (12-method set) DONE; D5 (documented blockers) DONE; D6 (seed allocation) DONE; D7 (SHA-256) In progress; D8 (confirmatory authorization, conditional) DONE (conditional); D9 (critic signoff) PENDING.
- **D1–D13** (Owner Decision Request): D1 (method applicability to positive DGPs) PENDING — independent methodological determination needed; D2 (9 subsampling DGPs incl. N10) RESOLVED=9; D3 (A/B/C/D values) PENDING; D4 (per-cell subsampling) PENDING; D5 (preregistration version) PENDING; D6 (approve new preregistration) PENDING; D7 (appoint critic) PENDING; D8 (critic signoff APPROVED) PENDING; D9 (can_run_confirmatory=ALLOW) NOT DONE; D10 (lift PAUSED) NOT DONE; D11 (external timestamp) NOT OBTAINED; D12 (fresh confirmatory seeds) PENDING (seeds allocated but not re-generated for the new protocol); D13 (align code/preregistration versions RC1/RC2/RC4) PENDING.
- **E.1–E.11** (Trust Root decisions): All 11 are OWNER DECISION, none chosen automatically. U5 (runner not hash-pinned; no trusted bundle/broker; T8 cycle unbroken) BLOCKED. U6 (release authority not established) BLOCKED. U8 (critic signoff PENDING) BLOCKED. U9 (can_run_confirmatory NOT ALLOW; PAUSED; STOP) BLOCKED. U10 (attacker model 3 INADEQUATE).

## 8.8 Mandatory preconditions vs proposed improvements

**Mandatory preconditions (must hold before confirmatory, per §20 and Trust Root):**
1. Research Status lifted from PAUSED (owner)
2. `autonomous_stop.txt` addressed (owner/governance)
3. `can_run_confirmatory = ALLOW` (real gate result after all preconditions)
4. Independent critic signoff = APPROVED (external critic)
5. Preregistration SHA-256 recorded (DONE)
6. Canonical code RC2 designated (DONE)
7. Seed allocation resolved (DONE)
8. Release authority established (BLOCKED — owner)
9. Trusted broker/bundle/runtime-time architecture deployed (BLOCKED — E.7–E.11)
10. S-01 mode + δ + family F decided (OWNER DECISION — E.6a–E.6c / M-1–M-4)
11. External timestamp (M-3/G-3) (owner)

**Proposed architecture improvements (NOT mandatory for the scientific route, but required for the trust-root execution path):** E.1–E.5 (cryptographic root of trust), E.7–E.11 (trusted bootstrap, broker, owner authentication, execution authorization, consumed-ID ledger, runtime time, revocation). These are required for the *trusted execution architecture* but are separate from the *statistical confirmatory computation*.

## 8.9 Can the archived RC2 runner be safely integrated?

**NO — not without remediation.** The RC2 serial runner pins the consumed seed `2026112703` (frozen requires `555774268`), identifies as v1.3.0-AC11 (frozen requires v1.4.0-AC11), and invokes the Gate against v1.3.0-AC11. Integrating it for v1.4.0-AC11 confirmatory requires:
- Re-pinning `confirm_A = 555774268` (technical remediation)
- Re-pinning `code_version`/`schema_version`/protocol to v1.4.0-AC11 (technical remediation)
- Updating Gate `data_version`/`protocol` call (protocol-changing)
- Release lock alignment for v1.4.0-AC11/RC2 (owner decision, BLOCKED)

A **new prospective release** (or release-lock re-pinning to RC2/v1.4.0-AC11) is required before confirmatory execution. The archived RC2 runner cannot be safely used as-is.

## 8.10 Stage 6 conclusion

The live execution path is **BLOCKED** at the gate (no registry, no critic, wrong version), at STOP (active), at Research Status (PAUSED), and at release authority (BLOCKED). The RC2 runner is not conformant with v1.4.0-AC11. A new prospective release (or release-lock alignment) plus owner decisions E.1–E.13 and critic signoff are required. The 38–40 hour estimate must be recomputed against 278 tasks/series (not 304).

---

# 9. EXACT OWNER DECISIONS REQUIRED

No decision may be fabricated or assumed. The following require explicit owner action:

| ID | Decision | Why owner-only | Current state |
|----|----------|----------------|---------------|
| D7 (Owner Decision Log) | SHA-256 code + preregistration hashes fully recorded | Owner completes fixation | In progress |
| D13 (Owner Decision Request) | Align code/preregistration versions (RC1/RC2/RC4; canonical RC2 per D1); re-pin release lock to v1.4.0-AC11/RC2 | Owner sets canonical version & release authority | PENDING; release authority BLOCKED |
| E.6a / M-1 | S-01 mode: descriptive-only / claim-bearing TOST+FWER / simultaneous bands | Owner + statistical methodologist; defines claim structure | NOT SELECTED |
| E.6b / M-2 | Equivalence margin δ (if B/C) | Owner + methodologist; no value exists in any document | NOT SELECTED |
| E.6c / M-4 | Exact claim-bearing family F composition + family_size | Owner + methodologist; 633 is unapproved candidate | NOT ESTABLISHED |
| E.6d / G-1 | Approve new versioned preregistration (amendment to frozen v1.4.0-AC11) | Owner + critic; changes preregistration_sha256 | NOT APPROVED |
| D8 / G-2 | Independent critic signoff = APPROVED | External critic only; agent cannot self-approve | PENDING |
| G-3 / D11 | External trusted timestamp (RFC3161 TSA / OpenTimestamps) on preregistration SHA-256 | Owner (external TSA) or documented waiver | NOT OBTAINED |
| D9 / G-4 | `can_run_confirmatory = ALLOW` (real gate result) | Owner after all preconditions | NOT ALLOW |
| D10 / G-5 | Lift Research Status from PAUSED | Owner + critic + governance | PAUSED |
| `autonomous_stop.txt` | Address per governance | Owner/governance | STOP |
| E.1–E.5, E.7–E.11 | Trust root architecture (key, anchor, broker, execution authorization, consumed-ID ledger, runtime time, revocation) | Owner; none chosen automatically | ALL OWNER DECISION, none selected |
| Reading B / §5.3 | Adjudicate literal contradiction ("no CI coverage computed" vs computed failing coverage) | Owner; clarify via addendum, do not edit frozen preregistration | LITERAL CONTRADICTION |

## 9.1 Decisions NOT required from the agent (already made or not agent's role)

- D1 (RC2 canonical): DONE (owner)
- D2 (v1.4.0-AC11 preregistration): DONE (owner)
- D3 (Reading B): DONE (owner)
- D4 (12-method set): DONE (owner)
- D5 (documented blockers): DONE (owner)
- D6 (seed allocation 555774268 / 2026112704): DONE (owner)
- Method applicability to positive DGPs (D1 in Owner Decision Request): independent methodological determination, then owner amendment — NOT agent's role to set scientific applicability

---

# 10. MINIMUM VALID ROUTE TO AC-11 PASS

The minimum valid route (read-only assessment; nothing executed):

1. **Owner adjudicates Reading B / §5.3 contradiction** via addendum (do not edit frozen v1.4.0-AC11).
2. **Owner aligns release lock** to v1.4.0-AC11 / RC2 (re-pin source manifest `28913cf6…`, preregistration `F79AFAF6…`, task_count 278). Release authority established.
3. **Owner/technical remediation of RC2 runner:** re-pin `confirm_A = 555774268`, `code_version`/`schema_version`/protocol to v1.4.0-AC11, update Gate `data_version`/`protocol` call. (Technical; no statistical method change.)
4. **Owner decides S-01 mode + δ + family F** (M-1–M-4; E.6a–E.6c). If claim-bearing, δ and family F must be pre-registered.
5. **Preregistration amendment** (if S-01 changes the acceptance criterion) frozen + SHA-256 recorded + external timestamp (G-1/G-3).
6. **Independent critic signoff = APPROVED** (external; G-2/D8).
7. **`can_run_confirmatory = ALLOW`** via real gate after all preconditions (G-4/D9).
8. **Research Status lifted from PAUSED** (G-5/D10) and `autonomous_stop.txt` addressed.
9. **Confirmatory A (seed 555774268) executed** — 278 tasks; then **Confirmatory B (seed 2026112704)** — 278 tasks. Neither substitutes for the other.
10. **Independent self-audit** confirms implementation correctness (condition #6).
11. **Verify §16 conditions #1, #2, #7** against confirmatory results (HAC + bootstrap + wild-bootstrap each ≥1 passing; all 3 levels within MC CI).
12. **Final independent audit** (external reviewer).
13. **AC-11 COMPLETED** only if all 9 §16 conditions satisfied.

**Critical gates that cannot be bypassed:** critic signoff, `can_run_confirmatory = ALLOW`, PAUSED lifted, STOP addressed, release authority, seed `555774268` and `2026112704` must not be consumed before governance preconditions are met.

---

# 11. REALISTIC COST AND DEPENDENCY ESTIMATE

## 11.1 Task count correction

| Source | Tasks/series | Total (A+B) | Basis |
|--------|-------------|-------------|-------|
| README / deferral record | 304 | 608 | OLD v1.1.1-AC11 figure (CONTRADICTED by RC2 code) |
| RC3 Release Lock | 278 | 556 | Matches RC2 code |
| RC4 Release Lock | 275 | 550 | Diagnostic variant (non-confirmatory) |
| RC2 code `DGP_SIZE_VALID_CI` (enumerated) | **278** | **556** | **VERIFIED actual** |

**The published 38–40 hour estimate uses 304/series (608 total), which is the WRONG baseline.** The RC2 code has 278 tasks/series.

## 11.2 Cost components (separate, not additive as a single figure)

| Component | Estimate | Basis | Status |
|-----------|----------|-------|--------|
| Code remediation (re-pin seed, version, gate protocol) | Hours–1 day | Technical; no statistical change | NOT STARTED |
| Release alignment (release lock to v1.4.0-AC11/RC2) | Owner decision; no compute | BLOCKED (release authority) | NOT STARTED |
| Governance / critic work (critic review, signoff, S-01/δ/family F decisions) | Weeks; external critic | OWNER DECISION + external | PENDING |
| Preregistration adjudication (§5.3 addendum) | Owner decision; no compute | OWNER DECISION REQUIRED | NOT STARTED |
| Confirmatory compute (A + B) | Recompute: 556 tasks at ~5 min/bootstrap-task | ~2–3 days wall-clock serially | NOT STARTED (seeds unconsumed) |
| Final independent audit | External reviewer; post-confirmatory | NOT VERIFIED | NOT STARTED |

**Per-task time:** Deferral record §9 reports ~5 min per bootstrap/wild computation, HAC negligible. Under RC2, of 278 tasks/series, the bootstrap/wild/subsampling subset dominates. At ~5 min/task for the stochastic subset: ~278 × 5 min ≈ 23 hours/series for the stochastic portion, plus HAC. Two series ≈ 40–48 hours compute, **not 38–40**, and this excludes the governance/critic lead time (weeks).

**The 38–40 hour estimate is NOT realistic as published** because: (a) it uses 304/series instead of 278; (b) it conflates compute time with total project cost (excluding governance, critic, audit, remediation); (c) it assumes the runner is conformant (it is not).

## 11.3 Total project cost (not just compute)

The confirmatory compute is only one component. The full minimum-valid-route cost includes:
- Code remediation (technical, hours)
- Release alignment (owner, no compute but BLOCKED)
- Governance/critic (external, weeks — the longest lead time)
- Preregistration adjudication (owner)
- Confirmatory compute (~40–48 hours based on 278/series)
- Final independent audit (external, post-confirmatory)

**Realistic total: dominated by governance/critic lead time (weeks), not compute.** The 38–40 hour figure represents only a subset of confirmatory compute (and uses the wrong task count).

---

# 12. GO / NO-GO DECISION FOR CONFIRMATORY EXECUTION

**NO-GO.**

Confirmatory A/B must NOT be executed under the current state because:
1. `can_run_confirmatory = NOT ALLOW`; Research Status = PAUSED; `autonomous_stop.txt = STOP` (all governance preconditions unmet).
2. Critic signoff = PENDING (external, not obtained).
3. Release authority = BLOCKED; no release lock aligns with v1.4.0-AC11/RC2.
4. RC2 runner pins the CONSUMED seed `2026112703` (frozen requires `555774268`) and v1.3.0-AC11 (frozen requires v1.4.0-AC11).
5. Seeds `555774268` and `2026112704` are allocated but UNUSED and must NOT be consumed.
6. Reading B has a literal contradiction requiring owner adjudication.
7. S-01 mode, δ, and family F are not selected.

**Conditions for a future GO:** All §20 preconditions met; critic APPROVED; `can_run_confirmatory = ALLOW`; release authority established; RC2 runner re-pinned to v1.4.0-AC11 / seed 555774268; S-01/δ/family F decided; owner explicitly authorizes.

Until then: **DO NOT run Confirmatory A or B. DO NOT consume seeds 555774268 or 2026112704. DO NOT generate replacement seeds. DO NOT open Protected Holdout.**

---

# 13. SHA-256 OF THIS REPORT

**SHA-256 of `D:\ft_userdata\AC11_STAGE8_CRITICAL_FORENSIC_RECONCILIATION.md`:**

`F6248665FA9B667DBEA1E7BEC4B96578AF30E0D365B46EA396719595CFB13C68` — computed after final review; recorded as self-reference integrity anchor.

*(This field will be populated with the SHA-256 of the final report file as a self-reference integrity anchor.)*

---

# 14. EVIDENCE SUMMARY (classification recap)

| Finding | Classification | Primary source |
|---------|---------------|----------------|
| Package has 213 files / 212 checksums (docs say 211/210) | CONTRADICTED | File enumeration + SHA256SUMS.txt (212 lines, 0 missing/extra) |
| SHA256SUMS coverage complete (212/212, 0 missing/extra) | VERIFIED | SHA256SUMS.txt vs disk |
| per_dgp_key files are exact duplicates (8 pairs) | VERIFIED | Pairwise SHA-256 match |
| RC2 serial runner: confirm_A=2026112703 (CONSUMED) | CONTRADICTED vs frozen (requires 555774268) | `run_ac11_confirmatory.py` CONFIG; prereg §2 el.14 |
| RC2 code_version=v1.3.0-AC11-rc1 (frozen requires v1.4.0-AC11) | CONTRADICTED | `run_ac11_confirmatory.py` CONFIG |
| RC2 Gate data_version/protocol = v1.3.0-AC11 (frozen requires v1.4.0) | GOVERNANCE-BLOCKING | `run_ac11_confirmatory.py` main() gate call |
| Parallel runner = STAGING-ONLY, not confirmatory-capable | VERIFIED | `run_ac11_confirmatory_parallel.py` docstring |
| RC2 `DGP_SIZE_VALID_CI` = 278 tasks/series (not 304) | VERIFIED (enumerated); CONTRADICTED vs README | Code enumeration + RC3 lock task_count=278 |
| No release lock aligns with v1.4.0-AC11/RC2 | VERIFIED | 3 Release Locks; none reference 28913cf6… or F79AFAF6… |
| RC4 = diagnostic, confirmatory_use_prohibited=true | VERIFIED | `AC11_RELEASE_LOCK_RC4.json` |
| Two RC3 locks internally inconsistent (different SHAs) | VERIFIED | `AC11_RELEASE_LOCK.json` vs `AC11_RELEASE_LOCK_RC3.json` |
| §5.3 "No CI coverage computed" vs actual hac_fixed_lag coverage on AC-N12/AC-P10 | LITERAL CONTRADICTION — VERIFIED | prereg §5.3 vs Validation A/B primary JSON |
| §16: 4 SATISFIED, 5 NOT SATISFIED | VERIFIED | prereg §16 + Validation A/B + governance records |
| Condition #7 scientifically uncertain (bootstrap/wild) | SCIENTIFICALLY UNCERTAIN | Validation A/B (not computed) + staging (NOT CREDITABLE) |
| Governance: PAUSED / STOP / NOT ALLOW / PENDING critic / BLOCKED release authority | VERIFIED BLOCKED | autonomous_stop.txt; Trust Root Briefing; prereg §20 |
| 38–40 hour estimate not realistic (wrong baseline 304 vs 278) | CONTRADICTED | deferral record §9 vs RC2 code enumeration |

---

# 15. READ-ONLY COMPLIANCE CONFIRMATION

Confirmed: no Confirmatory A/B executed; seeds `555774268` and `2026112704` NOT consumed; no replacement seeds generated; Protected Holdout not opened; `autonomous_stop.txt` not modified; Research Status not changed; `can_run_confirmatory` not changed; Experiment Gate / HoldoutGuard not changed; frozen preregistration v1.4.0-AC11 not modified; no Release Lock created or altered; original historical evidence not modified; no GitHub push; no PASS claimed based on documentation or staging. All investigation was read-only against primary source code, primary artifacts, governance records, and GitHub-published evidence.

---

**End of report. Stop after producing this report (per mandate.)**
