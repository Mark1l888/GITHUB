# AC11 C06 Historical Evidence Impact Assessment

**Project:** HYBRID 3.0 — AC-11  
**Component:** C06 sandwich covariance defect (double-X in meat, Bread ≠ Jacobian)  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED  
**Date:** 30.11.2026  
**Task:** Historical evidence impact mapping ONLY — no editing of historical results, no new experiments.

---

## 0. Purpose

This document maps the confirmed C06 sandwich implementation defect to existing AC-11 historical evidence. It identifies every known result that used the defective covariance implementation, classifies each result's status, and produces an impact register. Historical results are NOT edited or corrected.

The defect: production `_white_sandwich`/`_hac_sandwich` multiply `score_slope` (which already contains the regressor xᵢ) by X again, producing x⁴ instead of x² in the meat; production Bread B = X′WX is not the estimating-equation Jacobian. All C06 variants (C06-B, C06-A, C06-SIMPLE, C06-ORACLE, C06-C) are affected.

Point estimates β are NOT affected (from t-IRLS, separate from sandwich). All covariance-dependent outputs are invalidated.

---

## 1. Affected Implementation — Call Path Summary

| Variant | Entry point | Sandwich function | Defective meat? | Defective bread? |
|---------|-------------|-------------------|-----------------|------------------|
| C06-B | `run_c06_b` → `run_c06_feasible_core` | `_white_sandwich` | Yes | Yes |
| C06-A | `run_c06_a` → `run_c06_feasible_core` | `_white_sandwich` | Yes | Yes |
| C06-SIMPLE | `run_c06_simple_feasible` | `_white_sandwich` | Yes | Yes |
| C06-ORACLE | `run_c06_oracle` → `_c06_oracle_pipeline` | inline copy | Yes | Yes |
| C06-C | `run_c06_c` → `run_c06_feasible_core` | `_hac_sandwich` | Yes | Yes |

All variants share the same defective construction. No variant has a distinct implementation.

---

## 2. Inventory of Affected Historical Evidence

### 2.1 Phase 15 — C06-ORACLE baseline

| Result | Metric | Value | Status | Rationale |
|--------|--------|-------|--------|-----------|
| Phase 15 C06-ORACLE | SE/emp SD | 1.0135 | Covariance-dependent invalidated | Uses same inline meat logic in `_c06_oracle_pipeline` |
| Phase 15 C06-ORACLE | t_SD | 0.9949 | Covariance-dependent invalidated | Derived from SE |
| Phase 15 C06-ORACLE | Type I error | 0.0498 | Covariance-dependent invalidated | Uses t-stat from defective SE |
| Phase 15 C06-ORACLE | Coverage 90/95/99 | 0.9052/0.9502/0.9900 | Covariance-dependent invalidated | Uses CI from defective SE |
| Phase 15 C06-ORACLE | β̂ (point estimate) | — | Point estimates potentially reusable | β from t-IRLS, independent of sandwich |

**Source:** `research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\code\c06_feasible_variants.py` `run_c06_oracle` → `_c06_oracle_pipeline` (inline defective meat)

### 2.2 Phase 16 — C06-SIMPLE

| Result | Metric | Value | Status | Rationale |
|--------|--------|-------|--------|-----------|
| Phase 16 C06-SIMPLE | SE/emp SD | 0.8467 | Covariance-dependent invalidated | Uses `_white_sandwich` |
| Phase 16 C06-SIMPLE | t_SD | 1.2034 | Covariance-dependent invalidated | Derived from SE |
| Phase 16 C06-SIMPLE | Type I error | 0.0970 | Covariance-dependent invalidated | Uses t-stat from defective SE |
| Phase 16 C06-SIMPLE | Coverage 90/95/99 | 0.8338/0.9030/0.9674 | Covariance-dependent invalidated | Uses CI from defective SE |
| Phase 16 C06-SIMPLE | β̂ (point estimate) | — | Point estimates potentially reusable | β from t-IRLS |

**Source:** `run_c06_simple_feasible` → `_white_sandwich`

### 2.3 Phase 17/18 — C06 variants on AC-N12

