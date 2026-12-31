#!/usr/bin/env python3
"""
Deterministic unit tests for fetchback_verify_immutable_commit_v5.py (V5).

These tests mock urllib.request.urlopen so no real network is required.
Every test invokes the actual production validation logic
(verify_zip_payload, fetch_blob_by_sha, compare_inventories, verify_raw_file,
run_verification, ...) and asserts the resulting status.

V5 remediation coverage (defects R-16, R-17, R-18, carrying forward R-09..R-15):

  R-16 Git Data API base64 handling + false PASS:
      - valid base64 without whitespace -> ok
      - valid base64 with LF wrapping -> ok
      - valid base64 with CRLF wrapping -> ok
      - permitted whitespace around content -> ok
      - invalid alphabet character -> FAIL
      - malformed padding -> FAIL
      - missing API size -> FAIL
      - incorrect API size -> FAIL
      - incorrect API SHA -> FAIL
      - content not hashing to requested Git SHA -> FAIL
      - caller does not print PASS when the blob fetch result is failed
      - caller reports PASS on valid response only

  R-17 SHA256_MANIFEST legacy schema compatibility:
      - legacy SHA-256-only manifest + ZIP manifest with Size/CRC -> PASS
      - SHA mismatch in SHA256 manifest -> FAIL
      - wrong size_bytes when field is present -> FAIL
      - missing Size in ZIP manifest -> FAIL
      - wrong Size in ZIP manifest -> FAIL
      - wrong CRC32 -> FAIL
      - missing path in SHA256 manifest -> FAIL
      - extra path in either manifest -> FAIL
      - exact valid synthetic archive -> PASS
      - original 437/435/2 archive structure -> PASS on ZIP payload stage

  R-09..R-15: carried forward from V4 (tree inventory, ZIP entry counts,
      inventory comparator, manifest/sidecar, explicit final VERIFIED condition).
"""

import argparse
import base64
import contextlib
import hashlib
import io
import json
import sys
import unittest
import zipfile
import zlib
from pathlib import Path
from unittest.mock import MagicMock, patch

# Make the V5 verifier module importable regardless of CWD.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetchback_verify_immutable_commit_v5 as V  # noqa: E402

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

# ---------------------------------------------------------------------------
# Synthetic ZIP fixture builder
# ---------------------------------------------------------------------------

def _make_synthetic_zip(payload_map, sha256_extra=None):
    """Build a ZIP in memory from {name: content} dict.
    Includes SHA256_MANIFEST.json (with size_bytes) and ZIP_MANIFEST.json."""
    zip_buf = io.BytesIO()
    payload_entries = dict(payload_map)

    sha256_files = {}
    zip_entries = []
    for name, content in payload_entries.items():
        sha = hashlib.sha256(content).hexdigest()
        size = len(content)
        crc = format(zlib.crc32(content) & 0xFFFFFFFF, "08x")
        entry = {"size_bytes": size, "sha256": sha}
        if sha256_extra is not None and name in sha256_extra:
            entry.update(sha256_extra[name])
        sha256_files[name] = entry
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
PAYLOAD_CRC32 = format(zlib.crc32(PAYLOAD_CONTENT) & 0xFFFFFFFF, "08x")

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

# ---------------------------------------------------------------------------
# State reset (run_verification uses module-level globals that only downgrade)
# ---------------------------------------------------------------------------

def _reset_state():
    V.failures.clear()
    V.warnings.clear()
    V.infos.clear()
    V.result_level = V.RESULT_VERIFIED
    V.STAGE = {k: None for k in V.STAGE}


# ---------------------------------------------------------------------------
# Mock response builders
# ---------------------------------------------------------------------------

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


def _blob_json(blob_sha, content_bytes, size=None, response_sha=None):
    return json.dumps({
        "sha": response_sha if response_sha is not None else blob_sha,
        "size": len(content_bytes) if size is None else size,
        "encoding": "base64",
        "content": base64.b64encode(content_bytes).decode("ascii"),
    })


def _blob_json_malformed_base64(blob_sha):
    return json.dumps({"sha": blob_sha, "size": 5,
                       "encoding": "base64",
                       "content": "!!!not valid base64!!!"})


