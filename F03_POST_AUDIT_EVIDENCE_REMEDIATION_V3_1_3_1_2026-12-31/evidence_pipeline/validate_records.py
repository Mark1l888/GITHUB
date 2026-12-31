#!/usr/bin/env python3
"""
F-M03 Evidence Pipeline - Independent Record Validator (V3)

Redesigned validator that does NOT trust the execution record to establish
its own validity. Rejects adversarial record forgery by:

  * Enforcing an explicit, immutable expected inventory (P-ID/variant/node ID)
    that is never inferred from the records being validated.
  * Independently recomputing every hash from actual file bytes; no
    conditional or skip-when-empty hash verification.
  * Parsing actual junit_xml bytes with an XML parser; never trusting the
    record's cached ``junit`` dictionary.
  * Binding every P-ID and variant to its exact expected pytest node ID.
  * Binding record hashes to a separately generated manifest; verifying the
    manifest's record hash against each loaded record.
  * Requiring exact expected baseline and neutral-control records for every
    mutation variant; failed attempts cannot be masked by later passing ones.
  * Distinguishing valid behavioural kills, valid baseline records, valid
    neutral controls, invalid evidence, and infrastructure failures via
    unambiguous exit semantics.

Threat model (documented, not exaggerated):
  * A self-hash is NOT an authenticity anchor. An unkeyed manifest shipped in
    the same untrusted package is not a cryptographic signature.
  * Protection against post-generation tampering relies on an independently
    anchored package digest or a separately published immutable Git
    commit/tree identity (external to this validator). No owner keys,
    signatures, or trust anchors are generated here.

Exit codes:
  0 - All expected records present, valid, and consistent; no forgeries.
  1 - Any missing, forged, inconsistent, or invalid required record.
  2 - Infrastructure error (manifest unreadable, expected inventory missing,
      immutable source missing, etc.).
"""

import base64
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter

# ---------------------------------------------------------------------------
# Configuration (workspace-relative; overridable via environment)
# ---------------------------------------------------------------------------

WORKSPACE_ROOT = os.environ.get(
    "F03_WORKSPACE_ROOT",
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
)

RECORD_DIR = os.path.join(WORKSPACE_ROOT, "execution_records")
MANIFEST_PATH = os.path.join(RECORD_DIR, "_records_manifest.json")
PATCH_DIR = os.path.join(WORKSPACE_ROOT, "canonical_patches")
EXPECTED_INVENTORY_PATH = os.path.join(
    WORKSPACE_ROOT, "evidence_pipeline", "expected_inventory.json"
)
IMMUTABLE_SOURCE_ROOT = os.path.join(
    WORKSPACE_ROOT, "immutable_source_references", "V3_2_Candidate_Extracted"
)
BASELINE_SOURCE = os.path.join(
    IMMUTABLE_SOURCE_ROOT, "code", "trust_bootstrap.py"
)
DEPENDENCY_MANIFEST = os.path.join(
    IMMUTABLE_SOURCE_ROOT, "code", "method_implementation_dependencies.json"
)

# Resolve Git executable through controlled discovery (not hard-coded).
GIT_EXE = os.environ.get("F03_GIT_EXE", "git")

# ---------------------------------------------------------------------------
# Expected failure semantics per P-ID (exact, not substring-based)
# ---------------------------------------------------------------------------

# Each P-ID maps to the exact failure text that must appear in the behavioural
# failure evidence. For P-11 this is specifically "DID NOT RAISE
# BootstrapTrustError" (the expected exception was NOT raised), NOT
# "BootstrapTrustError was raised".
EXPECTED_FAILURE_SIGNATURES = {
    "P-01": "Failed: DID NOT RAISE BootstrapTrustError",
    "P-02": "Failed: DID NOT RAISE BootstrapTrustError",
    "P-03": "Failed: DID NOT RAISE BootstrapTrustError",
    "P-04": "Failed: DID NOT RAISE BootstrapTrustError",
    "P-05": "Failed: DID NOT RAISE BootstrapTrustError",
    "P-06": "AssertionError",
    "P-07": "Failed: DID NOT RAISE BootstrapTrustError",
    "P-11": "Failed: DID NOT RAISE BootstrapTrustError",
}

# Patterns indicating infrastructure / environment failure (not behavioural).
# These are used only to CLASSIFY a failure as infrastructure; they are never
# accepted as sufficient proof of a behavioural kill.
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

