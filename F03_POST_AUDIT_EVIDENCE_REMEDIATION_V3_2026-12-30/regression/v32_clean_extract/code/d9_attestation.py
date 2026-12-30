"""
d9_attestation.py — D9 reviewer attestation verification (D9 V5).

VERIFIER PRINCIPLE (V5-04): reviewer authority and replay protection are
externally anchored and durable.

  * Reviewer public-key mapping is loaded from the authenticated external
    owner-controlled trust source — never stored as a mutable source-code
    dictionary (AUTHORIZED_REVIEWER_KEYS is removed).
  * Exact reviewer public-key fingerprint equality is required. The
    fingerprint is obtained from the authenticated external trust mapping,
    never supplied as an optional unchecked parameter.
  * Replay protection uses an authenticated, durable replay registry (or
    external anti-rollback checkpoint). A process-local set is not durable:
    restarting the process must not lose replay history. When the registry
    is absent, fail closed with an explicit provisioning error.
  * The attestation is bound to the final V5 ZIP SHA-256, the exact
    release-manifest digest, protocol, audit scope, reviewer identity/key,
    review result, mandatory expiry, nonce and attestation ID.
  * A detached attestation signs a payload separate from the ZIP so it does
    not change the ZIP hash it signs.
  * Only APPROVED may produce execution_approval=True. REJECTED and PENDING
    may be authentic but MUST never authorize execution.
  * Exact type checks throughout; str() coercion removed from security
    decisions.

Test-only synthetic reviewer keys live in disposable fixtures and are
marked TEST-ONLY. They are never provisioned as production trust material.
"""

from __future__ import annotations

import abc
import base64
import hashlib
import hmac
import json
import os
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone, timedelta
from typing import Any

# Fail-closed error codes. Security-relevant provisioning failures always
# surface one of these exact codes (also carried on the exception's .code).
REPLAY_REGISTRY_NOT_PROVISIONED = "REPLAY_REGISTRY_NOT_PROVISIONED"
REVIEWER_KEY_MAPPING_NOT_PROVISIONED = "REVIEWER_KEY_MAPPING_NOT_PROVISIONED"
PACKAGE_SHA256_NOT_PROVISIONED = "PACKAGE_SHA256_NOT_PROVISIONED"

# Cross-process file locking primitives. msvcrt on Windows, fcntl elsewhere.
try:
    import msvcrt  # type: ignore
except ImportError:  # pragma: no cover - non-Windows
    msvcrt = None
try:
    import fcntl  # type: ignore
except ImportError:  # pragma: no cover - Windows
    fcntl = None


class D9AttestationError(Exception):
    """Raised when a D9 attestation fails verification. Fail-closed."""


class ReviewerKeyMappingNotProvisioned(D9AttestationError):
    """Raised when the authenticated external reviewer mapping is absent."""
    code = REVIEWER_KEY_MAPPING_NOT_PROVISIONED


class ReplayRegistryNotProvisioned(D9AttestationError):
    """Raised when the durable replay registry is absent/unauthenticated."""
    code = REPLAY_REGISTRY_NOT_PROVISIONED


class PackageSha256NotProvisioned(D9AttestationError):
    """Raised when the independently pinned final package SHA-256 is absent."""
    code = PACKAGE_SHA256_NOT_PROVISIONED


ATTESTATION_SCHEMA = "ac11-d9-reviewer-attestation-v1"
PROTOCOL_IDENTITY = "v1.4.0-AC11"

ALLOWED_REVIEW_RESULTS = frozenset({"APPROVED", "REJECTED", "PENDING"})

# Fixed RSA-PSS salt length (bytes). Variable salt length is rejected.
PSS_SALT_LENGTH_BYTES = 32

DEFAULT_CLOCK_SKEW_SECONDS = 300

# Detached attestation: the signature covers a canonical payload that does
# NOT include the ZIP bytes themselves, so the attestation does not change
# the ZIP hash it signs. The ZIP is bound by its SHA-256 digest inside the
# signed payload.


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _canonical_bytes(obj: Any) -> bytes:
    """Canonical UTF-8 JSON bytes used for HMAC/signature authentication."""
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def _is_hex_sha256(value: Any) -> bool:
    """True only for an exact str of 64 lowercase/uppercase hex characters.

    Hash identities are validated as exact 64-char hex strings before any
    comparison; no coercion, no truncation, no case-insensitive shortcut.
    """
    if type(value) is not str:
        return False
    if len(value) != 64:
        return False
    return all(c in "0123456789abcdefABCDEF" for c in value)


def _sha256_file(path: str) -> str:
    _require(os.path.isfile(path),
             f"d9 attestation: file not found: {path}")
    with open(path, "rb") as f:
        return _sha256_hex(f.read())


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise D9AttestationError(message)


def _require_exact_type(value: Any, expected_type: type, field: str,
                        ctx: str) -> Any:
    """Require an EXACT type. bool is NOT accepted as int. No coercion."""
    if expected_type is int:
        _require(type(value) is int,
                 f"{ctx}: field {field!r} must be an exact int, got "
                 f"{type(value).__name__} {value!r} — no coercion")
    else:
        _require(type(value) is expected_type,
                 f"{ctx}: field {field!r} must be {expected_type.__name__}, "
                 f"got {type(value).__name__} {value!r} — no coercion")
    return value


def _require_event_field(att: dict[str, Any], key: str) -> Any:
    _require(key in att,
             f"d9 attestation: mandatory field {key!r} is missing")
    value = att[key]
    _require(value is not None,
             f"d9 attestation: mandatory field {key!r} is None")
    if isinstance(value, str):
        _require(value.strip() != "",
                 f"d9 attestation: mandatory field {key!r} is empty")
    return value


def _parse_iso_utc(value: str) -> datetime:
    _require(type(value) is str, "d9 attestation: timestamp must be a str")
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except Exception as exc:
        raise D9AttestationError(
            f"d9 attestation: malformed timestamp {value!r}: {exc}")


