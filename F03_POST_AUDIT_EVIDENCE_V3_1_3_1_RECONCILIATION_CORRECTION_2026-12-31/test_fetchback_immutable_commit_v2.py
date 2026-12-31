#!/usr/bin/env python3
"""
Deterministic unit tests for fetchback_verify_immutable_commit_v2.py

These tests mock urllib.request.urlopen so no real network is required.
They cover the immutable-commit pinning requirements (findings R-06, R-07, R-08):

  1. Reject SHA shorter than 40 characters.
  2. Reject incorrect expected parent.
  3. Raw URL with full target SHA in path.
  4. No /main/ and no ?ref= in immutable URLs.
  5. Reject tree.truncated == true.
  6. Reject missing truncated field.
  7. Reject incomplete inventory (missing file).
  8. Reject extra unexpected file.
  9. Reject changed blob SHA of arbitrary non-ZIP file.
 10. Reject incorrect sidecar.
 11. Reject incorrect SHA-256 in SHA256_MANIFEST.json.
 12. Reject incorrect CRC32 or size.
 13. Correct operation when main advanced after target but target remains ancestor.
 14. Reject unrelated/non-descendant main.
 15. Full success path with complete matching inventory.

Test commit SHA values are valid 40-char hex strings.
"""

import argparse
import base64
import hashlib
import io
import json
import sys
import unittest
import zipfile
from pathlib import Path
from unittest.mock import MagicMock, patch

# Make the verifier module importable regardless of CWD.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetchback_verify_immutable_commit_v2 as V  # noqa: E402

REPO = "Mark1l888/GITHUB"
PKG_DIR = "F03_POST_AUDIT_EVIDENCE_V3_1_3_1_RECONCILIATION_CORRECTION_2026-12-31"

# Valid 40-char test commit SHAs (not real commits, used only in mocks).
TARGET = "a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4e5f6a1b2"
PARENT = "0123456789abcdef0123456789abcdef01234567"
WRONG_PARENT = "0000000000000000000000000000000000000000"
TREE_SHA = "fedcba9876543210fedcba9876543210fedcba98"
MAIN_ADVANCED = "aaaa1111aaaa1111aaaa1111aaaa1111aaaa1111aaaa"
OTHER_ROOT = "bbbb2222bbbb2222bbbb2222bbbb2222bbbb2222bbbb2222"

# Build a real minimal ZIP with one payload entry + 2 manifest entries.
# ZIP internal paths are root-level (no package prefix), matching real V3.1.3.1 ZIP.
PAYLOAD_CONTENT = b"fake payload content for testing"
PAYLOAD_SHA256 = hashlib.sha256(PAYLOAD_CONTENT).hexdigest()
PAYLOAD_SIZE = len(PAYLOAD_CONTENT)
PAYLOAD_CRC32 = format(__import__("zlib").crc32(PAYLOAD_CONTENT) & 0xFFFFFFFF, "08x")

ZIP_ENTRY_NAME = "F03_FILE.zip"
SHA256_MANIFEST_ENTRY_NAME = "SHA256_MANIFEST.json"
ZIP_MANIFEST_ENTRY_NAME = "ZIP_MANIFEST.json"

zip_buf = io.BytesIO()
with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
    zf.writestr(ZIP_ENTRY_NAME, PAYLOAD_CONTENT)
    zf.writestr(
        SHA256_MANIFEST_ENTRY_NAME,
        json.dumps({
            "files": {
                ZIP_ENTRY_NAME: {
                    "size_bytes": PAYLOAD_SIZE,
                    "sha256": PAYLOAD_SHA256,
                }
            }
        }).encode("utf-8"),
    )
    zf.writestr(
        ZIP_MANIFEST_ENTRY_NAME,
        json.dumps({
            "entries": [
                {
                    "Path": ZIP_ENTRY_NAME,
                    "Sha256": PAYLOAD_SHA256,
                    "Size": PAYLOAD_SIZE,
                    "Crc32": PAYLOAD_CRC32,
                }
            ]
        }).encode("utf-8"),
    )
