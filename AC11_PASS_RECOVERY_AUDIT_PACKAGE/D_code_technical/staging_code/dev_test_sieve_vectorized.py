"""
AC-11 Phase 3: AC-N12 sieve bootstrap — vectorized version (DEVELOPMENT ONLY).
Uses scipy.signal.lfilter for fast AR reconstruction.
"""
from __future__ import annotations

import math
import sys
import time

import numpy as np
from scipy import signal

CODE_DIR = r"D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\code"
AC2025_CODE = r"D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code"
for p in (CODE_DIR, AC2025_CODE):
    if p not in sys.path:
        sys.path.insert(0, p)

import dgp_ac
import stats_ac_ci

DEV_SEED = 2026112701
N = 300
N_REP = 5000
CI_LEVELS = [0.90, 0.95, 0.99]

def mc_ci(nominal, n_rep):
    se = math.sqrt(nominal * (1.0 - nominal) / n_rep)
    return nominal - 1.96 * se, nominal + 1.96 * se

MC_CI = {conf: mc_ci(conf, N_REP) for conf in CI_LEVELS}

def derive_dgp_seed(base_seed, tag):
    return (int(base_seed) * 1000003 + int(tag)) % (2**31 - 1)

DGP_TAG = 12

def coverage_from_ci(ci_lo, ci_hi, true_beta):
    ci_lo = np.asarray(ci_lo, dtype=float)
    ci_hi = np.asarray(ci_hi, dtype=float)
    valid = (~np.isnan(ci_lo)) & (~np.isnan(ci_hi)) & (ci_lo <= ci_hi)
    covered = valid & (ci_lo <= true_beta) & (true_beta <= ci_hi)
    return {
        "covered": int(covered.sum()),
        "valid": int(valid.sum()),
        "coverage": float(covered.sum() / valid.sum()) if valid.sum() > 0 else float("nan"),
    }

def fit_ar_coeff(resid_c, order=1):
    """Fit AR(p) to residuals using Yule-Walker (pooled across replications)."""
    n = resid_c.shape[1]
    gamma0 = np.mean(resid_c ** 2)
    if gamma0 <= 1e-12:
        return np.zeros(order)
    Gamma = np.zeros((order, order))
    gamma = np.zeros(order)
    for i in range(order):
        for j in range(order):
            lag = abs(i - j)
            if lag == 0:
                Gamma[i, j] = gamma0
            elif lag < n:
                Gamma[i, j] = np.mean(resid_c[:, lag:] * resid_c[:, :-lag])
            else:
                Gamma[i, j] = 0.0
        lag = i + 1
        if lag < n:
            gamma[i] = np.mean(resid_c[:, lag:] * resid_c[:, :-lag])
        else:
            gamma[i] = 0.0
    try:
        phi = np.linalg.solve(Gamma, gamma)
    except np.linalg.LinAlgError:
        phi = np.zeros(order)
    phi = np.clip(phi, -0.99, 0.99)
    return phi

def ar_forecast(resid_c, phi):
    """Compute pre-whitened innovations: u_t = resid_t - sum(phi_j * resid_{t-j})."""
    n = resid_c.shape[1]
    order = len(phi)
    u_hat = np.empty_like(resid_c)
    for t in range(order):
        u_hat[:, t] = resid_c[:, t]
    for t in range(order, n):
        u_hat[:, t] = resid_c[:, t].copy()
        for j in range(order):
            u_hat[:, t] -= phi[j] * resid_c[:, t - 1 - j]
    return u_hat

def reconstruct_ar_vectorized(u_boot, phi, n):
    """Vectorized AR reconstruction using scipy.signal.lfilter.
    
    u_boot: (b_count, R, n) innovations
    phi: AR coefficients (order,)
    Returns: (b_count, R, n) AR errors
    """
    b_count, R = u_boot.shape[0], u_boot.shape[1]
    order = len(phi)
    
    # For AR(p): eps_t = phi_1 * eps_{t-1} + ... + phi_p * eps_{t-p} + u_t
    # lfilter(b, a, x) where a = [1, -phi_1, -phi_2, ..., -phi_p], b = [1]
    a = np.concatenate([[1.0], -phi])
    b = np.array([1.0])
    
    # Apply along axis 2 (time axis)
    eps_boot = np.empty_like(u_boot)
    for i in range(b_count):
        for r in range(R):
            eps_boot[i, r, :] = signal.lfilter(b, a, u_boot[i, r, :])
    return eps_boot

def reconstruct_ar_vectorized_fast(u_boot, phi, n):
    """Even faster: apply lfilter to all (b_count, R) series at once along axis 2."""
    order = len(phi)
    a = np.concatenate([[1.0], -phi])
    b = np.array([1.0])
    # lfilter along last axis
    eps_boot = signal.lfilter(b, a, u_boot, axis=2)
    return eps_boot

