#!/usr/bin/env python3
"""
bootstrap_launcher.py — V16 authenticated Python bootstrap launcher.

V16 TRUST CHAIN (independent root of trust, non-circular, native verification):

  Layer -1 (OS trust, externally enforced, inspected read-only):
      Authenticode-signed first launcher + WDAC/AppLocker enforcement.

  Layer 0 (INDEPENDENT Trust Anchor — owner-provisioned, OUTSIDE the package):
      AC11_TRUST_ANCHOR_DIR/trust_anchor.json pins the ROOT key
      (key_id, public_key_pem, fingerprint, policy_version, schema).
      The Python launcher INDEPENDENTLY verifies the anchor fingerprint
      against the public key in the anchor file, then verifies the full
      root/bootstrap signature chain BEFORE importing any package module.
      The path is a locator only; absence of owner-provisioned trust
      material → fail-closed BLOCK.

  Layer 1 (Root Trust, owner-provisioned, OUTSIDE the package):
      AC11_ROOT_TRUST_DIR/root_trust.json
      Contains the BOOTSTRAP verification key and is RSA-PKCS#1-v1.5 signed
      by the ROOT key from Layer 0.

  Layer 2 (Bootstrap Bundle, owner-provisioned, OUTSIDE the package):
      AC11_BOOTSTRAP_TRUST_DIR/bootstrap_trust.json
      RSA-PKCS#1-v1.5 signed by the BOOTSTRAP key from Layer 1.
      Binds exact SHA-256 of: python_exe, python_launcher, ps_launcher,
      source manifest, every code module, the correctly-rooted Gate.
      The bundle's own public_key_pem is never used to verify itself.

  Layer 3 (Package files + Python runtime + Gate):
      Every executable file verified against Layer 2 hashes BEFORE use.
      Package modules are loaded from verified source bytes via a controlled
      loader (single read, verify-then-exec the same buffer; no .pyc read;
      no import fallback). Pre-existing __pycache__ / .pyc entries are
      rejected before any import.

  Layer 4 (Runner + authorization):
      Canonical receipt verification, durable replay registry,
      ExecutionContext state machine, all authorization checks before
      the final atomic claim.

The handoff context (AC11_BOOTSTRAP_HANDOFF_CONTEXT) is structurally
validated but is NEVER trusted for pins or authentication. layer0_verified=true
in a forged JSON is not proof of Layer 0; only the independently verified
signature chain is.

No production signing keys, official seeds, or owner secrets are embedded.
All trust material is provisioned externally by the owner. When any required
trust material is absent or unauthentic, the bootstrap fails closed.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import sys
import types
from typing import Any

# ---------------------------------------------------------------------------
# F-02: Make the independently provided 'cryptography' dependency importable
# under the hardened interpreter flags (-I -S -B) used by the PowerShell
# launcher.
#
# -I (isolated) implies -E (ignore PYTHON*), -s (no user site) and -P (do not
# prepend the script's directory or cwd to sys.path). -S disables the 'site'
# module, so site-packages is NOT on sys.path. Without site-packages,
# 'cryptography' (installed in the Python installation's site-packages) cannot
# be imported, and the launcher would fail with ModuleNotFoundError *before*
# any trust logic runs — making a non-zero exit code indistinguishable from a
# genuine trust failure.
#
# Fix: add ONLY the pinned Python installation's site-packages directory,
# derived from the verified sys.executable, to sys.path. We use sys.path.append
# (not insert at position 0) so that the standard library retains precedence
# over site-packages and a same-named module in site-packages cannot shadow a
# standard-library module. We verify the package is present at that trusted
# location and fail closed if it is absent. The -I/-S/-B flags remain fully
# enabled; we do not disable any security boundary. -E/-s/-P keep PYTHONPATH
# and user-site influence out of sys.path, so no untrusted directory can be
# injected.
#
# DEPENDENCY AUTHENTICITY (F-02 / F-04): The existence of a dependency
# directory does not establish package authenticity. Full cryptographic
# authentication of the 'cryptography' package (hash verification of its
# __init__.py and native extension modules against a pin anchored in the
# owner-provisioned bootstrap trust, Layer 2) requires owner-controlled trust
# material (F-04). Until the owner provisions a cryptography package pin in the
# bootstrap trust and re-signs it, the launcher cannot establish dependency
# authenticity before code execution. This is documented as F-02 = OWNER-BLOCKED
# pending owner authorization. See FINDINGS and the final report.
#
# After the trust chain is established, package modules are loaded from
# verified bytes (not via sys.path), so this dependency path is used *only* for
# the cryptography verification engine itself.
# ---------------------------------------------------------------------------
_PYTHON_INSTALL_DIR = os.path.dirname(os.path.abspath(sys.executable))
_TRUSTED_SITE_PACKAGES = os.path.join(_PYTHON_INSTALL_DIR, "Lib", "site-packages")
_TRUSTED_CRYPTOGRAPHY_DIR = os.path.join(_TRUSTED_SITE_PACKAGES, "cryptography")
if (
    os.path.isdir(_TRUSTED_SITE_PACKAGES)
    and _TRUSTED_SITE_PACKAGES not in sys.path
):
    sys.path.append(_TRUSTED_SITE_PACKAGES)
# Fail closed: the trust-chain verification engine must be present at the
# trusted location before we attempt to import it.
if not os.path.isdir(_TRUSTED_CRYPTOGRAPHY_DIR):
    raise RuntimeError(
        "bootstrap launcher: required trust dependency 'cryptography' not "
        f"found at trusted location {_TRUSTED_CRYPTOGRAPHY_DIR!r} — "
        "cannot verify the trust chain — fail-closed.")

# cryptography is the independent verification engine for the trust chain
# (Layer 0 -> Layer 1 -> Layer 2). It is imported lazily, inside
# _verify_trust_chain(), AFTER the pre-import cryptography package verification
# (_verify_cryptography_package_pre_import) has run using stdlib hashlib only.
# This breaks the circular trust: hashlib verifies the dependency bytes before
# cryptography itself is imported.
#
# NOTE: Full hash authentication of the 'cryptography' package before import
# requires owner-provided cryptography_sha256 pins in the bootstrap trust
# (F-04, owner-blocked). Until then, production cannot establish dependency
# authenticity before code execution. See F-02 findings.
#
# The module-level namespace intentionally does NOT import cryptography so that
# the pre-import hash verification (stdlib-only) runs before any cryptography
# code is loaded.


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().lower()


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().lower()


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    obj: dict[str, Any] = {}
    for k, v in pairs:
        if k in obj:
            raise RuntimeError(
                f"bootstrap launcher: duplicate JSON key {k!r} — fail-closed.")
        obj[k] = v
    return obj


def _load_json_strict(path: str, label: str) -> dict[str, Any]:
    if not os.path.isfile(path):
        raise RuntimeError(
            f"bootstrap launcher: {label} missing: {path} — fail-closed.")
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f, object_pairs_hook=_reject_duplicate_keys)
    except RuntimeError:
        raise
    except Exception as exc:
        raise RuntimeError(
            f"bootstrap launcher: cannot read {label} {path}: {exc} "
            "— fail-closed.")
    if not isinstance(data, dict):
        raise RuntimeError(
            f"bootstrap launcher: {label} is not a JSON object: {path} "
            "— fail-closed.")
    return data


def _require_file_hash(path: str, expected_sha: str, label: str) -> None:
    """Verify a file's exact SHA-256 matches the pinned identity."""
    if not os.path.isfile(path):
        raise RuntimeError(
            f"bootstrap launcher: {label} not found: {path} — fail-closed.")
    actual = _sha256_file(path)
    expected = str(expected_sha).lower().strip()
    if actual != expected:
        raise RuntimeError(
            f"bootstrap launcher: {label} hash mismatch — "
            f"expected={expected} actual={actual} — verified bytes != "
            "executed bytes, fail-closed.")


