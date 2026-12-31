# AC-11 Prospective Protocol — AC11_PREREGISTRATION_V1_5_0 (DRAFT)

**Project:** HYBRID 3.0 — Phase AC-11  
**Protocol identity:** `AC11_PREREGISTRATION_V1_5_0`  
**Status:** **DRAFT — NON-FROZEN — NON-EXECUTABLE**  
**Version:** 1.5.0 (draft)  
**Date:** 2026-12-21  
**Phase:** 1 — Post-Audit Reconciliation and Prospective Specification (DOCUMENTATION MODE ONLY)  
**Research Status:** PAUSED | **STOP:** ACTIVE | **can_run_confirmatory:** NOT ALLOW | **Experiment Gate:** BLOCK | **D9:** PENDING | **VALID_LOCK:** NOT PROVISIONED  
**Baseline repository:** `D:\ft_userdata\r4_work\evidence\r4_source`, branch `ac11-governance-technical-remediation-2026-12-20`, HEAD `907b9ac988bae13f6c3898ddd52505e7e3ce3679`

---

## 1. Status and non-authorization statement

This document is a **DRAFT**. It is explicitly **NON-FROZEN** and **NON-EXECUTABLE**. It does not authorize confirmatory execution. It does not establish `_manifest_approved=True`. It does not create a VALID_LOCK. It does not fabricate a D9 signature or attestation. It does not change STOP, Research Status, Gate authorization, or `can_run_confirmatory`. It does not bypass the Experiment Gate.

Confirmatory execution remains **NOT ELIGIBLE** until all governance preconditions are met: canonical code version designated, preregistration frozen with SHA-256 recorded, candidate manifest approved, release lock signed, seeds provisioned from the owner-authenticated source, independent D9 critic signoff = APPROVED, Research Status lifted from PAUSED, and `can_run_confirmatory` = ALLOW.

No statistical parameter in this document is adopted as a validated value unless explicitly marked VERIFIED. Unresolved parameters are marked UNRESOLVED and are development blockers, not adopted values.

---

## 2. Relationship to v1.4.0-AC11

- **v1.4.0-AC11 remains frozen and unchanged.** This document does not overwrite, modify, or replace v1.4.0-AC11. No historical preregistration text is altered.
- **Supersession relationship:** `AC11_PREREGISTRATION_V1_5_0` is a prospective amendment that, if adopted, would govern a future confirmatory experiment. It supersedes the *methodological approach* of v1.4.0-AC11 only where explicitly stated below; it does not amend v1.4.0-AC11 itself.
- **Reason for the amendment:** The independent audit (2026-12-21) identified material findings: (i) beta=0.20 and beta=0.40 positive-control variants are mathematically equivalent under the same DGP seed (same X, same innovations, y(0.40)=y(0.20)+0.20·X), so the 27 formal labels collapse to 19 unique configurations; (ii) the DQ2 family artifact is empty and the 441-cell legacy multiplicity constant is not derived from a frozen E_cell; (iii) the term "family" is used for incompatible concepts; (iv) source lineage is split (ac11_runner_common.py differs from its manifest pin; experiment_gate.py is modified and unmanifested); (v) the HAC CI path accepts infinite standard errors (infinite bounds counted as valid/covered); (vi) the 90% global power claim is not demonstrated; (vii) DQ-1 through DQ-5 remain OPEN in the controlling owner log.
- **Explicit statement:** This draft does NOT establish the old v1.4.0-AC11 method-family completion criterion (each of HAC / bootstrap / wild-bootstrap independently passing). Where the new design differs, the difference is stated explicitly. The new protocol never implies that every method family passed when the actual criterion only requires one method from the combined candidate set.

---

## 3. Exact claim being tested

**Claim type:** Option A — DGP-wide claim.

**Exact claim:** For every required unique DGP configuration in the claim universe D (19 configurations, with positive-control beta 0.20/0.40 collapsed into one equivalence class per DGP), at least one eligible candidate method from the frozen candidate-method universe produces a valid confidence interval whose coverage, evaluated under the required Series A/B and confidence-level conditions, passes the cell-level statistical test.

**What the claim is NOT:**
- Not a claim that every method family (HAC, bootstrap, wild-bootstrap) independently passes.
- Not a claim that all methods in a cell pass.
- Not a claim of beta robustness from duplicated beta=0.20/0.40 values.
- Not a claim of 19 statistically independent experiments (independence not separately justified; positive beta cells share seed/X/innovations).
- Not a claim of 90% global power (not demonstrated).

