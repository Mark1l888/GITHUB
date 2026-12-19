# AC-11 D10 — Independent Audit Adjudication and Document Correction

**Project:** HYBRID 3.0 — AC-11 CI-coverage forensic audit  
**Report date:** Sat Dec 05 2026  
**Status:** ADJUDICATION COMPLETE — D10 DECISION DOCUMENTS CORRECTED  
**Report path:** `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_AUDIT_ADJUDICATION_AND_CORRECTIONS.md`  
**Governance state (unchanged):** Research Status `PAUSED`; STOP `PRESENT`; `can_run_confirmatory` `NOT ALLOW`; D9 critic signoff `PENDING`; Layer 3 `NOT AUTHORIZED`; AC-11 PASS `NOT ESTABLISHED`.

---

## 1. Executive verdict

This adjudication independently re-examined the independent auditor's findings (`AC11_D10_INDEPENDENT_MATRIX_AUDIT.md`) against all available primary sources. The auditor's conclusions were checked item-by-item against the frozen preregistration v1.4.0-AC11, the canonical RC2 source code at commit `fb1ff3a41f49b7eb9f1ecca08c8639d648471d25`, the D10 decision documents, and the 153/148 reconciliation evidence.

**Summary of adjudication outcomes:**

| Adjudication | Auditor position | OpenCode verdict | Primary-source basis |
|---|---|---|---|
| F1 — Option A amendment | COMPATIBLE ONLY AFTER FORMAL AMENDMENT | **CONFIRMED** | Prereg Element 20 (L74), line 262; §16 items 3, 7, 8; §19; §20; `comp_seed`/`derive_dgp_seed` source |
| F2 — M-10 → H reclassification | M-10 should be H, not M | **CONFIRMED** | 148 verified from source; D6 153 unsupported; Stage 18 line numbers contradicted; Layer 1 task sets independent of 153/148 |
| F3 — Omitted mandatory checks | Hash verification, test_manifest_gate.py, self-audit, clean-room reproduction omitted | **CONFIRMED** | Prereg §14, §15, §16 items 5–6; `test_manifest_gate.py` referenced in §14 |
| F4 — Layer 1 dependency graph | Unnecessary serialization; L1-6 should not block L1-7; L1-2/3/4 parallelizable | **CONFIRMED** | Path dependency analysis against step prerequisites |
| F5 — AC-P6 × subsampling basis | §3.7 extension to AC-P6 is inference, not explicit clause | **CONFIRMED** | Prereg §3.7 names AC-N6/N8/N12 only; AC-P6 delegation to AC-N8 is inferred |

**Final Option A verdict:** `OPTION A: COMPATIBLE ONLY AFTER FORMAL AMENDMENT` — the frozen preregistration is silent on beta-level seed sharing (unspecified ≠ permitted), and retaining CRN while claiming the AC-11 confirmatory endpoint requires an explicit, governed interpretation recorded as a formal amendment/addendum to v1.4.0-AC11. The amendment need not change `comp_seed`; it must codify the dependence interpretation and clarify multiplicity.

**Documents corrected:** `AC11_D10_UNIFIED_OWNER_DECISION_MATRIX.md`, `AC11_D10_MINIMUM_COMPLETION_PATH.md`, `AC11_D10_OWNER_DECISION_DRAFT.md`, `AC11_D10_SEED_DECISION_MATRIX.md`. No frozen source, no governance file, no Owner Decisions Log D1–D9 was modified.

---

## 2. Source inventory and limitations

### 2.1 Sources inspected (all read-only)

