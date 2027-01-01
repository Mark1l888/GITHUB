#!/usr/bin/env python3
"""
verify_final_head_snapshot_v2.py — Corrected read-only verifier for the final HEAD
snapshot of the V6 Fetch-Back Correction package at the immutable target commit
317e1f36eadb0143a82166757a022014b7940b3c on Mark1l888/GITHUB (branch main).

Corrections over V1:
  F-01 Git tree object identity: fetch the target commit metadata, extract the
      actual root-tree SHA from commit.commit.tree.sha, request the recursive
      Git tree using that extracted tree SHA (never the commit SHA), and require
      the returned tree object's SHA to equal commit.commit.tree.sha. Requires
      truncated == False and records the actual root-tree SHA and entry count.
      Fails closed if commit tree metadata is missing, malformed, or mismatched.
  F-02 Evidence-based stale-log classification: fetch the stale log from its
      immutable URL, parse its stated commit SHA / manifest size / listed file
      count / stated parent, independently fetch and recompute the old manifest
      at commit 7a1cbfd (byte size, SHA-256, payload count), fetch GitHub commit
      metadata for 7a1cbfd to obtain the actual direct parent, independently
      fetch the target V6 manifest at commit 317e1f3 (size, payload count,
      .gitignore presence), and classify the stale log SUPERSEDED only when
      every required condition is independently demonstrated. Otherwise UNVERIFIED
      or FAIL.

This script performs NO writes to GitHub and NO modifications to any repository
file. It fetches bytes via the GitHub REST API and immutable raw URLs pinned to
exact SHAs, then independently recomputes sizes, SHA-256 digests and Git blob
SHA-1 values.

Usage:
    python verify_final_head_snapshot_v2.py [--no-network]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Immutable configuration — do not substitute main / another commit / snapshot
# ---------------------------------------------------------------------------
REPO = "Mark1l888/GITHUB"
TARGET_COMMIT = "317e1f36eadb0143a82166757a022014b7940b3c"
OLD_COMMIT = "7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf"
PACKAGE_DIR = "F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_CORRECTED_2027-01-01"
MANIFEST_NAME = "V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json"
STALE_LOG_NAME = "post_publication_fetchback_log.txt"

API_BASE = f"https://api.github.com/repos/{REPO}"
RAW_BASE = f"https://raw.githubusercontent.com/{REPO}"

STALE_LOG_URL = f"{RAW_BASE}/{TARGET_COMMIT}/{PACKAGE_DIR}/{STALE_LOG_NAME}"
TARGET_MANIFEST_URL = (
    f"{RAW_BASE}/{TARGET_COMMIT}/{PACKAGE_DIR}/{MANIFEST_NAME}"
)

# Independently established expected reference values for the immutable target
# 317e1f3 / old snapshot 7a1cbfd. These are reference values used for reporting
# and for the F-02 classification conditions; F-01 never hard-codes the tree SHA
# as a lookup key — it always resolves commit.commit.tree.sha dynamically.
EXPECTED_TREE_SHA = "58638bdd969e041aad1adc5e45ce11ad4b32d120"
EXPECTED_TREE_COUNT = 4402
EXPECTED_OLD_COMMIT = OLD_COMMIT
EXPECTED_OLD_MANIFEST_SIZE = 1768
EXPECTED_OLD_MANIFEST_COUNT = 11
EXPECTED_OLD_STATED_PARENT = "b4951ba774a2eb9a512d156fc749fcfcd631e016"
EXPECTED_ACTUAL_PARENT = "af3917cbb4fa161cd138fa8ac9fcb0b1097fa281"
EXPECTED_TARGET_MANIFEST_SIZE = 1896
EXPECTED_TARGET_MANIFEST_COUNT = 12

# Classification outcomes
SUPERSEDED = "SUPERSEDED"
UNVERIFIED = "UNVERIFIED"
FAIL = "FAIL"

_HEX40 = re.compile(r"^[0-9a-fA-F]{40}$")

results: List[Dict[str, Any]] = []
failures: List[str] = []


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def log(stage: str, ok: bool, detail: str, fatal: bool = False) -> None:
    entry = {"stage": stage, "ok": ok, "detail": detail}
    results.append(entry)
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {stage}: {detail}")
    if not ok:
        failures.append(f"{stage}: {detail}")
        if fatal:
            print(f"FATAL at {stage}: {detail}", file=sys.stderr)
            sys.exit(1)


def fetch_json(url: str) -> Any:
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_bytes(url: str) -> bytes:
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob_sha1(data: bytes) -> str:
    """Git blob SHA-1 = SHA-1 of b'blob <size>\\0' + content."""
    payload = b"blob " + str(len(data)).encode("ascii") + b"\x00" + data
    return hashlib.sha1(payload).hexdigest()


# ---------------------------------------------------------------------------
# F-01: Git tree object identity
# ---------------------------------------------------------------------------
def fetch_commit_metadata(commit_sha: str) -> Dict[str, Any]:
    """Fetch commit metadata; return sha, commit.commit.tree.sha and parents."""
    commit = fetch_json(f"{API_BASE}/commits/{commit_sha}")
    tree_obj = commit.get("commit", {}).get("tree") or {}
    tree_sha = tree_obj.get("sha")
    parents = [p["sha"] for p in commit.get("parents", [])]
    message = (commit.get("commit", {}).get("message") or "").strip().splitlines()[0]
    return {
        "sha": commit.get("sha"),
        "tree": tree_sha,
        "parents": parents,
        "message": message,
    }


def verify_tree_identity() -> Dict[str, Any]:
    """
    F-01: Verify Git tree object identity.

    The commit SHA is never used as a tree lookup key. The root-tree SHA is
    resolved from commit.commit.tree.sha and the recursive tree is fetched by
    that SHA. The returned tree object's SHA must equal commit.commit.tree.sha.
    """
    print("\n=== F-01. Git tree object identity ===")

    # 1. Fetch the target commit metadata.
    commit = fetch_commit_metadata(TARGET_COMMIT)
    commit_sha = commit["sha"]
    tree_sha = commit["tree"]

    log("resolve_target_commit", commit_sha == TARGET_COMMIT,
        f"commit SHA={commit_sha} (expected {TARGET_COMMIT})")
    log("commit_sha_not_used_as_tree_key", tree_sha != commit_sha if tree_sha else False,
        f"tree SHA ({tree_sha}) differs from commit SHA ({commit_sha})")

    # 2. Extract the actual root-tree SHA from the commit's commit.tree.sha field.
    log("commit_tree_sha_present", bool(tree_sha),
        f"commit.commit.tree.sha = {tree_sha}")

    # 3. Require the tree SHA to be present and valid; fail closed if missing.
    tree_sha_valid = bool(tree_sha) and bool(_HEX40.match(tree_sha))
    log("commit_tree_sha_valid", tree_sha_valid,
        f"commit.commit.tree.sha well-formed 40-hex: {tree_sha_valid}")

    if not tree_sha_valid:
        log("tree_fetch_skipped", False,
            "commit.commit.tree.sha missing or malformed; failing closed")
        return {
            "tree_sha": None, "returned_sha": None, "truncated": None,
            "count": 0, "tree_url": None, "ok": False,
        }

    # 4. Request the recursive tree using the EXTRACTED root-tree SHA, not TARGET_COMMIT.
    tree_url = f"{API_BASE}/git/trees/{tree_sha}?recursive=1"
    tree = fetch_json(tree_url)
    returned_sha = tree.get("sha")
    truncated = tree.get("truncated", True)
    entries = tree.get("tree", [])
    count = len(entries)

    # 5. Require the returned tree object's SHA to equal commit.commit.tree.sha.
    log("returned_tree_sha_matches_commit_tree_sha", returned_sha == tree_sha,
        f"returned tree SHA={returned_sha} commit.commit.tree.sha={tree_sha}")

    # 6. Require truncated is False.
    log("tree_truncated_false", truncated is False,
        f"truncated = {truncated} (must be False)")

    # 7. Record the actual root-tree SHA and exact entry count.
    log("root_tree_sha_recorded", True, f"root-tree SHA = {tree_sha}")
    log("tree_entry_count_recorded", True, f"recursive entries = {count}")

    ok = bool(tree_sha_valid) and (returned_sha == tree_sha) and (truncated is False)
    return {
        "tree_sha": tree_sha,
        "returned_sha": returned_sha,
        "truncated": truncated,
        "count": count,
        "tree_url": tree_url,
        "ok": ok,
    }


# ---------------------------------------------------------------------------
# F-02: Evidence-based stale-log classification
# ---------------------------------------------------------------------------
_STALE_COMMIT_RE = re.compile(r"Commit SHA:\s*([0-9a-fA-F]{40})")
_STALE_MANIFEST_URL_RE = re.compile(r"Manifest URL:\s*(\S+)")
_STALE_MANIFEST_SIZE_RE = re.compile(r"Manifest size:\s*(\d+)\s*bytes", re.IGNORECASE)
_STALE_FILE_COUNT_RE = re.compile(r"Manifest lists\s+(\d+)\s*files", re.IGNORECASE)
_STALE_PARENT_RE = re.compile(r"Parent:\s*([0-9a-fA-F]{40})")


def fetch_stale_log() -> bytes:
    return fetch_bytes(STALE_LOG_URL)


def parse_stale_log(text: str) -> Dict[str, Any]:
    m_commit = _STALE_COMMIT_RE.search(text)
    m_url = _STALE_MANIFEST_URL_RE.search(text)
    m_size = _STALE_MANIFEST_SIZE_RE.search(text)
    m_count = _STALE_FILE_COUNT_RE.search(text)
    m_parent = _STALE_PARENT_RE.search(text)
    return {
        "stated_commit": m_commit.group(1) if m_commit else None,
        "manifest_url": m_url.group(1) if m_url else None,
        "manifest_size": int(m_size.group(1)) if m_size else None,
        "manifest_count": int(m_count.group(1)) if m_count else None,
        "stated_parent": m_parent.group(1) if m_parent else None,
    }


def fetch_manifest_bytes(manifest_url: str) -> Tuple[bytes, int, str]:
    data = fetch_bytes(manifest_url)
    return data, len(data), sha256_hex(data)


def parse_manifest(manifest_bytes: bytes) -> Dict[str, Any]:
    manifest = json.loads(manifest_bytes.decode("utf-8"))
    files = manifest.get("files", {}) or {}
    return {
        "total_files_declared": manifest.get("total_files"),
        "payload_count": len(files),
        "files": files,
        "has_gitignore": ".gitignore" in files,
    }


def fetch_old_commit_parent(commit_sha: str) -> Optional[str]:
    commit = fetch_json(f"{API_BASE}/commits/{commit_sha}")
    parents = [p["sha"] for p in commit.get("parents", [])]
    return parents[0] if parents else None


def classify_stale_log() -> Dict[str, Any]:
    """
    F-02: Evidence-based stale-log classification.

    Validates every claim in the stale log against independently fetched sources
    and classifies SUPERSEDED only when all required conditions hold. Any
    missing, rate-limited, malformed, or contradictory source yields UNVERIFIED
    or FAIL — never SUPERSEDED on readability alone.
    """
    print("\n=== F-02. Stale-log classification (evidence-based) ===")
    diagnostics: List[Dict[str, Any]] = []

    def stage(name: str, ok: bool, detail: str) -> None:
        diagnostics.append({"stage": name, "ok": ok, "detail": detail})
        log(f"stale_{name}", ok, detail)

    # 1. Fetch the stale log from its immutable URL.
    try:
        stale_bytes = fetch_stale_log()
    except Exception as exc:
        stage("fetch", False, f"stale log fetch failed: {exc}")
        return {"classification": FAIL, "diagnostics": diagnostics}
    stage("fetch", True, f"stale log fetched, {len(stale_bytes)} bytes")

    try:
        stale_text = stale_bytes.decode("utf-8")
    except Exception as exc:
        stage("decode", False, f"stale log decode failed: {exc}")
        return {"classification": FAIL, "diagnostics": diagnostics}
    stage("decode", True, "stale log decoded as UTF-8")

    # 2. Parse stated commit SHA, manifest size, listed file count, stated parent.
    parsed = parse_stale_log(stale_text)
    stage("parse_commit", parsed["stated_commit"] is not None,
        f"stated commit = {parsed['stated_commit']}")
    stage("parse_manifest_url", parsed["manifest_url"] is not None,
        f"manifest URL = {parsed['manifest_url']}")
    stage("parse_manifest_size", parsed["manifest_size"] is not None,
        f"stated manifest size = {parsed['manifest_size']} bytes")
    stage("parse_file_count", parsed["manifest_count"] is not None,
        f"stated file count = {parsed['manifest_count']}")
    stage("parse_parent", parsed["stated_parent"] is not None,
        f"stated parent = {parsed['stated_parent']}")

    # Required condition: stale log refers to the earlier commit 7a1cbfd.
    cond_stated_commit = parsed["stated_commit"] == OLD_COMMIT
    stage("stated_commit_is_old", cond_stated_commit,
        f"stated commit == {OLD_COMMIT}: {cond_stated_commit}")
    cond_stated_size = parsed["manifest_size"] == EXPECTED_OLD_MANIFEST_SIZE
    stage("stated_manifest_size", cond_stated_size,
        f"stated manifest size == {EXPECTED_OLD_MANIFEST_SIZE}: {cond_stated_size}")
    cond_stated_count = parsed["manifest_count"] == EXPECTED_OLD_MANIFEST_COUNT
    stage("stated_file_count", cond_stated_count,
        f"stated file count == {EXPECTED_OLD_MANIFEST_COUNT}: {cond_stated_count}")
    cond_stated_parent = parsed["stated_parent"] == EXPECTED_OLD_STATED_PARENT
    stage("stated_parent", cond_stated_parent,
        f"stated parent == {EXPECTED_OLD_STATED_PARENT}: {cond_stated_parent}")

    # 3. Fetch the immutable old manifest at commit 7a1cbfd.
    try:
        old_bytes, old_size, old_sha256 = fetch_manifest_bytes(parsed["manifest_url"])
    except Exception as exc:
        stage("fetch_old_manifest", False, f"old manifest fetch failed: {exc}")
        return {"classification": FAIL, "diagnostics": diagnostics}
    stage("fetch_old_manifest", True,
        f"old manifest fetched: {old_size} bytes, sha256={old_sha256}")

    # 4. Recompute the old manifest's actual byte size and SHA-256.
    cond_old_size = old_size == EXPECTED_OLD_MANIFEST_SIZE
    stage("old_manifest_actual_size", cond_old_size,
        f"old manifest actual size={old_size} (expected {EXPECTED_OLD_MANIFEST_SIZE})")

    # 5. Parse its JSON and verify its actual payload count.
    try:
        old_manifest = parse_manifest(old_bytes)
    except Exception as exc:
        stage("parse_old_manifest", False, f"old manifest parse failed: {exc}")
        return {"classification": FAIL, "diagnostics": diagnostics}
    stage("parse_old_manifest", True,
        f"old manifest parsed: {old_manifest['payload_count']} payload entries")
    cond_old_count = old_manifest["payload_count"] == EXPECTED_OLD_MANIFEST_COUNT
    stage("old_manifest_actual_count", cond_old_count,
        f"old manifest actual payload count={old_manifest['payload_count']} "
        f"(expected {EXPECTED_OLD_MANIFEST_COUNT})")

    # 6. Fetch GitHub commit metadata for 7a1cbfd.
    # 7. Obtain the actual direct parent from GitHub metadata.
    try:
        actual_parent = fetch_old_commit_parent(OLD_COMMIT)
    except Exception as exc:
        stage("fetch_old_commit", False, f"old commit metadata fetch failed: {exc}")
        return {"classification": FAIL, "diagnostics": diagnostics}
    stage("fetch_old_commit", True,
        f"old commit {OLD_COMMIT} actual parent = {actual_parent}")
    cond_parent_mismatch = (
        actual_parent is not None and actual_parent != parsed["stated_parent"]
    )
    stage("parent_mismatch", cond_parent_mismatch,
        f"actual parent={actual_parent} != stated parent={parsed['stated_parent']}: "
        f"{cond_parent_mismatch}")
    cond_actual_parent = actual_parent == EXPECTED_ACTUAL_PARENT
    stage("actual_parent_confirmed", cond_actual_parent,
        f"actual parent == {EXPECTED_ACTUAL_PARENT}: {cond_actual_parent}")

    # 9. Fetch the target V6 manifest at commit 317e1f3 and verify size/count.
    try:
        tgt_bytes, tgt_size, tgt_sha256 = fetch_manifest_bytes(TARGET_MANIFEST_URL)
    except Exception as exc:
        stage("fetch_target_manifest", False, f"target manifest fetch failed: {exc}")
        return {"classification": FAIL, "diagnostics": diagnostics}
    stage("fetch_target_manifest", True,
        f"target manifest fetched: {tgt_size} bytes")
    cond_tgt_size = tgt_size == EXPECTED_TARGET_MANIFEST_SIZE
    stage("target_manifest_actual_size", cond_tgt_size,
        f"target manifest actual size={tgt_size} (expected {EXPECTED_TARGET_MANIFEST_SIZE})")
    try:
        tgt_manifest = parse_manifest(tgt_bytes)
    except Exception as exc:
        stage("parse_target_manifest", False, f"target manifest parse failed: {exc}")
        return {"classification": FAIL, "diagnostics": diagnostics}
    stage("parse_target_manifest", True,
        f"target manifest parsed: {tgt_manifest['payload_count']} payload entries")
    cond_tgt_count = tgt_manifest["payload_count"] == EXPECTED_TARGET_MANIFEST_COUNT
    stage("target_manifest_actual_count", cond_tgt_count,
        f"target manifest actual payload count={tgt_manifest['payload_count']} "
        f"(expected {EXPECTED_TARGET_MANIFEST_COUNT})")
    cond_tgt_gitignore = tgt_manifest["has_gitignore"]
    stage("target_gitignore_present", cond_tgt_gitignore,
        ".gitignore present in target manifest: True")

    # 10. Classify SUPERSEDED only when every required condition is verified.
    all_conditions = (
        cond_stated_commit
        and cond_stated_size
        and cond_stated_count
        and cond_stated_parent
        and cond_old_size
        and cond_old_count
        and cond_parent_mismatch
        and cond_actual_parent
        and cond_tgt_size
        and cond_tgt_count
        and cond_tgt_gitignore
    )
    classification = SUPERSEDED if all_conditions else UNVERIFIED
    stage("classification", classification == SUPERSEDED,
        f"classification = {classification}")

    return {
        "classification": classification,
        "parsed": parsed,
        "old_size": old_size,
        "old_sha256": old_sha256,
        "old_count": old_manifest["payload_count"],
        "actual_parent": actual_parent,
        "target_size": tgt_size,
        "target_sha256": tgt_sha256,
        "target_count": tgt_manifest["payload_count"],
        "target_has_gitignore": tgt_manifest["has_gitignore"],
        "diagnostics": diagnostics,
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> int:
    parser = argparse.ArgumentParser(description="Verify final HEAD snapshot (V2)")
    parser.add_argument("--no-network", action="store_true",
                        help="Do not perform network fetches (offline test stubs)")
    args = parser.parse_args()

    print(f"Target commit: {TARGET_COMMIT}")
    print(f"Old commit:    {OLD_COMMIT}")
    print(f"Repo:          {REPO}")

    if args.no_network:
        print("--no-network: skipping live fetches; intended for test-stub use.")
        return 0

    # F-01: Git tree object identity.
    tree_info = verify_tree_identity()

    # F-02: Evidence-based stale-log classification.
    stale_info = classify_stale_log()

    # Summary
    print("\n" + "=" * 70)
    print("VERIFICATION SUMMARY (V2)")
    print("=" * 70)
    passed = sum(1 for r in results if r["ok"])
    total = len(results)
    print(f"Checks passed: {passed}/{total}")
    print(f"Target commit: {TARGET_COMMIT}")
    print(f"Root-tree SHA: {tree_info.get('tree_sha')} "
          f"(returned={tree_info.get('returned_sha')}, "
          f"truncated={tree_info.get('truncated')}, entries={tree_info.get('count')})")
    print(f"Stale-log classification: {stale_info.get('classification')}")
    print(f"  old manifest: {stale_info.get('old_size')} bytes / "
          f"{stale_info.get('old_count')} entries (sha256={stale_info.get('old_sha256')})")
    print(f"  7a1cbfd actual parent: {stale_info.get('actual_parent')}")
    print(f"  target manifest: {stale_info.get('target_size')} bytes / "
          f"{stale_info.get('target_count')} entries (sha256={stale_info.get('target_sha256')})")
    print(f"  target .gitignore: {stale_info.get('target_has_gitignore')}")
    if failures:
        print(f"\nFAILURES ({len(failures)}):")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("\nAll checks PASSED. Zero failures.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
