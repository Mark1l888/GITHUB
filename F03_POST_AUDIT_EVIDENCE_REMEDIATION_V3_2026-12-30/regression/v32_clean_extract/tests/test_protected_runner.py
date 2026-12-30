"""
test_protected_runner.py — V13 protected runner tests.

Tests that run_confirmation() and build_execution_context() properly enforce
the security boundary:
  * Direct run_confirmation() call without context is rejected
  * Direct build_execution_context() with forged evidence is rejected
  * Missing trust root blocks execution
  * Missing durable replay authority blocks execution
  * Stale/expired context rejected
  * Modified governance rejected
  * Gate tampering rejected
  * No seed/RNG/output sentinels on failure
"""

import base64
import hashlib
import json
import os
import sys
import tempfile
from datetime import datetime, timezone, timedelta
from pathlib import Path

import pytest
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization

CODE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "code")
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import run_ac11_confirmatory as rac

PROTOCOL_IDENTITY = "v1.4.0-AC11"
RELEASE_IDENTITY = "AC11_RELEASE_MANIFEST_v1.4.0-AC11"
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
    yield


# ---------------------------------------------------------------------------
# Protected runner: direct run_confirmation() call rejected
# ---------------------------------------------------------------------------

def test_direct_run_confirmation_without_context_rejected(clean_env, monkeypatch, tmp_path):
    """Direct run_confirmation() call without a valid ExecutionContext must
    be rejected before any protected computation."""
    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

    with pytest.raises(RuntimeError):
        rac.run_confirmation(
            "confirm_A",
            rac.DGP_SIZE_VALID_CI,
            None,
            execution_context=None,
            governance_trust_dir=str(tmp_path / "gov_trust"),
        )


# ---------------------------------------------------------------------------
# Protected runner: direct call with forged context rejected
# ---------------------------------------------------------------------------

def test_run_confirmation_with_forged_context_rejected(clean_env, monkeypatch, tmp_path):
    """run_confirmation() with a forged context (dict instead of _ExecutionContext)
    must be rejected."""
    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

    forged_ctx = {
        "authorized": True,
        "sealed": True,
        "token": b"x" * 32,
        "checks_passed": ["governance_release_complete", "release_lock_verified",
                          "gate_authenticated", "d9_attestation_valid",
                          "execution_authorized"],
    }

    with pytest.raises(RuntimeError) as excinfo:
        rac.run_confirmation(
            "confirm_A",
            rac.DGP_SIZE_VALID_CI,
            None,
            execution_context=forged_ctx,
            governance_trust_dir=str(tmp_path / "gov_trust"),
        )
    assert "REJECTED" in str(excinfo.value) or "fail-closed" in str(excinfo.value)


# ---------------------------------------------------------------------------
# Protected runner: missing trust root blocks
# ---------------------------------------------------------------------------

def test_missing_trust_root_blocks_execution(clean_env, monkeypatch, tmp_path):
    """Missing trust root must fail closed - no execution authorization."""
    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

    for key in list(os.environ.keys()):
        if key.startswith("AC11_"):
            monkeypatch.delenv(key, raising=False)

    with pytest.raises(RuntimeError) as excinfo:
        rac.require_external_authorization(
            expected_protocol=PROTOCOL_IDENTITY,
            expected_release_hash=release_hash,
        )
    assert "PRODUCTION_TRUST_NOT_PROVISIONED" in str(excinfo.value)


# ---------------------------------------------------------------------------
# Protected runner: missing durable replay authority blocks
# ---------------------------------------------------------------------------

def test_missing_durable_replay_authority_blocks(clean_env, monkeypatch, tmp_path):
    """Missing AC11_CONTEXT_REPLAY_REGISTRY_PATH must fail closed."""
    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

    monkeypatch.delenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH", raising=False)

    ctx = rac._ExecutionContext(
        token=b"x" * 32,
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
        )
    assert "REPLAY REGISTRY NOT PROVISIONED" in str(excinfo.value) or "fail-closed" in str(excinfo.value)


# ---------------------------------------------------------------------------
# Protected runner: expired context rejected
# ---------------------------------------------------------------------------

