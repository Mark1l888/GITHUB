"""
tests/test_ta_coordinator.py — Behavioral tests for the Transaction Authority
coordinator (ta_coordinator.py).

These tests exercise the real ta_begin / ta_prepare / ta_commit / ta_abort
protocol against a durable DurableReplayRegistry and an HMAC-authenticated
transaction journal. They are isolated synthetic tests (disposable keys,
temp directories) and never touch production trust material.

Covered:
  * single linearization point = consume_context_durable (durable one-time claim)
  * transaction identity binding (no client overwrites another's record)
  * BEGIN -> PREPARED -> COMMITTED state machine
  * idempotent retry (re-commit returns cached token hash, no re-consume)
  * fail-closed on replay / forgery / wrong binding / abort-then-commit
  * tampered journal rejected at construction
  * crash recovery: claim-before-COMMITTED (CONSUMED but no journal COMMITTED)
    fails closed (TransactionRecoveryRequired)
  * crash recovery: PREPARED but claim never happened -> safely aborted
"""

from __future__ import annotations

import hashlib
import json
import os
import secrets
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any

import pytest

# --- Make v17_work/code importable (holds run_ac11_confirmatory + d9_attestation + ta_coordinator)
CODE_DIR = str(Path(__file__).resolve().parents[1] / "code")
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import ta_coordinator as ta_mod  # noqa: E402
from d9_attestation import (  # noqa: E402
    DurableReplayRegistry,
    ReplayRegistryNotProvisioned,
    _canonical_bytes,
)
from run_ac11_confirmatory import (  # noqa: E402
    _v15_issuance_data_digest,
    _v15_issuance_nonce,
    _v15_iso,
)

PROJECT_ID = "AC-11"
PROTOCOL = "v1.4.0-AC11"


class _SealedContext:
    """Test double for _ExecutionContext presenting the full binding surface
    consumed by consume_context_durable / validate_context_issuance_durable."""

    def __init__(self, *, token, series, protocol, release_hash, scope,
                 issued_at, expires_at, evidence, evidence_hashes,
                 checks_passed, consumed=False):
        self._token = token
        self._series = series
        self._protocol = protocol
        self._release_hash = release_hash
        self._scope = scope
        self._issued_at = issued_at
        self._expires_at = expires_at
        self._evidence = dict(evidence)
        self._evidence_hashes = dict(evidence_hashes)
        self._checks_passed = list(checks_passed)
        self._consumed = consumed

    def token(self): return self._token
    def series(self): return self._series
    def protocol(self): return self._protocol
    def release_hash(self): return self._release_hash
    def scope(self): return self._scope
    def issued_at(self): return self._issued_at
    def expires_at(self): return self._expires_at
    def evidence(self): return dict(self._evidence)
    def evidence_hashes(self): return dict(self._evidence_hashes)
    def checks_passed(self): return list(self._checks_passed)
    def is_consumed(self): return self._consumed


def _make_registry(tmp_path, *, production_mode=False,
                   external_checkpoint=None, create_if_absent=True):
    registry_dir = str(tmp_path / "registry")
    os.makedirs(registry_dir, exist_ok=True)
    state_path = os.path.join(registry_dir, "replay_registry.json")
    key_path = os.path.join(registry_dir, "replay_registry.key")
    hw_path = state_path + ".highwater.json"
    with open(key_path, "wb") as f:
        f.write(secrets.token_bytes(32))
    reviewer = hashlib.sha256(secrets.token_bytes(32)).hexdigest()
    with open(os.path.join(registry_dir, "reviewer_mapping_sha256"), "w") as f:
        f.write(reviewer)
    # Pre-create fresh authenticated state + high-water so the registry can
    # load without requiring create_if_absent side effects during __init__.
    import hmac as _hmac_mod, json as _json_mod
    from d9_attestation import _canonical_bytes
    key = open(key_path, "rb").read()
    fresh_state = {
        "schema": "ac11-d9-durable-replay-registry-v2",
        "schema_generation": 2,
        "header": {
            "project_id": PROJECT_ID,
            "protocol": PROTOCOL,
            "reviewer_mapping_sha256": reviewer,
        },
        "generation": 0,
        "accepted_count": 0,
        "accepted": [],
    }
    sb = _canonical_bytes(fresh_state)
    sm = _hmac_mod.new(key, sb, hashlib.sha256).hexdigest()
    with open(state_path, "w") as f:
        _json_mod.dump({"body": fresh_state, "hmac_sha256": sm}, f)
    fresh_hw = {"generation": 0}
    hb = _canonical_bytes(fresh_hw)
    hm = _hmac_mod.new(key, hb, hashlib.sha256).hexdigest()
    with open(hw_path, "w") as f:
        _json_mod.dump({"body": fresh_hw, "hmac_sha256": hm}, f)
    return DurableReplayRegistry(
        state_path=state_path, key_path=key_path,
        project_id=PROJECT_ID, protocol=PROTOCOL,
        reviewer_mapping_sha256=reviewer,
        create_if_absent=create_if_absent,
        production_mode=production_mode,
        external_checkpoint=external_checkpoint,
    ), registry_dir


