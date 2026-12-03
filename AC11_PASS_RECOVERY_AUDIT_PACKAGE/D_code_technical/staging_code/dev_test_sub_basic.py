"""
Test alternative subsampling CI: basic/bootstrap-pivotal recentred CI.
CI = [2*beta_obs - q_{1-alpha/2}(beta_sub), 2*beta_obs - q_{alpha/2}(beta_sub)]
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
N_REP = 10000
CI_LEVELS = [0.90, 0.95, 0.99]

DGP_TAGS = {
    "AC-N1": 1, "AC-N2": 2, "AC-N3": 3, "AC-N4": 4, "AC-N5": 5,
    "AC-N6": 6, "AC-N7": 7, "AC-N8": 8, "AC-N9": 9, "AC-N10": 10,
    "AC-N11": 11, "AC-N12": 12,
}

def derive_dgp_seed(base_seed, tag):
    return (int(base_seed) * 1000003 + int(tag)) % (2**31 - 1)

def mc_ci_coverage(nominal, n_rep):
    se = math.sqrt(nominal * (1.0 - nominal) / n_rep)
    return nominal - 1.96 * se, nominal + 1.96 * se, se

def coverage_pass(coverage, nominal, n_rep):
    mc_lo, mc_hi, _ = mc_ci_coverage(nominal, n_rep)
    return mc_lo <= coverage <= mc_hi, mc_lo, mc_hi

DGP_NEGATIVE = {
    "AC-N1": (dgp_ac.dgp_AC_N1_iid, {}, 0.0),
    "AC-N2": (dgp_ac.dgp_AC_N2_ar1_errors, {"rho": 0.5}, 0.0),
    "AC-N4": (dgp_ac.dgp_AC_N4_hetero_time, {}, 0.0),
    "AC-N6": (dgp_ac.dgp_AC_N6_ar1_plus_hetero, {"rho": 0.4}, 0.0),
    "AC-N8": (dgp_ac.dgp_AC_N8_heavy_tails, {"df": 5.0}, 0.0),
    "AC-N12": (dgp_ac.dgp_AC_N12_combination, {"rho_x": 0.5, "rho": 0.3, "df": 5.0}, 0.0),
}

def test_sub_basic(dgp_id, block_len):
    func, kwargs, beta1 = DGP_NEGATIVE[dgp_id]
    dgp_seed = derive_dgp_seed(DEV_SEED, DGP_TAGS[dgp_id])
    y, X = func(N, N_REP, beta1=beta1, seed=dgp_seed, **kwargs)

    # Get subsample slopes
    out = stats_ac_ci.subsampling_studentized_ci_samples(
        y, X, coef_index=1, block_len=block_len, seed=DEV_SEED, batch_size=100)
    beta_sub = out["beta_boot"]  # (n_sub, R)
    beta_obs = out["beta_obs"]   # (R,)

    results = {}
    for conf in CI_LEVELS:
        alpha = 1.0 - conf
        lo_q = alpha / 2.0
        hi_q = 1.0 - alpha / 2.0
        q_lo = np.quantile(beta_sub, lo_q, axis=0)  # (R,)
        q_hi = np.quantile(beta_sub, hi_q, axis=0)  # (R,)
        # Basic/bootstrap-pivotal CI: [2*beta_obs - q_hi, 2*beta_obs - q_lo]
        ci_lo = 2.0 * beta_obs - q_hi
        ci_hi = 2.0 * beta_obs - q_lo
        cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1)
        pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, N_REP)
        results[f"{int(conf*100)}%"] = {
            "coverage": cov["coverage"], "pass": pass_mc,
            "mc_lo": mc_lo, "mc_hi": mc_hi,
        }

    del y, X
    return results


def main():
    print(f"=== Subsampling Basic/Bootstrap-Pivotal CI ===")
    print(f"N={N}, n_rep={N_REP}, CI = [2*beta_obs - q_hi, 2*beta_obs - q_lo] (basic/bootstrap-pivotal)")
    print(f"MC CI (n_rep=10000): 90%=[0.8941,0.9059], 95%=[0.9457,0.9543], 99%=[0.9880,0.9920]")
    print()

    for dgp_id in sorted(DGP_NEGATIVE.keys()):
        for b in [7, 11]:
            res = test_sub_basic(dgp_id, b)
            statuses = []
            covs = []
            for key in sorted(res.keys(), key=lambda k: int(k.rstrip('%'))):
                v = res[key]
                statuses.append("P" if v["pass"] else "F")
                covs.append(f"{v['coverage']:.4f}")
            all_pass = all(v["pass"] for v in res.values())
            print(f"{dgp_id:8s} b={b:2d} | " + " | ".join(
                f"{key}:{cov}({s})" for key, cov, s in
                zip(sorted(res.keys(), key=lambda k: int(k.rstrip('%'))), covs, statuses)
            ) + f" | {'PASS' if all_pass else 'FAIL'}")


if __name__ == "__main__":
    main()