def _blob_json_wrong_size(blob_sha, content_bytes):
    return json.dumps({"sha": blob_sha, "size": 999999,
                       "encoding": "base64",
                       "content": base64.b64encode(content_bytes).decode("ascii")})


def _blob_json_missing_size(blob_sha, content_bytes):
    return json.dumps({"sha": blob_sha,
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
    ancestry_for_sha = ancestry_for_sha or {}
    raw_responses = raw_responses or {}
    blob_responses = blob_responses or {}
    zip_key = PKG_DIR_D2 + "/" + "F03_FILE.zip"
    sidecar_key = PKG_DIR_D2 + "/" + "F03_FILE.zip.sha256"
    sm_key = PKG_DIR_D2 + "/SHA256_MANIFEST.json"
    zm_key = PKG_DIR_D2 + "/ZIP_MANIFEST.json"

    def dispatcher(req, timeout=None):
        url = req.full_url

        if "api.github.com/repos/" in url and "/commits/" in url:
            if url.rstrip("/").endswith("/commits/main"):
                return _respond(main_json)
            seg = url.rstrip("/").rsplit("/", 1)[-1]
            if seg == TARGET or seg == TARGET_D1:
                return _respond(target_commit_json)
            parent = ancestry_for_sha.get(seg)
            return _respond(_commit_json(seg, parent))

        if "api.github.com/repos/" in url and "/git/trees/" in url:
            return _respond(tree_json)

        if "api.github.com/repos/" in url and "/git/blobs/" in url:
            seg = url.rstrip("/").rsplit("/", 1)[-1]
            if seg in blob_responses:
                return _respond(blob_responses[seg])
            return _respond(_blob_json("0" * 40, b""))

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


def _run_capture(args, dispatcher):
    """Run run_verification with mocked urlopen, capturing stdout."""
    out = io.StringIO()
    _reset_state()
    with patch.object(V.urllib.request, "urlopen", dispatcher), \
         contextlib.redirect_stdout(out):
        ok = V.run_verification(args)
    return ok, out.getvalue()


# ---------------------------------------------------------------------------
# R-16: fetch_blob_by_sha direct unit tests (mocked fetch_json)
# ---------------------------------------------------------------------------

def _call_fetch_blob(blob_json_dict, expected_sha=ZIP_GIT_SHA):
    """Mock V.fetch_json to return blob_json_dict, call fetch_blob_by_sha."""
    _reset_state()
    with patch.object(V, "fetch_json", return_value=blob_json_dict):
        result = V.fetch_blob_by_sha(REPO, ZIP_GIT_SHA, expected_sha=expected_sha)
    return result


class TestFetchBlobBase64(unittest.TestCase):
    """R-16: Git Data API base64 processing (direct fetch_blob_by_sha)."""

    def test_valid_base64_without_whitespace_ok(self):
        content = base64.b64encode(ZIP_BYTES).decode("ascii")
        result = _call_fetch_blob(json.loads(_blob_json(ZIP_GIT_SHA, ZIP_BYTES)))
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["data"], ZIP_BYTES)
        self.assertEqual(result["git_sha_computed"], ZIP_GIT_SHA.lower())

    def test_valid_base64_with_lf_wrapping_ok(self):
        content = base64.b64encode(ZIP_BYTES).decode("ascii")
        wrapped = "\n".join(content[i:i + 60] for i in range(0, len(content), 60))
        blob_dict = json.loads(_blob_json(ZIP_GIT_SHA, ZIP_BYTES))
        blob_dict["content"] = wrapped
        result = _call_fetch_blob(blob_dict)
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["data"], ZIP_BYTES)

    def test_valid_base64_with_crlf_wrapping_ok(self):
        content = base64.b64encode(ZIP_BYTES).decode("ascii")
        wrapped = "\r\n".join(content[i:i + 60] for i in range(0, len(content), 60))
        blob_dict = json.loads(_blob_json(ZIP_GIT_SHA, ZIP_BYTES))
        blob_dict["content"] = wrapped
        result = _call_fetch_blob(blob_dict)
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["data"], ZIP_BYTES)

    def test_permitted_whitespace_around_content_ok(self):
        content = base64.b64encode(ZIP_BYTES).decode("ascii")
        blob_dict = json.loads(_blob_json(ZIP_GIT_SHA, ZIP_BYTES))
        blob_dict["content"] = " \t\n" + content + "\r \n"
        result = _call_fetch_blob(blob_dict)
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["data"], ZIP_BYTES)

    def test_invalid_alphabet_character_rejected(self):
        content = base64.b64encode(ZIP_BYTES).decode("ascii")
        bad = content[:-1] + "!" if len(content) > 1 else content + "!"
        blob_dict = json.loads(_blob_json(ZIP_GIT_SHA, ZIP_BYTES))
        blob_dict["content"] = bad
        result = _call_fetch_blob(blob_dict)
        self.assertFalse(result["ok"], result)
        self.assertEqual(result["data"], b"")

    def test_malformed_padding_rejected(self):
        # valid b64 with the padding stripped -> invalid padding
        content = base64.b64encode(b"x").decode("ascii")  # "eA=="
        no_pad = content.rstrip("=")  # "eA"
        blob_dict = json.loads(_blob_json(ZIP_GIT_SHA, b"x"))
        blob_dict["content"] = no_pad
        blob_dict["size"] = 1
        result = _call_fetch_blob(blob_dict, expected_sha=_compute_git_sha(b"x"))
        self.assertFalse(result["ok"], result)
        self.assertEqual(result["data"], b"")

    def test_missing_api_size_rejected(self):
        blob_dict = json.loads(_blob_json_missing_size(ZIP_GIT_SHA, ZIP_BYTES))
        result = _call_fetch_blob(blob_dict)
        self.assertFalse(result["ok"], result)
        self.assertEqual(result["data"], ZIP_BYTES)

    def test_incorrect_api_size_rejected(self):
        blob_dict = json.loads(_blob_json_wrong_size(ZIP_GIT_SHA, ZIP_BYTES))
        result = _call_fetch_blob(blob_dict)
        self.assertFalse(result["ok"], result)
        self.assertEqual(result["data"], ZIP_BYTES)

    def test_incorrect_response_sha_rejected(self):
        blob_dict = json.loads(_blob_json_wrong_response_sha(ZIP_GIT_SHA, ZIP_BYTES))
        result = _call_fetch_blob(blob_dict)
        self.assertFalse(result["ok"], result)

    def test_content_not_hashing_to_requested_sha_rejected(self):
        other_content = b"completely different content that does not match"
        blob_dict = json.loads(_blob_json(ZIP_GIT_SHA, other_content))
        result = _call_fetch_blob(blob_dict)
        self.assertFalse(result["ok"], result)
        self.assertEqual(result["data"], other_content)
        self.assertNotEqual(result["git_sha_computed"], ZIP_GIT_SHA.lower())

    def test_failed_decode_never_returns_apparently_valid_result(self):
        """R-16 #7: failed decode -> ok False, empty data, not apparently valid."""
        blob_dict = json.loads(_blob_json_malformed_base64(ZIP_GIT_SHA))
        result = _call_fetch_blob(blob_dict)
        self.assertFalse(result["ok"])
        self.assertEqual(result["data"], b"")
        self.assertEqual(result["sha256"], "")
        self.assertEqual(result["size"], 0)