ZIP_BYTES = zip_buf.getvalue()
ZIP_SHA256 = hashlib.sha256(ZIP_BYTES).hexdigest()
ZIP_SIZE = len(ZIP_BYTES)

# Sidecar contains the actual ZIP SHA-256.
SIDECAR_CONTENT = "%s  %s\n" % (ZIP_SHA256, ZIP_ENTRY_NAME)
SIDECAR_BYTES = SIDECAR_CONTENT.encode("ascii")

SHA256_MANIFEST_BYTES = json.dumps({
    "files": {
        ZIP_ENTRY_NAME: {"size_bytes": PAYLOAD_SIZE, "sha256": PAYLOAD_SHA256}
    }
}).encode("utf-8")

ZIP_MANIFEST_BYTES = json.dumps({
    "entries": [
        {"Path": ZIP_ENTRY_NAME, "Sha256": PAYLOAD_SHA256, "Size": PAYLOAD_SIZE, "Crc32": PAYLOAD_CRC32}
    ]
}).encode("utf-8")

# Expected inventory for tests.
EXPECTED_INVENTORY = {
    "package_directory": PKG_DIR,
    "target_commit": TARGET,
    "repository": REPO,
    "branch": "main",
    "generated": "2026-12-31",
    "version": "1.0.0",
    "hash_algorithm": "SHA-256",
    "files": {
        PKG_DIR + "/README.md": {"size_bytes": 14, "sha256": hashlib.sha256(b"README content").hexdigest(), "git_blob_sha": "1111111111111111111111111111111111111111"},
        PKG_DIR + "/F03_FILE.zip": {"size_bytes": ZIP_SIZE, "sha256": ZIP_SHA256, "git_blob_sha": "2222222222222222222222222222222222222222"},
        PKG_DIR + "/F03_FILE.zip.sha256": {"size_bytes": len(SIDECAR_BYTES), "sha256": hashlib.sha256(SIDECAR_BYTES).hexdigest(), "git_blob_sha": "3333333333333333333333333333333333333333"},
    }
}


def _namespace(**kwargs):
    defaults = dict(
        target_commit=TARGET,
        expected_parent=None,
        check_main_descends=False,
        repo=REPO,
        package_dir=PKG_DIR,
        expected_inventory=None,
    )
    defaults.update(kwargs)
    return argparse.Namespace(**defaults)


def _commit_json(sha, parent_sha, tree_sha=TREE_SHA):
    parents = [{"sha": parent_sha}] if parent_sha else []
    return json.dumps({"sha": sha, "parents": parents, "commit": {"tree": {"sha": tree_sha}}})


def _tree_json(entries, truncated=False):
    return json.dumps({"tree": entries, "truncated": truncated})


def _tree_json_no_truncated(entries):
    return json.dumps({"tree": entries})


def _blob_json(blob_sha, content_bytes):
    return json.dumps({"sha": blob_sha, "size": len(content_bytes),
                       "encoding": "base64",
                       "content": base64.b64encode(content_bytes).decode("ascii")})


def _respond(data, binary=False):
    resp = MagicMock()
    resp.status = 200
    resp.read.return_value = data if binary else data.encode("utf-8")
    resp.__enter__.return_value = resp
    resp.__exit__.return_value = False
    return resp