| # | Source | Role | Identity / status |
|---|---|---|---|
| 1 | `AC11_D10_INDEPENDENT_MATRIX_AUDIT.md` | Independent audit under adjudication | Read-only; NOT modified |
| 2 | `AC11_D10_UNIFIED_OWNER_DECISION_MATRIX.md` | D10 decision matrix (23 issues) | Corrected in this adjudication |
| 3 | `AC11_D10_MINIMUM_COMPLETION_PATH.md` | D10 completion path (Layers 1–3) | Corrected in this adjudication |
| 4 | `AC11_D10_OWNER_DECISION_DRAFT.md` | D10 draft owner decisions | Corrected in this adjudication |
| 5 | `AC11_D10_SEED_DECISION_MATRIX.md` | D10 seed design decision matrix | Corrected in this adjudication |
| 6 | `AC11_D10_OPTION_B_IDENTITY_CONSISTENCY_CHECK.md` | Option B injectivity check | Read-only; referenced |
| 7 | `AC11_D10_OPTION_C_FEASIBILITY_ASSESSMENT.md` | Option C feasibility | Read-only; referenced |
| 8 | `AC11_D10_153_VS_148_RECONCILIATION.md` | 153 vs 148 provenance | Read-only; referenced |
| 9 | `AC11_D10_BASH_AUDIT_INTEGRATION.md` | Independent Bash audit integration | Read-only; referenced |
| 10 | Frozen preregistration v1.4.0-AC11 | Normative protocol | LF SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`; read-only; NOT modified |
| 11 | Canonical RC2 source tree | `comp_seed`, `derive_dgp_seed`, task builders | Commit `fb1ff3a41f49b7eb9f1ecca08c8639d648471d25`; read-only; NOT modified |
| 12 | Owner Decisions Log D1–D9 | Authoritative governance decisions | Git blob `337bae45428ce7e3ca09e20cca56c5bc576d2aaf`; NOT directly inspected as local file; NOT modified |

### 2.2 Limitations explicitly recorded

1. **Owner Decisions Log not directly inspected.** The log (git blob `337bae45…`) was not available as a local file during this adjudication. Its D1–D9-only status and append-only property are known through `TRACK_G_DECISIONS.md` and `AC11_D10_OWNER_DECISION_DRAFT.md` §3, not through direct inspection of the blob. This is a **missing source** — status: NOT VERIFIABLE from direct inspection.

2. **V1_3_0 preregistration absent locally.** The runner references `AC11_PREREGISTRATION_V1_3_0_AC11.md` (serial L1154, parallel L1902), but the V1_3_0 file is absent from all local roots. Its content cannot be verified. Status: NOT VERIFIABLE (correctly noted by the matrix and audit).

3. **"Effective ~65 independent tests" is descriptive, not preregistered.** The number 65 is a deterministic count of unique `(dgp_id, method_name)` seed identities for positive pairs. Frozen v1.4.0 §10 states that the multiplicity policy's applicability to AC-11 CI-coverage acceptance "is not established and is not silently imported." Using ~65 for multiplicity correction is **not legitimate under frozen v1.4.0** without a preregistered multiplicity rule.

4. **No prohibited computation was performed.** All analysis in this adjudication is static inspection, deterministic arithmetic, and document comparison. No code was executed, no RNG was consumed, no statistical simulation was run.

---

## 3. F1–F5 adjudication table

### F1 — Option A and the necessity of amendment

| Auditor claim | OpenCode verdict | Primary-source evidence | Correction made | Residual uncertainty |
|---|---|---|---|---|
| Frozen v1.4.0 includes `beta1` in task identity | **CONFIRMED** | Prereg line 262: "Task identity is the canonical 4-tuple (dgp_id, kind, beta1_true, method_name)"; `ac11_runner_common.py` L49–66 `TASK_IDENTITY_FIELDS = ("dgp_id", "kind", "beta1_true", "method_name")` | None needed | None |
| `comp_seed` accepts `beta1_true` via `btag`; `derive_dgp_seed` accepts no beta | **CONFIRMED (canonical RC2)** | `run_ac11_confirmatory.py` L239–253 `comp_seed(series_seed, dgp_id, method_name, beta1_true=0.0)` with `btag = int(round(beta1_true × 1000))`; L187–189 `derive_dgp_seed(base_seed, tag)` no beta | None needed | None |
| Frozen v1.4.0 is silent on beta-level seed sharing (unspecified, not permitted) | **CONFIRMED** | Element 20 (L74) defines comp_seed without beta; line 262 task identity includes beta1; no clause states whether effect levels share or must not share a seed; §10 says multiplicity policy applicability "is not established and is not silently imported" | Documented in M-09 and D10-M-09 | Whether "amendment" vs "addendum/interpretation record" is the correct governance vehicle — NOT VERIFIABLE from local evidence (governance amendment procedures not present locally) |
| §16 COMPLETED criteria assume independent evidence units | **PARTIALLY CONFIRMED** | §16 item 3: "Both Confirmatory A and Confirmatory B computed — two independent series"; item 7: "HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP combination"; item 8: "Genuine failures documented as blockers, not forced to PASS"; items 1–2: per-cell coverage within MC CI | None needed | None |
| §16 requires independence between beta levels within a series | **CONTRADICTED** | No clause in §15–16 requires per-effect-level independence within a series. Item 3 requires series-level independence (A vs B), not beta-level independence within a series | Clarified in F1 response Q4 and Q8 | None |
| "Effective ~65 independent tests" for multiplicity | **NOT PREREGISTERED — descriptive only** | 65 is the count of unique `(dgp_id, method_name)` pairs for positive DGPs. §10: multiplicity policy applicability to AC-11 CI-coverage acceptance is not established. | Documented as NOT legitimate for multiplicity under frozen v1.4.0 | None |

#### F1 detailed responses to the eight mandated questions

**Q1. What does beta mean in canonical task identity and how does it relate to random seed identity?**

Beta (`beta1_true`) is element 4 of the canonical 4-tuple task identity `(dgp_id, kind, beta1_true, method_name)` per prereg line 262 and `ac11_runner_common.py` L49–66. It distinguishes task identities across effect levels (0.10, 0.20, 0.40). However, beta is **not** passed to `comp_seed` or `derive_dgp_seed`. Therefore task identity and seed identity operate at different units: the task identity distinguishes beta levels, but the seed identity collapses them. For the 65 positive `(dgp_id, method_name)` pairs, all three beta levels map to the same `comp_seed` value and the same `derive_dgp_seed` value — 195 task identities → 65 bootstrap seed values → 130 additional assignments beyond the first assignment for each of the 65 identities (195 − 65 = 130). Seed reuse does not make these 130 assignments nonexistent, automatically invalid, or computationally redundant; each of the 195 tasks remains a separately computed task execution.

**Q2. Is absence of beta in seed functions a violation of frozen protocol or mere underspecification?**

It is **underspecification, not a violation**. Element 20 (L74) defines `comp_seed` without a beta term, described as "independent per (series, DGP, method)". Line 262 defines task identity including beta1. These two statements coexist without logical contradiction: the protocol defines a seed scheme that does not use beta, and a task identity that includes beta. The protocol never states whether effect-level seed sharing is intentional or a defect. Silence is neither permission nor prohibition; it is an interpretive gap that must be governed before confirmatory use.

**Q3. Which §16 items require independent data/replications, and which require only per-cell coverage?**

| §16 item | Requirement type | Independent data needed? |
|---|---|---|
| 1 | CI coverage computed for HAC AND bootstrap AND wild-bootstrap on all size-valid DGPs | No — per-cell coverage evaluation |
| 2 | All three confidence levels within MC CI of nominal for each passing method×DGP | No — per-cell coverage evaluation |
| 3 | Both Confirmatory A and Confirmatory B computed — two independent series | **Yes** — Series A and Series B must be independent (distinct seeds 555774268 vs 2026112704) |
| 4 | Methods and parameters fixed before confirmatory calculation | No — governance/pre-registration |
| 5 | SHA-256 of preregistration fixed before confirmatory calculations | No — integrity fixation |
| 6 | Independent self-audit confirms implementation correctness | No — verification/audit activity |
| 7 | HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP combination | No — per-cell results aggregated to family level; does not require beta-level independence |
| 8 | Genuine failures (subsampling family, AC-N12/AC-P10) documented as blockers with evidence, not forced to PASS | No — documentation requirement |
| 9 | Reading B selection for AC-N12/AC-P10 recorded and honored | No — documentation requirement |

**Q4. Is there a direct requirement in §15–16 for independence between different beta-level tasks?**

**No.** §15 (independent reproduction rules) addresses clean-room reproduction by a separate reviewer and serial-vs-parallel equivalence. §16 item 3 requires two independent **series** (A vs B), not independent beta levels within a series. No clause in §15–16 states that the three positive effect levels within a series must be independent of each other. CRN across beta levels does not violate the two-series requirement (Series A seed 555774268 vs Series B seed 2026112704 are distinct, cross-series disjointness verified `|A ∩ B| = 0`).

**Q5. What does "effective ~65 independent tests" mean? Is it legitimate for multiplicity correction?**

"Effective ~65 independent tests" is the auditor's descriptive characterization of the fact that 195 positive task identities (65 pairs × 3 beta levels) use **distinct bootstrap seed values** (via `btag` in `comp_seed`) but **share 65 DGP data seed values** (via `derive_dgp_seed`, no beta input), so they are not statistically independent units for cross-beta inference — dependence arises through shared DGP data noise, not a shared bootstrap stream. The number 65 is a **deterministic seed-identity count**, not a preregistered multiplicity denominator.

**It is NOT legitimate to use ~65 for multiplicity correction under frozen v1.4.0.** Prereg §10 states: "The Holm-Bonferroni policy of v1.1.0-FIXED §13 applies to the original Validation A/B detection family; its applicability to the AC-11 CI-coverage acceptance family is not established and is not silently imported." No multiplicity-control strategy is preregistered for AC-11 CI-coverage acceptance. Using 65 (or 195, or any other number) for multiplicity would require a new preregistered rule via governed amendment.

**Q6. Do these five numbers differ?**

| Concept | Count | Definition | Are they the same? |
|---|---|---|---|
| Task assignments | 278 | Raw task identities (4-tuples: dgp_id, kind, beta1, method) | No — distinct from seed identities |
| Unique seed identities | 148 `(dgp_id, method_name)` pairs; up to 195 distinct bootstrap seeds for positive controls via `btag`; 65 shared DGP data seeds | Unique `(dgp_id, method_name)` pairs per series (83 negative + 65 positive); canonical `comp_seed` includes `btag` → bootstrap seeds distinct per beta; `derive_dgp_seed` no beta → DGP data seeds shared | `comp_seed` injective over `(dgp_id, method_name, beta1)` via `btag` | No — seed-identity count, not preregistered multiplicity denominator |
| RNG-consuming identities | 117 | 148 − 31 HAC pairs (HAC computes comp_seed but never passes to `default_rng`) | No — subset of seed identities |
| Statistically independent units | NOT SPECIFIED | Series A and B are independent (verified `|A ∩ B| = 0`); beta levels within a series share seeds → dependence; the number of independent cross-beta units per series is not preregistered | No — not equal to 148, 117, or any other count above |
| Hypotheses/comparisons for multiplicity | NOT SPECIFIED | No multiplicity-control strategy preregistered for AC-11 CI-coverage acceptance (§10) | No — not defined in protocol |

**Q7. Are Series A and Series B independent series?**

**Yes, at the series level only.** Frozen prereg §11, §12, and §16 item 3 require Confirmatory A (seed 555774268) and Confirmatory B (seed 2026112704) as two independent series with distinct fresh/reserved seeds. Cross-series seed disjointness is structurally guaranteed and verified: `|A ∩ B| = 0`, with a cyclic distance margin of 551,379,946 vs maximum offset span of 19,021. Independence is asserted **at the series level**, not at the beta-level-within-series level. The three positive effect levels within a series are strongly dependent (CRN + shared data noise) and must not be counted as independent evidence.

**Q8. Can Option A preserve per-cell absolute coverage validity but require amendment for stronger claims?**

**Yes.** Per-cell absolute coverage (`p̂ = covered / n_rep`, MC SE = `sqrt(p(1−p)/10000)`) is unaffected by CRN — verified in Option C assessment §4.5 and §8.2 ("CRN does NOT reduce Var(level)"). Option A preserves per-cell PASS/FAIL validity. However, any claim that (a) the three beta levels provide independent confirmatory evidence, (b) 195 positive tasks are independent for multiplicity purposes, or (c) cross-beta contrasts are part of the confirmatory estimand, requires an explicit governed interpretation/amendment. None of these is in frozen v1.4.0.

#### F1 final verdict

**`OPTION A: COMPATIBLE ONLY AFTER FORMAL AMENDMENT`**

The amendment is minimal: it does not change `comp_seed` or `derive_dgp_seed`. It must (a) record CRN acceptance as intentional, (b) state that the three positive effect levels are dependent (not independent evidence), (c) specify that multiplicity/family-level claims do not treat 195 tasks as independent (no ~65 or 195 multiplicity rule is preregistered), and (d) confirm COMPLETED criteria are evaluated per-cell with Series A and Series B as independent series. Without this codification, Option A is an undocumented interpretation of a silent protocol, which governance §19 and §20 does not permit.

---

### F2 — M-10 or H (153 vs 148 classification)

| Auditor claim | OpenCode verdict | Primary-source evidence | Correction made | Residual uncertainty |
|---|---|---|---|---|
| 153 is D6's documented count, unsupported by enumeration | **CONFIRMED** | D6 line 117: "153 compute cells each; cross-series value spaces fully disjoint"; no itemized 153-cell enumeration exists in any local artifact, repository version, or committed file | None needed | Origin of 153 is genuinely unresolved — missing 2026-11-29 D6 seed-verification script/console output |
| Canonical `comp_seed` yields 278 distinct computation seeds per series via `btag`; 148 is the unique `(dgp_id, method_name)` pair count | **CONFIRMED** | Canonical RC2 `comp_seed(series_seed, dgp_id, method_name, beta1_true=0.0)` with `btag = int(round(beta1_true × 1000))` produces one computation seed per task identity = 278 unique values per series (83 negative + 195 positive); 148 is the unique `(dgp_id, method_name)` pair count; 0 within-series collisions; `|A ∩ B| = 0` | None needed | None |
| Stage 18 `serial:126/parallel:153` are source line numbers, not compute counts | **CONFIRMED — CONTRADICTED** | `run_ac11_confirmatory.py` L126 contains `"confirm_A": 2026112703,`; `run_ac11_confirmatory_parallel.py` L153 contains `"confirm_A": 2026112703,`; Stage 18 file first committed 2026-12-03, after D6's "153 compute cells" wording (2026-11-29, commit `5ed1f89`) | None needed | None |
| 153/148 discrepancy does not block Layer 1 task-set approval | **CONFIRMED** | Task sets (278/275/211/188/64/23/3) independently verified from `DGP_SIZE_VALID_CI` source map; 153 vs 148 does not affect these counts | None needed | None |
| 153/148 blocks Layer 2 seed provenance | **CONFIRMED** | Canonical `comp_seed` produces 278 distinct computation seeds per series via `btag`; D6's 153 cannot be verified; 148 is the unique pair count. Seed-provenance statement ("153 compute cells each; cross-series value spaces fully disjoint") cannot be verified as written | None needed | None |
| M-10 classification as M is incorrect; should be H | **CONFIRMED** | Matrix's own item-by-item audit (§4, M-10) admits: "Blocks Layer 1: No"; "Blocks original AC-11 acceptance objective: No for Layer 1 approval"; yet still classifies M. M category means "Must be resolved before the original AC-11 protocol can be validly approved" — but M-10 does not block the original acceptance objective | **Reclassify M-10 from M to H** with Layer 2 secondary impact (seed provenance verification via erratum) | None |

**F2 conclusion:** M-10 is correctly reclassified from **M** to **H** (historical/documentary). The 153/148 discrepancy is documentary, not a precondition of the original AC-11 acceptance objective. It blocks Layer 2 (seed provenance verification) only, closable by append-only owner erratum without reconstructing the missing 153 artifact. The matrix's own analysis contradicts its M classification.

---

### F3 — Missing checks in Minimum Completion Path

| Mandatory check | Normative source | Input | Expected result | Layer/stage | RNG/statistical compute? | Can run before Layer 3? | Acceptance artifact |
|---|---|---|---|---|---|---|---|
| SHA-256 verification of preregistration | Prereg §14, §16 item 5 | Preregistration document v1.4.0-AC11 | Hash matches recorded `F79AFAF…5EA2E` | Layer 1 (L1-5) / Layer 2 (L2-5) | Deterministic hashing (not statistical) | Yes — read-only, no RNG | Recorded SHA-256 fixation |
| SHA-256 verification of source code | Prereg §14 ("code SHA-256 manifest matches actual RC2 source files") | 8 RC2 source files | Hashes match `code\SHA256_MANIFEST.json` | Layer 2 (L2-5) | Deterministic hashing | Yes — read-only, no RNG | Source manifest + release lock |
| `test_manifest_gate.py` execution | Prereg §14 ("verified by `test_manifest_gate.py`") | RC2 source files + manifest | Manifest verification passes | Layer 2 (new step) | Programmatic test (no statistical simulation) | Yes — static verification | Test execution result |
| Independent self-audit | Prereg §16 item 6 ("Independent self-audit confirms implementation correctness") | Code, formulas, seed derivation, task builders | Implementation correctness confirmed | Layer 2 (new step) | Code inspection + possibly test execution | Yes — no confirmatory simulation | Self-audit report |
| Clean-room reproduction | Prereg §15 ("Clean-room independent reproduction by a separate reviewer/auditor") | Preregistration, source code, results | Independent re-verification | Layer 2 / post-Layer 2 | Independent recomputation | Yes — separate reviewer, not D10 execution | Clean-room reproduction report |

**F3 conclusion:** The Minimum Completion Path incorrectly states "No statistical computation is required at any D10 decision stage" and "Total D10 statistical computation: NONE." While no *statistical simulation* is required, the path omits four mandatory deterministic/programmatic verification steps (SHA-256 hash verification, `test_manifest_gate.py`, independent self-audit, clean-room reproduction) that prereg §14, §15, and §16 items 5–6 require. These must be added as Layer 2 steps (or Layer 1 for preregistration hash fixation). They are not "statistical computation" in the Monte Carlo sense, but they are mandatory computations/tests.

---

### F4 — Layer 1 dependency graph

| Auditor claim | OpenCode verdict | Primary-source evidence | Correction made | Residual uncertainty |
|---|---|---|---|---|
| L1-2, L1-3, L1-4 depend only on L1-1 and can be parallel | **CONFIRMED** | L1-2 prerequisite: L1-1; L1-3 prerequisite: L1-1; L1-4 prerequisite: L1-1 (path §3 steps L1-2 through L1-4) | Parallelize L1-2, L1-3, L1-4 | None |
| L1-6 should not block L1-7 | **CONFIRMED** | L1-6 (153/148 erratum) has "Prerequisite: None (independent of task-set counts)"; L1-7 (seed design) depends on prereg Element 20 and the owner's Option A/B choice, not on the 153/148 documentary erratum | Remove L1-6 as prerequisite for L1-7; L1-6 independent | None |
| Path not strictly minimal | **CONFIRMED** | Unnecessary serialization: serial chain L1-1→L1-2→L1-3→L1-4→L1-5→L1-6→L1-7→L1-8 when L1-2/3/4 are parallelizable and L1-6 is independent | Revise dependency graph | None |
| Layer 1 ≠ execution authorization | **CONFIRMED** | Path §1: "Layer 1 approval does NOT authorize execution"; §6 gate summary | No change needed | None |
| Layer 2 ≠ execution authorization | **CONFIRMED** | Path §4: "Layer 2 does NOT authorize execution. Layer 3 remains independently blocked." | No change needed | None |

**F4 conclusion:** The dependency graph contains unnecessary serialization. L1-6 (documentary erratum) is independent of L1-7 (seed design decision). L1-2, L1-3, L1-4 all depend only on L1-1 and can be executed in parallel. The path must be revised to reflect only evidence-backed dependencies.

---

### F5 — AC-P6 × subsampling (§3.7 scope)

| Auditor claim | OpenCode verdict | Primary-source evidence | Correction made | Residual uncertainty |
|---|---|---|---|---|
| §3.7 names AC-N6, AC-N8, AC-N12 (not AC-P6) | **CONFIRMED** | Prereg §3.7 line 125: "subsampling_studentized … Simple structures only; NOT AC-N6, AC-N8, AC-N12 at n=300" | None needed | None |
| AC-P6 delegates to `dgp_AC_N8_heavy_tails` | **CONFIRMED** | `dgp_ac.py`: `dgp_AC_P6_heavy_tails` delegates to heavy-tail generator (df=5); AC-P6 inherits AC-N8's heavy-tail structure | None needed | None |
| Extending §3.7 to AC-P6 is inference, not explicit clause | **CONFIRMED** | §3.7 does not mention AC-P6. The exclusion of AC-P6 subsampling is inferred from: (a) AC-P6 delegates to AC-N8 generator, (b) §3.7 excludes AC-N8. This is a reasonable inference but NOT an explicit preregistration clause. | Flag M-04 basis as owner interpretation; do not present 275 as undisputed protocol-defined denominator | Whether owner will accept AC-P6 subsampling as intentional diagnostic (genuine owner choice, not protocol-mandated) |
| M-04 classification M is defensible | **PARTIALLY CONFIRMED** | The 3 AC-P6 × subsampling entries have unclear acceptance status; owner classification is genuinely required. But the reasoning (§3.7 applied to AC-P6) is inferred, not explicit. | Keep M-04 as M with clarified inferred basis | None |

**F5 conclusion:** M-04 remains M (mandatory — owner must classify the 3 entries), but the basis must be explicitly stated as owner interpretation of §3.7 logic extended to AC-P6, not as an explicit preregistration clause. The denominator 275 (278 − 3 AC-P6×subsampling) is **not** undisputed protocol-defined; it depends on the owner's M-04 decision.

---

### F6 — Source identity / SHA-256 discrepancy (canonical `ddb5e58c…` vs D10-recorded `f9601335…`)

| Auditor claim | OpenCode verdict | Primary-source evidence | Correction made | Residual uncertainty |
|---|---|---|---|---|
| D10-recorded `run_ac11_confirmatory.py` hash `f9601335…` is canonical | **REJECTED for canonical source** | `f9601335…` matches only `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/run_ac11_confirmatory.py` (V1_3_0-based, `comp_seed` WITHOUT `beta1_true`, seed `confirm_A = 2026112703`) | Canonical source hash is `ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f` (`AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory.py`), verified by repository `AC11_SOURCE_MANIFEST_SHA256.json` and `AC11_REVIEW_HANDOFF_INDEX.md` FILE 018 | Commit `fb1ff3a4…` cited by D10 not found in any local git repo; canonical identity by content hash only |
| Canonical `comp_seed` has no beta input | **REJECTED** | Canonical `run_ac11_confirmatory.py` lines 239–253: `comp_seed(series_seed, dgp_id, method_name, beta1_true=0.0)` with `btag`; all 9 call sites pass `cfg["beta1_true"]` | D10 Seed Decision Matrix §2.1 and Formal Amendment Draft §3.1 corrected | None |
| Canonical runner references V1_3_0 preregistration | **REJECTED for canonical source** | Canonical `CONFIG["preregistration_filename"] = "AC11_PREREGISTRATION_V1_4_0_AC11.md"` (L158), used at L1393; V1_4_0 file exists, hash `f79afaf6…` verified | D10 Unified Matrix M-06 corrected as stale-copy artifact | None |
| D10 hash `f9601335…` vs canonical `ddb5e58c…` | **Different file copies / revisions** | All three `run_ac11_confirmatory.py` copies have distinct hashes (`f9601335…`, `ddb5e58c…`, `d98c0bde…`); content differs (beta1 param, prereg string, seed value), not line endings | Historical `f9601335…` preserved as superseded; canonical `ddb5e58c…` recorded; `f9601335…` annotated as stale-copy artifact | None |

**F6 conclusion:** The D10 documents were prepared against a stale, non-canonical copy of `run_ac11_confirmatory.py` (hash `f9601335…`). The canonical source (hash `ddb5e58c…`) differs in exactly the respects D10 got wrong: `comp_seed` accepts `beta1_true` (distinct bootstrap seeds per beta), and the runner references frozen v1.4.0 (not V1_3_0). Source identity is established by the repository's own SHA-256 source manifest and handoff index, not by a locally verifiable commit SHA.

---

## 4. Final Option A compatibility verdict

**`OPTION A: COMPATIBLE ONLY AFTER FORMAL AMENDMENT`**

**Justification:**

1. **Frozen v1.4.0 is silent on beta-level seed sharing.** Element 20 (L74) defines `comp_seed` without beta; line 262 defines task identity with beta. The protocol never states whether effect levels share or must not share a seed. Silence is not permission (§19 prohibits silent changes; §20 requires governance preconditions).

2. **Per-cell absolute coverage is preserved under Option A.** `p̂ = covered / n_rep` with MC SE = `sqrt(p(1−p)/10000)` is unchanged by CRN. Per-cell PASS/FAIL (§16 items 1–2) is valid.

3. **Series-level independence is preserved.** Series A (555774268) and Series B (2026112704) are distinct; cross-series disjointness verified `|A ∩ B| = 0`. §16 item 3 (two independent series) is satisfied.

4. **Beta-level dependence is not addressed.** The three positive effect levels within a series share bootstrap seed and DGP data seed → strongly dependent. §16 does not require beta-level independence, but any claim that the three levels provide independent evidence, or any multiplicity correction treating 195 tasks as independent, is invalid without codification.

5. **"Effective ~65 independent tests" is not preregistered.** §10: multiplicity policy applicability to AC-11 CI-coverage acceptance "is not established and is not silently imported." Using 65 for multiplicity requires amendment.

6. **The amendment is minimal.** It does not change `comp_seed` or `derive_dgp_seed`. It codifies: (a) CRN acceptance as intentional, (b) beta-level dependence (not independent evidence), (c) no unpreregistered multiplicity rule (neither 65 nor 195), (d) COMPLETED criteria evaluated per-cell with Series A/B as independent series.

**Conditions for Option A compatibility:**
1. Owner records CRN acceptance as a formal preregistration amendment/addendum to v1.4.0-AC11.
2. The amendment explicitly states the three positive effect levels are dependent, not independent evidence.
3. No multiplicity rule (~65 or 195) is asserted as preregistered; any multiplicity control requires separate amendment.
4. COMPLETED criteria (per-cell PASS, family ≥1 passing, two independent Series A/B) are evaluated accordingly.
5. Runner repointed to v1.4.0 (M-06) and release lock regenerated (M-07) so implementation matches the amended protocol.

---

## 5. Exact interpretation of seed identities, task assignments, RNG-consuming identities, independent units, and multiplicity hypotheses

| Concept | Count | Definition | Source | Multiplicity use under frozen v1.4.0? |
|---|---|---|---|---|
| Task assignments | 278 | Raw task identities (4-tuples: dgp_id, kind, beta1_true, method_name) | `DGP_SIZE_VALID_CI` lines 237–550; `ac11_runner_common.py` L49–66 | No — task count, not hypothesis count |
| Unique seed identities | 148 `(dgp_id, method_name)` pairs; up to 195 distinct bootstrap seeds for positive controls via `btag`; 65 shared DGP data seeds | Unique `(dgp_id, method_name)` pairs per series (83 negative + 65 positive); canonical `comp_seed` includes `btag` → bootstrap seeds distinct per beta; `derive_dgp_seed` no beta → DGP data seeds shared | `comp_seed` injective over `(dgp_id, method_name, beta1)` via `btag` | No — seed-identity count, not preregistered multiplicity denominator |
| RNG-consuming identities | 117 | 148 − 31 HAC pairs (HAC computes comp_seed but never passes to `default_rng`) | `compute_ci_coverage_for_dgp_method` HAC branches (no RNG) | No — subset of seed identities |
| Statistically independent units | NOT SPECIFIED | Series A and B independent (verified `|A ∩ B| = 0`); beta levels within a series share seeds → dependence; number of independent cross-beta units per series not preregistered | §11, §12, §16 item 3 | Not defined — no preregistered multiplicity rule (§10) |
| Hypotheses/comparisons for multiplicity | NOT SPECIFIED | No multiplicity-control strategy preregistered for AC-11 CI-coverage acceptance | §10: "applicability … is not established and is not silently imported" | **Cannot use any number (65, 148, 195, 278) for multiplicity without amendment** |

**Key distinction:** 148 distinct seed identities is a deterministic seed-allocation property. It is **not** "148 independent statistical experiments." Cells in one DGP share one data set; positive-control effect levels share both bootstrap seed and data noise across beta levels (CRN + shared data noise). Different numeric seed values do **not** imply statistical independence when structural components (n=300, n_rep=10,000, same estimator, same nominal levels, same KV critical-value simulation seed 2026112301) are shared.

---

## 6. Revised 23-issue classification table with blocking layers

| ID | Issue / decision | Primary class | Blocking layer | Original AC-11 required? | Correction vs matrix | Primary-source basis |
|---|---|---|---|---|---|---|
| M-01 | Normative task denominator (278/275/211/188) | M | Layer 1, Layer 2 | Yes | Keep M; note AC-P6×subsampling "inapplicable" extension of §3.7 is inferred, not explicit | §2 L59, §3.7, §5.2, §6, §16; D1–D9 do not define denominator (I1=NO) |
| M-02 | beta1=0.10 report-only treatment | M | Layer 1, Layer 2 | Yes | Keep M; explicitly grounded in §2 L59 | §2 L59: "β₁=0.10 exploratory (report only)" |
| M-03 | Subsampling execution/reporting/blocker treatment | M | Layer 1, Layer 2 | Yes | Keep M; "No compute" correct for D10 blocker documentation only | §5.2: subsampling family CANNOT BE MET at n=300; §6 item 8 |
| M-04 | AC-P6 × subsampling applicability | M | Layer 1, Layer 2 | Yes | Keep M but flag: §3.7 extension to AC-P6 is inference (names AC-N6/N8/N12 only), not explicit clause | §3.7 line 125; `dgp_ac.py` AC-P6 → `dgp_AC_N8_heavy_tails` |
| M-05 | Exact manifest + serialization/hash | M | Layer 1, Layer 2 | Yes | Keep M | §14, §16 item 5; no manifest in prereg |
| M-06 | Runner v1.3.0 → v1.4.0 reference | M | Layer 2 | Yes | Keep M | Runner L1154/L1902; V1_3_0 absent locally |
| M-07 | Task-builder filters (report-only + subsampling) | M | Layer 2 | Yes | Keep M | `build_full_compute_list` L118–132: no beta1=0.10 or subsampling filter |
| M-08 | Provenance/resume fail-closed | M | Layer 2 | Yes | Keep M | `ac11_runner_common.py` L139–164; prereg hash mismatch → REJECT |
| M-09 | Beta-level seed reuse / CRN (Option A vs B) | M | Layer 2 | Yes | Keep M; protocol silent; owner must choose | Element 20 L74; line 262; `comp_seed` accepts `beta1_true` via `btag`; `derive_dgp_seed` no beta |
| M-10 | 153 vs 148 seed provenance | **H** (was M) | **Layer 2 only** | **No** for original acceptance objective; **Yes** as Layer 2 precondition | **Reclassified M → H**: documentary, not precondition of original AC-11 acceptance; closable by erratum | comp_seed → 148 verified; D6 153 unsupported; Stage 18 line numbers contradicted |
| R-01 | Option C two-mode design | R | None (deferred) | No | Keep R | §1: not required for original AC-11 |
| R-02 | Per-effect-level independence via `derive_dgp_seed` | R | Layer 2 (conditional) | No | Keep R; conditional on Option B + independence goal | §5.2: both `comp_seed` AND `derive_dgp_seed` needed for full independence |
| R-03 | Replication ID / multiple replications | R | None (deferred) | No | Keep R | Not in v1.4.0 |
| R-04 | Multiplicity control strategy | R | None (not required) | No | Keep R | §10: not established for AC-11 acceptance |
| R-05 | Wall-clock benchmarking | R | None | No | Keep R | Not required for AC-11 |
| H-01 | Historical origin of D6's 153 | H | Layer 2 (indirect, via M-10) | No | Keep H | D6 line 117; no enumeration exists |
| H-02 | Missing 2026-11-29 verification process | H | None (document as missing) | No | Keep H | Bash audit §4; missing artifact |
| H-03 | Authority to supersede D6's 153 | H | Layer 2 (via M-10) | No | Keep H (partially confirmed — log not directly inspected) | Append-only log; TRACK_G_DECISIONS.md §2 |
| G-01 | STOP file present | G | Layer 3 | Yes | Keep G | `user_data/autonomous_stop.txt`; prereg §20 |
| G-02 | Research Status PAUSED | G | Layer 3 | Yes | Keep G | prereg §20 L366 |
| G-03 | can_run_confirmatory = NOT ALLOW | G | Layer 3 | Yes | Keep G | prereg §20 L368 |
| G-04 | D9 critic signoff PENDING | G | Layer 3 | Yes | Keep G | prereg §20 L369; D9 |
| G-05 | No D10 entry in Owner Decisions Log | G | Layer 1 (recording), Layer 3 (recognition) | Yes | Keep G | Log contains D1–D9 only; no D10 |

**Category totals after correction:** M = 9, R = 5, H = 4, G = 5. Total = 23 issues. (M-10 moved from M to H.)

**Key distinction maintained throughout:** Issue class (M/R/H/G) reflects the nature of the requirement; blocking layer reflects the stage at which the issue blocks work. These are different characteristics. E.g., M-10 is H (historical in nature) but blocks Layer 2 (seed provenance).

---

## 7. Revised Layer 1/2/3 dependency graph and completion path

### 7.1 Revised dependency graph

#### Layer 1 — Protocol and task approval (owner decisions only)

```
L1-1 (task denominator) 
  ├─→ L1-2 (report-only)        [parallel, depends only on L1-1]
  ├─→ L1-3 (subsampling blocker) [parallel, depends only on L1-1]
  ├─→ L1-4 (AC-P6 applicability)  [parallel, depends only on L1-1]
  ├─→ L1-5 (manifest hash)       [depends on L1-1…L1-4]
  ├─→ L1-6 (153/148 erratum)     [INDEPENDENT — no prerequisite; NOT a prerequisite for L1-7]
  └─→ L1-7 (Option A vs B)       [depends on L1-1; NOT on L1-6]
       └─→ L1-8 (record D10 in log) [depends on L1-1…L1-7]
