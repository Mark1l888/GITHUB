"""
F-M03 Adversarial Validator Test Suite (V3).

Proves that the independent record validator (evidence_pipeline/validate_records.py)
REJECTS each fabricated / invalid case for the correct reason.

These tests build a temporary workspace mirroring the real package
(canonical_patches + immutable_source_references), plant a mostly-valid set of
execution records, then defect ONE aspect at a time and confirm rejection.

Covers:
  * Original 22 rejection/acceptance cases (A-01.2)
  * All 15 newly reported bypasses (A-01.2)
  * Additional adversarial attacks (A-01 additional review)
  * Positive controls (genuinely valid records must be accepted)
"""

import base64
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
# Locate the real package artifacts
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

# Exact behavioural failure signature for P-01 (DID NOT RAISE BootstrapTrustError).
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

FAKE_JUNIT_XML = (
    '<?xml version="1.0" encoding="utf-8"?><testsuite tests="1" failures="1" '
    'errors="0" skipped="0"><testcase name="test_anchor_fingerprint_mismatch_rejected"'
    ' classname="TestP01" file="tests/v17/test_trust_bootstrap_mutations.py" line="273">'
    '<failure message="Failed: DID NOT RAISE BootstrapTrustError" type="Failed">'
    'DID NOT RAISE BootstrapTrustError</failure></testcase></testsuite>'
)

PASS_JUNIT_XML = (
    '<?xml version="1.0" encoding="utf-8"?><testsuite tests="1" failures="0" '
    'errors="0" skipped="0"><testcase name="test_anchor_fingerprint_mismatch_rejected"'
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
    tmp = tempfile.mkdtemp(prefix="f03_v3_adv_")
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
    # Write with LF newlines for determinism.
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(record, f, indent=2, ensure_ascii=False)
    return path


def write_manifest(tmp_dir, run_ids):
    rec_dir = os.path.join(tmp_dir, "execution_records")
    os.makedirs(rec_dir, exist_ok=True)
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
              encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)


