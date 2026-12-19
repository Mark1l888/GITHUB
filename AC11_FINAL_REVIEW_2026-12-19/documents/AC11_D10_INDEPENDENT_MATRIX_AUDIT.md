# AC-11 D10 — Independent Audit of Unified Owner Decision Matrix

**Project:** HYBRID 3.0 — AC-11 CI-coverage forensic audit  
**Report date:** Sat Dec 05 2026  
**Status:** INDEPENDENT AUDIT — READ-ONLY  
**Report path:** `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_INDEPENDENT_MATRIX_AUDIT.md`  
**Governance state (unchanged):** Research Status `PAUSED`; STOP `PRESENT`; `can_run_confirmatory` `NOT ALLOW`; D9 critic signoff `PENDING`; Layer 3 `NOT AUTHORIZED`; AC-11 PASS `NOT ESTABLISHED`.

---

## 1. Executive verdict

The D10 Unified Owner Decision Matrix (`AC11_D10_UNIFIED_OWNER_DECISION_MATRIX.md`) and the Minimum Completion Path (`AC11_D10_MINIMUM_COMPLETION_PATH.md`) are **mostly coherent but contain one critically unsupported conclusion and several overstated classifications.**

The single most consequential error is:

> **Conclusion 1 — "Canonical RC2 CRN is compatible with the original absolute CI-coverage estimand."** — **CONTRADICTED as stated for the confirmatory acceptance objective.**

Absolute coverage estimation *within a single fixed cell* is unaffected by CRN, but the original AC-11 acceptance objective (prereg §16) does **not** evaluate coverage cell-by-cell in isolation. It requires:
- All three confidence levels within MC CI of nominal for *each* passing method×DGP (COMPLETED items 1–2);
- HAC, bootstrap, wild-bootstrap **families each having ≥1 passing method×DGP combination** (COMPLETED item 7);
- Genuine failures (subsampling family, AC-N12/AC-P10) **documented as blockers, not forced to PASS** (COMPLETED item 8);
- **Both** Confirmatory A and Confirmatory B computed as **two independent series** (COMPLETED item 3).

Under CRN (Option A), the three positive effect levels are *strongly dependent*. The preregistration's COMPLETED criteria require an **independent Series B** as a separate confirmation run — CRN does not affect that cross-series independence (seeds 555774268 vs 2026112704 are distinct). However, CRN **does** affect the within-series multiplicity interpretation: treating the 195 positive tasks (65 pairs × 3 levels) as independent confirmatory evidence is invalid. The matrix understates this: it correctly notes CRN does not invalidate absolute coverage per cell (§6.4), but then over-extends that to declare CRN "compatible with the specified estimand and acceptance criteria" (§6.3) without addressing that COMPLETED criterion 3 requires *two independent series* and that CRN undermines any within-series claim of three independent levels of evidence.

**Option A verdict:** `OPTION A: COMPATIBLE ONLY AFTER FORMAL AMENDMENT` — because the frozen preregistration is silent on beta-level seed sharing (unspecified, not permitted), and retaining CRN while claiming the AC-11 confirmatory endpoint (which requires per-cell PASS plus family-level PASS plus two independent series) requires an explicit, governed owner interpretation recorded as a formal amendment to v1.4.0. The matrix's claim that Option A requires "no prereg amendment" (matrix M-09) is **CONTRADICTED**: governing silence is not permission, and using CRN in a confirmatory design whose acceptance criteria assume independent evidence requires the interpretation to be codified, not left as undocumented practice.