```

**Changes from original path:**
- L1-2, L1-3, L1-4 are parallelized (all depend only on L1-1).
- L1-6 is removed as a prerequisite for L1-7 (L1-7 depends only on L1-1; L1-6 is independent documentary work).
- L1-5 depends on all classifications (L1-1…L1-4).
- L1-8 depends on all prior L1 steps.

**Layer 1 PASS criteria:** All L1-1…L1-8 completed and recorded. Layer 1 does NOT authorize execution.

#### Layer 2 — Implementation readiness (code changes + static verification)

```
L2-1 (runner repoint v1.4.0) ← L1-5 (approved manifest), L1-7 (seed design)
L2-2 (task-builder filters) ← L1-1…L1-4 (classifications), L2-1
L2-3 (seed design implementation) ← L1-7 (Option A: no code change; Option B: code change + prereg amendment)
L2-4 (seed-provenance verification) ← L1-6 (148 adopted), L1-7 (seed design) [parallelizable with L2-3 under Option A]
L2-5 (SHA-256 hash verification + manifest/lock regen) ← L2-1…L2-4
L2-6 (test_manifest_gate.py execution) ← L2-5
L2-7 (independent self-audit) ← L2-5
L2-8 (checkpoint/resume verification) ← L2-5
L2-9 (clean-room reproduction) ← L2-8 (separate reviewer)
```

**New steps added (F3):**
- **L2-5:** SHA-256 hash verification of preregistration, source code, and task manifest (prereg §14, §16 item 5).
- **L2-6:** `test_manifest_gate.py` execution (prereg §14).
- **L2-7:** Independent self-audit / implementation correctness verification (prereg §16 item 6).
- **L2-9:** Clean-room reproduction by separate reviewer (prereg §15).

**Layer 2 PASS criteria:** All L2-1…L2-9 completed. Layer 2 does NOT authorize execution.

#### Layer 3 — Governance authorization (independent of Layers 1–2)

```
L3-1 (STOP) ← [independent; governance owner]
L3-2 (PAUSED lifted) ← L3-1
L3-3 (can_run_confirmatory = ALLOW) ← L3-2
L3-4 (critic APPROVED) ← L3-3
```

**Layer 3 PASS criteria:** All L3-1…L3-4 completed. Layer 3 is independent of Layers 1–2 and blocks execution even if both are complete.

### 7.2 Revised shortest valid completion path

```
L1-1 (task denominator)
  ├─→ L1-2 (report-only)  [parallel]
  ├─→ L1-3 (subsampling blocker)  [parallel]
  └─→ L1-4 (AC-P6 applicability)  [parallel]
       ↓ L1-1…L1-4 complete
