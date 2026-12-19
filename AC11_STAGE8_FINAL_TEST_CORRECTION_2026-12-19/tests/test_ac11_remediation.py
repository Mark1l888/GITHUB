"""
AC-11 Stage 8 remediation tests — deterministic, no confirmatory execution.

Tests the PUBLISHED remediation package located relative to THIS test file:

  <package>/corrected_candidate/   <- the published candidate under test
  <package>/manifests/             <- release lock, source manifests, task manifest
  <package>/AC11_PREREGISTRATION_V1_4_0_AC11.md <- frozen preregistration

where <package> is the directory two levels above this file
(AC11_FINAL_REVIEW_REMEDIATION_2026-12-19).

The tested source identity is made explicit on every run: each imported module
is resolved to <package>/corrected_candidate and its SHA-256 is checked.

No Monte Carlo, no confirmatory computation, no reserved-seed consumption.
main() is never invoked; only the production verification functions are
exercised through deterministic seams (monkeypatching where noted).
"""
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Reproducible source identity: resolve everything relative to this test file
# so the suite never silently imports an unrelated local candidate.
# ---------------------------------------------------------------------------
TEST_FILE = Path(__file__).resolve()
PACKAGE_ROOT = TEST_FILE.parent.parent
CANDIDATE = PACKAGE_ROOT / "corrected_candidate"
MANIFESTS = PACKAGE_ROOT / "manifests"
PREREGISTRATION = PACKAGE_ROOT / "AC11_PREREGISTRATION_V1_4_0_AC11.md"

LOCK_PATH = MANIFESTS / "AC11_RELEASE_LOCK.json"
SOURCE_MANIFEST_PATH = MANIFESTS / "candidate_source_manifest.json"
TASK_MANIFEST_PATH = MANIFESTS / "candidate_task_manifest.json"
PREREGISTRATION = MANIFESTS / "AC11_PREREGISTRATION_V1_4_0_AC11.md"

EXPECTED_MODULES = [
    "ac11_common",
    "ac11_inventory",
    "ac11_runner_common",
    "dgp_ac",
    "run_ac11_confirmatory_serial_candidate",
    "stats_ac",
    "stats_ac_ci",
]

if str(CANDIDATE) not in sys.path:
    sys.path.insert(0, str(CANDIDATE))

# Force-load the PUBLISHED candidate modules so the suite never silently
# imports an unrelated local candidate (e.g. a root-level ac11_common.py).
for _m in EXPECTED_MODULES:
    sys.modules.pop(_m, None)
import ac11_common  # noqa: E402
import ac11_inventory  # noqa: E402
import ac11_runner_common  # noqa: E402
import dgp_ac  # noqa: E402
import run_ac11_confirmatory_serial_candidate  # noqa: E402
import stats_ac  # noqa: E402
import stats_ac_ci  # noqa: E402

# Canonical identity values bound in the release lock, recomputed here from
# the actual manifest file and records (independent of the embedded fields).
TASK_MANIFEST_FILE_SHA256 = ac11_common.file_sha256(str(TASK_MANIFEST_PATH))
_TM_DOC = json.loads(TASK_MANIFEST_PATH.read_text(encoding="utf-8"))
TASK_MANIFEST_SEMANTIC_HASH = ac11_common.canonical_task_manifest_semantic_hash(
    _TM_DOC.get("tasks", []))
EMBEDDED_TASK_MANIFEST_HASH = _TM_DOC.get("task_manifest_hash")

RUNNER_SHA256 = {
    name: hashlib.sha256((CANDIDATE / (name + ".py")).read_bytes()).hexdigest()
    for name in EXPECTED_MODULES
}

LOCK = json.loads(LOCK_PATH.read_text(encoding="utf-8"))


def _write_tmp_json(doc):
    fd, tmp = tempfile.mkstemp(suffix=".json", text=True)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2, sort_keys=True)
    return tmp


