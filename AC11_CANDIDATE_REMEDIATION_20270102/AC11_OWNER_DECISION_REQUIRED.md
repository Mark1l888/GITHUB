# HYBRID AC-11 — Owner Decisions Required (AC11_OWNER_DECISION_REQUIRED.md)

**Program:** AC-11 Comprehensive Remediation and Reconciliation
**Date:** 2027-01-02
**Repository:** https://github.com/Mark1l888/GITHUB (commit `20fa8437`, branch `ac11-post-f01-aud08-rc2-rc3-targeted-audit-20270102`)

These decisions MUST NOT be invented by OpenCode. For each: the exact question, the relevant source evidence, competing interpretations, consequences of each option, the recommended option with technical reasoning, and the exact owner action required.

---

## Governance reminder (unchanged by this program)

STOP = ACTIVE; Research Status = PAUSED; can_run_confirmatory = NOT ALLOW;
owner approval = false; D9 formal owner-log status = PENDING; VALID_LOCK = NOT
PROVISIONED; F-M02 V4 separate owner acceptance = PENDING.

This program performs technical remediation only. It does not alter any
governance flag and does not authorize confirmatory execution.

---

## Decision 1 — AUD-11: exact RC2/RC3 canonical target (authority ambiguous)

**Question:** Which source tree is the authorized canonical target for possible
adoption of the F-01 fix / AUD-08–AUD-10 remediation: RC2, RC3, a separately
designated reconciled tree, or deferral pending clearer D1 evidence?

**Relevant source evidence:**
- Preregistration §20 row 6 (cited by `AC11_60MIN_CANDIDATES\agentE\launch_preflight.md` line 22): "Canonical code RC2 designated ... code manifest hash `28913cf6...`" — D1 owner decision designated the RC2 `code/` directory.
- Owner Log D1 line 27 (referenced in AC11_D10_* documents): names an identity inside the D1-designated RC2 folder.
- `AC11_OWNER_DECISION_MEMO.md` (D1'–D9'): Decision D1' designates `AC11_AUTONOMOUS_RELEASE_v1.4.1-rc1\code\` (RC1) as canonical for the next independent review; "RC2 is frozen as a historical artifact ... NOT used as a source of executable code."
- `AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md`: "RC3 is the canonical code base for this DRAFT" with `_manifest_hash = e86c052e…` (9 modules) — but this is a DRAFT, not a final decision.
- Source identity matrix: RC2 `stats_ac.py` == root `02_SOURCE_CODE/stats_ac.py` (blob cdcf5795, both defective), but `stats_ac_ci.py` differs (RC2 C2840C37 vs root 973A4650), runners and `ac11_runner_common.py` differ, `experiment_gate.py` exists only in root tree.

**Competing interpretations:**
1. D1 (original) is still in force → RC2 is the canonical target (scope = RC2 `code/` directory, 8 modules, manifest 28913cf6).
2. D1' supersedes D1 → RC1 (v1.4.1-rc1) is canonical; RC2 frozen.
3. RC3 draft → RC3 canonical (but RC3 is a DRAFT; not a final owner decision).
4. No single tree is clearly authorized → defer integration; continue in a non-canonical candidate branch.

**Consequences:**
- Selecting RC2 integrates into a tree whose `stats_ac.py` still carries the unremediated AUD-08 t-stat masks (AUD-08 fix required post-selection).
- Selecting RC3/root adopts a `stats_ac_ci.py` variant (973A4650) that is neither the RC2 baseline nor the F-01 candidate; AUD-10 fix already applied in candidate.
- Deferring keeps canonical trees unmodified (safest under ambiguity).

**Recommended option:** Defer canonical integration until the owner confirms the scope of D1 (folder vs. specific file identities) and whether D1' supersedes D1. Continue independent remediation in the explicitly non-canonical candidate branch `AC11_CANDIDATE_REMEDIATION_20270102/` (this program), labeled accurately as non-canonical.

**Exact owner action required:** Confirm (a) whether D1's RC2 designation remains in force or is superseded by D1'/RC3, and (b) the exact scope (folder, manifest, specific file identities). Until then, do not modify `02_SOURCE_CODE/` or the RC2 canonical tree.

**Blocks confirmatory authorization?** Yes — integration into canonical tree is deferred pending this decision.

---

## Decision 2 — F-03: multiplicity procedure and family size

**Question:** What multiplicity/inferential procedure is frozen by the preregistration, and what is the family size (is family_size=633 supported by approved authority)?

**Relevant source evidence:** `CONFIG.multiplicity_method = "none"` in both runners; preregistration `AC11_PREREGISTRATION_V1_4_0_AC11.md`; `AC11_MULTIPLE_TESTING_POLICY.md`; `AC11_MULTIPLE_TESTING_OPEN_DECISION.md`. No Holm/BH correction applied in code; family size not hard-coded to an approved value.

**Competing interpretations:** (a) "none" reflects a frozen decision not to adjust; (b) multiplicity is an open decision awaiting owner designation.

**Consequences:** Using an unadjusted family with an unapproved family size invalidates family-wise error control; applying an unapproved correction changes the inferential definition.

