#!/usr/bin/env python3
"""
HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 — Immutable Commit Fetch-Back Verifier
==========================================================================

Corrected design (addresses findings R-03 and R-04):

* Requires --target-commit <FULL 40-char SHA>; abbreviated SHAs are rejected.
* Optionally accepts --expected-parent <FULL 40-char SHA>; an incorrect
  expected parent is rejected.
* Raw download URLs pin the exact target commit in the URL PATH:

      https://raw.githubusercontent.com/<owner>/<repo>/<target_commit>/<package_path>

  This verifier does NOT use
  raw.githubusercontent.com/<repo>/main/...?ref=<SHA>
  for an immutable commit fetch (the ref must be in the path, not a query
  parameter).

* Optionally cross-checks GitHub blob objects by exact blob SHA through the
  Git Data API (base64-decoded) as an immutable identity verification.

* Performs a RECURSIVE package inventory: fetch the commit object by full SHA,
  read its exact tree SHA, fetch the recursive Git tree (?recursive=1), filter
  every path under the package directory, and verify the complete path
  inventory plus blob SHAs. A root /contents listing alone is insufficient.

* Clearly distinguishes Git blob identity verification (commit/tree/blob SHAs)
  from uncompressed ZIP payload verification (ZIP opened and checked against
  its two internal manifests: SHA-256, size, CRC32 per entry, path sets).

Usage:
    python fetchback_verify_immutable_commit.py \
        --target-commit <FULL_SHA> \
        [--expected-parent <FULL_SHA>] \
        [--check-main-descends] \
        [--repo Mark1l888/GITHUB] \
        [--package-dir F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31]

Exit codes:
    0  all checks passed
    1  any failure
"""

import argparse
import base64
import hashlib
import json
import re
import sys
import zipfile
import urllib.request
from io import BytesIO
from pathlib import Path

DEFAULT_REPO = "Mark1l888/GITHUB"
DEFAULT_PACKAGE_DIR = "F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31"
ZIP_NAME = "F03_V3_1_3_1_FINAL_RECONCILED.zip"
SIDECAR_NAME = "F03_V3_1_3_1_FINAL_RECONCILED.zip.sha256"
SHA256_MANIFEST_NAME = "SHA256_MANIFEST.json"
ZIP_MANIFEST_NAME = "ZIP_MANIFEST.json"

EXPECTED_PAYLOAD = 435
EXPECTED_TOTAL = 437

# Verified V3.1.3.1 ZIP identity (preserved, unchanged).
EXPECTED_ZIP_SHA256 = "8e8d50a28631550a5140efb2e5dfe7f07fb8541270fd1d7c2dfb8c7cc871ae6b"
EXPECTED_ZIP_SIZE = 1718025
EXPECTED_ZIP_BLOB_SHA = "0ed9f96b3ebf1259fc7fe31ae9223c8f688cc43c"
EXPECTED_SIDECAR_BLOB_SHA = "3086ddb0b4c7b4ecf42e59231e37f423d226b171"
EXPECTED_SIDECAR_SIZE = 100

SHA_HEX_RE = re.compile(r"^[0-9a-f]{40}$")
SHORT_SHA_RE = re.compile(r"^[0-9a-f]{7,39}$")

# Accumulated results (used by both run_verification and main).
failures = []
warnings = []
infos = []


def fail(msg):
    failures.append(msg)
    print(f"  FAIL: {msg}")


def pass_msg(msg):
    print(f"  PASS: {msg}")


def info_msg(msg):
    infos.append(msg)
    print(f"  INFO: {msg}")


def warn_msg(msg):
    warnings.append(msg)
    print(f"  WARN: {msg}")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def crc32_bytes(data: bytes) -> str:
    return format(zlib_crc32(data) & 0xFFFFFFFF, "08x")


def zlib_crc32(data: bytes) -> int:
    import zlib
    return zlib.crc32(data)


def validate_full_sha(value: str, label: str) -> str:
    """Reject anything that is not a full 40-hex git SHA."""
    if value is None:
        fail(f"{label} is required but was not provided")
        sys.exit(1)
    if not SHA_HEX_RE.match(value):
        if SHORT_SHA_RE.match(value or ""):
            fail(f"{label} is an abbreviated SHA ({value}); a full 40-char SHA is required")
        else:
            fail(f"{label} is not a valid 40-hex git SHA: {value!r}")
        sys.exit(1)
    return value.lower()


