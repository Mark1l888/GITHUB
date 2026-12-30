# AC-11 Owner Decisions Addendum — 2026-12-21 (REV2)

**Project:** HYBRID 3.0 — Phase AC-11  
**Phase:** 1 — Post-Audit Reconciliation and Prospective Specification (DOCUMENTATION MODE ONLY)  
**Research Status:** PAUSED | **STOP:** ACTIVE | **can_run_confirmatory:** NOT ALLOW | **Experiment Gate:** BLOCK | **D9:** PENDING | **VALID_LOCK:** NOT PROVISIONED  
**Nature:** APPEND-ONLY record of owner-level decisions taken during Phase 1. Prior entries are never edited or removed. This addendum supplements (does not replace) `governance/AC11_OWNER_DECISIONS_LOG.md`.

**Authority:** Owner explicit delegation for Phase 1 documentation, evidence reconciliation, and prospective specification. This delegation does NOT authorize confirmatory execution, seed provisioning, holdout access, D9 attestation, VALID_LOCK creation, or any change to Research Status / STOP / can_run_confirmatory.

---

## Controlling owner log reference

- Canonical controlling owner log: `governance/AC11_OWNER_DECISIONS_LOG.md`
- SHA-256 (pre-append, existing content): `0E07655EE85DA379D23FA65527E914F1E13C0DB9115AC1EE49DD1746A27B073F`
- SHA-256 (post-append, with Entry DQ-1): `0BDA9F27F4060B9189D33A03B55F014C50DD2D5D6429DB0197561952DF182844`
- Entry DQ-1 appended 2026-12-21 to `governance/AC11_OWNER_DECISIONS_LOG.md` (existing D1–D10, OD-1–OD-7, M-13 ratification preserved byte-for-byte; first 684 lines verified byte-identical to the extract source).

Entry DQ-1 records a scope-limited DQ1 owner decision:
- **Approved:** DQ1 manifest existence & integrity (SHA-256 `1E68D34E51EC762244E73B69511A3B84527BAFDB94A811DDC0EB41A2D5508D41`); denominator/candidate identity universe (211 identities, 422 series, all PENDING_OWNER_DECISION); reconstructed identity set.
- **NOT approved:** task-level eligibility; witness implementation identity; candidate method selection; final claim universe; multiplicity family/denominator; confirmatory execution.

It is impossible to misread Entry DQ-1 as execution authorization.

---

## Decision OD-8 — DQ1 authority and scope (scope-limited closure)

**Formulation:** Reconcile the DQ1 task manifest's free-text owner-approval claim with the controlling owner log, which listed DQ-1 as OPEN / UNRESOLVED.

**Option taken:** Record Entry DQ-1 (above) in the controlling owner log.

**Approved:**
1. Existence and integrity of `DQ1_OWNER_APPROVAL/AC11_DQ1_TASK_MANIFEST.json` (SHA-256 `1E68D34E…D41`, 238,557 bytes).
2. Denominator / candidate identity universe: 211 task identities (83 negative + 128 positive), 422 series executions (211 Series A + 211 Series B), all disposition `PENDING_OWNER_DECISION`.
3. Reconstructed identity set as serialized in the manifest.

**Explicitly NOT approved:**
- Task-level eligibility for any identity or series.
- Witness implementation identity (runner, method binding, code lineage).
- Candidate method selection within any claim cell.
- Final claim universe.
- Multiplicity family / denominator (DQ-2 remains OPEN).
- Confirmatory execution (Series A / Series B).

**Rationale:** The manifest's `confirmatory_authorization` is `false`; every identity is `PENDING_OWNER_DECISION`. DQ1 closure establishes a denominator/candidate universe only and conveys no execution permission, method endorsement, or statistical-validity claim.

**Consequences:** DQ-1 moved from OPEN to RECORDED (scope-limited). DQ-2 through DQ-5 remain OPEN / UNRESOLVED. Confirmatory execution remains NOT ELIGIBLE.

---

## Decision OD-9 — Beta duplication and the true experimental universe

**Formulation:** Resolve whether positive-control beta=0.20 and beta=0.40 are distinct experimental configurations or an equivalence class, and define the statistical experiment universe accordingly.

**Option taken:** Treat beta=0.20 and beta=0.40 as an EXPLICIT EQUIVALENCE CLASS per positive-control DGP, NOT as two independent pieces of evidence.

