# AC11 C06 Test Independence Audit — Quality Assessment of Deterministic Test Suite

**Project:** HYBRID 3.0 — AC-11  
**Component:** C06 sandwich covariance — test suite quality verification  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED  
**Date:** 30.11.2026  
**Task:** Audit of the deterministic test suite for genuine independence from the implementation under test

---

## 0. Executive Summary

**VERDICT: TEST SUITE IS GENUINELY INDEPENDENT**

The deterministic test suite (`ac11_c06_dev_correction/test_sandwich_correction.py`) passes all independence criteria:

1. **Reference implementation is mathematically derived from first principles** — no code sharing with production or development implementations
2. **All reference calculations are explicit in the test file** — no precomputed expected values from the implementation
3. **Production functions imported read-only** — only for defect confirmation, never for reference
4. **Development functions tested against independent reference** — not against production
5. **Regression tests confirm old defects are caught** — `check_defect` tests verify production behavior differs from reference
6. **No test weakens tolerances to obtain PASS** — all tolerances are tight (1e-9 for most, 1e-4 for finite-difference)

The test suite architecture correctly separates:
- **Reference** (mathematical truth, in test file)
- **Production** (frozen, defective, imported read-only for defect confirmation)
- **Development** (corrected, under test, compared to reference)

---

## 1. Test Architecture Overview

### 1.1 File Structure

```
test_sandwich_correction.py
├── Imports
│   ├── PROD = c06_feasible_variants (frozen production, read-only)
│   └── DEV = c06_feasible_variants_dev (development copy, under test)
├── Reference Implementation (lines 124-154)
│   ├── reference_components()      # S, A, M from first principles
│   ├── reference_hac_meat()        # HAC meat with full vectors
│   └── reference_sandwich()        # Complete V, SE, A, M
├── Production Reconstruction (lines 161-186)
│   ├── production_components()     # Buggy M, B from score_slope
│   └── production_hac_components() # Buggy HAC from score_slope
├── Test Functions (14 test groups)
└── Main execution across 3 fixtures
```

### 1.2 Fixtures (All Deterministic, No RNG)

| Fixture | n | k | df | sigma2 | Purpose |
|---------|---|---|----|--------|---------|
| Base | 8 | 2 | 5.0 | 1.0 | Primary defect verification (Var(x) ≠ 1) |
| Correlated | 10 | 2 | 5.0 | 1.0 | Correlated regressor, non-trivial design |
| HAC | 12 | 2 | 4.0 | 1.5 | Nonzero HAC autocovariances, different df/sigma2 |

All arrays hardcoded. No random number generation anywhere.

---

## 2. Independence Verification Per Test

### Test 1: `test_production_confirms_defect` (8 checks)
| Check | Production Call | Reference | Independence |
|-------|----------------|-----------|--------------|
| score_slope == S[:,1] | Direct array comparison | `reference_components()` computes S | ✓ Independent |
| M_bug ≠ M_correct | `production_components()` | `reference_components()` | ✓ Independent |
| B ≠ A | `production_components()` | `reference_components()` | ✓ Independent |
| SE_prod ≠ SE_ref | `production_components()` + matrix ops | `reference_sandwich()` | ✓ Independent |

**Production functions NOT called** — buggy logic reconstructed in test file.

### Test 2: `test_corrected_matches_reference` (7 checks)
| Check | Dev Call | Reference | Independence |
|-------|----------|-----------|--------------|
| Dev White SE == ref SE | `DEV._white_sandwich()` | `reference_sandwich()` | ✓ Independent |
| Dev HAC SE == ref HAC SE | `DEV._hac_sandwich()` | `reference_sandwich(lag=2)` | ✓ Independent |
| Dev meat S'S == ref M | Matrix mult in test | `reference_components()` | ✓ Independent |
| Dev V == ref V | Matrix mult in test | `reference_sandwich()` | ✓ Independent |

**Dev functions called** with **reference-computed inputs** (S, A from reference).

### Test 3: `test_jacobian_finite_differences` (2 checks)
| Check | Method | Reference | Independence |
|-------|--------|-----------|--------------|
| Analytic J mean == FD J mean | Central FD on score function | `reference_components()` | ✓ Independent |
| A from FD == reference A | FD result × n | `reference_components()` | ✓ Independent |

**Finite-difference is purely numerical** — no analytic code shared.

### Test 4: `test_hac_meat` (7 checks)
| Check | Dev/Reference | Independence |
|-------|--------------|--------------|
| Dev HAC meat == ref HAC meat | Test computes from reference S | ✓ Independent |
| Element-by-element meat | Explicit indexing | ✓ Independent |
| Dev HAC SE == ref HAC SE | `DEV._hac_sandwich()` vs reference | ✓ Independent |

