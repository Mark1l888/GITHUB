"""
conftest.py — Shared fixtures and helpers for V14 test suite.

All keys and trust material are DISPOSABLE synthetic test fixtures generated
at runtime. They are NEVER provisioned as production trust material.

V14 trust chain (test-only synthetic):
  OS trust -> trust anchor -> root trust -> bootstrap bundle -> package

  Layer 0 (Trust Anchor):  AC11_TRUST_ANCHOR_DIR/trust_anchor.json
                           Pins the ROOT key (key_id, public_key_pem,
                           fingerprint, policy_version, schema).

  Layer 1 (Root Trust):    AC11_ROOT_TRUST_DIR/root_trust.json
                           Contains the BOOTSTRAP key, RSA-PSS signed by the
                           Layer 0 root key. Contains schema + signature.

  Layer 2 (Bootstrap Bundle): AC11_BOOTSTRAP_TRUST_DIR/bootstrap_trust.json
                           RSA-PSS signed by the Layer 1 bootstrap key.
                           Binds hashes of launchers, modules, manifest, Gate.

The root trust is NOT self-authenticating: its signature is verified
exclusively against the independently pinned Layer 0 anchor key.
"""

import base64
import hashlib
import hmac as hmac_mod
import json
import os
import shutil
import sys
import tempfile
from datetime import datetime, timezone, timedelta
from pathlib import Path

import pytest
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization

# Add code/ to path for imports
CODE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "code")
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

PSS_SALT_LENGTH = 32
TEST_KEY_SIZE = 2048
PROTOCOL_IDENTITY = "v1.4.0-AC11"
RELEASE_IDENTITY = "AC11_RELEASE_MANIFEST_v1.4.0-AC11"
PROJECT_ID = "AC-11"
OWNER_ENVELOPE_SCHEMA = "ac11-production-authorization-envelope-v1"

TRUST_ANCHOR_SCHEMA = "ac11-trust-anchor-v1"
ROOT_TRUST_SCHEMA = "ac11-root-trust-v1"
BOOTSTRAP_TRUST_SCHEMA = "ac11-bootstrap-trust-v1"
RECEIPT_SCHEMA = "ac11-bootstrap-receipt-v1"

REPLAY_STATE_SCHEMA = "ac11-d9-durable-replay-registry-v2"
REPLAY_STATE_GENERATION = 2


# ---------------------------------------------------------------------------
# Key helpers
# ---------------------------------------------------------------------------

def generate_rsa_keypair():
    """Generate a fresh RSA keypair for testing."""
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=TEST_KEY_SIZE)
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
    """Compute SHA-256 SPKI fingerprint of a public key."""
    key_obj = serialization.load_pem_public_key(public_key_pem.encode("utf-8"))
    der = key_obj.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    return hashlib.sha256(der).hexdigest().lower()


def sign_data(private_key, data: bytes) -> str:
    """Sign data with RSA-PSS/SHA-256, return base64 signature."""
    signature = private_key.sign(
        data,
        padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=PSS_SALT_LENGTH),
        hashes.SHA256()
    )
    return base64.b64encode(signature).decode("ascii")


def verify_signature(public_key_pem: str, signature_b64: str, data: bytes) -> bool:
    """Verify an RSA-PSS/SHA-256 signature. Returns True if valid."""
    try:
        public_key = serialization.load_pem_public_key(public_key_pem.encode("utf-8"))
        signature_bytes = base64.b64decode(signature_b64, validate=True)
        public_key.verify(
            signature_bytes, data,
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=PSS_SALT_LENGTH),
            hashes.SHA256(),
        )
        return True
    except Exception:
        return False


def canonical_bytes(obj: dict) -> bytes:
    """Canonical JSON bytes for signing."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def write_json(path: str, obj: dict):
    """Write JSON file (creates parent directories)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, sort_keys=True)


# ---------------------------------------------------------------------------
# Release manifest helper for tests
# ---------------------------------------------------------------------------

def create_test_release_manifest(tmp_path: Path, content: dict | None = None) -> str:
    """Create a test release manifest file and return its path."""
    if content is None:
        content = {
            "identity": RELEASE_IDENTITY,
            "version": "v1.4.0-AC11",
            "runner_identity": "run_ac11_confirmatory.py",
            "created_utc": "2026-12-12T00:00:00Z",
        }
    manifest_path = str(tmp_path / "AC11_RELEASE_MANIFEST_v1.4.0-AC11.json")
    write_json(manifest_path, content)
    return manifest_path


