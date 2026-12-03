# HYBRID 3.0 — STAGE 12: STAGE 11 FORENSIC ERRATA, PROVENANCE AND RECOVERY-PATH RECONSTRUCTION

**Project:** HYBRID 3.0 — Phase AC-11 CI Coverage Confirmatory Validation  
**Report:** `D:\ft_userdata\AC11_STAGE12_STAGE11_ERRATA_AND_RECOVERY_PATH_CORRECTION.md`  
**Package under audit:** `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\`  
**Date:** 2026-12-03  
**Mode:** STRICT READ-ONLY independent audit and errata preparation  
**Frozen protocol:** preregistration v1.4.0-AC11 — NOT modified, NOT to be modified by this document  
**Relationship to Stage 11:** This document is a SEPARATE errata report. Stage 11 is NOT edited, rewritten, or republished by this document.  
**Stop file:** `user_data/autonomous_stop.txt` = `STOP` (6 bytes) — confirmed unmodified.  
**Seeds:** `555774268` and `2026112704` — NOT consumed, NOT generated, NOT spent.

---

## 0. Status vocabulary

Every finding is classified as one of:
- **VERIFIED** — confirmed against primary source code / primary artifact / governance record
- **NOT VERIFIED** — could not be confirmed from available primary evidence
- **CONTRADICTED** — primary evidence directly opposes the claim
- **NOT CREDITABLE** — evidence exists but cannot support the claim (wrong provenance, failed criterion, non-confirmatory)
- **OWNER DECISION REQUIRED** — only the owner can resolve; agent must not fabricate
- **BLOCKED** — a hard precondition prevents progress; no agent action can unblock
- **SCIENTIFICALLY UNCERTAIN** — outcome depends on unexecuted confirmatory computation

---

## 1. Executive verdict

**No scientifically and technically valid execution path to the original AC-11 PASS under frozen preregistration v1.4.0-AC11 currently exists.** The route is BLOCKED at multiple independent layers:

1. **§16 acceptance criteria:** 4 of 9 conditions are NOT SATISFIED (#1, #2, #3, #6), 1 is SCIENTIFICALLY UNCERTAIN (#7), 1 is PARTIALLY CONTRADICTED / OWNER DECISION REQUIRED (#9). Only 3 are SATISFIED (#4, #5, #8).
2. **§20 governance preconditions:** 3 NOT DONE (#1 Research Status, #2 STOP file, #3 gate ALLOW), 1 PENDING (#4 critic signoff), 3 DONE (#5 SHA, #6 RC2, #7 seeds).
3. **Reading B:** VERIFIED literal contradiction between frozen §4 line 131 / §5.3 line 162 ("No CI coverage is computed for AC-N12/AC-P10") and Validation A/B JSON containing four `ci_coverage` entries for `hac_fixed_lag` on AC-N12 and AC-P10. However, Erratum B establishes these four entries were computed 25–26 November 2026 under preregistration v1.1.0-FIXED / v1.3.0-AC11 (development/validation seeds 2026112502/2026112503), i.e. BEFORE Reading B was adopted in v1.4.0-AC11 (29 November 2026) and BEFORE the v1.4.0-AC11 SHA-256 fixation (29 November 2026). Stage 11 rétroспективно applies the v1.4.0-AC11 Reading B rule to earlier validation results; this is not a violation at execution time, but it is a documented provenance contradiction that Stage 11 characterizes imprecisely.
4. **RC2 code non-conformance:** `confirm_A` pinned to consumed seed `2026112703` (frozen requires `555774268`); `code_version`/`schema_version`/`phase` pin v1.1.1-AC11 / v1.3.0-AC11 (frozen requires v1.4.0-AC11); Gate `data_version="v1.3.0-AC11"` and `protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md"` (wrong); `critic_signoff=None` (requires APPROVED).
5. **Release authority BLOCKED:** none of the 3 release locks reference frozen preregistration SHA `F79AFAF6…` or RC2 source manifest SHA `28913cf6…`; RC4 carries `confirmatory_use_prohibited=true`.
6. **GitHub provenance (Erratum A):** Stage 11 §2 identifies `1b9f244` as "GitHub repository HEAD at time of audit." This is incorrect: `1b9f244` is a LOCAL main commit (17:45:40, 03.12.2026) that is NOT present in `origin/main`. The remote `origin/main` HEAD at the time of Stage 11 preparation was `ef46cdea` (Stage 11, 18:30:28), preceded by `c0937e5a` (Stage 10, 17:52:34) and `b41ba456` (Stage 8, 17:16:52).
7. **STOP file active** (`user_data/autonomous_stop.txt` = `STOP`, 6 bytes); Research Status = PAUSED; `can_run_confirmatory` not ALLOW.

**GO/NO-GO for confirmatory execution: NO-GO.** Confirmatory A/B must NOT be executed under the current state. Seeds `555774268` and `2026112704` must NOT be consumed.

The original AC-11 PASS route is preserved **in principle** but is not traversable until: owner adjudicates Reading B (OD-1), release authority is established (OD-2), independent critic signoff = APPROVED (OD-3), Research Status lifted (OD-4), STOP addressed (OD-5), `can_run_confirmatory = ALLOW` (OD-6), and RC2 is re-pinned to v1.4.0-AC11 / seed `555774268` (technical remediation).

**No PASS is claimed based on documentation, staging, or Validation A/B.** No confirmatory computation is performed by this document.

---

## 2. Erratum A — GitHub provenance Stage 11

### 2.1 What Stage 11 §2 claims

Stage 11 §2 (Evidence Index E20) states:

| Field | Value claimed in Stage 11 |
|-------|---------------------------|
| Commit (HEAD at time of audit) | `1b9f244` "Add AC11 Stage 10 Owner Decision Dossier and Recovery Plan" |
| Branch | `main` |
| Repository | `Mark1l888/GITHUB` |

### 2.2 What Git history actually shows

The local clone `D:\ft_userdata\GITHUB` was inspected with `git log`, `git show`, `git cat-file`, and `git branch --contains`.

**Commit metadata (primary evidence):**

| Commit | Subject | Author date | Branch presence |
|--------|---------|-------------|-----------------|
| `b41ba456a7e4ff42ec2cdf426f902dc3ebf9780f` | Add AC-11 Stage 8 forensic reconciliation report | 2026-12-03 17:16:52 +0300 | `remotes/origin/main` |
| `1b9f2449fb1cdf7aba678710d24192bcca23e285` | Add AC11 Stage 10 Owner Decision Dossier and Recovery Plan | 2026-12-03 17:45:40 +0300 | `* main` (local only) |
| `c0937e5a08fa4eeccb74dc026d7f7580d3bb75a5` | Add AC11 Stage 10 Owner Decision Dossier and Recovery Plan | 2026-12-03 17:52:34 +0300 | `remotes/origin/main` |
| `ef46cdea18a0818606d239f8ff57f437352b819d` | Add AC11 Stage 11 Critical Errata and Owner Decision Readiness Audit | 2026-12-03 18:30:28 +0300 | `remotes/origin/main` (HEAD) |

**Divergence analysis:**

- `git log main..origin/main --oneline` returns three commits: `ef46cdea`, `c0937e5a`, `b41ba456` — these exist on `origin/main` but NOT on local `main`.
- `git log origin/main..main --oneline` returns one commit: `1b9f244` — this exists on local `main` but NOT on `origin/main`.
- `git branch -a --contains` confirms `b41ba456`, `c0937e5a`, and `ef46cdea` are all reachable from `remotes/origin/main`; `1b9f244` is reachable only from local `* main`.

### 2.3 Answers to the four Erratum A questions

**Q1. Which commit was the remote GitHub `main` HEAD at the time of Stage 11 preparation?**

The remote `origin/main` HEAD at the time of Stage 11 preparation (and at the time Stage 11 itself was published to origin) was **`ef46cdea`** (Stage 11, 18:30:28 +0300, 03.12.2026). Immediately before it, the remote HEAD was `c0937e5a` (Stage 10, 17:52:34 +0300). Neither `1b9f244` nor any other local-only commit was on `origin/main`.

