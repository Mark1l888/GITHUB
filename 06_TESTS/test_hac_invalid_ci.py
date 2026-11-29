"""
Tests for HAC invalid-CI handling (DEFECT remediation, v1.4.1-rc1).

Verifies that hac_ci_from_stats() and _coverage_from_ci() correctly treat
non-finite beta, non-finite or non-positive se, non-finite bounds, and
reversed bounds as INVALID (never covered).

Reproduced defect: se=+Inf passed the naive (~np.isnan(se)) & (se > 0)
check, producing [-Inf, +Inf] intervals counted as covering the true
parameter. After fix: se=Inf → invalid, never covered.
"""
import sys
import os
import math
import numpy as np

CODE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code"))
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import stats_ac_ci

FAILURES = []


def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {name} {detail}")
    if not condition:
        FAILURES.append(name)


# ------------------------------------------------------------------
# hac_ci_from_stats validity
# ------------------------------------------------------------------
def test_hac_beta_inf_positive():
    """beta=+Inf → invalid (never covered)."""
    beta = np.array([np.inf, 1.0])
    se = np.array([1.0, 1.0])
    for conf in (0.90, 0.95, 0.99):
        out = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=(conf,))
        key = f"{int(conf * 100)}%"
        check(f"HAC beta=+Inf {int(conf*100)}%: entry 0 invalid",
              not bool(out[key]["valid"][0]),
              f"(valid={out[key]['valid'][0]})")
        check(f"HAC beta=+Inf {int(conf*100)}%: entry 1 valid",
              bool(out[key]["valid"][1]),
              f"(valid={out[key]['valid'][1]})")


def test_hac_beta_inf_negative():
    """beta=-Inf → invalid (never covered)."""
    beta = np.array([-np.inf, 1.0])
    se = np.array([1.0, 1.0])
    for conf in (0.90, 0.95, 0.99):
        out = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=(conf,))
        key = f"{int(conf * 100)}%"
        check(f"HAC beta=-Inf {int(conf*100)}%: entry 0 invalid",
              not bool(out[key]["valid"][0]))


def test_hac_beta_nan():
    """beta=NaN → invalid (never covered)."""
    beta = np.array([np.nan, 1.0])
    se = np.array([1.0, 1.0])
    for conf in (0.90, 0.95, 0.99):
        out = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=(conf,))
        key = f"{int(conf * 100)}%"
        check(f"HAC beta=NaN {int(conf*100)}%: entry 0 invalid",
              not bool(out[key]["valid"][0]))


def test_hac_se_inf_positive():
    """se=+Inf → invalid (the reproduced defect: never covered)."""
    beta = np.array([1.0, 1.0])
    se = np.array([np.inf, 1.0])
    for conf in (0.90, 0.95, 0.99):
        out = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=(conf,))
        key = f"{int(conf * 100)}%"
        # Entry 0 must be invalid — se=Inf must NOT produce [-Inf,+Inf] cover.
        check(f"HAC se=+Inf {int(conf*100)}%: entry 0 invalid",
              not bool(out[key]["valid"][0]),
              f"(valid={out[key]['valid'][0]}, lo={out[key]['lo'][0]}, hi={out[key]['hi'][0]})")
        check(f"HAC se=+Inf {int(conf*100)}%: entry 0 lo/hi are NaN",
              np.isnan(out[key]["lo"][0]) and np.isnan(out[key]["hi"][0]),
              f"(lo={out[key]['lo'][0]}, hi={out[key]['hi'][0]})")


def test_hac_se_inf_negative():
    """se=-Inf → invalid (never covered)."""
    beta = np.array([1.0, 1.0])
    se = np.array([-np.inf, 1.0])
    for conf in (0.90, 0.95, 0.99):
        out = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=(conf,))
        key = f"{int(conf * 100)}%"
        check(f"HAC se=-Inf {int(conf*100)}%: entry 0 invalid",
              not bool(out[key]["valid"][0]))


def test_hac_se_zero():
    """se=0 → invalid (never covered)."""
    beta = np.array([1.0, 1.0])
    se = np.array([0.0, 1.0])
    for conf in (0.90, 0.95, 0.99):
        out = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=(conf,))
        key = f"{int(conf * 100)}%"
        check(f"HAC se=0 {int(conf*100)}%: entry 0 invalid",
              not bool(out[key]["valid"][0]))


def test_hac_normal_finite():
    """Normal finite beta and se → valid interval."""
    beta = np.array([0.5, 1.0])
    se = np.array([0.1, 0.2])
    for conf in (0.90, 0.95, 0.99):
        out = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=(conf,))
        key = f"{int(conf * 100)}%"
        valid = out[key]["valid"]
        check(f"HAC normal {int(conf*100)}%: both entries valid",
              bool(valid[0]) and bool(valid[1]),
              f"(valid={valid})")
        # Check lo <= hi for valid entries
        lo = out[key]["lo"]; hi = out[key]["hi"]
        all_ok = True
        for i in range(len(valid)):
            if bool(valid[i]):
                all_ok = all_ok and bool(lo[i] <= hi[i])
        check(f"HAC normal {int(conf*100)}%: lo <= hi for valid entries",
              all_ok,
              f"(lo={lo}, hi={hi})")


