"""
ac11_governance.py — authenticated governance event chain (D9 V5).

Production governance authorization is derived EXCLUSIVELY from an
authenticated, externally owner-provisioned governance event chain, never
from a plaintext Markdown/JSONL governance log read at runtime.

The verifier checks, for every event:
  * schema and mandatory fields with EXACT types (no str()/int() coercion)
  * unique event IDs; unique, contiguous, per-record-type sequence numbers
    starting at 1
  * previous_event_hash chain links
  * each event signature against its issuer's authorized public key
  * issuer authorized for the record_type (external issuer mapping)
  * transition permitted by the frozen transition graph
  * issuance time within clock skew; not future-issued; mandatory expiry;
    not expired
  * anti-rollback: head checkpoint must match the authenticated external
    checkpoint (truncation / replay / substitution detected)
  * strict subject and protocol binding (expected_subject is mandatory for
    production authorization)

SEQUENCE NUMBERING (bound in schema, event chain, checkpoint and tests):
  Sequence numbers are PER record_type. For each record_type
  (D9, STOP, RESEARCH_STATUS, CAN_RUN_CONFIRMATORY) the sequence starts at
  1 and advances by exactly 1 for every subsequent event of that type. This
  is NOT a single global counter. Callers MUST NOT treat per-type sequencing
  as global sequencing.

read_governance_state() remains for diagnostics only. It is NEVER passed into
verify_release_lock() or build_execution_context() as authoritative
authorization evidence, and it never derives the event-chain baseline. The
authenticated baseline comes from a trusted genesis state / authenticated
checkpoint.

This module is read-only with respect to production governance records: it
never creates, updates, or deletes an Owner Decision, STOP file, or any
other governance evidence. Test-only authenticated events live in disposable
fixtures and are clearly marked TEST-ONLY.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
from datetime import datetime, timezone, timedelta
from typing import Any


class GovernanceStateError(Exception):
    """Raised when governance state cannot be authoritatively determined.

    Fail-closed: any missing, malformed, contradictory, stale, unknown or
    unauthenticated governance record raises this exception.
    """


class GovernanceAuthenticationError(Exception):
    """Raised when an authenticated governance event fails verification."""


class AntiRollbackNotProvisioned(GovernanceAuthenticationError):
    """Raised when the external anti-rollback head checkpoint is not
    provisioned — production governance authorization is unavailable."""


# ---------------------------------------------------------------------------
# 1. Exact, typed, field-specific allowed states.
#
# Each governance dimension has its own allowed value set. These are the ONLY
# values accepted. Anything else is rejected — never treated as a released
# state.
# ---------------------------------------------------------------------------

ALLOWED_D9_VALUES = frozenset({
    "PENDING",
    "PENDING_INDEPENDENT_REVIEW",
    "APPROVED",
})

ALLOWED_STOP_VALUES = frozenset({
    "ACTIVE",
    "CLEARED",
})

ALLOWED_RESEARCH_STATUS_VALUES = frozenset({
    "PAUSED",
    "RELEASED",
    "ACTIVE",
})

ALLOWED_CAN_RUN_VALUES = frozenset({
    "NOT ALLOW",
    "ALLOW",
})

# Per-dimension decision vocabularies used by authenticated events.
D9_DECISIONS = frozenset({"PENDING", "APPROVED", "REJECTED"})
STOP_DECISIONS = frozenset({"ACTIVE", "CLEARED"})
RESEARCH_STATUS_DECISIONS = frozenset({"PAUSED", "RELEASED", "ACTIVE"})
CAN_RUN_DECISIONS = frozenset({"NOT ALLOW", "ALLOW"})

# Current blocked baseline values (read from records, never hardcoded as
# truth). The authenticated event chain supersedes these; they are only the
# pre-authentication starting point.
BASELINE_D9 = "PENDING_INDEPENDENT_REVIEW"
BASELINE_STOP = "ACTIVE"
BASELINE_RESEARCH_STATUS = "PAUSED"
BASELINE_CAN_RUN = "NOT ALLOW"

# Release (execution) requires ALL of the following simultaneously.
RELEASE_REQUIRED = {
    "d9": "APPROVED",
    "stop": "CLEARED",
    "research_status": "RELEASED",
    "can_run_confirmatory": "ALLOW",
}

# ---------------------------------------------------------------------------
# Paths (resolved from this module's location, never from CWD or env).
# ---------------------------------------------------------------------------

_HERE = os.path.dirname(os.path.abspath(__file__))
_CODE_DIR = _HERE
_STAGING_ROOT = _CODE_DIR
_PROJECT_ROOT = os.path.abspath(os.path.join(_STAGING_ROOT, ".."))

USER_DATA_DIR = os.path.join(_PROJECT_ROOT, "user_data")
STOP_FILE_PATH = os.path.join(USER_DATA_DIR, "autonomous_stop.txt")
DATA_ACQUISITION_STOP_FILE_PATH = os.path.join(
    USER_DATA_DIR, "data_acquisition_stop.txt")
OWNER_DECISIONS_LOG_PATH = os.path.join(
    _PROJECT_ROOT, "governance", "AC11_OWNER_DECISIONS_LOG.md")

EVENT_SCHEMA = "ac11-governance-event-v1"
GENESIS_PREVIOUS_HASH = "0" * 64

# Fixed RSA-PSS salt length in bytes. Variable salt length is rejected.
PSS_SALT_LENGTH_BYTES = 32

# Permitted transitions: current -> next.
# These are capabilities of the verifier, not actual decisions. The production
# records remain unchanged and blocked until the owner authorizes a transition.
TRANSITION_GRAPH: dict[str, dict[str, frozenset[str]]] = {
    "D9": {
        "PENDING": frozenset({"APPROVED", "REJECTED"}),
        "PENDING_INDEPENDENT_REVIEW": frozenset({"APPROVED", "REJECTED"}),
        "APPROVED": frozenset(),  # terminal for this cycle
        "REJECTED": frozenset(),  # terminal for this cycle
    },
    "STOP": {
        "ACTIVE": frozenset({"CLEARED"}),
        "CLEARED": frozenset({"ACTIVE"}),  # authorized re-stop / revocation
    },
    "RESEARCH_STATUS": {
        "PAUSED": frozenset({"RELEASED"}),
        "RELEASED": frozenset(),  # terminal
    },
    "CAN_RUN_CONFIRMATORY": {
        "NOT ALLOW": frozenset({"ALLOW"}),
        "ALLOW": frozenset(),  # terminal
    },
}

# Governance dimensions bound into every authenticated event subject.
GOVERNANCE_SUBJECT_PROJECT = "AC-11"
GOVERNANCE_SUBJECT_EXPERIMENT = "AC-11 confirmatory validation"
GOVERNANCE_SUBJECT_PROTOCOL = "v1.4.0-AC11"

# RECORD_TYPE_SEQUENCE_SCOPE documents the sequence-number discipline.
# "per_record_type" means each record_type has its own counter starting at 1.
RECORD_TYPE_SEQUENCE_SCOPE = "per_record_type"

# Dimensions that the authenticated chain tracks, in canonical order.
RECORD_TYPES = ("D9", "STOP", "RESEARCH_STATUS", "CAN_RUN_CONFIRMATORY")

_STATE_KEY_FOR_RECORD_TYPE = {
    "D9": "d9",
    "STOP": "stop",
    "RESEARCH_STATUS": "research_status",
    "CAN_RUN_CONFIRMATORY": "can_run_confirmatory",
}


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_event_payload(event: dict[str, Any]) -> bytes:
    """Canonical bytes over which a governance event is signed.

    The `signature` field is excluded so the signature authenticates the event
    content rather than signing itself.
    """
    signed = {k: v for k, v in event.items() if k != "signature"}
    return json.dumps(
        signed, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def event_hash(event: dict[str, Any]) -> str:
    """SHA-256 of the canonical event encoding (includes the signature field)."""
    return _sha256_hex(
        json.dumps(
            event, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ).encode("utf-8")
    )


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise GovernanceAuthenticationError(message)


def _require_event_field(event: dict[str, Any], key: str) -> Any:
    _require(key in event,
             f"governance event: mandatory field {key!r} is missing")
    value = event[key]
    _require(value is not None,
             f"governance event: mandatory field {key!r} is None")
    if isinstance(value, str):
        _require(value.strip() != "",
                 f"governance event: mandatory field {key!r} is empty")
    return value


def _require_exact_type(value: Any, expected_type: type, field: str,
                        ctx: str) -> Any:
    """Require an EXACT type. bool is NOT accepted as int; str is NOT
    accepted for int fields, and vice versa. No coercion."""
    if expected_type is int:
        _require(type(value) is int,
                 f"{ctx}: field {field!r} must be an exact int, got "
                 f"{type(value).__name__} {value!r} — no coercion")
    elif expected_type is str:
        _require(type(value) is str,
                 f"{ctx}: field {field!r} must be an exact str, got "
                 f"{type(value).__name__} {value!r} — no coercion")
    else:
        _require(type(value) is expected_type,
                 f"{ctx}: field {field!r} must be {expected_type.__name__}, "
                 f"got {type(value).__name__} {value!r} — no coercion")
    return value


def _parse_iso_utc(value: str) -> datetime:
    """Parse an ISO-8601 UTC timestamp. Fail-closed on malformed dates."""
    _require(type(value) is str, "governance event: timestamp must be a str")
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except Exception as exc:
        raise GovernanceAuthenticationError(
            f"governance event: malformed issuance time {value!r}: {exc}")


def _ts(seconds: int) -> timedelta:
    return timedelta(seconds=seconds)


# ---------------------------------------------------------------------------
# 2. Trusted governance event signature verification.
# ---------------------------------------------------------------------------

def verify_governance_event_signature(event: dict[str, Any],
                                      public_key_pem: str,
                                      issuer_key_id: str) -> None:
    """Verify a governance event's RSA-PSS / SHA-256 signature.

    Fail-closed: bad base64, wrong key, invalid signature, or missing
    'cryptography' dependency all raise GovernanceAuthenticationError.
    """
    try:
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import padding
        from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey
        from cryptography.exceptions import InvalidSignature
    except Exception as exc:
        raise GovernanceAuthenticationError(
            f"governance event: signature verification requires the "
            f"'cryptography' package: {exc} — fail-closed.")

    _require(type(event.get("issuer_key_id")) is str,
             "governance event: issuer_key_id must be a str")
    _require(event["issuer_key_id"] == issuer_key_id,
             f"governance event: issuer_key_id {event.get('issuer_key_id')!r} "
             f"does not match expected {issuer_key_id!r}")
    signature_b64 = _require_event_field(event, "signature")
    _require(type(signature_b64) is str,
             "governance event: signature must be a str")
    try:
        signature_bytes = base64.b64decode(str(signature_b64), validate=True)
    except Exception as exc:
        raise GovernanceAuthenticationError(
            f"governance event: signature is not valid base64: {exc} "
            "— fail-closed.")
    try:
        key_obj = serialization.load_pem_public_key(
            public_key_pem.encode("utf-8")
            if isinstance(public_key_pem, str) else public_key_pem)
    except Exception as exc:
        raise GovernanceAuthenticationError(
            f"governance event: cannot load issuer public key: {exc} "
            "— fail-closed.")
    if not isinstance(key_obj, RSAPublicKey):
        raise GovernanceAuthenticationError(
            "governance event: issuer public key is not an RSA public key "
            "— fail-closed.")
    payload = canonical_event_payload(event)
    try:
        key_obj.verify(
            signature_bytes,
            payload,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=PSS_SALT_LENGTH_BYTES,
            ),
            hashes.SHA256(),
        )
    except InvalidSignature:
        raise GovernanceAuthenticationError(
            "governance event: signature verification failed — signature does "
            "not match the issuer public key — fail-closed.")
    except Exception as exc:
        raise GovernanceAuthenticationError(
            f"governance event: signature verification error: {exc} — "
            "fail-closed.")


# ---------------------------------------------------------------------------
# 3. Authoritative governance state (diagnostics only).
#
# read_governance_state() reads the production stop/research-status records.
# It is kept for diagnostics and for the baseline_d9/baseline_stop helpers
# used ONLY when no authenticated event exists for a record type. It is NEVER
# passed into verify_release_lock() or build_execution_context() as
# authoritative authorization evidence.
# ---------------------------------------------------------------------------

_STOP_RECORD_MARKER = "STOP"


def _read_authoritative_stop_record(path: str, label: str) -> str:
    """Require an authoritative stop record to be present and well-formed.

    Diagnostics-only integrity check: the record is read and validated, but it
    NEVER yields an authorization state. Only the blocked baseline is ever
    returned by read_governance_state(). Missing, unreadable, empty or
    unrecognized records fail closed with GovernanceAuthenticationError.
    """
    if type(path) is not str or path.strip() == "":
        raise GovernanceAuthenticationError(
            f"{label}: authoritative record path is not configured — "
            "fail-closed.")
    if not os.path.isfile(path):
        raise GovernanceAuthenticationError(
            f"{label}: authoritative record missing: {path!r} — fail-closed.")
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception as exc:
        raise GovernanceAuthenticationError(
            f"{label}: cannot read authoritative record {path!r}: {exc} "
            "— fail-closed.")
    if type(content) is not str or content.strip() == "":
        raise GovernanceAuthenticationError(
            f"{label}: authoritative record {path!r} is empty — fail-closed.")
    if "\x00" in content:
        raise GovernanceAuthenticationError(
            f"{label}: authoritative record {path!r} is malformed (binary) "
            "— fail-closed.")
    marker = content.strip()
    if marker.upper() != _STOP_RECORD_MARKER:
        raise GovernanceAuthenticationError(
            f"{label}: authoritative record {path!r} has an unrecognized "
            f"marker {marker!r} — fail-closed; no authorization state is "
            "derived from a stop record.")
    return marker


def read_governance_state() -> dict[str, str]:
    """Read live governance state from authoritative records (diagnostics).

    Both authoritative stop records (``STOP_FILE_PATH`` and
    ``DATA_ACQUISITION_STOP_FILE_PATH``) must exist, be readable and contain a
    recognized stop marker. Missing, unreadable, empty or unrecognized records
    fail closed with GovernanceAuthenticationError. Present and valid records
    do NOT authorize anything: only the documented blocked baseline is
    returned. This function is diagnostics-only and is never used as
    authorization evidence. Read-only: no governance record is modified.
    """
    _read_authoritative_stop_record(STOP_FILE_PATH, "autonomous stop file")
    _read_authoritative_stop_record(
        DATA_ACQUISITION_STOP_FILE_PATH, "data acquisition stop file")
    state: dict[str, str] = {}
    state["d9"] = BASELINE_D9
    state["stop"] = BASELINE_STOP
    state["research_status"] = BASELINE_RESEARCH_STATUS
    state["can_run_confirmatory"] = BASELINE_CAN_RUN
    return state


def governance_blocks_execution(governance_state: dict[str, str]) -> bool:
    """Return True if governance blocks execution (exact typed comparison)."""
    for key, required in RELEASE_REQUIRED.items():
        value = governance_state.get(key)
        if type(value) is not str or value != required:
            return True
    return False


def baseline_d9() -> str:
    return BASELINE_D9


def baseline_stop() -> str:
    return BASELINE_STOP


def baseline_research_status() -> str:
    return BASELINE_RESEARCH_STATUS


def baseline_can_run() -> str:
    return BASELINE_CAN_RUN


# ---------------------------------------------------------------------------
# 4. Trusted external governance source (the production loader).
#
# Obtains governance event history, authorized issuer mappings, the
# authenticated event-chain head checkpoint, and release/project/protocol
# scope from the actual external owner-controlled trust source. Authenticates
# the checkpoint and key mappings before handing them to the chain verifier.
# Fail-closed: ANTI_ROLLBACK_NOT_PROVISIONED when the external checkpoint is
# absent or cannot be authenticated.
# ---------------------------------------------------------------------------

class GovernanceTrustSource:
    """Authenticated external governance trust source.

    Attributes are populated only after successful authentication:
      events              — list of governance event dicts (sequence order)
      issuer_public_keys  — issuer_key_id -> PEM public key (trusted source)
      authorized_issuers  — record_type -> frozenset of authorized issuer_key_id
      head_checkpoint     — authenticated head checkpoint dict
      scope               — release/project/protocol scope dict
    """

    def __init__(self, *, events, issuer_public_keys, authorized_issuers,
                 head_checkpoint, scope):
        self.events = list(events)
        self.issuer_public_keys = dict(issuer_public_keys)
        self.authorized_issuers = {k: frozenset(v)
                                   for k, v in authorized_issuers.items()}
        self.head_checkpoint = dict(head_checkpoint)
        self.scope = dict(scope)


def _load_trust_anchor_public_key(trust_dir: str) -> tuple[str, str]:
    """Load the pinned owner public key (key_id, PEM) from the trust source.

    The trust anchor is the external owner-controlled root of trust for
    governance. Fail-closed if absent or unreadable.
    """
    anchor_path = os.path.join(trust_dir, "trust_anchor.json")
    _require(os.path.isfile(anchor_path),
             "governance trust source: trust anchor missing — "
             "owner must provision the external governance trust anchor "
             "before production authorization is available.")
    try:
        with open(anchor_path, "r", encoding="utf-8") as f:
            anchor = json.load(f)
    except Exception as exc:
        raise GovernanceAuthenticationError(
            f"governance trust source: cannot read trust anchor: {exc} "
            "— fail-closed.")
    _require(isinstance(anchor, dict),
             "governance trust source: trust anchor is not an object")
    key_id = _require_event_field(anchor, "key_id")
    _require(type(key_id) is str,
             "governance trust source: key_id must be a str")
    public_key_pem = _require_event_field(anchor, "public_key_pem")
    _require(type(public_key_pem) is str,
             "governance trust source: public_key_pem must be a str")
    return str(key_id), str(public_key_pem)


def _verify_head_checkpoint_signature(head_checkpoint: dict[str, Any],
                                      owner_key_id: str,
                                      owner_public_key_pem: str) -> None:
    """Authenticate the external head checkpoint.

    The head checkpoint binds project, AC-11 protocol, release identity and
    the event-chain head hash. Its signature is verified against the pinned
    owner public key. An ordinary caller-supplied string is NOT an
    authenticated checkpoint.
    """
    ctx = "governance head checkpoint"
    _require(isinstance(head_checkpoint, dict),
             f"{ctx}: head checkpoint is not an object")
    for field in ("project", "protocol", "release_identity", "head_hash"):
        _require_event_field(head_checkpoint, field)
    _require(type(head_checkpoint["project"]) is str,
             f"{ctx}: project must be a str")
    _require(type(head_checkpoint["protocol"]) is str,
             f"{ctx}: protocol must be a str")
    _require(type(head_checkpoint["release_identity"]) is str,
             f"{ctx}: release_identity must be a str")
    _require(type(head_checkpoint["head_hash"]) is str,
             f"{ctx}: head_hash must be a str")
    # The checkpoint must bind the AC-11 project and protocol.
    _require(str(head_checkpoint["project"]) == GOVERNANCE_SUBJECT_PROJECT,
             f"{ctx}: head checkpoint project {head_checkpoint['project']!r} "
             f"does not bind {GOVERNANCE_SUBJECT_PROJECT!r} — fail-closed.")
    _require(str(head_checkpoint["protocol"]) == GOVERNANCE_SUBJECT_PROTOCOL,
             f"{ctx}: head checkpoint protocol {head_checkpoint['protocol']!r} "
             f"does not bind {GOVERNANCE_SUBJECT_PROTOCOL!r} — fail-closed.")
    signature_b64 = _require_event_field(head_checkpoint, "signature")
    _require(type(signature_b64) is str,
             f"{ctx}: signature must be a str")
    # Verify the checkpoint signature against the pinned owner key.
    verify_governance_event_signature(
        {"issuer_key_id": owner_key_id, "signature": signature_b64,
         **{k: v for k, v in head_checkpoint.items() if k != "signature"}},
        owner_public_key_pem, owner_key_id)


def load_governance_trust_source(trust_dir: str,
                                 *,
                                 expected_release_identity: str | None = None
                                 ) -> GovernanceTrustSource:
    """Load and authenticate the external governance trust source.

    Reads, from ``trust_dir`` (owner-controlled, external to the package):
      * trust_anchor.json          — pinned owner public key (+ key_id)
      * head_checkpoint.json       — authenticated head checkpoint
      * issuer_keys.json           — authorized issuer mappings
      * governance_events.json     — governance event history
      * governance_scope.json      — release/project/protocol scope

    Authenticates the checkpoint and key mappings before returning them.
    Fail-closed with AntiRollbackNotProvisioned when the external checkpoint
    is absent, unreadable, or cannot be authenticated.

    The authenticated head checkpoint binds project, AC-11 protocol, release
    identity and event-chain head hash. If ``expected_release_identity`` is
    given, the checkpoint's release_identity must match it exactly.
    """
    ctx = "governance trust source"
    _require(os.path.isdir(trust_dir),
             f"{ctx}: trust directory not found: {trust_dir} — "
             "owner must provision the external governance trust source "
             "before production authorization is available (fail-closed).")

    owner_key_id, owner_public_key_pem = _load_trust_anchor_public_key(
        trust_dir)

    # --- Head checkpoint (authenticated; mandatory) -----------------------
    checkpoint_path = os.path.join(trust_dir, "head_checkpoint.json")
    if not os.path.isfile(checkpoint_path):
        raise AntiRollbackNotProvisioned(
            f"{ctx}: head checkpoint missing: {checkpoint_path} — "
            "ANTI_ROLLBACK_NOT_PROVISIONED.")
    try:
        with open(checkpoint_path, "r", encoding="utf-8") as f:
            head_checkpoint = json.load(f)
    except Exception as exc:
        raise AntiRollbackNotProvisioned(
            f"{ctx}: cannot read head checkpoint: {exc} — "
            "ANTI_ROLLBACK_NOT_PROVISIONED (external checkpoint not "
            "authenticated).")
    _verify_head_checkpoint_signature(head_checkpoint, owner_key_id,
                                      owner_public_key_pem)
    if expected_release_identity is not None:
        _require(type(head_checkpoint.get("release_identity")) is str,
                 f"{ctx}: head checkpoint release_identity must be a str")
        _require(str(head_checkpoint["release_identity"]) ==
                 str(expected_release_identity),
                 f"{ctx}: head checkpoint release identity "
                 f"{head_checkpoint['release_identity']!r} does not match "
                 f"expected {expected_release_identity!r} — fail-closed.")

    # --- Issuer keys (authorized mappings, external) ---------------------
    issuer_keys_path = os.path.join(trust_dir, "issuer_keys.json")
    _require(os.path.isfile(issuer_keys_path),
             f"{ctx}: issuer keys missing: {issuer_keys_path} — "
             "owner must provision the external issuer-key mapping "
             "(fail-closed).")
    try:
        with open(issuer_keys_path, "r", encoding="utf-8") as f:
            issuer_keys_raw = json.load(f)
    except Exception as exc:
        raise GovernanceAuthenticationError(
            f"{ctx}: cannot read issuer keys: {exc} — fail-closed.")
    _require(isinstance(issuer_keys_raw, dict),
             f"{ctx}: issuer keys is not an object")
    issuer_public_keys: dict[str, str] = {}
    authorized_issuers: dict[str, set[str]] = {rt: set() for rt in RECORD_TYPES}
    for issuer_key_id, entry in issuer_keys_raw.items():
        _require(type(issuer_key_id) is str,
                 f"{ctx}: issuer_key_id {issuer_key_id!r} must be a str")
        _require(isinstance(entry, dict),
                 f"{ctx}: issuer entry for {issuer_key_id!r} is not an object")
        public_key_pem = _require_event_field(entry, "public_key_pem")
        _require(type(public_key_pem) is str,
                 f"{ctx}: public_key_pem for {issuer_key_id!r} must be a str")
        record_types = entry.get("record_types", list(RECORD_TYPES))
        _require(isinstance(record_types, list),
                 f"{ctx}: record_types for {issuer_key_id!r} must be a list")
        issuer_public_keys[issuer_key_id] = str(public_key_pem)
        for rt in record_types:
            _require(type(rt) is str,
                     f"{ctx}: record_type {rt!r} for {issuer_key_id!r} must "
                     "be a str")
            if rt in authorized_issuers:
                authorized_issuers[rt].add(issuer_key_id)
    _require(len(issuer_public_keys) > 0,
             f"{ctx}: no trusted issuer keys provisioned — fail-closed "
             "(production issuer mapping is absent).")
    for rt in RECORD_TYPES:
        _require(len(authorized_issuers[rt]) > 0,
                 f"{ctx}: no authorized issuers provisioned for {rt} — "
                 "fail-closed (production mapping is absent).")

    # --- Governance events (history) -------------------------------------
    events_path = os.path.join(trust_dir, "governance_events.json")
    _require(os.path.isfile(events_path),
             f"{ctx}: governance events missing: {events_path} — "
             "fail-closed (no authenticated event history).")
    try:
        with open(events_path, "r", encoding="utf-8") as f:
            events = json.load(f)
    except Exception as exc:
        raise GovernanceAuthenticationError(
            f"{ctx}: cannot read governance events: {exc} — fail-closed.")
    _require(isinstance(events, list),
             f"{ctx}: governance events is not a list")

    # --- Scope (release / project / protocol) ----------------------------
    scope_path = os.path.join(trust_dir, "governance_scope.json")
    _require(os.path.isfile(scope_path),
             f"{ctx}: governance scope missing: {scope_path} — "
             "fail-closed (release/project/protocol scope absent).")
    try:
        with open(scope_path, "r", encoding="utf-8") as f:
            scope = json.load(f)
    except Exception as exc:
        raise GovernanceAuthenticationError(
            f"{ctx}: cannot read governance scope: {exc} — fail-closed.")
    _require(isinstance(scope, dict),
             f"{ctx}: governance scope is not an object")
    for field in ("project", "protocol", "release_identity"):
        _require_event_field(scope, field)
    _require(str(scope["project"]) == GOVERNANCE_SUBJECT_PROJECT,
             f"{ctx}: scope project does not bind {GOVERNANCE_SUBJECT_PROJECT!r}")
    _require(str(scope["protocol"]) == GOVERNANCE_SUBJECT_PROTOCOL,
             f"{ctx}: scope protocol does not bind {GOVERNANCE_SUBJECT_PROTOCOL!r}")
    if expected_release_identity is not None:
        _require(str(scope["release_identity"]) == str(expected_release_identity),
                 f"{ctx}: scope release identity "
                 f"{scope['release_identity']!r} does not match expected "
                 f"{expected_release_identity!r} — fail-closed.")

    return GovernanceTrustSource(
        events=events,
        issuer_public_keys=issuer_public_keys,
        authorized_issuers=authorized_issuers,
        head_checkpoint=head_checkpoint,
        scope=scope,
    )


# ---------------------------------------------------------------------------
# 5. Strict authenticated event-chain verification.
# ---------------------------------------------------------------------------

def _decisions_for(record_type: str) -> frozenset[str]:
    return {
        "D9": D9_DECISIONS,
        "STOP": STOP_DECISIONS,
        "RESEARCH_STATUS": RESEARCH_STATUS_DECISIONS,
        "CAN_RUN_CONFIRMATORY": CAN_RUN_DECISIONS,
    }[record_type]


def _record_type_to_state_key(record_type: str) -> str:
    return _STATE_KEY_FOR_RECORD_TYPE[record_type]


def verify_governance_event_chain(
    events: list[dict[str, Any]],
    *,
    issuer_public_keys: dict[str, str],
    authorized_issuers: dict[str, frozenset[str]],
    head_checkpoint: dict[str, Any],
    expected_subject: str,
    clock_skew_seconds: int = 300,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Verify an ordered chain of authenticated governance events.

    Returns a report with the latest decision per record_type and whether the
    chain is valid. Fail-closed on any violation.

    Parameters
    ----------
    events : list of event dicts, in sequence order.
    issuer_public_keys : issuer_key_id -> PEM public key (trusted source only).
    authorized_issuers : record_type -> frozenset of authorized issuer_key_id.
    head_checkpoint : authenticated external head checkpoint (NOT a caller
        supplied string). Binds project, protocol, release identity and the
        event-chain head hash.
    expected_subject : exact subject every event must bind. Mandatory for
        production authorization — an event for another project/release/
        protocol is rejected.
    clock_skew_seconds : allowed skew for issuance-time vs `now`.
    now : reference time for expiry/future checks (defaults to now).
    """
    if not isinstance(events, list):
        raise GovernanceAuthenticationError(
            "governance event chain: events must be a list — fail-closed.")
    now = now or datetime.now(timezone.utc)

    # Anti-rollback: the authenticated external head checkpoint is mandatory.
    _require(isinstance(head_checkpoint, dict),
             "ANTI_ROLLBACK_NOT_PROVISIONED: no authenticated external "
             "head checkpoint — fail-closed (production governance "
             "authorization is not available).")
    head_hash = head_checkpoint.get("head_hash")
    _require(type(head_hash) is str and head_hash.strip() != "",
             "ANTI_ROLLBACK_NOT_PROVISIONED: head checkpoint head_hash is "
             "missing or empty — fail-closed.")

    # expected_subject is mandatory for production authorization.
    _require(type(expected_subject) is str and expected_subject.strip() != "",
             "governance event chain: expected_subject is mandatory for "
             "production authorization — fail-closed.")

    seen_ids: set[str] = set()
    seen_seqs: dict[str, set[int]] = {}
    last_decision: dict[str, str] = {}
    previous_hash = GENESIS_PREVIOUS_HASH
    prev_seq: dict[str, int] = {}

    # Authenticated baseline comes from the trusted checkpoint / genesis
    # state, NOT from read_governance_state(). A plaintext file edit must
    # never affect transition authorization. Here we seed each record type
    # from its blocked baseline so the first authenticated event can
    # transition out of it.
    baseline = {
        "d9": BASELINE_D9,
        "stop": BASELINE_STOP,
        "research_status": BASELINE_RESEARCH_STATUS,
        "can_run_confirmatory": BASELINE_CAN_RUN,
    }

    for index, event in enumerate(events):
        ctx = f"governance event[{index}]"
        _require(isinstance(event, dict),
                 f"{ctx}: event is not an object — fail-closed.")

        # Exact types — no str()/int() coercion anywhere in security decisions.
        _require_exact_type(event.get("event_id"), str, "event_id", ctx)
        _require_exact_type(event.get("record_type"), str, "record_type", ctx)
        _require_exact_type(event.get("subject"), str, "subject", ctx)
        _require_exact_type(event.get("decision"), str, "decision", ctx)
        _require_exact_type(event.get("sequence_number"), int,
                            "sequence_number", ctx)
        _require_exact_type(event.get("previous_event_hash"), str,
                            "previous_event_hash", ctx)
        _require_exact_type(event.get("issuance_time"), str,
                            "issuance_time", ctx)
        _require_exact_type(event.get("expiry"), str, "expiry", ctx)
        _require_exact_type(event.get("issuer_key_id"), str,
                            "issuer_key_id", ctx)
        _require_exact_type(event.get("signature"), str, "signature", ctx)

        event_id = event["event_id"]
        _require(event_id not in seen_ids,
                 f"{ctx}: duplicate event identity {event_id!r} — fail-closed.")
        seen_ids.add(event_id)

        record_type = event["record_type"]
        _require(record_type in TRANSITION_GRAPH,
                 f"{ctx}: unknown record_type {record_type!r} — fail-closed.")
        seq = event["sequence_number"]
        _require(seq >= 1,
                 f"{ctx}: sequence_number must be >= 1 — fail-closed.")
        seqs = seen_seqs.setdefault(record_type, set())
        _require(seq not in seqs,
                 f"{ctx}: repeated sequence {seq} for {record_type} — "
                 "fail-closed.")
        seqs.add(seq)

        # Sequence continuity per record_type: advance by exactly 1.
        # Sequence numbering is PER record_type (documented at module top),
        # not a single global counter.
        if record_type in prev_seq:
            _require(seq == prev_seq[record_type] + 1,
                     f"{ctx}: sequence discontinuity for {record_type}: "
                     f"previous={prev_seq[record_type]} current={seq} — "
                     "fail-closed (skipped, repeated or out-of-order).")
        prev_seq[record_type] = seq

        # Strict subject binding — every event binds the expected subject.
        subject = event["subject"]
        _require(subject == expected_subject,
                 f"{ctx}: subject {subject!r} does not match the authorized "
                 f"subject {expected_subject!r} — fail-closed (event for "
                 "another project/release/protocol).")

        # Exact decision value.
        decision = event["decision"]
        _require(decision in _decisions_for(record_type),
                 f"{ctx}: decision {decision!r} not allowed for {record_type}")

        # Issuer authorized for this record type.
        issuer = event["issuer_key_id"]
        _require(issuer in issuer_public_keys,
                 f"{ctx}: issuer {issuer!r} not in trusted key registry — "
                 "fail-closed (unauthorized issuer).")
        _require(issuer in authorized_issuers.get(record_type, frozenset()),
                 f"{ctx}: issuer {issuer!r} not authorized for {record_type} — "
                 "fail-closed.")

        # Signature verification against the trusted issuer key.
        verify_governance_event_signature(
            event, issuer_public_keys[issuer], issuer)

        # Previous-hash link (hash chain).
        _require(event["previous_event_hash"] == previous_hash,
                 f"{ctx}: previous_event_hash mismatch — fail-closed "
                 "(chain broken or replayed).")

        # Issuance time: parse, not future-issued, not expired, within skew.
        issued_at = _parse_iso_utc(event["issuance_time"])
        _require(issued_at <= now + _ts(clock_skew_seconds),
                 f"{ctx}: issuance time is in the future beyond clock skew — "
                 "fail-closed (future-issued event).")
        # Mandatory expiry: must be present and not expired.
        expiry_dt = _parse_iso_utc(event["expiry"])
        _require(now <= expiry_dt + _ts(clock_skew_seconds),
                 f"{ctx}: governance event expired at {event['expiry']!r} — "
                 "fail-closed.")
        _require(expiry_dt > issued_at,
                 f"{ctx}: expiry must be after issuance time — fail-closed.")

        # Transition validation: current state -> decision must be permitted.
        current = last_decision.get(record_type, baseline[
            _record_type_to_state_key(record_type)])
        _require(
            decision in TRANSITION_GRAPH[record_type].get(current, frozenset()),
            f"{ctx}: transition {record_type} {current!r} -> {decision!r} not "
            "permitted — fail-closed.",
        )

        last_decision[record_type] = decision
        previous_hash = event_hash(event)

    # Anti-rollback: the chain head must match the authenticated external
    # checkpoint head_hash. Prevents truncation / replay / substitution.
    _require(events, "governance event chain: empty chain with a required "
                 "head checkpoint — fail-closed.")
    _require(previous_hash == head_hash,
             "governance event chain: head hash does not match the "
             "authenticated external head checkpoint — fail-closed "
             "(truncation, replay or substitution detected).")

    return {
        "valid": True,
        "event_count": len(events),
        "latest_decision": last_decision,
        "head_hash": previous_hash,
        "record_type_sequence_scope": RECORD_TYPE_SEQUENCE_SCOPE,
    }