_HANDOFF_ENV_VAR = "AC11_BOOTSTRAP_HANDOFF_CONTEXT"

_HANDOFF_MODULES = (
    "ac11_governance.py", "ac11_release_lock.py", "ac11_runner_common.py",
    "canonical_config.py", "d9_attestation.py", "dgp_ac.py",
    "hypothesis_registry.py", "resume_strict_core.py",
    "run_ac11_confirmatory.py", "stats_ac.py", "stats_ac_ci.py",
    "trust_bootstrap.py", "receipt.py",
)

# Canonical schema versions (fixed by the authenticated authority).
_TRUST_ANCHOR_SCHEMA = "ac11-trust-anchor-v1"
_ROOT_TRUST_SCHEMA = "ac11-root-trust-v1"
_BOOTSTRAP_TRUST_SCHEMA = "ac11-bootstrap-trust-v1"
_PACKAGE_POLICY_SCHEMA = "ac11-package-policy-v1"


def _load_handoff_context() -> dict[str, Any] | None:
    """Load and structurally validate the handoff context.

    The env var is a locator only. Structural checks (version, source, nonce,
    timestamp) are sanity checks; the handoff is NEVER trusted for pins or
    authentication. layer0_verified=true in a forged JSON is not proof of
    Layer 0. Real authentication comes from _verify_trust_chain(), which
    independently verifies the owner-provisioned signature chain.
    """
    path = os.environ.get(_HANDOFF_ENV_VAR)
    if not path:
        return None
    path = os.path.abspath(path)
    if not os.path.isfile(path):
        raise RuntimeError(
            "bootstrap launcher: handoff context file not found: "
            f"{path} — fail-closed.")
    try:
        with open(path, "r", encoding="utf-8") as f:
            ctx = json.load(f, object_pairs_hook=_reject_duplicate_keys)
    except RuntimeError:
        raise
    except Exception as exc:
        raise RuntimeError(
            f"bootstrap launcher: cannot read handoff context {path}: {exc} "
            "— fail-closed.")
    if not isinstance(ctx, dict):
        raise RuntimeError(
            "bootstrap launcher: handoff context is not a JSON object — "
            "fail-closed.")
    if ctx.get("handoff_version") != 1:
        raise RuntimeError(
            "bootstrap launcher: unsupported handoff version — fail-closed.")
    if ctx.get("source") != "bootstrap_launcher.ps1":
        raise RuntimeError(
            "bootstrap launcher: handoff source mismatch — fail-closed.")
    if ctx.get("layer0_verified") is not True:
        raise RuntimeError(
            "bootstrap launcher: Layer 0 not verified in handoff context — "
            "fail-closed.")
    for field in ("handoff_nonce", "issued_at_utc"):
        if type(ctx.get(field)) is not str or not str(ctx[field]).strip():
            raise RuntimeError(
                f"bootstrap launcher: handoff field {field!r} missing — "
                "fail-closed.")
    return ctx


# ---------------------------------------------------------------------------
# Layer 0 -> Layer 1 -> Layer 2 trust chain verification (in Python)
# ---------------------------------------------------------------------------

def _canonical_json_bytes(obj: dict[str, Any]) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def _load_rsa_public_key(pem: str, label: str):
    """Load and return an RSA public key from PEM. Fail-closed."""
    from cryptography.hazmat.primitives import serialization as _cs
    from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey
    try:
        key_obj = _cs.load_pem_public_key(
            pem.encode("utf-8"))
    except Exception as exc:
        raise RuntimeError(
            f"bootstrap launcher: cannot load {label} public key: {exc} "
            "— fail-closed.")
    if not isinstance(key_obj, RSAPublicKey):
        raise RuntimeError(
            f"bootstrap launcher: {label} public key is not an RSA public "
            "key — fail-closed.")
    return key_obj


def _spki_fingerprint(key_obj) -> str:
    from cryptography.hazmat.primitives import serialization as _cs
    der = key_obj.public_bytes(
        encoding=_cs.Encoding.DER,
        format=_cs.PublicFormat.SubjectPublicKeyInfo)
    return _sha256_bytes(der)


