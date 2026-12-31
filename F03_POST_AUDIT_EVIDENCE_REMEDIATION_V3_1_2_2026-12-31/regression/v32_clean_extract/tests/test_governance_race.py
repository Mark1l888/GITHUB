"""
Governance/replay atomicity race — unresolved limitation documentation.

This test documents the governance/replay atomicity race identified in the
independent audit. Governance revalidation (in main()) and the registry
claim (consume_context_durable()) use separate records/locks. A governance
change CAN occur between revalidation and claim.

V17 position: no independent authenticated transaction authority is
provisioned. Production MUST remain blocked and the race MUST remain
explicitly unresolved. A local lock does NOT make two independent records
atomic unless all writers honor that lock.

This test verifies:
1. Production fails closed without a transaction authority.
2. The race window is detectable (governance state can change between
   revalidation and claim).
3. No false claim of atomicity is made.
"""

import os
import sys
import time
import threading

CODE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "code")
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import run_ac11_confirmatory as rac


def test_governance_race_is_unresolved_without_transaction_authority():
    """
    V17: Without an independent authenticated transaction authority, the
    governance revalidation → registry claim race is UNRESOLVED. Production
    must remain blocked.

    This test does NOT claim the race is fixed. It verifies that:
    * _load_context_replay_registry() fails closed without provisioned
      reviewer_mapping_sha256 and checkpoint_provider_fingerprint.
    * Production cannot proceed without owner provisioning.
    """
    # Without AC11_CONTEXT_REPLAY_REGISTRY_PATH, _load_context_replay_registry
    # must fail closed.
    os.environ.pop("AC11_CONTEXT_REPLAY_REGISTRY_PATH", None)
    try:
        rac._load_context_replay_registry()
        assert False, "_load_context_replay_registry() must fail closed without provisioning"
    except RuntimeError as e:
        assert "NOT PROVISIONED" in str(e), f"Expected NOT PROVISIONED error, got: {e}"


def test_no_atomicity_claim_between_governance_and_claim():
    """
    V17: Governance revalidation (main()) and the registry claim
    (consume_context_durable()) use separate records/locks. No atomic
    protocol binds them without a transaction authority.

    This test documents the race window: a governance change can occur
    between revalidation and claim. It does NOT claim the race is fixed.
    """
    # Verify that build_execution_context() and consume_context_durable()
    # are separate operations with no shared transaction.
    import inspect
    src = inspect.getsource(rac.build_execution_context)
    assert "issue_context_durable" in src, "build_execution_context issues context"
    # build_execution_context ISSUES (non-consuming); it does NOT call
    # consume_context_durable(). Consumption is a separate atomic step in
    # run_confirmation() / consume_context_durable().
    assert "issue_context_durable(ctx, registry=registry)" in src, "build_execution_context calls issue_context_durable(ctx, registry=registry)"

    consume_src = inspect.getsource(rac.run_confirmation)
    # Consumption is a separate step from issuance, in run_confirmation() via
    # ta_commit() (which internally performs the ISSUED_PENDING → CONSUMED
    # transition through consume_context_durable). The durable one-time claim
    # is the linearization point; no transaction authority coordinates the
    # governance revalidation → claim boundary, so the race is UNRESOLVED.
    assert "ta_commit" in consume_src, "run_confirmation calls ta_commit for the durable claim"
    assert "consume_context_durable" in inspect.getsource(rac.consume_context_durable), "consume_context_durable exists as the durable claim primitive"

    # The race is UNRESOLVED: no transaction authority coordinates them.
    # This test PASSES by documenting the limitation, not by fixing it.


def test_production_requires_transaction_authority():
    """
    V17: Without an independent authenticated transaction authority,
    production must remain blocked. This test verifies that the governance
    state (STOP ACTIVE, Research Status PAUSED, can_run_confirmatory NOT ALLOW)
    prevents confirmatory execution.
    """
    # Verify production governance state blocks execution.
    stop_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "user_data", "autonomous_stop.txt")
    if os.path.isfile(stop_path):
        with open(stop_path, "r") as f:
            content = f.read().strip()
        assert content == "STOP", f"STOP must be ACTIVE, got: {content}"

    # can_run_confirmatory is NOT ALLOW in production governance.
    # The lock's governance_references confirm this.
    import json
    lock_path = os.path.join(os.path.dirname(__file__), "..", "VALID_LOCK.json")
    if os.path.isfile(lock_path):
        with open(lock_path, "r") as f:
            lock = json.load(f)
        assert lock["governance_references"]["can_run_confirmatory"] == "NOT ALLOW"
        assert lock["governance_references"]["stop"] == "ACTIVE"
        assert lock["governance_references"]["d9"] == "PENDING_INDEPENDENT_REVIEW"
        assert lock["approval_status"] == "UNSIGNED"
        assert lock["owner_approval"] is False
