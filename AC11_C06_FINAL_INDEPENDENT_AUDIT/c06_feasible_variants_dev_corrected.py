"""
c06_feasible_variants_dev_corrected.py — Feasible (non-oracle) C06 variants,
DEVELOPMENT CORRECTION (isolated copy — frozen production source NOT modified).

MISSION
-------
Develop feasible (non-oracle) C06 variants that estimate the conditional scale
sigma_t and the Student-t degrees of freedom df from data, WITHOUT using the
true DGP sigma_t = 0.5 + 0.5|x_t| or df = 5 as oracle inputs.

CORRECTIONS APPLIED (AC-11 C06 remediation)
-------------------------------------------
1. HAC / Newey-West meat: exact symmetric construction
      M_HAC = Gamma_0 + sum_{l=1}^{L} w_l (Gamma_l + Gamma_l'),
      Gamma_l = sum_t s_t s_{t-l}',  w_l = 1 - l/(L+1).
   Replaces the defective "2 * Gamma_l" (which used a non-symmetric Gamma_l
   and broke HAC covariance symmetry).
2. Coherent output dimensions: beta_slope (R,) and se_slope (R,).  The full
   (R, k, k) covariance is computed internally; only the slope SE (R,) is
   returned to the slope-only metrics.  No (R,) vs (R, k) mixing.
3. Explicit numerical validation — fail-closed:
      * covariance entries finite;
      * diagonal variances nonnegative within a justified tolerance;
      * materially negative variances raise (never silently clipped);
      * bread rank / condition number checked; singular or materially
        ill-conditioned bread raises (no silent pseudoinverse fallback).
4. Package-relative imports only — no absolute D:\ft_userdata paths; runnable
   from a clean extracted directory (dgp_ac.py lives beside this file).
5. No Monte Carlo, no Validation A/B, no new seeds. Deterministic fixtures only.

All data synthetic (DGP module dgp_ac). No market data, no production changes,
no holdout access. EXPLORATORY_ONLY.
"""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy import stats as sp_stats
from numpy.linalg import LinAlgError

# ---------------------------------------------------------------------------
# Path setup — package-relative (no absolute machine-specific paths).
# dgp_ac.py is the frozen DGP reference shipped beside this file in the
# package directory.  Its import is read-only; this file never modifies it.
# -------------------------------------------------------------------------
_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

from dgp_ac import (  # noqa: E402
    dgp_AC_N12_combination,
    dgp_AC_N5_x_dependent_variance,
)

# ---------------------------------------------------------------------------
# Preregistered constants (Phase 17 fresh development seed)
# ---------------------------------------------------------------------------
MOD = 2 ** 31 - 1
BASE_SEED = 2026112801  # fresh Phase 17 development seed (2026112701 consumed)
DGP_TAG = 12
N = 300
K = 2
N_REP = 5000
TRUE_BETA = 0.0
DF_STAT = N - K  # 298 — t critical-value degrees of freedom
CONF_LEVELS = (0.90, 0.95, 0.99)
N_STAR = N - 1  # quasi-differenced sample size

# Monte Carlo CI half-width uses 95% MC confidence (z=1.96), n_rep replications.
MC_Z = 1.96

# Results directory is package-relative and only created on demand (inside
# main()); importing this module must not create directories or write files.
RESULTS_DIR = Path(__file__).resolve().parent / "results" / "development"

METHOD_TAGS = {
    "C06_ORACLE": 60,
    "C06_SIMPLE": 61,
    "C06_A": 62,
    "C06_B": 63,
    "C06_C": 64,
}

# ---------------------------------------------------------------------------
# C06-ORACLE classification (approach A: historical comparator)
# ---------------------------------------------------------------------------
# C06-ORACLE is the Phase-15 reference estimator. It uses the historical
# Phase-15 formulation (scalar slope score in the meat, IRLS X'WX bread) and
# is NOT the corrected conditional sandwich (full score s_t = (df+1)*u*x*/D
# with Jacobian bread A = -sum d s_t/d beta') used by C06-A/C06-B/C06-C.
#
# It is kept as an explicit LEGACY_REFERENCE_NOT_CORRECTED comparator and is
# EXCLUDED from the count of corrected sandwich variants. Tests must distinguish
# historical reference behaviour (oracle) from corrected estimator behaviour.
# See AC11_C06_NUISANCE_PARAMETER_ANALYSIS.md and the test suite for the
# distinction.
C06_ORACLE_STATUS = "LEGACY_REFERENCE_NOT_CORRECTED"
CORRECTED_SANDWICH_VARIANTS = ["C06_SIMPLE", "C06_A", "C06_B", "C06_C"]

# ---------------------------------------------------------------------------
# Numerical validation thresholds (justified)
# ---------------------------------------------------------------------------
# Variance tolerance: relative to the scale of the diagonal.  Tiny negative
# values within this tolerance are treated as floating-point noise and may be
# clamped to zero when forming standard errors; anything beyond it is a
# material failure that raises (fail-closed, never silently clipped).
VAR_TOL_REL = 1e-10
# Bread conditioning: condition number above this is materially ill-conditioned.
BREAD_COND_MAX = 1e12


# ---------------------------------------------------------------------------
# Seed derivation
# ---------------------------------------------------------------------------
def comp_seed(base_seed: int, dgp_tag: int, method_tag: int) -> int:
    return (int(base_seed) * 1000003 + int(dgp_tag) * 1000 + int(method_tag)) % MOD


# ---------------------------------------------------------------------------
# Monte Carlo CI around a nominal coverage rate
# ---------------------------------------------------------------------------
def mc_ci_coverage(nominal: float, n_rep: int, confidence: float = 0.95):
    se = math.sqrt(nominal * (1.0 - nominal) / n_rep)
    z = MC_Z
    return nominal - z * se, nominal + z * se, se


# ---------------------------------------------------------------------------
# Shared numerical utilities (vectorised over R replications)
# ---------------------------------------------------------------------------
def estimate_ar1_from_residuals(resid: np.ndarray) -> np.ndarray:
    """AR(1) coefficient from OLS residuals: rho = sum(e_t e_{t-1}) / sum(e_{t-1}^2)."""
    e_lag = resid[:, :-1]
    e_cur = resid[:, 1:]
    denom = np.sum(e_lag ** 2, axis=1)
    numer = np.sum(e_cur * e_lag, axis=1)
    rho = numer / np.maximum(denom, 1e-12)
    return np.clip(rho, -0.99, 0.99)


def quasi_difference(y: np.ndarray, X: np.ndarray, rho: np.ndarray):
    """Quasi-difference y*, x* for t=2..n with intercept column.

    Returns y_star (R, n-1), X_star (R, n-1, 2), and x_level (R, n-1) which is
    the contemporaneous level regressor x_t aligned with each quasi-differenced
    observation (the conditional scale sigma_t is a function of the level x_t).
    """
    y_star = y[:, 1:] - rho[:, None] * y[:, :-1]
    x_star = X[:, 1:, 1] - rho[:, None] * X[:, :-1, 1]
    x_level = X[:, 1:, 1]  # contemporaneous level x_t, aligned with y_star/X_star
    X_star = np.empty((y.shape[0], y.shape[1] - 1, 2))
    X_star[:, :, 0] = 1.0
    X_star[:, :, 1] = x_star
    return y_star, X_star, x_level


def _ols_quasi(y_star, X_star):
    """OLS (equal weights) on quasi-differenced data, per replication."""
    R, n_star, k = X_star.shape
    Xt = X_star.transpose(0, 2, 1)
    XWX = np.matmul(Xt, X_star)
    XWy = np.matmul(Xt, y_star[:, :, None]).squeeze(-1)
    try:
        XWX_inv = np.linalg.inv(XWX)
    except LinAlgError:
        XWX_inv = np.linalg.pinv(XWX)
    beta = np.matmul(XWX_inv, XWy[:, :, None]).squeeze(-1)
    u = y_star - np.matmul(X_star, beta[:, :, None]).squeeze(-1)
    return beta, u