class TestR16CallerPASS(unittest.TestCase):
    """R-16: caller prints PASS only on valid response, never after failure."""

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

    def _dispatcher_with_blob(self, blob_responses):
        return _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            self.tree_json,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses=blob_responses,
            raw_responses={
                PKG_DIR_D2 + "/README.md": (b"README content", False),
                PKG_DIR_D2 + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR_D2 + "/F03_FILE.zip.sha256": (self.sidecar_bytes, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
            },
        )

    def test_caller_passes_on_valid_response(self):
        """R-16 #12: valid blob response -> caller reports PASS."""
        ok, out = _run_capture(
            _namespace(target_commit=TARGET, expected_inventory=None,
                       check_main_descends=True, allow_partial=True),
            self._dispatcher_with_blob({ZIP_GIT_SHA: self.blob_json_for_zip}),
        )
        self.assertIn("PASS: ZIP Git Data API blob cross-check successful", out)

    def test_caller_no_pass_after_failed_blob(self):
        """R-16 #11: failed blob fetch -> caller never prints PASS for it."""
        bad_blob = _blob_json_malformed_base64(ZIP_GIT_SHA)
        ok, out = _run_capture(
            _namespace(target_commit=TARGET, expected_inventory=None,
                       check_main_descends=True, allow_partial=True),
            self._dispatcher_with_blob({ZIP_GIT_SHA: bad_blob}),
        )
        self.assertFalse(ok, "failed blob fetch should make run_verification return False")
        self.assertNotIn("PASS: ZIP Git Data API blob cross-check successful", out)
        self.assertIn("FAIL: ZIP Git Data API blob cross-check failed", out)

