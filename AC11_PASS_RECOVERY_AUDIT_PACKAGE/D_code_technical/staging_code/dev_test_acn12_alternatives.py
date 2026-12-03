"""
AC-11 Phase 3: AC-N12 statistical blocker investigation (DEVELOPMENT ONLY).

AC-N12 = Combined: AR(1) x (rho_x=0.5) + AR(1) errors (rho=0.3) +
         x-dependent heteroskedasticity (sigma_t = 0.5 + 0.5|x_t|) +
         heavy-tailed t(5) innovations.

Tests theoretically justified alternatives:
1. Studentized subsampling with b = 15, 20, 25, 30 on AC-N12
2. Block bootstrap studentized CI with b = 15, 20, 30 on AC-N12
3. Sieve/bootstrap with AR(1) pre-whitening on AC-N12
4. Self-normalized CI on AC-N12

Uses DEVELOPMENT seed 2026112701 only — NOT confirmation seeds.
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
N_REP = 5000  # Development — medium precision
CI_LEVELS = [0.90, 0.95, 0.99]

def mc_ci(nominal, n_rep):
    se = math.sqrt(nominal * (1.0 - nominal) / n_rep)
    return nominal - 1.96 * se, nominal + 1.96 * se

MC_CI = {conf: mc_ci(conf, N_REP) for conf in CI_LEVELS}

def derive_dgp_seed(base_seed, tag):
    return (int(base_seed) * 1000003 + int(tag)) % (2**31 - 1)

DGP_TAG = {"AC-N12": 12}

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


def test_subs_acn12(block_len, seed):
    """Studentized subsampling CI on AC-N12."""
    func = dgp_ac.dgp_AC_N12_combination
    dgp_seed = derive_dgp_seed(seed, DGP_TAG["AC-N12"])
    y, X = func(N, N_REP, beta1=0.0, seed=dgp_seed, rho_x=0.5, rho=0.3, df=5.0)

    out = stats_ac_ci.subsampling_studentized_ci_samples(
        y, X, coef_index=1, block_len=block_len, seed=seed, batch_size=100)
    ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
        out["stat_boot"], out["beta_obs"], out["se_obs"],
        conf_levels=CI_LEVELS)

    results = {}
    for conf in CI_LEVELS:
        key = f"{int(conf * 100)}%"
        cov = coverage_from_ci(ci[key]["lo"], ci[key]["hi"], 0.0)
        mc_lo, mc_hi = MC_CI[conf]
        pass_mc = mc_lo <= cov["coverage"] <= mc_hi
        results[key] = {"coverage": cov["coverage"], "valid": cov["valid"], "pass": pass_mc}

    del y, X
    return results


def test_block_bs_acn12(block_len, seed):
    """Block bootstrap studentized CI on AC-N12."""
    func = dgp_ac.dgp_AC_N12_combination
    dgp_seed = derive_dgp_seed(seed, DGP_TAG["AC-N12"])
    y, X = func(N, N_REP, beta1=0.0, seed=dgp_seed, rho_x=0.5, rho=0.3, df=5.0)

    out = stats_ac_ci.block_bootstrap_studentized_ci_samples(
        y, X, coef_index=1, n_bootstrap=2000, block_len=block_len, seed=seed, batch_size=100)
    ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
        out["t_boot"], out["beta_obs"], out["se_obs"],
        conf_levels=CI_LEVELS)

    results = {}
    for conf in CI_LEVELS:
        key = f"{int(conf * 100)}%"
        cov = coverage_from_ci(ci[key]["lo"], ci[key]["hi"], 0.0)
        mc_lo, mc_hi = MC_CI[conf]
        pass_mc = mc_lo <= cov["coverage"] <= mc_hi
        results[key] = {"coverage": cov["coverage"], "valid": cov["valid"], "pass": pass_mc}

    del y, X
    return results


def test_sieve_bootstrap_acn12(ar_order=1, seed=42, n_bootstrap=2000):
    """
    Sieve bootstrap with AR pre-whitening on AC-N12.
    
    1. Fit OLS: y = beta0 + beta1*x + eps
    2. Fit AR(p) to residuals: eps_t = sum(phi_j * eps_{t-j}) + u_t
    3. Compute pre-whitened innovations u_hat
    4. Bootstrap u* with wild weights (Rademacher)
    5. Reconstruct eps* recursively: eps*_t = sum(phi_j * eps*_{t-j}) + u*_t
    6. y*_t = beta0_hat + beta1_hat * x_t + eps*_t
    7. Re-estimate beta on y*, compute studentized t-statistic
    8. Bootstrap-t CI
    
    Returns per-conf-level coverage.
    """
    func = dgp_ac.dgp_AC_N12_combination
    dgp_seed = derive_dgp_seed(seed, DGP_TAG["AC-N12"])
    y, X = func(N, N_REP, beta1=0.0, seed=dgp_seed, rho_x=0.5, rho=0.3, df=5.0)
    R, n, k = X.shape

    # Step 1: Full-sample OLS
    b_obs, se_obs, resid = stats_ac_ci._ols_slope_and_se(y, X, coef_index=1)
    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    x_denom_safe = np.where(x_denom > 0, x_denom, np.nan)

    # Step 2: Fit AR(1) to residuals (pooled across replications)
    # Use simple Yule-Walker on mean residuals
    resid_mean = resid.mean(axis=0)  # (n,)
    # Center residuals
    resid_c = resid - resid.mean(axis=1, keepdims=True)

    # Estimate AR(1) coefficient from residuals (using lag-1 autocovariance)
    r0 = np.mean(resid_c ** 2)
    r1 = np.mean(resid_c[:, 1:] * resid_c[:, :-1])
    phi = r1 / r0 if r0 > 1e-12 else 0.0
    phi = max(-0.99, min(0.99, phi))

    # Step 3: Pre-whitened innovations
    # u_hat_t = resid_t - phi * resid_{t-1}
    u_hat = np.empty_like(resid_c)
    u_hat[:, 0] = resid_c[:, 0]  # first observation
    u_hat[:, 1:] = resid_c[:, 1:] - phi * resid_c[:, :-1]
    u_hat_c = u_hat - u_hat.mean(axis=1, keepdims=True)

    # Step 4-7: Bootstrap
    rng = np.random.default_rng(seed)
    n_boot = n_bootstrap
    batch_size = 100

    beta_boot = np.empty((n_boot, R), dtype=float)
    t_boot = np.empty((n_boot, R), dtype=float)

    sqrt5 = np.sqrt(5.0)
    v1 = (1.0 - sqrt5) / 2.0
    v2 = (1.0 + sqrt5) / 2.0
    p1 = (sqrt5 + 1.0) / (2.0 * sqrt5)

    for b_start in range(0, n_boot, batch_size):
        b_count = min(batch_size, n_boot - b_start)
        # Wild weights for innovations
        u_rand = rng.random((b_count, R, n))
        v = np.where(u_rand < p1, v1, v2)
        u_boot = u_hat_c[None, :, :] * v  # (b_count, R, n)

        # Reconstruct AR(1) errors: eps*_t = phi * eps*_{t-1} + u*_t
        eps_boot = np.empty((b_count, R, n), dtype=float)
        eps_boot[:, :, 0] = u_boot[:, :, 0]
        for t in range(1, n):
            eps_boot[:, :, t] = phi * eps_boot[:, :, t - 1] + u_boot[:, :, t]
        eps_boot_c = eps_boot - eps_boot.mean(axis=2, keepdims=True)

        # Bootstrap slope: beta_b = b_obs + sum(x_c * eps*) / sum(x_c^2)
        num = np.sum(x_c[None, :, :] * eps_boot_c, axis=2)  # (b_count, R)
        beta_b = b_obs[None, :] + num / x_denom_safe[None, :]

        # Bootstrap SE: residual variance from bootstrap fit
        resid_b = eps_boot_c - (beta_b - b_obs[None, :])[:, :, None] * x_c[None, :, :]
        s2_b = np.sum(resid_b ** 2, axis=2) / (n - k)
        s2_b = np.maximum(s2_b, 1e-12)
        se_b = np.sqrt(s2_b / np.maximum(x_denom_safe[None, :], 1e-12))

        # Studentized t-statistic: t_b = (beta_b - b_obs) / se_b
        with np.errstate(all="ignore"):
            t_b = (beta_b - b_obs[None, :]) / np.where(se_b > 0, se_b, np.nan)

        beta_boot[b_start:b_start + b_count, :] = beta_b
        t_boot[b_start:b_start + b_count, :] = t_b
        del v, u_boot, eps_boot, eps_boot_c, num, beta_b, resid_b, s2_b, se_b, t_b

    # Step 8: Bootstrap-t CI
    ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
        t_boot, b_obs, se_obs, conf_levels=CI_LEVELS)

    results = {}
    for conf in CI_LEVELS:
        key = f"{int(conf * 100)}%"
        cov = coverage_from_ci(ci[key]["lo"], ci[key]["hi"], 0.0)
        mc_lo, mc_hi = MC_CI[conf]
        pass_mc = mc_lo <= cov["coverage"] <= mc_hi
        results[key] = {"coverage": cov["coverage"], "valid": cov["valid"], "pass": pass_mc,
                        "phi": phi}

    del y, X
    return results


def test_self_normalized_acn12(seed=42):
    """
    Self-normalized CI for regression slope.
    
    The self-normalized statistic: S_n = (sum x_t * eps_t) / sqrt(sum x_t^2 * eps_t^2)
    
    Under weak conditions (finite variance, some mixing conditions), S_n -> N(0,1).
    The CI is constructed by inverting the self-normalized test:
    For each candidate beta0, compute S_n(beta0) = sum(x_t * (y_t - beta0*x_t)) / sqrt(sum(x_t^2 * (y_t - beta0*x_t)^2))
    Reject if |S_n(beta0)| > z_{1-alpha/2}
    
    CI = {beta0 : |S_n(beta0)| <= z_{1-alpha/2}}
    
    For the slope with intercept, we use demeaned variables.
    """
    func = dgp_ac.dgp_AC_N12_combination
    dgp_seed = derive_dgp_seed(seed, DGP_TAG["AC-N12"])
    y, X = func(N, N_REP, beta1=0.0, seed=dgp_seed, rho_x=0.5, rho=0.3, df=5.0)
    R, n, k = X.shape

    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)

    # For self-normalized CI, we invert the test over a grid of beta0 values
    # First get OLS estimate and SE for the grid center
    b_obs, se_obs, resid = stats_ac_ci._ols_slope_and_se(y, X, coef_index=1)

    results = {}
    z_crit = {0.90: 1.645, 0.95: 1.96, 0.99: 2.576}

    for conf in CI_LEVELS:
        key = f"{int(conf * 100)}%"
        z = z_crit[conf]
        ci_lo = np.full(R, np.nan)
        ci_hi = np.full(R, np.nan)

        for r in range(R):
            b_o = b_obs[r]
            s_o = se_obs[r]
            if not np.isfinite(b_o) or not np.isfinite(s_o) or s_o <= 0:
                continue

            # Grid around beta_obs
            grid_halfwidth = 4.0 * s_o
            grid = np.linspace(b_o - grid_halfwidth, b_o + grid_halfwidth, 41)

            xc_r = x_c[r]
            y_r = y[r]

            accepted = []
            for beta0 in grid:
                # Residuals under H0: beta1 = beta0
                # y - beta0*x = (y - b_obs*x) + (b_obs - beta0)*x
                # = resid_r + (b_obs - beta0) * x_r
                # Using demeaned: x_c * (y - beta0*x) = x_c*y - beta0*x_c*x
                # But we need residuals from the restricted fit
                # For self-normalization, we use the OLS residuals under H0
                # y* = y - beta0*x (impose H0), then compute self-normalized stat
                y_star = y_r - beta0 * x[r]
                y_star_c = y_star - y_star.mean()
                xc_y_star = xc_r * y_star_c
                numerator = np.sum(xc_y_star)
                denominator = np.sqrt(np.sum(xc_r ** 2 * y_star_c ** 2))

                if denominator > 1e-12:
                    s_n = numerator / denominator
                    if abs(s_n) <= z:
                        accepted.append(beta0)

            if len(accepted) > 0:
                ci_lo[r] = min(accepted)
                ci_hi[r] = max(accepted)

        cov = coverage_from_ci(ci_lo, ci_hi, 0.0)
        mc_lo, mc_hi = MC_CI[conf]
        pass_mc = mc_lo <= cov["coverage"] <= mc_hi
        results[key] = {"coverage": cov["coverage"], "valid": cov["valid"], "pass": pass_mc}

    del y, X
    return results


def main():
    print("=" * 100)
    print("AC-11 Phase 3: AC-N12 blocker investigation (DEVELOPMENT, n_rep=5000)")
    print(f"N={N}, DEV_SEED={DEV_SEED}")
    print()
    print("MC CI (n_rep=5000): 90%=[{:.4f},{:.4f}], 95%=[{:.4f},{:.4f}], 99%=[{:.4f},{:.4f}]".format(
        *MC_CI[0.90], *MC_CI[0.95], *MC_CI[0.99]))
    print()

    # Test 1: Studentized subsampling with various b
    print("Test 1: Studentized subsampling on AC-N12")
    print("-" * 80)
    for b in [15, 20, 25, 30]:
        t0 = time.time()
        res = test_subs_acn12(b, DEV_SEED)
        elapsed = time.time() - t0
        covs = [f"{res[key]['coverage']:.4f}" for key in sorted(res.keys(), key=lambda k: int(k.rstrip('%')))]
        passes = [res[key]['pass'] for key in sorted(res.keys(), key=lambda k: int(k.rstrip('%')))]
        all_pass = all(passes)
        print(f"  b={b:3d} | 90%={covs[0]} {'P' if passes[0] else 'F'} | "
              f"95%={covs[1]} {'P' if passes[1] else 'F'} | "
              f"99%={covs[2]} {'P' if passes[2] else 'F'} | "
              f"{'PASS_ALL' if all_pass else 'FAIL'} [{elapsed:.1f}s]")

    # Test 2: Block bootstrap studentized CI
    print()
    print("Test 2: Block bootstrap studentized CI on AC-N12")
    print("-" * 80)
    for b in [15, 20, 30]:
        t0 = time.time()
        res = test_block_bs_acn12(b, DEV_SEED)
        elapsed = time.time() - t0
        covs = [f"{res[key]['coverage']:.4f}" for key in sorted(res.keys(), key=lambda k: int(k.rstrip('%')))]
        passes = [res[key]['pass'] for key in sorted(res.keys(), key=lambda k: int(k.rstrip('%')))]
        all_pass = all(passes)
        print(f"  b={b:3d} | 90%={covs[0]} {'P' if passes[0] else 'F'} | "
              f"95%={covs[1]} {'P' if passes[1] else 'F'} | "
              f"99%={covs[2]} {'P' if passes[2] else 'F'} | "
              f"{'PASS_ALL' if all_pass else 'FAIL'} [{elapsed:.1f}s]")

    # Test 3: Sieve bootstrap with AR pre-whitening
    print()
    print("Test 3: Sieve bootstrap (AR pre-whitening + wild weights) on AC-N12")
    print("-" * 80)
    t0 = time.time()
    res = test_sieve_bootstrap_acn12(ar_order=1, seed=DEV_SEED)
    elapsed = time.time() - t0
    covs = [f"{res[key]['coverage']:.4f}" for key in sorted(res.keys(), key=lambda k: int(k.rstrip('%')))]
    passes = [res[key]['pass'] for key in sorted(res.keys(), key=lambda k: int(k.rstrip('%')))]
    all_pass = all(passes)
    print(f"  AR(1) phi={res['90%'].get('phi', 'N/A'):.4f} | "
          f"90%={covs[0]} {'P' if passes[0] else 'F'} | "
          f"95%={covs[1]} {'P' if passes[1] else 'F'} | "
          f"99%={covs[2]} {'P' if passes[2] else 'F'} | "
          f"{'PASS_ALL' if all_pass else 'FAIL'} [{elapsed:.1f}s]")

    # Test 4: Self-normalized CI
    print()
    print("Test 4: Self-normalized CI on AC-N12")
    print("-" * 80)
    t0 = time.time()
    res = test_self_normalized_acn12(DEV_SEED)
    elapsed = time.time() - t0
    covs = [f"{res[key]['coverage']:.4f}" for key in sorted(res.keys(), key=lambda k: int(k.rstrip('%')))]
    passes = [res[key]['pass'] for key in sorted(res.keys(), key=lambda k: int(k.rstrip('%')))]
    all_pass = all(passes)
    print(f"  Self-normalized | "
          f"90%={covs[0]} {'P' if passes[0] else 'F'} | "
          f"95%={covs[1]} {'P' if passes[1] else 'F'} | "
          f"99%={covs[2]} {'P' if passes[2] else 'F'} | "
          f"{'PASS_ALL' if all_pass else 'FAIL'} [{elapsed:.1f}s]")


if __name__ == "__main__":
    main()
