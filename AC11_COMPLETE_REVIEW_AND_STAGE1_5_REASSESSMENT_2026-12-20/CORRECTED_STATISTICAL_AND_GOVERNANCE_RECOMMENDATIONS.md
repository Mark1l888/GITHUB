# Corrected Statistical and Governance Recommendations

**Project:** HYBRID 3.0 — Phase AC-11 CI Confirmatory Validation  
**Date:** 2026-12-20  
**Convention:** Recommendations are **not** owner-approved decisions. Owner-approved decisions (CLAIM-D1–D4, GOV-DQ1–DQ5, OD-1–OD-5) are identified separately and must not be overwritten.

---

## 1. Corrected Statistical Framework (CLAIM-D2)

### 1.1 One-sided undercoverage test (deterministic, analytical)

For confidence level `l ∈ {0.90, 0.95, 0.99}`, N replications, empirical coverage `ĉ = covered / N` (invalid intervals non-covered in the full denominator):

**Null and alternative:**
- `H₀: c ≤ l − δ` (materially undercovered)
- `H₁: c > l − δ` (not materially undercovered)

**Rejection rule:** Reject H₀ (claim acceptable w.r.t. undercoverage) when:
```
ĉ > (l − δ) + z_{1−α_cell} · SE₀
SE₀ = √((l − δ)(1 − l + δ) / N)
```

**Type I error** at boundary `c = l − δ` is `α_cell` by construction (protects against falsely accepting an undercovered method).

**Power at c = l** (truly nominal method):
```
Power = Φ((δ − z_{1−α_cell} · SE₀) / SE₁)
SE₁ = √(l(1 − l) / N)
```

**Margin calculation** (set Power = 0.90, solve by fixed-point iteration):
```
δ = z_{1−α_cell} · SE₀(δ) + z_{0.90} · SE₁
```

### 1.2 Verified numerical results (N = 10,000, α_cell = 0.05, power = 0.90)

| Level l | SE₁ | Band half-width (1.96·SE₁) | Required δ | δ > band? |
|---------|-----|---------------------------|------------|-----------|
| 0.90 | 0.003000 | 0.005880 | **δ90 = 0.008970** | Yes (1.53×) |
| 0.95 | 0.002179 | 0.004272 | **δ95 = 0.006594** | Yes (1.54×) |
| 0.99 | 0.000995 | 0.001950 | **δ99 = 0.003149** | Yes (1.61×) |

**Interpretation:** The equivalence margin must exceed the sampling-noise band half-width in all cases because claiming equivalence requires more precision than merely "not rejecting."

### 1.3 Multiplicity-adjusted required N (δ95 = 0.005, power = 0.90)

| Evidence-set E_f | α_cell (replication-adjusted) | z_{1−α_cell} | Required N |
|------------------|-------------------------------|--------------|------------|
| 49 (~148/3 per family) | 0.01844 | ≈ 2.09 | ≈ 22,808 |
| 148 (unique pairs) | 0.01061 | ≈ 2.28 | ≈ 25,894 |
| 188 (proposed APPLICABLE) | 0.00942 | ≈ 2.36 | ≈ 26,553 |
| 275 (working applicable) | 0.00778 | ≈ 2.44 | ≈ 27,610 |

**All required N ≫ 10,000.** N = 10,000 is insufficient for defensible margins once family-wise multiplicity control is applied.

**Recommendation:** Increase validation budget to ≈ 23,000–28,000 for δ95 = 0.005 depending on E_f, OR accept larger analytically-justified δ at N = 10,000 (e.g., δ95 ≈ 0.0066 per-cell) as an explicit owner choice — not a silent default.

### 1.4 Marginal vs joint power

Marginal 90% power (one witness passes Series A) does **not** imply 90% joint power (same witness passes both A and B).

| Scenario | Same witness passes both A and B |
|----------|----------------------------------|
| Independent A/B, p = 0.90 each | 0.81 (81%) |
| Perfectly correlated | 0.90 (90%) |
| All 3 families (independent, p_joint = 0.81) | 0.53 (53%) |

**Required pre-registration rules:**
1. Pre-specify witness set per family (no post-hoc selection)
2. Control within-family false-acceptance via `α_cell` (Holm or replication-adjusted `√(α_family / E_f)`)
3. Do not count β variants as independent witnesses without mathematical justification
4. Fail-closed on A/B conflicts — no tie-breaking, no pooling
5. Report marginal and joint power separately
6. Same-witness identity fixed before seeing results

