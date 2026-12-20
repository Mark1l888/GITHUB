# HYBRID 3.0 — AC-11 CONSOLIDATED OWNER DECISION & VALIDATION PROTOCOL BRIEF

**Project:** HYBRID 3.0 — Phase AC-11 CI Confirmatory Validation  
**Repository:** `Mark1l888/GITHUB` (working clone `D:\ft_userdata\GITHUB`)  
**Stage 1.5 branch:** `ac11-stage1-statistical-remediation-2026-12-19`  
**Stage 1.5 final commit (HEAD):** `777f89005b00453673fa4af6bf0b40a06c42770a`  
**Date:** 2026-12-20  
**Prepared by:** autonomous research agent (HYBRID 3.0), read-only preparatory work  
**Deliverable status:** Decision package ONLY. Not a statistical PASS. Does not authorize validation.

---

## READ-ONLY / PREPARATORY RESTRICTIONS (observed)

This entire task was executed read-only. No repository file was modified, appended, signed, committed, or pushed. No confirmatory computation, Series A/B run, Monte Carlo coverage experiment, Type-I/power simulation, or protected-seed access (`555774268`, `2026112704`, `2026112703`) was performed. No governance state (Research Status, STOP, `can_run_confirmatory`, Experiment Gate, HoldoutGuard) was changed. No historical Owner Decisions Log was edited. The Stage 8 V2 frozen baseline remains byte-unchanged.

This brief consolidates evidence and dependencies so the owner can approve remaining choices together. It does **not** itself decide anything the owner has not already confirmed, and it does **not** request sequential per-DQ follow-ups.

---

# Part I — Executive summary

## 1.1 What is already approved by the owner in this conversation (CLAIM-D1–D4)

The owner has explicitly accepted four new statistical claim decisions. They are recorded here as **owner-confirmed** and must not be re-submitted for approval:

| ID | Decision | Substance |
|----|----------|-----------|
| CLAIM-D1 | Claim mode = **INFERENTIAL VALIDITY** | The objective is a formally specified inferential validity criterion. Descriptive-only reporting is not an adequate final objective. |
| CLAIM-D2 | Error policy | Undercoverage receives stricter protection than overcoverage; overcoverage evaluated separately (interval width / practical efficiency); family-level error-control α = 0.05; target β = 0.10 (power = 90%); multiplicity at the appropriate family/evidence level; numerical margins δ90/δ95/δ99 **NOT yet selected** (owner to choose, not to be invented or result-fitted). |
| CLAIM-D3 | DGP domain = **LIMITED, EXPLICITLY PREDEFINED DGP DOMAIN** | The claim must not automatically cover every frozen DGP; inclusion/exclusion justified by scientific scope, procedure applicability, and implementation correctness — never retrospectively to obtain favorable results. |
| CLAIM-D4 | Series A/B evidence combination | `∀ f : P_Af ∩ P_Bf ≠ ∅` — the same passing witness must exist in both Series A and Series B for every required family. Fail-closed on conflict; no arbitrary tie-breaking; no pooling that hides disagreement. Duplicate β variants reusing the same design/innovations are not independent evidence without valid mathematical justification. |

## 1.2 What remains undecided

All five governance questions (GOV-DQ1–DQ5) are **OPEN / UNRESOLVED**, and all historical execution identities (OD-1–OD-5) leave at least one unresolved identity or implementation gap. GOV-STATE (Research Status, STOP, Experiment Gate, critic signoff, execution authorization) is fully blocked.

## 1.3 Exact number of outstanding owner decisions

**Six decision areas require owner action:**

1. GOV-DQ1 — Approved task manifest and exact hash (manifest architecture + serialized bytes + hash).
2. GOV-DQ2 — Multiplicity denominator and error-control procedure (conditional on GOV-DQ1 and CLAIM-D3).
3. GOV-DQ3 — REPORT_ONLY / METHOD_INAPPLICABLE treatment (final classification stance).
4. GOV-DQ4 — 148 vs 153 reconciliation (accept 148 as verified canonical; 153 as unverified legacy).
5. GOV-DQ5 — M-04 supporting-record provenance (formal append-only erratum application).
6. CLAIM-D2 numerical margins δ90/δ95/δ99 (owner scientific tolerability judgment; this brief supplies the analytical framework and candidate values, not a final choice).

Plus the historical execution identities (OD-1–OD-5) which require owner decisions or technical corrections before execution (canonical runner, canonical manifest, authoritative release lock, seed formula, runtime lock enforcement).

## 1.4 Is there a new critical blocker?

**No fundamentally new blocker** is introduced by this audit; every defect was previously identified and independently reproduced. However, the **consolidation reveals that execution is blocked on every gate simultaneously**, and the statistical case (CLAIM-D2) shows the current N_REP = 10,000 is **insufficient for defensible margins once family-wise multiplicity control is applied** (see Part V). This is a material, evidence-based constraint the owner must address before validation — either by increasing the validation budget or by accepting analytically justified larger margins. It must not be resolved by weakening criteria or by fitting margins to historical results.

**Overall posture (Part XII): CONDITIONAL — SPECIFIC EVIDENCE REQUIRED.**

---

# Part II — Confirmed CLAIM-D1 through CLAIM-D4

## CLAIM-D1 — Inferential validity (owner-confirmed)

**Formal wording:** The AC-11 confirmatory objective is to determine whether the relevant statistical methods satisfy a formally specified **inferential validity criterion** (coverage accuracy relative to nominal, with pre-specified error rates and multiplicity control), not merely to report whether observed frequencies fall inside a diagnostic non-rejection band.

**Statistical consequences:**
- The frozen band `[l ± 1.96√(l(1−l)/N)]` at N = 10,000 is a **non-rejection region** for the sharp hypothesis `coverage = l` (frozen preregistration §10, line 215). Falling inside it establishes only "not rejected at ≈5%"; it does **not** establish equivalence, validity, acceptability, or deployability.
- An exactly nominal method passes the band only with probability ≈ 0.9489 / 0.9489 / 0.9503 (90/95/99, exact binomial). The band is not a certificate.
- `Holm–Bonferroni` (frozen preregistration, original Validation A/B detection family) controls false **rejection**, not false **acceptance**; the preregistration explicitly declines to import it into CI-coverage acceptance. It cannot be used to license a validity claim.
- "Not rejected → PASS as proof of validity" is explicitly rejected by the frozen preregistration.

**Remaining detail:** A new prospective preregistration is required before any inferential claim (CLAIM-D1 is a new claim mode, not a change to historical D1–D10).

## CLAIM-D2 — Error policy and asymmetric coverage requirements (owner-confirmed)

**Formal wording (owner-accepted):**
- Undercoverage receives stricter protection than overcoverage.
- Overcoverage evaluated separately, including its effect on interval width and practical efficiency.
- Family-level error-control α = 0.05.
- Target β = 0.10 (statistical power = 90%).
- Multiplicity addressed at the appropriate family/evidence level.
- Numerical margins δ90, δ95, δ99 **not yet selected**.

**Mathematically correct inferential framework (asymmetric, one-sided undercoverage):**

For confidence level `l ∈ {0.90, 0.95, 0.99}`, N replications, empirical coverage `ĉ = covered / N` (invalid intervals non-covered in the full denominator, per frozen §8):

- One-sided undercoverage test: `H₀: c ≤ l − δ` (materially undercovered) vs `H₁: c > l − δ` (not materially undercovered).
- Reject H₀ (claim acceptable w.r.t. undercoverage) when `ĉ > (l − δ) + z_{1−α_cell} · SE₀`, where `SE₀ = √((l−δ)(1−l+δ)/N)`.
- Type I error at the boundary `c = l − δ` is `α_cell` by construction (protects against falsely accepting an undercovered method).
- Power at `c = l` (truly nominal method):  
  `Power = Φ((δ − z_{1−α_cell}·SE₀) / SE₁)`, `SE₁ = √(l(1−l)/N)`.  
  Set `Power = 0.90` → `δ = z_{1−α_cell}·SE₀(δ) + z_{0.90}·SE₁` (solved by fixed-point iteration).