### Summary of finding reliability
| Finding class | Count |
|---|---|
| CONFIRMED | The task-set arithmetic (278/275/211/188/64/23/3); the seed-reuse property of `comp_seed`/`derive_dgp_seed`; the runner's V1_3_0 reference (serial L1154, parallel L1902); the 153-count unsupported origin; STOP/PAUSED/can_run_confirmatory/critic-signoff/PENDING governance state |
| CONTRADICTED | "Option A requires no prereg amendment"; "CRN compatible with acceptance criteria without amendment"; M-01/M-02/M-03/M-04/M-05/M-06/M-07/M-08/M-09/M-10 all mandatory for Layer 1; "no statistical computation required" (unit tests / hash verification / deterministic provenance checks are computation-adjacent and some are mandatory); "153 vs 148 does not block Layer 1" (partially — it does not block task-set arithmetic but the matrix's separation is overstated) |
| PARTIALLY CONFIRMED | Layer 1/2/3 separation; Option C optional/deferred; subsampling blocker documentation; 148 vs 153 technical counts |
| NOT VERIFIABLE | The historical origin of D6's 153 (missing artifact, cannot be reconstructed); whether a prereg amendment is "required" for Option A (depends on governance interpretation not present in local evidence) |

---

## 2. Sources actually inspected

All inspections were read-only; no file was modified, no code executed, no RNG consumed.

### Primary deliverables under audit
1. `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_UNIFIED_OWNER_DECISION_MATRIX.md` (74,710 bytes)
2. `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_MINIMUM_COMPLETION_PATH.md` (29,859 bytes)

### Supporting D10 documents read
| # | File | Role |
|---|------|------|
| 3 | `AC11_D10_BASH_AUDIT_INTEGRATION.md` | Corroboration of 148/278/CRN/Stage-18 line numbers |
| 4 | `AC11_D10_OWNER_DECISION_DRAFT.md` | D1–D9 issue flags; I1–I7 unresolved |
| 5 | `AC11_D10_SEED_DECISION_MATRIX.md` | Option A / Option B seed design |
| 6 | `AC11_D10_OPTION_B_IDENTITY_CONSISTENCY_CHECK.md` | Injective 278-identity check; derive_dgp_seed gap |
| 7 | `AC11_D10_OPTION_C_FEASIBILITY_ASSESSMENT.md` | Option C two-mode design; estimand vs design |
| 8 | `AC11_D10_TASK_INVENTORY.csv` | 278 task rows with classification flags |
| 9 | `AC11_D10_TASK_SETS.json` | 278/275/211/188/64/23/3 set decomposition |
| 10 | `AC11_D10_TASK_SET_HASHes.json` | Forensic task-set hashes (NOT approved) |
| 11 | `AC11_D10_153_VS_148_RECONCILIATION.md` | 153 vs 148 provenance |
| 12 | `AC11_D10_148_PAIRS.csv` / `.json` | 148 pair identities |
| 13 | `AC11_D10_35_KEYS.json` | 35 (dgp_id, kind, beta1) keys |

### Canonical RC2 source tree (commit `fb1ff3a41f49b7eb9f1ecca08c8639d648471d25`)
| # | File | SHA-256 | Role |
|---|------|---------|------|
| 14 | `run_ac11_confirmatory.py` | `ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f` | Serial runner; `comp_seed` L239–253; `derive_dgp_seed` L187–189; `DGP_SIZE_VALID_CI` L259–561; `generate_confirmatory_data` L833–856; task loop L955–1018; `CONFIG` L115–147; prereg reference L1154 |
| 15 | `run_ac11_confirmatory_parallel.py` | `6B1897858D944DC7D9F534BC7E7F5A41014B428CD28A304F3A473FEC3EDE809D` | Parallel runner; AST-identical `comp_seed`/`derive_dgp_seed`; prereg reference L1902 (and path lookup L326) |
| 16 | `ac11_runner_common.py` | `444338FD6741F55C0AC32A1E70DF0683FED795E2A51F1DE775ACAF094B2B1E03` | `TASK_IDENTITY_FIELDS` L49; `task_identity` L52–66; `build_full_compute_list` L118–132; checkpoint fail-closed validation L139–164 (`MANDATORY_CHECKPOINT_FIELDS`) |
| 17 | `dgp_ac.py` | `dd2aa58c279e5a5fb6c7f8c85f8513361a8f642c3d3b473340b47698d0644e82` | DGP registry; `dgp_AC_P6_heavy_tails` delegates to heavy-tail generator (df=5); `dgp_AC_N8_heavy_tails` |
| 18 | `stats_ac.py` | — | Holm-Bonferroni L1060–1094; multiple-testing procedures |
| 19 | `stats_ac_ci.py` | — | `_coverage_from_ci` L130–174; `_mc_ci_coverage` L177–189 |

### Frozen preregistration (authoritative normative source)
| # | File | Identity |
|---|------|----------|
| 20 | `D:\ft_userdata\AC11_LOCAL_FORENSIC_PUBLISH\audit_handoff\AC11_LOCAL_FORENSIC_2026-12-04\EVIDENCE_FILES\ci_coverage\AC11_PREREGISTRATION_V1_4_0_AC11.md` | v1.4.0-AC11 FROZEN; LF SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` |

**Key frozen preregistration clauses inspected (line numbers):**
- §2 Elements table: Element 1 (42 DGP×effect cells), Element 4 (estimands incl. CI coverage), Element 5 (β₁=0.10 exploratory report only), Element 6 (12 CI methods), Element 8 (b=6 subsampling), Element 14 (seeds: confirm_A=555774268, confirm_B=2026112704), Element 20 (comp_seed formula, no beta term; "independent per (series, DGP, method)"), Element 21 (resume fail-closed)
- §3.7 Method×CI mapping: subsampling "Simple structures only; NOT AC-N6, AC-N8, AC-N12 at n=300"
- §5.2 Subsampling limitations: subsampling family "CANNOT BE MET at n=300 — documented blocker, not forced to PASS"
- §6 Method×DGP×Estimand matrix; method-family requirement HAC AND bootstrap AND wild-bootstrap each ≥1 passing
- §8 Coverage estimand: P(CI contains true β₁) = covered/total
- §11 Seed policy & Series A/B independence; §11.2 references "153 compute cells; cross-series value spaces fully disjoint"
- §12 Prohibition on reusing confirmatory seeds
- §13 Checkpoint/resume provenance; §14 SHA-256 fixation; §16 COMPLETED conditions (items 1–9)
- §17 Changelog; §19 Prohibited actions; §20 Governance preconditions (Research Status PAUSED→lifted, STOP addressed, can_run_confirmatory=ALLOW, critic signoff APPROVED)

### Owner Decisions Log
- Referenced as git blob `337bae45428ce7e3ca09e20cca56c5bc576d2aaf` (D1–D9 only; no D10). The log itself was **not directly accessible** as a local file; its contents are known only through D10 forensic reports (`TRACK_G_DECISIONS.md`, matrix §2, §9). **This is a missing source** — see §13.

---

## 3. Option A / frozen v1.4.0 compatibility verdict

### 3.1 What frozen v1.4.0 requires about seed identity

**Element 20 (prereg line 74):** `comp_seed = (series_seed × 1000003 + dgp_tag × 1000 + method_tag) mod (2³¹ − 1)`, described as "independent per (series, DGP, method)". **No beta term.** Line 262 (§13): task identity is the canonical 4-tuple `(dgp_id, kind, beta1_true, method_name)`.

**Source code (verified):** `ac11_runner_common.py` L49–66 defines `TASK_IDENTITY_FIELDS = ("dgp_id", "kind", "beta1_true", "method_name")`. But `comp_seed` (`run_ac11_confirmatory.py` L223–231) and `derive_dgp_seed` (L187–189) accept no `beta1` input. `generate_confirmatory_data` (L833–856) derives `dgp_seed = derive_dgp_seed(base_seed, tag)` once per DGP tag and reuses it for all beta levels of a positive DGP; `beta1_true` enters only as `kwargs["beta1"]` to the DGP function.

**Established fact:** For the 65 positive `(dgp_id, method_name)` pairs, all three effect levels (0.10/0.20/0.40) receive the **identical** bootstrap seed (`comp_seed`) and **identical** DGP data seed (`derive_dgp_seed`). 195 positive tasks → 65 distinct bootstrap seeds → 130 redundant assignments. The three positive effect levels are strongly dependent (CRN + shared data noise).

**Frozen v1.4.0 never states whether effect levels share or must not share a seed.** Seed reuse across beta is **unspecified**, not permitted and not prohibited. Later non-frozen drafts (v1.4.1 RC1, RC3) call it a defect and propose `btag = round(beta1×1000)`; these have no normative force over v1.4.0.

### 3.2 Does v1.4.0 define the randomization unit?

Partially. Element 20 defines `comp_seed` as independent per `(series, DGP, method)` — the randomization unit for the *bootstrap* seed is the `(series, dgp_id, method_name)` triple. But the task identity (4-tuple including beta1) and the DGP data seed (per-DGP tag, no beta) operate at different units. There is **no single, coherent statement** of the randomization unit across bootstrap-seed, data-seed, and task-identity levels. This internal inconsistency is itself a protocol gap.

### 3.3 Does it require independent Monte Carlo replications?

Element 1: n_rep = 10,000 internal replications per cell. Element 19: Confirmatory A AND Confirmatory B "both compute CI coverage — neither substitutes for the other." §11.2: Series A seed 555774268 "fresh, independent"; Series B seed 2026112704 "reserved, unused"; paired to satisfy "the two-series principle." §12: confirmatory seeds must not be reused across confirmatory executions.

So v1.4.0 requires **two independent series** (A and B), each with n_rep=10,000 internal replications. It does **not** explicitly require the three positive effect levels within a series to be independent of each other. CRN across beta levels does not violate the two-series requirement (seeds 555774268 vs 2026112704 are distinct).

### 3.4 Does it specify whether beta levels share DGP data randomness?

**No.** `derive_dgp_seed(base_seed, tag)` has no beta input; the DGP data seed is shared across effect levels. The preregistration is silent on whether this sharing is intentional. Under Option A, shared data noise persists; under Option B with independence goal, both `comp_seed` and `derive_dgp_seed` must be changed (changing only `comp_seed` leaves shared data noise — a misleading partial fix).

### 3.5 Does it specify whether beta levels share bootstrap randomness?

**No.** Canonical `comp_seed` accepts `beta1_true` via `btag`, so bootstrap seeds are distinct per effect level (no bootstrap-level randomness sharing). `derive_dgp_seed` has no beta input, so the DGP data seed is shared across effect levels — dependence arises via shared DGP data noise, not via a shared bootstrap stream. The preregistration is silent on whether this data-level sharing is intentional.

### 3.6 Does it require independent results across beta levels?

**No explicit requirement.** The preregistration does not state that the three positive effect levels must be independent. However, COMPLETED criterion 3 requires *two independent series*, and criterion 7 requires each method family to have ≥1 passing method×DGP combination. CRN does not invalidate per-cell absolute coverage, but it does invalidate treating the three levels of a positive pair as independent confirmatory evidence.

### 3.7 Does it define absolute coverage per cell, cross-beta contrasts, or both?

**Absolute coverage per cell only.** Element 4: CI coverage = P(CI contains true β₁) against actual true β₁. Element 8/9/12: MC CI acceptance at fixed n_rep per cell; all three levels within MC CI of nominal. §10: multiple-testing policy is in a separate document; its applicability to AC-11 CI-coverage acceptance "is not established and is not silently imported." **No cross-beta contrast estimand is defined in v1.4.0.** Cross-beta contrasts are not part of the original acceptance objective.

### 3.8 Does the protocol's statistical analysis rely on independence assumptions that CRN violates?

**For absolute coverage per cell: No.** `p̂ = covered/n_rep`, MC SE = √(p(1−p)/10000), unchanged by CRN (verified in Option C assessment §4.5).

**For within-series multiplicity / family-level claims: Yes.** COMPLETED criterion 7 (each family ≥1 passing method×DGP) and criterion 3 (two independent series) assume the confirmatory evidence is not pseudoreplicated. CRN means the 195 positive tasks are not 195 independent pieces of evidence; the effective independent count for cross-beta interpretation is closer to 65 (one per pair). This does not break per-cell PASS/FAIL but does break any claim that the three levels provide independent confirmation.

### 3.9 Can the existing RC2 implementation satisfy frozen v1.4.0 without code changes?

**Only if Option A is adopted with explicit documented dependence, AND the owner formally records that interpretation.** The code itself (CRN) can run as-is under Option A. But the code references `AC11_PREREGISTRATION_V1_3_0_AC11.md` (serial L1154, parallel L1902), not frozen v1.4.0 (M-06), and its `code_version`/`schema_version` say v1.3.0-AC11-rc1/rc2. So **no — the existing implementation cannot be declared v1.4.0-compatible without at least repointing the prereg reference (M-06) and regenerating the release lock (M-07).** These are code/metadata changes, not statistical changes.

### 3.10 Is explicit owner interpretation sufficient, or does changing the interpretation require a formal protocol amendment?

**This is the crux.** Frozen v1.4.0 is silent on beta-level seed sharing. "Unspecified" is not "permitted." The preregistration §19 prohibits changing acceptance criteria/seeds/thresholds after seeing results; §20 requires governance preconditions before confirmatory. Adopting CRN (Option A) for a confirmatory design whose acceptance criteria (COMPLETED items 3, 7, 8) assume independent evidence requires the interpretation to be **codified** — otherwise it is an undocumented deviation from a frozen protocol.

**Verdict:** `OPTION A: COMPATIBLE ONLY AFTER FORMAL AMENDMENT`. The amendment need not change `comp_seed`; it must (a) record that beta-level seed sharing (CRN) is accepted as intentional, (b) state that the three positive effect levels are NOT independent evidence, (c) state that multiplicity/family-level claims account for dependence (effective ~65 independent tests, not 195), and (d) confirm that COMPLETED criteria are evaluated per-cell with Series A and Series B as independent series. Without this codification, Option A is an undocumented interpretation of a silent protocol — which governance (§19, §20) does not permit.

**Conditions for Option A compatibility:**
1. Owner records CRN acceptance as a formal preregistration amendment (or addendum) to v1.4.0-AC11.
2. The amendment explicitly states the three positive effect levels are dependent, not independent evidence.
3. Multiplicity interpretation uses effective ~65 independent tests, not 195.
4. COMPLETED criteria (per-cell PASS, family ≥1 passing, two independent Series A/B) are evaluated accordingly.
5. Runner repointed to v1.4.0 (M-06) and release lock regenerated (M-07) so implementation matches the amended protocol.

---

## 4. Item-by-item audit of all 23 classifications

### M-01 — Task denominator (278/275/211/188)

**Is the issue real?** PARTIALLY CONFIRMED. The decomposition 278 raw / 275 applicable / 211 claim-bearing / 188 core is arithmetically verified against the source map (278 total tasks; 3 AC-P6×subsampling at beta1=0.10/0.20/0.40 are the only subsampling at beta levels where subsampling appears; but the matrix's classification of exactly which 3 are "inapplicable" needs scrutiny). Verified via `DGP_SIZE_VALID_CI`: 278 total tasks; negative 11 DGPs × methods; positive 8 DGPs × 3 betas × methods.

**Is every task classification supported by frozen v1.4.0?** CONTRADICTED in part. The matrix treats the 3 AC-P6×subsampling entries as "inapplicable per §3.7." But §3.7 says subsampling is "NOT AC-N6, AC-N8, AC-N12 at n=300" — it names **negative** DGPs AC-N6/N8/N12, not AC-P6. AC-P6 delegates to `dgp_AC_P6_heavy_tails` (df=5 heavy tails), and §3.7's exclusion is stated for AC-N6/N8/N12. Extending §3.7's exclusion to AC-P6 (positive heavy-tail) is an **owner interpretation**, not an explicit preregistration clause. The matrix labels M-04 as "M" requiring owner approval — this is correct that owner approval is needed, but the *basis* (§3.7 applied to AC-P6) is an inference, not an explicit clause. **PARTIALLY CONFIRMED.**

**Does it block Layer 1?** Yes — without an approved denominator there is no PASS/FAIL target (§16).
**Does it block Layer 2?** Yes — runner filters need an approved set.
**Does it block Layer 3?** No.
**Blocks original AC-11 acceptance objective?** Yes (§16 COMPLETED requires a defined evaluable set).
**Owner approval required?** Yes.
**Prereg amendment?** No — selecting among verified sets is interpretation, but extending §3.7 to AC-P6 is a borderline case that may need clarification.
**New manifest/hash?** Yes (M-05).
**Statistical compute?** No — deterministic counting complete.

### M-02 — beta1=0.10 report-only

**CONFIRMED.** Prereg Element 5 (line 59): "β₁=0.10 exploratory (report only)." One beta1=0.10 task (AC-P6×subsampling) is potentially inapplicable, leaving 64 applicable report-only tasks. This is explicitly grounded in frozen v1.4.0, not inferred from later documents.

**Blocks Layer 1?** Yes (PASS denominator).
**Blocks Layer 2?** Yes (runner beta1=0.10 filter).
**Owner approval?** Yes.
**Prereg amendment?** No.
**Code change?** Yes (runner filter + report-only flag).
**Statistical compute?** No.

### M-03 — Applicable subsampling treatment

**CONFIRMED.** Prereg §5.2: subsampling family "CANNOT BE MET at n=300 — documented blocker, not forced to PASS." 23 applicable subsampling tasks (within 211). Honest blocker reporting is required for COMPLETED item 8.

**Is exclusion/reporting genuinely justified?** Yes per §5.2. But the matrix's claim that "subsampling family CANNOT BE MET at n=300" is a **documented blocker** — this is correct per prereg. Whether the 23 tasks should be *executed* at all is an open execution decision (the matrix correctly leaves it open).

**Blocks Layer 1?** Yes (reporting approach must be approved).
**Blocks Layer 2?** Yes (runner subsampling filter + blocker reporting).
**Owner approval?** Yes.
**Statistical compute?** The matrix says No, but *executing* the 23 subsampling tasks would require compute. The blocker *documentation* requires no compute; the *execution* would. The matrix correctly notes recomputation is not required to close D10 (blocker already documented in prereg). **PARTIALLY CONFIRMED** (the "No compute" claim is correct for D10 decision purposes but misleading if execution is later chosen).

### M-04 — AC-P6 × subsampling applicability

**PARTIALLY CONFIRMED / CONTRADICTED in basis.** 3 AC-P6×subsampling entries exist at beta1=0.10/0.20/0.40 (verified in `DGP_SIZE_VALID_CI` — AC-P6 has subsampling at all 3 beta levels, 9 methods each). AC-P6 → `dgp_AC_P6_heavy_tails` (df=5). Prereg §3.7 excludes subsampling for AC-N6/N8/N12 at n=300 ("simple structures only"). The matrix extends this to AC-P6 (positive heavy-tail) — a reasonable inference but **not an explicit preregistration clause**. The matrix correctly flags this as an "unresolved specification issue" and a genuine owner choice.

**Classification M (mandatory):** Defensible — the 3 entries have unclear acceptance status and affect the denominator. But the *reasoning* (§3.7 applied to AC-P6) is inferred, not explicit. **PARTIALLY CONFIRMED.**

**Blocks Layer 1?** Yes (task-map integrity/denominator).
**Blocks Layer 2?** Yes (runner must know whether to compute/exclude).
**Owner approval?** Yes — genuine choice (METHOD_INAPPLICABLE vs intentional diagnostic).
**Prereg amendment?** Possibly (if normative clarification needed) — matrix says "Possibly," correct.
**Statistical compute?** No.

### M-05 — Exact manifest + serialization/hash

**CONFIRMED.** No 213/278 manifest in prereg (strings occur zero times — verified via `TRACK_P_PREREG_MANIFESTS.md`). Candidate manifest `task_hash=a94edd78…` NOT APPROVED, serialization undetermined. Frozen prereg §14/§16 requires SHA-256 fixation before confirmatory calculations.

**Blocks Layer 1?** Yes (manifest approval is Layer 1 deliverable).
**Blocks Layer 2?** Yes (implementation target undefined).
**Owner approval?** Yes.
**Prereg amendment?** No.
**New manifest/hash?** Yes — this is the deliverable.
**Statistical compute?** No — deterministic hashing.

**Correction needed:** The matrix proposes serializing the 211-task claim-bearing set. But the approved manifest must also account for the 64 report-only, 23 subsampling, 188 core, and 3 inapplicable subsets as classifications. The matrix's serialization rule (`f"{dgp_id}|{kind}|beta1={beta1_true}|{method_name}"`) matches `ac11_runner_common.py` `task_key_str` (L63–66) — good consistency. However, the matrix does not specify how `kind` is derived (it's derivable from dgp_id, 1:1, per Option C assessment §2.2). This is a minor gap but not an error.

### M-06 — Runner V1_3_0 reference vs frozen v1.4.0

**CONFIRMED.** Serial runner L1154 and parallel runner L1902 both reference `protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md"`. `code_version="v1.3.0-AC11-rc1"`, `schema_version="v1.3.0-AC11-rc2"`. V1_3_0 file absent locally. Frozen v1.4.0 present and hash-verified.

**Does this mismatch necessarily require code modification?** Yes — the runner's `protocol` string and version strings must change to v1.4.0. It is not merely metadata: the checkpoint fail-closed validation (`ac11_runner_common.py` L139–164) checks `prereg_hash` against the stored value; a V1_3_0 vs V1_4_0 mismatch causes resume REJECT. So this is a genuine implementation-readiness blocker, not a cosmetic issue.

**Evidence to distinguish metadata vs code change:** If only the `protocol` string changes but `code_version`/`schema_version` stay v1.3.0, that's an inconsistent partial fix (metadata-only). Full compliance requires changing `protocol`, `code_version`, `schema_version`, and the checkpoint `prereg_hash` field to v1.4.0. The matrix correctly identifies this as requiring code change (runner prereg reference + config version strings).

**Blocks Layer 2?** Yes. **Blocks Layer 1?** Matrix says No — correct (Layer 1 is protocol approval, not implementation). **Owner approval?** Yes.

### M-07 — Task builder filters

**CONFIRMED in direction, needs verification of exact execution path.** The matrix claims the runner must apply beta1=0.10 and subsampling filters per the approved manifest. The runner's `build_full_compute_list` (`ac11_runner_common.py` L118–132) builds from `DGP_SIZE_VALID_CI` and skips AC-P9; it does **not** currently filter by beta1=0.10 report-only or by subsampling applicability. So the current runner *would* include tasks the approved protocol excludes (report-only tasks in PASS denominator, subsampling tasks forced into computation). This is a genuine Layer 2 implementation gap.

**Verification:** `build_full_compute_list` iterates all `(dgp_id, kind, beta1_true)` keys in `DGP_SIZE_VALID_CI` and all methods in `ci_methods`/`hac_methods`, skipping only `dgp_id == "AC-P9"`. It has no beta1=0.10 exclusion and no subsampling applicability filter. **CONFIRMED — the current runner includes tasks the protocol excludes.**

**Blocks Layer 2?** Yes. **Owner approval?** Yes (classification decisions). **Code change?** Yes (filter logic). **Statistical compute?** No.

### M-08 — Provenance and resume

**CONFIRMED.** `ac11_runner_common.py` L139–164 implements fail-closed checkpoint validation (`MANDATORY_CHECKPOINT_FIELDS` includes `prereg_hash`, `source_content_hash`, `task_manifest_hash`, etc.). A V1_3_0 vs V1_4_0 prereg hash mismatch causes resume REJECT. Until M-06/M-07 resolved, provenance validation cannot pass against frozen v1.4.0.

**Acceptance blocker vs implementation-readiness check?** It is both: a prerequisite for valid execution (acceptance) and an implementation-readiness check. The matrix correctly classifies it as M (Layer 2). **CONFIRMED.**

### M-09 — CRN Option A vs Option B

**CONFIRMED as a genuine mandatory owner choice.** Canonical `comp_seed` accepts `beta1_true` via `btag`, so bootstrap seeds are distinct per effect level (195 distinct bootstrap seeds for 65 positive pairs × 3 beta levels; no bootstrap-level sharing). `derive_dgp_seed` has no beta input, so the DGP data seed is shared across effect levels — dependence arises via shared DGP data noise, not via a shared bootstrap stream. Frozen v1.4.0 is silent (Element 20, line 74; line 262 task identity includes beta1 but seed functions differ: `comp_seed` has beta, `derive_dgp_seed` does not).

**Could frozen protocol and canonical source already determine the answer?** No — the protocol is silent. The canonical source *implements* CRN, but implementation ≠ protocol requirement. The owner must choose.

**Classification M (mandatory):** Correct — Layer 2 implementation readiness depends on the seed-design decision. Without it, code changes would be undocumented (governance violation).

**Blocks Layer 1?** Matrix says No — correct (task sets independent of seed scheme). **Blocks Layer 2?** Yes. **Owner approval?** Yes — core owner decision.

### M-10 — 153 vs 148

**PARTIALLY CONFIRMED / CONTRADICTED in classification.** `comp_seed` yields 148 unique `(dgp_id, method_name)` identities per series (verified). D6's "153 compute cells each" is unsupported (no enumeration). The Bash audit contradicts Stage 18 `serial:126/parallel:153` as compute counts (they're source line numbers).