**Q2. Does `1b9f244` relate to a locally diverged branch?**

Yes. `1b9f244` is a commit on the local `main` branch that has **not been pushed** to `origin`. It is a local divergence from `origin/main`. Local `main` is one commit behind `origin/main` (missing `b41ba456`, `c0937e5a`, `ef46cdea`) and one commit ahead (extra `1b9f244`). This is a classic diverged-branch situation: local `main` and `origin/main` have diverged.

**Q3. Which Stage 11 claims about verifying Stage 10 via GitHub are incorrect as a result?**

Stage 11 §2 asserts that `1b9f244` is "GitHub repository HEAD at time of audit" and that Stage 10 SHA-256 was confirmed via `git log --oneline -5` in `D:\ft_userdata\GITHUB`. This is incorrect because:
- `1b9f244` is NOT on `origin/main` (remote GitHub main). It is a local-only commit.
- The Stage 10 commit that IS on `origin/main` is `c0937e5a` (17:52:34), not `1b9f244` (17:45:40). They share the same commit message but are different commits with different timestamps and different SHA-256 IDs.
- Therefore the claim "HEAD at time of audit = 1b9f244" misidentifies the remote HEAD. The remote HEAD was `ef46cdea` (after Stage 11 publication) or `c0937e5a` (before Stage 11 publication).

**Q4. How to correctly document local HEAD and remote HEAD separately:**

Local HEAD and remote HEAD must be recorded as distinct fields:

| Field | Correct value | Source |
|-------|---------------|--------|
| Local `main` HEAD | `1b9f244` (17:45:40 +0300, 03.12.2026) | `git log main -1`, local clone `D:\ft_userdata\GITHUB` |
| Remote `origin/main` HEAD | `ef46cdea` (18:30:28 +0300, 03.12.2026) | `git log origin/main -1` |
| Stage 10 commit on remote main | `c0937e5a` (17:52:34 +0300) | `git log origin/main --oneline` |
| Stage 10 commit on local main | `1b9f244` (17:45:40 +0300) | `git log main --oneline` |
| Divergence | Local `main` and `origin/main` have diverged; `1b9f244` not pushed | `git log main..origin/main` and `git log origin/main..main` |

### 2.4 Classification

**CONTRADICTED** — Stage 11 §2's identification of `1b9f244` as "GitHub repository HEAD at time of audit" is directly contradicted by `git log main..origin/main` and `git branch --contains`. The error does not affect the SHA-256 of the frozen preregistration (verified independently via `Get-FileHash` and `AC11_PREREGISTRATION_SHA256.txt`), but it does affect all provenance claims in Stage 11 that rest on `1b9f244` being the remote HEAD.

---

## 3. Erratum B — Reading B chronology and provenance

### 3.1 Chronology table

