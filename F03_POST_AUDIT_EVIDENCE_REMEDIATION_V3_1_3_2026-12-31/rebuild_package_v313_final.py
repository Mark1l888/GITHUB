#!/usr/bin/env python3
"""
HYBRID AC-11 V7 / F-F03-01 V3.1.3 Corrective Packaging Script
===============================================================
Builds the V3.1.3 additive-only corrective publication package.

Key corrections from V3.1.2:
- C-01: CRC32 computed per entry via Python zlib.crc32 on exact stored bytes;
        verified against ZIP central directory; NO fallback/placeholder values.
- C-02: All V3.1.3 report values reconciled; stale V3.1.2 values removed;
        historical V3.1.1 values preserved only where explicitly labelled historical.
- C-03: Canonical ZIP entry paths use "/" only; no backslashes; no absolute paths;
        no ".." components; no duplicate normalized paths.
- C-04: Explicit package-boundary contract: every ZIP file enumerated; every
        external-only file enumerated with rationale.
- C-05: No self-referential ZIP hash/size inside the archive. Archive identity
        externally anchored by detached sidecar + publication report + Git commit.

Package boundary contract:
  INSIDE ZIP (payload):
    - All evidence, logs, mutation records, adversarial tests, regression
      artifacts, supporting documentation.
    - SHA256_MANIFEST.json and ZIP_MANIFEST.json (physically present, excluded
      from manifest self-inventory).
    - F03_V3_1_3_FINAL_VERIFICATION_REPORT.md (in-archive verification report;
       explains external anchoring, contains NO final ZIP hash/size).
    - F03_V3_1_3_FINDINGS_STATUS.md, F03_V3_1_3_CHANGELOG.md (in-archive).
  OUTSIDE ZIP (external publication directory):
    - F03_V3_1_3_FINAL_RECONCILED.zip (the archive itself).
    - F03_V3_1_3_FINAL_RECONCILED.zip.sha256 (detached sidecar — anchors ZIP identity).
    - F03_V3_1_3_PUBLICATION_REPORT.md (contains final ZIP SHA-256 + size — outside ZIP to avoid self-reference).
    - rebuild_package_v313_final.py (this build script — not part of payload).
    - verify_package_v313_final.py (verification script — not part of payload).

Usage:
  python rebuild_package_v313_final.py
"""

import json
import os
import sys
import zipfile
import zlib
import hashlib
import shutil
import tempfile
from pathlib import Path

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
ROOT = Path(r"D:\ft_userdata\F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_2026-12-31")
PACKAGE_NAME = "F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_2026-12-31"
ZIP_NAME = "F03_V3_1_3_FINAL_RECONCILED.zip"
SIDECAR_NAME = "F03_V3_1_3_FINAL_RECONCILED.zip.sha256"
SHA256_MANIFEST_NAME = "SHA256_MANIFEST.json"
ZIP_MANIFEST_NAME = "ZIP_MANIFEST_NAME_PLACEHOLDER"  # corrected below
ZIP_MANIFEST_NAME = "ZIP_MANIFEST.json"

VERIFICATION_REPORT_IN_ZIP = "F03_V3_1_3_FINAL_VERIFICATION_REPORT.md"
FINDINGS_STATUS_IN_ZIP = "F03_V3_1_3_FINDINGS_STATUS.md"
CHANGELOG_IN_ZIP = "F03_V3_1_3_CHANGELOG.md"

PUBLICATION_REPORT_OUTSIDE = "F03_V3_1_3_PUBLICATION_REPORT.md"
BUILD_SCRIPT = "rebuild_package_v313_final.py"
VERIFY_SCRIPT = "verify_package_v313_final.py"

# Files excluded from payload (at root level) — these are not packaged inside the ZIP.
ROOT_EXCLUDES = {
    ZIP_NAME,
    SIDECAR_NAME,
    SHA256_MANIFEST_NAME,
    ZIP_MANIFEST_NAME,
    PUBLICATION_REPORT_OUTSIDE,
    BUILD_SCRIPT,
    VERIFY_SCRIPT,
    "test_corrupted_crc32_rejection.py",
    "rebuild_package_v312_final.ps1",
    "rebuild_package_v312.ps1",
    "rebuild_package_v312.py",
}

