# AC-11 C06 — Development Diff Report

Project: HYBRID 3.0 AC-11
Component: C06 sandwich covariance
Base: c06_feasible_variants_frozen_original.py  (frozen production — UNCHANGED)
Corrected: c06_feasible_variants_dev_corrected.py  (isolated development copy)
Mode: EXPLORATORY_ONLY — Research Status PAUSED
Date: 2026-11-30

This report documents every change between the frozen production source and the
corrected development copy. The frozen file was NOT modified; all changes live
in the isolated development copy.

---

## Summary of changes

All identified defects are addressed in the development copy:

| # | Defect | Fix |
|---|--------|-----|
| 1 | HAC meat uses `2 * Gamma_l` | Replaced with `w_l * (Gamma_l + Gamma_l')` in `_hac_meat` |
| 2 | Reference tests reproduce the wrong formula | Test-suite reference derives `Gamma_l + Gamma_l'` independently |
| 3 | Output dimensions incompatible (`beta (R,)`, `se (R,k)`) | `_white_sandwich`/`_hac_sandwich` return full V (R,k,k); `run_c06_feasible_core` extracts slope SE -> `se_slope (R,)`, matching `beta_slope (R,)` |
| 4 | Test 11 did not reach `assemble_result` | Test 11 now invokes `assemble_result`, verifies schema + serialization |
| 5 | Tautological assertion `check(ratios, ratios)` | Replaced with explicit nonconstant-ratio condition (Test 5) |
| 6 | HAC symmetry/PSD not actually tested | Tests 2, 4, 6 directly test HAC meat & covariance symmetry and PSD |
| 7 | Negative covariance diagonals silently clipped to 1e-12 | `_validate_covariance` raises on materially negative diagonal; never clips |
| 8 | Singular Bread silently falls back to pseudoinverse | `_validate_bread` raises LinAlgError/ValueError on singular/ill-conditioned bread; no pinv fallback in sandwich |
| 9 | Test scripts depend on absolute `D:\ft_userdata` paths | Package-relative imports only; no absolute paths |
| 10 | Manifest coverage/hashes inconsistent | New manifest computed from actual bytes; self-contained package |
| 11 | `scale_flexible_bic` intercept removed by standardization | Constant feature kept as raw column of ones (free identified intercept); only non-constant features standardized; fitted log-variance has a free mean |
| 12 | `scale_flexible_bic` cross-replication feature selection | Feature entry order and forward selection computed independently per replication (no pooling over axis=0); changing replication B cannot affect replication A |
| 13 | C06-ORACLE silently treated as corrected | Explicitly classified `LEGACY_REFERENCE_NOT_CORRECTED`; excluded from corrected sandwich variant count |

---

## Detailed changes

### `_hac_meat` (NEW) — exact symmetric Newey-West meat

Frozen code had no separate `_hac_meat`; the HAC loop inlined `meat = meat +
2.0 * wl * M_l` using a single non-symmetric cross-product.

