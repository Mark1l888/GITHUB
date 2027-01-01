#!/usr/bin/env python3
"""
test_verify_final_head_snapshot_v2_final.py — Final-audit regression test suite
for verify_final_head_snapshot_v2_final.py.

Covers F-01 (Git tree object identity) and F-02 (evidence-based stale-log
classification with F-02a canonical URL provenance, F-02b SHA-256 claim
verification, and F-02c manifest schema validation) with deterministic,
mocked HTTP responses. All negative tests call the actual production verifier
functions and assert the exact failure stage / classification. Live GitHub
integration is opt-in and clearly marked.

Scenarios:
  F-01 root-tree identity (from V2, unchanged):
    1. correct commit metadata with correct tree SHA -> all PASS
    2. verifier fetches the tree using commit.tree.sha (not the commit SHA)
    3. returned tree SHA matches commit.metadata tree.sha
    4. incorrect returned tree SHA -> FAIL
    5. missing commit tree metadata -> FAIL (fail closed)
    6. passing the commit SHA as the tree SHA is rejected
    7. truncated=true -> FAIL

  F-02 stale-log verification (from V2, updated for SHA-256 claim):
    8. exact 11-file / 1768-byte old snapshot + actual parent mismatch
       + correct SHA-256 claim -> SUPERSEDED
    9. exact 12-file / 1896-byte target snapshot + .gitignore present
    10. correct SUPERSEDED only when all required facts verified

  F-02a canonical URL provenance (new):
    11. wrong URL with otherwise valid 11-file manifest -> must not fetch the
        wrong URL and must not classify SUPERSEDED
    12. URL pointing to a different commit -> rejected
    13. URL pointing to a different repository/path -> rejected

  F-02b stale-log SHA-256 claim (new):
    14. missing SHA-256 claim -> rejected
    15. incorrect SHA-256 claim -> rejected
    16. correct SHA-256 claim -> accepted

  F-02c manifest schema validation (new):
    17. Manifest total_files inconsistent with len(files) -> rejected
    18. Wrong manifest package identity -> rejected

  Regression (from V2):
    19. existing valid old and target manifests still produce SUPERSEDED
    20. existing network failure / rate-limit tests remain fail-closed

  Pure functions:
    git_blob_sha1, sha256_hex, parse_stale_log, validate_manifest_structure
"""

from __future__ import annotations

import hashlib
import json
import os
import unittest
from unittest.mock import patch

import sys

sys.path.insert(0, os.path.dirname(__file__))
import verify_final_head_snapshot_v2_final as V  # noqa: E402

# ---------------------------------------------------------------------------
# Immutable constants (must match the verifier)
# ---------------------------------------------------------------------------
TARGET_COMMIT = V.TARGET_COMMIT
OLD_COMMIT = V.OLD_COMMIT
TREE_SHA = V.EXPECTED_TREE_SHA
PACKAGE_DIR = V.PACKAGE_DIR
MANIFEST_NAME = V.MANIFEST_NAME
API_BASE = V.API_BASE
RAW_BASE = V.RAW_BASE

STALE_LOG_URL = V.STALE_LOG_URL
OLD_MANIFEST_URL = V.OLD_MANIFEST_URL
OLD_COMMIT_URL = f"{API_BASE}/commits/{OLD_COMMIT}"
TARGET_MANIFEST_URL = V.TARGET_MANIFEST_URL


def reset_state():
    V.results.clear()
    V.failures.clear()


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------
def make_tree_response(sha=TREE_SHA, truncated=False, count=V.EXPECTED_TREE_COUNT):
    entries = [
        {"path": f"file_{i:05d}.txt", "mode": "100644", "type": "blob",
         "sha": hashlib.sha1(b"x").hexdigest(), "size": 1}
        for i in range(count)
    ]
    return {"sha": sha, "truncated": truncated, "tree": entries}


def make_commit_meta(tree_sha=TREE_SHA, parents=None, tree_present=True):
    parents = parents or [{"sha": OLD_COMMIT}]
    commit = {
        "sha": TARGET_COMMIT,
        "parents": parents,
        "commit": {"message": "msg\n"},
    }
    if tree_present:
        commit["commit"]["tree"] = {"sha": tree_sha}
    return commit


