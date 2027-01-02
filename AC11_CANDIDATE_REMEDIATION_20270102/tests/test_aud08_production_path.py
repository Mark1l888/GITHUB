"""Deterministic production-path integration tests for AUD-08.

Scope
-----
These tests call the ACTUAL candidate production functions
``newey_west_regression``, ``hc_robust_regression`` and
``hac_prewhiten_regression`` from ``source/stats_ac.py`` and inspect their
returned result dictionaries.

They do NOT recreate the mask expression inside the test (the previous
``test_t_stat_path_does_not_silently_accept_inf_se`` did that, which is
insufficient evidence for the production path). Instead each test invokes the
real function and asserts on its actual outputs.

No random seed, no DGP, no Monte Carlo, no runner, no Gate/Registry/
HoldoutGuard, no confirmatory execution. Manually constructed deterministic
arrays only.

Design
------
The infinite-SE path is exercised through controlled monkeypatching of the
module-level ``stats_ac._safe_se_from_var`` so it returns ``+Inf`` (simulating
vcov overflow), exactly as suggested in the task. Because the production
regression functions reference ``_safe_se_from_var`` as a bare module global,
patching ``stats_ac._safe_se_from_var`` reaches the real production code path.
This avoids depending on an unstable numerical-overflow fixture.

For every regression path we assert:
  * beta remains finite where the synthetic input defines a finite beta;
  * an invalid (non-finite) SE is not silently converted to a valid statistic;
  * ``t_stat`` is NaN for the affected coefficient/replication;
  * ``p_val`` is NaN for the affected coefficient/replication;
  * no ``t = 0, p = 1`` result is emitted for an invalid infinite SE;
  * valid finite-SE coefficients retain their expected behavior.

For prewhitening the test genuinely exercises the recoloring branch (the AR
coefficient is driven away from 0 by deterministic serially correlated errors,
so the function does not fall back to plain Newey-West), and separately covers
the infinite-SE handling returned by its HAC dependency.

``rejection_mask_from_t`` is tested directly in a separate test. A grep of the
candidate source confirms it has NO call site in
``newey_west_regression``/``hc_robust_regression``/``hac_prewhiten_regression``,
so it is NOT claimed to be used by those production paths.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "source"))

import numpy as np
import stats_ac


# ---------------------------------------------------------------------------
# Deterministic synthetic fixtures
# ---------------------------------------------------------------------------

N = 24          # observations per replication
K = 2           # intercept + slope
R = 4           # replications
BETA_TRUE = np.array([1.5, -0.8])

# Deterministic regressor: intercept + slope, fixed across replications.
_X_SLOPE = np.linspace(0.0, 1.0, N)
X = np.column_stack([np.ones(N), _X_SLOPE])  # (n, k)

# Deterministic serially correlated error so hac_prewhiten_regression's AR
# coefficient is driven away from 0 (exercises the recoloring branch, not the
# Newey-West fallback). No RNG / seed involved.
_ERR = np.zeros(N)
_ERR[0] = 0.05
for _t in range(1, N):
    _ERR[_t] = 0.6 * _ERR[_t - 1] + (0.01 if _t % 2 == 0 else -0.01)

_Y_REP = BETA_TRUE[0] + BETA_TRUE[1] * _X_SLOPE + _ERR  # (n,)
Y = np.tile(_Y_REP[None, :], (R, 1))  # (R, n)


def _finite_path_assertions(result, label):
    """Common assertions for the valid finite-SE production path."""
    assert np.all(np.isfinite(result["beta"])), f"{label}: beta must be finite"
    assert np.all(np.isfinite(result["se"])), f"{label}: se must be finite"
    assert np.all(result["se"] > 0), f"{label}: se must be positive"
    assert np.all(np.isfinite(result["t_stat"])), f"{label}: t_stat must be finite"
    assert np.all(np.isfinite(result["p_val"])), f"{label}: p_val must be finite"
    assert np.all((result["p_val"] >= 0.0) & (result["p_val"] <= 1.0)), \
        f"{label}: p_val must lie in [0, 1]"
    # beta should recover the true coefficient (OLS part is unaffected by HAC).
    assert np.allclose(result["beta"], BETA_TRUE, atol=0.05), \
        f"{label}: beta {result['beta']} not close to true {BETA_TRUE}"


def _monkeypatch_se_inf(monkeypatch):
    """Make _safe_se_from_var return +Inf for every entry (vcov overflow)."""
    def fake_se_inf(var_diag, scale):
        arr = np.asarray(var_diag, dtype=float)
        return np.full(arr.shape, np.inf, dtype=float)
    monkeypatch.setattr(stats_ac, "_safe_se_from_var", fake_se_inf)


def _monkeypatch_se_mixed(monkeypatch):
    """+Inf SE for coefficient 0, finite SE for coefficient 1."""
    def fake_se_mixed(var_diag, scale):
        arr = np.asarray(var_diag, dtype=float)
        out = np.full(arr.shape, np.inf, dtype=float)
        out[:, 1] = 0.25
        return out
    monkeypatch.setattr(stats_ac, "_safe_se_from_var", fake_se_mixed)


# ===========================================================================
# 1. newey_west_regression
# ===========================================================================

def test_newey_west_finite_se_path(monkeypatch):
    # No monkeypatch: genuine finite-SE production path.
    result = stats_ac.newey_west_regression(Y, X, lag=2)
    _finite_path_assertions(result, "newey_west_regression finite")
    assert result["k"] == K and result["n"] == N


def test_newey_west_infinite_se_all_nan(monkeypatch):
    _monkeypatch_se_inf(monkeypatch)
    result = stats_ac.newey_west_regression(Y, X, lag=2)
    # beta remains finite (OLS point estimate is unaffected by the SE guard).
    assert np.all(np.isfinite(result["beta"])), \
        "newey_west: beta must remain finite with +Inf SE"
    # invalid SE -> all t_stat and p_val NaN (never t=0/p=1).
    assert np.all(result["se"] == np.inf)
    assert np.all(np.isnan(result["t_stat"])), \
        "newey_west: t_stat must be NaN for +Inf SE"
    assert np.all(np.isnan(result["p_val"])), \
        "newey_west: p_val must be NaN for +Inf SE"
    assert not np.any(result["t_stat"] == 0.0), \
        "newey_west: no t=0 may be emitted for +Inf SE"
    assert not np.any(result["p_val"] == 1.0), \
        "newey_west: no p=1 may be emitted for +Inf SE"


def test_newey_west_infinite_se_mixed(monkeypatch):
    _monkeypatch_se_mixed(monkeypatch)
    result = stats_ac.newey_west_regression(Y, X, lag=2)
    assert np.all(np.isfinite(result["beta"]))
    # coefficient 0: invalid SE -> NaN statistic.
    assert np.all(np.isnan(result["t_stat"][:, 0]))
    assert np.all(np.isnan(result["p_val"][:, 0]))
    # coefficient 1: finite SE -> valid finite statistic (retained behavior).
    assert np.all(np.isfinite(result["t_stat"][:, 1]))
    assert np.all(np.isfinite(result["p_val"][:, 1]))
    assert np.all(result["p_val"][:, 1] >= 0.0) and np.all(result["p_val"][:, 1] <= 1.0)
    # No silent t=0/p=1 anywhere.
    assert not np.any(result["t_stat"] == 0.0)
    assert not np.any(result["p_val"] == 1.0)


# ===========================================================================
# 2. hc_robust_regression
# ===========================================================================

def test_hc_robust_finite_se_path():
    result = stats_ac.hc_robust_regression(Y, X, hc_type="HC0")
    _finite_path_assertions(result, "hc_robust_regression finite")
    assert result["hc_type"] == "HC0"


def test_hc_robust_infinite_se_all_nan(monkeypatch):
    _monkeypatch_se_inf(monkeypatch)
    result = stats_ac.hc_robust_regression(Y, X, hc_type="HC3")
    assert np.all(np.isfinite(result["beta"]))
    assert np.all(result["se"] == np.inf)
    assert np.all(np.isnan(result["t_stat"])), \
        "hc_robust: t_stat must be NaN for +Inf SE"
    assert np.all(np.isnan(result["p_val"])), \
        "hc_robust: p_val must be NaN for +Inf SE"
    assert not np.any(result["t_stat"] == 0.0)
    assert not np.any(result["p_val"] == 1.0)


def test_hc_robust_infinite_se_mixed(monkeypatch):
    _monkeypatch_se_mixed(monkeypatch)
    result = stats_ac.hc_robust_regression(Y, X, hc_type="HC0")
    assert np.all(np.isfinite(result["beta"]))
    assert np.all(np.isnan(result["t_stat"][:, 0]))
    assert np.all(np.isnan(result["p_val"][:, 0]))
    assert np.all(np.isfinite(result["t_stat"][:, 1]))
    assert np.all(np.isfinite(result["p_val"][:, 1]))
    assert not np.any(result["t_stat"] == 0.0)
    assert not np.any(result["p_val"] == 1.0)


# ===========================================================================
# 3. hac_prewhiten_regression (exercises the recoloring branch)
# ===========================================================================

def test_hac_prewhiten_finite_se_path():
    result = stats_ac.hac_prewhiten_regression(Y, X, lag=2, ar_order=1)
    # Deterministic serially correlated error drives phi away from 0, so the
    # recoloring branch (not the Newey-West fallback) is exercised.
    assert abs(result["ar_phi"]) >= 1e-6, \
        "hac_prewhiten: expected the recoloring branch (|phi| >= 1e-6)"
    _finite_path_assertions(result, "hac_prewhiten_regression finite")


def test_hac_prewhiten_infinite_se_all_nan(monkeypatch):
    _monkeypatch_se_inf(monkeypatch)
    result = stats_ac.hac_prewhiten_regression(Y, X, lag=2, ar_order=1)
    assert np.all(np.isfinite(result["beta"]))
    assert np.all(result["se"] == np.inf)
    assert np.all(np.isnan(result["t_stat"])), \
        "hac_prewhiten: recolored t_stat must be NaN for +Inf SE"
    assert np.all(np.isnan(result["p_val"])), \
        "hac_prewhiten: recolored p_val must be NaN for +Inf SE"
    assert not np.any(result["t_stat"] == 0.0)
    assert not np.any(result["p_val"] == 1.0)


# ===========================================================================
# 4. rejection_mask_from_t (direct helper test, D4)
# ===========================================================================

def test_rejection_mask_from_t_finite_and_non_finite():
    t = np.array([np.inf, -np.inf, np.nan, 0.0, 2.5, -2.5, 1.0])
    mask = stats_ac.rejection_mask_from_t(t, crit=1.96)
    expected = np.array([False, False, False, False, True, True, False])
    assert np.array_equal(mask, expected)


def test_rejection_mask_from_t_2d():
    t = np.array([[np.inf, 2.5], [np.nan, -2.5], [0.0, 1.0]])
    mask = stats_ac.rejection_mask_from_t(t, crit=1.96, coef_index=1)
    expected = np.array([True, True, False])  # col = [2.5, -2.5, 1.0]
    assert np.array_equal(mask, expected)
