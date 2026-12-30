"""
test_execution_context.py — V14 ExecutionContext state machine tests.

V14 STATE MACHINE: UNISSUED → ISSUED_PENDING → CONSUMED

Tests that:
  * build_execution_context() does NOT consume (creates ISSUED_PENDING only)
  * validate_execution_context() is non-consuming (checks durable record)
  * consume_context_durable() is the single atomic one-time-use claim
  * First valid use succeeds exactly once
  * Second use fails (replay)
  * Direct _ExecutionContext construction cannot pass (no durable record)
  * object.__new__ allocation cannot pass
  * Attribute injection cannot pass
  * Forged/arbitrary token cannot pass
  * Stale/expired/wrong-series/wrong-protocol/wrong-release/wrong-scope rejected
  * Missing durable replay state fails closed
  * Invalid evidence does not create accepted claim
  * Two concurrent uses cannot both succeed

All keys and trust material are DISPOSABLE synthetic test fixtures generated
at runtime. They are NEVER provisioned as production trust material.
"""

import base64
import hashlib
import json
import os
import sys
import tempfile
import threading
from datetime import datetime, timezone, timedelta
from pathlib import Path

import pytest
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization

CODE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "code")
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import run_ac11_confirmatory as rac
from d9_attestation import DurableReplayRegistry

PROTOCOL_IDENTITY = "v1.4.0-AC11"
RELEASE_IDENTITY = "AC11_RELEASE_MANIFEST_v1.4.0-AC11"
PROJECT_ID = "AC-11"
OWNER_ENVELOPE_SCHEMA = "ac11-production-authorization-envelope-v1"
PSS_SALT_LENGTH = padding.PSS.DIGEST_LENGTH


# ---------------------------------------------------------------------------
# Key helpers
# ---------------------------------------------------------------------------

def generate_rsa_keypair():
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public_key = private_key.public_key()
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    ).decode("utf-8")
    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode("utf-8")
    return private_key, private_pem, public_pem


def compute_fingerprint(public_key_pem: str) -> str:
    key_obj = serialization.load_pem_public_key(public_key_pem.encode("utf-8"))
    der = key_obj.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    return hashlib.sha256(der).hexdigest().lower()


def sign_data(private_key, data: bytes) -> str:
    signature = private_key.sign(
        data,
        padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=PSS_SALT_LENGTH),
        hashes.SHA256(),
    )
    return base64.b64encode(signature).decode("ascii")


def sign_data_pkcs1v15(private_key, data: bytes) -> str:
    """Sign with RSA-PKCS#1-v1.5/SHA-256 (production padding, matches
    trust_bootstrap.py / bootstrap_launcher.ps1 which target .NET 4.8 where
    PSS is unavailable)."""
    signature = private_key.sign(
        data,
        padding.PKCS1v15(),
        hashes.SHA256(),
    )
    return base64.b64encode(signature).decode("ascii")


def sign_report(private_key, report: dict) -> str:
    report_bytes = rac._canonical_report_bytes(report)
    signature = private_key.sign(
        report_bytes,
        padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=PSS_SALT_LENGTH),
        hashes.SHA256(),
    )
    return base64.b64encode(signature).decode("ascii")


def canonical_bytes(obj: dict) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def write_json(path: str, obj: dict):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, sort_keys=True)


def create_test_release_manifest(tmp_path: Path) -> str:
    manifest_path = str(tmp_path / "AC11_RELEASE_MANIFEST_v1.4.0-AC11.json")
    write_json(manifest_path, {
        "identity": RELEASE_IDENTITY,
        "version": "v1.4.0-AC11",
        "runner_identity": "run_ac11_confirmatory.py",
        "created_utc": "2026-12-12T00:00:00Z",
    })
    return manifest_path


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def clean_env(monkeypatch):
    for key in list(os.environ.keys()):
        if key.startswith("AC11_"):
            monkeypatch.delenv(key, raising=False)
    # Test mode: _load_context_replay_registry() uses disposable fixtures
    # (no external checkpoint required). AC11_TEST_MODE is intentionally not
    # honored by the production loader; test mode is selected explicitly via
    # AC11_CONTEXT_REPLAY_REGISTRY_PRODUCTION_MODE=false.
    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PRODUCTION_MODE", "false")
    yield


@pytest.fixture
def context_replay_registry_dir(tmp_path: Path) -> str:
    """Create a DurableReplayRegistry directory for context tokens (V14 schema).

    Pre-creates the HMAC key, state file, and high-water file so that
    _load_context_replay_registry() (create_if_absent=False) can load them.
    V17: Also provisions reviewer_mapping_sha256 and
    checkpoint_provider_fingerprint files required by production mode.
    """
    import hmac as hmac_mod
    registry_dir = str(tmp_path / "context_replay_registry")
    os.makedirs(registry_dir, exist_ok=True)
    key_path = os.path.join(registry_dir, "context_replay_registry.key")
    state_path = os.path.join(registry_dir, "context_replay_registry.json")
    # _load_context_replay_registry() defaults highwater to state_path + ".highwater.json"
    hw_path = state_path + ".highwater.json"

    with open(key_path, "wb") as f:
        f.write(os.urandom(32))
    key = open(key_path, "rb").read()

    # Provision reviewer_mapping_sha256 (disposable test value).
    reviewer_mapping_sha256 = hashlib.sha256(os.urandom(32)).hexdigest()
    with open(os.path.join(registry_dir, "reviewer_mapping_sha256"), "w") as f:
        f.write(reviewer_mapping_sha256)

    # Provision checkpoint_provider_fingerprint (disposable test value).
    checkpoint_fingerprint = hashlib.sha256(os.urandom(32)).hexdigest()
    with open(os.path.join(registry_dir, "checkpoint_provider_fingerprint"), "w") as f:
        f.write(checkpoint_fingerprint)

    state = {
        "schema": "ac11-d9-durable-replay-registry-v2",
        "schema_generation": 2,
        "header": {
            "project_id": PROJECT_ID,
            "protocol": PROTOCOL_IDENTITY,
            "reviewer_mapping_sha256": reviewer_mapping_sha256,
        },
        "generation": 0,
        "accepted_count": 0,
        "accepted": [],
    }
    body = canonical_bytes(state)
    mac = hmac_mod.new(key, body, hashlib.sha256).hexdigest()
    write_json(state_path, {"body": state, "hmac_sha256": mac})

    hw = {"counter": 0, "generation": 0}
    hw_body = canonical_bytes(hw)
    hw_mac = hmac_mod.new(key, hw_body, hashlib.sha256).hexdigest()
    write_json(hw_path, {"body": hw, "hmac_sha256": hw_mac})

    return registry_dir


