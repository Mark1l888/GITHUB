"""
Experiment Engine — Stage E (HYBRID 3.0 Experiment and Hypothesis Engine).

Contains: hypothesis_registry, trial_ledger, experiment_gate.

All data is SYNTHETIC — no production data is read or written.
"""

from experiment_gate import (
    ExperimentGate,
    HoldoutGuard,
    GateVerdict,
    EXPLORATORY_STATUSES,
    EXPLORATORY_DATA_LABELS,
    ALLOW,
    BLOCK,
    issue_gate_token,
)
from hypothesis_registry import HypothesisRegistry
from trial_ledger import TrialLedger

__all__ = [
    "ExperimentGate",
    "HoldoutGuard",
    "GateVerdict",
    "EXPLORATORY_STATUSES",
    "EXPLORATORY_DATA_LABELS",
    "ALLOW",
    "BLOCK",
    "issue_gate_token",
    "HypothesisRegistry",
    "TrialLedger",
]
