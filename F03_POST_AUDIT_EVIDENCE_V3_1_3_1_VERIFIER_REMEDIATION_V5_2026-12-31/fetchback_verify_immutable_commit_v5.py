#!/usr/bin/env python3
"""
HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 — Immutable Commit Fetch-Back Verifier V5
==============================================================================

V5 remediation of defects R-16, R-17, R-18 (builds on V4 remediation of R-09 through R-15):

  R-16 Git Data API base64 handling + false PASS:
      fetch_blob_by_sha() strips only permitted ASCII whitespace (CR, LF, space,
      tab) from Git Data API base64 content before strict validate=True decoding,
      so line-wrapped base64 is accepted while malformed content is rejected.
      The function returns a typed result with an explicit "ok" flag; it never
      returns an apparently valid result after a failed decode. The caller prints
      PASS only when ok is True, and never appends a success message after a
      failure (prints FAIL / NOT VERIFIED instead).

  R-17 SHA256_MANIFEST legacy schema compatibility:
      The original V3.1.3.1 SHA256_MANIFEST.json schema provides sha256 (+ size,
      crc32) but no size_bytes field. verify_zip_payload() and the manifest
      cross-check now treat an absent size_bytes as NOT PROVIDED / N/A instead of
      a mismatch, while still requiring the path to be present and its sha256 to
      match. ZIP_MANIFEST Size/CRC32 checks remain mandatory.

  R-18 Rate-limit evidence consistency:
      The explicit observed error during the ZIP Git Data API call was a base64
      decode failure (R-16), not rate-limit exhaustion. See V5_FINDINGS.md and the
      V5 clarification note for the reconstructed evidence and the V4
      documentation discrepancy.

  R-09 .. R-15: unchanged from V4.

  R-09 D1 tree inventory comparison:
      Validate expected tree inventory structure; compare exact expected vs
      actual tree path sets; reject missing/unexpected tree paths, incorrect
      tree SHA, and invalid tree type; fold tree comparison into inventory_match;
      never VERIFIED if tree comparison was skipped.

  R-10 ZIP tests invoke production logic:
      Extract reusable production function verify_zip_payload(...); all five
      ZIP negative tests call it and assert real failure status/diagnostic;
      one valid synthetic fixture is accepted by the same function.

  R-11 D1 inventory comparator exercised:
      Production inventory comparator tested against 444 blobs + 28 trees
      (exact paths, blob sizes, blob SHAs, tree paths, tree SHAs) plus
      missing/unexpected blob & tree paths, incorrect blob & tree SHA,
      incorrect sizes, invalid types, malformed tree entries.

  R-12 Git blob SHA-1 for every raw-downloaded file:
      For every expected file: download bytes from raw URL pinned to commit;
      compute SHA-256, size, and Git blob SHA-1 SHA1(b"blob "+len+NUL+data);
      compare all three to the independent expected inventory; fail on mismatch.
      Git Data API blob calls: require response sha == expected, base64 encoding,
      reject malformed base64, verify decoded size, require size field,
      compute git blob SHA-1 independently, compute SHA-256 separately,
      reject mismatches.

  R-13 D2 manifest + sidecar raw fetch-back (not skipped):
      Fetch V3_1_3_1_CORRECTED_ARTIFACT_MANIFEST.json and its .sha256 sidecar
      via raw URLs pinned to the target commit; verify each against expected
      SHA-256, size and Git blob SHA-1; verify sidecar content == SHA-256 of
      manifest bytes; verify manifest contents match the other six files.

  R-14 Invalid tree entry types rejected:
      Reject unexpected entry types under the package directory; reject missing
      path, missing SHA, invalid SHA format, duplicate path; treat Git submodule
      `commit` type explicitly (never silently ignored); reject malformed
      recursive tree response structure.

  R-15 Explicit final VERIFIED condition:
      Final VERIFIED requires every applicable mandatory stage to be True:
      target commit, parent (when requested), main ancestry (when requested),
      recursive tree exists & truncated=false, blob inventory exact, tree
      inventory exact (where expected), every expected raw file fetched &
      verified, Git blob SHA-1 independently verified for every downloaded
      raw file, ZIP checks passed (when package contains ZIP; NOT APPLICABLE
      for D2 which has no ZIP), manifest & sidecar verified, no failures,
      no unverified mandatory stage.

Exit codes:
    0  VERIFIED — all mandatory checks passed (requires expected inventory)
    1  FAIL / NOT VERIFIED / PARTIAL — any failure or missing evidence
    2  Usage error (invalid arguments)

Usage:
    python fetchback_verify_immutable_commit_v4.py \
        --target-commit <FULL_SHA> \
        [--expected-parent <FULL_SHA>] \
        [--check-main-descends] \
        [--repo Mark1l888/GITHUB] \
        [--package-dir <DIR>] \
        [--expected-inventory <JSON>] \
        [--allow-partial] \
        [--enforce-zip-count | --no-enforce-zip-count]
"""

import argparse
import base64
import binascii
import hashlib
import json
import re
import subprocess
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

# Result levels (Defect B)
RESULT_VERIFIED = "VERIFIED"
RESULT_PARTIAL = "PARTIAL"
RESULT_NOT_VERIFIED = "NOT VERIFIED"
RESULT_FAIL = "FAIL"
RESULT_NOT_APPLICABLE = "NOT APPLICABLE"

# Accumulated results.
failures = []
warnings = []
infos = []
result_level = RESULT_VERIFIED  # Start optimistic; downgraded as issues are found

# Explicit mandatory stage flags (R-15). A stage is True only when it has been
# affirmatively established. NOT_APPLICABLE means the stage does not apply to
# this package (e.g. ZIP for D2). None means the stage has NOT been performed.
STAGE = {
    "target_commit": None,
    "parent": None,
    "main_ancestry": None,
    "recursive_tree": None,
    "blob_inventory": None,
    "tree_inventory": None,
    "raw_files": None,
    "git_blob_sha1": None,
    "zip_checks": None,
    "manifest_sidecar": None,
}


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
    priority = {RESULT_FAIL: 0, RESULT_NOT_VERIFIED: 1, RESULT_PARTIAL: 2,
                RESULT_VERIFIED: 3}
    if priority.get(level, 99) < priority.get(result_level, 99):
        result_level = level


def set_stage(name, value):
    """Record an explicit stage outcome (True / False / NOT_APPLICABLE / None)."""
    STAGE[name] = value


def stage_ok(name):
    v = STAGE.get(name)
    return v is True


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def crc32_bytes(data: bytes) -> str:
    import zlib
    return format(zlib.crc32(data) & 0xFFFFFFFF, "08x")