@pytest.fixture
def context_replay_registry(context_replay_registry_dir: str):
    """Create a fresh DurableReplayRegistry for context tokens."""
    state_path = os.path.join(context_replay_registry_dir,
                              "context_replay_registry.json")
    # _load_context_replay_registry() defaults highwater to state_path + ".highwater.json"
    hw_path = state_path + ".highwater.json"
    key_path = os.path.join(context_replay_registry_dir,
                            "context_replay_registry.key")
    # Read provisioned reviewer_mapping_sha256 (not "0"*64).
    with open(os.path.join(context_replay_registry_dir, "reviewer_mapping_sha256")) as f:
        _rm_sha256 = f.read().strip()
    return DurableReplayRegistry(
        state_path=state_path,
        key_path=key_path,
        project_id=PROJECT_ID,
        protocol=PROTOCOL_IDENTITY,
        reviewer_mapping_sha256=_rm_sha256,
        highwater_path=hw_path,
        create_if_absent=True,
          # Test mode: SyntheticExternalCheckpoint allowed
        external_checkpoint=None,
        checkpoint_provider_fingerprint=None,
    )


# ---------------------------------------------------------------------------
# full_trust_chain fixture (for build_execution_context tests)
# ---------------------------------------------------------------------------

@pytest.fixture
def full_trust_chain(tmp_path: Path) -> dict:
    """Build a complete V14 synthetic trust chain for build_execution_context.

    Returns dict with: manifest_path, release_hash, bootstrap_dir, root_dir,
    trust_anchor_dir, governance_dir, reviewer_dir, gov_owner_priv, root_priv,
    reviewer_priv, reviewer_key_id.
    """
    # --- Layer 0: Trust Anchor ---
    anchor_dir = str(tmp_path / "trust_anchor")
    os.makedirs(anchor_dir, exist_ok=True)
    root_priv, _, root_public_pem = generate_rsa_keypair()
    root_fp = compute_fingerprint(root_public_pem)
    anchor = {
        "schema": "ac11-trust-anchor-v1",
        "key_id": "root-owner-key-2026",
        "public_key_pem": root_public_pem,
        "fingerprint": root_fp,
        "policy_version": "v1",
    }
    write_json(os.path.join(anchor_dir, "trust_anchor.json"), anchor)
    with open(os.path.join(anchor_dir, "_root_private.pem"), "w") as f:
        f.write(root_priv.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()).decode("utf-8"))

    # --- Layer 1: Root Trust (signed by root key, has bootstrap key) ---
    root_dir = str(tmp_path / "root_trust")
    os.makedirs(root_dir, exist_ok=True)
    bootstrap_priv, _, bootstrap_public_pem = generate_rsa_keypair()
    bootstrap_fp = compute_fingerprint(bootstrap_public_pem)
    root_trust = {
        "schema": "ac11-root-trust-v1",
        "key_id": "bootstrap-verification-key-2026",
        "public_key_pem": bootstrap_public_pem,
        "fingerprint": bootstrap_fp,
    }
    payload = canonical_bytes({k: v for k, v in root_trust.items()
                               if k != "signature"})
    root_trust["signature"] = sign_data_pkcs1v15(root_priv, payload)
    write_json(os.path.join(root_dir, "root_trust.json"), root_trust)
    with open(os.path.join(root_dir, "_bootstrap_private.pem"), "w") as f:
        f.write(bootstrap_priv.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()).decode("utf-8"))

    # --- Layer 2: Bootstrap Trust (signed by bootstrap key) ---
    bootstrap_dir = str(tmp_path / "bootstrap_trust")
    os.makedirs(bootstrap_dir, exist_ok=True)

    # --- Layer 3: Owner Trust (referenced by bootstrap bundle) ---
    owner_dir = str(tmp_path / "owner_trust")
    os.makedirs(owner_dir, exist_ok=True)
    owner_priv, _, owner_public_pem = generate_rsa_keypair()
    owner_fp = compute_fingerprint(owner_public_pem)
    owner_pin = {
        "key_id": "owner-authorization-test-2026",
        "public_key_pem": owner_public_pem,
        "fingerprint": owner_fp,
    }
    write_json(os.path.join(owner_dir, "owner_pin.json"), owner_pin)

    # Release manifest
    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

    # Signed authorization envelope
    envelope = {
        "schema": OWNER_ENVELOPE_SCHEMA,
        "project": PROJECT_ID,
        "protocol": PROTOCOL_IDENTITY,
        "release_sha256": release_hash,
        "release_identity": RELEASE_IDENTITY,
        "d9": "APPROVED",
        "stop": "CLEARED",
        "research_status": "RELEASED",
        "can_run_confirmatory": "ALLOW",
        "issuance_time": "2026-12-12T00:00:00Z",
        "expiry": "2027-12-13T00:00:00Z",
    }
    payload = canonical_bytes({k: v for k, v in envelope.items()
                               if k != "signature"})
    envelope["signature"] = sign_data(owner_priv, payload)
    write_json(os.path.join(owner_dir, "authorization_envelope.json"), envelope)

    # Bootstrap trust referencing owner_dir, signed by bootstrap key
    bootstrap_trust = {
        "schema": "ac11-bootstrap-trust-v1",
        "key_id": "bootstrap-verification-key-2026",
        "public_key_pem": bootstrap_public_pem,
        "fingerprint": bootstrap_fp,
        "python_launcher_sha256": "0" * 64,
        "ps_launcher_sha256": "0" * 64,
        "manifest_sha256": "0" * 64,
        "module_sha256": {},
        "gate_relative_path": "gate/experiment_gate.py",
        "gate_sha256": "0" * 64,
        "python_exe_sha256": "0" * 64,
        "owner_trust_dir": owner_dir,
    }
    payload = canonical_bytes({k: v for k, v in bootstrap_trust.items()
                               if k != "signature"})
    bootstrap_trust["signature"] = sign_data_pkcs1v15(bootstrap_priv, payload)
    write_json(os.path.join(bootstrap_dir, "bootstrap_trust.json"), bootstrap_trust)

    # --- Governance trust dir ---
    gov_dir = str(tmp_path / "governance_trust")
    os.makedirs(gov_dir, exist_ok=True)

    # Single governance keypair: signs both head checkpoint and governance report
    gov_priv, _, gov_public_pem = generate_rsa_keypair()
    gov_fp = compute_fingerprint(gov_public_pem)

    # Issuer keys: first issuer uses the governance key
    gov_issuer_keys = {
        "gov-owner-key-2026": {
            "public_key_pem": gov_public_pem,
            "record_types": ["RESEARCH_STATUS", "CAN_RUN_CONFIRMATORY",
                             "D9", "STOP"],
        }
    }
    for rt in ["D9", "STOP", "RESEARCH_STATUS", "CAN_RUN_CONFIRMATORY"]:
        if rt != "RESEARCH_STATUS":
            _, _, pub = generate_rsa_keypair()
            gov_issuer_keys[f"gov-issuer-{rt.lower()}-2026"] = {
                "public_key_pem": pub, "record_types": [rt]}
    write_json(os.path.join(gov_dir, "issuer_keys.json"), gov_issuer_keys)
    write_json(os.path.join(gov_dir, "governance_events.json"), [])

    # Head checkpoint signed by governance key
    gov_head = {
        "project": PROJECT_ID, "protocol": PROTOCOL_IDENTITY,
        "release_identity": RELEASE_IDENTITY,
        "head_hash": "0" * 64,
        "issuer_key_id": "gov-owner-key-2026",
    }
    gpayload = canonical_bytes({k: v for k, v in gov_head.items()
                                if k != "signature"})
    gov_head["signature"] = sign_data(gov_priv, gpayload)
    write_json(os.path.join(gov_dir, "head_checkpoint.json"), gov_head)

    gov_scope = {"project": PROJECT_ID, "protocol": PROTOCOL_IDENTITY,
                 "release_identity": RELEASE_IDENTITY}
    write_json(os.path.join(gov_dir, "governance_scope.json"), gov_scope)

    # Trust anchor pins the governance public key
    gov_anchor = {"key_id": "gov-owner-key-2026",
                  "public_key_pem": gov_public_pem,
                  "fingerprint": gov_fp,
                  "policy_version": "v1"}
    write_json(os.path.join(gov_dir, "trust_anchor.json"), gov_anchor)

    # --- Reviewer trust dir ---
    reviewer_dir = str(tmp_path / "reviewer_trust")
    os.makedirs(reviewer_dir, exist_ok=True)
    reviewer_priv, _, reviewer_public_pem = generate_rsa_keypair()
    reviewer_fp = compute_fingerprint(reviewer_public_pem)
    reviewer_key_id = "d9-reviewer-test-2026"
    reviewer_keys = {
        reviewer_key_id: {
            "public_key_pem": reviewer_public_pem,
            "reviewer_identity": "Test Reviewer 2026",
            "record_types": ["D9"],
        }
    }
    write_json(os.path.join(reviewer_dir, "reviewer_keys.json"), reviewer_keys)
    # Write reviewer_keys.json with canonical (no-indent) serialization so the
    # pin hash matches the file bytes exactly.
    mapping_bytes = json.dumps(reviewer_keys, sort_keys=True,
                               separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    mapping_path = os.path.join(reviewer_dir, "reviewer_keys.json")
    with open(mapping_path, "wb") as f:
        f.write(mapping_bytes)
    reviewer_pin = {
        "reviewer_mapping_sha256": hashlib.sha256(mapping_bytes).hexdigest().lower(),
    }
    write_json(os.path.join(reviewer_dir, "reviewer_keys_pin.json"), reviewer_pin)

    return {
        "manifest_path": manifest_path,
        "release_hash": release_hash,
        "bootstrap_dir": bootstrap_dir,
        "root_dir": root_dir,
        "trust_anchor_dir": anchor_dir,
        "governance_dir": gov_dir,
        "reviewer_dir": reviewer_dir,
        "gov_owner_priv": gov_priv,
        "root_priv": root_priv,
        "bootstrap_priv": bootstrap_priv,
        "reviewer_priv": reviewer_priv,
        "reviewer_key_id": reviewer_key_id,
        "owner_priv": owner_priv,
    }


# ---------------------------------------------------------------------------
# V14-03.1: No public constructor alias
# ---------------------------------------------------------------------------

def test_no_public_constructor_alias():
    """V14-03.1: There must be no public ExecutionContext alias."""
    assert not hasattr(rac, 'ExecutionContext'), \
        "Public ExecutionContext alias must not exist"


# ---------------------------------------------------------------------------
# V14-03.2: Builder does NOT consume (creates ISSUED_PENDING only)
# ---------------------------------------------------------------------------

def test_builder_issued_context_not_consumed(
        clean_env, monkeypatch, tmp_path, context_replay_registry_dir, context_replay_registry,
        full_trust_chain):
    """V14-03.2: build_execution_context() must create an ISSUED_PENDING
    record but NOT consume the execution claim."""
    manifest_path = full_trust_chain["manifest_path"]
    release_hash = full_trust_chain["release_hash"]

    monkeypatch.setenv("AC11_TRUST_ANCHOR_DIR", full_trust_chain["trust_anchor_dir"])
    monkeypatch.setenv("AC11_BOOTSTRAP_TRUST_DIR", full_trust_chain["bootstrap_dir"])
    monkeypatch.setenv("AC11_ROOT_TRUST_DIR", full_trust_chain["root_dir"])
    monkeypatch.setenv("AC11_GOVERNANCE_TRUST_DIR", full_trust_chain["governance_dir"])
    monkeypatch.setenv("AC11_REVIEWER_TRUST_DIR", full_trust_chain["reviewer_dir"])
    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH",
                       os.path.join(context_replay_registry_dir,
                                    "context_replay_registry.json"))

    gov_priv = full_trust_chain["gov_owner_priv"]
    root_priv = full_trust_chain["root_priv"]
    reviewer_priv = full_trust_chain["reviewer_priv"]
    reviewer_key_id = full_trust_chain["reviewer_key_id"]

    gov_report = {"authorized": True, "kind": "governance",
                  "head_hash": "h", "event_count": 1}
    gov_sig = sign_report(gov_priv, gov_report)
    lock_report = {"lock_verified": True, "owner_approval_verified": True,
                   "kind": "lock", "lock_identity": "test",
                   "runner_sha256": "test",
                   "release_manifest_file_sha256": "test",
                   "execution_authorized": True}
    lock_sig = sign_report(full_trust_chain["bootstrap_priv"], lock_report)
    gate_report = {"authorized": True, "kind": "gate",
                   "gate_sha256": "fake", "gate_identity": "test"}
    gate_sig = sign_report(full_trust_chain["bootstrap_priv"], gate_report)
    d9_report = {"execution_approval": True, "kind": "d9",
                 "attestation_id": "test", "reviewer_key_id": reviewer_key_id,
                 "reviewer_fingerprint": "test", "review_result": "APPROVED",
                 "package_sha256": "test", "release_manifest_digest": "test",
                 "attestation_hash": "test"}
    d9_sig = sign_report(reviewer_priv, d9_report)

    ctx = rac.build_execution_context(
        governance_verification=gov_report,
        governance_signature=gov_sig,
        lock_report=lock_report,
        lock_signature=lock_sig,
        gate_auth=gate_report,
        gate_signature=gate_sig,
        gate_verified_bytes_sha256="fake",
        d9_report=d9_report,
        d9_signature=d9_sig,
        release_manifest_path=manifest_path,
        series="confirm_A",
        protocol=PROTOCOL_IDENTITY,
        scope="confirmatory",
        registry=context_replay_registry,
    )

    # Context must NOT be consumed after building
    assert not ctx.is_consumed(), "Builder must not consume the context"


