# AC-11 Multiple Testing Open Decision — HYBRID 3.0

**Project:** HYBRID 3.0 — Phase AC-11 CI Confirmatory Validation  
**Package:** `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc1\docs\`  
**Date:** 2026-11-29  
**Status:** OPEN DECISION — requires owner and/or independent statistical expert resolution  
**Relationship:** Companion to `AC11_MULTIPLE_TESTING_POLICY.md` (formal policy).  
**Preregistration:** v1.4.1-RC1-DRAFT (§10 references this document for open items).

---

## 1. Problem statement: false acceptance under the fixed MC CI band

The AC-11 CI-coverage acceptance criterion uses a fixed Monte Carlo CI band around nominal:

- 90%: [0.8941, 0.9059]
- 95%: [0.9457, 0.9543]
- 99%: [0.9880, 0.9920]

at fixed n_rep = 10,000. A method×DGP cell "passes" when the observed empirical coverage
(coverage = covered/total) falls within this band.

This is a **failure-to-reject** rule: it does not reject H0: p = nominal when the observed
coverage is inside the band. Failing to reject H0: p = nominal is **not** evidence that
p = nominal. A method whose true coverage p genuinely differs from nominal may, by chance,
produce an observed coverage inside the band — a **false acceptance**.

---

## 2. Worked example: p = 0.895 for nominal 90%

Consider a method whose true coverage probability is p = 0.895 (slightly below the nominal
90%). With n_rep = 10,000 replications, the number of covered replications
covered ~ Binomial(n=10000, p=0.895).

The observed coverage is covered/10000. The 90% acceptance band is [0.8941, 0.9059].

The probability of a false acceptance (observed coverage inside the band despite
true p = 0.895 ≠ 0.90) is:

P(0.8941 ≤ covered/10000 ≤ 0.9059 | p = 0.895)
= P(8941 ≤ covered ≤ 9059 | p = 0.895)

Using the normal approximation to the binomial:
- Mean = 10000 × 0.895 = 8950
- SD = √(10000 × 0.895 × 0.105) = √939.75 ≈ 30.66

Z-scores:
- Lower: (8941 − 8950) / 30.66 ≈ −0.29
- Upper: (9059 − 8950) / 30.66 ≈ +3.55

P(−0.29 ≤ Z ≤ 3.55) ≈ Φ(3.55) − Φ(−0.29) ≈ 0.9998 − 0.3859 ≈ **0.6139**

So there is approximately a **61.1% chance** of falsely accepting a method whose true
coverage is 0.895 (5 percentage points below nominal) as "passing" the 90% CI-coverage
criterion.

This demonstrates that the fixed MC CI band does **not** control false acceptance. The band
controls the false-rejection rate (Type I error of the coverage test) at ~5% per cell, but
says nothing about the false-acceptance rate.

---

## 3. Disjunctive family-level rule compounds the problem

The AC-11 completion criterion (§16) is conjunctive across families and disjunctive within:

> HAC AND bootstrap AND wild-bootstrap families each have ≥1 passing method×DGP combination.

Because the rule is disjunctive within each family (≥1 passing), the probability that at
least one cell spuriously passes increases with the number of cells tested. With 153 compute
cells per series, even a modest per-cell false-acceptance probability can yield a
material family-wise false-acceptance risk.

This is **not** controlled by the fixed MC CI band, which is a per-cell failure-to-reject
rule at ~5% two-sided (z=1.96).

---

## 4. Why Holm-Bonferroni is not automatically applied

The base preregistration v1.1.0-FIXED §13 specifies Holm-Bonferroni (FWER control) for the
original Validation A/B **detection** family (hypothesis tests). Its applicability to the
AC-11 **CI-coverage acceptance** family is not established.

The AC-11 CI-coverage acceptance is a different inferential task:
- Validation A/B: detect an effect (reject H0: β₁ = 0) — multiplicity matters for false
  discoveries.
- AC-11 CI coverage: verify that coverage is within a band — multiplicity matters for
  false acceptance.

Holm-Bonferroni controls FWER for rejection decisions. It does **not** directly address
false acceptance under a failure-to-reject rule. Applying Holm-Bonferroni to the CI-coverage
family would require re-framing each cell as a hypothesis test (H0: p ≠ nominal vs H1: p =
nominal, an equivalence test), which is not what the fixed band does.

---

## 5. Proposed options (no delta selected here)

### Option A: Two One-Sided Tests (TOST) + equivalence margin δ

Replace or supplement the fixed band with an equivalence test:

- H0: |p − nominal| ≥ δ (not equivalent)
- H1: |p − nominal| < δ (equivalent within margin δ)

Rejecting H0 at level α establishes equivalence with controlled false-acceptance probability.

**Required:** a pre-registered, scientifically justified equivalence margin δ. No such margin
exists in v1.1.0-FIXED / v1.3.0-AC11 / v1.4.0-AC11 / v1.4.1-RC1. **This document does NOT
select δ.**

### Option B: Family-wise error control (Holm-Bonferroni) over the CI-coverage family

Apply Holm-Bonferroni explicitly and prospectively to the family F of (method × DGP × level)
cells, after size-validity gating. Non-rejections are NOT treated as REJECTED/REFUTED.

**Required:** explicit declaration of the family F, the adjustment procedure, and the
interpretation of adjusted results. **This document does NOT adopt this automatically.**

### Option C: Descriptive coverage diagnostics only (no claim of validity)

Report per-cell coverage = covered/total vs the fixed MC CI band as diagnostic only. Make no
family-level claim of validity. The ≥1 passing rule is descriptive, not inferential.

**Required:** explicit statement that no validity claim is made. **This document does NOT
adopt this as the sole approach.**

---

## 6. Elements requiring owner or independent statistical expert decision

| Open item | Decision needed from | Status |
|-----------|---------------------|--------|
| Equivalence margin δ (for TOST) | Owner + independent statistical expert | OPEN — not selected |
| Whether to apply FWER control (Holm-Bonferroni) over family F | Owner + independent statistical expert | OPEN — not auto-applied |
| Whether AC-11 acceptance is descriptive-only or claim-bearing | Owner + independent critic | OPEN |
| Whether to require exact binomial (Clopper-Pearson) intervals vs normal band | Independent statistical expert | OPEN |

---

## 7. What is NOT done in this document

- Does NOT select an equivalence margin δ.
- Does NOT apply Holm-Bonferroni automatically.
- Does NOT change the fixed MC CI band.
- Does NOT change acceptance criteria, n_rep, or any tolerance.
- Does NOT invent any margin or tolerance.

*End of open decision document. This document records open items; it does not resolve them.*
