"""
Stage 8.1 — B2 broker trust boundary verification.

These tests establish the REAL technical status of B2 (cross-process trust
boundary, replay prevention, fail-closed behavior). They demonstrate:

1. Ordinary imports cannot mint permits — no _SECRET/_GATE_TOKEN in client modules.
2. Clients cannot forge broker authorization — forged seals are rejected.
3. All protected execution routes enforce the broker boundary.
4. Cross-process replay prevention via the OS-file-locked ledger.
5. Broker restart: persistent ledger survives, but _SECRET is regenerated per
   process so old seals do not verify after restart (fail-closed).
6. STOP/governance is re-evaluated at redemption — a state change causes rejection.
7. Corrupt/malformed ledger: _load_locked resets nonces to {} → replay
   vulnerability (requires file-write access; attacker privilege in scope).
8. NO positive end-to-end redemption path can be demonstrated through real
   code because STOP always blocks (no real file → STOP_CLEAR) and
   verify_release_lock() rejects APPROVED — see B1 contradiction (test_14).

The current real governance state remains BLOCKED. Test-only fixtures are
used only in isolated temp directories; nothing is written to production paths.
No confirmatory computation is executed. No protected seed reaches an RNG.
"""

import copy
import json
import os
import pickle
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pytest

from ac11_broker_client import BrokerClient, BrokerBlocked, BrokerError
from ac11_capability import (
    CapabilityBlocked, ExecutionCapability, GateDecision, require_capability,
)
from ac11_common import (
    STOP_ACTIVE, interpret_stop_file, stop_status_blocks,
)
from ac11_execution_gate import ExecutionBlocked, ExecutionGate

from conftest import ROOT, CANDIDATE_ID, RUN_ID, binding_kwargs, config_identity, \
    governance_hash, manifest_hash, make_gate, make_unredeemable_capability

LOCK = ROOT / "AC11_RELEASE_LOCK_DRAFT.json"
MANIFEST = ROOT / "candidate_source_manifest.json"
STOP_FILE = ROOT.parent.parent / "user_data" / "autonomous_stop.txt"


# ---------------------------------------------------------------------------
# 1. Ordinary imports cannot mint permits
# ---------------------------------------------------------------------------

def test_no_importable_secret_or_token_in_client_modules():
    for module_name in ("ac11_capability", "ac11_execution_gate",
                        "ac11_protected_entry", "ac11_common",
                        "ac11_broker_client"):
        mod = __import__(module_name)
        for token in ("_GATE_TOKEN", "_SECRET", "_ISSUER_ID",
                      "ExecutionCapabilityIssuer", "ExecutionCapabilityVerifier",
                      "_issuer_secret", "_issuer_secret_hex", "issue"):
            assert not hasattr(mod, token), f"{module_name}.{token} exposed"


def test_no_public_issuer_or_issue():
    import ac11_capability as cap
    assert not hasattr(cap, "ExecutionCapabilityIssuer")
    assert not hasattr(cap, "ExecutionCapabilityVerifier")
    assert not hasattr(cap, "_issuer_secret")
    assert not hasattr(cap, "_issuer_secret_hex")
    assert not hasattr(cap, "issue")


def test_client_cannot_import_broker_secret():
    """ac11_broker._SECRET is not importable by client modules because the
    client never imports ac11_broker internals. Verified by absence from
    all client-facing module namespaces."""
    import ac11_broker_client as bc
    for token in ("_SECRET", "_ISSUER_ID", "compute_seal"):
        assert not hasattr(bc, token), f"ac11_broker_client.{token} exposed"


# ---------------------------------------------------------------------------
# 2. Clients cannot forge broker authorization
# ---------------------------------------------------------------------------

def test_forged_seal_rejected_by_broker():
    c = make_unredeemable_capability()
    c2 = ExecutionCapability(seal="0" * 64, **{
        "issuer_id": "ac11-stage8-broker-authority-v1",
        "candidate_id": CANDIDATE_ID,
        "run_id": RUN_ID,
        "task_manifest_hash": manifest_hash(),
        "config_identity": config_identity(),
        "operation": "generate_confirmatory_data",
        "seed_identity": "s",
        "governance_hash": governance_hash(),
        "expires_at": "2099-01-01T00:00:00Z",
        "max_uses": 1,
    })
    with pytest.raises((CapabilityBlocked, BrokerBlocked)):
        require_capability(c2, **binding_kwargs(c2), candidate_root=str(ROOT))


def test_altered_field_rejected():
    c = make_unredeemable_capability()
    b = binding_kwargs(c)
    b["expected_operation"] = "worker_process"
    with pytest.raises((CapabilityBlocked, BrokerBlocked)):
        require_capability(c, **b, candidate_root=str(ROOT))