# ------------------------------------------------------------------
# _coverage_from_ci re-validation (even with caller-supplied valid_mask)
# ------------------------------------------------------------------
def test_coverage_from_ci_beta_inf():
    """_coverage_from_ci with beta=+Inf → invalid even if mask says valid."""
    ci_lo = np.array([0.0, 0.0])
    ci_hi = np.array([1.0, 1.0])
    true_beta = np.array([np.inf, 0.5])
    # Caller says both valid, but beta=Inf should invalidate entry 0.
    cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, true_beta,
                                         valid_mask=np.array([True, True]))
    check("coverage_from_ci beta=+Inf: entry 0 invalid",
          cov["valid"] == 1,
          f"(valid={cov['valid']}, invalid={cov['invalid']})")
    check("coverage_from_ci beta=+Inf: entry 0 not covered",
          cov["covered"] == 1,
          f"(covered={cov['covered']})")


def test_coverage_from_ci_se_inf_produces_nan_bounds():
    """If upstream passes NaN bounds with valid=True, _coverage_from_ci still invalidates."""
    ci_lo = np.array([np.nan, 0.0])
    ci_hi = np.array([np.nan, 1.0])
    true_beta = np.array([0.5, 0.5])
    cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, true_beta,
                                         valid_mask=np.array([True, True]))
    check("coverage_from_ci NaN bounds: entry 0 invalid",
          cov["valid"] == 1,
          f"(valid={cov['valid']})")
    check("coverage_from_ci NaN bounds: entry 0 not covered",
          cov["covered"] == 1,
          f"(covered={cov['covered']})")


def test_coverage_from_ci_reversed_bounds():
    """lo > hi → invalid (never covered)."""
    ci_lo = np.array([1.0, 0.0])
    ci_hi = np.array([0.0, 1.0])
    true_beta = np.array([0.5, 0.5])
    cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, true_beta,
                                         valid_mask=np.array([True, True]))
    check("coverage_from_ci reversed bounds: entry 0 invalid",
          cov["valid"] == 1,
          f"(valid={cov['valid']})")
    check("coverage_from_ci reversed bounds: entry 0 not covered",
          cov["covered"] == 1,
          f"(covered={cov['covered']})")


def test_coverage_from_ci_inf_bounds():
    """lo=+Inf or hi=-Inf → invalid (never covered). Entry with finite bounds is valid."""
    ci_lo = np.array([np.inf, -np.inf, 0.0])
    ci_hi = np.array([np.inf, np.inf, 1.0])
    true_beta = np.array([0.5, 0.5, 0.5])
    cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, true_beta,
                                         valid_mask=np.array([True, True, True]))
    check("coverage_from_ci Inf bounds: entries 0-1 invalid, entry 2 valid",
          cov["valid"] == 1 and cov["invalid"] == 2,
          f"(valid={cov['valid']}, invalid={cov['invalid']})")
    check("coverage_from_ci Inf bounds: entry 2 covered (0.5 in [0,1])",
          cov["covered"] == 1,
          f"(covered={cov['covered']})")


def test_coverage_from_ci_normal():
    """Normal finite interval → valid and coverage computed correctly."""
    ci_lo = np.array([0.0, 0.2])
    ci_hi = np.array([1.0, 0.8])
    true_beta = np.array([0.5, 0.5])
    cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, true_beta,
                                         valid_mask=np.array([True, True]))
    check("coverage_from_ci normal: both valid",
          cov["valid"] == 2,
          f"(valid={cov['valid']})")
    check("coverage_from_ci normal: both covered",
          cov["covered"] == 2,
          f"(covered={cov['covered']})")
    check("coverage_from_ci normal: coverage=1.0",
          abs(cov["coverage"] - 1.0) < 1e-12,
          f"(coverage={cov['coverage']})")


def test_coverage_from_ci_invalid_fraction():
    """invalid_fraction correctly reflects invalid entries."""
    ci_lo = np.array([0.0, np.nan, 1.0])
    ci_hi = np.array([1.0, np.nan, 2.0])
    true_beta = np.array([0.5, 0.5, 0.5])
    cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, true_beta,
                                         valid_mask=np.array([True, True, True]))
    check("coverage_from_ci invalid_fraction=1/3",
          abs(cov["invalid_fraction"] - 1.0/3.0) < 1e-12,
          f"(invalid_fraction={cov['invalid_fraction']})")
    check("coverage_from_ci coverage=1/3",
          abs(cov["coverage"] - 1.0/3.0) < 1e-12,
          f"(coverage={cov['coverage']})")


if __name__ == "__main__":
    test_hac_beta_inf_positive()
    test_hac_beta_inf_negative()
    test_hac_beta_nan()
    test_hac_se_inf_positive()
    test_hac_se_inf_negative()
    test_hac_se_zero()
    test_hac_normal_finite()
    test_coverage_from_ci_beta_inf()
    test_coverage_from_ci_se_inf_produces_nan_bounds()
    test_coverage_from_ci_reversed_bounds()
    test_coverage_from_ci_inf_bounds()
    test_coverage_from_ci_normal()
    test_coverage_from_ci_invalid_fraction()

    print()
    if FAILURES:
        print(f"HAC INVALID-CI TESTS FAILED: {FAILURES}")
        sys.exit(1)
    else:
        print("ALL HAC INVALID-CI TESTS PASSED")
        sys.exit(0)
