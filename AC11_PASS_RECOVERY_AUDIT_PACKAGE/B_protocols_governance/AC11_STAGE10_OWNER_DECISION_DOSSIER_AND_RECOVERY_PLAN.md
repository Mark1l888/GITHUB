# HYBRID 3.0 — AC-11 STAGE 10: OWNER DECISION DOSSIER & FROZEN-PROTOCOL RECOVERY PLAN

**Project:** HYBRID 3.0 — Phase AC-11 CI Coverage Confirmatory Validation  
**Report:** `D:\ft_userdata\AC11_STAGE10_OWNER_DECISION_DOSSIER_AND_RECOVERY_PLAN.md`  
**Package under review:** `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\`  
**Stage 9 report:** `D:\ft_userdata\AC11_STAGE9_INDEPENDENT_AUDIT_AND_PASS_RECOVERY.md` (SHA-256 `35CC6672424738C0B13C7B22F26CAC74409F5A897E572CD72E5E2C3E91F5CE4B`)  
**Date:** 2026-12-03  
**Mode:** STRICT READ-ONLY forensic audit and decision-dossier preparation  
**Frozen protocol:** v1.4.0-AC11 — NOT modified, NOT to be modified by this document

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

## 1. Executive Verdict

**No scientifically and technically valid execution path to the original AC-11 PASS under frozen preregistration v1.4.0-AC11 currently exists.** The route is BLOCKED at multiple independent layers.

### 1.1 What is verified (against primary sources)

| Item | Finding | Classification | Primary source |
|------|---------|----------------|----------------|
| Frozen preregistration SHA-256 | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | VERIFIED | `AC11_PREREGISTRATION_V1_4_0_AC11.md`; Get-FileHash confirmed |
| Preregistration SHA record | Same hash recorded in `AC11_PREREGISTRATION_SHA256.txt` line 10 | VERIFIED | Get-Content + Get-FileHash confirmed |
| RC2 manifest hash | `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` | VERIFIED | `D_code_technical/rc2_canonical_code/SHA256_MANIFEST.json` line 2 |
| Task count | 278 per series, 556 total A+B | VERIFIED | `run_ac11_confirmatory.py` lines 237-550; enumerated independently |
| Missing bootstrap/wild/subsampling tasks | 442 across A+B (221/series); Val A/B computed only hac_fixed_lag | VERIFIED | `DGP_SIZE_VALID_CI` + validation JSON enumeration |
| ci_coverage on AC-N12 / AC-P10 | EXISTS in Val A/B for hac_fixed_lag; ALL FAIL MC CI bands | VERIFIED (literal contradiction) | Val A lines 60410/60501; Val B lines 60410/60501 |
| RC2 confirm_A seed | `2026112703` (WRONG — frozen requires `555774268`; consumed) | VERIFIED | `run_ac11_confirmatory.py` lines 125-126 |
| RC2 confirm_B seed | `2026112704` (correct — matches frozen) | VERIFIED | `run_ac11_confirmatory.py` lines 125-126 |
| RC2 code_version | `v1.3.0-AC11-rc1` (WRONG — frozen requires v1.4.0-AC11) | VERIFIED | `run_ac11_confirmatory.py` line 145 |
| RC2 schema_version | `v1.3.0-AC11-rc2` (WRONG) | VERIFIED | `run_ac11_confirmatory.py` line 146 |
| RC2 phase string | `v1.1.1-AC11` (WRONG) | VERIFIED | `run_ac11_confirmatory.py` lines 2, 116 |
| RC2 gate data_version | `v1.3.0-AC11` (WRONG) | VERIFIED | `run_ac11_confirmatory.py` line 1148 |
| RC2 gate protocol | `AC11_PREREGISTRATION_V1_3_0_AC11.md` (WRONG) | VERIFIED | `run_ac11_confirmatory.py` line 1154 |
| RC2 gate critic_signoff | `None` (WRONG — requires APPROVED) | VERIFIED | `run_ac11_confirmatory.py` line 1156 |
| Release locks aligned to v1.4.0-AC11/RC2 | NONE of 3 locks reference frozen SHA `F79AFAF6…` or RC2 manifest `28913cf6…` | VERIFIED | 3 lock files read in full |
| STOP file | Content `STOP`, exactly 6 bytes | VERIFIED | `user_data/autonomous_stop.txt`; Get-Content confirmed |
| Independent critic Stage 1 | NOT APPROVED | VERIFIED | `AC11_INDEPENDENT_CRITIC_REVIEW_STAGE1.md` |

### 1.2 What remains scientifically uncertain

| Uncertainty | Why unresolved | Resolvable without confirmatory? |
|-------------|---------------|----------------------------------|
| Will any bootstrap/wild-bootstrap method pass condition #7 at n=300? | No confirmatory results exist; staging NOT CREDITABLE | NO — requires confirmatory execution |
| Will condition #7 fail (zero passing in bootstrap or wild-bootstrap)? | Same as above | NO — requires confirmatory execution |
| Confirmatory per-task runtime under seeds 555774268/2026112704 | Only staging (dev seed 2026112701) measurements exist | NO — requires confirmatory execution |

### 1.3 Bottom line

A route to AC-11 PASS exists **in principle** (the preregistration defines one; RC2 code is substantially correct; seeds are allocated; SHA-256 recorded). That route is **not currently traversable**: every §20 governance precondition is unmet, the code does not conform to v1.4.0-AC11, no release lock aligns with v1.4.0-AC11, Reading B contains a literal contradiction requiring owner adjudication, and condition #7 is scientifically uncertain for bootstrap/wild-bootstrap.

**GO/NO-GO for confirmatory execution: NO-GO.** Confirmatory A/B must NOT be executed under the current state. Seeds `555774268` and `2026112704` must NOT be consumed.

---

## 2. Stage 9 independent verification

All critical Stage 9 claims were re-verified against primary sources. Results:

| Stage 9 claim | Independent verification result | Classification | Evidence |
|---------------|-------------------------------|----------------|----------|
| ci_coverage present on AC-N12/AC-P10 in Val A/B, contradicting §5.3 | Confirmed in primary JSON (Val A: N12 0.8735/0.9297/0.9784, P10 0.8711/0.9272/0.9826; Val B: N12 0.8691/0.9268/0.9799, P10 0.8713/0.9310/0.9817 — all FAIL bands) | VERIFIED | Val A lines 60410/60501; Val B lines 60410/60501 |
| RC2 confirm_A = 2026112703 (consumed), confirm_B = 2026112704 | Confirmed in `run_ac11_confirmatory.py` CONFIG lines 125-126 | VERIFIED | Lines 125-126 |
| RC2 code_version = v1.3.0-AC11-rc1, gate pins v1.3.0 protocol | Confirmed lines 145-147, 1148-1154 | VERIFIED | Lines 145-147, 1148-1154 |
| No release lock aligns with v1.4.0-AC11/RC2 | Confirmed: 3 locks all v1.4.1-RC3-DRAFT or v1.4.1-RC4-DRAFT; none reference `28913cf6…` or `F79AFAF6…` | VERIFIED | 3 lock files |
| 278 tasks/series, 556 total A+B | Independently enumerated from RC2 `DGP_SIZE_VALID_CI` | VERIFIED | Lines 237-550 |
| 442 missing bootstrap/wild/subsampling tasks | Confirmed: Val A/B computed only hac_fixed_lag; 221/series stochastic tasks uncomputed | VERIFIED | `DGP_SIZE_VALID_CI` + validation JSON enumeration |
| 38-40 hour estimate uses wrong baseline (304 vs 278) | Confirmed: 304 is old v1.1.1-AC11 figure; RC2 = 278 | VERIFIED | Stage 9 §8; RC2 `DGP_SIZE_VALID_CI` |

**Conclusion:** Stage 9's core conclusion (NO-GO for confirmatory; route exists in principle but is not traversable) is **INDEPENDENTLY VERIFIED** against primary sources. Stage 9's specific numerical claims (278/series, 556 total, 442 missing stochastic tasks, ci_coverage contradictions, RC2 non-conformance) are all **VERIFIED**.

---

## 3. Reading B — complete owner decision analysis (Stage 10, Decision OD-1)

### 3.1 The contradiction (VERIFIED against primary sources)

**Frozen preregistration v1.4.0-AC11 states verbatim:**
- §4 (line 131): "No CI coverage is computed for AC-N12/AC-P10."
- §5.3 (line 162): "No CI coverage computed for these DGPs."

**Primary Validation A/B JSON files contain `ci_coverage` entries for `hac_fixed_lag` on AC-N12 and AC-P10 β₁=0.4 in both seeds:**

| File | JSON path | Method | 90% | 95% | 99% | MC CI bands | Result |
|------|-----------|--------|-----|-----|-----|-------------|--------|
| `C_statistical_evidence/validation_A/dgp_AC-N12.json` | `methods.hac_fixed_lag.ci_coverage` (line 60410) | hac_fixed_lag | 0.8735 | 0.9297 | 0.9784 | [0.8941,0.9059]/[0.9457,0.9543]/[0.9880,0.9920] | ALL FAIL |
| `C_statistical_evidence/validation_B/dgp_AC-N12.json` | `methods.hac_fixed_lag.ci_coverage` (line 60410) | hac_fixed_lag | 0.8691 | 0.9268 | 0.9799 | same | ALL FAIL |
| `C_statistical_evidence/validation_A/dgp_AC-P10_beta1_0.4.json` | `methods.hac_fixed_lag.ci_coverage` (line 60501) | hac_fixed_lag | 0.8711 | 0.9272 | 0.9826 | same | ALL FAIL |
| `C_statistical_evidence/validation_B/dgp_AC-P10_beta1_0.4.json` | `methods.hac_fixed_lag.ci_coverage` (line 60501) | hac_fixed_lag | 0.8713 | 0.9310 | 0.9817 | same | ALL FAIL |

Additional internal inconsistency: On AC-N12, `hac_prewhiten` is `"applicable": true` (line 60402) but `"size_valid": false` (line 60404) and has **NO** `ci_coverage` entry; conversely `hac_fixed_lag` (`"applicable": false`, `"inapplicable": true`) IS the one with computed coverage.

**Classification:** The literal text "No CI coverage computed" is contradicted by the primary artifacts. This is a VERIFIED literal contradiction. Condition #9 (§16 el.9) is **PARTIALLY CONTRADICTED** on the literal point. **OWNER DECISION REQUIRED.**

### 3.2 Option A — Literal interpretation

**Description:** Preserve the literal text of §5.3 ("No CI coverage computed for these DGPs"). Treat the historical `ci_coverage` entries in Validation A/B as a protocol deviation from the preregistration wording. Do not use them as confirmation of AC-11.

| Question | Answer |
|----------|--------|
| 1. Compatibility with frozen v1.4.0-AC11 | **FULLY COMPATIBLE.** No text is changed. The deviation is documented, not normalized. |
| 2. Consequences for condition #9 | Condition #9 is **NOT fully satisfied** on the literal point. Reading B was adopted (§4, D3) but the computed `ci_coverage` entries mean the instruction "No CI coverage computed" was not honored in practice. Condition #9 remains PARTIALLY CONTRADICTED until owner clarifies or documents the deviation. |
| 3. Consequences for condition #1 and other §16 conditions | Condition #1 (CI coverage computed for HAC AND bootstrap AND wild-bootstrap on all size-valid DGPs) is unaffected — AC-N12/AC-P10 are excluded by Reading B regardless. Conditions #2-#8 unaffected. Condition #9 is the only one affected. |
| 4. Impact on original AC-11 PASS possibility | **Preserved.** The original PASS route remains intact; condition #9 requires owner clarification/documentation but does not block the statistical route if the owner stands on the literal text and treats Val A/B ci_coverage as a documented deviation. |
| 5. Required owner approvals | Owner must explicitly elect Option A and document the Val A/B `ci_coverage` entries as a protocol deviation (not creditable AC-11 coverage). No critic signoff needed for this specific decision (it is an owner adjudication of Reading B). |
| 6. Recommendation | Viable if the owner wants maximum fidelity to the frozen text. The downside: condition #9 is not cleanly "honored" until the deviation is documented. |

### 3.3 Option B — Owner clarification (addendum)

**Description:** Prepare a separate owner addendum that clarifies Reading B as: "CI coverage may be present in historical diagnostic artifacts; no VALID or passing CI coverage for AC-N12/AC-P10 has been established; these computations are not creditable AC-11 coverage; the frozen preregistration is not rewritten."

| Question | Answer |
|----------|--------|
| 1. Compatibility with frozen v1.4.0-AC11 | **COMPATIBLE WITH CAVEAT.** The addendum is a separate document; it does not edit the frozen preregistration. However, whether an addendum can normatively reconcile a literal text with contradictory artifacts is a governance question the owner must decide. The addendum does not change §5.3 text. |
| 2. Consequences for condition #9 | **POTENTIALLY RESOLVED.** If accepted, condition #9 can be read as honored: the recorded Reading B selection stands, and the computed coverage is explicitly non-creditable. But this depends on whether governance treats an addendum as sufficient to "honor" Reading B despite the literal text. This is NOT pre-decided by the agent. |
| 3. Consequences for condition #1 and other §16 conditions | Condition #1 unaffected (AC-N12/AC-P10 excluded by Reading B). Other conditions unaffected. |
| 4. Impact on original AC-11 PASS possibility | **Preserved, conditional.** If the addendum is accepted as governing interpretation, condition #9 is satisfied and the original PASS route is unblocked on this dimension. If governance requires preregistration text to match artifacts literally, Option B alone is insufficient. |
| 5. Required owner approvals | Owner must issue the addendum. Whether critic or governance review is required for the addendum is an open governance question (not specified in frozen §16 or §20). |
| 6. Recommendation | Viable reconciliation path IF the owner and governance accept that a separate addendum can clarify without amending the frozen text. The agent does not assert this is automatically sufficient. |

### 3.4 Option C — Formal deviation classification

**Description:** Recognize the historical `ci_coverage` computations as a **documented protocol deviation**, separately specifying: which computations were performed; why they are not creditable; whether they affect reproducibility and validity; whether the original protocol can be preserved; whether a new prospective protocol is required.

| Question | Answer |
|----------|--------|
| 1. Compatibility with frozen v1.4.0-AC11 | **COMPATIBLE** if classified as a historical deviation that does not alter the frozen text or acceptance criteria. The deviation is documented ex ante (it concerns pre-confirmatory validation artifacts, not confirmatory results). |
| 2. Consequences for condition #9 | Condition #9 can be satisfied IF the deviation documentation explicitly confirms Reading B remains the governing selection and the Val A/B ci_coverage entries are non-creditable deviations. |
| 3. Consequences for condition #1 and other §16 conditions | Conditions #1-#8 unaffected. Condition #9 resolved via deviation documentation. |
| 4. Impact on original AC-11 PASS possibility | **Preserved.** The original protocol is preserved; the deviation is historical (pre-confirmatory) and does not change acceptance criteria, seeds, methods, or DGPs. |
| 5. Required owner approvals | Owner must formally classify and document the deviation. No critic signoff needed for classification alone (critic signoff is required for confirmatory admission under §20, not for deviation documentation). |
| 6. Recommendation | **Most methodologically rigorous.** It names the problem precisely (literal text vs. artifacts), documents it, and preserves the frozen protocol without requiring an interpretive addendum. Recommended if the owner wants a clean audit trail. |

### 3.5 Summary comparison

| Criterion | Option A (Literal) | Option B (Addendum) | Option C (Deviation) |
|-----------|-------------------|---------------------|---------------------|
| Edits frozen preregistration | No | No | No |
| Condition #9 fully satisfied | No (remains partial) | Conditionally (if addendum accepted) | Yes (via deviation documentation) |
| Original PASS route preserved | Yes | Conditionally | Yes |
| Owner approval required | Yes | Yes | Yes |
| Critic signoff required | No | No (for this decision) | No (for this decision) |
| Agent can implement | No (owner only) | No (owner only) | No (owner only) |

**The agent does not choose among Options A/B/C.** The owner must adjudicate Reading B. The agent's role is to present the analysis and prepare the documentation once the owner decides.

---

## 4. Release Authority — complete owner decision analysis (Stage 10, Decision OD-2)

### 4.1 Normative parameters (VERIFIED from primary sources)

| Parameter | Value | Source |
|-----------|-------|--------|
| Frozen protocol | v1.4.0-AC11 | Preregistration header line 7-8; §18 |
| Frozen preregistration SHA-256 | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | `AC11_PREREGISTRATION_SHA256.txt` line 10; Get-FileHash confirmed |
| Canonical RC2 manifest SHA-256 | `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` | `SHA256_MANIFEST.json` line 2 |
| Task count | 278 per series | `DGP_SIZE_VALID_CI` enumeration; RC3 lock task_count=278 |
| Confirmatory A seed | `555774268` | Prereg §2 el.14; `run_ac11_confirmatory.py` line 126 currently WRONG (2026112703) |
| Confirmatory B seed | `2026112704` | Prereg §2 el.14; `run_ac11_confirmatory.py` line 127 correct |

### 4.2 Existing release locks — NONE aligned (VERIFIED)

| Lock file | lock_version | protocol_version | preregistration file | prereg SHA-256 | source manifest SHA-256 | task_count | Aligned with v1.4.0-AC11/RC2? |
|-----------|-------------|-----------------|---------------------|----------------|------------------------|------------|-------------------------------|
| `AC11_RELEASE_LOCK.json` | v1.4.1-rc3 | v1.4.1-RC3-DRAFT | `AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md` | `92ce9adaa119624b3143e61c89d72e4f08d1cd8b0a079c9c3554ab71436799d7` | `e86c052e35cf85eba42896e3cf97ba4567f38a86622c7b89e8f7083784ceca2b` | 278 | **NO** |
| `AC11_RELEASE_LOCK_RC3.json` | v1.4.1-rc3 | v1.4.1-RC3-DRAFT | `AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md` | `01b9982a14c3c47b2c5c35c085a0fa39d14eac617631c4bde484d78d07587c48` | `b7cb6203d06737518c1f00e5fe6d0c1c60d4966472c7eb13dfacb2084733a749` | 278 | **NO** (internally inconsistent: different SHAs from main RC3 lock) |
| `AC11_RELEASE_LOCK_RC4.json` | v1.4.1-rc4 | v1.4.1-RC4-DRAFT | `AC11_PREREGISTRATION_V1_4_1_RC4_DRAFT.md` | `663be96803f52735908090f679566c925a9d8e05c5ec4899dc343c08179fa50b` | `0ab566bf2e0b7de1f2f44bd02d74d775394ba5693a24b891acf91601e240c794` | 275 | **NO** (`confirmatory_use_prohibited=true`) |

**Key finding:** The RC2 source manifest hash `28913cf6…` is referenced by **NO** release lock. The frozen preregistration SHA `F79AFAF6…` is referenced by **NO** release lock. **No aligned release bundle exists.** Release authority is BLOCKED (owner decision).

### 4.3 Division of required actions

#### A. Technical remediation (protocol-preserving; does NOT change statistical protocol)

| # | Action | Location | Statistical change? | Owner approval? |
|---|--------|----------|---------------------|-----------------|
| A1 | Re-pin `confirm_A = 555774268` (currently `2026112703`, consumed) | `run_ac11_confirmatory.py` line 126 | No | Technical (owner signoff for release) |
| A2 | Re-pin `code_version` → `v1.4.0-AC11` | Line 145 | No | Technical |
| A3 | Re-pin `schema_version` → `v1.4.0-AC11` | Line 146 | No | Technical |
| A4 | Update `phase` string → v1.4.0-AC11 confirmatory | Lines 2, 116 | No | Technical |
| A5 | Update Gate `data_version` → `"v1.4.0-AC11"` and `protocol` → `"AC11_PREREGISTRATION_V1_4_0_AC11.md"` | Lines 1148-1154 | Protocol linkage (touches frozen protocol reference) | Owner (B) |
| A6 | Verify task manifest hash matches `DGP_SIZE_VALID_CI` (278 tasks/series) | Lines 237-550 | No | Technical |
| A7 | Verify checkpoint/resume fail-closed provenance (seed, source hash, prereg hash, task manifest hash, config) | `ac11_runner_common.py` lines 180-261 | No | Technical |
| A8 | Verify serial/parallel equivalence (exact float match, rtol=1e-12, atol=1e-15 per §15) | `run_ac11_confirmatory_parallel.py` | No | Technical |

#### B. Release governance (OWNER DECISION; release authority currently BLOCKED)

| # | Action | Owner approval? | Creates new protocol version? |
|---|--------|-----------------|-------------------------------|
| B1 | Designate correct RC2 bundle for v1.4.0-AC11 release | YES | No |
| B2 | Bind Release Lock to frozen preregistration SHA `F79AFAF6…` | YES | No |
| B3 | Bind Release Lock to RC2 source manifest SHA `28913cf6…` | YES | No |
| B4 | Set task_count = 278 in Release Lock | YES | No |
| B5 | Confirm release authority and signoff chain | YES | No |
| B6 | Verify independent reproducibility of RC2 bundle | YES | No |

#### C. Statistical protocol changes (PROHIBITED under frozen v1.4.0-AC11 without new preregistration version)

| # | Action | Changes frozen protocol? | Owner + critic? |
|---|--------|-------------------------|-----------------|
| C1 | Any change to CI methods | YES | YES (new version) |
| C2 | Bootstrap parameters (n_bootstrap, b, block_len) | YES | YES (new version) |
| C3 | Task inventory / DGP applicability | YES | YES (new version) |
| C4 | Acceptance criteria / MC CI bands | YES | YES (new version) |
| C5 | S-01 mode / δ / family F selection | YES (changes acceptance criterion meaning) | YES (new version) |

**Categories A and B preserve the frozen protocol.** Category C creates a new protocol version and is prohibited under v1.4.0-AC11 §14/§19 without a new preregistration.

### 4.4 Draft Release Lock contents (for owner review — NOT to be created/activated)

The following is a **draft only**. The agent must NOT create or activate a Release Lock.

```json
{
  "lock_schema": "AC11_RELEASE_LOCK_v1",
  "lock_version": "v1.4.0-AC11",
  "code_version": "v1.4.0-AC11",
  "protocol_version": "v1.4.0-AC11",
  "created_utc": "<owner to set>",
  "preregistration": {
    "filename": "AC11_PREREGISTRATION_V1_4_0_AC11.md",
    "sha256": "F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E"
  },
  "source_manifest": {
    "filename": "code/SHA256_MANIFEST.json",
    "sha256": "28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba"
  },
  "seed_allocation": {
    "dev": 2026112701,
    "cal": 2026112702,
    "confirm_A": 555774268,
    "confirm_B": 2026112704,
    "consumed_prohibited": [2026112703]
  },
  "task_count": 278,
  "task_manifest_hash": "<to be computed from DGP_SIZE_VALID_CI>",
  "confirmatory_authorized": false,
  "critic_signoff_required": true,
  "notes": "DRAFT ONLY. Not created or activated. Bound to frozen v1.4.0-AC11 preregistration and RC2 canonical code."
}
```

### 4.5 Mandatory pre-release verification checklist

- [ ] Release Lock references frozen prereg SHA `F79AFAF6…`
- [ ] Release Lock references RC2 source manifest SHA `28913cf6…`
- [ ] Release Lock task_count = 278
- [ ] Release Lock task_manifest_hash matches `DGP_SIZE_VALID_CI` enumeration
- [ ] RC2 runner re-pinned: confirm_A=555774268, code_version=v1.4.0-AC11, schema_version=v1.4.0-AC11, phase=v1.4.0-AC11
- [ ] RC2 Gate: data_version="v1.4.0-AC11", protocol="AC11_PREREGISTRATION_V1_4_0_AC11.md"
- [ ] Checkpoint/resume fail-closed provenance validated
- [ ] Serial/parallel equivalence verified (rtol=1e-12, atol=1e-15)
- [ ] Independent reproduction possible from RC2 bundle

---

## 5. RC2 technical remediation specification

### 5.1 Files to inspect (read-only; no changes authorized by this document)

| File | Path | Role |
|------|------|------|
| RC2 serial runner | `D_code_technical/rc2_canonical_code/run_ac11_confirmatory.py` | Primary confirmatory runner |
| RC2 parallel runner | `D_code_technical/rc2_canonical_code/run_ac11_confirmatory_parallel.py` | STAGING-ONLY (not confirmatory-capable) |
| Shared orchestration | `D_code_technical/rc2_canonical_code/ac11_runner_common.py` | Task identity, checkpoint/resume, stop enforcement |
| RC2 manifest | `D_code_technical/rc2_canonical_code/SHA256_MANIFEST.json` | Code content hash manifest |
| Dev tasks (staging) | `D_code_technical/rc2_canonical_code/dev_tasks.py` | Development subset (dev seed 2026112701) |
| Experiment Gate | `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` | can_run_confirmatory gate |

### 5.2 Required technical changes (Category A — protocol-preserving)

| Line(s) | Current | Required (frozen v1.4.0-AC11) | Change type |
|---------|---------|-------------------------------|-------------|
| 2 | `AC-11 CI-only Confirmatory Validation Runner (v1.1.1-AC11).` | `AC-11 CI-only Confirmatory Validation Runner (v1.4.0-AC11).` | Docstring |
| 8-9 | Confirmatory A: seed 2026112703 | Confirmatory A: seed 555774268 | Docstring |
| 116 | `"phase": "AC-11 CI-only confirmatory validation (v1.1.1-AC11)"` | `"phase": "AC-11 CI-only confirmatory validation (v1.4.0-AC11)"` | Config |
| 125-126 | `"confirm_A": 2026112703` | `"confirm_A": 555774268` | Config (FATAL — consumed seed) |
| 127 | `"confirm_B": 2026112704` | `"confirm_B": 2026112704` ✓ | No change needed |
| 145 | `"code_version": "v1.3.0-AC11-rc1"` | `"code_version": "v1.4.0-AC11"` | Config |
| 146 | `"schema_version": "v1.3.0-AC11-rc2"` | `"schema_version": "v1.4.0-AC11"` | Config |
| 1148 | `data_version="v1.3.0-AC11"` | `data_version="v1.4.0-AC11"` | Gate (protocol linkage) |
| 1154 | `protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md"` | `protocol="AC11_PREREGISTRATION_V1_4_0_AC11.md"` | Gate (protocol linkage) |
| 1156 | `critic_signoff=None` | `critic_signoff="APPROVED"` (after critic review) | Gate (governance) |

