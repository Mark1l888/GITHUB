# C06B_SOURCE_AND_ORACLE_AUDIT.md

**Project:** HYBRID 3.0 Phase 19 — C06-B Final Development Qualification  
**Component:** C06-B source code and oracle-information audit  
**Source audited:** `D:\ft_userdata\research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\code\c06_feasible_variants.py` (SHA-256: 2E0052193C99241F58C45A0C02FD7D5555E9E820CD946EEC54050F9202F598C3)  
**Reference DGP:** `D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\code\dgp_ac.py` (SHA-256: 13A6608602BB4B97F5B47660857BE312C15F51596C377D40AF685DB2B1E0AC03)  
**Independent auditor subagent session:** ses_ddd0bff16ffeV9ycElgWL7BO1j  
**Date:** 2026-11-28  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED

---

## 0. Executive Verdict

**ORACLE INFORMATION: ABSENT.** Every nuisance parameter in the C06-B estimation path (conditional scale σₜ, Student-t df, AR(1) coefficient ρ) is estimated from observations. C06-ORACLE is a separate diagnostic benchmark that is NOT invoked by C06-B. The estimator contains zero hardcoded DGP truth.

**Subagent verification:** Independent reviewer subagent (session ses_ddd0bff16ffeV9ycElgWL7BO1j) read c06_feasible_variants.py (lines 1–970) in full, traced the C06-B call graph, and confirmed absence of oracle information item-by-item with line numbers. No reliance on Phase 18 summaries.

---

## 1. C06-B Call Graph (complete)

Entry point → full call path (line numbers refer to c06_feasible_variants.py):

```
run_c06_b(y, X)                                     [line 739]
├─ _ols(y, X)                                       [line 639]   OLS on levels; returns residuals
├─ estimate_ar1_from_residuals(resid)               [line 125]   rho = Σeₜeₜ₋₁/Σeₜ₋₁², clip [−0.99, 0.99]
├─ quasi_difference(y, X, rho_hat)                  [line 135]   quasi-difference y*, x*; returns x_level
└─ run_c06_feasible_core(y_star, X_star, x_level,
                         scale_flexible_bic, df_t_fixed=None, cov_method="white")   [line 576]
    ├─ _ols_quasi(y_star, X_star)                   [line 151]   equal-weight OLS init on quasi-diff data
    ├─ scale_flexible_bic(u_init, x_level)          [line 408]   forward selection + BIC → sigma
    │   └─ _scale_feature_matrix(x_level)           [line 385]   builds 11 observable x-features
    ├─ estimate_df_mom(u / sigma)                   [line 169]   MoM df from excess kurtosis, clip [4.05, 200]
    ├─ _t_irls_and_scores(...) × (3 iters)          [line 188]   t-IRLS; re-estimates scale + df each iter
    │   └─ scale_flexible_bic(u, x_level)           [line 408]   (re-called each iteration)
    │       └─ _scale_feature_matrix(x_level)       [line 385]
    │       └─ estimate_df_mom(...)                 [line 169]
    └─ _white_sandwich(X_star, score_slope, bread)  [line 240]   White HC SE for slope
```

**Function responsibilities (C06-B path only):**
- `run_c06_b` — variant runner: OLS → estimate AR(1) ρ̂ → quasi-difference → delegate to feasible core with `scale_flexible_bic`, `df_t_fixed=None`, White SE.
- `run_c06_feasible_core` — shared feasible pipeline: init OLS → estimate scale → estimate df (MoM) → iterate t-IRLS/re-estimate scale/df ×3 → final pass → sandwich SE.
- `scale_flexible_bic` — C06-B scale: regress `log(u²)` on 11 x-features; forward selection ordered by |marginal correlation|; choose subset size minimizing BIC = `n·log(SSR/n) + p·log(n)`.
- `_scale_feature_matrix` — constructs 11 observable nonlinear/basis features of x_level.
- `estimate_ar1_from_residuals` — ρ estimator (feasible, from residuals).
- `estimate_df_mom` — df estimator (feasible, from excess kurtosis).
- `_ols`, `_ols_quasi`, `_t_irls_and_scores`, `_white_sandwich` — numerical helpers (no oracle content).

---

## 2. Oracle-Information Absence — Item-by-Item (with line numbers)

