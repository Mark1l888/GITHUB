"""
runner_ac_ci.py — AC-11 CI coverage completion runner (staging).

Computes empirical CI coverage for bootstrap / wild-bootstrap / subsampling
methods (and HAC for verification) on size-valid DGPs with constant β₁,
per preregistration v1.1.0-FIXED §12.

Uses existing preregistered seeds and DGP specifications — deterministic
reproduction of the original experimental samples. Does NOT modify existing
Validation A/B results. Saves CI coverage results separately.

Method × DGP combinations: only those where the method is size-valid
(per per-DGP results from Validation A/B).

CI construction:
- Bootstrap / wild-bootstrap: percentile method, centered at observed OLS β
- Subsampling: percentile method on subsample slope statistics
- HAC: analytical β ± crit × se (for verification)

MC CI: binomial CI around nominal coverage at n_rep replications.

Outputs:
  ci_coverage_validation_A.json
  ci_coverage_validation_B.json
  Each: {dgp_id: {method: {conf_level: {covered, valid, coverage, nominal,
      mc_ci_lo, mc_ci_hi, pass_mc_ci, true_beta}}}}
"""

from __future__ import annotations

import json
import math
import os
import sys
import time
from datetime import datetime, timezone

import numpy as np

# ---------------------------------------------------------------------------
# Paths: staging code + original 20261125 workspace results
# ---------------------------------------------------------------------------
STAGING_ROOT = os.path.dirname(os.path.abspath(__file__))
STAGING_WORKSPACE = os.path.dirname(STAGING_ROOT)  # ...\AC11_CI_COVERAGE_STAGING

CODE_DIR = os.path.join(STAGING_ROOT)
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

# Original 20261125 workspace (source of DGP specs, seeds, per-DGP results)
AC2025_ROOT = r"D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC"
AC2025_CODE = os.path.join(AC2025_ROOT, "code")
AC2025_RESULTS = os.path.join(AC2025_ROOT, "results")

if AC2025_CODE not in sys.path:
    sys.path.insert(0, AC2025_CODE)

import dgp_ac  # noqa: E402
import stats_ac_ci  # noqa: E402  (staging CI functions)

# ---------------------------------------------------------------------------
# Configuration (matches preregistration v1.1.0-FIXED)
# ---------------------------------------------------------------------------
CONFIG = {
    "phase": "AC-11 CI coverage",
    "n_rep": 10000,
    "n": 300,
    "alpha": 0.05,
    "n_bootstrap": 2000,
    "block_len": 11,  # max(2, round(300^(1/3))) = 7, but prereg §3 says block_len=11 for v1.1.0
    "ci_levels": [0.90, 0.95, 0.99],
    "seeds": {
        "validation_A": 2026112502,
        "validation_B": 2026112503,
    },
    # Bootstrap/wild-bootstrap/subsampling methods for CI coverage
    "ci_methods": [
        "block_bootstrap",
        "stationary_bootstrap",
        "wild_bootstrap_rademacher",
        "wild_bootstrap_mammen",
        "dependent_wild_bootstrap_rademacher",
        "dependent_wild_bootstrap_mammen",
        "block_wild_bootstrap_rademacher",
        "block_wild_bootstrap_mammen",
        "subsampling_regression",
    ],
    # HAC methods for verification
    "hac_methods": ["hac_fixed_lag", "hac_andrews"],
    # Batch size for bootstrap computations
    "batch_size": 100,
    # Output directory
    "output_dir": os.path.join(STAGING_WORKSPACE, "results"),
}


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def save_json(obj, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, default=str)


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def mc_ci_coverage(nominal, n_rep, confidence=0.95):
    """Monte Carlo CI around nominal coverage rate."""
    se = math.sqrt(nominal * (1.0 - nominal) / n_rep)
    z = 1.96
    return nominal - z * se, nominal + z * se, se