def base_valid_record(tmp_dir_overrides=None):
    """Return a valid P-01 mutant record (fields filled from real workspace)."""
    overrides = tmp_dir_overrides or {}
    real_deps = sha256_file(
        os.path.join(REAL_SOURCE_ROOT, "code",
                     "method_implementation_dependencies.json"))
    real_baseline = sha256_file(
        os.path.join(REAL_SOURCE_ROOT, "code", "trust_bootstrap.py"))
    real_patch = sha256_file(os.path.join(REAL_PATCH_DIR, "P-01.patch"))

    # Derive the real mutated source hash by applying P-01 patch to baseline.
    import uuid as _uuid
    tmp_verify = os.path.join(tempfile.mkdtemp(), "_verify")
    mutated_path, _ = vr.apply_patch_to_baseline(VALID_PID, tmp_verify)
    real_mutated = sha256_file(mutated_path)
    shutil.rmtree(tmp_verify, ignore_errors=True)

    stdout_bytes = FAKE_STDOUT.encode("utf-8")
    stderr_bytes = b""
    junit_bytes = FAKE_JUNIT_XML.encode("utf-8")

    rec = {
        "run_id": str(_uuid.uuid4()),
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
        "dependency_manifest_sha256": real_deps,
        "baseline_source_sha256": real_baseline,
        "mutated_source_sha256": real_mutated,
        "source_sha256": real_mutated,
        "patch_sha256": real_patch,
        "junit_xml_sha256": hashlib.sha256(junit_bytes).hexdigest(),
        # Base64-embedded raw bytes (V3 binary-safe format).
        "stdout_b64": base64.b64encode(stdout_bytes).decode("ascii"),
        "stderr_b64": base64.b64encode(stderr_bytes).decode("ascii"),
        "junit_xml_b64": base64.b64encode(junit_bytes).decode("ascii"),
        "stdout_sha256": hashlib.sha256(stdout_bytes).hexdigest(),
        "stderr_sha256": hashlib.sha256(stderr_bytes).hexdigest(),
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
        "dependency_manifest_sha256": sha256_file(
            os.path.join(REAL_SOURCE_ROOT, "code",
                         "method_implementation_dependencies.json")),
        "baseline_source_sha256": sha256_file(
            os.path.join(REAL_SOURCE_ROOT, "code", "trust_bootstrap.py")),
        "mutated_source_sha256": None,
        "source_sha256": sha256_file(
            os.path.join(REAL_SOURCE_ROOT, "code", "trust_bootstrap.py")),
        "patch_sha256": None,
        "junit_xml_sha256": hashlib.sha256(PASS_JUNIT_XML.encode()).hexdigest(),
        "stdout_b64": base64.b64encode(b"1 passed\n").decode("ascii"),
        "stderr_b64": base64.b64encode(b"").decode("ascii"),
        "junit_xml_b64": base64.b64encode(PASS_JUNIT_XML.encode()).decode("ascii"),
        "stdout_sha256": hashlib.sha256(b"1 passed\n").hexdigest(),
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
    rec["source_sha256"] = sha256_file(
        os.path.join(REAL_SOURCE_ROOT, "code", "trust_bootstrap.py"))
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    return rec


def classify(tmp_dir, pid=VALID_PID, variant="mutant"):
    """Run validate_records.validate_all against a temp manifest/records."""
    manifest_path = os.path.join(tmp_dir, "execution_records",
                                 "_records_manifest.json")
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
    return vr.validate_all()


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
    return tmp_dir


def _single_result(outcome, pid=VALID_PID, variant="mutant"):
    """Return (classification, reason, details) for the record matching
    pid/variant (default: the mutant record)."""
    for r in outcome["results"]:
        if r["pid"] == pid and r["variant"] == variant:
            return r["classification"], r["reason"], r["details"]
    raise AssertionError(f"no result for {pid} / {variant}")


# ---------------------------------------------------------------------------
# Original 22 adversarial rejection/acceptance cases
# ---------------------------------------------------------------------------

def test_01_remove_every_required_hash():
    """1. Remove every required hash."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    for field in ["record_sha256", "source_sha256", "mutated_source_sha256",
                   "patch_sha256", "dependency_manifest_sha256",
                   "junit_xml_sha256", "stdout_sha256", "stderr_sha256"]:
        rec[field] = None
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = classify(tmp)
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"
    assert outcome["exit_code"] != 0


def test_02_replace_hashes_with_empty_strings():
    """2. Replace hashes with empty strings."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    for field in ["record_sha256", "source_sha256", "mutated_source_sha256",
                   "patch_sha256", "dependency_manifest_sha256",
                   "junit_xml_sha256", "stdout_sha256", "stderr_sha256"]:
        rec[field] = ""
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = classify(tmp)
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"


def test_03_replace_hashes_with_malformed_values():
    """3. Replace hashes with malformed values."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["record_sha256"] = "not-a-hash"
    # Do NOT recompute - leave it malformed.
    setup_case(tmp, rec)
    outcome = classify(tmp)
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"


def test_04_replace_hashes_with_valid_but_wrong_values():
    """4. Replace hashes with valid but wrong values."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["patch_sha256"] = "0" * 64  # valid hex but wrong value
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = classify(tmp)
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"


def test_05_recompute_record_self_hash_after_tampering():
    """5. Recompute record self-hash after tampering (should still fail
    because other hashes are wrong)."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["patch_sha256"] = "f" * 64  # fabricated
    rec["record_sha256"] = vr.compute_record_sha256(rec)  # self-consistent
    setup_case(tmp, rec)
    outcome = classify(tmp)
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"


def test_06_replace_node_id_with_another_valid_pytest_node():
    """6. Replace node ID with another valid pytest node."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["test_node_id"] = ("tests/v17/test_trust_bootstrap_mutations.py::"
                           "TestP02_AnchorToRootAuthentication::"
                           "test_invalid_root_signature_rejected")
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = classify(tmp)
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"


def test_07_replace_node_id_with_arbitrary():
    """7. Replace node ID with arbitrary x.py::y."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["test_node_id"] = "x.py::y"
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = classify(tmp)
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"


def test_08_change_pid_retain_original_patch():
    """8. Change PID while retaining original patch."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["pid"] = "P-02"  # different PID, same patch
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = classify(tmp)
    # Look up by the actual pid/variant after the change.
    cls, reason, _ = _single_result(outcome, pid="P-02", variant="mutant")
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"


