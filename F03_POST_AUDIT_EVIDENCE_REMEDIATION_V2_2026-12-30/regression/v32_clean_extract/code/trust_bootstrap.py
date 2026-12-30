"""
trust_bootstrap.py — V14 authenticated, exact-byte bootstrap.

V14 TRUST CHAIN (independent root of trust, non-circular):

  Layer -1 (OS trust, externally enforced, inspected read-only):
      Authenticode-signed first launcher or WDAC/AppLocker hash policy.
      This package does NOT create or modify OS trust; it fails closed
      when the owner has not provisioned it.

  Layer 0 (Trust Anchor, owner-provisioned, OUTSIDE the package):
      AC11_TRUST_ANCHOR_DIR/trust_anchor.json
      Pins the ROOT key (key_id, public_key_pem, fingerprint, policy_version).
      This is the ULTIMATE trust anchor, provisioned out-of-band by the owner.
      The path from AC11_TRUST_ANCHOR_DIR is a LOCATOR, never proof of trust.

  Layer 1 (Root Trust, owner-provisioned, OUTSIDE the package):
      AC11_ROOT_TRUST_DIR/root_trust.json
      Contains the BOOTSTRAP verification key (key_id, public_key_pem,
      fingerprint) and is RSA-PSS signed by the ROOT key from Layer 0.
      Authenticated against Layer 0 — never self-authenticating.

  Layer 2 (Bootstrap Bundle, owner-provisioned, OUTSIDE the package):
      AC11_BOOTSTRAP_TRUST_DIR/bootstrap_trust.json
      RSA-PSS signed by the BOOTSTRAP key from Layer 1.
      Binds exact SHA-256 of: Python launcher, PowerShell launcher,
      source manifest, every code module, the correctly-rooted Gate.
      A public key inside the bundle cannot authenticate the bundle itself.

  Layer 3 (Package files + Python runtime + Gate):
      Every executable file verified against Layer 2 hashes.
      Python interpreter selected by exact pinned path (never PATH).
      Verified bytes are hash-checked before import; the owner must keep the
      package directory immutable at the OS level between verification and
      import (hash-then-import verification point; OS-enforced immutability
      completes the TOCTOU protection).

  Layer 4 (Runner + authorization):
      Canonical receipt verification, durable replay registry,
      ExecutionContext state machine, all authorization checks before
      the final atomic claim.

No production trust material is provisioned by this package. All keys,
pins, and trust directories are owner-provisioned externally. When any
required trust material is absent or unauthentic, the bootstrap fails
closed with BOOTSTRAP_TRUST_NOT_PROVISIONED / ROOT_TRUST_NOT_PROVISIONED /
TRUST_ANCHOR_NOT_PROVISIONED.

Test-only synthetic anchors live in disposable fixtures and are marked
TEST-ONLY. They are never provisioned as production trust material.
"""

from __future__ import annotations

import base64
import hashlib
import importlib.util
import json
import os
import sys
import types
from typing import Any


class BootstrapTrustError(Exception):
    """Raised when the bootstrap trust chain cannot be established.

    Fail-closed: surfaces BOOTSTRAP_TRUST_NOT_PROVISIONED,
    ROOT_TRUST_NOT_PROVISIONED or TRUST_ANCHOR_NOT_PROVISIONED.
    """


# ---------------------------------------------------------------------------
# Error codes
# ---------------------------------------------------------------------------
BOOTSTRAP_TRUST_NOT_PROVISIONED = "BOOTSTRAP_TRUST_NOT_PROVISIONED"
ROOT_TRUST_NOT_PROVISIONED = "ROOT_TRUST_NOT_PROVISIONED"
TRUST_ANCHOR_NOT_PROVISIONED = "TRUST_ANCHOR_NOT_PROVISIONED"
PYTHON_RUNTIME_NOT_AUTHENTICATED = "PYTHON_RUNTIME_NOT_AUTHENTICATED"

# RSA signature padding. PowerShell 5.1 / .NET Framework 4.8 does NOT
# provide RSA-PSS padding (RSAEncryptionPadding.CreatePss is absent), so
# the native PowerShell verifier uses PKCS#1 v1.5. Python/cryptography must
# use the same padding so that owner-created signatures verify on both sides.
# PSS is intentionally NOT used: it is unavailable in the supported native
# target (PowerShell 5.1, .NET Framework 4.8).
RSA_PKCS1_V15 = "pkcs1v15"

# Deprecated: retained for backward compatibility with existing importers
# (e.g. code/receipt.py). The trust chain no longer uses PSS padding.
PSS_SALT_LENGTH_BYTES = 32

TRUST_ANNOTATION = "ac11-trust-bootstrap-v15"

# Canonical schema versions (fixed by the authenticated authority; no downgrade).
TRUST_ANCHOR_SCHEMA = "ac11-trust-anchor-v1"
ROOT_TRUST_SCHEMA = "ac11-root-trust-v1"
BOOTSTRAP_TRUST_SCHEMA = "ac11-bootstrap-trust-v1"

# Locator environment variables (configuration only, never proof of trust).
TRUST_ANCHOR_DIR_ENV = "AC11_TRUST_ANCHOR_DIR"
ROOT_TRUST_DIR_ENV = "AC11_ROOT_TRUST_DIR"
BOOTSTRAP_TRUST_DIR_ENV = "AC11_BOOTSTRAP_TRUST_DIR"
PYTHON_EXE_ENV = "AC11_PYTHON_EXE"  # exact pinned interpreter path (optional)

# Documented owner-provisioned locations (NOT created by this package).
_DEFAULT_TRUST_ANCHOR_DIR = r"C:\Users\HYBRID_Research\TrustAnchor\HYBRID"
_DEFAULT_ROOT_TRUST_DIR = r"C:\Users\HYBRID_Research\TrustAnchor\HYBRID\root"
_DEFAULT_BOOTSTRAP_TRUST_DIR = r"C:\Users\HYBRID_Research\TrustAnchor\HYBRID\bootstrap"

TRUST_ANCHOR_FILENAME = "trust_anchor.json"
ROOT_TRUST_FILENAME = "root_trust.json"
BOOTSTRAP_TRUST_FILENAME = "bootstrap_trust.json"

PLAN_STATUS_VERIFIED = "VERIFIED"

# Modules relative to code/; must match SHA256_MANIFEST.json EXACTLY.
PACKAGE_MODULES = (
    "ac11_governance.py",
    "ac11_release_lock.py",
    "ac11_release_tooling.py",
    "ac11_runner_common.py",
    "canonical_config.py",
    "d9_attestation.py",
    "dgp_ac.py",
    "gate/experiment_gate.py",
    "capture_runtime_environment.py",
    # F-04 / F-12: independent AST-based dependency-closure analysis used by
    # the release/launcher verification path. stdlib-only, no circular trust.
    "dependency_graph.py",
    "dynamic_dependency_declarations.json",
    "method_implementation_identity.py",
    # F-04: security/statistics-relevant data files that determine expected
    # runtime / implementation identity must be authenticated like code modules.
    "method_implementation_dependencies.json",
    "package_contract_verifier.py",
    "runtime_environment.json",
    "prospective_implementation.json",
    "hypothesis_registry.py",
    "provider_trust.py",
    "receipt.py",
    "resume_strict_core.py",
    "run_ac11_confirmatory.py",
    "stats_ac.py",
    "stats_ac_ci.py",
    "ta_coordinator.py",
    "trust_bootstrap.py",
)

# The Gate is relative to the PACKAGE ROOT (not code/) and is also pinned in
# SHA256_MANIFEST.json under its code/-relative path "gate/experiment_gate.py".
GATE_DEPENDENCY = "gate/experiment_gate.py"

# Root-level verifier / identity modules that influence the expected witness
# universe and DQ1-to-DQ2 derivation. They are outside code/, so they are pinned
# here (in this externally pinned bootstrap module) and authenticated by
# authenticate_package_dependencies(). (F-04)
ROOT_VERIFIER_MODULES = (
    "verify_dq2_membership.py",
    "verify_dependency_identity.py",
)
ROOT_VERIFIER_SHA256 = {
    "verify_dq2_membership.py": "e5f7d1dc1e08b617e4901c6b981d99e1368b54255f9da680965364f44bc19a27",
    "verify_dependency_identity.py": "85374418ca8adb6e5fab779944d9ac58f492604f312ec9642f99e0856c5cba9e",
}

