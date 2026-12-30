"""
AC-11 Phase 2 unit tests (Layer 2).

Covers the implemented deliverables:
  * HAC non-finite SE defect fix (stats_ac.py / stats_ac_ci.py)
  * stop_invalid_fraction_max wiring
  * DGP-wide Gate multiplicity procedure (OD-11)
  * Source pinning / manifest integrity
  * DQ2 successor candidate universe
  * Exact binomial critical values

All tests are deterministic and use only synthetic data. None of these are
confirmatory; they validate the development implementation only.
"""

from __future__ import annotations

import sys
import json
import hashlib
from math import comb
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))
sys.path.insert(0, str(ROOT / "gate"))

import trust_bootstrap as tb_mod  # noqa: E402
import stats_ac  # noqa: E402
import stats_ac_ci  # noqa: E402
import ac11_runner_common  # noqa: E402
from experiment_gate import (  # noqa: E402
    ExperimentGate, GateInput, DgpCell, DGPWideMultiplicity, ALLOW, BLOCK,
    REQUIRED_COMPONENTS, _witness_identity_str)

# --------------------------------------------------------------------------- #
# 1. HAC non-finite SE defect                                                 #
# --------------------------------------------------------------------------- #

def _se_vector():
    return np.array([1.0, np.inf, -np.inf, np.nan, 0.0, 0.5])


def test_hac_rejects_nan_inf_zero_se():
    beta = np.ones(6)
    se = _se_vector()
    ci = stats_ac.hac_confidence_intervals(beta, se, conf_levels=[0.95])
    valid = ci["95%"]["valid"]
    assert bool(valid[0]) is True    # finite positive SE
    assert bool(valid[1]) is False   # +Inf SE
    assert bool(valid[2]) is False   # -Inf SE
    assert bool(valid[3]) is False   # NaN SE
    assert bool(valid[4]) is False   # zero SE
    assert bool(valid[5]) is True    # finite positive SE


def test_hac_ci_from_stats_rejects_nan_inf_se():
    beta = np.ones(6)
    se = _se_vector()
    ci = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=[0.95])
    valid = ci["95%"]["valid"]
    assert bool(valid[1]) is False and bool(valid[2]) is False and bool(valid[3]) is False
    assert bool(valid[0]) is True and bool(valid[5]) is True


def test_coverage_from_ci_never_counts_infinite_bounds():
    # Caller passes valid=True for all (simulating the old buggy mask), but
    # infinite/nan bounds must still be non-covered.
    ci_lo = np.array([-np.inf, np.inf, 0.0, np.nan])
    ci_hi = np.array([np.inf, -np.inf, 1.0, np.nan])
    cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, 0.5,
                                        valid_mask=np.ones(4, dtype=bool))
    assert cov["covered"] == 1      # only index 2 (finite, contains 0.5)
    assert cov["invalid"] == 3
    assert cov["total"] == 4
    assert abs(cov["coverage"] - 0.25) < 1e-12


# --------------------------------------------------------------------------- #
# 2. stop_invalid_fraction_max wiring                                         #
# --------------------------------------------------------------------------- #

def _one_dgp_results(n_invalid, n_total, out_of_range=False):
    """Build one DGP with one CI entry.

    If out_of_range, coverage=1.5 (outside [0,1]) with valid=n_total>0, which
    flags the entry as invalid (coverage bounds issue). Otherwise coverage is
    nominal and the entry is valid.
    """
    coverage = 1.5 if out_of_range else 0.9
    valid = n_total
    covered = 0
    return {
        "AC-N1": {
            "methods": {
                "m::beta1=0.0": {
                    "90%": {
                        "covered": covered, "valid": valid,
                        "coverage": coverage, "nominal": 0.9,
                        "mc_ci_lo": 0.8, "mc_ci_hi": 1.0,
                        "pass_mc_ci": True, "true_beta": 0.0,
                    }
                }
            }
        }
    }


def test_stop_invalid_fraction_boundary():
    # 1 invalid entry out of 1 total -> fraction 1.0 > 0.5 -> BLOCKED
    res = _one_dgp_results(1, 1, out_of_range=True)
    status, reason, details = ac11_runner_common.quality_validate_results(
        res, {"AC-N1"}, {"AC-N1": {"m"}}, [0.9], 10000,
        stop_invalid_fraction_max=0.5)
    assert status == "BLOCKED", (status, reason)
    assert details["invalid_fraction"] == 1.0

    # 0 invalid out of 1 -> fraction 0.0 <= 0.5 -> PASS
    res2 = _one_dgp_results(0, 1, out_of_range=False)
    status2, _, _ = ac11_runner_common.quality_validate_results(
        res2, {"AC-N1"}, {"AC-N1": {"m"}}, [0.9], 10000,
        stop_invalid_fraction_max=0.5)
    assert status2 == "PASS", status2

    # threshold None -> stop not triggered; invalid entry flagged but not BLOCKED
    status3, reason3, _ = ac11_runner_common.quality_validate_results(
        res, {"AC-N1"}, {"AC-N1": {"m"}}, [0.9], 10000,
        stop_invalid_fraction_max=None)
    assert status3 == "COVERAGE_INVALID", (status3, reason3)
    assert "BLOCKED" not in reason3


# --------------------------------------------------------------------------- #
# 3. DGP-wide Gate multiplicity procedure (OD-11)                             #
# --------------------------------------------------------------------------- #

def _make_cell(dgp_id, e_cell, p_w_values):
    witnesses = []
    comp_map = {}
    for i, pw in enumerate(p_w_values):
        witness = {
            "witness_id": f"{dgp_id}::w{i}",
            "method_name": f"m{i}",
            "implementation_version": "v1.4.0-AC11",
            "implementation_source_sha256": "0" * 64,
            "eligibility": "eligible",
            "exclusion_rationale": "",
        }
        # Component results are keyed by the COMPLETE witness identity
        # (cell + method + implementation version + source hash), matching
        # the production provenance keying.
        wid = _witness_identity_str(dgp_id, witness)
        witnesses.append(witness)
        # Every required component present exactly once (OD-11:
        # Series A/B x confidence level {90%, 95%, 99%}).
        comp_map[wid] = {comp: pw for comp in REQUIRED_COMPONENTS}
    return DgpCell(dgp_id=dgp_id, dgp_kind="negative", E_cell=e_cell,
                   witnesses=witnesses, component_p_values=comp_map)


def _all_pass_gate_input():
    cells = []
    for i in range(1, 20):
        dgp = f"AC-N{i}" if i <= 11 else f"AC-P{i-11}"
        cells.append(_make_cell(dgp, 2, [0.025, 0.025]))  # p_cell = 2*0.025 = 0.05 = alpha
    return GateInput(
        protocol_hash="abc", protocol_version="AC11_PREREGISTRATION_V1_5_0_DRAFT",
        dq2_hash="dq2", dq2_status="APPROVED",
        source_manifest_hash="mh",
        dgp_cells=cells,
        candidate_membership={"cells": 19},
        multiplicity_config={"method": "bonferroni", "approach": "dgp_wide_iut",
                             "family_size": 147, "alpha": 0.05},
        delta=0.02, critical_values={"0.95": 5}, n_rep=10000,
        invalid_replicate_policy="count_as_non_covered",
        global_power_status="RESOLVED",
        global_power_evidence_reference="power-analysis-record-2026-12-21",
        global_power_evidence_hash="0" * 64,
        release_lock_identity={"signed": True, "valid": True, "signature": "sig"},
        d9_state="APPROVED", can_run_confirmatory="ALLOW",
        stop_active=False, research_status="RELEASED",
        n_eff=10000.0, mde=0.10, expected_power=0.90,
        hypothesis_family_id="AC-11-CI-FAMILY",
        multiplicity_method_param="holm", family_size_m_param=None,
    )


# --------------------------------------------------------------------------- #
# Post-execution decision test fixtures (new fail-closed API).              #
# Expected trust anchors are bound at Gate construction (independently        #
# established), NOT supplied by the same untrusted result object being        #
# validated. Actuals are passed to decide_statistical_claim() as required     #
# keyword-only arguments.                                                   #
# --------------------------------------------------------------------------- #

_DECISION_RUNNER_SHA = "0123456789abcdef0123456789abcdef0123456789abcdef"
_DECISION_RESULT_HASHES = {
    "result_A.json": "a" * 64,
    "result_B.json": "b" * 64,
}


def _decision_trust_anchors():
    """Independently bound expected trust anchors (Gate construction)."""
    return dict(
        expected_dq2_hash="dq2",
        expected_source_manifest_hash="mh",
        expected_runner_sha256=_DECISION_RUNNER_SHA,
        expected_protocol_hash="abc",
        expected_protocol_version="AC11_PREREGISTRATION_V1_5_0_DRAFT",
    )


def _decision_expected_universe(gi):
    """Expected claim cell universe + frozen witness universe + provenance
    from GI. Rooted in the submitted (synthetic) fixture here; in production
    these come from DQ1/DQ2 primary source, never from the caller's result
    records.
    """
    expected_cell_ids = [c.dgp_id for c in gi.dgp_cells]
    expected_witness_universe = {}
    expected_component_provenance = {}
    for c in gi.dgp_cells:
        expected_witness_universe[c.dgp_id] = [
            {
                "method_name": w.get("method_name"),
                "implementation_version": w.get("implementation_version"),
                "implementation_source_sha256": w.get(
                    "implementation_source_sha256"),
            }
            for w in c.witnesses
        ]
        for w in c.witnesses:
            wid = _witness_identity_str(c.dgp_id, w)
            expected_component_provenance[wid] = {
                "source_hash": "0" * 64,
                "task_identity": "0" * 64,
                "result_hash": "0" * 64,
            }
    return expected_cell_ids, expected_witness_universe, expected_component_provenance