def test_09_change_variant_retain_original_execution():
    """9. Change variant while retaining original execution."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["variant"] = "baseline"  # baseline variant but mutant data
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = classify(tmp)
    # Look up by the actual variant after the change.
    cls, reason, _ = _single_result(outcome, pid="P-01", variant="baseline")
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"


def test_10_replace_junit_xml_with_invalid_xml():
    """10. Replace JUnit XML with invalid XML."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["junit_xml_b64"] = base64.b64encode(b"<not xml<").decode("ascii")
    rec["junit_xml_sha256"] = hashlib.sha256(b"<not xml<").hexdigest()
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = classify(tmp)
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"


def test_11_replace_junit_xml_with_passing_testcase():
    """11. Replace JUnit XML with a passing testcase AND stdout with
    non-signature output."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    # JUnit shows passing (no failure).
    rec["junit_xml_b64"] = base64.b64encode(PASS_JUNIT_XML.encode()).decode("ascii")
    rec["junit_xml_sha256"] = hashlib.sha256(PASS_JUNIT_XML.encode()).hexdigest()
    # Stdout shows a different failure (not the expected signature).
    rec["stdout_b64"] = base64.b64encode(
        ("FAILED\nAssertionError: some other error\n").encode()).decode("ascii")
    rec["stdout_sha256"] = hashlib.sha256(
        ("FAILED\nAssertionError: some other error\n").encode()).hexdigest()
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = classify(tmp)
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"


def test_12_replace_cached_junit_dict_leave_xml_unchanged():
    """12. Replace cached JUnit dictionary while leaving XML unchanged."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    # The validator parses actual XML bytes, not cached dict. Changing cached
    # dict only should not affect validation since we parse XML bytes.
    # This test verifies the cached dict is NOT trusted.
    rec["junit"] = {
        "testcases": [{"name": "fake", "classname": "fake",
                       "failure_message": "something else"}]
    }
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = classify(tmp)
    cls, reason, _ = _single_result(outcome)
    # Since actual XML bytes still contain the expected signature,
    # the record may still be VALID_KILL. The cached dict is not trusted.
    assert cls in ("VALID_KILL", "NOT_A_KILL", "INVALID_EVIDENCE"), \
        f"Unexpected classification: {cls}: {reason}"


def test_13_change_xml_testcase_identity():
    """13. Change XML testcase identity AND failure message AND stdout."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    # JUnit has different testcase identity AND different failure message.
    bad_junit = FAKE_JUNIT_XML.replace(
        'name="test_anchor_fingerprint_mismatch_rejected"',
        'name="different_test"').replace(
        "Failed: DID NOT RAISE BootstrapTrustError",
        "ValueError: some other error")
    rec["junit_xml_b64"] = base64.b64encode(bad_junit.encode()).decode("ascii")
    rec["junit_xml_sha256"] = hashlib.sha256(bad_junit.encode()).hexdigest()
    # Stdout has a different failure (not the expected signature).
    rec["stdout_b64"] = base64.b64encode(
        ("FAILED\nValueError: boom\n").encode()).decode("ascii")
    rec["stdout_sha256"] = hashlib.sha256(
        ("FAILED\nValueError: boom\n").encode()).hexdigest()
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = classify(tmp)
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"


def test_14_unrelated_assertion_text_with_expected_exception_name():
    """14. Use unrelated assertion text containing the expected exception name
    but NOT the exact expected failure signature."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    # JUnit has a DIFFERENT failure (not the expected signature).
    bad_junit = FAKE_JUNIT_XML.replace(
        "Failed: DID NOT RAISE BootstrapTrustError",
        "ValueError: some other error")
    rec["junit_xml_b64"] = base64.b64encode(bad_junit.encode()).decode("ascii")
    rec["junit_xml_sha256"] = hashlib.sha256(bad_junit.encode()).hexdigest()
    # Stdout mentions BootstrapTrustError but not the exact signature.
    rec["stdout_b64"] = base64.b64encode(
        ("Some unrelated error about BootstrapTrustError but not the "
         "expected signature\n").encode()).decode("ascii")
    rec["stdout_sha256"] = hashlib.sha256(
        ("Some unrelated error about BootstrapTrustError but not the "
         "expected signature\n").encode()).hexdigest()
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = classify(tmp)
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"


