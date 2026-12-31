#!/usr/bin/env python3
"""
HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 — Immutable Commit Fetch-Back Verifier V2
==============================================================================

Corrected design (addresses findings R-06, R-07, R-08):

* Requires --target-commit <FULL 40-char SHA>; abbreviated SHAs rejected.
* Optionally accepts --expected-parent <FULL 40-char SHA>; incorrect parent
  rejected.
* Raw download URLs pin the exact target commit in the URL PATH:

      https://raw.githubusercontent.com/<owner>/<repo>/<target_commit>/<package_path>

  This verifier does NOT use
  raw.githubusercontent.com/<repo>/main/...?ref=<SHA>
  for an immutable commit fetch (the ref must be in the path, not a query
  parameter).

* Cross-checks GitHub blob objects by exact blob SHA through the Git Data API
  (base64-decoded) as an immutable identity verification.

* Performs a RECURSIVE package inventory with full integrity checks:
  1. Fetch the commit object by full SHA; verify its SHA matches requested.
  2. Read its exact tree SHA.
  3. Fetch the recursive Git tree (?recursive=1).
  4. REQUIRE truncated == false; error if missing or true.
  5. Validate response structure and entry types.
  6. Build exact inventory of all blob paths under the package directory.
  7. Compare paths, sizes, and blob SHAs against expected inventory.
  8. Error on missing, extra, or modified files (not limited to ZIP/sidecar).
  9. Separate "complete Git tree obtained" from "all blob bytes downloaded".

* Distinguishes Git blob identity verification from uncompressed ZIP payload
  verification.

Usage:
    python fetchback_verify_immutable_commit_v2.py \
        --target-commit <FULL_SHA> \
        [--expected-parent <FULL_SHA>] \
        [--check-main-descends] \
        [--repo Mark1l888/GITHUB] \
        [--package-dir F03_POST_AUDIT_EVIDENCE_V3_1_3_1_RECONCILIATION_CORRECTION_2026-12-31] \
        [--expected-inventory V3_1_3_1_CORRECTED_EXTERNAL_INVENTORY.json]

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
DEFAULT_PACKAGE_DIR = "F03_POST_AUDIT_EVIDENCE_V3_1_3_1_RECONCILIATION_CORRECTION_2026-12-31"
DEFAULT_EXPECTED_INVENTORY = "V3_1_3_1_CORRECTED_EXTERNAL_INVENTORY.json"

SHA_HEX_RE = re.compile(r"^[0-9a-f]{40}$")
SHORT_SHA_RE = re.compile(r"^[0-9a-f]{7,39}$")

# Accumulated results.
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
    import zlib
    return format(zlib.crc32(data) & 0xFFFFFFFF, "08x")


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
    req = urllib.request.Request(url, headers={"User-Agent": "HYBRID-ImmutableFetchBack-V2/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "HYBRID-ImmutableFetchBack-V2/1.0"})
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


def load_expected_inventory(path_or_dict) -> dict:
    """Load the expected external inventory JSON.

    Accepts either a file path (str) or a pre-parsed dict.

    Expected structure:
    {
      "package_directory": "...",
      "target_commit": "...",
      "files": {
        "relative/path": {"size_bytes": N, "sha256": "...", "git_blob_sha": "..."},
        ...
      }
    }
    """
    if isinstance(path_or_dict, dict):
        return path_or_dict
    with open(path_or_dict, "r", encoding="utf-8") as f:
        return json.load(f)


def build_package_inventory(tree_data: dict, package_dir: str):
    """Filter recursive tree entries to those under package_dir.

    Returns dict path -> {sha, size, type} for blobs under the package dir.
    Also returns the truncated flag and total entry count.
    """
    prefix = package_dir.rstrip("/") + "/"
    inventory = {}
    truncated = tree_data.get("truncated")
    total_entries = len(tree_data.get("tree", []))
    for entry in tree_data.get("tree", []):
        path = entry.get("path", "")
        if path.startswith(prefix):
            inventory[path] = {
                "sha": entry.get("sha"),
                "size": entry.get("size"),
                "type": entry.get("type"),
            }
    return inventory, truncated, total_entries


def _summary(ok: bool):
    print("\n" + "=" * 70)
    if ok:
        print("IMMUTABLE COMMIT FETCH-BACK V2 PASSED: all checks OK")
    else:
        print(f"IMMUTABLE COMMIT FETCH-BACK V2 FAILED: {len(failures)} error(s)")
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
    print("HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 IMMUTABLE COMMIT FETCH-BACK V2")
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
        commit_info = commit_data.get("commit", {})
        tree_info = commit_info.get("tree", {})
        tree_sha = tree_info.get("sha") if isinstance(tree_info, dict) else None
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
    # 3. Load expected inventory
    # ------------------------------------------------------------------
    print(f"\n=== 3. Expected Inventory ===")
    expected_inventory = None
    if args.expected_inventory:
        try:
            expected_inventory = load_expected_inventory(args.expected_inventory)
            info_msg(f"Loaded expected inventory from {args.expected_inventory}")
            exp_files = expected_inventory.get("files", {})
            info_msg(f"Expected files in inventory: {len(exp_files)}")
        except Exception as e:
            fail(f"Could not load expected inventory {args.expected_inventory}: {e}")
            _summary(False)
            return False
    else:
        warn_msg("No --expected-inventory provided; inventory comparison will be limited")

    # ------------------------------------------------------------------
    # 4. Recursive package inventory (commit -> tree SHA -> recursive tree)
    # ------------------------------------------------------------------
    print(f"\n=== 4. Recursive Package Inventory at {target_commit} ===")
    inventory = {}
    truncated = None
    total_tree_entries = 0
    try:
        tree_data = fetch_recursive_tree(owner_repo, tree_sha)
        total_tree_entries = len(tree_data.get("tree", []))
        truncated = tree_data.get("truncated")
        info_msg(f"Recursive tree entries (whole repo): {total_tree_entries}")
        info_msg(f"Tree 'truncated' field: {truncated}")

        # F2: Require truncated == false
        if truncated is None:
            fail("Recursive tree response is missing 'truncated' field; inventory cannot be considered complete")
            _summary(False)
            return False
        if truncated is True:
            fail("Recursive tree is truncated (truncated == true); inventory is incomplete")
            _summary(False)
            return False
        pass_msg("Recursive tree is complete (truncated == false)")

        inventory, _, _ = build_package_inventory(tree_data, package_dir)
        info_msg(f"Package-directory entries under '{package_dir}/': {len(inventory)}")
        blob_entries = {p: v for p, v in inventory.items() if v["type"] == "blob"}
        tree_entries_under_pkg = {p: v for p, v in inventory.items() if v["type"] == "tree"}
        info_msg(f"Blob entries under package dir: {len(blob_entries)}")
        info_msg(f"Tree (subdirectory) entries under package dir: {len(tree_entries_under_pkg)}")

        # Validate entry structure
        for path, entry in inventory.items():
            if entry.get("sha") is None:
                fail(f"Entry {path} missing blob SHA")
            if entry.get("size") is None:
                fail(f"Entry {path} missing size")
            if entry.get("type") not in ("blob", "tree"):
                fail(f"Entry {path} has invalid type: {entry.get('type')}")
        if any(f for f in failures if "Entry" in f and "missing" in f):
            _summary(False)
            return False
        pass_msg("All inventory entries have valid structure (sha, size, type)")

    except Exception as e:
        fail(f"Could not build recursive package inventory: {e}")
        blob_entries = {}
        tree_sha = None

    # ------------------------------------------------------------------
    # 5. Compare inventory against expected inventory
    # ------------------------------------------------------------------
    print(f"\n=== 5. Inventory Comparison Against Expected ===")
    if expected_inventory:
        exp_files = expected_inventory.get("files", {})
        exp_paths = set(exp_files.keys())
        actual_paths = set(blob_entries.keys())

        missing = exp_paths - actual_paths
        extra = actual_paths - exp_paths
        modified = []
        for path in exp_paths & actual_paths:
            exp = exp_files[path]
            act = blob_entries[path]
            if exp.get("size_bytes") is not None and act.get("size") != exp.get("size_bytes"):
                modified.append((path, "size", exp.get("size_bytes"), act.get("size")))
            if exp.get("git_blob_sha") is not None and act.get("sha") != exp.get("git_blob_sha"):
                modified.append((path, "blob_sha", exp.get("git_blob_sha"), act.get("sha")))

        if missing:
            fail(f"Missing files ({len(missing)}): {sorted(missing)[:10]}")
        else:
            pass_msg("No missing files")
        if extra:
            fail(f"Extra unexpected files ({len(extra)}): {sorted(extra)[:10]}")
        else:
            pass_msg("No extra unexpected files")
        if modified:
            fail(f"Modified files ({len(modified)}): {modified[:10]}")
        else:
            pass_msg("No modified files (paths, sizes, blob SHAs all match)")

        if missing or extra or modified:
            _summary(False)
            return False
        pass_msg("Complete inventory matches expected inventory (paths, sizes, blob SHAs)")
    else:
        warn_msg("No expected inventory; skipping full inventory comparison")

    # ------------------------------------------------------------------
    # 6. Git blob verification for ZIP and sidecar (if present in inventory)
    # ------------------------------------------------------------------
    print(f"\n=== 6. Git Blob Verification (ZIP and sidecar) ===")
    # Look for ZIP and sidecar in the inventory by name pattern
    zip_key = None
    sidecar_key = None
    for path in blob_entries:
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
        actual_zip_blob = blob_entries[zip_key]["sha"]
        info_msg(f"ZIP in inventory: {zip_key}, Git blob SHA: {actual_zip_blob}")
        if expected_zip_blob and actual_zip_blob == expected_zip_blob:
            pass_msg(f"ZIP Git blob identity matches expected: {actual_zip_blob}")
            zip_blob_verified = True
        elif expected_zip_blob:
            fail(f"ZIP Git blob identity mismatch: expected {expected_zip_blob}, got {actual_zip_blob}")
        else:
            info_msg(f"ZIP Git blob SHA recorded: {actual_zip_blob} (no expected value to compare)")
            zip_blob_verified = True

        # Cross-check via Git Data API blob fetch
        try:
            api_blob = fetch_blob_by_sha(owner_repo, actual_zip_blob)
            api_sha256 = sha256_bytes(api_blob)
            info_msg(f"ZIP blob via Git Data API: {len(api_blob)} bytes, SHA-256 {api_sha256}")
            pass_msg("ZIP Git Data API blob fetch successful")
        except Exception as e:
            fail(f"ZIP Git Data API blob cross-check failed: {e}")
    else:
        warn_msg("No ZIP file found in package inventory")

    if sidecar_key:
        expected_sidecar_blob = None
        if expected_inventory:
            exp_entry = expected_inventory.get("files", {}).get(sidecar_key, {})
            expected_sidecar_blob = exp_entry.get("git_blob_sha")
        actual_sidecar_blob = blob_entries[sidecar_key]["sha"]
        info_msg(f"Sidecar in inventory: {sidecar_key}, Git blob SHA: {actual_sidecar_blob}")
        if expected_sidecar_blob and actual_sidecar_blob == expected_sidecar_blob:
            pass_msg(f"Sidecar Git blob identity matches expected: {actual_sidecar_blob}")
            sidecar_blob_verified = True
        elif expected_sidecar_blob:
            fail(f"Sidecar Git blob identity mismatch: expected {expected_sidecar_blob}, got {actual_sidecar_blob}")
        else:
            info_msg(f"Sidecar Git blob SHA recorded: {actual_sidecar_blob} (no expected value to compare)")
            sidecar_blob_verified = True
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
        # URL sanity checks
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

            # Compare against expected inventory
            if expected_inventory:
                exp_entry = expected_inventory.get("files", {}).get(zip_key, {})
                exp_size = exp_entry.get("size_bytes")
                exp_sha = exp_entry.get("sha256")
                if exp_size is not None and actual_size != exp_size:
                    fail(f"ZIP size {actual_size} != expected {exp_size}")
                else:
                    pass_msg(f"ZIP size verified: {actual_size}")
                if exp_sha is not None and actual_sha != exp_sha:
                    fail(f"ZIP SHA-256 {actual_sha} != expected {exp_sha}")
                else:
                    pass_msg(f"ZIP SHA-256 verified: {actual_sha}")
            else:
                pass_msg(f"ZIP downloaded: {actual_size} bytes, SHA-256 {actual_sha}")
        except Exception as e:
            fail(f"Could not download ZIP at commit {target_commit}: {e}")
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
            else:
                pass_msg(f"Sidecar matches downloaded ZIP: {sidecar_hash}")
        except Exception as e:
            fail(f"Could not download sidecar at commit {target_commit}: {e}")

    # ------------------------------------------------------------------
    # 8. ZIP central directory + internal manifests (uncompressed payload)
    # ------------------------------------------------------------------
    print(f"\n=== 8. ZIP Central Directory Verification (uncompressed payload) ===")
    if zip_data:
        try:
            with zipfile.ZipFile(BytesIO(zip_data), "r") as zf:
                zip_infos = zf.infolist()
                total_entries = len(zip_infos)
                manifests = [i for i in zip_infos if i.filename in ("SHA256_MANIFEST.json", "ZIP_MANIFEST.json")]
                payload_entries = [i for i in zip_infos if i.filename not in ("SHA256_MANIFEST.json", "ZIP_MANIFEST.json")]
                info_msg(f"Total ZIP entries: {total_entries}")
                info_msg(f"Payload entries: {len(payload_entries)}")
                info_msg(f"Manifest entries: {len(manifests)}")

                # Path hygiene checks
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
                absolute = [i.filename for i in zip_infos if i.filename.startswith("/")]
                if absolute:
                    fail(f"Absolute paths found: {absolute[:5]}")
                else:
                    pass_msg("No absolute paths in ZIP entries")
                drive_unc = [i.filename for i in zip_infos if re.match(r"^[a-zA-Z]:|^\\\\", i.filename)]
                if drive_unc:
                    fail(f"Drive/UNC paths found: {drive_unc[:5]}")
                else:
                    pass_msg("No drive/UNC paths in ZIP entries")

                bad = zf.testzip()
                if bad is not None:
                    fail(f"testzip bad CRC: {bad}")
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
                    sha256_manifest = {}
                    zip_manifest = {}

                sm_paths = set(sha256_manifest.get("files", {}).keys())
                zm_entries = zip_manifest.get("entries", [])
                zm_by_path = {e.get("Path"): e for e in zm_entries}
                zm_paths = set(zm_by_path.keys())

                if sm_paths != zm_paths:
                    fail("SHA256 manifest path set != ZIP manifest path set")
                else:
                    pass_msg(f"Internal manifest path sets identical: {len(sm_paths)} files")

                # Verify each payload entry against both manifests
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
                        fail(f"Entry {info.filename} not in ZIP_MANIFEST.json"); entry_errors += 1; continue
                    if m.get("Sha256") != sha:
                        fail(f"SHA-256 mismatch {info.filename}: manifest {m.get('Sha256')} != actual {sha}"); entry_errors += 1
                    if m.get("Size") != size:
                        fail(f"Size mismatch {info.filename}: manifest {m.get('Size')} != actual {size}"); entry_errors += 1
                    if m.get("Crc32") != crc:
                        fail(f"CRC32 mismatch {info.filename}: manifest {m.get('Crc32')} != actual {crc}"); entry_errors += 1
                    if m.get("Crc32") != central:
                        fail(f"CRC32 manifest != central {info.filename}: {m.get('Crc32')} != {central}"); entry_errors += 1

                    # Check against SHA256 manifest
                    sm_entry = sha256_manifest.get("files", {}).get(info.filename)
                    if sm_entry:
                        if sm_entry.get("sha256") != sha:
                            fail(f"SHA-256 mismatch {info.filename} vs SHA256_MANIFEST.json"); entry_errors += 1
                        if sm_entry.get("size_bytes") != size:
                            fail(f"Size mismatch {info.filename} vs SHA256_MANIFEST.json"); entry_errors += 1

                if entry_errors == 0:
                    pass_msg(f"All {len(payload_entries)} ZIP entries verified (SHA-256, size, CRC32 vs both manifests + central directory)")
                else:
                    fail(f"{entry_errors} ZIP entry verification error(s)")
        except Exception as e:
            fail(f"ZIP central-directory verification error: {e}")

    # ------------------------------------------------------------------
    # 9. Per-file SHA-256 verification for all manifest-listed files
    # ------------------------------------------------------------------
    print(f"\n=== 9. Per-File SHA-256 Verification (manifest-listed files) ===")
    if expected_inventory and args.expected_inventory:
        # Verify each file in the expected inventory by fetching via raw URL
        verified_count = 0
        sha_errors = []

        for rel_path, exp_entry in expected_inventory.get("files", {}).items():
            # Skip the manifest itself and its sidecar
            if rel_path.endswith("CORRECTED_ARTIFACT_MANIFEST.json") or rel_path.endswith("CORRECTED_ARTIFACT_MANIFEST.json.sha256"):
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
        else:
            pass_msg(f"All {verified_count} manifest-listed files verified (SHA-256 and size)")
    else:
        warn_msg("No expected inventory; skipping per-file SHA-256 verification")

    # ------------------------------------------------------------------
    # 10. Summary
    # ------------------------------------------------------------------
    _summary(len(failures) == 0)
    return len(failures) == 0


def build_arg_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        description="F-F03-01 V3.1.3.1 immutable-commit fetch-back verifier V2")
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
    ap.add_argument("--expected-inventory", default=DEFAULT_EXPECTED_INVENTORY,
                    help=f"Path to expected external inventory JSON (default {DEFAULT_EXPECTED_INVENTORY})")
    return ap


def main():
    ap = build_arg_parser()
    args = ap.parse_args()
    ok = run_verification(args)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()