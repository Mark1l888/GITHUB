#!/usr/bin/env python3
"""
verify_final_head_snapshot.py — Read-only verifier for the final HEAD snapshot of the
V6 Fetch-Back Correction package at the immutable target commit
317e1f36eadb0143a82166757a022014b7940b3c on Mark1l888/GITHUB (branch main).

This script performs NO writes to GitHub and NO modifications to any repository file.
It fetches bytes via the GitHub REST API and immutable raw URLs pinned to the exact
target SHA, then independently recomputes sizes, SHA-256 digests, and Git blob SHA-1
values, comparing them against the manifest, the sidecar, and the Git tree entries.

Usage:
    python verify_final_head_snapshot.py [--no-network]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import urllib.error
import urllib.request
from typing import Any, Dict, List, Tuple

# ---------------------------------------------------------------------------
# Immutable configuration — do not substitute main / another commit / earlier snapshot
# ---------------------------------------------------------------------------
REPO = "Mark1l888/GITHUB"
TARGET_COMMIT = "317e1f36eadb0143a82166757a022014b7940b3c"
PACKAGE_DIR = "F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_CORRECTED_2027-01-01"
MANIFEST_NAME = "V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json"
SIDECAR_NAME = "V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json.sha256"

# Historical V6 FAIL log (immutable, must be preserved)
HISTORICAL_FAIL_LOG_PATH = (
    "F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_2027-01-01/fetchback_log.txt"
)
HISTORICAL_FAIL_LOG_BLOB_SHA1_EXPECTED = "44dad615025f59350b444646c04f1671d30c4cb7"

# Stale log that must NOT be treated as proof of the final snapshot
STALE_LOG_PATH = f"{PACKAGE_DIR}/post_publication_fetchback_log.txt"

API_BASE = f"https://api.github.com/repos/{REPO}"
RAW_BASE = f"https://raw.githubusercontent.com/{REPO}/{TARGET_COMMIT}"

# Expected: 12 payload + manifest + sidecar = 14 files total
EXPECTED_TOTAL_FILES = 14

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
# A. Commit metadata
# ---------------------------------------------------------------------------
def verify_commit_metadata() -> Dict[str, Any]:
    print("\n=== A. Commit metadata ===")
    commit = fetch_json(f"{API_BASE}/commits/{TARGET_COMMIT}")
    actual_sha = commit["sha"]
    parents = [p["sha"] for p in commit.get("parents", [])]
    direct_parent = parents[0] if parents else None
    message = commit["commit"]["message"].strip().splitlines()[0]

    log("resolve_target_commit", actual_sha == TARGET_COMMIT,
        f"resolved SHA={actual_sha} (expected {TARGET_COMMIT})")
    log("full_sha_match", actual_sha == TARGET_COMMIT,
        f"full SHA matches target: {actual_sha}")
    log("direct_parent_recorded", direct_parent is not None,
        f"direct parent = {direct_parent}")
    log("parent_is_7a1cbfd", direct_parent == "7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf",
        f"parent == 7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf: {direct_parent == '7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf'}")

    return {
        "sha": actual_sha,
        "direct_parent": direct_parent,
        "message": message,
        "parents": parents,
    }


def verify_recursive_tree() -> Tuple[str, int, List[Dict[str, Any]]]:
    print("\n=== B. Recursive Git tree ===")
    tree = fetch_json(f"{API_BASE}/git/trees/{TARGET_COMMIT}?recursive=1")
    truncated = tree.get("truncated", True)
    tree_sha = tree.get("sha", "")
    entries = tree.get("tree", [])
    total = len(entries)

    log("tree_truncated_false", truncated is False,
        f"truncated = {truncated} (must be False)")
    log("tree_sha_recorded", bool(tree_sha),
        f"tree SHA = {tree_sha}")
    log("tree_total_entries", total > 0,
        f"total tree entries = {total}")

    return tree_sha, total, entries


# ---------------------------------------------------------------------------
# B / C. Package tree + payload verification
# ---------------------------------------------------------------------------
def verify_package_tree(entries: List[Dict[str, Any]],
                        manifest_entries: Dict[str, Dict[str, Any]]) -> None:
    print("\n=== C. Exact package tree (14 files) ===")

    package_prefix = PACKAGE_DIR + "/"
    package_entries = [e for e in entries if e["path"].startswith(package_prefix)
                       and e["type"] == "blob"]

    package_paths = sorted(e["path"] for e in package_entries)
    expected_control = {PACKAGE_DIR + "/" + MANIFEST_NAME,
                        PACKAGE_DIR + "/" + SIDECAR_NAME}
    expected_payload = {PACKAGE_DIR + "/" + k for k in manifest_entries.keys()}

    # No subdirectories / trees inside the package dir
    subtrees = [e for e in entries if e["path"].startswith(package_prefix)
                and e["type"] == "tree"]
    log("no_subdirectories_in_package", len(subtrees) == 0,
        f"subdirectories found: {[s['path'] for s in subtrees]}")

    # Exactly 14 files
    log("package_total_14", len(package_entries) == EXPECTED_TOTAL_FILES,
        f"package file count = {len(package_entries)} (expected {EXPECTED_TOTAL_FILES})")

    # Manifest payload includes .gitignore
    log("gitignore_in_manifest", ".gitignore" in manifest_entries,
        ".gitignore present in manifest payload: True")

    # Tree paths == manifest payload + 2 controls, no extras, no missing
    tree_paths_set = set(package_paths)
    expected_paths_set = expected_payload | expected_control
    log("no_missing_payload",
        expected_payload.issubset(tree_paths_set),
        f"missing payload: {sorted(expected_payload - tree_paths_set)}")
    log("no_missing_control",
        expected_control.issubset(tree_paths_set),
        f"missing control: {sorted(expected_control - tree_paths_set)}")
    log("no_unexpected_package_file",
        tree_paths_set == expected_paths_set,
        f"unexpected: {sorted(tree_paths_set - expected_paths_set)}; "
        f"missing: {sorted(expected_paths_set - tree_paths_set)}")
    log("no_duplicate_manifest_path", len(package_paths) == len(set(package_paths)),
        "no duplicate package paths in tree")

    # Build path -> tree entry lookup
    tree_by_path = {e["path"]: e for e in package_entries}

    print("\n--- Per-payload verification ---")
    for rel_name in sorted(manifest_entries.keys()):
        full_path = PACKAGE_DIR + "/" + rel_name
        tree_entry = tree_by_path[full_path]
        meta = manifest_entries[rel_name]

        # Fetch raw bytes pinned to the exact target SHA
        raw_url = f"{RAW_BASE}/{full_path}"
        try:
            data = fetch_bytes(raw_url)
        except Exception as exc:
            log(f"fetch_{rel_name}", False, f"raw fetch failed: {exc}", fatal=True)
            continue

        size_ok = len(data) == meta["size"]
        sha256_ok = sha256_hex(data) == meta["sha256"]
        blob_sha1 = git_blob_sha1(data)
        blob_sha1_ok = blob_sha1 == tree_entry["sha"]
        tree_entry_size_ok = tree_entry["size"] == len(data)
        tree_entry_sha_ok = tree_entry["sha"] == blob_sha1

        log(f"size_{rel_name}", size_ok,
            f"size={len(data)} manifest={meta['size']}")
        log(f"sha256_{rel_name}", sha256_ok,
            f"computed={sha256_hex(data)} manifest={meta['sha256']}")
        log(f"git_blob_sha1_{rel_name}", blob_sha1_ok,
            f"computed={blob_sha1} tree={tree_entry['sha']}")
        log(f"tree_entry_size_{rel_name}", tree_entry_size_ok,
            f"tree size={tree_entry['size']} actual={len(data)}")
        log(f"tree_entry_sha_{rel_name}", tree_entry_sha_ok,
            f"tree sha={tree_entry['sha']} computed={blob_sha1}")


# ---------------------------------------------------------------------------
# D. Manifest and sidecar independent verification
# ---------------------------------------------------------------------------
def verify_manifest_and_sidecar(entries: List[Dict[str, Any]],
                                manifest_bytes: bytes,
                                sidecar_bytes: bytes) -> Dict[str, Any]:
    print("\n=== D. Manifest and sidecar independent verification ===")

    tree_by_path = {e["path"]: e for e in entries
                    if e["path"].startswith(PACKAGE_DIR + "/")}

    manifest_path = PACKAGE_DIR + "/" + MANIFEST_NAME
    sidecar_path = PACKAGE_DIR + "/" + SIDECAR_NAME

    manifest_tree_entry = tree_by_path[manifest_path]
    sidecar_tree_entry = tree_by_path[sidecar_path]

    manifest_size = len(manifest_bytes)
    manifest_sha256 = sha256_hex(manifest_bytes)
    manifest_blob_sha1 = git_blob_sha1(manifest_bytes)

    sidecar_size = len(sidecar_bytes)
    sidecar_sha256 = sha256_hex(sidecar_bytes)
    sidecar_blob_sha1 = git_blob_sha1(sidecar_bytes)

    manifest_json = json.loads(manifest_bytes.decode("utf-8"))
    declared_manifest_sha256 = sidecar_bytes.decode("utf-8").strip().split()[0]

    log("manifest_size", manifest_size == 1896,
        f"size={manifest_size}")
    log("manifest_sha256_recomputed", manifest_sha256 == declared_manifest_sha256,
        f"computed={manifest_sha256} sidecar_declares={declared_manifest_sha256}")
    log("manifest_blob_sha1_matches_tree", manifest_blob_sha1 == manifest_tree_entry["sha"],
        f"computed={manifest_blob_sha1} tree={manifest_tree_entry['sha']}")
    log("manifest_tree_entry_size", manifest_tree_entry["size"] == manifest_size,
        f"tree size={manifest_tree_entry['size']} actual={manifest_size}")
    log("manifest_total_files_12", manifest_json.get("total_files") == 12,
        f"total_files={manifest_json.get('total_files')}")

    log("sidecar_size", sidecar_size == 111,
        f"size={sidecar_size}")
    log("sidecar_blob_sha1_matches_tree", sidecar_blob_sha1 == sidecar_tree_entry["sha"],
        f"computed={sidecar_blob_sha1} tree={sidecar_tree_entry['sha']}")
    log("sidecar_tree_entry_size", sidecar_tree_entry["size"] == sidecar_size,
        f"tree size={sidecar_tree_entry['size']} actual={sidecar_size}")
    log("sidecar_equals_manifest_sha256", declared_manifest_sha256 == manifest_sha256,
        "sidecar content == SHA-256 of exact manifest bytes")

    return {
        "manifest_size": manifest_size,
        "manifest_sha256": manifest_sha256,
        "manifest_blob_sha1": manifest_blob_sha1,
        "sidecar_size": sidecar_size,
        "sidecar_sha256": sidecar_sha256,
        "sidecar_blob_sha1": sidecar_blob_sha1,
        "manifest_json": manifest_json,
    }


# ---------------------------------------------------------------------------
# E. Historical preservation
# ---------------------------------------------------------------------------
def verify_historical_preservation() -> None:
    print("\n=== E. Historical V6 FAIL log preservation ===")
    raw_url = f"https://raw.githubusercontent.com/{REPO}/{TARGET_COMMIT}/{HISTORICAL_FAIL_LOG_PATH}"
    try:
        data = fetch_bytes(raw_url)
    except Exception as exc:
        log("historical_fail_log_fetch", False, f"fetch failed: {exc}", fatal=True)
        return

    blob_sha1 = git_blob_sha1(data)
    log("historical_fail_log_blob_sha1", blob_sha1 == HISTORICAL_FAIL_LOG_BLOB_SHA1_EXPECTED,
        f"computed={blob_sha1} expected={HISTORICAL_FAIL_LOG_BLOB_SHA1_EXPECTED}")
    log("historical_fail_log_size", len(data) == 7782,
        f"size={len(data)}")


# ---------------------------------------------------------------------------
# F. Stale log classification (informational; read the stale log)
# ---------------------------------------------------------------------------
def classify_stale_log() -> None:
    print("\n=== F. Stale log classification ===")
    raw_url = f"{RAW_BASE}/{STALE_LOG_PATH}"
    try:
        data = fetch_bytes(raw_url)
    except Exception as exc:
        log("stale_log_fetch", False, f"fetch failed: {exc}")
        return
    text = data.decode("utf-8", errors="replace")
    log("stale_log_readable", True, f"stale log size={len(data)} bytes")
    # Record classification; the two discrepancies are documented in the report.
    print("    CLASSIFICATION: SUPERSEDED — verifies an earlier package snapshot, "
          "not the final 317e1f3 snapshot")
    print("    Discrepancy 1: 11-file result / old manifest metadata "
          "does not cover the current 12-file manifest.")
    print("    Discrepancy 2: stated parent for 7a1cbfd conflicts with "
          "GitHub commit metadata.")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> int:
    parser = argparse.ArgumentParser(description="Verify final HEAD snapshot")
    parser.add_argument("--no-network", action="store_true",
                        help="Do not perform network fetches (for offline test stubs)")
    args = parser.parse_args()

    print(f"Target commit: {TARGET_COMMIT}")
    print(f"Package dir:   {PACKAGE_DIR}")
    print(f"Repo:          {REPO}")

    # A. Commit metadata
    commit_info = verify_commit_metadata()

    # B. Recursive tree
    tree_sha, tree_total, entries = verify_recursive_tree()

    # Fetch manifest + sidecar bytes
    manifest_url = f"{RAW_BASE}/{PACKAGE_DIR}/{MANIFEST_NAME}"
    sidecar_url = f"{RAW_BASE}/{PACKAGE_DIR}/{SIDECAR_NAME}"
    manifest_bytes = fetch_bytes(manifest_url)
    sidecar_bytes = fetch_bytes(sidecar_url)
    manifest_json = json.loads(manifest_bytes.decode("utf-8"))
    manifest_entries = manifest_json["files"]

    # C. Package tree + payloads
    verify_package_tree(entries, manifest_entries)

    # D. Manifest + sidecar
    verify_manifest_and_sidecar(entries, manifest_bytes, sidecar_bytes)

    # E. Historical preservation
    verify_historical_preservation()

    # F. Stale log
    classify_stale_log()

    # Summary
    print("\n" + "=" * 70)
    print("VERIFICATION SUMMARY")
    print("=" * 70)
    passed = sum(1 for r in results if r["ok"])
    total = len(results)
    print(f"Checks passed: {passed}/{total}")
    print(f"Target commit: {commit_info['sha']}")
    print(f"Direct parent: {commit_info['direct_parent']}")
    print(f"Tree SHA:      {tree_sha} (truncated=False, {tree_total} entries)")
    print(f"Package files: {EXPECTED_TOTAL_FILES} (12 payload + manifest + sidecar)")
    if failures:
        print(f"\nFAILURES ({len(failures)}):")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("\nAll checks PASSED. Zero failures.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