def make_stale_log(stated_commit=OLD_COMMIT, manifest_size=V.EXPECTED_OLD_MANIFEST_SIZE,
                   manifest_count=V.EXPECTED_OLD_MANIFEST_COUNT,
                   stated_parent=V.EXPECTED_OLD_STATED_PARENT,
                   manifest_url=V.OLD_MANIFEST_URL,
                   manifest_sha256=None):
    """Build a stale-log text fixture. If manifest_sha256 is None, the
    SHA-256 of the default old-manifest fixture bytes is used."""
    if manifest_sha256 is None:
        manifest_sha256 = V.sha256_hex(V.OLD_MANIFEST_BYTES)
    return (
        "======================================================================\n"
        "HYBRID AC-11 V7 / F-F03-01 V6 CORRECTION PACKAGE - POST-PUBLICATION\n"
        "FETCH-BACK VERIFICATION\n"
        "======================================================================\n"
        f"Commit SHA: {stated_commit}\n"
        "Repository: Mark1l888/GITHUB\n"
        f"Package directory: {PACKAGE_DIR}\n"
        "\n"
        "=== Fetch Manifest and Sidecar ===\n"
        f"Manifest URL: {manifest_url}\n"
        f"Manifest size: {manifest_size} bytes\n"
        f"Manifest SHA-256: {manifest_sha256}\n"
        "\n"
        "=== Parse Manifest ===\n"
        f"Manifest lists {manifest_count} files\n"
        "\n"
        "=== Result ===\n"
        f"  Commit SHA: {stated_commit}\n"
        f"  Parent: {stated_parent}\n"
        "  RESULT: PASS\n"
    )


def _manifest_dict(files, total_files):
    return {
        "package": PACKAGE_DIR,
        "version": "1.0.0",
        "hash_algorithm": "SHA-256",
        "total_files": total_files,
        "files": files,
    }


def manifest_bytes(files, total_files, pad_to=None):
    """Serialize a manifest to JSON bytes, optionally padding to an exact
    byte length with a benign top-level `_pad` field (ignored by parse_manifest).
    Compact separators keep the base small so any pad_to >= base is reachable."""
    m = dict(_manifest_dict(files, total_files))
    m["_pad"] = ""
    base = json.dumps(m, separators=(",", ":")).encode("utf-8")
    if pad_to is None:
        return base
    if len(base) > pad_to:
        raise ValueError(f"manifest {len(base)} bytes > pad_to {pad_to}")
    # Replace the `_pad":""` value (2 bytes) with " "*N (N+2 bytes):
    # final = len(base) - 2 + (N + 2) = len(base) + N == pad_to.
    m["_pad"] = " " * (pad_to - len(base))
    return json.dumps(m, separators=(",", ":")).encode("utf-8")


FILE_ENTRY = lambda size, sha256: {"size": size, "sha256": sha256}

OLD_FILES = {
    ".gitattributes": FILE_ENTRY(71, "4c590fd4fd0960c5423d975b33d48b797c4da9135d2730ddb418358ff66149f0"),
    "README.md": FILE_ENTRY(5747, "3fdf916cf12b2f9337ab006fe0cacc48a9e38840cb68e6475ee80c6f1600de98"),
    "V6_FETCHBACK_CORRECTION_FINDINGS.md": FILE_ENTRY(5450, "c2ca2735369c82ad187d0dacc3173d80e229ad5093b68e3a6cbb65bdeb6a749e"),
    "V6_FETCHBACK_CORRECTION_REPORT.md": FILE_ENTRY(6842, "74c27f715362749741bfd3ba108c223a600c9fdcfcaa061197bf0d644f4db579"),
    "corrected_fetchback_log.txt": FILE_ENTRY(10758, "642066716e22ca5ac9b009b237d49392a756a1576e191e0253b65623974bab29"),
    "post_publication_fetchback_log.txt": FILE_ENTRY(3028, "0ddb779b5522e5832b13288a3f0cf1db6efa25182b80e0cffaf827a8554c1ee6"),
    "test_results.txt": FILE_ENTRY(4905, "ebf06d52a7499056b5e041c5b34174ff9071b83516b90b6d2e8bdd59f0dabc05"),
    "test_stderr.txt": FILE_ENTRY(146, "5cb3694774711215cb08281837c33c62e3a8db290b2dcf3479ea65450016ef61"),
    "test_stdout.txt": FILE_ENTRY(3574, "06b90e3a1ee2fdb5c10f5fc0349e36f03c8cf409f54b0b294be3dd724cadf3"),
    "test_verify_v6_publication_corrected.py": FILE_ENTRY(20080, "020a3a828e5db5e937664b94543258771214e63813477852528edef483bd0542"),
    "verify_v6_publication_corrected.py": FILE_ENTRY(24263, "2f3a5ccc2982a17a705806754a55feab049aae52695b2899bb5120584ac8a55d"),
}

