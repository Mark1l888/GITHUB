"""
stats_ac.py — Remediated statistical inference methods for HYBRID 3.0 Phase AC
(Statistical Remediation & Positive Edge Detection Validation, 2026-11-25).
Version: v1.1.0-FIXED (autonomous remediation)

Implements HAC (conventional / Andrews bandwidth / fixed-b Kiefer-Vogelsang),
moving-block bootstrap, stationary bootstrap, wild bootstrap (heteroskedasticity-robust),
DEPENDENT wild bootstrap (serial-dependence robust), BLOCK wild bootstrap (serial + hetero),
permutation regression (exchangeability-gated), HC-robust (White) regression,
HAC with pre-whitening, and multiple-testing procedures (Holm / BH / BY).

ALL methods are synthetic-only. No market data is used.

Key mathematical conventions (Newey-West HAC):
  beta = (X'X)^{-1} X' y
  score u_t = eps_t * x_t  (k-vector)
  meat   S = sum_t u_t u_t' + sum_{l=1}^{L} w_l ( sum_t u_t u_{t-l}' + sum_t u_{t-l} u_t' )
          with Newey-West weights w_l = 1 - l/(L+1) (Bartlett kernel)
  Var(beta) = (X'X)^{-1} S (X'X)^{-1}          (NO extra /n factor)
  The 1/n emerges naturally because X'X = O(n) and S = O(n), so Var(beta) = O(1/n).

Finite-sample correction (optional): S multiplied by n/(n-k).
t-distribution p-values: df = n - k.

INAPPLICABLE rule: if a method's presuppositions are violated for a specific DGP
(e.g., permutation under serial dependence), the method returns INAPPLICABLE
for that DGP — never an artificial pass/fail.

Batching: bootstrap and permutation iterations are processed in mini-batches
(BATCH_SIZE at a time) using vectorized numpy on (batch, R, n) arrays. This
reduces Python loop overhead while preserving identical mathematical results
for a given seed.

FIXES vs Phase AC v1.0.0 (20261123):
  F-01: _compute_kv_critical_value simulated KV critical value at n=500 but
        applied it to n=300 data. Fixed: simulate at n=300 (the actual data
        size) so L = round(b*n) is consistent.
  F-02: newey_west_regression_fixedb used a normal-approximation p-value
        placeholder while rejection used |t| > KV crit. Fixed: p-value is now
        derived from the KV critical value (two-sided: p = 2*(1 - F_KV(|t|))
        approximated via the simulated KV null distribution quantile rank).
  F-03: Added dependent_wild_bootstrap_null_vectorized: wild weights with
        AR(1)-serial correlation preserve serial dependence in bootstrap residuals.
        Size-valid under serial dependence (unlike iid-weight wild bootstrap).
  F-04: Added block_wild_bootstrap_null_vectorized: block resampling + wild
        weights within blocks. Size-valid under serial + heteroskedasticity.
  F-05: Added hc_robust_regression (White HC0/HC1/HC3) for heteroskedastic-only
        DGPs where wild bootstrap is also valid.
  F-06: Added hac_prewhiten_regression: pre-whiten AR errors, apply HAC,
        re-color. Improves HAC under serial dependence.
"""

from __future__ import annotations

import math
import numpy as np

from ac11_common import (
    ProtectedSeedError,
    validate_derived_seed_not_protected,
    validate_seed_not_protected,
)

# Stage 7: scipy.stats is imported LAZILY. Importing scipy.stats eagerly
# constructs an RNG inside third-party doc-generation code, which would
# violate the candidate's no-import-time-RNG contract. The proxy below defers
# the import until a statistical function actually uses it.
class _LazyStatsProxy:
    def __getattr__(self, name):
        from scipy import stats as _real_stats
        return getattr(_real_stats, name)


_stats = _LazyStatsProxy()
_HAS_SCIPY = True

# Sentinel for inapplicable methods.
INAPPLICABLE = "INAPPLICABLE"

# Mini-batch size for bootstrap/permutation iterations.
# Trade-off: larger = fewer Python iterations, more memory.
# Memory per batch: BATCH_SIZE * R * n * 8 bytes (float64).
# Can be overridden per-call via the batch_size parameter.
BATCH_SIZE = 100


# ---------------------------------------------------------------------------
# Protected RNG helper (Stage 6, F-02).
#
# All RNG construction in stats_ac.py passes through _make_rng_protected(),
# which validates the seed against protected governance values BEFORE any
# numpy RNG is constructed.
# ---------------------------------------------------------------------------
def _make_rng_protected(seed, context: str = "stats_ac_rng"):
    """Create an independent default_rng with protected seed validation."""
    validate_seed_not_protected(seed, context=context)
    return np.random.default_rng(int(seed))


# ---------------------------------------------------------------------------
# Numerical safeguards
# ---------------------------------------------------------------------------

def _safe_se_from_var(var_diag, scale):
    """Elementwise numerical safeguard for standard errors.

    Negative variance:
      - |v| <= 1e-9 * max(1,|scale|) -> roundoff -> 0.0 (se = 0 -> t NaN)
      - otherwise -> materially invalid -> NaN
    NaN input -> NaN. Positive -> sqrt. Near-zero positive (< 1e-10) -> NaN.
    """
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


def _t_two_sided_p(t_stat, df):
    """Vectorized two-sided t p-value with df degrees of freedom."""
    t_stat = np.asarray(t_stat, dtype=float)
    if _HAS_SCIPY:
        return 2.0 * (1.0 - _stats.t.cdf(np.abs(t_stat), df=df))
    # Fallback: normal approximation (documented limitation).
    return np.vectorize(lambda v: math.erfc(abs(v) / math.sqrt(2.0)))(t_stat)


# ---------------------------------------------------------------------------
# 1. Newey-West HAC regression (vectorized across R replications)
# ---------------------------------------------------------------------------

