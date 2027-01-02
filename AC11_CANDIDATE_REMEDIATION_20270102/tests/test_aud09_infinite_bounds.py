"""Deterministic synthetic tests for AUD-09: infinite CI bounds and consumers.

Scope: _validate_ci_bounds and _coverage_from_ci in stats_ac_ci.py.
No runner, no DGP, no seed, no Monte Carlo. Manually supplied arrays only.

These tests import the CANDIDATE source modules (non-canonical remediation tree).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "source"))

import numpy as np  # noqa: E402

import stats_ac_ci  # noqa: E402


# ---------------------------------------------------------------------------
# _validate_ci_bounds: +/-Inf bounds must be invalid
# ---------------------------------------------------------------------------

def test_validate_ci_bounds_rejects_plus_inf_lo():
    lo = np.array([np.inf, 0.0])
    hi = np.array([1.0, 1.0])
    tb = np.array([0.5, 0.5])
    valid = stats_ac_ci._validate_ci_bounds(lo, hi, tb)
    assert valid[0] == False, "+Inf lo must be invalid"
    assert valid[1] == True


def test_validate_ci_bounds_rejects_minus_inf_hi():
    lo = np.array([0.0, 0.0])
    hi = np.array([1.0, -np.inf])
    tb = np.array([0.5, 0.5])
    valid = stats_ac_ci._validate_ci_bounds(lo, hi, tb)
    assert valid[1] == False, "-Inf hi must be invalid"


def test_validate_ci_bounds_rejects_nan_bounds():
    lo = np.array([np.nan, 0.0])
    hi = np.array([1.0, 1.0])
    tb = np.array([0.5, 0.5])
    valid = stats_ac_ci._validate_ci_bounds(lo, hi, tb)
    assert valid[0] == False


def test_validate_ci_bounds_rejects_lo_gt_hi():
    lo = np.array([0.8, 0.0])
    hi = np.array([0.2, 1.0])  # 0.8 > 0.2 invalid
    tb = np.array([0.5, 0.5])
    valid = stats_ac_ci._validate_ci_bounds(lo, hi, tb)
    assert valid[0] == False, "lo > hi must be invalid"
    assert valid[1] == True


# ---------------------------------------------------------------------------
# _coverage_from_ci: consumer must honor validity; invalid never silent
# ---------------------------------------------------------------------------

def test_coverage_from_ci_revalidates_inf_bounds_even_with_valid_mask():
    # Caller (upstream defect) marks +/-Inf bounds valid=True; the consumer
    # must independently re-validate and count them invalid.
    ci_lo = np.array([-np.inf, 0.0, 0.2])
    ci_hi = np.array([np.inf, 1.0, 0.1])  # index 2: lo(0.2) > hi(0.1) -> invalid
    tb = np.array([0.5, 0.5, 0.5])
    caller_mask = np.array([True, True, True])  # upstream wrongly says all valid
    res = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, tb, valid_mask=caller_mask)
    assert res["valid"] == 1, "only the finite valid interval counts as valid"
    assert res["invalid"] == 2, "+/-Inf bounds and lo>hi must be re-validated invalid"
    assert res["total"] == 3
    assert abs(res["invalid_fraction"] - (2.0 / 3.0)) < 1e-12
    # Denominator is TOTAL (3), not n_valid (1) -> coverage not inflated.
    assert abs(res["coverage"] - (1.0 / 3.0)) < 1e-12


def test_coverage_from_ci_nan_bounds_are_invalid():
    ci_lo = np.array([np.nan, 0.0])
    ci_hi = np.array([1.0, 1.0])
    tb = np.array([0.5, 0.5])
    res = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, tb)
    assert res["invalid"] == 1
    assert res["valid"] == 1
    assert res["total"] == 2


def test_coverage_from_ci_denominator_is_total_not_n_valid():
    # All bounds invalid -> coverage = 0 (invalid counted as non-covered),
    # denominator = total, NOT n_valid (which would be 0 -> division by zero).
    ci_lo = np.array([np.inf, np.inf])
    ci_hi = np.array([-np.inf, -np.inf])
    tb = np.array([0.5, 0.5])
    res = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, tb)
    assert res["total"] == 2
    assert res["valid"] == 0
    assert res["invalid"] == 2
    assert res["invalid_fraction"] == 1.0
    assert res["coverage"] == 0.0


def test_coverage_from_ci_empty_arrays():
    ci_lo = np.array([])
    ci_hi = np.array([])
    tb = np.array([])
    res = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, tb)
    assert res["total"] == 0
    assert res["valid"] == 0
    assert res["invalid"] == 0
    assert res["invalid_fraction"] == 0.0
    assert np.isnan(res["coverage"])


def test_coverage_from_ci_finite_valid_interval_coverage():
    ci_lo = np.array([0.0, 0.4])
    ci_hi = np.array([1.0, 0.6])
    tb = np.array([0.5, 0.5])  # both contain 0.5
    res = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, tb)
    assert res["valid"] == 2
    assert res["invalid"] == 0
    assert res["coverage"] == 1.0


def test_coverage_from_ci_invalid_bounds_not_covered():
    ci_lo = np.array([0.0, np.inf])
    ci_hi = np.array([1.0, 1.0])
    tb = np.array([0.5, 0.5])
    res = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, tb)
    assert res["valid"] == 1
    assert res["invalid"] == 1
    assert res["covered"] == 1
    assert abs(res["coverage"] - 0.5) < 1e-12  # covered / total = 1/2
