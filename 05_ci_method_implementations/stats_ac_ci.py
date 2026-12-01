"""
stats_ac_ci.py — CI coverage computation extensions for HYBRID 3.0 Phase AC-11.

Staging module for AC-11 CI coverage completion. Implements percentile-bootstrap
confidence intervals for bootstrap / wild-bootstrap / subsampling methods, and
empirical CI coverage computation against Monte Carlo CI of nominal.

These functions are NEW (staging-only). They do NOT modify the original
stats_ac.py or runner_ac.py from the 20261125 workspace.

All methods synthetic-only. No market data.

Key design decisions:
- Bootstrap CIs are centered at the observed OLS estimate (percentile method),
  NOT at zero (which is used for null-imposed hypothesis testing).
- Bootstrap residuals are unrestricted (from the full-sample OLS fit).
- Studentized variants use bootstrap t-statistics.
- Subsampling uses overlapping subsample slope statistics.
- MC CI on coverage: binomial CI around nominal at n_rep replications.

Preregistration v1.1.0-FIXED §12:
  "Empirical CI coverage within MC CI of nominal (90/95/99) on size-valid
  (calibrated) DGPs with constant β₁. Computed for HAC AND bootstrap/
  wild-bootstrap/subsampling. Reported per DGP × method × conf level."
"""

from __future__ import annotations

import math
import numpy as np

try:
    from scipy import stats as _stats
    _HAS_SCIPY = True
except ImportError:  # pragma: no cover
    _HAS_SCIPY = False

# ---------------------------------------------------------------------------
# Numerical safeguards
# ---------------------------------------------------------------------------

def _safe_se_from_var(var_diag, scale):
    """Elementwise numerical safeguard for standard errors."""
    var_diag = np.asarray(var_diag, dtype=float)
    out = np.full(var_diag.shape, np.nan, dtype=float)
    scale = max(1.0, abs(float(scale)))
    threshold = 1e-9 * scale
    flat_in = var_diag.ravel()
    flat_out = out.ravel()
    for i in range(flat_in.size):
        v = flat_in[i]
        if np.isnan(v):
            flat_out[i] = np.nan
        elif v < 0.0:
            if abs(v) <= threshold:
                flat_out[i] = 0.0
            else:
                flat_out[i] = np.nan
        else:
            se = math.sqrt(v)
            if se < 1e-10:
                flat_out[i] = np.nan
            else:
                flat_out[i] = se
    return out


def _ols_slope_and_se(y, X, coef_index=1):
    """OLS slope estimate and SE for a single replication (or vectorized R).

    y : (R, n) or (n,)
    X : (n, k) or (R, n, k)
    Returns beta (R,), se (R,), resid (R, n).
    """
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    if y.ndim == 1:
        y = y[None, :]
    if X.ndim == 2:
        X = np.broadcast_to(X[None, :, :], (y.shape[0],) + X.shape)
    R, n, k = X.shape

    XtX = np.matmul(X.transpose(0, 2, 1), X)
    try:
        XtX_inv = np.linalg.inv(XtX)
    except np.linalg.LinAlgError:
        XtX_inv = np.full((R, k, k), np.nan)
    XtX_inv_Xt = np.matmul(XtX_inv, X.transpose(0, 2, 1))

    beta = np.matmul(XtX_inv_Xt, y[:, :, None]).squeeze(-1)  # (R, k)
    resid = y - np.matmul(X, beta[:, :, None]).squeeze(-1)   # (R, n)

    b = beta[:, coef_index].copy()
    s2 = np.sum(resid ** 2, axis=1) / (n - k)
    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    se = np.sqrt(np.maximum(s2, 1e-12) / np.maximum(x_denom, 1e-12))

    return b, se, resid


# ---------------------------------------------------------------------------
# Percentile CI and coverage helpers
# ---------------------------------------------------------------------------

def _percentile_ci_from_samples(beta_boot, conf_levels=(0.90, 0.95, 0.99)):
    """Compute percentile confidence intervals from bootstrap samples.

    beta_boot : (n_bootstrap, R) array of bootstrap slope estimates.
    Returns dict with lo/hi per conf level, shape (R,).
    """
    beta_boot = np.asarray(beta_boot, dtype=float)
    n_boot, R = beta_boot.shape
    # H-02: explicitly detect NaN/Inf per replication and mark invalid.
    invalid_rep = ~np.all(np.isfinite(beta_boot), axis=0)  # (R,)
    result = {}
    for conf in conf_levels:
        alpha = 1.0 - conf
        lo_q = alpha / 2.0
        hi_q = 1.0 - alpha / 2.0
        lo = np.quantile(beta_boot, lo_q, axis=0)  # (R,)
        hi = np.quantile(beta_boot, hi_q, axis=0)  # (R,)
        lo[invalid_rep] = np.nan
        hi[invalid_rep] = np.nan
        result[f"{int(conf * 100)}%"] = {"lo": lo, "hi": hi}
    return result


def _validate_ci_bounds(ci_lo, ci_hi, true_beta):
    """Return a validity mask for CI bounds.

    A valid CI interval MUST require all of:
      - finite beta (true parameter)
      - finite positive standard error (se > 0, se finite)  [checked upstream]
      - finite lower bound
      - finite upper bound
      - lower bound <= upper bound

    This is applied as a re-validation even when a caller-supplied valid_mask
    is passed, so that upstream defects (e.g. se=+Inf passing a naive
    se > 0 check) cannot silently produce a covering [-Inf, +Inf] interval.
    """
    ci_lo = np.asarray(ci_lo, dtype=float)
    ci_hi = np.asarray(ci_hi, dtype=float)
    if np.isscalar(true_beta):
        true_beta = np.full(ci_lo.shape, true_beta)
    else:
        true_beta = np.asarray(true_beta, dtype=float)

    finite_beta = np.isfinite(true_beta)
    finite_lo = np.isfinite(ci_lo)
    finite_hi = np.isfinite(ci_hi)
    lo_le_hi = ci_lo <= ci_hi

    return finite_beta & finite_lo & finite_hi & lo_le_hi


def _coverage_from_ci(ci_lo, ci_hi, true_beta, valid_mask=None):
    """Compute empirical coverage from CI bounds.

    Tracks valid, invalid, and invalid_fraction explicitly (H-02 / F-10):
    NaN/Inf CI bounds are not silently dropped — they are counted as invalid
    so that the invalid fraction can trigger a stop condition.

    Coverage denominator is TOTAL replications (n_rep), not n_valid. An
    invalid CI (NaN/Inf bounds, lo > hi) does NOT contain the true parameter
    and therefore counts as non-covered (preregistration v1.4.0-AC11 §8:
    coverage = P(CI contains true beta1)). Excluding invalid replications
    from the denominator would inflate coverage and convert a true FAIL into
    a spurious PASS (DEFECT-006).

    Re-validation: even when a caller-supplied valid_mask is passed, this
    function independently re-checks finite beta, finite lo/hi, and lo<=hi
    so that upstream defects cannot produce a covering interval from
    non-finite bounds.
    """
    ci_lo = np.asarray(ci_lo, dtype=float)
    ci_hi = np.asarray(ci_hi, dtype=float)
    if np.isscalar(true_beta):
        true_beta = np.full(ci_lo.shape, true_beta)
    else:
        true_beta = np.asarray(true_beta, dtype=float)

    # Re-validate bounds independently of caller-supplied mask.
    bounds_valid = _validate_ci_bounds(ci_lo, ci_hi, true_beta)

    if valid_mask is None:
        valid_mask = bounds_valid
    else:
        valid_mask = np.asarray(valid_mask, dtype=bool) & bounds_valid

    invalid_mask = ~valid_mask
    covered = valid_mask & (ci_lo <= true_beta) & (true_beta <= ci_hi)
    n_valid = int(valid_mask.sum())
    n_invalid = int(invalid_mask.sum())
    total = int(valid_mask.size)
    invalid_fraction = float(n_invalid / total) if total > 0 else 0.0

    # Coverage = covered / TOTAL (invalid counted as non-covered).
    coverage = float(covered.sum() / total) if total > 0 else float("nan")

    return {
        "covered": int(covered.sum()),
        "valid": n_valid,
        "invalid": n_invalid,
        "invalid_fraction": invalid_fraction,
        "total": total,
        "coverage": coverage,
    }