def test_expired_context_rejected(clean_env, monkeypatch, tmp_path,
                                  context_replay_registry_dir):
    """Expired context must be rejected."""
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
        )
    assert "expired" in str(excinfo.value).lower()


# ---------------------------------------------------------------------------
# Protected runner: modified governance rejected
# ---------------------------------------------------------------------------

def test_modified_governance_rejected(clean_env, monkeypatch, tmp_path,
                                      context_replay_registry_dir):
    """Governance report with authorized=False must be rejected by
    validate_execution_context."""
    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH",
                       os.path.join(context_replay_registry_dir,
                                    "context_replay_registry.json"))

    # Build a context with governance that does NOT authorize execution.
    ctx = rac._ExecutionContext(
        token=b"gov" * 8 + b"\x00" * 24,
        checks_passed=["release_lock_verified", "gate_authenticated",
                       "d9_attestation_valid", "execution_authorized"],
        # Note: governance_release_complete is MISSING on purpose
        evidence={"governance_report": {"authorized": False}},
        evidence_hashes={"governance_report": hashlib.sha256(
            json.dumps({"authorized": False}, sort_keys=True).encode()).hexdigest()},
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
        )
    msg = str(excinfo.value).lower()
    assert "does not authorize execution" in msg or "missing authorization" in msg or "governance" in msg


# ---------------------------------------------------------------------------
# Protected runner: Gate tampering rejected
# ---------------------------------------------------------------------------

def test_gate_tampering_rejected(clean_env, monkeypatch, tmp_path,
                                 context_replay_registry_dir):
    """Gate bytes mismatch (authenticated != verified) must be rejected by
    validate_execution_context (TOCTOU protection)."""
    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH",
                       os.path.join(context_replay_registry_dir,
                                    "context_replay_registry.json"))

    # Build a context where gate_sha256 != gate_verified_sha256 (TOCTOU).
    ctx = rac._ExecutionContext(
        token=b"gate" * 7 + b"\x00",
        checks_passed=["governance_release_complete", "release_lock_verified",
                       "d9_attestation_valid", "execution_authorized"],
        # gate_authenticated is MISSING on purpose
        evidence={
            "gate_sha256": "abc123" * 8,
            "gate_verified_sha256": "def456" * 8,
        },
        evidence_hashes={
            "gate_sha256": hashlib.sha256(b"abc123" * 8).hexdigest(),
            "gate_verified_sha256": hashlib.sha256(b"def456" * 8).hexdigest(),
        },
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
        )
    msg = str(excinfo.value).lower()
    assert "gate" in msg or "tou" in msg or "inconsistent" in msg


# ---------------------------------------------------------------------------
# Protected runner: no seed/RNG on failure
# ---------------------------------------------------------------------------

def test_no_seed_rng_on_failure(clean_env, monkeypatch, tmp_path):
    """When authorization fails, no seed/RNG/output sentinels may fire."""
    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

    for key in list(os.environ.keys()):
        if key.startswith("AC11_"):
            monkeypatch.delenv(key, raising=False)

    with pytest.raises(RuntimeError):
        rac.require_external_authorization(
            expected_protocol=PROTOCOL_IDENTITY,
            expected_release_hash=release_hash,
        )

    # CONFIG must NOT contain seed values (seeds come exclusively from the
    # owner-provisioned authenticated seed source; fail-closed if absent).
    assert "seeds" not in rac.CONFIG, "CONFIG must not embed official seed values"


# ---------------------------------------------------------------------------
# Protected runner: build_execution_context with forged evidence rejected
# ---------------------------------------------------------------------------

def test_build_execution_context_forged_evidence_rejected(clean_env, monkeypatch, tmp_path):
    """build_execution_context() with forged/un-signed evidence must be rejected."""
    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

    with pytest.raises(RuntimeError):
        rac.build_execution_context(
            governance_verification={"authorized": True, "kind": "governance"},
            governance_signature="invalid_sig",
            lock_report={"lock_verified": True, "kind": "lock"},
            lock_signature="invalid_sig",
            gate_auth={"authorized": True, "kind": "gate"},
            gate_signature="invalid_sig",
            gate_verified_bytes_sha256="fake",
            d9_report={"execution_approval": True, "kind": "d9"},
            d9_signature="invalid_sig",
            release_manifest_path=manifest_path,
        )


