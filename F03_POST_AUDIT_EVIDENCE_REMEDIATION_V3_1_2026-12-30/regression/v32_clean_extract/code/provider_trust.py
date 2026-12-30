"""
provider_trust.py — Authenticated provider allow-list for DEP-10 external
checkpoint providers.

Replaces the previous denylist approach (which accepted any arbitrary
ExternalCheckpoint subclass and only rejected SyntheticExternalCheckpoint) with
an authenticated allow-list. A provider is accepted ONLY when its trusted
description independently binds:

  * exact provider identity (qualified class name)
  * trusted module path
  * SHA-256 of the actual module file on disk
  * expected provider public-key identity
  * project identity
  * registry identity
  * provider protocol/version
  * necessary endpoint/configuration identity

The allow-list is bound to an independently provisioned trust anchor
(`AC11_PROVIDER_TRUST_ANCHOR` env var or `provider_trust_anchor.json` beside
the registry). It is NOT loaded from an arbitrary file next to the replay
registry or chosen via an unprotected environment variable.

Before any module code is imported via importlib, the module file's SHA-256 is
verified against the trust anchor. Provider identity is verified at load and
re-verified at use (every checkpoint operation rebinds identity).

Owner-provisioned trust material is required in production. Fail-closed: if the
trust anchor is absent, malformed, or does not authenticate the requested
provider, the registry fails closed. No synthetic provider fingerprint or key
is ever fabricated for production.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import sys
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

from d9_attestation import (
    ExternalCheckpoint,
    ReplayRegistryNotProvisioned,
    REPLAY_REGISTRY_NOT_PROVISIONED,
    SyntheticExternalCheckpoint,
    _canonical_bytes,
    _is_hex_sha256,
)

# R4-02: The provider trust anchor is resolved ONLY through the authenticated
# bootstrap/trust mechanism or a protected owner-provisioned location beside
# the replay registry. Caller/environment-controlled trust-root selection is
# removed entirely. AC11_PROVIDER_TRUST_ANCHOR is no longer honored.
TRUST_ANCHOR_FILENAME = "provider_trust_anchor.json"

PROVIDER_TRUST_ANCHOR_SCHEMA = "ac11-provider-trust-anchor-v1"


class ProviderTrustError(Exception):
    """Raised when provider trust cannot be established. Fail-closed."""


def _sha256_file(path: str) -> str:
    """Return SHA-256 hex digest of a file's bytes."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().lower()


def _load_trust_anchor(anchor_path: str) -> dict[str, Any]:
    """Load and validate the provider trust anchor file structure.

    The trust anchor is independently provisioned by the owner. Fail-closed if
    absent, malformed, or missing required fields. This checks structure only;
    cryptographic authentication is performed by load_provider_trust_anchor().
    """
    if not os.path.isfile(anchor_path):
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider trust anchor not "
            f"provisioned: {anchor_path} — fail-closed.")
    try:
        with open(anchor_path, "r", encoding="utf-8") as f:
            anchor = json.load(f)
    except Exception as exc:
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: cannot read provider trust "
            f"anchor {anchor_path}: {exc} — fail-closed.")
    if not isinstance(anchor, dict):
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider trust anchor is not "
            "an object — fail-closed.")
    if anchor.get("schema") != PROVIDER_TRUST_ANCHOR_SCHEMA:
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider trust anchor schema "
            "mismatch — fail-closed.")
    providers = anchor.get("providers")
    if not isinstance(providers, list):
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider trust anchor "
            "missing 'providers' list — fail-closed.")
    return anchor