- Overcoverage (`c > l + δ`) is **not** a validity gate under this asymmetric policy; it is evaluated separately as conservativeness, with its effect on mean interval width and practical efficiency reported descriptively. No false-acceptance control is claimed for the overcoverage side.

- Multiplicity: family-wise α = 0.05 controlled across the complete intended claim set (procedure recommended in GOV-DQ2 / Part VII).

**Can the chosen procedure genuinely provide α = 0.05 and 90% power?** Yes — analytically, by construction of the one-sided test above, provided (a) δ is pre-specified, (b) α_cell reflects the multiplicity procedure, (c) N is sufficient, and (d) the bootstrap pivot is asymptotically pivotal and the finite-B / quantile-convention effects are either corrected prospectively or analytically allowed for. The frozen procedure cannot provide these guarantees because its methods (shared HAC bandwidth, pooled φ prewhiten, DWB kernel mismatch, block-wild covariance destruction) violate the binomial/independence premises (findings F-10, F-11, F-12, F-13).

## CLAIM-D3 — DGP domain (owner-confirmed)

**Formal wording:** The final inferential claim covers a **limited, explicitly predefined DGP domain**. It does **not** automatically cover every frozen DGP. Inclusion/exclusion is justified by scientific scope, procedure applicability, and implementation correctness — never selected retrospectively to obtain favorable results.

**Exact proposed inclusion/exclusion table:** see Part VI.

## CLAIM-D4 — Series A/B evidence combination (owner-confirmed)

**Formal rule:** `∀ f : P_Af ∩ P_Bf ≠ ∅` — for every required family `f`, the set of passing witnesses in Series A intersects the set of passing witnesses in Series B.

**Additional accepted rules (formalized in the protocol, Part VIII):**
- β variants reusing the same design and innovations are **not** independent evidence without valid mathematical justification (shift-equivariance / shared draws means β=0.10/0.20/0.40 reproduce the same coverage experiment).
- Conflicting A/B outcomes are resolved **fail-closed**.
- No arbitrary tie-breaking.
- No pooling that hides a disagreement.
- The same witness identity must pass the required criteria in both independent series.

This is recorded as a new decision (CLAIM-D4), not as a change to historical LEGACY-D1–D10.

---

# Part III — GOV-DQ1 through GOV-DQ5

## GOV-DQ1 — Approved task manifest and exact hash

### Evidence

| Quantity | Value | Source |
|----------|-------|--------|
| Raw task identities | 278 | `DGP_SIZE_VALID_CI` (278 `(dgp,kind,β,method)` entries) |
| Working applicable count (M-04) | 275 | Owner Log D10 (278 − 3 D10-inapplicable) |
| Historically pending | 211 | Authoritative `task_disposition()` after D10 + report-only removal |
| Proposed APPLICABLE | 188 | Candidate manifest proposal (not owner-approved) |
| REPORT_ONLY | 64 | β = 0.10 positive controls (prereg Element 5) |
| BLOCKER_REPORTING | 23 | Proposed reporting classification (not in `DISPOSITION_VALUES`) |
| METHOD_INAPPLICABLE | 3 | AC-P6 × `subsampling_studentized` at β = 0.10/0.20/0.40 (M-04 Option 1) |
| Unique `(dgp_id, method_name)` pairs | 148 | Independently reproducible from canonical RC2 source map |
| Legacy compute-cell count | 153 | D6; **cannot be reproduced** from any source version (GOV-DQ4) |
| Executable / acceptance-bearing set (current governance) | **0** | DQ-1 open; execution blocked |

**Defect F-19 (verified):** `canonical_task_manifest_hash()` requires the key `beta1_true`, while the shipped candidate manifest records use `beta1`. The structural hash path therefore **rejects the actual artifact** (fail-closed, raises) — it cannot produce a PASS-forcing hash on the real manifest. The semantic hash (ignoring proposed dispositions, using authoritative `task_disposition()`) is reproducible: `941143d60a8b9c12bfed84e8c0fa59a596747c069d8e2cea1183a84d67942b62`, matching the frozen Release Lock.

### The five layers that must not be conflated

1. **Raw identity manifest** — 278 identities, identity only, no authority.
2. **Owner-approved applicability/disposition manifest** — the dispositions the owner approves (none yet; DQ-1 open).
3. **Acceptance-evidence unit registry** — the units entering the multiplicity denominator (see GOV-DQ2).
4. **Manifest content hash** — SHA-256 of the exact serialized manifest bytes.
5. **Canonical semantic identity hash** — the disposition-aware semantic hash (`941143d6…`), fail-closed against proposals.

### Recommended resolution

Adopt a **minimum five-layer manifest architecture** separating the five layers above. Approve only Layer 2 (owner-approved dispositions) with exact serialized bytes and a content hash; derive Layer 3 (evidence units) from Layer 2; publish Layer 4 (content hash) and Layer 5 (semantic hash). **No manifest is approved until the owner explicitly approves its exact serialized bytes and hashes.** The candidate `beta1`/`beta1_true` schema mismatch (F-19) must be harmonized in the approved manifest before any hash is certified.

**Status:** OPEN. `task_manifest_hash = NOT CERTIFIABLE` until owner approval of exact bytes.

### Dependencies
- Feeds GOV-DQ2 (denominator depends on the approved evidence-unit set).
- Feeds Part VII (manifest design) and Part VIII (canonical task identities).
- Execution precondition: runner refuses all confirmatory execution until an owner-approved manifest exists (fail-closed SystemExit before any RNG/computation).

## GOV-DQ2 — Multiplicity denominator and error control

### What constitutes one inferential claim/hypothesis

Per CLAIM-D4 and the acceptance-logic spec, one inferential claim is a **family-completion claim**: for method family `f ∈ {HAC, bootstrap, wild-bootstrap}`, there exists a witness cell `j` such that `W_{Aj} ∧ W_{Bj}` (same witness passes in both Series A and Series B at all three confidence levels). There are **3 such family claims** (one per method family).

Within a family, the existential rule (`G_f = OR over eligible cells of W`) induces a look-elsewhere / selection-bias effect: examining more cells to find a passing witness inflates the per-family false-acceptance probability. This must be controlled.

### How α = 0.05 is controlled (recommended)

- **Across the 3 families:** family-wise α = 0.05 via **Holm–Bonferroni step-down** (appropriate: distinct method families, strong control). Bonferroni-equivalent per-family α ≈ 0.01667.
- **Within a family (existential witness search):** apply a per-cell undercoverage `α_cell` such that the family false-acceptance is bounded.
- **A/B series:** NOT independent hypotheses (same witness required → replication). The denominator is **not doubled** for the two series.
- **Confidence levels:** joint endpoint per cell (`W = AND over the 3 levels`); a cell passes only if all 3 levels satisfy the criterion. The per-level undercoverage test uses the per-level margin `δ_l`.
- **Duplicate β variants:** β=0.10/0.20/0.40 share design and innovations; not independent witnesses. The unique-procedure count (148 pairs) is the appropriate unit, not the 278 raw task count or the 153 legacy cell count.

### Two multiplicity options for α_cell

| Option | Per-cell α_cell | Rationale |
|--------|----------------|-----------|
| Replication-adjusted (recommended) | `α_cell = √(α_family / E_f)` | Same witness must pass in both independent series → false acceptance requires a false pass in both; probability `α_cell²`; `P(∃ false witness) ≤ E_f · α_cell² ≤ α_family`. Less conservative, leverages CLAIM-D4 replication. |
| Conservative Bonferroni | `α_cell = α_family / E_f` | Valid regardless of dependence; `P(∃ false pass) ≤ E_f · α_cell ≤ α_family`. Safe upper bound. |