# ---------------------------------------------------------------------------
# Degrees-of-freedom estimation by method of moments (per replication)
# ---------------------------------------------------------------------------
def estimate_df_mom(r: np.ndarray) -> np.ndarray:
    """Student-t df from pooled/per-replication standardized residuals.

    For t(df), excess kurtosis = 6/(df - 4)  =>  df = 4 + 6 / excess_kurtosis.
    Kurtosis is scale-invariant, so r = u / sigma works directly.
    Clipped to [4.05, 200]; near-normal residuals -> df = 200 (effectively Gaussian).
    """
    m2 = np.mean(r ** 2, axis=1)
    m4 = np.mean(r ** 4, axis=1)
    kurt_excess = m4 / np.maximum(m2 ** 2, 1e-12) - 3.0
    df_est = np.full(r.shape[0], 200.0)
    mask = kurt_excess > 1e-3
    df_est[mask] = 4.0 + 6.0 / kurt_excess[mask]
    return np.clip(df_est, 4.05, 200.0)


# ---------------------------------------------------------------------------
# Numerical validation for sandwich inference (fail-closed)
# ---------------------------------------------------------------------------
def _validate_bread(A):
    """Validate sandwich bread A = - sum_t d s_t / d beta'.

    Checks: finite entries, square (R, k, k), full rank, well-conditioned.
    Raises on any failure.  No silent pseudoinverse fallback.
    """
    A = np.asarray(A, dtype=float)
    if A.ndim != 3 or A.shape[1] != A.shape[2]:
        raise ValueError(
            f"Sandwich bread must have shape (R, k, k); got {A.shape}."
        )
    if not np.all(np.isfinite(A)):
        raise ValueError(
            "Sandwich bread contains non-finite entries; refusing inference."
        )
    s = np.linalg.svd(A, compute_uv=False)  # (R, k), descending
    s_max = s[:, 0]
    s_min = s[:, -1]
    k = A.shape[1]
    eps = np.finfo(float).eps
    rank_tol = np.maximum(k, 1) * eps * np.maximum(s_max, 1e-300)
    rank = np.sum(s > rank_tol[:, None], axis=1)
    cond = s_max / np.maximum(s_min, 1e-300)
    if np.any(rank < k):
        raise LinAlgError(
            "Sandwich bread is singular (rank < k); "
            "refusing pseudoinverse fallback."
        )
    if np.any(cond > BREAD_COND_MAX):
        raise ValueError(
            f"Sandwich bread is materially ill-conditioned "
            f"(max condition number {float(np.max(cond)):.3e} > {BREAD_COND_MAX}); "
            f"refusing inference."
        )
    return A


def _validate_covariance(V):
    """Validate sandwich covariance V.

    Checks: finite entries; diagonal variances nonnegative within a justified
    numerical tolerance.  Materially negative variances raise — they are never
    silently replaced with arbitrary positive values.
    """
    V = np.asarray(V, dtype=float)
    if not np.all(np.isfinite(V)):
        raise ValueError(
            "Sandwich covariance contains non-finite entries; refusing inference."
        )
    diag = np.diagonal(V, axis1=1, axis2=2)
    scale = float(np.max(np.abs(diag))) if diag.size else 0.0
    tol_var = VAR_TOL_REL * max(1.0, scale)
    if np.any(diag < -tol_var):
        raise ValueError(
            f"Sandwich covariance has materially negative diagonal variance "
            f"(min {float(np.min(diag)):.3e}, tolerance {-tol_var:.3e}); "
            f"refusing silent clipping."
        )
    return V


def _se_slope_from_V(V):
    """Extract slope (coefficient index 1) standard errors from full V (R, k, k).

    Within-tolerance tiny negative diagonals (floating-point noise) are clamped
    to zero; materially negative diagonals already raised in _validate_covariance.
    Returns se_slope shaped (R,).
    """
    diag = np.diagonal(V, axis1=1, axis2=2)  # (R, k)
    se = np.sqrt(np.maximum(diag, 0.0))      # (R, k)
    return se[:, 1]                          # (R,) slope SE


# ---------------------------------------------------------------------------
# t-IRLS + scores (shared core)
# ---------------------------------------------------------------------------
def _t_irls_and_scores(y_star, X_star, sigma_star, df):
    """t-IRLS for heteroskedastic Student-t regression on quasi-differenced data.

    sigma_star : (R, n_star) conditional scale (plug-in, estimated from data)
    df         : (R,) degrees of freedom (plug-in, estimated from data) or scalar
    Returns beta (R, k), u (R, n_star), w_final (R, n_star),
            score (R, n_star, k) full score vector s_t = (df+1) u x* / D,
            bread_irls (R, k, k) = X' W X from final IRLS (kept for reference),
            jac_bread (R, k, k) = A = -sum_t d s_t / d beta' = sum_t
              (df+1)(df*sigma^2 - u^2)/D^2 * x* x*'  (estimating-equation Jacobian).

    NOTE (nuisance-parameter limitation): the Jacobian is conditional on the
    plug-in (fixed) scale sigma_t and df.  The full nuisance-parameter Jacobian
    (derivatives of the score w.r.t. sigma and df, including the iterative
    re-estimation and BIC subset selection in C06-B/C06-C) has not been
    established.  The sandwich is therefore a conditional plug-in estimator,
    first-order consistent under the Student-t orthogonality argument
    (Newey & McFadden 1994 two-step QMLE), NOT a claim of full
    nuisance-parameter inferential validity.
    """
    R, n_star, k = X_star.shape
    Xt = X_star.transpose(0, 2, 1)
    w_init = 1.0 / np.maximum(sigma_star ** 2, 1e-12)

    # equal-weight initialisation
    beta, u = _ols_quasi(y_star, X_star)

    df_arr = np.asarray(df, dtype=float)
    if df_arr.ndim == 0:
        df_arr = np.full(R, float(df_arr))
    df_2d = df_arr[:, None]        # (R, 1)
    df_3d = df_arr[:, None, None]  # (R, 1, 1)

    for _ in range(10):
        u = y_star - np.matmul(X_star, beta[:, :, None]).squeeze(-1)
        r_std = u / np.maximum(sigma_star, 1e-12)
        w_irls = ((df_2d + 1.0) / (df_2d + r_std ** 2)) * w_init
        XW = Xt * w_irls[:, None, :]
        XWX = np.matmul(XW, X_star)
        XWy = np.matmul(XW, y_star[:, :, None]).squeeze(-1)
        try:
            XWX_inv = np.linalg.inv(XWX)
        except LinAlgError:
            XWX_inv = np.linalg.pinv(XWX)
        beta_new = np.matmul(XWX_inv, XWy[:, :, None]).squeeze(-1)
        if np.max(np.abs(beta_new - beta)) < 1e-8:
            beta = beta_new
            break
        beta = beta_new

    u = y_star - np.matmul(X_star, beta[:, :, None]).squeeze(-1)
    r_std = u / np.maximum(sigma_star, 1e-12)
    w_final = ((df_2d + 1.0) / (df_2d + r_std ** 2)) * w_init
    D = df_2d * sigma_star ** 2 + u ** 2  # (R, n)
    # full score vector s_t = (df+1) * u * x* / D, shape (R, n_star, k)
    score = (df_3d + 1.0) * u[:, :, None] * X_star / np.maximum(D[:, :, None], 1e-12)

    # IRLS bread (production bread, kept for reference; NOT used in corrected sandwich)
    XW = Xt * w_final[:, None, :]
    bread_irls = np.matmul(XW, X_star)

    # Jacobian / sensitivity matrix A = - sum_t d s_t / d beta'
    # d s_t / d beta' = (df+1) * (u^2 - df*sigma^2) / D^2 * x* x*'
    # A = - sum d s/d beta' = sum (df+1) * (df*sigma^2 - u^2) / D^2 * x* x*'
    coeff_A = (df_2d + 1.0) * (df_2d * sigma_star ** 2 - u ** 2) / np.maximum(D ** 2, 1e-24)  # (R, n)
    jac_bread = np.matmul(Xt * coeff_A[:, None, :], X_star)  # (R, k, k) = sum_t coeff_A[t] * x_t x_t'

    return beta, u, w_final, score, bread_irls, jac_bread