def _mc_ci_coverage(nominal, n_rep, confidence=0.95):
    """Monte Carlo CI around nominal coverage rate.

    Uses the preregistration-fixed n_rep=10,000 as the denominator
    (preregistration v1.3.0-AC11 §2 elements 11-12), NOT the effective
    number of valid replications (n_valid). Using n_valid would widen the
    acceptance band whenever any replication is invalid, deviating from the
    preregistered fixed band and making it easier to spuriously PASS
    (DEFECT-005).
    """
    se = math.sqrt(nominal * (1.0 - nominal) / max(n_rep, 1))
    z = 1.96  # 95% MC CI
    return nominal - z * se, nominal + z * se, se


def _coverage_pass(coverage, nominal, n_rep):
    """Check if empirical coverage is within MC CI of nominal.

    Single contract (all callers): returns a 3-tuple
    (pass_mc: bool, mc_lo: float, mc_hi: float).

    n_rep is the preregistration-fixed number of replications (10,000),
    NOT the effective number of valid replications (n_valid). The MC CI
    reflects the fixed preregistered band (DEFECT-005).
    """
    mc_lo, mc_hi, _ = _mc_ci_coverage(nominal, n_rep)
    return bool(mc_lo <= coverage <= mc_hi), float(mc_lo), float(mc_hi)


# ---------------------------------------------------------------------------
# Exact (Clopper–Pearson) binomial confidence interval — Diagnostic-only
# ---------------------------------------------------------------------------

def clopper_pearson_interval(x: int, n: int, confidence: float = 0.95):
    """Exact (Clopper–Pearson) two-sided confidence interval for a binomial proportion.

    Computes the exact binomial (Clopper–Pearson) CI for p = x / n using the
    beta-distribution quantile relationship:

        lower = Beta(alpha/2; x, n - x + 1)   (0 if x == 0)
        upper = Beta(1 - alpha/2; x + 1, n - x) (1 if x == n)

    where alpha = 1 - confidence. This is exact (no normal approximation) and
    is appropriate for per-cell coverage proportions in diagnostic-only mode.

    Parameters
    ----------
    x : int
        Number of successes (covered replications).
    n : int
        Total number of trials (total replications).
    confidence : float
        Confidence level for the interval. Must be in (0, 1).
        The AC-11 diagnostic mode fixes this at 0.95 (95%).

    Returns
    -------
    (lo, hi) : tuple[float, float]
        Exact Clopper–Pearson confidence interval bounds for p = x / n.

    Raises
    ------
    ValueError
        If x or n are invalid, or confidence is not in (0, 1).
    """
    if not isinstance(x, (int, np.integer)) or not isinstance(n, (int, np.integer)):
        raise ValueError("clopper_pearson_interval: x and n must be integers")
    if x < 0 or n <= 0 or x > n:
        raise ValueError(
            f"clopper_pearson_interval: invalid x={x}, n={n} (require 0 <= x <= n, n > 0)")
    if not (0.0 < float(confidence) < 1.0):
        raise ValueError(
            f"clopper_pearson_interval: confidence must be in (0, 1), got {confidence!r}")

    alpha = 1.0 - float(confidence)

    if x == 0:
        lo = 0.0
    else:
        lo = float(_stats.beta.ppf(alpha / 2.0, x, n - x + 1))
    if x == n:
        hi = 1.0
    else:
        hi = float(_stats.beta.ppf(1.0 - alpha / 2.0, x + 1, n - x))

    # Guard against tiny floating-point excursions outside [0, 1].
    lo = max(0.0, min(1.0, lo))
    hi = max(0.0, min(1.0, hi))
    return lo, hi


def mc_band_screening_flag(coverage: float, nominal: float, n_rep: int):
    """Monte-Carlo in-band / out-of-band screening flag (diagnostic only).

    Returns (in_band: bool, mc_lo: float, mc_hi: float). The band is the
    fixed preregistration MC CI around nominal at n_rep replications
    (DEFECT-005: fixed n_rep, not n_valid). Under Variant A (diagnostic-only)
    this is a screening flag ONLY — never a PASS, never an equivalence claim,
    never a validity statement.
    """
    mc_lo, mc_hi, _ = _mc_ci_coverage(nominal, n_rep)
    in_band = bool(mc_lo <= coverage <= mc_hi)
    return in_band, float(mc_lo), float(mc_hi)


# ---------------------------------------------------------------------------
# Core bootstrap slope computation helper
# ---------------------------------------------------------------------------

def _bootstrap_slope_from_residuals(b_obs, x_c, x_denom_safe, boot_resid_c):
    """Compute bootstrap slope from resampled residuals.

    beta_b = b_obs + sum(x_c * residuals*) / sum(x_c^2)
    This avoids computing X @ beta_obs explicitly.

    b_obs : (R,) observed slope
    x_c : (R, n) demeaned regressor
    x_denom_safe : (R,) sum of x_c^2
    boot_resid_c : (b_count, R, n) bootstrap residuals (centered)
    Returns beta_b : (b_count, R)
    """
    num = np.sum(x_c[None, :, :] * boot_resid_c, axis=2)  # (b_count, R)
    with np.errstate(all="ignore"):
        beta_b = b_obs[None, :] + num / x_denom_safe[None, :]  # (b_count, R)
    return beta_b


# ---------------------------------------------------------------------------
# 1. Block bootstrap percentile CI
# ---------------------------------------------------------------------------

def block_bootstrap_ci_samples(y, X, coef_index=1, n_bootstrap=2000,
                               block_len=None, seed=42,
                               batch_size=100):
    """Block bootstrap percentile CI samples for regression slope.

    Resamples overlapping blocks of UNRESTRICTED OLS residuals, centers
    bootstrap samples at the observed OLS estimate beta_obs, and returns
    bootstrap slope estimates for percentile CI construction.

    Uses beta_b = b_obs + sum(x_c * resid*) / sum(x_c^2) to avoid
    computing X @ beta_obs explicitly.
    """
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    if y.ndim == 1:
        y = y[None, :]
    if X.ndim == 2:
        X = np.broadcast_to(X[None, :, :], (y.shape[0],) + X.shape)
    R, n, k = X.shape
    if y.shape[1] != n:
        raise ValueError("y and X length mismatch")
    if not (0 <= coef_index < k):
        raise ValueError("coef_index out of range")
    if block_len is None:
        block_len = 11  # preregistration v1.3.0-AC11 §2 element 9: block_len=11
    if not (1 <= block_len <= n):
        raise ValueError("block_len must be in [1, n]")

    b_obs, se_obs, resid = _ols_slope_and_se(y, X, coef_index=coef_index)
    resid_c = resid - resid.mean(axis=1, keepdims=True)

    n_blocks = n - block_len + 1
    offsets = np.arange(block_len)[None, None, :]
    n_reps_blocks = int(np.ceil(n / block_len))

    rng = np.random.default_rng(seed)

    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    x_denom_safe = np.where(x_denom > 0, x_denom, np.nan)

    beta_boot = np.empty((n_bootstrap, R), dtype=float)

    for b_start in range(0, n_bootstrap, batch_size):
        b_count = min(batch_size, n_bootstrap - b_start)
        starts = rng.integers(0, n_blocks, size=(b_count, R, n_reps_blocks))
        idx = (starts[:, :, :, None] + offsets[None, :, :, :]).reshape(b_count, R, -1)[:, :, :n]
        idx = np.minimum(idx, n - 1)
        boot_resid = np.take_along_axis(resid_c[None, :, :], idx, axis=2)
        boot_resid_c = boot_resid - boot_resid.mean(axis=2, keepdims=True)

        beta_b = _bootstrap_slope_from_residuals(b_obs, x_c, x_denom_safe, boot_resid_c)

        beta_boot[b_start:b_start + b_count, :] = beta_b
        del starts, idx, boot_resid, boot_resid_c, beta_b

    return {
        "beta_boot": beta_boot,
        "beta_obs": b_obs,
        "se_obs": se_obs,
        "block_len": block_len,
        "n_bootstrap": n_bootstrap,
        "n": n, "k": k,
        "method": "block_bootstrap_ci",
    }