For each candidate oracle quantity, the auditor reports PRESENT/ABSENT with the exact line and code snippet. The C06-B path = `run_c06_b` (739) → `run_c06_feasible_core` (576) → `scale_flexible_bic` (408) → `_scale_feature_matrix` (385), plus helpers `_ols`, `estimate_ar1_from_residuals`, `quasi_difference`, `estimate_df_mom`, `_t_irls_and_scores`, `_white_sandwich`.

| # | Oracle item | Verdict | Line(s) & evidence |
|---|-------------|---------|--------------------|
| 1 | Hardcoded true conditional scale `σₜ = 0.5 + 0.5\|xₜ\|` | **ABSENT** in C06-B path | `scale_oracle()` (lines 337–340) contains `sigma = 0.5 + 0.5 * np.abs(x_level)`, but it is **dead code** — never called by any function in the file. `run_c06_oracle` (line 634) inlines the formula itself: `sigma_star = (0.5 + 0.5 * np.abs(x))[:, 1:]`. Neither `run_c06_b` (739) nor `run_c06_feasible_core` (576) nor `scale_flexible_bic` (408) nor `_scale_feature_matrix` (385) references `scale_oracle` or the `0.5 + 0.5 * np.abs(...)` formula. |
| 2 | Hardcoded `df = 5` | **ABSENT** in C06-B path | `run_c06_b` passes `df_t_fixed=None` (line 746). `run_c06_feasible_core` therefore takes the `df_t_fixed is None` branch and calls `estimate_df_mom(...)` (lines 589, 598–599). Hardcoded `df_t=5` appears only in `run_c06_oracle` (default `df_t=5.0`, line 628) and `run_c06_simple_feasible` (default `df_t=5.0`, line 702) — both outside the C06-B path. |
| 3 | Hardcoded AR coefficient `ρ = 0.3` | **ABSENT** in C06-B path | `run_c06_b` estimates ρ from residuals: `rho_hat = estimate_ar1_from_residuals(resid)` (line 743). No `0.3` literal appears in the C06-B path. (`rho=0.3` appears only in `main()` at line 872 as a *data-generation* argument to the DGP, not in the estimator.) |
| 4 | Hardcoded DGP structure flags / true variance parameters | **ABSENT** | No DGP tag, seed, or true variance parameter (0.5, 0.5) is referenced anywhere in `run_c06_b` (739–749) or `run_c06_feasible_core` (576–622). The estimator receives only `(y, X)` / `(y_star, X_star, x_level)`. |
| 5 | Cached simulation metadata / DGP identifiers | **ABSENT** | `run_c06_b` takes only `(y, X)`; `run_c06_feasible_core` takes only arrays and `scale_func`/`df_t_fixed`/`cov_method`. No reference to `DGP_TAG` (80), `BASE_SEED` (79), `comp_seed` (109), or any cached metadata. Data is generated once in `main()` (line 870) and shared by all variants as paired input. |
| 6 | Any reference to true DGP `σₜ` or `df=5` within `run_c06_b` / `run_c06_feasible_core` | **ABSENT** | Confirmed by direct inspection of lines 739–749 (`run_c06_b`) and 576–622 (`run_c06_feasible_core`). Neither contains `0.5`, `df=5`, `ρ=0.3`, `\|x\|` as a hardcoded scale, or any DGP label. |

**Line-by-line confirmation of `run_c06_b` (739–749):**
```python
739: def run_c06_b(y, X):
740:     """C06-B: flexible observable scale (forward selection + BIC), df estimated, White SE."""
741:     R, n, k = X.shape
742:     beta_ols, _, resid = _ols(y, X)
743:     rho_hat = estimate_ar1_from_residuals(resid)          # rho ESTIMATED, not hardcoded
744:     y_star, X_star, x_level = quasi_difference(y, X, rho_hat)
745:     res = run_c06_feasible_core(
746:         y_star, X_star, x_level, scale_flexible_bic,      # scale ESTIMATED (feasible)
747:         df_t_fixed=None,                                    # df ESTIMATED (MoM), not fixed at 5
748:         cov_method="white",
749:     )
750:     return res
```

---

## 3. Nuisance Parameters — All Feasibly Estimated from Observations

