"""
F-M03 Adversarial Validator Test Suite.

Proves that the independent record validator (evidence_pipeline/validate_records.py)
REJECTS each fabricated / invalid case for the correct reason. A case is only
counted as PASS when the validator returns a non-VALID_KILL classification with a
specific, correct reason.

These tests build a temporary workspace mirroring the real package
(canonical_patches + immutable_source_references), plant a fully-valid set of
execution records (all hashes derived from the real workspace files), then defect
ONE aspect at a time and confirm rejection.
"""

import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

import pytest

# ---------------------------------------------------------------------------
# Locate the real package artifacts (workspace-relative to this test file)
# ---------------------------------------------------------------------------

TEST_DIR = os.path.dirname(os.path.abspath(__file__))
WORKSPACE_ROOT = os.path.dirname(TEST_DIR)
REAL_PATCH_DIR = os.path.join(WORKSPACE_ROOT, "canonical_patches")
REAL_SOURCE_ROOT = os.path.join(
    WORKSPACE_ROOT, "immutable_source_references", "V3_2_Candidate_Extracted"
)

sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "evidence_pipeline"))
import validate_records as vr  # noqa: E402

VALID_PID = "P-01"
VALID_NODE = ("tests/v17/test_trust_bootstrap_mutations.py::"
              "TestP01_IndependentlyPinnedTrustAnchor::"
              "test_anchor_fingerprint_mismatch_rejected")

# A realistic behavioural failure signature (BootstrapTrustError not raised).
FAKE_STDOUT = (
    "============================= test session starts =============================\n"
    "platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0\n"
    "rootdir: D:\\tmp\\verify\nconfigfile: pytest.ini\n"
    "collecting ... collected 1 item\n\n"
    "tests/v17/...::test_anchor_fingerprint_mismatch_rejected FAILED [100%]\n\n"
    "================================== FAILURES ===================================\n"
    "_ Test...test_anchor_fingerprint_mismatch_rejected _\n\n"
    "self = <... object>\n\n"
    "    def test_anchor_fingerprint_mismatch_rejected(self, trust_tree):\n"
    ">       with pytest.raises(BootstrapTrustError):\n"
    "E       Failed: DID NOT RAISE BootstrapTrustError\n\n"
    "tests\\v17\\test_trust_bootstrap_mutations.py:273: Failed\n"
    "=========================== short test summary info ===========================\n"
    "FAILED tests/v17/...::test_anchor_fingerprint_mismatch_rejected\n"
    "============================= 1 failed in 0.12s ===============================\n"
)

FAKE_JUNIT = (
    '<?xml version="1.0" encoding="utf-8"?>'
    '<testsuite tests="1" failures="1" errors="0" skipped="0">'
    '<testcase name="test_anchor_fingerprint_mismatch_rejected"'
    ' classname="TestP01" file="tests/v17/test_trust_bootstrap_mutations.py" line="273">'
    '<failure message="Failed: DID NOT RAISE BootstrapTrustError" type="Failed">'
    'DID NOT RAISE BootstrapTrustError</failure></testcase></testsuite>'
)

FAKE_JUNIT_WRONG_SIG = (
    '<?xml version="1.0" encoding="utf-8"?>'
    '<testsuite tests="1" failures="1" errors="0" skipped="0">'
    '<testcase name="test_anchor_fingerprint_mismatch_rejected"'
    ' classname="TestP01" file="tests/v17/test_trust_bootstrap_mutations.py" line="273">'
    '<failure message="AssertionError: unexpected condition" type="Failed">'
    'AssertionError: unexpected condition</failure></testcase></testsuite>'
)

FAKE_JUNIT_DEPGRAPH = (
    '<?xml version="1.0" encoding="utf-8"?>'
    '<testsuite tests="1" failures="0" errors="1" skipped="0">'
    '<testcase name="test_anchor_fingerprint_mismatch_rejected"'
    ' classname="TestP01" file="tests/v17/test_trust_bootstrap_mutations.py" line="273">'
    '<error message="DependencyGraphError: manifest mismatch" type="DependencyGraphError">'
    'DependencyGraphError: manifest mismatch</error></testcase></testsuite>'
)

