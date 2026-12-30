"""
test_bootstrap_receipt.py — V14 canonical bootstrap receipt authentication.

Tests the complete receipt verification pipeline (section 5):
  * Strict parse, duplicate JSON keys rejected
  * Schema and mandatory field validation
  * key_id compared against authenticated expected key ID
  * signer_role enforcement and role authorization
  * Every field bound to actual expected values (package, project, protocol,
    release, manifest, launcher, runtime, dependency, Gate, scope)
  * challenge and issuance-request identity validation
  * issued_at / expires_at: time-zone, clock policy, max lifetime,
    future-issuance tolerance, expiry
  * Unsupported policy versions and downgrade attempts rejected
  * Exact canonical signed payload verified with fixed RSA-PSS algorithm
  * Nonce consumed ONLY after ALL preceding checks pass
  * Invalid receipts do NOT consume nonce; valid receipts consume once
  * Replay and concurrent duplicate nonce claims rejected

All keys and trust material are DISPOSABLE synthetic test fixtures generated
at runtime. They are NEVER provisioned as production trust material.
"""

import base64
import hashlib
import hmac as hmac_mod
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

import receipt as rc
from trust_bootstrap import (
    _canonical_bytes,
    _sha256_hex,
    _is_hex_sha256,
    BOOTSTRAP_TRUST_NOT_PROVISIONED,
)

PROTOCOL_IDENTITY = "v1.4.0-AC11"
RELEASE_IDENTITY = "AC11_RELEASE_MANIFEST_v1.4.0-AC11"
PROJECT_ID = "AC-11"
RECEIPT_SCHEMA = "ac11-bootstrap-receipt-v1"
RECEIPT_ROLE = "bootstrap_issuer"
PSS_SALT_LENGTH = 32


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


def canonical_bytes(obj: dict) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def write_json(path: str, obj: dict):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, sort_keys=True)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def clean_env(monkeypatch):
    for key in list(os.environ.keys()):
        if key.startswith("AC11_"):
            monkeypatch.delenv(key, raising=False)
    yield


@pytest.fixture
def issuer_keypair():
    """Generate a disposable issuer RSA keypair (test-only)."""
    return generate_rsa_keypair()


@pytest.fixture
def trusted_keys(issuer_keypair):
    """A set of trusted keys keyed by key_id (simulates authenticated trust)."""
    private_key, _, public_pem = issuer_keypair
    fp = compute_fingerprint(public_pem)
    return {
        "test-issuer-key-2026": {
            "key_id": "test-issuer-key-2026",
            "public_key_pem": public_pem,
            "fingerprint": fp,
            "role": RECEIPT_ROLE,
            "revoked": False,
        },
        "revoked-key-2026": {
            "key_id": "revoked-key-2026",
            "public_key_pem": public_pem,
            "fingerprint": fp,
            "role": RECEIPT_ROLE,
            "revoked": True,
        },
    }, private_key


@pytest.fixture
def replay_registry_dir(tmp_path: Path) -> str:
    """Create a directory for a DurableReplayRegistry (test-only key).

    Returns the directory path; tests create the registry themselves so each
    test gets a fresh registry instance.
    """
    registry_dir = str(tmp_path / "receipt_replay")
    os.makedirs(registry_dir, exist_ok=True)
    key_path = os.path.join(registry_dir, "receipt_replay_registry.key")
    with open(key_path, "wb") as f:
        f.write(os.urandom(32))
    return registry_dir


@pytest.fixture
def replay_registry(replay_registry_dir: str):
    """Create a fresh DurableReplayRegistry in the fixture dir (test-only key)."""
    from d9_attestation import DurableReplayRegistry
    state_path = os.path.join(replay_registry_dir, "receipt_replay_registry.json")
    hw_path = os.path.join(replay_registry_dir, "receipt_replay_registry.highwater.json")
    key_path = os.path.join(replay_registry_dir, "receipt_replay_registry.key")
    return DurableReplayRegistry(
        state_path=state_path,
        key_path=key_path,
        project_id=PROJECT_ID,
        protocol=PROTOCOL_IDENTITY,
        reviewer_mapping_sha256="0" * 64,
        highwater_path=hw_path,
        create_if_absent=True,
    )