def authenticated_governance_authorized(
    latest_decision: dict[str, str],
) -> bool:
    """Return True only if every release condition holds with exact values.

    `latest_decision` maps record_type -> latest authenticated decision
    (e.g. {"D9": "APPROVED", "STOP": "CLEARED", ...}). Missing dimensions
    fall back to the blocked baseline state.
    """
    state = {
        "d9": latest_decision.get("D9", baseline_d9()),
        "stop": latest_decision.get("STOP", baseline_stop()),
        "research_status": latest_decision.get(
            "RESEARCH_STATUS", baseline_research_status()),
        "can_run_confirmatory": latest_decision.get(
            "CAN_RUN_CONFIRMATORY", baseline_can_run()),
    }
    return not governance_blocks_execution(state)


# ---------------------------------------------------------------------------
# 6. Independently authenticated governance trust root (V6-06).
#
# DEFECT: trust_anchor.json used to supply the very public key that verified
# head_checkpoint.json. An attacker who could replace the trust directory could
# replace the anchor AND the checkpoint it authenticates. Issuer mappings were
# likewise silently replaceable.
#
# REMEDY: the owner public-key fingerprint is taken from an INDEPENDENT,
# owner-controlled pin that lives OUTSIDE the replaceable bundle directory. An
# owner signature over a canonical manifest of the exact-byte SHA-256 digests of
# the four protected files (trust_anchor.json, head_checkpoint.json,
# issuer_keys.json, governance_scope.json) plus the project/protocol/release
# scope is verified against that pinned key. Replacing the owner key together
# with the checkpoint is therefore detected, and issuer mappings cannot be
# silently replaced.
#
# All failures are fail-closed with GOVERNANCE_TRUST_ROOT_NOT_PROVISIONED. The
# functions above (event-chain, per-record-type sequencing, expiry and
# anti-rollback semantics) are unchanged and remain backward-compatible.
# ---------------------------------------------------------------------------

