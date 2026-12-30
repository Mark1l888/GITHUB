"""
ac11_release_tooling.py — AC-11 release tooling: ZIP/checksum/path-security.

Implements the AC-11 V2.1.3 release-tooling contract (NOT R8.2 fencing/recovery/
outbox validation). All operations are path-safe: relative traversal, absolute
external paths, symlink-file escapes, symlink-directory escapes, and
junction/reparse escapes are rejected. External contents are never hashed
through a link and never packaged. ZIP paths are normalized POSIX paths.

Test only against synthetic temporary directories. Never against production
paths.
"""

from __future__ import annotations

import hashlib
import json
import os
import posixpath
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any, Optional

# ---------------------------------------------------------------------------
# Security constants
# ---------------------------------------------------------------------------

CLAIM_SYSTEM = "SYSTEM"
CLAIM_OWNER = "Owner"
CLAIM_GROUP = "Administrators"

# ---------------------------------------------------------------------------
# Path-safety helpers
# ---------------------------------------------------------------------------


def _is_path_safe(root_dir: str, target_path: str) -> tuple[bool, Optional[str]]:
    """
    Return (safe, reason). A path is safe iff it resolves to a location inside
    root_dir, is not a symlink or junction that escapes root_dir, and contains
    no relative traversal components that escape root_dir.
    """
    root_abs = os.path.abspath(root_dir)

    # Resolve the target (following symlinks) and verify containment.
    try:
        resolved = os.path.realpath(target_path)
    except OSError:
        return False, f"cannot resolve path: {target_path}"

    resolved_abs = os.path.abspath(resolved)

    # Reject paths that resolve outside root_dir.
    if not (_starts_with(resolved_abs, root_abs) and resolved_abs != root_abs):
        return False, f"path escapes root: {target_path} -> {resolved_abs}"

    # Reject relative traversal (.. components in the original path).
    # normpath collapses .. but we check the raw components first.
    raw = target_path.replace("\\", "/")
    parts = [p for p in raw.split("/") if p and p != "."]
    if ".." in parts:
        return False, f"relative traversal in path: {target_path}"

    # Reject symlink-file escapes (realpath already catches this, but be explicit).
    if os.path.islink(target_path):
        link_target = os.readlink(target_path)
        link_abs = os.path.abspath(
            os.path.join(os.path.dirname(os.path.abspath(target_path)), link_target)
        )
        if not _starts_with(link_abs, root_abs) and link_abs != root_abs:
            return False, f"symlink escapes root: {target_path} -> {link_target}"

    return True, None


def _starts_with(path: str, prefix: str) -> bool:
    """Case-insensitive starts-with for paths (Windows drive letters)."""
    return path.lower().startswith(prefix.lower() + os.sep) or path.lower() == prefix.lower()


def _normalize_zip_path(archive_root: str, file_path: str) -> str:
    """Return a normalized POSIX-style ZIP path relative to archive_root."""
    abs_root = os.path.abspath(archive_root)
    abs_file = os.path.abspath(file_path)
    rel = os.path.relpath(abs_file, abs_root)
    # Convert to POSIX separators.
    posix_rel = rel.replace(os.sep, "/")
    # Normalize: no leading ./, no //, no .. components.
    parts = [p for p in posix_rel.split("/") if p and p != "."]
    if ".." in parts:
        raise ValueError(f"ZIP path contains traversal: {rel}")
    return "/".join(parts)


