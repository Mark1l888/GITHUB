"""
test_trust_owner_authorization.py — V14 independent root trust tests.

V14 TRUST MODEL (non-circular, independent root):
  Layer 0 (Trust Anchor): AC11_TRUST_ANCHOR_DIR/trust_anchor.json
    Pins the ROOT key (key_id, public_key_pem, fingerprint, policy_version,
    schema). Provisioned by the owner OUTSIDE the package.

  Layer 1 (Root Trust): AC11_ROOT_TRUST_DIR/root_trust.json
    Contains the BOOTSTRAP key, RSA-PSS signed by the Layer 0 root key.
    NOT self-authenticating — verified against the independently pinned
    Layer 0 anchor key.

  Layer 2 (Bootstrap Bundle): AC11_BOOTSTRAP_TRUST_DIR/bootstrap_trust.json
    RSA-PSS signed by the Layer 1 bootstrap key. Authenticated ONLY against
    the root key from Layer 1. A public key inside the bundle cannot
    authenticate itself.

AC11_* env vars are LOCATORS, never proof of trust. If the independent trust
root is absent or unauthentic, production fails closed.

All keys and trust material are DISPOSABLE synthetic test fixtures generated
at runtime. They are NEVER provisioned as production trust material.
"""

import base64
import hashlib
import json
import os
import sys
from pathlib import Path

import pytest
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization

# Add code/ to path
CODE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "code")
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import run_ac11_confirmatory as rac
from trust_bootstrap import (
    load_trust_anchor,
    load_bootstrap_trust_material,
    _load_root_trust,
    _verify_root_fingerprint,
    ROOT_TRUST_NOT_PROVISIONED,
    BOOTSTRAP_TRUST_NOT_PROVISIONED,
    TRUST_ANCHOR_NOT_PROVISIONED,
    TRUST_ANCHOR_SCHEMA,
    ROOT_TRUST_SCHEMA,
    BOOTSTRAP_TRUST_SCHEMA,
)

PROTOCOL_IDENTITY = "v1.4.0-AC11"
RELEASE_IDENTITY = "AC11_RELEASE_MANIFEST_v1.4.0-AC11"
PROJECT_ID = "AC-11"
OWNER_ENVELOPE_SCHEMA = "ac11-production-authorization-envelope-v1"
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
    """Sign with RSA-PKCS#1-v1.5 (for trust chain signatures, consistent
    with trust_bootstrap.py verification)."""
    signature = private_key.sign(
        data,
        padding.PKCS1v15(),
        hashes.SHA256(),
    )
    return base64.b64encode(signature).decode("ascii")


def sign_data_pss(private_key, data: bytes) -> str:
    """Sign with RSA-PSS (used for envelope signatures verified by
    run_ac11_confirmatory.py which still uses PSS padding)."""
    signature = private_key.sign(
        data,
        padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=PSS_SALT_LENGTH),
        hashes.SHA256(),
    )
    return base64.b64encode(signature).decode("ascii")


def canonical_bytes(obj: dict) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def write_json(directory: str, filename: str, obj: dict) -> str:
    path = os.path.join(directory, filename)
    os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, sort_keys=True)
    return path


def create_test_release_manifest(tmp_path: Path) -> str:
    content = {
        "identity": RELEASE_IDENTITY,
        "version": "v1.4.0-AC11",
        "runner_identity": "run_ac11_confirmatory.py",
        "created_utc": "2026-12-12T00:00:00Z",
    }
    manifest_path = str(tmp_path / "AC11_RELEASE_MANIFEST_v1.4.0-AC11.json")
    write_json(os.path.dirname(manifest_path), os.path.basename(manifest_path), content)
    return manifest_path


# ---------------------------------------------------------------------------
# V14 trust chain fixtures (synthetic, disposable)
#
#   trust_anchor_dir  -> Layer 0: trust_anchor.json (pins root key)
#   root_trust_dir    -> Layer 1: root_trust.json (signed by root key, has bootstrap key)
#   bootstrap_trust_dir -> Layer 2: bootstrap_trust.json (signed by bootstrap key)
# ---------------------------------------------------------------------------