### 1.5 Overcoverage

Overcoverage (`c > l + δ`) is **not** a validity gate under the asymmetric policy. Evaluated separately as conservativeness, with effect on mean interval width and practical efficiency reported descriptively. No false-acceptance control claimed on the overcoverage side.

---

## 2. Corrected Governance Recommendations

### 2.1 GOV-DQ1 — Task Manifest (5-layer architecture)

| Layer | Content | Authority |
|-------|---------|-----------|
| 1. Raw identity manifest | 278 `(dgp,kind,β,method)` identities | Identity only |
| 2. Owner-approved applicability manifest | Approved dispositions | **Owner approval required** |
| 3. Acceptance-evidence-unit registry | Unique `(dgp_id, method_name)` units | Derived from Layer 2 |
| 4. Manifest content hash | SHA-256 of exact serialized Layer-2 bytes | Certified with owner approval |
| 5. Canonical semantic identity hash | Disposition-aware semantic hash | `941143d6…` (verified) |

**Correction:** Harmonize `beta1`/`beta1_true` schema mismatch (F-19) in the approved manifest before any hash is certified. `task_manifest_hash` remains `NOT CERTIFIABLE` until owner approval.

### 2.2 GOV-DQ2 — Multiplicity Denominator

**Recommended:** Unique-procedure evidence units = 148 `(dgp_id, method_name)` pairs distributed across 3 method families (HAC, bootstrap, wild-bootstrap). Family-wise α = 0.05 via Holm across families. Within-family per-cell `α_cell` via replication-adjusted `√(α_family / E_f)` (recommended) or conservative Bonferroni `α_family / E_f`. A/B series not double-counted.

**Conditional:** If GOV-DQ1 approves a different eligible set, `E_f` scales accordingly; formula unchanged.

**Do not** mechanically select 633, 188, 148, 153, or 275 without owner approval of the eligible set.

### 2.3 GOV-DQ3 — REPORT_ONLY / METHOD_INAPPLICABLE

**Confirmed:** No REPORT_ONLY (β=0.10 positive controls, 64 tasks) or METHOD_INAPPLICABLE (AC-P6 × subsampling_studentized, 3 tasks) counts as passing evidence. BLOCKER_REPORTING (23 tasks) remains non-authorizing reporting classification unless separately formalized by owner.

### 2.4 GOV-DQ4 — 148 vs 153

**Recommended:** Accept 148 as verified canonical (reproducible from primary RC2 source map). Treat 153 as unverified legacy material of unknown origin. Do not fabricate the five missing identities. Require production of a 153-cell enumeration before accepting any seed-provenance statement relying on 153.

### 2.5 GOV-DQ5 — M-13 Provenance

**Recommended:** Owner approves a narrow, factual, append-only erratum to `AC11_D10_M04_OWNER_DECISION_RECORD.md` that:
1. Records verified serial-runner identities (R1 `ddb5e58c…` / R2 `f9601335…`) with hashes, sizes, line numbers
2. Distinguishes verified facts from interpretations
3. Preserves original M-04 entry unchanged (append-only convention)
4. States M-04 `METHOD_INAPPLICABLE` rationale remains valid (M-13 does not invalidate M-04)
5. Leaves open: physical-copy authority, R1/R2 anchoring, RC2 manifest governance (OD-2)

This erratum is documentation/remediation only; does not alter M-04, close any other DQ, or authorize execution.

---

## 3. Corrected OD-1–OD-5 Recommendations

### OD-1 — Canonical runner
None of four runners (R1, R2, Version A, Version B) is fully admissible. **Recommendation:** Owner selects (or rejects) canonical runner; remediate selected runner before any confirmatory use.

### OD-2 — Canonical RC2 manifest
Neither `28913cf6…` (RC2) nor `e86c052e…` (RC3-era) recognized as canonical. **Recommendation:** Owner selects canonical manifest.

### OD-3 — Authoritative release lock
No release lock recognized as authoritative. **Recommendation:** Owner selects/establishes authoritative lock binding preregistration SHA, manifest hash, task-manifest hash, semantic hash.