def test_sieve_acn12(ar_order=1, distribution="rademacher", n_bootstrap=2000,
                     use_fast=True, seed=42):
    func = dgp_ac.dgp_AC_N12_combination
    dgp_seed = derive_dgp_seed(seed, DGP_TAG)
    y, X = func(N, N_REP, beta1=0.0, seed=dgp_seed, rho_x=0.5, rho=0.3, df=5.0)
    R, n, k = X.shape

    t_ols = time.time()
    b_obs, se_obs, resid = stats_ac_ci._ols_slope_and_se(y, X, coef_index=1)
    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    x_denom_safe = np.where(x_denom > 0, x_denom, np.nan)

    resid_c = resid - resid.mean(axis=1, keepdims=True)
    phi = fit_ar_coeff(resid_c, order=ar_order)
    u_hat = ar_forecast(resid_c, phi)
    u_hat_c = u_hat - u_hat.mean(axis=1, keepdims=True)
    t_ols_done = time.time() - t_ols

    rng = np.random.default_rng(seed)
    n_boot = n_bootstrap
    batch_size = 100

    sqrt5 = np.sqrt(5.0)
    v1 = (1.0 - sqrt5) / 2.0
    v2 = (1.0 + sqrt5) / 2.0
    p1 = (sqrt5 + 1.0) / (2.0 * sqrt5)

    beta_boot = np.empty((n_boot, R), dtype=float)
    t_boot = np.empty((n_boot, R), dtype=float)

    t_boot_loop = time.time()
    for b_start in range(0, n_boot, batch_size):
        b_count = min(batch_size, n_boot - b_start)
        if distribution == "rademacher":
            v = rng.choice(np.array([-1.0, 1.0]), size=(b_count, R, n))
        else:
            u_rand = rng.random((b_count, R, n))
            v = np.where(u_rand < p1, v1, v2)
        u_boot = u_hat_c[None, :, :] * v

        if use_fast:
            eps_boot = reconstruct_ar_vectorized_fast(u_boot, phi, n)
        else:
            eps_boot = reconstruct_ar_vectorized(u_boot, phi, n)
        
        eps_boot_c = eps_boot - eps_boot.mean(axis=2, keepdims=True)

        num = np.sum(x_c[None, :, :] * eps_boot_c, axis=2)
        beta_b = b_obs[None, :] + num / x_denom_safe[None, :]

        resid_b = eps_boot_c - (beta_b - b_obs[None, :])[:, :, None] * x_c[None, :, :]
        s2_b = np.sum(resid_b ** 2, axis=2) / (n - k)
        s2_b = np.maximum(s2_b, 1e-12)
        se_b = np.sqrt(s2_b / np.maximum(x_denom_safe[None, :], 1e-12))

        with np.errstate(all="ignore"):
            t_b = (beta_b - b_obs[None, :]) / np.where(se_b > 0, se_b, np.nan)

        beta_boot[b_start:b_start + b_count, :] = beta_b
        t_boot[b_start:b_start + b_count, :] = t_b
        del v, u_boot, eps_boot, eps_boot_c, num, beta_b, resid_b, s2_b, se_b, t_b
    t_boot_done = time.time() - t_boot_loop

    ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
        t_boot, b_obs, se_obs, conf_levels=CI_LEVELS)

    results = {}
    for conf in CI_LEVELS:
        key = f"{int(conf * 100)}%"
        cov = coverage_from_ci(ci[key]["lo"], ci[key]["hi"], 0.0)
        mc_lo, mc_hi = MC_CI[conf]
        pass_mc = mc_lo <= cov["coverage"] <= mc_hi
        results[key] = {"coverage": cov["coverage"], "valid": cov["valid"], "pass": pass_mc}

    results["phi"] = phi
    results["t_ols"] = t_ols_done
    results["t_boot"] = t_boot_done
    del y, X
    return results

if __name__ == "__main__":
    print("=" * 80)
    print(f"AC-N12 sieve bootstrap VECTORIZED (n_rep={N_REP})")
    print(f"MC CI: 90%=[{MC_CI[0.90][0]:.4f},{MC_CI[0.90][1]:.4f}], "
          f"95%=[{MC_CI[0.95][0]:.4f},{MC_CI[0.95][1]:.4f}], "
          f"99%=[{MC_CI[0.99][0]:.4f},{MC_CI[0.99][1]:.4f}]")
    print()

    tests = [
        ("AR(1), Rademacher, B=2000, fast", dict(ar_order=1, distribution="rademacher", n_bootstrap=2000, use_fast=True)),
        ("AR(1), Mammen, B=2000, fast", dict(ar_order=1, distribution="mammen", n_bootstrap=2000, use_fast=True)),
        ("AR(2), Rademacher, B=2000, fast", dict(ar_order=2, distribution="rademacher", n_bootstrap=2000, use_fast=True)),
    ]

    for name, params in tests:
        print(f"Test: {name}")
        t0 = time.time()
        try:
            res = test_sieve_acn12(seed=DEV_SEED, **params)
            elapsed = time.time() - t0
            cov_keys = [k for k in res.keys() if k.endswith('%')]
            covs = [f"{res[k]['coverage']:.4f}" for k in sorted(cov_keys, key=lambda k: int(k.rstrip('%')))]
            passes = [res[k]['pass'] for k in sorted(cov_keys, key=lambda k: int(k.rstrip('%')))]
            all_pass = all(passes)
            phi = res['phi']
            phi_str = f"phi={phi:.4f}" if np.isscalar(phi) else f"phi={[round(p,3) for p in phi]}"
            print(f"  {phi_str} | "
                  f"90%={covs[0]} {'P' if passes[0] else 'F'} | "
                  f"95%={covs[1]} {'P' if passes[1] else 'F'} | "
                  f"99%={covs[2]} {'P' if passes[2] else 'F'} | "
                  f"{'PASS_ALL' if all_pass else 'FAIL'} [{elapsed:.1f}s] "
                  f"(ols={res.get('t_ols',0):.1f}s boot={res.get('t_boot',0):.1f}s)")
        except Exception as e:
            elapsed = time.time() - t0
            import traceback
            traceback.print_exc()
            print(f"  ERROR: {e} [{elapsed:.1f}s]")
        print()