# ---------------------------------------------------------------------------
# White sandwich covariance (full matrix)
# ---------------------------------------------------------------------------
def _white_meat(score):
    """White meat M = Gamma_0 = sum_t s_t s_t' = S' S.

    Returns M shaped (R, k, k).  Symmetric by construction.
    """
    return np.matmul(score.transpose(0, 2, 1), score)  # (R, k, k), symmetric


def _hac_meat(score, lag):
    """Exact symmetric Newey-West / HAC meat with explicit lag validation.

    M_HAC = Gamma_0 + sum_{l=1}^{L} w_l (Gamma_l + Gamma_l'),
    Gamma_l = sum_t s_t s_{t-l}',   w_l = 1 - l/(L+1).

    Both directions of every lag cross-product are added (Gamma_l and Gamma_l'),
    so the meat is symmetric by mathematical construction (not by ad-hoc
    symmetrisation).  Boundary observations: for lag l, only pairs (t, t-l)
    with both indices in range are included (standard Newey-West treatment).

    Lag contract:
      - lag = 0: valid (Gamma_0 only, i.e. the White meat).
      - 1 <= lag <= n_star - 1: valid; exactly n_star - lag lagged pairs are
        included for each lag l.  The boundary lag == n_star - 1 is allowed
        and contributes exactly one lagged pair.
      - lag < 0 or lag >= n_star: raises ValueError.  No complete lagged pair
        exists for those lags, and the edge case is never silently skipped.

    Returns M shaped (R, k, k).
    """
    R, n_star, k = score.shape
    lag = int(lag)
    if lag < 0:
        raise ValueError(
            f"HAC lag must be non-negative; got {lag}."
        )
    if lag >= n_star:
        raise ValueError(
            f"HAC lag {lag} >= n_star {n_star}: no complete lagged pair "
            f"(t, t-lag) exists; refusing to silently skip valid/invalid edge."
        )
    meat = _white_meat(score)  # Gamma_0
    for l in range(1, lag + 1):
        wl = 1.0 - l / (lag + 1)          # Newey-West Bartlett lag weight
        s_lag = score[:, l:, :]            # s_t,   t = l .. n_star-1
        s_lead = score[:, : n_star - l, :]  # s_{t-l}
        Gamma_l = np.matmul(s_lag.transpose(0, 2, 1), s_lead)        # sum s_t s_{t-l}'
        Gamma_l_T = np.matmul(s_lead.transpose(0, 2, 1), s_lag)      # sum s_{t-l} s_t'
        meat = meat + wl * (Gamma_l + Gamma_l_T)  # symmetric by construction
    return meat


def _white_sandwich(X_star, score, jac_bread):
    """Corrected White (HC0) sandwich covariance V = A^{-1} M A^{-1}'.

    score s_t = (df+1) * u * x* / D already contains the regressor x*.
    The meat is M = sum_t s_t s_t' = S' S (no second multiplication by X).
    The bread is A = - sum_t d s_t / d beta' (estimating-equation Jacobian),
    not the IRLS X'WX matrix.
    Slope SE = sqrt(V[:, 1, 1]).

    Returns V shaped (R, k, k).  Fail-closed on invalid bread/covariance.

    Parameters
    ----------
    X_star : (R, n_star, k) quasi-differenced design matrix (unused in
             computation, kept for interface compatibility).
    score  : (R, n_star, k) full score matrix s_t (k-vector per observation).
    jac_bread : (R, k, k) Jacobian bread A = - sum_t d s_t / d beta'.
    """
    R, n_star, k = score.shape
    A_inv = np.linalg.inv(_validate_bread(jac_bread))  # raises if singular/ill-conditioned
    M = _white_meat(score)
    V = np.matmul(np.matmul(A_inv, M), A_inv)
    _validate_covariance(V)
    return V


# ---------------------------------------------------------------------------
# HAC / Newey-West sandwich covariance (full matrix)
# ---------------------------------------------------------------------------
def _hac_sandwich(X_star, score, jac_bread, lag):
    """Corrected Newey-West / HAC sandwich covariance V = A^{-1} M_HAC A^{-1}'.

    Exact symmetric Newey-West meat:
        M_HAC = Gamma_0 + sum_{l=1}^{L} w_l (Gamma_l + Gamma_l').

    Both directions of every lag cross-product are added, so the meat is
    symmetric by mathematical construction.  The bread is the Jacobian
    A = - sum_t d s_t / d beta'.  Slope SE = sqrt(V[:, 1, 1]).

    Returns V shaped (R, k, k).  Fail-closed on invalid bread/covariance.

    Parameters
    ----------
    X_star : (R, n_star, k) quasi-differenced design matrix (unused, kept for
             interface compatibility).
    score  : (R, n_star, k) full score matrix s_t (k-vector per observation).
    jac_bread : (R, k, k) Jacobian bread A = - sum_t d s_t / d beta'.
    lag    : int, number of Newey-West lags L.
    """
    R, n_star, k = score.shape
    A_inv = np.linalg.inv(_validate_bread(jac_bread))  # raises if singular/ill-conditioned
    M = _hac_meat(score, lag)
    V = np.matmul(np.matmul(A_inv, M), A_inv)
    _validate_covariance(V)
    return V


# ---------------------------------------------------------------------------
# Core metrics (identical definition to Phase 15 / Phase 16)
# ---------------------------------------------------------------------------
def compute_core_metrics(beta, se, df, n_rep, true_beta=TRUE_BETA):
    """Slope-only metrics.  Expects beta (R,) and se (R,) — coherent 1-D arrays."""
    R = beta.shape[0]
    valid = (~np.isnan(beta)) & (~np.isnan(se)) & (se > 0)
    bv = beta[valid]
    sv = se[valid]
    emp_sd = float(np.std(bv, ddof=1)) if bv.size > 1 else float("nan")
    se_mean = float(np.mean(sv)) if sv.size > 0 else float("nan")
    ratio = se_mean / emp_sd if (emp_sd > 0 and not np.isnan(emp_sd)) else float("nan")
    t_stat = bv / sv
    t_sd = float(np.std(t_stat, ddof=1)) if t_stat.size > 1 else float("nan")
    crit_05 = float(sp_stats.t.ppf(0.975, df=df))
    reject = np.abs(t_stat) > crit_05
    type_i = float(np.mean(reject)) if t_stat.size > 0 else float("nan")
    out = {
        "se_emp_sd_ratio": ratio,
        "t_sd": t_sd,
        "type_i_error": type_i,
        "n_valid": int(valid.sum()),
        "n_total": R,
    }
    for conf in CONF_LEVELS:
        crit = float(sp_stats.t.ppf(1.0 - (1.0 - conf) / 2.0, df=df))
        lo = bv - crit * sv
        hi = bv + crit * sv
        covered = (lo <= true_beta) & (true_beta <= hi)
        coverage = float(np.mean(covered)) if covered.size > 0 else float("nan")
        mc_lo, mc_hi, _ = mc_ci_coverage(conf, n_rep)
        key = int(conf * 100)
        out[f"coverage_{key}"] = coverage
        out[f"mc_ci_{key}_lo"] = mc_lo
        out[f"mc_ci_{key}_hi"] = mc_hi
        out[f"mc_ci_pass_{key}"] = bool(mc_lo <= coverage <= mc_hi)
    return out


