# HYBRID 3.0 — STAGE 13: FINAL NORMATIVE RECONCILIATION & AC-11 PASS PATH VALIDATION

**Project:** HYBRID 3.0 — Phase AC-11 CI Coverage Confirmatory Validation  
**Report:** `D:\ft_userdata\AC11_STAGE13_FINAL_NORMATIVE_RECONCILIATION_AND_PASS_PATH_AUDIT.md`  
**Package under audit:** `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\`  
**Date:** 2026-12-03  
**Mode:** STRICT READ-ONLY independent forensic audit  
**Frozen protocol:** preregistration v1.4.0-AC11 — NOT modified, NOT to be modified by this document  
**Stop file:** `user_data/autonomous_stop.txt` = `STOP` (6 bytes) — confirmed unmodified  
**Seeds:** `555774268` and `2026112704` — NOT consumed, NOT generated, NOT spent  

---

## 1. Executive Verdict

**No scientifically and technically valid execution path to the original AC-11 PASS under frozen preregistration v1.4.0-AC11 currently exists.** The route remains BLOCKED at multiple independent layers. This Stage 13 audit is forensic and read-only; it does not execute confirmatory calculations, create a Release Lock, change governance, or adjudicate owner decisions.

### Summary of condition statuses

| §16 Condition | Status |
|---|---|
| #1 CI coverage for HAC + bootstrap + wild-bootstrap on all size-valid DGPs | NOT SATISFIED |
| #2 All three CI levels within MC CI of nominal for each passing method×DGP | NOT SATISFIED |
| #3 Both Confirmatory A and B computed | NOT SATISFIED |
| #4 Methods and parameters fixed BEFORE confirmatory | SATISFIED |
| #5 SHA-256 fixed BEFORE confirmatory | SATISFIED |
| #6 Independent self-audit confirms implementation correctness | NOT SATISFIED |
| #7 HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP | SCIENTIFICALLY UNCERTAIN |
| #8 Genuine failures documented as blockers with evidence | SATISFIED |
| #9 Reading B selection for AC-N12/AC-P10 recorded and honored | SATISFIED |

| §20 Precondition | Status |
|---|---|
| #1 Research Status lifted from PAUSED | NOT DONE |
| #2 `autonomous_stop.txt` addressed per governance | NOT DONE |
| #3 `can_run_confirmatory = ALLOW` | NOT DONE |
| #4 Independent critic signoff = APPROVED | PENDING |
| #5 Preregistration v1.4.0-AC11 SHA-256 recorded | DONE |
| #6 Canonical code RC2 designated | DONE (but remediated code = new identity) |
| #7 Seed allocation resolved (555774268 / 2026112704) | DONE |

**Key correction from Stage 12:** Condition #9 is SATISFIED (not PARTIALLY CONTRADICTED / OWNER DECISION REQUIRED). Reading B is recorded in §4/§5.3/D3 and honored prospectively in the frozen `DGP_SIZE_VALID_CI` (AC-N12/AC-P10 excluded). The four historical `ci_coverage` entries predate Reading B (computed 25–26 Nov 2026 under v1.1.0-FIXED/v1.3.0-AC11; Reading B adopted 29 Nov 2026) and do not violate the frozen rule. Owner Decision OD-1 remains advisable for provenance clarity but is not a normative prerequisite for #9.

**GO/NO-GO for confirmatory execution: NO-GO.** Confirmatory A/B must NOT be executed under the current state. Seeds `555774268` and `2026112704` must NOT be consumed.

---

## 2. Stage 11/12 GitHub Provenance Correction (Erratum A)

### 2.1 Corrected chronology

Using commit parent relationships, Git author dates, and `git log main..origin/main` / `git log origin/main..main` divergence analysis on the local clone `D:\ft_userdata\GITHUB` (remote `origin` = `https://github.com/Mark1l888/GITHUB.git`):

| # | Element | Commit SHA | Author date (+0300) | Branch presence |
|---|---|---|---|---|
| 1 | Remote `main` immediately BEFORE Stage 11 publication | `c0937e5a08fa4eeccb74dc026d7f7580d3bb75a5` | 2026-12-03 17:52:34 | `remotes/origin/main` (Stage 10) |
| 2 | Stage 11 commit and its actual parent | `ef46cdea18a0818606d239f8ff57f437352b819d` ← `c0937e5a...` | 2026-12-03 18:30:28 | `remotes/origin/main` (HEAD after Stage 11) |
| 3 | Remote `main` immediately AFTER Stage 11 publication | `ef46cdea18a0818606d239f8ff57f437352b819d` | 2026-12-03 18:30:28 | `remotes/origin/main` (HEAD) |
| 4 | Local-only `1b9f244` | `1b9f2449fb1cdf7aba678710d24192bcca23e285` | 2026-12-03 17:45:40 | `* main` (local only, NOT on origin/main) |
| 5 | Stage 12 publication commit | `db67c64c4a909522e844b03250c536bb6c664168` ← `ef46cdea...` | 2026-12-03 18:49:56 | `remotes/origin/main` (current HEAD) |

### 2.2 Verification of commit parent relationships

- `git show -s --format="%H %P %ai %s" db67c64...` → parent = `ef46cdea18a0818606d239f8ff57f437352b819d` (Stage 11)
- `git show -s --format="%H %P %ai %s" ef46cdea...` → parent = `c0937e5a08fa4eeccb74dc026d7f7580d3bb75a5` (Stage 10)
- `git log main..origin/main --oneline` returns three commits: `ef46cdea`, `c0937e5a`, `b41ba456` — exist on `origin/main` but NOT on local `main`
- `git log origin/main..main --oneline` returns one commit: `1b9f244` — exists on local `main` but NOT on `origin/main`
- Current `origin/main` HEAD = `db67c64c4a909522e844b03250c536bb6c664168` (Stage 12, now published)

### 2.3 Classification

Stage 11 §2's claim that `1b9f244` is "GitHub repository HEAD at time of audit" is **CONTRADICTED**. `1b9f244` is a local-only commit that was never pushed to `origin/main`. The remote HEAD at Stage 11 preparation was `c0937e5a` (Stage 10); immediately after Stage 11 publication it was `ef46cdea` (Stage 11); it is now `db67c64` (Stage 12). Local and remote HEAD must be documented as distinct fields.

---

## 3. Reading B Chronology and Final Normative Interpretation

### 3.1 Verified chronology

