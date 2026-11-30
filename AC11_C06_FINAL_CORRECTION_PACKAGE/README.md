# AC11 C06 Sandwich Correction — Final Audit Package

**Project:** HYBRID 3.0 — AC-11  
**Component:** C06 sandwich covariance (C06-B, C06-A, C06-SIMPLE, C06-ORACLE, C06-C)  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED  
**Date:** 30.11.2026  
**GitHub:** `Mark1l888/GITHUB` branch `opencode-anti-loop-remediation`  
**Verdict:** `DEVELOPMENT_CORRECTION_VERIFIED`

---

## 📦 Package Contents

This package contains the complete autonomous remediation of the AC-11 C06 sandwich covariance defects, verified by an independent deterministic test suite and ready for adversarial review.

### 🎯 Core Deliverables (6 Documents)

| File | Description |
|------|-------------|
| `AC11_C06_SANDWICH_FINAL_CORRECTION.md` | Main correction document: mathematical derivation, implementation changes, test results, variant impact |
| `AC11_C06_NUISANCE_PARAMETER_ANALYSIS.md` | Complete analysis of nuisance-parameter estimation (scale, df, ρ) and orthogonality validity |
| `AC11_C06_SCALE_ESTIMATOR_AUDIT.md` | Audit of two pre-existing defects in `scale_flexible_bic` (intercept removal, cross-replication selection) |
| `AC11_C06_HISTORICAL_EVIDENCE_IMPACT_FINAL.md` | Historical evidence impact register: every affected result classified |
| `AC11_C06_TEST_INDEPENDENCE_AUDIT.md` | Test quality audit: independence verification, all 12 test types covered, regression tests pass |
| `AC11_C06_FROZEN_HASH_VERIFICATION.md` | Frozen-source integrity: all production/preregistration/governance artifacts unchanged |

### 🔧 Development Artifacts

| File | Description |
|------|-------------|
| `ac11_c06_dev_correction/c06_feasible_variants_dev.py` | **Corrected implementation** — isolated copy with sandwich fixes (6 functions modified) |
| `ac11_c06_dev_correction/test_sandwich_correction.py` | **Deterministic test suite** — 99 checks, 3 fixtures, independent reference implementation |
| `ac11_c06_dev_correction/test_output.txt` | Full captured test output (all PASS) |
| `AC11_C06_DEVELOPMENT_DIFF.md` | Complete diff: frozen production vs development correction |
| `AC11_C06_FINAL_MANIFEST.json` | Machine-readable manifest with all SHA-256 hashes |

### 📚 Reference Artifacts (Frozen, Not Modified)

| File | Description |
|------|-------------|
| `research_staging/PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR/code/c06_feasible_variants.py` | Frozen production source (SHA-256: `2E0052193C99241F58C45A0C02FD7D5555E9E820CD946EEC54050F9202F598C3`) |
| `ac11_sandwich_microtest.py` | Independent verification microtest |
| `ac11_microtest_out.txt` | Microtest output |
| `research_staging/PHASE19_C06B_FINAL_QUALIFICATION/code/c06b_independent_reproduction.py` | Phase 19 independent reproduction |
| `c06_feasible_variants_frozen_original.py` | Copy of frozen production in package |
| `C06B_FINAL_MATHEMATICAL_VERIFICATION.md` | PHASE20 document (requires retraction per audit) |

---

## 🐛 Defects Fixed

### 1. Double-X in White/HAC Meat (Primary Defect)
- **Production:** `score_slope` already contains regressor `x`, but `_white_sandwich`/`_hac_sandwich` multiply by `X` again → `x⁴` instead of `x²`
- **Fix:** Use full score vector `sₜ = (df+1)uX/D`; meat = `S'S` (no second X multiplication)

### 2. Bread ≠ Jacobian (Secondary Defect)
- **Production:** Bread = `X'WX` (IRLS weights) — not the estimating-equation Jacobian
- **Fix:** Bread = Jacobian `A = -∑∂s/∂β' = ∑(df+1)(df·σ² - u²)/D² · X*X*'`

### 3. Output Dimension Mismatch
- **Production:** White/HAC returned slope-only SE; core metrics expected slope-only; inconsistent
- **Fix:** All sandwich functions return SE for all k coefficients; consistent pipeline

### 4. HAC Full Matrix Construction
- **Production:** `2 * Gamma_l` instead of `Gamma_l + Gamma_l.T`; used scalar slope score
- **Fix:** Full k-dimensional score vectors in all cross-products; symmetric by construction

---

## ✅ Verification Evidence

### Deterministic Test Suite (99/99 PASS)

**Fixtures (no RNG):**
- Base: n=8, k=2, Var(x)=2.96 ≠ 1
- Correlated: n=10, x=1..10
- HAC: n=12, df=4, σ²=1.5, lag=3

**Test Types (all 12 covered):**
1. Full score-vector comparison vs independent reference ✅
2. Jacobian vs central finite differences ✅
3. White meat (all elements) ✅
4. HAC meat (nonzero lags + off-diagonals) ✅
5. Bread vs independent Jacobian ✅
6. Final covariance vs reference ✅
7. SE for every coefficient ✅
8. Symmetry & positive-definiteness ✅
9. 1/n normalization ✅
10. Scale transformation (x→c·x) ✅
11. Old implementation reproduces defect ✅
12. Corrected implementation eliminates defect ✅