---

## 4. Exact DGP / cell universe

**Source of universe:** DQ1 task manifest `DQ1_OWNER_APPROVAL/AC11_DQ1_TASK_MANIFEST.json`, SHA-256 `1E68D34E51EC762244E73B69511A3B84527BAFDB94A811DDC0EB41A2D5508D41`, recomputed from primary source (not copied from the audit report).

**D:** the set of unique claim cells, one per unique DGP configuration after beta-equivalence handling.

| Kind | DGP configurations | Beta treatment | Count |
|------|-------------------|----------------|-------|
| Negative controls | AC-N1 .. AC-N11 | beta1 = 0.0 (single label each) | 11 |
| Positive controls | AC-P1 .. AC-P8 | beta 0.20 and 0.40 = one equivalence class per DGP | 8 |
| **Total unique claim cells D** | | | **19** |

**Absent from manifest (not in claim universe):** AC-N12 (Reading B blocker; no coverage computed), AC-P9 (regime effect; beta equivalence not established), AC-P10 (not enumerated). These are excluded pending separate resolution.

**Formal beta-labelled labels (retained for traceability only):** 27 (11 × 0.0 + 8 × 0.2 + 8 × 0.4). NOT treated as 27 independent experiments.

**E_cell table (unique claim cells, beta collapsed; recomputed from manifest):**

Negative controls (E_cell = number of candidate methods per DGP):
| Cell d | DGP | E_cell |
|--------|-----|--------|
| d₁ | AC-N1 | 11 |
| d₂ | AC-N2 | 6 |
| d₃ | AC-N3 | 6 |
| d₄ | AC-N4 | 9 |
| d₅ | AC-N5 | 9 |
| d₆ | AC-N6 | 5 |
| d₇ | AC-N7 | 6 |
| d₈ | AC-N8 | 8 |
| d₉ | AC-N9 | 9 |
| d₁₀ | AC-N10 | 6 |
| d₁₁ | AC-N11 | 8 |

Positive controls (equivalence class {0.20, 0.40}; one cell per DGP):
| Cell d | DGP | E_cell |
|--------|-----|--------|
| d₁₂ | AC-P1 | 11 |
| d₁₃ | AC-P2 | 6 |
| d₁₄ | AC-P3 | 6 |
| d₁₅ | AC-P4 | 9 |
| d₁₆ | AC-P5 | 9 |
| d₁₇ | AC-P6 | 8 |
| d₁₈ | AC-P7 | 9 |
| d₁₉ | AC-P8 | 6 |

**Totals:** Negative E_cell sum = 83; Positive E_cell sum = 64; Grand total E_cell (unique claim cells) = 147. Formal beta-labelled identities = 211.

**E_cell is recomputable from the membership list** (`AC11_DQ2_SUCCESSOR_DRAFT.json`). E_cell is NOT taken from the number of rows in any task manifest.

---

## 5. Beta-equivalence treatment

**Verified (primary source):** Positive-control DGPs delegate to `AC-N*` counterparts with the same `seed` (`code/dgp_ac.py`). `dgp_AC_N1_iid`: `rng=_make_rng(seed); x=rng.standard_normal; eps=rng.standard_normal; y=beta0+beta1*x+eps`. Same seed ⇒ identical x and eps ⇒ y(0.40) = y(0.20) + 0.20·x with identical X and residuals.

**Invariance argument (per candidate slope-CI procedure), adding c·X to Y:**
1. Slope estimator shifts by c (OLS: β̂_new = β̂ + c).
2. Residuals unchanged (y_new − Xβ̂_new = y + cX − X(β̂ + c) = y − Xβ̂).
3. Standard errors unchanged (residuals and X unchanged).
4. Bootstrap/subsampling statistics unchanged (same resamples of unchanged residuals).
5. CI bounds shift by c.
6. Coverage indicator unchanged (CI contains true β + c iff original CI contains true β).

**Validity condition:** the standard error must be finite. If SE is NaN or ±Inf, the replicate is invalid (non-covered).