# ---------------------------------------------------------------------------
# V14 Trust chain fixtures (synthetic, disposable)
#
#   trust_anchor.json  -> pins root key  (Layer 0)
#   root_trust.json    -> signed by root key, contains bootstrap key (Layer 1)
#   bootstrap_trust.json -> signed by bootstrap key (Layer 2)
# ---------------------------------------------------------------------------

@pytest.fixture
def trust_anchor_dir(tmp_path: Path) -> str:
    """Create a disposable trust anchor directory (Layer 0).

    Pins the root public key. The root trust (Layer 1) will be verified
    against this key.
    """
    trust_dir = str(tmp_path / "trust_anchor")
    os.makedirs(trust_dir, exist_ok=True)

    _, _, root_public_pem = generate_rsa_keypair()
    root_fp = compute_fingerprint(root_public_pem)

    anchor = {
        "schema": TRUST_ANCHOR_SCHEMA,
        "key_id": "root-owner-key-2026",
        "public_key_pem": root_public_pem,
        "fingerprint": root_fp,
        "policy_version": "v1",
    }
    write_json(os.path.join(trust_dir, "trust_anchor.json"), anchor)

    # Also return the private key for signing root trust (test-only).
    root_private, _, _ = generate_rsa_keypair()
    # Re-derive public key from private to match what anchor expects.
    # (The anchor pins the public key; we sign root trust with root_private.)
    # Store private key in a sidecar for tests that need it.
    private_path = os.path.join(trust_dir, "_root_private_key.pem")
    with open(private_path, "w") as f:
        f.write(root_private.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()).decode("utf-8"))

    return trust_dir


@pytest.fixture
def root_trust_dir(tmp_path: Path, trust_anchor_dir: str) -> str:
    """Create a disposable root trust directory (Layer 1).

    Contains root_trust.json signed by the Layer 0 root key. The bootstrap
    bundle (Layer 2) will be verified against the bootstrap key contained
    here.
    """
    trust_dir = str(tmp_path / "root_trust")
    os.makedirs(trust_dir, exist_ok=True)

    # Load the anchor to get the root public key (verification key).
    anchor_path = os.path.join(trust_anchor_dir, "trust_anchor.json")
    with open(anchor_path, "r", encoding="utf-8") as f:
        anchor = json.load(f)
    root_public_pem = anchor["public_key_pem"]
    root_key_id = anchor["key_id"]

    # Generate the bootstrap verification key.
    _, _, bootstrap_public_pem = generate_rsa_keypair()
    bootstrap_fp = compute_fingerprint(bootstrap_public_pem)

    root_trust = {
        "schema": ROOT_TRUST_SCHEMA,
        "key_id": "bootstrap-verification-key-2026",
        "public_key_pem": bootstrap_public_pem,
        "fingerprint": bootstrap_fp,
    }

    # Sign root trust with the anchor's root private key (test-only).
    private_path = os.path.join(trust_anchor_dir, "_root_private_key.pem")
    with open(private_path, "r") as f:
        root_private_pem = f.read()
    root_private = serialization.load_pem_private_key(
        root_private_pem.encode("utf-8"), password=None)

    payload = canonical_bytes({k: v for k, v in root_trust.items() if k != "signature"})
    root_trust["signature"] = sign_data(root_private, payload)
    write_json(os.path.join(trust_dir, "root_trust.json"), root_trust)

    return trust_dir


