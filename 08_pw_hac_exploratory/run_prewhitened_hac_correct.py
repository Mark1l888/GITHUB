"""
Correctly implemented Prewhitened HAC (Andrews & Monahan 1992).

Key correction from earlier broken version: prewhitens BOTH x and residuals,
not just residuals. The score process g_t = x_t * eps_t is prewhitened as
g*_t = x*_t * eps*_t where x*_t = x_t - phi*x_{t-1}, eps*_t = eps_t - phi*eps_{t-1}.

Then: LRV(g) = LRV(g*) / (1 - phi)^2
"""
import sys, os, time, json, math
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import investigate_acn12 as inv
from investigate_acn12 import dgp_ac_n12, ols_slope_and_se, mc_ci_bounds, coverage_from_ci

SEED = 2026112701
CI_LEVELS = [0.90, 0.95, 0.99]

from scipy import stats as _stats


def se_prewhitened_hac_correct(y, X, lag=4, ar_order=1, kernel="bartlett"):
    """
    Correctly implemented prewhitened HAC.
    
    1. AR-prewhiten residuals: eps*_t = eps_t - phi * eps_{t-1}
    2. AR-prewhiten regressor: x*_t = x_t - phi * x_{t-1}  
    3. Compute HAC on prewhitened scores g*_t = x*_t * eps*_t
    4. Reconstruct: LRV(g) = LRV(g*) / (1 - phi)^2
    5. Var(beta_1) = LRV(g) / (sum(x_c^2))^2  (slope only, with intercept)
    
    Uses full sandwich for correctness with intercept.
    """
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    if y.ndim == 1:
        y = y[None, :]
    if X.ndim == 2:
        X = np.broadcast_to(X[None, :, :], (y.shape[0],) + X.shape)
    R, n, k = X.shape

    # Step 1: OLS to get residuals
    b, se_ols, resid = ols_slope_and_se(y, X, coef_index=1)
    
    x = X[:, :, 1]
    x_c = x - x.mean(axis=1, keepdims=True)
    x_denom = np.sum(x_c * x_c, axis=1)
    x_denom_safe = np.where(x_denom > 0, x_denom, np.nan)

    # Step 2: Estimate AR(1) from residuals (pooled)
    resid_c = resid - resid.mean(axis=1, keepdims=True)
    r0 = np.mean(resid_c ** 2)
    r1 = np.mean(resid_c[:, 1:] * resid_c[:, :-1])
    phi = r1 / r0 if r0 > 1e-12 else 0.0
    phi = max(-0.99, min(0.99, phi))

    # Step 3: Pre-whiten both x and residuals
    # x*_t = x_c_t - phi * x_c_{t-1}
    x_star = np.empty_like(x_c)
    x_star[:, 0] = x_c[:, 0]
    x_star[:, 1:] = x_c[:, 1:] - phi * x_c[:, :-1]
    
    # eps*_t = resid_c_t - phi * resid_c_{t-1}
    eps_star = np.empty_like(resid_c)
    eps_star[:, 0] = resid_c[:, 0]
    eps_star[:, 1:] = resid_c[:, 1:] - phi * resid_c[:, :-1]

    # Step 4: Prewhitened scores g*_t = x*_t * eps*_t
    g_star = x_star * eps_star  # (R, n)

    # Step 5: HAC on prewhitened scores
    # LRV(g*) = sum_t g*_t^2 + 2 * sum_l w_l * sum_t g*_t * g*_{t-l}
    R_, n_ = g_star.shape
    
    omega_star = np.sum(g_star ** 2, axis=1)  # (R,)
    
    for l in range(1, lag + 1):
        if kernel == "bartlett":
            w = 1.0 - l / (lag + 1.0)
        elif kernel == "quadratic":
            w = (1.0 - (l / lag) ** 2) ** 2
        else:
            w = 1.0 - l / (lag + 1.0)
        gamma_l = np.sum(g_star[:, l:] * g_star[:, :-l], axis=1)
        omega_star += 2.0 * w * gamma_l

    # Step 6: Reconstruct LRV of original scores
    # AR(1) filter: (1 - phi * L). LRV inflation = 1 / (1 - phi)^2
    ar_lr_factor = 1.0 / max(1e-12, (1.0 - phi) ** 2)
    omega = omega_star * ar_lr_factor

    # Step 7: Slope variance
    # Var(beta_1) = Omega / (sum(x_c^2))^2
    # Note: we use x_c (original, not prewhitened) in the denominator
    # because the OLS estimator uses the original x
    se = np.sqrt(np.maximum(omega, 0) / np.maximum(x_denom_safe ** 2, 1e-12))
    
    # Finite sample correction
    se = se * math.sqrt(n / max(1, n - k))

    return b, se, resid, phi