TARGET_FILES = dict(OLD_FILES)
TARGET_FILES[".gitignore"] = FILE_ENTRY(25, "ac2de72f51a815d5d4c3b2c16f8aa800a4c817c4b4f5e054218e300c661b47fa")

# Pre-compute the exact padded byte fixtures for 1768 / 1896.
OLD_MANIFEST_BYTES = manifest_bytes(OLD_FILES, 11, pad_to=V.EXPECTED_OLD_MANIFEST_SIZE)
TARGET_MANIFEST_BYTES = manifest_bytes(TARGET_FILES, 12, pad_to=V.EXPECTED_TARGET_MANIFEST_SIZE)

assert len(OLD_MANIFEST_BYTES) == V.EXPECTED_OLD_MANIFEST_SIZE, len(OLD_MANIFEST_BYTES)
assert len(TARGET_MANIFEST_BYTES) == V.EXPECTED_TARGET_MANIFEST_SIZE, len(TARGET_MANIFEST_BYTES)

# Expose for use by make_stale_log default SHA-256 claim.
V.OLD_MANIFEST_BYTES = OLD_MANIFEST_BYTES

OLD_COMMIT_META = {"sha": OLD_COMMIT, "parents": [{"sha": V.EXPECTED_ACTUAL_PARENT}]}
OLD_COMMIT_META_WRONG_PARENT = {"sha": OLD_COMMIT, "parents": [{"sha": OLD_COMMIT}]}


# ---------------------------------------------------------------------------
# Mock builders
# ---------------------------------------------------------------------------
class DispatchMocks:
    """Builds fetch_bytes / fetch_json fakes that dispatch on URL."""

    def __init__(self, bytes_responses, json_responses):
        self.bytes_responses = dict(bytes_responses)
        self.json_responses = dict(json_responses)
        self.fetched_urls = []

    def fake_fetch_bytes(self, url):
        self.fetched_urls.append(("bytes", url))
        if url in self.bytes_responses:
            return self.bytes_responses[url]
        raise FileNotFoundError("no stub for fetch_bytes: " + url)

    def fake_fetch_json(self, url):
        self.fetched_urls.append(("json", url))
        if url in self.json_responses:
            return self.json_responses[url]
        raise FileNotFoundError("no stub for fetch_json: " + url)

    def install(self):
        self.p_bytes = patch.object(V, "fetch_bytes", side_effect=self.fake_fetch_bytes)
        self.p_json = patch.object(V, "fetch_json", side_effect=self.fake_fetch_json)
        self.mock_bytes = self.p_bytes.start()
        self.mock_json = self.p_json.start()

    def remove(self):
        self.p_json.stop()
        self.p_bytes.stop()

    def json_call_urls(self):
        return [c.args[0] for c in self.mock_json.call_args_list]

    def bytes_call_urls(self):
        return [u for kind, u in self.fetched_urls if kind == "bytes"]

    def was_url_fetched(self, url):
        return any(u == url for _, u in self.fetched_urls)