# ---------------------------------------------------------------------------
# R-17: verify_zip_payload direct tests (legacy schema + ZIP manifest)
# ---------------------------------------------------------------------------

def _build_zip_with_manifests(payload_map, sha256_manifest_bytes, zip_manifest_bytes):
    """Build a ZIP from payload_map using the supplied manifest bytes."""
    zip_buf = io.BytesIO()
    with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, content in payload_map.items():
            zf.writestr(name, content)
        zf.writestr("SHA256_MANIFEST.json", sha256_manifest_bytes)
        zf.writestr("ZIP_MANIFEST.json", zip_manifest_bytes)
    return zip_buf.getvalue()


def _legacy_sha256_manifest(files_map):
    """Legacy SHA256 manifest: sha256 + size + crc32, NO size_bytes field."""
    files = {}
    for path, content in files_map.items():
        files[path] = {
            "sha256": hashlib.sha256(content).hexdigest(),
            "size": len(content),
            "crc32": format(zlib.crc32(content) & 0xFFFFFFFF, "08x"),
        }
    return json.dumps({"files": files}).encode("utf-8")


def _zip_manifest(files_map):
    entries = []
    for path, content in files_map.items():
        entries.append({
            "Path": path,
            "Sha256": hashlib.sha256(content).hexdigest(),
            "Size": len(content),
            "Crc32": format(zlib.crc32(content) & 0xFFFFFFFF, "08x"),
        })
    return json.dumps({"entries": entries}).encode("utf-8")