# ---------------------------------------------------------------------------
# 2. Stationary bootstrap percentile CI
# ---------------------------------------------------------------------------

def stationary_bootstrap_ci_samples(y, X, coef_index=1, n_bootstrap=2000,
                                    p=None, seed=42, batch_size=100):
    """Stationary bootstrap percentile CI samples for regression slope."""
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    if y.ndim == 1:
        y = y[None, :]
    if X.ndim == 2:
        X = np.broadcast_to(X[None, :, :], (y.shape[0],) + X.shape)
    R, n, k = X.shape
    if y.shape[1] != n:
        raise ValueError("y and X length mismatch")
    if p is None:
        p = 1.0 / 11.0  # preregistration v1.3.0-AC11 §2 element 9: p = 1/block_len = 1/11
    if not (0 < p <= 1):
        raise ValueError("p must be in (0, 1]")
    if not (0 <= coef_index < k):
        raise ValueError("coef_index out of range")

    b_obs, se_obs, resid = _ols_slope_and_se(y, X, coef_index=coef_index)
    resid_c = resid - resid.mean(axis=1, keepdims=True)

    rng = np.random.default_rng(seed)

    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    x_denom_safe = np.where(x_denom > 0, x_denom, np.nan)

    beta_boot = np.empty((n_bootstrap, R), dtype=float)

    for b_start in range(0, n_bootstrap, batch_size):
        b_count = min(batch_size, n_bootstrap - b_start)
        starts = rng.integers(0, n, size=(b_count, R, n))
        is_new_block = rng.random((b_count, R, n)) < p
        is_new_block[:, :, 0] = True

        idx = np.empty((b_count, R, n), dtype=int)
        idx[:, :, 0] = starts[:, :, 0]
        for t in range(1, n):
            prev_idx = idx[:, :, t - 1]
            next_idx = (prev_idx + 1) % n
            new_start = starts[:, :, t]
            idx[:, :, t] = np.where(is_new_block[:, :, t], new_start, next_idx)

        boot_resid = np.take_along_axis(resid_c[None, :, :], idx, axis=2)
        boot_resid_c = boot_resid - boot_resid.mean(axis=2, keepdims=True)

        beta_b = _bootstrap_slope_from_residuals(b_obs, x_c, x_denom_safe, boot_resid_c)

        beta_boot[b_start:b_start + b_count, :] = beta_b
        del starts, is_new_block, idx, boot_resid, boot_resid_c, beta_b

    return {
        "beta_boot": beta_boot,
        "beta_obs": b_obs,
        "se_obs": se_obs,
        "p": p,
        "n_bootstrap": n_bootstrap,
        "n": n, "k": k,
        "method": "stationary_bootstrap_ci",
    }


# ---------------------------------------------------------------------------
# 3. Wild bootstrap percentile CI (Rademacher / Mammen)
# ---------------------------------------------------------------------------

def wild_bootstrap_ci_samples(y, X, coef_index=1, n_bootstrap=2000,
                              seed=42, distribution="rademacher",
                              batch_size=100):
    """Wild bootstrap percentile CI samples for regression slope."""
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    if y.ndim == 1:
        y = y[None, :]
    if X.ndim == 2:
        X = np.broadcast_to(X[None, :, :], (y.shape[0],) + X.shape)
    R, n, k = X.shape
    if y.shape[1] != n:
        raise ValueError("y and X length mismatch")
    if not (0 <= coef_index < k):
        raise ValueError("coef_index out of range")
    if distribution not in ("rademacher", "mammen"):
        raise ValueError("distribution must be 'rademacher' or 'mammen'")

    b_obs, se_obs, resid = _ols_slope_and_se(y, X, coef_index=coef_index)
    resid_c = resid - resid.mean(axis=1, keepdims=True)

    rng = np.random.default_rng(seed)

    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    x_denom_safe = np.where(x_denom > 0, x_denom, np.nan)

    sqrt5 = np.sqrt(5.0)
    v1 = (1.0 - sqrt5) / 2.0
    v2 = (1.0 + sqrt5) / 2.0
    p1 = (sqrt5 + 1.0) / (2.0 * sqrt5)

    beta_boot = np.empty((n_bootstrap, R), dtype=float)

    for b_start in range(0, n_bootstrap, batch_size):
        b_count = min(batch_size, n_bootstrap - b_start)
        if distribution == "rademacher":
            v = rng.choice(np.array([-1.0, 1.0]), size=(b_count, R, n))
        else:
            u = rng.random((b_count, R, n))
            v = np.where(u < p1, v1, v2)

        boot_resid_c = resid_c[None, :, :] * v
        boot_resid_c = boot_resid_c - boot_resid_c.mean(axis=2, keepdims=True)

        beta_b = _bootstrap_slope_from_residuals(b_obs, x_c, x_denom_safe, boot_resid_c)

        beta_boot[b_start:b_start + b_count, :] = beta_b
        del v, boot_resid_c, beta_b

    return {
        "beta_boot": beta_boot,
        "beta_obs": b_obs,
        "se_obs": se_obs,
        "distribution": distribution,
        "n_bootstrap": n_bootstrap,
        "n": n, "k": k,
        "method": "wild_bootstrap_ci",
    }


# ---------------------------------------------------------------------------
# 4. Dependent wild bootstrap percentile CI (serial-dependence robust)
# ---------------------------------------------------------------------------

def dependent_wild_bootstrap_ci_samples(y, X, coef_index=1, n_bootstrap=2000,
                                         seed=42, distribution="rademacher",
                                         ar_coeff=None, batch_size=100):
    """Dependent wild bootstrap percentile CI samples for regression slope."""
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    if y.ndim == 1:
        y = y[None, :]
    if X.ndim == 2:
        X = np.broadcast_to(X[None, :, :], (y.shape[0],) + X.shape)
    R, n, k = X.shape
    if y.shape[1] != n:
        raise ValueError("y and X length mismatch")
    if not (0 <= coef_index < k):
        raise ValueError("coef_index out of range")
    if distribution not in ("rademacher", "mammen"):
        raise ValueError("distribution must be 'rademacher' or 'mammen'")

    b_obs, se_obs, resid = _ols_slope_and_se(y, X, coef_index=coef_index)
    resid_c = resid - resid.mean(axis=1, keepdims=True)

    # H-03 fix: estimate AR(1) rho PER REPLICATION (not pooled across replications).
    if ar_coeff is None:
        rho_est = np.empty(R, dtype=float)
        for r in range(R):
            r_lag1 = resid_c[r, 1:]
            r_lag0 = resid_c[r, :-1]
            denom = float(np.sum(r_lag0 * r_lag0))
            rho_r = float(np.sum(r_lag1 * r_lag0) / denom) if denom > 1e-12 else 0.0
            rho_est[r] = max(-0.95, min(0.95, rho_r))
    else:
        rho_est = np.full(R, max(-0.95, min(0.95, float(ar_coeff))), dtype=float)

    # Per-replication innovation scale sigma_w = sqrt(1 - rho^2).
    sigma_w = np.sqrt(np.maximum(1e-12, 1.0 - rho_est ** 2))  # shape (R,)

    rng = np.random.default_rng(seed)

    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    x_denom_safe = np.where(x_denom > 0, x_denom, np.nan)

    sqrt5 = np.sqrt(5.0)
    v1 = (1.0 - sqrt5) / 2.0
    v2 = (1.0 + sqrt5) / 2.0
    p1 = (sqrt5 + 1.0) / (2.0 * sqrt5)

    beta_boot = np.empty((n_bootstrap, R), dtype=float)

    for b_start in range(0, n_bootstrap, batch_size):
        b_count = min(batch_size, n_bootstrap - b_start)
        if distribution == "rademacher":
            innov = rng.choice(np.array([-1.0, 1.0]), size=(b_count, R, n))
        else:
            u = rng.random((b_count, R, n))
            innov = np.where(u < p1, v1, v2)

        v = np.empty((b_count, R, n), dtype=float)
        v[:, :, 0] = innov[:, :, 0]
        for t in range(1, n):
            # H-03: per-replication rho and sigma_w.
            v[:, :, t] = (rho_est[None, :] * v[:, :, t - 1]
                          + sigma_w[None, :] * innov[:, :, t])

        # H-05 fix: RMS normalization PER REPLICATION, not over the whole batch.
        v = v / np.sqrt(np.maximum(1e-12, np.mean(v ** 2, axis=(0, 2), keepdims=True)))

        boot_resid_c = resid_c[None, :, :] * v
        boot_resid_c = boot_resid_c - boot_resid_c.mean(axis=2, keepdims=True)

        beta_b = _bootstrap_slope_from_residuals(b_obs, x_c, x_denom_safe, boot_resid_c)

        beta_boot[b_start:b_start + b_count, :] = beta_b
        del v, innov, boot_resid_c, beta_b

    return {
        "beta_boot": beta_boot,
        "beta_obs": b_obs,
        "se_obs": se_obs,
        "distribution": distribution,
        "ar_coeff": rho_est,           # now per-replication array (R,)
        "sigma_w": sigma_w,            # now per-replication array (R,)
        "n_bootstrap": n_bootstrap,
        "n": n, "k": k,
        "method": "dependent_wild_bootstrap_ci",
    }