### 5.3 Changes that ARE protocol-changing (Category C — prohibited without new preregistration)

- Any change to `ci_methods` or `hac_methods` lists (lines 130-142)
- Any change to `n_bootstrap` (line 120), `block_len` (line 121), `subsample_b` (line 122), `ci_levels` (line 123)
- Any change to `n_rep` (line 117), `n` (line 118), `alpha` (line 119)
- Any change to `comp_seed` formula (line 230-231)
- Any change to `DGP_SIZE_VALID_CI` map (lines 237-550) — including adding AC-N12/AC-P10 back

### 5.4 Checkpoint/resume verification (fail-closed)

`ac11_runner_common.py` `validate_checkpoint_provenance` (lines 180-261): fail-closed; checks code_version, schema_version, base_seed, series, execution_mode, series_seed, task_manifest_hash, source_content_hash, prereg_hash, config parameters. Incompatible checkpoints REJECTED, never silently accepted. **This must be verified after any code remediation.**

### 5.5 Serial/parallel equivalence

Per §15: "Serial vs parallel equivalence verified (exact float match, rtol=1e-12, atol=1e-15)." The parallel runner is self-described STAGING-ONLY and not confirmatory-capable. Equivalence must be established before any confirmatory use of parallel execution.

---

## 6. Independent critic requirements

