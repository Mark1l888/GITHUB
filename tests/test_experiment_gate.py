"""
Tests for Experiment Gate integration (v1.4.1-rc1).

Verifies fail-closed gate behavior:
  1. Missing Registry -> BLOCK
  2. Missing synthetic authorization (data source not permitted) -> BLOCK
  3. Missing critic approval -> BLOCK
  4. Wrong critic ID -> BLOCK
  5. Wrong protocol version -> BLOCK
  6. Positive test: fully aligned isolated test registry fixture -> ALLOW
     (this fixture is NOT a real governance approval — test only)

The positive fixture uses an in-memory temp registry and is NOT a substitute
for independent critic signoff in a real confirmatory run.
"""
import sys
import os
import json
import tempfile

CODE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code"))
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

# Unified HYBRID root resolution (RC4 path-remediation).
import ac11_runner_common  # noqa: E402
HYBRID_ROOT = ac11_runner_common.hybrid_root()
GATE_DIR = os.path.dirname(ac11_runner_common.gate_path())
REGISTRY_DIR = os.path.dirname(ac11_runner_common.registry_path())
if GATE_DIR not in sys.path:
    sys.path.insert(0, GATE_DIR)
if REGISTRY_DIR not in sys.path:
    sys.path.insert(0, REGISTRY_DIR)

from experiment_gate import ExperimentGate, ALLOW, BLOCK  # noqa: E402
from hypothesis_registry import HypothesisRegistry  # noqa: E402

FAILURES = []


def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {name} {detail}")
    if not condition:
        FAILURES.append(name)


# ------------------------------------------------------------------
# Build a test hypothesis registry entry
# ------------------------------------------------------------------
def _make_registry_entry(tmp_path, approved=False, critic_id="critic-001",
                         status="REGISTERED", data_version="v1.4.0-AC11"):
    """Create a temp HypothesisRegistry with one AC-11 hypothesis entry."""
    reg = HypothesisRegistry(os.path.join(tmp_path, "hypotheses.jsonl"))
    params = {
        "n_rep": 10000, "n": 300, "alpha": 0.05,
        "block_len": 11, "subsample_b": 6,
        "multiplicity_method": "none",
    }
    reviews = []
    if approved:
        reviews = [{
            "critic_id": critic_id,
            "verdict": "APPROVED",
            "comment": "Test fixture — not a real governance approval.",
            "at": "2026-11-29T00:00:00+00:00",
        }]
    reg.register_hypothesis(
        hypothesis_id="AC-11-CI-COVERAGE",
        economic_idea="CI coverage validation",
        h0="beta1 = 0",
        h1="beta1 != 0",
        mechanism="bootstrap-t CI",
        required_data=["synthetic"],
        pre_registered_params=params,
        primary_metric="ci_coverage",
        control_groups=[],
        success_criteria="coverage within MC CI band",
        rejection_criteria="coverage outside MC CI band",
        status=status,
        independent_reviews=reviews,
        registrant="test",
        data_version=data_version,
    )
    return reg


# ------------------------------------------------------------------
# 1. Missing Registry -> BLOCK
# ------------------------------------------------------------------
def test_missing_registry_blocked():
    """Gate with no registry -> BLOCK (hypothesis_registered fails)."""
    gate = ExperimentGate(registry=None, permitted_data_sources=["synthetic"])
    verdict = gate.can_run_confirmatory(
        hypothesis_id="AC-11-CI-COVERAGE",
        data_version="v1.4.0-AC11",
        params={"n_rep": 10000, "n": 300, "alpha": 0.05,
                "block_len": 11, "subsample_b": 6,
                "multiplicity_method": "none"},
        data_source="synthetic",
        protocol="AC11_PREREGISTRATION_V1_4_0_AC11.md",
        metrics={"primary_metric": "ci_coverage"},
        critic_signoff="APPROVED",
        critic_id="critic-001",
    )
    check("1. Missing Registry -> BLOCK",
          verdict.verdict == BLOCK,
          f"(verdict={verdict.verdict}, checks={verdict.checks.get('hypothesis_registered', ('?',''))})")


