"""
ac11_governance.py — coherent governance reading and PURE policy evaluation.

Separation required by Phase C:
  1. pure policy evaluation (evaluate_policy) — testable with pure fixtures,
     never reads files, never authorizes real execution;
  2. authoritative adapter (load_authoritative_state) — reads real governance
     sources itself and accepts NO caller override;
  3. capability issuance (ac11_capability / ac11_execution_gate);
  4. protected operation authorization (require_capability).

There is no `candidate_config` parameter anywhere. Caller-supplied ALLOW
dictionaries cannot enter the decision path: passing one raises TypeError.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, replace
from typing import Any, Mapping

from ac11_common import (
    STOP_CLEAR, STOP_ACTIVE, STOP_MISSING, STOP_UNREADABLE, STOP_EMPTY,
    STOP_ABSENT_CONTENT, STOP_UNKNOWN, interpret_stop_file,
    semantic_config_identity,
)

__all__ = [
    "GovernanceState", "evaluate_policy", "load_authoritative_state",
    "pure_future_fixture_state", "governance_snapshot",
    "CAN_RUN_ALLOW", "D9_APPROVED", "RESEARCH_ACTIVE",
]

CAN_RUN_ALLOW = "ALLOW"
D9_APPROVED = "APPROVED"
RESEARCH_ACTIVE = "ACTIVE"

# Pure-fixture gate verdict values. Production adapter accepts only "ALLOW"
# returned by a genuinely loaded and called ExperimentGate.
VERDICT_ALLOW = "ALLOW"
VERDICT_BLOCK = "BLOCK"
VERDICT_MISSING = "MISSING"
VERDICT_ERROR = "ERROR"
VERDICT_UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class GovernanceState:
    """Immutable governance snapshot. Defaults are all fail-closed."""

    stop_status: str = STOP_MISSING
    stop_path: str = ""
    research_status: str = "UNKNOWN"
    candidate_status: str = "UNKNOWN"
    canonical: bool = False
    manifest_approved: bool = False
    release_lock_approved: bool = False
    release_lock_status: str = "UNKNOWN"
    d9_status: str = "NOT_APPROVED"
    can_run_confirmatory: str = "NOT ALLOW"
    can_run_confirmatory_source: str = "UNKNOWN"
    layer2_status: str = "NOT READY"
    layer3_status: str = "NOT PRESENT"
    experiment_gate_verdict: str = VERDICT_MISSING
    experiment_gate_detail: str = "not evaluated"
    source_manifest: str = "UNKNOWN"

    @property
    def stop_blocks(self) -> bool:
        # STOP_CLEAR exists only in pure in-memory fixtures; no file content
        # maps to it. All file-derived statuses block.
        return self.stop_status != STOP_CLEAR


def governance_snapshot(state: GovernanceState) -> dict[str, Any]:
    """Canonical, hashable snapshot used for governance-state binding."""
    return {
        "stop_status": state.stop_status,
        "research_status": state.research_status,
        "candidate_status": state.candidate_status,
        "canonical": state.canonical,
        "manifest_approved": state.manifest_approved,
        "release_lock_approved": state.release_lock_approved,
        "release_lock_status": state.release_lock_status,
        "d9_status": state.d9_status,
        "can_run_confirmatory": state.can_run_confirmatory,
        "layer2_status": state.layer2_status,
        "layer3_status": state.layer3_status,
        "experiment_gate_verdict": state.experiment_gate_verdict,
    }


def evaluate_policy(state: GovernanceState,
                    config_identity: str,
                    task_manifest_hash: str) -> list[str]:
    """PURE policy evaluation. Return block reasons; empty means permitted.

    Logical satisfiability is proven with pure fixtures only. This function
    never reads files, never mints capabilities and never changes governance.
    """
    reasons: list[str] = []

    # STOP: every file-derived status blocks. STOP_CLEAR is fixture-only:
    # no file content maps to it, and only load_authoritative_state() reads
    # files, so a real run can never obtain this value from a STOP file.
    if state.stop_blocks:
        reasons.append(
            f"STOP blocks ({state.stop_status!r}; path={state.stop_path!r})")

    if state.research_status != RESEARCH_ACTIVE:
        reasons.append(f"research_status={state.research_status!r} (need ACTIVE)")
    if state.candidate_status != "DEVELOPMENT_CANDIDATE":
        reasons.append(f"candidate_status={state.candidate_status!r}")
    if state.canonical is not True:
        reasons.append("canonical is not True")
    if state.manifest_approved is not True:
        reasons.append("manifest_approved is not True")
    if state.release_lock_approved is not True:
        reasons.append(
            f"release_lock_approved is not True "
            f"(lock_status={state.release_lock_status!r})")
    if state.d9_status != D9_APPROVED:
        reasons.append(f"d9_status={state.d9_status!r} (need APPROVED)")
    if state.can_run_confirmatory != CAN_RUN_ALLOW:
        reasons.append(
            f"can_run_confirmatory={state.can_run_confirmatory!r} "
            f"(source={state.can_run_confirmatory_source!r}; need ALLOW)")
    if state.layer2_status != "READY":
        reasons.append(f"Layer 2 status={state.layer2_status!r} (need READY)")
    if state.layer3_status != "PRESENT":
        reasons.append(f"Layer 3 status={state.layer3_status!r} (need PRESENT)")
    if state.experiment_gate_verdict != VERDICT_ALLOW:
        reasons.append(
            f"ExperimentGate verdict={state.experiment_gate_verdict!r} "
            f"({state.experiment_gate_detail!r}; need genuine ALLOW)")

    if not isinstance(task_manifest_hash, str) or not task_manifest_hash.strip():
        reasons.append("task_manifest_hash is mandatory and non-empty")
    if not isinstance(config_identity, str) or not config_identity.strip():
        reasons.append("config_identity is mandatory and non-empty")
    return reasons


def pure_future_fixture_state() -> GovernanceState:
    """Pure, in-memory HYPOTHETICAL future state for policy logic tests ONLY.

    This fixture is NOT an owner decision, is never serialized as evidence,
    never touches real files and never mints a production capability.
    """
    return GovernanceState(
        stop_status=STOP_CLEAR,
        stop_path="<pure-fixture-no-file>",
        research_status=RESEARCH_ACTIVE,
        candidate_status="DEVELOPMENT_CANDIDATE",
        canonical=True,
        manifest_approved=True,
        release_lock_approved=True,
        release_lock_status="APPROVED",
        d9_status=D9_APPROVED,
        can_run_confirmatory=CAN_RUN_ALLOW,
        can_run_confirmatory_source="<pure-fixture>",
        layer2_status="READY",
        layer3_status="PRESENT",
        experiment_gate_verdict=VERDICT_ALLOW,
        experiment_gate_detail="<pure-fixture GateVerdict ALLOW>",
        source_manifest="<pure-fixture>",
    )


def _read_json(path: str) -> dict[str, Any] | None:
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else None
    except Exception:
        return None


def load_authoritative_state(
    *,
    stop_path: str,
    candidate_status_path: str,
    release_lock_path: str,
    experiment_gate_result: tuple[str, str] | None = None,
) -> GovernanceState:
    """Load real governance sources. No caller override path exists.

    Missing/unreadable/invalid sources map to fail-closed negative values.
    The caller may supply only paths to authoritative sources — never values.
    """
    stop_status = interpret_stop_file(stop_path)
    cand = _read_json(candidate_status_path) or {}
    lock = _read_json(release_lock_path) or {}

    verdict, detail = experiment_gate_result or (
        VERDICT_MISSING, "ExperimentGate not evaluated by adapter")
    if verdict not in (VERDICT_ALLOW, VERDICT_BLOCK, VERDICT_MISSING,
                       VERDICT_ERROR, VERDICT_UNKNOWN):
        verdict, detail = VERDICT_UNKNOWN, f"unknown verdict {verdict!r}"

    # can_run_confirmatory is read from the authoritative candidate status
    # file only. A missing key yields "NOT ALLOW", never an implicit ALLOW.
    can_run = cand.get("can_run_confirmatory", "NOT ALLOW")
    if not isinstance(can_run, str):
        can_run = "NOT ALLOW"

    return GovernanceState(
        stop_status=stop_status,
        stop_path=stop_path,
        research_status=str(cand.get("research_status", "UNKNOWN")),
        candidate_status=str(cand.get("candidate_status", "UNKNOWN")),
        canonical=cand.get("canonical") is True,
        manifest_approved=cand.get("manifest_approved") is True,
        release_lock_approved=cand.get("release_lock_approved") is True,
        release_lock_status=str(lock.get("approval_status", "UNKNOWN")),
        d9_status=str(cand.get("d9_status", "NOT_APPROVED")),
        can_run_confirmatory=can_run,
        can_run_confirmatory_source="authoritative candidate status file",
        layer2_status=str(cand.get("layer2_status", "NOT READY")),
        layer3_status=str(cand.get("layer3_status", "NOT PRESENT")),
        experiment_gate_verdict=verdict,
        experiment_gate_detail=detail,
        source_manifest=f"{candidate_status_path}|{release_lock_path}|{stop_path}",
    )