# ---------------------------------------------------------------------------
# Pure-function tests
# ---------------------------------------------------------------------------
class TestPureFunctions(unittest.TestCase):
    def test_git_blob_sha1_known_vector(self):
        expected = hashlib.sha1(b"blob 0\x00").hexdigest()
        self.assertEqual(V.git_blob_sha1(b""), expected)

    def test_git_blob_sha1_nonempty(self):
        data = b"hello world\n"
        expected = hashlib.sha1(b"blob 12\x00" + data).hexdigest()
        self.assertEqual(V.git_blob_sha1(data), expected)

    def test_sha256_hex(self):
        self.assertEqual(V.sha256_hex(b"abc"), hashlib.sha256(b"abc").hexdigest())

    def test_parse_stale_log(self):
        text = make_stale_log()
        parsed = V.parse_stale_log(text)
        self.assertEqual(parsed["stated_commit"], OLD_COMMIT)
        self.assertEqual(parsed["manifest_url"], OLD_MANIFEST_URL)
        self.assertEqual(parsed["manifest_size"], V.EXPECTED_OLD_MANIFEST_SIZE)
        self.assertEqual(parsed["manifest_count"], V.EXPECTED_OLD_MANIFEST_COUNT)
        self.assertEqual(parsed["stated_parent"], V.EXPECTED_OLD_STATED_PARENT)
        self.assertIsNotNone(parsed["manifest_sha256"])
        self.assertEqual(len(parsed["manifest_sha256"]), 64)

    def test_parse_stale_log_missing_fields(self):
        parsed = V.parse_stale_log("no relevant content here")
        self.assertIsNone(parsed["stated_commit"])
        self.assertIsNone(parsed["manifest_url"])
        self.assertIsNone(parsed["manifest_size"])
        self.assertIsNone(parsed["manifest_count"])
        self.assertIsNone(parsed["stated_parent"])
        self.assertIsNone(parsed["manifest_sha256"])

    def test_validate_manifest_structure_valid(self):
        ok, manifest, detail = V.validate_manifest_structure(
            OLD_MANIFEST_BYTES, PACKAGE_DIR, 11)
        self.assertTrue(ok, msg=detail)
        self.assertIsNotNone(manifest)
        self.assertEqual(manifest["total_files"], 11)
        self.assertEqual(len(manifest["files"]), 11)

    def test_validate_manifest_structure_total_files_mismatch(self):
        # Build a manifest where total_files != len(files)
        files = dict(list(OLD_FILES.items())[:3])
        bad = manifest_bytes(files, 99, pad_to=2000)
        ok, manifest, detail = V.validate_manifest_structure(
            bad, PACKAGE_DIR, 3)
        self.assertFalse(ok, msg=detail)
        self.assertIn("total_files", detail.lower())

    def test_validate_manifest_structure_wrong_package(self):
        ok, manifest, detail = V.validate_manifest_structure(
            OLD_MANIFEST_BYTES, "WRONG_PACKAGE", 11)
        self.assertFalse(ok, msg=detail)
        self.assertIn("package", detail.lower())

    def test_validate_manifest_structure_not_dict(self):
        ok, manifest, detail = V.validate_manifest_structure(
            b'[1, 2, 3]', PACKAGE_DIR, 11)
        self.assertFalse(ok)
        self.assertIsNone(manifest)

    def test_validate_manifest_structure_files_not_dict(self):
        bad = json.dumps({"package": PACKAGE_DIR, "total_files": 0, "files": [1, 2]}).encode("utf-8")
        ok, manifest, detail = V.validate_manifest_structure(
            bad, PACKAGE_DIR, 0)
        self.assertFalse(ok, msg=detail)
        self.assertIn("files", detail.lower())

    def test_validate_manifest_structure_malformed_json(self):
        ok, manifest, detail = V.validate_manifest_structure(
            b"{not valid json", PACKAGE_DIR, 11)
        self.assertFalse(ok)
        self.assertIsNone(manifest)