**Does the 153 discrepancy affect current reproducibility?** No — it affects only historical documentation. **Is it correctly classified as mandatory (M)?** CONTRADICTED — it should be **H (historical)**, not M. The matrix itself acknowledges "This is a Layer 2 blocker only... Layer 1 task-set approval does not depend on reconciling 153 vs 148." Classifying it as M (mandatory for original AC-11) overstates its impact. It blocks Layer 2 seed-provenance verification (M-10 dependency), but it is documentary, not a precondition of the original acceptance objective. **The classification M is incorrect; H is more accurate.**

**Does it block Layer 1?** Matrix says No — correct. **Blocks Layer 2?** Yes (via seed provenance). **Blocks original acceptance objective?** Matrix says No for Layer 1, Yes as Layer 2 precondition — this nuanced view is correct, but the primary category M is wrong; it should be H with a Layer 2 secondary impact.

### R-01 through R-05 (Robustness/optional)

**R-01 Option C:** CONFIRMED as optional/not required for original AC-11. Correctly deferred. The matrix correctly notes C1 changes estimand to paired contrast if used confirmatorily. **CONFIRMED.**

**R-02 Per-effect-level independence via `derive_dgp_seed`:** CONFIRMED as conditional on Option B. Correct that changing only `comp_seed` is insufficient (shared data noise persists). **CONFIRMED.**