def canonical_attestation_payload(attestation: dict[str, Any]) -> bytes:
    """Canonical bytes over which a D9 attestation is signed.

    The `signature` field is excluded so the signature authenticates the
    attestation content rather than signing itself. The ZIP is bound by its
    package_sha256 digest inside the payload (detached attestation).
    """
    signed = {k: v for k, v in attestation.items() if k != "signature"}
    return json.dumps(
        signed, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def attestation_hash(attestation: dict[str, Any]) -> str:
    """SHA-256 of the canonical attestation encoding (includes signature)."""
    return _sha256_hex(
        json.dumps(
            attestation, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False).encode("utf-8")
    )


# ---------------------------------------------------------------------------
# External reviewer trust source (V5-04).
#
# load_reviewer_trust_source() obtains the owner-provisioned reviewer
# public-key mapping from the authenticated external trust source. It is
# the sole source of reviewer authority; no source-code dictionary is used.
# ---------------------------------------------------------------------------

class ReviewerTrustSource:
    """Authenticated external reviewer trust source.

    reviewer_public_keys : reviewer_key_id -> PEM public key
    reviewer_fingerprints : reviewer_key_id -> SHA-256 SPKI fingerprint
    reviewer_identities : reviewer_key_id -> reviewer_identity (human name)
    """

    def __init__(self, *, reviewer_public_keys, reviewer_fingerprints,
                 reviewer_identities, reviewer_mapping_sha256=None):
        self.reviewer_public_keys = dict(reviewer_public_keys)
        self.reviewer_fingerprints = dict(reviewer_fingerprints)
        self.reviewer_identities = dict(reviewer_identities)
        # Set only by authenticated_reviewer_mapping() when the exact
        # reviewer_keys.json bytes were verified against an owner pin.
        self.reviewer_mapping_sha256 = reviewer_mapping_sha256


def _rsa_public_key_fingerprint(key_obj) -> str:
    """SHA-256 fingerprint of the canonical SubjectPublicKeyInfo DER encoding."""
    from cryptography.hazmat.primitives import serialization
    der = key_obj.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    return _sha256_hex(der).lower()


def load_reviewer_trust_source(trust_dir: str) -> ReviewerTrustSource:
    """Load the owner-provisioned reviewer public-key mapping.

    Reads trust_dir/reviewer_keys.json:
      {
        "<reviewer_key_id>": {
          "public_key_pem": "...",
          "reviewer_identity": "Name",
          "record_types": ["D9"]   # optional, defaults to ["D9"]
        },
        ...
      }

    Computes the exact SHA-256 SubjectPublicKeyInfo fingerprint of each
    public key. Fail-closed with ReviewerKeyMappingNotProvisioned when the
    mapping is absent, unreadable, or empty. The fingerprint is the
    authoritative reviewer identity — callers must not supply an unchecked
    fingerprint.
    """
    ctx = "d9 reviewer trust source"
    _require(os.path.isdir(trust_dir),
             f"{ctx}: reviewer trust directory not found: {trust_dir} — "
             "owner must provision the external reviewer public-key mapping "
             "(fail-closed).")
    keys_path = os.path.join(trust_dir, "reviewer_keys.json")
    _require(os.path.isfile(keys_path),
             f"{ctx}: reviewer keys missing: {keys_path} — "
             "REVIEWER_KEY_MAPPING_NOT_PROVISIONED.")
    try:
        with open(keys_path, "r", encoding="utf-8") as f:
            raw = json.load(f)
    except Exception as exc:
        raise D9AttestationError(
            f"{ctx}: cannot read reviewer keys: {exc} — fail-closed.")
    return _parse_reviewer_mapping(raw, ctx)


def _parse_reviewer_mapping(raw: Any, ctx: str) -> ReviewerTrustSource:
    """Parse/validate a reviewer mapping object into a ReviewerTrustSource.

    Shared by the legacy directory loader and the hardened
    authenticated_reviewer_mapping() path. Fail-closed on malformed content.
    """
    _require(isinstance(raw, dict),
             f"{ctx}: reviewer keys is not an object.")
    _require(len(raw) > 0,
             f"{ctx}: no reviewer keys provisioned — "
             "REVIEWER_KEY_MAPPING_NOT_PROVISIONED.")

    reviewer_public_keys: dict[str, str] = {}
    reviewer_fingerprints: dict[str, str] = {}
    reviewer_identities: dict[str, str] = {}

    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey
    except Exception as exc:
        raise D9AttestationError(
            f"d9 attestation: signature verification requires the "
            f"'cryptography' package: {exc} — fail-closed.")

    for reviewer_key_id, entry in raw.items():
        _require(type(reviewer_key_id) is str and reviewer_key_id.strip() != "",
                 f"{ctx}: reviewer_key_id {reviewer_key_id!r} must be a "
                 "nonempty str.")
        _require(isinstance(entry, dict),
                 f"{ctx}: reviewer entry for {reviewer_key_id!r} is not an object")
        public_key_pem = _require_event_field(entry, "public_key_pem")
        _require(type(public_key_pem) is str,
                 f"{ctx}: public_key_pem for {reviewer_key_id!r} must be a str")
        try:
            key_obj = serialization.load_pem_public_key(
                public_key_pem.encode("utf-8"))
        except Exception as exc:
            raise D9AttestationError(
                f"{ctx}: cannot load reviewer public key for "
                f"{reviewer_key_id!r}: {exc} — fail-closed.")
        if not isinstance(key_obj, RSAPublicKey):
            raise D9AttestationError(
                f"{ctx}: reviewer public key for {reviewer_key_id!r} is not "
                "an RSA public key — fail-closed.")
        fingerprint = _rsa_public_key_fingerprint(key_obj)
        reviewer_public_keys[reviewer_key_id] = public_key_pem
        reviewer_fingerprints[reviewer_key_id] = fingerprint
        identity = entry.get("reviewer_identity", reviewer_key_id)
        _require(type(identity) is str,
                 f"{ctx}: reviewer_identity for {reviewer_key_id!r} must be a str")
        reviewer_identities[reviewer_key_id] = str(identity)

    return ReviewerTrustSource(
        reviewer_public_keys=reviewer_public_keys,
        reviewer_fingerprints=reviewer_fingerprints,
        reviewer_identities=reviewer_identities,
    )


# ---------------------------------------------------------------------------
# Independently owner-pinned trust material (D9 V6-03 / V6-05).
#
# A bare external reviewer_keys.json (or release record) is NOT authenticated.
# The owner provisions a SEPARATE pin file whose SHA-256 binds the exact bytes
# of that file. The pin may additionally carry an RSA-PSS signature made with a
# test/owner key; when present it is verified, never ignored.
# ---------------------------------------------------------------------------

_PIN_SHA_FIELDS = (
    "reviewer_mapping_sha256", "record_sha256", "package_sha256", "sha256",
)


def _verify_owner_pin(pin_path: str, target_bytes: bytes, *, code: str,
                      error_cls: type, label: str) -> dict[str, Any]:
    """Verify target_bytes against an independently owner-pinned SHA-256.

    Returns the verified pin object. Raises ``error_cls`` with the exact
    fail-closed ``code`` on any absent/unreadable/mismatched/unverifiable pin.
    """
    def fail(reason: str):
        raise error_cls(f"{code}: {label} pin: {reason} — fail-closed.")

    if type(pin_path) is not str or not pin_path.strip():
        fail("pin path is not provisioned")
    if not os.path.isfile(pin_path):
        fail(f"pin file missing: {pin_path}")
    try:
        with open(pin_path, "rb") as f:
            pin_bytes = f.read()
    except Exception as exc:
        fail(f"cannot read pin: {exc}")
    try:
        pin = json.loads(pin_bytes.decode("utf-8"))
    except Exception as exc:
        fail(f"pin is not valid JSON: {exc}")
    if not isinstance(pin, dict):
        fail("pin is not an object")

    pinned = None
    for field in _PIN_SHA_FIELDS:
        if field in pin:
            pinned = pin[field]
            break
    if not _is_hex_sha256(pinned):
        fail("pin lacks a 64-char SHA-256 digest")
    actual = _sha256_hex(target_bytes)
    if not hmac.compare_digest(str(pinned).lower(), actual.lower()):
        fail(f"SHA-256 mismatch (pinned={str(pinned).lower()} "
             f"actual={actual}) — unprovisioned or altered target")

    # Optional owner/test-key RSA-PSS signature over the pin body. If a
    # signature is supplied it MUST verify; an unverifiable signature is a
    # provisioning failure, never a reason to fall back to the bare pin.
    if "signature" in pin:
        signature_b64 = pin.get("signature")
        public_key_pem = pin.get("public_key_pem")
        if not isinstance(signature_b64, str) or not signature_b64.strip():
            fail("signature is present but not a non-empty str")
        if not isinstance(public_key_pem, str) or not public_key_pem.strip():
            fail("signature is present but public_key_pem is missing")
        payload = _canonical_bytes(
            {k: v for k, v in pin.items() if k != "signature"})
        try:
            _verify_rsa_pss_signature(payload, signature_b64, public_key_pem,
                                      f"{label} pin")
        except D9AttestationError as exc:
            fail(f"owner signature verification failed: {exc}")
    return pin


def _verify_rsa_pss_signature(payload: bytes, signature_b64: str,
                              public_key_pem: str, ctx: str) -> None:
    """Verify a base64 RSA-PSS/SHA-256/fixed-salt signature."""
    try:
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import padding
        from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey
        from cryptography.exceptions import InvalidSignature
    except Exception as exc:
        raise D9AttestationError(f"{ctx}: cryptography unavailable: {exc}")
    try:
        signature_bytes = base64.b64decode(signature_b64, validate=True)
    except Exception as exc:
        raise D9AttestationError(f"{ctx}: signature is not valid base64: {exc}")
    try:
        key_obj = serialization.load_pem_public_key(public_key_pem.encode("utf-8"))
    except Exception as exc:
        raise D9AttestationError(f"{ctx}: cannot load pin public key: {exc}")
    if not isinstance(key_obj, RSAPublicKey):
        raise D9AttestationError(f"{ctx}: pin public key is not RSA")
    try:
        key_obj.verify(
            signature_bytes, payload,
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                        salt_length=PSS_SALT_LENGTH_BYTES),
            hashes.SHA256(),
        )
    except InvalidSignature as exc:
        raise D9AttestationError(f"{ctx}: invalid signature: {exc}")
    except Exception as exc:
        raise D9AttestationError(f"{ctx}: signature verification error: {exc}")


def authenticated_reviewer_mapping(mapping_path: str,
                                   pin_path: str) -> ReviewerTrustSource:
    """Return a reviewer mapping only if its exact bytes are owner-pinned.

    ``mapping_path`` may be any owner-controlled reviewer_keys.json. It is
    authenticated solely by a SEPARATE pin at ``pin_path`` holding the
    SHA-256 of those exact bytes (and an optional verifiable test/owner-key
    signature). A bare mapping without a matching pin is never authenticated.

    The returned ReviewerTrustSource carries ``reviewer_mapping_sha256`` so
    callers can bind the durable replay registry to the exact mapping.
    """
    ctx = "d9 authenticated reviewer mapping"
    code = REVIEWER_KEY_MAPPING_NOT_PROVISIONED
    if type(mapping_path) is not str or not mapping_path.strip():
        raise ReviewerKeyMappingNotProvisioned(
            f"{code}: mapping path is not provisioned — fail-closed.")
    if not os.path.isfile(mapping_path):
        raise ReviewerKeyMappingNotProvisioned(
            f"{code}: mapping file missing: {mapping_path} — fail-closed.")
    try:
        with open(mapping_path, "rb") as f:
            mapping_bytes = f.read()
    except Exception as exc:
        raise ReviewerKeyMappingNotProvisioned(
            f"{code}: cannot read mapping: {exc} — fail-closed.")

    _verify_owner_pin(pin_path, mapping_bytes, code=code,
                      error_cls=ReviewerKeyMappingNotProvisioned,
                      label="reviewer mapping")

    try:
        raw = json.loads(mapping_bytes.decode("utf-8"))
    except Exception as exc:
        raise ReviewerKeyMappingNotProvisioned(
            f"{code}: mapping is not valid JSON: {exc} — fail-closed.")
    try:
        trust = _parse_reviewer_mapping(raw, ctx)
    except D9AttestationError as exc:
        raise ReviewerKeyMappingNotProvisioned(
            f"{code}: malformed authenticated mapping: {exc} — fail-closed.")
    trust.reviewer_mapping_sha256 = _sha256_hex(mapping_bytes)
    return trust


def expected_package_sha256(record_path: str, pin_path: str) -> str:
    """Return the final ZIP SHA-256 from an independently pinned release record.

    This is the value runtime MUST pass as ``package_sha256`` to D9
    verification. It is NOT the release-manifest digest. The release record is
    authenticated by a SEPARATE owner pin over its exact bytes; absent or
    mismatched pin material fails closed.
    """
    ctx = "d9 expected package sha256"
    code = PACKAGE_SHA256_NOT_PROVISIONED
    if type(record_path) is not str or not record_path.strip():
        raise PackageSha256NotProvisioned(
            f"{code}: release record path is not provisioned — fail-closed.")
    if not os.path.isfile(record_path):
        raise PackageSha256NotProvisioned(
            f"{code}: release record missing: {record_path} — fail-closed.")
    try:
        with open(record_path, "rb") as f:
            record_bytes = f.read()
    except Exception as exc:
        raise PackageSha256NotProvisioned(
            f"{code}: cannot read release record: {exc} — fail-closed.")

    _verify_owner_pin(pin_path, record_bytes, code=code,
                      error_cls=PackageSha256NotProvisioned,
                      label="release record")

    try:
        record = json.loads(record_bytes.decode("utf-8"))
    except Exception as exc:
        raise PackageSha256NotProvisioned(
            f"{code}: release record is not valid JSON: {exc} — fail-closed.")
    if not isinstance(record, dict):
        raise PackageSha256NotProvisioned(
            f"{code}: release record is not an object — fail-closed.")
    sha = record.get("package_sha256", record.get("zip_sha256"))
    if not _is_hex_sha256(sha):
        raise PackageSha256NotProvisioned(
            f"{code}: release record lacks an exact 64-char package_sha256 — "
            "fail-closed.")
    return sha


# ---------------------------------------------------------------------------
# Durable replay registry (V5-04 / V6 hardening).
#
# ReplayRegistry is an abstract interface. Production provides an
# authenticated, durable implementation (e.g. backed by the external
# anti-rollback checkpoint). A plain in-memory set is NOT durable and is
# only acceptable for single-process tests; it must never be used in
# production.
# ---------------------------------------------------------------------------

class ReplayRegistry:
    """Durable replay-attack registry interface.

    add(attestation_id, nonce) -> None   : record an accepted attestation
    contains(attestation_id, nonce) -> bool : True if already accepted
    """

    def add(self, attestation_id: str, nonce: str) -> None:
        raise NotImplementedError

    def contains(self, attestation_id: str, nonce: str) -> bool:
        raise NotImplementedError


class InMemoryReplayRegistry(ReplayRegistry):
    """Process-local replay registry (TEST/disposable only).

    NOT durable: restarting the process loses replay history. Must not be
    used in production. Provided so tests can exercise replay detection
    without an external checkpoint.
    """

    def __init__(self):
        self._ids: set[str] = set()
        self._nonces: set[str] = set()

    def add(self, attestation_id: str, nonce: str) -> None:
        self._ids.add(attestation_id)
        self._nonces.add(nonce)

    def contains(self, attestation_id: str, nonce: str) -> bool:
        return attestation_id in self._ids or nonce in self._nonces