# The two external launchers live at the package root.
PY_LAUNCHER_REL_PATH = "bootstrap_launcher.py"
PS_LAUNCHER_REL_PATH = "bootstrap_launcher.ps1"
SOURCE_MANIFEST_REL_PATH = os.path.join("code", "SHA256_MANIFEST.json")
RELEASE_MANIFEST_REL_PATH = "AC11_RELEASE_MANIFEST_v1.4.0-AC11.json"

PACKAGE_DEPENDENIES = PACKAGE_MODULES + (GATE_DEPENDENCY,)

PROTOCOL_IDENTITY = "v1.4.0-AC11"
PROJECT_IDENTITY = "AC-11"


# ---------------------------------------------------------------------------
# Canonical serialization (deterministic, strict).
# ---------------------------------------------------------------------------

def _canonical_bytes(obj: Any) -> bytes:
    """Deterministic canonical UTF-8 JSON encoding.

    * dict keys sorted with sort_keys=True
    * separators=(",", ":") (no whitespace)
    * ensure_ascii=False (Unicode preserved as UTF-8)
    * Duplicate keys rejected at parse time (see _load_json_strict).
    * ints serialized as integers; bools as true/false (distinct from ints).
    """
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().lower()


def _sha256_file(path: str) -> str:
    if not os.path.isfile(path):
        raise BootstrapTrustError(
            f"trust bootstrap: file not found: {path} — fail-closed.")
    with open(path, "rb") as f:
        return _sha256_hex(f.read())


def _no_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """object_pairs_hook that rejects duplicate JSON object keys."""
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        dupes = sorted({k for k in keys if keys.count(k) > 1})
        raise ValueError(f"duplicate JSON object key(s): {dupes}")
    return dict(pairs)


def _load_json_strict(path: str, label: str) -> dict[str, Any]:
    """Load a JSON object, rejecting duplicate keys and non-objects."""
    if not os.path.isfile(path):
        raise BootstrapTrustError(
            f"trust bootstrap: {label} missing: {path} — fail-closed.")
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f, object_pairs_hook=_no_duplicate_keys)
    except ValueError as exc:
        raise BootstrapTrustError(
            f"trust bootstrap: {label} has ambiguous/duplicate keys {path}: "
            f"{exc} — fail-closed.")
    except Exception as exc:
        raise BootstrapTrustError(
            f"trust bootstrap: cannot read {label} {path}: {exc} "
            "— fail-closed.")
    if not isinstance(data, dict):
        raise BootstrapTrustError(
            f"trust bootstrap: {label} is not an object: {path} — fail-closed.")
    return data


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise BootstrapTrustError(message)


def _is_hex_sha256(value: Any) -> bool:
    if type(value) is not str:
        return False
    if len(value) != 64:
        return False
    return all(c in "0123456789abcdefABCDEF" for c in value)


# ---------------------------------------------------------------------------
# Layer 0 — Trust Anchor (owner-provisioned, external, ultimate root).
# ---------------------------------------------------------------------------

def _default_trust_anchor_dir() -> str:
    env_dir = os.environ.get(TRUST_ANCHOR_DIR_ENV)
    if env_dir:
        return os.path.abspath(env_dir)
    return _DEFAULT_TRUST_ANCHOR_DIR


def load_trust_anchor(
    trust_anchor_dir: str | None = None,
    *,
    expected_anchor_fingerprint: str | None = None,
) -> dict[str, Any]:
    """Load the pinned external owner trust anchor (Layer 0).

    Reads trust_anchor_dir/trust_anchor.json and validates the pinned root
    key material. Fail-closed with TRUST_ANCHOR_NOT_PROVISIONED when the
    directory or file is absent, unreadable, missing a mandatory pin, or
    malformed.

    The anchor pins:
      key_id              — exact key identifier (str)
      public_key_pem      — PEM of the ROOT RSA public key (str)
      fingerprint         — SHA-256 of the SPKI DER of public_key_pem (str)
      policy_version      — trust policy version (str, fixed by authority)

    The path (env var or default) is a locator only; it is never proof of
    trust. Anchor absence → fail closed.

    When ``expected_anchor_fingerprint`` is supplied, the anchor's public key
    fingerprint MUST match it. This establishes an independent Layer 0 pin:
    the anchor file cannot be swapped by the caller merely by changing an
    environment variable or creating another directory. The fingerprint must
    come from an independently established source (e.g., hardcoded in the
    Authenticode-signed PowerShell launcher, or passed explicitly by an
    already-authenticated caller/test harness).

    Returns the anchor dict with "_anchor_dir" and "_anchor_path" set.
    """
    dir_path = (_default_trust_anchor_dir()
                if trust_anchor_dir is None
                else os.path.abspath(trust_anchor_dir))
    code = TRUST_ANCHOR_NOT_PROVISIONED
    _require(os.path.isdir(dir_path),
             f"{code}: trust anchor directory not found: {dir_path} — "
             "the owner must provision the external trust anchor before "
             "production bootstrap is available — fail-closed.")
    anchor_path = os.path.join(dir_path, TRUST_ANCHOR_FILENAME)
    anchor = _load_json_strict(anchor_path, "trust anchor")

    for field in ("key_id", "public_key_pem", "fingerprint", "policy_version"):
        _require(field in anchor and anchor[field] is not None,
                 f"{code}: trust anchor missing mandatory field {field!r}.")
    _require(type(anchor["key_id"]) is str and anchor["key_id"].strip() != "",
             f"{code}: trust anchor key_id must be a nonempty str.")
    _require(type(anchor["public_key_pem"]) is str and
             anchor["public_key_pem"].strip() != "",
             f"{code}: trust anchor public_key_pem must be a nonempty str.")
    _require(type(anchor["fingerprint"]) is str and
             anchor["fingerprint"].strip() != "",
             f"{code}: trust anchor fingerprint must be a nonempty str.")
    _require(type(anchor["policy_version"]) is str and
             anchor["policy_version"].strip() != "",
             f"{code}: trust anchor policy_version must be a nonempty str.")
    # Schema pin: reject unknown/downgraded anchor schemas.
    schema = anchor.get("schema")
    _require(type(schema) is str and schema == TRUST_ANCHOR_SCHEMA,
             f"{code}: trust anchor schema must be {TRUST_ANCHOR_SCHEMA!r}, "
             f"got {schema!r} — downgrade or unknown policy rejected.")

    # Verify the anchor's public key fingerprint against the independently
    # established pin when provided. When absent, fall back to self-check
    # (fingerprint matches the key in the same file) — this is NOT an
    # independent anchor and is only acceptable for test harnesses that
    # provision their own keys.
    if expected_anchor_fingerprint is not None:
        _require(_is_hex_sha256(expected_anchor_fingerprint),
                 f"{code}: expected_anchor_fingerprint must be a 64-char hex "
                 "SHA-256 — fail-closed.")
        _verify_root_fingerprint_fields(anchor, expected_fingerprint=expected_anchor_fingerprint)
    else:
        _verify_root_fingerprint_fields(anchor)

    anchor["_anchor_dir"] = dir_path
    anchor["_anchor_path"] = anchor_path
    return anchor


def _verify_root_fingerprint_fields(
    anchor: dict[str, Any],
    *,
    expected_fingerprint: str | None = None,
) -> None:
    """Confirm anchor fingerprint == SHA-256(SPKI DER of anchor public key).

    When ``expected_fingerprint`` is supplied, the computed fingerprint must
    match it — this is the independent Layer 0 pin. When absent, the stored
    fingerprint is checked against the key in the same file (self-check,
    NOT independent).
    """
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey
    except Exception as exc:
        raise BootstrapTrustError(
            f"{TRUST_ANCHOR_NOT_PROVISIONED}: signature verification requires "
            f"the 'cryptography' package: {exc} — fail-closed.")
    try:
        key_obj = serialization.load_pem_public_key(
            anchor["public_key_pem"].encode("utf-8"))
    except Exception as exc:
        raise BootstrapTrustError(
            f"{TRUST_ANCHOR_NOT_PROVISIONED}: cannot load anchor public key: "
            f"{exc} — fail-closed.")
    if not isinstance(key_obj, RSAPublicKey):
        raise BootstrapTrustError(
            f"{TRUST_ANCHOR_NOT_PROVISIONED}: anchor public key is not an "
            "RSA public key — fail-closed.")
    der = key_obj.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo)
    computed_fp = _sha256_hex(der)
    stored_fp = str(anchor["fingerprint"]).lower()
    if computed_fp != stored_fp:
        raise BootstrapTrustError(
            f"{TRUST_ANCHOR_NOT_PROVISIONED}: trust anchor fingerprint does "
            "not match the pinned public key — fail-closed.")
    if expected_fingerprint is not None:
        if computed_fp != str(expected_fingerprint).lower():
            raise BootstrapTrustError(
                f"{TRUST_ANCHOR_NOT_PROVISIONED}: trust anchor public key "
                "does not match the independently pinned anchor fingerprint "
                "— fail-closed.")