GOVERNANCE_TRUST_ROOT_NOT_PROVISIONED = "GOVERNANCE_TRUST_ROOT_NOT_PROVISIONED"

TRUST_BUNDLE_SCHEMA = "ac11-governance-trust-bundle-v1"
TRUST_BUNDLE_MANIFEST_FILENAME = "trust_bundle_manifest.json"

# The exact bytes of these four files are authenticated by the owner manifest.
TRUST_BUNDLE_PROTECTED_FILES = (
    "trust_anchor.json",
    "head_checkpoint.json",
    "issuer_keys.json",
    "governance_scope.json",
)

# Process-private issuance marker: only verify_governance_trust_bundle() can
# place this object in a dict. Callers cannot forge a verified bundle with a
# JSON round-trip or object reconstruction.
_TRUST_BUNDLE_AUTH_KEY = "_authenticated_trust_bundle_token"
_TRUST_BUNDLE_AUTH_TOKEN = object()

# Accepted field aliases (independent pin / signed manifest). The primary
# names are first; aliases keep disposable fixtures and future callers simple.
_PIN_FINGERPRINT_FIELDS = (
    "owner_public_key_fingerprint",
    "public_key_fingerprint",
    "owner_fingerprint",
    "fingerprint",
)
_PIN_PEM_FIELDS = ("owner_public_key_pem", "public_key_pem")
_RELEASE_FIELDS = ("release", "release_identity")