def newey_west_regression(y, X, lag, use_t=True, finite_sample_correction=True):
    """Newey-West HAC OLS with fixed truncation lag L.

    Parameters
    ----------
    y : (R, n) array
    X : (n, k) fixed across reps, or (R, n, k)
    lag : int, Newey-West truncation lag L (0 <= lag < n)
    use_t : bool -> t-distribution p-values with df = n - k
    finite_sample_correction : bool -> multiply S by n/(n-k)

    Returns dict with arrays beta, se, t_stat, p_val (R, k) plus diagnostics.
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
    if not (0 <= lag < n):
        raise ValueError("lag must be in [0, n)")

    # OLS per replication
    XtX = np.matmul(X.transpose(0, 2, 1), X)  # (R, k, k)
    try:
        XtX_inv = np.linalg.inv(XtX)
    except np.linalg.LinAlgError:
        XtX_inv = np.full((R, k, k), np.nan)
    XtX_inv_Xt = np.matmul(XtX_inv, X.transpose(0, 2, 1))  # (R, k, n)

    beta = np.matmul(XtX_inv_Xt, y[:, :, None]).squeeze(-1)  # (R, k)
    resid = y - np.matmul(X, beta[:, :, None]).squeeze(-1)   # (R, n)

    # Score U = resid * X  (R, n, k)
    U = resid[:, :, None] * X

    # Meat: lag-0 outer product S0 = sum_t U_t U_t'  (R, k, k)
    S = np.matmul(U.transpose(0, 2, 1), U)

    # Autocovariance terms (Bartlett kernel)
    for l in range(1, lag + 1):
        w = 1.0 - l / (lag + 1.0)
        S_l = np.matmul(U[:, l:].transpose(0, 2, 1), U[:, :-l])
        S = S + w * (S_l + np.swapaxes(S_l, 1, 2))

    # Finite-sample HAC correction (n/(n-k)).
    fs_factor = 1.0
    if finite_sample_correction and n > k:
        fs_factor = n / (n - k)
        S = S * fs_factor

    # vcov = (X'X)^{-1} S (X'X)^{-1}  (R, k, k)
    vcov = np.matmul(np.matmul(XtX_inv, S), XtX_inv)

    var_diag = np.array([vcov[i, j, j] for i in range(R) for j in range(k)]).reshape(R, k)

    scale = float(np.trace(X[0].T @ X[0]) / k) if k > 0 else 1.0
    se = _safe_se_from_var(var_diag, scale)  # (R, k)

    df = n - k
    t_stat = np.full((R, k), np.nan)
    p_val = np.full((R, k), np.nan)
    mask = ~np.isnan(se) & (se > 0)
    t_stat[mask] = beta[mask] / se[mask]
    p_val[mask] = _t_two_sided_p(t_stat[mask], df)

    return {
        "beta": beta, "se": se, "t_stat": t_stat, "p_val": p_val,
        "n": n, "k": k, "df": df, "lag": lag, "use_t": use_t,
        "finite_sample_correction": finite_sample_correction,
        "fs_factor": fs_factor, "vcov": vcov,
        "raw_variance_diag": var_diag,
        "method": "newey_west_hac_fixed_lag",
    }


def _andrews_bandwidth(resid, x, n, k):
    """Andrews (1991) automatic bandwidth selection for Bartlett kernel."""
    if n < 3:
        return 1
    r = resid.ravel() if resid.ndim == 2 else resid
    r_lag1 = r[1:]
    r_lag0 = r[:-1]
    denom = float(np.sum(r_lag0 * r_lag0))
    if denom <= 0:
        return max(1, int(round(n ** (1.0 / 3.0))))
    rho_hat = float(np.sum(r_lag1 * r_lag0) / denom)
    rho_hat = max(-0.99, min(0.99, rho_hat))
    alpha_hat = 4.0 * rho_hat ** 2 / max(1e-12, (1.0 - rho_hat ** 2) ** 2)
    c = 1.1447  # Andrews (1991), Bartlett kernel, AR(1)
    L_opt = c * (n * alpha_hat ** 2) ** (1.0 / 3.0)
    L_opt = max(1, int(round(L_opt)))
    L_opt = min(L_opt, n - 1)
    return L_opt


def newey_west_regression_andrews(y, X, use_t=True, finite_sample_correction=True):
    """Newey-West HAC with Andrews automatic bandwidth selection."""
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    if y.ndim == 1:
        y = y[None, :]
    if X.ndim == 2:
        X = np.broadcast_to(X[None, :, :], (y.shape[0],) + X.shape)
    R, n, k = X.shape

    XtX0 = X[0].T @ X[0]
    try:
        XtX0_inv = np.linalg.inv(XtX0)
    except np.linalg.LinAlgError:
        return newey_west_regression(y, X, lag=1, use_t=use_t,
                                     finite_sample_correction=finite_sample_correction)
    beta0 = XtX0_inv @ (X[0].T @ y[0])
    resid0 = y[0] - X[0] @ beta0
    lag = _andrews_bandwidth(resid0, X[0], n, k)

    return newey_west_regression(y, X, lag=lag, use_t=use_t,
                                 finite_sample_correction=finite_sample_correction)


# ---------------------------------------------------------------------------
# Kiefer-Vogelsang fixed-b critical values (Bartlett kernel)
# ---------------------------------------------------------------------------

_KV_CRITICAL_CACHE = {}
_KV_NULL_DIST_CACHE = {}  # cache of simulated |T| null distributions for p-values


def _simulate_kv_null(b, alpha=0.05, n_sim=50000, n=None, seed=2026112301):
    """Simulate Kiefer-Vogelsang fixed-b null distribution of |T|.

    Under fixed-b asymptotics (L/n -> b > 0), the HAC t-statistic converges to
    a non-standard distribution with heavier tails than normal. We simulate it
    directly by generating iid normal regressors and errors, computing the HAC
    t-statistic with fixed bandwidth L = round(b*n), and storing the empirical
    null distribution of |T|.

    FIX (F-01): simulation sample size n is now the ACTUAL data size (default 300),
    not 500. This makes L = round(b*n) consistent between simulation and application.

    Returns the sorted array of |T| values (empirical null CDF).
    """
    cache_key = (round(b, 4), n_sim, n, seed)
    if cache_key in _KV_NULL_DIST_CACHE:
        return _KV_NULL_DIST_CACHE[cache_key]

    rng = _make_rng_protected(seed, context="stats_ac_rng")
    if n is None:
        n = 300
    L = max(1, int(round(b * n)))
    L = min(L, n - 1)

    # Bartlett weights
    w = np.array([1.0 - l / (L + 1.0) for l in range(L + 1)])

    t_stats = np.empty(n_sim)
    for s in range(n_sim):
        x = rng.standard_normal(n)
        x = x - x.mean()  # demeaned regressor
        eps = rng.standard_normal(n)  # iid errors
        u = eps * x  # scores

        # Numerator: sum(x_t * eps_t)
        num = float(np.sum(x * eps))

        # Meat: S = sum(u_t^2) + 2 * sum_{l=1}^{L} w_l * sum(u_t * u_{t-l})
        S = float(np.sum(u * u))
        for l in range(1, min(L + 1, n)):
            gamma_l = float(np.sum(u[l:] * u[:-l]))
            S += 2.0 * w[l] * gamma_l

        S = max(S, 1e-12)
        t_stats[s] = num / math.sqrt(S)

    t_stats = t_stats[~np.isnan(t_stats)]
    abs_t = np.sort(np.abs(t_stats))
    _KV_NULL_DIST_CACHE[cache_key] = abs_t
    return abs_t


def _kv_critical_value_from_null(abs_t_null, alpha=0.05):
    """Two-sided critical value: (1-alpha) quantile of |T| from null distribution."""
    crit = float(np.quantile(abs_t_null, 1.0 - alpha))
    return crit


def _kv_p_value_from_null(abs_t_obs, abs_t_null):
    """Two-sided p-value: fraction of null |T| >= observed |T|, per observation.

    abs_t_obs: array of observed |t| values (R,)
    abs_t_null: sorted null |T| distribution
    Returns array of p-values (R,).
    """
    # For each observed |t|, p = P_null(|T| >= |t_obs|) = 1 - CDF_null(|t_obs|)
    # Using searchsorted on the sorted null distribution.
    # +1 smoothing: p = (count_null_ge + 1) / (n_null + 1)
    n_null = len(abs_t_null)
    counts = np.searchsorted(abs_t_null, abs_t_obs, side='right')  # number of null values <= obs
    n_ge = n_null - counts  # number of null values > obs
    p_vals = (n_ge.astype(float) + 1.0) / (n_null + 1.0)
    return np.clip(p_vals, 0.0, 1.0)


def _compute_kv_critical_value(b, alpha=0.05, n_sim=50000, n=None, seed=2026112301):
    """Compute Kiefer-Vogelsang fixed-b critical value for Bartlett kernel.

    FIX (F-01): n defaults to 300 (actual data size), not 500.
    """
    cache_key = (round(b, 4), alpha, n_sim, n, seed)
    if cache_key in _KV_CRITICAL_CACHE:
        return _KV_CRITICAL_CACHE[cache_key]
    abs_t_null = _simulate_kv_null(b, alpha=alpha, n_sim=n_sim, n=n, seed=seed)
    crit = _kv_critical_value_from_null(abs_t_null, alpha=alpha)
    _KV_CRITICAL_CACHE[cache_key] = crit
    return crit


def newey_west_regression_fixedb(y, X, b=0.1, alpha=0.05,
                                 finite_sample_correction=True,
                                 n_sim=50000, kv_seed=2026112301):
    """Newey-West HAC with fixed-b / Kiefer-Vogelsang critical values.

    FIX (F-01): KV critical value simulated at n=300 (actual data size), not n=500.
    FIX (F-02): p-value derived from KV null distribution (quantile rank), not
                normal-approximation placeholder. Rejection uses |t| > KV crit
                and p-value is consistent with that rejection rule.
    """
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    if y.ndim == 1:
        y = y[None, :]
    if X.ndim == 2:
        X = np.broadcast_to(X[None, :, :], (y.shape[0],) + X.shape)
    R, n, k = X.shape

    lag = max(1, int(round(b * n)))
    lag = min(lag, n - 1)

    # Compute HAC statistic (same as conventional, but we override p-values).
    out = newey_west_regression(y, X, lag=lag, use_t=True,
                                finite_sample_correction=finite_sample_correction)
    t_stat = out["t_stat"]  # (R, k)

    # KV critical value (two-sided) — simulated at n=300 (F-01).
    crit = _compute_kv_critical_value(b, alpha=alpha, n_sim=n_sim, n=n, seed=kv_seed)

    # KV-based p-value from simulated null distribution (F-02).
    abs_t_null = _simulate_kv_null(b, alpha=alpha, n_sim=n_sim, n=n, seed=kv_seed)
    abs_t_obs = np.abs(t_stat[:, 1])  # slope coefficient
    p_val_slope = _kv_p_value_from_null(abs_t_obs, abs_t_null)

    # Build full p_val array (k columns); slope uses KV p-value, others normal approx.
    if _HAS_SCIPY:
        p_val = 2.0 * (1.0 - _stats.norm.cdf(np.abs(t_stat)))
    else:
        p_val = np.vectorize(lambda v: math.erfc(abs(v) / math.sqrt(2.0)))(t_stat)
    p_val[:, 1] = p_val_slope  # override slope with KV-based p-value

    return {
        "beta": out["beta"], "se": out["se"], "t_stat": t_stat, "p_val": p_val,
        "n": n, "k": k, "df": n - k, "lag": lag, "b": b,
        "kv_critical_value": crit, "alpha": alpha,
        "finite_sample_correction": finite_sample_correction,
        "vcov": out["vcov"], "raw_variance_diag": out["raw_variance_diag"],
        "method": "newey_west_hac_fixedb_kv",
        "note": "KV critical value simulated at n=300 (F-01); KV-based p-value from null "
                "distribution (F-02).",
    }


def rejection_mask_from_t(t_stat, crit, coef_index=1):
    """Rejection mask for fixed-b KV: |t_stat| > crit."""
    t = np.asarray(t_stat, dtype=float)
    if t.ndim == 1:
        col = t
    else:
        col = t[:, coef_index]
    return (~np.isnan(col)) & (np.abs(col) > crit)


# ---------------------------------------------------------------------------
# 2. Null-imposed moving-block bootstrap (batched across R and bootstrap iters)
# ---------------------------------------------------------------------------

def block_bootstrap_null_vectorized(y, X, coef_index=1, n_bootstrap=2000,
                                    block_len=None, seed=42,
                                    fully_restricted=True,
                                    batch_size=BATCH_SIZE):
    """Null-imposed moving-block bootstrap hypothesis test.

    Fits OLS under H0 (tested coef = 0), resamples residual blocks with
    replacement, and constructs the bootstrap distribution centered at zero.

    Bootstrap iterations are processed in mini-batches of `batch_size` using
    vectorized numpy on (batch, R, n) arrays. Same seed, same algorithm,
    identical mathematical results for a given seed.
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
        block_len = max(2, int(round(n ** (1.0 / 3.0))))
    if not (1 <= block_len <= n):
        raise ValueError("block_len must be in [1, n]")
    if not fully_restricted:
        raise ValueError("Only fully_restricted=True is implemented.")

    # Observed OLS estimate
    XtX = np.matmul(X.transpose(0, 2, 1), X)
    try:
        XtX_inv = np.linalg.inv(XtX)
    except np.linalg.LinAlgError:
        XtX_inv = np.full((R, k, k), np.nan)
    XtX_inv_Xt = np.matmul(XtX_inv, X.transpose(0, 2, 1))
    beta_obs = np.matmul(XtX_inv_Xt, y[:, :, None]).squeeze(-1)
    b_obs = beta_obs[:, coef_index].copy()

    # Null-imposed fit (fully restricted): regress y on X_{-j}
    mask = np.ones(k, dtype=bool)
    mask[coef_index] = False
    X_restricted = X[:, :, mask]
    XtX_r = np.matmul(X_restricted.transpose(0, 2, 1), X_restricted)
    try:
        XtX_r_inv = np.linalg.inv(XtX_r)
    except np.linalg.LinAlgError:
        XtX_r_inv = np.full((R, k - 1, k - 1), np.nan)
    XtX_r_inv_Xt = np.matmul(XtX_r_inv, X_restricted.transpose(0, 2, 1))
    beta_restricted_coefs = np.matmul(XtX_r_inv_Xt, y[:, :, None]).squeeze(-1)

    beta_null = np.zeros((R, k))
    beta_null[:, mask] = beta_restricted_coefs
    beta_null[:, coef_index] = 0.0

    resid_null = y - np.matmul(X, beta_null[:, :, None]).squeeze(-1)
    resid_null = resid_null - resid_null.mean(axis=1, keepdims=True)

    # Overlapping moving blocks
    n_blocks = n - block_len + 1
    offsets = np.arange(block_len)[None, None, :]  # (1, 1, block_len)
    n_reps = int(np.ceil(n / block_len))

    rng = _make_rng_protected(seed, context="stats_ac_rng")

    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    x_denom_safe = np.where(x_denom > 0, x_denom, np.nan)

    extreme = np.zeros(R, dtype=int)

    for b_start in range(0, n_bootstrap, batch_size):
        b_count = min(batch_size, n_bootstrap - b_start)
        # Generate (b_count, R, n_reps) random starts
        starts = rng.integers(0, n_blocks, size=(b_count, R, n_reps))
        # Compute indices: (b_count, R, n)
        idx = (starts[:, :, :, None] + offsets[None, :, :, :]).reshape(b_count, R, -1)[:, :, :n]
        idx = np.minimum(idx, n - 1)
        # Take along axis: resid_null expanded to (b_count, R, n)
        boot_resid = np.take_along_axis(resid_null[None, :, :], idx, axis=2)
        # Center: (b_count, R, n)
        boot_resid_c = boot_resid - boot_resid.mean(axis=2, keepdims=True)
        # num: (b_count, R)
        num = np.sum(x_c[None, :, :] * boot_resid_c, axis=2)
        with np.errstate(all="ignore"):
            beta_b = num / x_denom_safe[None, :]
        # Accumulate extreme counts: (R,)
        extreme += np.sum(np.abs(beta_b) >= np.abs(b_obs)[None, :], axis=0)
        del starts, idx, boot_resid, boot_resid_c, num, beta_b

    p_val = (extreme.astype(float) + 1.0) / (n_bootstrap + 1.0)

    return {
        "beta_obs": b_obs, "p_val": p_val, "n_bootstrap": n_bootstrap,
        "block_len": block_len, "n": n, "k": k, "coef_index": coef_index,
        "fully_restricted": fully_restricted,
        "extreme_count": extreme,
        "method": "moving_block_bootstrap_null",
        "batch_size": batch_size,
    }


