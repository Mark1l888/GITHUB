# AC11 Independent Critic Review Protocol — Review Questions

**Bundle:** AC11 Independent Critic Review Bundle  
**Bundle date:** 2026-11-30  
**Critics:** ChatGPT (independent statistical and methodological reviewer) and Claude (independent adversarial reviewer)  
**Instructions:** Each critic must answer independently. Do not assume that the other critic has approved the package. Cite exact file and section/line references for every claim.

---

## How to answer

For each of the 15 questions below, provide:

1. **Independent verdict** — e.g., CONFIRMED / REVISE / REJECT / NOT ESTABLISHED / INSUFFICIENT EVIDENCE (per question)
2. **Evidence citations** — exact file path (relative to bundle root) and section/line number(s)
3. **Contradictions** — any internal or cross-document contradictions observed
4. **Missing evidence** — any evidence that would be needed to answer definitively but is absent
5. **Statistical concerns** — any statistical or methodological concerns
6. **Required corrections** — corrections needed before the package can be considered sound
7. **Fact vs. recommendation** — explicitly separate what is verified fact from what is your recommendation

At the end, provide an **overall independent verdict** on whether V2 is safe to use as an owner decision package, and the **minimum scientifically defensible path to AC-11 completion**.

---

## Questions

### Q1. Reading A interpretation
**Is the adopted Reading A interpretation correctly reconstructed from D3 and the frozen preregistration?**

Consider:
- preregistration §4 (Reading B adopted; Reading A rejected — strict mandatory AC-N12 infeasible at n=300)
- Owner Decision Log D3 (Option taken: Reading B — documented blocker + completion)
- V2 plan's definitions of Reading A / Reading B and their alignment (or inversion) with prereg §4 and D3
- Whether V2 correctly states that the owner-adopted reading is the "documented-blocker" reading

Cite: `01_OWNER_PACKAGE/AC11_UNIFIED_COMPLETION_PLAN_V2.md`, `01_OWNER_PACKAGE/AC11_UNIFIED_PLAN_ADVERSARIAL_REVIEW.md`, `02_PREREGISTRATION_GOVERNANCE/AC11_PREREGISTRATION_V1_4_0_AC11.md`, `02_PREREGISTRATION_GOVERNANCE/AC11_OWNER_DECISIONS_LOG.md`.

---

### Q2. Reading B conclusion
**Is the Reading B conclusion correctly represented?**

Consider:
- Whether V2 correctly represents that Reading B (strict, mandatory AC-N12) was NOT adopted
- Whether V2 correctly states that Reading B is unmet at n=300 (subsampling: no b works; all CI methods SIZE_INVALID on AC-N12)
- Whether the hybrid A+B presentation keeps the two conclusions separate with correct labels

Cite: `01_OWNER_PACKAGE/AC11_UNIFIED_COMPLETION_PLAN_V2.md`, `01_OWNER_PACKAGE/AC11_UNIFIED_PLAN_ADVERSARIAL_REVIEW.md`, `03_VALIDATION_EVIDENCE/AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md`.

---

### Q3. Validation A and B completeness
**Are Validation A and B complete and reusable without repetition?**

Consider:
- Validation A (seed 2026112502) and Validation B (seed 2026112503) are VERIFIED COMPLETE — Type I error, power, multiple testing
- CI coverage computed only for `hac_fixed_lag`; bootstrap/wild-bootstrap/subsampling CI coverage = 0/42
- Whether repetition would be wasteful (adversarial review finds full repetition wasteful)

Cite: `01_OWNER_PACKAGE/AC11_VALIDATION_LINEAGE_AND_OWNER_DECISION_PACKAGE.md`, `03_VALIDATION_EVIDENCE/validation_A_manifest.json`, `03_VALIDATION_EVIDENCE/validation_B_manifest.json`.

---

### Q4. Original §12 coverage scope
**Is original §12 coverage scope represented accurately?**

Consider:
- §12 element 12 requires empirical CI coverage within MC CI of nominal (90/95/99) on size-valid DGPs, computed for HAC AND bootstrap/wild-bootstrap/subsampling, in both Validation_A and Validation_B
- Original validation has CI coverage only for `hac_fixed_lag`
- Whether the bundle accurately states that bootstrap/wild-bootstrap/subsampling were NOT TESTED in the original validation