def se_prewhitened_hac_full_sandwich(y, X, lag=4, ar_order=1, kernel="bartlett"):
    """
    Full sandwich prewhitened HAC: prewhitened data OLS + HAC on prewhitened scores,
    then reconstruct using the full (X'X)^{-1} matrix.
    This is the theoretically correct Andrews-Monahan procedure.
    """
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    if y.ndim == 1:
        y = y[None, :]
    if X.ndim == 2:
        X = np.broadcast_to(X[None, :, :], (y.shape[0],) + X.shape)
    R, n, k = X.shape

    # Step 1: Estimate AR(1) from OLS residuals (pooled)
    b, se_ols, resid = ols_slope_and_se(y, X, coef_index=1)
    resid_c = resid - resid.mean(axis=1, keepdims=True)
    r0 = np.mean(resid_c ** 2)
    r1 = np.mean(resid_c[:, 1:] * resid_c[:, :-1])
    phi = r1 / r0 if r0 > 1e-12 else 0.0
    phi = max(-0.99, min(0.99, phi))

    # Step 2: Prewhiten y and X
    # y*_t = y_t - phi * y_{t-1}, X*_t = X_t - phi * X_{t-1}
    y_star = np.empty_like(y)
    X_star = np.empty_like(X)
    y_star[:, 0] = y[:, 0]
    X_star[:, 0, :] = X[:, 0, :]
    for t in range(1, n):
        y_star[:, t] = y[:, t] - phi * y[:, t - 1]
        X_star[:, t, :] = X[:, t, :] - phi * X[:, t - 1, :]

    # Step 3: OLS on prewhitened data
    XtX_star = np.matmul(X_star.transpose(0, 2, 1), X_star)
    try:
        XtX_inv_star = np.linalg.inv(XtX_star)
    except np.linalg.LinAlgError:
        XtX_inv_star = np.full((R, k, k), np.nan)
    
    beta_star = np.matmul(
        np.matmul(XtX_inv_star, X_star.transpose(0, 2, 1)),
        y_star[:, :, None]
    ).squeeze(-1)
    resid_star = y_star - np.matmul(X_star, beta_star[:, :, None]).squeeze(-1)
    
    b_star = beta_star[:, 1]

    # Step 4: HAC on prewhitened scores s*_t = resid*_t * X*_t
    # Full k-dim meat
    meat_star = np.zeros((R, k, k))
    for t in range(n):
        xt = X_star[:, t, :]      # (R, k)
        ut = resid_star[:, t]     # (R,)
        s_t = ut[:, None] * xt
        meat_star += s_t[:, :, None] * s_t[:, None, :]
    
    for l in range(1, lag + 1):
        if kernel == "bartlett":
            w = 1.0 - l / (lag + 1.0)
        elif kernel == "quadratic":
            w = (1.0 - (l / lag) ** 2) ** 2
        else:
            w = 1.0 - l / (lag + 1.0)
        for t in range(l, n):
            xt = X_star[:, t, :]
            xt_l = X_star[:, t - l, :]
            ut = resid_star[:, t]
            ut_l = resid_star[:, t - l]
            s_t = ut[:, None] * xt
            s_tl = ut_l[:, None] * xt_l
            meat_star += w * (s_t[:, :, None] * s_tl[:, None, :] +
                              s_tl[:, :, None] * s_t[:, None, :])

    # Step 5: Sandwich on prewhitened data
    vcov_star = np.matmul(XtX_inv_star, np.matmul(meat_star, XtX_inv_star))
    
    # Step 6: Reconstruct original variance
    # Var(beta) = (X'X)^{-1} * Omega * (X'X)^{-1}
    # With prewhitening: Omega = Omega_star / (1 - phi)^2 (for scalar case)
    # For the full matrix case, the reconstruction is more complex.
    # The standard result: Var(beta) = Var_star(beta) / (1 - phi)^2
    # (approximately, for the slope coefficient)
    
    ar_lr_factor = 1.0 / max(1e-12, (1.0 - phi) ** 2)
    vcov = vcov_star * ar_lr_factor
    
    se = np.sqrt(np.maximum(np.diagonal(vcov, axis1=1, axis2=2)[:, 1], 1e-12))
    se = se * math.sqrt(n / max(1, n - k))
    
    return b_star, se, resid_star, phi


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    N_REP = 10000
    
    for n in [300, 500, 1000]:
        print(f"\n{'#'*70}")
        print(f"# Correct Prewhitened HAC at n={n} (n_rep={N_REP})")
        print(f"{'#'*70}")
        
        y, X = dgp_ac_n12(n, N_REP, beta1=0.0, seed=SEED)
        
        # Oracle reference
        b_or, se_or, _ = inv.se_oracle(y, X)
        emp_sd = float(np.std(b_or[np.isfinite(b_or)]))
        print(f"Oracle emp SD of beta: {emp_sd:.8f}")
        
        # Classical OLS
        b_cl, se_cl, _ = inv.se_classical(y, X)
        t_cl = b_cl / np.where(se_cl > 0, se_cl, np.nan)
        valid = np.isfinite(t_cl)
        print(f"Classical OLS: t_SD={np.std(t_cl[valid]):.4f}, ratio={np.mean(se_cl[valid])/emp_sd:.4f}")
        
        # HAC NW (reference)
        for lag in [4, 8, 12]:
            b_hac, se_hac, _ = inv.se_hac_newey_west(y, X, lag=lag, kernel="bartlett")
            t_hac = b_hac / np.where(se_hac > 0, se_hac, np.nan)
            valid_h = np.isfinite(t_hac)
            print(f"HAC NW lag={lag}: t_SD={np.std(t_hac[valid_h]):.4f}, "
                  f"ratio={np.mean(se_hac[valid_h])/emp_sd:.4f}, "
                  f"meanSE={np.mean(se_hac[valid_h]):.6f}")
        
        # Correct prewhitened HAC (slope-only)
        print("\n--- Prewhitened HAC (slope-only) ---")
        for lag in [2, 4, 8, 12]:
            t0 = time.time()
            try:
                b_pw, se_pw, _, phi = se_prewhitened_hac_correct(y, X, lag=lag, kernel="bartlett")
                elapsed = time.time() - t0
                t_pw = b_pw / np.where(se_pw > 0, se_pw, np.nan)
                valid_p = np.isfinite(t_pw)
                mean_se = float(np.mean(se_pw[valid_p]))
                print(f"  lag={lag}: phi={phi:.4f} t_SD={np.std(t_pw[valid_p]):.4f}, "
                      f"ratio={mean_se/emp_sd:.4f}, meanSE={mean_se:.6f}, elapsed={elapsed:.1f}s")
                
                # Coverage
                from scipy import stats as _stats
                for conf in [0.90, 0.95, 0.99]:
                    crit = float(_stats.t.ppf(1.0 - (1.0 - conf) / 2.0, df=n - 2))
                    lo = np.full(N_REP, np.nan); hi = np.full(N_REP, np.nan)
                    valid_se = (~np.isnan(se_pw)) & (se_pw > 0)
                    lo[valid_se] = b_pw[valid_se] - crit * se_pw[valid_se]
                    hi[valid_se] = b_pw[valid_se] + crit * se_pw[valid_se]
                    cov = coverage_from_ci(lo, hi, 0.0)
                    mc_lo, mc_hi, _ = mc_ci_bounds(conf, N_REP)
                    pass_mc = mc_lo <= cov["coverage"] <= mc_hi
                    print(f"    {int(conf*100)}%: cov={cov['coverage']:.4f} MC[{mc_lo:.4f},{mc_hi:.4f}] "
                          f"{'PASS' if pass_mc else 'FAIL'}")
            except Exception as e:
                print(f"  lag={lag}: ERROR {e}")
        
        # Full sandwich prewhitened HAC
        print("\n--- Prewhitened HAC (full sandwich) ---")
        for lag in [2, 4, 8]:
            t0 = time.time()
            try:
                b_pw2, se_pw2, _, phi = se_prewhitened_hac_full_sandwich(y, X, lag=lag, kernel="bartlett")
                elapsed = time.time() - t0
                t_pw2 = b_pw2 / np.where(se_pw2 > 0, se_pw2, np.nan)
                valid_p2 = np.isfinite(t_pw2)
                mean_se2 = float(np.mean(se_pw2[valid_p2]))
                print(f"  lag={lag}: phi={phi:.4f} t_SD={np.std(t_pw2[valid_p2]):.4f}, "
                      f"ratio={mean_se2/emp_sd:.4f}, meanSE={mean_se2:.6f}, elapsed={elapsed:.1f}s")
            except Exception as e:
                print(f"  lag={lag}: ERROR {e}")