### 6.1 What must be independent

Per §20 and §16 el.6:
- **Independent self-audit** confirms implementation correctness (condition #6)
- **Independent critic signoff** = APPROVED (§20 row 4) — required before `can_run_confirmatory = ALLOW`
- Critic must be **external** — cannot be self-approved (preregistration §19, gate line 1156 comment)

### 6.2 Artifacts the critic must receive

| Artifact | Path | Purpose |
|----------|------|---------|
| Frozen preregistration v1.4.0-AC11 | `B_protocols_governance/AC11_PREREGISTRATION_V1_4_0_AC11.md` | Governing protocol; SHA `F79AFAF6…` |
| Preregistration SHA record | `B_protocols_governance/AC11_PREREGISTRATION_SHA256.txt` | SHA fixation proof |
| RC2 serial runner | `D_code_technical/rc2_canonical_code/run_ac11_confirmatory.py` | Code under review |
| RC2 manifest | `D_code_technical/rc2_canonical_code/SHA256_MANIFEST.json` | Code content hash `28913cf6…` |
| Shared orchestration | `D_code_technical/rc2_canonical_code/ac11_runner_common.py` | Checkpoint/resume, stop enforcement |
| Experiment Gate | `research_platform/experiment_engine/experiment_gate.py` | Gate logic |
| Validation A evidence | `C_statistical_evidence/validation_A/` | Historical (non-confirmatory) results |
| Validation B evidence | `C_statistical_evidence/validation_B/` | Historical (non-confirmatory) results |
| Release locks | `B_protocols_governance/release_lock_seed_provenance/` | Current (misaligned) locks |
| STOP file | `user_data/autonomous_stop.txt` | Governance state |
| Owner decisions log | `B_protocols_governance/AC11_OWNER_DECISIONS_LOG.md` | D1-D9 decisions |
| Stage 9 report | `D:\ft_userdata\AC11_STAGE9_INDEPENDENT_AUDIT_AND_PASS_RECOVERY.md` | Prior audit |
| Stage 8 report | `D:\ft_userdata\AC11_STAGE8_CRITICAL_FORENSIC_RECONCILIATION.md` | Prior forensic reconciliation |

### 6.3 Results the critic must reproduce

The critic must NOT execute confirmatory computations (seeds must not be consumed). The critic must:

1. Verify SHA-256 of frozen preregistration = `F79AFAF6…`
2. Verify RC2 manifest hash = `28913cf6…` against actual source files
3. Verify RC2 runner conformance to frozen v1.4.0-AC11 (seed pins, version pins, gate protocol)
4. Verify task count = 278/series from `DGP_SIZE_VALID_CI`
5. Verify Reading B contradiction (ci_coverage entries exist but FAIL bands)
6. Verify §16 conditions #1-#9 status (4 satisfied, 5 not satisfied, #7 scientifically uncertain)
7. Verify §20 governance preconditions (all 7; 2 done, 5 not done)
8. Verify no confirmatory seeds consumed
9. Verify STOP file active
10. Verify no release lock aligned with v1.4.0-AC11/RC2

### 6.4 Hashes and versions the critic must check

| Item | Expected hash/version | Source |
|------|----------------------|--------|
| Preregistration v1.4.0-AC11 SHA-256 | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | `AC11_PREREGISTRATION_SHA256.txt` |
| RC2 source manifest SHA-256 | `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` | `SHA256_MANIFEST.json` line 2 |
| RC2 code_version | `v1.4.0-AC11` (currently `v1.3.0-AC11-rc1`) | Prereg §2; code line 145 |
| RC2 schema_version | `v1.4.0-AC11` (currently `v1.3.0-AC11-rc2`) | Code line 146 |
| Confirmatory A seed | `555774268` (currently `2026112703`) | Prereg §2 el.14; code line 126 |
| Confirmatory B seed | `2026112704` | Prereg §2 el.14; code line 127 |

### 6.5 Conflicts of interest and dependencies to exclude

- Critic must not be the same person/model who authored RC2 code or Stage 8/9 reports
- Critic must not have a stake in AC-11 PASS outcome
- Critic must not have access to Protected Holdout
- Critic must not generate or consume confirmatory seeds
- Critic signoff cannot be self-issued (preregistration §19)
- Critic must use a different model provider than the code author (per §15: "different model provider — ChatGPT/OpenAI")

### 6.6 What `APPROVED` means

`APPROVED` = the independent critic confirms:
1. The frozen preregistration v1.4.0-AC11 is correctly identified (SHA-256 verified)
2. The RC2 code conforms to v1.4.0-AC11 after remediation (seed pins, versions, gate protocol)
3. The task inventory (278/series) is correctly enumerated
4. The Reading B contradiction is documented and owner-adjudicated
5. No statistical protocol changes are proposed (frozen preserved)
6. The release lock draft aligns with v1.4.0-AC11/RC2

`APPROVED` does NOT mean the critic predicts condition #7 will pass. It means the critic approves the protocol and code as ready for confirmatory execution.

### 6.7 Existing requirements vs. additional trust architecture

| Requirement | Source | Required for original AC-11 PASS? |
|-------------|--------|-----------------------------------|
| Independent critic signoff = APPROVED | §20 row 4; §16 el.6 | YES |
| Preregistration SHA-256 recorded | §20 row 5 | YES (DONE) |
| Canonical code RC2 designated | §20 row 6 | YES (DONE) |
| Seed allocation resolved | §20 row 7 | YES (DONE) |
| Research Status lifted from PAUSED | §20 row 1 | YES |
| `autonomous_stop.txt` addressed | §20 row 2 | YES |
| `can_run_confirmatory = ALLOW` | §20 row 3 | YES |
| Release authority (Trust Root U6) | Trust Root briefing | For release path, not §20 literal |
| External timestamp (RFC3161 TSA) | M-3/G-3 | Trust architecture, not §20 literal |
| Trust Root E.1-E.11 (key, anchor, broker, etc.) | Trust Root briefing | Trust architecture, not §20 literal |
| S-01 mode / δ / family F | Multiple Testing Open Decision §6 | Changes acceptance criterion → new prereg version |

**The critic's mandate is limited to the statistical protocol and code conformance.** Trust architecture items (release authority, external timestamp, trust root) are owner decisions outside the critic's statistical mandate.

---

## 7. Condition #7 scientific uncertainty

Condition #7 (§16 el.7): "HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP combination."

### 7.1 Method composition (from frozen prereg §2 el.6, §3.7)

| Family | Methods | Applicable DGP structures |
|--------|---------|--------------------------|
| HAC (3) | hac_fixed_lag, hac_andrews, hac_prewhiten | IID, hetero-only / IID / Serial dependence |
| Bootstrap/wild/subsampling (9) | block_bootstrap_studentized, stationary_bootstrap_studentized, wild_bootstrap_studentized_rademacher, wild_bootstrap_studentized_mammen, dependent_wild_bootstrap_studentized_rademacher, dependent_wild_bootstrap_studentized_mammen, block_wild_bootstrap_studentized_rademacher, block_wild_bootstrap_studentized_mammen, subsampling_studentized | Per §3.7 table |

### 7.2 Existing development/calibration results (NOT CREDITABLE for confirmatory)

| Method | DGP | Result | Seed | Creditable? |
|--------|-----|--------|------|-------------|
| block_bootstrap_studentized | AC-N1 | Staging PASS | dev 2026112701 | NO (dev seed, not confirmatory) |
| Wild-bootstrap | AC-N1 | Staging FAIL | dev 2026112701 | NO (dev seed, not confirmatory) |
| hac_fixed_lag | AC-N4 | Validation A PASS | Val A 2026112502 | NO (not confirmatory seed/version) |
| hac_fixed_lag | AC-N11 | Validation A PASS | Val A 2026112502 | NO (not confirmatory seed/version) |
| hac_fixed_lag | AC-N12 | Validation A/B computed | Val A/B 2026112502/03 | NO (FAIL bands; AC-N12 excluded by Reading B) |
| hac_fixed_lag | AC-P10 β₁=0.4 | Validation A/B computed | Val A/B 2026112502/03 | NO (FAIL bands; AC-P10 excluded by Reading B) |

**HAC:** Scientifically plausible — passing candidates exist (AC-N4, AC-N11 in Validation A), but Validation A is NOT confirmatory (wrong seed, wrong version, not under gate).

**Bootstrap:** SCIENTIFICALLY UNCERTAIN. No bootstrap/wild-subsampling CI coverage computed under frozen confirmatory procedure.

**Wild-bootstrap:** SCIENTIFICALLY UNCERTAIN. Same as bootstrap.

**Subsampling:** NOT required for #7. Documented blocker — CANNOT BE MET at n=300 (§5.2).

### 7.3 Can a scientifically justified hypothesis of PASS be formulated?

**Cannot be declared proven:** No confirmatory results exist. Confirmatory A and B have not been executed.

**Cannot be declared impossible:** No analysis demonstrates that no bootstrap/wild-bootstrap method can achieve coverage within MC CI at n=300 for any DGP. Staging results are not creditable (wrong seeds, wrong version).

**Conclusion: SCIENTIFICALLY UNCERTAIN.** Confirmatory execution is required to determine feasibility. No amount of documentation can substitute.

### 7.4 What confirmatory results mean for PASS/FAIL

| Outcome | Meaning for condition #7 | Meaning for AC-11 PASS |
|---------|-------------------------|----------------------|
| HAC ≥1 passing + bootstrap ≥1 passing + wild-bootstrap ≥1 passing | Condition #7 SATISFIED | PASS possible (if all other §16 conditions met) |
| Bootstrap family: zero passing method×DGP | Condition #7 FAILS | AC-11 PASS unachievable without protocol change (prohibited under frozen) |
| Wild-bootstrap family: zero passing method×DGP | Condition #7 FAILS | AC-11 PASS unachievable without protocol change (prohibited under frozen) |
| HAC family: zero passing | Condition #7 FAILS | AC-11 PASS unachievable without protocol change (prohibited under frozen) |

**Interpretation:** §16 el.7 requires each family to have ≥1 passing method×DGP combination. It does NOT state each series must independently have a passing candidate. Since both series use the same methods and parameters (frozen), a passing combination in either series satisfies the family requirement. The per-cell criterion (all 3 levels within MC CI) must hold.

### 7.5 Scientific questions unresolvable without confirmatory execution

1. Will any bootstrap method achieve coverage within MC CI bands at n=300 for any size-valid DGP?
2. Will any wild-bootstrap method achieve coverage within MC CI bands at n=300 for any size-valid DGP?
3. Will HAC methods reproduce Validation A passes (AC-N4, AC-N11) under confirmatory seeds?
4. What is the per-task runtime under confirmatory seeds (affects wall-clock planning)?
5. Will serial and parallel execution produce bit-identical results?

---

## 8. Minimum dependency-ordered recovery path

| Step | Prerequisite | Task | Responsible | Expected artifact | Completion criterion | Blocks next step? |
|------|-------------|------|-------------|-------------------|---------------------|-------------------|
| 1 | None | Owner adjudicates Reading B / §5.3 contradiction (Option A, B, or C) | Owner | Owner decision record; deviation documentation or addendum | Condition #9 status resolved (SATISFIED or documented partial) | Yes — unblocks path |
| 2 | Step 1 | Owner approves release authority for v1.4.0-AC11/RC2; aligns release lock to frozen SHA `F79AFAF6…` and RC2 manifest `28913cf6…` | Owner | Release Lock draft (not activated) | Release authority established; lock aligned | Yes — unblocks release |
| 3 | Steps 1-2 | RC2 technical remediation: re-pin confirm_A=555774268, code_version/schema_version/phase to v1.4.0-AC11, update Gate data_version/protocol | OpenCode (technical, protocol-preserving) | Remediated runner source | Seed pins correct; versions correct; gate protocol correct | Yes — unblocks conformance |
| 4 | Step 3 | Verify task manifest (278/series), checkpoint/resume fail-closed, serial/parallel equivalence | OpenCode | Verification report | All checks pass | Yes — unblocks code readiness |
| 5 | Steps 1-4 | Independent code/protocol review by external critic | Independent critic | Critic review report | Signoff = APPROVED or NOT APPROVED | Yes — required for gate |
| 6 | Step 5 | Release bundle verification: manifest hash, task count, seed allocation, no statistical changes | OpenCode + owner | Release bundle verification report | Bundle matches frozen prereg + RC2 manifest | Yes — unblocks gate |
| 7 | Steps 1-6 | Owner verifies all §20 preconditions: Research Status lifted, STOP addressed, can_run_confirmatory=ALLOW, critic APPROVED, SHA recorded, RC2 designated, seeds resolved | Owner | Governance confirmation | All 7 §20 preconditions met | Yes — required for gate pass |
| 8 | Step 7 | Real Gate evaluation (ExperimentGate can_run_confirmatory) | Gate (system) | Gate verdict | `can_run_confirmatory = ALLOW` | Yes — required for confirmatory |
| 9 | Step 8 | Separate authorization for Confirmatory A (seed 555774268) | Owner | Authorization record | Owner explicitly authorizes Series A | Yes — seed consumption |
| 10 | Step 9 | Confirmatory A execution (278 tasks, seed 555774268) | System (after gate ALLOW) | Checkpoint files, per-DGP results | 278 tasks computed; seed consumed | Yes — Series A done |
| 11 | Step 10 | Separate authorization for Confirmatory B (seed 2026112704) | Owner | Authorization record | Owner explicitly authorizes Series B | Yes — seed consumption |
| 12 | Step 11 | Confirmatory B execution (278 tasks, seed 2026112704) | System (after gate ALLOW) | Checkpoint files, per-DGP results | 278 tasks computed; seed consumed | Yes — Series B done |
| 13 | Steps 10-12 | Independent self-audit confirms implementation correctness (condition #6) | Independent auditor | Self-audit report | Implementation verified | Yes — condition #6 |
| 14 | Steps 10-13 | Verify §16 conditions #1, #2, #7 against confirmatory results | OpenCode + critic | Condition verification report | All conditions assessed | Yes — final PASS/FAIL |
| 15 | Step 14 | Final independent audit (external reviewer) | External auditor | Final audit report | AC-11 COMPLETED only if all 9 §16 conditions satisfied | Yes — final |

**Critical gates that cannot be bypassed:** critic signoff, `can_run_confirmatory = ALLOW`, PAUSED lifted, STOP addressed, release authority, seeds `555774268` and `2026112704` must NOT be consumed before governance preconditions are met.

---

## 9. Exact owner decisions

| ID | Source requirement | Exact question to owner | Permissible options | Consequences | Blocks next stage? | OpenCode can execute without decision? |
|----|-------------------|------------------------|---------------------|--------------|-------------------|--------------------------------------|
| OD-1 | §16 el.9; §4; §5.3 | Adjudicate Reading B §5.3 literal contradiction: stand on "No CI coverage computed" (document Val A/B ci_coverage as deviation) OR clarify via addendum ("No VALID/passing CI coverage computed") OR formal deviation classification? | (a) Stand on literal; (b) Clarify via addendum; (c) Formal deviation classification | (a) #9 not fully honored until deviation documented; (b) reconciles via separate document (if accepted); (c) names deviation precisely | Yes — #9 resolution unblocks path | NO — owner only |
| OD-2 | §20; Trust Root U6 | Establish release authority for v1.4.0-AC11/RC2; align release lock to source manifest `28913cf6…`, prereg `F79AFAF6…`, task_count 278? | (a) Align and establish; (b) decline | (a) Enables confirmatory; (b) path remains blocked | Yes — release authority | NO — owner only |
| OD-3 | §20 row 4 | Appoint independent critic and obtain signoff = APPROVED before confirmatory? | (a) Appoint + approve; (b) not yet | (a) Required for `can_run_confirmatory=ALLOW`; (b) blocks | Yes | NO — external critic |
| OD-4 | §20 row 1 | Lift Research Status from PAUSED? | (a) Lift (with critic + governance); (b) keep PAUSED | (a) Required for confirmatory; (b) blocks | Yes | NO — owner + governance |
| OD-5 | §20 row 2 | Address `autonomous_stop.txt = STOP` per governance? | (a) Address per governance; (b) keep STOP | (a) Required; (b) `enforce_stop` halts execution | Yes | NO — owner/governance |
| OD-6 | §20 row 3 | Authorize `can_run_confirmatory = ALLOW` after all preconditions met? | (a) ALLOW; (b) NOT ALLOW | (a) Gate passes; (b) BLOCK | Yes | NO — gate result after preconditions |
| OD-7 | Multiple Testing Open Decision §6 | Select S-01 mode (descriptive-only / claim-bearing TOST+FWER / simultaneous bands)? | (a) Descriptive-only; (b) claim-bearing TOST+FWER; (c) simultaneous bands | (a) No validity claim; (b)/(c) changes acceptance criterion → requires prereg amendment | Yes (if claim-bearing) | NO — owner + methodologist |
| OD-8 | Same doc §6 | Select equivalence margin δ (if TOST+FWER)? | (a) Pre-register δ value; (b) not select | (a) Changes acceptance criterion → new prereg version; (b) descriptive-only | Yes (if claim-bearing) | NO — owner + statistical expert |
| OD-9 | Same doc §6 | Establish claim-bearing family F composition + family_size? | (a) Define F (633 is unapproved candidate); (b) not establish | (a) Changes acceptance criterion; (b) descriptive-only | Yes (if claim-bearing) | NO — owner + methodologist |
| OD-10 | M-3/G-3 | Obtain external trusted timestamp (RFC3161 TSA / OpenTimestamps) on preregistration SHA-256? | (a) Obtain timestamp; (b) documented waiver | (a) Strengthens provenance; (b) less evidence | No (not in §20 literally) | NO — owner / external TSA |
| OD-11 | Trust Root E.1-E.11 | Deploy trust-root architecture (key, anchor, broker, execution authorization, consumed-ID ledger, runtime time, revocation)? | (a) Deploy; (b) defer | (a) Required for trusted execution path; (b) statistical route possible without it | No (not §20 literal) | NO — owner |

**Decisions already made (not OpenCode's role):**
- D1 (RC2 canonical): DONE (owner)
- D2 (v1.4.0-AC11 preregistration): DONE (owner)
- D3 (Reading B adopted): DONE (owner) — but §5.3 literal text needs OD-1 clarification
- D4 (12-method set): DONE (owner)
- D5 (documented blockers): DONE (owner)
- D6 (seed allocation 555774268 / 2026112704): DONE (owner)

---

## 10. Explicitly prohibited actions before approval

The following actions are **prohibited** until the owner has made decisions OD-1 through OD-6 and all §20 preconditions are met:

1. **Do not run Confirmatory A or B.** Neither series may be executed under the current state.
2. **Do not consume seeds `555774268` or `2026112704`.** Both are allocated but unused. Re-use of consumed seed `2026112703` is prohibited.
3. **Do not generate new seeds.** No new seeds may be created after preregistration is frozen.
4. **Do not open Protected Holdout.** Phase G remains inaccessible.
5. **Do not modify the frozen preregistration v1.4.0-AC11.** No element may be changed after seeing confirmatory results; the document is FROZEN.
6. **Do not change Research Status, STOP file, Gate, HoldoutGuard, or `can_run_confirmatory`.** These remain PAUSED / STOP / NOT ALLOW.
7. **Do not create or activate a Release Lock.** The agent may prepare a draft only; creation and activation require owner decision OD-2.
8. **Do not modify owner decision records.** D1-D9 and OD records are owner-owned.
9. **Do not modify published GitHub files.** No changes to repository artifacts.
10. **Do not push.** No git push or repository modification.
11. **Do not make decisions on behalf of the owner.** OD-1 through OD-11 are owner decisions only.
12. **Do not execute the 442 missing bootstrap/wild/subsampling tasks.** These are part of confirmatory execution and require gate ALLOW.
13. **Do not claim AC-11 PASS based on documentation, staging, or Validation A/B.** Validation A/B results are NOT CREDITABLE for confirmatory (wrong seeds, wrong versions).
14. **Do not change CI methods, bootstrap parameters, task inventory, DGP applicability, or acceptance criteria.** These are frozen under v1.4.0-AC11 §2.

---

## 11. GO/NO-GO matrix

| Dimension | Current state | Required for GO | Status |
|-----------|--------------|-----------------|--------|
| Research Status | PAUSED | Lifted | NOT DONE |
| `autonomous_stop.txt` | STOP (6 bytes) | Addressed per governance | NOT DONE |
| `can_run_confirmatory` | NOT ALLOW (gate blocks) | ALLOW | NOT DONE |
| Critic signoff | NOT APPROVED (Stage 1) | APPROVED (external) | PENDING |
| Release authority | BLOCKED (no aligned lock) | Established; lock aligned to v1.4.0-AC11/RC2 | NOT DONE |
| RC2 code conformance | Non-conformant (v1.3.0, wrong seed, wrong gate) | v1.4.0-AC11; confirm_A=555774268; gate protocol v1.4.0 | NOT DONE |
| Reading B | Literal contradiction (ci_coverage exists on AC-N12/P10) | Owner adjudication (OD-1) | OWNER DECISION REQUIRED |
| Seeds | `555774268` and `2026112704` unconsumed | Must remain unconsumed until GO | COMPLIANT |
| Condition #1 | NOT SATISFIED (bootstrap/wild not computed) | Computed in confirmatory | NOT SATISFIED |
| Condition #2 | NOT SATISFIED | All 3 levels within MC CI for passing cells | NOT SATISFIED |
| Condition #3 | NOT SATISFIED | Both A and B computed | NOT SATISFIED |
| Condition #4 | SATISFIED | Methods fixed before confirmatory | SATISFIED |
| Condition #5 | SATISFIED | SHA-256 fixed before confirmatory | SATISFIED |
| Condition #6 | NOT SATISFIED | Independent self-audit | NOT DONE |
| Condition #7 | SCIENTIFICALLY UNCERTAIN | Each family ≥1 passing method×DGP | UNKNOWN |
| Condition #8 | SATISFIED | Failures documented as blockers | SATISFIED |
| Condition #9 | PARTIALLY CONTRADICTED | Reading B recorded and honored | OWNER DECISION REQUIRED |

**Overall: NO-GO.** Confirmatory A/B must NOT be executed under the current state.

**Conditions for a future GO:** All §20 preconditions met; critic APPROVED; `can_run_confirmatory = ALLOW`; release authority established; RC2 runner re-pinned to v1.4.0-AC11 / seed 555774268; Reading B adjudicated; S-01/δ/family F decided (if claim-bearing); owner explicitly authorizes.

---

## 12. Evidence index with exact paths, SHA-256, source lines and JSON keys

| # | Evidence | Path | Hash / Key | What it confirms |
|---|----------|------|------------|------------------|
| E1 | Frozen preregistration v1.4.0-AC11 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_PREREGISTRATION_V1_4_0_AC11.md` | SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` (Get-FileHash confirmed) | §2 elements, §4 Reading B, §5.3, §6 matrix, §7 phases, §10 multiple testing, §13 checkpoint, §14 SHA fixation, §16 conditions, §19 prohibited actions, §20 preconditions |
| E2 | Preregistration SHA record | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_PREREGISTRATION_SHA256.txt` | SHA-256 `F79AFAF6…` on line 10; file SHA-256 `34EB3E4C6C43EF0BED1053875AF7BE9EE5DAD0C53A5F6E7E183E22E195F7F419` | SHA recorded before confirmatory; bound to RC2 manifest `28913cf6…` |
| E3 | RC2 serial runner | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\run_ac11_confirmatory.py` | Lines 125-126 (seeds: confirm_A=2026112703 WRONG, confirm_B=2026112704 ✓); lines 145-147 (versions wrong); line 116 (phase wrong); lines 1148-1154 (gate: data_version v1.3.0-AC11, protocol v1.3.0, critic_signoff=None); lines 237-550 (DGP_SIZE_VALID_CI, 278/series); line 333 (comment quotes "No CI coverage is computed for AC-N12/AC-P10."); lines 2-9 (docstring: v1.1.1-AC11, seed 2026112703) | RC2 non-conformance to frozen v1.4.0-AC11 |
| E4 | RC2 source manifest | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\SHA256_MANIFEST.json` | Line 2: `_manifest_hash = 28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`; lines 3-10: 8 module hashes | RC2 code manifest hash; referenced by NO release lock |
| E5 | RC2 shared orchestration | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\ac11_runner_common.py` | Lines 52-66 (task identity 4-tuple); lines 180-261 (fail-closed resume); line 560 (enforce_stop); lines 230-231 (comp_seed formula) | Canonical task identity; fail-closed checkpoint; STOP enforcement |
| E6 | Validation A AC-N12 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\C_statistical_evidence\validation_A\dgp_AC-N12.json` | Line 60410: `ci_coverage` {90%: 0.8735, 95%: 0.9297, 99%: 0.9784} for hac_fixed_lag; line 60402 `"applicable": true`, line 60404 `"size_valid": false` for hac_prewhiten | ci_coverage EXISTS on AC-N12 (contradicts §5.3 literal); all FAIL bands; internal inconsistency |
| E7 | Validation A AC-P10 β₁=0.4 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\C_statistical_evidence\validation_A\dgp_AC-P10_beta1_0.4.json` | Line 60501: `ci_coverage` {90%: 0.8711, 95%: 0.9272, 99%: 0.9826} for hac_fixed_lag; line 60494 `"size_valid": false` | ci_coverage EXISTS on AC-P10 (contradicts §5.3 literal); all FAIL bands |
| E8 | Validation B AC-N12 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\C_statistical_evidence\validation_B\dgp_AC-N12.json` | Line 60410: `ci_coverage` {90%: 0.8691, 95%: 0.9268, 99%: 0.9799} for hac_fixed_lag | ci_coverage EXISTS on AC-N12 in Val B; all FAIL bands |
| E9 | Validation B AC-P10 β₁=0.4 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\C_statistical_evidence\validation_B\dgp_AC-P10_beta1_0.4.json` | Line 60501: `ci_coverage` {90%: 0.8713, 95%: 0.9310, 99%: 0.9817} for hac_fixed_lag | ci_coverage EXISTS on AC-P10 in Val B; all FAIL bands |
| E10 | Release lock main | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\release_lock_seed_provenance\AC11_RELEASE_LOCK.json` | `lock_version`: v1.4.1-rc3; `protocol_version`: v1.4.1-RC3-DRAFT; prereg SHA `92ce9ada…`; source manifest `e86c052e…`; task_count 278 | No lock aligns with v1.4.0-AC11/RC2 |
| E11 | Release lock RC3 variant | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\release_lock_seed_provenance\AC11_RELEASE_LOCK_RC3.json` | prereg SHA `01b9982a…` (DIFFERENT from E10); source manifest `b7cb6203…`; task_count 278 | Two RC3 locks internally inconsistent |
| E12 | Release lock RC4 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\release_lock_seed_provenance\AC11_RELEASE_LOCK_RC4.json` | `lock_version`: v1.4.1-rc4; prereg SHA `663be968…`; source manifest `0ab566bf…`; task_count 275; `confirmatory_use_prohibited`: true | Diagnostic variant; non-confirmatory |
| E13 | Experiment Gate | `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` | `can_run_confirmatory` logic: requires registry, critic_signoff==APPROVED, data_version match, params match; `ExperimentGate()` with no registry → BLOCK | Gate would BLOCK under current state |
| E14 | STOP file | `D:\ft_userdata\user_data\autonomous_stop.txt` | Content `STOP`, 6 bytes; SHA-256 `61178BCE3FE449D77FB07ECAC554330754DD70765362506D08579DF57128D796` | STOP enforced; `enforce_stop` raises `StopEnforced` |
| E15 | Independent critic Stage 1 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_INDEPENDENT_CRITIC_REVIEW_STAGE1.md` | Status: NOT APPROVED | Critic signoff pending |
| E16 | Owner decisions log | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_OWNER_DECISIONS_LOG.md` | Entry D3 (Reading B); Entry D6 (seed allocation 555774268/2026112704); D1-D9 | Owner decisions recorded |
| E17 | Stage 9 report | `D:\ft_userdata\AC11_STAGE9_INDEPENDENT_AUDIT_AND_PASS_RECOVERY.md` | SHA-256 `35CC6672424738C0B13C7B22F26CAC74409F5A897E572CD72E5E2C3E91F5CE4B` | Prior independent audit |
| E18 | Stage 8 report | `D:\ft_userdata\AC11_STAGE8_CRITICAL_FORENSIC_RECONCILIATION.md` | SHA-256 `E5DDACE563FD6323D00D08F263E67FA0F091BC6353C6233265D5FE0C1B4860BC` | Prior forensic reconciliation |
| E19 | Package SHA256SUMS | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\SHA256SUMS.txt` | 212 entries, 0 missing/extra | Package inventory (213 files / 212 checksums; docs claim 211/210 → CONTRADICTED) |

---

## 13. Read-only compliance confirmation

Confirmed: No Confirmatory A/B executed; seeds `555774268` and `2026112704` NOT consumed; no replacement seeds generated; Protected Holdout not opened; `autonomous_stop.txt` NOT modified (content `STOP`, 6 bytes); Research Status NOT changed; `can_run_confirmatory` NOT changed; Experiment Gate / HoldoutGuard NOT changed; frozen preregistration v1.4.0-AC11 NOT modified (SHA-256 `F79AFAF6…` confirmed); no Release Lock created or altered; original historical evidence NOT modified; no GitHub push; no PASS claimed based on documentation or staging. All investigation was read-only against primary source code, primary artifacts, governance records, and package evidence.

---

## 14. Decisions expected from the owner

The owner must make the following decisions (OpenCode cannot make them):

1. **OD-1 — Reading B adjudication:** Select Option A (stand on literal text, document deviation), Option B (owner addendum clarifying "No VALID/passing CI coverage computed"), or Option C (formal deviation classification). This resolves condition #9.

2. **OD-2 — Release authority:** Approve release authority for v1.4.0-AC11/RC2 and align the Release Lock to frozen preregistration SHA `F79AFAF6…`, RC2 source manifest SHA `28913cf6…`, and task_count 278.

3. **OD-3 — Independent critic:** Appoint an independent external critic and obtain signoff = APPROVED.

4. **OD-4 — Research Status:** Lift Research Status from PAUSED (with critic + governance).

5. **OD-5 — STOP file:** Address `autonomous_stop.txt = STOP` per governance.

6. **OD-6 — Gate authorization:** Authorize `can_run_confirmatory = ALLOW` after all preconditions are met.

7. **OD-7/OD-8/OD-9 — Multiple testing (if claim-bearing):** Select S-01 mode, equivalence margin δ, and claim-bearing family F. These change the acceptance criterion and would require a new preregistration version. If descriptive-only, these are not needed.

8. **OD-10/OD-11 — Trust architecture (optional):** External timestamp and trust-root deployment. Not required by §20 literally.

---

## 15. Tasks OpenCode can perform without additional permissions

OpenCode may perform the following read-only and technical tasks without owner decision:

1. Read-only inspection of all primary artifacts (already completed for this dossier).
2. Verification of SHA-256 hashes against primary sources (completed).
3. Verification of ci_coverage entries in Validation A/B (completed).
4. Verification of RC2 code non-conformance (completed).
5. Verification of release lock misalignment (completed).
6. Preparation of the RC2 technical remediation specification (Section 5 of this document).
7. Preparation of the draft Release Lock contents (Section 4.4 — for owner review only, NOT to be created or activated).
8. Preparation of the independent critic requirements (Section 6).
9. Condition #7 scientific uncertainty analysis (Section 7).
10. Dependency-ordered recovery path (Section 8).
11. GO/NO-GO matrix (Section 11).
12. Evidence index (Section 12).

OpenCode must NOT: create or activate a Release Lock; modify any source file; modify the frozen preregistration; modify governance state (STOP, Research Status, Gate, HoldoutGuard); consume confirmatory seeds; generate new seeds; open Protected Holdout; push to GitHub; modify owner decision records; or make owner decisions.

---

## 16. Tasks requiring an independent critic

The following require an independent external critic (not OpenCode, not the owner):

1. Independent code/protocol review of remediated RC2 runner against frozen v1.4.0-AC11.
2. Critic signoff = APPROVED (required for `can_run_confirmatory = ALLOW` under §20 row 4).
3. Independent self-audit confirming implementation correctness (condition #6 under §16).
4. Final independent audit after confirmatory execution.
5. Verification of all hashes and versions listed in Section 6.4.

The critic must be external (different model provider than the code author), must not have a stake in the AC-11 PASS outcome, and must not self-issue signoff.

---

## 17. Conditions that must be met before the first confirmatory computation

All of the following must be true before Confirmatory A (seed `555774268`) is executed:

1. Owner adjudicates Reading B (OD-1) — condition #9 resolved.
2. Owner establishes release authority and aligns Release Lock to v1.4.0-AC11/RC2 (OD-2).
3. RC2 technical remediation complete: confirm_A=555774268, code_version=v1.4.0-AC11, schema_version=v1.4.0-AC11, phase=v1.4.0-AC11, Gate data_version="v1.4.0-AC11", Gate protocol="AC11_PREREGISTRATION_V1_4_0_AC11.md".
4. Task manifest verified: 278 tasks/series from `DGP_SIZE_VALID_CI`.
5. Checkpoint/resume fail-closed provenance validated.
6. Serial/parallel equivalence verified (if parallel used).
7. Independent critic signoff = APPROVED.
8. Research Status lifted from PAUSED.
9. `autonomous_stop.txt` addressed per governance.
10. `can_run_confirmatory = ALLOW` via real gate evaluation.
11. Owner explicitly authorizes Confirmatory A (separate from gate ALLOW).
12. S-01 mode / δ / family F decided if claim-bearing (OD-7/OD-8/OD-9) — otherwise descriptive-only.

**Seeds `555774268` and `2026112704` must NOT be consumed before all the above are met.**

---

## 18. Does the proposed route preserve the possibility of the original AC-11 PASS?

**Yes.** The proposed recovery path (Scenario A — original frozen v1.4.0-AC11 PASS route) preserves all nine §16 conditions, the frozen methods and parameters, the acceptance criteria, the seeds, and the SHA-256 fixation. No element of the frozen protocol is changed. The route requires:

- Owner adjudication of Reading B (condition #9) without editing the frozen text.
- Release authority aligned to v1.4.0-AC11/RC2 without creating a new protocol version.
- Technical remediation of the RC2 runner that is protocol-preserving (seed pins, version pins, gate protocol linkage only).
- Independent critic signoff = APPROVED.
- All §20 governance preconditions met.
- Confirmatory A and B executed with seeds `555774268` and `2026112704` (unconsumed until GO).
- Condition #7 determined by confirmatory execution (scientifically uncertain until then).

If condition #7 fails after confirmatory execution (zero passing in bootstrap or wild-bootstrap), the original AC-11 PASS becomes unachievable without a protocol change — which would require a new preregistration version and would NOT be the original v1.4.0-AC11 PASS. That determination can only be made after confirmatory execution, which has not occurred.

---

**SHA-256 of this document:** `3BB9524A317B7486F4F098F8521F04B53CD4A630D86DA5AFF95604881CBDCB51` (computed via `Get-FileHash -Algorithm SHA256` on the created file; note: embedding this hash in the file changes the hash, so the stated value is the hash at the time of this writing).

**End of Stage 10 Owner Decision Dossier. Stop after producing this report. No technical changes, publication, or experiments.**