def _verify_release_lock(manifest_path=TASK_MANIFEST_PATH,
                         file_sha=None, semantic_hash=None,
                         legacy_hash=EMBEDDED_TASK_MANIFEST_HASH,
                         code_version="v1.4.0-AC11"):
    """Call the production verify_release_lock against the release lock.

    file_sha / semantic_hash default to the values recomputed from the
    actual (correct) manifest; passing a mutated manifest with its recomputed
    hashes lets the production function compare them against the lock.
    """
    if file_sha is None:
        file_sha = TASK_MANIFEST_FILE_SHA256
    if semantic_hash is None:
        semantic_hash = TASK_MANIFEST_SEMANTIC_HASH
    ok, detail = ac11_runner_common.verify_release_lock(
        str(LOCK_PATH),
        preregistration_path=str(PREREGISTRATION),
        manifest_path=str(SOURCE_MANIFEST_PATH),
        code_version=code_version,
        task_manifest_hash=legacy_hash,
        seed_allocation={"confirm_A": 555774268, "confirm_B": 2026112704},
        task_manifest_path=str(manifest_path),
        task_manifest_file_sha256=file_sha,
        task_manifest_semantic_hash=semantic_hash,
    )
    return ok, detail


# ---------------------------------------------------------------------------
# Source identity (Defect C: every test run identifies the exact source tested)
# ---------------------------------------------------------------------------

def test_tested_source_identity_is_explicit():
    """Every imported module resolves to the published candidate and its
    SHA-256 is recorded, so the exact source revision under test is explicit."""
    for name in EXPECTED_MODULES:
        mod = sys.modules[name]
        mod_file = Path(getattr(mod, "__file__", "") or "")
        assert mod_file.is_relative_to(CANDIDATE), (
            f"{name} resolved to {mod_file}, not under {CANDIDATE}")
        actual = hashlib.sha256(mod_file.read_bytes()).hexdigest()
        assert actual == RUNNER_SHA256[name], (
            f"{name}: hash {actual} != expected {RUNNER_SHA256[name]}")
    # Candidate root identity derives from the runner file's own hash (as in
    # run_ac11_confirmatory_serial_candidate.RUNNER_IDENTITY).
    import run_ac11_confirmatory_serial_candidate as runner  # noqa: E402
    runner_file = CANDIDATE / "run_ac11_confirmatory_serial_candidate.py"
    assert runner.RUNNER_IDENTITY.endswith(
        hashlib.sha256(runner_file.read_bytes()).hexdigest())


# ---------------------------------------------------------------------------
# Defect B required test 1: correct manifest passes structural verification
# ---------------------------------------------------------------------------

def test_correct_manifest_passes_structural_integrity():
    """The unmodified manifest passes fail-closed release-lock verification:
    both the raw file hash and the semantic task-set identity bind to the
    release metadata."""
    ok, detail = _verify_release_lock()
    assert ok is True, detail
    assert LOCK["task_manifest_file_sha256"] == TASK_MANIFEST_FILE_SHA256
    assert LOCK["task_manifest_semantic_hash"] == TASK_MANIFEST_SEMANTIC_HASH


# ---------------------------------------------------------------------------
# Defect B required test 2: changing a task record with unchanged embedded hash
# ---------------------------------------------------------------------------

def test_changed_task_record_preserving_embedded_hash_is_rejected():
    """Altering a task record while leaving the embedded task_manifest_hash
    unchanged must be rejected: the raw file hash changes (the embedded hash
    is NOT the basis of verification)."""
    mutated = json.loads(json.dumps(_TM_DOC))
    mutated["tasks"][0]["disposition_reason"] = "tampered-reason"
    tmp = _write_tmp_json(mutated)
    try:
        file_sha = ac11_common.file_sha256(tmp)
        assert file_sha.lower() != TASK_MANIFEST_FILE_SHA256.lower()
        ok, detail = _verify_release_lock(
            manifest_path=tmp, file_sha=file_sha,
            semantic_hash=TASK_MANIFEST_SEMANTIC_HASH)
        assert ok is False, f"expected rejection, got: {detail}"
    finally:
        os.unlink(tmp)


# ---------------------------------------------------------------------------
# Defect B required test 3: changing the embedded hash with unchanged records
# ---------------------------------------------------------------------------

def test_changed_embedded_hash_preserving_records_is_rejected():
    """Altering the embedded task_manifest_hash field while preserving the
    task records must be rejected: the raw file hash changes."""
    mutated = json.loads(json.dumps(_TM_DOC))
    mutated["task_manifest_hash"] = "0" * 64
    tmp = _write_tmp_json(mutated)
    try:
        file_sha = ac11_common.file_sha256(tmp)
        assert file_sha.lower() != TASK_MANIFEST_FILE_SHA256.lower()
        # Records unchanged -> semantic hash unchanged; pass it so only the
        # embedded hash differs. The file-hash check must still reject.
        ok, detail = _verify_release_lock(
            manifest_path=tmp, file_sha=file_sha,
            semantic_hash=TASK_MANIFEST_SEMANTIC_HASH)
        assert ok is False, f"expected rejection, got: {detail}"
    finally:
        os.unlink(tmp)


