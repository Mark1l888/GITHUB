"""
AC-11 Phase 3: AC-N12 sieve bootstrap refinements (DEVELOPMENT ONLY).

Tests refinements of the sieve/bootstrap with AR pre-whitening:
1. Mammen distribution (vs Rademacher)
2. n_bootstrap = 5000 (vs 2000)
3. AR(2) pre-whitening (vs AR(1))
4. Block sieve bootstrap (resample blocks of x + innovations together)

Target: AC-N12 at n=300, n_rep=5000 (development).
MC CI: 90%=[0.8917,0.9083], 95%=[0.9440,0.9560], 99%=[0.9872,0.9928]
"""
from __future__ import annotations

import math
import sys
import time

import numpy as np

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
    # Autocovariances
    gamma0 = np.mean(resid_c ** 2)
    if gamma0 <= 1e-12:
        return np.zeros(order)
    # Build Yule-Walker system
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
    # Stability: check roots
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

def reconstruct_ar(u_boot, phi, n):
    """Reconstruct AR(p) errors from innovations."""
    b_count, R = u_boot.shape[0], u_boot.shape[1]
    order = len(phi)
    eps_boot = np.empty((b_count, R, n), dtype=float)
    for t in range(order):
        eps_boot[:, :, t] = u_boot[:, :, t]
    for t in range(order, n):
        eps_boot[:, :, t] = u_boot[:, :, t].copy()
        for j in range(order):
            eps_boot[:, :, t] += phi[j] * eps_boot[:, :, t - 1 - j]
    return eps_boot

def test_sieve_acn12(ar_order=1, distribution="rademacher", n_bootstrap=2000,
                     block_sieve=False, block_len=15, seed=42):
    """
    Sieve bootstrap with AR pre-whitening on AC-N12.
    
    If block_sieve=True: resample blocks of (x, u_hat) pairs together to preserve x-persistence.
    """
    func = dgp_ac.dgp_AC_N12_combination
    dgp_seed = derive_dgp_seed(seed, DGP_TAG)
    y, X = func(N, N_REP, beta1=0.0, seed=dgp_seed, rho_x=0.5, rho=0.3, df=5.0)
    R, n, k = X.shape

    # Step 1: Full-sample OLS
    b_obs, se_obs, resid = stats_ac_ci._ols_slope_and_se(y, X, coef_index=1)
    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    x_denom_safe = np.where(x_denom > 0, x_denom, np.nan)

    # Center residuals
    resid_c = resid - resid.mean(axis=1, keepdims=True)

    # Step 2: Fit AR(p) to residuals
    phi = fit_ar_coeff(resid_c, order=ar_order)

    # Step 3: Pre-whitened innovations
    u_hat = ar_forecast(resid_c, phi)
    u_hat_c = u_hat - u_hat.mean(axis=1, keepdims=True)

    # Step 4-7: Bootstrap
    rng = np.random.default_rng(seed)
    n_boot = n_bootstrap
    batch_size = 50 if n_bootstrap >= 5000 else 100

    sqrt5 = np.sqrt(5.0)
    v1 = (1.0 - sqrt5) / 2.0
    v2 = (1.0 + sqrt5) / 2.0
    p1 = (sqrt5 + 1.0) / (2.0 * sqrt5)

    beta_boot = np.empty((n_boot, R), dtype=float)
    t_boot = np.empty((n_boot, R), dtype=float)

    n_blocks = n - block_len + 1
    offsets = np.arange(block_len)[None, None, :]
    n_reps_blocks = int(np.ceil(n / block_len))

    for b_start in range(0, n_boot, batch_size):
        b_count = min(batch_size, n_boot - b_start)

        if block_sieve:
            # Resample blocks of (x_c, u_hat_c) together
            starts = rng.integers(0, n_blocks, size=(b_count, R, n_reps_blocks))
            idx = (starts[:, :, :, None] + offsets[None, :, :, :]).reshape(b_count, R, -1)[:, :, :n]
            idx = np.minimum(idx, n - 1)
            x_boot = np.take_along_axis(x_c[None, :, :], idx, axis=2)
            u_boot_raw = np.take_along_axis(u_hat_c[None, :, :], idx, axis=2)
            # Re-center within block
            x_boot_c = x_boot - x_boot.mean(axis=2, keepdims=True)
            u_boot_raw_c = u_boot_raw - u_boot_raw.mean(axis=2, keepdims=True)
            # Apply wild weights to innovations
            if distribution == "rademacher":
                v = rng.choice(np.array([-1.0, 1.0]), size=(b_count, R, n))
            else:
                u_rand = rng.random((b_count, R, n))
                v = np.where(u_rand < p1, v1, v2)
            u_boot = u_boot_raw_c * v
            # Use bootstrapped x for denominator
            x_denom_b = np.sum(x_boot_c * x_boot_c, axis=2)
            x_denom_b_safe = np.where(x_denom_b > 0, x_denom_b, np.nan)
        else:
            # Independent resampling of innovations (standard sieve)
            if distribution == "rademacher":
                v = rng.choice(np.array([-1.0, 1.0]), size=(b_count, R, n))
            else:
                u_rand = rng.random((b_count, R, n))
                v = np.where(u_rand < p1, v1, v2)
            u_boot = u_hat_c[None, :, :] * v
            x_denom_b_safe = x_denom_safe[None, :]
            x_boot_c = x_c[None, :, :]

        # Reconstruct AR errors
        eps_boot = reconstruct_ar(u_boot, phi, n)
        eps_boot_c = eps_boot - eps_boot.mean(axis=2, keepdims=True)

        # Bootstrap slope
        num = np.sum(x_boot_c * eps_boot_c, axis=2)
        beta_b = b_obs[None, :] + num / x_denom_b_safe

        # Bootstrap SE
        resid_b = eps_boot_c - (beta_b - b_obs[None, :])[:, :, None] * x_boot_c
        s2_b = np.sum(resid_b ** 2, axis=2) / (n - k)
        s2_b = np.maximum(s2_b, 1e-12)
        se_b = np.sqrt(s2_b / np.maximum(x_denom_b_safe, 1e-12))

        # Studentized t-statistic
        with np.errstate(all="ignore"):
            t_b = (beta_b - b_obs[None, :]) / np.where(se_b > 0, se_b, np.nan)

        beta_boot[b_start:b_start + b_count, :] = beta_b
        t_boot[b_start:b_start + b_count, :] = t_b
        del v, u_boot, eps_boot, eps_boot_c, num, beta_b, resid_b, s2_b, se_b, t_b
        if block_sieve:
            del starts, idx, x_boot, u_boot_raw, x_boot_c, u_boot_raw_c, x_denom_b, x_denom_b_safe

    # Step 8: Bootstrap-t CI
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
    del y, X
    return results