def git_blob_sha1(data: bytes) -> str:
    """Independent git blob SHA-1: SHA-1(b"blob " + len + NUL + data)."""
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
    req = urllib.request.Request(url, headers=_request_headers())
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers=_request_headers())
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read()


_GH_TOKEN = None


def _gh_bearer_token() -> str | None:
    """Return the already-configured GitHub token (via `gh auth token`) or None.

    Uses only locally configured authentication; never requests or stores
    credentials. The token is resolved once per process and cached in memory.
    It is never logged or written to disk.
    """
    global _GH_TOKEN
    if _GH_TOKEN is not None:
        return _GH_TOKEN
    try:
        r = subprocess.run(["gh", "auth", "token"], capture_output=True,
                           text=True, timeout=20)
        if r.returncode == 0 and r.stdout.strip():
            _GH_TOKEN = r.stdout.strip()
            return _GH_TOKEN
    except Exception:  # gh unavailable or not authenticated: fall back
        pass
    _GH_TOKEN = ""  # cache negative result
    return None


def _request_headers() -> dict:
    headers = {"User-Agent": "HYBRID-ImmutableFetchBack-V5/1.0"}
    token = _gh_bearer_token()
    if token:
        headers["Authorization"] = "Bearer " + token
    return headers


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
    Defect E + R-12 + R-16: Fetch a Git blob object by exact SHA via the Git Data API.

    Verifies:
      1. response["sha"] == expected_blob_sha (if expected_sha provided)
      2. encoding is base64
      3. base64 decodes correctly (reject malformed base64)
         GitHub may line-wrap base64 content; only permitted ASCII whitespace
         (CR, LF, space, tab) is removed before strict validate=True decoding.
      4. decoded size matches API size field (require size field)
      5. Independent git blob SHA-1 computation matches expected SHA
      6. SHA-256 of content computed separately

    Returns dict with: data, sha256, size, git_sha_computed, encoding, api_sha, ok
    `ok` is True only when every applicable check passed. A failed decode never
    yields an apparently valid result: ok is False and data is empty.
    """
    data = fetch_json(git_data_api(owner_repo, f"git/blobs/{blob_sha}"))
    api_sha = str(data.get("sha", ""))
    encoding = data.get("encoding", "")
    content = data.get("content", "")
    size_field = data.get("size")

    ok = True

    # 1. Verify response SHA matches expected
    if expected_sha is not None and api_sha.lower() != expected_sha.lower():
        ok = False
        fail(f"Git Data API blob SHA mismatch: expected {expected_sha}, got {api_sha}")
        set_result(RESULT_FAIL)

    # 2. Verify encoding
    if encoding != "base64":
        ok = False
        fail(f"Git Data API blob encoding is {encoding!r}, expected 'base64'")
        set_result(RESULT_FAIL)

    # 3. Decode base64 (reject malformed base64; accept only whitespace-wrapped
    #    valid base64). Strip only permitted ASCII whitespace before decoding,
    #    then apply strict validation to every remaining character/padding.
    decoded = b""
    decode_ok = False
    if encoding == "base64" and content is not None:
        cleaned = "".join(ch for ch in content if ch not in "\r\n \t")
        try:
            decoded = base64.b64decode(cleaned, validate=True)
            decode_ok = True
        except (binascii.Error, ValueError) as e:
            ok = False
            fail(f"Git Data API blob base64 decode failed: {e}")
            set_result(RESULT_FAIL)
    else:
        ok = False
        fail("Git Data API blob content missing or encoding not base64")
        set_result(RESULT_FAIL)

    # 4. Require size field; verify decoded size
    size = len(decoded)
    if size_field is None:
        ok = False
        fail(f"Git Data API blob response missing 'size' field")
        set_result(RESULT_FAIL)
    elif decode_ok and len(decoded) != size_field:
        ok = False
        fail(f"Git Data API blob size mismatch: API says {size_field}, decoded {len(decoded)}")
        set_result(RESULT_FAIL)

    # 5. Independent git blob SHA-1 computation
    git_sha_computed = git_blob_sha1(decoded) if decode_ok else ""
    if expected_sha is not None and decode_ok and git_sha_computed != expected_sha.lower():
        ok = False
        fail(f"Independent git blob SHA-1 mismatch: computed {git_sha_computed}, expected {expected_sha}")
        set_result(RESULT_FAIL)

    # 6. SHA-256 of content (computed separately)
    sha256 = sha256_bytes(decoded) if decode_ok else ""

    return {
        "data": decoded,
        "sha256": sha256,
        "size": size,
        "git_sha_computed": git_sha_computed,
        "encoding": encoding,
        "api_sha": api_sha,
        "ok": ok,
    }


def main_ancestry_contains(owner_repo: str, main_sha: str, target_commit: str,
                           limit: int = 400) -> bool:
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
# Defect A + R-14: Tree entry handling — blobs and trees separated, strict types
# ---------------------------------------------------------------------------

VALID_ENTRY_TYPES = ("blob", "tree", "commit")


def build_package_inventory(tree_data: dict, package_dir: str) -> dict:
    """
    Filter recursive tree entries to those under package_dir.

    R-14: Reject unexpected entry types under the package directory.
    Reject missing path, missing SHA, invalid SHA format, duplicate path.
    Treat Git submodule `commit` type explicitly (never silently ignored).
    Reject malformed recursive tree response structure.

    Returns dict with:
      - blobs: {path: {sha, size, type}}
      - trees: {path: {sha, type}}
      - commits: {path: {sha, type}}   (submodules, tracked explicitly)
      - unknown: {path: {type, sha}}   (rejected entry types)
      - duplicates: [path, ...]
      - truncated: bool
      - total_entries: int
      - malformed: list[str]   (entries missing path/sha/type or invalid SHA)
    """
    if not isinstance(tree_data, dict):
        raise ValueError("Recursive tree response is not an object")
    if "tree" not in tree_data:
        raise ValueError("Recursive tree response missing 'tree' field")
    if not isinstance(tree_data.get("tree"), list):
        raise ValueError("Recursive tree response 'tree' is not a list")

    prefix = package_dir.rstrip("/") + "/"
    blobs = {}
    trees = {}
    commits = {}
    unknown = {}
    duplicates = []
    malformed = []
    seen_paths = set()
    truncated = tree_data.get("truncated")
    total_entries = len(tree_data.get("tree", []))

    for entry in tree_data.get("tree", []):
        if not isinstance(entry, dict):
            malformed.append("tree entry is not an object")
            continue
        path = entry.get("path")
        entry_type = entry.get("type")
        sha = entry.get("sha")

        # Reject missing path
        if path is None or path == "":
            malformed.append(f"tree entry missing path (type={entry_type}, sha={sha})")
            continue
        if not path.startswith(prefix):
            continue
        # Reject missing SHA
        if sha is None or sha == "":
            malformed.append(f"tree entry {path} missing SHA")
            continue
        # Reject invalid SHA format
        if not SHA_HEX_RE.match(sha):
            malformed.append(f"tree entry {path} has invalid SHA format: {sha!r}")
            continue
        # Reject missing type
        if entry_type is None:
            malformed.append(f"tree entry {path} missing type")
            continue

        # Duplicate path detection
        if path in seen_paths:
            duplicates.append(path)
            continue
        seen_paths.add(path)

        if entry_type == "blob":
            blobs[path] = {"sha": sha, "size": entry.get("size"), "type": "blob"}
        elif entry_type == "tree":
            # Defect A: tree entries do NOT require size (Git API omits it)
            trees[path] = {"sha": sha, "type": "tree"}
        elif entry_type == "commit":
            # R-14: Git submodule commit type tracked explicitly, not ignored
            commits[path] = {"sha": sha, "type": "commit"}
        else:
            # R-14: unexpected entry type rejected
            unknown[path] = {"type": entry_type, "sha": sha}

    return {
        "blobs": blobs,
        "trees": trees,
        "commits": commits,
        "unknown": unknown,
        "duplicates": duplicates,
        "malformed": malformed,
        "truncated": truncated,
        "total_entries": total_entries,
    }


def validate_tree_entries(package_inventory: dict) -> None:
    """Validate structure of all tree entries (blobs and trees separately)."""
    # Blobs: require sha, size, path, type=blob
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

    # R-14: commit entries tracked explicitly
    for path, entry in package_inventory["commits"].items():
        info_msg(f"Git submodule commit entry tracked: {path} ({entry.get('sha')})")

    # R-14: unknown entry types rejected
    for path, entry in package_inventory["unknown"].items():
        fail(f"Unexpected tree entry type {entry.get('type')!r} under package path {path}")
        set_result(RESULT_FAIL)

    # R-14: duplicate paths rejected
    for path in package_inventory["duplicates"]:
        fail(f"Duplicate tree entry path under package directory: {path}")
        set_result(RESULT_FAIL)

    # R-14: malformed entries rejected
    for msg in package_inventory["malformed"]:
        fail(f"Malformed tree entry: {msg}")
        set_result(RESULT_FAIL)


# ---------------------------------------------------------------------------
# R-09: Inventory comparison (blobs + trees)
# ---------------------------------------------------------------------------

def _normalize_trees(trees):
    """Normalize expected trees (list or dict) into {path: {sha, type}}."""
    result = {}
    if trees is None:
        return result
    if isinstance(trees, dict):
        # Already path-keyed
        for path, entry in trees.items():
            if isinstance(entry, dict):
                result[path] = {"sha": entry.get("sha"), "type": entry.get("type", "tree")}
            else:
                result[path] = {"sha": None, "type": str(entry)}
    elif isinstance(trees, list):
        for entry in trees:
            if isinstance(entry, dict):
                path = entry.get("path")
                if path:
                    result[path] = {"sha": entry.get("sha"), "type": entry.get("type", "tree")}
    return result


def compare_inventories(expected_files, expected_trees, actual_blobs, actual_trees):
    """
    R-09: Compare expected inventory against actual package inventory.

    expected_files: {path: {size_bytes, sha256, git_blob_sha}}
    expected_trees: {path: {sha, type}}  (list or dict accepted)
    actual_blobs:   {path: {sha, size, type}}
    actual_trees:   {path: {sha, type}}

    Returns (match: bool, failures: list[str]).

    Checks:
      - Validate expected tree inventory structure
      - Exact expected vs actual tree path sets (reject missing + unexpected)
      - Reject incorrect tree SHA
      - Reject invalid tree type
      - Blob path sets exact (missing + unexpected + size + blob SHA)
      - Tree comparison folded into the returned match
    """
    failures = []
    exp_paths = set(expected_files.keys()) if isinstance(expected_files, dict) else set()
    exp_trees = _normalize_trees(expected_trees)
    exp_tree_paths = set(exp_trees.keys())
    actual_blob_paths = set(actual_blobs.keys())
    actual_tree_paths = set(actual_trees.keys())

    # ---- Tree path sets (R-09 #2-#4) ----
    missing_trees = exp_tree_paths - actual_tree_paths
    extra_trees = actual_tree_paths - exp_tree_paths
    if missing_trees:
        failures.append(f"Missing tree paths ({len(missing_trees)}): {sorted(missing_trees)[:10]}")
    if extra_trees:
        failures.append(f"Extra unexpected tree paths ({len(extra_trees)}): {sorted(extra_trees)[:10]}")

    # ---- Tree SHA + type (R-09 #5-#6) ----
    for path in exp_tree_paths & actual_tree_paths:
        exp = exp_trees[path]
        act = actual_trees[path]
        exp_sha = exp.get("sha")
        act_sha = act.get("sha")
        exp_type = exp.get("type", "tree")
        act_type = act.get("type")
        if exp_sha is not None and act_sha != exp_sha:
            failures.append(f"Tree SHA mismatch {path}: expected {exp_sha}, got {act_sha}")
        if exp_type is not None and act_type != exp_type:
            failures.append(f"Tree type mismatch {path}: expected {exp_type}, got {act_type}")
        if exp_sha is None:
            failures.append(f"Tree entry {path} expected SHA is missing")
        if act_type != "tree":
            failures.append(f"Tree entry {path} has invalid type: {act_type}")

    # ---- Blob path sets ----
    missing = exp_paths - actual_blob_paths
    extra = actual_blob_paths - exp_paths
    if missing:
        failures.append(f"Missing files ({len(missing)}): {sorted(missing)[:10]}")
    if extra:
        failures.append(f"Extra unexpected files ({len(extra)}): {sorted(extra)[:10]}")

    # ---- Blob size + SHA ----
    modified = []
    for path in exp_paths & actual_blob_paths:
        exp = expected_files[path]
        act = actual_blobs[path]
        if exp.get("size_bytes") is not None and act.get("size") != exp.get("size_bytes"):
            modified.append((path, "size", exp.get("size_bytes"), act.get("size")))
        if exp.get("git_blob_sha") is not None and act.get("sha") != exp.get("git_blob_sha"):
            modified.append((path, "blob_sha", exp.get("git_blob_sha"), act.get("sha")))
    if modified:
        failures.append(f"Modified files ({len(modified)}): {modified[:10]}")

    # R-09: match is True only when NO comparison failures were recorded
    # (this includes tree path sets, tree SHAs, tree types, blob paths,
    # blob sizes and blob SHAs).
    match = len(failures) == 0
    return match, failures


# ---------------------------------------------------------------------------
# R-10: Reusable production ZIP verification function
# ---------------------------------------------------------------------------

class ZipVerifyResult:
    def __init__(self):
        self.ok = True
        self.failures = []
        self.details = {}

    def add(self, msg):
        self.ok = False
        self.failures.append(msg)


def verify_zip_payload(zip_bytes, expected_total=EXPECTED_TOTAL,
                       expected_payload=EXPECTED_PAYLOAD,
                       expected_manifests=EXPECTED_MANIFESTS,
                       sha256_manifest=None, zip_manifest=None):
    """
    R-10: Production ZIP central-directory verification.

    Reusable function invoked by the ZIP negative/positive tests.
    Verifies entry counts, path hygiene, testzip, manifest path-set equality,
    manifest-vs-payload equality, and (when manifests are supplied) every
    payload entry against both manifests.

    Returns ZipVerifyResult with .ok (bool) and .failures (list).
    """
    res = ZipVerifyResult()
    try:
        with zipfile.ZipFile(BytesIO(zip_bytes), "r") as zf:
            zip_infos = zf.infolist()
            total_entries = len(zip_infos)
            manifests = [i for i in zip_infos
                         if i.filename in ("SHA256_MANIFEST.json", "ZIP_MANIFEST.json")]
            payload_entries = [i for i in zip_infos
                               if i.filename not in ("SHA256_MANIFEST.json", "ZIP_MANIFEST.json")]

            res.details["total_entries"] = total_entries
            res.details["payload_entries"] = len(payload_entries)
            res.details["manifest_entries"] = len(manifests)

            # Exact entry counts
            if total_entries != expected_total:
                res.add(f"ZIP total entries {total_entries} != expected {expected_total}")
            if len(payload_entries) != expected_payload:
                res.add(f"ZIP payload entries {len(payload_entries)} != expected {expected_payload}")
            if len(manifests) != expected_manifests:
                res.add(f"ZIP manifest entries {len(manifests)} != expected {expected_manifests}")

            # Path hygiene
            backslash = [i.filename for i in zip_infos if "\\" in i.filename]
            if backslash:
                res.add(f"Backslash paths found: {backslash[:5]}")
            names = [i.filename for i in zip_infos]
            if len(names) != len(set(names)):
                res.add("Duplicate paths in ZIP")
            traversal = [i.filename for i in zip_infos if ".." in i.filename.split("/")]
            if traversal:
                res.add(f"Path traversal components: {traversal[:5]}")
            absolute = [i.filename for i in zip_infos if i.filename.startswith("/")]
            if absolute:
                res.add(f"Absolute paths found: {absolute[:5]}")
            drive_unc = [i.filename for i in zip_infos if re.match(r"^[a-zA-Z]:|^\\\\", i.filename)]
            if drive_unc:
                res.add(f"Drive/UNC paths found: {drive_unc[:5]}")

            bad = zf.testzip()
            if bad is not None:
                res.add(f"testzip bad CRC: {bad}")

            # Manifest handling
            sm_paths = set()
            zm_by_path = {}
            zm_paths = set()
            if sha256_manifest is not None:
                sm_paths = set(sha256_manifest.get("files", {}).keys())
            if zip_manifest is not None:
                zm_entries = zip_manifest.get("entries", [])
                zm_by_path = {e.get("Path"): e for e in zm_entries}
                zm_paths = set(zm_by_path.keys())

            if sha256_manifest is not None and zip_manifest is not None:
                if sm_paths != zm_paths:
                    res.add("SHA256 manifest path set != ZIP manifest path set")
                else:
                    res.details["manifest_path_count"] = len(sm_paths)

                payload_paths = set(i.filename for i in payload_entries)
                if sm_paths != payload_paths:
                    res.add(f"Manifest path set != actual payload paths: "
                            f"manifest has {len(sm_paths)}, payload has {len(payload_paths)}")
                sm_extra = sm_paths - payload_paths
                zm_extra = zm_paths - payload_paths
                if sm_extra:
                    res.add(f"Extra paths in SHA256 manifest: {sorted(sm_extra)[:5]}")
                if zm_extra:
                    res.add(f"Extra paths in ZIP manifest: {sorted(zm_extra)[:5]}")

                # Every payload entry verified against both manifests
                entry_errors = 0
                for info in payload_entries:
                    data = zf.read(info.filename)
                    sha = sha256_bytes(data)
                    size = len(data)
                    crc = crc32_bytes(data)
                    central = format(info.CRC & 0xFFFFFFFF, "08x")

                    m = zm_by_path.get(info.filename)
                    if not m:
                        res.add(f"Entry {info.filename} not in ZIP_MANIFEST.json")
                        entry_errors += 1
                        continue
                    if m.get("Sha256") != sha:
                        res.add(f"SHA-256 mismatch {info.filename}: manifest {m.get('Sha256')} != actual {sha}")
                        entry_errors += 1
                    if m.get("Size") != size:
                        res.add(f"Size mismatch {info.filename}: manifest {m.get('Size')} != actual {size}")
                        entry_errors += 1
                    if m.get("Crc32") != crc:
                        res.add(f"CRC32 mismatch {info.filename}: manifest {m.get('Crc32')} != actual {crc}")
                        entry_errors += 1
                    if m.get("Crc32") != central:
                        res.add(f"CRC32 manifest != central {info.filename}: {m.get('Crc32')} != {central}")
                        entry_errors += 1

                    sm_entry = sha256_manifest.get("files", {}).get(info.filename)
                    if not sm_entry:
                        res.add(f"Entry {info.filename} missing from SHA256_MANIFEST.json")
                        entry_errors += 1
                    else:
                        if sm_entry.get("sha256") != sha:
                            res.add(f"SHA-256 mismatch {info.filename} vs SHA256_MANIFEST.json")
                            entry_errors += 1
                        # R-17: size_bytes is optional in the legacy SHA256 manifest
                        # schema (absent by design). Treat absence as NOT PROVIDED /
                        # N/A, not as a mismatch. Compare only when present.
                        sm_size_bytes = sm_entry.get("size_bytes")
                        if sm_size_bytes is not None and sm_size_bytes != size:
                            res.add(f"Size mismatch {info.filename} vs SHA256_MANIFEST.json")
                            entry_errors += 1

                if entry_errors == 0:
                    res.details["entries_verified"] = len(payload_entries)

    except Exception as e:  # noqa: BLE001
        res.add(f"ZIP central-directory verification error: {e}")

    return res


# ---------------------------------------------------------------------------
# R-12 + R-13: Per-file raw fetch-back with independent Git blob SHA-1
# ---------------------------------------------------------------------------

class RawFileResult:
    def __init__(self, path):
        self.path = path
        self.ok = True
        self.failures = []
        self.data = None
        self.sha256 = None
        self.size = None
        self.git_sha_computed = None


def verify_raw_file(owner_repo, target_commit, rel_path, expected_entry):
    """
    R-12 / R-13: Download bytes from raw URL pinned to target commit;
    compute SHA-256, size, and Git blob SHA-1; compare all three to the
    expected inventory entry (sha256, size_bytes, git_blob_sha).
    Fail on any mismatch. Manifest and sidecar are NOT skipped.
    """
    res = RawFileResult(rel_path)
    exp_sha = expected_entry.get("sha256") if isinstance(expected_entry, dict) else None
    exp_size = expected_entry.get("size_bytes") if isinstance(expected_entry, dict) else None
    exp_git_sha = expected_entry.get("git_blob_sha") if isinstance(expected_entry, dict) else None

    file_url = raw_url(owner_repo, target_commit, rel_path)
    info_msg(f"Raw fetch: {rel_path}")
    try:
        data = fetch_bytes(file_url)
        res.data = data
        res.size = len(data)
        res.sha256 = sha256_bytes(data)
        res.git_sha_computed = git_blob_sha1(data)

        info_msg(f"  size={res.size} sha256={res.sha256} git_blob_sha1={res.git_sha_computed}")

        # Compare SHA-256
        if exp_sha is not None and res.sha256 != exp_sha:
            res.failures.append(f"SHA-256 mismatch {rel_path}: expected {exp_sha}, got {res.sha256}")
            res.ok = False
        # Compare size
        if exp_size is not None and res.size != exp_size:
            res.failures.append(f"Size mismatch {rel_path}: expected {exp_size}, got {res.size}")
            res.ok = False
        # Compare Git blob SHA-1 (independent computation, R-12)
        if exp_git_sha is not None and res.git_sha_computed != exp_git_sha.lower():
            res.failures.append(f"Git blob SHA-1 mismatch {rel_path}: expected {exp_git_sha}, got {res.git_sha_computed}")
            res.ok = False
    except Exception as e:  # noqa: BLE001
        res.failures.append(f"Could not download {rel_path} at commit {target_commit}: {e}")
        res.ok = False

    return res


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
    print("\nExplicit stage flags (R-15):")
    for name in ["target_commit", "parent", "main_ancestry", "recursive_tree",
                 "blob_inventory", "tree_inventory", "raw_files", "git_blob_sha1",
                 "zip_checks", "manifest_sidecar"]:
        print(f"  {name}: {STAGE.get(name)}")
    print("=" * 70)
    return result_level == RESULT_VERIFIED


# ---------------------------------------------------------------------------
# Main verification (R-15 explicit final condition)
# ---------------------------------------------------------------------------

def run_verification(args, allow_partial: bool = False):
    """Run the full immutable-commit verification. Returns (ok: bool)."""
    global failures, warnings, infos, result_level, STAGE
    failures = []
    warnings = []
    infos = []
    result_level = RESULT_VERIFIED
    STAGE = {k: None for k in STAGE}

    enforce_zip_count = getattr(args, "enforce_zip_count", True)

    target_commit = validate_full_sha(args.target_commit, "--target-commit")
    if args.expected_parent is not None:
        validate_full_sha(args.expected_parent, "--expected-parent")

    owner_repo = args.repo
    package_dir = args.package_dir

    print("=" * 70)
    print("HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 IMMUTABLE COMMIT FETCH-BACK V5")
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
    tree_sha = None
    parents = []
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
            set_stage("target_commit", False)
            _summary()
            return False
        set_stage("target_commit", True)
        pass_msg(f"Target commit resolved exactly: {actual_sha}")
        if args.expected_parent is not None:
            expected = args.expected_parent.lower()
            actual_parent = parents[0] if parents else None
            if actual_parent == expected:
                set_stage("parent", True)
                pass_msg(f"Parent matches --expected-parent: {actual_parent}")
            else:
                set_stage("parent", False)
                fail(f"Parent mismatch: expected {expected}, got {actual_parent}")
                set_result(RESULT_FAIL)
                _summary()
                return False
        elif parents:
            info_msg(f"(no --expected-parent; target commit parent is {parents[0]})")
            set_stage("parent", RESULT_NOT_APPLICABLE)
        else:
            warn_msg("Target commit has no parents (root commit)")
            set_stage("parent", None)
    except Exception as e:
        fail(f"Could not fetch target commit {target_commit} from GitHub API: {e}")
        set_result(RESULT_NOT_VERIFIED)
        set_stage("target_commit", False)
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
                set_stage("main_ancestry", True)
            elif main_ancestry_contains(owner_repo, main_sha, target_commit):
                set_stage("main_ancestry", True)
                pass_msg(f"Current main ({main_sha}) descends from target commit {target_commit}")
            else:
                set_stage("main_ancestry", False)
                fail(f"Current main ({main_sha}) does NOT descend from target commit {target_commit}")
                set_result(RESULT_FAIL)
                _summary()
                return False
        except Exception as e:
            fail(f"Could not verify main descends from target commit: {e}")
            set_result(RESULT_NOT_VERIFIED)
            set_stage("main_ancestry", False)
            _summary()
            return False
    else:
        set_stage("main_ancestry", RESULT_NOT_APPLICABLE)

    # ------------------------------------------------------------------
    # 3. Load and validate expected inventory (Defect B & C)
    # ------------------------------------------------------------------
    print(f"\n=== 3. Expected Inventory ===")
    expected_inventory = None
    inventory_valid = False
    has_expected_trees = False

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
        exp_trees = expected_inventory.get("trees")
        if exp_trees is not None:
            has_expected_trees = True
            info_msg(f"Expected trees in inventory: {len(_normalize_trees(exp_trees))}")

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
        if allow_partial:
            warn_msg("No --expected-inventory provided; running in PARTIAL diagnostic mode")
            set_result(RESULT_PARTIAL)
        else:
            warn_msg("No --expected-inventory provided; full verification requires expected inventory")
            set_result(RESULT_NOT_VERIFIED)

    # ------------------------------------------------------------------
    # 4. Recursive package inventory (Defect A + R-14)
    # ------------------------------------------------------------------
    print(f"\n=== 4. Recursive Package Inventory at {target_commit} ===")
    package_inventory = {"blobs": {}, "trees": {}, "commits": {}, "unknown": {},
                         "duplicates": [], "malformed": [],
                         "truncated": None, "total_entries": 0}
    tree_fetch_ok = False
    try:
        tree_data = fetch_recursive_tree(owner_repo, tree_sha)
        package_inventory["total_entries"] = len(tree_data.get("tree", []))
        package_inventory["truncated"] = tree_data.get("truncated")
        info_msg(f"Recursive tree entries (whole repo): {package_inventory['total_entries']}")
        info_msg(f"Tree 'truncated' field: {package_inventory['truncated']}")

        if package_inventory["truncated"] is None:
            fail("Recursive tree response is missing 'truncated' field; inventory cannot be considered complete")
            set_result(RESULT_NOT_VERIFIED)
            set_stage("recursive_tree", False)
        elif package_inventory["truncated"] is True:
            fail("Recursive tree is truncated (truncated == true); inventory is incomplete")
            set_result(RESULT_FAIL)
            set_stage("recursive_tree", False)
        else:
            pass_msg("Recursive tree is complete (truncated == false)")
            set_stage("recursive_tree", True)
            tree_fetch_ok = True

        package_inventory = build_package_inventory(tree_data, package_dir)
        info_msg(f"Package-directory entries under '{package_dir}/': "
                 f"{len(package_inventory['blobs'])} blobs + "
                 f"{len(package_inventory['trees'])} trees + "
                 f"{len(package_inventory['commits'])} commits + "
                 f"{len(package_inventory['unknown'])} unknown")
        info_msg(f"Blob entries under package dir: {len(package_inventory['blobs'])}")
        info_msg(f"Tree (subdirectory) entries under package dir: {len(package_inventory['trees'])}")

        validate_tree_entries(package_inventory)

    except Exception as e:
        fail(f"Could not build recursive package inventory: {e}")
        set_result(RESULT_NOT_VERIFIED)
        set_stage("recursive_tree", False)
        tree_fetch_ok = False

    # ------------------------------------------------------------------
    # 5. Compare inventory against expected (Defect B & C + R-09)
    # ------------------------------------------------------------------
    print(f"\n=== 5. Inventory Comparison Against Expected ===")
    inventory_match = False
    tree_comparison_performed = False
    if expected_inventory and inventory_valid:
        exp_files = expected_inventory.get("files", {})
        exp_trees_raw = expected_inventory.get("trees")
        exp_trees = _normalize_trees(exp_trees_raw) if exp_trees_raw is not None else {}
        tree_comparison_performed = exp_trees_raw is not None

        match, cmp_failures = compare_inventories(
            exp_files, exp_trees,
            package_inventory["blobs"], package_inventory["trees"])
        for cf in cmp_failures:
            fail(cf)
            set_result(RESULT_FAIL)

        exp_tree_paths = set(exp_trees.keys())
        actual_tree_paths = set(package_inventory["trees"].keys())
        if exp_tree_paths == actual_tree_paths and not any("tree" in f and ("mismatch" in f or "Missing tree" in f or "Extra unexpected tree" in f) for f in failures):
            pass_msg("Complete tree inventory matches expected (paths, SHAs, types)")
        if match:
            set_stage("blob_inventory", True)
            if tree_comparison_performed:
                set_stage("tree_inventory", True)
            inventory_match = True
            pass_msg("Complete blob + tree inventory matches expected (paths, sizes, blob SHAs, tree paths, tree SHAs, tree types)")
        else:
            set_stage("blob_inventory", False)
            if tree_comparison_performed:
                set_stage("tree_inventory", False)
    else:
        warn_msg("Skipping inventory comparison (no valid expected inventory)")

    # R-09 #8: Do not allow VERIFIED if tree comparison was skipped when trees expected.
    tree_comparison_required = has_expected_trees
    if tree_comparison_required and not tree_comparison_performed:
        set_stage("tree_inventory", False)
        fail("Expected tree inventory present but tree comparison was not performed")
        set_result(RESULT_FAIL)

    # ------------------------------------------------------------------
    # 6. Git blob verification (ZIP via Git Data API) (Defect E)
    # ------------------------------------------------------------------
    print(f"\n=== 6. Git Blob Verification (ZIP and sidecar via Git Data API) ===")
    pkg_prefix = package_dir.rstrip("/") + "/"
    zip_key = None
    sidecar_key = None
    zip_candidates = []
    sidecar_candidates = []
    for path in package_inventory["blobs"]:
        if path.endswith(".zip"):
            zip_candidates.append(path)
        if path.endswith(".zip.sha256"):
            sidecar_candidates.append(path)
    # Prefer the primary evidence ZIP at the package root (direct child of
    # package_dir). Source/reference zips nested under subdirectories are still
    # size/SHA/git-blob verified in step 7 (per-file raw fetch-back), but the
    # 437/435/2 central-directory check applies to the primary evidence ZIP.
    def _is_root_zip(p):
        rel = p[len(pkg_prefix):] if p.startswith(pkg_prefix) else p
        return not ("/" in rel)
    for p in zip_candidates:
        if _is_root_zip(p):
            zip_key = p
            break
    if zip_key is None and zip_candidates:
        zip_key = zip_candidates[0]
    for p in sidecar_candidates:
        if _is_root_zip(p):
            sidecar_key = p
            break
    if sidecar_key is None and sidecar_candidates:
        sidecar_key = sidecar_candidates[0]

    zip_blob_verified = False
    sidecar_blob_verified = False

    if zip_key:
        expected_zip_blob = None
        if expected_inventory:
            expected_zip_blob = expected_inventory.get("files", {}).get(zip_key, {}).get("git_blob_sha")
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

        try:
            api_result = fetch_blob_by_sha(owner_repo, actual_zip_blob, expected_sha=actual_zip_blob)
            # R-16: PASS is printed only when the blob fetch result is fully ok.
            # A failed decode/verification (ok False) never yields PASS.
            if api_result.get("ok"):
                pass_msg("ZIP Git Data API blob cross-check successful")
                if api_result["git_sha_computed"] == actual_zip_blob.lower():
                    pass_msg("ZIP independent git blob SHA-1 confirmed")
                else:
                    fail(f"ZIP independent git blob SHA-1 mismatch: {api_result['git_sha_computed']} != {actual_zip_blob}")
                    set_result(RESULT_FAIL)
            else:
                fail(f"ZIP Git Data API blob cross-check failed: blob={actual_zip_blob} "
                     f"ok={api_result.get('ok')} encoding={api_result.get('encoding')} "
                     f"api_sha={api_result.get('api_sha')} git_sha_computed={api_result.get('git_sha_computed')}")
                set_result(RESULT_NOT_VERIFIED)
        except Exception as e:
            fail(f"ZIP Git Data API blob cross-check failed: {e}")
            set_result(RESULT_NOT_VERIFIED)
    else:
        warn_msg("No ZIP file found in package inventory")
        set_stage("zip_checks", RESULT_NOT_APPLICABLE)

    if sidecar_key:
        expected_sidecar_blob = None
        if expected_inventory:
            expected_sidecar_blob = expected_inventory.get("files", {}).get(sidecar_key, {}).get("git_blob_sha")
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
    # 7 + 9 (merged). Per-file raw fetch-back for ALL expected files (R-12 + R-13)
    #      Includes manifest and sidecar — NOT skipped.
    # ------------------------------------------------------------------
    print(f"\n=== 7. Per-File Raw Fetch-Back (SHA-256, size, Git blob SHA-1) ===")
    raw_files_verified = True
    git_blob_sha1_verified = True
    verified_count = 0
    sha_errors = []

    if expected_inventory and inventory_valid:
        for rel_path, exp_entry in expected_inventory.get("files", {}).items():
            if not isinstance(exp_entry, dict):
                continue
            exp_sha = exp_entry.get("sha256")
            if exp_sha is None:
                continue  # no SHA-256 to verify against
            r = verify_raw_file(owner_repo, target_commit, rel_path, exp_entry)
            if not r.ok:
                raw_files_verified = False
                sha_errors.extend(r.failures)
            else:
                verified_count += 1
            # Independent Git blob SHA-1 computed for every downloaded raw file (R-12)
            if r.git_sha_computed is None:
                git_blob_sha1_verified = False
            if r.failures:
                git_blob_sha1_verified = False

        set_stage("raw_files", raw_files_verified)
        set_stage("git_blob_sha1", git_blob_sha1_verified)

        if sha_errors:
            for path, msg in sha_errors[:10]:
                fail(f"Per-file verification error {path}: {msg}")
            set_result(RESULT_FAIL)
        else:
            pass_msg(f"All {verified_count} manifest-listed files fetched and verified "
                     f"(SHA-256, size, Git blob SHA-1)")
    else:
        warn_msg("Skipping per-file raw fetch-back (no valid expected inventory)")
        set_stage("raw_files", False)
        set_stage("git_blob_sha1", False)

    # ------------------------------------------------------------------
    # 7b. Manifest + sidecar cross-checks (R-13)
    #      Generalized: any <manifest> + <manifest>.sha256 sidecar pair.
    # ------------------------------------------------------------------
    manifest_sidecar_ok = True
    if expected_inventory and inventory_valid:
        exp_files = expected_inventory.get("files", {})
        # Identify sidecar keys (paths ending in .sha256) whose companion
        # manifest (same path without the .sha256 suffix) is also present.
        sidecar_keys = [p for p in exp_files if p.endswith(".sha256")]
        # A manifest/sidecar pair: a <manifest>.json plus its <manifest>.json.sha256 sidecar.
        # Exclude ZIP sidecars (<something>.zip.sha256) whose companion is not JSON.
        cross_check_pairs = []
        for sidecar_key in sidecar_keys:
            manifest_key = sidecar_key[: -len(".sha256")]
            if manifest_key in exp_files and manifest_key.endswith(".json"):
                cross_check_pairs.append((manifest_key, sidecar_key))

        if cross_check_pairs:
            for manifest_key, sidecar_key in cross_check_pairs:
                info_msg(f"Manifest/sidecar pair: {manifest_key} + {sidecar_key}")
                # Re-download manifest bytes and sidecar bytes to verify relation
                try:
                    manifest_url = raw_url(owner_repo, target_commit, manifest_key)
                    sidecar_url = raw_url(owner_repo, target_commit, sidecar_key)
                    manifest_bytes = fetch_bytes(manifest_url)
                    sidecar_bytes = fetch_bytes(sidecar_url)
                    sidecar_text = sidecar_bytes.decode("ascii").strip()
                    sidecar_hash = sidecar_text.split()[0] if sidecar_text else ""
                    manifest_sha256 = sha256_bytes(manifest_bytes)
                    if sidecar_hash != manifest_sha256:
                        fail(f"Sidecar hash {sidecar_hash} != SHA-256 of manifest bytes {manifest_sha256} ({manifest_key})")
                        set_result(RESULT_FAIL)
                        manifest_sidecar_ok = False
                    else:
                        pass_msg(f"Sidecar matches SHA-256 of manifest bytes: {sidecar_hash} ({manifest_key})")

                    # Verify manifest contents match the other files (all expected
                    # files except this manifest and its sidecar).
                    try:
                        manifest_json = json.loads(manifest_bytes.decode("utf-8"))
                        manifest_files = manifest_json.get("files", {})
                        other_files = {
                            p: e for p, e in exp_files.items()
                            if p not in (manifest_key, sidecar_key)
                        }
                        manifest_other_paths = set(manifest_files.keys())
                        expected_other_paths = set(other_files.keys())
                        if manifest_other_paths != expected_other_paths:
                            fail(f"Manifest path set ({len(manifest_other_paths)}) != expected non-manifest file set ({len(expected_other_paths)}) ({manifest_key})")
                            set_result(RESULT_FAIL)
                            manifest_sidecar_ok = False
                        else:
                            pass_msg(f"Manifest contents match the other {len(expected_other_paths)} package files ({manifest_key})")
                            # Verify each manifest-listed file's sha256/size against expected inventory
                            m_errors = 0
                            for p, e in other_files.items():
                                me = manifest_files.get(p)
                                if not me:
                                    fail(f"File {p} missing from manifest contents ({manifest_key})")
                                    m_errors += 1
                                    continue
                                if me.get("sha256") != e.get("sha256"):
                                    fail(f"Manifest sha256 mismatch {p}: {me.get('sha256')} != {e.get('sha256')} ({manifest_key})")
                                    m_errors += 1
                                # R-17: size_bytes is optional in the legacy SHA256
                                # manifest schema (absent by design). Treat absence
                                # as NOT PROVIDED / N/A, not as a mismatch. Compare
                                # only when the field is present.
                                me_size_bytes = me.get("size_bytes")
                                if me_size_bytes is not None and me_size_bytes != e.get("size_bytes"):
                                    fail(f"Manifest size mismatch {p}: {me_size_bytes} != {e.get('size_bytes')} ({manifest_key})")
                                    m_errors += 1
                            if m_errors == 0:
                                pass_msg(f"Manifest sha256/size matches expected inventory for all non-manifest files ({manifest_key})")
                    except Exception as e:
                        fail(f"Could not parse/verify manifest contents ({manifest_key}): {e}")
                        set_result(RESULT_NOT_VERIFIED)
                        manifest_sidecar_ok = False
                except Exception as e:
                    fail(f"Could not fetch manifest/sidecar bytes for cross-check ({manifest_key}): {e}")
                    set_result(RESULT_NOT_VERIFIED)
                    manifest_sidecar_ok = False
        else:
            warn_msg("No manifest + .sha256 sidecar pair present in expected inventory; cross-check skipped")
            manifest_sidecar_ok = RESULT_NOT_APPLICABLE
    else:
        manifest_sidecar_ok = RESULT_NOT_APPLICABLE

    set_stage("manifest_sidecar", manifest_sidecar_ok)

    # ------------------------------------------------------------------
    # 8. ZIP central directory + internal manifests (Defect F + R-10)
    # ------------------------------------------------------------------
    print(f"\n=== 8. ZIP Central Directory Verification (uncompressed payload) ===")
    zip_payload_verified = False
    zip_data = None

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

                    zip_res = verify_zip_payload(
                        zip_data,
                        expected_total=EXPECTED_TOTAL if enforce_zip_count else total_entries,
                        expected_payload=EXPECTED_PAYLOAD if enforce_zip_count else len(payload_entries),
                        expected_manifests=EXPECTED_MANIFESTS if enforce_zip_count else len(manifests),
                    )
                    for zf_ in zip_res.failures:
                        fail(zf_)
                        set_result(RESULT_FAIL)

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

                    # Re-run verify_zip_payload with the fetched internal manifests (R-10 production path)
                    zip_res2 = verify_zip_payload(
                        zip_data,
                        expected_total=EXPECTED_TOTAL if enforce_zip_count else total_entries,
                        expected_payload=EXPECTED_PAYLOAD if enforce_zip_count else len(payload_entries),
                        expected_manifests=EXPECTED_MANIFESTS if enforce_zip_count else len(manifests),
                        sha256_manifest=sha256_manifest,
                        zip_manifest=zip_manifest,
                    )
                    for zf_ in zip_res2.failures:
                        fail(zf_)
                        set_result(RESULT_FAIL)

                    if zip_res.ok and zip_res2.ok and not zip_res.failures and not zip_res2.failures:
                        pass_msg(f"All {len(payload_entries)} ZIP entries verified (SHA-256, size, CRC32 vs both manifests + central directory)")
                        zip_payload_verified = True
                    else:
                        fail("ZIP payload verification reported errors")
                        set_result(RESULT_FAIL)

            except Exception as e:
                fail(f"ZIP central-directory verification error: {e}")
                set_result(RESULT_NOT_VERIFIED)
    else:
        # D2 has no ZIP: NOT APPLICABLE (R-15), do not require a fictitious ZIP
        warn_msg("No ZIP file found in package inventory (D2-style package); ZIP checks NOT APPLICABLE")
        set_stage("zip_checks", RESULT_NOT_APPLICABLE)
        zip_payload_verified = False  # not required

    set_stage("zip_checks", zip_payload_verified if zip_key else RESULT_NOT_APPLICABLE)

    # ------------------------------------------------------------------
    # 10. Final result determination (R-15 explicit final condition)
    # ------------------------------------------------------------------
    print(f"\n=== 10. Result Determination (explicit stage completion) ===")

    has_failures = len(failures) > 0
    has_inventory = expected_inventory is not None and inventory_valid

    # Gather applicable mandatory stages. NOT_APPLICABLE stages are excluded.
    applicable_stages = {
        "target_commit": STAGE.get("target_commit"),
        "parent": STAGE.get("parent"),
        "main_ancestry": STAGE.get("main_ancestry"),
        "recursive_tree": STAGE.get("recursive_tree"),
        "blob_inventory": STAGE.get("blob_inventory"),
        "tree_inventory": STAGE.get("tree_inventory") if has_expected_trees else RESULT_NOT_APPLICABLE,
        "raw_files": STAGE.get("raw_files"),
        "git_blob_sha1": STAGE.get("git_blob_sha1"),
        "zip_checks": STAGE.get("zip_checks"),
        "manifest_sidecar": STAGE.get("manifest_sidecar"),
    }

    unverified_mandatory = []
    all_applicable_true = True
    if has_inventory:
        # R-15: only when a full VERIFIED is attainable (valid inventory present)
        # do we require every applicable mandatory stage to be True.
        for name, val in applicable_stages.items():
            if val is None:
                unverified_mandatory.append(name)
                all_applicable_true = False
            elif val is False:
                unverified_mandatory.append(name)
                all_applicable_true = False
        # NOT_APPLICABLE is acceptable; True is acceptable
        if unverified_mandatory:
            print(f"  Unverified mandatory stages: {unverified_mandatory}")
            for name in unverified_mandatory:
                fail(f"Mandatory stage not completed: {name}")
                set_result(RESULT_FAIL)
    else:
        # Defect B: no valid inventory → stages not all required;
        # PARTIAL / NOT_VERIFIED is governed by Defect B below.
        all_applicable_true = False

    print(f"  Has failures: {has_failures}")
    print(f"  Has valid inventory: {has_inventory}")
    print(f"  Applicable stages: {applicable_stages}")

    # Determine final result level (R-15)
    if has_failures:
        set_result(RESULT_FAIL)
    elif not has_inventory:
        if allow_partial:
            set_result(RESULT_PARTIAL)
        else:
            set_result(RESULT_NOT_VERIFIED)
    elif not all_applicable_true:
        # Some mandatory stage not completed → never VERIFIED
        set_result(RESULT_NOT_VERIFIED)
    elif has_inventory and not inventory_match:
        set_result(RESULT_FAIL)
    elif has_inventory and inventory_match and not has_failures and all_applicable_true:
        set_result(RESULT_VERIFIED)

    # Override: never PASS without expected inventory (Defect B)
    if result_level == RESULT_VERIFIED and not has_inventory:
        set_result(RESULT_PARTIAL if allow_partial else RESULT_NOT_VERIFIED)

    # --allow-partial never results in PASS
    if allow_partial and result_level == RESULT_VERIFIED:
        set_result(RESULT_PARTIAL)

    # R-09 #8 / R-15: never VERIFIED if tree comparison skipped when trees expected
    if result_level == RESULT_VERIFIED and tree_comparison_required and not tree_comparison_performed:
        set_result(RESULT_NOT_VERIFIED)

    # Print expected inventory summary for transparency
    if has_inventory:
        print(f"  Expected inventory: {len(expected_inventory.get('files', {}))} files + "
              f"{len(_normalize_trees(expected_inventory.get('trees')))} trees")
        print(f"  Inventory match: {inventory_match}")
    else:
        print(f"  Expected inventory: NONE")

    print(f"  Final result: {result_level}")
    _summary()
    return result_level == RESULT_VERIFIED


def build_arg_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        description="F-F03-01 V3.1.3.1 immutable-commit fetch-back verifier V5")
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

    if args.package_dir == DEFAULT_PACKAGE_DIR_D2 and args.target_commit:
        pass

    ok = run_verification(args, allow_partial=args.allow_partial)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
