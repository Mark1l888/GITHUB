"""
tests/test_ci_nonfinite.py — CI-NONFINITE overflow / non-finite regression.

Reproduces the precise numerical regression defects in the CI construction
path, including the `1e308` overflow case that was claimed in the report but
not present in the shipped test files.

Covered (per affected function):
  * hac_ci_from_stats()
  * bootstrap_t_ci_from_t_samples()
  * basic_bootstrap_ci_from_samples()

For every function:
  * Ordinary finite valid input.
  * NaN, +Inf, -Inf inputs.
  * Zero and negative standard errors (where relevant).
  * Very large finite values, especially 1e308 (endpoint overflow).
  * Overflow during lower endpoint arithmetic.
  * Overflow during upper endpoint arithmetic.
  * Non-finite bootstrap distributions.
  * Non-finite quantiles / observed estimates.
  * Validity flags and returned endpoint values.

Downstream behavior verified:
  * Invalid CIs cannot count as covered.
  * Non-finite bounds are never treated as valid coverage.
  * Invalid observations cannot inflate empirical coverage.
  * Final coverage output reflects invalid / missing intervals correctly.

All tests are deterministic and use only synthetic data. None are
confirmatory; they validate the development implementation only.
"""
from __future__ import annotations

import math

import numpy as np
import pytest

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "code"))
import stats_ac_ci  # noqa: E402

INF = np.inf
NINF = -np.inf
NAN = np.nan
BIG = 1e308  # largest finite float64; crit*BIG overflows to +/-Inf


# --------------------------------------------------------------------------- #
# hac_ci_from_stats                                                           #
# --------------------------------------------------------------------------- #
def test_hac_ci_finite_input():
    beta = np.array([0.5, 1.0])
    se = np.array([0.1, 0.2])
    ci = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=[0.95])
    entry = ci["95%"]
    assert np.all(np.isfinite(entry["lo"])) and np.all(np.isfinite(entry["hi"]))
    assert np.all(entry["valid"])
    assert entry["lo"][0] < beta[0] < entry["hi"][0]


def test_hac_ci_nan_se():
    beta = np.array([0.5, 1.0])
    se = np.array([NAN, 0.2])
    ci = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=[0.95])
    assert bool(entry_valid(ci, 0)) is False
    assert bool(entry_valid(ci, 1)) is True


def test_hac_ci_inf_se():
    beta = np.array([0.5, 1.0])
    se = np.array([INF, 0.2])
    ci = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=[0.95])
    assert bool(entry_valid(ci, 0)) is False
    assert bool(entry_valid(ci, 1)) is True


def test_hac_ci_neg_inf_se():
    beta = np.array([0.5, 1.0])
    se = np.array([NINF, 0.2])
    ci = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=[0.95])
    assert bool(entry_valid(ci, 0)) is False
    assert bool(entry_valid(ci, 1)) is True


def test_hac_ci_zero_se():
    beta = np.array([0.5, 1.0])
    se = np.array([0.0, 0.2])
    ci = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=[0.95])
    assert bool(entry_valid(ci, 0)) is False
    assert bool(entry_valid(ci, 1)) is True


def test_hac_ci_negative_se():
    beta = np.array([0.5, 1.0])
    se = np.array([-0.2, 0.2])
    ci = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=[0.95])
    assert bool(entry_valid(ci, 0)) is False  # negative SE rejected
    assert bool(entry_valid(ci, 1)) is True


def test_hac_ci_1e308_overflow():
    """The precise 1e308 overflow regression: finite SE but crit*SE overflows
    both endpoints to +/-Inf. Must be invalid with NaN endpoints (not ±Inf)."""
    beta = np.array([0.5, 1.0])
    se = np.array([BIG, 0.2])
    ci = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=[0.95])
    entry = ci["95%"]
    # Index 0: SE=1e308 -> endpoints overflow to +/-Inf -> invalid, NaN.
    assert bool(entry_valid(ci, 0)) is False
    assert np.isnan(entry["lo"][0]), entry["lo"][0]
    assert np.isnan(entry["hi"][0]), entry["hi"][0]
    # Must NOT be +/-Inf (that would be an unsafe downstream value).
    assert not np.isinf(entry["lo"][0])
    assert not np.isinf(entry["hi"][0])
    # Index 1: normal finite SE -> valid.
    assert bool(entry_valid(ci, 1)) is True