**File:** `research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\results\development\c06_feasible_variants_results.json`  
**SHA-256:** `9909927F92991C32ED759F53C2C87CDA0ECD18B466E32BB0D6C3D7FA7D4FB9E9`

| Variant | SE/emp SD | t_SD | Type I | Cov90/95/99 | Status |
|---------|-----------|------|--------|-------------|--------|
| C06_ORACLE | ~1.01 | ~1.0 | ~0.05 | ~0.90/0.95/0.99 | Covariance-dependent invalidated |
| C06_SIMPLE | ~0.85 | ~1.20 | ~0.097 | ~0.83/0.90/0.97 | Covariance-dependent invalidated |
| C06_A | — | — | — | — | Covariance-dependent invalidated (requires source verification) |
| C06_B | 1.0156 | 1.0514 | 0.0494 | 0.9074/0.9506/0.9878 | Covariance-dependent invalidated |
| C06_C | — | — | 0.189 | — | Covariance-dependent invalidated (HAC, catastrophic) |

**Note:** C06-A and C06-C full results require source/configuration verification — their exact values are not documented in the immediately available files but they use the same defective `_white_sandwich`/`_hac_sandwich`.

### 2.4 Phase 19 — Independent reproduction

**File:** `research_staging\PHASE19_C06B_FINAL_QUALIFICATION\results\numerical_reproduction\c06b_independent_reproduction_results.json`  
**SHA-256:** `ECB4FB7B007BDC8C1B6915EEF15F7AEB499743BDE8AB94D8FB7287EE40746549`

| Metric | Value | Status | Rationale |
|--------|-------|--------|-----------|
| SE/emp SD | 1.0133 | Covariance-dependent invalidated | Independent implementation has same defect |
| t_SD | 1.0180 | Covariance-dependent invalidated | Derived from defective SE |
| Type I | 0.0500 | Covariance-dependent invalidated | Uses t-stat from defective SE |
| Coverage 90/95/99 | 0.9066/0.9500/0.9882 | Covariance-dependent invalidated | Uses CI from defective SE |

**Source:** `c06b_independent_reproduction.py` — independently written but has identical defective sandwich logic (confirmed: same SHA-256 `7FF02F1BC76F06A668A3535BE7614AC21085BBC724DFABE8E8867F2BC83AF1C8`)

### 2.5 PHASE20 — Mathematical verification

**Document:** `research_staging\PHASE20_C06B_FINAL_FREEZE\docs\C06B_FINAL_MATHEMATICAL_VERIFICATION.md`