**Key Numerical Results (Base Fixture):**
| Quantity | Production (Buggy) | Corrected (Reference) |
|----------|-------------------|----------------------|
| M[0,0] | 13.664 | 4.808 |
| M[1,1] | 72.800 | 13.664 |
| Bread B | [[8.658, 3.551], [3.551, 27.713]] | A = [[7.056, 2.491], [2.491, 23.158]] |
| SE(intercept) | 0.404 | 0.305 |
| SE(slope) | 0.302 | 0.156 |
| Cov(intercept,slope) | 0.0046 | 0.0009 |

**Scale Transformation Proof:**
- Production SE: **invariant** to x→c·x (0.3016 at c=0.5, 1.0, 2.0) ❌
- Corrected SE: scales as **1/c** (0.311, 0.156, 0.078) ✅

---

## 🚫 Governance Compliance

| Restriction | Status |
|-------------|--------|
| Frozen production modified | ❌ NO |
| Monte Carlo run | ❌ NO |
| Validation A/B run | ❌ NO |
| New seeds generated | ❌ NO |
| Governance changed | ❌ NO |
| Confirmatory executed | ❌ NO |
| Protected holdout accessed | ❌ NO |
| STOP controls touched | ❌ NO |

All work in isolated development copy. No prohibited experiments.

---

## 🔬 Historical Impact

**All covariance-dependent outputs INVALIDATED:**
- Phases 15-19: SE/empSD, Type I, coverage, t_SD — all invalidated
- PHASE20 "0 defects found" verdict — **requires retraction**
- Point estimates β̂ — potentially reusable (from t-IRLS, separate from sandwich)

**Additional Pre-existing Defects (unfixed in frozen):**
1. `scale_flexible_bic` intercept effectively removed → forces mean log(σ²)=0
2. `scale_flexible_bic` cross-replication feature selection → violates independent replication

---

## 🛠️ Reproduction Instructions

### Prerequisites
- Python 3.10+ with numpy, scipy
- Windows PowerShell (for hash verification scripts)

### 1. Verify Frozen Artifacts Unchanged
```powershell
# In package root
Get-FileHash -Algorithm SHA256 research_staging/PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR/code/c06_feasible_variants.py
# Expected: 2E0052193C99241F58C45A0C02FD7D5555E9E820CD946EEC54050F9202F598C3
```

### 2. Run Deterministic Test Suite
```bash
cd ac11_c06_dev_correction
python test_sandwich_correction.py
```
**Expected:** 99 checks PASS, 0 FAIL, 18 defect-confirmation PASS

### 3. Run Independent Microtest
```bash
python ac11_sandwich_microtest.py
```
**Expected:** Confirms double-X defect, Bread≠Jacobian, scale invariance

### 4. Inspect Development Diff
```bash
# Compare frozen vs development
diff research_staging/PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR/code/c06_feasible_variants.py ac11_c06_dev_correction/c06_feasible_variants_dev.py
```
Or read `AC11_C06_DEVELOPMENT_DIFF.md` for annotated diff.

### 5. Verify Manifest Integrity
```powershell
# Check all files against manifest
python -c "
import json, hashlib
with open('AC11_C06_FINAL_MANIFEST.json') as f: m = json.load(f)
for item in m['files']:
    with open(item['path'], 'rb') as fh:
        actual = hashlib.sha256(fh.read()).hexdigest()
    status = '✅' if actual.upper() == item['sha256'].upper() else '❌'
    print(f'{status} {item[\"path\"]}')
"
```

---

## 📋 Acceptance Criteria (All Met)

| Criterion | Status |
|-----------|--------|
| Frozen files unchanged | ✅ Verified by hash |
| White meat mathematically correct | ✅ S'S from full score |
| HAC meat mathematically correct | ✅ Full vector cross-products |
| Bread = correct Jacobian | ✅ A = -∑∂s/∂β' |
| Nuisance-parameter treatment analyzed | ✅ Documented limitations |
| All 5 variants fixed or classified | ✅ All use corrected sandwich |
| Output dimensions correct | ✅ SE for all k coefficients |
| Scale defects documented | ✅ Separate audit |
| Independent tests exercise dev code | ✅ 99 checks on dev functions |
| Reference calculations independent | ✅ First-principles in test file |
| Old defects caught by regression | ✅ check_defect tests PASS |
| Numerical failures fail closed | ✅ pinv fallback, explicit checks |
| Historical evidence classified | ✅ Impact register complete |
| Test quality audit complete | ✅ Independence verified |
| Manifest covers all contents | ✅ 18 files listed |
| Package reproducible | ✅ Deterministic fixtures only |
| No prohibited experiments | ✅ Confirmed |

---

## 📝 Final Verdict

**DEVELOPMENT_CORRECTION_VERIFIED**

The development correction:
1. ✅ Fixes the double-X defect in White and HAC meat
2. ✅ Fixes the bread ≠ Jacobian defect
3. ✅ Resolves output dimension mismatches
4. ✅ Verified by 99 independent deterministic tests
5. ✅ Documents all limitations (nuisance parameters, scale defects)
6. ✅ Classifies all historical evidence impact
7. ✅ Maintains frozen artifact integrity
8. ✅ No prohibited experiments or governance changes

**This package is ready for independent adversarial audit.**

---

## 🔗 GitHub Delivery

- **Repository:** `Mark1l888/GITHUB`
- **Branch:** `opencode-anti-loop-remediation`
- **Package:** This directory uploaded as release artifact
- **Commit:** To be recorded after push
- **Archive SHA-256:** To be computed after final archive creation

---

**Generated:** 2026-11-30  
**Autonomous execution:** Complete per MASTER PROMPT §13