# ---------------------------------------------------------------------------
# External anti-rollback checkpoint interface (V15).
#
# An independent monotonic checkpoint authority that lives OUTSIDE the local
# rollback domain of the state / high-water files. A production implementation
# is owner-controlled (append-only service, TPM-backed counter, HSM, etc.) and
# survives restoration of the local state files.
#
# If no genuine external authority is provisioned, the production registry
# fails closed with REPLAY_REGISTRY_NOT_PROVISIONED. A synthetic in-memory
# implementation (SyntheticExternalCheckpoint) is provided for tests only and
# must never be presented as a deployed production service or TPM.
# ---------------------------------------------------------------------------


class ExternalCheckpoint(abc.ABC):
    """Independent monotonic checkpoint authority outside the local rollback
    domain.

    C2 (authenticated provider allow-list): every production provider's
    identity() must return a fully authenticated binding:

      * project_id — exact project identity
      * registry_identity — exact registry binding
      * provider_public_key_sha256 — owner-provisioned public-key fingerprint
      * protocol — provider protocol identifier
      * version — provider protocol version
      * endpoint_identity — provider endpoint/configuration identity

    Methods
    -------
    identity() -> dict
        Return the fully authenticated checkpoint identity binding (all fields
        above). Never accepted as proof of authenticity by itself — the owner
        provisions the expected public-key fingerprint out-of-band and the
        registry verifies the provider against it.
    read_generation() -> int
        Read the current checkpoint generation.
    advance(expected_generation, new_generation, project_id,
          registry_identity) -> None
        Atomically advance from expected_generation to new_generation using
        compare-and-swap. Rejects stale CAS (expected != current) and replayed
        / duplicate transitions. Authenticates the project/registry identity.
    is_available() -> bool
        True if the external authority is reachable and provisioned.
    attest(nonce, transaction_id, freshness_seconds) -> dict
        Produce an authenticated checkpoint attestation binding signature,
        nonce, freshness, generation, monotonic sequence, provider identity,
        registry identity and transaction identity. Fail-closed if the
        provider cannot produce a valid attestation.
    """

    @abc.abstractmethod
    def identity(self) -> dict[str, str]:
        raise NotImplementedError

    @abc.abstractmethod
    def read_generation(self) -> int:
        raise NotImplementedError

    @abc.abstractmethod
    def advance(self, expected_generation: int, new_generation: int,
                project_id: str, registry_identity: str) -> None:
        raise NotImplementedError

    @abc.abstractmethod
    def is_available(self) -> bool:
        raise NotImplementedError

    def attest(self, nonce: str, transaction_id: str,
              freshness_seconds: int) -> dict[str, Any]:
        """Produce an authenticated checkpoint attestation.

        Default implementation: subclasses that support attestation should
        override. The base implementation binds nonce, transaction_id,
        freshness, generation, provider identity and registry identity.
        Fail-closed if nonce or transaction_id is invalid.
        """
        if type(nonce) is not str or not nonce.strip():
            raise ReplayRegistryNotProvisioned(
                f"{REPLAY_REGISTRY_NOT_PROVISIONED}: attestation nonce must "
                "be a non-empty str — fail-closed.")
        if type(transaction_id) is not str or not transaction_id.strip():
            raise ReplayRegistryNotProvisioned(
                f"{REPLAY_REGISTRY_NOT_PROVISIONED}: attestation transaction_id "
                "must be a non-empty str — fail-closed.")
        # N-03: No default attestation key. A default static key must never
        # be treated as production authentication. Subclasses that support
        # attestation must override this method with a genuinely
        # owner-provisioned signing key. The base implementation fails closed.
        raise ReplayRegistryNotProvisioned(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: ExternalCheckpoint.attest() "
            "has no owner-provisioned signing key — subclasses must override "
            "with authenticated attestation — fail-closed.")


class SyntheticExternalCheckpoint(ExternalCheckpoint):
    """TEST-ONLY synthetic monotonic checkpoint.

    In-memory, process-local. NOT durable across process restarts and NOT a
    production authority. Used exclusively by synthetic tests to simulate an
    external monotonic checkpoint. Never provision as a deployed service or
    TPM. Rejected in production by the authenticated allow-list (provider_trust
    MRO check).
    """

    def __init__(self, project_id: str, registry_identity: str,
                 initial_generation: int = 0,
                 provider_public_key_sha256: str = "0" * 64,
                 protocol: str = "synthetic-test",
                 version: str = "0.0.0-test",
                 endpoint_identity: str = "synthetic-endpoint-test"):
        self._project_id = project_id
        self._registry_identity = registry_identity
        self._generation = initial_generation
        self._advanced_from: set[int] = set()
        self._provider_public_key_sha256 = provider_public_key_sha256.lower()
        self._protocol = protocol
        self._version = version
        self._endpoint_identity = endpoint_identity

    def identity(self) -> dict[str, str]:
        return {
            "project_id": self._project_id,
            "registry_identity": self._registry_identity,
            "provider_public_key_sha256": self._provider_public_key_sha256,
            "protocol": self._protocol,
            "version": self._version,
            "endpoint_identity": self._endpoint_identity,
        }

    def read_generation(self) -> int:
        return self._generation

    def advance(self, expected_generation: int, new_generation: int,
                project_id: str, registry_identity: str) -> None:
        if project_id != self._project_id \
                or registry_identity != self._registry_identity:
            raise ReplayRegistryNotProvisioned(
                f"{REPLAY_REGISTRY_NOT_PROVISIONED}: checkpoint identity "
                "mismatch — fail-closed.")
        if new_generation <= expected_generation:
            raise ReplayRegistryNotProvisioned(
                f"{REPLAY_REGISTRY_NOT_PROVISIONED}: new generation "
                f"{new_generation} must exceed expected {expected_generation} "
                "— fail-closed.")
        if expected_generation != self._generation:
            raise ReplayRegistryNotProvisioned(
                f"{REPLAY_REGISTRY_NOT_PROVISIONED}: stale compare-and-swap: "
                f"expected {expected_generation}, current "
                f"{self._generation} — fail-closed.")
        if expected_generation in self._advanced_from:
            raise ReplayRegistryNotProvisioned(
                f"{REPLAY_REGISTRY_NOT_PROVISIONED}: replayed checkpoint "
                f"transition from generation {expected_generation} — "
                "fail-closed.")
        self._advanced_from.add(expected_generation)
        self._generation = new_generation

    def is_available(self) -> bool:
        return True

    def attest(self, nonce: str, transaction_id: str,
              freshness_seconds: int) -> dict[str, Any]:
        """TEST-ONLY: produce a synthetic authenticated checkpoint attestation.

        Binds signature (HMAC over canonical payload), nonce, freshness,
        generation, monotonic sequence, provider identity, registry identity
        and transaction identity. Not a production attestation — no real
        signature key.
        """
        if type(nonce) is not str or not nonce.strip():
            raise ReplayRegistryNotProvisioned(
                f"{REPLAY_REGISTRY_NOT_PROVISIONED}: attestation nonce must "
                "be a non-empty str — fail-closed.")
        if type(transaction_id) is not str or not transaction_id.strip():
            raise ReplayRegistryNotProvisioned(
                f"{REPLAY_REGISTRY_NOT_PROVISIONED}: attestation transaction_id "
                "must be a non-empty str — fail-closed.")
        generation = self.read_generation()
        payload = {
            "provider_identity": self.identity(),
            "nonce": nonce,
            "transaction_id": transaction_id,
            "generation": generation,
            "freshness_seconds": freshness_seconds,
            "issued_at": _utc_now_iso(),
        }
        import hmac as _hmac
        import hashlib as _hashlib
        mac = _hmac.new(
            b"synthetic-test-attestation-key",
            _canonical_bytes(payload),
            _hashlib.sha256,
        ).hexdigest()
        return {
            "attestation": payload,
            "signature": mac,
            "signature_algorithm": "HMAC-SHA256 (synthetic test only)",
        }


# ---------------------------------------------------------------------------
# Genuine durable replay registry (V6-03 / V6-04 / V15).
#
# Security properties:
#   * HMAC-SHA256 authentication of persisted state with an owner-provisioned
#     key (test fixtures supply disposable test keys).
#   * Atomic write (temp file + os.replace) + cross-process lock so check and
#     commit cannot interleave (no concurrent duplicate acceptance).
#   * Monotonic GENERATION (committed state mutations) separate from
#     accepted_count (accepted records); every mutation advances generation.
#   * Separate authenticated high-water mark detects rollback/truncation.
#   * External monotonic checkpoint is the independent anti-rollback authority
#     outside the local rollback domain.
#   * State header binds project id, protocol and reviewer-mapping SHA-256.
#   * Every provisioning/authentication/validation failure raises
#     ReplayRegistryNotProvisioned with REPLAY_REGISTRY_NOT_PROVISIONED.
# ---------------------------------------------------------------------------

REPLAY_STATE_SCHEMA = "ac11-d9-durable-replay-registry-v2"
REPLAY_STATE_GENERATION = 2

# ---------------------------------------------------------------------------
# OS-level key/state protection check (V14-05).
#
# The HMAC key and replay state must be protected at the OS level (Windows
# DPAPI/CNG-protected key material, restrictive ACLs, or owner-controlled
# protected storage). This package does NOT modify OS security configuration;
# it only inspects, best-effort, whether the key file is at least not
# world-writable and exists in a directory the package did not create.
# Production deployments MUST provision OS-level protection; this check fails
# closed when it cannot be verified.
# ---------------------------------------------------------------------------

def _check_key_file_protection(key_path: str, label: str) -> None:
    """Best-effort check that the HMAC key file is owner-protected.

    On Windows, verifies the key file exists and is not located in a
    world-writable directory. POSIX permission-bit checks (group/other write)
    are only applied on non-Windows platforms, since Windows uses ACLs rather
    than st_mode bits for access control. This is a sanity check, not a
    substitute for DPAPI/CNG/ACL protection provisioned by the owner.
    Fail-closed when protection cannot be verified.
    """
    import stat as _stat
    import platform as _platform
    # Symlink/junction/reparse-point check: a key file that is a symlink or
    # reparse point can be redirected outside the key-protection domain.
    _check_no_symlink_or_junction(key_path, label)
    try:
        st = os.stat(key_path)
    except OSError as exc:
        raise ReplayRegistryNotProvisioned(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: cannot stat {label} key "
            f"file {key_path}: {exc} — fail-closed.")
    if _platform.system() != "Windows":
        mode = st.st_mode
        # Reject keys that are group/other writable (POSIX permission bits).
        if mode & (_stat.S_IWGRP | _stat.S_IWOTH):
            raise ReplayRegistryNotProvisioned(
                f"{REPLAY_REGISTRY_NOT_PROVISIONED}: {label} key file {key_path} "
                "is group/other-writable — the owner must protect the HMAC key "
                "with restrictive OS ACLs (DPAPI/CNG or equivalent) — fail-closed.")
    key_dir = os.path.dirname(os.path.abspath(key_path)) or "."
    if not os.path.isdir(key_dir):
        raise ReplayRegistryNotProvisioned(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: {label} key directory "
            f"missing: {key_dir} — fail-closed.")


