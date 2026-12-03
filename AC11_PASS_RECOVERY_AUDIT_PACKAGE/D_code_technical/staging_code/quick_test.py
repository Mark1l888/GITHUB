"""
Quick test: one DGP x one method to verify studentized bootstrap-t CI works.
"""
import sys, time
sys.path.insert(0, r'D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\code')
sys.path.insert(0, r'D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code')

import dgp_ac, stats_ac_ci, stats_ac
import numpy as np

N = 300
N_REP = 1000
N_BOOT = 2000
seed = 2026112701

print("Generating data...")
t0 = time.time()
y, X = dgp_ac.dgp_AC_N1_iid(N, N_REP, beta1=0.0, seed=seed)
print(f"  Data: {time.time()-t0:.1f}s, y={y.shape}")

print("Running block bootstrap studentized...")
t0 = time.time()
out = stats_ac_ci.block_bootstrap_studentized_ci_samples(
    y, X, coef_index=1, n_bootstrap=N_BOOT, block_len=11, seed=seed, batch_size=100)
print(f"  Bootstrap: {time.time()-t0:.1f}s, beta_boot={out['beta_boot'].shape}, t_boot={out['t_boot'].shape}")

print("Computing bootstrap-t CI...")
t0 = time.time()
ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
    out["t_boot"], out["beta_obs"], out["se_obs"], conf_levels=[0.90, 0.95, 0.99])
print(f"  CI: {time.time()-t0:.1f}s")

print("Computing coverage...")
t0 = time.time()
for conf in [0.90, 0.95, 0.99]:
    key = f"{int(conf*100)}%"
    ci_lo = ci[key]["lo"]
    ci_hi = ci[key]["hi"]
    cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, 0.0)
    print(f"  {key}: coverage={cov['coverage']:.4f} ({cov['covered']}/{cov['valid']})")
print(f"  Coverage: {time.time()-t0:.1f}s")

print("DONE")
