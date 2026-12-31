#!/usr/bin/env python3
"""
HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 Corrective Packaging Script
================================================================
Builds the V3.1.3.1 additive-only documentation, packaging, and
verification-tooling corrective publication package.

Corrects D-01 through D-06:
  D-01: payload/ZIP entry counts (435 payload / 2 manifests / 437 total)
  D-02: ZIP identities distinguished (V3.1.2 historical / V3.1.3 historical /
        V3.1.3.1 current anchored externally)
  D-03: publication status wording exact
  D-04: commit identities distinguished (no self-referential commit identity)
  D-05: reproducible fetch-back verifier (full --target-commit SHA)
  D-06: sidecar size recalculated from final bytes

Package boundary contract:
  INSIDE ZIP (payload, 435 entries):
    - All evidence in subdirectories (byte-identical to V3.1.3).
    - F03_V3_1_3_1_FINAL_VERIFICATION_REPORT.md (in-archive; NO final ZIP hash/size)
    - F03_V3_1_3_1_FINDINGS_STATUS.md (in-archive)
    - F03_V3_1_3_1_CHANGELOG.md (in-archive)
    - SHA256_MANIFEST.json and ZIP_MANIFEST.json (physically present, excluded
      from manifest self-inventory).
  OUTSIDE ZIP (external publication directory, NOT packaged):
    - F03_V3_1_3_1_FINAL_RECONCILED.zip (the archive itself)
    - F03_V3_1_3_1_FINAL_RECONCILED.zip.sha256 (detached sidecar)
    - SHA256_MANIFEST.json, ZIP_MANIFEST.json (standalone copies at root)
    - F03_V3_1_3_1_PUBLICATION_REPORT.md (contains final ZIP hash/size)
    - FINAL_REPORT_V3_1_3_1.md (contains final ZIP hash/size)
    - rebuild_package_v313_1.py (this build script)
    - verify_package_v313_1.py (independent verification script)
    - fetchback_verify_v313_1.py (reproducible fetch-back verification script)
    - adversarial_docs_v313_1.py (adversarial documentation-consistency tests)
    - test_corrupted_crc32_rejection_v313_1.py (corrupted metadata rejection test)

Usage:
  python rebuild_package_v313_1.py [PACKAGE_ROOT]
  PACKAGE_ROOT defaults to the directory containing this script.
"""

import json
import os
import sys
import zipfile
import zlib
import hashlib
import shutil
import io
from pathlib import Path

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
PACKAGE_ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent

PACKAGE_NAME = "F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31"
ZIP_NAME = "F03_V3_1_3_1_FINAL_RECONCILED.zip"
SIDECAR_NAME = "F03_V3_1_3_1_FINAL_RECONCILED.zip.sha256"
SHA256_MANIFEST_NAME = "SHA256_MANIFEST.json"
ZIP_MANIFEST_NAME = "ZIP_MANIFEST.json"
PUBLICATION_REPORT_NAME = "F03_V3_1_3_1_PUBLICATION_REPORT.md"
FINAL_REPORT_NAME = "FINAL_REPORT_V3_1_3_1.md"
BUILD_SCRIPT = "rebuild_package_v313_1.py"
VERIFY_SCRIPT = "verify_package_v313_1.py"
FETCHBACK_SCRIPT = "fetchback_verify_v313_1.py"
ADVERSARIAL_SCRIPT = "adversarial_docs_v313_1.py"
CRC32_TEST_SCRIPT = "test_corrupted_crc32_rejection_v313_1.py"

VERIFICATION_REPORT_IN_ZIP = "F03_V3_1_3_1_FINAL_VERIFICATION_REPORT.md"
FINDINGS_STATUS_IN_ZIP = "F03_V3_1_3_1_FINDINGS_STATUS.md"
CHANGELOG_IN_ZIP = "F03_V3_1_3_1_CHANGELOG.md"

# Root-level files that are part of the ZIP payload (in-archive reports).
PAYLOAD_ROOT_FILES = {
    VERIFICATION_REPORT_IN_ZIP,
    FINDINGS_STATUS_IN_ZIP,
    CHANGELOG_IN_ZIP,
}

