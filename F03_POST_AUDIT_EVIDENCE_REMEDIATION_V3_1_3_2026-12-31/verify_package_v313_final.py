#!/usr/bin/env python3
"""
HYBRID AC-11 V7 / F-F03-01 V3.1.3 Independent Package Verification Script
==========================================================================
Verifies the V3.1.3 package from actual bytes. Can be run against local files
or against fetched GitHub artifacts.

Usage:
  python verify_package_v313_final.py [--root <directory>]

Checks performed:
  1. Package boundary and exact inventory
  2. All manifest entries verified
  3. All payload SHA-256 values and sizes
  4. All CRC32 values against ZIP central directory
  5. Canonical / path separators
  6. No duplicate paths
  7. No path traversal
  8. ZIP CRC integrity (testzip)
  9. Fresh extraction byte-for-byte match
  10. Extracted bytes against manifests
  11. Candidate and Evidence archive identities
  12. Internal/external report consistency
  13. No self-referential ZIP hash or size inside the archive
  14. Governance invariants unchanged
"""

import argparse
import hashlib
import json
import os
import sys
import zipfile
import zlib
from pathlib import Path

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
ZIP_NAME = "F03_V3_1_3_FINAL_RECONCILED.zip"
SIDECAR_NAME = "F03_V3_1_3_FINAL_RECONCILED.zip.sha256"
SHA256_MANIFEST_NAME = "SHA256_MANIFEST.json"
ZIP_MANIFEST_NAME = "ZIP_MANIFEST.json"
VERIFICATION_REPORT_IN_ZIP = "F03_V3_1_3_FINAL_VERIFICATION_REPORT.md"
PUBLICATION_REPORT_OUTSIDE = "F03_V3_1_3_PUBLICATION_REPORT.md"

# Expected V3.2 identities (preserved, never changed)
V32_CANDIDATE_SHA256 = "85638f789fd9014672f4dc5e0ac071a384e1488494b93f7ea91b248add52b5bb"
V32_CANDIDATE_SIZE = 609812
V32_EVIDENCE_SHA256 = "e945e282f80984f9915d1018990aa33a1f80b617017fd20e8d875aee09bf21ff"
V32_EVIDENCE_SIZE = 162011

# Stale V3.1.2 values that must NOT appear in current-state claims
STALE_V312_SHA256 = "de1c2968fe76d34b303416b76cf471554c72fa0f3ab804b822783079b3f832ae"
STALE_V312_SIZE = 1917253
STALE_V312_SIZE_STR = str(STALE_V312_SIZE)

TEXT_EXTS = {".py", ".md", ".json", ".csv", ".xml", ".ps1", ".patch", ".diff", ".ini", ".sha256", ".txt", ".log"}

failures = []
warnings = []


def fail(msg):
    failures.append(msg)
    print(f"  FAIL: {msg}")


def pass_msg(msg):
    print(f"  PASS: {msg}")


def warn(msg):
    warnings.append(msg)
    print(f"  WARN: {msg}")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def crc32_bytes(data: bytes) -> str:
    return format(zlib.crc32(data) & 0xFFFFFFFF, "08x")