def coverage_pass(coverage, nominal, n_rep):
    """Check if empirical coverage is within MC CI of nominal."""
    mc_lo, mc_hi, _ = mc_ci_coverage(nominal, n_rep)
    return mc_lo <= coverage <= mc_hi, mc_lo, mc_hi


# ---------------------------------------------------------------------------
# DGP generation (deterministic, using saved dgp_seed from per-DGP files)
# ---------------------------------------------------------------------------

def generate_scenario_from_dgp_file(dgp_file, beta1=None):
    """Load per-DGP file and regenerate (y, X) using saved dgp_seed."""
    d = load_json(dgp_file)
    dgp_id = d["dgp_id"]
    kind = d["kind"]
    n = d["n"]
    dgp_seed = d["dgp_seed"]
    beta1_true = d.get("beta1_true", 0.0)
    dgp_structure = d.get("dgp_structure", "unknown")

    if kind == "negative":
        spec = dgp_ac.NEGATIVE_CONTROL_DGPS[dgp_id]
        kwargs = dict(spec["kwargs"])
        kwargs["beta1"] = 0.0
        y, X = spec["func"](n, CONFIG["n_rep"], seed=dgp_seed, **kwargs)
    else:
        spec = dgp_ac.POSITIVE_CONTROL_DGPS[dgp_id]
        kwargs = dict(spec["kwargs"])
        if dgp_id == "AC-P9":
            kwargs["beta_weak"] = 0.10
            kwargs["beta_strong"] = 0.40
            b1 = None  # regime-switching, no constant beta1
        else:
            kwargs["beta1"] = beta1 if beta1 is not None else beta1_true
            b1 = kwargs["beta1"]
        y, X = spec["func"](n, CONFIG["n_rep"], seed=dgp_seed, **kwargs)
        beta1_true = b1

    return y, X, beta1_true, dgp_structure, d


# ---------------------------------------------------------------------------
# CI coverage computation for a single DGP × method
# ---------------------------------------------------------------------------

