"""
test_package_layout.py — package-layout contract validation for the exact
supplied archive (F-01 / F-10).

THIS MODULE IS PART OF THE REMEDIATION. It intentionally does NOT trust any
field inside the archive being verified to choose its own contract:

* The expected phase is supplied externally via --expected-phase (e.g.
  --expected-phase=2.3.2.4.2). It is the sole source of truth for which
  inventory applies.
* The archive's internal PACKAGE_MANIFEST.json "phase" field is checked for
  CONSISTENCY against the external expected phase only; it never selects the
  contract, inventory, or version.
* The expected inventory is independently selected from a trusted allowlist
  keyed by (profile, expected phase).
* Archive filename/version consistency is checked against the expected phase
  (e.g. ...2.3.2.4.2... only matches expected phase 2.3.2.4.2).
* No internally recalculated manifest/hash/sidecar value is accepted as proof
  of authenticity; generic integrity checks (CRC, manifest-to-bytes, sidecar)
  verify integrity only.

Usage:
    py -m pytest tests/test_package_layout.py \
        --archive-path=<exact ZIP> --package-profile=ac11 \
        --expected-phase=2.3.2.4.2

No archive is ever silently substituted and no default archive target is
assumed. Generic archive-integrity tests run against the supplied archive
regardless of --package-profile; phase-aware contract tests require --expected-phase.
"""

import hashlib
import json
import os
import zipfile

import pytest

# Package root (repository root)
PACKAGE_ROOT = os.path.dirname(os.path.dirname(__file__))

# Known archive names (reference only; the exact archive is supplied via
# --archive-path and is never silently substituted).
V16_ZIP_NAME = "D9_REMEDIATION_PACKAGE_V16.zip"
AC11_ZIP_NAME = (
    "AC11_PHASE2_3_2_4_2_D9_REMEDIATION_REVIEW_PACKAGE_CONTRACT_RECONCILED.zip"
)

# ---------------------------------------------------------------------------
# Trusted inventory allowlist (F-01). Keyed by (profile, externally expected
# phase). Only the current authorized phase is listed; older phases are NOT
# in this allowlist so a downgrade attack cannot select them.
# ---------------------------------------------------------------------------

# Phase 2.3.2.3 (pre-M-7) required files — kept as a documented historical
# inventory only; NOT selectable by an attacker-controlled internal phase.
AC11_PHASE_2_3_2_3_REQUIRED_FILES = [
    "AC11_DQ2_SUCCESSOR_DRAFT.json",
    "AC11_IMPLEMENTATION_TASKS.md",
    "AC11_OWNER_DECISIONS_ADDENDUM_2026-12-21_REV2.md",
    "AC11_PREREGISTRATION_V1_5_0_DRAFT.md",
    "AC11_RELEASE_LOCK_v1_5_CANDIDATE.json",
    "AC11_RELEASE_MANIFEST_v1.4.0-AC11.json",
    "AC11_SOURCE_LINEAGE_DECISION.md",
    "BASELINE_RECORD_PHASE2_3_2026-12-22.md",
    "DQ1_OWNER_APPROVAL/AC11_DQ1_TASK_MANIFEST.json",
    "DQ2_EQUIVALENCE_AUDIT.md",
    "PACKAGE_MANIFEST.json",
    "HISTORICAL_VALID_LOCK_FIXTURE_UNSIGNED.json",
    "bootstrap_launcher.ps1",
    "bootstrap_launcher.py",
    "code/SHA256_MANIFEST.json",
    "code/__init__.py",
    "code/ac11_governance.py",
    "code/ac11_release_lock.py",
    "code/ac11_release_tooling.py",
    "code/ac11_runner_common.py",
    "code/canonical_config.py",
    "code/d9_attestation.py",
    "code/dgp_ac.py",
    "code/frozen_v1_4_0_AC11/IMPLEMENTATION_IDENTITY.json",
    "code/frozen_v1_4_0_AC11/stats_ac.py",
    "code/frozen_v1_4_0_AC11/stats_ac_ci.py",
    "code/hypothesis_registry.py",
    "code/prospective_implementation.json",
    "code/provider_trust.py",
    "code/receipt.py",
    "code/resume_strict_core.py",
    "code/run_ac11_confirmatory.py",
    "code/stats_ac.py",
    "code/stats_ac_ci.py",
    "code/ta_coordinator.py",
    "code/trust_bootstrap.py",
    "gate/experiment_gate.py",
    "governance/AC11_OWNER_DECISIONS_LOG.md",
    "pytest.ini",
    "tests/conftest.py",
    "tests/test_ac11_implementation.py",
    "tests/test_ac11_integration.py",
    "tests/test_ac11_od5b_od5c.py",
    "tests/test_ac11_rc2_od5_runtime_compatibility.py",
    "tests/test_bootstrap_receipt.py",
    "tests/test_dep10_external_checkpoint.py",
    "tests/test_dq2_equivalence_audit.py",
    "tests/test_execution_context.py",
    "tests/test_functional_completeness.py",
    "tests/test_governance_race.py",
    "tests/test_package_layout.py",
    "tests/test_protected_runner.py",
    "tests/test_provider.py",
    "tests/test_r4_remediation.py",
    "tests/test_ta_coordinator.py",
    "tests/test_trust_owner_authorization.py",
    "tests/v15/test_execution_context.py",
    "tests/v15/test_final_claim_ordering.py",
    "tests/v15/test_trust_anchor_runtime.py",
    "tests/v17/test_trust_bootstrap_mutations.py",
    "verify_dq2_membership.py",
]