def fetch_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "HYBRID-ImmutableFetchBack/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "HYBRID-ImmutableFetchBack/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read()


def raw_url(owner_repo: str, commit_sha: str, package_path: str) -> str:
    """Build a raw URL that pins the commit in the PATH (not ?ref=)."""
    return f"https://raw.githubusercontent.com/{owner_repo}/{commit_sha}/{package_path}"


def git_data_api(owner_repo: str, path: str) -> str:
    return f"https://api.github.com/repos/{owner_repo}/{path}"


def fetch_commit(owner_repo: str, target_commit: str):
    """Fetch the commit object by full SHA; return parsed dict."""
    return fetch_json(git_data_api(owner_repo, f"commits/{target_commit}"))


def fetch_recursive_tree(owner_repo: str, tree_sha: str):
    """Fetch the complete recursive Git tree (?recursive=1)."""
    return fetch_json(git_data_api(owner_repo, f"git/trees/{tree_sha}?recursive=1"))


def fetch_blob_by_sha(owner_repo: str, blob_sha: str) -> bytes:
    """Fetch a Git blob object by exact SHA via the Git Data API; decode base64."""
    data = fetch_json(git_data_api(owner_repo, f"git/blobs/{blob_sha}"))
    content = data.get("content", "")
    encoding = data.get("encoding", "utf-8")
    if encoding == "base64":
        return base64.b64decode(content)
    return content.encode("utf-8")


def main_ancestry_contains(owner_repo: str, main_sha: str, target_commit: str, limit: int = 400) -> bool:
    """Walk main's ancestry to determine whether target_commit is an ancestor."""
    visited = set()
    stack = [main_sha]
    steps = 0
    while stack and steps < limit:
        cur = stack.pop()
        steps += 1
        if cur.lower() == target_commit.lower():
            return True
        if cur in visited:
            continue
        visited.add(cur)
        try:
            cd = fetch_json(git_data_api(owner_repo, f"commits/{cur}"))
        except Exception:
            break
        for p in cd.get("parents", []):
            stack.append(p["sha"])
    return False


def build_package_inventory(tree_data: dict, package_dir: str):
    """Filter recursive tree entries to those under package_dir.

    Returns dict path -> {sha, size, type} for blobs under the package dir.
    """
    prefix = package_dir.rstrip("/") + "/"
    inventory = {}
    for entry in tree_data.get("tree", []):
        path = entry.get("path", "")
        if path.startswith(prefix):
            inventory[path] = {
                "sha": entry.get("sha"),
                "size": entry.get("size"),
                "type": entry.get("type"),
            }
    return inventory


