"""
Focused tests for the exact (Clopper–Pearson) binomial confidence interval
used by AC-11 Diagnostic-only mode (Variant A).

No simulations are run. These are static/unit tests of clopper_pearson_interval
and mc_band_screening_flag in stats_ac_ci.py.
"""
import sys
import os

CODE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code"))
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import math
import numpy as np

from scipy import stats as _stats

import stats_ac_ci

FAILURES = []


def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {name} {detail}")
    if not condition:
        FAILURES.append(name)


# ------------------------------------------------------------------
# Clopper–Pearson exact interval correctness
# ------------------------------------------------------------------

def test_cp_edge_x_equals_zero():
    """x=0 -> lower bound = 0, upper bound > 0."""
    lo, hi = stats_ac_ci.clopper_pearson_interval(0, 100, confidence=0.95)
    check("CP: x=0 lower == 0", lo == 0.0, f"(lo={lo})")
    check("CP: x=0 upper in (0,1)", 0.0 < hi < 1.0, f"(hi={hi})")
    # Verify against scipy beta ppf.
    expected_hi = float(_stats.beta.ppf(0.975, 1, 100))
    check("CP: x=0 upper matches scipy", abs(hi - expected_hi) < 1e-12,
          f"(hi={hi}, expected={expected_hi})")


def test_cp_edge_x_equals_n():
    """x=n -> upper bound = 1, lower bound < 1."""
    lo, hi = stats_ac_ci.clopper_pearson_interval(100, 100, confidence=0.95)
    check("CP: x=n upper == 1", hi == 1.0, f"(hi={hi})")
    check("CP: x=n lower in (0,1)", 0.0 < lo < 1.0, f"(lo={lo})")
    expected_lo = float(_stats.beta.ppf(0.025, 100, 1))
    check("CP: x=n lower matches scipy", abs(lo - expected_lo) < 1e-12,
          f"(lo={lo}, expected={expected_lo})")


def test_cp_mid_range():
    """x=50, n=100 -> interval contains 0.5 and matches scipy."""
    lo, hi = stats_ac_ci.clopper_pearson_interval(50, 100, confidence=0.95)
    check("CP: x=50/n=100 lo <= 0.5 <= hi", lo <= 0.5 <= hi,
          f"(lo={lo}, hi={hi})")
    expected_lo = float(_stats.beta.ppf(0.025, 50, 51))
    expected_hi = float(_stats.beta.ppf(0.975, 51, 50))
    check("CP: x=50/n=100 matches scipy", abs(lo - expected_lo) < 1e-12
          and abs(hi - expected_hi) < 1e-12,
          f"(lo={lo}, hi={hi}, expected=({expected_lo},{expected_hi}))")


def test_cp_confidence_level_wider():
    """Higher confidence -> wider interval."""
    lo90, hi90 = stats_ac_ci.clopper_pearson_interval(50, 100, confidence=0.90)
    lo95, hi95 = stats_ac_ci.clopper_pearson_interval(50, 100, confidence=0.95)
    lo99, hi99 = stats_ac_ci.clopper_pearson_interval(50, 100, confidence=0.99)
    check("CP: 99% wider than 95% wider than 90%",
          (hi99 - lo99) > (hi95 - lo95) > (hi90 - lo90),
          f"(90% width={hi90-lo90:.6f}, 95% width={hi95-lo95:.6f}, "
          f"99% width={hi99-lo99:.6f})")


def test_cp_invalid_inputs():
    """Invalid x, n, or confidence raise ValueError."""
    for bad in [(-1, 100), (101, 100), (50, 0), (50, -10)]:
        try:
            stats_ac_ci.clopper_pearson_interval(bad[0], bad[1], confidence=0.95)
            check(f"CP: invalid x={bad[0]}, n={bad[1]} raises ValueError",
                  False, "(no exception raised)")
        except ValueError:
            check(f"CP: invalid x={bad[0]}, n={bad[1]} raises ValueError", True)
    for bad_conf in [0.0, 1.0, -0.5, 1.5]:
        try:
            stats_ac_ci.clopper_pearson_interval(50, 100, confidence=bad_conf)
            check(f"CP: invalid confidence={bad_conf} raises ValueError",
                  False, "(no exception raised)")
        except ValueError:
            check(f"CP: invalid confidence={bad_conf} raises ValueError", True)


# ------------------------------------------------------------------
# MC band screening flag (diagnostic only)
# ------------------------------------------------------------------

def test_mc_band_screening_flag():
    """mc_band_screening_flag returns in_band flag and band bounds."""
    nominal = 0.95
    n_rep = 10000
    in_band, mc_lo, mc_hi = stats_ac_ci.mc_band_screening_flag(0.95, nominal, n_rep)
    check("MC band: coverage at nominal is in-band", in_band is True,
          f"(in_band={in_band})")
    check("MC band: lo/hi match fixed band",
          abs(mc_lo - 0.9457) < 0.001 and abs(mc_hi - 0.9543) < 0.001,
          f"(lo={mc_lo}, hi={mc_hi})")
    # Coverage far outside band -> out-of-band.
    in_band2, _, _ = stats_ac_ci.mc_band_screening_flag(0.50, nominal, n_rep)
    check("MC band: coverage=0.50 is out-of-band", in_band2 is False,
          f"(in_band={in_band2})")


# ------------------------------------------------------------------
# Run all
# ------------------------------------------------------------------

if __name__ == "__main__":
    test_cp_edge_x_equals_zero()
    test_cp_edge_x_equals_n()
    test_cp_mid_range()
    test_cp_confidence_level_wider()
    test_cp_invalid_inputs()
    test_mc_band_screening_flag()

    print()
    if FAILURES:
        print(f"CLOPPER–PEARSON TESTS FAILED: {len(FAILURES)}")
        for f in FAILURES:
            print(f"  - {f}")
        sys.exit(1)
    else:
        print("ALL CLOPPER–PEARSON TESTS PASSED")