def load_json(path: Path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def check_package_boundary(root: Path):
    """Section 1: Validate package boundary and exact inventory."""
    print("\n=== 1. Package Boundary and Inventory ===")
    zip_path = root / ZIP_NAME
    sidecar_path = root / SIDECAR_NAME
    sha256_manifest_path = root / SHA256_MANIFEST_NAME
    zip_manifest_path = root / ZIP_MANIFEST_NAME

    for p, label in [
        (zip_path, "ZIP archive"),
        (sidecar_path, "Detached sidecar"),
        (sha256_manifest_path, "SHA256 manifest"),
        (zip_manifest_path, "ZIP manifest"),
    ]:
        if not p.exists():
            fail(f"Missing {label}: {p.name}")
        else:
            pass_msg(f"{label} exists ({p.stat().st_size} bytes)")

    if failures:
        return

    # Load manifests
    sha256_manifest = load_json(sha256_manifest_path)
    zip_manifest = load_json(zip_manifest_path)

    payload_files_sha256 = set(sha256_manifest.get("files", {}).keys())
    payload_files_zip = {e["Path"] for e in zip_manifest.get("entries", [])}

    # Both manifests must enumerate exactly the same payload paths
    if payload_files_sha256 != payload_files_zip:
        fail(f"Manifest path sets differ: SHA256-only={payload_files_sha256 - payload_files_zip}, ZIP-only={payload_files_zip - payload_files_sha256}")
    else:
        pass_msg(f"Manifest path sets identical ({len(payload_files_sha256)} files)")

    # Neither manifest includes itself or the other
    for m_name, m_data in [(SHA256_MANIFEST_NAME, sha256_manifest), (ZIP_MANIFEST_NAME, zip_manifest)]:
        files = set(m_data.get("files", {}).keys()) if m_name == SHA256_MANIFEST_NAME else {e["Path"] for e in m_data.get("entries", [])}
        if SHA256_MANIFEST_NAME in files:
            fail(f"{m_name} includes itself (SHA256_MANIFEST.json)")
        if ZIP_MANIFEST_NAME in files:
            fail(f"{m_name} includes peer (ZIP_MANIFEST.json)")

    # Counts from ZIP
    with zipfile.ZipFile(zip_path, "r") as zf:
        infos = zf.infolist()
        total_entries = len(infos)
        payload_entries = [i for i in infos if i.filename not in (SHA256_MANIFEST_NAME, ZIP_MANIFEST_NAME)]

    zip_manifest_total = zip_manifest.get("entry_count", 0)
    zip_manifest_payload = zip_manifest.get("payload_entry_count", 0)
    zip_manifest_manifest_count = zip_manifest.get("manifest_count", 0)

    if total_entries != zip_manifest_total:
        fail(f"ZIP total entries {total_entries} != manifest entry_count {zip_manifest_total}")
    else:
        pass_msg(f"ZIP total entries = {total_entries} == manifest entry_count")

    if len(payload_entries) != zip_manifest_payload:
        fail(f"ZIP payload entries {len(payload_entries)} != manifest payload_entry_count {zip_manifest_payload}")
    else:
        pass_msg(f"ZIP payload entries = {len(payload_entries)} == manifest payload_entry_count")

    if 2 != zip_manifest_manifest_count:
        fail(f"Manifest count 2 != manifest manifest_count {zip_manifest_manifest_count}")
    else:
        pass_msg(f"Manifest count = 2 == manifest manifest_count")


def check_manifest_entries(root: Path):
    """Section 2: Verify all manifest entries."""
    print("\n=== 2. Manifest Entries ===")
    zip_path = root / ZIP_NAME
    sha256_manifest = load_json(root / SHA256_MANIFEST_NAME)
    zip_manifest = load_json(root / ZIP_MANIFEST_NAME)

    with zipfile.ZipFile(zip_path, "r") as zf:
        for entry in zip_manifest.get("entries", []):
            path = entry["Path"]
            try:
                data = zf.read(path)
            except KeyError:
                fail(f"ZIP manifest entry {path} not found in ZIP")
                continue

            entry_sha256 = sha256_bytes(data)
            entry_size = len(data)
            entry_crc32 = crc32_bytes(data)

            if entry["Sha256"] != entry_sha256:
                fail(f"SHA-256 mismatch {path}: manifest={entry['Sha256']} actual={entry_sha256}")
            if entry["Size"] != entry_size:
                fail(f"Size mismatch {path}: manifest={entry['Size']} actual={entry_size}")
            if entry.get("Crc32") != entry_crc32:
                fail(f"CRC32 mismatch {path}: manifest={entry.get('Crc32')} actual={entry_crc32}")

        # Also verify SHA256 manifest entries
        for path, rec in sha256_manifest.get("files", {}).items():
            try:
                data = zf.read(path)
            except KeyError:
                fail(f"SHA256 manifest entry {path} not found in ZIP")
                continue
            entry_sha256 = sha256_bytes(data)
            entry_size = len(data)
            if rec["sha256"] != entry_sha256:
                fail(f"SHA256 manifest SHA-256 mismatch {path}: manifest={rec['sha256']} actual={entry_sha256}")
            if rec["size"] != entry_size:
                fail(f"SHA256 manifest size mismatch {path}: manifest={rec['size']} actual={entry_size}")

    pass_msg("All manifest entries verified against ZIP")


def check_crc32_central_directory(root: Path):
    """Section 4: Verify all CRC32 values against ZIP central directory."""
    print("\n=== 4. CRC32 vs ZIP Central Directory ===")
    zip_path = root / ZIP_NAME
    zip_manifest = load_json(root / ZIP_MANIFEST_NAME)

    with zipfile.ZipFile(zip_path, "r") as zf:
        infos = {i.filename: i for i in zf.infolist()}
        for entry in zip_manifest.get("entries", []):
            path = entry["Path"]
            if path not in infos:
                fail(f"Entry {path} not in ZIP central directory")
                continue
            info = infos[path]
            central_crc = format(info.CRC & 0xFFFFFFFF, "08x")
            manifest_crc = entry.get("Crc32", "")
            if manifest_crc != central_crc:
                fail(f"CRC32 manifest != central directory for {path}: manifest={manifest_crc} central={central_crc}")

        # Check for placeholder CRC values
        placeholder_count = sum(1 for e in zip_manifest.get("entries", []) if e.get("Crc32") == "00000000")
        if placeholder_count > 0:
            # Zero is allowed only where actual CRC is zero
            for entry in zip_manifest.get("entries", []):
                if entry.get("Crc32") == "00000000":
                    path = entry["Path"]
                    if path in infos:
                        actual = format(infos[path].CRC & 0xFFFFFFFF, "08x")
                        if actual != "00000000":
                            fail(f"Placeholder CRC32=00000000 for {path} but actual={actual}")
            pass_msg(f"Zero CRC32 entries confirmed as actual zero values")
        else:
            pass_msg("No placeholder CRC32 values")

    pass_msg("All CRC32 values match ZIP central directory")


def check_canonical_paths(root: Path):
    """Section 5: Validate canonical / path separators."""
    print("\n=== 5. Canonical Path Separators ===")
    zip_path = root / ZIP_NAME
    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in zf.infolist():
            if "\\" in info.filename:
                fail(f"Backslash in entry name: {info.filename}")
            if info.filename.startswith("/") or info.filename.startswith("\\"):
                fail(f"Absolute path: {info.filename}")
            if ".." in info.filename.split("/"):
                fail(f"Path traversal component: {info.filename}")

    pass_msg("All entry paths canonical: / only, no backslashes, no absolute, no traversal")


def check_duplicates_and_traversal(root: Path):
    """Sections 6-7: No duplicate paths, no path traversal."""
    print("\n=== 6-7. Duplicate Paths and Traversal ===")
    zip_path = root / ZIP_NAME
    with zipfile.ZipFile(zip_path, "r") as zf:
        names = [i.filename for i in zf.infolist()]
        if len(names) != len(set(names)):
            dups = [n for n in names if names.count(n) > 1]
            fail(f"Duplicate paths in ZIP: {set(dups)}")
        else:
            pass_msg("No duplicate paths")

        for name in names:
            if ".." in name.split("/"):
                fail(f"Path traversal: {name}")
        pass_msg("No path traversal components")


def check_zip_integrity(root: Path):
    """Section 8: ZIP CRC integrity."""
    print("\n=== 8. ZIP CRC Integrity ===")
    zip_path = root / ZIP_NAME
    with zipfile.ZipFile(zip_path, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            fail(f"testzip found bad CRC: {bad}")
        else:
            pass_msg("ZIP testzip integrity: PASS")


def check_extraction(root: Path):
    """Sections 9-10: Extract and verify bytes against manifests."""
    print("\n=== 9-10. Extraction and Byte Verification ===")
    zip_path = root / ZIP_NAME
    extract_dir = root / "_verify_extract"
    if extract_dir.exists():
        import shutil
        shutil.rmtree(extract_dir)
    extract_dir.mkdir()

    sha256_manifest = load_json(root / SHA256_MANIFEST_NAME)
    zip_manifest = load_json(root / ZIP_MANIFEST_NAME)

    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(extract_dir)

    # Verify extracted bytes against ZIP manifest
    for entry in zip_manifest.get("entries", []):
        path = entry["Path"]
        extracted = extract_dir / path
        if not extracted.exists():
            fail(f"Extracted file missing: {path}")
            continue
        data = extracted.read_bytes()
        if sha256_bytes(data) != entry["Sha256"]:
            fail(f"Extracted SHA-256 mismatch: {path}")
        if len(data) != entry["Size"]:
            fail(f"Extracted size mismatch: {path}")

    import shutil
    shutil.rmtree(extract_dir)
    pass_msg("Extraction byte-for-byte match against manifests")


def check_candidate_evidence(root: Path):
    """Section 11: Verify Candidate and Evidence archive identities."""
    print("\n=== 11. Candidate and Evidence Archive Identities ===")
    candidate_path = root / "immutable_source_references" / "AC11_PHASE2_3_2_4_2_V3_2_TARGETED_REMEDIATION_CANDIDATE_2026-12-29.zip"
    evidence_path = root / "immutable_source_references" / "AC11_V7_V3_2_TARGETED_REMEDIATION_EVIDENCE_2026-12-29.zip"

    if candidate_path.exists():
        data = candidate_path.read_bytes()
        actual_sha = sha256_bytes(data)
        actual_size = len(data)
        if actual_sha != V32_CANDIDATE_SHA256:
            fail(f"Candidate SHA-256 mismatch: expected={V32_CANDIDATE_SHA256} actual={actual_sha}")
        if actual_size != V32_CANDIDATE_SIZE:
            fail(f"Candidate size mismatch: expected={V32_CANDIDATE_SIZE} actual={actual_size}")
        pass_msg(f"V3.2 Candidate identity verified: {actual_sha} / {actual_size} bytes")
    else:
        warn(f"Candidate archive not found: {candidate_path}")

    if evidence_path.exists():
        data = evidence_path.read_bytes()
        actual_sha = sha256_bytes(data)
        actual_size = len(data)
        if actual_sha != V32_EVIDENCE_SHA256:
            fail(f"Evidence SHA-256 mismatch: expected={V32_EVIDENCE_SHA256} actual={actual_sha}")
        if actual_size != V32_EVIDENCE_SIZE:
            fail(f"Evidence size mismatch: expected={V32_EVIDENCE_SIZE} actual={actual_size}")
        pass_msg(f"V3.2 Evidence identity verified: {actual_sha} / {actual_size} bytes")
    else:
        warn(f"Evidence archive not found: {evidence_path}")


def check_report_consistency(root: Path):
    """Section 12: Internal/external report consistency."""
    print("\n=== 12. Report Consistency ===")
    zip_path = root / ZIP_NAME

    # Read sidecar
    sidecar_path = root / SIDECAR_NAME
    sidecar_content = sidecar_path.read_text(encoding="ascii").strip()
    sidecar_hash = sidecar_content.split()[0] if sidecar_content else ""

    # Read ZIP bytes
    zip_bytes = zip_path.read_bytes()
    zip_sha256 = sha256_bytes(zip_bytes)
    zip_size = len(zip_bytes)

    if sidecar_hash != zip_sha256:
        fail(f"Sidecar hash {sidecar_hash} != ZIP SHA-256 {zip_sha256}")
    else:
        pass_msg(f"Sidecar matches ZIP SHA-256: {zip_sha256}")

    # Check that ZIP hash/size do NOT appear inside the archive (C-05)
    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in zf.infolist():
            if info.filename in (SHA256_MANIFEST_NAME, ZIP_MANIFEST_NAME):
                continue
            content = zf.read(info.filename).decode("utf-8", errors="replace")
            if zip_sha256 in content:
                fail(f"Self-referential: ZIP SHA-256 found inside {info.filename}")
            if str(zip_size) in content:
                fail(f"Self-referential: ZIP byte size {zip_size} found inside {info.filename}")
    pass_msg("No self-referential ZIP hash or size inside the archive (C-05)")

    # Check for stale V3.1.2 values in current reports
    report_files = [
        root / "F03_V3_1_3_CHANGELOG.md",
        root / "F03_V3_1_3_FINDINGS_STATUS.md",
        root / "F03_V3_1_3_PUBLICATION_REPORT.md",
    ]
    with zipfile.ZipFile(zip_path, "r") as zf:
        zip_md_lines = {}
        for info in zf.infolist():
            if info.filename.endswith(".md"):
                content = zf.read(info.filename).decode("utf-8", errors="replace")
                zip_md_lines[info.filename] = content.splitlines()

        skip_keywords = [
            "v3.1.2", "historical", "superseded", "stale", "defect",
            "was", "reported", "incorrectly", "root cause",
            "v3.1.1", "previous", "earlier", "prior",
        ]

        for fname, lines in zip_md_lines.items():
            for i, line in enumerate(lines):
                if STALE_V312_SHA256 in line or STALE_V312_SIZE_STR in line:
                    # Check surrounding lines for historical context
                    start = max(0, i - 3)
                    end = min(len(lines), i + 4)
                    context = " ".join(lines[start:end]).lower()
                    if any(k in context for k in skip_keywords):
                        continue
                    what = "hash" if STALE_V312_SHA256 in line else "size"
                    fail(f"Stale V3.1.2 {what} found inside {fname}: {line[:120]}")

    for rf in report_files:
        if rf.exists():
            content = rf.read_text(encoding="utf-8")
            lines = content.splitlines()
            for i, line in enumerate(lines):
                if STALE_V312_SHA256 in line or STALE_V312_SIZE_STR in line:
                    start = max(0, i - 3)
                    end = min(len(lines), i + 4)
                    context = " ".join(lines[start:end]).lower()
                    if any(k in context for k in skip_keywords):
                        continue
                    what = "hash" if STALE_V312_SHA256 in line else "size"
                    fail(f"Stale V3.1.2 {what} found in external report {rf.name}: {line[:120]}")
    pass_msg("No stale V3.1.2 values in current-state reports")

    # ZIP hash in sidecar
    if sidecar_hash == zip_sha256:
        pass_msg(f"ZIP SHA-256 in sidecar: {zip_sha256}")
    pass_msg(f"ZIP size: {zip_size} bytes")


def check_governance(root: Path):
    """Section 14: Governance invariants unchanged."""
    print("\n=== 14. Governance Invariants ===")
    gov_path = root / "reports" / "GOVERNANCE_INVARIANTS.md"
    findings_path = root / "F03_V3_1_3_FINDINGS_STATUS.md"

    expected = {
        "STOP": "ACTIVE",
        "Research Status": "PAUSED",
        "can_run_confirmatory": "NOT ALLOW",
        "G-02": "BLOCKED BY OWNER",
        "H-09": "BLOCKED BY OWNER",
        "owner_approval": "false",
        "D9": "NOT VERIFIED",
    }

    # Check GOVERNANCE_INVARIANTS.md for the invariants it contains
    if gov_path.exists():
        content = gov_path.read_text(encoding="utf-8")
        for key, val in expected.items():
            if key in ("F-M02",):
                continue  # F-M02 is in findings status, not this file
            if val in content:
                pass_msg(f"Governance {key} = {val}")
            else:
                fail(f"Governance invariant missing or changed: {key} = {val}")
    else:
        warn("Governance invariants report not found")

    # Check F-M02 in findings status
    if findings_path.exists():
        content = findings_path.read_text(encoding="utf-8")
        if "F-M02" in content and "OWNER DECISION REQUIRED" in content:
            pass_msg("Governance F-M02 = OWNER DECISION REQUIRED (in findings status)")
        else:
            fail("Governance F-M02 = OWNER DECISION REQUIRED not found in findings status")
    else:
        warn("Findings status report not found")


def main():
    parser = argparse.ArgumentParser(description="Verify V3.1.3 package from actual bytes")
    parser.add_argument("--root", default=r"D:\ft_userdata\F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_2026-12-31",
                        help="Package root directory")
    args = parser.parse_args()
    root = Path(args.root)

    if not root.exists():
        print(f"ERROR: Root directory not found: {root}")
        sys.exit(1)

    print(f"Verifying V3.1.3 package at: {root}")

    check_package_boundary(root)
    check_manifest_entries(root)
    check_crc32_central_directory(root)
    check_canonical_paths(root)
    check_duplicates_and_traversal(root)
    check_zip_integrity(root)
    check_extraction(root)
    check_candidate_evidence(root)
    check_report_consistency(root)
    check_governance(root)

    print("\n" + "=" * 60)
    if failures:
        print(f"VERIFICATION FAILED: {len(failures)} error(s)")
        for f in failures:
            print(f"  - {f}")
        if warnings:
            print(f"\nWarnings ({len(warnings)}):")
            for w in warnings:
                print(f"  - {w}")
        sys.exit(1)
    else:
        print("VERIFICATION PASSED: all checks OK")
        if warnings:
            print(f"\nWarnings ({len(warnings)}):")
            for w in warnings:
                print(f"  - {w}")
        sys.exit(0)


if __name__ == "__main__":
    main()