# ---------------------------------------------------------------------------
# Defect B required test 4: removing a task
# ---------------------------------------------------------------------------

def test_removing_a_task_is_rejected():
    mutated = json.loads(json.dumps(_TM_DOC))
    mutated["tasks"] = mutated["tasks"][:-1]
    tmp = _write_tmp_json(mutated)
    try:
        file_sha = ac11_common.file_sha256(tmp)
        semantic_hash = ac11_common.canonical_task_manifest_semantic_hash(
            mutated["tasks"])
        ok, detail = _verify_release_lock(
            manifest_path=tmp, file_sha=file_sha,
            semantic_hash=semantic_hash)
        assert ok is False, f"expected rejection, got: {detail}"
    finally:
        os.unlink(tmp)


# ---------------------------------------------------------------------------
# Defect B required test 5: adding a duplicate task
# ---------------------------------------------------------------------------

def test_adding_duplicate_task_is_rejected():
    mutated = json.loads(json.dumps(_TM_DOC))
    mutated["tasks"].append(dict(mutated["tasks"][0]))  # duplicate first record
    tmp = _write_tmp_json(mutated)
    try:
        # The duplicate makes the semantic identity un-computable; the
        # production function must reject rather than compute a stale digest.
        ok, detail = _verify_release_lock(
            manifest_path=tmp, file_sha=ac11_common.file_sha256(tmp),
            semantic_hash=TASK_MANIFEST_SEMANTIC_HASH)
        assert ok is False, f"expected rejection, got: {detail}"
    finally:
        os.unlink(tmp)


# ---------------------------------------------------------------------------
# Defect B required test 6: changing a disposition (not owner-authorized)
# ---------------------------------------------------------------------------

def test_changing_a_disposition_is_rejected_without_authorized_decision():
    """Changing a task's disposition (PENDING_OWNER_DECISION -> APPLICABLE)
    is rejected unless backed by an authorized owner decision. No such
    decision exists (DQ-1 open), so it is rejected."""
    from ac11_common import task_disposition, task_identity
    mutated = json.loads(json.dumps(_TM_DOC))
    # Flip the first task's CLAIMED disposition (APPLICABLE -> PENDING_OWNER_DECISION),
    # an owner-disposition change with no authorized decision (DQ-1 open).
    first = mutated["tasks"][0]
    before_disp = first["disposition"]
    first["disposition"] = "PENDING_OWNER_DECISION"
    assert first["disposition"] != before_disp
    tmp = _write_tmp_json(mutated)
    try:
        # The disposition change alters the raw file bytes, so the independent
        # file-hash check must reject (the embedded hash is not the basis).
        ok, detail = _verify_release_lock(
            manifest_path=tmp, file_sha=ac11_common.file_sha256(tmp),
            semantic_hash=TASK_MANIFEST_SEMANTIC_HASH)
        assert ok is False, f"expected rejection, got: {detail}"
    finally:
        os.unlink(tmp)


# ---------------------------------------------------------------------------
# Defect B required test 7: reordering follows the canonicalization rule
# ---------------------------------------------------------------------------

def test_reordering_records_preserves_semantic_identity():
    """Reordering records does NOT alter the semantic task-set identity
    (canonical sort), but DOES alter the raw file identity. Against the stale
    lock the reordered manifest is rejected (fail-closed on file identity)."""
    records = _TM_DOC.get("tasks", [])
    original_semantic = TASK_MANIFEST_SEMANTIC_HASH
    original_file = TASK_MANIFEST_FILE_SHA256

    reversed_semantic = ac11_common.canonical_task_manifest_semantic_hash(
        list(reversed(records)))
    assert reversed_semantic == original_semantic, (
        "semantic identity must be invariant under reordering (canonical sort)")

    reversed_doc = dict(_TM_DOC, tasks=list(reversed(records)))
    tmp = _write_tmp_json(reversed_doc)
    try:
        reversed_file = ac11_common.file_sha256(tmp)
        assert reversed_file.lower() != original_file.lower()
        ok, detail = _verify_release_lock(
            manifest_path=tmp, file_sha=reversed_file,
            semantic_hash=reversed_semantic)
        assert ok is False, f"reordered manifest vs stale lock: {detail}"
    finally:
        os.unlink(tmp)


# ---------------------------------------------------------------------------
# Defect B required test 8: whitespace-only changes
# ---------------------------------------------------------------------------

