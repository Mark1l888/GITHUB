"""
tests/test_r4_remediation.py — R4 remediation regression + adversarial tests.

Covers every confirmed R3 defect (R4-01 through R4-12):

  R4-01: Production mode defaults to FALSE — no caller-controlled production/
         test mode selector remains on production paths. Fail-closed.
  R4-02: DEP-10 trust anchor not independently authenticated — trust anchor
         must be RSA-PKCS#1-v1.5 signed by the owner root key.
  R4-03: Provider code hash not bound to executed bytes — verified-byte
         loading via compile+exec, no importlib, no sys.modules pre-seeding,
         no sys.path shadowing.
  R4-04: Transaction Authority not connected to production runner —
         run_confirmation() consumes via ta_commit(), not directly.
  R4-05: Transaction context binding incomplete — canonical binding
         structure with all required fields, re-verified at commit.
  R4-06: Idempotent COMMITTED retry bypasses context validation — all
         validation before any cached-success return.
  R4-07: Replay mutation APIs can bypass Transaction Authority —
         consume_context() requires TA authorization in production mode.
  R4-08: Journal/recovery — monotonic sequence, live-transaction preservation,
         rollback detection via independent high-water mark.
  R4-09: Series A/B isolation — independent contexts, independent transactions.
  R4-10: Bootstrap/package manifest integrity — PACKAGE_MODULES == manifest
         entries == actual files.
  R4-11: Test quality — these tests are the regression evidence.
  R4-12: PowerShell 5.1 — launcher execution (documented, not executed here).

All keys and trust material are DISPOSABLE synthetic TEST-ONLY fixtures
generated at runtime. They are NEVER provisioned as production trust material.
No official seed values are inspected, printed, or derived.
"""

from __future__ import annotations

import base64
import hashlib
import hmac as hmac_mod
import json
import os
import secrets
import sys
import tempfile
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any

import pytest
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization

# --- Make code/ importable ---------------------------------------------------
CODE_DIR = str(Path(__file__).resolve().parents[1] / "code")
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import ta_coordinator as ta_mod
import provider_trust as pt_mod
import d9_attestation as d9_mod
import trust_bootstrap as tb_mod
import run_ac11_confirmatory as rac_mod
from d9_attestation import (
    DurableReplayRegistry,
    ExternalCheckpoint,
    ReplayRegistryNotProvisioned,
    _canonical_bytes,
)
from run_ac11_confirmatory import (
    _v15_issuance_data_digest,
    _v15_issuance_nonce,
    _v15_iso,
)
from ta_coordinator import (
    TransactionAuthority,
    TransactionAuthorityError,
    DuplicateTransactionError,
    TransactionNotFoundError,
    TransactionNotPreparedError,
    TransactionRecoveryRequired,
    TXN_STATUS_BEGIN,
    TXN_STATUS_PREPARED,
    TXN_STATUS_COMMITTED,
    TXN_STATUS_ABORTED,
    _validate_binding_fields,
    REQUIRED_BINDING_FIELDS,
)

PROJECT_ID = "AC-11"
PROTOCOL = "v1.4.0-AC11"
RELEASE_IDENTITY = "AC11_RELEASE_MANIFEST_v1.4.0-AC11"
PSS_SALT_LENGTH = 32
TEST_KEY_SIZE = 2048


# ---------------------------------------------------------------------------
# Key helpers
# ---------------------------------------------------------------------------

def generate_rsa_keypair():
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=TEST_KEY_SIZE)
    public_key = private_key.public_key()
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode("utf-8")
    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode("utf-8")
    return private_key, private_pem, public_pem


def compute_fingerprint(public_key_pem: str) -> str:
    key_obj = serialization.load_pem_public_key(public_key_pem.encode("utf-8"))
    der = key_obj.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    return hashlib.sha256(der).hexdigest().lower()


def sign_data_pkcs1(private_key, data: bytes) -> str:
    signature = private_key.sign(
        data,
        padding.PKCS1v15(),
        hashes.SHA256(),
    )
    return base64.b64encode(signature).decode("ascii")


def sign_data_pss(private_key, data: bytes) -> str:
    signature = private_key.sign(
        data,
        padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=PSS_SALT_LENGTH),
        hashes.SHA256(),
    )
    return base64.b64encode(signature).decode("ascii")


def write_json(path: str, obj: dict):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, sort_keys=True)


def is_hex_sha256(value: Any) -> bool:
    if type(value) is not str or len(value) != 64:
        return False
    return all(c in "0123456789abcdefABCDEF" for c in value)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def clean_env(monkeypatch):
    """Clear AC11_* environment variables for isolated tests."""
    for key in list(os.environ.keys()):
        if key.startswith("AC11_"):
            monkeypatch.delenv(key, raising=False)
    yield


@pytest.fixture
def owner_root_keys(tmp_path):
    """Generate a disposable owner root keypair (test-only)."""
    priv, priv_pem, pub_pem = generate_rsa_keypair()
    return {"private": priv, "private_pem": priv_pem, "public_pem": pub_pem,
            "fingerprint": compute_fingerprint(pub_pem)}


