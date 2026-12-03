# HYBRID 3.0 — AC-11 STAGE 11: CRITICAL ERRATA & OWNER DECISION READINESS AUDIT

**Project:** HYBRID 3.0 — Phase AC-11 CI Coverage Confirmatory Validation  
**Report:** `D:\ft_userdata\AC11_STAGE11_CRITICAL_ERRATA_AND_OWNER_DECISION_READINESS_AUDIT.md`  
**Package under review:** `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\`  
**Date:** 2026-12-03  
**Mode:** STRICT READ-ONLY independent audit and errata preparation  
**Frozen protocol:** preregistration v1.4.0-AC11 — NOT modified, NOT to be modified by this document  
**Relationship to Stage 10:** This document is a SEPARATE audit/errata report. Stage 10 is NOT edited, rewritten, or republished by this document.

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

1. **§16 acceptance criteria:** 4 of 9 conditions are not yet satisfiable without confirmatory execution; condition #7 is scientifically uncertain; condition #9 is partially contradicted and requires owner adjudication (OD-1).
2. **§20 governance preconditions:** 3 of 7 are NOT DONE, 1 is PENDING (critic signoff), only 3 are DONE. Confirmatory execution is not authorized.
3. **Reading B:** a literal, VERIFIED contradiction between frozen §4/§5.3 ("No CI coverage is computed for AC-N12/AC-P10") and Validation A/B JSON containing `ci_coverage` entries for `hac_fixed_lag` on AC-N12 and AC-P10. This is a documented protocol deviation, not a satisfied condition.
4. **RC2 code non-conformance:** `confirm_A` pinned to consumed seed `2026112703` (frozen requires `555774268`); `code_version`/`schema_version`/`phase`/`data_version`/`protocol` all pin v1.3.0-AC11 (frozen requires v1.4.0-AC11); `critic_signoff=None` (requires APPROVED).
5. **Release authority BLOCKED:** none of the 3 release locks reference frozen preregistration SHA `F79AFAF6…` or RC2 source manifest SHA `28913cf6…`; RC4 carries `confirmatory_use_prohibited=true`.
6. **STOP file active** (`user_data/autonomous_stop.txt` = `STOP`, 6 bytes); Research Status = PAUSED; `can_run_confirmatory` not ALLOW.

**GO/NO-GO for confirmatory execution: NO-GO.** Confirmatory A/B must NOT be executed under the current state. Seeds `555774268` and `2026112704` must NOT be consumed.

The original AC-11 PASS route is preserved **in principle** but is not traversable until: owner adjudicates Reading B (OD-1), release authority is established (OD-2), independent critic signoff = APPROVED (OD-3), Research Status lifted (OD-4), STOP addressed (OD-5), `can_run_confirmatory = ALLOW` (OD-6), and RC2 is re-pinned to v1.4.0-AC11 / seed `555774268`.

---

## 2. GitHub identifier and SHA-256 of Stage 10 verified

| Field | Value |
|-------|-------|
| Repository | `Mark1l888/GITHUB` |
| Branch | `main` |
| Commit (HEAD at time of audit) | `1b9f244` "Add AC11 Stage 10 Owner Decision Dossier and Recovery Plan" |
| Stage 10 path in repo | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_STAGE10_OWNER_DECISION_DOSSIER_AND_RECOVERY_PLAN.md` |
| Stage 10 local path audited | `D:\ft_userdata\AC11_STAGE10_OWNER_DECISION_DOSSIER_AND_RECOVERY_PLAN.md` |
| Stage 10 SHA-256 (audited file) | `BF6745E8B40D57ADBE60CE8A9601A2DA465DB62CD92A065626664ADF2F9BB62E` |
| Stage 10 SHA-256 (GITHUB repo copy) | `BF6745E8B40D57ADBE60CE8A9601A2DA465DB62CD92A065626664ADF2F9BB62E` (identical) |
| Stage 10 SHA-256 claimed in task | `BF6745E8B40D57ADBE60CE8A9601A2DA465DB62CD92A065626664ADF2F9BB62E` (MATCH) |
| Frozen preregistration path | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_PREREGISTRATION_V1_4_0_AC11.md` |
| Frozen preregistration SHA-256 | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` (MATCH; verified via `Get-FileHash` and `AC11_PREREGISTRATION_SHA256.txt` line 10) |
| RC2 source manifest SHA-256 | `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` (`SHA256_MANIFEST.json` line 2) |

Verification method: `Get-FileHash -Algorithm SHA256` on both files; preregistration SHA cross-checked against `AC11_PREREGISTRATION_SHA256.txt`. Stage 10 commit message confirmed via `git log --oneline -5` in `D:\ft_userdata\GITHUB`.

---

## 3. Corrected §16 status count

### 3.1 The nine §16 conditions (source: preregistration v1.4.0-AC11 §16 "COMPLETED (AC-11)", lines 299-309)

Preregistration §16 defines AC-11 COMPLETED only if ALL of the following hold:

| # | Condition (paraphrased from §16) | Exact source |
|---|----------------------------------|--------------|
| 1 | CI coverage computed for HAC AND bootstrap AND wild-bootstrap on all size-valid DGPs with constant β₁ (except AC-P9 descriptive), per §6 matrix | §16 el.1, line 300 |
| 2 | All three confidence levels within MC CI of nominal for each passing method×DGP | §16 el.2, line 301 |
| 3 | Both Confirmatory A (seed 555774268) and Confirmatory B (seed 2026112704) computed — two independent series | §16 el.3, line 302 |
| 4 | Methods and parameters fixed in preregistration before confirmatory calculation | §16 el.4, line 303 |
| 5 | SHA-256 of preregistration fixed before confirmatory calculations (§14) | §16 el.5, line 304 |
| 6 | Independent self-audit confirms implementation correctness | §16 el.6, line 305 |
| 7 | HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP combination | §16 el.7, line 306 |
| 8 | Genuine failures (subsampling family, AC-N12/AC-P10) documented as blockers with evidence, not forced to PASS | §16 el.8, line 307 |
| 9 | The Reading B selection for AC-N12/AC-P10 is recorded and honored | §16 el.9, line 308 |

### 3.2 Per-condition status reassignment (read-only, primary evidence)