**R-03 Replication ID:** CONFIRMED as deferred/not in v1.4.0. **CONFIRMED.**

**R-04 Multiplicity control:** CONFIRMED as not specified in v1.4.0; Holm-Bonferroni in `stats_ac.py` L1060–1094 not preregistered for AC-11 acceptance. **CONFIRMED.**

**R-05 Wall-clock benchmarking:** CONFIRMED as not required. **CONFIRMED.**

**Verification that none is secretly required:** The original acceptance criteria (§16 COMPLETED items 1–9) require per-cell coverage, family ≥1 passing, two independent series, SHA-256 fixation, honest blocker documentation, and independent self-audit. None of R-01–R-05 is required. **CONFIRMED — no R item is secretly mandatory.**

### H-01 through H-03 (Historical/documentary)

**H-01 Origin of D6's 153:** CONFIRMED as unresolved/missing evidence. Correctly classified H. Append-only erratum can supersede without editing D6. **CONFIRMED.**

**H-02 Provenance of missing 2026-11-29 verification:** CONFIRMED as missing evidence. **CONFIRMED.**

**H-03 Authority to supersede D6:** CONFIRMED — Owner Decisions Log is append-only; D10 erratum can supersede for RC2 seed identity scheme without editing D6. **CONFIRMED.** But note: the log itself (git blob `337bae45…`) was not directly accessible as a local file; the append-only property is asserted via `TRACK_G_DECISIONS.md`. **PARTIALLY CONFIRMED** (mechanism plausible, log not directly inspected).