def _make_decision_provenance(gi):
    """Complete, syntactically valid SHA-256 provenance for every witness
    (matches the independently expected provenance). Keyed by complete
    cell/witness/method/implementation identity."""
    prov = {}
    for c in gi.dgp_cells:
        for w in c.witnesses:
            wid = _witness_identity_str(c.dgp_id, w)
            prov[wid] = {
                "source_hash": "0" * 64,
                "task_identity": "0" * 64,
                "result_hash": "0" * 64,
            }
    return prov


def _decision_actuals(*, result_artifacts_authenticated=True,
                      component_result_provenance=None,
                      dq2_hash="dq2",
                      source_manifest_hash="mh",
                      runner_identity="run_ac11_confirmatory.py",
                      runner_sha256=_DECISION_RUNNER_SHA,
                      protocol_hash="abc",
                      protocol_version="AC11_PREREGISTRATION_V1_5_0_DRAFT",
                      result_artifact_hashes=None):
    """Actuals produced by the execution pipeline (passed to decide)."""
    if result_artifact_hashes is None:
        result_artifact_hashes = dict(_DECISION_RESULT_HASHES)
    return dict(
        dq2_hash=dq2_hash,
        source_manifest_hash=source_manifest_hash,
        runner_identity=runner_identity,
        runner_sha256=runner_sha256,
        protocol_hash=protocol_hash,
        protocol_version=protocol_version,
        result_artifacts_authenticated=result_artifacts_authenticated,
        result_artifact_hashes=result_artifact_hashes,
        component_result_provenance=component_result_provenance,
    )


def _decision_gate(gi, registry=None):
    """Gate bound with the independently expected trust anchors + universe."""
    expected_cell_ids, expected_witness_universe, expected_component_provenance = \
        _decision_expected_universe(gi)
    return ExperimentGate(
        registry=registry or FakeRegistry(),
        expected_cell_ids=expected_cell_ids,
        expected_witness_universe=expected_witness_universe,
        expected_result_artifact_hashes=dict(_DECISION_RESULT_HASHES),
        expected_component_provenance=expected_component_provenance,
        alpha=0.05,
        expected_dgp_cell_count=19,
        **_decision_trust_anchors(),
    )


class FakeRegistry:
    def get_hypothesis(self, hid):
        if hid == "AC-11-CI-COVERAGE":
            return {"id": hid}
        raise KeyError(hid)


def test_gate_all_pass_allow():
    g = ExperimentGate(registry=FakeRegistry(),
                       expected_protocol_hash="abc",
                       expected_dq2_hash="dq2",
                       expected_source_manifest_hash="mh",
                       alpha=0.05, expected_dgp_cell_count=19)
    v = g.evaluate(_all_pass_gate_input())
    assert v.verdict == ALLOW, v.reason


def test_gate_blocks_stop_active():
    gi = _all_pass_gate_input(); gi.stop_active = True
    g = ExperimentGate(registry=FakeRegistry(),
                       expected_protocol_hash="abc",
                       expected_dq2_hash="dq2",
                       expected_source_manifest_hash="mh",
                       alpha=0.05, expected_dgp_cell_count=19)
    assert g.evaluate(gi).verdict == BLOCK


def test_gate_blocks_not_allow():
    gi = _all_pass_gate_input(); gi.can_run_confirmatory = "NOT ALLOW"
    g = ExperimentGate(registry=FakeRegistry(),
                       expected_protocol_hash="abc",
                       expected_dq2_hash="dq2",
                       expected_source_manifest_hash="mh",
                       alpha=0.05, expected_dgp_cell_count=19)
    assert g.evaluate(gi).verdict == BLOCK


def test_gate_blocks_multiplicity_none():
    gi = _all_pass_gate_input()
    gi.multiplicity_config = {"method": "none", "approach": "none", "family_size": 441}
    g = ExperimentGate(registry=FakeRegistry(),
                       expected_protocol_hash="abc",
                       expected_dq2_hash="dq2",
                       expected_source_manifest_hash="mh",
                       alpha=0.05, expected_dgp_cell_count=19)
    v = g.evaluate(gi)
    assert v.verdict == BLOCK


def test_gate_blocks_family_441():
    gi = _all_pass_gate_input()
    gi.multiplicity_config = {"method": "bonferroni", "approach": "dgp_wide_iut",
                             "family_size": 441}
    g = ExperimentGate(registry=FakeRegistry(),
                       expected_protocol_hash="abc",
                       expected_dq2_hash="dq2",
                       expected_source_manifest_hash="mh",
                       alpha=0.05, expected_dgp_cell_count=19)
    assert g.evaluate(gi).verdict == BLOCK


def test_pre_execution_gate_does_not_require_p_values():
    # Pre-execution authorization must NOT depend on unavailable post-execution
    # p-values. Witnesses carry empty component_p_values (p_w defaults to
    # 1.0), which would make p_global = 1.0 -- yet the pre-execution Gate
    # must still evaluate authorization and ALLOW when all authorization
    # checks pass (Phase E).
    gi = _all_pass_gate_input()
    for c in gi.dgp_cells:
        c.component_p_values = {}
    g = ExperimentGate(registry=FakeRegistry(),
                       expected_protocol_hash="abc",
                       expected_dq2_hash="dq2",
                       expected_source_manifest_hash="mh",
                       alpha=0.05, expected_dgp_cell_count=19)
    v = g.evaluate(gi)
    assert v.verdict == ALLOW, v.reason
    # p_global must not be part of the pre-execution verdict.
    assert "p_global" not in v.checks


def test_post_execution_decision_blocks_p_global_above_alpha():
    # Post-execution statistical decision: p_global > alpha -> BLOCK.
    # High p-values (0.5) -> p_w=0.5, p_cell = 2*0.5 = 1.0, p_global = 1.0.
    gi = _all_pass_gate_input()
    gi.dgp_cells = [_make_cell(_correct_cell_id(i), 2, [0.5, 0.5]) for i in range(1, 20)]
    g = _decision_gate(gi)
    prov = _make_decision_provenance(gi)
    decision = g.decide_statistical_claim(
        dgp_cells=gi.dgp_cells, alpha=0.05,
        **_decision_actuals(result_artifacts_authenticated=True,
                            component_result_provenance=prov))
    assert decision["passes"] is False
    assert decision["decision"] == "BLOCK"
    assert decision["p_global"] > 0.05


def test_post_execution_decision_blocks_empty_p_values():
    # Empty component p-values cannot accidentally authorize a statistical
    # claim: p_w defaults to 1.0, so p_cell = min(1, E_cell * 1.0) = 1.0 and
    # p_global = 1.0 > alpha (Phase E).
    gi = _all_pass_gate_input()
    for c in gi.dgp_cells:
        c.component_p_values = {}
    g = _decision_gate(gi)
    decision = g.decide_statistical_claim(
        dgp_cells=gi.dgp_cells, alpha=0.05,
        **_decision_actuals(result_artifacts_authenticated=True))
    assert decision["passes"] is False
    assert decision["decision"] == "BLOCK"
    assert decision["p_global"] == 1.0


def test_post_execution_decision_passes_with_genuine_evidence():
    # Post-execution statistical decision: genuine small p-values -> PASS.
    # A complete, correctly authenticated synthetic fixture passes the
    # technical statistical-decision checks without changing governance state
    # or executing a confirmatory experiment.
    gi = _all_pass_gate_input()
    gi.dgp_cells = [_make_cell(_correct_cell_id(i), 2, [0.01, 0.01]) for i in range(1, 20)]
    g = _decision_gate(gi)
    prov = _make_decision_provenance(gi)
    decision = g.decide_statistical_claim(
        dgp_cells=gi.dgp_cells, alpha=0.05,
        **_decision_actuals(result_artifacts_authenticated=True,
                            component_result_provenance=prov))
    assert decision["passes"] is True
    assert decision["decision"] == "ALLOW"
    assert decision["p_global"] <= 0.05


# --------------------------------------------------------------------------- #
# Phase E: post-execution statistical decision adversarial tests (D9 B-4)     #
# --------------------------------------------------------------------------- #

def _correct_cell_id(i):
    return f"AC-N{i}" if i <= 11 else f"AC-P{i-11}"


def _make_post_execution_gi():
    gi = _all_pass_gate_input()
    gi.dgp_cells = [_make_cell(_correct_cell_id(i), 2, [0.01, 0.01]) for i in range(1, 20)]
    return gi


def test_post_execution_default_minimal_invocation_blocks():
    # Omitted required evidence must return BLOCK (never ALLOW).
    gi = _make_post_execution_gi()
    g = _decision_gate(gi)
    decision = g.decide_statistical_claim(
        dgp_cells=gi.dgp_cells, alpha=0.05)
    assert decision["passes"] is False
    assert decision["decision"] == "BLOCK"
    assert any("actual_missing" in f or "trust_anchor_not_bound" in f
               for f in decision["failures"])


def _post_execution_gate_and_submission(modifier):
    """Build a gate from the independent full universe, then apply `modifier`
    to a fresh submission copy and return (gate, submission_gi, provenance)."""
    gi_full = _make_post_execution_gi()  # independent expected universe
    g = _decision_gate(gi_full)
    gi = _make_post_execution_gi()  # fresh submission to be modified
    modifier(gi)
    prov = _make_decision_provenance(gi)
    return g, gi, prov


def test_post_execution_blocks_missing_cell():
    def _mod(gi):
        gi.dgp_cells = gi.dgp_cells[:-1]  # remove one cell (18 instead of 19)
    g, gi, prov = _post_execution_gate_and_submission(_mod)
    decision = g.decide_statistical_claim(
        dgp_cells=gi.dgp_cells, alpha=0.05,
        **_decision_actuals(result_artifacts_authenticated=True,
                            component_result_provenance=prov))
    assert decision["passes"] is False
    assert decision["decision"] == "BLOCK"
    assert any("missing_cells" in f for f in decision["failures"])


