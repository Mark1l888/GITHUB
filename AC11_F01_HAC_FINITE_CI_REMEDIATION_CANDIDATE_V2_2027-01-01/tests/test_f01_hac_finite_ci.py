"""
Isolated synthetic regression tests for F-01: HAC finite-CI remediation.

Tests the corrected hac_ci_from_stats(), hac_confidence_intervals(), and
_coverage_from_ci() functions in the F-01 candidate modules.

These tests are ISOLATED: they do not import or execute either runner
(run_ac11_confirmatory.py / run_ac11_confirmatory_parallel.py), do not use
DGP functions, do not use bootstrap methods, do not use any seed, and do not
contact any production service. They are deterministic and use only synthetic
values.

Confidence levels tested: 90%, 95%, 99% where relevant.

Run with:  PYTHONDONTWRITEBYTECODE=1 python -B -m pytest tests/test_f01_hac_finite_ci.py -v
"""

from __future__ import annotations

import math
import sys
import numpy as np
import pytest

# Ensure the candidate directory is on the path so we import the candidate
# copies (not the RC2 canonical code).
sys.path.insert(0, "candidate")

from stats_ac_ci import hac_ci_from_stats, _coverage_from_ci  # noqa: E402
from stats_ac import hac_confidence_intervals  # noqa: E402


# ---------------------------------------------------------------------------
# Test 1: Finite coefficient and finite positive SE: valid interval.
# ---------------------------------------------------------------------------
def test_finite_beta_finite_se_valid_interval():
    beta = np.array([0.5])
    se = np.array([0.1])
    result = hac_ci_from_stats(beta, se, conf_levels=(0.95,))
    ci = result["95%"]
    assert np.all(ci["valid"]) == True
    assert ci["lo"][0] == pytest.approx(0.5 - 1.959964 * 0.1)
    assert ci["hi"][0] == pytest.approx(0.5 + 1.959964 * 0.1)


# ---------------------------------------------------------------------------
# Test 2: SE = +Inf: invalid interval.
# ---------------------------------------------------------------------------
def test_se_pos_inf_invalid():
    beta = np.array([0.5])
    se = np.array([np.inf])
    result = hac_ci_from_stats(beta, se, conf_levels=(0.95,))
    ci = result["95%"]
    assert ci["valid"][0] == False
    assert np.isnan(ci["lo"][0])
    assert np.isnan(ci["hi"][0])


# ---------------------------------------------------------------------------
# Test 3: SE = -Inf: invalid interval.
# ---------------------------------------------------------------------------
def test_se_neg_inf_invalid():
    beta = np.array([0.5])
    se = np.array([-np.inf])
    result = hac_ci_from_stats(beta, se, conf_levels=(0.95,))
    ci = result["95%"]
    assert ci["valid"][0] == False
    assert np.isnan(ci["lo"][0])
    assert np.isnan(ci["hi"][0])


# ---------------------------------------------------------------------------
# Test 4: SE = NaN: invalid interval.
# ---------------------------------------------------------------------------
def test_se_nan_invalid():
    beta = np.array([0.5])
    se = np.array([np.nan])
    result = hac_ci_from_stats(beta, se, conf_levels=(0.95,))
    ci = result["95%"]
    assert ci["valid"][0] == False
    assert np.isnan(ci["lo"][0])
    assert np.isnan(ci["hi"][0])


# ---------------------------------------------------------------------------
# Test 5: SE = 0: invalid interval.
# ---------------------------------------------------------------------------
def test_se_zero_invalid():
    beta = np.array([0.5])
    se = np.array([0.0])
    result = hac_ci_from_stats(beta, se, conf_levels=(0.95,))
    ci = result["95%"]
    assert ci["valid"][0] == False
    assert np.isnan(ci["lo"][0])
    assert np.isnan(ci["hi"][0])


# ---------------------------------------------------------------------------
# Test 6: Negative finite SE: invalid interval.
# ---------------------------------------------------------------------------
def test_se_negative_finite_invalid():
    beta = np.array([0.5])
    se = np.array([-0.1])
    result = hac_ci_from_stats(beta, se, conf_levels=(0.95,))
    ci = result["95%"]
    assert ci["valid"][0] == False
    assert np.isnan(ci["lo"][0])
    assert np.isnan(ci["hi"][0])


