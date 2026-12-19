"""
ac11_execution_gate.py — one coherent, fail-closed execution gate (Stage 8).

Flow (strictly separated):
  load_authoritative_state()  -> real governance files + genuine ExperimentGate
  evaluate_policy()           -> PURE logic; empty reasons means satisfiable
  verify_release_lock()       -> strict DRAFT-only lock verification
  decide()                    -> full authoritative decision (gate BLOCKED by
                                 default under current governance)
  authorize_run()             -> run-level authorization via the trusted
                                 authority broker (ONLY path to child permits)
  issue_child_permit()        -> child permit via the broker, bound to the run
  require_child_capability()  -> protected-entry redemption via the broker

The current governance state always blocks. There is no public issuer and no
public issue(). A future-positive path exists ONLY as an isolated test fixture
that drives the real broker/gate code with hypothetical approved evidence.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

from ac11_broker_client import BrokerClient, BrokerBlocked
from ac11_capability import (
    CapabilityBlocked, ExecutionCapability, GateDecision, MANDATORY_BINDINGS,
    require_capability,
)
from ac11_common import (
    PREREGISTRATION_FILENAME, PREREGISTRATION_PINNED_SHA256, file_sha256,
    semantic_config_identity, canonical_json_sha256,
)
from ac11_experiment_gate_adapter import run_genuine_confirmatory_gate
from ac11_governance import (
    GovernanceState, evaluate_policy, governance_snapshot,
    load_authoritative_state, pure_future_fixture_state,
)
from ac11_release_lock import verify_release_lock

__all__ = [
    "ExecutionGate", "ExecutionBlocked", "GateResult", "CapabilityBlocked",
    "RUN_OPERATION", "CHILD_OPERATIONS", "BrokerBlocked",
]

RUN_OPERATION = "confirmatory_execution_run"
CHILD_OPERATIONS = (
    "generate_confirmatory_data",
    "compute_ci_coverage_for_dgp_method",
    "worker_process",
    "confirmatory_merge",
)


class ExecutionBlocked(RuntimeError):
    """Authoritative refusal. Raised before any protected side effect."""


@dataclass(frozen=True)
class GateResult:
    permitted: bool
    reasons: list[str]
    state: GovernanceState | None
    lock_report: dict[str, Any] | None
    preregistration_ok: bool


class ExecutionGate:
    """Authoritative gate. Holds paths, not overridable values.

    Capability issuance and redemption are delegated to the trusted authority
    broker (ac11_broker). This process holds no secret and cannot mint a
    capability.
    """

    def __init__(self, candidate_root: str, config: dict[str, Any] | None = None,
                 *, stop_path: str | None = None,
                 preregistration_path: str | None = None,
                 manifest_path: str | None = None,
                 lock_path: str | None = None,
                 candidate_status_path: str | None = None,
                 gate_source_path: str | None = None,
                 gate_token_path: str | None = None) -> None:
        self.candidate_root = os.path.abspath(candidate_root)
        self.config = dict(config or {})
        self.config_identity = semantic_config_identity(self.config)
        self.stop_path = stop_path or os.path.abspath(os.path.join(
            self.candidate_root, "..", "..", "user_data", "autonomous_stop.txt"))
        self.preregistration_path = preregistration_path or os.path.join(
            self.candidate_root, "PRIMARY_SOURCES", PREREGISTRATION_FILENAME)
        self.manifest_path = manifest_path or os.path.join(
            self.candidate_root, "candidate_source_manifest.json")
        self.lock_path = lock_path or os.path.join(
            self.candidate_root, "AC11_RELEASE_LOCK_DRAFT.json")
        self.candidate_status_path = candidate_status_path or os.path.join(
            self.candidate_root, "CANDIDATE_STATUS.json")
        self.gate_source_path = gate_source_path or os.path.join(
            self.candidate_root, "research_platform", "experiment_engine",
            "experiment_gate.py")
        self.gate_token_path = gate_token_path or os.path.join(
            self.candidate_root, "research_platform", "experiment_engine",
            "gate_token.py")
        self._last_result: GateResult | None = None

    # ------------------------------------------------------------------
    def _genuine_gate_result(self) -> tuple[str, str]:
        params = {
            "hypothesis_id": "AC-11",
            "data_version": "v1.4.0-AC11",
            "data_source": "AC11_SYNTHETIC_GOVERNANCE_SOURCE",
            "protocol": "preregistration-v1.4.0-AC11",
        }
        return run_genuine_confirmatory_gate(
            experiment_gate_path=self.gate_source_path,
            gate_token_path=self.gate_token_path,
            hypothesis_id=params["hypothesis_id"],
            data_version=params["data_version"],
            params={"study": "AC-11"},
            data_source=params["data_source"],
            protocol=params["protocol"],
            metrics={"primary_metric": "ci_coverage"},
            permitted_data_sources=[params["data_source"]],
        )

    def decide(self, task_manifest_hash: str) -> GateResult:
        """Full authoritative decision. Never raises for a blocked state."""
        reasons: list[str] = []
        state = load_authoritative_state(
            stop_path=self.stop_path,
            candidate_status_path=self.candidate_status_path,
            release_lock_path=self.lock_path,
            experiment_gate_result=self._genuine_gate_result(),
        )

        # Pure policy first. No caller value can enter this call.
        reasons.extend(evaluate_policy(state, self.config_identity,
                                       task_manifest_hash))

        # Source integrity. Missing source = additional blocking reason.
        prereg_ok = False
        try:
            prereg_ok = (
                os.path.isfile(self.preregistration_path)
                and file_sha256(self.preregistration_path).lower()
                == PREREGISTRATION_PINNED_SHA256.lower()
            )
        except OSError as e:
            reasons.append(f"preregistration unreadable: {e}")
        if not prereg_ok:
            reasons.append("preregistration identity/bytes not verified")

        lock_report = None
        try:
            lock_report = verify_release_lock(
                self.lock_path,
                source_root=self.candidate_root,
                preregistration_path=self.preregistration_path,
                manifest_path=self.manifest_path,
                task_manifest_hash=task_manifest_hash,
                runtime_config_identity=self.config_identity,
            )
        except Exception as e:
            reasons.append(f"release lock verification failed: {e}")

        result = GateResult(
            permitted=not reasons,
            reasons=reasons,
            state=state,
            lock_report=lock_report,
            preregistration_ok=prereg_ok,
        )
        self._last_result = result
        return result

    def last_result(self) -> GateResult | None:
        return self._last_result

    # ------------------------------------------------------------------
    def authorize_run(self, task_manifest_hash: str, seed_identity: str,
                      *, ttl_seconds: int = 900) -> GateDecision:
        """Run-level authorization via the trusted authority broker.

        The broker re-evaluates the gate and, only if PERMITTED, issues a
        run-level capability seal bound to this run. Under current governance
        the gate is BLOCKED, so this raises ExecutionBlocked before any
        capability exists.
        """
        if not isinstance(ttl_seconds, int) or isinstance(ttl_seconds, bool) \
                or ttl_seconds < 1:
            raise ExecutionBlocked("ttl_seconds must be a positive integer")
        result = self.decide(task_manifest_hash)
        if not result.permitted:
            raise ExecutionBlocked(
                "EXECUTION GATE BLOCKED (governance unchanged). Reasons: "
                + "; ".join(result.reasons))
        # The broker is the sole issuer. It re-checked the gate internally;
        # here we ask it to issue a run capability sealed with its secret.
        root = self.candidate_root
        try:
            with BrokerClient(root) as broker:
                issued = broker.request("broker.authorize_run", {
                    "task_manifest_hash": task_manifest_hash,
                    "seed_identity": seed_identity,
                    "config_identity": self.config_identity,
                    "ttl_seconds": ttl_seconds,
                })
        except BrokerBlocked as e:
            raise ExecutionBlocked(f"broker refused run authorization: {e}")
        fields = dict(issued["fields"])
        return GateDecision(**fields)

    def issue_child_permit(self, run_decision: GateDecision,
                           operation: str) -> ExecutionCapability:
        """Narrow child permit, issued only from a broker-authorized run.

        The broker verifies the run decision is genuine (it originated from
        broker.authorize_run via a valid seal), re-evaluates the gate, and
        issues a child capability bound to the exact run + child task.
        """
        if type(run_decision) is not GateDecision:
            raise ExecutionBlocked("run decision has the wrong type")
        if operation not in CHILD_OPERATIONS:
            raise ExecutionBlocked(
                f"operation {operation!r} is not in the authorized child hierarchy")
        root = self.candidate_root
        try:
            with BrokerClient(root) as broker:
                issued = broker.request("broker.issue_child_permit", {
                    "run_fields": run_decision.fields,
                    "operation": operation,
                })
        except BrokerBlocked as e:
            raise ExecutionBlocked(f"broker refused child permit: {e}")
        fields = dict(issued["fields"])
        return ExecutionCapability(seal=issued["seal"], **fields)

    # ------------------------------------------------------------------
    def require_child_capability(
        self, capability: ExecutionCapability, operation: str, *,
        task_manifest_hash: str, seed_identity: str,
        governance_hash: str, run_id: str,
    ) -> None:
        """Protected entry validation via the broker (re-checks STOP/gate)."""
        if operation not in CHILD_OPERATIONS:
            raise CapabilityBlocked(f"unknown child operation {operation!r}")
        require_capability(
            capability,
            expected_candidate_id="AC11_STAGE8_DEVELOPMENT_CANDIDATE_v0.1",
            expected_run_id=run_id,
            expected_task_manifest_hash=task_manifest_hash,
            expected_config_identity=self.config_identity,
            expected_operation=operation,
            expected_seed_identity=seed_identity,
            expected_governance_hash=governance_hash,
            candidate_root=self.candidate_root,
        )
