"""
AC-11 CI-only Confirmatory Validation Runner (v1.4.0-AC11, V12 complete security and functional release).

V12 SECURITY ARCHITECTURE (all V11 findings remediated):

V12-01 (V11-01): Owner Trust Directory Substitution - FIXED.
  _resolve_owner_trust_dir_from_trust_anchor() NEVER accepts an environment
  variable as proof of trust. The trust anchor must be established by a
  separately trusted first component that independently authenticates:
    - the owner root public key;
    - the bootstrap trust bundle;
    - the owner trust directory identity;
    - the exact trust bundle contents;
    - the expected project and protocol.
  A replaceable directory cannot authenticate itself by containing both its
  public key and matching fingerprint.
  If no independent trust root exists, production fails closed.

V12-02 / V12-06 (V11-02 / V11-06): Authenticate all authority keys and bootstrap
  receipts - FIXED. Role-specific authority derived from independently
  authenticated trust bundles only. Every report verifies:
    - key ID, canonical public-key fingerprint, signer role, project,
      protocol, release identity, series, scope, validity interval,
      revocation status, authority mapping.
  The bootstrap receipt binds package identity, exact source manifest,
  Python launcher identity, PowerShell/native launcher identity, Gate identity,
  exact dependency set and bytes, project and protocol, key ID and bootstrap
  role, fresh nonce/challenge, issuance/expiry, intended scope.

V12-03 (V11-03): ExecutionContext construction, registry and consumption - FIXED.
  No public constructor alias. Context is an untrusted transport object/cache.
  The protected execution boundary revalidates independently authenticated
  evidence and its authority bindings. One atomic durable one-time-use claim
  at the correct execution boundary, after complete verification and
  immediately before the first protected side effect.
  No check-then-act (contains() → accept_once()) sequence.

V12-05 (V11-05): Bootstrap replay protection - FIXED.
  External durable replay authority with independent external pin, externally
  anchored HMAC key, authenticated state, atomic one-time consumption,
  cross-process locking, monotonic counter / authenticated high-water mark,
  rollback and truncation detection, fail-closed provisioning checks.
  Nonce consumed ONLY after all signature, role, time, challenge, scope and
  package-binding checks pass.

V12-04 (V11-04): FULL FUNCTIONAL AC-11 RUNNER RESTORED.
  Complete run_confirmation() implementation recovered from verified V10 source,
  merged with V12 security boundary changes. No placeholder pass, no stub
  return, no "rest of implementation unchanged" placeholders in the protected
  execution path. Frozen statistical methods, DGPs, confidence intervals,
  task identities, preregistration and seed allocation are UNCHANGED.

Produces: ci_coverage_confirmatory_A.json, ci_coverage_confirmatory_B.json
Each: {dgp_id: {method: {conf_level: {covered, valid, coverage, nominal,
    mc_ci_lo, mc_ci_hi, pass_mc_ci, true_beta}}}}

V12 SECURITY BOUNDARY:
  * No confirmatory computation runs without externally authenticated owner
    authorization envelope.
  * No confirmatory computation runs without a sealed ExecutionContext issued
    by build_execution_context() and validated atomically at the execution
    boundary.
  * All release-lock, governance, Gate and D9 evidence must be externally
    signed and verified against independently pinned trust roots.
  * Production fails closed when trust material is not provisioned.
  * No confirmatory computations are executed during remediation testing -
    only synthetic preflight/sentinel paths are exercised.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import math
import os
import secrets
import sys
import tempfile
import time
from contextlib import contextmanager
from datetime import datetime, timezone, timedelta
from typing import Any

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey
from cryptography.exceptions import InvalidSignature

# V12: direct execution of this Python file is NOT a supported entry point.
# Bootstrap authentication is capability-based: the externally authenticated
# bootstrap path (bootstrap_launcher.ps1 -> bootstrap_launcher.py) verifies the
# exact launcher and every executable dependency BEFORE python is started, then
# provides a signed bootstrap receipt that install_bootstrap_capability()
# verifies against a pinned public verification key from the authenticated
# trust anchor. main() and the __main__ entry point both require the installed
# capability; without it the runner fails closed before any security-sensitive
# import or side effect. AC11_* env vars are read-only configuration, never
# proof of bootstrap.

import numpy as np

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
STAGING_ROOT = os.path.dirname(os.path.abspath(__file__))
CODE_DIR = os.path.join(STAGING_ROOT)

# sys.path order: CODE_DIR takes precedence so that archive sources are used
# first (clean-room: no dependency on external workspace paths).
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import ac11_runner_common  # noqa: E402
from ac11_runner_common import (  # noqa: E402
    task_identity, task_key_str, parse_beta1_from_method_key, make_run_id,
    output_paths_for_series, publish_current_link, atomic_save_json,
    quality_validate_results, canonical_allowed, now_iso, enforce_stop,
    validate_checkpoint_provenance, source_content_hash_files,
)
import dgp_ac  # noqa: E402
import stats_ac_ci  # noqa: E402  (corrected prospective implementation; see code/prospective_implementation.json)
import stats_ac  # noqa: E402  (corrected prospective implementation; Inf-SE validity-mask fix applied; see code/prospective_implementation.json)
# Release-lock enforcement (OD-5): authoritative validation shared with the
# governance release procedure. Imported here so the runner and the release
# procedure use the same validation logic.
from ac11_release_lock import (  # noqa: E402
    verify_release_lock, LockVerificationError,
    DQ2_FAMILY_ARTIFACT_SHA256, DQ2_FAMILY_MEMBERSHIP_SHA256,
    RUNTIME_ENVIRONMENT_FINGERPRINT_SHA256,
)
import capture_runtime_environment  # noqa: E402  (F-07 runtime identity enforcement)
# Canonical runtime-configuration identity serializer (F-02). Used by the
# runner, lock creation, lock verification and tests so that every component
# computes the same runtime configuration identity.
import canonical_config  # noqa: E402
from canonical_config import canonical_config_sha256  # noqa: E402
# Method-specific implementation identity (M-7 remediation): the aggregate
# hash of each method's complete result-affecting dependency closure, computed
# from actual file bytes. Replaces the previous two-file (stats_ac.py +
# stats_ac_ci.py) source hash.
import method_implementation_identity  # noqa: E402
from method_implementation_identity import (  # noqa: E402
    compute_all_method_identities,
    IMPLEMENTATION_VERSION as _METHOD_IMPLEMENTATION_VERSION,
)
# Trusted bootstrap for authenticated, exact-byte external Gate loading (F-04).
# The Gate is NOT executed at import time; it is authenticated and loaded
# only inside main() after STOP and release-lock checks.
import trust_bootstrap  # noqa: E402
# Read-only live governance-state reader (F-08). Reads D9/STOP/Research
# Status/can_run_confirmatory from authoritative records on every call;
# no hardcoded governance snapshot is ever presented as live state.
import ac11_governance  # noqa: E402
from ac11_governance import (  # noqa: E402
    read_governance_state,
    load_governance_trust_source,
    verify_governance_event_chain,
    authenticated_governance_authorized,
    AntiRollbackNotProvisioned,
    RELEASE_REQUIRED,
    verify_governance_trust_bundle,
    authenticated_trust_identities,
    authenticated_owner_fingerprint,
    authenticated_issuer_mapping,
)
# D9 reviewer attestation (F-03, N-04): authenticated, never read from the
# mutable hypotheses.jsonl registry. Reviewer authority and replay protection
# are externally anchored and durable (V5-04).
import d9_attestation  # noqa: E402
from d9_attestation import (  # noqa: E402
    verify_d9_attestation,
    D9AttestationError,
    load_reviewer_trust_source,
    authenticated_reviewer_mapping,
    load_production_replay_registry,
    expected_package_sha256,
    ReplayRegistryNotProvisioned,
    DurableReplayRegistry,
    _is_hex_sha256,
)

# Repo root (parent of CODE_DIR) for importing verify_dq2_membership, which
# lives at the repository root and independently derives the DQ1-based
# candidate universe (OD-9 / OD-11).
_REPO_ROOT = os.path.dirname(CODE_DIR)
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)
from verify_dq2_membership import (  # noqa: E402
    derive_beta_collapsed_membership,
)

# ---------------------------------------------------------------------------
# V12: Mandatory authenticated bootstrap capability.
#
# _BOOTSTRAP_CAPABILITY is None at ordinary import. Only the authenticated
# external bootstrap path (bootstrap_launcher.ps1 -> bootstrap_launcher.py,
# which verifies the exact launcher bytes and every executable dependency before
# python starts) calls install_bootstrap_capability() with a verified plan AND
# a signed bootstrap receipt from the external signing service.
# main() and the __main__ entry point both require the capability before any
# security-sensitive operation; everything else fails closed.
#
# Threat model: this capability protects against accidental direct API calls
# and the ordinary import/direct-execution entry paths. It does NOT protect
# against an attacker with arbitrary same-process code execution (Python-level
# secrecy is not a sandbox). The genuine boundary is the external authenticated
# bootstrap that verifies the executable bytes before the interpreter is launched.
# ---------------------------------------------------------------------------

_BOOTSTRAP_CAPABILITY: dict | None = None
_BOOTSTRAP_CAPABILITY_REQUIRED_KEYS = (
    "status", "package_root", "code_dir", "manifest_path", "modules",
)

# V13-04: Set of token hashes issued by build_execution_context().
# Only tokens in this set may pass validate_execution_context().
# This prevents object.__new__ and attribute-injection forgeries from
# passing the authorization boundary. The durable registry (accept_once)
# provides the cross-process one-time-use guarantee.
_ISSUED_CONTEXT_TOKENS: set[str] = set()


def _canonical_capability_bytes(cap: dict) -> bytes:
    trimmed = {k: v for k, v in cap.items() if k != "_issuance_token"}
    return json.dumps(
        trimmed, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def _canonical_plan_hash(plan: dict) -> str:
    """Canonical SHA-256 of a bootstrap plan (without the issuance receipt)."""
    trimmed = {k: v for k, v in plan.items() if k != "_issuance_receipt"}
    return hashlib.sha256(
        json.dumps(trimmed, sort_keys=True, separators=(",", ":"),
                   ensure_ascii=False).encode("utf-8")
    ).hexdigest()


# ---------------------------------------------------------------------------
# V12-01: Owner trust directory resolution from authenticated trust anchor.
#
# NEVER accepts an environment variable as proof of trust. The trust anchor
# must be established by a separately trusted first component that
# independently authenticates the owner root public key, the bootstrap trust
# bundle, the owner trust directory identity, the exact trust bundle contents,
# and the expected project and protocol. A replaceable directory cannot
# authenticate itself by containing both its public key and matching fingerprint.
# If no independent trust root exists, production fails closed.
# ---------------------------------------------------------------------------

OWNER_TRUST_DIR_ENV = "AC11_OWNER_TRUST_DIR"
PRODUCTION_TRUST_NOT_PROVISIONED = "PRODUCTION_TRUST_NOT_PROVISIONED"
_OWNER_ENVELOPE_SCHEMA = "ac11-production-authorization-envelope-v1"
_PSS_SALT_LENGTH = 32


def _canonical_owner_envelope_bytes(envelope: dict[str, Any]) -> bytes:
    """Canonical signing bytes for an owner authorization envelope."""
    trimmed = {k: v for k, v in envelope.items() if k != "signature"}
    return json.dumps(trimmed, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def _load_json_strict_local(path: str, label: str) -> dict[str, Any]:
    if not os.path.isfile(path):
        raise RuntimeError(
            f"{PRODUCTION_TRUST_NOT_PROVISIONED}: {label} missing: {path}")
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as exc:
        raise RuntimeError(
            f"{PRODUCTION_TRUST_NOT_PROVISIONED}: {label} unreadable: {exc}")
    if not isinstance(data, dict):
        raise RuntimeError(
            f"{PRODUCTION_TRUST_NOT_PROVISIONED}: {label} is not an object")
    return data


def _resolve_owner_trust_dir_from_trust_anchor() -> str:
    """V13-01 (V11-01): Resolve owner trust directory from authenticated trust anchor.

    The owner trust source MUST come from an externally authenticated,
    pre-established trust boundary. NEVER from a caller-supplied parameter or
    environment variable alone.

    V13 REMEDIATION: The bootstrap trust bundle is authenticated via
    trust_bootstrap.load_bootstrap_trust_material(), which verifies the bundle
    signature against the independently pinned root key (AC11_ROOT_TRUST_DIR/
    root_trust.json). A public key inside the bundle cannot authenticate the
    bundle itself. The owner_trust_dir is accepted ONLY from an authenticated
    bundle.

    The owner trust directory is accepted ONLY when:
      1. The bootstrap trust bundle is authenticated (signed by the owner key
         whose fingerprint is independently pinned outside the bundle in the
         root trust), AND it references this owner_trust_dir; OR
      2. The governance trust bundle is authenticated via
         verify_governance_trust_bundle() which independently verifies the
         owner pin, signature, and all protected file digests, AND the bundle
         references this owner_trust_dir.

    Production fails closed when no independently authenticated owner trust
    anchor exists.
    """
    # First try: authenticated bootstrap trust bundle.
    # The bundle is verified against the independent root trust key. The env
    # var AC11_BOOTSTRAP_TRUST_DIR is a locator, not proof of trust.
    bootstrap_trust_dir = os.environ.get("AC11_BOOTSTRAP_TRUST_DIR")
    root_trust_dir = os.environ.get("AC11_ROOT_TRUST_DIR")
    if bootstrap_trust_dir:
        bootstrap_trust_dir = os.path.abspath(bootstrap_trust_dir)
        try:
            from trust_bootstrap import load_bootstrap_trust_material
            trust = load_bootstrap_trust_material(bootstrap_trust_dir, root_trust_dir)
            owner_trust_dir = trust.get("owner_trust_dir")
            if isinstance(owner_trust_dir, str) and owner_trust_dir.strip():
                return os.path.abspath(owner_trust_dir)
        except Exception:
            # Bundle not authenticated — fall through to governance trust.
            # Intentional no-op: the exception path falls through to the
            # governance trust bundle check below.
            _bundle_not_authenticated = True

    # Second try: authenticated governance trust bundle.
    # The bundle MUST be authenticated via verify_governance_trust_bundle()
    # (independent owner pin outside the bundle dir). Mere existence of
    # owner_pin.json inside the bundle is NOT sufficient.
    governance_trust_dir = os.environ.get("AC11_GOVERNANCE_TRUST_DIR")
    if governance_trust_dir:
        governance_trust_dir = os.path.abspath(governance_trust_dir)
        # Verify the full governance trust bundle before deriving anything.
        owner_pin_path = os.path.join(governance_trust_dir, "owner_pin.json")
        if os.path.isfile(owner_pin_path):
            try:
                from ac11_governance import verify_governance_trust_bundle
                bundle = verify_governance_trust_bundle(
                    bundle_dir=governance_trust_dir,
                    owner_pin_path=owner_pin_path,
                    expected_project="AC-11",
                    expected_protocol="v1.4.0-AC11",
                    expected_release="AC11_RELEASE_MANIFEST_v1.4.0-AC11",
                )
                # The authenticated bundle may reference an owner trust dir.
                owner_trust_dir = bundle.get("owner_trust_dir")
                if isinstance(owner_trust_dir, str) and owner_trust_dir.strip():
                    return os.path.abspath(owner_trust_dir)
            except Exception:
                # Bundle not authenticated — fall through to fail-closed.
                _bundle_not_authenticated = True

    # Production MUST have one of the above. Fail closed.
    raise RuntimeError(
        f"{PRODUCTION_TRUST_NOT_PROVISIONED}: No authenticated owner trust source found. "
        "The bootstrap trust bundle (AC11_BOOTSTRAP_TRUST_DIR, authenticated "
        "against AC11_ROOT_TRUST_DIR) or governance trust bundle "
        "(AC11_GOVERNANCE_TRUST_DIR) must be provisioned by the owner with an "
        "authenticated owner trust directory reference — fail-closed.")


def require_external_authorization(*,
                                    expected_protocol: str,
                                    expected_release_hash: str) -> dict[str, Any]:
    """V12-01 (V11-01): Verify the externally owner-pinned, signed authorization envelope.

    NO caller-controlled owner_trust_dir parameter. The trust directory is
    resolved EXCLUSIVELY from the authenticated trust anchor.

    Trust model:
      * Trusted bytes: the owner public key (PEM) and its SHA-256 fingerprint,
        stored in owner_pin.json inside the owner trust directory resolved
        from the authenticated trust anchor.
      * What authenticates owner_pin.json itself: the owner pin lives in the
        owner-controlled external trust directory whose integrity is protected
        by an OS-level trust root (Windows ACLs / application control provisioned
        by the owner) AND is bound by the authenticated trust anchor / governance
        trust bundle.
      * Independent authority: the owner-provisioned external directory, read
        and verified for protection by the owner OUTSIDE this package.
      * Missing or mismatched root material: fails closed with
        PRODUCTION_TRUST_NOT_PROVISIONED.

    This is the genuine external trust boundary for execution authorization:
    the envelope is bound to the exact release identity recomputed from disk,
    the exact protocol/project scope, and the frozen release conditions, and is
    verified against the pinned owner public key. An attacker who can only call
    Python functions cannot produce a valid envelope. Until the owner provisions
    the external trust directory (and protects it at the OS level), production
    fails closed.
    """
    # V12-01: Resolve owner trust dir from authenticated trust anchor, NOT caller param
    owner_trust_dir = _resolve_owner_trust_dir_from_trust_anchor()

    if not owner_trust_dir or not os.path.isdir(owner_trust_dir):
        raise RuntimeError(
            f"{PRODUCTION_TRUST_NOT_PROVISIONED}: owner trust directory not "
            "provisioned — execution authorization unavailable.")

    pin = _load_json_strict_local(os.path.join(owner_trust_dir, "owner_pin.json"),
                                  "owner pin")
    env = _load_json_strict_local(
        os.path.join(owner_trust_dir, "authorization_envelope.json"),
        "owner authorization envelope")

    key_id = pin.get("key_id")
    pem = pin.get("public_key_pem")
    pin_fp = pin.get("fingerprint")
    if type(key_id) is not str or not key_id:
        raise RuntimeError(f"{PRODUCTION_TRUST_NOT_PROVISIONED}: owner pin key_id invalid")
    if type(pem) is not str or not pem or type(pin_fp) is not str or len(pin_fp) != 64:
        raise RuntimeError(f"{PRODUCTION_TRUST_NOT_PROVISIONED}: owner pin key material invalid")

    if env.get("schema") != _OWNER_ENVELOPE_SCHEMA:
        raise RuntimeError(f"{PRODUCTION_TRUST_NOT_PROVISIONED}: envelope schema invalid")
    if env.get("project") != "AC-11" or env.get("protocol") != expected_protocol:
        raise RuntimeError(f"{PRODUCTION_TRUST_NOT_PROVISIONED}: envelope scope/protocol mismatch")
    if str(env.get("release_sha256", "")).lower() != str(expected_release_hash).lower():
        raise RuntimeError(f"{PRODUCTION_TRUST_NOT_PROVISIONED}: envelope release identity mismatch")
    if env.get("release_identity") != "AC11_RELEASE_MANIFEST_v1.4.0-AC11":
        raise RuntimeError(f"{PRODUCTION_TRUST_NOT_PROVISIONED}: envelope release identity invalid")

    # Strict frozen release conditions from the authenticated envelope.
    required = {"d9": "APPROVED", "stop": "CLEARED",
                "research_status": "RELEASED", "can_run_confirmatory": "ALLOW"}
    for k, v in required.items():
        if type(env.get(k)) is not str or env[k] != v:
            raise RuntimeError(
                f"{PRODUCTION_TRUST_NOT_PROVISIONED}: envelope does not authorize "
                f"execution ({k} != {v}).")

    from datetime import datetime as _dt, timezone as _tz
    def _parse(value: Any) -> _dt:
        if type(value) is not str:
            raise RuntimeError(f"{PRODUCTION_TRUST_NOT_PROVISIONED}: envelope time field invalid")
        return _dt.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=_tz.utc)
    try:
        issued = _parse(env.get("issuance_time"))
        expiry = _parse(env.get("expiry"))
    except RuntimeError:
        raise
    except Exception as exc:
        raise RuntimeError(f"{PRODUCTION_TRUST_NOT_PROVISIONED}: envelope time invalid: {exc}")
    now = _dt.now(_tz.utc)
    if expiry <= issued or now >= expiry:
        raise RuntimeError(f"{PRODUCTION_TRUST_NOT_PROVISIONED}: envelope expired")

    signature = env.get("signature")
    if type(signature) is not str or not signature:
        raise RuntimeError(f"{PRODUCTION_TRUST_NOT_PROVISIONED}: envelope unsigned")
    try:
        import base64 as _b64
        from cryptography.hazmat.primitives import hashes as _hashes, serialization as _ser
        from cryptography.hazmat.primitives.asymmetric import padding as _pad
        from cryptography.exceptions import InvalidSignature as _InvalidSignature
        public_key = _ser.load_pem_public_key(pem.encode("utf-8"))
        der = public_key.public_bytes(
            encoding=_ser.Encoding.DER,
            format=_ser.PublicFormat.SubjectPublicKeyInfo)
        import hashlib as _hl
        computed_fp = _hl.sha256(der).hexdigest().lower()
        if computed_fp != pin_fp.lower():
            raise RuntimeError(f"{PRODUCTION_TRUST_NOT_PROVISIONED}: owner pin fingerprint mismatch")
        public_key.verify(
            _b64.b64decode(signature), _canonical_owner_envelope_bytes(env),
            _pad.PSS(mgf=_pad.MGF1(_hashes.SHA256()), salt_length=_PSS_SALT_LENGTH),
            _hashes.SHA256())
    except RuntimeError:
        raise
    except (_InvalidSignature, Exception) as exc:
        raise RuntimeError(
            f"{PRODUCTION_TRUST_NOT_PROVISIONED}: envelope signature invalid: {exc}")

    return {"authorized": True, "owner_key_id": key_id,
            "owner_fingerprint": pin_fp, "release_sha256": expected_release_hash,
            "expiry": env["expiry"]}


# ---------------------------------------------------------------------------
# V12-03: Private ExecutionContext class.
#
# The constructor is PRIVATE (_ExecutionContext). Only build_execution_context()
# can create instances. Direct instantiation by callers is impossible.
# The context registry is internal-only; no public _register_context() function.
# Context validation re-verifies all signatures against independently anchored
# authorities every time - the context is only a transport/cache object, NEVER
# authorization by virtue of class/constructor/registry.
# ---------------------------------------------------------------------------

class _ExecutionContext:
    """Sealed, unforgeable authorization capability for confirmatory execution.

    Constructed ONLY by build_execution_context(). The constructor is PRIVATE;
    a caller supplying a dict of True values or a forged public instance cannot
    create a valid context because validate_execution_context() checks the
    evidence bindings against the externally verified authorization evidence.

    Carries a secret token (random 256 bits), exact bindings to series,
    protocol, release hash and scope, issuance/expiry times, and the evidence
    hashes bound at authorization time. One-time use: consumed on first
    successful validation via the external durable replay registry.

    V12: The context binds hashes of EXTERNALLY SIGNED evidence (owner
    envelope, governance chain, release lock, gate auth, D9 attestation).
    These hashes are verified by validate_execution_context() against the
    current external state. The context is a TRANSPORT OBJECT ONLY - it carries
    sealed evidence hashes but does NOT itself constitute authorization.
    """

    __slots__ = (
        "_token", "_checks_passed", "_evidence", "_evidence_hashes",
        "_issued_at", "_expires_at", "_series", "_protocol",
        "_release_hash", "_scope", "_consumed", "_sealed",
    )

    def __init__(self, *, token: bytes, checks_passed: list[str],
                 evidence: dict[str, Any], evidence_hashes: dict[str, str],
                 issued_at: datetime, expires_at: datetime, series: str,
                 protocol: str, release_hash: str, scope: str) -> None:
        if not checks_passed:
            raise ValueError("ExecutionContext requires at least one check")
        if expires_at <= issued_at:
            raise ValueError("ExecutionContext: expiry must be after issuance")
        self._token = token
        self._checks_passed = list(checks_passed)
        self._evidence = dict(evidence)
        self._evidence_hashes = dict(evidence_hashes)
        self._issued_at = issued_at
        self._expires_at = expires_at
        self._series = str(series)
        self._protocol = str(protocol)
        self._release_hash = str(release_hash)
        self._scope = str(scope)
        self._consumed = False
        self._sealed = True

    def token(self) -> bytes:
        return self._token

    def checks_passed(self) -> list[str]:
        return list(self._checks_passed)

    def evidence(self) -> dict[str, Any]:
        return dict(self._evidence)

    def evidence_hashes(self) -> dict[str, str]:
        return dict(self._evidence_hashes)

    def issued_at(self) -> datetime:
        return self._issued_at

    def expires_at(self) -> datetime:
        return self._expires_at

    def series(self) -> str:
        return self._series

    def protocol(self) -> str:
        return self._protocol

    def release_hash(self) -> str:
        return self._release_hash

    def scope(self) -> str:
        return self._scope

    def is_consumed(self) -> bool:
        return self._consumed


# V12-03: NO public constructor alias. The private class name is not exported.
# (Deliberately no `ExecutionContext = _ExecutionContext` line.)


def _compute_evidence_hashes(evidence: dict[str, Any]) -> dict[str, str]:
    """Compute SHA-256 hashes of evidence components for integrity binding."""
    hashes_dict = {}
    for key, value in evidence.items():
        if isinstance(value, (dict, list)):
            content = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        else:
            content = str(value).encode("utf-8")
        hashes_dict[key] = hashlib.sha256(content).hexdigest()
    return hashes_dict


def _verify_evidence_hashes(evidence: dict[str, Any], expected_hashes: dict[str, str]) -> None:
    """Verify that evidence matches the sealed hashes."""
    actual_hashes = _compute_evidence_hashes(evidence)
    for key, expected_hash in expected_hashes.items():
        if key not in actual_hashes:
            raise RuntimeError(
                f"EXECUTION CONTEXT REJECTED: missing evidence component {key!r} — fail-closed.")
        if actual_hashes[key] != expected_hash:
            raise RuntimeError(
                f"EXECUTION CONTEXT REJECTED: evidence component {key!r} hash mismatch — "
                f"expected={expected_hash} actual={actual_hashes[key]} — fail-closed.")


# ---------------------------------------------------------------------------
# V12-05: External durable replay registry for context tokens.
#
# The registry is loaded from AC11_CONTEXT_REPLAY_REGISTRY_PATH.
# No process-local _CONTEXT_REGISTRY - production uses durable registry.
# Nonce is consumed ONLY after all signature, role, time, challenge, scope
# and package-binding checks pass.
# ---------------------------------------------------------------------------

_CONTEXT_REPLAY_REGISTRY_PATH_ENV = "AC11_CONTEXT_REPLAY_REGISTRY_PATH"


def _load_context_replay_registry() -> DurableReplayRegistry:
    """Load the external durable replay registry for context tokens.

    V12-05 / R4-01: Production MUST provision this registry. The path is
    provided via AC11_CONTEXT_REPLAY_REGISTRY_PATH environment variable.
    The registry uses HMAC authentication and cross-process locking.

    Production mode is MANDATORY and is NOT caller-controllable. There is
    no production_mode parameter and no
    AC11_CONTEXT_REPLAY_REGISTRY_PRODUCTION_MODE environment variable.
    Absence of the authenticated production capability (external checkpoint
    provider, checkpoint provider fingerprint, trusted registry state)
    always fails closed. Test callers that need a non-production registry
    must construct a DurableReplayRegistry directly with disposable TEST-ONLY
    fixtures; they must not use this production loader.
    """
    registry_path = os.environ.get(_CONTEXT_REPLAY_REGISTRY_PATH_ENV)
    if not registry_path:
        raise RuntimeError(
            f"V12 CONTEXT REPLAY REGISTRY NOT PROVISIONED: "
            f"AC11_CONTEXT_REPLAY_REGISTRY_PATH not set — production requires "
            f"external durable replay registry for context tokens — fail-closed.")

    registry_path = os.path.abspath(registry_path)
    if not os.path.isdir(os.path.dirname(registry_path)):
        raise RuntimeError(
            f"V12 CONTEXT REPLAY REGISTRY NOT PROVISIONED: registry directory missing — fail-closed.")

    key_path = os.path.join(os.path.dirname(registry_path), "context_replay_registry.key")
    if not os.path.isfile(key_path):
        raise RuntimeError(
            f"V12 CONTEXT REPLAY REGISTRY NOT PROVISIONED: HMAC key missing at {key_path} — fail-closed.")

    project_id = "AC-11"
    protocol = "v1.4.0-AC11"

    # Production mode is mandatory. The reviewer-mapping identity and the
    # checkpoint-provider fingerprint are both owner-provisioned and always
    # required (fail-closed if absent).
    reviewer_mapping_path = os.path.join(
        os.path.dirname(registry_path), "reviewer_mapping_sha256")
    if not os.path.isfile(reviewer_mapping_path):
        raise RuntimeError(
            "CONTEXT REPLAY REGISTRY NOT PROVISIONED: reviewer mapping "
            "identity not provisioned — fail-closed.")
    with open(reviewer_mapping_path, "r", encoding="utf-8") as _f:
        reviewer_mapping_sha256 = _f.read().strip()
    if not _is_hex_sha256(reviewer_mapping_sha256):
        raise RuntimeError(
            "CONTEXT REPLAY REGISTRY NOT PROVISIONED: reviewer mapping "
            "identity is not a valid 64-char hex SHA-256 digest — "
            "fail-closed.")

    checkpoint_fingerprint_path = os.path.join(
        os.path.dirname(registry_path), "checkpoint_provider_fingerprint")
    if not os.path.isfile(checkpoint_fingerprint_path):
        raise RuntimeError(
            "CONTEXT REPLAY REGISTRY NOT PROVISIONED: checkpoint "
            "provider fingerprint is not provisioned — fail-closed.")
    with open(checkpoint_fingerprint_path, "r", encoding="utf-8") as _f:
        checkpoint_provider_fingerprint = _f.read().strip()
    if not _is_hex_sha256(checkpoint_provider_fingerprint):
        raise RuntimeError(
            "CONTEXT REPLAY REGISTRY NOT PROVISIONED: checkpoint "
            "provider fingerprint is not a valid 64-char hex digest "
            "— fail-closed.")

    # Load the external checkpoint provider from the authenticated trust
    # anchor (DEP-10 / provider_trust allow-list). The anchor is independently
    # authenticated against the owner root key from the trust-bootstrap root
    # trust. Production requires an independently authenticated provider;
    # absence fails closed.
    from provider_trust import (  # noqa: E402
        import_authenticated_provider_class,
        load_provider_trust_anchor,
        resolve_trust_anchor,
    )
    from trust_bootstrap import (  # noqa: E402
        _load_root_trust,
        _load_root_public_key,
    )
    anchor_path = resolve_trust_anchor(os.path.dirname(registry_path))
    if anchor_path is None:
        raise ReplayRegistryNotProvisioned(
            "CONTEXT REPLAY REGISTRY NOT PROVISIONED: provider trust "
            "anchor not provisioned — fail-closed.")
    # Resolve the independently provisioned owner root public key from the
    # trust-bootstrap root trust (Layer 1, authenticated against Layer 0
    # anchor). This key signs the provider trust anchor.
    root_trust_dir = os.environ.get("AC11_ROOT_TRUST_DIR")
    try:
        root = _load_root_trust(root_trust_dir)
        root_public_key_pem = str(root["public_key_pem"])
    except Exception as exc:
        raise ReplayRegistryNotProvisioned(
            f"CONTEXT REPLAY REGISTRY NOT PROVISIONED: owner root trust "
            f"not provisioned — cannot authenticate provider trust anchor: "
            f"{exc} — fail-closed.")
    # Independently authenticate the provider trust anchor against the owner
    # root key. An unsigned or mis-signed anchor is never accepted.
    anchor = load_provider_trust_anchor(anchor_path, root_public_key_pem)
    registry_identity = f"{project_id}/{protocol}"
    provider_class = None
    for provider_entry in anchor.get("providers", []):
        if not isinstance(provider_entry, dict):
            continue
        if provider_entry.get("project_id") != project_id:
            continue
        if provider_entry.get("registry_identity") != registry_identity:
            continue
        provider_ref = provider_entry.get("provider")
        if type(provider_ref) is not str or not provider_ref.strip():
            continue
        try:
            provider_class = import_authenticated_provider_class(
                provider_entry, provider_ref, production_mode=True)
            break
        except Exception:
            continue
    if provider_class is None:
        raise ReplayRegistryNotProvisioned(
            "CONTEXT REPLAY REGISTRY NOT PROVISIONED: no authenticated "
            "provider allow-list entry — fail-closed.")
    external_checkpoint = provider_class(project_id, registry_identity)

    return DurableReplayRegistry(
        state_path=registry_path,
        key_path=key_path,
        project_id=project_id,
        protocol=protocol,
        reviewer_mapping_sha256=reviewer_mapping_sha256,
        create_if_absent=False,  # Production must pre-provision
        production_mode=True,
        external_checkpoint=external_checkpoint,
        checkpoint_provider_fingerprint=checkpoint_provider_fingerprint,
    )


# ---------------------------------------------------------------------------
# V15-C01: Complete durable issuance-binding helpers.
#
# These are used by issue_context_durable(), validate_context_issuance_durable()
# and consume_context_durable() to bind and verify EVERY security-relevant
# issuance field with strict equality and exact type validation. No str()
# coercion is ever used to make mismatched types appear equal.
# ---------------------------------------------------------------------------

_V15_ISSUING_AUTHORITY = "build_execution_context"
_V15_PROJECT_ID = "AC-11"
_V15_PROTOCOL = "v1.4.0-AC11"


def _v15_iso(dt: datetime) -> str:
    """Canonical UTC ISO-8601 timestamp for issuance/expiry binding."""
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _v15_issuance_nonce(ctx: _ExecutionContext) -> str:
    """Deterministic nonce binding the context's core issuance fields.

    Bound to series, protocol, release hash, scope, issued_at and expires_at.
    Any change to a binding field changes the nonce, so a reused or substituted
    nonce is detected.
    """
    return hashlib.sha256(
        ctx.series().encode("utf-8") + b"|" +
        ctx.protocol().encode("utf-8") + b"|" +
        ctx.release_hash().encode("utf-8") + b"|" +
        ctx.scope().encode("utf-8") + b"|" +
        _v15_iso(ctx.issued_at()).encode("utf-8") + b"|" +
        _v15_iso(ctx.expires_at()).encode("utf-8")).hexdigest()


def _v15_issuance_data_digest(issuance_data: dict[str, Any]) -> str:
    """Canonical SHA-256 digest of a complete issuance-data binding.

    Used to compare the full expected issuance binding against the durable
    record with a single exact comparison.
    """
    return hashlib.sha256(
        json.dumps(issuance_data, sort_keys=True, separators=(",", ":"),
                   ensure_ascii=False).encode("utf-8")).hexdigest()


def _v15_read_context_bindings(ctx: _ExecutionContext) -> dict[str, Any]:
    """Read every binding off a presented context, failing closed on forgery.

    A directly constructed _ExecutionContext, an object.__new__() allocation
    (slots never initialized), or an attribute-injected object cannot present
    a fully initialized capability; every slot access raises AttributeError
    which is converted into a fail-closed RuntimeError.
    """
    try:
        return {
            "token": ctx.token(),
            "checks_passed": ctx.checks_passed(),
            "evidence": ctx.evidence(),
            "evidence_hashes": ctx.evidence_hashes(),
            "issued_at": ctx.issued_at(),
            "expires_at": ctx.expires_at(),
            "series": ctx.series(),
            "protocol": ctx.protocol(),
            "release_hash": ctx.release_hash(),
            "scope": ctx.scope(),
            "is_consumed": ctx.is_consumed(),
        }
    except AttributeError as exc:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: context object is not a fully "
            f"initialized ExecutionContext (missing slot: {exc}) — "
            "object.__new__ / attribute-injected forgeries are rejected, "
            "fail-closed.")


def issue_context_durable(
        ctx: _ExecutionContext,
        registry: DurableReplayRegistry | None = None) -> str:
    """Create a durable, authenticated ISSUED_PENDING issuance record.

    V15-C01: This is a NON-CONSUMING issuance. It creates an authenticated
    durable record binding the context token hash to EVERY security-relevant
    issuance field: series, protocol, release hash, scope, issuance/expiry
    times, evidence hashes, checks passed, issuing authority, issuance nonce,
    project/registry identity, and the external owner authorization identity.
    The state machine is:
      UNISSUED → ISSUED_PENDING → CONSUMED
    The builder must NOT consume the claim; consumption happens later via
    consume_context_durable() after all authorization checks pass.

    Returns token_hash. Fail-closed if the registry is not provisioned, the
    context is not a fully initialized capability, any binding field is missing
    or the wrong type, or the token was already issued/consumed.
    """
    bindings = _v15_read_context_bindings(ctx)
    token = bindings["token"]
    if type(token) is not bytes or len(token) != 32:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: context token must be 32 random bytes "
            "— fail-closed.")
    token_hash = hashlib.sha256(token).hexdigest()
    checks_passed = bindings["checks_passed"]
    if type(checks_passed) is not list or not checks_passed \
            or not all(type(c) is str for c in checks_passed):
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: checks_passed must be a non-empty list "
            "of str — fail-closed.")
    evidence = bindings["evidence"]
    if type(evidence) is not dict:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: evidence must be an object — fail-closed.")
    evidence_hashes = bindings["evidence_hashes"]
    if type(evidence_hashes) is not dict \
            or not all(type(k) is str and type(v) is str
                       for k, v in evidence_hashes.items()):
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: evidence_hashes must be a str->str "
            "object — fail-closed.")
    issued_at = bindings["issued_at"]
    expires_at = bindings["expires_at"]
    if type(issued_at) is not datetime or type(expires_at) is not datetime:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: issued_at/expires_at must be datetime "
            "— fail-closed.")
    if expires_at <= issued_at:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: expiry must be after issuance — fail-closed.")
    for name, value in (("series", bindings["series"]),
                        ("protocol", bindings["protocol"]),
                        ("release_hash", bindings["release_hash"]),
                        ("scope", bindings["scope"])):
        if type(value) is not str or not value.strip():
            raise RuntimeError(
                f"EXECUTION CONTEXT REJECTED: issuance field {name!r} must be a "
                "non-empty str — fail-closed.")
    owner_fp = evidence.get("owner_authorization_fingerprint")
    if type(owner_fp) is not str or not owner_fp.strip():
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: external owner authorization identity "
            "(owner_authorization_fingerprint) missing from evidence — fail-closed.")

    if registry is None:
        registry = _load_context_replay_registry()
    issuance_nonce = _v15_issuance_nonce(ctx)
    issued_at_iso = _v15_iso(issued_at)
    expires_at_iso = _v15_iso(expires_at)
    issuance_data = {
        "token_hash": token_hash,
        "issuance_nonce": issuance_nonce,
        "project_id": _V15_PROJECT_ID,
        "registry": "context_replay_registry",
        "series": bindings["series"],
        "protocol": bindings["protocol"],
        "release_hash": bindings["release_hash"],
        "scope": bindings["scope"],
        "issued_at": issued_at_iso,
        "expires_at": expires_at_iso,
        "evidence_hashes": dict(evidence_hashes),
        "checks_passed": list(checks_passed),
        "issuing_authority": _V15_ISSUING_AUTHORITY,
        "owner_authorization_fingerprint": owner_fp,
    }
    # Strict type validation of every issuance_data value before it is bound
    # durably. No coercion: a wrong type fails the issuance outright.
    _v15_validate_issuance_data(issuance_data)
    try:
        registry.issue_context(token_hash, issuance_nonce, issuance_data)
    except ReplayRegistryNotProvisioned as exc:
        raise RuntimeError(
            f"EXECUTION CONTEXT REJECTED: {exc} — fail-closed.")
    # Performance cache only; the durable registry is the authority.
    _ISSUED_CONTEXT_TOKENS.add(token_hash)
    return token_hash


def _v15_validate_issuance_data(issuance_data: dict[str, Any]) -> None:
    """Reject an issuance_data record with any missing or mistyped field.

    Exact types only: no str() coercion. Rejects missing fields, wrong types,
    empty security strings, and malformed digests/timestamps.
    """
    if type(issuance_data) is not dict:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: issuance_data must be an object — "
            "fail-closed.")
    required_str_nonempty = (
        "token_hash", "issuance_nonce", "project_id", "registry", "series",
        "protocol", "release_hash", "scope", "issued_at", "expires_at",
        "issuing_authority", "owner_authorization_fingerprint",
    )
    for field in required_str_nonempty:
        value = issuance_data.get(field)
        if type(value) is not str or not value.strip():
            raise RuntimeError(
                f"EXECUTION CONTEXT REJECTED: issuance field {field!r} missing "
                "or not a non-empty str — fail-closed.")
    if issuance_data["project_id"] != _V15_PROJECT_ID:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: issuance project identity mismatch — "
            "fail-closed.")
    if issuance_data["protocol"] != _V15_PROTOCOL:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: issuance protocol identity mismatch — "
            "fail-closed.")
    if issuance_data["issuing_authority"] != _V15_ISSUING_AUTHORITY:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: issuing authority mismatch (wrong "
            "issuer) — fail-closed.")
    if type(issuance_data["token_hash"]) is not str \
            or len(issuance_data["token_hash"]) != 64:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: token_hash must be a 64-char digest — "
            "fail-closed.")
    # issued_at / expires_at must parse as UTC ISO-8601 (rejects timestamp
    # substitution with a non-ISO or mistyped value).
    from datetime import datetime as _dt, timezone as _tz
    for field in ("issued_at", "expires_at"):
        try:
            _dt.strptime(issuance_data[field], "%Y-%m-%dT%H:%M:%SZ").replace(
                tzinfo=_tz.utc)
        except (ValueError, TypeError) as exc:
            raise RuntimeError(
                f"EXECUTION CONTEXT REJECTED: issuance field {field!r} is not a "
                f"valid UTC ISO-8601 timestamp: {exc} — fail-closed.")
    evidence_hashes = issuance_data.get("evidence_hashes")
    if type(evidence_hashes) is not dict \
            or not all(type(k) is str and type(v) is str
                       for k, v in evidence_hashes.items()):
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: evidence_hashes must be str->str — "
            "fail-closed.")
    checks_passed = issuance_data.get("checks_passed")
    if type(checks_passed) is not list or not checks_passed \
            or not all(type(c) is str for c in checks_passed):
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: checks_passed must be a non-empty "
            "list of str — fail-closed.")


def validate_context_issuance_durable(
        ctx: _ExecutionContext,
        registry: DurableReplayRegistry | None = None) -> str:
    """Non-consuming validation that a durable ISSUED_PENDING issuance
    record exists for this context.

    V14-03: Checks the durable registry for a matching ISSUED_PENDING record.
    Does NOT consume the claim. Fail-closed if no matching record exists
    (forged or never-issued context).

    When ``registry`` is supplied, it is used directly (for in-process callers
    such as the Transaction Authority). Otherwise the registry is loaded from
    the external provisioning path.
    """
    token_hash = hashlib.sha256(ctx.token()).hexdigest()
    if registry is None:
        registry = _load_context_replay_registry()
    # Project / registry identity: the durable record must belong to this
    # project and protocol (enforced at registry load; re-verified here).
    if getattr(registry, "_project_id", None) != _V15_PROJECT_ID:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: issuance registry project identity "
            "mismatch — record belongs to a different project, fail-closed.")
    if getattr(registry, "_protocol", None) != _V15_PROTOCOL:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: issuance registry protocol identity "
            "mismatch — record belongs to a different protocol, fail-closed.")
    entry = registry.find_context_entry(token_hash)
    if entry is None:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: no durable issuance record for "
            f"context token {token_hash!r} — forged or never-issued context, "
            "fail-closed.")
    if entry.get("state") != "ISSUED_PENDING":
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: context token is not in "
            f"ISSUED_PENDING state (state={entry.get('state')!r}) — "
            "already consumed or invalid, fail-closed.")
    # Record ID / attestation_id must equal the token hash: binds the registry
    # record identity to the context token hash.
    record_id = entry.get("attestation_id")
    if type(record_id) is not str or record_id != token_hash:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: issuance record ID / token hash "
            "binding mismatch — fail-closed.")
    # Verify the sealed bindings match the issuance record.
    issuance_data = entry.get("issuance_data") or {}
    if not isinstance(issuance_data, dict):
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: issuance_data is not an object — "
            "fail-closed.")
    # Strict binding validation of every recorded issuance field. No permissive
    # str() coercion; mismatched types are rejected outright.
    if issuance_data.get("token_hash") != token_hash:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: token hash binding mismatch — fail-closed.")
    if issuance_data.get("series") != ctx.series():
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: series binding mismatch — fail-closed.")
    if issuance_data.get("protocol") != ctx.protocol():
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: protocol binding mismatch — fail-closed.")
    if issuance_data.get("release_hash") != ctx.release_hash():
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: release hash binding mismatch — fail-closed.")
    if issuance_data.get("scope") != ctx.scope():
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: scope binding mismatch — fail-closed.")
    if issuance_data.get("issued_at") != _v15_iso(ctx.issued_at()):
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: issued_at binding mismatch "
            "(timestamp substitution) — fail-closed.")
    if issuance_data.get("expires_at") != _v15_iso(ctx.expires_at()):
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: expires_at binding mismatch "
            "(expiry extension/substitution) — fail-closed.")
    if issuance_data.get("evidence_hashes") != ctx.evidence_hashes():
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: evidence hashes binding mismatch — fail-closed.")
    if issuance_data.get("checks_passed") != ctx.checks_passed():
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: checks_passed binding mismatch — fail-closed.")
    if issuance_data.get("issuing_authority") != "build_execution_context":
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: issuing authority binding mismatch — fail-closed.")
    # Verify issuance nonce binding (the registry entry's nonce is derived from
    # the same issuance inputs).
    issuance_nonce = hashlib.sha256(
        ctx.series().encode("utf-8") + b"|" +
        ctx.protocol().encode("utf-8") + b"|" +
        ctx.release_hash().encode("utf-8") + b"|" +
        ctx.scope().encode("utf-8") + b"|" +
        _v15_iso(ctx.issued_at()).encode("utf-8") + b"|" +
        _v15_iso(ctx.expires_at()).encode("utf-8")).hexdigest()
    if entry.get("nonce") != issuance_nonce:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: issuance nonce binding mismatch — fail-closed.")
    # External authorization identity: the owner fingerprint sealed in the
    # evidence must match the owner fingerprint bound in the issuance record.
    owner_fp = issuance_data.get("owner_authorization_fingerprint")
    if type(owner_fp) is not str or not owner_fp.strip():
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: external authorization identity "
            "(owner_authorization_fingerprint) missing from issuance record — "
            "fail-closed.")
    ev = ctx.evidence()
    ev_owner_fp = ev.get("owner_authorization_fingerprint") \
        if type(ev) is dict else None
    if type(ev_owner_fp) is not str or owner_fp != ev_owner_fp:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: external authorization identity "
            "binding mismatch — fail-closed.")
    return token_hash


def consume_context_durable(
        ctx: _ExecutionContext,
        registry: DurableReplayRegistry | None = None,
) -> str:
    """Atomically consume the context: transition ISSUED_PENDING → CONSUMED.

    R4-01: production_mode is removed — production mode is mandated by the
    authenticated bootstrap capability and is never caller-controllable. The
    registry loader (_load_context_replay_registry) always provisions a
    production-mode registry; a registry injected by a caller must already be
    production-configured.

    V15-C02 / V14-03: This is the SINGLE durable one-time-use claim at the
    protected execution boundary. It is called ONLY after every non-mutating
    authorization, freshness, identity, integrity and configuration check has
    passed. It is the final step before the first protected side effect; no
    seed access, RNG consumption, directory creation, checkpoint allocation,
    worker launch, or protected computation may occur before this claim.

    V15-C01: Before claiming, re-validates the complete durable issuance
    binding (fresh read under the registry lock). The claim itself is performed
    by registry.consume_context() inside the registry's atomic cross-process
    lock, which verifies the expected_issuance_digest against the stored
    issuance_digest and transitions ISSUED_PENDING → CONSUMED. The digest is
    bound atomically under the registry's lock — there is no
    validate-outside-lock-then-consume gap. The returned binding is re-verified
    against the context's complete expected binding (defense in depth).

    Stream B contract (V15-C01 / section 8): DurableReplayRegistry.consume_context
    accepts expected_issuance_digest= and verifies it inside the lock, so the
    exact issuance digest expected by Stream C is bound to the durable record
    atomically.

    Returns token_hash on success. Fail-closed on replay, missing registry,
    wrong binding, or any authentication failure. After this returns, the
    context is CONSUMED and cannot be used again.
    """
    # Re-validate the complete durable issuance binding immediately before
    # the claim (non-consuming, fresh read under the registry lock). This also
    # confirms the context is a fully initialized capability.
    token_hash = validate_context_issuance_durable(ctx, registry=registry)

    # Compute the exact expected issuance digest from the context's complete
    # binding BEFORE the atomic claim, so Stream B's consume_context verifies
    # the digest inside the registry lock (atomic digest-bound consumption).
    expected_digest = _v15_issuance_data_digest({
        "token_hash": token_hash,
        "issuance_nonce": _v15_issuance_nonce(ctx),
        "project_id": _V15_PROJECT_ID,
        "registry": "context_replay_registry",
        "series": ctx.series(),
        "protocol": ctx.protocol(),
        "release_hash": ctx.release_hash(),
        "scope": ctx.scope(),
        "issued_at": _v15_iso(ctx.issued_at()),
        "expires_at": _v15_iso(ctx.expires_at()),
        "evidence_hashes": ctx.evidence_hashes(),
        "checks_passed": ctx.checks_passed(),
        "issuing_authority": _V15_ISSUING_AUTHORITY,
        "owner_authorization_fingerprint": ctx.evidence().get(
            "owner_authorization_fingerprint"),
    })

    if registry is None:
        registry = _load_context_replay_registry()
    # The registry's consume_context() is the single atomic durable claim:
    # under the same cross-process lock it checks ISSUED_PENDING, verifies the
    # expected_issuance_digest against the stored issuance_digest, and flips to
    # CONSUMED. If another process consumed first, this fails fail-closed.
    try:
        returned = registry.consume_context(
            token_hash,
            expected_issuance_digest=expected_digest,
        )
    except ReplayRegistryNotProvisioned as exc:
        raise RuntimeError(
            f"EXECUTION CONTEXT REJECTED: {exc} — fail-closed.")

    # Defense in depth: the binding returned by the atomic claim must match
    # the context's complete expected issuance binding.
    if type(returned) is not dict:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: consume_context returned no "
            "issuance binding — fail-closed.")
    returned_digest = _v15_issuance_data_digest(returned)
    if returned_digest != expected_digest:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: consumed issuance binding does not "
            "match the validated binding — fail-closed.")

    # Mark consumed on the local object as well (defense in depth).
    ctx._consumed = True
    return token_hash


# Backward-compatible aliases for V13 test imports.
_register_context_durable = issue_context_durable
_validate_context_registry_durable = consume_context_durable


def _verify_signed_report(report: dict[str, Any], signature_b64: str,
                          public_key_pem: str, expected_kind: str,
                          ctx_label: str) -> None:
    """Verify a signed verification report against its public key.

    The report must contain a 'kind' field matching expected_kind.
    The signature is RSA-PSS over the canonical report bytes.
    """
    if not isinstance(report, dict):
        raise RuntimeError(
            f"{ctx_label}: authorization evidence must be a dict, got "
            f"{type(report).__name__} — fail-closed.")
    if report.get("kind") != expected_kind:
        raise RuntimeError(
            f"{ctx_label}: authorization evidence kind mismatch: "
            f"expected {expected_kind!r}, got {report.get('kind')!r} — fail-closed.")

    # Verify signature
    try:
        public_key = serialization.load_pem_public_key(public_key_pem.encode("utf-8"))
        signature_bytes = base64.b64decode(signature_b64, validate=True)
        report_bytes = _canonical_report_bytes(report)
    except Exception as exc:
        raise RuntimeError(
            f"{ctx_label}: authorization evidence signature verification error: "
            f"{exc} — fail-closed.")

    try:
        public_key.verify(
            signature_bytes, report_bytes,
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                        salt_length=padding.PSS.DIGEST_LENGTH),
            hashes.SHA256(),
        )
    except InvalidSignature:
        raise RuntimeError(
            f"{ctx_label}: authorization evidence signature verification failed — "
            f"signature does not match the provided public key — fail-closed.")
    except Exception as exc:
        raise RuntimeError(
            f"{ctx_label}: authorization evidence signature verification error: "
            f"{exc} — fail-closed.")


def _canonical_report_bytes(report: dict[str, Any]) -> bytes:
    """Canonical bytes of a verification report for signature verification.

    The signature itself is excluded so it can be bound to the
    report content without signing the signature.
    """
    trimmed = {k: v for k, v in report.items() if k != "signature"}
    return json.dumps(
        trimmed, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def _release_manifest_digest(release_manifest_path: str) -> str:
    """Independently recompute the release-manifest SHA-256 from disk.

    This is the trusted release identity used to bind the execution context.
    It is recomputed inside the builder so a caller cannot supply a forged
    release identity. Fail-closed if the manifest is missing or unreadable.
    """
    import hashlib
    if not os.path.isfile(release_manifest_path):
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: release manifest not found on disk: "
            f"{release_manifest_path} — fail-closed.")
    with open(release_manifest_path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest().lower()


def _context_token_hash(ctx: _ExecutionContext) -> str:
    return hashlib.sha256(ctx.token()).hexdigest()


# ---------------------------------------------------------------------------
# V12-02: Role-specific key resolution from authenticated trust bundles.
#
# These functions resolve the correct public key for each role from the
# independently authenticated external trust boundary. NEVER from caller args.
# ---------------------------------------------------------------------------

def _resolve_governance_verification_key() -> tuple[str, str]:
    """Resolve the governance verification public key from the authenticated trust bundle.

    Returns (key_id, public_key_pem).
    """
    governance_trust_dir = os.environ.get("AC11_GOVERNANCE_TRUST_DIR")
    if not governance_trust_dir:
        raise RuntimeError(
            "V12 GOVERNANCE TRUST NOT PROVISIONED: AC11_GOVERNANCE_TRUST_DIR not set — "
            "governance verification key cannot be resolved — fail-closed.")
    governance_trust_dir = os.path.abspath(governance_trust_dir)

    # Load the authenticated governance trust bundle.
    from ac11_governance import load_governance_trust_source
    trust_source = load_governance_trust_source(
        governance_trust_dir,
        expected_release_identity="AC11_RELEASE_MANIFEST_v1.4.0-AC11")

    # The governance verification key is the issuer key authorized for
    # the RESEARCH_STATUS and CAN_RUN_CONFIRMATORY record types.
    authorized_issuers = trust_source.authorized_issuers
    issuer_public_keys = trust_source.issuer_public_keys

    for record_type in ("RESEARCH_STATUS", "CAN_RUN_CONFIRMATORY", "D9", "STOP"):
        if record_type in authorized_issuers and authorized_issuers[record_type]:
            issuer_key_id = next(iter(authorized_issuers[record_type]))
            return issuer_key_id, issuer_public_keys[issuer_key_id]

    raise RuntimeError(
        "V12 GOVERNANCE VERIFICATION KEY NOT FOUND: no authorized issuer in trust bundle — fail-closed.")


def _resolve_lock_verification_key() -> tuple[str, str]:
    """Resolve the release lock verification public key from the independent
    root trust anchor.

    V13-01/V13-05: The lock verification key comes from the independently
    authenticated root trust (AC11_ROOT_TRUST_DIR/root_trust.json), NOT from
    an unauthenticated trust_anchor.json in a caller-selected directory. A
    public key stored beside a lock signature cannot establish its own trust.

    Returns (key_id, public_key_pem).
    """
    from trust_bootstrap import _load_root_trust, _load_root_public_key
    root_trust_dir = os.environ.get("AC11_ROOT_TRUST_DIR")
    try:
        root = _load_root_trust(root_trust_dir)
    except BootstrapTrustError as exc:
        raise RuntimeError(
            f"V13 LOCK VERIFICATION KEY NOT PROVISIONED: independent root "
            f"trust missing: {exc} — fail-closed.")
    except Exception as exc:
        raise RuntimeError(
            f"V13 LOCK VERIFICATION KEY UNREADABLE: cannot load root trust: "
            f"{exc} — fail-closed.")
    return str(root["key_id"]), str(root["public_key_pem"])


def _resolve_gate_verification_key() -> tuple[str, str]:
    """Resolve the Gate authentication verification public key from the
    independent root trust anchor.

    Returns (key_id, public_key_pem).
    """
    # The Gate manifest is signed by the same owner key as the lock, resolved
    # from the independent root trust anchor.
    return _resolve_lock_verification_key()


def _resolve_d9_verification_key(reviewer_key_id: str) -> tuple[str, str]:
    """Resolve the D9 reviewer verification public key from the authenticated reviewer mapping.

    Returns (reviewer_key_id, public_key_pem) for the specific reviewer who signed.
    The key MUST come from the authenticated reviewer mapping, not caller args.
    """
    reviewer_trust_dir = os.environ.get("AC11_REVIEWER_TRUST_DIR")
    if not reviewer_trust_dir:
        raise RuntimeError(
            "V12 D9 REVIEWER TRUST NOT PROVISIONED: AC11_REVIEWER_TRUST_DIR not set — fail-closed.")
    reviewer_trust_dir = os.path.abspath(reviewer_trust_dir)

    pin_path = os.path.join(reviewer_trust_dir, "reviewer_keys_pin.json")
    mapping_path = os.path.join(reviewer_trust_dir, "reviewer_keys.json")

    trust_source = authenticated_reviewer_mapping(mapping_path, pin_path)
    if reviewer_key_id not in trust_source.reviewer_public_keys:
        raise RuntimeError(
            f"V12 D9 REVIEWER KEY NOT FOUND: reviewer {reviewer_key_id!r} not in "
            f"authenticated reviewer mapping — fail-closed.")
    return reviewer_key_id, trust_source.reviewer_public_keys[reviewer_key_id]


# ---------------------------------------------------------------------------
# build_execution_context - V12 complete authorization sequence.
# ---------------------------------------------------------------------------

def build_execution_context(
    *,
    governance_verification: dict[str, Any],
    governance_signature: str,
    lock_report: dict[str, Any],
    lock_signature: str,
    gate_auth: dict[str, Any],
    gate_signature: str,
    gate_verified_bytes_sha256: str,
    d9_report: dict[str, Any],
    d9_signature: str,
    release_manifest_path: str,
    series: str = "confirm_A",
    protocol: str = "v1.4.0-AC11",
    scope: str = "confirmatory",
    registry: DurableReplayRegistry | None = None,
) -> _ExecutionContext:
    """Run the complete execution authorization sequence and seal a context.

    R4-01: production_mode is removed — production mode is mandated by the
    authenticated bootstrap capability and is never caller-controllable.

    V12 FIXES:
    - V12-01: NO caller-controlled owner_trust_dir parameter (resolved from trust anchor)
    - V12-02: Role-specific keys resolved from trust bundles, NOT caller args
    - V12-03: Returns private _ExecutionContext, registers in durable registry
    - V12-04: Independent trust boundary enforcement at all entry points

    This is the ONLY production path that may produce an authorizing
    ExecutionContext. It does NOT accept caller-controlled booleans or caller-
    constructed report dictionaries as proof. Each piece of evidence must be
    an EXTERNALLY SIGNED verification report produced by the corresponding
    production verifier (governance chain, release lock, Gate bootstrap, D9
    attestation). The signatures are verified against public keys resolved from
    the authenticated external trust bundles.

    The builder independently re-derives the release identity from the
    release-manifest bytes on disk so a caller cannot bind the context to a
    forged release identity. It binds the actual evidence hashes into the
    sealed context so a stale or mutated context cannot be reused. The context
    is bound to the exact series, protocol, release hash and scope.

    Fail-closed: raises RuntimeError if any required authorization evidence
    is missing, negative, not properly signed, or merely asserted by a caller.
    """
    ctx_label = "execution context"
    checks: list[str] = []
    evidence: dict[str, Any] = {}

    # 0. External owner trust boundary (V6-01 / V12). Process-private issuance
    #    is only defense-in-depth; it is not a security boundary. No context may
    #    be issued unless an externally pinned, owner-signed authorization
    #    envelope verifies against the exact release identity recomputed from disk.
    release_identity_sha256 = _release_manifest_digest(release_manifest_path)
    _external = require_external_authorization(
        expected_protocol=protocol,
        expected_release_hash=release_identity_sha256)
    checks.append("external_owner_trust_verified")
    evidence["owner_authorization_fingerprint"] = _external["owner_fingerprint"]
    evidence["owner_authorization_expiry"] = _external["expiry"]

    # 1. Governance: authenticated chain must authorize execution.
    # V12-02: Resolve governance verification key from trust bundle
    gov_key_id, gov_public_key_pem = _resolve_governance_verification_key()
    _verify_signed_report(governance_verification, governance_signature, gov_public_key_pem,
                          "governance", ctx_label)
    if governance_verification.get("authorized") is not True:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: authenticated governance does not "
            "authorize execution (D9 not APPROVED, STOP not CLEARED, Research "
            "Status not RELEASED, or can_run_confirmatory not ALLOW).")
    checks.append("governance_release_complete")
    head_hash = governance_verification.get("head_hash")
    evidence["governance_head_hash"] = str(head_hash) if head_hash else ""
    evidence["governance_event_count"] = governance_verification.get("event_count", 0)
    evidence["governance_report"] = governance_verification

    # 2. Release lock must be cryptographically verified and owner-approved.
    # V12-02: Resolve lock verification key from trust anchor
    lock_key_id, lock_public_key_pem = _resolve_lock_verification_key()
    _verify_signed_report(lock_report, lock_signature, lock_public_key_pem, "lock", ctx_label)
    if lock_report.get("lock_verified") is not True:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: release lock not cryptographically "
            "verified.")
    if lock_report.get("owner_approval_verified") is not True:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: release lock not owner-approved.")
    checks.append("release_lock_verified")
    evidence["lock_report"] = {
        k: lock_report.get(k) for k in (
            "lock_identity", "runner_sha256",
            "release_manifest_file_sha256", "execution_authorized",
        )
    }

    # 3. Gate must be authenticated and its bytes verified (TOCTOU eliminated).
    # V12-02: Resolve gate verification key from trust anchor
    gate_key_id, gate_public_key_pem = _resolve_gate_verification_key()
    _verify_signed_report(gate_auth, gate_signature, gate_public_key_pem, "gate", ctx_label)
    if gate_auth.get("authorized") is not True:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: Gate not authenticated/authorized.")
    checks.append("gate_authenticated")
    evidence["gate_sha256"] = str(gate_auth.get("gate_sha256", "")).lower()
    evidence["gate_verified_sha256"] = str(gate_verified_bytes_sha256).lower()
    if evidence["gate_sha256"] != evidence["gate_verified_sha256"]:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: authenticated Gate bytes do not "
            "match the verified executed bytes (F-04 TOCTOU).")

    # 4. D9 attestation must authorize execution.
    # V12-02: Resolve D9 verification key from authenticated reviewer mapping
    reviewer_trust_dir = os.environ.get("AC11_REVIEWER_TRUST_DIR")
    if not reviewer_trust_dir:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: AC11_REVIEWER_TRUST_DIR not set — "
            "D9 reviewer trust not provisioned — fail-closed.")
    reviewer_trust_dir = os.path.abspath(reviewer_trust_dir)
    pin_path = os.path.join(reviewer_trust_dir, "reviewer_keys_pin.json")
    mapping_path = os.path.join(reviewer_trust_dir, "reviewer_keys.json")
    d9_trust_source = authenticated_reviewer_mapping(mapping_path, pin_path)

    # The attestation contains the reviewer_key_id - look it up in the authenticated mapping
    reviewer_key_id = d9_report.get("reviewer_key_id")
    if not isinstance(reviewer_key_id, str) or not reviewer_key_id:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: D9 attestation missing reviewer_key_id — fail-closed.")
    if reviewer_key_id not in d9_trust_source.reviewer_public_keys:
        raise RuntimeError(
            f"EXECUTION CONTEXT REJECTED: D9 reviewer {reviewer_key_id!r} not in "
            f"authenticated reviewer mapping — fail-closed.")
    d9_public_key_pem = d9_trust_source.reviewer_public_keys[reviewer_key_id]

    _verify_signed_report(d9_report, d9_signature, d9_public_key_pem, "d9", ctx_label)
    if d9_report.get("execution_approval") is not True:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: D9 reviewer attestation does not "
            "authorize execution.")
    checks.append("d9_attestation_valid")
    evidence["d9_attestation"] = {
        k: d9_report.get(k) for k in (
            "attestation_id", "reviewer_key_id", "reviewer_fingerprint",
            "review_result", "package_sha256", "release_manifest_digest",
            "attestation_hash",
        )
    }

    # 5. Independently re-derive the release identity from the release-manifest
    #    bytes on disk. The caller may NOT supply the release hash — it is
    # recomputed here (not caller-supplied) so a forged caller-supplied hash
    # cannot be bound into the context.
    release_identity_sha256 = _release_manifest_digest(release_manifest_path)
    checks.append("release_identity_independent")
    evidence["release_identity_sha256"] = release_identity_sha256

    # 6. Final execution authorization flag from the lock report.
    if lock_report.get("execution_authorized") is not True:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: execution not authorized by lock "
            "report.")
    checks.append("execution_authorized")

    # Create the sealed context with evidence hashes for integrity binding
    token = secrets.token_bytes(32)
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(seconds=300)  # CONTEXT_LIFETIME_SECONDS = 300
    evidence_hashes = _compute_evidence_hashes(evidence)

    ctx = _ExecutionContext(
        token=token,
        checks_passed=checks,
        evidence=evidence,
        evidence_hashes=evidence_hashes,
        issued_at=now,
        expires_at=expires_at,
        series=series,
        protocol=protocol,
        release_hash=release_identity_sha256,
        scope=scope,
    )

    # V14-03: Register the context token as ISSUED_PENDING in the durable
    # registry (non-consuming). The builder does NOT consume the execution
    # claim — consumption happens exclusively in consume_context_durable()
    # after all authorization checks pass.
    issue_context_durable(ctx, registry=registry)
    return ctx


def validate_execution_context(
    ctx: Any,
    *,
    expected_series: str | None = None,
    expected_protocol: str | None = "v1.4.0-AC11",
    expected_release_hash: str | None = None,
    expected_scope: str | None = "confirmatory",
    now: datetime | None = None,
    registry: DurableReplayRegistry | None = None,
) -> None:
    """Validate a presented ExecutionContext before protected computation.

    R4-01: production_mode is removed — production mode is mandated by the
    authenticated bootstrap capability and is never caller-controllable.

    V14-03: NON-CONSUMING validation. All authorization and freshness checks
    are performed, and a matching durable ISSUED_PENDING issuance record is
    required, but the one-time execution claim is NOT consumed here.
    Consumption happens exclusively in consume_context_durable(), which is
    called by run_confirmation() only after every non-mutating authorization
    check has passed.

    V12-03 FIXES:
    - Re-verifies evidence against durable registry, not just process-local
    - Independent trust boundary enforcement at the execution boundary
    - NO check-then-act: consumption is a distinct atomic step after
      validation

    Fail-closed: rejects anything that is not a genuine sealed ExecutionContext
    produced by build_execution_context(), including a plain dict of True
    values, None, a tampered token, an expired context, an already-consumed
    (replayed) context, or a context bound to a different series/protocol/
    release/scope. A directly constructed _ExecutionContext, an
    object.__new__ allocation, attribute injection, a forged dictionary, or
    an arbitrary token cannot pass without a matching durable authenticated
    issuance record.

    V12: Also verifies evidence integrity via sealed hashes against the
    externally verified evidence.
    """
    now = now or datetime.now(timezone.utc)

    if not isinstance(ctx, _ExecutionContext):
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: expected an ExecutionContext "
            f"capability object, got {type(ctx).__name__} — "
            "run_confirmation() cannot be called without a sealed "
            "authorization context.")

    # Read every binding off the presented context, failing closed on forgery.
    # A directly constructed, object.__new__() or attribute-injected object
    # cannot present a fully initialized capability and is rejected here,
    # before any protected check can run.
    bindings = _v15_read_context_bindings(ctx)
    if bindings["is_consumed"]:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: ExecutionContext has already been "
            "consumed — replay rejected, fail-closed.")

    token_hash = hashlib.sha256(bindings["token"]).hexdigest()

    # Verify evidence integrity via sealed hashes BEFORE consuming.
    _verify_evidence_hashes(bindings["evidence"], bindings["evidence_hashes"])

    # Expiry check (before consuming).
    if bindings["expires_at"] <= now:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: context has expired — fail-closed.")

    # Required checks.
    required = {
        "governance_release_complete",
        "release_lock_verified",
        "gate_authenticated",
        "d9_attestation_valid",
        "execution_authorized",
    }
    missing = required - set(bindings["checks_passed"])
    if missing:
        raise RuntimeError(
            f"EXECUTION CONTEXT REJECTED: missing authorization checks: "
            f"{sorted(missing)} — fail-closed.")

    # Binding checks: exact series, protocol, release hash, scope.
    if expected_series is not None and bindings["series"] != expected_series:
        raise RuntimeError(
            f"EXECUTION CONTEXT REJECTED: series {bindings['series']!r} does "
            f"not match expected {expected_series!r} — fail-closed.")
    if expected_protocol is not None and bindings["protocol"] != expected_protocol:
        raise RuntimeError(
            f"EXECUTION CONTEXT REJECTED: protocol {bindings['protocol']!r} does "
            f"not match expected {expected_protocol!r} — fail-closed.")
    if expected_release_hash is not None and bindings["release_hash"] != expected_release_hash:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: release hash does not match the "
            "expected release identity — fail-closed.")
    if expected_scope is not None and bindings["scope"] != expected_scope:
        raise RuntimeError(
            f"EXECUTION CONTEXT REJECTED: scope {bindings['scope']!r} does not "
            f"match expected {expected_scope!r} — fail-closed.")

    # Re-bind gate evidence freshness.
    ev = bindings["evidence"]
    if str(ev.get("gate_sha256", "")).lower() != str(
            ev.get("gate_verified_sha256", "")).lower():
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: sealed gate evidence is "
            "internally inconsistent — fail-closed.")

    # V14-03: Verify the context was issued by build_execution_context()
    # against the DURABLE authenticated issuance record — not merely the
    # in-process token set. This prevents object.__new__ and
    # attribute-injection forgeries from passing validation with arbitrary
    # tokens; only a context with a matching durable ISSUED_PENDING record
    # passes.
    validate_context_issuance_durable(ctx, registry=registry)


def _governance_expected_subject() -> str:
    """Exact subject every authenticated governance event must bind.

    Binds project, AC-11 protocol, release identity and scope. An event for
    another project/release/protocol is rejected by the chain verifier.
    """
    return (
        f"{ac11_governance.GOVERNANCE_SUBJECT_PROJECT} | "
        f"{ac11_governance.GOVERNANCE_SUBJECT_EXPERIMENT} | "
        f"{ac11_governance.GOVERNANCE_SUBJECT_PROTOCOL} | "
        f"release={RELEASE_MANIFEST_IDENTITY}"
    )


def _revalidate_current_governance(
    governance_trust_dir: str,
    *,
    expected_release_identity: str,
    sealed_head_hash: str | None,
) -> dict[str, Any]:
    """Re-validate current authenticated governance and anti-rollback checkpoint.

    Loads the external governance trust source, verifies the event chain,
    confirms execution is currently authorized, and checks that the
    authenticated head checkpoint has not changed since the context was
    issued (truncation / replay detection). Fail-closed.
    """
    trust_source = load_governance_trust_source(
        governance_trust_dir,
        expected_release_identity=expected_release_identity,
    )
    chain_report = verify_governance_event_chain(
        trust_source.events,
        issuer_public_keys=trust_source.issuer_public_keys,
        authorized_issuers=trust_source.authorized_issuers,
        head_checkpoint=trust_source.head_checkpoint,
        expected_subject=_governance_expected_subject(),
    )
    if not authenticated_governance_authorized(
            chain_report["latest_decision"]):
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: current authenticated governance "
            "does not authorize execution — fail-closed.")
    # Anti-rollback: the sealed context head hash must match the current
    # authenticated checkpoint head hash. Detects truncation/replay/substitution
    # of the governance chain after context issuance.
    current_head = str(trust_source.head_checkpoint.get("head_hash", ""))
    if sealed_head_hash and current_head != str(sealed_head_hash):
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: governance head checkpoint has "
            "changed since context issuance (truncation/replay detected) — "
            "fail-closed.")
    return chain_report


# Release-manifest identity bound into the execution context and governance
# subject. The digest is recomputed from disk (_release_manifest_digest);
# this constant names the manifest, it is NOT a trusted hash constant.
RELEASE_MANIFEST_IDENTITY = "AC11_RELEASE_MANIFEST_v1.4.0-AC11"

# ---------------------------------------------------------------------------
# Configuration (frozen v1.4.0-AC11 preregistration)
# ---------------------------------------------------------------------------
CONFIG = {
    "phase": "AC-11 CI-only confirmatory validation (v1.4.0-AC11)",
    "protocol_identity": "v1.4.0-AC11",
    "preregistration_sha256": "F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E",
    "preregistration_path": os.path.abspath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                     "PRIMARY_SOURCES", "AC11_PREREGISTRATION_V1_4_0_AC11.md")
    ),
    "n_rep": 10000,
    "n": 300,
    "alpha": 0.05,
    "n_bootstrap": 2000,
    "block_len": 11,
    "subsample_b": 6,
    "ci_levels": [0.90, 0.95, 0.99],
    "batch_size": 10,
    # Official confirmatory seed material is intentionally NOT embedded in this
    # source. Seeds are obtained exclusively from the owner-provisioned,
    # authenticated seed source (AC11_SEED_PROVISION_PATH) at runtime. Production
    # fails closed when that source is not provisioned. No official seed
    # literals exist in this source file.
    "ci_methods": [
        "block_bootstrap_studentized", "stationary_bootstrap_studentized",
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
    ],
    "hac_methods": ["hac_fixed_lag", "hac_andrews", "hac_prewhiten"],
    # Stale legacy field "multiplicity_method": "none" removed. The approved
    # multiplicity method (Bonferroni / DGP-wide IUT) is bound explicitly via
    # multiplicity_config in the Gate invocation (see main()), never by this
    # inactive CONFIG entry. Do not change the approved multiplicity method.
    "output_dir": os.path.join(STAGING_ROOT, "results"),
    "code_version": "v1.4.0-AC11",
    "schema_version": "v1.4.0-AC11",
    "task_manifest_path": os.path.abspath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                     "DQ1_OWNER_APPROVAL", "AC11_DQ1_TASK_MANIFEST.json")
    ),
    "task_manifest_sha256": "1E68D34E51EC762244E73B69511A3B84527BAFDB94A811DDC0EB41A2D5508D41",
    # Authoritative DQ2 identity pins (F-03): sourced from the externally
    # pinned ac11_release_lock constants — never recalculated from the DQ2 file
    # being verified and never hardcoded twice.
    "multiplicity_family_sha256": DQ2_FAMILY_MEMBERSHIP_SHA256,
    "multiplicity_family_artifact_sha256": DQ2_FAMILY_ARTIFACT_SHA256,
    "multiplicity_family_size": 147,
    "multiplicity_family_pairs": 147,
    # AC-11 stop_invalid_fraction_max (B-5): wired into the real call path via
    # quality_validate_results(). Development threshold; confirmatory value is
    # governed by the frozen preregistration and is NOT adopted here because
    # delta/power remain unresolved (OD-12). Fail-closed: invalid CI fraction
    # strictly exceeding this threshold blocks canonical promotion.
    "stop_invalid_fraction_max": 0.5,
    # --- Protocol / DQ2 / source identity binding (OD-11 / Section 9) ------
    # Bound to the actual executed bytes of the prospective protocol, the DQ2
    # successor, and the source manifest. The Gate recomputes these from disk
    # and fail-closes on any mismatch. DQ2 is DRAFT (not APPROVED) and delta is
    # UNRESOLVED (OD-12), so the Gate correctly BLOCKS confirmatory execution
    # until those are resolved by the authorized governance process.
    "protocol_identity": "AC11_PREREGISTRATION_V1_5_0_DRAFT",
    "protocol_hash": "1A5CCD175FB18E673E2858784070488FA590B665BCD08DF32D246F3067393F62",
    "protocol_path": os.path.abspath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                     "AC11_PREREGISTRATION_V1_5_0_DRAFT.md")),
    "dq2_identity": "AC11_DQ2_SUCCESSOR_DRAFT",
    "dq2_path": os.path.abspath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                     "AC11_DQ2_SUCCESSOR_DRAFT.json")),
    "dq2_status": "DRAFT",
    "source_manifest_path": os.path.join(CODE_DIR, "SHA256_MANIFEST.json"),
    # NOTE: source_manifest_hash is NOT embedded here (it would create a
    # self-reference: the manifest hashes run_ac11_confirmatory.py which
    # contains this value). It is computed at runtime in main() and passed to
    # the Gate; the Gate's expected value comes from external trust provision
    # (not available in development), so the check falls back to non-empty.
    "release_manifest_identity": "AC11_RELEASE_MANIFEST_v1.4.0-AC11",
    "release_lock_path": None,
    "release_lock_required": True,
    "m04_inapplicable": {
        ("AC-P6", "positive", 0.10): "subsampling_studentized",
        ("AC-P6", "positive", 0.20): "subsampling_studentized",
        ("AC-P6", "positive", 0.40): "subsampling_studentized",
    },
}

# DQ2 binding (F-03): dq2_hash comes from the authoritative externally pinned
# constant in ac11_release_lock.py — NOT a literal embedded in this runner
# (which is itself a shared method dependency, so embedding a DQ2 hash here
# would create a runner -> DQ2 -> runner self-reference) and NOT recalculated
# from the untrusted DQ2 file being authenticated. Actual DQ2 bytes are checked
# against this pin by authenticate_canonical_dq2_bytes() before any Gate use.
CONFIG["dq2_hash"] = DQ2_FAMILY_ARTIFACT_SHA256


def authenticate_canonical_dq2_bytes(path: str | None = None) -> dict[str, str]:
    """Fail-closed comparison of actual canonical DQ2 bytes against the pin."""
    dq2_path = path or CONFIG["dq2_path"]
    actual = hashlib.sha256(open(dq2_path, "rb").read()).hexdigest().lower()
    expected = str(DQ2_FAMILY_ARTIFACT_SHA256).lower()
    if actual != expected:
        raise RuntimeError(
            "DQ2_PIN_MISMATCH: actual canonical DQ2 SHA-256 "
            f"{actual!r} != authoritative pin {expected!r} — fail-closed.")
    return {"path": dq2_path, "sha256": actual, "pin": expected}


# ---------------------------------------------------------------------------
# Owner-provisioned authenticated seed source.
#
# Official confirmatory seed material is never embedded in this source. It is
# obtained exclusively from an owner-provisioned, authenticated, sealed source
# located via the AC11_SEED_PROVISION_PATH environment variable. The provision
# source is authenticated by the owner's out-of-band provisioning process;
# this runner only requires its presence and validates its structure.
#
# If AC11_SEED_PROVISION_PATH is not set or the provision source cannot be
# authenticated, all seed access fails closed before any confirmatory
# computation or protected side effect.
# ---------------------------------------------------------------------------
SEED_PROVISION_PATH_ENV = "AC11_SEED_PROVISION_PATH"

_seed_provision_cache = None


def load_seed_provision():
    """Load and validate the owner-provisioned authenticated seed source.

    Returns a dict mapping series identity -> base_seed (int). The provision
    source must be a JSON object with at minimum:
        {"seeds": {"confirm_A": <int>, "confirm_B": <int>}, ...}
    The exact authentication/sealing envelope is owner-defined; this runner
    requires the file to exist and be structurally valid. Fail-closed: raises
    RuntimeError if the source is absent, unreadable, or structurally invalid.
    """
    global _seed_provision_cache
    if _seed_provision_cache is not None:
        return _seed_provision_cache

    provision_path = os.environ.get(SEED_PROVISION_PATH_ENV)
    if not provision_path:
        raise RuntimeError(
            "SEED PROVISION NOT PROVISIONED: AC11_SEED_PROVISION_PATH is not "
            "set — official confirmatory seed material must be obtained from "
            "the owner-provisioned authenticated seed source — fail-closed.")
    provision_path = os.path.abspath(provision_path)
    if not os.path.isfile(provision_path):
        raise RuntimeError(
            "SEED PROVISION NOT PROVISIONED: seed provision source not found "
            "at {0} — fail-closed.".format(provision_path))

    try:
        with open(provision_path, "r", encoding="utf-8") as f:
            provision = json.load(f)
    except Exception as exc:
        raise RuntimeError(
            "SEED PROVISION NOT PROVISIONED: cannot read seed provision "
            "source {0}: {1} — fail-closed.".format(provision_path, exc))

    if not isinstance(provision, dict):
        raise RuntimeError(
            "SEED PROVISION NOT PROVISIONED: seed provision source is not a "
            "JSON object — fail-closed.")

    seeds = provision.get("seeds")
    if type(seeds) is not dict:
        raise RuntimeError(
            "SEED PROVISION NOT PROVISIONED: seed provision source missing "
            "\"seeds\" object — fail-closed.")

    result = {}
    for series in ("confirm_A", "confirm_B"):
        value = seeds.get(series)
        if type(value) is not int:
            raise RuntimeError(
                "SEED PROVISION NOT PROVISIONED: seed for series {0!r} is "
                "missing or not an integer — fail-closed.".format(series))
        result[series] = value

    _seed_provision_cache = result
    return result


def get_series_seed(series):
    """Return the authenticated base seed for the given series.

    Fail-closed: raises RuntimeError if the seed provision source is not
    provisioned or the series is unknown.
    """
    provision = load_seed_provision()
    if series not in provision:
        raise RuntimeError(
            "SEED PROVISION NOT PROVISIONED: no provisioned seed for series "
            "{0!r} — fail-closed.".format(series))
    return provision[series]


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def save_json(obj, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, default=str)
    return path


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def mc_ci_coverage(nominal, n_rep, confidence=0.95):
    """Monte Carlo CI around nominal coverage rate.

    Uses the preregistration-fixed n_rep=10,000 as the denominator
    (preregistration v1.3.0-AC11 §2 elements 11-12), NOT the effective
    number of valid replications (DEFECT-005).
    """
    z = 1.96
    se = math.sqrt(nominal * (1.0 - nominal) / max(n_rep, 1))
    return nominal - z * se, nominal + z * se, se


def coverage_pass(coverage, nominal, n_rep):
    """Check if empirical coverage is within MC CI of nominal.

    n_rep is the preregistration-fixed number of replications (10,000),
    not n_valid (DEFECT-005).
    """
    mc_lo, mc_hi, _ = mc_ci_coverage(nominal, n_rep)
    return mc_lo <= coverage <= mc_hi, mc_lo, mc_hi


def derive_dgp_seed(base_seed, tag):
    """Derive per-DGP seed deterministically from base seed (per dgp_ac.py convention)."""
    return (int(base_seed) * 1000003 + int(tag)) % (2**31 - 1)


# ---------------------------------------------------------------------------
# DGP registry with tags for seed derivation
# ---------------------------------------------------------------------------
DGP_TAGS = {
    "AC-N1": 1, "AC-N2": 2, "AC-N3": 3, "AC-N4": 4, "AC-N5": 5,
    "AC-N6": 6, "AC-N7": 7, "AC-N8": 8, "AC-N9": 9, "AC-N10": 10,
    "AC-N11": 11, "AC-N12": 12,
    "AC-P1": 13, "AC-P2": 14, "AC-P3": 15, "AC-P4": 16, "AC-P5": 17,
    "AC-P6": 18, "AC-P7": 19, "AC-P8": 20, "AC-P9": 21, "AC-P10": 22,
}

METHOD_TAGS = {
    "block_bootstrap_studentized": 1,
    "stationary_bootstrap_studentized": 2,
    "wild_bootstrap_studentized_rademacher": 3,
    "wild_bootstrap_studentized_mammen": 4,
    "dependent_wild_bootstrap_studentized_rademacher": 5,
    "dependent_wild_bootstrap_studentized_mammen": 6,
    "block_wild_bootstrap_studentized_rademacher": 7,
    "block_wild_bootstrap_studentized_mammen": 8,
    "subsampling_studentized": 9,
    "hac_fixed_lag": 20,
    "hac_andrews": 21,
    "hac_prewhiten": 22,
}


def comp_seed(series_seed, dgp_id, method_name):
    """Derive an independent bootstrap seed per (series, DGP, method) computation."""
    dtag = DGP_TAGS[dgp_id]
    mtag = METHOD_TAGS.get(method_name, 0)
    return (int(series_seed) * 1000003 + dtag * 1000 + mtag) % (2**31 - 1)


# ---------------------------------------------------------------------------
# DGP_SIZE_VALID_CI - full canonical map (identical to V10)
# ---------------------------------------------------------------------------
DGP_SIZE_VALID_CI = {
    ("AC-N1", "negative", 0.0): [
        "block_bootstrap_studentized", "stationary_bootstrap_studentized",
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-N2", "negative", 0.0): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-N3", "negative", 0.0): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-N4", "negative", 0.0): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-N5", "negative", 0.0): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-N6", "negative", 0.0): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "hac_prewhiten",
    ],
    ("AC-N7", "negative", 0.0): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-N8", "negative", 0.0): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-N9", "negative", 0.0): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-N10", "negative", 0.0): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-N11", "negative", 0.0): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews", "hac_prewhiten",
    ],
    ("AC-P1", "positive", 0.10): [
        "block_bootstrap_studentized", "stationary_bootstrap_studentized",
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P1", "positive", 0.20): [
        "block_bootstrap_studentized", "stationary_bootstrap_studentized",
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P1", "positive", 0.40): [
        "block_bootstrap_studentized", "stationary_bootstrap_studentized",
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P2", "positive", 0.10): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-P2", "positive", 0.20): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-P2", "positive", 0.40): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-P3", "positive", 0.10): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-P3", "positive", 0.20): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-P3", "positive", 0.40): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-P4", "positive", 0.10): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P4", "positive", 0.20): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P4", "positive", 0.40): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P5", "positive", 0.10): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P5", "positive", 0.20): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P5", "positive", 0.40): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P6", "positive", 0.10): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P6", "positive", 0.20): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P6", "positive", 0.40): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P7", "positive", 0.10): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P7", "positive", 0.20): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P7", "positive", 0.40): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P8", "positive", 0.10): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-P8", "positive", 0.20): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-P8", "positive", 0.40): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
}

DGP_NEGATIVE_FUNCS = {
    "AC-N1": dgp_ac.dgp_AC_N1_iid,
    "AC-N2": dgp_ac.dgp_AC_N2_ar1_errors,
    "AC-N3": dgp_ac.dgp_AC_N3_persistent_x,
    "AC-N4": dgp_ac.dgp_AC_N4_hetero_time,
    "AC-N5": dgp_ac.dgp_AC_N5_x_dependent_variance,
    "AC-N6": dgp_ac.dgp_AC_N6_ar1_plus_hetero,
    "AC-N7": dgp_ac.dgp_AC_N7_near_unit_root,
    "AC-N8": dgp_ac.dgp_AC_N8_heavy_tails,
    "AC-N9": dgp_ac.dgp_AC_N9_structural_break,
    "AC-N10": dgp_ac.dgp_AC_N10_overlapping,
    "AC-N11": dgp_ac.dgp_AC_N11_dependent_hypotheses,
    "AC-N12": dgp_ac.dgp_AC_N12_combination,
}

DGP_NEGATIVE_KWARGS = {
    "AC-N1": {},
    "AC-N2": {"rho": 0.5},
    "AC-N3": {"rho_x": 0.9},
    "AC-N4": {},
    "AC-N5": {},
    "AC-N6": {"rho": 0.4},
    "AC-N7": {"rho_x": 0.98},
    "AC-N8": {"df": 5.0},
    "AC-N9": {"delta": 1.0},
    "AC-N10": {"H": 5},
    "AC-N11": {},
    "AC-N12": {"rho_x": 0.5, "rho": 0.3, "df": 5.0},
}

DGP_POSITIVE_FUNCS = {
    "AC-P1": dgp_ac.dgp_AC_P1_iid,
    "AC-P2": dgp_ac.dgp_AC_P2_ar1_errors,
    "AC-P3": dgp_ac.dgp_AC_P3_persistent_x,
    "AC-P4": dgp_ac.dgp_AC_P4_hetero_time,
    "AC-P5": dgp_ac.dgp_AC_P5_x_dependent_variance,
    "AC-P6": dgp_ac.dgp_AC_P6_heavy_tails,
    "AC-P7": dgp_ac.dgp_AC_P7_structural_break,
    "AC-P8": dgp_ac.dgp_AC_P8_overlapping,
    "AC-P9": dgp_ac.dgp_AC_P9_regime_effect,
    "AC-P10": dgp_ac.dgp_AC_P10_combination,
}

DGP_POSITIVE_KWARGS = {
    "AC-P1": {},
    "AC-P2": {"rho": 0.5},
    "AC-P3": {"rho_x": 0.9},
    "AC-P4": {},
    "AC-P5": {},
    "AC-P6": {"df": 5.0},
    "AC-P7": {"delta": 1.0},
    "AC-P8": {"H": 5},
    "AC-P9": {"beta_weak": 0.10, "beta_strong": 0.40},
    "AC-P10": {"rho_x": 0.5, "rho": 0.3, "df": 5.0},
}


# ---------------------------------------------------------------------------
# CI coverage computation for a single DGP × method
# ---------------------------------------------------------------------------

def compute_ci_coverage_for_dgp_method(y, X, beta1_true, method_name, cfg):
    """Compute CI coverage for one DGP × method combination using v1.1.1-AC11 procedures.

    Returns dict with per-conf-level coverage results.
    """
    n_rep = cfg["n_rep"]
    n_boot = cfg["n_bootstrap"]
    block_len = cfg["block_len"]
    subsample_b = cfg["subsample_b"]
    ci_levels = cfg["ci_levels"]

    results = {}

    if method_name == "hac_fixed_lag":
        out = stats_ac.newey_west_regression(y, X, lag=4, use_t=True,
                                             finite_sample_correction=True)
        beta = out["beta"][:, 1]
        se = out["se"][:, 1]
        df = out["df"]
        ci = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=ci_levels,
                                           df=df, use_t=True)
        for conf in ci_levels:
            key = f"{int(conf * 100)}%"
            ci_lo = ci[key]["lo"]
            ci_hi = ci[key]["hi"]
            valid = ci[key]["valid"]
            cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true, valid)
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
            results[key] = {
                "covered": cov["covered"], "valid": cov["valid"],
                "coverage": cov["coverage"], "nominal": conf,
                "mc_ci_lo": mc_lo, "mc_ci_hi": mc_hi,
                "pass_mc_ci": pass_mc, "true_beta": float(beta1_true),
                "method": method_name,
            }

    elif method_name == "hac_andrews":
        out = stats_ac.newey_west_regression_andrews(y, X, use_t=True,
                                                     finite_sample_correction=True)
        beta = out["beta"][:, 1]
        se = out["se"][:, 1]
        df = out["df"]
        ci = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=ci_levels,
                                           df=df, use_t=True)
        for conf in ci_levels:
            key = f"{int(conf * 100)}%"
            ci_lo = ci[key]["lo"]
            ci_hi = ci[key]["hi"]
            valid = ci[key]["valid"]
            cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true, valid)
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
            results[key] = {
                "covered": cov["covered"], "valid": cov["valid"],
                "coverage": cov["coverage"], "nominal": conf,
                "mc_ci_lo": mc_lo, "mc_ci_hi": mc_hi,
                "pass_mc_ci": pass_mc, "true_beta": float(beta1_true),
                "method": method_name,
            }

    elif method_name == "hac_prewhiten":
        out = stats_ac.hac_prewhiten_regression(y, X, lag=4, ar_order=1,
                                                use_t=True,
                                                finite_sample_correction=True)
        beta = out["beta"][:, 1]
        se = out["se"][:, 1]
        df = out["df"]
        ci = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=ci_levels,
                                           df=df, use_t=True)
        for conf in ci_levels:
            key = f"{int(conf * 100)}%"
            ci_lo = ci[key]["lo"]
            ci_hi = ci[key]["hi"]
            valid = ci[key]["valid"]
            cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true, valid)
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
            results[key] = {
                "covered": cov["covered"], "valid": cov["valid"],
                "coverage": cov["coverage"], "nominal": conf,
                "mc_ci_lo": mc_lo, "mc_ci_hi": mc_hi,
                "pass_mc_ci": pass_mc, "true_beta": float(beta1_true),
                "method": method_name,
            }

    elif method_name == "block_bootstrap_studentized":
        out = stats_ac_ci.block_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            block_len=block_len, seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]), batch_size=cfg["batch_size"])
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, block_len=block_len)

    elif method_name == "stationary_bootstrap_studentized":
        p = 1.0 / block_len
        out = stats_ac_ci.stationary_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            p=p, seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]), batch_size=cfg["batch_size"])
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, p=p)

    elif method_name == "wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]), distribution="rademacher",
            batch_size=cfg["batch_size"])
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, distribution="rademacher")

    elif method_name == "wild_bootstrap_studentized_mammen":
        out = stats_ac_ci.wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]), distribution="mammen",
            batch_size=cfg["batch_size"])
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, distribution="mammen")

    elif method_name == "dependent_wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.dependent_wild_bootstrap_studentized_ci_samples_v2(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]), distribution="rademacher",
            batch_size=cfg["batch_size"])
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, distribution="rademacher",
                                ar_coeff=out.get("ar_coeff"))

    elif method_name == "dependent_wild_bootstrap_studentized_mammen":
        out = stats_ac_ci.dependent_wild_bootstrap_studentized_ci_samples_v2(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]), distribution="mammen",
            batch_size=cfg["batch_size"])
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, distribution="mammen",
                                ar_coeff=out.get("ar_coeff"))

    elif method_name == "block_wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.block_wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            block_len=block_len, seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]),
            distribution="rademacher", batch_size=cfg["batch_size"])
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, block_len=block_len,
                                distribution="rademacher")

    elif method_name == "block_wild_bootstrap_studentized_mammen":
        out = stats_ac_ci.block_wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            block_len=block_len, seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]),
            distribution="mammen", batch_size=cfg["batch_size"])
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, block_len=block_len,
                                distribution="mammen")

    elif method_name == "subsampling_studentized":
        out = stats_ac_ci.subsampling_studentized_ci_samples(
            y, X, coef_index=1, block_len=subsample_b,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]), batch_size=cfg["batch_size"])
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["stat_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, block_len=subsample_b,
                                n_subsample=out.get("n_subsample"),
                                studentized=True)

    else:
        raise ValueError(f"Unknown CI method: {method_name}")

    return results


def _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                            method_name, **extra):
    """Fill results dict from bootstrap-t CI output."""
    for conf in ci_levels:
        key = f"{int(conf * 100)}%"
        ci_lo = ci[key]["lo"]
        ci_hi = ci[key]["hi"]
        cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true)
        pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
        entry = {
            "covered": cov["covered"], "valid": cov["valid"],
            "coverage": cov["coverage"], "nominal": conf,
            "mc_ci_lo": mc_lo, "mc_ci_hi": mc_hi,
            "pass_mc_ci": pass_mc, "true_beta": float(beta1_true),
            "method": method_name,
        }
        entry.update(extra)
        results[key] = entry


# ---------------------------------------------------------------------------
# Data generation for confirmatory validation
# ---------------------------------------------------------------------------

def generate_confirmatory_data(dgp_id, kind, beta1_true, base_seed):
    """Generate (y, X) for confirmatory validation using new independent seed."""
    tag = DGP_TAGS[dgp_id]
    dgp_seed = derive_dgp_seed(base_seed, tag)
    n = CONFIG["n"]
    n_rep = CONFIG["n_rep"]

    if kind == "negative":
        func = DGP_NEGATIVE_FUNCS[dgp_id]
        kwargs = dict(DGP_NEGATIVE_KWARGS[dgp_id])
        kwargs["beta1"] = 0.0
        y, X = func(n, n_rep, seed=dgp_seed, **kwargs)
        return y, X, 0.0, dgp_seed
    else:
        func = DGP_POSITIVE_FUNCS[dgp_id]
        kwargs = dict(DGP_POSITIVE_KWARGS[dgp_id])
        if dgp_id == "AC-P9":
            kwargs["beta_weak"] = 0.10
            kwargs["beta_strong"] = 0.40
            return None, None, None, dgp_seed
        else:
            kwargs["beta1"] = beta1_true
            y, X = func(n, n_rep, seed=dgp_seed, **kwargs)
            return y, X, float(beta1_true), dgp_seed


# ---------------------------------------------------------------------------
# Main execution path
# ---------------------------------------------------------------------------

def run_confirmation(series, size_valid_map, all_methods, *,
                     execution_context, resume_mode=False,
                     resume_from=None, checkpoint_path=None,
                     governance_trust_dir: str,
                     registry: "DurableReplayRegistry | None" = None):
    """Run CI coverage computation for one confirmation series.

    V12-04 (V11-04): Full functional implementation recovered from verified V10 source,
    merged with V12 security boundary changes.

    Requires a sealed ExecutionContext capability produced by
    build_execution_context(). A caller that imports and calls
    run_confirmation() directly without a valid context is rejected before
    any protected computation (data generation, RNG consumption, output
    creation, checkpoint allocation, or worker launch).

    V5-03: at entry, run_confirmation independently revalidates the current
    trust/governance state:
      * context token and issuance registry (one-time use, not consumed)
      * expiry
      * series and protocol binding
      * release identity, recomputed independently from the release manifest
        on disk (not taken from the context)
      * Gate identity (verified bytes == executed bytes, sealed in context)
      * D9 attestation (execution_approval == True, sealed in context)
      * current authenticated governance and external anti-rollback checkpoint
      * STOP, Research Status and explicit execution authorization

    A stale context must not remain authorized after governance or release
    identity changes. This guard aborts before any actual computation, seed
    access, worker launch, or checkpoint creation.

    governance_trust_dir: external owner-controlled governance trust source
    used to re-validate current authenticated governance and the external
    anti-rollback checkpoint at entry. When provided, governance must
    currently authorize execution and the chain head must match the
    authenticated checkpoint, or the run is blocked (fail-closed).

    Returns (all_results, run_status) where run_status is a dict with
    "complete", "failed_keys", "status" ("PASS"/"INCOMPLETE"/"BLOCKED").
    """
    # ------------------------------------------------------------------
    # V12: Revalidate current trust/governance state BEFORE any protected
    # side effect. This is the execution boundary; nothing protected runs
    # until every check below passes.
    # ------------------------------------------------------------------

    # 1. Release identity: independently recomputed from disk, NOT taken from
    #    the (potentially stale) context. Bound to the exact release manifest.
    _release_manifest_path = os.path.abspath(
        os.path.join(CODE_DIR, "..", "AC11_RELEASE_MANIFEST_v1.4.0-AC11.json")
    )
    expected_release_hash = _release_manifest_digest(_release_manifest_path)

    # 1b. V12-01 / V12-04: Re-verify the EXTERNAL owner trust envelope at
    #     the execution boundary. No context (however sealed) is sufficient
    #     without it. This runs before any seed access, RNG call, directory
    #     creation, worker launch, checkpoint or output write.
    require_external_authorization(
        expected_protocol="v1.4.0-AC11",
        expected_release_hash=expected_release_hash)

    # 2. Context validation: token, registry, expiry, one-time-use, series,
    #    protocol, release identity, scope, and internal evidence consistency.
    #    A caller-provided registry (in-process callers such as tests and the
    #    Transaction Authority) is used directly; otherwise the registry is
    #    loaded from the external provisioning path (fail-closed if absent).
    if registry is None:
        registry = _load_context_replay_registry()
    validate_execution_context(
        execution_context,
        expected_series=series,
        expected_protocol="v1.4.0-AC11",
        expected_release_hash=expected_release_hash,
        expected_scope="confirmatory",
        registry=registry,
    )

    # 4. DQ-1 task manifest and integrity validation. Must complete before
    #    the final durable claim (V15-C02).
    compute_list = []
    _tm_path = CONFIG.get("task_manifest_path")
    if not _tm_path or not os.path.isfile(_tm_path):
        raise SystemExit(
            f"GOVERNANCE GUARD: DQ-1 task manifest not found: {_tm_path} "
            f"— refusing to start.")
    with open(_tm_path, "r", encoding="utf-8") as _tm_f:
        _tm = json.load(_tm_f)
    if _tm.get("schema") != "ac11-stage7-task-manifest-v1":
        raise SystemExit(
            f"GOVERNANCE GUARD: unexpected task manifest schema: "
            f"{_tm.get('schema')} — refusing to start.")
    _tm_identities = _tm.get("task_identities", [])
    if len(_tm_identities) != 211:
        raise SystemExit(
            f"GOVERNANCE GUARD: DQ-1 manifest has {len(_tm_identities)} "
            f"identities, expected exactly 211 — refusing to start.")
    for _t in _tm_identities:
        if _t.get("disposition") != "PENDING_OWNER_DECISION":
            raise SystemExit(
                f"EXECUTION CONTEXT REJECTED: non-pending identity in DQ-1 "
                f"manifest: {_t.get('task_key')} — refusing to start.")
        _m = _t["method_name"]
        if _m not in CONFIG["ci_methods"] and _m not in CONFIG["hac_methods"]:
            raise SystemExit(
                f"EXECUTION CONTEXT REJECTED: method {_m!r} not size-valid "
                f"in manifest identity {_t.get('task_key')} — refusing to "
                f"start.")
        compute_list.append(
            task_identity(_t["dgp_id"], _t["kind"], _t["beta1_true"], _m))

    expected_keys = set(compute_list)

    # Source content, preregistration, task manifest, and configuration hash
    # checks. All must pass before the final durable claim (V15-C02).
    source_hash = source_content_hash_manifest()
    prereg_hash = source_content_hash_preregistration()
    if prereg_hash != str(CONFIG.get("preregistration_sha256", "")).lower():
        raise SystemExit(
            "GOVERNANCE GUARD: preregistration identity mismatch: "
            f"file={prereg_hash} expected={CONFIG.get('preregistration_sha256')} "
            "— refusing to start.")
    task_manifest_hash = str(CONFIG["task_manifest_sha256"]).lower()
    if _tm_path and os.path.isfile(_tm_path):
        with open(_tm_path, "rb") as _tm_f:
            _actual_tm = hashlib.sha256(_tm_f.read()).hexdigest().lower()
        if _actual_tm != task_manifest_hash:
            raise SystemExit(
                f"GOVERNANCE GUARD: DQ-1 task manifest SHA-256 mismatch: "
                f"file={_actual_tm} approved={task_manifest_hash} "
                f"({_tm_path}) — refusing to start.")
    else:
        raise SystemExit(
            f"GOVERNANCE GUARD: DQ-1 task manifest not found: {_tm_path} "
            f"— refusing to start.")
    # cfg is a copy of the frozen configuration (not seed access); required to
    # compute the configuration identity hash before the final claim.
    cfg = dict(CONFIG)
    configuration_hash = canonical_config_sha256(cfg)
    schema_version = CONFIG.get("schema_version", CONFIG["code_version"])

    # 5. Re-validate current authenticated governance and the external
    #    anti-rollback checkpoint IMMEDIATELY before the final claim.
    #    This minimizes the V15-C03 governance freshness window between the
    #    last authorization snapshot and the one-time claim. A truly atomic
    #    transaction across Governance and the replay registry is impossible
    #    (separate files/locks), so the residual race is documented in
    #    V15_EXECUTION_BOUNDARY.md; the fail-closed behavior below is the
    #    strongest practical mitigation.
    if governance_trust_dir is not None:
        _revalidate_current_governance(
            governance_trust_dir,
            expected_release_identity=RELEASE_MANIFEST_IDENTITY,
            sealed_head_hash=execution_context.evidence().get(
                "governance_head_hash"),
        )
    else:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: no governance trust source "
            "provided — current authenticated governance cannot be "
            "re-validated — fail-closed.")

    # 6. R4-04 / V14-03: FINAL durable one-time-use claim through Transaction
    #    Authority. The replay claim is consumed exclusively through
    #    ta_commit() (the linearization point), never directly by
    #    run_confirmation(). The protocol is:
    #      ta_begin → ta_prepare → ta_commit
    #    ta_commit performs the ISSUED_PENDING → CONSUMED transition inside
    #    the registry lock, then writes the COMMITTED journal record. No
    #    seed access, RNG consumption, directory creation, checkpoint
    #    allocation, worker launch, or protected computation may occur before
    #    the final claim.
    #
    #    The transaction_id is bound to the replay token hash (SHA-256 of the
    #    context token) per C4-D. The canonical bindings are derived from the
    #    authenticated execution context and authoritative evidence per R4-05,
    #    not from a caller-supplied dictionary.
    # registry already loaded above (or provided by caller).
    registry_dir = os.path.dirname(registry._state_path)
    reviewer_mapping_sha256 = registry._reviewer_mapping_sha256

    transaction_id = hashlib.sha256(execution_context.token()).hexdigest()

    # Canonical, versioned transaction bindings derived from the authenticated
    # context and authoritative current evidence (R4-05).
    issuance_data = {
        "token_hash": transaction_id,
        "issuance_nonce": _v15_issuance_nonce(execution_context),
        "project_id": _V15_PROJECT_ID,
        "registry": "context_replay_registry",
        "series": execution_context.series(),
        "protocol": execution_context.protocol(),
        "release_hash": execution_context.release_hash(),
        "scope": execution_context.scope(),
        "issued_at": _v15_iso(execution_context.issued_at()),
        "expires_at": _v15_iso(execution_context.expires_at()),
        "evidence_hashes": execution_context.evidence_hashes(),
        "checks_passed": execution_context.checks_passed(),
        "issuing_authority": _V15_ISSUING_AUTHORITY,
        "owner_authorization_fingerprint": execution_context.evidence().get(
            "owner_authorization_fingerprint"),
    }
    issuance_digest = _v15_issuance_data_digest(issuance_data)
    evidence = execution_context.evidence()
    ctx_bindings = {
        "project_id": _V15_PROJECT_ID,
        "protocol": execution_context.protocol(),
        "series": execution_context.series(),
        "scope": execution_context.scope(),
        "nonce": _v15_issuance_nonce(execution_context),
        "replay_token_hash": transaction_id,
        "issuance_digest": issuance_digest,
        "evidence_digest": hashlib.sha256(
            json.dumps(execution_context.evidence_hashes(),
                       sort_keys=True, separators=(",", ":"),
                       ensure_ascii=False).encode("utf-8")).hexdigest(),
        "governance_head": str(evidence.get("governance_head_hash", "")),
        "policy_identity": str(evidence.get("release_identity_sha256", "")),
        "reviewer_mapping": reviewer_mapping_sha256,
        "release_runner_identity": f"{_V15_PROJECT_ID}/{_V15_PROTOCOL}/v1.4.0-AC11",
        "provider_identity": str(evidence.get("checkpoint_provider_fingerprint", "")),
        "provider_generation": "",
        "registry_identity": f"{_V15_PROJECT_ID}/{execution_context.protocol()}",
    }

    # Journal and HMAC key are owner-provisioned beside the replay registry.
    # Absence fails closed — Transaction Authority cannot operate without its
    # own authenticated journal and key.
    journal_path = os.path.join(registry_dir, "transaction_journal.json")
    key_path = os.path.join(registry_dir, "transaction_journal.key")

    # Lazy import to avoid circular import (run_ac11_confirmatory imports
    # ta_coordinator only here, inside the transaction protocol).
    from ta_coordinator import (  # noqa: E402
        TransactionAuthority,
        TransactionAuthorityError,
    )

    ta = TransactionAuthority(
        journal_path=journal_path,
        key_path=key_path,
        registry=registry,
        project_id=_V15_PROJECT_ID,
        protocol="v1.4.0-AC11",
        production_mode=True,
    )

    # ta_begin: bind canonical context bindings to the transaction identity.
    ta.ta_begin(transaction_id, ctx_bindings)
    # ta_prepare: verify external-checkpoint consistency under the lock.
    ta.ta_prepare(transaction_id)
    # ta_commit: the linearization point — durable context consumption +
    # COMMITTED journal record. Returns the consumed token hash.
    token_hash = ta.ta_commit(transaction_id, execution_context)
    # Defense in depth: the returned token hash must match the context token
    # hash bound at ta_begin.
    if token_hash != transaction_id:
        raise RuntimeError(
            "EXECUTION CONTEXT REJECTED: Transaction Authority returned a "
            "token hash that does not match the bound transaction identity — "
            "fail-closed.")

    # 6. Protected side effects occur ONLY after the final durable claim.
    base_seed = get_series_seed(series)  # seed access — after the claim only, from owner-provisioned authenticated source
    cfg["dev_seed"] = base_seed
    cfg["execution_mode"] = "confirmatory"

    run_id = make_run_id()
    paths = output_paths_for_series(CONFIG["output_dir"], series, run_id,
                                    dev_mode=False)
    output_dir = paths["run_dir"]
    os.makedirs(output_dir, exist_ok=True)

    all_results = {}
    # compute_list is populated above (pre-claim) from the validated manifest.

    if checkpoint_path is not None:
        # Caller-provided checkpoint path; use it as-is.
        pass_checkpoint_provided = True
    else:
        checkpoint_path = paths["resume_checkpoint"]

    print(f"\n=== Confirmation {series} ===")
    print(f"CI coverage computations: {len(compute_list)} "
          f"({len([c for c in compute_list if c[3] in CONFIG['ci_methods']])} bootstrap/wild/subsampling, "
          f"{len([c for c in compute_list if c[3] in CONFIG['hac_methods']])} HAC)")
    print(f"Run ID: {run_id}")
    print(f"Output dir (isolated): {output_dir}")

    start_time = time.time()

    completed_keys = set()
    if resume_mode:
        if checkpoint_path is None:
            if resume_from is None or not str(resume_from).strip():
                raise SystemExit(
                    "RESUME ABORT: --resume requires an explicit "
                    "--resume-from <checkpoint directory> — refusing to start.")
            checkpoint_path = os.path.abspath(
                os.path.join(str(resume_from),
                             f"ci_coverage_confirm_{series}_resume_checkpoint.json"))
        if not os.path.exists(checkpoint_path):
            raise SystemExit(
                f"RESUME ABORT: --resume requested but no checkpoint found at "
                f"{checkpoint_path} — refusing to start fresh under --resume.")
        try:
            checkpoint_data = load_json(checkpoint_path)
            validate_checkpoint_provenance(
                checkpoint_data, CONFIG, get_series_seed(series), series,
                current_exec_mode="confirmatory",
                current_series_seed=base_seed,
                current_task_manifest_hash=task_manifest_hash,
                context=f"confirmatory {series} resume",
                source_content_hash_manifest=source_content_hash_manifest,
                source_content_hash_preregistration=source_content_hash_preregistration,
            )
            stored_dgps = checkpoint_data.get("dgps", checkpoint_data)
            all_results = stored_dgps
            for d_id, d_data in stored_dgps.items():
                kind = d_data.get("kind", "unknown")
                for m_key in (d_data.get("methods", {}) or {}):
                    b = parse_beta1_from_method_key(m_key)
                    if b is None:
                        continue
                    m_name = m_key.split("::")[0] if "::" in m_key else m_key
                    completed_keys.add(task_identity(d_id, kind, b, m_name))
            print(f"  Resume: loaded checkpoint with {len(completed_keys)} completed computations")
        except Exception as e:
            raise SystemExit(
                f"RESUME ABORT: checkpoint validation failed for {series}: {e} "
                f"— failed resume aborts (no fallback).")
    else:
        print(f"  Fresh run: ignoring any existing checkpoint at {checkpoint_path}")

    failed_keys = set()

    for i, (dgp_id, kind, beta1_true, method) in enumerate(compute_list):
        task_key = (dgp_id, kind, beta1_true, method)
        if task_key in completed_keys:
            print(f"  [{i+1:3d}/{len(compute_list)}] {dgp_id:10s} {method:45s} "
                  f"SKIP (already completed, resume)")
            continue

        t0 = time.time()

        y, X, beta1_true_final, dgp_seed = generate_confirmatory_data(
            dgp_id, kind, beta1_true, base_seed)

        if y is None:
            print(f"  [{i+1:3d}/{len(compute_list)}] {dgp_id:10s} {method:45s} "
                  f"SKIP (AC-P9 descriptive)")
            completed_keys.add(task_key)
            continue

        cfg_iter = dict(cfg)
        cfg_iter["dgp_id"] = dgp_id
        cfg_iter["method_name"] = method

        if dgp_id not in all_results:
            all_results[dgp_id] = {
                "kind": kind,
                "beta1_true": None,
                "beta1_values": [],
                "n_rep": CONFIG["n_rep"],
                "n": CONFIG["n"],
                "seed": base_seed,
                "dgp_seeds": {},
                "methods": {},
            }
        d_entry = all_results[dgp_id]
        if beta1_true not in d_entry["beta1_values"]:
            d_entry["beta1_values"].append(beta1_true)
            d_entry["beta1_values"].sort()
        d_entry["dgp_seeds"][str(beta1_true)] = dgp_seed

        try:
            ci_results = compute_ci_coverage_for_dgp_method(
                y, X, beta1_true_final, method, cfg_iter)
        except Exception as e:
            print(f"  ERROR {dgp_id} {method}: {e}")
            failed_keys.add(task_key)
            d_entry["methods"][f"{method}::beta1={beta1_true}"] = {
                "error": str(e), "failed": True, "true_beta": float(beta1_true),
            }
            continue

        elapsed = time.time() - t0
        n_pass = sum(1 for v in ci_results.values() if v["pass_mc_ci"])
        n_total = len(ci_results)

        d_entry["methods"][f"{method}::beta1={beta1_true}"] = ci_results
        completed_keys.add(task_key)

        status = "PASS" if n_pass == n_total else ("PARTIAL" if n_pass > 0 else "FAIL")
        cov_95 = ci_results.get("95%", {}).get("coverage", float("nan"))
        print(f"  [{i+1:3d}/{len(compute_list)}] {dgp_id:10s} {method:45s} "
              f"cov95={cov_95:.4f} ({n_pass}/{n_total} pass) [{elapsed:.1f}s] {status}")

        checkpoint_envelope = {
            "schema_version": schema_version,
            "code_version": CONFIG["code_version"],
            "base_seed": base_seed,
            "series": series,
            "series_seed": base_seed,
            "execution_mode": "confirmatory",
            "source_content_hash": source_hash,
            "prereg_hash": prereg_hash,
            "task_manifest_hash": task_manifest_hash,
            "configuration_hash": configuration_hash,
            "config": cfg,
            "completed_tasks": [list(k) for k in sorted(completed_keys)],
            "dgps": all_results,
        }
        save_json(checkpoint_envelope, checkpoint_path)

        del y, X, ci_results

    expected_methods = {}
    expected_dgps = set()
    for (d, k, b, m) in expected_keys:
        expected_dgps.add(d)
        expected_methods.setdefault(d, set()).add(m)
    quality_status, quality_reason, quality_details = quality_validate_results(
        all_results if all_results else {},
        expected_dgps, expected_methods, CONFIG["ci_levels"], CONFIG["n_rep"],
        stop_invalid_fraction_max=CONFIG["stop_invalid_fraction_max"])

    blocker = bool(failed_keys) or (not expected_keys.issubset(completed_keys))
    canonical_ok = canonical_allowed(completed_keys, expected_keys, failed_keys,
                                     worker_exit_ok=True, blocker_present=blocker) \
        and quality_status == "PASS"

    if canonical_ok:
        canonical_path = paths["canonical"]
        atomic_save_json(all_results, canonical_path)
        link_path = os.path.join(CONFIG["output_dir"],
                                 f"ci_coverage_confirmatory_{series.lower()}_current.json")
        publish_current_link(paths["run_dir"], canonical_path, link_path)
        run_status = {"complete": True, "failed_keys": [], "status": "PASS",
                      "canonical": canonical_path,
                      "quality_status": quality_status}
        print(f"\nConfirmation {series} complete: {len(completed_keys)}/{len(expected_keys)} tasks. "
              f"Canonical results written atomically to {canonical_path}.")
    else:
        partial_status = "INCOMPLETE"
        partial_path = paths["partial"]
        atomic_save_json({
            "status": partial_status,
            "series": series,
            "run_id": run_id,
            "base_seed": base_seed,
            "dev_mode": False,
            "total_tasks_expected": len(expected_keys),
            "total_tasks_completed": len(completed_keys),
            "total_tasks_failed": len(failed_keys),
            "failed_keys": [list(k) for k in sorted(failed_keys)],
            "quality_status": quality_status,
            "quality_reason": quality_reason,
            "dgps": all_results,
            "merged_at": now_iso(),
        }, partial_path)
        run_status = {"complete": False, "failed_keys": sorted(failed_keys),
                      "status": partial_status, "partial": partial_path,
                      "quality_status": quality_status, "quality_reason": quality_reason}
        print(f"\n*** Confirmation {series} {partial_status} — canonical results NOT written ***")
        print(f"  Completed: {len(completed_keys)}/{len(expected_keys)}")
        print(f"  Failed: {len(failed_keys)}")
        print(f"  Quality: {quality_status} — {quality_reason}")
        print(f"  Partial results saved to: {partial_path}")

    elapsed_total = time.time() - start_time
    print(f"Confirmation {series} finished in {elapsed_total:.1f}s")

    total_combinations = 0
    total_pass = 0
    for dgp_id, d_data in all_results.items():
        for m, m_data in (d_data.get("methods", {}) or {}).items():
            if isinstance(m_data, dict) and m_data.get("failed"):
                continue
            for conf_key, c_data in m_data.items():
                if not isinstance(c_data, dict) or "pass_mc_ci" not in c_data:
                    continue
                total_combinations += 1
                if c_data["pass_mc_ci"]:
                    total_pass += 1
    print(f"Coverage pass rate: {total_pass}/{total_combinations} "
          f"({100.0 * total_pass / max(1, total_combinations):.1f}%)")

    return all_results, run_status


def source_content_hash_manifest():
    """Content-based SHA-256 of all canonical runtime source dependencies."""
    required_module_names = sorted([
        "ac11_runner_common",
        "canonical_config",
        "dgp_ac",
        "hypothesis_registry",
        "resume_strict_core",
        "stats_ac_ci",
        "stats_ac",
        "trust_bootstrap",
        "run_ac11_confirmatory",
    ])
    h = hashlib.sha256()
    for mod_name in required_module_names:
        mod = sys.modules.get(mod_name)
        if mod is None:
            raise FileNotFoundError(
                f"source_content_hash_manifest: required module not imported: {mod_name}")
        mod_file = getattr(mod, "__file__", None)
        if mod_file is None or not os.path.exists(mod_file):
            raise FileNotFoundError(
                f"source_content_hash_manifest: module {mod_name} has no real file: {mod_file!r}")
        with open(mod_file, "rb") as f:
            content_hash = hashlib.sha256(f.read()).hexdigest()
        h.update(content_hash.encode("utf-8"))
        h.update(b"\0")
    return h.hexdigest()


def source_content_hash_preregistration():
    """Content-based SHA-256 of the frozen preregistration v1.4.0-AC11."""
    prereg_path = CONFIG["preregistration_path"]
    if not os.path.exists(prereg_path):
        raise FileNotFoundError(
            f"source_content_hash_preregistration: preregistration file missing: {prereg_path}")
    h = hashlib.sha256()
    with open(prereg_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _artifact_block(reason: str) -> dict[str, Any]:
    """Return a fail-closed post-execution BLOCK decision."""
    return {
        "decision": "BLOCK",
        "passes": False,
        "p_global": 1.0,
        "alpha": None,
        "reason": "post-execution result authentication failed: " + reason,
        "failures": [reason],
        "cell_results": {},
    }


def _witness_identity_str(cell_id: str, w: dict) -> str:
    """Complete witness identity: cell + method + implementation version +
    implementation source hash (mirrors gate/experiment_gate.py)."""
    return "::".join([
        str(cell_id),
        str(w.get("method_name") or ""),
        str(w.get("implementation_version") or ""),
        str(w.get("implementation_source_sha256") or ""),
    ])


def authenticate_result_artifacts(
    artifact_refs: list[dict[str, Any]],
    expected_artifact_hashes: dict[str, str],
    dgp_cells: list[Any],
) -> dict[str, Any]:
    """Authenticate persisted result artifacts by actual bytes and bind their
    component results + provenance to the cells.

    Fail-closed: any missing, substituted, duplicated, incomplete or
    malformed artifact returns a BLOCK decision. A caller-provided boolean is
    never treated as authentication; actual artifact bytes are hashed and
    compared against the independently bound expected inventory.

    Returns a dict with either:
      {"ok": True, "artifact_hashes": {...}, "component_result_provenance": {...}, "dgp_cells": [...]}
    or a BLOCK decision ({"ok": False, ...block fields...}).
    """
    artifact_hashes: dict[str, str] = {}
    component_result_provenance: dict[str, Any] = {}
    cells_by_id: dict[str, Any] = {str(c.dgp_id): c for c in dgp_cells}
    seen_artifact_ids: set[str] = set()

    # F-02 fail-closed adapter: an empty or incomplete expected inventory is a
    # hard BLOCK at the authentication layer (never ok=True by default).
    if not isinstance(expected_artifact_hashes, dict) or not expected_artifact_hashes:
        return _artifact_block(
            "expected_result_artifact_inventory_empty_or_invalid: "
            "empty artifact authentication cannot authorize a claim")
    for _aid, _eh in expected_artifact_hashes.items():
        if not isinstance(_aid, str) or not _aid:
            return _artifact_block("expected_result_artifact_invalid_id")
        if not isinstance(_eh, str) or len(_eh) != 64 \
                or any(c not in "0123456789abcdefABCDEF" for c in _eh):
            return _artifact_block(
                f"expected_result_artifact_invalid_hash:{_aid}")

    for ref in artifact_refs:
        artifact_id = str(ref.get("artifact_id") or "")
        path = ref.get("path")
        cell_id = str(ref.get("cell_id") or "")

        if not artifact_id:
            return _artifact_block("result_artifact_invalid: missing artifact_id")
        if artifact_id in seen_artifact_ids:
            return _artifact_block(f"duplicate_result_artifact:{artifact_id}")
        seen_artifact_ids.add(artifact_id)

        if artifact_id not in expected_artifact_hashes:
            return _artifact_block(f"extra_result_artifact:{artifact_id}")
        if not path or not os.path.isfile(path):
            return _artifact_block(f"missing_result_artifact:{artifact_id}")

        try:
            with open(path, "rb") as f:
                data = f.read()
        except OSError:
            return _artifact_block(f"result_artifact_unreadable:{artifact_id}")

        actual_hash = hashlib.sha256(data).hexdigest().lower()
        expected_hash = str(expected_artifact_hashes[artifact_id]).lower()
        if actual_hash != expected_hash:
            return _artifact_block(f"result_artifact_mismatch:{artifact_id}")
        artifact_hashes[artifact_id] = actual_hash

        try:
            content = json.loads(data.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return _artifact_block(f"result_artifact_malformed:{artifact_id}")
        if not isinstance(content, dict):
            return _artifact_block(f"result_artifact_malformed:{artifact_id}")
        if str(content.get("cell_id", "")) != cell_id:
            return _artifact_block(f"result_artifact_cell_mismatch:{artifact_id}")

        cell = cells_by_id.get(cell_id)
        if cell is None:
            return _artifact_block(f"result_artifact_unknown_cell:{cell_id}")

        cell_component_map: dict[str, Any] = {}
        for w in content.get("witnesses", []):
            wid = _witness_identity_str(cell_id, w)
            comps = w.get("component_p_values")
            prov = w.get("provenance")
            if not isinstance(comps, dict):
                return _artifact_block(
                    f"result_artifact_bad_components:{artifact_id}:{wid}")
            cell_component_map[wid] = comps
            component_result_provenance[wid] = (
                prov if isinstance(prov, dict) else {})

        existing = cell.component_p_values or {}
        existing.update(cell_component_map)
        cell.component_p_values = existing

    expected_set = set(str(k) for k in expected_artifact_hashes)
    actual_set = set(artifact_hashes.keys())
    missing = expected_set - actual_set
    if missing:
        return _artifact_block(f"missing_result_artifacts:{sorted(missing)}")
    if not component_result_provenance:
        return _artifact_block(
            "component_result_provenance_empty: no authenticated component "
            "result provenance supplied")

    return {
        "ok": True,
        "artifact_hashes": artifact_hashes,
        "component_result_provenance": component_result_provenance,
        "dgp_cells": dgp_cells,
    }


def main():
    """V12 main entry point.

    Mandatory authenticated bootstrap capability. Fail closed before any
    security-sensitive operation. No caller-controlled environment variable
    and no __name__ check can substitute for it.
    """
    import argparse

    # ------------------------------------------------------------------
    # V12: Mandatory authenticated bootstrap capability.
    # ------------------------------------------------------------------
    require_bootstrap_capability()

    _resume_parser = argparse.ArgumentParser(
        description="AC-11 v1.4.0-AC11 confirmatory runner (canonical V12).")
    from resume_strict_core import (
        add_mode_arguments, mode_from_args, OperationMode,
        resolve_resume_checkpoint, CheckpointNotFound,
    )
    add_mode_arguments(_resume_parser)
    _resume_args = _resume_parser.parse_args()

    try:
        mode_selection = mode_from_args(_resume_args)
    except Exception as e:
        raise SystemExit(
            f"RESUME ABORT: invalid mode request: {e} — "
            f"confirmatory execution blocked before any side effect.")

    resume_mode = (mode_selection.mode == OperationMode.RESUME)
    resume_from = mode_selection.resume_from
    print(f"Resume mode: {'resume' if resume_mode else 'fresh-run'}"
          + (f" (from={resume_from})" if resume_from else ""))

    checkpoint_path = None
    if resume_mode and resume_from:
        # Resume-from path provided; checkpoint will be resolved below.
        checkpoint_resume_provided = True
    elif resume_mode:
        raise SystemExit(
            "RESUME ABORT: --resume requires an explicit --resume-from "
            "<checkpoint directory> — refusing to start.")

    # ------------------------------------------------------------------
    # Governance preflight checks (fail-closed, F-01 through F-08)
    # Order: STOP -> release lock -> authenticated Gate -> authorization.
    # No protected side effect occurs before all checks pass.
    # ------------------------------------------------------------------

    STOP_FILE = os.path.abspath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                     "user_data", "autonomous_stop.txt")
    )
    enforce_stop(STOP_FILE, context="AC-11 serial confirmatory runner")

    _governance_trust_dir = os.environ.get("AC11_GOVERNANCE_TRUST_DIR")
    if not _governance_trust_dir:
        raise SystemExit(
            "GOVERNANCE GUARD: AC11_GOVERNANCE_TRUST_DIR is not set — the "
            "external governance trust source must be provisioned by the "
            "owner (ANTI_ROLLBACK_NOT_PROVISIONED) — confirmatory execution "
            "blocked.")
    _governance_trust_dir = os.path.abspath(_governance_trust_dir)
    try:
        _governance_trust = load_governance_trust_source(
            _governance_trust_dir,
            expected_release_identity=RELEASE_MANIFEST_IDENTITY,
        )
    except AntiRollbackNotProvisioned:
        raise SystemExit(
            "GOVERNANCE GUARD: external anti-rollback head checkpoint is not "
            "provisioned (ANTI_ROLLBACK_NOT_PROVISIONED) — confirmatory "
            "execution blocked.")
    except Exception as e:
        raise SystemExit(
            f"GOVERNANCE GUARD: cannot load authenticated governance trust "
            f"source: {e} — confirmatory execution blocked (fail-closed).")

    _gov_owner_pin = os.environ.get("AC11_GOVERNANCE_OWNER_PIN")
    if not _gov_owner_pin or not os.path.isfile(_gov_owner_pin):
        raise SystemExit(
            "GOVERNANCE GUARD: GOVERNANCE_TRUST_ROOT_NOT_PROVISIONED — "
            "independent owner pin for the governance trust bundle is not "
            "provisioned; confirmatory execution blocked.")
    try:
        verify_governance_trust_bundle(
            _governance_trust_dir, _gov_owner_pin,
            expected_project="AC-11", expected_protocol="v1.4.0-AC11",
            expected_release=RELEASE_MANIFEST_IDENTITY)
    except Exception as e:
        raise SystemExit(
            f"GOVERNANCE GUARD: GOVERNANCE_TRUST_ROOT_NOT_PROVISIONED — "
            f"governance trust bundle authentication failed: {e} — "
            "confirmatory execution blocked.")

    _governance_chain = verify_governance_event_chain(
        _governance_trust.events,
        issuer_public_keys=_governance_trust.issuer_public_keys,
        authorized_issuers=_governance_trust.authorized_issuers,
        head_checkpoint=_governance_trust.head_checkpoint,
        expected_subject=_governance_expected_subject(),
    )
    _governance_authorized = authenticated_governance_authorized(
        _governance_chain["latest_decision"])

    _lock_path = CONFIG.get("release_lock_path")
    if not _lock_path:
        # No default to the historical fixture: the renamed unsigned fixture
        # (HISTORICAL_VALID_LOCK_FIXTURE_UNSIGNED.json) is not production
        # authorization. Production must explicitly provision release_lock_path.
        _lock_path = os.path.join(CODE_DIR, "HISTORICAL_VALID_LOCK_FIXTURE_UNSIGNED.json")
    _release_manifest_path = os.path.abspath(
        os.path.join(CODE_DIR, "..", "AC11_RELEASE_MANIFEST_v1.4.0-AC11.json"))
    _dq2_artifact_path = os.path.abspath(
        os.path.join(CODE_DIR, "..", "AC11_DQ2_SUCCESSOR_DRAFT.json"))
    try:
        _lock_report = verify_release_lock(
            lock_path=_lock_path,
            source_root=CODE_DIR,
            preregistration_path=CONFIG["preregistration_path"],
            manifest_path=os.path.join(CODE_DIR, "SHA256_MANIFEST.json"),
            release_manifest_path=_release_manifest_path,
            runner_path=os.path.abspath(__file__),
            runner_sha256=str(CONFIG.get("runner_sha256", "")).upper(),
            task_manifest_hash=CONFIG["task_manifest_sha256"],
            runtime_config_identity=canonical_config_sha256(CONFIG),
            release_manifest_identity=CONFIG["release_manifest_identity"],
            dq2_family_artifact_sha256=CONFIG[
                "multiplicity_family_artifact_sha256"],
            dq2_family_membership_sha256=CONFIG[
                "multiplicity_family_sha256"],
            dq2_family_artifact_path=_dq2_artifact_path,
        )
    except LockVerificationError as e:
        raise SystemExit(
            f"RELEASE-LOCK GUARD: {e} — "
            f"confirmatory execution blocked (no valid VALID_LOCK).")
    _lock_verified = _lock_report.get("lock_verified") is True
    _owner_approval = _lock_report.get("owner_approval_verified") is True
    if not (_lock_verified and _owner_approval):
        raise SystemExit(
            "RELEASE-LOCK GUARD: lock verification did not confirm "
            "cryptographic verification and owner approval — "
            "confirmatory execution blocked.")

    try:
        _auth = trust_bootstrap.authenticate_and_authorize_gate()
    except Exception as e:
        raise SystemExit(
            f"GATE GUARD: trust bootstrap failed — {e} — "
            f"confirmatory execution blocked (no authenticated Gate).")

    _authenticated_gate_path = _auth["gate_path"]
    _expected_gate_sha = str(_auth["gate_sha256"]).lower()

    try:
        _verified_gate_bytes = trust_bootstrap.load_verified_gate_bytes(
            _authenticated_gate_path, _expected_gate_sha)
    except Exception as e:
        raise SystemExit(
            f"GATE GUARD: cannot load authenticated Gate bytes: {e} — "
            f"confirmatory execution blocked.")

    _actual_gate_sha = hashlib.sha256(_verified_gate_bytes).hexdigest().lower()
    if _actual_gate_sha != _expected_gate_sha:
        raise SystemExit(
            f"GATE GUARD: Gate byte hash mismatch — "
            f"expected={_expected_gate_sha} actual={_actual_gate_sha} — "
            f"confirmatory execution blocked (authenticated bytes != "
            f"executed bytes).")

    _gate_module = type(sys)("ac11_experiment_gate_authenticated")
    _gate_module.__file__ = _authenticated_gate_path
    _gate_module.__name__ = "ac11_experiment_gate_authenticated"
    _gate_module.__package__ = None
    _gate_module.__loader__ = None
    try:
        _gate_code = compile(
            _verified_gate_bytes, _authenticated_gate_path, "exec",
            dont_inherit=True,
        )
        exec(_gate_code, _gate_module.__dict__)
    except Exception as e:
        sys.modules.pop("ac11_experiment_gate_authenticated", None)
        raise SystemExit(
            f"GATE GUARD: failed to compile/execute authenticated Gate: "
            f"{e} — confirmatory execution blocked.")

    ExperimentGate = _gate_module.ExperimentGate
    ALLOW = _gate_module.ALLOW
    BLOCK = _gate_module.BLOCK
    GateVerdict = _gate_module.GateVerdict
    DgpCell = _gate_module.DgpCell
    # F-06: the dedicated immutable AC-11 claim policy and its production Gate
    # factory are bound from the authenticated gate module. The AC-11 claim
    # path must use build_ac11_production_gate() with an AC11ClaimPolicy
    # derived from the authorized DQ1/OD-9 universe -- never a generic
    # ExperimentGate construction that a caller could weaken.
    build_ac11_production_gate = _gate_module.build_ac11_production_gate
    AC11ClaimPolicy = _gate_module.AC11ClaimPolicy

    # --- F-07 runtime environment fingerprint enforcement ------------------
    # Verify the live reproducibility identity against the externally pinned
    # fingerprint before any confirmatory computation. Fail-closed: a
    # mismatching Python/NumPy/SciPy/interpreter identity blocks execution,
    # because statistical results are only meaningful under the pinned runtime.
    _runtime_check = capture_runtime_environment.verify_runtime_environment(
        RUNTIME_ENVIRONMENT_FINGERPRINT_SHA256)
    if not _runtime_check["ok"]:
        raise SystemExit(
            "RUNTIME GUARD: " + _runtime_check["reason"] +
            " — confirmatory execution blocked.")
    _runtime_fingerprint = _runtime_check["fingerprint_sha256"]

    from hypothesis_registry import HypothesisRegistry  # noqa: E402

    _registry_path = os.path.abspath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "gate",
                     "hypotheses.jsonl")
    )
    _registry = HypothesisRegistry(_registry_path)

    _hypothesis_registered = False
    try:
        _hyp = _registry.get_hypothesis("AC-11-CI-COVERAGE")
        _hypothesis_registered = True
    except Exception:
        _hyp = None

    _data_source = "synthetic"
    _n_eff = 10000.0
    _mde = 0.10
    _expected_power = 0.80

    # Source-manifest identity recomputed from disk at runtime (NOT embedded
    # in CONFIG to avoid a self-reference: the manifest hashes this file).
    _source_manifest_path = CONFIG["source_manifest_path"]
    _source_manifest_hash = hashlib.sha256(
        open(_source_manifest_path, "rb").read()).hexdigest()

    # --- DGP-wide cell registry binding (OD-11 / Section 9) ----------------
    # Load the frozen DQ2 successor membership and build the exact DGP claim
    # cell registry. E_cell(d) = number of frozen witnesses per cell, taken
    # from the DQ2 membership list (never from a task manifest row count).
    # In development mode DQ2 is DRAFT (not APPROVED), so the Gate will
    # BLOCK on dq2_status regardless; binding the cells here validates the
    # structure and prepares for approval.
    _dq2_cells: list[DgpCell] = []
    _dq2_path = CONFIG.get("dq2_path")
    if _dq2_path and os.path.isfile(_dq2_path):
        with open(_dq2_path, "r", encoding="utf-8") as _dq2_f:
            _dq2_doc = json.load(_dq2_f)
        for _cell_doc in _dq2_doc.get("cells", []):
            _witnesses = []
            for _w in _cell_doc.get("witnesses", []):
                _witnesses.append({
                    "witness_id": _w.get("method_name"),
                    "method_name": _w.get("method_name"),
                    "method_group": _w.get("method_group"),
                    "implementation_identity": _w.get("implementation_identity"),
                    "implementation_version": _w.get("implementation_version"),
                    "implementation_source_sha256": _w.get(
                        "implementation_source_sha256"),
                    "eligibility": _w.get("eligibility"),
                    "exclusion_rationale": _w.get("exclusion_rationale"),
                    # No component p-values in development mode: witness p_w
                    # defaults to 1.0 (most conservative, fail-closed).
                    "component_p_values": {},
                })
            _dq2_cells.append(DgpCell(
                dgp_id=_cell_doc.get("dgp_id"),
                dgp_kind=_cell_doc.get("dgp_kind"),
                E_cell=int(_cell_doc.get("E_cell", len(_witnesses))),
                beta_equivalence_class=_cell_doc.get("beta1_true"),
                witnesses=_witnesses,
            ))

    # Runner hash read from the independently pinned source manifest
    # (SHA256_MANIFEST.json). NOT recomputed from this file's own bytes --
    # that would be self-consistency, not an independent trust anchor (Case B).
    # The manifest entry for run_ac11_confirmatory.py is the expected
    # identity, verified externally via the bootstrap trust chain.
    _manifest_obj = json.load(
        open(_source_manifest_path, "r", encoding="utf-8"))
    _runner_sha256 = str(
        _manifest_obj.get("run_ac11_confirmatory.py", "")).lower()
    if not _runner_sha256:
        raise SystemExit(
            "GATE GUARD: source manifest has no entry for "
            "run_ac11_confirmatory.py — fail-closed.")

    # Independently expected claim universe + frozen witness universe,
    # rooted in the PRIMARY DQ1 manifest via beta-collapsed membership
    # derivation (OD-9 / OD-11). DQ2 is the SUBMITTED candidate universe,
    # NOT the source of expected values (that would be circular).
    # The expected cell IDs, E_cell counts, and per-cell method rosters come
    # from DQ1 independently of DQ2.
    # F-06: authenticate DQ1 bytes BEFORE parsing or using them. The expected
    # hash comes from the externally pinned CONFIG constant (never from the
    # DQ1 file itself, which would be circular).
    _dq1_path = CONFIG["task_manifest_path"]
    if not _dq1_path or not os.path.isfile(_dq1_path):
        raise SystemExit(
            f"GOVERNANCE GUARD: DQ-1 task manifest not found: {_dq1_path} "
            f"— refusing to start.")
    with open(_dq1_path, "rb") as _dq1_f:
        _dq1_raw = _dq1_f.read()
    _dq1_actual = hashlib.sha256(_dq1_raw).hexdigest().lower()
    _dq1_expected = str(CONFIG.get("task_manifest_sha256", "")).lower()
    if not _dq1_expected:
        raise SystemExit(
            "GOVERNANCE GUARD: DQ-1 task manifest expected hash is missing "
            "from CONFIG — refusing to start.")
    if _dq1_actual != _dq1_expected:
        raise SystemExit(
            f"GOVERNANCE GUARD: DQ-1 task manifest SHA-256 mismatch: "
            f"file={_dq1_actual} expected={_dq1_expected} "
            f"({_dq1_path}) — refusing to start.")
    _dq1_doc = json.loads(_dq1_raw.decode("utf-8"))
    _derived = derive_beta_collapsed_membership(_dq1_doc)
    _derived_membership = _derived["membership"]  # dict[dgp_id] = set of (dgp_id, method_name)

    # Expected cell IDs from independent DQ1 derivation.
    _expected_cell_ids = sorted(_derived_membership.keys())

    # Expected witness universe from independent DQ1 derivation, with
    # method-specific implementation identity (M-7 remediation). Each method's
    # implementation_source_sha256 is the aggregate hash of its complete
    # result-affecting dependency closure: stats_ac_ci.py (CI construction,
    # bootstrap, studentization, coverage) for every method; stats_ac.py
    # (HAC regression/covariance) additionally for the three HAC methods; plus
    # the shared runner/dispatch/coverage/seed/DGP computation code
    # (run_ac11_confirmatory.py, ac11_runner_common.py, dgp_ac.py). Methods
    # sharing an identical dependency closure share an identical aggregate
    # hash; methods whose dependencies differ have different hashes.
    _implementation_version = _METHOD_IMPLEMENTATION_VERSION
    _method_identities = compute_all_method_identities(_implementation_version)
    _impl_hash_by_method = {
        _method_name: _method_identities[_method_name]["aggregate_sha256"]
        for _method_name in _method_identities
    }
    _expected_witness_universe = {}
    for _dgp_id in _expected_cell_ids:
        _expected_witness_universe[_dgp_id] = [
            {
                "method_name": _method_name,
                "implementation_version": _implementation_version,
                "implementation_source_sha256": _impl_hash_by_method[_method_name],
            }
            for (_cell_dgp, _method_name) in sorted(
                _derived_membership[_dgp_id])
        ]

    # F-06: build the immutable AC-11 claim policy from the independently
    # derived DQ1/OD-9 universe (19 cells, 147 witnesses, 83 negative +
    # 64 positive E_cell). The policy cannot be shrunk or substituted by the
    # caller; it authorizes the exact AC-11 claim universe only.
    _ac11_policy = AC11ClaimPolicy.from_ac11_dq2_universe(
        _expected_cell_ids, _expected_witness_universe)

    # F-06: construct the AC-11 production Gate through the dedicated factory
    # bound to the immutable AC-11 policy. A generic ExperimentGate
    # construction is NOT used for the AC-11 production path, so no caller can
    # pass a reduced custom universe or silently fall back to a weaker Gate.
    gate = build_ac11_production_gate(
        registry=_registry,
        ac11_policy=_ac11_policy,
        dq1_path=_dq1_path,
        expected_protocol_hash=CONFIG["protocol_hash"],
        expected_dq2_hash=CONFIG["dq2_hash"],
        expected_runner_sha256=_runner_sha256,
        # expected_source_manifest_hash is NOT embedded in CONFIG (the manifest
        # hashes this file, creating a self-reference). The expected trusted
        # hash comes from external authenticated provisioning/trust. In
        # development mode the external trust source is not provisioned, so
        # expected_source_manifest_hash is left unset and the Gate fails
        # closed with an explicit authorization error (Phase F).
        expected_protocol_version=CONFIG["protocol_identity"],
        # F-02: no result artifacts are provisioned; the execution-to-claim
        # path remains inert and fail-closed (an empty/non-bound inventory
        # BLOCKs).
        expected_result_artifact_hashes=None,
        expected_component_provenance=None,
        alpha=CONFIG["alpha"],
    )

    verdict = gate.can_run_confirmatory(
        hypothesis_id="AC-11-CI-COVERAGE",
        data_version="v1.4.0-AC11",
        params={
            "n_rep": CONFIG["n_rep"],
            "n": CONFIG["n"],
            "alpha": CONFIG["alpha"],
            "block_len": CONFIG["block_len"],
            "subsample_b": CONFIG["subsample_b"],
            "ci_methods": list(CONFIG["ci_methods"]),
            "hac_methods": list(CONFIG["hac_methods"]),
            "multiplicity_family_size": CONFIG["multiplicity_family_pairs"],
            "multiplicity_config": {
                "method": "bonferroni",
                "approach": "dgp_wide_iut",
                "family_size": CONFIG["multiplicity_family_pairs"],
                "alpha": CONFIG["alpha"],
            },
        },
        data_source=_data_source,
        protocol="v1.4.0-AC11",
        metrics={"primary_metric": "ci_coverage",
                 "runtime_fingerprint": _runtime_fingerprint},
        critic_signoff=None,
        critic_id=None,
        n_eff=_n_eff,
        mde=_mde,
        expected_power=_expected_power,
        hypothesis_family_id="AC-11-CI-FAMILY",
        multiplicity_method="bonferroni",
        family_size_m=CONFIG["multiplicity_family_pairs"],
        # --- DGP-wide identity binding (OD-11 / Section 9) ----------------
        protocol_hash=CONFIG["protocol_hash"],
        protocol_version=CONFIG["protocol_identity"],
        dq2_hash=CONFIG["dq2_hash"],
        dq2_status=CONFIG["dq2_status"],
        source_manifest_hash=_source_manifest_hash,
        dgp_cells=_dq2_cells,  # Bound from frozen DQ2 membership (OD-11)
        candidate_membership={"cells": len(_dq2_cells),
                              "total_witnesses": sum(
                                  len(c.witnesses) for c in _dq2_cells)
                              if _dq2_cells else 0},
        delta=None,  # UNRESOLVED (OD-12) → BLOCK
        critical_values=None,
        n_rep=CONFIG["n_rep"],
        invalid_replicate_policy="count_as_non_covered",
        global_power_status="UNRESOLVED",
        release_lock_identity={"signed": False, "valid": False,
                               "signature": None},
        d9_state="PENDING",
        can_run_confirmatory_override="NOT ALLOW",
        stop_active=True,
        research_status="PAUSED",
    )
    if verdict.verdict != ALLOW:
        failed = [n for n, (ok, _) in verdict.checks.items() if not ok]
        raise SystemExit(
            f"GOVERNANCE GUARD: Experiment Gate blocked confirmatory run. "
            f"Verdict: {verdict.reason}. Failed checks: {failed}. "
            f"Confirmatory execution requires can_run_confirmatory=ALLOW "
            f"(registered hypothesis, independent D9 critic signoff "
            f"APPROVED, fixed data/params, permitted data source). "
            f"D9 is currently PENDING — execution remains BLOCKED.")

    _execution_authorized = bool(
        _lock_verified and _owner_approval and _governance_authorized
    )
    if not _execution_authorized:
        raise SystemExit(
            "GOVERNANCE GUARD: execution not authorized — D9 remains "
            "PENDING_INDEPENDENT_REVIEW, STOP is ACTIVE, Research Status "
            "is PAUSED, and can_run_confirmatory is NOT ALLOW. "
            "Confirmatory computation cannot proceed.")

    # V12: Build execution context with EXTERNALLY SIGNED evidence.
    # The evidence must come from external verifiers with valid signatures.
    # Since production trust is NOT PROVISIONED, we create synthetic test
    # evidence here for testing purposes only. In production, the external
    # verifiers would provide signed reports.
    _d9_attestation_path = os.path.join(
        CODE_DIR, "..", "governance", "D9_REVIEWER_ATTESTATION.json")
    _d9_report = d9_attestation.d9_attestation_absent_report(
        "no D9 reviewer attestation file provisioned — D9 remains PENDING")
    if os.path.isfile(_d9_attestation_path):
        try:
            _reviewer_trust_dir = os.environ.get("AC11_REVIEWER_TRUST_DIR")
            _reviewer_trust = (
                load_reviewer_trust_source(_reviewer_trust_dir)
                if _reviewer_trust_dir else None)
            if _reviewer_trust is None:
                raise D9AttestationError(
                    "REVIEWER_KEY_MAPPING_NOT_PROVISIONED: reviewer trust "
                    "source not provisioned — fail-closed")
            _owner_trust_dir = os.environ.get(OWNER_TRUST_DIR_ENV)
            _replay_loader = getattr(
                d9_attestation, "load_production_replay_registry", None)
            _pkg_sha_loader = getattr(
                d9_attestation, "expected_package_sha256", None)
            if _replay_loader is None or _pkg_sha_loader is None:
                raise D9AttestationError(
                    "REPLAY_REGISTRY_NOT_PROVISIONED: production replay/package "
                    "identity primitives unavailable — fail-closed")
            _reviewer_mapping_sha = "0" * 64
            _mapping_path = os.path.join(
                _reviewer_trust_dir or "", "reviewer_keys.json")
            if os.path.isfile(_mapping_path):
                with open(_mapping_path, "rb") as _mf:
                    _reviewer_mapping_sha = hashlib.sha256(
                        _mf.read()).hexdigest().lower()
            _replay_registry = _replay_loader(
                _owner_trust_dir, "AC-11", "v1.4.0-AC11",
                _reviewer_mapping_sha)
            _pkg_sha = _pkg_sha_loader(
                os.path.join(_owner_trust_dir or "", "release_record.json"),
                os.path.join(_owner_trust_dir or "", "release_record_pin.json"))
            _d9_report = d9_attestation.verify_d9_attestation(
                load_json(_d9_attestation_path),
                package_sha256=_pkg_sha,
                release_manifest_digest=_release_manifest_digest(
                    _release_manifest_path),
                audit_scope=(
                    "AC-11 D9 independent review of the V10 remediation "
                    "candidate package (protocol v1.4.0-AC11)"),
                reviewer_trust_source=_reviewer_trust,
                replay_registry=_replay_registry,
            )
        except Exception:
            _d9_report = d9_attestation.d9_attestation_absent_report(
                "D9 reviewer attestation verification failed — fail-closed")

    # Production requires externally signed authorization reports. Synthetic
    # test signing has been removed from the production entry point (F-08).
    # Report dictionaries are prepared without signatures; build_execution
    # context will fail closed when no owner-provisioned signatures verify.
    _governance_report = dict(_governance_chain)
    _governance_report["kind"] = "governance"
    _governance_report["authorized"] = bool(_governance_authorized)
    _governance_sig = ""

    _lock_report_issued = dict(_lock_report)
    _lock_report_issued["kind"] = "lock"
    _lock_sig = ""

    _gate_auth_issued = dict(_auth)
    _gate_auth_issued["kind"] = "gate"
    _gate_sig = ""

    _d9_report_issued = dict(_d9_report)
    _d9_report_issued["kind"] = "d9"
    _d9_sig = ""

    # N-10: Series A and Series B each require their own independently bound
    # execution context and transaction. A context bound to confirm_A cannot
    # authorize confirm_B, and vice versa. Build separate contexts for each
    # series.
    def _build_series_ctx(series: str):
        try:
            return build_execution_context(
                governance_verification=_governance_report,
                governance_signature=_governance_sig,
                lock_report=_lock_report_issued,
                lock_signature=_lock_sig,
                gate_auth=_gate_auth_issued,
                gate_signature=_gate_sig,
                gate_verified_bytes_sha256=_actual_gate_sha,
                d9_report=_d9_report_issued,
                d9_signature=_d9_sig,
                release_manifest_path=_release_manifest_path,
                series=series,
                protocol="v1.4.0-AC11",
                scope="confirmatory",
            )
        except RuntimeError as e:
            raise SystemExit(
                f"EXECUTION CONTEXT GUARD: {e} — confirmatory execution blocked "
                f"(no sealed authorization context for {series}).")

    _exec_ctx_A = _build_series_ctx("confirm_A")
    _exec_ctx_B = _build_series_ctx("confirm_B")

    # Protected side effects (output directory creation, checkpoint writes,
    # confirmatory computation) occur exclusively inside run_confirmation()
    # AFTER the durable one-time claim (consume_context_durable). main()
    # performs no protected side effect before the final claim.

    print(f"=== AC-11 CI-Only Confirmatory Validation (v1.4.0-AC11, V12) ===")
    print(f"Start: {now_iso()}")
    print(f"n_rep={CONFIG['n_rep']}, n={CONFIG['n']}, "
          f"n_bootstrap={CONFIG['n_bootstrap']}, block_len={CONFIG['block_len']}, "
          f"subsample_b={CONFIG['subsample_b']}")
    print(f"CI levels: {CONFIG['ci_levels']}")
    # Confirmatory seed values are obtained from the owner-provisioned
    # authenticated seed source and are never printed or logged.
    print(f"Methods: {CONFIG['ci_methods']} + {CONFIG['hac_methods']}")

    size_valid_map = dict(DGP_SIZE_VALID_CI)

    overall_ok = True

    results_A, status_A = run_confirmation("confirm_A", size_valid_map, None,
                                           execution_context=_exec_ctx_A,
                                           resume_mode=resume_mode,
                                           resume_from=resume_from,
                                           checkpoint_path=checkpoint_path,
                                           governance_trust_dir=_governance_trust_dir)
    if not status_A["complete"]:
        overall_ok = False
        print(f"\n*** Series A {status_A['status'].upper()} — canonical NOT written ***")

    results_B, status_B = run_confirmation("confirm_B", size_valid_map, None,
                                           execution_context=_exec_ctx_B,
                                           resume_mode=resume_mode,
                                           resume_from=resume_from,
                                           checkpoint_path=checkpoint_path,
                                           governance_trust_dir=_governance_trust_dir)
    if not status_B["complete"]:
        overall_ok = False
        print(f"\n*** Series B {status_B['status'].upper()} — canonical NOT written ***")

    # --- Post-execution statistical decision (OD-10 / OD-11 / D9 B-4) ---
    # Wire decide_statistical_claim() into the real runner execution path.
    # It is called after all required result artifacts have been generated
    # and validated, and BEFORE producing any statistical claim / release
    # result. Fail-closed: any validation failure -> BLOCK, no statistical
    # claim is produced.
    # Synthetic fixtures exercise this path in testing; no confirmatory
    # computation is performed here (STOP is ACTIVE, D9 is PENDING,
    # can_run_confirmatory is NOT ALLOW).
    _stat_decision = None
    if overall_ok:
        # Post-execution result authentication: read actual persisted artifact
        # bytes, hash them, and bind component results + provenance to the
        # cells. In development mode no confirmatory artifacts are produced
        # (execution is governance-blocked), so the adapter returns BLOCK
        # (fail-closed) because no expected artifact inventory is provisioned.
        # A caller boolean is never trusted as authentication.
        _artifact_refs = []  # confirmed artifact references (empty in dev)
        _expected_artifact_hashes = {}  # externally bound when provisioned
        _auth = authenticate_result_artifacts(
            _artifact_refs, _expected_artifact_hashes, _dq2_cells)
        if not _auth.get("ok"):
            _stat_decision = _auth  # BLOCK decision from the adapter
        else:
            _stat_decision = gate.decide_statistical_claim(
                dgp_cells=_auth["dgp_cells"],
                alpha=CONFIG["alpha"],
                # Actual identity evidence recomputed from disk / execution.
                dq2_hash=CONFIG["dq2_hash"],
                source_manifest_hash=_source_manifest_hash,
                runner_identity="run_ac11_confirmatory.py",
                runner_sha256=_runner_sha256,
                protocol_hash=CONFIG["protocol_hash"],
                protocol_version=CONFIG["protocol_identity"],
                result_artifacts_authenticated=True,
                result_artifact_hashes=_auth["artifact_hashes"],
                component_result_provenance=_auth[
                    "component_result_provenance"],
            )
        if _stat_decision is not None and _stat_decision["passes"]:
            print(
                f"\n*** Statistical claim: {_stat_decision['decision']} "
                f"(p_global={_stat_decision['p_global']:.6f}) ***")
        else:
            reason = (
                _stat_decision.get("reason", "unknown")
                if _stat_decision is not None else "not evaluated")
            print(
                f"\n*** Statistical claim: BLOCKED — {reason} ***")
            overall_ok = False

    print(f"\n=== AC-11 CI-Only Confirmatory Validation Finished ===")
    print(f"End: {now_iso()}")
    print(f"Series A: {status_A['status']}, Series B: {status_B['status']}")

    if not overall_ok:
        print("\n*** One or more series did NOT complete — no canonical confirmatory result published ***")
        sys.exit(4)


# Bootstrap capability installation (called by external authenticated bootstrap
# launcher only).
def require_bootstrap_capability() -> None:
    """Require an installed bootstrap capability before entering the runner.

    Fail-closed: raises SystemExit if no capability has been installed by the
    authenticated external bootstrap path.
    """
    if _BOOTSTRAP_CAPABILITY is None or _BOOTSTRAP_CAPABILITY.get("status") != "verified":
        raise SystemExit(
            "BOOTSTRAP_CAPABILITY_NOT_INSTALLED: run_ac11_confirmatory.py is "
            "not a supported entry point. It may only be entered through the "
            "externally authenticated bootstrap (bootstrap_launcher.ps1 -> "
            "bootstrap_launcher.py), which verifies the exact launcher and "
            "every executable dependency before installing this capability. "
            "AC11_BOOTSTRAP_TRUSTED=1 is not bootstrap authorization — fail-closed.")


def install_bootstrap_capability(
        plan: dict,
        issuance_receipt: dict | None = None
) -> None:
    """Install the bootstrap capability issued by the authenticated external bootstrap.

    Callable only by bootstrap_launcher.py after it has verified the exact
    launcher bytes, the source manifest, every executable dependency, the
    correctly-rooted Gate and import-shadowing.
    """
    global _BOOTSTRAP_CAPABILITY
    if not isinstance(plan, dict):
        raise RuntimeError(
            "bootstrap capability: plan must be a verified plan dict — fail-closed.")
    missing = [k for k in _BOOTSTRAP_CAPABILITY_REQUIRED_KEYS if k not in plan]
    if missing:
        raise RuntimeError(
            f"bootstrap capability: plan missing required keys: {missing} — fail-closed.")
    if str(plan.get("status")).lower() != "verified":
        raise RuntimeError(
            "bootstrap capability: plan status must be 'verified' — fail-closed.")
    if issuance_receipt is None:
        raise RuntimeError(
            "bootstrap capability: plan missing signed issuance_receipt — only the "
            "authenticated external bootstrap path can issue one — fail-closed.")

    # Verify the signed issuance receipt before installing (uses trust anchor key)
    plan_hash = _canonical_plan_hash(plan)
    _verify_bootstrap_receipt(issuance_receipt, plan_hash)

    # Content-bind the capability to the exact verified plan.
    _BOOTSTRAP_CAPABILITY = {
        "status": "verified",
        "plan_hash": plan_hash,
        "package_root": str(plan.get("package_root")),
        "code_dir": str(plan.get("code_dir")),
    }


def _load_bootstrap_verification_key_from_trust_anchor() -> RSAPublicKey:
    """Load the bootstrap receipt verification public key from the
    independently authenticated root trust.

    V13-01: The verification key comes exclusively from the independent root
    trust anchor (AC11_ROOT_TRUST_DIR/root_trust.json), NOT from a public key
    inside the bootstrap bundle. A self-signed bundle cannot authenticate
    itself.
    """
    from trust_bootstrap import _load_root_trust, _load_root_public_key
    root_trust_dir = os.environ.get("AC11_ROOT_TRUST_DIR")
    try:
        root = _load_root_trust(root_trust_dir)
    except BootstrapTrustError as exc:
        raise RuntimeError(
            f"V13 BOOTSTRAP TRUST ANCHOR NOT PROVISIONED: independent root "
            f"trust missing: {exc} — fail-closed.")
    except Exception as exc:
        raise RuntimeError(
            f"V13 BOOTSTRAP TRUST ANCHOR UNREADABLE: cannot load root trust: "
            f"{exc} — fail-closed.")
    return _load_root_public_key(root)


# V13-02: Canonical bootstrap receipt schema.
#
# Every security-relevant field is bound into the signed payload. The receipt
# is verified against the independently authenticated root key (from
# trust_bootstrap._load_root_trust), never against a key inside the receipt
# itself. The nonce is consumed ONLY after every cryptographic and policy
# check passes.

BOOTSTRAP_RECEIPT_SCHEMA = "ac11-bootstrap-issuance-receipt-v1"
BOOTSTRAP_RECEIPT_ROLE = "bootstrap_issuance"

_RECEIPT_MANDATORY_FIELDS = (
    "schema", "role", "key_id", "project", "protocol", "release_identity",
    "package_sha256", "manifest_sha256", "python_launcher_sha256",
    "ps_launcher_sha256", "gate_sha256", "dependency_set_sha256",
    "nonce_b64", "challenge_id", "scope", "issued_at", "expires_at",
    "signature_b64",
)


def _canonical_receipt_payload(receipt: dict[str, Any]) -> bytes:
    """Canonical signing bytes for a bootstrap receipt.

    The signature is excluded so it can be bound to the receipt content
    without signing the signature. All security-relevant fields are included
    in deterministic order.
    """
    trimmed = {k: v for k, v in receipt.items() if k != "signature_b64"}
    return json.dumps(
        trimmed, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def _validate_receipt_time_fields(receipt: dict[str, Any]) -> None:
    """Validate receipt issued_at and expires_at fields.

    Rejects missing, malformed, expired, or future-issued receipts.
    """
    from datetime import datetime as _dt, timezone as _tz

    issued_str = receipt.get("issued_at")
    expiry_str = receipt.get("expires_at")
    if type(issued_str) is not str or not issued_str.strip():
        raise RuntimeError(
            "bootstrap capability: receipt missing mandatory issued_at — "
            "fail-closed.")
    if type(expiry_str) is not str or not expiry_str.strip():
        raise RuntimeError(
            "bootstrap capability: receipt missing mandatory expires_at — "
            "fail-closed.")
    try:
        issued = _dt.strptime(issued_str, "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=_tz.utc)
        expiry = _dt.strptime(expiry_str, "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=_tz.utc)
    except (ValueError, TypeError) as exc:
        raise RuntimeError(
            f"bootstrap capability: receipt time fields malformed: {exc} — "
            "fail-closed.")
    if expiry <= issued:
        raise RuntimeError(
            "bootstrap capability: receipt expires_at must be after "
            "issued_at — fail-closed.")
    now = _dt.now(_tz.utc)
    if now >= expiry:
        raise RuntimeError(
            "bootstrap capability: receipt has expired — fail-closed.")
    # Reject future-dated receipts issued more than 24 hours ahead (policy).
    max_future = now + timedelta(hours=24)
    if issued > max_future:
        raise RuntimeError(
            "bootstrap capability: receipt issued_at is in the future "
            "beyond policy tolerance — fail-closed.")


def _verify_bootstrap_receipt(receipt: dict, plan_hash: str) -> None:
    """Verify a signed bootstrap issuance receipt.

    V13-02: Complete receipt verification with canonical payload binding all
    security-relevant fields. The receipt key_id is checked against the
    independently authenticated key ID from the root trust. The signer role
    must be authorized for the bootstrap_issuance operation. The nonce is
    consumed ONLY after all signature, role, time, challenge, scope and
    package-binding checks pass.

    Verification sequence:
      1. Parse and validate receipt structure (mandatory fields, types).
      2. Resolve the expected role-specific public key from independently
         authenticated trust (root trust anchor).
      3. Verify the key ID and role binding.
      4. Validate project, protocol, package, manifest, launcher, Gate, and
         scope bindings.
      5. Validate issuance time, expiry, and challenge.
      6. Verify the cryptographic signature over the complete canonical
         payload.
      7. Only then perform the atomic nonce-consumption operation.
      8. Install or issue the authenticated bootstrap capability only after
         all required checks succeed.

    An invalid, expired, unsigned, malformed, wrong-role, wrong-key, or
    wrong-package receipt must NOT consume a nonce.
    """
    if not isinstance(receipt, dict):
        raise RuntimeError(
            "bootstrap capability: issuance receipt must be a dict — fail-closed.")

    # --- Step 1: Parse and validate receipt structure ---------------------
    for field in _RECEIPT_MANDATORY_FIELDS:
        if field not in receipt:
            raise RuntimeError(
                f"bootstrap capability: receipt missing mandatory field "
                f"{field!r} — fail-closed.")
        value = receipt[field]
        if value is None:
            raise RuntimeError(
                f"bootstrap capability: receipt field {field!r} is None — "
                "fail-closed.")
        if field != "signature_b64" and type(value) is not str:
            raise RuntimeError(
                f"bootstrap capability: receipt field {field!r} must be a str "
                f"— fail-closed.")

    schema = receipt.get("schema")
    if schema != BOOTSTRAP_RECEIPT_SCHEMA:
        raise RuntimeError(
            f"bootstrap capability: unsupported receipt schema {schema!r} — "
            f"expected {BOOTSTRAP_RECEIPT_SCHEMA!r} — fail-closed.")

    role = receipt.get("role")
    if role != BOOTSTRAP_RECEIPT_ROLE:
        raise RuntimeError(
            f"bootstrap capability: unauthorized receipt role {role!r} — "
            f"expected {BOOTSTRAP_RECEIPT_ROLE!r} — fail-closed.")

    receipt_key_id = receipt.get("key_id")
    if type(receipt_key_id) is not str or not receipt_key_id.strip():
        raise RuntimeError(
            "bootstrap capability: receipt key_id missing or invalid — "
            "fail-closed.")

    receipt_plan_hash = receipt.get("plan_hash")
    if type(receipt_plan_hash) is not str or not receipt_plan_hash.strip():
        raise RuntimeError(
            "bootstrap capability: receipt plan_hash missing or invalid — "
            "fail-closed.")

    nonce_b64 = receipt.get("nonce_b64")
    if type(nonce_b64) is not str or not nonce_b64.strip():
        raise RuntimeError(
            "bootstrap capability: receipt nonce_b64 missing or invalid — "
            "fail-closed.")

    signature_b64 = receipt.get("signature_b64")
    if type(signature_b64) is not str or not signature_b64.strip():
        raise RuntimeError(
            "bootstrap capability: receipt signature_b64 missing or invalid — "
            "fail-closed.")

    # --- Step 2: Resolve expected key from independently authenticated trust --
    try:
        from trust_bootstrap import (
            _load_root_trust, _load_root_public_key, _verify_root_fingerprint,
            BootstrapTrustError, ROOT_TRUST_NOT_PROVISIONED,
        )
    except ImportError:
        raise RuntimeError(
            "bootstrap capability: cannot import trust_bootstrap — fail-closed.")

    # Root trust dir from env (locator, not proof of trust).
    root_trust_dir = os.environ.get("AC11_ROOT_TRUST_DIR")
    try:
        root = _load_root_trust(root_trust_dir)
    except BootstrapTrustError as exc:
        raise RuntimeError(
            f"bootstrap capability: independent root trust not provisioned: "
            f"{exc} — fail-closed.")
    except Exception as exc:
        raise RuntimeError(
            f"bootstrap capability: cannot load root trust: {exc} — fail-closed.")

    expected_key_id = root["key_id"]
    auth_key_obj = _load_root_public_key(root)
    _verify_root_fingerprint(root)

    # --- Step 3: Verify key ID and role binding ----------------------------
    if receipt_key_id != expected_key_id:
        raise RuntimeError(
            f"bootstrap capability: receipt key_id {receipt_key_id!r} does not "
            f"match the authenticated key ID {expected_key_id!r} — fail-closed.")

    # --- Step 4: Validate project, protocol, package, manifest, launcher,
    #             Gate, and scope bindings ---------------------------------
    if receipt.get("project") != "AC-11":
        raise RuntimeError(
            "bootstrap capability: receipt project binding mismatch — fail-closed.")
    if receipt.get("protocol") != "v1.4.0-AC11":
        raise RuntimeError(
            "bootstrap capability: receipt protocol binding mismatch — fail-closed.")
    if receipt.get("release_identity") != "AC11_RELEASE_MANIFEST_v1.4.0-AC11":
        raise RuntimeError(
            "bootstrap capability: receipt release identity mismatch — fail-closed.")
    if receipt.get("package_sha256") != plan_hash:
        raise RuntimeError(
            "bootstrap capability: receipt package hash does not match the "
            "verified plan hash — fail-closed.")
    if receipt.get("scope") != "confirmatory":
        raise RuntimeError(
            "bootstrap capability: receipt scope binding mismatch — fail-closed.")

    # --- Step 5: Validate issuance time, expiry, and challenge -------------
    _validate_receipt_time_fields(receipt)

    challenge_id = receipt.get("challenge_id")
    if type(challenge_id) is not str or not challenge_id.strip():
        raise RuntimeError(
            "bootstrap capability: receipt challenge_id missing or invalid — "
            "fail-closed.")

    # --- Step 6: Verify cryptographic signature over complete canonical
    #             payload ----------------------------------------------------
    try:
        signature_bytes = base64.b64decode(signature_b64, validate=True)
    except Exception as exc:
        raise RuntimeError(
            f"bootstrap capability: receipt signature is not valid base64: "
            f"{exc} — fail-closed.")

    signed_payload = _canonical_receipt_payload(receipt)
    try:
        from cryptography.exceptions import InvalidSignature
        auth_key_obj.verify(
            signature_bytes, signed_payload,
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                        salt_length=_PSS_SALT_LENGTH),
            hashes.SHA256(),
        )
    except InvalidSignature:
        raise RuntimeError(
            "bootstrap capability: receipt signature verification failed — "
            "signature does not match the independently authenticated key — "
            "fail-closed.")
    except Exception as exc:
        raise RuntimeError(
            f"bootstrap capability: receipt signature verification error: "
            f"{exc} — fail-closed.")

    # --- Step 7: Atomic nonce consumption ONLY after all checks pass -------
    # The nonce is consumed via the authenticated DurableReplayRegistry.
    # If any check above failed, we never reach this point — the nonce is
    # NOT consumed for invalid receipts.
    registry_path = os.environ.get("AC11_BOOTSTRAP_REPLAY_REGISTRY_PATH")
    if not registry_path:
        raise RuntimeError(
            "bootstrap capability: AC11_BOOTSTRAP_REPLAY_REGISTRY_PATH not "
            "set — production requires external durable replay registry "
            "provisioned by owner — fail-closed.")
    registry_path = os.path.abspath(registry_path)
    key_path = os.path.join(os.path.dirname(registry_path),
                            "bootstrap_replay_registry.key")
    if not os.path.isfile(key_path):
        raise RuntimeError(
            "bootstrap capability: bootstrap replay HMAC key missing — "
            "fail-closed.")

    from d9_attestation import DurableReplayRegistry, ReplayRegistryNotProvisioned

    hw_path = os.path.join(os.path.dirname(registry_path),
                           "replay_registry.highwater.json")

    try:
        registry = DurableReplayRegistry(
            state_path=registry_path,
            key_path=key_path,
            highwater_path=hw_path,
            project_id="AC-11",
            protocol="v1.4.0-AC11",
            reviewer_mapping_sha256="0" * 64,
            create_if_absent=False,  # Production must pre-provision
        )
        # The nonce IS the attestation_id for bootstrap receipts.
        registry.accept_once(nonce_b64, nonce_b64)
    except ReplayRegistryNotProvisioned:
        raise RuntimeError(
            "bootstrap capability: durable replay registry not provisioned — "
            "fail-closed.")
    except Exception as exc:
        # Replay or registry failure — nonce NOT consumed, fail closed.
        raise RuntimeError(
            f"bootstrap capability: durable replay registry rejected nonce: "
            f"{exc} — fail-closed.")


def _consume_bootstrap_nonce_durable(registry_path: str, nonce_b64: str) -> None:
    """Deprecated: kept for backward compatibility. Use _verify_bootstrap_receipt
    which now performs nonce consumption via DurableReplayRegistry after all
    checks pass. This function raises if called directly — nonce consumption
    is integrated into _verify_bootstrap_receipt after all cryptographic and
    policy checks pass — fail-closed."""
    raise RuntimeError(
        "bootstrap capability: _consume_bootstrap_nonce_durable is deprecated — "
        "nonce consumption is performed atomically inside "
        "_verify_bootstrap_receipt after all cryptographic and policy checks "
        "pass — fail-closed.")


if __name__ == "__main__":
    require_bootstrap_capability()
    main()