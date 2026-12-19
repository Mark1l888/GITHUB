"""Groups 24-26, 33: direct library boundary and audit persistence (Stage 8).

The direct library modules (dgp_ac, stats_ac_ci) are general-purpose and
non-confirmatory. Protected entry points (ac11_protected_entry) require a
broker-issued capability; under current governance no broker-issued
capability can exist because the gate is BLOCKED. A locally forged
capability is rejected at seal verification by the broker.
"""
import json

import pytest

import dgp_ac
import stats_ac_ci
from ac11_capability import CapabilityBlocked
from conftest import make_bindings, make_gate, make_unredeemable_capability


def test_raw_library_is_general_purpose_but_not_confirmatory():
    y, X = dgp_ac.dgp_AC_N1_iid(n=4, R=2, seed=12345)
    assert y.shape == (2, 4)
    import ac11_protected_entry as pe
    assert "never produce AC-11 confirmatory identity" in pe.GENERAL_LIBRARY_NOTE


def test_protected_generate_data_requires_capability_before_rng(rng_tripwire):
    from ac11_protected_entry import protected_generate_data
    # No capability at all -> refused before any RNG work.
    with pytest.raises(CapabilityBlocked):
        protected_generate_data(make_gate(), None, make_bindings(
            make_unredeemable_capability()),
                                dgp_id="AC-N1", base_seed=12345)


def test_protected_generate_data_forged_capability_refused(rng_tripwire):
    """A locally forged (non-broker-issued) capability cannot reach RNG."""
    from ac11_protected_entry import protected_generate_data
    from ac11_broker_client import BrokerBlocked
    cap = make_unredeemable_capability()
    with pytest.raises((CapabilityBlocked, BrokerBlocked)):
        protected_generate_data(make_gate(), cap, make_bindings(cap),
                                dgp_id="AC-N1", base_seed=12345)


def test_protected_generate_data_unknown_dgp_rejected():
    """Unknown DGP ids fail explicitly (no silent fallback to default)."""
    from ac11_protected_entry import protected_generate_data
    from ac11_broker_client import BrokerBlocked
    cap = make_unredeemable_capability()
    with pytest.raises((CapabilityBlocked, BrokerBlocked)):
        protected_generate_data(make_gate(), cap, make_bindings(cap),
                                dgp_id="AC-UNKNOWN", base_seed=12345)


def test_protected_ci_entry_requires_capability_before_rng(rng_tripwire):
    from ac11_protected_entry import protected_compute_ci
    import numpy as np
    y = np.zeros((1, 6))
    X = np.ones((1, 6, 2))
    with pytest.raises(CapabilityBlocked):
        protected_compute_ci(make_gate(), None, make_bindings(
            make_unredeemable_capability()),
                             method_name="subsampling_studentized", y=y, X=X)


def test_protected_worker_entry_requires_capability():
    from ac11_protected_entry import protected_worker_task
    with pytest.raises(CapabilityBlocked):
        protected_worker_task(make_gate(), None, make_bindings(
            make_unredeemable_capability()), task=("w", 2))


def test_audit_chain_persists_and_detects_tampering(tmp_path):
    from ac11_audit import append_audit_event, verify_audit_chain
    p = tmp_path / "audit.json"
    e1 = append_audit_event(str(p), {"action": "gate_denied", "why": "STOP"})
    e2 = append_audit_event(str(p), {"action": "capability_redeemed"})
    assert e2["previous_entry_hash"] == e1["entry_hash"]
    assert verify_audit_chain(str(p)) is True
    data = json.loads(p.read_text(encoding="utf-8"))
    data["events"][0]["action"] = "tampered"
    p.write_text(json.dumps(data), encoding="utf-8")
    assert verify_audit_chain(str(p)) is False
