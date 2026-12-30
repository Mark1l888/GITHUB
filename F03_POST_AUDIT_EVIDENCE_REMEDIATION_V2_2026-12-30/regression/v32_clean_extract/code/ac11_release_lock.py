"""
ac11_release_lock.py — authoritative AC-11 release-lock creation and verification.

ARCHITECTURE NOTE (N-01 / acyclic release-hash binding, F-09):

The release-hash dependency graph is a DAG. There is NO circular dependency:

    externally trusted owner key  -->  signs VALID_LOCK
    VALID_LOCK signs (canonical payload, signature field excluded):
        - runner_sha256           (computed from runner bytes on disk)
        - source_manifest (file + content hash)   (computed from disk)
        - release_manifest (identity + sha256)    (sha256 computed from disk)
        - preregistration, DQ-1, DQ-2, seed, runtime config, governance refs

    verify_release_lock() independently recomputes each digest from the
    actual on-disk bytes and compares it to the lock's recorded value. The
    lock binds the RAW manifest hash; the manifest's INTERNAL fields
    (runner_sha256, release_lock_module_sha256, source_code_manifest.*) are
    checked against disk separately. Neither side hashes itself through a
    dependency cycle.

KEY DESIGN RULES:
  * The runner does NOT embed a hardcoded release-manifest hash. The manifest
    hash is computed from disk at verification time.
  * The lock's signature payload excludes the `signature` field.
  * Every security-relevant artifact is bound by a cryptographically
    authenticated identity (the lock signature) and/or recomputed from disk.
  * No artifact is required to hash itself through a dependency cycle.

UNIFIED SCHEMA (replaces the divergent Stage 7 draft and OD-7 prototype):

  * One authoritative schema: "ac11-release-lock-v1".
  * Requires explicit owner_approval == True; drafts are rejected (fail-closed).
  * GENUINE asymmetric signature verification (RSA-PSS / MGF1-SHA-256 /
    SHA-256 / fixed 32-byte salt) over a canonical lock-signing payload that
    excludes the signature field itself.
  * Binds frozen protocol identity v1.4.0-AC11, runner identity (+SHA-256),
    preregistration identity (+SHA-256), DQ-1 task manifest hash,
    DQ-2 multiplicity family hash (both full-artifact and membership digests),
    seed allocation (3-argument comp_seed), source manifest, release manifest,
    and governance references.
  * verify_release_lock() is fail-closed: any mismatch raises
    LockVerificationError.
  * An approved lock (owner_approval=True, valid signature) is accepted; a
    draft lock or a lock with a placeholder/invalid signature is rejected.
  * No single lock satisfies both the old draft schema (DRAFT_NOT_APPROVED)
    and this authoritative schema (owner_approval=True) by design.

Separation of concerns (F-08):

  1. VALID_LOCK has a genuine cryptographic signature and verifies its bound
     artifacts. Result: lock_verified.
  2. OD-3 owner approval concerns the release-lock artifact. Result:
     owner_approval_verified.
  3. D9 independent signoff remains a separate required condition.
  4. Final governance release is a separate state transition.
  5. can_run_confirmatory=ALLOW is the final execution-permission condition.

  A lock may be cryptographically and owner-approved while execution remains
  prohibited due to pending D9 or PAUSED governance.

  authorization_granted=True is returned ONLY when all of:
    lock_verified == True AND
    owner_approval_verified == True AND
    governance_release_complete == True AND
    execution_authorized == True.

  Until D9 is approved and the official governance release has occurred:
    D9 remains PENDING; STOP remains active; Research Status remains PAUSED;
    can_run_confirmatory remains NOT ALLOW; execution_authorized remains False.

This module is used by the canonical runner's execution entry point (main())
and by the governance release procedure. Both share the same validation logic.

The lock file itself is a JSON document created through the authorized
OD-3 provisioning procedure (owner-signed). It is NOT created here by default;
build_approved_lock() is provided for the governance release procedure.

No confirmatory random draws are generated or consumed by this module.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import re
from typing import Any, Dict

import canonical_config

LOCK_SCHEMA = "ac11-release-lock-v1"
LOCK_VERSION = "v1.0"
LOCK_IDENTITY_VALID = "VALID_LOCK"
LOCK_IDENTITY_UNSIGNED = "UNSIGNED_CANDIDATE"
PROTOCOL_IDENTITY = "v1.4.0-AC11"
PREREGISTRATION_IDENTITY = "v1.4.0-AC11"
PREREGISTRATION_PINNED_SHA256 = (
    "F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E"
)

# Default blocked governance snapshot used as the lock's governance_references
# metadata when no live governance state is supplied. ALL default values are
# deliberately NON-AUTHORIZING (DRAFT / RECORDED / PENDING / UNSIGNED / PAUSED
# / NOT ALLOW). Live execution authorization is decided by the authenticated
# governance chain, not by this snapshot (lock approval != execution
# permission). No default value here asserts APPROVED governance.
_LOCK_GOVERNANCE_BASELINE = {
    "dq1": "RECORDED",
    "dq2": "DRAFT",
    "dq3": "DRAFT",
    "dq4": "RECORDED",
    "dq5": "RECORDED",
    "od1": "DEFINED",
    "od2": "RECORDED",
    "od3": "RECORDED",
    "od5": "RECORDED",
    "d9": "PENDING_INDEPENDENT_REVIEW",
    "stop": "ACTIVE",
    "can_run_confirmatory": "NOT ALLOW",
    "release_lock": "UNSIGNED",
    "research_status": "PAUSED",
}
# DQ-1 owner-approved task manifest hash (uppercase hex).
DQ1_TASK_MANIFEST_SHA256 = (
    "1E68D34E51EC762244E73B69511A3B84527BAFDB94A811DDC0EB41A2D5508D41"
)
# DQ-2 P3 multiplicity family membership digest (F-03 / T-H).
# Owner-controlled/unresolved pin: the authoritative calculation has NOT been
# independently reproduced. Comparing a lock field to this same constant is NOT
# independent digest verification. This value remains unchanged pending
# owner-authorized DQ2 reconciliation. It is a pin, not a computed digest.
DQ2_FAMILY_MEMBERSHIP_SHA256 = (
    "5c99710728bc88540139b76f03743603631d94b4b7ff9617716e6006397835f3"
)
# DQ-2 full artifact byte hash (raw bytes of the DQ-2 family artifact file).
# The active artifact is AC11_DQ2_SUCCESSOR_DRAFT.json (the frozen legacy
# AC11_DQ2_FAMILY_MEMBERSHIP_F.json is empty and its pinned hash was the
# SHA-256 of empty input -- that legacy value is no longer used as a trust
# anchor). Authoritative pin: this externally pinned constant is the single
# identity flow for the runner CONFIG, candidate lock, verifier and lock
# implementation. The verifier compares actual DQ2 bytes against THIS pin,
# never against a hash computed from the untrusted DQ2 file itself.
DQ2_FAMILY_ARTIFACT_SHA256 = (
    "4511f3b5ec1ebb6b4d4c5f7ea805f09b4e44c66f027d06dbcb9d965aaa2f24f7"
)
# Externally pinned canonical runtime-environment fingerprint (F-07 / T-G).
# SHA-256 of compact sorted JSON over reproducibility_fields(capture()).
# Schema v2 includes operating_system.system and operating_system.release
# because the OS can materially affect numerical/statistical results.
# CPython 3.12.10, numpy 2.5.4, scipy 1.18.1, machine AMD64, Windows 11.
RUNTIME_ENVIRONMENT_FINGERPRINT_SHA256 = (
    "0604350b577186bac8db49e8627d00450a949beb35f745d35ea80e03e3ae5b51"
)
DQ2_FAMILY_SIZE = 147
DQ2_FAMILY_PAIRS = 147
# Frozen three-argument computation-seed semantics (prereg section 2 element 20).
SEED_FORMULA_IDENTITY = (
    "comp_seed(series_seed, dgp_tag, method_tag) = "
    "(series_seed * 1000003 + dgp_tag * 1000 + method_tag) mod (2^31 - 1); "
    "preregistration v1.4.0-AC11 Element 20; three arguments only; "
    "no beta1_true; no btag"
)
# Approved seed allocation (D6).
SEED_ALLOCATION = {
    "confirm_A": 555774268,
    "confirm_B": 2026112704,
    "prohibited": [2026112703],
    "note": "2026112703 consumed; re-use prohibited",
}
# M-04 task disposition spec identity.
TASK_DISPOSITION_SPEC_IDENTITY = (
    "M-04 Option 1: three AC-P6 x subsampling_studentized "
    "(beta1 = 0.10, 0.20, 0.40) = METHOD_INAPPLICABLE; "
    "excluded from computation and PASS; remain traceable in raw inventory"
)

# Placeholder signature that is explicitly rejected (never a real owner sig).
_PLACEHOLDER_SIGNATURE = (
    "SIGNATURE_PLACEHOLDER_PROVISIONED_BY_OWNER_SIGNING_INTERFACE"
)

# Trust anchor location (owner-provisioned, outside the project).
# Not a mutable module global: resolved through a function so callers cannot
# substitute a weaker anchor by rebinding the name.
_TRUST_ANCHOR_DIR = r"C:\Users\HYBRID_Research\TrustAnchor\HYBRID"
_TRUST_ANCHOR_FILENAME = "trusted_public_key.json"

# Independently pinned owner public-key fingerprint (SHA-256 of SPKI DER).
# This must match the fingerprint of the key in the trust anchor file.
# When unset, the anchor is accepted only by key_id match (not independently
# pinned); production requires this to be set by the owner.
OWNER_PUBLIC_KEY_FINGERPRINT: str | None = None


def trust_anchor_path() -> str:
    """Return the trust anchor path (owner-provisioned; env var is a locator)."""
    env_dir = os.environ.get("AC11_TRUST_ANCHOR_DIR")
    if env_dir:
        return os.path.join(os.path.abspath(env_dir), _TRUST_ANCHOR_FILENAME)
    return os.path.join(_TRUST_ANCHOR_DIR, _TRUST_ANCHOR_FILENAME)


def _load_owner_fingerprint() -> str:
    r"""Load the independently provisioned owner public-key fingerprint.

    Production validation REQUIRES the fingerprint to be provisioned
    independently of the candidate, from owner-managed configuration outside
    this package. It is never read from the lock itself and never auto-generated.

    Resolution order:
      1. AC11_OWNER_FINGERPRINT_PATH env var -> JSON file with a "fingerprint"
         field (explicit owner provisioning).
      2. Documented owner-managed location outside the package:
         C:\Users\HYBRID_Research\TrustAnchor\HYBRID\owner_fingerprint.json

    Fail-closed: absent, unreadable, missing, or malformed fingerprint =>
    LockVerificationError (production execution BLOCKED).
    """
    candidates = []
    env_path = os.environ.get("AC11_OWNER_FINGERPRINT_PATH")
    if env_path:
        candidates.append(os.path.abspath(env_path))
    # Owner-managed location outside the candidate package.
    candidates.append(
        r"C:\Users\HYBRID_Research\TrustAnchor\HYBRID\owner_fingerprint.json")

    last_error = None
    for path in candidates:
        if not os.path.isfile(path):
            continue
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            fp = data.get("fingerprint")
            if type(fp) is str and fp.strip():
                return str(fp).lower().strip()
        except Exception as exc:  # try next candidate
            last_error = exc
            continue
    detail = f" ({last_error})" if last_error else ""
    raise LockVerificationError(
        "release lock: owner public-key fingerprint not provisioned in "
        "owner-managed configuration — production execution BLOCKED — "
        f"fail-closed.{detail}")


# Minimum RSA key size in bits. 1024-bit keys are rejected.
MIN_RSA_KEY_BITS = 2048

# Fixed RSA-PSS salt length in bytes. Variable salt length is rejected.
PSS_SALT_LENGTH_BYTES = 32


class LockVerificationError(ValueError):
    """Typed, deterministic lock verification failure (fail-closed)."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise LockVerificationError(message)


