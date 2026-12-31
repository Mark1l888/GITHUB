"""
receipt.py — V14 canonical bootstrap receipt authentication.

Implements the complete canonical receipt verification pipeline (section 5):

  1. Strictly parse receipt structure (duplicate JSON keys rejected).
  2. Validate schema and mandatory fields.
  3. Resolve the expected role-specific key from independently authenticated
     trust.
  4. Compare the receipt key_id with the authenticated expected key_id.
  5. Enforce signer role and role authorization.
  6. Validate project, protocol, release, package, manifest, launcher,
     runtime, dependency, Gate, and scope bindings against actual expected
     values (not merely well-formedness).
  7. Validate challenge and issuance request identity.
  8. Validate issued_at / expires_at: time-zone handling, clock policy,
     maximum lifetime, future-issuance tolerance, expiry.
  9. Reject unsupported policy versions and downgrade attempts.
  10. Construct the exact canonical signed payload.
  11. Verify the cryptographic signature (fixed algorithm, no downgrade).
  12. Atomically claim the nonce in the authenticated durable replay
      authority.
  13. Install the bootstrap capability only after all preceding steps succeed.

A failed validation MUST NOT consume a nonce. A valid receipt consumes its
nonce exactly once. A replay is rejected.

No production keys are provisioned here; tests use disposable synthetic keys.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import sys
from datetime import datetime, timezone, timedelta
from typing import Any

from d9_attestation import D9AttestationError
from trust_bootstrap import (
    _canonical_bytes,
    _is_hex_sha256,
    _load_json_strict,
    _no_duplicate_keys,
    _require,
    _sha256_hex,
    _sha256_file,
    BootstrapTrustError,
    PROTOCOL_IDENTITY,
    PROJECT_IDENTITY,
    PSS_SALT_LENGTH_BYTES,
)

RECEIPT_SCHEMA = "ac11-bootstrap-receipt-v1"
RECEIPT_SCHEMA_VERSION = 1

# Fixed signature algorithm (no caller-selected algorithm, no downgrade).
SIGNATURE_ALGORITHM = "RSA-PSS/SHA-256"
SIGNATURE_POLICY = "ac11-receipt-sig-policy-v1"

# Maximum receipt validity interval (seconds). Prevents long-lived receipts.
MAX_VALIDITY_SECONDS = 7 * 24 * 60 * 60  # 7 days

# Clock tolerance for future-issued receipts and expiry (seconds).
CLOCK_SKEW_SECONDS = 300

# Mandatory receipt fields.
MANDATORY_FIELDS = (
    "schema", "schema_version", "key_id", "signer_role",
    "project", "protocol", "release_identity",
    "package_sha256", "source_manifest_sha256",
    "python_launcher_sha256", "ps_launcher_sha256",
    "python_runtime_identity", "gate_sha256",
    "dependency_set_sha256", "nonce", "challenge_id",
    "scope", "issued_at", "expires_at",
    "signature", "policy_version",
)

# Roles authorized to issue bootstrap receipts.
AUTHORIZED_SIGNER_ROLES = frozenset({"bootstrap_issuer", "owner_delegate"})

# Revoked keys / roles (test-provisioned; production loads from external CRL).
REVOKED_KEY_IDS: frozenset[str] = frozenset()
REVOKED_ROLES: frozenset[str] = frozenset()


class ReceiptError(Exception):
    """Raised when receipt verification fails. Fail-closed."""


def _require_receipt(condition: bool, message: str) -> None:
    if not condition:
        raise ReceiptError(message)


def _parse_iso_utc(value: str) -> datetime:
    if type(value) is not str:
        raise ReceiptError(f"receipt: timestamp must be a str, got "
                           f"{type(value).__name__}")
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except Exception as exc:
        raise ReceiptError(f"receipt: malformed timestamp {value!r}: {exc}")


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _load_rsa_public_key(pem: str, ctx: str):
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey
    except Exception as exc:
        raise ReceiptError(f"{ctx}: signature verification requires the "
                           f"'cryptography' package: {exc} — fail-closed.")
    try:
        key_obj = serialization.load_pem_public_key(pem.encode("utf-8"))
    except Exception as exc:
        raise ReceiptError(f"{ctx}: cannot load public key: {exc} — fail-closed.")
    if not isinstance(key_obj, RSAPublicKey):
        raise ReceiptError(f"{ctx}: public key is not an RSA public key — "
                           "fail-closed.")
    return key_obj


def _rsa_pss_verify(key_obj, signature_bytes: bytes, payload: bytes,
                    ctx: str) -> None:
    try:
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import padding
        from cryptography.exceptions import InvalidSignature
    except Exception as exc:
        raise ReceiptError(f"{ctx}: signature verification requires the "
                           f"'cryptography' package: {exc} — fail-closed.")
    try:
        key_obj.verify(
            signature_bytes, payload,
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                        salt_length=PSS_SALT_LENGTH_BYTES),
            hashes.SHA256(),
        )
    except InvalidSignature:
        raise ReceiptError(
            f"{ctx}: signature verification failed — signature does not match "
            "the expected key — fail-closed.")
    except Exception as exc:
        raise ReceiptError(f"{ctx}: signature verification error: {exc} — "
                           "fail-closed.")


# ---------------------------------------------------------------------------
# Receipt parsing and canonical payload.
# ---------------------------------------------------------------------------

def parse_receipt(receipt_path: str) -> dict[str, Any]:
    """Step 1: Strictly parse receipt structure.

    Rejects duplicate JSON keys and non-object payloads. Fail-closed.
    """
    if type(receipt_path) is not str or not receipt_path.strip():
        raise ReceiptError("receipt: receipt path is not provisioned.")
    if not os.path.isfile(receipt_path):
        raise ReceiptError(f"receipt: receipt file missing: {receipt_path} "
                           "— fail-closed.")
    try:
        with open(receipt_path, "rb") as f:
            raw = f.read()
    except Exception as exc:
        raise ReceiptError(f"receipt: cannot read receipt {receipt_path}: "
                           f"{exc} — fail-closed.")
    try:
        receipt = json.loads(raw.decode("utf-8"),
                             object_pairs_hook=_no_duplicate_keys)
    except ValueError as exc:
        raise ReceiptError(
            f"receipt: duplicate or ambiguous JSON keys in {receipt_path}: "
            f"{exc} — fail-closed.")
    except Exception as exc:
        raise ReceiptError(f"receipt: cannot parse receipt {receipt_path}: "
                           f"{exc} — fail-closed.")
    if not isinstance(receipt, dict):
        raise ReceiptError("receipt: receipt content is not a JSON object — "
                           "fail-closed.")
    return receipt


def canonical_receipt_payload(receipt: dict[str, Any]) -> bytes:
    """Step 10: Construct the exact canonical signed payload.

    The `signature` field is excluded so the signature authenticates the
    receipt content rather than signing itself. All other fields are included
    in deterministic canonical order.
    """
    signed = {k: v for k, v in receipt.items() if k != "signature"}
    return _canonical_bytes(signed)


# ---------------------------------------------------------------------------
# Mandatory-field and schema validation.
# ---------------------------------------------------------------------------

def validate_schema_and_fields(receipt: dict[str, Any]) -> None:
    """Step 2: Validate schema and mandatory fields."""
    schema = receipt.get("schema")
    _require_receipt(type(schema) is str and schema == RECEIPT_SCHEMA,
                     f"receipt: schema must be {RECEIPT_SCHEMA!r}, got "
                     f"{schema!r} — unsupported or missing schema.")
    schema_version = receipt.get("schema_version")
    _require_receipt(type(schema_version) is int and
                     schema_version == RECEIPT_SCHEMA_VERSION,
                     f"receipt: schema_version must be {RECEIPT_SCHEMA_VERSION} "
                     f"(exact int), got {schema_version!r} — downgrade or "
                     "unsupported version.")
    policy_version = receipt.get("policy_version")
    _require_receipt(type(policy_version) is str and policy_version.strip() != "",
                     "receipt: policy_version is missing or empty.")
    for field in MANDATORY_FIELDS:
        if field in ("schema", "schema_version", "policy_version"):
            continue
        _require_receipt(field in receipt and receipt[field] is not None,
                         f"receipt: mandatory field {field!r} is missing.")
        value = receipt[field]
        if type(value) is str:
            _require_receipt(value.strip() != "",
                             f"receipt: mandatory field {field!r} is empty.")


# ---------------------------------------------------------------------------
# Role and key binding.
# ---------------------------------------------------------------------------

def resolve_expected_key(
    receipt: dict[str, Any],
    trusted_keys: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Step 3-4: Resolve the expected role-specific key and compare key_id.

    trusted_keys maps key_id -> {"public_key_pem": ..., "role": ...,
    "revoked": bool}. This is resolved from independently authenticated trust
    (never from the receipt itself).

    Returns the expected key record. Fail-closed on unknown key, wrong key ID,
    revoked key, or missing key ID.
    """
    key_id = receipt.get("key_id")
    _require_receipt(type(key_id) is str and key_id.strip() != "",
                     "receipt: key_id is missing or empty.")
    if key_id in REVOKED_KEY_IDS:
        raise ReceiptError(
            f"receipt: key_id {key_id!r} is revoked — fail-closed.")
    if key_id not in trusted_keys:
        raise ReceiptError(
            f"receipt: key_id {key_id!r} is not in the authenticated "
            "trusted-key set — unknown key ID.")
    key_record = trusted_keys[key_id]
    if key_record.get("revoked") is True:
        raise ReceiptError(
            f"receipt: key_id {key_id!r} is revoked in trust store — "
            "fail-closed.")
    return key_record


