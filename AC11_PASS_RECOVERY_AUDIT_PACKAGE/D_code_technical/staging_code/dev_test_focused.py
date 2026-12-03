"""
AC-11 Focused Root-Cause Test — n_rep=5000, n_bootstrap=1000.
Tests specific failing combinations to verify root causes.
EXPLORATORY ONLY — development data, not confirmatory.
"""
from __future__ import annotations

import math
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
N_BOOT = 1000
CI_LEVELS = [0.90, 0.95, 0.99]
BATCH_SIZE = 50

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
    "AC-N3": (dgp_ac.dgp_AC_N3_persistent_x, {"rho_x": 0.9}, 0.0),
    "AC-N4": (dgp_ac.dgp_AC_N4_hetero_time, {}, 0.0),
    "AC-N12": (dgp_ac.dgp_AC_N12_combination, {"rho_x": 0.5, "rho": 0.3, "df": 5.0}, 0.0),
}

# Key failing combinations to test
TESTS = [
    # (dgp_id, method)
    ("AC-N1", "subsampling_studentized_b7"),
    ("AC-N1", "subsampling_studentized_b11"),
    ("AC-N1", "subsampling_studentized_b15"),
    ("AC-N3", "dependent_wild_bootstrap_studentized_rademacher"),
    ("AC-N3", "dependent_wild_bootstrap_studentized_mammen"),
    ("AC-N3", "block_wild_bootstrap_studentized_rademacher"),
    ("AC-N3", "block_wild_bootstrap_studentized_mammen"),
    ("AC-N3", "subsampling_studentized_b7"),
    ("AC-N3", "hac_prewhiten"),
    ("AC-N4", "wild_bootstrap_studentized_rademacher"),
    ("AC-N4", "wild_bootstrap_studentized_mammen"),
    ("AC-N4", "subsampling_studentized_b7"),
    ("AC-N12", "hac_fixed_lag"),
    ("AC-N12", "hac_andrews"),
    ("AC-N12", "hac_prewhiten"),
    ("AC-N12", "dependent_wild_bootstrap_studentized_rademacher"),
    ("AC-N12", "dependent_wild_bootstrap_studentized_mammen"),
    ("AC-N12", "block_wild_bootstrap_studentized_rademacher"),
    ("AC-N12", "block_wild_bootstrap_studentized_mammen"),
    ("AC-N12", "subsampling_studentized_b7"),
    ("AC-N12", "subsampling_studentized_b11"),
]


def main():
    print(f"=== AC-11 Focused Root-Cause Test ===")
    print(f"N={N}, n_rep={N_REP}, n_bootstrap={N_BOOT}, seed={DEV_SEED}")
    print(f"Independent per-DGP x method seeds: YES")
    print(f"MC CI at n_rep=10000: 90%=[0.8941,0.9059], 95%=[0.9457,0.9543], 99%=[0.9880,0.9920]")
    print(f"Note: n_rep={N_REP} used here, MC CI will be wider than at 10000")
    print()

    total_start = time.time()

    for dgp_id, method in TESTS:
        func, kwargs, beta1 = DGP_NEGATIVE[dgp_id]
        dgp_seed = derive_dgp_seed(DEV_SEED, DGP_TAGS[dgp_id])
        y, X = func(N, N_REP, beta1=beta1, seed=dgp_seed, **kwargs)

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
            covs = {int(v["nominal"] * 100): v["coverage"] for v in res.values()}
            elapsed = time.time() - t0
            status = "PASS" if n_pass == n_total else ("PARTIAL" if n_pass > 0 else "FAIL")
            print(f"{dgp_id:8s} x {method:45s} | "
                  f"90%={covs.get(90, float('nan')):.4f} "
                  f"95%={covs.get(95, float('nan')):.4f} "
                  f"99%={covs.get(99, float('nan')):.4f} | "
                  f"({n_pass}/{n_total}) [{elapsed:.1f}s] {status}")
        except Exception as e:
            print(f"{dgp_id:8s} x {method:45s} ERROR: {e}")

        del y, X

    total_elapsed = time.time() - total_start
    print(f"\nComplete in {total_elapsed:.1f}s")


if __name__ == "__main__":
    main()