**Basis (verified from primary source):**
- Positive-control DGPs delegate to `AC-N*` counterparts with the same `seed` (`code/dgp_ac.py`, `POSITIVE_CONTROL_DGPS`).
- `dgp_AC_N1_iid`: same seed ⇒ identical `x` and `eps` draws; `y = beta0 + beta1*x + eps`; therefore `y(0.40) = y(0.20) + 0.20*x` with identical X and residuals.
- For percentile-bootstrap, studentized-bootstrap, wild-bootstrap, and subsampling CI methods: adding c·X to Y shifts the slope estimator by c, leaves residuals/SE/bootstrap statistics unchanged, shifts CI bounds by c, and leaves the coverage indicator unchanged — PROVIDED the standard error is finite.
- Exception: `hac_confidence_intervals` (`code/stats_ac.py`) validity mask `(~np.isnan(se)) & (se > 0)` does NOT reject Inf SE; infinite CI bounds are counted as valid and would count as covered (defect; see Source Lineage). AC-P9 (regime effect, beta_weak=0.10 / beta_strong=0.40) is a special case where equivalence is not established.

**Recomputed universe (from manifest primary source, not copied from audit):**
- Formal beta-labelled DGP identities: 211 (83 negative @0.0 + 128 positive @0.2/0.4).
- Formal (dgp_id, beta1) labels: 27 (11 negative × 0.0 + 8 positive × 0.2 + 8 positive × 0.4).
- Unique DGP configurations: 19 (AC-N1..N11 = 11 negative; AC-P1..P8 = 8 positive). AC-N12, AC-P9, AC-P10 absent from manifest.
- Unique DGP-method candidate identities (beta collapsed): 147 (83 negative + 64 positive).
- Positive beta 0.20/0.40 = one equivalence class per DGP (8 equivalence classes).

**Design principle:** The 27 DGP-beta labels are retained for historical traceability but the statistical experiment universe is defined through the 19 unique DGP configurations. The positive beta values 0.20 and 0.40 are represented as an explicit equivalence class. These duplicated values do NOT demonstrate beta robustness. No new seed derivation is introduced to make beta cells look independent.

**Independence caveat:** The 19 configurations are NOT asserted to be 19 statistically independent random experiments. Positive beta cells share DGP seed / X / innovations across beta=0.20 and 0.40, inducing dependence. Independence is not separately justified.

**Explicitly NOT claimed:** beta robustness from duplicated values; 27 independent experiments; 19 independent experiments.

---

## Decision OD-10 — Remove the ambiguous "family" variable; claim definition

**Formulation:** Eliminate the incompatible uses of "family" (HAC/bootstrap/wild-bootstrap method families; negative/positive DGP kinds; the 441-cell legacy multiplicity family; AD-1 family notation). Select the defensible claim: DGP-wide (Option A) vs separate method-family claims (Option B).

**Option taken:** Option A — DGP-wide claim.

**Claim (final):** Every required unique DGP configuration (the 19 configurations, with positive beta 0.20/0.40 collapsed into one equivalence class per DGP) must have at least one passing eligible method from the entire frozen candidate-method universe.

**Terminology adopted (replacing ambiguous "family"):**
- **DGP configuration:** one unique DGP design after beta-equivalence handling (19 total).
- **DGP kind:** negative or positive descriptive stratum.
- **Candidate method:** one uniquely identified eligible CI method implementation.
- **Witness:** one candidate method evaluated under the complete required Series A/B and confidence-level conditions.
- **Claim cell:** the exact unit for which the cell-level statistical claim is made (one per unique DGP configuration, beta collapsed).
- **E_cell:** the number of frozen candidate witnesses in that claim cell (recomputed per-DGP table in Section C of the findings report; positive total 64, negative total 83, grand total 147).

**Rationale for Option A (DGP-wide) over Option B (separate method-family claims):**
- Owner log D5 documented the subsampling method-family as a genuine blocker that CANNOT be met at n=300 (no single subsampling block length achieves coverage within MC CI at all three levels across AC-N6/AC-N8/AC-N12). Requiring each method family (HAC, bootstrap, wild-bootstrap) to independently pass would make the subsampling family's documented infeasibility a fatal condition.
- Owner log D3 (Reading B) treats AC-N12 / AC-P10 as a documented statistical blocker with no coverage computed.
- A DGP-wide claim ("at least one passing eligible method per DGP configuration") is consistent with the documented blockers and avoids requiring every method family to pass.
- The frozen v1.4.0-AC11 method-family completion criterion is NOT silently replaced; where the new design supersedes the old criterion, it is stated explicitly below.