**Exceptions / open items:**
- `hac_confidence_intervals` (`code/stats_ac.py`) validity mask `(~np.isnan(se)) & (se > 0)` does NOT reject ±Inf SE; infinite CI bounds are counted as valid and would count as covered. This is a confirmed defect; it must be fixed in canonical source before pinning.
- AC-P9 (regime effect, beta_weak=0.10 / beta_strong=0.40) is a special case; beta equivalence is NOT established for AC-P9. AC-P9 is excluded from the claim universe pending resolution.
- Bootstrap-seed identity across beta variants is runner-dependent and not confirmed from dgp_ac.py alone (PARTIALLY VERIFIED).

**Design rule:** Positive-control beta 0.20 and 0.40 are represented as one explicit equivalence class per DGP. They are NOT two independent pieces of evidence and do NOT demonstrate beta robustness. No new seed derivation is introduced to make beta cells appear independent.

---

## 6. Family terminology (replacing ambiguous "family")

The generic symbol `f` is not used. "Family" appears only in the defined senses below or as a historical reference to the legacy 441-cell multiplicity artifact (superseded by E_cell from a frozen membership list).

| Term | Definition |
|------|------------|
| DGP configuration | One unique DGP design after beta-equivalence handling (19 total). |
| DGP kind | Negative or positive descriptive stratum. |
| Candidate method | One uniquely identified eligible CI method implementation (name + implementation identity + source hash). |
| Witness | One candidate method evaluated under the complete required Series A/B and confidence-level conditions. |
| Claim cell | The exact unit for which the cell-level statistical claim is made (one per unique DGP configuration, beta collapsed). |
| E_cell | The number of frozen candidate witnesses in that claim cell (recomputable from the membership list). |

**Method inventory (12 unique methods from manifest):** block_bootstrap_studentized, stationary_bootstrap_studentized, block_wild_bootstrap_studentized_mammen, block_wild_bootstrap_studentized_rademacher, dependent_wild_bootstrap_studentized_mammen, dependent_wild_bootstrap_studentized_rademacher, wild_bootstrap_studentized_mammen, wild_bootstrap_studentized_rademacher, subsampling_studentized, hac_andrews, hac_fixed_lag, hac_prewhiten.

**Method grouping (descriptive, not a claim requirement):**
- HAC: hac_andrews, hac_fixed_lag, hac_prewhiten.
- Bootstrap / wild-bootstrap / studentized: the remaining bootstrap, wild-bootstrap, and studentized methods.
- Subsampling: subsampling_studentized (documented blocker at n=300; cannot meet coverage criteria).

The grouping above is descriptive only. The claim requires one passing eligible method per DGP configuration from the combined candidate set, not each group independently.

---

## 7. Candidate witness identity

A **witness** = (claim cell d, candidate method m, implementation identity, implementation version, implementation/source hash, Series A condition, Series B condition, confidence level ℓ ∈ {90%, 95%, 99%}).

Each candidate witness must have:
- Unique claim-cell identity (d ∈ D).
- DGP ID and DGP kind.
- Beta-equivalence class ({0.20, 0.40} for positive; {0.0} for negative).
- Method name.
- Implementation identity and version.
- Exact implementation/source hash (SHA-256).
- Eligibility status (eligible / report-only / method-inapplicable / excluded).
- Exclusion rationale, if excluded.

The complete candidate set per claim cell is listed in `AC11_DQ2_SUCCESSOR_DRAFT.json`. E_cell(d) = |M(d)| is recomputable from that membership list.

---

## 8. Multiplicity procedure

**Notation (all symbols defined):**
- D: exact set of unique claim cells (|D| = 19).
- M(d): exact candidate witness set for cell d.
- E_cell(d) = |M(d)| (from membership list).
- w: a candidate witness in M(d).
- c: a component null hypothesis (one per required condition: Series A/B × confidence level).
- p_(w,c): component p-value for witness w under component c.
- ℓ: confidence level ∈ {90%, 95%, 99%}.
- α: nominal significance level (1 − ℓ).
- δ: minimum detectable effect / coverage deviation (UNRESOLVED; see Section 12).
- n_rep: Monte Carlo replication count (UNRESOLVED).
- k*(ℓ, E_cell): critical value for the one-sided exact binomial test (computable once E_cell, α, δ fixed).

**Witness-level IUT (component nulls):**
For witness w in cell d, the component null hypotheses are H_(w,c): "coverage of w at level ℓ under condition c is at most the null threshold" (one per required Series A/B condition and confidence level). The witness-level p-value is

