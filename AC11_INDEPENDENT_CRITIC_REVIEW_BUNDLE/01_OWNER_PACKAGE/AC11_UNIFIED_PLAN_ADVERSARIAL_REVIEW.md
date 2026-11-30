# AC-11 — ADVERSARIAL REVIEW OF THE UNIFIED COMPLETION PLAN

**Review target:** `D:\ft_userdata\research_knowledge\14_SOURCE_REPORTS\AC11_UNIFIED_COMPLETION_PLAN_READING_A_B.md` (dated 30.11.2026)
**Review type:** Independent, adversarial, review-only. No experiments, no seeds, no governance changes, no holdout access, no state modification.
**Review date:** 30.11.2026
**Mode constraint:** EXPLORATORY_ONLY; Research Status = PAUSED; `autonomous_stop.txt` = STOP; `data_acquisition_stop.txt` = STOP; confirmatory = BLOCKED; critic signoff = NOT APPROVED; `READY_FOR_AF_OWNER_REVIEW` = NOT SET.

---

## 1. EXECUTIVE VERDICT

**FINAL OUTCOME: `OWNER_DECISION_PACKAGE_NOT_READY`**

The completion plan is *not* a safe owner-facing decision package in its current form. It contains a sound core (AC-11 cannot be closed; governance is blocked; full repetition would be wasteful; Validation A/B should be reused), but three material defects destroy its reliability:

1. **Reading A / Reading B labels are inverted** relative to the authoritative frozen preregistration and Owner Decision D3. The plan tells the owner that the strict reading ("Reading B" in plan language) was adopted in v1.4.0-AC11. The primary artifacts show the opposite was adopted. The plan's central "hybrid" recommendation is built on this swapped label.
2. **PATH C / C06 recommends a disproven oracle estimator.** Phase 16 independently proved that the Phase-15 C06 recommended by the plan passes only by hardcoding the true DGP conditional-variance function; without it, Type I error = 0.097 and all coverage levels fail. The plan contains zero mention of Phase 16–21, of the feasible replacement C06-B, or of the fact that C06-B remains development-qualified, unvalidated on fresh seeds, unvalidated at N_REP=10,000, and unvalidated outside AC-N12. Calling PATH C "the most statistically justified route" is unsupported and CONTRADICTED.
3. **The preregistration-status discrepancy is resolved incorrectly/incompletely.** v1.4.0-AC11 is genuinely FROZEN (SHA `F79AFAF6…`), but it is a *historical* artifact superseded by DRAFTs (v1.4.1-RC1/RC3/RC4) that are NOT FROZEN. The plan oscillates between "FROZEN" and "DRAFT, not frozen" without stating which document it means, and the stale claim (in `AC11_TECHNICAL_CLOSURE_AUDIT.md` and copied into the plan at line 50) that v1.4.0-AC11 itself is a DRAFT is wrong.

Secondary defects: internal label/count inconsistencies, ambiguous seed policy, outcome-dependent checkpoint stopping rules, and conflation of the original §12 CI-coverage framework with the separate Phase-19 C06-B Validation A/B protocol.

**Verdict summary:** A = ACCEPT WITH CONDITIONS; B = REVISE; C = REVISE; D = REJECT; E = REVISE; F = ACCEPT WITH CONDITIONS; G = REVISE.

**Nothing in this review authorizes any computation, seed generation, preregistration freeze, governance change, AC-11 completion declaration, or AF transition.**

---

## 2. SOURCE-OF-TRUTH RECONCILIATION

### 2.1 The preregistration status discrepancy — resolved