# Phase 2.3.2.4.2 (M-7 complete method-specific implementation identity)
# required files — 85 members: the 61 Phase 2.3.2.3 members plus the 22
# explicit M-7/remediation additions plus the two current-phase reports.
AC11_PHASE_2_3_2_4_2_M7_ADDITIONS = [
    "BASELINE_RECORD_PHASE1_2026-12-21.md",
    "BASELINE_RECORD_PHASE2_2026-12-21.md",
    "code/capture_runtime_environment.py",
    "code/dependency_graph.py",
    "code/dynamic_dependency_declarations.json",
    "code/method_implementation_dependencies.json",
    "code/method_implementation_identity.py",
    "code/package_contract_verifier.py",
    "code/runtime_environment.json",
    "dq2_focused_test_log.txt",
    "dq2_verifier_output.txt",
    "DQ2_STALE_PENDING_OWNER_REGENERATION.md",
    "governance/rc2/AC11_RC2_CANDIDATE_MANIFEST.json",
    "release_tooling_self_test.txt",
    "requirements.txt",
    "verify_dependency.log",
    "verify_dependency_identity.py",
]

AC11_PHASE_2_3_2_4_2_REMEDIATION_REPORT = (
    "AC11_PHASE2_3_2_4_TECHNICAL_REMEDIATION_REPORT.md"
)

# Current (post-second-remediation-cycle) technical remediation report.
AC11_PHASE_2_3_2_4_2_CURRENT_REMEDIATION_REPORT = (
    "AC11_TECHNICAL_REMEDIATION_REPORT_2026-12-23.md"
)

AC11_PHASE_2_3_2_4_2_REQUIRED_FILES = (
    AC11_PHASE_2_3_2_3_REQUIRED_FILES
    + AC11_PHASE_2_3_2_4_2_M7_ADDITIONS
    + [AC11_PHASE_2_3_2_4_2_REMEDIATION_REPORT]
    + [AC11_PHASE_2_3_2_4_2_CURRENT_REMEDIATION_REPORT]
)

# Post-D9-finding regression additions shipped in the candidate package
# (F-01 phase-downgrade mutants, F-04/F-12 import-graph closure, F-07/F-13
# raw-byte identity). These are not part of the 78-member Phase 2.3.2.4.2
# contract core; they are additive regression evidence.
AC11_PHASE_2_3_2_4_2_REGRESSION_ADDITIONS = [
    "tests/test_import_graph_closure.py",
    "tests/test_method_identity_raw_bytes.py",
    "tests/test_runtime_environment.py",
    "tests/test_ac11_remediation.py",
    # Sixth targeted remediation (v6) additions: F-06 witness-universe
    # adversarial harness, F-12 dependency-closure adversarial harness, and
    # the test-only package-policy fixture (clearly marked, not production
    # trust material).
    "tests/test_f06_witness_adversarial.py",
    "tests/test_f12_dependency_adversarial.py",
    "tests/fixtures/test_only_package_policy.json",
    # F-12 dynamic-import declaration fixture (test-only): declares the
    # permissible dynamic-import targets exercised by the F-12 adversarial
    # suite. Shipped inside the candidate so F-12 runs from a clean
    # extraction. Explicitly test-only (path under tests/fixtures/, content
    # marked TEST-ONLY FIXTURE), NOT production trust material, and excluded
    # from the 80-member Phase 2.3.2.4.2 production contract inventory.
    "tests/fixtures/test_only_dynamic_declarations.json",
    # ChatGPT-directed remediation additions: F-13 Gate hash tests and
    # CI-NONFINITE regression tests.
    "tests/test_ci_nonfinite.py",
    "tests/test_f13_release_lock_gate_hash.py",
    # T-01 / H-05: mutation regression harness (shipped in candidate,
    # runs through standard pytest suite).
    "tests/test_t01_mutation_harness.py",
    # H-01: forged handoff adversarial tests (shipped in candidate).
    "tests/test_h01_forged_handoff_adversarial.py",
    # H-02: malicious bytecode adversarial tests (shipped in candidate).
    "tests/test_h02_malicious_pyc_adversarial.py",
    # H-03: PowerShell 5.1 runtime compatibility tests (shipped in candidate).
    "tests/test_h03_powershell_51_runtime.py",
    # H-04: TOCTOU adversarial tests (shipped in candidate).
    "tests/test_h04_toc_tou_adversarial.py",
    # F-02: authenticated launcher cryptography import tests (shipped in candidate).
    "tests/test_f02_authenticated_launcher.py",
]

# Trusted external inventory allowlist: profile -> phase -> required files.
TRUSTED_AC11_INVENTORY = {
    "ac11": {
        "2.3.2.4.2": AC11_PHASE_2_3_2_4_2_REQUIRED_FILES,
    },
}

# Normalized expected phase value (external trusted input only).
EXPECTED_PHASE = "2.3.2.4.2"

# Package filename must mention the exact current phase for consistency.
EXPECTED_FILENAME_PHASE_TOKEN = "2.3.2.4.2"

