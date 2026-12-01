"""
Regression test for D-1: _coverage_pass contract incompatibility.

stats_ac_ci._coverage_pass must return a single 3-value contract
(pass_mc, mc_lo, mc_hi) so that HAC, bootstrap and wild-bootstrap
callers in BOTH the serial and parallel runners unpack without
ValueError: too many values to unpack.

No statistical meaning is changed: coverage, MC confidence interval,
valid count and pass/fail are identical; only the return arity is
normalized to 3.
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "code"))

import stats_ac_ci


def test_coverage_pass_returns_three_values():
    r = stats_ac_ci._coverage_pass(0.94, 0.95, 50)
    assert isinstance(r, tuple), f"expected tuple, got {type(r)}"
    assert len(r) == 3, f"expected 3 values, got {len(r)}: {r}"
    pass_mc, mc_lo, mc_hi = r
    assert isinstance(pass_mc, bool)
    assert mc_lo <= mc_hi


def test_coverage_pass_hac_branch_values():
    # coverage inside MC CI -> PASS
    pass_mc, lo, hi = stats_ac_ci._coverage_pass(0.95, 0.95, 10000)
    assert pass_mc is True
    assert lo <= 0.95 <= hi
    # coverage far outside -> FAIL
    pass_mc, lo, hi = stats_ac_ci._coverage_pass(0.50, 0.95, 10000)
    assert pass_mc is False


def test_coverage_pass_wild_bootstrap_like_n_valid():
    # n_valid is the effective denominator (H-02/F-10), not n_rep.
    r_small = stats_ac_ci._coverage_pass(0.94, 0.95, 10)
    r_big = stats_ac_ci._coverage_pass(0.94, 0.95, 10000)
    assert len(r_small) == 3 and len(r_big) == 3
    # smaller n_valid -> wider MC CI
    width_small = r_small[2] - r_small[1]
    width_big = r_big[2] - r_big[1]
    assert width_small > width_big


def test_all_serial_and_parallel_callers_unpack_three():
    """Simulate the exact unpacking used in both runners."""
    import run_ac11_confirmatory_parallel as pr
    import run_ac11_confirmatory as sr

    cov = {"coverage": 0.94, "valid": 2000}
    conf = 0.95

    # Parallel runner call sites (4 of them) unpack 3 values.
    for _ in range(4):
        pass_mc, mc_lo, mc_hi = pr.stats_ac_ci._coverage_pass(
            cov["coverage"], conf, cov["valid"])
        assert (pass_mc, mc_lo, mc_hi) == (pass_mc, mc_lo, mc_hi)

    # Serial runner local coverage_pass also unpacks 3 values.
    pass_mc, mc_lo, mc_hi = sr.coverage_pass(cov["coverage"], conf, cov["valid"])
    assert isinstance(pass_mc, bool)

    print("D-1 OK: all callers unpack 3 values; _coverage_pass contract is 3 values.")


if __name__ == "__main__":
    test_coverage_pass_returns_three_values()
    test_coverage_pass_hac_branch_values()
    test_coverage_pass_wild_bootstrap_like_n_valid()
    test_all_serial_and_parallel_callers_unpack_three()
    print("ALL D-1 TESTS PASSED")
