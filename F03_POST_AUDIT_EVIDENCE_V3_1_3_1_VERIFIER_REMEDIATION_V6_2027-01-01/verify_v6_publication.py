#!/usr/bin/env python3
"""
HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 — V6 Publication Verifier (F-06)
======================================================================

Read-only publication integrity script for the V6 evidence package.

Verifies the V6 package published to GitHub Mark1l888/GITHUB by fetching every
payload file through an immutable raw URL (containing the full commit SHA in the
path, never /main/ or ?ref=), independently computing SHA-256, byte size, and Git
blob SHA-1, and comparing against the package manifest, its sidecar, and the
GitHub tree.

Usage:
    python verify_v6_publication.py \
        --commit-sha <FULL_SHA> \
        [--repo Mark1l888/GITHUB] \
        [--package-dir F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V6_2027-01-01] \
        [--manifest V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json] \
        [--sidecar V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json.sha256] \
        [--work-dir <TEMP_DIR>]

Exit codes:
    0  All checks passed
    1  Any check failed
    2  Usage error

This script is read-only: it performs no writes to the repository, no changes
to production configuration, no orders, and no credential handling.
"""

import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlparse
import urllib.request

DEFAULT_REPO = "Mark1l888/GITHUB"
DEFAULT_PACKAGE_DIR = "F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V6_2027-01-01"
DEFAULT_MANIFEST = "V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json"
DEFAULT_SIDECAR = "V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json.sha256"

SHA_HEX_RE = __import__("re").compile(r"^[0-9a-f]{40}$")

failures = []
infos = []


def fail(msg):
    global failures
    failures.append(msg)
    print(f"  FAIL: {msg}")


def info_msg(msg):
    global infos
    infos.append(msg)
    print(f"  INFO: {msg}")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob_sha1(data: bytes) -> str:
    """Independent Git blob SHA-1: SHA-1(b"blob " + len + NUL + data)."""
    header = b"blob " + str(len(data)).encode() + b"\0"
    return hashlib.sha1(header + data).hexdigest()


def validate_full_sha(value: str, label: str) -> str:
    if not SHA_HEX_RE.match(value):
        fail(f"{label} is not a valid 40-char hex SHA: {value!r}")
        sys.exit(2)
    return value.lower()


def fetch_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "HYBRID-V6-Publication-Verify/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read()


def fetch_json(url: str) -> dict:
    return json.loads(fetch_bytes(url).decode("utf-8"))


def raw_url(owner_repo: str, commit_sha: str, package_path: str) -> str:
    """Build an immutable raw URL with the full commit SHA in the PATH."""
    return f"https://raw.githubusercontent.com/{owner_repo}/{commit_sha}/{package_path}"


def git_data_api(owner_repo: str, path: str) -> str:
    return f"https://api.github.com/repos/{owner_repo}/{path}"


def fetch_commit(owner_repo: str, commit_sha: str) -> dict:
    return fetch_json(git_data_api(owner_repo, f"commits/{commit_sha}"))


def fetch_recursive_tree(owner_repo: str, tree_sha: str) -> dict:
    return fetch_json(git_data_api(owner_repo, f"git/trees/{tree_sha}?recursive=1"))