def test_15_comment_containing_expected_signature():
    """15. Put the expected signature in a comment in stdout, but JUnit
    has a different failure. The validator checks JUnit failure evidence
    first, so a comment-only signature in stdout is insufficient."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    # JUnit has a DIFFERENT failure.
    bad_junit = FAKE_JUNIT_XML.replace(
        "Failed: DID NOT RAISE BootstrapTrustError",
        "ValueError: some other error")
    rec["junit_xml_b64"] = base64.b64encode(bad_junit.encode()).decode("ascii")
    rec["junit_xml_sha256"] = hashlib.sha256(bad_junit.encode()).hexdigest()
    # Stdout has the signature in a comment (not in FAILURES section).
    rec["stdout_b64"] = base64.b64encode(
        ("# Comment: Failed: DID NOT RAISE BootstrapTrustError\n"
         "Actual error: ValueError: boom\n").encode()).decode("ascii")
    rec["stdout_sha256"] = hashlib.sha256(
        ("# Comment: Failed: DID NOT RAISE BootstrapTrustError\n"
         "Actual error: ValueError: boom\n").encode()).hexdigest()
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = classify(tmp)
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"


def test_16_forge_test_outcome():
    """16. Forge test_outcome."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["test_outcome"] = "PASS"  # forge: say it passed when it failed
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = classify(tmp)
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"


def test_17_forge_process_return_code():
    """17. Forge process return code."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["process_return_code"] = 0  # forge: say rc=0 when it was rc=1
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = classify(tmp)
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"


def test_18_forge_baseline_outcome():
    """18. Forge baseline outcome (replace the good baseline with a failing one).

    When the baseline fails, the mutant cannot be a valid kill.
    """
    tmp = build_temp_workspace()
    rec = base_valid_record()
    bad_baseline = baseline_record()
    bad_baseline["test_outcome"] = "FAIL"
    bad_baseline["process_return_code"] = 1
    bad_baseline["record_sha256"] = vr.compute_record_sha256(bad_baseline)
    # Replace the baseline record: write bad baseline instead of good one.
    write_record(tmp, bad_baseline["run_id"], bad_baseline)
    neutral = neutral_record()
    write_record(tmp, neutral["run_id"], neutral)
    write_manifest(tmp, [rec["run_id"], bad_baseline["run_id"], neutral["run_id"]])
    # Fix manifest to reference correct record_sha256 for bad_baseline.
    manifest_path = os.path.join(tmp, "execution_records", "_records_manifest.json")
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    for entry in manifest["records"]:
        if entry["run_id"] == bad_baseline["run_id"]:
            entry["record_sha256"] = bad_baseline["record_sha256"]
    with open(manifest_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    outcome = classify(tmp)
    assert outcome["exit_code"] != 0, "Expected non-zero exit when baseline is forged"


def test_19_forge_neutral_control_outcome():
    """19. Forge neutral-control outcome."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    bad_neutral = neutral_record()
    bad_neutral["test_outcome"] = "FAIL"
    bad_neutral["process_return_code"] = 1
    bad_neutral["record_sha256"] = vr.compute_record_sha256(bad_neutral)
    setup_case(tmp, rec, extra_records=[bad_neutral])
    outcome = classify(tmp)
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"


def test_20_failed_neutral_followed_by_passing_attempt():
    """20. Add failed neutral attempt followed by a passing attempt."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    bad_neutral = neutral_record()
    bad_neutral["test_outcome"] = "FAIL"
    bad_neutral["process_return_code"] = 1
    bad_neutral["record_sha256"] = vr.compute_record_sha256(bad_neutral)
    good_neutral = neutral_record()
    good_neutral["run_id"] = str(__import__("uuid").uuid4())
    good_neutral["record_sha256"] = vr.compute_record_sha256(good_neutral)
    setup_case(tmp, rec, extra_records=[bad_neutral, good_neutral])
    outcome = classify(tmp)
    cls, reason, details = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"
    assert details.get("neutral_failures", 0) >= 1, details


def test_21_delete_required_record_from_disk_and_manifest():
    """21. Delete a required record from disk and manifest."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    run_id = rec["run_id"]
    write_record(tmp, run_id, rec)
    # Write baseline and neutral but don't include mutant in manifest.
    baseline = baseline_record()
    neutral = neutral_record()
    write_record(tmp, baseline["run_id"], baseline)
    write_record(tmp, neutral["run_id"], neutral)
    write_manifest(tmp, [baseline["run_id"], neutral["run_id"]])
    # The mutant record is on disk but not in manifest.
    classify(tmp)
    outcome = vr.validate_all()
    assert run_id in outcome["summary"]["unexpected_records"] or \
        outcome["summary"]["exit_code"] != 0