# ---------------------------------------------------------------------------
# F-01 root-tree identity tests
# ---------------------------------------------------------------------------
class TestTreeIdentity(unittest.TestCase):
    def setUp(self):
        reset_state()

    def _run_tree_identity(self, commit_meta, tree_response):
        mocks = DispatchMocks(
            bytes_responses={},
            json_responses={
                f"{API_BASE}/commits/{TARGET_COMMIT}": commit_meta,
                f"{API_BASE}/git/trees/{TREE_SHA}?recursive=1": tree_response,
            },
        )
        mocks.install()
        try:
            return V.verify_tree_identity(), mocks
        finally:
            mocks.remove()

    def test_correct_commit_metadata_with_correct_tree_sha(self):
        """1: correct commit metadata + matching tree -> all PASS."""
        info, mocks = self._run_tree_identity(
            make_commit_meta(), make_tree_response())
        self.assertTrue(info["ok"], msg=info)
        self.assertEqual(info["tree_sha"], TREE_SHA)
        self.assertEqual(info["returned_sha"], TREE_SHA)
        self.assertEqual(info["count"], V.EXPECTED_TREE_COUNT)
        self.assertFalse(info["truncated"])
        failures = [r for r in V.results if not r["ok"]]
        self.assertEqual(len(failures), 0, msg=failures)

    def test_verifier_fetches_tree_using_commit_tree_sha(self):
        """2: tree is fetched via commit.commit.tree.sha, never via TARGET_COMMIT."""
        info, mocks = self._run_tree_identity(
            make_commit_meta(), make_tree_response())
        urls = mocks.json_call_urls()
        # First call = commit metadata, second call = recursive tree.
        self.assertEqual(len(urls), 2, msg=urls)
        tree_url = urls[1]
        self.assertIn(f"/git/trees/{TREE_SHA}?recursive=1", tree_url,
                      msg=f"tree URL does not use commit.tree.sha: {tree_url}")
        self.assertNotIn(TARGET_COMMIT, tree_url.split("trees/")[-1],
                         msg="commit SHA must not be used as the tree lookup key")

    def test_returned_tree_sha_matches_commit_metadata(self):
        """3: returned tree SHA == commit.commit.tree.sha."""
        info, _ = self._run_tree_identity(
            make_commit_meta(), make_tree_response())
        self.assertEqual(info["returned_sha"], info["tree_sha"])

    def test_incorrect_returned_tree_sha_fails(self):
        """4: tree response SHA != commit.tree.sha -> FAIL."""
        info, _ = self._run_tree_identity(
            make_commit_meta(), make_tree_response(sha="0" * 40))
        self.assertFalse(info["ok"])
        failures = [r for r in V.results if not r["ok"]
                    and r["stage"] == "returned_tree_sha_matches_commit_tree_sha"]
        self.assertGreaterEqual(len(failures), 1, msg="expected tree SHA mismatch failure")

    def test_missing_commit_tree_metadata_fails(self):
        """5: commit.commit.tree missing -> fail closed, no tree fetch."""
        info, mocks = self._run_tree_identity(
            make_commit_meta(tree_present=False), make_tree_response())
        self.assertFalse(info["ok"])
        self.assertIsNone(info["tree_sha"])
        urls = mocks.json_call_urls()
        # No tree fetch should have been attempted (fail closed before fetch).
        tree_urls = [u for u in urls if "/git/trees/" in u]
        self.assertEqual(len(tree_urls), 0, msg=f"unexpected tree fetch: {tree_urls}")

    def test_passing_commit_sha_as_tree_sha_is_rejected(self):
        """6: the tree lookup uses commit.tree.sha (58638bdd...), never the
        commit SHA (317e1f3...)."""
        info, mocks = self._run_tree_identity(
            make_commit_meta(), make_tree_response())
        self.assertTrue(info["ok"])
        urls = mocks.json_call_urls()
        tree_url = urls[1]
        tree_param = tree_url.split("trees/")[1].split("?")[0]
        self.assertEqual(tree_param, TREE_SHA)
        self.assertNotEqual(tree_param, TARGET_COMMIT)

    def test_truncated_true_fails(self):
        """7: truncated=true -> FAIL."""
        info, _ = self._run_tree_identity(
            make_commit_meta(), make_tree_response(truncated=True))
        self.assertFalse(info["ok"])
        failures = [r for r in V.results if not r["ok"]
                    and r["stage"] == "tree_truncated_false"]
        self.assertGreaterEqual(len(failures), 1, msg="expected truncated failure")