def _issue_context(registry, *, series="confirm_A",
                   release_hash="rel-hash", scope="confirmatory",
                   owner_fp="owner-fp-test"):
    """Issue an ISSUED_PENDING record bound to a fresh token, return
    (token_hash, ctx, expected_issuance_digest)."""
    token = secrets.token_bytes(32)
    token_hash = hashlib.sha256(token).hexdigest()
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(seconds=300)
    issuance_nonce = hashlib.sha256(
        series.encode() + b"|" + PROTOCOL.encode() + b"|" +
        release_hash.encode() + b"|" + scope.encode() + b"|" +
        _v15_iso(now).encode() + b"|" + _v15_iso(expires_at).encode()).hexdigest()
    evidence = {
        "owner_authorization_fingerprint": owner_fp,
        "governance_head_hash": "head-hash",
        "release_identity_sha256": release_hash,
    }
    evidence_hashes = {k: hashlib.sha256(
        json.dumps(v, sort_keys=True).encode()).hexdigest()
        for k, v in evidence.items()}
    issuance_data = {
        "token_hash": token_hash,
        "issuance_nonce": issuance_nonce,
        "project_id": PROJECT_ID,
        "registry": "context_replay_registry",
        "series": series,
        "protocol": PROTOCOL,
        "release_hash": release_hash,
        "scope": scope,
        "issued_at": _v15_iso(now),
        "expires_at": _v15_iso(expires_at),
        "evidence_hashes": evidence_hashes,
        "checks_passed": ["external_owner_trust_verified",
                          "governance_release_complete",
                          "release_lock_verified",
                          "gate_authenticated",
                          "d9_attestation_valid",
                          "execution_authorized"],
        "issuing_authority": "build_execution_context",
        "owner_authorization_fingerprint": owner_fp,
    }
    registry.issue_context(token_hash, issuance_nonce, issuance_data)
    ctx = _SealedContext(
        token=token, series=series, protocol=PROTOCOL,
        release_hash=release_hash, scope=scope,
        issued_at=now, expires_at=expires_at,
        evidence=evidence, evidence_hashes=evidence_hashes,
        checks_passed=list(issuance_data["checks_passed"]),
    )
    expected_digest = _v15_issuance_data_digest(issuance_data)
    return token, token_hash, ctx, expected_digest


def _make_ta(tmp_path, registry, *, production_mode=False):
    journal_dir = str(tmp_path / "journal")
    os.makedirs(journal_dir, exist_ok=True)
    journal_path = os.path.join(journal_dir, "journal.json")
    key_path = os.path.join(journal_dir, "journal.key")
    with open(key_path, "wb") as f:
        f.write(secrets.token_bytes(32))
    return ta_mod.TransactionAuthority(
        journal_path=journal_path, key_path=key_path, registry=registry,
        project_id=PROJECT_ID, protocol=PROTOCOL,
        production_mode=production_mode), journal_path


# ---------------------------------------------------------------------------
# Happy path: single linearization point
# ---------------------------------------------------------------------------