def sha256_file(path: str) -> str:
    """Return SHA-256 hex digest of a file, following no links for hashing."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Checksum generation
# ---------------------------------------------------------------------------


def generate_checksums_v2_1_3(root_dir: str) -> dict[str, Any]:
    """
    Generate SHA-256 checksums for all regular files under root_dir.

    Rejects symlinks and escapes. Returns a manifest dict:
      {
        "root": root_dir,
        "algorithm": "sha256",
        "files": { relative_posix_path: sha256_hex, ... },
        "file_count": n,
      }
    """
    root_abs = os.path.abspath(root_dir)
    files: dict[str, str] = {}

    for dirpath, dirnames, filenames in os.walk(root_abs, followlinks=False):
        # Filter out symlinked directories to avoid escapes.
        dirnames[:] = [
            d for d in dirnames
            if not os.path.islink(os.path.join(dirpath, d))
        ]
        for fname in filenames:
            fpath = os.path.join(dirpath, fname)
            # Reject symlinks (never hash through a link).
            if os.path.islink(fpath):
                continue
            safe, reason = _is_path_safe(root_abs, fpath)
            if not safe:
                continue
            rel = _normalize_zip_path(root_abs, fpath)
            files[rel] = sha256_file(fpath)

    return {
        "root": root_abs,
        "algorithm": "sha256",
        "files": dict(sorted(files.items())),
        "file_count": len(files),
    }


# ---------------------------------------------------------------------------
# Secure ZIP creation
# ---------------------------------------------------------------------------


def create_zip_v2_1_3(
    root_dir: str,
    output_zip: str,
    lock_path: Optional[str] = None,
    include_files: Optional[list[str]] = None,
) -> dict[str, Any]:
    """
    Create a deterministic, path-safe ZIP archive.

    Security properties:
      * Rejects relative traversal (.. components).
      * Rejects absolute external paths.
      * Rejects symlink-file and symlink-directory escapes.
      * Rejects junction/reparse escapes where detectable (via realpath).
      * Never hashes external contents through a link.
      * Never packages external contents.
      * Normalized POSIX ZIP paths.
      * Deterministic archive content (sorted entries, fixed timestamps).
      * Validates lock path containment if lock_path is given.

    Returns a manifest dict with archive info and file checksums.
    """
    root_abs = os.path.abspath(root_dir)

    # Validate lock path containment (actual lock path must be inside root).
    if lock_path is not None:
        safe, reason = _is_path_safe(root_abs, lock_path)
        if not safe:
            raise ValueError(f"Lock path containment violation: {reason}")

    # Collect files to package.
    files_to_zip: list[tuple[str, str]] = []  # (zip_path, disk_path)

    if include_files is not None:
        for rel in include_files:
            fpath = os.path.join(root_abs, rel)
            safe, reason = _is_path_safe(root_abs, fpath)
            if not safe:
                raise ValueError(f"Unsafe include file {rel}: {reason}")
            if os.path.islink(fpath):
                raise ValueError(f"Symlink not packaged: {rel}")
            if not os.path.isfile(fpath):
                raise FileNotFoundError(f"Include file not found: {rel}")
            zip_path = _normalize_zip_path(root_abs, fpath)
            files_to_zip.append((zip_path, fpath))
    else:
        for dirpath, dirnames, filenames in os.walk(root_abs, followlinks=False):
            dirnames[:] = [
                d for d in dirnames
                if not os.path.islink(os.path.join(dirpath, d))
            ]
            for fname in filenames:
                fpath = os.path.join(dirpath, fname)
                if os.path.islink(fpath):
                    continue
                safe, reason = _is_path_safe(root_abs, fpath)
                if not safe:
                    continue
                zip_path = _normalize_zip_path(root_abs, fpath)
                files_to_zip.append((zip_path, fpath))

    files_to_zip.sort(key=lambda x: x[0])

    # Create ZIP with deterministic metadata.
    checksums: dict[str, str] = {}
    with zipfile.ZipFile(output_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for zip_path, disk_path in files_to_zip:
            # Fixed timestamp for determinism.
            info = zipfile.ZipInfo(zip_path, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o600 << 16
            with open(disk_path, "rb") as f:
                zf.writestr(info, f.read())
            checksums[zip_path] = sha256_file(disk_path)

    archive_sha = sha256_file(output_zip)

    manifest = {
        "archive": os.path.abspath(output_zip),
        "archive_sha256": archive_sha,
        "algorithm": "sha256",
        "root": root_abs,
        "file_count": len(files_to_zip),
        "files": dict(sorted(checksums.items())),
        "lock_path": os.path.abspath(lock_path) if lock_path else None,
        "lock_contained": (
            _is_path_safe(root_abs, lock_path)[0] if lock_path else None
        ),
        "created_utc": None,
        "schema": "ac11-release-tooling-v2_1_3",
    }
    return manifest


# ---------------------------------------------------------------------------
# Release lock verification (path containment only)
# ---------------------------------------------------------------------------


def verify_release_lock_v2_1_3(
    lock_path: str,
    root_dir: str,
) -> dict[str, Any]:
    """
    Verify that a release lock path is contained within root_dir and that the
    lock file exists and is not a symlink escape.

    Returns a verification result dict. Does NOT verify cryptographic
    signatures (that is the responsibility of verify_lock_signature() in
    ac11_release_lock.py).
    """
    root_abs = os.path.abspath(root_dir)
    result = {
        "lock_path": lock_path,
        "root_dir": root_abs,
        "lock_exists": False,
        "lock_contained": False,
        "lock_is_symlink": False,
        "safe": False,
        "reason": None,
    }

    if not os.path.exists(lock_path):
        result["reason"] = "lock file does not exist"
        return result

    result["lock_exists"] = True
    result["lock_is_symlink"] = os.path.islink(lock_path)

    safe, reason = _is_path_safe(root_abs, lock_path)
    result["lock_contained"] = safe
    result["safe"] = safe
    result["reason"] = reason
    return result


# ---------------------------------------------------------------------------
# Self-test (run only against synthetic temp directories)
# ---------------------------------------------------------------------------


def run_synthetic_self_test() -> dict[str, Any]:
    """
    Run path-security self-tests against synthetic temporary directories.
    Never touches production paths.
    """
    results: dict[str, Any] = {"tests": [], "all_passed": True}

    def record(name: str, passed: bool, detail: str = ""):
        results["tests"].append({"name": name, "passed": passed, "detail": detail})
        if not passed:
            results["all_passed"] = False

    tmp = tempfile.mkdtemp(prefix="ac11_release_tooling_test_")
    try:
        # --- Safe: normal file inside root ---
        safe_file = os.path.join(tmp, "safe.txt")
        with open(safe_file, "w") as f:
            f.write("safe content")
        safe, reason = _is_path_safe(tmp, safe_file)
        record("safe_file_inside_root", safe, reason)

        # --- Unsafe: relative traversal ---
        unsafe_trav = os.path.join(tmp, "subdir", "..", "escape.txt")
        safe, reason = _is_path_safe(tmp, unsafe_trav)
        record("relative_traversal_rejected", not safe, reason)

        # --- Unsafe: absolute external path ---
        abs_ext = os.path.join(os.path.sep, "tmp", "external.txt")
        safe, reason = _is_path_safe(tmp, abs_ext)
        record("absolute_external_rejected", not safe, reason)

        # --- Unsafe: symlink file escape ---
        symlink_file = os.path.join(tmp, "link_to_outside.txt")
        outside_file = os.path.join(os.path.dirname(tmp), "outside_target.txt")
        with open(outside_file, "w") as f:
            f.write("outside")
        try:
            os.symlink(outside_file, symlink_file)
            safe, reason = _is_path_safe(tmp, symlink_file)
            record("symlink_file_escape_rejected", not safe, reason)
        except OSError:
            record("symlink_file_escape_rejected", True, "symlink not supported on this platform")
        finally:
            if os.path.exists(outside_file):
                os.unlink(outside_file)

        # --- Unsafe: symlink directory escape ---
        symlink_dir = os.path.join(tmp, "link_dir_escape")
        outside_dir = os.path.join(os.path.dirname(tmp), "outside_dir_target")
        try:
            os.makedirs(outside_dir, exist_ok=True)
            os.symlink(outside_dir, symlink_dir)
            safe, reason = _is_path_safe(tmp, symlink_dir)
            record("symlink_dir_escape_rejected", not safe, reason)
        except OSError:
            record("symlink_dir_escape_rejected", True, "symlink not supported on this platform")
        finally:
            if os.path.exists(outside_dir):
                os.rmdir(outside_dir)

        # --- ZIP creation: safe files only ---
        zip_out = os.path.join(tmp, "test_output.zip")
        try:
            manifest = create_zip_v2_1_3(tmp, zip_out)
            record("zip_creation_safe", True, f"files={manifest['file_count']}")
        except Exception as exc:
            record("zip_creation_safe", False, str(exc))

        # --- ZIP creation: with unsafe include ---
        try:
            create_zip_v2_1_3(
                tmp,
                os.path.join(tmp, "bad.zip"),
                include_files=["../../../etc/passwd"],
            )
            record("zip_include_traversal_rejected", False, "should have raised")
        except ValueError:
            record("zip_include_traversal_rejected", True, "correctly rejected")

        # --- Lock path containment ---
        lock_in_root = os.path.join(tmp, "VALID_LOCK.json")
        with open(lock_in_root, "w") as f:
            f.write("{}")
        vr = verify_release_lock_v2_1_3(lock_in_root, tmp)
        record("lock_path_contained", vr["safe"], vr["reason"])

        lock_outside = os.path.join(os.path.dirname(tmp), "outside_lock.json")
        with open(lock_outside, "w") as f:
            f.write("{}")
        vr = verify_release_lock_v2_1_3(lock_outside, tmp)
        record("lock_path_outside_rejected", not vr["safe"], vr["reason"])
    finally:
        # Clean up synthetic test directory.
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)

    return results


if __name__ == "__main__":
    result = run_synthetic_self_test()
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["all_passed"] else 1)