class TestR17LegacySchema(unittest.TestCase):
    """R-17: SHA256_MANIFEST legacy schema (size_bytes absent by design)."""

    def test_legacy_sha256_manifest_with_size_crc_passes(self):
        """R-17 #1: legacy manifest (sha256/size/crc32, no size_bytes) -> PASS."""
        payload_map = {"real_file.txt": b"real content"}
        zip_bytes = _build_zip_with_manifests(
            payload_map,
            _legacy_sha256_manifest(payload_map),
            _zip_manifest(payload_map),
        )
        sm = json.loads(zipfile.ZipFile(io.BytesIO(zip_bytes)).read("SHA256_MANIFEST.json"))
        zm = json.loads(zipfile.ZipFile(io.BytesIO(zip_bytes)).read("ZIP_MANIFEST.json"))
        # Confirm legacy schema: no size_bytes present.
        self.assertNotIn("size_bytes", sm["files"]["real_file.txt"])
        res = V.verify_zip_payload(zip_bytes, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=sm, zip_manifest=zm)
        self.assertTrue(res.ok, f"legacy schema should pass, failures: {res.failures}")
        self.assertEqual(len(res.failures), 0, res.failures)

    def test_sha256_mismatch_in_sha256_manifest_fail(self):
        """R-17 #2: SHA mismatch in SHA256 manifest -> FAIL."""
        payload_map = {"real_file.txt": b"real content"}
        files_map = dict(payload_map)
        sm = json.loads(_legacy_sha256_manifest(files_map))
        sm["files"]["real_file.txt"]["sha256"] = "0" * 64  # wrong
        sm_bytes = json.dumps(sm).encode("utf-8")
        zip_bytes = _build_zip_with_manifests(payload_map, sm_bytes, _zip_manifest(payload_map))
        sm_parsed = json.loads(sm_bytes)
        zm = json.loads(_zip_manifest(payload_map))
        res = V.verify_zip_payload(zip_bytes, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=sm_parsed, zip_manifest=zm)
        self.assertFalse(res.ok, "SHA mismatch in SHA256 manifest should FAIL")
        self.assertTrue(any("SHA-256 mismatch" in f for f in res.failures), res.failures)

    def test_wrong_size_bytes_when_present_fail(self):
        """R-17 #3: wrong size_bytes when field is present -> FAIL."""
        payload_map = {"real_file.txt": b"real content"}
        sm = json.loads(_legacy_sha256_manifest(payload_map))
        sm["files"]["real_file.txt"]["size_bytes"] = 99999  # present but wrong
        sm_bytes = json.dumps(sm).encode("utf-8")
        zip_bytes = _build_zip_with_manifests(payload_map, sm_bytes, _zip_manifest(payload_map))
        sm_parsed = json.loads(sm_bytes)
        zm = json.loads(_zip_manifest(payload_map))
        res = V.verify_zip_payload(zip_bytes, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=sm_parsed, zip_manifest=zm)
        self.assertFalse(res.ok, "wrong size_bytes when present should FAIL")
        self.assertTrue(any("Size mismatch" in f for f in res.failures), res.failures)

    def test_missing_size_in_zip_manifest_fail(self):
        """R-17 #4: missing Size in ZIP manifest -> FAIL."""
        payload_map = {"real_file.txt": b"real content"}
        sm_bytes = _legacy_sha256_manifest(payload_map)
        entries = [{"Path": "real_file.txt",
                    "Sha256": hashlib.sha256(b"real content").hexdigest(),
                    # no "Size"
                    "Crc32": format(zlib.crc32(b"real content") & 0xFFFFFFFF, "08x")}]
        zm_bytes = json.dumps({"entries": entries}).encode("utf-8")
        zip_bytes = _build_zip_with_manifests(payload_map, sm_bytes, zm_bytes)
        sm = json.loads(sm_bytes)
        zm = json.loads(zm_bytes)
        res = V.verify_zip_payload(zip_bytes, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=sm, zip_manifest=zm)
        self.assertFalse(res.ok, "missing Size in ZIP manifest should FAIL")

    def test_wrong_size_in_zip_manifest_fail(self):
        """R-17 #5: wrong Size in ZIP manifest -> FAIL."""
        payload_map = {"real_file.txt": b"real content"}
        sm_bytes = _legacy_sha256_manifest(payload_map)
        entries = [{"Path": "real_file.txt",
                    "Sha256": hashlib.sha256(b"real content").hexdigest(),
                    "Size": 99999,  # wrong
                    "Crc32": format(zlib.crc32(b"real content") & 0xFFFFFFFF, "08x")}]
        zm_bytes = json.dumps({"entries": entries}).encode("utf-8")
        zip_bytes = _build_zip_with_manifests(payload_map, sm_bytes, zm_bytes)
        sm = json.loads(sm_bytes)
        zm = json.loads(zm_bytes)
        res = V.verify_zip_payload(zip_bytes, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=sm, zip_manifest=zm)
        self.assertFalse(res.ok, "wrong Size in ZIP manifest should FAIL")
        self.assertTrue(any("Size mismatch" in f for f in res.failures), res.failures)

    def test_wrong_crc32_fail(self):
        """R-17 #6: wrong CRC32 -> FAIL."""
        payload_map = {"real_file.txt": b"real content"}
        sm_bytes = _legacy_sha256_manifest(payload_map)
        entries = [{"Path": "real_file.txt",
                    "Sha256": hashlib.sha256(b"real content").hexdigest(),
                    "Size": len(b"real content"),
                    "Crc32": "deadbeef",  # wrong
                    }]
        zm_bytes = json.dumps({"entries": entries}).encode("utf-8")
        zip_bytes = _build_zip_with_manifests(payload_map, sm_bytes, zm_bytes)
        sm = json.loads(sm_bytes)
        zm = json.loads(zm_bytes)
        res = V.verify_zip_payload(zip_bytes, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=sm, zip_manifest=zm)
        self.assertFalse(res.ok, "wrong CRC32 should FAIL")
        self.assertTrue(any("CRC32" in f for f in res.failures), res.failures)

    def test_missing_path_in_sha256_manifest_fail(self):
        """R-17 #7: missing path in SHA256 manifest -> FAIL."""
        payload_map = {"real_file.txt": b"real content"}
        sm_bytes = json.dumps({"files": {}}).encode("utf-8")  # no paths
        zip_bytes = _build_zip_with_manifests(payload_map, sm_bytes, _zip_manifest(payload_map))
        sm = json.loads(sm_bytes)
        zm = json.loads(_zip_manifest(payload_map))
        res = V.verify_zip_payload(zip_bytes, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=sm, zip_manifest=zm)
        self.assertFalse(res.ok, "missing path in SHA256 manifest should FAIL")
        self.assertTrue(any("missing from SHA256_MANIFEST" in f for f in res.failures), res.failures)

    def test_extra_path_in_either_manifest_fail(self):
        """R-17 #8: extra path in either manifest -> FAIL."""
        payload_map = {"real_file.txt": b"real content"}
        # extra path in SHA256 manifest
        files_map = dict(payload_map)
        files_map["extra_file.txt"] = b"extra"
        sm_bytes = _legacy_sha256_manifest(files_map)
        zip_bytes = _build_zip_with_manifests(payload_map, sm_bytes, _zip_manifest(payload_map))
        sm = json.loads(sm_bytes)
        zm = json.loads(_zip_manifest(payload_map))
        res = V.verify_zip_payload(zip_bytes, expected_total=4, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=sm, zip_manifest=zm)
        self.assertFalse(res.ok, "extra path in SHA256 manifest should FAIL")
        self.assertTrue(any("Extra paths" in f or "path set" in f for f in res.failures), res.failures)

    def test_exact_valid_synthetic_archive_passes(self):
        """R-17 #9: exact valid synthetic archive -> PASS."""
        res = V.verify_zip_payload(ZIP_BYTES, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=json.loads(SHA256_MANIFEST_BYTES),
                                   zip_manifest=json.loads(ZIP_MANIFEST_BYTES))
        self.assertTrue(res.ok, f"valid synthetic archive should pass, failures: {res.failures}")
        self.assertEqual(len(res.failures), 0, res.failures)

    def test_original_437_435_2_structure_passes_zip_payload_stage(self):
        """R-17 #10: original 437 total / 435 payload / 2 manifests -> PASS."""
        payload_map = {f"file_{i:04d}.txt": (f"content for file {i}\n").encode()
                       for i in range(435)}
        zip_bytes = _make_synthetic_zip(payload_map)
        sm = json.loads(zipfile.ZipFile(io.BytesIO(zip_bytes)).read("SHA256_MANIFEST.json"))
        zm = json.loads(zipfile.ZipFile(io.BytesIO(zip_bytes)).read("ZIP_MANIFEST.json"))
        res = V.verify_zip_payload(zip_bytes, expected_total=437, expected_payload=435,
                                   expected_manifests=2,
                                   sha256_manifest=sm, zip_manifest=zm)
        self.assertTrue(res.ok, f"437/435/2 structure should pass, failures: {res.failures}")
        self.assertEqual(res.details.get("total_entries"), 437)
        self.assertEqual(res.details.get("payload_entries"), 435)
        self.assertEqual(len(res.failures), 0, res.failures)

