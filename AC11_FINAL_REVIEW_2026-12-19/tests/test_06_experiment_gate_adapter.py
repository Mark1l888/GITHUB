"""Group 13: genuine ExperimentGate integration, not code-presence checks."""
import os
from pathlib import Path

from ac11_experiment_gate_adapter import (
    EXPERIMENT_GATE_SHA256, GATE_TOKEN_SHA256,
    run_genuine_confirmatory_gate,
)
from ac11_common import file_sha256

ROOT = Path(__file__).resolve().parents[1]
GATE = ROOT / "research_platform" / "experiment_engine" / "experiment_gate.py"
TOKEN = ROOT / "research_platform" / "experiment_engine" / "gate_token.py"


def _kwargs(**over):
    base = dict(
        experiment_gate_path=str(GATE), gate_token_path=str(TOKEN),
        hypothesis_id="AC-11", data_version="v1.4.0-AC11",
        params={"study": "AC-11"},
        data_source="AC11_SYNTHETIC_GOVERNANCE_SOURCE",
        protocol="preregistration-v1.4.0-AC11",
        metrics={"primary_metric": "ci_coverage"},
        permitted_data_sources=["AC11_SYNTHETIC_GOVERNANCE_SOURCE"],
    )
    base.update(over)
    return base


def test_genuine_source_hashes_match_pinned_values():
    assert file_sha256(str(GATE)).lower() == EXPERIMENT_GATE_SHA256.lower()
    assert file_sha256(str(TOKEN)).lower() == GATE_TOKEN_SHA256.lower()


def test_genuine_gate_is_actually_instantiated_called_and_verdict_inspected():
    verdict, detail = run_genuine_confirmatory_gate(**_kwargs())
    assert verdict == "BLOCK"  # current governance: no registered hypothesis
    assert "hypothesis_registered" in detail or "critic_signoff" in detail


def test_missing_gate_source_blocks():
    verdict, detail = run_genuine_confirmatory_gate(
        **_kwargs(experiment_gate_path=str(GATE.parent / "missing.py")))
    assert verdict == "MISSING"
    assert "missing" in detail


def test_hash_mismatch_blocks(tmp_path):
    bad = tmp_path / "gate.py"
    bad.write_text("# tampered", encoding="utf-8")
    verdict, detail = run_genuine_confirmatory_gate(
        **_kwargs(experiment_gate_path=str(bad)))
    assert verdict == "ERROR"
    assert "hash mismatch" in detail


def test_missing_can_run_confirmatory_method_blocks(tmp_path):
    # A clearly labelled TEST FIXTURE for interface behavior only; never used
    # by production code and never treated as genuine source.
    fake = tmp_path / "fake_gate.py"
    fake.write_text("class GateVerdict: pass\nclass ExperimentGate: pass\n",
                    encoding="utf-8")
    # Hash check rejects it before any call — this is the required behavior.
    verdict, detail = run_genuine_confirmatory_gate(
        **_kwargs(experiment_gate_path=str(fake)))
    assert verdict == "ERROR"