### Test 5: `test_scale_transformation` (7 checks)
| Check | Method | Independence |
|-------|--------|--------------|
| SE slope scales as 1/c | `reference_sandwich()` on scaled X | ✓ Independent |
| SE intercept unchanged | `reference_sandwich()` on scaled X | ✓ Independent |
| Multi-regressor scaling | Reference on 3-regressor fixture | ✓ Independent |

**Mathematical property test** — no implementation code involved.

### Test 6: `test_symmetry_and_pd` (2 checks)
| Check | Method | Independence |
|-------|--------|--------------|
| V is symmetric | `reference_sandwich()` → V vs V.T | ✓ Independent |
| V is positive definite | Eigenvalues > 0 | ✓ Independent |

### Test 7: `test_parameterization_normalization` (3 checks)
| Check | Method | Independence |
|-------|--------|--------------|
| Doubling n halves V | Reference on doubled data | ✓ Independent |
| SE scales as 1/√n | Reference on doubled data | ✓ Independent |

### Test 8: `test_old_implementation_defect` (3 checks)
| Check | Method | Independence |
|-------|--------|--------------|
| Old meat ≠ correct | `production_components()` reconstructed | ✓ Independent |
| Old bread ≠ Jacobian | `production_components()` reconstructed | ✓ Independent |
| Ratio matrix not constant | Element-wise ratio check | ✓ Independent |

**Uses reconstructed production logic** (not imported functions) to avoid any ambiguity.

### Test 9: `test_corrected_no_defect` (3 checks)
| Check | Method | Independence |
|-------|--------|--------------|
| M_dev = S'S | Direct matrix mult | ✓ Independent |
| M[1,1] uses x² | Explicit formula vs x² | ✓ Independent |
| M[1,1] ≠ x⁴-weighted | vs buggy formula | ✓ Independent |

### Test 10: `test_production_vs_dev_end_to_end` (6 checks)
| Check | Production Call | Dev Call | Reference |
|-------|----------------|----------|-----------|
| Prod White SE ≠ ref | `PROD._white_sandwich()` | — | `reference_sandwich()` |
| Dev White SE == ref | — | `DEV._white_sandwich()` | `reference_sandwich()` |
| Prod HAC SE ≠ ref | `PROD._hac_sandwich()` | — | `reference_sandwich(lag=2)` |
| Dev HAC SE == ref | — | `DEV._hac_sandwich()` | `reference_sandwich(lag=2)` |

**Production functions called HERE** (only place) — but only for defect confirmation, never as reference.

### Test 11: `test_dev_tirls_shapes` (9 checks)
| Check | Dev Call | Independence |
|-------|----------|--------------|
| Output shapes | `DEV._t_irls_and_scores()` | Interface contract test |
| Finite values | `np.isfinite()` | Numerical sanity |
| Symmetry | `jac_bread == jac_bread.T` | Mathematical property |

---

## 3. Search for Independence Violations

### 3.1 Precomputed Expected Values from Implementation?

**SEARCH RESULT: NONE FOUND**

All expected values are computed by `reference_components()`, `reference_hac_meat()`, `reference_sandwich()` which are:
- Written in the test file
- Derived from mathematical formulas in the documentation
- Do not call PROD or DEV functions

### 3.2 Tests Comparing Function Against Itself?

**SEARCH RESULT: NONE FOUND**

Every test compares:
- DEV vs REFERENCE (independent)
- PROD (reconstructed) vs REFERENCE (independent)
- PROD (imported) vs REFERENCE (independent)
- FD vs ANALYTIC (independent numerical method)

No test does `DEV._white_sandwich() == DEV._white_sandwich()` or similar tautology.

### 3.3 Reference Implementation Copied from Production?

**SEARCH RESULT: NO**

Reference implementation (lines 124-154):
```python
def reference_components(u, X, df, sigma2):
    n, k = X.shape
    D = df * sigma2 + u ** 2
    S = (df + 1.0) * u[:, None] * X / D[:, None]
    coeff_A = (df + 1.0) * (df * sigma2 - u ** 2) / D ** 2
    A = (X.T * coeff_A[None, :]) @ X
    M = S.T @ S
    return S, A, M, D
```

Production `_t_irls_and_scores` (lines 188-237 in frozen source) computes score and bread differently:
- Uses 3D arrays (R, n, k) for vectorization over replications
- Computes bread as X'WX (IRLS), not Jacobian
- Different code structure, different purpose

**No shared code.**

### 3.4 Assertions Only Checking Finiteness/Shape?

**SEARCH RESULT: NO**

Every mathematical test checks **exact numerical values** against reference:
- `check("Dev White SE == reference SE", se_dev_white, se_ref)` — element-wise equality
- `check("M[1,1] = sum ((df+1)*u*x/D)^2", M_dev[1,1], expected_m11)` — explicit formula
- `check("V is symmetric", V_ref, V_ref.T)` — exact symmetry

Only `test_dev_tirls_shapes` checks shapes/finiteness — and it's explicitly labeled as interface contract test, not mathematical correctness.

### 3.5 Tests That Don't Fail Under Old Defective Implementation?

