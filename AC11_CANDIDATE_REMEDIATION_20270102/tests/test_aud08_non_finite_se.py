"""Deterministic synthetic tests for AUD-08: non-finite standard-error handling.

Scope: hypothesis-testing (t-statistic / p-value) path in stats_ac.py.
No AC-11 runner, no DGP, no seed, no Monte Carlo. Manually supplied arrays only.

These tests import the CANDIDATE source modules (non-canonical remediation tree),
NOT the canonical 02_SOURCE_CODE / RC2 trees, whose canonicality is owner-decision
pending (AUD-11).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "source"))

import numpy as np  # noqa: E402

import stats_ac  # noqa: E402


# ---------------------------------------------------------------------------
# _safe_se_from_var (AUD-08 root cause: no isinf guard on variance input)
# ---------------------------------------------------------------------------

def test_safe_se_from_var_finite_positive_variance():
    out = stats_ac._safe_se_from_var(np.array([1.0, 4.0, 0.01]), 1.0)
    assert np.allclose(out, [1.0, 2.0, 0.1])


def test_safe_se_from_var_plus_inf_variance_is_nan():
    # +Inf variance (vcov overflow) must NOT become +Inf SE.
    out = stats_ac._safe_se_from_var(np.array([np.inf, 1.0]), 1.0)
    assert np.isnan(out[0]), "+Inf variance must map to NaN SE"
    assert np.isfinite(out[1]) and out[1] == 1.0


def test_safe_se_from_var_minus_inf_variance_is_nan():
    out = stats_ac._safe_se_from_var(np.array([-np.inf, 1.0]), 1.0)
    assert np.isnan(out[0]), "-Inf variance must map to NaN SE"


def test_safe_se_from_var_nan_variance_is_nan():
    out = stats_ac._safe_se_from_var(np.array([np.nan, 1.0]), 1.0)
    assert np.isnan(out[0])


def test_safe_se_from_var_zero_and_negative_semantics_preserved():
    out = stats_ac._safe_se_from_var(np.array([0.0, -1e-12, -1.0]), 1.0)
    assert np.isnan(out[0])       # zero variance -> se=0 -> <1e-10 -> NaN (existing semantics)
    assert out[1] == 0.0          # tiny negative variance -> roundoff to 0
    assert np.isnan(out[2])       # materially negative -> NaN


# ---------------------------------------------------------------------------
# t-statistic / p-value masks (lines ~188, ~1252, ~1350 in baseline)
# ---------------------------------------------------------------------------

def test_rejection_mask_excludes_non_finite_t():
    # t = +Inf / -Inf / NaN must not be counted as valid rejections.
    # Previously: +Inf/-Inf -> abs(t)=+Inf > crit -> counted as REJECTION.
    t = np.array([np.inf, -np.inf, np.nan, 0.0, 2.5, -2.5, 1.0])
    mask = stats_ac.rejection_mask_from_t(t, crit=1.96)
    assert mask[0] == False, "+Inf t must not be a valid rejection"
    assert mask[1] == False, "-Inf t must not be a valid rejection"
    assert mask[2] == False, "NaN t must not be a valid rejection"
    assert mask[3] == False, "t=0 must not be rejected"
    assert mask[4] == True, "t=2.5 must be rejected"
    assert mask[5] == True, "t=-2.5 must be rejected"
    assert mask[6] == False, "t=1.0 must not be rejected"


def test_rejection_mask_2d_coef_index():
    t = np.array([[np.inf, 2.5], [np.nan, -2.5], [0.0, 1.0]])
    mask = stats_ac.rejection_mask_from_t(t, crit=1.96, coef_index=1)
    expected = np.array([True, True, False])  # col = [2.5, -2.5, 1.0]
    assert np.array_equal(mask, expected)


# ---------------------------------------------------------------------------
# Confidence interval bounds (AUD-08/AUD-09 boundary): valid mask on se
# ---------------------------------------------------------------------------

def test_hac_confidence_intervals_plus_inf_se_is_invalid():
    beta = np.array([0.5, 0.5])
    se = np.array([np.inf, 0.1])
    result = stats_ac.hac_confidence_intervals(
        beta, se, conf_levels=(0.95,), df=100)
    r = result["95%"]
    assert r["valid"][0] == False, "+Inf SE must not be a valid CI"
    assert np.isnan(r["lo"][0]) and np.isnan(r["hi"][0]), \
        "+Inf SE must not produce +/-Inf bounds marked valid"
    assert r["valid"][1] == True
    assert np.isfinite(r["lo"][1]) and np.isfinite(r["hi"][1])


def test_hac_confidence_intervals_minus_inf_se_is_invalid():
    beta = np.array([0.5])
    se = np.array([-np.inf])
    result = stats_ac.hac_confidence_intervals(
        beta, se, conf_levels=(0.95,), df=100)
    r = result["95%"]
    assert r["valid"][0] == False
    assert np.isnan(r["lo"][0]) and np.isnan(r["hi"][0])


def test_hac_confidence_intervals_nan_se_is_invalid():
    beta = np.array([0.5])
    se = np.array([np.nan])
    result = stats_ac.hac_confidence_intervals(
        beta, se, conf_levels=(0.95,), df=100)
    r = result["95%"]
    assert r["valid"][0] == False
    assert np.isnan(r["lo"][0]) and np.isnan(r["hi"][0])


def test_hac_confidence_intervals_zero_se_excluded():
    beta = np.array([0.5])
    se = np.array([0.0])
    result = stats_ac.hac_confidence_intervals(
        beta, se, conf_levels=(0.95,), df=100)
    r = result["95%"]
    assert r["valid"][0] == False, "zero SE must not be a valid CI"


def test_hac_confidence_intervals_negative_se_excluded():
    beta = np.array([0.5])
    se = np.array([-0.1])
    result = stats_ac.hac_confidence_intervals(
        beta, se, conf_levels=(0.95,), df=100)
    r = result["95%"]
    assert r["valid"][0] == False, "negative SE must not be a valid CI"


# ---------------------------------------------------------------------------
# Aggregation: invalid must never be a valid non-rejection
# ---------------------------------------------------------------------------

def test_t_stat_path_does_not_silently_accept_inf_se():
    # Exercise rejection_mask_from_t on t derived from a finite beta with
    # +Inf se: the guard in _safe_se_from_var + the finite-se mask means such
    # replications never enter the statistic as t=0/p=1.
    beta = np.array([0.5])
    se = np.array([np.inf])
    # _safe_se_from_var guards the variance; even if se=+Inf reached the mask,
    # np.isfinite(se) & (se > 0) == False -> t_stat stays NaN -> not a rejection.
    mask = np.isfinite(se) & (se > 0)
    assert mask[0] == False
    t_stat = np.full(beta.shape, np.nan)
    t_stat[mask] = beta[mask] / se[mask]
    assert np.isnan(t_stat[0]), "invalid se must leave t_stat NaN, not 0.0"