| Nuisance | Estimator | Formula / method | Location | Clip / range |
|----------|-----------|------------------|----------|--------------|
| σₜ (conditional scale) | `scale_flexible_bic` | Forward selection + BIC on 11 features of x; regress `log(u²)` on features | line 408 | — (data-driven subset) |
| df (Student-t df) | `estimate_df_mom` | Excess kurtosis: `df = 4 + 6 / excess_kurtosis`, `excess_kurtosis = m₄/m₂² − 3` | line 169–182 | clip `[4.05, 200]` |
| ρ (AR(1) serial correlation) | `estimate_ar1_from_residuals` | `rho = Σ eₜ eₜ₋₁ / Σ eₜ₋₁²` | line 125–132 | clip `[−0.99, 0.99]` |

**`estimate_df_mom` (lines 169–182):**
```python
169: def estimate_df_mom(r: np.ndarray) -> np.ndarray:
176:     m2 = np.mean(r ** 2, axis=1)
177:     m4 = np.mean(r ** 4, axis=1)
178:     kurt_excess = m4 / np.maximum(m2 ** 2, 1e-12) - 3.0
179:     df_est = np.full(r.shape[0], 200.0)
180:     mask = kurt_excess > 1e-3
181:     df_est[mask] = 4.0 + 6.0 / kurt_excess[mask]
182:     return np.clip(df_est, 4.05, 200.0)
```

**`estimate_ar1_from_residuals` (lines 125–132):**
```python
125: def estimate_ar1_from_residuals(resid: np.ndarray) -> np.ndarray:
126:     """AR(1) coefficient from OLS residuals: rho = sum(e_t e_{t-1}) / sum(e_{t-1}^2)."""
127:     e_lag = resid[:, :-1]
128:     e_cur = resid[:, 1:]
129:     denom = np.sum(e_lag ** 2, axis=1)
130:     numer = np.sum(e_cur * e_lag, axis=1)
131:     rho = numer / np.maximum(denom, 1e-12)
132:     return np.clip(rho, -0.99, 0.99)
```

**Conclusion:** Yes — all three nuisance parameters (σₜ, df, ρ) are estimated from the sample; none are hardcoded to DGP truth.

---

## 4. C06-ORACLE Is a Separate Diagnostic Benchmark, NOT Invoked by C06-B

- `run_c06_oracle` is defined independently at line 628: `def run_c06_oracle(y, X, df_t=5.0):`. It uses inline oracle scale `(0.5 + 0.5 * np.abs(x))[:, 1:]` (line 634) and fixed `df_t=5`. It has its own private pipeline `_c06_oracle_pipeline` (line 652) and its own OLS/residual path (line 630).
- **C06-B never calls `run_c06_oracle`.** `run_c06_b` (739) calls `run_c06_feasible_core` with `scale_flexible_bic`. `scale_oracle()` (337) is dead code (never invoked).
- In `main()` (lines 879–890), the five variants are run as independent entries in the `variants` list; `run_c06_oracle` is invoked only as its own runner (`run_c06_oracle, {"df_t": 5.0}` at line 881), never as a subroutine of C06-B.

**Confirmed:** C06-ORACLE is a separate diagnostic/reference benchmark and is not part of the C06-B computation path.

---

## 5. The 11-Feature Dictionary (origin of \|x\|)

Function `_scale_feature_matrix(x_level)` at lines 385–405:

```python
385: def _scale_feature_matrix(x_level):
386:     """Rich observable feature set of x (nonlinear + basis transformations).
387:     Features: const, x, |x|, x^2, |x|^3, x^3, x|x|, 1{x>0}, 1{x>0}|x|,
388:               1{x<0}|x|, x^4.  The DGP-relevant |x| is ONE candidate among many;
389:     selection is purely data-driven (never uses the known DGP label).
390:     """
391:     feats = [
392:         np.ones_like(x_level),                          # 1. const
393:         x_level,                                         # 2. x
394:         np.abs(x_level),                                 # 3. |x|   ← DGP-relevant, ONE of 11
395:         x_level ** 2,                                    # 4. x²
396:         np.abs(x_level) ** 3,                            # 5. \|x\|³
397:         x_level ** 3,                                    # 6. x³
398:         x_level * np.abs(x_level),                       # 7. x·|x|
399:         (x_level > 0).astype(float),                     # 8. 1{x>0}
400:         ((x_level > 0).astype(float)) * np.abs(x_level), # 9. 1{x>0}·|x|
401:         ((x_level < 0).astype(float)) * np.abs(x_level), # 10. 1{x<0}·|x|
402:         x_level ** 4,                                    # 11. x⁴
403:     ]
404:     return np.stack(feats, axis=2)  # (R, n, p)
```