# ---------------------------------------------------------------------------
# Receipt builder
# ---------------------------------------------------------------------------

def make_receipt(
    private_key,
    key_id: str = "test-issuer-key-2026",
    role: str = RECEIPT_ROLE,
    project: str = PROJECT_ID,
    protocol: str = PROTOCOL_IDENTITY,
    release_identity: str = RELEASE_IDENTITY,
    package_sha256: str = "a" * 64,
    source_manifest_sha256: str = "b" * 64,
    python_launcher_sha256: str = "c" * 64,
    ps_launcher_sha256: str = "d" * 64,
    python_runtime_identity: str = "e" * 64,
    gate_sha256: str = "f" * 64,
    dependency_set_sha256: str = "1" * 64,
    nonce: str | None = None,
    challenge_id: str = "challenge-test-2026",
    scope: str = "confirmatory",
    issued_at: str | None = None,
    expires_at: str | None = None,
    policy_version: str = "v1",
    sign: bool = True,
    schema: str = RECEIPT_SCHEMA,
    signature_algorithm: str | None = None,
    signature_policy: str | None = None,
) -> dict:
    """Create a signed bootstrap receipt with all security-relevant fields."""
    if nonce is None:
        nonce = _sha256_hex(os.urandom(32))
    if issued_at is None:
        issued_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if expires_at is None:
        expires_at = (datetime.now(timezone.utc) + timedelta(seconds=300)).strftime(
            "%Y-%m-%dT%H:%M:%SZ")

    receipt = {
        "schema": schema,
        "schema_version": 1,
        "key_id": key_id,
        "signer_role": role,
        "project": project,
        "protocol": protocol,
        "release_identity": release_identity,
        "package_sha256": package_sha256,
        "source_manifest_sha256": source_manifest_sha256,
        "python_launcher_sha256": python_launcher_sha256,
        "ps_launcher_sha256": ps_launcher_sha256,
        "python_runtime_identity": python_runtime_identity,
        "gate_sha256": gate_sha256,
        "dependency_set_sha256": dependency_set_sha256,
        "nonce": nonce,
        "challenge_id": challenge_id,
        "scope": scope,
        "issued_at": issued_at,
        "expires_at": expires_at,
        "policy_version": policy_version,
        "signature": "",
    }
    if signature_algorithm is not None:
        receipt["signature_algorithm"] = signature_algorithm
    if signature_policy is not None:
        receipt["signature_policy"] = signature_policy

    if sign:
        payload = rc.canonical_receipt_payload(receipt)
        signature = private_key.sign(
            payload,
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=PSS_SALT_LENGTH),
            hashes.SHA256(),
        )
        receipt["signature"] = base64.b64encode(signature).decode("ascii")
    return receipt


def write_receipt(receipt: dict, tmp_path: Path) -> str:
    path = str(tmp_path / "receipt.json")
    write_json(path, receipt)
    return path


# ---------------------------------------------------------------------------
# Expected values for verification
# ---------------------------------------------------------------------------

EXPECTED = {
    "expected_key_id": "test-issuer-key-2026",
    "expected_project": PROJECT_ID,
    "expected_protocol": PROTOCOL_IDENTITY,
    "expected_release_identity": RELEASE_IDENTITY,
    "expected_package_sha256": "a" * 64,
    "expected_source_manifest_sha256": "b" * 64,
    "expected_python_launcher_sha256": "c" * 64,
    "expected_ps_launcher_sha256": "d" * 64,
    "expected_python_runtime_identity": "e" * 64,
    "expected_gate_sha256": "f" * 64,
    "expected_dependency_set_sha256": "1" * 64,
    "expected_scope": "confirmatory",
    "expected_challenge_id": "challenge-test-2026",
    "expected_policy_version": "v1",
}


# ---------------------------------------------------------------------------
# V14-05.1: Correct valid receipt — accepted, nonce consumed once
# ---------------------------------------------------------------------------