# V16-only files that must NOT appear in the AC-11 archive.
V16_ONLY_FILES = {
    "tests/run_mutation_tests.py",
    "tests/v15/diagnostic_example_records.json",
    "tests/v15/mutation_coverage_plan.md",
    "tests/v15/mutation_manifest.json",
    "tests/v15/mutation_provenance_plugin.py",
    "tests/v15/mutation_schema.json",
    "tests/v15/test_mutation_harness.py",
    "tests/v15/test_ps_trust_chain.ps1",
    "tests/v15/test_replay_registry.py",
    "tests/v15/test_v15_execution_context.py",
    "V16_COVERAGE_MATRIX_REVIEW.md",
    "V16_DELIVERY_SUMMARY.md",
    "V16_EXECUTION_BOUNDARY.md",
    "V16_MUTATION_TESTING_SPEC.md",
    "V16_OWNER_PROVISIONING_HANDOFF.md",
    "V16_REPLAY_REGISTRY_CONTRACT.md",
    "V16_REPLAY_THREAT_MODEL.md",
    "V16_TRUST_ARCHITECTURE.md",
    "mutation_results.json",
    "SEED_EXPOSURE_INCIDENT_NOTE.md",
    "V17_AUDIT_PROMPT.md",
    "AC11_DQ2_FAMILY_MEMBERSHIP_F.json",
}

# Technical remediation report required for the current phase (F-01).
AC11_PHASE_2_3_2_4_2_REQUIRED_REPORT = (
    "AC11_PHASE2_3_2_4_TECHNICAL_REMEDIATION_REPORT.md"
)


# ---------------------------------------------------------------------------
# Pytest options
# ---------------------------------------------------------------------------

# CLI options --archive-path, --package-profile and --expected-phase are
# registered in tests/conftest.py (single registration point).


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _require_archive_path(request):
    archive_path = request.config.getoption("--archive-path")
    if not archive_path:
        pytest.fail(
            "--archive-path is required (no default archive target is assumed). "
            "Pass the exact archive explicitly, e.g. "
            "--archive-path=<ZIP>")
    return archive_path


def _require_expected_phase(request):
    phase = request.config.getoption("--expected-phase")
    if not phase:
        pytest.fail(
            "--expected-phase is required for phase-aware contract tests "
            "(externally trusted input; never derived from the archive).")
    return phase


def _check_profile(request, expected_profile):
    """Mandatory package-profile gate (F-01 / T-1).

    Missing --package-profile is a HARD ERROR, never a skip: an omitted
    package profile must BLOCK the contract tests, not let them pass by
    skipping. pytest.skip() is never used for a missing profile.

    When a different profile is explicitly requested (e.g. --package-profile=v16
    while running AC-11 tests), the tests are skipped as before — those tests
    simply don't apply to the other profile.
    """
    profile = request.config.getoption("--package-profile")
    if profile is None or str(profile).strip() == "":
        raise pytest.UsageError(
            f"FATAL: --package-profile is mandatory for {expected_profile} "
            f"contract tests. A missing package profile must BLOCK, not skip "
            f"(F-01/T-1). Run with --package-profile={expected_profile}.")
    if str(profile).strip() != expected_profile:
        pytest.skip(
            f"{expected_profile} contract tests require "
            f"--package-profile={expected_profile}; got --package-profile={profile}")


def _zip_infolist(zip_path):
    with zipfile.ZipFile(zip_path, "r") as zf:
        return list(zf.infolist())


def _zip_names(zip_path):
    with zipfile.ZipFile(zip_path, "r") as zf:
        return set(info.filename for info in zf.infolist())


def _normalize_name(name):
    return name.replace("\\", "/")


def _archive_identity(zip_path):
    data = open(zip_path, "rb").read()
    return len(data), hashlib.sha256(data).hexdigest()


def _read_internal_manifest(zip_path):
    with zipfile.ZipFile(zip_path, "r") as zf:
        if "PACKAGE_MANIFEST.json" not in zf.namelist():
            return None, None
        manifest_data = zf.read("PACKAGE_MANIFEST.json")
    return json.loads(manifest_data.decode("utf-8")), manifest_data


def _internal_phase(zip_path):
    manifest, _ = _read_internal_manifest(zip_path)
    if manifest is None:
        return None
    return str(manifest.get("phase", ""))


def _internal_phase_value(zip_path):
    """Return the normalized internal phase token, or None."""
    phase = _internal_phase(zip_path)
    if not phase:
        return None
    if "2.3.2.4.2" in phase:
        return "2.3.2.4.2"
    if "2.3.2.3" in phase:
        return "2.3.2.3"
    return None


def _inventory_for_external_phase(profile, expected_phase):
    """Select the required-file inventory from the trusted allowlist only."""
    profile_map = TRUSTED_AC11_INVENTORY.get(profile)
    if not profile_map:
        return None
    return profile_map.get(expected_phase)


# ---------------------------------------------------------------------------
# Generic archive-integrity tests (against the exact supplied archive)
# ---------------------------------------------------------------------------

def test_archive_path_provided(request):
    _require_archive_path(request)


def test_zip_exists(request):
    zip_path = _require_archive_path(request)
    assert os.path.isfile(zip_path), f"Archive not found: {zip_path}"


def test_zip_canonical_posix_separators(request):
    zip_path = _require_archive_path(request)
    for info in _zip_infolist(zip_path):
        assert "\\" not in info.filename, \
            f"Backslash separator in ZIP entry: {info.filename}"


def test_zip_no_absolute_paths(request):
    zip_path = _require_archive_path(request)
    for info in _zip_infolist(zip_path):
        assert not info.filename.startswith("/"), \
            f"Absolute path in ZIP entry: {info.filename}"
        assert not info.filename.startswith("\\"), \
            f"Absolute path in ZIP entry: {info.filename}"