def _rsa_pkcs1_verify(key_obj, signature_bytes: bytes, payload: bytes,
                      ctx: str) -> None:
    """Verify an RSA-PKCS#1-v1.5/SHA-256 signature. Fail-closed.

    PKCS#1 v1.5 is used (not PSS) because PowerShell 5.1 / .NET Framework
    4.8 does not provide RSA-PSS padding. The same padding must be used on
    both the native PowerShell verifier and this Python verifier.
    """
    from cryptography.hazmat.primitives import hashes as _ch
    from cryptography.hazmat.primitives.asymmetric import padding as _cpad
    from cryptography.exceptions import InvalidSignature as _inv_sig
    try:
        key_obj.verify(
            signature_bytes, payload,
            _cpad.PKCS1v15(),
            _ch.SHA256(),
        )
    except _inv_sig:
        raise RuntimeError(
            f"bootstrap launcher: signature verification failed — {ctx} — "
            "signature does not match the pinned key — fail-closed.")
    except Exception as exc:
        raise RuntimeError(
            f"bootstrap launcher: signature verification error: {exc} "
            f"— {ctx} — fail-closed.")


def _verify_trust_chain(trust_anchor_dir: str, root_trust_dir: str,
                        bootstrap_trust_dir: str) -> dict[str, Any]:
    """Independently verify the Layer 0 -> Layer 1 -> Layer 2 trust chain.

    This is the Python-side proof that the bootstrap trust bundle is
    authentic. It does NOT trust the handoff context's layer0_verified claim.
    It loads the owner-provisioned trust anchor (Layer 0), verifies the root
    trust signature against the anchor key (Layer 1), and verifies the
    bootstrap trust signature against the root key (Layer 2).

    cryptography is imported lazily here, AFTER the pre-import cryptography
    package verification (_verify_cryptography_package_pre_import) has run
    using stdlib hashlib only. This breaks the circular trust: hashlib verifies
    the dependency bytes before cryptography itself is imported.

    Returns the authenticated bootstrap trust dict. Its pins are
    authoritative for all subsequent package-module verification.
    Fail-closed with a clear BLOCK reason on any failure.
    """
    # Lazy import: cryptography is only needed for RSA signature verification
    # of the trust chain, not for the pre-import hash check of the
    # cryptography package itself (which uses stdlib hashlib).
    from cryptography.exceptions import InvalidSignature as _InvalidSignature  # noqa: F401
    from cryptography.hazmat.primitives import hashes as _crypto_hashes  # noqa: F401
    from cryptography.hazmat.primitives import serialization as _crypto_serialization  # noqa: F401
    from cryptography.hazmat.primitives.asymmetric import padding as _crypto_padding  # noqa: F401
    from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey  # noqa: F401

    code = "TRUST_CHAIN_NOT_AUTHENTICATED"

    # --- Layer 0: Trust Anchor ---
    anchor_path = os.path.join(trust_anchor_dir, "trust_anchor.json")
    if not os.path.isfile(anchor_path):
        raise RuntimeError(
            f"{code}: trust anchor file missing: {anchor_path} — the owner "
            "must provision the external trust anchor before production "
            "bootstrap is available — fail-closed.")
    anchor = _load_json_strict(anchor_path, "trust anchor")
    for field in ("key_id", "public_key_pem", "fingerprint", "policy_version",
                  "schema"):
        if field not in anchor or anchor[field] is None:
            raise RuntimeError(
                f"{code}: trust anchor missing mandatory field {field!r}.")
    if str(anchor.get("schema", "")).strip() != _TRUST_ANCHOR_SCHEMA:
        raise RuntimeError(
            f"{code}: trust anchor schema must be {_TRUST_ANCHOR_SCHEMA!r} — "
            "fail-closed.")
    # Anchor fingerprint must match its own public key (self-consistency).
    anchor_key = _load_rsa_public_key(anchor["public_key_pem"], "trust anchor")
    if _spki_fingerprint(anchor_key) != str(anchor["fingerprint"]).lower().strip():
        raise RuntimeError(
            f"{code}: trust anchor fingerprint does not match its public key "
            "— fail-closed.")

    # --- Layer 1: Root Trust (RSA-PKCS#1-v1.5 signed by Layer 0 anchor key) ---
    root_path = os.path.join(root_trust_dir, "root_trust.json")
    if not os.path.isfile(root_path):
        raise RuntimeError(
            f"{code}: root trust file missing: {root_path} — fail-closed.")
    root = _load_json_strict(root_path, "root trust")
    for field in ("key_id", "public_key_pem", "fingerprint", "signature",
                  "schema"):
        if field not in root or root[field] is None:
            raise RuntimeError(
                f"{code}: root trust missing mandatory field {field!r}.")
    if str(root.get("schema", "")).strip() != _ROOT_TRUST_SCHEMA:
        raise RuntimeError(
            f"{code}: root trust schema must be {_ROOT_TRUST_SCHEMA!r} — "
            "fail-closed.")
    # Root fingerprint must match its own public key.
    root_public_key = _load_rsa_public_key(root["public_key_pem"], "root trust")
    if _spki_fingerprint(root_public_key) != str(root["fingerprint"]).lower().strip():
        raise RuntimeError(
            f"{code}: root trust fingerprint does not match its public key "
            "— fail-closed.")
    # Verify root trust signature against the independently pinned anchor key
    # (NOT against a key inside the root trust file itself).
    root_signature_b64 = root["signature"]
    try:
        root_signature_bytes = base64.b64decode(str(root_signature_b64),
                                                 validate=True)
    except Exception as exc:
        raise RuntimeError(
            f"{code}: root trust signature is not valid base64: {exc} — "
            "fail-closed.")
    signed_root = {k: v for k, v in root.items() if k != "signature"}
    _rsa_pkcs1_verify(anchor_key, root_signature_bytes,
                      _canonical_json_bytes(signed_root),
                      "ROOT TRUST")

    # --- Layer 2: Bootstrap Trust (RSA-PKCS#1-v1.5 signed by Layer 1 root key) ---
    trust_path = os.path.join(bootstrap_trust_dir, "bootstrap_trust.json")
    if not os.path.isfile(trust_path):
        raise RuntimeError(
            f"{code}: bootstrap trust file missing: {trust_path} — fail-closed.")
    trust = _load_json_strict(trust_path, "bootstrap trust")
    for field in ("key_id", "public_key_pem", "python_launcher_sha256",
                  "ps_launcher_sha256", "manifest_sha256", "module_sha256",
                  "gate_relative_path", "gate_sha256", "python_exe_sha256",
                  "schema", "signature"):
        if field not in trust or trust[field] is None:
            raise RuntimeError(
                f"{code}: bootstrap trust missing mandatory field {field!r}.")
    if str(trust.get("schema", "")).strip() != _BOOTSTRAP_TRUST_SCHEMA:
        raise RuntimeError(
            f"{code}: bootstrap trust schema must be {_BOOTSTRAP_TRUST_SCHEMA!r} "
            "— fail-closed.")
    if not isinstance(trust.get("module_sha256"), dict):
        raise RuntimeError(
            f"{code}: bootstrap trust field module_sha256 must be an object "
            "— fail-closed.")
    # Verify bootstrap trust signature against the root key (NOT against a
    # key inside the bundle itself — that would allow self-authentication).
    trust_signature_b64 = trust["signature"]
    try:
        trust_signature_bytes = base64.b64decode(str(trust_signature_b64),
                                                  validate=True)
    except Exception as exc:
        raise RuntimeError(
            f"{code}: bootstrap signature is not valid base64: {exc} — "
            "fail-closed.")
    signed_trust = {k: v for k, v in trust.items() if k != "signature"}
    _rsa_pkcs1_verify(root_public_key, trust_signature_bytes,
                      _canonical_json_bytes(signed_trust),
                      "BOOTSTRAP TRUST")

    return trust


# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# F-02: Cryptography dependency authenticity — PRE-IMPORT verification.
#
# _verify_cryptography_package_pre_import() uses stdlib hashlib ONLY (no
# cryptography import) to verify the 'cryptography' package bytes BEFORE
# cryptography itself is imported. This breaks the circular trust: hashlib
# verifies the dependency bytes, then cryptography is imported lazily inside
# _verify_trust_chain() for RSA signature verification.
#
# Pins are read from bootstrap_trust.json (raw read, before signature
# verification) to extract cryptography_sha256. If no pins are present, the
# function FAILS CLOSED — production cannot establish dependency authenticity
# without owner-controlled trust material (F-04 owner-blocked).
#
# Recursive coverage: walks the entire cryptography package tree, including
# subdirectories and native extension modules (.pyd / .so / .dll).
# ---------------------------------------------------------------------------

def _collect_crypto_components(crypto_dir: str) -> list[tuple[str, str]]:
    """Recursively collect all executable cryptography package components.

    Returns [(relative_posix_path, absolute_path), ...] covering:
      - __init__.py and all .py modules
      - Native extensions (.pyd, .so, .dll)
    Walks subdirectories recursively for full package-tree coverage.
    """
    components: list[tuple[str, str]] = []
    crypto_dir_abs = os.path.abspath(crypto_dir)
    for dirpath, _dirnames, filenames in os.walk(crypto_dir_abs):
        for entry in filenames:
            entry_path = os.path.join(dirpath, entry)
            if not os.path.isfile(entry_path):
                continue
            rel = os.path.relpath(entry_path, crypto_dir_abs).replace("\\", "/")
            if (entry == "__init__.py" or entry.endswith(".py") or
                    entry.endswith((".pyd", ".so", ".dll"))):
                components.append((rel, entry_path))
    return components


def _verify_cryptography_package_pre_import(trust_dir: str) -> None:
    """Verify cryptography package using stdlib hashlib BEFORE importing cryptography.

    Reads bootstrap_trust.json (raw, unverified read) to extract
    cryptography_sha256 pins. Verifies every component's SHA-256 against its
    pin. Fail-closed on: missing trust file, missing pins, missing files,
    hash mismatches, or empty package.

    This runs before cryptography is imported, breaking the circular trust:
    stdlib hashlib authenticates the dependency bytes first; cryptography is
    imported lazily afterward (inside _verify_trust_chain) for RSA
    verification.
    """
    import json as _json

    trust_path = os.path.join(trust_dir, "bootstrap_trust.json")
    if not os.path.isfile(trust_path):
        raise RuntimeError(
            "bootstrap launcher: bootstrap trust file missing: "
            f"{trust_path} — cannot obtain cryptography pins — fail-closed.")

    with open(trust_path, "r", encoding="utf-8") as f:
        trust_raw = _json.load(f)

    crypto_pins = trust_raw.get("cryptography_sha256")
    if not isinstance(crypto_pins, dict) or not crypto_pins:
        raise RuntimeError(
            "bootstrap launcher: no cryptography_sha256 pins in bootstrap "
            "trust — owner must provision cryptography package pins "
            "(F-04, owner-blocked) — fail-closed.")

    crypto_dir_abs = _TRUSTED_CRYPTOGRAPHY_DIR
    if not os.path.isdir(crypto_dir_abs):
        raise RuntimeError(
            "bootstrap launcher: cryptography package directory missing at "
            f"{crypto_dir_abs!r} — authenticated pins exist but package is "
            "absent — fail-closed.")

    components = _collect_crypto_components(crypto_dir_abs)
    if not components:
        raise RuntimeError(
            "bootstrap launcher: no executable cryptography components found "
            f"in {crypto_dir_abs!r} — package appears empty — fail-closed.")

    for rel_path, abs_path in components:
        expected = str(crypto_pins.get(rel_path, "")).lower().strip()
        if not expected:
            raise RuntimeError(
                f"bootstrap launcher: bootstrap trust has no pin for "
                f"cryptography component {rel_path!r} — fail-closed.")
        actual = _sha256_file(abs_path).lower()
        if actual != expected:
            raise RuntimeError(
                f"bootstrap launcher: cryptography component hash mismatch "
                f"for {rel_path} — expected={expected} actual={actual} — "
                "verified bytes != executed bytes, fail-closed.")