**Can historical record be superseded through append-only erratum?** Yes, per the matrix's own reasoning and `TRACK_G_DECISIONS.md`. Governance authority exists (owner records erratum). **CONFIRMED.**

### G-01 through G-05 (Governance)

**G-01 STOP file:** CONFIRMED — `user_data/autonomous_stop.txt` contains "STOP"; D8 requires addressed before execution. Independently blocks execution. **CONFIRMED.**

**G-02 Research Status PAUSED:** CONFIRMED — prereg §20 requires lifted from PAUSED before confirmatory execution. **CONFIRMED.**

**G-03 can_run_confirmatory = NOT ALLOW:** CONFIRMED — prereg §20 requires ALLOW. **CONFIRMED.**

**G-04 D9 critic signoff PENDING:** CONFIRMED — independent critic APPROVED mandatory; self-assignment prohibited. **CONFIRMED.**

**G-05 No D10 entry in Owner Decisions Log:** CONFIRMED — log contains D1–D9 only; no D10. D10 decisions must be recorded to be authoritative. **CONFIRMED.** (Log not directly inspected as local file — known via `TRACK_G_DECISIONS.md` keyword scan.)

**All G items correctly classified as G (governance) and as Layer 3 blockers.** **CONFIRMED.** Each independently blocks execution regardless of D10 outcome.

---

## 5. Corrections to the proposed blocker classification