def compute_ci_coverage_for_dgp_method(y, X, beta1_true, method_name, cfg):
    """Compute CI coverage for one DGP × method combination.

    Returns dict with per-conf-level coverage results.
    """
    n_rep = cfg["n_rep"]
    n_boot = cfg["n_bootstrap"]
    block_len = cfg["block_len"]
    batch_size = cfg["batch_size"]
    ci_levels = cfg["ci_levels"]

    results = {}

    # ---- HAC methods (analytical CI) ----
    if method_name == "hac_fixed_lag":
        import stats_ac  # noqa: E402
        lag = cfg.get("hac_lag", 4)
        if lag >= cfg["n"]:
            lag = cfg["n"] - 1
        out = stats_ac.newey_west_regression(y, X, lag=lag, use_t=True,
                                             finite_sample_correction=True)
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
                "covered": cov["covered"],
                "valid": cov["valid"],
                "coverage": cov["coverage"],
                "nominal": conf,
                "mc_ci_lo": mc_lo,
                "mc_ci_hi": mc_hi,
                "pass_mc_ci": pass_mc,
                "true_beta": float(beta1_true),
                "method": method_name,
            }

    elif method_name == "hac_andrews":
        import stats_ac  # noqa: E402
        out = stats_ac.newey_west_regression_andrews(y, X, use_t=True,
                                                      finite_sample_correction=True)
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
                "covered": cov["covered"],
                "valid": cov["valid"],
                "coverage": cov["coverage"],
                "nominal": conf,
                "mc_ci_lo": mc_lo,
                "mc_ci_hi": mc_hi,
                "pass_mc_ci": pass_mc,
                "true_beta": float(beta1_true),
                "method": method_name,
            }

    # ---- Bootstrap / wild-bootstrap / subsampling (percentile CI) ----
    elif method_name == "block_bootstrap":
        out = stats_ac_ci.block_bootstrap_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            block_len=block_len, seed=42, batch_size=batch_size)
        ci = stats_ac_ci._percentile_ci_from_samples(out["beta_boot"],
                                                      conf_levels=ci_levels)
        for conf in ci_levels:
            key = f"{int(conf * 100)}%"
            ci_lo = ci[key]["lo"]
            ci_hi = ci[key]["hi"]
            cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true)
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
            results[key] = {
                "covered": cov["covered"],
                "valid": cov["valid"],
                "coverage": cov["coverage"],
                "nominal": conf,
                "mc_ci_lo": mc_lo,
                "mc_ci_hi": mc_hi,
                "pass_mc_ci": pass_mc,
                "true_beta": float(beta1_true),
                "method": method_name,
                "n_bootstrap": n_boot,
                "block_len": block_len,
            }

    elif method_name == "stationary_bootstrap":
        p = 1.0 / block_len
        out = stats_ac_ci.stationary_bootstrap_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            p=p, seed=42, batch_size=batch_size)
        ci = stats_ac_ci._percentile_ci_from_samples(out["beta_boot"],
                                                      conf_levels=ci_levels)
        for conf in ci_levels:
            key = f"{int(conf * 100)}%"
            ci_lo = ci[key]["lo"]
            ci_hi = ci[key]["hi"]
            cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true)
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
            results[key] = {
                "covered": cov["covered"],
                "valid": cov["valid"],
                "coverage": cov["coverage"],
                "nominal": conf,
                "mc_ci_lo": mc_lo,
                "mc_ci_hi": mc_hi,
                "pass_mc_ci": pass_mc,
                "true_beta": float(beta1_true),
                "method": method_name,
                "n_bootstrap": n_boot,
                "p": p,
            }

    elif method_name == "wild_bootstrap_rademacher":
        out = stats_ac_ci.wild_bootstrap_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=42, distribution="rademacher", batch_size=batch_size)
        ci = stats_ac_ci._percentile_ci_from_samples(out["beta_boot"],
                                                      conf_levels=ci_levels)
        for conf in ci_levels:
            key = f"{int(conf * 100)}%"
            ci_lo = ci[key]["lo"]
            ci_hi = ci[key]["hi"]
            cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true)
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
            results[key] = {
                "covered": cov["covered"],
                "valid": cov["valid"],
                "coverage": cov["coverage"],
                "nominal": conf,
                "mc_ci_lo": mc_lo,
                "mc_ci_hi": mc_hi,
                "pass_mc_ci": pass_mc,
                "true_beta": float(beta1_true),
                "method": method_name,
                "n_bootstrap": n_boot,
                "distribution": "rademacher",
            }

    elif method_name == "wild_bootstrap_mammen":
        out = stats_ac_ci.wild_bootstrap_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=42, distribution="mammen", batch_size=batch_size)
        ci = stats_ac_ci._percentile_ci_from_samples(out["beta_boot"],
                                                      conf_levels=ci_levels)
        for conf in ci_levels:
            key = f"{int(conf * 100)}%"
            ci_lo = ci[key]["lo"]
            ci_hi = ci[key]["hi"]
            cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true)
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
            results[key] = {
                "covered": cov["covered"],
                "valid": cov["valid"],
                "coverage": cov["coverage"],
                "nominal": conf,
                "mc_ci_lo": mc_lo,
                "mc_ci_hi": mc_hi,
                "pass_mc_ci": pass_mc,
                "true_beta": float(beta1_true),
                "method": method_name,
                "n_bootstrap": n_boot,
                "distribution": "mammen",
            }

    elif method_name == "dependent_wild_bootstrap_rademacher":
        out = stats_ac_ci.dependent_wild_bootstrap_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=42, distribution="rademacher", batch_size=batch_size)
        ci = stats_ac_ci._percentile_ci_from_samples(out["beta_boot"],
                                                      conf_levels=ci_levels)
        for conf in ci_levels:
            key = f"{int(conf * 100)}%"
            ci_lo = ci[key]["lo"]
            ci_hi = ci[key]["hi"]
            cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true)
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
            results[key] = {
                "covered": cov["covered"],
                "valid": cov["valid"],
                "coverage": cov["coverage"],
                "nominal": conf,
                "mc_ci_lo": mc_lo,
                "mc_ci_hi": mc_hi,
                "pass_mc_ci": pass_mc,
                "true_beta": float(beta1_true),
                "method": method_name,
                "n_bootstrap": n_boot,
                "distribution": "rademacher",
                "ar_coeff": out.get("ar_coeff"),
            }

    elif method_name == "dependent_wild_bootstrap_mammen":
        out = stats_ac_ci.dependent_wild_bootstrap_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=42, distribution="mammen", batch_size=batch_size)
        ci = stats_ac_ci._percentile_ci_from_samples(out["beta_boot"],
                                                      conf_levels=ci_levels)
        for conf in ci_levels:
            key = f"{int(conf * 100)}%"
            ci_lo = ci[key]["lo"]
            ci_hi = ci[key]["hi"]
            cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true)
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
            results[key] = {
                "covered": cov["covered"],
                "valid": cov["valid"],
                "coverage": cov["coverage"],
                "nominal": conf,
                "mc_ci_lo": mc_lo,
                "mc_ci_hi": mc_hi,
                "pass_mc_ci": pass_mc,
                "true_beta": float(beta1_true),
                "method": method_name,
                "n_bootstrap": n_boot,
                "distribution": "mammen",
                "ar_coeff": out.get("ar_coeff"),
            }

    elif method_name == "block_wild_bootstrap_rademacher":
        out = stats_ac_ci.block_wild_bootstrap_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            block_len=block_len, seed=42,
            distribution="rademacher", batch_size=batch_size)
        ci = stats_ac_ci._percentile_ci_from_samples(out["beta_boot"],
                                                      conf_levels=ci_levels)
        for conf in ci_levels:
            key = f"{int(conf * 100)}%"
            ci_lo = ci[key]["lo"]
            ci_hi = ci[key]["hi"]
            cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true)
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
            results[key] = {
                "covered": cov["covered"],
                "valid": cov["valid"],
                "coverage": cov["coverage"],
                "nominal": conf,
                "mc_ci_lo": mc_lo,
                "mc_ci_hi": mc_hi,
                "pass_mc_ci": pass_mc,
                "true_beta": float(beta1_true),
                "method": method_name,
                "n_bootstrap": n_boot,
                "block_len": block_len,
                "distribution": "rademacher",
            }

    elif method_name == "block_wild_bootstrap_mammen":
        out = stats_ac_ci.block_wild_bootstrap_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            block_len=block_len, seed=42,
            distribution="mammen", batch_size=batch_size)
        ci = stats_ac_ci._percentile_ci_from_samples(out["beta_boot"],
                                                      conf_levels=ci_levels)
        for conf in ci_levels:
            key = f"{int(conf * 100)}%"
            ci_lo = ci[key]["lo"]
            ci_hi = ci[key]["hi"]
            cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true)
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
            results[key] = {
                "covered": cov["covered"],
                "valid": cov["valid"],
                "coverage": cov["coverage"],
                "nominal": conf,
                "mc_ci_lo": mc_lo,
                "mc_ci_hi": mc_hi,
                "pass_mc_ci": pass_mc,
                "true_beta": float(beta1_true),
                "method": method_name,
                "n_bootstrap": n_boot,
                "block_len": block_len,
                "distribution": "mammen",
            }

    elif method_name == "subsampling_regression":
        out = stats_ac_ci.subsampling_ci_samples(
            y, X, coef_index=1, n_subsample=None,
            block_len=block_len, seed=42, studentized=True,
            batch_size=batch_size)
        ci = stats_ac_ci._percentile_ci_from_samples(out["stat_boot"],
                                                      conf_levels=ci_levels)
        for conf in ci_levels:
            key = f"{int(conf * 100)}%"
            ci_lo = ci[key]["lo"]
            ci_hi = ci[key]["hi"]
            cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true)
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
            results[key] = {
                "covered": cov["covered"],
                "valid": cov["valid"],
                "coverage": cov["coverage"],
                "nominal": conf,
                "mc_ci_lo": mc_lo,
                "mc_ci_hi": mc_hi,
                "pass_mc_ci": pass_mc,
                "true_beta": float(beta1_true),
                "method": method_name,
                "block_len": block_len,
                "n_subsample": out.get("n_subsample"),
                "studentized": True,
            }

    else:
        raise ValueError(f"Unknown CI method: {method_name}")

    return results


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def run_validation(batch, size_valid_matrix, all_methods):
    """Run CI coverage computation for one validation batch."""
    seed = CONFIG["seeds"][batch]
    res_dir = os.path.join(AC2025_RESULTS, batch.lower())
    output_dir = CONFIG["output_dir"]

    # Get per-DGP files for this validation
    dgp_files = sorted([f for f in os.listdir(res_dir)
                        if f.startswith("dgp_") and f.endswith(".json")])

    # Determine which methods are size-valid per DGP
    # We read from the per-DGP files directly
    dgp_size_valid = {}
    for df in dgp_files:
        d = load_json(os.path.join(res_dir, df))
        dgp_id = d["dgp_id"]
        sv_methods = [m for m, s in d.get("methods", {}).items()
                      if s.get("size_valid", False)]
        dgp_size_valid[dgp_id] = sv_methods

    # Build list of (dgp_id, method) combinations to compute
    # Only bootstrap/wild-bootstrap/subsampling methods on size-valid DGPs
    # Plus HAC methods on DGPs where they are size-valid
    compute_list = []
    for df in dgp_files:
        d = load_json(os.path.join(res_dir, df))
        dgp_id = d["dgp_id"]
        kind = d["kind"]
        beta1_true = d.get("beta1_true", 0.0)

        # Skip AC-P9 (regime-switching) for coverage acceptance per §12
        if dgp_id == "AC-P9":
            continue

        sv_methods = dgp_size_valid.get(dgp_id, [])

        # CI methods (bootstrap/wild-bootstrap/subsampling) on size-valid DGPs
        for m in CONFIG["ci_methods"]:
            if m in sv_methods:
                compute_list.append((dgp_id, m, kind, beta1_true))

        # HAC methods on size-valid DGPs (for verification)
        for m in CONFIG["hac_methods"]:
            if m in sv_methods:
                compute_list.append((dgp_id, m, kind, beta1_true))

    print(f"\n=== Validation {batch} (seed={seed}) ===")
    print(f"CI coverage computations: {len(compute_list)} "
          f"({len([c for c in compute_list if c[1] in CONFIG['ci_methods']])} bootstrap/wild/subsampling, "
          f"{len([c for c in compute_list if c[1] in CONFIG['hac_methods']])} HAC)")

    all_results = {}
    start_time = time.time()

    for i, (dgp_id, method, kind, beta1_true) in enumerate(compute_list):
        df = f"dgp_{dgp_id}.json"
        if kind == "positive":
            # Find the right beta1 file
            # beta1_true is stored in the file; we need to match
            # For positive controls, files are named dgp_AC-P*_beta1_X.X.json
            # We need to find the file matching this beta1
            pass  # handled below

        # Reload the specific per-DGP file (handles positive beta1 variants)
        if kind == "positive":
            # Find file with matching beta1
            beta1_str = str(beta1_true)
            # Try common formats
            found_file = None
            for df2 in dgp_files:
                if dgp_id in df2 and beta1_str in df2:
                    found_file = df2
                    break
            if found_file is None:
                print(f"  SKIP {dgp_id} {method}: no file for beta1={beta1_true}")
                continue
            df = found_file

        dgp_file = os.path.join(res_dir, df)
        t0 = time.time()

        try:
            y, X, beta1_true_final, structure, d = generate_scenario_from_dgp_file(dgp_file)
        except Exception as e:
            print(f"  ERROR {dgp_id} {method}: data generation failed: {e}")
            continue

        try:
            ci_results = compute_ci_coverage_for_dgp_method(
                y, X, beta1_true_final, method, CONFIG)
        except Exception as e:
            print(f"  ERROR {dgp_id} {method}: CI computation failed: {e}")
            continue

        elapsed = time.time() - t0
        n_pass = sum(1 for v in ci_results.values() if v["pass_mc_ci"])
        n_total = len(ci_results)

        # Store results
        if dgp_id not in all_results:
            all_results[dgp_id] = {
                "kind": kind,
                "structure": structure,
                "beta1_true": float(beta1_true_final),
                "n_rep": n_rep,
                "n": CONFIG["n"],
                "seed": seed,
                "methods": {},
            }
        all_results[dgp_id]["methods"][method] = ci_results

        # Progress log
        status = "PASS" if n_pass == n_total else ("PARTIAL" if n_pass > 0 else "FAIL")
        print(f"  [{i+1:3d}/{len(compute_list)}] {dgp_id:10s} {method:45s} "
              f"coverage={ci_results[f'{int(CONFIG[\"ci_levels\"][1]*100)}%']['coverage']:.4f} "
              f"({n_pass}/{n_total} pass) [{elapsed:.1f}s] {status}")

        # Free memory
        del y, X, ci_results

    # Save results
    output_path = os.path.join(output_dir, f"ci_coverage_{batch.lower()}.json")
    save_json(all_results, output_path)

    elapsed_total = time.time() - start_time
    print(f"\nValidation {batch} complete in {elapsed_total:.1f}s")
    print(f"Results saved to: {output_path}")

    # Summary
    total_combinations = 0
    total_pass = 0
    for dgp_id, d_data in all_results.items():
        for m, m_data in d_data["methods"].items():
            for conf_key, c_data in m_data.items():
                total_combinations += 1
                if c_data["pass_mc_ci"]:
                    total_pass += 1
    print(f"Coverage pass rate: {total_pass}/{total_combinations} "
          f"({100.0 * total_pass / max(1, total_combinations):.1f}%)")

    return all_results