p_w = max over all required components c of p_(w,c)

The witness rejects all component nulls (passes) iff p_w ≤ α. The null at witness level is the intersection-union: coverage is valid only if ALL component nulls are rejected.

**Cell-level multiplicity adjustment:**
p_cell(d) = min(1, E_cell(d) · min over w ∈ M(d) of p_w)

This is a Bonferroni adjustment over the E_cell(d) frozen witnesses in cell d. The cell null is rejected (cell passes) iff p_cell(d) ≤ α.

**Validity condition for cell-level Bonferroni:** the witness universe M(d) must be frozen BEFORE observing confirmatory outcomes. E_cell(d) is taken from the membership list, not from the number of rows in a task manifest.

**Global IUT (conjunction over cells):**
The global null is the conjunction: "every cell d ∈ D passes." The global p-value is

p_global = max over all required claim cells d ∈ D of p_cell(d)

The global null is rejected iff p_global ≤ α.

**No alpha correction across claim cells:** Because the global hypothesis is a conjunction and the global IUT (p_max) is used, no additional Bonferroni/Sidak correction across cells is applied. Adding one would double-count multiplicity.

**Explicitly NOT claimed:** per-cell Bonferroni is valid without a frozen witness universe; 90% global power; global power derived from a component-level calculation; E_cell from manifest row count.

---

## 9. Exact binomial procedure

For each required (confidence level ℓ, E_cell(d)) combination:

