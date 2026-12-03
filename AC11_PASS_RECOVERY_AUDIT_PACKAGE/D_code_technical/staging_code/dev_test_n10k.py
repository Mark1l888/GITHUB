"""
Development test with n_rep=10,000 (confirmatory level) on key DGPs.
Tests whether studentized bootstrap-t CI achieves coverage within narrow MC CI.
Seed: ac11_dev_seed = 2026112701.
"""
import sys, time, json
import numpy as np

sys.path.insert(0, r'D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\code')
sys.path.insert(0, r'D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code')

import dgp_ac, stats_ac_ci, stats_ac

DEV_SEED = 2026112701
N_REP = 10000
N = 300
N_BOOT = 2000
BLOCK_LEN = 11
SUBSAMPLE_B = 7
CI_LEVELS = [0.90, 0.95, 0.99]
BATCH_SIZE = 100

def mc_ci_coverage(nominal, n_rep):
    se = (nominal * (1.0 - nominal) / n_rep) ** 0.5
    return nominal - 1.96 * se, nominal + 1.96 * se

def coverage_pass(coverage, nominal, n_rep):
    mc_lo, mc_hi = mc_ci_coverage(nominal, n_rep)
    return mc_lo <= coverage <= mc_hi, mc_lo, mc_hi

def derive_dgp_seed(base_seed, tag):
    return (int(base_seed) * 1000003 + int(tag)) % (2**31 - 1)

def run_and_report(y, X, beta1_true, method_name, dgp_id, tag):
    results = {}
    n_rep = N_REP
    
    if method_name == "block_bootstrap_studentized":
        out = stats_ac_ci.block_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=N_BOOT, block_len=BLOCK_LEN,
            seed=DEV_SEED, batch_size=BATCH_SIZE)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"], conf_levels=CI_LEVELS)
        for conf in CI_LEVELS:
            key = f"{int(conf*100)}%"
            ci_lo = ci[key]["lo"]; ci_hi = ci[key]["hi"]
            cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true)
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
            results[key] = {"coverage": cov["coverage"], "pass": pass_mc,
                           "mc_lo": mc_lo, "mc_hi": mc_hi,
                           "covered": cov["covered"], "valid": cov["valid"]}
    
    elif method_name == "dependent_wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.dependent_wild_bootstrap_studentized_ci_samples_v2(
            y, X, coef_index=1, n_bootstrap=N_BOOT,
            seed=DEV_SEED, distribution="rademacher", batch_size=BATCH_SIZE)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"], conf_levels=CI_LEVELS)
        for conf in CI_LEVELS:
            key = f"{int(conf*100)}%"
            ci_lo = ci[key]["lo"]; ci_hi = ci[key]["hi"]
            cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true)
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
            results[key] = {"coverage": cov["coverage"], "pass": pass_mc,
                           "mc_lo": mc_lo, "mc_hi": mc_hi,
                           "covered": cov["covered"], "valid": cov["valid"]}
    
    elif method_name == "block_wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.block_wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=N_BOOT, block_len=BLOCK_LEN,
            seed=DEV_SEED, distribution="rademacher", batch_size=BATCH_SIZE)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"], conf_levels=CI_LEVELS)
        for conf in CI_LEVELS:
            key = f"{int(conf*100)}%"
            ci_lo = ci[key]["lo"]; ci_hi = ci[key]["hi"]
            cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true)
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
            results[key] = {"coverage": cov["coverage"], "pass": pass_mc,
                           "mc_lo": mc_lo, "mc_hi": mc_hi,
                           "covered": cov["covered"], "valid": cov["valid"]}
    
    elif method_name == "subsampling_studentized_b7":
        out = stats_ac_ci.subsampling_studentized_ci_samples(
            y, X, coef_index=1, block_len=SUBSAMPLE_B,
            seed=DEV_SEED, batch_size=BATCH_SIZE)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["stat_boot"], out["beta_obs"], out["se_obs"], conf_levels=CI_LEVELS)
        for conf in CI_LEVELS:
            key = f"{int(conf*100)}%"
            ci_lo = ci[key]["lo"]; ci_hi = ci[key]["hi"]
            cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true)
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
            results[key] = {"coverage": cov["coverage"], "pass": pass_mc,
                           "mc_lo": mc_lo, "mc_hi": mc_hi,
                           "covered": cov["covered"], "valid": cov["valid"],
                           "block_len": out["block_len"]}
    
    elif method_name == "hac_fixed_lag":
        out = stats_ac.newey_west_regression(y, X, lag=4, use_t=True,
                                              finite_sample_correction=True)
        beta = out["beta"][:, 1]; se = out["se"][:, 1]; df = out["df"]
        ci = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=CI_LEVELS, df=df, use_t=True)
        for conf in CI_LEVELS:
            key = f"{int(conf*100)}%"
            ci_lo = ci[key]["lo"]; ci_hi = ci[key]["hi"]
            valid = ci[key]["valid"]
            cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true, valid)
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
            results[key] = {"coverage": cov["coverage"], "pass": pass_mc,
                           "mc_lo": mc_lo, "mc_hi": mc_hi,
                           "covered": cov["covered"], "valid": cov["valid"]}
    
    else:
        raise ValueError(f"Unknown method: {method_name}")
    
    return results