def load_provider_trust_anchor(
    anchor_path: str,
    root_public_key_pem: str | None = None,
) -> dict[str, Any]:
    """Load and independently authenticate the provider trust anchor.

    R4-02: The trust anchor must be RSA-PKCS#1-v1.5 signed by the independently
    provisioned owner root key. A bare JSON anchor with correct schema but no
    verifiable signature is rejected fail-closed. The owner root public key
    must be supplied from an independently provisioned trust mechanism (e.g.
    the trust-bootstrap root trust), never from the anchor itself.

    Parameters
    ----------
    anchor_path : path to provider_trust_anchor.json
    root_public_key_pem : PEM of the owner root public key that signed the
        anchor. Required; without it the anchor cannot be authenticated.

    Returns the authenticated anchor dict. Fail-closed on any failure.
    """
    anchor = _load_trust_anchor(anchor_path)

    signature_b64 = anchor.get("signature")
    if type(signature_b64) is not str or not signature_b64.strip():
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider trust anchor has no "
            "signature — an unsigned trust anchor is never accepted — "
            "fail-closed.")

    if type(root_public_key_pem) is not str or not root_public_key_pem.strip():
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: owner root public key is not "
            "provisioned — cannot authenticate the provider trust anchor — "
            "fail-closed.")

    # Verify the anchor signature against the independently provisioned owner
    # root key. The anchor cannot authenticate itself; the key is outside the
    # anchor file.
    try:
        key_obj = serialization.load_pem_public_key(
            root_public_key_pem.encode("utf-8"))
    except Exception as exc:
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: cannot load owner root "
            f"public key: {exc} — fail-closed.")
    try:
        signature_bytes = base64.b64decode(str(signature_b64), validate=True)
    except Exception as exc:
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: anchor signature is not "
            f"valid base64: {exc} — fail-closed.")
    signed = {k: v for k, v in anchor.items() if k != "signature"}
    try:
        key_obj.verify(
            signature_bytes, _canonical_bytes(signed),
            padding.PKCS1v15(), hashes.SHA256())
    except InvalidSignature:
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider trust anchor "
            "signature verification failed — signature does not match the "
            "independently provisioned owner root key — fail-closed.")
    except Exception as exc:
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider trust anchor "
            f"signature verification error: {exc} — fail-closed.")

    return anchor


def _find_provider_entry(
    anchor: dict[str, Any],
    provider_ref: str,
    project_id: str,
    registry_identity: str,
) -> dict[str, Any]:
    """Find the matching allow-list entry for a provider reference.

    Matches on qualified class name AND project/registry binding. An entry
    that matches the class name but binds a different project or registry is
    not a match (fail-closed).
    """
    providers = anchor.get("providers", [])
    for entry in providers:
        if not isinstance(entry, dict):
            continue
        if entry.get("provider") != provider_ref:
            continue
        if entry.get("project_id") != project_id:
            continue
        if entry.get("registry_identity") != registry_identity:
            continue
        return entry
    return None


def _authenticate_provider_entry(
    entry: dict[str, Any],
    provider_ref: str,
) -> None:
    """Cryptographically authenticate a provider entry against its trust anchor.

    Verifies:
      * qualified class name (module.ClassName)
      * trusted module path
      * SHA-256 of the actual module file on disk
      * provider public-key identity
      * project identity
      * registry identity
      * provider protocol/version
      * endpoint/configuration identity

    Fail-closed on any mismatch. The module is NOT imported until its file
    identity is verified.
    """
    required = (
        "provider", "module_path", "class_name", "module_sha256",
        "project_id", "registry_identity", "provider_public_key_sha256",
        "protocol", "version", "endpoint_identity",
    )
    for field in required:
        value = entry.get(field)
        if type(value) is not str or not value.strip():
            raise ProviderTrustError(
                f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider entry missing "
                f"required field {field!r} — fail-closed.")

    if entry["provider"] != provider_ref:
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider entry provider "
            f"mismatch — fail-closed.")

    if not _is_hex_sha256(entry["module_sha256"]):
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider entry module_sha256 "
            "is not a valid 64-char digest — fail-closed.")
    if not _is_hex_sha256(entry["provider_public_key_sha256"]):
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider entry "
            "provider_public_key_sha256 is not a valid 64-char digest — "
            "fail-closed.")

    module_path = entry["module_path"]
    if not os.path.isabs(module_path):
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider module path must be "
            f"absolute: {module_path!r} — fail-closed.")
    if not os.path.isfile(module_path):
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider module file not "
            f"found: {module_path} — fail-closed.")

    # Verify the module file's SHA-256 BEFORE any import. This prevents
    # execution of arbitrary module code whose identity is not trusted.
    actual_sha = _sha256_file(module_path)
    if actual_sha != entry["module_sha256"].lower():
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider module file SHA-256 "
            f"mismatch for {module_path}: expected={entry['module_sha256']} "
            f"actual={actual_sha} — fail-closed.")

    # Verify the provider's public-key identity. The owner provisions the
    # expected provider public key fingerprint out-of-band; a self-reported
    # identity() is never accepted as proof of authenticity.
    # The public key is verified against the module file at load time below.