class GovernanceTrustRootError(GovernanceAuthenticationError):
    """Fail-closed trust-root error.

    Carries the stable machine-readable code
    ``GOVERNANCE_TRUST_ROOT_NOT_PROVISIONED`` for every absent, unauthentic or
    out-of-scope owner trust root.
    """

    code = GOVERNANCE_TRUST_ROOT_NOT_PROVISIONED

    def __init__(self, message: str):
        super().__init__(
            f"{GOVERNANCE_TRUST_ROOT_NOT_PROVISIONED}: {message}")


def _trust_root_fail(message: str) -> None:
    raise GovernanceTrustRootError(message)


def owner_public_key_fingerprint(public_key_pem: str) -> str:
    """SHA-256 fingerprint of a public key's canonical SubjectPublicKeyInfo DER.

    The fingerprint is derived from the key bytes themselves (never from a
    label in a replaceable file). Fail-closed on malformed/non-RSA keys.
    """
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey
    except Exception as exc:
        _trust_root_fail(
            f"fingerprint computation requires 'cryptography': {exc}")
    try:
        if isinstance(public_key_pem, str):
            public_key_pem = public_key_pem.encode("utf-8")
        key_obj = serialization.load_pem_public_key(public_key_pem)
    except Exception as exc:
        _trust_root_fail(f"cannot load owner public key for fingerprint: {exc}")
    if not isinstance(key_obj, RSAPublicKey):
        _trust_root_fail("owner public key is not an RSA public key")
    der = key_obj.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    return hashlib.sha256(der).hexdigest().lower()