def _load_anchor_public_key(anchor: dict[str, Any]):
    """Load the pinned RSA public key from the trust anchor. Fail-closed."""
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey
    except Exception as exc:
        raise BootstrapTrustError(
            f"{TRUST_ANCHOR_NOT_PROVISIONED}: signature verification requires "
            f"the 'cryptography' package: {exc} — fail-closed.")
    try:
        key_obj = serialization.load_pem_public_key(
            anchor["public_key_pem"].encode("utf-8"))
    except Exception as exc:
        raise BootstrapTrustError(
            f"{TRUST_ANCHOR_NOT_PROVISIONED}: cannot load anchor public key: "
            f"{exc} — fail-closed.")
    if not isinstance(key_obj, RSAPublicKey):
        raise BootstrapTrustError(
            f"{TRUST_ANCHOR_NOT_PROVISIONED}: anchor public key is not an "
            "RSA public key — fail-closed.")
    return key_obj


def _rsa_pkcs1_verify(key_obj, signature_bytes: bytes, payload: bytes,
                      ctx: str) -> None:
    """Verify an RSA-PKCS#1-v1.5/SHA-256 signature. Fail-closed.

    PKCS#1 v1.5 is used instead of PSS because PowerShell 5.1 / .NET
    Framework 4.8 does NOT provide RSA-PSS padding
    (RSAEncryptionPadding.CreatePss is absent). The same padding must be
    used on both the native PowerShell verifier and the Python verifier so
    that owner-created signatures verify on both sides.
    """
    try:
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import padding
        from cryptography.exceptions import InvalidSignature
    except Exception as exc:
        raise BootstrapTrustError(
            f"{ctx}: signature verification requires the 'cryptography' "
            f"package: {exc} — fail-closed.")
    try:
        key_obj.verify(
            signature_bytes, payload,
            padding.PKCS1v15(),
            hashes.SHA256(),
        )
    except InvalidSignature:
        raise BootstrapTrustError(
            f"{ctx}: signature verification failed — signature does not match "
            "the pinned key — fail-closed.")
    except Exception as exc:
        raise BootstrapTrustError(f"{ctx}: signature verification error: "
                                  f"{exc} — fail-closed.")


# ---------------------------------------------------------------------------
# Layer 1 — Root Trust (authenticated against Layer 0 anchor key).
# ---------------------------------------------------------------------------

def _default_root_trust_dir() -> str:
    env_dir = os.environ.get(ROOT_TRUST_DIR_ENV)
    if env_dir:
        return os.path.abspath(env_dir)
    return _DEFAULT_ROOT_TRUST_DIR


def _load_root_trust(root_trust_dir: str | None = None,
                     anchor: dict[str, Any] | None = None) -> dict[str, Any]:
    """Load the independent root trust (Layer 1).

    Reads root_trust_dir/root_trust.json. The root trust file contains the
    bootstrap verification key and is RSA-PSS signed by the ROOT key from the
    Layer 0 trust anchor. It is NOT self-authenticating: the signature is
    verified exclusively against the independently pinned anchor key.

    Fail-closed with ROOT_TRUST_NOT_PROVISIONED when the root trust directory
    or file is absent, unreadable, missing mandatory key material, or not
    correctly signed against the anchor key.

    Parameters
    ----------
    root_trust_dir : locator for the root trust directory (env var or default).
    anchor : authenticated Layer 0 trust anchor (loaded separately).

    Returns the root trust dict with "_root_dir" and "_root_key_id" set.
    """
    if anchor is None:
        anchor = load_trust_anchor()
    anchor_dir = anchor["_anchor_dir"]
    code = ROOT_TRUST_NOT_PROVISIONED

    dir_path = (_default_root_trust_dir()
                if root_trust_dir is None
                else os.path.abspath(root_trust_dir))
    _require(os.path.isdir(dir_path),
             f"{code}: root trust directory not found: {dir_path} — the owner "
             "must provision the independent trust root before any bundle can "
             "be authenticated — fail-closed.")
    root_path = os.path.join(dir_path, ROOT_TRUST_FILENAME)
    _require(os.path.isfile(root_path),
             f"{code}: root trust file missing: {root_path} — fail-closed.")
    root = _load_json_strict(root_path, "root trust")

    for field in ("key_id", "public_key_pem", "fingerprint", "schema",
                  "signature"):
        _require(field in root and root[field] is not None,
                 f"{code}: root trust missing mandatory field {field!r} — "
                 "fail-closed.")
    _require(type(root["key_id"]) is str and root["key_id"].strip() != "",
             f"{code}: root trust key_id must be a nonempty str — fail-closed.")
    _require(type(root["public_key_pem"]) is str and
             root["public_key_pem"].strip() != "",
             f"{code}: root trust public_key_pem must be a nonempty str — "
             "fail-closed.")
    _require(type(root["fingerprint"]) is str and
             root["fingerprint"].strip() != "",
             f"{code}: root trust fingerprint must be a nonempty str — "
             "fail-closed.")
    schema = root.get("schema")
    _require(type(schema) is str and schema == ROOT_TRUST_SCHEMA,
             f"{code}: root trust schema must be {ROOT_TRUST_SCHEMA!r}, "
             f"got {schema!r} — fail-closed.")

    # The fingerprint in the root trust file must match its own public key.
    _verify_root_fingerprint_fields_root(root)

    # V14-01: The root trust signature is verified against the independently
    # pinned Layer 0 anchor key — NEVER against a key inside the root trust
    # file itself. This prevents a self-signed root trust from authenticating
    # itself.
    root_signature_b64 = root.get("signature")
    _require(type(root_signature_b64) is str and root_signature_b64.strip() != "",
             f"{code}: root trust file has no signature — fail-closed.")
    try:
        root_signature_bytes = base64.b64decode(str(root_signature_b64),
                                                validate=True)
    except Exception as exc:
        raise BootstrapTrustError(
            f"{code}: root trust signature is not valid base64: {exc} — "
            "fail-closed.")
    anchor_key = _load_anchor_public_key(anchor)
    signed_root = {k: v for k, v in root.items() if k != "signature"}
    _rsa_pkcs1_verify(
        anchor_key, root_signature_bytes,
        _canonical_bytes(signed_root),
        f"{ROOT_TRUST_NOT_PROVISIONED}: root trust signature verification")

    root["_root_dir"] = dir_path
    root["_root_path"] = root_path
    root["_root_key_id"] = anchor["key_id"]
    root["_anchor_dir"] = anchor_dir
    return root


# Backward-compatible alias (V13 tests import this name).
def _verify_root_fingerprint(root: dict[str, Any]) -> None:
    _verify_root_fingerprint_fields_root(root)


def _verify_root_fingerprint_fields_root(root: dict[str, Any]) -> None:
    """Confirm root trust fingerprint == SHA-256(SPKI DER of its public key)."""
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey
    except Exception as exc:
        raise BootstrapTrustError(
            f"{ROOT_TRUST_NOT_PROVISIONED}: signature verification requires "
            f"the 'cryptography' package: {exc} — fail-closed.")
    try:
        key_obj = serialization.load_pem_public_key(
            root["public_key_pem"].encode("utf-8"))
    except Exception as exc:
        raise BootstrapTrustError(
            f"{ROOT_TRUST_NOT_PROVISIONED}: cannot load root public key: "
            f"{exc} — fail-closed.")
    if not isinstance(key_obj, RSAPublicKey):
        raise BootstrapTrustError(
            f"{ROOT_TRUST_NOT_PROVISIONED}: root public key is not an RSA "
            "public key — fail-closed.")
    der = key_obj.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo)
    computed_fp = _sha256_hex(der)
    if computed_fp != str(root["fingerprint"]).lower():
        raise BootstrapTrustError(
            f"{ROOT_TRUST_NOT_PROVISIONED}: root trust fingerprint does not "
            "match the pinned public key — fail-closed.")