| # | Corrected status | Basis (primary evidence) |
|---|------------------|--------------------------|
| 1 | **NOT SATISFIED** | Confirmatory not executed; bootstrap/wild-bootstrap CI coverage not computed under confirmatory procedure. Only `hac_fixed_lag` appears in Val A/B (non-confirmatory, wrong seeds/versions). |
| 2 | **NOT SATISFIED** | No confirmatory results exist; no coverage within MC CI verified for any method×DGP under confirmatory seeds. |
| 3 | **NOT SATISFIED** | Neither Series A nor Series B executed (0/278 tasks each). Deferral Record 20261127: Series A halted at 26/304 under consumed seed `2026112703`; Series B never started. |
| 4 | **SATISFIED** | Methods and parameters fixed in v1.4.0-AC11 §2 (elements 1-21) before any confirmatory calculation; frozen. |
| 5 | **SATISFIED** | Preregistration SHA-256 `F79AFAF6…` recorded in `AC11_PREREGISTRATION_SHA256.txt` line 10 before confirmatory (fixation rule, lines 12-15). |
| 6 | **NOT SATISFIED** | Independent self-audit not yet performed; independent critic Stage 1 review = NOT APPROVED (`AC11_INDEPENDENT_CRITIC_REVIEW_STAGE1.md`). |
| 7 | **SCIENTIFICALLY UNCERTAIN** | No confirmatory bootstrap/wild-bootstrap results; cannot determine whether each family has ≥1 passing method×DGP at n=300 under confirmatory seeds. Staging results NOT CREDITABLE (wrong seeds/versions). |
| 8 | **SATISFIED** | Subsampling family and AC-N12/AC-P10 documented as genuine blockers with evidence (prereg §5.2-5.3; D5 Deferral Record; Owner Decisions Log D5). |
| 9 | **PARTIALLY CONTRADICTED / OWNER DECISION REQUIRED** | Reading B adopted (D3) but literal §4 line 131 / §5.3 line 162 ("No CI coverage is computed") contradicted by Val A/B `ci_coverage` entries for `hac_fixed_lag` on AC-N12/AC-P10. Owner adjudication (OD-1) required. See Section 5. |

### 3.3 Corrected §16 status count

| Status | Count | Conditions |
|--------|-------|------------|
| SATISFIED | **3** | #4, #5, #8 |
| NOT SATISFIED | **4** | #1, #2, #3, #6 |
| SCIENTIFICALLY UNCERTAIN | **1** | #7 |
| PARTIALLY CONTRADICTED / OWNER DECISION REQUIRED | **1** | #9 |
| **Total** | **9** | — |

### 3.4 Error in Stage 10 §6.3 (ERRATUM E-01)

Stage 10 §6.3 asserts: "§16: 4 satisfied, 5 not satisfied, #7 uncertain".  
This is **internally inconsistent**: 4 + 5 + 1 = 10, but §16 contains exactly 9 conditions. It also contradicts Stage 10's own §11 GO/NO-GO matrix, which lists #4, #5, #8 as SATISFIED (3), #1, #2, #3, #6 as NOT SATISFIED (4), #7 as SCIENTIFICALLY UNCERTAIN (1), #9 as PARTIALLY CONTRADICTED (1).  
**Corrected count: 3 SATISFIED, 4 NOT SATISFIED, 1 SCIENTIFICALLY UNCERTAIN, 1 PARTIALLY CONTRADICTED.** Stage 10's "4 satisfied" overcounts by one; "5 not satisfied" overcounts by one and omits the PARTIALLY CONTRADICTED category. This erratum does not edit Stage 10; it corrects the future interpretation of Stage 10.

---

## 4. Corrected §20 status count

### 4.1 The seven §20 preconditions (source: preregistration v1.4.0-AC11 §20, lines 362-372)

| # | Precondition | Required | Status (primary evidence) |
|---|--------------|----------|---------------------------|
| 1 | Research Status lifted from PAUSED | Yes | **NOT DONE** (Research Status = PAUSED; prereg §1 governing constraints) |
| 2 | `autonomous_stop.txt` addressed per governance | Yes | **NOT DONE** (content `STOP`, 6 bytes; SHA-256 `61178BCE3FE449D77FB07ECAC554330754DD70765362506D08579DF57128D796`) |
| 3 | `can_run_confirmatory = ALLOW` | Yes | **NOT DONE** (gate returns BLOCK; `critic_signoff=None`, no registry, no APPROVED review) |
| 4 | Independent critic signoff = APPROVED | Yes | **PENDING** (Stage 1 review NOT APPROVED; `AC11_INDEPENDENT_CRITIC_REVIEW_STAGE1.md`) |
| 5 | Preregistration v1.4.0-AC11 SHA-256 recorded | Yes | **DONE** (`AC11_PREREGISTRATION_SHA256.txt` line 10; fixation before confirmatory) |
| 6 | Canonical code RC2 designated | Yes | **DONE** (Owner Decision D1; RC2 canonical; Owner Decisions Log) |
| 7 | Seed allocation resolved (555774268 A / 2026112704 B) | Yes | **DONE** (Owner Decision D6; prereg §2 element 14) |

**No confirmatory execution may proceed until ALL conditions are met** (prereg §20 final sentence, line 374).

### 4.2 Corrected §20 status count

| Status | Count | Preconditions |
|--------|-------|---------------|
| DONE | **3** | #5, #6, #7 |
| NOT DONE | **3** | #1, #2, #3 |
| PENDING | **1** | #4 |
| **Total** | **7** | — |

### 4.3 Error in Stage 10 §6.3 (ERRATUM E-02)

Stage 10 §6.3 asserts: "§20: 2 done, 5 not done".  
This is **incorrect**. The primary preregistration §20 table (7 rows) shows 3 DONE, 3 NOT DONE, 1 PENDING. Even if PENDING is conservatively grouped with NOT DONE, the count is 3 DONE / 4 NOT DONE — not 2 / 5.  
**Corrected count: 3 DONE, 3 NOT DONE, 1 PENDING.** Stage 10 undercounts DONE by one and overcounts NOT DONE. This erratum does not edit Stage 10.

### 4.4 §16 vs §20 separation (requirement of the task)

§16 acceptance criteria (9 conditions) concern the **statistical completion** of AC-11 (coverage computed, MC CI bands, both series, frozen methods/parameters/SHA, self-audit, family requirement, documented blockers, Reading B honored).  
§20 governance preconditions (7 rows) concern the **permission to execute confirmatory** (Research Status, STOP file, gate ALLOW, critic APPROVED, SHA recorded, RC2 designated, seed allocation).  
Trust Root / release governance items (Release Lock alignment, RFC3161 timestamp, Trust Root E.1-E.11, S-01/δ/family F) are **additional** requirements from other governance documents; they are NOT part of the literal §20 seven-row table and must not be folded into §20 without a normative citation (Section 8).