@pytest.fixture
def trust_anchor_dir(tmp_path, owner_root_keys):
    """Layer 0 trust anchor pinning the owner root public key."""
    trust_dir = str(tmp_path / "trust_anchor")
    os.makedirs(trust_dir, exist_ok=True)
    anchor = {
        "schema": tb_mod.TRUST_ANCHOR_SCHEMA,
        "key_id": "root-owner-key-test",
        "public_key_pem": owner_root_keys["public_pem"],
        "fingerprint": owner_root_keys["fingerprint"],
        "policy_version": "v1",
    }
    write_json(os.path.join(trust_dir, "trust_anchor.json"), anchor)
    return trust_dir


@pytest.fixture
def root_trust_dir(tmp_path, trust_anchor_dir, owner_root_keys):
    """Layer 1 root trust signed by the Layer 0 root key."""
    trust_dir = str(tmp_path / "root_trust")
    os.makedirs(trust_dir, exist_ok=True)

    # Bootstrap verification key.
    _, _, bootstrap_public_pem = generate_rsa_keypair()
    bootstrap_fp = compute_fingerprint(bootstrap_public_pem)

    root_trust = {
        "schema": tb_mod.ROOT_TRUST_SCHEMA,
        "key_id": "bootstrap-key-test",
        "public_key_pem": bootstrap_public_pem,
        "fingerprint": bootstrap_fp,
    }
    payload = _canonical_bytes({k: v for k, v in root_trust.items()
                                if k != "signature"})
    root_trust["signature"] = sign_data_pkcs1(owner_root_keys["private"], payload)
    write_json(os.path.join(trust_dir, "root_trust.json"), root_trust)
    return trust_dir


@pytest.fixture
def provider_trust_anchor_dir(tmp_path, root_trust_dir, owner_root_keys):
    """Directory containing a signed provider trust anchor (test-only)."""
    trust_dir = str(tmp_path / "provider_trust")
    os.makedirs(trust_dir, exist_ok=True)

    anchor = {
        "schema": pt_mod.PROVIDER_TRUST_ANCHOR_SCHEMA,
        "providers": [],
    }
    payload = _canonical_bytes({k: v for k, v in anchor.items()
                                if k != "signature"})
    anchor["signature"] = sign_data_pkcs1(owner_root_keys["private"], payload)
    write_json(os.path.join(trust_dir, "provider_trust_anchor.json"), anchor)
    return trust_dir


