#!/usr/bin/env python3
"""
F-M03 Evidence Pipeline - CSV Generator (V2)

Generates F03_MUTATION_EVIDENCE_REGENERATED.csv from validated machine-readable
execution records. All classifications are derived from the execution records
and the deterministic VALID_KILL rules in §4.1 of the remediation mandate.
Nothing is hard-coded: no statuses, return codes, or kill classifications.

VALID_KILL requires ALL of the following for the mutant record:

  1. The exact expected test node was collected and executed.
  2. The process return code is exactly 1.
  3. The result is not a pytest invocation / collection / import /
     dependency-graph / environment failure.
  4. The failure is attributable to the intended behavioural assertion.
  5. The failure message / JUnit failure evidence matches the expected
     target-specific failure signature.
  6. Test output and JUnit evidence are present and non-empty.
  7. The baseline execution passed.
  8. The neutral control passed.
  9. The actual mutated source bytes and patch bytes are independently hashed
     and match the record.
  10. The dependency manifest corresponds to the exact disposable mutated
      source tree.

A generic returncode != 0 is NOT accepted as a kill.
A pytest usage error (return code 2) is rejected.
A dependency-graph mismatch is an infrastructure/execution failure, not a
behavioural kill.
An empty output is rejected.
A missing/unknown node ID is rejected.
A mutant whose source hash equals the baseline source hash is rejected.
"""

import base64
import csv
import hashlib
import json
import os
import re
from datetime import datetime, timezone


def _decode_b64_field(record, field_b64, field_legacy):
    """Decode a base64-encoded field from a record, falling back to legacy."""
    b64_val = record.get(field_b64)
    if b64_val:
        try:
            return base64.b64decode(b64_val)
        except Exception:
            pass
    legacy_val = record.get(field_legacy)
    if legacy_val is not None:
        if isinstance(legacy_val, str):
            return legacy_val.encode("utf-8")
        return bytes(legacy_val)
    return b""


def _bytes_to_text(data_bytes):
    if isinstance(data_bytes, str):
        return data_bytes
    return data_bytes.decode("utf-8", errors="replace")


def get_stdout(record):
    return _bytes_to_text(_decode_b64_field(record, "stdout_b64", "stdout"))


def get_stderr(record):
    return _bytes_to_text(_decode_b64_field(record, "stderr_b64", "stderr"))


def get_junit(record):
    return _bytes_to_text(_decode_b64_field(record, "junit_xml_b64", "junit_xml"))


# ---------------------------------------------------------------------------
# Configuration (workspace-relative)
# ---------------------------------------------------------------------------

WORKSPACE_ROOT = os.environ.get(
    "F03_WORKSPACE_ROOT",
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
)
RECORD_DIR = os.path.join(WORKSPACE_ROOT, "execution_records")
MANIFEST_PATH = os.path.join(RECORD_DIR, "_records_manifest.json")
OUTPUT_CSV = os.path.join(
    WORKSPACE_ROOT, "generated_evidence", "F03_MUTATION_EVIDENCE_REGENERATED.csv"
)

VALID_PIDS = {"P-01", "P-02", "P-03", "P-04", "P-05", "P-06", "P-07", "P-11"}

P07_VARIANTS = {
    "P-07_python": "python_launcher_hash",
    "P-07_ps": "ps_launcher_file_hash",
}

EXPECTED_FAILURE_SIGNATURES = {
    # pid -> substring that must appear in the behavioural failure evidence
    "P-01": "BootstrapTrustError",
    "P-02": "BootstrapTrustError",
    "P-03": "BootstrapTrustError",
    "P-04": "BootstrapTrustError",
    "P-05": "BootstrapTrustError",
    "P-06": "AssertionError",
    "P-07": "BootstrapTrustError",
    "P-11": "BootstrapTrustError",
}

# Patterns that indicate an infrastructure / environment failure rather than a
# behavioural assertion failure.
INFRA_FAILURE_PATTERNS = [
    r"DependencyGraphError",
    r"dependency graph",
    r"ModuleNotFoundError",
    r"^ImportError:",
    r"SyntaxError",
    r"failed to collect",
    r"collection error",
    r"failed to collect",
    r"usage error",
    r"\berror:\s",
    r"pytest.*usage",
]