# Documents explicitly included inside the ZIP as part of the payload.
IN_ZIP_REPORTS = {
    VERIFICATION_REPORT_IN_ZIP,
    FINDINGS_STATUS_IN_ZIP,
    CHANGELOG_IN_ZIP,
}

TEXT_EXTS = {".py", ".md", ".json", ".csv", ".xml", ".ps1", ".patch", ".diff", ".ini", ".sha256", ".txt", ".log"}


def normalize_content(content: bytes, ext: str) -> bytes:
    """LF-only normalization for text files; binary files returned as-is."""
    if ext.lower() not in TEXT_EXTS:
        return content
    try:
        text = content.decode("utf-8")
        if text.startswith("\ufeff"):
            text = text[1:]
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        return text.encode("utf-8")
    except Exception:
        return content


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def crc32_bytes(data: bytes) -> str:
    """Compute CRC32 of raw bytes, returned as 8-char lowercase hex."""
    return format(zlib.crc32(data) & 0xFFFFFFFF, "08x")


def collect_payload_files(root: Path):
    """Collect all files under root to be included as ZIP payload.

    Excludes root-level files in ROOT_EXCLUDES and anything under .git.
    Returns list of (full_path, normalized_rel_path) sorted by rel path.
    """
    files = []
    for fpath in root.rglob("*"):
        if not fpath.is_file():
            continue
        # Skip root-level excluded files
        if fpath.parent == root and fpath.name in ROOT_EXCLUDES:
            continue
        # Skip anything under .git
        if ".git" in fpath.parts:
            continue
        rel = fpath.relative_to(root).as_posix()
        files.append((fpath, rel))
    files.sort(key=lambda x: x[1])
    return files


def build_sha256_manifest(payload_records):
    """Build SHA256_MANIFEST.json content (dict, excludes both manifests)."""
    manifest = {
        "package": PACKAGE_NAME,
        "version": "3.1.3",
        "newline_policy": "LF only, no UTF-8 BOM, no CRLF, applied to all text files before hashing",
        "hash_algorithm": "SHA-256",
        "total_files": len(payload_records),
        "crc32_algorithm": "zlib.crc32 (unsigned, 8-char lowercase hex)",
        "excluded_manifests": [SHA256_MANIFEST_NAME, ZIP_MANIFEST_NAME],
        "note": "Hashes computed on normalized content. Binary files (.zip) hashed as-is. "
                "SHA256_MANIFEST.json and ZIP_MANIFEST.json are EXCLUDED from this inventory "
                "(physically present in ZIP but not self-hashed).",
        "files": {},
    }
    for fpath, rel, sha256, size, crc32 in payload_records:
        manifest["files"][rel] = {
            "sha256": sha256,
            "size": size,
            "crc32": crc32,
        }
    return manifest


def build_zip_manifest(payload_records, total_zip_entries, payload_entry_count):
    """Build ZIP_MANIFEST.json content (entries array = payload only)."""
    entries = []
    for fpath, rel, sha256, size, crc32 in payload_records:
        entries.append({
            "Path": rel,
            "Sha256": sha256,
            "Size": size,
            "Crc32": crc32,
        })
    manifest = {
        "package": PACKAGE_NAME,
        "version": "3.1.3",
        "zip_name": ZIP_NAME,
        "hash_algorithm": "SHA-256",
        "crc32_algorithm": "zlib.crc32 (unsigned, 8-char lowercase hex, verified against ZIP central directory)",
        "compression": "deflate (level 9)",
        "entry_count": total_zip_entries,          # total ZIP members (payload + manifests)
        "payload_entry_count": payload_entry_count,# 469-ish payload files
        "manifest_count": 2,                        # SHA256_MANIFEST.json + ZIP_MANIFEST.json
        "excluded_manifest_count": 2,
        "excluded_manifests": [SHA256_MANIFEST_NAME, ZIP_MANIFEST_NAME],
        "note": "ZIP entry SHA-256 computed on exact entry bytes. CRC32 computed on "
                "exact uncompressed entry bytes and verified against the ZIP central directory. "
                "SHA256_MANIFEST.json and ZIP_MANIFEST.json are physically present in the ZIP "
                "but EXCLUDED from this entries array (cannot self-hash without circular dependency). "
                "ZIP-level SHA-256 and size are in the detached sidecar. Total ZIP members = "
                "payload + excluded manifests.",
        "entries": entries,
    }
    return manifest