def _ctx_bindings(ctx, token_hash: str) -> dict[str, Any]:
    """Build the COMPLETE canonical context bindings dict from an execution
    context. R4-05: ta_begin requires ALL REQUIRED_BINDING_FIELDS; a binding
    missing any field is rejected fail-closed."""
    evidence = ctx.evidence()
    return {
        "project_id": "AC-11",
        "protocol": ctx.protocol(),
        "series": ctx.series(),
        "scope": ctx.scope(),
        "nonce": hashlib.sha256(
            ctx.series().encode() + b"|" + ctx.protocol().encode() + b"|" +
            ctx.release_hash().encode() + b"|" + ctx.scope().encode() + b"|" +
            _v15_iso(ctx.issued_at()).encode() + b"|" +
            _v15_iso(ctx.expires_at()).encode()).hexdigest(),
        "replay_token_hash": token_hash,
        "issuance_digest": hashlib.sha256(
            json.dumps({
                "token_hash": token_hash,
                "issuance_nonce": hashlib.sha256(
                    ctx.series().encode() + b"|" + ctx.protocol().encode() + b"|" +
                    ctx.release_hash().encode() + b"|" + ctx.scope().encode() + b"|" +
                    _v15_iso(ctx.issued_at()).encode() + b"|" +
                    _v15_iso(ctx.expires_at()).encode()).hexdigest(),
                "project_id": "AC-11",
                "registry": "context_replay_registry",
                "series": ctx.series(),
                "protocol": ctx.protocol(),
                "release_hash": ctx.release_hash(),
                "scope": ctx.scope(),
                "issued_at": _v15_iso(ctx.issued_at()),
                "expires_at": _v15_iso(ctx.expires_at()),
                "evidence_hashes": ctx.evidence_hashes(),
                "checks_passed": ctx.checks_passed(),
                "issuing_authority": "build_execution_context",
                "owner_authorization_fingerprint": evidence.get(
                    "owner_authorization_fingerprint", ""),
            }, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        ).hexdigest(),
        "evidence_digest": hashlib.sha256(
            json.dumps(ctx.evidence_hashes(), sort_keys=True,
                       separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        ).hexdigest(),
        "governance_head": str(evidence.get("governance_head_hash", "")),
        "policy_identity": str(evidence.get("release_identity_sha256", "")),
        "reviewer_mapping": "0" * 64,
        "release_runner_identity": "AC-11/v1.4.0-AC11/v1.4.0-AC11",
        "provider_identity": "",
        "provider_generation": "",
        "registry_identity": f"AC-11/{ctx.protocol()}",
    }


def test_ta_begin_then_prepare_then_commit_consumes_once(tmp_path):
    registry, _ = _make_registry(tmp_path, production_mode=False)
    token, token_hash, ctx, _ = _issue_context(registry)
    ta, _ = _make_ta(tmp_path, registry)

    txn_id = token_hash
    ta.ta_begin(txn_id, _ctx_bindings(ctx, token_hash))
    assert ta.status(txn_id) == ta_mod.TXN_STATUS_BEGIN

    ta.ta_prepare(txn_id)
    assert ta.status(txn_id) == ta_mod.TXN_STATUS_PREPARED

    returned = ta.ta_commit(txn_id, ctx)
    assert returned == token_hash
    assert ta.status(txn_id) == ta_mod.TXN_STATUS_COMMITTED

    # The durable claim happened exactly once: entry is CONSUMED.
    entry = registry.find_context_entry(token_hash)
    assert entry is not None
    assert entry["state"] == "CONSUMED"
    assert entry["attestation_id"] == token_hash


def test_ta_commit_is_the_linearization_point_no_side_effect_before(tmp_path):
    registry, _ = _make_registry(tmp_path, production_mode=False)
    token, token_hash, ctx, _ = _issue_context(registry)
    ta, _ = _make_ta(tmp_path, registry)

    txn_id = token_hash
    ta.ta_begin(txn_id, _ctx_bindings(ctx, token_hash))
    ta.ta_prepare(txn_id)

    # Before ta_commit, the context is still ISSUED_PENDING (not consumed).
    entry = registry.find_context_entry(hashlib.sha256(token).hexdigest())
    assert entry["state"] == "ISSUED_PENDING"

    returned = ta.ta_commit(txn_id, ctx)
    assert returned == hashlib.sha256(token).hexdigest()
    # After the linearization point, the entry is CONSUMED.
    entry = registry.find_context_entry(returned)
    assert entry["state"] == "CONSUMED"


# ---------------------------------------------------------------------------
# Idempotent retry
# ---------------------------------------------------------------------------

def test_ta_commit_idempotent_returns_cached_without_reconsume(tmp_path):
    registry, _ = _make_registry(tmp_path, production_mode=False)
    token, token_hash, ctx, _ = _issue_context(registry)
    ta, _ = _make_ta(tmp_path, registry)

    txn_id = token_hash
    ta.ta_begin(txn_id, _ctx_bindings(ctx, token_hash))
    ta.ta_prepare(txn_id)
    first = ta.ta_commit(txn_id, ctx)

    # Re-commit: must return the same token hash and NOT re-consume (entry
    # stays CONSUMED, not double-consumed / errored).
    second = ta.ta_commit(txn_id, ctx)
    assert second == first
    entry = registry.find_context_entry(first)
    assert entry["state"] == "CONSUMED"
    assert ta.status(txn_id) == ta_mod.TXN_STATUS_COMMITTED


# ---------------------------------------------------------------------------
# Fail-closed transitions
# ---------------------------------------------------------------------------

def test_ta_duplicate_begin_rejected(tmp_path):
    registry, _ = _make_registry(tmp_path, production_mode=False)
    ta, _ = _make_ta(tmp_path, registry)
    # Create a minimal context for bindings (not actually issued).
    token = b"\x01" * 32
    token_hash = hashlib.sha256(token).hexdigest()
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc)
    ctx_bindings = {
        "project_id": "AC-11",
        "protocol": "v1.4.0-AC11",
        "series": "confirm_A",
        "scope": "confirmatory",
        "nonce": "0" * 64,
        "replay_token_hash": token_hash,
        "issuance_digest": "0" * 64,
        "evidence_digest": "0" * 64,
        "governance_head": "",
        "policy_identity": "",
        "reviewer_mapping": "0" * 64,
        "release_runner_identity": "",
        "provider_identity": "",
        "provider_generation": "",
        "registry_identity": "AC-11/v1.4.0-AC11",
    }
    ta.ta_begin("txn-dup", ctx_bindings)
    with pytest.raises(ta_mod.DuplicateTransactionError):
        ta.ta_begin("txn-dup", ctx_bindings)


def test_ta_prepare_on_non_begin_rejected(tmp_path):
    registry, _ = _make_registry(tmp_path, production_mode=False)
    ta, _ = _make_ta(tmp_path, registry)
    ctx_bindings = {
        "project_id": "AC-11",
        "protocol": "v1.4.0-AC11",
        "series": "confirm_A",
        "scope": "confirmatory",
        "nonce": "0" * 64,
        "replay_token_hash": "0" * 64,
        "issuance_digest": "0" * 64,
        "evidence_digest": "0" * 64,
        "governance_head": "",
        "policy_identity": "",
        "reviewer_mapping": "0" * 64,
        "release_runner_identity": "",
        "provider_identity": "",
        "provider_generation": "",
        "registry_identity": "AC-11/v1.4.0-AC11",
    }
    ta.ta_begin("txn-p", ctx_bindings)
    ta.ta_prepare("txn-p")
    with pytest.raises(ta_mod.TransactionNotPreparedError):
        ta.ta_prepare("txn-p")


def test_ta_commit_on_non_prepared_rejected(tmp_path):
    registry, _ = _make_registry(tmp_path, production_mode=False)
    ta, _ = _make_ta(tmp_path, registry)
    ctx_bindings = {
        "project_id": "AC-11",
        "protocol": "v1.4.0-AC11",
        "series": "confirm_A",
        "scope": "confirmatory",
        "nonce": "0" * 64,
        "replay_token_hash": "0" * 64,
        "issuance_digest": "0" * 64,
        "evidence_digest": "0" * 64,
        "governance_head": "",
        "policy_identity": "",
        "reviewer_mapping": "0" * 64,
        "release_runner_identity": "",
        "provider_identity": "",
        "provider_generation": "",
        "registry_identity": "AC-11/v1.4.0-AC11",
    }
    ta.ta_begin("txn-c", ctx_bindings)
    with pytest.raises(ta_mod.TransactionNotPreparedError):
        ta.ta_commit("txn-c", object())


def test_ta_commit_after_abort_rejected(tmp_path):
    registry, _ = _make_registry(tmp_path, production_mode=False)
    token, token_hash, ctx, _ = _issue_context(registry)
    ta, _ = _make_ta(tmp_path, registry)
    txn_id = token_hash
    ta.ta_begin(txn_id, _ctx_bindings(ctx, token_hash))
    ta.ta_prepare(txn_id)
    ta.ta_abort(txn_id)
    assert ta.status(txn_id) == ta_mod.TXN_STATUS_ABORTED
    with pytest.raises(ta_mod.TransactionAuthorityError):
        ta.ta_commit(txn_id, ctx)


def test_ta_abort_after_commit_rejected(tmp_path):
    registry, _ = _make_registry(tmp_path, production_mode=False)
    token, token_hash, ctx, _ = _issue_context(registry)
    ta, _ = _make_ta(tmp_path, registry)
    txn_id = token_hash
    ta.ta_begin(txn_id, _ctx_bindings(ctx, token_hash))
    ta.ta_prepare(txn_id)
    ta.ta_commit(txn_id, ctx)
    with pytest.raises(ta_mod.TransactionAuthorityError):
        ta.ta_abort(txn_id)


def test_ta_abort_idempotent(tmp_path):
    registry, _ = _make_registry(tmp_path, production_mode=False)
    ta, _ = _make_ta(tmp_path, registry)
    txn_id = "txn-abort-idem"
    ctx_bindings = {
        "project_id": "AC-11",
        "protocol": "v1.4.0-AC11",
        "series": "confirm_A",
        "scope": "confirmatory",
        "nonce": "0" * 64,
        "replay_token_hash": "0" * 64,
        "issuance_digest": "0" * 64,
        "evidence_digest": "0" * 64,
        "governance_head": "",
        "policy_identity": "",
        "reviewer_mapping": "0" * 64,
        "release_runner_identity": "",
        "provider_identity": "",
        "provider_generation": "",
        "registry_identity": "AC-11/v1.4.0-AC11",
    }
    ta.ta_begin(txn_id, ctx_bindings)
    ta.ta_prepare(txn_id)
    ta.ta_abort(txn_id)
    ta.ta_abort(txn_id)  # idempotent, no error
    assert ta.status(txn_id) == ta_mod.TXN_STATUS_ABORTED


def test_ta_commit_unknown_transaction_rejected(tmp_path):
    registry, _ = _make_registry(tmp_path, production_mode=False)
    token, token_hash, ctx, _ = _issue_context(registry)
    ta, _ = _make_ta(tmp_path, registry)
    with pytest.raises(ta_mod.TransactionNotFoundError):
        ta.ta_commit(token_hash, ctx)


# ---------------------------------------------------------------------------
# Journal integrity: tampering rejected at construction
# ---------------------------------------------------------------------------

def test_tampered_journal_rejected(tmp_path):
    registry, _ = _make_registry(tmp_path, production_mode=False)
    token, token_hash, ctx, _ = _issue_context(registry)
    ta, journal_path = _make_ta(tmp_path, registry)
    txn_id = token_hash
    ta.ta_begin(txn_id, _ctx_bindings(ctx, token_hash))
    ta.ta_prepare(txn_id)

    # Corrupt the journal body bytes directly (break HMAC).
    with open(journal_path, "rb") as f:
        raw = f.read()
    obj = json.loads(raw.decode("utf-8"))
    obj["body"]["records"][0]["data"]["authz_bindings_hash"] = "0" * 64
    with open(journal_path, "w", encoding="utf-8") as f:
        json.dump(obj, f)

    # Reconstructing must fail closed (HMAC mismatch).
    with pytest.raises(ta_mod.TransactionAuthorityError):
        ta_mod.TransactionAuthority(
            journal_path=journal_path,
            key_path=os.path.join(os.path.dirname(journal_path), "journal.key"),
            registry=registry, project_id=PROJECT_ID, protocol=PROTOCOL)


# ---------------------------------------------------------------------------
# Crash recovery
# ---------------------------------------------------------------------------

def test_recovery_live_prepared_transaction_preserved(tmp_path):
    """N-04 / C4-C: constructing a second TA instance does NOT abort a
    genuinely live PREPARED transaction. A recent (within lease) PREPARED
    transaction is presumed live and left untouched."""
    registry, _ = _make_registry(tmp_path, production_mode=False)
    token, token_hash, ctx, _ = _issue_context(registry)
    token_hash = hashlib.sha256(token).hexdigest()
    ta, journal_path = _make_ta(tmp_path, registry)
    txn_id = token_hash
    ta.ta_begin(txn_id, _ctx_bindings(ctx, token_hash))
    ta.ta_prepare(txn_id)
    # Note: never consumed in the registry (still ISSUED_PENDING).

    # Reconstructing the coordinator triggers recovery. Since the PREPARED
    # transaction is recent (within the 60s lease), it is presumed live and
    # left untouched — NOT aborted.
    ta2 = ta_mod.TransactionAuthority(
        journal_path=journal_path,
        key_path=os.path.join(os.path.dirname(journal_path), "journal.key"),
        registry=registry, project_id=PROJECT_ID, protocol=PROTOCOL)
    assert ta2.status(txn_id) == ta_mod.TXN_STATUS_PREPARED
    # Registry entry remains ISSUED_PENDING (not consumed by recovery).
    entry = registry.find_context_entry(token_hash)
    assert entry["state"] == "ISSUED_PENDING"


def test_recovery_stale_prepared_transaction_safely_aborted(tmp_path):
    """A non-terminal transaction outside the recovery lease (older than
    _RECOVERY_LEASE_SECONDS) is safely aborted on recovery."""
    registry, _ = _make_registry(tmp_path, production_mode=False)
    token, token_hash, ctx, _ = _issue_context(registry)
    token_hash = hashlib.sha256(token).hexdigest()
    ta, journal_path = _make_ta(tmp_path, registry)
    txn_id = token_hash
    ta.ta_begin(txn_id, _ctx_bindings(ctx, token_hash))
    ta.ta_prepare(txn_id)

    # Backdate the journal record's timestamp to simulate a stale transaction
    # owned by a dead process (outside the recovery lease).
    import json as _json
    with open(journal_path, "r", encoding="utf-8") as f:
        journal = _json.load(f)
    from datetime import datetime, timezone, timedelta
    old_ts = (datetime.now(timezone.utc) - timedelta(seconds=120)).strftime(
        "%Y-%m-%dT%H:%M:%SZ")
    for rec in journal["body"]["records"]:
        rec["timestamp"] = old_ts
    # Recompute HMAC over the modified body.
    from d9_attestation import _canonical_bytes
    import hmac as _hmac
    body_bytes = _canonical_bytes(journal["body"])
    mac = _hmac.new(
        open(os.path.join(os.path.dirname(journal_path), "journal.key"),
             "rb").read(), body_bytes, hashlib.sha256).hexdigest()
    journal["hmac_sha256"] = mac
    with open(journal_path, "w", encoding="utf-8") as f:
        _json.dump(journal, f)

    # Reconstructing triggers recovery: stale PREPARED transaction -> ABORTED.
    ta2 = ta_mod.TransactionAuthority(
        journal_path=journal_path,
        key_path=os.path.join(os.path.dirname(journal_path), "journal.key"),
        registry=registry, project_id=PROJECT_ID, protocol=PROTOCOL)
    assert ta2.status(txn_id) == ta_mod.TXN_STATUS_ABORTED


def test_recovery_claim_before_committed_fails_closed(tmp_path):
    registry, _ = _make_registry(tmp_path, production_mode=False)
    token, token_hash, ctx, _ = _issue_context(registry)  # ISSUED_PENDING for token_hash
    ta, journal_path = _make_ta(tmp_path, registry)
    # Bind the transaction identity to the registry attestation_id (token hash)
    # so recovery can correlate journal records with durable registry entries.
    txn_id = token_hash
    ta.ta_begin(txn_id, _ctx_bindings(ctx, token_hash))
    ta.ta_prepare(txn_id)
    # Manually consume in the registry WITHOUT ta_commit: claim happened,
    # journal has no COMMITTED -> ambiguous claim-before-COMMITTED.
    stored = registry.find_context_entry(token_hash)
    expected_digest = stored["issuance_digest"]
    registry.consume_context(token_hash, expected_issuance_digest=expected_digest)
    assert registry.find_context_entry(token_hash)["state"] == "CONSUMED"

    # Reconstructing must fail closed (unresolvable ambiguous state).
    with pytest.raises(ta_mod.TransactionRecoveryRequired):
        ta_mod.TransactionAuthority(
            journal_path=journal_path,
            key_path=os.path.join(os.path.dirname(journal_path), "journal.key"),
            registry=registry, project_id=PROJECT_ID, protocol=PROTOCOL)


# ---------------------------------------------------------------------------
# External checkpoint: production requires it (registry fails closed)
# ---------------------------------------------------------------------------

def test_production_registry_requires_external_checkpoint(tmp_path):
    registry_dir = str(tmp_path / "registry")
    os.makedirs(registry_dir, exist_ok=True)
    state_path = os.path.join(registry_dir, "replay_registry.json")
    key_path = os.path.join(registry_dir, "replay_registry.key")
    with open(key_path, "wb") as f:
        f.write(secrets.token_bytes(32))
    with open(os.path.join(registry_dir, "reviewer_mapping_sha256"), "w") as f:
        f.write(hashlib.sha256(secrets.token_bytes(32)).hexdigest())
    # production_mode=True but external_checkpoint=None -> fail closed.
    with pytest.raises(ReplayRegistryNotProvisioned):
        DurableReplayRegistry(
            state_path=state_path, key_path=key_path,
            project_id=PROJECT_ID, protocol=PROTOCOL,
            reviewer_mapping_sha256="0" * 64,
            create_if_absent=True, production_mode=True,
            external_checkpoint=None)