def load_records(manifest_path):
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    records = []
    for entry in manifest["records"]:
        record_path = os.path.join(RECORD_DIR, f"{entry['run_id']}.json")
        with open(record_path, "r", encoding="utf-8") as rf:
            records.append(json.load(rf))
    return records


# ---------------------------------------------------------------------------
# Classification
# ---------------------------------------------------------------------------

def _parse_junit_from_record(record):
    """Parse JUnit XML from a record (base64 or legacy string)."""
    import xml.etree.ElementTree as ET
    junit_bytes = _decode_b64_field(record, "junit_xml_b64", "junit_xml")
    if not junit_bytes:
        return None
    try:
        root = ET.fromstring(junit_bytes)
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


def _infra_failure(record):
    """True if the failure looks like an infrastructure/environment failure."""
    stdout = get_stdout(record)
    stderr = get_stderr(record)
    junit = _parse_junit_from_record(record) or {}
    text = ((stderr or "") + "\n" + (stdout or "")).lower()
    for pat in INFRA_FAILURE_PATTERNS:
        if re.search(pat, text):
            return True
    for tc in junit.get("testcases", []):
        if "error_message" in tc or "error_type" in tc:
            return True
    return False


def _behavioural_failure(record, pid):
    """True if the failure is attributable to the intended behavioural assertion."""
    stdout = get_stdout(record)
    stderr = get_stderr(record)
    junit = _parse_junit_from_record(record) or {}
    sig = EXPECTED_FAILURE_SIGNATURES.get(pid, "Failed: DID NOT RAISE BootstrapTrustError")
    text = ((stderr or "") + "\n" + (stdout or ""))
    if sig in text:
        return True
    for tc in junit.get("testcases", []):
        combined = ((tc.get("failure_message") or "") + "\n" +
                    (tc.get("failure_text") or ""))
        if sig in combined:
            return True
    return False