| Event | Exact timestamp/date | Source | Confidence |
|---|---|---|---|
| Validation A generation | 2026-11-25T20:26:43Z | `generated_at` field in `C_statistical_evidence/validation_A/dgp_AC-N12.json`, line 20; seed `2026112502` | VERIFIED |
| Validation B generation | 2026-11-26T12:18:36Z | `generated_at` field in `C_statistical_evidence/validation_B/dgp_AC-N12.json`, line 20; seed `2026112503` | VERIFIED |
| D3 Reading B adoption | 2026-11-29 | `AC11_OWNER_DECISIONS_LOG.md`, Entry D3 lines 58–73 | VERIFIED (document date) |
| v1.4.0-AC11 prereg freeze | 2026-11-29 | `AC11_PREREGISTRATION_V1_4_0_AC11.md`, line 5 ("Date: 2026-11-29"); line 8 ("FROZEN") | VERIFIED |
| Prereg SHA-256 fixation | 2026-11-29 (UTC) | `AC11_PREREGISTRATION_SHA256.txt`, line 10 | VERIFIED |
| All files committed to git | 2026-12-03 16:52:00 +0300 | Git commit `1211e6a` | VERIFIED |
| Stage 12 publication | 2026-12-03 18:49:56 +0300 | Git commit `db67c64` on `origin/main` | VERIFIED |

### 3.2 Validation A/B `ci_coverage` entries — provenance

| File | Method | 90% | 95% | 99% | All FAIL bands |
|---|---|---|---|---|---|
| `validation_A/dgp_AC-N12.json` line 60410 | hac_fixed_lag | 0.8735 | 0.9297 | 0.9784 | Yes |
| `validation_B/dgp_AC-N12.json` line 60410 | hac_fixed_lag | 0.8691 | 0.9268 | 0.9799 | Yes |
| `validation_A/dgp_AC-P10_beta1_0.4.json` line 60501 | hac_fixed_lag | 0.8711 | 0.9272 | 0.9826 | Yes |
| `validation_B/dgp_AC-P10_beta1_0.4.json` line 60501 | hac_fixed_lag | 0.8713 | 0.9310 | 0.9817 | Yes |

All four entries were computed under `runner_ac_ci.py` (staging code, NOT RC2 canonical runner), per preregistration v1.1.0-FIXED §12, with seeds `2026112502` / `2026112503`, phase `"AC-11 CI coverage"`. They are **historical validation artifacts, NOT creditable as AC-11 confirmatory coverage**.

### 3.3 Normative interpretation

Four distinct temporal/procedural contexts are distinguished:

1. **Historical results under v1.1.0-FIXED / v1.3.0-AC11** (25–26 Nov 2026): computed before Reading B existed; not governed by v1.4.0-AC11.
2. **D3 adoption of Reading B** (29 Nov 2026): owner decision recorded in Owner Decisions Log; Reading B selection recorded in prereg §4 line 131 and §5.3 line 162.
3. **Prospective execution under frozen v1.4.0-AC11**: `DGP_SIZE_VALID_CI` excludes AC-N12 and AC-P10 entirely; no CI coverage computed for them under the frozen protocol.
4. **Future Confirmatory A/B calculations**: not yet executed; blocked by §20 preconditions.

**Conclusion:** The four historical `ci_coverage` entries were computed 3–4 days before Reading B was adopted and before v1.4.0-AC11 was frozen. They do not constitute a Reading B violation at execution time. Stage 11's literal text-vs-artifact comparison is accurate under the frozen v1.4.0-AC11, but omits the critical provenance fact. Condition #9 is **SATISFIED** (see Section 4).

---

## 4. Condition #9 Status Adjudication Analysis

### 4.1 Frozen protocol text

Preregistration v1.4.0-AC11 §16 element 9 (line 309):

> "The Reading B selection for AC-N12/AC-P10 is recorded and honored."

### 4.2 Separate evaluation of A–E

**A. Is Reading B recorded?**  
**YES.** Recorded in three places:
- §4 line 131: "Reading B is adopted. AC-N12 and AC-P10 are documented statistical limitations (blockers): ALL METHODS SIZE_INVALID or METHOD_INAPPLICABLE. No CI coverage is computed for AC-N12/AC-P10."
- §5.3 line 162: "No CI method achieves valid coverage on AC-N12 at n=300. All methods classified SIZE_INVALID or METHOD_INAPPLICABLE on AC-N12 and AC-P10. No CI coverage computed for these DGPs."
- Owner Decisions Log Entry D3 lines 58–73: "Option taken: Reading B."

**B. Does the frozen v1.4.0 task inventory honor it prospectively?**  
**YES.** Source-level verification of both serial and parallel runners confirms:
- `DGP_SIZE_VALID_CI` contains exactly 35 entries (DGP×kind×beta1 cells).
- AC-N12 is **absent** (all methods SIZE_INVALID / METHOD_INAPPLICABLE; entries intentionally omitted, lines 332–335).
- AC-P10 is **absent** (maps to AC-N12; coverage NOT computed; documented blocker, lines 547–550).
- AC-P9 is **absent** (descriptive only, not in coverage acceptance, line 547).
- Both `run_ac11_confirmatory.py` (line 237) and `run_ac11_confirmatory_parallel.py` (line 421) have identical `DGP_SIZE_VALID_CI`.
- Task count: 278 per series independently verified (Section 9).

No current frozen task can compute CI coverage for AC-N12 or AC-P10. Reading B is honored prospectively.

**C. Do historical validation entries predate the rule and belong to an earlier protocol?**  
**YES.** The four `ci_coverage` entries were computed:
- Validation A: 2026-11-25T20:26:43Z, seed `2026112502`, per v1.1.0-FIXED §12
- Validation B: 2026-11-26T12:18:36Z, seed `2026112503`, per v1.1.0-FIXED §12
- Reading B (D3) adopted: 2026-11-29
- v1.4.0-AC11 frozen: 2026-11-29

The computations predate Reading B by 3–4 days and were executed under a different protocol (v1.1.0-FIXED/v1.3.0-AC11), not v1.4.0-AC11.

**D. Does the continued presence of those historical entries in the evidence package itself violate the frozen rule?**  
**NO.** The frozen rule governs the v1.4.0-AC11 confirmatory protocol prospectively. Historical artifacts from a different protocol, computed before the rule existed, do not violate it. Reading B is "honored" because the frozen v1.4.0-AC11 task inventory excludes AC-N12/AC-P10 and will not compute CI coverage for them. The historical entries are clearly identifiable as pre-Reading-B, non-confirmatory, non-creditable artifacts.

**E. Is an owner addendum or formal deviation classification actually required?**  
**NOT REQUIRED for #9 to be SATISFIED**, but advisable for provenance completeness. OD-1 (owner classification of historical entries as pre-Reading-B deviations) is recommended to eliminate any ambiguity in the artifact record, but the frozen protocol's "recorded and honored" elements are both satisfied by existing primary artifacts.

### 4.3 Final classification

**Condition #9: SATISFIED.**

Reading B is recorded (§4, §5.3, D3) and honored prospectively (frozen `DGP_SIZE_VALID_CI` excludes AC-N12/AC-P10). The four historical `ci_coverage` entries predate the rule, belong to v1.1.0-FIXED/v1.3.0-AC11, and do not violate the frozen v1.4.0-AC11 rule. OD-1 remains advisable for provenance documentation but is not a normative prerequisite for #9.