# ---------------------------------------------------------------------------
# V14-03.3: validate_execution_context is non-consuming
# ---------------------------------------------------------------------------

def test_validate_non_consuming(
        clean_env, monkeypatch, tmp_path, context_replay_registry_dir, context_replay_registry,
        full_trust_chain):
    """V14-03.3: validate_execution_context() must be non-consuming — it
    validates but does not transition to CONSUMED. Consumption is a
    separate step via consume_context_durable()."""
    manifest_path = full_trust_chain["manifest_path"]
    release_hash = full_trust_chain["release_hash"]

    monkeypatch.setenv("AC11_TRUST_ANCHOR_DIR", full_trust_chain["trust_anchor_dir"])
    monkeypatch.setenv("AC11_BOOTSTRAP_TRUST_DIR", full_trust_chain["bootstrap_dir"])
    monkeypatch.setenv("AC11_ROOT_TRUST_DIR", full_trust_chain["root_dir"])
    monkeypatch.setenv("AC11_GOVERNANCE_TRUST_DIR", full_trust_chain["governance_dir"])
    monkeypatch.setenv("AC11_REVIEWER_TRUST_DIR", full_trust_chain["reviewer_dir"])
    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH",
                       os.path.join(context_replay_registry_dir,
                                    "context_replay_registry.json"))

    gov_priv = full_trust_chain["gov_owner_priv"]
    root_priv = full_trust_chain["root_priv"]
    reviewer_priv = full_trust_chain["reviewer_priv"]
    reviewer_key_id = full_trust_chain["reviewer_key_id"]

    gov_report = {"authorized": True, "kind": "governance",
                  "head_hash": "h", "event_count": 1}
    gov_sig = sign_report(gov_priv, gov_report)
    lock_report = {"lock_verified": True, "owner_approval_verified": True,
                   "kind": "lock", "lock_identity": "test",
                   "runner_sha256": "test",
                   "release_manifest_file_sha256": "test",
                   "execution_authorized": True}
    lock_sig = sign_report(full_trust_chain["bootstrap_priv"], lock_report)
    gate_report = {"authorized": True, "kind": "gate",
                   "gate_sha256": "fake", "gate_identity": "test"}
    gate_sig = sign_report(full_trust_chain["bootstrap_priv"], gate_report)
    d9_report = {"execution_approval": True, "kind": "d9",
                 "attestation_id": "test", "reviewer_key_id": reviewer_key_id,
                 "reviewer_fingerprint": "test", "review_result": "APPROVED",
                 "package_sha256": "test", "release_manifest_digest": "test",
                 "attestation_hash": "test"}
    d9_sig = sign_report(reviewer_priv, d9_report)

    ctx = rac.build_execution_context(
        governance_verification=gov_report,
        governance_signature=gov_sig,
        lock_report=lock_report,
        lock_signature=lock_sig,
        gate_auth=gate_report,
        gate_signature=gate_sig,
        gate_verified_bytes_sha256="fake",
        d9_report=d9_report,
        d9_signature=d9_sig,
        release_manifest_path=manifest_path,
        series="confirm_A",
        protocol=PROTOCOL_IDENTITY,
        scope="confirmatory",
        registry=context_replay_registry,
    )

    # Validation succeeds (non-consuming)
    rac.validate_execution_context(
        ctx,
        expected_series="confirm_A",
        expected_protocol=PROTOCOL_IDENTITY,
        expected_release_hash=release_hash,
        expected_scope="confirmatory",
        registry=context_replay_registry,
        
    )

    # Context must NOT be consumed after validation alone
    assert not ctx.is_consumed(), \
        "Validation must not consume — consumption is a separate step"

    # Now consume explicitly
    rac.consume_context_durable(ctx, registry=context_replay_registry)
    assert ctx.is_consumed(), "Consume must mark the context as consumed"