---

## 5. Reading B — normative assessment

### 5.1 Literal text (frozen preregistration v1.4.0-AC11)

- **§4 line 131:** "Reading B is adopted. AC-N12 and AC-P10 are documented statistical limitations (blockers): ALL METHODS SIZE_INVALID or METHOD_INAPPLICABLE. No CI coverage is computed for AC-N12/AC-P10. AC-11 can complete with the blocker documented with evidence, not forced to PASS."
- **§4.2 Reading B (adopted), lines 137-140:** "AC-N12 / AC-P10 documented as genuine blockers with evidence (§5). No coverage computed. No claim of universal mathematical impossibility for any future method is made without a corresponding proof."
- **§5.1 Classification definitions (lines 147-152):** SIZE_INVALID → "NOT eligible for CI coverage; documented blocker"; METHOD_INAPPLICABLE → "NOT computed; documented in matrix".
- **§5.3 AC-N12 / AC-P10 limitations (Blocker 2, Decision D3), line 162:** "No CI method achieves valid coverage on AC-N12 at n=300. All methods classified SIZE_INVALID or METHOD_INAPPLICABLE on AC-N12 and AC-P10. No CI coverage computed for these DGPs. Documented blocker with evidence, not forced to PASS."

### 5.2 Primary artifacts contradict the literal text (VERIFIED)

Validation A/B JSON contain `ci_coverage` entries for `hac_fixed_lag` on AC-N12 and AC-P10 β₁=0.4:

| File | JSON path | Line | Method | 90% | 95% | 99% | MC CI bands | Result |
|------|-----------|------|--------|-----|-----|-----|-------------|--------|
| `C_statistical_evidence/validation_A/dgp_AC-N12.json` | `methods.hac_fixed_lag.ci_coverage` | 60410 | hac_fixed_lag | 0.8735 | 0.9297 | 0.9784 | [0.8941,0.9059]/[0.9457,0.9543]/[0.9880,0.9920] | ALL FAIL |
| `C_statistical_evidence/validation_B/dgp_AC-N12.json` | `methods.hac_fixed_lag.ci_coverage` | 60410 | hac_fixed_lag | 0.8691 | 0.9268 | 0.9799 | same | ALL FAIL |
| `C_statistical_evidence/validation_A/dgp_AC-P10_beta1_0.4.json` | `methods.hac_fixed_lag.ci_coverage` | 60501 | hac_fixed_lag | 0.8711 | 0.9272 | 0.9826 | same | ALL FAIL |
| `C_statistical_evidence/validation_B/dgp_AC-P10_beta1_0.4.json` | `methods.hac_fixed_lag.ci_coverage` | 60501 | hac_fixed_lag | 0.8713 | 0.9310 | 0.9817 | same | ALL FAIL |

Internal inconsistency (AC-N12, Validation A):
- `hac_prewhiten` (line 60402): `"applicable": true`, `"inapplicable": false`, `"size_valid": false` — **NO** `ci_coverage` entry.
- `hac_fixed_lag`: `"applicable": false`, `"inapplicable": true` (per Stage 10 §3.1) — **HAS** `ci_coverage` entry (line 60410).

The method marked inapplicable is the one with computed coverage; the method marked applicable-but-size-invalid has none. This is a VERIFIED internal inconsistency.

### 5.3 Answers to the Reading B questions

**Q1. What exactly is forbidden or excluded by Reading B: any `ci_coverage` computation, or only VALID/creditable CI coverage?**
- **Answer:** The literal text (§4 line 131, §5.3 line 162) says "No CI coverage is computed for AC-N12/AC-P10." The exclusion is absolute and covers **any** `ci_coverage` computation for these DGPs, not merely VALID or creditable coverage. Reading B does not contain a carve-out for "diagnostic," "historical," or "non-creditable" coverage. Source: prereg §4 line 131; §5.3 line 162.

**Q2. Can numeric `ci_coverage` in `hac_fixed_lag` be considered diagnostic artifacts if the method is marked `applicable=false` / `inapplicable=true` or the DGP `size_valid=false`?**
- **Answer:** They exist as historical Validation A/B artifacts, but they are **not creditable AC-11 coverage** under Reading B. They may be characterized as diagnostic/historical only if the owner explicitly classifies them as a documented protocol deviation (Option C) or clarifies via addendum (Option B). Their presence does not make them §16-eligible coverage. Source: prereg §5.1 SIZE_INVALID definition (line 149); §5.3 line 162; Validation A/B JSON (lines cited above).

**Q3. Does the presence of these numbers constitute a formal violation of Reading B?**
- **Answer:** Yes, on the literal text. The protocol says "No CI coverage is computed" and coverage IS computed in Validation A/B for `hac_fixed_lag` on AC-N12/AC-P10. This is a VERIFIED literal contradiction and a documented protocol deviation. All four entries FAIL the MC CI bands, so they are not passing coverage, but the literal prohibition on *computing* coverage is contradicted regardless of pass/fail. Source: prereg §4 line 131; §5.3 line 162; Validation A/B JSON lines 60410/60501.

**Q4. Can documenting the deviation by itself mean condition #9 is satisfied?**
- **Answer:** No. Condition #9 (§16 el.9, line 308) requires that "The Reading B selection for AC-N12/AC-P10 is recorded and honored." Recording a deviation documents that the literal text was not honored in practice; it does not by itself honor Reading B. Condition #9 remains PARTIALLY CONTRADICTED until the owner adjudicates (OD-1) and the deviation is formally classified or clarified. Declaring #9 SATISFIED solely because the violation is documented would be an error. Source: prereg §16 el.9 line 308; §4 Reading B lines 137-140.

**Q5. Can an owner addendum clarify the protocol without changing its normative meaning?**
- **Answer:** Potentially, as a separate interpretive document (Option B). The addendum does not edit the frozen preregistration text. Whether an addendum can normatively reconcile a literal text with contradictory artifacts is a **governance question the owner must decide**; it is not pre-decided by the agent and is not specified in frozen §16 or §20. Source: prereg §4 (Reading B adopted); §19 (prohibited actions — no changing acceptance criteria after seeing results).

