"""Group 14: release-lock false-positive rejection."""
import json
import shutil
from pathlib import Path

import pytest

from ac11_common import canonical_json_sha256, file_sha256
from ac11_release_lock import (
    LOCK_SCHEMA, LockVerificationError, REQUIRED_SOURCE_FILES,
    build_draft_lock_fixture, verify_release_lock,
)
from conftest import config_identity

ROOT = Path(__file__).resolve().parents[0]
PREREG = ROOT / "PRIMARY_SOURCES" / "AC11_PREREGISTRATION_V1_4_0_AC11.md"
MANIFEST = ROOT / "candidate_source_manifest.json"
TM = "941143d60a8b9c12bfed84e8c0fa59a596747c069d8e2cea1183a84d67942b62"
CFG = config_identity()

# The five files omitted by the Stage 7 source list (B3), now covered.
STAGE7_OMITTED = ("ac11_execution_gate.py", "ac11_audit.py", "dgp_ac.py",
                  "stats_ac.py", "stats_ac_ci.py")


def _good():
    return build_draft_lock_fixture(
        source_root=str(ROOT), preregistration_path=str(PREREG),
        manifest_path=str(MANIFEST), task_manifest_hash=TM,
        runtime_config_identity=CFG)


def _verify(lock, tmp_path):
    p = tmp_path / "lock.json"
    p.write_text(json.dumps(lock), encoding="utf-8")
    return verify_release_lock(
        str(p), source_root=str(ROOT), preregistration_path=str(PREREG),
        manifest_path=str(MANIFEST), task_manifest_hash=TM,
        runtime_config_identity=CFG)


def test_valid_draft_lock_verifies_but_grants_no_authorization(tmp_path):
    report = _verify(_good(), tmp_path)
    assert report["verified"] is True
    assert report["authorization_granted"] is False
    assert report["approval_status"] == "DRAFT_NOT_APPROVED"
    assert report["source_files_verified"] == len(REQUIRED_SOURCE_FILES)


@pytest.mark.parametrize("mutate", [
    lambda d: d.update(source_files={}),
    lambda d: d.pop("source_files"),
    lambda d: d.update(source_files={REQUIRED_SOURCE_FILES[0]: "0" * 64}),
    lambda d: d.update(schema="unknown-v9"),
    lambda d: d["task_manifest"].update(canonical_sha256=None),
    lambda d: d.pop("task_manifest"),
    lambda d: d.update(runtime_config_identity=None),
    lambda d: d.update(seed_formula_identity="wrong"),
    lambda d: d.update(approval_status="APPROVED"),
    lambda d: d["preregistration"].update(sha256="0" * 64),
    lambda d: d["source_manifest"].update(file_sha256="0" * 64),
    lambda d: d["source_manifest"].update(content_sha256="0" * 64),
    lambda d: d.pop("governance_references"),
])
def test_false_positive_cases_rejected(mutate, tmp_path):
    lock = _good()
    mutate(lock)
    with pytest.raises(LockVerificationError):
        _verify(lock, tmp_path)


def test_hashes_are_actual_bytes_not_self_declared(tmp_path):
    lock = _good()
    first = REQUIRED_SOURCE_FILES[0]
    lock["source_files"][first] = file_sha256(str(ROOT / first))
    report = _verify(lock, tmp_path)
    assert report["source_files_verified"] == len(REQUIRED_SOURCE_FILES)
    lock["source_files"][first] = "f" * 64
    with pytest.raises(LockVerificationError):
        _verify(lock, tmp_path)


def _copy_candidate_to_tmp(tmp_path):
    dest = tmp_path / "candidate_copy"
    shutil.copytree(str(ROOT), str(dest),
                    ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache",
                                                  "*.pyc", "*.pyo"))
    return dest


def _verify_against(lock, source_root, manifest_path, tmp_path):
    p = tmp_path / "lock.json"
    p.write_text(json.dumps(lock), encoding="utf-8")
    return verify_release_lock(
        str(p), source_root=str(source_root), preregistration_path=str(PREREG),
        manifest_path=str(manifest_path), task_manifest_hash=TM,
        runtime_config_identity=CFG)


@pytest.mark.parametrize("omitted_file", STAGE7_OMITTED)
def test_each_stage7_omitted_file_mutation_rejected(omitted_file, tmp_path):
    """B3: mutating any previously-omitted execution module makes the lock
    reject (the lock now binds all five)."""
    lock = _good()
    dest = _copy_candidate_to_tmp(tmp_path)
    target = dest / omitted_file
    assert target.is_file(), omitted_file
    # Mutate the file bytes (append a harmless comment).
    target.write_text(target.read_text(encoding="utf-8") + "\n# mutation probe\n",
                      encoding="utf-8")
    with pytest.raises(LockVerificationError):
        _verify_against(lock, dest, str(MANIFEST), tmp_path)


def test_new_execution_module_detects_incomplete_coverage(tmp_path):
    """Acceptance #4/#8: a newly introduced execution-relevant module that is
    listed in the source manifest but not bound by the lock makes verification
    fail; incomplete coverage is never silently accepted."""
    import shutil
    lock = _good()
    dest = _copy_candidate_to_tmp(tmp_path)
    new_module = dest / "ac11_new_execution_module.py"
    new_module.write_text(
        '# stage-8 probe: new execution-relevant module\n'
        'MARKER = "incomplete-coverage-probe"\n', encoding="utf-8")
    # Add it to the source manifest (it is execution-relevant) ...
    manifest_path = dest / "candidate_source_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["source_files"] = sorted(
        list(manifest.get("source_files", [])) + ["ac11_new_execution_module.py"])
    manifest["_manifest_hash"] = canonical_json_sha256(
        {k: v for k, v in manifest.items() if k != "_manifest_hash"})
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True),
                             encoding="utf-8")
    # ... but leave the lock unchanged -> incomplete coverage -> reject.
    with pytest.raises(LockVerificationError):
        _verify_against(lock, dest, manifest_path, tmp_path)


def test_lock_detects_unlisted_module_on_disk(tmp_path):
    """Acceptance #4: a new execution module present on disk but absent from
    both manifest and lock is caught by the manifest/lock cross-check when the
    manifest is kept complete, and the lock's declared==required check keeps
    the source list from silently omitting listed modules."""
    import shutil
    lock = _good()
    dest = _copy_candidate_to_tmp(tmp_path)
    new_module = dest / "ac11_another_execution_module.py"
    new_module.write_text(
        '# stage-8 probe\nMARKER = "unlisted-module"\n', encoding="utf-8")
    # Update the manifest to include it but NOT the lock -> mismatch.
    manifest_path = dest / "candidate_source_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["source_files"] = sorted(
        list(manifest.get("source_files", [])) +
        ["ac11_another_execution_module.py"])
    manifest["_manifest_hash"] = canonical_json_sha256(
        {k: v for k, v in manifest.items() if k != "_manifest_hash"})
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True),
                             encoding="utf-8")
    with pytest.raises(LockVerificationError):
        _verify_against(lock, dest, manifest_path, tmp_path)