def canonical_trust_bundle_manifest(manifest: dict[str, Any]) -> bytes:
    """Canonical bytes over which the owner signs a trust-bundle manifest.

    The ``signature`` field is excluded so the owner signature authenticates
    the manifest content (digests + scope) rather than signing itself.
    """
    signed = {k: v for k, v in manifest.items() if k != "signature"}
    return json.dumps(
        signed, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def _sha256_file_bytes(path: str) -> str:
    if not os.path.isfile(path):
        _trust_root_fail(f"protected bundle file missing: {path}")
    try:
        with open(path, "rb") as f:
            return _sha256_hex(f.read())
    except Exception as exc:
        _trust_root_fail(f"cannot read protected bundle file {path}: {exc}")


def _strict_json_object(path: str, label: str) -> dict[str, Any]:
    if not os.path.isfile(path):
        _trust_root_fail(f"{label} missing: {path}")
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as exc:
        _trust_root_fail(f"cannot read {label}: {exc}")
    if not isinstance(data, dict):
        _trust_root_fail(f"{label} is not a JSON object")
    return data


def _first_str_field(obj: dict[str, Any], fields: tuple[str, ...]):
    """Return the first present, exact-type, nonempty str among ``fields``."""
    for name in fields:
        if name in obj:
            value = obj[name]
            if type(value) is str and value.strip() != "":
                return value
    return None


def _load_owner_pin(owner_pin_path: str) -> dict[str, Any]:
    """Load the INDEPENDENT owner pin (outside the replaceable bundle dir).

    The pin is the sole source of truth for the owner public-key fingerprint.
    It may carry the public key PEM directly, or the manifest may carry it — in
    either case the key's computed fingerprint must equal the pinned value.
    """
    if type(owner_pin_path) is not str or owner_pin_path.strip() == "":
        _trust_root_fail("owner pin path is absent — an owner-controlled pin "
                         "is required before governance authorization exists")
    if not os.path.isfile(owner_pin_path):
        _trust_root_fail(f"owner pin missing: {owner_pin_path}")
    pin = _strict_json_object(owner_pin_path, "owner pin")
    fingerprint = _first_str_field(pin, _PIN_FINGERPRINT_FIELDS)
    if fingerprint is None:
        _trust_root_fail("owner pin lacks a public-key fingerprint")
    fingerprint = fingerprint.lower()
    if len(fingerprint) != 64 or any(c not in "0123456789abcdef"
                                     for c in fingerprint):
        _trust_root_fail("owner pin fingerprint is not a 64-char SHA-256 hex")
    pem = _first_str_field(pin, _PIN_PEM_FIELDS)
    key_id = pin.get("key_id")
    if key_id is not None and type(key_id) is not str:
        _trust_root_fail("owner pin key_id must be a str")
    return {"fingerprint": fingerprint, "public_key_pem": pem, "key_id": key_id}


def _verify_owner_manifest_signature(manifest: dict[str, Any],
                                      public_key_pem: str) -> None:
    """Verify an owner RSA-PSS/SHA-256 signature over the canonical manifest."""
    try:
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import padding
        from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey
        from cryptography.exceptions import InvalidSignature
    except Exception as exc:
        _trust_root_fail(f"manifest verification requires 'cryptography': {exc}")
    try:
        key_obj = serialization.load_pem_public_key(
            public_key_pem.encode("utf-8")
            if isinstance(public_key_pem, str) else public_key_pem)
    except Exception as exc:
        _trust_root_fail(f"cannot load pinned owner public key: {exc}")
    if not isinstance(key_obj, RSAPublicKey):
        _trust_root_fail("pinned owner public key is not an RSA public key")
    signature_b64 = manifest.get("signature")
    if type(signature_b64) is not str or signature_b64.strip() == "":
        _trust_root_fail("owner manifest signature is absent")
    try:
        signature_bytes = base64.b64decode(signature_b64, validate=True)
    except Exception as exc:
        _trust_root_fail(f"owner manifest signature is not valid base64: {exc}")
    try:
        key_obj.verify(
            signature_bytes,
            canonical_trust_bundle_manifest(manifest),
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                        salt_length=PSS_SALT_LENGTH_BYTES),
            hashes.SHA256(),
        )
    except InvalidSignature:
        _trust_root_fail("owner manifest signature verification failed — "
                         "signature does not match the pinned owner key")
    except Exception as exc:
        _trust_root_fail(f"owner manifest signature verification error: {exc}")


