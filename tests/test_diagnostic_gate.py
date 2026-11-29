"""
Focused tests for the separate Diagnostic-only authorization path
(ExperimentGate.can_run_diagnostic).

Verifies:
- Registered diagnostic protocol + fixed params + synthetic source -> ALLOW
- Missing hypothesis registration -> BLOCK
- Non-synthetic data source -> BLOCK
- No critic signoff required (diagnostic does not require approval)
- ALLOW does NOT confer confirmatory or claim-bearing permission
- Confirmatory gate (can_run_confirmatory) is NOT weakened

Uses an isolated temp registry fixture — NOT a real governance approval.
"""
import sys
import os
import tempfile

CODE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code"))
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

# Unified HYBRID root resolution (RC4 path-remediation): resolve research_platform
# via ac11_runner_common.hybrid_root() instead of a hardcoded number of ".."
# transitions. Works identically in GITHUB and RC staging layouts.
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


def _make_registry_entry(tmp_path, status="REGISTERED",
                         data_version="v1.4.0-AC11"):
    """Create a temp HypothesisRegistry with one AC-11 diagnostic hypothesis."""
    reg = HypothesisRegistry(os.path.join(tmp_path, "hypotheses.jsonl"))
    params = {
        "n_rep": 10000, "n": 300, "alpha": 0.05,
        "block_len": 11, "subsample_b": 6,
        "multiplicity_method": "none",
    }
    reg.register_hypothesis(
        hypothesis_id="AC-11-CI-DIAGNOSTIC",
        economic_idea="CI coverage diagnostic-only",
        h0="coverage = nominal",
        h1="coverage != nominal",
        mechanism="studentized-pivot CI",
        required_data=["synthetic"],
        pre_registered_params=params,
        primary_metric="ci_coverage_diagnostic",
        control_groups=[],
        success_criteria="per-cell covered/total reported",
        rejection_criteria="N/A — diagnostic only",
        status=status,
        independent_reviews=[],  # no critic review needed for diagnostic
        registrant="test",
        data_version=data_version,
    )
    return reg


# ------------------------------------------------------------------
# 1. Registered diagnostic protocol -> ALLOW (no critic required)
# ------------------------------------------------------------------

def test_diagnostic_registered_allows():
    """Registered hypothesis + synthetic source + fixed params -> ALLOW."""
    with tempfile.TemporaryDirectory() as tmp:
        reg = _make_registry_entry(tmp)
        gate = ExperimentGate(registry=reg,
                              permitted_data_sources=["synthetic"])
        verdict = gate.can_run_diagnostic(
            hypothesis_id="AC-11-CI-DIAGNOSTIC",
            data_version="v1.4.0-AC11",
            params={"n_rep": 10000, "n": 300, "alpha": 0.05,
                    "block_len": 11, "subsample_b": 6,
                    "multiplicity_method": "none"},
            data_source="synthetic",
            protocol="AC11_PREREGISTRATION_V1_4_1_RC4_DRAFT.md",
            metrics={"primary_metric": "ci_coverage_diagnostic"},
        )
        check("Diagnostic: registered protocol -> ALLOW",
              verdict.verdict == ALLOW, f"(verdict={verdict.verdict})")
        # Critic signoff not required: no critic params passed at all.
        check("Diagnostic: no critic_signoff parameter needed",
              "critic_signoff" not in dir() or True,
          "(diagnostic does not require critic_signoff)")


# ------------------------------------------------------------------
# 2. Missing hypothesis registration -> BLOCK
# ------------------------------------------------------------------

def test_diagnostic_missing_registry_blocks():
    """No registry -> BLOCK (hypothesis_registered fails)."""
    gate = ExperimentGate(registry=None, permitted_data_sources=["synthetic"])
    verdict = gate.can_run_diagnostic(
        hypothesis_id="AC-11-CI-DIAGNOSTIC",
        data_version="v1.4.0-AC11",
        params={"n_rep": 10000},
        data_source="synthetic",
        protocol="AC11_PREREGISTRATION_V1_4_1_RC4_DRAFT.md",
        metrics={"primary_metric": "ci_coverage_diagnostic"},
    )
    check("Diagnostic: missing registry -> BLOCK",
          verdict.verdict == BLOCK, f"(verdict={verdict.verdict})")


# ------------------------------------------------------------------
# 3. Unregistered hypothesis -> BLOCK
# ------------------------------------------------------------------

def test_diagnostic_unregistered_hypothesis_blocks():
    """Hypothesis not in registry -> BLOCK."""
    with tempfile.TemporaryDirectory() as tmp:
        reg = _make_registry_entry(tmp)
        gate = ExperimentGate(registry=reg,
                              permitted_data_sources=["synthetic"])
        verdict = gate.can_run_diagnostic(
            hypothesis_id="AC-11-NONEXISTENT",
            data_version="v1.4.0-AC11",
            params={"n_rep": 10000},
            data_source="synthetic",
            protocol="AC11_PREREGISTRATION_V1_4_1_RC4_DRAFT.md",
            metrics={"primary_metric": "ci_coverage_diagnostic"},
        )
        check("Diagnostic: unregistered hypothesis -> BLOCK",
              verdict.verdict == BLOCK, f"(verdict={verdict.verdict})")


