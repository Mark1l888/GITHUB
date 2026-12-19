# AC-11 Multiple Testing Policy — Claim-Bearing CI Coverage Acceptance

**Project:** HYBRID 3.0 — Phase AC-11 CI Confirmatory Validation  
**Package:** `D:\ft_userdata\research_staging\AC11_FINAL_EXECUTION_PACKAGE\`  
**Date:** 2026-11-29  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED; stop files = STOP  
**Status:** FORMAL POLICY — fixed before any new confirmatory calculation; prospective, versioned, transparent.  
**Relationship:** Resolves the ambiguity left in v1.4.0-AC11 §10 (multiple testing for CI coverage acceptance). Operates under preregistration v1.4.0-AC11 (Reading B; 12 methods; fixed MC bands). Does NOT alter acceptance criteria, MC bands, n_rep, or tolerances.

---

## 0. Purpose

The base preregistration v1.1.0-FIXED §13 specifies Holm-Bonferroni (FWER, arbitrary dependence), nominal α=0.05, family = DGPs per method×effect size, for the original Validation A/B **detection** family. v1.1.1-AC11 / v1.2.0-AC11 / v1.3.0-AC11 did **not** restate a multiple-testing policy for the AC-11 **CI-coverage acceptance** criteria (§12 completion criterion).

This policy defines the claim-bearing acceptance family for AC-11 CI coverage, separates cell-level diagnostics from family-level suitability assertions, and states precisely how (and whether) multiplicity is controlled. It is fixed **before** new confirmatory Series A / B calculations.

---

## 1. Exact family of acceptance claims (claim-bearing family)

The claim-bearing family **F** is the set of (method × DGP × confidence-level) cells for which a **PASS** verdict is claimed as evidence that the method achieves valid CI coverage.

Universe of cells (preregistration v1.4.0-AC11 §6 / §6 matrix, Reading B):

- Negative controls: AC-N1…AC-N11 (AC-N12 excluded — Reading B, SIZE_INVALID / METHOD_INAPPLICABLE, no coverage computed).
- Positive controls: AC-P1…AC-P8 (AC-P9 descriptive only; AC-P10 maps to AC-N12 — no coverage computed).
- Methods: 9 bootstrap/wild/bootstrap/subsampling (`ci_methods`) + 3 HAC (`hac_methods`) = 12, restricted per DGP to the size-valid methods in `DGP_SIZE_VALID_CI`.
- Confidence levels: 90%, 95%, 99% (all three must lie in the MC CI band for a method×DGP to count as PASS).

**F** = { (m, d, ℓ) : m size-valid for d per `DGP_SIZE_VALID_CI`, d ∈ {AC-N1…N11, AC-P1…P8}, ℓ ∈ {90%, 95%, 99%}, coverage claim made }.

Cells outside `F` (AC-N12, AC-P10, AC-P9, methods classified SIZE_INVALID / METHOD_INAPPLICABLE for a DGP) are **not** acceptance claims; they are documented blockers or diagnostics only.

The **family-level claim** (AC-11 completion criterion, prereg §12 item 7) is:

> HAC family AND bootstrap family AND wild-bootstrap family each have ≥1 passing method×DGP combination (all three levels within MC CI of nominal) on size-valid DGPs.

This is **conjunctive across the three families** and **disjunctive within each family** (≥1 passing method×DGP). It is NOT a claim that every cell passes.

---

## 2. Separation: cell-level diagnostics vs. family-level assertions

| Layer | What is reported | Decision rule | Multiplicity handling |
|-------|-----------------|---------------|----------------------|
| **Cell-level (diagnostic)** | For each cell (m, d, ℓ): empirical coverage = covered/total; whether coverage ∈ fixed MC CI band; pass_mc_ci flag. | Coverage ∈ [nominal − 1.96·√(nominal(1−nominal)/n_rep), nominal + 1.96·√(nominal(1−nominal)/n_rep)] at fixed n_rep = 10,000. Invalid CIs (NaN/Inf, lo > hi) count as non-covered (covered/total). | Reported per cell. NOT adjusted for multiplicity. Each cell is tested at nominal ≈ 5% two-sided (z = 1.96). |
| **Family-level (assertion)** | For each family (HAC / bootstrap / wild-bootstrap): whether ≥1 method×DGP passes at all 3 levels; overall AC-11 completion. | Completion requires all three families satisfy the ≥1 rule. | The assertion is made on the family rule; the per-cell tests feeding it are unadjusted. The multiplicity caveat is stated explicitly (see §3). |

Cell-level results are **diagnostics**: a PASS means "coverage observed within the pre-registered band"; a FAIL means "coverage observed outside the band." Neither is, by itself, a multiplicity-adjusted proof of validity or invalidity.

---

## 3. Multiple testing: what is and is NOT done

### 3.1 Not done (explicit exclusions, per mission §3 items 4, 5, 8, 9, 10)

- **No automatic Holm-Bonferroni carryover.** The Holm-Bonferroni procedure of v1.1.0-FIXED §13 applies to the original Validation A/B detection family. Its applicability to the AC-11 CI-coverage acceptance family is **not established** and is not silently imported. If a future review wishes to apply FWER control to **F**, the family and adjustment must be declared explicitly and prospectively.
- **No "H0: coverage = nominal, not rejected ⇒ PASS" as proof of validity.** The fixed-band rule is a failure-to-reject rule; it does **not** establish equivalence to nominal and does **not** control false acceptance (see §4).
- **No arbitrary tolerance margin.** No margin beyond the pre-registered MC band is introduced. The band is nominal ± 1.96·√(nominal(1−nominal)/n_rep) at n_rep = 10,000 (90%=[0.8941,0.9059]; 95%=[0.9457,0.9543]; 99%=[0.9880,0.9920]).
- **No expansion of MC acceptance bands** to ease passage. Bands are fixed at n_rep = 10,000 (not n_valid).
- **No criteria changed after seeing results** to obtain a desired PASS. All criteria fixed in v1.4.0-AC11 before confirmatory calculation.

### 3.2 What is done

- **Fixed MC CI band per cell** (pre-registered, n_rep = 10,000). This is the acceptance criterion; it is the same for every cell and is not data-dependent.
- **Honest per-cell reporting** of coverage and in-band/out-of-band status.
- **Family-level ≥1 rule** for HAC / bootstrap / wild-bootstrap (conjunctive across families, disjunctive within).
- **Explicit multiplicity caveat:** because each cell is tested at nominal ≈ 5% two-sided, across |F| cells the family-wise probability of at least one spurious FAIL (for a truly valid method) and the family-wise false-acceptance risk are **not** controlled by the per-cell band. Results are reported with this caveat.

---

## 4. False acceptance and equivalence testing (mission §3 items 6, 7)

### 4.1 The false-acceptance problem

The fixed-band rule accepts (claims validity) when the observed coverage falls in the band, i.e. when a two-sided test of H0: p = nominal fails to reject. Failing to reject H0: p = nominal is **not** evidence that p = nominal. A method whose true coverage p genuinely differs from nominal may, by chance, produce an observed coverage inside the band — a **false acceptance**.

The probability of false acceptance depends on how far p is from nominal and on n_rep = 10,000. For p close to the band edge, false acceptance probability can be material. Therefore the fixed-band rule alone does **not** provide a statistically controlled guarantee against falsely declaring a method valid.

### 4.2 Equivalence testing (TOST)

A statistically correct way to claim "coverage is equivalent to nominal" is the two one-sided tests (TOST) procedure:

- H0: |p − nominal| ≥ δ (not equivalent)
- H1: |p − nominal| < δ (equivalent)

Rejecting H0 at level α establishes equivalence within margin δ with controlled false-acceptance probability.

### 4.3 Policy position

**Equivalence testing (or another explicit false-acceptance control) IS needed for a rigorous claim of coverage equivalence to nominal.** However:

- It requires a pre-registered, scientifically justified equivalence margin δ.
- No such margin exists in v1.1.0-FIXED / v1.3.0-AC11 / v1.4.0-AC11.
- Per mission §3 item 8, no margin is invented here.
- Per mission §3 item 10, no criterion is changed based on seen results.

**Therefore:** AC-11 v1.4.0 proceeds with the **fixed MC CI band** as the acceptance criterion, with the following honest limitations recorded:

1. Cell-level PASS is "coverage within pre-registered band," NOT a controlled equivalence claim.
2. False acceptance is **not** formally controlled at the cell or family level by the fixed-band rule.
3. The exact binomial distribution (covered ~ Binomial(n_rep, p)) and Clopper-Pearson exact intervals are available as a more conservative alternative; FWER control (Holm-Bonferroni) over **F** is available if a future review explicitly adopts it.
4. The open item — a pre-registered equivalence margin δ and/or explicit FWER procedure over **F** — is carried to the independent critic and to the pre-confirmatory review for resolution. It is **not** resolved by inventing a margin.

### 4.4 Exact binomial / FWER applicability

- **Exact binomial:** covered ~ Binomial(n_rep, p_true). An exact (Clopper-Pearson) CI for p can be computed and compared to nominal; exact binomial tests of H0: p = nominal are applicable per cell. These are conservative relative to the normal-approximation MC band.
- **FWER control:** Holm-Bonferroni over **F** controls the family-wise error rate under arbitrary dependence but is **not** applied automatically here. If applied, it must be declared, prospective, and applied only after size-validity gating (AC-1) and power gating, with non-rejections **not** treated as REJECTED/REFUTED (per v1.4.0-DRAFT §10 position preserved).

---

## 5. Selection of "best" method / DGP (mission §3 item 3)

Do **not** select the best-performing method/DGP among tested combinations and report only that one as passing. All cells in **F** are computed and reported honestly. The family rule is "≥1 passing method×DGP," not "select the best." Post-hoc selection of a favorable combination and re-stating the family around it is prohibited (no post-hoc method selection; prereg §12).

---

## 6. Formal claim-bearing acceptance rule (fixed pre-confirmatory)

For AC-11 to claim CI-validity of a method family:

1. For each cell (m, d, ℓ) ∈ **F**: compute coverage = covered/total (n_rep = 10,000; invalid = non-covered).
2. Cell PASS iff coverage ∈ fixed MC CI band at level ℓ (90/95/99). All three levels must pass for (m, d) to count.
3. Family claim: HAC ∧ bootstrap ∧ wild-bootstrap each have ≥1 (m, d) passing all three levels.
4. Report: per-cell coverage + in-band flag (diagnostic); family-level ≥1 result (assertion); multiplicity caveat; false-acceptance limitation (§4.3).
5. No tolerance margin; no band expansion; no Holm-Bonferroni auto-application; no criteria change after results.

---

## 7. Open items carried to independent review

| Open item | Status | Disposition |
|-----------|--------|-------------|
| Equivalence margin δ for TOST false-acceptance control | NOT pre-registered | Carried to independent critic / pre-confirmatory review; not invented here |
| Explicit FWER procedure over family **F** | NOT applied | Available option; not auto-applied |
| Exact binomial (Clopper-Pearson) per-cell intervals vs normal band | Documented alternative | Not substituted for pre-registered band |

---

## 8. Versioning

| Document | Version | Status |
|----------|---------|--------|
| Base preregistration | v1.1.0-FIXED | FIXED (Holm-Bonferroni for Validation A/B detection family) |
| AC-11 preregistration | v1.3.0-AC11 | FIXED (historical) |
| AC-11 preregistration (this policy governs) | v1.4.0-AC11 | FROZEN |
| This multiple testing policy | v1.4.0-AC11-mt | FORMAL, fixed before confirmatory |

*End of AC-11 Multiple Testing Policy. This policy does not authorize confirmatory execution; it fixes the claim-bearing acceptance rule before any new confirmatory calculation.*