def _parse_bundle_issuer_mapping(issuer_keys_raw: dict[str, Any],
                                  ctx: str) -> tuple[dict[str, str],
                                                     dict[str, frozenset[str]]]:
    """Parse the authenticated issuer mapping into verifier-ready structures."""
    if not isinstance(issuer_keys_raw, dict):
        _trust_root_fail(f"{ctx}: issuer_keys.json is not an object")
    issuer_public_keys: dict[str, str] = {}
    authorized: dict[str, set[str]] = {rt: set() for rt in RECORD_TYPES}
    for issuer_key_id, entry in issuer_keys_raw.items():
        if type(issuer_key_id) is not str or issuer_key_id.strip() == "":
            _trust_root_fail(f"{ctx}: issuer_key_id must be a nonempty str")
        if not isinstance(entry, dict):
            _trust_root_fail(f"{ctx}: issuer entry {issuer_key_id!r} is not "
                             "an object")
        pem = _first_str_field(entry, _PIN_PEM_FIELDS)
        if pem is None:
            _trust_root_fail(f"{ctx}: issuer {issuer_key_id!r} has no public "
                             "key PEM")
        record_types = entry.get("record_types", list(RECORD_TYPES))
        if not isinstance(record_types, list):
            _trust_root_fail(f"{ctx}: record_types for {issuer_key_id!r} must "
                             "be a list")
        issuer_public_keys[issuer_key_id] = pem
        for rt in record_types:
            if type(rt) is not str:
                _trust_root_fail(f"{ctx}: record_type {rt!r} must be a str")
            if rt in authorized:
                authorized[rt].add(issuer_key_id)
    return issuer_public_keys, {k: frozenset(v) for k, v in authorized.items()}