# ---------------------------------------------------------------------------
# Test 7: Infinite coefficient with finite SE: invalid interval.
# ---------------------------------------------------------------------------
def test_beta_inf_invalid():
    beta = np.array([np.inf])
    se = np.array([0.1])
    result = hac_ci_from_stats(beta, se, conf_levels=(0.95,))
    ci = result["95%"]
    assert ci["valid"][0] == False
    assert np.isnan(ci["lo"][0])
    assert np.isnan(ci["hi"][0])


# ---------------------------------------------------------------------------
# Test 8: NaN coefficient: invalid interval.
# ---------------------------------------------------------------------------
def test_beta_nan_invalid():
    beta = np.array([np.nan])
    se = np.array([0.1])
    result = hac_ci_from_stats(beta, se, conf_levels=(0.95,))
    ci = result["95%"]
    assert ci["valid"][0] == False
    assert np.isnan(ci["lo"][0])
    assert np.isnan(ci["hi"][0])


# ---------------------------------------------------------------------------
# Test 9: Finite values whose computed endpoint overflows: invalid interval.
# ---------------------------------------------------------------------------
def test_endpoint_overflow_invalid():
    # beta = 1e308, se = 1e308 -> beta +/- crit*se overflows to Inf.
    beta = np.array([1.0e308])
    se = np.array([1.0e308])
    result = hac_ci_from_stats(beta, se, conf_levels=(0.95,))
    ci = result["95%"]
    # Even though base fields are finite, the computed bounds overflow,
    # so the interval must be invalidated.
    assert ci["valid"][0] == False
    assert np.isnan(ci["lo"][0]) or np.isinf(ci["lo"][0]) or np.isnan(ci["hi"][0]) or np.isinf(ci["hi"][0])


# ---------------------------------------------------------------------------
# Test 10: Explicit caller-supplied valid_mask=True with [-Inf, +Inf]: still invalid.
# ---------------------------------------------------------------------------
def test_coverage_explicit_mask_inf_bounds_still_invalid():
    ci_lo = np.array([-np.inf])
    ci_hi = np.array([np.inf])
    true_beta = np.array([0.5])
    valid_mask = np.array([True])  # caller claims valid
    result = _coverage_from_ci(ci_lo, ci_hi, true_beta, valid_mask=valid_mask)
    assert result["valid"] == 0
    assert result["invalid"] == 1
    assert result["covered"] == 0
    assert result["total"] == 1
    assert result["coverage"] == 0.0


# ---------------------------------------------------------------------------
# Test 11: Explicit caller-supplied valid_mask=True with NaN bounds: still invalid.
# ---------------------------------------------------------------------------
def test_coverage_explicit_mask_nan_bounds_still_invalid():
    ci_lo = np.array([np.nan])
    ci_hi = np.array([np.nan])
    true_beta = np.array([0.5])
    valid_mask = np.array([True])  # caller claims valid
    result = _coverage_from_ci(ci_lo, ci_hi, true_beta, valid_mask=valid_mask)
    assert result["valid"] == 0
    assert result["invalid"] == 1
    assert result["covered"] == 0
    assert result["total"] == 1
    assert result["coverage"] == 0.0


# ---------------------------------------------------------------------------
# Test 12: lo > hi: invalid interval.
# ---------------------------------------------------------------------------
def test_lo_gt_hi_invalid():
    ci_lo = np.array([1.0])
    ci_hi = np.array([0.5])  # lo > hi
    true_beta = np.array([0.75])
    result = _coverage_from_ci(ci_lo, ci_hi, true_beta, valid_mask=None)
    assert result["valid"] == 0
    assert result["invalid"] == 1
    assert result["covered"] == 0
    assert result["coverage"] == 0.0


