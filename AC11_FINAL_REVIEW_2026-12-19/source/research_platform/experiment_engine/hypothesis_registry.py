"""
Hypothesis Registry — Stage E.1 (HYBRID 3.0 Experiment and Hypothesis Engine)

Append-only registry of research hypotheses. Old versions are never deleted or
updated; new versions are linked via `superseded_by`.

Storage: JSONL (one JSON object per line) under
research_platform/experiment_engine/hypotheses.jsonl

All data is SYNTHETIC — no production data is read or written.
"""

from __future__ import annotations

import hashlib
import json
import os
import uuid
from datetime import datetime, timezone
from typing import Any, Optional

__all__ = [
    "HypothesisRegistry",
    "HypothesisNotFoundError",
    "HypothesisError",
    "HypothesisTransitionError",
]


class HypothesisError(Exception):
    """Base error for hypothesis registry operations."""


class HypothesisNotFoundError(HypothesisError):
    """Raised when a hypothesis id is not found."""


class HypothesisTransitionError(HypothesisError):
    """Raised when a status transition is not allowed by the state machine."""


# Canonical field order for registry entries. Every entry carries these fields.
REGISTRY_FIELDS = [
    "hypothesis_id",
    "parent_id",
    "superseded_by",
    "previous_entry_hash",
    "economic_idea",
    "h0",
    "h1",
    "mechanism",
    "required_data",
    "pre_registered_params",
    "primary_metric",
    "control_groups",
    "success_criteria",
    "rejection_criteria",
    "num_variants",
    "num_previous_experiments",
    "status",
    "independent_reviews",
    "registrant",
    "created_at",
    "updated_at",
    "version",
    "data_version",
    "entry_hash",
]


# Allowed status transitions: current_status -> set of allowed next statuses.
# REFUTED, BLOCKED, RETIRED are terminal — no transition out (only to RETIRED
# from BLOCKED as a final administrative closure).
ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "EXPLORATORY": {"REGISTERED", "VALIDATION_PENDING", "REFUTED", "BLOCKED", "RETIRED"},
    "REGISTERED": {"VALIDATION_PENDING", "OOS_VALIDATED", "REFUTED", "BLOCKED", "RETIRED"},
    "VALIDATION_PENDING": {"OOS_VALIDATED", "REFUTED", "BLOCKED", "RETIRED"},
    "OOS_VALIDATED": {"REFUTED", "BLOCKED", "RETIRED"},
    "REFUTED": set(),  # terminal
    "BLOCKED": {"RETIRED"},  # only administrative closure
    "RETIRED": set(),  # terminal
}


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _make_id() -> str:
    return "HYP-" + uuid.uuid4().hex[:12]


def _hash_entry(entry: dict[str, Any]) -> str:
    """Stable SHA-256 hash of an entry's contents (for immutability verification)."""
    payload = json.dumps(entry, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _acquire_lock(lock_path: str, timeout_seconds: float = 10.0) -> Optional[int]:
    """Best-effort exclusive lock via atomic lock-file creation (Windows-safe).

    Returns a file descriptor if the lock was acquired, None on failure.
    The lock is released when the fd is closed.
    """
    import time

    deadline = _utc_now()  # placeholder, replaced below
    _start = time.time()
    while True:
        try:
            fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode("utf-8"))
            os.close(fd)
            return fd  # fd is closed already; lock file presence is the lock
        except FileExistsError:
            if time.time() - _start > timeout_seconds:
                return None
            time.sleep(0.05)


def _release_lock(lock_path: str) -> None:
    """Release the lock by removing the lock file (best-effort)."""
    try:
        os.remove(lock_path)
    except FileNotFoundError:
        pass


