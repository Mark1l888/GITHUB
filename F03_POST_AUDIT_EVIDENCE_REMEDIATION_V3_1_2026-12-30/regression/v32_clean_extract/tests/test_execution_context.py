"""
tests/test_execution_context.py — Post-execution result / execution-context
tests for the AC-11 statistical decision path.

These tests exercise the runner's post-execution result authentication
(`authenticate_result_artifacts`) and the Gate's post-execution statistical
decision (`ExperimentGate.decide_statistical_claim`) using synthetic,
non-confirmatory fixtures. No confirmatory Series A/B computation is
performed and no protected seeds or holdouts are accessed.

This module is distinct from tests/v15/test_execution_context.py, which covers
the sealed ExecutionContext authorization capability.
"""

from __future__ import annotations

import hashlib
import json
import os
import tempfile

import pytest

CODE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "code")
GATE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "gate")
if CODE_DIR not in __import__("sys").path:
    __import__("sys").path.insert(0, CODE_DIR)
if GATE_DIR not in __import__("sys").path:
    __import__("sys").path.insert(0, GATE_DIR)  # noqa: E402

import run_ac11_confirmatory as rac  # noqa: E402
from experiment_gate import (  # noqa: E402
    ExperimentGate, DgpCell, ALLOW, BLOCK)


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _artifact(path: str, artifact_id: str, cell_id: str) -> dict:
    return {"path": path, "artifact_id": artifact_id, "cell_id": cell_id}


def _write_artifact(tmp_path, artifact_id, cell_id, payload: dict) -> str:
    path = os.path.join(str(tmp_path), artifact_id)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f)
    return path


def _make_witness(method_name):
    return {
        "witness_id": method_name,
        "method_name": method_name,
        "implementation_version": "v1.4.0-AC11-corrected-prospective",
        "implementation_source_sha256": "0" * 64,
        "eligibility": "eligible",
        "exclusion_rationale": "",
    }


def _make_cell(dgp_id, method_name, component_p_values):
    return DgpCell(
        dgp_id=dgp_id,
        dgp_kind="negative",
        E_cell=1,
        witnesses=[_make_witness(method_name)],
        component_p_values={ExperimentGate._witness_identity_str(dgp_id, _make_witness(method_name)): component_p_values},
    )


# --------------------------------------------------------------------------- #
# authenticate_result_artifacts                                               #
# --------------------------------------------------------------------------- #

def test_authenticate_result_artifacts_valid(tmp_path):
    """Well-formed artifacts matching the expected inventory authenticate OK."""
    path = _write_artifact(tmp_path, "result_A.json", "AC-N1",
                           {"cell_id": "AC-N1", "witnesses": [
                               {"method_name": "m0",
                                "component_p_values": {"series_A_95%": 0.01},
                                "provenance": {"source_hash": "0" * 64,
                                               "task_identity": "0" * 64,
                                               "result_hash": "0" * 64}}]})
    cell = _make_cell("AC-N1", "m0",
                      {"series_A_90%": 0.01, "series_A_95%": 0.01,
                       "series_A_99%": 0.01, "series_B_90%": 0.01,
                       "series_B_95%": 0.01, "series_B_99%": 0.01})
    result = rac.authenticate_result_artifacts(
        [_artifact(path, "result_A.json", "AC-N1")],
        {"result_A.json": _sha(open(path, "rb").read())},
        [cell])
    assert result.get("ok") is True, result


def test_authenticate_result_artifacts_missing_file(tmp_path):
    """A missing artifact file returns a BLOCK decision."""
    cell = _make_cell("AC-N1", "m0",
                      {"series_A_90%": 0.01, "series_A_95%": 0.01,
                       "series_A_99%": 0.01, "series_B_90%": 0.01,
                       "series_B_95%": 0.01, "series_B_99%": 0.01})
    result = rac.authenticate_result_artifacts(
        [_artifact("/nonexistent/result_A.json", "result_A.json", "AC-N1")],
        {"result_A.json": "0" * 64}, [cell])
    assert result.get("ok") is not True
    assert result["decision"] == "BLOCK"
    assert "missing_result_artifact" in result["failures"][0]