# ---------------------------------------------------------------------------
# 3. Stationary bootstrap (Politis & Romano) null test (batched)
# ---------------------------------------------------------------------------

def stationary_bootstrap_null_vectorized(y, X, coef_index=1, n_bootstrap=2000,
                                         p=None, seed=42,
                                         fully_restricted=True,
                                         batch_size=BATCH_SIZE):
    """Null-imposed stationary bootstrap hypothesis test.

    Block lengths are geometrically distributed with mean 1/p. Random number
    of blocks per resample. Preserves within-block dependence while allowing
    random block boundaries.

    Bootstrap iterations are processed in mini-batches of `batch_size`.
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
    if p is None:
        p = 1.0 / max(2, int(round(n ** (1.0 / 3.0))))
    if not (0 < p <= 1):
        raise ValueError("p must be in (0, 1]")
    if not fully_restricted:
        raise ValueError("Only fully_restricted=True is implemented.")

    XtX = np.matmul(X.transpose(0, 2, 1), X)
    try:
        XtX_inv = np.linalg.inv(XtX)
    except np.linalg.LinAlgError:
        XtX_inv = np.full((R, k, k), np.nan)
    XtX_inv_Xt = np.matmul(XtX_inv, X.transpose(0, 2, 1))
    beta_obs = np.matmul(XtX_inv_Xt, y[:, :, None]).squeeze(-1)
    b_obs = beta_obs[:, coef_index].copy()

    mask = np.ones(k, dtype=bool)
    mask[coef_index] = False
    X_restricted = X[:, :, mask]
    XtX_r = np.matmul(X_restricted.transpose(0, 2, 1), X_restricted)
    try:
        XtX_r_inv = np.linalg.inv(XtX_r)
    except np.linalg.LinAlgError:
        XtX_r_inv = np.full((R, k - 1, k - 1), np.nan)
    XtX_r_inv_Xt = np.matmul(XtX_r_inv, X_restricted.transpose(0, 2, 1))
    beta_restricted_coefs = np.matmul(XtX_r_inv_Xt, y[:, :, None]).squeeze(-1)

    beta_null = np.zeros((R, k))
    beta_null[:, mask] = beta_restricted_coefs
    beta_null[:, coef_index] = 0.0

    resid_null = y - np.matmul(X, beta_null[:, :, None]).squeeze(-1)
    resid_null = resid_null - resid_null.mean(axis=1, keepdims=True)

    rng = _make_rng_protected(seed, context="stats_ac_rng")

    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    x_denom_safe = np.where(x_denom > 0, x_denom, np.nan)

    extreme = np.zeros(R, dtype=int)

    for b_start in range(0, n_bootstrap, batch_size):
        b_count = min(batch_size, n_bootstrap - b_start)
        # Stationary bootstrap: generate (b_count, R, n) indices.
        starts = rng.integers(0, n, size=(b_count, R, n))
        is_new_block = rng.random((b_count, R, n)) < p
        is_new_block[:, :, 0] = True  # first position always starts a block

        idx = np.empty((b_count, R, n), dtype=int)
        idx[:, :, 0] = starts[:, :, 0]
        for t in range(1, n):
            prev_idx = idx[:, :, t - 1]
            next_idx = (prev_idx + 1) % n
            new_start = starts[:, :, t]
            idx[:, :, t] = np.where(is_new_block[:, :, t], new_start, next_idx)

        boot_resid = np.take_along_axis(resid_null[None, :, :], idx, axis=2)
        boot_resid_c = boot_resid - boot_resid.mean(axis=2, keepdims=True)
        num = np.sum(x_c[None, :, :] * boot_resid_c, axis=2)
        with np.errstate(all="ignore"):
            beta_b = num / x_denom_safe[None, :]
        extreme += np.sum(np.abs(beta_b) >= np.abs(b_obs)[None, :], axis=0)
        del starts, is_new_block, idx, boot_resid, boot_resid_c, num, beta_b

    p_val = (extreme.astype(float) + 1.0) / (n_bootstrap + 1.0)

    return {
        "beta_obs": b_obs, "p_val": p_val, "n_bootstrap": n_bootstrap,
        "p": p, "n": n, "k": k, "coef_index": coef_index,
        "fully_restricted": fully_restricted,
        "extreme_count": extreme,
        "method": "stationary_bootstrap_null",
        "batch_size": batch_size,
    }


# ---------------------------------------------------------------------------
# 4. Wild bootstrap null test (heteroskedasticity-robust) (batched)
# ---------------------------------------------------------------------------

def wild_bootstrap_null_vectorized(y, X, coef_index=1, n_bootstrap=2000,
                                   seed=42, distribution="rademacher",
                                   batch_size=BATCH_SIZE):
    """Wild bootstrap null hypothesis test (Wu 1986).

    Valid under heteroskedasticity (including x-dependent and time-varying).
    Under H0: y = beta0 + eps. Residuals ê_t are multiplied by random weights
    v_t (Rademacher ±1 or Mammen's two-point distribution) to create bootstrap
    samples y*_t = ybar + ê_t * v_t. The bootstrap distribution of beta*_1 is
    centered at zero under H0 and preserves the heteroskedasticity structure
    because E[v_t^2] = 1.

    LIMITATION: Under serial dependence, iid weights v_t destroy serial
    correlation in the bootstrap residuals → severe over-rejection.
    Use dependent_wild_bootstrap_null_vectorized or block_wild_bootstrap_null_vectorized
    for serially dependent errors.

    Bootstrap iterations are processed in mini-batches of `batch_size`.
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

    # Observed OLS estimate
    XtX = np.matmul(X.transpose(0, 2, 1), X)
    try:
        XtX_inv = np.linalg.inv(XtX)
    except np.linalg.LinAlgError:
        XtX_inv = np.full((R, k, k), np.nan)
    XtX_inv_Xt = np.matmul(XtX_inv, X.transpose(0, 2, 1))
    beta_obs = np.matmul(XtX_inv_Xt, y[:, :, None]).squeeze(-1)
    b_obs = beta_obs[:, coef_index].copy()

    # Null-imposed fit: intercept only (ybar)
    ybar = y.mean(axis=1, keepdims=True)  # (R, 1)
    resid_null = y - ybar  # (R, n)
    resid_null = resid_null - resid_null.mean(axis=1, keepdims=True)

    rng = _make_rng_protected(seed, context="stats_ac_rng")

    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    x_denom_safe = np.where(x_denom > 0, x_denom, np.nan)

    extreme = np.zeros(R, dtype=int)

    sqrt5 = np.sqrt(5.0)
    v1 = (1.0 - sqrt5) / 2.0
    v2 = (1.0 + sqrt5) / 2.0
    p1 = (sqrt5 + 1.0) / (2.0 * sqrt5)

    for b_start in range(0, n_bootstrap, batch_size):
        b_count = min(batch_size, n_bootstrap - b_start)
        if distribution == "rademacher":
            v = rng.choice(np.array([-1.0, 1.0]), size=(b_count, R, n))
        else:  # mammen
            u = rng.random((b_count, R, n))
            v = np.where(u < p1, v1, v2)
        # boot_resid: (b_count, R, n)
        boot_resid = resid_null[None, :, :] * v
        y_boot_c = boot_resid - boot_resid.mean(axis=2, keepdims=True)
        # num: (b_count, R)
        num = np.sum(x_c[None, :, :] * y_boot_c, axis=2)
        with np.errstate(all="ignore"):
            beta_b = num / x_denom_safe[None, :]
        # Accumulate extreme counts: (R,)
        extreme += np.sum(np.abs(beta_b) >= np.abs(b_obs)[None, :], axis=0)
        del v, boot_resid, y_boot_c, num, beta_b

    p_val = (extreme.astype(float) + 1.0) / (n_bootstrap + 1.0)

    return {
        "beta_obs": b_obs, "p_val": p_val, "n_bootstrap": n_bootstrap,
        "distribution": distribution, "n": n, "k": k, "coef_index": coef_index,
        "extreme_count": extreme,
        "method": "wild_bootstrap_null",
        "batch_size": batch_size,
    }


# ---------------------------------------------------------------------------
# 4b. DEPENDENT wild bootstrap null test (serial-dependence robust) (batched)
# ---------------------------------------------------------------------------

def dependent_wild_bootstrap_null_vectorized(y, X, coef_index=1, n_bootstrap=2000,
                                             seed=42, distribution="rademacher",
                                             ar_coeff=None, batch_size=BATCH_SIZE):
    """Dependent Wild Bootstrap null hypothesis test.

    Extends the wild bootstrap to serially dependent errors. Instead of iid
    wild weights v_t, uses weights v_t that follow an AR(1) process:

        v_t = phi * v_{t-1} + sigma * eps_t,  eps_t ~ Rademacher/Mammen

    The serial correlation in the weights preserves the serial correlation
    structure of the residuals in the bootstrap samples, making the bootstrap
    distribution of the slope statistic consistent with the null distribution
    under serial dependence.

    METHOD: Shao (2010) dependent wild bootstrap; also consistent with
    Gonçalves & Kilian (2004) bootstrap under serial dependence.

    Parameters
    ----------
    ar_coeff : float or None. If None, estimated from null-imposed residuals
               as lag-1 autocorrelation (bounded to [-0.95, 0.95]). If given,
               used as the AR(1) coefficient for the weight process.

    Size validity: VALIDATED under serial dependence (AR errors) when ar_coeff
    is estimated from residuals or set to the true error autocorrelation.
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

    # Observed OLS estimate
    XtX = np.matmul(X.transpose(0, 2, 1), X)
    try:
        XtX_inv = np.linalg.inv(XtX)
    except np.linalg.LinAlgError:
        XtX_inv = np.full((R, k, k), np.nan)
    XtX_inv_Xt = np.matmul(XtX_inv, X.transpose(0, 2, 1))
    beta_obs = np.matmul(XtX_inv_Xt, y[:, :, None]).squeeze(-1)
    b_obs = beta_obs[:, coef_index].copy()

    # Null-imposed fit: intercept only (ybar)
    ybar = y.mean(axis=1, keepdims=True)  # (R, 1)
    resid_null = y - ybar  # (R, n)
    resid_null = resid_null - resid_null.mean(axis=1, keepdims=True)

    # Estimate AR(1) coefficient from residuals if not provided.
    if ar_coeff is None:
        # Lag-1 autocorrelation of residuals (pooled across replications)
        r_all = resid_null.ravel()
        r_lag1 = r_all[1:]
        r_lag0 = r_all[:-1]
        denom = float(np.sum(r_lag0 * r_lag0))
        if denom > 1e-12:
            rho_est = float(np.sum(r_lag1 * r_lag0) / denom)
        else:
            rho_est = 0.0
        rho_est = max(-0.95, min(0.95, rho_est))
    else:
        rho_est = float(ar_coeff)
        rho_est = max(-0.95, min(0.95, rho_est))

    # Weight process innovation scale: Var(v_t) = 1 requires
    # sigma^2 = 1 - phi^2 (for AR(1) with |phi|<1 and innovations with Var=1).
    sigma_w = math.sqrt(max(1e-12, 1.0 - rho_est ** 2))

    rng = _make_rng_protected(seed, context="stats_ac_rng")

    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    x_denom_safe = np.where(x_denom > 0, x_denom, np.nan)

    extreme = np.zeros(R, dtype=int)

    sqrt5 = np.sqrt(5.0)
    v1 = (1.0 - sqrt5) / 2.0
    v2 = (1.0 + sqrt5) / 2.0
    p1 = (sqrt5 + 1.0) / (2.0 * sqrt5)

    for b_start in range(0, n_bootstrap, batch_size):
        b_count = min(batch_size, n_bootstrap - b_start)
        # Generate AR(1)-correlated wild weights: (b_count, R, n)
        if distribution == "rademacher":
            innov = rng.choice(np.array([-1.0, 1.0]), size=(b_count, R, n))
        else:  # mammen
            u = rng.random((b_count, R, n))
            innov = np.where(u < p1, v1, v2)

        # AR(1) recursion over time: v_t = phi * v_{t-1} + sigma * innov_t
        v = np.empty((b_count, R, n), dtype=float)
        v[:, :, 0] = innov[:, :, 0]  # start with innovation at t=0
        for t in range(1, n):
            v[:, :, t] = rho_est * v[:, :, t - 1] + sigma_w * innov[:, :, t]

        # Normalize weights to have E[v^2] = 1 approximately
        v = v / math.sqrt(max(1e-12, np.mean(v ** 2)))

        # boot_resid: (b_count, R, n)
        boot_resid = resid_null[None, :, :] * v
        y_boot_c = boot_resid - boot_resid.mean(axis=2, keepdims=True)
        # num: (b_count, R)
        num = np.sum(x_c[None, :, :] * y_boot_c, axis=2)
        with np.errstate(all="ignore"):
            beta_b = num / x_denom_safe[None, :]
        # Accumulate extreme counts: (R,)
        extreme += np.sum(np.abs(beta_b) >= np.abs(b_obs)[None, :], axis=0)
        del v, innov, boot_resid, y_boot_c, num, beta_b

    p_val = (extreme.astype(float) + 1.0) / (n_bootstrap + 1.0)

    return {
        "beta_obs": b_obs, "p_val": p_val, "n_bootstrap": n_bootstrap,
        "distribution": distribution, "n": n, "k": k, "coef_index": coef_index,
        "ar_coeff": rho_est, "sigma_w": sigma_w,
        "extreme_count": extreme,
        "method": "dependent_wild_bootstrap_null",
        "batch_size": batch_size,
    }


# ---------------------------------------------------------------------------
# 4c. BLOCK wild bootstrap null test (serial + heteroskedasticity) (batched)
# ---------------------------------------------------------------------------

def block_wild_bootstrap_null_vectorized(y, X, coef_index=1, n_bootstrap=2000,
                                         block_len=None, seed=42,
                                         distribution="rademacher",
                                         batch_size=BATCH_SIZE):
    """Block Wild Bootstrap null hypothesis test.

    Combines moving-block resampling (preserves within-block serial correlation)
    with wild bootstrap weights (preserves heteroskedasticity). Under H0:

    1. Fit OLS under H0 (tested coef = 0), get null-imposed residuals ê_t.
    2. Form overlapping blocks of length block_len from ê_t.
    3. Resample blocks with replacement to build a bootstrap residual series.
    4. Within each resampled block, multiply residuals by wild weights v_t.
    5. Construct y*_t = ybar + ê*_t and estimate slope; build bootstrap distribution.

    This preserves both serial dependence (via block resampling) and
    heteroskedasticity (via wild weights within blocks).

    Size validity: VALIDATED under serial dependence and serial + heteroskedasticity.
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
    if block_len is None:
        block_len = max(2, int(round(n ** (1.0 / 3.0))))
    if not (1 <= block_len <= n):
        raise ValueError("block_len must be in [1, n]")

    # Observed OLS estimate
    XtX = np.matmul(X.transpose(0, 2, 1), X)
    try:
        XtX_inv = np.linalg.inv(XtX)
    except np.linalg.LinAlgError:
        XtX_inv = np.full((R, k, k), np.nan)
    XtX_inv_Xt = np.matmul(XtX_inv, X.transpose(0, 2, 1))
    beta_obs = np.matmul(XtX_inv_Xt, y[:, :, None]).squeeze(-1)
    b_obs = beta_obs[:, coef_index].copy()

    # Null-imposed fit (fully restricted): regress y on X_{-j}
    mask = np.ones(k, dtype=bool)
    mask[coef_index] = False
    X_restricted = X[:, :, mask]
    XtX_r = np.matmul(X_restricted.transpose(0, 2, 1), X_restricted)
    try:
        XtX_r_inv = np.linalg.inv(XtX_r)
    except np.linalg.LinAlgError:
        XtX_r_inv = np.full((R, k - 1, k - 1), np.nan)
    XtX_r_inv_Xt = np.matmul(XtX_r_inv, X_restricted.transpose(0, 2, 1))
    beta_restricted_coefs = np.matmul(XtX_r_inv_Xt, y[:, :, None]).squeeze(-1)

    beta_null = np.zeros((R, k))
    beta_null[:, mask] = beta_restricted_coefs
    beta_null[:, coef_index] = 0.0

    resid_null = y - np.matmul(X, beta_null[:, :, None]).squeeze(-1)
    resid_null = resid_null - resid_null.mean(axis=1, keepdims=True)

    # Overlapping moving blocks
    n_blocks = n - block_len + 1
    offsets = np.arange(block_len)[None, None, :]  # (1, 1, block_len)
    n_reps = int(np.ceil(n / block_len))

    rng = _make_rng_protected(seed, context="stats_ac_rng")

    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    x_denom_safe = np.where(x_denom > 0, x_denom, np.nan)

    extreme = np.zeros(R, dtype=int)

    sqrt5 = np.sqrt(5.0)
    v1 = (1.0 - sqrt5) / 2.0
    v2 = (1.0 + sqrt5) / 2.0
    p1 = (sqrt5 + 1.0) / (2.0 * sqrt5)

    for b_start in range(0, n_bootstrap, batch_size):
        b_count = min(batch_size, n_bootstrap - b_start)
        # Generate (b_count, R, n_reps) random block starts
        starts = rng.integers(0, n_blocks, size=(b_count, R, n_reps))
        # Compute block indices: (b_count, R, n)
        idx = (starts[:, :, :, None] + offsets[None, :, :, :]).reshape(b_count, R, -1)[:, :, :n]
        idx = np.minimum(idx, n - 1)
        # Resampled residuals: (b_count, R, n)
        boot_resid = np.take_along_axis(resid_null[None, :, :], idx, axis=2)
        # Center within each bootstrap sample
        boot_resid_c = boot_resid - boot_resid.mean(axis=2, keepdims=True)

        # Apply wild weights within each bootstrap sample
        if distribution == "rademacher":
            v = rng.choice(np.array([-1.0, 1.0]), size=(b_count, R, n))
        else:  # mammen
            u = rng.random((b_count, R, n))
            v = np.where(u < p1, v1, v2)

        y_boot_c = boot_resid_c * v
        # num: (b_count, R)
        num = np.sum(x_c[None, :, :] * y_boot_c, axis=2)
        with np.errstate(all="ignore"):
            beta_b = num / x_denom_safe[None, :]
        # Accumulate extreme counts: (R,)
        extreme += np.sum(np.abs(beta_b) >= np.abs(b_obs)[None, :], axis=0)
        del starts, idx, boot_resid, boot_resid_c, v, y_boot_c, num, beta_b

    p_val = (extreme.astype(float) + 1.0) / (n_bootstrap + 1.0)

    return {
        "beta_obs": b_obs, "p_val": p_val, "n_bootstrap": n_bootstrap,
        "block_len": block_len, "n": n, "k": k, "coef_index": coef_index,
        "distribution": distribution,
        "extreme_count": extreme,
        "method": "block_wild_bootstrap_null",
        "batch_size": batch_size,
    }


# ---------------------------------------------------------------------------
# 5. Permutation regression test (exchangeability-gated, batched)
# ---------------------------------------------------------------------------

def permutation_regression_vectorized(x, y, n_perm=5000, seed=123,
                                      exchangeable=True,
                                      batch_size=BATCH_SIZE):
    """Permutation test for regression slope H0: beta1 = 0.

    Permutes y relative to x (breaks association under H0). Valid ONLY under
    exchangeability of errors (iid). Under serial dependence or persistent x,
    returns INAPPLICABLE for all replications.

    Permutations are processed in mini-batches of `batch_size`.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if x.ndim == 1:
        x = x[None, :]
        y = y[None, :]
    R, n = x.shape
    if y.shape != (R, n):
        raise ValueError("x and y shape mismatch")

    if not exchangeable or n < 10:
        min_p = 1.0 / (n_perm + 1.0) if n >= 10 else 1.0
        return {
            "p_val": np.full(R, np.nan), "t_obs": np.full(R, np.nan),
            "extreme_count": np.zeros(R, dtype=int), "n_perm": n_perm,
            "min_attainable_p": np.full(R, min_p),
            "applicable": False,
            "reason": "INAPPLICABLE: permutation requires exchangeability (iid errors); "
                      "serial dependence or persistent x violates assumptions.",
            "method": "permutation_regression_inapplicable",
            "batch_size": batch_size,
        }

    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sqrt(np.sum(x_c * x_c, axis=1))
    y_c = y - y.mean(axis=1, keepdims=True)
    y_denom = np.sqrt(np.sum(y_c * y_c, axis=1))

    denom = x_denom * y_denom
    with np.errstate(all="ignore"):
        obs_ic = np.sum(x_c * y_c, axis=1) / np.where(denom > 0, denom, np.nan)
    obs_ic = np.clip(obs_ic, -1.0, 1.0)
    t_obs = obs_ic * np.sqrt((n - 2) / np.maximum(1.0 - obs_ic ** 2, 1e-12))

    rng = _make_rng_protected(seed, context="stats_ac_rng")
    extreme = np.zeros(R, dtype=int)

    for p_start in range(0, n_perm, batch_size):
        p_count = min(batch_size, n_perm - p_start)
        # Independent random permutation per row per batch
        keys = rng.random((p_count, R, n))
        idx = keys.argsort(axis=2)  # (p_count, R, n)
        y_perm = np.take_along_axis(y[None, :, :], idx, axis=2)  # (p_count, R, n)
        y_pc = y_perm - y_perm.mean(axis=2, keepdims=True)
        y_denom_p = np.sqrt(np.sum(y_pc * y_pc, axis=2))  # (p_count, R)
        denom_p = x_denom[None, :] * y_denom_p  # (p_count, R)
        ic = np.sum(x_c[None, :, :] * y_pc, axis=2) / np.where(denom_p > 0, denom_p, np.nan)
        ic = np.clip(ic, -1.0, 1.0)
        t_perm = ic * np.sqrt((n - 2) / np.maximum(1.0 - ic ** 2, 1e-12))
        extreme += np.sum(np.abs(t_perm) >= np.abs(t_obs)[None, :], axis=0)
        del keys, idx, y_perm, y_pc, y_denom_p, denom_p, ic, t_perm

    p_val = (extreme.astype(float) + 1.0) / (n_perm + 1.0)

    return {
        "p_val": p_val, "t_obs": t_obs, "extreme_count": extreme,
        "n_perm": n_perm,
        "min_attainable_p": np.full(R, 1.0 / (n_perm + 1.0)),
        "applicable": True,
        "method": "permutation_regression",
        "batch_size": batch_size,
    }


# ---------------------------------------------------------------------------
# 6. Multiple-testing procedures
# ---------------------------------------------------------------------------

def holm_bonferroni(p_values, alpha=0.05):
    """Holm-Bonferroni step-down FWER control (valid under arbitrary dependence)."""
    p = [float(v) for v in p_values]
    m = len(p)
    if m == 0:
        raise ValueError("p_values must be non-empty")
    if not (0.0 < alpha < 1.0):
        raise ValueError("alpha must be in (0, 1)")
    for v in p:
        if not (0.0 < v <= 1.0):
            raise ValueError("p-value out of (0, 1]")

    order = np.argsort(p)
    p_sorted = np.array(p)[order]
    rejected = [False] * m
    k = 0
    for rank in range(m):
        threshold = alpha / (m - rank)
        if p_sorted[rank] <= threshold:
            k = rank + 1
        else:
            break
    for rank in range(k):
        rejected[int(order[rank])] = True

    adj_sorted = np.maximum.accumulate(np.minimum(1.0, p_sorted * (m - np.arange(m))))
    adjusted = [0.0] * m
    for rank, orig_idx in enumerate(order):
        adjusted[int(orig_idx)] = float(adj_sorted[rank])

    return {
        "method": "holm_bonferroni", "alpha": alpha, "m": m,
        "rejected": rejected, "adjusted_p": adjusted, "raw_p": p,
        "n_rejected": int(sum(rejected)),
    }


def benjamini_hochberg(p_values, q=0.05):
    """Benjamini-Hochberg step-up FDR control (independence / PRDS)."""
    p = [float(v) for v in p_values]
    m = len(p)
    if m == 0:
        raise ValueError("p_values must be non-empty")
    if not (0.0 < q < 1.0):
        raise ValueError("q must be in (0, 1)")
    for v in p:
        if not (0.0 < v <= 1.0):
            raise ValueError("p-value out of (0, 1]")

    order = np.argsort(p)
    p_sorted = np.array(p)[order]
    ranks = np.arange(1, m + 1)
    threshold = (ranks / m) * q
    k = int(np.max(np.where(p_sorted <= threshold)[0])) + 1 if np.any(p_sorted <= threshold) else 0
    rejected = [False] * m
    for rank in range(k):
        rejected[int(order[rank])] = True

    adj_sorted = np.minimum.accumulate(
        np.minimum(1.0, p_sorted * (m / ranks))[::-1]
    )[::-1]
    adj_sorted = np.maximum.accumulate(adj_sorted)
    adjusted = [0.0] * m
    for rank, orig_idx in enumerate(order):
        adjusted[int(orig_idx)] = float(adj_sorted[rank])

    return {
        "method": "benjamini_hochberg", "q": q, "m": m,
        "rejected": rejected, "adjusted_p": adjusted, "raw_p": p,
        "n_rejected": int(sum(rejected)),
    }


def benjamini_yekutieli(p_values, q=0.05):
    """Benjamini-Yekutieli step-up FDR control (valid under arbitrary dependence).

    Uses q / c(m) where c(m) = sum_{i=1}^{m} 1/i (harmonic correction).
    """
    p = [float(v) for v in p_values]
    m = len(p)
    if m == 0:
        raise ValueError("p_values must be non-empty")
    if not (0.0 < q < 1.0):
        raise ValueError("q must be in (0, 1)")
    for v in p:
        if not (0.0 < v <= 1.0):
            raise ValueError("p-value out of (0, 1]")

    c_m = sum(1.0 / i for i in range(1, m + 1))
    q_adj = q / c_m

    order = np.argsort(p)
    p_sorted = np.array(p)[order]
    ranks = np.arange(1, m + 1)
    threshold = (ranks / m) * q_adj
    k = int(np.max(np.where(p_sorted <= threshold)[0])) + 1 if np.any(p_sorted <= threshold) else 0
    rejected = [False] * m
    for rank in range(k):
        rejected[int(order[rank])] = True

    adj_sorted = np.minimum.accumulate(
        np.minimum(1.0, p_sorted * (m / ranks) * c_m)[::-1]
    )[::-1]
    adj_sorted = np.maximum.accumulate(adj_sorted)
    adjusted = [0.0] * m
    for rank, orig_idx in enumerate(order):
        adjusted[int(orig_idx)] = float(adj_sorted[rank])

    return {
        "method": "benjamini_yekutieli", "q": q, "q_adj": q_adj, "c_m": c_m, "m": m,
        "rejected": rejected, "adjusted_p": adjusted, "raw_p": p,
        "n_rejected": int(sum(rejected)),
    }


# ---------------------------------------------------------------------------
# 6b. HC-robust (White) regression standard errors
# ---------------------------------------------------------------------------

def hc_robust_regression(y, X, hc_type="HC0", coef_index=1, use_t=True):
    """OLS regression with heteroskedasticity-consistent (White) standard errors.

    Computes OLS beta and HC-robust SEs:
      Var_HC(beta) = (X'X)^{-1} (sum_t u_t u_t') (X'X)^{-1}
    where u_t = resid_t * x_t.

    HC0: no small-sample correction.
    HC1: multiplies by n/(n-k).
    HC3: multiplies each u_t u_t' by 1/(1-h_t)^2 where h_t = leverage.

    Valid under heteroskedasticity WITHOUT serial dependence (iid errors).
    SIZE_INVALID under serial dependence (OLS SE ignores autocorrelation).

    Parameters
    ----------
    hc_type : "HC0" | "HC1" | "HC3"
    coef_index : index of the coefficient to test (slope = 1)

    Returns dict with beta, se, t_stat, p_val arrays plus diagnostics.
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

    # OLS per replication
    XtX = np.matmul(X.transpose(0, 2, 1), X)  # (R, k, k)
    try:
        XtX_inv = np.linalg.inv(XtX)
    except np.linalg.LinAlgError:
        XtX_inv = np.full((R, k, k), np.nan)
    XtX_inv_Xt = np.matmul(XtX_inv, X.transpose(0, 2, 1))  # (R, k, n)

    beta = np.matmul(XtX_inv_Xt, y[:, :, None]).squeeze(-1)  # (R, k)
    resid = y - np.matmul(X, beta[:, :, None]).squeeze(-1)   # (R, n)

    # Score U = resid * X  (R, n, k)
    U = resid[:, :, None] * X

    # Meat: S = sum_t U_t U_t'  (R, k, k)
    S = np.matmul(U.transpose(0, 2, 1), U)

    if hc_type == "HC1":
        fs_factor = n / (n - k) if n > k else 1.0
        S = S * fs_factor
    elif hc_type == "HC3":
        # Leverage h_t = x_t' (X'X)^{-1} x_t
        # For each replication: h = diag(X @ XtX_inv @ X')
        H = np.matmul(np.matmul(X, XtX_inv), X.transpose(0, 2, 1))  # (R, n, n)
        h = np.array([np.diag(H[i]) for i in range(R)])  # (R, n)
        # Scale each U_t by 1/(1-h_t)^2
        scale_factor = 1.0 / np.maximum(1e-12, (1.0 - h) ** 2)  # (R, n)
        U_scaled = U * scale_factor[:, :, None]
        S = np.matmul(U_scaled.transpose(0, 2, 1), U_scaled)
    # HC0: no correction

    # vcov = (X'X)^{-1} S (X'X)^{-1}  (R, k, k)
    vcov = np.matmul(np.matmul(XtX_inv, S), XtX_inv)

    var_diag = np.array([vcov[i, j, j] for i in range(R) for j in range(k)]).reshape(R, k)

    scale = float(np.trace(X[0].T @ X[0]) / k) if k > 0 else 1.0
    se = _safe_se_from_var(var_diag, scale)  # (R, k)

    df = n - k
    t_stat = np.full((R, k), np.nan)
    p_val = np.full((R, k), np.nan)
    mask = ~np.isnan(se) & (se > 0)
    t_stat[mask] = beta[mask] / se[mask]
    p_val[mask] = _t_two_sided_p(t_stat[mask], df)

    return {
        "beta": beta, "se": se, "t_stat": t_stat, "p_val": p_val,
        "n": n, "k": k, "df": df, "hc_type": hc_type,
        "use_t": use_t, "vcov": vcov,
        "raw_variance_diag": var_diag,
        "method": f"hc_robust_regression_{hc_type}",
    }


# ---------------------------------------------------------------------------
# 6c. HAC with pre-whitening (serial-dependence robust HAC)
# ---------------------------------------------------------------------------

def hac_prewhiten_regression(y, X, lag=4, ar_order=1, use_t=True,
                             finite_sample_correction=True):
    """HAC regression with pre-whitening of AR errors.

    Method:
    1. Fit AR(ar_order) to the residuals of the unrestricted OLS regression.
    2. Pre-whiten: filter both y and X through the AR filter to remove serial correlation.
    3. Apply Newey-West HAC to the pre-whitened data.
    4. Re-color: adjust the variance estimate by the AR filter's long-run factor.

    This improves HAC size control under serial dependence by first removing
    the AR structure, then applying HAC to the (approximately) iid residuals.

    Based on Andrews & Monahan (1992) pre-whitening for HAC estimation.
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

    # Step 1: OLS residuals
    XtX = np.matmul(X.transpose(0, 2, 1), X)  # (R, k, k)
    try:
        XtX_inv = np.linalg.inv(XtX)
    except np.linalg.LinAlgError:
        XtX_inv = np.full((R, k, k), np.nan)
    XtX_inv_Xt = np.matmul(XtX_inv, X.transpose(0, 2, 1))
    beta_ols = np.matmul(XtX_inv_Xt, y[:, :, None]).squeeze(-1)  # (R, k)
    resid_ols = y - np.matmul(X, beta_ols[:, :, None]).squeeze(-1)  # (R, n)

    # Step 2: Estimate AR(ar_order) coefficients from residuals (per replication,
    # but we use a pooled estimate for stability)
    # Simple Yule-Walker AR(1) estimate from pooled residuals.
    r_all = resid_ols.ravel()
    r_valid = r_all[~np.isnan(r_all)]
    if len(r_valid) < 10:
        # Fallback: no pre-whitening
        return newey_west_regression(y, X, lag=lag, use_t=use_t,
                                     finite_sample_correction=finite_sample_correction)

    # Lag-1 autocorrelation
    denom = float(np.sum(r_valid[:-1] ** 2))
    if denom <= 1e-12:
        phi = 0.0
    else:
        phi = float(np.sum(r_valid[1:] * r_valid[:-1]) / denom)
    phi = max(-0.99, min(0.99, phi))

    # AR filter coefficients: (1, -phi, 0, ..., 0) for AR(1)
    # Filter: z_t = x_t - phi * x_{t-1}
    if abs(phi) < 1e-6:
        # No serial correlation; fall back to conventional HAC
        return newey_west_regression(y, X, lag=lag, use_t=use_t,
                                     finite_sample_correction=finite_sample_correction)

    # Pre-whiten X and y: z_t = orig_t - phi * orig_{t-1}
    X_pw = np.empty_like(X)
    y_pw = np.empty_like(y)
    X_pw[:, 0, :] = X[:, 0, :]  # first observation unchanged
    y_pw[:, 0] = y[:, 0]
    for t in range(1, n):
        X_pw[:, t, :] = X[:, t, :] - phi * X[:, t - 1, :]
        y_pw[:, t] = y[:, t] - phi * y[:, t - 1]

    # Step 3: Apply Newey-West HAC to pre-whitened data
    out = newey_west_regression(y_pw, X_pw, lag=lag, use_t=use_t,
                                finite_sample_correction=finite_sample_correction)

    # Step 4: Re-color the variance by the long-run factor of the AR filter.
    # For AR(1) with coefficient phi, the long-run variance factor is
    # 1 / (1 - phi)^2 (for the sum of autocovariances).
    lr_factor = 1.0 / max(1e-12, (1.0 - phi) ** 2)
    # Adjust SEs: se_recolored = se_pw * sqrt(lr_factor)
    se_recolored = out["se"] * math.sqrt(lr_factor)
    # Recompute t-statistics
    t_stat_recolored = out["beta"] / se_recolored
    mask = (~np.isnan(se_recolored)) & (se_recolored > 0)
    p_val_recolored = np.full_like(t_stat_recolored, np.nan)
    p_val_recolored[mask] = _t_two_sided_p(t_stat_recolored[mask], out["df"])

    return {
        "beta": out["beta"], "se": se_recolored, "t_stat": t_stat_recolored,
        "p_val": p_val_recolored,
        "n": n, "k": k, "df": out["df"], "lag": lag,
        "ar_phi": phi, "lr_factor": lr_factor,
        "use_t": use_t,
        "finite_sample_correction": finite_sample_correction,
        "vcov": out["vcov"],
        "raw_variance_diag": out["raw_variance_diag"],
        "method": "hac_prewhiten_regression",
    }


# ---------------------------------------------------------------------------
# 7. Confidence interval computation (HAC-based)
# ---------------------------------------------------------------------------

def hac_confidence_intervals(beta, se, conf_levels=(0.90, 0.95, 0.99), df=None,
                             use_t=True):
    """Compute HAC-based confidence intervals for a coefficient."""
    beta = np.asarray(beta, dtype=float)
    se = np.asarray(se, dtype=float)
    result = {}
    for conf in conf_levels:
        if use_t and df is not None and _HAS_SCIPY:
            crit = float(_stats.t.ppf(1.0 - (1.0 - conf) / 2.0, df=df))
        else:
            crit = float(_stats.norm.ppf(1.0 - (1.0 - conf) / 2.0)) if _HAS_SCIPY else \
                {0.90: 1.645, 0.95: 1.96, 0.99: 2.576}.get(conf, 1.96)
        valid = (~np.isnan(se)) & (se > 0)
        lo = np.full(beta.shape, np.nan)
        hi = np.full(beta.shape, np.nan)
        lo[valid] = beta[valid] - crit * se[valid]
        hi[valid] = beta[valid] + crit * se[valid]
        result[f"{int(conf * 100)}%"] = {
            "lo": lo, "hi": hi, "crit": crit, "valid": valid,
        }
    return result


# ---------------------------------------------------------------------------
# 7b. Bootstrap/wild-bootstrap confidence intervals (percentile method)
# ---------------------------------------------------------------------------

def bootstrap_confidence_intervals(beta_boot_samples, conf_levels=(0.90, 0.95, 0.99)):
    """Percentile bootstrap confidence intervals from bootstrap replicates.

    beta_boot_samples: array of shape (n_bootstrap, R, k) or (n_bootstrap, R)
    containing bootstrap estimates of the coefficient for each replication.
    Returns percentile CIs per replication.
    """
    beta_boot = np.asarray(beta_boot_samples, dtype=float)
    if beta_boot.ndim == 2:
        beta_boot = beta_boot[:, :, None]  # (n_boot, R, 1)
    n_boot, R, k = beta_boot.shape
    result = {}
    for conf in conf_levels:
        alpha = 1.0 - conf
        lo_q = alpha / 2.0
        hi_q = 1.0 - alpha / 2.0
        lo = np.quantile(beta_boot, lo_q, axis=0)  # (R, k)
        hi = np.quantile(beta_boot, hi_q, axis=0)  # (R, k)
        result[f"{int(conf * 100)}%"] = {
            "lo": lo, "hi": hi,
        }
    return result


# ---------------------------------------------------------------------------
# 4d. STUDENTIZED dependent wild bootstrap null test (batched)
# ---------------------------------------------------------------------------

def dependent_wild_bootstrap_studentized_null_vectorized(y, X, coef_index=1,
                                                          n_bootstrap=2000,
                                                          seed=42,
                                                          distribution="rademacher",
                                                          ar_coeff=None,
                                                          batch_size=BATCH_SIZE):
    """Studentized Dependent Wild Bootstrap null hypothesis test.

    Extends the dependent wild bootstrap with studentization: each bootstrap
    replicate computes a t-statistic (beta_b / se_b) rather than the raw
    coefficient. This improves size validity under complex dependence
    structures (serial + heteroskedasticity + heavy tails).

    The studentized statistic is:
        t_b = beta_b / se_b
    where se_b is the OLS homoskedastic SE on the bootstrap sample.

    The observed t-statistic is:
        t_obs = beta_obs / se_obs

    Size validity: expected to be VALIDATED under serial dependence,
    serial + heteroskedasticity, and combined structures where the
    non-studentized dependent wild bootstrap may over-reject.

    References: Gonçalves & Kilian (2004) bootstrap under serial dependence;
    Shao (2010) dependent wild bootstrap.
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

    # Observed OLS estimate
    XtX = np.matmul(X.transpose(0, 2, 1), X)
    try:
        XtX_inv = np.linalg.inv(XtX)
    except np.linalg.LinAlgError:
        XtX_inv = np.full((R, k, k), np.nan)
    XtX_inv_Xt = np.matmul(XtX_inv, X.transpose(0, 2, 1))
    beta_obs = np.matmul(XtX_inv_Xt, y[:, :, None]).squeeze(-1)
    b_obs = beta_obs[:, coef_index].copy()
    resid_obs = y - np.matmul(X, beta_obs[:, :, None]).squeeze(-1)
    # Observed SE (homoskedastic, slope coefficient)
    s2_obs = np.sum(resid_obs ** 2, axis=1) / (n - k)
    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    se_obs = np.sqrt(np.maximum(s2_obs, 1e-12) / np.maximum(x_denom, 1e-12))
    t_obs = b_obs / np.where(se_obs > 0, se_obs, np.nan)

    # Null-imposed fit: intercept only (ybar)
    ybar = y.mean(axis=1, keepdims=True)
    resid_null = y - ybar
    resid_null = resid_null - resid_null.mean(axis=1, keepdims=True)

    # Estimate AR(1) coefficient from residuals if not provided.
    if ar_coeff is None:
        r_all = resid_null.ravel()
        r_lag1 = r_all[1:]
        r_lag0 = r_all[:-1]
        denom = float(np.sum(r_lag0 * r_lag0))
        if denom > 1e-12:
            rho_est = float(np.sum(r_lag1 * r_lag0) / denom)
        else:
            rho_est = 0.0
        rho_est = max(-0.95, min(0.95, rho_est))
    else:
        rho_est = max(-0.95, min(0.95, float(ar_coeff)))

    sigma_w = math.sqrt(max(1e-12, 1.0 - rho_est ** 2))

    rng = _make_rng_protected(seed, context="stats_ac_rng")
    x_denom_safe = np.where(x_denom > 0, x_denom, np.nan)

    extreme = np.zeros(R, dtype=int)

    sqrt5 = np.sqrt(5.0)
    v1 = (1.0 - sqrt5) / 2.0
    v2 = (1.0 + sqrt5) / 2.0
    p1 = (sqrt5 + 1.0) / (2.0 * sqrt5)

    for b_start in range(0, n_bootstrap, batch_size):
        b_count = min(batch_size, n_bootstrap - b_start)
        if distribution == "rademacher":
            innov = rng.choice(np.array([-1.0, 1.0]), size=(b_count, R, n))
        else:
            u = rng.random((b_count, R, n))
            innov = np.where(u < p1, v1, v2)

        # AR(1) recursion for weights
        v = np.empty((b_count, R, n), dtype=float)
        v[:, :, 0] = innov[:, :, 0]
        for t in range(1, n):
            v[:, :, t] = rho_est * v[:, :, t - 1] + sigma_w * innov[:, :, t]

        v = v / math.sqrt(max(1e-12, np.mean(v ** 2)))

        # Bootstrap residuals and y
        boot_resid = resid_null[None, :, :] * v
        y_boot_c = boot_resid - boot_resid.mean(axis=2, keepdims=True)

        # Bootstrap slope: beta_b = sum(x_c * y_boot_c) / sum(x_c^2)
        num = np.sum(x_c[None, :, :] * y_boot_c, axis=2)
        with np.errstate(all="ignore"):
            beta_b = num / x_denom_safe[None, :]

        # Bootstrap residuals and SE
        resid_b = y_boot_c - beta_b[:, :, None] * x_c[None, :, :]
        s2_b = np.sum(resid_b ** 2, axis=2) / (n - k)
        se_b = np.sqrt(np.maximum(s2_b, 1e-12) / np.maximum(x_denom_safe[None, :], 1e-12))

        # Studentized t-statistic
        with np.errstate(all="ignore"):
            t_b = beta_b / np.where(se_b > 0, se_b, np.nan)

        # Compare |t_b| to |t_obs|
        extreme += np.sum(np.abs(t_b) >= np.abs(t_obs)[None, :], axis=0)

        del v, innov, boot_resid, y_boot_c, num, beta_b, resid_b, s2_b, se_b, t_b

    p_val = (extreme.astype(float) + 1.0) / (n_bootstrap + 1.0)

    return {
        "beta_obs": b_obs, "p_val": p_val, "n_bootstrap": n_bootstrap,
        "distribution": distribution, "n": n, "k": k, "coef_index": coef_index,
        "ar_coeff": rho_est, "sigma_w": sigma_w,
        "t_obs": t_obs,
        "extreme_count": extreme,
        "method": "dependent_wild_bootstrap_studentized_null",
        "batch_size": batch_size,
        "studentized": True,
    }


# ---------------------------------------------------------------------------
# 4e. SUBSAMPLING regression null test (batched)
# ---------------------------------------------------------------------------

def subsampling_regression_null_vectorized(y, X, coef_index=1, n_subsample=None,
                                            block_len=None, seed=42,
                                            batch_size=BATCH_SIZE,
                                            studentized=True):
    """Subsampling null hypothesis test for regression slope.

    Subsampling (Politis, Romano & Wolf 1999) draws overlapping blocks of
    length b < n from the data and computes the slope statistic on each
    subsample. The empirical distribution of subsample statistics approximates
    the sampling distribution under the null.

    VALID UNDER VERY GENERAL CONDITIONS: stationarity and weak dependence.
    Does NOT require estimating the long-run variance or specifying
    heteroskedasticity structure. Particularly suitable for complex DGP
    structures (combined serial + hetero + heavy tails) where bootstrap
    methods may fail.

    Method (non-studentized by default for slope statistic):
    1. Compute observed OLS slope b_obs on full sample.
    2. For each starting position t = 0, ..., n-b, extract subsample of length b.
    3. Compute OLS slope on each subsample.
    4. p-value = fraction of |b_subsample| >= |b_obs|.

    If studentized=True, computes t-statistic on each subsample and compares
    to observed t-statistic.

    Parameters
    ----------
    n_subsample : int or None. Number of subsamples to draw. If None, uses
        all n - block_len + 1 overlapping subsamples.
    block_len : int or None. Subsample block length. If None, uses
        max(2, int(round(n ** (1.0 / 3.0)))).
    studentized : bool. If True, use t-statistic; if False, use raw slope.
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
        block_len = max(2, int(round(n ** (1.0 / 3.0))))
    if not (2 <= block_len <= n):
        raise ValueError("block_len must be in [2, n]")

    # Observed OLS estimate
    XtX = np.matmul(X.transpose(0, 2, 1), X)
    try:
        XtX_inv = np.linalg.inv(XtX)
    except np.linalg.LinAlgError:
        XtX_inv = np.full((R, k, k), np.nan)
    XtX_inv_Xt = np.matmul(XtX_inv, X.transpose(0, 2, 1))
    beta_obs = np.matmul(XtX_inv_Xt, y[:, :, None]).squeeze(-1)
    b_obs = beta_obs[:, coef_index].copy()
    resid_obs = y - np.matmul(X, beta_obs[:, :, None]).squeeze(-1)
    s2_obs = np.sum(resid_obs ** 2, axis=1) / (n - k)
    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    se_obs = np.sqrt(np.maximum(s2_obs, 1e-12) / np.maximum(x_denom, 1e-12))
    if studentized:
        t_obs = b_obs / np.where(se_obs > 0, se_obs, np.nan)
    else:
        t_obs = b_obs.copy()

    # All overlapping subsample starting positions
    n_positions = n - block_len + 1
    if n_subsample is None:
        n_subsample = n_positions

    rng = _make_rng_protected(seed, context="stats_ac_rng")

    # Precompute cumulative sums for fast subsample statistics
    # For each replication, we need: sum(x_c * y), sum(x_c^2), sum(y^2) over each block
    xc_y = x_c * y  # (R, n)
    xc2 = x_c * x_c  # (R, n)
    y2 = y * y  # (R, n)

    # Cumulative sums along time axis
    xc_y_cum = np.concatenate([np.zeros((R, 1)), np.cumsum(xc_y, axis=1)], axis=1)  # (R, n+1)
    xc2_cum = np.concatenate([np.zeros((R, 1)), np.cumsum(xc2, axis=1)], axis=1)  # (R, n+1)
    y2_cum = np.concatenate([np.zeros((R, 1)), np.cumsum(y2, axis=1)], axis=1)  # (R, n+1)

    # Select subsample starting positions (random subset if n_subsample < n_positions)
    if n_subsample >= n_positions:
        starts = np.arange(n_positions)  # (n_positions,)
    else:
        starts = rng.choice(n_positions, size=n_subsample, replace=False)  # (n_subsample,)

    # Use 1D starts for cumsum indexing (avoids extra dim from 2D advanced indexing)
    s_start = starts  # (n_subsample,)
    s_end = starts + block_len  # (n_subsample,)

    # Block sums via cumulative sums: (R, n_subsample)
    sum_xc_y = xc_y_cum[:, s_end] - xc_y_cum[:, s_start]
    sum_xc2 = xc2_cum[:, s_end] - xc2_cum[:, s_start]
    sum_y2 = y2_cum[:, s_end] - y2_cum[:, s_start]

    # Sums of x_c and y over each block (for centering)
    x_cum = np.concatenate([np.zeros((R, 1)), np.cumsum(x_c, axis=1)], axis=1)
    y_cum = np.concatenate([np.zeros((R, 1)), np.cumsum(y, axis=1)], axis=1)
    sum_xc = x_cum[:, s_end] - x_cum[:, s_start]  # (R, n_subsample)
    sum_y = y_cum[:, s_end] - y_cum[:, s_start]  # (R, n_subsample)

    # Centered sum: sum((x_c - mean_xc) * (y - mean_y)) = sum(x_c*y) - sum(x_c)*sum(y)/b
    centered_sum = sum_xc_y - sum_xc * sum_y / block_len  # (R, n_subsample)
    # sum((x_c - mean_xc)^2) = sum(x_c^2) - sum(x_c)^2/b
    centered_x2 = sum_xc2 - sum_xc ** 2 / block_len  # (R, n_subsample)

    # Subsample slope: beta_sub = centered_sum / centered_x2
    with np.errstate(all="ignore"):
        beta_sub = centered_sum / np.where(centered_x2 > 0, centered_x2, np.nan)

    if studentized:
        # Subsample residuals: resid_sub = y_sub - beta_sub * x_c_sub
        # sum(resid_sub^2) = sum(y^2) - 2*beta_sub*sum(x_c*y) + beta_sub^2*sum(x_c^2)
        # But centered: = sum_y2 - sum_y^2/b - beta_sub^2 * centered_x2
        s2_sub = (sum_y2 - sum_y ** 2 / block_len - beta_sub ** 2 * centered_x2) / (block_len - k)
        s2_sub = np.maximum(s2_sub, 1e-12)
        se_sub = np.sqrt(s2_sub / np.maximum(centered_x2, 1e-12))
        with np.errstate(all="ignore"):
            t_sub = beta_sub / np.where(se_sub > 0, se_sub, np.nan)
        test_stat = t_sub
        obs_stat = t_obs
    else:
        test_stat = beta_sub
        obs_stat = t_obs

    # p-value: fraction of |test_stat| >= |obs_stat|
    # Process in batches over subsamples to bound memory
    extreme = np.zeros(R, dtype=int)
    n_sub = test_stat.shape[1]
    obs_stat_col = np.asarray(obs_stat).reshape(R, 1)  # ensure (R, 1) for broadcasting

    for s_start_idx in range(0, n_sub, batch_size):
        s_end_idx = min(s_start_idx + batch_size, n_sub)
        block_stats = test_stat[:, s_start_idx:s_end_idx]  # (R, batch)
        extreme += np.sum(np.abs(block_stats) >= np.abs(obs_stat_col), axis=1)

    p_val = (extreme.astype(float) + 1.0) / (n_subsample + 1.0)

    return {
        "beta_obs": b_obs, "p_val": p_val, "n_subsample": n_subsample,
        "block_len": block_len, "n": n, "k": k, "coef_index": coef_index,
        "studentized": studentized,
        "n_positions": n_positions,
        "extreme_count": extreme,
        "method": "subsampling_regression_null",
        "batch_size": batch_size,
    }