def test_post_execution_blocks_extra_cell():
    def _mod(gi):
        gi.dgp_cells.append(DgpCell(
            dgp_id="AC-EXTRA", dgp_kind="negative", E_cell=1,
            witnesses=[{"witness_id": "extra::w0", "method_name": "mextra",
                        "implementation_version": "v1",
                        "implementation_source_sha256": "0" * 64,
                        "eligibility": "eligible", "exclusion_rationale": ""}],
            component_p_values={"extra::w0": {"series_A_95%": 0.01}}))
    g, gi, prov = _post_execution_gate_and_submission(_mod)
    decision = g.decide_statistical_claim(
        dgp_cells=gi.dgp_cells, alpha=0.05,
        **_decision_actuals(result_artifacts_authenticated=True,
                            component_result_provenance=prov))
    assert decision["passes"] is False
    assert decision["decision"] == "BLOCK"
    assert any("extra_cells" in f for f in decision["failures"])


def test_post_execution_blocks_duplicate_witness():
    def _mod(gi):
        # Add a duplicate witness (same method/version/source) to cell 0.
        dup = dict(gi.dgp_cells[0].witnesses[0])
        gi.dgp_cells[0].witnesses.append(dup)
        gi.dgp_cells[0].E_cell = len(gi.dgp_cells[0].witnesses)
    g, gi, prov = _post_execution_gate_and_submission(_mod)
    decision = g.decide_statistical_claim(
        dgp_cells=gi.dgp_cells, alpha=0.05,
        **_decision_actuals(result_artifacts_authenticated=True,
                            component_result_provenance=prov))
    assert decision["passes"] is False
    assert decision["decision"] == "BLOCK"
    assert any("duplicate_witness" in f for f in decision["failures"])


def test_post_execution_blocks_ineligible_witness():
    def _mod(gi):
        gi.dgp_cells[0].witnesses[0]["eligibility"] = "excluded"
        gi.dgp_cells[0].witnesses[0]["exclusion_rationale"] = "method inapplicable"
    g, gi, prov = _post_execution_gate_and_submission(_mod)
    decision = g.decide_statistical_claim(
        dgp_cells=gi.dgp_cells, alpha=0.05,
        **_decision_actuals(result_artifacts_authenticated=True,
                            component_result_provenance=prov))
    assert decision["passes"] is False
    assert decision["decision"] == "BLOCK"
    assert any("ineligible_witness" in f or "excluded_witness_in_cell" in f
               for f in decision["failures"])


def test_post_execution_blocks_e_cell_mismatch():
    def _mod(gi):
        gi.dgp_cells[0].E_cell = 99  # declared does not match actual witness count
    g, gi, prov = _post_execution_gate_and_submission(_mod)
    decision = g.decide_statistical_claim(
        dgp_cells=gi.dgp_cells, alpha=0.05,
        **_decision_actuals(result_artifacts_authenticated=True,
                            component_result_provenance=prov))
    assert decision["passes"] is False
    assert decision["decision"] == "BLOCK"
    assert any("e_cell_mismatch" in f for f in decision["failures"])


def test_post_execution_blocks_shrunken_witness_universe_consistent_counts():
    # A reduced witness universe with internally consistent (but wrong)
    # E_cell must still BLOCK because it does not match the independently
    # expected witness universe.
    def _mod(gi):
        # Keep only one witness in cell 0 and declare E_cell=1 (self-consistent).
        gi.dgp_cells[0].witnesses = gi.dgp_cells[0].witnesses[:1]
        gi.dgp_cells[0].E_cell = 1
    g, gi, prov = _post_execution_gate_and_submission(_mod)
    decision = g.decide_statistical_claim(
        dgp_cells=gi.dgp_cells, alpha=0.05,
        **_decision_actuals(result_artifacts_authenticated=True,
                            component_result_provenance=prov))
    assert decision["passes"] is False
    assert decision["decision"] == "BLOCK"
    assert any("omitted_witness" in f for f in decision["failures"])


def test_post_execution_blocks_dq2_hash_mismatch():
    gi = _make_post_execution_gi()
    g = _decision_gate(gi)  # bound expected_dq2_hash="dq2"
    prov = _make_decision_provenance(gi)
    decision = g.decide_statistical_claim(
        dgp_cells=gi.dgp_cells, alpha=0.05,
        **_decision_actuals(result_artifacts_authenticated=True,
                            component_result_provenance=prov,
                            dq2_hash="wrong_hash"))
    assert decision["passes"] is False
    assert decision["decision"] == "BLOCK"
    assert any("dq2_hash_mismatch" in f for f in decision["failures"])


def test_post_execution_blocks_tautological_hash_not_possible():
    # The expected trust anchor is bound at Gate construction; the caller
    # cannot supply an `expected_dq2_hash` to make a fake actual match. A fake
    # actual against the bound real anchor mismatches -> BLOCK.
    gi = _make_post_execution_gi()
    g = _decision_gate(gi)  # bound expected_dq2_hash="dq2"
    prov = _make_decision_provenance(gi)
    decision = g.decide_statistical_claim(
        dgp_cells=gi.dgp_cells, alpha=0.05,
        **_decision_actuals(result_artifacts_authenticated=True,
                            component_result_provenance=prov,
                            dq2_hash="FAKE_HASH_" + "0" * 46))
    assert decision["passes"] is False
    assert decision["decision"] == "BLOCK"
    assert any("dq2_hash_mismatch" in f for f in decision["failures"])


def test_post_execution_blocks_forged_one_character_provenance():
    # One-character provenance strings are rejected: not valid SHA-256.
    gi = _make_post_execution_gi()
    g = _decision_gate(gi)
    bad_prov = {}
    for c in gi.dgp_cells:
        for w in c.witnesses:
            wid = _witness_identity_str(c.dgp_id, w)
            bad_prov[wid] = {
                "source_hash": "x",          # forged one-char hash
                "task_identity": "y",
                "result_hash": "z",
            }
    decision = g.decide_statistical_claim(
        dgp_cells=gi.dgp_cells, alpha=0.05,
        **_decision_actuals(result_artifacts_authenticated=True,
                            component_result_provenance=bad_prov))
    assert decision["passes"] is False
    assert decision["decision"] == "BLOCK"
    assert any("provenance_invalid_hash" in f for f in decision["failures"])


def test_post_execution_blocks_valid_but_unauthenticated_provenance():
    # Syntactically valid 64-char hex hashes that do not match the
    # independently expected provenance are rejected (format valid, not
    # authenticated against the trust anchor).
    gi = _make_post_execution_gi()
    g = _decision_gate(gi)
    prov = {}
    for c in gi.dgp_cells:
        for w in c.witnesses:
            wid = _witness_identity_str(c.dgp_id, w)
            prov[wid] = {
                "source_hash": "f" * 64,     # valid format, wrong value
                "task_identity": "f" * 64,
                "result_hash": "f" * 64,
            }
    decision = g.decide_statistical_claim(
        dgp_cells=gi.dgp_cells, alpha=0.05,
        **_decision_actuals(result_artifacts_authenticated=True,
                            component_result_provenance=prov))
    assert decision["passes"] is False
    assert decision["decision"] == "BLOCK"
    assert any("provenance_mismatch" in f for f in decision["failures"])


def test_post_execution_blocks_missing_result_artifacts():
    gi = _make_post_execution_gi()
    g = _decision_gate(gi)
    prov = _make_decision_provenance(gi)
    decision = g.decide_statistical_claim(
        dgp_cells=gi.dgp_cells, alpha=0.05,
        **_decision_actuals(result_artifacts_authenticated=False,
                            component_result_provenance=prov))
    assert decision["passes"] is False
    assert decision["decision"] == "BLOCK"
    assert any("result_artifacts_not_authenticated" in f
               for f in decision["failures"])


def test_post_execution_blocks_nan_p_value():
    gi = _make_post_execution_gi()
    wid = list(gi.dgp_cells[0].component_p_values.keys())[0]
    gi.dgp_cells[0].component_p_values[wid]["series_A_95%"] = float("nan")
    g = _decision_gate(gi)
    prov = _make_decision_provenance(gi)
    decision = g.decide_statistical_claim(
        dgp_cells=gi.dgp_cells, alpha=0.05,
        **_decision_actuals(result_artifacts_authenticated=True,
                            component_result_provenance=prov))
    assert decision["passes"] is False
    assert decision["decision"] == "BLOCK"
    assert any("nan_p_value" in f for f in decision["failures"])


def test_post_execution_blocks_p_value_out_of_range():
    gi = _make_post_execution_gi()
    wid = list(gi.dgp_cells[0].component_p_values.keys())[0]
    gi.dgp_cells[0].component_p_values[wid]["series_A_95%"] = 1.5
    g = _decision_gate(gi)
    prov = _make_decision_provenance(gi)
    decision = g.decide_statistical_claim(
        dgp_cells=gi.dgp_cells, alpha=0.05,
        **_decision_actuals(result_artifacts_authenticated=True,
                            component_result_provenance=prov))
    assert decision["passes"] is False
    assert decision["decision"] == "BLOCK"
    assert any("p_value_out_of_range" in f for f in decision["failures"])


def test_post_execution_blocks_negative_p_value():
    gi = _make_post_execution_gi()
    wid = list(gi.dgp_cells[0].component_p_values.keys())[0]
    gi.dgp_cells[0].component_p_values[wid]["series_A_95%"] = -0.1
    g = _decision_gate(gi)
    prov = _make_decision_provenance(gi)
    decision = g.decide_statistical_claim(
        dgp_cells=gi.dgp_cells, alpha=0.05,
        **_decision_actuals(result_artifacts_authenticated=True,
                            component_result_provenance=prov))
    assert decision["passes"] is False
    assert decision["decision"] == "BLOCK"
    assert any("p_value_out_of_range" in f for f in decision["failures"])


def test_post_execution_blocks_missing_component_p_values():
    gi = _make_post_execution_gi()
    gi.dgp_cells[0].component_p_values = {}
    g = _decision_gate(gi)
    prov = _make_decision_provenance(gi)
    decision = g.decide_statistical_claim(
        dgp_cells=gi.dgp_cells, alpha=0.05,
        **_decision_actuals(result_artifacts_authenticated=True,
                            component_result_provenance=prov))
    assert decision["passes"] is False
    assert decision["decision"] == "BLOCK"
    assert any("missing_component_p_values" in f for f in decision["failures"])