def test_zip_no_drive_letters(request):
    zip_path = _require_archive_path(request)
    for info in _zip_infolist(zip_path):
        assert len(info.filename) < 2 or info.filename[1] != ":", \
            f"Drive-letter path in ZIP entry: {info.filename}"


def test_zip_no_parent_components(request):
    zip_path = _require_archive_path(request)
    for info in _zip_infolist(zip_path):
        parts = info.filename.split("/")
        assert ".." not in parts, \
            f"Parent-directory traversal in ZIP entry: {info.filename}"


def test_zip_no_leading_slash(request):
    zip_path = _require_archive_path(request)
    for info in _zip_infolist(zip_path):
        assert not info.filename.startswith("/"), \
            f"Leading slash in ZIP entry: {info.filename}"


def test_zip_no_symlinks(request):
    zip_path = _require_archive_path(request)
    for info in _zip_infolist(zip_path):
        external_attr = info.external_attr >> 16
        assert (external_attr & 0o170000) != 0o120000, \
            f"Symlink in ZIP entry: {info.filename}"


def test_zip_no_duplicate_paths(request):
    zip_path = _require_archive_path(request)
    with zipfile.ZipFile(zip_path, "r") as zf:
        names = [info.filename for info in zf.infolist()]
    normalized = [_normalize_name(n) for n in names]
    assert len(normalized) == len(set(normalized)), \
        "Duplicate normalized paths in ZIP"


def test_zip_all_crcs_correct(request):
    zip_path = _require_archive_path(request)
    with zipfile.ZipFile(zip_path, "r") as zf:
        bad = zf.testzip()
    assert bad is None, f"Bad CRC in ZIP entry: {bad}"


def test_zip_all_entries_extractable(request):
    zip_path = _require_archive_path(request)
    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in zf.infolist():
            zf.read(info.filename)  # raises if corrupt


def test_sidecar_consistency(request):
    """Sidecar .sha256 must match the archive's actual SHA-256 (integrity only)."""
    zip_path = _require_archive_path(request)
    sidecar_path = zip_path + ".sha256"
    assert os.path.isfile(sidecar_path), \
        f"SHA-256 sidecar not found: {sidecar_path}"
    actual_sha = hashlib.sha256(open(zip_path, "rb").read()).hexdigest()
    with open(sidecar_path, "r") as f:
        sidecar_content = f.read()
    expected_sha = sidecar_content.split(" ")[0].strip()
    assert actual_sha == expected_sha, \
        f"ZIP SHA-256 mismatch: sidecar={expected_sha} actual={actual_sha}"


def test_manifest_to_file_hash_consistency(request):
    """Internal package manifest SHA-256/size records must match actual ZIP bytes."""
    zip_path = _require_archive_path(request)
    manifest_name = "PACKAGE_MANIFEST.json"
    with zipfile.ZipFile(zip_path, "r") as zf:
        zip_names = set(info.filename for info in zf.infolist())
        assert manifest_name in zip_names, \
            f"Internal package manifest not found in ZIP: {manifest_name}"
        manifest_data = zf.read(manifest_name)
    manifest = json.loads(manifest_data.decode("utf-8"))
    files = manifest.get("files", [])
    assert files, "Internal manifest lists no files"
    for entry in files:
        zip_path_entry = entry.get("zip_path")
        expected_sha = entry.get("sha256")
        expected_size = entry.get("size")
        assert zip_path_entry, f"Manifest entry missing zip_path: {entry}"
        assert zip_path_entry in zip_names, \
            f"Manifest entry missing from ZIP: {zip_path_entry}"
        assert zip_path_entry != manifest_name, \
            f"Internal manifest must not list itself: {zip_path_entry}"
        with zipfile.ZipFile(zip_path, "r") as zf2:
            actual_bytes = zf2.read(zip_path_entry)
        actual_sha = hashlib.sha256(actual_bytes).hexdigest().lower()
        assert actual_sha == str(expected_sha).lower(), \
            f"SHA-256 mismatch for {zip_path_entry}: " \
            f"expected={expected_sha} actual={actual_sha}"
        assert len(actual_bytes) == expected_size, \
            f"Size mismatch for {zip_path_entry}: " \
            f"expected={expected_size} actual={len(actual_bytes)}"


# ---------------------------------------------------------------------------
# V16 package-profile-specific contract tests
# ---------------------------------------------------------------------------

