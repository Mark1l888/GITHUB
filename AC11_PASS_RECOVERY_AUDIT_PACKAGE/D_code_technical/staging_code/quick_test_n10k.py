"""
Quick test: AC-N1 with n_rep=10,000, block bootstrap studentized CI.
"""
import sys, time
sys.path.insert(0, r'D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\code')
sys.path.insert(0, r'D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code')

import dgp_ac, stats_ac_ci, stats_ac

N = 300
N_REP = 10000
N_BOOT = 2000
seed = 2026112701

print("Generating AC-N1 data (n_rep=10000)...")
t0 = time.time()
y, X = dgp_ac.dgp_AC_N1_iid(N, N_REP, beta1=0.0, seed=seed)
print(f"  Data: {time.time()-t0:.1f}s")

print("Running block bootstrap studentized (n_bootstrap=2000)...")
t0 = time.time()
out = stats_ac_ci.block_bootstrap_studentized_ci_samples(
    y, X, coef_index=1, n_bootstrap=N_BOOT, block_len=11, seed=seed, batch_size=100)
print(f"  Bootstrap: {time.time()-t0:.1f}s")

print("Computing bootstrap-t CI and coverage...")
t0 = time.time()
ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
    out["t_boot"], out["beta_obs"], out["se_obs"], conf_levels=[0.90, 0.95, 0.99])
for conf in [0.90, 0.95, 0.99]:
    key = f"{int(conf*100)}%"
    ci_lo = ci[key]["lo"]; ci_hi = ci[key]["hi"]
    cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, 0.0)
    se = (conf * (1.0 - conf) / N_REP) ** 0.5
    mc_lo = conf - 1.96 * se; mc_hi = conf + 1.96 * se
    pass_mc = mc_lo <= cov["coverage"] <= mc_hi
    print(f"  {key}: coverage={cov['coverage']:.4f} ({cov['covered']}/{cov['valid']}) "
          f"MC=[{mc_lo:.4f},{mc_hi:.4f}] {'PASS' if pass_mc else 'FAIL'}")
print(f"  CI+coverage: {time.time()-t0:.1f}s")

print("DONE")
