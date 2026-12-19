"""
ac11_release_lock.py — strict draft release-lock verification (Stage 7).

Stage 6 defects repaired: empty/missing/partial source lists accepted; unknown
schema accepted; missing task-manifest block or null hash accepted; missing /
wrong runtime config identity or seed formula identity accepted; three distinct
manifest hash algorithms; self-declared hashes used as proof.

CANONICAL IDENTITY DEFINITIONS (one per identity type):
  source_file_sha256            SHA-256 of raw file bytes.
  source_manifest_file_sha256   SHA-256 of raw manifest file bytes.
  source_manifest_content_sha256 SHA-256 of canonical JSON of the manifest
                                with '_manifest_hash' removed (self-reference
                                exclusion is explicit).
  task_manifest_canonical_sha256 ac11_common.canonical_task_manifest_hash —
                                schema + normalized tasks + dispositions.
  runtime_config_identity       ac11_common.semantic_config_identity.

A technically valid DRAFT lock is NOT execution permission. No approved lock
is created by Stage 7.
"""

from __future__ import annotations

import json
import os
from typing import Any

from ac11_common import (
    PREREGISTRATION_PINNED_SHA256, SEED_FORMULA_IDENTITY,
    TASK_DISPOSITION_SPEC_IDENTITY, canonical_json_sha256, file_sha256,
)

__all__ = [
    "LOCK_SCHEMA", "REQUIRED_SOURCE_FILES", "verify_release_lock",
    "build_draft_lock_fixture", "LockVerificationError",
]

LOCK_SCHEMA = "ac11-stage7-release-lock-v1"
DRAFT_STATUS = "DRAFT_NOT_APPROVED"
LOCK_VERSION = "stage7-candidate-draft-v0.1"
PROTOCOL_IDENTITY = "AC11 preregistration v1.4.0-AC11 / frozen three-arg Element 20"
CANDIDATE_IDENTITY = "AC11_STAGE7_DEVELOPMENT_CANDIDATE_v0.1"

REQUIRED_SOURCE_FILES = (
    # Authorization / delegation code (covered per Stage 8 acceptance #9).
    "ac11_broker.py",
    "ac11_broker_client.py",
    # Core / gate.
    "ac11_capability.py",
    "ac11_common.py",
    "ac11_execution_gate.py",
    "ac11_governance.py",
    "ac11_experiment_gate_adapter.py",
    # Audit.
    "ac11_audit.py",
    # Release lock itself (hashing its own bytes is deterministic and
    # non-circular: the lock records the file's current bytes; any change to
    # ac11_release_lock.py changes that hash and fails verification).
    "ac11_release_lock.py",
    # Checkpoint / dispatcher / protected entry.
    "ac11_checkpoint.py",
    "ac11_dispatcher.py",
    "ac11_protected_entry.py",
    # DGP / statistics / CI (previously omitted by Stage 7; B3).
    "dgp_ac.py",
    "stats_ac.py",
    "stats_ac_ci.py",
    # Runner candidate.
    "run_ac11_confirmatory_candidate.py",
)