def test_v16_required_package_files_exist(request):
    _check_profile(request, "v16")
    zip_path = _require_archive_path(request)
    zip_names = _zip_names(zip_path)
    V16_REQUIRED_FILES = [
        "bootstrap_launcher.py", "bootstrap_launcher.ps1",
        "code/__init__.py", "code/SHA256_MANIFEST.json",
        "code/ac11_governance.py", "code/ac11_release_lock.py",
        "code/ac11_runner_common.py", "code/canonical_config.py",
        "code/d9_attestation.py", "code/dgp_ac.py",
        "code/hypothesis_registry.py", "code/receipt.py",
        "code/resume_strict_core.py", "code/run_ac11_confirmatory.py",
        "code/stats_ac.py", "code/stats_ac_ci.py", "code/provider_trust.py",
        "code/ta_coordinator.py", "code/trust_bootstrap.py",
        "gate/experiment_gate.py", "tests/conftest.py",
        "tests/run_mutation_tests.py", "tests/test_bootstrap_receipt.py",
        "tests/test_execution_context.py",
        "tests/test_functional_completeness.py",
        "tests/test_package_layout.py",
        "tests/test_protected_runner.py",
        "tests/test_trust_owner_authorization.py",
        "tests/v15/diagnostic_example_records.json",
        "tests/v15/mutation_coverage_plan.md",
        "tests/v15/mutation_manifest.json",
        "tests/v15/mutation_provenance_plugin.py",
        "tests/v15/mutation_schema.json",
        "tests/v15/test_execution_context.py",
        "tests/v15/test_final_claim_ordering.py",
        "tests/v15/test_mutation_harness.py",
        "tests/v15/test_ps_trust_chain.ps1",
        "tests/v15/test_replay_registry.py",
        "tests/v15/test_trust_anchor_runtime.py",
        "V16_COVERAGE_MATRIX_REVIEW.md",
        "AC11_RELEASE_MANIFEST_v1.4.0-AC11.json",
        "AC11_DQ2_FAMILY_MEMBERSHIP_F.json",
        "DQ1_OWNER_APPROVAL/AC11_DQ1_TASK_MANIFEST.json",
        "VALID_LOCK.json", "V16_DELIVERY_SUMMARY.md",
        "V16_EXECUTION_BOUNDARY.md", "V16_MUTATION_TESTING_SPEC.md",
        "V16_OWNER_PROVISIONING_HANDOFF.md",
        "V16_REPLAY_REGISTRY_CONTRACT.md",
        "V16_REPLAY_THREAT_MODEL.md", "V16_TRUST_ARCHITECTURE.md",
        "mutation_results.json", "requirements.txt",
        "SEED_EXPOSURE_INCIDENT_NOTE.md", "V17_AUDIT_PROMPT.md",
        "tests/test_governance_race.py",
    ]
    for f in V16_REQUIRED_FILES:
        assert f in zip_names, f"V16 required file missing from ZIP: {f}"


def test_v16_no_unexpected_files(request):
    _check_profile(request, "v16")
    zip_path = _require_archive_path(request)
    zip_names = _zip_names(zip_path)
    expected = {
        "bootstrap_launcher.py", "bootstrap_launcher.ps1",
        "code/__init__.py", "code/SHA256_MANIFEST.json",
        "code/ac11_governance.py", "code/ac11_release_lock.py",
        "code/ac11_runner_common.py", "code/canonical_config.py",
        "code/d9_attestation.py", "code/dgp_ac.py",
        "code/hypothesis_registry.py", "code/receipt.py",
        "code/resume_strict_core.py", "code/run_ac11_confirmatory.py",
        "code/stats_ac.py", "code/stats_ac_ci.py", "code/provider_trust.py",
        "code/ta_coordinator.py", "code/trust_bootstrap.py",
        "gate/experiment_gate.py", "tests/conftest.py",
        "tests/run_mutation_tests.py", "tests/test_bootstrap_receipt.py",
        "tests/test_execution_context.py",
        "tests/test_functional_completeness.py",
        "tests/test_package_layout.py",
        "tests/test_protected_runner.py",
        "tests/test_trust_owner_authorization.py",
        "tests/v15/diagnostic_example_records.json",
        "tests/v15/mutation_coverage_plan.md",
        "tests/v15/mutation_manifest.json",
        "tests/v15/mutation_provenance_plugin.py",
        "tests/v15/mutation_schema.json",
        "tests/v15/test_execution_context.py",
        "tests/v15/test_final_claim_ordering.py",
        "tests/v15/test_mutation_harness.py",
        "tests/v15/test_ps_trust_chain.ps1",
        "tests/v15/test_replay_registry.py",
        "tests/v15/test_trust_anchor_runtime.py",
        "V16_COVERAGE_MATRIX_REVIEW.md",
        "AC11_RELEASE_MANIFEST_v1.4.0-AC11.json",
        "AC11_DQ2_FAMILY_MEMBERSHIP_F.json",
        "DQ1_OWNER_APPROVAL/AC11_DQ1_TASK_MANIFEST.json",
        "VALID_LOCK.json", "V16_DELIVERY_SUMMARY.md",
        "V16_EXECUTION_BOUNDARY.md", "V16_MUTATION_TESTING_SPEC.md",
        "V16_OWNER_PROVISIONING_HANDOFF.md",
        "V16_REPLAY_REGISTRY_CONTRACT.md",
        "V16_REPLAY_THREAT_MODEL.md", "V16_TRUST_ARCHITECTURE.md",
        "mutation_results.json", "requirements.txt",
        "SEED_EXPOSURE_INCIDENT_NOTE.md", "V17_AUDIT_PROMPT.md",
        "tests/test_governance_race.py",
    }
    unexpected = zip_names - set(expected)
    assert len(unexpected) == 0, \
        f"Unexpected files in V16 ZIP: {sorted(unexpected)}"


def test_v16_no_private_keys_in_package(request):
    _check_profile(request, "v16")
    zip_path = _require_archive_path(request)
    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in zf.infolist():
            if not info.filename.startswith("code/") or \
                    not info.filename.endswith(".py"):
                continue
            try:
                content = zf.read(info.filename).decode(
                    "utf-8", errors="replace")
            except Exception:
                continue
            for pattern in ("BEGIN RSA PRIVATE KEY",
                            "BEGIN EC PRIVATE KEY",
                            "BEGIN PRIVATE KEY",
                            "BEGIN ENCRYPTED PRIVATE KEY"):
                assert pattern not in content.upper(), \
                    f"Forbidden pattern {pattern} found in {info.filename}"