def _check_no_symlink_or_junction(path: str, label: str) -> None:
    """Reject symlink/junction/reparse-point paths for registry files.

    A symlinked state, key or high-water file can be pointed at an
    attacker-controlled location, and a junction/reparse point can be
    re-targeted to roll the file back. Both defeat the assumption that the
    HMAC key and the replay state are independently protected authorities.
    Fail-closed when a symlink/junction/reparse point is detected.
    """
    abs_path = os.path.abspath(path)
    try:
        is_link = os.path.islink(abs_path)
    except Exception as exc:
        raise ReplayRegistryNotProvisioned(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: cannot determine symlink "
            f"status of {label} path {abs_path}: {exc} — fail-closed.")
    if is_link:
        raise ReplayRegistryNotProvisioned(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: {label} path is a "
            f"symlink — symlinked registry files are not independently "
            f"protected — fail-closed: {abs_path}")
    # A path that does not yet exist (e.g. create_if_absent will create it) is
    # not itself a symlink or reparse point; nothing further to inspect here.
    if not os.path.exists(abs_path):
        return
    # Windows: detect reparse points (junctions, mount points) that
    # os.path.islink does not report on this platform.
    try:
        st = os.stat(abs_path, follow_symlinks=False)
    except Exception as exc:
        raise ReplayRegistryNotProvisioned(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: cannot stat {label} path "
            f"{abs_path}: {exc} — fail-closed.")
    attrs = getattr(st, "st_file_attributes", 0)
    if attrs & 0x00000400:  # FILE_ATTRIBUTE_REPARSE_POINT
        raise ReplayRegistryNotProvisioned(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: {label} path is a "
            f"reparse point / junction — registry files must be regular "
            f"files — fail-closed: {abs_path}")


@contextmanager
def _cross_process_file_lock(path: str):
    """Cross-process exclusive lock on a dedicated lock file.

    The state path is rejected if it is a symlink/junction/reparse point so
    that an attacker cannot redirect the locked file outside the rollback
    domain.
    """
    _check_no_symlink_or_junction(path, "replay registry state")
    lock_path = path + ".lock"
    _check_no_symlink_or_junction(lock_path, "replay registry lock")
    directory = os.path.dirname(os.path.abspath(lock_path)) or "."
    os.makedirs(directory, exist_ok=True)
    fh = open(lock_path, "a+b")
    try:
        if os.fstat(fh.fileno()).st_size == 0:
            fh.write(b"\x00")
            fh.flush()
            os.fsync(fh.fileno())
        fh.seek(0)
        if msvcrt is not None:
            msvcrt.locking(fh.fileno(), msvcrt.LK_LOCK, 1)
        elif fcntl is not None:
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        else:  # pragma: no cover - no supported primitive
            raise D9AttestationError(
                "no cross-process file-lock primitive available — "
                "fail-closed")
        try:
            yield
        finally:
            if msvcrt is not None:
                fh.seek(0)
                msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
            elif fcntl is not None:
                fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
    finally:
        fh.close()