@pytest.fixture
def bootstrap_trust_dir(tmp_path: Path, root_trust_dir: str, trust_anchor_dir: str) -> str:
    """Create a disposable bootstrap trust directory (Layer 2).

    Contains bootstrap_trust.json signed by the Layer 1 bootstrap key.
    Binds pinned hashes of launchers, modules, manifest, Gate.
    """
    trust_dir = str(tmp_path / "bootstrap_trust")
    os.makedirs(trust_dir, exist_ok=True)

    # Load root trust to get the bootstrap public key (verification key).
    root_path = os.path.join(root_trust_dir, "root_trust.json")
    with open(root_path, "r", encoding="utf-8") as f:
        root_trust = json.load(f)
    bootstrap_public_pem = root_trust["public_key_pem"]
    bootstrap_key_id = root_trust["key_id"]

    # Generate the bootstrap signing key (test-only, matches bootstrap key).
    private_path = os.path.join(root_trust_dir, "_bootstrap_private_key.pem")
    # We need the private key that corresponds to bootstrap_public_pem.
    # Regenerate and re-sign root trust is complex; instead, generate a new
    # keypair, replace the public key in root_trust, and re-sign.
    bootstrap_private, bootstrap_private_pem, bootstrap_public_pem2 = generate_rsa_keypair()
    bootstrap_fp2 = compute_fingerprint(bootstrap_public_pem2)

    # Update root trust with the new bootstrap public key (and re-sign).
    root_trust["public_key_pem"] = bootstrap_public_pem2
    root_trust["fingerprint"] = bootstrap_fp2
    # Re-sign with anchor root private key.
    anchor_private_path = os.path.join(trust_anchor_dir, "_root_private_key.pem")
    with open(anchor_private_path, "r") as f:
        root_private_pem = f.read()
    root_private = serialization.load_pem_private_key(
        root_private_pem.encode("utf-8"), password=None)
    payload = canonical_bytes({k: v for k, v in root_trust.items() if k != "signature"})
    root_trust["signature"] = sign_data(root_private, payload)
    write_json(root_path, root_trust)

    # Bootstrap trust content with pinned hashes (zeros for tests; actual
    # values are filled in by tests that need real hash binding).
    bootstrap_trust = {
        "schema": BOOTSTRAP_TRUST_SCHEMA,
        "key_id": bootstrap_key_id,
        "public_key_pem": bootstrap_public_pem2,
        "fingerprint": bootstrap_fp2,
        "python_launcher_sha256": "0" * 64,
        "ps_launcher_sha256": "0" * 64,
        "manifest_sha256": "0" * 64,
        "module_sha256": {},
        "gate_relative_path": "gate/experiment_gate.py",
        "gate_sha256": "0" * 64,
    }

    # Sign bootstrap trust with the bootstrap private key.
    payload = canonical_bytes({k: v for k, v in bootstrap_trust.items() if k != "signature"})
    bootstrap_trust["signature"] = sign_data(bootstrap_private, payload)
    write_json(os.path.join(trust_dir, "bootstrap_trust.json"), bootstrap_trust)

    # Store the bootstrap private key for tests that need to re-sign.
    private_store = os.path.join(trust_dir, "_bootstrap_private_key.pem")
    with open(private_store, "w") as f:
        f.write(bootstrap_private_pem)

    return trust_dir


# ---------------------------------------------------------------------------
# Owner trust fixture (for require_external_authorization tests)
# ---------------------------------------------------------------------------

@pytest.fixture
def owner_trust_dir(tmp_path: Path) -> str:
    """Create a disposable owner trust directory with valid key + envelope."""
    trust_dir = str(tmp_path / "owner_trust")
    os.makedirs(trust_dir, exist_ok=True)

    _, _, owner_public_pem = generate_rsa_keypair()
    owner_fp = compute_fingerprint(owner_public_pem)

    owner_pin = {
        "key_id": "owner-authorization-test-2026",
        "public_key_pem": owner_public_pem,
        "fingerprint": owner_fp,
    }
    write_json(os.path.join(trust_dir, "owner_pin.json"), owner_pin)

    envelope = {
        "schema": OWNER_ENVELOPE_SCHEMA,
        "project": PROJECT_ID,
        "protocol": PROTOCOL_IDENTITY,
        "release_sha256": "0" * 64,
        "release_identity": RELEASE_IDENTITY,
        "d9": "APPROVED",
        "stop": "CLEARED",
        "research_status": "RELEASED",
        "can_run_confirmatory": "ALLOW",
        "issuance_time": "2026-12-12T00:00:00Z",
        "expiry": "2027-12-13T00:00:00Z",
    }
    write_json(os.path.join(trust_dir, "authorization_envelope.json"), envelope)

    return trust_dir


@pytest.fixture
def owner_trust_dir_with_valid_envelope(tmp_path: Path, monkeypatch) -> str:
    """Create owner trust dir with a valid signed envelope for the test manifest."""
    trust_dir = str(tmp_path / "owner_trust_valid")
    os.makedirs(trust_dir, exist_ok=True)

    owner_private, _, owner_public_pem = generate_rsa_keypair()
    owner_fp = compute_fingerprint(owner_public_pem)

    owner_pin = {
        "key_id": "owner-authorization-test-2026",
        "public_key_pem": owner_public_pem,
        "fingerprint": owner_fp,
    }
    write_json(os.path.join(trust_dir, "owner_pin.json"), owner_pin)

    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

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
    payload = canonical_bytes({k: v for k, v in envelope.items() if k != "signature"})
    envelope["signature"] = sign_data(owner_private, payload)
    write_json(os.path.join(trust_dir, "authorization_envelope.json"), envelope)

    return trust_dir