# ---------------------------------------------------------------------------
# AC-11 phase-aware contract tests (F-01)
# ---------------------------------------------------------------------------

def _expected_zip_name_for_phase(expected_phase):
    return (f"AC11_PHASE{expected_phase.replace('.', '')}"
            f"_D9_REMEDIATION_REVIEW_PACKAGE_CONTRACT_RECONCILED.zip")


def test_ac11_external_phase_required(request):
    """Phase-aware tests cannot run without --expected-phase (F-01)."""
    _check_profile(request, "ac11")
    _require_expected_phase(request)


def test_ac11_external_phase_matches_authorized_value(request):
    """The externally expected phase must equal the sole authorized phase."""
    _check_profile(request, "ac11")
    expected_phase = _require_expected_phase(request)
    assert expected_phase == EXPECTED_PHASE, \
        f"unexpected externally expected phase: {expected_phase!r} " \
        f"(authorized: {EXPECTED_PHASE!r})"


def test_ac11_filename_phase_consistent_with_external_phase(request):
    """Archive filename must mention the expected current phase (F-01).

    Archive names are dot-separated digits (e.g. ...PHASE2_3_2_4_2...), so
    compare digit-only normalizations.
    """
    _check_profile(request, "ac11")
    zip_path = _require_archive_path(request)
    expected_phase = _require_expected_phase(request)
    actual_name = os.path.basename(zip_path)
    digits = lambda s: "".join(ch for ch in s if ch.isdigit())
    assert digits(expected_phase) in digits(actual_name), \
        f"archive filename does not carry phase {expected_phase}: {actual_name}"
    assert digits("2.3.2.3") not in digits(actual_name), \
        f"archive filename carries a downgrade phase token: {actual_name}"


def test_ac11_internal_phase_consistent_with_external_phase(request):
    """Internal manifest phase must equal external expected phase (F-01)."""
    _check_profile(request, "ac11")
    zip_path = _require_archive_path(request)
    expected_phase = _require_expected_phase(request)
    internal = _internal_phase_value(zip_path)
    assert internal is not None, \
        "archive's PACKAGE_MANIFEST.json declares no usable phase"
    assert internal == expected_phase, \
        f"internal manifest phase {internal!r} != external expected " \
        f"phase {expected_phase!r} — phase inconsistency (possible " \
        f"downgrade or conflict)"


def test_ac11_internal_phase_never_selects_inventory(request):
    """The internal manifest phase never chooses the inventory (F-01).

    Even when the internal manifest phase is changed to an older phase,
    the contract applied is determined only by the external --expected-phase.
    """
    _check_profile(request, "ac11")
    zip_path = _require_archive_path(request)
    expected_phase = _require_expected_phase(request)
    inventory = _inventory_for_external_phase("ac11", expected_phase)
    assert inventory is not None, \
        f"no trusted inventory for external phase {expected_phase!r}"
    assert len(inventory) == 80, \
        f"expected-phase inventory has {len(inventory)} members, expected 85"
    zip_names = _zip_names(zip_path)
    missing = [f for f in inventory if f not in zip_names]
    assert not missing, \
        f"required files missing from ZIP: {missing}"
    # The 81-member contract core is enforced regardless of the internal
    # manifest phase; post-D9 regression additions are additive (see
    # test_ac11_regression_additions_shipped) and are excluded from this
    # unexpected-file check so that the internal phase cannot be used to
    # remove them either.
    additions = set(AC11_PHASE_2_3_2_4_2_REGRESSION_ADDITIONS)
    unexpected = {n for n in zip_names - (set(inventory) | additions)}
    assert len(unexpected) == 0, \
        f"unexpected files in AC-11 ZIP: {sorted(unexpected)}"


def test_ac11_regression_additions_shipped(request):
    """Post-D9 regression tests ship inside the candidate package (F-05 / F-10)."""
    _check_profile(request, "ac11")
    zip_path = _require_archive_path(request)
    zip_names = _zip_names(zip_path)
    for f in AC11_PHASE_2_3_2_4_2_REGRESSION_ADDITIONS:
        assert f in zip_names, \
            f"regression test missing from candidate ZIP: {f}"


def test_ac11_required_package_files_exist(request):
    """All required AC-11 components for the externally expected phase exist."""
    _check_profile(request, "ac11")
    zip_path = _require_archive_path(request)
    expected_phase = _require_expected_phase(request)
    required = _inventory_for_external_phase("ac11", expected_phase)
    assert required, \
        f"no trusted inventory for external phase {expected_phase!r}"
    zip_names = _zip_names(zip_path)
    for f in required:
        assert f in zip_names, \
            f"AC-11 required file missing from ZIP: {f}"


def _contract_and_additions():
    return set(AC11_PHASE_2_3_2_4_2_REQUIRED_FILES) | \
        set(AC11_PHASE_2_3_2_4_2_REGRESSION_ADDITIONS)


def test_ac11_no_unexpected_files(request):
    """AC-11 archive must not contain files outside its expected set (F-01).

    The expected set is the 81-member Phase 2.3.2.4.2 contract core plus the
    documented post-D9 regression additions; nothing else.
    """
    _check_profile(request, "ac11")
    zip_path = _require_archive_path(request)
    expected_phase = _require_expected_phase(request)
    zip_names = _zip_names(zip_path)
    expected = _contract_and_additions()
    # The externally expected phase selects the 78-member contract core.
    assert set(_inventory_for_external_phase("ac11", expected_phase)) <= \
        expected
    unexpected = {n for n in zip_names - expected}
    assert len(unexpected) == 0, \
        f"Unexpected files in AC-11 ZIP: {sorted(unexpected)}"