# ---------------------------------------------------------------------------
# V14-03.4: First consume succeeds, second fails (replay)
# ---------------------------------------------------------------------------

def test_first_consume_succeeds_second_fails(
        clean_env, monkeypatch, tmp_path, context_replay_registry_dir, context_replay_registry,
        full_trust_chain):
    """V14-03.4: The first consume_context_durable() succeeds; the second
    fails with replay. This is the critical one-time-use guarantee."""
    manifest_path = full_trust_chain["manifest_path"]
    release_hash = full_trust_chain["release_hash"]

    monkeypatch.setenv("AC11_TRUST_ANCHOR_DIR", full_trust_chain["trust_anchor_dir"])
    monkeypatch.setenv("AC11_BOOTSTRAP_TRUST_DIR", full_trust_chain["bootstrap_dir"])
    monkeypatch.setenv("AC11_ROOT_TRUST_DIR", full_trust_chain["root_dir"])
    monkeypatch.setenv("AC11_GOVERNANCE_TRUST_DIR", full_trust_chain["governance_dir"])
    monkeypatch.setenv("AC11_REVIEWER_TRUST_DIR", full_trust_chain["reviewer_dir"])
    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH",
                       os.path.join(context_replay_registry_dir,
                                    "context_replay_registry.json"))

    gov_priv = full_trust_chain["gov_owner_priv"]
    root_priv = full_trust_chain["root_priv"]
    reviewer_priv = full_trust_chain["reviewer_priv"]
    reviewer_key_id = full_trust_chain["reviewer_key_id"]

    gov_report = {"authorized": True, "kind": "governance",
                  "head_hash": "h", "event_count": 1}
    gov_sig = sign_report(gov_priv, gov_report)
    lock_report = {"lock_verified": True, "owner_approval_verified": True,
                   "kind": "lock", "lock_identity": "test",
                   "runner_sha256": "test",
                   "release_manifest_file_sha256": "test",
                   "execution_authorized": True}
    lock_sig = sign_report(full_trust_chain["bootstrap_priv"], lock_report)
    gate_report = {"authorized": True, "kind": "gate",
                   "gate_sha256": "fake", "gate_identity": "test"}
    gate_sig = sign_report(full_trust_chain["bootstrap_priv"], gate_report)
    d9_report = {"execution_approval": True, "kind": "d9",
                 "attestation_id": "test", "reviewer_key_id": reviewer_key_id,
                 "reviewer_fingerprint": "test", "review_result": "APPROVED",
                 "package_sha256": "test", "release_manifest_digest": "test",
                 "attestation_hash": "test"}
    d9_sig = sign_report(reviewer_priv, d9_report)

    ctx = rac.build_execution_context(
        governance_verification=gov_report,
        governance_signature=gov_sig,
        lock_report=lock_report,
        lock_signature=lock_sig,
        gate_auth=gate_report,
        gate_signature=gate_sig,
        gate_verified_bytes_sha256="fake",
        d9_report=d9_report,
        d9_signature=d9_sig,
        release_manifest_path=manifest_path,
        series="confirm_A",
        protocol=PROTOCOL_IDENTITY,
        scope="confirmatory",
        registry=context_replay_registry,
    )

    # Validate (non-consuming)
    rac.validate_execution_context(
        ctx,
        expected_series="confirm_A",
        expected_protocol=PROTOCOL_IDENTITY,
        expected_release_hash=release_hash,
        expected_scope="confirmatory",
        registry=context_replay_registry,
        
    )

    # First consume succeeds
    rac.consume_context_durable(ctx, registry=context_replay_registry)
    assert ctx.is_consumed()

    # Second consume fails (replay)
    with pytest.raises(RuntimeError) as excinfo:
        rac.consume_context_durable(ctx, registry=context_replay_registry)
    msg = str(excinfo.value).lower()
    assert "replay" in msg or "consumed" in msg or "fail-closed" in msg


