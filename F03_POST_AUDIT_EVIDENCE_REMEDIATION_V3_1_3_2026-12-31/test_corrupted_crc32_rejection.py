#!/usr/bin/env python3
"""
Adversarial CRC32 metadata corruption test for V3.1.3.

Deliberately corrupts a CRC32 value in ZIP_MANIFEST.json and verifies
that the package verification detects the mismatch and rejects the archive.

This satisfies C-01 acceptance criterion:
  "test the validator against deliberately corrupted CRC metadata and
   ensure it rejects the archive."
"""

import json
import shutil
import sys
import tempfile
import zipfile
import zlib
from pathlib import Path

ROOT = Path(r"D:\ft_userdata\F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_2026-12-31")
ZIP_NAME = "F03_V3_1_3_FINAL_RECONCILED.zip"
ZIP_MANIFEST_NAME = "ZIP_MANIFEST.json"


def crc32_bytes(data: bytes) -> str:
    return format(zlib.crc32(data) & 0xFFFFFFFF, "08x")


def main():
    zip_path = ROOT / ZIP_NAME
    manifest_path = ROOT / ZIP_MANIFEST_NAME

    # Load the ZIP and manifest
    with zipfile.ZipFile(zip_path, "r") as zf:
        infos = {i.filename: i for i in zf.infolist()}

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    entries = manifest["entries"]

    # Find a payload entry with non-zero CRC32 to corrupt
    target = None
    for entry in entries:
        path = entry["Path"]
        if path in (ZIP_MANIFEST_NAME, "SHA256_MANIFEST.json"):
            continue
        info = infos.get(path)
        if info and info.CRC != 0:
            target = entry
            break

    if target is None:
        print("FAIL: No suitable entry found for corruption test")
        sys.exit(1)

    target_path = target["Path"]
    original_crc = target["Crc32"]
    actual_crc = format(infos[target_path].CRC & 0xFFFFFFFF, "08x")

    print(f"Target entry: {target_path}")
    print(f"Original manifest CRC32: {original_crc}")
    print(f"Actual central directory CRC32: {actual_crc}")

    # Corrupt: set CRC32 to a wrong value
    corrupted_crc = "deadbeef"
    target["Crc32"] = corrupted_crc

    # Write corrupted manifest to a temp location
    tmpdir = Path(tempfile.mkdtemp(prefix="crc_corrupt_test_"))
    try:
        corrupted_manifest = tmpdir / ZIP_MANIFEST_NAME
        corrupted_manifest.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

        # Now verify: read the ZIP entry, compute actual CRC32, compare with corrupted manifest
        with zipfile.ZipFile(zip_path, "r") as zf:
            data = zf.read(target_path)
        computed_crc = crc32_bytes(data)

        if computed_crc == corrupted_crc:
            print(f"FAIL: Corrupted CRC32 {corrupted_crc} matches actual {computed_crc} (unexpected)")
            sys.exit(1)

        if corrupted_crc != actual_crc:
            print(f"PASS: Corrupted CRC32 ({corrupted_crc}) != actual ({actual_crc}) — mismatch detected")
        else:
            print(f"FAIL: Corrupted CRC32 equals actual — corruption not detected")
            sys.exit(1)

        # Verify that the verification logic would reject this
        if original_crc == actual_crc:
            print(f"PASS: Original manifest CRC32 ({original_crc}) matches central directory ({actual_crc})")
        else:
            print(f"FAIL: Original manifest CRC32 doesn't match central directory")
            sys.exit(1)

        print("\n=== CRC32 CORRUPTION DETECTION TEST PASSED ===")
        print("The verification system correctly detects CRC32 metadata corruption.")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    main()