---

## 5. Authoritative Eight-File Manifest Derivation and Independent Hash Verification

### 5.1 Exact authoritative list of eight files

From `SHA256_MANIFEST.json` (`D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\SHA256_MANIFEST.json`), confirmed by Owner Decision D7:

| # | File | Role |
|---|---|---|
| 1 | `ac11_runner_common.py` | Shared orchestration (task identity, fail-closed checkpoint, STOP enforcement) |
| 2 | `dev_tasks.py` | Development task subset (18-task dev benchmark, NOT confirmatory) |
| 3 | `dgp_ac.py` | DGP generator functions and kwargs |
| 4 | `run_ac11_confirmatory.py` | Serial confirmatory runner |
| 5 | `run_ac11_confirmatory_parallel.py` | Parallel confirmatory runner |
| 6 | `run_main_wrapper.py` | Main wrapper entrypoint |
| 7 | `stats_ac.py` | Original HAC estimation (unchanged) |
| 8 | `stats_ac_ci.py` | Staging CI functions |

`make_manifest.py` is a **legacy standalone helper** (lists 6 files, targets a different staging directory), NOT part of the canonical runtime, correctly excluded from the source manifest (D7).

### 5.2 Exact per-file hashes (independently verified)

All eight per-file SHA-256 hashes were independently recomputed by reading each source file in binary mode and computing SHA-256:

| File | SHA-256 (independently verified) | Matches manifest? |
|---|---|---|
| `ac11_runner_common.py` | `df4ca44cd03b13cdf6060959b3f0616971725ba29fa855f1e1edbb9716197da2` | YES |
| `dev_tasks.py` | `0088ce796f4b4f25e054a6f2a92ee63cfa922b7aaa3405abde47ee3dd2e56a47` | YES |
| `dgp_ac.py` | `dd2aa58c279e5a5fb6c7f8c85f8513361a8f642c3d3b473340b47698d0644e82` | YES |
| `run_ac11_confirmatory.py` | `f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec` | YES |
| `run_ac11_confirmatory_parallel.py` | `88e1d4f4ccff43dcd8bf5732b523b4df7626a799f4ed2c22aad21df8760ee9f0` | YES |
| `run_main_wrapper.py` | `52d234be034c2b639c5cdf941f3e6058b0a6c2c5dc17aeb04e6b8d22872c8345` | YES |
| `stats_ac.py` | `f04913420cf597217c52a53ecab2780c296d9304d3e9cdd827a0fcfb1ec1dace` | YES |
| `stats_ac_ci.py` | `c2840c370518109c43d58e69a2ac214d32c8469e58c9dbd9ae82c8c0e6c2436e` | YES |

### 5.3 Exact `_manifest_hash` derivation algorithm

The `_manifest_hash` is computed as:
1. Sort the 8 per-file hex digests alphabetically by filename.
2. Concatenate each hex digest (UTF-8 encoded) followed by a null byte (`b"\0"`).
3. Compute SHA-256 of the resulting byte sequence.

This matches the algorithm in `make_manifest.py` lines 23–28 (legacy helper) but is applied to the authoritative 8-file set in `SHA256_MANIFEST.json`.

### 5.4 Independent reproduction of `28913cf6…`

**VERIFIED.** Independently recomputed `_manifest_hash` from the 8 per-file hashes:

```
Computed _manifest_hash: 28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba
Recorded _manifest_hash:  28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba
Match: True
```

The reported `28913cf6…` can be independently reproduced from the eight source file hashes.

### 5.5 Preregistration SHA-256 (independently verified)

```
Computed prereg SHA-256: f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e
Recorded prereg SHA-256: F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E
Match: True
```

### 5.6 Release Lock alignment

None of the three release locks reference the frozen preregistration SHA `F79AFAF6…` or the RC2 source manifest SHA `28913cf6…`:

| Release Lock | prereg SHA | source manifest SHA | task_count | Aligns with v1.4.0-AC11/RC2? |
|---|---|---|---|---|
| `AC11_RELEASE_LOCK.json` | `92ce9ada…` (v1.4.1-RC3-DRAFT) | `e86c052e…` | 278 | NO |
| `AC11_RELEASE_LOCK_RC3.json` | `01b9982a…` (v1.4.1-RC3-DRAFT variant) | `b7cb6203…` | 278 | NO (internally inconsistent) |
| `AC11_RELEASE_LOCK_RC4.json` | `663be968…` (v1.4.1-RC4-DRAFT) | `0ab566bf…` | 275 | NO (`confirmatory_use_prohibited=true`) |

**Release authority is BLOCKED.** No lock aligns with frozen v1.4.0-AC11/RC2.

### 5.7 `run_ac11_confirmatory.py` changes and manifest identity

Changing any byte of `run_ac11_confirmatory.py` changes its per-file SHA-256 in `SHA256_MANIFEST.json`, which changes `_manifest_hash`, producing a new source manifest SHA different from `28913cf6…`. This is a **code identity change**, not a metadata-only operation. A new Release Lock must be generated against the final manifest after all code changes.

---

## 6. RC2 Code Identity and Owner Designation Requirements

### 6.1 Current RC2 non-conformance (verified by read-only inspection)

`run_ac11_confirmatory.py` (RC2) vs frozen v1.4.0-AC11 requirements:

| Field | Current RC2 value | Required by v1.4.0-AC11 | Conformance |
|---|---|---|---|
| Docstring version | `v1.1.1-AC11` (line 2) | `v1.4.0-AC11` | NON-CONFORMANT |
| `confirm_A` seed | `2026112703` (line 126) | `555774268` | NON-CONFORMANT (consumed seed) |
| `confirm_B` seed | `2026112704` (line 127) | `2026112704` | CONFORMANT |
| `code_version` | `v1.3.0-AC11-rc1` (line 145) | `v1.4.0-AC11` | NON-CONFORMANT |
| `schema_version` | `v1.3.0-AC11-rc2` (line 146) | `v1.4.0-AC11` | NON-CONFORMANT |
| Gate `data_version` | `"v1.3.0-AC11"` (line 1148) | `"v1.4.0-AC11"` | NON-CONFORMANT |
| Gate `protocol` | `"AC11_PREREGISTRATION_V1_3_0_AC11.md"` (line 1154) | `"AC11_PREREGISTRATION_V1_4_0_AC11.md"` | NON-CONFORMANT |
| Gate `critic_signoff` | `None` (line 1156) | `APPROVED` (with critic_id) | NON-CONFORMANT |
| Gate `critic_id` | `None` (line 1157) | Non-empty, matching APPROVED review | NON-CONFORMANT |