# ---------------------------------------------------------------------------
# Test 13: Ordinary finite interval containing the true parameter: covered.
# ---------------------------------------------------------------------------
def test_finite_interval_containing_true_beta_covered():
    ci_lo = np.array([0.3])
    ci_hi = np.array([0.7])
    true_beta = np.array([0.5])
    result = _coverage_from_ci(ci_lo, ci_hi, true_beta, valid_mask=None)
    assert result["valid"] == 1
    assert result["invalid"] == 0
    assert result["covered"] == 1
    assert result["coverage"] == 1.0


# ---------------------------------------------------------------------------
# Test 14: Ordinary finite interval not containing the true parameter: non-covered.
# ---------------------------------------------------------------------------
def test_finite_interval_not_containing_true_beta_noncovered():
    ci_lo = np.array([0.6])
    ci_hi = np.array([0.8])
    true_beta = np.array([0.5])
    result = _coverage_from_ci(ci_lo, ci_hi, true_beta, valid_mask=None)
    assert result["valid"] == 1
    assert result["invalid"] == 0
    assert result["covered"] == 0
    assert result["coverage"] == 0.0


# ---------------------------------------------------------------------------
# Test 15: Invalid interval remains in denominator; coverage = covered / total.
# ---------------------------------------------------------------------------
def test_invalid_interval_remains_in_denominator():
    # One valid covering interval + one invalid interval -> coverage = 1/2 = 0.5
    ci_lo = np.array([0.3, -np.inf])
    ci_hi = np.array([0.7, np.inf])
    true_beta = np.array([0.5, 0.5])
    result = _coverage_from_ci(ci_lo, ci_hi, true_beta, valid_mask=None)
    assert result["total"] == 2
    assert result["valid"] == 1
    assert result["invalid"] == 1
    assert result["covered"] == 1
    assert result["coverage"] == pytest.approx(0.5)


# ---------------------------------------------------------------------------
# Test 16: Non-finite true_beta is rejected by _coverage_from_ci.
# Mandatory interval validity includes np.isfinite(true_beta).
# ---------------------------------------------------------------------------
def test_coverage_from_ci_non_finite_true_beta_rejected():
    ci_lo = np.array([0.3])
    ci_hi = np.array([0.7])
    for true_beta in (np.array([np.nan]), np.array([np.inf])):
        result = _coverage_from_ci(ci_lo, ci_hi, true_beta, valid_mask=None)
        assert result["valid"] == 0
        assert result["invalid"] == 1
        assert result["covered"] == 0
        assert result["total"] == 1
        assert result["coverage"] == 0.0


# ---------------------------------------------------------------------------
# Test 17: Critical regression property (F-01 §4.2):
# Single replication with finite beta=0.5 and SE=+Inf:
#   valid count = 0; covered count = 0; invalid count = 1; coverage = 0.0;
#   interval must NOT be reported as a successful coverage event.
# Via _coverage_from_ci() with manually constructed [-Inf, +Inf] bounds.
# ---------------------------------------------------------------------------
def test_critical_regression_coverage_from_ci_beta_point5_se_pos_inf():
    # Via _coverage_from_ci: the interval [-Inf, +Inf] must not count as covered.
    ci_lo = np.array([-np.inf])
    ci_hi = np.array([np.inf])
    true_beta = np.array([0.5])
    # No caller-supplied mask: bounds validity computed internally.
    result = _coverage_from_ci(ci_lo, ci_hi, true_beta, valid_mask=None)
    assert result["valid"] == 0
    assert result["covered"] == 0
    assert result["invalid"] == 1
    assert result["total"] == 1
    assert result["coverage"] == 0.0


# ---------------------------------------------------------------------------
# Test 18: All three confidence levels for the SE=+Inf case (regression property).
# ---------------------------------------------------------------------------
def test_se_pos_inf_all_conf_levels_invalid():
    beta = np.array([0.5])
    se = np.array([np.inf])
    result = hac_ci_from_stats(beta, se, conf_levels=(0.90, 0.95, 0.99))
    for conf in ("90%", "95%", "99%"):
        ci = result[conf]
        assert ci["valid"][0] == False
        assert np.isnan(ci["lo"][0])
        assert np.isnan(ci["hi"][0])


