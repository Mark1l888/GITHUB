#!/usr/bin/env python3
"""
HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 — V6 Publication Fetch-Back Verifier (Corrected)
====================================================================================

Corrected read-only publication integrity script for the V6 evidence package.

Corrects two confirmed defects in the original V6 verifier:
  P-01 Git tree path collision: the original verifier looked up manifest-relative
  paths (e.g. ".gitattributes", "README.md") in the Git tree before trying the
  package-prefixed path, so it matched repository-root blobs instead of the
  package-local blobs. Fix: always construct full_path = f"{package_dir}/{rel_path}"
  and look up ONLY tree_lookup[full_path]; never fall back to an unqualified root
  path; fail if the exact package path does not exist.

  P-02 Manifest/control-file exclusion: the V6 manifest intentionally lists only
  15 payload files and excludes itself and its sidecar. The original verifier
  compared the full 17-file tree path set against the 15-file manifest path set
  and falsely reported 2 missing entries. Fix: separate payload files from control
  files; expected_tree_paths = manifest_payload_paths U {manifest, sidecar};
  verify the tree path set equals expected_tree_paths; verify manifest and sidecar
  independently via immutable raw URLs.

This script is read-only: it performs no writes to the repository, no changes
to production configuration, no orders, and no credential handling.

Usage:
    python verify_v6_publication_corrected.py \
        --commit-sha <FULL_SHA> \
        [--repo Mark1l888/GITHUB] \
        [--package-dir F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V6_2027-01-01] \
        [--manifest V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json] \
        [--sidecar V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json.sha256] \
        [--work-dir <TEMP_DIR>]

Exit codes:
    0  All checks passed (PASS)
    1  Any check failed (FAIL)
    2  Usage error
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

# Mutable stage results, collected for the final fetch-back log.
failures = []
infos = []
stage_results = {}


def fail(msg, stage="general"):
    global failures
    failures.append(msg)
    stage_results.setdefault(stage, []).append(("FAIL", msg))
    print(f"  FAIL [{stage}]: {msg}")


def info_msg(msg, stage="general"):
    global infos
    infos.append(msg)
    stage_results.setdefault(stage, []).append(("INFO", msg))
    print(f"  INFO [{stage}]: {msg}")


def pass_msg(msg, stage="general"):
    stage_results.setdefault(stage, []).append(("PASS", msg))
    print(f"  PASS [{stage}]: {msg}")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob_sha1(data: bytes) -> str:
    """Independent Git blob SHA-1: SHA-1(b"blob " + len + NUL + data)."""
    header = b"blob " + str(len(data)).encode() + b"\0"
    return hashlib.sha1(header + data).hexdigest()


def validate_full_sha(value: str, label: str) -> str:
    if not SHA_HEX_RE.match(value):
        fail(f"{label} is not a valid 40-char hex SHA: {value!r}", "usage")
        sys.exit(2)
    return value.lower()


def fetch_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "HYBRID-V6-Publication-Verify-Corrected/1.0"})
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


def fetch_ref(owner_repo: str, ref: str) -> dict:
    return fetch_json(git_data_api(owner_repo, f"git/ref/{ref}"))


def full_package_path(package_dir: str, rel_path: str) -> str:
    """Construct the exact package-prefixed path for a manifest-relative path."""
    if rel_path.startswith(package_dir + "/"):
        return rel_path
    return f"{package_dir}/{rel_path}"


# ------------------------------------------------------------------
# Testable core verification functions
# ------------------------------------------------------------------

def check_tree_path_set(tree_rel_paths, manifest_paths, control_paths):
    """
    P-02: Verify tree path set equals manifest payload paths + control files.

    Returns a list of failure strings (empty if all checks pass).
    """
    failures = []
    expected_tree_rel = manifest_paths | control_paths

    missing_from_tree = expected_tree_rel - tree_rel_paths
    extra_in_tree = tree_rel_paths - expected_tree_rel
    if missing_from_tree:
        failures.append(f"Expected paths missing from tree: {sorted(missing_from_tree)}")
    if extra_in_tree:
        failures.append(f"Extra unexpected files in tree: {sorted(extra_in_tree)}")

    tree_payload_rel = tree_rel_paths - control_paths
    missing_from_manifest = tree_payload_rel - manifest_paths
    extra_in_manifest = manifest_paths - tree_payload_rel
    if missing_from_manifest:
        failures.append(f"Payload files in tree but missing from manifest: {sorted(missing_from_manifest)}")
    if extra_in_manifest:
        failures.append(f"Files in manifest but not in tree payload set: {sorted(extra_in_manifest)}")

    return failures


def verify_control_file_vs_tree(tree_entry, full_path, actual_git_sha, actual_size):
    """
    Verify a control file (manifest or sidecar) against its Git tree entry (P-01 exact path).

    Returns a list of failure strings (empty if all checks pass).
    """
    failures = []
    if tree_entry is None:
        failures.append(f"Path {full_path} not found in GitHub tree (P-01: no root-path fallback)")
        return failures
    if tree_entry.get("sha") and actual_git_sha.lower() != tree_entry["sha"].lower():
        failures.append(f"Git blob SHA-1 vs tree mismatch {full_path}: tree {tree_entry['sha']} != actual {actual_git_sha}")
    if tree_entry.get("size") is not None and actual_size != tree_entry["size"]:
        failures.append(f"Size vs tree mismatch {full_path}: tree {tree_entry['size']} != actual {actual_size}")
    return failures


def verify_payload_file(tree_entry, full_path, exp_entry, actual_size, actual_sha256, actual_git_sha):
    """
    Verify a payload file against its manifest entry and Git tree entry (P-01 exact path).

    Returns a list of failure strings (empty if all checks pass).
    """
    failures = []
    exp_size = exp_entry.get("size")
    exp_sha256 = exp_entry.get("sha256")
    exp_git_sha = exp_entry.get("git_blob_sha") or exp_entry.get("git_sha")

    if exp_size is not None and actual_size != exp_size:
        failures.append(f"Size mismatch {full_path}: manifest {exp_size} != actual {actual_size}")
    if exp_sha256 is not None and actual_sha256 != exp_sha256:
        failures.append(f"SHA-256 mismatch {full_path}: manifest {exp_sha256} != actual {actual_sha256}")
    if exp_git_sha is not None and actual_git_sha.lower() != exp_git_sha.lower():
        failures.append(f"Git blob SHA-1 mismatch {full_path}: manifest {exp_git_sha} != actual {actual_git_sha}")

    if tree_entry is None:
        failures.append(f"Path {full_path} not found in GitHub tree (P-01: no root-path fallback)")
    else:
        if tree_entry.get("sha") and actual_git_sha.lower() != tree_entry["sha"].lower():
            failures.append(f"Git blob SHA-1 vs tree mismatch {full_path}: tree {tree_entry['sha']} != actual {actual_git_sha}")
        if tree_entry.get("size") is not None and actual_size != tree_entry["size"]:
            failures.append(f"Size vs tree mismatch {full_path}: tree {tree_entry['size']} != actual {actual_size}")

    return failures


def main():
    ap = argparse.ArgumentParser(
        description="V6 publication integrity verifier (corrected F-06), read-only")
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
    manifest_filename = args.manifest
    sidecar_filename = args.sidecar
    manifest_path = f"{package_dir}/{manifest_filename}"
    sidecar_path = f"{package_dir}/{sidecar_filename}"

    print("=" * 70)
    print("HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 V6 PUBLICATION VERIFY (CORRECTED F-06)")
    print("=" * 70)
    print(f"Commit SHA: {commit_sha}")
    print(f"Repository: {owner_repo}")
    print(f"Package directory: {package_dir}")
    print(f"Manifest: {manifest_path}")
    print(f"Sidecar: {sidecar_path}")
    print(f"Read-only: no repository writes, no production changes, no credentials")

    # ------------------------------------------------------------------
    # Stage 1: Fetch commit metadata and parent SHA
    # ------------------------------------------------------------------
    print("\n=== 1. Commit Metadata ===")
    stage = "stage1_commit"
    try:
        commit_data = fetch_commit(owner_repo, commit_sha)
        actual_sha = commit_data.get("sha", "").lower()
        parents = [p.get("sha") for p in commit_data.get("parents", [])]
        if not parents:
            parents = [p.get("sha") for p in commit_data.get("commit", {}).get("parents", [])]
        tree_info = commit_data.get("commit", {}).get("tree", {})
        tree_sha = tree_info.get("sha") if isinstance(tree_info, dict) else None
        info_msg(f"Resolved commit: {actual_sha}", stage)
        info_msg(f"Parent SHA: {parents[0] if parents else 'none (root)'}", stage)
        info_msg(f"Tree SHA: {tree_sha}", stage)
        if actual_sha != commit_sha:
            fail(f"Resolved commit {actual_sha} != requested {commit_sha}", stage)
            print(f"\nRESULT: FAIL ({len(failures)} failure(s))")
            sys.exit(1)
        pass_msg(f"Commit SHA matches requested {commit_sha}", stage)
    except Exception as e:
        fail(f"Could not fetch commit {commit_sha}: {e}", stage)
        print(f"\nRESULT: FAIL ({len(failures)} failure(s))")
        sys.exit(1)
    parent_sha = parents[0] if parents else None

    # ------------------------------------------------------------------
    # Stage 2: Fetch current main branch tip (for reporting)
    # ------------------------------------------------------------------
    print("\n=== 2. Current Main Branch Tip ===")
    stage = "stage2_main_tip"
    main_sha = None
    try:
        ref_data = fetch_ref(owner_repo, "heads/main")
        main_sha = ref_data.get("object", {}).get("sha")
        info_msg(f"Current main HEAD: {main_sha}", stage)
        pass_msg(f"Fetched current main tip: {main_sha}", stage)
    except Exception as e:
        fail(f"Could not fetch current main tip: {e}", stage)
        main_sha = "unknown"

    # ------------------------------------------------------------------
    # Stage 3: Fetch recursive tree; verify truncated=false
    # ------------------------------------------------------------------
    print("\n=== 3. Recursive Tree ===")
    stage = "stage3_tree"
    try:
        tree_data = fetch_recursive_tree(owner_repo, tree_sha)
        truncated = tree_data.get("truncated")
        total_entries = len(tree_data.get("tree", []))
        info_msg(f"Tree truncated: {truncated}", stage)
        info_msg(f"Total tree entries: {total_entries}", stage)
        if truncated is not False:
            fail(f"Recursive tree truncated={truncated}; must be false for complete inventory", stage)
        else:
            pass_msg("Recursive tree complete (truncated=false)", stage)
    except Exception as e:
        fail(f"Could not fetch recursive tree: {e}", stage)
        print(f"\nRESULT: FAIL ({len(failures)} failure(s))")
        sys.exit(1)

    # Build tree path -> {sha, type, size} lookup keyed by FULL path.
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
    # Stage 4: Get V6 package directory tree (filter by package_dir prefix)
    # ------------------------------------------------------------------
    print(f"\n=== 4. V6 Package Directory Tree ({package_dir}/) ===")
    stage = "stage4_package_tree"
    prefix = package_dir + "/"
    package_tree = {p: v for p, v in tree_lookup.items() if p.startswith(prefix)}
    info_msg(f"Package directory entries: {len(package_tree)}", stage)
    for p in sorted(package_tree.keys()):
        info_msg(f"  {p} ({package_tree[p]['type']}, sha={package_tree[p]['sha']})", stage)
    if len(package_tree) == 0:
        fail(f"No files found under package prefix {prefix}", stage)

    # ------------------------------------------------------------------
    # Stage 5: Download manifest and sidecar via immutable raw URL
    # ------------------------------------------------------------------
    print(f"\n=== 5. Fetch Manifest and Sidecar ===")
    stage = "stage5_fetch_controls"
    manifest_url = raw_url(owner_repo, commit_sha, manifest_path)
    sidecar_url = raw_url(owner_repo, commit_sha, sidecar_path)

    # F-06: forbid mutable main URL for package payload download
    if "/main/" in manifest_url or "?ref=" in manifest_url:
        fail("Manifest URL must not use /main/ or ?ref= (must pin full commit SHA)", stage)
    if "/main/" in sidecar_url or "?ref=" in sidecar_url:
        fail("Sidecar URL must not use /main/ or ?ref= (must pin full commit SHA)", stage)

    try:
        manifest_bytes = fetch_bytes(manifest_url)
        manifest_sha256 = sha256_bytes(manifest_bytes)
        manifest_size = len(manifest_bytes)
        manifest_git_sha = git_blob_sha1(manifest_bytes)
        info_msg(f"Manifest URL: {manifest_url}", stage)
        info_msg(f"Manifest size: {manifest_size} bytes", stage)
        info_msg(f"Manifest SHA-256: {manifest_sha256}", stage)
        info_msg(f"Manifest Git blob SHA-1: {manifest_git_sha}", stage)
        pass_msg("Manifest fetched via immutable raw URL", stage)
    except Exception as e:
        fail(f"Could not fetch manifest {manifest_path}: {e}", stage)
        print(f"\nRESULT: FAIL ({len(failures)} failure(s))")
        sys.exit(1)

    try:
        sidecar_bytes = fetch_bytes(sidecar_url)
        sidecar_sha256 = sha256_bytes(sidecar_bytes)
        sidecar_size = len(sidecar_bytes)
        sidecar_git_sha = git_blob_sha1(sidecar_bytes)
        sidecar_text = sidecar_bytes.decode("ascii").strip()
        sidecar_hash = sidecar_text.split()[0] if sidecar_text else ""
        info_msg(f"Sidecar URL: {sidecar_url}", stage)
        info_msg(f"Sidecar size: {sidecar_size} bytes", stage)
        info_msg(f"Sidecar SHA-256: {sidecar_sha256}", stage)
        info_msg(f"Sidecar Git blob SHA-1: {sidecar_git_sha}", stage)
        info_msg(f"Sidecar content hash field: {sidecar_hash}", stage)
        pass_msg("Sidecar fetched via immutable raw URL", stage)
    except Exception as e:
        fail(f"Could not fetch sidecar {sidecar_path}: {e}", stage)
        print(f"\nRESULT: FAIL ({len(failures)} failure(s))")
        sys.exit(1)

    # ------------------------------------------------------------------
    # Stage 6: Verify sidecar SHA-256 matches manifest bytes
    # ------------------------------------------------------------------
    print("\n=== 6. Sidecar SHA-256 Verification ===")
    stage = "stage6_sidecar_hash"
    if sidecar_hash != manifest_sha256:
        fail(f"Sidecar hash {sidecar_hash} != SHA-256 of manifest bytes {manifest_sha256}", stage)
    else:
        pass_msg("Sidecar hash matches SHA-256 of manifest bytes", stage)

    # ------------------------------------------------------------------
    # Stage 7: Parse manifest and verify control-file separation (P-02 fix)
    # ------------------------------------------------------------------
    print("\n=== 7. Manifest Parse and Control-File Separation ===")
    stage = "stage7_manifest_parse"
    try:
        manifest = json.loads(manifest_bytes.decode("utf-8"))
    except Exception as e:
        fail(f"Could not parse manifest JSON: {e}", stage)
        print(f"\nRESULT: FAIL ({len(failures)} failure(s))")
        sys.exit(1)

    manifest_files = manifest.get("files", {})
    if not isinstance(manifest_files, dict):
        fail("Manifest 'files' is not an object/map", stage)
        print(f"\nRESULT: FAIL ({len(failures)} failure(s))")
        sys.exit(1)

    manifest_paths = set(manifest_files.keys())
    info_msg(f"Manifest lists {len(manifest_paths)} payload files", stage)

    # P-02 fix: control files are excluded from the manifest payload list.
    # All paths here are relative to the package root.
    control_paths = {manifest_filename, sidecar_filename}
    expected_tree_rel = manifest_paths | control_paths

    tree_rel_paths = {p[len(prefix):] for p in package_tree.keys()}
    info_msg(f"GitHub tree has {len(tree_rel_paths)} files under {package_dir}/", stage)
    info_msg(f"Expected tree paths (payload + 2 controls): {len(expected_tree_rel)}", stage)

    # P-02 check: actual tree path set exactly equals expected_tree_paths (relative).
    path_set_failures = check_tree_path_set(tree_rel_paths, manifest_paths, control_paths)
    for f in path_set_failures:
        fail(f, stage)
    if not path_set_failures:
        pass_msg("Package tree path set exactly equals payload + 2 control files", stage)
        pass_msg("Manifest payload path set equals tree payload paths (controls excluded)", stage)

    # ------------------------------------------------------------------
    # Stage 8: Verify manifest and sidecar against Git tree (P-01 fix: exact path)
    # ------------------------------------------------------------------
    print("\n=== 8. Manifest and Sidecar vs Git Tree ===")
    stage = "stage8_controls_vs_tree"

    # Manifest: look up ONLY the exact package path.
    manifest_full_path = manifest_path  # already package_dir/manifest_filename
    manifest_tree_entry = tree_lookup.get(manifest_full_path)
    control_failures = verify_control_file_vs_tree(
        manifest_tree_entry, manifest_full_path, manifest_git_sha, manifest_size
    )
    for f in control_failures:
        fail(f, stage)
    if not control_failures:
        pass_msg(f"Manifest Git blob SHA-1 matches tree: {manifest_git_sha}", stage)
        pass_msg(f"Manifest size matches tree: {manifest_size} bytes", stage)

    # Sidecar: look up ONLY the exact package path.
    sidecar_full_path = sidecar_path  # already package_dir/sidecar_filename
    sidecar_tree_entry = tree_lookup.get(sidecar_full_path)
    control_failures = verify_control_file_vs_tree(
        sidecar_tree_entry, sidecar_full_path, sidecar_git_sha, sidecar_size
    )
    for f in control_failures:
        fail(f, stage)
    if not control_failures:
        pass_msg(f"Sidecar Git blob SHA-1 matches tree: {sidecar_git_sha}", stage)
        pass_msg(f"Sidecar size matches tree: {sidecar_size} bytes", stage)

    # ------------------------------------------------------------------
    # Stage 9: Per-file payload verification (P-01 fix: exact package path)
    # ------------------------------------------------------------------
    print(f"\n=== 9. Per-File Payload Verification (SHA-256, size, Git blob SHA-1) ===")
    stage = "stage9_payload"
    verified_count = 0
    for rel_path, exp_entry in sorted(manifest_files.items()):
        if not isinstance(exp_entry, dict):
            fail(f"Manifest entry {rel_path} is not an object", stage)
            continue
        # P-01 fix: construct exact package path and use ONLY it.
        full_path = full_package_path(package_dir, rel_path)
        # Download via immutable raw URL using the FULL package path (never unqualified root path).
        file_url = raw_url(owner_repo, commit_sha, full_path)

        exp_size = exp_entry.get("size")
        exp_sha256 = exp_entry.get("sha256")
        exp_git_sha = exp_entry.get("git_blob_sha") or exp_entry.get("git_sha")

        try:
            data = fetch_bytes(file_url)
            actual_size = len(data)
            actual_sha256 = sha256_bytes(data)
            actual_git_sha = git_blob_sha1(data)

            ok = True
            payload_failures = verify_payload_file(
                tree_entry, full_path, exp_entry, actual_size, actual_sha256, actual_git_sha
            )
            for f in payload_failures:
                fail(f, stage)
                ok = False

            if ok:
                verified_count += 1
                pass_msg(f"  OK: {rel_path} (size={actual_size}, sha256={actual_sha256[:12]}..., git_sha={actual_git_sha[:12]}...)", stage)

        except Exception as e:
            fail(f"Could not verify {rel_path}: {e}", stage)

    info_msg(f"Verified {verified_count}/{len(manifest_files)} payload files", stage)

    # ------------------------------------------------------------------
    # Stage 10: Historical artifact preservation (V5/V4 unchanged)
    # ------------------------------------------------------------------
    print("\n=== 10. Historical Artifact Preservation (V5/V4 unchanged) ===")
    stage = "stage10_preservation"
    historical_paths = [
        f"F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V5_2026-12-31/",
        f"F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31/",
        f"F03_POST_AUDIT_EVIDENCE_V3_1_3_1_RECONCILIATION_CORRECTION_2026-12-31/",
    ]
    for hp in historical_paths:
        found = any(p.startswith(hp) for p in tree_lookup.keys())
        if found:
            pass_msg(f"Historical path preserved: {hp}", stage)
        else:
            info_msg(f"Historical path not found in tree: {hp} (may be outside this commit's scope)", stage)

    # ------------------------------------------------------------------
    # Stage 11: Result determination
    # ------------------------------------------------------------------
    print(f"\n=== 11. Result ===")
    print(f"  Failures: {len(failures)}")
    if failures:
        for f in failures:
            print(f"  - {f}")
    print(f"  Payload files verified: {verified_count}/{len(manifest_files)}")
    print(f"  Parent SHA: {parent_sha}")
    print(f"  Tree SHA: {tree_sha}")
    print(f"  Current main HEAD: {main_sha}")

    all_pass = (len(failures) == 0 and verified_count == len(manifest_files))
    if all_pass:
        print("  RESULT: PASS")
        return 0
    else:
        print("  RESULT: FAIL")
        return 1


if __name__ == "__main__":
    sys.exit(main())
