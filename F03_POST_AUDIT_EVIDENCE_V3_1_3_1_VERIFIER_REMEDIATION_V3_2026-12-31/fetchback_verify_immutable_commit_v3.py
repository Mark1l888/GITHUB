#!/usr/bin/env python3
"""
HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 — Immutable Commit Fetch-Back Verifier V3
==============================================================================

Adversarial remediation of V2 verifier defects (A–G):

  A. Tree entries without `size`: blobs and trees handled separately.
     Blobs require sha + size + path. Trees require sha + type + path.
     Tree entries are NOT required to have `size` (Git API omits it).

  B. Expected inventory is mandatory for full PASS.
     Without valid expected inventory → NOT VERIFIED / PARTIAL, non-zero exit.
     --allow-partial enables diagnostic runs but result is never PASS.

  C. Inventory metadata binding:
     target_commit, package_directory, repository must match CLI args.
     Each file must have size_bytes, sha256, git_blob_sha (not null).

  D. Separate expected inventories for D1 (c17c0fa) and D2 (3c1eda5).

  E. Git Data API blob SHA verification:
     response["sha"] == expected_blob_sha; encoding check; size check;
     independent git blob SHA-1 computation and comparison.

  F. ZIP entry count: EXPECTED_TOTAL=437, EXPECTED_PAYLOAD=435,
     EXPECTED_MANIFESTS=2. Both internal manifests verified against payload.

  G. Test count documentation reflects actual executed tests.

Exit codes:
    0  VERIFIED — all mandatory checks passed (requires expected inventory)
    1  FAIL / NOT VERIFIED / PARTIAL — any failure or missing evidence
    2  Usage error (invalid arguments)

Usage:
    python fetchback_verify_immutable_commit_v3.py \
        --target-commit <FULL_SHA> \
        [--expected-parent <FULL_SHA>] \
        [--check-main-descends] \
        [--repo Mark1l888/GITHUB] \
        [--package-dir <DIR>] \
        [--expected-inventory <JSON>] \
        [--allow-partial]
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
DEFAULT_PACKAGE_DIR_D1 = "F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31"
DEFAULT_PACKAGE_DIR_D2 = "F03_POST_AUDIT_EVIDENCE_V3_1_3_1_RECONCILIATION_CORRECTION_2026-12-31"

# Defect F: ZIP entry count constants
EXPECTED_TOTAL = 437
EXPECTED_PAYLOAD = 435
EXPECTED_MANIFESTS = 2

SHA_HEX_RE = re.compile(r"^[0-9a-f]{40}$")
SHORT_SHA_RE = re.compile(r"^[0-9a-f]{7,39}$")

# Result levels (defect B)
RESULT_VERIFIED = "VERIFIED"
RESULT_PARTIAL = "PARTIAL"
RESULT_NOT_VERIFIED = "NOT VERIFIED"
RESULT_FAIL = "FAIL"

# Accumulated results.
failures = []
warnings = []
infos = []
result_level = RESULT_VERIFIED  # Start optimistic; downgraded as issues are found


def fail(msg):
    global failures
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


def set_result(level):
    global result_level
    # Priority: FAIL > NOT VERIFIED > PARTIAL > VERIFIED
    priority = {RESULT_FAIL: 0, RESULT_NOT_VERIFIED: 1, RESULT_PARTIAL: 2, RESULT_VERIFIED: 3}
    if priority.get(level, 99) < priority.get(result_level, 99):
        result_level = level


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def crc32_bytes(data: bytes) -> str:
    import zlib
    return format(zlib.crc32(data) & 0xFFFFFFFF, "08x")


def git_blob_sha1(data: bytes) -> str:
    """Compute independent git blob SHA-1: SHA-1(b"blob " + len + NUL + data)."""
    header = b"blob " + str(len(data)).encode() + b"\0"
    return hashlib.sha1(header + data).hexdigest()


def validate_full_sha(value: str, label: str, required: bool = True) -> str | None:
    """Validate a full 40-hex git SHA. Returns None if not required and missing."""
    if value is None:
        if required:
            fail(f"{label} is required but was not provided")
            sys.exit(2)
        return None
    if not SHA_HEX_RE.match(value):
        if SHORT_SHA_RE.match(value or ""):
            fail(f"{label} is an abbreviated SHA ({value}); a full 40-char SHA is required")
        else:
            fail(f"{label} is not a valid 40-hex git SHA: {value!r}")
        sys.exit(2)
    return value.lower()


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "HYBRID-ImmutableFetchBack-V3/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "HYBRID-ImmutableFetchBack-V3/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read()


def raw_url(owner_repo: str, commit_sha: str, package_path: str) -> str:
    """Build a raw URL that pins the commit in the PATH (not ?ref=)."""
    return f"https://raw.githubusercontent.com/{owner_repo}/{commit_sha}/{package_path}"


def git_data_api(owner_repo: str, path: str) -> str:
    return f"https://api.github.com/repos/{owner_repo}/{path}"


def fetch_commit(owner_repo: str, target_commit: str) -> dict:
    """Fetch the commit object by full SHA; return parsed dict."""
    return fetch_json(git_data_api(owner_repo, f"commits/{target_commit}"))


def fetch_recursive_tree(owner_repo: str, tree_sha: str) -> dict:
    """Fetch the complete recursive Git tree (?recursive=1)."""
    return fetch_json(git_data_api(owner_repo, f"git/trees/{tree_sha}?recursive=1"))


def fetch_blob_by_sha(owner_repo: str, blob_sha: str, expected_sha: str | None = None) -> dict:
    """
    Defect E: Fetch a Git blob object by exact SHA via the Git Data API.

    Verifies:
      1. response["sha"] == expected_blob_sha (if expected_sha provided)
      2. encoding is base64
      3. base64 decodes correctly
      4. size matches
      5. Independent git blob SHA-1 computation matches expected SHA
      6. SHA-256 of content computed separately

    Returns dict with: data, sha256, size, git_sha_computed, encoding, api_sha
    """
    data = fetch_json(git_data_api(owner_repo, f"git/blobs/{blob_sha}"))
    api_sha = data.get("sha", "")
    encoding = data.get("encoding", "")
    content = data.get("content", "")
    size_field = data.get("size")

    # 1. Verify response SHA matches expected
    if expected_sha is not None and api_sha.lower() != expected_sha.lower():
        fail(f"Git Data API blob SHA mismatch: expected {expected_sha}, got {api_sha}")
        set_result(RESULT_FAIL)

    # 2. Verify encoding
    if encoding != "base64":
        fail(f"Git Data API blob encoding is {encoding!r}, expected 'base64'")
        set_result(RESULT_FAIL)

    # 3. Decode base64
    try:
        decoded = base64.b64decode(content, validate=True)
    except Exception as e:
        fail(f"Git Data API blob base64 decode failed: {e}")
        set_result(RESULT_FAIL)
        return {"data": b"", "sha256": "", "size": 0, "git_sha_computed": "", "encoding": encoding, "api_sha": api_sha}

    # 4. Verify size
    if size_field is not None and len(decoded) != size_field:
        fail(f"Git Data API blob size mismatch: API says {size_field}, decoded {len(decoded)}")
        set_result(RESULT_FAIL)

    # 5. Independent git blob SHA-1 computation
    git_sha_computed = git_blob_sha1(decoded)
    if expected_sha is not None and git_sha_computed != expected_sha.lower():
        fail(f"Independent git blob SHA-1 mismatch: computed {git_sha_computed}, expected {expected_sha}")
        set_result(RESULT_FAIL)

    # 6. SHA-256 of content
    sha256 = sha256_bytes(decoded)

    return {
        "data": decoded,
        "sha256": sha256,
        "size": len(decoded),
        "git_sha_computed": git_sha_computed,
        "encoding": encoding,
        "api_sha": api_sha,
    }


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


# ---------------------------------------------------------------------------
# Defect C: Inventory metadata validation
# ---------------------------------------------------------------------------

def validate_inventory_metadata(expected_inventory: dict, target_commit: str,
                                 package_dir: str, repo: str) -> list[str]:
    """
    Validate that the expected inventory is bound to the correct commit,
    package directory, and repository. Returns list of error messages.
    """
    errors = []

    # 1. Repository binding
    inv_repo = expected_inventory.get("repository")
    if inv_repo is None:
        errors.append("Expected inventory missing 'repository' field")
    elif inv_repo != repo:
        errors.append(f"Expected inventory repository '{inv_repo}' != --repo '{repo}'")

    # 2. Package directory binding
    inv_pkg = expected_inventory.get("package_directory")
    if inv_pkg is None:
        errors.append("Expected inventory missing 'package_directory' field")
    elif inv_pkg != package_dir:
        errors.append(f"Expected inventory package_directory '{inv_pkg}' != --package-dir '{package_dir}'")

    # 3. Target commit binding
    inv_commit = expected_inventory.get("target_commit")
    if inv_commit is None:
        errors.append("Expected inventory missing 'target_commit' field")
    elif inv_commit == "pending":
        errors.append("Expected inventory target_commit is 'pending' (not a resolved immutable commit)")
    elif not SHA_HEX_RE.match(inv_commit):
        errors.append(f"Expected inventory target_commit '{inv_commit}' is not a full 40-char SHA")
    elif inv_commit.lower() != target_commit.lower():
        errors.append(f"Expected inventory target_commit '{inv_commit}' != --target-commit '{target_commit}'")

    # 4. hash_algorithm
    if expected_inventory.get("hash_algorithm") is None:
        errors.append("Expected inventory missing 'hash_algorithm' field")

    # 5. files
    files = expected_inventory.get("files")
    if files is None:
        errors.append("Expected inventory missing 'files' field")
    elif not isinstance(files, dict) or len(files) == 0:
        errors.append("Expected inventory 'files' is empty or not a dict")

    # 6. Each file entry must have size_bytes, sha256, git_blob_sha (not null)
    if isinstance(files, dict):
        for path, entry in files.items():
            if not isinstance(entry, dict):
                errors.append(f"Inventory entry {path} is not an object")
                continue
            if entry.get("size_bytes") is None:
                errors.append(f"Inventory entry {path} missing size_bytes")
            if entry.get("sha256") is None:
                errors.append(f"Inventory entry {path} missing sha256")
            gbs = entry.get("git_blob_sha")
            if gbs is None:
                errors.append(f"Inventory entry {path} missing git_blob_sha (null is not allowed in full mode)")
            elif not SHA_HEX_RE.match(gbs):
                errors.append(f"Inventory entry {path} git_blob_sha '{gbs}' is not a valid 40-char SHA")

    return errors


# ---------------------------------------------------------------------------
# Defect A: Tree entry handling — blobs and trees separated
# ---------------------------------------------------------------------------

def build_package_inventory(tree_data: dict, package_dir: str) -> dict:
    """
    Filter recursive tree entries to those under package_dir.

    Returns dict with:
      - blobs: {path: {sha, size, type}}
      - trees: {path: {sha, type}}
      - truncated: bool
      - total_entries: int
    """
    prefix = package_dir.rstrip("/") + "/"
    blobs = {}
    trees = {}
    truncated = tree_data.get("truncated")
    total_entries = len(tree_data.get("tree", []))

    for entry in tree_data.get("tree", []):
        path = entry.get("path", "")
        if not path.startswith(prefix):
            continue
        entry_type = entry.get("type")
        sha = entry.get("sha")

        if entry_type == "blob":
            blobs[path] = {
                "sha": sha,
                "size": entry.get("size"),
                "type": "blob",
            }
        elif entry_type == "tree":
            # Defect A: tree entries do NOT require size (Git API omits it)
            trees[path] = {
                "sha": sha,
                "type": "tree",
            }

    return {
        "blobs": blobs,
        "trees": trees,
        "truncated": truncated,
        "total_entries": total_entries,
    }


def validate_tree_entries(package_inventory: dict) -> None:
    """Validate structure of all tree entries (blobs and trees separately)."""
    # Blobs: require sha, size, path
    for path, entry in package_inventory["blobs"].items():
        if entry.get("sha") is None:
            fail(f"Blob entry {path} missing SHA")
            set_result(RESULT_FAIL)
        if entry.get("size") is None:
            fail(f"Blob entry {path} missing size")
            set_result(RESULT_FAIL)
        if entry.get("type") != "blob":
            fail(f"Blob entry {path} has invalid type: {entry.get('type')}")
            set_result(RESULT_FAIL)

    # Trees: require sha, type, path. Do NOT require size.
    for path, entry in package_inventory["trees"].items():
        if entry.get("sha") is None:
            fail(f"Tree entry {path} missing SHA")
            set_result(RESULT_FAIL)
        if entry.get("type") != "tree":
            fail(f"Tree entry {path} has invalid type: {entry.get('type')}")
            set_result(RESULT_FAIL)


# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------

def _summary() -> bool:
    print("\n" + "=" * 70)
    print(f"RESULT: {result_level}")
    print(f"  Failures: {len(failures)}")
    if failures:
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
    return result_level == RESULT_VERIFIED


# ---------------------------------------------------------------------------
# Main verification
# ---------------------------------------------------------------------------

def run_verification(args, allow_partial: bool = False):
    """Run the full immutable-commit verification. Returns (ok: bool)."""
    global failures, warnings, infos, result_level
    failures = []
    warnings = []
    infos = []
    result_level = RESULT_VERIFIED  # Start optimistic; downgraded as issues are found

    # Read enforce_zip_count from args (default True for real release ZIP)
    enforce_zip_count = getattr(args, "enforce_zip_count", True)

    target_commit = validate_full_sha(args.target_commit, "--target-commit")
    if args.expected_parent is not None:
        validate_full_sha(args.expected_parent, "--expected-parent")

    owner_repo = args.repo
    package_dir = args.package_dir

    print("=" * 70)
    print("HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 IMMUTABLE COMMIT FETCH-BACK V3")
    print("=" * 70)
    print(f"Target commit: {target_commit}")
    print(f"Repository: {owner_repo}")
    print(f"Package directory: {package_dir}")
    print(f"Allow partial: {allow_partial}")
    print(f"Enforce ZIP count: {enforce_zip_count}")

    # ------------------------------------------------------------------
    # 1. Target commit object (by full SHA)
    # ------------------------------------------------------------------
    print("\n=== 1. Target Commit Verification ===")
    try:
        commit_data = fetch_commit(owner_repo, target_commit)
        actual_sha = commit_data.get("sha", "").lower()
        parents = [p.get("sha") for p in commit_data.get("parents", [])]
        commit_info = commit_data.get("commit", {})
        tree_info = commit_info.get("tree", {})
        tree_sha = tree_info.get("sha") if isinstance(tree_info, dict) else None
        info_msg(f"Resolved commit: {actual_sha}")
        info_msg(f"Tree SHA: {tree_sha}")
        info_msg(f"Parents: {parents}")
        if actual_sha != target_commit.lower():
            fail(f"Resolved commit {actual_sha} != requested {target_commit}")
            set_result(RESULT_FAIL)
            _summary()
            return False
        pass_msg(f"Target commit resolved exactly: {actual_sha}")
        if args.expected_parent is not None:
            expected = args.expected_parent.lower()
            actual_parent = parents[0] if parents else None
            if actual_parent == expected:
                pass_msg(f"Parent matches --expected-parent: {actual_parent}")
            else:
                fail(f"Parent mismatch: expected {expected}, got {actual_parent}")
                set_result(RESULT_FAIL)
                _summary()
                return False
        elif parents:
            info_msg(f"(no --expected-parent; target commit parent is {parents[0]})")
        else:
            warn_msg("Target commit has no parents (root commit)")
    except Exception as e:
        fail(f"Could not fetch target commit {target_commit} from GitHub API: {e}")
        set_result(RESULT_NOT_VERIFIED)
        _summary()
        return False

    # ------------------------------------------------------------------
    # 2. Optional: current main descends from target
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
                set_result(RESULT_FAIL)
                _summary()
                return False
        except Exception as e:
            fail(f"Could not verify main descends from target commit: {e}")
            set_result(RESULT_NOT_VERIFIED)
            _summary()
            return False

    # ------------------------------------------------------------------
    # 3. Load and validate expected inventory (Defect B & C)
    # ------------------------------------------------------------------
    print(f"\n=== 3. Expected Inventory ===")
    expected_inventory = None
    inventory_valid = False

    if args.expected_inventory:
        if isinstance(args.expected_inventory, dict):
            expected_inventory = args.expected_inventory
            info_msg(f"Loaded expected inventory from dict argument")
        else:
            try:
                with open(args.expected_inventory, "r", encoding="utf-8") as f:
                    expected_inventory = json.load(f)
                info_msg(f"Loaded expected inventory from {args.expected_inventory}")
            except Exception as e:
                fail(f"Could not load expected inventory {args.expected_inventory}: {e}")
                set_result(RESULT_NOT_VERIFIED)
                expected_inventory = None

    if expected_inventory is not None:
        # Defect C: validate metadata binding
        meta_errors = validate_inventory_metadata(
            expected_inventory, target_commit, package_dir, owner_repo
        )
        if meta_errors:
            for e in meta_errors:
                fail(f"Inventory metadata: {e}")
                set_result(RESULT_FAIL)
        else:
            pass_msg("Inventory metadata bound to target commit, package dir, and repository")
            inventory_valid = True

        exp_files = expected_inventory.get("files", {})
        info_msg(f"Expected files in inventory: {len(exp_files)}")

        # Validate each file entry has required fields
        for path, entry in exp_files.items():
            if not isinstance(entry, dict):
                continue
            if entry.get("git_blob_sha") is None:
                fail(f"Inventory entry {path} has null git_blob_sha (not allowed in full mode)")
                set_result(RESULT_FAIL)
            if entry.get("size_bytes") is None:
                fail(f"Inventory entry {path} missing size_bytes")
                set_result(RESULT_FAIL)
            if entry.get("sha256") is None:
                fail(f"Inventory entry {path} missing sha256")
                set_result(RESULT_FAIL)
    else:
        # Defect B: no expected inventory → NOT VERIFIED or PARTIAL, never PASS
        if allow_partial:
            warn_msg("No --expected-inventory provided; running in PARTIAL diagnostic mode")
            set_result(RESULT_PARTIAL)
        else:
            warn_msg("No --expected-inventory provided; full verification requires expected inventory")
            set_result(RESULT_NOT_VERIFIED)

    # ------------------------------------------------------------------
    # 4. Recursive package inventory (Defect A: tree entries without size)
    # ------------------------------------------------------------------
    print(f"\n=== 4. Recursive Package Inventory at {target_commit} ===")
    package_inventory = {"blobs": {}, "trees": {}, "truncated": None, "total_entries": 0}
    tree_fetch_ok = False
    try:
        tree_data = fetch_recursive_tree(owner_repo, tree_sha)
        package_inventory["total_entries"] = len(tree_data.get("tree", []))
        package_inventory["truncated"] = tree_data.get("truncated")
        info_msg(f"Recursive tree entries (whole repo): {package_inventory['total_entries']}")
        info_msg(f"Tree 'truncated' field: {package_inventory['truncated']}")

        # Defect A: Require truncated == false
        if package_inventory["truncated"] is None:
            fail("Recursive tree response is missing 'truncated' field; inventory cannot be considered complete")
            set_result(RESULT_NOT_VERIFIED)
        elif package_inventory["truncated"] is True:
            fail("Recursive tree is truncated (truncated == true); inventory is incomplete")
            set_result(RESULT_FAIL)
        else:
            pass_msg("Recursive tree is complete (truncated == false)")
            tree_fetch_ok = True

        package_inventory = build_package_inventory(tree_data, package_dir)
        info_msg(f"Package-directory entries under '{package_dir}/': "
                 f"{len(package_inventory['blobs'])} blobs + {len(package_inventory['trees'])} trees")
        info_msg(f"Blob entries under package dir: {len(package_inventory['blobs'])}")
        info_msg(f"Tree (subdirectory) entries under package dir: {len(package_inventory['trees'])}")

        # Defect A: Validate entry structure separately for blobs and trees
        validate_tree_entries(package_inventory)

    except Exception as e:
        fail(f"Could not build recursive package inventory: {e}")
        set_result(RESULT_NOT_VERIFIED)
        tree_fetch_ok = False

    # ------------------------------------------------------------------
    # 5. Compare inventory against expected inventory (Defect B & C)
    # ------------------------------------------------------------------
    print(f"\n=== 5. Inventory Comparison Against Expected ===")
    inventory_match = False
    if expected_inventory and inventory_valid:
        exp_files = expected_inventory.get("files", {})
        exp_paths = set(exp_files.keys())
        actual_blob_paths = set(package_inventory["blobs"].keys())

        # Only compare blob entries against expected file inventory
        missing = exp_paths - actual_blob_paths
        extra = actual_blob_paths - exp_paths
        modified = []
        for path in exp_paths & actual_blob_paths:
            exp = exp_files[path]
            act = package_inventory["blobs"][path]
            if exp.get("size_bytes") is not None and act.get("size") != exp.get("size_bytes"):
                modified.append((path, "size", exp.get("size_bytes"), act.get("size")))
            if exp.get("git_blob_sha") is not None and act.get("sha") != exp.get("git_blob_sha"):
                modified.append((path, "blob_sha", exp.get("git_blob_sha"), act.get("sha")))

        if missing:
            fail(f"Missing files ({len(missing)}): {sorted(missing)[:10]}")
            set_result(RESULT_FAIL)
        else:
            pass_msg("No missing files")
        if extra:
            fail(f"Extra unexpected files ({len(extra)}): {sorted(extra)[:10]}")
            set_result(RESULT_FAIL)
        else:
            pass_msg("No extra unexpected files")
        if modified:
            fail(f"Modified files ({len(modified)}): {modified[:10]}")
            set_result(RESULT_FAIL)
        else:
            pass_msg("No modified files (paths, sizes, blob SHAs all match)")

        if not missing and not extra and not modified:
            inventory_match = True
            pass_msg("Complete blob inventory matches expected inventory (paths, sizes, blob SHAs)")
    else:
        warn_msg("Skipping inventory comparison (no valid expected inventory)")

    # ------------------------------------------------------------------
    # 6. Git blob verification for ZIP and sidecar (Defect E)
    # ------------------------------------------------------------------
    print(f"\n=== 6. Git Blob Verification (ZIP and sidecar) ===")
    zip_key = None
    sidecar_key = None
    for path in package_inventory["blobs"]:
        if path.endswith(".zip"):
            zip_key = path
        if path.endswith(".zip.sha256"):
            sidecar_key = path

    zip_blob_verified = False
    sidecar_blob_verified = False

    if zip_key:
        expected_zip_blob = None
        if expected_inventory:
            exp_entry = expected_inventory.get("files", {}).get(zip_key, {})
            expected_zip_blob = exp_entry.get("git_blob_sha")
        actual_zip_blob = package_inventory["blobs"][zip_key]["sha"]
        info_msg(f"ZIP in inventory: {zip_key}, Git blob SHA: {actual_zip_blob}")
        if expected_zip_blob and actual_zip_blob == expected_zip_blob:
            pass_msg(f"ZIP Git blob identity matches expected: {actual_zip_blob}")
            zip_blob_verified = True
        elif expected_zip_blob:
            fail(f"ZIP Git blob identity mismatch: expected {expected_zip_blob}, got {actual_zip_blob}")
            set_result(RESULT_FAIL)
        else:
            info_msg(f"ZIP Git blob SHA recorded: {actual_zip_blob} (no expected value to compare)")

        # Defect E: Cross-check via Git Data API blob fetch
        try:
            api_result = fetch_blob_by_sha(owner_repo, actual_zip_blob, expected_sha=actual_zip_blob)
            api_sha256 = api_result["sha256"]
            info_msg(f"ZIP blob via Git Data API: {api_result['size']} bytes, SHA-256 {api_sha256}")
            if api_result["git_sha_computed"] == actual_zip_blob.lower():
                pass_msg("ZIP independent git blob SHA-1 confirmed")
            else:
                fail(f"ZIP independent git blob SHA-1 mismatch: {api_result['git_sha_computed']} != {actual_zip_blob}")
                set_result(RESULT_FAIL)
            pass_msg("ZIP Git Data API blob cross-check successful")
        except Exception as e:
            fail(f"ZIP Git Data API blob cross-check failed: {e}")
            set_result(RESULT_NOT_VERIFIED)
    else:
        warn_msg("No ZIP file found in package inventory")

    if sidecar_key:
        expected_sidecar_blob = None
        if expected_inventory:
            exp_entry = expected_inventory.get("files", {}).get(sidecar_key, {})
            expected_sidecar_blob = exp_entry.get("git_blob_sha")
        actual_sidecar_blob = package_inventory["blobs"][sidecar_key]["sha"]
        info_msg(f"Sidecar in inventory: {sidecar_key}, Git blob SHA: {actual_sidecar_blob}")
        if expected_sidecar_blob and actual_sidecar_blob == expected_sidecar_blob:
            pass_msg(f"Sidecar Git blob identity matches expected: {actual_sidecar_blob}")
            sidecar_blob_verified = True
        elif expected_sidecar_blob:
            fail(f"Sidecar Git blob identity mismatch: expected {expected_sidecar_blob}, got {actual_sidecar_blob}")
            set_result(RESULT_FAIL)
        else:
            info_msg(f"Sidecar Git blob SHA recorded: {actual_sidecar_blob} (no expected value to compare)")
    else:
        warn_msg("No sidecar file found in package inventory")

    # ------------------------------------------------------------------
    # 7. Download ZIP + sidecar via raw URL with commit in PATH
    # ------------------------------------------------------------------
    print(f"\n=== 7. ZIP + Sidecar Download (commit pinned in raw URL path) ===")
    zip_data = None
    sidecar_data = None

    if zip_key:
        zip_url = raw_url(owner_repo, target_commit, zip_key)
        info_msg(f"ZIP raw URL: {zip_url}")
        if target_commit.lower() not in zip_url.lower():
            fail("ZIP raw URL does not contain the target commit SHA")
            set_result(RESULT_FAIL)
        if "/main/" in zip_url:
            fail("ZIP raw URL incorrectly uses /main/")
            set_result(RESULT_FAIL)
        if "?ref=" in zip_url:
            fail("ZIP raw URL relies on ?ref= pinning")
            set_result(RESULT_FAIL)

        try:
            zip_data = fetch_bytes(zip_url)
            actual_size = len(zip_data)
            actual_sha = sha256_bytes(zip_data)
            info_msg(f"Downloaded ZIP size: {actual_size} bytes")
            info_msg(f"Downloaded ZIP SHA-256: {actual_sha}")

            if expected_inventory:
                exp_entry = expected_inventory.get("files", {}).get(zip_key, {})
                exp_size = exp_entry.get("size_bytes")
                exp_sha = exp_entry.get("sha256")
                if exp_size is not None and actual_size != exp_size:
                    fail(f"ZIP size {actual_size} != expected {exp_size}")
                    set_result(RESULT_FAIL)
                else:
                    pass_msg(f"ZIP size verified: {actual_size}")
                if exp_sha is not None and actual_sha != exp_sha:
                    fail(f"ZIP SHA-256 {actual_sha} != expected {exp_sha}")
                    set_result(RESULT_FAIL)
                else:
                    pass_msg(f"ZIP SHA-256 verified: {actual_sha}")
            else:
                pass_msg(f"ZIP downloaded: {actual_size} bytes, SHA-256 {actual_sha}")
        except Exception as e:
            fail(f"Could not download ZIP at commit {target_commit}: {e}")
            set_result(RESULT_NOT_VERIFIED)
            zip_data = None

    if sidecar_key and zip_data:
        sidecar_url = raw_url(owner_repo, target_commit, sidecar_key)
        info_msg(f"Sidecar raw URL: {sidecar_url}")
        try:
            sidecar_data = fetch_bytes(sidecar_url)
            sidecar_text = sidecar_data.decode("ascii").strip()
            sidecar_hash = sidecar_text.split()[0] if sidecar_text else ""
            info_msg(f"Sidecar content: {sidecar_text}")
            info_msg(f"Sidecar bytes: {len(sidecar_data)}")
            if sidecar_hash != actual_sha:
                fail(f"Sidecar hash {sidecar_hash} != downloaded ZIP SHA-256 {actual_sha}")
                set_result(RESULT_FAIL)
            else:
                pass_msg(f"Sidecar matches downloaded ZIP: {sidecar_hash}")
        except Exception as e:
            fail(f"Could not download sidecar at commit {target_commit}: {e}")
            set_result(RESULT_NOT_VERIFIED)

    # ------------------------------------------------------------------
    # 8. ZIP central directory + internal manifests (Defect F)
    # ------------------------------------------------------------------
    print(f"\n=== 8. ZIP Central Directory Verification (uncompressed payload) ===")
    zip_payload_verified = False
    if zip_data:
        try:
            with zipfile.ZipFile(BytesIO(zip_data), "r") as zf:
                zip_infos = zf.infolist()
                total_entries = len(zip_infos)
                manifests = [i for i in zip_infos
                             if i.filename in ("SHA256_MANIFEST.json", "ZIP_MANIFEST.json")]
                payload_entries = [i for i in zip_infos
                                   if i.filename not in ("SHA256_MANIFEST.json", "ZIP_MANIFEST.json")]
                info_msg(f"Total ZIP entries: {total_entries}")
                info_msg(f"Payload entries: {len(payload_entries)}")
                info_msg(f"Manifest entries: {len(manifests)}")

                # Defect F: Exact entry count
                if enforce_zip_count:
                    if total_entries != EXPECTED_TOTAL:
                        fail(f"ZIP total entries {total_entries} != expected {EXPECTED_TOTAL}")
                        set_result(RESULT_FAIL)
                    else:
                        pass_msg(f"ZIP total entries: {total_entries} (expected {EXPECTED_TOTAL})")
                    if len(payload_entries) != EXPECTED_PAYLOAD:
                        fail(f"ZIP payload entries {len(payload_entries)} != expected {EXPECTED_PAYLOAD}")
                        set_result(RESULT_FAIL)
                    else:
                        pass_msg(f"ZIP payload entries: {len(payload_entries)} (expected {EXPECTED_PAYLOAD})")
                    if len(manifests) != EXPECTED_MANIFESTS:
                        fail(f"ZIP manifest entries {len(manifests)} != expected {EXPECTED_MANIFESTS}")
                        set_result(RESULT_FAIL)
                    else:
                        pass_msg(f"ZIP manifest entries: {len(manifests)} (expected {EXPECTED_MANIFESTS})")
                else:
                    info_msg(f"ZIP total entries: {total_entries} (ZIP count enforcement disabled)")
                    info_msg(f"ZIP payload entries: {len(payload_entries)} (ZIP count enforcement disabled)")
                    info_msg(f"ZIP manifest entries: {len(manifests)} (ZIP count enforcement disabled)")

                # Path hygiene checks
                backslash = [i.filename for i in zip_infos if "\\" in i.filename]
                if backslash:
                    fail(f"Backslash paths found: {backslash[:5]}")
                    set_result(RESULT_FAIL)
                else:
                    pass_msg("No backslash paths in ZIP entries")
                names = [i.filename for i in zip_infos]
                if len(names) != len(set(names)):
                    fail("Duplicate paths in ZIP")
                    set_result(RESULT_FAIL)
                else:
                    pass_msg("No duplicate paths")
                traversal = [i.filename for i in zip_infos if ".." in i.filename.split("/")]
                if traversal:
                    fail(f"Path traversal components: {traversal[:5]}")
                    set_result(RESULT_FAIL)
                else:
                    pass_msg("No path-traversal components")
                absolute = [i.filename for i in zip_infos if i.filename.startswith("/")]
                if absolute:
                    fail(f"Absolute paths found: {absolute[:5]}")
                    set_result(RESULT_FAIL)
                else:
                    pass_msg("No absolute paths in ZIP entries")
                drive_unc = [i.filename for i in zip_infos if re.match(r"^[a-zA-Z]:|^\\\\", i.filename)]
                if drive_unc:
                    fail(f"Drive/UNC paths found: {drive_unc[:5]}")
                    set_result(RESULT_FAIL)
                else:
                    pass_msg("No drive/UNC paths in ZIP entries")

                bad = zf.testzip()
                if bad is not None:
                    fail(f"testzip bad CRC: {bad}")
                    set_result(RESULT_FAIL)
                else:
                    pass_msg("ZIP testzip integrity: PASS")

                # Fetch internal manifests via raw URL (commit in path)
                pkg_prefix = package_dir.rstrip("/") + "/"
                sm_url = raw_url(owner_repo, target_commit, pkg_prefix + "SHA256_MANIFEST.json")
                zm_url = raw_url(owner_repo, target_commit, pkg_prefix + "ZIP_MANIFEST.json")
                try:
                    sha256_manifest = json.loads(fetch_bytes(sm_url).decode("utf-8"))
                    zip_manifest = json.loads(fetch_bytes(zm_url).decode("utf-8"))
                except Exception as e:
                    fail(f"Could not fetch internal manifests: {e}")
                    set_result(RESULT_NOT_VERIFIED)
                    sha256_manifest = {}
                    zip_manifest = {}

                sm_paths = set(sha256_manifest.get("files", {}).keys())
                zm_entries = zip_manifest.get("entries", [])
                zm_by_path = {e.get("Path"): e for e in zm_entries}
                zm_paths = set(zm_by_path.keys())

                # Defect F: Path sets must match
                if sm_paths != zm_paths:
                    fail("SHA256 manifest path set != ZIP manifest path set")
                    set_result(RESULT_FAIL)
                else:
                    pass_msg(f"Internal manifest path sets identical: {len(sm_paths)} files")

                # Defect F: Path sets must match actual payload paths
                payload_paths = set(i.filename for i in payload_entries)
                if sm_paths != payload_paths:
                    fail(f"Manifest path set != actual payload paths: "
                         f"manifest has {len(sm_paths)}, payload has {len(payload_paths)}")
                    set_result(RESULT_FAIL)
                else:
                    pass_msg("Manifest path sets match actual payload paths")

                # No extra paths in either manifest
                sm_extra = sm_paths - payload_paths
                zm_extra = zm_paths - payload_paths
                if sm_extra:
                    fail(f"Extra paths in SHA256 manifest: {sorted(sm_extra)[:5]}")
                    set_result(RESULT_FAIL)
                if zm_extra:
                    fail(f"Extra paths in ZIP manifest: {sorted(zm_extra)[:5]}")
                    set_result(RESULT_FAIL)

                # Defect F: Verify each payload entry against both manifests
                entry_errors = 0
                for info in payload_entries:
                    data = zf.read(info.filename)
                    sha = sha256_bytes(data)
                    size = len(data)
                    crc = crc32_bytes(data)
                    central = format(info.CRC & 0xFFFFFFFF, "08x")

                    # Check against ZIP manifest
                    m = zm_by_path.get(info.filename)
                    if not m:
                        fail(f"Entry {info.filename} not in ZIP_MANIFEST.json")
                        entry_errors += 1
                        continue
                    if m.get("Sha256") != sha:
                        fail(f"SHA-256 mismatch {info.filename}: manifest {m.get('Sha256')} != actual {sha}")
                        entry_errors += 1
                    if m.get("Size") != size:
                        fail(f"Size mismatch {info.filename}: manifest {m.get('Size')} != actual {size}")
                        entry_errors += 1
                    if m.get("Crc32") != crc:
                        fail(f"CRC32 mismatch {info.filename}: manifest {m.get('Crc32')} != actual {crc}")
                        entry_errors += 1
                    if m.get("Crc32") != central:
                        fail(f"CRC32 manifest != central {info.filename}: {m.get('Crc32')} != {central}")
                        entry_errors += 1

                    # Check against SHA256 manifest
                    sm_entry = sha256_manifest.get("files", {}).get(info.filename)
                    if not sm_entry:
                        # Defect F: missing entry must not be silently skipped via `if sm_entry`
                        fail(f"Entry {info.filename} missing from SHA256_MANIFEST.json")
                        entry_errors += 1
                    else:
                        if sm_entry.get("sha256") != sha:
                            fail(f"SHA-256 mismatch {info.filename} vs SHA256_MANIFEST.json")
                            entry_errors += 1
                        if sm_entry.get("size_bytes") != size:
                            fail(f"Size mismatch {info.filename} vs SHA256_MANIFEST.json")
                            entry_errors += 1

                if entry_errors == 0:
                    pass_msg(f"All {len(payload_entries)} ZIP entries verified (SHA-256, size, CRC32 vs both manifests + central directory)")
                    zip_payload_verified = True
                else:
                    fail(f"{entry_errors} ZIP entry verification error(s)")
                    set_result(RESULT_FAIL)
        except Exception as e:
            fail(f"ZIP central-directory verification error: {e}")
            set_result(RESULT_NOT_VERIFIED)

    # ------------------------------------------------------------------
    # 9. Per-file SHA-256 verification for all manifest-listed files
    # ------------------------------------------------------------------
    print(f"\n=== 9. Per-File SHA-256 Verification (manifest-listed files) ===")
    per_file_verified = False
    if expected_inventory and inventory_valid and zip_data:
        verified_count = 0
        sha_errors = []

        for rel_path, exp_entry in expected_inventory.get("files", {}).items():
            # Skip the manifest itself and its sidecar (handled separately)
            if rel_path.endswith("VERIFIER_REMEDIATION_MANIFEST.json") or rel_path.endswith("VERIFIER_REMEDIATION_MANIFEST.json.sha256"):
                continue
            exp_sha = exp_entry.get("sha256")
            exp_size = exp_entry.get("size_bytes")
            if exp_sha is None:
                continue  # no SHA-256 to verify against
            file_url = raw_url(owner_repo, target_commit, rel_path)
            try:
                data = fetch_bytes(file_url)
                actual_sha = sha256_bytes(data)
                actual_size = len(data)
                if actual_sha != exp_sha:
                    sha_errors.append((rel_path, exp_sha, actual_sha))
                elif exp_size is not None and actual_size != exp_size:
                    sha_errors.append((rel_path, f"size {exp_size}", f"size {actual_size}"))
                else:
                    verified_count += 1
            except Exception as e:
                sha_errors.append((rel_path, f"fetch error: {e}", ""))

        if sha_errors:
            for path, exp, act in sha_errors[:10]:
                fail(f"Per-file SHA-256 mismatch {path}: expected {exp}, got {act}")
            set_result(RESULT_FAIL)
        else:
            pass_msg(f"All {verified_count} manifest-listed files verified (SHA-256 and size)")
            per_file_verified = True
    else:
        warn_msg("Skipping per-file SHA-256 verification (no valid expected inventory or no ZIP data)")

    # ------------------------------------------------------------------
    # 10. Final result determination (Defect B)
    # ------------------------------------------------------------------
    print(f"\n=== 10. Result Determination ===")

    has_failures = len(failures) > 0
    has_inventory = expected_inventory is not None and inventory_valid
    has_tree = tree_fetch_ok
    has_inventory_match = inventory_match
    has_zip_verify = zip_payload_verified

    # Determine final result level
    if has_failures:
        set_result(RESULT_FAIL)
    elif not has_inventory:
        # No valid expected inventory → NOT VERIFIED or PARTIAL
        if allow_partial:
            set_result(RESULT_PARTIAL)
        else:
            set_result(RESULT_NOT_VERIFIED)
    elif has_inventory and not has_inventory_match:
        set_result(RESULT_FAIL)
    elif has_inventory and has_inventory_match and not has_failures:
        # Full PASS only if everything checks out
        set_result(RESULT_VERIFIED)

    # Override: never PASS without expected inventory (Defect B)
    if result_level == RESULT_VERIFIED and not has_inventory:
        set_result(RESULT_PARTIAL if allow_partial else RESULT_NOT_VERIFIED)

    # --allow-partial never results in PASS
    if allow_partial and result_level == RESULT_VERIFIED:
        set_result(RESULT_PARTIAL)

    # Print expected inventory summary for transparency
    if has_inventory:
        print(f"  Expected inventory: {len(expected_inventory.get('files', {}))} files")
        print(f"  Inventory match: {has_inventory_match}")
    else:
        print(f"  Expected inventory: NONE")

    print(f"  Final result: {result_level}")
    _summary()
    return result_level == RESULT_VERIFIED


def build_arg_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        description="F-F03-01 V3.1.3.1 immutable-commit fetch-back verifier V3")
    ap.add_argument("--target-commit", required=True,
                    help="Full 40-char SHA of the immutable package commit to verify")
    ap.add_argument("--expected-parent",
                    help="Optional expected parent SHA of the target commit (full 40-char)")
    ap.add_argument("--check-main-descends", action="store_true",
                    help="Verify current main descends from the target commit (without requiring equality)")
    ap.add_argument("--repo", default=DEFAULT_REPO,
                    help=f"GitHub repository (default {DEFAULT_REPO})")
    ap.add_argument("--package-dir", default=DEFAULT_PACKAGE_DIR_D2,
                    help="Package directory")
    ap.add_argument("--expected-inventory", default=None,
                    help="Path to expected external inventory JSON (required for full VERIFIED)")
    ap.add_argument("--allow-partial", action="store_true",
                    help="Allow diagnostic run without expected inventory (result is PARTIAL, never PASS)")
    ap.add_argument("--enforce-zip-count", action="store_true", default=True,
                    help="Enforce exact ZIP entry count (437/435/2). Default True for real release ZIP.")
    ap.add_argument("--no-enforce-zip-count", action="store_false", dest="enforce_zip_count",
                    help="Disable ZIP entry count enforcement (for synthetic test fixtures)")
    return ap


def main():
    ap = build_arg_parser()
    args = ap.parse_args()

    # Set default package dir based on target commit if not explicitly provided
    if args.package_dir == DEFAULT_PACKAGE_DIR_D2 and args.target_commit:
        # Default to D2 package dir; user can override with --package-dir
        pass

    ok = run_verification(args, allow_partial=args.allow_partial)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