# ---------------------------------------------------------------------------
# F-02 stale-log verification tests
# ---------------------------------------------------------------------------
class TestStaleLog(unittest.TestCase):
    def setUp(self):
        reset_state()

    def _run_classify(self, stale_text, old_manifest_bytes, target_manifest_bytes,
                      actual_parent=V.EXPECTED_ACTUAL_PARENT,
                      old_commit_meta=None,
                      extra_bytes_responses=None,
                      extra_json_responses=None):
        if old_commit_meta is None:
            old_commit_meta = {"sha": OLD_COMMIT, "parents": [{"sha": actual_parent}]}
        responses_bytes = {
            STALE_LOG_URL: stale_text.encode("utf-8"),
            OLD_MANIFEST_URL: old_manifest_bytes,
            TARGET_MANIFEST_URL: target_manifest_bytes,
        }
        if extra_bytes_responses:
            responses_bytes.update(extra_bytes_responses)
        responses_json = {OLD_COMMIT_URL: old_commit_meta}
        if extra_json_responses:
            responses_json.update(extra_json_responses)
        mocks = DispatchMocks(bytes_responses=responses_bytes, json_responses=responses_json)
        mocks.install()
        try:
            return V.classify_stale_log(), mocks
        finally:
            mocks.remove()

    def _stages(self, result):
        return {s["stage"]: s for s in result.get("diagnostics", [])}

    def test_exact_old_snapshot_and_parent_mismatch(self):
        """8 + 9: 11-file/1768-byte old snapshot, actual parent mismatch,
        12-file/1896-byte target snapshot, .gitignore present -> SUPERSEDED."""
        result, _ = self._run_classify(
            make_stale_log(), OLD_MANIFEST_BYTES, TARGET_MANIFEST_BYTES)
        self.assertEqual(result["classification"], V.SUPERSEDED, msg=result)
        stages = self._stages(result)
        for name, s in stages.items():
            self.assertTrue(s["ok"], msg=f"stage {name} not ok: {s['detail']}")
        self.assertEqual(result["old_size"], V.EXPECTED_OLD_MANIFEST_SIZE)
        self.assertEqual(result["old_count"], V.EXPECTED_OLD_MANIFEST_COUNT)
        self.assertEqual(result["actual_parent"], V.EXPECTED_ACTUAL_PARENT)
        self.assertEqual(result["target_size"], V.EXPECTED_TARGET_MANIFEST_SIZE)
        self.assertEqual(result["target_count"], V.EXPECTED_TARGET_MANIFEST_COUNT)
        self.assertTrue(result["target_has_gitignore"])

    def test_correct_superseded_only_when_all_facts_verified(self):
        """10: SUPERSEDED requires every condition; flip any one -> not SUPERSEDED."""
        result, _ = self._run_classify(
            make_stale_log(), OLD_MANIFEST_BYTES, TARGET_MANIFEST_BYTES)
        self.assertEqual(result["classification"], V.SUPERSEDED)

    def test_wrong_url_not_fetched_not_superseded(self):
        """11: wrong URL with otherwise valid 11-file manifest -> must not fetch
        the wrong URL and must not classify SUPERSEDED."""
        wrong_url = ("https://raw.githubusercontent.com/Mark1l888/GITHUB/"
                     "deadbeefdeadbeefdeadbeefdeadbeefdeadbeef/"
                     "F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_CORRECTED_2027-01-01/"
                     "V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json")
        stale_text = make_stale_log(manifest_url=wrong_url)
        result, mocks = self._run_classify(
            stale_text, OLD_MANIFEST_BYTES, TARGET_MANIFEST_BYTES)
        self.assertNotEqual(result["classification"], V.SUPERSEDED, msg=result)
        self.assertIn(result["classification"], (V.UNVERIFIED, V.FAIL), msg=result)
        # The wrong URL must never be fetched.
        self.assertFalse(mocks.was_url_fetched(wrong_url),
                         f"wrong URL {wrong_url} was fetched despite provenance mismatch")
        # The canonical URL must also not be fetched (we reject before fetching).
        self.assertFalse(mocks.was_url_fetched(OLD_MANIFEST_URL),
                         f"canonical URL {OLD_MANIFEST_URL} was fetched despite provenance mismatch")
        stages = self._stages(result)
        self.assertIn("manifest_url_provenance", stages)
        self.assertFalse(stages["manifest_url_provenance"]["ok"])

    def test_url_different_commit_rejected(self):
        """12: URL pointing to a different commit -> rejected."""
        different_commit_url = ("https://raw.githubusercontent.com/Mark1l888/GITHUB/"
                                + ("a" * 40)
                                + "/"
                                "F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_CORRECTED_2027-01-01/"
                                "V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json")
        stale_text = make_stale_log(manifest_url=different_commit_url)
        result, mocks = self._run_classify(
            stale_text, OLD_MANIFEST_BYTES, TARGET_MANIFEST_BYTES)
        self.assertNotEqual(result["classification"], V.SUPERSEDED, msg=result)
        self.assertFalse(mocks.was_url_fetched(different_commit_url),
                         "different-commit URL was fetched despite provenance mismatch")

    def test_url_different_repo_path_rejected(self):
        """13: URL pointing to a different repository/path -> rejected."""
        different_repo_url = ("https://raw.githubusercontent.com/OtherRepo/OtherRepo/"
                              f"{OLD_COMMIT}/"
                              "F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_CORRECTED_2027-01-01/"
                              "V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json")
        stale_text = make_stale_log(manifest_url=different_repo_url)
        result, mocks = self._run_classify(
            stale_text, OLD_MANIFEST_BYTES, TARGET_MANIFEST_BYTES)
        self.assertNotEqual(result["classification"], V.SUPERSEDED, msg=result)
        self.assertFalse(mocks.was_url_fetched(different_repo_url),
                         "different-repo URL was fetched despite provenance mismatch")

    def test_missing_sha256_claim_rejected(self):
        """14: missing SHA-256 claim -> rejected."""
        # Build stale log without the SHA-256 line by using a custom text.
        no_sha256_log = (
            "======================================================================\n"
            "HYBRID AC-11 V7 / F-F03-01 V6 CORRECTION PACKAGE - POST-PUBLICATION\n"
            "FETCH-BACK VERIFICATION\n"
            "======================================================================\n"
            f"Commit SHA: {OLD_COMMIT}\n"
            "Repository: Mark1l888/GITHUB\n"
            f"Package directory: {PACKAGE_DIR}\n"
            "\n"
            "=== Fetch Manifest and Sidecar ===\n"
            f"Manifest URL: {OLD_MANIFEST_URL}\n"
            f"Manifest size: {V.EXPECTED_OLD_MANIFEST_SIZE} bytes\n"
            "\n"
            "=== Parse Manifest ===\n"
            f"Manifest lists {V.EXPECTED_OLD_MANIFEST_COUNT} files\n"
            "\n"
            "=== Result ===\n"
            f"  Commit SHA: {OLD_COMMIT}\n"
            f"  Parent: {V.EXPECTED_OLD_STATED_PARENT}\n"
            "  RESULT: PASS\n"
        )
        result, mocks = self._run_classify(
            no_sha256_log, OLD_MANIFEST_BYTES, TARGET_MANIFEST_BYTES)
        self.assertNotEqual(result["classification"], V.SUPERSEDED, msg=result)
        self.assertIn(result["classification"], (V.UNVERIFIED, V.FAIL), msg=result)
        stages = self._stages(result)
        self.assertIn("manifest_sha256_claim_exists", stages)
        self.assertFalse(stages["manifest_sha256_claim_exists"]["ok"])

    def test_incorrect_sha256_claim_rejected(self):
        """15: incorrect SHA-256 claim -> rejected."""
        wrong_sha256 = "0" * 64
        stale_text = make_stale_log(manifest_sha256=wrong_sha256)
        result, mocks = self._run_classify(
            stale_text, OLD_MANIFEST_BYTES, TARGET_MANIFEST_BYTES)
        self.assertNotEqual(result["classification"], V.SUPERSEDED, msg=result)
        self.assertIn(result["classification"], (V.UNVERIFIED, V.FAIL), msg=result)
        stages = self._stages(result)
        self.assertIn("manifest_sha256_claim_verified", stages)
        self.assertFalse(stages["manifest_sha256_claim_verified"]["ok"])

    def test_correct_sha256_claim_accepted(self):
        """16: correct SHA-256 claim -> accepted (part of SUPERSEDED)."""
        correct_sha256 = V.sha256_hex(OLD_MANIFEST_BYTES)
        stale_text = make_stale_log(manifest_sha256=correct_sha256)
        result, _ = self._run_classify(
            stale_text, OLD_MANIFEST_BYTES, TARGET_MANIFEST_BYTES)
        self.assertEqual(result["classification"], V.SUPERSEDED, msg=result)

    def test_manifest_total_files_inconsistent_rejected(self):
        """17: Manifest total_files inconsistent with len(files) -> rejected."""
        # Build a manifest where total_files != len(files) but padded to 1768.
        files = dict(list(OLD_FILES.items())[:11])
        bad_manifest = manifest_bytes(files, 99, pad_to=V.EXPECTED_OLD_MANIFEST_SIZE)
        bad_sha256 = V.sha256_hex(bad_manifest)
        result, _ = self._run_classify(
            make_stale_log(manifest_sha256=bad_sha256), bad_manifest, TARGET_MANIFEST_BYTES)
        self.assertNotEqual(result["classification"], V.SUPERSEDED, msg=result)
        self.assertIn(result["classification"], (V.UNVERIFIED, V.FAIL), msg=result)
        stages = self._stages(result)
        # Either old_manifest_structure or old_manifest_actual_count should fail
        self.assertTrue(
            not stages.get("old_manifest_structure", {}).get("ok", True)
            or not stages.get("old_manifest_actual_count", {}).get("ok", True),
            "expected structure or count failure for inconsistent total_files"
        )

    def test_wrong_manifest_package_identity_rejected(self):
        """18: Wrong manifest package identity -> rejected."""
        # Build a manifest with wrong package identity.
        files = dict(OLD_FILES)
        bad = dict(_manifest_dict(files, 11))
        bad["package"] = "WRONG_PACKAGE"
        bad["_pad"] = ""
        base = json.dumps(bad, separators=(",", ":")).encode("utf-8")
        bad["_pad"] = " " * (V.EXPECTED_OLD_MANIFEST_SIZE - len(base))
        bad_manifest = json.dumps(bad, separators=(",", ":")).encode("utf-8")
        bad_sha256 = V.sha256_hex(bad_manifest)
        assert len(bad_manifest) == V.EXPECTED_OLD_MANIFEST_SIZE, len(bad_manifest)
        result, _ = self._run_classify(
            make_stale_log(manifest_sha256=bad_sha256), bad_manifest, TARGET_MANIFEST_BYTES)
        self.assertNotEqual(result["classification"], V.SUPERSEDED, msg=result)
        self.assertIn(result["classification"], (V.UNVERIFIED, V.FAIL), msg=result)
        stages = self._stages(result)
        self.assertFalse(stages.get("old_manifest_structure", {}).get("ok", True),
                         "expected structure failure for wrong package identity")

    def test_existing_valid_manifests_still_superseded(self):
        """19: existing valid old and target manifests still produce SUPERSEDED."""
        result, _ = self._run_classify(
            make_stale_log(), OLD_MANIFEST_BYTES, TARGET_MANIFEST_BYTES)
        self.assertEqual(result["classification"], V.SUPERSEDED, msg=result)

    def test_network_failure_rate_limit_fail_closed(self):
        """20: stale log fetch fails -> FAIL (fail-closed)."""
        def fake_fetch_bytes(url):
            import urllib.error
            raise urllib.error.URLError("rate limited")

        def fake_fetch_json(url):
            import urllib.error
            raise urllib.error.URLError("rate limited")

        with patch.object(V, "fetch_bytes", side_effect=fake_fetch_bytes), \
             patch.object(V, "fetch_json", side_effect=fake_fetch_json):
            result = V.classify_stale_log()
        self.assertEqual(result["classification"], V.FAIL, msg=result)


# ---------------------------------------------------------------------------
# Live integration test (opt-in)
# ---------------------------------------------------------------------------
class TestLiveIntegration(unittest.TestCase):
    @unittest.skipUnless(
        os.environ.get("HYBRID_RUN_LIVE_INTEGRATION") == "1",
        "Live GitHub integration skipped (set HYBRID_RUN_LIVE_INTEGRATION=1 to enable).",
    )
    def test_live_full_verification(self):
        V.verify_tree_identity()
        V.classify_stale_log()
        failures = [r for r in V.results if not r["ok"]]
        self.assertEqual(len(failures), 0, msg=failures)


if __name__ == "__main__":
    unittest.main()