L1-5 (manifest hash) ← L1-1…L1-4
L1-6 (153/148 erratum)  [independent]
L1-7 (Option A vs B) ← L1-1  [NOT dependent on L1-6]
L1-8 (record D10 in log) ← L1-1…L1-7
       ↓ Layer 1 PASS (protocol approved — NOT execution)
L2-1 (runner repoint v1.4.0) ← L1-5, L1-7
L2-2 (filters) ← L1-1…L1-4, L2-1
L2-3 (seed design impl.) ← L1-7
L2-4 (seed-provenance verification) ← L1-6, L1-7  [parallel with L2-3 under Option A]
L2-5 (SHA-256 hash verification) ← L2-1…L2-4  [NEW]
L2-6 (test_manifest_gate.py) ← L2-5  [NEW]
L2-7 (independent self-audit) ← L2-5  [NEW]
L2-8 (checkpoint/resume verification) ← L2-5
L2-9 (clean-room reproduction) ← L2-8  [NEW]
       ↓ Layer 2 PASS (implementation ready — NOT execution)
L3-1 (STOP) → L3-2 (PAUSED lifted) → L3-3 (can_run_confirmatory=ALLOW) → L3-4 (critic APPROVED)
       ↓ Layer 3 PASS (execution authorized)
```

### 7.3 Minimalness assessment

**`MINIMAL UNDER DOCUMENTED DEPENDENCIES`** — not `STRICTLY MINIMAL`.

**Justification:** The path cannot be reduced further without removing evidence-backed dependencies:
- L1-1 must precede L1-2…L1-5 (classifications depend on denominator).
- L1-5 must precede L2-1 (runner needs approved manifest).
- L1-7 must precede L2-3 (seed design determines code changes).
- L2-5 must precede L2-6…L2-8 (verification needs corrected hashes).
- L3-1→L3-2→L3-3→L3-4 is sequential by governance design (§20).
- Layer 3 is independent of Layers 1–2.

**Unavoidable non-minimality:** The four new mandatory verification steps (L2-5 through L2-9) are required by prereg §14, §15, §16 items 5–6. They cannot be omitted. The path is minimal given these mandatory dependencies, but not strictly minimal because parallelization opportunities exist (L1-2/3/4; L2-4 with L2-3 under Option A).

**What is NOT in the path (correctly excluded):**
- No confirmatory Monte Carlo runs (blocked by Layer 3 anyway).
- No Option C implementation (deferred, R-01).
- No statistical simulation for multiplicity (not preregistered).
- No Layer 1 → execution shortcut.

**What is prohibited before authorization:**
- Before L1 PASS: no manifest approval, no task-set classification as binding.
- Before L2 PASS: no code changes to `comp_seed`/`derive_dgp_seed` without owner decision (M-09); no execution.
- Before L3 PASS: no confirmatory execution regardless of L1/L2 status (STOP/PAUSED/NOT ALLOW/critic PENDING).

---

## 8. Required deterministic/programmatic checks and their authorization stage

| Check | Normative source | Type | Input | Expected result | Stage | Authorization required | Prohibited until |
|---|---|---|---|---|---|---|---|
| Preregistration SHA-256 verification | §14, §16 item 5 | Deterministic hash | Prereg doc v1.4.0-AC11 | Matches `F79AFAF…5EA2E` | L1-5 / L2-5 | Owner (manifest binding) | L1-5 approval |
| Source code SHA-256 verification | §14 | Deterministic hash | 8 RC2 source files | Match `code\SHA256_MANIFEST.json` | L2-5 | Owner (release lock) | L2-5 |
| Task manifest SHA-256 verification | §14, §16 item 5 | Deterministic hash | Approved task manifest | Matches approved hash | L1-5 / L2-5 | Owner (manifest approval) | L1-5 approval |
| `test_manifest_gate.py` execution | §14 | Programmatic test | RC2 source + manifest | Verification passes | L2-6 | Owner (implementation gate) | L2-5 (manifest hash) |
| Independent self-audit | §16 item 6 | Code inspection + verification | Code, formulas, seed derivation | Implementation correctness confirmed | L2-7 | Owner (implementation readiness) | L2-5 |
| Checkpoint/resume provenance verification | §13 | Programmatic verification | Checkpoint fields vs corrected values | Fail-closed validation passes | L2-8 | Owner | L2-5 |
| Clean-room reproduction | §15 | Independent recomputation | Separate reviewer/auditor | Independent re-verification | L2-9 | Separate reviewer (not D10) | L2-8 |

**Type separation maintained:**
- Deterministic integrity/hash checks: SHA-256 of prereg, source, manifest (no statistical inference).
- Programmatic tests: `test_manifest_gate.py`, checkpoint/resume verification (no statistical simulation).
- Independent reproduction: clean-room by separate reviewer (not D10 execution).
- Statistical/confirmatory computation: NOT required at any D10 stage (blocked by Layer 3; not needed for D10 decisions).

**None of these checks requires RNG-consuming code, Monte Carlo, or statistical simulation.** They are all deterministic or programmatic verification steps that may be performed before Layer 3 without violating the current restrictions.

---

## 9. What remains unresolved and who must decide it

| # | Unresolved item | Nature | Who must decide | Stage |
|---|---|---|---|---|
| 1 | Option A vs Option B (seed design) | **Option A selected by owner** (Dec 05 2026). Protocol silent on beta-level seed sharing; owner selected Option A (retain CRN). Formal amendment/addendum required but NOT yet adopted (amendment draft at `AC11_D10_FORMAL_AMENDMENT_DRAFT.md` — `DRAFT — NOT APPROVED — NOT EFFECTIVE`). Option B not selected; no seed derivation changes authorized. | Project owner (decision made); amendment adoption pending | L1-7 (decision made); amendment pending |
| 2 | AC-P6 × subsampling classification (METHOD_INAPPLICABLE vs intentional diagnostic) | Genuine owner choice; §3.7 extension is inference | Project owner | L1-4 |
| 3 | Whether to execute 23 subsampling tasks (recompute vs document from existing evidence) | Execution decision; blocker already documented in §5.2 | Project owner | L1-3 |
| 4 | Manifest scope and serialization (211 vs alternative; owner approval) | Owner approval required; candidate `task_hash=a94edd78…` not verified | Project owner | L1-5 |
| 5 | Whether formal amendment for Option A is "amendment" vs "addendum/interpretation record" | Governance semantics; procedures not present locally | Project owner + governance | L1-7 (procedural) |
| 6 | STOP file resolution | Governance act outside D10 | Governance owner | L3-1 |
| 7 | Research Status PAUSED → lifted | Governance act outside D10 | Governance owner | L3-2 |
| 8 | `can_run_confirmatory` = ALLOW | Governance act outside D10 | Governance owner | L3-3 |
| 9 | D9 critic signoff = APPROVED | Independent critic (external to D10) | Independent critic | L3-4 |
| 10 | D10 decisions recorded in Owner Decisions Log | Append-only log entry | Project owner | L1-8 |
| 11 | Origin of D6's 153 count | Missing evidence; cannot be reconstructed locally | NOT resolvable locally | H-01/H-02 (document as missing) |
| 12 | Multiplicity control strategy for cross-beta contrasts | Not preregistered; requires amendment | Project owner + governance | Post-AC-11 (R-04) |
| 13 | Option C adoption (if ever) | Post-AC-11 decision | Project owner | Deferred (R-01) |

---

## 10. Files modified and why

### 10.1 `AC11_D10_UNIFIED_OWNER_DECISION_MATRIX.md`

**Changes:**
1. **M-10 row:** Reclassified primary category from M to H. Updated "Blocks original AC-11 acceptance objective" from "No for Layer 1 approval; Yes as a Layer 2 precondition" to "No for original acceptance objective; Layer 2 seed provenance only." Updated category totals (M=9, H=4).
2. **M-01 detailed entry (§5):** Added note that AC-P6×subsampling "inapplicable" extension of §3.7 is inferred, not explicit. Kept M classification.
3. **M-04 detailed entry (§5):** Added explicit note that §3.7 extension to AC-P6 is owner inference (names AC-N6/N8/N12 only), not explicit clause.
4. **M-10 detailed entry (§5):** Reclassified from M to H with Layer 2 secondary impact.
5. **Section 5 corrections table:** Updated M-10 row to reflect reclassification.
6. **Section 9 decision lists:** Removed M-10 from List 1/2 as M; documented as H with Layer 2 impact.
7. **Section 10 self-audit checklist:** Updated to reflect M-10 reclassification.
8. **Section 6 (seed design §6.6–6.8):** Added clarification that "effective ~65 independent tests" is descriptive, not preregistered for multiplicity.

**Changelog note added:** M-10 reclassified from M to H per F2 adjudication; M-01/M-04 basis clarified as inferred per F5; multiplicity ~65 clarified as not preregistered per F1.

### 10.2 `AC11_D10_MINIMUM_COMPLETION_PATH.md`

**Changes:**
1. **Dependency graph (§3, §9):** L1-2, L1-3, L1-4 parallelized (all depend only on L1-1). L1-6 removed as prerequisite for L1-7 (L1-7 independent of L1-6). Revised summary sequence.
2. **Layer 2 steps (§4):** Added L2-5 (SHA-256 hash verification), L2-6 (`test_manifest_gate.py` execution), L2-7 (independent self-audit), L2-9 (clean-room reproduction). L2-8 renumbered from L2-6 (checkpoint/resume).
3. **Compute requirements table (§7):** Clarified that hash verification and programmatic tests are deterministic computation (not "NONE" statistical compute), but no statistical simulation is required.
4. **Decision lists (§8):** M-10 moved from M lists to H category; updated List 1/2 accordingly.
5. **Minimalness claim (§9):** Changed from "approximately minimal" to `MINIMAL UNDER DOCUMENTED DEPENDENCIES` with explicit unavoidable dependencies listed.

**Changelog note added:** F3 missing checks added (L2-5 through L2-9); F4 dependency graph corrected (L1-6 independent of L1-7; L1-2/3/4 parallelized); M-10 reclassified to H.

### 10.3 `AC11_D10_OWNER_DECISION_DRAFT.md`

**Changes:**
1. **Section 8.6 Option A:** Added explicit statement that Option A requires a formal preregistration amendment/addendum (not just documentation), because §19 prohibits silent changes and §20 requires governance preconditions.
2. **Proposed D10-M-09 Option A:** Added amendment requirement to the "Approved" and "Not approved" clauses.
3. **Section 8 (153 vs 148):** Already largely correct; added explicit reclassification note (H, not M).
4. **Section 7 (AC-P6 × subsampling):** Added explicit note that §3.7 extension to AC-P6 is owner inference, not explicit clause.

**Changelog note added:** Option A amendment requirement clarified per F1; M-04 inference basis clarified per F5; 153/148 reclassification noted per F2.

### 10.4 `AC11_D10_SEED_DECISION_MATRIX.md`

**Changes:**
1. **Section 2.2:** Added explicit note that the 130 additional assignments beyond the first are seed reuse (common random numbers), not "extra computations."
2. **Section 3 (Option A):** Added note that Option A requires formal amendment (not just documentation) per F1.
3. **Section 4 (Option B):** Added clarification that 278 identities ≠ 278 numeric seed values without btag; ~65 is descriptive, not preregistered for multiplicity.
4. **Section 9 (interpretation table):** Added row clarifying that no multiplicity number (65, 148, 195, 278) is preregistered for AC-11 CI-coverage acceptance (§10).

**Changelog note added:** Multiplicity ~65 clarified as not preregistered per F1; Option A amendment requirement added per F1.

### 10.5 `AC11_D10_AUDIT_ADJUDICATION_AND_CORRECTIONS.md` (this adjudication report)

**Changes (narrow seed-terminology corrections only, no substantive findings changed):**
1. **§1 F1 Q1:** Replaced "130 redundant task-level seed assignments" with "130 additional assignments beyond the first assignment for each of the 65 identities (195 − 65 = 130)" plus an explicit sentence that seed reuse does not make them nonexistent, automatically invalid, or computationally redundant.
2. **§10 changelog:** Rephrased "130 redundant assignments are seed reuse" to "the 130 additional assignments beyond the first are seed reuse (common random numbers), not 'extra computations.'"

No frozen source, no governance file, no Owner Decisions Log D1–D9, and no independent auditor's report was modified.

### Files NOT modified (and why):
- `AC11_D10_INDEPENDENT_MATRIX_AUDIT.md` — the auditor's report must remain unchanged as the source position.
- Frozen preregistration v1.4.0-AC11 — must not be changed per project constraints.
- Canonical RC2 source code — must not be changed per project constraints.
- Owner Decisions Log D1–D9 — must not be changed per project constraints.
- `AC11_D10_OPTION_B_IDENTITY_CONSISTENCY_CHECK.md` — no substantive errors found; referenced only.
- `AC11_D10_OPTION_C_FEASIBILITY_ASSESSMENT.md` — no substantive errors found; referenced only.
- `AC11_D10_153_VS_148_RECONCILIATION.md` — no substantive errors found; referenced only.
- `AC11_D10_BASH_AUDIT_INTEGRATION.md` — no substantive errors found; referenced only.

---

## 11. Explicit confirmation of unchanged governance state

I confirm that throughout this adjudication:

- Research Status: `PAUSED` — UNCHANGED
- STOP: `PRESENT` — UNCHANGED
- `can_run_confirmatory`: `NOT ALLOW` — UNCHANGED
- D9 critic signoff: `PENDING` — UNCHANGED
- Layer 3: `NOT AUTHORIZED` — UNCHANGED
- AC-11 PASS: `NOT ESTABLISHED` — UNCHANGED
- Frozen preregistration v1.4.0-AC11 (LF SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`) — UNCHANGED
- Canonical RC2 source code at commit `fb1ff3a41f49b7eb9f1ecca08c8639d648471d25` — UNCHANGED
- Owner Decisions Log D1–D9 — NOT modified
- No commits or pushes to GitHub performed
- No STOP file changed
- No governance mutations performed