@pytest.fixture
def v14_trust_chain(tmp_path: Path) -> dict[str, str]:
    """Build a complete V14 synthetic trust chain.

    Returns dict with paths: trust_anchor_dir, root_trust_dir,
    bootstrap_trust_dir, owner_trust_dir.
    Also signs the chain so verification succeeds.
    """
    # --- Layer 0: Trust Anchor (pins the root key) ---
    anchor_dir = str(tmp_path / "trust_anchor")
    os.makedirs(anchor_dir, exist_ok=True)
    root_private, _, root_public_pem = generate_rsa_keypair()
    root_fp = compute_fingerprint(root_public_pem)
    anchor = {
        "schema": TRUST_ANCHOR_SCHEMA,
        "key_id": "root-owner-key-2026",
        "public_key_pem": root_public_pem,
        "fingerprint": root_fp,
        "policy_version": "v1",
    }
    write_json(anchor_dir, "trust_anchor.json", anchor)
    # Store root private key for signing root trust (test-only).
    with open(os.path.join(anchor_dir, "_root_private.pem"), "w") as f:
        f.write(root_private.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()).decode("utf-8"))

    # --- Layer 1: Root Trust (signed by root key, contains bootstrap key) ---
    root_dir = str(tmp_path / "root_trust")
    os.makedirs(root_dir, exist_ok=True)
    _, _, bootstrap_public_pem = generate_rsa_keypair()
    bootstrap_fp = compute_fingerprint(bootstrap_public_pem)
    root_trust = {
        "schema": ROOT_TRUST_SCHEMA,
        "key_id": "bootstrap-verification-key-2026",
        "public_key_pem": bootstrap_public_pem,
        "fingerprint": bootstrap_fp,
    }
    payload = canonical_bytes({k: v for k, v in root_trust.items() if k != "signature"})
    root_trust["signature"] = sign_data(root_private, payload)
    write_json(root_dir, "root_trust.json", root_trust)

    # Store bootstrap private key for signing bootstrap trust (test-only).
    # We need a keypair matching the bootstrap public key. Regenerate and
    # update root trust to match (re-sign with root key).
    bootstrap_private, bootstrap_private_pem, bootstrap_public_pem2 = generate_rsa_keypair()
    bootstrap_fp2 = compute_fingerprint(bootstrap_public_pem2)
    root_trust["public_key_pem"] = bootstrap_public_pem2
    root_trust["fingerprint"] = bootstrap_fp2
    payload = canonical_bytes({k: v for k, v in root_trust.items() if k != "signature"})
    root_trust["signature"] = sign_data(root_private, payload)
    write_json(root_dir, "root_trust.json", root_trust)
    with open(os.path.join(root_dir, "_bootstrap_private.pem"), "w") as f:
        f.write(bootstrap_private_pem)

    # --- Layer 3: Owner Trust (referenced by bootstrap bundle) ---
    owner_dir = str(tmp_path / "owner_trust")
    os.makedirs(owner_dir, exist_ok=True)
    _, _, owner_public_pem = generate_rsa_keypair()
    owner_fp = compute_fingerprint(owner_public_pem)
    owner_pin = {
        "key_id": "owner-authorization-test-2026",
        "public_key_pem": owner_public_pem,
        "fingerprint": owner_fp,
    }
    write_json(owner_dir, "owner_pin.json", owner_pin)

    # --- Layer 2: Bootstrap Trust (signed by bootstrap key) ---
    bootstrap_dir = str(tmp_path / "bootstrap_trust")
    os.makedirs(bootstrap_dir, exist_ok=True)
    bootstrap_trust = {
        "schema": BOOTSTRAP_TRUST_SCHEMA,
        "key_id": "bootstrap-verification-key-2026",
        "public_key_pem": bootstrap_public_pem2,
        "fingerprint": bootstrap_fp2,
        "python_launcher_sha256": "0" * 64,
        "ps_launcher_sha256": "0" * 64,
        "python_exe_sha256": "0" * 64,
        "manifest_sha256": "0" * 64,
        "module_sha256": {},
        "gate_relative_path": "gate/experiment_gate.py",
        "gate_sha256": "0" * 64,
        "owner_trust_dir": owner_dir,
    }
    payload = canonical_bytes({k: v for k, v in bootstrap_trust.items() if k != "signature"})
    bootstrap_trust["signature"] = sign_data(bootstrap_private, payload)
    write_json(bootstrap_dir, "bootstrap_trust.json", bootstrap_trust)

    return {
        "trust_anchor_dir": anchor_dir,
        "root_trust_dir": root_dir,
        "bootstrap_trust_dir": bootstrap_dir,
        "owner_trust_dir": owner_dir,
    }


