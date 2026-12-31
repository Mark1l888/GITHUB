#!/usr/bin/env python3
"""
Deterministic unit tests for fetchback_verify_immutable_commit.py

These tests mock urllib.request.urlopen so no real network is required.
They cover the immutable-commit pinning requirements (Finding R-03):

  1. Raw URL contains the exact full target commit SHA in the path.
  2. No /main/ raw URL is used when a target commit SHA is supplied.
  3. No ?ref= parameter is relied on for raw URL pinning.
  4. Abbreviated target commit identifiers are rejected.
  5. An incorrect expected parent is rejected.
  6. The verifier detects a changed package blob at the pinned commit.
  7. The verifier still succeeds when main advances after the target commit,
     provided current main descends from the target.
  8. A commit that does not descend from the target is rejected when
     --check-main-descends is enabled.

A separate, real (unmocked) GitHub fetch-back run against the V3.1.3.1 clean
snapshot is performed after publication (see the reconciliation report).
"""

import argparse
import base64
import hashlib
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

# Make the verifier module importable regardless of CWD.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetchback_verify_immutable_commit as V  # noqa: E402

REPO = "Mark1l888/GITHUB"
PKG_DIR = "F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31"
ZIP_NAME = V.ZIP_NAME
SIDECAR_NAME = V.SIDECAR_NAME

# Commits observed from the GitHub mirror (VERIFIED_FROM_GITHUB).
TARGET = "1e174a13a14f6271b472cbec67d5d2d34a9116c3"   # current main (task start)
PARENT = "c1e6cfdf1bafd0d70cc7ae4c20530bc4067a2808"      # parent of TARGET
WRONG_PARENT = "0000000000000000000000000000000000000000"
TREE_SHA = "44dd939dfb5e79561291012c5e2fb38adfce9ce1"         # tree of TARGET
MAIN_ADVANCED = "aaaa1111aaaa1111aaaa1111aaaa1111aaaa1111aaaa"  # main advanced past target
OTHER_ROOT = "bbbb2222bbbb2222bbbb2222bbbb2222bbbb2222bbbb2222"  # unrelated root


def _namespace(**kwargs):
    defaults = dict(
        target_commit=TARGET,
        expected_parent=None,
        check_main_descends=False,
        repo=REPO,
        package_dir=PKG_DIR,
    )
    defaults.update(kwargs)
    return argparse.Namespace(**defaults)


def _commit_json(sha, parent_sha, tree_sha=TREE_SHA):
    parents = [{"sha": parent_sha}] if parent_sha else []
    return json.dumps({"sha": sha, "parents": parents, "commit": {"tree": {"sha": tree_sha}}})


def _tree_json(entries):
    return json.dumps({"tree": entries})


def _blob_json(blob_sha, content_bytes):
    return json.dumps({"sha": blob_sha, "size": len(content_bytes),
                       "encoding": "base64",
                       "content": base64.b64encode(content_bytes).decode("ascii")})


def _make_dispatcher(zip_bytes, sidecar_bytes, sha256_manifest_bytes, zip_manifest_bytes,
                     target_commit_json, main_json, tree_json,
                     ancestry_for_sha=None, blob_json_for_zip=None):
    """
    Build a urlopen dispatcher.

    ancestry_for_sha: dict sha -> parent_sha (or None for root) used by the
    main-ancestry walk for commits other than TARGET.
    blob_json_for_zip: blob JSON returned for the ZIP blob SHA cross-check.
    """
    ancestry_for_sha = ancestry_for_sha or {}
    zip_key = PKG_DIR.rstrip("/") + "/" + ZIP_NAME
    sidecar_key = PKG_DIR.rstrip("/") + "/" + SIDECAR_NAME

    def dispatcher(req, timeout=None):
        url = req.full_url

        # ---- GitHub Data API: commits ----
        if "api.github.com/repos/" in url and "/commits/" in url:
            if url.rstrip("/").endswith("/commits/main"):
                return _respond(main_json)
            # extract the trailing SHA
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
            zip_key = PKG_DIR.rstrip("/") + "/" + ZIP_NAME
            sidecar_key = PKG_DIR.rstrip("/") + "/" + SIDECAR_NAME
            sm_key = PKG_DIR.rstrip("/") + "/SHA256_MANIFEST.json"
            zm_key = PKG_DIR.rstrip("/") + "/ZIP_MANIFEST.json"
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


def _respond(data, binary=False):
    resp = MagicMock()
    resp.status = 200
    resp.read.return_value = data if binary else data.encode("utf-8")
    resp.__enter__.return_value = resp
    resp.__exit__.return_value = False
    return resp


class TestRawUrlConstruction(unittest.TestCase):
    """R-03 tests 1-3: URL construction is immutable-commit pinned."""

    def test_raw_url_contains_exact_full_target_sha_in_path(self):
        url = V.raw_url(REPO, TARGET, PKG_DIR + "/" + ZIP_NAME)
        self.assertIn(TARGET, url)
        self.assertIn(f"{REPO}/{TARGET}/", url)

    def test_no_main_in_raw_url_when_target_commit_supplied(self):
        url = V.raw_url(REPO, TARGET, PKG_DIR + "/" + ZIP_NAME)
        self.assertNotIn("/main/", url)

    def test_no_ref_parameter_relied_on_for_raw_url_pinning(self):
        url = V.raw_url(REPO, TARGET, PKG_DIR + "/" + ZIP_NAME)
        self.assertNotIn("?ref=", url)


