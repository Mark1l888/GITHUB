"""
Stage 8.1 — B1 contradiction verification.

These tests establish the REAL technical status of B1 (coherent execution gate
with a real positive path). They demonstrate that:

1. verify_release_lock() rejects APPROVED status — requires DRAFT_NOT_APPROVED.
2. No real STOP file content maps to STOP_CLEAR — every file-derived status blocks.
3. The ExperimentGate adapter hard-codes None for registry/holdout/critic → genuine gate BLOCKs.
4. There is NO coherent real code path from an owner-approved release lock
   through parser → verifier → ExperimentGate adapter → policy → gate to ALLOW.
5. The only satisfiable path is pure_future_fixture_state(), which bypasses
   all real file reading and the real verifier — it is test-only evidence,
   not production authorization.

Current governance remains BLOCKED. No owner input is synthesized.
"""

import json
import os
import tempfile
from pathlib import Path

import pytest

from ac11_common import (
    STOP_ACTIVE, STOP_CLEAR, STOP_MISSING, STOP_UNREADABLE, STOP_EMPTY,
    STOP_ABSENT_CONTENT, STOP_UNKNOWN, interpret_stop_content,
    interpret_stop_file, stop_status_blocks,
)
from ac11_governance import (
    GovernanceState, evaluate_policy, load_authoritative_state,
    pure_future_fixture_state,
)
from ac11_release_lock import (
    DRAFT_STATUS, verify_release_lock,
)
from ac11_experiment_gate_adapter import run_genuine_confirmatory_gate
from ac11_execution_gate import ExecutionGate

from conftest import ROOT, config_identity, manifest_hash, make_gate

LOCK = ROOT / "AC11_RELEASE_LOCK_DRAFT.json"
PREREG = ROOT / "PRIMARY_SOURCES" / "AC11_PREREGISTRATION_V1_4_0_AC11.md"
MANIFEST = ROOT / "candidate_source_manifest.json"
CANDIDATE_STATUS = ROOT / "CANDIDATE_STATUS.json"
STOP_FILE = ROOT.parent.parent / "user_data" / "autonomous_stop.txt"
GATE = ROOT / "research_platform" / "experiment_engine" / "experiment_gate.py"
TOKEN = ROOT / "research_platform" / "experiment_engine" / "gate_token.py"


# ---------------------------------------------------------------------------
# 1. Release-lock verifier: rejects APPROVED, requires DRAFT_NOT_APPROVED
# ---------------------------------------------------------------------------

def test_verifier_requires_draft_not_approved_rejects_approved():
    """The REAL verifier rejects APPROVED approval_status. No owner-approved
    lock can pass verify_release_lock() as the code currently stands."""
    tm_hash = manifest_hash()
    cfg_id = config_identity()
    with tempfile.TemporaryDirectory() as td:
        bad_lock = Path(td) / "approved_lock.json"
        lock = json.loads(LOCK.read_text(encoding="utf-8"))
        lock["approval_status"] = "APPROVED"  # simulate owner approval
        bad_lock.write_text(json.dumps(lock), encoding="utf-8")
        with pytest.raises(Exception) as excinfo:
            verify_release_lock(
                str(bad_lock), source_root=str(ROOT),
                preregistration_path=str(PREREG),
                manifest_path=str(MANIFEST),
                task_manifest_hash=tm_hash,
                runtime_config_identity=cfg_id,
            )
        msg = str(excinfo.value)
        assert "DRAFT_NOT_APPROVED" in msg or "expected" in msg


def test_verifier_accepts_draft_lock_but_no_authorization():
    """The real verifier accepts the DRAFT lock but explicitly returns
    authorization_granted=False — technically valid draft, not approval."""
    tm_hash = manifest_hash()
    cfg_id = config_identity()
    report = verify_release_lock(
        str(LOCK), source_root=str(ROOT),
        preregistration_path=str(PREREG),
        manifest_path=str(MANIFEST),
        task_manifest_hash=tm_hash,
        runtime_config_identity=cfg_id,
    )
    assert report["verified"] is True
    assert report["approval_status"] == DRAFT_STATUS
    assert report["authorization_granted"] is False