| Section | Claim | Status | Required action |
|---------|-------|--------|-----------------|
| §0 Executive Verdict | "No implementation defects found" | **ERROR — requires retraction** | Defect confirmed by independent verification |
| §0 | "0 defects found" (subagent #1) | **ERROR — requires retraction** | Double-X defect and Bread≠Jacobian confirmed |
| §2 Step 7 | Meat: M = X'diag(score²)X | **ERROR — requires correction** | Should be M = S′S from full score vectors |
| §2 Step 7 | Bread: B = X'WX | **ERROR — requires correction** | Should be A = −∑∂s/∂β′ |
| §3.8 | Bread vs Jacobian subtlety | PARTIALLY CORRECT | Correctly identifies subtlety but misclassifies as "second-order" and doesn't connect to double-X defect |
| §6 | White vs HAC justification | Requires review | HAC (C06-C) "empirically found to fail catastrophically" — consistent with defective meat |
| §8 | SE/emp SD ≈ 1.01 as evidence of validity | **ERROR — requires retraction** | ≈1.01 is coincidental error cancellation, not validation (proven by scale test in independent verification §8) |

**Overall:** PHASE20 document's blessing of the sandwich implementation is erroneous and requires retraction/correction.

---

## 3. Impact Classification Register

| # | Evidence item | Classification | Point estimates reusable? | Covariance-dependent invalidated? | Requires source/config verification? | Unaffected? |
|---|---------------|----------------|--------------------------|-----------------------------------|--------------------------------------|-------------|
| 1 | Phase 15 C06-ORACLE SE/empSD=1.0135 | Covariance-dependent invalidated | Yes | Yes | No | No |
| 2 | Phase 15 C06-ORACLE t_SD=0.9949 | Covariance-dependent invalidated | Yes | Yes | No | No |
| 3 | Phase 15 C06-ORACLE Type I=0.0498 | Covariance-dependent invalidated | Yes | Yes | No | No |
| 4 | Phase 15 C06-ORACLE coverage 90/95/99 | Covariance-dependent invalidated | Yes | Yes | No | No |
| 5 | Phase 15 C06-ORACLE β̂ | Point estimates potentially reusable | Yes | N/A | No | N/A |
| 6 | Phase 16 C06-SIMPLE SE/empSD=0.8467 | Covariance-dependent invalidated | Yes | Yes | No | No |
| 7 | Phase 16 C06-SIMPLE t_SD=1.2034 | Covariance-dependent invalidated | Yes | Yes | No | No |
| 8 | Phase 16 C06-SIMPLE Type I=0.0970 | Covariance-dependent invalidated | Yes | Yes | No | No |
| 9 | Phase 16 C06-SIMPLE coverage 90/95/99 | Covariance-dependent invalidated | Yes | Yes | No | No |
| 10 | Phase 16 C06-SIMPLE β̂ | Point estimates potentially reusable | Yes | N/A | No | N/A |
| 11 | Phase 17/18 results JSON (all variants) | Covariance-dependent invalidated | Yes | Yes | Partial (C06-A, C06-C values) | No |
| 12 | Phase 19 reproduction results JSON | Covariance-dependent invalidated | Yes | Yes | No | No |
| 13 | Phase 19 β̂ | Point estimates potentially reusable | Yes | N/A | No | N/A |
| 14 | PHASE20 verification document | Requires retraction/correction | N/A | N/A | No | No |
| 15 | N_REP=5,000 development investigation | Covariance-dependent invalidated | Yes | Yes | No | No |
| 16 | Previous Type I error claims (≈0.05) | Covariance-dependent invalidated | Yes | Yes | No | No |
| 17 | Previous CI coverage claims (≈nominal) | Covariance-dependent invalidated | Yes | Yes | No | No |
| 18 | SE/empSD ≈ 1.01 claims | **Not valid evidence of correctness** | N/A | N/A | No | No |

---

## 4. Specific Evidence Assessments

### 4.1 Earlier C06-B SE/empSD result

The C06-B SE/empSD ≈ 1.0156 (Phase 18) and ≈ 1.0133 (Phase 19) results are **not evidence of correctness**. The independent verification (§8 of the verification report) demonstrated via scale transformation that:

- Production SE is exactly invariant to x → c·x (SE = 0.3015604925 at c ∈ {0.5, 1.0, 2.0})
- Corrected SE scales properly as 1/c (0.3112, 0.1556, 0.0778)
- The ≈1.01 ratio at c=1.0 is coincidental cancellation of two opposing errors (bread too wide → underestimates SE; meat too wide → overestimates SE), specific to the AC-N12 DGP and n=300

**Classification:** Covariance-dependent result invalidated. SE/empSD ≈ 1.01 is not reusable as evidence.

### 4.2 N_REP=5,000 development investigation

The N_REP=5,000 Monte Carlo investigation (Phase 18 and Phase 19) used the defective sandwich implementation. All reported metrics derived from SE (Type I error, coverage, t_SD, SE/empSD) are **invalidated**.

- The integer-count verification (PHASE20) confirmed that all proportions are exact k/5,000 — this confirms the *arithmetic* of the Monte Carlo, not the *correctness* of the covariance estimator.
- The independent reproduction (Phase 19) confirmed numerical agreement with Phase 18 — but both implementations share the same defect, so agreement is expected and does not validate the results.

**Classification:** Covariance-dependent results invalidated. Point estimates from the same runs are potentially reusable.

### 4.3 Previous Type I error and CI coverage claims

All Type I error and CI coverage claims from C06 variants (Phases 15–19) are **invalidated** because they depend on the defective sandwich SE:

- Type I ≈ 0.049–0.050: invalidated (depends on t-stat = β/SE)
- Coverage 90/95/99 ≈ nominal: invalidated (depends on CI = β ± t_crit·SE)
- The apparent validity at n=300 was due to coincidental error cancellation, not correct inference

**Classification:** All invalidated.

### 4.4 PHASE20 mathematical verification document

The PHASE20 document concluded "0 implementation defects found" and blessed the sandwich meat (`Meat: X'diag(score²)X ✓ Correct`) and the overall implementation as valid. This conclusion is **erroneous** and requires retraction:

- The double-X defect was not detected (subagent #1 verified "Meat: X'diag(score²)X ✓ Correct" at lines 251–253)
- The Bread ≠ Jacobian subtlety was noted in §3.8 but misclassified as "second-order" and "resolved empirically"
- The SE/empSD ≈ 1.01 evidence was treated as validation, but the scale test proves it is coincidental

**Classification:** Document requires retraction/correction of §0 verdict, §2 Step 7, §3.8, and §8 claims about sandwich validity.

---

## 5. Unresolved Provenance Questions

| # | Question | Status |
|---|----------|--------|
| 1 | Exact C06-A and C06-C numerical values from Phase 17/18 results JSON | Requires source/config verification — values not in immediately reviewed documents |
| 2 | Whether C06-C's HAC catastrophic failure (Type I = 0.189, per Phase 18 §3.6) is solely due to the double-X defect or also due to HAC lag noise | Requires separate analysis (outside this task's scope) |
| 3 | Whether any C06 variant used a different bread/meat construction not captured in the reviewed source | No evidence found — all variants use the same helpers |
| 4 | The magnitude of SE bias in full Monte Carlo at n=300 with the corrected implementation | Cannot be determined without Monte Carlo (outside this task's scope) |
| 5 | Whether downstream decisions (go/no-go, C06-B adoption) were based on SE/empSD ≈ 1.01 | Likely yes, based on PHASE20 documentation; requires owner review |

---

## 6. Explicit Limitations

1. **No historical results were edited or corrected.** This document only classifies their status.
2. **The corrected development implementation has NOT been run on the AC-N12 data.** Deterministic tests on small fixtures (n=8, 10, 12) prove the mathematical correction is correct, but do not quantify finite-sample performance at n=300.
3. **SE/empSD ≈ 1.01 in the historical results cannot be reinterpreted as valid.** The corrected implementation may produce different SE/empSD ratios at n=300; this is unknown without running the corrected code on the full data.
4. **HAC (C06-C) has additional issues** beyond the double-X defect (noted in PHASE20 §3.6 as "catastrophic failure"). The corrected HAC implementation fixes the double-X defect but does not resolve broader HAC noise concerns.
5. **Point estimates are classified as "potentially reusable"** — this assumes the t-IRLS estimation pipeline itself is correct and unaffected by the sandwich defect. This is supported by the code structure (beta from t-IRLS, separate from sandwich), but has not been independently re-verified on the full AC-N12 data.

---

## 7. Impact Register Summary

| Classification | Count | Items |
|---------------|-------|-------|
| Point estimates potentially reusable | 5 (β̂ for Phases 15, 16, 17/18 variants, 19) | All C06 variant β̂ |
| Covariance-dependent invalidated | 12+ | All SE, Type I, coverage, t_SD, SE/empSD from Phases 15–19 |
| Requires source/config verification | 2 | C06-A and C06-C exact values from Phase 17/18 JSON |
| Unaffected (with evidence) | 0 | No results are fully unaffected — all either use defective sandwich or are point estimates |
| Document requires retraction | 1 | PHASE20 C06B_FINAL_MATHEMATICAL_VERIFICATION.md |

---

## 8. Conclusion

Every covariance-dependent output from every C06 variant (C06-B, C06-A, C06-SIMPLE, C06-ORACLE, C06-C) across Phases 15–19 is invalidated by the confirmed sandwich defect. Point estimates β̂ are potentially reusable. The PHASE20 verification document's conclusion of "0 defects" and "valid" sandwich is erroneous and requires retraction.

No historical results were edited. This impact register is a classification only; re-running experiments with the corrected implementation is outside this task's scope and requires separate authorization.