def _make_dispatcher(zip_bytes, sidecar_bytes, sha256_manifest_bytes, zip_manifest_bytes,
                     target_commit_json, main_json, tree_json,
                     ancestry_for_sha=None, blob_json_for_zip=None,
                     raw_responses=None):
    """
    Build a urlopen dispatcher.

    raw_responses: dict mapping raw URL path -> (bytes, is_binary) for custom
    raw.githubusercontent.com responses.
    """
    ancestry_for_sha = ancestry_for_sha or {}
    raw_responses = raw_responses or {}
    zip_key = PKG_DIR + "/" + "F03_FILE.zip"
    sidecar_key = PKG_DIR + "/" + "F03_FILE.zip.sha256"
    sm_key = PKG_DIR + "/SHA256_MANIFEST.json"
    zm_key = PKG_DIR + "/ZIP_MANIFEST.json"

    def dispatcher(req, timeout=None):
        url = req.full_url

        # ---- GitHub Data API: commits ----
        if "api.github.com/repos/" in url and "/commits/" in url:
            if url.rstrip("/").endswith("/commits/main"):
                return _respond(main_json)
            seg = url.rstrip("/").rsplit("/", 1)[-1]
            if seg == TARGET:
                return _respond(target_commit_json)
            parent = ancestry_for_sha.get(seg)
            return _respond(_commit_json(seg, parent))

        # ---- GitHub Data API: recursive tree ----
        if "api.github.com/repos/" in url and "/git/trees/" in url:
            return _respond(tree_json)

        # ---- GitHub Data API: blob ----
        if "api.github.com/repos/" in url and "/git/blobs/" in url:
            return _respond(blob_json_for_zip or _blob_json("0" * 40, b""))

        # ---- raw.githubusercontent.com ----
        if "raw.githubusercontent.com/" in url:
            tail = url.split("raw.githubusercontent.com/" + REPO + "/", 1)[1]
            _, _, fpath = tail.partition("/")
            if fpath in raw_responses:
                data, binary = raw_responses[fpath]
                return _respond(data, binary=True)
            if fpath == zip_key:
                return _respond(zip_bytes, binary=True)
            if fpath == sidecar_key:
                return _respond(sidecar_bytes, binary=True)
            if fpath == sm_key:
                return _respond(sha256_manifest_bytes, binary=True)
            if fpath == zm_key:
                return _respond(zip_manifest_bytes, binary=True)
            raise AssertionError(f"Unexpected raw URL path: {fpath}")

        raise AssertionError(f"No mock response for URL: {url}")

    return dispatcher


class TestShaValidation(unittest.TestCase):
    """Test 1: abbreviated SHAs rejected."""

    def test_full_sha_accepted(self):
        self.assertEqual(V.validate_full_sha(TARGET, "--target-commit"), TARGET.lower())

    def test_abbreviated_target_commit_rejected(self):
        with self.assertRaises(SystemExit):
            V.validate_full_sha("a1b2c3d4", "--target-commit")

    def test_abbreviated_expected_parent_rejected(self):
        with self.assertRaises(SystemExit):
            V.validate_full_sha("01234567", "--expected-parent")

    def test_invalid_sha_rejected(self):
        with self.assertRaises(SystemExit):
            V.validate_full_sha("not-a-sha", "--target-commit")


class TestRawUrlConstruction(unittest.TestCase):
    """Tests 3-4: URL construction is immutable-commit pinned."""

    def test_raw_url_contains_exact_full_target_sha_in_path(self):
        url = V.raw_url(REPO, TARGET, PKG_DIR + "/F03_FILE.zip")
        self.assertIn(TARGET, url)
        self.assertIn(f"{REPO}/{TARGET}/", url)

    def test_no_main_in_raw_url_when_target_commit_supplied(self):
        url = V.raw_url(REPO, TARGET, PKG_DIR + "/F03_FILE.zip")
        self.assertNotIn("/main/", url)

    def test_no_ref_parameter_relied_on_for_raw_url_pinning(self):
        url = V.raw_url(REPO, TARGET, PKG_DIR + "/F03_FILE.zip")
        self.assertNotIn("?ref=", url)