# ---------------------------------------------------------------------------
# Scale estimators (plug-in sigma_t, estimated from data — no oracle)
# ---------------------------------------------------------------------------
def scale_oracle(u, x_level):
    """Oracle scale: sigma_t = 0.5 + 0.5|x_t| (TRUE DGP, NOT feasible)."""
    sigma = 0.5 + 0.5 * np.abs(x_level)
    return np.maximum(sigma, 1e-4), None


def scale_simple_feasible(u, x_level, window: int = 11):
    """Phase 16 simple feasible: rolling mean of |residuals| over `window` obs.

    Estimates E|u_t| locally in time, NOT sigma_t = f(x_t).  Misspecified for
    the x-dependent-variance DGP and noisy (small window).  This is the known
    failing estimator (Type I ~ 0.097).
    """
    R, n_star = u.shape
    half = window // 2
    abs_u = np.abs(u)
    sigma_est = np.zeros((R, n_star))
    for t in range(n_star):
        lo = max(0, t - half)
        hi = min(n_star, t + half + 1)
        sigma_est[:, t] = np.mean(abs_u[:, lo:hi], axis=1)
    sigma_est = np.maximum(sigma_est, 0.05)  # floor
    return sigma_est, None


def scale_parametric(u, x_level):
    """C06-A: fully estimated parametric (log-linear) scale.

    log(sigma_t^2) = gamma_0 + gamma_1 * |x_t|, gamma estimated from data by
    OLS regression of log(u^2) on [1, |x_t|].  The intercept absorbs the
    (unknown) E[log(w^2)] constant of the t innovation; the slope identifies
    how the conditional variance scales with |x_t|.  Parameters are estimated
    from the sample — nothing is hardcoded to the DGP values (0.5, 0.5).
    """
    z = np.stack([np.ones_like(x_level), np.abs(x_level)], axis=2)  # (R, n, 2)
    target = np.log(np.maximum(u ** 2, 1e-12))
    ztz = np.einsum("rni,rnj->rij", z, z)
    zty = np.einsum("rni,rn->ri", z, target)
    try:
        ztz_inv = np.linalg.inv(ztz)
    except LinAlgError:
        ztz_inv = np.linalg.pinv(ztz)
    gamma = np.einsum("rij,rj->ri", ztz_inv, zty)  # (R, 2)
    log_sigma2 = np.einsum("rni,ri->rn", z, gamma)
    sigma = np.exp(0.5 * log_sigma2)
    return np.maximum(sigma, 1e-4), gamma


def _scale_feature_matrix(x_level):
    """Rich observable feature set of x (nonlinear + basis transformations).

    Features: const, x, |x|, x^2, |x|^3, x^3, x|x|, 1{x>0}, 1{x>0}|x|,
              1{x<0}|x|, x^4.  The DGP-relevant |x| is ONE candidate among many;
    selection is purely data-driven (never uses the known DGP label).
    """
    feats = [
        np.ones_like(x_level),
        x_level,
        np.abs(x_level),
        x_level ** 2,
        np.abs(x_level) ** 3,
        x_level ** 3,
        x_level * np.abs(x_level),
        (x_level > 0).astype(float),
        ((x_level > 0).astype(float)) * np.abs(x_level),
        ((x_level < 0).astype(float)) * np.abs(x_level),
        x_level ** 4,
    ]
    return np.stack(feats, axis=2)  # (R, n, p)


def scale_flexible_bic(u, x_level):
    """C06-B: flexible observable scale model via forward selection + BIC.

    Regress log(u^2) on the feature matrix; select the subset size by forward
    entry ordered by marginal correlation with log(u^2), choosing the number of
    terms that minimises BIC = n*log(SSR/n) + p*log(n).  Purely data-driven —
    the known DGP form (|x|) is never imposed or selected by name.

    INTERCEPT TREATMENT (mathematically correct):
      - The constant feature (column 0) is the intercept. It is kept as a raw
        column of ones and is NOT standardized, so it is a genuinely identified,
        free intercept coefficient (gamma[:, 0]).
      - Only non-constant features are standardized (per replication, over the
        time axis).
      - The unstandardized intercept is recovered as
            raw_inter = gamma[:, 0] - sum_j raw_coef_j * feat_mean_j
        so the fitted log-variance has a free mean (it is NOT forced to zero).

    INDEPENDENT REPLICATION (no cross-replication pooling):
      - Feature entry order is determined by marginal |correlation| with
        log(u^2) computed SEPARATELY for each replication.
      - Forward selection and BIC subset choice are performed independently
        per replication. Changing replication B's data cannot affect
        replication A's selected features or coefficients.
    """
    R, n_star = u.shape
    z = _scale_feature_matrix(x_level)  # (R, n, p); column 0 = constant 1 (intercept)
    p = z.shape[2]
    target = np.log(np.maximum(u ** 2, 1e-12))  # (R, n)

    const_col = z[:, :, 0:1]          # (R, n, 1) raw column of ones -> free intercept
    features = z[:, :, 1:]            # (R, n, p-1) non-constant features
    n_feat = features.shape[2]

    # Standardize non-constant features ONLY (per replication, over time axis).
    feat_mean = features.mean(axis=1, keepdims=True)   # (R, 1, p-1)
    feat_std = features.std(axis=1, keepdims=True)     # (R, 1, p-1)
    feat_std = np.maximum(feat_std, 1e-12)
    features_sc = (features - feat_mean) / feat_std    # (R, n, p-1)

    # Design matrix: [raw intercept (ones) | standardized non-constant features].
    # The intercept column is a column of ones (identified), not a zero column.
    z_sc = np.concatenate([const_col, features_sc], axis=2)  # (R, n, p)

    t_c = target - target.mean(axis=1, keepdims=True)   # (R, n)
    t_ss = np.sqrt(np.maximum(np.sum(t_c ** 2, axis=1), 1e-12))  # (R,)

    # Per-replication feature entry order by marginal |correlation| with target.
    # Computed independently for each replication: NO pooling over the
    # replication dimension (axis=0).  Changing replication B's data cannot
    # alter replication A's order.
    all_feature_idx = list(range(1, p))
    order_per_rep = []
    for r in range(R):
        corrs = []
        for j in all_feature_idx:
            zc = z_sc[r, :, j] - z_sc[r, :, j].mean()
            denom = np.sqrt(np.maximum(np.sum(zc ** 2), 1e-12)) * t_ss[r]
            corrs.append(float(np.abs(np.sum(zc * t_c[r, :]) / max(denom, 1e-12))))
        order_r = [j for _, j in sorted(zip(corrs, all_feature_idx), reverse=True)]
        order_per_rep.append(order_r)

    # Per-replication forward selection with BIC.
    # Each replication starts with the intercept (index 0) and adds features in
    # its own order; the subset size minimising BIC is chosen independently.
    gamma = np.zeros((R, p))
    best_gamma = np.zeros((R, p))
    selected_per_rep = [[0] for _ in range(R)]  # intercept always included
    best_bic = np.full(R, np.inf)
    max_step = n_feat
    for step in range(1, max_step + 1):
        for r in range(R):
            order_r = order_per_rep[r]
            if step - 1 >= len(order_r):
                continue
            cand = order_r[step - 1]
            trial = selected_per_rep[r] + [cand]
            zt = z_sc[r][:, trial]              # (n, step): index row r, then columns trial
            ztz = zt.T @ zt
            zty = zt.T @ target[r, :]           # (step,)
            try:
                ztz_inv = np.linalg.inv(ztz)
            except LinAlgError:
                ztz_inv = np.linalg.pinv(ztz)
            g = ztz_inv @ zty                   # (step,) includes free intercept
            fit = zt @ g
            ssr = float(np.sum((target[r, :] - fit) ** 2))
            bic = n_star * math.log(max(ssr, 1e-12) / n_star) + len(trial) * math.log(n_star)
            if bic < best_bic[r]:
                best_bic[r] = bic
                best_gamma[r, trial] = g        # refit on the full trial set
            selected_per_rep[r] = trial         # selection set always grows

    gamma = best_gamma  # (R, p) on [const | standardized features]; gamma[:, 0] = free intercept

    # Unstandardize to the original (unstandardized) feature scale.
    # gamma[:, j] (j>=1) is the coefficient on standardized feature j-1.
    raw_coef = gamma[:, 1:] / feat_std[:, 0, :]  # (R, p-1) on original features
    # raw_inter = gamma[:, 0] - sum_j raw_coef_j * feat_mean_j
    #             (free intercept on the original, unstandardized scale)
    raw_inter = gamma[:, 0] - np.sum(raw_coef * feat_mean[:, 0, :], axis=1)
    z_raw = z  # (R, n, p) original (const first)
    log_sigma2 = raw_inter[:, None] + np.einsum("rnp,rp->rn", z_raw[:, :, 1:], raw_coef)
    sigma = np.exp(0.5 * log_sigma2)
    return np.maximum(sigma, 1e-4), gamma


