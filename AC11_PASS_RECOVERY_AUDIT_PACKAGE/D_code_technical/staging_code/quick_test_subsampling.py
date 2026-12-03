"""
Quick test: subsampling with b=7 studentized CI on AC-N1 and AC-N12 (n_rep=10000).
Previously, subsampling with block_len=11 percentile was 100% over-conservative.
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

for dgp_id, dgp_func, kwargs, beta1 in [
    ("AC-N1", dgp_ac.dgp_AC_N1_iid, {}, 0.0),
    ("AC-N12", dgp_ac.dgp_AC_N12_combination, {"rho_x": 0.5, "rho": 0.3, "df": 5.0}, 0.0),
]:
    print(f"\n{'='*60}")
    print(f"Subsampling b=7 studentized: {dgp_id}, beta1={beta1}")
    print(f"{'='*60}")
    
    tag = {"AC-N1": 1, "AC-N12": 12}[dgp_id]
    dgp_seed = (seed * 1000003 + tag) % (2**31 - 1)
    print(f"  dgp_seed={dgp_seed}")
    
    t0 = time.time()
    y, X = dgp_func(N, N_REP, beta1=beta1, seed=dgp_seed, **kwargs)
    print(f"  Data: {time.time()-t0:.1f}s")
    
    t0 = time.time()
    out = stats_ac_ci.subsampling_studentized_ci_samples(
        y, X, coef_index=1, block_len=SUBSAMPLE_B, seed=seed, batch_size=100)
    print(f"  Subsampling: {time.time()-t0:.1f}s, block_len={out['block_len']}, n_sub={out['n_subsample']}")
    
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

print("\nDONE")