### OD-4 — Seed formula
Frozen prereg element 20 = 3-arg `comp_seed(series_seed, dgp_id, method_name)` no btag. R1/Version A use 4-arg +btag; R2/Version B use 3-arg but bind superseded prereg + consumed seed. **Recommendation:** Owner resolves (retain frozen 3-arg, or approve formal amendment). No btag introduced anywhere in candidate seed implementation.

### OD-5 — Runtime lock enforcement
`verify_release_lock()` defined but never called in any runner's `main()`. **Recommendation:** Implement call in selected runner's `main()` before any computation/RNG, with fail-closed behavior.

---

## 4. Prospective Method Corrections (Required Before Validation)

| # | Defect | Location | Required Correction |
|---|--------|----------|-------------------|
| 1 | Andrews extra square on `alpha_hat`; shared rep-0 lag; raw residuals | `stats_ac.py:202-243` | Per-replication bandwidth; score process; remove unused `x` |
| 2 | Prewhitening pooled φ + double recoloring | `stats_ac.py:1307-1352` | Per-replication φ; correct intercept/slope variance |
| 3 | DWB kernel mismatch; pooled ρ + global divisor | `docs/INDEPENDENT_QUANT_ANALYSIS_EVIDENCE.md` | Matched kernel; uncoupled null path |
| 4 | Block-wild independent per-time multipliers | Algebraic proof | Block-level multiplier design |
| 5 | N11 n=300 vs 2n=600 pooled rows | `dgp_ac.py:224-241` | Exclude from acceptance family pending redesign |
| 6 | C06-B dev-only; not validated | `c06_feasible_variants_dev_corrected.py` | Do not promote; require new evidence |
| 7 | Invalid-fraction stop not wired into runner | `ac11_runner_common.py:453` | Fail-closed enforcement in runner `main()` |
| 8 | Manifest `beta1`/`beta1_true` mismatch | `candidate_task_manifest.json` | Harmonize schema; certify hash |

---

## 5. What Is NOT a Recommendation

The following are **owner decisions**, not recommendations:
- CLAIM-D1 claim mode (inferential validity vs descriptive-only) — OWNER-CONFIRMED
- CLAIM-D2 numerical margins δ90/δ95/δ99 — OWNER DECISION (not selected)
- CLAIM-D3 DGP domain inclusion/exclusion — OWNER-CONFIRMED (limited predefined domain)
- CLAIM-D4 A/B witness rule — OWNER-CONFIRMED (`∀ f : P_Af ∩ P_Bf ≠ ∅`)
- GOV-DQ1–DQ5 — OPEN owner decisions
- OD-1–OD-5 — OPEN owner decisions or technical corrections
- GOV-STATE (Research Status, STOP, Experiment Gate, `can_run_confirmatory`) — NOT CHANGED

---

## 6. Prospective Protocol Outline (v2.0-AC11, proposal only)

A new versioned preregistration must address:
1. Exact scientific claim (family-completion, same-witness, undercoverage-protected)
2. Predefined DGP domain (per Part VI table)
3. Method families and eligibility (defective methods excluded pending correction)
4. Canonical task identities from owner-approved manifest
5. Evidence units and multiplicity (148 pairs, 3 families, Holm, replication-adjusted α_cell)
6. Asymmetric lower-coverage criterion (Part V formula)
7. Separate upper-coverage/interval-efficiency criteria (descriptive only)
8. Numerical margin selection (owner via Part V framework)
9. α = 0.05 family-level control (Holm across 3 families)
10. β = 0.10, power 90%
11. Required simulation count (N sufficient for chosen δ and α_cell; N = 10,000 insufficient for δ95 = 0.005 with multiplicity)
12. Series A/B independent data and same-witness intersection
13. Duplicate β treatment (replicates, not independent witnesses)
14. Invalid interval and invalid-fraction handling (fail-closed)
15. Missing observations and failed computations (NOT TESTED, never PASS)
16. Multiple-testing and selection-bias control
17. Finite-B treatment and quantile convention (B = 2000, Type-7; finite-B downward bias analytically characterized)
18. Runtime/source provenance (corrected source manifest + runtime pin manifest; Release Lock binding)
19. Execution-gate and STOP enforcement
20. Checkpoint/resume identity
21. Independent critic review requirements (external signoff = APPROVED)
22. Final acceptance rule and explicit NO-GO conditions

**Non-retroactivity:** This protocol is prospective; it does not alter the historical preregistration.