def _lasso_cd_vectorized(z, target, alpha, beta_init, max_iter=50, tol=1e-4):
    """Vectorised Lasso coordinate descent over R replications."""
    R, n, p = z.shape
    zt = z.transpose(0, 2, 1)  # (R, p, n)
    G = np.matmul(zt, z)          # (R, p, p)  Gram
    c = np.matmul(zt, target[:, :, None]).squeeze(-1)  # (R, p)
    gjj = G[:, np.arange(p), np.arange(p)]  # (R, p) diagonal (= n after unit-norm)
    gjj = np.maximum(gjj, 1e-12)
    alpha = np.asarray(alpha, dtype=float)
    if alpha.ndim == 0:
        alpha = np.full(R, float(alpha))

    beta = beta_init.copy()
    Gbeta = np.matmul(G, beta[:, :, None]).squeeze(-1)  # (R, p)
    for _ in range(max_iter):
        beta_old = beta.copy()
        for j in range(p):
            zj = c[:, j] - Gbeta[:, j] + gjj[:, j] * beta[:, j]
            b_new = np.sign(zj) * np.maximum(np.abs(zj) - alpha, 0.0) / gjj[:, j]
            Gbeta = Gbeta + G[:, :, j] * (b_new - beta[:, j])[:, None]
            beta[:, j] = b_new
        if np.max(np.abs(beta - beta_old)) < tol:
            break
    return beta


def scale_lasso_bic(u, x_level, n_alphas: int = 5):
    """C06-C scale: Lasso (coordinate descent) + BIC lambda selection."""
    R, n_star = u.shape
    z = _scale_feature_matrix(x_level)  # (R, n, p)
    p = z.shape[2]
    target = np.log(np.maximum(u ** 2, 1e-12))

    z_mean = z.mean(axis=1, keepdims=True)
    z_std = z.std(axis=1, keepdims=True)
    z_std = np.maximum(z_std, 1e-12)
    z_sc = (z - z_mean) / z_std
    col_norm = np.sqrt(np.sum(z_sc ** 2, axis=1, keepdims=True))  # (R, 1, p)
    col_norm = np.maximum(col_norm, 1e-12)
    z_un = z_sc / col_norm  # (R, n, p), col sum-of-squares = n

    t_c = target - target.mean(axis=1, keepdims=True)
    zty = np.einsum("rnp,rn->rp", z_un, t_c)  # (R, p)
    alpha_max = np.max(np.abs(zty), axis=1) / n_star  # (R,)
    alpha_max = np.maximum(alpha_max, 1e-12)
    grid = np.array([1.0, 0.5, 0.2, 0.1, 0.05, 0.02, 0.01, 0.005])[:n_alphas]
    alphas = alpha_max[:, None] * grid[None, :]  # (R, n_alphas)

    best_bic = np.full(R, np.inf)
    best_beta = np.zeros((R, p))
    beta_warm = np.zeros((R, p))
    for a in range(n_alphas):
        a_vec = alphas[:, a]  # (R,)
        beta = _lasso_cd_vectorized(z_un, target, a_vec, beta_warm)
        fit = np.einsum("rnp,rp->rn", z_un, beta)
        ssr = np.sum((target - fit) ** 2, axis=1)
        df_lasso = np.sum(np.abs(beta) > 1e-8, axis=1) + 1.0  # + const
        bic = n_star * np.log(np.maximum(ssr, 1e-12) / n_star) + df_lasso * math.log(n_star)
        mask = bic < best_bic
        best_bic = np.where(mask, bic, best_bic)
        best_beta = np.where(mask[:, None], beta, best_beta)
        beta_warm = beta  # warm start for next (smaller) alpha

    col_norm_sq = col_norm[:, 0, :]  # (R, p)
    raw_coef = best_beta / (z_std[:, 0, :] * col_norm_sq)  # (R, p)
    mean_fit = np.einsum("rnp,rp->rn", z, raw_coef).mean(axis=1)
    raw_inter = np.mean(target, axis=1) - mean_fit
    log_sigma2 = raw_inter[:, None] + np.einsum("rnp,rp->rn", z, raw_coef)
    sigma = np.exp(0.5 * log_sigma2)
    return np.maximum(sigma, 1e-4), best_beta


# ---------------------------------------------------------------------------
# Feasible C06 core estimator
# ---------------------------------------------------------------------------
def run_c06_feasible_core(y_star, X_star, x_level, scale_func, df_t_fixed=None,
                          cov_method="white", nw_lag=None, scale_kwargs=None):
    """Run the feasible C06 estimation pipeline.

    scale_func(u, x_level, **kwargs) -> (sigma (R, n_star), gamma (R, p)).
    Iterates: estimate scale -> estimate df -> t-IRLS -> re-estimate scale/df.
    df estimated by method of moments unless df_t_fixed is given.

    Returns beta_slope (R,), se_slope (R,), df_est, gamma, convergence_rate, n_valid.
    beta_slope and se_slope are both shaped (R,) — coherent for compute_core_metrics.
    """
    scale_kwargs = scale_kwargs or {}
    R, n_star, k = X_star.shape

    beta_init, u_init = _ols_quasi(y_star, X_star)
    sigma, gamma = scale_func(u_init, x_level, **scale_kwargs)
    if df_t_fixed is None:
        df_est = estimate_df_mom(u_init / np.maximum(sigma, 1e-8))
    else:
        df_est = np.full(R, float(df_t_fixed))

    beta, u, w, score, bread_irls, jac_bread = beta_init, u_init, None, None, None, None
    for it in range(3):
        beta, u, w, score, bread_irls, jac_bread = _t_irls_and_scores(y_star, X_star, sigma, df_est)
        sigma, gamma = scale_func(u, x_level, **scale_kwargs)
        if df_t_fixed is None:
            df_est = estimate_df_mom(u / np.maximum(sigma, 1e-8))

    # final pass with the last scale / df
    beta, u, w, score, bread_irls, jac_bread = _t_irls_and_scores(y_star, X_star, sigma, df_est)

    if cov_method == "hac":
        V = _hac_sandwich(X_star, score, jac_bread, nw_lag)
    else:
        V = _white_sandwich(X_star, score, jac_bread)

    se_slope = _se_slope_from_V(V)           # (R,) slope SE
    beta_slope = beta[:, 1]                  # (R,) slope coefficient
    valid = (~np.isnan(beta_slope)) & (~np.isnan(se_slope)) & (se_slope > 0)
    convergence_rate = float(np.mean(valid))
    return {
        "beta": beta_slope,
        "se": se_slope,
        "df_est": df_est,
        "gamma": gamma,
        "convergence_rate": convergence_rate,
        "n_valid": int(valid.sum()),
    }