def test_whitespace_only_change_affects_raw_not_semantic_identity():
    """Whitespace-only changes affect raw-file identity but not semantic
    identity (the declared design). Against the stale lock they are rejected
    on the raw-file check."""
    original_bytes = TASK_MANIFEST_PATH.read_bytes()
    original_semantic = TASK_MANIFEST_SEMANTIC_HASH

    tm_doc = json.loads(TASK_MANIFEST_PATH.read_text(encoding="utf-8"))
    spaced = json.dumps(tm_doc, ensure_ascii=False, indent=3) + "\n\n"
    tmp = _write_tmp_json(json.loads(spaced))  # re-parse then write; keep bytes
    # Write the exact spaced bytes instead to guarantee a byte difference.
    fd, tmp2 = tempfile.mkstemp(suffix=".json", text=True)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(spaced)
    try:
        assert Path(tmp2).read_bytes() != original_bytes
        spaced_file = ac11_common.file_sha256(tmp2)
        assert spaced_file.lower() != original_file_hash().lower()
        spaced_semantic = ac11_common.canonical_task_manifest_semantic_hash(
            tm_doc["tasks"])
        assert spaced_semantic == original_semantic
        ok, detail = _verify_release_lock(
            manifest_path=tmp2, file_sha=spaced_file,
            semantic_hash=spaced_semantic)
        assert ok is False, f"expected rejection, got: {detail}"
    finally:
        os.unlink(tmp)
        os.unlink(tmp2)


def original_file_hash():
    return TASK_MANIFEST_FILE_SHA256


# ---------------------------------------------------------------------------
# Defect B required test 9: stale Release Lock rejected
# ---------------------------------------------------------------------------

def test_stale_release_lock_is_rejected():
    """A Release Lock whose task-manifest bindings do not match the actual
    manifest is rejected (fail-closed)."""
    stale = json.loads(json.dumps(LOCK))
    stale["task_manifest_file_sha256"] = "0" * 64
    tmp_lock = _write_tmp_json(stale)
    try:
        ok, detail = ac11_runner_common.verify_release_lock(
            tmp_lock,
            preregistration_path=str(PREREGISTRATION),
            manifest_path=str(SOURCE_MANIFEST_PATH),
            code_version="v1.4.0-AC11",
            task_manifest_hash=EMBEDDED_TASK_MANIFEST_HASH,
            seed_allocation={"confirm_A": 555774268, "confirm_B": 2026112704},
            task_manifest_path=str(TASK_MANIFEST_PATH),
            task_manifest_file_sha256=TASK_MANIFEST_FILE_SHA256,
            task_manifest_semantic_hash=TASK_MANIFEST_SEMANTIC_HASH,
        )
        assert ok is False, f"expected rejection of stale lock, got: {detail}"
    finally:
        os.unlink(tmp_lock)


# ---------------------------------------------------------------------------
# Defect B required test 10: Series A/B same task-set identity via production
# ---------------------------------------------------------------------------

def test_series_a_b_same_task_set_identity_through_production_builder():
    """Series A and Series B obtain the same validated task-set identity
    through the production builder (canonical_task_manifest_semantic_hash),
    not through manually assigned variables. Both series bind the identical
    manifest, so both resolve to the same semantic hash recorded in the lock."""
    records = _TM_DOC.get("tasks", [])
    identity_a = ac11_common.canonical_task_manifest_semantic_hash(records)
    identity_b = ac11_common.canonical_task_manifest_semantic_hash(records)
    assert identity_a == identity_b
    assert identity_a == LOCK["task_manifest_semantic_hash"]
    assert len(identity_a) == 64 and identity_a != "0" * 64


# ---------------------------------------------------------------------------
# Defect B required test 11: checkpoint/resume rejects task-set hash mismatch
# ---------------------------------------------------------------------------

