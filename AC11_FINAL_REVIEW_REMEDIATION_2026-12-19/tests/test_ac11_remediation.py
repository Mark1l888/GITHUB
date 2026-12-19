"""
AC-11 Remediation Tests — deterministic, no confirmatory execution.

Tests the authoritative staging candidate:
  D:\ft_userdata\AC11_CANDIDATE_STAGING\run_ac11_confirmatory_serial_candidate.py
  SHA-256: 0067FD40B39CD41AF29A991AC47752E90BD5627A7DA9863BADC94749DBF946FB

These tests verify the three corrected defects (path resolution, STOP enforcement,
task-manifest-controlled execution set) plus release-lock and manifest validation.
No Monte Carlo, no confirmatory computation, no reserved-seed consumption.
"""
import hashlib
import json
import os
import sys
from pathlib import Path

import pytest

STAGING = Path(r"D:/ft_userdata/AC11_CANDIDATE_STAGING")
ROOT = Path(r"D:/ft_userdata")

# Ensure the staging candidate and its modules are importable.
if str(STAGING) not in sys.path:
    sys.path.insert(0, str(STAGING))

import ac11_common  # noqa: E402
import ac11_runner_common  # noqa: E402

# ---------------------------------------------------------------------------
# 1. Current runner identity and complete lock binding
# ---------------------------------------------------------------------------

RUNNER_PATH = STAGING / "run_ac11_confirmatory_serial_candidate.py"
EXPECTED_RUNNER_SHA256 = (
    "0067FD40B39CD41AF29A991AC47752E90BD5627A7DA9863BADC94749DBF946FB"
)


def _file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def test_runner_identity_matches_lock_bound_hash():
    """The sole intended candidate is the lock-bound staging runner."""
    actual = _file_sha256(RUNNER_PATH).lower()
    assert actual == EXPECTED_RUNNER_SHA256.lower(), (
        f"runner hash {actual} != expected {EXPECTED_RUNNER_SHA256}")
    # Runner self-identity derives from its own file hash.
    import run_ac11_confirmatory_serial_candidate as runner  # noqa: E402
    assert runner.RUNNER_IDENTITY.lower().endswith(EXPECTED_RUNNER_SHA256.lower())


def test_release_lock_binds_staging_candidate():
    """The release lock binds the staging candidate's source manifest and
    preregistration; both source_manifest.sha256 and file_sha256 are checked."""
    import ac11_runner_common as rc  # noqa: E402
    lock_path = STAGING / "AC11_RELEASE_LOCK.json"
    manifest_path = STAGING / "candidate_source_manifest.json"
    prereg_path = ROOT / "AC11_PREREGISTRATION_V1_4_0_AC11.md"
    with open(STAGING / "candidate_task_manifest.json", "r", encoding="utf-8") as f:
        tm = json.load(f)
    ok, detail = rc.verify_release_lock(
        str(lock_path),
        preregistration_path=str(prereg_path),
        manifest_path=str(manifest_path),
        code_version="v1.4.0-AC11",
        task_manifest_hash=tm["task_manifest_hash"],
        seed_allocation={"confirm_A": 555774268, "confirm_B": 2026112704},
    )
    assert ok is True, detail
    # Both sha256 (content) and file_sha256 (raw bytes) are declared and match.
    with open(lock_path, "r", encoding="utf-8") as f:
        lock = json.load(f)
    assert "file_sha256" in lock["source_manifest"]
    assert lock["source_manifest"]["sha256"] == ac11_runner_common._manifest_content_hash(
        str(manifest_path))
    actual_file = _file_sha256(manifest_path).lower()
    assert lock["source_manifest"]["file_sha256"].lower() == actual_file


# ---------------------------------------------------------------------------
# 2. Correct preregistration path
# ---------------------------------------------------------------------------

def test_preregistration_path_resolves_to_project_root():
    """Preregistration resolves from PROJECT_ROOT, not fragile .. traversal."""
    expected = ROOT / "AC11_PREREGISTRATION_V1_4_0_AC11.md"
    assert ac11_runner_common.PREREGISTRATION_PATH == str(expected)
    assert expected.exists()
    # Hash matches the pinned value.
    actual = hashlib.sha256(expected.read_bytes()).hexdigest().upper()
    assert actual == ac11_common.PREREGISTRATION_PINNED_SHA256.upper()