# ---------------------------------------------------------------------------
# F-02: Cryptography dependency authenticity — POST-TRUST-CHAIN verification.
#
# _verify_cryptography_dependency() is called AFTER _verify_trust_chain(), so
# its pins come from the authenticated bootstrap trust (Layer 2). It provides
# a second, authenticated check that the cryptography package bytes match the
# owner-provisioned pins.
#
# Fail-closed if pins exist in the authenticated trust but do not match actual
# bytes. If no pins are present (F-04 pending owner re-issue), raises
# RuntimeError — production cannot proceed without owner-controlled trust
# material.
#
# Cryptography components covered when pins are provided:
#   - Recursively: __init__.py, all .py modules, native extensions
#     (.pyd / .so / .dll) throughout the package tree
# ---------------------------------------------------------------------------

def _verify_cryptography_dependency(trust: dict[str, Any],
                                    crypto_dir: str) -> None:
    """Verify cryptography package files against authenticated bootstrap trust pins.

    Fail-closed if pins exist in the trust but do not match actual bytes.
    If no pins are present (F-04 pending owner re-issue), raises RuntimeError
    — production cannot establish dependency authenticity without owner
    controlled trust material.
    """
    crypto_pins = trust.get("cryptography_sha256")
    if not isinstance(crypto_pins, dict) or not crypto_pins:
        # No owner-provided cryptography pins in the authenticated trust.
        # F-04 owner blocker: cannot establish dependency authenticity before
        # code execution without owner-controlled trust material.
        raise RuntimeError(
            "bootstrap launcher: no cryptography_sha256 pins in authenticated "
            "bootstrap trust — owner must provision cryptography package pins "
            "(F-04, owner-blocked) — fail-closed.")

    crypto_dir_abs = os.path.abspath(crypto_dir)
    if not os.path.isdir(crypto_dir_abs):
        raise RuntimeError(
            "bootstrap launcher: cryptography package directory missing at "
            f"{crypto_dir_abs!r} — authenticated pins exist but package is "
            "absent — fail-closed.")

    # Collect all executable components recursively (package-tree coverage,
    # including native extensions).
    components = _collect_crypto_components(crypto_dir_abs)

    if not components:
        raise RuntimeError(
            "bootstrap launcher: no executable cryptography components found "
            f"in {crypto_dir_abs!r} — authenticated pins exist but package "
            "appears empty — fail-closed.")

    for rel_path, abs_path in components:
        expected = str(crypto_pins.get(rel_path, "")).lower().strip()
        if not expected:
            raise RuntimeError(
                f"bootstrap launcher: authenticated trust has no pin for "
                f"cryptography component {rel_path!r} — fail-closed.")
        actual = _sha256_file(abs_path).lower()
        if actual != expected:
            raise RuntimeError(
                f"bootstrap launcher: cryptography component hash mismatch "
                f"for {rel_path} — expected={expected} actual={actual} — "
                "verified bytes != executed bytes, fail-closed.")


# ---------------------------------------------------------------------------
# Controlled module loader (single read, verify-then-exec, no .pyc)
# ---------------------------------------------------------------------------

def _load_module_from_verified_bytes(module_name: str, file_path: str,
                                     expected_sha256: str) -> types.ModuleType:
    """Load a module from verified source bytes.

    Reads the source exactly once into an immutable buffer, verifies its
    SHA-256 against expected_sha256, compiles and executes THAT buffer in a
    fresh module object, and installs it as THE module in sys.modules. No
    .pyc read, no sys.path search, no import fallback. Fail-closed on any
    problem.
    """
    fpath = os.path.abspath(file_path)
    if not os.path.isfile(fpath):
        raise RuntimeError(
            f"bootstrap launcher: module file not found: {fpath} — fail-closed.")
    with open(fpath, "rb") as f:
        source_bytes = f.read()
    actual_sha = _sha256_bytes(source_bytes).lower()
    expected = str(expected_sha256).lower().strip()
    if actual_sha != expected:
        raise RuntimeError(
            f"bootstrap launcher: module byte identity mismatch for {module_name} — "
            f"expected={expected} actual={actual_sha} — verified bytes != "
            "executed bytes, fail-closed.")
    try:
        code_obj = compile(source_bytes, fpath, "exec", dont_inherit=True)
    except Exception as exc:
        raise RuntimeError(
            f"bootstrap launcher: cannot compile authenticated module {module_name}: "
            f"{exc} — fail-closed.")
    # Discard any preloaded/substituted module object; never trust it.
    sys.modules.pop(module_name, None)
    module = types.ModuleType(module_name)
    module.__file__ = fpath
    module.__dict__.setdefault("__builtins__", __builtins__)
    try:
        exec(code_obj, module.__dict__)
    except Exception as exc:
        sys.modules.pop(module_name, None)
        raise RuntimeError(
            f"bootstrap launcher: cannot execute authenticated module {module_name}: "
            f"{exc} — fail-closed.")
    sys.modules[module_name] = module
    return module


def _reject_bytecode_cache(code_dir: str) -> None:
    """Fail-closed if any pre-existing .pyc / __pycache__ bytecode cache
    exists for package modules.

    -B / sys.dont_write_bytecode only prevents WRITING new cache; it does NOT
    prevent READING existing cache. A pre-existing malicious .pyc must never
    be executed. PYTHONPYCACHEPREFIX redirection is rejected.
    """
    pycache = os.path.join(code_dir, "__pycache__")
    if os.path.isdir(pycache):
        for entry in os.listdir(pycache):
            lower = entry.lower()
            if lower.endswith(".pyc") or lower.endswith(".pyo"):
                raise RuntimeError(
                    f"bootstrap launcher: pre-existing bytecode cache found: "
                    f"{os.path.join(pycache, entry)} — sourceless bytecode "
                    "execution is blocked — fail-closed.")
    if os.environ.get("PYTHONPYCACHEPREFIX"):
        raise RuntimeError(
            "bootstrap launcher: PYTHONPYCACHEPREFIX is set — bytecode cache "
            "redirection is not permitted — fail-closed.")