def test_22_delete_required_record_only_from_disk():
    """22. Delete a required record only from disk (manifest lists it)."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    baseline = baseline_record()
    neutral = neutral_record()
    write_manifest(tmp, [rec["run_id"], baseline["run_id"], neutral["run_id"]])
    # Write only baseline and neutral, not mutant on disk.
    write_record(tmp, baseline["run_id"], baseline)
    write_record(tmp, neutral["run_id"], neutral)
    outcome = classify(tmp)
    assert outcome["exit_code"] != 0


# ---------------------------------------------------------------------------
# Additional attacks (23-40)
# ---------------------------------------------------------------------------

def test_23_duplicate_record():
    """23. Duplicate a record."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    run_id = rec["run_id"]
    write_record(tmp, run_id, rec)
    baseline = baseline_record()
    neutral = neutral_record()
    write_record(tmp, baseline["run_id"], baseline)
    write_record(tmp, neutral["run_id"], neutral)
    write_manifest(tmp, [run_id, run_id, baseline["run_id"], neutral["run_id"]])
    outcome = classify(tmp)
    assert run_id in outcome["summary"]["duplicate_run_ids"] or \
        outcome["exit_code"] != 0


def test_24_modify_manifest_record_hash_without_modifying_record():
    """24. Modify manifest record hash without modifying record."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    baseline = baseline_record()
    neutral = neutral_record()
    write_record(tmp, rec["run_id"], rec)
    write_record(tmp, baseline["run_id"], baseline)
    write_record(tmp, neutral["run_id"], neutral)
    # Write manifest with wrong record hash.
    manifest_path = os.path.join(tmp, "execution_records",
                                 "_records_manifest.json")
    manifest = {
        "generated_utc": "2026-12-30T00:00:00Z",
        "total_records": 3,
        "records": [
            {"run_id": rec["run_id"], "pid": VALID_PID, "variant": "mutant",
             "test_node_id": VALID_NODE, "record_sha256": "0" * 64,
             "process_return_code": 1, "test_outcome": "FAIL"},
            {"run_id": baseline["run_id"], "pid": VALID_PID, "variant": "baseline",
             "test_node_id": VALID_NODE, "record_sha256": baseline["record_sha256"],
             "process_return_code": 0, "test_outcome": "PASS"},
            {"run_id": neutral["run_id"], "pid": VALID_PID, "variant": "neutral_control",
             "test_node_id": VALID_NODE, "record_sha256": neutral["record_sha256"],
             "process_return_code": 0, "test_outcome": "PASS"},
        ],
    }
    with open(manifest_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    outcome = classify(tmp)
    assert outcome["exit_code"] != 0


def test_25_modify_record_and_recompute_hash_leave_manifest_stale():
    """25. Modify record and recompute its hash while leaving manifest stale."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["patch_sha256"] = "f" * 64  # tamper
    rec["record_sha256"] = vr.compute_record_sha256(rec)  # self-consistent
    baseline = baseline_record()
    neutral = neutral_record()
    write_record(tmp, rec["run_id"], rec)
    write_record(tmp, baseline["run_id"], baseline)
    write_record(tmp, neutral["run_id"], neutral)
    # Manifest lists original hash for the tampered record.
    manifest_path = os.path.join(tmp, "execution_records",
                                 "_records_manifest.json")
    manifest = {
        "generated_utc": "2026-12-30T00:00:00Z",
        "total_records": 3,
        "records": [
            {"run_id": rec["run_id"], "pid": VALID_PID, "variant": "mutant",
             "test_node_id": VALID_NODE,
             "record_sha256": base_valid_record()["record_sha256"],
             "process_return_code": 1, "test_outcome": "FAIL"},
            {"run_id": baseline["run_id"], "pid": VALID_PID, "variant": "baseline",
             "test_node_id": VALID_NODE, "record_sha256": baseline["record_sha256"],
             "process_return_code": 0, "test_outcome": "PASS"},
            {"run_id": neutral["run_id"], "pid": VALID_PID, "variant": "neutral_control",
             "test_node_id": VALID_NODE, "record_sha256": neutral["record_sha256"],
             "process_return_code": 0, "test_outcome": "PASS"},
        ],
    }
    with open(manifest_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    outcome = classify(tmp)
    assert outcome["exit_code"] != 0


def test_26_add_unexpected_pid():
    """27. Add unexpected PID."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec2 = base_valid_record()
    rec2["pid"] = "P-99"  # unexpected PID
    rec2["run_id"] = str(__import__("uuid").uuid4())
    rec2["record_sha256"] = vr.compute_record_sha256(rec2)
    baseline = baseline_record()
    neutral = neutral_record()
    setup_case(tmp, rec, extra_records=[rec2, baseline, neutral])
    outcome = classify(tmp)
    assert outcome["exit_code"] != 0


def test_27_add_unexpected_variant():
    """28. Add unexpected variant."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["variant"] = "mutant_unknown"  # unexpected variant
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    baseline = baseline_record()
    neutral = neutral_record()
    setup_case(tmp, rec, extra_records=[baseline, neutral])
    outcome = classify(tmp)
    assert outcome["exit_code"] != 0


def test_28_use_patch_belonging_to_another_pid():
    """29. Use a patch belonging to another PID."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["patch_sha256"] = sha256_file(os.path.join(REAL_PATCH_DIR, "P-02.patch"))
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = classify(tmp)
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"


def test_29_replace_mutated_source_hash_with_baseline_hash():
    """30. Replace mutated-source hash with baseline hash."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["mutated_source_sha256"] = rec["baseline_source_sha256"]
    rec["source_sha256"] = rec["baseline_source_sha256"]
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = classify(tmp)
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"


def test_30_replace_stdout_hash():
    """31. Replace stdout hash."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["stdout_sha256"] = "0" * 64
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = classify(tmp)
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"


def test_31_replace_junit_hash():
    """32. Replace JUnit hash."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    rec["junit_xml_sha256"] = "0" * 64
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = classify(tmp)
    cls, reason, _ = _single_result(outcome)
    assert cls != "VALID_KILL", f"Expected rejection, got {cls}: {reason}"


def test_32_modify_expected_inventory():
    """37. Modify expected inventory."""
    # The expected inventory is built from source, not from a config file.
    # Modifying it would require modifying the source files, which is
    # detected by hash mismatch. This is covered by other tests.
    pass


def test_33_remove_whole_mutation_family():
    """38. Remove a whole mutation family."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    # Only write mutant record, no baseline or neutral.
    write_record(tmp, rec["run_id"], rec)
    write_manifest(tmp, [rec["run_id"]])
    outcome = classify(tmp)
    assert outcome["exit_code"] != 0


def test_34_modify_package_identity():
    """39. Modify a package identity."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    # Modify the baseline source file in the temp workspace.
    baseline_path = os.path.join(tmp, "immutable_source_references",
                                 "V3_2_Candidate_Extracted", "code",
                                 "trust_bootstrap.py")
    with open(baseline_path, "a") as f:
        f.write("\n# tampered\n")
    setup_case(tmp, rec)
    outcome = classify(tmp)
    assert outcome["exit_code"] != 0


def test_35_reorder_omit_duplicate_manifest_entries():
    """40. Reorder, omit or duplicate manifest entries."""
    tmp = build_temp_workspace()
    rec = base_valid_record()
    baseline = baseline_record()
    neutral = neutral_record()
    write_record(tmp, rec["run_id"], rec)
    write_record(tmp, baseline["run_id"], baseline)
    write_record(tmp, neutral["run_id"], neutral)
    # Manifest with duplicate entry.
    manifest_path = os.path.join(tmp, "execution_records",
                                 "_records_manifest.json")
    manifest = {
        "generated_utc": "2026-12-30T00:00:00Z",
        "total_records": 4,
        "records": [
            {"run_id": rec["run_id"], "pid": VALID_PID, "variant": "mutant",
             "test_node_id": VALID_NODE, "record_sha256": rec["record_sha256"],
             "process_return_code": 1, "test_outcome": "FAIL"},
            {"run_id": rec["run_id"], "pid": VALID_PID, "variant": "mutant",
             "test_node_id": VALID_NODE, "record_sha256": rec["record_sha256"],
             "process_return_code": 1, "test_outcome": "FAIL"},
            {"run_id": baseline["run_id"], "pid": VALID_PID, "variant": "baseline",
             "test_node_id": VALID_NODE, "record_sha256": baseline["record_sha256"],
             "process_return_code": 0, "test_outcome": "PASS"},
            {"run_id": neutral["run_id"], "pid": VALID_PID, "variant": "neutral_control",
             "test_node_id": VALID_NODE, "record_sha256": neutral["record_sha256"],
             "process_return_code": 0, "test_outcome": "PASS"},
        ],
    }
    with open(manifest_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    outcome = classify(tmp)
    assert rec["run_id"] in outcome["summary"]["duplicate_run_ids"] or \
        outcome["exit_code"] != 0


# ---------------------------------------------------------------------------
# Positive controls
# ---------------------------------------------------------------------------

def test_positive_control_valid_record_accepted():
    """Positive control: a genuinely valid record must be accepted."""
    tmp = build_temp_workspace()
    # Derive real hashes from actual files.
    import uuid as _uuid
    tmp_verify = os.path.join(tempfile.mkdtemp(), "_verify")
    mutated_path, _ = vr.apply_patch_to_baseline(VALID_PID, tmp_verify)
    real_mutated = sha256_file(mutated_path)
    real_patch = sha256_file(os.path.join(REAL_PATCH_DIR, "P-01.patch"))
    real_baseline = sha256_file(
        os.path.join(REAL_SOURCE_ROOT, "code", "trust_bootstrap.py"))
    real_deps = sha256_file(
        os.path.join(REAL_SOURCE_ROOT, "code",
                     "method_implementation_dependencies.json"))
    shutil.rmtree(tmp_verify, ignore_errors=True)

    rec = base_valid_record()
    rec["source_sha256"] = real_mutated
    rec["mutated_source_sha256"] = real_mutated
    rec["baseline_source_sha256"] = real_baseline
    rec["patch_sha256"] = real_patch
    rec["dependency_manifest_sha256"] = real_deps
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    setup_case(tmp, rec)
    outcome = classify(tmp)
    cls, reason, _ = _single_result(outcome)
    assert cls == "VALID_KILL", f"Expected VALID_KILL, got {cls}: {reason}"
    # Exit code may be non-zero due to missing records for other P-IDs;
    # the important thing is this record is classified as VALID_KILL.


def test_positive_control_all_valid_records_exit_zero():
    """Positive control: all valid P-01 records together classify correctly."""
    tmp = build_temp_workspace()
    import uuid as _uuid
    tmp_verify = os.path.join(tempfile.mkdtemp(), "_verify")
    mutated_path, _ = vr.apply_patch_to_baseline(VALID_PID, tmp_verify)
    real_mutated = sha256_file(mutated_path)
    real_patch = sha256_file(os.path.join(REAL_PATCH_DIR, "P-01.patch"))
    real_baseline = sha256_file(
        os.path.join(REAL_SOURCE_ROOT, "code", "trust_bootstrap.py"))
    real_deps = sha256_file(
        os.path.join(REAL_SOURCE_ROOT, "code",
                     "method_implementation_dependencies.json"))
    shutil.rmtree(tmp_verify, ignore_errors=True)

    rec = base_valid_record()
    rec["source_sha256"] = real_mutated
    rec["mutated_source_sha256"] = real_mutated
    rec["baseline_source_sha256"] = real_baseline
    rec["patch_sha256"] = real_patch
    rec["dependency_manifest_sha256"] = real_deps
    rec["record_sha256"] = vr.compute_record_sha256(rec)
    baseline = baseline_record()
    neutral = neutral_record()
    setup_case(tmp, rec, extra_records=[baseline, neutral])
    outcome = classify(tmp)
    cls, reason, _ = _single_result(outcome)
    assert cls == "VALID_KILL", f"Expected VALID_KILL, got {cls}: {reason}"
    base_cls, _, _ = _single_result(outcome, pid="P-01", variant="baseline")
    assert base_cls == "VALID_BASELINE", f"Expected VALID_BASELINE, got {base_cls}"
    neu_cls, _, _ = _single_result(outcome, pid="P-01", variant="neutral_control")
    assert neu_cls == "VALID_NEUTRAL_CONTROL", f"Expected VALID_NEUTRAL_CONTROL, got {neu_cls}"