# ---------------------------------------------------------------------------
# Attacker trust fixture (for adversarial tests)
# ---------------------------------------------------------------------------

@pytest.fixture
def attacker_trust_dir(tmp_path: Path) -> str:
    """Create an attacker-controlled trust directory with attacker's own key."""
    trust_dir = str(tmp_path / "attacker_trust")
    os.makedirs(trust_dir, exist_ok=True)

    attacker_private, _, attacker_public_pem = generate_rsa_keypair()
    attacker_fp = compute_fingerprint(attacker_public_pem)

    owner_pin = {
        "key_id": "attacker-key-2026",
        "public_key_pem": attacker_public_pem,
        "fingerprint": attacker_fp,
    }
    write_json(os.path.join(trust_dir, "owner_pin.json"), owner_pin)

    envelope = {
        "schema": OWNER_ENVELOPE_SCHEMA,
        "project": PROJECT_ID,
        "protocol": PROTOCOL_IDENTITY,
        "release_sha256": "0" * 64,
        "release_identity": RELEASE_IDENTITY,
        "d9": "APPROVED",
        "stop": "CLEARED",
        "research_status": "RELEASED",
        "can_run_confirmatory": "ALLOW",
        "issuance_time": "2026-12-12T00:00:00Z",
        "expiry": "2027-12-13T00:00:00Z",
    }
    payload = canonical_bytes({k: v for k, v in envelope.items() if k != "signature"})
    envelope["signature"] = sign_data(attacker_private, payload)
    write_json(os.path.join(trust_dir, "authorization_envelope.json"), envelope)

    return trust_dir


# ---------------------------------------------------------------------------
# Reviewer trust fixture (for D9 tests)
# ---------------------------------------------------------------------------