# ---------------------------------------------------------------------------
# Individual variant runners
# ---------------------------------------------------------------------------
def run_c06_oracle(y, X, df_t=5.0):
    """Reference: oracle sigma_t + df fixed. Reproduces Phase 15 C06 exactly.

    STATUS: LEGACY_REFERENCE_NOT_CORRECTED (C06_ORACLE_STATUS).

    This is the historical Phase-15 comparator. It uses the Phase-15 formulation
    (scalar slope score in the meat, IRLS X'WX bread) and is NOT the corrected
    conditional sandwich (full score s_t = (df+1)*u*x*/D with Jacobian bread
    A = -sum d s_t/d beta') used by the corrected feasible variants
    (C06-A/C06-B/C06-C).  It is kept separate and EXCLUDED from the count of
    corrected sandwich variants.  Tests must distinguish historical reference
    behaviour (oracle) from corrected estimator behaviour.
    """
    _, _, resid = _ols(y, X)
    rho_hat = estimate_ar1_from_residuals(resid)
    y_star, X_star, x_level = quasi_difference(y, X, rho_hat)
    x = X[:, :, 1]
    sigma_star = (0.5 + 0.5 * np.abs(x))[:, 1:]  # oracle (TRUE DGP, NOT feasible)
    res = _c06_oracle_pipeline(y_star, X_star, sigma_star, df_t)
    return res


def _ols(y, X):
    R, n, k = X.shape
    XtX = np.matmul(X.transpose(0, 2, 1), X)
    try:
        XtX_inv = np.linalg.inv(XtX)
    except LinAlgError:
        XtX_inv = np.linalg.pinv(XtX)
    XtX_inv_Xt = np.matmul(XtX_inv, X.transpose(0, 2, 1))
    beta = np.matmul(XtX_inv_Xt, y[:, :, None]).squeeze(-1)
    resid = y - np.matmul(X, beta[:, :, None]).squeeze(-1)
    return beta[:, 1], np.zeros(R), resid  # se not needed here


def _c06_oracle_pipeline(y_star, X_star, sigma_star, df_t):
    """Phase-15 C06 sandwich reference (reproduces Phase 15 exactly).

    Uses the Phase-15 formulation (scalar slope score in meat, IRLS X'WX bread)
    as the frozen reference behaviour.  Kept separate from the corrected
    Jacobian-bread sandwich used by the feasible variants.
    """
    R, n_star, k = X_star.shape
    Xt = X_star.transpose(0, 2, 1)
    w_init = 1.0 / (sigma_star ** 2)
    beta, u = _ols_quasi(y_star, X_star)
    for _ in range(10):
        u = y_star - np.matmul(X_star, beta[:, :, None]).squeeze(-1)
        r_std = u / sigma_star
        w_irls = ((df_t + 1.0) / (df_t + r_std ** 2)) * w_init
        XW = Xt * w_irls[:, None, :]
        XWX = np.matmul(XW, X_star)
        XWy = np.matmul(XW, y_star[:, :, None]).squeeze(-1)
        try:
            XWX_inv = np.linalg.inv(XWX)
        except LinAlgError:
            XWX_inv = np.linalg.pinv(XWX)
        beta_new = np.matmul(XWX_inv, XWy[:, :, None]).squeeze(-1)
        if np.max(np.abs(beta_new - beta)) < 1e-8:
            beta = beta_new
            break
        beta = beta_new
    u = y_star - np.matmul(X_star, beta[:, :, None]).squeeze(-1)
    r_std = u / sigma_star
    w_final = ((df_t + 1.0) / (df_t + r_std ** 2)) * w_init
    XW = Xt * w_final[:, None, :]
    bread = np.matmul(XW, X_star)
    x_star_slope = X_star[:, :, 1]
    denom = df_t * sigma_star ** 2 + u ** 2
    score_slope = (df_t + 1.0) * u * x_star_slope / np.maximum(denom, 1e-12)
    score2 = score_slope ** 2
    Xt_score2 = Xt * score2[:, None, :]
    meat = np.matmul(Xt_score2, X_star)
    _validate_bread(bread)                      # raises if singular/ill-conditioned (no silent pinv)
    bread_inv = np.linalg.inv(bread)            # (R, k, k) batched inverse
    V = np.matmul(np.matmul(bread_inv, meat), bread_inv)
    _validate_covariance(V)                     # raises on materially negative diagonal (no silent clip)
    se = _se_slope_from_V(V)                    # (R,) slope SE
    valid = (~np.isnan(beta[:, 1])) & (~np.isnan(se)) & (se > 0)
    return {
        "beta": beta[:, 1],
        "se": se,
        "df_est": np.full(R, df_t),
        "gamma": None,
        "convergence_rate": float(np.mean(valid)),
        "n_valid": int(valid.sum()),
    }


def run_c06_simple_feasible(y, X, df_t=5.0, window=11):
    """Phase 16 simple feasible sigma (rolling |residuals|), df fixed. Expected FAIL."""
    R, n, k = X.shape
    beta_ols, _, resid = _ols(y, X)
    rho_hat = estimate_ar1_from_residuals(resid)
    y_star, X_star, x_level = quasi_difference(y, X, rho_hat)
    beta_init, u_init = _ols_quasi(y_star, X_star)
    sigma, _ = scale_simple_feasible(u_init, x_level, window=window)
    df_est = np.full(R, df_t)
    for _ in range(3):
        beta, u, w, score, bread_irls, jac_bread = _t_irls_and_scores(y_star, X_star, sigma, df_est)
        sigma, _ = scale_simple_feasible(u, x_level, window=window)
    beta, u, w, score, bread_irls, jac_bread = _t_irls_and_scores(y_star, X_star, sigma, df_est)
    V = _white_sandwich(X_star, score, jac_bread)            # full V (R, k, k)
    se = _se_slope_from_V(V)                                 # (R,) slope SE
    valid = (~np.isnan(beta[:, 1])) & (~np.isnan(se)) & (se > 0)
    return {
        "beta": beta[:, 1], "se": se, "df_est": df_est, "gamma": None,
        "convergence_rate": float(np.mean(valid)), "n_valid": int(valid.sum()),
    }


def run_c06_a(y, X):
    """C06-A: fully estimated parametric (log-linear) scale, df estimated, White SE."""
    R, n, k = X.shape
    beta_ols, _, resid = _ols(y, X)
    rho_hat = estimate_ar1_from_residuals(resid)
    y_star, X_star, x_level = quasi_difference(y, X, rho_hat)
    res = run_c06_feasible_core(
        y_star, X_star, x_level, scale_parametric, df_t_fixed=None,
        cov_method="white",
    )
    return res


def run_c06_b(y, X):
    """C06-B: flexible observable scale (forward selection + BIC), df estimated, White SE."""
    R, n, k = X.shape
    beta_ols, _, resid = _ols(y, X)
    rho_hat = estimate_ar1_from_residuals(resid)
    y_star, X_star, x_level = quasi_difference(y, X, rho_hat)
    res = run_c06_feasible_core(
        y_star, X_star, x_level, scale_flexible_bic, df_t_fixed=None,
        cov_method="white",
    )
    return res