def test_hac_ci_overflow_lower_and_upper():
    """crit*SE overflow: with SE=1e308, the 95% and 99% critical values overflow
    both endpoints to +/-Inf (invalid -> NaN), while 90% stays finite (valid)."""
    beta = np.array([1.0])
    se = np.array([BIG])
    ci = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=[0.90, 0.95, 0.99])
    # 90%: 1.6448e308 < float64 max -> finite endpoints -> valid.
    assert bool(entry_valid(ci, 0, conf="90%")) is True
    assert np.all(np.isfinite(ci["90%"]["lo"])) and np.all(np.isfinite(ci["90%"]["hi"]))
    # 95% and 99%: crit*1e308 overflows to +/-Inf -> invalid -> NaN endpoints.
    for conf in ("95%", "99%"):
        entry = ci[conf]
        assert bool(entry_valid(ci, 0, conf=conf)) is False, conf
        assert np.isnan(entry["lo"][0]) and np.isnan(entry["hi"][0]), conf
        assert not np.isinf(entry["lo"][0]) and not np.isinf(entry["hi"][0]), conf


def test_hac_ci_non_finite_beta():
    beta = np.array([NAN, 0.5, INF])
    se = np.array([0.2, 0.2, 0.2])
    ci = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=[0.95])
    entry = ci["95%"]
    # NaN/Inf beta propagate to non-finite endpoints -> invalid.
    assert bool(entry_valid(ci, 0)) is False
    assert bool(entry_valid(ci, 2)) is False
    assert bool(entry_valid(ci, 1)) is True


def test_hac_ci_valid_flags_and_endpoints():
    beta = np.array([0.5, 1.0, NAN])
    se = np.array([0.2, 0.2, 0.2])
    ci = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=[0.95])
    entry = ci["95%"]
    assert entry["lo"].shape == beta.shape
    assert entry["hi"].shape == beta.shape
    assert np.all(np.isfinite(entry["lo"][entry["valid"]]))
    assert np.all(np.isfinite(entry["hi"][entry["valid"]]))
    assert not np.any(np.isinf(entry["lo"]))
    assert not np.any(np.isinf(entry["hi"]))


# --------------------------------------------------------------------------- #
# bootstrap_t_ci_from_t_samples                                               #
# --------------------------------------------------------------------------- #
def _t_boot_finite():
    return np.array([[1.0, 2.0], [-1.0, -2.0], [0.5, 1.5]])


def test_bootstrap_t_ci_finite_input():
    t_boot = _t_boot_finite()
    beta_obs = np.array([0.5, 1.0])
    se_obs = np.array([0.1, 0.2])
    ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(t_boot, beta_obs, se_obs,
                                                   conf_levels=[0.95])
    entry = ci["95%"]
    assert np.all(np.isfinite(entry["lo"]))
    assert np.all(np.isfinite(entry["hi"]))
    assert entry["lo"][0] < beta_obs[0] < entry["hi"][0]


def test_bootstrap_t_ci_non_finite_distribution():
    """Non-finite bootstrap t-distribution -> invalid replication."""
    t_boot = np.array([[1.0, NAN], [2.0, 3.0], [0.5, INF]])
    beta_obs = np.array([0.5, 1.0])
    se_obs = np.array([0.1, 0.2])
    ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(t_boot, beta_obs, se_obs,
                                                   conf_levels=[0.95])
    entry = ci["95%"]
    # Replication 1 has NaN/Inf t-stats -> invalid, NaN endpoints.
    assert np.isnan(entry["lo"][1]) and np.isnan(entry["hi"][1])
    # Replication 0 finite -> valid.
    assert np.isfinite(entry["lo"][0]) and np.isfinite(entry["hi"][0])


def test_bootstrap_t_ci_non_finite_se_obs():
    se_obs = np.array([NAN, 0.2])
    ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(_t_boot_finite(),
                                                   np.array([0.5, 1.0]), se_obs,
                                                   conf_levels=[0.95])
    entry = ci["95%"]
    assert np.isnan(entry["lo"][0]) and np.isnan(entry["hi"][0])
    assert np.isfinite(entry["lo"][1]) and np.isfinite(entry["hi"][1])


def test_bootstrap_t_ci_non_finite_beta_obs():
    ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(_t_boot_finite(),
                                                   np.array([NAN, 1.0]),
                                                   np.array([0.1, 0.2]),
                                                   conf_levels=[0.95])
    entry = ci["95%"]
    assert np.isnan(entry["lo"][0]) and np.isnan(entry["hi"][0])
    assert np.isfinite(entry["lo"][1]) and np.isfinite(entry["hi"][1])


def test_bootstrap_t_ci_endpoint_overflow():
    """t_hi * se_obs overflow to +/-Inf endpoints -> invalid, NaN."""
    t_boot = np.array([[BIG], [-BIG]])
    beta_obs = np.array([0.5])
    se_obs = np.array([1.0])
    ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(t_boot, beta_obs, se_obs,
                                                   conf_levels=[0.95])
    entry = ci["95%"]
    assert np.isnan(entry["lo"][0]) and np.isnan(entry["hi"][0])
    assert not np.isinf(entry["lo"][0])
    assert not np.isinf(entry["hi"][0])