def enforce_signer_role(receipt: dict[str, Any],
                        key_record: dict[str, Any]) -> None:
    """Step 5: Enforce signer role and role authorization."""
    role = receipt.get("signer_role")
    _require_receipt(type(role) is str and role.strip() != "",
                     "receipt: signer_role is missing or empty.")
    if role in REVOKED_ROLES:
        raise ReceiptError(
            f"receipt: signer_role {role!r} is revoked — fail-closed.")
    if role not in AUTHORIZED_SIGNER_ROLES:
        raise ReceiptError(
            f"receipt: signer_role {role!r} is not an authorized signer role "
            f"({sorted(AUTHORIZED_SIGNER_ROLES)}) — fail-closed.")
    expected_role = key_record.get("role")
    if type(expected_role) is not str or expected_role != role:
        raise ReceiptError(
            f"receipt: signer_role {role!r} does not match the key's "
            f"authorized role {expected_role!r} — role binding mismatch.")


# ---------------------------------------------------------------------------
# Field binding to actual expected values.
# ---------------------------------------------------------------------------

def _require_binding(receipt_value: Any, expected_value: Any, field: str,
                     ctx: str) -> None:
    """Compare a receipt field against the actual expected value.

    Hash fields are validated as exact 64-char hex digests before comparison.
    No str() coercion; no case-insensitive shortcut beyond lower()-normalizing
    two already-validated hex digests.
    """
    if field in ("package_sha256", "source_manifest_sha256",
                 "python_launcher_sha256", "ps_launcher_sha256",
                 "gate_sha256", "dependency_set_sha256",
                 "python_runtime_identity"):
        _require_receipt(_is_hex_sha256(receipt_value),
                         f"{ctx}: {field} is not an exact 64-char hex digest.")
        _require_receipt(_is_hex_sha256(expected_value),
                         f"{ctx}: expected {field} is not an exact 64-char "
                         "hex digest.")
        _require_receipt(str(receipt_value).lower() ==
                         str(expected_value).lower(),
                         f"{ctx}: {field} binding mismatch — receipt "
                         f"{receipt_value!r} != expected {expected_value!r} "
                         "— fail-closed.")
    else:
        _require_receipt(receipt_value == expected_value,
                         f"{ctx}: {field} binding mismatch — receipt "
                         f"{receipt_value!r} != expected {expected_value!r} "
                         "— fail-closed.")