The parallel runner `run_ac11_confirmatory_parallel.py` has identical non-conformances (confirm_A seed `2026112703`, versions `v1.3.0-AC11-parallel-rc1` / `v1.3.0-AC11-parallel-rc2`).

### 6.2 Owner designation requirements

Per Owner Decision D1, RC2 was designated as canonical code. Any byte change to `run_ac11_confirmatory.py` or any other manifest file produces a new SHA-256, meaning the artifact is **no longer byte-identical to designated RC2**. It is a new code identity requiring owner designation (OD-2 covers release authority alignment; the new code identity itself requires owner approval).

**Code identity changes are NOT unconditional routine fixes.** D1 designated RC2. Remediated code constitutes a new designated code identity and requires owner approval.

---

## 7. Correct Critic Approval Workflow

### 7.1 Gate logic (verified in `experiment_gate.py`, lines 647–667)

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

The Gate requires ALL of:
1. `hyp.independent_reviews` contains at least one review with `verdict == "APPROVED"`
2. `critic_signoff == "APPROVED"` passed as argument
3. `critic_id` is non-empty
4. `critic_id` matches at least one APPROVED review's `critic_id`

### 7.2 What the Gate does NOT check (verified)

| Item | Checked? | Basis |
|---|---|---|
| Review bound to exact code hash | NO | No hash comparison in gate code |
| Review bound to preregistration SHA | NO | Gate does not hash preregistration |
| Timestamp on critic review | NO | No timestamp field required or checked |
| Cryptographic signature / HMAC | NO | No signature verification |
| Reviewer independence (external provider) | NO | No independence check in gate code |

### 7.3 Current state (verified)

- `critic_signoff = None` (runner line 1156)
- `critic_id = None` (runner line 1157)
- Stage 1 critic review: **NOT APPROVED**, wrong target (DRAFT not v1.4.0-AC11), SHA-256 identity verification FAILED
- Gate would BLOCK under current state

### 7.4 Correct implementation

- `critic_signoff="APPROVED"` can only be supplied after a genuine independent critic approval exists
- `critic_id` must match the APPROVED review record
- Approval must not be generated by modifying a string literal
- No self-approval; no synthetic or backdated approval
- The review should be loaded dynamically from the registry, not embedded in runner source
- Any extra review-to-code-hash binding is additional trust architecture unless required by frozen protocol

### 7.5 Classification

**NOT hardcoded.** The `critic_signoff → None→APPROVED` notation in Stage 12's recovery graph describes a state transition (from None to APPROVED), not a code change that hardcodes `"APPROVED"`. The correct workflow requires a genuine independent critic to produce an APPROVED review in the registry, then the runner supplies `critic_signoff="APPROVED"` with the matching `critic_id` as arguments to the Gate.

---

## 8. Exhaustive Condition #6 Evidence Assessment

### 8.1 Frozen protocol text

Preregistration v1.4.0-AC11 §16 element 6 (line 306):

> "Independent self-audit confirms implementation correctness."

### 8.2 Evidence search results

An exhaustive search was conducted across the package and relevant project directories:

| Location searched | Result |
|---|---|
| `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\` | No self-audit artifact found |
| `AC11_PASS_RECOVERY_AUDIT_PACKAGE\A_final_documents\` | No self-audit artifact found |
| Previous Stage 1–10 audit reports | No independent implementation self-audit found |
| AC-1 through AC-10 completion evidence | No self-audit artifact found |
| RC2 implementation reviews | No self-audit artifact found |
| Test reports (`test_release_lock.py`, `test_manifest_gate.py`) | Structural tests only; no self-audit of implementation correctness |
| Manifest verification reports | Hash verification only; no self-audit |
| Independent audit records | Stage 1 critic review exists but is NOT APPROVED and wrong target |
| Reports explicitly confirming implementation correctness | None found |

### 8.3 Distinction A vs B

**A. No file with a dedicated self-audit filename exists.** — TRUE. No file named `self-audit*`, `implementation_audit*`, `code_self_audit*`, etc. was found.

**B. No qualifying evidence of an independent implementation self-audit exists.** — TRUE. No artifact confirms that an independent auditor (or a party other than the code author) reviewed the RC2 confirmatory runner's implementation correctness, bound to the final code hash and preregistration SHA.

These are **not equivalent**. The absence of a particular filename does not by itself prove the absence of qualifying evidence; however, no qualifying evidence exists in any format.

### 8.4 What must not be conflated

| Requirement | Source | Status | Distinct from #6? |
|---|---|---|---|
| §16 condition #6: Independent self-audit confirms implementation correctness | §16 el.6 | NOT SATISFIED | — |
| §20 condition #4: Independent critic signoff = APPROVED | §20 row 4 | PENDING | YES — external critic, not self-audit |
| Stage 1 critic review of DRAFT preregistration | Stage 1 | NOT APPROVED | YES — wrong target (DRAFT, not v1.4.0-AC10), not self-audit |

### 8.5 Exact missing evidence

A separate self-audit artifact is required that:
- Confirms implementation correctness of the RC2 confirmatory runner (`run_ac11_confirmatory.py` and `run_ac11_confirmatory_parallel.py`)
- Is performed by an independent auditor (party other than the code author)
- Is bound to the final code hash and preregistration SHA
- Documents that statistical methods, acceptance criteria, and thresholds match the frozen preregistration

**Can it be produced before confirmatory execution without consuming seeds?**  
YES. A self-audit is a source-code and documentation review; it does not require confirmatory computation or seed consumption.

### 8.6 Classification

**Condition #6: NOT SATISFIED.** No self-audit artifact exists in the audited evidence. §20 condition #4: **PENDING** (Stage 1 critic = NOT APPROVED). These are distinct and must not be merged.

---

## 9. Direct 278/304 Task Count Verification

### 9.1 Source-level verification

The `DGP_SIZE_VALID_CI` inventory was independently parsed from both `run_ac11_confirmatory.py` (line 237) and `run_ac11_confirmatory_parallel.py` (line 421):

| Metric | Serial | Parallel | Match? |
|---|---|---|---|
| DGP cells (entries) | 35 | 35 | YES |
| Entries only in one | 0 | 0 | YES |
| AC-N12 present | NO | NO | YES |
| AC-P10 present | NO | NO | YES |
| AC-P9 present | NO | NO | YES |
| Tasks per series | 278 | 278 | YES |

### 9.2 Why 278 is correct for v1.4.0-AC11

- Total DGP×effect cells in prereg §2 element 1: 12 negative (AC-N1…N12) + 10 positive × 3 effect sizes (AC-P1…P10 × {0.10, 0.20, 0.40}) = 42 cells
- Excluded by Reading B (§4, §5.3): AC-N12 (1 cell) and AC-P10 at all 3 effect sizes (3 cells) = 4 cells excluded
- Excluded as descriptive only (§6, §5.4): AC-P9 at all 3 effect sizes (3 cells) = 3 cells excluded
- Remaining DGP cells: 42 − 4 − 3 = 35 cells
- Tasks = sum of size-valid methods across 35 cells = **278 per series**

### 9.3 Why 304 is NOT interchangeable

| Attribute | 278 (frozen v1.4.0-AC11) | 304 (historical v1.1.1-AC11) |
|---|---|---|
| Preregistration version | v1.4.0-AC11 | v1.1.1-AC11 |
| Confirmatory seed | 555774268 (A) / 2026112704 (B) | 2026112703 (consumed) |
| Seed status | Fresh, unused | CONSUMED; re-use prohibited |
| Reading B exclusions | Applied (AC-N12/AC-P10 excluded) | Not applied |
| AC-P9 handling | Excluded (descriptive only) | Included in 304 count |
| Execution status | NOT EXECUTED (0/278 per series) | 26/304 completed (Series A), Series B not started |
| Block length | b=6 (floor(n^(1/3))) | b=7 (arithmetic error) |
| comp_seed | Yes (per DGP×method) | No (defect R-1) |

**278 and 304 are NOT interchangeable.** Different preregistration versions, different seeds, different DGP×method scope, different confirmatory protocol.

### 9.4 Serial vs parallel consistency

Both `build_full_compute_list` (in `ac11_runner_common.py`, line 118) and `build_compute_list` (in `run_ac11_confirmatory_parallel.py`, line 1207) use the same `DGP_SIZE_VALID_CI` with identical entries. The task manifest hash is computed from the same sorted task keys. No confirmatory calculations were executed; this is source-level and inventory-level verification only.

---

## 10. Condition #7 Series Interpretation

### 10.1 Relevant protocol text

- **§2 element 19** (line 73): "Two validation series — Confirmatory A AND Confirmatory B both compute CI coverage — neither substitutes for the other"
- **§7** (lines 185–186): Both Confirmatory A and Confirmatory B are "Yes — basis for AC-11 COMPLETED"
- **§16 element 3** (line 303): "Both Confirmatory A (seed 555774268) and Confirmatory B (seed 2026112704) computed — two independent series"
- **§16 element 7** (line 307): "HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP combination"
- **§19** (line 351): "No declaring CI coverage PASS without both Confirmatory A and B computed"

### 10.2 Interpretations considered

1. **Pooled A/B:** A passing method×DGP in either series satisfies #7 for that combination.
2. **Per-series:** Each series must independently have ≥1 passing method×DGP in each family.
3. **Hybrid:** Both A and B must compute all required cells; #7 assessed on pooled results.

### 10.3 Determination

The text supports interpretation #2 (per-series) most strongly:
- §2 element 19: "neither substitutes for the other" — each series stands independently
- §7: Both A and B are independently "basis for AC-11 COMPLETED"
- §16 element 3: "Both Confirmatory A and Confirmatory B computed — two independent series"
- §19: "No declaring CI coverage PASS without both Confirmatory A and B computed"

However, §16 element 7 does not explicitly state "per series" or "pooled." The phrase "HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP combination" could be read as applying to the combined confirmatory evidence or to each series separately.

### 10.4 Final classification

**Condition #7: SCIENTIFICALLY UNCERTAIN.**

The text leans toward per-series interpretation but is not conclusive. Minimum independent adjudication required before confirmatory launch: the independent critic or owner must confirm whether #7 requires a pass in each series separately or accepts pooled A/B evidence. This cannot be resolved without confirmatory results. Do not predict bootstrap or wild-bootstrap PASS/FAIL.

---

## 11. Corrected §16 and §20 Status Matrices

### 11.1 §16 conditions matrix

| # | Condition | Status | Evidence | Event that changes status | Authority |
|---|---|---|---|---|---|
| 1 | CI coverage computed for HAC + bootstrap + wild-bootstrap on all size-valid DGPs | NOT SATISFIED | Confirmatory A/B not executed (0/278 tasks per series) | Both series complete with all required cells computed | External auditor |
| 2 | All three CI levels within MC CI of nominal for each passing method×DGP | NOT SATISFIED | No confirmatory results exist | Confirmatory results show all passing cells within MC CI bands | External auditor |
| 3 | Both Confirmatory A (555774268) and B (2026112704) computed | NOT SATISFIED | Seeds reserved, unused; execution blocked | Both series executed and complete | Owner (separate authorizations) |
| 4 | Methods and parameters fixed BEFORE confirmatory | SATISFIED | Prereg §2 elements fixed; RC2 code pins v1.4.0-AC11 in protocol text | N/A (fixed in advance) | N/A |
| 5 | SHA-256 fixed BEFORE confirmatory | SATISFIED | SHA-256 `F79AFAF6…` recorded 2026-11-29 UTC before any confirmatory calculation | N/A (fixed in advance) | N/A |
| 6 | Independent self-audit confirms implementation correctness | NOT SATISFIED | No self-audit artifact found (exhaustive search, Section 8) | Independent self-audit report produced | Independent auditor |
| 7 | HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP | SCIENTIFICALLY UNCERTAIN | Depends on unexecuted confirmatory results | Confirmatory results + critic/owner adjudication of series interpretation | Independent critic + owner |
| 8 | Genuine failures documented as blockers with evidence | SATISFIED | Reading B documented in §4/§5; subsampling blocker in §5.2 | N/A (documented) | N/A |
| 9 | Reading B selection for AC-N12/AC-P10 recorded and honored | SATISFIED | Recorded (§4, §5.3, D3); honored prospectively (DGP_SIZE_VALID_CI excludes AC-N12/AC-P10) | N/A (satisfied) | N/A |

**§16 overall: 4 SATISFIED (#4, #5, #8, #9), 3 NOT SATISFIED (#1, #2, #3), 1 SCIENTIFICALLY UNCERTAIN (#7), 1 NOT SATISFIED (#6). PASS not achievable until #1, #2, #3, #6 resolved and #7 determined.**

### 11.2 §20 preconditions matrix

| # | Precondition | Required | Status | Evidence | Event that changes status | Authority |
|---|---|---|---|---|---|---|
| 1 | Research Status lifted from PAUSED | Yes | NOT DONE | Status = PAUSED | Owner/governance lifts PAUSED | Owner/governance |
| 2 | `autonomous_stop.txt` addressed per governance | Yes | NOT DONE | File = `STOP` (6 bytes) | Stop file addressed per governance | Governance |
| 3 | `can_run_confirmatory = ALLOW` | Yes | NOT DONE | Gate returns BLOCK | Gate evaluates ALLOW after all preconditions | Gate (system verdict) |
| 4 | Independent critic signoff = APPROVED | Yes | PENDING | Stage 1 critic = NOT APPROVED | Independent critic produces APPROVED review | Independent critic |
| 5 | Preregistration v1.4.0-AC11 SHA-256 recorded | Yes | DONE | `F79AFAF6…` recorded 2026-11-29 UTC | N/A (recorded) | N/A |
| 6 | Canonical code RC2 designated | Yes | DONE | RC2 designated per D1 | Remediated code = new identity requiring OD-2 | Owner |
| 7 | Seed allocation resolved | Yes | DONE | 555774268 (A) / 2026112704 (B) reserved | N/A (resolved) | N/A |

**§20 overall: 3 DONE (#5, #6, #7), 3 NOT DONE (#1, #2, #3), 1 PENDING (#4). Gate cannot return ALLOW until all 7 are satisfied.**

---

## 12. Single Corrected Dependency Graph

The dependency order is logically non-contradictory and separates owner decisions, protocol-preserving remediation, new code identity designation, independent critic signoff, independent self-audit, final manifest, Release Lock, governance preflight, Gate ALLOW, separate A authorization, A execution, separate B authorization, B execution, and final §16 adjudication.

| Step | Depends on | Task | Type | Responsible | Expected artifact | Completion criterion | Blocks next? |
|---|---|---|---|---|---|---|---|
| 1 | None | Owner adjudicates Reading B historical entries (OD-1): document Val A/B ci_coverage as pre-Reading-B deviation | Owner decision | Owner | Owner decision record; deviation documentation | OD-1 recorded | Yes (for provenance clarity) |
| 2 | Step 1 | Owner establishes release authority for v1.4.0-AC11/RC2 (OD-2); designates remediated RC2 code identity if changed | Owner decision | Owner | Release authority decision; RC2 designation confirmation | Release authority established; RC2 identity confirmed | Yes |
| 3 | Steps 1–2 | RC2 technical remediation (protocol-preserving): re-pin `confirm_A=555774268`, versions → v1.4.0-AC11, Gate `data_version`/`protocol` → v1.4.0-AC11, `critic_signoff` → None→APPROVED (only after OD-3), `critic_id` set | Technical task | OpenCode | Remediated runner source | Seed pins correct; versions correct; gate protocol correct | Yes |
| 4 | Step 3 | Regenerate source manifest (`SHA256_MANIFEST.json`); compute new `_manifest_hash`; verify task manifest (278/series); serial/parallel equivalence | Technical task | OpenCode | Updated SHA256_MANIFEST.json; verification report | Manifest regenerated; task count 278; all checks pass | Yes |
| 5 | Step 4 | Final source manifest generation against final artifact bytes | Technical task | OpenCode | Final SHA256_MANIFEST.json | Hashes match final bytes | Yes |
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

### 12.1 What blocks execution now

| Blocker | Section | Resolution required |
|---|---|---|
| §20 #1 Research Status = PAUSED | 11.2 | Owner/governance lifts PAUSED (OD-4) |
| §20 #2 `autonomous_stop.txt` = STOP | 11.2 | Stop file addressed per governance (OD-5) |
| §20 #3 `can_run_confirmatory` ≠ ALLOW | 11.2 | Gate evaluates ALLOW after all preconditions (OD-6) |
| §20 #4 Critic signoff ≠ APPROVED | 11.2 | Independent critic produces APPROVED review (OD-3) |
| RC2 non-conformance (seed, versions, gate fields) | 6.1 | Technical remediation after OD-2 |
| No Release Lock aligned to v1.4.0-AC11/RC2 | 5.6 | Release Lock generated after final manifest |
| Condition #6 self-audit missing | 8 | Independent self-audit report |

### 12.2 What blocks the original PASS

| Blocker | Section | Resolution required |
|---|---|---|
| Conditions #1, #2, #3 NOT SATISFIED | 11.1 | Confirmatory A and B execution |
| Condition #6 NOT SATISFIED | 8 | Independent self-audit |
| Condition #7 SCIENTIFICALLY UNCERTAIN | 10 | Critic/owner adjudication + confirmatory results |

### 12.3 Historical provenance issues (not blockers)

| Issue | Section | Nature |
|---|---|---|
| Validation A/B `ci_coverage` entries for AC-N12/AC-P10 predate Reading B | 3, 4 | Historical artifacts under v1.1.0-FIXED/v1.3.0-AC11; not confirmatory under v1.4.0-AC11 |
| Local-only `1b9f244` not on origin/main | 2 | Git provenance error in Stage 11; corrected |
| Historical 26/304 under v1.1.1-AC11 vs frozen 278 | 9 | Different protocol versions; not interchangeable |

### 12.4 What can be fixed without changing the frozen statistical protocol

- RC2 metadata/pinning remediation (seed, versions, gate fields) — changes code bytes but not statistical methods, acceptance criteria, DGP inventory, or thresholds
- Manifest regeneration after remediation
- Release Lock generation after final manifest
- OD-1 documentation of historical entries as pre-Reading-B deviations

### 12.5 What requires owner authority

- OD-1: Reading B historical entries classification
- OD-2: Release authority + new code identity designation
- OD-3: Independent critic appointment and signoff acceptance
- OD-4: Research Status lift from PAUSED
- OD-5: STOP file addressed per governance
- OD-6: `can_run_confirmatory = ALLOW`
- OD-7 through OD-9: Multiple-testing policy decisions (if claim-bearing)
- OD-10 through OD-11: Optional trust architecture

### 12.6 What would require a new preregistration version

- Claim-bearing multiple-testing mode (TOST+FWER or simultaneous bands) with new δ or family composition (OD-7/OD-8/OD-9)
- Any change to acceptance criteria, effect sizes, DGPs, seeds, or thresholds after seeing confirmatory results (§19)

---

## 13. Updated Owner Decision List

| ID | Source requirement | Exact question to owner | Permissible options | Consequences | Blocks next stage? | OpenCode can execute without decision? |
|---|---|---|---|---|---|---|
| OD-1 | §16 el.9; §4; §5.3 | Document Validation A/B `ci_coverage` for AC-N12/AC-P10 as pre-Reading-B deviation (historical, non-confirmatory, non-creditable) | (a) Document as deviation; (b) decline | (a) #9 remains SATISFIED with provenance clarity; (b) ambiguity remains in artifact record | Yes (for provenance clarity) | NO — owner only |
| OD-2 | §20; Trust Root U6 | Establish release authority for v1.4.0-AC11/RC2; align release lock to source manifest (new hash after remediation), prereg `F79AFAF6…`, task_count 278; designate remediated RC2 as new code identity if changed | (a) Align and establish; (b) decline | (a) Enables confirmatory path; (b) path remains blocked | Yes — release authority | NO — owner only |
| OD-3 | §20 row 4 | Appoint independent critic and accept signoff = APPROVED before confirmatory | (a) Appoint + accept; (b) not yet | (a) Required for `can_run_confirmatory=ALLOW`; (b) blocks | Yes | NO — external critic |
| OD-4 | §20 row 1 | Lift Research Status from PAUSED | (a) Lift; (b) keep PAUSED | (a) Required; (b) blocks | Yes | NO — owner/governance |
| OD-5 | §20 row 2 | Address `autonomous_stop.txt = STOP` per governance | (a) Address; (b) keep STOP | (a) Required; (b) `enforce_stop` halts execution | Yes | NO — owner/governance |
| OD-6 | §20 row 3 | Authorize `can_run_confirmatory = ALLOW` after all preconditions met | (a) ALLOW; (b) NOT ALLOW | (a) Gate passes; (b) BLOCK | Yes | NO — gate result after preconditions |
| OD-7 | Multiple Testing Open Decision §6 | Select S-01 mode (descriptive-only / claim-bearing TOST+FWER / simultaneous bands) | (a) Descriptive-only; (b) claim-bearing TOST+FWER; (c) simultaneous bands | (a) No validity claim; (b)/(c) changes acceptance criterion → requires prereg amendment | Yes (if claim-bearing) | NO — owner + methodologist |
| OD-8 | Same doc §6 | Select equivalence margin δ (if TOST+FWER) | (a) Pre-register δ value; (b) not select | (a) Changes acceptance criterion → new prereg version; (b) descriptive-only | Yes (if claim-bearing) | NO — owner + statistical expert |
| OD-9 | Same doc §6 | Establish claim-bearing family F composition + family_size | (a) Define F; (b) not establish | (a) Changes acceptance criterion; (b) descriptive-only | Yes (if claim-bearing) | NO — owner + methodologist |
| OD-10 | M-3/G-3 | Obtain external trusted timestamp (RFC3161 TSA / OpenTimestamps) on preregistration SHA-256 | (a) Obtain timestamp; (b) documented waiver | (a) Strengthens provenance; (b) less evidence | No (not in §20 literally) | NO — owner / external TSA |
| OD-11 | Trust Root E.1–E.11 | Deploy trust-root architecture | (a) Deploy; (b) defer | (a) Required for trusted execution path; (b) statistical route possible without it | No (not §20 literal) | NO — owner |

**Decisions already made (not OpenCode's role):** D1 (RC2 canonical) DONE — but remediated RC2 would be a new identity requiring OD-2; D2 (v1.4.0-AC11 preregistration) DONE; D3 (Reading B adopted) DONE; D4 (12-method set) DONE; D5 (documented blockers) DONE; D6 (seed allocation 555774268 / 2026112704) DONE.

---

## 14. Evidence Index

| # | Evidence | Path | SHA-256 / Key | What it confirms |
|---|---|---|---|---|
| E1 | Frozen preregistration v1.4.0-AC11 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_PREREGISTRATION_V1_4_0_AC11.md` | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | §4 Reading B (line 131); §5.1 classifications (lines 147–152); §5.3 (line 162); §6 matrix (line 175); §7 phases (lines 181–186); §10 multiple testing (lines 211–215); §11 seeds (lines 221–246); §13 checkpoint (lines 255–263); §14 SHA fixation (lines 266–272); §16 conditions (lines 285–309); §19 prohibited (lines 345–358); §20 preconditions (lines 362–372). No §210 exists (document ends at §20, line 376). |
| E2 | Preregistration SHA record | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_PREREGISTRATION_SHA256.txt` | `F79AFAF6…` on line 10; file SHA-256 `34EB3E4C6C43EF0BED1053875AF7BE9EE5DAD0C53A5F6E7E183E22E195F7F419` | Date fixed: 2026-11-29 (UTC); SHA recorded before confirmatory; bound to RC2 manifest `28913cf6…` |
| E3 | RC2 serial runner | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/run_ac11_confirmatory.py` | Lines 2 (v1.1.1-AC11 docstring), 126 (confirm_A=2026112703 WRONG), 127 (confirm_B=2026112704 ✓), 145–146 (versions wrong), 1148 (data_version v1.3.0-AC11 WRONG), 1154 (protocol v1.3.0 WRONG), 1156 (critic_signoff=None WRONG), 1157 (critic_id=None WRONG), 237–550 (DGP_SIZE_VALID_CI, 278/series) | RC2 non-conformance to frozen v1.4.0-AC11; 278 tasks per series |
| E4 | RC2 source manifest | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/SHA256_MANIFEST.json` | Line 2: `_manifest_hash = 28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`; lines 3–10: 8 module hashes | RC2 code manifest hash; 8 files; run_ac11_confirmatory.py included; independently verified |
| E5 | RC2 shared orchestration | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/ac11_runner_common.py` | Lines 52 (task_identity), 69 (task_key_str), 118 (build_full_compute_list), 319 (canonical_allowed), 560 (enforce_stop) | Canonical task identity; fail-closed checkpoint; STOP enforcement |
| E6 | RC2 parallel runner | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/run_ac11_confirmatory_parallel.py` | Lines 152–155 (confirm_A=2026112703, confirm_B=2026112704), 421–550 (DGP_SIZE_VALID_CI identical to serial), 1934 (size_valid_map = dict(DGP_SIZE_VALID_CI)), 268–315 (source_content_hash_manifest), 318–331 (source_content_hash_preregistration) | Parallel runner identical DGP_SIZE_VALID_CI; same non-conformances |
| E7 | Legacy manifest helper | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/make_manifest.py` | Lines 5–12 (6 files, different from authoritative 8); lines 23–28 (_manifest_hash formation algorithm) | Legacy helper, NOT canonical runtime; correctly excluded |
| E8 | Experiment Gate | `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` | Lines 648–667 (critic_signoff requires APPROVED + critic_id match); lines 669–714 (data_version, params, protocol, source); lines 601–621 (gate docstring) | Gate would BLOCK under current state; no hardcoded-APPROVED bypass; no code-hash or prereg-SHA binding |
| E9 | Validation A AC-N12 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/C_statistical_evidence/validation_A/dgp_AC-N12.json` | Line 6: seed `2026112502`; line 20: `generated_at` 2026-11-25T20:26:43Z; line 60410: `ci_coverage` {90%: 0.8735, 95%: 0.9297, 99%: 0.9784} for hac_fixed_lag | ci_coverage EXISTS on AC-N12 (Validation A); generated 25 Nov 2026 under v1.1.0-FIXED |
| E10 | Validation A AC-P10 β₁=0.4 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/C_statistical_evidence/validation_A/dgp_AC-P10_beta1_0.4.json` | Line 60501: `ci_coverage` {90%: 0.8711, 95%: 0.9272, 99%: 0.9826} for hac_fixed_lag; line 60494: `size_valid`: false | ci_coverage EXISTS on AC-P10 (Validation A); all FAIL bands |
| E11 | Validation B AC-N12 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/C_statistical_evidence/validation_B/dgp_AC-N12.json` | Line 6: seed `2026112503`; line 20: `generated_at` 2026-11-26T12:18:36Z; line 60410: `ci_coverage` {90%: 0.8691, 95%: 0.9268, 99%: 0.9799} for hac_fixed_lag | ci_coverage EXISTS on AC-N12 (Validation B); generated 26 Nov 2026 |
| E12 | Validation B AC-P10 β₁=0.4 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/C_statistical_evidence/validation_B/dgp_AC-P10_beta1_0.4.json` | Line 60501: `ci_coverage` {90%: 0.8713, 95%: 0.9310, 99%: 0.9817} for hac_fixed_lag | ci_coverage EXISTS on AC-P10 (Validation B); all FAIL bands |
| E13 | Validation runner (staging) | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/staging_code/runner_ac_ci.py` | Docstring: "per preregistration v1.1.0-FIXED §12"; CONFIG seeds 2026112502/2026112503; phase "AC-11 CI coverage" | Validation runner, not confirmatory; development/validation phase |
| E14 | Release lock main | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/release_lock_seed_provenance/AC11_RELEASE_LOCK.json` | `lock_version` v1.4.1-rc3; `protocol_version` v1.4.1-RC3-DRAFT; prereg SHA `92ce9ada…`; source manifest `e86c052e…`; task_count 278 | No lock aligns with v1.4.0-AC11/RC2 |
| E15 | Release lock RC3 variant | `.../AC11_RELEASE_LOCK_RC3.json` | prereg SHA `01b9982a…` (DIFFERENT from E14); source manifest `b7cb6203…`; task_count 278 | Two RC3 locks internally inconsistent |
| E16 | Release lock RC4 | `.../AC11_RELEASE_LOCK_RC4.json` | `lock_version` v1.4.1-rc4; prereg SHA `663be968…`; source manifest `0ab566bf…`; task_count 275; `confirmatory_use_prohibited`: true | Diagnostic variant; non-confirmatory |
| E17 | STOP file | `D:\ft_userdata\user_data\autonomous_stop.txt` | Content `STOP`, 6 bytes | STOP enforced; `enforce_stop` raises `StopEnforced` |
| E18 | Independent critic Stage 1 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_INDEPENDENT_CRITIC_REVIEW_STAGE1.md` | Line 6: NOT APPROVED; line 5: DRAFT target (not v1.4.0-AC11); lines 20–34: SHA-256 mismatch | Critic signoff pending; review target not v1.4.0-AC11; identity not verified |
| E19 | Owner decisions log | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_OWNER_DECISIONS_LOG.md` | Line 5: date 2026-11-29; D3 lines 58–73 (Reading B adopted); D1–D9 entries; governance preconditions summary lines 188–201 | Owner decisions recorded; critic PENDING; Research Status PAUSED; can_run_confirmatory NOT ALLOW |
| E20 | Deferral record | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_DEFERRAL_RECORD_20261127.md` | Line 3: record date 2026-11-27; line 15: v1.1.1-AC11 not rewritten; line 21: Series A 26/304; line 57: checkpoint 18:50:04 | Historical 26/304 under v1.1.1-AC11, seed 2026112703 consumed |
| E21 | Multiple testing open decision | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_MULTIPLE_TESTING_OPEN_DECISION.md` | §5 options (TOST δ / Holm-Bonferroni / descriptive-only); §6 open items | S-01/δ/F not selected; changes acceptance criterion → new prereg if claim-bearing |
| E22 | Git commit Stage 12 | `D:\ft_userdata\GITHUB` commit `db67c64c4a909522e844b03250c536bb6c664168` | Parent `ef46cdea...`; author date 2026-12-03 18:49:56 +0300; blob `88f751c792a6440748bf3e0fad503b067f69cd4d` | Stage 12 publication commit; parent is Stage 11 |
| E23 | Git commit Stage 11 | `D:\ft_userdata\GITHUB` commit `ef46cdea18a0818606d239f8ff57f437352b819d` | Parent `c0937e5a...`; author date 2026-12-03 18:30:28 +0300 | Stage 11 commit; parent is Stage 10 |
| E24 | Git commit Stage 10 | `D:\ft_userdata\GITHUB` commit `c0937e5a08fa4eeccb74dc026d7f7580d3bb75a5` | Author date 2026-12-03 17:52:34 +0300 | Remote main HEAD before Stage 11 |
| E25 | Local-only commit | `D:\ft_userdata\GITHUB` commit `1b9f2449fb1cdf7aba678710d24192bcca23e285` | Author date 2026-12-03 17:45:40 +0300; NOT on origin/main | Local divergence; not remote HEAD |
| E26 | Current origin/main HEAD | `D:\ft_userdata\GITHUB` `remotes/origin/main` → `db67c64c4a909522e844b03250c536bb6c664168` | Author date 2026-12-03 18:49:56 +0300 | Stage 12 now published to origin/main |