Cite: `02_PREREGISTRATION_GOVERNANCE/AC11_PREREGISTRATION_V1_4_0_AC11.md` (§12), `01_OWNER_PACKAGE/AC11_VALIDATION_LINEAGE_AND_OWNER_DECISION_PACKAGE.md`, `03_VALIDATION_EVIDENCE/AC11_ALL_12_DGP_MATRIX.csv`.

---

### Q5. Diagnostic Variant A exclusion
**Is diagnostic Variant A correctly excluded from confirmatory evidence?**

Consider:
- Variant A: 825 rows / 275 cells, `subsample_b=6`, `execution_mode=diagnostic`, code v1.4.1-rc4, `base_seed=5449285038804078282`
- AC-N12 / AC-P9 / AC-P10 excluded from Variant A
- Different seed, code version, DGP set, execution mode from Validation A/B
- Explicitly "diagnostic screening observations, not validation" — not claim-bearing, not part of §12

Cite: `03_VALIDATION_EVIDENCE/ci_coverage_confirm_A_resume_checkpoint.json`, `03_VALIDATION_EVIDENCE/AC11_DIAGNOSTIC_RESULTS_INTERPRETATION_AUDIT.md`, `01_OWNER_PACKAGE/AC11_VALIDATION_LINEAGE_AND_OWNER_DECISION_PACKAGE.md`.

---

### Q6. Scientific blockers for subsampling and AC-N12
**Are the scientific blockers for subsampling and AC-N12 correctly established?**

Consider:
- Subsampling: no b (b=4–30) passes all 3 levels on any DGP; AC-N6/8/12 — no b works at any b
- AC-N12: no CI method provides valid coverage; SIZE_INVALID for all methods at n=300
- Whether these blockers are correctly attributed to n=300 and the tested methods, not to a general impossibility

Cite: `03_VALIDATION_EVIDENCE/AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md`, `03_VALIDATION_EVIDENCE/validation_A_dgp_AC-N12.json`, `03_VALIDATION_EVIDENCE/validation_B_dgp_AC-N12.json`, `04_C06_C06B_AC_N12/ACN12_STATISTICAL_ROOT_CAUSE_AND_CANDIDATES.md`.

---

### Q7. Original C06 rejection
**Is original C06 correctly rejected as an oracle-assisted deployable remedy?**

Consider:
- Phase 16 red-team evidence: C06 passes only by hardcoding the true DGP conditional-variance function
- Without oracle hardcoding: Type I error = 0.097, all coverage levels fail
- C06 is not deployable without the oracle

Cite: `04_C06_C06B_AC_N12/C06_MATHEMATICAL_AND_CODE_AUDIT.md`, `01_OWNER_PACKAGE/AC11_UNIFIED_PLAN_ADVERSARIAL_REVIEW.md`.

---

### Q8. C06-B classification
**Is C06-B correctly classified as development-qualified only?**

Consider:
- C06-B status: CANDIDATE_FOR_FURTHER_INVESTIGATION — NOT_APPROVED_REMEDY
- Not validated on fresh seeds, not at N_REP=10,000, not outside AC-N12, no robustness confirmation
- C06-B is NOT an approved AC-N12 remedy
- Confirmatory validation for C06-B has not been established

Cite: `04_C06_C06B_AC_N12/C06B_FROZEN_RELEASE_MANIFEST.md`, `04_C06_C06B_AC_N12/C06B_ROBUSTNESS_REPORT.md`, `04_C06_C06B_AC_N12/C06B_SOURCE_AND_ORACLE_AUDIT.md`, `04_C06_C06B_AC_N12/PHASE20_C06B_AUDIT_REPORT.md`.

---

### Q9. Proposed future C06-B validation
**Is the proposed future C06-B validation sufficient and statistically defensible?**

Consider:
- Whether the proposed C06-B validation protocol (AC-N12 + AC-P10, separate from §12) is described with sufficient detail
- Whether fresh seeds, N_REP=10,000, multi-DGP, and robustness are included in the proposed plan
- Whether the proposed validation is statistically defensible as a future confirmatory path

Cite: `04_C06_C06B_AC_N12/C06B_FROZEN_RELEASE_MANIFEST.md`, `04_C06_C06B_AC_N12/C06B_ROBUSTNESS_REPORT.md`.

---

### Q10. Minimum additional computation plan
**Is the proposed minimum additional computation plan correct?**

Consider:
- What additional computation is minimally required beyond reusing Validation A/B
- Whether the plan correctly identifies what can be reused vs. what must be recomputed
- Whether subsampling and AC-N12 blockers can be resolved by computation alone or require preregistration change