# ------------------------------------------------------------------
# 2. Missing synthetic authorization -> BLOCK
# ------------------------------------------------------------------
def test_missing_synthetic_authorization_blocked():
    """data_source 'synthetic' not in permitted_data_sources -> BLOCK."""
    with tempfile.TemporaryDirectory() as tmp:
        reg = _make_registry_entry(tmp, approved=True)
        gate = ExperimentGate(registry=reg,
                              permitted_data_sources=[])  # synthetic NOT permitted
        verdict = gate.can_run_confirmatory(
            hypothesis_id="AC-11-CI-COVERAGE",
            data_version="v1.4.0-AC11",
            params={"n_rep": 10000, "n": 300, "alpha": 0.05,
                    "block_len": 11, "subsample_b": 6,
                    "multiplicity_method": "none"},
            data_source="synthetic",
            protocol="AC11_PREREGISTRATION_V1_4_0_AC11.md",
            metrics={"primary_metric": "ci_coverage"},
            critic_signoff="APPROVED",
            critic_id="critic-001",
        )
        check("2. Missing synthetic authorization -> BLOCK",
              verdict.verdict == BLOCK,
              f"(verdict={verdict.verdict})")


# ------------------------------------------------------------------
# 3. Missing critic approval -> BLOCK
# ------------------------------------------------------------------
def test_missing_critic_approval_blocked():
    """critic_signoff=None -> BLOCK (critic_signoff_approved fails)."""
    with tempfile.TemporaryDirectory() as tmp:
        reg = _make_registry_entry(tmp, approved=False)
        gate = ExperimentGate(registry=reg,
                              permitted_data_sources=["synthetic"])
        verdict = gate.can_run_confirmatory(
            hypothesis_id="AC-11-CI-COVERAGE",
            data_version="v1.4.0-AC11",
            params={"n_rep": 10000, "n": 300, "alpha": 0.05,
                    "block_len": 11, "subsample_b": 6,
                    "multiplicity_method": "none"},
            data_source="synthetic",
            protocol="AC11_PREREGISTRATION_V1_4_0_AC11.md",
            metrics={"primary_metric": "ci_coverage"},
            critic_signoff=None,
            critic_id=None,
        )
        check("3. Missing critic approval -> BLOCK",
              verdict.verdict == BLOCK,
              f"(verdict={verdict.verdict})")


# ------------------------------------------------------------------
# 4. Wrong critic ID -> BLOCK
# ------------------------------------------------------------------
def test_wrong_critic_id_blocked():
    """critic_id doesn't match any approved review -> BLOCK."""
    with tempfile.TemporaryDirectory() as tmp:
        reg = _make_registry_entry(tmp, approved=True, critic_id="critic-001")
        gate = ExperimentGate(registry=reg,
                              permitted_data_sources=["synthetic"])
        verdict = gate.can_run_confirmatory(
            hypothesis_id="AC-11-CI-COVERAGE",
            data_version="v1.4.0-AC11",
            params={"n_rep": 10000, "n": 300, "alpha": 0.05,
                    "block_len": 11, "subsample_b": 6,
                    "multiplicity_method": "none"},
            data_source="synthetic",
            protocol="AC11_PREREGISTRATION_V1_4_0_AC11.md",
            metrics={"primary_metric": "ci_coverage"},
            critic_signoff="APPROVED",
            critic_id="wrong-critic-999",  # doesn't match registry review
        )
        check("4. Wrong critic ID -> BLOCK",
              verdict.verdict == BLOCK,
              f"(verdict={verdict.verdict})")


# ------------------------------------------------------------------
# 5. Wrong protocol version -> BLOCK
# ------------------------------------------------------------------
def test_wrong_protocol_version_blocked():
    """data_version mismatch -> BLOCK (data_version_fixed_and_matched fails)."""
    with tempfile.TemporaryDirectory() as tmp:
        reg = _make_registry_entry(tmp, approved=True,
                                   data_version="v1.3.0-AC11")  # registry says v1.3.0
        gate = ExperimentGate(registry=reg,
                              permitted_data_sources=["synthetic"])
        verdict = gate.can_run_confirmatory(
            hypothesis_id="AC-11-CI-COVERAGE",
            data_version="v1.4.0-AC11",  # runner says v1.4.0 — MISMATCH
            params={"n_rep": 10000, "n": 300, "alpha": 0.05,
                    "block_len": 11, "subsample_b": 6,
                    "multiplicity_method": "none"},
            data_source="synthetic",
            protocol="AC11_PREREGISTRATION_V1_4_0_AC11.md",
            metrics={"primary_metric": "ci_coverage"},
            critic_signoff="APPROVED",
            critic_id="critic-001",
        )
        check("5. Wrong protocol version -> BLOCK",
              verdict.verdict == BLOCK,
              f"(verdict={verdict.verdict})")