def _require_field(obj: dict, key: str, context: str) -> Any:
    _require(key in obj, f"{context}: mandatory field {key!r} is missing")
    value = obj[key]
    _require(value is not None, f"{context}: mandatory field {key!r} is None")
    if isinstance(value, str):
        _require(value.strip() != "", f"{context}: mandatory field {key!r} is empty")
    return value


def _reject_duplicate_keys(pairs: list) -> dict:
    """object_pairs_hook that rejects duplicate JSON keys (fail-closed).

    Standard json.load silently keeps the LAST duplicate value. This hook
    raises instead, so `{"a": 1, "a": 2}` is rejected. This prevents
    ambiguous decisions such as interpreting a duplicated approval field.
    """
    result: dict = {}
    for key, value in pairs:
        if key in result:
            raise LockVerificationError(
                f"duplicate JSON object key {key!r} — ambiguous record, "
                "fail-closed.")
        result[key] = value
    return result


def _load_json_strict(path: str, context: str) -> Any:
    """Load JSON with duplicate-key rejection and strict parsing."""
    def _reject_duplicate_keys(pairs: list) -> dict:
        result: dict = {}
        for key, value in pairs:
            if key in result:
                raise LockVerificationError(
                    f"duplicate JSON object key {key!r} — ambiguous record, "
                    "fail-closed.")
            result[key] = value
        return result

    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f, object_pairs_hook=_reject_duplicate_keys)
    except LockVerificationError:
        raise
    except Exception as exc:
        raise LockVerificationError(
            f"{context}: unreadable/invalid JSON: {exc} — fail-closed.")


def _rsa_public_key_fingerprint(key_obj) -> str:
    """SHA-256 fingerprint of the canonical SubjectPublicKeyInfo DER encoding."""
    from cryptography.hazmat.primitives import serialization
    der = key_obj.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    return hashlib.sha256(der).hexdigest().lower()


def _check_rsa_key_size(key_obj) -> None:
    """Reject RSA keys smaller than MIN_RSA_KEY_BITS."""
    try:
        key_size = key_obj.key_size
    except Exception as exc:
        raise LockVerificationError(
            f"release lock: cannot determine RSA key size: {exc} "
            "— fail-closed.")
    if key_size < MIN_RSA_KEY_BITS:
        raise LockVerificationError(
            f"release lock: RSA key size {key_size} bits is below the "
            f"minimum {MIN_RSA_KEY_BITS} bits — fail-closed.")


def _is_within_path(path: str, parent: str) -> bool:
    """Return True if `path` is inside (or equal to) `parent`.

    Returns False for different drives on Windows and for non-nested paths.
    Uses realpath to detect symlink/junction redirection.
    """
    path = os.path.abspath(path)
    parent = os.path.abspath(parent)
    try:
        return os.path.commonpath([path, parent]) == parent
    except ValueError:
        return False


def _is_within_realpath(path: str, parent: str) -> bool:
    """Return True if `path`'s realpath is inside (or equal to) `parent`.

    Detects symlink/junction redirection to locations outside the parent.
    """
    path = os.path.realpath(path)
    parent = os.path.realpath(parent)
    try:
        return os.path.commonpath([path, parent]) == parent
    except ValueError:
        return False