**Explicit non-supersession statement:** The new protocol (v1.5.0 DRAFT) does NOT establish the old method-family completion criterion (each of HAC / bootstrap / wild-bootstrap independently passing). If the new design is adopted, it replaces the old criterion with the DGP-wide claim above; the new protocol never implies that every method family passed when the actual criterion only requires one method from the combined candidate set.

**Generic symbol `f`:** Not used without a single defined meaning. "Family" appears only in the specific, defined senses above or as a historical reference to the legacy 441-cell multiplicity artifact (now superseded by E_cell from a frozen membership list).

---

## Decision OD-11 — Multiplicity specification (frozen / not frozen)

**Formulation:** Formalize the multiplicity procedure: p_w, per-cell adjustment, global IUT, alpha, E_cell from membership list (not manifest row count).

**Option taken:** Define the procedure symbolically in the prospective protocol (v1.5.0 DRAFT) and classify the multiplicity specification as **NOT FROZEN** until the candidate-method universe is pinned with exact implementation hashes and a DQ2 successor membership list is approved.

**Definitions (adopted in v1.5.0 DRAFT):**
- D: exact set of unique claim cells (one per unique DGP configuration, beta collapsed).
- M(d): exact candidate witness set for cell d (candidate method + implementation identity + source hash).
- E_cell(d) = |M(d)| (from membership list, recomputable).
- p_w = max over all required components of p_(w,c) (witness-level IUT).
- p_cell = min(1, E_cell * min_w p_w) (per-cell Bonferroni over the frozen witness set).
- p_global = max over all required claim cells p_cell (global IUT for the conjunction).
- alpha, delta, n_rep, invalid-replicate handling, report-only and method-inapplicable exclusions defined per cell.

**Validity conditions:**
- Bonferroni per-cell is valid ONLY if the witness universe M(d) is frozen BEFORE observing confirmatory outcomes.
- No alpha correction across claim cells is added when the global hypothesis is a conjunction and the global IUT (p_global = max p_cell) is used.
- E_cell is never taken from the number of rows in a task manifest; it is recomputed from the membership list.
- The number of rows in the DQ1 task manifest (211) is NOT used as E_cell.

**Explicitly NOT claimed:** 90% global power (not demonstrated); per-cell Bonferroni validity without a frozen witness universe; global power from a component-level calculation.

---

## Decision OD-12 — Delta and power status

**Formulation:** Define delta at each confidence level, the one-sided exact binomial test, critical values, and the global power requirement; establish evidence status.

**Option taken:** Delta and global power are left as an EXPLICITLY UNRESOLVED status. The audit's illustrative deltas are NOT adopted. No 90% global power claim is made.

