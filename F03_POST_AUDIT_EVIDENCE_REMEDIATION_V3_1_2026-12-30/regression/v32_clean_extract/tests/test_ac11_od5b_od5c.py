"""
tests/test_ac11_od5b_od5c.py — deterministic regression tests for OD-5b and OD-5c.

OD-5b: quality_validate_results() — stop_invalid_fraction_max dead parameter.
       Implements fail-closed aggregate invalid-CI fraction enforcement.
OD-5c: ExperimentGate.can_run_confirmatory() — Phase A mandatory/fail-closed
       semantics (docstring vs code mismatch fixed).

All tests use synthetic fixtures only. No confirmatory seeds, no RNG,
no confirmatory runner execution. Deterministic.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pytest

CODE_DIR = str(Path(__file__).resolve().parents[1] / "code")
GATE_DIR = str(Path(__file__).resolve().parents[1] / "gate")
for d in (CODE_DIR, GATE_DIR):
    if d not in sys.path:
        sys.path.insert(0, d)

import ac11_runner_common as arc  # noqa: E402
from experiment_gate import ExperimentGate, ALLOW, BLOCK  # noqa: E402


# ---------------------------------------------------------------------------
# Fixtures / helpers
# ---------------------------------------------------------------------------

class _FakeRegistry:
    """Minimal hypothesis registry stub for gate tests."""

    def __init__(self, hypothesis_id: str = "AC-11-CI-COVERAGE") -> None:
        self._hyp_id = hypothesis_id
        self._hyp = {
            "id": hypothesis_id,
            "version": "1",
            "status": "confirmatory",
            "data_version": "v1.4.0-AC11",
            "pre_registered_params": {
                "n_rep": 10000, "n": 300, "alpha": 0.05,
                "block_len": 6, "subsample_b": 6,
                "ci_methods": ["studentized", "percentile"],
                "hac_methods": ["hac1"],
                "multiplicity_family_size": 441,
            },
            "independent_reviews": [
                {"verdict": "APPROVED", "critic_id": "critic-001"},
            ],
        }

    def get_hypothesis(self, hypothesis_id: str) -> dict[str, Any]:
        if hypothesis_id != self._hyp_id:
            raise KeyError(f"hypothesis {hypothesis_id} not found")
        return self._hyp


def _ci_entry(covered: int = 900, valid: int = 1000, coverage: float = 0.90,
              nominal: float = 0.90, mc_ci_lo: float = 0.89,
              mc_ci_hi: float = 0.91, pass_mc_ci: bool = True,
              true_beta: float = 0.0) -> dict[str, Any]:
    """One syntactically valid CI result entry."""
    return {
        "covered": covered, "valid": valid, "coverage": coverage,
        "nominal": nominal, "mc_ci_lo": mc_ci_lo, "mc_ci_hi": mc_ci_hi,
        "pass_mc_ci": pass_mc_ci, "true_beta": true_beta,
    }


def _results_block(dgp_id: str = "AC-N1",
                   method_name: str = "studentized",
                   beta1: float = 0.0,
                   ci_levels: list[float] | None = None,
                   ci_override: dict[str, Any] | None = None,
                   bad_entry: bool = False,
                   entry_type: str = "valid") -> dict[str, Any]:
    """Build a DGP block with methods and CI levels.

    entry_type: "valid" | "missing_field" | "non_finite" | "bad_counts"
                | "coverage_oob" | "ci_lo_gt_hi" | "not_dict"
    """
    if ci_levels is None:
        ci_levels = [0.90, 0.95, 0.99]
    levels: dict[str, Any] = {}
    for conf in ci_levels:
        key = f"{int(conf * 100)}%"
        if bad_entry:
            if entry_type == "missing_field":
                e = dict(_ci_entry())
                del e["covered"]
            elif entry_type == "non_finite":
                e = dict(_ci_entry())
                e["coverage"] = float("nan")
            elif entry_type == "bad_counts":
                e = dict(_ci_entry())
                e["covered"] = 1100
                e["valid"] = 1000
            elif entry_type == "coverage_oob":
                e = dict(_ci_entry())
                e["coverage"] = 1.5
            elif entry_type == "ci_lo_gt_hi":
                e = dict(_ci_entry())
                e["mc_ci_lo"] = 0.95
                e["mc_ci_hi"] = 0.90
            elif entry_type == "not_dict":
                e = "not-a-dict"
            else:
                e = _ci_entry()
        else:
            e = dict(ci_override) if ci_override is not None else _ci_entry()
        levels[key] = e
    methods = {f"{method_name}::beta1={beta1}": levels}
    return {"methods": methods}


def _make_all_results(dgp_count: int = 1, bad_dgp_index: int | None = None,
                      bad_entry_type: str = "missing_field",
                      ci_levels: list[float] | None = None) -> dict[str, Any]:
    """all_results with dgp_count DGPs; optionally one bad DGP."""
    out: dict[str, Any] = {}
    for i in range(dgp_count):
        dgp_id = f"AC-N{i+1}"
        if bad_dgp_index is not None and i == bad_dgp_index:
            out[dgp_id] = _results_block(dgp_id=dgp_id, bad_entry=True,
                                         entry_type=bad_entry_type,
                                         ci_levels=ci_levels)
        else:
            out[dgp_id] = _results_block(dgp_id=dgp_id, ci_levels=ci_levels)
    return out


EXPECTED_DGPS = ["AC-N1", "AC-N2", "AC-N3"]
EXPECTED_METHODS = {d: {"studentized", "percentile"} for d in EXPECTED_DGPS}
CI_LEVELS = [0.90, 0.95, 0.99]
N_REP = 1000


def _add_second_method(results: dict[str, Any]) -> None:
    """Add a second (percentile) method to every DGP in results."""
    for dgp in results.values():
        dgp["methods"]["percentile::beta1=0.0"] = {
            f"{int(c*100)}%": _ci_entry() for c in CI_LEVELS
        }


# ===========================================================================
# OD-5b: quality_validate_results — stop_invalid_fraction_max
# ===========================================================================

class TestOD5bInvalidFraction:
    """Invalid-fraction threshold enforcement (fail-closed)."""

    def test_below_threshold_passes_clean(self):
        """1. Invalid fraction ниже порога, все остальное валидно -> не BLOCKED."""
        results = _make_all_results(dgp_count=3)
        _add_second_method(results)
        # Corrupt exactly 1 CI entry (coverage_oob — non-structural)
        dgp = results["AC-N1"]
        method_key = list(dgp["methods"].keys())[0]
        dgp["methods"][method_key]["90%"] = dict(_ci_entry(), coverage=1.5)
        # Total = 3*2*3 = 18, invalid = 1 -> 0.0556 <= 0.50
        status, reason, details = arc.quality_validate_results(
            results, EXPECTED_DGPS, EXPECTED_METHODS, CI_LEVELS, N_REP,
            stop_invalid_fraction_max=0.50,
        )
        assert details["total_ci_entries"] == 18
        assert details["invalid_fraction"] == pytest.approx(1 / 18)
        assert details["invalid_fraction"] <= 0.50
        # coverage_oob -> COVERAGE_INVALID (below threshold, structural verdict)
        assert status == "COVERAGE_INVALID"

    def test_at_threshold_not_blocked(self):
        """2. Invalid fraction ровно на пороге -> не BLOCKED (strictly > required)."""
        results = _make_all_results(dgp_count=1)
        _add_second_method(results)
        dgp = results["AC-N1"]
        m1 = list(dgp["methods"].keys())[0]
        m2 = list(dgp["methods"].keys())[1]
        # Make exactly 3 of 6 invalid -> fraction = 0.50 == threshold
        for key in ["90%", "95%", "99%"]:
            dgp["methods"][m1][key] = dict(_ci_entry(), coverage=1.5)
        status, reason, details = arc.quality_validate_results(
            results, EXPECTED_DGPS[:1], {"AC-N1": {"studentized", "percentile"}},
            CI_LEVELS, N_REP, stop_invalid_fraction_max=0.50,
        )
        assert details["total_ci_entries"] == 6
        assert details["invalid_fraction"] == pytest.approx(0.50)
        assert not (details["invalid_fraction"] > 0.50)
        assert status != "BLOCKED"

    def test_above_threshold_blocked(self):
        """3. Invalid fraction выше порога -> BLOCKED (fail-closed)."""
        results = _make_all_results(dgp_count=1)
        _add_second_method(results)
        dgp = results["AC-N1"]
        m1 = list(dgp["methods"].keys())[0]
        m2 = list(dgp["methods"].keys())[1]
        # Make 4 of 6 invalid -> 0.667 > 0.50
        for key in ["90%", "95%", "99%"]:
            dgp["methods"][m1][key] = dict(_ci_entry(), coverage=1.5)
        dgp["methods"][m2]["90%"] = dict(_ci_entry(), coverage=1.5)
        status, reason, details = arc.quality_validate_results(
            results, EXPECTED_DGPS[:1], {"AC-N1": {"studentized", "percentile"}},
            CI_LEVELS, N_REP, stop_invalid_fraction_max=0.50,
        )
        assert details["total_ci_entries"] == 6
        assert details["invalid_fraction"] == pytest.approx(4 / 6)
        assert details["invalid_fraction"] > 0.50
        assert status == "BLOCKED", f"expected BLOCKED, got {status}: {reason}"
        assert "exceeds stop threshold" in reason

    def test_all_invalid_blocked(self):
        """4. Все результаты invalid -> BLOCKED (fraction = 1.0)."""
        results = _make_all_results(dgp_count=1)
        _add_second_method(results)
        dgp = results["AC-N1"]
        for m_key in dgp["methods"]:
            for key in dgp["methods"][m_key]:
                dgp["methods"][m_key][key] = dict(_ci_entry(), coverage=1.5)
        status, reason, details = arc.quality_validate_results(
            results, EXPECTED_DGPS[:1], {"AC-N1": {"studentized", "percentile"}},
            CI_LEVELS, N_REP, stop_invalid_fraction_max=0.50,
        )
        assert details["total_ci_entries"] == 6
        assert details["invalid_fraction"] == pytest.approx(1.0)
        assert status == "BLOCKED", f"expected BLOCKED, got {status}: {reason}"

    def test_no_results_computation_invalid(self):
        """5. Ни одного результата -> COMPUTATION_INVALID."""
        status, reason, details = arc.quality_validate_results(
            {}, EXPECTED_DGPS, EXPECTED_METHODS, CI_LEVELS, N_REP,
            stop_invalid_fraction_max=0.50,
        )
        assert status == "COMPUTATION_INVALID"
        assert "no results present" in reason

    def test_n_rep_zero_all_invalid_blocked(self):
        """6. N=0 -> valid(1000) > n_rep(0) makes all entries invalid (1.0 > 0.50) -> BLOCKED."""
        results = _make_all_results(dgp_count=1)
        _add_second_method(results)
        status, reason, details = arc.quality_validate_results(
            results, EXPECTED_DGPS[:1], {"AC-N1": {"studentized", "percentile"}},
            CI_LEVELS, n_rep=0, stop_invalid_fraction_max=0.50,
        )
        assert details["total_ci_entries"] == 6
        assert details["invalid_fraction"] == pytest.approx(1.0)
        assert status == "BLOCKED", f"expected BLOCKED, got {status}: {reason}"

    def test_missing_fields(self):
        """7. Пропущенные поля -> COMPUTATION_INVALID (per-CI invalid counted)."""
        results = _make_all_results(dgp_count=1, bad_dgp_index=0,
                                    bad_entry_type="missing_field")
        _add_second_method(results)
        status, reason, details = arc.quality_validate_results(
            results, EXPECTED_DGPS[:1], {"AC-N1": {"studentized", "percentile"}},
            CI_LEVELS, N_REP, stop_invalid_fraction_max=0.50,
        )
        # 3 invalid (missing_field DGP) out of 6 -> 0.50 == threshold -> not BLOCKED by fraction
        # missing field -> COMPUTATION_INVALID
        assert status == "COMPUTATION_INVALID"
        assert details["invalid_fraction"] == pytest.approx(0.50)

    def test_incorrect_types(self):
        """8. Некорректные типы (not a dict) -> COMPUTATION_INVALID."""
        results = _make_all_results(dgp_count=1, bad_dgp_index=0,
                                    bad_entry_type="not_dict")
        _add_second_method(results)
        status, reason, details = arc.quality_validate_results(
            results, EXPECTED_DGPS[:1], {"AC-N1": {"studentized", "percentile"}},
            CI_LEVELS, N_REP, stop_invalid_fraction_max=0.50,
        )
        assert status == "COMPUTATION_INVALID"
        assert details["invalid_fraction"] == pytest.approx(0.50)

    def test_denominator_mismatch_valid_gt_nrep(self):
        """9. Несогласованность знаменателей (valid > n_rep) -> COMPUTATION_INVALID
        (covered > valid проверяется первым и уже даёт COMPUTATION_INVALID)."""
        results = _make_all_results(dgp_count=1, bad_dgp_index=0,
                                    bad_entry_type="bad_counts")
        _add_second_method(results)
        status, reason, details = arc.quality_validate_results(
            results, EXPECTED_DGPS[:1], {"AC-N1": {"studentized", "percentile"}},
            CI_LEVELS, N_REP, stop_invalid_fraction_max=0.50,
        )
        assert status == "COMPUTATION_INVALID"
        assert details["invalid_fraction"] == pytest.approx(0.50)

    def test_invalid_in_one_series_only(self):
        """10. Invalid только в одной серии -> доля считается по всем записям."""
        results = _make_all_results(dgp_count=2)
        _add_second_method(results)
        dgps_2 = EXPECTED_DGPS[:2]
        methods_2 = {d: EXPECTED_METHODS[d] for d in dgps_2}
        # Make first DGP all invalid (6 entries)
        for m_key in results["AC-N1"]["methods"]:
            for key in results["AC-N1"]["methods"][m_key]:
                results["AC-N1"]["methods"][m_key][key] = dict(_ci_entry(), coverage=1.5)
        # Total = 12, invalid = 6 -> 0.50 == threshold -> not BLOCKED
        status, reason, details = arc.quality_validate_results(
            results, dgps_2, methods_2, CI_LEVELS, N_REP,
            stop_invalid_fraction_max=0.50,
        )
        assert details["total_ci_entries"] == 12
        assert details["invalid_fraction"] == pytest.approx(0.50)
        assert status != "BLOCKED"

    def test_invalid_in_one_ci_level(self):
        """11. Invalid в одном CI level -> доля по всем записям."""
        results = _make_all_results(dgp_count=1)
        _add_second_method(results)
        dgp = results["AC-N1"]
        m1 = list(dgp["methods"].keys())[0]
        m2 = list(dgp["methods"].keys())[1]
        # Make all "90%" entries invalid (2 out of 6) -> 0.333
        dgp["methods"][m1]["90%"] = dict(_ci_entry(), coverage=1.5)
        dgp["methods"][m2]["90%"] = dict(_ci_entry(), coverage=1.5)
        status, reason, details = arc.quality_validate_results(
            results, EXPECTED_DGPS[:1], {"AC-N1": {"studentized", "percentile"}},
            CI_LEVELS, N_REP, stop_invalid_fraction_max=0.50,
        )
        assert details["total_ci_entries"] == 6
        assert details["invalid_fraction"] == pytest.approx(2 / 6)
        assert status != "BLOCKED"

    def test_invalid_in_one_candidate_identity(self):
        """12. Invalid в одной candidate identity (методе), остальные валидны."""
        results = _make_all_results(dgp_count=1)
        _add_second_method(results)
        dgp = results["AC-N1"]
        m2 = list(dgp["methods"].keys())[1]  # percentile
        # Make all percentile entries invalid (3 out of 6) -> 0.50
        for key in dgp["methods"][m2]:
            dgp["methods"][m2][key] = dict(_ci_entry(), coverage=1.5)
        status, reason, details = arc.quality_validate_results(
            results, EXPECTED_DGPS[:1], {"AC-N1": {"studentized", "percentile"}},
            CI_LEVELS, N_REP, stop_invalid_fraction_max=0.50,
        )
        assert details["total_ci_entries"] == 6
        assert details["invalid_fraction"] == pytest.approx(0.50)
        assert status != "BLOCKED"  # exactly at threshold, not strictly greater

    def test_no_threshold_configured_original_behaviour(self):
        """stop_invalid_fraction_max=None -> original behaviour (no fraction gate)."""
        results = _make_all_results(dgp_count=1)
        _add_second_method(results)
        dgp = results["AC-N1"]
        # Make all 6 entries invalid -> fraction 1.0 but no threshold -> not BLOCKED
        for m_key in dgp["methods"]:
            for key in dgp["methods"][m_key]:
                dgp["methods"][m_key][key] = dict(_ci_entry(), coverage=1.5)
        status, reason, details = arc.quality_validate_results(
            results, EXPECTED_DGPS[:1], {"AC-N1": {"studentized", "percentile"}},
            CI_LEVELS, N_REP, stop_invalid_fraction_max=None,
        )
        assert details["invalid_fraction"] is None  # not computed when threshold is None
        assert status == "COVERAGE_INVALID", f"expected COVERAGE_INVALID, got {status}"


# ===========================================================================
# OD-5c: ExperimentGate.can_run_confirmatory — Phase A fail-closed
# ===========================================================================

class _GateContext:
    """Helper to build a gate + registry with all non-Phase-A checks passing."""

    def __init__(self) -> None:
        self.registry = _FakeRegistry()

    def gate(self) -> ExperimentGate:
        return ExperimentGate(
            registry=self.registry,
            permitted_data_sources=["synthetic"],
        )

    def base_kwargs(self) -> dict[str, Any]:
        return {
            "hypothesis_id": "AC-11-CI-COVERAGE",
            "data_version": "v1.4.0-AC11",
            "params": {
                "n_rep": 10000, "n": 300, "alpha": 0.05,
                "block_len": 6, "subsample_b": 6,
                "ci_methods": ["studentized", "percentile"],
                "hac_methods": ["hac1"],
                "multiplicity_family_size": 441,
            },
            "data_source": "synthetic",
            "protocol": "v1.4.0-AC11",
            "metrics": {"primary_metric": "ci_coverage"},
            "critic_signoff": "APPROVED",
            "critic_id": "critic-001",
            # Phase A (all valid):
            "n_eff": 10000.0,
            "mde": 0.10,
            "expected_power": 0.90,
            "hypothesis_family_id": "AC-11-CI-FAMILY",
            "multiplicity_method": "holm",
            "family_size_m": 2,
            # Governance state (G-01: mandatory, None/missing BLOCKs).
            "stop_active": False,
            "can_run_confirmatory": "ALLOW",
            "research_status": "RELEASED",
            "d9_state": "APPROVED",
        }


class TestOD5cPhaseAFailClosed:
    """Phase A mandatory / fail-closed semantics."""

    def test_all_fields_present_allow(self):
        """1. Все mandatory fields присутствуют -> ALLOW (если остальные проверки пройдены)."""
        ctx = _GateContext()
        verdict = ctx.gate().can_run_confirmatory(**ctx.base_kwargs())
        assert verdict.verdict == ALLOW, f"expected ALLOW, got {verdict.reason}: {verdict.checks}"

    def test_each_missing_field_blocks(self):
        """2. Каждое обязательное поле отсутствует отдельно -> BLOCK."""
        ctx = _GateContext()
        phase_a_fields = [
            "n_eff", "mde", "expected_power", "hypothesis_family_id",
            "multiplicity_method", "family_size_m",
        ]
        for field in phase_a_fields:
            kwargs = ctx.base_kwargs()
            kwargs[field] = None
            verdict = ctx.gate().can_run_confirmatory(**kwargs)
            assert verdict.verdict == BLOCK, (
                f"field {field}=None should BLOCK, got {verdict.reason}")
            check_name = f"{field}_specified"
            assert check_name in verdict.checks
            assert verdict.checks[check_name][0] is False

    def test_all_fields_missing_block(self):
        """3. Все обязательные поля отсутствуют -> BLOCK."""
        ctx = _GateContext()
        kwargs = ctx.base_kwargs()
        for field in ["n_eff", "mde", "expected_power", "hypothesis_family_id",
                      "multiplicity_method", "family_size_m"]:
            kwargs[field] = None
        verdict = ctx.gate().can_run_confirmatory(**kwargs)
        assert verdict.verdict == BLOCK
        failed = [n for n, (ok, _) in verdict.checks.items() if not ok]
        assert "n_eff_specified" in failed
        assert "mde_specified" in failed
        assert "expected_power_specified" in failed

    def test_invalid_values_block(self):
        """4. Некорректные значения -> BLOCK."""
        ctx = _GateContext()
        bad_values = {
            "n_eff": "not-a-number",
            "mde": "not-a-number",
            "expected_power": "not-a-number",
            "hypothesis_family_id": 123,  # not a string
            "multiplicity_method": 42,  # not a string (but present) -> BLOCK
            "family_size_m": "not-an-int",
        }
        for field, bad in bad_values.items():
            kwargs = ctx.base_kwargs()
            kwargs[field] = bad
            verdict = ctx.gate().can_run_confirmatory(**kwargs)
            assert verdict.verdict == BLOCK, (
                f"field {field}={bad!r} should BLOCK, got {verdict.reason}")

    def test_zero_and_negative_values_block(self):
        """5. Нулевые и отрицательные значения -> BLOCK."""
        ctx = _GateContext()
        zero_neg = {
            "n_eff": [0, -1, -100.0],
            "mde": [0, -0.5],
            "expected_power": [-0.01, 1.01, 2.0],  # out of [0,1]
            "family_size_m": [0, -1],
        }
        for field, values in zero_neg.items():
            for v in values:
                kwargs = ctx.base_kwargs()
                kwargs[field] = v
                verdict = ctx.gate().can_run_confirmatory(**kwargs)
                assert verdict.verdict == BLOCK, (
                    f"field {field}={v!r} should BLOCK, got {verdict.reason}")

    def test_defaults_do_not_bypass(self):
        """7. Defaults (None) не обходят обязательные проверки -> BLOCK."""
        ctx = _GateContext()
        kwargs = ctx.base_kwargs()
        # All Phase A fields default to None when omitted:
        for field in ["n_eff", "mde", "expected_power", "hypothesis_family_id",
                      "multiplicity_method", "family_size_m"]:
            kwargs.pop(field, None)
        verdict = ctx.gate().can_run_confirmatory(**kwargs)
        assert verdict.verdict == BLOCK
        # Every Phase A check should be False
        for field in ["n_eff", "mde", "expected_power", "hypothesis_family_id",
                      "multiplicity_method", "family_size_m"]:
            check_name = f"{field}_specified"
            assert check_name in verdict.checks
            assert verdict.checks[check_name][0] is False

    def test_advisory_cannot_authorize_confirmatory(self):
        """8. Advisory/exploratory режим не может создать confirmatory ALLOW."""
        ctx = _GateContext()
        # can_run_confirmatory has NO advisory path — all Phase A fields mandatory.
        # Even if we omit all Phase A fields, result is BLOCK, never ALLOW.
        kwargs = ctx.base_kwargs()
        for field in ["n_eff", "mde", "expected_power", "hypothesis_family_id",
                      "multiplicity_method", "family_size_m"]:
            kwargs[field] = None
        verdict = ctx.gate().can_run_confirmatory(**kwargs)
        assert verdict.verdict == BLOCK
        # No check returns True for a missing Phase A field:
        for check_name, (ok, _) in verdict.checks.items():
            if check_name.endswith("_specified"):
                assert ok is False

    def test_all_entrypoints_perform_check(self):
        """9. Каждый entrypoint выполняет соответствующую проверку."""
        ctx = _GateContext()
        # can_run_confirmatory is the confirmatory entrypoint; it checks Phase A.
        kwargs = ctx.base_kwargs()
        kwargs["n_eff"] = None
        verdict = ctx.gate().can_run_confirmatory(**kwargs)
        assert verdict.verdict == BLOCK
        assert verdict.checks["n_eff_specified"][0] is False

    def test_no_configuration_safe_disposition(self):
        """10. Отсутствие конфигурации (гипотеза не зарегистрирована) -> BLOCK."""
        ctx = _GateContext()
        # Registry has "AC-11-CI-COVERAGE", we look up "NONEXISTENT" -> not registered
        gate = ExperimentGate(registry=ctx.registry, permitted_data_sources=["synthetic"])
        kwargs = ctx.base_kwargs()
        kwargs["hypothesis_id"] = "NONEXISTENT"
        verdict = gate.can_run_confirmatory(**kwargs)
        assert verdict.verdict == BLOCK
        assert verdict.checks["hypothesis_registered"][0] is False

    def test_critic_missing_blocks(self):
        """critic_signoff missing -> BLOCK (confirmatory requires APPROVED)."""
        ctx = _GateContext()
        kwargs = ctx.base_kwargs()
        kwargs["critic_signoff"] = None
        kwargs["critic_id"] = None
        verdict = ctx.gate().can_run_confirmatory(**kwargs)
        assert verdict.verdict == BLOCK
        assert verdict.checks["critic_signoff_approved"][0] is False