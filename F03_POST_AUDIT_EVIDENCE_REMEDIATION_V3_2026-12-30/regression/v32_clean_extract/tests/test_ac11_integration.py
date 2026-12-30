"""
AC-11 Phase 2 integration test (Layer 3).

Exercises the ACTUAL runtime statistical call path with synthetic data:
DGP generation -> estimator -> CI construction -> coverage indicator ->
witness p-value -> cell Bonferroni -> global IUT.

No mocks; uses the real stats_ac / stats_ac_ci / dgp_ac modules.
Synthetic/development data only — not confirmatory.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))
sys.path.insert(0, str(ROOT / "gate"))

import dgp_ac  # noqa: E402
import stats_ac  # noqa: E402
import stats_ac_ci  # noqa: E402
from experiment_gate import DGPWideMultiplicity  # noqa: E402


def _make_regression_data(rng, n, R, beta1, hetero=False):
    """Synthetic regression: y = beta1*x + eps, x fixed across reps."""
    x = rng.standard_normal(n)
    X = np.empty((R, n, 2)); X[:, :, 0] = 1.0; X[:, :, 1] = x
    if hetero:
        eps = rng.standard_normal((R, n)) * (1.0 + 0.5 * np.abs(x)[None, :])
    else:
        eps = rng.standard_normal((R, n))
    y = beta1 * x[None, :] + eps
    return y, X


# --------------------------------------------------------------------------- #
# HAC end-to-end: estimator -> CI -> coverage                                 #
# --------------------------------------------------------------------------- #

def test_hac_end_to_end_coverage_null():
    rng = np.random.default_rng(12345)
    n, R = 300, 2000
    y, X = _make_regression_data(rng, n, R, beta1=0.0)

    out = stats_ac.newey_west_regression(y, X, lag=4, use_t=True,
                                         finite_sample_correction=True)
    beta = out["beta"][:, 1]; se = out["se"][:, 1]; df = out["df"]

    ci = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=[0.90, 0.95, 0.99],
                                       df=df, use_t=True)

    for conf in (0.90, 0.95, 0.99):
        key = f"{int(conf * 100)}%"
        cov = stats_ac_ci._coverage_from_ci(ci[key]["lo"], ci[key]["hi"],
                                            0.0, ci[key]["valid"])
        # All reps valid (finite SE), coverage near nominal for null.
        assert cov["invalid"] == 0
        assert abs(cov["coverage"] - conf) < 0.05, (conf, cov["coverage"])


def test_hac_inf_se_propagates_to_invalid():
    """+Inf SE must not silently count as covered (defect B-4)."""
    rng = np.random.default_rng(7)
    n, R = 300, 50
    y, X = _make_regression_data(rng, n, R, beta1=0.0)

    out = stats_ac.newey_west_regression(y, X, lag=4, use_t=True,
                                         finite_sample_correction=True)
    beta = out["beta"][:, 1]; se = out["se"][:, 1]; df = out["df"]

    # Force one replication to +Inf SE.
    se_inf = se.copy(); se_inf[0] = np.inf
    ci = stats_ac_ci.hac_ci_from_stats(beta, se_inf, conf_levels=[0.95],
                                       df=df, use_t=True)
    assert bool(ci["95%"]["valid"][0]) is False, "+Inf SE must be invalid"
    cov = stats_ac_ci._coverage_from_ci(ci["95%"]["lo"], ci["95%"]["hi"],
                                        0.0, ci["95%"]["valid"])
    assert cov["invalid"] >= 1, "Inf SE replicate must be invalid"


# --------------------------------------------------------------------------- #
# Multiplicity: witness -> cell -> global (OD-11)                             #
# --------------------------------------------------------------------------- #

def test_multiplicity_witness_cell_global():
    # 3 claim cells, each with 2 witnesses, 2 components (Series A/B @95%).
    cells = []
    # Cell 1: strong pass (p_cell well below alpha)
    cells.append({
        "AC-N1": {
            "w1": {"series_A_95%": 0.001, "series_B_95%": 0.002},
            "w2": {"series_A_95%": 0.003, "series_B_95%": 0.004},
        }
    })
    # Cell 2: marginal fail (p_cell above alpha)
    cells.append({
        "AC-N2": {
            "w1": {"series_A_95%": 0.4, "series_B_95%": 0.5},
            "w2": {"series_A_95%": 0.6, "series_B_95%": 0.7},
        }
    })
    # Cell 3: pass
    cells.append({
        "AC-N3": {
            "w1": {"series_A_95%": 0.01, "series_B_95%": 0.02},
        }
    })

    alpha = 0.05
    cell_ps = []
    for cell in cells:
        for dgp_id, witnesses in cell.items():
            witness_ps = []
            for wid, comps in witnesses.items():
                p_w = DGPWideMultiplicity.witness_p_value(comps)
                witness_ps.append(p_w)
            e_cell = len(witnesses)
            p_cell = DGPWideMultiplicity.cell_p_value(e_cell, witness_ps)
            cell_ps.append(p_cell)
    p_global = DGPWideMultiplicity.global_p_value(cell_ps)

    # Cell 1: p_w values are max(components): w1=0.002, w2=0.004 -> min_w=0.002
    #         p_cell = 2 * 0.002 = 0.004 <= alpha -> pass
    # Cell 2: p_w values: w1=0.5, w2=0.7 -> min_w=0.5 -> p_cell = 2*0.5 = 1.0 > alpha -> fail
    # Cell 3: p_w = 0.02 -> p_cell = 0.02 <= alpha -> pass
    # p_global = max(0.004, 1.0, 0.02) = 1.0 > alpha -> global null NOT rejected
    assert abs(cell_ps[0] - 0.004) < 1e-12
    assert cell_ps[1] == 1.0
    assert abs(cell_ps[2] - 0.02) < 1e-12
    assert abs(p_global - 1.0) < 1e-12
    assert p_global > alpha  # global conjunction fails (at least one cell fails)


# --------------------------------------------------------------------------- #
# DGP generator sanity                                                        #
# --------------------------------------------------------------------------- #

def test_dgp_ac_positive_beta_equivalence():
    """Positive-control DGP delegates to negative counterpart with same seed
    (OD-9): y(0.40) = y(0.20) + 0.20*x with identical x and eps."""
    rng_seed = 99
    y_p20, X_p20 = dgp_ac.dgp_AC_P1_iid(300, 10, beta1=0.20, seed=rng_seed)
    y_p40, X_p40 = dgp_ac.dgp_AC_P1_iid(300, 10, beta1=0.40, seed=rng_seed)
    # Same seed -> identical x and eps; y differs by 0.20*x.
    assert np.allclose(X_p20, X_p40)
    expected = y_p20 + 0.20 * X_p20[:, :, 1]
    assert np.allclose(y_p40, expected)