| Event | Exact timestamp/date | Source | Confidence |
|-------|----------------------|--------|------------|
| Validation A generation | 2026-11-25T20:26:43Z | `generated_at` field in `C_statistical_evidence/validation_A/dgp_AC-N12.json`, line 20; seed `2026112502` (line 6) | **VERIFIED** |
| Validation B generation | 2026-11-26T12:18:36Z | `generated_at` field in `C_statistical_evidence/validation_B/dgp_AC-N12.json`, line 20; seed `2026112503` (line 6) | **VERIFIED** |
| D3 Reading B adoption | 2026-11-29 (date of document; exact time NOT VERIFIED) | `AC11_OWNER_DECISIONS_LOG.md`, line 5 (document date 2026-11-29), Entry D3 lines 58–73 ("Option taken: Reading B") | **VERIFIED** (document date); exact time NOT VERIFIED |
| v1.4.0-AC11 prereg freeze | 2026-11-29 | `AC11_PREREGISTRATION_V1_4_0_AC11.md`, line 5 ("Date: 2026-11-29"); line 8 ("FROZEN") | **VERIFIED** |
| Prereg SHA-256 fixation | 2026-11-29 (UTC) | `AC11_PREREGISTRATION_SHA256.txt` ("Date fixed: 2026-11-29 (UTC)"; SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`, line 10) | **VERIFIED** |
| All files committed to git | 2026-12-03 16:52:00 +0300 | Git commit `1211e6a` "Add AC-11 PASS Recovery Audit Package (212 files)" — contains Validation A/B JSON, frozen preregistration, and SHA-256 record | **VERIFIED** |
| Stage 10 origin commit | 2026-12-03 17:52:34 +0300 | Git commit `c0937e5a` on `origin/main` | **VERIFIED** |
| Stage 11 origin commit | 2026-12-03 18:30:28 +0300 | Git commit `ef46cdea` on `origin/main` | **VERIFIED** |

**Note on filesystem dates:** Filesystem `LastWriteTime` was NOT used as sole evidence. Timestamps above come from (a) `generated_at` fields embedded in the JSON artifacts themselves, (b) document dates in governance records, and (c) Git commit author dates. These were cross-checked against each other.

### 3.2 Validation A/B `ci_coverage` entries — provenance confirmation

The four entries confirmed in Stage 11 §5.2 (Evidence Index E7–E10):

| File | JSON path | Line | Method | 90% | 95% | 99% | MC CI bands | Result |
|------|-----------|------|--------|-----|-----|-----|-------------|--------|
| `C_statistical_evidence/validation_A/dgp_AC-N12.json` | `methods.hac_fixed_lag.ci_coverage` | 60410 | hac_fixed_lag | 0.8735 | 0.9297 | 0.9784 | [0.8941,0.9059]/[0.9457,0.9543]/[0.9880,0.9920] | ALL FAIL |
| `C_statistical_evidence/validation_B/dgp_AC-N12.json` | `methods.hac_fixed_lag.ci_coverage` | 60410 | hac_fixed_lag | 0.8691 | 0.9268 | 0.9799 | same | ALL FAIL |
| `C_statistical_evidence/validation_A/dgp_AC-P10_beta1_0.4.json` | `methods.hac_fixed_lag.ci_coverage` | 60501 | hac_fixed_lag | 0.8711 | 0.9272 | 0.9826 | same | ALL FAIL |
| `C_statistical_evidence/validation_B/dgp_AC-P10_beta1_0.4.json` | `methods.hac_fixed_lag.ci_coverage` | 60501 | hac_fixed_lag | 0.8713 | 0.9310 | 0.9817 | same | ALL FAIL |

Internal inconsistency (VERIFIED in Stage 11 §5.2, confirmed by direct inspection):
- `hac_prewhiten` (AC-N12, Validation A, line 60402): `"applicable": true`, `"inapplicable": false`, `"size_valid": false` — **NO** `ci_coverage` entry.
- `hac_fixed_lag` (AC-N12, Validation A): `"applicable": false`, `"inapplicable": true` — **HAS** `ci_coverage` entry (line 60410).
- The method marked inapplicable is the one with computed coverage; the method marked applicable-but-size-invalid has none.

### 3.3 Validation runner that produced the JSON

The validation runner is `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\staging_code\runner_ac_ci.py` (staging code, NOT the RC2 canonical runner).

Key characteristics (from source inspection):
- Docstring: "Computes empirical CI coverage ... per preregistration v1.1.0-FIXED §12."
- `CONFIG["seeds"]`: `validation_A: 2026112502`, `validation_B: 2026112503` — **these are the original Validation A/B seeds, NOT the confirmatory seeds** `555774268` / `2026112704`.
- `CONFIG["phase"]`: `"AC-11 CI coverage"` — development/validation phase, NOT confirmatory.
- Outputs: `ci_coverage_validation_A.json`, `ci_coverage_validation_B.json`.
- The per-DGP JSON files (e.g. `dgp_AC-N12.json`) carry `"seed": 2026112502` (Validation A) / `"seed": 2026112503` (Validation B) and `"generated_at"` timestamps of 2026-11-25 / 2026-11-26.

### 3.4 Answers to the seven Erratum B questions

**Q1. Were the four `ci_coverage` values computed before or after Reading B adoption?**

They were computed 25–26 November 2026 (Validation A on 2026-11-25T20:26:43Z; Validation B on 2026-11-26T12:18:36Z). Reading B (D3) was adopted on 2026-11-29 (date of Owner Decisions Log). Therefore: **the four `ci_coverage` values were computed BEFORE Reading B adoption** (assuming D3 was adopted on 29 November, the date of the log; exact time of D3 on 29 November is NOT VERIFIED, but the validation computations predate the entire 29 November date by 3–4 days).

**Q2. Were they computed before or after v1.4.0-AC11 fixation?**

**BEFORE.** Validation A/B generated 25–26 November 2026. v1.4.0-AC11 dated 2026-11-29. SHA-256 fixed 2026-11-29 (UTC). The computations predate both the freeze and the SHA fixation by 3–4 days.

**Q3. Which protocol was in force at the time of computation?**

**Preregistration v1.1.0-FIXED** (per `runner_ac_ci.py` docstring: "per preregistration v1.1.0-FIXED §12"), possibly v1.3.0-AC11 for the underlying DGP/result data. Definitely **NOT v1.4.0-AC11**, which did not yet exist as a frozen document at computation time. The confirmation-phase preregistration governing these computations was not v1.4.0-AC11.

**Q4. Did these computations relate to development/validation or confirmatory?**

**Development/validation.** Evidence:
- Seeds used: `2026112502` / `2026112503` (original Validation A/B seeds, per prereg §11 seed inventory: "Original Validation A/B — COMPLETED (historical)").
- Confirmatory seeds `555774268` / `2026112704` were NOT used.
- `CONFIG["phase"]` = `"AC-11 CI coverage"` (validation phase).
- Prereg §7: "Development and calibration results are NOT used for method selection in confirmatory."

**Q5. Are the numeric JSON fields the result of actual computation or artifacts of another origin?**

**Result of actual computation.** Evidence:
- `generated_at` timestamps embedded in the JSON (`2026-11-25T20:26:43Z`, `2026-11-26T12:18:36Z`).
- Real numeric coverage values (0.8735, 0.9297, 0.9784, etc.) with `covered`/`valid` integer counts (e.g. 8735/10000).
- Produced by `runner_ac_ci.py` which performs actual bootstrap/HAC computation over 10,000 replications.
- These are historical Validation A/B artifacts, not fabricated values. Classification: **VERIFIED as actual computation results**, but **NOT CREDITABLE as AC-11 confirmatory coverage** (wrong protocol, wrong seeds, wrong phase, pre-date Reading B).

**Q6. How does classification `SIZE_INVALID` / `METHOD_INAPPLICABLE` / `applicable=false` / `inapplicable=true` affect their credibility?**

Under prereg §5.1:
- `SIZE_INVALID` → "NOT eligible for CI coverage; documented blocker"
- `METHOD_INAPPLICABLE` → "NOT computed; documented in matrix"

The `hac_fixed_lag` method on AC-N12/AC-P10 is marked `"applicable": false`, `"inapplicable": true`, `"size_valid": false`. Under Reading B (§5.3), no CI coverage should be computed for these DGPs at all. Therefore:
- The `ci_coverage` values exist as **historical validation artifacts** but are **NOT creditable** under Reading B.
- They do not count as §16-eligible coverage.
- They do not make condition #9 satisfied.
- Their presence is a **documented protocol deviation** relative to the frozen v1.4.0-AC11 text, but since they were computed under an earlier protocol (v1.1.0-FIXED/v1.3.0-AC11) before Reading B was adopted, the deviation is one of **provenance/retrospective application**, not of execution-time violation.

**Q7. Was there a Reading B violation at computation time, or did Stage 11 retrospectively apply a later-adopted rule to earlier results?**

**Stage 11 retrospectively applied a later-adopted rule to earlier results.** The four `ci_coverage` computations occurred 25–26 November 2026 under v1.1.0-FIXED/v1.3.0-AC11 (before Reading B was adopted in v1.4.0-AC11 on 29 November). At computation time, Reading B was not yet the governing selection for v1.4.0-AC11. Therefore there was **no violation at execution time**. Stage 11's characterization ("No CI coverage is computed" vs "coverage IS computed in Validation A/B") is accurate as a literal text-vs-artifact comparison under the frozen v1.4.0-AC11, but it omits the critical provenance fact that the artifacts predate the rule. Condition #9 is **PARTIALLY CONTRADICTED / OWNER DECISION REQUIRED** (OD-1), not automatically violated by an execution-time breach.

### 3.5 "Recorded and honored" in §16 el.9 — separate analysis

Prereg §16 el.9 (line 308): "The Reading B selection for AC-N12/AC-P10 is recorded and honored."

- **"Recorded"**: The Reading B selection IS recorded — in prereg §4 line 131, §5.3 line 162, and Owner Decisions Log Entry D3. This element is satisfied.
- **"Honored"**: This requires that no CI coverage be computed for AC-N12/AC-P10 under the governing protocol. Under frozen v1.4.0-AC11, the four historical `ci_coverage` entries exist. Since they were computed before Reading B was adopted (under a different protocol), they are not an execution-time violation of Reading B under v1.4.0-AC11 — but their existence in the evidence package means Reading B is not fully "honored" in the artifact record unless the owner formally classifies them as a pre-Reading-B, non-creditable deviation (Option C) or clarifies via addendum (Option B).
- **Conclusion**: "Recorded and honored" is NOT fully satisfied as things stand. Element "recorded" = yes; element "honored" = requires OD-1 adjudication and either deviation documentation or addendum. Condition #9 remains **PARTIALLY CONTRADICTED / OWNER DECISION REQUIRED**.

---

## 4. Erratum C — Condition #9: resolution versus PASS satisfaction

### 4.1 The two distinct criteria

Stage 11 §9.1 Step 1 completion criterion: "Condition #9 status resolved (SATISFIED or documented partial)."
Stage 11 §9.2: "Documented partial is NOT sufficient for the original AC-11 PASS."

These are logically different:

| Criterion | Meaning | Sufficient for original AC-11 PASS? |
|-----------|---------|-------------------------------------|
| **A. OD-1 owner adjudication resolved** | Owner decides Reading B interpretation (Option A / B / C) | No — resolution alone does not satisfy §16 el.9 |
| **B. Frozen acceptance condition #9 actually SATISFIED** | Reading B selection is "recorded and honored" — no unhonored `ci_coverage` entries under v1.4.0-AC11 | Yes — only `SATISFIED` contributes to original PASS |

### 4.2 Corrected recovery plan rules

- Owner decision (OD-1) can be resolved through explicit adjudication — this is a **governance resolution**, not an acceptance-criterion satisfaction.
- `PARTIALLY CONTRADICTED` is NOT a PASS status for condition #9.
- Documented partial does NOT satisfy all nine conjunctive §16 conditions.
- Only `SATISFIED` can contribute to the original AC-11 PASS.
- Adjudication must not be confused with fulfillment of the acceptance criterion.

### 4.3 Classification

Condition #9 status: **PARTIALLY CONTRADICTED / OWNER DECISION REQUIRED (OD-1).** Not SATISFIED. Not a PASS.

---

## 5. Erratum D — RC2 manifest / Release Lock identity analysis

### 5.1 RC2 source manifest contents (SHA256_MANIFEST.json)

File: `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\SHA256_MANIFEST.json`

| Field | Value |
|-------|-------|
| `_manifest_hash` | `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` |
| `ac11_runner_common.py` | `df4ca44cd03b13cdf6060959b3f0616971725ba29fa855f1e1edbb9716197da2` |
| `dev_tasks.py` | `0088ce796f4b4f25e054a6f2a92ee63cfa922b7aaa3405abde47ee3dd2e56a47` |
| `dgp_ac.py` | `dd2aa58c279e5a5fb6c7f8c85f8513361a8f642c3d3b473340b47698d0644e82` |
| `run_ac11_confirmatory.py` | `f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec` |
| `run_ac11_confirmatory_parallel.py` | `88e1d4f4ccff43dcd8bf5732b523b4df7626a799f4ed2c22aad21df8760ee9f0` |
| `run_main_wrapper.py` | `52d234be034c2b639c5cdf941f3e6058b0a6c2c5dc17aeb04e6b8d22872c8345` |
| `stats_ac.py` | `f04913420cf597217c52a53ecab2780c296d9304d3e9cdd827a0fcfb1ec1dace` |
| `stats_ac_ci.py` | `c2840c370518109c43d58e69a2ac214d32c8469e58c9dbd9ae82c8c0e6c2436e` |

**8 files total.** `run_ac11_confirmatory.py` IS included (line 6, hash `f9601335…`).

### 5.2 How `_manifest_hash` is formed

Per `make_manifest.py` (legacy helper, `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\make_manifest.py`, lines 23–28):
- Per-file SHA-256 computed by reading file in 65536-byte chunks.
- `_manifest_hash` = SHA-256 of concatenation of sorted per-file hex digests, each followed by a null byte (`b"\0"`).
- Note: `make_manifest.py` lists 6 files (omits `ac11_runner_common.py`, `run_main_wrapper.py`, `stats_ac.py`) and targets a different staging directory — it is a legacy standalone helper, NOT part of the canonical runtime (per Owner Decision D7). The authoritative manifest is `SHA256_MANIFEST.json` with 8 files.

**Key point:** `_manifest_hash` is a deterministic function of the 8 per-file hashes. Changing any single file (e.g. `run_ac11_confirmatory.py`) changes its per-file hash, which changes `_manifest_hash`.

### 5.3 RC2 runner non-conformance (read-only inspection)

File: `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\run_ac11_confirmatory.py`

| Field | Current value (RC2) | Required by v1.4.0-AC11 | Conformance |
|-------|---------------------|------------------------|-------------|
| Docstring version | v1.1.1-AC11 (line 2) | v1.4.0-AC11 | NON-CONFORMANT |
| `confirm_A` seed | `2026112703` (line 8, docstring; line 125-126 per Stage 11) | `555774268` | NON-CONFORMANT (consumed seed) |
| `confirm_B` seed | `2026112704` (line 9) | `2026112704` | CONFORMANT |
| Gate `data_version` | `"v1.3.0-AC11"` (line 1148) | `"v1.4.0-AC11"` | NON-CONFORMANT |
| Gate `protocol` | `"AC11_PREREGISTRATION_V1_3_0_AC11.md"` (line 1154) | `"AC11_PREREGISTRATION_V1_4_0_AC11.md"` | NON-CONFORMANT |
| Gate `critic_signoff` | `None` (line 1156) | `APPROVED` (with critic_id) | NON-CONFORMANT |
| Gate `critic_id` | `None` (line 1157) | Non-empty, matching APPROVED review | NON-CONFORMANT |

### 5.4 Impact of changing `run_ac11_confirmatory.py` on the manifest

Changing `run_ac11_confirmatory.py` (even metadata/pinning only) changes its SHA-256 in `SHA256_MANIFEST.json` (line 6), which changes `_manifest_hash` (line 2), which changes the RC2 source manifest SHA `28913cf6…`. This is a **code identity change**, not a metadata-only operation.

### 5.5 Release Lock analysis

| Release Lock | prereg SHA | source manifest SHA | task_count | aligns with v1.4.0-AC11 / RC2? |
|--------------|------------|---------------------|------------|--------------------------------|
| `AC11_RELEASE_LOCK.json` | `92ce9ada…` (v1.4.1-RC3-DRAFT) | `e86c052e…` | 278 | NO |
| `AC11_RELEASE_LOCK_RC3.json` | `01b9982a…` (v1.4.1-RC3-DRAFT variant) | `b7cb6203…` | 278 | NO (internally inconsistent with E11) |
| `AC11_RELEASE_LOCK_RC4.json` | `663be968…` (v1.4.1-RC4-DRAFT) | `0ab566bf…` | 275 | NO (`confirmatory_use_prohibited=true`) |

None of the 3 release locks reference frozen preregistration SHA `F79AFAF6…` or RC2 source manifest SHA `28913cf6…`. Release authority is BLOCKED.

### 5.6 Answers to the eight Erratum D questions

**Q1. Which files are in the manifest?** — 8 files listed in §5.1 above.

**Q2. Is `run_ac11_confirmatory.py` included?** — Yes (hash `f9601335…`, line 6).

**Q3. How is `_manifest_hash` formed?** — SHA-256 of concatenation of sorted per-file hex digests, each followed by null byte (per `make_manifest.py` lines 23–28; authoritative manifest is `SHA256_MANIFEST.json` with 8 files).

**Q4. Which fields must change for v1.4.0-AC11 conformance?** — `confirm_A` seed (→ `555774268`), docstring/version (→ v1.4.0-AC11), Gate `data_version` (→ `v1.4.0-AC11`), Gate `protocol` (→ `AC11_PREREGISTRATION_V1_4_0_AC11.md`), Gate `critic_signoff` (→ APPROVED with critic_id), Gate `critic_id` (→ non-empty matching critic).

**Q5. Which changes are metadata/pinning vs executable logic?** — Seed pin, version string, data_version, protocol, critic_signoff/critic_id are pinning/metadata fields passed to the Gate. They do not alter the statistical computation logic in `compute_ci_coverage_for_dgp_method`, but they ARE executable logic in the sense that they control gate pass/fail and seed selection. None of them change the bootstrap/HAC estimation math. All of them, however, change the file's SHA-256 and therefore the manifest hash.

**Q6. How does the source manifest SHA change after runner change?** — Changing `run_ac11_confirmatory.py` changes its per-file hash in `SHA256_MANIFEST.json` line 6, which changes `_manifest_hash` (line 2), producing a new source manifest SHA different from `28913cf6…`.

**Q7. Can a Release Lock issued before remediation remain correct after source code change?** — NO. The Release Lock records `source_manifest.sha256`. If the source code changes, the manifest hash changes, and the lock's recorded manifest SHA no longer matches. The lock becomes stale. A new Release Lock must be generated against the final artifact hashes.

**Q8. Does the updated code artifact match the previously designated RC2 identity?** — NO. Changing any byte of `run_ac11_confirmatory.py` (or any other manifest file) produces a new SHA-256, meaning the artifact is no longer byte-identical to designated RC2. It is a new code identity (RC2-remediated or RC3/RC4).

**Q9. Is an additional Owner Decision needed for designating a new corrected artifact?** — YES. Per Owner Decision D1, RC2 was designated as canonical. A remediated RC2 with different file hashes is a new artifact identity requiring owner designation (OD-2 covers release authority alignment; the new code identity itself requires owner approval as it changes the designated RC2).

### 5.7 Classification

RC2 non-conformance: **VERIFIED** (seed, version, data_version, protocol, critic_signoff all wrong). Manifest identity: **VERIFIED** (8 files, run_ac11_confirmatory.py included, _manifest_hash deterministic function of per-file hashes). Release Lock alignment: **CONTRADICTED** (no lock references frozen prereg SHA or RC2 manifest SHA). Code identity change: **VERIFIED** (any change to runner changes manifest hash; new identity requires owner designation).

---

## 6. Erratum E — Condition #6 versus independent critic signoff

### 6.1 The two distinct requirements

| Requirement | Source | What it requires | Status |
|-------------|--------|------------------|--------|
| §16 condition #6: Independent self-audit confirms implementation correctness | Prereg §16 el.6, line 305 | Self-audit artifact confirming implementation correctness | **NOT SATISFIED** — no self-audit artifact found |
| §20 condition #4: Independent critic signoff = APPROVED | Prereg §20 row 4 | External critic review with verdict APPROVED | **PENDING** — Stage 1 review NOT APPROVED |

### 6.2 Evidence review

**Independent critic Stage 1 review** (`AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_INDEPENDENT_CRITIC_REVIEW_STAGE1.md`):
- Reviewer: independent methodological critic
- Date: 01.12.2026
- Object: `AC11_PATH_A_PREREGISTRATION_DRAFT.md` (DRAFT / NOT APPROVED) — **NOT v1.4.0-AC11**
- Status: **NOT APPROVED**
- Line 6: "Статус заключения: **NOT APPROVED**"
- Line 16: "Никакое confirmatory выполнение не авторизовано. Critic signoff не создаётся."
- Line 20–34: SHA-256 identity verification FAILED (expected `D59428C0…`, actual `C5E2F722…`; size mismatch 46,475 vs 60,353 bytes). Reviewer identity NOT VERIFIED.

### 6.3 Answers to Erratum E questions

**Q1. Is there a separate self-audit artifact?** — **No separate self-audit artifact was found** in the audited package. Condition #6 requires an independent self-audit confirming implementation correctness; no such artifact exists.

**Q2. Can the Stage 1 critic report perform this function?** — **No.** The Stage 1 critic review:
- Reviews a DRAFT preregistration (not v1.4.0-AC11), not the frozen preregistration.
- Has status NOT APPROVED.
- Failed SHA-256 identity verification of its own review target.
- Is an external critic review, not a self-audit of implementation correctness.
- Cannot substitute for condition #6's self-audit requirement.

**Q3. What condition #6 status is confirmed by primary artifacts?** — **NOT SATISFIED.** No self-audit artifact exists in the audited evidence.

**Q4. What evidence is necessary for #6?** — A separate self-audit artifact (independent auditor or self-audit by a party other than the code author) confirming implementation correctness of the RC2 confirmatory runner, bound to the final code hash and preregistration SHA.

**Q5. What must not be conflated with separate critic approval?** — The Stage 1 critic review (NOT APPROVED, wrong target artifact) must not be conflated with either (a) condition #6 self-audit or (b) §20 condition #4 critic signoff = APPROVED. These are three distinct artifacts/requirements.

### 6.4 Classification

Condition #6: **NOT SATISFIED** (no self-audit artifact). §20 condition #4: **PENDING** (Stage 1 critic = NOT APPROVED). These are distinct and must not be merged.

---

## 7. Erratum F — Gate critic-review artifact binding

### 7.1 What the Gate actually checks (A)

Source: `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py`, function `can_run_confirmatory`, lines 647–667:

```python
approved = [r for r in reviews if r.get("verdict") == "APPROVED"]
approved_critic_ids = {r.get("critic_id") for r in approved if r.get("critic_id")}
critic_ok = (
    bool(approved)
    and (critic_signoff == "APPROVED")
    and bool(critic_id)
    and (critic_id in approved_critic_ids)
)
```

The Gate checks:
1. `hyp.independent_reviews` contains at least one review with `verdict == "APPROVED"` (line 651).
2. `critic_signoff == "APPROVED"` passed as argument (line 657).
3. `critic_id` is non-empty (line 658).
4. `critic_id` matches at least one APPROVED review's `critic_id` (lines 652, 659).
5. `data_version` matches registered hypothesis `data_version` (lines 669–679).
6. `params` match registered hypothesis `pre_registered_params` (lines 681–691).
7. `protocol` is non-empty (lines 700–705).
8. Data source is permitted and not holdout (lines 707–714).

Fail-closed: any failed check → `GateVerdict(BLOCK, ...)`; runner raises `SystemExit` before computation (run_ac11_confirmatory.py lines 1140–1172).

### 7.2 What the Gate does NOT check (B)

| Item | Checked by Gate? | Evidence |
|------|---------------------|----------|
| `critic_id` match to APPROVED review | YES | lines 652, 659 |
| `critic_signoff == "APPROVED"` | YES | line 657 |
| Review bound to exact code hash (runner SHA-256) | NO | No hash comparison in gate code |
| Review bound to preregistration SHA-256 | NO | Gate does not hash preregistration (Stage 11 §6.2 acknowledged) |
| Timestamp on critic review | NO | No timestamp field required or checked |
| Cryptographic signature / HMAC on review | NO | No signature verification in gate code |
| Reviewer independence (external provider) | NO | No independence check in gate code |
| Review bound to hypothesis ID `AC-11-CI-COVERAGE` | Indirectly | Hypothesis must be registered; review is on hypothesis record |

### 7.3 What frozen preregistration requires (C)

Prereg v1.4.0-AC11 §20 row 4: "Independent critic signoff = APPROVED." Status: PENDING. Prereg §15 line 280: critic must be external (different model provider). Prereg §19: prohibits post-hoc changes.

### 7.4 What is additional trust-architecture recommendation (D)

| Item | Status | Basis |
|------|--------|-------|
| Cryptographic signature / HMAC on critic approval | NOT required by frozen prereg | No normative basis in v1.4.0-AC11 §16 or §20 |
| Binding review to exact code hash | NOT required by frozen prereg | Not in gate code; not in prereg |
| Binding review to preregistration SHA | NOT required by frozen prereg | Not in gate code; not in prereg |
| Timestamp on review | NOT required by frozen prereg | Not in gate code; not in prereg |

**No cryptographic signature or HMAC should be added to mandatory acceptance criteria without normative basis.** The frozen preregistration does not require these.

### 7.5 Metadata substitution vulnerability

The Gate binds `critic_id` to an APPROVED review on the hypothesis record. However:
- The Gate does not bind the review to the exact code hash or preregistration SHA.
- There is no timestamp or signature preventing review metadata from being substituted or backdated.
- An entity with write access to the hypothesis registry could potentially substitute review metadata without performing an actual independent audit.

This is a **trust-architecture gap**, not a gate code bug. It is outside the literal requirements of v1.4.0-AC11 §16/§20 but relevant to overall assurance.

### 7.6 Classification

Gate critic-signoff check: **VERIFIED** (code requires APPROVED + critic_id match). Binding to code hash/prereg SHA: **NOT PRESENT** (not in gate code, not required by prereg). Timestamp/signature: **NOT PRESENT**. Current state: `critic_signoff=None`, no APPROVED review — **BLOCKED**.

---

## 8. Erratum G — Historical task counts 278 vs 304

### 8.1 Evidence

| Item | Value | Source |
|------|-------|--------|
| Frozen v1.4.0-AC11 task count per series | 278 | Release Lock `AC11_RELEASE_LOCK.json` (task_count 278); prereg §2 element 1 (42 DGP×effect cells × methods); Stage 11 §3.2 |
| Historical Series A | 26/304 completed | Deferral Record `AC11_DEFERRAL_RECORD_20261127.md`, lines 21, 57 ("Series A 26/304 computations completed and checkpointed") |
| Historical Series A seed | `2026112703` (CONSUMED) | Deferral Record line 15 (v1.1.1-AC11); prereg §11 ("2026112703 is CONSUMED; re-use prohibited") |
| Historical Series A version | v1.1.1-AC11 | Deferral Record line 15 ("Frozen preregistration v1.1.1-AC11 is NOT rewritten") |
| Historical Series A date | 2026-11-27 | Deferral Record line 3 ("Record date: 2026-11-27"); line 49 ("Process start 2026-11-27 17:21:36 local") |
| Historical Series B | NOT STARTED | Deferral Record; Stage 11 §3.2 ("Series B never started") |
| Preregistration version for 26/304 run | v1.1.1-AC11 | Deferral Record line 15 |

### 8.2 Why 278 and 304 are not interchangeable

- **304** belongs to historical v1.1.1-AC11 Series A (seed 2026112703, consumed, 26/304 completed before deferral on 2026-11-27).
- **278** belongs to frozen v1.4.0-AC11 Confirmatory A/B (seed 555774268 / 2026112704, not yet executed).
- Different preregistration versions (v1.1.1-AC11 vs v1.4.0-AC11), different seeds (2026112703 consumed vs 555774268 fresh), different DGP×method scope (Reading B exclusions applied in v1.4.0-AC11), different confirmatory protocol.
- **278 and 304 are NOT interchangeable.** Using 304 as the v1.4.0-AC11 task count would be incorrect.

### 8.3 Current frozen v1.4.0-AC11 Confirmatory A/B status

- Confirmatory A: NOT EXECUTED (0/278). Seed 555774268 reserved, unused.
- Confirmatory B: NOT EXECUTED (0/278). Seed 2026112704 reserved, unused.
- Both blocked by §20 preconditions (Research Status PAUSED, STOP active, gate not ALLOW, critic not APPROVED).

### 8.4 Classification

Task count discrepancy: **VERIFIED** (278 in v1.4.0-AC11 / Release Lock RC3 vs 304 in historical v1.1.1-AC11 Series A). Not interchangeable. Stage 11 §3.2 correctly states "Neither Series A nor Series B executed (0/278 tasks each)" for v1.4.0-AC11, while the deferral record documents the historical 26/304 under a different version.

---

## 9. Erratum H — Source references and classification

### 9.1 §210 references in Stage 11

Stage 11 §8.2, row B4 ("Multiple-testing open items") cites: "prereg §210 (§10 summary)."

**Verification:** `AC11_PREREGISTRATION_V1_4_0_AC11.md` contains sections §0 through §20 only (document ends at line 376, §20). **There is no §210** in the frozen preregistration.

**Correct reference:** The multiple-testing policy is addressed in prereg **§10** ("Multiple-testing policy", lines 211–215), which defers to the separate document `AC11_MULTIPLE_TESTING_POLICY.md`. The correct citation is **§10**, not §210.

### 9.2 Additional consistency checks

| Item | Stage 11 claim | Primary evidence | Classification |
|------|---------------|------------------|----------------|
| §20 literal requirements | 7 preconditions listed | Prereg §20 lines 362–373 | VERIFIED (7 rows, matches Stage 11 table) |
| §210 reference | Cited in §8.2 B4 | Does not exist in prereg | **CONTRADICTED** (no §210; correct ref is §10) |
| Other binding governance | Gate, STOP, Deferral, Multiple-Testing openness, critic independence | experiment_gate.py, autonomous_stop.txt, Deferral Record, AC11_MULTIPLE_TESTING_POLICY.md | VERIFIED as Category B (binding via other documents) |
| Optional trust architecture | Release Lock, RFC3161 timestamp, Trust Root | Stage 10 OD-10/OD-11, Trust Root briefing | VERIFIED as Category C (recommendations, not §20 literal) |
| OD-1…OD-11 | Listed in Stage 11 §10 | AC11_OWNER_DECISIONS_LOG.md D1–D9 | VERIFIED (D1–D9 recorded; OD-10/OD-11 are future optional decisions) |

### 9.3 Rule applied

Additional trust-architecture recommendations (Release Lock alignment beyond §20 literal, RFC3161 timestamp, Trust Root architecture) are **NOT converted into new mandatory acceptance criteria**. They remain optional/governance measures (Category C) unless the owner formally adopts them. No new mandatory criteria are invented by this errata document.

---

## 10. Corrected recovery dependency graph

The corrected dependency order is logically non-contradictory and separates:
- Owner decision complete (governance)
- Technical task complete (implementation)
- Independent review complete (critic)
- Release identity frozen (manifest + lock)
- Gate ALLOW (system verdict)
- A authorization (owner)
- A execution (system)
- B authorization (owner)
- B execution (system)
- Final §16 PASS adjudication (external auditor)

All nine §16 criteria remain conjunctive. No partial, documented deviation, blocker record, or staging result replaces SATISFIED where frozen protocol requires PASS.

| Step | Depends on | Task | Type | Responsible | Expected artifact | Completion criterion | Blocks next? |
|------|------------|------|------|-------------|-------------------|---------------------|--------------|
| 1 | None | Owner adjudicates Reading B / §5.3 contradiction (OD-1): Option A (literal), B (addendum), or C (deviation classification) | Owner decision | Owner | Owner decision record; deviation documentation or addendum | OD-1 recorded; #9 either SATISFIED (via documented deviation honoring Reading B) or explicitly unresolved | Yes |
| 2 | Step 1 | Owner establishes release authority for v1.4.0-AC11/RC2 (OD-2); designates remediated RC2 code identity if changed | Owner decision | Owner | Release authority decision; RC2 designation confirmation | Release authority established; RC2 identity confirmed | Yes |
| 3 | Steps 1–2 | RC2 technical remediation (protocol-preserving): re-pin `confirm_A=555774268`, `code_version`/`schema_version`/`phase` → v1.4.0-AC11, Gate `data_version`/`protocol` → v1.4.0-AC11, `critic_signoff` → None→APPROVED (only after OD-3), `critic_id` set | Technical task | OpenCode (technical, no protocol change) | Remediated runner source | Seed pins correct; versions correct; gate protocol correct | Yes |
| 4 | Step 3 | Regenerate source manifest (`SHA256_MANIFEST.json`); compute new `_manifest_hash`; verify task manifest (278/series); checkpoint/resume fail-closed; serial/parallel equivalence | Technical task | OpenCode | Updated SHA256_MANIFEST.json; verification report | Manifest regenerated; task count 278; all checks pass | Yes |
| 5 | Steps 1–4 | Final source manifest generation against final artifact bytes | Technical task | OpenCode | Final SHA256_MANIFEST.json | Hashes match final bytes | Yes |
| 6 | Steps 1–5 | Independent code/protocol review by external critic; critic signoff = APPROVED (OD-3); review bound to final code hash and preregistration SHA | Independent review | Independent critic (external) | Critic review report; APPROVED signoff | Signoff = APPROVED (not self-issued; bound to reviewed artifact) | Yes |
| 7 | Steps 1–6 | Release Lock generation against final artifact hashes (prereg SHA F79AFAF6…, source manifest new hash, task_count 278) | Release identity | Owner + OpenCode | Release Lock (NOT activated) | Lock aligned to frozen prereg + final RC2 manifest | Yes |
| 8 | Step 7 | Release bundle verification: manifest hash, task count, seed allocation, no statistical changes | Technical + Owner | OpenCode + owner | Release bundle verification report | Bundle matches frozen prereg + final RC2 manifest | Yes |
| 9 | Steps 1–8 | Owner verifies all §20 preconditions (OD-4, OD-5, OD-6): Research Status lifted, STOP addressed, `can_run_confirmatory=ALLOW`, critic APPROVED, SHA recorded, RC2 designated, seeds resolved | Owner decision | Owner | Governance confirmation | All 7 §20 preconditions met | Yes |
| 10 | Step 9 | Real Gate evaluation (`ExperimentGate.can_run_confirmatory`) | Gate (system) | Gate | Gate verdict | `can_run_confirmatory = ALLOW` | Yes |
| 11 | Step 10 | Separate owner authorization for Confirmatory A (seed 555774268) | Owner authorization | Owner | Authorization record | Owner explicitly authorizes Series A | Yes |
| 12 | Step 11 | Confirmatory A execution (278 tasks, seed 555774268) | A execution | System (after gate ALLOW) | Checkpoint files, per-DGP results | 278 tasks computed; seed consumed | Yes |
| 13 | Step 12 | Separate owner authorization for Confirmatory B (seed 2026112704) | Owner authorization | Owner | Authorization record | Owner explicitly authorizes Series B | Yes |
| 14 | Step 13 | Confirmatory B execution (278 tasks, seed 2026112704) | B execution | System (after gate ALLOW) | Checkpoint files, per-DGP results | 278 tasks computed; seed consumed | Yes |
| 15 | Steps 12–14 | Independent self-audit confirms implementation correctness (condition #6) | Independent review | Independent auditor | Self-audit report | Implementation verified against final code hash | Yes |
| 16 | Steps 12–15 | Verify §16 conditions #1, #2, #7 against confirmatory results (condition #7 reading per independent adjudication) | Technical + Critic | OpenCode + critic | Condition verification report | All conditions assessed against confirmatory results | Yes |
| 17 | Step 16 | Final independent audit (external reviewer); AC-11 COMPLETED only if all 9 §16 conditions satisfied | Final adjudication | External auditor | Final audit report | AC-11 COMPLETED or FAIL | No (terminal) |

**Critical separation notes:**
- Step 3 (technical remediation) changes `run_ac11_confirmatory.py`, which changes the manifest hash (Step 4–5). The Release Lock (Step 7) must be generated AFTER the final manifest, not before.
- Step 6 (critic signoff) requires the final code to be reviewed; it cannot precede Step 5 (final manifest).
- Step 9 (owner verifies §20) requires Steps 1–8 to be complete.
- Step 10 (Gate ALLOW) is a system verdict, not an owner decision.
- Steps 11 and 13 are separate owner authorizations; A and B execution are separate system runs.
- Step 15 (self-audit #6) is distinct from Step 6 (critic signoff #4 §20).
- Step 17 (final PASS adjudication) requires ALL nine §16 conditions SATISFIED.

**PASS achievability:** Not promised. All unresolved issues (OD-1, OD-2, OD-3, condition #6 self-audit, condition #7 reading) must be resolved before PASS can be assessed.

---

## 11. Corrected owner decision list

| ID | Source requirement | Exact question to owner | Permissible options | Consequences | Blocks next stage? | OpenCode can execute without decision? |
|----|-------------------|------------------------|---------------------|--------------|-------------------|--------------------------------------|
| OD-1 | §16 el.9; §4; §5.3 | Adjudicate Reading B literal contradiction: stand on "No CI coverage computed" (document Val A/B ci_coverage as pre-Reading-B deviation) OR clarify via addendum ("No VALID/passing CI coverage computed") OR formal deviation classification? | (a) Literal; (b) Addendum; (c) Deviation classification | (a) #9 not fully honored until deviation documented; (b) reconciles via separate document if accepted; (c) names deviation precisely | Yes — #9 resolution unblocks path | NO — owner only |
| OD-2 | §20; Trust Root U6 | Establish release authority for v1.4.0-AC11/RC2; align release lock to source manifest (new hash after remediation), prereg `F79AFAF6…`, task_count 278? Designate remediated RC2 as new code identity if changed? | (a) Align and establish; (b) decline | (a) Enables confirmatory; (b) path remains blocked | Yes — release authority | NO — owner only |
| OD-3 | §20 row 4 | Appoint independent critic and obtain signoff = APPROVED before confirmatory? | (a) Appoint + approve; (b) not yet | (a) Required for `can_run_confirmatory=ALLOW`; (b) blocks | Yes | NO — external critic |
| OD-4 | §20 row 1 | Lift Research Status from PAUSED? | (a) Lift (with critic + governance); (b) keep PAUSED | (a) Required for confirmatory; (b) blocks | Yes | NO — owner + governance |
| OD-5 | §20 row 2 | Address `autonomous_stop.txt = STOP` per governance? | (a) Address per governance; (b) keep STOP | (a) Required; (b) `enforce_stop` halts execution | Yes | NO — owner/governance |
| OD-6 | §20 row 3 | Authorize `can_run_confirmatory = ALLOW` after all preconditions met? | (a) ALLOW; (b) NOT ALLOW | (a) Gate passes; (b) BLOCK | Yes | NO — gate result after preconditions |
| OD-7 | Multiple Testing Open Decision §6 | Select S-01 mode (descriptive-only / claim-bearing TOST+FWER / simultaneous bands)? | (a) Descriptive-only; (b) claim-bearing TOST+FWER; (c) simultaneous bands | (a) No validity claim; (b)/(c) changes acceptance criterion → requires prereg amendment | Yes (if claim-bearing) | NO — owner + methodologist |
| OD-8 | Same doc §6 | Select equivalence margin δ (if TOST+FWER)? | (a) Pre-register δ value; (b) not select | (a) Changes acceptance criterion → new prereg version; (b) descriptive-only | Yes (if claim-bearing) | NO — owner + statistical expert |
| OD-9 | Same doc §6 | Establish claim-bearing family F composition + family_size? | (a) Define F; (b) not establish | (a) Changes acceptance criterion; (b) descriptive-only | Yes (if claim-bearing) | NO — owner + methodologist |
| OD-10 | M-3/G-3 | Obtain external trusted timestamp (RFC3161 TSA / OpenTimestamps) on preregistration SHA-256? | (a) Obtain timestamp; (b) documented waiver | (a) Strengthens provenance; (b) less evidence | No (not in §20 literally) | NO — owner / external TSA |
| OD-11 | Trust Root E.1–E.11 | Deploy trust-root architecture (key, anchor, broker, execution authorization, consumed-ID ledger, runtime time, revocation)? | (a) Deploy; (b) defer | (a) Required for trusted execution path; (b) statistical route possible without it | No (not §20 literal) | NO — owner |

**Decisions already made (not OpenCode's role):** D1 (RC2 canonical) DONE — but remediated RC2 would be a new identity requiring OD-2; D2 (v1.4.0-AC11 preregistration) DONE; D3 (Reading B adopted) DONE — but §5.3 literal text needs OD-1 clarification; D4 (12-method set) DONE; D5 (documented blockers) DONE; D6 (seed allocation 555774268 / 2026112704) DONE.

**Change of designated RC2 requires owner approval:** If Step 3 remediation changes any byte of `run_ac11_confirmatory.py` or other manifest files, the RC2 code identity changes (new SHA-256, new manifest hash). This is NOT an unconditional technical operation; it requires OD-2 (owner designation of new code identity and release authority).

---

## 12. Evidence index with exact source paths, SHA-256, GitHub commits, lines, keys, timestamps

| # | Evidence | Path | Hash / Key | What it confirms |
|---|----------|------|------------|------------------|
| E1 | Frozen preregistration v1.4.0-AC11 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_PREREGISTRATION_V1_4_0_AC11.md` | SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | §4 Reading B (line 131); §5.1 classifications (lines 147–152); §5.3 (line 162); §6 matrix (line 175); §7 phases (lines 181–186); §10 multiple testing (lines 211–215); §11 seeds (lines 221–246); §13 checkpoint (lines 255–263); §14 SHA fixation (lines 266–272); §16 conditions (lines 285–309); §19 prohibited (lines 345–358); §20 preconditions (lines 362–372). **No §210 exists** (document ends at §20, line 376). |
| E2 | Preregistration SHA record | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_PREREGISTRATION_SHA256.txt` | SHA-256 `F79AFAF6…` on line 10; file SHA-256 `34EB3E4C6C43EF0BED1053875AF7BE9EE5DAD0C53A5F6E7E183E22E195F7F419` | Date fixed: 2026-11-29 (UTC); SHA recorded before confirmatory; bound to RC2 manifest `28913cf6…` |
| E3 | RC2 serial runner | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\run_ac11_confirmatory.py` | Lines 2 (v1.1.1-AC11 docstring), 8–9 (confirm_A=2026112703 WRONG, confirm_B=2026112704 ✓), 1148 (data_version v1.3.0-AC11 WRONG), 1154 (protocol v1.3.0 WRONG), 1156 (critic_signoff=None WRONG), 1157 (critic_id=None WRONG), 237–335 (DGP_SIZE_VALID_CI, 278/series per Stage 11 §3.2) | RC2 non-conformance to frozen v1.4.0-AC11 |
| E4 | RC2 source manifest | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\SHA256_MANIFEST.json` | Line 2: `_manifest_hash = 28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`; line 6: `run_ac11_confirmatory.py: f9601335…` | RC2 code manifest hash; 8 files; run_ac11_confirmatory.py included |
| E5 | RC2 shared orchestration | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\ac11_runner_common.py` | Lines 118–125 (build_full_compute_list); line 560 (enforce_stop); lines 230–231 (comp_seed formula) | Fail-closed checkpoint; STOP enforcement |
| E6 | RC2 manifest generator (legacy) | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\make_manifest.py` | Lines 5–12 (6 files, different from authoritative 8); lines 23–28 (_manifest_hash formation algorithm); line 13 (different staging dir) | Legacy helper, NOT canonical runtime; _manifest_hash = SHA-256 of sorted per-file digests + null bytes |
| E7 | Experiment Gate | `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` | Lines 648–667 (critic_signoff requires APPROVED + critic_id match); lines 669–714 (data_version, params, protocol, source); lines 1140–1172 (runner gate call → SystemExit on BLOCK) | Gate would BLOCK under current state; no hardcoded-APPROVED bypass; no code-hash or prereg-SHA binding |
| E8 | Validation A AC-N12 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\C_statistical_evidence\validation_A\dgp_AC-N12.json` | Line 6: seed `2026112502`; line 20: `generated_at` 2026-11-25T20:26:43Z; line 60410: `ci_coverage` {90%: 0.8735, 95%: 0.9297, 99%: 0.9784} for hac_fixed_lag; line 60402: `hac_prewhiten` applicable=true, size_valid=false, NO ci_coverage | ci_coverage EXISTS on AC-N12 (Validation A); generated 25 Nov 2026 under v1.1.0-FIXED; internal inconsistency |
| E9 | Validation A AC-P10 β₁=0.4 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\C_statistical_evidence\validation_A\dgp_AC-P10_beta1_0.4.json` | Line 60501: `ci_coverage` {90%: 0.8711, 95%: 0.9272, 99%: 0.9826} for hac_fixed_lag; line 60494: `size_valid`: false | ci_coverage EXISTS on AC-P10 (Validation A); all FAIL bands |
| E10 | Validation B AC-N12 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\C_statistical_evidence\validation_B\dgp_AC-N12.json` | Line 6: seed `2026112503`; line 20: `generated_at` 2026-11-26T12:18:36Z; line 60410: `ci_coverage` {90%: 0.8691, 95%: 0.9268, 99%: 0.9799} for hac_fixed_lag | ci_coverage EXISTS on AC-N12 (Validation B); generated 26 Nov 2026 |
| E11 | Validation B AC-P10 β₁=0.4 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\C_statistical_evidence\validation_B\dgp_AC-P10_beta1_0.4.json` | Line 60501: `ci_coverage` {90%: 0.8713, 95%: 0.9310, 99%: 0.9817} for hac_fixed_lag | ci_coverage EXISTS on AC-P10 (Validation B); all FAIL bands |
| E12 | Validation runner (staging) | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\staging_code\runner_ac_ci.py` | Lines 64–75 (seeds 2026112502/2026112503; phase "AC-11 CI coverage"); lines 22–27 (outputs ci_coverage_validation_A/B.json); docstring (v1.1.0-FIXED §12) | Validation runner, not confirmatory; development/validation phase |
| E13 | Release lock main | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\release_lock_seed_provenance\AC11_RELEASE_LOCK.json` | `lock_version` v1.4.1-rc3; `protocol_version` v1.4.1-RC3-DRAFT; prereg SHA `92ce9ada…`; source manifest `e86c052e…`; task_count 278 | No lock aligns with v1.4.0-AC11/RC2 |
| E14 | Release lock RC3 variant | `...release_lock_seed_provenance\AC11_RELEASE_LOCK_RC3.json` | prereg SHA `01b9982a…` (DIFFERENT from E13); source manifest `b7cb6203…`; task_count 278 | Two RC3 locks internally inconsistent |
| E15 | Release lock RC4 | `...release_lock_seed_provenance\AC11_RELEASE_LOCK_RC4.json` | `lock_version` v1.4.1-rc4; prereg SHA `663be968…`; source manifest `0ab566bf…`; task_count 275; `confirmatory_use_prohibited`: true | Diagnostic variant; non-confirmatory |
| E16 | STOP file | `D:\ft_userdata\user_data\autonomous_stop.txt` | Content `STOP`, 6 bytes; SHA-256 `61178BCE3FE449D77FB07ECAC554330754DD70765362506D08579DF57128D796` | STOP enforced; `enforce_stop` raises `StopEnforced` |
| E17 | Independent critic Stage 1 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_INDEPENDENT_CRITIC_REVIEW_STAGE1.md` | Line 6: NOT APPROVED; line 5: DRAFT target (not v1.4.0-AC11); lines 20–34: SHA-256 mismatch (expected D59428C0…, actual C5E2F722…) | Critic signoff pending; review target not v1.4.0-AC11; identity not verified |
| E18 | Owner decisions log | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_OWNER_DECISIONS_LOG.md` | Line 5: date 2026-11-29; D3 lines 58–73 (Reading B adopted); D1–D9 entries; governance preconditions summary lines 188–201 | Owner decisions recorded; critic PENDING; Research Status PAUSED; can_run_confirmatory NOT ALLOW |
| E19 | Deferral record | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_DEFERRAL_RECORD_20261127.md` | Line 3: record date 2026-11-27; line 15: v1.1.1-AC11 not rewritten; line 21: Series A 26/304; line 57: checkpoint 18:50:04; Series B NOT STARTED | Historical 26/304 under v1.1.1-AC11, seed 2026112703 consumed |
| E20 | Multiple testing open decision | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_MULTIPLE_TESTING_OPEN_DECISION.md` | §5 options (TOST δ / Holm-Bonferroni / descriptive-only); §6 open items | S-01/δ/F not selected; changes acceptance criterion → new prereg if claim-bearing |
| E21 | GITHUB repo HEAD | `D:\ft_userdata\GITHUB` | Commit `ef46cdea` (origin/main HEAD, 18:30:28); `c0937e5a` (Stage 10, 17:52:34); `b41ba456` (Stage 8, 17:16:52); local `1b9f244` (17:45:40, NOT on origin/main); `git log main..origin/main` and `git log origin/main..main` divergence | Stage 11 §2 claim that 1b9f244 is remote HEAD is CONTRADICTED; local/remote HEAD must be documented separately |
| E22 | Git commit 1211e6a | `D:\ft_userdata\GITHUB` | 2026-12-03 16:52:00 +0300; contains Validation A/B JSON + frozen preregistration + SHA-256 record | All key artifacts committed to git at same time; does not establish computation order (generated_at timestamps do) |

---

## 13. Explicit no-change confirmation

**Confirmed read-only compliance:**
- No Confirmatory A/B executed; seeds `555774268` and `2026112704` NOT consumed; no replacement seeds generated.
- Protected Holdout not opened; Phase G not accessed.
- `autonomous_stop.txt` NOT modified (content `STOP`, 6 bytes).
- Research Status NOT changed (PAUSED).
- `can_run_confirmatory` NOT changed (NOT ALLOW).
- Experiment Gate / HoldoutGuard NOT changed.
- Frozen preregistration v1.4.0-AC11 NOT modified (SHA-256 `F79AFAF6…` confirmed).
- No Release Lock created or altered.
- Stage 8, 9, 10, 11 NOT edited, rewritten, or republished.
- RC2 runner, Gate, HoldoutGuard, and other source code NOT modified (read-only inspection only).
- SHA-256 hashes computed only in read-only mode (verification of existing hashes; no new manifest or runner files created).
- No GitHub push performed by this document (publication is a separate step, if authorized).
- No PASS claimed based on documentation, staging, or Validation A/B.
- All investigation was read-only against primary source code, primary artifacts, governance records, and package evidence.

---

## 14. End of Stage 12 errata

Stage 12 is a separate errata document. Stage 11 remains unedited. No technical remediation of RC2, no Confirmatory A/B execution, and no publication beyond this report are authorized by this document. Confirmatory work remains NO-GO until separate owner decision and successful passage of all frozen preconditions.