# ---------------------------------------------------------------------------
# V14-01.1: Missing independent root trust fails closed
# ---------------------------------------------------------------------------

def test_missing_root_trust_fails_closed(
        clean_env, monkeypatch, tmp_path, v14_trust_chain):
    """With no independent root trust, load_bootstrap_trust_material
    must fail closed with ROOT_TRUST_NOT_PROVISIONED."""
    bootstrap_dir = v14_trust_chain["bootstrap_trust_dir"]
    # Point at bootstrap dir but no valid root trust dir
    empty_root = str(tmp_path / "empty_root")
    os.makedirs(empty_root, exist_ok=True)
    monkeypatch.setenv("AC11_BOOTSTRAP_TRUST_DIR", bootstrap_dir)
    monkeypatch.setenv("AC11_ROOT_TRUST_DIR", empty_root)
    with pytest.raises(Exception) as excinfo:
        load_bootstrap_trust_material(bootstrap_dir, empty_root)
    assert "ROOT_TRUST_NOT_PROVISIONED" in str(excinfo.value) or "fail-closed" in str(excinfo.value)


# ---------------------------------------------------------------------------
# V14-01.2: Attacker-controlled self-signed bootstrap bundle rejected
# ---------------------------------------------------------------------------

def test_attacker_self_signed_bootstrap_bundle_rejected(
        clean_env, monkeypatch, tmp_path, v14_trust_chain):
    """An attacker-controlled bootstrap directory containing a fully
    self-consistent self-signed bootstrap bundle must be REJECTED even when
    all its internal signatures are mutually consistent. The bundle must be
    authenticated against the INDEPENDENT root trust key, not against a key
    inside the bundle."""
    bootstrap_dir = v14_trust_chain["bootstrap_trust_dir"]
    root_dir = v14_trust_chain["root_trust_dir"]

    # Attacker creates their own root key + root trust + bootstrap trust,
    # all self-consistent, but signed with attacker's root key (NOT the
    # independently provisioned root key from v14_trust_chain).
    attacker_dir = str(tmp_path / "attacker_bundle")
    os.makedirs(attacker_dir, exist_ok=True)
    attacker_root_priv, _, attacker_root_pub = generate_rsa_keypair()
    attacker_root_fp = compute_fingerprint(attacker_root_pub)

    attacker_root_trust = {
        "schema": ROOT_TRUST_SCHEMA,
        "key_id": "attacker-root-key-2026",
        "public_key_pem": attacker_root_pub,
        "fingerprint": attacker_root_fp,
    }
    payload = canonical_bytes({k: v for k, v in attacker_root_trust.items() if k != "signature"})
    attacker_root_trust["signature"] = sign_data(attacker_root_priv, payload)
    write_json(attacker_dir, "root_trust.json", attacker_root_trust)

    attacker_bootstrap = {
        "schema": BOOTSTRAP_TRUST_SCHEMA,
        "key_id": "attacker-root-key-2026",
        "public_key_pem": attacker_root_pub,
        "fingerprint": attacker_root_fp,
        "python_launcher_sha256": "0" * 64,
        "ps_launcher_sha256": "0" * 64,
        "python_exe_sha256": "0" * 64,
        "manifest_sha256": "0" * 64,
        "module_sha256": {},
        "gate_relative_path": "gate/experiment_gate.py",
        "gate_sha256": "0" * 64,
    }
    payload = canonical_bytes({k: v for k, v in attacker_bootstrap.items() if k != "signature"})
    attacker_bootstrap["signature"] = sign_data(attacker_root_priv, payload)
    write_json(attacker_dir, "bootstrap_trust.json", attacker_bootstrap)

    # Point AC11_ROOT_TRUST_DIR at the legitimate root trust (independent),
    # AC11_BOOTSTRAP_TRUST_DIR at the attacker bundle.
    monkeypatch.setenv("AC11_BOOTSTRAP_TRUST_DIR", attacker_dir)
    monkeypatch.setenv("AC11_ROOT_TRUST_DIR", root_dir)

    with pytest.raises(Exception) as excinfo:
        load_bootstrap_trust_material(attacker_dir, root_dir)
    assert "fail-closed" in str(excinfo.value) or "signature" in str(excinfo.value).lower()