---

## 15. Explicit Read-Only Compliance Confirmation

**Confirmed read-only compliance:**

1. No Confirmatory A/B executed; seeds `555774268` and `2026112704` NOT consumed; no replacement seeds generated.
2. Protected Holdout not opened; Phase G not accessed.
3. `autonomous_stop.txt` NOT modified (content `STOP`, 6 bytes).
4. Research Status NOT changed (PAUSED).
5. `can_run_confirmatory` NOT changed (NOT ALLOW).
6. Experiment Gate / HoldoutGuard NOT changed.
7. Frozen preregistration v1.4.0-AC11 NOT modified (SHA-256 `F79AFAF6…` independently verified).
8. No Release Lock created or altered.
9. Stage 8, 9, 10, 11, 12 NOT edited, rewritten, or republished.
10. RC2 runner, Gate, HoldoutGuard, and other source code NOT modified (read-only inspection only).
11. SHA-256 hashes computed only in read-only mode (verification of existing hashes; no new manifest or runner files created).
12. No GitHub push performed by this document.
13. No PASS claimed based on documentation, staging, or Validation A/B.
14. All investigation was read-only against primary source code, primary artifacts, governance records, and package evidence.

---

## 16. End of Stage 13

Stage 13 is a separate forensic audit report. No technical remediation of RC2, no Confirmatory A/B execution, no Release Lock creation, no governance change, and no publication are authorized by this document. The original AC-11 PASS remains the objective under the frozen protocol, but it is not achievable until all unresolved conditions (§16 #1, #2, #3, #6; §7 SCIENTIFICALLY UNCERTAIN; §20 preconditions #1–#4) are resolved through the dependency graph in Section 12.

**After this report is completed and checked, publication of ONLY Stage 13 to `Mark1l888/GITHUB` at `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_STAGE13_FINAL_NORMATIVE_RECONCILIATION_AND_PASS_PATH_AUDIT.md` is the next step, followed by STOP.**
