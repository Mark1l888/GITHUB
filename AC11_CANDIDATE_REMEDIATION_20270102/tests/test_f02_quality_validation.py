"""Deterministic structural tests for F-02: quality validation / invalid fraction.

No runner execution, no DGP, no seed, no Monte Carlo. These tests inspect the
quality_validate_results function signature/behavior and confirm that
stop_invalid_fraction_max is a declared-but-unused parameter (no threshold is
applied), consistent with the audit finding that no invalid-fraction threshold
is computed or enforced.

Per the task, no threshold is invented: where the frozen preregistration / owner
decision does not specify one, the software must fail safely rather than invent
a research policy.
"""
import os
import sys
import inspect

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "source"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "02_SOURCE_CODE"))

import ac11_runner_common  # noqa: E402


def test_quality_validate_results_signature_has_stop_invalid_fraction_max_none():
    sig = inspect.signature(ac11_runner_common.quality_validate_results)
    assert "stop_invalid_fraction_max" in sig.parameters
    param = sig.parameters["stop_invalid_fraction_max"]
    assert param.default is None


def test_stop_invalid_fraction_max_is_not_referenced_in_function_body():
    source = inspect.getsource(ac11_runner_common.quality_validate_results)
    # Drop the (possibly multi-line) def signature; only the body may follow.
    body = source.split("):", 1)[-1] if "):" in source else source
    assert "stop_invalid_fraction_max" not in body, \
        "stop_invalid_fraction_max must not be used in the body (dead parameter)"


def test_stop_invalid_fraction_max_behaviorally_unused():
    all_results = {
        "AC-N1": {
            "methods": {
                "block_bootstrap_studentized::beta1=0.0": {
                    "90%": {"covered": 9, "valid": 10, "coverage": 0.9, "nominal": 0.9,
                            "mc_ci_lo": 0.75, "mc_ci_hi": 1.0, "pass_mc_ci": True, "true_beta": 0.0},
                    "95%": {"covered": 9, "valid": 10, "coverage": 0.9, "nominal": 0.95,
                            "mc_ci_lo": 0.8, "mc_ci_hi": 1.0, "pass_mc_ci": True, "true_beta": 0.0},
                    "99%": {"covered": 9, "valid": 10, "coverage": 0.9, "nominal": 0.99,
                            "mc_ci_lo": 0.8, "mc_ci_hi": 1.0, "pass_mc_ci": True, "true_beta": 0.0},
                }
            }
        }
    }
    expected_dgps = ["AC-N1"]
    expected_methods = {"AC-N1": {"block_bootstrap_studentized"}}
    ci_levels = [0.90, 0.95, 0.99]
    n_rep = 10

    status_none, _, _ = ac11_runner_common.quality_validate_results(
        all_results, expected_dgps, expected_methods, ci_levels, n_rep,
        stop_invalid_fraction_max=None)
    status_set, _, _ = ac11_runner_common.quality_validate_results(
        all_results, expected_dgps, expected_methods, ci_levels, n_rep,
        stop_invalid_fraction_max=0.5)
    assert status_none == status_set, \
        "stop_invalid_fraction_max must not change the validation outcome (unused)"


def test_quality_validate_results_rejects_non_finite_coverage():
    all_results = {
        "AC-N1": {
            "methods": {
                "block_bootstrap_studentized::beta1=0.0": {
                    "90%": {"covered": 9, "valid": 10, "coverage": float("nan"), "nominal": 0.9,
                            "mc_ci_lo": 0.75, "mc_ci_hi": 1.0, "pass_mc_ci": True, "true_beta": 0.0},
                    "95%": {"covered": 9, "valid": 10, "coverage": 0.9, "nominal": 0.95,
                            "mc_ci_lo": 0.8, "mc_ci_hi": 1.0, "pass_mc_ci": True, "true_beta": 0.0},
                    "99%": {"covered": 9, "valid": 10, "coverage": 0.9, "nominal": 0.99,
                            "mc_ci_lo": 0.8, "mc_ci_hi": 1.0, "pass_mc_ci": True, "true_beta": 0.0},
                }
            }
        }
    }
    status, _, _ = ac11_runner_common.quality_validate_results(
        all_results, ["AC-N1"], {"AC-N1": {"block_bootstrap_studentized"}},
        [0.90, 0.95, 0.99], 10)
    assert status == "COMPUTATION_INVALID", \
        "non-finite coverage must be rejected (invalid results never silent)"