# ---------------------------------------------------------------------------
# 4b. Studentized dependent wild bootstrap percentile CI — REMOVED (DEFECT-002)
#
# The v1 implementation computed t_b = beta_b / se_b (centered at 0, H0: beta=0)
# instead of the required bootstrap-t pivot t_b* = (beta_b - beta_obs) / se_b.
# It is dead code (runners use dependent_wild_bootstrap_studentized_ci_samples_v2
# with correct centering per preregistration v1.3.0-AC11 §3.1).
# The incorrect function has been removed to prevent accidental invocation.
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# 4c. Block wild bootstrap percentile CI (serial + heteroskedasticity)
# ---------------------------------------------------------------------------

def block_wild_bootstrap_ci_samples(y, X, coef_index=1, n_bootstrap=2000,
                                     block_len=None, seed=42,
                                     distribution="rademacher",
                                     batch_size=100):
    """Block wild bootstrap percentile CI samples."""
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    if y.ndim == 1:
        y = y[None, :]
    if X.ndim == 2:
        X = np.broadcast_to(X[None, :, :], (y.shape[0],) + X.shape)
    R, n, k = X.shape
    if y.shape[1] != n:
        raise ValueError("y and X length mismatch")
    if not (0 <= coef_index < k):
        raise ValueError("coef_index out of range")
    if distribution not in ("rademacher", "mammen"):
        raise ValueError("distribution must be 'rademacher' or 'mammen'")
    if block_len is None:
        block_len = 11  # preregistration v1.3.0-AC11 §2 element 9: block_len=11
    if not (1 <= block_len <= n):
        raise ValueError("block_len must be in [1, n]")

    b_obs, se_obs, resid = _ols_slope_and_se(y, X, coef_index=coef_index)
    resid_c = resid - resid.mean(axis=1, keepdims=True)

    n_blocks = n - block_len + 1
    offsets = np.arange(block_len)[None, None, :]
    n_reps_blocks = int(np.ceil(n / block_len))

    rng = np.random.default_rng(seed)

    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    x_denom_safe = np.where(x_denom > 0, x_denom, np.nan)

    sqrt5 = np.sqrt(5.0)
    v1 = (1.0 - sqrt5) / 2.0
    v2 = (1.0 + sqrt5) / 2.0
    p1 = (sqrt5 + 1.0) / (2.0 * sqrt5)

    beta_boot = np.empty((n_bootstrap, R), dtype=float)

    for b_start in range(0, n_bootstrap, batch_size):
        b_count = min(batch_size, n_bootstrap - b_start)
        starts = rng.integers(0, n_blocks, size=(b_count, R, n_reps_blocks))
        idx = (starts[:, :, :, None] + offsets[None, :, :, :]).reshape(b_count, R, -1)[:, :, :n]
        idx = np.minimum(idx, n - 1)
        boot_resid = np.take_along_axis(resid_c[None, :, :], idx, axis=2)
        boot_resid_c = boot_resid - boot_resid.mean(axis=2, keepdims=True)

        if distribution == "rademacher":
            v = rng.choice(np.array([-1.0, 1.0]), size=(b_count, R, n))
        else:
            u = rng.random((b_count, R, n))
            v = np.where(u < p1, v1, v2)

        boot_resid_c = boot_resid_c * v

        beta_b = _bootstrap_slope_from_residuals(b_obs, x_c, x_denom_safe, boot_resid_c)

        beta_boot[b_start:b_start + b_count, :] = beta_b
        del starts, idx, boot_resid, boot_resid_c, v, beta_b

    return {
        "beta_boot": beta_boot,
        "beta_obs": b_obs,
        "se_obs": se_obs,
        "block_len": block_len,
        "distribution": distribution,
        "n_bootstrap": n_bootstrap,
        "n": n, "k": k,
        "method": "block_wild_bootstrap_ci",
    }


# ---------------------------------------------------------------------------
# 5. Subsampling percentile CI — legacy non-studentized REMOVED (DEFECT-003)
#
# The legacy subsampling_ci_samples computed obs_stat = b_obs / se_obs and
# t_sub = beta_sub / se_sub, i.e. statistics centered at 0 instead of at the
# full-sample estimate beta_obs. The required studentized pivot is
# t_sub = (beta_sub - beta_obs) / se_sub (preregistration v1.3.0-AC11 §3.1).
# The correct implementation is subsampling_studentized_ci_samples (v2, below),
# which the runners call. The legacy function has been removed to prevent
# accidental invocation.
#
# The default block_len for subsampling is b = floor(n^(1/3)) = 6 for n=300
# per preregistration v1.3.0-AC11 §2 element 8.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# 6. HAC percentile CI (analytical, for comparison/verification)
# ---------------------------------------------------------------------------

def hac_ci_from_stats(beta, se, conf_levels=(0.90, 0.95, 0.99), df=None,
                      use_t=True):
    """Compute HAC-based confidence intervals (analytical).

    A valid CI interval requires:
      - finite beta
      - finite positive standard error (se > 0 AND se finite)
      - finite lower bound
      - finite upper bound
      - lower bound <= upper bound

    This replaces the naive (~np.isnan(se)) & (se > 0) check which allowed
    se=+Inf to pass, producing [-Inf, +Inf] intervals that would be counted
    as covering the true parameter.
    """
    beta = np.asarray(beta, dtype=float)
    se = np.asarray(se, dtype=float)
    result = {}
    for conf in conf_levels:
        if use_t and df is not None and _HAS_SCIPY:
            crit = float(_stats.t.ppf(1.0 - (1.0 - conf) / 2.0, df=df))
        else:
            crit = float(_stats.norm.ppf(1.0 - (1.0 - conf) / 2.0)) if _HAS_SCIPY else \
                {0.90: 1.645, 0.95: 1.96, 0.99: 2.576}.get(conf, 1.96)
        # Finite beta, finite positive se (se=+Inf is NOT valid).
        base_valid = np.isfinite(beta) & np.isfinite(se) & (se > 0)
        lo = np.full(beta.shape, np.nan)
        hi = np.full(beta.shape, np.nan)
        lo[base_valid] = beta[base_valid] - crit * se[base_valid]
        hi[base_valid] = beta[base_valid] + crit * se[base_valid]
        # Re-validate: finite bounds and lo<=hi (catches overflow from
        # beta ± crit*se even when se is finite but extreme).
        valid = _validate_ci_bounds(lo, hi, beta) & base_valid
        result[f"{int(conf * 100)}%"] = {"lo": lo, "hi": hi, "crit": crit, "valid": valid}
    return result


# ---------------------------------------------------------------------------
# 7. Studentized bootstrap-t CI helpers (v1.1.1-AC11)
#
# Bootstrap-t CI: [beta_obs - q_{1-alpha/2}(t*) * se_obs,
#                  beta_obs - q_{alpha/2}(t*) * se_obs]
# where t* = (beta_boot - beta_obs) / se_boot are studentized bootstrap
# t-statistics.  Asymptotically correct under heteroskedasticity and (with
# block/dependent-wild variants) under serial dependence.
# ---------------------------------------------------------------------------

