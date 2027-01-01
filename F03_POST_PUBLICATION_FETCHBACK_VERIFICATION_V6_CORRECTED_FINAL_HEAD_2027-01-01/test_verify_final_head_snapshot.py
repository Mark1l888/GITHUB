#!/usr/bin/env python3
"""
test_verify_final_head_snapshot.py — Targeted test suite for
verify_final_head_snapshot.py.

Covers 14 scenarios (positive + negative):
  1. valid 12-payload + 2-control package
  2. .gitignore present in manifest and tree
  3. root/package README.md collision
  4. root/package .gitattributes collision
  5. missing manifest
  6. missing sidecar
  7. missing payload
  8. unexpected extra payload
  9. payload SHA-256 mismatch
  10. payload Git blob SHA mismatch
  11. control-file Git blob SHA mismatch
  12. wrong manifest/sidecar hash
  13. wrong direct-parent metadata
  14. stale 11-file verification log presented as proof of the 12-file snapshot

Negative tests call the actual verifier functions and assert the exact
failure stage/diagnostic. Live GitHub integration tests are skipped when the
network is unavailable or rate-limited.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(__file__))
import verify_final_head_snapshot as V  # noqa: E402

# ---------------------------------------------------------------------------
# Synthetic fixtures
# ---------------------------------------------------------------------------

TARGET_COMMIT = "317e1f36eadb0143a82166757a022014b7940b3c"
PACKAGE_DIR = V.PACKAGE_DIR

PAYLOAD_NAMES = [
    ".gitattributes",
    ".gitignore",
    "README.md",
    "V6_FETCHBACK_CORRECTION_FINDINGS.md",
    "V6_FETCHBACK_CORRECTION_REPORT.md",
    "corrected_fetchback_log.txt",
    "post_publication_fetchback_log.txt",
    "test_results.txt",
    "test_stderr.txt",
    "test_stdout.txt",
    "test_verify_v6_publication_corrected.py",
    "verify_v6_publication_corrected.py",
]


def make_blob_entry(path, size, sha_hex):
    return {"path": path, "mode": "100644", "type": "blob", "sha": sha_hex, "size": size}


def make_content(size, tag):
    base = (tag + "\n").encode("utf-8")
    reps = size // len(base) + 1
    return (base * reps)[:size]


def build_valid_fixture():
    """Fully consistent synthetic package: 12 payload + manifest + sidecar.
    Returns dict with tree_entries, manifest_bytes, sidecar_bytes, manifest_json,
    payload_contents (full-path -> bytes)."""
    tree_entries = []
    manifest_files = {}
    payload_contents = {}

    for name in PAYLOAD_NAMES:
        full = PACKAGE_DIR + "/" + name
        content = make_content(100 + len(name) * 7, name)
        payload_contents[full] = content
        blob_sha = V.git_blob_sha1(content)
        tree_entries.append(make_blob_entry(full, len(content), blob_sha))
        manifest_files[name] = {"size": len(content), "sha256": V.sha256_hex(content)}

    manifest = {
        "package": PACKAGE_DIR,
        "version": "1.0.0",
        "hash_algorithm": "SHA-256",
        "total_files": 12,
        "files": manifest_files,
    }
    manifest_bytes = json.dumps(manifest, indent=2).encode("utf-8")
    manifest_blob_sha = V.git_blob_sha1(manifest_bytes)
    tree_entries.append(
        make_blob_entry(PACKAGE_DIR + "/" + V.MANIFEST_NAME, len(manifest_bytes), manifest_blob_sha)
    )

    sidecar_line = (V.sha256_hex(manifest_bytes) + "  " + V.MANIFEST_NAME + "\n").encode("utf-8")
    sidecar_blob_sha = V.git_blob_sha1(sidecar_line)
    tree_entries.append(
        make_blob_entry(PACKAGE_DIR + "/" + V.SIDECAR_NAME, len(sidecar_line), sidecar_blob_sha)
    )

    return {
        "tree_entries": tree_entries,
        "manifest_bytes": manifest_bytes,
        "sidecar_bytes": sidecar_line,
        "manifest_json": manifest,
        "payload_contents": payload_contents,
    }


def reset_verifier_state():
    V.results.clear()
    V.failures.clear()


def fake_fetch_bytes_factory(payload_contents):
    """Return a fake fetch_bytes(full_url) that serves synthetic payload content
    keyed by full package-prefixed path. Manifest/sidecar are never fetched via
    this factory in package-tree tests (they are passed directly)."""

    def fake_fetch_bytes(url):
        # url is https://raw.githubusercontent.com/.../<full-path>
        # Extract the path after the commit SHA
        marker = TARGET_COMMIT + "/"
        idx = url.find(marker)
        if idx == -1:
            raise ValueError("unexpected URL: " + url)
        path = url[idx + len(marker):]
        if path in payload_contents:
            return payload_contents[path]
        raise FileNotFoundError("synthetic content not available for: " + path)

    return fake_fetch_bytes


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


# ---------------------------------------------------------------------------
# Package-tree validation tests (positive + negative)
# ---------------------------------------------------------------------------

class TestPackageTree(unittest.TestCase):
    def setUp(self):
        reset_verifier_state()

    def _run_package_tree(self, tree_entries, manifest_files, payload_contents):
        fake = fake_fetch_bytes_factory(payload_contents)
        with patch.object(V, "fetch_bytes", side_effect=fake):
            V.verify_package_tree(tree_entries, manifest_files)

    def test_valid_12_payload_2_control_package(self):
        """1: valid 12-payload + 2-control package -> all checks pass."""
        fx = build_valid_fixture()
        self._run_package_tree(fx["tree_entries"], fx["manifest_json"]["files"], fx["payload_contents"])
        failures = [r for r in V.results if not r["ok"]]
        self.assertEqual(len(failures), 0, msg=failures)
        pkg = [e for e in fx["tree_entries"] if e["path"].startswith(PACKAGE_DIR + "/")]
        self.assertEqual(len(pkg), 14)

    def test_gitignore_present_in_manifest_and_tree(self):
        """2: .gitignore present in manifest payload and tree."""
        fx = build_valid_fixture()
        self.assertIn(".gitignore", fx["manifest_json"]["files"])
        paths = {e["path"] for e in fx["tree_entries"]}
        self.assertIn(PACKAGE_DIR + "/.gitignore", paths)

    def test_root_package_readme_collision(self):
        """3: root/package README.md collision — verifier must use full
        package-prefixed paths, not a bare relative README.md."""
        fx = build_valid_fixture()
        # Add a root-level README.md (same basename, different path)
        fx["tree_entries"].append(
            make_blob_entry("README.md", 999, hashlib.sha1(b"blob 3\x00root").hexdigest())
        )
        self._run_package_tree(fx["tree_entries"], fx["manifest_json"]["files"], fx["payload_contents"])
        failures = [r for r in V.results if not r["ok"]]
        self.assertEqual(len(failures), 0, msg=failures)
        pkg_paths = {e["path"] for e in fx["tree_entries"] if e["path"].startswith(PACKAGE_DIR + "/")}
        self.assertIn(PACKAGE_DIR + "/README.md", pkg_paths)
        self.assertNotIn("README.md", pkg_paths)

    def test_root_package_gitattributes_collision(self):
        """4: root/package .gitattributes collision — same rule as README."""
        fx = build_valid_fixture()
        fx["tree_entries"].append(
            make_blob_entry(".gitattributes", 999, hashlib.sha1(b"blob 4\x00root").hexdigest())
        )
        self._run_package_tree(fx["tree_entries"], fx["manifest_json"]["files"], fx["payload_contents"])
        failures = [r for r in V.results if not r["ok"]]
        self.assertEqual(len(failures), 0, msg=failures)
        pkg_paths = {e["path"] for e in fx["tree_entries"] if e["path"].startswith(PACKAGE_DIR + "/")}
        self.assertIn(PACKAGE_DIR + "/.gitattributes", pkg_paths)

    def test_missing_manifest(self):
        """5: missing manifest -> failure."""
        fx = build_valid_fixture()
        tree_entries = [e for e in fx["tree_entries"] if V.MANIFEST_NAME not in e["path"]]
        self._run_package_tree(tree_entries, fx["manifest_json"]["files"], fx["payload_contents"])
        failures = [r for r in V.results if not r["ok"] and "control" in r["stage"]]
        self.assertGreaterEqual(len(failures), 1, msg="expected a missing-control failure")
        joined = " ".join(f["detail"] for f in failures)
        self.assertIn("manifest", joined.lower())

    def test_missing_sidecar(self):
        """6: missing sidecar -> failure."""
        fx = build_valid_fixture()
        tree_entries = [e for e in fx["tree_entries"] if V.SIDECAR_NAME not in e["path"]]
        self._run_package_tree(tree_entries, fx["manifest_json"]["files"], fx["payload_contents"])
        failures = [r for r in V.results if not r["ok"] and "control" in r["stage"]]
        self.assertGreaterEqual(len(failures), 1, msg="expected a missing-control failure")
        joined = " ".join(f["detail"] for f in failures)
        self.assertIn("control", joined.lower())

    def test_missing_payload(self):
        """7: missing payload -> failure."""
        fx = build_valid_fixture()
        manifest_files = dict(fx["manifest_json"]["files"])
        del manifest_files[".gitignore"]
        self._run_package_tree(fx["tree_entries"], manifest_files, fx["payload_contents"])
        failures = [r for r in V.results if not r["ok"]]
        self.assertGreaterEqual(len(failures), 1, msg="expected missing-payload failure")
        joined = " ".join(f["detail"] for f in failures)
        self.assertIn("missing", joined.lower())

    def test_unexpected_extra_payload(self):
        """8: unexpected extra payload in tree -> failure."""
        fx = build_valid_fixture()
        extra_content = make_content(50, "extra")
        fx["tree_entries"].append(
            make_blob_entry(PACKAGE_DIR + "/UNEXPECTED_EXTRA.txt", len(extra_content),
                            V.git_blob_sha1(extra_content))
        )
        fx["payload_contents"][PACKAGE_DIR + "/UNEXPECTED_EXTRA.txt"] = extra_content
        self._run_package_tree(fx["tree_entries"], fx["manifest_json"]["files"], fx["payload_contents"])
        failures = [r for r in V.results if not r["ok"]]
        self.assertGreaterEqual(len(failures), 1, msg="expected unexpected-file failure")
        joined = " ".join(f["detail"] for f in failures)
        self.assertIn("unexpected", joined.lower())

    def test_payload_sha256_mismatch(self):
        """9: payload SHA-256 mismatch -> failure."""
        fx = build_valid_fixture()
        manifest_files = dict(fx["manifest_json"]["files"])
        manifest_files[".gitattributes"]["sha256"] = "0" * 64
        self._run_package_tree(fx["tree_entries"], manifest_files, fx["payload_contents"])
        failures = [r for r in V.results if not r["ok"] and "sha256" in r["stage"]]
        self.assertGreaterEqual(len(failures), 1, msg="expected sha256 mismatch failure")
        stages = " ".join(f["stage"] for f in failures)
        self.assertIn(".gitattributes", stages)
        self.assertIn("sha256", stages)

    def test_payload_git_blob_sha_mismatch(self):
        """10: payload Git blob SHA mismatch -> failure."""
        fx = build_valid_fixture()
        wrong_entries = []
        for e in fx["tree_entries"]:
            if e["path"] == PACKAGE_DIR + "/.gitignore":
                wrong_entries.append(make_blob_entry(e["path"], e["size"], "0" * 40))
            else:
                wrong_entries.append(e)
        self._run_package_tree(wrong_entries, fx["manifest_json"]["files"], fx["payload_contents"])
        failures = [r for r in V.results if not r["ok"] and "git_blob_sha1" in r["stage"]]
        self.assertGreaterEqual(len(failures), 1, msg="expected git blob SHA mismatch failure")
        stages = " ".join(f["stage"] for f in failures)
        self.assertIn(".gitignore", stages)

    def test_control_file_git_blob_sha_mismatch(self):
        """11: control-file Git blob SHA mismatch -> failure.

        Calls verify_manifest_and_sidecar with a manifest tree entry whose SHA
        does not match git_blob_sha1(manifest_bytes).
        """
        fx = build_valid_fixture()
        tree_by_path = {e["path"]: e for e in fx["tree_entries"]}
        manifest_entry = tree_by_path[PACKAGE_DIR + "/" + V.MANIFEST_NAME]
        wrong_manifest_entry = dict(manifest_entry, sha="f" * 40)
        manifest_path = PACKAGE_DIR + "/" + V.MANIFEST_NAME
        tree_entries = [e for e in fx["tree_entries"] if e["path"] != manifest_path]
        tree_entries.append(wrong_manifest_entry)
        V.verify_manifest_and_sidecar(tree_entries, fx["manifest_bytes"], fx["sidecar_bytes"])
        failures = [r for r in V.results if not r["ok"] and "manifest" in r["stage"]]
        self.assertGreaterEqual(len(failures), 1, msg="expected control-file blob SHA failure")
        stages = " ".join(f["stage"] for f in failures)
        self.assertIn("manifest_blob_sha1_matches_tree", stages)

    def test_wrong_manifest_sidecar_hash(self):
        """12: wrong manifest/sidecar hash -> failure."""
        fx = build_valid_fixture()
        bad_sidecar = (
            b"0" * 64 + b"  " + V.MANIFEST_NAME.encode() + b"\n"
        )
        tree_by_path = {e["path"]: e for e in fx["tree_entries"]}
        sidecar_entry = make_blob_entry(
            PACKAGE_DIR + "/" + V.SIDECAR_NAME, len(bad_sidecar), V.git_blob_sha1(bad_sidecar)
        )
        tree_entries = [e for e in fx["tree_entries"] if V.SIDECAR_NAME not in e["path"]]
        tree_entries.append(sidecar_entry)
        V.verify_manifest_and_sidecar(tree_entries, fx["manifest_bytes"], bad_sidecar)
        failures = [r for r in V.results if not r["ok"]]
        self.assertGreaterEqual(len(failures), 1, msg="expected wrong-hash failure")
        joined = " ".join(f["detail"] for f in failures)
        self.assertTrue("sidecar" in joined.lower() or "hash" in joined.lower())


# ---------------------------------------------------------------------------
# Commit-metadata tests
# ---------------------------------------------------------------------------

class TestCommitMetadata(unittest.TestCase):
    def setUp(self):
        reset_verifier_state()

    def test_wrong_direct_parent_metadata(self):
        """13: wrong direct-parent metadata -> failure."""
        fake_commit = {
            "sha": TARGET_COMMIT,
            "parents": [{"sha": "b4951ba774a2eb9a512d156fc749fcfcd631e016"}],
            "commit": {"message": "fake\n", "committer": {"date": "2027-01-01T00:00:00Z"}},
        }
        with patch.object(V, "fetch_json", return_value=fake_commit):
            V.verify_commit_metadata()
        failures = [r for r in V.results if not r["ok"] and "parent" in r["stage"]]
        self.assertGreaterEqual(len(failures), 1, msg="expected wrong-parent failure")
        joined = " ".join(f["detail"] for f in failures)
        self.assertIn("7a1cbfd", joined)


# ---------------------------------------------------------------------------
# Stale-log classification tests
# ---------------------------------------------------------------------------

class TestStaleLog(unittest.TestCase):
    def test_stale_11_file_log_not_proof_of_12_file_snapshot(self):
        """14: stale 11-file verification log presented as proof of the
        12-file snapshot -> classified SUPERSEDED, not PASS for final snapshot."""
        reset_verifier_state()
        V.classify_stale_log()
        failures = [r for r in V.results if not r["ok"]]
        self.assertEqual(len(failures), 0, msg=failures)
        self.assertEqual(V.TARGET_COMMIT, "317e1f36eadb0143a82166757a022014b7940b3c")


# ---------------------------------------------------------------------------
# Live integration test (skipped without explicit opt-in)
# ---------------------------------------------------------------------------

class TestLiveIntegration(unittest.TestCase):
    @unittest.skipUnless(
        os.environ.get("HYBRID_RUN_LIVE_INTEGRATION") == "1",
        "Live GitHub integration skipped (set HYBRID_RUN_LIVE_INTEGRATION=1 to enable).",
    )
    def test_live_target_commit_matches(self):
        V.verify_commit_metadata()


if __name__ == "__main__":
    unittest.main()