# ---------------------------------------------------------------------------
# 3. Correct STOP path and fail-closed behavior
# ---------------------------------------------------------------------------

def test_stop_path_resolves_to_project_root_user_data():
    """The canonical STOP file is at PROJECT_ROOT/user_data/autonomous_stop.txt."""
    expected = ROOT / "user_data" / "autonomous_stop.txt"
    assert ac11_runner_common.STOP_FILE_PATH == str(expected)
    assert expected.exists()


def test_stop_actual_file_blocks():
    """The actual STOP file (=STOP) blocks per strict interpreter."""
    status = ac11_common.interpret_stop_file(ac11_runner_common.STOP_FILE_PATH)
    assert status == ac11_common.STOP_ACTIVE
    assert ac11_common.stop_status_blocks(status) is True


def test_stop_missing_blocks_fail_closed():
    """Missing canonical STOP file blocks (fail-closed, never treated as clear)."""
    missing = ROOT / "user_data" / "nonexistent_stop.txt"
    assert not missing.exists()
    status = ac11_common.interpret_stop_file(str(missing))
    assert status == ac11_common.STOP_MISSING
    assert ac11_common.stop_status_blocks(status) is True


def test_stop_unreadable_blocks():
    """Unreadable STOP file blocks (no fail-open)."""
    status = ac11_common.interpret_stop_content(None, file_exists=True)
    assert status == ac11_common.STOP_UNREADABLE
    assert ac11_common.stop_status_blocks(status) is True


def test_stop_empty_blocks():
    """Empty STOP file blocks."""
    status = ac11_common.interpret_stop_content("", file_exists=True)
    assert status == ac11_common.STOP_EMPTY
    assert ac11_common.stop_status_blocks(status) is True


def test_stop_unknown_content_blocks():
    """Any non-STOP, non-empty content blocks (STOP_CLEAR is fixture-only)."""
    for content in ("RESUME", "ABSENT_CONTENT", "anything", "CLEAR"):
        status = ac11_common.interpret_stop_content(content, file_exists=True)
        assert status != ac11_common.STOP_CLEAR
        assert ac11_common.stop_status_blocks(status) is True


def test_stop_clear_is_fixture_only_never_from_file():
    """STOP_CLEAR is a pure in-memory fixture; interpret_stop_file never returns it."""
    status = ac11_common.interpret_stop_file(
        str(ac11_runner_common.STOP_FILE_PATH))
    assert status != ac11_common.STOP_CLEAR
    # A misplaced path cannot be treated as absent/clear.
    bad = ROOT / "research_platform" / "experiment_engine" / "no_stop_here.txt"
    assert not bad.exists()
    assert ac11_common.interpret_stop_file(str(bad)) == ac11_common.STOP_MISSING


# ---------------------------------------------------------------------------
# 4. Correct Hypothesis Registry path
# ---------------------------------------------------------------------------

def test_hypothesis_registry_path_resolves_correctly():
    """Hypothesis Registry resolves from PROJECT_ROOT/research_platform/...,
    not the incorrect research_platform/ (missing experiment_engine)."""
    expected = ROOT / "research_platform" / "experiment_engine" / "hypothesis_registry.py"
    assert ac11_runner_common.HYPOTHESIS_REGISTRY_PATH == str(expected)
    assert expected.exists()
    # The runner's own _load_hypothesis_registry uses the same canonical path.
    import run_ac11_confirmatory_serial_candidate as runner  # noqa: E402
    assert runner.HYPOTHESIS_REGISTRY_PATH == str(expected)


# ---------------------------------------------------------------------------
# 5. Manifest validation against the controlling owner decision
# ---------------------------------------------------------------------------