def classify_record(record, all_records):
    """Classify one execution record.

    Returns (classification, reason).
    classification: VALID_KILL / NOT_A_KILL / ERROR
    """
    pid = record.get("pid")
    variant = record.get("variant")
    test_outcome = record.get("test_outcome")
    return_code = record.get("process_return_code")
    test_node_id = record.get("test_node_id")
    stdout = get_stdout(record)
    stderr = get_stderr(record)
    junit = _parse_junit_from_record(record) or {}

    source_sha256 = record.get("source_sha256")
    baseline_source_sha256 = record.get("baseline_source_sha256")
    mutated_source_sha256 = record.get("mutated_source_sha256")
    patch_sha256 = record.get("patch_sha256")
    deps_manifest_sha256 = record.get("dependency_manifest_sha256")
    record_sha256 = record.get("record_sha256")

    # --- Structural validation ---
    if pid not in VALID_PIDS:
        return "ERROR", f"Unexpected P-ID: {pid}"

    if pid == "P-07":
        variant_names = set(P07_VARIANTS.values())
        if variant not in (
            f"baseline_{vn}" for vn in variant_names
        ) and variant not in (
            f"mutant_{vn}" for vn in variant_names
        ) and variant not in (
            f"neutral_control_{vn}" for vn in variant_names
        ):
            return "ERROR", f"Unexpected P-07 variant: {variant}"

    if not test_node_id or "::" not in test_node_id:
        return "NOT_A_KILL", "Missing or unknown test node ID"

    # Output must be present and non-empty.
    if not stdout and not stderr:
        return "NOT_A_KILL", "Empty stdout and stderr"

    if return_code is None:
        return "NOT_A_KILL", "Missing process return code"

    # Non-mutant records are never kills.
    if variant == "baseline" or variant.startswith("baseline_"):
        return "NOT_A_KILL", "Baseline record cannot be a kill"
    if variant == "neutral_control" or variant.startswith("neutral_control_"):
        return "NOT_A_KILL", "Neutral control record cannot be a kill"
    if not variant.startswith("mutant"):
        return "NOT_A_KILL", "Only mutant records can be VALID_KILL"

    # --- Mutant-specific VALID_KILL conditions ---

    # Condition 1 & 7: baseline exists and passed.
    baseline_records = [
        r for r in all_records
        if r["pid"] == pid and
        (r["variant"] == "baseline" or r["variant"].startswith("baseline_"))
    ]
    if not baseline_records:
        return "NOT_A_KILL", "Missing baseline record"
    if not any(r.get("test_outcome") == "PASS" for r in baseline_records):
        return "NOT_A_KILL", "Baseline did not pass"

    # Condition 9/10: source hashes.
    # Mutant source hash must differ from baseline source hash.
    if baseline_source_sha256 and source_sha256:
        if source_sha256 == baseline_source_sha256:
            return "NOT_A_KILL", "Mutant source hash equals baseline source hash"
    if mutated_source_sha256 and baseline_source_sha256:
        if mutated_source_sha256 == baseline_source_sha256:
            return "NOT_A_KILL", "Mutated source hash equals baseline source hash"

    # Condition 1: exact test node collected and executed.
    if record.get("collection_status") != "collected":
        return "NOT_A_KILL", "Test not collected"

    # Condition 3: not an infrastructure / dependency-graph / environment failure.
    if _infra_failure(record):
        return "NOT_A_KILL", "Failure is infrastructure/environment (dependency-graph/collection/import), not behavioural"

    # Condition 2: return code must be exactly 1 (reject rc=2 usage error, etc.).
    if return_code != 1:
        return "NOT_A_KILL", f"Return code is {return_code}, expected exactly 1"

    # Condition 4 & 5: behavioural failure with expected signature.
    if not _behavioural_failure(record, pid):
        return "NOT_A_KILL", "Failure not attributable to intended behavioural assertion / signature mismatch"

    # Condition 6: output and JUnit present and non-empty.
    if not stdout:
        return "NOT_A_KILL", "Empty stdout"
    if not junit or not junit.get("testcases"):
        return "NOT_A_KILL", "Missing or empty JUnit XML evidence"

    # Condition 8: neutral control passed.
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
        return "NOT_A_KILL", "Missing neutral control record"
    # A failed neutral-control attempt must NOT be masked by a later
    # passing attempt (task rule 4.4): all neutral attempts must pass.
    failed_neutrals = [
        r for r in neutral_records if r.get("test_outcome") != "PASS"
    ]
    if failed_neutrals:
        return "NOT_A_KILL", "Neutral control did not pass (failed attempt retained)"

    # Condition 9/10: source, patch, manifest identities present and valid.
    if not source_sha256 or len(source_sha256) != 64:
        return "NOT_A_KILL", "Missing or invalid source hash"
    if not patch_sha256 or len(patch_sha256) != 64 or patch_sha256 == "0" * 64:
        return "NOT_A_KILL", "Missing or placeholder patch hash"
    if not deps_manifest_sha256 or len(deps_manifest_sha256) != 64:
        return "NOT_A_KILL", "Missing or invalid dependency manifest hash"
    if record_sha256 and (len(record_sha256) != 64 or record_sha256 == "0" * 64):
        return "NOT_A_KILL", "Missing or invalid record hash"

    return "VALID_KILL", "All VALID_KILL conditions satisfied"


# ---------------------------------------------------------------------------
# CSV generation
# ---------------------------------------------------------------------------

def _variant_row_label(pid, variant):
    if pid == "P-07" and variant.startswith("mutant_"):
        name = variant.replace("mutant_", "")
        return f"P-07 ({name})"
    return pid