# ---------------------------------------------------------------------------
# V14-01.3: Caller-controlled AC11_ROOT_TRUST_DIR cannot bypass verification
# ---------------------------------------------------------------------------

def test_caller_changing_bootstrap_trust_dir(
        clean_env, monkeypatch, tmp_path, v14_trust_chain):
    """A caller changing AC11_BOOTSTRAP_TRUST_DIR to an attacker-controlled
    directory with an unsigned bundle must fail closed."""
    attacker_dir = str(tmp_path / "attacker_bootstrap")
    os.makedirs(attacker_dir, exist_ok=True)
    bootstrap_trust = {
        "schema": BOOTSTRAP_TRUST_SCHEMA,
        "key_id": "bootstrap-verification-key-2026",
        "public_key_pem": "0" * 64,
        "fingerprint": "0" * 64,
        "python_launcher_sha256": "0" * 64,
        "ps_launcher_sha256": "0" * 64,
        "python_exe_sha256": "0" * 64,
        "manifest_sha256": "0" * 64,
        "module_sha256": {},
        "gate_relative_path": "gate/experiment_gate.py",
        "gate_sha256": "0" * 64,
        "owner_trust_dir": v14_trust_chain["owner_trust_dir"],
    }
    # No signature — unsigned bundle.
    write_json(attacker_dir, "bootstrap_trust.json", bootstrap_trust)

    monkeypatch.setenv("AC11_BOOTSTRAP_TRUST_DIR", attacker_dir)
    monkeypatch.setenv("AC11_ROOT_TRUST_DIR", v14_trust_chain["root_trust_dir"])

    with pytest.raises(Exception) as excinfo:
        load_bootstrap_trust_material(attacker_dir, v14_trust_chain["root_trust_dir"])
    assert "fail-closed" in str(excinfo.value) or "signature" in str(excinfo.value).lower()


# ---------------------------------------------------------------------------
# V14-01.4: Missing trust anchor fails closed
# ---------------------------------------------------------------------------

def test_missing_trust_anchor_fails_closed(
        clean_env, monkeypatch, tmp_path):
    """Without the Layer 0 trust anchor, _load_root_trust fails closed."""
    root_dir = str(tmp_path / "root_trust_no_anchor")
    os.makedirs(root_dir, exist_ok=True)
    _, _, root_public_pem = generate_rsa_keypair()
    root_fp = compute_fingerprint(root_public_pem)
    root_trust = {
        "schema": ROOT_TRUST_SCHEMA,
        "key_id": "bootstrap-verification-key-2026",
        "public_key_pem": root_public_pem,
        "fingerprint": root_fp,
    }
    write_json(root_dir, "root_trust.json", root_trust)

    monkeypatch.setenv("AC11_ROOT_TRUST_DIR", root_dir)
    # No AC11_TRUST_ANCHOR_DIR — anchor missing.
    with pytest.raises(Exception) as excinfo:
        _load_root_trust(root_dir)
    assert "ROOT_TRUST_NOT_PROVISIONED" in str(excinfo.value) or "fail-closed" in str(excinfo.value)


# ---------------------------------------------------------------------------
# V14-01.5: Corrupted root trust rejected
# ---------------------------------------------------------------------------

def test_corrupted_root_trust_rejected(
        clean_env, monkeypatch, tmp_path):
    """Corrupted root trust file must fail closed."""
    root_dir = str(tmp_path / "root_trust_corrupt")
    os.makedirs(root_dir, exist_ok=True)
    with open(os.path.join(root_dir, "root_trust.json"), "w") as f:
        f.write("this is not valid json {{{")
    monkeypatch.setenv("AC11_ROOT_TRUST_DIR", root_dir)
    with pytest.raises(Exception):
        _load_root_trust(root_dir)