| Question | Finding | Classification | Primary source |
|---|---|---|---|
| Actual current status of `AC11_PREREGISTRATION_V1_4_0_AC11.md` | **FROZEN** — "approved normative preregistration. Not a draft. SHA-256 fixed before any confirmatory calculation." | VERIFIED | `AC11_REVIEW_HANDOFF\01_PREREGISTRATION\AC11_PREREGISTRATION_V1_4_0_AC11.md`, L8; also L20, L266-270, L341, L376 |
| Identical content everywhere? | Yes — all 10 on-disk copies have SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`. No divergent canonical text. | VERIFIED | `Get-FileHash` across all copies |
| Did an owner decision change DRAFT → FROZEN? | Yes. D2 adopted v1.4.0-AC11; consequence: "v1.4.0-AC11 is FROZEN (not DRAFT) after SHA-256 fixation". | VERIFIED | `AC11_OWNER_DECISIONS_LOG.md`, D2, L39-54 (esp. L52) |
| Is the change documented and consistent? | **Partially.** Owner Decision Memo D2' explicitly preserves it as "FROZEN as a historical artifact" and designates v1.4.1-RC1-DRAFT as NOT FROZEN. RC3/RC4 DRAFTs reaffirm. But `AC11_TECHNICAL_CLOSURE_AUDIT.md` L67, L101, L237, L306 still calls v1.4.0-AC11 "DRAFT, not frozen", and `PHASE20_C06B_FINAL_FREEZE\docs\AC11_VALIDATION_SCOPE_VERIFICATION.md` L50 claims "no v1.4.0 AC-11 draft exists anywhere in the workspace; v1.3.0-AC11 is the operative version" — both stale/incorrect after 29.11. | PARTIALLY SUPPORTED / CONTRADICTED | `AC11_OWNER_DECISION_MEMO.md` D2', L28-34; `AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md` L25, L427; `AC11_TECHNICAL_CLOSURE_AUDIT.md` L101; `AC11_VALIDATION_SCOPE_VERIFICATION.md` L50 |
| Does FROZEN v1.4.0-AC11 authorize a new confirmatory run? | **No.** It is the historical governance anchor; a *new* versioned preregistration must be owner-approved, independently reviewed and SHA-256 fixed before any new confirmatory computation. | VERIFIED | `AC11_OWNER_DECISION_MEMO.md` D2', L28-34; prereg §14/§19; completion plan itself acknowledges this at L141/L263 |

**Resolution:** The plan is *right* that v1.4.0-AC11 is FROZEN and *right* that a new versioned preregistration is required. It is *wrong* to reproduce the stale line-50 statement that the v1.4.0-AC11 document is a DRAFT, and it fails to disclose that the FROZEN document is a historical artifact rather than an executable authorization. The label "DRAFT / не approuvée" at plan L380 refers correctly to a *future* preregistration, but the plan never says so clearly.

### 2.2 Canonical code version

- D1 designated RC2; Owner Decision Memo D1' designated RC1; the executed Variant A diagnostic and the runner physically on disk are v1.4.1-rc4; the FROZEN preregistration pins RC2. The plan (L51) acknowledges this as a documentation inconsistency — correct, but it understates the consequence: **the executed diagnostic ran under a protocol version (`v1.4.1-RC4-DRAFT`, confirmed in the checkpoint `config.rc4_draft_filename`) that is NOT FROZEN**, while claiming preregistration identity `v1.4.0-AC11` (checkpoint `config.preregistration_version`). This is an explicit governance-identity mismatch, not merely a naming issue. Source: `ci_coverage_confirm_A_resume_checkpoint.json` config fields; prereg §14.

---

## 3. ADVERSARIAL REVIEW — READING A AND READING B

### 3.1 The four concepts are correctly separated — VERIFIED

Original §12 requires: "Empirical CI coverage within MC CI of nominal (90/95/99) on size-valid DGPs… **Computed for HAC AND bootstrap/wild-bootstrap/subsampling**… **Both Validation_A and Validation_B compute coverage.**" (`AC_PREREGISTRATION_FINAL.md` v1.1.0-FIXED, element 12, L55).

Verified facts:

| Fact | Status | Primary evidence |
|---|---|---|
| Validation A (seed 2026112502) and Validation B (seed 2026112503) completed; 48 files each including 42 per-DGP files and manifests. | VERIFIED | `research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\results\validation_A|validation_B\`; `AC11_SEED_HISTORY.md` L22-24 |
| Original Validation A/B `ci_coverage` contains only `hac_fixed_lag` (field `method = hac_fixed_lag`), not 12 methods. | VERIFIED | Direct read of `dgp_AC-N1.json`: `ci_coverage.95%.method = hac_fixed_lag`; `methods` object lists 17 methods but only `ci_coverage` for HAC fixed-lag |
| Bootstrap / wild-bootstrap / subsampling CI coverage: 0/42 in the original validation. | VERIFIED | Same; corroborated by `AC11_VALIDATION_LINEAGE_AND_OWNER_DECISION_PACKAGE.md` §2.7, L116-122 |
| Variant A diagnostic: 825 rows / 275 cells, `subsample_b=6`, `execution_mode=diagnostic`, `completed_count=275`, `base_seed=5449285038804078282`; AC-N12/P9/P10 excluded. | VERIFIED | Checkpoint `ci_coverage_confirm_A_resume_checkpoint.json` (`base_seed`, `completed_count`, `execution_mode`, `config.subsample_b=6`, `config.rc4_draft_filename`); lineage §2.1-2.4, L72-96 |
| `floor(300^(1/3)) = 6`; b=7 was an arithmetic error (6³=216, 7³=343). | VERIFIED | `AC11_OWNER_DECISIONS_LOG.md` D2 L47; `AC11_DEFECT_LEDGER.md` DEFECT-004; `AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` §4.1-4.2 |
| No results transferred between frameworks: Variant A is explicitly diagnostic, non-claim-bearing, different seed/code/DGP set, and is not used to close §12. | VERIFIED | Lineage §2.2, §2.6, L82-115; completion plan L85, L174, L468 |

The plan's separation of Validation A/B, Reading A/B, original §12 coverage and Variant A diagnostic is **sound** and is its strongest section.

### 3.2 The label inversion — CONTRADICTED

Authoritative definitions (by **content**, then label):

- Frozen preregistration §4, L131: "**Reading B is adopted.** AC-N12 and AC-P10 are documented statistical limitations (blockers)… AC-11 can complete with the blocker documented… not forced to PASS."
- §4.1, L133-135: "Reading A (rejected)… required size-valid DGP… would make AC-11 infeasible at n=300… **Not adopted.**"
- Owner Decision Log D3, L60-62: formulation pairs "(Reading A) a required size-valid DGP… must pass" with "(Reading B) a documented statistical blocker… AC-11 may complete"; **Option taken: Reading B.**

Completion plan definitions:

- L82: "Reading A | … AC-N12/AC-P10 документируются как genuine блокеры; AC-11 может завершиться с блоком"
- L83: "Reading B | Строгая проверка … обязательность AC-N12 … AC-11 невозможен при n=300 … **Принят в v1.4.0-AC11 (Solution D3)**"
- L263: "Текущая v1.4.0-AC11 принимает Reading B."

**Finding:** The owner-adopted interpretation (blocker + completion) is exactly the plan's **Reading A**. The rejected interpretation (strict mandatory AC-N12, infeasible) is exactly the plan's **Reading B**. The plan's statement that Reading B was adopted is **CONTRADICTED** by prereg §4 and D3. This inversion is inherited from the lineage package §6 (L265-278), which itself writes a table where Reading B = strict, then states in the same section that v1.4.0-AC11 "adopts Reading B" defined as blocker — internally inconsistent. Independently confirmed by the adversarial sub-audit (`ses_dd30b43b1ffeEtiTUb9ODYuxIl`).

**Consequence:** The plan asks the owner to "choose Reading A vs Reading B" as if the question were open (L431-433, L471, L497). Under the authoritative records, that choice was already made by D3. The plan must either (a) adopt the prereg/D3 labels and state that the adopted reading is the "documented-blocker" reading, or (b) retain its own labels but explicitly state that the plan reverses the governance labels and that the owner-adopted reading is the plan's "Reading A".

### 3.3 What each reading permits / does not permit

| Reading (plan labels, with translation) | Permits claiming | Does NOT permit claiming | Status |
|---|---|---|---|
| **Plan's Reading A** = per-family applicability map with documented blockers (authoritative adopted reading) | Each of HAC, bootstrap, wild-bootstrap has ≥1 passing method×DGP at 3 levels; blockers honestly documented; AC-11 *may* complete with blockers after new prereg + confirmatory | That subsampling family passed §12; that AC-N12 has valid CI coverage; that a failed strict criterion became a PASS; that diagnostic Variant A is confirmatory evidence | Scientifically defensible in structure; not yet executed; false-acceptance/multiplicity caveat applies (`AC11_MULTIPLE_TESTING_POLICY.md` §3-4) |
| **Plan's Reading B** = strict per-DGP incl. mandatory AC-N12 (authoritative *rejected* reading) | That AC-N12 / subsampling are unmet at n=300 under currently tested methods | Any claim of PASS at n=300 for AC-N12; universal coverage; a family PASS when a mandatory DGP fails | VERIFIED unmet at n=300: subsampling no b works (b=4–30); all CI methods SIZE_INVALID on AC-N12 (`AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` §4.5 L189-191, §5.4 L229-233) |

**Hybrid A+B presentation:** Keeping the two conclusions separate is logically defensible *provided* the labels and the owner-decision history are corrected. As written, the hybrid is **not** defensible: it simultaneously asserts that the strict reading was adopted (false) and recommends the opposite reading as a fresh owner choice, which would silently re-open D3 under inverted names. REVISE required.

---

## 4. DETAILED C06 / AC-N12 REVIEW — HIGHEST PRIORITY

### 4.1 Statement classification

| # | Statement | Classification | Evidence / source |
|---|---|---|---|
| S1 | AC-N12 root cause is studentization error: OLS SE ≈ 0.63× empirical SD; t-stat SD ≈ 1.59; structural combination of AR(1) x, AR(1) errors, x-dependent σ_t, t(5) tails. | VERIFIED | `ACN12_STATISTICAL_ROOT_CAUSE_AND_CANDIDATES.md` §2, L37-65; `AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` §5 |
| S2 | At n=300 no *original* CI method gives valid coverage on AC-N12 (sieve closest 0.8935/0.9397/0.9847). | VERIFIED | Blocker audit §5.2-5.4, L206-233; completion plan L219 |
| S3 | Phase-15 C06 (t(5) QMLE + sandwich) passes all criteria at N_REP=5000, seed 2026112701. | VERIFIED (development, oracle) | `C06_report.md` L31-57; `C06_results.json`; Phase 15 state L54-63 |
| S4 | Phase-15 C06 has **no hidden/oracle DGP knowledge**. | **CONTRADICTED** | `C06_MATHEMATICAL_AND_CODE_AUDIT.md` L11-60, L196-210; oracle `sigma_t = 0.5 + 0.5*abs(x)` hardcoded at `acn12_model_based.py` L482; `df_t=5.0` L467/643. Phase 15's own independent review (`independent_critical_review_C01_C06.md` L25) says "no oracle knowledge ✅ PASS" — that review was wrong/incomplete. |
| S5 | Without oracle σ_t, C06 fails (Type I = 0.097; all coverage fail). | VERIFIED | `C06_MATHEMATICAL_AND_CODE_AUDIT.md` L44-60, L261, `phase16_additional_tests.json` TEST 1 |
| S6 | C06 "solves AC-N12" / is deployable. | **CONTRADICTED** | Red-team L206-210, L253-283: "oracle-assisted procedure… NOT deployable… passes only because it uses oracle knowledge" |
| S7 | A feasible non-oracle variant exists: C06-B (Phase 17), built on observable features + BIC + MoM df + White sandwich; passes all criteria at N_REP=5000, seed 2026112801→270660668. | VERIFIED (development only) | `C06_FEASIBLE_SCALE_INVESTIGATION.md` §0 L17-29, §2 L79-81; `C06B_FEASIBLE_MODEL_AUDIT.md` §0-6 |
| S8 | C06-B has zero oracle information; oracle audit 6/6 ABSENT; source hash `2E005219…98C3`. | VERIFIED | `C06B_SOURCE_AND_ORACLE_AUDIT.md` §0, §2; `C06B_FROZEN_RELEASE_MANIFEST.md` §4 L78-89 |
| S9 | C06-B is numerically reproduced. | PARTIALLY SUPPORTED | Phase 19 reproduction used the **same data seed** 270660668; it is paired independent re-implementation, not fresh-seed replication (`PHASE20_C06B_AUDIT_REPORT.md` §6 L102-110, §8 L132-143) |
| S10 | C06-B is frozen / confirmatory PASS / multi-DGP validated / fresh-seed validated. | CONTRADICTED (PASS claim) / VERIFIED (frozen) | `C06B_FROZEN_RELEASE_MANIFEST.md` L17-18, L27, L35-36, L281: "development-qualified only; NOT independently validated and NOT confirmatory PASS"; Validation A/B seeds NOT GENERATED; "C06-B has NOT achieved confirmatory PASS. AC-11 is NOT completed." |
| S11 | C06-B robustness study executed. | CONTRADICTED | `C06B_ROBUSTNESS_REPORT.md` L14: "Robustness study NOT yet executed"; R1–R9 planned only |
| S12 | C06 generalises across DGPs. | CONTRADICTED | Phase 15 `FINAL_RECOMMENDATION.md` §5 L100: C06 passes AC-N12 and AC-N8 but fails AC-N2/N3/N5/N6/N7/N9/N10 at development precision. Phase 15 state GATE_5 PENDING, L20 |
| S13 | Sandwich validity at n=300 is theorem-established. | PARTIALLY SUPPORTED | First-order asymptotic validity under strict exogeneity + score orthogonality; "Finite-sample performance at n=300 is Monte Carlo–supported, not theorem-established" (`C06B_FROZEN_RELEASE_MANIFEST.md` §3 L74) |
| S14 | C06-B has selection effects/multiplicity concerns. | PARTIALLY SUPPORTED | Same-sample forward selection + BIC in 11-feature dictionary acknowledged as "development-selection consideration carried into Validation A/B" (manifest L111); C06-B vs C08 candidate selection requires frozen rule and multiplicity control (`AC11_VALIDATION_SCOPE_VERIFICATION.md` §5 L159-176) |
| S15 | C06 is "the most statistically justified path" / an approved remedy for AC-N12. | **CONTRADICTED / UNVERIFIED** | No fresh-seed, no N_REP=10,000, no multi-DGP validation; oracle version disproven; feasible version unvalidated; plan does not disclose any of this. |

### 4.2 The nine required questions

1. **What C06 estimates / inferential target:** β₁ (regression slope) under H₀: β₁ = 0 on AC-N12; Wald CI / Type I error / 90-95-99 coverage at n=300. (`C06B_FINAL_MATHEMATICAL_VERIFICATION.md` §1 L30-36.) VERIFIED.
2. **Assumptions:** Phase-15 C06: t(5) innovations **fixed**, AR(1) errors, **known** σ_t(x)=0.5+0.5|x|, White sandwich, strict exogeneity. C06-B: same target but σ_t, df and ρ all estimated from data; 11-feature scale dictionary; MoM df; no HAC. VERIFIED, with the critical distinction that Phase-15 C06's "assumption" is actually oracle knowledge.
3. **Do assumptions hold under AC-N12?** For the *simulation DGP*, yes by construction — but that is circular for Phase-15 C06 (the DGP is the source of the hardcoded values). For C06-B, they are estimated and audited absent oracle use; applicability outside the exact AC-N12 DGP is explicitly not theorem-established (manifest §3 L74, verification §0 L24). PARTIALLY SUPPORTED.
4. **Finite-sample behaviour at n=300:** only Monte Carlo at N_REP=5000 on one seed and one DGP per candidate; no N_REP=10,000; no fresh-seed replication; no robustness scenarios executed. NOT ESTABLISHED at confirmatory precision.
5. **Type I / coverage / power:** C06-B development: Type I 0.0494–0.0500; coverage 0.9066–0.9074 / 0.9500–0.9506 / 0.9882–0.9882; within N_REP=5000 bands. Power is not established for C06-B (robustness template mentions AC-P10 power but was never executed). VERIFIED at development precision only.
6. **Does it solve AC-N12's root cause or merely change estimator/criteria?** Phase-15 C06 does not *genuinely* solve it deployably: it changes the estimator to an oracle-assisted one that uses the true variance function, which is prohibited as hidden-DGP knowledge. C06-B is a genuine estimator-level repair (feasible scale estimation), but it is a *candidate*, not a validated remedy, and it does not change the §12 completion criteria — those remain unmet. CONTRADICTED for the plan's claim.
7. **New assumptions / tuning / selection / multiplicity:** yes — 11-feature forward selection + BIC, MoM df clipping [4.05,200], ρ clipping, IRLS 3 passes, scale floor 1e-4, White (not HAC) sandwich; candidate selection vs C08; outcome-dependent variant search (5 C06 variants + C01/C02/C03/C04/C05/C07/C08). Selection is argued data-driven and predeclared in Phase 17; still a multiplicity/selection consideration requiring a frozen selection rule before validation. PARTIALLY SUPPORTED.
8. **Independent validation required before acceptance:** fresh collision-checked Validation A and B seeds; N_REP=10,000; frozen protocol and candidate-selection rule; AC-N12 **and** AC-P10 scope at minimum; multi-DGP applicability or an explicitly abstaining toolkit; executed robustness stress cases; critic signoff APPROVED; governance unblock. None completed.
9. **Most defensible path or one candidate among alternatives?** One candidate among several. Alternatives documented: C01 (feasible GLS+HC3, no distributional assumption, also passes development), C08 (conditional secondary, had a shape bug requiring repair), PATH B (document blocker, no amendment), PATH D (decouple with disclosure). PHASE15 `AC11_AF_ARCHITECTURE_COMPARISON.md` §5 itself calls PATH C "viable but requires preregistration amendment + new confirmatory evidence" — not proven superior. The plan's superlative claim is UNVERIFIED.

**Required status for C06/C06-B:** `CANDIDATE FOR INVESTIGATION — NOT AN APPROVED REMEDY`. The plan may present C06-B as the leading *candidate* for AC-N12, with explicit disclosure of the Phase-16 oracle finding, its development-only status, and the validation still required. It must NOT present PATH C/C06 as a solution.

---

## 5. COMPUTATIONAL PLAN REVIEW

| Item | Finding | Classification |
|---|---|---|
| Full repeat rejected | Correct — Type I/power/multiple testing already verified in Validation A/B; repeating wastes computation. | VERIFIED |
| Minimum set S1–S4 targets only missing CI coverage on size-valid DGPs | Broadly correct in intent, but S1's cost estimate ("~600–840 computations × 2") is not reconciled with the DGP×method matrix (lineage §2 DGP_COVERAGE_GAPS matrix) and needs a preregistered cell list before it can be called "minimum". | PARTIALLY SUPPORTED |
| `subsample_b = 6` arithmetic | Correct: floor(300^(1/3))=6; b=7 is a documented arithmetic error. Code v1.4.1-rc4 and Variant A checkpoint both use b=6. | VERIFIED |
| DGP/method/CI-level coverage in S1–S4 | S1–S4 inherit the plan's Reading-B-labelled strict framing; scope must be re-derived after the label correction and must state that AC-N12/P9/P10 are excluded from §12 coverage (per Reading B adopted) or included only via a separate candidate protocol. | REVISE |
| Seed provenance / collision prevention | 555774268 allocated via `secrets` and collision-checked; 2026112704 reserved unused; consumed seeds documented. Good. | VERIFIED |
| Fresh seeds actually available and authorized | **No.** Reserved seeds exist but the plan simultaneously says "generate fresh A+B" (L446-448) and "confirm_A = fresh, not 555774268/2026112704 without re-approval" (L306). C06-B Validation A/B seeds are explicitly NOT GENERATED (`C06B_FROZEN_RELEASE_MANIFEST.md` L35-36). Authorization is blocked. Internal contradiction. | REVISE |
| Sequential stopping rules | "If S2 confirms infeasibility, stop subsampling"; "if S1 shows no method passes ≥1 DGP, declare family unsatisfying" — these are **outcome-dependent stopping rules**. They are scientifically reasonable only if pre-registered with the exact stopping condition and decision rule *before* computation; otherwise they are optional stopping and can bias conclusions. The plan lists them in §8.2 but the new preregistration §9.1 §9 does not fix their exact wording. | PARTIALLY SUPPORTED / REVISE |
| Checkpoint-based stopping bias | Resume is fail-closed on seed/source/prereg hashes (prereg §12-14); checkpoints are legitimate. But stopping *because* a checkpoint shows an unfavourable result is a decision, not a checkpoint property. Must be preregistered. | PARTIALLY SUPPORTED |
| Exploratory vs confirmatory distinction | Plan preserves it well for Validation A/B vs Variant A. It fails to preserve it for C06: development results (N_REP=5000) are used to justify an "approved remedy" without confirming them. | PARTIALLY SUPPORTED |
| S5 (C06 at N_REP=10,000) | Ambiguous and stale — refers to the oracle Phase-15 C06, not feasible C06-B; omits AC-P10, fresh seeds, multi-DGP scope, and the separate Phase-19 frozen protocol; calls 2–4 computations sufficient. | REJECT as written |
| Conflation of frameworks | Phase-20 `AC11_VALIDATION_SCOPE_VERIFICATION.md` §3-4 states C06-B/C08 enter Validation A/B under a **separate protocol** (scope AC-N12 + AC-P10 only; own criteria; §12 applies to original CI methods, not C06-B). The plan folds C06 into the §12 S5 table as if it were another original CI method. | REVISE |

**Minimum defensible computational scope (technical necessity only, NOT authorization):**
1. A preregistered cell list for the genuinely missing original §12 CI coverage (bootstrap / wild-bootstrap / subsampling / HAC-andrews / HAC-prewhiten) on size-valid DGPs, derived from `DGP_SIZE_VALID_CI`, both validations, n_rep=10,000, levels 90/95/99, b=6, block_len=11. Do NOT repeat Type I/power/multiple testing. Do NOT reuse Variant A as evidence.
2. If the owner chooses the C06-B candidate route: a *separate* frozen-protocol validation with fresh seeds, N_REP=10,000, AC-N12 + AC-P10, candidate-selection rule fixed before start, multiplicity control for C06-B vs C08, and pre-registered stopping rules. This is **additional**, not a substitute for §12 completion under the adopted reading.
3. No computation of any kind is authorized now — all items remain conditional on owner + critic + governance unblock.

---

## 6. GOVERNANCE AND RELEASE REVIEW

Independently verified current state (no changes made):

| Prerequisite | Actual state | Source | Plan correct? |
|---|---|---|---|
| Research Status | PAUSED | `user_data\exploratory_only_state.json` ("confirmatory_status": "BLOCKED"); AGENTS.md | Yes |
| `can_run_confirmatory` | NOT ALLOW / BLOCKED | Experiment Gate; owner log D8; exploratory state | Yes |
| Experiment Gate | BLOCKED (all 8 checks not passed) | `AC11_OWNER_DECISIONS_LOG.md` governance summary L186-203; AF matrix item 8 | Yes |
| Critic signoff | NOT APPROVED / PENDING | D9, L168-182; memo D9'; Phase 21 manifest §19 L297 | Yes |
| Preregistration | v1.4.0-AC11 FROZEN (historical); v1.4.1-RC1/RC3/RC4 DRAFT NOT FROZEN | prereg L8; memo D2'; RC3 draft L25; `MISSING_FILES.md` L23 | Partially — plan must distinguish |
| Seed allocation authorization | 555774268/2026112704 allocated/reserved by D6; use in confirmatory not authorized; no fresh C06-B seeds generated | Seed history L30-32; Phase 21 manifest L34-36 | Partially — internal contradiction |
| STOP controls | `autonomous_stop.txt` = STOP; `data_acquisition_stop.txt` = STOP | Direct file read | Yes |
| Holdout | Closed; no access | Prereg constraints; Phase 21 manifest §19 L291 | Yes |
| `READY_FOR_AF_OWNER_REVIEW` | NOT SET | AF matrix item 12 L72; all reports | Yes |
| Agent prohibition on approving/freezing/promoting | Plan §10 L357 correctly forbids agent from changing these | Completion plan L345-359 | Yes |

**Governance verdict:** The plan's *sequence* is correct (owner scope decision → new prereg → critic → unblock → seeds → confirmatory → audit → declaration), and it correctly states an agent cannot set owner-controlled states. Corrections required: (a) do not re-open D3 as an undecided owner choice; (b) "addressed per governance" for the STOP file (D8 L155) must be read as *preserved*, not changed; (c) `can_run_confirmatory = ALLOW` is necessary but not sufficient (plan says this correctly at L355); (d) no `READY_FOR_AF_OWNER_REVIEW` may be set by an agent. No governance changes are permitted in this review, and none were made.

---

## 7. VERDICT TABLE

| ID | Item | Verdict | Evidence (exact source) | Remaining uncertainty | Required correction / condition |
|---|---|---|---|---|---|
| A | Reading A recommendation | **ACCEPT WITH CONDITIONS** | Plan §3.1 L93-103; adopted reading content matches prereg §4 L131-139 and D3 L60-72; §12 requirement in `AC_PREREGISTRATION_FINAL.md` L55 | Family ≥1 rule has uncontrolled multiplicity/false acceptance (`AC11_MULTIPLE_TESTING_POLICY.md` §3-4, DEFECT-023 open) | Fix labels; state this is the owner-adopted reading; disclose false-acceptance caveat; completion only after new prereg + confirmatory |
| B | Reading B conclusion | **REVISE** | Unmet at n=300: blocker audit §4.5 L189-191, §5.4 L229-233 | None on the scientific conclusion | Delete claim "adopted in v1.4.0-AC11 (Solution D3)" (L83, L263) — CONTRADICTED; use prereg labels or declare the inversion |
| C | Hybrid A+B presentation | **REVISE** | Plan §3.3 L115-121; lineage §6 L265-278 internally inconsistent | Whether owner wants to revisit D3 at all | Separate conclusions are acceptable; presentation must not imply D3 is open or that strict failure was converted to PASS |
| D | PATH C / C06 recommendation | **REJECT** | Oracle finding: `C06_MATHEMATICAL_AND_CODE_AUDIT.md` L11-60, L206-210, L253-283; C06-B status: `C06B_FROZEN_RELEASE_MANIFEST.md` L17-18, L35-36, L281; multi-DGP failure: `FINAL_RECOMMENDATION.md` L100 | C06-B feasibility evidence exists at development precision but is not confirmatory | Remove "most statistically justified"/"solution"; replace with C06-B as candidate; disclose Phase 16–21; require fresh-seed, N_REP=10,000, multi-DGP/abstention validation |
| E | Minimum additional computation plan | **REVISE** | Plan §8 L233-257; seed history L30-32; Phase 21 manifest L34-36; `AC11_VALIDATION_SCOPE_VERIFICATION.md` §3-5 | "Minimum" cell list not yet preregistered; stopping rules not fixed in §9.1 | Resolve seed contradiction; preregister exact stopping rules; split C06-B protocol from §12 scope; fix S5 |
| F | Governance sequence | **ACCEPT WITH CONDITIONS** | Plan §10 L343-359, §12 L420-466 vs verified state in §6 above | Owner has not acted on any gate | Do not re-open D3; preserve STOP files; no agent approval/freeze/promotion; all gates conjunctive |
| G | Overall AC-11 completion plan | **REVISE** | Accumulated defects above (label inversion, stale prereg status claim, oracle C06, framework conflation) | Whether corrections will change owner's strategic choice | Apply all §8 corrections; re-issue as new versioned document; do not overwrite original |

**FINAL OUTCOME: `OWNER_DECISION_PACKAGE_NOT_READY`** — material contradictions and unsupported recommendations remain. The plan may be used as a working draft after correction, but not as an owner-facing decision package as-is.

---

## 8. EXACT CORRECTIONS REQUIRED IN THE ORIGINAL COMPLETION PLAN

Corrections must be issued as a **new versioned document**; the original plan at `...\AC11_UNIFIED_COMPLETION_PLAN_READING_A_B.md` must NOT be overwritten.

| # | Location in plan | Current text / claim | Correction and reason |
|---|---|---|---|
| C1 | L21, L50, L69, L141, L184, L263, L380 | Oscillates between "preregistration not frozen" and "v1.4.0-AC11 FROZEN"; L50 calls v1.4.0-AC11 DRAFT | State: v1.4.0-AC11 is FROZEN (SHA `F79AFAF6…`) per prereg L8 and D2 L52, but is a **historical governance artifact**; the executable DRAFTs v1.4.1-RC1/RC3/RC4 are NOT FROZEN (memo D2', RC3 draft L25); a new versioned prereg must be owner-approved and SHA-fixed before computation. L50's DRAFT claim is stale (copied from `AC11_TECHNICAL_CLOSURE_AUDIT.md` L67). |
| C2 | L82-83, L117-120, L263, L278, L485 | Reading labels inverted; "Reading B adopted in v1.4.0-AC11 (D3)" | Adopt prereg §4/D3 labels, or explicitly declare the plan's opposite convention and state that D3 adopted the **documented-blocker** reading = plan's Reading A. Delete the false adoption sentence. |
| C3 | L431-433, L471, L497 | Owner asked to "choose Reading A vs B" as if open | Record that D3 already chose the documented-blocker reading; ask only whether the owner wishes to *revisit* it via a new versioned preregistration, with critic consultation. |
| C4 | L227, L245, L276, L287, L485, L492, L508 | "C06 (Student-t QMLE + sandwich SE)" recommended as PATH C solution / "most statistically justified" | Replace with: "C06-B (feasible, Phase 17/21) — candidate only". Disclose Phase 16 oracle finding, that Phase-15 C06 is non-deployable, and that C06-B is development-qualified, NOT confirmatory PASS, no fresh seeds, no multi-DGP validation. Remove superlative. |
| C5 | L227 | "C06 passes all acceptance criteria at n=300 development precision" | Qualify: N_REP=5000, seed 2026112701 (oracle) / 270660668 (C06-B), single DGP AC-N12; Phase 18 and 19 used the **same data seed** (paired re-implementation, not independent replication); robustness not executed; GATE_5 PENDING. |
| C6 | §8.1 table, §9.1 §4, §12 stage 5 | C06 folded into S5 of the original §12 CI-coverage plan | Separate the frameworks: original §12 completion (HAC/bootstrap/wild/subsampling, 42 cells, both validations) vs the Phase-19 C06-B Validation A/B protocol (AC-N12 + AC-P10, own criteria, candidate-selection multiplicity). Cite `AC11_VALIDATION_SCOPE_VERIFICATION.md` §3-5. |
| C7 | L140-141, L306, L446-448 | Seeds: "fresh A+B not complete; reserved 555774268/2026112704" vs "generate fresh confirmatory seeds A+B" | State one rule explicitly: either the reserved seeds are re-authorized for use, or new fresh seeds are generated after governance unblock; note C06-B validation seeds NOT GENERATED. No generation now. |
| C8 | L255, §9.1 §9, §12 stage 5 | Outcome-dependent sequential stopping | Pre-register exact stopping conditions and decision rule before computation; otherwise classify as optional stopping. Preserve fail-closed checkpoint resume, but do not let an unfavourable checkpoint become an ad-hoc stop. |
| C9 | L152 "Итого" counts | Double-counting of R4–R7 and R16/R17; totals inconsistent | Recount statuses from the requirement table. |
| C10 | L484-493 final recommendation | Hybrid presented as clean completion path | Re-state as: "Reading A (adopted reading) is the only currently viable completion interpretation; Reading B remains unmet at n=300; C06-B is a candidate requiring separate validation; AC-11 is NOT COMPLETED." |
| C11 | L520 `TASK_COMPLETE` | Plan preparation complete | Keep, but add: "This is a document-preparation completion only; it does not imply AC-11 COMPLETED or AF readiness." |

---

## 9. FINAL OWNER-FACING DECISION POINTS

The owner must decide, with independent critic consultation, and **only after** the corrections above are applied:

1. **Confirm or revisit Decision D3.** The frozen preregistration and D3 already adopted the documented-blocker reading (the plan's "Reading A"). Re-opening it requires a new versioned preregistration, not a new label.
2. **Accept that AC-11 is NOT COMPLETED** and `READY_FOR_AF_OWNER_REVIEW` is NOT SET. No agent may set either.
3. **Accept that Reading B (strict per-DGP) is unmet at n=300** for subsampling and AC-N12; do not re-describe a failed strict criterion as a PASS.
4. **Decide whether to pursue C06-B as a separate candidate track.** If yes: accept that it is development-only, oracle-free but unvalidated at N_REP=10,000, on fresh seeds, or across DGPs; require a frozen protocol and multiplicity control (C06-B vs C08) before any validation. Do not treat it as a remedy already in hand.
5. **Approve (or not) a new versioned preregistration** and its SHA-256 fixation, with the b=6 alignment and the code/protocol identity mismatch resolved.
6. **Appoint an independent external critic** and obtain signoff APPROVED before any confirmatory step.
7. **Decide the seed rule** for any future confirmatory runs (re-authorize reserved seeds or generate new ones), with collision checks; no seeds may be generated now.
8. **Confirm governance remains unchanged**: Research Status PAUSED, STOP files STOP, `can_run_confirmatory` NOT ALLOW, Experiment Gate BLOCKED, holdout closed, production untouched.

---

*This review inspected primary artifacts only. No experiment was run; no seed generated; no preregistration frozen; no governance, Gate, STOP, critic or AF state changed; no holdout accessed; no strategy/statistical/production code modified. Evidence gaps were reported as missing, not reconstructed. Independent adversarial cross-check: subagent session `ses_dd30b43b1ffeEtiTUb9ODYuxIl` (both core findings CONFIRMED).*