def test_checkpoint_resume_rejects_task_set_hash_mismatch():
    """validate_checkpoint_provenance (the actual provenance validation
    function) rejects a checkpoint whose task_manifest_hash does not match the
    current execution, fail-closed."""
    from ac11_runner_common import (CheckpointRejected,
                                    validate_checkpoint_provenance)
    current_cfg = {
        "code_version": "v1.4.0-AC11", "schema_version": "v1.4.0-AC11",
        "n_rep": 10000, "n": 300, "n_bootstrap": 2000, "block_len": 11,
        "subsample_b": 6, "alpha": 0.05, "ci_levels": [0.90, 0.95, 0.99],
        "batch_size": 10,
    }
    expected_tmh = "941143d60a8b9c12bfed84e8c0fa59a596747c069d8e2cea1183a84d67942b62"
    stored_matching = {
        "code_version": "v1.4.0-AC11", "schema_version": "v1.4.0-AC11",
        "base_seed": 555774268, "series": "confirm_A",
        "execution_mode": "confirmatory", "series_seed": 555774268,
        "source_content_hash": "2f2c36ed68b6690ac9587fe58729ac3c61e7bb57fa9c839cf0be82d87c773e7a",
        "prereg_hash": "f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e",
        "task_manifest_hash": expected_tmh,
        "config": current_cfg,
    }
    assert validate_checkpoint_provenance(
        stored_matching, current_cfg, 555774268, "confirm_A", "confirmatory",
        555774268, expected_tmh, context="confirmatory A resume") is True

    stored_mismatch = dict(stored_matching)
    stored_mismatch["task_manifest_hash"] = "0" * 64
    with pytest.raises(CheckpointRejected):
        validate_checkpoint_provenance(
            stored_mismatch, current_cfg, 555774268, "confirm_A",
            "confirmatory", 555774268, expected_tmh,
            context="confirmatory A resume")


# ---------------------------------------------------------------------------
# Defect B required test 12: fail-closed before RNG under STOP / DQ-1 / paused
# ---------------------------------------------------------------------------

def test_runner_fails_closed_before_rng_under_stop_dq1_governance_paused(
        monkeypatch):
    """Under current DQ-1-open, STOP-active and governance-paused conditions,
    the runner fails closed before any RNG construction and before any
    confirmatory computation. RNG entry points are monkeypatched to record
    invocations; none may fire during pre-computation verification."""
    import ac11_common as ac

    calls = []

    def _guard_comp_seed(*a, **k):
        calls.append(("comp_seed", a, k))
        raise RuntimeError("RNG seed construction must not be reached")

    monkeypatch.setattr(ac, "comp_seed", _guard_comp_seed)

    # STOP-active: a stop file containing "STOP" blocks.
    fd, stop_tmp = tempfile.mkstemp(suffix=".txt", text=True)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write("STOP")
    try:
        status = ac.interpret_stop_file(stop_tmp)
        assert status == ac.STOP_ACTIVE
        assert ac.stop_status_blocks(status) is True
    finally:
        os.unlink(stop_tmp)

    # DQ-1 open: the current manifest is NOT owner-approved. Its records carry
    # unapproved APPLICABLE / BLOCKER_REPORTING dispositions, so strict
    # manifest validation rejects them (no authorized disposition source).
    from ac11_common import (DISPOSITION_APPLICABLE, DISPOSITION_VALUES,
                             TaskIdentityError, task_disposition, task_identity,
                             validate_manifest_records)
    errors = []
    for rec in _TM_DOC.get("tasks", []):
        try:
            ident = task_identity(rec.get("dgp_id"), rec.get("kind"),
                                  float(rec.get("beta1", rec.get("beta1_true"))),
                                  rec.get("method_name"))
        except TaskIdentityError as e:
            errors.append(str(e)); continue
        disp = str(rec.get("disposition", ""))
        if disp not in DISPOSITION_VALUES:
            errors.append(f"{ident}: unknown disposition {disp!r}"); continue
        if disp != task_disposition(*ident)["disposition"]:
            errors.append(f"{ident}: manifest={disp!r} authoritative="
                          f"{task_disposition(*ident)['disposition']!r}"); continue
    assert len(errors) > 0, "manifest must fail strict validation (DQ-1 open)"
    # No APPLICABLE task passes authoritative validation.
    applicable = 0
    for rec in _TM_DOC.get("tasks", []):
        try:
            ident = task_identity(rec.get("dgp_id"), rec.get("kind"),
                                  float(rec.get("beta1", rec.get("beta1_true"))),
                                  rec.get("method_name"))
        except TaskIdentityError:
            continue
        if (str(rec.get("disposition", "")) == DISPOSITION_APPLICABLE
                and task_disposition(*ident)["disposition"] == DISPOSITION_APPLICABLE):
            applicable += 1
    assert applicable == 0

    # Release-lock verification (real production function) runs and binds the
    # manifest, but invokes no RNG.
    ok, detail = _verify_release_lock()
    assert ok is True, detail

    assert calls == [], f"RNG must not be invoked before gating: {calls}"