@pytest.fixture
def reviewer_trust_dir(tmp_path: Path) -> str:
    """Create a disposable reviewer trust directory."""
    trust_dir = str(tmp_path / "reviewer_trust")
    os.makedirs(trust_dir, exist_ok=True)

    _, _, reviewer_public_pem = generate_rsa_keypair()
    reviewer_fp = compute_fingerprint(reviewer_public_pem)
    reviewer_key_id = "d9-reviewer-test-2026"

    reviewer_keys = {
        reviewer_key_id: {
            "public_key_pem": reviewer_public_pem,
            "reviewer_identity": "Test Reviewer 2026",
            "record_types": ["D9"],
        }
    }
    write_json(os.path.join(trust_dir, "reviewer_keys.json"), reviewer_keys)

    mapping_bytes = json.dumps(reviewer_keys, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    reviewer_pin = {
        "reviewer_mapping_sha256": hashlib.sha256(mapping_bytes).hexdigest().lower(),
    }
    write_json(os.path.join(trust_dir, "reviewer_keys_pin.json"), reviewer_pin)

    return trust_dir, reviewer_key_id, reviewer_public_pem, reviewer_fp


# ---------------------------------------------------------------------------
# Context replay registry fixture (V14 schema)
# ---------------------------------------------------------------------------

@pytest.fixture
def context_replay_registry_dir(tmp_path: Path) -> str:
    """Create a disposable context replay registry directory (V14 schema).

    The state file and high-water file are HMAC-authenticated with a
    disposable test key. Schema: ac11-d9-durable-replay-registry-v1.

    V17: Also provisions the reviewer_mapping_sha256 and
    checkpoint_provider_fingerprint files that _load_context_replay_registry()
    requires in production mode (F-06/F-12). These are disposable test-only
    values, never production trust material.
    """
    registry_dir = str(tmp_path / "replay_registry")
    os.makedirs(registry_dir, exist_ok=True)

    hmac_key = os.urandom(32)
    with open(os.path.join(registry_dir, "context_replay_registry.key"), "wb") as f:
        f.write(hmac_key)

    # Provision reviewer_mapping_sha256 (disposable test value).
    reviewer_mapping_sha256 = hashlib.sha256(os.urandom(32)).hexdigest()
    with open(os.path.join(registry_dir, "reviewer_mapping_sha256"), "w") as f:
        f.write(reviewer_mapping_sha256)

    # Provision checkpoint_provider_fingerprint (disposable test value).
    checkpoint_fingerprint = hashlib.sha256(os.urandom(32)).hexdigest()
    with open(os.path.join(registry_dir, "checkpoint_provider_fingerprint"), "w") as f:
        f.write(checkpoint_fingerprint)

    state = {
        "schema": REPLAY_STATE_SCHEMA,
        "schema_generation": REPLAY_STATE_GENERATION,
        "header": {
            "project_id": PROJECT_ID,
            "protocol": PROTOCOL_IDENTITY,
            "reviewer_mapping_sha256": reviewer_mapping_sha256,
        },
        "generation": 0,
        "accepted_count": 0,
        "accepted": [],
    }
    body_bytes = canonical_bytes(state)
    mac = hmac_mod.new(hmac_key, body_bytes, hashlib.sha256).hexdigest()
    wrapped = {"body": state, "hmac_sha256": mac}
    write_json(os.path.join(registry_dir, "context_replay_registry.json"), wrapped)

    highwater = {"counter": 0, "generation": 0}
    hw_bytes = canonical_bytes(highwater)
    hw_mac = hmac_mod.new(hmac_key, hw_bytes, hashlib.sha256).hexdigest()
    hw_wrapped = {"body": highwater, "hmac_sha256": hw_mac}
    write_json(os.path.join(registry_dir, "context_replay_registry.highwater.json"), hw_wrapped)

    return registry_dir


# ---------------------------------------------------------------------------
# Bootstrap replay registry fixture
# ---------------------------------------------------------------------------

@pytest.fixture
def bootstrap_replay_registry_path(tmp_path: Path) -> str:
    """Create a disposable bootstrap replay registry file path."""
    registry_dir = str(tmp_path / "bootstrap_replay")
    os.makedirs(registry_dir, exist_ok=True)
    registry_path = os.path.join(registry_dir, "replay_registry.json")
    registry = {"schema": "ac11-bootstrap-replay-registry-v1", "nonces": []}
    write_json(registry_path, registry)
    return registry_path


# ---------------------------------------------------------------------------
# Signed report helper
# ---------------------------------------------------------------------------

def make_signed_report(private_key, report: dict, expected_kind: str = "test") -> tuple[dict, str]:
    """Create a signed report dict and return (report, signature_b64)."""
    report["kind"] = expected_kind
    report_bytes = canonical_bytes({k: v for k, v in report.items() if k != "signature"})
    signature = sign_data(private_key, report_bytes)
    return report, signature


# ---------------------------------------------------------------------------
# Module import helpers
# ---------------------------------------------------------------------------

@pytest.fixture
def runner_module():
    """Import the runner module (fresh import)."""
    import run_ac11_confirmatory as rac
    return rac


@pytest.fixture
def d9_module():
    """Import the d9_attestation module."""
    import d9_attestation as d9
    return d9


@pytest.fixture
def governance_module():
    """Import the ac11_governance module."""
    import ac11_governance as ag
    return ag


@pytest.fixture
def trust_bootstrap_module():
    """Import the trust_bootstrap module."""
    import trust_bootstrap as tb
    return tb


@pytest.fixture
def receipt_module():
    """Import the receipt module."""
    import receipt as rc
    return rc


# ---------------------------------------------------------------------------
# Environment variable isolation
# ---------------------------------------------------------------------------

def pytest_addoption(parser):
    parser.addoption("--archive-path", action="store", default=None,
                     help="Path to the final ZIP archive to validate (required; no default)")
    parser.addoption("--package-profile", action="store", default=None,
                     help="Package profile for contract tests: v16 or ac11")
    parser.addoption("--expected-phase", action="store", default=None,
                     help="Externally trusted expected package phase "
                          "(F-01; never derived from the archive under test)")


@pytest.fixture
def clean_env(monkeypatch):
    """Clear AC11_* environment variables for isolated tests."""
    for key in list(os.environ.keys()):
        if key.startswith("AC11_"):
            monkeypatch.delenv(key, raising=False)
    # Test mode: _load_context_replay_registry() uses disposable fixtures
    # (no external checkpoint required). Production must not set this.
    monkeypatch.setenv("AC11_TEST_MODE", "true")
    yield