class TestParentAndDescent(unittest.TestCase):
    """Tests 2, 13, 14: parent checks and main-descent checks."""

    def setUp(self):
        self.zip_bytes = ZIP_BYTES
        self.sidecar_bytes = SIDECAR_BYTES
        self.sha256_manifest_bytes = SHA256_MANIFEST_BYTES
        self.zip_manifest_bytes = ZIP_MANIFEST_BYTES

        self.tree_entries = [
            {"path": PKG_DIR + "/README.md", "type": "blob",
             "sha": "1111111111111111111111111111111111111111", "size": 14},
            {"path": PKG_DIR + "/F03_FILE.zip", "type": "blob",
             "sha": "2222222222222222222222222222222222222222", "size": ZIP_SIZE},
            {"path": PKG_DIR + "/F03_FILE.zip.sha256", "type": "blob",
             "sha": "3333333333333333333333333333333333333333", "size": len(SIDECAR_BYTES)},
        ]
        self.tree_json = _tree_json(self.tree_entries, truncated=False)
        self.target_commit_json = _commit_json(TARGET, PARENT)
        self.blob_json_for_zip = _blob_json("2222222222222222222222222222222222222222", self.zip_bytes)

    def test_incorrect_expected_parent_is_rejected(self):  # test 2
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            self.tree_json,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_json_for_zip=self.blob_json_for_zip,
            raw_responses={
                PKG_DIR + "/README.md": (b"README content", False),
                PKG_DIR + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR + "/F03_FILE.zip.sha256": (self.sidecar_bytes, True),
                PKG_DIR + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
                PKG_DIR + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
            },
        )
        args = _namespace(target_commit=TARGET, expected_parent=WRONG_PARENT)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "incorrect --expected-parent should be rejected")

    def test_verifier_succeeds_when_main_advances_but_descends(self):  # test 13
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            self.tree_json,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_json_for_zip=self.blob_json_for_zip,
            raw_responses={
                PKG_DIR + "/README.md": (b"README content", False),
                PKG_DIR + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR + "/F03_FILE.zip.sha256": (self.sidecar_bytes, True),
                PKG_DIR + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
                PKG_DIR + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
            },
        )
        args = _namespace(target_commit=TARGET, check_main_descends=True,
                          expected_inventory=None)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertTrue(ok, "verifier should succeed when main descends from target")

    def test_non_descendant_main_is_rejected_when_check_main_descends(self):  # test 14
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, OTHER_ROOT),
            self.tree_json,
            ancestry_for_sha={MAIN_ADVANCED: OTHER_ROOT, OTHER_ROOT: None},
            blob_json_for_zip=self.blob_json_for_zip,
            raw_responses={
                PKG_DIR + "/README.md": (b"README content", False),
                PKG_DIR + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR + "/F03_FILE.zip.sha256": (self.sidecar_bytes, True),
                PKG_DIR + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
                PKG_DIR + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
            },
        )
        args = _namespace(target_commit=TARGET, check_main_descends=True,
                          expected_inventory=None)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "non-descendant main should be rejected with --check-main-descends")