# ---------------------------------------------------------------------------
# R-10 / R-12: ZIP entry counts + blob verification via run_verification
# ---------------------------------------------------------------------------

class TestZipEntryCount(unittest.TestCase):
    """R-10: ZIP tests invoke production verify_zip_payload."""

    def test_zip_436_entries_fail(self):
        payload_map = {f"file_{i:04d}.txt": f"content {i}".encode() for i in range(434)}
        zip_bytes = _make_synthetic_zip(payload_map)
        res = V.verify_zip_payload(zip_bytes, expected_total=437,
                                   expected_payload=435, expected_manifests=2)
        self.assertFalse(res.ok, "436-entry ZIP should be rejected")
        self.assertTrue(len(res.failures) > 0)

    def test_zip_438_entries_fail(self):
        payload_map = {f"file_{i:04d}.txt": f"content {i}".encode() for i in range(436)}
        zip_bytes = _make_synthetic_zip(payload_map)
        res = V.verify_zip_payload(zip_bytes, expected_total=437,
                                   expected_payload=435, expected_manifests=2)
        self.assertFalse(res.ok, "438-entry ZIP should be rejected")
        self.assertTrue(len(res.failures) > 0)

    def test_valid_synthetic_fixture_accepted(self):
        res = V.verify_zip_payload(ZIP_BYTES, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=json.loads(SHA256_MANIFEST_BYTES),
                                   zip_manifest=json.loads(ZIP_MANIFEST_BYTES))
        self.assertTrue(res.ok, f"valid synthetic fixture should be accepted: {res.failures}")
        self.assertEqual(len(res.failures), 0, res.failures)