### Conditional denominator calculation (depends on GOV-DQ1 / CLAIM-D3)

The exact denominator `E_f` (eligible cells per family) depends on the owner-approved manifest and the final DGP domain (CLAIM-D3). This brief provides the **formula and illustrative table**, not a default:

| Evidence-set size `E_f` | `α_cell` (replication) | `z_{1−α_cell}` | `α_cell` (Bonferroni) | `z_{1−α_cell}` |
|-------------------------|----------------------|----------------|----------------------|----------------|
| 49 (~148/3 per family) | 0.01844 | ≈ 2.09 | 0.000340 | ≈ 3.37 |
| 148 (unique pairs) | 0.01061 | ≈ 2.28 | 0.000113 | ≈ 3.71 |
| 188 (proposed APPLICABLE) | 0.00942 | ≈ 2.36 | 0.000089 | ≈ 3.78 |
| 275 (working applicable) | 0.00778 | ≈ 2.44 | 0.000061 | ≈ 3.90 |

**Recommendation:** Do **not** mechanically select 633, 188, 148, 153, or 275. Use the unique-procedure evidence-unit count (148 pairs, distributed across the 3 families) as the denominator basis, with Holm across families and the replication-adjusted within-family `α_cell`, pending GOV-DQ1 approval of the exact eligible set. If the owner selects a different eligible set, the denominator scales by the same formula.

### Dependencies
- Depends on GOV-DQ1 (approved manifest → exact eligible set).
- Depends on CLAIM-D3 (DGP domain → which cells are eligible).
- Feeds Part V margin calculation (α_cell determines required δ and N).

## GOV-DQ3 — REPORT_ONLY and METHOD_INAPPLICABLE treatment

### Evidence

| Task class | Count | Status | Treatment |
|------------|-------|--------|-----------|
| REPORT_ONLY (β=0.10 positive) | 64 | Authoritative disposition = REPORT_ONLY (agrees with proposal) | Exploratory, **not acceptance-bearing**; descriptive-only reporting; visible in raw inventory; excluded from inferential acceptance. |
| METHOD_INAPPLICABLE | 3 | AC-P6 × `subsampling_studentized` at β = 0.10/0.20/0.40 (M-04 Option 1, LEGACY-D10) | Genuinely inapplicable by protocol; excluded from confirmatory computation and PASS evaluation; remains traceable in raw inventory. |
| BLOCKER_REPORTING | 23 | Proposed; **not** in `DISPOSITION_VALUES`; `validate_manifest_records()` rejects it | Non-authorizing reporting classification only; visible in raw inventory; excluded from acceptance; requires explicit owner approval if it is to be formalized. |
| Remaining (proposed APPLICABLE / BLOCKER_REPORTING) | 188 + 23 | Authoritative result = PENDING_OWNER_DECISION | Not executable, not PASS-eligible until owner-approved manifest (GOV-DQ1). |

### Reconciliation with D10 / M-04

LEGACY-D10 (Owner Log Entry D10, Decision M-04, Option 1) classifies all three AC-P6 × `subsampling_studentized` entries as `METHOD_INAPPLICABLE`. The M-04 rationale remains valid: frozen preregistration §3.7 excludes AC-N6/AC-N8/AC-N12 from subsampling scope; AC-P6 delegates to the AC-N8 heavy-tail generator (`dgp_ac.py` lines 314–316); applying the exclusion to AC-P6 is an explicit owner interpretation (not literal preregistration wording). **M-13 (the serial-runner identity mismatch in the supporting record) does not invalidate M-04** — it is a provenance-citation error only, and the M-04 classification rationale is independent of runner identity.

**No REPORT_ONLY or METHOD_INAPPLICABLE task may count as passing evidence.**

**Status:** OPEN (final classification stance and whether BLOCKER_REPORTING is formalized require owner approval).

## GOV-DQ4 — 148 versus 153 discrepancy

### Evidence (primary source inventory)

**148 is independently reproducible.** Static parsing of the canonical RC2 source map (`DGP_SIZE_VALID_CI`, `run_ac11_confirmatory.py` lines 237–550, pinned commit `fb1ff3a4…`, SHA `ddb5e58c…`):

- Unique DGP identifiers: 19 (11 negative AC-N1..N11 + 8 positive AC-P1..P8; AC-N12/AC-P10 excluded by Reading B, AC-P9 descriptive-only).
- Unique `(dgp_id, kind, β)` keys: 35.
- Unique `(dgp_id, method_name)` pairs **ignoring β**: **148** (83 negative + 65 positive).
- Unique `(dgp_id, kind, β, method)` identities: 278.

**The 278 → 148 collapse is exactly the 3 β-levels of the 65 positive-control pairs:** 83 negative tasks (β=0.0 only) + 195 positive tasks (65 pairs × 3 β levels {0.10, 0.20, 0.40}) = 278; collapsing β gives 83 + 65 = 148 pairs; 130 positive tasks are β-duplicates. This is verified by primary source.

**153 cannot be reproduced.** An independent bash audit parsed every historical version of the serial/parallel runners across all commits/branches:
- RC2 canonical: 278 tasks / 148 pairs / 35 keys
- 02_SOURCE_CODE: 278 / 148 / 35
- staging_code: 304 / 162 / 39 (the "26/304" of v1.1.1)
- RC4 branch: 275 / 147 / 35
- **No version yields 153; no natural quantity equals 153.** No `.py` or `.json` file contains 153 as a count; it exists only in prose (D6, preregistration v1.4.0 line 235, readiness reports).

