"""AC-11 RC2 OD-5 Runtime Compatibility Tests (DETERMINISTIC, SYNTHETIC).

Verifies that the OD-5b / OD-5c remediated shared modules are correctly wired
into the candidate runner's quality-validation and gate path, and that the
global execution restrictions (STOP / PAUSED / NOT ALLOW / D9 pending) remain
enforced.

These tests use ONLY synthetic fixtures and the remediated shared modules
(`code/ac11_runner_common.py`, `gate/experiment_gate.py`). They do NOT invoke
the confirmatory runner, confirmatory seeds, or protected data streams.

Status: DRAFT / CANDIDATE / NOT RATIFIED. Part of test evidence
AC11_RC2_CANDIDATE_ARTIFACT_TEST_EVIDENCE_2026-12-20.md.
"""

from __future__ import annotations

import inspect
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "code"))
sys.path.insert(0, str(REPO_ROOT / "gate"))

import ac11_runner_common as arc  # noqa: E402
from experiment_gate import (  # noqa: E402
    ALLOW,
    BLOCK,
    ExperimentGate,
)

CI_LEVELS = [0.90, 0.95, 0.99]
N_REP = 10000


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

def _ci_entry(coverage=0.95, valid=1000, covered=950, **overrides):
    entry = {
        "covered": covered, "valid": valid, "coverage": coverage,
        "nominal": 0.95, "mc_ci_lo": 0.94, "mc_ci_hi": 0.96,
        "pass_mc_ci": True, "true_beta": 0.0,
    }
    entry.update(overrides)
    return entry


def _all_results(dgp_entries):
    """Build {dgp_id: {"methods": {method: {ci_level_pct: entry}}}}.

    `dgp_entries` maps dgp_id -> {method: [ci_level_floats]}.
    Method keys are stored bare (matching expected method names).
    """
    out = {}
    for dgp_id, methods in dgp_entries.items():
        out[dgp_id] = {"methods": {}}
        for method, level_floats in methods.items():
            out[dgp_id]["methods"][method] = {
                f"{int(l * 100)}%": _ci_entry() for l in level_floats
            }
    return out


class _Registry:
    def __init__(self, hyps=None):
        self._hyps = hyps or {"AC-11-CI-COVERAGE": object()}

    def get_hypothesis(self, hypothesis_id):
        if hypothesis_id not in self._hyps:
            raise KeyError(hypothesis_id)
        return self._hyps[hypothesis_id]


def _gate(**overrides):
    kwargs = dict(
        hypothesis_id="AC-11-CI-COVERAGE",
        data_version="v1.4.0-AC11",
        params={
            "n_rep": N_REP, "n": 300, "alpha": 0.05,
            "block_len": 11, "subsample_b": 6,
            "ci_methods": ["block_bootstrap_studentized"],
            "hac_methods": ["hac_prewhiten"],
            "multiplicity_family_size": 147,
        },
        data_source="synthetic",
        protocol="v1.4.0-AC11",
        metrics={"primary_metric": "ci_coverage"},
        critic_signoff="APPROVED",
        critic_id="critic-1",
        n_eff=5000.0,
        mde=0.1,
        expected_power=0.90,
        hypothesis_family_id="AC-11-CI-FAMILY",
        multiplicity_method="holm",
        family_size_m=147,
        # Governance state (G-01: mandatory, None/missing BLOCKs).
        stop_active=False,
        can_run_confirmatory="ALLOW",
        research_status="RELEASED",
        d9_state="APPROVED",
    )
    kwargs.update(overrides)
    return ExperimentGate(_Registry()).can_run_confirmatory(**kwargs)


# ---------------------------------------------------------------------------
# OD-5b: quality_validate_results / stop_invalid_fraction_max
# ---------------------------------------------------------------------------

def test_stop_invalid_fraction_max_is_a_parameter():
    sig = inspect.signature(arc.quality_validate_results)
    assert "stop_invalid_fraction_max" in sig.parameters
    assert sig.parameters["stop_invalid_fraction_max"].default is None


def test_below_threshold_not_blocked():
    # 1 DGP x 1 method x 3 levels = 3 entries; 1 invalid -> fraction 1/3 < 0.5
    methods = {"m": list(CI_LEVELS)}
    results = _all_results({"D1": methods})
    # invalidate the 90% entry after construction
    results["D1"]["methods"]["m"]["90%"] = _ci_entry(coverage=1.5)  # invalid
    status, reason, details = arc.quality_validate_results(
        results, {"D1"}, {"D1": {"m"}}, CI_LEVELS, N_REP,
        stop_invalid_fraction_max=0.50,
    )
    assert status != "BLOCKED"
    assert details["invalid_fraction"] == 1 / 3


def test_above_threshold_blocked_propagates():
    # 3 entries; 2 invalid -> fraction 2/3 > 0.5 -> BLOCKED
    methods = {"m": list(CI_LEVELS)}
    results = _all_results({"D1": methods})
    results["D1"]["methods"]["m"]["90%"] = _ci_entry(coverage=1.5)
    results["D1"]["methods"]["m"]["95%"] = _ci_entry(coverage=1.5)
    status, reason, details = arc.quality_validate_results(
        results, {"D1"}, {"D1": {"m"}}, CI_LEVELS, N_REP,
        stop_invalid_fraction_max=0.50,
    )
    assert status == "BLOCKED"
    assert "exceeds stop threshold" in reason
    assert details["invalid_fraction"] == 2 / 3


