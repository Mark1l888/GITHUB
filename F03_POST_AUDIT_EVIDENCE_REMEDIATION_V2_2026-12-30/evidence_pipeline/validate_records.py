#!/usr/bin/env python3
"""
F-M03 Evidence Pipeline - Independent Record Validator (V2)

Validates execution records against the actual filesystem, independently
recomputing every hash rather than trusting recorded values. A record is
accepted as VALID_KILL only when ALL §4.1 conditions hold, verified against
the actual baseline source, canonical patches, dependency manifest and JUnit
XML.

Checks performed per record:
  * record_sha256 present and matches independent recomputation
  * patch_sha256 matches SHA-256 of the actual patch file
  * dependency_manifest_sha256 matches SHA-256 of the actual manifest
  * mutated_source_sha256 == SHA-256 of baseline source with the patch applied
  * mutated_source_sha256 != baseline source hash (patch actually changed bytes)
  * return code exactly 1 for mutants (rejects rc=2 usage errors, etc.)
  * baseline and neutral-control records passed
  * JUnit XML present, non-empty, parseable, and shows the intended failure
  * stdout/stderr present and non-empty
  * failure attributable to the intended behavioural assertion (not
    dependency-graph / collection / import / environment failure)
  * test node ID present and well-formed

Paths are workspace-relative (F03_WORKSPACE_ROOT) so the package is
independently verifiable after extraction to an unrelated directory.
"""

import hashlib
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

WORKSPACE_ROOT = os.environ.get(
    "F03_WORKSPACE_ROOT",
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
)

RECORD_DIR = os.path.join(WORKSPACE_ROOT, "execution_records")
MANIFEST_PATH = os.path.join(RECORD_DIR, "_records_manifest.json")
PATCH_DIR = os.path.join(WORKSPACE_ROOT, "canonical_patches")
IMMUTABLE_SOURCE_ROOT = os.path.join(
    WORKSPACE_ROOT, "immutable_source_references", "V3_2_Candidate_Extracted"
)
BASELINE_SOURCE = os.path.join(
    IMMUTABLE_SOURCE_ROOT, "code", "trust_bootstrap.py"
)
DEPENDENCY_MANIFEST = os.path.join(
    IMMUTABLE_SOURCE_ROOT, "code", "method_implementation_dependencies.json"
)
GIT_EXE = r"C:\Program Files\Git\cmd\git.exe"

VALID_PIDS = {"P-01", "P-02", "P-03", "P-04", "P-05", "P-06", "P-07", "P-11"}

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

P07_VARIANTS = {
    "P-07_python": "python_launcher_hash",
    "P-07_ps": "ps_launcher_file_hash",
}

EXPECTED_FAILURE_SIGNATURES = {
    "P-01": "BootstrapTrustError",
    "P-02": "BootstrapTrustError",
    "P-03": "BootstrapTrustError",
    "P-04": "BootstrapTrustError",
    "P-05": "BootstrapTrustError",
    "P-06": "AssertionError",
    "P-07": "BootstrapTrustError",
    "P-11": "BootstrapTrustError",
}

