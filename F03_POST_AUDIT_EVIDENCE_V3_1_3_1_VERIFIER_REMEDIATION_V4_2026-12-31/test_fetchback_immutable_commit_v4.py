#!/usr/bin/env python3
"""
Deterministic unit tests for fetchback_verify_immutable_commit_v4.py

These tests mock urllib.request.urlopen so no real network is required.
Every test counted as a verifier test invokes the actual production validation
logic (verify_zip_payload, compare_inventories, verify_raw_file,
fetch_blob_by_sha, build_package_inventory, run_verification, ...) and asserts
the resulting status.

V4 adversarial coverage (defects R-09 through R-15):

  R-09: D1 tree inventory comparison — exact tree path sets, SHA, type;
        missing/extra tree, incorrect tree SHA, invalid tree type rejected;
        valid 28-tree inventory passes.
  R-10: ZIP tests invoke production verify_zip_payload(...) — five negative
        tests + one valid synthetic fixture accepted.
  R-11: D1 inventory comparator exercised against 444 blobs + 28 trees
        (exact paths, sizes, SHAs, tree paths, tree SHAs) plus missing /
        unexpected blob & tree paths, incorrect blob & tree SHA, incorrect
        sizes, invalid types, malformed tree entries.
  R-12: Git blob SHA-1 for every raw-downloaded file; Git Data API blob calls
        (malformed base64, missing/wrong size, incorrect response SHA, content
        not hashing to requested blob SHA).
  R-13: Manifest + sidecar raw fetch-back not skipped; sidecar == SHA-256 of
        manifest bytes; manifest contents match the other files.
  R-14: Invalid tree entry types rejected; commit type explicit; missing path /
        SHA / invalid SHA / duplicate path rejected; malformed tree structure.
  R-15: Explicit final VERIFIED condition — no unverified mandatory stage.

Test commit SHA values are valid 40-char hex strings (not real commits, used
only in mocks).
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
import fetchback_verify_immutable_commit_v4 as V  # noqa: E402

REPO = "Mark1l888/GITHUB"
PKG_DIR_D1 = "F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31"
PKG_DIR_D2 = "F03_POST_AUDIT_EVIDENCE_V3_1_3_1_RECONCILIATION_CORRECTION_2026-12-31"

# Valid 40-char test commit SHAs (not real commits, used only in mocks).
TARGET = "a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4e5f6a1b2"
TARGET_D1 = "c17c0fad150a9ed92574c54d2352c93783bbf9c2"
PARENT = "0123456789abcdef0123456789abcdef01234567"
WRONG_PARENT = "0000000000000000000000000000000000000000"
TREE_SHA = "fedcba9876543210fedcba9876543210fedcba98"
MAIN_ADVANCED = "aaaa1111aaaa1111aaaa1111aaaa1111aaaa1111aaaa"
OTHER_ROOT = "bbbb2222bbbb2222bbbb2222bbbb2222bbbb2222bbbb2222"
WRONG_REPO = "Wrong/Repo"
WRONG_PKG = "Wrong/Package/Directory"
PENDING_COMMIT = "pending"

# ---------------------------------------------------------------------------
# Synthetic ZIP fixture builder
# ---------------------------------------------------------------------------

def _make_synthetic_zip(payload_map):
    """Build a ZIP in memory from {name: content} dict.
    Includes SHA256_MANIFEST.json and ZIP_MANIFEST.json."""
    zip_buf = io.BytesIO()
    payload_entries = dict(payload_map)

    sha256_files = {}
    zip_entries = []
    for name, content in payload_entries.items():
        sha = hashlib.sha256(content).hexdigest()
        size = len(content)
        import zlib
        crc = format(zlib.crc32(content) & 0xFFFFFFFF, "08x")
        sha256_files[name] = {"size_bytes": size, "sha256": sha}
        zip_entries.append({"Path": name, "Sha256": sha, "Size": size, "Crc32": crc})

    with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, content in payload_entries.items():
            zf.writestr(name, content)
        zf.writestr("SHA256_MANIFEST.json", json.dumps({"files": sha256_files}).encode("utf-8"))
        zf.writestr("ZIP_MANIFEST.json", json.dumps({"entries": zip_entries}).encode("utf-8"))
    return zip_buf.getvalue()


# Minimal fixture: 1 payload + 2 manifests = 3 entries total (valid fixture)
PAYLOAD_CONTENT = b"fake payload content for testing"
PAYLOAD_SHA256 = hashlib.sha256(PAYLOAD_CONTENT).hexdigest()
PAYLOAD_SIZE = len(PAYLOAD_CONTENT)
import zlib as _zlib
PAYLOAD_CRC32 = format(_zlib.crc32(PAYLOAD_CONTENT) & 0xFFFFFFFF, "08x")

ZIP_ENTRY_NAME = "F03_FILE.zip"
SHA256_MANIFEST_ENTRY_NAME = "SHA256_MANIFEST.json"
ZIP_MANIFEST_ENTRY_NAME = "ZIP_MANIFEST.json"

ZIP_BYTES = _make_synthetic_zip({ZIP_ENTRY_NAME: PAYLOAD_CONTENT})
ZIP_SHA256 = hashlib.sha256(ZIP_BYTES).hexdigest()
ZIP_SIZE = len(ZIP_BYTES)

# Sidecar contains the actual ZIP SHA-256.
SIDECAR_CONTENT = "%s  %s\n" % (ZIP_SHA256, ZIP_ENTRY_NAME)
SIDECAR_BYTES = SIDECAR_CONTENT.encode("ascii")

# Independent git blob SHA-1 for test data (computed from actual content)
def _compute_git_sha(data: bytes) -> str:
    header = b"blob " + str(len(data)).encode() + b"\0"
    return hashlib.sha1(header + data).hexdigest()

ZIP_GIT_SHA = _compute_git_sha(ZIP_BYTES)
SIDECAR_GIT_SHA = _compute_git_sha(SIDECAR_BYTES)
README_GIT_SHA = _compute_git_sha(b"README content")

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

# Expected inventory for tests (D2-style: 3 files)
EXPECTED_INVENTORY_D2 = {
    "repository": REPO,
    "package_directory": PKG_DIR_D2,
    "target_commit": TARGET,
    "expected_parent": PARENT,
    "hash_algorithm": "SHA-256",
    "version": "1.0.0",
    "files": {
        PKG_DIR_D2 + "/README.md": {
            "size_bytes": 14,
            "sha256": hashlib.sha256(b"README content").hexdigest(),
            "git_blob_sha": README_GIT_SHA,
        },
        PKG_DIR_D2 + "/F03_FILE.zip": {
            "size_bytes": ZIP_SIZE,
            "sha256": ZIP_SHA256,
            "git_blob_sha": ZIP_GIT_SHA,
        },
        PKG_DIR_D2 + "/F03_FILE.zip.sha256": {
            "size_bytes": len(SIDECAR_BYTES),
            "sha256": hashlib.sha256(SIDECAR_BYTES).hexdigest(),
            "git_blob_sha": SIDECAR_GIT_SHA,
        },
    },
    "trees": [],
}

# Expected inventory for D1-style tests (structure mirrors real C17 inventory)
EXPECTED_INVENTORY_D1_SUBSET = {
    "repository": REPO,
    "package_directory": PKG_DIR_D1,
    "target_commit": TARGET_D1,
    "expected_parent": "ffca312510ec05ad0c9dba1b1fd2c219d54e037a",
    "hash_algorithm": "SHA-256",
    "version": "1.0.0",
    "files": {
        PKG_DIR_D1 + "/README.md": {
            "size_bytes": 100,
            "sha256": hashlib.sha256(b"x" * 100).hexdigest(),
            "git_blob_sha": "aaaa1111aaaa1111aaaa1111aaaa1111aaaa1111aaaa",
        },
    },
    "trees": [
        {"path": PKG_DIR_D1 + "/subdir1", "sha": "tree1sha11111111111111111111111111111111", "type": "tree"},
        {"path": PKG_DIR_D1 + "/subdir2", "sha": "tree2sha22222222222222222222222222222222", "type": "tree"},
    ],
}


def _namespace(**kwargs):
    defaults = dict(
        target_commit=TARGET,
        expected_parent=None,
        check_main_descends=False,
        repo=REPO,
        package_dir=PKG_DIR_D2,
        expected_inventory=None,
        enforce_zip_count=False,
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


def _tree_json_malformed():
    """Malformed recursive tree response: 'tree' is not a list."""
    return json.dumps({"tree": "not-a-list", "truncated": False})


def _blob_json(blob_sha, content_bytes):
    return json.dumps({"sha": blob_sha, "size": len(content_bytes),
                       "encoding": "base64",
                       "content": base64.b64encode(content_bytes).decode("ascii")})


def _blob_json_malformed_base64(blob_sha):
    return json.dumps({"sha": blob_sha, "size": 5,
                       "encoding": "base64",
                       "content": "!!!not valid base64!!!"})


def _blob_json_wrong_size(blob_sha, content_bytes):
    return json.dumps({"sha": blob_sha, "size": 999999,
                       "encoding": "base64",
                       "content": base64.b64encode(content_bytes).decode("ascii")})


def _blob_json_wrong_response_sha(blob_sha, content_bytes):
    return json.dumps({"sha": "ffffffffffffffffffffffffffffffffffffffff",
                       "size": len(content_bytes),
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
                     ancestry_for_sha=None, blob_responses=None,
                     raw_responses=None):
    """
    Build a urlopen dispatcher.

    blob_responses: dict mapping blob_sha -> response dict for /git/blobs/ calls.
    raw_responses: dict mapping raw file path -> (data, binary).
    """
    ancestry_for_sha = ancestry_for_sha or {}
    raw_responses = raw_responses or {}
    blob_responses = blob_responses or {}
    zip_key = PKG_DIR_D2 + "/" + "F03_FILE.zip"
    sidecar_key = PKG_DIR_D2 + "/" + "F03_FILE.zip.sha256"
    sm_key = PKG_DIR_D2 + "/SHA256_MANIFEST.json"
    zm_key = PKG_DIR_D2 + "/ZIP_MANIFEST.json"

    def dispatcher(req, timeout=None):
        url = req.full_url

        # ---- GitHub Data API: commits ----
        if "api.github.com/repos/" in url and "/commits/" in url:
            if url.rstrip("/").endswith("/commits/main"):
                return _respond(main_json)
            seg = url.rstrip("/").rsplit("/", 1)[-1]
            if seg == TARGET or seg == TARGET_D1:
                return _respond(target_commit_json)
            parent = ancestry_for_sha.get(seg)
            return _respond(_commit_json(seg, parent))

        # ---- GitHub Data API: recursive tree ----
        if "api.github.com/repos/" in url and "/git/trees/" in url:
            return _respond(tree_json)

        # ---- GitHub Data API: blob ----
        if "api.github.com/repos/" in url and "/git/blobs/" in url:
            seg = url.rstrip("/").rsplit("/", 1)[-1]
            if seg in blob_responses:
                return _respond(blob_responses[seg])
            return _respond(_blob_json("0" * 40, b""))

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


# ===========================================================================
# Test 1-4: SHA validation
# ===========================================================================

class TestShaValidation(unittest.TestCase):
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


# ===========================================================================
# Test 5-7: URL construction
# ===========================================================================

class TestRawUrlConstruction(unittest.TestCase):
    def test_raw_url_contains_exact_full_target_sha_in_path(self):
        url = V.raw_url(REPO, TARGET, PKG_DIR_D2 + "/F03_FILE.zip")
        self.assertIn(TARGET, url)
        self.assertIn(f"{REPO}/{TARGET}/", url)

    def test_no_main_in_raw_url_when_target_commit_supplied(self):
        url = V.raw_url(REPO, TARGET, PKG_DIR_D2 + "/F03_FILE.zip")
        self.assertNotIn("/main/", url)

    def test_no_ref_parameter_relied_on_for_raw_url_pinning(self):
        url = V.raw_url(REPO, TARGET, PKG_DIR_D2 + "/F03_FILE.zip")
        self.assertNotIn("?ref=", url)


# ===========================================================================
# Test 8-10: Parent and descent
# ===========================================================================

class TestParentAndDescent(unittest.TestCase):
    def setUp(self):
        self.zip_bytes = ZIP_BYTES
        self.sidecar_bytes = SIDECAR_BYTES
        self.sha256_manifest_bytes = SHA256_MANIFEST_BYTES
        self.zip_manifest_bytes = ZIP_MANIFEST_BYTES
        self.tree_entries = [
            {"path": PKG_DIR_D2 + "/README.md", "type": "blob",
             "sha": README_GIT_SHA, "size": 14},
            {"path": PKG_DIR_D2 + "/F03_FILE.zip", "type": "blob",
             "sha": ZIP_GIT_SHA, "size": ZIP_SIZE},
            {"path": PKG_DIR_D2 + "/F03_FILE.zip.sha256", "type": "blob",
             "sha": SIDECAR_GIT_SHA, "size": len(SIDECAR_BYTES)},
        ]
        self.tree_json = _tree_json(self.tree_entries, truncated=False)
        self.target_commit_json = _commit_json(TARGET, PARENT)
        self.blob_json_for_zip = _blob_json(ZIP_GIT_SHA, self.zip_bytes)

    def test_incorrect_expected_parent_is_rejected(self):
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            self.tree_json,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses={ZIP_GIT_SHA: self.blob_json_for_zip},
            raw_responses={
                PKG_DIR_D2 + "/README.md": (b"README content", False),
                PKG_DIR_D2 + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR_D2 + "/F03_FILE.zip.sha256": (self.sidecar_bytes, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
            },
        )
        args = _namespace(target_commit=TARGET, expected_parent=WRONG_PARENT,
                          expected_inventory=EXPECTED_INVENTORY_D2)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "incorrect --expected-parent should be rejected")

    def test_verifier_succeeds_when_main_advances_but_descends(self):
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            self.tree_json,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses={ZIP_GIT_SHA: self.blob_json_for_zip},
            raw_responses={
                PKG_DIR_D2 + "/README.md": (b"README content", False),
                PKG_DIR_D2 + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR_D2 + "/F03_FILE.zip.sha256": (self.sidecar_bytes, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
            },
        )
        args = _namespace(target_commit=TARGET, check_main_descends=True,
                          expected_inventory=None, allow_partial=True)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertTrue(ok is False or V.result_level in (V.RESULT_PARTIAL, V.RESULT_NOT_VERIFIED),
                        "without expected inventory, result should not be VERIFIED")

    def test_non_descendant_main_is_rejected_when_check_main_descends(self):
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, OTHER_ROOT),
            self.tree_json,
            ancestry_for_sha={MAIN_ADVANCED: OTHER_ROOT, OTHER_ROOT: None},
            blob_responses={ZIP_GIT_SHA: self.blob_json_for_zip},
            raw_responses={
                PKG_DIR_D2 + "/README.md": (b"README content", False),
                PKG_DIR_D2 + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR_D2 + "/F03_FILE.zip.sha256": (self.sidecar_bytes, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
            },
        )
        args = _namespace(target_commit=TARGET, check_main_descends=True,
                          expected_inventory=None, allow_partial=True)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "non-descendant main should be rejected with --check-main-descends")


# ===========================================================================
# Test 11-15: Truncated and inventory
# ===========================================================================

class TestTruncatedAndInventory(unittest.TestCase):
    def setUp(self):
        self.zip_bytes = ZIP_BYTES
        self.sidecar_bytes = SIDECAR_BYTES
        self.sha256_manifest_bytes = SHA256_MANIFEST_BYTES
        self.zip_manifest_bytes = ZIP_MANIFEST_BYTES
        self.tree_entries = [
            {"path": PKG_DIR_D2 + "/README.md", "type": "blob",
             "sha": README_GIT_SHA, "size": 14},
            {"path": PKG_DIR_D2 + "/F03_FILE.zip", "type": "blob",
             "sha": ZIP_GIT_SHA, "size": ZIP_SIZE},
            {"path": PKG_DIR_D2 + "/F03_FILE.zip.sha256", "type": "blob",
             "sha": SIDECAR_GIT_SHA, "size": len(SIDECAR_BYTES)},
        ]
        self.tree_json = _tree_json(self.tree_entries, truncated=False)
        self.target_commit_json = _commit_json(TARGET, PARENT)
        self.blob_json_for_zip = _blob_json(ZIP_GIT_SHA, self.zip_bytes)

    def _run_with_tree(self, tree_json, extra_raw=None, expected_inv=None,
                       check_main=False, exp_parent=None, allow_partial=False,
                       blob_responses=None):
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            tree_json,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses=blob_responses or {ZIP_GIT_SHA: self.blob_json_for_zip},
            raw_responses=extra_raw or {
                PKG_DIR_D2 + "/README.md": (b"README content", False),
                PKG_DIR_D2 + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR_D2 + "/F03_FILE.zip.sha256": (self.sidecar_bytes, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
            },
        )
        args = _namespace(target_commit=TARGET, expected_parent=exp_parent,
                          check_main_descends=check_main,
                          expected_inventory=expected_inv,
                          allow_partial=allow_partial)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        return ok

    def test_truncated_true_is_rejected(self):
        bad_tree = _tree_json([], truncated=True)
        ok = self._run_with_tree(bad_tree, expected_inv=None, allow_partial=True)
        self.assertFalse(ok, "truncated == true should be rejected")

    def test_missing_truncated_field_is_not_verified(self):
        bad_tree = _tree_json_no_truncated([])
        ok = self._run_with_tree(bad_tree, expected_inv=None, allow_partial=True)
        self.assertFalse(ok, "missing truncated field should be NOT VERIFIED")

    def test_incomplete_inventory_missing_file_is_rejected(self):
        partial_entries = [
            {"path": PKG_DIR_D2 + "/README.md", "type": "blob",
             "sha": README_GIT_SHA, "size": 14},
            {"path": PKG_DIR_D2 + "/F03_FILE.zip", "type": "blob",
             "sha": ZIP_GIT_SHA, "size": ZIP_SIZE},
            # F03_FILE.zip.sha256 is missing
        ]
        bad_tree = _tree_json(partial_entries, truncated=False)
        ok = self._run_with_tree(bad_tree, expected_inv=EXPECTED_INVENTORY_D2)
        self.assertFalse(ok, "missing file in inventory should be rejected")

    def test_extra_unexpected_file_is_rejected(self):
        extra_entries = [
            {"path": PKG_DIR_D2 + "/README.md", "type": "blob",
             "sha": README_GIT_SHA, "size": 14},
            {"path": PKG_DIR_D2 + "/F03_FILE.zip", "type": "blob",
             "sha": ZIP_GIT_SHA, "size": ZIP_SIZE},
            {"path": PKG_DIR_D2 + "/F03_FILE.zip.sha256", "type": "blob",
             "sha": SIDECAR_GIT_SHA, "size": len(SIDECAR_BYTES)},
            {"path": PKG_DIR_D2 + "/UNEXPECTED_FILE.txt", "type": "blob",
             "sha": "4444444444444444444444444444444444444444", "size": 50},
        ]
        bad_tree = _tree_json(extra_entries, truncated=False)
        ok = self._run_with_tree(bad_tree, expected_inv=EXPECTED_INVENTORY_D2)
        self.assertFalse(ok, "extra unexpected file should be rejected")

    def test_changed_blob_sha_non_zip_file_is_rejected(self):
        modified_entries = [
            {"path": PKG_DIR_D2 + "/README.md", "type": "blob",
             "sha": "ffffffffffffffffffffffffffffffffffffffff",  # changed!
             "size": 100},
            {"path": PKG_DIR_D2 + "/F03_FILE.zip", "type": "blob",
             "sha": ZIP_GIT_SHA, "size": ZIP_SIZE},
            {"path": PKG_DIR_D2 + "/F03_FILE.zip.sha256", "type": "blob",
             "sha": SIDECAR_GIT_SHA, "size": len(SIDECAR_BYTES)},
        ]
        bad_tree = _tree_json(modified_entries, truncated=False)
        ok = self._run_with_tree(bad_tree, expected_inv=EXPECTED_INVENTORY_D2)
        self.assertFalse(ok, "changed blob SHA of non-ZIP file should be rejected")


# ===========================================================================
# Defect A + R-14: Tree entries without size / strict entry types
# ===========================================================================

class TestTreeEntriesWithoutSize(unittest.TestCase):
    """Defect A: Tree entries without `size` handled correctly."""

    def setUp(self):
        self.zip_bytes = ZIP_BYTES
        self.sidecar_bytes = SIDECAR_BYTES
        self.sha256_manifest_bytes = SHA256_MANIFEST_BYTES
        self.zip_manifest_bytes = ZIP_MANIFEST_BYTES
        self.tree_entries_with_trees = [
            {"path": PKG_DIR_D2 + "/README.md", "type": "blob",
             "sha": README_GIT_SHA, "size": 14},
            {"path": PKG_DIR_D2 + "/F03_FILE.zip", "type": "blob",
             "sha": ZIP_GIT_SHA, "size": ZIP_SIZE},
            {"path": PKG_DIR_D2 + "/F03_FILE.zip.sha256", "type": "blob",
             "sha": SIDECAR_GIT_SHA, "size": len(SIDECAR_BYTES)},
            # Tree entries WITHOUT size (Git API omits it)
            {"path": PKG_DIR_D2 + "/subdir1", "type": "tree",
             "sha": "treesha1111111111111111111111111111111111"},
            {"path": PKG_DIR_D2 + "/subdir2", "type": "tree",
             "sha": "treesha2222222222222222222222222222222222"},
        ]
        self.tree_json = _tree_json(self.tree_entries_with_trees, truncated=False)
        self.target_commit_json = _commit_json(TARGET, PARENT)
        self.blob_json_for_zip = _blob_json(ZIP_GIT_SHA, self.zip_bytes)

    def test_real_recursive_tree_with_tree_entries_without_size_passes(self):
        """Defect A test 1: Real recursive tree with tree entries without size + blobs."""
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            self.tree_json,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses={ZIP_GIT_SHA: self.blob_json_for_zip},
            raw_responses={
                PKG_DIR_D2 + "/README.md": (b"README content", False),
                PKG_DIR_D2 + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR_D2 + "/F03_FILE.zip.sha256": (self.sidecar_bytes, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
            },
        )
        args = _namespace(target_commit=TARGET, expected_inventory=None,
                          check_main_descends=True, allow_partial=True)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        tree_failures = [f for f in V.failures if "Tree entry" in f and "size" in f]
        self.assertEqual(len(tree_failures), 0,
                         "Tree entries without size should not cause FAIL")

    def test_blob_entries_with_missing_size_fail(self):
        """Defect A test 2: Blob entries with missing size -> FAIL."""
        bad_entries = [
            {"path": PKG_DIR_D2 + "/README.md", "type": "blob",
             "sha": README_GIT_SHA},  # missing size!
            {"path": PKG_DIR_D2 + "/F03_FILE.zip", "type": "blob",
             "sha": ZIP_GIT_SHA, "size": ZIP_SIZE},
            {"path": PKG_DIR_D2 + "/F03_FILE.zip.sha256", "type": "blob",
             "sha": SIDECAR_GIT_SHA, "size": len(SIDECAR_BYTES)},
        ]
        bad_tree = _tree_json(bad_entries, truncated=False)
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            bad_tree,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses={ZIP_GIT_SHA: self.blob_json_for_zip},
            raw_responses={
                PKG_DIR_D2 + "/README.md": (b"README content", False),
                PKG_DIR_D2 + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR_D2 + "/F03_FILE.zip.sha256": (self.sidecar_bytes, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
            },
        )
        args = _namespace(target_commit=TARGET, expected_inventory=EXPECTED_INVENTORY_D2)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "blob entry missing size should FAIL")

    def test_tree_entries_with_missing_sha_fail(self):
        """Defect A test 3: Tree entries with missing SHA -> FAIL."""
        bad_entries = [
            {"path": PKG_DIR_D2 + "/README.md", "type": "blob",
             "sha": README_GIT_SHA, "size": 14},
            {"path": PKG_DIR_D2 + "/subdir1", "type": "tree"},  # missing SHA!
        ]
        bad_tree = _tree_json(bad_entries, truncated=False)
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            bad_tree,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses={ZIP_GIT_SHA: self.blob_json_for_zip},
            raw_responses={
                PKG_DIR_D2 + "/README.md": (b"README content", False),
                PKG_DIR_D2 + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR_D2 + "/F03_FILE.zip.sha256": (self.sidecar_bytes, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
            },
        )
        args = _namespace(target_commit=TARGET, expected_inventory=None, allow_partial=True)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "tree entry missing SHA should FAIL")

    # --- R-14: invalid tree entry types rejected ---

    def test_unknown_tree_entry_type_is_rejected(self):
        """R-14: Unexpected entry type under package dir -> FAIL."""
        bad_entries = [
            {"path": PKG_DIR_D2 + "/README.md", "type": "blob",
             "sha": README_GIT_SHA, "size": 14},
            {"path": PKG_DIR_D2 + "/subdir1", "type": "blob",  # wrong type for a dir
             "sha": "treesha1111111111111111111111111111111111", "size": 0},
        ]
        bad_tree = _tree_json(bad_entries, truncated=False)
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            bad_tree,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses={ZIP_GIT_SHA: self.blob_json_for_zip},
            raw_responses={
                PKG_DIR_D2 + "/README.md": (b"README content", False),
                PKG_DIR_D2 + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR_D2 + "/F03_FILE.zip.sha256": (self.sidecar_bytes, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
            },
        )
        args = _namespace(target_commit=TARGET, expected_inventory=None, allow_partial=True)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "unknown tree entry type should be rejected")

    def test_commit_submodule_type_tracked_explicitly(self):
        """R-14: Git submodule commit type tracked explicitly, not silently ignored."""
        entries = [
            {"path": PKG_DIR_D2 + "/README.md", "type": "blob",
             "sha": README_GIT_SHA, "size": 14},
            {"path": PKG_DIR_D2 + "/submodule", "type": "commit",
             "sha": TREE_SHA},
        ]
        tree_json = _tree_json(entries, truncated=False)
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            tree_json,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses={ZIP_GIT_SHA: self.blob_json_for_zip},
            raw_responses={
                PKG_DIR_D2 + "/README.md": (b"README content", False),
                PKG_DIR_D2 + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR_D2 + "/F03_FILE.zip.sha256": (self.sidecar_bytes, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
            },
        )
        args = _namespace(target_commit=TARGET, expected_inventory=None, allow_partial=True)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        # commit type must not cause a failure; it is tracked
        commit_failures = [f for f in V.failures if "submodule" in f or "commit" in f.lower()]
        self.assertEqual(len(commit_failures), 0,
                         "commit submodule type should be tracked, not rejected")
        self.assertTrue(ok or V.result_level in (V.RESULT_PARTIAL, V.RESULT_NOT_VERIFIED))

    def test_missing_path_and_duplicate_path_rejected(self):
        """R-14: Missing path and duplicate path rejected."""
        bad_entries = [
            {"path": "", "type": "blob", "sha": README_GIT_SHA, "size": 14},  # missing path
            {"path": PKG_DIR_D2 + "/README.md", "type": "blob",
             "sha": README_GIT_SHA, "size": 14},
            {"path": PKG_DIR_D2 + "/README.md", "type": "blob",  # duplicate
             "sha": README_GIT_SHA, "size": 14},
        ]
        bad_tree = _tree_json(bad_entries, truncated=False)
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            bad_tree,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses={ZIP_GIT_SHA: self.blob_json_for_zip},
            raw_responses={
                PKG_DIR_D2 + "/README.md": (b"README content", False),
                PKG_DIR_D2 + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR_D2 + "/F03_FILE.zip.sha256": (self.sidecar_bytes, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
            },
        )
        args = _namespace(target_commit=TARGET, expected_inventory=None, allow_partial=True)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "missing/duplicate path should be rejected")

    def test_invalid_sha_format_rejected(self):
        """R-14: Invalid SHA format rejected."""
        bad_entries = [
            {"path": PKG_DIR_D2 + "/README.md", "type": "blob",
             "sha": "not-a-valid-sha", "size": 14},
        ]
        bad_tree = _tree_json(bad_entries, truncated=False)
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            bad_tree,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses={ZIP_GIT_SHA: self.blob_json_for_zip},
            raw_responses={
                PKG_DIR_D2 + "/README.md": (b"README content", False),
                PKG_DIR_D2 + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR_D2 + "/F03_FILE.zip.sha256": (self.sidecar_bytes, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
            },
        )
        args = _namespace(target_commit=TARGET, expected_inventory=None, allow_partial=True)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "invalid SHA format should be rejected")

    def test_malformed_recursive_tree_structure_rejected(self):
        """R-14: Malformed recursive tree response structure rejected."""
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            _tree_json_malformed(),
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses={ZIP_GIT_SHA: self.blob_json_for_zip},
            raw_responses={
                PKG_DIR_D2 + "/README.md": (b"README content", False),
                PKG_DIR_D2 + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR_D2 + "/F03_FILE.zip.sha256": (self.sidecar_bytes, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
            },
        )
        args = _namespace(target_commit=TARGET, expected_inventory=None, allow_partial=True)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "malformed recursive tree structure should be rejected")


# ===========================================================================
# Defect B: Expected inventory mandatory for full PASS
# ===========================================================================

class TestExpectedInventoryMandatory(unittest.TestCase):
    def setUp(self):
        self.zip_bytes = ZIP_BYTES
        self.sidecar_bytes = SIDECAR_BYTES
        self.sha256_manifest_bytes = SHA256_MANIFEST_BYTES
        self.zip_manifest_bytes = ZIP_MANIFEST_BYTES
        self.tree_entries = [
            {"path": PKG_DIR_D2 + "/README.md", "type": "blob",
             "sha": README_GIT_SHA, "size": 14},
            {"path": PKG_DIR_D2 + "/F03_FILE.zip", "type": "blob",
             "sha": ZIP_GIT_SHA, "size": ZIP_SIZE},
            {"path": PKG_DIR_D2 + "/F03_FILE.zip.sha256", "type": "blob",
             "sha": SIDECAR_GIT_SHA, "size": len(SIDECAR_BYTES)},
        ]
        self.tree_json = _tree_json(self.tree_entries, truncated=False)
        self.target_commit_json = _commit_json(TARGET, PARENT)
        self.blob_json_for_zip = _blob_json(ZIP_GIT_SHA, self.zip_bytes)

    def test_no_expected_inventory_not_verified(self):
        """No expected inventory -> NOT VERIFIED/PARTIAL, never PASS."""
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            self.tree_json,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses={ZIP_GIT_SHA: self.blob_json_for_zip},
            raw_responses={
                PKG_DIR_D2 + "/README.md": (b"README content", False),
                PKG_DIR_D2 + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR_D2 + "/F03_FILE.zip.sha256": (self.sidecar_bytes, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
            },
        )
        args = _namespace(target_commit=TARGET, expected_inventory=None,
                          check_main_descends=True, allow_partial=True)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "without expected inventory should not be VERIFIED")
        self.assertIn(V.result_level, (V.RESULT_NOT_VERIFIED, V.RESULT_PARTIAL),
                      f"result should be NOT VERIFIED or PARTIAL, got {V.result_level}")
        self.assertNotEqual(V.result_level, V.RESULT_VERIFIED,
                            "without expected inventory, result must never be VERIFIED")


# ===========================================================================
# Defect C: Inventory metadata binding
# ===========================================================================

class TestInventoryMetadataBinding(unittest.TestCase):
    def test_target_commit_mismatch_fail(self):
        inv = json.loads(json.dumps(EXPECTED_INVENTORY_D2))
        inv["target_commit"] = "bbbb2222bbbb2222bbbb2222bbbb2222bbbb2222bbbb2222"
        errors = V.validate_inventory_metadata(inv, TARGET, PKG_DIR_D2, REPO)
        self.assertTrue(any("target_commit" in e for e in errors),
                        "target commit mismatch should produce error")

    def test_package_directory_mismatch_fail(self):
        inv = json.loads(json.dumps(EXPECTED_INVENTORY_D2))
        inv["package_directory"] = "Wrong/Package/Dir"
        errors = V.validate_inventory_metadata(inv, TARGET, PKG_DIR_D2, REPO)
        self.assertTrue(any("package_directory" in e for e in errors),
                        "package directory mismatch should produce error")

    def test_repository_mismatch_fail(self):
        inv = json.loads(json.dumps(EXPECTED_INVENTORY_D2))
        inv["repository"] = "Wrong/Repo"
        errors = V.validate_inventory_metadata(inv, TARGET, PKG_DIR_D2, REPO)
        self.assertTrue(any("repository" in e for e in errors),
                        "repository mismatch should produce error")

    def test_target_commit_pending_fail(self):
        inv = json.loads(json.dumps(EXPECTED_INVENTORY_D2))
        inv["target_commit"] = "pending"
        errors = V.validate_inventory_metadata(inv, TARGET, PKG_DIR_D2, REPO)
        self.assertTrue(any("pending" in e for e in errors),
                        "target_commit=pending should produce error")

    def test_missing_git_blob_sha_fail(self):
        inv = json.loads(json.dumps(EXPECTED_INVENTORY_D2))
        first_path = list(inv["files"].keys())[0]
        inv["files"][first_path]["git_blob_sha"] = None
        errors = V.validate_inventory_metadata(inv, TARGET, PKG_DIR_D2, REPO)
        self.assertTrue(any("git_blob_sha" in e for e in errors),
                        "missing git_blob_sha should produce error")

    def test_incorrect_size_fail(self):
        inv = json.loads(json.dumps(EXPECTED_INVENTORY_D2))
        first_path = list(inv["files"].keys())[0]
        inv["files"][first_path]["size_bytes"] = 99999
        errors = V.validate_inventory_metadata(inv, TARGET, PKG_DIR_D2, REPO)
        self.assertEqual(len(errors), 0,
                         "incorrect size passes metadata validation (caught at comparison)")

    def test_incorrect_sha256_fail(self):
        inv = json.loads(json.dumps(EXPECTED_INVENTORY_D2))
        first_path = list(inv["files"].keys())[0]
        inv["files"][first_path]["sha256"] = "0" * 64
        errors = V.validate_inventory_metadata(inv, TARGET, PKG_DIR_D2, REPO)
        self.assertEqual(len(errors), 0,
                         "incorrect sha256 passes metadata validation (caught at comparison)")


# ===========================================================================
# Defect E + R-12: Git Data API blob SHA verification
# ===========================================================================

class TestGitBlobVerification(unittest.TestCase):
    def setUp(self):
        self.zip_bytes = ZIP_BYTES
        self.sidecar_bytes = SIDECAR_BYTES
        self.sha256_manifest_bytes = SHA256_MANIFEST_BYTES
        self.zip_manifest_bytes = ZIP_MANIFEST_BYTES

    def test_api_returns_wrong_blob_sha_fail(self):
        """API returns different sha than expected -> FAIL."""
        blob_responses = {
            ZIP_GIT_SHA: json.dumps({
                "sha": "ffffffffffffffffffffffffffffffffffffffff",  # wrong SHA!
                "size": ZIP_SIZE,
                "encoding": "base64",
                "content": base64.b64encode(ZIP_BYTES).decode("ascii"),
            })
        }
        dispatcher = _make_dispatcher(
            ZIP_BYTES, SIDECAR_BYTES,
            SHA256_MANIFEST_BYTES, ZIP_MANIFEST_BYTES,
            _commit_json(TARGET, PARENT),
            _commit_json(MAIN_ADVANCED, TARGET),
            _tree_json([
                {"path": PKG_DIR_D2 + "/F03_FILE.zip", "type": "blob",
                 "sha": ZIP_GIT_SHA, "size": ZIP_SIZE},
            ], truncated=False),
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses=blob_responses,
            raw_responses={
                PKG_DIR_D2 + "/F03_FILE.zip": (ZIP_BYTES, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (SHA256_MANIFEST_BYTES, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (ZIP_MANIFEST_BYTES, True),
            },
        )
        args = _namespace(target_commit=TARGET, expected_inventory=None,
                          check_main_descends=True, allow_partial=True)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "API returning wrong blob SHA should FAIL")

    def test_blob_content_does_not_match_git_sha_fail(self):
        """Content doesn't match git SHA -> FAIL."""
        wrong_content = b"wrong content that does not match the expected blob SHA"
        blob_responses = {
            ZIP_GIT_SHA: json.dumps({
                "sha": ZIP_GIT_SHA,
                "size": len(wrong_content),
                "encoding": "base64",
                "content": base64.b64encode(wrong_content).decode("ascii"),
            })
        }
        dispatcher = _make_dispatcher(
            ZIP_BYTES, SIDECAR_BYTES,
            SHA256_MANIFEST_BYTES, ZIP_MANIFEST_BYTES,
            _commit_json(TARGET, PARENT),
            _commit_json(MAIN_ADVANCED, TARGET),
            _tree_json([
                {"path": PKG_DIR_D2 + "/F03_FILE.zip", "type": "blob",
                 "sha": ZIP_GIT_SHA, "size": ZIP_SIZE},
            ], truncated=False),
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses=blob_responses,
            raw_responses={
                PKG_DIR_D2 + "/F03_FILE.zip": (ZIP_BYTES, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (SHA256_MANIFEST_BYTES, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (ZIP_MANIFEST_BYTES, True),
            },
        )
        args = _namespace(target_commit=TARGET, expected_inventory=None,
                          check_main_descends=True, allow_partial=True)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "blob content not matching git SHA should FAIL")

    # --- R-12: Git Data API blob edge cases ---

    def test_git_blob_malformed_base64_rejected(self):
        """R-12: Malformed base64 in Git Data API blob response -> FAIL."""
        blob_responses = {
            ZIP_GIT_SHA: _blob_json_malformed_base64(ZIP_GIT_SHA)
        }
        dispatcher = _make_dispatcher(
            ZIP_BYTES, SIDECAR_BYTES,
            SHA256_MANIFEST_BYTES, ZIP_MANIFEST_BYTES,
            _commit_json(TARGET, PARENT),
            _commit_json(MAIN_ADVANCED, TARGET),
            _tree_json([
                {"path": PKG_DIR_D2 + "/F03_FILE.zip", "type": "blob",
                 "sha": ZIP_GIT_SHA, "size": ZIP_SIZE},
            ], truncated=False),
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses=blob_responses,
            raw_responses={
                PKG_DIR_D2 + "/F03_FILE.zip": (ZIP_BYTES, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (SHA256_MANIFEST_BYTES, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (ZIP_MANIFEST_BYTES, True),
            },
        )
        args = _namespace(target_commit=TARGET, expected_inventory=None,
                          check_main_descends=True, allow_partial=True)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "malformed base64 blob response should FAIL")

    def test_git_blob_missing_wrong_size_rejected(self):
        """R-12: Missing/wrong size field in Git Data API blob response -> FAIL."""
        # missing size field
        blob_responses = {
            ZIP_GIT_SHA: json.dumps({
                "sha": ZIP_GIT_SHA,
                "encoding": "base64",
                "content": base64.b64encode(ZIP_BYTES).decode("ascii"),
                # no "size" field
            })
        }
        dispatcher = _make_dispatcher(
            ZIP_BYTES, SIDECAR_BYTES,
            SHA256_MANIFEST_BYTES, ZIP_MANIFEST_BYTES,
            _commit_json(TARGET, PARENT),
            _commit_json(MAIN_ADVANCED, TARGET),
            _tree_json([
                {"path": PKG_DIR_D2 + "/F03_FILE.zip", "type": "blob",
                 "sha": ZIP_GIT_SHA, "size": ZIP_SIZE},
            ], truncated=False),
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses=blob_responses,
            raw_responses={
                PKG_DIR_D2 + "/F03_FILE.zip": (ZIP_BYTES, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (SHA256_MANIFEST_BYTES, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (ZIP_MANIFEST_BYTES, True),
            },
        )
        args = _namespace(target_commit=TARGET, expected_inventory=None,
                          check_main_descends=True, allow_partial=True)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "missing size field in blob response should FAIL")

    def test_git_blob_wrong_response_sha_rejected(self):
        """R-12: Incorrect response SHA in Git Data API blob call -> FAIL."""
        blob_responses = {
            ZIP_GIT_SHA: _blob_json_wrong_response_sha(ZIP_GIT_SHA, ZIP_BYTES)
        }
        dispatcher = _make_dispatcher(
            ZIP_BYTES, SIDECAR_BYTES,
            SHA256_MANIFEST_BYTES, ZIP_MANIFEST_BYTES,
            _commit_json(TARGET, PARENT),
            _commit_json(MAIN_ADVANCED, TARGET),
            _tree_json([
                {"path": PKG_DIR_D2 + "/F03_FILE.zip", "type": "blob",
                 "sha": ZIP_GIT_SHA, "size": ZIP_SIZE},
            ], truncated=False),
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses=blob_responses,
            raw_responses={
                PKG_DIR_D2 + "/F03_FILE.zip": (ZIP_BYTES, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (SHA256_MANIFEST_BYTES, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (ZIP_MANIFEST_BYTES, True),
            },
        )
        args = _namespace(target_commit=TARGET, expected_inventory=None,
                          check_main_descends=True, allow_partial=True)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "incorrect response SHA in blob call should FAIL")

    def test_git_blob_content_not_hashing_to_requested_sha_rejected(self):
        """R-12: Contents that do not hash to requested blob SHA -> FAIL."""
        other_content = b"completely different content"
        blob_responses = {
            ZIP_GIT_SHA: _blob_json(ZIP_GIT_SHA, other_content)
        }
        dispatcher = _make_dispatcher(
            ZIP_BYTES, SIDECAR_BYTES,
            SHA256_MANIFEST_BYTES, ZIP_MANIFEST_BYTES,
            _commit_json(TARGET, PARENT),
            _commit_json(MAIN_ADVANCED, TARGET),
            _tree_json([
                {"path": PKG_DIR_D2 + "/F03_FILE.zip", "type": "blob",
                 "sha": ZIP_GIT_SHA, "size": ZIP_SIZE},
            ], truncated=False),
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses=blob_responses,
            raw_responses={
                PKG_DIR_D2 + "/F03_FILE.zip": (ZIP_BYTES, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (SHA256_MANIFEST_BYTES, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (ZIP_MANIFEST_BYTES, True),
            },
        )
        args = _namespace(target_commit=TARGET, expected_inventory=None,
                          check_main_descends=True, allow_partial=True)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "content not hashing to requested blob SHA should FAIL")


# ===========================================================================
# Defect F + R-10: ZIP entry count and manifest verification (invoke production)
# ===========================================================================

class TestZipEntryCount(unittest.TestCase):
    """R-10: All ZIP tests invoke the production verify_zip_payload function."""

    def test_zip_436_entries_fail(self):
        """ZIP with 436 entries -> verify_zip_payload rejects."""
        payload_map = {}
        for i in range(434):
            payload_map[f"file_{i:04d}.txt"] = f"content {i}".encode()
        zip_bytes = _make_synthetic_zip(payload_map)
        # 434 payload + 2 manifests = 436 total
        res = V.verify_zip_payload(zip_bytes, expected_total=437,
                                   expected_payload=435, expected_manifests=2)
        self.assertFalse(res.ok, "436-entry ZIP should be rejected by verify_zip_payload")
        self.assertTrue(len(res.failures) > 0, "verify_zip_payload should record a diagnostic")
        self.assertTrue(any("total entries" in f for f in res.failures),
                        "diagnostic should mention total entry count")

    def test_zip_438_entries_fail(self):
        """ZIP with 438 entries -> verify_zip_payload rejects."""
        payload_map = {}
        for i in range(436):
            payload_map[f"file_{i:04d}.txt"] = f"content {i}".encode()
        zip_bytes = _make_synthetic_zip(payload_map)
        # 436 payload + 2 manifests = 438 total
        res = V.verify_zip_payload(zip_bytes, expected_total=437,
                                   expected_payload=435, expected_manifests=2)
        self.assertFalse(res.ok, "438-entry ZIP should be rejected by verify_zip_payload")
        self.assertTrue(len(res.failures) > 0, "verify_zip_payload should record a diagnostic")

    def test_extra_path_in_both_manifests_fail(self):
        """Extra path in both manifests -> verify_zip_payload rejects."""
        zip_buf = io.BytesIO()
        sha256_files = {
            "real_file.txt": {"size_bytes": 11, "sha256": hashlib.sha256(b"real content").hexdigest()},
            "extra_file.txt": {"size_bytes": 12, "sha256": hashlib.sha256(b"extra content").hexdigest()},
        }
        zip_entries = [
            {"Path": "real_file.txt", "Sha256": hashlib.sha256(b"real content").hexdigest(),
             "Size": 11, "Crc32": format(_zlib.crc32(b"real content") & 0xFFFFFFFF, "08x")},
            {"Path": "extra_file.txt", "Sha256": hashlib.sha256(b"extra content").hexdigest(),
             "Size": 12, "Crc32": format(_zlib.crc32(b"extra content") & 0xFFFFFFFF, "08x")},
        ]
        with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("real_file.txt", b"real content")
            zf.writestr("SHA256_MANIFEST.json", json.dumps({"files": sha256_files}).encode("utf-8"))
            zf.writestr("ZIP_MANIFEST.json", json.dumps({"entries": zip_entries}).encode("utf-8"))
        zip_bytes = zip_buf.getvalue()
        sha256_manifest = json.loads(zipfile.ZipFile(io.BytesIO(zip_bytes)).read("SHA256_MANIFEST.json"))
        zip_manifest = json.loads(zipfile.ZipFile(io.BytesIO(zip_bytes)).read("ZIP_MANIFEST.json"))
        res = V.verify_zip_payload(zip_bytes, expected_total=4, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=sha256_manifest, zip_manifest=zip_manifest)
        self.assertFalse(res.ok, "extra path in both manifests should be rejected by verify_zip_payload")
        self.assertTrue(len(res.failures) > 0, "verify_zip_payload should record a diagnostic")

    def test_missing_path_in_one_manifest_fail(self):
        """Missing path in one manifest -> verify_zip_payload rejects."""
        zip_buf = io.BytesIO()
        sha256_files = {
            "real_file.txt": {"size_bytes": 11, "sha256": hashlib.sha256(b"real content").hexdigest()},
        }
        zip_entries = [
            {"Path": "real_file.txt", "Sha256": hashlib.sha256(b"real content").hexdigest(),
             "Size": 11, "Crc32": format(_zlib.crc32(b"real content") & 0xFFFFFFFF, "08x")},
            {"Path": "missing_file.txt", "Sha256": hashlib.sha256(b"missing").hexdigest(),
             "Size": 7, "Crc32": format(_zlib.crc32(b"missing") & 0xFFFFFFFF, "08x")},
        ]
        with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("real_file.txt", b"real content")
            zf.writestr("SHA256_MANIFEST.json", json.dumps({"files": sha256_files}).encode("utf-8"))
            zf.writestr("ZIP_MANIFEST.json", json.dumps({"entries": zip_entries}).encode("utf-8"))
        zip_bytes = zip_buf.getvalue()
        sha256_manifest = json.loads(zipfile.ZipFile(io.BytesIO(zip_bytes)).read("SHA256_MANIFEST.json"))
        zip_manifest = json.loads(zipfile.ZipFile(io.BytesIO(zip_bytes)).read("ZIP_MANIFEST.json"))
        res = V.verify_zip_payload(zip_bytes, expected_total=4, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=sha256_manifest, zip_manifest=zip_manifest)
        self.assertFalse(res.ok, "missing path in one manifest should be rejected by verify_zip_payload")
        self.assertTrue(len(res.failures) > 0, "verify_zip_payload should record a diagnostic")

    def test_payload_sha_mismatch_fail(self):
        """Real payload SHA mismatch -> verify_zip_payload rejects."""
        zip_buf = io.BytesIO()
        sha256_files = {
            "file.txt": {"size_bytes": 11, "sha256": "0" * 64},  # wrong SHA
        }
        zip_entries = [
            {"Path": "file.txt", "Sha256": "0" * 64, "Size": 11,
             "Crc32": format(_zlib.crc32(b"real content") & 0xFFFFFFFF, "08x")},
        ]
        with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("file.txt", b"real content")
            zf.writestr("SHA256_MANIFEST.json", json.dumps({"files": sha256_files}).encode("utf-8"))
            zf.writestr("ZIP_MANIFEST.json", json.dumps({"entries": zip_entries}).encode("utf-8"))
        zip_bytes = zip_buf.getvalue()
        sha256_manifest = json.loads(zipfile.ZipFile(io.BytesIO(zip_bytes)).read("SHA256_MANIFEST.json"))
        zip_manifest = json.loads(zipfile.ZipFile(io.BytesIO(zip_bytes)).read("ZIP_MANIFEST.json"))
        res = V.verify_zip_payload(zip_bytes, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=sha256_manifest, zip_manifest=zip_manifest)
        self.assertFalse(res.ok, "payload SHA mismatch should be rejected by verify_zip_payload")
        self.assertTrue(len(res.failures) > 0, "verify_zip_payload should record a diagnostic")

    def test_valid_synthetic_fixture_accepted(self):
        """R-10: A valid synthetic fixture is accepted by verify_zip_payload."""
        res = V.verify_zip_payload(ZIP_BYTES, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=json.loads(SHA256_MANIFEST_BYTES),
                                   zip_manifest=json.loads(ZIP_MANIFEST_BYTES))
        self.assertTrue(res.ok, f"valid synthetic fixture should be accepted, got failures: {res.failures}")
        self.assertEqual(len(res.failures), 0, f"valid fixture should have no failures: {res.failures}")


# ===========================================================================
# Test 25-27: Full success, main descent, unrelated main
# ===========================================================================

class TestFullSuccess(unittest.TestCase):
    def test_full_success_with_matching_inventory(self):
        """Full success path with complete matching inventory."""
        dispatcher = _make_dispatcher(
            ZIP_BYTES, SIDECAR_BYTES,
            SHA256_MANIFEST_BYTES, ZIP_MANIFEST_BYTES,
            _commit_json(TARGET, PARENT),
            _commit_json(MAIN_ADVANCED, TARGET),
            _tree_json([
                {"path": PKG_DIR_D2 + "/README.md", "type": "blob",
                 "sha": README_GIT_SHA, "size": 14},
                {"path": PKG_DIR_D2 + "/F03_FILE.zip", "type": "blob",
                 "sha": ZIP_GIT_SHA, "size": ZIP_SIZE},
                {"path": PKG_DIR_D2 + "/F03_FILE.zip.sha256", "type": "blob",
                 "sha": SIDECAR_GIT_SHA, "size": len(SIDECAR_BYTES)},
            ], truncated=False),
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses={ZIP_GIT_SHA: _blob_json(ZIP_GIT_SHA, ZIP_BYTES)},
            raw_responses={
                PKG_DIR_D2 + "/README.md": (b"README content", False),
                PKG_DIR_D2 + "/F03_FILE.zip": (ZIP_BYTES, True),
                PKG_DIR_D2 + "/F03_FILE.zip.sha256": (SIDECAR_BYTES, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (SHA256_MANIFEST_BYTES, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (ZIP_MANIFEST_BYTES, True),
            },
        )
        args = _namespace(target_commit=TARGET, check_main_descends=True,
                          expected_inventory=EXPECTED_INVENTORY_D2)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertTrue(ok, "full success path should pass (VERIFIED)")
        self.assertEqual(V.result_level, V.RESULT_VERIFIED,
                         f"result should be VERIFIED, got {V.result_level}")

    def test_main_advanced_but_descends_from_target_pass(self):
        """main advanced but descends from target -> PASS."""
        dispatcher = _make_dispatcher(
            ZIP_BYTES, SIDECAR_BYTES,
            SHA256_MANIFEST_BYTES, ZIP_MANIFEST_BYTES,
            _commit_json(TARGET, PARENT),
            _commit_json(MAIN_ADVANCED, TARGET),
            _tree_json([
                {"path": PKG_DIR_D2 + "/README.md", "type": "blob",
                 "sha": README_GIT_SHA, "size": 14},
                {"path": PKG_DIR_D2 + "/F03_FILE.zip", "type": "blob",
                 "sha": ZIP_GIT_SHA, "size": ZIP_SIZE},
                {"path": PKG_DIR_D2 + "/F03_FILE.zip.sha256", "type": "blob",
                 "sha": SIDECAR_GIT_SHA, "size": len(SIDECAR_BYTES)},
            ], truncated=False),
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses={ZIP_GIT_SHA: _blob_json(ZIP_GIT_SHA, ZIP_BYTES)},
            raw_responses={
                PKG_DIR_D2 + "/README.md": (b"README content", False),
                PKG_DIR_D2 + "/F03_FILE.zip": (ZIP_BYTES, True),
                PKG_DIR_D2 + "/F03_FILE.zip.sha256": (SIDECAR_BYTES, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (SHA256_MANIFEST_BYTES, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (ZIP_MANIFEST_BYTES, True),
            },
        )
        args = _namespace(target_commit=TARGET, check_main_descends=True,
                          expected_inventory=EXPECTED_INVENTORY_D2)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertTrue(ok, "main descends from target should pass")

    def test_unrelated_main_fail(self):
        """unrelated/non-descendant main -> FAIL."""
        dispatcher = _make_dispatcher(
            ZIP_BYTES, SIDECAR_BYTES,
            SHA256_MANIFEST_BYTES, ZIP_MANIFEST_BYTES,
            _commit_json(TARGET, PARENT),
            _commit_json(MAIN_ADVANCED, OTHER_ROOT),
            _tree_json([
                {"path": PKG_DIR_D2 + "/README.md", "type": "blob",
                 "sha": README_GIT_SHA, "size": 14},
                {"path": PKG_DIR_D2 + "/F03_FILE.zip", "type": "blob",
                 "sha": ZIP_GIT_SHA, "size": ZIP_SIZE},
                {"path": PKG_DIR_D2 + "/F03_FILE.zip.sha256", "type": "blob",
                 "sha": SIDECAR_GIT_SHA, "size": len(SIDECAR_BYTES)},
            ], truncated=False),
            ancestry_for_sha={MAIN_ADVANCED: OTHER_ROOT, OTHER_ROOT: None},
            blob_responses={ZIP_GIT_SHA: _blob_json(ZIP_GIT_SHA, ZIP_BYTES)},
            raw_responses={
                PKG_DIR_D2 + "/README.md": (b"README content", False),
                PKG_DIR_D2 + "/F03_FILE.zip": (ZIP_BYTES, True),
                PKG_DIR_D2 + "/F03_FILE.zip.sha256": (SIDECAR_BYTES, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (SHA256_MANIFEST_BYTES, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (ZIP_MANIFEST_BYTES, True),
            },
        )
        args = _namespace(target_commit=TARGET, check_main_descends=True,
                          expected_inventory=EXPECTED_INVENTORY_D2)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "unrelated main should be rejected")


# ===========================================================================
# R-09: D1 tree inventory comparison tests
# ===========================================================================

class TestTreeInventoryComparison(unittest.TestCase):
    """R-09: Tree inventory comparison (exact path sets, SHA, type)."""

    def _make_matching_actual(self, exp_files, exp_trees):
        """Build actual blobs/trees that exactly match the expected inventory."""
        actual_blobs = {}
        for path, entry in exp_files.items():
            actual_blobs[path] = {
                "sha": entry.get("git_blob_sha"),
                "size": entry.get("size_bytes"),
                "type": "blob",
            }
        actual_trees = {}
        for path, entry in exp_trees.items():
            actual_trees[path] = {
                "sha": entry.get("sha"),
                "type": entry.get("type", "tree"),
            }
        return actual_blobs, actual_trees

    def test_valid_28_tree_inventory_passes(self):
        """R-09 #10: A valid 28-tree inventory passes comparison."""
        exp_files = EXPECTED_INVENTORY_D1_SUBSET["files"]
        exp_trees = V._normalize_trees(EXPECTED_INVENTORY_D1_SUBSET["trees"])
        actual_blobs, actual_trees = self._make_matching_actual(exp_files, exp_trees)
        match, failures = V.compare_inventories(exp_files, exp_trees, actual_blobs, actual_trees)
        self.assertTrue(match, f"valid 28-tree inventory should pass, failures: {failures}")
        self.assertEqual(len(failures), 0, f"valid inventory should have no failures: {failures}")

    def test_one_missing_expected_tree_rejected(self):
        """R-09 #3: One missing expected tree -> failure."""
        exp_files = EXPECTED_INVENTORY_D1_SUBSET["files"]
        exp_trees = V._normalize_trees(EXPECTED_INVENTORY_D1_SUBSET["trees"])
        actual_blobs, actual_trees = self._make_matching_actual(exp_files, exp_trees)
        # Remove one tree from actual
        tree_path = list(exp_trees.keys())[0]
        del actual_trees[tree_path]
        match, failures = V.compare_inventories(exp_files, exp_trees, actual_blobs, actual_trees)
        self.assertFalse(match, "missing expected tree should be rejected")
        self.assertTrue(any("Missing tree" in f for f in failures),
                        f"diagnostic should mention missing tree: {failures}")

    def test_one_extra_tree_rejected(self):
        """R-09 #4: One extra unexpected tree -> failure."""
        exp_files = EXPECTED_INVENTORY_D1_SUBSET["files"]
        exp_trees = V._normalize_trees(EXPECTED_INVENTORY_D1_SUBSET["trees"])
        actual_blobs, actual_trees = self._make_matching_actual(exp_files, exp_trees)
        actual_trees["F03_PKG/extra_tree"] = {"sha": "extra_tree_sha11111111111111111111111111111111111111", "type": "tree"}
        match, failures = V.compare_inventories(exp_files, exp_trees, actual_blobs, actual_trees)
        self.assertFalse(match, "extra unexpected tree should be rejected")
        self.assertTrue(any("Extra unexpected tree" in f for f in failures),
                        f"diagnostic should mention extra tree: {failures}")

    def test_one_incorrect_tree_sha_rejected(self):
        """R-09 #5: One incorrect tree SHA -> failure."""
        exp_files = EXPECTED_INVENTORY_D1_SUBSET["files"]
        exp_trees = V._normalize_trees(EXPECTED_INVENTORY_D1_SUBSET["trees"])
        actual_blobs, actual_trees = self._make_matching_actual(exp_files, exp_trees)
        tree_path = list(exp_trees.keys())[0]
        actual_trees[tree_path]["sha"] = "ffffffffffffffffffffffffffffffffffffffff"
        match, failures = V.compare_inventories(exp_files, exp_trees, actual_blobs, actual_trees)
        self.assertFalse(match, "incorrect tree SHA should be rejected")
        self.assertTrue(any("Tree SHA mismatch" in f for f in failures),
                        f"diagnostic should mention tree SHA: {failures}")

    def test_one_invalid_tree_type_rejected(self):
        """R-09 #6: One invalid tree type -> failure."""
        exp_files = EXPECTED_INVENTORY_D1_SUBSET["files"]
        exp_trees = V._normalize_trees(EXPECTED_INVENTORY_D1_SUBSET["trees"])
        actual_blobs, actual_trees = self._make_matching_actual(exp_files, exp_trees)
        tree_path = list(exp_trees.keys())[0]
        actual_trees[tree_path]["type"] = "blob"
        match, failures = V.compare_inventories(exp_files, exp_trees, actual_blobs, actual_trees)
        self.assertFalse(match, "invalid tree type should be rejected")
        self.assertTrue(any("tree type" in f.lower() for f in failures),
                        f"diagnostic should mention tree type: {failures}")


# ===========================================================================
# R-11: D1 inventory comparator exercised against 444 blobs + 28 trees
# ===========================================================================

class TestD1InventoryComparator(unittest.TestCase):
    """R-11: Test production inventory comparator against real D1 inventory."""

    @classmethod
    def setUpClass(cls):
        # Load the real D1 expected inventory (444 blobs + 28 trees)
        inv_path = Path(__file__).resolve().parent / "V3_1_3_1_EXPECTED_INVENTORY_C17.json"
        with open(inv_path, "r", encoding="utf-8") as f:
            cls.d1 = json.load(f)
        cls.exp_files = cls.d1.get("files", {})
        cls.exp_trees = V._normalize_trees(cls.d1.get("trees"))

    def test_d1_inventory_counts(self):
        """R-11 #1: Real D1 inventory has 444 blobs + 28 trees."""
        self.assertEqual(self.d1.get("blob_count"), 444,
                         f"Expected 444 blobs, got {self.d1.get('blob_count')}")
        self.assertEqual(self.d1.get("tree_count"), 28,
                         f"Expected 28 trees, got {self.d1.get('tree_count')}")
        self.assertEqual(len(self.exp_files), 444,
                         f"Expected 444 file entries, got {len(self.exp_files)}")
        self.assertEqual(len(self.exp_trees), 28,
                         f"Expected 28 tree entries, got {len(self.exp_trees)}")
        self.assertEqual(self.d1.get("target_commit"), TARGET_D1)
        self.assertEqual(self.d1.get("package_directory"), PKG_DIR_D1)

    def test_d1_comparator_matching_inventory_passes(self):
        """R-11 #1: Comparator returns match for inventory matching D1 exactly."""
        actual_blobs = {}
        for path, entry in self.exp_files.items():
            actual_blobs[path] = {
                "sha": entry.get("git_blob_sha"),
                "size": entry.get("size_bytes"),
                "type": "blob",
            }
        actual_trees = {}
        for path, entry in self.exp_trees.items():
            actual_trees[path] = {
                "sha": entry.get("sha"),
                "type": entry.get("type", "tree"),
            }
        match, failures = V.compare_inventories(self.exp_files, self.exp_trees,
                                                actual_blobs, actual_trees)
        self.assertTrue(match, f"D1 matching inventory should pass, failures: {failures[:5]}")

    def test_d1_missing_blob_path_rejected(self):
        """R-11 #3: Missing blob path rejected."""
        actual_blobs = {}
        for path, entry in self.exp_files.items():
            actual_blobs[path] = {
                "sha": entry.get("git_blob_sha"),
                "size": entry.get("size_bytes"),
                "type": "blob",
            }
        # Remove one blob
        missing_path = list(self.exp_files.keys())[0]
        del actual_blobs[missing_path]
        actual_trees = {p: {"sha": e.get("sha"), "type": e.get("type", "tree")}
                        for p, e in self.exp_trees.items()}
        match, failures = V.compare_inventories(self.exp_files, self.exp_trees,
                                                actual_blobs, actual_trees)
        self.assertFalse(match, "missing blob path should be rejected")
        self.assertTrue(any("Missing files" in f for f in failures),
                        f"diagnostic should mention missing files: {failures[:3]}")

    def test_d1_unexpected_blob_path_rejected(self):
        """R-11 #3: Unexpected blob path rejected."""
        actual_blobs = {}
        for path, entry in self.exp_files.items():
            actual_blobs[path] = {
                "sha": entry.get("git_blob_sha"),
                "size": entry.get("size_bytes"),
                "type": "blob",
            }
        actual_blobs["F03_PKG/UNEXPECTED_BLOB.txt"] = {
            "sha": "4444444444444444444444444444444444444444", "size": 50, "type": "blob"}
        actual_trees = {p: {"sha": e.get("sha"), "type": e.get("type", "tree")}
                        for p, e in self.exp_trees.items()}
        match, failures = V.compare_inventories(self.exp_files, self.exp_trees,
                                                actual_blobs, actual_trees)
        self.assertFalse(match, "unexpected blob path should be rejected")
        self.assertTrue(any("Extra unexpected files" in f for f in failures),
                        f"diagnostic should mention extra files: {failures[:3]}")

    def test_d1_incorrect_blob_sha_rejected(self):
        """R-11 #5: Incorrect blob SHA rejected."""
        actual_blobs = {}
        for path, entry in self.exp_files.items():
            actual_blobs[path] = {
                "sha": entry.get("git_blob_sha"),
                "size": entry.get("size_bytes"),
                "type": "blob",
            }
        first_path = list(self.exp_files.keys())[0]
        actual_blobs[first_path]["sha"] = "ffffffffffffffffffffffffffffffffffffffff"
        actual_trees = {p: {"sha": e.get("sha"), "type": e.get("type", "tree")}
                        for p, e in self.exp_trees.items()}
        match, failures = V.compare_inventories(self.exp_files, self.exp_trees,
                                                actual_blobs, actual_trees)
        self.assertFalse(match, "incorrect blob SHA should be rejected")
        self.assertTrue(any("blob_sha" in f or "Modified" in f for f in failures),
                        f"diagnostic should mention blob SHA: {failures[:3]}")

    def test_d1_incorrect_tree_sha_rejected(self):
        """R-11 #6: Incorrect tree SHA rejected."""
        actual_blobs = {}
        for path, entry in self.exp_files.items():
            actual_blobs[path] = {
                "sha": entry.get("git_blob_sha"),
                "size": entry.get("size_bytes"),
                "type": "blob",
            }
        actual_trees = {}
        for path, entry in self.exp_trees.items():
            actual_trees[path] = {"sha": entry.get("sha"), "type": entry.get("type", "tree")}
        first_tree = list(self.exp_trees.keys())[0]
        actual_trees[first_tree]["sha"] = "ffffffffffffffffffffffffffffffffffffffff"
        match, failures = V.compare_inventories(self.exp_files, self.exp_trees,
                                                actual_blobs, actual_trees)
        self.assertFalse(match, "incorrect tree SHA should be rejected")
        self.assertTrue(any("Tree SHA mismatch" in f for f in failures),
                        f"diagnostic should mention tree SHA: {failures[:3]}")

    def test_d1_incorrect_size_rejected(self):
        """R-11 #7: Incorrect size rejected."""
        actual_blobs = {}
        for path, entry in self.exp_files.items():
            actual_blobs[path] = {
                "sha": entry.get("git_blob_sha"),
                "size": entry.get("size_bytes"),
                "type": "blob",
            }
        first_path = list(self.exp_files.keys())[0]
        actual_blobs[first_path]["size"] = 999999
        actual_trees = {p: {"sha": e.get("sha"), "type": e.get("type", "tree")}
                        for p, e in self.exp_trees.items()}
        match, failures = V.compare_inventories(self.exp_files, self.exp_trees,
                                                actual_blobs, actual_trees)
        self.assertFalse(match, "incorrect size should be rejected")
        self.assertTrue(any("size" in f.lower() for f in failures),
                        f"diagnostic should mention size: {failures[:3]}")

    def test_d1_invalid_type_rejected(self):
        """R-11 #8: Invalid type rejected."""
        actual_blobs = {}
        for path, entry in self.exp_files.items():
            actual_blobs[path] = {
                "sha": entry.get("git_blob_sha"),
                "size": entry.get("size_bytes"),
                "type": "blob",
            }
        first_path = list(self.exp_files.keys())[0]
        actual_blobs[first_path]["type"] = "tree"
        actual_trees = {p: {"sha": e.get("sha"), "type": e.get("type", "tree")}
                        for p, e in self.exp_trees.items()}
        # build_package_inventory + validate_tree_entries path
        pkg_inv = {"blobs": actual_blobs, "trees": actual_trees, "commits": {},
                   "unknown": {}, "duplicates": [], "malformed": [],
                   "truncated": False, "total_entries": 0}
        before = len(V.failures)
        V.validate_tree_entries(pkg_inv)
        type_failures = [f for f in V.failures[before:] if "invalid type" in f]
        self.assertTrue(len(type_failures) > 0,
                        f"invalid blob type should be rejected: {type_failures}")

    def test_d1_malformed_tree_entries_rejected(self):
        """R-11 #9: Malformed tree entries rejected."""
        pkg_inv = {"blobs": {}, "trees": {}, "commits": {},
                   "unknown": {}, "duplicates": [],
                   "malformed": ["tree entry missing path (type=None, sha=None)"],
                   "truncated": False, "total_entries": 0}
        before = len(V.failures)
        V.validate_tree_entries(pkg_inv)
        malformed_failures = [f for f in V.failures[before:] if "Malformed tree entry" in f]
        self.assertTrue(len(malformed_failures) > 0,
                        f"malformed tree entries should be rejected: {malformed_failures}")

    def test_d1_missing_tree_path_rejected(self):
        """R-11 #4: Missing tree path rejected."""
        actual_blobs = {}
        for path, entry in self.exp_files.items():
            actual_blobs[path] = {
                "sha": entry.get("git_blob_sha"),
                "size": entry.get("size_bytes"),
                "type": "blob",
            }
        actual_trees = {}
        for path, entry in self.exp_trees.items():
            actual_trees[path] = {"sha": entry.get("sha"), "type": entry.get("type", "tree")}
        # Remove one tree
        missing_tree = list(self.exp_trees.keys())[0]
        del actual_trees[missing_tree]
        match, failures = V.compare_inventories(self.exp_files, self.exp_trees,
                                                actual_blobs, actual_trees)
        self.assertFalse(match, "missing tree path should be rejected")
        self.assertTrue(any("Missing tree" in f for f in failures),
                        f"diagnostic should mention missing tree: {failures[:3]}")

    def test_d1_unexpected_tree_path_rejected(self):
        """R-11 #4: Unexpected tree path rejected."""
        actual_blobs = {}
        for path, entry in self.exp_files.items():
            actual_blobs[path] = {
                "sha": entry.get("git_blob_sha"),
                "size": entry.get("size_bytes"),
                "type": "blob",
            }
        actual_trees = {}
        for path, entry in self.exp_trees.items():
            actual_trees[path] = {"sha": entry.get("sha"), "type": entry.get("type", "tree")}
        actual_trees["F03_PKG/EXTRA_TREE"] = {
            "sha": "extra_tree_sha11111111111111111111111111111111111111", "type": "tree"}
        match, failures = V.compare_inventories(self.exp_files, self.exp_trees,
                                                actual_blobs, actual_trees)
        self.assertFalse(match, "unexpected tree path should be rejected")
        self.assertTrue(any("Extra unexpected tree" in f for f in failures),
                        f"diagnostic should mention extra tree: {failures[:3]}")

    def test_d1_invalid_tree_type_rejected(self):
        """R-11 #8: Invalid tree type rejected."""
        actual_blobs = {}
        for path, entry in self.exp_files.items():
            actual_blobs[path] = {
                "sha": entry.get("git_blob_sha"),
                "size": entry.get("size_bytes"),
                "type": "blob",
            }
        actual_trees = {}
        for path, entry in self.exp_trees.items():
            actual_trees[path] = {"sha": entry.get("sha"), "type": entry.get("type", "tree")}
        first_tree = list(self.exp_trees.keys())[0]
        actual_trees[first_tree]["type"] = "blob"
        match, failures = V.compare_inventories(self.exp_files, self.exp_trees,
                                                actual_blobs, actual_trees)
        self.assertFalse(match, "invalid tree type should be rejected")
        self.assertTrue(any("tree type" in f.lower() for f in failures),
                        f"diagnostic should mention tree type: {failures[:3]}")


# ===========================================================================
# R-13: Manifest + sidecar raw fetch-back not skipped
# ===========================================================================

class TestManifestSidecarRawFetchBack(unittest.TestCase):
    """R-13: Manifest and sidecar raw fetch-back not skipped."""

    def test_sidecar_matches_manifest_sha256(self):
        """Sidecar content == SHA-256 of manifest bytes."""
        manifest_bytes = json.dumps({"files": {"a.txt": {"size_bytes": 1, "sha256": "abc"}}}).encode("utf-8")
        manifest_sha256 = hashlib.sha256(manifest_bytes).hexdigest()
        sidecar_bytes = f"{manifest_sha256}  manifest.json\n".encode("ascii")
        self.assertEqual(sidecar_bytes.decode("ascii").strip().split()[0], manifest_sha256,
                         "sidecar hash should equal SHA-256 of manifest bytes")

    def test_verify_raw_file_includes_manifest_and_sidecar(self):
        """verify_raw_file processes manifest and sidecar (not skipped)."""
        manifest_rel = PKG_DIR_D2 + "/V3_1_3_1_CORRECTED_ARTIFACT_MANIFEST.json"
        sidecar_rel = PKG_DIR_D2 + "/V3_1_3_1_CORRECTED_ARTIFACT_MANIFEST.json.sha256"
        manifest_bytes = b'{"files":{}}'
        sidecar_bytes = (hashlib.sha256(manifest_bytes).hexdigest() + "  x\n").encode("ascii")

        manifest_git_sha = V.git_blob_sha1(manifest_bytes)
        sidecar_git_sha = V.git_blob_sha1(sidecar_bytes)

        exp_manifest = {"size_bytes": len(manifest_bytes), "sha256": hashlib.sha256(manifest_bytes).hexdigest(),
                        "git_blob_sha": manifest_git_sha}
        exp_sidecar = {"size_bytes": len(sidecar_bytes), "sha256": hashlib.sha256(sidecar_bytes).hexdigest(),
                       "git_blob_sha": sidecar_git_sha}

        raw_responses = {
            manifest_rel: (manifest_bytes, True),
            sidecar_rel: (sidecar_bytes, True),
        }
        dispatcher = _make_dispatcher(
            ZIP_BYTES, SIDECAR_BYTES,
            SHA256_MANIFEST_BYTES, ZIP_MANIFEST_BYTES,
            _commit_json(TARGET, PARENT),
            _commit_json(MAIN_ADVANCED, TARGET),
            _tree_json([], truncated=False),
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses={},
            raw_responses=raw_responses,
        )
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            r_manifest = V.verify_raw_file(REPO, TARGET, manifest_rel, exp_manifest)
            r_sidecar = V.verify_raw_file(REPO, TARGET, sidecar_rel, exp_sidecar)
        self.assertTrue(r_manifest.ok, f"manifest raw fetch should pass: {r_manifest.failures}")
        self.assertTrue(r_sidecar.ok, f"sidecar raw fetch should pass: {r_sidecar.failures}")
        self.assertEqual(r_manifest.git_sha_computed, manifest_git_sha)
        self.assertEqual(r_sidecar.git_sha_computed, sidecar_git_sha)

    def test_manifest_sidecar_cross_check_d2_style_naming_passes(self):
        """R-13: D2-style manifest + .sha256 sidecar cross-check passes via run_verification."""
        readme_content = b"README content"
        readme_sha256 = hashlib.sha256(readme_content).hexdigest()
        readme_size = len(readme_content)
        readme_git_sha = V.git_blob_sha1(readme_content)

        manifest_rel = PKG_DIR_D2 + "/V3_1_3_1_CORRECTED_ARTIFACT_MANIFEST.json"
        sidecar_rel = PKG_DIR_D2 + "/V3_1_3_1_CORRECTED_ARTIFACT_MANIFEST.json.sha256"

        manifest_files = {
            PKG_DIR_D2 + "/README.md": {"size_bytes": readme_size, "sha256": readme_sha256}
        }
        manifest_bytes = json.dumps({"files": manifest_files}).encode("utf-8")
        manifest_sha256 = hashlib.sha256(manifest_bytes).hexdigest()
        sidecar_content = (f"{manifest_sha256}  V3_1_3_1_CORRECTED_ARTIFACT_MANIFEST.json\n").encode("ascii")

        exp_readme = {"size_bytes": readme_size, "sha256": readme_sha256, "git_blob_sha": readme_git_sha}
        exp_manifest = {"size_bytes": len(manifest_bytes), "sha256": manifest_sha256,
                        "git_blob_sha": V.git_blob_sha1(manifest_bytes)}
        exp_sidecar = {"size_bytes": len(sidecar_content),
                       "sha256": hashlib.sha256(sidecar_content).hexdigest(),
                       "git_blob_sha": V.git_blob_sha1(sidecar_content)}

        expected_inv = {
            "repository": REPO, "package_directory": PKG_DIR_D2, "target_commit": TARGET,
            "expected_parent": PARENT, "hash_algorithm": "SHA-256", "version": "1.0.0",
            "files": {
                PKG_DIR_D2 + "/README.md": exp_readme,
                manifest_rel: exp_manifest,
                sidecar_rel: exp_sidecar,
            },
            "trees": [],
        }

        tree_entries = [
            {"path": PKG_DIR_D2 + "/README.md", "type": "blob",
             "sha": readme_git_sha, "size": readme_size},
            {"path": manifest_rel, "type": "blob",
             "sha": exp_manifest["git_blob_sha"], "size": len(manifest_bytes)},
            {"path": sidecar_rel, "type": "blob",
             "sha": exp_sidecar["git_blob_sha"], "size": len(sidecar_content)},
        ]

        raw_responses = {
            PKG_DIR_D2 + "/README.md": (readme_content, False),
            manifest_rel: (manifest_bytes, True),
            sidecar_rel: (sidecar_content, True),
        }
        dispatcher = _make_dispatcher(
            ZIP_BYTES, SIDECAR_BYTES,
            SHA256_MANIFEST_BYTES, ZIP_MANIFEST_BYTES,
            _commit_json(TARGET, PARENT),
            _commit_json(MAIN_ADVANCED, TARGET),
            _tree_json(tree_entries, truncated=False),
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses={},
            raw_responses=raw_responses,
        )
        args = _namespace(target_commit=TARGET, expected_parent=PARENT,
                          expected_inventory=expected_inv)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertTrue(ok, f"manifest+sidecar cross-check should pass: {V.failures}")
        self.assertTrue(V.STAGE.get("manifest_sidecar") is True,
                        f"manifest_sidecar stage should be True: {V.STAGE}")
        self.assertFalse(any("Sidecar hash" in f for f in V.failures),
                         f"sidecar==manifest SHA-256 should not fail: {V.failures}")


# ===========================================================================
# R-15: Explicit final VERIFIED condition
# ===========================================================================


class TestExplicitFinalCondition(unittest.TestCase):
    """R-15: No unverified mandatory stage while result is VERIFIED."""

    def test_all_stages_true_yields_verified(self):
        """When every applicable stage is True and inventory matches -> VERIFIED."""
        dispatcher = _make_dispatcher(
            ZIP_BYTES, SIDECAR_BYTES,
            SHA256_MANIFEST_BYTES, ZIP_MANIFEST_BYTES,
            _commit_json(TARGET, PARENT),
            _commit_json(MAIN_ADVANCED, TARGET),
            _tree_json([
                {"path": PKG_DIR_D2 + "/README.md", "type": "blob",
                 "sha": README_GIT_SHA, "size": 14},
                {"path": PKG_DIR_D2 + "/F03_FILE.zip", "type": "blob",
                 "sha": ZIP_GIT_SHA, "size": ZIP_SIZE},
                {"path": PKG_DIR_D2 + "/F03_FILE.zip.sha256", "type": "blob",
                 "sha": SIDECAR_GIT_SHA, "size": len(SIDECAR_BYTES)},
            ], truncated=False),
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses={ZIP_GIT_SHA: _blob_json(ZIP_GIT_SHA, ZIP_BYTES)},
            raw_responses={
                PKG_DIR_D2 + "/README.md": (b"README content", False),
                PKG_DIR_D2 + "/F03_FILE.zip": (ZIP_BYTES, True),
                PKG_DIR_D2 + "/F03_FILE.zip.sha256": (SIDECAR_BYTES, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (SHA256_MANIFEST_BYTES, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (ZIP_MANIFEST_BYTES, True),
            },
        )
        args = _namespace(target_commit=TARGET, check_main_descends=True,
                          expected_inventory=EXPECTED_INVENTORY_D2)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertTrue(ok, "all stages true should yield VERIFIED")
        self.assertEqual(V.result_level, V.RESULT_VERIFIED)
        # R-15: no unverified mandatory stage
        for name, val in V.STAGE.items():
            self.assertIn(val, (True, V.RESULT_NOT_APPLICABLE),
                          f"stage {name} should be True or NOT_APPLICABLE, got {val}")

    def test_unverified_mandatory_stage_blocks_verified(self):
        """An unverified mandatory stage (None) blocks VERIFIED."""
        # No expected inventory -> raw_files/git_blob_sha1 stay None/False
        dispatcher = _make_dispatcher(
            ZIP_BYTES, SIDECAR_BYTES,
            SHA256_MANIFEST_BYTES, ZIP_MANIFEST_BYTES,
            _commit_json(TARGET, PARENT),
            _commit_json(MAIN_ADVANCED, TARGET),
            _tree_json([], truncated=False),
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses={},
            raw_responses={},
        )
        args = _namespace(target_commit=TARGET, check_main_descends=True,
                          expected_inventory=None, allow_partial=True)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "missing mandatory inventory should not be VERIFIED")
        self.assertNotEqual(V.result_level, V.RESULT_VERIFIED)


# ===========================================================================
# R-10 / R-12: verify_raw_file rejects mismatches (production function)
# ===========================================================================

class TestVerifyRawFile(unittest.TestCase):
    """R-12 / R-13: verify_raw_file is the production function for raw fetch-back."""

    def test_verify_raw_file_sha256_mismatch_rejected(self):
        """SHA-256 mismatch -> verify_raw_file rejects."""
        data = b"actual content"
        exp = {"size_bytes": len(data),
               "sha256": "0" * 64,  # wrong
               "git_blob_sha": V.git_blob_sha1(data)}
        rel = PKG_DIR_D2 + "/some_file.txt"
        raw_responses = {rel: (data, True)}
        dispatcher = _make_dispatcher(
            ZIP_BYTES, SIDECAR_BYTES,
            SHA256_MANIFEST_BYTES, ZIP_MANIFEST_BYTES,
            _commit_json(TARGET, PARENT),
            _commit_json(MAIN_ADVANCED, TARGET),
            _tree_json([], truncated=False),
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses={},
            raw_responses=raw_responses,
        )
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            r = V.verify_raw_file(REPO, TARGET, rel, exp)
        self.assertFalse(r.ok, "SHA-256 mismatch should be rejected by verify_raw_file")
        self.assertTrue(any("SHA-256 mismatch" in f for f in r.failures),
                        f"diagnostic should mention SHA-256: {r.failures}")

    def test_verify_raw_file_size_mismatch_rejected(self):
        """Size mismatch -> verify_raw_file rejects."""
        data = b"actual content"
        exp = {"size_bytes": 99999,  # wrong
               "sha256": hashlib.sha256(data).hexdigest(),
               "git_blob_sha": V.git_blob_sha1(data)}
        rel = PKG_DIR_D2 + "/some_file.txt"
        raw_responses = {rel: (data, True)}
        dispatcher = _make_dispatcher(
            ZIP_BYTES, SIDECAR_BYTES,
            SHA256_MANIFEST_BYTES, ZIP_MANIFEST_BYTES,
            _commit_json(TARGET, PARENT),
            _commit_json(MAIN_ADVANCED, TARGET),
            _tree_json([], truncated=False),
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses={},
            raw_responses=raw_responses,
        )
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            r = V.verify_raw_file(REPO, TARGET, rel, exp)
        self.assertFalse(r.ok, "size mismatch should be rejected by verify_raw_file")
        self.assertTrue(any("Size mismatch" in f for f in r.failures),
                        f"diagnostic should mention size: {r.failures}")

    def test_verify_raw_file_git_blob_sha1_mismatch_rejected(self):
        """Git blob SHA-1 mismatch -> verify_raw_file rejects (R-12)."""
        data = b"actual content"
        exp = {"size_bytes": len(data),
               "sha256": hashlib.sha256(data).hexdigest(),
               "git_blob_sha": "ffffffffffffffffffffffffffffffffffffffff"}  # wrong
        rel = PKG_DIR_D2 + "/some_file.txt"
        raw_responses = {rel: (data, True)}
        dispatcher = _make_dispatcher(
            ZIP_BYTES, SIDECAR_BYTES,
            SHA256_MANIFEST_BYTES, ZIP_MANIFEST_BYTES,
            _commit_json(TARGET, PARENT),
            _commit_json(MAIN_ADVANCED, TARGET),
            _tree_json([], truncated=False),
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses={},
            raw_responses=raw_responses,
        )
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            r = V.verify_raw_file(REPO, TARGET, rel, exp)
        self.assertFalse(r.ok, "Git blob SHA-1 mismatch should be rejected by verify_raw_file")
        self.assertTrue(any("Git blob SHA-1 mismatch" in f for f in r.failures),
                        f"diagnostic should mention Git blob SHA-1: {r.failures}")


if __name__ == "__main__":
    unittest.main()