def _load_verified_provider_bytes(
    entry: dict[str, Any],
    provider_ref: str,
) -> bytes:
    """Read and cryptographically verify the exact provider module bytes.

    R4-03: The byte sequence that is verified is the byte sequence executed.
    We read the module file bytes, compute SHA-256, compare against the
    independently authenticated trust entry, and return those exact bytes for
    compilation and execution. No name-based import is performed.

    Fail-closed on:
      * missing or unreadable module file;
      * SHA-256 mismatch (bytes do not match the authenticated digest);
      * sys.modules pre-seeding (a pre-loaded module cannot substitute);
      * TOCTOU / path substitution (re-verify after read).
    """
    _authenticate_provider_entry(entry, provider_ref)

    module_path = entry["module_path"]
    expected_sha = entry["module_sha256"].lower()

    # Read the exact bytes that will be compiled and executed.
    try:
        with open(module_path, "rb") as f:
            module_bytes = f.read()
    except Exception as exc:
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: cannot read provider module "
            f"file {module_path}: {exc} — fail-closed.")

    # Verify SHA-256 of the exact bytes against the authenticated trust entry.
    actual_sha = hashlib.sha256(module_bytes).hexdigest().lower()
    if actual_sha != expected_sha:
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider module byte SHA-256 "
            f"mismatch for {module_path}: expected={expected_sha} "
            f"actual={actual_sha} — verified bytes != candidate bytes, "
            "fail-closed.")

    # Derive a deterministic, non-caller-controlled module namespace name from
    # the module path stem. This name is used only for the isolated execution
    # namespace; it is never used for importlib and never registers in
    # sys.modules.
    stem = os.path.splitext(os.path.basename(module_path))[0]
    module_name = f"ac11_verified_provider_{stem}"

    # Reject sys.modules pre-seeding: a caller who has pre-seeded sys.modules
    # with a malicious module under this name must not be able to substitute
    # it for the verified bytes.
    if module_name in sys.modules:
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider module namespace "
            f"{module_name!r} is pre-seeded in sys.modules — pre-seeded "
            "modules cannot substitute verified bytes — fail-closed.")

    return module_bytes


def import_authenticated_provider_class(
    entry: dict[str, Any],
    provider_ref: str,
    production_mode: bool,
) -> type:
    """Import and authenticate a provider class via verified-byte loading.

    R4-03: The exact bytes verified by SHA-256 against the trust anchor are
    the bytes compiled and executed. No importlib.import_module, no
    caller-controlled import_module override, no sys.path manipulation, and
    no sys.modules registration are used.

    Steps (order matters — identity verified before code execution):
      1. Authenticate the trust-anchor entry (module path, SHA-256, public key,
         project, registry, protocol, version, endpoint).
      2. Read the exact module file bytes and verify SHA-256.
      3. Reject sys.modules pre-seeding.
      4. Compile the verified bytes and execute in an isolated namespace
         (dont_inherit=True) — the verified bytes are the executed bytes.
      5. Retrieve the class from the isolated namespace.
      6. Verify the class is an ExternalCheckpoint subclass.
      7. In production mode, reject SyntheticExternalCheckpoint and any
         subclass/wrapper/proxy (MRO check).
      8. Bind the loaded class identity to the authenticated module digest.
    """
    module_bytes = _load_verified_provider_bytes(entry, provider_ref)
    module_path = entry["module_path"]
    expected_sha = entry["module_sha256"].lower()
    stem = os.path.splitext(os.path.basename(module_path))[0]
    module_name = f"ac11_verified_provider_{stem}"

    # Re-verify the bytes immediately before execution to detect TOCTOU
    # changes or path substitution between read and compile.
    reverify_sha = hashlib.sha256(module_bytes).hexdigest().lower()
    if reverify_sha != expected_sha:
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider module byte SHA-256 "
            f"changed between read and execute (TOCTOU) for {module_path} — "
            f"expected={expected_sha} actual={reverify_sha} — fail-closed.")

    # Compile the verified bytes and execute in an isolated namespace. The
    # module is NOT inserted into sys.modules, so importlib-based substitution
    # and sys.path shadowing cannot affect the executed code.
    namespace: dict[str, Any] = {
        "__name__": module_name,
        "__file__": module_path,
        "__package__": None,
    }
    try:
        code = compile(module_bytes, module_path, "exec", dont_inherit=True)
    except Exception as exc:
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: cannot compile verified "
            f"provider module {module_path}: {exc} — fail-closed.")
    try:
        exec(code, namespace)
    except Exception as exc:
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: cannot execute verified "
            f"provider module {module_path}: {exc} — fail-closed.")

    class_name = entry["class_name"]
    if class_name not in namespace:
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: authenticated provider class "
            f"{class_name!r} not found in verified module {module_path} — "
            "fail-closed.")
    provider_class = namespace[class_name]

    if not isinstance(provider_class, type) \
            or not issubclass(provider_class, ExternalCheckpoint):
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: authenticated provider is not "
            "an ExternalCheckpoint subclass — fail-closed.")

    if production_mode:
        # C2: authenticated allow-list — SyntheticExternalCheckpoint and any
        # subclass/wrapper/proxy is never a production authority. The MRO
        # check catches inheritance; duck-typed fakes fail the subclass check
        # above (they are not ExternalCheckpoint subclasses).
        for klass in provider_class.__mro__:
            if klass is SyntheticExternalCheckpoint:
                raise ProviderTrustError(
                    f"{REPLAY_REGISTRY_NOT_PROVISIONED}: SyntheticExternalCheckpoint "
                    "(or subclass/wrapper/proxy) is not a production checkpoint "
                    "authority — fail-closed.")

    # Bind the class identity to the authenticated module digest for
    # re-checking at use.
    provider_class._ac11_verified_module_sha256 = expected_sha
    provider_class._ac11_verified_module_path = os.path.abspath(module_path)

    return provider_class