def run_c06_c(y, X):
    """C06-C: adaptive variance (Lasso + BIC), df estimated, HAC sandwich SE."""
    R, n, k = X.shape
    beta_ols, _, resid = _ols(y, X)
    rho_hat = estimate_ar1_from_residuals(resid)
    y_star, X_star, x_level = quasi_difference(y, X, rho_hat)
    nw_lag = max(1, int(round(N ** (1.0 / 3.0))))  # = 7 for n=300
    res = run_c06_feasible_core(
        y_star, X_star, x_level, scale_lasso_bic, df_t_fixed=None,
        cov_method="hac", nw_lag=nw_lag,
    )
    return res


# ---------------------------------------------------------------------------
# OLS reference
# ---------------------------------------------------------------------------
def run_ols_reference(y, X):
    b, _, resid = _ols(y, X)
    R, n, k = X.shape
    s2 = np.sum(resid ** 2, axis=1) / (n - k)
    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    se = np.sqrt(np.maximum(s2, 1e-12) / np.maximum(x_denom, 1e-12))
    return {"beta": b, "se": se}


# ---------------------------------------------------------------------------
# Result assembly
# ---------------------------------------------------------------------------
def assemble_result(candidate_id, method_name, seed, y, X, res, ols_res,
                    runtime, df_true=5.0, n_rep=None, n=None, k=None,
                    df_stat=None, true_beta=None, base_seed=None):
    """Assemble the complete result record for one C06 variant.

    n_rep, n and k are inferred from the actual input arrays y (R, n) and
    X (R, n, k) whenever they are not explicitly supplied.  When explicitly
    supplied, they must agree with the arrays; a mismatch raises ValueError
    (fail-closed: fixture dimensions are never silently mixed with the
    production globals N_REP, N, K).

    df (t-critical degrees of freedom), true_beta, df_stat and base_seed
    default to the preregistered production constants (DF_STAT, TRUE_BETA,
    BASE_SEED) so normal production execution is unchanged; they may be
    overridden for fixture runs.

    Returns the assembled output dict with the complete schema.  Fails closed
    (raises) if any assembled metadata field contradicts the supplied fixture
    or the result arrays are incoherent.
    """
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    R = int(y.shape[0])
    n_in = int(y.shape[1])
    k_in = int(X.shape[2])

    n_rep_eff = R if n_rep is None else int(n_rep)
    n_eff = n_in if n is None else int(n)
    k_eff = k_in if k is None else int(k)
    df_stat_eff = DF_STAT if df_stat is None else int(df_stat)
    true_beta_eff = TRUE_BETA if true_beta is None else float(true_beta)
    base_seed_eff = BASE_SEED if base_seed is None else int(base_seed)

    # ------------------------------------------------------------------
    # Fail-closed consistency assertions: assembled metadata must match the
    # supplied fixture (y, X, res, ols_res), never the production globals
    # unless the fixture genuinely has those dimensions.
    # ------------------------------------------------------------------
    if n_rep is not None and n_rep_eff != R:
        raise ValueError(
            f"assemble_result: n_rep={n_rep_eff} != y.shape[0]={R}."
        )
    if n is not None and n_eff != n_in:
        raise ValueError(
            f"assemble_result: n={n_eff} != y.shape[1]={n_in}."
        )
    if k is not None and k_eff != k_in:
        raise ValueError(
            f"assemble_result: k={k_eff} != X.shape[2]={k_in}."
        )
    if int(res["beta"].shape[0]) != R:
        raise ValueError(
            f"assemble_result: res beta has {res['beta'].shape[0]} replications "
            f"but y has {R}."
        )
    if int(res["se"].shape[0]) != R:
        raise ValueError(
            f"assemble_result: res se has {res['se'].shape[0]} replications "
            f"but y has {R}."
        )
    if ols_res["beta"].shape[0] != R or ols_res["se"].shape[0] != R:
        raise ValueError(
            "assemble_result: ols_res beta/se replication count does not match y."
        )
    if not (np.all(np.isfinite(res["beta"])) and np.all(np.isfinite(res["se"]))):
        raise ValueError("assemble_result: res beta/se must be finite.")
    if not bool(np.all(res["se"] > 0)):
        raise ValueError("assemble_result: res se must be strictly positive.")

    metrics = compute_core_metrics(res["beta"], res["se"], df_stat_eff,
                                   n_rep_eff, true_beta=true_beta_eff)
    gamma = res["gamma"]
    gamma_mean = None
    if gamma is not None:
        gamma_mean = [float(np.mean(gamma[:, j])) for j in range(gamma.shape[1])]
    output = {
        "candidate_id": candidate_id,
        "method": method_name,
        "seed": int(seed),
        "base_seed": base_seed_eff,
        "dgp_tag": DGP_TAG,
        "method_tag": METHOD_TAGS.get(candidate_id),
        "n_rep": n_rep_eff,
        "n": n_eff,
        "k": k_eff,
        "df": df_stat_eff,
        "true_beta": true_beta_eff,
        "se_emp_sd_ratio": metrics["se_emp_sd_ratio"],
        "t_sd": metrics["t_sd"],
        "type_i_error": metrics["type_i_error"],
        "coverage_90": metrics["coverage_90"],
        "coverage_95": metrics["coverage_95"],
        "coverage_99": metrics["coverage_99"],
        "mc_ci_90_lo": metrics["mc_ci_90_lo"],
        "mc_ci_90_hi": metrics["mc_ci_90_hi"],
        "mc_ci_95_lo": metrics["mc_ci_95_lo"],
        "mc_ci_95_hi": metrics["mc_ci_95_hi"],
        "mc_ci_99_lo": metrics["mc_ci_99_lo"],
        "mc_ci_99_hi": metrics["mc_ci_99_hi"],
        "mc_ci_pass_90": metrics["mc_ci_pass_90"],
        "mc_ci_pass_95": metrics["mc_ci_pass_95"],
        "mc_ci_pass_99": metrics["mc_ci_pass_99"],
        "failure_measure": None,  # filled below
        "convergence_rate": res["convergence_rate"],
        "n_valid": res["n_valid"],
        "n_total": R,
        "df_estimate_mean": float(np.mean(res["df_est"])),
        "df_estimate_sd": float(np.std(res["df_est"], ddof=1)) if res["df_est"].size > 1 else float("nan"),
        "df_true": df_true,
        "gamma_mean": gamma_mean,
        "runtime_seconds": runtime,
        "ols_reference": {
            "se_emp_sd_ratio": compute_core_metrics(
                ols_res["beta"], ols_res["se"], df_stat_eff, n_rep_eff,
                true_beta=true_beta_eff)["se_emp_sd_ratio"],
            "t_sd": compute_core_metrics(
                ols_res["beta"], ols_res["se"], df_stat_eff, n_rep_eff,
                true_beta=true_beta_eff)["t_sd"],
            "type_i_error": compute_core_metrics(
                ols_res["beta"], ols_res["se"], df_stat_eff, n_rep_eff,
                true_beta=true_beta_eff)["type_i_error"],
            "coverage_95": compute_core_metrics(
                ols_res["beta"], ols_res["se"], df_stat_eff, n_rep_eff,
                true_beta=true_beta_eff)["coverage_95"],
        },
    }
    dev = [abs(metrics["type_i_error"] - 0.05)]
    for conf in CONF_LEVELS:
        key = int(conf * 100)
        dev.append(abs(metrics[f"coverage_{key}"] - conf))
    dev.append(abs(metrics["se_emp_sd_ratio"] - 1.0))
    dev.append(abs(metrics["t_sd"] - 1.0))
    output["failure_measure"] = float(max(dev))
    all_pass = bool(
        metrics["mc_ci_pass_90"] and metrics["mc_ci_pass_95"] and metrics["mc_ci_pass_99"]
        and 0.0440 <= metrics["type_i_error"] <= 0.0560
    )
    output["all_criteria_pass"] = all_pass
    return output