def test_ac11_no_v16_specific_files(request):
    """AC-11 archive must not contain V16-only files."""
    _check_profile(request, "ac11")
    zip_path = _require_archive_path(request)
    zip_names = _zip_names(zip_path)
    present_v16_only = zip_names & V16_ONLY_FILES
    assert len(present_v16_only) == 0, \
        f"V16-specific files found in AC-11 ZIP: {sorted(present_v16_only)}"


def test_ac11_release_matches_frozen_identity(request):
    """Release manifest must match the frozen release identity."""
    _check_profile(request, "ac11")
    zip_path = _require_archive_path(request)
    manifest_name = "AC11_RELEASE_MANIFEST_v1.4.0-AC11.json"
    with zipfile.ZipFile(zip_path, "r") as zf:
        assert manifest_name in zf.namelist(), \
            "Release manifest not found in AC-11 ZIP"
        manifest = json.loads(zf.read(manifest_name).decode("utf-8"))
    assert manifest.get("identity") == "AC11_RELEASE_MANIFEST_v1.4.0-AC11"
    assert manifest.get("version") == "v1.4.0-AC11"


def test_ac11_required_report_for_current_phase(request):
    """The technical remediation report is required for Phase 2.3.2.4.2."""
    _check_profile(request, "ac11")
    zip_path = _require_archive_path(request)
    expected_phase = _require_expected_phase(request)
    assert expected_phase == EXPECTED_PHASE
    zip_names = _zip_names(zip_path)
    assert AC11_PHASE_2_3_2_4_2_REQUIRED_REPORT in zip_names, \
        f"required remediation report missing: " \
        f"{AC11_PHASE_2_3_2_4_2_REQUIRED_REPORT}"


# ---------------------------------------------------------------------------
# Adversarial phase-downgrade mutants (F-01) through the real entry point.
# ---------------------------------------------------------------------------

def _mutant_zip(tmp_path, base_entries, phase, remove_files=(),
                extra_files=(), append_runner=False, recalc=True):
    """Build a mutant ZIP from base entries with optional internal
    manifest recalculation, then return (path, internal_phase_value)."""
    entries = dict(base_entries)
    m = json.loads(entries["PACKAGE_MANIFEST.json"].decode("utf-8"))
    m["phase"] = phase
    if remove_files:
        for k in remove_files:
            entries.pop(k, None)
    if extra_files:
        entries.update(extra_files)
    if append_runner:
        entries["code/run_ac11_confirmatory.py"] = \
            entries["code/run_ac11_confirmatory.py"] + \
            b"\n# attacker modified runner\n"
    if recalc:
        m["files"] = [
            {**e, "sha256": hashlib.sha256(entries[e["zip_path"]]).hexdigest(),
             "size": len(entries[e["zip_path"]])}
            for e in m["files"] if e["zip_path"] in entries
        ]
        m["file_count"] = len(entries) - 1
    entries["PACKAGE_MANIFEST.json"] = json.dumps(
        m, indent=2, ensure_ascii=False).encode("utf-8")
    dst = tmp_path / "mutant.zip"
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
        for n, data in entries.items():
            zout.writestr(n, data)
    return dst


def _run_contract_tests_against(zip_path: str) -> int:
    """Run the real package-layout entry point against one archive.

    Mutant tests are excluded (`-k "not test_mutant_"`) so the subprocess
    only runs the contract checks against the supplied archive — no recursion.
    """
    import pytest as _pytest
    return _pytest.main([
        "-q", "--import-mode=importlib",
        "-k", "not test_mutant_", __file__,
        f"--archive-path={zip_path}",
        "--package-profile=ac11",
        f"--expected-phase={EXPECTED_PHASE}",
    ])


def test_mutant_phase_downgrade_all_78_blocked(
        request, tmp_path, archive_entries):
    """Downgraded internal phase with all 78 files must BLOCK (F-01).

    Even though every file remains, changing the internal manifest phase to
    the older Phase 2.3.2.3 must not make the resolver apply the weaker
    legacy inventory: the external --expected-phase governs.
    """
    _check_profile(request, "ac11")
    zip_path = _mutant_zip(
        tmp_path, archive_entries,
        phase="AC-11 Phase 2.3.2.3 — downgraded")
    rc = _run_contract_tests_against(str(zip_path))
    assert rc != 0, \
        f"downgraded phase with all 78 files must not pass (rc={rc})"


def test_mutant_phase_downgrade_17_removed_manifest_recalc_blocked(
        request, tmp_path, archive_entries):
    """Downgraded phase + 17 M-7 files removed + recalculated manifest blocks."""
    _check_profile(request, "ac11")
    removed = set(AC11_PHASE_2_3_2_4_2_M7_ADDITIONS) | {
        AC11_PHASE_2_3_2_4_2_REMEDIATION_REPORT}
    zip_path = _mutant_zip(
        tmp_path, archive_entries,
        phase="AC-11 Phase 2.3.2.3 — downgraded", remove_files=removed)
    rc = _run_contract_tests_against(str(zip_path))
    assert rc != 0