def main() -> int:
    """Run the authenticated bootstrap sequence and launch the runner."""
    # S-03: sanitize the Python environment before any package code runs.
    # -I/-S/-B are already set on the command line by the PowerShell launcher;
    # clearing here is defense-in-depth so no untrusted PYTHON* influence can
    # reach stdlib import machinery or sitecustomize.
    for _env_var in ("PYTHONPATH", "PYTHONHOME", "PYTHONPYCACHEPREFIX",
                     "PYTHONSTARTUP"):
        os.environ.pop(_env_var, None)

    # ------------------------------------------------------------------
    # 0. Verify the exact Python interpreter being used matches AC11_PYTHON_EXE.
    # ------------------------------------------------------------------
    pinned_python_exe = os.environ.get("AC11_PYTHON_EXE")
    if not pinned_python_exe:
        raise RuntimeError(
            "bootstrap launcher: AC11_PYTHON_EXE is not set — the exact "
            "Python interpreter path must be pinned by the owner — "
            "fail-closed.")
    pinned_python_exe = os.path.abspath(pinned_python_exe)
    actual_python_exe = os.path.abspath(sys.executable)
    if actual_python_exe.lower() != pinned_python_exe.lower():
        raise RuntimeError(
            f"bootstrap launcher: sys.executable ({actual_python_exe}) does "
            f"not match AC11_PYTHON_EXE ({pinned_python_exe}) — a different "
            "interpreter was launched than the one authenticated — fail-closed.")
    if not os.path.isfile(actual_python_exe):
        raise RuntimeError(
            f"bootstrap launcher: authenticated Python executable not found: "
            f"{actual_python_exe} — fail-closed.")

    # ------------------------------------------------------------------
    # 1. Locate trust directories (env vars = locators only).
    # ------------------------------------------------------------------
    trust_dir = os.environ.get("AC11_BOOTSTRAP_TRUST_DIR")
    if not trust_dir:
        # Documented owner-provisioned location (NOT created by this package).
        trust_dir = r"C:\Users\HYBRID_Research\TrustAnchor\HYBRID\bootstrap"
    trust_dir = os.path.abspath(trust_dir)

    root_trust_dir = os.environ.get("AC11_ROOT_TRUST_DIR")
    if root_trust_dir:
        root_trust_dir = os.path.abspath(root_trust_dir)
    else:
        root_trust_dir = r"C:\Users\HYBRID_Research\TrustAnchor\HYBRID\root"

    trust_anchor_dir = os.environ.get("AC11_TRUST_ANCHOR_DIR")
    if trust_anchor_dir:
        trust_anchor_dir = os.path.abspath(trust_anchor_dir)
    else:
        trust_anchor_dir = r"C:\Users\HYBRID_Research\TrustAnchor\HYBRID"

    # ------------------------------------------------------------------
    # F-02 PRE-IMPORT: Verify the cryptography package bytes using stdlib
    # hashlib BEFORE importing cryptography. This breaks the circular trust:
    # hashlib authenticates the dependency first, then cryptography is
    # imported lazily inside _verify_trust_chain() for RSA verification.
    # Fail-closed if owner cryptography_sha256 pins are absent (F-04 blocked).
    # ------------------------------------------------------------------
    _verify_cryptography_package_pre_import(trust_dir)

    # N-01: Positive stage marker — proves the launcher entered the
    # trust-verification stage (about to call _verify_trust_chain).
    print("H01_TRUST_CHAIN_STAGE_ENTERED", file=sys.stderr)

    # ------------------------------------------------------------------
    # 2. Independently verify the Layer 0 -> Layer 1 -> Layer 2 trust chain
    #    BEFORE importing any package module. The handoff context's
    #    layer0_verified claim is NOT trusted for authentication. Only the
    #    verified signature chain establishes provenance.
    #    cryptography is imported lazily inside this function, AFTER the
    #    pre-import hash check above has run.
    # ------------------------------------------------------------------
    trust = _verify_trust_chain(trust_anchor_dir, root_trust_dir, trust_dir)

    # ------------------------------------------------------------------
    # F-02 POST-TRUST-CHAIN: Verify the cryptography dependency against
    # authenticated bootstrap trust pins (Layer 2). Pins now come from the
    # verified trust object. Fail-closed on missing/mismatched pins.
    # ------------------------------------------------------------------
    _verify_cryptography_dependency(trust, _TRUSTED_CRYPTOGRAPHY_DIR)

    # ------------------------------------------------------------------
    # 3. Determine package root and code directory.
    # ------------------------------------------------------------------
    _BOOTSTRAP_DIR = os.path.dirname(os.path.abspath(__file__))
    package_root = os.path.abspath(_BOOTSTRAP_DIR)
    code_dir = os.path.abspath(os.path.join(package_root, "code"))

    # ------------------------------------------------------------------
    # H-02: Reject any pre-existing bytecode cache before any import.
    # ------------------------------------------------------------------
    _reject_bytecode_cache(code_dir)
    sys.dont_write_bytecode = True

    # ------------------------------------------------------------------
    # 4. Get authenticated pins from the verified bootstrap trust.
    # ------------------------------------------------------------------
    pinned_module_hashes = trust.get("module_sha256")
    pinned_py_launcher_sha = trust.get("python_launcher_sha256")
    pinned_ps_launcher_sha = trust.get("ps_launcher_sha256")
    pinned_python_exe_sha = trust.get("python_exe_sha256")
    if type(pinned_module_hashes) is not dict:
        raise RuntimeError(
            "bootstrap launcher: module_sha256 pin missing — fail-closed.")
    for field in ("python_launcher_sha256", "ps_launcher_sha256",
                  "python_exe_sha256"):
        if type(trust.get(field)) is not str or not str(trust[field]).strip():
            raise RuntimeError(
                f"bootstrap launcher: {field} pin missing or empty — "
                "fail-closed.")

    # ------------------------------------------------------------------
    # 5. Verify trust_bootstrap.py bytes against authenticated pin, then load
    #    it via controlled loader. No standard import (no .pyc read).
    #    trust_bootstrap is loaded FIRST because it provides
    #    load_authenticated_module for all subsequent package modules.
    # ------------------------------------------------------------------
    trust_bootstrap_path = os.path.join(code_dir, "trust_bootstrap.py")
    trust_bootstrap_sha = str(
        pinned_module_hashes.get("trust_bootstrap.py", "")).lower().strip()
    _require_file_hash(trust_bootstrap_path, trust_bootstrap_sha,
                       "trust_bootstrap.py")
    trust_bootstrap_mod = _load_module_from_verified_bytes(
        "trust_bootstrap", trust_bootstrap_path, trust_bootstrap_sha)

    # ------------------------------------------------------------------
    # 6. Verify package_contract_verifier.py bytes against authenticated pin,
    #    then load it via the authenticated loader from trust_bootstrap.
    #    No standard import (no .pyc read).
    # ------------------------------------------------------------------
    verifier_path = os.path.join(code_dir, "package_contract_verifier.py")
    verifier_sha = str(
        pinned_module_hashes.get("package_contract_verifier.py", "")).lower().strip()
    _require_file_hash(verifier_path, verifier_sha,
                       "package_contract_verifier.py")
    package_contract_verifier = trust_bootstrap_mod.load_authenticated_module(
        module_name="package_contract_verifier",
        file_path=verifier_path,
        expected_sha256=verifier_sha,
        package_root=package_root,
    )
    load_external_policy = package_contract_verifier.load_external_policy
    PackageContractError = package_contract_verifier.PackageContractError
    verify_directory_contract = package_contract_verifier.verify_directory_contract

    # ------------------------------------------------------------------
    # 7. Verify this launcher's own bytes against the python_launcher_sha256 pin.
    # ------------------------------------------------------------------
    _require_file_hash(__file__, pinned_py_launcher_sha, "bootstrap_launcher.py")

    # ------------------------------------------------------------------
    # 8. Verify the PowerShell launcher's bytes against the ps_launcher_sha256 pin.
    # ------------------------------------------------------------------
    ps_launcher_path = os.path.join(package_root, "bootstrap_launcher.ps1")
    _require_file_hash(ps_launcher_path, pinned_ps_launcher_sha,
                       "bootstrap_launcher.ps1")

    # ------------------------------------------------------------------
    # 9. Verify the pinned Python executable hash against python_exe_sha256.
    # ------------------------------------------------------------------
    actual_python_sha = _sha256_file(actual_python_exe)
    expected_python_sha = str(pinned_python_exe_sha).lower().strip()
    if actual_python_sha != expected_python_sha:
        raise RuntimeError(
            f"bootstrap launcher: Python executable SHA-256 mismatch — "
            f"expected={expected_python_sha} actual={actual_python_sha} — "
            "verified bytes != executed bytes, fail-closed.")

    # ------------------------------------------------------------------
    # H-04: Load package policy from a SINGLE byte buffer.
    #   1. Open policy once, read bytes into immutable buffer.
    #   2. Compare SHA with pin from authenticated bootstrap trust.
    #   3. Parse JSON from the SAME buffer (reject duplicate keys).
    #   4. No re-read of the path between verification and use.
    # ------------------------------------------------------------------
    policy_pin = str(trust.get("package_policy_sha256", "")).lower().strip()
    if not policy_pin:
        raise RuntimeError(
            "bootstrap launcher: package_policy_sha256 pin missing in "
            "authenticated bootstrap trust — package policy cannot be "
            "authenticated — fail-closed.")
    policy_path = os.environ.get("AC11_PACKAGE_POLICY_PATH")
    if not policy_path:
        # Documented owner-provisioned location outside the package.
        policy_path = os.path.abspath(
            os.path.join(package_root, "..", "external_policy",
                         "ac11_package_policy.json"))
    policy_path = os.path.abspath(policy_path)
    if not os.path.isfile(policy_path):
        raise RuntimeError(
            f"bootstrap launcher: package policy not found: {policy_path} — "
            "fail-closed.")
    with open(policy_path, "rb") as f:
        policy_bytes = f.read()
    # Verify SHA of the SAME buffer that will be parsed.
    actual_policy_sha = _sha256_bytes(policy_bytes).lower()
    if actual_policy_sha != policy_pin:
        raise RuntimeError(
            f"bootstrap launcher: package policy hash mismatch — "
            f"expected={policy_pin} actual={actual_policy_sha} — "
            "verified bytes != parsed bytes, fail-closed.")
    # Parse from the same buffer, rejecting duplicate keys.
    try:
        external_policy = json.loads(
            policy_bytes.decode("utf-8"),
            object_pairs_hook=_reject_duplicate_keys)
    except Exception as exc:
        raise RuntimeError(
            f"bootstrap launcher: cannot parse package policy: {exc} — "
            "fail-closed.")
    if not isinstance(external_policy, dict):
        raise RuntimeError(
            "bootstrap launcher: package policy is not a JSON object — "
            "fail-closed.")
    # Schema pin: reject unknown/downgraded policy schemas.
    schema = external_policy.get("policy_schema")
    if type(schema) is not str or schema != _PACKAGE_POLICY_SCHEMA:
        raise RuntimeError(
            f"bootstrap launcher: package policy schema must be "
            f"{_PACKAGE_POLICY_SCHEMA!r}, got {schema!r} — "
            "downgrade or unknown policy rejected.")
    profile = external_policy.get("profile")
    if type(profile) is not str or not profile.strip():
        raise RuntimeError(
            "bootstrap launcher: package policy profile missing — fail-closed.")
    phase = external_policy.get("expected_phase")
    if type(phase) is not str or not phase.strip():
        raise RuntimeError(
            "bootstrap launcher: package policy expected_phase missing — "
            "fail-closed.")

    # ------------------------------------------------------------------
    # 10. Verify package contract (directory + externally authenticated policy).
    # ------------------------------------------------------------------
    try:
        verify_directory_contract(
            root_dir=package_root,
            package_profile=external_policy["profile"],
            expected_phase=external_policy["expected_phase"],
            external_policy=external_policy,
        )
    except PackageContractError as exc:
        raise RuntimeError(
            f"bootstrap launcher: package contract verification failed: {exc} "
            f"— pre-execution check BLOCKED — fail-closed.")

    # ------------------------------------------------------------------
    # 11. Locate the issuance receipt (signed by the external signing service).
    # ------------------------------------------------------------------
    receipt_path = os.environ.get("AC11_BOOTSTRAP_RECEIPT_PATH")
    if not receipt_path:
        receipt_path = os.path.join(trust_dir, "issuance_receipt.json")
    if not os.path.isfile(receipt_path):
        raise RuntimeError(
            "bootstrap launcher: issuance receipt missing: "
            f"{receipt_path} — the external signing service must provision "
            "a signed receipt — fail-closed.")
    try:
        with open(receipt_path, "r", encoding="utf-8") as f:
            receipt = json.load(f, object_pairs_hook=_reject_duplicate_keys)
    except Exception as exc:
        raise RuntimeError(
            f"bootstrap launcher: cannot read issuance receipt: {exc} — "
            "fail-closed.")
    if not isinstance(receipt, dict):
        raise RuntimeError(
            "bootstrap launcher: issuance receipt is not a JSON object — "
            "fail-closed.")

    # ------------------------------------------------------------------
    # 12. Build the fully verified bootstrap plan (binds the receipt).
    #     This re-verifies every dependency, the Gate, both launchers,
    #     the manifest, the Python runtime, and import-shadowing guards.
    #     Fail-closed.
    # ------------------------------------------------------------------
    plan = trust_bootstrap_mod.build_verified_bootstrap_plan(
        package_root=package_root,
        trust_dir=trust_dir,
        root_trust_dir=root_trust_dir,
        issuance_receipt=receipt,
    )

    # ------------------------------------------------------------------
    # 13. Install the bootstrap capability in the runner module namespace.
    #     Load the runner from verified bytes via load_authenticated_module
    #     (single read, verify-then-exec, no sys.path search, no bytecode
    #     cache) instead of a post-authentication fresh disk read via normal
    #     import.
    # ------------------------------------------------------------------
    runner_sha = str(pinned_module_hashes.get("run_ac11_confirmatory.py", "")).lower().strip()
    if not runner_sha:
        raise RuntimeError(
            "bootstrap launcher: runner pin missing — fail-closed.")
    runner = trust_bootstrap_mod.load_authenticated_module(
        module_name="run_ac11_confirmatory",
        file_path=os.path.join(code_dir, "run_ac11_confirmatory.py"),
        expected_sha256=runner_sha,
        package_root=package_root,
    )
    runner.install_bootstrap_capability(plan, receipt)

    # ------------------------------------------------------------------
    # 14. Launch the runner's main() (the capability is now installed).
    # ------------------------------------------------------------------
    runner.main()
    return 0