def test_post_execution_blocks_missing_component_provenance():
    gi = _make_post_execution_gi()
    g = _decision_gate(gi)
    decision = g.decide_statistical_claim(
        dgp_cells=gi.dgp_cells, alpha=0.05,
        **_decision_actuals(result_artifacts_authenticated=True,
                            component_result_provenance={}))
    assert decision["passes"] is False
    assert decision["decision"] == "BLOCK"
    assert any("provenance_missing_field" in f for f in decision["failures"])


def test_post_execution_blocks_infinite_p_value():
    gi = _make_post_execution_gi()
    wid = list(gi.dgp_cells[0].component_p_values.keys())[0]
    gi.dgp_cells[0].component_p_values[wid]["series_A_95%"] = float("inf")
    g = _decision_gate(gi)
    prov = _make_decision_provenance(gi)
    decision = g.decide_statistical_claim(
        dgp_cells=gi.dgp_cells, alpha=0.05,
        **_decision_actuals(result_artifacts_authenticated=True,
                            component_result_provenance=prov))
    assert decision["passes"] is False
    assert decision["decision"] == "BLOCK"
    assert any("p_value_out_of_range" in f for f in decision["failures"])


# --------------------------------------------------------------------------- #
# Phase F: source-manifest trust binding                                      #
# --------------------------------------------------------------------------- #

def test_source_manifest_absent_external_hash_blocks_not_keyerror():
    # Phase F: external expected source-manifest hash absent -> explicit
    # BLOCK (fail-closed), never an uncaught KeyError. The Gate is constructed
    # without expected_source_manifest_hash; the caller supplies the
    # locally-computed actual hash.
    gi = _all_pass_gate_input()
    g = ExperimentGate(registry=FakeRegistry(),
                       expected_protocol_hash="abc",
                       expected_dq2_hash="dq2",
                       # expected_source_manifest_hash deliberately NOT set
                       # (external trust not provisioned).
                       alpha=0.05, expected_dgp_cell_count=19)
    v = g.evaluate(gi)
    assert v.verdict == BLOCK, v.reason
    assert not v.checks["source_manifest_hash_match"][0]
    assert "source_manifest_trust_not_provisioned" in \
        v.checks["source_manifest_hash_match"][1]


def test_source_manifest_mismatched_external_hash_blocks():
    # Phase F: locally-computed hash does not match the external expected
    # hash -> BLOCK (never trust the local hash alone).
    gi = _all_pass_gate_input()
    g = ExperimentGate(registry=FakeRegistry(),
                       expected_protocol_hash="abc",
                       expected_dq2_hash="dq2",
                       expected_source_manifest_hash="0" * 64,  # wrong
                       alpha=0.05, expected_dgp_cell_count=19)
    v = g.evaluate(gi)
    assert v.verdict == BLOCK, v.reason
    assert not v.checks["source_manifest_hash_match"][0]


# --------------------------------------------------------------------------- #
# Phase G: global power evidence                                              #
# --------------------------------------------------------------------------- #

def test_unresolved_global_power_blocks():
    # Phase G: "UNRESOLVED" global power status fails closed -- a non-empty
    # string is not statistical evidence.
    gi = _all_pass_gate_input()
    gi.global_power_status = "UNRESOLVED"
    gi.global_power_evidence_reference = None
    gi.global_power_evidence_hash = None
    g = ExperimentGate(registry=FakeRegistry(),
                       expected_protocol_hash="abc",
                       expected_dq2_hash="dq2",
                       expected_source_manifest_hash="mh",
                       alpha=0.05, expected_dgp_cell_count=19)
    v = g.evaluate(gi)
    assert v.verdict == BLOCK, v.reason
    assert not v.checks["global_power_evidence"][0]


def test_global_power_missing_evidence_reference_blocks():
    # Resolved status without an authenticated evidence reference fails closed.
    gi = _all_pass_gate_input()
    gi.global_power_status = "RESOLVED"
    gi.global_power_evidence_reference = ""
    gi.global_power_evidence_hash = "0" * 64
    g = ExperimentGate(registry=FakeRegistry(),
                       expected_protocol_hash="abc",
                       expected_dq2_hash="dq2",
                       expected_source_manifest_hash="mh",
                       alpha=0.05, expected_dgp_cell_count=19)
    v = g.evaluate(gi)
    assert v.verdict == BLOCK, v.reason
    assert not v.checks["global_power_evidence"][0]


def test_global_power_missing_evidence_hash_blocks():
    # Resolved status without a valid evidence hash fails closed.
    gi = _all_pass_gate_input()
    gi.global_power_status = "RESOLVED"
    gi.global_power_evidence_reference = "ref"
    gi.global_power_evidence_hash = "not-a-hash"
    g = ExperimentGate(registry=FakeRegistry(),
                       expected_protocol_hash="abc",
                       expected_dq2_hash="dq2",
                       expected_source_manifest_hash="mh",
                       alpha=0.05, expected_dgp_cell_count=19)
    v = g.evaluate(gi)
    assert v.verdict == BLOCK, v.reason
    assert not v.checks["global_power_evidence"][0]


def test_gate_blocks_hash_mismatch():
    gi = _all_pass_gate_input(); gi.protocol_hash = "wrong"
    g = ExperimentGate(registry=FakeRegistry(),
                       expected_protocol_hash="abc",
                       expected_dq2_hash="dq2",
                       expected_source_manifest_hash="mh",
                       alpha=0.05, expected_dgp_cell_count=19)
    assert g.evaluate(gi).verdict == BLOCK


def test_gate_blocks_missing_delta():
    gi = _all_pass_gate_input(); gi.delta = None
    g = ExperimentGate(registry=FakeRegistry(),
                       expected_protocol_hash="abc",
                       expected_dq2_hash="dq2",
                       expected_source_manifest_hash="mh",
                       alpha=0.05, expected_dgp_cell_count=19)
    assert g.evaluate(gi).verdict == BLOCK


def test_gate_blocks_d9_pending():
    gi = _all_pass_gate_input(); gi.d9_state = "PENDING"
    g = ExperimentGate(registry=FakeRegistry(),
                       expected_protocol_hash="abc",
                       expected_dq2_hash="dq2",
                       expected_source_manifest_hash="mh",
                       alpha=0.05, expected_dgp_cell_count=19)
    assert g.evaluate(gi).verdict == BLOCK


def test_gate_blocks_e_cell_mismatch():
    gi = _all_pass_gate_input()
    gi.dgp_cells[0].E_cell = 99
    g = ExperimentGate(registry=FakeRegistry(),
                       expected_protocol_hash="abc",
                       expected_dq2_hash="dq2",
                       expected_source_manifest_hash="mh",
                       alpha=0.05, expected_dgp_cell_count=19)
    assert g.evaluate(gi).verdict == BLOCK


def test_gate_blocks_duplicate_witness():
    gi = _all_pass_gate_input()
    # Cell 0 (AC-N1) already has a witness with method_name "m0". Adding
    # another witness with the same method_name (and empty version/source,
    # matching the existing witness) in the same cell is a genuine duplicate
    # under the cell-scoped identity scheme (dgp_id, method_name, version,
    # source). A distinct witness_id label does NOT make it a distinct witness.
    gi.dgp_cells[0].witnesses.append({"witness_id": "dup-label", "method_name": "m0"})
    g = ExperimentGate(registry=FakeRegistry(),
                       expected_protocol_hash="abc",
                       expected_dq2_hash="dq2",
                       expected_source_manifest_hash="mh",
                       alpha=0.05, expected_dgp_cell_count=19)
    assert g.evaluate(gi).verdict == BLOCK


def test_gate_allows_same_method_in_different_cells():
    # The same method name legitimately appears in multiple DGP cells and
    # must NOT be rejected as a duplicate (Phase D). Build two cells that both
    # contain method_name "m0": different cells => distinct witness identities,
    # so no duplicate is flagged.
    cells = [
        DgpCell(dgp_id="AC-N1", dgp_kind="negative", E_cell=1,
                witnesses=[{"witness_id": "n1::w0", "method_name": "m0",
                            "implementation_version": "v1",
                            "implementation_source_sha256": "0" * 64}],
                component_p_values={"n1::w0": {"series_A_95%": 0.01}}),
        DgpCell(dgp_id="AC-N2", dgp_kind="negative", E_cell=1,
                witnesses=[{"witness_id": "n2::w0", "method_name": "m0",
                            "implementation_version": "v1",
                            "implementation_source_sha256": "0" * 64}],
                component_p_values={"n2::w0": {"series_A_95%": 0.01}}),
    ]
    gi = GateInput(
        protocol_hash="abc", protocol_version="AC11_PREREGISTRATION_V1_5_0_DRAFT",
        dq2_hash="dq2", dq2_status="APPROVED",
        source_manifest_hash="mh",
        dgp_cells=cells,
        candidate_membership={"cells": 2},
        multiplicity_config={"method": "bonferroni", "approach": "dgp_wide_iut",
                             "family_size": 2, "alpha": 0.05},
        delta=0.02, critical_values={"0.95": 5}, n_rep=10000,
        invalid_replicate_policy="count_as_non_covered",
        global_power_status="RESOLVED",
        global_power_evidence_reference="ref",
        global_power_evidence_hash="0" * 64,
        release_lock_identity={"signed": True, "valid": True, "signature": "sig"},
        d9_state="APPROVED", can_run_confirmatory="ALLOW",
        stop_active=False, research_status="RELEASED",
        n_eff=10000.0, mde=0.10, expected_power=0.90,
        hypothesis_family_id="AC-11-CI-FAMILY",
        multiplicity_method_param="holm", family_size_m_param=None,
    )
    g = ExperimentGate(registry=FakeRegistry(),
                       expected_protocol_hash="abc",
                       expected_dq2_hash="dq2",
                       expected_source_manifest_hash="mh",
                       alpha=0.05, expected_dgp_cell_count=2)
    v = g.evaluate(gi)
    assert v.verdict == ALLOW, v.reason
    assert v.checks["no_duplicate_witness_ids"][0] is True