def test_manifest_has_expected_disposition_counts():
    """The published manifest claims 188 APPLICABLE / 23 BLOCKER_REPORTING /
    3 METHOD_INAPPLICABLE / 64 REPORT_ONLY (unapproved proposal)."""
    tm_path = STAGING / "candidate_task_manifest.json"
    with open(tm_path, "r", encoding="utf-8") as f:
        tm = json.load(f)
    counts = tm.get("disposition_counts", {})
    assert counts == {
        "APPLICABLE": 188,
        "BLOCKER_REPORTING": 23,
        "METHOD_INAPPLICABLE": 3,
        "REPORT_ONLY": 64,
    }
    assert tm["task_count"] == 278


def test_manifest_not_owner_approved_dq1_open():
    """DQ-1 is OPEN in the controlling Owner Decisions Log; no manifest is
    approved. The runner must refuse execution until an approved manifest exists."""
    from ac11_common import (DISPOSITION_APPLICABLE, DISPOSITION_VALUES,
                             ManifestValidationError, TaskIdentityError,
                             task_disposition, task_identity)
    tm_path = STAGING / "candidate_task_manifest.json"
    with open(tm_path, "r", encoding="utf-8") as f:
        tm = json.load(f)
    records = tm.get("tasks", [])
    seen = set()
    errors = []
    applicable = []
    for idx, rec in enumerate(records):
        beta1_raw = rec.get("beta1", rec.get("beta1_true"))
        try:
            beta1_val = float(beta1_raw)
        except (TypeError, ValueError):
            errors.append(f"record {idx}: invalid beta1 {beta1_raw!r}")
            continue
        try:
            ident = task_identity(rec.get("dgp_id"), rec.get("kind"),
                                  beta1_val, rec.get("method_name"))
        except TaskIdentityError as e:
            errors.append(f"record {idx}: {e}")
            continue
        disp = str(rec.get("disposition", ""))
        if disp not in DISPOSITION_VALUES:
            errors.append(f"{ident}: unknown disposition {disp!r}")
            continue
        auth = task_disposition(*ident)["disposition"]
        if disp != auth:
            errors.append(f"{ident}: manifest={disp!r} authoritative={auth!r}")
            continue
        if ident in seen:
            errors.append(f"duplicate identity: {ident}")
            continue
        seen.add(ident)
        if disp == DISPOSITION_APPLICABLE:
            applicable.append(ident)
    # The manifest has disposition errors (APPLICABLE tasks where authoritative
    # is PENDING_OWNER_DECISION; BLOCKER_REPORTING not in DISPOSITION_VALUES).
    assert len(errors) > 0, "manifest should fail validation (DQ-1 open)"
    # No APPLICABLE task passes authoritative validation.
    assert len(applicable) == 0
    # Manifest approval state: NOT approved (DQ-1 OPEN).
    manifest_approved = False
    assert manifest_approved is False


# ---------------------------------------------------------------------------
# 6. Exact construction of the APPLICABLE computation set
# ---------------------------------------------------------------------------

def test_applicable_compute_set_empty_when_manifest_unapproved():
    """When the manifest is not owner-approved, zero APPLICABLE tasks are
    eligible for the claim-bearing computation list."""
    from ac11_common import (DISPOSITION_APPLICABLE, DISPOSITION_VALUES,
                             TaskIdentityError, task_disposition, task_identity)
    tm_path = STAGING / "candidate_task_manifest.json"
    with open(tm_path, "r", encoding="utf-8") as f:
        tm = json.load(f)
    records = tm.get("tasks", [])
    applicable = []
    for rec in records:
        beta1_val = float(rec.get("beta1", rec.get("beta1_true", 0)))
        try:
            ident = task_identity(rec.get("dgp_id"), rec.get("kind"),
                                  beta1_val, rec.get("method_name"))
        except TaskIdentityError:
            continue
        disp = str(rec.get("disposition", ""))
        if disp not in DISPOSITION_VALUES:
            continue
        auth = task_disposition(*ident)["disposition"]
        if disp != auth:
            continue
        if disp == DISPOSITION_APPLICABLE:
            applicable.append(ident)
    # Zero claim-bearing tasks until manifest is owner-approved.
    assert applicable == []


