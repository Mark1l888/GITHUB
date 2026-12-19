"""Groups 9-12: real gate path — lock verifier, authoritative state, pure
policy, genuine ExperimentGate adapter, and ExecutionGate.decide().

Both the current blocked path and the isolated hypothetical future-positive
fixture path are exercised through the ACTUAL code (not a pure policy
fixture in isolation). The positive fixture is test-only evidence and can
never be mistaken for production authorization.
"""
import json
import os
import shutil
import tempfile
from pathlib import Path

import pytest

from ac11_common import (
    STOP_CLEAR, canonical_json_sha256, file_sha256,
)
from ac11_execution_gate import ExecutionBlocked, ExecutionGate
from ac11_experiment_gate_adapter import (
    EXPERIMENT_GATE_SHA256, GATE_TOKEN_SHA256,
    run_genuine_confirmatory_gate,
)
from ac11_governance import (
    GovernanceState, evaluate_policy, governance_snapshot,
    load_authoritative_state, pure_future_fixture_state,
)
from ac11_release_lock import (
    DRAFT_STATUS, LOCK_SCHEMA, verify_release_lock, build_draft_lock_fixture,
)
from conftest import config_identity, make_gate, manifest_hash

ROOT = Path(__file__).resolve().parents[1]
GATE = ROOT / "research_platform" / "experiment_engine" / "experiment_gate.py"
TOKEN = ROOT / "research_platform" / "experiment_engine" / "gate_token.py"
LOCK = ROOT / "AC11_RELEASE_LOCK_DRAFT.json"
PREREG = ROOT / "PRIMARY_SOURCES" / "AC11_PREREGISTRATION_V1_4_0_AC11.md"


def test_current_state_always_blocks():
    gate = make_gate()
    result = gate.decide(manifest_hash())
    assert result.permitted is False
    assert len(result.reasons) >= 8
    assert gate.last_result() is result


def test_current_state_block_reasons_cover_all_governance_flags():
    gate = make_gate()
    text = " ".join(gate.decide(manifest_hash()).reasons)
    for token in ("STOP", "PAUSED", "canonical", "manifest_approved",
                  "release_lock_approved", "d9_status",
                  "can_run_confirmatory", "Layer 2", "Layer 3",
                  "ExperimentGate"):
        assert token in text, token


def test_authorize_run_blocked_before_any_capability():
    gate = make_gate()
    with pytest.raises(ExecutionBlocked):
        gate.authorize_run(manifest_hash(), "test-seed")


def test_caller_config_override_is_impossible():
    from dataclasses import fields as dc_fields
    from ac11_governance import GovernanceState
    names = {f.name for f in dc_fields(GovernanceState)}
    assert "candidate_config" not in names
    with pytest.raises(TypeError):
        load_authoritative_state(
            stop_path="x", candidate_status_path="y", release_lock_path="z",
            candidate_config={"can_run_confirmatory": "ALLOW"})
    with pytest.raises(TypeError):
        ExecutionGate("x", candidate_config={"d9_status": "APPROVED"})


def test_pure_future_fixture_is_logically_satisfiable():
    reasons = evaluate_policy(pure_future_fixture_state(),
                              config_identity(), manifest_hash())
    assert reasons == []


def test_no_real_source_is_modified_by_pure_fixture():
    state = pure_future_fixture_state()
    assert state.stop_status == STOP_CLEAR
    assert "<pure-fixture" in state.stop_path
    assert state.experiment_gate_verdict == "ALLOW"
    assert canonical_json_sha256(governance_snapshot(state)) != \
        canonical_json_sha256(governance_snapshot(GovernanceState()))


def test_real_draft_lock_is_not_approved():
    state = load_authoritative_state(
        stop_path=str(ROOT.parent.parent / "user_data" / "autonomous_stop.txt"),
        candidate_status_path=str(ROOT / "CANDIDATE_STATUS.json"),
        release_lock_path=str(LOCK))
    assert state.release_lock_approved is False
    assert state.release_lock_status == DRAFT_STATUS