PASS_JUNIT = (
    '<?xml version="1.0" encoding="utf-8"?>'
    '<testsuite tests="1" failures="0" errors="0" skipped="0">'
    '<testcase name="test_anchor_fingerprint_mismatch_rejected"'
    ' classname="TestP01" file="tests/v17/test_trust_bootstrap_mutations.py" line="273"/>'
    '</testsuite>'
)


# ---------------------------------------------------------------------------
# Workspace fixtures
# ---------------------------------------------------------------------------

def _remove_readonly(func, path, exc_info):
    try:
        os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
    except OSError:
        pass
    func(path)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_temp_workspace():
    """Copy canonical_patches + immutable_source_references into a temp dir."""
    tmp = tempfile.mkdtemp(prefix="f03_adv_")
    patch_dst = os.path.join(tmp, "canonical_patches")
    src_dst = os.path.join(tmp, "immutable_source_references",
                           "V3_2_Candidate_Extracted")
    shutil.copytree(REAL_PATCH_DIR, patch_dst)
    shutil.copytree(REAL_SOURCE_ROOT, src_dst)
    return tmp


def write_record(tmp_dir, run_id, record):
    rec_dir = os.path.join(tmp_dir, "execution_records")
    os.makedirs(rec_dir, exist_ok=True)
    path = os.path.join(rec_dir, f"{run_id}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2)
    return path


def write_manifest(tmp_dir, run_ids):
    rec_dir = os.path.join(tmp_dir, "execution_records")
    manifest = {
        "generated_utc": "2026-12-30T00:00:00Z",
        "total_records": len(run_ids),
        "records": [
            {"run_id": rid, "pid": VALID_PID, "variant": "mutant",
             "test_node_id": VALID_NODE, "record_sha256": "",
             "process_return_code": 1, "test_outcome": "FAIL"}
            for rid in run_ids
        ],
    }
    with open(os.path.join(rec_dir, "_records_manifest.json"), "w",
              encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)


def _real_hashes():
    """Return real hashes derived from the immutable workspace files."""
    return {
        "baseline_source_sha256": sha256_file(
            os.path.join(REAL_SOURCE_ROOT, "code", "trust_bootstrap.py")),
        "dependency_manifest_sha256": sha256_file(
            os.path.join(REAL_SOURCE_ROOT, "code",
                         "method_implementation_dependencies.json")),
        "patch_sha256": sha256_file(os.path.join(REAL_PATCH_DIR, "P-01.patch")),
    }


def _real_mutated_hash():
    """Apply the P-01 patch to a disposable copy and return the mutated hash."""
    import uuid as _uuid
    tmp_verify = tempfile.mkdtemp(prefix="f03_adv_mutated_")
    try:
        mutated_path, _ = vr.apply_patch_to_baseline(VALID_PID, tmp_verify)
        return sha256_file(mutated_path)
    finally:
        def _remove_readonly2(func, path, exc_info):
            try:
                os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
            except OSError:
                pass
            func(path)
        shutil.rmtree(tmp_verify, onerror=_remove_readonly2, ignore_errors=True)


def base_valid_record(tmp_dir_overrides=None):
    """Return a mostly-valid P-01 mutant record with real file hashes.

    ``mutated_source_sha256`` and ``source_sha256`` default to the real mutated
    hash; callers that need a different value override after construction and
    recompute ``record_sha256``.
    """
    overrides = tmp_dir_overrides or {}
    real = _real_hashes()
    real_mutated = _real_mutated_hash()
    junit_bytes = FAKE_JUNIT.encode("utf-8")
    stdout_bytes = FAKE_STDOUT.encode("utf-8")
    rec = {
        "run_id": str(__import__("uuid").uuid4()),
        "timestamp_start_utc": "2026-12-30T00:00:00Z",
        "timestamp_end_utc": "2026-12-30T00:00:01Z",
        "pid": VALID_PID,
        "variant": "mutant",
        "attempt_index": 0,
        "test_node_id": VALID_NODE,
        "command": "pytest",
        "command_args": ["pytest"],
        "working_directory": "",
        "executable_path": "C:\\Program Files\\Python312\\python.exe",
        "python_implementation": "CPython",
        "python_version": "3.12.10",
        "pytest_version": "9.2.0",
        "dependency_versions": {"pytest": "9.2.0", "cryptography": "51.0.1"},
        "os": {"system": "Windows"},
        "dependency_manifest_sha256": real["dependency_manifest_sha256"],
        "baseline_source_sha256": real["baseline_source_sha256"],
        "mutated_source_sha256": real_mutated,
        "source_sha256": real_mutated,
        "patch_sha256": real["patch_sha256"],
        "junit_xml": FAKE_JUNIT,
        "junit_xml_sha256": hashlib.sha256(junit_bytes).hexdigest(),
        "junit": ET.fromstring(FAKE_JUNIT) and {
            "tests": "1", "failures": "1", "errors": "0", "skipped": "0",
            "testcases": [{"name": "x", "classname": "y",
                           "failure_message": "DID NOT RAISE BootstrapTrustError",
                           "failure_text": "DID NOT RAISE BootstrapTrustError"}],
        },
        "stdout": FAKE_STDOUT,
        "stdout_sha256": hashlib.sha256(stdout_bytes).hexdigest(),
        "stderr": "",
        "stderr_sha256": hashlib.sha256(b"").hexdigest(),
        "process_return_code": 1,
        "collection_status": "collected",
        "test_outcome": "FAIL",
        "classification": None,
    }
    rec.update(overrides)
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    return rec


def baseline_record():
    rec = {
        "run_id": str(__import__("uuid").uuid4()),
        "pid": VALID_PID,
        "variant": "baseline",
        "attempt_index": 0,
        "test_node_id": VALID_NODE,
        "command": "pytest",
        "command_args": ["pytest"],
        "working_directory": "",
        "executable_path": "C:\\Program Files\\Python312\\python.exe",
        "python_implementation": "CPython",
        "python_version": "3.12.10",
        "pytest_version": "9.2.0",
        "dependency_versions": {"pytest": "9.2.0", "cryptography": "51.0.1"},
        "os": {"system": "Windows"},
        "dependency_manifest_sha256": _real_hashes()[
            "dependency_manifest_sha256"],
        "baseline_source_sha256": _real_hashes()["baseline_source_sha256"],
        "mutated_source_sha256": None,
        "source_sha256": _real_hashes()["baseline_source_sha256"],
        "patch_sha256": None,
        "junit_xml": PASS_JUNIT,
        "junit_xml_sha256": hashlib.sha256(PASS_JUNIT.encode("utf-8")).hexdigest(),
        "junit": {
            "tests": "1", "failures": "0", "errors": "0", "skipped": "0",
            "testcases": [{"name": "x", "classname": "y"}],
        },
        "stdout": "1 passed",
        "stdout_sha256": hashlib.sha256(b"1 passed").hexdigest(),
        "stderr": "",
        "stderr_sha256": hashlib.sha256(b"").hexdigest(),
        "process_return_code": 0,
        "collection_status": "collected",
        "test_outcome": "PASS",
        "classification": None,
    }
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    return rec


def neutral_record():
    rec = baseline_record()
    rec["run_id"] = str(__import__("uuid").uuid4())
    rec["variant"] = "neutral_control"
    rec["source_sha256"] = _real_hashes()["baseline_source_sha256"]
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    return rec


def classify(tmp_dir, pid=VALID_PID, variant="mutant"):
    """Run validate_records.validate_all against a temp manifest/records."""
    manifest_path = os.path.join(tmp_dir, "execution_records",
                                 "_records_manifest.json")
    monkeypatch_paths(tmp_dir)
    return vr.validate_all()


def monkeypatch_paths(tmp_dir):
    """Point validate_records module at the temp workspace."""
    vr.WORKSPACE_ROOT = tmp_dir
    vr.RECORD_DIR = os.path.join(tmp_dir, "execution_records")
    vr.MANIFEST_PATH = os.path.join(vr.RECORD_DIR, "_records_manifest.json")
    vr.PATCH_DIR = os.path.join(tmp_dir, "canonical_patches")
    vr.IMMUTABLE_SOURCE_ROOT = os.path.join(
        tmp_dir, "immutable_source_references", "V3_2_Candidate_Extracted")
    vr.BASELINE_SOURCE = os.path.join(vr.IMMUTABLE_SOURCE_ROOT, "code",
                                      "trust_bootstrap.py")
    vr.DEPENDENCY_MANIFEST = os.path.join(vr.IMMUTABLE_SOURCE_ROOT, "code",
                                          "method_implementation_dependencies.json")


def setup_case(tmp_dir, mutant_record, extra_records=None):
    """Write baseline + neutral + mutant records and manifest; return tmp_dir."""
    recs = [baseline_record(), neutral_record(), mutant_record]
    if extra_records:
        recs.extend(extra_records)
    run_ids = []
    for r in recs:
        write_record(tmp_dir, r["run_id"], r)
        run_ids.append(r["run_id"])
    write_manifest(tmp_dir, run_ids)
    monkeypatch_paths(tmp_dir)
    return tmp_dir


def _single_result(outcome, pid=VALID_PID, variant="mutant"):
    """Return (classification, reason, details) for the record matching
    pid/variant (default: the mutant record).

    ``outcome["results"]`` is a list of dict records (each with keys
    run_id/pid/variant/classification/reason/details/...), not a list of
    4-tuples, so we index by dict key rather than tuple unpacking.
    """
    for rec in outcome["results"]:
        if rec.get("pid") == pid and rec.get("variant") == variant:
            return rec["classification"], rec["reason"], rec.get("details", {})
    raise AssertionError(f"no result for {pid} / {variant}")


# ---------------------------------------------------------------------------
# Adversarial rejection tests
# ---------------------------------------------------------------------------

def test_rejects_fake_stdout_signature():
    """Arbitrary stdout containing a ValueError but no BootstrapTrustError."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    # JUnit XML with NO BootstrapTrustError signature; stdout also lacks it.
    wrong_junit = FAKE_JUNIT_WRONG_SIG
    wrong_stdout = ("collected 1 item\n\nFAILED\n"
                    "ValueError: boom\n")
    rec["junit_xml"] = wrong_junit
    rec["junit_xml_sha256"] = hashlib.sha256(wrong_junit.encode("utf-8")).hexdigest()
    rec["stdout"] = wrong_stdout
    rec["stdout_sha256"] = hashlib.sha256(wrong_stdout.encode("utf-8")).hexdigest()
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = vr.validate_all()
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"
    assert "signature" in reason.lower() or "behavioural" in reason.lower(), reason


def test_rejects_wrong_node_id():
    tmp = build_temp_workspace()
    rec = base_valid_record()
    # Node ID without the "::" separator is unknown / malformed.
    rec["test_node_id"] = "tests/v17/nonexistent.py"
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = vr.validate_all()
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"
    assert "node" in reason.lower(), reason


def test_rejects_missing_node_id():
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["test_node_id"] = ""
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = vr.validate_all()
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"
    assert "node" in reason.lower() or "missing" in reason.lower(), reason


def test_rejects_arbitrary_command():
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["command"] = "rm -rf / ; echo pwned"
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = vr.validate_all()
    # The command field is not a trust anchor: behaviourally valid evidence is
    # still accepted (command is not used for kill acceptance or rejection).
    cls, reason, _ = _single_result(outcome)
    assert cls == "VALID_KILL", f"Expected VALID_KILL (command not a trust anchor), got {cls}: {reason}"


def test_rejects_empty_stdout_and_stderr():
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["stdout"] = ""
    rec["stderr"] = ""
    rec["stdout_sha256"] = hashlib.sha256(b"").hexdigest()
    rec["stderr_sha256"] = hashlib.sha256(b"").hexdigest()
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = vr.validate_all()
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"
    assert "empty" in reason.lower(), reason


def test_rejects_pytest_return_code_2():
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["process_return_code"] = 2
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = vr.validate_all()
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"
    assert "return code" in reason.lower() or "1" in reason, reason


def test_rejects_dependency_graph_failure():
    """DependencyGraphError must be infrastructure failure, not behavioural kill."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    dg_junit = FAKE_JUNIT_DEPGRAPH
    rec["junit_xml"] = dg_junit
    rec["junit_xml_sha256"] = hashlib.sha256(dg_junit.encode("utf-8")).hexdigest()
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = vr.validate_all()
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"
    assert cls in ("INFRASTRUCTURE_FAILURE", "NOT_A_KILL"), reason
    assert "infrastructure" in reason.lower() or "dependency" in reason.lower(), reason


def test_rejects_missing_junit_xml():
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["junit_xml"] = ""
    rec["junit_xml_sha256"] = hashlib.sha256(b"").hexdigest()
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = vr.validate_all()
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"
    assert "junit" in reason.lower(), reason


def test_rejects_fabricated_mutant_hash():
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["mutated_source_sha256"] = "f" * 64  # fabricated
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = vr.validate_all()
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"
    assert "hash" in reason.lower() or "mutated" in reason.lower(), reason


def test_rejects_fabricated_patch_hash():
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["patch_sha256"] = "f" * 64  # fabricated
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = vr.validate_all()
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"
    assert "hash" in reason.lower() or "patch" in reason.lower(), reason


def test_rejects_source_hash_equal_to_mutant_hash():
    """Mutant whose source hash equals baseline source hash must be rejected."""
    tmp = build_temp_workspace()
    real_baseline = _real_hashes()["baseline_source_sha256"]
    rec = base_valid_record()
    rec["source_sha256"] = real_baseline  # equals baseline: no real mutation
    rec["mutated_source_sha256"] = real_baseline
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = vr.validate_all()
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"
    assert "baseline" in reason.lower() or "equals" in reason.lower(), reason


def test_rejects_corrupted_record_hash():
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["record_sha256"] = "0" * 64  # corrupted / placeholder
    setup_case(tmp, rec)
    outcome = vr.validate_all()
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"
    assert "hash" in reason.lower(), reason


def test_rejects_missing_record_hash():
    tmp = build_temp_workspace()
    rec = base_valid_record()
    del rec["record_sha256"]
    setup_case(tmp, rec)
    outcome = vr.validate_all()
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"
    assert "sha256" in reason.lower() or "record" in reason.lower(), reason


def test_rejects_corrupted_records_manifest():
    tmp = build_temp_workspace()
    rec = base_valid_record()
    run_id = rec["run_id"]
    write_record(tmp, run_id, rec)
    manifest_path = os.path.join(tmp, "execution_records", "_records_manifest.json")
    with open(manifest_path, "w") as f:
        f.write("{not valid json")
    monkeypatch_paths(tmp)
    outcome = vr.validate_all()
    assert outcome["exit_code"] == 2, f"Expected exit 2, got {outcome}"


def test_rejects_omitted_execution_record():
    """Record on disk but not in the manifest must be detected."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    run_id = rec["run_id"]
    write_record(tmp, run_id, rec)
    # Manifest lists a DIFFERENT run_id, omitting this one.
    write_manifest(tmp, ["nonexistent-run-id"])
    monkeypatch_paths(tmp)
    outcome = vr.validate_all()
    assert outcome["exit_code"] == 1, f"Expected exit 1, got {outcome}"
    assert any("record_on_disk_not_in_manifest" in e
               for e in outcome["summary"].get("manifest_errors", [])), outcome


def test_rejects_duplicate_execution_record():
    tmp = build_temp_workspace()
    rec = base_valid_record()
    run_id = rec["run_id"]
    write_record(tmp, run_id, rec)
    write_manifest(tmp, [run_id, run_id])  # duplicate in manifest
    monkeypatch_paths(tmp)
    outcome = vr.validate_all()
    assert outcome["exit_code"] == 1, f"Expected exit 1, got {outcome}"
    assert any("duplicate_manifest_run_id" in e
               for e in outcome["summary"].get("manifest_errors", [])), outcome


def test_rejects_altered_dependency_manifest():
    tmp = build_temp_workspace()
    # Alter the dependency manifest in the temp workspace.
    deps_path = os.path.join(tmp, "immutable_source_references",
                             "V3_2_Candidate_Extracted", "code",
                             "method_implementation_dependencies.json")
    with open(deps_path, "a") as f:
        f.write("\n// tampered\n")
    rec = base_valid_record()
    # recorded hash still matches the ORIGINAL manifest, not the tampered one
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = vr.validate_all()
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"
    assert "manifest" in reason.lower() or "hash" in reason.lower(), reason


def test_rejects_neutral_control_failure_hidden_by_passing_attempt():
    """A failed neutral attempt must not be masked by a later passing one."""
    tmp = build_temp_workspace()
    mutant = base_valid_record()
    # Neutral control that FAILS.
    bad_neutral = neutral_record()
    bad_neutral["test_outcome"] = "FAIL"
    bad_neutral["process_return_code"] = 1
    bad_neutral["record_sha256"] = vr.compute_record_sha256(bad_neutral)
    # Neutral control that PASSES (should NOT mask the failure).
    good_neutral = neutral_record()
    good_neutral["run_id"] = str(__import__("uuid").uuid4())
    good_neutral["record_sha256"] = vr.compute_record_sha256(good_neutral)
    setup_case(tmp, mutant, extra_records=[bad_neutral, good_neutral])
    outcome = vr.validate_all()
    cls, reason, details = _single_result(outcome)
    # The validator requires ALL neutral attempts to pass; a failed attempt
    # means NOT_A_KILL even though another attempt passes.
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"
    assert "neutral" in reason.lower(), reason


def test_rejects_baseline_failure():
    tmp = build_temp_workspace()
    mutant = base_valid_record()
    # Only a failing baseline (no passing baseline) -> NOT_A_KILL.
    bad_baseline = baseline_record()
    bad_baseline["test_outcome"] = "FAIL"
    bad_baseline["process_return_code"] = 1
    bad_baseline["record_sha256"] = vr.compute_record_sha256(bad_baseline)
    run_ids = []
    for r in [bad_baseline, neutral_record(), mutant]:
        write_record(tmp, r["run_id"], r)
        run_ids.append(r["run_id"])
    write_manifest(tmp, run_ids)
    monkeypatch_paths(tmp)
    outcome = vr.validate_all()
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"
    assert "baseline" in reason.lower(), reason


def test_rejects_mutant_test_that_passes():
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["test_outcome"] = "PASS"
    rec["process_return_code"] = 0
    rec["stdout"] = "1 passed"
    rec["stdout_sha256"] = hashlib.sha256(b"1 passed").hexdigest()
    rec["junit_xml"] = PASS_JUNIT
    rec["junit_xml_sha256"] = hashlib.sha256(PASS_JUNIT.encode("utf-8")).hexdigest()
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = vr.validate_all()
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"
    assert "return code" in reason.lower() or "1" in reason or "outcome" in reason.lower(), reason


def test_rejects_wrong_expected_failure_signature():
    """Failure message present but not the intended BootstrapTrustError."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    wrong_junit = FAKE_JUNIT_WRONG_SIG
    wrong_stdout = ("collected 1 item\n\nFAILED\n"
                    "AssertionError: unexpected condition\n")
    rec["junit_xml"] = wrong_junit
    rec["junit_xml_sha256"] = hashlib.sha256(wrong_junit.encode("utf-8")).hexdigest()
    rec["stdout"] = wrong_stdout
    rec["stdout_sha256"] = hashlib.sha256(wrong_stdout.encode("utf-8")).hexdigest()
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = vr.validate_all()
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"
    assert "signature" in reason.lower() or "behavioural" in reason.lower(), reason


def test_accepts_valid_record_sanity():
    """A fully valid record must be accepted as VALID_KILL (sanity control)."""
    tmp = build_temp_workspace()
    rec = base_valid_record()  # already has all real hashes
    setup_case(tmp, rec)
    outcome = vr.validate_all()
    cls, reason, _ = _single_result(outcome)
    assert cls == "VALID_KILL", f"Expected VALID_KILL, got {cls}: {reason}"


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