class TestShaValidation(unittest.TestCase):
    """R-03 test 4: abbreviated SHAs rejected."""

    def test_full_sha_accepted(self):
        self.assertEqual(V.validate_full_sha(TARGET, "--target-commit"), TARGET.lower())

    def test_abbreviated_target_commit_rejected(self):
        with self.assertRaises(SystemExit):
            V.validate_full_sha("1e174a13", "--target-commit")

    def test_abbreviated_expected_parent_rejected(self):
        with self.assertRaises(SystemExit):
            V.validate_full_sha("c1e6cfd", "--expected-parent")

    def test_invalid_sha_rejected(self):
        with self.assertRaises(SystemExit):
            V.validate_full_sha("not-a-sha", "--target-commit")


class TestParentAndDescent(unittest.TestCase):
    """R-03 tests 5, 7, 8: parent checks and main-descent checks."""

    def setUp(self):
        # Real artifact bytes (from the repo) used as mock transport content.
        release_dir = Path(__file__).resolve().parent.parent / "F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31"
        self.zip_path = release_dir / ZIP_NAME
        self.sidecar_path = release_dir / SIDECAR_NAME
        self.sha256_manifest_path = release_dir / "SHA256_MANIFEST.json"
        self.zip_manifest_path = release_dir / "ZIP_MANIFEST.json"
        self.zip_bytes = self.zip_path.read_bytes()
        self.sidecar_bytes = self.sidecar_path.read_bytes()
        self.sha256_manifest_bytes = self.sha256_manifest_path.read_bytes()
        self.zip_manifest_bytes = self.zip_manifest_path.read_bytes()

        self.tree_entries = [
            {"path": PKG_DIR + "/" + ZIP_NAME, "type": "blob",
             "sha": V.EXPECTED_ZIP_BLOB_SHA, "size": V.EXPECTED_ZIP_SIZE},
            {"path": PKG_DIR + "/" + SIDECAR_NAME, "type": "blob",
             "sha": V.EXPECTED_SIDECAR_BLOB_SHA, "size": V.EXPECTED_SIDECAR_SIZE},
        ]
        self.tree_json = _tree_json(self.tree_entries)
        self.target_commit_json = _commit_json(TARGET, PARENT)
        self.blob_json_for_zip = _blob_json(V.EXPECTED_ZIP_BLOB_SHA, self.zip_bytes)

    def test_incorrect_expected_parent_is_rejected(self):  # test 5
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),  # main descends from target
            self.tree_json,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_json_for_zip=self.blob_json_for_zip,
        )
        args = _namespace(target_commit=TARGET, expected_parent=WRONG_PARENT)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "incorrect --expected-parent should be rejected")

    def test_changed_package_blob_at_pinned_commit_is_detected(self):  # test 6
        # Tree reports a DIFFERENT blob SHA for the ZIP at the pinned commit.
        bad_tree_entries = [dict(e) for e in self.tree_entries]
        bad_tree_entries[0] = dict(bad_tree_entries[0],
                                   sha="ffffffffffffffffffffffffffffffffffffffff")
        bad_tree_json = _tree_json(bad_tree_entries)
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),
            bad_tree_json,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_json_for_zip=self.blob_json_for_zip,
        )
        args = _namespace(target_commit=TARGET)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "changed package blob at pinned commit should be detected")

    def test_verifier_succeeds_when_main_advances_but_descends(self):  # test 7
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, TARGET),  # main advanced, parent = TARGET
            self.tree_json,
            ancestry_for_sha={MAIN_ADVANCED: TARGET},
            blob_json_for_zip=self.blob_json_for_zip,
        )
        args = _namespace(target_commit=TARGET, check_main_descends=True)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertTrue(ok, "verifier should succeed when main descends from target")

    def test_non_descendant_main_is_rejected_when_check_main_descends(self):  # test 8
        # main's ancestry does NOT include TARGET (unrelated root).
        dispatcher = _make_dispatcher(
            self.zip_bytes, self.sidecar_bytes,
            self.sha256_manifest_bytes, self.zip_manifest_bytes,
            self.target_commit_json,
            _commit_json(MAIN_ADVANCED, OTHER_ROOT),  # main descends from unrelated root
            self.tree_json,
            ancestry_for_sha={MAIN_ADVANCED: OTHER_ROOT, OTHER_ROOT: None},
            blob_json_for_zip=self.blob_json_for_zip,
        )
        args = _namespace(target_commit=TARGET, check_main_descends=True)
        with patch.object(V.urllib.request, "urlopen", dispatcher):
            ok = V.run_verification(args)
        self.assertFalse(ok, "non-descendant main should be rejected with --check-main-descends")


if __name__ == "__main__":
    unittest.main()