# --------------------------------------------------------------------------- #
# basic_bootstrap_ci_from_samples                                             #
# --------------------------------------------------------------------------- #
def test_basic_bootstrap_ci_finite_input():
    beta_boot = np.array([[1.0, 2.0], [0.5, 1.5], [1.5, 2.5]])
    beta_obs = np.array([1.0, 2.0])
    ci = stats_ac_ci.basic_bootstrap_ci_from_samples(beta_boot, beta_obs,
                                                     conf_levels=[0.95])
    entry = ci["95%"]
    assert np.all(np.isfinite(entry["lo"]))
    assert np.all(np.isfinite(entry["hi"]))


def test_basic_bootstrap_ci_non_finite_distribution():
    beta_boot = np.array([[1.0, NAN], [2.0, 3.0], [0.5, INF]])
    beta_obs = np.array([0.5, 1.0])
    ci = stats_ac_ci.basic_bootstrap_ci_from_samples(beta_boot, beta_obs,
                                                     conf_levels=[0.95])
    entry = ci["95%"]
    assert np.isnan(entry["lo"][1]) and np.isnan(entry["hi"][1])
    assert np.isfinite(entry["lo"][0]) and np.isfinite(entry["hi"][0])


def test_basic_bootstrap_ci_non_finite_beta_obs():
    ci = stats_ac_ci.basic_bootstrap_ci_from_samples(
        np.array([[1.0, 2.0], [0.5, 1.5], [1.5, 2.5]]),
        np.array([NAN, 2.0]), conf_levels=[0.95])
    entry = ci["95%"]
    assert np.isnan(entry["lo"][0]) and np.isnan(entry["hi"][0])
    assert np.isfinite(entry["lo"][1]) and np.isfinite(entry["hi"][1])


def test_basic_bootstrap_ci_endpoint_overflow():
    """2*beta_obs - quantile overflows to +/-Inf -> invalid, NaN."""
    beta_boot = np.array([[BIG], [-BIG]])
    beta_obs = np.array([0.5])
    ci = stats_ac_ci.basic_bootstrap_ci_from_samples(beta_boot, beta_obs,
                                                     conf_levels=[0.95])
    entry = ci["95%"]
    assert np.isnan(entry["lo"][0]) and np.isnan(entry["hi"][0])
    assert not np.isinf(entry["lo"][0])
    assert not np.isinf(entry["hi"][0])


# --------------------------------------------------------------------------- #
# Downstream coverage behavior                                                #
# --------------------------------------------------------------------------- #
def entry_valid(ci, idx, conf="95%"):
    return ci[conf]["valid"][idx]


def test_invalid_cis_cannot_count_as_covered():
    """Invalid CIs (NaN/Inf endpoints) are never counted as covered."""
    ci_lo = np.array([NAN, NINF, 0.0, 0.4])
    ci_hi = np.array([INF, INF, 1.0, 0.6])
    cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, 0.5,
                                        valid_mask=np.ones(4, dtype=bool))
    assert cov["covered"] == 2  # indices 2 and 3 (finite and contain 0.5)
    assert cov["invalid"] == 2
    assert cov["total"] == 4
    assert abs(cov["coverage"] - 0.5) < 1e-12


def test_non_finite_bounds_never_valid_coverage():
    """Even when the caller passes valid=True for infinite bounds, the
    finiteness gate overrides and marks them invalid / non-covered."""
    ci_lo = np.array([NINF, 0.0])
    ci_hi = np.array([INF, 1.0])
    cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, 0.5,
                                        valid_mask=np.ones(2, dtype=bool))
    assert cov["invalid"] == 1  # index 0 (infinite bounds)
    assert cov["covered"] == 1  # index 1 only
    assert abs(cov["coverage"] - 0.5) < 1e-12


def test_invalid_observations_do_not_inflate_coverage():
    """A mix of valid and invalid CIs: coverage denominator is TOTAL, invalid
    never inflates covered count."""
    ci_lo = np.array([0.4, NAN, 0.4])
    ci_hi = np.array([0.6, INF, 0.6])
    cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, 0.5,
                                        valid_mask=np.array([True, False, True]))
    assert cov["total"] == 3
    assert cov["invalid"] == 1
    assert cov["valid"] == 2
    assert cov["covered"] == 2  # indices 0 and 2
    assert abs(cov["coverage"] - 2.0 / 3.0) < 1e-12


def test_coverage_reflects_invalid_missing_intervals():
    """All-invalid coverage output reflects invalid/missing intervals (0
    coverage, invalid fraction 1)."""
    ci_lo = np.array([NAN, NINF])
    ci_hi = np.array([INF, INF])
    cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, 0.5,
                                        valid_mask=np.zeros(2, dtype=bool))
    assert cov["total"] == 2
    assert cov["valid"] == 0
    assert cov["invalid"] == 2
    assert cov["covered"] == 0
    assert cov["coverage"] == 0.0
    assert abs(cov["invalid_fraction"] - 1.0) < 1e-12