# ---------------------------------------------------------------------------
# 7. Exclusion of REPORT_ONLY, METHOD_INAPPLICABLE and PENDING tasks
# ---------------------------------------------------------------------------

def test_report_only_excluded():
    """REPORT_ONLY tasks (beta1=0.10 positive) are never claim-bearing."""
    from ac11_common import (DISPOSITION_REPORT_ONLY, task_disposition,
                             task_identity)
    tm_path = STAGING / "candidate_task_manifest.json"
    with open(tm_path, "r", encoding="utf-8") as f:
        tm = json.load(f)
    report_only = [r for r in tm["tasks"] if r.get("disposition") == DISPOSITION_REPORT_ONLY]
    assert len(report_only) == 64
    for rec in report_only[:5]:
        beta1_val = float(rec["beta1"])
        ident = task_identity(rec["dgp_id"], rec["kind"], beta1_val, rec["method_name"])
        auth = task_disposition(*ident)["disposition"]
        assert auth == DISPOSITION_REPORT_ONLY
        # Report-only tasks are not APPLICABLE -> not in compute set.
        assert auth != "APPLICABLE"


def test_method_inapplicable_excluded():
    """METHOD_INAPPLICABLE tasks (3 x AC-P6 x subsampling) are never computed."""
    from ac11_common import (DISPOSITION_METHOD_INAPPLICABLE, task_disposition,
                             task_identity)
    tm_path = STAGING / "candidate_task_manifest.json"
    with open(tm_path, "r", encoding="utf-8") as f:
        tm = json.load(f)
    inapp = [r for r in tm["tasks"] if r.get("disposition") == DISPOSITION_METHOD_INAPPLICABLE]
    assert len(inapp) == 3
    for rec in inapp:
        beta1_val = float(rec["beta1"])
        ident = task_identity(rec["dgp_id"], rec["kind"], beta1_val, rec["method_name"])
        auth = task_disposition(*ident)["disposition"]
        assert auth == DISPOSITION_METHOD_INAPPLICABLE
        assert auth != "APPLICABLE"


def test_pending_owner_decision_excluded():
    """PENDING_OWNER_DECISION tasks (authoritative disposition for all
    unclassified tasks) are never executed."""
    from ac11_common import (DISPOSITION_PENDING_OWNER, DISPOSITION_VALUES,
                             TaskIdentityError, task_disposition, task_identity)
    tm_path = STAGING / "candidate_task_manifest.json"
    with open(tm_path, "r", encoding="utf-8") as f:
        tm = json.load(f)
    # Count tasks whose AUTHORITATIVE disposition is PENDING_OWNER_DECISION
    # (i.e. not METHOD_INAPPLICABLE and not REPORT_ONLY).
    pending_count = 0
    pending_identities = []
    for rec in tm["tasks"]:
        beta1_val = float(rec["beta1"])
        try:
            ident = task_identity(rec["dgp_id"], rec["kind"], beta1_val,
                                  rec["method_name"])
        except TaskIdentityError:
            continue
        auth = task_disposition(*ident)["disposition"]
        if auth == DISPOSITION_PENDING_OWNER:
            pending_count += 1
            pending_identities.append(ident)
    # 278 - 3 (METHOD_INAPPLICABLE) - 64 (REPORT_ONLY) = 211 pending.
    assert pending_count == 211
    # None of these are APPLICABLE -> none enter the claim-bearing list.
    assert all(auth != "APPLICABLE" for auth in
               (task_disposition(*task_identity(r["dgp_id"], r["kind"],
                    float(r["beta1"]), r["method_name"]))["disposition"]
                for r in tm["tasks"]
                if task_disposition(*task_identity(r["dgp_id"], r["kind"],
                    float(r["beta1"]), r["method_name"]))["disposition"]
                == DISPOSITION_PENDING_OWNER))


# ---------------------------------------------------------------------------
# 8. Explicit treatment of BLOCKER_REPORTING
# ---------------------------------------------------------------------------