- **Null coverage threshold:** nominal coverage = ℓ (e.g., 0.90, 0.95, 0.99).
- **Delta δ:** UNRESOLVED (audit's illustrative deltas rejected as adopted values; separate simulation study needed).
- **Test:** one-sided exact binomial test: K = number of covered replications out of n_rep; reject H0 (coverage ≥ target) iff K ≥ k*(ℓ, E_cell).
- **Critical value k*:** the smallest k such that P[Binomial(n_rep, p_null) ≥ k] ≤ α, where p_null is the null coverage probability. Computable once n_rep, α, δ are fixed.
- **Actual test size:** nominal α; not empirically validated.
- **Power requirement:** UNRESOLVED (target per-cell / global power defined but not established).
- **Invalid replicate treatment:** a replicate with NaN or ±Inf SE, non-finite CI bound, or lo > hi is INVALID and counted as NON-COVERED. The coverage denominator is TOTAL replications (n_rep), not n_valid. Invalid fraction is reported.
- **Shared random numbers:** positive beta equivalence cells share DGP seed / X / innovations; dependence is documented, not presented as proof of IID.
- **Joint dependence structure:** not assumed IID across cells; the global IUT (max) is valid under arbitrary dependence for the conjunction null.

**Fixed-seed PRNG model (stated explicitly):** A deterministic PRNG sequence with a fixed seed is NOT literally a random sample conditional on that seed. The idealized PRNG model treats the PRNG output as if drawn iid from the specified distribution; this idealization is distinguished from the deterministic reproducibility of the executed sequence. Autocorrelation and block diagnostics may be reported as diagnostics but must not be presented as proof of IID.

---

## 10. Series A / B logic

- Two series: Series A and Series B.
- Series A seed: fresh, independently generated (per owner log D6). Series B seed: reserved, unused (per owner log D6). Historical consumed seed is prohibited.
- Neither series may be skipped due to the other's outcome.
- No changes to methods, criteria, DGP scope, or parameters between series.
- Each cell is evaluated under both Series A and Series B conditions; the witness-level IUT requires both.
- Confirmatory computation only after all gate preconditions pass (Section 1).

---

## 11. Three confidence levels

ℓ ∈ {90%, 95%, 99%}. For each cell and witness, coverage is evaluated at all three levels. The cell passes only if the witness passes at all required levels (component nulls per level). Alpha α = 1 − ℓ per level.

---

## 12. Delta and global power (UNRESOLVED)

- **Delta δ at each confidence level:** UNRESOLVED. The audit's illustrative deltas are NOT adopted. A validated δ requires a separate non-confirmatory simulation study.
- **Global power requirement:** defined as a target but the achievable power and the δ needed are UNRESOLVED. No 90% global power claim is made.
- **Evidence status:** The component-level power arithmetic in the audit (e.g., illustrative 99.63% for one component) is NOT equated to witness, cell, or global power. It is not adopted.
- **Blocker:** If δ and global power cannot be established without a separate non-confirmatory simulation study, that study is a remaining development blocker (see `AC11_PHASE1_REMAINING_BLOCKERS.md`). It is NOT started in this phase.

---

## 13. Invalid replicate rules

- NaN standard error → invalid.
- +Inf or −Inf standard error → invalid (confirmed defect: `hac_confidence_intervals` currently does not reject ±Inf SE; must be fixed).
- Non-finite lower or upper CI bound → non-covered / invalid.
- lo > hi → invalid.
- Invalid replicate: counted as non-covered; denominator is TOTAL replications n_rep; invalid fraction reported.
- No infinite interval may silently count as successful coverage.
- Invalid replicate handling follows the preregistered rule (to be fixed in canonical source + tests).

---

## 14. Report-only and method-inapplicable exclusions

- **Report-only:** beta1 = 0.10 tasks (64 series, per manifest dispositions) are exploratory/report-only, not acceptance-bearing. Excluded from the claim.
- **Method-inapplicable:** three AC-P6 × subsampling_studentized entries classified `METHOD_INAPPLICABLE` per owner log D10 (M-04 Option 1); excluded from computation and PASS; remain traceable in the raw inventory.
- Excluded cells/methods are listed in `AC11_DQ2_SUCCESSOR_DRAFT.json` with exclusion rationale. E_cell reflects only eligible (non-excluded) witnesses.

---

## 15. Source lineage requirements

- The canonical source for each module must be identified by content, commit ancestry, manifest reference, and behavior — NOT by timestamp.
- `stats_ac_ci.py`: single copy present, matches manifest pin `A9626F58828269AFC97EDDC8181C333D0ADED5B4B2CBC121178A5E2683D8F078`.
- `ac11_runner_common.py`: working-tree version `27731495AD9A1C28564BD518B5ACA6DFBA063028F4458836E80C422EFCBAD9AE` differs from manifest pin `02be3980d4b39ab554713cb6dc5db34d03d56965dbacc117a78044bf43fd0924` — reconcile before pinning.
- `experiment_gate.py`: working-tree version `ED50733678EE29CCAED35BA828868E9B41398C159337810F2691E87C46F9C8E7` modified and UNMANIFESTED — add to manifest or de-manifest with rationale.
- Non-finite CI rule (must hold in canonical source): NaN SE → invalid; ±Inf SE → invalid; non-finite lo/hi → non-covered/invalid; invalid replicate per preregistered rule; no infinite interval silently counts as coverage.
- `stop_invalid_fraction_max`: must be wired into runtime or explicitly documented as unwired.
- Runtime hash coverage: must cover all imported modules, configurations, and runner dependencies (currently incomplete; gate/ modules not covered).
- The protocol and source manifest must not point to conflicting lineages.
- No source files altered in this phase.

---

## 16. Candidate-universe manifest requirements

- Bound to protocol version `AC11_PREREGISTRATION_V1_5_0` and candidate-universe version.
- For every candidate witness: claim-cell identity, DGP ID, DGP kind, beta-equivalence class, method name, method grouping (descriptive only), implementation identity, implementation version, exact implementation/source hash, eligibility status, exclusion rationale.
- Every claim cell lists its complete candidate set.
- E_cell(d) recomputable from the membership list.
- `AC11_DQ2_SUCCESSOR_DRAFT.json` is the DRAFT successor (NOT APPROVED; source lineage not yet pinned).

---

## 17. Release Lock requirements

- VALID_LOCK must be SIGNED (owner approval, signer, signature) before confirmatory execution.
- Placeholder runner/manifest/runtime-config hashes must be replaced with actual SHA-256 of executed bytes.
- Release-manifest hash in VALID_LOCK must match the actual release-manifest file hash (current mismatch: lock claims `deeb069a…`, actual file `8C2059B36862FB7455310A8B104692A7D08EA20BAF7BF286EE7DDEB843577A99`).
- Release Lock must bind protocol identity `v1.4.0-AC11` (frozen) and candidate-universe version.
- Fail-closed: any hash mismatch blocks execution.
- No VALID_LOCK created in this phase.

---

## 18. Gate binding requirements

- Experiment Gate (`gate/experiment_gate.py`) must evaluate: hypothesis registered, protocol == `v1.4.0-AC11`, data source permitted, critic_signoff == APPROVED with critic_id, data version matches, params complete, multiplicity family size consistent with frozen E_cell (replace hard-coded `441`), Phase A feasibility (n_eff, mde, expected_power, hypothesis_family_id, multiplicity_method, family_size_m).
- Fail-closed: any missing/invalid check → BLOCK.
- No advisory path authorizes confirmatory.
- `runtime_config_identity` placeholder must be resolved.
- Hard-coded `multiplicity_family_size == 441` (legacy) must be replaced by E_cell from the frozen membership list.

---

## 19. Required owner decisions

The following owner decisions are required before this draft can become executable:

| # | Decision | Status |
|---|----------|--------|
| OD-8 | DQ1 scope-limited closure (manifest existence/integrity + denominator universe) | RECORDED (Entry DQ-1) |
| OD-9 | Beta equivalence class; 19-configuration universe | RECORDED (this draft) |
| OD-10 | DGP-wide claim (Option A); family terminology | RECORDED (this draft) |
| OD-11 | Multiplicity procedure | DEFINED (NOT FROZEN) |
| OD-12 | Delta and power | UNRESOLVED (blocker) |
| OD-13 | Source lineage reconciliation | RECOMMENDED (not done) |
| OD-14 | DQ2 successor | DRAFT (NOT APPROVED) |
| OD-15 | No fabricated approvals | RECORDED |

Additional required: DQ-2 through DQ-5 (OPEN in controlling log); canonical runner identity; canonical manifest; release-lock signature; seed provision; D9 critic signoff.

---

## 20. Independent review requirements

- Independent critic signoff = APPROVED (D9) is mandatory before confirmatory execution; the agent cannot self-approve.
- Independent review of primary data, code, formulas, and evidence.
- External verification of RC2, preregistration, statistical logic, and seed provenance.
- No institutional or external independence is claimed for any earlier verification lineage (per owner log M-13 erratum independence disclosure).

---

## 21. Explicit non-authorization statement

This draft does NOT:
- Authorize confirmatory execution (Series A / B).
- Create or sign a VALID_LOCK.
- Fabricate a D9 signature or attestation.
- Generate or provision confirmatory seeds.
- Access the protected holdout.
- Change STOP, Research Status, Gate authorization, or `can_run_confirmatory`.
- Set `_manifest_approved = True`.
- Bypass any gate.
- Modify frozen v1.4.0-AC11.
- Establish 90% global power.
- Adopt the audit's illustrative deltas.
- Treat 27 beta labels as 27 independent experiments.
- Treat 19 configurations as 19 independent experiments.
- Imply every method family passed.

---

## 22. Decision / evidence status register

| Item | Status |
|------|--------|
| v1.4.0-AC11 frozen, unchanged | VERIFIED (referenced; document not at canonical path) |
| DQ1 manifest exists, 211 identities, 422 series | VERIFIED |
| DQ1 confirmatory_authorization = false | VERIFIED |
| DQ1 owner decision recorded (scope-limited) | RECORDED (Entry DQ-1) |
| Beta equivalence (0.20 = 0.40, same seed) | VERIFIED (with AC-P9 / HAC-InfSE caveats) |
| 19 unique DGP configurations | VERIFIED |
| 147 unique DGP-method identities (beta collapsed) | VERIFIED |
| E_cell per cell recomputed | VERIFIED |
| DGP-wide claim (Option A) | DECIDED |
| "family" ambiguity removed | DECIDED |
| Multiplicity procedure defined | DEFINED (NOT FROZEN) |
| Delta δ | UNRESOLVED (blocker) |
| Global power | UNRESOLVED (not demonstrated) |
| Invalid replicate rules | DEFINED |
| HAC Inf-SE defect | VERIFIED (fix required) |
| Source lineage (runner/gate) | NOT PINNED (reconciliation required) |
| DQ2 successor | DRAFT (NOT APPROVED) |
| Release Lock | UNSIGNED TEMPLATE (placeholders) |
| Gate hard-coded 441 | VERIFIED (to be replaced) |
| Confirmatory execution | NOT AUTHORIZED |

**Overall:** This draft is a complete decision document but remains NON-FROZEN and NON-EXECUTABLE. Statistical parameters (δ, n_rep, power) and source-lineage pinning are unresolved. Do not treat as an authorization to execute.