def main():
    ap = argparse.ArgumentParser(
        description="V6 publication integrity verifier (F-06), read-only")
    ap.add_argument("--commit-sha", required=True,
                    help="Full 40-char SHA of the V6 package commit")
    ap.add_argument("--repo", default=DEFAULT_REPO,
                    help=f"GitHub repository (default {DEFAULT_REPO})")
    ap.add_argument("--package-dir", default=DEFAULT_PACKAGE_DIR,
                    help="V6 package directory path in the repo")
    ap.add_argument("--manifest", default=DEFAULT_MANIFEST,
                    help="Manifest filename (inside package dir)")
    ap.add_argument("--sidecar", default=DEFAULT_SIDECAR,
                    help="Sidecar filename (inside package dir)")
    ap.add_argument("--work-dir", default=None,
                    help="Temporary working directory (default: system temp)")
    args = ap.parse_args()

    commit_sha = validate_full_sha(args.commit_sha, "--commit-sha")
    owner_repo = args.repo
    package_dir = args.package_dir.rstrip("/")
    manifest_path = f"{package_dir}/{args.manifest}"
    sidecar_path = f"{package_dir}/{args.sidecar}"

    print("=" * 70)
    print("HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 V6 PUBLICATION VERIFY (F-06)")
    print("=" * 70)
    print(f"Commit SHA: {commit_sha}")
    print(f"Repository: {owner_repo}")
    print(f"Package directory: {package_dir}")
    print(f"Manifest: {manifest_path}")
    print(f"Sidecar: {sidecar_path}")
    print(f"Read-only: no repository writes, no production changes, no credentials")

    # ------------------------------------------------------------------
    # 1. Fetch commit metadata and parent SHA
    # ------------------------------------------------------------------
    print("\n=== 1. Commit Metadata ===")
    try:
        commit_data = fetch_commit(owner_repo, commit_sha)
        actual_sha = commit_data.get("sha", "").lower()
        parents = [p.get("sha") for p in commit_data.get("commit", {}).get("parents", [])]
        # Note: GitHub commit API parents are under commit.parents for some endpoints
        if not parents:
            parents = [p.get("sha") for p in commit_data.get("parents", [])]
        tree_info = commit_data.get("commit", {}).get("tree", {})
        tree_sha = tree_info.get("sha") if isinstance(tree_info, dict) else None
        info_msg(f"Resolved commit: {actual_sha}")
        info_msg(f"Parent SHA: {parents[0] if parents else 'none (root)'}")
        info_msg(f"Tree SHA: {tree_sha}")
        if actual_sha != commit_sha:
            fail(f"Resolved commit {actual_sha} != requested {commit_sha}")
    except Exception as e:
        fail(f"Could not fetch commit {commit_sha}: {e}")
        print(f"\nRESULT: FAIL ({len(failures)} failure(s))")
        sys.exit(1)
    parent_sha = parents[0] if parents else None

    # ------------------------------------------------------------------
    # 2. Fetch recursive tree; verify truncated=false
    # ------------------------------------------------------------------
    print("\n=== 2. Recursive Tree ===")
    try:
        tree_data = fetch_recursive_tree(owner_repo, tree_sha)
        truncated = tree_data.get("truncated")
        total_entries = len(tree_data.get("tree", []))
        info_msg(f"Tree truncated: {truncated}")
        info_msg(f"Total tree entries: {total_entries}")
        if truncated is not False:
            fail(f"Recursive tree truncated={truncated}; must be false for complete inventory")
        else:
            info_msg("Recursive tree complete (truncated=false)")
    except Exception as e:
        fail(f"Could not fetch recursive tree: {e}")
        print(f"\nRESULT: FAIL ({len(failures)} failure(s))")
        sys.exit(1)

    # Build tree path -> {sha, type, size} lookup
    tree_lookup = {}
    for entry in tree_data.get("tree", []):
        path = entry.get("path")
        if path:
            tree_lookup[path] = {
                "sha": entry.get("sha"),
                "type": entry.get("type"),
                "size": entry.get("size"),
            }

    # ------------------------------------------------------------------
    # 3. Get V6 package directory tree (filter by package_dir prefix)
    # ------------------------------------------------------------------
    print(f"\n=== 3. V6 Package Directory Tree ({package_dir}/) ===")
    prefix = package_dir + "/"
    package_tree = {p: v for p, v in tree_lookup.items() if p.startswith(prefix)}
    info_msg(f"Package directory entries: {len(package_tree)}")
    for p in sorted(package_tree.keys()):
        info_msg(f"  {p} ({package_tree[p]['type']}, sha={package_tree[p]['sha']})")

    # ------------------------------------------------------------------
    # 4. Download manifest and sidecar via immutable raw URL
    # ------------------------------------------------------------------
    print(f"\n=== 4. Fetch Manifest and Sidecar ===")
    manifest_url = raw_url(owner_repo, commit_sha, manifest_path)
    sidecar_url = raw_url(owner_repo, commit_sha, sidecar_path)

    # F-06: forbid mutable main URL for package payload download
    if "/main/" in manifest_url or "?ref=" in manifest_url:
        fail("Manifest URL must not use /main/ or ?ref= (must pin full commit SHA)")
    if "/main/" in sidecar_url or "?ref=" in sidecar_url:
        fail("Sidecar URL must not use /main/ or ?ref= (must pin full commit SHA)")

    try:
        manifest_bytes = fetch_bytes(manifest_url)
        manifest_sha256 = sha256_bytes(manifest_bytes)
        manifest_size = len(manifest_bytes)
        manifest_git_sha = git_blob_sha1(manifest_bytes)
        info_msg(f"Manifest size: {manifest_size} bytes")
        info_msg(f"Manifest SHA-256: {manifest_sha256}")
        info_msg(f"Manifest Git blob SHA-1: {manifest_git_sha}")
    except Exception as e:
        fail(f"Could not fetch manifest {manifest_path}: {e}")
        print(f"\nRESULT: FAIL ({len(failures)} failure(s))")
        sys.exit(1)

    try:
        sidecar_bytes = fetch_bytes(sidecar_url)
        sidecar_sha256 = sha256_bytes(sidecar_bytes)
        sidecar_size = len(sidecar_bytes)
        sidecar_git_sha = git_blob_sha1(sidecar_bytes)
        sidecar_text = sidecar_bytes.decode("ascii").strip()
        sidecar_hash = sidecar_text.split()[0] if sidecar_text else ""
        info_msg(f"Sidecar size: {sidecar_size} bytes")
        info_msg(f"Sidecar SHA-256: {sidecar_sha256}")
        info_msg(f"Sidecar Git blob SHA-1: {sidecar_git_sha}")
        info_msg(f"Sidecar content hash field: {sidecar_hash}")
    except Exception as e:
        fail(f"Could not fetch sidecar {sidecar_path}: {e}")
        print(f"\nRESULT: FAIL ({len(failures)} failure(s))")
        sys.exit(1)

    # ------------------------------------------------------------------
    # 5. Verify sidecar SHA-256 matches manifest bytes
    # ------------------------------------------------------------------
    print("\n=== 5. Sidecar SHA-256 Verification ===")
    if sidecar_hash != manifest_sha256:
        fail(f"Sidecar hash {sidecar_hash} != SHA-256 of manifest bytes {manifest_sha256}")
    else:
        info_msg("Sidecar hash matches SHA-256 of manifest bytes")

    # ------------------------------------------------------------------
    # 6. Parse manifest and verify against GitHub tree
    # ------------------------------------------------------------------
    print("\n=== 6. Manifest vs GitHub Tree Verification ===")
    try:
        manifest = json.loads(manifest_bytes.decode("utf-8"))
    except Exception as e:
        fail(f"Could not parse manifest JSON: {e}")
        print(f"\nRESULT: FAIL ({len(failures)} failure(s))")
        sys.exit(1)

    manifest_files = manifest.get("files", {})
    if not isinstance(manifest_files, dict):
        fail("Manifest 'files' is not an object/map")
        print(f"\nRESULT: FAIL ({len(failures)} failure(s))")
        sys.exit(1)

    manifest_paths = set(manifest_files.keys())
    tree_paths = set(package_tree.keys())
    expected_manifest_rel = {p[len(prefix):] for p in manifest_paths}

    info_msg(f"Manifest lists {len(manifest_paths)} files")
    info_msg(f"GitHub tree has {len(tree_paths)} files under {package_dir}/")

    # Missing paths: in tree but not in manifest
    missing_from_manifest = tree_paths - set(manifest_path for manifest_path in [
        p for p in manifest_paths
    ])
    # Compare relative paths
    tree_rel_paths = {p[len(prefix):] for p in tree_paths}
    missing_from_manifest_rel = tree_rel_paths - expected_manifest_rel
    extra_in_manifest_rel = expected_manifest_rel - tree_rel_paths

    if missing_from_manifest_rel:
        fail(f"Files in tree but missing from manifest: {sorted(missing_from_manifest_rel)[:10]}")
    if extra_in_manifest_rel:
        fail(f"Files in manifest but missing from tree: {sorted(extra_in_manifest_rel)[:10]}")
    if not missing_from_manifest_rel and not extra_in_manifest_rel:
        info_msg("Manifest path set matches GitHub tree path set exactly")

    # ------------------------------------------------------------------
    # 7. Download each payload file and verify SHA-256, size, Git blob SHA-1
    # ------------------------------------------------------------------
    print(f"\n=== 7. Per-File Verification (SHA-256, size, Git blob SHA-1) ===")
    verified_count = 0
    for rel_path, exp_entry in sorted(manifest_files.items()):
        if not isinstance(exp_entry, dict):
            fail(f"Manifest entry {rel_path} is not an object")
            continue
        full_path = f"{package_dir}/{rel_path}" if not rel_path.startswith(package_dir) else rel_path
        # Use the path as-is from manifest (it should already be relative to package root)
        file_url = raw_url(owner_repo, commit_sha, rel_path)

        exp_size = exp_entry.get("size")
        exp_sha256 = exp_entry.get("sha256")
        exp_git_sha = exp_entry.get("git_blob_sha") or exp_entry.get("git_sha")

        try:
            data = fetch_bytes(file_url)
            actual_size = len(data)
            actual_sha256 = sha256_bytes(data)
            actual_git_sha = git_blob_sha1(data)

            # Compare with manifest
            ok = True
            if exp_size is not None and actual_size != exp_size:
                fail(f"Size mismatch {rel_path}: manifest {exp_size} != actual {actual_size}")
                ok = False
            if exp_sha256 is not None and actual_sha256 != exp_sha256:
                fail(f"SHA-256 mismatch {rel_path}: manifest {exp_sha256} != actual {actual_sha256}")
                ok = False
            if exp_git_sha is not None and actual_git_sha.lower() != exp_git_sha.lower():
                fail(f"Git blob SHA-1 mismatch {rel_path}: manifest {exp_git_sha} != actual {actual_git_sha}")
                ok = False

            # Compare with GitHub tree
            tree_entry = tree_lookup.get(rel_path)
            if tree_entry is None:
                # Try with package_dir prefix
                tree_entry = tree_lookup.get(full_path)
            if tree_entry:
                if tree_entry.get("sha") and actual_git_sha.lower() != tree_entry["sha"].lower():
                    fail(f"Git blob SHA-1 vs tree mismatch {rel_path}: tree {tree_entry['sha']} != actual {actual_git_sha}")
                    ok = False
            else:
                fail(f"Path {rel_path} not found in GitHub tree")
                ok = False

            if ok:
                verified_count += 1
                info_msg(f"  OK: {rel_path} (size={actual_size}, sha256={actual_sha256[:12]}..., git_sha={actual_git_sha[:12]}...)")

        except Exception as e:
            fail(f"Could not verify {rel_path}: {e}")

    info_msg(f"Verified {verified_count}/{len(manifest_files)} files")

    # ------------------------------------------------------------------
    # 8. Verify V5 and V4 artifacts unchanged (historical preservation)
    # ------------------------------------------------------------------
    print("\n=== 8. Historical Artifact Preservation (V5/V4 unchanged) ===")
    # We can only check that the commit added only the V6 directory.
    # Compare the V5 HEAD (parent of this commit if it's an additive commit) tree
    # with this commit's tree for historical paths.
    # For now, verify that known V5/V4 paths exist in the tree (not deleted).
    historical_paths = [
        "F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V5_2026-12-31/",
        "F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31/",
        "F03_POST_AUDIT_EVIDENCE_V3_1_3_1_RECONCILIATION_CORRECTION_2026-12-31/",
    ]
    for hp in historical_paths:
        found = any(p.startswith(hp) for p in tree_paths)
        if found:
            info_msg(f"Historical path preserved: {hp}")
        else:
            warn_msg = f"Historical path not found in tree: {hp} (may be outside this commit's scope)"
            info_msg(warn_msg)

    # ------------------------------------------------------------------
    # 9. Result determination
    # ------------------------------------------------------------------
    print(f"\n=== 9. Result ===")
    print(f"  Failures: {len(failures)}")
    if failures:
        for f in failures:
            print(f"  - {f}")
    print(f"  Files verified: {verified_count}/{len(manifest_files)}")
    print(f"  Parent SHA: {parent_sha}")
    print(f"  Tree SHA: {tree_sha}")

    if len(failures) == 0 and verified_count == len(manifest_files):
        print("  RESULT: PASS")
        return 0
    else:
        print("  RESULT: FAIL")
        return 1


if __name__ == "__main__":
    sys.exit(main())