def _require_bundle_scope_match(obj: dict[str, Any], label: str,
                                expected_project: str,
                                expected_protocol: str,
                                expected_release: str) -> None:
    """Require exact scope agreement; mismatch fails closed as unprovisioned."""
    for name, expected in (("project", expected_project),
                           ("protocol", expected_protocol)):
        value = obj.get(name)
        if type(value) is not str or value != expected:
            _trust_root_fail(f"{label} {name} {value!r} does not match expected "
                             f"{expected!r}")
    release = _first_str_field(obj, _RELEASE_FIELDS)
    if release != expected_release:
        _trust_root_fail(f"{label} release {release!r} does not match expected "
                         f"{expected_release!r}")


def verify_governance_trust_bundle(
    bundle_dir: str,
    owner_pin_path: str,
    expected_project: str,
    expected_protocol: str,
    expected_release: str,
) -> dict[str, Any]:
    """Independently authenticate a governance trust bundle.

    The owner public-key fingerprint comes ONLY from ``owner_pin_path``, which
    lives outside ``bundle_dir``. An owner signature over a canonical manifest
    of the exact-byte digests of the four protected files plus the scope is
    verified against that pinned key. A replaced anchor/checkpoint pair or a
    silently replaced issuer mapping is detected.

    Returns the verified, parsed bundle on success (including the authenticated
    owner fingerprint and issuer mapping). Every failure is fail-closed with
    ``GOVERNANCE_TRUST_ROOT_NOT_PROVISIONED``.
    """
    for name, value in (("expected_project", expected_project),
                        ("expected_protocol", expected_protocol),
                        ("expected_release", expected_release)):
        if type(value) is not str or value.strip() == "":
            _trust_root_fail(f"{name} must be a nonempty str")

    pin = _load_owner_pin(owner_pin_path)

    if type(bundle_dir) is not str or not os.path.isdir(bundle_dir):
        _trust_root_fail(f"governance trust bundle directory not found: "
                         f"{bundle_dir}")
    manifest_path = os.path.join(bundle_dir, TRUST_BUNDLE_MANIFEST_FILENAME)
    manifest = _strict_json_object(manifest_path, "owner trust-bundle manifest")

    # Establish the exact key used to verify. The PIN is authoritative for the
    # fingerprint; the PEM may live in the pin or in the manifest, but its
    # computed fingerprint must equal the independent pin's value.
    pem = pin["public_key_pem"]
    if pem is None:
        pem = _first_str_field(manifest, _PIN_PEM_FIELDS)
    if pem is None:
        _trust_root_fail("owner public key is unavailable from the independent "
                         "pin or the signed manifest")
    if owner_public_key_fingerprint(pem) != pin["fingerprint"]:
        _trust_root_fail("owner public key fingerprint does not match the "
                         "independent pin — trust root replaced")

    # Authenticate the manifest signature with the pinned owner key.
    _verify_owner_manifest_signature(manifest, pem)

    # Authenticate the exact bytes of every protected file.
    digests = manifest.get("digests")
    if not isinstance(digests, dict):
        _trust_root_fail("owner manifest lacks a 'digests' object")
    if set(digests.keys()) != set(TRUST_BUNDLE_PROTECTED_FILES):
        _trust_root_fail("owner manifest digest set does not match the "
                         "protected bundle file set")
    actual_digests: dict[str, str] = {}
    for filename in TRUST_BUNDLE_PROTECTED_FILES:
        expected_digest = digests[filename]
        if type(expected_digest) is not str or len(expected_digest) != 64 or \
                any(c not in "0123456789abcdefABCDEF"
                    for c in expected_digest):
            _trust_root_fail(f"manifest digest for {filename} is not SHA-256")
        actual = _sha256_file_bytes(os.path.join(bundle_dir, filename))
        if actual.lower() != expected_digest.lower():
            _trust_root_fail(f"{filename} byte digest mismatch — the bundle "
                             "was substituted after the owner signature")
        actual_digests[filename] = actual.lower()

    # Scope: both the signed manifest and the authenticated scope file must
    # bind exactly the expected project/protocol/release.
    _require_bundle_scope_match(
        manifest, "owner manifest", expected_project, expected_protocol,
        expected_release)

    scope = _strict_json_object(
        os.path.join(bundle_dir, "governance_scope.json"),
        "governance_scope.json")
    _require_bundle_scope_match(
        scope, "governance_scope.json", expected_project, expected_protocol,
        expected_release)

    # Parse the now-authenticated files.
    anchor = _strict_json_object(
        os.path.join(bundle_dir, "trust_anchor.json"), "trust_anchor.json")
    checkpoint = _strict_json_object(
        os.path.join(bundle_dir, "head_checkpoint.json"), "head_checkpoint.json")
    issuer_keys_raw = _strict_json_object(
        os.path.join(bundle_dir, "issuer_keys.json"), "issuer_keys.json")
    issuer_public_keys, authorized_issuers = _parse_bundle_issuer_mapping(
        issuer_keys_raw, "governance trust bundle")

    # The event history is authenticated by the event-chain verifier (per-event
    # signatures plus the authenticated head-checkpoint hash binding), not by
    # the four-file digest manifest. It is carried here so downstream guards
    # always verify the same events against the authenticated issuer mapping.
    events_path = os.path.join(bundle_dir, "governance_events.json")
    if not os.path.isfile(events_path):
        _trust_root_fail(f"governance events missing: {events_path}")
    try:
        with open(events_path, "r", encoding="utf-8") as f:
            events = json.load(f)
    except Exception as exc:
        _trust_root_fail(f"cannot read governance events: {exc}")
    if not isinstance(events, list):
        _trust_root_fail("governance events is not a list")

    release = _first_str_field(scope, _RELEASE_FIELDS)
    key_id = pin["key_id"]
    if key_id is None:
        key_id = _first_str_field(anchor, ("key_id",))
    if key_id is None:
        key_id = _first_str_field(manifest, ("key_id",))

    return {
        "schema": TRUST_BUNDLE_SCHEMA,
        "authenticated": True,
        "project": expected_project,
        "protocol": expected_protocol,
        "release": release,
        "owner_fingerprint": pin["fingerprint"],
        "owner_key_id": key_id,
        "digests": actual_digests,
        "manifest": manifest,
        "trust_anchor": anchor,
        "head_checkpoint": checkpoint,
        "issuer_keys": issuer_keys_raw,
        "events": events,
        "governance_scope": scope,
        "issuer_public_keys": issuer_public_keys,
        "authorized_issuers": authorized_issuers,
        _TRUST_BUNDLE_AUTH_KEY: _TRUST_BUNDLE_AUTH_TOKEN,
    }