# Root-level files EXCLUDED from the ZIP (external publication files).
ROOT_EXCLUDES = {
    ZIP_NAME,
    SIDECAR_NAME,
    SHA256_MANIFEST_NAME,
    ZIP_MANIFEST_NAME,
    PUBLICATION_REPORT_NAME,
    FINAL_REPORT_NAME,
    BUILD_SCRIPT,
    VERIFY_SCRIPT,
    FETCHBACK_SCRIPT,
    ADVERSARIAL_SCRIPT,
    CRC32_TEST_SCRIPT,
}

VERSION = "3.1.3.1"
HASH_ALGORITHM = "SHA-256"
CRC32_ALGORITHM = "zlib.crc32 (unsigned, 8-char lowercase hex)"
COMPRESSION = "deflate (level 9)"
NEWLINE_POLICY = ("LF only, no UTF-8 BOM, no CRLF, applied to all text files "
                  "before hashing")

TEXT_EXTS = {".py", ".md", ".json", ".csv", ".xml", ".ps1", ".patch", ".diff",
             ".ini", ".sha256", ".txt", ".log"}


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
    return format(zlib.crc32(data) & 0xFFFFFFFF, "08x")


def collect_payload_files(root: Path):
    """Collect all files to be included as ZIP payload.

    Returns a sorted list of (full_path, normalized_rel_path) where rel_path
    uses canonical "/" separators.
    """
    payload = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirpath = Path(dirpath)
        # Skip .git if present
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for fname in filenames:
            full = dirpath / fname
            rel = full.relative_to(root).as_posix()
            # Root-level files: only the in-archive reports are payload;
            # everything else at root is external.
            if "/" not in rel:
                if rel not in PAYLOAD_ROOT_FILES:
                    continue
            payload.append((full, rel))
    payload.sort(key=lambda x: x[1])
    return payload


def build_manifests(payload_meta, zip_name):
    """Build SHA256_MANIFEST.json and ZIP_MANIFEST.json (as bytes) from payload
    metadata. Neither manifest includes itself or the other."""
    files = {}
    entries = []
    for full, rel, meta in payload_meta:
        files[rel] = {
            "sha256": meta["sha256"],
            "size": meta["size"],
            "crc32": meta["crc32"],
        }
        entries.append({
            "Path": rel,
            "Sha256": meta["sha256"],
            "Size": meta["size"],
            "Crc32": meta["crc32"],
        })

    sha256_manifest = {
        "package": PACKAGE_NAME,
        "version": VERSION,
        "newline_policy": NEWLINE_POLICY,
        "hash_algorithm": HASH_ALGORITHM,
        "total_files": len(files),
        "crc32_algorithm": CRC32_ALGORITHM,
        "excluded_manifests": [SHA256_MANIFEST_NAME, ZIP_MANIFEST_NAME],
        "note": ("Hashes computed on normalized content. Binary files (.zip) hashed "
                 "as-is. SHA256_MANIFEST.json and ZIP_MANIFEST.json are EXCLUDED from "
                 "this inventory (physically present in ZIP but not self-hashed)."),
        "files": files,
    }

    zip_manifest = {
        "package": PACKAGE_NAME,
        "version": VERSION,
        "zip_name": zip_name,
        "hash_algorithm": HASH_ALGORITHM,
        "crc32_algorithm": CRC32_ALGORITHM,
        "compression": COMPRESSION,
        "entry_count": len(entries) + 2,  # payload + 2 manifests
        "payload_entry_count": len(entries),
        "manifest_count": 2,
        "excluded_manifest_count": 2,
        "excluded_manifests": [SHA256_MANIFEST_NAME, ZIP_MANIFEST_NAME],
        "note": ("ZIP entry SHA-256 computed on exact entry bytes. CRC32 computed on "
                 "exact uncompressed entry bytes and verified against the ZIP central "
                 "directory. SHA256_MANIFEST.json and ZIP_MANIFEST.json are physically "
                 "present in the ZIP but EXCLUDED from this entries array (cannot "
                 "self-hash without circular dependency). ZIP-level SHA-256 and size "
                 "are in the detached sidecar. Total ZIP members = payload + excluded "
                 "manifests."),
        "entries": entries,
    }

    sha256_bytes_manifest = json.dumps(sha256_manifest, indent=2, ensure_ascii=False).encode("utf-8")
    zip_bytes_manifest = json.dumps(zip_manifest, indent=2, ensure_ascii=False).encode("utf-8")
    return sha256_bytes_manifest, zip_bytes_manifest