# ---------------------------------------------------------------------------
# V14-01.6: Valid synthetic trust chain accepted
# ---------------------------------------------------------------------------

def test_valid_synthetic_trust_chain_accepted(
        clean_env, monkeypatch, v14_trust_chain):
    """A valid synthetic trust chain with a separately provisioned test root
    must succeed. The bootstrap bundle is authenticated against the
    independent root key."""
    monkeypatch.setenv("AC11_TRUST_ANCHOR_DIR", v14_trust_chain["trust_anchor_dir"])
    monkeypatch.setenv("AC11_BOOTSTRAP_TRUST_DIR", v14_trust_chain["bootstrap_trust_dir"])
    monkeypatch.setenv("AC11_ROOT_TRUST_DIR", v14_trust_chain["root_trust_dir"])
    trust = load_bootstrap_trust_material(
        v14_trust_chain["bootstrap_trust_dir"],
        v14_trust_chain["root_trust_dir"])
    assert trust is not None
    assert "_root_dir" in trust


# ---------------------------------------------------------------------------
# V14-01.7: Valid end-to-end owner authorization chain
# ---------------------------------------------------------------------------

def test_valid_owner_authorization_chain(
        clean_env, monkeypatch, tmp_path, v14_trust_chain):
    """A valid end-to-end owner authorization chain: bootstrap bundle
    authenticated against root key, owner trust dir referenced from bundle,
    signed authorization envelope — require_external_authorization succeeds."""
    manifest_path = create_test_release_manifest(tmp_path)
    with open(manifest_path, "rb") as f:
        release_hash = hashlib.sha256(f.read()).hexdigest().lower()

    # Create signed owner authorization envelope.
    owner_dir = v14_trust_chain["owner_trust_dir"]
    owner_priv, _, owner_pub = generate_rsa_keypair()
    owner_fp = compute_fingerprint(owner_pub)
    owner_pin = {
        "key_id": "owner-authorization-test-2026",
        "public_key_pem": owner_pub,
        "fingerprint": owner_fp,
    }
    write_json(owner_dir, "owner_pin.json", owner_pin)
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
    envelope["signature"] = sign_data_pss(owner_priv, payload)
    write_json(owner_dir, "authorization_envelope.json", envelope)

    # We need _resolve_owner_trust_dir_from_trust_anchor to find the owner dir.
    # It resolves from the authenticated trust anchor. For this test, set the
    # env var and call directly.
    monkeypatch.setenv("AC11_TRUST_ANCHOR_DIR", v14_trust_chain["trust_anchor_dir"])
    monkeypatch.setenv("AC11_BOOTSTRAP_TRUST_DIR", v14_trust_chain["bootstrap_trust_dir"])
    monkeypatch.setenv("AC11_ROOT_TRUST_DIR", v14_trust_chain["root_trust_dir"])

    # require_external_authorization resolves owner trust dir from trust anchor
    # and verifies the envelope.
    result = rac.require_external_authorization(
        expected_protocol=PROTOCOL_IDENTITY,
        expected_release_hash=release_hash,
    )
    assert result["authorized"] is True
    assert len(result["owner_fingerprint"]) == 64


# ---------------------------------------------------------------------------
# V14-01.8: Root trust file missing fails closed
# ---------------------------------------------------------------------------

def test_root_trust_file_missing_fails_closed(
        clean_env, monkeypatch, tmp_path, v14_trust_chain):
    """Missing root trust file must fail closed."""
    empty_root = str(tmp_path / "root_trust_missing")
    os.makedirs(empty_root, exist_ok=True)
    # No root_trust.json file
    monkeypatch.setenv("AC11_ROOT_TRUST_DIR", empty_root)
    # Need an anchor for _load_root_trust to work; set it to the anchor dir
    monkeypatch.setenv("AC11_TRUST_ANCHOR_DIR", v14_trust_chain["trust_anchor_dir"])
    with pytest.raises(Exception) as excinfo:
        _load_root_trust(empty_root)
    assert "fail-closed" in str(excinfo.value) or "ROOT_TRUST_NOT_PROVISIONED" in str(excinfo.value)