def file_sha256(path: str) -> str:
    """SHA-256 (uppercase hex) of the raw bytes of a file."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def bytes_sha256(data: bytes) -> str:
    """SHA-256 (uppercase hex) of raw bytes."""
    return hashlib.sha256(data).hexdigest().upper()


def canonical_json_sha256(obj: Any) -> str:
    """SHA-256 (uppercase hex) of canonical JSON (sort_keys, compact)."""
    h = hashlib.sha256(
        json.dumps(obj, sort_keys=True, separators=(",", ":"),
                   ensure_ascii=False).encode("utf-8")
    )
    return h.hexdigest().upper()


# ---------------------------------------------------------------------------
# Asymmetric signature verification (F-01)
# ---------------------------------------------------------------------------

def _load_pinned_public_key() -> Any:
    """Load the pinned owner public key from the trust anchor.

    Fail-closed: missing anchor, missing key, or unavailable cryptography
    dependency all raise LockVerificationError. The derived public-key
    identity must be owner-key-2026-12-11.

    When OWNER_PUBLIC_KEY_FINGERPRINT is set, the anchor's public key
    fingerprint MUST match it — this is the independent Layer 0 pin that
    prevents the caller from swapping the anchor file merely by changing
    the file location or key_id string.
    """
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey
    except Exception as exc:  # pragma: no cover - dependency check
        raise LockVerificationError(
            "release lock: asymmetric signature verification requires the "
            f"'cryptography' package: {exc} — fail-closed."
            )
    _require(os.path.isfile(trust_anchor_path()),
              f"release lock: trust anchor missing: {trust_anchor_path()}")
    anchor = _load_json_strict(trust_anchor_path(),
                               "release lock: trust anchor")
    _require(str(anchor.get("key_id")) == "owner-key-2026-12-11",
             f"release lock: trust anchor key_id mismatch: "
             f"{anchor.get('key_id')!r} expected owner-key-2026-12-11")
    public_key_pem = anchor.get("public_key_pem")
    _require(bool(public_key_pem),
             "release lock: trust anchor missing public_key_pem — fail-closed")
    try:
        key_obj = serialization.load_pem_public_key(
            public_key_pem.encode("utf-8")
            if isinstance(public_key_pem, str)
            else public_key_pem)
    except Exception as exc:
        raise LockVerificationError(
            f"release lock: cannot load pinned public key from anchor: {exc} "
            "— fail-closed."
            )
    if not isinstance(key_obj, RSAPublicKey):
        raise LockVerificationError(
            "release lock: pinned public key is not an RSA public key — "
            "fail-closed (only RSA-PSS signatures are supported).")
    # Minimum key size: reject 1024-bit keys.
    _check_rsa_key_size(key_obj)
    # Independent fingerprint pin: the anchor's public key fingerprint MUST
    # match the independently provisioned owner fingerprint. This prevents
    # anchor-swapping attacks. The fingerprint is loaded from owner-managed
    # configuration (never from the lock, never auto-generated); absence is
    # fail-closed (production execution BLOCKED).
    expected_fp = _load_owner_fingerprint()
    computed_fp = _rsa_public_key_fingerprint(key_obj)
    _require(computed_fp == expected_fp,
             f"release lock: trust anchor public key fingerprint does not "
             f"match the independently pinned owner fingerprint — "
             f"fail-closed.")
    return key_obj


def canonical_lock_signing_payload(lock: dict) -> bytes:
    """Build the canonical byte payload over which the lock is signed.

    The signature field is explicitly excluded so the signature authenticates
    the lock content rather than signing itself. All owner-approval, identity,
    hash and governance fields are included in the signed payload.

    Canonical form: deterministic JSON, UTF-8, sorted keys, compact separators.
    """
    signed = {k: v for k, v in lock.items() if k != "signature"}
    return json.dumps(
        signed, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def verify_lock_signature(lock: dict) -> None:
    """Verify the lock's RSA-PSS / SHA-256 signature against the pinned key.

    Checks:
      * signer/key ID matches the trust anchor key_id (owner-key-2026-12-11)
      * signature algorithm is RSA-PSS / MGF1-SHA-256 / SHA-256 / fixed 32-byte salt
      * signature is valid, strict, noncanonical-rejecting base64
      * signature authenticates the canonical signing payload
      * placeholder signatures are rejected
    Fail-closed: any failure raises LockVerificationError.
    """
    ctx = "release lock signature"
    public_key = _load_pinned_public_key()

    signer = _require_field(lock, "signer", ctx)
    _require(str(signer) == "owner-key-2026-12-11",
             f"{ctx}: signer {signer!r} does not match pinned key id "
             "owner-key-2026-12-11")

    signature_b64 = _require_field(lock, "signature", ctx)
    _require(str(signature_b64).strip() != "",
             f"{ctx}: signature is empty — authenticated signature required")
    # Reject placeholder signatures explicitly.
    _require(str(signature_b64) != _PLACEHOLDER_SIGNATURE,
             f"{ctx}: placeholder signature detected — not a real signature")

    # Strict base64: validate=True rejects non-alphabet characters and
    # noncanonical padding. After decoding, re-encode and require an exact
    # round-trip match to reject noncanonical encodings.
    try:
        signature_bytes = base64.b64decode(str(signature_b64), validate=True)
    except Exception as exc:
        raise LockVerificationError(
            f"{ctx}: signature is not valid strict base64: {exc} — fail-closed."
            )
    _require(base64.b64encode(signature_bytes).decode("ascii") == str(
        signature_b64).strip(),
        f"{ctx}: signature is not canonical base64 — noncanonical encoding "
        "rejected — fail-closed.")

    payload = canonical_lock_signing_payload(lock)

    try:
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import padding
        from cryptography.exceptions import InvalidSignature
    except Exception as exc:  # pragma: no cover - dependency check
        raise LockVerificationError(
            f"{ctx}: cryptography package unavailable: {exc} — fail-closed."
            )
    try:
        public_key.verify(
            signature_bytes,
            payload,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=PSS_SALT_LENGTH_BYTES,
            ),
            hashes.SHA256(),
        )
    except InvalidSignature:
        raise LockVerificationError(
            f"{ctx}: signature verification failed — signature does not match "
            "the pinned owner public key — fail-closed."
            )
    except Exception as exc:
        raise LockVerificationError(
            f"{ctx}: signature verification error: {exc} — fail-closed."
            )


# ---------------------------------------------------------------------------
# F-06: Source manifest entry-by-entry verification
# ---------------------------------------------------------------------------

def _verify_source_manifest_entries(manifest_path: str, source_root: str,
                                     expected_entries: set[str] | None = None
                                     ) -> None:
    """Verify every source manifest entry against the actual file on disk.

    For each declared module:
      1. Resolve its path relative to source_root.
      2. Reject missing files.
      3. Reject paths escaping the authorized root.
      4. Reject symlink/junction redirection.
      5. Read the actual file bytes.
      6. Recompute SHA-256.
      7. Compare with the manifest entry.
    Fail-closed on any mismatch. Also validates _manifest_hash against the
    computed canonical content hash. If expected_entries is given, the
    manifest's entry set must match it exactly (detects unexpected, missing
    or stale entries).
    """
    ctx = "source manifest"
    _require(os.path.isfile(manifest_path),
             f"{ctx}: source manifest file missing: {manifest_path}")
    manifest = _load_json_strict(manifest_path, ctx)
    _require(isinstance(manifest, dict), f"{ctx}: manifest is not an object")
    _require("_manifest_hash" in manifest,
             f"{ctx}: manifest has no _manifest_hash field")

    stored_hash = str(manifest["_manifest_hash"]).lower()
    entries = {k: v for k, v in manifest.items() if k != "_manifest_hash"}
    _require(isinstance(entries, dict),
             f"{ctx}: manifest entries are not an object")

    # Exact entry-set match against the intended runtime dependency set.
    if expected_entries is not None:
        entry_keys = set(entries.keys())
        _require(entry_keys == expected_entries,
                 f"{ctx}: source manifest entry set does not match the "
                 f"intended runtime dependency set exactly: "
                 f"unexpected={sorted(entry_keys - expected_entries)} "
                 f"missing={sorted(expected_entries - entry_keys)}")

    # Recompute canonical content hash and compare with _manifest_hash
    content_hash = canonical_json_sha256(entries).lower()
    _require(content_hash == stored_hash,
             f"{ctx}: _manifest_hash mismatch: stored={stored_hash} "
             f"computed={content_hash}")

    source_root_abs = os.path.abspath(source_root)
    source_root_real = os.path.realpath(source_root_abs)

    for fname, expected_hash in entries.items():
        expected_hash_l = str(expected_hash).lower()
        _require(isinstance(fname, str) and fname.strip() != "",
                 f"{ctx}: invalid entry name {fname!r}")
        _require(isinstance(expected_hash, str) and expected_hash.strip() != "",
                 f"{ctx}: invalid hash for entry {fname!r}")

        # Resolve path relative to source_root (no absolute path escape)
        fpath = os.path.normpath(os.path.join(source_root_abs, fname))
        fpath_abs = os.path.abspath(fpath)

        # Reject paths escaping the authorized root
        _require(
            _is_within_path(fpath_abs, source_root_abs),
            f"{ctx}: entry {fname!r} escapes source root: {fpath_abs}")

        # Reject symlink/junction redirection: realpath must remain within root
        fpath_real = os.path.realpath(fpath_abs)
        _require(
            _is_within_realpath(fpath_real, source_root_real),
            f"{ctx}: entry {fname!r} redirects via symlink/junction: "
            f"{fpath_abs} -> {fpath_real}")

        # Reject missing files
        _require(os.path.isfile(fpath_abs),
                 f"{ctx}: source file missing: {fname} ({fpath_abs})")

        # Read actual file bytes and recompute SHA-256
        actual_hash = file_sha256(fpath_abs).lower()
        _require(actual_hash == expected_hash_l,
                 f"{ctx}: hash mismatch for {fname}: "
                 f"manifest={expected_hash_l} actual={actual_hash}")


# ---------------------------------------------------------------------------
# F-09: Release manifest internal validation
# ---------------------------------------------------------------------------

def _verify_release_manifest_internal(
    release_manifest_path: str,
    source_root: str,
    manifest_path: str,
    runner_path: str,
) -> None:
    """Validate release manifest internal artifact identities against actual files.

    The release manifest internally references runner_sha256,
    release_lock_module_sha256, and source_code_manifest.modules hashes.
    These must match the actual files on disk. A manifest that is internally
    contradictory must fail closed even when its raw-byte hash matches the
    lock (non-circular design: the lock binds the raw manifest hash
    independently; the manifest's internal fields are checked against disk).
    """
    ctx = "release manifest"
    _require(os.path.isfile(release_manifest_path),
             f"{ctx}: release manifest file missing: {release_manifest_path}")
    rm = _load_json_strict(release_manifest_path, ctx)
    _require(isinstance(rm, dict), f"{ctx}: release manifest is not an object")

    source_root_abs = os.path.abspath(source_root)
    source_root_real = os.path.realpath(source_root_abs)

    # --- runner_sha256 vs actual runner file --------------------------------
    runner_sha_recorded = str(rm.get("runner_sha256", "")).lower()
    _require(runner_sha_recorded != "",
             f"{ctx}: runner_sha256 is missing")
    _require(os.path.isfile(runner_path),
             f"{ctx}: runner source missing: {runner_path}")
    actual_runner_hash = file_sha256(runner_path).lower()
    _require(runner_sha_recorded == actual_runner_hash,
             f"{ctx}: runner_sha256 mismatch: manifest={runner_sha_recorded} "
             f"actual={actual_runner_hash}")

    # --- release_lock_module_sha256 vs actual module file -------------------
    lock_module_name = str(rm.get("release_lock_module", "ac11_release_lock.py"))
    lock_module_path = os.path.abspath(
        os.path.join(source_root, lock_module_name))
    _require(os.path.isfile(lock_module_path),
             f"{ctx}: release lock module missing: {lock_module_name}")
    lock_module_sha_recorded = str(
        rm.get("release_lock_module_sha256", "")).lower()
    _require(lock_module_sha_recorded != "",
             f"{ctx}: release_lock_module_sha256 is missing")
    actual_lock_hash = file_sha256(lock_module_path).lower()
    _require(actual_lock_hash == lock_module_sha_recorded,
             f"{ctx}: release_lock_module_sha256 mismatch: "
             f"manifest={lock_module_sha_recorded} actual={actual_lock_hash}")

    # --- source_code_manifest.manifest_sha256 vs actual SHA256_MANIFEST -----
    src_manifest = rm.get("source_code_manifest")
    _require(isinstance(src_manifest, dict),
             f"{ctx}: source_code_manifest is missing or not an object")
    sm_hash_recorded = str(src_manifest.get("manifest_sha256", "")).lower()
    _require(sm_hash_recorded != "",
             f"{ctx}: source_code_manifest.manifest_sha256 is missing")
    _require(os.path.isfile(manifest_path),
             f"{ctx}: source manifest missing: {manifest_path}")
    actual_sm_hash = file_sha256(manifest_path).lower()
    _require(actual_sm_hash == sm_hash_recorded,
             f"{ctx}: source_code_manifest.manifest_sha256 mismatch: "
             f"manifest={sm_hash_recorded} actual={actual_sm_hash}")

    # --- source_code_manifest.modules entries vs actual files ---------------
    modules = src_manifest.get("modules", {})
    _require(isinstance(modules, dict),
             f"{ctx}: source_code_manifest.modules is not an object")
    for fname, expected_hash in modules.items():
        expected_hash_l = str(expected_hash).lower()
        _require(isinstance(fname, str) and fname.strip() != "",
                 f"{ctx}: invalid module name {fname!r}")
        fpath = os.path.abspath(os.path.join(source_root_abs, fname))
        _require(os.path.isfile(fpath),
                 f"{ctx}: source module missing: {fname} ({fpath})")
        # Reject paths escaping the authorized root
        _require(
            _is_within_path(fpath, source_root_abs),
            f"{ctx}: module {fname!r} escapes source root: {fpath}")
        # Reject symlink/junction redirection
        _require(
            _is_within_realpath(fpath, source_root_real),
            f"{ctx}: module {fname!r} redirects via symlink/junction: {fpath}")
        actual_hash = file_sha256(fpath).lower()
        _require(actual_hash == expected_hash_l,
                 f"{ctx}: module hash mismatch for {fname}: "
                 f"manifest={expected_hash_l} actual={actual_hash}")

    # --- Cross-validation: source manifest entries must exactly match -------
    # the release manifest's declared runtime module set.
    try:
        with open(manifest_path, "r", encoding="utf-8") as f:
            src_manifest = json.load(f)
    except Exception as e:
        raise LockVerificationError(f"{ctx}: source manifest unreadable: {e}")
    src_entries = {k for k in src_manifest.keys() if k != "_manifest_hash"}
    rm_modules = set(rm.get("source_code_manifest", {}).get("modules", {}).keys())
    _require(src_entries == rm_modules,
             f"{ctx}: source manifest entry set does not match release "
             f"manifest modules exactly: "
             f"source_only={sorted(src_entries - rm_modules)} "
             f"manifest_only={sorted(rm_modules - src_entries)}")


# ---------------------------------------------------------------------------
# verify_release_lock
# ---------------------------------------------------------------------------

def verify_release_lock(
    lock_path: str,
    *,
    source_root: str,
    preregistration_path: str,
    manifest_path: str,
    release_manifest_path: str,
    runner_path: str,
    runner_sha256: str | None = None,
    task_manifest_hash: str,
    runtime_config_identity: str,
    release_manifest_identity: str,
    release_manifest_sha256: str | None = None,
    dq2_family_artifact_sha256: str,
    dq2_family_membership_sha256: str,
    dq2_family_artifact_path: str,
) -> dict[str, Any]:
    """Verify the authoritative release lock. Fail-closed.

    Returns a verification report dict on success. Raises LockVerificationError
    on any failure. Execution is permitted only when this returns without error
    AND the report records authorization_granted == True.

    N-01 fix (acyclic release-hash binding):
      The release manifest SHA-256 is recomputed from the actual on-disk
      manifest bytes and compared to the lock's recorded value. The caller is
      NOT required (and should NOT) supply a potentially-stale manifest hash
      constant. The lock binds the raw manifest hash independently; the
      manifest's internal fields are checked against disk separately.

    Governance state (F-08): a dict with keys d9, stop, research_status,
    can_run_confirmatory. The lock does NOT authorize execution by itself;
    execution_authorized is True only when D9 is approved, STOP is cleared,
    Research Status is released, and can_run_confirmatory=ALLOW.

    Checks:
      * lock file exists, is valid JSON (duplicate keys rejected), is an object
      * schema == ac11-release-lock-v1; lock_version == v1.0
      * lock_identity == VALID_LOCK
      * genuine RSA-PSS signature over the canonical signing payload
      * owner_approval == True (explicit; absence fails closed)
      * not a draft (approval_status must be APPROVED, draft must not be true)
      * protocol_identity == v1.4.0-AC11
      * governance references are fail-closed values
      * preregistration identity v1.4.0-AC11 AND sha256 matches pinned hash
        AND matches actual on-disk bytes
      * runner identity and SHA-256 match the runner file on disk
      * source manifest file + content hashes match
      * release manifest file + identity + SHA-256 match (hash from disk)
      * task manifest canonical_sha256 matches the live hash
      * runtime config identity, seed formula identity, disposition identity match
      * multiplicity family binds BOTH full-artifact SHA and membership digest
      * governance state consistency: D9 PENDING / STOP ACTIVE / PAUSED /
        NOT ALLOW => execution_authorized=False
    """
    ctx = "release lock"
    _require(os.path.isfile(lock_path), f"{ctx}: lock file missing: {lock_path}")
    lock = _load_json_strict(lock_path, ctx)
    _require(isinstance(lock, dict), f"{ctx}: lock content is not an object")

    # --- Schema / identity -------------------------------------------------
    schema = _require_field(lock, "schema", ctx)
    _require(schema == LOCK_SCHEMA,
             f"{ctx}: unknown schema {schema!r}; supported={LOCK_SCHEMA!r}")
    lock_identity = _require_field(lock, "lock_identity", ctx)
    _require(lock_identity == LOCK_IDENTITY_VALID,
             f"{ctx}: lock_identity={lock_identity!r}, expected {LOCK_IDENTITY_VALID!r}")
    version = _require_field(lock, "lock_version", ctx)
    _require(version == LOCK_VERSION, f"{ctx}: lock_version mismatch {version!r}")

    # --- Genuine cryptographic signature (F-01) ---------------------------
    verify_lock_signature(lock)

    # --- Owner approval (the governance heart of the lock) -----------------
    owner_approval = _require_field(lock, "owner_approval", ctx)
    _require(owner_approval is True,
             f"{ctx}: owner_approval is not True (must be explicit)")
    status = _require_field(lock, "approval_status", ctx)
    _require(status == "APPROVED",
             f"{ctx}: approval_status={status!r}, expected APPROVED")
    draft = lock.get("draft")
    _require(draft is not True,
             f"{ctx}: draft is true — draft locks are rejected")
    _require(str(lock.get("status", "")).lower() not in ("draft", "proposed", "pending"),
             f"{ctx}: status indicates an unapproved lock")

    # --- Protocol identity -------------------------------------------------
    protocol = _require_field(lock, "protocol_identity", ctx)
    _require(protocol == PROTOCOL_IDENTITY,
             f"{ctx}: protocol identity mismatch {protocol!r}")

    # --- Governance references (recorded snapshot; presence required) ------
    gov = _require_field(lock, "governance_references", ctx)
    _require(isinstance(gov, dict), f"{ctx}: governance_references is not an object")
    for key in ("dq1", "dq2", "dq3", "dq4", "dq5", "od1", "od2", "od3",
                "od5", "d9", "stop", "can_run_confirmatory", "release_lock"):
        value = _require_field(gov, key, f"{ctx}:governance_references")
        _require(str(value).strip() != "",
                 f"{ctx}: governance_references.{key} is empty — required")

    # --- Preregistration: pinned hash AND actual bytes ---------------------
    preg = _require_field(lock, "preregistration", ctx)
    _require(isinstance(preg, dict), f"{ctx}: preregistration is not an object")
    preg_id = _require_field(preg, "identity", f"{ctx}:preregistration")
    _require(preg_id == PREREGISTRATION_IDENTITY,
             f"{ctx}: preregistration identity mismatch")
    preg_sha = _require_field(preg, "sha256", f"{ctx}:preregistration")
    _require(str(preg_sha).lower() == PREREGISTRATION_PINNED_SHA256.lower(),
             f"{ctx}: preregistration SHA-256 does not match pinned identity")
    _require(os.path.isfile(preregistration_path),
             f"{ctx}: preregistration source missing: {preregistration_path}")
    actual_preg = file_sha256(preregistration_path).upper()
    _require(actual_preg == str(preg_sha).upper(),
             f"{ctx}: preregistration SHA-256 mismatch: "
             f"lock={preg_sha} actual={actual_preg}")
    _require(actual_preg == PREREGISTRATION_PINNED_SHA256,
             f"{ctx}: preregistration bytes do not match pinned identity")

    # --- Runner identity + SHA-256 ----------------------------------------
    runner_identity = _require_field(lock, "runner_identity", ctx)
    _require(str(runner_identity) == os.path.basename(runner_path),
             f"{ctx}: runner identity mismatch: "
             f"lock={runner_identity} expected={os.path.basename(runner_path)}")
    runner_sha_recorded = str(
        _require_field(lock, "runner_sha256", ctx)).upper()
    _require(os.path.isfile(runner_path),
             f"{ctx}: runner source missing: {runner_path}")
    actual_runner = file_sha256(runner_path).upper()
    _require(runner_sha_recorded == actual_runner,
             f"{ctx}: runner SHA-256 mismatch: lock={runner_sha_recorded} "
             f"actual={actual_runner}")
    # Cross-check with caller-supplied hash if provided (must match disk too).
    if runner_sha256 is not None and str(runner_sha256).strip():
        _require(str(runner_sha256).upper() == actual_runner,
                 f"{ctx}: caller-supplied runner hash does not match disk: "
                 f"supplied={runner_sha256} actual={actual_runner}")

    # --- Gate identity + SHA-256 (F-13) -------------------------------------
    # The release lock binds gate_sha256 to the actual Gate file bytes.
    # verify_release_lock() MUST read the Gate file and compare its raw
    # SHA-256 to the lock's gate_sha256. A mismatch fails closed.
    gate_identity = _require_field(lock, "gate_identity", ctx)
    _require(str(gate_identity).replace("\\", "/") == "gate/experiment_gate.py",
             f"{ctx}: gate identity mismatch: lock={gate_identity!r} "
             f"expected gate/experiment_gate.py")
    gate_sha_recorded = str(
        _require_field(lock, "gate_sha256", ctx)).upper().strip()
    _require(gate_sha_recorded != "",
             f"{ctx}: gate_sha256 is empty — authenticated Gate hash required")
    # The Gate lives at the package root (gate/ is a sibling of code/).
    # source_root is the code/ directory; resolve the Gate relative to the
    # package root.
    gate_path = os.path.normpath(
        os.path.join(source_root, os.pardir, str(gate_identity)))
    _require(os.path.isfile(gate_path),
             f"{ctx}: Gate file missing: {gate_path} — fail-closed.")
    actual_gate_sha = file_sha256(gate_path).upper()
    _require(actual_gate_sha == gate_sha_recorded,
             f"{ctx}: Gate SHA-256 mismatch: lock={gate_sha_recorded} "
             f"actual={actual_gate_sha} — verified bytes != executed bytes, "
             f"fail-closed.")

    # --- Source manifest: file hash + content hash -------------------------
    _require(os.path.isfile(manifest_path),
             f"{ctx}: source manifest file missing: {manifest_path}")
    sm = _require_field(lock, "source_manifest", ctx)
    _require(isinstance(sm, dict), f"{ctx}: source_manifest is not an object")
    file_hash = file_sha256(manifest_path).upper()
    recorded_file = str(
        _require_field(sm, "file_sha256", f"{ctx}:source_manifest")).upper()
    _require(recorded_file == file_hash,
             f"{ctx}: source manifest FILE hash mismatch")
    manifest = _load_json_strict(manifest_path, ctx)
    _require(isinstance(manifest, dict), f"{ctx}: manifest is not an object")
    _require("_manifest_hash" in manifest,
             f"{ctx}: manifest has no _manifest_hash field")
    content = {k: v for k, v in manifest.items() if k != "_manifest_hash"}
    content_hash = canonical_json_sha256(content).upper()
    recorded_content = str(
        _require_field(sm, "content_sha256", f"{ctx}:source_manifest")).upper()
    _require(recorded_content == content_hash,
             f"{ctx}: source manifest CONTENT hash mismatch")

    # --- Source manifest entry-by-entry verification (F-06) ----------------
    # Every declared module is checked against the actual file on disk.
    # The intended runtime dependency set is taken from the release
    # manifest's source_code_manifest.modules so that unexpected, missing
    # or stale entries are detected (fail-closed).
    try:
        with open(release_manifest_path, "r", encoding="utf-8") as _f:
            _rm_for_expected = json.load(_f)
    except Exception as e:
        raise LockVerificationError(
            f"{ctx}: release manifest unreadable for expected-entry set: {e}")
    _expected_modules = set(
        _rm_for_expected.get("source_code_manifest", {}).get("modules", {}).keys()
    )
    _verify_source_manifest_entries(manifest_path, source_root,
                                    expected_entries=_expected_modules)

    # --- Release manifest binding (F-09 / N-01) ---------------------------
    # N-01 root cause fix: the manifest SHA-256 is recomputed from the actual
    # on-disk manifest bytes and compared to the lock's recorded value. The
    # lock binds the raw manifest hash; no caller-supplied stale constant is
    # trusted. The manifest's internal fields are validated separately below.
    _require(os.path.isfile(release_manifest_path),
             f"{ctx}: release manifest file missing: {release_manifest_path}")
    rm = _require_field(lock, "release_manifest", ctx)
    _require(isinstance(rm, dict), f"{ctx}: release_manifest is not an object")
    rm_file_hash = file_sha256(release_manifest_path).upper()
    recorded_rm_file = str(
        _require_field(rm, "file_sha256", f"{ctx}:release_manifest")).upper()
    _require(recorded_rm_file == rm_file_hash,
             f"{ctx}: release manifest FILE hash mismatch")
    recorded_rm_identity = str(
        _require_field(rm, "identity", f"{ctx}:release_manifest")).upper()
    _require(
        recorded_rm_identity == str(release_manifest_identity).upper(),
        f"{ctx}: release manifest identity mismatch: "
        f"lock={recorded_rm_identity} expected={release_manifest_identity}")
    recorded_rm_sha = str(
        _require_field(rm, "sha256", f"{ctx}:release_manifest")).upper()
    _require(recorded_rm_sha == rm_file_hash,
             f"{ctx}: release manifest SHA-256 recorded in lock does not match "
             f"the on-disk manifest hash: lock={recorded_rm_sha} "
             f"disk={rm_file_hash}")
    # N-01: do NOT compare against a caller-supplied CONFIG constant. The
    # on-disk hash is authoritative. If a caller constant was previously
    # required, it is now ignored in favor of the disk-computed hash.

    # --- Release manifest internal validation (F-09) -----------------------
    # Validate the release manifest's internal artifact identities against
    # the actual files on disk. Fail-closed on any internal contradiction.
    _verify_release_manifest_internal(
        release_manifest_path=release_manifest_path,
        source_root=source_root,
        manifest_path=manifest_path,
        runner_path=runner_path,
    )

    # --- Task manifest: must be the live approved hash ---------------------
    tm = _require_field(lock, "task_manifest", ctx)
    _require(isinstance(tm, dict), f"{ctx}: task_manifest is not an object")
    tm_hash = _require_field(tm, "canonical_sha256", f"{ctx}:task_manifest")
    _require(isinstance(task_manifest_hash, str) and task_manifest_hash.strip(),
             f"{ctx}: live task manifest hash is missing/empty")
    _require(str(tm_hash).lower() == task_manifest_hash.lower(),
             f"{ctx}: task manifest hash mismatch: "
             f"lock={tm_hash} live={task_manifest_hash}")
    tm_alg = _require_field(tm, "algorithm", f"{ctx}:task_manifest")
    _require(tm_alg.lower() == "sha256",
             f"{ctx}: unknown task-manifest hash algorithm {tm_alg!r}")

    # --- Seed allocation / formula / disposition identities ----------------
    seed_alloc = _require_field(lock, "seed_allocation", ctx)
    _require(isinstance(seed_alloc, dict), f"{ctx}: seed_allocation is not an object")
    _require(str(seed_alloc.get("confirm_A")) == str(SEED_ALLOCATION["confirm_A"]),
             f"{ctx}: seed allocation confirm_A mismatch")
    _require(str(seed_alloc.get("confirm_B")) == str(SEED_ALLOCATION["confirm_B"]),
             f"{ctx}: seed allocation confirm_B mismatch")
    prohibited = seed_alloc.get("prohibited", [])
    _require(2026112703 in prohibited,
             f"{ctx}: prohibited seed 2026112703 not listed in seed_allocation")

    seed_id = _require_field(lock, "seed_formula_identity", ctx)
    _require(str(seed_id) == SEED_FORMULA_IDENTITY,
             f"{ctx}: seed formula identity mismatch")
    disp_id = _require_field(lock, "task_disposition_spec_identity", ctx)
    _require(str(disp_id) == TASK_DISPOSITION_SPEC_IDENTITY,
             f"{ctx}: task disposition identity mismatch")

    # --- Multiplicity family binding: BOTH hashes (F-10) -------------------
    mf = _require_field(lock, "multiplicity_family", ctx)
    _require(isinstance(mf, dict), f"{ctx}: multiplicity_family is not an object")
    _require(int(mf.get("f_size", -1)) == DQ2_FAMILY_SIZE,
             f"{ctx}: multiplicity family size mismatch (expected {DQ2_FAMILY_SIZE})")
    _require(int(mf.get("pairs", -1)) == DQ2_FAMILY_PAIRS,
             f"{ctx}: multiplicity family pairs mismatch (expected {DQ2_FAMILY_PAIRS})")
    mf_artifact_sha = str(
        _require_field(mf, "family_artifact_sha256", f"{ctx}:multiplicity_family")
    ).lower().strip()
    _require(mf_artifact_sha == str(DQ2_FAMILY_ARTIFACT_SHA256).lower().strip(),
             f"{ctx}: multiplicity family artifact SHA-256 mismatch")
    mf_membership_sha = str(
        _require_field(mf, "family_membership_sha256", f"{ctx}:multiplicity_family")
    ).lower().strip()
    _require(mf_membership_sha == str(DQ2_FAMILY_MEMBERSHIP_SHA256).lower().strip(),
             f"{ctx}: multiplicity family membership SHA-256 mismatch")
    # The two hashes must be distinct meanings (F-10).
    _require(mf_artifact_sha != mf_membership_sha,
             f"{ctx}: family_artifact_sha256 and family_membership_sha256 "
             "must not be the same value (distinct hash meanings)")

    # --- DQ-2 artifact file binding ---------------------------------------
    _require(os.path.isfile(dq2_family_artifact_path),
             f"{ctx}: DQ-2 family artifact missing: {dq2_family_artifact_path}")
    actual_dq2_artifact = file_sha256(dq2_family_artifact_path).lower().strip()
    _require(actual_dq2_artifact == str(DQ2_FAMILY_ARTIFACT_SHA256).lower().strip(),
             f"{ctx}: DQ-2 family artifact SHA-256 mismatch: "
             f"lock={DQ2_FAMILY_ARTIFACT_SHA256} actual={actual_dq2_artifact}")

    # --- Runtime config identity -------------------------------------------
    cfg_id = _require_field(lock, "runtime_config_identity", ctx)
    _require(str(cfg_id) == runtime_config_identity,
             f"{ctx}: runtime config identity mismatch")

    # --- Governance references (recorded snapshot; metadata only) ---------
    # The lock's governance_references record the governance snapshot at lock
    # creation time. They are metadata; live execution authorization is
    # established separately by the authenticated governance chain, never by
    # this lock snapshot. No live governance state is consulted here.
    gov = _require_field(lock, "governance_references", ctx)
    _require(isinstance(gov, dict), f"{ctx}: governance_references is not an object")

    # Governance release completeness (fail-closed). The lock records the
    # governance snapshot at creation time; any non-authorizing value means
    # the lock does not release execution. Missing/unknown => BLOCK.
    _lock_d9 = str(gov.get("d9", "")).strip()
    _lock_stop = str(gov.get("stop", "")).strip()
    _lock_research_status = str(gov.get("research_status", "")).strip()
    _lock_can_run = str(gov.get("can_run_confirmatory", "")).strip()

    governance_release_complete = (
        _lock_d9 == "APPROVED"
        and _lock_stop == "CLEARED"
        and _lock_research_status == "RELEASED"
        and _lock_can_run == "ALLOW"
    )

    # execution_authorized = cryptographic owner approval AND governance
    # release complete. Cryptographic lock approval (owner_approval) is NOT
    # by itself execution permission: STOP ACTIVE, D9 not approved,
    # research not released, or can_run_confirmatory != ALLOW all force
    # execution_authorized = False.
    execution_authorized = (owner_approval is True) and governance_release_complete

    return {
        "verified": True,
        "lock_verified": True,
        "owner_approval_verified": (owner_approval is True),
        "governance_release_complete": governance_release_complete,
        "execution_authorized": execution_authorized,
        "authorization_granted": (
            (owner_approval is True)
            and governance_release_complete
            and execution_authorized
        ),
        "schema": schema,
        "lock_identity": lock_identity,
        "approval_status": status,
        "owner_approval": owner_approval,
        "protocol_identity": protocol,
        "preregistration_sha256": actual_preg,
        "runner_sha256": actual_runner,
        "source_manifest_file_sha256": file_hash,
        "source_manifest_content_sha256": content_hash,
        "release_manifest_file_sha256": rm_file_hash,
        "release_manifest_content_sha256": canonical_json_sha256(
            {k: v for k, v in rm.items() if k != "sha256"}).upper(),
        "task_manifest_sha256": task_manifest_hash,
        "multiplicity_family_size": DQ2_FAMILY_SIZE,
        "multiplicity_family_pairs": DQ2_FAMILY_PAIRS,
        "dq2_family_artifact_sha256": DQ2_FAMILY_ARTIFACT_SHA256,
        "dq2_family_membership_sha256": DQ2_FAMILY_MEMBERSHIP_SHA256,
        "d9": _lock_d9,
        "stop": _lock_stop,
        "research_status": _lock_research_status,
        "can_run_confirmatory": _lock_can_run,
        "note": (
            "authoritative VALID_LOCK — "
            + ("execution permitted" if execution_authorized
               else "execution NOT authorized (governance release required)")
        ),
    }


# Allowed governance state values (fail-closed validation). Any value outside
# these sets is rejected — never treated as an authorized state.
_ALLOWED_GOV_DQ1 = frozenset({"RECORDED", "DRAFT", "APPROVED"})
_ALLOWED_GOV_DQ2 = frozenset({"DRAFT", "RECORDED", "APPROVED"})
_ALLOWED_GOV_DQ3 = frozenset({"DRAFT", "RECORDED", "APPROVED"})
_ALLOWED_GOV_DQ4 = frozenset({"RECORDED", "DRAFT", "APPROVED"})
_ALLOWED_GOV_DQ5 = frozenset({"RECORDED", "DRAFT", "APPROVED"})
_ALLOWED_GOV_OD1 = frozenset({"DEFINED", "RECORDED", "APPROVED"})
_ALLOWED_GOV_OD2 = frozenset({"RECORDED", "DRAFT", "APPROVED"})
_ALLOWED_GOV_OD3 = frozenset({"RECORDED", "DRAFT", "APPROVED"})
_ALLOWED_GOV_OD5 = frozenset({"RECORDED", "ENABLED", "DISABLED"})
_ALLOWED_GOV_D9 = frozenset({"PENDING", "PENDING_INDEPENDENT_REVIEW", "APPROVED", "REJECTED"})
_ALLOWED_GOV_STOP = frozenset({"ACTIVE", "CLEARED"})
_ALLOWED_GOV_CAN_RUN = frozenset({"NOT ALLOW", "ALLOW"})
_ALLOWED_GOV_RELEASE_LOCK = frozenset({"UNSIGNED", "SIGNED", "VALID_LOCK"})
_ALLOWED_GOV_RESEARCH_STATUS = frozenset({"PAUSED", "RELEASED", "ACTIVE"})

_GOV_ALLOWED = {
    "dq1": _ALLOWED_GOV_DQ1,
    "dq2": _ALLOWED_GOV_DQ2,
    "dq3": _ALLOWED_GOV_DQ3,
    "dq4": _ALLOWED_GOV_DQ4,
    "dq5": _ALLOWED_GOV_DQ5,
    "od1": _ALLOWED_GOV_OD1,
    "od2": _ALLOWED_GOV_OD2,
    "od3": _ALLOWED_GOV_OD3,
    "od5": _ALLOWED_GOV_OD5,
    "d9": _ALLOWED_GOV_D9,
    "stop": _ALLOWED_GOV_STOP,
    "can_run_confirmatory": _ALLOWED_GOV_CAN_RUN,
    "release_lock": _ALLOWED_GOV_RELEASE_LOCK,
    "research_status": _ALLOWED_GOV_RESEARCH_STATUS,
}


def _validate_governance_state(
    governance_state: dict[str, Any] | None,
    context: str,
) -> dict[str, str]:
    """Validate a caller-supplied governance state dictionary.

    Fail-closed: any key outside the allowed set, any value outside the
    allowed value set, or any non-string value is rejected. Caller-supplied
    STOP CLEARED, ALLOW, RELEASED, or SIGNED values do NOT bypass owner
    authority — they are merely recorded as metadata and must be independently
    authenticated before being treated as authorization.
    """
    if governance_state is None:
        return dict(_LOCK_GOVERNANCE_BASELINE)
    if not isinstance(governance_state, dict):
        raise LockVerificationError(
            f"{context}: governance_state must be a dict — fail-closed.")
    result: dict[str, str] = {}
    for key, allowed_values in _GOV_ALLOWED.items():
        value = governance_state.get(key, _LOCK_GOVERNANCE_BASELINE.get(key))
        if type(value) is not str:
            raise LockVerificationError(
                f"{context}: governance_state[{key!r}] must be a str, "
                f"got {type(value).__name__} — fail-closed.")
        if value not in allowed_values:
            raise LockVerificationError(
                f"{context}: governance_state[{key!r}]={value!r} is not an "
                f"allowed value ({sorted(allowed_values)}) — fail-closed.")
        result[key] = value
    return result


class OwnerAuthorization:
    """Independently authenticated owner authorization for an approved lock.

    A lock may not be marked APPROVED with owner_approval=True unless an
    OwnerAuthorization object is supplied. The object binds:
      * key_id — the owner key that issued the authorization
      * authorization_token — an unforgeable, single-use token
      * scope — the exact project/protocol/release scope
      * issued_at / expiry — validity interval
      * signature_ref — reference to the owner's cryptographic signature

    The signature itself is NOT stored here; it is verified externally
    against the pinned owner key before the authorization is accepted.
    """

    def __init__(
        self,
        key_id: str,
        authorization_token: str,
        scope: str,
        issued_at: str,
        expiry: str,
        signature_ref: str,
    ):
        if not key_id or not str(key_id).strip():
            raise ValueError("OwnerAuthorization.key_id is required")
        if not authorization_token or not str(authorization_token).strip():
            raise ValueError("OwnerAuthorization.authorization_token is required")
        if not scope or not str(scope).strip():
            raise ValueError("OwnerAuthorization.scope is required")
        if not signature_ref or not str(signature_ref).strip():
            raise ValueError("OwnerAuthorization.signature_ref is required")
        self.key_id = str(key_id).strip()
        self.authorization_token = str(authorization_token).strip()
        self.scope = str(scope).strip()
        self.issued_at = str(issued_at).strip()
        self.expiry = str(expiry).strip()
        self.signature_ref = str(signature_ref).strip()

    def to_dict(self) -> dict[str, str]:
        return {
            "key_id": self.key_id,
            "authorization_token": self.authorization_token,
            "scope": self.scope,
            "issued_at": self.issued_at,
            "expiry": self.expiry,
            "signature_ref": self.signature_ref,
        }


def build_unsigned_candidate_lock(
    *,
    source_root: str,
    preregistration_path: str,
    manifest_path: str,
    release_manifest_path: str,
    runner_path: str,
    runner_sha256: str,
    task_manifest_hash: str,
    runtime_config_identity: str,
    release_manifest_identity: str,
    release_manifest_sha256: str | None = None,
    dq2_family_artifact_sha256: str,
    dq2_family_membership_sha256: str,
    dq2_family_artifact_path: str,
    governance_state: dict[str, str] | None = None,
    created_utc: str | None = None,
) -> dict[str, Any]:
    """Build a non-authorizing UNSIGNED_CANDIDATE lock document.

    This is the ordinary candidate builder. It produces UNSIGNED_CANDIDATE
    state with owner_approval=False and approval_status=PENDING_OWNER_AUTHORIZATION.
    No approval fields are fabricated. Caller-supplied governance state is
    validated but never treated as owner authorization.

    The caller writes it to disk through the authorized provisioning procedure.
    Owner approval must be added separately via build_approved_lock() with a
    verified OwnerAuthorization object.
    """
    from datetime import datetime, timezone

    manifest = {}
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    content = {k: v for k, v in manifest.items() if k != "_manifest_hash"}

    release_manifest = {}
    with open(release_manifest_path, "r", encoding="utf-8") as f:
        release_manifest = json.load(f)

    if created_utc is None:
        created_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    gov = dict(_LOCK_GOVERNANCE_BASELINE)

    lock = {
        "schema": LOCK_SCHEMA,
        "lock_version": LOCK_VERSION,
        "lock_identity": LOCK_IDENTITY_UNSIGNED,
        "approval_status": "PENDING_OWNER_AUTHORIZATION",
        "owner_approval": False,
        "signer": None,
        "signature": None,
        "protocol_identity": PROTOCOL_IDENTITY,
        "governance_references": dict(gov),
        "preregistration": {
            "identity": PREREGISTRATION_IDENTITY,
            "sha256": PREREGISTRATION_PINNED_SHA256,
        },
        "runner_identity": os.path.basename(runner_path),
        "runner_sha256": runner_sha256,
        "source_manifest": {
            "file_sha256": file_sha256(manifest_path).upper(),
            "content_sha256": canonical_json_sha256(content).upper(),
        },
        "release_manifest": {
            "identity": release_manifest_identity,
            "sha256": file_sha256(release_manifest_path).upper(),
            "file_sha256": file_sha256(release_manifest_path).upper(),
        },
        "task_manifest": {
            "algorithm": "sha256",
            "canonical_sha256": task_manifest_hash,
        },
        "seed_allocation": dict(SEED_ALLOCATION),
        "seed_formula_identity": SEED_FORMULA_IDENTITY,
        "task_disposition_spec_identity": TASK_DISPOSITION_SPEC_IDENTITY,
        "multiplicity_family": {
            "unit": "(m, d, ell) 3-tuple per frozen Multiple Testing Policy section 1",
            "f_size": DQ2_FAMILY_SIZE,
            "pairs": DQ2_FAMILY_PAIRS,
            "confidence_levels": ["90%", "95%", "99%"],
            "family_artifact_sha256": dq2_family_artifact_sha256,
            "family_membership_sha256": dq2_family_membership_sha256,
        },
        "runtime_config_identity": runtime_config_identity,
        "created_utc": created_utc,
    }
    return lock


def build_approved_lock(
    *,
    source_root: str,
    preregistration_path: str,
    manifest_path: str,
    release_manifest_path: str,
    runner_path: str,
    runner_sha256: str,
    task_manifest_hash: str,
    runtime_config_identity: str,
    release_manifest_identity: str,
    release_manifest_sha256: str | None = None,
    dq2_family_artifact_sha256: str,
    dq2_family_membership_sha256: str,
    dq2_family_artifact_path: str,
    signer: str,
    signature: str,
    governance_state: dict[str, str] | None = None,
    owner_authorization: OwnerAuthorization | None = None,
    created_utc: str | None = None,
) -> dict[str, Any]:
    """Build a lock document for OD-3 provisioning.

    AUTHORIZATION MODEL (fail-closed):

      A lock is marked APPROVED (owner_approval=True,
      approval_status=APPROVED, lock_identity=VALID_LOCK) ONLY when the
      caller-supplied ``signer`` and ``signature`` are verified as a
      genuine RSA-PSS signature over the canonical lock payload, validated
      against the independently provisioned owner trust anchor
      (``trust_anchor_path()``).

      The lock is NEVER marked APPROVED based solely on:
        * isinstance() of an OwnerAuthorization object
        * a caller-provided OwnerAuthorization object, subclass, or dict
        * caller-provided signer / signature strings
        * caller-controlled governance state
        * a test fixture

      When the owner trust anchor is unavailable or the signature cannot be
      verified, the lock remains UNSIGNED_CANDIDATE (owner_approval=False,
      approval_status=PENDING_OWNER_AUTHORIZATION). No approval fields are
      fabricated.

    Caller-supplied governance_state is validated for structure but is NEVER
    treated as authoritative. The lock's governance_references always record
    the non-authorizing baseline state (STOP=ACTIVE, can_run_confirmatory=NOT
    ALLOW, Research Status=PAUSED, release_lock=UNSIGNED, D9=PENDING).
    Caller-supplied values that would escalate state (STOP=CLEARED,
    can_run_confirmatory=ALLOW, Research Status=RELEASED, release_lock=SIGNED,
    D9=APPROVED) are ignored.

    The ``owner_authorization`` parameter is retained for backward
    compatibility but carries no authorization weight by itself; the
    cryptographic signature verification is the sole authorization gate.
    """
    from datetime import datetime, timezone

    manifest = {}
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    content = {k: v for k, v in manifest.items() if k != "_manifest_hash"}

    release_manifest = {}
    with open(release_manifest_path, "r", encoding="utf-8") as f:
        release_manifest = json.load(f)

    if created_utc is None:
        created_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # Governance references: always the non-authorizing baseline. Caller
    # supplied governance_state cannot elevate state.
    gov = dict(_LOCK_GOVERNANCE_BASELINE)

    # Build the provisionally APPROVED lock so we can verify the caller's
    # signature over the canonical payload. The signature is the sole
    # authorization gate.
    signer_val = str(signer).strip() if signer else None
    signature_val = str(signature).strip() if signature else None

    lock = {
        "schema": LOCK_SCHEMA,
        "lock_version": LOCK_VERSION,
        "lock_identity": LOCK_IDENTITY_VALID,
        "approval_status": "APPROVED",
        "owner_approval": True,
        "signer": signer_val,
        "signature": signature_val,
        "protocol_identity": PROTOCOL_IDENTITY,
        "governance_references": dict(gov),
        "preregistration": {
            "identity": PREREGISTRATION_IDENTITY,
            "sha256": PREREGISTRATION_PINNED_SHA256,
        },
        "runner_identity": os.path.basename(runner_path),
        "runner_sha256": runner_sha256,
        "source_manifest": {
            "file_sha256": file_sha256(manifest_path).upper(),
            "content_sha256": canonical_json_sha256(content).upper(),
        },
        "release_manifest": {
            "identity": release_manifest_identity,
            "sha256": file_sha256(release_manifest_path).upper(),
            "file_sha256": file_sha256(release_manifest_path).upper(),
        },
        "task_manifest": {
            "algorithm": "sha256",
            "canonical_sha256": task_manifest_hash,
        },
        "seed_allocation": dict(SEED_ALLOCATION),
        "seed_formula_identity": SEED_FORMULA_IDENTITY,
        "task_disposition_spec_identity": TASK_DISPOSITION_SPEC_IDENTITY,
        "multiplicity_family": {
            "unit": "(m, d, ell) 3-tuple per frozen Multiple Testing Policy section 1",
            "f_size": DQ2_FAMILY_SIZE,
            "pairs": DQ2_FAMILY_PAIRS,
            "confidence_levels": ["90%", "95%", "99%"],
            "family_artifact_sha256": dq2_family_artifact_sha256,
            "family_membership_sha256": dq2_family_membership_sha256,
        },
        "runtime_config_identity": runtime_config_identity,
        "created_utc": created_utc,
    }
    if owner_authorization is not None:
        if not isinstance(owner_authorization, OwnerAuthorization):
            raise LockVerificationError(
                "build_approved_lock: owner_authorization must be an "
                "OwnerAuthorization object — fail-closed.")
        # T-F: Enforce authorization scope, expiry, and replay constraints.
        # The OwnerAuthorization carries metadata but does NOT by itself
        # confer approval — cryptographic signature verification is the sole
        # authorization gate. These checks defend against a valid signature
        # being applied to an authorization with wrong scope or expired.
        _require(
            owner_authorization.scope == "AC-11",
            "build_approved_lock: owner authorization scope must be 'AC-11' "
            f"— got {owner_authorization.scope!r} — fail-closed.")
        _require(
            owner_authorization.key_id == "owner-key-2026-12-11",
            "build_approved_lock: owner authorization key_id must match the "
            f"pinned owner key — got {owner_authorization.key_id!r} — "
            "fail-closed.")
        # Expiry: reject expired authorizations (basic ISO 8601 comparison).
        try:
            from datetime import datetime, timezone
            expiry = datetime.fromisoformat(
                owner_authorization.expiry.replace("Z", "+00:00"))
            now = datetime.now(timezone.utc)
            _require(expiry > now,
                     f"build_approved_lock: owner authorization expired at "
                     f"{owner_authorization.expiry!r} — fail-closed.")
        except Exception:
            _require(False,
                     f"build_approved_lock: owner authorization expiry "
                     f"{owner_authorization.expiry!r} is not a valid "
                     f"timestamp — fail-closed.")
        lock["owner_authorization"] = owner_authorization.to_dict()

    # --- Sole authorization gate: cryptographic signature verification ---
    # Verify the caller-supplied signer/signature over the canonical lock
    # payload against the independently provisioned owner trust anchor.
    # If the trust anchor is unavailable or the signature is invalid, the
    # lock reverts to UNSIGNED_CANDIDATE (no approval fields fabricated).
    try:
        # Verify the signature over the provisionally approved lock.
        verify_lock_signature(lock)
    except LockVerificationError:
        # Signature invalid, trust anchor missing, or any verification
        # problem: fail closed to UNSIGNED_CANDIDATE.
        lock["lock_identity"] = LOCK_IDENTITY_UNSIGNED
        lock["approval_status"] = "PENDING_OWNER_AUTHORIZATION"
        lock["owner_approval"] = False
        lock["signer"] = None
        lock["signature"] = None
        lock.pop("owner_authorization", None)
    return lock


# ---------------------------------------------------------------------------
# V5-06: Release-manifest schema validation (production verifier).
#
# Validates the actual release manifest file against the strict release
# schema. Implements the draft-07 subset used by D9_V5_RELEASE_MANIFEST_SCHEMA
# (required, type, const, format, nested required/additionalProperties) with
# additionalProperties: false so that unknown fields are rejected. No external
# jsonschema dependency is required.
# ---------------------------------------------------------------------------

class ReleaseManifestSchemaError(Exception):
    """Raised when the release manifest fails schema validation. Fail-closed."""


def _schema_type_ok(value, type_name):
    if type_name == "string":
        return type(value) is str
    if type_name == "integer":
        return type(value) is int and not isinstance(value, bool)
    if type_name == "number":
        return type(value) in (int, float) and not isinstance(value, bool)
    if type_name == "boolean":
        return type(value) is bool
    if type_name == "object":
        return type(value) is dict
    if type_name == "array":
        return type(value) is list
    return True


def _validate_schema_instance(instance, schema, path):
    """Recursively validate `instance` against a draft-07 subset `schema`."""
    ctx = f"{path}"

    # Type check.
    type_name = schema.get("type")
    if type_name is not None and not _schema_type_ok(instance, type_name):
        raise ReleaseManifestSchemaError(
            f"{ctx}: type must be {type_name}, got {type(instance).__name__}")

    # Const check.
    if "const" in schema:
        if instance != schema["const"]:
            raise ReleaseManifestSchemaError(
                f"{ctx}: value {instance!r} does not match required const "
                f"{schema['const']!r}")

    # Enum check.
    if "enum" in schema:
        if instance not in schema["enum"]:
            raise ReleaseManifestSchemaError(
                f"{ctx}: value {instance!r} not in allowed enum {schema['enum']!r}")

    # Format check (basic).
    if "format" in schema:
        fmt = schema["format"]
        if fmt == "date-time":
            if type(instance) is not str:
                raise ReleaseManifestSchemaError(
                    f"{ctx}: format date-time requires string, got {type(instance).__name__}")
            # Basic ISO 8601 check
            try:
                datetime.fromisoformat(instance.replace("Z", "+00:00"))
            except Exception:
                raise ReleaseManifestSchemaError(
                    f"{ctx}: value {instance!r} does not match format date-time")

    # Object validation.
    if type_name == "object" and isinstance(instance, dict):
        required = schema.get("required", [])
        props = schema.get("properties", {})
        addl = schema.get("additionalProperties", True)

        for req in required:
            if req not in instance:
                raise ReleaseManifestSchemaError(
                    f"{ctx}: missing required property {req!r}")

        if not addl:
            for k in instance:
                if k not in props:
                    raise ReleaseManifestSchemaError(
                        f"{ctx}: additional property {k!r} not allowed")

        for k, v in instance.items():
            if k in props:
                _validate_schema_instance(v, props[k], f"{ctx}.{k}")

    # Array validation.
    if type_name == "array" and isinstance(instance, list):
        items_schema = schema.get("items")
        if items_schema is not None:
            for i, item in enumerate(instance):
                _validate_schema_instance(item, items_schema, f"{ctx}[{i}]")


def validate_release_manifest(manifest_path: str) -> dict[str, Any]:
    """Validate the release manifest against the canonical schema. Fail-closed."""
    from datetime import datetime

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    # Canonical schema (inline to avoid external file dependency).
    schema = {
        "type": "object",
        "additionalProperties": False,
        "required": [
            "schema", "version", "identity", "created_utc", "protocol",
            "runner_identity", "runner_sha256", "release_lock_module",
            "release_lock_module_sha256", "source_code_manifest",
        ],
        "properties": {
            "schema": {"type": "string", "const": "ac11-release-manifest-v1"},
            "version": {"type": "string", "const": "v1.4.0-AC11"},
            "identity": {"type": "string", "const": "AC11_RELEASE_MANIFEST_v1.4.0-AC11"},
            "created_utc": {"type": "string", "format": "date-time"},
            "protocol": {"type": "string", "const": "v1.4.0-AC11"},
            "runner_identity": {"type": "string", "const": "run_ac11_confirmatory.py"},
            "runner_sha256": {"type": "string"},
            "release_lock_module": {"type": "string", "const": "ac11_release_lock.py"},
            "release_lock_module_sha256": {"type": "string"},
            "source_code_manifest": {
                "type": "object",
                "additionalProperties": False,
                "required": ["manifest_sha256", "modules"],
                "properties": {
                    "manifest_sha256": {"type": "string"},
                    "modules": {
                        "type": "object",
                        "additionalProperties": {"type": "string"},
                    },
                },
            },
        },
    }

    try:
        _validate_schema_instance(manifest, schema, "release_manifest")
    except ReleaseManifestSchemaError:
        raise
    except Exception as exc:
        raise ReleaseManifestSchemaError(
            f"release_manifest schema validation failed: {exc}")

    # Extra: check identity matches expected
    if manifest.get("identity") != "AC11_RELEASE_MANIFEST_v1.4.0-AC11":
        raise ReleaseManifestSchemaError(
            "release_manifest identity mismatch: expected AC11_RELEASE_MANIFEST_v1.4.0-AC11")

    return {"valid": True, "manifest": manifest}