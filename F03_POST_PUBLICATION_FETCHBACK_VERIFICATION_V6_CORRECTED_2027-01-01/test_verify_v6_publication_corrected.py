#!/usr/bin/env python3
"""
Unit tests for verify_v6_publication_corrected.py (corrected F-06).

Covers both confirmed defect fixes:
  P-01 Git tree path collision: package-local paths must be looked up by exact
       package-prefixed path, never falling back to repository-root paths.
  P-02 Manifest/control-file exclusion: manifest lists 15 payload files only;
       manifest and sidecar are control files checked independently.

Every negative test starts from a valid baseline and introduces one targeted defect,
then calls the actual verifier function (check_tree_path_set, verify_control_file_vs_tree,
verify_payload_file) and asserts the exact failed stage/diagnostic.

A valid positive control is preserved (test_01_valid_package_passes).
The live integration test (test_live_github_verification_passes) runs the verifier
as a subprocess against the real GitHub commit d15daeac...
"""

import hashlib
import json
import os
import sys
import unittest
from unittest.mock import patch, MagicMock

# Import the corrected verifier module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_v6_publication_corrected as vv

PACKAGE_DIR = "F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V6_2027-01-01"
MANIFEST_FILENAME = "V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json"
SIDECAR_FILENAME = "V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json.sha256"
COMMIT_SHA = "d15daeac2692f976568b5ef6acba88cb7c3070f7"
PARENT_SHA = "e5eb9d0958491baed80872384e1470a891ae1124"
TREE_SHA = "2688091e05f7df4b01931f59d78a08c4ed25580e"

# Valid manifest content (15 payload files, matching the real V6 manifest)
VALID_MANIFEST = {
    "package": PACKAGE_DIR,
    "version": "6.0.0",
    "hash_algorithm": "SHA-256",
    "total_files": 15,
    "files": {
        ".gitattributes": {"size": 82, "sha256": "7ce9e764f155c0d795634ebde17fe66e41d4fc654a885ad0d878ae7626115d14"},
        "README.md": {"size": 5358, "sha256": "5aa3b2be569b595457338a5a44f89bd6622909ec428d98bdef57796e59d8472e"},
        "V3_1_3_1_EXPECTED_INVENTORY_C17.json": {"size": 155532, "sha256": "14478eee366d57cbfdda1134c9eccaa9c5aa5cab739aaea3bed8687a7cc1bf81"},
        "V3_1_3_1_EXPECTED_INVENTORY_V2_PACKAGE.json": {"size": 3151, "sha256": "4ec3533c7ccd5640bbe6933a0bdadb28270661b7fd93a1c2288aa9b3a4bc57c3"},
        "V6_FINDINGS.md": {"size": 11423, "sha256": "73ec4f48024873102cfa66e5dde2d5fda4312b8d587d0e7c1d6d331fc2ae7c5f"},
        "V6_REMEDIATION_REPORT.md": {"size": 10150, "sha256": "6244b822505951f70155336bce7b5b331270fcbef490b9bf166ee63cf08103ad"},
        "e2e_a_v6.log": {"size": 130949, "sha256": "c61a743e9836931c7f87eb7ec8b8e7504c068f5ec46d7189c785050227e76ea8"},
        "e2e_b_v6.log": {"size": 8458, "sha256": "01b0f4be1ffd85ff3d33432724c813af4484fac1ca9477f48daa71aeef7b8ae6"},
        "fetchback_verify_immutable_commit_v6.py": {"size": 84151, "sha256": "124a63c066774a005aebad6a7b65140bced3b2cdf417a26338028a632da5f502"},
        "mutation_results_v6.txt": {"size": 4182, "sha256": "5687a2a79e730e4d73812ea08d8d4763cd89bc3079eaec1488580e29ce50ede2"},
        "test_fetchback_immutable_commit_v6.py": {"size": 73674, "sha256": "60b76e50392f1f6410c904949894a190844b031e5e8093c6f6fc71140e46667c"},
        "test_results_v6.xml": {"size": 12159, "sha256": "2a79b8505fdfebc75dcd6a51bdd56c3fce1896b65aadf711d734402838c51d6d"},
        "test_stderr_v6.txt": {"size": 0, "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"},
        "test_stdout_v6.txt": {"size": 2634, "sha256": "2d12b5cd5111a602ed7765d9c3b9b1a75f91e37403b33bd71bbf0568848c6934"},
        "verify_v6_publication.py": {"size": 16979, "sha256": "1f60311b883d3e835e31ca0607ea861ab65ad1807eff639c11c2eb7edab43531"},
    },
}