def validate_bindings(
    receipt: dict[str, Any],
    *,
    expected_project: str,
    expected_protocol: str,
    expected_release_identity: str,
    expected_package_sha256: str,
    expected_source_manifest_sha256: str,
    expected_python_launcher_sha256: str,
    expected_ps_launcher_sha256: str,
    expected_python_runtime_identity: str,
    expected_gate_sha256: str,
    expected_dependency_set_sha256: str,
    expected_scope: str,
    expected_policy_version: str,
) -> None:
    """Step 6: Bind every receipt field to actual expected values.

    Each field is compared against the independently authenticated runtime
    value. A well-formed but wrong value is rejected.
    """
    ctx = "receipt binding validation"
    _require_binding(receipt.get("project"), expected_project, "project", ctx)
    _require_binding(receipt.get("protocol"), expected_protocol, "protocol",
                     ctx)
    _require_binding(receipt.get("release_identity"), expected_release_identity,
                     "release_identity", ctx)
    _require_binding(receipt.get("package_sha256"), expected_package_sha256,
                     "package_sha256", ctx)
    _require_binding(receipt.get("source_manifest_sha256"),
                     expected_source_manifest_sha256,
                     "source_manifest_sha256", ctx)
    _require_binding(receipt.get("python_launcher_sha256"),
                     expected_python_launcher_sha256,
                     "python_launcher_sha256", ctx)
    _require_binding(receipt.get("ps_launcher_sha256"),
                     expected_ps_launcher_sha256, "ps_launcher_sha256", ctx)
    _require_binding(receipt.get("python_runtime_identity"),
                     expected_python_runtime_identity,
                     "python_runtime_identity", ctx)
    _require_binding(receipt.get("gate_sha256"), expected_gate_sha256,
                     "gate_sha256", ctx)
    _require_binding(receipt.get("dependency_set_sha256"),
                     expected_dependency_set_sha256,
                     "dependency_set_sha256", ctx)
    _require_binding(receipt.get("scope"), expected_scope, "scope", ctx)
    _require_binding(receipt.get("policy_version"), expected_policy_version,
                     "policy_version", ctx)