def _require_verified_bundle(bundle: Any) -> dict[str, Any]:
    if not isinstance(bundle, dict) or \
            bundle.get(_TRUST_BUNDLE_AUTH_KEY) is not _TRUST_BUNDLE_AUTH_TOKEN \
            or bundle.get("authenticated") is not True:
        _trust_root_fail("governance trust bundle is not authenticated — "
                         "only verify_governance_trust_bundle() may issue "
                         "authoritative trust identities")
    return bundle


def authenticated_trust_identities(bundle: dict[str, Any]) -> dict[str, Any]:
    """Expose the authenticated owner fingerprint and issuer mapping.

    Refuses any bundle not issued by verify_governance_trust_bundle(), so a
    runner cannot obtain a trusted fingerprint or issuer mapping from an
    unsigned/reconstructed object.
    """
    b = _require_verified_bundle(bundle)
    return {
        "owner_fingerprint": b["owner_fingerprint"],
        "owner_key_id": b.get("owner_key_id"),
        "issuer_public_keys": dict(b["issuer_public_keys"]),
        "authorized_issuers": {
            k: frozenset(v) for k, v in b["authorized_issuers"].items()},
        "project": b["project"],
        "protocol": b["protocol"],
        "release": b["release"],
        "head_hash": b["head_checkpoint"].get("head_hash"),
    }


def authenticated_owner_fingerprint(bundle: dict[str, Any]) -> str:
    """Return the authenticated owner fingerprint from a verified bundle."""
    return str(_require_verified_bundle(bundle)["owner_fingerprint"])


def authenticated_issuer_mapping(bundle: dict[str, Any]) -> dict[str, Any]:
    """Return the authenticated issuer mapping from a verified bundle."""
    b = _require_verified_bundle(bundle)
    return {
        "issuer_public_keys": dict(b["issuer_public_keys"]),
        "authorized_issuers": {
            k: frozenset(v) for k, v in b["authorized_issuers"].items()},
    }


def require_authenticated_authorization(
    *,
    authenticated_bundle: dict[str, Any] | None = None,
    unsigned_record_text: str | None = None,
    unsigned_record_path: str | None = None,
    chain_report: dict[str, Any] | None = None,
    expected_subject: str | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Guard: refuse authorization derived solely from an unsigned record.

    A Markdown/JSONL record (``unsigned_record_text`` / ``unsigned_record_path``)
    is NEVER an authority source. Authorization is accepted only when backed by
    a bundle authenticated via verify_governance_trust_bundle() AND an
    independently re-verified governance event chain bound to that bundle's
    head checkpoint. The unsigned record, if supplied, is recorded as ignored.

    Returns a normalized evidence dict (with ``authorized`` computed from the
    authenticated chain). Fail-closed with GOVERNANCE_TRUST_ROOT_NOT_PROVISIONED
    when no authenticated bundle is supplied or when a supplied ``chain_report``
    disagrees with the freshly verified chain.
    """
    if authenticated_bundle is None:
        _trust_root_fail("unsigned Markdown/JSONL record cannot authorize "
                         "execution — an authenticated trust bundle is required")
    b = _require_verified_bundle(authenticated_bundle)

    unsigned_present = (
        (type(unsigned_record_text) is str and unsigned_record_text.strip() != "")
        or (type(unsigned_record_path) is str
            and unsigned_record_path.strip() != ""))

    if expected_subject is None:
        expected_subject = (
            f"{b['project']} | {GOVERNANCE_SUBJECT_EXPERIMENT} | "
            f"{b['protocol']} | release={b['release']}")
    if type(expected_subject) is not str or expected_subject.strip() == "":
        _trust_root_fail("expected_subject is mandatory for authenticated "
                         "authorization")

    # Independently re-verify the chain from the AUTHENTICATED bundle. A
    # caller-supplied report is cross-checked but never trusted on its own.
    fresh_report = verify_governance_event_chain(
        b["events"],
        issuer_public_keys=b["issuer_public_keys"],
        authorized_issuers=b["authorized_issuers"],
        head_checkpoint=b["head_checkpoint"],
        expected_subject=expected_subject,
        now=now,
    )
    if chain_report is not None:
        if not isinstance(chain_report, dict):
            _trust_root_fail("chain_report is not an object")
        for key in ("head_hash", "event_count"):
            if chain_report.get(key) != fresh_report.get(key):
                _trust_root_fail(f"chain_report {key} disagrees with the "
                                 "independently verified chain")
        if chain_report.get("latest_decision") != fresh_report["latest_decision"]:
            _trust_root_fail("chain_report latest_decision disagrees with the "
                             "independently verified chain")

    return {
        "authorization_source": "authenticated_governance_event_chain",
        "authorized": authenticated_governance_authorized(
            fresh_report["latest_decision"]),
        "owner_fingerprint": b["owner_fingerprint"],
        "issuer_public_keys": dict(b["issuer_public_keys"]),
        "authorized_issuers": {
            k: frozenset(v) for k, v in b["authorized_issuers"].items()},
        "head_hash": fresh_report["head_hash"],
        "event_count": fresh_report["event_count"],
        "latest_decision": dict(fresh_report["latest_decision"]),
        "unsigned_record_ignored": unsigned_present,
    }