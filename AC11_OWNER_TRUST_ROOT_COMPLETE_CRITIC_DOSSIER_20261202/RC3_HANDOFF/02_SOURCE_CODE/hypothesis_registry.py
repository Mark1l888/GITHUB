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

__all__ = ["HypothesisRegistry", "HypothesisNotFoundError", "HypothesisError"]


class HypothesisError(Exception):
    """Base error for hypothesis registry operations."""


class HypothesisNotFoundError(HypothesisError):
    """Raised when a hypothesis id is not found."""


# Canonical field order for registry entries. Every entry carries these fields.
REGISTRY_FIELDS = [
    "hypothesis_id",
    "parent_id",
    "superseded_by",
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
]


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _make_id() -> str:
    return "HYP-" + uuid.uuid4().hex[:12]


def _hash_entry(entry: dict[str, Any]) -> str:
    """Stable SHA-256 hash of an entry's contents (for immutability verification)."""
    payload = json.dumps(entry, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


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
        """Append a single JSON line with entry_hash. Never modifies existing lines."""
        entry["entry_hash"] = _hash_entry({k: v for k, v in entry.items() if k != "entry_hash"})
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def verify_immutability(self) -> dict[str, Any]:
        """
        Recompute every entry_hash and compare to stored. Returns a report.
        If any entry has been tampered with, 'tampered' lists those hypothesis_ids.
        """
        entries = self._read_all()
        tampered: list[str] = []
        for e in entries:
            stored_hash = e.get("entry_hash", "")
            computed = _hash_entry({k: v for k, v in e.items() if k != "entry_hash"})
            if stored_hash != computed:
                tampered.append(e.get("hypothesis_id", "<unknown>"))
        return {
            "total_entries": len(entries),
            "tampered": tampered,
            "immutable": len(tampered) == 0,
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

        # Mark previous latest as superseded by the new id? No — same hypothesis_id,
        # new version. We record superseded_by on the OLD version by appending a
        # NEW line with same hypothesis_id but that would duplicate. Instead we
        # keep immutability: old line untouched. New version line references parent.
        new_version = int(current.get("version", 0)) + 1
        new_id = current["hypothesis_id"]  # same id, new version

        entry: dict[str, Any] = {
            "hypothesis_id": new_id,
            "parent_id": current["hypothesis_id"],
            "superseded_by": "",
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