AC-11 is NOT declared PASS or execution-ready. Layer 1 approval does not authorize execution.

---

## 12. Confirmation that no prohibited computation/test/execution was run

I confirm that during this adjudication:

1. No source code was modified.
2. No frozen v1.4.0-AC11 preregistration was modified.
3. No preregistration changes were made.
4. No Runner changes were made.
5. No ExperimentGate was invoked.
6. No Registry mutations occurred.
7. No STOP file was changed (`user_data/autonomous_stop.txt` untouched).
8. No governance changes were made.
9. No task manifest was created or approved.
10. No confirmatory, diagnostic, development, Monte Carlo, or statistical simulation was run.
11. No RNG-consuming code was executed (deterministic arithmetic only, using read-only source parsing).
12. No commits or pushes to GitHub were performed.
13. No previous D10 document was modified except the corrections listed in Section 10 (the four corrected decision documents plus this adjudication report's narrow seed-terminology corrections in §10.5).
14. The independent audit report (`AC11_D10_INDEPENDENT_MATRIX_AUDIT.md`) was NOT modified.
15. `test_manifest_gate.py` was NOT executed.
16. Clean-room reproduction was NOT performed.
17. Only one new file was created: this adjudication report (`AC11_D10_AUDIT_ADJUDICATION_AND_CORRECTIONS.md`).

All analysis was static inspection, deterministic arithmetic, and document comparison against primary sources.

---

## 13. Internal consistency check

I have re-read this report and compared it against each modified document:

- The M-10 reclassification (M→H) in this report matches the matrix row correction.
- The F1 Option A verdict (`COMPATIBLE ONLY AFTER FORMAL AMENDMENT`) matches the seed matrix and owner decision draft clarifications.
- The F3 missing checks (L2-5 through L2-9) match the completion path additions.
- The F4 dependency graph corrections (L1-6 independent of L1-7; L1-2/3/4 parallelized) match the revised path.
- The F5 M-04 inference clarification matches the matrix and owner decision draft notes.
- No finding in this report contradicts any corrected document.
- Governance state is confirmed unchanged across all documents.
- No prohibited computation is claimed anywhere.

---

## 14. D10 implementation package record (Sat Dec 05 2026)

This section records the D10 implementation package prepared following the owner's Option A decision. It is a narrow documentation update; no substantive adjudication findings are changed.

### 14.1 Owner-approved direction

The project owner selected **Option A: retain Common Random Numbers (CRN)** for the original AC-11 per-cell CI coverage objective. All owner-approved decisions are recorded in `AC11_D10_PROPOSED_OWNER_DECISION_ENTRY.md` (`PROPOSED — NOT AN OWNER DECISION — NOT RECORDED IN AUTHORITATIVE LOG`).

### 14.2 Files created

| File | Purpose | Status |
|------|---------|--------|
| `AC11_D10_OWNER_DECISION_IMPLEMENTATION_PACKAGE.md` | Package report | Documentation only |
| `AC11_D10_PROPOSED_OWNER_DECISION_ENTRY.md` | Proposed append-only D10 entry (Option A) | `PROPOSED — NOT AN OWNER DECISION` |
| `AC11_D10_FORMAL_AMENDMENT_DRAFT.md` | Formal amendment/addendum draft to v1.4.0-AC11 | `DRAFT — NOT APPROVED — NOT EFFECTIVE` |
| `AC11_D10_ACP6_SUBSAMPLING_DECISION_NOTE.md` | AC-P6 × subsampling decision note | Owner decision still required |

### 14.3 Files modified (narrow corrections)

| File | Change |
|------|--------|
| `AC11_D10_OWNER_DECISION_DRAFT.md` | §8.6 and Proposed D10-I9 updated: Option A owner-selected; amendment required but not adopted |
| `AC11_D10_SEED_DECISION_MATRIX.md` | §3 updated: Option A owner-selected; §9 compliance confirmation updated |
| `AC11_D10_UNIFIED_OWNER_DECISION_MATRIX.md` | M-09 row and detailed entry updated; D10-M-01/M-04/M-09 drafts updated; AC-P6 classification marked pending; changelog added |
| `AC11_D10_MINIMUM_COMPLETION_PATH.md` | L1-7 updated: Option A owner-selected; §10 compliance confirmation updated; changelog added |
| `AC11_D10_AUDIT_ADJUDICATION_AND_CORRECTIONS.md` | §9 item 1 updated: Option A selected; §14 added (this section) |

### 14.4 Documents NOT modified

- `AC11_D10_INDEPENDENT_MATRIX_AUDIT.md` — independent auditor's external position; preserved unchanged
- `AC11_D10_FINAL_CLOSURE_AUDIT.md` — final closure audit; preserved as historical record
- Frozen preregistration v1.4.0-AC11 — not modified
- Canonical RC2 source code at commit `fb1ff3a4` — not modified
- Owner Decisions Log D1–D9 — not modified; no D10 entry created

### 14.5 Approval status summary

- **Owner-approved:** Option A seed design (retain CRN)
- **Not approved:** formal amendment (draft only, `DRAFT — NOT APPROVED — NOT EFFECTIVE`); final task manifest (pending AC-P6 decision and owner approval); any execution
- **Owner decision still required:** AC-P6 × subsampling classification (M-04); task manifest approval (M-05); amendment adoption; D10 log recording; governance preconditions (STOP, PAUSED, `can_run_confirmatory`, critic signoff)

### 14.6 Confirmation of unchanged governance

- Research Status: `PAUSED` — UNCHANGED
- STOP: `PRESENT` — UNCHANGED
- `can_run_confirmatory`: `NOT ALLOW` — UNCHANGED
- D9 critic signoff: `PENDING` — UNCHANGED
- Layer 3: `NOT AUTHORIZED` — UNCHANGED
- AC-11 PASS: `NOT ESTABLISHED` — UNCHANGED

---

## 15. M-04 Owner Decision Record (append-only update note)

**This section is a clearly separated, append-only update note. It does not modify any historical finding (F1–F5) or any section 1–14 content of this adjudication report. It records a post-adjudication development.**

**Date:** Sat Dec 05 2026

**Development:** The project owner has explicitly selected **Option 1** from `AC11_D10_ACP6_SUBSAMPLING_DECISION_NOTE.md` (Interpretation 1) for decision M-04 (AC-P6 × subsampling applicability).

**Classification:** All three AC-P6 × `subsampling_studentized` entries are classified as `METHOD_INAPPLICABLE` under an owner-approved applicability interpretation extending frozen §3.7 to AC-P6 via AC-N8 delegation (`dgp_AC_P6_heavy_tails` → `dgp_AC_N8_heavy_tails`, inheriting AC-N8's heavy-tail structure).

**Normative qualification:** This is an owner interpretation extending §3.7, not a verbatim frozen-preregistration clause (§3.7 explicitly names AC-N6, AC-N8, AC-N12 but not AC-P6). The denominator 275 (278 − 3) depends on this owner interpretation and is not undisputed protocol-defined.

**Consequence:** The three entries are excluded from confirmatory computation and PASS evaluation. All three identities remain in the raw source inventory (278); none is deleted, hidden, or erased. Working applicable task-set count under M-04: 275, pending final manifest approval.

**Full record:** `AC11_D10_M04_OWNER_DECISION_RECORD.md`.

**Consistency with this adjudication report:** This update note is consistent with F5 (AC-P6 × subsampling basis — §3.7 extension to AC-P6 is inference, not explicit clause) and with the M-04 detailed entry in the unified owner decision matrix. It does not alter any adjudication finding F1–F5.

**Approval status:** The M-04 decision direction is owner-selected but prepared for append-only recording. It does not claim insertion into the authoritative Owner Decisions Log (which contains exactly D1–D9; no D10 entry exists). The formal amendment remains `DRAFT — NOT APPROVED — NOT EFFECTIVE`. The final task manifest remains pending. No execution is authorized.

**Governance:** Unchanged — Research Status `PAUSED`; STOP `PRESENT`; `can_run_confirmatory` `NOT ALLOW`; D9 critic signoff `PENDING`; Layer 3 `NOT AUTHORIZED`; AC-11 PASS `NOT ESTABLISHED`.

**No prohibited computation:** No confirmatory, diagnostic, development, Monte Carlo, or statistical validation was run. No RNG-consuming code was executed.

---

**End of adjudication report.**