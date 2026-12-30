#!/usr/bin/env python3
"""
F-M03 Evidence Pipeline - Execution Record Capture (V3)

Captures machine-readable execution records for the eight original P-IDs
(P-01..P-06, P-07 x2 variants, P-11):

  - Baseline execution (original source, designated test passes)
  - Mutant execution (canonical patch applied, designated test fails)
  - Neutral control execution (behaviorally-neutral comment, test passes)

Design requirements (F-M03, A-09):

  * NO hard-coded mutant / source / patch hashes. Every hash is computed
    from the actual file present in the disposable execution workspace.
  * BINARY-SAFE OUTPUT (A-09): stdout, stderr, and JUnit XML are captured
    as raw bytes from the subprocess (no text=True, no encoding replacement).
    Standalone binary files are written for each; embedded values in the
    record are base64-encoded representations of those exact bytes.
    Embedded stdout/stderr/junit_xml MUST match standalone files byte-for-byte.
  * Full execution provenance captured from the executing process:
    Python implementation/version, pytest version, OS/build, executable path,
    working directory, command arguments, UTC start/end timestamps, return
    code, collected node ID, actual test outcome.
  * pytest run with --junitxml so structured JUnit failure evidence is
    preserved (pytest writes failures to stdout, not stderr).
  * Dependency-graph re-pinning (P-07/P-11) performed ONLY inside the
    disposable copy; the immutable V3.2 Candidate is never modified.
  * Record hash = SHA-256 of the canonical record with the record_sha256
    field removed; persisted in the record at write time.

All paths are relative to the workspace root or derived from an explicit
configuration object so the package is verifiable after extraction to an
unrelated directory.
"""

import base64
import hashlib
import json
import os
import shutil
import subprocess
import sys
import uuid
import xml.etree.ElementTree as ET
from datetime import datetime, timezone


# ---------------------------------------------------------------------------
# Configuration (workspace-relative; overridable via environment)
# ---------------------------------------------------------------------------

WORKSPACE_ROOT = os.environ.get(
    "F03_WORKSPACE_ROOT",
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
)

IMMUTABLE_SOURCE_ROOT = os.path.join(
    WORKSPACE_ROOT, "immutable_source_references", "V3_2_Candidate_Extracted"
)
PATCH_DIR = os.path.join(WORKSPACE_ROOT, "canonical_patches")
RECORD_DIR = os.path.join(WORKSPACE_ROOT, "execution_records")
JUNIT_DIR = os.path.join(WORKSPACE_ROOT, "junit_xml")
STANDALONE_DIR = os.path.join(WORKSPACE_ROOT, "standalone_outputs")
WORK_ROOT = os.path.join(WORKSPACE_ROOT, "disposable_executions")

PYTHON_EXE = os.environ.get(
    "F03_PYTHON_EXE", r"C:\Program Files\Python312\python.exe"
)
GIT_EXE = os.environ.get("F03_GIT_EXE", "git")

# Dependency manifest = the file whose hash authenticates trust_bootstrap.py
DEPENDENCY_MANIFEST = os.path.join(
    IMMUTABLE_SOURCE_ROOT, "code", "method_implementation_dependencies.json"
)
BASELINE_SOURCE = os.path.join(
    IMMUTABLE_SOURCE_ROOT, "code", "trust_bootstrap.py"
)
BASELINE_TEST = os.path.join(
    IMMUTABLE_SOURCE_ROOT, "tests", "v17", "test_trust_bootstrap_mutations.py"
)

# P-IDs requiring dependency-graph re-pinning when trust_bootstrap.py changes
REPIN_PIDS = {"P-07", "P-11"}

# Test node IDs per P-ID / variant
TEST_NODES = {
    "P-01": "tests/v17/test_trust_bootstrap_mutations.py::TestP01_IndependentlyPinnedTrustAnchor::test_anchor_fingerprint_mismatch_rejected",
    "P-02": "tests/v17/test_trust_bootstrap_mutations.py::TestP02_AnchorToRootAuthentication::test_invalid_root_signature_rejected",
    "P-03": "tests/v17/test_trust_bootstrap_mutations.py::TestP03_RejectSelfSignedRootTrust::test_self_signed_root_trust_rejected",
    "P-04": "tests/v17/test_trust_bootstrap_mutations.py::TestP04_BootstrapTrustSignatureVerification::test_invalid_bootstrap_signature_rejected",
    "P-05": "tests/v17/test_trust_bootstrap_mutations.py::TestP05_ExactPythonRuntimeHashPin::test_runtime_hash_mismatch_rejected",
    "P-06": "tests/v17/test_trust_bootstrap_mutations.py::TestP06_RejectPathSelectedInterpreter::test_no_sys_executable_fallback",
    "P-07_python": "tests/v17/test_trust_bootstrap_mutations.py::TestP07_LauncherHashVerification::test_python_launcher_hash_mismatch_rejected",
    "P-07_ps": "tests/v17/test_trust_bootstrap_mutations.py::TestP07_LauncherHashVerification::test_ps_launcher_hash_mismatch_rejected",
    "P-11": "tests/v17/test_trust_bootstrap_mutations.py::TestP11_ImportShadowingProtection::test_import_shadowing_detected",
}