# ---------------------------------------------------------------------------
# V14-03.5: Direct _ExecutionContext construction rejected
# ---------------------------------------------------------------------------

def test_direct_private_constructor_rejected(
        clean_env, monkeypatch, tmp_path, context_replay_registry_dir, context_replay_registry):
    """V14-03.5: Direct _ExecutionContext construction must be rejected by
    validate_execution_context because its token has no durable issuance
    record."""
    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH",
                       os.path.join(context_replay_registry_dir,
                                    "context_replay_registry.json"))

    ctx = rac._ExecutionContext(
        token=b"x" * 32,
        checks_passed=["governance_release_complete", "release_lock_verified",
                       "gate_authenticated", "d9_attestation_valid",
                       "execution_authorized"],
        evidence={"fake": "data"},
        evidence_hashes={"fake": hashlib.sha256(b"fake").hexdigest()},
        issued_at=datetime.now(timezone.utc),
        expires_at=datetime.now(timezone.utc) + timedelta(seconds=300),
        series="confirm_A",
        protocol=PROTOCOL_IDENTITY,
        release_hash=release_hash,
        scope="confirmatory",
    )

    monkeypatch.delenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH", raising=False)
    with pytest.raises(RuntimeError) as excinfo:
        rac.validate_execution_context(
            ctx,
            expected_series="confirm_A",
            expected_protocol=PROTOCOL_IDENTITY,
            expected_release_hash=release_hash,
            expected_scope="confirmatory",
            registry=context_replay_registry,
            
        )
    assert "fail-closed" in str(excinfo.value) or "REJECTED" in str(excinfo.value)


# ---------------------------------------------------------------------------
# V14-03.6: object.__new__ allocation rejected
# ---------------------------------------------------------------------------

def test_object_new_allocation_rejected(
        clean_env, monkeypatch, tmp_path, context_replay_registry_dir, context_replay_registry):
    """V14-03.6: Context created via object.__new__ must be rejected even
    when all slots are set correctly, because its token is not registered
    in the durable registry."""
    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH",
                       os.path.join(context_replay_registry_dir,
                                    "context_replay_registry.json"))

    ctx = object.__new__(rac._ExecutionContext)
    ctx._token = b"y" * 32
    ctx._checks_passed = ["governance_release_complete", "release_lock_verified",
                          "gate_authenticated", "d9_attestation_valid",
                          "execution_authorized"]
    ctx._evidence = {}
    ctx._evidence_hashes = {}
    ctx._issued_at = datetime.now(timezone.utc)
    ctx._expires_at = datetime.now(timezone.utc) + timedelta(seconds=300)
    ctx._series = "confirm_A"
    ctx._protocol = PROTOCOL_IDENTITY
    ctx._release_hash = release_hash
    ctx._scope = "confirmatory"
    ctx._consumed = False
    ctx._sealed = True

    with pytest.raises(RuntimeError):
        rac.validate_execution_context(
            ctx,
            expected_series="confirm_A",
            expected_protocol=PROTOCOL_IDENTITY,
            expected_release_hash=release_hash,
            expected_scope="confirmatory",
            registry=context_replay_registry,
            
        )


