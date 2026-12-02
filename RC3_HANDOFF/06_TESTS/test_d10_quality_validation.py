"""
Regression test for D-10: quality validation before canonical promotion.

Merge must not declare PASS merely because all rows exist. It checks:
  * all required DGPs present
  * all required methods present
  * all CI levels present
  * mandatory fields present
  * finite numerical values
  * valid counts (valid <= n_rep, covered <= valid)
  * coverage in [0, 1]
  * CI bounds (lo <= hi)
  * no NaN/Inf in required-finite fields
Statuses: PASS, FAIL, COMPUTATION_INVALID, COVERAGE_INVALID, SIZE_INVALID, BLOCKED.
"""
import sys
import os
import math

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "code"))

from ac11_runner_common import quality_validate_results

CI_LEVELS = [0.90, 0.95, 0.99]
N_REP = 1000


def entry(pass_mc=True, coverage=0.95, valid=N_REP, covered=None,
          lo=0.94, hi=0.96):
    if covered is None:
        covered = valid
    return {
        "covered": covered, "valid": valid, "coverage": coverage,
        "nominal": 0.95, "mc_ci_lo": lo, "mc_ci_hi": hi,
        "pass_mc_ci": pass_mc, "true_beta": 0.0, "method": "m",
    }


def dgp_entry():
    return {
        "kind": "negative", "beta1_true": None, "beta1_values": [0.0],
        "n_rep": N_REP, "n": 300, "seed": 1, "dgp_seeds": {"0.0": 2},
        "methods": {
            "hac_fixed_lag::beta1=0.0": {
                f"{int(c * 100)}%": entry() for c in CI_LEVELS
            }
        },
    }


def full_result(dgp_ids):
    return {d: dgp_entry() for d in dgp_ids}


def expected_methods_map(dgp_ids):
    return {d: {"hac_fixed_lag"} for d in dgp_ids}


def test_pass_all_valid():
    res = full_result(["AC-N1"])
    status, reason, _ = quality_validate_results(
        res, {"AC-N1"}, expected_methods_map(["AC-N1"]), CI_LEVELS, N_REP)
    assert status == "PASS", f"expected PASS, got {status}: {reason}"


def test_missing_dgp_size_invalid():
    res = full_result(["AC-N1"])  # AC-N2 missing
    status, reason, _ = quality_validate_results(
        res, {"AC-N1", "AC-N2"}, expected_methods_map(["AC-N1", "AC-N2"]),
        CI_LEVELS, N_REP)
    assert status == "SIZE_INVALID", f"expected SIZE_INVALID, got {status}: {reason}"


def test_missing_ci_level_size_invalid():
    res = full_result(["AC-N1"])
    del res["AC-N1"]["methods"]["hac_fixed_lag::beta1=0.0"]["99%"]
    status, reason, _ = quality_validate_results(
        res, {"AC-N1"}, expected_methods_map(["AC-N1"]), CI_LEVELS, N_REP)
    assert status == "SIZE_INVALID", f"expected SIZE_INVALID, got {status}: {reason}"


def test_non_finite_computation_invalid():
    res = full_result(["AC-N1"])
    res["AC-N1"]["methods"]["hac_fixed_lag::beta1=0.0"]["95%"]["coverage"] = float("nan")
    status, reason, _ = quality_validate_results(
        res, {"AC-N1"}, expected_methods_map(["AC-N1"]), CI_LEVELS, N_REP)
    assert status == "COMPUTATION_INVALID", f"expected COMPUTATION_INVALID, got {status}: {reason}"


def test_valid_exceeds_n_rep_size_invalid():
    res = full_result(["AC-N1"])
    res["AC-N1"]["methods"]["hac_fixed_lag::beta1=0.0"]["95%"]["valid"] = N_REP + 1
    status, reason, _ = quality_validate_results(
        res, {"AC-N1"}, expected_methods_map(["AC-N1"]), CI_LEVELS, N_REP)
    assert status == "SIZE_INVALID", f"expected SIZE_INVALID, got {status}: {reason}"


def test_coverage_out_of_bounds_coverage_invalid():
    res = full_result(["AC-N1"])
    res["AC-N1"]["methods"]["hac_fixed_lag::beta1=0.0"]["95%"]["coverage"] = 1.5
    status, reason, _ = quality_validate_results(
        res, {"AC-N1"}, expected_methods_map(["AC-N1"]), CI_LEVELS, N_REP)
    assert status == "COVERAGE_INVALID", f"expected COVERAGE_INVALID, got {status}: {reason}"


def test_ci_lo_gt_hi_coverage_invalid():
    res = full_result(["AC-N1"])
    res["AC-N1"]["methods"]["hac_fixed_lag::beta1=0.0"]["95%"]["mc_ci_lo"] = 0.97
    res["AC-N1"]["methods"]["hac_fixed_lag::beta1=0.0"]["95%"]["mc_ci_hi"] = 0.96
    status, reason, _ = quality_validate_results(
        res, {"AC-N1"}, expected_methods_map(["AC-N1"]), CI_LEVELS, N_REP)
    assert status == "COVERAGE_INVALID", f"expected COVERAGE_INVALID, got {status}: {reason}"


def test_missing_mandatory_field_computation_invalid():
    res = full_result(["AC-N1"])
    del res["AC-N1"]["methods"]["hac_fixed_lag::beta1=0.0"]["95%"]["mc_ci_lo"]
    status, reason, _ = quality_validate_results(
        res, {"AC-N1"}, expected_methods_map(["AC-N1"]), CI_LEVELS, N_REP)
    assert status == "COMPUTATION_INVALID", f"expected COMPUTATION_INVALID, got {status}: {reason}"


def test_empty_result_computation_invalid():
    status, reason, _ = quality_validate_results({}, set(), {}, CI_LEVELS, N_REP)
    assert status == "COMPUTATION_INVALID", f"expected COMPUTATION_INVALID, got {status}: {reason}"


def test_covered_greater_than_valid_computation_invalid():
    res = full_result(["AC-N1"])
    res["AC-N1"]["methods"]["hac_fixed_lag::beta1=0.0"]["95%"]["covered"] = N_REP + 5
    status, reason, _ = quality_validate_results(
        res, {"AC-N1"}, expected_methods_map(["AC-N1"]), CI_LEVELS, N_REP)
    assert status == "COMPUTATION_INVALID", f"expected COMPUTATION_INVALID, got {status}: {reason}"


def test_pass_not_declared_when_rows_exist_but_incomplete():
    """PASS is NOT declared just because all rows exist if a CI level is missing."""
    res = full_result(["AC-N1"])
    del res["AC-N1"]["methods"]["hac_fixed_lag::beta1=0.0"]["90%"]
    status, _, _ = quality_validate_results(
        res, {"AC-N1"}, expected_methods_map(["AC-N1"]), CI_LEVELS, N_REP)
    assert status != "PASS", f"expected non-PASS (missing level), got {status}"


if __name__ == "__main__":
    test_pass_all_valid()
    test_missing_dgp_size_invalid()
    test_missing_ci_level_size_invalid()
    test_non_finite_computation_invalid()
    test_valid_exceeds_n_rep_size_invalid()
    test_coverage_out_of_bounds_coverage_invalid()
    test_ci_lo_gt_hi_coverage_invalid()
    test_missing_mandatory_field_computation_invalid()
    test_empty_result_computation_invalid()
    test_covered_greater_than_valid_computation_invalid()
    test_pass_not_declared_when_rows_exist_but_incomplete()
    print("ALL D-10 TESTS PASSED")