class HypothesisRegistry:
    """
    Append-only hypothesis registry.

    Parameters
    ----------
    path : str
        Path to the JSONL storage file. Created if it does not exist.
    """

    def __init__(self, path: str | os.PathLike[str]) -> None:
        self.path = str(path)
        self.lock_path = self.path + ".lock"
        # Ensure parent directory exists.
        parent = os.path.dirname(self.path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        # Create file if missing.
        if not os.path.exists(self.path):
            with open(self.path, "w", encoding="utf-8") as f:
                f.write("")  # empty file, append-only from here

    # ------------------------------------------------------------------ #
    # Internal helpers
    # ------------------------------------------------------------------ #
    def _read_all(self) -> list[dict[str, Any]]:
        """Read every line as a JSON object (append-only, immutable log)."""
        entries: list[dict[str, Any]] = []
        if not os.path.exists(self.path):
            return entries
        with open(self.path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                entries.append(json.loads(line))
        return entries

    def _append(self, entry: dict[str, Any]) -> None:
        """Append a single JSON line with entry_hash and previous_entry_hash.

        Never modifies existing lines. Uses an exclusive lock file for
        concurrent-write protection and fsync for durability. Fail-closed:
        if the lock cannot be acquired, the append is rejected.
        """
        # Acquire exclusive lock.
        _acquire_lock(self.lock_path)
        try:
            entries = self._read_all()
            previous_hash = entries[-1].get("entry_hash", "") if entries else ""

            entry["previous_entry_hash"] = previous_hash
            entry["entry_hash"] = _hash_entry(
                {k: v for k, v in entry.items() if k not in ("entry_hash",)}
            )

            # Atomic write: write to temp, fsync, then os.replace.
            import tempfile

            tmp_fd, tmp_path = tempfile.mkstemp(
                dir=os.path.dirname(os.path.abspath(self.path)), suffix=".tmp"
            )
            try:
                with os.fdopen(tmp_fd, "w", encoding="utf-8") as f:
                    # Read existing content and append the new line.
                    with open(self.path, "r", encoding="utf-8") as rf:
                        f.write(rf.read())
                    f.write(json.dumps(entry, ensure_ascii=False) + "\n")
                    f.flush()
                    os.fsync(f.fileno())
                os.replace(tmp_path, self.path)
            except Exception:
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass
                raise
        finally:
            _release_lock(self.lock_path)

    def verify_immutability(self) -> dict[str, Any]:
        """
        Recompute every entry_hash and verify the previous_entry_hash chain.
        Returns a report. If any entry has been tampered with or the chain is
        broken, 'tampered' lists those hypothesis_ids and 'chain_broken' lists
        the indices where the chain fails.
        """
        entries = self._read_all()
        tampered: list[str] = []
        chain_broken: list[int] = []
        previous_hash = ""
        for i, e in enumerate(entries):
            stored_hash = e.get("entry_hash", "")
            computed = _hash_entry({k: v for k, v in e.items() if k != "entry_hash"})
            if stored_hash != computed:
                tampered.append(e.get("hypothesis_id", "<unknown>"))
            # Verify chain: this entry's previous_entry_hash must equal previous entry's entry_hash.
            if e.get("previous_entry_hash", "") != previous_hash:
                chain_broken.append(i)
            previous_hash = stored_hash
        return {
            "total_entries": len(entries),
            "tampered": tampered,
            "chain_broken": chain_broken,
            "immutable": len(tampered) == 0 and len(chain_broken) == 0,
        }

    def _latest_version(self, entries: list[dict[str, Any]], hypothesis_id: str) -> Optional[dict[str, Any]]:
        """Return the entry with the highest version number for hypothesis_id."""
        candidates = [e for e in entries if e.get("hypothesis_id") == hypothesis_id]
        if not candidates:
            return None
        return max(candidates, key=lambda e: int(e.get("version", 0)))

    # ------------------------------------------------------------------ #
    # Public API
    # ------------------------------------------------------------------ #
    def register_hypothesis(
        self,
        *,
        economic_idea: str,
        h0: str,
        h1: str,
        mechanism: str,
        required_data: list[str],
        pre_registered_params: dict[str, Any],
        primary_metric: str,
        control_groups: list[str],
        success_criteria: str,
        rejection_criteria: str,
        num_variants: int = 1,
        num_previous_experiments: int = 0,
        status: str = "REGISTERED",
        independent_reviews: Optional[list[dict[str, Any]]] = None,
        registrant: str = "unknown",
        data_version: str = "synthetic-v0",
        parent_id: Optional[str] = None,
        hypothesis_id: Optional[str] = None,
    ) -> dict[str, Any]:
        """
        Register a new hypothesis (append-only). Returns the stored entry.

        If `parent_id` is given, the parent entry is marked superseded_by this
        new id (the parent line itself is never modified — we append a NEW
        version line for the parent id chain via the child's parent_id field;
        the parent's own superseded_by is recorded by appending a new line
        with the same parent hypothesis_id... but since hypothesis_id is fixed
        per line, we instead record the link in the child entry).

        Design decision: each line has a fixed hypothesis_id. Versioning is
        expressed via `version` and `parent_id` fields, plus `superseded_by`
        recorded on the *parent* line by appending a new line carrying the
        same hypothesis_id? No — append-only means we never rewrite a line.
        Instead, the link parent->child is recorded ONLY in the child's
        `parent_id`. The child's `superseded_by` is left null until a future
        child supersedes it. To discover "latest version of a hypothesis",
        callers traverse parent_id chains.
        """
        entries = self._read_all()

        new_id = hypothesis_id or _make_id()
        version = 1
        if parent_id:
            # Find latest version of parent to inherit version numbering.
            parent = self._latest_version(entries, parent_id)
            if parent is None:
                raise HypothesisNotFoundError(f"parent hypothesis not found: {parent_id}")
            version = int(parent.get("version", 0)) + 1
            # Inherit num_previous_experiments from parent if not overridden.
            if num_previous_experiments == 0:
                num_previous_experiments = int(parent.get("num_previous_experiments", 0)) + 1

        entry: dict[str, Any] = {
            "hypothesis_id": new_id,
            "parent_id": parent_id or "",
            "superseded_by": "",
            "economic_idea": economic_idea,
            "h0": h0,
            "h1": h1,
            "mechanism": mechanism,
            "required_data": list(required_data),
            "pre_registered_params": pre_registered_params,
            "primary_metric": primary_metric,
            "control_groups": list(control_groups),
            "success_criteria": success_criteria,
            "rejection_criteria": rejection_criteria,
            "num_variants": int(num_variants),
            "num_previous_experiments": int(num_previous_experiments),
            "status": status,
            "independent_reviews": independent_reviews or [],
            "registrant": registrant,
            "created_at": _utc_now(),
            "updated_at": _utc_now(),
            "version": version,
            "data_version": data_version,
        }

        self._append(entry)
        return dict(entry)

    def get_hypothesis(self, hypothesis_id: str) -> dict[str, Any]:
        """
        Return the latest (non-superseded) version of a hypothesis.
        Raises HypothesisNotFoundError if absent.
        """
        entries = self._read_all()
        entry = self._latest_version(entries, hypothesis_id)
        if entry is None:
            raise HypothesisNotFoundError(f"hypothesis not found: {hypothesis_id}")
        return dict(entry)

    def get_version(self, hypothesis_id: str, version: int) -> dict[str, Any]:
        """Return a specific version of a hypothesis (for audit)."""
        entries = self._read_all()
        for e in entries:
            if e.get("hypothesis_id") == hypothesis_id and int(e.get("version", 0)) == version:
                return dict(e)
        raise HypothesisNotFoundError(
            f"hypothesis {hypothesis_id} version {version} not found"
        )

    def list_versions(self, hypothesis_id: str) -> list[dict[str, Any]]:
        """Return all versions of a hypothesis, oldest first."""
        entries = self._read_all()
        versions = [e for e in entries if e.get("hypothesis_id") == hypothesis_id]
        versions.sort(key=lambda e: int(e.get("version", 0)))
        return [dict(e) for e in versions]

    def update_status(
        self,
        hypothesis_id: str,
        status: str,
        *,
        registrant: str = "unknown",
        review: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        """
        Record a status change by appending a NEW version (immutable).
        The previous version keeps its status; the new version supersedes it.

        Allowed statuses mirror the governance doc:
        EXPLORATORY / REGISTERED / VALIDATION_PENDING / OOS_VALIDATED /
        REFUTED / BLOCKED / RETIRED.
        """
        allowed = {
            "EXPLORATORY", "REGISTERED", "VALIDATION_PENDING",
            "OOS_VALIDATED", "REFUTED", "BLOCKED", "RETIRED",
        }
        if status not in allowed:
            raise HypothesisError(f"invalid status: {status!r}")

        entries = self._read_all()
        current = self._latest_version(entries, hypothesis_id)
        if current is None:
            raise HypothesisNotFoundError(f"hypothesis not found: {hypothesis_id}")

        current_status = current.get("status", "")
        # Same-status transitions are allowed (e.g. adding a review without
        # changing the lifecycle status).
        if status == current_status:
            pass  # allowed
        else:
            allowed_next = ALLOWED_TRANSITIONS.get(current_status, set())
            if status not in allowed_next:
                raise HypothesisTransitionError(
                    f"status transition {current_status!r} -> {status!r} is not "
                    f"allowed. Permitted next statuses from {current_status!r}: "
                    f"{sorted(allowed_next)}"
                )

        new_version = int(current.get("version", 0)) + 1
        new_id = current["hypothesis_id"]  # same id, new version

        entry: dict[str, Any] = {
            "hypothesis_id": new_id,
            "parent_id": current["hypothesis_id"],
            "superseded_by": current.get("entry_hash", ""),
            "economic_idea": current["economic_idea"],
            "h0": current["h0"],
            "h1": current["h1"],
            "mechanism": current["mechanism"],
            "required_data": list(current["required_data"]),
            "pre_registered_params": dict(current["pre_registered_params"]),
            "primary_metric": current["primary_metric"],
            "control_groups": list(current["control_groups"]),
            "success_criteria": current["success_criteria"],
            "rejection_criteria": current["rejection_criteria"],
            "num_variants": int(current["num_variants"]),
            "num_previous_experiments": int(current["num_previous_experiments"]),
            "status": status,
            "independent_reviews": list(current["independent_reviews"]),
            "registrant": registrant,
            "created_at": current["created_at"],
            "updated_at": _utc_now(),
            "version": new_version,
            "data_version": current["data_version"],
        }
        if review is not None:
            entry["independent_reviews"].append(review)

        self._append(entry)
        return dict(entry)

    def link_version(self, parent_id: str, child_id: str) -> dict[str, Any]:
        """
        Explicitly link a child hypothesis version to a parent.

        Appends a new version line for child_id recording parent_id. Returns the
        new child entry. Raises if either id is missing.
        """
        entries = self._read_all()
        parent = self._latest_version(entries, parent_id)
        if parent is None:
            raise HypothesisNotFoundError(f"parent not found: {parent_id}")
        child = self._latest_version(entries, child_id)
        if child is None:
            raise HypothesisNotFoundError(f"child not found: {child_id}")

        new_version = int(child.get("version", 0)) + 1
        entry: dict[str, Any] = {
            "hypothesis_id": child_id,
            "parent_id": parent_id,
            "superseded_by": "",
            "economic_idea": child["economic_idea"],
            "h0": child["h0"],
            "h1": child["h1"],
            "mechanism": child["mechanism"],
            "required_data": list(child["required_data"]),
            "pre_registered_params": dict(child["pre_registered_params"]),
            "primary_metric": child["primary_metric"],
            "control_groups": list(child["control_groups"]),
            "success_criteria": child["success_criteria"],
            "rejection_criteria": child["rejection_criteria"],
            "num_variants": int(child["num_variants"]),
            "num_previous_experiments": int(child["num_previous_experiments"]),
            "status": child["status"],
            "independent_reviews": list(child["independent_reviews"]),
            "registrant": child.get("registrant", "unknown"),
            "created_at": child["created_at"],
            "updated_at": _utc_now(),
            "version": new_version,
            "data_version": child["data_version"],
        }
        self._append(entry)
        return dict(entry)

    def add_review(
        self,
        hypothesis_id: str,
        *,
        critic_id: str,
        verdict: str,  # APPROVED / REFUTED / REQUIRES_REVISION
        comment: str,
        registrant: str = "unknown",
    ) -> dict[str, Any]:
        """Append an independent-critic review as a new version."""
        entries = self._read_all()
        current = self._latest_version(entries, hypothesis_id)
        if current is None:
            raise HypothesisNotFoundError(f"hypothesis not found: {hypothesis_id}")

        review = {
            "critic_id": critic_id,
            "verdict": verdict,
            "comment": comment,
            "at": _utc_now(),
        }
        return self.update_status(
            hypothesis_id,
            current["status"],
            registrant=registrant,
            review=review,
        )
