"""
Debug: test block_wild_bootstrap_studentized_mammen on AC-N1 with small batch.
"""
import sys, time
sys.path.insert(0, r'D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\code')
sys.path.insert(0, r'D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code')

import dgp_ac, stats_ac_ci

N = 300
N_REP = 10000
seed = 2026112703
tag = 1
dgp_seed = (seed * 1000003 + tag) % (2**31 - 1)

print(f"Generating AC-N1 data, dgp_seed={dgp_seed}")
y, X = dgp_ac.dgp_AC_N1_iid(N, N_REP, beta1=0.0, seed=dgp_seed, **{})
print(f"Data: y={y.shape}")

print("Running block_wild_bootstrap_studentized_mammen (batch_size=10)...")
t0 = time.time()
try:
    out = stats_ac_ci.block_wild_bootstrap_studentized_ci_samples(
        y, X, coef_index=1, n_bootstrap=2000, block_len=11,
        seed=seed, distribution="mammen", batch_size=10)
    elapsed = time.time() - t0
    print(f"  Completed in {elapsed:.1f}s")
    print(f"  beta_boot shape: {out['beta_boot'].shape}")
    print(f"  t_boot shape: {out['t_boot'].shape}")
except Exception as e:
    elapsed = time.time() - t0
    print(f"  FAILED after {elapsed:.1f}s: {e}")
    import traceback
    traceback.print_exc()

print("DONE")
