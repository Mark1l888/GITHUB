"""
Quick test: subsampling b=7 with CENTERED t-statistics on AC-N1 (n_rep=10000).
Fix: t_sub = (beta_sub - beta_obs) / se_sub instead of beta_sub / se_sub.
"""
import sys, time
sys.path.insert(0, r'D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\code')
sys.path.insert(0, r'D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code')

import dgp_ac, stats_ac_ci

N = 300
N_REP = 10000
seed = 2026112701
SUBSAMPLE_B = 7

def mc_ci(nominal, n_rep):
    se = (nominal * (1.0 - nominal) / n_rep) ** 0.5
    return nominal - 1.96 * se, nominal + 1.96 * se

dgp_id = "AC-N1"
dgp_func = dgp_ac.dgp_AC_N1_iid
kwargs = {}
beta1 = 0.0

tag = 1
dgp_seed = (seed * 1000003 + tag) % (2**31 - 1)
print(f"Subsampling b=7 centered: {dgp_id}, beta1={beta1}, dgp_seed={dgp_seed}")

t0 = time.time()
y, X = dgp_func(N, N_REP, beta1=beta1, seed=dgp_seed, **kwargs)
print(f"  Data: {time.time()-t0:.1f}s")

t0 = time.time()
out = stats_ac_ci.subsampling_studentized_ci_samples(
    y, X, coef_index=1, block_len=SUBSAMPLE_B, seed=seed, batch_size=100)
print(f"  Subsampling: {time.time()-t0:.1f}s, block_len={out['block_len']}, n_sub={out['n_subsample']}")

# Check: are t-stats centered?
print(f"  stat_boot mean: {out['stat_boot'].mean():.4f} (should be near 0 if centered)")

ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
    out["stat_boot"], out["beta_obs"], out["se_obs"], conf_levels=[0.90, 0.95, 0.99])

for conf in [0.90, 0.95, 0.99]:
    key = f"{int(conf*100)}%"
    ci_lo = ci[key]["lo"]; ci_hi = ci[key]["hi"]
    cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1)
    mc_lo, mc_hi = mc_ci(conf, N_REP)
    pass_mc = mc_lo <= cov["coverage"] <= mc_hi
    print(f"  {key}: coverage={cov['coverage']:.4f} ({cov['covered']}/{cov['valid']}) "
          f"MC=[{mc_lo:.4f},{mc_hi:.4f}] {'PASS' if pass_mc else 'FAIL'}")

del y, X
print("DONE")
