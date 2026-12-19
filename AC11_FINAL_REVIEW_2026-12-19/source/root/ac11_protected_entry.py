"""
ac11_protected_entry.py — explicit AC-11 protected operation boundary (Stage 8).

Direct library modules (dgp_ac.py, stats_ac.py, stats_ac_ci.py) remain ordinary
general-purpose synthetic/statistical functions usable for legitimate
non-confirmatory work, BUT:
  * every RNG constructor in them goes through the central seed-validation
    wrapper (protected values are rejected before RNG construction);
  * no direct call may label output as AC-11 confirmatory data or publish a
    canonical/confirmatory result;
  * the confirmatory identity pipeline is available ONLY through the functions
    in this module, each of which requires a narrow child capability issued by
    the trusted authority broker after a real run-level decision.

No capability, secret or issuer reference is exposed by the direct modules.
Protected entry points delegate issuance/redemption to the broker, which
re-evaluates the current STOP/governance state on every call. A stale
capability is therefore rejected if governance has since blocked.
"""

from __future__ import annotations

import importlib
from dataclasses import dataclass
from typing import Any, Callable, Mapping

from ac11_common import (
    ProtectedSeedError, derive_dgp_seed, validate_seed_not_protected,
)
from ac11_execution_gate import (
    CapabilityBlocked, ExecutionGate,
)

__all__ = [
    "CapabilityBindings", "protected_generate_data", "protected_compute_ci",
    "protected_confirmatory_merge", "protected_worker_task",
    "GENERAL_LIBRARY_NOTE",
]

GENERAL_LIBRARY_NOTE = (
    "dgp_ac/stats_ac/stats_ac_ci are general-purpose synthetic functions. "
    "They never consume protected seeds and never produce AC-11 confirmatory "
    "identity or canonical output. Use ac11_protected_entry.* for that."
)

_DGP_FUNCTIONS = {
    "AC-N1": "dgp_AC_N1_iid",
    "AC-N2": "dgp_AC_N2_ar1_errors",
    "AC-P6": "dgp_AC_P6_heavy_tails",
}

_CI_FUNCTIONS = {
    "block_bootstrap_studentized": "block_bootstrap_studentized_ci_samples",
    "stationary_bootstrap_studentized": "stationary_bootstrap_studentized_ci_samples",
    "subsampling_studentized": "subsampling_studentized_ci_samples",
}


@dataclass(frozen=True)
class CapabilityBindings:
    run_id: str
    task_manifest_hash: str
    seed_identity: str
    governance_hash: str


def _authorize(gate: ExecutionGate, capability: Any, operation: str,
               bindings: CapabilityBindings) -> None:
    gate.require_child_capability(
        capability, operation,
        task_manifest_hash=bindings.task_manifest_hash,
        seed_identity=bindings.seed_identity,
        governance_hash=bindings.governance_hash,
        run_id=bindings.run_id,
    )


def protected_generate_data(
    gate: ExecutionGate, capability: Any, bindings: CapabilityBindings,
    *, dgp_id: str, base_seed: Any, n: int = 12, reps: int = 2,
    beta1: float = 0.0,
) -> tuple[Any, Any]:
    """Authoritative confirmatory data path. Capability checked FIRST via broker."""
    _authorize(gate, capability, "generate_confirmatory_data", bindings)
    validate_seed_not_protected(base_seed, context="protected_generate_data")
    fn_name = _DGP_FUNCTIONS.get(str(dgp_id))
    if fn_name is None:
        # Unknown DGP: fail explicitly (no silent fallback to default).
        raise CapabilityBlocked(
            f"unknown DGP id {dgp_id!r}; supported={sorted(_DGP_FUNCTIONS)}")
    dgp = importlib.import_module("dgp_ac")
    fn: Callable[..., Any] = getattr(dgp, fn_name)
    dgp_seed = derive_dgp_seed(base_seed, 1, context="protected_generate_data")
    return fn(n=n, R=reps, beta1=beta1, seed=dgp_seed)


def protected_compute_ci(
    gate: ExecutionGate, capability: Any, bindings: CapabilityBindings,
    *, method_name: str, y: Any, X: Any,
    rng_seed: Any = 12345, n_bootstrap: int = 19,
) -> Any:
    """Authoritative confirmatory CI path. Capability checked FIRST via broker."""
    _authorize(gate, capability, "compute_ci_coverage_for_dgp_method", bindings)
    validate_seed_not_protected(rng_seed, context="protected_compute_ci")
    fn_name = _CI_FUNCTIONS.get(str(method_name))
    if fn_name is None:
        raise CapabilityBlocked(
            f"unknown CI method {method_name!r}; "
            f"supported={sorted(_CI_FUNCTIONS)}")
    ci = importlib.import_module("stats_ac_ci")
    fn: Callable[..., Any] = getattr(ci, fn_name)
    return fn(y=y, X=X, n_bootstrap=n_bootstrap, seed=int(rng_seed))


def protected_worker_task(
    gate: ExecutionGate, capability: Any, bindings: CapabilityBindings,
    *, task: tuple[str, int],
) -> Mapping[str, Any]:
    """Authoritative worker path. Capability checked FIRST via broker.

    The underlying synthetic_task is a DEV/TEST fixture only
    (ac11_dispatcher.synthetic_task); it is never confirmatory execution.
    """
    _authorize(gate, capability, "worker_process", bindings)
    from ac11_dispatcher import synthetic_task
    return synthetic_task(task)


def protected_confirmatory_merge(
    gate: ExecutionGate, capability: Any, bindings: CapabilityBindings,
    *, inputs: list[Any],
) -> None:
    """confirmatory_merge is NOT implemented (OD-1 canonical runner open).

    Rejects through a typed error rather than silently doing nothing or
    calling a synthetic stub. No confirmatory merge functionality is claimed.
    """
    _authorize(gate, capability, "confirmatory_merge", bindings)
    raise CapabilityBlocked(
        "confirmatory_merge is not implemented: OD-1 (canonical runner) is "
        "open and no approved confirmatory merge contract exists")
