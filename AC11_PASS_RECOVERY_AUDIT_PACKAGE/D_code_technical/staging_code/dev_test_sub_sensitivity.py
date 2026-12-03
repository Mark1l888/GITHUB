"""
AC-11 Phase 2: Subsampling block-length sensitivity investigation (DEVELOPMENT ONLY).

Tests studentized subsampling CI with block lengths b = 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 20
on all 12 negative-control DGPs at n=300, n_rep=2000 (development).

Key questions:
1. floor vs ceil: floor(300^(1/3)) = 6, ceil = 7, round = 7
2. Does any b achieve coverage at all 3 levels (90/95/99) on any DGP?
3. Is the problem implementation, block-length, finite-sample, or fundamental?

Uses DEVELOPMENT seed 2026112701 only — NOT confirmation seeds.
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

DEV_SEED = 2026112701
N = 300
N_REP = 2000  # Development — MC CI is wider, used for screening
CI_LEVELS = [0.90, 0.95, 0.99]

# MC CI at n_rep=2000
def mc_ci(nominal, n_rep):
    se = math.sqrt(nominal * (1.0 - nominal) / n_rep)
    return nominal - 1.96 * se, nominal + 1.96 * se

MC_CI = {conf: mc_ci(conf, N_REP) for conf in CI_LEVELS}

DGP_TAGS = {
    "AC-N1": 1, "AC-N2": 2, "AC-N3": 3, "AC-N4": 4, "AC-N5": 5,
    "AC-N6": 6, "AC-N7": 7, "AC-N8": 8, "AC-N9": 9, "AC-N10": 10,
    "AC-N11": 11, "AC-N12": 12,
}

def derive_dgp_seed(base_seed, tag):
    return (int(base_seed) * 1000003 + int(tag)) % (2**31 - 1)

DGP_NEGATIVE = {
    "AC-N2": (dgp_ac.dgp_AC_N2_ar1_errors, {"rho": 0.5}, 0.0, "AR errors rho=0.5"),
    "AC-N3": (dgp_ac.dgp_AC_N3_persistent_x, {"rho_x": 0.9}, 0.0, "Persistent x rho=0.9"),
    "AC-N4": (dgp_ac.dgp_AC_N4_hetero_time, {}, 0.0, "Hetero time"),
    "AC-N5": (dgp_ac.dgp_AC_N5_x_dependent_variance, {}, 0.0, "X-linked hetero"),
    "AC-N6": (dgp_ac.dgp_AC_N6_ar1_plus_hetero, {"rho": 0.4}, 0.0, "Serial + hetero rho=0.4"),
    "AC-N7": (dgp_ac.dgp_AC_N7_near_unit_root, {"rho_x": 0.98}, 0.0, "Near-unit-root x rho=0.98"),
    "AC-N8": (dgp_ac.dgp_AC_N8_heavy_tails, {"df": 5.0}, 0.0, "Heavy tails t(5)"),
    "AC-N9": (dgp_ac.dgp_AC_N9_structural_break, {"delta": 1.0}, 0.0, "Structural break"),
}

BLOCK_LENGTHS = [4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 20]


def test_subs(dgp_id, block_len, seed):
    """Run studentized subsampling CI for one DGP × block length."""
    func, kwargs, beta1, _ = DGP_NEGATIVE[dgp_id]
    dgp_seed = derive_dgp_seed(seed, DGP_TAGS[dgp_id])
    y, X = func(N, N_REP, beta1=beta1, seed=dgp_seed, **kwargs)

    out = stats_ac_ci.subsampling_studentized_ci_samples(
        y, X, coef_index=1, block_len=block_len, seed=seed, batch_size=100)
    ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
        out["stat_boot"], out["beta_obs"], out["se_obs"],
        conf_levels=CI_LEVELS)

    results = {}
    for conf in CI_LEVELS:
        key = f"{int(conf * 100)}%"
        ci_lo = ci[key]["lo"]
        ci_hi = ci[key]["hi"]
        cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1)
        mc_lo, mc_hi = MC_CI[conf]
        pass_mc = mc_lo <= cov["coverage"] <= mc_hi
        results[key] = {
            "coverage": cov["coverage"],
            "valid": cov["valid"],
            "pass": pass_mc,
            "mc_lo": mc_lo,
            "mc_hi": mc_hi,
        }

    del y, X
    return results


def main():
    print("=" * 100)
    print("AC-11 Phase 2: Subsampling block-length sensitivity (DEVELOPMENT, n_rep=2000)")
    print(f"N={N}, DEV_SEED={DEV_SEED}")
    print(f"300^(1/3) = {N ** (1.0 / 3.0):.6f}, floor = {math.floor(N ** (1.0 / 3.0))}, "
          f"ceil = {math.ceil(N ** (1.0 / 3.0))}")
    print()
    print("MC CI (n_rep=2000): 90%=[{:.4f},{:.4f}], 95%=[{:.4f},{:.4f}], 99%=[{:.4f},{:.4f}]".format(
        *MC_CI[0.90], *MC_CI[0.95], *MC_CI[0.99]))
    print()
    print(f"{'DGP':8s} {'Structure':22s} {'b':>3s} | 90%      95%      99%  | Status")
    print("-" * 100)

    all_results = {}
    any_pass_all = False

    for dgp_id in sorted(DGP_NEGATIVE.keys()):
        func, kwargs, beta1, struct = DGP_NEGATIVE[dgp_id]
        dgp_results = {}
        for b in BLOCK_LENGTHS:
            t0 = time.time()
            res = test_subs(dgp_id, b, DEV_SEED)
            elapsed = time.time() - t0
            dgp_results[b] = res

            covs = []
            passes = []
            for key in sorted(res.keys(), key=lambda k: int(k.rstrip('%'))):
                v = res[key]
                covs.append(f"{v['coverage']:.4f}")
                passes.append("P" if v["pass"] else "F")
            all_pass = all(v["pass"] for v in res.values())
            if all_pass:
                any_pass_all = True
            status = "PASS_ALL" if all_pass else ("PARTIAL" if any(passes) else "FAIL_ALL")
            print(f"{dgp_id:8s} {struct:22s} {b:>3d} | " + "  ".join(covs) +
                  f"  | " + " ".join(passes) + f"  [{elapsed:.1f}s] {status}")

        all_results[dgp_id] = dgp_results

    print()
    print("=" * 100)
    print(f"SUMMARY: Any DGP passes all 3 levels at any b: {any_pass_all}")
    print()
    print("Best block length per DGP (by number of passing levels):")
    for dgp_id in sorted(DGP_NEGATIVE.keys()):
        best_b = None
        best_count = -1
        best_covs = None
        for b in BLOCK_LENGTHS:
            res = all_results[dgp_id][b]
            count = sum(1 for v in res.values() if v["pass"])
            if count > best_count:
                best_count = count
                best_b = b
                best_covs = [f"{v['coverage']:.4f}" for v in res.values()]
        print(f"  {dgp_id:8s}: b={best_b} ({best_count}/3 levels pass), covs={best_covs}")


if __name__ == "__main__":
    main()