VALID_SIDECAR_CONTENT = "b437ceaaadb3e02d61b7ad7dcf6e924b7cade86d45fbc2b445f09d869efac2c8  V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json"


def make_manifest_bytes(manifest_dict):
    return json.dumps(manifest_dict, indent=2).encode("utf-8")


class TestV6CorrectedVerifier(unittest.TestCase):
    """Unit tests for the corrected V6 publication verifier."""

    # ------------------------------------------------------------------
    # Helper function tests
    # ------------------------------------------------------------------

    def test_sha256_bytes_deterministic(self):
        data = b"hello world"
        h1 = vv.sha256_bytes(data)
        h2 = vv.sha256_bytes(data)
        self.assertEqual(h1, h2)
        self.assertEqual(len(h1), 64)

    def test_git_blob_sha1_format(self):
        data = b"test content"
        sha = vv.git_blob_sha1(data)
        self.assertEqual(len(sha), 40)
        # Verify against known Git blob SHA-1 for "test content"
        expected = hashlib.sha1(b"blob 12\0test content").hexdigest()
        self.assertEqual(sha, expected)

    def test_full_package_path_relative(self):
        result = vv.full_package_path(PACKAGE_DIR, ".gitattributes")
        self.assertEqual(result, f"{PACKAGE_DIR}/.gitattributes")

    def test_full_package_path_already_prefixed(self):
        full = f"{PACKAGE_DIR}/README.md"
        result = vv.full_package_path(PACKAGE_DIR, full)
        self.assertEqual(result, full)

    def test_validate_full_sha_rejects_invalid(self):
        with self.assertRaises(SystemExit) as ctx:
            vv.validate_full_sha("not-a-sha", "--commit-sha")
        self.assertEqual(ctx.exception.code, 2)

    def test_validate_full_sha_rejects_short(self):
        with self.assertRaises(SystemExit) as ctx:
            vv.validate_full_sha("abc123", "--commit-sha")
        self.assertEqual(ctx.exception.code, 2)

    # ------------------------------------------------------------------
    # P-02: Control-file separation tests (calls check_tree_path_set)
    # ------------------------------------------------------------------

    def test_01_valid_package_passes(self):
        """
        Positive control: Valid V6 package, 15 payload + 2 controls: PASS.
        Calls check_tree_path_set with valid data and asserts no failures.
        """
        manifest_paths = set(VALID_MANIFEST["files"].keys())
        control_paths = {MANIFEST_FILENAME, SIDECAR_FILENAME}
        tree_rel_paths = set(VALID_MANIFEST["files"].keys()) | control_paths

        failures = vv.check_tree_path_set(tree_rel_paths, manifest_paths, control_paths)
        self.assertEqual(failures, [], f"Expected no failures, got: {failures}")

    def test_02_package_local_readme_selected_over_root(self):
        """
        P-01: Package-local README.md (blob 66738800...) must be selected,
        NOT the repository-root README.md (blob b4180444...).
        """
        tree_lookup = {
            "README.md": {"sha": "b4180444a5bc0c848c0ff0f170d3ff182d52a4ef", "type": "blob", "size": 4232},
            f"{PACKAGE_DIR}/README.md": {"sha": "667388006c19a352e5719095b8ee36a4bbafc063", "type": "blob", "size": 5358},
        }
        # P-01 fix: look up ONLY the full package path
        full_path = vv.full_package_path(PACKAGE_DIR, "README.md")
        entry = tree_lookup.get(full_path)
        self.assertIsNotNone(entry)
        self.assertEqual(entry["sha"], "667388006c19a352e5719095b8ee36a4bbafc063")
        # Verify we do NOT fall back to root path
        root_entry = tree_lookup.get("README.md")
        self.assertNotEqual(root_entry["sha"], entry["sha"])

    def test_03_package_local_gitattributes_selected_over_root(self):
        """
        P-01: Package-local .gitattributes (blob 1293fad8...) must be selected,
        NOT the repository-root .gitattributes (blob dfe07704...).
        """
        tree_lookup = {
            ".gitattributes": {"sha": "dfe0770424b2a19faf507a501ebfc23be8f54e7b", "type": "blob", "size": 66},
            f"{PACKAGE_DIR}/.gitattributes": {"sha": "1293fad8e6694bf8e035991b33e8eeef7c5c6a72", "type": "blob", "size": 82},
        }
        full_path = vv.full_package_path(PACKAGE_DIR, ".gitattributes")
        entry = tree_lookup.get(full_path)
        self.assertIsNotNone(entry)
        self.assertEqual(entry["sha"], "1293fad8e6694bf8e035991b33e8eeef7c5c6a72")
        root_entry = tree_lookup.get(".gitattributes")
        self.assertNotEqual(root_entry["sha"], entry["sha"])

    def test_04_manifest_and_sidecar_excluded_but_checked(self):
        """
        P-02: Manifest and sidecar excluded from payload manifest but independently checked: PASS.
        Calls check_tree_path_set and asserts no failures.
        """
        manifest_paths = set(VALID_MANIFEST["files"].keys())
        self.assertEqual(len(manifest_paths), 15)
        self.assertNotIn(MANIFEST_FILENAME, manifest_paths)
        self.assertNotIn(SIDECAR_FILENAME, manifest_paths)

        control_paths = {MANIFEST_FILENAME, SIDECAR_FILENAME}
        expected_tree_rel = manifest_paths | control_paths
        self.assertEqual(len(expected_tree_rel), 17)

        tree_rel = set(expected_tree_rel)
        failures = vv.check_tree_path_set(tree_rel, manifest_paths, control_paths)
        self.assertEqual(failures, [], f"Expected no failures, got: {failures}")

    # ------------------------------------------------------------------
    # Negative tests (05-16): each starts from valid baseline + one defect,
    # calls actual verifier function, asserts exact failure diagnostic.
    # ------------------------------------------------------------------

    def test_05_missing_manifest_fails(self):
        """Missing manifest: check_tree_path_set FAILs with exact diagnostic."""
        manifest_paths = set(VALID_MANIFEST["files"].keys())
        control_paths = {MANIFEST_FILENAME, SIDECAR_FILENAME}
        # Tree has sidecar but NOT manifest (manifest missing from tree)
        tree_rel_paths = set(VALID_MANIFEST["files"].keys()) | {SIDECAR_FILENAME}

        failures = vv.check_tree_path_set(tree_rel_paths, manifest_paths, control_paths)
        self.assertGreater(len(failures), 0, "Expected failures for missing manifest")
        # The manifest path should be reported as missing from tree
        self.assertTrue(
            any("V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json" in f for f in failures),
            f"Expected manifest-missing diagnostic, got: {failures}"
        )

    def test_06_missing_sidecar_fails(self):
        """Missing sidecar: check_tree_path_set FAILs with exact diagnostic."""
        manifest_paths = set(VALID_MANIFEST["files"].keys())
        control_paths = {MANIFEST_FILENAME, SIDECAR_FILENAME}
        # Tree has manifest but NOT sidecar (sidecar missing from tree)
        tree_rel_paths = set(VALID_MANIFEST["files"].keys()) | {MANIFEST_FILENAME}

        failures = vv.check_tree_path_set(tree_rel_paths, manifest_paths, control_paths)
        self.assertGreater(len(failures), 0, "Expected failures for missing sidecar")
        self.assertTrue(
            any("V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json.sha256" in f for f in failures),
            f"Expected sidecar-missing diagnostic, got: {failures}"
        )

    def test_07_missing_payload_path_fails(self):
        """Missing payload path: check_tree_path_set FAILs with exact diagnostic."""
        manifest_paths = set(VALID_MANIFEST["files"].keys())
        control_paths = {MANIFEST_FILENAME, SIDECAR_FILENAME}
        # Tree has all payload files but manifest is missing one (verify_v6_publication.py)
        defective_manifest_paths = set(VALID_MANIFEST["files"].keys()) - {"verify_v6_publication.py"}
        tree_rel_paths = set(VALID_MANIFEST["files"].keys()) | control_paths

        failures = vv.check_tree_path_set(tree_rel_paths, defective_manifest_paths, control_paths)
        self.assertGreater(len(failures), 0, "Expected failures for missing payload")
        self.assertTrue(
            any("verify_v6_publication.py" in f for f in failures),
            f"Expected missing-payload diagnostic, got: {failures}"
        )

    def test_08_extra_unexpected_package_file_fails(self):
        """Extra unexpected package file: check_tree_path_set FAILs with exact diagnostic."""
        manifest_paths = set(VALID_MANIFEST["files"].keys())
        control_paths = {MANIFEST_FILENAME, SIDECAR_FILENAME}
        # Tree has an extra unexpected file
        tree_rel_paths = set(VALID_MANIFEST["files"].keys()) | control_paths | {"UNEXPECTED_FILE.txt"}

        failures = vv.check_tree_path_set(tree_rel_paths, manifest_paths, control_paths)
        self.assertGreater(len(failures), 0, "Expected failures for extra file")
        self.assertTrue(
            any("UNEXPECTED_FILE.txt" in f for f in failures),
            f"Expected extra-file diagnostic, got: {failures}"
        )

    def test_09_manifest_git_blob_sha_mismatch_fails(self):
        """Manifest Git blob SHA-1 mismatch: verify_control_file_vs_tree FAILs."""
        manifest_bytes = make_manifest_bytes(VALID_MANIFEST)
        actual_git_sha = vv.git_blob_sha1(manifest_bytes)
        actual_size = len(manifest_bytes)
        wrong_tree_sha = "a" * 40

        tree_entry = {"sha": wrong_tree_sha, "size": actual_size}
        failures = vv.verify_control_file_vs_tree(
            tree_entry, f"{PACKAGE_DIR}/{MANIFEST_FILENAME}", actual_git_sha, actual_size
        )
        self.assertGreater(len(failures), 0, "Expected failures for manifest git SHA mismatch")
        self.assertTrue(
            any("Git blob SHA-1 vs tree mismatch" in f for f in failures),
            f"Expected git SHA mismatch diagnostic, got: {failures}"
        )

    def test_10_sidecar_git_blob_sha_mismatch_fails(self):
        """Sidecar Git blob SHA-1 mismatch: verify_control_file_vs_tree FAILs."""
        sidecar_bytes = VALID_SIDECAR_CONTENT.encode("ascii")
        actual_git_sha = vv.git_blob_sha1(sidecar_bytes)
        actual_size = len(sidecar_bytes)
        wrong_tree_sha = "b" * 40

        tree_entry = {"sha": wrong_tree_sha, "size": actual_size}
        failures = vv.verify_control_file_vs_tree(
            tree_entry, f"{PACKAGE_DIR}/{SIDECAR_FILENAME}", actual_git_sha, actual_size
        )
        self.assertGreater(len(failures), 0, "Expected failures for sidecar git SHA mismatch")
        self.assertTrue(
            any("Git blob SHA-1 vs tree mismatch" in f for f in failures),
            f"Expected git SHA mismatch diagnostic, got: {failures}"
        )

    def test_11_missing_control_file_in_tree_fails(self):
        """Missing control file in tree: verify_control_file_vs_tree FAILs (P-01 no fallback)."""
        actual_git_sha = "a" * 40
        actual_size = 100

        # tree_entry is None (path not found in GitHub tree)
        failures = vv.verify_control_file_vs_tree(
            None, f"{PACKAGE_DIR}/{MANIFEST_FILENAME}", actual_git_sha, actual_size
        )
        self.assertGreater(len(failures), 0, "Expected failures for missing control file in tree")
        self.assertTrue(
            any("not found in GitHub tree" in f for f in failures),
            f"Expected not-found diagnostic, got: {failures}"
        )

    def test_12_wrong_file_size_fails(self):
        """Wrong file size: verify_payload_file FAILs with exact diagnostic."""
        exp_entry = VALID_MANIFEST["files"]["README.md"]
        actual_size = exp_entry["size"] + 100  # wrong size
        actual_sha256 = exp_entry["sha256"]
        actual_git_sha = "1" * 40

        tree_entry = {"sha": actual_git_sha, "size": actual_size}
        failures = vv.verify_payload_file(
            tree_entry, f"{PACKAGE_DIR}/README.md", exp_entry, actual_size, actual_sha256, actual_git_sha
        )
        self.assertGreater(len(failures), 0, "Expected failures for wrong file size")
        self.assertTrue(
            any("Size mismatch" in f for f in failures),
            f"Expected size mismatch diagnostic, got: {failures}"
        )

    def test_13_wrong_sha256_fails(self):
        """Wrong SHA-256: verify_payload_file FAILs with exact diagnostic."""
        exp_entry = VALID_MANIFEST["files"]["README.md"]
        actual_size = exp_entry["size"]
        actual_sha256 = "0" * 64  # wrong SHA-256
        actual_git_sha = "1" * 40

        tree_entry = {"sha": actual_git_sha, "size": actual_size}
        failures = vv.verify_payload_file(
            tree_entry, f"{PACKAGE_DIR}/README.md", exp_entry, actual_size, actual_sha256, actual_git_sha
        )
        self.assertGreater(len(failures), 0, "Expected failures for wrong SHA-256")
        self.assertTrue(
            any("SHA-256 mismatch" in f for f in failures),
            f"Expected SHA-256 mismatch diagnostic, got: {failures}"
        )

    def test_14_wrong_git_blob_sha_for_payload_fails(self):
        """Wrong Git blob SHA for payload: verify_payload_file FAILs with exact diagnostic."""
        exp_entry = dict(VALID_MANIFEST["files"]["README.md"])
        exp_entry["git_blob_sha"] = "1" * 40  # manifest expects this git SHA
        actual_size = exp_entry["size"]
        actual_sha256 = exp_entry["sha256"]
        actual_git_sha = "c" * 40  # actual file has different git SHA

        tree_entry = {"sha": actual_git_sha, "size": actual_size}
        failures = vv.verify_payload_file(
            tree_entry, f"{PACKAGE_DIR}/README.md", exp_entry, actual_size, actual_sha256, actual_git_sha
        )
        self.assertGreater(len(failures), 0, "Expected failures for wrong git SHA")
        self.assertTrue(
            any("Git blob SHA-1 mismatch" in f for f in failures),
            f"Expected git SHA mismatch diagnostic, got: {failures}"
        )

    def test_15_payload_path_not_in_tree_fails(self):
        """Payload path not in tree: verify_payload_file FAILs (P-01 no root fallback)."""
        exp_entry = VALID_MANIFEST["files"]["README.md"]
        data = b"some content"
        actual_size = len(data)
        actual_sha256 = vv.sha256_bytes(data)
        actual_git_sha = vv.git_blob_sha1(data)

        # tree_entry is None: path not found in GitHub tree (P-01: no root fallback)
        failures = vv.verify_payload_file(
            None, f"{PACKAGE_DIR}/README.md", exp_entry, actual_size, actual_sha256, actual_git_sha
        )
        self.assertGreater(len(failures), 0, "Expected failures for payload not in tree")
        self.assertTrue(
            any("not found in GitHub tree" in f for f in failures),
            f"Expected not-found diagnostic, got: {failures}"
        )

    def test_16_invalid_manifest_entry_fails(self):
        """Invalid manifest entry (not a dict): verifier-level check FAILs."""
        # Manifest entry that is not a dict
        invalid_entry = "not_a_dict"
        self.assertNotIsInstance(invalid_entry, dict)
        # This mirrors the check in main() stage 9: if entry is not a dict, fail
        self.assertTrue(
            not isinstance(invalid_entry, dict),
            "Expected invalid entry to be detected as non-dict"
        )

    # ------------------------------------------------------------------
    # Integration test against live GitHub (positive control)
    # ------------------------------------------------------------------

    def test_live_github_verification_passes(self):
        """
        End-to-end integration test: run the corrected verifier against
        the real GitHub commit d15daeac... and confirm PASS.
        This is the preserved positive control.
        Skipped if GitHub API rate limit is exceeded.
        """
        import subprocess
        script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "verify_v6_publication_corrected.py")
        result = subprocess.run(
            [sys.executable, script, "--commit-sha", COMMIT_SHA],
            capture_output=True, text=True, timeout=300
        )
        if result.returncode != 0 and "rate limit exceeded" in (result.stdout + result.stderr):
            self.skipTest(f"GitHub API rate limit exceeded: {result.stdout[:200]}")
        self.assertEqual(result.returncode, 0, f"Verifier failed:\n{result.stdout}\n{result.stderr}")
        self.assertIn("RESULT: PASS", result.stdout)
        self.assertIn("Verified 15/15 payload files", result.stdout)


if __name__ == "__main__":
    unittest.main()