# Test cases: (dgp_id, func, kwargs, beta1, methods)
test_cases = [
    ("AC-N1", dgp_ac.dgp_AC_N1_iid, {}, 0.0,
     ["block_bootstrap_studentized", "subsampling_studentized_b7", "hac_fixed_lag"]),
    ("AC-N2", dgp_ac.dgp_AC_N2_ar1_errors, {"rho": 0.5}, 0.0,
     ["dependent_wild_bootstrap_studentized_rademacher", "subsampling_studentized_b7"]),
    ("AC-N4", dgp_ac.dgp_AC_N4_hetero_time, {}, 0.0,
     ["wild_bootstrap_studentized_rademacher" if hasattr(stats_ac_ci, 'wild_bootstrap_studentized_rademacher') else "dependent_wild_bootstrap_studentized_rademacher",
      "subsampling_studentized_b7", "hac_fixed_lag"]),
    ("AC-N6", dgp_ac.dgp_AC_N6_ar1_plus_hetero, {"rho": 0.4}, 0.0,
     ["dependent_wild_bootstrap_studentized_rademacher", "subsampling_studentized_b7"]),
    ("AC-N8", dgp_ac.dgp_AC_N8_heavy_tails, {"df": 5.0}, 0.0,
     ["dependent_wild_bootstrap_studentized_rademacher", "subsampling_studentized_b7"]),
    ("AC-N12", dgp_ac.dgp_AC_N12_combination, {"rho_x": 0.5, "rho": 0.3, "df": 5.0}, 0.0,
     ["dependent_wild_bootstrap_studentized_rademacher", "subsampling_studentized_b7"]),
]

all_results = {}
for dgp_id, dgp_func, kwargs, beta1, methods in test_cases:
    print(f"\n{'='*60}")
    print(f"DEV N=10K: {dgp_id}, beta1={beta1}")
    print(f"{'='*60}")
    
    tag = {"AC-N1":1,"AC-N2":2,"AC-N4":4,"AC-N6":6,"AC-N8":8,"AC-N12":12}[dgp_id]
    dgp_seed = derive_dgp_seed(DEV_SEED, tag)
    print(f"  dgp_seed={dgp_seed}")
    
    t0 = time.time()
    y, X = dgp_func(N, N_REP, beta1=beta1, seed=dgp_seed, **kwargs)
    print(f"  Data gen: {time.time()-t0:.1f}s")
    
    dgp_results = {}
    for method in methods:
        t0 = time.time()
        try:
            res = run_and_report(y, X, beta1, method, dgp_id, tag)
            elapsed = time.time() - t0
            dgp_results[method] = res
            for conf in CI_LEVELS:
                key = f"{int(conf*100)}%"
                c = res[key]
                status = "PASS" if c["pass"] else "FAIL"
                print(f"  {method:45s} {key}: cov={c['coverage']:.4f} "
                      f"MC=[{c['mc_lo']:.4f},{c['mc_hi']:.4f}] {status} [{elapsed:.1f}s]")
        except Exception as e:
            print(f"  {method:45s} ERROR: {e}")
            import traceback
            traceback.print_exc()
    
    all_results[dgp_id] = {"beta1": beta1, "dgp_seed": dgp_seed, "methods": dgp_results}
    del y, X

# Save
output_dir = r"D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\results"
import os
os.makedirs(output_dir, exist_ok=True)
output_path = os.path.join(output_dir, "dev_n10k_results.json")
with open(output_path, "w") as f:
    json.dump(all_results, f, indent=2, default=str)
print(f"\nResults saved to: {output_path}")

total = 0; passed = 0
for dgp_id, d_data in all_results.items():
    for m, m_data in d_data["methods"].items():
        for conf_key, c in m_data.items():
            total += 1
            if c["pass"]:
                passed += 1
print(f"\nDevelopment N=10K summary: {passed}/{total} passed ({100.0*passed/max(1,total):.1f}%)")