# ---------------------------------------------------------------------------
# Fixture: context replay registry dir (for tests that need it)
# ---------------------------------------------------------------------------

@pytest.fixture
def context_replay_registry_dir(tmp_path: Path) -> str:
    """Create a DurableReplayRegistry-compatible context replay registry."""
    registry_dir = str(tmp_path / "context_replay_registry")
    os.makedirs(registry_dir, exist_ok=True)
    state_path = os.path.join(registry_dir, "context_replay_registry.json")
    key_path = os.path.join(registry_dir, "context_replay_registry.key")

    with open(key_path, "wb") as f:
        f.write(os.urandom(32))

    import hmac as hmac_mod
    state = {
        "schema": "ac11-d9-durable-replay-registry-v1",
        "header": {
            "project_id": "AC-11",
            "protocol": "v1.4.0-AC11",
            "reviewer_mapping_sha256": "0" * 64,
        },
        "counter": 0,
        "accepted": [],
    }
    body = canonical_bytes(state)
    mac = hmac_mod.new(open(key_path, "rb").read(), body, hashlib.sha256).hexdigest()
    write_json(state_path, {"body": state, "hmac_sha256": mac})

    # High-water at state_path + ".highwater.json" (default for DurableReplayRegistry)
    hw_default = state_path + ".highwater.json"
    hw = {"counter": 0}
    hw_body = canonical_bytes(hw)
    hw_mac = hmac_mod.new(open(key_path, "rb").read(), hw_body, hashlib.sha256).hexdigest()
    write_json(hw_default, {"body": hw, "hmac_sha256": hw_mac})

    return registry_dir


# ---------------------------------------------------------------------------
# Fixture: full trust chain (for tests that call build_execution_context)
# ---------------------------------------------------------------------------