# ---------------------------------------------------------------------------
# Challenge and issuance-request identity.
# ---------------------------------------------------------------------------

def validate_challenge(receipt: dict[str, Any],
                       expected_challenge_id: str) -> None:
    """Step 7: Validate challenge and issuance request identity."""
    challenge_id = receipt.get("challenge_id")
    _require_receipt(type(challenge_id) is str and challenge_id.strip() != "",
                     "receipt: challenge_id is missing or empty.")
    _require_receipt(challenge_id == expected_challenge_id,
                     f"receipt: challenge_id {challenge_id!r} does not match "
                     f"the expected issuance-request identity "
                     f"{expected_challenge_id!r} — fail-closed.")


# ---------------------------------------------------------------------------
# Time validation.
# ---------------------------------------------------------------------------

def validate_timing(receipt: dict[str, Any],
                    now: datetime | None = None,
                    clock_skew_seconds: int = CLOCK_SKEW_SECONDS) -> None:
    """Step 8: Validate issued_at / expires_at and clock policy.

    Checks:
      * issued_at and expires_at are present and parseable as UTC timestamps.
      * issued_at is not in the future beyond clock skew.
      * expires_at is present.
      * expires_at is strictly after issued_at.
      * now is not beyond expires_at + clock skew (not expired).
      * validity interval (expires_at - issued_at) does not exceed the
        maximum allowed interval.
    Fail-closed on any violation.
    """
    now = now or _utc_now()
    skew = timedelta(seconds=clock_skew_seconds)

    issued_at_raw = receipt.get("issued_at")
    expires_at_raw = receipt.get("expires_at")

    _require_receipt(type(issued_at_raw) is str and issued_at_raw.strip() != "",
                     "receipt: issued_at is missing.")
    _require_receipt(type(expires_at_raw) is str and expires_at_raw.strip() != "",
                     "receipt: expires_at is missing.")

    issued_at = _parse_iso_utc(issued_at_raw)
    expiry_dt = _parse_iso_utc(expires_at_raw)

    _require_receipt(issued_at <= now + skew,
                     "receipt: issuance time is in the future beyond clock "
                     "skew — future-issued receipt — fail-closed.")
    _require_receipt(expiry_dt > issued_at,
                     "receipt: expires_at must be strictly after issued_at — "
                     "fail-closed.")
    _require_receipt(now <= expiry_dt + skew,
                     f"receipt: expired at {expires_at_raw!r} — fail-closed.")
    validity = (expiry_dt - issued_at).total_seconds()
    _require_receipt(validity <= MAX_VALIDITY_SECONDS,
                     f"receipt: excessive validity interval "
                     f"({validity:.0f}s > {MAX_VALIDITY_SECONDS}s) — "
                     "fail-closed.")


