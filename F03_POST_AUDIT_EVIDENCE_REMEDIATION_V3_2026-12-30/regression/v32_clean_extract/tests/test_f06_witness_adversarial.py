"""
tests/test_f06_witness_adversarial.py — F-06 / T-D adversarial witness-universe
tests.

Reproduces the supplied f06.py attack patterns against the exact v6
implementation:

  * fabricated 147-witness universe
  * redistributed roster
  * renamed cells
  * direct constructor (policy object) — authorization via the production Gate
    factory must still reject it
  * subclass bypass of __post_init__ validation
  * direct production Gate factory call with a fabricated policy
  * generic one-cell ExperimentGate (no AC11ClaimPolicy) cannot authorize AC-11
  * retained-reference mutation after construction
  * altered implementation hashes
  * correct aggregate counts with incorrect per-cell witnesses

Every attempted unauthorized AC-11 policy is rejected before it can authorize a
claim. The production Gate factory independently re-derives the expected
witness universe from the authoritative DQ1 source and requires an exact match.
Construction may reject invalid counts/format; the factory rejects any policy
that cannot be independently re-derived from DQ1.
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "code"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gate"))

from experiment_gate import (  # noqa: E402
    AC11ClaimPolicy,
    ExperimentGate,
    GateError,
    derive_expected_ac11_witness_universe,
    build_ac11_production_gate,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
DQ1_PATH = REPO_ROOT / "DQ1_OWNER_APPROVAL" / "AC11_DQ1_TASK_MANIFEST.json"
IMPL_VERSION = "v1.4.0-AC11-corrected-prospective"


def _expected_universe():
    return derive_expected_ac11_witness_universe(DQ1_PATH, IMPL_VERSION)


def _attempt_authorize(policy):
    """Build the production Gate from the policy; must raise GateError for any
    unauthorized policy (construction or factory validation)."""
    return build_ac11_production_gate(
        registry=None,
        ac11_policy=policy,
        dq1_path=DQ1_PATH,
        expected_protocol_hash="x" * 64,
        expected_dq2_hash="x" * 64,
        expected_runner_sha256="x" * 64,
        expected_protocol_version="v1.4.0-AC11",
    )


# --------------------------------------------------------------------------- #
# Positive: the authorized DQ1-derived universe is accepted by the factory.   #
# --------------------------------------------------------------------------- #
def test_authorized_dq1_universe_accepted_by_factory():
    expected = _expected_universe()
    policy = AC11ClaimPolicy.from_ac11_dq2_universe(sorted(expected), expected)
    gate = _attempt_authorize(policy)
    assert gate is not None
    assert gate.ac11_policy is policy


# --------------------------------------------------------------------------- #
# F-06: fabricated 147-witness universe (correct counts, wrong roster)        #
# --------------------------------------------------------------------------- #
def test_fabricated_roster_rejected_by_factory():
    """Correct aggregate counts but a fabricated per-cell roster must be
    rejected by the factory's independent DQ1 re-derivation."""
    expected = _expected_universe()
    fab = copy.deepcopy(expected)
    # Replace AC-N1's first witness with a method that belongs to AC-N2, keeping
    # the cell count identical (passes __post_init__ counts) but breaking the
    # exact per-cell roster (fails factory validate_against_expected).
    donor = fab["AC-N2"][0]
    fab["AC-N1"][0] = dict(donor)
    with pytest.raises(GateError):
        policy = AC11ClaimPolicy.from_ac11_dq2_universe(sorted(fab), fab)
        _attempt_authorize(policy)


def test_correct_aggregate_counts_incorrect_per_cell_witnesses_rejected():
    """Correct total/negative/positive counts with wrong per-cell witnesses
    must be rejected (F-06: compare complete tuples, not just counts)."""
    expected = _expected_universe()
    fab = copy.deepcopy(expected)
    # Move one witness from AC-N1 to AC-P1: totals preserved but per-cell
    # rosters break.
    w = fab["AC-N1"].pop(0)
    fab["AC-P1"].append(w)
    with pytest.raises(GateError):
        policy = AC11ClaimPolicy.from_ac11_dq2_universe(sorted(fab), fab)
        _attempt_authorize(policy)


# --------------------------------------------------------------------------- #
# Redistributed / renamed cells                                               #
# --------------------------------------------------------------------------- #
def test_redistributed_roster_rejected():
    """Same witnesses redistributed across different cells is rejected."""
    expected = _expected_universe()
    fab = copy.deepcopy(expected)
    cells = sorted(fab)
    rotated = {cells[(i + 1) % len(cells)]: fab[c] for i, c in enumerate(cells)}
    with pytest.raises(GateError):
        AC11ClaimPolicy.from_ac11_dq2_universe(sorted(rotated), rotated)