class TestGitBlobVerification(unittest.TestCase):
    """R-12 + R-16: Git blob SHA verification via run_verification."""

    def setUp(self):
        self.zip_bytes = ZIP_BYTES
        self.sidecar_bytes = SIDECAR_BYTES
        self.sha256_manifest_bytes = SHA256_MANIFEST_BYTES
        self.zip_manifest_bytes = ZIP_MANIFEST_BYTES
        self.tree_entries = [
            {"path": PKG_DIR_D2 + "/F03_FILE.zip", "type": "blob",
             "sha": ZIP_GIT_SHA, "size": ZIP_SIZE},
        ]
        self.tree_json = _tree_json(self.tree_entries, truncated=False)
        self.target_commit_json = _commit_json(TARGET, PARENT)
        self.blob_json_for_zip = _blob_json(ZIP_GIT_SHA, self.zip_bytes)

    def _run(self, blob_responses, extra_raw=None):
        raw = {
            PKG_DIR_D2 + "/F03_FILE.zip": (self.zip_bytes, True),
            PKG_DIR_D2 + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
            PKG_DIR_D2 + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
        }
        if extra_raw:
            raw.update(extra_raw)
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            self.tree_json,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses=blob_responses,
            raw_responses=raw,
        )
        return _run_capture(
            _namespace(target_commit=TARGET, expected_inventory=None,
                       check_main_descends=True, allow_partial=True),
            dispatcher,
        )

    def test_api_returns_wrong_blob_sha_fail(self):
        blob_responses = {
            ZIP_GIT_SHA: json.loads(_blob_json_wrong_response_sha(ZIP_GIT_SHA, ZIP_BYTES))
        }
        ok, out = self._run(blob_responses)
        self.assertFalse(ok, "API returning wrong blob SHA should FAIL")

    def test_blob_content_does_not_match_git_sha_fail(self):
        wrong_content = b"wrong content that does not match the expected blob SHA"
        blob_responses = {
            ZIP_GIT_SHA: json.loads(_blob_json(ZIP_GIT_SHA, wrong_content))
        }
        ok, out = self._run(blob_responses)
        self.assertFalse(ok, "blob content not matching git SHA should FAIL")

    def test_malformed_base64_rejected(self):
        blob_responses = {
            ZIP_GIT_SHA: json.loads(_blob_json_malformed_base64(ZIP_GIT_SHA))
        }
        ok, out = self._run(blob_responses)
        self.assertFalse(ok, "malformed base64 blob response should FAIL")
        self.assertNotIn("PASS: ZIP Git Data API blob cross-check successful", out)

    def test_missing_size_field_rejected(self):
        blob_responses = {
            ZIP_GIT_SHA: json.loads(_blob_json_missing_size(ZIP_GIT_SHA, ZIP_BYTES))
        }
        ok, out = self._run(blob_responses)
        self.assertFalse(ok, "missing size field in blob response should FAIL")

    def test_wrong_size_field_rejected(self):
        blob_responses = {
            ZIP_GIT_SHA: json.loads(_blob_json_wrong_size(ZIP_GIT_SHA, ZIP_BYTES))
        }
        ok, out = self._run(blob_responses)
        self.assertFalse(ok, "wrong size field in blob response should FAIL")


# ---------------------------------------------------------------------------
# R-09 / R-11: SHA validation, URL construction, parent/descent, truncated
# ---------------------------------------------------------------------------