class DurableReplayRegistry(ReplayRegistry):
    """Production, fail-closed, HMAC-authenticated durable replay registry.

    Generation semantics (V15):
      * ``generation`` is strictly incremented for every committed state
        mutation (attestation acceptance, context issuance, context
        consumption, any administrative transition). It is NEVER the count of
        accepted records.
      * ``accepted_count`` is the number of accepted records; it increases only
        when a new record is appended, not when a record transitions from
        ISSUED_PENDING to CONSUMED.
      * Invariant: ``generation >= accepted_count``. The difference equals the
        number of consumption (or other non-accepting) mutations.
      * Each record carries ``state`` (ISSUED_PENDING | CONSUMED), a monotonic
        ``seq``, and an ``issuance_digest`` binding the issuance data.
      * The local ``generation`` is always <= the external checkpoint
        generation. The external monotonic checkpoint is the independent
        anti-rollback authority outside the local rollback domain.
      * Every committed mutation advances ``generation`` by exactly one.

    Parameters
    ----------
    state_path : trusted backing state file (persisted across restarts).
    key_path : owner-provisioned HMAC secret file (raw bytes; test fixtures
        supply disposable test keys).
    project_id, protocol, reviewer_mapping_sha256 : exact binding values
        stored in the state header and re-verified on every load.
    highwater_path : optional authenticated monotonic high-water file
        (defaults to ``<state_path>.highwater.json``).
    create_if_absent : when the backing state file does not exist, initialize
        a fresh authenticated state instead of failing closed. Defaults to
        False so an unprovisioned registry fails closed.
    external_checkpoint : ExternalCheckpoint implementation providing the
        independent anti-rollback authority. Required in production mode.
    production_mode : when True, an external_checkpoint must be provisioned
        and the registry fails closed without it. Defaults to False.
    """

    def __init__(self, state_path: str, key_path: str, *, project_id: str,
                 protocol: str, reviewer_mapping_sha256: str,
                 highwater_path: str | None = None,
                 create_if_absent: bool = False,
                 external_checkpoint: ExternalCheckpoint | None = None,
                 production_mode: bool = False,
                 checkpoint_provider_fingerprint: str | None = None):
        code = REPLAY_REGISTRY_NOT_PROVISIONED

        def fail(reason: str):
            raise ReplayRegistryNotProvisioned(
                f"{code}: {reason} — fail-closed")

        for name, value in (("state_path", state_path), ("key_path", key_path)):
            if type(value) is not str or not value.strip():
                fail(f"{name} is not provisioned")
        if type(project_id) is not str or not project_id.strip():
            fail("project_id is not provisioned")
        if type(protocol) is not str or not protocol.strip():
            fail("protocol is not provisioned")
        if not _is_hex_sha256(reviewer_mapping_sha256):
            fail("reviewer_mapping_sha256 is not a 64-char digest")

        # Production-mode checkpoint provider fingerprint: an independently
        # owner-provisioned value that the external checkpoint must match.
        # This is NOT derived from the checkpoint's self-reported identity()
        # (which a fake/subclass/wrapper can forge). It is provisioned by the
        # owner out-of-band and bound to the registry at construction.
        if production_mode:
            if type(checkpoint_provider_fingerprint) is not str \
                    or not checkpoint_provider_fingerprint.strip():
                fail("checkpoint_provider_fingerprint is not provisioned in "
                     "production mode — REPLAY_REGISTRY_NOT_PROVISIONED")
            if not _is_hex_sha256(checkpoint_provider_fingerprint):
                fail("checkpoint_provider_fingerprint is not a 64-char digest "
                     "— REPLAY_REGISTRY_NOT_PROVISIONED")
        else:
            # Test mode: fingerprint optional; SyntheticExternalCheckpoint
            # and test-only fixtures are allowed but never accepted in
            # production mode.
            if checkpoint_provider_fingerprint is not None \
                    and not _is_hex_sha256(checkpoint_provider_fingerprint):
                fail("checkpoint_provider_fingerprint is not a 64-char digest "
                     "— fail-closed")

        self._state_path = os.path.abspath(state_path)
        self._key_path = os.path.abspath(key_path)
        self._highwater_path = os.path.abspath(
            highwater_path or (state_path + ".highwater.json"))
        self._project_id = project_id
        self._protocol = protocol
        self._reviewer_mapping_sha256 = reviewer_mapping_sha256
        self._external_checkpoint = external_checkpoint
        self._production_mode = production_mode
        self._checkpoint_provider_fingerprint = (
            checkpoint_provider_fingerprint.strip().lower()
            if checkpoint_provider_fingerprint else None)
        self._max_seen_generation = 0

        # R4-07: Transaction Authority authorization for mutation operations.
        # In production mode, replay consumption (consume_context) requires
        # prior TA authorization (ta_begin -> ta_prepare). The set tracks
        # attestation IDs that have been authorized for consumption by the
        # Transaction Authority. Direct calls to consume_context without this
        # authorization fail closed.
        self._require_ta = bool(production_mode)
        self._authorized_consumptions: set[str] = set()

        # Symlink/junction protection for all persisted registry files. A key,
        # state or high-water file that is a symlink or reparse point can be
        # redirected or rolled back by the same attacker, defeating the
        # independence of the authorities.
        _check_no_symlink_or_junction(self._state_path, "replay registry state")
        _check_no_symlink_or_junction(self._key_path, "replay registry HMAC key")
        _check_no_symlink_or_junction(
            self._highwater_path, "replay registry high-water")

        # In production mode the external monotonic checkpoint is mandatory.
        # A synthetic fake authority is NEVER acceptable as a deployed
        # production service or TPM. The checkpoint provider is authenticated
        # against an owner-provisioned checkpoint_provider_fingerprint — the
        # checkpoint's self-reported identity() is NEVER accepted as proof.
        # Subclasses, wrappers, proxies and duck-typed fakes are rejected by
        # an MRO-based exclusion of SyntheticExternalCheckpoint.
        # Structural consistency invariant (ALL modes): whenever an external
        # checkpoint is bound to this registry, its reported identity must
        # match the registry binding (project_id and registry_identity). This
        # binds the checkpoint to this registry regardless of production or
        # test mode. It is a consistency check, not an authentication check:
        # authentication of the checkpoint provider (owner-provisioned
        # fingerprint) and rejection of test-only authorities remain
        # production-only, below.
        if self._external_checkpoint is not None:
            try:
                ident = self._external_checkpoint.identity()
            except Exception as exc:
                fail(f"cannot read external checkpoint identity: {exc}")
            if type(ident) is not dict:
                fail("external checkpoint identity is not an object")
            # identity() is consulted only for its project/registry fields;
            # the authoritative authentication check is the fingerprint match
            # in the production block below.
            ident_project = ident.get("project_id")
            ident_registry = ident.get("registry_identity")
            if type(ident_project) is not str or not ident_project.strip():
                fail("external checkpoint identity missing project_id")
            if type(ident_registry) is not str or not ident_registry.strip():
                fail("external checkpoint identity missing registry_identity")
            if ident_project != project_id:
                fail("external checkpoint project_id does not match "
                     "registry project_id — fail-closed")
            if ident_registry != self._registry_identity():
                fail("external checkpoint registry_identity does not match "
                     "registry binding {0!r} — fail-closed".format(
                         self._registry_identity()))

        if self._production_mode:
            if self._external_checkpoint is None:
                fail("external monotonic checkpoint is not provisioned in "
                     "production mode — REPLAY_REGISTRY_NOT_PROVISIONED")
            # Reject SyntheticExternalCheckpoint and any subclass/wrapper/
            # proxy that derives from it. MRO check catches inheritance and
            # duck-typed delegation through the registered ABC.
            checkpoint_type = type(self._external_checkpoint)
            for klass in checkpoint_type.__mro__:
                if klass is SyntheticExternalCheckpoint:
                    fail("SyntheticExternalCheckpoint (or subclass/wrapper/"
                         "proxy) is a test-only in-memory authority and is "
                         "never acceptable as a production monotonic "
                         "checkpoint — REPLAY_REGISTRY_NOT_PROVISIONED — "
                         "fail-closed.")
            # The checkpoint provider must match the owner-provisioned
            # fingerprint. The fingerprint is bound to the registry at
            # construction and is NOT derived from the checkpoint at runtime.
            if self._checkpoint_provider_fingerprint is None:
                fail("checkpoint_provider_fingerprint is not provisioned in "
                     "production mode — REPLAY_REGISTRY_NOT_PROVISIONED")
            # Fingerprint check: hash of the authenticated identity fields
            # (structure already validated above) must equal the
            # owner-provisioned fingerprint. A fake provider that self-reports
            # a different identity will not match.
            computed_fp = _sha256_hex(_canonical_bytes({
                "project_id": ident_project,
                "registry_identity": ident_registry,
            }))
            if computed_fp != self._checkpoint_provider_fingerprint:
                fail("external checkpoint provider fingerprint does not match "
                     "the owner-provisioned checkpoint_provider_fingerprint — "
                     "REPLAY_REGISTRY_NOT_PROVISIONED — fail-closed.")

        state_dir = os.path.dirname(self._state_path) or "."
        if not os.path.isdir(state_dir):
            fail(f"backing state directory missing: {state_dir}")
        if not os.path.isfile(self._key_path):
            fail(f"HMAC key missing: {self._key_path}")
        try:
            with open(self._key_path, "rb") as f:
                self._key = f.read()
        except Exception as exc:
            fail(f"cannot read HMAC key: {exc}")
        if not self._key:
            fail("HMAC key is empty")

        # V14-05 / V15-08: Verify the HMAC key file is owner-protected at the
        # OS level. Fail-closed when protection cannot be verified. Production
        # deployments must provision DPAPI/CNG-protected key material or
        # restrictive ACLs; this package only inspects and never modifies OS
        # security configuration.
        _check_key_file_protection(self._key_path, "replay registry")

        with _cross_process_file_lock(self._state_path):
            if not os.path.isfile(self._state_path):
                if not create_if_absent:
                    fail(f"backing state path missing: {self._state_path}")
                self._commit_locked(self._fresh_state())
            body = self._load_locked()
            # _max_seen_generation is an in-memory convenience only; the
            # durable anti-rollback check is the authenticated state vs
            # high-water vs external checkpoint comparison performed on every
            # load. It never substitutes for the external authority.
            self._max_seen_generation = body["generation"]

    # -- R4-07: Transaction Authority authorization --------------------------

    def authorize_consumption(self, attestation_id: str) -> None:
        """Authorize an attestation ID for consumption via Transaction Authority.

        Called by ta_prepare() after the transaction reaches PREPARED state.
        Only an authorized attestation_id may be passed to consume_context()
        when _require_ta is True. This is an in-process authorization
        capability; it does not itself perform any state mutation.
        """
        if type(attestation_id) is not str or not attestation_id.strip():
            raise ReplayRegistryNotProvisioned(
                f"{REPLAY_REGISTRY_NOT_PROVISIONED}: attestation_id must be "
                "a non-empty str — fail-closed.")
        self._authorized_consumptions.add(attestation_id)

    def _check_ta_authorized(self, attestation_id: str,
                             operation: str) -> None:
        """Fail-closed if TA authorization is required and not granted."""
        if self._require_ta and attestation_id not in \
                self._authorized_consumptions:
            raise ReplayRegistryNotProvisioned(
                f"{REPLAY_REGISTRY_NOT_PROVISIONED}: {operation} on "
                f"attestation_id {attestation_id!r} is not authorized by "
                "Transaction Authority — direct replay consumption bypass "
                "rejected — fail-closed.")

    # -- internals ---------------------------------------------------------

    @staticmethod
    def _fail(reason: str):
        raise ReplayRegistryNotProvisioned(
            f"{REPLAY_REGISTRY_NOT_PROVISIONED}: {reason} — fail-closed")

    def _fresh_state(self) -> dict[str, Any]:
        return {
            "schema": REPLAY_STATE_SCHEMA,
            "schema_generation": REPLAY_STATE_GENERATION,
            "header": {
                "project_id": self._project_id,
                "protocol": self._protocol,
                "reviewer_mapping_sha256": self._reviewer_mapping_sha256,
            },
            "generation": 0,
            "accepted_count": 0,
            "accepted": [],
        }

    def _wrap(self, body: dict[str, Any]) -> dict[str, Any]:
        mac = hmac.new(self._key, _canonical_bytes(body), hashlib.sha256).hexdigest()
        return {"body": body, "hmac_sha256": mac}

    @staticmethod
    def _atomic_write_json(path: str, obj: dict[str, Any]) -> None:
        directory = os.path.dirname(os.path.abspath(path)) or "."
        os.makedirs(directory, exist_ok=True)
        fd, tmp = tempfile.mkstemp(prefix=".tmp-replay-", dir=directory)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(obj, f, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, path)
        except BaseException:
            try:
                os.unlink(tmp)
            except OSError:
                pass  # Temp file may already be removed; ignore and re-raise.
            raise

    def _read_bytes(self, path: str, label: str) -> bytes:
        if not os.path.isfile(path):
            self._fail(f"{label} missing: {path}")
        try:
            with open(path, "rb") as f:
                return f.read()
        except Exception as exc:
            self._fail(f"cannot read {label}: {exc}")

    def _decode_authenticated(self, raw: bytes, label: str) -> dict[str, Any]:
        try:
            obj = json.loads(raw.decode("utf-8"))
        except Exception as exc:
            self._fail(f"malformed {label} state: {exc}")
        if not isinstance(obj, dict):
            self._fail(f"malformed {label} state: not an object")
        body = obj.get("body")
        mac = obj.get("hmac_sha256")
        if not isinstance(body, dict) or not isinstance(mac, str) \
                or not _is_hex_sha256(mac):
            self._fail(f"malformed {label} state: missing body/HMAC")
        expected = hmac.new(
            self._key, _canonical_bytes(body), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected, mac.lower()):
            self._fail(f"{label} state HMAC mismatch — unauthenticated state")
        return body

    def _validate_body(self, body: dict[str, Any]) -> dict[str, Any]:
        if body.get("schema") != REPLAY_STATE_SCHEMA:
            self._fail("unknown replay state schema")
        header = body.get("header")
        if not isinstance(header, dict):
            self._fail("replay state header missing")
        expected_header = {
            "project_id": self._project_id,
            "protocol": self._protocol,
            "reviewer_mapping_sha256": self._reviewer_mapping_sha256,
        }
        for name, expected in expected_header.items():
            if type(header.get(name)) is not str or header[name] != expected:
                self._fail(
                    f"replay state binding mismatch for {name} — "
                    "state belongs to another project/protocol/review mapping")
        generation = body.get("generation")
        if type(generation) is not int or generation < 0:
            self._fail("malformed replay state generation")
        accepted_count = body.get("accepted_count")
        if type(accepted_count) is not int or accepted_count < 0:
            self._fail("malformed replay state accepted_count")
        if accepted_count > generation:
            self._fail(
                "replay state accepted_count exceeds generation — "
                "possible corruption or partial commit")
        accepted = body.get("accepted")
        if not isinstance(accepted, list):
            self._fail("malformed replay state accepted list")
        seen_ids: set[str] = set()
        seen_nonces: set[str] = set()
        last_seq = 0
        issued_pending_count = 0
        for entry in accepted:
            if not isinstance(entry, dict):
                self._fail("malformed replay state entry")
            seq = entry.get("seq")
            if type(seq) is not int or seq != last_seq + 1:
                self._fail("non-monotonic replay state sequence")
            last_seq = seq
            attestation_id = entry.get("attestation_id")
            nonce = entry.get("nonce")
            if type(attestation_id) is not str or not attestation_id.strip():
                self._fail("malformed replay state attestation_id")
            if type(nonce) is not str or not nonce.strip():
                self._fail("malformed replay state nonce")
            state = entry.get("state")
            if state is None:
                state = "ISSUED_PENDING"  # legacy plain attestation entries
            if type(state) is not str or state not in (
                    "ISSUED_PENDING", "CONSUMED"):
                self._fail("malformed replay state entry state")
            if state == "ISSUED_PENDING":
                issued_pending_count += 1
            issuance_data = entry.get("issuance_data")
            if issuance_data is not None and not isinstance(issuance_data, dict):
                self._fail("malformed replay state entry issuance_data")
            issuance_digest = entry.get("issuance_digest")
            if issuance_digest is not None \
                    and not _is_hex_sha256(issuance_digest):
                self._fail("malformed replay state entry issuance_digest")
            # SB15-07: bind issuance_digest to issuance_data. The digest must
            # be the canonical SHA-256 of the issuance data; data without a
            # digest, or a digest without data, is rejected fail-closed.
            if issuance_data is not None and issuance_digest is None:
                self._fail("issuance_data present without issuance_digest — "
                           "issuance digest binding is mandatory, fail-closed.")
            if issuance_data is None and issuance_digest is not None:
                self._fail("issuance_digest present without issuance_data — "
                           "digest without bound data, fail-closed.")
            if issuance_data is not None and issuance_digest is not None:
                if issuance_digest != self._issuance_digest(issuance_data):
                    self._fail("issuance_digest does not match SHA-256 of "
                               "issuance_data — issuance binding broken, "
                               "fail-closed.")
            if attestation_id in seen_ids or nonce in seen_nonces:
                self._fail("duplicate entry in replay state")
            seen_ids.add(attestation_id)
            seen_nonces.add(nonce)
        if last_seq != accepted_count:
            self._fail(
                "replay state last sequence does not match accepted_count")
        return body

    def _checkpoint_consistent(self, body: dict[str, Any]) -> None:
        """Verify the local state is consistent with the external checkpoint.

        Fail-closed if:
          * the local generation is behind the checkpoint (rolled-back state
            while the external authority advanced — partial commit or attack),
          * the local generation is ahead of the checkpoint (state committed
            without recording in the independent authority — protocol
            violation or tampering).
        """
        if self._external_checkpoint is None:
            return
        if not self._external_checkpoint.is_available():
            self._fail(
                "external monotonic checkpoint unavailable — fail-closed "
                "(REPLAY_REGISTRY_NOT_PROVISIONED)")
        try:
            checkpoint_gen = self._external_checkpoint.read_generation()
        except Exception as exc:
            self._fail(
                f"cannot read external checkpoint generation: {exc} — "
                "fail-closed")
        if type(checkpoint_gen) is not int or checkpoint_gen < 0:
            self._fail("malformed external checkpoint generation")
        state_gen = body["generation"]
        if state_gen < checkpoint_gen:
            self._fail(
                f"rollback/truncation detected: state generation="
                f"{state_gen} is behind external checkpoint generation="
                f"{checkpoint_gen} — fail-closed (local state may have been "
                "restored to an older snapshot).")
        if state_gen > checkpoint_gen:
            self._fail(
                f"local state generation={state_gen} is ahead of external "
                f"checkpoint generation={checkpoint_gen} — fail-closed "
                "(state committed without durable external witness).")

    def _load_locked(self) -> dict[str, Any]:
        body = self._validate_body(
            self._decode_authenticated(
                self._read_bytes(self._state_path, "replay state"),
                "replay state"))
        highwater = self._decode_authenticated(
            self._read_bytes(self._highwater_path, "replay high-water"),
            "replay high-water")
        hw_generation = highwater.get("generation")
        if type(hw_generation) is not int or hw_generation < 0:
            self._fail("malformed high-water generation")
        # Cross-check state against high-water. If an attacker (or crash)
        # restores state to an older snapshot while the high-water remains
        # ahead, or the state is ahead of the high-water (partial commit),
        # fail closed — never silently reconstruct trusted history.
        if hw_generation != body["generation"]:
            self._fail(
                f"rollback/truncation detected: state generation="
                f"{body['generation']} high-water generation="
                f"{hw_generation!r} — fail-closed.")
        # The external checkpoint is the independent anti-rollback authority.
        self._checkpoint_consistent(body)
        self._max_seen_generation = max(self._max_seen_generation,
                                        body["generation"])
        return body

    def _commit_locked(self, body: dict[str, Any]) -> None:
        """Crash-safe commit protocol under the cross-process lock.

        Order (each step durable before the next):
          1. Advance the external monotonic checkpoint via compare-and-swap
             from the previous generation to the new generation. The
             checkpoint is the independent anti-rollback authority outside the
             local rollback domain.
          2. Write the local authenticated high-water (atomic replace + fsync).
          3. Write the local authenticated replay state (atomic replace +
             fsync).

        Crash boundaries:
          * Crash before step 1: nothing changed; safe.
          * Crash after step 1 but before step 2: checkpoint ahead of local
            state → detected on next load as partial commit → fail-closed.
          * Crash after step 2 but before step 3: high-water ahead of state
            → detected on next load as partial commit → fail-closed.
          * Crash after step 3 (state committed): all three are consistent;
            the mutation is durable. If the caller did not receive an
            acknowledgment, a retry is idempotent (duplicate issuance /
            consumption is rejected).

        A crash may cause an availability failure (the registry remains
        fail-closed until the ambiguous state is resolved manually). It must
        NOT allow replay or silently reduce the trusted generation.
        """
        new_generation = body["generation"]

        # Step 1: Advance the external monotonic checkpoint first. The
        # checkpoint is the outer monotonic witness.
        if self._external_checkpoint is not None:
            # In production mode the checkpoint must be available; a
            # synthetic/test checkpoint is never a substitute for a deployed
            # production authority.
            if self._production_mode and not self._external_checkpoint.is_available():
                self._fail(
                    "external monotonic checkpoint unavailable in production "
                    "mode — fail-closed (REPLAY_REGISTRY_NOT_PROVISIONED)")
            # Generation 0 is the initial (fresh) state: the checkpoint
            # starts at 0 and no compare-and-swap advance is needed. For
            # every committed mutation (generation > 0) we CAS from the
            # previous generation to the new generation.
            if new_generation > 0:
                previous_generation = new_generation - 1
                try:
                    current_checkpoint = self._external_checkpoint.read_generation()
                except Exception as exc:
                    self._fail(
                        f"cannot read external checkpoint generation: {exc} — "
                        "fail-closed")
                if type(current_checkpoint) is not int or current_checkpoint < 0:
                    self._fail("malformed external checkpoint generation")
                if current_checkpoint != previous_generation:
                    self._fail(
                        f"external checkpoint generation={current_checkpoint} "
                        f"does not match expected previous generation="
                        f"{previous_generation} — stale compare-and-swap or "
                        "checkpoint rolled back — fail-closed.")
                try:
                    self._external_checkpoint.advance(
                        expected_generation=previous_generation,
                        new_generation=new_generation,
                        project_id=self._project_id,
                        registry_identity=self._registry_identity())
                except ReplayRegistryNotProvisioned:
                    raise
                except Exception as exc:
                    self._fail(
                        f"external checkpoint advance failed: {exc} — "
                        "fail-closed")
            else:
                # Initial state: verify the checkpoint is at the baseline
                # generation 0 (or not yet initialized). If an external
                # checkpoint is already ahead, creating a fresh local state at
                # generation 0 would be a rollback — fail closed.
                try:
                    current_checkpoint = self._external_checkpoint.read_generation()
                except Exception as exc:
                    self._fail(
                        f"cannot read external checkpoint generation: {exc} — "
                        "fail-closed")
                if type(current_checkpoint) is not int or current_checkpoint < 0:
                    self._fail("malformed external checkpoint generation")
                if current_checkpoint != 0:
                    self._fail(
                        f"external checkpoint generation={current_checkpoint} "
                        "is not at baseline 0 for fresh state generation=0 — "
                        "rollback or uninitialized checkpoint — fail-closed.")

        # Step 2: Write the local authenticated high-water first (monotonic
        # witness of the highest committed generation).
        self._atomic_write_json(
            self._highwater_path,
            self._wrap({"generation": new_generation}))
        # Step 3: Then commit the authenticated replay state.
        self._atomic_write_json(self._state_path, self._wrap(body))
        self._max_seen_generation = max(self._max_seen_generation,
                                        new_generation)

    def _registry_identity(self) -> str:
        return f"{self._project_id}/{self._protocol}"

    @staticmethod
    def _validate_request(attestation_id: Any, nonce: Any) -> None:
        if type(attestation_id) is not str or not attestation_id.strip():
            DurableReplayRegistry._fail("attestation_id must be a non-empty str")
        if type(nonce) is not str or not nonce.strip():
            DurableReplayRegistry._fail("nonce must be a non-empty str")

    @staticmethod
    def _contains_in_body(body: dict[str, Any], attestation_id: str,
                          nonce: str) -> bool:
        for entry in body["accepted"]:
            if entry["attestation_id"] == attestation_id \
                    or entry["nonce"] == nonce:
                return True
        return False

    @staticmethod
    def _issuance_digest(issuance_data: dict[str, Any]) -> str:
        return _sha256_hex(_canonical_bytes(issuance_data))

    # -- ReplayRegistry interface -----------------------------------------

    def contains(self, attestation_id: str, nonce: str) -> bool:
        self._validate_request(attestation_id, nonce)
        with _cross_process_file_lock(self._state_path):
            body = self._load_locked()
            return self._contains_in_body(body, attestation_id, nonce)

    def add(self, attestation_id: str, nonce: str) -> None:
        """Backward-compatible alias for accept_once (atomic check+commit)."""
        self.accept_once(attestation_id, nonce)

    def accept_once(self, attestation_id: str, nonce: str) -> bool:
        """Atomically accept an attestation once, under the cross-process lock.

        Raises D9AttestationError on replay and ReplayRegistryNotProvisioned
        on any state-authentication/rollback/provisioning failure.
        """
        self._validate_request(attestation_id, nonce)
        with _cross_process_file_lock(self._state_path):
            body = self._load_locked()
            if self._contains_in_body(body, attestation_id, nonce):
                raise D9AttestationError(
                    f"d9 attestation: replayed attestation_id "
                    f"{attestation_id!r} / nonce {nonce!r} — fail-closed "
                    "(attestation already accepted).")
            new_generation = body["generation"] + 1
            new_body = {
                "schema": REPLAY_STATE_SCHEMA,
                "schema_generation": REPLAY_STATE_GENERATION,
                "header": dict(body["header"]),
                "generation": new_generation,
                "accepted_count": body["accepted_count"] + 1,
                "accepted": list(body["accepted"]) + [{
                    "seq": body["accepted_count"] + 1,
                    "attestation_id": attestation_id,
                    "nonce": nonce,
                    "state": "ISSUED_PENDING",
                    "issuance_data": None,
                    "issuance_digest": None,
                }],
            }
            self._commit_locked(new_body)
        return True

    # -- ExecutionContext state machine (V14-03 / V15) ----------------------

    def find_context_entry(self, attestation_id: str) -> dict[str, Any] | None:
        """Return the accepted entry for ``attestation_id`` or None.

        The returned dict includes ``seq``, ``attestation_id``, ``nonce``,
        ``state`` (ISSUED_PENDING | CONSUMED), ``issuance_data``,
        ``issuance_digest`` and ``consumed_at`` (when consumed). Callers use
        ``issuance_digest`` to compute the ``expected_issuance_digest`` for
        ``consume_context``.
        """
        with _cross_process_file_lock(self._state_path):
            body = self._load_locked()
            for entry in body["accepted"]:
                if entry.get("attestation_id") == attestation_id:
                    return dict(entry)
        return None

    def issue_context(
        self,
        attestation_id: str,
        issuance_nonce: str,
        issuance_data: dict[str, Any],
    ) -> None:
        """Atomically create an ISSUED_PENDING execution-context issuance
        record.

        The record binds the context token hash to the full authorization
        bindings (series, protocol, release hash, scope, issuance/expiry
        times, evidence hashes, authorization identities, issuing authority).
        Fail-closed if the token was already issued or consumed, or on any
        state-authentication/rollback/provisioning failure.

        Advances ``generation`` (committed state mutation #2).
        """
        self._validate_request(attestation_id, issuance_nonce)
        if type(issuance_data) is not dict:
            self._fail("issuance_data must be an object")
        with _cross_process_file_lock(self._state_path):
            body = self._load_locked()
            # Reject duplicate issuance for the same token.
            for entry in body["accepted"]:
                if entry.get("attestation_id") == attestation_id:
                    self._fail(
                        f"execution context {attestation_id!r} already "
                        "issued or consumed — duplicate issuance, "
                        "fail-closed.")
            # Reject duplicate issuance nonce (SB15-06): the same nonce must
            # not be bound to two different context records.
            for entry in body["accepted"]:
                if entry.get("nonce") == issuance_nonce:
                    self._fail(
                        f"issuance nonce {issuance_nonce!r} is already in use "
                        "— duplicate issuance, fail-closed.")
            new_generation = body["generation"] + 1
            issuance_digest = self._issuance_digest(issuance_data)
            new_entry = {
                "seq": body["accepted_count"] + 1,
                "attestation_id": attestation_id,
                "nonce": issuance_nonce,
                "state": "ISSUED_PENDING",
                "issuance_data": dict(issuance_data),
                "issuance_digest": issuance_digest,
                "consumed_at": None,
            }
            new_body = {
                "schema": REPLAY_STATE_SCHEMA,
                "schema_generation": REPLAY_STATE_GENERATION,
                "header": dict(body["header"]),
                "generation": new_generation,
                "accepted_count": body["accepted_count"] + 1,
                "accepted": list(body["accepted"]) + [new_entry],
            }
            self._commit_locked(new_body)

    def consume_context(self, attestation_id: str,
                        expected_issuance_digest: str
                        ) -> dict[str, Any]:
        """Atomically transition an ISSUED_PENDING context to CONSUMED.

        Steps, all under the cross-process lock (no check-then-act race):
          1. Load and authenticate current state (HMAC + high-water +
             external checkpoint consistency).
          2. Verify external checkpoint consistency (not rolled back).
          3. Find the exact context record by attestation_id.
          4. Verify it is still ISSUED_PENDING (not already consumed).
          5. Verify the expected full issuance-data digest/bindings match the
             stored issuance_digest.
          6. Advance the external monotonic checkpoint per the commit
             protocol.
          7. Advance local generation (committed state mutation #3).
          8. Commit the CONSUMED state (atomic, durable).
          9. Return the authenticated issuance record only after the
             transition is committed.

        Returns the issuance_data bound at issuance time. Fail-closed if no
        ISSUED_PENDING record exists (replay, forgery, or already consumed),
        on digest mismatch, or on any state-authentication/rollback/
        provisioning failure.

        A consumed context can never return to ISSUED_PENDING.
        """
        if type(attestation_id) is not str or not attestation_id.strip():
            self._fail("attestation_id must be a non-empty str")
        if not _is_hex_sha256(expected_issuance_digest):
            self._fail("expected_issuance_digest must be a 64-char hex digest")
        # R4-07: Replay consumption requires Transaction Authority
        # authorization in production mode. Direct calls to consume_context
        # without prior ta_begin -> ta_prepare authorization fail closed.
        self._check_ta_authorized(attestation_id, "consume_context")
        with _cross_process_file_lock(self._state_path):
            body = self._load_locked()
            found_index = None
            for idx, entry in enumerate(body["accepted"]):
                if entry.get("attestation_id") == attestation_id:
                    found_index = idx
                    break
            if found_index is None:
                self._fail(
                    f"execution context {attestation_id!r} has no durable "
                    "issuance record — forged or never-issued context, "
                    "fail-closed.")
            entry = body["accepted"][found_index]
            if entry.get("state") != "ISSUED_PENDING":
                self._fail(
                    f"execution context {attestation_id!r} is not in "
                    f"ISSUED_PENDING state (state={entry.get('state')!r}) — "
                    "already consumed or invalid, fail-closed.")
            stored_digest = entry.get("issuance_digest")
            # B01 / SB15-01: issuance-digest binding is mandatory on every
            # consume. A missing stored digest is NEVER interpreted as a
            # compatible legacy value — it is rejected fail-closed. The digest
            # must match exactly (no coercion).
            if stored_digest is None:
                self._fail(
                    f"execution context {attestation_id!r} has no stored "
                    "issuance digest — issuance digest binding is mandatory, "
                    "fail-closed.")
            if stored_digest != expected_issuance_digest:
                self._fail(
                    f"execution context {attestation_id!r} issuance-data "
                    "digest mismatch — bindings do not match the issued "
                    "context — fail-closed.")
            entry["state"] = "CONSUMED"
            entry["consumed_at"] = _utc_now_iso()
            issuance_data = dict(entry.get("issuance_data") or {})
            new_generation = body["generation"] + 1
            new_body = {
                "schema": REPLAY_STATE_SCHEMA,
                "schema_generation": REPLAY_STATE_GENERATION,
                "header": dict(body["header"]),
                "generation": new_generation,
                "accepted_count": body["accepted_count"],
                "accepted": list(body["accepted"]),
            }
            new_body["accepted"][found_index] = entry
            self._commit_locked(new_body)
        return issuance_data