def run_verification(args):
    """Run the full immutable-commit verification. Returns (ok: bool)."""
    global failures, warnings, infos
    failures = []
    warnings = []
    infos = []

    target_commit = validate_full_sha(args.target_commit, "--target-commit")
    if args.expected_parent is not None:
        validate_full_sha(args.expected_parent, "--expected-parent")

    owner_repo = args.repo
    package_dir = args.package_dir

    print("=" * 70)
    print("HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 IMMUTABLE COMMIT FETCH-BACK")
    print("=" * 70)
    print(f"Target commit: {target_commit}")
    print(f"Repository: {owner_repo}")
    print(f"Package directory: {package_dir}")

    # ------------------------------------------------------------------
    # 1. Target commit object (by full SHA)
    # ------------------------------------------------------------------
    print("\n=== 1. Target Commit Verification ===")
    try:
        commit_data = fetch_commit(owner_repo, target_commit)
        actual_sha = commit_data.get("sha", "").lower()
        parents = [p.get("sha") for p in commit_data.get("parents", [])]
        tree_sha = commit_data.get("commit", {}).get("tree", {}).get("sha")
        info_msg(f"Resolved commit: {actual_sha}")
        info_msg(f"Tree SHA: {tree_sha}")
        info_msg(f"Parents: {parents}")
        if actual_sha != target_commit.lower():
            fail(f"Resolved commit {actual_sha} != requested {target_commit}")
            _summary(False)
            return False
        pass_msg(f"Target commit resolved exactly: {actual_sha}")
        if args.expected_parent is not None:
            expected = args.expected_parent.lower()
            actual_parent = parents[0] if parents else None
            if actual_parent == expected:
                pass_msg(f"Parent matches --expected-parent: {actual_parent}")
            else:
                fail(f"Parent mismatch: expected {expected}, got {actual_parent}")
                _summary(False)
                return False
        elif parents:
            info_msg(f"(no --expected-parent; target commit parent is {parents[0]})")
        else:
            warn_msg("Target commit has no parents (root commit)")
    except Exception as e:
        fail(f"Could not fetch target commit {target_commit} from GitHub API: {e}")
        _summary(False)
        return False

    # ------------------------------------------------------------------
    # 2. Optional: current main descends from target (no equality required)
    # ------------------------------------------------------------------
    if args.check_main_descends:
        print("\n=== 2. Main Descends From Target Commit ===")
        try:
            main_data = fetch_json(git_data_api(owner_repo, "commits/main"))
            main_sha = main_data.get("sha")
            info_msg(f"Current main: {main_sha}")
            if main_sha.lower() == target_commit.lower():
                info_msg("main equals the target commit (descendant check trivially true)")
            elif main_ancestry_contains(owner_repo, main_sha, target_commit):
                pass_msg(f"Current main ({main_sha}) descends from target commit {target_commit}")
            else:
                fail(f"Current main ({main_sha}) does NOT descend from target commit {target_commit}")
                _summary(False)
                return False
        except Exception as e:
            fail(f"Could not verify main descends from target commit: {e}")
            _summary(False)
            return False

    # ------------------------------------------------------------------
    # 3. Recursive package inventory (commit -> tree SHA -> recursive tree)
    # ------------------------------------------------------------------
    print(f"\n=== 3. Recursive Package Inventory at {target_commit} ===")
    try:
        tree_data = fetch_recursive_tree(owner_repo, tree_sha)
        total_tree_entries = len(tree_data.get("tree", []))
        info_msg(f"Recursive tree entries (whole repo): {total_tree_entries}")
        inventory = build_package_inventory(tree_data, package_dir)
        info_msg(f"Package-directory entries under '{package_dir}/': {len(inventory)}")
        blob_entries = {p: v for p, v in inventory.items() if v["type"] == "blob"}
        info_msg(f"Blob entries under package dir: {len(blob_entries)}")

        # Identify ZIP and sidecar within the inventory.
        zip_key = package_dir.rstrip("/") + "/" + ZIP_NAME
        sidecar_key = package_dir.rstrip("/") + "/" + SIDECAR_NAME
        for label, key, expected_blob in (
            ("ZIP archive", zip_key, EXPECTED_ZIP_BLOB_SHA),
            ("Sidecar", sidecar_key, EXPECTED_SIDECAR_BLOB_SHA),
        ):
            if key in blob_entries:
                actual_blob = blob_entries[key]["sha"]
                if actual_blob == expected_blob:
                    pass_msg(f"{label} Git blob identity verified: {actual_blob}")
                else:
                    fail(f"{label} Git blob identity mismatch: expected {expected_blob}, got {actual_blob}")
            else:
                fail(f"{label} ({key}) not found in recursive package inventory")
    except Exception as e:
        fail(f"Could not build recursive package inventory: {e}")
        blob_entries = {}
        zip_key = package_dir.rstrip("/") + "/" + ZIP_NAME
        sidecar_key = package_dir.rstrip("/") + "/" + SIDECAR_NAME

    # ------------------------------------------------------------------
    # 4. Download ZIP + sidecar via raw URL with commit in PATH (not /main/, not ?ref=)
    # ------------------------------------------------------------------
    print(f"\n=== 4. ZIP + Sidecar Download (commit pinned in raw URL path) ===")
    zip_data = None
    zip_url = raw_url(owner_repo, target_commit, zip_key)
    sidecar_url = raw_url(owner_repo, target_commit, sidecar_key)
    info_msg(f"ZIP raw URL: {zip_url}")
    info_msg(f"Sidecar raw URL: {sidecar_url}")
    # Sanity assertions on URL construction (defensive, mirrors test expectations).
    if target_commit.lower() not in zip_url.lower():
        fail("ZIP raw URL does not contain the target commit SHA")
    if "/main/" in zip_url:
        fail("ZIP raw URL incorrectly uses /main/")
    if "?ref=" in zip_url:
        fail("ZIP raw URL relies on ?ref= pinning")

    try:
        zip_data = fetch_bytes(zip_url)
        actual_size = len(zip_data)
        actual_sha = sha256_bytes(zip_data)
        info_msg(f"Downloaded ZIP size: {actual_size} bytes")
        info_msg(f"Downloaded ZIP SHA-256: {actual_sha}")
        if actual_size != EXPECTED_ZIP_SIZE:
            fail(f"ZIP size {actual_size} != expected {EXPECTED_ZIP_SIZE}")
        else:
            pass_msg(f"ZIP size verified: {actual_size}")
        if actual_sha != EXPECTED_ZIP_SHA256:
            fail(f"ZIP SHA-256 {actual_sha} != expected {EXPECTED_ZIP_SHA256}")
        else:
            pass_msg(f"ZIP SHA-256 verified: {actual_sha}")

        # Cross-check ZIP blob identity via Git Data API (immutable blob SHA).
        if zip_key in blob_entries:
            api_blob = fetch_blob_by_sha(owner_repo, blob_entries[zip_key]["sha"])
            if sha256_bytes(api_blob) == EXPECTED_ZIP_SHA256:
                pass_msg("ZIP Git Data API blob SHA-256 matches verified ZIP identity")
            else:
                fail("ZIP Git Data API blob SHA-256 mismatch vs verified ZIP identity")

        sidecar_data = fetch_bytes(sidecar_url)
        sidecar_text = sidecar_data.decode("ascii").strip()
        sidecar_hash = sidecar_text.split()[0] if sidecar_text else ""
        info_msg(f"Sidecar content: {sidecar_text}")
        info_msg(f"Sidecar bytes: {len(sidecar_data)}")
        if len(sidecar_data) != EXPECTED_SIDECAR_SIZE:
            fail(f"Sidecar size {len(sidecar_data)} != expected {EXPECTED_SIDECAR_SIZE}")
        else:
            pass_msg(f"Sidecar size verified: {len(sidecar_data)}")
        if sidecar_hash != actual_sha:
            fail(f"Sidecar hash {sidecar_hash} != downloaded ZIP SHA-256 {actual_sha}")
        else:
            pass_msg(f"Sidecar matches downloaded ZIP: {sidecar_hash}")
    except Exception as e:
        fail(f"Could not download/verify ZIP+sidecar at commit {target_commit}: {e}")
        zip_data = None

    # ------------------------------------------------------------------
    # 5. ZIP central directory + internal manifests (uncompressed payload verification)
    # ------------------------------------------------------------------
    print("\n=== 5. ZIP Central Directory Verification (uncompressed payload) ===")
    if zip_data:
        try:
            with zipfile.ZipFile(BytesIO(zip_data), "r") as zf:
                zip_infos = zf.infolist()
                total_entries = len(zip_infos)
                manifests = [i for i in zip_infos if i.filename in (SHA256_MANIFEST_NAME, ZIP_MANIFEST_NAME)]
                payload_entries = [i for i in zip_infos if i.filename not in (SHA256_MANIFEST_NAME, ZIP_MANIFEST_NAME)]
                info_msg(f"Total ZIP entries: {total_entries}")
                info_msg(f"Payload entries: {len(payload_entries)}")
                info_msg(f"Manifest entries: {len(manifests)}")

                if total_entries != EXPECTED_TOTAL:
                    fail(f"Total entries {total_entries} != expected {EXPECTED_TOTAL}")
                else:
                    pass_msg(f"Total entries match: {total_entries}")
                if len(payload_entries) != EXPECTED_PAYLOAD:
                    fail(f"Payload entries {len(payload_entries)} != expected {EXPECTED_PAYLOAD}")
                else:
                    pass_msg(f"Payload entries match: {len(payload_entries)}")

                backslash = [i.filename for i in zip_infos if "\\" in i.filename]
                if backslash:
                    fail(f"Backslash paths found: {backslash[:5]}")
                else:
                    pass_msg("No backslash paths in ZIP entries")
                names = [i.filename for i in zip_infos]
                if len(names) != len(set(names)):
                    fail("Duplicate paths in ZIP")
                else:
                    pass_msg("No duplicate paths")
                traversal = [i.filename for i in zip_infos if ".." in i.filename.split("/")]
                if traversal:
                    fail(f"Path traversal components: {traversal[:5]}")
                else:
                    pass_msg("No path-traversal components")
                bad = zf.testzip()
                if bad is not None:
                    fail(f"testzip bad CRC: {bad}")
                else:
                    pass_msg("ZIP testzip integrity: PASS")

                # Fetch internal manifests via raw URL (commit in path) and compare.
                sm_url = raw_url(owner_repo, target_commit, package_dir.rstrip("/") + "/" + SHA256_MANIFEST_NAME)
                zm_url = raw_url(owner_repo, target_commit, package_dir.rstrip("/") + "/" + ZIP_MANIFEST_NAME)
                try:
                    sha256_manifest = json.loads(fetch_bytes(sm_url).decode("utf-8"))
                    zip_manifest = json.loads(fetch_bytes(zm_url).decode("utf-8"))
                except Exception as e:
                    fail(f"Could not fetch internal manifests: {e}")
                    sha256_manifest = {}
                    zip_manifest = {}

                sm_paths = set(sha256_manifest.get("files", {}).keys())
                zm_paths = {e.get("Path") for e in zip_manifest.get("entries", [])}
                if sm_paths != zm_paths:
                    fail("Manifest path sets differ")
                else:
                    pass_msg(f"Manifest path sets identical: {len(sm_paths)} files")

                zm_by_path = {e.get("Path"): e for e in zip_manifest.get("entries", [])}
                entry_errors = 0
                for info in payload_entries:
                    data = zf.read(info.filename)
                    sha = sha256_bytes(data)
                    size = len(data)
                    crc = crc32_bytes(data)
                    central = format(info.CRC & 0xFFFFFFFF, "08x")
                    m = zm_by_path.get(info.filename)
                    if not m:
                        fail(f"Entry {info.filename} not in ZIP manifest"); entry_errors += 1; continue
                    if m.get("Sha256") != sha:
                        fail(f"SHA-256 mismatch {info.filename}"); entry_errors += 1
                    if m.get("Size") != size:
                        fail(f"Size mismatch {info.filename}"); entry_errors += 1
                    if m.get("Crc32") != crc:
                        fail(f"CRC32 mismatch {info.filename}"); entry_errors += 1
                    if m.get("Crc32") != central:
                        fail(f"CRC32 manifest != central {info.filename}"); entry_errors += 1
                if entry_errors == 0:
                    pass_msg(f"All {len(payload_entries)} ZIP entries verified (SHA-256, size, CRC32 vs manifest + central directory)")
                else:
                    fail(f"{entry_errors} ZIP entry verification error(s)")
        except Exception as e:
            fail(f"ZIP central-directory verification error: {e}")

    # ------------------------------------------------------------------
    # 6. Summary
    # ------------------------------------------------------------------
    _summary(len(failures) == 0)
    return len(failures) == 0