def _compute_studentized_t_stats(beta_boot, resid_boot_c, x_c, x_denom_safe,
                                 b_obs, n, k):
    """Compute studentized bootstrap t-statistics (memory-efficient).

    Computes s2_b = sum((resid* - (beta_b - beta_obs)*x_c)^2) / (n-k)
    without materializing the full (B, R, n) residual array, using:
      sum((r - d*x)^2) = sum(r^2) - 2*d*sum(r*x) + d^2*sum(x^2)

    beta_boot     : (B, R) bootstrap slope estimates
    resid_boot_c  : (B, R, n) bootstrap residuals (centered, from bootstrap fit)
    x_c           : (R, n) demeaned regressor
    x_denom_safe  : (R,) sum of x_c^2
    b_obs         : (R,) observed OLS slope
    n, k          : sample size, number of regressors
    Returns t_boot : (B, R) where t_b = (beta_b - beta_obs) / se_b
    """
    B, R = beta_boot.shape
    beta_diff = beta_boot - b_obs[None, :]  # (B, R)

    # sum(resid^2) over axis 2: (B, R)
    sum_r2 = np.sum(resid_boot_c ** 2, axis=2)
    # sum(resid * x_c) over axis 2: (B, R)
    sum_rx = np.sum(resid_boot_c * x_c[None, :, :], axis=2)
    # sum(x_c^2) over axis 2: (R,)
    sum_x2 = np.sum(x_c * x_c, axis=1)

    # s2_b = [sum_r2 - 2*beta_diff*sum_rx + beta_diff^2*sum_x2] / (n-k)
    # All terms: (B, R)
    s2_b = (sum_r2 - 2.0 * beta_diff * sum_rx
            + beta_diff ** 2 * sum_x2[None, :]) / (n - k)
    s2_b = np.maximum(s2_b, 1e-12)
    se_b = np.sqrt(s2_b / np.maximum(x_denom_safe[None, :], 1e-12))  # (B, R)

    with np.errstate(all="ignore"):
        t_boot = (beta_boot - b_obs[None, :]) / np.where(se_b > 0, se_b, np.nan)
    return t_boot


def bootstrap_t_ci_from_t_samples(t_boot, beta_obs, se_obs,
                                  conf_levels=(0.90, 0.95, 0.99)):
    """Compute bootstrap-t (studentized) CI from t-statistic samples.

    t_boot : (B, R) bootstrap t-statistics t_b = (beta_b - beta_obs) / se_b
    beta_obs : (R,) observed OLS slope
    se_obs   : (R,) observed OLS standard error
    Returns dict with lo/hi per conf level, shape (R,).
    """
    t_boot = np.asarray(t_boot, dtype=float)
    beta_obs = np.asarray(beta_obs, dtype=float)
    se_obs = np.asarray(se_obs, dtype=float)
    B, R = t_boot.shape
    # H-02: explicitly detect NaN/Inf per replication and mark invalid.
    # A replication is invalid if ANY bootstrap t-statistic is NaN or Inf.
    invalid_rep = ~np.all(np.isfinite(t_boot), axis=0)  # (R,)
    result = {}
    for conf in conf_levels:
        alpha = 1.0 - conf
        lo_q = alpha / 2.0
        hi_q = 1.0 - alpha / 2.0
        t_lo = np.quantile(t_boot, lo_q, axis=0)  # (R,)
        t_hi = np.quantile(t_boot, hi_q, axis=0)  # (R,)
        # CI: [beta_obs - t_hi * se_obs, beta_obs - t_lo * se_obs]
        lo = beta_obs - t_hi * se_obs
        hi = beta_obs - t_lo * se_obs
        # Invalidate CIs for replications with NaN/Inf t-statistics.
        lo[invalid_rep] = np.nan
        hi[invalid_rep] = np.nan
        result[f"{int(conf * 100)}%"] = {"lo": lo, "hi": hi}
    return result


def basic_bootstrap_ci_from_samples(beta_boot, beta_obs,
                                    conf_levels=(0.90, 0.95, 0.99)):
    """Compute basic bootstrap CI from bootstrap slope samples.

    Basic CI: [2 * beta_obs - q_{1-alpha/2}(beta_boot),
               2 * beta_obs - q_{alpha/2}(beta_boot)]
    """
    beta_boot = np.asarray(beta_boot, dtype=float)
    beta_obs = np.asarray(beta_obs, dtype=float)
    result = {}
    # H-02: explicitly detect NaN/Inf per replication.
    invalid_rep = ~np.all(np.isfinite(beta_boot), axis=0)
    for conf in conf_levels:
        alpha = 1.0 - conf
        lo_q = alpha / 2.0
        hi_q = 1.0 - alpha / 2.0
        q_lo = np.quantile(beta_boot, lo_q, axis=0)  # (R,)
        q_hi = np.quantile(beta_boot, hi_q, axis=0)  # (R,)
        lo = 2.0 * beta_obs - q_hi
        hi = 2.0 * beta_obs - q_lo
        lo[invalid_rep] = np.nan
        hi[invalid_rep] = np.nan
        result[f"{int(conf * 100)}%"] = {"lo": lo, "hi": hi}
    return result


# ---------------------------------------------------------------------------
# 7a. Studentized block bootstrap CI samples
# ---------------------------------------------------------------------------

def block_bootstrap_studentized_ci_samples(y, X, coef_index=1, n_bootstrap=2000,
                                           block_len=None, seed=42,
                                           batch_size=100):
    """Block bootstrap studentized CI samples for regression slope.

    Resamples overlapping blocks of UNRESTRICTED OLS residuals, centers
    bootstrap samples at the observed OLS estimate beta_obs, and returns
    both beta_boot and t_boot for bootstrap-t CI construction.
    """
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    if y.ndim == 1:
        y = y[None, :]
    if X.ndim == 2:
        X = np.broadcast_to(X[None, :, :], (y.shape[0],) + X.shape)
    R, n, k = X.shape
    if y.shape[1] != n:
        raise ValueError("y and X length mismatch")
    if not (0 <= coef_index < k):
        raise ValueError("coef_index out of range")
    if block_len is None:
        block_len = 11  # preregistration v1.3.0-AC11 §2 element 9: block_len=11
    if not (1 <= block_len <= n):
        raise ValueError("block_len must be in [1, n]")

    b_obs, se_obs, resid = _ols_slope_and_se(y, X, coef_index=coef_index)
    resid_c = resid - resid.mean(axis=1, keepdims=True)

    n_blocks = n - block_len + 1
    offsets = np.arange(block_len)[None, None, :]
    n_reps_blocks = int(np.ceil(n / block_len))

    rng = np.random.default_rng(seed)

    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    x_denom_safe = np.where(x_denom > 0, x_denom, np.nan)

    beta_boot = np.empty((n_bootstrap, R), dtype=float)
    t_boot = np.empty((n_bootstrap, R), dtype=float)

    for b_start in range(0, n_bootstrap, batch_size):
        b_count = min(batch_size, n_bootstrap - b_start)
        starts = rng.integers(0, n_blocks, size=(b_count, R, n_reps_blocks))
        idx = (starts[:, :, :, None] + offsets[None, :, :, :]).reshape(b_count, R, -1)[:, :, :n]
        idx = np.minimum(idx, n - 1)
        boot_resid = np.take_along_axis(resid_c[None, :, :], idx, axis=2)
        boot_resid_c = boot_resid - boot_resid.mean(axis=2, keepdims=True)

        beta_b = _bootstrap_slope_from_residuals(b_obs, x_c, x_denom_safe, boot_resid_c)

        # Studentized t-statistics for this batch
        t_b = _compute_studentized_t_stats(beta_b, boot_resid_c, x_c, x_denom_safe,
                                           b_obs, n, k)

        beta_boot[b_start:b_start + b_count, :] = beta_b
        t_boot[b_start:b_start + b_count, :] = t_b
        del starts, idx, boot_resid, boot_resid_c, beta_b, t_b

    return {
        "beta_boot": beta_boot,
        "t_boot": t_boot,
        "beta_obs": b_obs,
        "se_obs": se_obs,
        "block_len": block_len,
        "n_bootstrap": n_bootstrap,
        "n": n, "k": k,
        "method": "block_bootstrap_studentized_ci",
        "studentized": True,
    }