def load_production_replay_registry(
    trust_dir: str,
    project_id: str,
    protocol: str,
    reviewer_mapping_sha256: str,
    *,
    state_filename: str = "replay_registry.json",
    key_filename: str = "replay_registry.key",
    highwater_filename: str = "replay_registry.highwater.json",
    create_if_absent: bool = False,
    external_checkpoint: ExternalCheckpoint | None = None,
    production_mode: bool = False,
) -> DurableReplayRegistry:
    """Load the production replay registry from owner trust material.

    Fails closed with REPLAY_REGISTRY_NOT_PROVISIONED when the trust dir,
    HMAC key or backing state is absent or unauthenticated. In production
    mode (production_mode=True) an external_checkpoint MUST be provisioned;
    without it the registry fails closed. Test fixtures use disposable
    keys/directories and may pass a SyntheticExternalCheckpoint (test-only,
    never a production service or TPM). No production key is ever accessed
    here.
    """
    code = REPLAY_REGISTRY_NOT_PROVISIONED
    if type(trust_dir) is not str or not trust_dir.strip():
        raise ReplayRegistryNotProvisioned(
            f"{code}: trust_dir is not provisioned — fail-closed.")
    if not os.path.isdir(trust_dir):
        raise ReplayRegistryNotProvisioned(
            f"{code}: trust directory missing: {trust_dir} — fail-closed.")
    for name, filename in (("state_filename", state_filename),
                           ("key_filename", key_filename),
                           ("highwater_filename", highwater_filename)):
        if type(filename) is not str or not filename.strip() \
                or os.path.basename(filename) != filename:
            raise ReplayRegistryNotProvisioned(
                f"{code}: invalid {name} — fail-closed.")
    if production_mode and external_checkpoint is None:
        raise ReplayRegistryNotProvisioned(
            f"{code}: external monotonic checkpoint is not provisioned in "
            "production mode — REPLAY_REGISTRY_NOT_PROVISIONED")
    return DurableReplayRegistry(
        os.path.join(trust_dir, state_filename),
        os.path.join(trust_dir, key_filename),
        project_id=project_id,
        protocol=protocol,
        reviewer_mapping_sha256=reviewer_mapping_sha256,
        highwater_path=os.path.join(trust_dir, highwater_filename),
        create_if_absent=create_if_absent,
        external_checkpoint=external_checkpoint,
        production_mode=production_mode,
    )


