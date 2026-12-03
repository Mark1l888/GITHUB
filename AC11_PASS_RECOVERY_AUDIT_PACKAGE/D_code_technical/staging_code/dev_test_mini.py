"""
AC-11 Mini Development Test — fast verification with n_rep=500, n_bootstrap=500.
For initial verification of method fixes. Results are EXPLORATORY only.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time

import numpy as np

CODE_DIR = r"D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\code"
AC2025_CODE = r"D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code"
for p in (CODE_DIR, AC2025_CODE):
    if p not in sys.path:
        sys.path.insert(0, p)

import dgp_ac
import stats_ac_ci
import stats_ac

DEV_SEED = 2026112701
N = 300
N_REP = 5000
N_BOOT = 500
CI_LEVELS = [0.90, 0.95, 0.99]
BATCH_SIZE = 100

DGP_TAGS = {
    "AC-N1": 1, "AC-N2": 2, "AC-N3": 3, "AC-N4": 4, "AC-N5": 5,
    "AC-N6": 6, "AC-N7": 7, "AC-N8": 8, "AC-N9": 9, "AC-N10": 10,
    "AC-N11": 11, "AC-N12": 12,
}

METHOD_TAGS = {
    "block_bootstrap_studentized": 1,
    "stationary_bootstrap_studentized": 2,
    "wild_bootstrap_studentized_rademacher": 3,
    "wild_bootstrap_studentized_mammen": 4,
    "dependent_wild_bootstrap_studentized_rademacher": 5,
    "dependent_wild_bootstrap_studentized_mammen": 6,
    "block_wild_bootstrap_studentized_rademacher": 7,
    "block_wild_bootstrap_studentized_mammen": 8,
    "subsampling_studentized_b7": 9,
    "subsampling_studentized_b11": 10,
    "subsampling_studentized_b15": 11,
    "hac_fixed_lag": 20,
    "hac_andrews": 21,
    "hac_prewhiten": 22,
}


def comp_seed(series_seed, dgp_id, method_name):
    dtag = DGP_TAGS[dgp_id]
    mtag = METHOD_TAGS.get(method_name, 0)
    return (int(series_seed) * 1000003 + dtag * 1000 + mtag) % (2**31 - 1)


def derive_dgp_seed(base_seed, tag):
    return (int(base_seed) * 1000003 + int(tag)) % (2**31 - 1)


def mc_ci_coverage(nominal, n_rep):
    se = math.sqrt(nominal * (1.0 - nominal) / n_rep)
    return nominal - 1.96 * se, nominal + 1.96 * se, se


def coverage_pass(coverage, nominal, n_rep):
    mc_lo, mc_hi, _ = mc_ci_coverage(nominal, n_rep)
    return mc_lo <= coverage <= mc_hi, mc_lo, mc_hi


def _fill(results, ci, beta1_true, ci_levels, n_rep, method_name, **extra):
    for conf in ci_levels:
        key = f"{int(conf * 100)}%"
        ci_lo = ci[key]["lo"]
        ci_hi = ci[key]["hi"]
        cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true)
        pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
        entry = {
            "covered": cov["covered"], "valid": cov["valid"],
            "coverage": cov["coverage"], "nominal": conf,
            "mc_ci_lo": mc_lo, "mc_ci_hi": mc_hi,
            "pass_mc_ci": pass_mc, "true_beta": float(beta1_true),
            "method": method_name,
        }
        entry.update(extra)
        results[key] = entry


def compute_bootstrap_t_ci(y, X, beta1_true, method_name, seed, dgp_id,
                           n_rep, n_boot, block_len=11, batch_size=100):
    ci_levels = CI_LEVELS
    results = {}
    cseed = comp_seed(seed, dgp_id, method_name)

    if method_name == "block_bootstrap_studentized":
        out = stats_ac_ci.block_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            block_len=block_len, seed=cseed, batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill(results, ci, beta1_true, ci_levels, n_rep, method_name,
              n_boot=n_boot, block_len=block_len)

    elif method_name == "stationary_bootstrap_studentized":
        p = 1.0 / block_len
        out = stats_ac_ci.stationary_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            p=p, seed=cseed, batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill(results, ci, beta1_true, ci_levels, n_rep, method_name,
              n_boot=n_boot, p=p)

    elif method_name == "wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=cseed, distribution="rademacher", batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill(results, ci, beta1_true, ci_levels, n_rep, method_name,
              n_boot=n_boot, distribution="rademacher")

    elif method_name == "wild_bootstrap_studentized_mammen":
        out = stats_ac_ci.wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=cseed, distribution="mammen", batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill(results, ci, beta1_true, ci_levels, n_rep, method_name,
              n_boot=n_boot, distribution="mammen")

    elif method_name == "dependent_wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.dependent_wild_bootstrap_studentized_ci_samples_v2(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=cseed, distribution="rademacher", batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill(results, ci, beta1_true, ci_levels, n_rep, method_name,
              n_boot=n_boot, distribution="rademacher",
              ar_coeff=out.get("ar_coeff"))

    elif method_name == "dependent_wild_bootstrap_studentized_mammen":
        out = stats_ac_ci.dependent_wild_bootstrap_studentized_ci_samples_v2(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=cseed, distribution="mammen", batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill(results, ci, beta1_true, ci_levels, n_rep, method_name,
              n_boot=n_boot, distribution="mammen",
              ar_coeff=out.get("ar_coeff"))

    elif method_name == "block_wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.block_wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            block_len=block_len, seed=cseed,
            distribution="rademacher", batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill(results, ci, beta1_true, ci_levels, n_rep, method_name,
              n_boot=n_boot, block_len=block_len, distribution="rademacher")

    elif method_name == "block_wild_bootstrap_studentized_mammen":
        out = stats_ac_ci.block_wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            block_len=block_len, seed=cseed,
            distribution="mammen", batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill(results, ci, beta1_true, ci_levels, n_rep, method_name,
              n_boot=n_boot, block_len=block_len, distribution="mammen")

    elif method_name.startswith("subsampling_studentized_"):
        sub_b = int(method_name.split("_b")[1])
        out = stats_ac_ci.subsampling_studentized_ci_samples(
            y, X, coef_index=1, block_len=sub_b,
            seed=cseed, batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["stat_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill(results, ci, beta1_true, ci_levels, n_rep, method_name,
              block_len=sub_b, n_subsample=out.get("n_subsample"),
              studentized=True)

    else:
        raise ValueError(f"Unknown method: {method_name}")

    return results


def compute_hac_ci(y, X, beta1_true, method_name, n_rep):
    ci_levels = CI_LEVELS
    results = {}

    if method_name == "hac_fixed_lag":
        out = stats_ac.newey_west_regression(y, X, lag=4, use_t=True,
                                             finite_sample_correction=True)
    elif method_name == "hac_andrews":
        out = stats_ac.newey_west_regression_andrews(y, X, use_t=True,
                                                     finite_sample_correction=True)
    elif method_name == "hac_prewhiten":
        out = stats_ac.hac_prewhiten_regression(y, X, lag=4, ar_order=1,
                                                use_t=True,
                                                finite_sample_correction=True)
    else:
        raise ValueError(f"Unknown HAC method: {method_name}")

    beta = out["beta"][:, 1]
    se = out["se"][:, 1]
    df = out["df"]
    ci = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=ci_levels,
                                       df=df, use_t=True)
    for conf in ci_levels:
        key = f"{int(conf * 100)}%"
        ci_lo = ci[key]["lo"]
        ci_hi = ci[key]["hi"]
        valid = ci[key]["valid"]
        cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true, valid)
        pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
        results[key] = {
            "covered": cov["covered"], "valid": cov["valid"],
            "coverage": cov["coverage"], "nominal": conf,
            "mc_ci_lo": mc_lo, "mc_ci_hi": mc_hi,
            "pass_mc_ci": pass_mc, "true_beta": float(beta1_true),
            "method": method_name,
        }
    return results


DGP_NEGATIVE = {
    "AC-N1": (dgp_ac.dgp_AC_N1_iid, {}, 0.0),
    "AC-N2": (dgp_ac.dgp_AC_N2_ar1_errors, {"rho": 0.5}, 0.0),
    "AC-N3": (dgp_ac.dgp_AC_N3_persistent_x, {"rho_x": 0.9}, 0.0),
    "AC-N4": (dgp_ac.dgp_AC_N4_hetero_time, {}, 0.0),
    "AC-N5": (dgp_ac.dgp_AC_N5_x_dependent_variance, {}, 0.0),
    "AC-N6": (dgp_ac.dgp_AC_N6_ar1_plus_hetero, {"rho": 0.4}, 0.0),
    "AC-N7": (dgp_ac.dgp_AC_N7_near_unit_root, {"rho_x": 0.98}, 0.0),
    "AC-N8": (dgp_ac.dgp_AC_N8_heavy_tails, {"df": 5.0}, 0.0),
    "AC-N9": (dgp_ac.dgp_AC_N9_structural_break, {"delta": 1.0}, 0.0),
    "AC-N10": (dgp_ac.dgp_AC_N10_overlapping, {"H": 5}, 0.0),
    "AC-N11": (dgp_ac.dgp_AC_N11_dependent_hypotheses, {}, 0.0),
    "AC-N12": (dgp_ac.dgp_AC_N12_combination, {"rho_x": 0.5, "rho": 0.3, "df": 5.0}, 0.0),
}

METHODS = [
    "block_bootstrap_studentized",
    "stationary_bootstrap_studentized",
    "wild_bootstrap_studentized_rademacher",
    "wild_bootstrap_studentized_mammen",
    "dependent_wild_bootstrap_studentized_rademacher",
    "dependent_wild_bootstrap_studentized_mammen",
    "block_wild_bootstrap_studentized_rademacher",
    "block_wild_bootstrap_studentized_mammen",
    "subsampling_studentized_b7",
    "subsampling_studentized_b11",
    "subsampling_studentized_b15",
    "hac_fixed_lag",
    "hac_andrews",
    "hac_prewhiten",
]


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--dgp", type=str, default=None,
                        help="Run only a specific DGP")
    parser.add_argument("--method", type=str, default=None,
                        help="Run only a specific method")
    args = parser.parse_args()

    dgps = [args.dgp] if args.dgp else list(DGP_NEGATIVE.keys())
    methods = [args.method] if args.method else METHODS

    print(f"=== AC-11 Mini Dev Test ===")
    print(f"N={N}, n_rep={N_REP}, n_bootstrap={N_BOOT}, seed={DEV_SEED}")
    print(f"Independent per-DGP x method seeds: YES")
    print()

    for dgp_id in dgps:
        func, kwargs, beta1 = DGP_NEGATIVE[dgp_id]
        dgp_seed = derive_dgp_seed(DEV_SEED, DGP_TAGS[dgp_id])
        print(f"\n{'='*60}")
        print(f"{dgp_id} (beta1={beta1})")
        print(f"{'='*60}")

        y, X = func(N, N_REP, beta1=beta1, seed=dgp_seed, **kwargs)

        for method in methods:
            t0 = time.time()
            try:
                if method.startswith("hac_"):
                    res = compute_hac_ci(y, X, beta1, method, N_REP)
                else:
                    res = compute_bootstrap_t_ci(
                        y, X, beta1, method, DEV_SEED, dgp_id,
                        N_REP, N_BOOT, batch_size=BATCH_SIZE)
                n_pass = sum(1 for v in res.values() if v["pass_mc_ci"])
                n_total = len(res)
                cov95 = res.get("95%", {}).get("coverage", float("nan"))
                elapsed = time.time() - t0
                status = "PASS" if n_pass == n_total else ("PARTIAL" if n_pass > 0 else "FAIL")
                print(f"  {method:45s} cov95={cov95:.4f} ({n_pass}/{n_total}) [{elapsed:.1f}s] {status}")
            except Exception as e:
                print(f"  {method:45s} ERROR: {e}")

        del y, X

    print("\nDONE")


if __name__ == "__main__":
    main()
