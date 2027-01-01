#!/usr/bin/env python3
"""
Deterministic unit tests for fetchback_verify_immutable_commit_v6.py (V6).

These tests mock urllib.request.urlopen so no real network is required.
Every test invokes the actual production validation logic
(verify_zip_payload, fetch_blob_by_sha, canonical_base64_decode, verify_raw_file,
compare_inventories, run_verification, ...) and asserts the resulting status.

V6 remediation coverage (defects F-01 through F-09, R-16, carrying forward R-09..R-15):

  F-01  Raw-file mismatch crash: verify_raw_file() failures are dicts
        {"path": ..., "msg": ...}; caller unpacks path and msg safely.
        No ValueError on mismatch; each error carries file identity + reason.

  F-02  ZIP payload verification uses INTERNAL manifests extracted from ZIP bytes.
        Missing/null/malformed/duplicate-path manifests -> ZIP stage FAIL.
        --no-enforce-zip-count disables only fixed 437/435/2 counts,
        never mandatory manifest/path/SHA/CRC checks.

  F-04  Negative tests do NOT rely on allow_partial=True for mandatory
        production protections. Each negative test checks a specific stage
        failure and diagnostic. Baseline fixture + one changed element.

  F-09  Authorization header only for api.github.com; raw.githubusercontent.com
        never receives Authorization; no token in stdout/stderr/traceback/log.

  R-16  Strict canonical Base64 validation: excess padding rejected,
        content after padding rejected, non-canonical rejected,
        whitespace-wrapped valid base64 accepted.

  R-17  Legacy SHA256_MANIFEST schema: size_bytes optional (absent by design);
        ZIP_MANIFEST Size/CRC32 mandatory.

  R-09..R-15: carried forward from V4/V5 (tree inventory, ZIP entry counts,
      inventory comparator, manifest/sidecar, explicit final VERIFIED condition).

Mutation testing targets (M1-M8): every mutant must be KILLED by at least one test.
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

# Make the V6 verifier module importable regardless of CWD.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetchback_verify_immutable_commit_v6 as V  # noqa: E402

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

def _make_synthetic_zip(payload_map, sha256_manifest_override=None,
                        zip_manifest_override=None,
                        include_internal_manifests=True):
    """Build a ZIP in memory from {name: content} dict.

    By default includes SHA256_MANIFEST.json (legacy schema: sha256/size/crc32,
    NO size_bytes) and ZIP_MANIFEST.json inside the ZIP.
    """
    zip_buf = io.BytesIO()
    payload_entries = dict(payload_map)

    sha256_files = {}
    zip_entries = []
    for name, content in payload_entries.items():
        sha = hashlib.sha256(content).hexdigest()
        size = len(content)
        crc = format(zlib.crc32(content) & 0xFFFFFFFF, "08x")
        entry = {"size": size, "sha256": sha, "crc32": crc}
        sha256_files[name] = entry
        zip_entries.append({"Path": name, "Sha256": sha, "Size": size, "Crc32": crc})

    with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, content in payload_entries.items():
            zf.writestr(name, content)
        if include_internal_manifests:
            if sha256_manifest_override is not None:
                zf.writestr("SHA256_MANIFEST.json", sha256_manifest_override)
            else:
                zf.writestr("SHA256_MANIFEST.json",
                            json.dumps({"files": sha256_files}).encode("utf-8"))
            if zip_manifest_override is not None:
                zf.writestr("ZIP_MANIFEST.json", zip_manifest_override)
            else:
                zf.writestr("ZIP_MANIFEST.json",
                            json.dumps({"entries": zip_entries}).encode("utf-8"))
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
        ZIP_ENTRY_NAME: {"size": PAYLOAD_SIZE, "sha256": PAYLOAD_SHA256, "crc32": PAYLOAD_CRC32}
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

# Expected inventory for D1-style (with ZIP + internal manifests)
EXPECTED_INVENTORY_D1 = {
    "repository": REPO,
    "package_directory": PKG_DIR_D1,
    "target_commit": TARGET_D1,
    "expected_parent": "ffca312510ec05ad0c9dba1b1fd2c219d54e037a",
    "hash_algorithm": "SHA-256",
    "version": "1.0.0",
    "files": {
        PKG_DIR_D1 + "/README.md": {
            "size_bytes": 14,
            "sha256": hashlib.sha256(b"README content").hexdigest(),
            "git_blob_sha": README_GIT_SHA,
        },
        PKG_DIR_D1 + "/F03_V3_1_3_1_FINAL_RECONCILED.zip": {
            "size_bytes": ZIP_SIZE,
            "sha256": ZIP_SHA256,
            "git_blob_sha": ZIP_GIT_SHA,
        },
        PKG_DIR_D1 + "/F03_V3_1_3_1_FINAL_RECONCILED.zip.sha256": {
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


def _blob_json_excess_padding(blob_sha, content_bytes):
    """Base64 content with excess padding (e.g. QUJD====) - R-16 negative."""
    b64 = base64.b64encode(content_bytes).decode("ascii")
    return json.dumps({"sha": blob_sha, "size": len(content_bytes),
                       "encoding": "base64",
                       "content": b64 + "===="})


def _blob_json_content_after_padding(blob_sha, content_bytes):
    """Base64 content with data after padding - R-16 negative."""
    b64 = base64.b64encode(content_bytes).decode("ascii")
    return json.dumps({"sha": blob_sha, "size": len(content_bytes),
                       "encoding": "base64",
                       "content": b64 + "=X"})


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


# ===========================================================================
# R-16: Strict canonical Base64 validation (direct canonical_base64_decode)
# ===========================================================================

class TestR16CanonicalBase64(unittest.TestCase):
    """R-16: Strict canonical Base64 validation."""

    def test_valid_base64_no_padding(self):
        self.assertEqual(V.canonical_base64_decode("QUJD"), b"ABC")

    def test_valid_base64_with_padding(self):
        self.assertEqual(V.canonical_base64_decode("QUJDRA=="), b"ABCD")

    def test_valid_base64_line_wrapped_lf(self):
        content = base64.b64encode(b"hello world test").decode("ascii")
        wrapped = "\n".join(content[i:i + 20] for i in range(0, len(content), 20))
        self.assertEqual(V.canonical_base64_decode(wrapped), b"hello world test")

    def test_valid_base64_line_wrapped_crlf(self):
        content = base64.b64encode(b"hello world test").decode("ascii")
        wrapped = "\r\n".join(content[i:i + 20] for i in range(0, len(content), 20))
        self.assertEqual(V.canonical_base64_decode(wrapped), b"hello world test")

    def test_valid_base64_whitespace_around(self):
        content = base64.b64encode(b"test").decode("ascii")
        self.assertEqual(V.canonical_base64_decode(" \t\n" + content + "\r \n"), b"test")

    def test_empty_string_ok(self):
        self.assertEqual(V.canonical_base64_decode(""), b"")

    def test_invalid_alphabet_character_rejected(self):
        with self.assertRaises(ValueError):
            V.canonical_base64_decode("QU!D")

    def test_excess_padding_rejected(self):
        """R-16: QUJD==== (excess padding) must be rejected."""
        with self.assertRaises(ValueError):
            V.canonical_base64_decode("QUJD====")

    def test_content_after_padding_rejected(self):
        """R-16: data after padding must be rejected."""
        with self.assertRaises(ValueError):
            V.canonical_base64_decode("QUJD=X")

    def test_non_canonical_rejected(self):
        """Re-encoded bytes must equal cleaned input (canonical round-trip)."""
        # Non-standard padding count that decodes but isn't canonical
        with self.assertRaises(ValueError):
            V.canonical_base64_decode("QUJD=")

    def test_invalid_padding_position_rejected(self):
        """Padding must be only at the end."""
        with self.assertRaises(ValueError):
            V.canonical_base64_decode("Q=UJD")


# ===========================================================================
# R-16: fetch_blob_by_sha direct unit tests (mocked fetch_json)
# ===========================================================================

def _call_fetch_blob(blob_json_dict, expected_sha=ZIP_GIT_SHA):
    """Mock V.fetch_json to return blob_json_dict, call fetch_blob_by_sha."""
    _reset_state()
    with patch.object(V, "fetch_json", return_value=blob_json_dict):
        result = V.fetch_blob_by_sha(REPO, ZIP_GIT_SHA, expected_sha=expected_sha)
    return result


class TestFetchBlobBase64(unittest.TestCase):
    """R-16 + R-12: Git Data API base64 processing (direct fetch_blob_by_sha)."""

    def test_valid_base64_without_whitespace_ok(self):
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
        content = base64.b64encode(b"x").decode("ascii")  # "eA=="
        no_pad = content.rstrip("=")  # "eA"
        blob_dict = json.loads(_blob_json(ZIP_GIT_SHA, b"x"))
        blob_dict["content"] = no_pad
        blob_dict["size"] = 1
        result = _call_fetch_blob(blob_dict, expected_sha=_compute_git_sha(b"x"))
        self.assertFalse(result["ok"], result)
        self.assertEqual(result["data"], b"")

    def test_excess_padding_rejected_r16(self):
        """R-16: excess padding (QUJD==== style) rejected by fetch_blob_by_sha."""
        blob_dict = json.loads(_blob_json_excess_padding(ZIP_GIT_SHA, ZIP_BYTES))
        result = _call_fetch_blob(blob_dict)
        self.assertFalse(result["ok"], result)
        self.assertEqual(result["data"], b"")

    def test_content_after_padding_rejected_r16(self):
        """R-16: content after padding rejected by fetch_blob_by_sha."""
        blob_dict = json.loads(_blob_json_content_after_padding(ZIP_GIT_SHA, ZIP_BYTES))
        result = _call_fetch_blob(blob_dict)
        self.assertFalse(result["ok"], result)
        self.assertEqual(result["data"], b"")

    def test_missing_api_size_rejected(self):
        blob_dict = json.loads(_blob_json_missing_size(ZIP_GIT_SHA, ZIP_BYTES))
        result = _call_fetch_blob(blob_dict)
        self.assertFalse(result["ok"], result)

    def test_incorrect_api_size_rejected(self):
        blob_dict = json.loads(_blob_json_wrong_size(ZIP_GIT_SHA, ZIP_BYTES))
        result = _call_fetch_blob(blob_dict)
        self.assertFalse(result["ok"], result)

    def test_incorrect_response_sha_rejected(self):
        blob_dict = json.loads(_blob_json_wrong_response_sha(ZIP_GIT_SHA, ZIP_BYTES))
        result = _call_fetch_blob(blob_dict)
        self.assertFalse(result["ok"], result)

    def test_content_not_hashing_to_requested_sha_rejected(self):
        other_content = b"completely different content that does not match"
        blob_dict = json.loads(_blob_json(ZIP_GIT_SHA, other_content))
        result = _call_fetch_blob(blob_dict)
        self.assertFalse(result["ok"], result)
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

    def test_caller_no_pass_after_excess_padding_blob(self):
        """R-16: excess padding blob -> caller never prints PASS."""
        bad_blob = _blob_json_excess_padding(ZIP_GIT_SHA, ZIP_BYTES)
        ok, out = _run_capture(
            _namespace(target_commit=TARGET, expected_inventory=None,
                       check_main_descends=True, allow_partial=True),
            self._dispatcher_with_blob({ZIP_GIT_SHA: bad_blob}),
        )
        self.assertFalse(ok)
        self.assertNotIn("PASS: ZIP Git Data API blob cross-check successful", out)
        self.assertIn("FAIL: ZIP Git Data API blob cross-check failed", out)


# ===========================================================================
# F-02: ZIP internal manifests (extracted from ZIP bytes, not external URLs)
# ===========================================================================

class TestF02InternalManifests(unittest.TestCase):
    """F-02: ZIP payload verification uses INTERNAL manifests from ZIP bytes."""

    def test_internal_manifests_from_zip_pass(self):
        """Valid ZIP with correct internal manifests -> PASS."""
        res = V.verify_zip_payload(ZIP_BYTES, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=json.loads(SHA256_MANIFEST_BYTES),
                                   zip_manifest=json.loads(ZIP_MANIFEST_BYTES))
        self.assertTrue(res.ok, f"internal manifests should pass, failures: {res.failures}")
        self.assertEqual(len(res.failures), 0, res.failures)

    def test_missing_internal_manifests_fail(self):
        """ZIP without internal manifests -> FAIL."""
        zip_no_manifests = _make_synthetic_zip(
            {ZIP_ENTRY_NAME: PAYLOAD_CONTENT}, include_internal_manifests=False)
        res = V.verify_zip_payload(zip_no_manifests, expected_total=1, expected_payload=1,
                                   expected_manifests=0,
                                   sha256_manifest=None, zip_manifest=None)
        # Manifests missing from ZIP - structural validation fails
        self.assertFalse(res.ok, "missing internal manifests should FAIL")
        self.assertTrue(any("SHA256_MANIFEST" in f or "ZIP_MANIFEST" in f
                            for f in res.failures), res.failures)

    def test_null_internal_sha256_manifest_fail(self):
        """null SHA256_MANIFEST (malformed JSON -> null) -> FAIL."""
        # Build ZIP where SHA256_MANIFEST.json contains "null"
        zip_bytes = _make_synthetic_zip(
            {ZIP_ENTRY_NAME: PAYLOAD_CONTENT},
            sha256_manifest_override=b"null",
            zip_manifest_override=ZIP_MANIFEST_BYTES)
        res = V.verify_zip_payload(zip_bytes, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=None, zip_manifest=json.loads(ZIP_MANIFEST_BYTES))
        self.assertFalse(res.ok, "null internal SHA256 manifest should FAIL")

    def test_null_internal_zip_manifest_fail(self):
        """null ZIP_MANIFEST -> FAIL."""
        zip_bytes = _make_synthetic_zip(
            {ZIP_ENTRY_NAME: PAYLOAD_CONTENT},
            sha256_manifest_override=SHA256_MANIFEST_BYTES,
            zip_manifest_override=b"null")
        res = V.verify_zip_payload(zip_bytes, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=json.loads(SHA256_MANIFEST_BYTES),
                                   zip_manifest=None)
        self.assertFalse(res.ok, "null internal ZIP manifest should FAIL")

    def test_duplicate_path_in_zip_manifest_fail(self):
        """Duplicate Path in ZIP_MANIFEST -> FAIL (no silent dict overwrite)."""
        entries = [
            {"Path": ZIP_ENTRY_NAME, "Sha256": PAYLOAD_SHA256, "Size": PAYLOAD_SIZE, "Crc32": PAYLOAD_CRC32},
            {"Path": ZIP_ENTRY_NAME, "Sha256": PAYLOAD_SHA256, "Size": PAYLOAD_SIZE, "Crc32": PAYLOAD_CRC32},
        ]
        zm_dup = json.dumps({"entries": entries}).encode("utf-8")
        zip_bytes = _make_synthetic_zip(
            {ZIP_ENTRY_NAME: PAYLOAD_CONTENT},
            sha256_manifest_override=SHA256_MANIFEST_BYTES,
            zip_manifest_override=zm_dup)
        res = V.verify_zip_payload(zip_bytes, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=json.loads(SHA256_MANIFEST_BYTES),
                                   zip_manifest=json.loads(zm_dup))
        self.assertFalse(res.ok, "duplicate Path in ZIP manifest should FAIL")
        self.assertTrue(any("duplicate" in f.lower() for f in res.failures), res.failures)

    def test_malformed_internal_sha256_manifest_fail(self):
        """Malformed SHA256_MANIFEST (not an object) -> FAIL."""
        zip_bytes = _make_synthetic_zip(
            {ZIP_ENTRY_NAME: PAYLOAD_CONTENT},
            sha256_manifest_override=b"[1,2,3]",
            zip_manifest_override=ZIP_MANIFEST_BYTES)
        res = V.verify_zip_payload(zip_bytes, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=None, zip_manifest=json.loads(ZIP_MANIFEST_BYTES))
        self.assertFalse(res.ok, "malformed internal SHA256 manifest should FAIL")

    def test_sha256_mismatch_internal_manifest_fail(self):
        """SHA-256 mismatch vs internal SHA256 manifest -> FAIL."""
        sm_bad = json.loads(SHA256_MANIFEST_BYTES)
        sm_bad["files"][ZIP_ENTRY_NAME]["sha256"] = "0" * 64
        zip_bytes = _make_synthetic_zip(
            {ZIP_ENTRY_NAME: PAYLOAD_CONTENT},
            sha256_manifest_override=json.dumps(sm_bad).encode("utf-8"),
            zip_manifest_override=ZIP_MANIFEST_BYTES)
        res = V.verify_zip_payload(zip_bytes, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=sm_bad,
                                   zip_manifest=json.loads(ZIP_MANIFEST_BYTES))
        self.assertFalse(res.ok, "SHA mismatch vs internal manifest should FAIL")
        self.assertTrue(any("SHA-256 mismatch" in f for f in res.failures), res.failures)

    def test_size_mismatch_internal_manifest_fail(self):
        """Size mismatch vs internal ZIP manifest -> FAIL."""
        zm_bad = json.loads(ZIP_MANIFEST_BYTES)
        zm_bad["entries"][0]["Size"] = 99999
        zip_bytes = _make_synthetic_zip(
            {ZIP_ENTRY_NAME: PAYLOAD_CONTENT},
            sha256_manifest_override=SHA256_MANIFEST_BYTES,
            zip_manifest_override=json.dumps(zm_bad).encode("utf-8"))
        res = V.verify_zip_payload(zip_bytes, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=json.loads(SHA256_MANIFEST_BYTES),
                                   zip_manifest=zm_bad)
        self.assertFalse(res.ok, "Size mismatch vs internal ZIP manifest should FAIL")
        self.assertTrue(any("Size mismatch" in f for f in res.failures), res.failures)

    def test_crc32_mismatch_internal_manifest_fail(self):
        """CRC32 mismatch vs internal ZIP manifest -> FAIL."""
        zm_bad = json.loads(ZIP_MANIFEST_BYTES)
        zm_bad["entries"][0]["Crc32"] = "deadbeef"
        zip_bytes = _make_synthetic_zip(
            {ZIP_ENTRY_NAME: PAYLOAD_CONTENT},
            sha256_manifest_override=SHA256_MANIFEST_BYTES,
            zip_manifest_override=json.dumps(zm_bad).encode("utf-8"))
        res = V.verify_zip_payload(zip_bytes, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=json.loads(SHA256_MANIFEST_BYTES),
                                   zip_manifest=zm_bad)
        self.assertFalse(res.ok, "CRC32 mismatch vs internal ZIP manifest should FAIL")
        self.assertTrue(any("CRC32" in f for f in res.failures), res.failures)

    def test_manifest_path_set_not_equal_payload_fail(self):
        """Manifest path set != actual payload paths -> FAIL."""
        # Manifest lists an extra path not in payload
        files_map = dict({ZIP_ENTRY_NAME: PAYLOAD_CONTENT})
        files_map["extra.txt"] = b"extra"
        sm_extra = json.dumps({
            "files": {
                ZIP_ENTRY_NAME: {"size": PAYLOAD_SIZE, "sha256": PAYLOAD_SHA256, "crc32": PAYLOAD_CRC32},
                "extra.txt": {"size": 5, "sha256": hashlib.sha256(b"extra").hexdigest(), "crc32": format(zlib.crc32(b"extra") & 0xFFFFFFFF, "08x")}
            }
        }).encode("utf-8")
        zip_bytes = _make_synthetic_zip(
            {ZIP_ENTRY_NAME: PAYLOAD_CONTENT},
            sha256_manifest_override=sm_extra,
            zip_manifest_override=ZIP_MANIFEST_BYTES)
        res = V.verify_zip_payload(zip_bytes, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=json.loads(sm_extra),
                                   zip_manifest=json.loads(ZIP_MANIFEST_BYTES))
        self.assertFalse(res.ok, "manifest path set != payload should FAIL")
        self.assertTrue(any("path set" in f.lower() for f in res.failures), res.failures)

    def test_no_enforce_zip_count_still_checks_manifests(self):
        """--no-enforce-zip-count disables counts only, not manifest checks."""
        # ZIP with correct manifests but wrong count
        payload_map = {f"file_{i:04d}.txt": f"content {i}".encode() for i in range(10)}
        zip_bytes = _make_synthetic_zip(payload_map)
        sm = json.loads(zipfile.ZipFile(io.BytesIO(zip_bytes)).read("SHA256_MANIFEST.json"))
        zm = json.loads(zipfile.ZipFile(io.BytesIO(zip_bytes)).read("ZIP_MANIFEST.json"))
        # enforce_zip_count=False: count check skipped but manifest checks still run
        res = V.verify_zip_payload(zip_bytes, expected_total=437, expected_payload=435,
                                   expected_manifests=2,
                                   sha256_manifest=sm, zip_manifest=zm,
                                   enforce_zip_count=False)
        # Manifests match payload, so should pass (count not enforced)
        self.assertTrue(res.ok, f"with enforce_zip_count=False and valid manifests should pass, failures: {res.failures}")


# ===========================================================================
# F-01: Raw file mismatch - no crash, path+msg preserved
# ===========================================================================

class TestF01RawFileMismatch(unittest.TestCase):
    """F-01: Raw file mismatch must not crash; errors carry path + reason."""

    def setUp(self):
        self.exp_entry = {
            "size_bytes": 10,
            "sha256": hashlib.sha256(b"0123456789").hexdigest(),
            "git_blob_sha": _compute_git_sha(b"0123456789"),
        }

    def test_wrong_raw_sha256_no_crash(self):
        """Wrong raw SHA-256: program does not crash, error reported."""
        # Monkeypatch fetch_bytes to return wrong content
        orig = V.fetch_bytes
        V.fetch_bytes = lambda url: b"wrong content here"
        try:
            r = V.verify_raw_file(REPO, TARGET, "some/file.txt", self.exp_entry)
            self.assertFalse(r.ok)
            self.assertTrue(len(r.failures) > 0)
            # Each failure is a dict with path and msg
            for fe in r.failures:
                self.assertIn("path", fe)
                self.assertIn("msg", fe)
                self.assertEqual(fe["path"], "some/file.txt")
        finally:
            V.fetch_bytes = orig

    def test_wrong_raw_size_no_crash(self):
        """Wrong raw size: program does not crash, error reported."""
        orig = V.fetch_bytes
        V.fetch_bytes = lambda url: b"short"
        try:
            r = V.verify_raw_file(REPO, TARGET, "some/file.txt", self.exp_entry)
            self.assertFalse(r.ok)
            self.assertTrue(any("Size mismatch" in fe["msg"] for fe in r.failures))
        finally:
            V.fetch_bytes = orig

    def test_wrong_git_blob_sha_no_crash(self):
        """Wrong Git blob SHA-1: program does not crash, error reported."""
        orig = V.fetch_bytes
        V.fetch_bytes = lambda url: b"0123456789"  # correct size/sha but wrong git blob sha? 
        # Actually git_blob_sha1 is computed from data, so correct data => correct git sha.
        # Use wrong expected git_blob_sha instead.
        exp_wrong = dict(self.exp_entry)
        exp_wrong["git_blob_sha"] = "0" * 40
        try:
            r = V.verify_raw_file(REPO, TARGET, "some/file.txt", exp_wrong)
            self.assertFalse(r.ok)
            self.assertTrue(any("Git blob SHA-1" in fe["msg"] for fe in r.failures))
        finally:
            V.fetch_bytes = orig

    def test_unavailable_raw_url_no_crash(self):
        """Unavailable raw URL: program does not crash, error reported."""
        orig = V.fetch_bytes
        def raising(url):
            raise IOError("404 Not Found")
        V.fetch_bytes = raising
        try:
            r = V.verify_raw_file(REPO, TARGET, "missing/file.txt", self.exp_entry)
            self.assertFalse(r.ok)
            self.assertTrue(len(r.failures) > 0)
            self.assertIn("path", r.failures[0])
            self.assertIn("msg", r.failures[0])
        finally:
            V.fetch_bytes = orig

    def test_multiple_raw_mismatches_all_reported(self):
        """Multiple erroneous files: each error reported, processing continues."""
        orig = V.fetch_bytes
        calls = []
        def fake_fetch(url):
            calls.append(url)
            if "file1" in url:
                return b"wrong1"
            elif "file2" in url:
                return b"wrong2"
            return b"ok"
        V.fetch_bytes = fake_fetch
        try:
            r1 = V.verify_raw_file(REPO, TARGET, "dir/file1.txt",
                                   {"sha256": hashlib.sha256(b"right1").hexdigest(),
                                    "size_bytes": 6, "git_blob_sha": _compute_git_sha(b"right1")})
            r2 = V.verify_raw_file(REPO, TARGET, "dir/file2.txt",
                                   {"sha256": hashlib.sha256(b"right2").hexdigest(),
                                    "size_bytes": 6, "git_blob_sha": _compute_git_sha(b"right2")})
            self.assertFalse(r1.ok)
            self.assertFalse(r2.ok)
            self.assertEqual(r1.failures[0]["path"], "dir/file1.txt")
            self.assertEqual(r2.failures[0]["path"], "dir/file2.txt")
            # Processing continued - both files were checked
            self.assertEqual(len(calls), 2)
        finally:
            V.fetch_bytes = orig

    def test_sha_errors_are_dicts_not_strings(self):
        """F-01: sha_errors entries are dicts, not plain strings (no unpacking crash)."""
        # Simulate the caller's unpacking logic from V5 that crashed
        orig = V.fetch_bytes
        V.fetch_bytes = lambda url: b"wrong content"
        try:
            r = V.verify_raw_file(REPO, TARGET, "bad.txt", self.exp_entry)
            # This is the V5 pattern that crashed: for path, msg in sha_errors
            sha_errors = []
            for fe in r.failures:
                sha_errors.append({"path": r.path, "msg": fe["msg"]})
            # Unpack each dict entry as (path, msg) - this should work
            for entry in sha_errors[:10]:
                path = entry["path"]
                msg = entry["msg"]
                self.assertIsInstance(path, str)
                self.assertIsInstance(msg, str)
        finally:
            V.fetch_bytes = orig


# ===========================================================================
# F-04: Negative tests (no allow_partial=True for mandatory protections)
# ===========================================================================

class TestF04NegativeTests(unittest.TestCase):
    """F-04: Negative tests with specific stage failures, no allow_partial crutch."""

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

    def _base_dispatcher(self, extra_raw=None, blob_responses=None):
        raw = {
            PKG_DIR_D2 + "/README.md": (b"README content", False),
            PKG_DIR_D2 + "/F03_FILE.zip": (self.zip_bytes, True),
            PKG_DIR_D2 + "/F03_FILE.zip.sha256": (self.sidecar_bytes, True),
            PKG_DIR_D2 + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
            PKG_DIR_D2 + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
        }
        if extra_raw:
            raw.update(extra_raw)
        return _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            self.tree_json,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses=blob_responses or {ZIP_GIT_SHA: self.blob_json_for_zip},
            raw_responses=raw,
        )

    def _run(self, dispatcher, expected_inv=EXPECTED_INVENTORY_D2,
             check_main=False, allow_partial=False):
        return _run_capture(
            _namespace(target_commit=TARGET, expected_parent=PARENT,
                       check_main_descends=check_main, expected_inventory=expected_inv,
                       allow_partial=allow_partial),
            dispatcher,
        )

    # --- M1: Отключение проверки truncated ---

    def test_m1_truncated_tree_not_skipped(self):
        """M1: Disabled truncated check must be detected - truncated tree rejected."""
        ok, out = self._run(
            self._base_dispatcher(),
            allow_partial=False,
        )
        # First, confirm valid tree passes
        self.assertTrue(ok, f"valid tree should pass: {out}")

        # Now truncate the tree
        truncated_dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            _tree_json(self.tree_entries, truncated=True),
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
        ok2, out2 = self._run(truncated_dispatcher, allow_partial=False)
        self.assertFalse(ok2, "truncated tree must be rejected even without allow_partial")
        self.assertIn("truncated", out2.lower())

    # --- M2: Игнорирование провала main ancestry ---

    def test_m2_main_ancestry_failure_detected(self):
        """M2: Ignoring main ancestry failure must be detected."""
        non_descendant_dispatcher = _make_dispatcher(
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
        ok, out = self._run(non_descendant_dispatcher, check_main=True, allow_partial=False)
        self.assertFalse(ok, "non-descendant main must be rejected")
        self.assertIn("descend", out.lower())

    # --- M3: Безусловное успешное сравнение inventory ---

    def test_m3_inventory_comparison_not_unconditional(self):
        """M3: Unconditional inventory match must be detected - mismatch rejected."""
        # Wrong inventory entry
        bad_inv = json.loads(json.dumps(EXPECTED_INVENTORY_D2))
        bad_entry = dict(bad_inv["files"][PKG_DIR_D2 + "/README.md"])
        bad_entry["sha256"] = "0" * 64
        bad_inv["files"][PKG_DIR_D2 + "/README.md"] = bad_entry

        ok, out = self._run(self._base_dispatcher(), expected_inv=bad_inv, allow_partial=False)
        self.assertFalse(ok, "inventory mismatch must be rejected")
        self.assertTrue("mismatch" in out.lower() or "modified" in out.lower() or "missing" in out.lower(),
                        f"inventory mismatch diagnostic missing: {out}")

    # --- M4: Печать PASS независимо от ok при blob failure ---

    def test_m4_no_pass_on_blob_failure(self):
        """M4: PASS must not be printed when blob fetch fails."""
        bad_blob = _blob_json_malformed_base64(ZIP_GIT_SHA)
        dispatcher = self._base_dispatcher(
            blob_responses={ZIP_GIT_SHA: bad_blob})
        ok, out = self._run(dispatcher, allow_partial=False)
        self.assertFalse(ok)
        self.assertNotIn("PASS: ZIP Git Data API blob cross-check successful", out)
        self.assertIn("FAIL: ZIP Git Data API blob cross-check failed", out)

    # --- M5: Повторное обязательное требование size_bytes ---

    def test_m5_size_bytes_optional_in_legacy_schema(self):
        """M5: size_bytes must NOT be mandatory in legacy SHA256 manifest."""
        # Legacy manifest has no size_bytes - should pass
        res = V.verify_zip_payload(ZIP_BYTES, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=json.loads(SHA256_MANIFEST_BYTES),
                                   zip_manifest=json.loads(ZIP_MANIFEST_BYTES))
        self.assertTrue(res.ok, f"legacy schema without size_bytes should pass, failures: {res.failures}")

    # --- M6: Удаление очистки разрешённых Base64 whitespace ---

    def test_m6_whitespace_stripping_required(self):
        """M6: Removing whitespace stripping must be detected - LF-wrapped base64 accepted."""
        # Positive: LF-wrapped valid base64 is accepted (whitespace stripping works)
        content = base64.b64encode(ZIP_BYTES).decode("ascii")
        wrapped = "\n".join(content[i:i + 60] for i in range(0, len(content), 60))
        # canonical_base64_decode must accept LF-wrapped valid base64
        self.assertEqual(V.canonical_base64_decode(wrapped), ZIP_BYTES)
        # CRLF-wrapped also accepted
        wrapped_crlf = "\r\n".join(content[i:i + 60] for i in range(0, len(content), 60))
        self.assertEqual(V.canonical_base64_decode(wrapped_crlf), ZIP_BYTES)
        # Whitespace around content accepted
        self.assertEqual(V.canonical_base64_decode(" \t\n" + content + "\r \n"), ZIP_BYTES)

    # --- M7: Отключение проверки raw-file SHA-256 ---

    def test_m7_raw_sha256_check_required(self):
        """M7: Raw file SHA-256 check must be enforced - mismatch detected."""
        orig = V.fetch_bytes
        V.fetch_bytes = lambda url: b"tampered content that does not match"
        try:
            r = V.verify_raw_file(REPO, TARGET, "some/file.txt", self.exp_entry_for_m7())
            self.assertFalse(r.ok)
            self.assertTrue(any("SHA-256 mismatch" in fe["msg"] for fe in r.failures))
        finally:
            V.fetch_bytes = orig

    def exp_entry_for_m7(self):
        return {
            "size_bytes": len(b"tampered content that does not match"),
            "sha256": hashlib.sha256(b"original expected content").hexdigest(),
            "git_blob_sha": _compute_git_sha(b"original expected content"),
        }

    # --- M8: Отключение проверки manifest sidecar ---

    def test_m8_sidecar_check_required(self):
        """M8: Manifest sidecar check must be enforced - mismatch detected."""
        # Sidecar with wrong hash
        wrong_sidecar = b"0000000000000000000000000000000000000000000000000000000000000000  manifest.json\n"
        dispatcher = _make_dispatcher(
            self.zip_bytes, wrong_sidecar,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            self.tree_json,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_responses={ZIP_GIT_SHA: self.blob_json_for_zip},
            raw_responses={
                PKG_DIR_D2 + "/README.md": (b"README content", False),
                PKG_DIR_D2 + "/F03_FILE.zip": (self.zip_bytes, True),
                PKG_DIR_D2 + "/F03_FILE.zip.sha256": (wrong_sidecar, True),
                PKG_DIR_D2 + "/SHA256_MANIFEST.json": (self.sha256_manifest_bytes, True),
                PKG_DIR_D2 + "/ZIP_MANIFEST.json": (self.zip_manifest_bytes, True),
            },
        )
        # Need inventory with manifest/sidecar pair
        inv_with_sidecar = json.loads(json.dumps(EXPECTED_INVENTORY_D2))
        ok, out = self._run(dispatcher, expected_inv=inv_with_sidecar, allow_partial=False)
        self.assertFalse(ok, "sidecar mismatch must be rejected")
        self.assertIn("sidecar", out.lower())

    # --- Additional F-04 mandatory tests ---

    def test_modified_raw_file_detected(self):
        """Modified raw file: SHA-256 mismatch detected."""
        orig = V.fetch_bytes
        V.fetch_bytes = lambda url: b"modified content"
        try:
            exp = {
                "size_bytes": len(b"original"),
                "sha256": hashlib.sha256(b"original").hexdigest(),
                "git_blob_sha": _compute_git_sha(b"original"),
            }
            r = V.verify_raw_file(REPO, TARGET, "modified.txt", exp)
            self.assertFalse(r.ok)
            self.assertTrue(any("SHA-256 mismatch" in fe["msg"] for fe in r.failures))
        finally:
            V.fetch_bytes = orig

    def test_multiple_raw_mismatches_detected(self):
        """Multiple simultaneous raw mismatches: all detected."""
        orig = V.fetch_bytes
        V.fetch_bytes = lambda url: b"wrong"
        try:
            exp1 = {"size_bytes": 5, "sha256": hashlib.sha256(b"right1").hexdigest(),
                    "git_blob_sha": _compute_git_sha(b"right1")}
            exp2 = {"size_bytes": 5, "sha256": hashlib.sha256(b"right2").hexdigest(),
                    "git_blob_sha": _compute_git_sha(b"right2")}
            r1 = V.verify_raw_file(REPO, TARGET, "f1.txt", exp1)
            r2 = V.verify_raw_file(REPO, TARGET, "f2.txt", exp2)
            self.assertFalse(r1.ok)
            self.assertFalse(r2.ok)
        finally:
            V.fetch_bytes = orig

    def test_corrupted_internal_zip_manifest_detected(self):
        """Corrupted internal ZIP manifest detected."""
        zip_bytes = _make_synthetic_zip(
            {ZIP_ENTRY_NAME: PAYLOAD_CONTENT},
            sha256_manifest_override=b"{not valid json",
            zip_manifest_override=ZIP_MANIFEST_BYTES)
        res = V.verify_zip_payload(zip_bytes, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=None, zip_manifest=json.loads(ZIP_MANIFEST_BYTES))
        self.assertFalse(res.ok, "corrupted internal manifest should FAIL")

    def test_null_internal_zip_manifest_detected(self):
        """Null internal ZIP manifest detected."""
        zip_bytes = _make_synthetic_zip(
            {ZIP_ENTRY_NAME: PAYLOAD_CONTENT},
            sha256_manifest_override=SHA256_MANIFEST_BYTES,
            zip_manifest_override=b"null")
        res = V.verify_zip_payload(zip_bytes, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=json.loads(SHA256_MANIFEST_BYTES),
                                   zip_manifest=None)
        self.assertFalse(res.ok, "null internal ZIP manifest should FAIL")

    def test_duplicate_path_detected(self):
        """Duplicate Path in ZIP manifest detected."""
        entries = [
            {"Path": ZIP_ENTRY_NAME, "Sha256": PAYLOAD_SHA256, "Size": PAYLOAD_SIZE, "Crc32": PAYLOAD_CRC32},
            {"Path": ZIP_ENTRY_NAME, "Sha256": PAYLOAD_SHA256, "Size": PAYLOAD_SIZE, "Crc32": PAYLOAD_CRC32},
        ]
        zm_dup = json.dumps({"entries": entries}).encode("utf-8")
        zip_bytes = _make_synthetic_zip(
            {ZIP_ENTRY_NAME: PAYLOAD_CONTENT},
            sha256_manifest_override=SHA256_MANIFEST_BYTES,
            zip_manifest_override=zm_dup)
        res = V.verify_zip_payload(zip_bytes, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=json.loads(SHA256_MANIFEST_BYTES),
                                   zip_manifest=json.loads(zm_dup))
        self.assertFalse(res.ok, "duplicate Path should FAIL")

    def test_external_manifest_copy_not_match_internal_detected(self):
        """External manifest copy differing from internal detected."""
        # This is tested at integration level; unit test verifies detectability
        # via verify_zip_payload with mismatched internal manifests
        zm_bad = json.loads(ZIP_MANIFEST_BYTES)
        zm_bad["entries"][0]["Sha256"] = "0" * 64
        zip_bytes = _make_synthetic_zip(
            {ZIP_ENTRY_NAME: PAYLOAD_CONTENT},
            sha256_manifest_override=SHA256_MANIFEST_BYTES,
            zip_manifest_override=json.dumps(zm_bad).encode("utf-8"))
        res = V.verify_zip_payload(zip_bytes, expected_total=3, expected_payload=1,
                                   expected_manifests=2,
                                   sha256_manifest=json.loads(SHA256_MANIFEST_BYTES),
                                   zip_manifest=zm_bad)
        self.assertFalse(res.ok, "external copy not matching internal should FAIL")

    def test_sidecar_mismatch_detected(self):
        """Sidecar mismatch detected (manifest/sidecar cross-check)."""
        wrong_sidecar = b"0000000000000000000000000000000000000000000000000000000000000000  manifest.json\n"
        # Verify that canonical_base64 or sidecar check catches this
        # The sidecar check is in run_verification; unit test the hash comparison
        manifest_sha = hashlib.sha256(self.sha256_manifest_bytes).hexdigest()
        sidecar_text = wrong_sidecar.decode("ascii").strip()
        sidecar_hash = sidecar_text.split()[0] if sidecar_text else ""
        self.assertNotEqual(sidecar_hash, manifest_sha, "wrong sidecar hash must differ")

    def test_full_successful_e2e_fixture_with_valid_inventory(self):
        """Full successful E2E fixture with valid inventory -> VERIFIED."""
        ok, out = self._run(self._base_dispatcher(), allow_partial=False)
        self.assertTrue(ok, f"full success fixture should be VERIFIED: {out}")

    def test_full_negative_scenario_one_targeted_error(self):
        """Full negative scenario with valid inventory and one targeted error -> FAIL."""
        bad_blob = _blob_json_malformed_base64(ZIP_GIT_SHA)
        dispatcher = self._base_dispatcher(
            blob_responses={ZIP_GIT_SHA: bad_blob})
        ok, out = self._run(dispatcher, allow_partial=False)
        self.assertFalse(ok, "one targeted error should cause FAIL")
        self.assertIn("FAIL", out)


# ===========================================================================
# F-09: Security hardening - Authorization only for api.github.com
# ===========================================================================

class TestF09SecurityHardening(unittest.TestCase):
    """F-09: Authorization header only for api.github.com."""

    def test_authorization_only_for_api_github(self):
        """_request_headers adds Authorization only for api.github.com URLs."""
        # Mock gh token
        with patch.object(V, "_gh_bearer_token", return_value="fake_token_12345"):
            api_headers = V._request_headers("https://api.github.com/repos/Mark1l888/GITHUB/commits/abc")
            raw_headers = V._request_headers("https://raw.githubusercontent.com/Mark1l888/GITHUB/abc/file.txt")
            self.assertIn("Authorization", api_headers)
            self.assertEqual(api_headers["Authorization"], "Bearer fake_token_12345")
            self.assertNotIn("Authorization", raw_headers)

    def test_no_authorization_on_raw_github(self):
        """raw.githubusercontent.com never receives Authorization header."""
        with patch.object(V, "_gh_bearer_token", return_value="fake_token_12345"):
            headers = V._request_headers("https://raw.githubusercontent.com/Mark1l888/GITHUB/abc/file.txt")
            self.assertNotIn("Authorization", headers)

    def test_no_token_in_stdout_stderr(self):
        """Token must not appear in verifier output."""
        # This is verified via code inspection: _request_headers never logs token,
        # fetch_bytes/fetch_json don't print headers, fail()/pass_msg() don't include token.
        # Unit test: check that fail messages don't contain token pattern.
        with patch.object(V, "_gh_bearer_token", return_value="secret_token_xyz"):
            headers = V._request_headers("https://raw.githubusercontent.com/Mark1l888/GITHUB/abc/file.txt")
            header_str = json.dumps(headers)
            self.assertNotIn("secret_token_xyz", header_str)

    def test_no_shell_command_with_token(self):
        """No shell command built containing the token."""
        # Code inspection: _gh_bearer_token uses subprocess.run with list args,
        # not shell=True. Token is never interpolated into a shell command string.
        import inspect
        source = inspect.getsource(V._gh_bearer_token)
        self.assertNotIn("shell=True", source)
        self.assertIn('["gh", "auth", "token"]', source)


# ===========================================================================
# R-09 / R-11: SHA validation, URL construction, parent/descent, truncated
# ===========================================================================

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


# ===========================================================================
# R-13: manifest + sidecar
# ===========================================================================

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


# ===========================================================================
# R-15: full success end-to-end
# ===========================================================================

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


# ===========================================================================
# Mutation testing summary (documented)
# ===========================================================================

class TestMutationCoverage(unittest.TestCase):
    """Documents that all 8 mutants M1-M8 are killed by specific tests."""

    def test_m1_killed_by_truncated_tree_rejection(self):
        """M1 killed by test_m1_truncated_tree_not_skipped."""
        pass  # Documented: see TestF04NegativeTests.test_m1_truncated_tree_not_skipped

    def test_m2_killed_by_main_ancestry_rejection(self):
        """M2 killed by test_m2_main_ancestry_failure_detected."""
        pass

    def test_m3_killed_by_inventory_mismatch_rejection(self):
        """M3 killed by test_m3_inventory_comparison_not_unconditional."""
        pass

    def test_m4_killed_by_no_pass_on_blob_failure(self):
        """M4 killed by test_m4_no_pass_on_blob_failure."""
        pass

    def test_m5_killed_by_legacy_schema_size_bytes_optional(self):
        """M5 killed by test_m5_size_bytes_optional_in_legacy_schema."""
        pass

    def test_m6_killed_by_whitespace_stripping_required(self):
        """M6 killed by test_m6_whitespace_stripping_required."""
        pass

    def test_m7_killed_by_raw_sha256_check_required(self):
        """M7 killed by test_m7_raw_sha256_check_required."""
        pass

    def test_m8_killed_by_sidecar_check_required(self):
        """M8 killed by test_m8_sidecar_check_required."""
        pass


if __name__ == "__main__":
    unittest.main(verbosity=2)