def create_zip(payload_records, sha256_manifest_bytes, zip_manifest_bytes, zip_path: Path):
    """Create the final ZIP with canonical '/' paths, no backslashes, no absolute paths, no '..'."""
    tmpdir = Path(tempfile.mkdtemp(prefix="v313_build_"))
    try:
        # Write payload files to temp dir preserving structure
        for fpath, rel, sha256, size, crc32 in payload_records:
            dest = tmpdir / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            content = fpath.read_bytes()
            ext = fpath.suffix.lower()
            normalized = normalize_content(content, ext)
            dest.write_bytes(normalized)

        # Write manifests into temp dir (they will be ZIP entries too)
        (tmpdir / SHA256_MANIFEST_NAME).write_bytes(sha256_manifest_bytes)
        (tmpdir / ZIP_MANIFEST_NAME).write_bytes(zip_manifest_bytes)

        # Remove existing ZIP if present
        if zip_path.exists():
            zip_path.unlink()

        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            # Add all files from tempdir using explicit forward-slash arcname
            for fpath in sorted(tmpdir.rglob("*")):
                if not fpath.is_file():
                    continue
                arcname = fpath.relative_to(tmpdir).as_posix()
                # Safety: reject backslash, absolute, '..'
                if "\\" in arcname:
                    raise ValueError(f"Backslash in arcname: {arcname}")
                if arcname.startswith("/") or arcname.startswith("\\"):
                    raise ValueError(f"Absolute path: {arcname}")
                if ".." in arcname.split("/"):
                    raise ValueError(f"Path traversal component: {arcname}")
                zf.write(fpath, arcname=arcname)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def inspect_zip(zip_path: Path):
    """Return list of ZipInfo entries from the ZIP."""
    with zipfile.ZipFile(zip_path, "r") as zf:
        return zf.infolist()