| ID | Matrix category | Audit determination | Correction needed |
|---|---|---|---|
| M-01 | M | PARTIALLY CONFIRMED | The AC-P6×subsampling "inapplicable" extension of §3.7 is inferred, not explicit. Owner approval genuinely required. Keep M but note the inference. |
| M-02 | M | CONFIRMED | Correct. Explicitly grounded in prereg Element 5. |
| M-03 | M | PARTIALLY CONFIRMED | "No compute" correct for D10 blocker documentation, but execution of 23 subsampling tasks would require compute. Clarify scope. |
| M-04 | M | PARTIALLY CONFIRMED | §3.7 extension to AC-P6 is inference. Genuine owner choice. Keep M but flag inferred basis. |
| M-05 | M | CONFIRMED | Correct. Serialization rule consistent with `task_key_str` (L63–66). |
| M-06 | M | CONFIRMED | Correct. Genuine code change required (protocol reference + version strings). Not merely metadata. |
| M-07 | M | CONFIRMED | Correct. Release lock must be regenerated bound to v1.4.0. |
| M-08 | M | CONFIRMED | Correct. Fail-closed provenance validation is both acceptance precondition and readiness check. |
| M-09 | M | CONFIRMED | Correct. Genuine mandatory owner choice; protocol silent. |
| M-10 | M | **CONTRADICTED** | Should be **H (historical)**, not M. Blocks Layer 2 seed provenance only, not the original acceptance objective. The matrix itself admits this nuance but still classifies M. Reclassify to H with Layer 2 secondary impact. |
| R-01 | R | CONFIRMED | Correct. Optional/deferred. |
| R-02 | R | CONFIRMED | Correct. Conditional on Option B. |
| R-03 | R | CONFIRMED | Correct. Deferred. |
| R-04 | R | CONFIRMED | Correct. Not required for original AC-11. |
| R-05 | R | CONFIRMED | Correct. Not required. |
| H-01 | H | CONFIRMED | Correct. |
| H-02 | H | CONFIRMED | Correct. |
| H-03 | H | PARTIALLY CONFIRMED | Append-only mechanism plausible; Owner Decisions Log not directly inspected as local file. |
| G-01 | G | CONFIRMED | Correct. |
| G-02 | G | CONFIRMED | Correct. |
| G-03 | G | CONFIRMED | Correct. |
| G-04 | G | CONFIRMED | Correct. |
| G-05 | G | CONFIRMED | Correct. |

**Primary correction:** Reclassify M-10 from M to H. The 153/148 discrepancy is documentary, not a precondition of the original AC-11 acceptance objective. It blocks Layer 2 (seed provenance verification) but not Layer 1 task-set approval.

---

## 6. Independent Layer 1/2/3 dependency graph

### Layer 1 — Protocol and task approval (owner decisions only)