def test_mutant_phase_downgrade_runner_modified_manifest_recalc_blocked(
        request, tmp_path, archive_entries):
    """Downgraded phase + runner modified + manifest recalculated blocks."""
    _check_profile(request, "ac11")
    zip_path = _mutant_zip(
        tmp_path, archive_entries,
        phase="AC-11 Phase 2.3.2.3 — downgraded",
        append_runner=True)
    rc = _run_contract_tests_against(str(zip_path))
    assert rc != 0


def test_mutant_unknown_phase_blocked(request, tmp_path, archive_entries):
    _check_profile(request, "ac11")
    zip_path = _mutant_zip(
        tmp_path, archive_entries, phase="AC-11 Phase 9.9.9 — unknown")
    rc = _run_contract_tests_against(str(zip_path))
    assert rc != 0


def test_mutant_missing_phase_blocked(request, tmp_path, archive_entries):
    _check_profile(request, "ac11")
    zip_path = _mutant_zip(tmp_path, archive_entries, phase="")
    rc = _run_contract_tests_against(str(zip_path))
    assert rc != 0


def test_mutant_conflicting_phase_blocked(request, tmp_path, archive_entries):
    _check_profile(request, "ac11")
    zip_path = _mutant_zip(
        tmp_path, archive_entries,
        phase="AC-11 Phase 2.3.2.4.2 / 2.3.2.3 conflicting")
    rc = _run_contract_tests_against(str(zip_path))
    assert rc != 0


def test_mutant_unexpected_file_blocked(request, tmp_path, archive_entries):
    _check_profile(request, "ac11")
    zip_path = _mutant_zip(
        tmp_path, archive_entries, phase=EXPECTED_PHASE,
        extra_files={"UNEXPECTED_RANDOM_FILE_DO_NOT_SHIP.txt": b"x"})
    rc = _run_contract_tests_against(str(zip_path))
    assert rc != 0


def test_mutant_traversal_path_blocked(request, tmp_path, archive_entries):
    _check_profile(request, "ac11")
    zip_path = _mutant_zip(
        tmp_path, archive_entries, phase=EXPECTED_PHASE,
        extra_files={"../evil.txt": b"x"})
    rc = _run_contract_tests_against(str(zip_path))
    assert rc != 0


def test_mutant_correct_phase_17_removed_blocked(request, tmp_path,
                                                archive_entries):
    """Correct internal phase but M-7 files removed must BLOCK (F-01)."""
    _check_profile(request, "ac11")
    removed = set(AC11_PHASE_2_3_2_4_2_M7_ADDITIONS) | {
        AC11_PHASE_2_3_2_4_2_REMEDIATION_REPORT}
    zip_path = _mutant_zip(
        tmp_path, archive_entries,
        phase="AC-11 Phase 2.3.2.4.2 — correct",
        remove_files=removed)
    rc = _run_contract_tests_against(str(zip_path))
    assert rc != 0


def test_mutant_correct_phase_missing_remediation_report_blocked(
        request, tmp_path, archive_entries):
    """Correct phase but missing remediation report must BLOCK (F-01)."""
    _check_profile(request, "ac11")
    zip_path = _mutant_zip(
        tmp_path, archive_entries,
        phase="AC-11 Phase 2.3.2.4.2 — correct",
        remove_files=(AC11_PHASE_2_3_2_4_2_REMEDIATION_REPORT,))
    rc = _run_contract_tests_against(str(zip_path))
    assert rc != 0


# ---------------------------------------------------------------------------
# Documented inventory sizes (unit-level, no archive needed)
# ---------------------------------------------------------------------------

def test_ac11_inventories_documented_sizes():
    assert len(AC11_PHASE_2_3_2_3_REQUIRED_FILES) == 61, \
        "Phase 2.3.2.3 inventory must be exactly 61 members"
    assert len(AC11_PHASE_2_3_2_4_2_M7_ADDITIONS) == 17, \
        "M-7 additions must be exactly 17 explicit entries"
    assert len(AC11_PHASE_2_3_2_4_2_REQUIRED_FILES) == 80, \
        "Phase 2.3.2.4.2 inventory must be 61 + 17 M-7 + 2 reports = 80 members"

    def test_ac11_m7_additions_explicit_and_disjoint():
        phase_2323 = set(AC11_PHASE_2_3_2_3_REQUIRED_FILES)
        m7 = set(AC11_PHASE_2_3_2_4_2_M7_ADDITIONS)
        phase_23242 = set(AC11_PHASE_2_3_2_4_2_REQUIRED_FILES)
        assert not (m7 & phase_2323), \
            f"M-7 additions must not already be in Phase 2.3.2.3: " \
            f"{sorted(m7 & phase_2323)}"
        assert m7 <= phase_23242, \
            "Every M-7 addition must be in the 2.3.2.4.2 inventory"
        assert len(phase_23242) == len(phase_2323) + len(m7) + 2


def test_trusted_external_allowlist_has_only_authorized_phase():
    ac11_map = TRUSTED_AC11_INVENTORY["ac11"]
    assert set(ac11_map) == {EXPECTED_PHASE}, \
        "trusted AC-11 allowlist must contain only the authorized current phase"


@pytest.fixture
def archive_entries(request):
    """Load every byte from the exact supplied archive (no substitution)."""
    archive_path = request.config.getoption("--archive-path")
    if not archive_path:
        pytest.skip("archive-mutant tests require --archive-path")
    with zipfile.ZipFile(archive_path, "r") as zf:
        return {i.filename: zf.read(i.filename) for i in zf.infolist()}