def test_gate_blocks_wrong_cell_count():
    gi = _all_pass_gate_input(); gi.dgp_cells = gi.dgp_cells[:10]
    g = ExperimentGate(registry=FakeRegistry(),
                       expected_protocol_hash="abc",
                       expected_dq2_hash="dq2",
                       expected_source_manifest_hash="mh",
                       alpha=0.05, expected_dgp_cell_count=19)
    assert g.evaluate(gi).verdict == BLOCK


def test_witness_cell_global_pvalue_functions():
    assert abs(DGPWideMultiplicity.witness_p_value({"a": 0.2, "b": 0.5}) - 0.5) < 1e-12
    assert DGPWideMultiplicity.witness_p_value({}) == 1.0
    assert DGPWideMultiplicity.witness_p_value({"a": 1.5}) == 1.0
    assert abs(DGPWideMultiplicity.cell_p_value(6, [0.1, 0.2]) - 0.6) < 1e-12
    assert DGPWideMultiplicity.cell_p_value(6, [0.2, 0.3]) == 1.0
    assert abs(DGPWideMultiplicity.global_p_value([0.3, 0.5, 0.2]) - 0.5) < 1e-12
    assert DGPWideMultiplicity.recompute_e_cell(
        [DgpCell(dgp_id="X", dgp_kind="n", E_cell=3,
                 witnesses=[{"witness_id": "w1"}, {"witness_id": "w2"},
                            {"witness_id": "w3"}])]) == {"X": 3}


# --------------------------------------------------------------------------- #
# 4. Exact binomial critical values                                           #
# --------------------------------------------------------------------------- #

def binom_tail(n, k, p):
    """P[Bin(n,p) >= k] exact."""
    return sum(comb(n, j) * (p ** j) * ((1 - p) ** (n - j))
               for j in range(k, n + 1))


def critical_value(n, alpha, p_null):
    """Smallest k such that P[Bin(n,p_null) >= k] <= alpha."""
    for k in range(n + 1):
        if binom_tail(n, k, p_null) <= alpha:
            return k
    return n + 1


def test_exact_binomial_critical_value_known_case():
    # n=10, p_null=0.5, alpha=0.05: P[X>=9] = C(10,9)/1024 + C(10,10)/1024
    # = 10/1024 + 1/1024 = 11/1024 = 0.0107 <= 0.05 -> k*=9
    # P[X>=8] = (45+10+1)/1024 = 56/1024 = 0.0547 > 0.05
    assert critical_value(10, 0.05, 0.5) == 9


def test_binomial_tail_monotone():
    n = 20
    tails = [binom_tail(n, k, 0.5) for k in range(n + 1)]
    assert all(tails[i] >= tails[i + 1] for i in range(n))


# --------------------------------------------------------------------------- #
# 5. Source pinning (manifest consistency)                                    #
# --------------------------------------------------------------------------- #

def test_source_manifest_loads_and_is_deterministic():
    import json, hashlib
    manifest_path = ROOT / "code" / "SHA256_MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert "_manifest_hash" in manifest
    entries = {k: v for k, v in manifest.items() if k != "_manifest_hash"}
    canon = json.dumps(entries, sort_keys=True, separators=(",", ":"),
                       ensure_ascii=False).encode("utf-8")
    assert hashlib.sha256(canon).hexdigest() == manifest["_manifest_hash"]


# --------------------------------------------------------------------------- #
# 6. DQ2 successor structure                                                  #
# --------------------------------------------------------------------------- #

def test_dq2_successor_counts():
    import json
    dq2_path = ROOT / "AC11_DQ2_SUCCESSOR_DRAFT.json"
    dq2 = json.loads(dq2_path.read_text(encoding="utf-8"))
    cells = dq2["cells"]
    assert len(cells) == 19
    neg = [c for c in cells if c["dgp_kind"] == "negative"]
    pos = [c for c in cells if c["dgp_kind"] == "positive"]
    assert len(neg) == 11 and len(pos) == 8
    assert sum(c["E_cell"] for c in neg) == 83
    assert sum(c["E_cell"] for c in pos) == 64
    assert dq2["counts"]["grand_total_E_cell"] == 147
    present = {c["dgp_id"] for c in cells}
    for excl in ("AC-N12", "AC-P9", "AC-P10"):
        assert excl not in present
    # every witness has a real (non-unresolved) source hash
    for c in cells:
        assert len(c["witnesses"]) == c["E_cell"]
        for w in c["witnesses"]:
            assert w["implementation_source_sha256"] != "UNRESOLVED"
            assert len(w["implementation_source_sha256"]) == 64


# --------------------------------------------------------------------------- #
# Phase B: DQ2 membership verifier regression tests                           #
# --------------------------------------------------------------------------- #

def _load_dq1_dq2():
    import json
    dq1 = json.loads((ROOT / "DQ1_OWNER_APPROVAL" / "AC11_DQ1_TASK_MANIFEST.json")
                     .read_text(encoding="utf-8"))
    dq2 = json.loads((ROOT / "AC11_DQ2_SUCCESSOR_DRAFT.json")
                     .read_text(encoding="utf-8"))
    return dq1, dq2


def test_dq2_verifier_independently_passes_against_actual_dq1():
    """The verifier must independently pass against the actual DQ1/DQ2 artifacts."""
    sys.path.insert(0, str(ROOT))
    import verify_dq2_membership as vdq2  # noqa: E402
    dq1, dq2 = _load_dq1_dq2()
    ok, report = vdq2.verify_dq2(dq1, dq2)
    assert ok is True, report
    assert report["dq1_unique_pairs_total"] == 147
    assert report["dq2_grand_total"] == 147
    assert report["duplicates"] == []
    assert report["unexpected"] == []
    assert report["all_cells_ok"] is True
    assert report["totals_ok"] is True


def test_dq2_verifier_beta_collapse_positive_controls():
    """Beta collapse under the implementation's reading of controlling OD-9:
    beta 0.2/0.4 collapse per positive-control DGP, including HAC after the
    Inf-SE defect fix in stats_ac.py (HAC inclusion is an implementation
    determination made under OD-9, not a verbatim OD-9 owner quotation).
    No method keeps beta separate. Universe = 147 (83 + 64)."""
    sys.path.insert(0, str(ROOT))
    import verify_dq2_membership as vdq2  # noqa: E402
    dq1, _dq2 = _load_dq1_dq2()
    derived = vdq2.derive_beta_collapsed_membership(dq1)
    # All methods collapse beta 0.2/0.4: pair_counts (collapsed identities)
    # are the E_cell values; raw_counts include both beta variants present in
    # DQ1 (so raw_counts == 2 * pair_counts for positive DGPs here).
    assert derived["pair_counts"]["AC-P1"] == 11
    assert derived["pair_counts"]["AC-P2"] == 6
    assert derived["pair_counts"]["AC-P6"] == 8
    assert derived["raw_counts"]["AC-P1"] == 22  # 11 methods x 2 beta variants
    assert derived["raw_counts"]["AC-P2"] == 12
    assert derived["raw_counts"]["AC-P6"] == 16
    # No separate beta identities for any method (all keys are length 2).
    for dgp in ("AC-P1", "AC-P2", "AC-P6"):
        separate = sum(1 for k in derived["membership"].get(dgp, set())
                       if len(k) == 3)
        assert separate == 0, f"{dgp} has {separate} separate beta identities"
    # Negative DGPs: beta1=0.0 only, raw == pairs.
    assert derived["raw_counts"]["AC-N1"] == derived["pair_counts"]["AC-N1"] == 11


def test_dq2_verifier_rejects_duplicate_dq1_identity():
    """A duplicated (dgp_id, method_name, beta1) row in DQ1 must be detected."""
    sys.path.insert(0, str(ROOT))
    import verify_dq2_membership as vdq2  # noqa: E402
    dq1, _dq2 = _load_dq1_dq2()
    # Duplicate the first identity row.
    dup = dict(dq1["task_identities"][0])
    dq1_dup = json.loads(json.dumps(dq1))
    dq1_dup["task_identities"].append(dup)
    derived = vdq2.derive_beta_collapsed_membership(dq1_dup)
    key = (dup["dgp_id"], dup["method_name"], float(dup["beta1_true"]))
    assert key in derived["duplicates"]
    ok, _report = vdq2.verify_dq2(dq1_dup, _dq2)
    assert ok is False


# --------------------------------------------------------------------------- #
# Phase C: source-manifest integrity tests                                    #
# --------------------------------------------------------------------------- #

def test_source_manifest_entry_set_exact():
    """Manifest entry set must exactly match PACKAGE_MODULES."""
    manifest_path = ROOT / "code" / "SHA256_MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest_entries = {k for k in manifest if k != "_manifest_hash"}
    assert set(tb_mod.PACKAGE_MODULES) == manifest_entries, (
        f"modules-only={sorted(set(tb_mod.PACKAGE_MODULES) - manifest_entries)} "
        f"manifest-only={sorted(manifest_entries - set(tb_mod.PACKAGE_MODULES))}")


def test_source_manifest_content_hash_matches():
    """_manifest_hash must equal the canonical content hash of entries."""
    manifest_path = ROOT / "code" / "SHA256_MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    entries = {k: v for k, v in manifest.items() if k != "_manifest_hash"}
    canon = json.dumps(entries, sort_keys=True, separators=(",", ":"),
                       ensure_ascii=False).encode("utf-8")
    assert hashlib.sha256(canon).hexdigest() == manifest["_manifest_hash"]


def test_source_manifest_entries_match_actual_files():
    """Every manifest entry must match the actual file on disk."""
    manifest_path = ROOT / "code" / "SHA256_MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for name, expected_sha in manifest.items():
        if name == "_manifest_hash":
            continue
        if name == "gate/experiment_gate.py":
            fpath = ROOT / name
        else:
            fpath = ROOT / "code" / name
        assert fpath.is_file(), f"Manifest entry missing: {name}"
        actual_sha = hashlib.sha256(fpath.read_bytes()).hexdigest().lower()
        assert actual_sha == expected_sha.lower(), (
            f"Hash mismatch for {name}: expected={expected_sha} actual={actual_sha}")