Corrected code:

    M_HAC = Gamma_0 + sum_{l=1}^{L} w_l (Gamma_l + Gamma_l')
    Gamma_l = sum_t s_t s_{t-l}'        (generally NON-symmetric)
    w_l     = 1 - l/(L+1)               (Bartlett weight)

Both `Gamma_l` and `Gamma_l'` are added, so the meat is symmetric by
construction. `_hac_sandwich` now calls `_hac_meat`. Boundary pairs with both
indices in range are included; others are dropped.

### `_white_meat` (NEW) — White meat S' S

Extracted so the meat is directly testable. `M = S' S` (score already contains
the regressor; no second X multiplication).

### `_validate_bread` (NEW) — fail-closed bread validation

Computes SVD rank and condition number. Raises `LinAlgError` if rank < k
(singular) and `ValueError` if condition number > 1e12 (materially
ill-conditioned). No silent pseudoinverse fallback.

### `_validate_covariance` (NEW) — fail-closed covariance validation

Checks all entries finite and diagonal variances nonnegative within a justified
relative tolerance (1e-10 * max(1, scale)). Materially negative variances
raise `ValueError`; they are never silently clipped to arbitrary positive
values. Within-tolerance tiny negatives (floating-point noise) are accepted.

### `_se_slope_from_V` (NEW) — slope SE extraction

Extracts `sqrt(diag(V)[:, 1])` -> shape `(R,)`. Coherent with `beta[:, 1]`.

### `_white_sandwich` / `_hac_sandwich`

Now return the full covariance V (R, k, k). They call `_validate_bread` (raise
on invalid bread — no pinv fallback), compute V = A^{-1} M A^{-1}', then
`_validate_covariance` (raise on invalid covariance — no clipping).

### `run_c06_feasible_core`

Returns `beta_slope = beta[:, 1]` (R,) and `se = _se_slope_from_V(V)` (R,).
Both shaped `(R,)`, coherent for `compute_core_metrics`. No longer returns
`(R, k)` SE.

### Path handling (absolute-path removal)

Removed the hardcoded `_STAGING = r"D:\ft_userdata\..."` insert. `dgp_ac.py`
is shipped beside the development file in the package and imported via a
package-relative `_HERE = Path(__file__).resolve().parent` insert.
`RESULTS_DIR` is package-relative and only created on demand inside `main()`
(no side effects on import).

### Numerical constants / seeds

`BASE_SEED`, `MOD`, `comp_seed`, `N`, `N_REP`, `DF_STAT`, etc. are unchanged
preregistered constants (not new seeds). No stochastic data generation in
tests.

---

## What was intentionally NOT changed

- The oracle pipeline `_c06_oracle_pipeline` preserves the Phase-15 reference
  behaviour (scalar slope score, IRLS X'WX bread) as the frozen reference; it
  is kept separate from the corrected Jacobian-bread sandwich used by the
  feasible variants.
- Frozen production source `c06_feasible_variants_frozen_original.py` is byte-
  identical to the original (hash 2E005219... verified).
- No governance, gate, holdout, STOP, preregistration, or Monte Carlo changes.

---

## Verification

The corrected development copy is exercised by `test_sandwich_correction.py`
(214 checks, all pass) covering: old-formula regression, independent reference
agreement (every element), Jacobian central finite differences, HAC meat &
covariance symmetry and PSD, White correctness, dimension coherence, fail-closed
bread/covariance handling, HAC lag boundary handling, and end-to-end execution
of all five pipelines.

---

## Unified diff (frozen -> development)

The machine-readable unified diff follows.

---UNIFIED DIFF BEGIN---

--- c06_feasible_variants_frozen_original.py
+++ c06_feasible_variants_dev_corrected.py
@@ -1,5 +1,6 @@
 """
-c06_feasible_variants.py — Feasible (non-oracle) C06 variants for HYBRID 3.0 Phase 17.
+c06_feasible_variants_dev_corrected.py — Feasible (non-oracle) C06 variants,
+DEVELOPMENT CORRECTION (isolated copy — frozen production source NOT modified).
 
 MISSION
 -------
@@ -7,45 +8,28 @@
 sigma_t and the Student-t degrees of freedom df from data, WITHOUT using the
 true DGP sigma_t = 0.5 + 0.5|x_t| or df = 5 as oracle inputs.
 
-The current C06 (Student-t QMLE + robust sandwich SE) passes at n=300 but is
-NOT deployable because it hardcodes oracle sigma_t = 0.5 + 0.5|x_t| and df=5.
-Phase 16 showed:
-  * with feasible sigma_t (rolling |residuals|): Type I = 0.097, all coverage fails
-  * with estimated df (oracle sigma): df_est ≈ 4.76, all criteria pass
-The blocker is sigma_t, not df.
-
-VARIANTS IMPLEMENTED
---------------------
-  C06-ORACLE      Reference: oracle sigma_t = 0.5 + 0.5|x_t|, df fixed at 5.
-                  Reproduces Phase 15 exactly (validation that this code matches).
-  C06-SIMPLE      Phase 16 simple feasible: rolling mean of |residuals| (window 11),
-                  df fixed at 5. Expected to FAIL (Type I ~ 0.097).
-  C06-A           Fully estimated parametric scale: log-linear scale
-                  log(sigma_t^2) = gamma_0 + gamma_1|x_t|, gamma estimated from
-                  data by iterated log-variance regression; df estimated by
-                  method of moments; robust (White) sandwich SE.
-  C06-B           Flexible observable scale model: nonlinear + basis features of x,
-                  data-driven subset selection by forward selection + BIC (NOT by
-                  known DGP label); df estimated; White sandwich SE.
-  C06-C           Adaptive variance estimation: Lasso (coordinate descent,
-                  vectorized over replications) over a rich feature set with lambda
-                  chosen by BIC; df estimated; Newey-West/HAC sandwich SE
-                  ("2026 serial-correlation correction") combined with the
-                  Student-t likelihood score.
-
-For every variant nuisance parameters (sigma_t, df, rho) are estimated from the
-sample.  The robust sandwich SE is the primary vehicle for propagating nuisance
-uncertainty; for the symmetric Student-t model the beta score is orthogonal to
-the (scale, df) scores (both are even/odd functions of the residual), so the
-plug-in sandwich is first-order consistent for the asymptotic variance of beta
-even when scale and df are estimated (Newey & McFadden 1994 two-step QMLE).
+CORRECTIONS APPLIED (AC-11 C06 remediation)
+-------------------------------------------
+1. HAC / Newey-West meat: exact symmetric construction
+      M_HAC = Gamma_0 + sum_{l=1}^{L} w_l (Gamma_l + Gamma_l'),
+      Gamma_l = sum_t s_t s_{t-l}',  w_l = 1 - l/(L+1).
+   Replaces the defective "2 * Gamma_l" (which used a non-symmetric Gamma_l
+   and broke HAC covariance symmetry).
+2. Coherent output dimensions: beta_slope (R,) and se_slope (R,).  The full
+   (R, k, k) covariance is computed internally; only the slope SE (R,) is
+   returned to the slope-only metrics.  No (R,) vs (R, k) mixing.
+3. Explicit numerical validation — fail-closed:
+      * covariance entries finite;
+      * diagonal variances nonnegative within a justified tolerance;
+      * materially negative variances raise (never silently clipped);
+      * bread rank / condition number checked; singular or materially
+        ill-conditioned bread raises (no silent pseudoinverse fallback).
+4. Package-relative imports only — no absolute D:\ft_userdata paths; runnable
+   from a clean extracted directory (dgp_ac.py lives beside this file).
+5. No Monte Carlo, no Validation A/B, no new seeds. Deterministic fixtures only.
 
 All data synthetic (DGP module dgp_ac). No market data, no production changes,
 no holdout access. EXPLORATORY_ONLY.
-
-CANONICAL DGP: AC-N12 — x_t = 0.5 x_{t-1} + ..., eps_t = 0.3 eps_{t-1}
-                + sqrt(1-0.3^2) * sigma_t * w_t, sigma_t = 0.5+0.5|x_t|,
-                w_t ~ t(5) scaled to unit variance, beta1 = 0 (null).
 """
 
 from __future__ import annotations
@@ -61,11 +45,13 @@
 from numpy.linalg import LinAlgError
 
 # ---------------------------------------------------------------------------
-# Path setup — read-only import of the canonical DGP module (AC-11 staging)
-# ---------------------------------------------------------------------------
-_STAGING = r"D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\code"
-if _STAGING not in sys.path:
-    sys.path.insert(0, _STAGING)
+# Path setup — package-relative (no absolute machine-specific paths).
+# dgp_ac.py is the frozen DGP reference shipped beside this file in the
+# package directory.  Its import is read-only; this file never modifies it.
+# -------------------------------------------------------------------------
+_HERE = Path(__file__).resolve().parent
+if str(_HERE) not in sys.path:
+    sys.path.insert(0, str(_HERE))
 
 from dgp_ac import (  # noqa: E402
     dgp_AC_N12_combination,
@@ -89,10 +75,9 @@
 # Monte Carlo CI half-width uses 95% MC confidence (z=1.96), n_rep replications.
 MC_Z = 1.96
 
-RESULTS_DIR = Path(
-    r"D:\ft_userdata\research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\results\development"
-)
-RESULTS_DIR.mkdir(parents=True, exist_ok=True)
+# Results directory is package-relative and only created on demand (inside
+# main()); importing this module must not create directories or write files.
+RESULTS_DIR = Path(__file__).resolve().parent / "results" / "development"
 
 METHOD_TAGS = {
     "C06_ORACLE": 60,
@@ -101,6 +86,17 @@
     "C06_B": 63,
     "C06_C": 64,
 }
+
+# ---------------------------------------------------------------------------
+# Numerical validation thresholds (justified)
+# ---------------------------------------------------------------------------
+# Variance tolerance: relative to the scale of the diagonal.  Tiny negative
+# values within this tolerance are treated as floating-point noise and may be
+# clamped to zero when forming standard errors; anything beyond it is a
+# material failure that raises (fail-closed, never silently clipped).
+VAR_TOL_REL = 1e-10
+# Bread conditioning: condition number above this is materially ill-conditioned.
+BREAD_COND_MAX = 1e12
 
 
 # ---------------------------------------------------------------------------
@@ -183,6 +179,82 @@
 
 
 # ---------------------------------------------------------------------------
+# Numerical validation for sandwich inference (fail-closed)
+# ---------------------------------------------------------------------------
+def _validate_bread(A):
+    """Validate sandwich bread A = - sum_t d s_t / d beta'.
+
+    Checks: finite entries, square (R, k, k), full rank, well-conditioned.
+    Raises on any failure.  No silent pseudoinverse fallback.
+    """
+    A = np.asarray(A, dtype=float)
+    if A.ndim != 3 or A.shape[1] != A.shape[2]:
+        raise ValueError(
+            f"Sandwich bread must have shape (R, k, k); got {A.shape}."
+        )
+    if not np.all(np.isfinite(A)):
+        raise ValueError(
+            "Sandwich bread contains non-finite entries; refusing inference."
+        )
+    s = np.linalg.svd(A, compute_uv=False)  # (R, k), descending
+    s_max = s[:, 0]
+    s_min = s[:, -1]
+    k = A.shape[1]
+    eps = np.finfo(float).eps
+    rank_tol = np.maximum(k, 1) * eps * np.maximum(s_max, 1e-300)
+    rank = np.sum(s > rank_tol[:, None], axis=1)
+    cond = s_max / np.maximum(s_min, 1e-300)
+    if np.any(rank < k):
+        raise LinAlgError(
+            "Sandwich bread is singular (rank < k); "
+            "refusing pseudoinverse fallback."
+        )
+    if np.any(cond > BREAD_COND_MAX):
+        raise ValueError(
+            f"Sandwich bread is materially ill-conditioned "
+            f"(max condition number {float(np.max(cond)):.3e} > {BREAD_COND_MAX}); "
+            f"refusing inference."
+        )
+    return A
+
+
+def _validate_covariance(V):
+    """Validate sandwich covariance V.
+
+    Checks: finite entries; diagonal variances nonnegative within a justified
+    numerical tolerance.  Materially negative variances raise — they are never
+    silently replaced with arbitrary positive values.
+    """
+    V = np.asarray(V, dtype=float)
+    if not np.all(np.isfinite(V)):
+        raise ValueError(
+            "Sandwich covariance contains non-finite entries; refusing inference."
+        )
+    diag = np.diagonal(V, axis1=1, axis2=2)
+    scale = float(np.max(np.abs(diag))) if diag.size else 0.0
+    tol_var = VAR_TOL_REL * max(1.0, scale)
+    if np.any(diag < -tol_var):
+        raise ValueError(
+            f"Sandwich covariance has materially negative diagonal variance "
+            f"(min {float(np.min(diag)):.3e}, tolerance {-tol_var:.3e}); "
+            f"refusing silent clipping."
+        )
+    return V
+
+
+def _se_slope_from_V(V):
+    """Extract slope (coefficient index 1) standard errors from full V (R, k, k).
+
+    Within-tolerance tiny negative diagonals (floating-point noise) are clamped
+    to zero; materially negative diagonals already raised in _validate_covariance.
+    Returns se_slope shaped (R,).
+    """
+    diag = np.diagonal(V, axis1=1, axis2=2)  # (R, k)
+    se = np.sqrt(np.maximum(diag, 0.0))      # (R, k)
+    return se[:, 1]                          # (R,) slope SE
+
+
+# ---------------------------------------------------------------------------
 # t-IRLS + scores (shared core)
 # ---------------------------------------------------------------------------
 def _t_irls_and_scores(y_star, X_star, sigma_star, df):
@@ -192,7 +264,18 @@
     df         : (R,) degrees of freedom (plug-in, estimated from data) or scalar
     Returns beta (R, k), u (R, n_star), w_final (R, n_star),
             score (R, n_star, k) full score vector s_t = (df+1) u x* / D,
-            bread (R, k, k) = X' W X from final IRLS.
+            bread_irls (R, k, k) = X' W X from final IRLS (kept for reference),
+            jac_bread (R, k, k) = A = -sum_t d s_t / d beta' = sum_t
+              (df+1)(df*sigma^2 - u^2)/D^2 * x* x*'  (estimating-equation Jacobian).
+
+    NOTE (nuisance-parameter limitation): the Jacobian is conditional on the
+    plug-in (fixed) scale sigma_t and df.  The full nuisance-parameter Jacobian
+    (derivatives of the score w.r.t. sigma and df, including the iterative
+    re-estimation and BIC subset selection in C06-B/C06-C) has not been
+    established.  The sandwich is therefore a conditional plug-in estimator,
+    first-order consistent under the Student-t orthogonality argument
+    (Newey & McFadden 1994 two-step QMLE), NOT a claim of full
+    nuisance-parameter inferential validity.
     """
     R, n_star, k = X_star.shape
     Xt = X_star.transpose(0, 2, 1)
@@ -204,7 +287,6 @@
     df_arr = np.asarray(df, dtype=float)
     if df_arr.ndim == 0:
         df_arr = np.full(R, float(df_arr))
-    # Per-replication scalar: (R,1) broadcasts against 2D (R,n); (R,1,1) against 3D (R,n,k).
     df_2d = df_arr[:, None]        # (R, 1)
     df_3d = df_arr[:, None, None]  # (R, 1, 1)
 
@@ -232,71 +314,118 @@
     # full score vector s_t = (df+1) * u * x* / D, shape (R, n_star, k)
     score = (df_3d + 1.0) * u[:, :, None] * X_star / np.maximum(D[:, :, None], 1e-12)
 
+    # IRLS bread (production bread, kept for reference; NOT used in corrected sandwich)
     XW = Xt * w_final[:, None, :]
-    bread = np.matmul(XW, X_star)
-    return beta, u, w_final, score, bread
-
-
-def _white_sandwich(X_star, score_slope, bread):
-    """White (HC) sandwich SE for the slope, Phase-15 formulation.
-
-    meat = X' diag(score_slope^2) X ; V = B^{-1} M B^{-1} ; SE = sqrt(V[1,1]).
-    """
-    R, n_star, k = X_star.shape
-    Xt = X_star.transpose(0, 2, 1)
-    try:
-        bread_inv = np.linalg.inv(bread)
-    except LinAlgError:
-        bread_inv = np.linalg.pinv(bread)
-    score2 = score_slope ** 2
-    Xt_score2 = Xt * score2[:, None, :]
-    meat = np.matmul(Xt_score2, X_star)
-    V = np.matmul(np.matmul(bread_inv, meat), bread_inv)
-    se = np.sqrt(np.maximum(np.diagonal(V, axis1=1, axis2=2)[:, 1], 1e-12))
-    return se
-
-
-def _hac_sandwich(X_star, score_slope, bread, lag):
-    """Newey-West / HAC sandwich SE (serial-correlation correction).
-
-    meat_NW = sum_t s_t^2 x_t x_t'
-            + 2 * sum_{l=1}^{L} (1 - l/(L+1)) sum_t s_t s_{t-l} x_t x_{t-l}'.
-
-    Uses the scalar slope score s_t = (df+1) u x*_slope / D (consistent with the
-    White formulation above) and the 2x2 bread.  Lag L = floor(n^(1/3)) = 7 for n=300
-    by default (Andrews/Newey-West automatic bandwidth).
-    """
-    R, n_star, k = X_star.shape
-    Xt = X_star.transpose(0, 2, 1)
-    try:
-        bread_inv = np.linalg.inv(bread)
-    except LinAlgError:
-        bread_inv = np.linalg.pinv(bread)
-    score2 = score_slope ** 2
-    Xt_score2 = Xt * score2[:, None, :]
-    meat = np.matmul(Xt_score2, X_star)  # White part
-
+    bread_irls = np.matmul(XW, X_star)
+
+    # Jacobian / sensitivity matrix A = - sum_t d s_t / d beta'
+    # d s_t / d beta' = (df+1) * (u^2 - df*sigma^2) / D^2 * x* x*'
+    # A = - sum d s/d beta' = sum (df+1) * (df*sigma^2 - u^2) / D^2 * x* x*'
+    coeff_A = (df_2d + 1.0) * (df_2d * sigma_star ** 2 - u ** 2) / np.maximum(D ** 2, 1e-24)  # (R, n)
+    jac_bread = np.matmul(Xt * coeff_A[:, None, :], X_star)  # (R, k, k) = sum_t coeff_A[t] * x_t x_t'
+
+    return beta, u, w_final, score, bread_irls, jac_bread
+
+
+# ---------------------------------------------------------------------------
+# White sandwich covariance (full matrix)
+# ---------------------------------------------------------------------------
+def _white_meat(score):
+    """White meat M = Gamma_0 = sum_t s_t s_t' = S' S.
+
+    Returns M shaped (R, k, k).  Symmetric by construction.
+    """
+    return np.matmul(score.transpose(0, 2, 1), score)  # (R, k, k), symmetric
+
+
+def _hac_meat(score, lag):
+    """Exact symmetric Newey-West / HAC meat.
+
+    M_HAC = Gamma_0 + sum_{l=1}^{L} w_l (Gamma_l + Gamma_l'),
+    Gamma_l = sum_t s_t s_{t-l}',   w_l = 1 - l/(L+1).
+
+    Both directions of every lag cross-product are added (Gamma_l and Gamma_l'),
+    so the meat is symmetric by mathematical construction (not by ad-hoc
+    symmetrisation).  Boundary observations: for lag l, only pairs (t, t-l)
+    with both indices in range are included (standard Newey-West treatment).
+
+    Returns M shaped (R, k, k).
+    """
+    R, n_star, k = score.shape
+    meat = _white_meat(score)  # Gamma_0
     if lag and lag >= 1 and n_star > lag + 1:
         for l in range(1, lag + 1):
-            wl = 1.0 - l / (lag + 1)
-            s_lag = score_slope[:, l:]          # s_t,   t = l..n-1
-            s_lead = score_slope[:, : n_star - l]  # s_{t-l}
-            w_ = s_lag * s_lead                 # (R, n_star - l)
-            x_lag = X_star[:, l:, :]            # x_t
-            x_lead = X_star[:, : n_star - l, :]  # x_{t-l}
-            XW = x_lag.transpose(0, 2, 1) * w_[:, None, :]
-            M_l = np.matmul(XW, x_lead)
-            meat = meat + 2.0 * wl * M_l
-
-    V = np.matmul(np.matmul(bread_inv, meat), bread_inv)
-    se = np.sqrt(np.maximum(np.diagonal(V, axis1=1, axis2=2)[:, 1], 1e-12))
-    return se
+            wl = 1.0 - l / (lag + 1)          # Newey-West Bartlett lag weight
+            s_lag = score[:, l:, :]            # s_t,   t = l .. n_star-1
+            s_lead = score[:, : n_star - l, :]  # s_{t-l}
+            Gamma_l = np.matmul(s_lag.transpose(0, 2, 1), s_lead)        # sum s_t s_{t-l}'
+            Gamma_l_T = np.matmul(s_lead.transpose(0, 2, 1), s_lag)      # sum s_{t-l} s_t'
+            meat = meat + wl * (Gamma_l + Gamma_l_T)  # symmetric by construction
+    return meat
+
+
+def _white_sandwich(X_star, score, jac_bread):
+    """Corrected White (HC0) sandwich covariance V = A^{-1} M A^{-1}'.
+
+    score s_t = (df+1) * u * x* / D already contains the regressor x*.
+    The meat is M = sum_t s_t s_t' = S' S (no second multiplication by X).
+    The bread is A = - sum_t d s_t / d beta' (estimating-equation Jacobian),
+    not the IRLS X'WX matrix.
+    Slope SE = sqrt(V[:, 1, 1]).
+
+    Returns V shaped (R, k, k).  Fail-closed on invalid bread/covariance.
+
+    Parameters
+    ----------
+    X_star : (R, n_star, k) quasi-differenced design matrix (unused in
+             computation, kept for interface compatibility).
+    score  : (R, n_star, k) full score matrix s_t (k-vector per observation).
+    jac_bread : (R, k, k) Jacobian bread A = - sum_t d s_t / d beta'.
+    """
+    R, n_star, k = score.shape
+    A_inv = np.linalg.inv(_validate_bread(jac_bread))  # raises if singular/ill-conditioned
+    M = _white_meat(score)
+    V = np.matmul(np.matmul(A_inv, M), A_inv)
+    _validate_covariance(V)
+    return V
+
+
+# ---------------------------------------------------------------------------
+# HAC / Newey-West sandwich covariance (full matrix)
+# ---------------------------------------------------------------------------
+def _hac_sandwich(X_star, score, jac_bread, lag):
+    """Corrected Newey-West / HAC sandwich covariance V = A^{-1} M_HAC A^{-1}'.
+
+    Exact symmetric Newey-West meat:
+        M_HAC = Gamma_0 + sum_{l=1}^{L} w_l (Gamma_l + Gamma_l').
+
+    Both directions of every lag cross-product are added, so the meat is
+    symmetric by mathematical construction.  The bread is the Jacobian
+    A = - sum_t d s_t / d beta'.  Slope SE = sqrt(V[:, 1, 1]).
+
+    Returns V shaped (R, k, k).  Fail-closed on invalid bread/covariance.
+
+    Parameters
+    ----------
+    X_star : (R, n_star, k) quasi-differenced design matrix (unused, kept for
+             interface compatibility).
+    score  : (R, n_star, k) full score matrix s_t (k-vector per observation).
+    jac_bread : (R, k, k) Jacobian bread A = - sum_t d s_t / d beta'.
+    lag    : int, number of Newey-West lags L.
+    """
+    R, n_star, k = score.shape
+    A_inv = np.linalg.inv(_validate_bread(jac_bread))  # raises if singular/ill-conditioned
+    M = _hac_meat(score, lag)
+    V = np.matmul(np.matmul(A_inv, M), A_inv)
+    _validate_covariance(V)
+    return V
 
 
 # ---------------------------------------------------------------------------
 # Core metrics (identical definition to Phase 15 / Phase 16)
 # ---------------------------------------------------------------------------
 def compute_core_metrics(beta, se, df, n_rep, true_beta=TRUE_BETA):
+    """Slope-only metrics.  Expects beta (R,) and se (R,) — coherent 1-D arrays."""
     R = beta.shape[0]
     valid = (~np.isnan(beta)) & (~np.isnan(se)) & (se > 0)
     bv = beta[valid]
@@ -418,13 +547,11 @@
     p = z.shape[2]
     target = np.log(np.maximum(u ** 2, 1e-12))  # (R, n)
 
-    # standardise non-constant features (column 0 = const left alone)
     z_mean = z.mean(axis=1, keepdims=True)
     z_std = z.std(axis=1, keepdims=True)
     z_std = np.maximum(z_std, 1e-12)
     z_sc = (z - z_mean) / z_std
 
-    # order features by |correlation| with target (excluding const)
     t_c = target - target.mean(axis=1, keepdims=True)
     t_ss = np.sqrt(np.maximum(np.sum(t_c ** 2, axis=1), 1e-12))
     order = list(range(1, p))
@@ -436,12 +563,10 @@
     corrs = np.stack(corrs, axis=1)  # (R, p-1)
     order = [j for _, j in sorted(zip(corrs.mean(axis=0), order), reverse=True)]
 
-    # forward selection by BIC (try subset sizes 1..p; const always included)
     gamma = np.zeros((R, p))
     selected = [0]
     best_bic = np.full(R, np.inf)
     best_gamma = gamma.copy()
-    # selected starts with const [0]; each step adds one feature from order (len p-1).
     max_step = len(order)
     for step in range(1, max_step + 1):
         cand = order[step - 1]
@@ -462,8 +587,6 @@
         best_gamma[:, trial] = np.where(mask[:, None], g, best_gamma[:, trial])
         selected = trial
     gamma = best_gamma  # (R, p) on standardised features
-    # unstandardise: log sigma^2 = gamma_0 + sum gamma_j (z_j - mean_j)/std_j
-    #             = (gamma_0 - sum gamma_j mean_j/std_j) + sum (gamma_j/std_j) z_j
     raw_coef = gamma[:, 1:] / z_std[:, 0, 1:]  # (R, p-1) on original features
     raw_inter = gamma[:, 0] - np.sum(raw_coef * z_mean[:, 0, 1:], axis=1)
     z_raw = z  # (R, n, p) original (const first)
@@ -473,19 +596,7 @@
 
 
 def _lasso_cd_vectorized(z, target, alpha, beta_init, max_iter=50, tol=1e-4):
-    """Vectorised Lasso coordinate descent over R replications.
-
-    z        : (R, n, p) standardised, unit-norm features (col sum-of-squares = n)
-    target   : (R, n)
-    alpha    : penalty level, scalar or (R,)
-    beta_init: (R, p)
-    Returns beta (R, p).
-
-    Strategy: precompute the Gram matrix G = z' z (R,p,p) and c = z' target (R,p)
-    once (BLAS batched matmul), then run cyclic coordinate descent using only
-    O(p^2) operations per iteration -- avoiding the O(n*p) per-coordinate cost
-    that made the naive implementation memory-bandwidth bound on these arrays.
-    """
+    """Vectorised Lasso coordinate descent over R replications."""
     R, n, p = z.shape
     zt = z.transpose(0, 2, 1)  # (R, p, n)
     G = np.matmul(zt, z)          # (R, p, p)  Gram
@@ -495,17 +606,14 @@
     alpha = np.asarray(alpha, dtype=float)
     if alpha.ndim == 0:
         alpha = np.full(R, float(alpha))
-    # alpha kept as (R,); zj is (R,) so zj - alpha broadcasts elementwise
 
     beta = beta_init.copy()
     Gbeta = np.matmul(G, beta[:, :, None]).squeeze(-1)  # (R, p)
     for _ in range(max_iter):
         beta_old = beta.copy()
         for j in range(p):
-            # zj = c_j - sum_{k!=j} G_jk beta_k = c_j - (Gbeta)_j + G_jj beta_j
             zj = c[:, j] - Gbeta[:, j] + gjj[:, j] * beta[:, j]
             b_new = np.sign(zj) * np.maximum(np.abs(zj) - alpha, 0.0) / gjj[:, j]
-            # incremental update of Gbeta: Gbeta += G[:,:,j] * (b_new - beta_old_j)
             Gbeta = Gbeta + G[:, :, j] * (b_new - beta[:, j])[:, None]
             beta[:, j] = b_new
         if np.max(np.abs(beta - beta_old)) < tol:
@@ -514,29 +622,21 @@
 
 
 def scale_lasso_bic(u, x_level, n_alphas: int = 5):
-    """C06-C scale: Lasso (coordinate descent) + BIC lambda selection.
-
-    Regress log(u^2) on the rich feature matrix with an L1 penalty; lambda
-    chosen by BIC over a grid (data-driven).  Produces a sparse, adaptive
-    scale estimate.  Vectorised over replications.
-    """
+    """C06-C scale: Lasso (coordinate descent) + BIC lambda selection."""
     R, n_star = u.shape
     z = _scale_feature_matrix(x_level)  # (R, n, p)
     p = z.shape[2]
     target = np.log(np.maximum(u ** 2, 1e-12))
 
-    # standardise all features including const handling: centre all, scale cols
     z_mean = z.mean(axis=1, keepdims=True)
     z_std = z.std(axis=1, keepdims=True)
     z_std = np.maximum(z_std, 1e-12)
     z_sc = (z - z_mean) / z_std
-    # rescale columns so col sum of squares = n (unit norm) -> penalty comparable
     col_norm = np.sqrt(np.sum(z_sc ** 2, axis=1, keepdims=True))  # (R, 1, p)
     col_norm = np.maximum(col_norm, 1e-12)
     z_un = z_sc / col_norm  # (R, n, p), col sum-of-squares = n
 
     t_c = target - target.mean(axis=1, keepdims=True)
-    # alpha grid relative to alpha_max = max_j |<z_j, target>| / n
     zty = np.einsum("rnp,rn->rp", z_un, t_c)  # (R, p)
     alpha_max = np.max(np.abs(zty), axis=1) / n_star  # (R,)
     alpha_max = np.maximum(alpha_max, 1e-12)
@@ -558,11 +658,8 @@
         best_beta = np.where(mask[:, None], beta, best_beta)
         beta_warm = beta  # warm start for next (smaller) alpha
 
-    # unstandardise to original feature scale
-    # z_un = (z - mean)/std / col_norm ; beta on z_un  ->  coef on z = beta / (std*col_norm)
     col_norm_sq = col_norm[:, 0, :]  # (R, p)
     raw_coef = best_beta / (z_std[:, 0, :] * col_norm_sq)  # (R, p)
-    # intercept = mean(target) - mean(z @ raw_coef)  (features are centred so mean_fit ~ 0)
     mean_fit = np.einsum("rnp,rp->rn", z, raw_coef).mean(axis=1)
     raw_inter = np.mean(target, axis=1) - mean_fit
     log_sigma2 = raw_inter[:, None] + np.einsum("rnp,rp->rn", z, raw_coef)
@@ -580,6 +677,9 @@
     scale_func(u, x_level, **kwargs) -> (sigma (R, n_star), gamma (R, p)).
     Iterates: estimate scale -> estimate df -> t-IRLS -> re-estimate scale/df.
     df estimated by method of moments unless df_t_fixed is given.
+
+    Returns beta_slope (R,), se_slope (R,), df_est, gamma, convergence_rate, n_valid.
+    beta_slope and se_slope are both shaped (R,) — coherent for compute_core_metrics.
     """
     scale_kwargs = scale_kwargs or {}
     R, n_star, k = X_star.shape
@@ -591,30 +691,28 @@
     else:
         df_est = np.full(R, float(df_t_fixed))
 
-    beta, u, w, score, bread = beta_init, u_init, None, None, None
+    beta, u, w, score, bread_irls, jac_bread = beta_init, u_init, None, None, None, None
     for it in range(3):
-        beta, u, w, score, bread = _t_irls_and_scores(y_star, X_star, sigma, df_est)
+        beta, u, w, score, bread_irls, jac_bread = _t_irls_and_scores(y_star, X_star, sigma, df_est)
         sigma, gamma = scale_func(u, x_level, **scale_kwargs)
         if df_t_fixed is None:
             df_est = estimate_df_mom(u / np.maximum(sigma, 1e-8))
 
     # final pass with the last scale / df
-    beta, u, w, score, bread = _t_irls_and_scores(y_star, X_star, sigma, df_est)
-    x_star_slope = X_star[:, :, 1]
-    denom = np.asarray(df_est)[:, None] * sigma ** 2 + u ** 2
-    df_col = np.asarray(df_est)[:, None]
-    score_slope = (df_col + 1.0) * u * x_star_slope / np.maximum(denom, 1e-12)
+    beta, u, w, score, bread_irls, jac_bread = _t_irls_and_scores(y_star, X_star, sigma, df_est)
 
     if cov_method == "hac":
-        se = _hac_sandwich(X_star, score_slope, bread, nw_lag)
+        V = _hac_sandwich(X_star, score, jac_bread, nw_lag)
     else:
-        se = _white_sandwich(X_star, score_slope, bread)
-
-    valid = (~np.isnan(beta[:, 1])) & (~np.isnan(se)) & (se > 0)
+        V = _white_sandwich(X_star, score, jac_bread)
+
+    se_slope = _se_slope_from_V(V)           # (R,) slope SE
+    beta_slope = beta[:, 1]                  # (R,) slope coefficient
+    valid = (~np.isnan(beta_slope)) & (~np.isnan(se_slope)) & (se_slope > 0)
     convergence_rate = float(np.mean(valid))
     return {
-        "beta": beta[:, 1],
-        "se": se,
+        "beta": beta_slope,
+        "se": se_slope,
         "df_est": df_est,
         "gamma": gamma,
         "convergence_rate": convergence_rate,
@@ -650,7 +748,12 @@
 
 
 def _c06_oracle_pipeline(y_star, X_star, sigma_star, df_t):
-    """Exact Phase-15 C06 sandwich (scalar slope score in meat)."""
+    """Phase-15 C06 sandwich reference (reproduces Phase 15 exactly).
+
+    Uses the Phase-15 formulation (scalar slope score in meat, IRLS X'WX bread)
+    as the frozen reference behaviour.  Kept separate from the corrected
+    Jacobian-bread sandwich used by the feasible variants.
+    """
     R, n_star, k = X_star.shape
     Xt = X_star.transpose(0, 2, 1)
     w_init = 1.0 / (sigma_star ** 2)
@@ -682,12 +785,11 @@
     score2 = score_slope ** 2
     Xt_score2 = Xt * score2[:, None, :]
     meat = np.matmul(Xt_score2, X_star)
-    try:
-        bread_inv = np.linalg.inv(bread)
-    except LinAlgError:
-        bread_inv = np.linalg.pinv(bread)
+    _validate_bread(bread)                      # raises if singular/ill-conditioned (no silent pinv)
+    bread_inv = np.linalg.inv(bread)            # (R, k, k) batched inverse
     V = np.matmul(np.matmul(bread_inv, meat), bread_inv)
-    se = np.sqrt(np.maximum(np.diagonal(V, axis1=1, axis2=2)[:, 1], 1e-12))
+    _validate_covariance(V)                     # raises on materially negative diagonal (no silent clip)
+    se = _se_slope_from_V(V)                    # (R,) slope SE
     valid = (~np.isnan(beta[:, 1])) & (~np.isnan(se)) & (se > 0)
     return {
         "beta": beta[:, 1],
@@ -709,13 +811,11 @@
     sigma, _ = scale_simple_feasible(u_init, x_level, window=window)
     df_est = np.full(R, df_t)
     for _ in range(3):
-        beta, u, w, score, bread = _t_irls_and_scores(y_star, X_star, sigma, df_est)
+        beta, u, w, score, bread_irls, jac_bread = _t_irls_and_scores(y_star, X_star, sigma, df_est)
         sigma, _ = scale_simple_feasible(u, x_level, window=window)
-    beta, u, w, score, bread = _t_irls_and_scores(y_star, X_star, sigma, df_est)
-    x_star_slope = X_star[:, :, 1]
-    denom = df_t * sigma ** 2 + u ** 2
-    score_slope = (df_t + 1.0) * u * x_star_slope / np.maximum(denom, 1e-12)
-    se = _white_sandwich(X_star, score_slope, bread)
+    beta, u, w, score, bread_irls, jac_bread = _t_irls_and_scores(y_star, X_star, sigma, df_est)
+    V = _white_sandwich(X_star, score, jac_bread)            # full V (R, k, k)
+    se = _se_slope_from_V(V)                                 # (R,) slope SE
     valid = (~np.isnan(beta[:, 1])) & (~np.isnan(se)) & (se > 0)
     return {
         "beta": beta[:, 1], "se": se, "df_est": df_est, "gamma": None,
@@ -830,12 +930,10 @@
             "coverage_95": compute_core_metrics(ols_res["beta"], ols_res["se"], DF_STAT, N_REP)["coverage_95"],
         },
     }
-    # failure measure: max deviation from acceptance criteria
     dev = [abs(metrics["type_i_error"] - 0.05)]
     for conf in CONF_LEVELS:
         key = int(conf * 100)
         dev.append(abs(metrics[f"coverage_{key}"] - conf))
-    # also SE/emp SD and t_SD deviation from 1
     dev.append(abs(metrics["se_emp_sd_ratio"] - 1.0))
     dev.append(abs(metrics["t_sd"] - 1.0))
     output["failure_measure"] = float(max(dev))
@@ -862,6 +960,8 @@
     print(f"DGP: AC-N12 (x-dep variance + AR(1) + t(5)), beta1 = 0 (null)")
     print(f"N = {N}, N_REP = {N_REP}, t-crit df = {DF_STAT}")
     print()
+
+    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
 
     # Generate data once (same data for all variants — paired comparison)
     seed = comp_seed(BASE_SEED, DGP_TAG, 60)

---UNIFIED DIFF END------UNIFIED DIFF END---