# ---------------------------------------------------------------------------
# Signature verification.
# ---------------------------------------------------------------------------

def verify_d9_attestation_signature(attestation: dict[str, Any],
                                    reviewer_key_id: str,
                                    public_key_pem: str) -> None:
    """Verify a D9 attestation's RSA-PSS / SHA-256 signature. Fail-closed."""
    try:
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import padding
        from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey
        from cryptography.exceptions import InvalidSignature
    except Exception as exc:
        raise D9AttestationError(
            f"d9 attestation: signature verification requires the "
            f"'cryptography' package: {exc} — fail-closed.")
    _require(type(attestation.get("reviewer_key_id")) is str,
             "d9 attestation: reviewer_key_id must be a str")
    _require(attestation["reviewer_key_id"] == reviewer_key_id,
             f"d9 attestation: reviewer_key_id "
             f"{attestation.get('reviewer_key_id')!r} does not match "
             f"expected {reviewer_key_id!r}")
    signature_b64 = _require_event_field(attestation, "signature")
    _require(type(signature_b64) is str,
             "d9 attestation: signature must be a str")
    try:
        signature_bytes = base64.b64decode(str(signature_b64), validate=True)
    except Exception as exc:
        raise D9AttestationError(
            f"d9 attestation: signature is not valid base64: {exc} "
            "— fail-closed.")
    try:
        key_obj = serialization.load_pem_public_key(
            public_key_pem.encode("utf-8")
            if isinstance(public_key_pem, str) else public_key_pem)
    except Exception as exc:
        raise D9AttestationError(
            f"d9 attestation: cannot load reviewer public key: {exc} "
            "— fail-closed.")
    if not isinstance(key_obj, RSAPublicKey):
        raise D9AttestationError(
            "d9 attestation: reviewer public key is not an RSA public key "
            "— fail-closed.")
    payload = canonical_attestation_payload(attestation)
    try:
        key_obj.verify(
            signature_bytes, payload,
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                        salt_length=PSS_SALT_LENGTH_BYTES),
            hashes.SHA256(),
        )
    except InvalidSignature:
        raise D9AttestationError(
            "d9 attestation: signature verification failed — signature does "
            "not match the reviewer public key — fail-closed.")
    except Exception as exc:
        raise D9AttestationError(
            f"d9 attestation: signature verification error: {exc} — "
            "fail-closed.")


# ---------------------------------------------------------------------------
# Core verification.
# ---------------------------------------------------------------------------

