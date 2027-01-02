"""Deterministic synthetic tests for AUD-10: CI mask shape, broadcasting integrity.

Scope: _coverage_from_ci in stats_ac_ci.py.
No runner, no DGP, no seed, no Monte Carlo. Manually supplied arrays only.

These tests import the CANDIDATE source modules (non-canonical remediation tree).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "source"))

import numpy as np  # noqa: E402

import stats_ac_ci  # noqa: E402


def _basic():
    ci_lo = np.array([0.0, 0.4])
    ci_hi = np.array([1.0, 0.6])
    tb = np.array([0.5, 0.5])
    return ci_lo, ci_hi, tb


# ---------------------------------------------------------------------------
# Shape contract
# ---------------------------------------------------------------------------

def test_identical_shapes_work():
    ci_lo, ci_hi, tb = _basic()
    valid = np.array([True, True])
    res = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, tb, valid_mask=valid)
    assert res["total"] == 2
    assert res["valid"] == 2


def test_scalar_mask_true_applied_uniformly():
    ci_lo, ci_hi, tb = _basic()
    res = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, tb, valid_mask=True)
    assert res["total"] == 2
    assert res["valid"] == 2


def test_scalar_mask_false_applied_uniformly():
    ci_lo, ci_hi, tb = _basic()
    res = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, tb, valid_mask=False)
    assert res["total"] == 2
    assert res["valid"] == 0
    assert res["invalid"] == 2


def test_valid_mask_shape_mismatch_raises():
    # valid_mask (2,1) with ci_lo (2,) must NOT silently broadcast to (2,2),
    # which would change the coverage denominator from 2 to 4.
    ci_lo, ci_hi, tb = _basic()
    vm = np.array([[True], [True]])  # shape (2, 1)
    try:
        stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, tb, valid_mask=vm)
    except ValueError:
        return
    raise AssertionError("expected ValueError for (2,1) mask vs (2,) bounds")


def test_valid_mask_3_vs_1_raises():
    ci_lo = np.array([0.0])
    ci_hi = np.array([1.0])
    tb = np.array([0.5])
    vm = np.array([True, True, True])  # shape (3,)
    try:
        stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, tb, valid_mask=vm)
    except ValueError:
        return
    raise AssertionError("expected ValueError for (3,) mask vs (1,) bounds")


def test_ci_lo_ci_hi_shape_mismatch_raises():
    ci_lo = np.array([0.0, 0.4])
    ci_hi = np.array([1.0, 0.6, 0.5])  # shape (3,) vs (2,)
    tb = np.array([0.5, 0.5])
    try:
        stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, tb)
    except ValueError:
        return
    raise AssertionError("expected ValueError for ci_lo/ci_hi shape mismatch")


def test_true_beta_shape_mismatch_raises():
    ci_lo, ci_hi, _ = _basic()
    tb = np.array([0.5, 0.5, 0.5])  # shape (3,) vs (2,)
    try:
        stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, tb)
    except ValueError:
        return
    raise AssertionError("expected ValueError for true_beta shape mismatch")


# ---------------------------------------------------------------------------
# Denominator integrity: broadcasting must not silently change total
# ---------------------------------------------------------------------------

def test_denominator_is_ci_size_not_broadcast_size():
    ci_lo = np.array([0.0, 0.4])
    ci_hi = np.array([1.0, 0.6])
    tb = np.array([0.5, 0.5])
    res = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, tb, valid_mask=True)
    assert res["total"] == 2, "denominator must be number of intervals (2)"
    # If (2,1) mask broadcast to (2,2), total would wrongly be 4.


def test_empty_arrays_no_crash():
    ci_lo = np.array([])
    ci_hi = np.array([])
    tb = np.array([])
    res = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, tb)
    assert res["total"] == 0
    assert np.isnan(res["coverage"])
