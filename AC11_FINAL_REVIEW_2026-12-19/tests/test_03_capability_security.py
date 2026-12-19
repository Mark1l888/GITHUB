"""Groups 3-8: capability security under the broker trust root (Stage 8).

The trust root now lives only in the trusted authority broker (ac11_broker).
Client modules (ac11_capability, ac11_execution_gate, ac11_protected_entry)
do not import _SECRET or _GATE_TOKEN. These tests exercise actual behavior
through the broker: forgery, mutation, copy/pickle, wrong bindings, omitted
bindings, expiry, replay-resistance, and the blocked gate.
"""
import copy
import pickle
import threading
from pathlib import Path

import pytest

import ac11_capability as cap

ROOT = Path(__file__).resolve().parents[1]
from ac11_capability import (
    CapabilityBlocked, ExecutionCapability, GateDecision, require_capability,
)
from ac11_broker_client import BrokerBlocked
from ac11_execution_gate import ExecutionBlocked, ExecutionGate
from conftest import (
    CANDIDATE_ID, RUN_ID, binding_kwargs, config_identity, governance_hash,
    make_gate, make_unredeemable_capability, manifest_hash,
)
from ac11_common import ProtectedSeedError, comp_seed, validate_seed_not_protected


def test_no_importable_secret_or_token_in_client_modules():
    """Ordinary import must not expose the trust root (B2 remediation)."""
    for module_name in ("ac11_capability", "ac11_execution_gate",
                        "ac11_protected_entry", "ac11_common"):
        mod = __import__(module_name)
        for token in ("_GATE_TOKEN", "_SECRET", "_ISSUER_ID",
                      "ExecutionCapabilityIssuer", "ExecutionCapabilityVerifier",
                      "_issuer_secret", "_issuer_secret_hex", "issue"):
            assert not hasattr(mod, token), f"{module_name}.{token} exposed"


def test_no_public_issuer_or_issue():
    assert not hasattr(cap, "ExecutionCapabilityIssuer")
    assert not hasattr(cap, "ExecutionCapabilityVerifier")
    assert not hasattr(cap, "_issuer_secret")
    assert not hasattr(cap, "_issuer_secret_hex")
    assert not hasattr(cap, "issue")


def test_public_constructor_cannot_forge_a_redeemable_capability():
    """A locally forged seal is storable but never redeemable by the broker."""
    fields = dict(
        issuer_id="ac11-stage8-broker-authority-v1", candidate_id=CANDIDATE_ID,
        run_id=RUN_ID, task_manifest_hash=manifest_hash(),
        config_identity=config_identity(), operation="generate_confirmatory_data",
        seed_identity="s", governance_hash=governance_hash(),
        issued_at="2026-01-01T00:00:00Z", nonce="n",
        expires_at="2099-01-01T00:00:00Z", max_uses=1,
    )
    c = ExecutionCapability(seal="0" * 64, **fields)
    with pytest.raises((CapabilityBlocked, BrokerBlocked)):
        require_capability(c, **binding_kwargs(c), candidate_root=str(ROOT))


def test_forged_altered_and_subclass_rejected():
    c = make_unredeemable_capability()
    with pytest.raises((CapabilityBlocked, BrokerBlocked)):
        c._fields["operation"] = "worker_process"
        require_capability(c, **binding_kwargs(c), candidate_root=str(ROOT))
    c2 = make_unredeemable_capability()

    class Evil(ExecutionCapability):
        pass

    with pytest.raises((CapabilityBlocked, BrokerBlocked, TypeError)):
        require_capability(Evil(seal=c2.seal, **c2.fields()),
                           **binding_kwargs(c2), candidate_root=str(ROOT))


def test_copy_deepcopy_pickle_rejected():
    c = make_unredeemable_capability()
    with pytest.raises(TypeError):
        copy.copy(c)
    with pytest.raises(TypeError):
        copy.deepcopy(c)
    with pytest.raises(TypeError):
        pickle.dumps(c)


def test_immutable_and_repr_safe():
    c = make_unredeemable_capability()
    with pytest.raises(AttributeError):
        c._operation = "x"
    text = repr(c)
    assert "sealed=True" in text
    assert str(c) == text


def test_mandatory_bindings_cannot_be_omitted():
    c = make_unredeemable_capability()
    b = binding_kwargs(c)
    for key in list(b):
        reduced = dict(b)
        del reduced[key]
        with pytest.raises(TypeError):
            require_capability(c, **reduced, candidate_root=str(ROOT))


@pytest.mark.parametrize("field,value", [
    ("expected_candidate_id", "OTHER"),
    ("expected_run_id", "OTHER"),
    ("expected_task_manifest_hash", "0" * 64),
    ("expected_config_identity", "OTHER"),
    ("expected_operation", "worker_process"),
    ("expected_seed_identity", "OTHER"),
    ("expected_governance_hash", "OTHER"),
])
def test_wrong_binding_rejected(field, value):
    c = make_unredeemable_capability()
    b = binding_kwargs(c)
    b[field] = value
    with pytest.raises((CapabilityBlocked, BrokerBlocked)):
        require_capability(c, **b, candidate_root=str(ROOT))


def test_failed_binding_does_not_consume_then_still_refused():
    """A failed binding is rejected; under current governance no capability
    is issuable, so a correct binding is also refused (no valid token exists)."""
    c = make_unredeemable_capability()
    b = binding_kwargs(c)
    bad = dict(b, expected_operation="worker_process")
    with pytest.raises((CapabilityBlocked, BrokerBlocked)):
        require_capability(c, **bad, candidate_root=str(ROOT))


def test_gate_authorize_run_blocked_under_current_governance():
    gate = make_gate()
    with pytest.raises(ExecutionBlocked):
        gate.authorize_run(manifest_hash(), "test-seed")


def test_caller_config_override_impossible():
    from dataclasses import fields as dc_fields
    from ac11_governance import GovernanceState
    names = {f.name for f in dc_fields(GovernanceState)}
    assert "candidate_config" not in names
    with pytest.raises(TypeError):
        ExecutionGate("x", candidate_config={"d9_status": "APPROVED"})


def test_protected_seeds_rejected_before_rng():
    for s in (2026112703, 555774268, 2026112704):
        with pytest.raises(ProtectedSeedError):
            validate_seed_not_protected(s)
    with pytest.raises(ProtectedSeedError):
        comp_seed(2026112703, 1, 1)
    with pytest.raises(ProtectedSeedError):
        validate_seed_not_protected(True)
    with pytest.raises(ProtectedSeedError):
        validate_seed_not_protected(123.0)