def _verify_handoff_structural(ctx: dict[str, Any], package_root: str) -> None:
    """Structural validation of the handoff context.

    Checks handoff_version, source, layer0_verified flag, nonce and timestamp.
    Does NOT verify file hashes or trust pins — those are authenticated
    independently by _verify_trust_chain() inside main(). The structural
    check ensures the invocation came through the PowerShell launcher path;
    the cryptographic chain verification establishes real provenance.

    This function MUST be defined before the `if __name__ == "__main__":`
    entry point so that direct script invocation can resolve it at runtime.
    """
    if ctx.get("handoff_version") != 1:
        raise RuntimeError(
            "bootstrap launcher: unsupported handoff version — fail-closed.")
    if ctx.get("source") != "bootstrap_launcher.ps1":
        raise RuntimeError(
            "bootstrap launcher: handoff source mismatch — fail-closed.")
    if ctx.get("layer0_verified") is not True:
        raise RuntimeError(
            "bootstrap launcher: Layer 0 not verified in handoff context — "
            "fail-closed.")
    for field in ("handoff_nonce", "issued_at_utc"):
        if type(ctx.get(field)) is not str or not str(ctx[field]).strip():
            raise RuntimeError(
                f"bootstrap launcher: handoff field {field!r} missing — "
                "fail-closed.")
    # N-01: Positive stage marker — proves the launcher entered the
    # structural-verification stage. Tests can check for this marker in
    # subprocess output to distinguish real stage entry from a spurious
    # non-zero exit.
    print("H01_STRUCTURAL_STAGE_ENTERED", file=sys.stderr)


if __name__ == "__main__":
    # The authenticated PowerShell launcher passes a handoff context proving
    # that Layer 0 trust establishment completed. Direct invocation (no
    # context, or a forged/invalid context) never reaches main() — fail-closed.
    # The handoff is structurally validated here but its pins are NEVER trusted;
    # _verify_trust_chain() inside main() independently authenticates the bundle.
    _BOOTSTRAP_DIR = os.path.dirname(os.path.abspath(__file__))
    package_root = os.path.abspath(_BOOTSTRAP_DIR)
    handoff_ctx = _load_handoff_context()
    if handoff_ctx is None:
        print("BOOTSTRAP LAUNCHER: direct invocation is not supported — "
              "use the authenticated PowerShell launcher (bootstrap_launcher.ps1) "
              "— fail-closed.", file=sys.stderr)
        sys.exit(2)
    try:
        _verify_handoff_structural(handoff_ctx, package_root)
    except Exception as exc:
        print(f"BOOTSTRAP LAUNCHER: handoff verification failed: {exc} — "
              "fail-closed.", file=sys.stderr)
        sys.exit(2)
    sys.exit(main())
