"""
Quick test: subsampling b=11 with centered t-statistics on AC-N1 (n_rep=10000).
Subsampling is fast (no bootstrap iterations), so we can test multiple block lengths.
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

dgp_id = "AC-N1"
dgp_func = dgp_ac.dgp_AC_N1_iid
kwargs = {}
beta1 = 0.0
tag = 1
dgp_seed = (seed * 1000003 + tag) % (2**31 - 1)

y, X = dgp_func(N, N_REP, beta1=beta1, seed=dgp_seed, **kwargs)
print(f"Subsampling centered t-stats on AC-N1, dgp_seed={dgp_seed}")
print(f"{'b':>4} | {'90%':>8} {'95%':>8} {'99%':>8} | {'MC90':>15} {'MC95':>15} {'MC99':>15}")

for b in [7, 11, 15, 21]:
    out = stats_ac_ci.subsampling_studentized_ci_samples(
        y, X, coef_index=1, block_len=b, seed=seed, batch_size=100)
    ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
        out["stat_boot"], out["beta_obs"], out["se_obs"], conf_levels=[0.90, 0.95, 0.99])
    
    row = f"{b:>4} | "
    for conf in [0.90, 0.95, 0.99]:
        key = f"{int(conf*100)}%"
        ci_lo = ci[key]["lo"]; ci_hi = ci[key]["hi"]
        cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1)
        mc_lo, mc_hi = mc_ci(conf, N_REP)
        pass_mc = mc_lo <= cov["coverage"] <= mc_hi
        status = "P" if pass_mc else "F"
        row += f"{cov['coverage']:.4f}{status} | "
    
    mc90 = mc_ci(0.90, N_REP); mc95 = mc_ci(0.95, N_REP); mc99 = mc_ci(0.99, N_REP)
    row += f"[{mc90[0]:.4f},{mc90[1]:.4f}] | [{mc95[0]:.4f},{mc95[1]:.4f}] | [{mc99[0]:.4f},{mc99[1]:.4f}]"
    print(row)

del y, X
print("DONE")