**Q6. Under what conditions do Options A, B, C preserve the original AC-11 PASS possibility?**
- **Option A (literal):** Preserves the PASS route if the owner stands on the literal text and treats Val A/B `ci_coverage` as a documented, non-creditable deviation. Condition #9 is not fully honored until the deviation is documented. Original PASS route preserved. Source: Stage 10 §3.2; prereg §4/§5.3.
- **Option B (addendum):** Preserves the PASS route conditionally, if the addendum is accepted as the governing interpretation that reconciles the contradiction without amending the frozen text. Not automatically sufficient if governance requires literal artifact-text match. Source: Stage 10 §3.3; prereg §4.
- **Option C (formal deviation classification):** Preserves the PASS route if the deviation is documented as historical (pre-confirmatory), non-creditable, and explicitly confirms Reading B remains the governing selection. Most methodologically rigorous; does not change acceptance criteria, seeds, methods, or DGPs. Source: Stage 10 §3.4; prereg §5.3.
- **Common requirement:** All three require an owner decision (OD-1); none change the frozen preregistration text. Source: Stage 10 §3.5; prereg §19.

**Q7. When does the chosen interpretation become a post-facto change of acceptance criteria requiring a new preregistration version?**
- **Answer:** When the interpretation changes acceptance criteria, seeds, methods, DGPs, MC CI bands, thresholds, or the Reading B selection itself **after seeing results** — specifically if it redefines what counts as "honoring" Reading B so as to treat the existing Val A/B `ci_coverage` entries as creditable AC-11 coverage. Preregistration §19 (lines 345-358) prohibits: changing acceptance criteria/effect sizes/DGPs/seeds/thresholds after seeing confirmatory results; declaring CI coverage PASS without both Confirmatory A and B; post-hoc method selection; declaring a blocker resolved without evidence; switching Reading A↔B after seeing results. Any such move requires a new preregistration version (v1.4.1 or later) with new SHA-256 fixation. Source: prereg §19 lines 350, 351, 352, 358; §14 (SHA fixation); §17 changelog.

**Reading B overall classification:** VERIFIED literal contradiction; condition #9 = PARTIALLY CONTRADICTED / OWNER DECISION REQUIRED (OD-1). The original PASS possibility is preserved under Options A/B/C only if the frozen text is not amended and the Val A/B entries are treated as non-creditable historical deviations.

---

## 6. Gate / critic signoff assessment

### 6.1 Experiment Gate interface (source: `research_platform/experiment_engine/experiment_gate.py`)

`ExperimentGate.can_run_confirmatory(...)` returns `GateVerdict(ALLOW, ...)` only if ALL of:

| # | Check | Gate code location | Requirement |
|---|-------|-------------------|-------------|
| 1 | Hypothesis registered | lines 625-633 | `self.registry` configured; `registry.get_hypothesis(hypothesis_id)` succeeds |
| 2 | Status permits confirmatory | lines 636-645 | `hyp.status` in `{"REGISTERED", "VALIDATION_PENDING"}` |
| 3 | Independent critic signoff == APPROVED | lines 648-667 | `hyp.independent_reviews` contains a review with `verdict == "APPROVED"`; `critic_signoff == "APPROVED"`; `critic_id` non-empty; `critic_id` matches an APPROVED review's `critic_id` |
| 4 | Data version fixed and matches registered | lines 669-679 | `data_version == hyp.data_version` |
| 5 | Params fixed and match pre-registered | lines 681-691 | `params == hyp.pre_registered_params` |
| 6 | Metrics defined | lines 693-698 | `metrics.primary_metric` present |
| 7 | Approved protocol | lines 700-705 | `protocol` non-empty |
| 8 | Data source permitted, not holdout | lines 707-714 | `data_source in permitted_data_sources` and not `holdout_guard.is_holdout(data_source)` |
| 9-14 | Phase A statistical feasibility | lines 723-803 | Advisory unless `research_stage == "quantitative_primary"`; then mandatory (n_eff, mde, expected_power, hypothesis_family_id, multiplicity_method, family_size_m) |

### 6.2 How the gate verifies signoff authenticity and protocol binding

- **Critic signoff is NOT a free string.** The gate requires an `independent_reviews` list on the hypothesis record containing at least one review with `verdict == "APPROVED"` and a `critic_id`, AND the call must pass `critic_signoff == "APPROVED"` with a matching `critic_id` (lines 648-667). Simply passing `critic_signoff="APPROVED"` as a hardcoded literal in the runner **would not pass** the gate unless the hypothesis record independently contains a matching APPROVED review.
- **Protocol binding:** `data_version` must equal the registered `data_version`; `params` must equal `pre_registered_params`; `protocol` must be non-empty and registered. The gate does not itself hash the preregistration, but the runner passes `protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md"` (line 1154, WRONG — should be v1.4.0-AC11) and `data_version="v1.3.0-AC11"` (line 1148, WRONG).
- **Fail-closed:** any failed check returns `GateVerdict(BLOCK, ...)`; the runner raises `SystemExit` before any computation (lines 1140-1172). `ExperimentGate()` with no registry → `hypothesis_registered` fails → BLOCK (line 633).

### 6.3 Is there a signed or otherwise verifiable record of independent approval?

- **No.** Current state: `critic_signoff=None` (RC2 runner line 1156). Independent critic Stage 1 review = NOT APPROVED (`AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_INDEPENDENT_CRITIC_REVIEW_STAGE1.md`). Owner Decision D9: "`INDEPENDENT CRITIC: PENDING` until real external APPROVED signoff." No signed or HMAC-verified critic approval record exists in the audited artifacts.

### 6.4 Is it permissible to pass `APPROVED` as a hardcoded string literal?

- **No.** Passing `critic_signoff="APPROVED"` as a hardcoded string in `run_ac11_confirmatory.py` line 1156 would not satisfy the gate unless the hypothesis registry independently contains an APPROVED review with a matching `critic_id` (lines 648-667). The task explicitly prohibits creating approval by simple replacement of `None` with a string literal. The gate is designed to prevent exactly this (self-approval / fictitious authorization).

### 6.5 How to exclude self-approval or fictitious authorization

- The critic must be **external** (different model provider than the code author; prereg §15 line 280; Stage 10 §6.5).
- The critic must not be the author of RC2 code or Stage 8/9 reports (Stage 10 §6.5).
- The critic must not have a stake in the AC-11 PASS outcome (Stage 10 §6.5).
- The critic must not generate or consume confirmatory seeds (Stage 10 §6.5).
- Signoff must be recorded as an `independent_reviews` entry with `verdict == "APPROVED"` and a `critic_id`, bound to the reviewed artifact (hypothesis ID `AC-11-CI-COVERAGE`, data version `v1.4.0-AC11`, protocol `AC11_PREREGISTRATION_V1_4_0_AC11.md`).
- Owner Decision D9 (Owner Decisions Log lines 168-183) explicitly prohibits self-assigning `critic_signoff=APPROVED`.

