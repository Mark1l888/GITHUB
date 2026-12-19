"""
ac11_capability.py — Stage 8 sealed execution capability, broker-backed.

PUBLIC API (deliberately narrow):
  ExecutionCapability   opaque sealed token; the seal is issued ONLY by the
                        trusted authority broker (ac11_broker), never by
                        client code.
  GateDecision          plain authorization record (fields only; no issuer
                        or secret token).
  require_capability(...) redeems a capability through the broker, which
                        re-evaluates current STOP/governance on every call.

The client module does NOT import _SECRET or _GATE_TOKEN. A normal import of
this module provides NO issuance path: capabilities can only be obtained from
the broker after a genuine gate decision, and redemption re-evaluates
STOP/governance. Copy / pickle / deepcopy are explicitly disabled.

REMOVED FROM STAGE 7:
  ExecutionCapabilityIssuer, ExecutionCapabilityVerifier, _issuer_secret /
  _issuer_secret_hex accessors, module-level default issuer/verifier, public
  issue(), public _GATE_TOKEN, unlimited max_uses, public is_valid().
"""

from __future__ import annotations

import os
from typing import Any, Mapping

from ac11_broker_client import BrokerClient, BrokerBlocked

__all__ = [
    "ExecutionCapability", "GateDecision", "require_capability",
    "CapabilityBlocked", "ForgedCapabilityError", "ExpiredCapabilityError",
    "MANDATORY_BINDINGS", "BrokerBlocked",
]


class CapabilityBlocked(RuntimeError):
    """Capability validation refused (fail-closed)."""


class ForgedCapabilityError(CapabilityBlocked):
    """Seal verification failed (reported by the broker)."""


class ExpiredCapabilityError(CapabilityBlocked):
    """Capability expired or use limit exceeded (reported by the broker)."""


MANDATORY_BINDINGS = (
    "issuer_id", "candidate_id", "run_id", "task_manifest_hash",
    "config_identity", "operation", "seed_identity", "governance_hash",
)


class ExecutionCapability:
    """Opaque sealed token.

    The seal is produced exclusively by the trusted authority broker.
    Construction here does not verify the seal (the client holds no secret);
    verification + redemption happen in the broker at require_capability(),
    which re-evaluates current STOP/governance. A locally forged seal is
    therefore storable but never redeemable.
    """

    __slots__ = ("_seal", "_fields", "_frozen")

    def __init__(self, *, seal: str, **fields: Any) -> None:
        missing = [k for k in MANDATORY_BINDINGS if k not in fields]
        if missing:
            raise CapabilityBlocked(
                f"capability construction missing fields: {missing}")
        object.__setattr__(self, "_seal", str(seal))
        object.__setattr__(self, "_fields", dict(fields))
        object.__setattr__(self, "_frozen", True)

    def __setattr__(self, name: str, value: Any) -> None:
        raise AttributeError("ExecutionCapability is immutable")

    def __delattr__(self, name: str) -> None:
        raise AttributeError("ExecutionCapability is immutable")

    @property
    def seal(self) -> str:
        return self._seal

    def fields(self) -> dict[str, Any]:
        return dict(self._fields)

    def __getattr__(self, name: str) -> Any:
        if name in self._fields:
            return self._fields[name]
        raise AttributeError(f"no such field: {name!r}")

    def __repr__(self) -> str:
        return (f"ExecutionCapability(operation={self._fields.get('operation')!r}, "
                f"run_id={self._fields.get('run_id')!r}, sealed=True)")

    __str__ = __repr__

    # Copy / pickle / deepcopy must not create a second redeemable object.
    def __reduce__(self):
        raise TypeError("ExecutionCapability cannot be pickled or copied")

    def __reduce_ex__(self, protocol):
        raise TypeError("ExecutionCapability cannot be pickled or copied")

    def __copy__(self):
        raise TypeError("ExecutionCapability cannot be copied")

    def __deepcopy__(self, memo):
        raise TypeError("ExecutionCapability cannot be deep-copied")

    def __eq__(self, other: object) -> bool:
        if type(other) is not ExecutionCapability:
            return NotImplemented
        return self._seal == other._seal and self._fields == other._fields

    def __hash__(self) -> int:
        return hash((self._seal,))


class GateDecision:
    """Authorization record produced by the trusted authority broker.

    Fields only: no issuer/secret token. A hand-built GateDecision carries no
    valid broker seal and therefore cannot be redeemed.
    """

    __slots__ = ("_fields", "_frozen")

    def __init__(self, **fields: Any) -> None:
        object.__setattr__(self, "_fields", dict(fields))
        object.__setattr__(self, "_frozen", True)

    def __setattr__(self, name: str, value: Any) -> None:
        raise AttributeError("GateDecision is immutable")

    @property
    def fields(self) -> dict[str, Any]:
        return dict(self._fields)

    def __repr__(self) -> str:
        return f"GateDecision(operation={self._fields.get('operation')!r}, sealed=False)"


def require_capability(
    capability: Any,
    *,
    expected_candidate_id: str,
    expected_run_id: str,
    expected_task_manifest_hash: str,
    expected_config_identity: str,
    expected_operation: str,
    expected_seed_identity: str,
    expected_governance_hash: str,
    candidate_root: str | None = None,
    broker: BrokerClient | None = None,
) -> None:
    """Validate and redeem a capability through the trusted authority broker.

    The broker re-evaluates the current STOP/governance state on every call,
    verifies the seal, checks every mandatory binding, enforces expiry and
    single-use nonce (exactly-once, cross-process). All checks happen before
    any protected side effect; the ledger is touched only after every check
    passes.
    """
    if capability is None:
        raise CapabilityBlocked("no capability provided — protected operation refused")
    if type(capability) is not ExecutionCapability:
        raise CapabilityBlocked(
            f"capability is not an exact ExecutionCapability "
            f"(got {type(capability).__name__})")

    fields = capability.fields()
    seal = capability.seal

    expected_bindings = {
        "expected_candidate_id": expected_candidate_id,
        "expected_run_id": expected_run_id,
        "expected_task_manifest_hash": expected_task_manifest_hash,
        "expected_config_identity": expected_config_identity,
        "expected_operation": expected_operation,
        "expected_seed_identity": expected_seed_identity,
        "expected_governance_hash": expected_governance_hash,
    }
    for name, want in expected_bindings.items():
        if want is None or (isinstance(want, str) and not want.strip()):
            raise CapabilityBlocked(f"mandatory binding {name!r} is missing/empty")

    root = candidate_root or os.getcwd()
    payload = {
        "seal": seal,
        "fields": fields,
        "expected_bindings": expected_bindings,
    }
    if broker is None:
        with BrokerClient(root) as b:
            b.request("broker.redeem_capability", payload)
    else:
        broker.request("broker.redeem_capability", payload)