class LockVerificationError(ValueError):
    """Typed, deterministic lock verification failure."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise LockVerificationError(message)


def _require_field(obj: dict[str, Any], key: str, context: str) -> Any:
    _require(key in obj, f"{context}: mandatory field {key!r} is missing")
    value = obj[key]
    _require(value is not None, f"{context}: mandatory field {key!r} is None")
    if isinstance(value, str):
        _require(value.strip() != "", f"{context}: mandatory field {key!r} is empty")
    return value


def verify_release_lock(
    lock_path: str,
    *,
    source_root: str,
    preregistration_path: str,
    manifest_path: str,
    task_manifest_hash: str,
    runtime_config_identity: str,
) -> dict[str, Any]:
    """Verify a DRAFT lock. Returns a verification report; raises on failure.

    Every mandatory source file must be listed exactly once and its recorded
    SHA-256 must match the actual bytes on disk. No self-declared hash is
    trusted. Approval status must be DRAFT_NOT_APPROVED; an approved lock is
    not part of this candidate and is rejected here (owner decision required).
    """
    ctx = "release lock"
    _require(os.path.isfile(lock_path), f"{ctx}: lock file missing: {lock_path}")
    try:
        with open(lock_path, "r", encoding="utf-8") as f:
            lock = json.load(f)
    except Exception as e:
        raise LockVerificationError(f"{ctx}: unreadable/invalid JSON: {e}")
    _require(isinstance(lock, dict), f"{ctx}: lock content is not an object")

    schema = _require_field(lock, "schema", ctx)
    _require(schema == LOCK_SCHEMA,
             f"{ctx}: unknown schema {schema!r}; supported={LOCK_SCHEMA!r}")
    candidate = _require_field(lock, "candidate_identity", ctx)
    _require(candidate == CANDIDATE_IDENTITY,
             f"{ctx}: candidate identity mismatch {candidate!r}")
    protocol = _require_field(lock, "protocol_identity", ctx)
    _require(protocol == PROTOCOL_IDENTITY,
             f"{ctx}: protocol identity mismatch {protocol!r}")
    status = _require_field(lock, "approval_status", ctx)
    _require(status == DRAFT_STATUS,
             f"{ctx}: approval_status={status!r}, expected {DRAFT_STATUS!r}; "
             f"no approved lock exists in Stage 7")
    version = _require_field(lock, "lock_version", ctx)
    _require(version == LOCK_VERSION, f"{ctx}: lock_version mismatch {version!r}")

    # Governance references block — mandatory, not optional.
    gov = _require_field(lock, "governance_references", ctx)
    _require(isinstance(gov, dict), f"{ctx}: governance_references is not an object")
    for key in ("dq1", "dq2", "dq3", "dq4", "dq5", "od1", "od3", "od5",
                "d9", "stop", "can_run_confirmatory", "release_lock"):
        value = _require_field(gov, key, f"{ctx}:governance_references")
        _require(str(value).upper() in ("OPEN", "NOT_APPROVED", "NOT ALLOW",
                                        "ACTIVE", "PROHIBITED",
                                        "DRAFT_NOT_APPROVED"),
                 f"{ctx}: governance_references.{key} is not a fail-closed value")

    # Preregistration identity: pinned hash AND actual bytes.
    preg = _require_field(lock, "preregistration", ctx)
    _require(isinstance(preg, dict), f"{ctx}: preregistration is not an object")
    preg_id = _require_field(preg, "identity", f"{ctx}:preregistration")
    _require(preg_id == "v1.4.0-AC11", f"{ctx}: preregistration identity mismatch")
    preg_sha = _require_field(preg, "sha256", f"{ctx}:preregistration")
    _require(os.path.isfile(preregistration_path),
             f"{ctx}: preregistration source missing: {preregistration_path}")
    actual_preg = file_sha256(preregistration_path).lower()
    _require(actual_preg == str(preg_sha).lower(),
             f"{ctx}: preregistration SHA-256 mismatch")
    _require(actual_preg == PREREGISTRATION_PINNED_SHA256.lower(),
             f"{ctx}: preregistration bytes do not match pinned identity")

    # Source list: complete, non-empty, no extras, no missing file, real hashes.
    sources = _require_field(lock, "source_files", ctx)
    _require(isinstance(sources, dict), f"{ctx}: source_files is not an object")
    _require(len(sources) >= len(REQUIRED_SOURCE_FILES),
             f"{ctx}: source_files has {len(sources)} entries, need at least "
             f"{len(REQUIRED_SOURCE_FILES)} (partial lists are rejected)")
    declared = set(sources)
    required = set(REQUIRED_SOURCE_FILES)
    _require(declared == required,
             f"{ctx}: source_files set mismatch: missing={sorted(required - declared)} "
             f"extra={sorted(declared - required)}")
    for name in REQUIRED_SOURCE_FILES:
        expected = _require_field(sources, name, f"{ctx}:source_files")
        fp = os.path.join(source_root, name)
        _require(os.path.isfile(fp), f"{ctx}: source file missing: {fp}")
        actual = file_sha256(fp).lower()
        _require(actual == str(expected).lower(),
                 f"{ctx}: source hash mismatch for {name}: "
                 f"lock={expected} actual={actual}")

    # Source-manifest identities: file hash AND canonical content hash.
    sm = _require_field(lock, "source_manifest", ctx)
    _require(isinstance(sm, dict), f"{ctx}: source_manifest is not an object")
    _require(os.path.isfile(manifest_path),
             f"{ctx}: source manifest file missing: {manifest_path}")
    file_hash = file_sha256(manifest_path).lower()
    recorded_file = str(_require_field(sm, "file_sha256", f"{ctx}:source_manifest")).lower()
    _require(recorded_file == file_hash,
             f"{ctx}: source manifest FILE hash mismatch")
    try:
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)
    except Exception as e:
        raise LockVerificationError(f"{ctx}: manifest unreadable: {e}")
    _require(isinstance(manifest, dict), f"{ctx}: manifest is not an object")
    _require("_manifest_hash" in manifest,
             f"{ctx}: manifest has no _manifest_hash field")
    content = {k: v for k, v in manifest.items() if k != "_manifest_hash"}
    content_hash = canonical_json_sha256(content)
    # Acceptance #4/#8: every execution-relevant module listed in the source
    # manifest must be bound by the lock, and vice versa. A newly introduced
    # runtime module that is present on disk / in the manifest but absent from
    # the lock's source_files makes verification fail (incomplete coverage is
    # detected, never silently accepted).
    manifest_files = manifest.get("source_files", [])
    _require(isinstance(manifest_files, list),
             f"{ctx}: source manifest source_files is not a list")
    manifest_set = set(manifest_files)
    _require(manifest_set == declared,
             f"{ctx}: source manifest files do not match lock source_files "
             f"(incomplete execution-source coverage): "
             f"manifest_not_in_lock={sorted(manifest_set - declared)} "
             f"lock_not_in_manifest={sorted(declared - manifest_set)}")
    recorded_content = str(
        _require_field(sm, "content_sha256", f"{ctx}:source_manifest")).lower()
    _require(recorded_content == content_hash,
             f"{ctx}: source manifest CONTENT hash mismatch")

    # Task manifest identity — MUST be the live canonical hash, never None.
    tm = _require_field(lock, "task_manifest", ctx)
    _require(isinstance(tm, dict), f"{ctx}: task_manifest is not an object")
    tm_hash = _require_field(tm, "canonical_sha256", f"{ctx}:task_manifest")
    _require(isinstance(task_manifest_hash, str) and task_manifest_hash.strip(),
             f"{ctx}: live task manifest hash is missing/empty")
    _require(str(tm_hash).lower() == task_manifest_hash.lower(),
             f"{ctx}: task manifest hash mismatch: "
             f"lock={tm_hash} live={task_manifest_hash}")
    tm_alg = _require_field(tm, "algorithm", f"{ctx}:task_manifest")
    _require(tm_alg == "ac11-stage7-task-manifest-v1",
             f"{ctx}: unknown task-manifest hash algorithm {tm_alg!r}")

    # Runtime config / seed / disposition identities — mandatory.
    cfg_id = _require_field(lock, "runtime_config_identity", ctx)
    _require(str(cfg_id) == runtime_config_identity,
             f"{ctx}: runtime config identity mismatch")
    seed_id = _require_field(lock, "seed_formula_identity", ctx)
    _require(str(seed_id) == SEED_FORMULA_IDENTITY,
             f"{ctx}: seed formula identity mismatch")
    disp_id = _require_field(lock, "task_disposition_spec_identity", ctx)
    _require(str(disp_id) == TASK_DISPOSITION_SPEC_IDENTITY,
             f"{ctx}: task disposition identity mismatch")

    return {
        "verified": True,
        "schema": schema,
        "approval_status": status,
        "source_files_verified": len(REQUIRED_SOURCE_FILES),
        "preregistration_sha256": actual_preg,
        "source_manifest_file_sha256": file_hash,
        "source_manifest_content_sha256": content_hash,
        "task_manifest_canonical_sha256": task_manifest_hash,
        "authorization_granted": False,
        "note": "technically valid DRAFT only — no execution permission",
    }


def build_draft_lock_fixture(
    *,
    source_root: str,
    preregistration_path: str,
    manifest_path: str,
    task_manifest_hash: str,
    runtime_config_identity: str,
) -> dict[str, Any]:
    """Build a technically complete DRAFT lock fixture (NOT approved)."""
    manifest = {}
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    content = {k: v for k, v in manifest.items() if k != "_manifest_hash"}
    return {
        "schema": LOCK_SCHEMA,
        "lock_version": LOCK_VERSION,
        "candidate_identity": CANDIDATE_IDENTITY,
        "protocol_identity": PROTOCOL_IDENTITY,
        "approval_status": DRAFT_STATUS,
        "governance_references": {
            "dq1": "OPEN", "dq2": "OPEN", "dq3": "OPEN", "dq4": "OPEN",
            "dq5": "OPEN", "od1": "NOT_APPROVED", "od3": "NOT_APPROVED",
            "od5": "NOT_APPROVED", "d9": "NOT_APPROVED", "stop": "ACTIVE",
            "can_run_confirmatory": "NOT ALLOW",
            "release_lock": "DRAFT_NOT_APPROVED",
        },
        "preregistration": {
            "identity": "v1.4.0-AC11",
            "sha256": file_sha256(preregistration_path),
        },
        "source_files": {
            name: file_sha256(os.path.join(source_root, name))
            for name in REQUIRED_SOURCE_FILES
        },
        "source_manifest": {
            "file_sha256": file_sha256(manifest_path),
            "content_sha256": canonical_json_sha256(content),
        },
        "task_manifest": {
            "algorithm": "ac11-stage7-task-manifest-v1",
            "canonical_sha256": task_manifest_hash,
        },
        "runtime_config_identity": runtime_config_identity,
        "seed_formula_identity": SEED_FORMULA_IDENTITY,
        "task_disposition_spec_identity": TASK_DISPOSITION_SPEC_IDENTITY,
    }