def test_authenticate_result_artifacts_tampered_byte(tmp_path):
    """Changing one artifact byte produces a hash mismatch -> BLOCK."""
    path = _write_artifact(tmp_path, "result_A.json", "AC-N1",
                           {"cell_id": "AC-N1", "witnesses": []})
    with open(path, "ab") as f:
        f.write(b"X")  # tamper: append a byte
    cell = _make_cell("AC-N1", "m0",
                      {"series_A_90%": 0.01, "series_A_95%": 0.01,
                       "series_A_99%": 0.01, "series_B_90%": 0.01,
                       "series_B_95%": 0.01, "series_B_99%": 0.01})
    result = rac.authenticate_result_artifacts(
        [_artifact(path, "result_A.json", "AC-N1")],
        {"result_A.json": "0" * 64}, [cell])
    assert result.get("ok") is not True
    assert result["decision"] == "BLOCK"
    assert "result_artifact_mismatch" in result["failures"][0]


def test_authenticate_result_artifacts_extra_artifact(tmp_path):
    """An artifact not in the expected inventory is rejected -> BLOCK."""
    path = _write_artifact(tmp_path, "result_extra.json", "AC-N1",
                           {"cell_id": "AC-N1", "witnesses": []})
    cell = _make_cell("AC-N1", "m0",
                      {"series_A_90%": 0.01, "series_A_95%": 0.01,
                       "series_A_99%": 0.01, "series_B_90%": 0.01,
                       "series_B_95%": 0.01, "series_B_99%": 0.01})
    result = rac.authenticate_result_artifacts(
        [_artifact(path, "result_extra.json", "AC-N1")],
        {"result_other.json": "0" * 64}, [cell])
    assert result.get("ok") is not True
    assert result["decision"] == "BLOCK"
    assert "extra_result_artifact" in result["failures"][0]


def test_authenticate_result_artifacts_empty_inventory_blocked(tmp_path):
    """An empty expected artifact inventory cannot authenticate (F-02)."""
    cell = _make_cell("AC-N1", "m0",
                      {"series_A_90%": 0.01, "series_A_95%": 0.01,
                       "series_A_99%": 0.01, "series_B_90%": 0.01,
                       "series_B_95%": 0.01, "series_B_99%": 0.01})
    result = rac.authenticate_result_artifacts(
        [], {}, [cell])
    assert result.get("ok") is not True
    assert result["decision"] == "BLOCK"


def test_authenticate_result_artifacts_missing_from_inventory(tmp_path):
    """An expected artifact that is absent is rejected -> BLOCK."""
    cell = _make_cell("AC-N1", "m0",
                      {"series_A_90%": 0.01, "series_A_95%": 0.01,
                       "series_A_99%": 0.01, "series_B_90%": 0.01,
                       "series_B_95%": 0.01, "series_B_99%": 0.01})
    result = rac.authenticate_result_artifacts(
        [], {"result_A.json": "0" * 64}, [cell])
    assert result.get("ok") is not True
    assert result["decision"] == "BLOCK"
    assert "missing_result_artifacts" in result["failures"][0]


# --------------------------------------------------------------------------- #
# decide_statistical_claim via synthetic post-execution fixture               #
# --------------------------------------------------------------------------- #

def _decision_trust_anchors():
    return dict(
        expected_dq2_hash="dq2",
        expected_source_manifest_hash="mh",
        expected_runner_sha256="0" * 64,
        expected_protocol_hash="abc",
        expected_protocol_version="AC11_PREREGISTRATION_V1_5_0_DRAFT",
    )