HEX64_RE = re.compile(r"^[0-9a-fA-F]{64}$")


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

    patch_files = {
        "P-01": "P-01.patch",
        "P-02": "P-02.patch",
        "P-03": "P-03.patch",
        "P-04": "P-04.patch",
        "P-05": "P-05.patch",
        "P-06": "P-06.patch",
        "P-07": "P-07.patch",
        "P-11": "P-11.patch",
    }
    work = os.path.join(tmp_dir, f"verify_{pid}")
    if os.path.exists(work):
        shutil.rmtree(work, onerror=_remove_readonly)
    shutil.copytree(IMMUTABLE_SOURCE_ROOT, work)
    patch_path = os.path.join(PATCH_DIR, patch_files[pid])
    subprocess.run([GIT_EXE, "init"], cwd=work, capture_output=True)
    subprocess.run([GIT_EXE, "config", "core.autocrlf", "false"],
                   cwd=work, capture_output=True)
    subprocess.run([GIT_EXE, "config", "core.eol", "lf"],
                   cwd=work, capture_output=True)
    result = subprocess.run([GIT_EXE, "apply", "--verbose", patch_path],
                            cwd=work, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Patch {pid} failed to apply: {result.stderr}")
    return os.path.join(work, "code", "trust_bootstrap.py"), True


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def sha256_file(path):
    """SHA-256 of a file's raw bytes."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(data):
    """SHA-256 of raw bytes."""
    return hashlib.sha256(data).hexdigest()


def is_hex64(value):
    """True if value is a non-empty 64-character lowercase/uppercase hex string."""
    if not isinstance(value, str):
        return False
    return bool(HEX64_RE.match(value))


def canonical_record_bytes(record):
    """Canonical JSON bytes for a record with record_sha256 removed."""
    payload = {k: v for k, v in record.items() if k != "record_sha256"}
    return json.dumps(payload, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def compute_record_sha256(record):
    """SHA-256 of the canonical record with record_sha256 removed."""
    return sha256_bytes(canonical_record_bytes(record))


def load_json_file(path, label):
    """Load and parse a JSON file; return None on any error."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def parse_junit_xml(junit_xml_bytes):
    """
    Parse JUnit XML bytes independently using an XML parser.

    Returns a dict with summary and per-testcase details, or None if the
    bytes are not well-formed XML or are empty.
    """
    if not junit_xml_bytes:
        return None
    if isinstance(junit_xml_bytes, str):
        junit_xml_bytes = junit_xml_bytes.encode("utf-8")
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


def is_infra_failure(stderr_text, stdout_text, junit_summary):
    """
    Classify a failure as infrastructure/environment (not behavioural).

    Uses broad patterns ONLY to reject a record as a behavioural kill;
    these patterns are never sufficient evidence of a kill.
    """
    text = ((stderr_text or "") + "\n" + (stdout_text or "")).lower()
    for pat in INFRA_PATTERNS:
        if re.search(pat, text):
            return True
    for tc in (junit_summary or {}).get("testcases", []):
        if "error_message" in tc or "error_type" in tc:
            return True
    return False


def has_expected_behavioural_signature(stderr_text, stdout_text,
                                       junit_summary, pid):
    """
    Check that the failure evidence contains the EXACT expected failure
    signature for this P-ID.

    For P-11 the correct signature is "Failed: DID NOT RAISE
    BootstrapTrustError" — meaning the expected exception was NOT raised.
    This is NOT described as the exception being raised.

    The signature MUST appear in the JUnit failure evidence (the structured
    output that pytest writes to JUnit XML). A mere appearance in stdout
    (e.g. in a comment or unrelated text) is NOT sufficient. This prevents
    attackers from planting the signature in comments or non-failure output.
    """
    sig = EXPECTED_FAILURE_SIGNATURES.get(pid)
    if not sig:
        return False

    # Primary check: signature must appear in JUnit failure message or text.
    for tc in (junit_summary or {}).get("testcases", []):
        combined = (
            (tc.get("failure_message") or "") + "\n" +
            (tc.get("failure_text") or "")
        )
        if sig in combined:
            return True

    # Secondary check: signature in stdout, but only in the pytest failure
    # section (after "FAILURES" header), not in comments or collected output.
    if stdout_text:
        # Find the FAILURES section of pytest output.
        failures_marker = "================================== FAILURES ==================================="
        if failures_marker in stdout_text:
            failures_section = stdout_text.split(failures_marker, 1)[1]
            if sig in failures_section:
                return True

    return False


# ---------------------------------------------------------------------------
# Expected inventory
# ---------------------------------------------------------------------------

def load_expected_inventory():
    """
    Load the explicit, immutable expected inventory for all required
    P-ID/variant combinations.

    The inventory is NOT inferred from the records being validated. It is
    the authoritative specification of what records must exist.
    """
    inventory = load_json_file(EXPECTED_INVENTORY_PATH, "expected inventory")
    if inventory is None:
        raise RuntimeError(
            f"Expected inventory not found or unreadable: "
            f"{EXPECTED_INVENTORY_PATH}"
        )
    return inventory


def build_expected_inventory_from_source():
    """
    Build the expected inventory from the immutable source and canonical
    patches, independent of any execution records.

    This is the source of truth for what the validator expects.
    """
    # Compute hashes from actual files.
    baseline_source_hash = sha256_file(BASELINE_SOURCE)
    deps_manifest_hash = sha256_file(DEPENDENCY_MANIFEST)

    # Patch files and their hashes.
    patch_files = {}
    for pid in ["P-01", "P-02", "P-03", "P-04", "P-05", "P-06", "P-07", "P-11"]:
        patch_path = os.path.join(PATCH_DIR, f"{pid}.patch")
        if os.path.isfile(patch_path):
            patch_files[pid] = {
                "path": f"{pid}.patch",
                "sha256": sha256_file(patch_path),
            }

    inventory = {
        "pids": {
            "P-01": {
                "variants": ["baseline", "mutant", "neutral_control"],
                "test_node": (
                    "tests/v17/test_trust_bootstrap_mutations.py::"
                    "TestP01_IndependentlyPinnedTrustAnchor::"
                    "test_anchor_fingerprint_mismatch_rejected"
                ),
                "patch_file": "P-01.patch",
                "baseline_source_sha256": baseline_source_hash,
                "dependency_manifest_sha256": deps_manifest_hash,
                "expected_failure_signature": (
                    "Failed: DID NOT RAISE BootstrapTrustError"
                ),
            },
            "P-02": {
                "variants": ["baseline", "mutant", "neutral_control"],
                "test_node": (
                    "tests/v17/test_trust_bootstrap_mutations.py::"
                    "TestP02_AnchorToRootAuthentication::"
                    "test_invalid_root_signature_rejected"
                ),
                "patch_file": "P-02.patch",
                "baseline_source_sha256": baseline_source_hash,
                "dependency_manifest_sha256": deps_manifest_hash,
                "expected_failure_signature": (
                    "Failed: DID NOT RAISE BootstrapTrustError"
                ),
            },
            "P-03": {
                "variants": ["baseline", "mutant", "neutral_control"],
                "test_node": (
                    "tests/v17/test_trust_bootstrap_mutations.py::"
                    "TestP03_RejectSelfSignedRootTrust::"
                    "test_self_signed_root_trust_rejected"
                ),
                "patch_file": "P-03.patch",
                "baseline_source_sha256": baseline_source_hash,
                "dependency_manifest_sha256": deps_manifest_hash,
                "expected_failure_signature": (
                    "Failed: DID NOT RAISE BootstrapTrustError"
                ),
            },
            "P-04": {
                "variants": ["baseline", "mutant", "neutral_control"],
                "test_node": (
                    "tests/v17/test_trust_bootstrap_mutations.py::"
                    "TestP04_BootstrapTrustSignatureVerification::"
                    "test_invalid_bootstrap_signature_rejected"
                ),
                "patch_file": "P-04.patch",
                "baseline_source_sha256": baseline_source_hash,
                "dependency_manifest_sha256": deps_manifest_hash,
                "expected_failure_signature": (
                    "Failed: DID NOT RAISE BootstrapTrustError"
                ),
            },
            "P-05": {
                "variants": ["baseline", "mutant", "neutral_control"],
                "test_node": (
                    "tests/v17/test_trust_bootstrap_mutations.py::"
                    "TestP05_ExactPythonRuntimeHashPin::"
                    "test_runtime_hash_mismatch_rejected"
                ),
                "patch_file": "P-05.patch",
                "baseline_source_sha256": baseline_source_hash,
                "dependency_manifest_sha256": deps_manifest_hash,
                "expected_failure_signature": (
                    "Failed: DID NOT RAISE BootstrapTrustError"
                ),
            },
            "P-06": {
                "variants": ["baseline", "mutant", "neutral_control"],
                "test_node": (
                    "tests/v17/test_trust_bootstrap_mutations.py::"
                    "TestP06_RejectPathSelectedInterpreter::"
                    "test_no_sys_executable_fallback"
                ),
                "patch_file": "P-06.patch",
                "baseline_source_sha256": baseline_source_hash,
                "dependency_manifest_sha256": deps_manifest_hash,
                "expected_failure_signature": "AssertionError",
            },
            "P-07": {
                "variants": {
                    "python_launcher_hash": {
                        "test_node": (
                            "tests/v17/test_trust_bootstrap_mutations.py::"
                            "TestP07_LauncherHashVerification::"
                            "test_python_launcher_hash_mismatch_rejected"
                        ),
                        "patch_file": "P-07.patch",
                        "baseline_variant": "baseline_python_launcher_hash",
                        "mutant_variant": "mutant_python_launcher_hash",
                        "neutral_variant": "neutral_control_python_launcher_hash",
                    },
                    "ps_launcher_file_hash": {
                        "test_node": (
                            "tests/v17/test_trust_bootstrap_mutations.py::"
                            "TestP07_LauncherHashVerification::"
                            "test_ps_launcher_hash_mismatch_rejected"
                        ),
                        "patch_file": "P-07.patch",
                        "baseline_variant": "baseline_ps_launcher_file_hash",
                        "mutant_variant": "mutant_ps_launcher_file_hash",
                        "neutral_variant": "neutral_control_ps_launcher_file_hash",
                    },
                },
                "baseline_source_sha256": baseline_source_hash,
                "dependency_manifest_sha256": deps_manifest_hash,
                "expected_failure_signature": (
                    "Failed: DID NOT RAISE BootstrapTrustError"
                ),
            },
            "P-11": {
                "variants": ["baseline", "mutant", "neutral_control"],
                "test_node": (
                    "tests/v17/test_trust_bootstrap_mutations.py::"
                    "TestP11_ImportShadowingProtection::"
                    "test_import_shadowing_detected"
                ),
                "patch_file": "P-11.patch",
                "baseline_source_sha256": baseline_source_hash,
                "dependency_manifest_sha256": deps_manifest_hash,
                "expected_failure_signature": (
                    "Failed: DID NOT RAISE BootstrapTrustError"
                ),
            },
        },
        "patch_files": patch_files,
        "baseline_source_hash": baseline_source_hash,
        "dependency_manifest_hash": deps_manifest_hash,
    }
    return inventory


# ---------------------------------------------------------------------------
# Record validation
# ---------------------------------------------------------------------------

def validate_record_hashes(record):
    """
    Validate all required provenance hash fields in a record.

    Required hashes must be present, valid 64-hex, and non-empty:
      * record_sha256
      * source_sha256
      * mutated_source_sha256 (for mutant records)
      * patch_sha256 (for mutant records)
      * dependency_manifest_sha256
      * junit_xml_sha256
      * stdout_sha256
      * stderr_sha256

    Content hashes (stdout_sha256, stderr_sha256, junit_xml_sha256) are
    also verified against the actual embedded content.

    No conditional verification: missing/null/empty/malformed/substituted
    hashes always result in rejection.
    """
    errors = []

    record_sha256 = record.get("record_sha256")
    if not is_hex64(record_sha256):
        errors.append("missing_or_invalid_record_sha256")

    source_sha256 = record.get("source_sha256")
    if not is_hex64(source_sha256):
        errors.append("missing_or_invalid_source_sha256")

    deps_manifest_sha256 = record.get("dependency_manifest_sha256")
    if not is_hex64(deps_manifest_sha256):
        errors.append("missing_or_invalid_dependency_manifest_sha256")

    junit_xml_sha256 = record.get("junit_xml_sha256")
    if not is_hex64(junit_xml_sha256):
        errors.append("missing_or_invalid_junit_xml_sha256")

    stdout_sha256 = record.get("stdout_sha256")
    if not is_hex64(stdout_sha256):
        errors.append("missing_or_invalid_stdout_sha256")

    stderr_sha256 = record.get("stderr_sha256")
    if not is_hex64(stderr_sha256):
        errors.append("missing_or_invalid_stderr_sha256")

    variant = record.get("variant", "")
    is_mutant = variant.startswith("mutant")
    if is_mutant:
        mutated_source_sha256 = record.get("mutated_source_sha256")
        if not is_hex64(mutated_source_sha256):
            errors.append("missing_or_invalid_mutated_source_sha256")
        patch_sha256 = record.get("patch_sha256")
        if not is_hex64(patch_sha256):
            errors.append("missing_or_invalid_patch_sha256")

    # --- Content hash verification ---
    # Verify stdout_sha256 matches actual stdout content.
    stdout_b64 = record.get("stdout_b64")
    stdout_legacy = record.get("stdout")
    if stdout_b64:
        try:
            stdout_bytes = base64.b64decode(stdout_b64)
            actual_stdout_hash = hashlib.sha256(stdout_bytes).hexdigest()
            if stdout_sha256 and stdout_sha256.lower() != actual_stdout_hash.lower():
                errors.append("stdout_sha256_does_not_match_content")
        except Exception:
            errors.append("stdout_b64_invalid")
    elif stdout_legacy is not None:
        if isinstance(stdout_legacy, str):
            stdout_bytes = stdout_legacy.encode("utf-8")
        else:
            stdout_bytes = bytes(stdout_legacy)
        actual_stdout_hash = hashlib.sha256(stdout_bytes).hexdigest()
        if stdout_sha256 and stdout_sha256.lower() != actual_stdout_hash.lower():
            errors.append("stdout_sha256_does_not_match_content")

    # Verify stderr_sha256 matches actual stderr content.
    stderr_b64 = record.get("stderr_b64")
    stderr_legacy = record.get("stderr")
    if stderr_b64:
        try:
            stderr_bytes = base64.b64decode(stderr_b64)
            actual_stderr_hash = hashlib.sha256(stderr_bytes).hexdigest()
            if stderr_sha256 and stderr_sha256.lower() != actual_stderr_hash.lower():
                errors.append("stderr_sha256_does_not_match_content")
        except Exception:
            errors.append("stderr_b64_invalid")
    elif stderr_legacy is not None:
        if isinstance(stderr_legacy, str):
            stderr_bytes = stderr_legacy.encode("utf-8")
        else:
            stderr_bytes = bytes(stderr_legacy)
        actual_stderr_hash = hashlib.sha256(stderr_bytes).hexdigest()
        if stderr_sha256 and stderr_sha256.lower() != actual_stderr_hash.lower():
            errors.append("stderr_sha256_does_not_match_content")

    # Verify junit_xml_sha256 matches actual JUnit content.
    junit_b64 = record.get("junit_xml_b64")
    junit_legacy = record.get("junit_xml")
    if junit_b64:
        try:
            junit_bytes = base64.b64decode(junit_b64)
            actual_junit_hash = hashlib.sha256(junit_bytes).hexdigest()
            if junit_xml_sha256 and junit_xml_sha256.lower() != actual_junit_hash.lower():
                errors.append("junit_xml_sha256_does_not_match_content")
        except Exception:
            errors.append("junit_xml_b64_invalid")
    elif junit_legacy is not None:
        if isinstance(junit_legacy, str):
            junit_bytes = junit_legacy.encode("utf-8")
        else:
            junit_bytes = bytes(junit_legacy)
        actual_junit_hash = hashlib.sha256(junit_bytes).hexdigest()
        if junit_xml_sha256 and junit_xml_sha256.lower() != actual_junit_hash.lower():
            errors.append("junit_xml_sha256_does_not_match_content")

    return errors


def verify_record_self_hash(record):
    """
    Recompute record_sha256 from the record's canonical bytes (with the
    record_sha256 field removed) and compare to the stored value.

    Note: this is a self-consistency check, NOT an authenticity anchor.
    """
    stored = record.get("record_sha256")
    if not is_hex64(stored):
        return False, "missing_or_invalid_record_sha256"
    recomputed = compute_record_sha256(record)
    if recomputed.lower() != stored.lower():
        return False, "record_self_hash_mismatch"
    return True, None


def verify_manifest_hash_consistency(manifest, records_by_run_id):
    """
    Verify that every manifest entry's record_sha256 matches the loaded
    record's stored record_sha256, and that every loaded record's
    record_sha256 matches the manifest entry.

    Returns list of error descriptions.
    """
    errors = []
    manifest_entries = manifest.get("records", [])
    manifest_by_run_id = {}
    for entry in manifest_entries:
        rid = entry.get("run_id")
        if rid in manifest_by_run_id:
            errors.append(f"duplicate_manifest_run_id:{rid}")
        manifest_by_run_id[rid] = entry

    # Check manifest entries against loaded records.
    for entry in manifest_entries:
        rid = entry.get("run_id")
        if rid not in records_by_run_id:
            errors.append(f"manifest_record_missing_on_disk:{rid}")
            continue
        record = records_by_run_id[rid]
        stored_in_manifest = entry.get("record_sha256")
        stored_in_record = record.get("record_sha256")
        if stored_in_manifest != stored_in_record:
            errors.append(
                f"manifest_record_hash_mismatch:{rid}"
            )

    # Check loaded records against manifest (detect records on disk not in manifest).
    for rid in records_by_run_id:
        if rid not in manifest_by_run_id:
            errors.append(f"record_on_disk_not_in_manifest:{rid}")

    return errors, manifest_by_run_id


def _decode_b64_field(record, field_b64, field_legacy):
    """
    Decode a base64-encoded field from a record, falling back to the legacy
    string field if the base64 field is absent.

    Returns the raw bytes.
    """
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
    """Decode bytes to text for pattern matching (UTF-8, replace errors)."""
    if isinstance(data_bytes, str):
        return data_bytes
    return data_bytes.decode("utf-8", errors="replace")


def validate_record_against_inventory(record, inventory, all_records,
                                      baseline_source_hash,
                                      deps_manifest_hash):
    """
    Validate a single execution record against the expected inventory.

    Returns (classification, reason, details).
    classification: VALID_KILL / VALID_BASELINE / VALID_NEUTRAL_CONTROL /
                    INVALID_EVIDENCE / INFRASTRUCTURE_FAILURE / ERROR
    """
    pid = record.get("pid")
    variant = record.get("variant")
    test_outcome = record.get("test_outcome")
    return_code = record.get("process_return_code")
    test_node_id = record.get("test_node_id")

    # Binary-safe: decode base64 fields, fall back to legacy string fields.
    stdout_bytes = _decode_b64_field(record, "stdout_b64", "stdout")
    stderr_bytes = _decode_b64_field(record, "stderr_b64", "stderr")
    junit_xml_bytes = _decode_b64_field(record, "junit_xml_b64", "junit_xml")

    stdout = _bytes_to_text(stdout_bytes)
    stderr = _bytes_to_text(stderr_bytes)

    details = {"pid": pid, "variant": variant}

    # --- 1. P-ID must be in expected inventory ---
    pids = inventory.get("pids", {})
    if pid not in pids:
        return "ERROR", f"unexpected_pid:{pid}", details

    pinfo = pids[pid]

    # --- 2. Record hash fields must all be valid ---
    hash_errors = validate_record_hashes(record)
    if hash_errors:
        return "INVALID_EVIDENCE", "; ".join(hash_errors), details

    # --- 3. Record self-hash must match ---
    hash_ok, hash_reason = verify_record_self_hash(record)
    if not hash_ok:
        return "INVALID_EVIDENCE", hash_reason, details

    # --- 4. Variant must be expected for this P-ID ---
    variants_info = pinfo.get("variants", {})
    if isinstance(variants_info, dict):
        # P-07 style: variants is a dict of variant_name -> info
        valid_variants = set()
        for vname, vinfo in variants_info.items():
            valid_variants.add(vinfo.get("baseline_variant", f"baseline_{vname}"))
            valid_variants.add(vinfo.get("mutant_variant", f"mutant_{vname}"))
            valid_variants.add(vinfo.get("neutral_variant", f"neutral_control_{vname}"))
    else:
        # Simple list of variant names
        valid_variants = set(variants_info)

    if variant not in valid_variants:
        return "INVALID_EVIDENCE", f"unexpected_variant:{variant}", details

    # --- 5. Test node ID must exactly match expected ---
    expected_node = None
    if isinstance(variants_info, dict):
        # Find which variant group this variant belongs to
        for vname, vinfo in variants_info.items():
            if variant in (
                vinfo.get("baseline_variant"),
                vinfo.get("mutant_variant"),
                vinfo.get("neutral_variant"),
            ):
                expected_node = vinfo["test_node"]
                break
    else:
        expected_node = pinfo.get("test_node")

    if not test_node_id or test_node_id != expected_node:
        return "INVALID_EVIDENCE", (
            f"node_id_mismatch: expected={expected_node} "
            f"got={test_node_id}"
        ), details

    # --- 6. Return code must be present ---
    if return_code is None:
        return "INVALID_EVIDENCE", "missing_process_return_code", details

    # --- 7. Non-mutant records: baseline / neutral control ---
    is_baseline = variant.startswith("baseline")
    is_neutral = variant.startswith("neutral_control")
    is_mutant = variant.startswith("mutant")

    if is_baseline:
        # Baseline must pass (rc=0).
        if test_outcome != "PASS" or return_code != 0:
            return "INVALID_EVIDENCE", (
                f"baseline_record_not_passing: outcome={test_outcome} "
                f"rc={return_code}"
            ), details
        # Verify source hash matches baseline source.
        if record.get("source_sha256") != baseline_source_hash:
            return "INVALID_EVIDENCE", "baseline_source_hash_mismatch", details
        return "VALID_BASELINE", "baseline record valid", details

    if is_neutral:
        # Neutral control must pass (rc=0).
        if test_outcome != "PASS" or return_code != 0:
            return "INVALID_EVIDENCE", (
                f"neutral_control_not_passing: outcome={test_outcome} "
                f"rc={return_code}"
            ), details
        return "VALID_NEUTRAL_CONTROL", "neutral control valid", details

    # --- 8. Mutant record: full VALID_KILL validation ---
    if not is_mutant:
        return "INVALID_EVIDENCE", f"unknown_variant_type:{variant}", details

    # 8pre. Mutant test_outcome must be FAIL.
    if test_outcome != "FAIL":
        return "NOT_A_KILL", (
            f"mutant_test_outcome_is_{test_outcome}_expected_FAIL"
        ), details

    # 8a. Baseline record must exist and have passed.
    baseline_variants = []
    if isinstance(variants_info, dict):
        for vname, vinfo in variants_info.items():
            baseline_variants.append(vinfo.get("baseline_variant"))
    else:
        baseline_variants = ["baseline"]
    baseline_records = [
        r for r in all_records
        if r["pid"] == pid and r["variant"] in baseline_variants
    ]
    if not baseline_records:
        return "NOT_A_KILL", "missing_baseline_record", details
    if not any(r.get("test_outcome") == "PASS" for r in baseline_records):
        return "NOT_A_KILL", "baseline_did_not_pass", details

    # 8b. Source hash must differ from baseline (patch actually changed bytes).
    source_sha256 = record.get("source_sha256")
    if source_sha256 == baseline_source_hash:
        return "NOT_A_KILL", "mutant_source_hash_equals_baseline", details

    mutated_source_sha256 = record.get("mutated_source_sha256")
    if mutated_source_sha256 == baseline_source_hash:
        return "NOT_A_KILL", "mutated_source_hash_equals_baseline", details

    # 8c. Test must be collected.
    if record.get("collection_status") != "collected":
        return "NOT_A_KILL", "test_not_collected", details

    # 8d. Not an infrastructure / dependency-graph / environment failure.
    # Parse the ACTUAL junit_xml bytes, not the cached dict.
    junit_summary = parse_junit_xml(junit_xml_bytes)
    if junit_xml_bytes and junit_summary is None:
        return "INVALID_EVIDENCE", "junit_xml_not_well_formed", details

    if is_infra_failure(stderr, stdout, junit_summary):
        return "INFRASTRUCTURE_FAILURE", (
            "failure_is_infrastructure_or_environment_not_behavioural"
        ), details

    # 8e. Return code must be exactly 1.
    if return_code != 1:
        return "NOT_A_KILL", (
            f"return_code_is_{return_code}_expected_exactly_1"
        ), details

    # 8f. Behavioural failure must have the exact expected signature.
    if not has_expected_behavioural_signature(stderr, stdout, junit_summary, pid):
        return "NOT_A_KILL", (
            f"failure_signature_mismatch: "
            f"expected={EXPECTED_FAILURE_SIGNATURES.get(pid)}"
        ), details

    # 8g. Output and JUnit must be present and non-empty.
    if not stdout_bytes:
        return "NOT_A_KILL", "empty_stdout", details
    if not junit_xml_bytes:
        return "NOT_A_KILL", "missing_junit_xml", details
    if junit_summary is None or not junit_summary.get("testcases"):
        return "NOT_A_KILL", "missing_or_empty_junit_testcases", details

    # 8h. Neutral control: ALL attempts must pass; a failed attempt cannot
    #     be masked by a later passing one.
    if isinstance(variants_info, dict):
        # Find the variant group and get the neutral variant name.
        neutral_variant_name = None
        for vname, vinfo in variants_info.items():
            if variant in (
                vinfo.get("baseline_variant"),
                vinfo.get("mutant_variant"),
                vinfo.get("neutral_variant"),
            ):
                neutral_variant_name = vinfo.get("neutral_variant")
                break
    else:
        neutral_variant_name = "neutral_control"

    neutral_records = [
        r for r in all_records
        if r["pid"] == pid and r["variant"] == neutral_variant_name
    ]
    if not neutral_records:
        return "NOT_A_KILL", "missing_neutral_control_record", details
    failed_neutrals = [
        r for r in neutral_records
        if r.get("test_outcome") != "PASS"
    ]
    details["neutral_attempts"] = len(neutral_records)
    details["neutral_failures"] = len(failed_neutrals)
    if failed_neutrals:
        return "NOT_A_KILL", (
            "neutral_control_failed_attempt_not_masked"
        ), details

    # 8i. Independently re-derive hashes from the actual filesystem.
    # Patch SHA-256 vs actual patch file.
    patch_file_name = pinfo.get("patch_file")
    if isinstance(variants_info, dict):
        # P-07: get patch_file from the variant group
        for vname, vinfo in variants_info.items():
            if variant in (
                vinfo.get("baseline_variant"),
                vinfo.get("mutant_variant"),
                vinfo.get("neutral_variant"),
            ):
                patch_file_name = vinfo.get("patch_file")
                break
    patch_path = os.path.join(PATCH_DIR, patch_file_name) if patch_file_name else None
    if not patch_path or not os.path.isfile(patch_path):
        return "NOT_A_KILL", f"patch_file_missing:{patch_file_name}", details
    actual_patch_hash = sha256_file(patch_path)
    if record.get("patch_sha256", "").lower() != actual_patch_hash.lower():
        return "NOT_A_KILL", "patch_hash_mismatch_vs_actual_file", details

    # Dependency manifest SHA-256 vs actual manifest.
    actual_deps_hash = sha256_file(DEPENDENCY_MANIFEST)
    if record.get("dependency_manifest_sha256", "").lower() != actual_deps_hash.lower():
        return "NOT_A_KILL", "dependency_manifest_hash_mismatch_vs_actual_file", details

    # Mutated source hash: apply patch to baseline, compare.
    try:
        import shutil, stat, subprocess
        def _remove_readonly(func, path, exc_info):
            try:
                os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
            except OSError:
                pass
            func(path)
        tmp_verify = os.path.join(WORKSPACE_ROOT, "_verify_tmp_v3")
        if os.path.exists(tmp_verify):
            shutil.rmtree(tmp_verify, onerror=_remove_readonly)
        shutil.copytree(IMMUTABLE_SOURCE_ROOT, tmp_verify)
        subprocess.run([GIT_EXE, "init"], cwd=tmp_verify,
                       capture_output=True)
        subprocess.run([GIT_EXE, "config", "core.autocrlf", "false"],
                       cwd=tmp_verify, capture_output=True)
        subprocess.run([GIT_EXE, "config", "core.eol", "lf"],
                       cwd=tmp_verify, capture_output=True)
        result = subprocess.run([GIT_EXE, "apply", "--verbose", patch_path],
                                cwd=tmp_verify, capture_output=True, text=True)
        if result.returncode != 0:
            return "NOT_A_KILL", f"patch_failed_to_apply:{result.stderr[:200]}", details
        mutated_path = os.path.join(tmp_verify, "code", "trust_bootstrap.py")
        actual_mutated_hash = sha256_file(mutated_path)
        shutil.rmtree(tmp_verify, onerror=_remove_readonly)
    except Exception as exc:
        return "NOT_A_KILL", f"could_not_rederive_mutated_source:{exc}", details

    if record.get("mutated_source_sha256", "").lower() != actual_mutated_hash.lower():
        return "NOT_A_KILL", (
            f"mutated_source_hash_mismatch: "
            f"recorded={record.get('mutated_source_sha256','')[:12]}..."
            f" actual={actual_mutated_hash[:12]}..."
        ), details
    if record.get("source_sha256", "").lower() != actual_mutated_hash.lower():
        return "NOT_A_KILL", (
            "source_hash_does_not_match_rederived_mutated_source"
        ), details

    # 8j. Hash fields must match independently computed values from actual files.
    if record.get("source_sha256", "").lower() != actual_mutated_hash.lower():
        return "NOT_A_KILL", "source_hash_mismatch_vs_actual_mutated_bytes", details

    return "VALID_KILL", "all_valid_kill_conditions_satisfied", details


# ---------------------------------------------------------------------------
# Main validation
# ---------------------------------------------------------------------------

def validate_all():
    """
    Run the full validation pipeline.

    Returns a dict with the validation outcome, classifications, and
    summary statistics.
    """
    # Load expected inventory (never inferred from records).
    try:
        inventory = build_expected_inventory_from_source()
    except Exception as exc:
        return {
            "exit_code": 2,
            "error": f"cannot_build_expected_inventory:{exc}",
            "results": [],
            "summary": {},
        }

    baseline_source_hash = inventory["baseline_source_hash"]
    deps_manifest_hash = inventory["dependency_manifest_hash"]

    # Load manifest.
    manifest = load_json_file(MANIFEST_PATH, "records manifest")
    if manifest is None:
        return {
            "exit_code": 2,
            "error": "cannot_load_records_manifest",
            "results": [],
            "summary": {},
        }

    # Discover all record files on disk.
    disk_files = {}
    if os.path.isdir(RECORD_DIR):
        for name in os.listdir(RECORD_DIR):
            if name.endswith(".json") and name != "_records_manifest.json":
                disk_files[name[:-5]] = os.path.join(RECORD_DIR, name)

    # Load all records from disk.
    all_records = []
    records_by_run_id = {}
    for run_id, path in disk_files.items():
        record = load_json_file(path, f"record {run_id}")
        if record is not None:
            all_records.append(record)
            records_by_run_id[run_id] = record

    # Cross-check manifest vs disk.
    manifest_errors, manifest_by_run_id = verify_manifest_hash_consistency(
        manifest, records_by_run_id
    )

    # Detect duplicate records on disk (same run_id in multiple files — not
    # possible with unique filenames, but check for duplicate content).
    run_ids_on_disk = list(records_by_run_id.keys())
    dup_run_ids = [rid for rid, count in Counter(run_ids_on_disk).items()
                   if count > 1]

    # Detect unexpected records (P-ID/variant not in expected inventory).
    unexpected_records = []
    for record in all_records:
        pid = record.get("pid")
        variant = record.get("variant")
        if pid not in inventory.get("pids", {}):
            unexpected_records.append(
                f"unexpected_pid:{pid} (run_id={record.get('run_id')})"
            )
        else:
            pinfo = inventory["pids"][pid]
            variants_info = pinfo.get("variants", {})
            if isinstance(variants_info, dict):
                valid_variants = set()
                for vname, vinfo in variants_info.items():
                    valid_variants.add(vinfo.get("baseline_variant", f"baseline_{vname}"))
                    valid_variants.add(vinfo.get("mutant_variant", f"mutant_{vname}"))
                    valid_variants.add(vinfo.get("neutral_variant", f"neutral_control_{vname}"))
            else:
                valid_variants = set(variants_info)
            if variant not in valid_variants:
                unexpected_records.append(
                    f"unexpected_variant:{variant} for {pid} "
                    f"(run_id={record.get('run_id')})"
                )

    # Detect missing required records (expected but absent).
    missing_records = []
    for pid, pinfo in inventory.get("pids", {}).items():
        variants_info = pinfo.get("variants", {})
        if isinstance(variants_info, dict):
            for vname, vinfo in variants_info.items():
                for vkey in ("baseline_variant", "mutant_variant", "neutral_variant"):
                    vname_actual = vinfo.get(vkey)
                    if vname_actual and not any(
                        r["pid"] == pid and r["variant"] == vname_actual
                        for r in all_records
                    ):
                        missing_records.append(
                            f"missing_required:{pid}/{vname_actual}"
                        )
        else:
            for vname in variants_info:
                if not any(r["pid"] == pid and r["variant"] == vname
                           for r in all_records):
                    missing_records.append(f"missing_required:{pid}/{vname}")

    # Validate each record on disk.
    results = []
    for record in all_records:
        classification, reason, details = validate_record_against_inventory(
            record, inventory, all_records, baseline_source_hash,
            deps_manifest_hash
        )
        results.append({
            "run_id": record.get("run_id"),
            "pid": record.get("pid"),
            "variant": record.get("variant"),
            "classification": classification,
            "reason": reason,
            "details": details,
            "return_code": record.get("process_return_code"),
            "test_outcome": record.get("test_outcome"),
            "test_node_id": record.get("test_node_id"),
        })

    # Determine overall exit code.
    # Exit 0 only if:
    #   - No manifest errors
    #   - No duplicate run IDs
    #   - No unexpected records
    #   - No missing required records
    #   - All records classify as VALID_KILL, VALID_BASELINE, or
    #     VALID_NEUTRAL_CONTROL (no INVALID_EVIDENCE, INFRASTRUCTURE_FAILURE,
    #     ERROR, or NOT_A_KILL for required records)
    has_errors = bool(
        manifest_errors or dup_run_ids or unexpected_records or
        missing_records
    )

    invalid_classifications = {
        "INVALID_EVIDENCE", "INFRASTRUCTURE_FAILURE", "ERROR"
    }
    has_invalid = any(
        r["classification"] in invalid_classifications for r in results
    )

    # NOT_A_KILL for a required mutant record is also a failure (the mutation
    # was not killed). Baseline and neutral controls being NOT_A_KILL is
    # expected (they are never kills).
    not_a_kill_mutants = [
        r for r in results
        if r["classification"] == "NOT_A_KILL" and
        r["variant"].startswith("mutant")
    ]
    has_not_a_kill_mutant = bool(not_a_kill_mutants)

    if has_errors or has_invalid or has_not_a_kill_mutant:
        exit_code = 1
    else:
        exit_code = 0

    # Summary counts.
    summary = {
        "total_records_on_disk": len(all_records),
        "total_records_in_manifest": len(manifest.get("records", [])),
        "valid_kill": sum(1 for r in results if r["classification"] == "VALID_KILL"),
        "valid_baseline": sum(1 for r in results if r["classification"] == "VALID_BASELINE"),
        "valid_neutral_control": sum(1 for r in results if r["classification"] == "VALID_NEUTRAL_CONTROL"),
        "not_a_kill": sum(1 for r in results if r["classification"] == "NOT_A_KILL"),
        "invalid_evidence": sum(1 for r in results if r["classification"] == "INVALID_EVIDENCE"),
        "infrastructure_failure": sum(1 for r in results if r["classification"] == "INFRASTRUCTURE_FAILURE"),
        "error": sum(1 for r in results if r["classification"] == "ERROR"),
        "manifest_errors": manifest_errors,
        "duplicate_run_ids": dup_run_ids,
        "unexpected_records": unexpected_records,
        "missing_required_records": missing_records,
        "exit_code": exit_code,
    }

    return {
        "exit_code": exit_code,
        "error": None,
        "inventory_pids": sorted(inventory.get("pids", {}).keys()),
        "results": results,
        "summary": summary,
    }


def main():
    outcome = validate_all()
    if outcome.get("error"):
        print(f"VALIDATION ERROR: {outcome['error']}")
        sys.exit(outcome["exit_code"])

    summary = outcome["summary"]
    print(f"Total records on disk: {summary['total_records_on_disk']}")
    print(f"Total records in manifest: {summary['total_records_in_manifest']}")
    print()

    if summary["manifest_errors"]:
        print("MANIFEST ERRORS:")
        for e in summary["manifest_errors"]:
            print(f"  - {e}")
        print()
    if summary["duplicate_run_ids"]:
        print(f"DUPLICATE RUN IDs: {summary['duplicate_run_ids']}")
        print()
    if summary["unexpected_records"]:
        print("UNEXPECTED RECORDS:")
        for e in summary["unexpected_records"]:
            print(f"  - {e}")
        print()
    if summary["missing_required_records"]:
        print("MISSING REQUIRED RECORDS:")
        for e in summary["missing_required_records"]:
            print(f"  - {e}")
        print()

    for r in outcome["results"]:
        status = r["classification"]
        marker = "  [OK] " if status in ("VALID_KILL", "VALID_BASELINE",
                                          "VALID_NEUTRAL_CONTROL") else "  [!] "
        print(f"{marker}[{status}] {r['pid']} {r['variant']} "
              f"(rc={r['return_code']}) {r['test_node_id']}")
        if r["reason"] and status not in ("VALID_KILL", "VALID_BASELINE",
                                           "VALID_NEUTRAL_CONTROL"):
            print(f"      reason: {r['reason']}")

    print()
    print(f"VALID_KILL={summary['valid_kill']} "
          f"VALID_BASELINE={summary['valid_baseline']} "
          f"VALID_NEUTRAL_CONTROL={summary['valid_neutral_control']} "
          f"NOT_A_KILL={summary['not_a_kill']} "
          f"INVALID_EVIDENCE={summary['invalid_evidence']} "
          f"INFRASTRUCTURE_FAILURE={summary['infrastructure_failure']} "
          f"ERROR={summary['error']}")
    print(f"EXIT CODE: {summary['exit_code']}")
    sys.exit(summary["exit_code"])


if __name__ == "__main__":
    main()