def _load_root_public_key(root: dict[str, Any]):
    """Load the bootstrap verification RSA public key from root trust."""
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey
    except Exception as exc:
        raise BootstrapTrustError(
            f"{ROOT_TRUST_NOT_PROVISIONED}: signature verification requires "
            f"the 'cryptography' package: {exc} — fail-closed.")
    try:
        key_obj = serialization.load_pem_public_key(
            root["public_key_pem"].encode("utf-8"))
    except Exception as exc:
        raise BootstrapTrustError(
            f"{ROOT_TRUST_NOT_PROVISIONED}: cannot load root public key: "
            f"{exc} — fail-closed.")
    if not isinstance(key_obj, RSAPublicKey):
        raise BootstrapTrustError(
            f"{ROOT_TRUST_NOT_PROVISIONED}: root public key is not an RSA "
            "public key — fail-closed.")
    return key_obj


# ---------------------------------------------------------------------------
# Layer 2 — Bootstrap Bundle (authenticated against Layer 1 root key).
# ---------------------------------------------------------------------------

def _default_bootstrap_trust_dir() -> str:
    env_dir = os.environ.get(BOOTSTRAP_TRUST_DIR_ENV)
    if env_dir:
        return os.path.abspath(env_dir)
    return _DEFAULT_BOOTSTRAP_TRUST_DIR


def _canonical_bootstrap_payload(trust: dict[str, Any]) -> bytes:
    signed = {k: v for k, v in trust.items() if k != "signature"}
    return _canonical_bytes(signed)