# ---------------------------------------------------------------------------
# 7b. Studentized stationary bootstrap CI samples
# ---------------------------------------------------------------------------

def stationary_bootstrap_studentized_ci_samples(y, X, coef_index=1, n_bootstrap=2000,
                                                p=None, seed=42, batch_size=100):
    """Stationary bootstrap studentized CI samples for regression slope."""
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    if y.ndim == 1:
        y = y[None, :]
    if X.ndim == 2:
        X = np.broadcast_to(X[None, :, :], (y.shape[0],) + X.shape)
    R, n, k = X.shape
    if y.shape[1] != n:
        raise ValueError("y and X length mismatch")
    if p is None:
        p = 1.0 / 11.0  # preregistration v1.3.0-AC11 §2 element 9: p = 1/11
    if not (0 < p <= 1):
        raise ValueError("p must be in (0, 1]")
    if not (0 <= coef_index < k):
        raise ValueError("coef_index out of range")

    b_obs, se_obs, resid = _ols_slope_and_se(y, X, coef_index=coef_index)
    resid_c = resid - resid.mean(axis=1, keepdims=True)

    rng = np.random.default_rng(seed)

    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    x_denom_safe = np.where(x_denom > 0, x_denom, np.nan)

    beta_boot = np.empty((n_bootstrap, R), dtype=float)
    t_boot = np.empty((n_bootstrap, R), dtype=float)

    for b_start in range(0, n_bootstrap, batch_size):
        b_count = min(batch_size, n_bootstrap - b_start)
        starts = rng.integers(0, n, size=(b_count, R, n))
        is_new_block = rng.random((b_count, R, n)) < p
        is_new_block[:, :, 0] = True

        idx = np.empty((b_count, R, n), dtype=int)
        idx[:, :, 0] = starts[:, :, 0]
        for t in range(1, n):
            prev_idx = idx[:, :, t - 1]
            next_idx = (prev_idx + 1) % n
            new_start = starts[:, :, t]
            idx[:, :, t] = np.where(is_new_block[:, :, t], new_start, next_idx)

        boot_resid = np.take_along_axis(resid_c[None, :, :], idx, axis=2)
        boot_resid_c = boot_resid - boot_resid.mean(axis=2, keepdims=True)

        beta_b = _bootstrap_slope_from_residuals(b_obs, x_c, x_denom_safe, boot_resid_c)
        t_b = _compute_studentized_t_stats(beta_b, boot_resid_c, x_c, x_denom_safe,
                                           b_obs, n, k)

        beta_boot[b_start:b_start + b_count, :] = beta_b
        t_boot[b_start:b_start + b_count, :] = t_b
        del starts, is_new_block, idx, boot_resid, boot_resid_c, beta_b, t_b

    return {
        "beta_boot": beta_boot,
        "t_boot": t_boot,
        "beta_obs": b_obs,
        "se_obs": se_obs,
        "p": p,
        "n_bootstrap": n_bootstrap,
        "n": n, "k": k,
        "method": "stationary_bootstrap_studentized_ci",
        "studentized": True,
    }


# ---------------------------------------------------------------------------
# 7c. Studentized wild bootstrap CI samples (Rademacher / Mammen)
# ---------------------------------------------------------------------------

def wild_bootstrap_studentized_ci_samples(y, X, coef_index=1, n_bootstrap=2000,
                                          seed=42, distribution="rademacher",
                                          batch_size=100):
    """Wild bootstrap studentized CI samples for regression slope."""
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    if y.ndim == 1:
        y = y[None, :]
    if X.ndim == 2:
        X = np.broadcast_to(X[None, :, :], (y.shape[0],) + X.shape)
    R, n, k = X.shape
    if y.shape[1] != n:
        raise ValueError("y and X length mismatch")
    if not (0 <= coef_index < k):
        raise ValueError("coef_index out of range")
    if distribution not in ("rademacher", "mammen"):
        raise ValueError("distribution must be 'rademacher' or 'mammen'")

    b_obs, se_obs, resid = _ols_slope_and_se(y, X, coef_index=coef_index)
    resid_c = resid - resid.mean(axis=1, keepdims=True)

    rng = np.random.default_rng(seed)

    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    x_denom_safe = np.where(x_denom > 0, x_denom, np.nan)

    sqrt5 = np.sqrt(5.0)
    v1 = (1.0 - sqrt5) / 2.0
    v2 = (1.0 + sqrt5) / 2.0
    p1 = (sqrt5 + 1.0) / (2.0 * sqrt5)

    beta_boot = np.empty((n_bootstrap, R), dtype=float)
    t_boot = np.empty((n_bootstrap, R), dtype=float)

    for b_start in range(0, n_bootstrap, batch_size):
        b_count = min(batch_size, n_bootstrap - b_start)
        if distribution == "rademacher":
            v = rng.choice(np.array([-1.0, 1.0]), size=(b_count, R, n))
        else:
            u = rng.random((b_count, R, n))
            v = np.where(u < p1, v1, v2)

        boot_resid_c = resid_c[None, :, :] * v
        boot_resid_c = boot_resid_c - boot_resid_c.mean(axis=2, keepdims=True)

        beta_b = _bootstrap_slope_from_residuals(b_obs, x_c, x_denom_safe, boot_resid_c)
        t_b = _compute_studentized_t_stats(beta_b, boot_resid_c, x_c, x_denom_safe,
                                           b_obs, n, k)

        beta_boot[b_start:b_start + b_count, :] = beta_b
        t_boot[b_start:b_start + b_count, :] = t_b
        del v, boot_resid_c, beta_b, t_b

    return {
        "beta_boot": beta_boot,
        "t_boot": t_boot,
        "beta_obs": b_obs,
        "se_obs": se_obs,
        "distribution": distribution,
        "n_bootstrap": n_bootstrap,
        "n": n, "k": k,
        "method": "wild_bootstrap_studentized_ci",
        "studentized": True,
    }


# ---------------------------------------------------------------------------
# 7d. Studentized dependent wild bootstrap CI samples
# ---------------------------------------------------------------------------