def test_verifier_rejects_missing_malformed_incomplete_approval_evidence():
    """Missing, malformed, or incomplete lock evidence must block."""
    tm_hash = manifest_hash()
    cfg_id = config_identity()
    with tempfile.TemporaryDirectory() as td:
        # Missing file
        with pytest.raises(Exception):
            verify_release_lock(
                str(Path(td) / "does_not_exist.json"), source_root=str(ROOT),
                preregistration_path=str(PREREG),
                manifest_path=str(MANIFEST),
                task_manifest_hash=tm_hash,
                runtime_config_identity=cfg_id,
            )
        # Malformed JSON
        bad = Path(td) / "malformed.json"
        bad.write_text("{not json", encoding="utf-8")
        with pytest.raises(Exception):
            verify_release_lock(
                str(bad), source_root=str(ROOT),
                preregistration_path=str(PREREG),
                manifest_path=str(MANIFEST),
                task_manifest_hash=tm_hash,
                runtime_config_identity=cfg_id,
            )
        # Missing mandatory field
        incomplete = Path(td) / "incomplete.json"
        incomplete.write_text(json.dumps({"schema": "x"}), encoding="utf-8")
        with pytest.raises(Exception):
            verify_release_lock(
                str(incomplete), source_root=str(ROOT),
                preregistration_path=str(PREREG),
                manifest_path=str(MANIFEST),
                task_manifest_hash=tm_hash,
                runtime_config_identity=cfg_id,
            )


# ---------------------------------------------------------------------------
# 2. STOP interpreter: no real file content maps to STOP_CLEAR
# ---------------------------------------------------------------------------

def test_no_real_file_content_maps_to_stop_clear():
    """interpret_stop_content() never returns STOP_CLEAR for any real file
    content. Every file-derived status blocks."""
    for content in ("STOP", "CLEAR", "clear", "APPROVED", "GO", "YES", "",
                     "ABSENT", "RESUME", "anything", "  STOP\n"):
        status = interpret_stop_content(content, file_exists=True)
        assert status != STOP_CLEAR, f"content {content!r} mapped to STOP_CLEAR"
        assert stop_status_blocks(status) is True


def test_stop_missing_blocks():
    assert interpret_stop_content(None, file_exists=False) == STOP_MISSING
    assert stop_status_blocks(STOP_MISSING) is True


def test_stop_unreadable_blocks():
    assert interpret_stop_content(None, file_exists=True) == STOP_UNREADABLE
    assert stop_status_blocks(STOP_UNREADABLE) is True


def test_stop_empty_blocks():
    assert interpret_stop_content("", file_exists=True) == STOP_EMPTY
    assert stop_status_blocks(STOP_EMPTY) is True


def test_stop_unknown_blocks():
    assert interpret_stop_content("RESUME", file_exists=True) == STOP_UNKNOWN
    assert stop_status_blocks(STOP_UNKNOWN) is True


def test_stop_active_blocks_real_file():
    status = interpret_stop_file(str(STOP_FILE))
    assert status == STOP_ACTIVE
    assert stop_status_blocks(status) is True


def test_stop_clear_fixture_only():
    """STOP_CLEAR exists only as a pure in-memory fixture value. No real
    file interpretation can produce it."""
    state = pure_future_fixture_state()
    assert state.stop_status == STOP_CLEAR
    assert state.stop_path == "<pure-fixture-no-file>"
    # The same value can never come from interpret_stop_file on a real file.
    assert interpret_stop_file(str(STOP_FILE)) != STOP_CLEAR


# ---------------------------------------------------------------------------
# 3. ExperimentGate adapter: hard-codes None for required evidence
# ---------------------------------------------------------------------------

def test_adapter_passes_none_for_registry_holdout_critic():
    """The adapter calls the genuine gate with registry=None,
    holdout_guard=None, critic_signoff=None, critic_id=None. These are
    required evidence fields; None means the evidence is missing and the
    genuine gate must BLOCK. The adapter does NOT fabricate a positive
    result, but it also cannot produce ALLOW with test-only inputs because
    it never accepts registry/holdout/critic as parameters."""
    import inspect
    sig = inspect.signature(run_genuine_confirmatory_gate)
    params = list(sig.parameters.keys())
    for forbidden in ("registry", "holdout_guard", "critic_signoff", "critic_id"):
        assert forbidden not in params, (
            f"adapter accepts {forbidden} — could be used to fabricate evidence"
        )


def test_genuine_adapter_blocks_with_none_evidence():
    """Under current governance (None registry/holdout/critic), the genuine
    ExperimentGate adapter returns BLOCK, never ALLOW."""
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


def test_adapter_distinguishes_missing_malformed_hash_mismatch():
    """Missing source → MISSING; hash mismatch → ERROR; unknown verdict → ERROR."""
    # Missing experiment gate
    verdict, detail = run_genuine_confirmatory_gate(
        experiment_gate_path=str(ROOT / "missing.py"),
        gate_token_path=str(TOKEN),
        hypothesis_id="AC-11", data_version="v1.4.0-AC11",
        params={"study": "AC-11"}, data_source="x",
        protocol="p", metrics={"m": 1},
    )
    assert verdict == "MISSING"

    # Hash mismatch (tampered copy)
    with tempfile.TemporaryDirectory() as td:
        tampered = Path(td) / "tampered_gate.py"
        tampered.write_text("# tampered\n", encoding="utf-8")
        verdict, detail = run_genuine_confirmatory_gate(
            experiment_gate_path=str(tampered),
            gate_token_path=str(TOKEN),
            hypothesis_id="AC-11", data_version="v1.4.0-AC11",
            params={"study": "AC-11"}, data_source="x",
            protocol="p", metrics={"m": 1},
        )
        assert verdict == "ERROR"
        assert "hash mismatch" in detail


