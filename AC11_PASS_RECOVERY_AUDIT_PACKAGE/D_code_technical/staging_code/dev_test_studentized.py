"""
Development test: studentized bootstrap-t CI on representative DGPs.
Seed: ac11_dev_seed = 2026112701 (development, NOT confirmatory).
Tests whether studentized bootstrap-t CI achieves coverage within MC CI.
"""
import sys, os, time, json
import numpy as np

sys.path.insert(0, r'D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\code')
sys.path.insert(0, r'D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code')

import dgp_ac
import stats_ac_ci
import stats_ac

# Development configuration
DEV_SEED = 2026112701
N_REP = 10000
N = 300
N_BOOT = 2000
BLOCK_LEN = 11
SUBSAMPLE_B = 7  # floor(300^(1/3)) = 7
CI_LEVELS = [0.90, 0.95, 0.99]
BATCH_SIZE = 100

def mc_ci_coverage(nominal, n_rep):
    se = (nominal * (1.0 - nominal) / n_rep) ** 0.5
    return nominal - 1.96 * se, nominal + 1.96 * se

def coverage_pass(coverage, nominal, n_rep):
    mc_lo, mc_hi = mc_ci_coverage(nominal, n_rep)
    return mc_lo <= coverage <= mc_hi, mc_lo, mc_hi

# Derive per-DGP seed from base seed
def derive_dgp_seed(base_seed, tag):
    return (int(base_seed) * 1000003 + int(tag)) % (2**31 - 1)

# Test cases: (dgp_id, dgp_func, kwargs, beta1, structure, tag)
test_cases = [
    ("AC-N1", dgp_ac.dgp_AC_N1_iid, {}, 0.0, "IID", 1),
    ("AC-N2", dgp_ac.dgp_AC_N2_ar1_errors, {"rho": 0.5}, 0.0, "Serial dep (AR)", 2),
    ("AC-N4", dgp_ac.dgp_AC_N4_hetero_time, {}, 0.0, "Hetero time", 4),
    ("AC-N6", dgp_ac.dgp_AC_N6_ar1_plus_hetero, {"rho": 0.4}, 0.0, "Serial + hetero", 6),
    ("AC-N8", dgp_ac.dgp_AC_N8_heavy_tails, {"df": 5.0}, 0.0, "Heavy tails", 8),
    ("AC-N12", dgp_ac.dgp_AC_N12_combination, {"rho_x": 0.5, "rho": 0.3, "df": 5.0}, 0.0, "Combined", 12),
    ("AC-P1", dgp_ac.dgp_AC_P1_iid, {}, 0.20, "IID (positive)", 13),
    ("AC-P10", dgp_ac.dgp_AC_P10_combination, {"rho_x": 0.5, "rho": 0.3, "df": 5.0}, 0.20, "Combined (positive)", 22),
]

# Method → function mapping (studentized)
def run_method(y, X, beta1_true, method_name):
    """Run CI coverage for one method."""
    results = {}
    n, k = X.shape[1], X.shape[2]
    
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
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, N_REP)
            results[key] = {"coverage": cov["coverage"], "pass": pass_mc,
                           "mc_lo": mc_lo, "mc_hi": mc_hi,
                           "covered": cov["covered"], "valid": cov["valid"]}
    
    elif method_name == "stationary_bootstrap_studentized":
        p = 1.0 / BLOCK_LEN
        out = stats_ac_ci.stationary_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=N_BOOT, p=p,
            seed=DEV_SEED, batch_size=BATCH_SIZE)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"], conf_levels=CI_LEVELS)
        for conf in CI_LEVELS:
            key = f"{int(conf*100)}%"
            ci_lo = ci[key]["lo"]; ci_hi = ci[key]["hi"]
            cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true)
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, N_REP)
            results[key] = {"coverage": cov["coverage"], "pass": pass_mc,
                           "mc_lo": mc_lo, "mc_hi": mc_hi,
                           "covered": cov["covered"], "valid": cov["valid"]}
    
    elif method_name == "wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=N_BOOT,
            seed=DEV_SEED, distribution="rademacher", batch_size=BATCH_SIZE)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"], conf_levels=CI_LEVELS)
        for conf in CI_LEVELS:
            key = f"{int(conf*100)}%"
            ci_lo = ci[key]["lo"]; ci_hi = ci[key]["hi"]
            cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true)
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, N_REP)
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
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, N_REP)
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
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, N_REP)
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
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, N_REP)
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
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, N_REP)
            results[key] = {"coverage": cov["coverage"], "pass": pass_mc,
                           "mc_lo": mc_lo, "mc_hi": mc_hi,
                           "covered": cov["covered"], "valid": cov["valid"]}
    
    else:
        raise ValueError(f"Unknown method: {method_name}")
    
    return results