def dependent_wild_bootstrap_studentized_ci_samples_v2(y, X, coef_index=1,
                                                        n_bootstrap=2000,
                                                        seed=42,
                                                        distribution="rademacher",
                                                        ar_coeff=None,
                                                        batch_size=100):
    """Studentized dependent wild bootstrap CI samples (v2, proper bootstrap-t).

    Computes t_b = (beta_b - beta_obs) / se_b for bootstrap-t CI,
    fixing the v1 implementation which used t_b = beta_b / se_b (test
    statistic centered at zero, not at the observed estimate).
    """
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    if y.ndim == 1:
        y = y[None, :]
    if X.ndim == 2:
        X = np.broadcast_to(X[None, :, :], (y.shape[0],) + X.shape)
    R, n, k = X.shape
    if y.shape[1] != n:
        raise ValueError("y and X length mismatch")
    if not (0 <= coef_index < k):
        raise ValueError("coef_index out of range")
    if distribution not in ("rademacher", "mammen"):
        raise ValueError("distribution must be 'rademacher' or 'mammen'")

    b_obs, se_obs, resid = _ols_slope_and_se(y, X, coef_index=coef_index)
    t_obs = b_obs / np.where(se_obs > 0, se_obs, np.nan)

    resid_c = resid - resid.mean(axis=1, keepdims=True)

    # ---- H-03 fix: estimate AR(1) rho PER REPLICATION (not pooled across replications) ----
    # Pooled resid_c.ravel() mixes information across Monte Carlo replications,
    # violating replication independence. Each replication gets its own rho_est.
    if ar_coeff is None:
        rho_est = np.empty(R, dtype=float)
        for r in range(R):
            r_lag1 = resid_c[r, 1:]
            r_lag0 = resid_c[r, :-1]
            denom = float(np.sum(r_lag0 * r_lag0))
            rho_r = float(np.sum(r_lag1 * r_lag0) / denom) if denom > 1e-12 else 0.0
            rho_est[r] = max(-0.95, min(0.95, rho_r))
    else:
        rho_est = np.full(R, max(-0.95, min(0.95, float(ar_coeff))), dtype=float)

    # Per-replication innovation scale sigma_w = sqrt(1 - rho^2).
    sigma_w = np.sqrt(np.maximum(1e-12, 1.0 - rho_est ** 2))  # shape (R,)

    rng = np.random.default_rng(seed)

    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    x_denom_safe = np.where(x_denom > 0, x_denom, np.nan)

    sqrt5 = np.sqrt(5.0)
    v1 = (1.0 - sqrt5) / 2.0
    v2 = (1.0 + sqrt5) / 2.0
    p1 = (sqrt5 + 1.0) / (2.0 * sqrt5)

    beta_boot = np.empty((n_bootstrap, R), dtype=float)
    t_boot = np.empty((n_bootstrap, R), dtype=float)

    for b_start in range(0, n_bootstrap, batch_size):
        b_count = min(batch_size, n_bootstrap - b_start)
        if distribution == "rademacher":
            innov = rng.choice(np.array([-1.0, 1.0]), size=(b_count, R, n))
        else:
            u = rng.random((b_count, R, n))
            innov = np.where(u < p1, v1, v2)

        v = np.empty((b_count, R, n), dtype=float)
        v[:, :, 0] = innov[:, :, 0]
        for t in range(1, n):
            # H-03: per-replication rho and sigma_w (no cross-replication mixing).
            v[:, :, t] = (rho_est[None, :] * v[:, :, t - 1]
                          + sigma_w[None, :] * innov[:, :, t])

        # H-05 fix: RMS normalization PER REPLICATION, not over the whole batch.
        # np.mean(v**2, axis=(0,2), keepdims=True) -> shape (1, R, 1), one
        # normalisation factor per replication (over bootstrap draws & time).
        v = v / np.sqrt(np.maximum(1e-12, np.mean(v ** 2, axis=(0, 2), keepdims=True)))

        boot_resid_c = resid_c[None, :, :] * v
        boot_resid_c = boot_resid_c - boot_resid_c.mean(axis=2, keepdims=True)

        beta_b = _bootstrap_slope_from_residuals(b_obs, x_c, x_denom_safe, boot_resid_c)
        t_b = _compute_studentized_t_stats(beta_b, boot_resid_c, x_c, x_denom_safe,
                                           b_obs, n, k)

        beta_boot[b_start:b_start + b_count, :] = beta_b
        t_boot[b_start:b_start + b_count, :] = t_b
        del v, innov, boot_resid_c, beta_b, t_b

    return {
        "beta_boot": beta_boot,
        "t_boot": t_boot,
        "beta_obs": b_obs,
        "se_obs": se_obs,
        "t_obs": t_obs,
        "distribution": distribution,
        "ar_coeff": rho_est,           # now per-replication array (R,)
        "sigma_w": sigma_w,            # now per-replication array (R,)
        "n_bootstrap": n_bootstrap,
        "n": n, "k": k,
        "method": "dependent_wild_bootstrap_studentized_ci_v2",
        "studentized": True,
    }


# ---------------------------------------------------------------------------
# 7e. Studentized block wild bootstrap CI samples
# ---------------------------------------------------------------------------

def block_wild_bootstrap_studentized_ci_samples(y, X, coef_index=1, n_bootstrap=2000,
                                                block_len=None, seed=42,
                                                distribution="rademacher",
                                                batch_size=100):
    """Block wild bootstrap studentized CI samples."""
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    if y.ndim == 1:
        y = y[None, :]
    if X.ndim == 2:
        X = np.broadcast_to(X[None, :, :], (y.shape[0],) + X.shape)
    R, n, k = X.shape
    if y.shape[1] != n:
        raise ValueError("y and X length mismatch")
    if not (0 <= coef_index < k):
        raise ValueError("coef_index out of range")
    if distribution not in ("rademacher", "mammen"):
        raise ValueError("distribution must be 'rademacher' or 'mammen'")
    if block_len is None:
        block_len = 11  # preregistration v1.3.0-AC11 §2 element 9: block_len=11
    if not (1 <= block_len <= n):
        raise ValueError("block_len must be in [1, n]")

    b_obs, se_obs, resid = _ols_slope_and_se(y, X, coef_index=coef_index)
    resid_c = resid - resid.mean(axis=1, keepdims=True)

    n_blocks = n - block_len + 1
    offsets = np.arange(block_len)[None, None, :]
    n_reps_blocks = int(np.ceil(n / block_len))

    rng = np.random.default_rng(seed)

    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    x_denom_safe = np.where(x_denom > 0, x_denom, np.nan)

    sqrt5 = np.sqrt(5.0)
    v1 = (1.0 - sqrt5) / 2.0
    v2 = (1.0 + sqrt5) / 2.0
    p1 = (sqrt5 + 1.0) / (2.0 * sqrt5)

    beta_boot = np.empty((n_bootstrap, R), dtype=float)
    t_boot = np.empty((n_bootstrap, R), dtype=float)

    for b_start in range(0, n_bootstrap, batch_size):
        b_count = min(batch_size, n_bootstrap - b_start)
        starts = rng.integers(0, n_blocks, size=(b_count, R, n_reps_blocks))
        idx = (starts[:, :, :, None] + offsets[None, :, :, :]).reshape(b_count, R, -1)[:, :, :n]
        idx = np.minimum(idx, n - 1)
        boot_resid = np.take_along_axis(resid_c[None, :, :], idx, axis=2)
        boot_resid_c = boot_resid - boot_resid.mean(axis=2, keepdims=True)

        if distribution == "rademacher":
            v = rng.choice(np.array([-1.0, 1.0]), size=(b_count, R, n))
        else:
            u = rng.random((b_count, R, n))
            v = np.where(u < p1, v1, v2)

        boot_resid_c = boot_resid_c * v

        beta_b = _bootstrap_slope_from_residuals(b_obs, x_c, x_denom_safe, boot_resid_c)
        t_b = _compute_studentized_t_stats(beta_b, boot_resid_c, x_c, x_denom_safe,
                                           b_obs, n, k)

        beta_boot[b_start:b_start + b_count, :] = beta_b
        t_boot[b_start:b_start + b_count, :] = t_b
        del starts, idx, boot_resid, boot_resid_c, v, beta_b, t_b

    return {
        "beta_boot": beta_boot,
        "t_boot": t_boot,
        "beta_obs": b_obs,
        "se_obs": se_obs,
        "block_len": block_len,
        "distribution": distribution,
        "n_bootstrap": n_bootstrap,
        "n": n, "k": k,
        "method": "block_wild_bootstrap_studentized_ci",
        "studentized": True,
    }


# ---------------------------------------------------------------------------
# 7f. Studentized subsampling CI samples (block length b = floor(n^(1/3)) = 6)
# ---------------------------------------------------------------------------