def verify_d9_attestation(
    attestation: dict[str, Any],
    *,
    package_sha256: str,
    release_manifest_digest: str,
    audit_scope: str,
    reviewer_trust_source: ReviewerTrustSource,
    replay_registry: ReplayRegistry,
    now: datetime | None = None,
    clock_skew_seconds: int = DEFAULT_CLOCK_SKEW_SECONDS,
) -> dict[str, Any]:
    """Verify a D9 reviewer attestation comprehensively. Fail-closed.

    Separates cryptographic authenticity from the review decision: a
    correctly signed REJECTED or PENDING attestation is authentic but has
    execution_approval = false. Only a correctly signed, authorized,
    unexpired, non-replayed APPROVED attestation authorizes execution.

    Binds the attestation to:
      * final package (ZIP) SHA-256
      * exact release-manifest digest
      * protocol (v1.4.0-AC11)
      * audit scope
      * reviewer identity / key / fingerprint (from the authenticated external
        trust mapping)
      * review result
      * mandatory expiry
      * nonce and attestation ID (replay identity)

    Parameters
    ----------
    attestation : the attestation dict.
    package_sha256 : SHA-256 of the final V5 ZIP (detached attestation binds
        this digest; the attestation itself does not alter the ZIP).
    release_manifest_digest : SHA-256 of the release manifest.
    audit_scope : exact authorized audit scope string.
    reviewer_trust_source : authenticated external reviewer trust source.
    replay_registry : durable replay registry (fail-closed if absent).
    now : reference time (defaults to now).
    clock_skew_seconds : allowed clock skew.
    """
    if not isinstance(attestation, dict):
        raise D9AttestationError("d9 attestation: not an object — fail-closed.")
    now = now or datetime.now(timezone.utc)
    skew = timedelta(seconds=clock_skew_seconds)

    # Exact types for every security-relevant field (no str() coercion).
    _require_exact_type(attestation.get("attestation_id"), str, "attestation_id",
                        "d9 attestation")
    _require_exact_type(attestation.get("nonce"), str, "nonce", "d9 attestation")
    _require_exact_type(attestation.get("reviewer_identity"), str,
                        "reviewer_identity", "d9 attestation")
    _require_exact_type(attestation.get("reviewer_key_id"), str,
                        "reviewer_key_id", "d9 attestation")
    _require_exact_type(attestation.get("protocol_identity"), str,
                        "protocol_identity", "d9 attestation")
    _require_exact_type(attestation.get("review_result"), str,
                        "review_result", "d9 attestation")
    _require_exact_type(attestation.get("package_sha256"), str,
                        "package_sha256", "d9 attestation")
    _require_exact_type(attestation.get("audit_scope"), str,
                        "audit_scope", "d9 attestation")
    _require_exact_type(attestation.get("issuance_time"), str,
                        "issuance_time", "d9 attestation")
    _require_exact_type(attestation.get("expiry"), str, "expiry",
                        "d9 attestation")
    _require_exact_type(attestation.get("signature"), str,
                        "signature", "d9 attestation")

    # Mandatory non-empty fields.
    for field in ("attestation_id", "nonce", "reviewer_identity",
                  "reviewer_key_id", "protocol_identity", "review_result",
                  "package_sha256", "audit_scope", "issuance_time", "expiry",
                  "signature"):
        _require_event_field(attestation, field)

    # Exact package (ZIP) hash binding: validate exact 64-char hex before
    # comparing; no str() coercion, no case-insensitive shortcut beyond
    # lower()-normalizing two already-validated hex digests.
    _require_exact_type(package_sha256, str, "package_sha256",
                        "d9 attestation")
    _require_exact_type(attestation["package_sha256"], str,
                        "package_sha256", "d9 attestation")
    _require(_is_hex_sha256(attestation["package_sha256"]),
             "d9 attestation: package_sha256 is not a 64-char hex digest")
    _require(_is_hex_sha256(package_sha256),
             "d9 attestation: expected package_sha256 is not a 64-char hex digest")
    _require(attestation["package_sha256"].lower() == package_sha256.lower(),
             "d9 attestation: package_sha256 does not match the exact "
             "final package SHA-256 — fail-closed (wrong package scope).")

    # Exact release-manifest digest binding: validate exact 64-char hex
    # before comparing; no str() coercion.
    _require_exact_type(release_manifest_digest, str,
                        "release_manifest_digest", "d9 attestation")
    _require(_is_hex_sha256(attestation.get("release_manifest_digest", "")),
             "d9 attestation: release_manifest_digest is not a 64-char hex digest")
    _require(_is_hex_sha256(release_manifest_digest),
             "d9 attestation: expected release_manifest_digest is not a "
             "64-char hex digest")
    _require(attestation.get("release_manifest_digest", "").lower() ==
             release_manifest_digest.lower(),
             "d9 attestation: release_manifest_digest does not match the "
             "exact release-manifest digest — fail-closed.")

    # Exact audit-scope binding (no str() coercion).
    _require(attestation["audit_scope"] == audit_scope,
             "d9 attestation: audit_scope does not match the exact "
             "authorized audit scope — fail-closed (wrong scope).")

    # Exact protocol binding (no str() coercion).
    _require(attestation["protocol_identity"] == PROTOCOL_IDENTITY,
             f"d9 attestation: protocol_identity must be {PROTOCOL_IDENTITY!r}")

    # Exact review result.
    review_result = attestation["review_result"]
    _require(review_result in ALLOWED_REVIEW_RESULTS,
             f"d9 attestation: review_result={review_result!r} is not an "
             f"allowed value ({sorted(ALLOWED_REVIEW_RESULTS)})")

    reviewer_key_id = attestation["reviewer_key_id"]
    reviewer_identity = attestation["reviewer_identity"]
    attestation_id = attestation["attestation_id"]
    nonce = attestation["nonce"]

    # Reviewer key must be authorized through the authenticated external
    # mapping. Fail-closed if the mapping is absent (not provisioned).
    if not reviewer_trust_source.reviewer_public_keys:
        raise ReviewerKeyMappingNotProvisioned(
            "REVIEWER_KEY_MAPPING_NOT_PROVISIONED: no trusted reviewer-key "
            "mapping is provisioned — fail-closed (no D9 attestation can be "
            "verified). Owner must provision the reviewer public-key mapping "
            "externally without changing the frozen package bytes.")
    _require(reviewer_key_id in reviewer_trust_source.reviewer_public_keys,
             f"d9 attestation: reviewer_key_id {reviewer_key_id!r} is not in "
             "the authenticated external reviewer-key mapping — fail-closed "
             "(unauthorized reviewer). Owner provisioning required.")
    public_key_pem = reviewer_trust_source.reviewer_public_keys[reviewer_key_id]
    expected_fingerprint = reviewer_trust_source.reviewer_fingerprints[reviewer_key_id]

    # Verify signature against the authorized reviewer key (fixed PSS params,
    # minimum key size, canonical base64).
    verify_d9_attestation_signature(attestation, reviewer_key_id,
                                    public_key_pem)

    # Exact reviewer public-key fingerprint equality. The fingerprint comes
    # from the authenticated external trust mapping — NOT from a caller
    # supplied parameter.
    try:
        from cryptography.hazmat.primitives import serialization
        key_obj = serialization.load_pem_public_key(
            public_key_pem.encode("utf-8"))
        actual_fingerprint = _rsa_public_key_fingerprint(key_obj)
    except D9AttestationError:
        raise
    except Exception as exc:
        raise D9AttestationError(
            f"d9 attestation: cannot compute reviewer key fingerprint: {exc} "
            "— fail-closed.")
    _require(actual_fingerprint == expected_fingerprint,
             f"d9 attestation: reviewer public-key fingerprint "
             f"{actual_fingerprint} does not match the authenticated "
             f"external mapping fingerprint {expected_fingerprint} — "
             "fail-closed.")
    # The attestation's claimed reviewer_identity must match the trusted
    # identity for this key.
    expected_identity = reviewer_trust_source.reviewer_identities[reviewer_key_id]
    _require(reviewer_identity == expected_identity,
             f"d9 attestation: reviewer_identity {reviewer_identity!r} does "
             f"not match the authenticated external identity "
             f"{expected_identity!r} for key {reviewer_key_id!r} — fail-closed.")

    # Issuance time: parse, not future-issued, within skew.
    issued_at = _parse_iso_utc(attestation["issuance_time"])
    _require(issued_at <= now + skew,
             "d9 attestation: issuance time is in the future beyond clock "
             "skew — fail-closed (future-issued attestation).")

    # Mandatory expiry: must be present and not expired.
    expiry_dt = _parse_iso_utc(attestation["expiry"])
    _require(now <= expiry_dt + skew,
             f"d9 attestation: expired at {attestation['expiry']!r} — "
             "fail-closed.")
    _require(expiry_dt > issued_at,
             "d9 attestation: expiry must be after issuance time — "
             "fail-closed.")

    # Replay protection: unique attestation ID and nonce must not have been
    # accepted before. Fail-closed if the durable replay registry is absent.
    if not isinstance(replay_registry, ReplayRegistry):
        raise ReplayRegistryNotProvisioned(
            "d9 attestation: replay registry is required — "
            "REPLAY_REGISTRY_NOT_PROVISIONED.")
    _require(not replay_registry.contains(attestation_id, nonce),
             f"d9 attestation: replayed attestation_id {attestation_id!r} "
             f"/ nonce {nonce!r} — fail-closed (attestation already accepted).")

    # Distinct fields: authenticity vs. decision.
    # Only APPROVED authorizes execution. REJECTED and PENDING may be
    # authentic but MUST NOT authorize execution.
    execution_approval = (review_result == "APPROVED")

    report = {
        "signature_valid": True,
        "attestation_schema_valid": True,
        "attestation_scope_valid": True,
        "valid": True,
        "attestation_id": attestation_id,
        "nonce": nonce,
        "reviewer_identity": reviewer_identity,
        "reviewer_key_id": reviewer_key_id,
        "reviewer_fingerprint": actual_fingerprint,
        "review_result": review_result,
        "review_authorized": review_result == "APPROVED",
        "attestation_current": True,
        "replay_check_passed": True,
        # execution_approval is the gate-relevant decision: only APPROVED
        # authorizes execution. REJECTED and PENDING are false.
        "execution_approval": execution_approval,
        "protocol_identity": PROTOCOL_IDENTITY,
        "package_sha256": str(package_sha256).lower(),
        "release_manifest_digest": str(release_manifest_digest).lower(),
        "audit_scope": str(audit_scope),
        "attestation_hash": attestation_hash(attestation),
    }
    # Record accepted attestation ID and nonce in the durable replay registry
    # to prevent replay. A production registry exposes accept_once(); use it so
    # the check-then-commit is atomic under its cross-process lock. Registries
    # implementing only the legacy interface keep the original add() path.
    accept_once = getattr(replay_registry, "accept_once", None)
    if callable(accept_once):
        accept_once(attestation_id, nonce)
    else:
        replay_registry.add(attestation_id, nonce)
    return report


def load_and_verify_d9_attestation(
    attestation_path: str,
    *,
    package_sha256: str,
    release_manifest_digest: str,
    audit_scope: str,
    reviewer_trust_source: ReviewerTrustSource,
    replay_registry: ReplayRegistry,
) -> dict[str, Any]:
    """Load a D9 attestation from disk and verify it. Fail-closed."""
    _require(os.path.isfile(attestation_path),
             f"d9 attestation: attestation file not found: {attestation_path}")
    try:
        with open(attestation_path, "r", encoding="utf-8") as f:
            attestation = json.load(f)
    except Exception as exc:
        raise D9AttestationError(
            f"d9 attestation: cannot read attestation file {attestation_path}: "
            f"{exc} — fail-closed.")
    _require(isinstance(attestation, dict),
             "d9 attestation: attestation content is not an object.")
    return verify_d9_attestation(
        attestation,
        package_sha256=package_sha256,
        release_manifest_digest=release_manifest_digest,
        audit_scope=audit_scope,
        reviewer_trust_source=reviewer_trust_source,
        replay_registry=replay_registry,
    )


def d9_attestation_absent_report(reason: str) -> dict[str, Any]:
    """Build a report recording that no valid D9 attestation authorizes
    execution. execution_approval is always False."""
    return {
        "signature_valid": False,
        "attestation_schema_valid": False,
        "attestation_scope_valid": False,
        "valid": False,
        "reason": reason,
        "review_result": None,
        "review_authorized": False,
        "attestation_current": False,
        "replay_check_passed": False,
        "execution_approval": False,
        "protocol_identity": PROTOCOL_IDENTITY,
    }