# ---------------------------------------------------------------------------
# Test 19: End-to-end regression: hac_ci_from_stats() outputs chained into
# _coverage_from_ci(). beta=[0.5], SE=+Inf -> valid=0, covered=0, invalid=1,
# total=1, coverage=0.0 at 90/95/99.
# ---------------------------------------------------------------------------
def test_hac_ci_from_stats_to_coverage_chain_se_pos_inf():
    beta = np.array([0.5])
    se = np.array([np.inf])
    result = hac_ci_from_stats(beta, se, conf_levels=(0.90, 0.95, 0.99))
    true_beta = np.array([0.5])
    for conf in ("90%", "95%", "99%"):
        ci = result[conf]
        coverage = _coverage_from_ci(ci["lo"], ci["hi"], true_beta,
                                     valid_mask=ci["valid"])
        assert coverage["valid"] == 0, f"{conf}: valid should be 0"
        assert coverage["covered"] == 0, f"{conf}: covered should be 0"
        assert coverage["invalid"] == 1, f"{conf}: invalid should be 1"
        assert coverage["total"] == 1, f"{conf}: total should be 1"
        assert coverage["coverage"] == 0.0, f"{conf}: coverage should be 0.0"


# ---------------------------------------------------------------------------
# hac_confidence_intervals() (stats_ac.py) mirrors the same fix.
# ---------------------------------------------------------------------------
def test_hac_confidence_intervals_se_pos_inf_invalid():
    beta = np.array([0.5])
    se = np.array([np.inf])
    result = hac_confidence_intervals(beta, se, conf_levels=(0.95,))
    ci = result["95%"]
    assert ci["valid"][0] == False
    assert np.isnan(ci["lo"][0])
    assert np.isnan(ci["hi"][0])


def test_hac_confidence_intervals_finite_valid():
    beta = np.array([0.5])
    se = np.array([0.1])
    result = hac_confidence_intervals(beta, se, conf_levels=(0.90, 0.95, 0.99))
    for conf in ("90%", "95%", "99%"):
        ci = result[conf]
        assert ci["valid"][0] == True
        assert np.isfinite(ci["lo"][0])
        assert np.isfinite(ci["hi"][0])
        assert ci["lo"][0] <= ci["hi"][0]


# ---------------------------------------------------------------------------
# _coverage_from_ci() independently with an explicitly true supplied
# validity mask and infinite bounds (lower-level test). The explicit mask
# must still be intersected with mandatory bounds validity and rejected.
# ---------------------------------------------------------------------------
def test_coverage_from_ci_explicit_true_mask_inf_bounds():
    ci_lo = np.array([-np.inf, 0.3])
    ci_hi = np.array([np.inf, 0.7])
    true_beta = np.array([0.5, 0.5])
    valid_mask = np.array([True, True])  # caller claims both valid
    result = _coverage_from_ci(ci_lo, ci_hi, true_beta, valid_mask=valid_mask)
    # First interval [-Inf, +Inf] must be invalidated despite explicit mask.
    # Second interval [0.3, 0.7] containing 0.5 is valid and covered.
    assert result["valid"] == 1
    assert result["invalid"] == 1
    assert result["covered"] == 1
    assert result["total"] == 2
    assert result["coverage"] == pytest.approx(0.5)


# ---------------------------------------------------------------------------
# Import guard: ensure we are testing the candidate copies, not canonical code.
# ---------------------------------------------------------------------------
def test_imports_from_candidate_modules():
    import stats_ac_ci as ci_mod
    import stats_ac as ac_mod
    assert "candidate" in ci_mod.__file__
    assert "candidate" in ac_mod.__file__


# ---------------------------------------------------------------------------
# Deleted vs V1 (documented):
# test_critical_regression_beta_point5_se_pos_inf was removed as genuinely
# redundant: it asserted only ci["valid"][0] == False for beta=0.5, SE=+Inf at
# 90/95/99, which is already covered by test_se_pos_inf_all_conf_levels_invalid
# (test 18 above). It additionally contained a vacuous assertion
# (`assert ci["covered"] if "covered" in ci else True`) on a key the CI result
# dictionary does not contain. The end-to-end chain test (test 19 above) now
# covers the required F-01 regression property through the caller outputs.
# ---------------------------------------------------------------------------