def build_zip(root, payload_meta, sha256_manifest_bytes, zip_manifest_bytes, out_zip_path):
    """Build the ZIP archive.

    Payload entries are read from disk (normalized). Manifest entries are written
    from the in-memory bytes. Both manifests are excluded from their own inventory
    but physically present in the ZIP.
    """
    manifest_bytes_by_name = {
        SHA256_MANIFEST_NAME: sha256_manifest_bytes,
        ZIP_MANIFEST_NAME: zip_manifest_bytes,
    }

    # Prepare entry data. Payload entries are read from disk (normalized).
    # Manifest entries come from the in-memory bytes. Payload entries first,
    # then the two manifests (alphabetical), for a deterministic, canonical order.
    payload_entries = []  # (arcname, data_bytes)
    for full, rel, meta in payload_meta:
        content = full.read_bytes()
        ext = full.suffix
        data = normalize_content(content, ext)
        payload_entries.append((rel, data))

    manifest_entries = []
    for name in sorted(manifest_bytes_by_name.keys()):
        manifest_entries.append((name, manifest_bytes_by_name[name]))

    ordered = payload_entries + manifest_entries

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.compresslevel = 9
        for arcname, data in ordered:
            info = zipfile.ZipInfo(arcname)
            info.compress_type = zipfile.ZIP_DEFLATED
            # Ensure forward-slash separators and portable attributes.
            info.external_attr = 0o600 << 16
            zf.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
    zip_bytes = buf.getvalue()
    out_zip_path.write_bytes(zip_bytes)
    return zip_bytes


def main():
    root = PACKAGE_ROOT
    print(f"Package root: {root}")
    print(f"Package: {PACKAGE_NAME} v{VERSION}")

    payload = collect_payload_files(root)
    print(f"Payload files collected: {len(payload)}")

    # Compute metadata for each payload file (normalized bytes).
    # Keep (full_path, rel, meta) so build_zip can re-read bytes from disk.
    payload_meta = []
    for full, rel in payload:
        content = full.read_bytes()
        ext = full.suffix
        data = normalize_content(content, ext)
        payload_meta.append((full, rel, {
            "sha256": sha256_bytes(data),
            "size": len(data),
            "crc32": crc32_bytes(data),
        }))

    # Build manifests from payload metadata.
    sha256_manifest_bytes, zip_manifest_bytes = build_manifests(payload_meta, ZIP_NAME)
    print(f"SHA256 manifest: {len(sha256_manifest_bytes)} bytes")
    print(f"ZIP manifest: {len(zip_manifest_bytes)} bytes")

    # Build the ZIP (payload + 2 manifests).
    out_zip = root / ZIP_NAME
    zip_bytes = build_zip(root, payload_meta, sha256_manifest_bytes, zip_manifest_bytes, out_zip)
    zip_sha256 = sha256_bytes(zip_bytes)
    zip_size = len(zip_bytes)
    print(f"ZIP written: {out_zip} ({zip_size} bytes, SHA-256 {zip_sha256})")

    # Write detached sidecar.
    sidecar = root / SIDECAR_NAME
    sidecar.write_text(f"{zip_sha256}  {ZIP_NAME}\n", encoding="utf-8", newline="\n")
    print(f"Sidecar written: {sidecar} ({len(sidecar.read_bytes())} bytes)")

    # Write standalone manifest copies at root.
    (root / SHA256_MANIFEST_NAME).write_bytes(sha256_manifest_bytes)
    (root / ZIP_MANIFEST_NAME).write_bytes(zip_manifest_bytes)
    print("Standalone manifests written at root.")

    # Summary
    print("\n=== BUILD SUMMARY ===")
    print(f"Payload entries: {len(payload_meta)}")
    print(f"Manifest entries: 2 ({SHA256_MANIFEST_NAME}, {ZIP_MANIFEST_NAME})")
    print(f"Total ZIP entries: {len(payload_meta) + 2}")
    print(f"ZIP SHA-256: {zip_sha256}")
    print(f"ZIP size: {zip_size} bytes")
    print("BUILD COMPLETE.")


if __name__ == "__main__":
    main()