# ---------------------------------------------------------------------------
# V14-03.7: Attribute injection rejected
# ---------------------------------------------------------------------------

def test_attribute_injection_rejected(
        clean_env, monkeypatch, tmp_path, context_replay_registry_dir, context_replay_registry):
    """V14-03.7: Context with injected attributes must be rejected.
    __slots__ prevents arbitrary attribute injection, which is defense in
    depth (not the primary security boundary)."""
    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH",
                       os.path.join(context_replay_registry_dir,
                                    "context_replay_registry.json"))

    ctx = rac._ExecutionContext(
        token=b"z" * 32,
        checks_passed=["governance_release_complete", "release_lock_verified",
                       "gate_authenticated", "d9_attestation_valid",
                       "execution_authorized"],
        evidence={},
        evidence_hashes={},
        issued_at=datetime.now(timezone.utc),
        expires_at=datetime.now(timezone.utc) + timedelta(seconds=300),
        series="confirm_A",
        protocol=PROTOCOL_IDENTITY,
        release_hash=release_hash,
        scope="confirmatory",
    )

    # __slots__ prevents arbitrary attribute injection
    with pytest.raises((AttributeError, RuntimeError)):
        ctx._injected_attr = "malicious"
        rac.validate_execution_context(
            ctx,
            expected_series="confirm_A",
            expected_protocol=PROTOCOL_IDENTITY,
            expected_release_hash=release_hash,
            expected_scope="confirmatory",
        )


# ---------------------------------------------------------------------------
# V14-03.8: Attacker-selected token rejected
# ---------------------------------------------------------------------------

def test_attacker_selected_token_rejected(
        clean_env, monkeypatch, tmp_path, context_replay_registry_dir, context_replay_registry):
    """V14-03.8: Context with attacker-selected token must be rejected because
    it's not registered in the durable registry."""
    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH",
                       os.path.join(context_replay_registry_dir,
                                    "context_replay_registry.json"))

    ctx = rac._ExecutionContext(
        token=b"attacker_token_32_bytes!!",
        checks_passed=["governance_release_complete", "release_lock_verified",
                       "gate_authenticated", "d9_attestation_valid",
                       "execution_authorized"],
        evidence={},
        evidence_hashes={},
        issued_at=datetime.now(timezone.utc),
        expires_at=datetime.now(timezone.utc) + timedelta(seconds=300),
        series="confirm_A",
        protocol=PROTOCOL_IDENTITY,
        release_hash=release_hash,
        scope="confirmatory",
    )

    with pytest.raises(RuntimeError):
        rac.validate_execution_context(
            ctx,
            expected_series="confirm_A",
            expected_protocol=PROTOCOL_IDENTITY,
            expected_release_hash=release_hash,
            expected_scope="confirmatory",
            registry=context_replay_registry,
            
        )


# ---------------------------------------------------------------------------
# V14-03.9: Self-generated evidence hashes rejected
# ---------------------------------------------------------------------------

def test_self_generated_evidence_hashes_rejected(
        clean_env, monkeypatch, tmp_path, context_replay_registry_dir, context_replay_registry):
    """V14-03.9: Context with attacker-generated evidence hashes must be
    rejected because validate_execution_context re-computes hashes from
    the actual evidence and compares."""
    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH",
                       os.path.join(context_replay_registry_dir,
                                    "context_replay_registry.json"))

    ctx = rac._ExecutionContext(
        token=b"w" * 32,
        checks_passed=["governance_release_complete", "release_lock_verified",
                       "gate_authenticated", "d9_attestation_valid",
                       "execution_authorized"],
        evidence={"governance_report": {"authorized": True}},
        evidence_hashes={"governance_report": "attacker_generated_hash"},
        issued_at=datetime.now(timezone.utc),
        expires_at=datetime.now(timezone.utc) + timedelta(seconds=300),
        series="confirm_A",
        protocol=PROTOCOL_IDENTITY,
        release_hash=release_hash,
        scope="confirmatory",
    )

    with pytest.raises(RuntimeError) as excinfo:
        rac.validate_execution_context(
            ctx,
            expected_series="confirm_A",
            expected_protocol=PROTOCOL_IDENTITY,
            expected_release_hash=release_hash,
            expected_scope="confirmatory",
            registry=context_replay_registry,
            
        )
    assert "hash mismatch" in str(excinfo.value)


# ---------------------------------------------------------------------------
# V14-03.10: Expired context rejected
# ---------------------------------------------------------------------------

def test_expired_context_rejected(clean_env, monkeypatch, tmp_path,
                                   context_replay_registry_dir, context_replay_registry):
    """V14-03.10: An expired context must be rejected."""
    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH",
                       os.path.join(context_replay_registry_dir,
                                    "context_replay_registry.json"))

    ctx = rac._ExecutionContext(
        token=b"e" * 32,
        checks_passed=["governance_release_complete", "release_lock_verified",
                       "gate_authenticated", "d9_attestation_valid",
                       "execution_authorized"],
        evidence={},
        evidence_hashes={},
        issued_at=datetime.now(timezone.utc) - timedelta(hours=1),
        expires_at=datetime.now(timezone.utc) - timedelta(minutes=30),
        series="confirm_A",
        protocol=PROTOCOL_IDENTITY,
        release_hash=release_hash,
        scope="confirmatory",
    )

    with pytest.raises(RuntimeError) as excinfo:
        rac.validate_execution_context(
            ctx,
            expected_series="confirm_A",
            expected_protocol=PROTOCOL_IDENTITY,
            expected_release_hash=release_hash,
            expected_scope="confirmatory",
            registry=context_replay_registry,
            
        )
    assert "expired" in str(excinfo.value).lower()


# ---------------------------------------------------------------------------
# V14-03.11: Wrong series rejected
# ---------------------------------------------------------------------------