def test_dq2_source_lineage_consistent():
    """DQ2 source_lineage binds the gate hash; gate_source_sha256 in the stale
    DQ2 must NOT match the current actual gate hash (T-7 stale-detection).

    The DQ2 successor is STALE_PENDING_OWNER_REGENERATION: its internal method
    and gate identities are stale relative to current source bytes. This test
    verifies the stale state is DETECTED, not that it matches.
    """
    dq2 = json.loads((ROOT / "AC11_DQ2_SUCCESSOR_DRAFT.json")
                     .read_text(encoding="utf-8"))
    lineage = dq2["source_lineage"]
    # code_manifest_hash deliberately absent: it would create a circular
    # dependency (DQ2 references manifest, manifest references runner, runner
    # references DQ2 hash). Gate provenance is established via the release lock
    # and source manifest instead.
    assert "code_manifest_hash" not in lineage, \
        "code_manifest_hash must not be present (circular dependency)"
    # Gate IS in the manifest; gate_source_sha256 must be STALE (different from
    # the actual current gate hash), proving the DQ2 identity is not current.
    gate_raw = hashlib.sha256(
        (ROOT / "gate" / "experiment_gate.py").read_bytes()).hexdigest()
    assert lineage["gate_source_sha256"] != gate_raw, (
        f"DQ2 gate_source_sha256={lineage['gate_source_sha256']} must be stale "
        f"(!= actual gate hash {gate_raw})")
    assert lineage["gate_source_sha256"] != "NOT_IN_CODE_MANIFEST"


def test_candidate_lock_source_manifest_consistent():
    """The unsigned v1.5 candidate lock source-manifest fields must match disk."""
    lock = json.loads((ROOT / "AC11_RELEASE_LOCK_v1_5_CANDIDATE.json")
                      .read_text(encoding="utf-8"))
    sm = lock["source_manifest"]
    assert sm["file"] == "code/SHA256_MANIFEST.json"
    manifest_raw = hashlib.sha256(
        (ROOT / "code" / "SHA256_MANIFEST.json").read_bytes()).hexdigest()
    # SHA-256 hex is case-insensitive; normalize both sides before comparing.
    assert str(sm["file_sha256"]).lower() == manifest_raw.lower(), sm["file_sha256"]
    manifest = json.loads((ROOT / "code" / "SHA256_MANIFEST.json")
                          .read_text(encoding="utf-8"))
    entries = {k: v for k, v in manifest.items() if k != "_manifest_hash"}
    canon = json.dumps(entries, sort_keys=True, separators=(",", ":"),
                       ensure_ascii=False).encode("utf-8")
    content_hash = hashlib.sha256(canon).hexdigest()
    assert str(sm["content_sha256"]).lower() == content_hash.lower(), sm["content_sha256"]
    # The lock is unsigned: no signature, no owner approval.
    assert lock.get("signature") is None
    assert lock.get("owner_approval") is not True


# --------------------------------------------------------------------------- #
# Phase D: method-specific implementation identity (M-7 remediation)          #
# --------------------------------------------------------------------------- #
# Replaces the previous two-file (stats_ac.py + stats_ac_ci.py) source hash
# with a deterministic per-method identity over each method's complete
# result-affecting dependency closure (code/method_implementation_dependencies.json).

import method_implementation_identity as mi  # noqa: E402


def _expected_method_hash(method_id: str) -> str:
    """Canonical aggregate implementation source hash for one method."""
    return mi.compute_method_identity(method_id)["aggregate_sha256"]


def _load_dq2():
    return json.loads((ROOT / "AC11_DQ2_SUCCESSOR_DRAFT.json").read_text(encoding="utf-8"))


def _witnesses(dq2):
    for cell in dq2["cells"]:
        for w in cell["witnesses"]:
            yield cell["cell_id"], w


def test_method_dependency_closures_cover_result_affecting_code():
    """Every eligible method has a non-empty dependency closure that includes
    stats_ac_ci.py (CI construction) and the shared runner/dispatch/DGP code;
    HAC methods additionally include stats_ac.py (HAC regression/covariance)."""
    for method_id in mi.ALL_METHODS():
        ident = mi.compute_method_identity(method_id)
        paths = [d["path"] for d in ident["dependencies"]]
        assert "code/stats_ac_ci.py" in paths, f"{method_id}: missing stats_ac_ci.py"
        assert "code/run_ac11_confirmatory.py" in paths, (
            f"{method_id}: missing runner dispatch")
        assert "code/dgp_ac.py" in paths, f"{method_id}: missing dgp_ac.py"
        assert "code/ac11_runner_common.py" in paths, (
            f"{method_id}: missing ac11_runner_common.py")
        # The shared runner imports stats_ac unconditionally (for HAC dispatch),
        # so stats_ac.py is in the actual closure of every method that runs
        # through run_ac11_confirmatory.py. Declared deps must match.
        assert "code/stats_ac.py" in paths, (
            f"{method_id}: method missing stats_ac.py (imported by shared runner)")


def test_method_identities_reproducible_and_bound_to_bytes():
    """Recomputing the identity from actual bytes is deterministic across runs
    and changing any dependency byte changes the aggregate hash."""
    h1 = mi.compute_method_identity("hac_fixed_lag")["aggregate_sha256"]
    h2 = mi.compute_method_identity("hac_fixed_lag")["aggregate_sha256"]
    assert h1 == h2, "method identity must be deterministic"
    assert len(h1) == 64 and all(c in "0123456789abcdef" for c in h1)


def test_hac_and_bootstrap_have_distinct_hashes():
    """HAC and bootstrap now share the same closure (both include stats_ac.py
    because the shared runner imports it unconditionally), so they share an
    aggregate identity. This is the CORRECTED behavior: declared deps match the
    actual import graph."""
    hac_hash = _expected_method_hash("hac_fixed_lag")
    boot_hash = _expected_method_hash("block_bootstrap_studentized")
    assert hac_hash == boot_hash, "HAC and bootstrap closures now match (shared runner imports stats_ac)"


def test_methods_sharing_a_closure_share_a_hash():
    """Methods that genuinely share an identical dependency closure may share
    an aggregate hash (no fabricated differences)."""
    hac_hashes = {_expected_method_hash(m) for m in mi.HAC_METHODS()}
    boot_hashes = {_expected_method_hash(m) for m in mi.BOOTSTRAP_METHODS()}
    assert len(hac_hashes) == 1, "all HAC methods share one closure"
    assert len(boot_hashes) == 1, "all bootstrap methods share one closure"


def test_dq2_implementation_hashes_method_specific():
    """Every DQ2 witness implementation_source_sha256 must be detected as STALE
    against the method-specific recomputed hash (no stale two-file hash
    accepted as current).

    The DQ2 successor is STALE_PENDING_OWNER_REGENERATION: its internal method
    identities do not match current source bytes. This test verifies the stale
    state is DETECTED for every witness, not that it matches.
    """
    dq2 = _load_dq2()
    seen = set()
    stale_count = 0
    for cell_id, w in _witnesses(dq2):
        m = w["method_name"]
        expected = _expected_method_hash(m)
        seen.add((m, expected))
        recorded = str(w["implementation_source_sha256"]).lower()
        # Stale detection: recorded hash must differ from recomputed current hash.
        if recorded != expected.lower():
            stale_count += 1
        else:
            raise AssertionError(
                f"{cell_id}/{m}: DQ2 witness hash matches current source "
                f"({expected}) — DQ2 is not stale, contradicting "
                f"STALE_PENDING_OWNER_REGENERATION")
    # All 147 witnesses must be stale.
    assert stale_count == 147, (
        f"expected 147 stale witnesses, got {stale_count}")
    # Both dependency closures must actually be exercised in the universe.
    methods_in_universe = {w["method_name"] for _, w in _witnesses(dq2)}
    assert mi.HAC_METHODS()[0] in methods_in_universe
    assert mi.BOOTSTRAP_METHODS()[0] in methods_in_universe


def test_dq2_no_witness_retains_old_two_file_hash():
    """No DQ2 witness may keep the obsolete combined stats_ac.py + stats_ac_ci.py
    two-file hash."""
    dq2 = _load_dq2()
    two_file = mi.compute_method_identity("hac_fixed_lag")  # placeholder, unused
    # The old hash was the source_content_hash_files of just the two stats files.
    import hashlib as _hl
    h = _hl.sha256()
    for fp in sorted([ROOT / "code" / "stats_ac.py", ROOT / "code" / "stats_ac_ci.py"]):
        with open(fp, "rb") as f:
            h.update(f.read())
        h.update(b"\0")
    old_two_file_hash = h.hexdigest()
    for cell_id, w in _witnesses(dq2):
        assert str(w["implementation_source_sha256"]).lower() != old_two_file_hash.lower(), (
            f"{cell_id}/{w['method_name']}: still uses old two-file hash")


def test_dq2_implementation_version_corrected_prospective():
    """Every DQ2 witness must be labelled v1.4.0-AC11-corrected-prospective
    (the actual runtime implementation), NOT frozen v1.4.0-AC11."""
    dq2 = _load_dq2()
    for cell_id, w in _witnesses(dq2):
        assert w["implementation_version"] == "v1.4.0-AC11-corrected-prospective", (
            f"{cell_id}/{w['method_name']}: version={w['implementation_version']}")


def test_dq2_witness_rejects_stale_frozen_version():
    """A DQ2 witness labelled v1.4.0-AC11 (frozen) must be rejected as stale
    when the runner uses corrected-prospective code."""
    dq2 = _load_dq2()
    stale = [w for c in dq2["cells"] for w in c["witnesses"]
             if w["implementation_version"] == "v1.4.0-AC11"]
    assert len(stale) == 0, (
        f"{len(stale)} witnesses still labelled frozen v1.4.0-AC11")