Cite: `01_OWNER_PACKAGE/AC11_UNIFIED_COMPLETION_PLAN_V2.md`.

---

### Q11. Seed provenance and restrictions
**Are seed provenance and future seed restrictions consistent?**

Consider:
- Validation A/B seeds: 2026112502, 2026112503 (fixed in preregistration)
- Variant A base_seed: 5449285038804078282 (different from Validation A/B)
- Series A consumed seed: 2026112703 (b=7 arithmetic error; consumed; reuse prohibited)
- Reserved but unused seeds: 555774268 (A) / 2026112704 (B) — not to be used in this task
- Fresh confirmatory seeds: not yet generated; generation prohibited in this task
- Whether the seed policy is clear and consistent

Cite: `01_OWNER_PACKAGE/AC11_VALIDATION_LINEAGE_AND_OWNER_DECISION_PACKAGE.md`, `05_REQUIREMENTS_AND_POLICIES/exploratory_only_state.json`.

---

### Q12. Governance prerequisites
**Are all governance prerequisites correctly represented?**

Consider:
- Research Status = PAUSED; `can_run_confirmatory` = NOT ALLOW / BLOCKED
- Critic signoff = NOT APPROVED / PENDING
- `autonomous_stop.txt` = STOP; `data_acquisition_stop.txt` = STOP
- `READY_FOR_AF_OWNER_REVIEW` = NOT SET
- Preregistration not frozen for a new run (v1.4.0-AC11 FROZEN but historical; v1.4.1-RC1/RC3/RC4 DRAFT NOT FROZEN)

Cite: `05_REQUIREMENTS_AND_POLICIES/autonomous_stop.txt`, `05_REQUIREMENTS_AND_POLICIES/data_acquisition_stop.txt`, `05_REQUIREMENTS_AND_POLICIES/exploratory_only_state.json`, `01_OWNER_PACKAGE/AC11_UNIFIED_COMPLETION_PLAN_V2.md` (§1.1).

---

### Q13. V2 contradictions and gaps
**Does V2 contain any remaining contradictions, unsupported claims or missing evidence?**

Consider:
- Internal consistency of V2 (labels, counts, status claims)
- Whether any claim lacks primary evidence support
- Whether the adversarial review's three material defects (label inversion, C06 oracle recommendation, preregistration status discrepancy) are all corrected in V2
- Whether any contradictions remain between V2 and primary artifacts

Cite: `01_OWNER_PACKAGE/AC11_UNIFIED_COMPLETION_PLAN_V2.md`, `01_OWNER_PACKAGE/AC11_UNIFIED_PLAN_ADVERSARIAL_REVIEW.md`.

---

### Q14. V2 safety as owner decision package
**Is V2 safe to use as an owner decision package?**

Consider:
- Overall soundness of the core (AC-11 cannot be closed; governance blocked; Validation A/B reusable)
- Whether any remaining defect could mislead the owner
- Whether V2 makes any unauthorized claims (e.g., about AC-11 completion, C06-B approval, confirmatory authorization)

Cite: All bundle files as relevant.

---

### Q15. Minimum defensible path to AC-11 completion
**What is the minimum scientifically defensible path to AC-11 completion?**

Consider:
- The sequence of unblocking steps (critic signoff → lift PAUSED → `can_run_confirmatory = ALLOW` → new versioned preregistration → fresh seeds → confirmatory execution)
- Whether Reading B (documented blocker + completion) or a new preregistration is the appropriate path
- Whether C06-B requires separate confirmatory validation before it can be considered
- What can be reused (Validation A/B) vs. what must be redone

Cite: All bundle files as relevant.

---

## Submission format

Each critic should return a structured report with:

```
OVERALL VERDICT: [ACCEPT_WITH_CONDITIONS / REVISE / REJECT]

Q1–Q15: [verdict per question] with evidence citations

CONTRADICTIONS:
- ...

MISSING EVIDENCE:
- ...

STATISTICAL CONCERNS:
- ...

REQUIRED CORRECTIONS:
- ...

VERIFIED FACTS:
- (separate from recommendations)

RECOMMENDATIONS:
- (clearly marked as recommendations, not facts)

MINIMUM SCIENTIFICALLY DEFENSIBLE PATH TO AC-11 COMPLETION:
- ...
```

Critics must not assume that another critic has approved the package. Each verdict is independent.