def test_wrong_series_rejected(clean_env, monkeypatch, tmp_path,
                                context_replay_registry_dir, context_replay_registry):
    """V14-03.11: Context for a different series must be rejected."""
    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH",
                       os.path.join(context_replay_registry_dir,
                                    "context_replay_registry.json"))

    ctx = rac._ExecutionContext(
        token=b"s" * 32,
        checks_passed=["governance_release_complete", "release_lock_verified",
                       "gate_authenticated", "d9_attestation_valid",
                       "execution_authorized"],
        evidence={},
        evidence_hashes={},
        issued_at=datetime.now(timezone.utc),
        expires_at=datetime.now(timezone.utc) + timedelta(seconds=300),
        series="WRONG_SERIES",
        protocol=PROTOCOL_IDENTITY,
        release_hash=release_hash,
        scope="confirmatory",
    )

    with pytest.raises(RuntimeError):
        rac.validate_execution_context(
            ctx,
            expected_series="confirm_A",
            expected_protocol=PROTOCOL_IDENTITY,
            expected_release_hash=release_hash,
            expected_scope="confirmatory",
            registry=context_replay_registry,
            
        )


# ---------------------------------------------------------------------------
# V14-03.12: Wrong protocol rejected
# ---------------------------------------------------------------------------

def test_wrong_protocol_rejected(clean_env, monkeypatch, tmp_path,
                                  context_replay_registry_dir, context_replay_registry):
    """V14-03.12: Context for a different protocol must be rejected."""
    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH",
                       os.path.join(context_replay_registry_dir,
                                    "context_replay_registry.json"))

    ctx = rac._ExecutionContext(
        token=b"p" * 32,
        checks_passed=["governance_release_complete", "release_lock_verified",
                       "gate_authenticated", "d9_attestation_valid",
                       "execution_authorized"],
        evidence={},
        evidence_hashes={},
        issued_at=datetime.now(timezone.utc),
        expires_at=datetime.now(timezone.utc) + timedelta(seconds=300),
        series="confirm_A",
        protocol="WRONG_PROTOCOL",
        release_hash=release_hash,
        scope="confirmatory",
    )

    with pytest.raises(RuntimeError):
        rac.validate_execution_context(
            ctx,
            expected_series="confirm_A",
            expected_protocol=PROTOCOL_IDENTITY,
            expected_release_hash=release_hash,
            expected_scope="confirmatory",
            registry=context_replay_registry,
            
        )


# ---------------------------------------------------------------------------
# V14-03.13: Wrong release hash rejected
# ---------------------------------------------------------------------------

def test_wrong_release_hash_rejected(clean_env, monkeypatch, tmp_path,
                                      context_replay_registry_dir, context_replay_registry):
    """V14-03.13: Context for a different release hash must be rejected."""
    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH",
                       os.path.join(context_replay_registry_dir,
                                    "context_replay_registry.json"))

    ctx = rac._ExecutionContext(
        token=b"r" * 32,
        checks_passed=["governance_release_complete", "release_lock_verified",
                       "gate_authenticated", "d9_attestation_valid",
                       "execution_authorized"],
        evidence={},
        evidence_hashes={},
        issued_at=datetime.now(timezone.utc),
        expires_at=datetime.now(timezone.utc) + timedelta(seconds=300),
        series="confirm_A",
        protocol=PROTOCOL_IDENTITY,
        release_hash="0" * 64,  # Wrong release hash
        scope="confirmatory",
    )

    with pytest.raises(RuntimeError):
        rac.validate_execution_context(
            ctx,
            expected_series="confirm_A",
            expected_protocol=PROTOCOL_IDENTITY,
            expected_release_hash=release_hash,
            expected_scope="confirmatory",
            registry=context_replay_registry,
            
        )


# ---------------------------------------------------------------------------
# V14-03.14: Wrong scope rejected
# ---------------------------------------------------------------------------

def test_wrong_scope_rejected(clean_env, monkeypatch, tmp_path,
                               context_replay_registry_dir, context_replay_registry):
    """V14-03.14: Context for a different scope must be rejected."""
    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH",
                       os.path.join(context_replay_registry_dir,
                                    "context_replay_registry.json"))

    ctx = rac._ExecutionContext(
        token=b"c" * 32,
        checks_passed=["governance_release_complete", "release_lock_verified",
                       "gate_authenticated", "d9_attestation_valid",
                       "execution_authorized"],
        evidence={},
        evidence_hashes={},
        issued_at=datetime.now(timezone.utc),
        expires_at=datetime.now(timezone.utc) + timedelta(seconds=300),
        series="confirm_A",
        protocol=PROTOCOL_IDENTITY,
        release_hash=release_hash,
        scope="WRONG_SCOPE",
    )

    with pytest.raises(RuntimeError):
        rac.validate_execution_context(
            ctx,
            expected_series="confirm_A",
            expected_protocol=PROTOCOL_IDENTITY,
            expected_release_hash=release_hash,
            expected_scope="confirmatory",
            registry=context_replay_registry,
            
        )


# ---------------------------------------------------------------------------
# V14-03.15: Missing durable replay state fails closed
# ---------------------------------------------------------------------------

def test_missing_durable_replay_state_fails_closed(clean_env, monkeypatch,
                                                  tmp_path):
    """V14-03.15: Missing AC11_CONTEXT_REPLAY_REGISTRY_PATH must fail closed."""
    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

    monkeypatch.delenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH", raising=False)

    ctx = rac._ExecutionContext(
        token=b"m" * 32,
        checks_passed=["governance_release_complete", "release_lock_verified",
                       "gate_authenticated", "d9_attestation_valid",
                       "execution_authorized"],
        evidence={},
        evidence_hashes={},
        issued_at=datetime.now(timezone.utc),
        expires_at=datetime.now(timezone.utc) + timedelta(seconds=300),
        series="confirm_A",
        protocol=PROTOCOL_IDENTITY,
        release_hash=release_hash,
        scope="confirmatory",
    )

    with pytest.raises(RuntimeError) as excinfo:
        rac.validate_execution_context(
            ctx,
            expected_series="confirm_A",
            expected_protocol=PROTOCOL_IDENTITY,
            expected_release_hash=release_hash,
            expected_scope="confirmatory",
            registry=context_replay_registry,
            
        )
    assert "REPLAY REGISTRY NOT PROVISIONED" in str(excinfo.value) or \
        "fail-closed" in str(excinfo.value)