**Recommended option:** Record multiplicity_method="none" as the current (unadjusted) state; do not introduce Holm/BH or any family size without an explicit owner decision. Add deterministic tests once authority is established.

**Exact owner action required:** Confirm the multiplicity procedure and family size (or explicitly confirm "none" with no family-size adjustment).

**Blocks confirmatory authorization?** Yes.

---

## Decision 3 — F-04: global power and delta policy

**Question:** Is expected_power=0.80 a design target only, or is it (mis)presented as validated/achieved power? What does delta represent, and is global power family-wise or per-test?

**Relevant source evidence:** CONFIG and prior audit findings: expected_power=0.80 not equivalent to validated achieved power; no power calculation executed by the current system; reports must distinguish design assumptions from measured results.

**Consequences:** Presenting an unvalidated target as a validated result misrepresents the research.

**Recommended option:** Document expected_power as a design target only; prevent software from presenting it as a validated result; add deterministic unit tests for formula/metadata semantics only (no Monte Carlo/power simulation).

**Exact owner action required:** Confirm global power/delta policy and that expected_power is treated as target, not observed result.

**Blocks confirmatory authorization?** Yes (if power claims are part of confirmatory criteria).

---

## Decision 4 — F-02: invalid-fraction threshold

**Question:** Is an invalid-CI fraction threshold (stop_invalid_fraction_max) specified by the frozen preregistration or an owner decision? If not, the software must not invent one.

**Relevant source evidence:** `quality_validate_results(all_results, ..., stop_invalid_fraction_max=None)` — parameter accepted but never referenced in the body (dead parameter). No threshold computed or applied. Preregistration's >50% NaN stop condition is distinct from an invalid-CI fraction threshold.

**Consequences:** Inventing a threshold creates unapproved research policy; omitting one means invalid fractions are tracked (in _coverage_from_ci) but not acted upon.

**Recommended option:** Leave `stop_invalid_fraction_max` unused (fail-safe: no invented threshold); record the missing decision as owner-required.

**Exact owner action required:** Specify or explicitly waive an invalid-fraction threshold and its denominator definition.

**Blocks confirmatory authorization?** Yes (quality-gating threshold is part of confirmatory criteria).

---

## Decision 5 — Whether AUD-08 remediation is a mandatory precondition

**Question:** Must the AUD-08 non-finite-SE fix be resolved before any future confirmatory authorization?

**Relevant source evidence:** Targeted audit Part D: AUD-08 is latent/input-contingent; "Whether it must be resolved before any future confirmatory authorization is an owner decision."

**Recommended option:** Record AUD-08 remediation as a prerequisite candidate (already fixed in the non-canonical candidate tree); owner decides whether mandatory.

**Exact owner action required:** Decide whether AUD-08 remediation is mandatory pre-confirmatory.

**Blocks confirmatory authorization?** Conditional on owner decision.

---

## Decision 6 — D9 formal owner-log acceptance

**Question:** Accept the D9 formal owner-log (currently PENDING) and reconcile D1–D9 with D1'–D9' and the conflicting Addendum REV2.

**Relevant source evidence:** `AC11_OWNER_DECISIONS_LOG.md` (D1–D9, D9 = PENDING); `AC11_OWNER_DECISION_MEMO.md` (D1'–D9'); Addendum REV2 vs owner log conflicts; F-M02 V4 separate owner acceptance = PENDING.

**Rule:** Do not convert proposal into approval; preserve both records; identify conflicts; propose minimum owner addendum; do not sign on owner's behalf.

**Exact owner action required:** Reconcile the decision history, resolve the REV2/log conflict, and set D9 formal status.

**Blocks confirmatory authorization?** Yes (D9 is a confirmatory prerequisite).

---

## Decision 7 — F-M02 V4 separate owner acceptance

**Question:** Accept F-M02 V4 (currently PENDING)?

**Exact owner action required:** Owner acceptance decision for F-M02 V4.

**Blocks confirmatory authorization?** Yes.

---

## Decision 8 — Any change to STOP or Research Status

**Question:** None authorized by this program.

**Rule:** STOP = ACTIVE and Research Status = PAUSED must remain unchanged unless the owner explicitly authorizes a separate governance task. OpenCode must not change them.

**Blocks confirmatory authorization?** Yes (these are confirmatory prerequisites).

---

## Summary table

| # | Decision | Status | Blocks integration | Blocks confirmatory |
|---|----------|--------|--------------------|---------------------|
| 1 | AUD-11 canonical target (RC2/RC3/reconcile/defer) | Owner required | Yes | Yes |
| 2 | F-03 multiplicity procedure + family size | Owner required | No | Yes |
| 3 | F-04 global power / delta policy | Owner required | No | Yes |
| 4 | F-02 invalid-fraction threshold | Owner required | No | Yes |
| 5 | AUD-08 mandatory precondition? | Owner required | Conditional | Conditional |
| 6 | D9 formal owner-log acceptance | PENDING | No | Yes |
| 7 | F-M02 V4 owner acceptance | PENDING | No | Yes |
| 8 | STOP / Research Status change | Not authorized | N/A | Yes |