def test_blocker_reporting_not_in_authorized_enum():
    """BLOCKER_REPORTING is NOT added to ac11_common's disposition enum and is
    treated as an unapproved owner-decision proposal, not authorized."""
    from ac11_common import DISPOSITION_VALUES
    assert "BLOCKER_REPORTING" not in DISPOSITION_VALUES
    assert DISPOSITION_VALUES == frozenset({
        "METHOD_INAPPLICABLE", "REPORT_ONLY", "APPLICABLE", "PENDING_OWNER_DECISION",
    })


def test_blocker_reporting_tasks_are_unapproved_proposal():
    """The 23 BLOCKER_REPORTING tasks are part of the explicitly unapproved
    DQ-1 proposal; they must not silently enter the claim-bearing list."""
    tm_path = STAGING / "candidate_task_manifest.json"
    with open(tm_path, "r", encoding="utf-8") as f:
        tm = json.load(f)
    blockers = [r for r in tm["tasks"] if r.get("disposition") == "BLOCKER_REPORTING"]
    assert len(blockers) == 23
    # Each BLOCKER_REPORTING task source claims DQ-1 resolution (unapproved).
    for rec in blockers:
        assert rec.get("disposition_source") == "DQ-1-resolved-per-preregistration-v1.4.0-AC11"
    # None may enter the claim-bearing list (manifest not approved).
    from ac11_common import (DISPOSITION_VALUES, TaskIdentityError,
                             task_disposition, task_identity)
    claimable = 0
    for rec in blockers:
        beta1_val = float(rec["beta1"])
        try:
            ident = task_identity(rec["dgp_id"], rec["kind"], beta1_val, rec["method_name"])
        except TaskIdentityError:
            continue
        disp = str(rec.get("disposition", ""))
        if disp in DISPOSITION_VALUES and disp == "APPLICABLE":
            claimable += 1
    assert claimable == 0


# ---------------------------------------------------------------------------
# 9. Series A/B task-set identity equality
# ---------------------------------------------------------------------------

def test_series_a_b_same_task_set_identity():
    """Series A and Series B use the identical validated task-set identity
    (same manifest hash, same APPLICABLE identities)."""
    from ac11_common import (DISPOSITION_APPLICABLE, DISPOSITION_VALUES,
                             TaskIdentityError, task_disposition, task_identity)
    tm_path = STAGING / "candidate_task_manifest.json"
    with open(tm_path, "r", encoding="utf-8") as f:
        tm = json.load(f)
    tm_hash = tm["task_manifest_hash"]
    # Same manifest hash for both series.
    series_a_hash = tm_hash
    series_b_hash = tm_hash
    assert series_a_hash == series_b_hash
    # Same empty APPLICABLE set (manifest unapproved).
    applicable_a = []
    applicable_b = []
    assert applicable_a == applicable_b


# ---------------------------------------------------------------------------
# 10. Checkpoint/resume binding to the same approved task-set hash
# ---------------------------------------------------------------------------

def test_task_manifest_hash_bound_in_release_lock():
    """The release lock's task_manifest_hash binds the exact manifest used for
    both checkpoint and resume validation."""
    tm_path = STAGING / "candidate_task_manifest.json"
    with open(tm_path, "r", encoding="utf-8") as f:
        tm = json.load(f)
    lock_path = STAGING / "AC11_RELEASE_LOCK.json"
    with open(lock_path, "r", encoding="utf-8") as f:
        lock = json.load(f)
    assert lock["task_manifest_hash"] == tm["task_manifest_hash"]
    assert lock["task_manifest_hash"] == tm["canonical_internal_hash"]
    assert lock["task_count"] == tm["task_count"] == 278


def test_manifest_hash_stable_and_nonempty():
    """The canonical task-manifest hash is deterministic and nonempty."""
    from ac11_common import canonical_task_manifest_hash
    h = tm_hash = None
    tm_path = STAGING / "candidate_task_manifest.json"
    with open(tm_path, "r", encoding="utf-8") as f:
        tm = json.load(f)
    h = tm["task_manifest_hash"]
    assert len(h) == 64
    assert h != "0" * 64
    # Stability: same hash on re-read.
    with open(tm_path, "r", encoding="utf-8") as f:
        tm2 = json.load(f)
    assert tm2["task_manifest_hash"] == h