def _make_decision_gate():
    return ExperimentGate(
        expected_cell_ids=["AC-N1"],
        expected_witness_universe={
            "AC-N1": [{
                "method_name": "m0",
                "implementation_version": "v1.4.0-AC11-corrected-prospective",
                "implementation_source_sha256": "0" * 64,
            }]
        },
        expected_result_artifact_hashes={"result_A.json": "a" * 64},
        expected_component_provenance={
            ExperimentGate._witness_identity_str(
                "AC-N1",
                {"method_name": "m0",
                 "implementation_version": "v1.4.0-AC11-corrected-prospective",
                 "implementation_source_sha256": "0" * 64,}): {
                "source_hash": "0" * 64,
                "task_identity": "0" * 64,
                "result_hash": "0" * 64,
            }
        },
        alpha=0.05,
        expected_dgp_cell_count=1,
        **_decision_trust_anchors(),
    )


def test_post_execution_valid_synthetic_fixture_passes(tmp_path):
    """A complete, correctly authenticated synthetic fixture passes the
    real production decision path without confirmatory execution."""
    witness = {"method_name": "m0",
               "implementation_version": "v1.4.0-AC11-corrected-prospective",
               "implementation_source_sha256": "0" * 64,
               "component_p_values": {
                   "series_A_90%": 0.01, "series_A_95%": 0.01,
                   "series_A_99%": 0.01, "series_B_90%": 0.01,
                   "series_B_95%": 0.01, "series_B_99%": 0.01},
               "provenance": {"source_hash": "0" * 64,
                              "task_identity": "0" * 64,
                              "result_hash": "0" * 64}}
    path = _write_artifact(tmp_path, "result_A.json", "AC-N1",
                           {"cell_id": "AC-N1", "witnesses": [witness]})
    cell = _make_cell("AC-N1", "m0",
                      {"series_A_90%": 0.01, "series_A_95%": 0.01,
                       "series_A_99%": 0.01, "series_B_90%": 0.01,
                       "series_B_95%": 0.01, "series_B_99%": 0.01})
    gate = _make_decision_gate()
    auth = rac.authenticate_result_artifacts(
        [_artifact(path, "result_A.json", "AC-N1")],
        {"result_A.json": _sha(open(path, "rb").read())},
        [cell])
    assert auth.get("ok") is True, auth
    decision = gate.decide_statistical_claim(
        dgp_cells=auth["dgp_cells"], alpha=0.05,
        dq2_hash="dq2", source_manifest_hash="mh",
        runner_identity="run_ac11_confirmatory.py",
        runner_sha256="0" * 64,
        protocol_hash="abc",
        protocol_version="AC11_PREREGISTRATION_V1_5_0_DRAFT",
        result_artifacts_authenticated=True,
        result_artifact_hashes={"result_A.json": "a" * 64},
        component_result_provenance=auth["component_result_provenance"],
    )
    assert decision["passes"] is True
    assert decision["decision"] == "ALLOW"
    assert decision["p_global"] <= 0.05


def test_post_execution_missing_artifact_blocks():
    """Missing result artifact -> BLOCK, never ALLOW."""
    cell = _make_cell("AC-N1", "m0",
                      {"series_A_90%": 0.01, "series_A_95%": 0.01,
                       "series_A_99%": 0.01, "series_B_90%": 0.01,
                       "series_B_95%": 0.01, "series_B_99%": 0.01})
    gate = _make_decision_gate()
    decision = gate.decide_statistical_claim(
        dgp_cells=[cell], alpha=0.05,
        dq2_hash="dq2", source_manifest_hash="mh",
        runner_identity="run_ac11_confirmatory.py",
        runner_sha256="0" * 64,
        protocol_hash="abc",
        protocol_version="AC11_PREREGISTRATION_V1_5_0_DRAFT",
        result_artifacts_authenticated=False,
        result_artifact_hashes={},
        component_result_provenance={},
    )
    assert decision["passes"] is False
    assert decision["decision"] == "BLOCK"