# ------------------------------------------------------------------
# 6. Positive test: fully aligned isolated test fixture -> ALLOW
# ------------------------------------------------------------------
def test_fully_aligned_fixture_allow():
    """All checks pass with aligned fixture -> ALLOW.
    
    NOTE: This is an ISOLATED TEST FIXTURE only. It is NOT a real governance
    approval and does NOT constitute independent critic signoff for confirmatory
    execution.
    """
    with tempfile.TemporaryDirectory() as tmp:
        reg = _make_registry_entry(tmp, approved=True,
                                   critic_id="critic-001",
                                   data_version="v1.4.0-AC11")
        gate = ExperimentGate(registry=reg,
                              permitted_data_sources=["synthetic"])
        # Params must EXACTLY match pre_registered_params in the registry.
        registry_params = {"n_rep": 10000, "n": 300, "alpha": 0.05,
                           "block_len": 11, "subsample_b": 6,
                           "multiplicity_method": "none"}
        verdict = gate.can_run_confirmatory(
            hypothesis_id="AC-11-CI-COVERAGE",
            data_version="v1.4.0-AC11",
            params=registry_params,
            data_source="synthetic",
            protocol="AC11_PREREGISTRATION_V1_4_0_AC11.md",
            metrics={"primary_metric": "ci_coverage"},
            critic_signoff="APPROVED",
            critic_id="critic-001",
            n_eff=10000.0,
            mde=0.10,
            expected_power=0.80,
            hypothesis_family_id="AC-11-CI-FAMILY",
            family_size_m=12,
        )
        check("6. Fully aligned fixture -> ALLOW (test fixture only)",
              verdict.verdict == ALLOW,
              f"(verdict={verdict.verdict}, reason={verdict.reason})")


# ------------------------------------------------------------------
# 7. Critic signoff APPROVED but no critic_id -> BLOCK
# ------------------------------------------------------------------
def test_critic_approved_no_id_blocked():
    """critic_signoff='APPROVED' but critic_id=None -> BLOCK."""
    with tempfile.TemporaryDirectory() as tmp:
        reg = _make_registry_entry(tmp, approved=True, critic_id="critic-001")
        gate = ExperimentGate(registry=reg,
                              permitted_data_sources=["synthetic"])
        verdict = gate.can_run_confirmatory(
            hypothesis_id="AC-11-CI-COVERAGE",
            data_version="v1.4.0-AC11",
            params={"n_rep": 10000, "n": 300, "alpha": 0.05,
                    "block_len": 11, "subsample_b": 6,
                    "multiplicity_method": "none"},
            data_source="synthetic",
            protocol="AC11_PREREGISTRATION_V1_4_0_AC11.md",
            metrics={"primary_metric": "ci_coverage"},
            critic_signoff="APPROVED",
            critic_id=None,  # missing critic_id
        )
        check("7. APPROVED but no critic_id -> BLOCK",
              verdict.verdict == BLOCK,
              f"(verdict={verdict.verdict})")


if __name__ == "__main__":
    test_missing_registry_blocked()
    test_missing_synthetic_authorization_blocked()
    test_missing_critic_approval_blocked()
    test_wrong_critic_id_blocked()
    test_wrong_protocol_version_blocked()
    test_critic_approved_no_id_blocked()
    test_fully_aligned_fixture_allow()

    print()
    if FAILURES:
        print(f"EXPERIMENT GATE TESTS FAILED: {FAILURES}")
        sys.exit(1)
    else:
        print("ALL EXPERIMENT GATE TESTS PASSED")
        sys.exit(0)