PATCH_FILES = {
    "P-01": "P-01.patch",
    "P-02": "P-02.patch",
    "P-03": "P-03.patch",
    "P-04": "P-04.patch",
    "P-05": "P-05.patch",
    "P-06": "P-06.patch",
    "P-07": "P-07.patch",
    "P-11": "P-11.patch",
}

P07_VARIANT = {
    "P-07_python": "python_launcher_hash",
    "P-07_ps": "ps_launcher_file_hash",
}

VALID_PIDS = ["P-01", "P-02", "P-03", "P-04", "P-05", "P-06", "P-11"]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _remove_readonly(func, path, exc_info):
    import stat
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


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def iso_now():
    return datetime.now(timezone.utc)


def canonical_record_bytes(record_without_hash):
    """Canonical JSON bytes for a record excluding record_sha256."""
    payload = {k: v for k, v in record_without_hash.items() if k != "record_sha256"}
    return json.dumps(payload, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def compute_record_sha256(record):
    """SHA-256 of the canonical record with record_sha256 removed."""
    return sha256_bytes(canonical_record_bytes(record))


def python_runtime_info():
    implementation = getattr(sys, "implementation", None)
    impl_name = getattr(implementation, "name", "unknown") if implementation else "unknown"
    return {
        "implementation": impl_name,
        "version": sys.version,
        "version_info": list(sys.version_info),
        "executable": sys.executable,
    }


def pytest_version():
    try:
        import pytest as _pytest
        return getattr(_pytest, "__version__", "unknown")
    except Exception:
        return "unknown"


def dependency_versions():
    versions = {}
    try:
        import pytest as _pytest
        versions["pytest"] = getattr(_pytest, "__version__", "unknown")
    except Exception:
        versions["pytest"] = "unknown"
    try:
        import cryptography as _crypto
        versions["cryptography"] = getattr(_crypto, "__version__", "unknown")
    except Exception:
        versions["cryptography"] = "unknown"
    return versions


def os_info():
    import platform
    return {
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "machine": platform.machine(),
        "processor": platform.processor(),
    }


# ---------------------------------------------------------------------------
# Disposable workspace setup
# ---------------------------------------------------------------------------

def setup_disposable_copy(work_dir, apply_patch=False, patch_path=None,
                          negative_control=False, repin_deps=False,
                          remove_shadow_file=True):
    """Create a fresh disposable copy of the V3.2 Candidate with options.

    Returns the work_dir path.

    If remove_shadow_file (default True), any root-level trust_bootstrap.py
    is removed after copying. This file is NOT part of the immutable V3.2
    Candidate; it is a CRLF shadow-file string that can mask P-07 failures
    by triggering the import-shadowing guard (see A-02). Removing it ensures
    P-07 runs from a verified-clean workspace.
    """
    if os.path.exists(work_dir):
        shutil.rmtree(work_dir, onerror=_remove_readonly)
    shutil.copytree(IMMUTABLE_SOURCE_ROOT, work_dir)

    # Remove root-level shadow file if present (A-02 clean-workspace isolation).
    if remove_shadow_file:
        root_tb = os.path.join(work_dir, "trust_bootstrap.py")
        if os.path.isfile(root_tb):
            os.remove(root_tb)

    if apply_patch and patch_path:
        subprocess.run([GIT_EXE, "init"], cwd=work_dir,
                       capture_output=True)
        subprocess.run([GIT_EXE, "config", "core.autocrlf", "false"],
                       cwd=work_dir, capture_output=True)
        subprocess.run([GIT_EXE, "config", "core.eol", "lf"],
                       cwd=work_dir, capture_output=True)
        result = subprocess.run([GIT_EXE, "apply", "--verbose", patch_path],
                                cwd=work_dir, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(
                f"Failed to apply patch {patch_path}: {result.stderr}")

    if negative_control:
        tb_path = os.path.join(work_dir, "code", "trust_bootstrap.py")
        with open(tb_path, "r", encoding="utf-8") as f:
            content = f.read()
        marker = "# NEGATIVE_CONTROL: behaviorally-neutral comment change\n"
        if marker not in content:
            content = marker + content
            with open(tb_path, "w", encoding="utf-8", newline="\n") as f:
                f.write(content)

    if repin_deps:
        tb_path = os.path.join(work_dir, "code", "trust_bootstrap.py")
        deps_path = os.path.join(work_dir, "code",
                                 "method_implementation_dependencies.json")
        new_tb_hash = sha256_file(tb_path)
        new_tb_size = os.path.getsize(tb_path)
        with open(deps_path, "r", encoding="utf-8") as f:
            deps = json.load(f)
        repinned_count = 0

        def update_entries(obj):
            nonlocal repinned_count
            if isinstance(obj, dict):
                if obj.get("path") == "code/trust_bootstrap.py":
                    obj["sha256"] = new_tb_hash
                    obj["size_bytes"] = new_tb_size
                    repinned_count += 1
                for v in obj.values():
                    update_entries(v)
            elif isinstance(obj, list):
                for item in obj:
                    update_entries(item)

        update_entries(deps)
        with open(deps_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(deps, f, indent=2, ensure_ascii=False)
        print(
            f"    Re-pinned {repinned_count} trust_bootstrap.py entries "
            f"in dependency graph (hash={new_tb_hash}, size={new_tb_size})"
        )

    return work_dir


def re_pin_dependency_graph(work_dir, tb_hash, tb_size):
    """Re-pin trust_bootstrap.py entries to tb_hash/tb_size in-place."""
    deps_path = os.path.join(work_dir, "code",
                             "method_implementation_dependencies.json")
    with open(deps_path, "r", encoding="utf-8") as f:
        deps = json.load(f)
    count = 0

    def update_entries(obj):
        nonlocal count
        if isinstance(obj, dict):
            if obj.get("path") == "code/trust_bootstrap.py":
                obj["sha256"] = tb_hash
                obj["size_bytes"] = tb_size
                count += 1
            for v in obj.values():
                update_entries(v)
        elif isinstance(obj, list):
            for item in obj:
                update_entries(item)

    update_entries(deps)
    with open(deps_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(deps, f, indent=2, ensure_ascii=False)
    return count


def verify_dependency_graph(work_dir, expected_tb_hash):
    """Return True if every trust_bootstrap.py entry in the graph matches."""
    deps_path = os.path.join(work_dir, "code",
                             "method_implementation_dependencies.json")
    with open(deps_path, "r", encoding="utf-8") as f:
        deps = json.load(f)
    ok = True
    count = 0

    def check(obj):
        nonlocal ok, count
        if isinstance(obj, dict):
            if obj.get("path") == "code/trust_bootstrap.py":
                count += 1
                if obj.get("sha256") != expected_tb_hash:
                    ok = False
            for v in obj.values():
                check(v)
        elif isinstance(obj, list):
            for item in obj:
                check(item)

    check(deps)
    return ok, count


# ---------------------------------------------------------------------------
# pytest execution with JUnit XML (binary-safe)
# ---------------------------------------------------------------------------

def write_standalone_file(work_dir, run_id, suffix, data_bytes):
    """Write raw bytes to a standalone file for byte-for-byte verification.

    Returns the file path.
    """
    os.makedirs(STANDALONE_DIR, exist_ok=True)
    path = os.path.join(STANDALONE_DIR, f"{run_id}{suffix}")
    with open(path, "wb") as f:
        f.write(data_bytes)
    return path


def run_pytest(test_node, work_dir, run_id):
    """Run pytest for a single test node with JUnit XML output.

    Captures stdout/stderr as RAW BYTES (no text=True, no encoding
    replacement) to guarantee binary-safe output (A-09).

    Returns a dict with command, returncode, stdout (bytes), stderr (bytes),
    junit_xml (bytes), junit_xml_sha256, start/end timestamps, and paths
    to standalone files.
    """
    junit_path = os.path.join(work_dir, "junit_result.xml")
    cmd = [
        PYTHON_EXE, "-m", "pytest", "-v", test_node,
        "-p", "no:cacheprovider", "--junitxml=" + junit_path,
    ]
    start = iso_now()
    result = subprocess.run(cmd, cwd=work_dir, capture_output=True,
                            timeout=300)
    end = iso_now()

    stdout_bytes = result.stdout
    stderr_bytes = result.stderr

    junit_bytes = b""
    junit_xml_sha256 = ""
    if os.path.isfile(junit_path):
        with open(junit_path, "rb") as f:
            junit_bytes = f.read()
        junit_xml_sha256 = sha256_bytes(junit_bytes)

    # Write standalone binary files (A-09: byte-for-byte verification).
    stdout_path = write_standalone_file(work_dir, run_id, ".stdout", stdout_bytes)
    stderr_path = write_standalone_file(work_dir, run_id, ".stderr", stderr_bytes)
    junit_path_standalone = write_standalone_file(work_dir, run_id, ".junit.xml", junit_bytes)

    return {
        "command": " ".join(cmd),
        "command_args": cmd,
        "returncode": result.returncode,
        "stdout_bytes": stdout_bytes,
        "stderr_bytes": stderr_bytes,
        "junit_xml_bytes": junit_bytes,
        "junit_xml_sha256": junit_xml_sha256,
        "stdout_sha256": sha256_bytes(stdout_bytes),
        "stderr_sha256": sha256_bytes(stderr_bytes),
        "timestamp_start_utc": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "timestamp_end_utc": end.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "standalone_stdout_path": stdout_path,
        "standalone_stderr_path": stderr_path,
        "standalone_junit_path": junit_path_standalone,
    }


def parse_junit_xml_bytes(junit_xml_bytes):
    """Parse JUnit XML bytes into a summary dict. Returns None if unparseable."""
    if not junit_xml_bytes:
        return None
    try:
        root = ET.fromstring(junit_xml_bytes)
    except ET.ParseError:
        return None
    summary = {
        "tests": root.get("tests"),
        "failures": root.get("failures"),
        "errors": root.get("errors"),
        "skipped": root.get("skipped"),
        "testcases": [],
    }
    for tc in root.iter("testcase"):
        tc_info = {
            "name": tc.get("name"),
            "classname": tc.get("classname"),
            "file": tc.get("file"),
            "line": tc.get("line"),
            "time": tc.get("time"),
        }
        failure = tc.find("failure")
        error = tc.find("error")
        if failure is not None:
            tc_info["failure_message"] = failure.get("message")
            tc_info["failure_text"] = failure.text or ""
            tc_info["failure_type"] = failure.get("type")
        elif error is not None:
            tc_info["error_message"] = error.get("message")
            tc_info["error_text"] = error.text or ""
            tc_info["error_type"] = error.get("type")
        summary["testcases"].append(tc_info)
    return summary


# ---------------------------------------------------------------------------
# Record capture
# ---------------------------------------------------------------------------

def capture_record(run_id, pid, variant, attempt_index, test_node,
                   work_dir, execution_result, baseline_source_hash,
                   mutated_source_hash, source_sha256, patch_sha256,
                   deps_manifest_hash, junit_summary, test_result):
    """Build a binary-safe execution record.

    stdout/stderr/junit_xml are stored as base64-encoded strings of the
    raw bytes. SHA-256 hashes are computed from the raw bytes.
    """
    rt = python_runtime_info()

    stdout_bytes = execution_result["stdout_bytes"]
    stderr_bytes = execution_result["stderr_bytes"]
    junit_bytes = execution_result["junit_xml_bytes"]

    record = {
        "run_id": run_id,
        "timestamp_start_utc": execution_result["timestamp_start_utc"],
        "timestamp_end_utc": execution_result["timestamp_end_utc"],
        "pid": pid,
        "variant": variant,
        "attempt_index": attempt_index,
        "test_node_id": test_node,
        "command": execution_result["command"],
        "command_args": execution_result["command_args"],
        "working_directory": work_dir,
        "executable_path": rt["executable"],
        "python_implementation": rt["implementation"],
        "python_version": rt["version"],
        "pytest_version": pytest_version(),
        "dependency_versions": dependency_versions(),
        "os": os_info(),
        "dependency_manifest_sha256": deps_manifest_hash,
        "baseline_source_sha256": baseline_source_hash,
        "mutated_source_sha256": mutated_source_hash,
        "source_sha256": source_sha256,
        "patch_sha256": patch_sha256,
        "junit_xml_sha256": execution_result["junit_xml_sha256"],
        # Base64-embedded raw bytes (A-09: binary-safe).
        "stdout_b64": base64.b64encode(stdout_bytes).decode("ascii"),
        "stderr_b64": base64.b64encode(stderr_bytes).decode("ascii"),
        "junit_xml_b64": base64.b64encode(junit_bytes).decode("ascii"),
        "stdout_sha256": execution_result["stdout_sha256"],
        "stderr_sha256": execution_result["stderr_sha256"],
        "process_return_code": execution_result["returncode"],
        "collection_status": (
            "collected" if b"collected" in stdout_bytes else "unknown"
        ),
        "test_outcome": test_result,
        "junit": junit_summary,
        "standalone_stdout_path": execution_result["standalone_stdout_path"],
        "standalone_stderr_path": execution_result["standalone_stderr_path"],
        "standalone_junit_path": execution_result["standalone_junit_path"],
        "classification": None,
    }
    record["record_sha256"] = compute_record_sha256(record)
    return record


def save_record(record, record_dir):
    os.makedirs(record_dir, exist_ok=True)
    path = os.path.join(record_dir, f"{record['run_id']}.json")
    # Persist record_sha256 AT WRITE TIME (it is already in the record).
    # Write with newline="\n" for deterministic LF line endings (A-07).
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(record, f, indent=2, ensure_ascii=False)
    return path


def verify_record_hash(record_path):
    """Independently recompute record_sha256 from file and compare."""
    with open(record_path, "r", encoding="utf-8") as f:
        record = json.load(f)
    stored = record.get("record_sha256")
    recomputed = compute_record_sha256(record)
    return stored == recomputed, stored, recomputed


# ---------------------------------------------------------------------------
# Main capture
# ---------------------------------------------------------------------------

def _variant_name(kind, variant_name):
    """Build a variant name: baseline / mutant / neutral_control[_<name>]."""
    return f"{kind}_{variant_name}" if variant_name else kind


def main():
    os.makedirs(RECORD_DIR, exist_ok=True)
    os.makedirs(JUNIT_DIR, exist_ok=True)
    os.makedirs(WORK_ROOT, exist_ok=True)
    os.makedirs(STANDALONE_DIR, exist_ok=True)

    baseline_source_hash = sha256_file(BASELINE_SOURCE)
    deps_manifest_hash = sha256_file(DEPENDENCY_MANIFEST)

    print(f"Baseline trust_bootstrap.py SHA-256: {baseline_source_hash}")
    print(f"Dependency manifest SHA-256: {deps_manifest_hash}")
    print()

    all_records = []

    def handle_pid(pid, test_node, needs_repin, variant_name=""):
        print(f"=== Processing {pid} ===")

        # ---- Baseline ----
        print(f"  [Baseline] {test_node}")
        base_variant = _variant_name("baseline", variant_name)
        base_work = os.path.join(WORK_ROOT, f"{pid}_{base_variant}")
        setup_disposable_copy(base_work)
        base_result = run_pytest(test_node, base_work,
                                 str(uuid.uuid4()))
        base_tb_hash = sha256_file(os.path.join(base_work, "code", "trust_bootstrap.py"))
        base_record_id = str(uuid.uuid4())
        base_record = capture_record(
            base_record_id, pid, base_variant, 0, test_node,
            base_work, base_result, baseline_source_hash, None,
            base_tb_hash, None, deps_manifest_hash,
            parse_junit_xml_bytes(base_result["junit_xml_bytes"]),
            "PASS" if base_result["returncode"] == 0 else "FAIL",
        )
        base_record_path = save_record(base_record, RECORD_DIR)
        ok, stored, recomputed = verify_record_hash(base_record_path)
        print(f"    rc={base_result['returncode']} outcome={base_record['test_outcome']} "
              f"record_hash_ok={ok}")
        all_records.append(base_record)
        shutil.rmtree(base_work, onerror=_remove_readonly)

        # ---- Mutant ----
        print(f"  [Mutant] {test_node}")
        patch_path = os.path.join(PATCH_DIR, PATCH_FILES[pid])
        mut_variant = _variant_name("mutant", variant_name)
        mut_work = os.path.join(WORK_ROOT, f"{pid}_{mut_variant}")
        setup_disposable_copy(mut_work, apply_patch=True, patch_path=patch_path)
        mut_tb_path = os.path.join(mut_work, "code", "trust_bootstrap.py")
        mut_tb_hash = sha256_file(mut_tb_path)
        patch_hash = sha256_file(patch_path)
        # Verify the patch was applied (source hash differs from baseline).
        if mut_tb_hash == baseline_source_hash:
            raise RuntimeError(
                f"Mutant source hash equals baseline for {pid}; patch not applied")
        # Re-pin dependency graph BEFORE executing pytest (P-07/P-11).
        if needs_repin:
            repin_count = re_pin_dependency_graph(mut_work, mut_tb_hash,
                                                   os.path.getsize(mut_tb_path))
            graph_ok, graph_count = verify_dependency_graph(mut_work, mut_tb_hash)
            print(f"    Dependency graph re-pinned: {repin_count} entries, "
                  f"verified={graph_ok} ({graph_count} entries)")
            if not graph_ok:
                raise RuntimeError(f"Dependency graph verification failed for {pid}")
        mut_result = run_pytest(test_node, mut_work, str(uuid.uuid4()))
        mut_record_id = str(uuid.uuid4())
        mut_record = capture_record(
            mut_record_id, pid, mut_variant, 0, test_node,
            mut_work, mut_result, baseline_source_hash, mut_tb_hash,
            mut_tb_hash, patch_hash, deps_manifest_hash,
            parse_junit_xml_bytes(mut_result["junit_xml_bytes"]),
            "FAIL" if mut_result["returncode"] != 0 else "PASS",
        )
        mut_record_path = save_record(mut_record, RECORD_DIR)
        ok, stored, recomputed = verify_record_hash(mut_record_path)
        print(f"    rc={mut_result['returncode']} outcome={mut_record['test_outcome']} "
              f"record_hash_ok={ok}")
        all_records.append(mut_record)
        shutil.rmtree(mut_work, onerror=_remove_readonly)

        # ---- Neutral control ----
        print(f"  [Neutral control] {test_node}")
        neg_variant = _variant_name("neutral_control", variant_name)
        neg_work = os.path.join(WORK_ROOT, f"{pid}_{neg_variant}")
        setup_disposable_copy(neg_work, negative_control=True,
                              repin_deps=needs_repin)
        neg_result = run_pytest(test_node, neg_work, str(uuid.uuid4()))
        neg_tb_hash = sha256_file(os.path.join(neg_work, "code", "trust_bootstrap.py"))
        neg_record_id = str(uuid.uuid4())
        neg_record = capture_record(
            neg_record_id, pid, neg_variant, 0, test_node,
            neg_work, neg_result, baseline_source_hash, None,
            neg_tb_hash, None, deps_manifest_hash,
            parse_junit_xml_bytes(neg_result["junit_xml_bytes"]),
            "PASS" if neg_result["returncode"] == 0 else "FAIL",
        )
        neg_record_path = save_record(neg_record, RECORD_DIR)
        ok, stored, recomputed = verify_record_hash(neg_record_path)
        print(f"    rc={neg_result['returncode']} outcome={neg_record['test_outcome']} "
              f"record_hash_ok={ok}")
        all_records.append(neg_record)
        shutil.rmtree(neg_work, onerror=_remove_readonly)

    for pid in VALID_PIDS:
        handle_pid(pid, TEST_NODES[pid], pid in REPIN_PIDS)

    # P-07: two independent variants
    print("\n=== Processing P-07 (two variants) ===")
    for variant_key in ["P-07_python", "P-07_ps"]:
        pid = "P-07"
        test_node = TEST_NODES[variant_key]
        variant_name = P07_VARIANT[variant_key]
        print(f"  [{variant_name}] {test_node}")
        handle_pid(pid, test_node, True, variant_name=variant_name)

    # Save manifest
    manifest = {
        "generated_utc": utc_now(),
        "workspace_root": WORKSPACE_ROOT,
        "total_records": len(all_records),
        "records": [
            {
                "run_id": r["run_id"],
                "pid": r["pid"],
                "variant": r["variant"],
                "attempt_index": r["attempt_index"],
                "test_node_id": r["test_node_id"],
                "record_sha256": r["record_sha256"],
                "process_return_code": r["process_return_code"],
                "test_outcome": r["test_outcome"],
            }
            for r in all_records
        ],
    }
    manifest_path = os.path.join(RECORD_DIR, "_records_manifest.json")
    with open(manifest_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    print(f"\n=== Capture complete: {len(all_records)} records ===")
    print(f"Manifest saved to: {manifest_path}")


if __name__ == "__main__":
    main()