# Run development tests
all_results = {}
for dgp_id, dgp_func, kwargs, beta1, structure, tag in test_cases:
    print(f"\n{'='*70}")
    print(f"DEVELOPMENT TEST: {dgp_id} ({structure}), beta1={beta1}")
    print(f"{'='*70}")
    
    dgp_seed = derive_dgp_seed(DEV_SEED, tag)
    print(f"  dgp_seed={dgp_seed}")
    
    t0 = time.time()
    y, X = dgp_func(N, N_REP, beta1=beta1, seed=dgp_seed, **kwargs)
    print(f"  Data: y={y.shape}, X={X.shape}, gen_time={time.time()-t0:.1f}s")
    
    # Determine which methods to test based on structure
    if structure in ("IID", "IID (positive)"):
        methods = ["block_bootstrap_studentized", "stationary_bootstrap_studentized",
                   "wild_bootstrap_studentized_rademacher",
                   "dependent_wild_bootstrap_studentized_rademacher",
                   "block_wild_bootstrap_studentized_rademacher",
                   "subsampling_studentized_b7", "hac_fixed_lag"]
    elif structure == "Serial dep (AR)":
        methods = ["dependent_wild_bootstrap_studentized_rademacher",
                   "block_wild_bootstrap_studentized_rademacher",
                   "subsampling_studentized_b7", "hac_fixed_lag"]
    elif structure == "Hetero time":
        methods = ["wild_bootstrap_studentized_rademacher",
                   "dependent_wild_bootstrap_studentized_rademacher",
                   "block_wild_bootstrap_studentized_rademacher",
                   "subsampling_studentized_b7", "hac_fixed_lag"]
    elif structure == "Serial + hetero":
        methods = ["dependent_wild_bootstrap_studentized_rademacher",
                   "block_wild_bootstrap_studentized_rademacher",
                   "subsampling_studentized_b7", "hac_fixed_lag"]
    elif structure == "Heavy tails":
        methods = ["wild_bootstrap_studentized_rademacher",
                   "dependent_wild_bootstrap_studentized_rademacher",
                   "block_wild_bootstrap_studentized_rademacher",
                   "subsampling_studentized_b7", "hac_fixed_lag"]
    elif structure == "Combined":
        methods = ["dependent_wild_bootstrap_studentized_rademacher",
                   "block_wild_bootstrap_studentized_rademacher",
                   "subsampling_studentized_b7", "hac_fixed_lag"]
    elif structure == "Combined (positive)":
        methods = ["dependent_wild_bootstrap_studentized_rademacher",
                   "block_wild_bootstrap_studentized_rademacher",
                   "subsampling_studentized_b7", "hac_fixed_lag"]
    
    dgp_results = {}
    for method in methods:
        t0 = time.time()
        try:
            res = run_method(y, X, beta1, method)
            elapsed = time.time() - t0
            dgp_results[method] = res
            for conf in CI_LEVELS:
                key = f"{int(conf*100)}%"
                c = res[key]
                status = "PASS" if c["pass"] else "FAIL"
                print(f"  {method:45s} {key}: cov={c['coverage']:.4f} ({c['covered']}/{c['valid']}) "
                      f"MC=[{c['mc_lo']:.4f},{c['mc_hi']:.4f}] {status} [{elapsed:.1f}s]")
        except Exception as e:
            print(f"  {method:45s} ERROR: {e}")
            import traceback
            traceback.print_exc()
    
    all_results[dgp_id] = {
        "structure": structure,
        "beta1": beta1,
        "dgp_seed": dgp_seed,
        "methods": dgp_results,
    }
    
    del y, X

# Save development results
output_dir = r"D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\results"
os.makedirs(output_dir, exist_ok=True)
output_path = os.path.join(output_dir, "dev_studentized_ci_results.json")
with open(output_path, "w") as f:
    json.dump(all_results, f, indent=2, default=str)
print(f"\nDevelopment results saved to: {output_path}")

# Summary
total = 0; passed = 0
for dgp_id, d_data in all_results.items():
    for m, m_data in d_data["methods"].items():
        for conf_key, c in m_data.items():
            total += 1
            if c["pass"]:
                passed += 1
print(f"\nDevelopment summary: {passed}/{total} CI coverage checks passed "
      f"({100.0*passed/max(1,total):.1f}%)")