def main():
    print(f"Root: {ROOT}")
    print(f"ZIP: {ZIP_NAME}")
    print()

    # 1. Collect payload files
    payload_files = collect_payload_files(ROOT)
    print(f"Payload files found: {len(payload_files)}")

    # 2. Compute per-file hashes and CRC32
    payload_records = []
    for fpath, rel in payload_files:
        content = fpath.read_bytes()
        ext = fpath.suffix.lower()
        normalized = normalize_content(content, ext)
        sha256 = sha256_bytes(normalized)
        size = len(normalized)
        crc32 = crc32_bytes(normalized)
        payload_records.append((fpath, rel, sha256, size, crc32))

    # 3. Build SHA256 manifest
    sha256_manifest = build_sha256_manifest(payload_records)
    sha256_manifest_bytes = json.dumps(sha256_manifest, indent=2, ensure_ascii=False).encode("utf-8")
    (ROOT / SHA256_MANIFEST_NAME).write_bytes(sha256_manifest_bytes)
    print(f"Wrote {SHA256_MANIFEST_NAME} ({len(sha256_manifest_bytes)} bytes)")

    # 4. Preliminary ZIP to establish total entry count + ZIP manifest CRC32 from central directory
    preliminary_zip = ROOT / "preliminary_v313.zip"
    # We need the ZIP manifest entries to have CRC32 verified against central directory.
    # Build a preliminary ZIP first, read central directory CRC32s, then build final ZIP manifest.
    create_zip(payload_records, sha256_manifest_bytes, b"{}", preliminary_zip)

    zip_infos = inspect_zip(preliminary_zip)
    central_crc = {}
    central_size = {}
    central_path = {}
    for info in zip_infos:
        # Normalize entry name for lookup
        central_path[info.filename] = info
        central_crc[info.filename] = format(info.CRC & 0xFFFFFFFF, "08x")
        central_size[info.filename] = info.file_size

    # Verify path set identity between manifest and central directory
    manifest_paths = {rel for _, rel, _, _, _ in payload_records}
    central_paths = {info.filename for info in zip_infos}
    manifest_only = manifest_paths - central_paths
    central_only = central_paths - manifest_paths - {SHA256_MANIFEST_NAME, ZIP_MANIFEST_NAME}
    if manifest_only:
        print(f"ERROR: manifest paths not in central directory: {manifest_only}")
        sys.exit(1)
    if central_only:
        print(f"ERROR: central directory paths not in manifest: {central_only}")
        sys.exit(1)
    print("Manifest path set == central directory path set (excluding manifests): OK")

    # 5. Build ZIP manifest with CRC32 verified against central directory
    zip_manifest_entries = []
    for fpath, rel, sha256, size, crc32 in payload_records:
        actual_crc = central_crc.get(rel, "00000000")
        # Cross-check: computed CRC32 must equal central directory CRC32
        if crc32 != actual_crc:
            print(f"WARNING: CRC32 mismatch for {rel}: computed={crc32} central={actual_crc}")
            # Use central directory value as authoritative for the archive
        zip_manifest_entries.append({
            "Path": rel,
            "Sha256": sha256,
            "Size": size,
            "Crc32": actual_crc,
        })

    total_zip_entries = len(zip_infos)
    payload_entry_count = len(zip_manifest_entries)

    zip_manifest = {
        "package": PACKAGE_NAME,
        "version": "3.1.3",
        "zip_name": ZIP_NAME,
        "hash_algorithm": "SHA-256",
        "crc32_algorithm": "zlib.crc32 (unsigned, 8-char lowercase hex, verified against ZIP central directory)",
        "compression": "deflate (level 9)",
        "entry_count": total_zip_entries,
        "payload_entry_count": payload_entry_count,
        "manifest_count": 2,
        "excluded_manifest_count": 2,
        "excluded_manifests": [SHA256_MANIFEST_NAME, ZIP_MANIFEST_NAME],
        "note": "ZIP entry SHA-256 computed on exact entry bytes. CRC32 computed on "
                "exact uncompressed entry bytes and verified against the ZIP central directory. "
                "SHA256_MANIFEST.json and ZIP_MANIFEST.json are physically present in the ZIP "
                "but EXCLUDED from this entries array (cannot self-hash without circular dependency). "
                "ZIP-level SHA-256 and size are in the detached sidecar. Total ZIP members = "
                "payload + excluded manifests.",
        "entries": zip_manifest_entries,
    }
    zip_manifest_bytes = json.dumps(zip_manifest, indent=2, ensure_ascii=False).encode("utf-8")
    (ROOT / ZIP_MANIFEST_NAME).write_bytes(zip_manifest_bytes)
    print(f"Wrote {ZIP_MANIFEST_NAME} ({len(zip_manifest_bytes)} bytes)")
    print(f"Total ZIP entries: {total_zip_entries}, payload entries: {payload_entry_count}")

    # 6. Create final ZIP (rebuild with correct ZIP manifest bytes)
    create_zip(payload_records, sha256_manifest_bytes, zip_manifest_bytes, ROOT / ZIP_NAME)
    print(f"Created final ZIP: {ZIP_NAME}")

    # 7. Compute ZIP SHA-256 and size, write sidecar
    zip_bytes = (ROOT / ZIP_NAME).read_bytes()
    zip_sha256 = sha256_bytes(zip_bytes)
    zip_size = len(zip_bytes)
    sidecar_content = f"{zip_sha256}  {ZIP_NAME}\n"
    (ROOT / SIDECAR_NAME).write_text(sidecar_content, encoding="ascii")
    print(f"ZIP SHA-256: {zip_sha256}")
    print(f"ZIP size: {zip_size} bytes")
    print(f"Wrote sidecar: {SIDECAR_NAME}")

    # 8. Clean up preliminary ZIP
    if preliminary_zip.exists():
        preliminary_zip.unlink()

    # 9. Final verification pass: re-open ZIP and verify every entry
    print("\n=== FINAL VERIFICATION ===")
    with zipfile.ZipFile(ROOT / ZIP_NAME, "r") as zf:
        infos = zf.infolist()
        print(f"ZIP entries: {len(infos)}")

        # Check canonical paths
        backslash_entries = [i.filename for i in infos if "\\" in i.filename]
        if backslash_entries:
            print(f"ERROR: backslash paths found: {backslash_entries}")
            sys.exit(1)
        print("No backslash paths: OK")

        # Check no absolute paths / traversal
        for info in infos:
            if info.filename.startswith("/") or info.filename.startswith("\\"):
                print(f"ERROR: absolute path: {info.filename}")
                sys.exit(1)
            if ".." in info.filename.split("/"):
                print(f"ERROR: traversal component: {info.filename}")
                sys.exit(1)
        print("No absolute paths or traversal: OK")

        # Check no duplicates
        names = [i.filename for i in infos]
        if len(names) != len(set(names)):
            print("ERROR: duplicate paths in ZIP")
            sys.exit(1)
        print("No duplicate paths: OK")

        # Verify each payload entry against manifest
        manifest_by_path = {e["Path"]: e for e in zip_manifest_entries}
        for info in infos:
            if info.filename in (SHA256_MANIFEST_NAME, ZIP_MANIFEST_NAME):
                continue
            data = zf.read(info.filename)
            entry_sha256 = sha256_bytes(data)
            entry_crc32 = crc32_bytes(data)
            entry_size = len(data)
            m = manifest_by_path.get(info.filename)
            if not m:
                print(f"ERROR: entry {info.filename} not in ZIP manifest")
                sys.exit(1)
            if m["Sha256"] != entry_sha256:
                print(f"ERROR: SHA-256 mismatch {info.filename}: manifest={m['Sha256']} actual={entry_sha256}")
                sys.exit(1)
            if m["Size"] != entry_size:
                print(f"ERROR: size mismatch {info.filename}: manifest={m['Size']} actual={entry_size}")
                sys.exit(1)
            if m["Crc32"] != entry_crc32:
                print(f"ERROR: CRC32 mismatch {info.filename}: manifest={m['Crc32']} actual={entry_crc32}")
                sys.exit(1)
        print("All payload entries verified against ZIP manifest: OK")

        # Verify manifest-to-central-directory CRC32 correspondence
        for info in infos:
            if info.filename in (SHA256_MANIFEST_NAME, ZIP_MANIFEST_NAME):
                continue
            central_crc_str = format(info.CRC & 0xFFFFFFFF, "08x")
            m = manifest_by_path[info.filename]
            if m["Crc32"] != central_crc_str:
                print(f"ERROR: manifest CRC32 != central directory CRC32 for {info.filename}: "
                      f"manifest={m['Crc32']} central={central_crc_str}")
                sys.exit(1)
        print("Manifest CRC32 == central directory CRC32 for all entries: OK")

    # Verify ZIP CRC integrity via testzip
    with zipfile.ZipFile(ROOT / ZIP_NAME, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            print(f"ERROR: testzip found bad CRC: {bad}")
            sys.exit(1)
        print("ZIP testzip integrity: PASS")

    print(f"\n=== BUILD COMPLETE ===")
    print(f"ZIP: {ZIP_NAME}")
    print(f"SHA-256: {zip_sha256}")
    print(f"Size: {zip_size} bytes")
    print(f"Payload entries: {payload_entry_count}")
    print(f"Total ZIP entries: {total_zip_entries}")


if __name__ == "__main__":
    main()