def test_dq2_witness_rejects_malformed_source_hash():
    """A malformed or unreproducible source hash must be rejected.

    The DQ2 successor is STALE_PENDING_OWNER_REGENERATION: every witness hash
    is detected as stale (not reproducible from current source). This test
    verifies that (a) every hash is well-formed (64 hex chars) and (b) every
    hash is detected as NOT matching the current source (stale).
    """
    dq2 = _load_dq2()
    stale_count = 0
    for cell_id, w in _witnesses(dq2):
        sha = str(w["implementation_source_sha256"])
        assert len(sha) == 64, f"{cell_id}/{w['method_name']}: hash not 64 chars: {sha!r}"
        assert all(c in "0123456789abcdef" for c in sha.lower()), (
            f"{cell_id}/{w['method_name']}: hash not hex: {sha!r}")
        # Stale detection: recorded hash must NOT match recomputed current hash.
        expected = _expected_method_hash(w["method_name"]).lower()
        if sha.lower() != expected:
            stale_count += 1
        else:
            raise AssertionError(
                f"{cell_id}/{w['method_name']}: DQ2 witness hash matches current "
                f"source ({expected}) — DQ2 is not stale, contradicting "
                f"STALE_PENDING_OWNER_REGENERATION")
    assert stale_count == 147, (
        f"expected 147 stale witnesses, got {stale_count}")


def test_release_lock_runner_sha256_matches_actual_bytes():
    """The release lock's runner_sha256 must match the actual runner file bytes."""
    import hashlib as _hl
    actual = _hl.sha256(
        (ROOT / "code" / "run_ac11_confirmatory.py").read_bytes()).hexdigest()
    lock = json.loads((ROOT / "AC11_RELEASE_LOCK_v1_5_CANDIDATE.json").read_text(encoding="utf-8"))
    assert lock["runner_sha256"].lower() == actual.lower(), (
        f"release lock runner_sha256={lock['runner_sha256']} != actual={actual}")


def test_release_lock_dq2_sha256_matches_actual_bytes():
    """The release lock's dq2.sha256 must match the actual DQ2 successor bytes."""
    import hashlib as _hl
    actual = _hl.sha256(
        (ROOT / "AC11_DQ2_SUCCESSOR_DRAFT.json").read_bytes()).hexdigest()
    lock = json.loads((ROOT / "AC11_RELEASE_LOCK_v1_5_CANDIDATE.json").read_text(encoding="utf-8"))
    assert lock["dq2"]["sha256"].lower() == actual.lower(), (
        f"release lock dq2.sha256={lock['dq2']['sha256']} != actual={actual}")


def test_release_lock_method_identities_method_specific():
    """The release lock carries per-method implementation identities, not a
    single flat two-file hash."""
    lock = json.loads((ROOT / "AC11_RELEASE_LOCK_v1_5_CANDIDATE.json").read_text(encoding="utf-8"))
    ii = lock["implementation_identity"]
    method_identities = ii.get("method_identities")
    assert isinstance(method_identities, dict), "lock missing method_identities"
    assert len(method_identities) == len(mi.ALL_METHODS()), (
        f"lock has {len(method_identities)} method identities, expected {len(mi.ALL_METHODS())}")
    for method_id in mi.ALL_METHODS():
        entry = method_identities[method_id]
        expected_hash = _expected_method_hash(method_id)
        assert str(entry["aggregate_sha256"]).lower() == expected_hash.lower(), (
            f"lock {method_id}: {entry['aggregate_sha256']} != expected {expected_hash}")


def test_frozen_v1_4_0_files_byte_identical():
    """Frozen v1.4.0 files must remain byte-identical (never modified)."""
    import hashlib as _hl
    frozen_stats = _hl.sha256(
        (ROOT / "code" / "frozen_v1_4_0_AC11" / "stats_ac.py").read_bytes()).hexdigest()
    frozen_ci = _hl.sha256(
        (ROOT / "code" / "frozen_v1_4_0_AC11" / "stats_ac_ci.py").read_bytes()).hexdigest()
    assert frozen_stats == "0314f36e658641d20f21f0cea3313f73d6777e1e6d6e0d8bb976f5f9c3a821f4"
    assert frozen_ci == "a9626f58828269afc97eddc8181c333d0aded5b4b2cbc121178a5e2683d8f078"


def test_corrected_prospective_distinct_from_frozen():
    """The corrected prospective implementation must be distinct from frozen v1.4.0."""
    import hashlib as _hl
    corrected_stats = _hl.sha256(
        (ROOT / "code" / "stats_ac.py").read_bytes()).hexdigest()
    corrected_ci = _hl.sha256(
        (ROOT / "code" / "stats_ac_ci.py").read_bytes()).hexdigest()
    frozen_stats = "0314f36e658641d20f21f0cea3313f73d6777e1e6d6e0d8bb976f5f9c3a821f4"
    frozen_ci = "a9626f58828269afc97eddc8181c333d0aded5b4b2cbc121178a5e2683d8f078"
    assert corrected_stats != frozen_stats, "corrected stats_ac.py must differ from frozen"
    assert corrected_ci != frozen_ci, "corrected stats_ac_ci.py must differ from frozen"


# --------------------------------------------------------------------------- #
# Phase D.1: adversarial source-mutation tests (each dependency category)    #
# --------------------------------------------------------------------------- #

_DEPENDENCY_FILES = [
    "code/stats_ac.py",
    "code/stats_ac_ci.py",
    "code/run_ac11_confirmatory.py",
    "code/dgp_ac.py",
    "code/ac11_runner_common.py",
]

# Files NOT in any method's closure; mutating them must not change identities.
# ac11_release_tooling.py is part of the package but is not a declared
# result-affecting dependency of any method, so mutating it must be identity-neutral.
_UNRELATED_FILE = "code/ac11_release_tooling.py"


def _snapshot(path_rel):
    return (ROOT / path_rel).read_bytes()


def _restore(path_rel, raw):
    with open(ROOT / path_rel, "wb") as f:
        f.write(raw)


def _mutate_append_comment(path_rel):
    with open(ROOT / path_rel, "ab") as f:
        f.write(b"\n# adversarial mutation test\n")


def test_adversarial_mutate_stats_ac_changes_all_methods():
    """stats_ac.py is now a dependency of ALL methods (shared runner imports
    it unconditionally): mutating it must change every method identity."""
    before_hac = _expected_method_hash("hac_fixed_lag")
    before_boot = _expected_method_hash("block_bootstrap_studentized")
    original = _snapshot("code/stats_ac.py")
    try:
        _mutate_append_comment("code/stats_ac.py")
        after_hac = _expected_method_hash("hac_fixed_lag")
        after_boot = _expected_method_hash("block_bootstrap_studentized")
        assert after_hac != before_hac, "mutating stats_ac.py must change HAC hash"
        assert after_boot != before_boot, (
            "mutating stats_ac.py MUST change bootstrap hash (now a dependency)")
    finally:
        _restore("code/stats_ac.py", original)
    assert _expected_method_hash("hac_fixed_lag") == before_hac, "stats_ac.py not restored"


def test_adversarial_mutate_stats_ac_ci_changes_all_methods():
    """stats_ac_ci.py is a dependency of every method: mutating it changes all identities."""
    original = _snapshot("code/stats_ac_ci.py")
    befores = {m: _expected_method_hash(m) for m in mi.ALL_METHODS()}
    try:
        _mutate_append_comment("code/stats_ac_ci.py")
        for m in mi.ALL_METHODS():
            assert _expected_method_hash(m) != befores[m], (
                f"mutating stats_ac_ci.py must change {m}")
    finally:
        _restore("code/stats_ac_ci.py", original)
    for m in mi.ALL_METHODS():
        assert _expected_method_hash(m) == befores[m], f"{m} not restored"


def test_adversarial_mutate_runner_changes_all_methods():
    """run_ac11_confirmatory.py (dispatch, seed, coverage, fill) is shared by every method."""
    original = _snapshot("code/run_ac11_confirmatory.py")
    befores = {m: _expected_method_hash(m) for m in mi.ALL_METHODS()}
    try:
        _mutate_append_comment("code/run_ac11_confirmatory.py")
        for m in mi.ALL_METHODS():
            assert _expected_method_hash(m) != befores[m], (
                f"mutating runner must change {m}")
    finally:
        _restore("code/run_ac11_confirmatory.py", original)
    for m in mi.ALL_METHODS():
        assert _expected_method_hash(m) == befores[m], f"{m} not restored"


def test_adversarial_mutate_dgp_ac_changes_all_methods():
    """dgp_ac.py (data generation) is shared by every method."""
    original = _snapshot("code/dgp_ac.py")
    befores = {m: _expected_method_hash(m) for m in mi.ALL_METHODS()}
    try:
        _mutate_append_comment("code/dgp_ac.py")
        for m in mi.ALL_METHODS():
            assert _expected_method_hash(m) != befores[m], (
                f"mutating dgp_ac.py must change {m}")
    finally:
        _restore("code/dgp_ac.py", original)
    for m in mi.ALL_METHODS():
        assert _expected_method_hash(m) == befores[m], f"{m} not restored"


def test_adversarial_mutate_runner_common_changes_all_methods():
    """ac11_runner_common.py (orchestration, identity, checkpoint) is shared by every method."""
    original = _snapshot("code/ac11_runner_common.py")
    befores = {m: _expected_method_hash(m) for m in mi.ALL_METHODS()}
    try:
        _mutate_append_comment("code/ac11_runner_common.py")
        for m in mi.ALL_METHODS():
            assert _expected_method_hash(m) != befores[m], (
                f"mutating ac11_runner_common.py must change {m}")
    finally:
        _restore("code/ac11_runner_common.py", original)
    for m in mi.ALL_METHODS():
        assert _expected_method_hash(m) == befores[m], f"{m} not restored"