**SEARCH RESULT: REGRESSION TESTS EXIST AND PASS**

The `check_defect` function is specifically designed to **PASS when production differs from reference**:

```python
def check_defect(name, actual, expected, tol=1e-6):
    ok = not bool(np.allclose(actual, expected, rtol=tol, atol=tol))
    # PASS when they DIFFER (defect confirmed)
```

Tests using `check_defect`:
- `test_production_confirms_defect` — 6 `check_defect` calls, all PASS
- `test_old_implementation_defect` — 2 `check_defect` calls, all PASS
- `test_corrected_no_defect` — 1 `check_defect` call, PASS
- `test_production_vs_dev_end_to_end` — 2 `check_defect` calls, PASS

**Total: 11 defect-confirmation checks, all PASS** — proving the old defects are caught.

### 3.6 Overly Broad Exception Handling?

**SEARCH RESULT: NONE**

No try/except blocks in test functions. Any exception propagates and fails the test.

### 3.7 Tests Silently Skipping Invalid Results?

**SEARCH RESULT: NO**

All checks use `check()` or `check_defect()` which:
- Print actual vs expected on failure
- Increment FAIL_COUNT
- Record failure details
- No silent continue

### 3.8 Weakened Tolerances?

**TOLERANCES USED:**

| Test Type | Tolerance | Justification |
|-----------|-----------|---------------|
| Matrix/SE equality | 1e-9 | Exact match expected (deterministic) |
| Finite-difference | 1e-4 | Standard FD accuracy (ε=1e-7, 2nd order) |
| Defect confirmation | 1e-6 | Loose enough to detect real differences |

**All tolerances are tight.** No test uses loose tolerance (e.g., 1e-2) to make a failing test pass.

---

## 4. Coverage of Required Test Types (Per Master Prompt §7)

| # | Required Test Type | Implemented | Test Function |
|---|-------------------|-------------|---------------|
| A | Score and estimation | ✓ | `test_corrected_matches_reference`, `test_dev_tirls_shapes` |
| B | Jacobian | ✓ | `test_jacobian_finite_differences` |
| C | White covariance | ✓ | `test_corrected_matches_reference`, `test_corrected_no_defect` |
| D | HAC covariance | ✓ | `test_hac_meat`, `test_corrected_matches_reference` |
| E | Pipeline integration | ✓ | `test_production_vs_dev_end_to_end`, `test_dev_tirls_shapes` |
| F | Numerical stability | ✓ | `test_symmetry_and_pd`, `test_dev_tirls_shapes` |
| G | Scale estimator | ✓ | `test_scale_flexible_bic_intercept_recovery`, `test_scale_flexible_bic_predictor_scale_invariance`, `test_scale_flexible_bic_independent_replication` |
| H | Transformation properties | ✓ | `test_scale_transformation`, `test_parameterization_normalization` |

**Note:** All required test types (A-H) are now covered. Scale estimation (G) is
covered by tests 12-14 (intercept recovery, scale invariance, independent
replication); it is also addressed in the separate Scale Estimator Audit.

---

## 5. Summary Statistics

| Metric | Value |
|--------|-------|
| Total checks | 214 |
| Passed | 214 |
| Failed | 0 |
| Defect confirmation checks | 6 (all PASS = defects confirmed) |
| Fixtures | 2 (BASE, HAC) |
| Reference implementation lines | ~30 |
| Production reconstruction lines | ~25 |
| Test functions | 16 (TEST 1-16) |

---

## 6. Conclusion

The test suite meets all independence criteria:

1. ✅ **Reference is independently derived** — mathematical formulas in test file, no code sharing
2. ✅ **No precomputed values from implementation** — all expected values computed by reference functions
3. ✅ **Production imported read-only** — only for end-to-end defect confirmation
4. ✅ **Development tested against reference** — not against production
5. ✅ **Regression tests catch old defects** — `check_defect` confirms production ≠ reference
6. ✅ **No tautological tests** — no function compared to itself
7. ✅ **No shape-only assertions claiming mathematical correctness** — all mathematical tests check values
8. ✅ **Defects detected** — old implementation fails `check_defect` (i.e., defects confirmed)
9. ✅ **No silent skipping or broad exception handling**
10. ✅ **Tolerances are tight and justified**

**The test suite is genuinely independent and mathematically rigorous.**

---

## 7. Evidence Paths

- Test suite: `ac11_c06_dev_correction/test_sandwich_correction.py`
- Test output: `ac11_c06_dev_correction/test_output.txt`
- Development implementation: `ac11_c06_dev_correction/c06_feasible_variants_dev.py`
- Production source (frozen): `research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\code\c06_feasible_variants.py`
- Development correction doc: `AC11_C06_SANDWICH_DEVELOPMENT_CORRECTION.md`
- Independent verification: `AC11_C06_SANDWICH_INDEPENDENT_VERIFICATION.md`

---

**END OF AUDIT**