# ---------------------------------------------------------------------------
# 4. No coherent real path: parser → verifier → adapter → policy → gate → ALLOW
# ---------------------------------------------------------------------------

def test_no_real_path_from_approved_lock_to_policy_allow():
    """Demonstrates the B1 contradiction: even if the owner sets
    CANDIDATE_STATUS.json release_lock_approved=True, the real verifier
    still requires the lock file's approval_status == DRAFT_NOT_APPROVED,
    and STOP always blocks (no real file → STOP_CLEAR). There is no coherent
    real code path from an owner-approved release lock to policy ALLOW."""
    gate = make_gate()
    result = gate.decide(manifest_hash())
    assert result.permitted is False
    reasons_text = " ".join(result.reasons)
    # STOP blocks (real file contains STOP)
    assert "STOP blocks" in reasons_text
    # release_lock_approved is not True (candidate status file)
    assert "release_lock_approved" in reasons_text
    # ExperimentGate verdict is not ALLOW
    assert "ExperimentGate" in reasons_text


def test_authorize_run_blocked_before_any_capability():
    """authorize_run() raises ExecutionBlocked under current governance —
    no capability can be issued through the real broker path."""
    gate = make_gate()
    with pytest.raises(Exception):
        gate.authorize_run(manifest_hash(), "test-seed")


def test_pure_fixture_satisfiable_but_not_reachable_from_real_sources():
    """pure_future_fixture_state() is logically satisfiable (empty block
    reasons) but is NOT reachable from real sources: load_authoritative_state
    reads real files only and accepts no caller override."""
    reasons = evaluate_policy(pure_future_fixture_state(),
                              config_identity(), manifest_hash())
    assert reasons == []  # satisfiable in isolation

    # But loading from real sources always blocks:
    state = load_authoritative_state(
        stop_path=str(STOP_FILE),
        candidate_status_path=str(CANDIDATE_STATUS),
        release_lock_path=str(LOCK),
    )
    reasons_real = evaluate_policy(state, config_identity(), manifest_hash())
    assert len(reasons_real) > 0  # real sources block


def test_load_authoritative_state_accepts_no_caller_override():
    """Caller-supplied governance values cannot enter the decision path."""
    from dataclasses import fields as dc_fields
    names = {f.name for f in dc_fields(GovernanceState)}
    assert "candidate_config" not in names
    with pytest.raises(TypeError):
        load_authoritative_state(
            stop_path="x", candidate_status_path="y", release_lock_path="z",
            candidate_config={"can_run_confirmatory": "ALLOW"})


# ---------------------------------------------------------------------------
# 5. B1 conclusion: technically blocked, owner/primary-source input required
# ---------------------------------------------------------------------------

def test_b1_not_technically_remediated_without_owner_input():
    """B1 may NOT be called technically remediated because:
    - The verifier rejects APPROVED (no coherent approved-lock path).
    - STOP_CLEAR cannot be produced by any real file.
    - The adapter hard-codes None for registry/holdout/critic.
    - The current candidate continues to block.
    Owner-controlled primary-source input (approved lock schema accepted by
    the verifier, STOP clearance, ExperimentGate evidence) is required."""
    # The verifier rejects APPROVED:
    tm_hash = manifest_hash()
    cfg_id = config_identity()
    with tempfile.TemporaryDirectory() as td:
        approved_lock = Path(td) / "approved.json"
        lock = json.loads(LOCK.read_text(encoding="utf-8"))
        lock["approval_status"] = "APPROVED"
        approved_lock.write_text(json.dumps(lock), encoding="utf-8")
        with pytest.raises(Exception):
            verify_release_lock(
                str(approved_lock), source_root=str(ROOT),
                preregistration_path=str(PREREG),
                manifest_path=str(MANIFEST),
                task_manifest_hash=tm_hash,
                runtime_config_identity=cfg_id,
            )
    # STOP always blocks from real files:
    assert interpret_stop_file(str(STOP_FILE)) == STOP_ACTIVE
    # The adapter cannot produce ALLOW with test-only inputs:
    verdict, _ = run_genuine_confirmatory_gate(
        experiment_gate_path=str(GATE), gate_token_path=str(TOKEN),
        hypothesis_id="AC-11", data_version="v1.4.0-AC11",
        params={"study": "AC-11"}, data_source="x",
        protocol="p", metrics={"m": 1},
    )
    assert verdict == "BLOCK"
    # Current gate blocks:
    gate = make_gate()
    assert gate.decide(manifest_hash()).permitted is False