# ---------------------------------------------------------------------------
# Signature verification.
# ---------------------------------------------------------------------------

def verify_signature(receipt: dict[str, Any],
                     key_record: dict[str, Any]) -> None:
    """Step 11: Verify the cryptographic signature.

    The signature algorithm and parameters are fixed by the authenticated
    authority (RSA-PSS/SHA-256/fixed salt). No downgrade, no caller-selected
    algorithm. Fail-closed on invalid/malformed/downgraded signature.
    """
    signature_b64 = receipt.get("signature")
    _require_receipt(type(signature_b64) is str and signature_b64.strip() != "",
                     "receipt: signature is missing.")
    try:
        signature_bytes = base64.b64decode(str(signature_b64), validate=True)
    except Exception as exc:
        raise ReceiptError(f"receipt: signature is not valid base64: {exc} "
                           "— fail-closed.")

    # The algorithm/policy is fixed; a receipt that claims a different
    # algorithm is rejected (downgrade protection).
    alg = receipt.get("signature_algorithm")
    if alg is not None:
        _require_receipt(alg == SIGNATURE_ALGORITHM,
                         f"receipt: unsupported signature algorithm "
                         f"{alg!r} — only {SIGNATURE_ALGORITHM!r} is "
                         "permitted — fail-closed (downgrade protection).")
    policy = receipt.get("signature_policy")
    if policy is not None:
        _require_receipt(policy == SIGNATURE_POLICY,
                         f"receipt: unsupported signature policy {policy!r} "
                         "— fail-closed (downgrade protection).")

    public_key_pem = key_record.get("public_key_pem")
    _require_receipt(type(public_key_pem) is str and public_key_pem.strip() != "",
                     "receipt: trusted key record lacks public_key_pem.")
    key_obj = _load_rsa_public_key(public_key_pem, "receipt signature")
    payload = canonical_receipt_payload(receipt)
    _rsa_pss_verify(key_obj, signature_bytes, payload,
                    "receipt signature verification")


# ---------------------------------------------------------------------------
# Nonce claiming (durable replay authority).
# ---------------------------------------------------------------------------

def claim_nonce(
    nonce: str,
    replay_registry: Any,
    attestation_id: str | None = None,
) -> None:
    """Step 12: Atomically claim the nonce in the authenticated durable
    replay authority.

    The nonce must not already be claimed. Fail-closed on replay or registry
    failure. A valid nonce is consumed exactly once.

    The replay_registry must expose accept_once(attestation_id, nonce) ->
    bool (atomic check-and-commit under cross-process lock).
    """
    if type(nonce) is not str or not nonce.strip():
        raise ReceiptError("receipt: nonce must be a non-empty str.")
    aid = attestation_id or nonce
    if type(aid) is not str or not aid.strip():
        raise ReceiptError("receipt: attestation_id must be a non-empty str.")
    accept_once = getattr(replay_registry, "accept_once", None)
    if not callable(accept_once):
        raise ReceiptError(
            "receipt: replay registry exposes no accept_once() — "
            "fail-closed.")
    # Atomic check-and-consume: raises on replay. Translate registry errors
    # into ReceiptError so callers see a single error type.
    try:
        accept_once(aid, nonce)
    except D9AttestationError as exc:
        raise ReceiptError(
            f"receipt: nonce claim rejected — {exc} — fail-closed.")


# ---------------------------------------------------------------------------
# Top-level verification pipeline.
# ---------------------------------------------------------------------------