def test_renamed_cells_rejected():
    """Renamed or fabricated cell IDs are rejected by the factory's exact
    cell-set validation (construction only checks format/counts)."""
    expected = _expected_universe()
    fab = copy.deepcopy(expected)
    fab["AC-N99"] = fab.pop("AC-N1")
    policy = AC11ClaimPolicy.from_ac11_dq2_universe(sorted(fab), fab)
    with pytest.raises(GateError):
        _attempt_authorize(policy)

# --------------------------------------------------------------------------- #
# Altered implementation hashes                                               #
# --------------------------------------------------------------------------- #
def test_altered_implementation_hashes_rejected():
    """Altering implementation_source_sha256 for a witness is rejected even
    when method_name and cell are correct."""
    expected = _expected_universe()
    fab = copy.deepcopy(expected)
    cid = "AC-P1"
    fab[cid][0] = dict(fab[cid][0])
    fab[cid][0]["implementation_source_sha256"] = "a" * 64
    policy = AC11ClaimPolicy.from_ac11_dq2_universe(sorted(fab), fab)
    with pytest.raises(GateError):
        _attempt_authorize(policy)


def test_direct_constructor_fabricated_policy_rejected_by_factory():
    """A policy built directly with a fabricated universe is not authorized by
    the production Gate factory (re-validated against DQ1)."""
    expected = _expected_universe()
    fab = copy.deepcopy(expected)
    cid = "AC-N1"
    fab[cid][0] = dict(fab[cid][0])
    fab[cid][0]["implementation_source_sha256"] = "0" * 64
    policy = AC11ClaimPolicy.from_ac11_dq2_universe(sorted(fab), fab)
    with pytest.raises(GateError):
        _attempt_authorize(policy)


# --------------------------------------------------------------------------- #
# Subclass bypass                                                             #
# --------------------------------------------------------------------------- #
def test_subclass_bypass_rejected():
    """A subclass of AC11ClaimPolicy that overrides __post_init__ to skip
    validation must not be accepted by the production Gate factory (exact
    type check, not isinstance)."""

    class BadPolicy(AC11ClaimPolicy):
        def __post_init__(self):
            pass  # skip all validation

    expected = _expected_universe()
    fab = copy.deepcopy(expected)
    cid = "AC-N1"
    fab[cid][0] = dict(fab[cid][0])
    fab[cid][0]["implementation_source_sha256"] = "0" * 64
    bad = BadPolicy(expected_cell_ids=sorted(fab),
                    expected_witness_universe=fab)
    with pytest.raises(GateError):
        _attempt_authorize(bad)


# --------------------------------------------------------------------------- #
# Generic ExperimentGate cannot authorize AC-11                               #
# --------------------------------------------------------------------------- #
def test_generic_experiment_gate_cannot_authorize_ac11():
    """A generic ExperimentGate constructed without an AC11ClaimPolicy must not
    authorize an AC-11 claim."""
    gate = ExperimentGate(
        registry=None,
        expected_protocol_hash="x" * 64,
        expected_dq2_hash="x" * 64,
        expected_runner_sha256="x" * 64,
        expected_protocol_version="v1.4.0-AC11",
        expected_cell_ids=["AC-N1"],
        expected_witness_universe={"AC-N1": [
            {"method_name": "hac_fixed_lag",
             "implementation_version": IMPL_VERSION,
             "implementation_source_sha256": "0" * 64}]},
    )
    try:
        verdict = gate.can_run_confirmatory(
            hypothesis_id="AC-11-CI-COVERAGE",
            data_version="v1.4.0-AC11",
            params={},
            data_source="synthetic",
            protocol="v1.4.0-AC11",
            metrics={},
            critic_signoff=None,
            critic_id=None,
        )
        assert verdict.verdict == "BLOCK", f"generic gate must not ALLOW, got {verdict.verdict}"
    except GateError:
        pass  # fail-closed via exception is also acceptable


# --------------------------------------------------------------------------- #
# Retained-reference mutation                                                 #
# --------------------------------------------------------------------------- #
def test_retained_reference_mutation_rejected():
    """Mutating the caller's universe dict after policy construction must not
    affect the internal immutable state (deep copy)."""
    expected = _expected_universe()
    mutable = copy.deepcopy(expected)
    cell_ids = sorted(mutable)
    policy = AC11ClaimPolicy.from_ac11_dq2_universe(cell_ids, mutable)
    # Mutate the caller's copy after construction.
    mutable["AC-N1"][0]["implementation_source_sha256"] = "f" * 64
    # The policy's internal state must be unchanged and still valid.
    gate = _attempt_authorize(policy)
    assert gate is not None
