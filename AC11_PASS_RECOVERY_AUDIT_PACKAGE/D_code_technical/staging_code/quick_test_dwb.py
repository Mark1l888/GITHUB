"""
Quick test: DWB studentized CI on AC-N2 (serial dep) and AC-N6 (serial+hetero).
These are DGPs where DWB is the primary size-valid method.
"""
import sys, time
sys.path.insert(0, r'D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\code')
sys.path.insert(0, r'D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code')

import dgp_ac, stats_ac_ci

N = 300
N_REP = 10000
seed = 2026112701

def mc_ci(nominal, n_rep):
    se = (nominal * (1.0 - nominal) / n_rep) ** 0.5
    return nominal - 1.96 * se, nominal + 1.96 * se

tests = [
    ("AC-N2", dgp_ac.dgp_AC_N2_ar1_errors, {"rho": 0.5}, 0.0, 2),
    ("AC-N6", dgp_ac.dgp_AC_N6_ar1_plus_hetero, {"rho": 0.4}, 0.0, 6),
]

for dgp_id, dgp_func, kwargs, beta1, tag in tests:
    print(f"\n{'='*60}")
    print(f"DWB studentized: {dgp_id}, beta1={beta1}")
    print(f"{'='*60}")
    
    dgp_seed = (seed * 1000003 + tag) % (2**31 - 1)
    print(f"  dgp_seed={dgp_seed}")
    
    t0 = time.time()
    y, X = dgp_func(N, N_REP, beta1=beta1, seed=dgp_seed, **kwargs)
    print(f"  Data: {time.time()-t0:.1f}s")
    
    t0 = time.time()
    out = stats_ac_ci.dependent_wild_bootstrap_studentized_ci_samples_v2(
        y, X, coef_index=1, n_bootstrap=2000,
        seed=seed, distribution="rademacher", batch_size=100)
    print(f"  DWB: {time.time()-t0:.1f}s, ar_coeff={out.get('ar_coeff'):.4f}")
    
    ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
        out["t_boot"], out["beta_obs"], out["se_obs"], conf_levels=[0.90, 0.95, 0.99])
    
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