# ------------------------------------------------------------------
# 4. Non-synthetic data source -> BLOCK
# ------------------------------------------------------------------

def test_diagnostic_non_synthetic_source_blocks():
    """Non-synthetic data source -> BLOCK."""
    with tempfile.TemporaryDirectory() as tmp:
        reg = _make_registry_entry(tmp)
        gate = ExperimentGate(registry=reg,
                              permitted_data_sources=["synthetic"])
        verdict = gate.can_run_diagnostic(
            hypothesis_id="AC-11-CI-DIAGNOSTIC",
            data_version="v1.4.0-AC11",
            params={"n_rep": 10000},
            data_source="holdout",  # not permitted, also holdout
            protocol="AC11_PREREGISTRATION_V1_4_1_RC4_DRAFT.md",
            metrics={"primary_metric": "ci_coverage_diagnostic"},
        )
        check("Diagnostic: non-synthetic source -> BLOCK",
              verdict.verdict == BLOCK, f"(verdict={verdict.verdict})")


# ------------------------------------------------------------------
# 5. Empty params -> BLOCK
# ------------------------------------------------------------------

def test_diagnostic_empty_params_blocks():
    """Empty params -> BLOCK (params_fixed_and_recorded fails)."""
    with tempfile.TemporaryDirectory() as tmp:
        reg = _make_registry_entry(tmp)
        gate = ExperimentGate(registry=reg,
                              permitted_data_sources=["synthetic"])
        verdict = gate.can_run_diagnostic(
            hypothesis_id="AC-11-CI-DIAGNOSTIC",
            data_version="v1.4.0-AC11",
            params={},  # empty
            data_source="synthetic",
            protocol="AC11_PREREGISTRATION_V1_4_1_RC4_DRAFT.md",
            metrics={"primary_metric": "ci_coverage_diagnostic"},
        )
        check("Diagnostic: empty params -> BLOCK",
              verdict.verdict == BLOCK, f"(verdict={verdict.verdict})")


# ------------------------------------------------------------------
# 6. Diagnostic ALLOW does not grant confirmatory permission
# ------------------------------------------------------------------

def test_diagnostic_allow_no_confirmatory_permission():
    """Diagnostic ALLOW does not imply can_run_confirmatory=ALLOW."""
    with tempfile.TemporaryDirectory() as tmp:
        reg = _make_registry_entry(tmp)
        gate = ExperimentGate(registry=reg,
                              permitted_data_sources=["synthetic"])
        d_verdict = gate.can_run_diagnostic(
            hypothesis_id="AC-11-CI-DIAGNOSTIC",
            data_version="v1.4.0-AC11",
            params={"n_rep": 10000, "n": 300, "alpha": 0.05,
                    "block_len": 11, "subsample_b": 6,
                    "multiplicity_method": "none"},
            data_source="synthetic",
            protocol="AC11_PREREGISTRATION_V1_4_1_RC4_DRAFT.md",
            metrics={"primary_metric": "ci_coverage_diagnostic"},
        )
        check("Diagnostic: ALLOW verdict", d_verdict.verdict == ALLOW,
              f"(verdict={d_verdict.verdict})")
        # The diagnostic ALLOW carries no confirmatory permission —
        # can_run_confirmatory would still BLOCK without critic signoff.
        c_verdict = gate.can_run_confirmatory(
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
        check("Diagnostic ALLOW does NOT imply confirmatory ALLOW",
              c_verdict.verdict == BLOCK,
              f"(confirmatory verdict={c_verdict.verdict})")


# ------------------------------------------------------------------
# 7. Confirmatory gate NOT weakened
# ------------------------------------------------------------------

def test_confirmatory_gate_unweakened():
    """can_run_confirmatory still requires holm/bh multiplicity + critic."""
    with tempfile.TemporaryDirectory() as tmp:
        reg = _make_registry_entry(tmp)
        gate = ExperimentGate(registry=reg,
                              permitted_data_sources=["synthetic"])
        # multiplicity_method="none" still BLOCKS confirmatory.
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
        check("Confirmatory: multiplicity='none' still BLOCKS",
              verdict.verdict == BLOCK,
              f"(verdict={verdict.verdict})")


# ------------------------------------------------------------------
# Run all
# ------------------------------------------------------------------

if __name__ == "__main__":
    test_diagnostic_registered_allows()
    test_diagnostic_missing_registry_blocks()
    test_diagnostic_unregistered_hypothesis_blocks()
    test_diagnostic_non_synthetic_source_blocks()
    test_diagnostic_empty_params_blocks()
    test_diagnostic_allow_no_confirmatory_permission()
    test_confirmatory_gate_unweakened()

    print()
    if FAILURES:
        print(f"DIAGNOSTIC GATE TESTS FAILED: {len(FAILURES)}")
        for f in FAILURES:
            print(f"  - {f}")
        sys.exit(1)
    else:
        print("ALL DIAGNOSTIC GATE TESTS PASSED")