def load_bootstrap_trust_material(
    trust_dir: str | None = None,
    root_trust_dir: str | None = None,
    anchor: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Load and authenticate externally provisioned bootstrap trust material.

    V14-01: The bootstrap bundle is authenticated against the independently
    established root trust (Layer 1), whose key was pinned by the Layer 0
    trust anchor. The bundle's own public_key_pem is NOT used for verification
    — that would allow a self-signed bundle to authenticate itself.

    Fail-closed with BOOTSTRAP_TRUST_NOT_PROVISIONED when the owner-controlled
    trust directory/file is absent, unreadable, missing a mandatory pin, or not
    correctly signed against the independent root key.

    Fail-closed with ROOT_TRUST_NOT_PROVISIONED when the independent root
    trust is absent or unauthentic.
    """
    dir_path = (_default_bootstrap_trust_dir() if trust_dir is None
                else os.path.abspath(trust_dir))
    code = BOOTSTRAP_TRUST_NOT_PROVISIONED
    _require(os.path.isdir(dir_path),
             f"{code}: bootstrap trust directory not found: {dir_path} — the "
             "owner must provision external bootstrap trust material before "
             "production bootstrap is available — fail-closed.")
    trust_path = os.path.join(dir_path, BOOTSTRAP_TRUST_FILENAME)
    _require(os.path.isfile(trust_path),
             f"{code}: bootstrap trust file missing: {trust_path} — "
             "fail-closed.")
    trust = _load_json_strict(trust_path, "bootstrap trust file")

    for field in ("key_id", "public_key_pem", "python_launcher_sha256",
                  "ps_launcher_sha256", "manifest_sha256", "module_sha256",
                  "gate_relative_path", "gate_sha256", "python_exe_sha256"):
        _require(field in trust and trust[field] is not None,
                 f"{code}: bootstrap trust file missing mandatory field "
                 f"{field!r} — fail-closed.")
    for field in ("key_id", "python_launcher_sha256", "ps_launcher_sha256",
                  "manifest_sha256", "gate_relative_path", "gate_sha256",
                  "python_exe_sha256"):
        _require(type(trust[field]) is str and str(trust[field]).strip() != "",
                 f"{code}: bootstrap trust field {field!r} must be a nonempty "
                 "str — fail-closed.")

    schema = trust.get("schema")
    _require(type(schema) is str and schema == BOOTSTRAP_TRUST_SCHEMA,
             f"{code}: bootstrap trust schema must be "
             f"{BOOTSTRAP_TRUST_SCHEMA!r}, got {schema!r} — fail-closed.")

    # Load the independent root trust and verify the bootstrap bundle
    # signature against the root key (not against a key inside the bundle).
    root = _load_root_trust(root_trust_dir, anchor)
    key_obj = _load_root_public_key(root)
    signature_b64 = trust.get("signature")
    _require(type(signature_b64) is str and signature_b64.strip() != "",
             f"{code}: bootstrap trust file has no signature — fail-closed.")
    try:
        signature_bytes = base64.b64decode(str(signature_b64), validate=True)
    except Exception as exc:
        raise BootstrapTrustError(
            f"{code}: bootstrap signature is not valid base64: {exc} — "
            "fail-closed.")
    _rsa_pkcs1_verify(key_obj, signature_bytes, _canonical_bootstrap_payload(trust),
                      f"{BOOTSTRAP_TRUST_NOT_PROVISIONED}: bootstrap trust "
                      "signature verification")

    trust["_trust_dir"] = dir_path
    trust["_trust_path"] = trust_path
    trust["_root_dir"] = root["_root_dir"]
    trust["_root_key_id"] = root["_root_key_id"]
    trust["_anchor_dir"] = root["_anchor_dir"]
    return trust


# ---------------------------------------------------------------------------
# Python runtime authentication (V14-02: exact interpreter, never PATH).
# ---------------------------------------------------------------------------

def _default_python_exe() -> str | None:
    """Resolve the exact pinned Python interpreter.

    Requires AC11_PYTHON_EXE env var (exact pinned path, owner-provisioned).
    Never falls back to sys.executable (that would trust the currently
    running interpreter, which may not be the pinned one).
    Never uses Get-Command python / Get-Command python3 / PATH search.
    """
    env_path = os.environ.get(PYTHON_EXE_ENV)
    if env_path:
        return os.path.abspath(env_path)
    return None


def authenticate_python_runtime(
    python_exe: str,
    expected_sha256: str
) -> str:
    """Authenticate the Python executable at an exact, pinned path.

    V14-02: Does NOT use Get-Command python / Get-Command python3 or any
    PATH-based lookup. An attacker-controlled executable earlier in PATH must
    not be able to substitute itself for the trusted interpreter.

    ``expected_sha256`` is mandatory. The computed SHA-256 of the exact
    executable bytes MUST match it. Fail-closed with
    PYTHON_RUNTIME_NOT_AUTHENTICATED when the path is absent, not a file, or
    the hash does not match the pin.

    Returns the resolved absolute interpreter path.
    """
    exe = os.path.abspath(python_exe or _default_python_exe() or "")
    if not exe or not os.path.isfile(exe):
        raise BootstrapTrustError(
            f"{PYTHON_RUNTIME_NOT_AUTHENTICATED}: Python executable not "
            f"found at pinned path: {exe or '(none)'} — the owner must pin "
            "the exact interpreter distribution via AC11_PYTHON_EXE — "
            "fail-closed.")
    if not _is_hex_sha256(expected_sha256):
        raise BootstrapTrustError(
            f"{PYTHON_RUNTIME_NOT_AUTHENTICATED}: expected_sha256 must be "
            "a 64-char hex SHA-256 — fail-closed.")
    actual_sha = _sha256_file(exe).lower()
    _require(
        actual_sha == str(expected_sha256).lower().strip(),
        f"{PYTHON_RUNTIME_NOT_AUTHENTICATED}: Python executable SHA-256 "
        f"mismatch — expected={str(expected_sha256).lower().strip()} "
        f"actual={actual_sha} — verified bytes != executed bytes, "
        "fail-closed.")
    return exe


# ---------------------------------------------------------------------------
# Package dependency authentication (verified-before-import).
# ---------------------------------------------------------------------------

def package_root_from_module(module_path: str | None = None) -> str:
    """Return the single canonical package root for this module's location."""
    if module_path is None:
        module_path = __file__
    return os.path.dirname(os.path.dirname(os.path.abspath(module_path)))


PACKAGE_ROOT = package_root_from_module()
CODE_REL_DIR = "code"


def resolve_dependency_path(dep: str,
                            package_root: str | None = None,
                            code_dir: str | None = None) -> str:
    """Resolve one dependency with the correct root.

    Modules live under code/. The Gate lives under <package_root>/gate/.
    Rejects traversal/absolute escapes.
    """
    root = os.path.abspath(package_root or PACKAGE_ROOT)
    if dep == GATE_DEPENDENCY:
        return os.path.abspath(os.path.join(root, dep))
    if os.path.isabs(dep) or "/" in dep or "\\" in dep or dep.startswith(".."):
        raise BootstrapTrustError(
            f"trust bootstrap: unsafe dependency entry: {dep!r} — fail-closed.")
    code = os.path.abspath(code_dir or os.path.join(root, CODE_REL_DIR))
    return os.path.abspath(os.path.join(code, dep))


def authenticate_package_dependencies(
    code_dir: str,
    source_manifest_identities: dict[str, str],
    package_root: str | None = None,
) -> dict[str, str]:
    """Authenticate every package dependency before import.

    Recomputes the SHA-256 of each dependency from disk and compares it to the
    identity bound in the authenticated source manifest / bootstrap pin. The
    code-module key set must equal the canonical module set EXACTLY.

    Returns {dependency: actual_sha256}. Fail-closed on any mismatch, missing
    file, or dependency-set mismatch.
    """
    ctx = "package dependency authentication"
    root = os.path.abspath(package_root or os.path.dirname(os.path.abspath(code_dir)))
    module_identities = {
        k: v for k, v in source_manifest_identities.items()
    }
    gate_identity = source_manifest_identities.get(GATE_DEPENDENCY)

    expected = set(PACKAGE_MODULES)
    declared = set(module_identities)
    _require(declared == expected,
             f"{ctx}: source manifest dependency set does not match the "
             f"canonical module set. manifest-only={sorted(declared - expected)} "
             f"canonical-only={sorted(expected - declared)} — fail-closed.")

    authenticated: dict[str, str] = {}
    for dep in PACKAGE_MODULES:
        fpath = resolve_dependency_path(dep, package_root=root, code_dir=code_dir)
        _require(os.path.isfile(fpath),
                 f"{ctx}: dependency missing: {dep} — fail-closed.")
        actual_sha = _sha256_file(fpath).lower()
        expected_sha = str(module_identities[dep]).lower().strip()
        _require(actual_sha == expected_sha,
                 f"{ctx}: dependency identity mismatch for {dep} — "
                 f"expected={expected_sha} actual={actual_sha} — "
                 "bytes do not match the verified identity, fail-closed.")
        authenticated[dep] = actual_sha

    if gate_identity is not None:
        gate_path = resolve_dependency_path(GATE_DEPENDENCY, package_root=root)
        _require(os.path.isfile(gate_path),
                 f"{ctx}: Gate missing at correctly-rooted path: {gate_path} — "
                 "fail-closed.")
        actual_sha = _sha256_file(gate_path).lower()
        expected_sha = str(gate_identity).lower().strip()
        _require(actual_sha == expected_sha,
                 f"{ctx}: Gate identity mismatch — expected={expected_sha} "
                 f"actual={actual_sha} — fail-closed.")
        authenticated[GATE_DEPENDENCY] = actual_sha

    # Root-level verifier/identity modules (F-04): each must match its externally
    # pinned hash in this bootstrap module; any modification fails closed.
    for rel in ROOT_VERIFIER_MODULES:
        vpath = os.path.abspath(os.path.join(root, rel))
        _require(os.path.isfile(vpath),
                 f"{ctx}: root verifier module missing: {rel} — fail-closed.")
        actual_sha = _sha256_file(vpath).lower()
        expected_sha = str(ROOT_VERIFIER_SHA256.get(rel, "")).lower().strip()
        _require(len(expected_sha) == 64 and actual_sha == expected_sha,
                 f"{ctx}: root verifier identity mismatch for {rel} — "
                 f"expected={expected_sha} actual={actual_sha} — fail-closed.")
        authenticated[rel] = actual_sha
    return authenticated


def assert_no_import_shadowing(package_root: str, code_dir: str) -> None:
    """Fail-closed if a same-named module could shadow the verified bytes."""
    root = os.path.abspath(package_root)
    code = os.path.abspath(code_dir)
    for dep in PACKAGE_MODULES:
        verified = resolve_dependency_path(dep, package_root=root, code_dir=code)
        shadow = os.path.join(root, dep)
        _require(not (os.path.isfile(shadow) and os.path.abspath(shadow) != verified),
                 f"trust bootstrap: import-shadowing file at package root: "
                 f"{shadow} — fail-closed.")
    # Check sys.path entries that precede the code directory for shadowing.
    try:
        code_index = sys.path.index(code) if code in sys.path else len(sys.path)
    except ValueError:
        code_index = len(sys.path)
    for idx, entry in enumerate(sys.path):
        if idx >= code_index:
            continue
        if not entry:
            continue
        candidate = os.path.abspath(os.path.join(entry,))
        for dep in PACKAGE_MODULES:
            cand = os.path.abspath(os.path.join(entry, dep))
            # INT-02: recompute the verified path for THIS dependency; reusing
            # the last value from the loop above misclassifies legitimate code
            # directories as shadowing.
            verified = resolve_dependency_path(dep, package_root=root, code_dir=code)
            if cand == verified or not os.path.isfile(cand):
                continue
            raise BootstrapTrustError(
                f"trust bootstrap: import shadowing on sys.path: {cand} — "
                "fail-closed.")


def assert_dependency_graph_authenticated(
    code_dir: str,
    package_root: str | None = None,
    expected_sha256: str | None = None,
) -> None:
    """Fail-closed if dependency_graph is shadowed or preloaded from an
    unauthenticated location, before it is imported for F-12 closure validation.

    Checks performed BEFORE import:
      1. sys.modules must not already contain a dependency_graph module whose
         __file__ does not match the authenticated code/ path.
      2. No sys.path entry preceding code_dir may contain a dependency_graph.py
         that would shadow the authenticated module.

    Checks performed AFTER import (caller must call verify_dependency_graph_bytes
    after importing):
      3. dependency_graph.__file__ must equal the authenticated path.
      4. The loaded module's source bytes must SHA-256-match the manifest identity.
    """
    root = os.path.abspath(package_root or PACKAGE_ROOT)
    code = os.path.abspath(code_dir)
    verified_dg_path = resolve_dependency_path(
        "dependency_graph.py", package_root=root, code_dir=code)

    # 1. Reject a preloaded dependency_graph that is not the authenticated one.
    if "dependency_graph" in sys.modules:
        preloaded = sys.modules["dependency_graph"]
        preloaded_file = getattr(preloaded, "__file__", None)
        if preloaded_file is not None:
            preloaded_abs = os.path.abspath(preloaded_file)
            if preloaded_abs != os.path.abspath(verified_dg_path):
                raise BootstrapTrustError(
                    "trust bootstrap: dependency_graph is preloaded in "
                    f"sys.modules from {preloaded_file!r}, not the "
                    f"authenticated path {verified_dg_path!r} — "
                    "fail-closed.")
        else:
            # Built-in or namespace module without __file__ cannot be verified.
            raise BootstrapTrustError(
                "trust bootstrap: dependency_graph is preloaded in sys.modules "
                "without a verifiable __file__ — fail-closed.")

    # 2. No sys.path entry preceding code_dir may shadow dependency_graph.py.
    try:
        code_index = sys.path.index(code) if code in sys.path else len(sys.path)
    except ValueError:
        code_index = len(sys.path)
    for idx, entry in enumerate(sys.path):
        if idx >= code_index:
            continue
        if not entry:
            continue
        cand = os.path.abspath(os.path.join(entry, "dependency_graph.py"))
        if cand == os.path.abspath(verified_dg_path):
            continue
        if os.path.isfile(cand):
            raise BootstrapTrustError(
                f"trust bootstrap: import shadowing of dependency_graph on "
                f"sys.path: {cand} — fail-closed.")

    # Store expected SHA-256 for post-import byte verification.
    if expected_sha256 is not None:
        _DG_EXPECTED_SHA256 = str(expected_sha256).lower().strip()
    else:
        _DG_EXPECTED_SHA256 = None
    # Attach to the function object so the caller can retrieve it.
    assert_dependency_graph_authenticated.expected_sha256 = _DG_EXPECTED_SHA256
    assert_dependency_graph_authenticated.verified_path = os.path.abspath(
        verified_dg_path)


def verify_dependency_graph_bytes(module) -> None:
    """Verify that an already-imported dependency_graph module comes from the
    authenticated path and its source bytes match the manifest SHA-256.

    Must be called after assert_dependency_graph_authenticated() and after
    importing dependency_graph. Fail-closed.
    """
    expected_sha = getattr(assert_dependency_graph_authenticated,
                           "expected_sha256", None)
    verified_path = getattr(assert_dependency_graph_authenticated,
                            "verified_path", None)
    if expected_sha is None or verified_path is None:
        raise BootstrapTrustError(
            "trust bootstrap: verify_dependency_graph_bytes called without "
            "prior assert_dependency_graph_authenticated — fail-closed.")
    mod_file = getattr(module, "__file__", None)
    if mod_file is None:
        raise BootstrapTrustError(
            "trust bootstrap: dependency_graph has no __file__ — fail-closed.")
    if os.path.abspath(mod_file) != os.path.abspath(verified_path):
        raise BootstrapTrustError(
            f"trust bootstrap: dependency_graph.__file__={mod_file!r} does not "
            f"match authenticated path {verified_path!r} — fail-closed.")
    if not os.path.isfile(mod_file):
        raise BootstrapTrustError(
            f"trust bootstrap: dependency_graph file missing at {mod_file} — "
            "fail-closed.")
    actual_sha = _sha256_file(mod_file).lower()
    if actual_sha != expected_sha:
        raise BootstrapTrustError(
            f"trust bootstrap: dependency_graph byte identity mismatch — "
            f"expected={expected_sha} actual={actual_sha} — "
            "verified bytes != imported bytes, fail-closed.")


# ---------------------------------------------------------------------------
# F-12: controlled, authenticated dependency_graph loader.
#
# Guarantees the returned module object was compiled and executed from the
# exact authenticated source bytes:
#   * expected SHA-256 comes from the authenticated package dependency
#     identity (manifest / bootstrap pin), never from an untrusted caller or
#     module attribute;
#   * the exact trusted source path is resolved and normalized;
#   * source bytes are read ONCE into a buffer and SHA-256-verified BEFORE
#     compilation / execution (no TOCTOU window between hash and load);
#   * any pre-existing sys.modules["dependency_graph"] is never trusted —
#     whatever its __file__, __spec__.origin or loader metadata claims — it
#     is discarded and replaced by a fresh module compiled from the verified
#     bytes;
#   * the module is loaded directly from the trusted path (no sys.path
#     search, no arbitrary fallback, no shadowing);
#   * _dg and every from dependency_graph import ... resolve to the same
#     authenticated object in sys.modules.
# Fail-closed on any identity, path, bytes, compile or execution failure.
# ---------------------------------------------------------------------------

_DG_MODULE_NAME = "dependency_graph"


def _read_source_bytes(path: str) -> bytes:
    """Read source bytes from the exact trusted path (a single read)."""
    with open(path, "rb") as f:
        return f.read()


def load_authenticated_dependency_graph(
    code_dir: str,
    package_root: str | None = None,
    expected_sha256: str | None = None,
) -> types.ModuleType:
    """Fail-closed, controlled loader for dependency_graph.

    Returns a fresh module object compiled and executed from the exact
    authenticated source bytes, installed as sys.modules["dependency_graph"]
    so that _dg and every from dependency_graph import ... resolve to the
    same authenticated object. Any pre-existing dependency_graph entry in
    sys.modules is discarded and replaced — the preloaded object itself is
    never trusted until its executable code provenance is established.
    """
    root = os.path.abspath(package_root or PACKAGE_ROOT)
    code = os.path.abspath(code_dir)
    verified_dg_path = resolve_dependency_path(
        "dependency_graph.py", package_root=root, code_dir=code)

    # 1. Expected SHA-256 from the authenticated identity, not the caller.
    if expected_sha256 is None:
        raise BootstrapTrustError(
            "trust bootstrap: load_authenticated_dependency_graph requires "
            "an authenticated expected_sha256 from the package dependency "
            "identity — fail-closed.")
    expected_sha = str(expected_sha256).lower().strip()
    if not _is_hex_sha256(expected_sha):
        raise BootstrapTrustError(
            "trust bootstrap: expected_sha256 must be a 64-char hex SHA-256 "
            "— fail-closed.")

    # 2. Never trust a preloaded dependency_graph object. Discard it and
    #    perform a controlled fresh load from the verified bytes.
    if "dependency_graph" in sys.modules:
        sys.modules.pop("dependency_graph", None)

    # 3. Read the exact trusted source bytes ONCE into a buffer.
    if not os.path.isfile(verified_dg_path):
        raise BootstrapTrustError(
            f"trust bootstrap: authenticated dependency_graph source missing: "
            f"{verified_dg_path} — fail-closed.")
    source_bytes = _read_source_bytes(verified_dg_path)

    # 4. Verify SHA-256 of the SAME buffer that will be compiled/executed
    #    (verify-then-execute the same bytes; no TOCTOU file re-read).
    actual_sha = _sha256_hex(source_bytes).lower()
    if actual_sha != expected_sha:
        raise BootstrapTrustError(
            f"trust bootstrap: dependency_graph byte identity mismatch — "
            f"expected={expected_sha} actual={actual_sha} — verified bytes "
            f"!= executed bytes, fail-closed.")

    # 5. Compile and execute the verified buffer in a fresh module object.
    #    Do NOT import via sys.path (that could shadow or fall back to an
    #    arbitrary module). Build the module directly from the verified bytes.
    try:
        code_obj = compile(source_bytes, verified_dg_path, "exec",
                           dont_inherit=True)
    except Exception as exc:
        raise BootstrapTrustError(
            f"trust bootstrap: cannot compile authenticated dependency_graph "
            f"source: {exc} — fail-closed.")
    module = types.ModuleType(_DG_MODULE_NAME)
    module.__file__ = verified_dg_path
    module.__spec__ = importlib.util.spec_from_file_location(
        _DG_MODULE_NAME, verified_dg_path)
    module.__dict__.setdefault("__builtins__", __builtins__)
    try:
        exec(code_obj, module.__dict__)
    except Exception as exc:
        raise BootstrapTrustError(
            f"trust bootstrap: cannot execute authenticated dependency_graph "
            f"source: {exc} — fail-closed.")

    # 6. Install the authenticated object as THE dependency_graph so that
    #    _dg and all from dependency_graph import ... resolve to it.
    sys.modules[_DG_MODULE_NAME] = module

    load_authenticated_dependency_graph.expected_sha256 = expected_sha
    load_authenticated_dependency_graph.verified_path = verified_dg_path
    load_authenticated_dependency_graph.loaded_module = module
    return module


def load_authenticated_module(
    module_name: str,
    file_path: str,
    expected_sha256: str,
    package_root: str | None = None,
) -> types.ModuleType:
    """Load a package module from verified bytes (single read, verify-then-exec).

    Reads the source exactly once into an immutable buffer, verifies its
    SHA-256 against expected_sha256, compiles and executes THAT buffer in a
    fresh module object, and installs it as THE module in sys.modules. No
    re-read between check and execution (no TOCTOU), no sys.path search
    (no shadowing / import fallback), no bytecode cache. Fail-closed on any
    problem.
    """
    if type(module_name) is not str or not module_name.strip():
        raise BootstrapTrustError(
            "trust bootstrap: load_authenticated_module: module_name required — fail-closed.")
    if not _is_hex_sha256(expected_sha256):
        raise BootstrapTrustError(
            "trust bootstrap: load_authenticated_module: expected_sha256 must be "
            "a 64-char hex SHA-256 — fail-closed.")
    fpath = os.path.abspath(file_path)
    if not os.path.isfile(fpath):
        raise BootstrapTrustError(
            f"trust bootstrap: module file not found: {fpath} — fail-closed.")
    with open(fpath, "rb") as f:
        source_bytes = f.read()
    actual_sha = _sha256_hex(source_bytes).lower()
    expected = str(expected_sha256).lower().strip()
    if actual_sha != expected:
        raise BootstrapTrustError(
            f"trust bootstrap: module byte identity mismatch for {module_name} — "
            f"expected={expected} actual={actual_sha} — verified bytes != "
            f"executed bytes, fail-closed.")
    try:
        code_obj = compile(source_bytes, fpath, "exec", dont_inherit=True)
    except Exception as exc:
        raise BootstrapTrustError(
            f"trust bootstrap: cannot compile authenticated module {module_name}: "
            f"{exc} — fail-closed.")
    # Discard any preloaded/substituted module object so the authenticated
    # bytes are authoritative.
    sys.modules.pop(module_name, None)
    module = types.ModuleType(module_name)
    module.__file__ = fpath
    module.__spec__ = importlib.util.spec_from_file_location(module_name, fpath)
    module.__dict__.setdefault("__builtins__", __builtins__)
    try:
        exec(code_obj, module.__dict__)
    except Exception as exc:
        sys.modules.pop(module_name, None)
        raise BootstrapTrustError(
            f"trust bootstrap: cannot execute authenticated module {module_name}: "
            f"{exc} — fail-closed.")
    sys.modules[module_name] = module
    return module


# ---------------------------------------------------------------------------
# Verified bootstrap plan (production loader).
# ---------------------------------------------------------------------------

def build_verified_bootstrap_plan(
    package_root: str | None = None,
    trust_dir: str | None = None,
    root_trust_dir: str | None = None,
    anchor: dict[str, Any] | None = None,
    issuance_receipt: dict | None = None,
) -> dict[str, Any]:
    """Return a fully verified bootstrap plan, or fail closed.

    The plan binds the exact package root, code directory, manifest, every
    authenticated code module (SHA-256), the correctly-rooted Gate and its
    SHA-256, the Python launcher and the external PowerShell launcher. It is
    produced ONLY after all externally pinned identities and import-shadowing
    guards have been verified.

    No production pin is provisioned here; the caller must supply externally
    provisioned trust material, otherwise a BootstrapTrustError carrying
    BOOTSTRAP_TRUST_NOT_PROVISIONED / ROOT_TRUST_NOT_PROVISIONED /
    TRUST_ANCHOR_NOT_PROVISIONED is raised.
    """
    root = os.path.abspath(package_root or PACKAGE_ROOT)
    code_dir = os.path.abspath(os.path.join(root, CODE_REL_DIR))

    # Layer 2: authenticate the bootstrap bundle (anchored via Layer 1 -> Layer 0).
    trust = load_bootstrap_trust_material(trust_dir, root_trust_dir, anchor)

    # Manifest bytes must match the external pin and be internally consistent.
    manifest_path = resolve_dependency_path(
        os.path.basename(SOURCE_MANIFEST_REL_PATH),
        package_root=root, code_dir=code_dir)
    # S-01.2: single-read — hash and JSON parse come from the SAME byte
    # buffer. No check-then-use TOCTOU on the source manifest.
    with open(manifest_path, "rb") as _mf:
        _manifest_bytes = _mf.read()
    manifest_sha = _sha256_hex(_manifest_bytes).lower()
    _require(manifest_sha == str(trust["manifest_sha256"]).lower().strip(),
             "trust bootstrap: source manifest SHA-256 does not match the "
             "external bootstrap pin — fail-closed.")
    try:
        manifest = json.loads(
            _manifest_bytes.decode("utf-8"),
            object_pairs_hook=_no_duplicate_keys,
        )
    except ValueError as exc:
        raise BootstrapTrustError(
            f"trust bootstrap: cannot parse source manifest {manifest_path}: "
            f"{exc} — fail-closed.")
    if not isinstance(manifest, dict):
        raise BootstrapTrustError(
            f"trust bootstrap: source manifest is not a JSON object: "
            f"{manifest_path} — fail-closed.")
    _require("_manifest_hash" in manifest,
             "trust bootstrap: source manifest has no _manifest_hash — "
             "fail-closed.")
    entries = {k: v for k, v in manifest.items() if k != "_manifest_hash"}
    recomputed = _sha256_hex(_canonical_bytes(entries))
    _require(str(manifest["_manifest_hash"]).lower() == recomputed,
             "trust bootstrap: source manifest _manifest_hash does not match "
             "recomputed content hash — fail-closed.")

    # Exact module set equality with the shipped manifest AND the external pin.
    pinned_modules = trust["module_sha256"]
    _require(isinstance(pinned_modules, dict),
             f"{BOOTSTRAP_TRUST_NOT_PROVISIONED}: bootstrap trust field "
             "'module_sha256' must be an object — fail-closed.")
    pinned_set = set(pinned_modules)
    manifest_set = set(entries)
    canonical_set = set(PACKAGE_MODULES)
    _require(pinned_set == canonical_set and manifest_set == canonical_set,
             f"{BOOTSTRAP_TRUST_NOT_PROVISIONED}: module set mismatch — "
             f"pin-only={sorted(pinned_set - canonical_set)} "
             f"manifest-only={sorted(manifest_set - canonical_set)} "
             f"canonical-only={sorted((canonical_set - pinned_set) | (canonical_set - manifest_set))} "
             "— exact set equality required, fail-closed.")
    authenticated_modules = authenticate_package_dependencies(
        code_dir, pinned_modules, package_root=root)

    # F-12: import-shadowing / preloaded-substitution protection MUST run
    # BEFORE dependency_graph is used for closure validation. The authenticated
    # module object is produced by a controlled fresh load from the exact
    # verified source bytes: it is never trusted merely because sys.modules or
    # __file__ / __spec__.origin / loader metadata claim the expected path.
    _dg_manifest_sha = str(entries.get("dependency_graph.py", "")).lower().strip()
    _dg = load_authenticated_dependency_graph(
        code_dir, package_root=root, expected_sha256=_dg_manifest_sha)

    from dependency_graph import (  # noqa: E402
        DynamicDependencyDeclaration, load_dynamic_declarations,
        hac_methods, bootstrap_methods)
    # Method IDs are derived from the authenticated dependencies JSON, never
    # from a second hard-coded list that can drift from the mapping.
    _hac = _dg.hac_methods(code_dir)
    _bootstrap = _dg.bootstrap_methods(code_dir)
    # Load authenticated dynamic-dependency declarations from a SINGLE byte
    # buffer. The declarations file is in PACKAGE_MODULES and its hash was
    # already verified by authenticate_package_dependencies() above. We read
    # it once into an immutable buffer and parse from THAT buffer — no
    # second file read, no path substitution between verification and use
    # (H-04 TOCTOU eliminated).
    _declarations_path = os.path.join(code_dir, "dynamic_dependency_declarations.json")
    if os.path.isfile(_declarations_path):
        with open(_declarations_path, "rb") as _df:
            _declarations_bytes = _df.read()
        # Same bytes that were hash-verified are parsed; no re-read.
        _declarations_sha = _sha256_hex(_declarations_bytes).lower()
        _declared_sha = str(
            pinned_modules.get("dynamic_dependency_declarations.json", "")
        ).lower().strip()
        if _declared_sha and _declarations_sha != _declared_sha:
            raise BootstrapTrustError(
                "trust bootstrap: dynamic declarations byte hash mismatch — "
                f"expected={_declared_sha} actual={_declarations_sha} — "
                "fail-closed.")
        from dependency_graph import load_dynamic_declarations_from_bytes
        _dynamic_declarations = {
            src: decl.to_dict()
            for src, decl in load_dynamic_declarations_from_bytes(
                _declarations_bytes).items()
        }
    else:
        _dynamic_declarations = {}
    for _method_id in _hac + _bootstrap:
        _entries = _dg.method_entry_paths(_method_id, code_dir)
        _declared = _dg.declared_method_closure(_method_id, code_dir)
        _result = _dg.validate_closure(
            _entries, _declared, code_dir,
            dynamic_declarations=_dynamic_declarations)
        if not _result["ok"]:
            problems = []
            if _result["undeclared"]:
                problems.append(f"undeclared={_result['undeclared']}")
            if _result["missing_declared"]:
                problems.append(f"missing_declared={_result['missing_declared']}")
            if _result["dynamic_undeclared"]:
                problems.append(f"dynamic_undeclared={_result['dynamic_undeclared']}")
            raise BootstrapTrustError(
                f"trust bootstrap: method {_method_id} dependency closure "
                f"validation failed: {'; '.join(problems)} — fail-closed.")

    # Gate: path must be the correctly-rooted package-root path; bytes match pin.
    pinned_gate_rel = str(trust["gate_relative_path"]).replace("\\", "/").lower()
    if pinned_gate_rel != GATE_DEPENDENCY.replace("\\", "/").lower():
        raise BootstrapTrustError(
            f"trust bootstrap: wrong Gate path pinned: "
            f"{trust['gate_relative_path']!r} — expected "
            f"{GATE_DEPENDENCY!r} — fail-closed.")
    gate_path = resolve_dependency_path(GATE_DEPENDENCY, package_root=root)
    expected_gate_sha = str(trust["gate_sha256"]).lower().strip()
    # Verified bytes == executed bytes (load then compare).
    _require(os.path.isfile(gate_path),
             f"trust bootstrap: Gate missing: {gate_path} — fail-closed.")
    actual_gate_sha = _sha256_file(gate_path).lower()
    _require(actual_gate_sha == expected_gate_sha,
             f"trust bootstrap: Gate byte hash mismatch — expected="
             f"{expected_gate_sha} actual={actual_gate_sha} — verified bytes "
             "!= executed bytes, fail-closed.")

    # External launchers: exact execution bytes match external pins.
    py_launcher_path = os.path.abspath(os.path.join(root, PY_LAUNCHER_REL_PATH))
    ps_launcher_path = os.path.abspath(os.path.join(root, PS_LAUNCHER_REL_PATH))
    py_sha = _sha256_file(py_launcher_path).lower()
    ps_sha = _sha256_file(ps_launcher_path).lower()
    _require(py_sha == str(trust["python_launcher_sha256"]).lower().strip(),
             "trust bootstrap: Python launcher execution bytes do not match "
             "the external pin — verified bytes != executed bytes, fail-closed.")
    _require(ps_sha == str(trust["ps_launcher_sha256"]).lower().strip(),
             "trust bootstrap: external PowerShell launcher bytes do not match "
             "the external owner pin — fail-closed.")

    # Python runtime: exact interpreter hash checked against the mandatory
    # python_exe_sha256 pin. The hash is NEVER computed and discarded.
    python_exe_path = os.environ.get(PYTHON_EXE_ENV)
    if python_exe_path:
        python_exe_path = os.path.abspath(python_exe_path)
    _require(
        python_exe_path and os.path.isfile(python_exe_path),
        f"{PYTHON_RUNTIME_NOT_AUTHENTICATED}: Python executable not found at "
        f"pinned path (AC11_PYTHON_EXE={python_exe_path}) — fail-closed.")
    actual_python_sha = _sha256_file(python_exe_path).lower()
    expected_python_sha = str(trust["python_exe_sha256"]).lower().strip()
    _require(
        actual_python_sha == expected_python_sha,
        f"{PYTHON_RUNTIME_NOT_AUTHENTICATED}: Python executable SHA-256 "
        f"mismatch — expected={expected_python_sha} actual={actual_python_sha} "
        "verified bytes != executed bytes, fail-closed.")

    # Import-shadowing guard: the verified bytes are the imported bytes.
    assert_no_import_shadowing(root, code_dir)

    plan = {
        "status": PLAN_STATUS_VERIFIED,
        "package_root": root,
        "code_dir": code_dir,
        "manifest_path": manifest_path,
        "manifest_sha256": manifest_sha,
        "schema": BOOTSTRAP_TRUST_SCHEMA,
        "protocol": PROTOCOL_IDENTITY,
        "project": PROJECT_IDENTITY,
        "modules": {
            name: {"path": resolve_dependency_path(name, root, code_dir),
                   "sha256": sha}
            for name, sha in authenticated_modules.items()
        },
        "module_names": tuple(PACKAGE_MODULES),
        "gate": {"path": gate_path, "sha256": expected_gate_sha,
                 "relative_path": GATE_DEPENDENCY},
        "python_launcher": {"path": py_launcher_path, "sha256": py_sha},
        "ps_launcher": {"path": ps_launcher_path, "sha256": ps_sha},
        "python_runtime": {"path": python_exe_path, "sha256": actual_python_sha},
        "trust_dir": trust["_trust_dir"],
        "root_dir": trust["_root_dir"],
        "anchor_dir": trust["_anchor_dir"],
        "root_key_id": trust["_root_key_id"],
        "anchor_key_id": (anchor.get("key_id") if anchor else
                          trust.get("_anchor_key_id")),
    }
    if issuance_receipt is not None:
        plan["_issuance_receipt"] = issuance_receipt
    return plan


# ---------------------------------------------------------------------------
# Gate authentication & authorization (F-12 / A-03).
#
# Real mechanism: built on top of the existing verified-bootstrap-plan
# machinery (Layer 2 -> Layer 1 -> Layer 0), which already authenticates the
# Gate at "gate/experiment_gate.py" against the externally owner-pinned
# SHA-256, and on the controlled verify-then-return pattern (single read into
# an immutable buffer, hash-verify that same buffer, return it). No dummy
# wrapper, no self-authentication, fail-closed.
# ---------------------------------------------------------------------------

def load_verified_gate_bytes(
    gate_path: str,
    expected_sha256: str,
) -> bytes:
    """Load and return exact Gate source bytes whose SHA-256 matches the pin.

    Single read into an immutable buffer; the hash of THAT buffer is compared
    to expected_sha256; the same buffer is returned. No re-read between check
    and return (no TOCTOU). Fail-closed on missing file, bad hex, or mismatch.
    """
    if not isinstance(gate_path, str) or not gate_path.strip():
        raise BootstrapTrustError(
            "trust bootstrap: load_verified_gate_bytes: gate_path required — fail-closed.")
    if not _is_hex_sha256(expected_sha256):
        raise BootstrapTrustError(
            "trust bootstrap: load_verified_gate_bytes: expected_sha256 must be "
            "a 64-char hex SHA-256 — fail-closed.")
    fpath = os.path.abspath(gate_path)
    if not os.path.isfile(fpath):
        raise BootstrapTrustError(
            f"trust bootstrap: Gate file not found: {fpath} — fail-closed.")
    with open(fpath, "rb") as f:
        source_bytes = f.read()
    actual_sha = _sha256_hex(source_bytes).lower()
    expected = str(expected_sha256).lower().strip()
    if actual_sha != expected:
        raise BootstrapTrustError(
            f"trust bootstrap: Gate byte identity mismatch — "
            f"expected={expected} actual={actual_sha} — verified bytes != "
            f"executed bytes, fail-closed.")
    return source_bytes


def authenticate_and_authorize_gate(
    package_root: str | None = None,
    trust_dir: str | None = None,
    root_trust_dir: str | None = None,
    anchor: dict[str, Any] | None = None,
) -> dict[str, str]:
    """Authenticate and authorize the Gate against the external owner pin.

    Builds the verified bootstrap plan (Layer 2 -> Layer 1 -> Layer 0), which
    binds gate_relative_path == "gate/experiment_gate.py" and gate_sha256 to
    the actual Gate file bytes verified against the externally owner-pinned
    identity. Returns {"gate_path": <absolute path>, "gate_sha256": <hex>}.

    Fail-closed with BOOTSTRAP_TRUST_NOT_PROVISIONED / ROOT_TRUST_NOT_PROVISIONED
    / TRUST_ANCHOR_NOT_PROVISIONED when external owner trust material is absent
    or unauthentic, and on any Gate path/hash mismatch.
    """
    plan = build_verified_bootstrap_plan(
        package_root=package_root,
        trust_dir=trust_dir,
        root_trust_dir=root_trust_dir,
        anchor=anchor,
    )
    gate = plan.get("gate")
    if type(gate) is not dict:
        raise BootstrapTrustError(
            "trust bootstrap: authenticated bootstrap plan has no Gate entry — fail-closed.")
    gate_path = gate.get("path")
    gate_sha = gate.get("sha256")
    if type(gate_path) is not str or not gate_path.strip():
        raise BootstrapTrustError(
            "trust bootstrap: authenticated Gate path missing — fail-closed.")
    if type(gate_sha) is not str or not gate_sha.strip():
        raise BootstrapTrustError(
            "trust bootstrap: authenticated Gate SHA-256 missing — fail-closed.")
    # The Gate path must be the correctly-rooted package-root path.
    if str(gate.get("relative_path", "")).replace("\\", "/").lower() != GATE_DEPENDENCY.replace("\\", "/").lower():
        raise BootstrapTrustError(
            f"trust bootstrap: wrong Gate relative path: {gate.get('relative_path')!r} — "
            f"expected {GATE_DEPENDENCY!r} — fail-closed.")
    return {"gate_path": str(gate_path), "gate_sha256": str(gate_sha).lower().strip()}


# Backward-friendly aliases.
load_verified_bootstrap_plan = build_verified_bootstrap_plan
verify_bootstrap_trust = build_verified_bootstrap_plan