def main():
    print("=" * 100)
    print("AC-11 Phase 3: AC-N12 sieve bootstrap refinements (DEVELOPMENT, n_rep=5000)")
    print(f"N={N}, DEV_SEED={DEV_SEED}")
    print()
    print("MC CI (n_rep=5000): 90%=[{:.4f},{:.4f}], 95%=[{:.4f},{:.4f}], 99%=[{:.4f},{:.4f}]".format(
        *MC_CI[0.90], *MC_CI[0.95], *MC_CI[0.99]))
    print()

    tests = [
        ("AR(1), Rademacher, B=2000", dict(ar_order=1, distribution="rademacher", n_bootstrap=2000)),
        ("AR(1), Mammen, B=2000", dict(ar_order=1, distribution="mammen", n_bootstrap=2000)),
        ("AR(1), Rademacher, B=5000", dict(ar_order=1, distribution="rademacher", n_bootstrap=5000)),
        ("AR(2), Rademacher, B=2000", dict(ar_order=2, distribution="rademacher", n_bootstrap=2000)),
        ("AR(1), Rademacher, B=2000, block sieve b=15", dict(ar_order=1, distribution="rademacher", n_bootstrap=2000, block_sieve=True, block_len=15)),
        ("AR(1), Rademacher, B=2000, block sieve b=30", dict(ar_order=1, distribution="rademacher", n_bootstrap=2000, block_sieve=True, block_len=30)),
    ]

    for name, params in tests:
        print(f"Test: {name}")
        print("-" * 80)
        t0 = time.time()
        try:
            res = test_sieve_acn12(seed=DEV_SEED, **params)
            elapsed = time.time() - t0
            covs = [f"{res[key]['coverage']:.4f}" for key in sorted(res.keys(), key=lambda k: int(k.rstrip('%')))]
            passes = [res[key]['pass'] for key in sorted(res.keys(), key=lambda k: int(k.rstrip('%')))]
            all_pass = all(passes)
            phi_str = f"phi={res['phi']}" if isinstance(res['phi'], float) else f"phi={[round(p,3) for p in res['phi']]}"
            print(f"  {phi_str} | "
                  f"90%={covs[0]} {'P' if passes[0] else 'F'} | "
                  f"95%={covs[1]} {'P' if passes[1] else 'F'} | "
                  f"99%={covs[2]} {'P' if passes[2] else 'F'} | "
                  f"{'PASS_ALL' if all_pass else 'FAIL'} [{elapsed:.1f}s]")
        except Exception as e:
            elapsed = time.time() - t0
            print(f"  ERROR: {e} [{elapsed:.1f}s]")
        print()


if __name__ == "__main__":
    main()