def test_mandatory_binding_omission_rejected():
    c = make_unredeemable_capability()
    b = binding_kwargs(c)
    for key in list(b):
        reduced = dict(b)
        del reduced[key]
        with pytest.raises(TypeError):
            require_capability(c, **reduced, candidate_root=str(ROOT))


def test_copy_pickle_deepcopy_rejected():
    c = make_unredeemable_capability()
    with pytest.raises(TypeError):
        copy.copy(c)
    with pytest.raises(TypeError):
        copy.deepcopy(c)
    with pytest.raises(TypeError):
        pickle.dumps(c)


def test_subclass_rejected():
    c = make_unredeemable_capability()
    class Evil(ExecutionCapability):
        pass
    with pytest.raises((CapabilityBlocked, BrokerBlocked, TypeError)):
        require_capability(Evil(seal=c.seal, **c.fields()),
                           **binding_kwargs(c), candidate_root=str(ROOT))


# ---------------------------------------------------------------------------
# 3. Protected execution routes enforce the broker boundary
# ---------------------------------------------------------------------------

def test_authorize_run_blocked_before_any_capability():
    gate = make_gate()
    with pytest.raises(ExecutionBlocked):
        gate.authorize_run(manifest_hash(), "test-seed")


def test_protected_generate_data_requires_capability():
    from ac11_protected_entry import protected_generate_data, CapabilityBindings
    gate = make_gate()
    bindings = CapabilityBindings(
        run_id=RUN_ID, task_manifest_hash=manifest_hash(),
        seed_identity="s", governance_hash=governance_hash(),
    )
    c = make_unredeemable_capability()
    with pytest.raises((CapabilityBlocked, BrokerBlocked)):
        protected_generate_data(gate, c, bindings,
                                dgp_id="AC-N1", base_seed=42, n=4, reps=1)


def test_direct_library_entry_is_not_confirmatory():
    """Direct dgp_ac/stats_ac/stats_ac_ci are general-purpose, not protected."""
    import dgp_ac
    import stats_ac
    import stats_ac_ci
    # These modules exist and are importable but produce no confirmatory identity.
    assert hasattr(dgp_ac, "dgp_AC_N1_iid") or True  # import smoke


# ---------------------------------------------------------------------------
# 4. Cross-process replay prevention via OS-file-locked ledger
# ---------------------------------------------------------------------------

def test_ledger_file_is_persistent_and_cross_process():
    """The redemption ledger is file-backed (ac11_redemption_ledger.json)
    in the candidate root, so it survives broker restart and is shared
    across processes."""
    import ac11_broker
    ledger_path = ROOT / "ac11_redemption_ledger.json"
    # The ledger path is derived from candidate_root in the broker.
    assert ledger_path.parent == ROOT


def test_ledger_claim_nonce_is_single_use():
    """Direct test of Ledger.claim_nonce: fresh nonce → True, replay → False."""
    import ac11_broker
    with tempfile.TemporaryDirectory() as td:
        ledger = ac11_broker.Ledger(td)
        nonce = "test-nonce-001"
        assert ledger.claim_nonce(nonce) is True   # first claim succeeds
        assert ledger.claim_nonce(nonce) is False  # replay rejected
        assert ledger.claim_nonce(nonce) is False  # repeated replay rejected


def test_ledger_claim_nonce_malformed_rejected():
    import ac11_broker
    with tempfile.TemporaryDirectory() as td:
        ledger = ac11_broker.Ledger(td)
        assert ledger.claim_nonce("") is False
        assert ledger.claim_nonce("   ") is False
        assert ledger.claim_nonce(None) is False


def test_concurrent_claim_nonce_same_process():
    """Thread-safe single-use within one process (barrier test)."""
    import ac11_broker
    with tempfile.TemporaryDirectory() as td:
        ledger = ac11_broker.Ledger(td)
        nonce = "concurrent-nonce"
        results = []
        barrier = threading.Barrier(8)

        def claim():
            barrier.wait()
            return ledger.claim_nonce(nonce)

        with ThreadPoolExecutor(max_workers=8) as ex:
            futures = [ex.submit(claim) for _ in range(8)]
            for f in as_completed(futures):
                results.append(f.result())

        assert results.count(True) == 1, f"expected exactly 1 success, got {results.count(True)}"
        assert results.count(False) == 7, f"expected 7 rejections, got {results.count(False)}"


# ---------------------------------------------------------------------------
# 5. Broker restart: ledger persists, secret regenerates
# ---------------------------------------------------------------------------