def main():
    os.makedirs(CONFIG["output_dir"], exist_ok=True)

    print(f"=== AC-11 CI Coverage Completion Runner ===")
    print(f"Start: {now_iso()}")
    print(f"n_rep={CONFIG['n_rep']}, n={CONFIG['n']}, "
          f"n_bootstrap={CONFIG['n_bootstrap']}, block_len={CONFIG['block_len']}")
    print(f"CI levels: {CONFIG['ci_levels']}")
    print(f"Methods: {CONFIG['ci_methods']} + {CONFIG['hac_methods']}")

    # Load size-valid matrix from Validation A (structure is same for B)
    res_dir_A = os.path.join(AC2025_RESULTS, "validation_a")
    dgp_files_A = sorted([f for f in os.listdir(res_dir_A)
                          if f.startswith("dgp_") and f.endswith(".json")])

    # Read all methods from per-DGP files
    all_methods = set()
    for df in dgp_files_A:
        d = load_json(os.path.join(res_dir_A, df))
        all_methods.update(d.get("methods", {}).keys())
    all_methods = sorted(all_methods)

    print(f"\nAll methods found in per-DGP files: {len(all_methods)}")

    # Run Validation A
    results_A = run_validation("validation_A", None, all_methods)

    # Run Validation B
    results_B = run_validation("validation_B", None, all_methods)

    print(f"\n=== AC-11 CI Coverage Completion Finished ===")
    print(f"End: {now_iso()}")


if __name__ == "__main__":
    main()