# ---------------------------------------------------------------------------
# V14-03.16: Invalid evidence does not create accepted claim
# ---------------------------------------------------------------------------

def test_invalid_evidence_no_accepted_claim(
        clean_env, monkeypatch, tmp_path, context_replay_registry_dir, context_replay_registry,
        full_trust_chain):
    """V14-03.16: Invalid evidence (governance not authorized) must not
    create an accepted claim — build_execution_context must fail."""
    manifest_path = full_trust_chain["manifest_path"]

    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH",
                       os.path.join(context_replay_registry_dir,
                                    "context_replay_registry.json"))

    priv, _, pub = generate_rsa_keypair()

    # Negative governance (authorized=False)
    gov_report = {"authorized": False, "kind": "governance",
                  "head_hash": "h", "event_count": 1}
    gov_sig = sign_report(priv, gov_report)
    lock_report = {"lock_verified": True, "owner_approval_verified": True,
                   "kind": "lock", "lock_identity": "test",
                   "runner_sha256": "test",
                   "release_manifest_file_sha256": "test",
                   "execution_authorized": True}
    lock_sig = sign_report(priv, lock_report)
    gate_report = {"authorized": True, "kind": "gate",
                   "gate_sha256": "fake", "gate_identity": "test"}
    gate_sig = sign_report(priv, gate_report)
    d9_report = {"execution_approval": True, "kind": "d9",
                 "attestation_id": "test", "reviewer_key_id": "test",
                 "reviewer_fingerprint": "test", "review_result": "APPROVED",
                 "package_sha256": "test", "release_manifest_digest": "test",
                 "attestation_hash": "test"}
    d9_sig = sign_report(priv, d9_report)

    # build_execution_context should fail because governance doesn't authorize
    with pytest.raises(RuntimeError):
        rac.build_execution_context(
            governance_verification=gov_report,
            governance_signature=gov_sig,
            lock_report=lock_report,
            lock_signature=lock_sig,
            gate_auth=gate_report,
            gate_signature=gate_sig,
            gate_verified_bytes_sha256="fake",
            d9_report=d9_report,
            d9_signature=d9_sig,
            release_manifest_path=manifest_path,
        )


# ---------------------------------------------------------------------------
# V14-03.17: Two concurrent consumes cannot both succeed
# ---------------------------------------------------------------------------

def test_concurrent_consumes_cannot_both_succeed(
        clean_env, monkeypatch, tmp_path, context_replay_registry_dir, context_replay_registry,
        full_trust_chain):
    """V14-03.17: Two concurrent consume_context_durable() calls on the same
    context — exactly one succeeds, the other fails (replay)."""
    manifest_path = full_trust_chain["manifest_path"]
    release_hash = full_trust_chain["release_hash"]

    monkeypatch.setenv("AC11_TRUST_ANCHOR_DIR", full_trust_chain["trust_anchor_dir"])
    monkeypatch.setenv("AC11_BOOTSTRAP_TRUST_DIR", full_trust_chain["bootstrap_dir"])
    monkeypatch.setenv("AC11_ROOT_TRUST_DIR", full_trust_chain["root_dir"])
    monkeypatch.setenv("AC11_GOVERNANCE_TRUST_DIR", full_trust_chain["governance_dir"])
    monkeypatch.setenv("AC11_REVIEWER_TRUST_DIR", full_trust_chain["reviewer_dir"])
    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH",
                       os.path.join(context_replay_registry_dir,
                                    "context_replay_registry.json"))

    gov_priv = full_trust_chain["gov_owner_priv"]
    root_priv = full_trust_chain["root_priv"]
    reviewer_priv = full_trust_chain["reviewer_priv"]
    reviewer_key_id = full_trust_chain["reviewer_key_id"]

    gov_report = {"authorized": True, "kind": "governance",
                  "head_hash": "h", "event_count": 1}
    gov_sig = sign_report(gov_priv, gov_report)
    lock_report = {"lock_verified": True, "owner_approval_verified": True,
                   "kind": "lock", "lock_identity": "test",
                   "runner_sha256": "test",
                   "release_manifest_file_sha256": "test",
                   "execution_authorized": True}
    lock_sig = sign_report(full_trust_chain["bootstrap_priv"], lock_report)
    gate_report = {"authorized": True, "kind": "gate",
                   "gate_sha256": "fake", "gate_identity": "test"}
    gate_sig = sign_report(full_trust_chain["bootstrap_priv"], gate_report)
    d9_report = {"execution_approval": True, "kind": "d9",
                 "attestation_id": "test", "reviewer_key_id": reviewer_key_id,
                 "reviewer_fingerprint": "test", "review_result": "APPROVED",
                 "package_sha256": "test", "release_manifest_digest": "test",
                 "attestation_hash": "test"}
    d9_sig = sign_report(reviewer_priv, d9_report)

    ctx = rac.build_execution_context(
        governance_verification=gov_report,
        governance_signature=gov_sig,
        lock_report=lock_report,
        lock_signature=lock_sig,
        gate_auth=gate_report,
        gate_signature=gate_sig,
        gate_verified_bytes_sha256="fake",
        d9_report=d9_report,
        d9_signature=d9_sig,
        release_manifest_path=manifest_path,
        series="confirm_A",
        protocol=PROTOCOL_IDENTITY,
        scope="confirmatory",
        registry=context_replay_registry,
    )

    # Validate (non-consuming)
    rac.validate_execution_context(
        ctx,
        expected_series="confirm_A",
        expected_protocol=PROTOCOL_IDENTITY,
        expected_release_hash=release_hash,
        expected_scope="confirmatory",
        registry=context_replay_registry,
        
    )

    results = []
    errors = []

    def consume():
        try:
            rac.consume_context_durable(ctx, registry=context_replay_registry)
            results.append("consumed")
        except Exception as e:
            errors.append(str(e))

    t1 = threading.Thread(target=consume)
    t2 = threading.Thread(target=consume)
    t1.start()
    t2.start()
    t1.join()
    t2.join()

    # Exactly one should succeed
    assert len(results) == 1, f"Expected 1 success, got {len(results)}: {results}"
    assert len(errors) == 1, f"Expected 1 error, got {len(errors)}: {errors}"
    assert ctx.is_consumed()