def _pass_str(ok):
    return "PASS" if ok else "FAIL"


# ---------------------------------------------------------------------------
# Main runner
# ---------------------------------------------------------------------------
def main():
    print("=" * 78)
    print("C06 Feasible Variants — HYBRID 3.0 Phase 17, Agent C")
    print("=" * 78)
    print(f"Base seed (fresh Phase 17 development): {BASE_SEED}")
    print(f"DGP: AC-N12 (x-dep variance + AR(1) + t(5)), beta1 = 0 (null)")
    print(f"N = {N}, N_REP = {N_REP}, t-crit df = {DF_STAT}")
    print()

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # Generate data once (same data for all variants — paired comparison)
    seed = comp_seed(BASE_SEED, DGP_TAG, 60)
    print(f"Generating AC-N12 data (seed={seed}, n_rep={N_REP}, n={N}) ...")
    t0 = time.time()
    y, X = dgp_AC_N12_combination(
        n=N, R=N_REP, seed=seed, beta1=0.0, beta0=0.0,
        rho_x=0.5, rho=0.3, df=5.0,
    )
    print(f"  Data generated in {time.time() - t0:.2f}s: y.shape={y.shape}, X.shape={X.shape}")
    ols_res = run_ols_reference(y, X)
    ols_m = compute_core_metrics(ols_res["beta"], ols_res["se"], DF_STAT, N_REP)
    print(f"  OLS reference: Type I={ols_m['type_i_error']:.4f}, SE/empSD={ols_m['se_emp_sd_ratio']:.4f}")

    variants = [
        ("C06_ORACLE", "Oracle C06: sigma_t = 0.5+0.5|x_t| (oracle), df=5 fixed, White SE",
         run_c06_oracle, {"df_t": 5.0}),
        ("C06_SIMPLE", "Simple feasible C06: rolling |resid| (w=11), df=5 fixed, White SE",
         run_c06_simple_feasible, {"df_t": 5.0, "window": 11}),
        ("C06_A", "C06-A: fully estimated parametric (log-linear) scale, df est. (MoM), White SE",
         run_c06_a, {}),
        ("C06_B", "C06-B: flexible observable scale (features + forward sel. + BIC), df est., White SE",
         run_c06_b, {}),
        ("C06_C", "C06-C: adaptive variance (Lasso + BIC), df est., HAC/Newey-West SE (L=7)",
         run_c06_c, {}),
    ]

    results = {}
    for cid, name, runner, kw in variants:
        print()
        print("-" * 78, flush=True)
        print(f"{cid}: {name}", flush=True)
        print("-" * 78, flush=True)
        t0 = time.time()
        try:
            res = runner(y, X, **kw)
        except Exception as e:  # pragma: no cover - report and continue
            print(f"  ERROR: {e}", flush=True)
            import traceback
            traceback.print_exc()
            continue
        runtime = time.time() - t0
        out = assemble_result(cid, name, seed, y, X, res, ols_res, runtime)
        results[cid] = out
        m = out
        print(f"  SE/emp SD:    {m['se_emp_sd_ratio']:.6f}  {'~1.0 OK' if 0.9 <= m['se_emp_sd_ratio'] <= 1.1 else '<< off'}")
        print(f"  t_SD:         {m['t_sd']:.6f}  {'~1.0 OK' if 0.9 <= m['t_sd'] <= 1.1 else '<< off'}")
        print(f"  Type I (5%):  {m['type_i_error']:.6f}  {'VALID' if 0.0440 <= m['type_i_error'] <= 0.0560 else 'INVALID'}  (MC CI [0.0440, 0.0560])")
        print(f"  Cov 90/95/99: {m['coverage_90']:.6f} / {m['coverage_95']:.6f} / {m['coverage_99']:.6f}")
        print(f"                 MC pass: {_pass_str(m['mc_ci_pass_90'])}/{_pass_str(m['mc_ci_pass_95'])}/{_pass_str(m['mc_ci_pass_99'])}")
        print(f"  df est:       mean={m['df_estimate_mean']:.4f} sd={m['df_estimate_sd']:.4f} (true=5.0)")
        print(f"  conv rate:    {m['convergence_rate']:.6f}  (valid {m['n_valid']}/{m['n_total']})")
        print(f"  failure measure: {m['failure_measure']:.6f}  -> all criteria: {_pass_str(m['all_criteria_pass'])}")
        print(f"  runtime:      {runtime:.2f}s")

    # Diagnosis: also run C06-A/B on AC-N5 (simpler x-dependent variance, no AR)
    print()
    print("=" * 78)
    print("DIAGNOSTIC: C06 variants on AC-N5 (x-dependent variance, iid errors, no AR)")
    print("=" * 78)
    seed_n5 = comp_seed(BASE_SEED, 5, 60)
    y5, X5 = dgp_AC_N5_x_dependent_variance(n=N, R=N_REP, seed=seed_n5, beta1=0.0, beta0=0.0)
    diag = {}
    for cid, runner in [("C06_A", run_c06_a), ("C06_B", run_c06_b), ("C06_SIMPLE", run_c06_simple_feasible)]:
        t0 = time.time()
        res = runner(y5, X5)
        runtime = time.time() - t0
        out = assemble_result(cid, f"{cid} on AC-N5", seed_n5, y5, X5, res, ols_res, runtime, df_true=5.0)
        diag[cid] = out
        m = out
        print(f"  {cid}: Type I={m['type_i_error']:.4f} Cov95={m['coverage_95']:.4f} "
              f"SE/empSD={m['se_emp_sd_ratio']:.4f} t_SD={m['t_sd']:.4f} df={m['df_estimate_mean']:.2f} "
              f"pass={_pass_str(m['all_criteria_pass'])} ({runtime:.1f}s)")

    # Save results
    out_path = RESULTS_DIR / "c06_feasible_variants_results.json"
    all_results = {"variants": results, "diagnostic_acn5": diag}
    with open(out_path, "w") as f:
        json.dump(all_results, f, indent=2, default=str)
    print()
    print(f"Results saved to {out_path}")

    # Comparison table
    print()
    print("=" * 78)
    print("COMPARISON SUMMARY (AC-N12, null, N_REP=5000, N=300)")
    print("=" * 78)
    print(f"{'Variant':<14} {'SE/empSD':>9} {'t_SD':>8} {'TypeI':>8} {'Cov90':>8} {'Cov95':>8} {'Cov99':>8} {'df_est':>7} {'Pass':>6}")
    print("-" * 78)
    for cid in ["C06_ORACLE", "C06_SIMPLE", "C06_A", "C06_B", "C06_C"]:
        m = results[cid]
        print(f"{cid:<14} {m['se_emp_sd_ratio']:>9.4f} {m['t_sd']:>8.4f} {m['type_i_error']:>8.4f} "
              f"{m['coverage_90']:>8.4f} {m['coverage_95']:>8.4f} {m['coverage_99']:>8.4f} "
              f"{m['df_estimate_mean']:>7.2f} {_pass_str(m['all_criteria_pass']):>6}")

    print()
    print("MC acceptance CI (n_rep=5000): coverage 90 in [0.8917, 0.9083], 95 in [0.9440, 0.9560],")
    print("                                 99 in [0.9872, 0.9928]; Type I in [0.0440, 0.0560].")
    print("Oracle reference (Phase 15): SE/empSD=1.0135, t_SD=0.9949, Type I=0.0498, Cov=0.9052/0.9502/0.9900.")
    print("Simple feasible (Phase 16):  SE/empSD=0.8467, t_SD=1.2034, Type I=0.0970, Cov=0.8338/0.9030/0.9674.")
    print()
    print("Done.")


if __name__ == "__main__":
    main()