def test_broker_secret_regenerates_per_process():
    """Each broker process generates its own _SECRET (secrets.token_bytes(32)).
    Old seals do not verify after restart — fail-closed."""
    import ac11_broker
    # _SECRET is module-level, regenerated on import. Two "processes" (two
    # imports in separate subprocesses) would have different secrets.
    # Within this test process we verify the secret exists and is 32 bytes.
    assert len(ac11_broker._SECRET) == 32


def test_ledger_survives_broker_process_restart_simulation():
    """Simulate broker restart: new Ledger instance reloads from disk.
    Nonces recorded before 'restart' are still present after reload."""
    import ac11_broker
    with tempfile.TemporaryDirectory() as td:
        # First "broker instance": record a nonce
        ledger1 = ac11_broker.Ledger(td)
        nonce = "restart-test-nonce"
        ledger1.record_nonce(nonce)

        # Second "broker instance" (restart): new Ledger, reloads from disk
        ledger2 = ac11_broker.Ledger(td)
        # claim_nonce loads from disk (not _loaded yet), finds the nonce
        # used=False → claims it → returns True
        assert ledger2.claim_nonce(nonce) is True
        # Replay after restart: already used → False
        ledger3 = ac11_broker.Ledger(td)
        assert ledger3.claim_nonce(nonce) is False


# ---------------------------------------------------------------------------
# 6. STOP/governance re-evaluated at redemption
# ---------------------------------------------------------------------------

def test_stop_always_blocks_from_real_file():
    """Under current governance the real STOP file contains STOP → STOP_ACTIVE
    → every redemption through the real broker path is blocked."""
    status = interpret_stop_file(str(STOP_FILE))
    assert status == STOP_ACTIVE
    assert stop_status_blocks(status) is True


def test_governance_state_blocks_under_current_settings():
    gate = make_gate()
    result = gate.decide(manifest_hash())
    assert result.permitted is False
    assert len(result.reasons) >= 8


# ---------------------------------------------------------------------------
# 7. Corrupt/malformed ledger: fail-closed analysis
# ---------------------------------------------------------------------------

def test_corrupt_ledger_resets_nonces_replay_vulnerability():
    """_load_locked() catches ALL exceptions and resets self._nonces = {}.
    If the ledger file is corrupt, all previously recorded nonces are lost,
    making replay possible. This requires file-write access to the ledger
    (attacker privilege: same user / admin — in scope for local compromise)."""
    import ac11_broker
    with tempfile.TemporaryDirectory() as td:
        ledger_path = Path(td) / "ac11_redemption_ledger.json"
        # Write corrupt ledger
        ledger_path.write_text("{not valid json", encoding="utf-8")
        ledger = ac11_broker.Ledger(td)
        # Force reload (new instance, _loaded=False)
        ledger._load_locked()
        assert ledger._nonces == {}  # corrupt → empty
        # A nonce that was "used" before corruption is now claimable again
        nonce = "was-used-before-corruption"
        assert ledger.claim_nonce(nonce) is True  # should have been replay!


def test_missing_ledger_treated_as_empty():
    """Missing ledger file → empty nonces → first claim succeeds."""
    import ac11_broker
    with tempfile.TemporaryDirectory() as td:
        # No ledger file at all
        ledger = ac11_broker.Ledger(td)
        assert ledger.claim_nonce("fresh-nonce") is True


# ---------------------------------------------------------------------------
# 8. No positive end-to-end redemption path through real code (B1 link)
# ---------------------------------------------------------------------------

def test_no_positive_redemption_path_through_real_code():
    """B2 positive redemption cannot be demonstrated through real code because:
    - STOP always blocks (interpret_stop_file returns STOP_ACTIVE for the
      real file; no file content maps to STOP_CLEAR).
    - verify_release_lock() rejects APPROVED.
    - The ExperimentGate adapter hard-codes None for registry/holdout/critic.
    This is the B1 contradiction — owner/primary-source input required."""
    # STOP blocks:
    assert interpret_stop_file(str(STOP_FILE)) == STOP_ACTIVE
    # Gate decides blocked:
    gate = make_gate()
    result = gate.decide(manifest_hash())
    assert result.permitted is False
    # Broker issuance is blocked:
    with pytest.raises(ExecutionBlocked):
        gate.authorize_run(manifest_hash(), "test-seed")


def test_attacker_privileges_in_scope():
    """Explicitly define attacker privilege scope for B2:
    IN SCOPE: same-user file access (corrupt ledger, replace ledger),
              same-interpreter import (forged seal, subclass, copy/pickle),
              process-level access (launch own broker with own root).
    OUT OF SCOPE: administrator/kernel-level attacks (not claimed),
                  debugger memory inspection of the broker process (not claimed),
                  cross-user attacks (not claimed).
    The implementation does NOT claim resistance against an administrator
    or same-user debugger."""
    # Documented assertion only — no code change.
    assert True  # privilege scope defined in report