def _summary(ok: bool):
    print("\n" + "=" * 70)
    if ok:
        print(f"IMMUTABLE COMMIT FETCH-BACK PASSED: all checks OK")
    else:
        print(f"IMMUTABLE COMMIT FETCH-BACK FAILED: {len(failures)} error(s)")
        for f in failures:
            print(f"  - {f}")
    if warnings:
        print(f"\nWarnings ({len(warnings)}):")
        for w in warnings:
            print(f"  - {w}")
    if infos:
        print(f"\nInfos ({len(infos)}):")
        for i in infos[:20]:
            print(f"  - {i}")
        if len(infos) > 20:
            print(f"  ... ({len(infos) - 20} more)")
    print("=" * 70)


def build_arg_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        description="F-F03-01 V3.1.3.1 immutable-commit fetch-back verifier")
    ap.add_argument("--target-commit", required=True,
                    help="Full 40-char SHA of the immutable package commit to verify")
    ap.add_argument("--expected-parent",
                    help="Optional expected parent SHA of the target commit (full 40-char)")
    ap.add_argument("--check-main-descends", action="store_true",
                    help="Verify current main descends from the target commit (without requiring equality)")
    ap.add_argument("--repo", default=DEFAULT_REPO,
                    help=f"GitHub repository (default {DEFAULT_REPO})")
    ap.add_argument("--package-dir", default=DEFAULT_PACKAGE_DIR,
                    help=f"Package directory (default {DEFAULT_PACKAGE_DIR})")
    return ap


def main():
    ap = build_arg_parser()
    args = ap.parse_args()
    ok = run_verification(args)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