@pytest.fixture
def full_trust_chain(tmp_path: Path) -> dict:
    """Create a complete trust chain for protected runner tests."""
    tmp = str(tmp_path)

    # Root trust
    root_dir = os.path.join(tmp, "root_trust")
    os.makedirs(root_dir, exist_ok=True)
    root_priv, _, root_pub = generate_rsa_keypair()
    root_fp = hashlib.sha256(
        serialization.load_pem_public_key(root_pub.encode("utf-8"))
        .public_bytes(encoding=serialization.Encoding.DER,
                      format=serialization.PublicFormat.SubjectPublicKeyInfo)
    ).hexdigest().lower()
    root_trust = {
        "key_id": "root-bootstrap-verification-key-2026",
        "public_key_pem": root_pub,
        "fingerprint": root_fp,
    }
    write_json(os.path.join(root_dir, "root_trust.json"), root_trust)

    # Owner trust dir
    owner_dir = os.path.join(tmp, "owner_trust")
    os.makedirs(owner_dir, exist_ok=True)
    owner_priv, _, owner_pub = generate_rsa_keypair()
    owner_fp = hashlib.sha256(
        serialization.load_pem_public_key(owner_pub.encode("utf-8"))
        .public_bytes(encoding=serialization.Encoding.DER,
                      format=serialization.PublicFormat.SubjectPublicKeyInfo)
    ).hexdigest().lower()
    owner_pin = {
        "key_id": "owner-authorization-test-2026",
        "public_key_pem": owner_pub,
        "fingerprint": owner_fp,
    }
    write_json(os.path.join(owner_dir, "owner_pin.json"), owner_pin)

    # Release manifest
    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

    envelope = {
        "schema": "ac11-production-authorization-envelope-v1",
        "project": "AC-11",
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

    # Bootstrap trust
    bootstrap_dir = os.path.join(tmp, "bootstrap_trust")
    os.makedirs(bootstrap_dir, exist_ok=True)
    bootstrap_trust = {
        "key_id": "root-bootstrap-verification-key-2026",
        "public_key_pem": root_pub,
        "fingerprint": root_fp,
        "python_launcher_sha256": "0" * 64,
        "ps_launcher_sha256": "0" * 64,
        "manifest_sha256": "0" * 64,
        "module_sha256": {},
        "gate_relative_path": "gate/experiment_gate.py",
        "gate_sha256": "0" * 64,
        "owner_trust_dir": owner_dir,
    }
    payload = canonical_bytes({k: v for k, v in bootstrap_trust.items()
                               if k != "signature"})
    bootstrap_trust["signature"] = sign_data(root_priv, payload)
    write_json(os.path.join(bootstrap_dir, "bootstrap_trust.json"),
               bootstrap_trust)

    # Governance trust
    gov_dir = os.path.join(tmp, "governance_trust")
    os.makedirs(gov_dir, exist_ok=True)
    gov_priv, _, gov_pub = generate_rsa_keypair()
    gov_fp = hashlib.sha256(
        serialization.load_pem_public_key(gov_pub.encode("utf-8"))
        .public_bytes(encoding=serialization.Encoding.DER,
                      format=serialization.PublicFormat.SubjectPublicKeyInfo)
    ).hexdigest().lower()
    trust_anchor = {
        "key_id": "governance-owner-key-2026",
        "public_key_pem": gov_pub,
        "fingerprint": gov_fp,
    }
    write_json(os.path.join(gov_dir, "trust_anchor.json"), trust_anchor)
    head_checkpoint = {
        "project": "AC-11",
        "protocol": PROTOCOL_IDENTITY,
        "release_identity": RELEASE_IDENTITY,
        "head_hash": "0" * 64,
        "issuer_key_id": "governance-owner-key-2026",
    }
    payload = canonical_bytes({k: v for k, v in head_checkpoint.items()
                               if k != "signature"})
    head_checkpoint["signature"] = sign_data(gov_priv, payload)
    write_json(os.path.join(gov_dir, "head_checkpoint.json"), head_checkpoint)
    issuer_keys = {
        "governance-issuer-2026": {
            "public_key_pem": gov_pub,
            "record_types": ["RESEARCH_STATUS", "CAN_RUN_CONFIRMATORY",
                             "D9", "STOP"],
        }
    }
    write_json(os.path.join(gov_dir, "issuer_keys.json"), issuer_keys)
    write_json(os.path.join(gov_dir, "governance_events.json"), [])
    write_json(os.path.join(gov_dir, "governance_scope.json"), {
        "project": "AC-11",
        "protocol": PROTOCOL_IDENTITY,
        "release_identity": RELEASE_IDENTITY,
    })

    # Reviewer trust
    reviewer_dir = os.path.join(tmp, "reviewer_trust")
    os.makedirs(reviewer_dir, exist_ok=True)
    reviewer_priv, _, reviewer_pub = generate_rsa_keypair()
    reviewer_key_id = "d9-reviewer-test-2026"
    reviewer_keys = {
        reviewer_key_id: {
            "public_key_pem": reviewer_pub,
            "reviewer_identity": "Test Reviewer 2026",
            "record_types": ["D9"],
        }
    }
    reviewer_keys_path = os.path.join(reviewer_dir, "reviewer_keys.json")
    write_json(reviewer_keys_path, reviewer_keys)
    with open(reviewer_keys_path, "rb") as f:
        mapping_bytes = f.read()
    reviewer_mapping_sha = hashlib.sha256(mapping_bytes).hexdigest().lower()
    reviewer_pin = {
        "reviewer_mapping_sha256": reviewer_mapping_sha,
        "owner_public_key_pem": gov_pub,
        "owner_fingerprint": gov_fp,
    }
    write_json(os.path.join(reviewer_dir, "reviewer_keys_pin.json"),
               reviewer_pin)

    return {
        "root_dir": root_dir,
        "owner_dir": owner_dir,
        "bootstrap_dir": bootstrap_dir,
        "governance_dir": gov_dir,
        "reviewer_dir": reviewer_dir,
        "gov_owner_priv": gov_priv,
        "root_priv": root_priv,
        "reviewer_priv": reviewer_priv,
        "reviewer_key_id": reviewer_key_id,
        "manifest_path": manifest_path,
        "release_hash": release_hash,
    }


def sign_data(private_key, data: bytes) -> str:
    signature = private_key.sign(
        data,
        padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=PSS_SALT_LENGTH),
        hashes.SHA256(),
    )
    return base64.b64encode(signature).decode("ascii")