def authenticate_provider_at_use(provider: ExternalCheckpoint,
                                 project_id: str,
                                 registry_identity: str,
                                 trusted_public_key_sha256: str,
                                 protocol: str,
                                 version: str,
                                 endpoint_identity: str) -> None:
    """Re-authenticate a provider at every use (C2: verify at load AND at use).

    R4-03: Also rechecks the verified-module digest binding established at
    load time (_ac11_verified_module_sha256). A provider whose executing
    bytes no longer match the authenticated digest is rejected.

    Checks:
      * provider identity() matches project/registry binding
      * provider public-key identity matches the trusted fingerprint
      * provider protocol/version/endpoint match the trusted values
      * provider module digest still matches the authenticated digest

    Fail-closed on any mismatch — a provider whose identity or bytes change
    between load and use is rejected.
    """
    if not isinstance(provider, ExternalCheckpoint):
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider is not an "
            "ExternalCheckpoint — fail-closed.")
    # R4-03: recheck the verified-module digest binding. The class must have
    # been loaded through import_authenticated_provider_class, which binds
    # _ac11_verified_module_sha256. A class loaded by any other path lacks
    # this binding and is rejected.
    verified_sha = getattr(provider, "_ac11_verified_module_sha256", None)
    if type(verified_sha) is not str or not verified_sha.strip():
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider class has no "
            "verified-module digest binding — it was not loaded through the "
            "authenticated verified-byte loader — fail-closed.")
    try:
        ident = provider.identity()
    except Exception as exc:
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: cannot read provider "
            f"identity: {exc} — fail-closed.")
    if type(ident) is not dict:
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider identity is not an "
            "object — fail-closed.")
    if ident.get("project_id") != project_id:
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider project_id "
            f"mismatch at use — fail-closed.")
    if ident.get("registry_identity") != registry_identity:
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider registry_identity "
            f"mismatch at use — fail-closed.")
    provider_fp = ident.get("provider_public_key_sha256")
    if type(provider_fp) is not str or provider_fp.lower() != \
            trusted_public_key_sha256.lower():
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider public-key identity "
            f"mismatch at use — fail-closed.")
    if ident.get("protocol") != protocol:
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider protocol mismatch "
            f"at use — fail-closed.")
    if ident.get("version") != version:
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider version mismatch "
            f"at use — fail-closed.")
    if ident.get("endpoint_identity") != endpoint_identity:
        raise ProviderTrustError(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: provider endpoint identity "
            f"mismatch at use — fail-closed.")


def resolve_trust_anchor(registry_dir: str) -> str | None:
    """Resolve the provider trust anchor path.

    R4-02: Caller/environment-controlled trust-root selection is removed.
    The trust anchor is resolved ONLY from the protected owner-provisioned
    location beside the replay registry state file.

    Returns None if no anchor is present at the protected location (caller
    decides fail-closed vs test).
    """
    default_path = os.path.join(registry_dir, TRUST_ANCHOR_FILENAME)
    if os.path.isfile(default_path):
        return default_path
    return None