**Status:**
- Null coverage threshold: nominal (90% / 95% / 99%) — defined, not adopted as validated.
- Delta at each confidence level: UNRESOLVED (no validated delta; audit's illustrative deltas rejected as adopted values).
- One-sided exact binomial test: defined in protocol; critical value k* for each (level, E_cell) combination computable once E_cell and delta are fixed.
- Actual test size: defined (nominal alpha); not empirically validated.
- Power requirement: defined as a target (e.g., per-cell / global power) but the required delta and global power cannot be established without a separate non-confirmatory simulation study.
- Invalid replicate treatment: defined (counted as non-covered; invalid fraction reported).
- Shared random numbers / joint dependence: documented as a dependency risk (positive beta equivalence class shares seed/X/innovations); not presented as proof of IID.
- Fixed-seed PRNG model: stated as an idealized model, distinguished from deterministic reproducibility of the executed sequence.

**Blocker:** If the chosen delta and global power cannot be established without a separate non-confirmatory simulation study, this is recorded as a remaining development blocker (see `AC11_PHASE1_REMAINING_BLOCKERS.md`). That study is NOT started in this phase.

---

## Decision OD-13 — Canonical source-lineage recommendation (no source altered)

**Formulation:** Determine the canonical source lineage for ac11_runner_common.py, experiment_gate.py, stats_ac_ci.py; resolve non-finite CI handling; confirm stop_invalid_fraction_max wiring; resolve hash coverage.

**Option taken (recommendation only; no source files altered in this phase):**
- `stats_ac_ci.py`: single copy present, matches its manifest pin (`A9626F58…`). Treat as canonical for CI coverage computation, subject to the HAC cross-path consistency fix.
- `ac11_runner_common.py`: working-tree version (`27731495…`) DIFFERS from manifest pin (`02be3980…`). Recommend reconciling: either restore the manifest-pinned version or update the manifest to the working-tree version, with a documented rationale. Do not select based on timestamp.
- `experiment_gate.py`: working-tree version (`ED507336…`) modified and UNMANIFESTED (not in `code/SHA256_MANIFEST.json`). Recommend adding to the source manifest or explicitly de-manifesting with rationale; hard-coded `multiplicity_family_size == 441` is a placeholder governance assertion to be replaced by E_cell from the frozen membership list.
- Non-finite CI: `hac_confidence_intervals` accepts Inf SE (infinite bounds counted as valid/covered). Required behavior: NaN SE → invalid; +Inf / -Inf SE → invalid; non-finite lo/hi → non-covered/invalid; invalid replicate handled per preregistered rule; no infinite interval silently counts as successful coverage. Fix required in canonical source + tests before pinning.
- `stop_invalid_fraction_max`: not confirmed wired into runtime. Recommend wiring + test, or explicitly document as unwired.
- Runtime hash coverage: incomplete (gate/ modules and full runner coverage missing; VALID_LOCK source-manifest fields are placeholders). Recommend completing coverage.

**Explicitly NOT done:** No source file altered. No canonical version finally selected pending the above reconciliation. Source manifest and protocol must not point to conflicting lineages.

---

## Decision OD-14 — DQ2 successor status

**Formulation:** Prepare a versioned DQ2 successor design; do not mark APPROVED if any implementation hash or membership decision is unresolved.

**Option taken:** Create `AC11_DQ2_SUCCESSOR_DRAFT.json` as a clearly labelled **DRAFT** successor specification (NOT an executable authorization artifact). It records the proposed unique candidate-universe structure (claim-cell identity, DGP ID, kind, beta-equivalence class, method name, implementation identity/version/hash, eligibility status, exclusion rationale) and the E_cell table recomputed from the manifest. It is bound to the prospective protocol version (AC11_PREREGISTRATION_V1_5_0_DRAFT) and candidate-universe version. It is NOT marked APPROVED because source lineage is not yet pinned and implementation hashes are not all resolved.

---

## Decision OD-15 — No fabricated approvals or attestations

**Formulation:** Do not fabricate signatures, attestations, D9 approvals, or external trust material.

**Option taken:** No signature, cryptographic attestation, or D9 approval is created, simulated, or implied anywhere in this phase. VALID_LOCK remains UNSIGNED. D9 remains PENDING. can_run_confirmatory remains NOT ALLOW. The governing state (PAUSED / STOP / BLOCK / NOT ALLOW / PENDING / NOT PROVISIONED) is unchanged.

---

## Summary: what is authorized vs NOT authorized in this phase

**Authorized (this phase only):**
- Documentation, evidence reconciliation, finding verification.
- Source inspection and hash computation (read-only).
- Append-only owner decisions recorded in the controlling log and this addendum.
- Prospective (DRAFT, NON-FROZEN, NON-EXECUTABLE) protocol specification.
- DRAFT DQ2 successor specification.
- Erratum correcting the historical reporting record (append-only, no in-place edits).

**NOT authorized (and not done):**
- Confirmatory execution (run_ac11_confirmatory.py not executed).
- Confirmatory seed generation or provisioning.
- Protected holdout access.
- Series A or Series B execution.
- Confirmatory Monte Carlo.
- VALID_LOCK creation or signing.
- D9 signature or attestation (fabricated or real).
- Changes to STOP, Research Status, Gate authorization, or can_run_confirmatory.
- `_manifest_approved = True`.
- Bypassing any gate.
- Commit or push.
- Modification of frozen v1.4.0-AC11 preregistration.
- Overwriting or silently rewriting historical audit reports.
- Resetting, discarding, stashing, or overwriting pre-existing working-tree changes.