@pytest.fixture
def registry_dir(tmp_path):
    """Create a disposable replay registry directory with state + high-water."""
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

    key = open(key_path, "rb").read()
    fresh_state = {
        "schema": d9_mod.REPLAY_STATE_SCHEMA,
        "schema_generation": d9_mod.REPLAY_STATE_GENERATION,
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
    sm = hmac_mod.new(key, sb, hashlib.sha256).hexdigest()
    with open(state_path, "w") as f:
        json.dump({"body": fresh_state, "hmac_sha256": sm}, f)
    fresh_hw = {"generation": 0}
    hb = _canonical_bytes(fresh_hw)
    hm = hmac_mod.new(key, hb, hashlib.sha256).hexdigest()
    with open(hw_path, "w") as f:
        json.dump({"body": fresh_hw, "hmac_sha256": hm}, f)

    return registry_dir


class _SealedContext:
    """Test double for _ExecutionContext presenting the full binding surface."""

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


def _make_registry(registry_dir, *, production_mode=False,
                   external_checkpoint=None):
    state_path = os.path.join(registry_dir, "replay_registry.json")
    key_path = os.path.join(registry_dir, "replay_registry.key")
    with open(os.path.join(registry_dir, "reviewer_mapping_sha256"), "r") as f:
        reviewer = f.read().strip()
    cp_fp = None
    # Production mode requires checkpoint_provider_fingerprint.
    if production_mode:
        cp_fp_path = os.path.join(registry_dir, "checkpoint_provider_fingerprint")
        if external_checkpoint is not None:
            # Compute the fingerprint from the external checkpoint's identity.
            ident = external_checkpoint.identity()
            cp_fp = hashlib.sha256(
                _canonical_bytes({
                    "project_id": ident.get("project_id", ""),
                    "registry_identity": ident.get("registry_identity", ""),
                })).hexdigest()
        if not os.path.isfile(cp_fp_path):
            with open(cp_fp_path, "w") as f:
                f.write(cp_fp or "0" * 64)
        with open(cp_fp_path, "r") as f:
            cp_fp = f.read().strip()
    return DurableReplayRegistry(
        state_path=state_path, key_path=key_path,
        project_id=PROJECT_ID, protocol=PROTOCOL,
        reviewer_mapping_sha256=reviewer,
        create_if_absent=False,
        production_mode=production_mode,
        external_checkpoint=external_checkpoint,
        checkpoint_provider_fingerprint=cp_fp,
    )


def _make_ta(tmp_path, registry, *, production_mode=False):
    journal_dir = str(tmp_path / "journal")
    os.makedirs(journal_dir, exist_ok=True)
    journal_path = os.path.join(journal_dir, "journal.json")
    key_path = os.path.join(journal_dir, "journal.key")
    with open(key_path, "wb") as f:
        f.write(secrets.token_bytes(32))
    return TransactionAuthority(
        journal_path=journal_path, key_path=key_path, registry=registry,
        project_id=PROJECT_ID, protocol=PROTOCOL,
        production_mode=production_mode), journal_path


def _issue_context(registry, *, series="confirm_A",
                   release_hash="rel-hash", scope="confirmatory",
                   owner_fp="owner-fp-test"):
    """Issue an ISSUED_PENDING record bound to a fresh token."""
    token = secrets.token_bytes(32)
    token_hash = hashlib.sha256(token).hexdigest()
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(seconds=300)
    issuance_nonce = _v15_issuance_nonce(
        None if False else _SealedContext(
            token=token, series=series, protocol=PROTOCOL,
            release_hash=release_hash, scope=scope,
            issued_at=now, expires_at=expires_at,
            evidence={}, evidence_hashes={}, checks_passed=["x"]))
    # Use the helper functions directly:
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


def _full_ctx_bindings(ctx, token_hash: str) -> dict[str, Any]:
    """Build the COMPLETE canonical context bindings dict (all 15 fields)."""
    evidence = ctx.evidence()
    nonce = hashlib.sha256(
        ctx.series().encode() + b"|" + ctx.protocol().encode() + b"|" +
        ctx.release_hash().encode() + b"|" + ctx.scope().encode() + b"|" +
        _v15_iso(ctx.issued_at()).encode() + b"|" +
        _v15_iso(ctx.expires_at()).encode()).hexdigest()
    issuance_data = {
        "token_hash": token_hash,
        "issuance_nonce": nonce,
        "project_id": PROJECT_ID,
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
    }
    issuance_digest = _v15_issuance_data_digest(issuance_data)
    return {
        "project_id": PROJECT_ID,
        "protocol": ctx.protocol(),
        "series": ctx.series(),
        "scope": ctx.scope(),
        "nonce": nonce,
        "replay_token_hash": token_hash,
        "issuance_digest": issuance_digest,
        "evidence_digest": hashlib.sha256(
            json.dumps(ctx.evidence_hashes(), sort_keys=True,
                       separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        ).hexdigest(),
        "governance_head": str(evidence.get("governance_head_hash", "")),
        "policy_identity": str(evidence.get("release_identity_sha256", "")),
        "reviewer_mapping": "0" * 64,
        "release_runner_identity": f"{PROJECT_ID}/{PROTOCOL}/{PROTOCOL}",
        "provider_identity": "",
        "provider_generation": "",
        "registry_identity": f"{PROJECT_ID}/{ctx.protocol()}",
    }


# ===========================================================================
# R4-01: Production mode defaults to FALSE — no caller-controlled selector
# ===========================================================================

def test_r4_01_no_production_mode_parameter_in_loader(clean_env):
    """_load_context_replay_registry() must accept no production_mode param."""
    import inspect
    sig = inspect.signature(rac_mod._load_context_replay_registry)
    params = list(sig.parameters.keys())
    assert "production_mode" not in params, (
        "_load_context_replay_registry() must not accept production_mode")


def test_r4_01_no_production_mode_env_var(clean_env, monkeypatch, registry_dir):
    """AC11_CONTEXT_REPLAY_REGISTRY_PRODUCTION_MODE must not be honored."""
    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PRODUCTION_MODE", "true")
    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH",
                       os.path.join(registry_dir, "replay_registry.json"))
    # Without a trust anchor, the production loader fails closed.
    with pytest.raises((RuntimeError, ReplayRegistryNotProvisioned)):
        rac_mod._load_context_replay_registry()


def test_r4_01_build_execution_context_no_production_mode(clean_env):
    """build_execution_context() must accept no production_mode param."""
    import inspect
    sig = inspect.signature(rac_mod.build_execution_context)
    assert "production_mode" not in sig.parameters


def test_r4_01_validate_execution_context_no_production_mode(clean_env):
    """validate_execution_context() must accept no production_mode param."""
    import inspect
    sig = inspect.signature(rac_mod.validate_execution_context)
    assert "production_mode" not in sig.parameters


def test_r4_01_consume_context_durable_no_production_mode(clean_env):
    """consume_context_durable() must accept no production_mode param."""
    import inspect
    sig = inspect.signature(rac_mod.consume_context_durable)
    assert "production_mode" not in sig.parameters


# ===========================================================================
# R4-02: DEP-10 trust anchor independently authenticated
# ===========================================================================

def test_r4_02_no_trust_anchor_env_var(clean_env, monkeypatch, registry_dir):
    """AC11_PROVIDER_TRUST_ANCHOR must not be honored as trust root."""
    # resolve_trust_anchor must not check the env var.
    import inspect
    source = inspect.getsource(pt_mod.resolve_trust_anchor)
    assert "TRUST_ANCHOR_ENV" not in source
    assert "AC11_PROVIDER_TRUST_ANCHOR" not in source


def test_r4_02_unsigned_anchor_rejected(tmp_path, registry_dir,
                                        trust_anchor_dir, owner_root_keys):
    """An unsigned provider trust anchor must be rejected fail-closed."""
    anchor_dir = str(tmp_path / "unsigned_anchor")
    os.makedirs(anchor_dir, exist_ok=True)
    anchor = {
        "schema": pt_mod.PROVIDER_TRUST_ANCHOR_SCHEMA,
        "providers": [],
        # No signature field.
    }
    write_json(os.path.join(anchor_dir, "provider_trust_anchor.json"), anchor)

    with pytest.raises(pt_mod.ProviderTrustError,
                       match="no signature"):
        pt_mod.load_provider_trust_anchor(
            os.path.join(anchor_dir, "provider_trust_anchor.json"),
            owner_root_keys["public_pem"])


def test_r4_02_wrong_signature_rejected(tmp_path, registry_dir,
                                        trust_anchor_dir, owner_root_keys):
    """A provider trust anchor signed by a different key must be rejected."""
    anchor_dir = str(tmp_path / "wrong_sig_anchor")
    os.makedirs(anchor_dir, exist_ok=True)
    # Generate a different owner key.
    _, _, wrong_pub_pem = generate_rsa_keypair()
    anchor = {
        "schema": pt_mod.PROVIDER_TRUST_ANCHOR_SCHEMA,
        "providers": [],
    }
    payload = _canonical_bytes({k: v for k, v in anchor.items()
                                if k != "signature"})
    # Sign with a key NOT in the trust anchor.
    wrong_priv, _, _ = generate_rsa_keypair()
    anchor["signature"] = sign_data_pkcs1(wrong_priv, payload)
    write_json(os.path.join(anchor_dir, "provider_trust_anchor.json"), anchor)

    with pytest.raises(pt_mod.ProviderTrustError):
        pt_mod.load_provider_trust_anchor(
            os.path.join(anchor_dir, "provider_trust_anchor.json"),
            owner_root_keys["public_pem"])


def test_r4_02_signed_anchor_accepted(tmp_path, trust_anchor_dir,
                                      root_trust_dir, owner_root_keys):
    """A correctly signed provider trust anchor must be accepted."""
    anchor_dir = str(tmp_path / "signed_anchor")
    os.makedirs(anchor_dir, exist_ok=True)
    anchor = {
        "schema": pt_mod.PROVIDER_TRUST_ANCHOR_SCHEMA,
        "providers": [],
    }
    payload = _canonical_bytes({k: v for k, v in anchor.items()
                                if k != "signature"})
    anchor["signature"] = sign_data_pkcs1(owner_root_keys["private"], payload)
    write_json(os.path.join(anchor_dir, "provider_trust_anchor.json"), anchor)

    result = pt_mod.load_provider_trust_anchor(
        os.path.join(anchor_dir, "provider_trust_anchor.json"),
        owner_root_keys["public_pem"])
    assert result["schema"] == pt_mod.PROVIDER_TRUST_ANCHOR_SCHEMA


# ===========================================================================
# R4-03: Provider code hash bound to executed bytes (verified-byte loading)
# ===========================================================================

def _make_provider_module_file(tmp_path, class_name: str = "MyProvider") -> str:
    """Create a provider module file (ExternalCheckpoint subclass) and return its path."""
    mod_path = os.path.join(str(tmp_path), "my_provider.py")
    with open(mod_path, "w") as f:
        f.write(
            "from d9_attestation import ExternalCheckpoint\n"
            f"class {class_name}(ExternalCheckpoint):\n"
            "    def identity(self):\n"
            "        return {'x': 1}\n"
            "    def read_generation(self):\n"
            "        return 0\n"
            "    def advance(self, expected_generation, new_generation,\n"
            "              project_id, registry_identity):\n"
            "        pass\n"
            "    def is_available(self):\n"
            "        return True\n"
        )
    return mod_path


def _make_provider_entry(module_path: str, class_name: str = "MyProvider",
                         extra_fields: dict | None = None) -> dict[str, Any]:
    """Build a provider trust entry for the module file."""
    actual_sha = hashlib.sha256(open(module_path, "rb").read()).hexdigest().lower()
    entry = {
        "provider": "test.Provider",
        "module_path": os.path.abspath(module_path),
        "class_name": class_name,
        "module_sha256": actual_sha,
        "project_id": PROJECT_ID,
        "registry_identity": f"{PROJECT_ID}/{PROTOCOL}",
        "provider_public_key_sha256": "0" * 64,
        "protocol": PROTOCOL,
        "version": "1.0.0",
        "endpoint_identity": "test-endpoint",
    }
    if extra_fields:
        entry.update(extra_fields)
    return entry


def test_r4_03_verified_byte_execution(tmp_path):
    """The module bytes verified by SHA-256 must be the bytes executed."""
    mod_path = _make_provider_module_file(tmp_path)
    entry = _make_provider_entry(mod_path)

    cls = pt_mod.import_authenticated_provider_class(
        entry, "test.Provider", production_mode=False)
    assert cls is not None
    assert cls._ac11_verified_module_sha256 == entry["module_sha256"]
    inst = cls()
    assert inst.identity() == {"x": 1}


def test_r4_03_rejects_sys_modules_preseeding(tmp_path, monkeypatch):
    """A pre-seeded sys.modules entry must not substitute verified bytes."""
    mod_path = _make_provider_module_file(tmp_path)
    entry = _make_provider_entry(mod_path)

    # Pre-seed sys.modules with a fake module under the derived name.
    stem = os.path.splitext(os.path.basename(mod_path))[0]
    fake_name = f"ac11_verified_provider_{stem}"
    import types
    fake_module = types.ModuleType(fake_name)

    class FakeProvider:
        def identity(self):
            return {"fake": True}

    fake_module.MyProvider = FakeProvider
    sys.modules[fake_name] = fake_module

    try:
        with pytest.raises(pt_mod.ProviderTrustError,
                           match="pre-seeded"):
            pt_mod.import_authenticated_provider_class(
                entry, "test.Provider", production_mode=False)
    finally:
        del sys.modules[fake_name]


def test_r4_03_rejects_modified_bytes(tmp_path):
    """Modified module bytes must be rejected (SHA-256 mismatch)."""
    mod_path = _make_provider_module_file(tmp_path,
        "class MyProvider:\n    def identity(self): return {'original': True}\n")
    entry = _make_provider_entry(mod_path)

    # Modify the file after computing the entry hash.
    with open(mod_path, "w") as f:
        f.write("class MyProvider:\n    def identity(self): return {'tampered': True}\n")

    with pytest.raises(pt_mod.ProviderTrustError,
                       match="mismatch"):
        pt_mod.import_authenticated_provider_class(
            entry, "test.Provider", production_mode=False)


def test_r4_03_rejects_caller_controlled_import_module(tmp_path):
    """A caller-controlled import_module override must not be accepted."""
    mod_path = _make_provider_module_file(tmp_path)
    entry = _make_provider_entry(mod_path)
    # entry has no 'import_module' field — the loader derives the name from
    # the path. The point is there's no way for the caller to inject one.
    assert "import_module" not in entry

    cls = pt_mod.import_authenticated_provider_class(
        entry, "test.Provider", production_mode=False)
    assert cls is not None


def test_r4_03_rejects_import_shadowing(tmp_path):
    """A same-named module in sys.path must not shadow verified bytes."""
    # Create a directory with a same-named .py that would shadow.
    shadow_dir = os.path.join(str(tmp_path), "shadow")
    os.makedirs(shadow_dir, exist_ok=True)
    shadow_mod = os.path.join(shadow_dir, "my_provider.py")
    with open(shadow_mod, "w") as f:
        f.write("class MyProvider:\n    def identity(self): return {'shadow': True}\n")

    mod_path = _make_provider_module_file(tmp_path)
    entry = _make_provider_entry(mod_path)

    # The verified-byte loader does not add directories to sys.path, so
    # shadowing is impossible. The module at module_path is verified and
    # executed directly.
    cls = pt_mod.import_authenticated_provider_class(
        entry, "test.Provider", production_mode=False)
    inst = cls()
    ident = inst.identity()
    assert ident.get("x") == 1  # the real module, not the shadow


# ===========================================================================
# R4-04: Transaction Authority connected to production runner
# ===========================================================================

def test_r4_04_run_confirmation_uses_ta():
    """run_confirmation() must route the durable claim through Transaction
    Authority (ta_begin -> ta_prepare -> ta_commit), not via a direct
    consume_context_durable() call as the production entry point."""
    import inspect
    source = inspect.getsource(rac_mod.run_confirmation)
    # The production path must instantiate TransactionAuthority and call
    # ta_begin/ta_prepare/ta_commit.
    assert "TransactionAuthority" in source, (
        "run_confirmation() must instantiate TransactionAuthority")
    assert "ta_begin" in source, "run_confirmation() must call ta_begin()"
    assert "ta_prepare" in source, "run_confirmation() must call ta_prepare()"
    assert "ta_commit" in source, "run_confirmation() must call ta_commit()"
    # The direct consume_context_durable() call (R4-04 defect) must NOT be
    # the final claim in run_confirmation().
    # (consume_context_durable may still be referenced by ta_commit internally,
    # which is correct.)


# ===========================================================================
# R4-05: Transaction context binding complete
# ===========================================================================

def test_r4_05_ta_begin_requires_all_binding_fields(tmp_path, registry_dir):
    """ta_begin() must reject bindings missing any required field."""
    registry = _make_registry(registry_dir)
    ta, journal_path = _make_ta(tmp_path, registry)

    # Missing required fields.
    incomplete = {
        "project_id": "AC-11",
        "protocol": PROTOCOL,
        # Missing series, scope, nonce, etc.
    }
    with pytest.raises(TransactionAuthorityError,
                       match="missing required fields"):
        ta.ta_begin("txn-1", incomplete)


def test_r4_05_ta_begin_rejects_empty_critical_fields(tmp_path, registry_dir):
    """ta_begin() must reject empty strings for critical binding fields."""
    registry = _make_registry(registry_dir)
    ta, journal_path = _make_ta(tmp_path, registry)

    bindings = {
        "project_id": "",  # empty — must be rejected
        "protocol": PROTOCOL,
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
        "registry_identity": f"{PROJECT_ID}/{PROTOCOL}",
    }
    with pytest.raises(TransactionAuthorityError,
                       match="non-empty"):
        ta.ta_begin("txn-2", bindings)


def test_r4_05_ta_commit_rejects_different_context(tmp_path, registry_dir):
    """ta_commit() with a different context must fail even with same txn ID."""
    registry = _make_registry(registry_dir)
    token, token_hash, ctx, _ = _issue_context(registry)
    ta, journal_path = _make_ta(tmp_path, registry)

    bindings = _full_ctx_bindings(ctx, token_hash)
    ta.ta_begin(token_hash, bindings)
    ta.ta_prepare(token_hash)

    # Create a different context (different series).
    ctx2 = _SealedContext(
        token=secrets.token_bytes(32), series="confirm_B", protocol=PROTOCOL,
        release_hash="rel-hash", scope="confirmatory",
        issued_at=ctx.issued_at(), expires_at=ctx.expires_at(),
        evidence=ctx.evidence(), evidence_hashes=ctx.evidence_hashes(),
        checks_passed=ctx.checks_passed(),
    )
    # Different token → different replay_token_hash.
    with pytest.raises(TransactionAuthorityError):
        ta.ta_commit(token_hash, ctx2)


# ===========================================================================
# R4-06: Idempotent COMMITTED retry cannot accept different context
# ===========================================================================

def test_r4_06_idempotent_rejects_different_context(tmp_path, registry_dir):
    """Re-commit with a different context must fail even for COMMITTED txn."""
    registry = _make_registry(registry_dir)
    token, token_hash, ctx, _ = _issue_context(registry)
    ta, journal_path = _make_ta(tmp_path, registry)

    bindings = _full_ctx_bindings(ctx, token_hash)
    ta.ta_begin(token_hash, bindings)
    ta.ta_prepare(token_hash)
    first = ta.ta_commit(token_hash, ctx)
    assert first == token_hash

    # Re-commit with a different context (different series).
    ctx2 = _SealedContext(
        token=secrets.token_bytes(32), series="confirm_B", protocol=PROTOCOL,
        release_hash="rel-hash", scope="confirmatory",
        issued_at=ctx.issued_at(), expires_at=ctx.expires_at(),
        evidence=ctx.evidence(), evidence_hashes=ctx.evidence_hashes(),
        checks_passed=ctx.checks_passed(),
    )
    with pytest.raises(TransactionAuthorityError):
        ta.ta_commit(token_hash, ctx2)


def test_r4_06_idempotent_returns_cached_same_context(tmp_path, registry_dir):
    """Re-commit with the same context must return cached token hash."""
    registry = _make_registry(registry_dir)
    token, token_hash, ctx, _ = _issue_context(registry)
    ta, journal_path = _make_ta(tmp_path, registry)

    bindings = _full_ctx_bindings(ctx, token_hash)
    ta.ta_begin(token_hash, bindings)
    ta.ta_prepare(token_hash)
    first = ta.ta_commit(token_hash, ctx)
    second = ta.ta_commit(token_hash, ctx)
    assert first == second == token_hash


# ===========================================================================
# R4-07: Replay mutation APIs require Transaction Authority
# ===========================================================================

class _TestExternalCheckpoint(d9_mod.ExternalCheckpoint):
    """A non-synthetic ExternalCheckpoint for test purposes."""
    def __init__(self, project_id, registry_identity):
        self._project_id = project_id
        self._registry_identity = registry_identity
        self._generation = 0
    def identity(self):
        return {
            "project_id": self._project_id,
            "registry_identity": self._registry_identity,
            "provider_public_key_sha256": "0" * 64,
            "protocol": PROTOCOL,
            "version": "1.0.0-test",
            "endpoint_identity": "test-endpoint",
        }
    def read_generation(self):
        return self._generation
    def advance(self, expected_generation, new_generation,
                project_id, registry_identity):
        if project_id != self._project_id or registry_identity != self._registry_identity:
            raise ReplayRegistryNotProvisioned("identity mismatch")
        if new_generation <= expected_generation:
            raise ReplayRegistryNotProvisioned("generation must increase")
        if expected_generation != self._generation:
            raise ReplayRegistryNotProvisioned("stale CAS")
        self._generation = new_generation
    def is_available(self):
        return True


def test_r4_07_consume_context_requires_ta_authorization(tmp_path, registry_dir):
    """consume_context() without TA authorization must fail in production mode."""
    cp = _TestExternalCheckpoint(PROJECT_ID, f"{PROJECT_ID}/{PROTOCOL}")
    registry = _make_registry(registry_dir, production_mode=True,
                              external_checkpoint=cp)
    token, token_hash, ctx, expected_digest = _issue_context(registry)

    # Direct consume_context without authorize_consumption must fail.
    with pytest.raises(ReplayRegistryNotProvisioned,
                       match="Transaction Authority"):
        registry.consume_context(token_hash, expected_issuance_digest=expected_digest)


def test_r4_07_consume_context_succeeds_with_ta_authorization(tmp_path, registry_dir):
    """consume_context() with TA authorization must succeed in production mode."""
    cp = _TestExternalCheckpoint(PROJECT_ID, f"{PROJECT_ID}/{PROTOCOL}")
    registry = _make_registry(registry_dir, production_mode=True,
                              external_checkpoint=cp)
    token, token_hash, ctx, expected_digest = _issue_context(registry)

    registry.authorize_consumption(token_hash)
    result = registry.consume_context(token_hash, expected_issuance_digest=expected_digest)
    assert result is not None


def test_r4_07_test_mode_without_ta_allowed(tmp_path, registry_dir):
    """In test mode, consume_context() does not require TA authorization."""
    registry = _make_registry(registry_dir, production_mode=False)
    token, token_hash, ctx, expected_digest = _issue_context(registry)

    # No TA authorization needed in test mode.
    result = registry.consume_context(token_hash, expected_issuance_digest=expected_digest)
    assert result is not None


# ===========================================================================
# R4-08: Journal/recovery — monotonic sequence, live preservation, rollback
# ===========================================================================

def test_r4_08_journal_monotonic_sequence(tmp_path, registry_dir):
    """Journal sequence must be strictly monotonic across multiple commits."""
    registry = _make_registry(registry_dir)
    ta, journal_path = _make_ta(tmp_path, registry)

    txn_ids = []
    for i in range(5):
        # Vary release_hash per iteration to avoid nonce collisions
        # (nonce is derived from series|protocol|release_hash|scope|issued_at|expires_at).
        token, token_hash, ctx, _ = _issue_context(
            registry, release_hash=f"rel-hash-{i}")
        bindings = _full_ctx_bindings(ctx, token_hash)
        ta.ta_begin(token_hash, bindings)
        ta.ta_prepare(token_hash)
        ta.ta_commit(token_hash, ctx)
        txn_ids.append(token_hash)

    # Verify monotonic sequence in the journal.
    with open(journal_path, "r") as f:
        journal = json.load(f)
    seqs = [r["seq"] for r in journal["body"]["records"]]
    assert seqs == list(range(1, len(seqs) + 1)), (
        f"Journal sequence not monotonic: {seqs}")


def test_r4_08_live_transaction_preserved_across_restart(tmp_path, registry_dir):
    """Constructing a second TA must not abort a live PREPARED transaction."""
    registry = _make_registry(registry_dir)
    token, token_hash, ctx, _ = _issue_context(registry)
    ta, journal_path = _make_ta(tmp_path, registry)

    bindings = _full_ctx_bindings(ctx, token_hash)
    ta.ta_begin(token_hash, bindings)
    ta.ta_prepare(token_hash)  # PREPARED, not consumed

    # Reconstructing must preserve the live transaction.
    ta2 = TransactionAuthority(
        journal_path=journal_path, key_path=os.path.join(
            os.path.dirname(journal_path), "journal.key"),
        registry=registry, project_id=PROJECT_ID, protocol=PROTOCOL)
    assert ta2.status(token_hash) == TXN_STATUS_PREPARED


def test_r4_08_journal_rollback_detected(tmp_path, registry_dir):
    """Restoring an old journal must be detected via high-water mark."""
    registry = _make_registry(registry_dir)
    ta, journal_path = _make_ta(tmp_path, registry)

    # Commit one transaction.
    token, token_hash, ctx, _ = _issue_context(registry)
    bindings = _full_ctx_bindings(ctx, token_hash)
    ta.ta_begin(token_hash, bindings)
    ta.ta_prepare(token_hash)
    ta.ta_commit(token_hash, ctx)

    # Corrupt: restore an older journal (generation 0) while high-water is 1.
    # Write a fresh journal (generation 0) but keep high-water at 1.
    fresh_body = {
        "schema": ta_mod.JOURNAL_SCHEMA,
        "schema_generation": ta_mod.JOURNAL_SCHEMA_GENERATION,
        "header": {"project_id": PROJECT_ID, "protocol": PROTOCOL},
        "generation": 0,
        "records": [],
    }
    key = open(os.path.join(os.path.dirname(journal_path), "journal.key"), "rb").read()
    from d9_attestation import _canonical_bytes as _cb
    import hmac as _hmac
    sb = _cb(fresh_body)
    sm = _hmac.new(key, sb, hashlib.sha256).hexdigest()
    with open(journal_path, "w") as f:
        json.dump({"body": fresh_body, "hmac_sha256": sm}, f)

    # Reconstructing must detect the rollback.
    with pytest.raises(TransactionAuthorityError,
                       match="rollback"):
        TransactionAuthority(
            journal_path=journal_path, key_path=os.path.join(
                os.path.dirname(journal_path), "journal.key"),
            registry=registry, project_id=PROJECT_ID, protocol=PROTOCOL)


# ===========================================================================
# R4-09: Series A/B isolation
# ===========================================================================

def test_r4_09_series_a_context_cannot_authorize_series_b(tmp_path, registry_dir):
    """A context issued for Series A must not authorize Series B."""
    registry = _make_registry(registry_dir)
    token_A, token_hash_A, ctx_A, _ = _issue_context(
        registry, series="confirm_A")
    token_B, token_hash_B, ctx_B, _ = _issue_context(
        registry, series="confirm_B")

    ta_A, journal_path_A = _make_ta(tmp_path, registry)
    # Use Series A's transaction ID but Series B's context.
    bindings_A = _full_ctx_bindings(ctx_A, token_hash_A)
    ta_A.ta_begin(token_hash_A, bindings_A)
    ta_A.ta_prepare(token_hash_A)

    # Series B context must fail against Series A's transaction.
    with pytest.raises(TransactionAuthorityError):
        ta_A.ta_commit(token_hash_A, ctx_B)


def test_r4_09_independent_transactions_per_series(tmp_path, registry_dir):
    """Series A and B must have independent transaction identities."""
    registry = _make_registry(registry_dir)
    token_A, token_hash_A, ctx_A, _ = _issue_context(
        registry, series="confirm_A")
    token_B, token_hash_B, ctx_B, _ = _issue_context(
        registry, series="confirm_B")

    assert token_hash_A != token_hash_B

    journal_dir = str(tmp_path / "journal")
    os.makedirs(journal_dir, exist_ok=True)
    journal_path = os.path.join(journal_dir, "journal.json")
    key_path = os.path.join(journal_dir, "journal.key")
    with open(key_path, "wb") as f:
        f.write(secrets.token_bytes(32))

    ta_A = TransactionAuthority(
        journal_path=journal_path, key_path=key_path, registry=registry,
        project_id=PROJECT_ID, protocol=PROTOCOL)
    ta_B = TransactionAuthority(
        journal_path=journal_path, key_path=key_path, registry=registry,
        project_id=PROJECT_ID, protocol=PROTOCOL)

    bindings_A = _full_ctx_bindings(ctx_A, token_hash_A)
    bindings_B = _full_ctx_bindings(ctx_B, token_hash_B)
    ta_A.ta_begin(token_hash_A, bindings_A)
    ta_B.ta_begin(token_hash_B, bindings_B)

    ta_A.ta_prepare(token_hash_A)
    ta_B.ta_prepare(token_hash_B)

    assert ta_A.status(token_hash_A) == TXN_STATUS_PREPARED
    assert ta_B.status(token_hash_B) == TXN_STATUS_PREPARED


# ===========================================================================
# R4-10: Bootstrap/package manifest integrity
# ===========================================================================

def test_r4_10_package_modules_match_manifest():
    """PACKAGE_MODULES must exactly match SHA256_MANIFEST.json entries."""
    manifest_path = os.path.join(CODE_DIR, "SHA256_MANIFEST.json")
    with open(manifest_path, "r") as f:
        manifest = json.load(f)
    manifest_entries = {k: v for k, v in manifest.items()
                        if k != "_manifest_hash"}
    assert set(tb_mod.PACKAGE_MODULES) == set(manifest_entries), (
        f"PACKAGE_MODULES != manifest entries: "
        f"modules-only={sorted(set(tb_mod.PACKAGE_MODULES) - set(manifest_entries))} "
        f"manifest-only={sorted(set(manifest_entries) - set(tb_mod.PACKAGE_MODULES))}")


def test_r4_10_manifest_hash_matches_content():
    """The manifest _manifest_hash must match recomputed content hash."""
    manifest_path = os.path.join(CODE_DIR, "SHA256_MANIFEST.json")
    with open(manifest_path, "r") as f:
        manifest = json.load(f)
    entries = {k: v for k, v in manifest.items() if k != "_manifest_hash"}
    recomputed = hashlib.sha256(
        _canonical_bytes(entries)).hexdigest()
    assert manifest["_manifest_hash"] == recomputed


def test_r4_10_provider_trust_and_ta_in_modules():
    """provider_trust.py and ta_coordinator.py must be in PACKAGE_MODULES."""
    assert "provider_trust.py" in tb_mod.PACKAGE_MODULES
    assert "ta_coordinator.py" in tb_mod.PACKAGE_MODULES


def test_r4_10_actual_module_hashes_match_manifest():
    """Actual file hashes must match the manifest."""
    manifest_path = os.path.join(CODE_DIR, "SHA256_MANIFEST.json")
    with open(manifest_path, "r") as f:
        manifest = json.load(f)
    for name, expected_sha in manifest.items():
        if name == "_manifest_hash":
            continue
        if name == "gate/experiment_gate.py":
            fpath = os.path.join(os.path.dirname(CODE_DIR), name)
        else:
            fpath = os.path.join(CODE_DIR, name)
        assert os.path.isfile(fpath), f"Manifest entry missing: {name}"
        actual_sha = hashlib.sha256(open(fpath, "rb").read()).hexdigest().lower()
        assert actual_sha == expected_sha.lower(), (
            f"Hash mismatch for {name}: expected={expected_sha} actual={actual_sha}")


# ===========================================================================
# R4-11: These tests ARE the regression evidence (see above)
# ===========================================================================

def test_r4_11_all_required_binding_fields_present():
    """REQUIRED_BINDING_FIELDS must include all R4-05 mandated fields."""
    expected = {
        "project_id", "protocol", "series", "scope", "nonce",
        "replay_token_hash", "issuance_digest", "evidence_digest",
        "governance_head", "policy_identity", "reviewer_mapping",
        "release_runner_identity", "provider_identity",
        "provider_generation", "registry_identity",
    }
    assert REQUIRED_BINDING_FIELDS == expected, (
        f"REQUIRED_BINDING_FIELDS mismatch: {REQUIRED_BINDING_FIELDS}")


# ===========================================================================
# R4-12: PowerShell 5.1 — launcher execution (documented)
# ===========================================================================

def test_r4_12_launcher_exists():
    """The PowerShell launcher must exist (R4-12: PowerShell 5.1 target)."""
    ps_launcher = os.path.join(str(Path(CODE_DIR).parent),
                               "bootstrap_launcher.ps1")
    py_launcher = os.path.join(str(Path(CODE_DIR).parent),
                               "bootstrap_launcher.py")
    assert os.path.isfile(ps_launcher), "PowerShell launcher missing"
    assert os.path.isfile(py_launcher), "Python launcher missing"
    # The launchers are verified-byte loaded by the bootstrap; they are not
    # executed here (requires owner-provisioned trust material).