**Gate/critic signoff classification:** NOT SATISFIED / BLOCKED. `critic_signoff=None`; no APPROVED review record; no external critic appointed. Hardcoding `"APPROVED"` in the runner is impermissible and would not pass the gate without an independent review record.

---

## 7. Condition #7 — independence of Series A/B

### 7.1 Protocol text

- **Prereg §16 el.7 (line 306):** "HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP combination."
- **Prereg §16 COMPLETED el.3 (line 302):** "Both Confirmatory A (seed 555774268) and Confirmatory B (seed 2026112704) computed — two independent series."
- **Prereg §2 element 19 (line 73):** "Two validation series — Confirmatory A AND Confirmatory B both compute CI coverage — neither substitutes for the other."
- **Prereg §7 (lines 181-186):** Confirmatory A and Confirmatory B are both "Yes — basis for AC-11 COMPLETED"; development/calibration are "No."

### 7.2 Stage 10 §7.4 claim

Stage 10 §7.4 states: "§16 el.7 requires each family to have ≥1 passing method×DGP combination. It does NOT state each series must independently have a passing candidate. Since both series use the same methods and parameters (frozen), a passing combination in either series satisfies the family requirement."

### 7.3 Assessment — ambiguity, not resolved by the frozen text

The frozen protocol admits **two defensible readings**, and the task requires not selecting a convenient interpretation:

| Reading | Requirement for condition #7 | Basis |
|---------|------------------------------|-------|
| (a) Lenient — "either series" | Each family needs ≥1 passing method×DGP across the combined confirmatory evidence; a pass in A OR B suffices. | §16 el.7 does not mention "each series." |
| (b) Strict — "each series" | Each family needs ≥1 passing method×DGP in **each** of Series A and Series B separately, because §2 el.19 says neither series substitutes for the other and §16 el.3 requires both computed. | §2 el.19; §16 el.3. |

**Resolution:** The preregistration text does not explicitly disambiguate. Stage 10 §7.4 adopts reading (a) but acknowledges the issue. Because condition #7 is a hard acceptance criterion (failure → original PASS unachievable without protocol change, prereg §19), this ambiguity must be resolved by **independent adjudication before confirmatory launch**, not by the executing agent. The critic or owner must confirm which reading governs.

**Current status:** SCIENTIFICALLY UNCERTAIN (no confirmatory results exist in either series). Even under the lenient reading (a), #7 cannot be evaluated until confirmatory execution. Under the strict reading (b), the bar is higher and still unevaluable.

---

## 8. Corrected release/governance classification

### 8.1 Category A — Direct requirements of preregistration §20 (7 rows)

| # | Requirement | Source | Status |
|---|-------------|--------|--------|
| A1 | Research Status lifted from PAUSED | §20 row 1 | NOT DONE |
| A2 | `autonomous_stop.txt` addressed per governance | §20 row 2 | NOT DONE |
| A3 | `can_run_confirmatory = ALLOW` | §20 row 3 | NOT DONE |
| A4 | Independent critic signoff = APPROVED | §20 row 4 | PENDING |
| A5 | Preregistration v1.4.0-AC11 SHA-256 recorded | §20 row 5 | DONE |
| A6 | Canonical code RC2 designated | §20 row 6 | DONE |
| A7 | Seed allocation resolved | §20 row 7 | DONE |

### 8.2 Category B — Requirements of other explicitly binding governance documents

| # | Requirement | Source | Status | Binding for §20? |
|---|-------------|--------|--------|------------------|
| B1 | Experiment Gate `can_run_confirmatory` evaluation (registry, critic APPROVED with matching critic_id, data_version/params/protocol match, source not holdout) | `experiment_gate.py` lines 571-813 | BLOCK (not ALLOW) | Yes — operationalized via §20 row 3 |
| B2 | STOP file enforced; `enforce_stop` raises `StopEnforced` | `ac11_runner_common.py` line 560; `user_data/autonomous_stop.txt` | STOP active | Yes — §20 row 2 |
| B3 | Deferral status: AC-11 DEFERRED, RESUMABLE, does NOT authorize resume | `AC11_DEFERRAL_RECORD_20261127.md` lines 5, 38, 204 | DEFERRED | Yes — resumption requires owner authorization + gate |
| B4 | Multiple-testing open items (S-01 mode, δ, family F) NOT auto-selected; changes acceptance criterion → new prereg version | `AC11_MULTIPLE_TESTING_OPEN_DECISION.md` §5-6; prereg §210 (§10 summary) | OPEN | Yes if claim-bearing (new prereg required); not needed if descriptive-only |
| B5 | Critic independence (external provider, no stake, no self-approval) | prereg §15 line 280; §19; Owner Decision D9 | PENDING | Yes — §20 row 4 |

### 8.3 Category C — Recommendations / trust-architecture measures NOT mandatory by literal frozen §20

| # | Measure | Source | Status | Note |
|---|---------|--------|--------|------|
| C1 | Release Lock aligned to frozen prereg SHA `F79AFAF6…` + RC2 manifest `28913cf6…` + task_count 278 | `AC11_RELEASE_LOCK.json` / RC3 / RC4 (none aligned) | NOT DONE / BLOCKED | Not in §20 literal; required for release path (Trust Root U6 per Stage 10 §4) |
| C2 | External trusted timestamp (RFC3161 TSA / OpenTimestamps) on preregistration SHA-256 | `AC11_TIMESTAMP_PROOF.md`; Stage 10 OD-10 | NOT DONE | Trust architecture, not §20 literal |
| C3 | Trust Root architecture (key, anchor, broker, execution authorization, consumed-ID ledger, runtime time, revocation) | Trust Root briefing; Stage 10 OD-11 | NOT DONE | Trust architecture, not §20 literal |
| C4 | S-01 mode / equivalence margin δ / claim-bearing family F selection | `AC11_MULTIPLE_TESTING_OPEN_DECISION.md` §6; prereg §210 | OPEN | Changes acceptance criterion → new prereg version if claim-bearing; descriptive-only needs none |

**Classification rule applied:** Release Lock, Trust Root, RFC3161 timestamp, S-01, δ, and family F are **not** converted into mandatory §20 conditions because the frozen §20 table (7 rows) does not contain them. Simultaneously, Category B items (Gate, STOP, Deferral, Multiple-Testing openness, critic independence) are retained as binding because they are grounded in explicit governance documents.