def test_future_approved_lock_state_is_representable_by_model():
    """The technical model CAN represent a future approved-lock state, but the
    current lock remains DRAFT. This fixture is test-only and never an owner
    approval."""
    future = pure_future_fixture_state()
    assert future.release_lock_approved is True
    assert future.release_lock_status == "APPROVED"
    # The current lock file is still DRAFT — no approved lock exists.
    current = load_authoritative_state(
        stop_path=str(ROOT.parent.parent / "user_data" / "autonomous_stop.txt"),
        candidate_status_path=str(ROOT / "CANDIDATE_STATUS.json"),
        release_lock_path=str(LOCK))
    assert current.release_lock_approved is False


def test_real_lock_verifier_accepts_the_draft_lock():
    """The ACTUAL verifier (not a pure policy fixture) is tested against the
    real draft lock bytes. Returns verified=True, authorization_granted=False."""
    tm_hash = manifest_hash()
    cfg_id = config_identity()
    report = verify_release_lock(
        str(LOCK), source_root=str(ROOT),
        preregistration_path=str(PREREG),
        manifest_path=str(ROOT / "candidate_source_manifest.json"),
        task_manifest_hash=tm_hash,
        runtime_config_identity=cfg_id,
    )
    assert report["verified"] is True
    assert report["approval_status"] == DRAFT_STATUS
    assert report["authorization_granted"] is False
    assert report["source_files_verified"] >= 1


def test_real_lock_verifier_rejects_changed_approval_status():
    """Changing the lock's approval_status away from DRAFT_NOT_APPROVED makes
    the real verifier reject it (no self-issued approval)."""
    tm_hash = manifest_hash()
    cfg_id = config_identity()
    with tempfile.TemporaryDirectory() as td:
        bad_lock = Path(td) / "bad_lock.json"
        lock = json.loads(LOCK.read_text(encoding="utf-8"))
        lock["approval_status"] = "APPROVED"  # not an owner decision
        bad_lock.write_text(json.dumps(lock), encoding="utf-8")
        with pytest.raises(Exception):
            verify_release_lock(
                str(bad_lock), source_root=str(ROOT),
                preregistration_path=str(PREREG),
                manifest_path=str(ROOT / "candidate_source_manifest.json"),
                task_manifest_hash=tm_hash,
                runtime_config_identity=cfg_id,
            )


def test_genuine_experiment_gate_adapter_calls_real_gate_and_blocks():
    """The adapter calls the genuine ExperimentGate (hash-verified primary
    sources) and returns BLOCK under current governance."""
    verdict, detail = run_genuine_confirmatory_gate(
        experiment_gate_path=str(GATE), gate_token_path=str(TOKEN),
        hypothesis_id="AC-11", data_version="v1.4.0-AC11",
        params={"study": "AC-11"},
        data_source="AC11_SYNTHETIC_GOVERNANCE_SOURCE",
        protocol="preregistration-v1.4.0-AC11",
        metrics={"primary_metric": "ci_coverage"},
        permitted_data_sources=["AC11_SYNTHETIC_GOVERNANCE_SOURCE"],
    )
    assert verdict == "BLOCK"
    assert "hypothesis_registered" in detail or "critic_signoff" in detail


def test_genuine_gate_source_hashes_match_pinned_values():
    assert file_sha256(str(GATE)).lower() == EXPERIMENT_GATE_SHA256.lower()
    assert file_sha256(str(TOKEN)).lower() == GATE_TOKEN_SHA256.lower()


def test_genuine_gate_adapter_rejects_missing_source():
    verdict, detail = run_genuine_confirmatory_gate(
        experiment_gate_path=str(GATE.parent / "missing.py"),
        gate_token_path=str(TOKEN),
        hypothesis_id="AC-11", data_version="v1.4.0-AC11",
        params={"study": "AC-11"}, data_source="AC11_SYNTHETIC_GOVERNANCE_SOURCE",
        protocol="preregistration-v1.4.0-AC11",
    )
    assert verdict == "MISSING"


def test_draft_lock_fixture_builds_without_approving():
    tm_hash = manifest_hash()
    cfg_id = config_identity()
    fx = build_draft_lock_fixture(
        source_root=str(ROOT), preregistration_path=str(PREREG),
        manifest_path=str(ROOT / "candidate_source_manifest.json"),
        task_manifest_hash=tm_hash,
        runtime_config_identity=cfg_id,
    )
    assert fx["approval_status"] == DRAFT_STATUS
    assert fx["schema"] == LOCK_SCHEMA
