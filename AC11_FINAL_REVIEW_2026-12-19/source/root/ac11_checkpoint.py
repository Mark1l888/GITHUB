"""
ac11_checkpoint.py — Stage 7 checkpoint identity, resume and durable writes.

Stage 6 defects repaired: no fsync; non-atomic save_json; incompatible
checkpoint silently "starting fresh" then overwritten; worker-specific manifest
hash; no CLI resume; no protected-seed validation on restore.

Durability vocabulary (kept distinct):
  * atomic replacement — os.replace of a fully written temp file (visible
    switch, no partially written target);
  * file-data durability — flush + os.fsync on the temp file before replace;
  * directory-metadata durability — attempted best-effort on POSIX only;
    CPython/Windows does not support directory fsync here and this is NOT
    claimed;
  * crash consistency — not proven by unit tests; application-level recovery
    is via strict identity refusal and preservation of corrupted/incompatible
    files.
"""

from __future__ import annotations

import json
import os
from typing import Any, Iterable, Mapping

from ac11_common import (
    atomic_write_json, canonical_json_sha256, validate_seed_not_protected,
)

__all__ = [
    "CheckpointError", "CheckpointIncompatible", "CheckpointCorrupt",
    "checkpoint_identity", "load_checkpoint", "save_checkpoint",
    "write_heartbeat", "merge_worker_results",
]

CHECKPOINT_SCHEMA = "ac11-stage7-checkpoint-v1"


class CheckpointError(RuntimeError):
    """Checkpoint operation refused (fail-closed)."""


class CheckpointIncompatible(CheckpointError):
    """Checkpoint provenance differs — hard refusal, never fresh start."""


class CheckpointCorrupt(CheckpointError):
    """Checkpoint is unreadable/corrupt — original is preserved."""


def _mandatory(value: Any, field: str) -> str:
    if value is None or (isinstance(value, str) and not value.strip()):
        raise CheckpointError(f"mandatory checkpoint identity field {field!r} missing")
    return str(value)


def checkpoint_identity(
    *,
    task_manifest_hash: str,
    config_identity: str,
    seed_identity: str,
    source_manifest_hash: str,
    preregistration_sha256: str,
    code_version: str,
    execution_mode: str,
    disposition_hash: str,
) -> str:
    """Partition-independent identity. Worker count / batching excluded."""
    payload = {
        "schema": CHECKPOINT_SCHEMA,
        "task_manifest_hash": _mandatory(task_manifest_hash, "task_manifest_hash"),
        "config_identity": _mandatory(config_identity, "config_identity"),
        "seed_identity": _mandatory(seed_identity, "seed_identity"),
        "source_manifest_hash": _mandatory(source_manifest_hash,
                                           "source_manifest_hash"),
        "preregistration_sha256": _mandatory(preregistration_sha256,
                                             "preregistration_sha256"),
        "code_version": _mandatory(code_version, "code_version"),
        "execution_mode": _mandatory(execution_mode, "execution_mode"),
        "disposition_hash": _mandatory(disposition_hash, "disposition_hash"),
    }
    return canonical_json_sha256(payload)


def _validate_stored_seeds(payload: Mapping[str, Any]) -> None:
    """No protected seed may be restored from a checkpoint into any RNG."""
    for key in ("base_seed", "series_seed", "seed", "resume_seed"):
        if key in payload and payload[key] is not None:
            validate_seed_not_protected(payload[key], context=f"checkpoint:{key}")


def load_checkpoint(path: str, expected_identity: str,
                    *, expect_incompatible: bool = False) -> dict[str, Any]:
    """Strict resume. Missing / corrupt / incompatible all refuse.

    There is no 'start fresh' path. The original file is never modified here.
    """
    expected_identity = _mandatory(expected_identity, "expected_identity")
    if not os.path.isfile(path):
        raise CheckpointError(
            f"resume requested but checkpoint is missing: {path} — refusing "
            f"fresh-start behavior (would overwrite incompatible results)")
    try:
        with open(path, "r", encoding="utf-8") as f:
            payload = json.load(f)
    except Exception as e:
        raise CheckpointCorrupt(
            f"checkpoint is corrupt/unreadable: {path}: {e} — original preserved")
    if not isinstance(payload, dict):
        raise CheckpointCorrupt(f"checkpoint is not an object: {path}")
    _validate_stored_seeds(payload)
    stored = payload.get("checkpoint_identity")
    if stored != expected_identity:
        raise CheckpointIncompatible(
            f"checkpoint identity mismatch: stored={stored!r} "
            f"expected={expected_identity!r} — refusing resume and refusing "
            f"to overwrite incompatible results at {path}")
    return payload


def save_checkpoint(path: str, payload: Mapping[str, Any],
                    expected_identity: str, *, fsync: bool = True) -> str:
    """Write checkpoint atomically; never overwrite an incompatible file."""
    expected_identity = _mandatory(expected_identity, "expected_identity")
    data = dict(payload)
    data["schema"] = CHECKPOINT_SCHEMA
    data["checkpoint_identity"] = expected_identity
    _validate_stored_seeds(data)
    if os.path.exists(path):
        current = load_checkpoint(path, expected_identity)
        if current.get("checkpoint_identity") != expected_identity:
            raise CheckpointIncompatible("existing checkpoint identity mismatch")
    return atomic_write_json(data, path, fsync=fsync)


def write_heartbeat(path: str, payload: Mapping[str, Any]) -> str:
    """Atomic heartbeat; identity is inherited from the checkpoint payload."""
    ident = payload.get("checkpoint_identity")
    return atomic_write_json({
        "heartbeat": dict(payload),
        "checkpoint_identity": _mandatory(ident, "checkpoint_identity"),
    }, path, fsync=True)


def merge_worker_results(results: Iterable[Mapping[str, Any]],
                         expected_task_ids: Iterable[str]) -> dict[str, Any]:
    """Deterministic merge with duplicate/missing/worker-failure detection."""
    expected = sorted(set(str(x) for x in expected_task_ids))
    merged: dict[str, Any] = {}
    duplicates: list[str] = []
    failures: list[str] = []
    unknown: list[str] = []
    for batch in results:
        if not isinstance(batch, Mapping):
            failures.append(f"non-mapping result: {batch!r}")
            continue
        if batch.get("worker_failed"):
            failures.append(str(batch.get("worker_id", "unknown")))
        for key, value in (batch.get("results") or {}).items():
            k = str(key)
            if k in merged:
                duplicates.append(k)
            if k not in expected:
                unknown.append(k)
            merged[k] = value
    missing = sorted(set(expected) - set(merged))
    return {
        "merged": {k: merged[k] for k in sorted(merged)},
        "duplicate_task_ids": sorted(set(duplicates)),
        "missing_task_ids": missing,
        "unknown_task_ids": sorted(set(unknown)),
        "failed_workers": sorted(set(failures)),
        "complete": not duplicates and not missing and not unknown and not failures,
    }