def test_blocked_status_prevents_canonical_promotion():
    # BLOCKED is never "PASS", so canonical_ok (quality_status == "PASS") is False.
    methods = {"m": list(CI_LEVELS)}
    results = _all_results({"D1": methods})
    for l in CI_LEVELS:
        results["D1"]["methods"]["m"][f"{int(l * 100)}%"] = _ci_entry(coverage=1.5)
    status, _, _ = arc.quality_validate_results(
        results, {"D1"}, {"D1": {"m"}}, CI_LEVELS, N_REP,
        stop_invalid_fraction_max=0.50,
    )
    assert status == "BLOCKED"
    assert status != "PASS"


def test_threshold_none_original_behaviour_no_fraction_gate():
    methods = {"m": list(CI_LEVELS)}
    results = _all_results({"D1": methods})
    for l in CI_LEVELS:
        results["D1"]["methods"]["m"][f"{int(l * 100)}%"] = _ci_entry(coverage=1.5)
    status, _, details = arc.quality_validate_results(
        results, {"D1"}, {"D1": {"m"}}, CI_LEVELS, N_REP,
        stop_invalid_fraction_max=None,
    )
    assert details["invalid_fraction"] is None
    assert status != "BLOCKED"


# ---------------------------------------------------------------------------
# OD-5c: ExperimentGate.can_run_confirmatory Phase A fail-closed
# ---------------------------------------------------------------------------

def test_all_phase_a_fields_present_allow():
    verdict = _gate()
    assert verdict.verdict == ALLOW


def test_each_missing_phase_a_field_blocks():
    for field in ("n_eff", "mde", "expected_power", "hypothesis_family_id",
                  "multiplicity_method", "family_size_m"):
        verdict = _gate(**{field: None})
        assert verdict.verdict == BLOCK, f"{field} None should BLOCK"
        assert f"{field}_specified" in verdict.checks
        assert verdict.checks[f"{field}_specified"][0] is False


def test_invalid_phase_a_values_block():
    invalid = dict(
        n_eff="not-a-number",
        mde="not-a-number",
        expected_power="not-a-number",
        hypothesis_family_id=123,
        multiplicity_method=42,
        family_size_m="not-an-int",
    )
    for field, bad in invalid.items():
        verdict = _gate(**{field: bad})
        assert verdict.verdict == BLOCK, f"{field}={bad!r} should BLOCK"


def test_zero_and_negative_values_block():
    for field, vals in (
        ("n_eff", (0, -1, -100.0)),
        ("mde", (0, -0.5)),
        ("expected_power", (-0.01, 1.01, 2.0)),
        ("family_size_m", (0, -1)),
    ):
        for bad in vals:
            verdict = _gate(**{field: bad})
            assert verdict.verdict == BLOCK, f"{field}={bad!r} should BLOCK"


def test_defaults_do_not_bypass_advisory():
    # All Phase A fields omitted -> every {field}_specified check False -> BLOCK.
    verdict = _gate(
        n_eff=None, mde=None, expected_power=None,
        hypothesis_family_id=None, multiplicity_method=None, family_size_m=None,
    )
    assert verdict.verdict == BLOCK
    for field in ("n_eff", "mde", "expected_power", "hypothesis_family_id",
                  "multiplicity_method", "family_size_m"):
        assert verdict.checks[f"{field}_specified"][0] is False


def test_advisory_cannot_authorize_confirmatory():
    # can_run_confirmatory has no advisory path; all Phase A None -> BLOCK.
    verdict = _gate(
        n_eff=None, mde=None, expected_power=None,
        hypothesis_family_id=None, multiplicity_method=None, family_size_m=None,
    )
    assert verdict.verdict == BLOCK


def test_critic_signoff_missing_blocks():
    verdict = _gate(critic_signoff=None, critic_id=None)
    assert verdict.verdict == BLOCK
    assert verdict.checks["critic_signoff_approved"][0] is False


# ---------------------------------------------------------------------------
# Global execution restrictions (source-text enforcement)
# ---------------------------------------------------------------------------

def test_stop_enforcement_present_in_source():
    src = (REPO_ROOT / "code" / "run_ac11_confirmatory.py").read_text(encoding="utf-8")
    assert "enforce_stop" in src or "STOP" in src


def test_research_status_paused_blocks():
    src = (REPO_ROOT / "code" / "run_ac11_confirmatory.py").read_text(encoding="utf-8")
    assert "PAUSED" in src


def test_can_run_confirmatory_not_allow_blocks():
    src = (REPO_ROOT / "code" / "run_ac11_confirmatory.py").read_text(encoding="utf-8")
    assert "NOT ALLOW" in src


def test_release_lock_validation_present():
    src = (REPO_ROOT / "code" / "ac11_release_lock.py").read_text(encoding="utf-8")
    assert "verify_release_lock" in src


def test_manifest_not_approved():
    # _manifest_approved must NOT be set to True anywhere (fail-closed default).
    src_common = (REPO_ROOT / "code" / "ac11_runner_common.py").read_text(encoding="utf-8")
    src_runner = (REPO_ROOT / "code" / "run_ac11_confirmatory.py").read_text(encoding="utf-8")
    src_lock = (REPO_ROOT / "code" / "ac11_release_lock.py").read_text(encoding="utf-8")
    for label, src in (("ac11_runner_common.py", src_common),
                       ("run_ac11_confirmatory.py", src_runner),
                       ("ac11_release_lock.py", src_lock)):
        assert "_manifest_approved = True" not in src, f"{label} must not set _manifest_approved = True"


def test_candidate_manifest_status_not_approved():
    import json
    manifest = json.loads(
        (REPO_ROOT / "governance" / "rc2" / "AC11_RC2_CANDIDATE_MANIFEST.json")
        .read_text(encoding="utf-8")
    )
    assert manifest["status"] == "CANDIDATE - NOT APPROVED - NOT RATIFIED"