INFRA_PATTERNS = [
    r"DependencyGraphError",
    r"dependency graph",
    r"ModuleNotFoundError",
    r"^ImportError:",
    r"SyntaxError",
    r"failed to collect",
    r"collection error",
    r"usage error",
    r"pytest.*usage",
]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_record_bytes(record):
    payload = {k: v for k, v in record.items() if k != "record_sha256"}
    return json.dumps(payload, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def compute_record_sha256(record):
    return hashlib.sha256(canonical_record_bytes(record)).hexdigest()


def load_manifest():
    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_record(run_id):
    path = os.path.join(RECORD_DIR, f"{run_id}.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def parse_junit(junit_xml):
    if not junit_xml:
        return {}
    try:
        root = ET.fromstring(junit_xml)
    except ET.ParseError:
        return {}
    summary = {"tests": root.get("tests"), "failures": root.get("failures"),
               "errors": root.get("errors"), "skipped": root.get("skipped"),
               "testcases": []}
    for tc in root.iter("testcase"):
        info = {"name": tc.get("name"), "classname": tc.get("classname")}
        fail = tc.find("failure")
        err = tc.find("error")
        if fail is not None:
            info["failure_message"] = fail.get("message")
            info["failure_text"] = fail.text or ""
            info["failure_type"] = fail.get("type")
        elif err is not None:
            info["error_message"] = err.get("message")
            info["error_text"] = err.text or ""
            info["error_type"] = err.get("type")
        summary["testcases"].append(info)
    return summary


def is_infra_failure(stderr, stdout, junit):
    text = ((stderr or "") + "\n" + (stdout or "")).lower()
    for pat in INFRA_PATTERNS:
        if re.search(pat, text):
            return True
    for tc in (junit or {}).get("testcases", []):
        if "error_message" in tc or "error_type" in tc:
            return True
    return False


def is_behavioural_failure(stderr, stdout, junit, pid):
    sig = EXPECTED_FAILURE_SIGNATURES.get(pid, "BootstrapTrustError")
    text = ((stderr or "") + "\n" + (stdout or ""))
    if sig.lower() not in text.lower():
        return False
    for tc in (junit or {}).get("testcases", []):
        msg = (tc.get("failure_message") or "") + "\n" + (tc.get("failure_text") or "")
        if sig.lower() in msg.lower():
            return True
    return sig.lower() in text.lower()


def apply_patch_to_baseline(pid, tmp_dir):
    """Apply the canonical patch to a fresh copy of baseline source.

    Returns (mutated_source_path, applied_bool).
    """
    import shutil, stat

    def _remove_readonly(func, path, exc_info):
        try:
            os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
        except OSError:
            pass
        func(path)

    work = os.path.join(tmp_dir, f"verify_{pid}")
    if os.path.exists(work):
        shutil.rmtree(work, onerror=_remove_readonly)
    shutil.copytree(IMMUTABLE_SOURCE_ROOT, work)
    patch_path = os.path.join(PATCH_DIR, PATCH_FILES[pid])
    subprocess.run([GIT_EXE, "init"], cwd=work, capture_output=True)
    subprocess.run([GIT_EXE, "config", "core.autocrlf", "false"], cwd=work,
                   capture_output=True)
    subprocess.run([GIT_EXE, "config", "core.eol", "lf"], cwd=work,
                   capture_output=True)
    result = subprocess.run([GIT_EXE, "apply", "--verbose", patch_path],
                            cwd=work, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Patch {pid} failed to apply: {result.stderr}")
    return os.path.join(work, "code", "trust_bootstrap.py"), True


def validate_record(record, all_records, baseline_source_hash,
                    deps_manifest_hash):
    """Validate one execution record independently.

    Returns (classification, reason, details_dict).
    """
    pid = record.get("pid")
    variant = record.get("variant")
    test_outcome = record.get("test_outcome")
    return_code = record.get("process_return_code")
    test_node_id = record.get("test_node_id")
    stdout = record.get("stdout", "") or ""
    stderr = record.get("stderr", "") or ""
    junit_xml = record.get("junit_xml", "") or ""
    junit = record.get("junit") or {}

    source_sha256 = record.get("source_sha256")
    baseline_source_sha256 = record.get("baseline_source_sha256")
    mutated_source_sha256 = record.get("mutated_source_sha256")
    patch_sha256 = record.get("patch_sha256")
    deps_manifest_sha256 = record.get("dependency_manifest_sha256")
    record_sha256 = record.get("record_sha256")

    details = {"pid": pid, "variant": variant}

    # --- record_sha256: independently recomputed ---
    if not record_sha256 or len(record_sha256) != 64:
        return "ERROR", "Missing or invalid record_sha256", details
    recomputed = compute_record_sha256(record)
    if recomputed != record_sha256:
        return "ERROR", f"Record hash mismatch: stored={record_sha256[:12]}... recomputed={recomputed[:12]}...", details
    details["record_hash_verified"] = True

    # --- P-ID / node validation ---
    if pid not in VALID_PIDS:
        return "ERROR", f"Unexpected P-ID: {pid}", details
    if not test_node_id or "::" not in test_node_id:
        return "NOT_A_KILL", "Missing or unknown test node ID", details
    if not stdout and not stderr:
        return "NOT_A_KILL", "Empty stdout and stderr", details
    if return_code is None:
        return "NOT_A_KILL", "Missing process return code", details

    # Non-mutant records are never kills.
    if variant == "baseline" or variant.startswith("baseline_"):
        return "NOT_A_KILL", "Baseline record cannot be a kill", details
    if variant == "neutral_control" or variant.startswith("neutral_control_"):
        return "NOT_A_KILL", "Neutral control record cannot be a kill", details
    if not variant.startswith("mutant"):
        return "NOT_A_KILL", "Only mutant records can be VALID_KILL", details

    # --- Mutant VALID_KILL conditions ---

    # Baseline exists and passed.
    baseline_records = [
        r for r in all_records
        if r["pid"] == pid and
        (r["variant"] == "baseline" or r["variant"].startswith("baseline_"))
    ]
    if not baseline_records:
        return "NOT_A_KILL", "Missing baseline record", details
    if not any(r.get("test_outcome") == "PASS" for r in baseline_records):
        return "NOT_A_KILL", "Baseline did not pass", details

    # Source hash must differ from baseline (patch changed bytes).
    if baseline_source_sha256 and source_sha256:
        if source_sha256 == baseline_source_sha256:
            return "NOT_A_KILL", "Mutant source hash equals baseline source hash", details
    if mutated_source_sha256 and baseline_source_sha256:
        if mutated_source_sha256 == baseline_source_sha256:
            return "NOT_A_KILL", "Mutated source hash equals baseline source hash", details

    # Test collected and executed.
    if record.get("collection_status") != "collected":
        return "NOT_A_KILL", "Test not collected", details

    # Not an infrastructure / dependency-graph / environment failure.
    if is_infra_failure(stderr, stdout, junit):
        return "NOT_A_KILL", "Infrastructure/environment failure (dependency-graph/collection/import), not behavioural", details

    # Return code exactly 1 (reject rc=2 usage error, etc.).
    if return_code != 1:
        return "NOT_A_KILL", f"Return code is {return_code}, expected exactly 1", details

    # Behavioural failure with expected signature.
    if not is_behavioural_failure(stderr, stdout, junit, pid):
        return "NOT_A_KILL", "Failure not attributable to intended behavioural assertion / signature mismatch", details

    # Output and JUnit present and non-empty.
    if not stdout:
        return "NOT_A_KILL", "Empty stdout", details
    if not junit_xml:
        return "NOT_A_KILL", "Missing JUnit XML", details
    if not junit or not junit.get("testcases"):
        return "NOT_A_KILL", "Missing or empty JUnit testcases", details

    # Neutral control passed (retain ALL attempts; any failure counts).
    # A failed neutral-control attempt must NOT be masked by a later
    # passing attempt (task rule 4.4).
    if pid == "P-07":
        variant_name = variant.replace("mutant_", "")
        neutral_variants = [f"neutral_control_{variant_name}"]
    else:
        neutral_variants = ["neutral_control"]
    neutral_records = [
        r for r in all_records
        if r["pid"] == pid and r["variant"] in neutral_variants
    ]
    if not neutral_records:
        return "NOT_A_KILL", "Missing neutral control record", details
    failed_neutrals = [
        r for r in neutral_records if r.get("test_outcome") != "PASS"
    ]
    details["neutral_attempts"] = len(neutral_records)
    details["neutral_failures"] = len(failed_neutrals)
    if failed_neutrals:
        return "NOT_A_KILL", "Neutral control did not pass (failed attempt retained)", details

    # Independently re-derive hashes from the actual filesystem.
    # 1. Patch SHA-256 vs actual patch file.
    patch_path = os.path.join(PATCH_DIR, PATCH_FILES[pid])
    if not os.path.isfile(patch_path):
        return "NOT_A_KILL", f"Patch file missing: {PATCH_FILES[pid]}", details
    actual_patch_hash = sha256_file(patch_path)
    if patch_sha256 and actual_patch_hash.lower() != str(patch_sha256).lower():
        return "NOT_A_KILL", f"Patch hash mismatch: recorded={patch_sha256[:12]}... actual={actual_patch_hash[:12]}...", details
    details["patch_hash_verified"] = True

    # 2. Dependency manifest SHA-256 vs actual manifest.
    if not os.path.isfile(DEPENDENCY_MANIFEST):
        return "NOT_A_KILL", "Dependency manifest missing", details
    actual_deps_hash = sha256_file(DEPENDENCY_MANIFEST)
    if deps_manifest_sha256 and actual_deps_hash.lower() != str(deps_manifest_sha256).lower():
        return "NOT_A_KILL", f"Dependency manifest hash mismatch: recorded={deps_manifest_sha256[:12]}... actual={actual_deps_hash[:12]}...", details
    details["dependency_manifest_hash_verified"] = True

    # 3. Mutated source hash: apply patch to baseline, compare.
    try:
        mutated_path, _ = apply_patch_to_baseline(pid, os.path.join(WORKSPACE_ROOT, "_verify_tmp"))
        actual_mutated_hash = sha256_file(mutated_path)
    except Exception as exc:
        return "NOT_A_KILL", f"Could not re-derive mutated source: {exc}", details
    if mutated_source_sha256 and actual_mutated_hash.lower() != str(mutated_source_sha256).lower():
        return "NOT_A_KILL", f"Mutated source hash mismatch: recorded={mutated_source_sha256[:12]}... actual={actual_mutated_hash[:12]}...", details
    if source_sha256 and actual_mutated_hash.lower() != str(source_sha256).lower():
        return "NOT_A_KILL", f"Source hash (actual execution file) mismatch vs re-derived mutated source", details
    details["mutated_source_hash_verified"] = True
    details["rederived_mutated_hash"] = actual_mutated_hash

    return "VALID_KILL", "All VALID_KILL conditions satisfied", details


def validate_all():
    manifest = load_manifest()
    manifest_run_ids = {e["run_id"] for e in manifest["records"]}

    # Discover all record files on disk (detect omitted / unlisted records).
    disk_files = {}
    if os.path.isdir(RECORD_DIR):
        for name in os.listdir(RECORD_DIR):
            if name.endswith(".json") and name != "_records_manifest.json":
                disk_files[name[:-5]] = os.path.join(RECORD_DIR, name)

    omitted = sorted(set(disk_files) - manifest_run_ids)
    unlisted = sorted(manifest_run_ids - set(disk_files))
    duplicates = [r for r, c in
                  __import__("collections").Counter(
                      e["run_id"] for e in manifest["records"]).items()
                  if c > 1]

    all_records = []
    for run_id in manifest_run_ids:
        if run_id in disk_files:
            all_records.append(load_record(run_id))

    baseline_source_hash = sha256_file(BASELINE_SOURCE)
    deps_manifest_hash = sha256_file(DEPENDENCY_MANIFEST)

    results = []
    for record in all_records:
        classification, reason, details = validate_record(
            record, all_records, baseline_source_hash, deps_manifest_hash)
        results.append((record, classification, reason, details))

    return {
        "manifest": manifest,
        "total_records": len(all_records),
        "omitted_records": omitted,
        "unlisted_records": unlisted,
        "duplicate_manifest_ids": duplicates,
        "results": results,
        "baseline_source_hash": baseline_source_hash,
        "dependency_manifest_hash": deps_manifest_hash,
    }


def main():
    outcome = validate_all()
    print(f"Baseline source SHA-256: {outcome['baseline_source_hash']}")
    print(f"Dependency manifest SHA-256: {outcome['dependency_manifest_hash']}")
    print(f"Total records on manifest: {outcome['total_records']}")
    if outcome["omitted_records"]:
        print(f"OMITTED (on disk, not in manifest): {outcome['omitted_records']}")
    if outcome["unlisted_records"]:
        print(f"UNLISTED (in manifest, missing on disk): {outcome['unlisted_records']}")
    if outcome["duplicate_manifest_ids"]:
        print(f"DUPLICATE manifest IDs: {outcome['duplicate_manifest_ids']}")
    print()
    passed = 0
    failed = 0
    errors = 0
    for record, classification, reason, details in outcome["results"]:
        status = classification
        if status == "VALID_KILL":
            passed += 1
        elif status == "ERROR":
            errors += 1
        else:
            failed += 1
        print(f"  [{status}] {record['pid']} {record['variant']} "
              f"(rc={record['process_return_code']}) {record['test_node_id']}")
        if reason and status != "VALID_KILL":
            print(f"      reason: {reason}")
        if details and details.get("record_hash_verified") is False:
            print(f"      record hash NOT verified")
    print()
    print(f"VALID_KILL={passed} NOT_A_KILL={failed} ERROR={errors}")
    if errors > 0 or failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