class VerifiedReceipt:
    """Outcome of a successful, complete receipt verification."""

    def __init__(self, receipt: dict[str, Any], key_record: dict[str, Any],
                 token_hash: str):
        self.receipt = receipt
        self.key_record = key_record
        self.key_id = key_record.get("key_id") if isinstance(key_record,
                                                              dict) else None
        self.signer_role = receipt.get("signer_role")
        self.token_hash = token_hash
        self.package_sha256 = receipt.get("package_sha256")
        self.nonce = receipt.get("nonce")


def verify_receipt(
    receipt_path: str,
    *,
    trusted_keys: dict[str, dict[str, Any]],
    expected_key_id: str,
    expected_project: str = PROJECT_IDENTITY,
    expected_protocol: str = PROTOCOL_IDENTITY,
    expected_release_identity: str,
    expected_package_sha256: str,
    expected_source_manifest_sha256: str,
    expected_python_launcher_sha256: str,
    expected_ps_launcher_sha256: str,
    expected_python_runtime_identity: str,
    expected_gate_sha256: str,
    expected_dependency_set_sha256: str,
    expected_scope: str,
    expected_challenge_id: str,
    expected_policy_version: str,
    replay_registry: Any,
    now: datetime | None = None,
) -> VerifiedReceipt:
    """Complete canonical receipt verification pipeline (section 5).

    Order:
      1. Strictly parse receipt structure.
      2. Validate schema and mandatory fields.
      3. Resolve expected role-specific key from authenticated trust.
      4. Compare receipt key_id with the authenticated expected key_id.
      5. Enforce signer role and role authorization.
      6. Bind every field to actual expected values.
      7. Validate challenge and issuance request identity.
      8. Validate issued_at / expires_at and clock policy.
      9. Reject unsupported policy versions and downgrade attempts.
      10. Construct the exact canonical signed payload.
      11. Verify the cryptographic signature.
      12. Atomically claim the nonce in the durable replay authority.
      13. Return the verified receipt (capability installed by caller only
          after this returns successfully).

    A failed validation does NOT consume a nonce. A valid receipt consumes
    its nonce exactly once (step 12). Fail-closed on any failure.
    """
    # Steps 1-2.
    receipt = parse_receipt(receipt_path)
    validate_schema_and_fields(receipt)

    # Steps 3-4: resolve key and compare key_id.
    key_record = resolve_expected_key(receipt, trusted_keys)
    _require_receipt(str(key_record.get("key_id")) == str(expected_key_id),
                     f"receipt: key_id {receipt.get('key_id')!r} does not "
                     f"match the authenticated expected key_id "
                     f"{expected_key_id!r} — fail-closed.")

    # Step 5: role enforcement.
    enforce_signer_role(receipt, key_record)

    # Step 6: field bindings to actual expected values.
    validate_bindings(
        receipt,
        expected_project=expected_project,
        expected_protocol=expected_protocol,
        expected_release_identity=expected_release_identity,
        expected_package_sha256=expected_package_sha256,
        expected_source_manifest_sha256=expected_source_manifest_sha256,
        expected_python_launcher_sha256=expected_python_launcher_sha256,
        expected_ps_launcher_sha256=expected_ps_launcher_sha256,
        expected_python_runtime_identity=expected_python_runtime_identity,
        expected_gate_sha256=expected_gate_sha256,
        expected_dependency_set_sha256=expected_dependency_set_sha256,
        expected_scope=expected_scope,
        expected_policy_version=expected_policy_version,
    )

    # Step 7: challenge.
    validate_challenge(receipt, expected_challenge_id)

    # Step 8: timing.
    validate_timing(receipt, now=now)

    # Steps 9-10 handled in validate_schema_and_fields (policy_version) and
    # canonical_receipt_payload. Step 11: signature.
    verify_signature(receipt, key_record)

    # Step 12: atomic nonce claim. Only reached if ALL preceding steps passed.
    claim_nonce(receipt.get("nonce"), replay_registry,
                attestation_id=receipt.get("attestation_id", receipt["nonce"]))

    return VerifiedReceipt(receipt, key_record,
                           _sha256_hex(receipt["nonce"].encode("utf-8")))
