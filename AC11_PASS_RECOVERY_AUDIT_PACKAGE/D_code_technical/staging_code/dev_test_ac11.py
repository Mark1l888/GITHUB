"""
AC-11 Development Test Harness — HYBRID 3.0 Phase AC-11 Remediation.

Purpose: Investigate root-cause failures and validate method fixes using
development data ONLY (seed 2026112701). Results are EXPLORATORY and
NOT used for confirmatory accept/reject decisions.

Tests cover:
- Subsampling block length (b=7, 11, 15) and centering variants
- HAC variants (fixed-lag, Andrews, prewhiten) on AC-N12
- DWB v2 centering verification
- RNG seed independence (per-DGP×method seeds)
- All bootstrap/wild-bootstrap/subsampling methods on all 12 null DGPs

Usage:  py dev_test_ac11.py [--quick]  (--quick uses n_rep=2000 for speed)
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from datetime import datetime, timezone

import numpy as np

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
CODE_DIR = r"D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\code"
AC2025_CODE = r"D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code"
for p in (CODE_DIR, AC2025_CODE):
    if p not in sys.path:
        sys.path.insert(0, p)

import dgp_ac
import stats_ac_ci
import stats_ac

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
DEV_SEED = 2026112701
N = 300
N_REP_DEV = 2000          # Development: smaller n_rep for speed
N_REP_FULL = 10000        # Confirmatory: preregistered n_rep
N_BOOT = 2000
CI_LEVELS = [0.90, 0.95, 0.99]
BATCH_SIZE = 100

# MC CI at n_rep=10000 (preregistered)
MC_CI_10K = {
    0.90: (0.8941, 0.9059),
    0.95: (0.9457, 0.9543),
    0.99: (0.9880, 0.9920),
}


def mc_ci_coverage(nominal, n_rep):
    se = math.sqrt(nominal * (1.0 - nominal) / n_rep)
    return nominal - 1.96 * se, nominal + 1.96 * se, se


def coverage_pass(coverage, nominal, n_rep):
    mc_lo, mc_hi, _ = mc_ci_coverage(nominal, n_rep)
    return mc_lo <= coverage <= mc_hi, mc_lo, mc_hi


def derive_dgp_seed(base_seed, tag):
    return (int(base_seed) * 1000003 + int(tag)) % (2**31 - 1)


# DGP tags (per run_ac11_confirmatory.py)
DGP_TAGS = {
    "AC-N1": 1, "AC-N2": 2, "AC-N3": 3, "AC-N4": 4, "AC-N5": 5,
    "AC-N6": 6, "AC-N7": 7, "AC-N8": 8, "AC-N9": 9, "AC-N10": 10,
    "AC-N11": 11, "AC-N12": 12,
    "AC-P1": 13, "AC-P2": 14, "AC-P3": 15, "AC-P4": 16, "AC-P5": 17,
    "AC-P6": 18, "AC-P7": 19, "AC-P8": 20, "AC-P9": 21, "AC-P10": 22,
}

# Method tags for independent seed derivation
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
    """Independent seed per (series, DGP, method) computation."""
    dtag = DGP_TAGS[dgp_id]
    mtag = METHOD_TAGS.get(method_name, 0)
    return (int(series_seed) * 1000003 + dtag * 1000 + mtag) % (2**31 - 1)


# ---------------------------------------------------------------------------
# DGP generation (null controls, beta1=0)
# ---------------------------------------------------------------------------
DGP_NEGATIVE_FUNCS = {
    "AC-N1": dgp_ac.dgp_AC_N1_iid,
    "AC-N2": dgp_ac.dgp_AC_N2_ar1_errors,
    "AC-N3": dgp_ac.dgp_AC_N3_persistent_x,
    "AC-N4": dgp_ac.dgp_AC_N4_hetero_time,
    "AC-N5": dgp_ac.dgp_AC_N5_x_dependent_variance,
    "AC-N6": dgp_ac.dgp_AC_N6_ar1_plus_hetero,
    "AC-N7": dgp_ac.dgp_AC_N7_near_unit_root,
    "AC-N8": dgp_ac.dgp_AC_N8_heavy_tails,
    "AC-N9": dgp_ac.dgp_AC_N9_structural_break,
    "AC-N10": dgp_ac.dgp_AC_N10_overlapping,
    "AC-N11": dgp_ac.dgp_AC_N11_dependent_hypotheses,
    "AC-N12": dgp_ac.dgp_AC_N12_combination,
}

DGP_NEGATIVE_KWARGS = {
    "AC-N1": {},
    "AC-N2": {"rho": 0.5},
    "AC-N3": {"rho_x": 0.9},
    "AC-N4": {},
    "AC-N5": {},
    "AC-N6": {"rho": 0.4},
    "AC-N7": {"rho_x": 0.98},
    "AC-N8": {"df": 5.0},
    "AC-N9": {"delta": 1.0},
    "AC-N10": {"H": 5},
    "AC-N11": {},
    "AC-N12": {"rho_x": 0.5, "rho": 0.3, "df": 5.0},
}

# Positive controls (subset for development)
DGP_POSITIVE_FUNCS = {
    "AC-P1": dgp_ac.dgp_AC_P1_iid,
    "AC-P3": dgp_ac.dgp_AC_P3_persistent_x,
    "AC-P6": dgp_ac.dgp_AC_P6_heavy_tails,
    "AC-P10": dgp_ac.dgp_AC_P10_combination,
}

DGP_POSITIVE_KWARGS = {
    "AC-P1": {},
    "AC-P3": {"rho_x": 0.9},
    "AC-P6": {"df": 5.0},
    "AC-P10": {"rho_x": 0.5, "rho": 0.3, "df": 5.0},
}

POSITIVE_EFFECTS = [0.10, 0.20, 0.40]


# ---------------------------------------------------------------------------
# CI computation variants
# ---------------------------------------------------------------------------

def compute_bootstrap_t_ci(y, X, beta1_true, method_name, cfg, use_independent_seed=True):
    """Compute CI coverage using bootstrap-t (studentized) procedure.

    Variants controlled by method_name:
      - block_bootstrap_studentized
      - stationary_bootstrap_studentized
      - wild_bootstrap_studentized_rademacher/mammen
      - dependent_wild_bootstrap_studentized_rademacher/mammen
      - block_wild_bootstrap_studentized_rademacher/mammen
      - subsampling_studentized_b7/b11/b15
    """
    n_rep = cfg["n_rep"]
    n_boot = cfg["n_bootstrap"]
    ci_levels = cfg["ci_levels"]
    block_len = cfg.get("block_len", 11)
    batch_size = cfg.get("batch_size", BATCH_SIZE)

    results = {}

    # Derive seed: independent per (series, DGP, method) if requested
    seed = cfg.get("seed", DEV_SEED)
    if use_independent_seed and "dgp_id" in cfg and "method_name" in cfg:
        seed = comp_seed(seed, cfg["dgp_id"], cfg["method_name"])

    if method_name == "block_bootstrap_studentized":
        out = stats_ac_ci.block_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            block_len=block_len, seed=seed, batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill(results, ci, beta1_true, ci_levels, n_rep, method_name,
              n_boot=n_boot, block_len=block_len)

    elif method_name == "stationary_bootstrap_studentized":
        p = 1.0 / block_len
        out = stats_ac_ci.stationary_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            p=p, seed=seed, batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill(results, ci, beta1_true, ci_levels, n_rep, method_name,
              n_boot=n_boot, p=p)

    elif method_name == "wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=seed, distribution="rademacher", batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill(results, ci, beta1_true, ci_levels, n_rep, method_name,
              n_boot=n_boot, distribution="rademacher")

    elif method_name == "wild_bootstrap_studentized_mammen":
        out = stats_ac_ci.wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=seed, distribution="mammen", batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill(results, ci, beta1_true, ci_levels, n_rep, method_name,
              n_boot=n_boot, distribution="mammen")

    elif method_name == "dependent_wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.dependent_wild_bootstrap_studentized_ci_samples_v2(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=seed, distribution="rademacher", batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill(results, ci, beta1_true, ci_levels, n_rep, method_name,
              n_boot=n_boot, distribution="rademacher",
              ar_coeff=out.get("ar_coeff"))

    elif method_name == "dependent_wild_bootstrap_studentized_mammen":
        out = stats_ac_ci.dependent_wild_bootstrap_studentized_ci_samples_v2(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=seed, distribution="mammen", batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill(results, ci, beta1_true, ci_levels, n_rep, method_name,
              n_boot=n_boot, distribution="mammen",
              ar_coeff=out.get("ar_coeff"))

    elif method_name == "block_wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.block_wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            block_len=block_len, seed=seed,
            distribution="rademacher", batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill(results, ci, beta1_true, ci_levels, n_rep, method_name,
              n_boot=n_boot, block_len=block_len, distribution="rademacher")

    elif method_name == "block_wild_bootstrap_studentized_mammen":
        out = stats_ac_ci.block_wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            block_len=block_len, seed=seed,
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
            seed=seed, batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["stat_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill(results, ci, beta1_true, ci_levels, n_rep, method_name,
              block_len=sub_b, n_subsample=out.get("n_subsample"),
              studentized=True)

    else:
        raise ValueError(f"Unknown bootstrap method: {method_name}")

    return results


def compute_hac_ci(y, X, beta1_true, method_name, cfg):
    """Compute HAC analytical CI coverage."""
    ci_levels = cfg["ci_levels"]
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
        pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, cfg["n_rep"])
        results[key] = {
            "covered": cov["covered"], "valid": cov["valid"],
            "coverage": cov["coverage"], "nominal": conf,
            "mc_ci_lo": mc_lo, "mc_ci_hi": mc_hi,
            "pass_mc_ci": pass_mc, "true_beta": float(beta1_true),
            "method": method_name,
        }
    return results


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


# ---------------------------------------------------------------------------
# Test runner
# ---------------------------------------------------------------------------

def run_dgp_method(dgp_id, dgp_func, kwargs, beta1_true, method_name,
                   n_rep, seed, block_len=11, use_independent_seed=True,
                   is_positive=False):
    """Run one DGP × method combination and return results."""
    dgp_seed = derive_dgp_seed(seed, DGP_TAGS[dgp_id])
    func_kwargs = dict(kwargs)
    func_kwargs["beta1"] = beta1_true
    if dgp_id == "AC-P9":
        func_kwargs["beta_weak"] = 0.10
        func_kwargs["beta_strong"] = 0.40
    y, X = dgp_func(N, n_rep, seed=dgp_seed, **func_kwargs)

    cfg = {
        "n_rep": n_rep, "n": N, "n_bootstrap": N_BOOT,
        "block_len": block_len, "ci_levels": CI_LEVELS,
        "batch_size": BATCH_SIZE, "seed": seed,
        "dgp_id": dgp_id, "method_name": method_name,
    }

    if method_name.startswith("hac_"):
        results = compute_hac_ci(y, X, beta1_true, method_name, cfg)
    else:
        results = compute_bootstrap_t_ci(y, X, beta1_true, method_name, cfg,
                                         use_independent_seed=use_independent_seed)

    del y, X
    return results


def summarize(results):
    """Summarize: count pass/fail across levels."""
    n_pass = sum(1 for v in results.values() if v["pass_mc_ci"])
    n_total = len(results)
    covs = {f"{int(v['nominal']*100)}%": v["coverage"] for v in results.values()}
    return n_pass, n_total, covs


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true",
                        help="Use n_rep=2000 for fast development testing")
    parser.add_argument("--dgp", type=str, default=None,
                        help="Run only a specific DGP (e.g. AC-N12)")
    args = parser.parse_args()

    n_rep = N_REP_DEV if args.quick else N_REP_FULL
    print(f"=== AC-11 Development Test Harness ===")
    print(f"Mode: {'QUICK (n_rep={n_rep})' if args.quick else 'FULL (n_rep={n_rep})'}")
    print(f"Dev seed: {DEV_SEED}, N={N}, n_bootstrap={N_BOOT}")
    print(f"CI levels: {CI_LEVELS}")
    print(f"MC CI (n_rep=10000): 90%=[0.8941,0.9059], 95%=[0.9457,0.9543], 99%=[0.9880,0.9920]")
    print()

    # Build test list
    test_list = []
    target_dgp = args.dgp

    # Null DGPs
    for dgp_id in sorted(DGP_NEGATIVE_FUNCS.keys()):
        if target_dgp and dgp_id != target_dgp:
            continue
        func = DGP_NEGATIVE_FUNCS[dgp_id]
        kwargs = DGP_NEGATIVE_KWARGS[dgp_id]
        test_list.append((dgp_id, func, kwargs, 0.0, "negative"))

    # Positive DGPs (subset)
    for dgp_id in sorted(DGP_POSITIVE_FUNCS.keys()):
        if target_dgp and dgp_id != target_dgp:
            continue
        for beta1 in POSITIVE_EFFECTS:
            func = DGP_POSITIVE_FUNCS[dgp_id]
            kwargs = DGP_POSITIVE_KWARGS[dgp_id]
            test_list.append((f"{dgp_id} b={beta1}", func, kwargs, beta1, "positive"))

    # Methods to test
    methods = [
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

    # Applicability: which methods per DGP structure
    # (Simplified: test all methods on all DGPs for development; applicability
    #  matrix is defined in the preregistration.)
    all_results = {}
    total_start = time.time()

    for i, (dgp_label, dgp_func, kwargs, beta1, kind) in enumerate(test_list):
        dgp_id = dgp_label.split(" b=")[0]
        print(f"\n{'='*70}")
        print(f"[{i+1}/{len(test_list)}] {dgp_label} (beta1={beta1}, {kind})")
        print(f"{'='*70}")

        dgp_results = {}
        for method in methods:
            t0 = time.time()
            try:
                res = run_dgp_method(dgp_id, dgp_func, kwargs, beta1, method,
                                     n_rep, DEV_SEED,
                                     use_independent_seed=True)
                n_pass, n_total, covs = summarize(res)
                elapsed = time.time() - t0
                status = "PASS" if n_pass == n_total else ("PARTIAL" if n_pass > 0 else "FAIL")
                cov95 = res.get("95%", {}).get("coverage", float("nan"))
                print(f"  {method:45s} cov95={cov95:.4f} ({n_pass}/{n_total}) [{elapsed:.1f}s] {status}")
                dgp_results[method] = res
            except Exception as e:
                print(f"  {method:45s} ERROR: {e}")
                dgp_results[method] = {"error": str(e)}

        all_results[dgp_label] = {
            "kind": kind, "beta1": beta1, "dgp_id": dgp_id,
            "methods": dgp_results,
        }

    total_elapsed = time.time() - total_start
    print(f"\n{'='*70}")
    print(f"COMPLETE in {total_elapsed:.1f}s")
    print(f"{'='*70}")

    # Summary table
    print("\n--- Summary (coverage at 95%) ---")
    print(f"{'DGP':12s} {'Method':45s} {'90%':8s} {'95%':8s} {'99%':8s} {'Status':8s}")
    for dgp_label, d_data in all_results.items():
        for method, res in d_data["methods"].items():
            if "error" in res:
                continue
            covs = {}
            n_pass = 0
            n_total = 0
            for key, v in res.items():
                lvl = int(v["nominal"] * 100)
                covs[lvl] = v["coverage"]
                if v["pass_mc_ci"]:
                    n_pass += 1
                n_total += 1
            status = "PASS" if n_pass == n_total else ("PARTIAL" if n_pass > 0 else "FAIL")
            print(f"{d_data['dgp_id']:12s} {method:45s} "
                  f"{covs.get(90, float('nan')):8.4f} "
                  f"{covs.get(95, float('nan')):8.4f} "
                  f"{covs.get(99, float('nan')):8.4f} {status:8s}")

    # Save results
    out_path = os.path.join(CODE_DIR, "results",
                            f"dev_test_ac11_{'quick' if args.quick else 'full'}_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(all_results, f, indent=2, default=str)
    print(f"\nResults saved to: {out_path}")


if __name__ == "__main__":
    main()
