#!/usr/bin/env python3
"""
HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 Corrupted Metadata Rejection Test
======================================================================
Verifies that the package verification procedure detects deliberately corrupted
metadata. For each corruption type, a copy of the package is mutated and the
verifier (verify_package_v313_1.py) is expected to REJECT it.

Corruptions tested:
  1. SHA-256 metadata corrupted (manifest hash changed)
  2. Size metadata corrupted (manifest size changed)
  3. CRC32 metadata corrupted (manifest CRC changed)
  4. Path metadata corrupted (manifest path renamed)
  5. Manifest entry counts corrupted (payload_entry_count / total changed)
  6. Excluded-manifest definitions corrupted (manifests added to inventory)

The package verifier must fail (non-zero exit) on every corrupted copy.

Usage:
  python test_corrupted_crc32_rejection_v313_1.py [PACKAGE_ROOT]
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile
import zlib
from pathlib import Path

PACKAGE_ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
VERIFY_SCRIPT = PACKAGE_ROOT / "verify_package_v313_1.py"
ZIP_NAME = "F03_V3_1_3_1_FINAL_RECONCILED.zip"
SHA256_MANIFEST_NAME = "SHA256_MANIFEST.json"
ZIP_MANIFEST_NAME = "ZIP_MANIFEST.json"

results = []


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def crc32_bytes(data: bytes) -> str:
    return format(zlib.crc32(data) & 0xFFFFFFFF, "08x")


def run_verifier(root: Path):
    """Run verify_package_v313_1.py against root; return (returncode, stdout)."""
    proc = subprocess.run(
        [sys.executable, str(VERIFY_SCRIPT), str(root)],
        capture_output=True, text=True, timeout=300,
    )
    return proc.returncode, proc.stdout + proc.stderr


def make_corrupted_copy(root: Path, mutate_fn, label: str):
    """Copy root to a temp dir, apply mutate_fn, return the temp dir path."""
    import tempfile
    tmp = Path(tempfile.mkdtemp(prefix=f"v3131_corrupt_{label}_"))
    # Copy everything except the ZIP (we rebuild it after mutation if needed).
    for item in root.iterdir():
        if item.is_dir():
            shutil.copytree(item, tmp / item.name)
        else:
            shutil.copy2(item, tmp / item.name)
    mutate_fn(tmp)
    return tmp


def test(label, mutate_fn):
    print(f"\n--- {label} ---")
    try:
        corrupted = make_corrupted_copy(PACKAGE_ROOT, mutate_fn, label)
        rc, out = run_verifier(corrupted)
        if rc != 0:
            print(f"  REJECTED (rc={rc}) as expected")
            results.append((label, True, None))
        else:
            print(f"  ACCEPTED (rc=0) — DEFECT: verifier did not detect corruption")
            results.append((label, False, "verifier accepted corrupted package"))
    except Exception as e:
        print(f"  ERROR running test: {e}")
        results.append((label, False, str(e)))


# ---------------------------------------------------------------------------
# Corruption 1: SHA-256 metadata corrupted
# ---------------------------------------------------------------------------
def corrupt_sha256(root):
    p = root / SHA256_MANIFEST_NAME
    d = json.loads(p.read_text(encoding="utf-8"))
    first_key = next(iter(d["files"]))
    d["files"][first_key]["sha256"] = "0" * 64
    p.write_text(json.dumps(d, indent=2), encoding="utf-8")


# ---------------------------------------------------------------------------
# Corruption 2: size metadata corrupted
# ---------------------------------------------------------------------------
def corrupt_size(root):
    p = root / SHA256_MANIFEST_NAME
    d = json.loads(p.read_text(encoding="utf-8"))
    first_key = next(iter(d["files"]))
    d["files"][first_key]["size"] = 999999
    p.write_text(json.dumps(d, indent=2), encoding="utf-8")


# ---------------------------------------------------------------------------
# Corruption 3: CRC32 metadata corrupted
# ---------------------------------------------------------------------------
def corrupt_crc32(root):
    p = root / ZIP_MANIFEST_NAME
    d = json.loads(p.read_text(encoding="utf-8"))
    first = d["entries"][0]
    first["Crc32"] = "deadbeef"
    p.write_text(json.dumps(d, indent=2), encoding="utf-8")


# ---------------------------------------------------------------------------
# Corruption 4: path metadata corrupted
# ---------------------------------------------------------------------------
def corrupt_path(root):
    p = root / ZIP_MANIFEST_NAME
    d = json.loads(p.read_text(encoding="utf-8"))
    first = d["entries"][0]
    first["Path"] = "nonexistent/path.md"
    p.write_text(json.dumps(d, indent=2), encoding="utf-8")


# ---------------------------------------------------------------------------
# Corruption 5: manifest entry counts corrupted
# ---------------------------------------------------------------------------
def corrupt_counts(root):
    p = root / ZIP_MANIFEST_NAME
    d = json.loads(p.read_text(encoding="utf-8"))
    d["payload_entry_count"] = 432
    d["entry_count"] = 434
    p.write_text(json.dumps(d, indent=2), encoding="utf-8")


# ---------------------------------------------------------------------------
# Corruption 6: excluded-manifest definitions corrupted (manifests added to inventory)
# ---------------------------------------------------------------------------
def corrupt_excluded(root):
    p = root / SHA256_MANIFEST_NAME
    d = json.loads(p.read_text(encoding="utf-8"))
    d["excluded_manifests"] = []  # no longer excluded -> would self-reference
    p.write_text(json.dumps(d, indent=2), encoding="utf-8")


def main():
    root = PACKAGE_ROOT
    print(f"Package root: {root}")
    if not VERIFY_SCRIPT.exists():
        print(f"ERROR: verifier not found: {VERIFY_SCRIPT}")
        sys.exit(1)
    if not (root / ZIP_NAME).exists():
        print(f"ERROR: ZIP not found: {root / ZIP_NAME}")
        sys.exit(1)

    # Baseline: verifier should PASS on the clean package.
    print("\n=== Baseline: clean package ===")
    rc, out = run_verifier(root)
    if rc == 0:
        print("  Baseline PASSED (rc=0) as expected")
    else:
        print(f"  Baseline FAILED (rc={rc}) — cannot run corruption tests reliably")
        print(out[:2000])
        sys.exit(1)

    test("SHA-256 metadata corrupted", corrupt_sha256)
    test("size metadata corrupted", corrupt_size)
    test("CRC32 metadata corrupted", corrupt_crc32)
    test("path metadata corrupted", corrupt_path)
    test("manifest entry counts corrupted", corrupt_counts)
    test("excluded-manifest definitions corrupted", corrupt_excluded)

    print("\n" + "=" * 60)
    print("CORRUPTION REJECTION SUMMARY")
    print("=" * 60)
    all_rejected = True
    for label, rejected, err in results:
        status = "REJECTED (OK)" if rejected else "ACCEPTED (DEFECT)"
        print(f"  {label}: {status}" + (f" — {err}" if err else ""))
        if not rejected:
            all_rejected = False

    if all_rejected:
        print("\nALL CORRUPTION TYPES DETECTED: verifier rejects corrupted metadata.")
        sys.exit(0)
    else:
        print("\nDEFECT: verifier failed to detect at least one corruption type.")
        sys.exit(1)


if __name__ == "__main__":
    main()