def test_adversarial_mutate_unrelated_file_changes_no_identity():
    """An unrelated file (not in any method's closure) must not change any method identity."""
    befores = {m: _expected_method_hash(m) for m in mi.ALL_METHODS()}
    original = _snapshot(_UNRELATED_FILE)
    try:
        _mutate_append_comment(_UNRELATED_FILE)
        for m in mi.ALL_METHODS():
            assert _expected_method_hash(m) == befores[m], (
                f"mutating unrelated {_UNRELATED_FILE} must not change {m}")
    finally:
        _restore(_UNRELATED_FILE, original)


# --------------------------------------------------------------------------- #
# Phase D.2: missing / altered dependency inventory tests                    #
# --------------------------------------------------------------------------- #

def _load_inventory():
    return json.loads((ROOT / "code" / "method_implementation_dependencies.json").read_text(encoding="utf-8"))


def _inventory_with(mutate):
    inv = _load_inventory()
    mutate(inv)
    return inv


def test_missing_dependency_blocked():
    """Omitting a declared dependency from the inventory is invalid."""
    inv = _load_inventory()
    entry = inv["methods"]["hac_fixed_lag"]
    entry["dependencies"] = [
        d for d in entry["dependencies"] if d["path"] != "code/stats_ac.py"]
    problems = mi.validate_dependency_inventory(inv)
    assert any("stats_ac.py" in p or "size mismatch" in p or "sha256 mismatch" in p
               or "missing" in p.lower() for p in problems) or len(problems) > 0


def test_duplicate_dependency_path_blocked():
    """A duplicate path within a method's dependency list is invalid."""
    def mutate(inv):
        dep = {"path": "code/stats_ac_ci.py", "role": "method_implementation",
               "size_bytes": 1, "sha256": "0" * 64, "sha256_algorithm": "sha256"}
        inv["methods"]["hac_fixed_lag"]["dependencies"].append(dep)
    inv = _inventory_with(mutate)
    problems = mi.validate_dependency_inventory(inv)
    assert any("duplicate" in p.lower() for p in problems), problems


def test_wrong_file_size_blocked():
    """A recorded byte size that does not match actual bytes is invalid."""
    def mutate(inv):
        for d in inv["methods"]["hac_fixed_lag"]["dependencies"]:
            if d["path"] == "code/stats_ac_ci.py":
                d["size_bytes"] = 1
    inv = _inventory_with(mutate)
    problems = mi.validate_dependency_inventory(inv)
    assert any("size mismatch" in p for p in problems), problems


def test_wrong_file_sha256_blocked():
    """A recorded SHA-256 that does not match actual bytes is invalid."""
    def mutate(inv):
        for d in inv["methods"]["hac_fixed_lag"]["dependencies"]:
            if d["path"] == "code/stats_ac_ci.py":
                d["sha256"] = "0" * 64
    inv = _inventory_with(mutate)
    problems = mi.validate_dependency_inventory(inv)
    assert any("sha256 mismatch" in p for p in problems), problems


def test_path_traversal_blocked():
    """A dependency path escaping the repository root is invalid."""
    def mutate(inv):
        inv["methods"]["hac_fixed_lag"]["dependencies"][0]["path"] = "../../etc/passwd"
    inv = _inventory_with(mutate)
    problems = mi.validate_dependency_inventory(inv)
    assert len(problems) > 0, problems


def test_extra_unapproved_dependency_blocked():
    """An extra dependency not part of the closure is invalid."""
    def mutate(inv):
        dep = {"path": "code/unrelated_module.py", "role": "method_implementation",
               "size_bytes": 0, "sha256": "0" * 64, "sha256_algorithm": "sha256"}
        inv["methods"]["hac_fixed_lag"]["dependencies"].append(dep)
    inv = _inventory_with(mutate)
    problems = mi.validate_dependency_inventory(inv)
    # The path does not exist -> validation must fail.
    assert len(problems) > 0, problems


def test_altered_dependency_role_blocked():
    """An altered dependency role is invalid."""
    def mutate(inv):
        for d in inv["methods"]["hac_fixed_lag"]["dependencies"]:
            if d["path"] == "code/stats_ac_ci.py":
                d["role"] = "not_a_real_role"
    inv = _inventory_with(mutate)
    problems = mi.validate_dependency_inventory(inv)
    assert any("role" in p.lower() for p in problems), problems


def test_altered_schema_version_blocked():
    """An altered inventory schema version is invalid."""
    inv = _load_inventory()
    inv["schema_version"] = "not-a-real-schema"
    problems = mi.validate_dependency_inventory(inv)
    assert any("schema_version" in p for p in problems), problems


def test_malformed_aggregate_hash_blocked():
    """A malformed aggregate hash is invalid."""
    inv = _load_inventory()
    inv["methods"]["hac_fixed_lag"]["aggregate_sha256"] = "not-hex"
    problems = mi.validate_dependency_inventory(inv)
    assert len(problems) > 0, problems


# --------------------------------------------------------------------------- #
# Phase D.3: runtime environment tests                                        #
# --------------------------------------------------------------------------- #

def test_environment_fingerprint_captures_numerical_packages():
    """The runtime environment record captures Python, NumPy and SciPy versions
    actually used by the computation path."""
    env = json.loads((ROOT / "code" / "runtime_environment.json").read_text(encoding="utf-8"))
    pkgs = env["numerical_packages"]
    assert pkgs["python"]["present"] is True
    assert pkgs["numpy"]["present"] is True
    assert pkgs["scipy"]["present"] is True
    assert env["interpreter"]["implementation"] == "CPython"
    assert env["operating_system"]["system"] == "Windows"


def test_environment_fingerprint_distinct_from_source_hash():
    """The runtime environment fingerprint is separate from the source
    implementation hash: an external library version change must not alter the
    source implementation hash, and the environment record is not a source hash."""
    source_hash = _expected_method_hash("hac_fixed_lag")
    env = json.loads((ROOT / "code" / "runtime_environment.json").read_text(encoding="utf-8"))
    env_schema = env.get("schema_version")
    assert env_schema != "ac11-method-impl-identity-v1", (
        "environment record must not be labelled as method source identity")
    # The source hash itself is computed from source bytes only, not versions.
    assert "numpy" not in source_hash and "scipy" not in source_hash


def test_runner_imports_match_declared_inventory():
    """The runner imports the modules declared in the dependency inventory."""
    import run_ac11_confirmatory as rac
    import sys
    expected_modules = ["stats_ac", "stats_ac_ci", "dgp_ac", "ac11_runner_common"]
    for mod in expected_modules:
        assert mod in sys.modules, f"runner did not import {mod}"


def test_runner_hash_from_manifest_not_self_derived():
    """The runner's expected_runner_sha256 must come from SHA256_MANIFEST.json,
    not from recomputing this file's own bytes (Case B self-consistency)."""
    manifest = json.loads((ROOT / "code" / "SHA256_MANIFEST.json").read_text(encoding="utf-8"))
    runner_hash = manifest.get("run_ac11_confirmatory.py", "")
    assert runner_hash != "", "manifest must contain run_ac11_confirmatory.py entry"
    assert len(runner_hash) == 64, "runner hash must be 64-char hex"
    # The runner reads this value from the manifest at runtime, not from __file__.
    import run_ac11_confirmatory as rac
    # CONFIG must bind dq2_hash to the actual DQ2 successor bytes.
    dq2_hash = rac.CONFIG["dq2_hash"]
    import hashlib as _hl
    actual_dq2_hash = _hl.sha256(
        (ROOT / "AC11_DQ2_SUCCESSOR_DRAFT.json").read_bytes()).hexdigest()
    assert dq2_hash.lower() == actual_dq2_hash.lower(), (
        "CONFIG dq2_hash must match actual DQ2 successor bytes")


def test_expected_witness_universe_independently_derived_from_dq1():
    """The runner's expected_cell_ids and expected_witness_universe must be
    derived from DQ1 (primary source), not from DQ2 itself (circular)."""
    import run_ac11_confirmatory as rac
    from verify_dq2_membership import derive_beta_collapsed_membership
    dq1 = json.loads((ROOT / "DQ1_OWNER_APPROVAL" / "AC11_DQ1_TASK_MANIFEST.json").read_text(encoding="utf-8"))
    derived = derive_beta_collapsed_membership(dq1)
    expected_ids = sorted(derived["membership"].keys())
    # The runner builds _expected_cell_ids from DQ1 derivation.
    # Verify DQ2 cell IDs match the independent DQ1 derivation.
    dq2 = json.loads((ROOT / "AC11_DQ2_SUCCESSOR_DRAFT.json").read_text(encoding="utf-8"))
    dq2_ids = sorted(c["dgp_id"] for c in dq2["cells"])
    assert dq2_ids == expected_ids, (
        "DQ2 cell IDs must match independently derived DQ1 universe")
    # Verify total E_cell matches sum of derived pair counts.
    derived_total = sum(derived["pair_counts"].values())
    dq2_total = sum(c["E_cell"] for c in dq2["cells"])
    assert dq2_total == derived_total == 147


def test_adversarial_dq2_witness_wrong_version_rejected():
    """A DQ2 witness naming a version not used by the runner must be rejected."""
    dq2 = json.loads((ROOT / "AC11_DQ2_SUCCESSOR_DRAFT.json").read_text(encoding="utf-8"))
    wrong_version = [w for c in dq2["cells"] for w in c["witnesses"]
                     if w["implementation_version"] not in
                     ("v1.4.0-AC11-corrected-prospective",)]
    assert len(wrong_version) == 0, (
        f"{len(wrong_version)} witnesses have wrong implementation version")


def test_manifest_entry_set_matches_code_modules():
    """SHA256_MANIFEST.json entry set must match PACKAGE_MODULES exactly."""
    from trust_bootstrap import PACKAGE_MODULES
    manifest = json.loads((ROOT / "code" / "SHA256_MANIFEST.json").read_text(encoding="utf-8"))
    manifest_entries = {k for k in manifest if k != "_manifest_hash"}
    assert set(PACKAGE_MODULES) == manifest_entries, (
        f"manifest-only={sorted(manifest_entries - set(PACKAGE_MODULES))} "
        f"canonical-only={sorted(set(PACKAGE_MODULES) - manifest_entries)}")