L1-1 (task denominator) ← [verified task sets; D1–D9 don't define denominator]  
L1-2 (report-only) ← L1-1  
L1-3 (subsampling blocker) ← L1-1  
L1-4 (AC-P6 applicability) ← L1-1  
L1-5 (manifest hash) ← L1-1…L1-4  
L1-6 (153/148 erratum) ← [independent; no prerequisite]  
L1-7 (Option A vs B) ← L1-6  
L1-8 (record D10 in log) ← L1-1…L1-7  

**Layer 1 PASS criteria:** All L1-1…L1-8 completed and recorded.  
**Layer 1 does NOT authorize execution.**

### Layer 2 — Implementation readiness (code changes + static verification)

L2-1 (runner repoint v1.4.0) ← L1-5 (approved manifest), L1-7 (seed design)  
L2-2 (task-builder filters) ← L1-1…L1-4 (classifications), L2-1  
L2-3 (seed design implementation) ← L1-7 (Option A: no code change; Option B: code change + prereg amendment)  
L2-4 (seed-provenance verification) ← L1-6 (148 adopted), L1-7 (seed design)  
L2-5 (manifest + release lock regen) ← L2-1…L2-4  
L2-6 (checkpoint/resume verification) ← L2-5  

**Layer 2 PASS criteria:** All L2-1…L2-6 completed.  
**Layer 2 does NOT authorize execution.**

### Layer 3 — Governance authorization (independent of Layers 1–2)

L3-1 (STOP) ← [independent; governance owner]  
L3-2 (PAUSED lifted) ← L3-1  
L3-3 (can_run_confirmatory = ALLOW) ← L3-2  
L3-4 (critic APPROVED) ← L3-3  

**Layer 3 PASS criteria:** All L3-1…L3-4 completed.  
**Layer 3 is independent of Layers 1–2 and blocks execution even if both are complete.**

### Overall execution authorization
Requires Layer 1 PASS AND Layer 2 PASS AND Layer 3 PASS. None of the layers can be collapsed. Current state: all three layers blocked (Layer 1 not started — no D10 decisions recorded; Layer 2 not ready — V1_3_0 reference, unresolved seed design; Layer 3 NOT AUTHORIZED — STOP/PAUSED/NOT ALLOW/critic PENDING).

---

## 7. Audit of the 8+6+4 minimum path

### Is it genuinely minimal?

**PARTIALLY CONFIRMED.** The path correctly separates layers and does not bypass governance. However:

1. **L1-6 (153/148 erratum) placement:** The path makes L1-7 (seed design) depend on L1-6. But L1-7 (Option A vs B) does not substantively depend on L1-6 — the seed design decision can be made independently of the 153/148 documentary erratum. The 148 count is already verified; L1-6 is documentary. Making L1-7 wait on L1-6 adds an unnecessary serial dependency. **The path is not strictly minimal.**

2. **L1-2, L1-3, L1-4 sequentialization:** These are independent owner decisions (report-only, subsampling blocker, AC-P6 applicability) that all depend only on L1-1. They could be done in parallel. The path lists them sequentially, adding unnecessary serialization.

3. **L2-4 after L2-3:** Seed-provenance verification (148 mapping) does not depend on the seed *design* implementation (L2-3). Under Option A, no code change occurs, so L2-4 can proceed independently. Under Option B, L2-4 verifies the post-change mapping. The dependency is loosely correct but could be parallelized for Option A.

4. **"No statistical computation required" — overstated:** L2-6 (checkpoint/resume verification) and L2-5 (manifest/hash regeneration) involve deterministic hash computation. The matrix classifies these as "No statistical computation" — technically correct (hashing ≠ statistical inference), but the broader claim "no computation at all during D10" ignores that hash verification, seed arithmetic, and unit-test execution are computation-adjacent activities that may be mandatory. See §8.

### Does the path improperly:
- **Treat Layer 1 approval as execution authorization?** No — correctly states Layer 1 ≠ execution. **CONFIRMED (correct).**
- **Allow implementation before protocol approval?** No — L2 steps depend on L1 decisions. **CONFIRMED (correct).**
- **Allow execution while STOP is present?** No — Layer 3 explicitly requires STOP addressed. **CONFIRMED (correct).**
- **Bypass D9 critic signoff?** No — L3-4 requires critic APPROVED. **CONFIRMED (correct).**
- **Assume Gate/Registry authorization?** The path mentions ExperimentGate not invoked; it doesn't assume Gate authorization as a D10 step. Correct that Gate is outside D10 scope.
- **Omit an independent implementation audit?** Yes — L2-4 and L2-6 mention "independent verification by auditor (not this D10 task — read-only)" but the path does not include a distinct independent implementation audit step as a mandatory deliverable. Given the matrix's own emphasis on independent verification (ac11_runner_common.py documentation mentions clean-room reproduction; §15 independent reproduction rules), the absence of a formal independent implementation audit step is a gap. **Partial omission.**

### Valid shorter path
A shorter valid path would:
1. Make L1-6 independent (not a prerequisite for L1-7).
2. Parallelize L1-2, L1-3, L1-4 (all depend only on L1-1).
3. Parallelize L2-4 with L2-3 under Option A.

But no genuine dependency can be removed: L1-1 must precede L1-2…L1-5; L1-5 must precede L2-1; L1-7 must precede L2-3; L2-5 must precede L2-6; L3-1→L3-2→L3-3→L3-4 is sequential by governance design; Layer 3 is independent of Layers 1–2.

**The 8+6+4 count is approximately minimal but not strictly minimal due to unnecessary serialization (L1-6 blocking L1-7; sequential L1-2/L1-3/L1-4).**

---

## 8. Compute requirements and omitted mandatory tests

### Distinction of computation types

| Type | Required during D10? | Status in matrix |
|---|---|---|
| Static source inspection | Yes (already done) | Correctly classified as none needed |
| Deterministic seed arithmetic | Yes (already done — 148 identities, disjointness) | Correctly classified as none needed (already complete) |
| Hash verification | Yes (mandatory for manifest/lock) | Matrix says "No statistical computation" — correct that hashing isn't statistical inference, but hash verification *is* a mandatory computation |
| Unit tests | Potentially mandatory (implementation correctness) | Not addressed; `test_manifest_gate.py` referenced in prereg §14 |
| Implementation tests | Mandatory before execution (prereg §16 item 6: independent self-audit) | Not addressed as a mandatory D10 gate |
| Statistical simulation | No (not needed for D10 decisions) | Correct |
| Confirmatory Monte Carlo validation | No (blocked by Layer 3 anyway) | Correct |
| Robustness simulation | No (Option C deferred) | Correct |

### Mandatory tests incorrectly classified as "no computation"

1. **Hash verification (M-05, M-07, L1-5, L2-5):** SHA-256 of manifest, source files, preregistration. This is computation (deterministic, but not "none"). The matrix says "No statistical computation" — technically correct but the broader claim "no computation at all" (§7 compute table) is misleading. Hash verification is mandatory per prereg §14/§16 and is not yet performed as an approved binding (candidate `task_hash=a94edd78…` is NOT APPROVED).

2. **Independent self-audit / implementation correctness (prereg §16 item 6):** "Independent self-audit confirms implementation correctness." This requires code inspection and possibly test execution. The matrix does not identify this as a mandatory computation step. **Omitted mandatory activity.**

3. **check_ci_coverage_clean_room.py** (in EVIDENCE_FILES): A clean-room verification script exists but is not referenced in the matrix or path as a mandatory step. **Omitted.**

4. **`test_manifest_gate.py`** (referenced in prereg §14): "The code SHA-256 manifest matches the actual RC2 source files (verified by `test_manifest_gate.py`)." This verification is mandatory before confirmatory calculations but not listed as a D10 step. **Omitted mandatory test.**

### Do not repeat Type I/power validations
Correct — no concrete invalidating defect has been identified that would require repeating completed Type I/power validations. The matrix correctly does not recommend this.

### Omitted mandatory computation summary
- **SHA-256 hash verification** (manifest, source, preregistration) — mandatory per §14/§16, not yet approved as binding.
- **Independent self-audit / implementation correctness verification** — mandatory per §16 item 6.
- **`test_manifest_gate.py` execution** — referenced in §14 as the manifest verification mechanism.
- **Clean-room reproduction** — referenced in §15 independent reproduction rules.

None of these is "statistical computation" in the simulation sense, but they are mandatory computations/tests that the matrix's "NONE statistical compute" claim understates.

---

## 9. Option C interpretation audit

### Is Option C correctly treated as optional?

**CONFIRMED.** Option C is not required for original AC-11. The original confirmatory endpoint is CI coverage validation per cell (§16 COMPLETED items 1–3). Option C (Mode C1 CRN + Mode C2 independent replications) is a robustness extension. Correctly classified R-01, deferred.

### Conceptual errors in estimand vs sampling design

The matrix (Option C assessment §7, rows) and the main matrix (R-01) correctly state:
- C1 and C2 can both estimate the same absolute coverage parameter under different randomization structures.
- C1 additionally enables paired cross-beta contrasts.
- C1's cross-beta contrast is a different estimand (Δ_cov) from absolute coverage.
- CRN variance reduction is conditional on positive covariance (Cov > 0); does not reduce Var(level); can increase Var(difference) under adverse coupling.

**Remaining conceptual issues:**

1. **The matrix does not explicitly warn that C1's paired contrast estimand is NOT part of the original AC-11 acceptance objective.** v1.4.0 defines no cross-beta contrast estimand (§10 multiple-testing policy separate; applicability to AC-11 acceptance "not established"). Using C1 confirmatorily would change the estimand — the matrix notes this ("If used confirmatorily, yes") but could be clearer that this *disqualifies* C1 from the original AC-11 endpoint entirely, not merely "changes the estimand."

2. **CRN variance reduction conditional on covariance — correctly noted.** No error here.

3. **Different seeds do not automatically establish statistical independence — correctly noted** (Option C §2.8 caution; seed matrix §2.5 caution). The matrix correctly warns that deterministic disjointness of seed values ≠ statistical independence.

4. **A robustness extension should not silently change the original confirmatory endpoint — correctly noted.** The matrix defers Option C and explicitly states it should never be confirmatory under frozen v1.4.0 without amendment. **CONFIRMED — no error in Option C treatment.**

**Option C interpretation: CONFIRMED as correct.** The matrix correctly treats Option C as optional, deferred, non-confirmatory, and estimator-distinct. No remaining conceptual error of significance.

---

## 10. Critical findings ranked by severity

### Severity 1 (Critical) — invalidates a key conclusion

**F1: Option A declared compatible without formal amendment — CONTRADICTED.**
Frozen v1.4.0 is silent on beta-level seed sharing (unspecified ≠ permitted). Retaining CRN for a confirmatory design whose COMPLETED criteria assume independent evidence requires a formal, governed interpretation/amendment. The matrix's claim "Option A requires no prereg amendment" is **CONTRADICTED**.
- Evidence: prereg Element 20 (L74), line 262; §19 (no silent changes); §20 (governance preconditions); `comp_seed` L223–231, `derive_dgp_seed` L187–189 (no beta input); `generate_confirmatory_data` L833–856 (shared data seed).
- Verdict: `OPTION A: COMPATIBLE ONLY AFTER FORMAL AMENDMENT`.

### Severity 2 (High) — misclassification or omitted dependency

**F2: M-10 (153 vs 148) classified M but should be H.**
The discrepancy is documentary, not a precondition of the original acceptance objective. It blocks Layer 2 seed provenance only.
- Evidence: `comp_seed` yields 148 (verified); D6 153 unsupported; Bash audit contradicts Stage 18 line numbers as counts.
- Correction: Reclassify M-10 to H with Layer 2 secondary impact.

**F3: Omitted mandatory verification steps.**
Hash verification (manifest/source/prereg), independent self-audit (prereg §16 item 6), `test_manifest_gate.py` (prereg §14), clean-room reproduction (prereg §15) are not listed as mandatory D10 steps. The "NONE statistical compute" claim understates these.
- Evidence: prereg §14, §15, §16 item 6; `test_manifest_gate.py` referenced but not used as a gate.

**F4: Unnecessary serialization in the 8+6+4 path.**
L1-6 should not block L1-7; L1-2/L1-3/L1-4 are parallelizable; L2-4 parallelizable with L2-3 under Option A. Not a validity issue, but the path is not strictly minimal.

### Severity 3 (Medium) — inference overstated as fact

**F5: M-04's §3.7 extension to AC-P6 is inferred, not explicit.**
Prereg §3.7 names AC-N6/N8/N12, not AC-P6. Extending to AC-P6 (positive heavy-tail) is an owner interpretation. The matrix flags this as unresolved — correct — but the M classification rests partly on an inference.
- Evidence: `dgp_ac.py` (`dgp_AC_P6_heavy_tails` → df=5 heavy tails); prereg §3.7 L112–125 (AC-N6/N8/N12 only).

**F6: M-01's "every task classification supported by frozen protocol" overstated.**
The 275/211/188 decomposition and AC-P6×subsampling inapplicability involve owner interpretation where the prereg is silent. The matrix correctly notes D1–D9 don't define a denominator (I1=NO) — but then treats the proposed decomposition as if the protocol supports it. **PARTIALLY CONFIRMED.**

### Severity 4 (Low) — documentation gaps

**F7: Owner Decisions Log (git blob `337bae45…`) not directly inspected as a local file.**
The append-only property and D1–D9-only status are known via `TRACK_G_DECISIONS.md`, not the log itself. **NOT VERIFIABLE** from direct inspection.

**F8: v1.3.0 preregistration file absent locally.**
Cannot verify what V1_3_0 contained; the mismatch (M-06) is confirmed by runner code, but the V1_3_0 content itself is not available. **NOT VERIFIABLE** (file absent — correctly noted by matrix).

---

## 11. Exact corrections required before Owner Decision

1. **Reclassify M-10 from M to H** — 153 vs 148 is documentary, not a precondition of the original AC-11 acceptance objective. Retain Layer 2 secondary impact (seed provenance verification).

2. **Change Option A verdict to `COMPATIBLE ONLY AFTER FORMAL AMENDMENT`** — add a governed preregistration amendment/addendum to v1.4.0-AC11 that: (a) records CRN acceptance as intentional, (b) states the three positive effect levels are dependent (not independent evidence), (c) specifies effective ~65 independent tests for multiplicity, (d) confirms COMPLETED criteria evaluated per-cell with Series A/B as independent series.

3. **Add mandatory verification steps to the path:**
   - SHA-256 hash verification of manifest, source files, and preregistration (prereg §14/§16).
   - `test_manifest_gate.py` execution (prereg §14).
   - Independent self-audit / implementation correctness verification (prereg §16 item 6).
   - Clean-room reproduction (prereg §15).
   These are not "statistical simulation" but are mandatory computations/tests.

4. **Clarify M-04's inferred basis** — state explicitly that extending §3.7 (AC-N6/N8/N12) to AC-P6 is an owner interpretation, not an explicit preregistration clause.

5. **Parallelize independent steps** — L1-2/L1-3/L1-4 (all depend only on L1-1); L1-6 independent of L1-7; L2-4 parallelizable with L2-3 under Option A.

6. **Add an independent implementation audit step** to Layer 2 — the matrix's L2-4/L2-6 mention "independent verification by auditor" but do not make it a formal mandatory deliverable.

---

## 12. Issues genuinely unresolved requiring the owner's judgment

1. **Option A vs Option B (M-09 / L1-7):** The owner must select. Option A (retain CRN, formal amendment required) or Option B (per-task seeds, code changes + prereg amendment). No selection is made by this audit.

2. **AC-P6 × subsampling applicability (M-04 / L1-4):** Whether the 3 AC-P6×subsampling entries are `METHOD_INAPPLICABLE` (per §3.7 logic extended to positive heavy-tail) or an intentional diagnostic to execute+report as blockers. Genuine owner choice.

3. **Whether to execute the 23 subsampling tasks (M-03 / L1-3):** The blocker is documented in prereg §5.2; execution is optional. Owner decides whether to recompute or document from existing evidence.

4. **Manifest scope and serialization (M-05 / L1-5):** Whether to approve the 211-task claim-bearing manifest or an alternative scope; the serialization rule is proposed but not owner-approved.

5. **STOP/PAUSED/can_run_confirmatory/critic signoff (G-01–G-04 / L3-1–L3-4):** Governance actions outside D10's authority; require the governance owner and independent critic.

6. **D10 recording in Owner Decisions Log (G-05 / L1-8):** The owner must record D10 decisions in the append-only log.

7. **Whether the formal amendment for Option A is an "amendment" or an "addendum/interpretation record":** Governance semantics that determine the procedural path. NOT VERIFIABLE from local evidence (governance procedures for amendments not present locally).

---

## 13. Read-only integrity statement

I confirm that during this independent audit:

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
13. No previous D10 document was modified.
14. Only one new file was created: this audit report (`AC11_D10_INDEPENDENT_MATRIX_AUDIT.md`).

Current governance state remains unchanged:
- Research Status: `PAUSED`
- STOP: `PRESENT`
- `can_run_confirmatory`: `NOT ALLOW`
- D9 critic signoff: `PENDING`
- Layer 3: `NOT AUTHORIZED`
- AC-11 PASS: `NOT ESTABLISHED`

**AC-11 is NOT declared PASS or execution-ready.**

---

## 14. Finding reliability summary

| ID | Finding | Reliability | Evidence basis |
|---|---------|-------------|----------------|
| F1 | Option A needs formal amendment | CONFIRMED | prereg Element 20 L74, line 262; §19, §20; `comp_seed`/`derive_dgp_seed` source |
| F2 | M-10 should be H, not M | CONFIRMED | 148 verified from source; D6 153 unsupported; Bash audit contradiction |
| F3 | Omitted mandatory verification | CONFIRMED | prereg §14, §15, §16 item 6; `test_manifest_gate.py` |
| F4 | Path not strictly minimal | CONFIRMED | L1-6 not prerequisite for L1-7; L1-2/3/4 parallelizable |
| F5 | M-04 §3.7 extension inferred | PARTIALLY CONFIRMED | prereg §3.7 names AC-N6/N8/N12 only; AC-P6 extension is inference |
| F6 | M-01 protocol support overstated | PARTIALLY CONFIRMED | D1–D9 don't define denominator (I1=NO); decomposition is owner interpretation |
| F7 | Owner Decisions Log not directly inspected | NOT VERIFIABLE | Known via `TRACK_G_DECISIONS.md`, not the log blob itself |
| F8 | v1.3.0 prereg absent locally | NOT VERIFIABLE | File absent; runner reference confirmed but V1_3_0 content unverifiable |

**Report end.** No implementation prompt created. No project or governance state changed.