**Verification:**
- **Count = 11 features** (indices 0–10). ✓
- **Every feature is an observable function of `x_level` only** — constants, powers, absolute value, products, and indicator functions of x. No y, no residuals, no σₜ, no df, no time index beyond x itself. ✓
- **`|x|` is feature #3 (index 2), ONE candidate among 11.** It is **not** selected by DGP label. Selection is performed in `scale_flexible_bic` (lines 439–464): features are ordered by average |marginal correlation| with `log(u²)` (line 437), then forward selection adds them in that order and the subset size is chosen by minimizing BIC (line 459–463). The known DGP form (`|x|`) is "never imposed or selected by name" (docstring lines 411–414). ✓

The `gamma_mean` for C06-B in the results JSON confirms data-driven selection: feature 2 (`|x|`) has the largest mean coefficient (~0.64), while several other features have mean ≈ 0.0 (e.g. indices 0, 1, 7), consistent with BIC dropping them — not hardcoded.

---

## 6. Equivalent Hidden-Information Channels — None Found

The auditor checked for any equivalent hidden-information channel (DGP identifiers, simulation metadata, cached oracle outputs, true DGP structure flags) flowing into the C06-B path:

- `comp_seed`, `BASE_SEED`, `DGP_TAG`, `METHOD_TAG` are used only in `main()` for data generation and result labeling — not referenced by `run_c06_b` or `run_c06_feasible_core`.
- No file I/O of cached simulation results within the estimator.
- No environment variables, no hardcoded DGP-specific constants.
- The estimator is a pure function of `(y, X)` arrays.

**No hidden-information channel exists.**

---

## 7. SHA-256 Hashes

| File | SHA-256 | Verified by |
|------|---------|-------------|
| `code/c06_feasible_variants.py` (Phase 17 source) | 2E0052193C99241F58C45A0C02FD7D5555E9E820CD946EEC54050F9202F598C3 | Agent audit + this audit |
| `results/development/c06_feasible_variants_results.json` (Phase 17 results) | CD9F53A78DAC63FCB876DCBFF3C824447437A016F2DEB3D75CDD12552D958638 | Phase 18 manifest |
| `code/dgp_ac.py` (AC-11 staging, external reference) | 13A6608602BB4B97F5B47660857BE312C15F51596C377D40AF685DB2B1E0AC03 | Phase 18 manifest |

---

## 8. Disagreements / Concerns (none material to oracle question)

None material to the oracle conclusion. Two observations worth recording (neither constitutes oracle leakage):

1. **`scale_oracle()` is dead code.** It is defined (lines 337–340) but never invoked by any function — including `run_c06_oracle`, which inlines the formula at line 634 instead. It poses no oracle risk to C06-B, but it is confusingly present in a "feasible" file; removing it would improve clarity and reduce the surface area for accidental misuse.

2. **C06-B df estimate is upward-biased** (mean ≈ 8.03 vs true 5.0, sd ≈ 9.24 at n=300). This is a finite-sample method-of-moments phenomenon (excess kurtosis is noisy at n≈299), not oracle use. The estimator remains calibrated (Type I = 0.0494, all coverage pass) because the sandwich SE and t-critical (df=298) absorb the plug-in uncertainty.

---

## 9. Final Conclusion

The C06-B estimator contains **no oracle information**. Every nuisance parameter is estimated from observations:
- σₜ → `scale_flexible_bic` (forward selection + BIC, 11 observable x-features)
- df → `estimate_df_mom` (excess kurtosis, clip [4.05, 200])
- ρ → `estimate_ar1_from_residuals` (clip [−0.99, 0.99])

C06-ORACLE is a fully separate benchmark and is not invoked by C06-B. The 11-feature dictionary is general and predeclared; |x| is one observable candidate selected data-driven by forward selection + BIC. No hidden-information channel exists.

**C06-B is a non-oracle, feasible estimator.**