**Origin of 153: unverified.** D6 states "153 compute cells each" but provides no itemized list, no breakdown, no derivation table. The Stage18 text "serial:126 / parallel:153" is **not** a pair of compute counts — it refers to source line numbers (line 126 and line 153 where the consumed seed literal `2026112703` sits in canonical RC2 code). The claim that 153 is a v1.3.0 parallel-execution count is **contradicted** (no v1.3.0 source map yielding 153 exists locally; Stage18 post-dates D6's "153" chronologically). The 5-item difference (153 − 148 = 5) **cannot be itemized** because no 153-cell enumeration exists in any local artifact.

### Recommended resolution

- **Accept 148 as the verified canonical count** of unique `(dgp_id, method_name)` pairs (reproducible from primary source).
- **Treat 153 as unverified legacy material** (origin unknown, likely a v1.3.0 carry-forward or documentation error); do not use it as a denominator or provenance anchor.
- **Do not fabricate the five missing identities.** State explicitly that no five additional unique pairs can be identified from available evidence and that the difference is unresolvable without a 153-cell enumeration (which does not exist locally).
- Document 153 as historical/unsupported; require production of a 153-cell enumeration before accepting any seed-provenance statement that relies on 153. This blocks Layer 2 (implementation readiness / seed-provenance mapping) but **not** Layer 1 (task-set approval), which proceeds with the verified 278/275/211/188/64/23/3 task sets.

**Status:** RESOLVED as far as available evidence permits (148 verified; 153 unverified; difference unresolvable without missing artifact). Owner acknowledgment recommended.

## GOV-DQ5 — M-04 supporting-record provenance

### Evidence

| Item | Value |
|------|-------|
| R1 identity (current handoff serial-runner) | `ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f`, 65,320 bytes; AC-P6 entries at DGP map-key lines 491/500/509 |
| R2 identity (RC2-folder historical serial) | `f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec`, 53,474 bytes; AC-P6 entries at map-key lines 469/478/487 |
| Line references in M-04 record | Copy set 1: L31 cites 491/500/509, L38 cites `ddb5e58c…`; Copy set 2: L31 cites 469/478/487, L38 cites `f9601335…` |
| Differing lines between copies | Exactly 5 lines: 31, 38, 59, 60, 61 (not only line 38) |
| Errata draft SHA-256 / size | `B341EF6A4F8DED77563964CA10ACF8F7F78BFEC932D482571F20A10B9ECDC7DB` / 20,542 bytes (matches ratified log Section A) |
| Ratified Owner Decisions Log SHA-256 / size | `B6E4713DDF9C0B5F9D4DE94C1B4F8D3641D58A56AF443B8C72EED97322689E13` / 47,779 bytes |

### The controlling-status conflict

- The **ratified Owner Decisions Log** (Appendix Section C) states the M-13 erratum is **"APPROVED and formally APPENDED ... on 2026-12-06"**, with owner approval "explicitly granted in this conversation" (Section A).
- But the **standalone erratum draft itself** (and Section B reproduced in the log) declares **"DRAFT — NOT APPROVED — NOT EFFECTIVE — FOR OWNER REVIEW ONLY"** and states "This draft is NOT approved, NOT effective, and NOT appended."
- The **external critic reconciliation** confirms: "M-13 ratification does NOT close DQ-5 — closure requires a separate owner-approved append-only erratum formally applied to the M-04 supporting record." DQ-5 remains OPEN.

### Establishing actual controlling status

The controlling append-only log is the authoritative record, and its Section C claims approval/appending. However, the **source artifact it purports to ratify disclaims approval in its own text**, creating an internal tension within the ratified document. Because I cannot modify or sign governance records, and because the standalone draft's own status declaration ("NOT APPROVED — NOT EFFECTIVE") is directly observable in the source bytes, **DQ-5 must be treated as OPEN pending owner confirmation of the Section C ratification** and a formal, separately applied append-only erratum to the M-04 supporting record.

### Recommended minimum formal correction

A narrow, factual, **owner-approved append-only erratum formally applied to the M-04 supporting record** (`AC11_D10_M04_OWNER_DECISION_RECORD.md`), which:
1. Records the verified serial-runner identities and hashes (R1 `ddb5e58c…` / R2 `f9601335…` with sizes and line numbers),
2. Distinguishes verified facts from interpretations,
3. Preserves the original M-04 entry unchanged (append-only convention),
4. States the M-04 `METHOD_INAPPLICABLE` classification rationale remains valid (M-13 does not invalidate M-04),
5. Leaves open: which physical copy is authoritative, whether R1 or R2 anchors M-04's DGP citation, and which manifest governs RC2 (OD-2).

This erratum is **documentation/remediation only**; it does not alter M-04, does not close any other DQ, and does not authorize execution.

**Status:** OPEN (DQ-5 not closed by M-13 existence or by secondary README descriptions).

---

# Part IV — Historical OD-1 through OD-5 and legacy decisions

## LEGACY-D1–D10 (ratified Owner Decisions Log, 2026-12-06) — controlling status

| Legacy ID | Subject | Option taken | Controlling status | Execution consequence |
|-----------|---------|--------------|-------------------|----------------------|
| LEGACY-D1 | Canonical code | A — RC2 (`AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\`) as sole canonical code base | RECORDED (D1 line 23) | RC2 directory is canonical code base; does **not** designate a runner identity |
| LEGACY-D2 | Preregistration | Adopt v1.4.0-AC11 (FROZEN, SHA `f79afaf…5ea2e`) | RECORDED (D2); SHA-256 fixation "in progress" | Prospectively governs Series A (555774268) + Series B (2026112704) |
| LEGACY-D3 | AC-N12/AC-P10 scope | Reading B (documented blockers, no CI coverage) | RECORDED (D3) | AC-N12/AC-P10 excluded from claim domain |
| LEGACY-D4 | Method set | A — 12-method set authoritative | RECORDED (D4) | No return to 17-method set |
| LEGACY-D5 | Documented blockers | Accept (subsamping + AC-N12/P10) | RECORDED (D5) | Honest failure reporting |
| LEGACY-D6 | Seed allocation | Series A = 555774268 (fresh); Series B = 2026112704 (reserved); 2026112703 CONSUMED | RECORDED (D6) | 2026112703 re-use prohibited |
| LEGACY-D7 | SHA-256 | Record preregistration + code manifest hashes | RECORDED (D7), "in progress" | Does not approve manifest as final/canonical (OD-2 scope) |
| LEGACY-D8 | Confirmatory authorization | Conditional (all preconditions) | RECORDED (D8) | **Not unconditional; all preconditions unmet** |
| LEGACY-D9 | Independent critic signoff | Required APPROVED | RECORDED (D9); PENDING | Gate BLOCKS until critic APPROVED |
| LEGACY-D10 | AC-P6 × subsampling | Option 1 — METHOD_INAPPLICABLE (M-04) | RECORDED (D10) | 3 entries excluded from computation/PASS |

OD-1–OD-5 (recorded 2026-12-06) — all leave **unresolved identities or implementation gaps**:

| OD ID | Subject | Option | Status | Remaining gap |
|-------|---------|--------|--------|---------------|
| OD-1 | D1 line 27 interpretation (Version B identity vs manifest consistency) | B — manifest/folder consistency only; Version B **not** approved as canonical runner | RECORDED | **Canonical runner identity remains OPEN** |
| OD-2 | Authoritative manifest for RC2 | C — neither `28913cf6…` nor `e86c052e…` recognized as canonical | RECORDED | **Canonical RC2 manifest identity remains OPEN** |
| OD-3 | Authoritative release lock for RC2 | D — no release lock recognized as authoritative | RECORDED | **Release-lock gap remains OPEN** |
| OD-4 | comp_seed formula (with vs without `btag`) | C — conflict unresolved; formal amendment draft NOT APPROVED | RECORDED | **Seed-formula conflict OPEN** |
| OD-5 | Runtime `verify_release_lock()` enforcement | B — execution prohibited until genuine runtime lock enforcement | RECORDED | **Runtime lock NOT implemented** (`verify_release_lock()` never called in any runner's `main()`) |

**OD-1 through OD-5 collectively do NOT:** resolve confirmatory execution, approve any manifest, approve any runner as canonical, approve any release lock, approve any multiplicity denominator, or approve any formal amendment. D8 conditional authorization is **not** permission to execute now.

## OD execution consequences (summary)

All four runners (R1, R2, Version A, Version B) are **not fully admissible** under the complete frozen protocol + governance constraints:

- **R1** (`ddb5e58c…`): binds correct frozen preregistration v1.4.0-AC11 and fresh seed 555774268, but uses 4-arg `comp_seed` + `btag` (deviates from frozen 3-arg formula) and does **not** call `verify_release_lock()` in `main()`.
- **R2** (`f9601335…`): matches frozen comp_seed formula literally (3-arg) but binds superseded v1.3.0-AC11 and uses **consumed seed 2026112703**; does not call `verify_release_lock()`.
- **Version A** (`6b189785…`): correct frozen preregistration + fresh seed, but 4-arg + `btag`, no `verify_release_lock()`.
- **Version B** (`88e1d4f4…`): matches frozen comp_seed (3-arg) but binds superseded v1.3.0 + consumed seed 2026112703; no `verify_release_lock()`.

**None of the four runners is fully admissible.** All four lack runtime lock enforcement; all fail on at least one independent ground (preregistration binding, seed formula, seed freshness, or lock enforcement).

---

# Part V — Numerical D2 margin and power analysis (analytical, deterministic, no RNG)

## Framework (one-sided undercoverage protection, per CLAIM-D2)

Test `H₀: c ≤ l − δ` vs `H₁: c > l − δ`; reject H₀ when `ĉ > (l − δ) + z_{1−α_cell}·SE₀`, `SE₀ = √((l−δ)(1−l+δ)/N)`. Power at `c = l`: `Φ((δ − z_{1−α_cell}·SE₀)/SE₁) = 0.90` → `δ = z_{1−α_cell}·SE₀(δ) + z_{0.90}·SE₁`, `SE₁ = √(l(1−l)/N)`. Constants: `z_{0.95} = 1.644854` (α_cell = 0.05), `z_{0.90} = 1.281552` (power 0.90).

## PART A — Per-cell margins at N = 10,000 (α_cell = 0.05, no multiplicity)

| Level l | SE₁ (= √(l(1−l)/N)) | Band half-width (1.96·SE₁) | Required δ (α_cell=0.05, power 0.90) | δ > band half-width? |
|---------|---------------------|----------------------------|--------------------------------------|----------------------|
| 0.90 | 0.003000 | 0.005880 | **δ90 = 0.008970** (0.897%) | Yes (ratio 1.53) |
| 0.95 | 0.002179 | 0.004272 | **δ95 = 0.006594** (0.659%) | Yes (ratio 1.54) |
| 0.99 | 0.000995 | 0.001950 | **δ99 = 0.003149** (0.315%) | Yes (ratio 1.61) |

**Interpretation:** the equivalence margin must exceed the sampling-noise band half-width in all cases (ratio ≈ 1.5–1.6), because claiming equivalence requires more precision than merely "not rejecting." At N = 10,000, the per-cell defensible margins are approximately δ90 ≈ 0.0090, δ95 ≈ 0.0066, δ99 ≈ 0.0031.

## PART B — Multiplicity-adjusted implications (same-witness replication, α_family = 0.05/3 across 3 families)

Required N for target δ95 = 0.005 at power 0.90:

| Evidence-set size `E_f` | per-cell `α_cell` (replication) | `z_{1−α_cell}` | Required N | N = 10,000 sufficient? |
|-------------------------|--------------------------------|----------------|------------|------------------------|
| 49 (~148/3 per family) | 0.01844 | ≈ 2.09 | 22,863 | No |
| 148 (unique pairs) | 0.01061 | ≈ 2.28 | 25,616 | No |
| 188 (proposed APPLICABLE) | 0.00942 | ≈ 2.36 | 26,678 | No |
| 275 (working applicable) | 0.00778 | ≈ 2.44 | 24,380* | No |

(*Ef=275: N ≈ 27,898 with the z-table used; all ≫ 10,000.)

**Key conclusion (Part C/D):** At N = 10,000, even the **per-cell** margin δ95 = 0.005 requires N = 17,125 > 10,000. With family-wise multiplicity control and the same-witness replication rule, δ95 = 0.005 requires N ≈ 22,863–27,898 depending on evidence-set size. **N = 10,000 is insufficient for scientifically defensible margins once multiplicity is controlled.**

## PART C — Required N for α_cell = 0.05, power 0.90 (no multiplicity)

| Level l | δ = 0.005 | δ = 0.008 | δ = 0.010 |
|---------|-----------|-----------|-----------|
| 0.90 | 31,592 | 12,516 | 8,085 |
| 0.95 | 17,125 | 6,885 | 4,489 |
| 0.99 | 4,289 | 1,873 | 1,281 |

## Explicit recommendation (Part V)

- **Adopt the one-sided undercoverage framework above** as the inferential procedure; it provides α and power analytically by construction when δ is pre-specified and N is sufficient.
- **Do not choose δ to rescue historical results.** Final δ90/δ95/δ99 remain an owner scientific-tolerability decision (CLAIM-D2 confirms margins not selected); this brief supplies candidate values and consequences, not a final choice.
- **N = 10,000 is insufficient for defensible margins with multiplicity control.** Per CLAIM-D2, **recommend increasing the validation budget** (e.g., N ≈ 23,000–28,000 for δ95 = 0.005 depending on E_f) rather than weakening criteria. Alternatively, the owner may accept larger analytically-justified δ at N = 10,000 (e.g., δ95 ≈ 0.0066 per-cell), but this must be an explicit owner choice, not a silent default.
- Overcoverage (`c > l + δ`) is evaluated separately as conservativeness (interval width / efficiency), not as a validity gate; no false-acceptance control is claimed on that side.

---

# Part VI — Final DGP domain

## Proposed inclusion/exclusion table

| DGP | Type | β values | Proposed disposition | Rationale |
|-----|------|----------|---------------------|-----------|
| AC-N1 … AC-N11 | Negative (size) | 0.0 only | **INCLUDED** in claim domain (eligible methods only) | Standard size/DGP coverage witnesses; β=0.0 null controls. |
| AC-P1 … AC-P8 | Positive (power) | 0.10, 0.20, 0.40 | **INCLUDED** in claim domain (eligible methods only; β variants not independent) | Positive controls; collapse to 65 unique pairs; same-witness rule applies. |
| AC-N12 | Negative | — | **EXCLUDED** — statistically inapplicable | Reading B (LEGACY-D3): no CI method achieves valid coverage at n=300 (sieve bootstrap best reaches 0.8841/0.9369/0.9832, failing all levels; t-statistic std ≈ 1.62 vs nominal 1.0 — structural). Genuine blocker. |
| AC-P10 | Positive (maps to AC-N12) | — | **EXCLUDED** — statistically inapplicable | Maps to AC-N12; all methods SIZE_INVALID or METHOD_INAPPLICABLE. |
| AC-P9 | Regime-switching | — | **DESCRIPTIVE-ONLY** | Coverage acceptance NOT gated; reported descriptively only; not part of inferential claim. |
| N11 | Negative (dependent hypotheses) | — | **UNRESOLVED / require redesign** | Pools two dependent hypotheses sharing x into n=600; effective sample size/df inflated; not an n=300 CI-coverage witness. Retain for descriptive only; exclude from acceptance family pending owner decision (per OWNER_DECISIONS_REQUIRED.md item 8). |
| HAC family methods (hac_fixed_lag, hac_andrews, hac_prewhiten) | Method | — | **EXCLUDED from claim** / require prospective correction | Verified defects: shared cross-replication bandwidth (F-10), pooled φ + double recolouring (F-11). Require new preregistration + fresh seeds. |
| DWB family (dependent_wild_bootstrap_*) | Method | — | **EXCLUDED from claim** / require prospective validation | Shao kernel mismatch not proven (F-12); null path pools ρ + global RMS divisor (F-12). Realized validity UNKNOWN (forbidden to test). |
| Block-wild family (block_wild_bootstrap_*) | Method | — | **EXCLUDED from claim** / require prospective correction | Destroys serial covariance (F-13, verified by proof); degenerates to iid wild in second-order structure. Requires block-level multiplier fix + new preregistration. |
| Ordinary wild bootstrap (wild_rademacher, wild_mammen) | Method | — | **PARTIAL / unproven for hetero DGPs** | Correct for homoskedastic/iid regime; classical homoskedastic OLS SEs (not HC robust) — genuine limitation under hetero-only DGPs. HC3 studentization would be the standard robust construction in a new protocol. |
| Subsampling family (subsampling_studentized) | Method | — | **EXCLUDED at n=300** | Cannot achieve consistent coverage across all DGPs at n=300 (LEGACY-D5); AC-P6 × subsampling = METHOD_INAPPLICABLE (M-04 Option 1). |

**No outcome-driven exclusions:** AC-N12/AC-P10 are excluded on structural/statistical grounds (Reading B, LEGACY-D3), not because results are unfavorable. No unfavorable DGP is excluded merely because its result is poor.

**Methods to correct, exclude, or retain (prospective):**
- **Necessary before validation:** HAC per-replication bandwidth, prewhiten pooled-φ + double-recolouring fix, block-wild block-level multiplier, invalid-fraction stop wired into runner, manifest/schema harmonization (beta1/beta1_true).
- **Optional sensitivity analysis:** finite-B quantile-convention alternatives (plotting-position `(k)/(B+1)`), increased B.
- **Exclude from the limited inferential claim:** DWB, block-wild (as implemented), ordinary wild under hetero DGPs (without HC3), subsampling at n=300, N11 in acceptance family.
- **Separate future study:** sieve bootstrap (fails AC-N12), any method not in the 12-method set, new DGP domain extensions.

---

# Part VII — Final task / evidence manifest design

## Layer architecture (per GOV-DQ1)

| Layer | Content | Count | Authority |
|-------|---------|-------|-----------|
| 1. Raw identity manifest | 278 `(dgp,kind,β,method)` identities | 278 | Identity only |
| 2. Owner-approved applicability manifest | Approved dispositions (Layer 2 of GOV-DQ1) | TBD by owner | **Owner approval required (GOV-DQ1)** |
| 3. Acceptance-evidence unit registry | Unique `(dgp_id, method_name)` evidence units entering multiplicity denominator | Basis = 148 unique pairs (distributed across 3 families) | Derived from Layer 2; multiplicity per GOV-DQ2 |
| 4. Manifest content hash | SHA-256 of exact serialized Layer-2 bytes | TBD | Certified with owner approval |
| 5. Canonical semantic identity hash | Disposition-aware semantic hash | `941143d60a8b9c12bfed84e8c0fa59a596747c069d8e2cea1183a84d67942b62` (reproducible, fail-closed) | Verified |

## Multiplicity denominator

**Recommended:** unique-procedure evidence units = 148 `(dgp_id, method_name)` pairs, distributed across the 3 method families (HAC, bootstrap, wild-bootstrap). Family-wise α = 0.05 via Holm across families; within-family per-cell `α_cell` via replication-adjusted `√(α_family / E_f)` (recommended) or conservative Bonferroni `α_family / E_f`. A/B series not double-counted (same-witness replication). Confidence levels are a joint endpoint per cell.

**Conditional:** if GOV-DQ1 approves a different eligible set, `E_f` scales accordingly; the formula is unchanged.

## A/B witness identity

Per CLAIM-D4: `∀ f : P_Af ∩ P_Bf ≠ ∅`. The same `(dgp_id, method_name)` witness must pass all 3 levels in both Series A and Series B. Series A seed = 555774268 (fresh, LEGACY-D6); Series B seed = 2026112704 (reserved, LEGACY-D6); seed 2026112703 is CONSUMED and prohibited from re-use.

## Canonical serialization and hashes

- The approved manifest must use a single, owner-authorized schema (harmonize the `beta1`/`beta1_true` mismatch, F-19).
- Content hash (Layer 4) = SHA-256 of exact serialized bytes of the approved manifest.
- Semantic hash (Layer 5) = `941143d6…` (reproducible, ignores proposed dispositions, uses authoritative `task_disposition()`).
- Release Lock (prospective draft, not owner-approved) binds: corrected `_manifest_hash`, manifest file hash, preregistration SHA-256 (`f79afaf…5ea2e`), task-manifest file hash, authoritative semantic hash. **Not owner-approved; not confirmatory-authorizing.**

---

# Part VIII — Prospective inferential validation protocol (proposal only)

**Version:** prospective v2.0-AC11 (new identifier; explicitly prospective, not preregistered before historical results). **Status: proposal only — not frozen, not authorized.**

1. **Exact scientific claim:** For each method family `f ∈ {HAC, bootstrap, wild-bootstrap}`, the method family achieves coverage within `[l − δ_l, l + δ_l]` of nominal at all levels `l ∈ {0.90, 0.95, 0.99}`, with the **same witness** passing in both Series A and Series B (`∀ f : P_Af ∩ P_Bf ≠ ∅`), undercoverage protected at family-wise α = 0.05 (one-sided), power = 90% at `c = l`, overcoverage evaluated separately as conservativeness/efficiency.
2. **Included DGP domain and exclusions:** per Part VI table.
3. **Method families and eligibility rules:** 12-method set (LEGACY-D4); defective methods (HAC as-implemented, DWB, block-wild, subsampling at n=300, ordinary wild under hetero without HC3) excluded from the claim pending prospective correction; N11 excluded from acceptance family pending redesign.
4. **Canonical task identities:** derived from the owner-approved manifest (GOV-DQ1), 278 raw identities → eligible evidence units.
5. **Evidence units and multiplicity family:** 148 unique `(dgp_id, method_name)` pairs; 3 family claims; Holm across families; replication-adjusted `α_cell` within family; A/B not double-counted.
6. **Asymmetric lower-coverage criterion:** one-sided undercoverage test per Part V formula.
7. **Separate upper-coverage / interval-efficiency criteria:** overcoverage reported descriptively (width, efficiency), not a validity gate.
8. **Numerical margin-selection process:** owner selects δ90/δ95/δ99 via the Part V analytical framework; not result-fitted; N = 10,000 insufficient for defensible margins with multiplicity → increase budget or accept larger analytically-justified δ.
9. **α = 0.05 family-level control:** Holm across the 3 families.
10. **β = 0.10 and 90% power:** per Part V.
11. **Required simulation count:** per-cell N sufficient for chosen δ and α_cell (Part C/D tables); N = 10,000 insufficient for δ95 = 0.005 with multiplicity (requires ≈ 22,863–27,898).
12. **Series A/B independent data and same-witness intersection:** independent seeds (555774268 / 2026112704), `∀ f : P_Af ∩ P_Bf ≠ ∅`, fail-closed on conflict.
13. **Duplicate β treatment:** β variants sharing design/innovations are replicates, not independent witnesses.
14. **Invalid interval and invalid-fraction handling:** invalid intervals non-covered in full denominator; invalid_fraction > 0.50 → method×DGP FAILED/stop (frozen §8), implemented fail-closed.
15. **Missing observations and failed computations:** missing replicate-level results = NOT TESTED, never PASS; `covered + uncovered = n_rep`, invalid counted as uncovered.
16. **Multiple-testing and selection-bias control:** Holm across families; within-family `α_cell` controls existential look-elsewhere; no post-hoc method/DGP selection; no false PASS based on a diagnostic band.
17. **Finite-B treatment and quantile convention:** B = 2000, Type-7 quantile retained unless owner approves a prospective change; finite-B downward bias (ΔC = −2C/(B+1)) analytically characterized (F-07) and either corrected or allowed for; empirical magnitude UNKNOWN (forbidden to measure without Monte Carlo).
18. **Runtime/source provenance:** corrected source manifest + runtime pin manifest (6 modules exactly), Release Lock binding, `verify_runtime_provenance_against_manifest()` fail-closed.
19. **Execution-gate and STOP enforcement:** STOP fail-closed; Experiment Gate `can_run_confirmatory` must return ALLOW (critic signoff APPROVED required); Research Status lifted from PAUSED; all LEGACY-D8 preconditions met.
20. **Checkpoint/resume identity:** provenance-checked, tied to approved manifest hash and release lock.
21. **Independent critic review requirements:** external independent critic signoff = APPROVED (LEGACY-D9); critic reviews primary data, code, formulas, evidence independently; OpenCode review does **not** constitute critic signoff.
22. **Final acceptance rule and explicit NO-GO conditions:** ACCEPT if all 3 family claims pass with same witness in both series at α = 0.05 family-wise and power 90% at c = l, with all gates passed and critic signoff APPROVED. **NO-GO if:** any family fails; A/B conflict unresolved; critic signoff not APPROVED; Research Status PAUSED; STOP present; `can_run_confirmatory` NOT ALLOW; any gate fails; margins not pre-specified; N insufficient for chosen δ.

**Prospective method corrections (distinguished):**
- Necessary before validation: HAC bandwidth, prewhiten, block-wild multiplier, invalid-fraction stop, manifest schema.
- Optional sensitivity: finite-B quantile convention, increased B.
- Exclude from limited claim: DWB, block-wild (as-is), ordinary wild under hetero, subsampling at n=300, N11 in acceptance family.
- Separate future study: sieve bootstrap, new methods, broader DGP domain.

**Non-retroactivity:** This protocol is prospective (v2.0-AC11); it does not alter the historical preregistration and is not represented as having been preregistered before historical results were observed.

---

# Part IX — Required implementation plan (dependency-ordered, minimum concrete changes)

Only changes proven necessary by the audit are listed. Existing infrastructure (Experiment Gate, HoldoutGuard, Trial Ledger, registries, Statistical Toolkit, Data Foundation, runtime provenance/TCA components) is reused; no unrelated infrastructure projects opened.

| # | File/module | Current defect / missing requirement | Proposed correction | Tests required | Independent verification | Depends on owner decision | Before preregistration freeze? |
|---|-------------|-------------------------------------|---------------------|----------------|-------------------------|--------------------------|-------------------------------|
| 1 | Approved task manifest (new artifact) | No owner-approved manifest; `beta1`/`beta1_true` schema mismatch (F-19); `task_manifest_hash = NOT CERTIFIABLE` | Owner-approved serialized manifest with single schema; content hash + semantic hash | Schema validation; hash reproducibility; fail-closed on mismatch | Byte-identical hash re-computation | GOV-DQ1 | **Yes** |
| 2 | `ac11_common.py` `task_disposition()` / manifest validation | `BLOCKER_REPORTING` not in `DISPOSITION_VALUES`; APPLICABLE records without owner decision rejected | Keep as-is (fail-closed); document BLOCKER_REPORTING as non-authorizing reporting only | C01–C5 | Deterministic test re-run | GOV-DQ1/DQ3 | **Yes** |
| 3 | `enforce_invalid_fraction_stop()` (guardrails) | Implemented in new candidate but not wired into frozen runner | Wire into any future runner's execution path (owner-authorized integration) | F02, F04 | Fail-closed behavior verified | GOV-DQ1 (manifest) | **Yes** |
| 4 | `verify_release_lock()` + runner `main()` | `verify_release_lock()` defined but never called in any runner's `main()`; no runner cryptographically binds a lock at execution | Implement call in selected runner's `main()` before computation/RNG (isolated staging) | T07 (release-lock false-positive, call order, acyclic binding) | End-to-end gate trace | OD-5 + canonical runner/manifest/lock | **Yes** |
| 5 | Canonical runner selection | No runner fully admissible (all 4 fail on prereg binding / seed formula / seed freshness / lock enforcement) | Owner selects (or rejects) canonical runner; remediate selected runner | Runner compliance matrix | Whole-file SHA-256 + call-site audit | OD-1 | **Yes** |
| 6 | Canonical manifest + release lock | OD-2/OD-3 open; no authoritative lock; version mismatch (RC3-DRAFT lock vs v1.4.0 runners) | Owner selects canonical manifest and authoritative lock; reconcile version strings | Lock verification tests | Hash binding chain audit | OD-2, OD-3 | **Yes** |
| 7 | Seed formula (OD-4) | Frozen 3-arg `comp_seed` vs 4-arg + `btag` implementation conflict; amendment draft NOT APPROVED | Owner resolves (retain frozen, or approve formal amendment) | comp_seed determinism + cross-series disjointness | Deterministic arithmetic verification | OD-4 | **Yes** |
| 8 | M-04 supporting-record erratum (new artifact) | DQ-5 OPEN; two serial-runner identities cited across copies; no formal erratum applied | Owner-approved append-only erratum to `AC11_D10_M04_OWNER_DECISION_RECORD.md` | N/A (documentation) | Primary-source hash/line verification | GOV-DQ5 | **No** (documentation) |
| 9 | Multiplicity denominator rule | No approved denominator; Holm not imported to coverage (correct) | Owner approves denominator rule via governed amendment | Multiplicity unit tests | Analytical reproduction (Part V) | GOV-DQ2 | **Yes** |
| 10 | Statistical margins δ90/δ95/δ99 | Not selected (CLAIM-D2) | Owner selects via Part V analytical framework | N/A (owner judgment) | Analytical verification | CLAIM-D2 | **Yes** |
| 11 | N_REP / validation budget | N = 10,000 insufficient for defensible margins with multiplicity | Increase N (≈ 23,000–28,000 for δ95 = 0.005) or accept larger δ | Power analysis reproduction | Independent analytical re-check | CLAIM-D2 + GOV-DQ2 | **Yes** |
| 12 | Prospective method corrections | HAC, prewhiten, block-wild, DWB defects (F-10–F-13) | Correct in new candidate (not frozen mirror); new preregistration | Method-level deterministic tests | Independent statistician review | CLAIM-D3 (domain) | **Yes** |

**Priority order:** complete items 1–11 (execution preconditions + statistical design) before the new preregistration (v2.0-AC11) is frozen. Item 12 (method corrections) requires a new preregistration and fresh seeds; item 8 (erratum) is documentation and does not block preregistration freeze.

---

# Part X — Consolidated owner decision sheet

## Already owner-confirmed in this conversation (do not re-ask)

| Decision | ID | Status |
|----------|----|--------|
| Claim mode = inferential validity | CLAIM-D1 | OWNER-CONFIRMED |
| Error policy: α=0.05, β=0.10, power 90%, undercoverage stricter, overcoverage separate, margins TBD | CLAIM-D2 | OWNER-CONFIRMED (margins not selected) |
| DGP domain = limited, explicitly predefined | CLAIM-D3 | OWNER-CONFIRMED |
| Series A/B same-witness rule `∀ f : P_Af ∩ P_Bf ≠ ∅` | CLAIM-D4 | OWNER-CONFIRMED |

## Still pending — owner choices required

| Decision | ID | Question | Recommended choice | Status |
|----------|----|----------|-------------------|--------|
| Approved task manifest + exact hash | GOV-DQ1 | Approve the 5-layer manifest architecture and exact serialized bytes/hash? | Approve 5-layer; harmonize `beta1`/`beta1_true`; certify content + semantic hash | OPEN |
| Multiplicity denominator | GOV-DQ2 | Approve denominator rule (148 unique pairs, Holm across 3 families, replication-adjusted `α_cell`)? | Approve formula + 148-pair basis (conditional on GOV-DQ1/CLAIM-D3) | OPEN |
| REPORT_ONLY / METHOD_INAPPLICABLE stance | GOV-DQ3 | Confirm none count as passing evidence; formalize BLOCKER_REPORTING? | Confirm exclusion; BLOCKER_REPORTING remains non-authorizing unless owner formalizes | OPEN |
| 148 vs 153 | GOV-DQ4 | Accept 148 as verified canonical; 153 as unverified legacy; 5 items unresolvable? | Accept as recommended | OPEN (owner acknowledgment) |
| M-04 supporting-record erratum | GOV-DQ5 | Approve formal append-only erratum to M-04 record? | Approve narrow factual erratum | OPEN |
| Numerical margins δ90/δ95/δ99 | CLAIM-D2 | Select margins via Part V framework? | Owner selects (candidates supplied, not chosen here) | OPEN |

## Historical execution identities (owner decision or technical correction)

| Decision | ID | Status | Required before execution |
|----------|----|--------|---------------------------|
| Canonical runner | OD-1 | OPEN | Owner selects runner (or rejects all) |
| Canonical RC2 manifest | OD-2 | OPEN | Owner selects manifest |
| Authoritative release lock | OD-3 | OPEN | Owner selects/establishes lock |
| Seed formula | OD-4 | OPEN | Owner resolves (retain or amend) |
| Runtime lock enforcement | OD-5 | OPEN | Implement `verify_release_lock()` call in `main()` |

## Proposed owner wording (ready for append-only recording)

> **GOV-DQ1:** The owner approves the five-layer task-manifest architecture (raw identity / owner-approved applicability / acceptance-evidence-unit registry / manifest content hash / canonical semantic identity hash) for AC-11, with exact serialized bytes and content hash to be recorded upon manifest approval; the `beta1`/`beta1_true` schema mismatch is to be harmonized in the approved manifest. No manifest is approved until its exact serialized bytes and hashes are explicitly approved.
>
> **GOV-DQ2:** The owner approves the multiplicity denominator as the count of unique `(dgp_id, method_name)` acceptance-evidence units (basis 148 pairs, distributed across the three method families HAC/bootstrap/wild-bootstrap), family-wise α = 0.05 controlled by Holm across families, and within-family per-cell α_cell via the same-witness replication adjustment `√(α_family / E_f)` (conservative Bonferroni `α_family / E_f` as upper bound), conditional on GOV-DQ1 and CLAIM-D3.
>
> **GOV-DQ3:** The owner confirms that no REPORT_ONLY (β = 0.10) or METHOD_INAPPLICABLE (AC-P6 × subsampling, M-04 Option 1) task counts as passing evidence; these receive descriptive-only reporting or exclusion; BLOCKER_REPORTING remains a non-authorizing reporting classification unless separately formalized.
>
> **GOV-DQ4:** The owner accepts 148 as the verified canonical count of unique `(dgp_id, method_name)` pairs (reproducible from primary source), treats 153 as unverified legacy material of unknown origin, and acknowledges that the five-item difference cannot be itemized from available evidence.
>
> **GOV-DQ5:** The owner approves a narrow, factual, append-only erratum to the M-04 supporting record recording the verified serial-runner identities (R1 `ddb5e58c…`, R2 `f9601335…`) with hashes, sizes, and line numbers; distinguishes verified facts from interpretations; preserves the original M-04 entry unchanged; states the M-04 `METHOD_INAPPLICABLE` rationale remains valid; and leaves physical-copy authority and R1/R2 anchoring open.
>
> **CLAIM-D2 margins:** The owner selects numerical margins δ90, δ95, δ99 using the one-sided undercoverage analytical framework (Part V), pre-specified before any confirmatory computation, not result-fitted.

---

# Part XI — Authorization state (GOV-STATE)

| Control | Exact current value | Source |
|---------|-------------------|--------|
| Research Status | **PAUSED** | `exploratory_only_state.json`; Owner Log governance preconditions |
| STOP file (`user_data/autonomous_stop.txt`) | `STOP` (unmodified) | Direct read |
| `can_run_confirmatory` | **NOT ALLOW** | `exploratory_only_state.json`; Experiment Gate |
| `confirmatory_status` | **BLOCKED** | `exploratory_only_state.json` |
| `critic_status` / `d9_approval_status` | **PENDING** | `exploratory_only_state.json`; external independent critic approval is the sole remaining blocker |
| Independent critic signoff | **PENDING** (not APPROVED) | LEGACY-D9; OpenCode review is not critic signoff |
| Experiment Gate verdict | **BLOCK** (critic_signoff not APPROVED, research status PAUSED) | `experiment_gate.py` logic per README_REVIEW_INDEX |
| HoldoutGuard / protected holdout | Closed; not accessed | Project constraint |
| `autonomous_stop.txt` | `STOP` — not modified | Project hard constraint |
| Confirmatory execution authorized? | **NO** | All LEGACY-D8 preconditions unmet; D8 is conditional |
| Monitored seeds accessed? | **NO** | `555774268`, `2026112704`, `2026112703` read only as protocol identifiers |

**All execution preconditions are unmet.** Confirmatory execution remains **NOT ELIGIBLE** until: Research Status lifted from PAUSED, STOP addressed per governance, `can_run_confirmatory = ALLOW`, critic signoff = APPROVED, preregistration SHA-256 recorded, canonical code version designated, seed allocation resolved, and runtime lock enforcement implemented and verified (LEGACY-D8, OD-5).

---

# Part XII — Final recommendation

**CONDITIONAL — SPECIFIC EVIDENCE REQUIRED.**

### Basis
The owner has confirmed the direction and the four statistical claim decisions (CLAIM-D1–D4). The consolidated package is complete and ready for owner review. However, **validation cannot proceed** until the owner resolves the specific evidence items above (GOV-DQ1 manifest bytes/hash, GOV-DQ2 denominator, GOV-DQ3 classification stance, GOV-DQ4 acknowledgment, GOV-DQ5 erratum, CLAIM-D2 margins) **and** the historical execution identities (OD-1–OD-5) and governance preconditions (GOV-STATE) are satisfied. Critic signoff is PENDING; Research Status is PAUSED; STOP is present; `can_run_confirmatory` is NOT ALLOW; no runner is fully admissible; no release lock is authoritative.

### What this is NOT
- Not a statistical PASS.
- Not proof of method validity.
- Not an owner decision (all owner decisions remain with the owner).
- Not authorization for confirmatory execution, Series A/B, or any Monte Carlo computation.
- Not a modification of any governance record, STOP file, or historical Owner Decisions Log.

### Path forward
The owner reviews this single consolidated package, approves the remaining decisions together (Part X wording), then the implementation plan (Part IX) is executed in dependency order, the prospective protocol (Part VIII, v2.0-AC11) is frozen under a new version identifier, the independent critic completes external review, and governance preconditions are met before any confirmatory computation.

---

## Evidence index (primary files inspected, read-only)

- `D:\ft_userdata\GITHUB\AC11_STAGE1_STATISTICAL_REMEDIATION_2026-12-19\README.md`
- `MINIMUM_OWNER_DECISIONS.md`, `OWNER_DECISIONS_REQUIRED.md`, `ACCEPTANCE_CLAIM_OPTIONS.md`, `ACCEPTANCE_LOGIC_SPEC.md`, `TASK_DISPOSITION_CROSSWALK.md`, `ELIGIBILITY_CROSSWALK.md`, `STATISTICAL_FINDINGS_REGISTER.md`, `STAGE1_5_REMEDIATION_REPORT.md` (REMEDIATION_REPORT.md), `PROSPECTIVE_METHOD_CORRECTIONS.md`, `BOOTSTRAP_FINITE_B_ANALYSIS.md`, `SOURCE_PROVENANCE_AUDIT.md`
- `D:\ft_userdata\GITHUB\AC11_FINAL_REVIEW_REMEDIATION_2026-12-19\README.md` + `governance/AC11_OWNER_DECISIONS_LOG_RATIFIED_2026-12-06.md` (47,779 bytes, SHA `B6E4713D…`)
- `D:\ft_userdata\GITHUB\AC11_FINAL_REVIEW_2026-12-19\README_REVIEW_INDEX.md` + `governance/AC11_EXTERNAL_CRITIC_REPORT_RECONCILIATION.md`
- `D:\ft_userdata\GITHUB\AC11_M13_RATIFICATION_2026-12-06\AC11_D10_M13_APPEND_ONLY_ERRATUM_DRAFT.md` (SHA `B341EF6A…`, 20,542 bytes) + `AC11_D10_M13_FORENSIC_RECONSTRUCTION_REPORT.md`
- `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_153_VS_148_RECONCILIATION.md` + `AC11_D10_148_PAIRS.csv/.json` + `AC11_D10_153_VS_148_SETS.json` + `AC11_D10_153_VS_148_HASHES.json`
- `D:\ft_userdata\GITHUB\AC11_153_vs_148_AUDIT_REPORT.txt` (independent bash audit)
- `D:\ft_userdata\user_data\exploratory_only_state.json`, `D:\ft_userdata\user_data\autonomous_stop.txt`

## Git / remote refs (verified before beginning)
- `origin/main = bb46c427b92d36a261d03281cb3f78c845c523b3` — **current**, matches the previously observed main SHA (no change).
- Local `main = dcc14ec130bbbb6d464397819ac23065277c63d1` — diverged from `origin/main`.
- Working branch `ac11-stage1-statistical-remediation-2026-12-19` at `777f89005b00453673fa4af6bf0b40a06c42770a` — matches Stage 1.5 final commit.

---
*End of brief. This document is a decision package only; it authorizes nothing and performs no computation.*