class TestShaValidation(unittest.TestCase):
    def test_full_sha_accepted(self):
        self.assertEqual(V.validate_full_sha(TARGET, "--target-commit"), TARGET.lower())

    def test_abbreviated_target_commit_rejected(self):
        with self.assertRaises(SystemExit):
            V.validate_full_sha("a1b2c3d4", "--target-commit")

    def test_invalid_sha_rejected(self):
        with self.assertRaises(SystemExit):
            V.validate_full_sha("not-a-sha", "--target-commit")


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
        ok, out = _run_capture(
            _namespace(target_commit=TARGET, expected_parent=WRONG_PARENT,
                       expected_inventory=EXPECTED_INVENTORY_D2),
            dispatcher,
        )
        self.assertFalse(ok, "incorrect --expected-parent should be rejected")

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
        ok, out = _run_capture(
            _namespace(target_commit=TARGET, check_main_descends=True,
                       expected_inventory=None, allow_partial=True),
            dispatcher,
        )
        self.assertFalse(ok, "non-descendant main should be rejected")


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

    def _run(self, tree_json, extra_raw=None, expected_inv=None,
             check_main=False, allow_partial=False, blob_responses=None):
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            tree_json,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses=blob_responses or {ZIP_GIT_SHA: self.blob_json_for_zip},
            raw_responses={
                PKG_DIR_D2 + "/README.md": (b"README content", False),
                PKG_DIR_D2 + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR_D2 + "/F03_FILE.zip.sha256": (self.sidecar_bytes, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
                **(extra_raw or {}),
            },
        )
        return _run_capture(
            _namespace(target_commit=TARGET, expected_parent=PARENT,
                       check_main_descends=check_main, expected_inventory=expected_inv,
                       allow_partial=allow_partial),
            dispatcher,
        )

    def test_truncated_tree_is_rejected(self):
        ok, out = self._run(_tree_json(self.tree_entries, truncated=True),
                            allow_partial=True)
        self.assertFalse(ok, "truncated tree should be rejected")

    def test_missing_tree_path_is_rejected(self):
        entries = [e for e in self.tree_entries if e["path"] != PKG_DIR_D2 + "/README.md"]
        ok, out = self._run(_tree_json(entries, truncated=False),
                            allow_partial=True)
        self.assertFalse(ok, "missing tree path should be rejected")


# ---------------------------------------------------------------------------
# R-13: manifest + sidecar
# ---------------------------------------------------------------------------

class TestManifestSidecar(unittest.TestCase):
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

    def test_manifest_sidecar_match_passes(self):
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
        ok, out = _run_capture(
            _namespace(target_commit=TARGET, check_main_descends=True,
                       expected_inventory=EXPECTED_INVENTORY_D2),
            dispatcher,
        )
        self.assertTrue(ok, f"manifest+sidecar should pass: {out}")


# ---------------------------------------------------------------------------
# R-15: full success end-to-end
# ---------------------------------------------------------------------------

class TestFullSuccess(unittest.TestCase):
    def test_full_success_with_matching_inventory(self):
        zip_bytes = ZIP_BYTES
        sidecar_bytes = SIDECAR_BYTES
        sha256_manifest_bytes = SHA256_MANIFEST_BYTES
        zip_manifest_bytes = ZIP_MANIFEST_BYTES
        tree_entries = [
            {"path": PKG_DIR_D2 + "/README.md", "type": "blob",
             "sha": README_GIT_SHA, "size": 14},
            {"path": PKG_DIR_D2 + "/F03_FILE.zip", "type": "blob",
             "sha": ZIP_GIT_SHA, "size": ZIP_SIZE},
            {"path": PKG_DIR_D2 + "/F03_FILE.zip.sha256", "type": "blob",
             "sha": SIDECAR_GIT_SHA, "size": len(SIDECAR_BYTES)},
        ]
        tree_json = _tree_json(tree_entries, truncated=False)
        target_commit_json = _commit_json(TARGET, PARENT)
        blob_json_for_zip = _blob_json(ZIP_GIT_SHA, zip_bytes)
        dispatcher = _make_dispatcher(
            zip_bytes, sidecar_bytes,
            sha256_manifest_bytes, zip_manifest_bytes,
            target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            tree_json,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses={ZIP_GIT_SHA: blob_json_for_zip},
            raw_responses={
                PKG_DIR_D2 + "/README.md": (b"README content", False),
                PKG_DIR_D2 + "/F03_FILE.zip": (zip_bytes, True),
                PKG_DIR_D2 + "/F03_FILE.zip.sha256": (sidecar_bytes, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (sha256_manifest_bytes, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (zip_manifest_bytes, True),
            },
        )
        ok, out = _run_capture(
            _namespace(target_commit=TARGET, expected_parent=PARENT,
                       check_main_descends=True, expected_inventory=EXPECTED_INVENTORY_D2),
            dispatcher,
        )
        self.assertTrue(ok, f"full success should be VERIFIED: {out}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