**Release Lock check:** none of the 3 locks (`AC11_RELEASE_LOCK.json`, `_RC3.json`, `_RC4.json`) reference frozen prereg SHA `F79AFAF6…` or RC2 manifest `28913cf6…`. RC4 has `confirmatory_use_prohibited=true` and `task_count=275`. RC3 main and RC3 variant carry internally inconsistent prereg SHAs (`92ce9ada…` vs `01b9982a…`) and source manifest SHAs (`e86c052e…` vs `b7cb6203…`). Release authority is BLOCKED (owner decision OD-2).

---

## 9. Dependency-ordered recovery path

### 9.1 Path (ordered; each step blocks the next)

| Step | Prerequisite | Task | Responsible | Expected artifact | Completion criterion | Blocks next? |
|------|-------------|------|-------------|-------------------|---------------------|--------------|
| 1 | None | Owner adjudicates Reading B / §5.3 contradiction (Option A, B, or C — OD-1) | Owner | Owner decision record; deviation documentation or addendum | Condition #9 status resolved (SATISFIED or documented partial) | Yes |
| 2 | Step 1 | Owner establishes release authority for v1.4.0-AC11/RC2; aligns Release Lock to frozen SHA `F79AFAF6…`, RC2 manifest `28913cf6…`, task_count 278 (OD-2) | Owner | Release Lock draft (NOT activated) | Release authority established; lock aligned | Yes |
| 3 | Steps 1-2 | RC2 technical remediation (protocol-preserving): re-pin `confirm_A=555774268`, `code_version`/`schema_version`/`phase` → v1.4.0-AC11, update Gate `data_version`/`protocol` to v1.4.0-AC11 | OpenCode (technical, no protocol change) | Remediated runner source | Seed pins correct; versions correct; gate protocol correct | Yes |
| 4 | Step 3 | Verify task manifest (278/series), checkpoint/resume fail-closed, serial/parallel equivalence | OpenCode | Verification report | All checks pass | Yes |
| 5 | Steps 1-4 | Independent code/protocol review by external critic; critic signoff = APPROVED (OD-3) | Independent critic | Critic review report | Signoff = APPROVED (not self-issued; bound to reviewed artifact) | Yes |
| 6 | Steps 1-5 | Release bundle verification: manifest hash, task count, seed allocation, no statistical changes | OpenCode + owner | Release bundle verification report | Bundle matches frozen prereg + RC2 manifest | Yes |
| 7 | Steps 1-6 | Owner verifies all §20 preconditions: Research Status lifted, STOP addressed, `can_run_confirmatory=ALLOW`, critic APPROVED, SHA recorded, RC2 designated, seeds resolved (OD-4, OD-5, OD-6) | Owner | Governance confirmation | All 7 §20 preconditions met | Yes |
| 8 | Step 7 | Real Gate evaluation (`ExperimentGate.can_run_confirmatory`) | Gate (system) | Gate verdict | `can_run_confirmatory = ALLOW` | Yes |
| 9 | Step 8 | Separate owner authorization for Confirmatory A (seed 555774268) | Owner | Authorization record | Owner explicitly authorizes Series A | Yes |
| 10 | Step 9 | Confirmatory A execution (278 tasks, seed 555774268) | System (after gate ALLOW) | Checkpoint files, per-DGP results | 278 tasks computed; seed consumed | Yes |
| 11 | Step 10 | Separate owner authorization for Confirmatory B (seed 2026112704) | Owner | Authorization record | Owner explicitly authorizes Series B | Yes |
| 12 | Step 11 | Confirmatory B execution (278 tasks, seed 2026112704) | System (after gate ALLOW) | Checkpoint files, per-DGP results | 278 tasks computed; seed consumed | Yes |
| 13 | Steps 10-12 | Independent self-audit confirms implementation correctness (condition #6) | Independent auditor | Self-audit report | Implementation verified | Yes |
| 14 | Steps 10-13 | Verify §16 conditions #1, #2, #7 against confirmatory results (condition #7 reading per independent adjudication) | OpenCode + critic | Condition verification report | All conditions assessed | Yes |
| 15 | Step 14 | Final independent audit (external reviewer); AC-11 COMPLETED only if all 9 §16 conditions satisfied | External auditor | Final audit report | AC-11 COMPLETED or FAIL | Yes |

### 9.2 Separate views

**What blocks the very launch:**
- `user_data/autonomous_stop.txt` = `STOP` (§20 row 2)
- Research Status = PAUSED (§20 row 1)
- `can_run_confirmatory` not ALLOW; no critic APPROVED; no registry/APPROVED review (§20 rows 3-4)
- RC2 runner non-conformant (wrong `confirm_A` seed, wrong versions, wrong gate protocol/data_version)
- No release lock aligned to v1.4.0-AC11/RC2
- Reading B unresolved (condition #9 partially contradicted)

**What blocks the possibility of a subsequent PASS (even if launch were somehow allowed):**
- Condition #7 scientifically uncertain (requires confirmatory bootstrap/wild-bootstrap results)
- Condition #9 unresolved (Reading B contradiction)
- Conditions #1, #2, #3, #6 unsatisfied (require confirmatory execution + self-audit)

**What can be fixed technically without changing the frozen protocol (Category A):**
- Re-pin `confirm_A=555774268`, `code_version`, `schema_version`, `phase`, Gate `data_version`/`protocol`
- Verify task manifest (278/series), checkpoint/resume fail-closed, serial/parallel equivalence
- Prepare draft Release Lock (for owner review only; not created/activated)

**What requires an owner decision (OD-1 … OD-6; OD-7/8/9 if claim-bearing; OD-10/11 optional):**
- Reading B adjudication; release authority; critic appointment; Research Status; STOP file; gate ALLOW; S-01/δ/F if claim-bearing

**What may require a new preregistration version:**
- Any change to Reading B selection to treat Val A/B `ci_coverage` as creditable (post-facto acceptance-criteria change, prereg §19)
- Claim-bearing S-01 mode / δ / family F (changes acceptance criterion meaning, prereg §210 / Multiple Testing Open Decision)

**Rule:** "Documented partial" is NOT sufficient for the original AC-11 PASS if the corresponding §16 condition remains unfulfilled (e.g., condition #9 partially contradicted; condition #7 uncertain).

---

## 10. Corrected list of owner decisions

| ID | Source requirement | Exact question to owner | Permissible options | Consequences | Blocks next stage? | OpenCode can execute without decision? |
|----|-------------------|------------------------|---------------------|--------------|-------------------|--------------------------------------|
| OD-1 | §16 el.9; §4; §5.3 | Adjudicate Reading B literal contradiction: stand on "No CI coverage computed" (document Val A/B ci_coverage as deviation) OR clarify via addendum ("No VALID/passing CI coverage computed") OR formal deviation classification? | (a) Literal; (b) Addendum; (c) Deviation classification | (a) #9 not fully honored until deviation documented; (b) reconciles via separate document if accepted; (c) names deviation precisely | Yes — #9 resolution unblocks path | NO — owner only |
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

**Decisions already made (not OpenCode's role):** D1 (RC2 canonical) DONE; D2 (v1.4.0-AC11 preregistration) DONE; D3 (Reading B adopted) DONE — but §5.3 literal text needs OD-1 clarification; D4 (12-method set) DONE; D5 (documented blockers) DONE; D6 (seed allocation 555774268 / 2026112704) DONE.

---

## 11. Exact source paths, SHA-256, sections/lines/JSON keys

| # | Evidence | Path | Hash / Key | What it confirms |
|---|----------|------|------------|------------------|
| E1 | Frozen preregistration v1.4.0-AC11 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_PREREGISTRATION_V1_4_0_AC11.md` | SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | §4 Reading B (line 131); §5.1 classifications (lines 147-152); §5.3 (line 162); §6 matrix (line 175); §7 phases (lines 181-186); §10 multiple testing (lines 211-215); §11 seeds (lines 221-246); §13 checkpoint (lines 255-263); §14 SHA fixation (lines 266-272); §16 conditions (lines 285-309); §19 prohibited (lines 345-358); §20 preconditions (lines 362-372) |
| E2 | Preregistration SHA record | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_PREREGISTRATION_SHA256.txt` | SHA-256 `F79AFAF6…` on line 10; file SHA-256 `34EB3E4C6C43EF0BED1053875AF7BE9EE5DAD0C53A5F6E7E183E22E195F7F419` | SHA recorded before confirmatory; bound to RC2 manifest `28913cf6…` |
| E3 | RC2 serial runner | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\run_ac11_confirmatory.py` | Lines 2-9 (docstring v1.1.1-AC11, seed 2026112703); 116 (phase v1.1.1-AC11); 125-126 (confirm_A=2026112703 WRONG, confirm_B=2026112704 ✓); 145-146 (code_version/schema_version v1.3.0-AC11 WRONG); 1148 (data_version v1.3.0-AC11 WRONG); 1154 (protocol v1.3.0 WRONG); 1156 (critic_signoff=None WRONG); 237-550 (DGP_SIZE_VALID_CI, 278/series) | RC2 non-conformance to frozen v1.4.0-AC11 |
| E4 | RC2 source manifest | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\SHA256_MANIFEST.json` | Line 2: `_manifest_hash = 28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` | RC2 code manifest hash; referenced by NO release lock |
| E5 | RC2 shared orchestration | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\ac11_runner_common.py` | Lines 180-261 (fail-closed resume); line 560 (enforce_stop); lines 230-231 (comp_seed formula) | Fail-closed checkpoint; STOP enforcement |
| E6 | Experiment Gate | `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` | Lines 571-813 (`can_run_confirmatory`); lines 648-667 (critic_signoff requires APPROVED + critic_id match); lines 1140-1172 (runner gate call → SystemExit on BLOCK) | Gate would BLOCK under current state; no hardcoded-`APPROVED` bypass |
| E7 | Validation A AC-N12 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\C_statistical_evidence\validation_A\dgp_AC-N12.json` | Line 60410: `ci_coverage` {90%: 0.8735, 95%: 0.9297, 99%: 0.9784} for hac_fixed_lag; line 60402 `"applicable": true`, line 60404 `"size_valid": false` for hac_prewhiten (NO ci_coverage) | ci_coverage EXISTS on AC-N12 (contradicts §5.3 literal); all FAIL bands; internal inconsistency |
| E8 | Validation A AC-P10 β₁=0.4 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\C_statistical_evidence\validation_A\dgp_AC-P10_beta1_0.4.json` | Line 60501: `ci_coverage` {90%: 0.8711, 95%: 0.9272, 99%: 0.9826} for hac_fixed_lag; line 60494 `"size_valid": false` | ci_coverage EXISTS on AC-P10 (contradicts §5.3 literal); all FAIL bands |
| E9 | Validation B AC-N12 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\C_statistical_evidence\validation_B\dgp_AC-N12.json` | Line 60410: `ci_coverage` {90%: 0.8691, 95%: 0.9268, 99%: 0.9799} for hac_fixed_lag | ci_coverage EXISTS on AC-N12 in Val B; all FAIL bands |
| E10 | Validation B AC-P10 β₁=0.4 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\C_statistical_evidence\validation_B\dgp_AC-P10_beta1_0.4.json` | Line 60501: `ci_coverage` {90%: 0.8713, 95%: 0.9310, 99%: 0.9817} for hac_fixed_lag | ci_coverage EXISTS on AC-P10 in Val B; all FAIL bands |
| E11 | Release lock main | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\release_lock_seed_provenance\AC11_RELEASE_LOCK.json` | `lock_version` v1.4.1-rc3; `protocol_version` v1.4.1-RC3-DRAFT; prereg SHA `92ce9ada…`; source manifest `e86c052e…`; task_count 278 | No lock aligns with v1.4.0-AC11/RC2 |
| E12 | Release lock RC3 variant | `...release_lock_seed_provenance\AC11_RELEASE_LOCK_RC3.json` | prereg SHA `01b9982a…` (DIFFERENT from E11); source manifest `b7cb6203…`; task_count 278 | Two RC3 locks internally inconsistent |
| E13 | Release lock RC4 | `...release_lock_seed_provenance\AC11_RELEASE_LOCK_RC4.json` | `lock_version` v1.4.1-rc4; prereg SHA `663be968…`; source manifest `0ab566bf…`; task_count 275; `confirmatory_use_prohibited`: true | Diagnostic variant; non-confirmatory |
| E14 | STOP file | `D:\ft_userdata\user_data\autonomous_stop.txt` | Content `STOP`, 6 bytes; SHA-256 `61178BCE3FE449D77FB07ECAC554330754DD70765362506D08579DF57128D796` | STOP enforced; `enforce_stop` raises `StopEnforced` |
| E15 | Independent critic Stage 1 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_INDEPENDENT_CRITIC_REVIEW_STAGE1.md` | Status: NOT APPROVED | Critic signoff pending |
| E16 | Owner decisions log | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_OWNER_DECISIONS_LOG.md` | Entries D1-D9; governance preconditions summary lines 188-201 | Owner decisions recorded; critic PENDING; Research Status PAUSED; can_run_confirmatory NOT ALLOW |
| E17 | Deferral record | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_DEFERRAL_RECORD_20261127.md` | Lines 5, 38, 204 | AC-11 DEFERRED, RESUMABLE, does NOT authorize resume; Series A halted 26/304 under consumed seed 2026112703; Series B NOT STARTED |
| E18 | Multiple testing open decision | `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_MULTIPLE_TESTING_OPEN_DECISION.md` | §5 options (TOST δ / Holm-Bonferroni / descriptive-only); §6 open items | S-01/δ/F not selected; changes acceptance criterion → new prereg if claim-bearing |
| E19 | Stage 10 (audited) | `D:\ft_userdata\AC11_STAGE10_OWNER_DECISION_DOSSIER_AND_RECOVERY_PLAN.md` | SHA-256 `BF6745E8B40D57ADBE60CE8A9601A2DA465DB62CD92A065626664ADF2F9BB62E` | §6.3 counts (errata E-01, E-02); §7.4 condition #7 interpretation (ambiguous); §11 GO/NO-GO matrix |
| E20 | GITHUB repo HEAD | `D:\ft_userdata\GITHUB` | Commit `1b9f244`; branch `main`; remote `https://github.com/Mark1l888/GITHUB.git` | Stage 10 published; target Stage 11 path absent |

---

## 12. List of all detected Stage 10 errors and their impact

### ERRATUM E-01 — §16 status count is arithmetically impossible (Stage 10 §6.3)

**Error:** Stage 10 §6.3 asserts "§16: 4 satisfied, 5 not satisfied, #7 uncertain" — 4 + 5 + 1 = 10 conditions, but §16 contains exactly 9. It also contradicts Stage 10's own §11 matrix.  
**Corrected:** 3 SATISFIED (#4, #5, #8), 4 NOT SATISFIED (#1, #2, #3, #6), 1 SCIENTIFICALLY UNCERTAIN (#7), 1 PARTIALLY CONTRADICTED (#9).  
**Impact:** Overstates satisfied conditions by one; obscures that #9 is a distinct category (owner decision, not plain "not satisfied"). Does not change the NO-GO verdict.  
**Does not edit Stage 10.**

### ERRATUM E-02 — §20 status count is incorrect (Stage 10 §6.3)

**Error:** Stage 10 §6.3 asserts "§20: 2 done, 5 not done." Primary §20 table (7 rows) shows 3 DONE (#5 SHA, #6 RC2, #7 seeds), 3 NOT DONE (#1 Research Status, #2 STOP, #3 gate ALLOW), 1 PENDING (#4 critic).  
**Corrected:** 3 DONE, 3 NOT DONE, 1 PENDING.  
**Impact:** Undercounts completed preconditions; the gap to GO is 4 unmet preconditions (3 NOT DONE + 1 PENDING), not 5.  
**Does not edit Stage 10.**

### ERRATUM E-03 — Condition #7 interpretation is not settled by the frozen text (Stage 10 §7.4)

**Error:** Stage 10 §7.4 asserts "a passing combination in either series satisfies the family requirement" as if settled. The preregistration does not explicitly say "each series" or "either series" for §16 el.7. Two readings are defensible (Section 7.3).  
**Impact:** If the strict reading (each series) governs, the bar for condition #7 is higher than Stage 10 assumes. Requires independent adjudication before launch; misreading could produce a false PASS.  
**Does not edit Stage 10.**

### ERRATUM E-04 — Condition #9 categorization inconsistency (Stage 10 §6.3 vs §11)

**Error:** Stage 10 §6.3 folds #9 into "5 not satisfied," while §11 matrix lists #9 separately as PARTIALLY CONTRADICTED.  
**Corrected:** #9 is its own category (PARTIALLY CONTRADICTED / OWNER DECISION REQUIRED), not a plain NOT SATISFIED.  
**Impact:** Conceals that #9 requires an owner decision (OD-1), not merely technical remediation.  
**Does not edit Stage 10.**

### ERRATUM E-05 — Option C overclaims condition #9 satisfaction (Stage 10 §3.4 / §3.5 table)

**Error:** Stage 10 §3.5 table claims Option C makes "Condition #9 fully satisfied: Yes (via deviation documentation)." Documenting a deviation does not by itself honor Reading B (§16 el.9 requires the selection to be "recorded and honored").  
**Corrected:** Option C preserves the PASS route conditionally; #9 remains OWNER DECISION REQUIRED until the owner adjudicates and the deviation is formally classified.  
**Impact:** Could lead to prematurely declaring #9 satisfied.  
**Does not edit Stage 10.**

### ERRATUM E-06 — Reading B Options A/B/C all require owner decision; Stage 10 implies agent could implement

**Error:** Stage 10 §3.2-§3.4 "Required owner approvals" rows and §3.5 "Agent can implement: No (owner only)" are consistent, but the presentation may imply the agent can prepare implementation.  
**Corrected:** Only the owner can adjudicate Reading B (OD-1). OpenCode may prepare documentation only after the owner decides.  
**Impact:** Clarifies decision ownership; no protocol impact.  
**Does not edit Stage 10.**

### Residual uncertainties (not errors, flagged for owner)

- Condition #7 reading (either series vs each series) — independent adjudication required (Section 7).
- Whether an owner addendum (Option B) normatively reconciles the Reading B contradiction — governance question for the owner.
- Whether claim-bearing S-01/δ/F (OD-7/8/9) is needed — if yes, new preregistration version required (prereg §19/§210).

---

## 13. Read-only compliance confirmation

Confirmed: No Confirmatory A/B executed; seeds `555774268` and `2026112704` NOT consumed; no replacement seeds generated; Protected Holdout not opened; `autonomous_stop.txt` NOT modified (content `STOP`, 6 bytes); Research Status NOT changed; `can_run_confirmatory` NOT changed; Experiment Gate / HoldoutGuard NOT changed; frozen preregistration v1.4.0-AC11 NOT modified (SHA-256 `F79AFAF6…` confirmed); no Release Lock created or altered; original historical evidence NOT modified; no GitHub push by this audit; no PASS claimed based on documentation, staging, or Validation A/B. All investigation was read-only against primary source code, primary artifacts, governance records, and package evidence.

---

## 14. End of Stage 11 audit

Stage 11 is a separate audit/errata document. Stage 10 remains unedited. No technical remediation of RC2, no Confirmatory A/B execution, and no publication beyond this report are authorized by this document.