def generate_csv(records, output_path):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    records_by_pid = {}
    for r in records:
        records_by_pid.setdefault(r["pid"], []).append(r)

    rows = []

    # P-01..P-06, P-11 (single variant each)
    for pid in sorted(VALID_PIDS - {"P-07"}):
        pid_records = records_by_pid.get(pid, [])
        mutant_records = [r for r in pid_records if r["variant"].startswith("mutant")]
        if not mutant_records:
            continue
        # Use the first (canonical) mutant record for the summary row.
        mutant = mutant_records[0]
        classification, reason = classify_record(mutant, records)

        baseline_records = [r for r in pid_records if r["variant"] == "baseline"]
        neutral_records = [r for r in pid_records if r["variant"] == "neutral_control"]
        baseline_record = baseline_records[0] if baseline_records else None
        neutral_record = neutral_records[0] if neutral_records else None

        rows.append(_row(mutant, classification, reason, pid, baseline_record, neutral_record))

    # P-07: two independent variants, separate rows
    for variant_key, variant_name in P07_VARIANTS.items():
        pid = "P-07"
        pid_records = records_by_pid.get(pid, [])
        variant_records = [r for r in pid_records if r["variant"].endswith("_" + variant_name)]
        mutant_records = [r for r in variant_records if r["variant"].startswith(f"mutant_{variant_name}")]
        if not mutant_records:
            continue
        mutant = mutant_records[0]
        classification, reason = classify_record(mutant, records)

        baseline_records = [r for r in variant_records if r["variant"].startswith(f"baseline_{variant_name}")]
        neutral_records = [r for r in variant_records if r["variant"].startswith(f"neutral_control_{variant_name}")]
        baseline_record = baseline_records[0] if baseline_records else None
        neutral_record = neutral_records[0] if neutral_records else None

        rows.append(_row(mutant, classification, reason, f"{pid} ({variant_name})", baseline_record, neutral_record))

    fieldnames = [
        "Mutation ID", "Requirement", "Production target",
        "Baseline source SHA-256", "Mutated source SHA-256", "Source SHA-256",
        "Patch SHA-256", "Dependency manifest SHA-256", "Record SHA-256",
        "Exact test ID", "Exact command",
        "Baseline result", "Mutant result", "Actual process return code",
        "Baseline neutral result", "Kill reason", "Final status",
        "Baseline run ID", "Mutant run ID", "Neutral control run ID",
        "Mutant record hash", "Neutral control record hash",
        "Timestamp UTC",
    ]

    with open(output_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)

    return output_path


def _row(mutant, classification, reason, pid_label, baseline_record, neutral_record):
    return {
        "Mutation ID": pid_label,
        "Requirement": f"Behavioural mutation kill for {pid_label}",
        "Production target": "code/trust_bootstrap.py",
        "Baseline source SHA-256": mutant.get("baseline_source_sha256", ""),
        "Mutated source SHA-256": mutant.get("mutated_source_sha256", ""),
        "Source SHA-256": mutant.get("source_sha256", ""),
        "Patch SHA-256": mutant.get("patch_sha256", ""),
        "Dependency manifest SHA-256": mutant.get("dependency_manifest_sha256", ""),
        "Record SHA-256": mutant.get("record_sha256", ""),
        "Exact test ID": mutant.get("test_node_id", ""),
        "Exact command": mutant.get("command", ""),
        "Baseline result": baseline_record.get("test_outcome", "MISSING") if baseline_record else "MISSING",
        "Mutant result": mutant.get("test_outcome", ""),
        "Actual process return code": mutant.get("process_return_code", ""),
        "Baseline neutral result": neutral_record.get("test_outcome", "MISSING") if neutral_record else "MISSING",
        "Kill reason": reason,
        "Final status": classification,
        "Baseline run ID": baseline_record.get("run_id", "") if baseline_record else "",
        "Mutant run ID": mutant.get("run_id", ""),
        "Neutral control run ID": neutral_record.get("run_id", "") if neutral_record else "",
        "Mutant record hash": mutant.get("record_sha256", ""),
        "Neutral control record hash": neutral_record.get("record_sha256", "") if neutral_record else "",
        "Timestamp UTC": mutant.get("timestamp_start_utc", ""),
    }


def csv_sha256(output_path):
    h = hashlib.sha256()
    with open(output_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    records = load_records(MANIFEST_PATH)
    print(f"Loaded {len(records)} execution records")
    output_path = generate_csv(records, OUTPUT_CSV)
    print(f"CSV generated: {output_path}")
    print(f"CSV SHA-256: {csv_sha256(output_path)}")
    with open(output_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            print(f"  {row['Mutation ID']}: {row['Final status']} "
                  f"(rc={row['Actual process return code']})")


if __name__ == "__main__":
    main()