def subsampling_studentized_ci_samples(y, X, coef_index=1,
                                       block_len=None, seed=42,
                                       batch_size=100):
    """Studentized subsampling CI samples for regression slope.

    Uses overlapping subsample t-statistics centered at the full-sample
    estimate beta_obs: t_sub = (beta_sub - beta_obs) / se_sub.
    Block length b = floor(n^(1/3)) = 6 for n=300 (fixed in v1.3.0-AC11).
    """
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    if y.ndim == 1:
        y = y[None, :]
    if X.ndim == 2:
        X = np.broadcast_to(X[None, :, :], (y.shape[0],) + X.shape)
    R, n, k = X.shape
    if y.shape[1] != n:
        raise ValueError("y and X length mismatch")
    if not (0 <= coef_index < k):
        raise ValueError("coef_index out of range")

    if block_len is None:
        block_len = max(2, int(math.floor(n ** (1.0 / 3.0))))
    if not (2 <= block_len <= n):
        raise ValueError("block_len must be in [2, n]")

    b_obs, se_obs, resid = _ols_slope_and_se(y, X, coef_index=coef_index)
    obs_stat = b_obs / np.where(se_obs > 0, se_obs, np.nan)

    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)

    # Precompute cumulative sums
    xc_y = x_c * y
    xc2 = x_c * x_c
    y2 = y * y

    xc_y_cum = np.concatenate([np.zeros((R, 1)), np.cumsum(xc_y, axis=1)], axis=1)
    xc2_cum = np.concatenate([np.zeros((R, 1)), np.cumsum(xc2, axis=1)], axis=1)
    y2_cum = np.concatenate([np.zeros((R, 1)), np.cumsum(y2, axis=1)], axis=1)

    x_cum = np.concatenate([np.zeros((R, 1)), np.cumsum(x_c, axis=1)], axis=1)
    y_cum = np.concatenate([np.zeros((R, 1)), np.cumsum(y, axis=1)], axis=1)

    n_positions = n - block_len + 1
    starts = np.arange(n_positions)

    s_start = starts
    s_end = starts + block_len

    sum_xc_y = xc_y_cum[:, s_end] - xc_y_cum[:, s_start]
    sum_xc2 = xc2_cum[:, s_end] - xc2_cum[:, s_start]
    sum_y2 = y2_cum[:, s_end] - y2_cum[:, s_start]
    sum_xc = x_cum[:, s_end] - x_cum[:, s_start]
    sum_y = y_cum[:, s_end] - y_cum[:, s_start]

    centered_sum = sum_xc_y - sum_xc * sum_y / block_len
    centered_x2 = sum_xc2 - sum_xc ** 2 / block_len

    with np.errstate(all="ignore"):
        beta_sub = centered_sum / np.where(centered_x2 > 0, centered_x2, np.nan)

    s2_sub = (sum_y2 - sum_y ** 2 / block_len - beta_sub ** 2 * centered_x2) / (block_len - k)
    s2_sub = np.maximum(s2_sub, 1e-12)
    se_sub = np.sqrt(s2_sub / np.maximum(centered_x2, 1e-12))

    # Centered t-statistics: t_sub = (beta_sub - beta_obs) / se_sub
    # beta_sub: (R, n_sub), b_obs: (R,)
    # This is required for bootstrap-t CI construction.
    with np.errstate(all="ignore"):
        t_sub = (beta_sub - b_obs[:, None]) / np.where(se_sub > 0, se_sub, np.nan)

    n_sub = t_sub.shape[1]

    stat_boot = np.empty((n_sub, R), dtype=float)
    beta_boot = np.empty((n_sub, R), dtype=float)
    for s_idx in range(0, n_sub, batch_size):
        s_end_idx = min(s_idx + batch_size, n_sub)
        stat_boot[s_idx:s_end_idx, :] = t_sub[:, s_idx:s_end_idx].T
        beta_boot[s_idx:s_end_idx, :] = beta_sub[:, s_idx:s_end_idx].T

    return {
        "stat_boot": stat_boot,
        "beta_boot": beta_boot,
        "beta_obs": b_obs,
        "se_obs": se_obs,
        "obs_stat": obs_stat,
        "block_len": block_len,
        "n_subsample": n_sub,
        "n_positions": n_positions,
        "studentized": True,
        "n": n, "k": k,
        "method": "subsampling_studentized_ci",
    }


# ---------------------------------------------------------------------------
# 7g. Test-inversion CI (invert bootstrap hypothesis test)
# ---------------------------------------------------------------------------

def test_inversion_ci(y, X, beta_obs, se_obs, ci_samples_func,
                      conf_levels=(0.90, 0.95, 0.99),
                      n_grid=21, grid_halfwidth=None, seed=42,
                      n_bootstrap=2000, batch_size=100, **kwargs):
    """Test-inversion CI by inverting the bootstrap hypothesis test.

    For each candidate beta0 on a grid around beta_obs, compute the
    bootstrap p-value of H0: beta1 = beta0.  The CI is the set of beta0
    values for which the test does not reject at level alpha.

    Returns dict with lo/hi per conf level (interpolated from grid).
    """
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    if y.ndim == 1:
        y = y[None, :]
    if X.ndim == 2:
        X = np.broadcast_to(X[None, :, :], (y.shape[0],) + X.shape)
    R, n, k = X.shape

    beta_obs = np.asarray(beta_obs, dtype=float)
    se_obs = np.asarray(se_obs, dtype=float)

    if grid_halfwidth is None:
        grid_halfwidth = 3.0 * np.mean(se_obs[np.isfinite(se_obs)]) if np.any(np.isfinite(se_obs)) else 0.1

    result = {}
    for conf in conf_levels:
        alpha = 1.0 - conf
        lo_list = []
        hi_list = []
        for r in range(R):
            b_o = beta_obs[r]
            s_o = se_obs[r]
            if not np.isfinite(b_o) or not np.isfinite(s_o) or s_o <= 0:
                lo_list.append(np.nan)
                hi_list.append(np.nan)
                continue

            # Observed t-statistic for H0: beta1 = beta0
            # t_obs(beta0) = (beta_obs - beta0) / se_obs
            # Bootstrap distribution under H0: beta1 = beta0
            # We shift bootstrap samples: beta_b* - beta0, then t_b* = (beta_b* - beta0) / se_b*

            grid = np.linspace(b_o - grid_halfwidth, b_o + grid_halfwidth, n_grid)
            accept_mask = np.zeros(n_grid, dtype=bool)

            # Generate bootstrap samples once (centered at beta_obs)
            out = ci_samples_func(y, X, coef_index=1, n_bootstrap=n_bootstrap,
                                  seed=seed, batch_size=batch_size, **kwargs)
            beta_boot = out["beta_boot"]  # (B, R)
            t_boot_raw = out.get("t_boot", None)

            # For test inversion, we need t-statistics under H0: beta1 = beta0
            # t_b(beta0) = (beta_b - beta0) / se_b
            # We have beta_b and can compute se_b from the bootstrap fit
            # But we don't have se_b directly unless t_boot is available
            if t_boot_raw is not None:
                # t_boot_raw = (beta_b - beta_obs) / se_b
                # So se_b = (beta_b - beta_obs) / t_boot_raw
                # And t_b(beta0) = (beta_b - beta0) / se_b
                # = (beta_b - beta0) * t_boot_raw / (beta_b - beta_obs)
                # This is numerically unstable; instead regenerate with shift
                pass

            # Simpler approach: use percentile-based test inversion
            # For each beta0, compute p-value = P(|t_b*| > |t_obs(beta0)|)
            # where t_b* is centered at beta0: t_b* = (beta_b - beta0) / se_b
            # Approximate using bootstrap distribution of (beta_b - beta_obs)/se_b
            # t_obs(beta0) = (beta_obs - beta0) / se_obs
            # Reject if |t_obs(beta0)| > quantile(|t_boot_centered|, 1-alpha)
            # where t_boot_centered is centered at beta0

            # Use the bootstrap t-statistics directly:
            # t_b = (beta_b - beta_obs) / se_b  (from t_boot_raw if available)
            # Under H0: beta1 = beta0, the t-statistic would be
            # t_b(beta0) = (beta_b - beta0) / se_b = t_b + (beta_obs - beta0) / se_b
            # Approximate se_b ≈ se_obs for the shift

            if t_boot_raw is not None:
                t_b_r = t_boot_raw[:, r]  # (B,)
                t_b_r = t_b_r[np.isfinite(t_b_r)]
                if len(t_b_r) == 0:
                    lo_list.append(np.nan)
                    hi_list.append(np.nan)
                    continue
                # Critical value from bootstrap distribution
                crit = np.quantile(np.abs(t_b_r), 1.0 - alpha)
                for gi, beta0 in enumerate(grid):
                    t_obs_val = (b_o - beta0) / s_o
                    if abs(t_obs_val) <= crit:
                        accept_mask[gi] = True
            else:
                # Fallback: use percentile method
                crit_z = 1.96  # approximate
                for gi, beta0 in enumerate(grid):
                    t_obs_val = abs(b_o - beta0) / s_o
                    if t_obs_val <= crit_z:
                        accept_mask[gi] = True

            accepted = grid[accept_mask]
            if len(accepted) > 0:
                lo_list.append(accepted.min())
                hi_list.append(accepted.max())
            else:
                lo_list.append(np.nan)
                hi_list.append(np.nan)

        result[f"{int(conf * 100)}%"] = {
            "lo": np.array(lo_list),
            "hi": np.array(hi_list),
        }
    return result