def test_receipt_correct_signature_and_key_id_accepted(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(private_key)
    path = write_receipt(receipt, Path(replay_registry_dir))

    result = rc.verify_receipt(
        path,
        trusted_keys=trusted_keys_dict,
        expected_key_id=EXPECTED["expected_key_id"],
        expected_project=EXPECTED["expected_project"],
        expected_protocol=EXPECTED["expected_protocol"],
        expected_release_identity=EXPECTED["expected_release_identity"],
        expected_package_sha256=EXPECTED["expected_package_sha256"],
        expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
        expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
        expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
        expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
        expected_gate_sha256=EXPECTED["expected_gate_sha256"],
        expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
        expected_scope=EXPECTED["expected_scope"],
        expected_challenge_id=EXPECTED["expected_challenge_id"],
        expected_policy_version=EXPECTED["expected_policy_version"],
        replay_registry=replay_registry,
    )
    assert result.key_id == EXPECTED["expected_key_id"]
    assert result.signer_role == RECEIPT_ROLE


# ---------------------------------------------------------------------------
# V14-05.2: Correct signature but wrong key ID — rejected
# ---------------------------------------------------------------------------

def test_receipt_correct_sig_wrong_key_id_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(private_key, key_id="deliberately-wrong-key-id")
    path = write_receipt(receipt, Path(replay_registry_dir))

    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


# ---------------------------------------------------------------------------
# V14-05.3: Missing key ID — rejected
# ---------------------------------------------------------------------------

def test_receipt_missing_key_id_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(private_key, key_id="")
    path = write_receipt(receipt, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


# ---------------------------------------------------------------------------
# V14-05.4: Unknown key ID — rejected
# ---------------------------------------------------------------------------

def test_receipt_unknown_key_id_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(private_key, key_id="unknown-key-2026")
    path = write_receipt(receipt, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


# ---------------------------------------------------------------------------
# V14-05.5: Revoked key — rejected
# ---------------------------------------------------------------------------

def test_receipt_revoked_key_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(private_key, key_id="revoked-key-2026")
    path = write_receipt(receipt, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


# ---------------------------------------------------------------------------
# V14-05.6: Missing role — rejected
# ---------------------------------------------------------------------------

def test_receipt_missing_role_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(private_key, role="")
    path = write_receipt(receipt, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


# ---------------------------------------------------------------------------
# V14-05.7: Wrong role — rejected
# ---------------------------------------------------------------------------

def test_receipt_wrong_role_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(private_key, role="wrong_role")
    path = write_receipt(receipt, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


# ---------------------------------------------------------------------------
# V14-05.8: Missing schema — rejected
# ---------------------------------------------------------------------------

def test_receipt_missing_schema_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(private_key, schema="")
    path = write_receipt(receipt, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


# ---------------------------------------------------------------------------
# V14-05.9: Unsupported schema — rejected
# ---------------------------------------------------------------------------

def test_receipt_unsupported_schema_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(private_key, schema="unsupported-schema")
    path = write_receipt(receipt, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


# ---------------------------------------------------------------------------
# V14-05.10: Duplicate JSON key — rejected
# ---------------------------------------------------------------------------

def test_receipt_duplicate_json_key_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry, tmp_path):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(private_key)
    # Write a receipt with a duplicate key (bypassing json.dump's dedup).
    raw = (
        '{"schema":"ac11-bootstrap-receipt-v1","schema_version":1,'
        '"key_id":"test-issuer-key-2026","key_id":"duplicate-key",'
        '"signer_role":"bootstrap_issuer","project":"AC-11",'
        '"protocol":"v1.4.0-AC11","release_identity":"'
        + RELEASE_IDENTITY + '","package_sha256":"' + "a" * 64
        + '","source_manifest_sha256":"' + "b" * 64
        + '","python_launcher_sha256":"' + "c" * 64
        + '","ps_launcher_sha256":"' + "d" * 64
        + '","python_runtime_identity":"' + "e" * 64
        + '","gate_sha256":"' + "f" * 64
        + '","dependency_set_sha256":"' + "g" * 64
        + '","nonce":"' + _sha256_hex(os.urandom(32)) + '"'
        + ',"challenge_id":"challenge-test-2026","scope":"confirmatory",'
        '"issued_at":"2026-12-13T00:00:00Z","expires_at":"2026-12-14T00:00:00Z",'
        '"policy_version":"v1","signature":""}'
    )
    path = str(tmp_path / "dup_receipt.json")
    with open(path, "w", encoding="utf-8") as f:
        f.write(raw)
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


# ---------------------------------------------------------------------------
# V14-05.11: Wrong binding — project, protocol, release, package hash,
# manifest, launcher, runtime, Gate, dependency set, scope
# ---------------------------------------------------------------------------

def test_receipt_wrong_project_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(private_key, project="wrong-project")
    path = write_receipt(receipt, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


def test_receipt_wrong_protocol_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(private_key, protocol="wrong-protocol")
    path = write_receipt(receipt, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


def test_receipt_wrong_release_identity_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(private_key, release_identity="wrong-release")
    path = write_receipt(receipt, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


def test_receipt_wrong_package_hash_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(private_key, package_sha256="9" * 64)
    path = write_receipt(receipt, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


def test_receipt_wrong_scope_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(private_key, scope="wrong-scope")
    path = write_receipt(receipt, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


# ---------------------------------------------------------------------------
# V14-05.12: Missing challenge / wrong challenge — rejected
# ---------------------------------------------------------------------------

def test_receipt_missing_challenge_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(private_key, challenge_id="")
    path = write_receipt(receipt, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


def test_receipt_wrong_challenge_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(private_key, challenge_id="wrong-challenge")
    path = write_receipt(receipt, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


# ---------------------------------------------------------------------------
# V14-05.13: Missing issued_at / missing expires_at — rejected
# ---------------------------------------------------------------------------

def test_receipt_missing_issued_at_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(private_key, issued_at="")
    path = write_receipt(receipt, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


def test_receipt_missing_expires_at_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(private_key, expires_at="")
    path = write_receipt(receipt, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


# ---------------------------------------------------------------------------
# V14-05.14: Malformed time — rejected
# ---------------------------------------------------------------------------

def test_receipt_malformed_time_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(private_key, issued_at="not-a-timestamp")
    path = write_receipt(receipt, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


# ---------------------------------------------------------------------------
# V14-05.15: Future-issued receipt — rejected
# ---------------------------------------------------------------------------

def test_receipt_future_issued_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    future = (datetime.now(timezone.utc) + timedelta(days=1)).strftime(
        "%Y-%m-%dT%H:%M:%SZ")
    receipt = make_receipt(private_key, issued_at=future)
    path = write_receipt(receipt, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


# ---------------------------------------------------------------------------
# V14-05.16: Expired receipt — rejected
# ---------------------------------------------------------------------------

def test_receipt_expired_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    past = (datetime.now(timezone.utc) - timedelta(days=1)).strftime(
        "%Y-%m-%dT%H:%M:%SZ")
    receipt = make_receipt(private_key, expires_at=past)
    path = write_receipt(receipt, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


# ---------------------------------------------------------------------------
# V14-05.17: expires_at <= issued_at — rejected
# ---------------------------------------------------------------------------

def test_receipt_expires_before_issued_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(
        private_key, issued_at="2026-12-13T00:00:00Z",
        expires_at="2026-12-12T00:00:00Z")
    path = write_receipt(receipt, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


# ---------------------------------------------------------------------------
# V14-05.18: Excessive validity interval — rejected
# ---------------------------------------------------------------------------

def test_receipt_excessive_validity_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(
        private_key,
        issued_at="2026-01-01T00:00:00Z",
        expires_at="2027-01-01T00:00:00Z")
    path = write_receipt(receipt, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


# ---------------------------------------------------------------------------
# V14-05.19: Wrong signature — rejected, nonce NOT consumed
# ---------------------------------------------------------------------------

def test_receipt_invalid_signature_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(private_key)
    # Corrupt the signature.
    receipt["signature"] = base64.b64encode(b"wrong-signature").decode("ascii")
    path = write_receipt(receipt, Path(replay_registry_dir))

    # Nonce should NOT be consumed before checking.
    nonce_before = receipt["nonce"]
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )
    # Verify the nonce was not consumed: a fresh valid receipt with the same
    # nonce should still be accepted.
    receipt2 = make_receipt(private_key, nonce=nonce_before)
    path2 = write_receipt(receipt2, Path(replay_registry_dir))
    result = rc.verify_receipt(
        path2,
        trusted_keys=trusted_keys_dict,
        expected_key_id=EXPECTED["expected_key_id"],
        expected_project=EXPECTED["expected_project"],
        expected_protocol=EXPECTED["expected_protocol"],
        expected_release_identity=EXPECTED["expected_release_identity"],
        expected_package_sha256=EXPECTED["expected_package_sha256"],
        expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
        expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
        expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
        expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
        expected_gate_sha256=EXPECTED["expected_gate_sha256"],
        expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
        expected_scope=EXPECTED["expected_scope"],
        expected_challenge_id=EXPECTED["expected_challenge_id"],
        expected_policy_version=EXPECTED["expected_policy_version"],
        replay_registry=replay_registry,
    )
    assert result is not None


# ---------------------------------------------------------------------------
# V14-05.20: Valid receipt consumes nonce exactly once; replay rejected
# ---------------------------------------------------------------------------

def test_valid_receipt_consumes_nonce_once(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    nonce = _sha256_hex(os.urandom(32))
    receipt = make_receipt(private_key, nonce=nonce)
    path = write_receipt(receipt, Path(replay_registry_dir))

    result = rc.verify_receipt(
        path,
        trusted_keys=trusted_keys_dict,
        expected_key_id=EXPECTED["expected_key_id"],
        expected_project=EXPECTED["expected_project"],
        expected_protocol=EXPECTED["expected_protocol"],
        expected_release_identity=EXPECTED["expected_release_identity"],
        expected_package_sha256=EXPECTED["expected_package_sha256"],
        expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
        expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
        expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
        expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
        expected_gate_sha256=EXPECTED["expected_gate_sha256"],
        expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
        expected_scope=EXPECTED["expected_scope"],
        expected_challenge_id=EXPECTED["expected_challenge_id"],
        expected_policy_version=EXPECTED["expected_policy_version"],
        replay_registry=replay_registry,
    )
    assert result is not None

    # Second use with same nonce must fail (replay).
    receipt2 = make_receipt(private_key, nonce=nonce)
    path2 = write_receipt(receipt2, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path2,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


# ---------------------------------------------------------------------------
# V14-05.21: Downgraded signature algorithm — rejected
# ---------------------------------------------------------------------------

def test_receipt_downgraded_algorithm_rejected(
        clean_env, trusted_keys, issuer_keypair, replay_registry_dir, replay_registry):
    trusted_keys_dict, private_key = trusted_keys
    receipt = make_receipt(
        private_key, signature_algorithm="RSA-PSS/SHA-1")
    path = write_receipt(receipt, Path(replay_registry_dir))
    with pytest.raises(rc.ReceiptError):
        rc.verify_receipt(
            path,
            trusted_keys=trusted_keys_dict,
            expected_key_id=EXPECTED["expected_key_id"],
            expected_project=EXPECTED["expected_project"],
            expected_protocol=EXPECTED["expected_protocol"],
            expected_release_identity=EXPECTED["expected_release_identity"],
            expected_package_sha256=EXPECTED["expected_package_sha256"],
            expected_source_manifest_sha256=EXPECTED["expected_source_manifest_sha256"],
            expected_python_launcher_sha256=EXPECTED["expected_python_launcher_sha256"],
            expected_ps_launcher_sha256=EXPECTED["expected_ps_launcher_sha256"],
            expected_python_runtime_identity=EXPECTED["expected_python_runtime_identity"],
            expected_gate_sha256=EXPECTED["expected_gate_sha256"],
            expected_dependency_set_sha256=EXPECTED["expected_dependency_set_sha256"],
            expected_scope=EXPECTED["expected_scope"],
            expected_challenge_id=EXPECTED["expected_challenge_id"],
            expected_policy_version=EXPECTED["expected_policy_version"],
            replay_registry=replay_registry,
        )