class TestTruncatedAndInventory(unittest.TestCase):
    """Tests 5-12: truncated, inventory, sidecar, manifest, CRC/size checks."""

    def setUp(self):
        self.zip_bytes = ZIP_BYTES
        self.sidecar_bytes = SIDECAR_BYTES
        self.sha256_manifest_bytes = SHA256_MANIFEST_BYTES
        self.zip_manifest_bytes = ZIP_MANIFEST_BYTES

        self.tree_entries = [
            {"path": PKG_DIR + "/README.md", "type": "blob",
             "sha": "1111111111111111111111111111111111111111", "size": 14},
            {"path": PKG_DIR + "/F03_FILE.zip", "type": "blob",
             "sha": "2222222222222222222222222222222222222222", "size": ZIP_SIZE},
            {"path": PKG_DIR + "/F03_FILE.zip.sha256", "type": "blob",
             "sha": "3333333333333333333333333333333333333333", "size": len(SIDECAR_BYTES)},
        ]
        self.tree_json = _tree_json(self.tree_entries, truncated=False)
        self.target_commit_json = _commit_json(TARGET, PARENT)
        self.blob_json_for_zip = _blob_json("2222222222222222222222222222222222222222", self.zip_bytes)

    def _run_with_tree(self, tree_json, extra_raw=None, expected_inv=None,
                       check_main=False, exp_parent=None):
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            tree_json,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_json_for_zip=self.blob_json_for_zip,
            raw_responses=extra_raw or {
                PKG_DIR + "/README.md": (b"README content", False),
                PKG_DIR + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR + "/F03_FILE.zip.sha256": (self.sidecar_bytes, True),
                PKG_DIR + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
                PKG_DIR + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
            },
        )
        args = _namespace(target_commit=TARGET, expected_parent=exp_parent,
                          check_main_descends=check_main,
                          expected_inventory=expected_inv)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        return ok

    def test_truncated_true_is_rejected(self):  # test 5
        bad_tree = _tree_json([], truncated=True)
        ok = self._run_with_tree(bad_tree, expected_inv=None)
        self.assertFalse(ok, "truncated == true should be rejected")

    def test_missing_truncated_field_is_rejected(self):  # test 6
        bad_tree = _tree_json_no_truncated([])
        ok = self._run_with_tree(bad_tree, expected_inv=None)
        self.assertFalse(ok, "missing truncated field should be rejected")

    def test_incomplete_inventory_missing_file_is_rejected(self):  # test 7
        partial_entries = [
            {"path": PKG_DIR + "/README.md", "type": "blob",
             "sha": "1111111111111111111111111111111111111111", "size": 14},
            {"path": PKG_DIR + "/F03_FILE.zip", "type": "blob",
             "sha": "2222222222222222222222222222222222222222", "size": ZIP_SIZE},
            # F03_FILE.zip.sha256 is missing
        ]
        bad_tree = _tree_json(partial_entries, truncated=False)
        ok = self._run_with_tree(bad_tree, expected_inv=EXPECTED_INVENTORY)
        self.assertFalse(ok, "missing file in inventory should be rejected")

    def test_extra_unexpected_file_is_rejected(self):  # test 8
        extra_entries = [
            {"path": PKG_DIR + "/README.md", "type": "blob",
             "sha": "1111111111111111111111111111111111111111", "size": 14},
            {"path": PKG_DIR + "/F03_FILE.zip", "type": "blob",
             "sha": "2222222222222222222222222222222222222222", "size": ZIP_SIZE},
            {"path": PKG_DIR + "/F03_FILE.zip.sha256", "type": "blob",
             "sha": "3333333333333333333333333333333333333333", "size": len(SIDECAR_BYTES)},
            {"path": PKG_DIR + "/UNEXPECTED_FILE.txt", "type": "blob",
             "sha": "4444444444444444444444444444444444444444", "size": 50},
        ]
        bad_tree = _tree_json(extra_entries, truncated=False)
        ok = self._run_with_tree(bad_tree, expected_inv=EXPECTED_INVENTORY)
        self.assertFalse(ok, "extra unexpected file should be rejected")

    def test_changed_blob_sha_non_zip_file_is_rejected(self):  # test 9
        modified_entries = [
            {"path": PKG_DIR + "/README.md", "type": "blob",
             "sha": "ffffffffffffffffffffffffffffffffffffffff",  # changed!
             "size": 100},
            {"path": PKG_DIR + "/F03_FILE.zip", "type": "blob",
             "sha": "2222222222222222222222222222222222222222", "size": ZIP_SIZE},
            {"path": PKG_DIR + "/F03_FILE.zip.sha256", "type": "blob",
             "sha": "3333333333333333333333333333333333333333", "size": len(SIDECAR_BYTES)},
        ]
        bad_tree = _tree_json(modified_entries, truncated=False)
        ok = self._run_with_tree(bad_tree, expected_inv=EXPECTED_INVENTORY)
        self.assertFalse(ok, "changed blob SHA of non-ZIP file should be rejected")

    def test_incorrect_sidecar_is_rejected(self):  # test 10
        bad_sidecar = b"WRONG_HASH  " + PKG_DIR.encode("ascii") + b"/F03_FILE.zip\n"
        dispatcher = _make_dispatcher(
            self.zip_bytes, bad_sidecar,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            self.tree_json,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_json_for_zip=self.blob_json_for_zip,
            raw_responses={
                PKG_DIR + "/README.md": (b"README content", False),
                PKG_DIR + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR + "/F03_FILE.zip.sha256": (bad_sidecar, True),
                PKG_DIR + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
                PKG_DIR + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
            },
        )
        args = _namespace(target_commit=TARGET, expected_inventory=None)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "incorrect sidecar should be rejected")

    def test_incorrect_sha256_in_manifest_is_rejected(self):  # test 11
        bad_manifest = json.dumps({
            "files": {
                PKG_DIR + "/F03_FILE.zip": {"size_bytes": PAYLOAD_SIZE, "sha256": "0" * 64}
            }
        }).encode("utf-8")
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            bad_manifest, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            self.tree_json,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_json_for_zip=self.blob_json_for_zip,
            raw_responses={
                PKG_DIR + "/README.md": (b"README content", False),
                PKG_DIR + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR + "/F03_FILE.zip.sha256": (self.sidecar_bytes, True),
                PKG_DIR + "/SHA256_MANIFEST.json": (bad_manifest, True),
                PKG_DIR + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
            },
        )
        args = _namespace(target_commit=TARGET, expected_inventory=None)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "incorrect SHA-256 in SHA256_MANIFEST.json should be rejected")

    def test_incorrect_crc32_or_size_is_rejected(self):  # test 12
        bad_zip_manifest = json.dumps({
            "entries": [
                {"Path": PKG_DIR + "/F03_FILE.zip", "Sha256": PAYLOAD_SHA256, "Size": 99999, "Crc32": "00000000"}
            ]
        }).encode("utf-8")
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, bad_zip_manifest,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            self.tree_json,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_json_for_zip=self.blob_json_for_zip,
            raw_responses={
                PKG_DIR + "/README.md": (b"README content", False),
                PKG_DIR + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR + "/F03_FILE.zip.sha256": (self.sidecar_bytes, True),
                PKG_DIR + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
                PKG_DIR + "/ZIP_MANIFEST.json": (bad_zip_manifest, True),
            },
        )
        args = _namespace(target_commit=TARGET, expected_inventory=None)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "incorrect size in ZIP_MANIFEST.json should be rejected")


class TestFullSuccess(unittest.TestCase):
    """Test 15: full success path with complete matching inventory."""

    def test_full_success_with_matching_inventory(self):
        dispatcher = _make_dispatcher(
            ZIP_BYTES, SIDECAR_BYTES,
            SHA256_MANIFEST_BYTES, ZIP_MANIFEST_BYTES,
            _commit_json(TARGET, PARENT),
            _commit_json(MAIN_ADVANCED, TARGET),
            _tree_json([
                {"path": PKG_DIR + "/README.md", "type": "blob",
                 "sha": "1111111111111111111111111111111111111111", "size": 14},
                {"path": PKG_DIR + "/F03_FILE.zip", "type": "blob",
                 "sha": "2222222222222222222222222222222222222222", "size": ZIP_SIZE},
                {"path": PKG_DIR + "/F03_FILE.zip.sha256", "type": "blob",
                 "sha": "3333333333333333333333333333333333333333", "size": len(SIDECAR_BYTES)},
            ], truncated=False),
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_json_for_zip=_blob_json("2222222222222222222222222222222222222222", ZIP_BYTES),
            raw_responses={
                PKG_DIR + "/README.md": (b"README content", False),
                PKG_DIR + "/F03_FILE.zip": (ZIP_BYTES, True),
                PKG_DIR + "/F03_FILE.zip.sha256": (SIDECAR_BYTES, True),
                PKG_DIR + "/SHA256_MANIFEST.json": (SHA256_MANIFEST_BYTES, True),
                PKG_DIR + "/ZIP_MANIFEST.json": (ZIP_MANIFEST_BYTES, True),
            },
        )
        args = _namespace(target_commit=TARGET, check_main_descends=True,
                          expected_inventory=EXPECTED_INVENTORY)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertTrue(ok, "full success path should pass")


if __name__ == "__main__":
    unittest.main()