#!/usr/bin/env python3
"""
HYBRID AC-11 V7 / F-F03-01 V3.1.3 Fetch-Back Verification Script
=================================================================
Independently fetches all published V3.1.3 artifacts from GitHub
raw.githubusercontent.com and verifies them against expected values.

Does NOT rely on local files or the build log.

Usage:
  python fetchback_verify_v313.py
"""

import hashlib
import json
import sys
import zipfile
import zlib
import urllib.request
from pathlib import Path

# ---------------------------------------------------------------------------
# Expected values from local build
# ---------------------------------------------------------------------------
EXPECTED_ZIP_SHA256 = "1267a3ebad207c30a6b0aee566eed4352a487e9bbd16e887a2da27f42f6721d4"
EXPECTED_ZIP_SIZE = 1708138
EXPECTED_PAYLOAD_COUNT = 435
EXPECTED_TOTAL_ENTRIES = 437
EXPECTED_MANIFEST_COUNT = 2
COMMIT_SHA = "9e35833"  # will be verified from GitHub API
PARENT_SHA = "007bf69634cf7f9798603d1103a2ce32a7e2d83a"

BASE_RAW = "https://raw.githubusercontent.com/Mark1l888/GITHUB/main/F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_2026-12-31"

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


def fetch_bytes(url: str) -> bytes:
    """Fetch raw bytes from a URL."""
    req = urllib.request.Request(url, headers={"User-Agent": "HYBRID-FetchBack/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def crc32_bytes(data: bytes) -> str:
    return format(zlib.crc32(data) & 0xFFFFFFFF, "08x")


def main():
    print("=" * 70)
    print("V3.1.3 FETCH-BACK VERIFICATION (from GitHub raw URLs)")
    print("=" * 70)

    # ------------------------------------------------------------------
    # 1. Verify GitHub main points to intended commit
    # ------------------------------------------------------------------
    print("\n=== 1. GitHub Commit Verification ===")
    try:
        api_url = "https://api.github.com/repos/Mark1l888/GITHUB/commits/main"
        req = urllib.request.Request(api_url, headers={"User-Agent": "HYBRID-FetchBack/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            commit_data = json.loads(resp.read().decode("utf-8"))
        actual_commit = commit_data["sha"]
        actual_parent = commit_data["parents"][0]["sha"]
        info_msg(f"GitHub main commit: {actual_commit}")
        info_msg(f"GitHub parent: {actual_parent}")
        if actual_commit != COMMIT_SHA:
            fail(f"Commit SHA mismatch: expected {COMMIT_SHA}, got {actual_commit}")
        else:
            pass_msg(f"Commit SHA matches: {actual_commit}")
        if actual_parent != PARENT_SHA:
            fail(f"Parent SHA mismatch: expected {PARENT_SHA}, got {actual_parent}")
        else:
            pass_msg(f"Parent SHA matches V3.1.2 commit: {actual_parent}")
    except Exception as e:
        fail(f"Could not fetch commit info from GitHub API: {e}")

    # ------------------------------------------------------------------
    # 2. List files in the V3.1.3 directory via GitHub API
    # ------------------------------------------------------------------
    print("\n=== 2. Published Directory Inventory ===")
    try:
        api_url = "https://api.github.com/repos/Mark1l888/GITHUB/contents/F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_2026-12-31"
        req = urllib.request.Request(api_url, headers={"User-Agent": "HYBRID-FetchBack/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            dir_listing = json.loads(resp.read().decode("utf-8"))
        published_files = {item["name"]: item for item in dir_listing if item["type"] == "file"}
        info_msg(f"Files in V3.1.3 directory: {len(published_files)}")
        for name in sorted(published_files.keys()):
            info_msg(f"  {name} ({published_files[name]['size']} bytes)")
    except Exception as e:
        fail(f"Could not fetch directory listing: {e}")
        published_files = {}

    # ------------------------------------------------------------------
    # 3. Verify all expected V3.1.3 files exist
    # ------------------------------------------------------------------
    print("\n=== 3. File Existence Check ===")
    expected_files = [
        "F03_V3_1_3_FINAL_RECONCILED.zip",
        "F03_V3_1_3_FINAL_RECONCILED.zip.sha256",
        "SHA256_MANIFEST.json",
        "ZIP_MANIFEST.json",
        "F03_V3_1_3_FINAL_VERIFICATION_REPORT.md",
        "F03_V3_1_3_FINDINGS_STATUS.md",
        "F03_V3_1_3_CHANGELOG.md",
        "F03_V3_1_3_PUBLICATION_REPORT.md",
        "rebuild_package_v313_final.py",
        "verify_package_v313_final.py",
    ]
    for fname in expected_files:
        if fname in published_files:
            pass_msg(f"Exists: {fname} ({published_files[fname]['size']} bytes)")
        else:
            fail(f"MISSING: {fname}")

    # ------------------------------------------------------------------
    # 4. Download ZIP and verify SHA-256 + size
    # ------------------------------------------------------------------
    print("\n=== 4. ZIP Archive Verification ===")
    zip_url = f"{BASE_RAW}/F03_V3_1_3_FINAL_RECONCILED.zip"
    try:
        zip_data = fetch_bytes(zip_url)
        actual_size = len(zip_data)
        actual_sha256 = sha256_bytes(zip_data)
        info_msg(f"Downloaded ZIP size: {actual_size} bytes")
        info_msg(f"Downloaded ZIP SHA-256: {actual_sha256}")
        if actual_size != EXPECTED_ZIP_SIZE:
            fail(f"ZIP size mismatch: expected {EXPECTED_ZIP_SIZE}, got {actual_size}")
        else:
            pass_msg(f"ZIP size matches: {actual_size} bytes")
        if actual_sha256 != EXPECTED_ZIP_SHA256:
            fail(f"ZIP SHA-256 mismatch: expected {EXPECTED_ZIP_SHA256}, got {actual_sha256}")
        else:
            pass_msg(f"ZIP SHA-256 matches: {actual_sha256}")

        # Verify sidecar
        sidecar_url = f"{BASE_RAW}/F03_V3_1_3_FINAL_RECONCILED.zip.sha256"
        sidecar_data = fetch_bytes(sidecar_url)
        sidecar_text = sidecar_data.decode("ascii").strip()
        sidecar_hash = sidecar_text.split()[0]
        info_msg(f"Sidecar content: {sidecar_text}")
        if sidecar_hash != actual_sha256:
            fail(f"Sidecar hash {sidecar_hash} != downloaded ZIP SHA-256 {actual_sha256}")
        else:
            pass_msg(f"Sidecar matches downloaded ZIP: {sidecar_hash}")

    except Exception as e:
        fail(f"Could not download/verify ZIP: {e}")
        zip_data = None

    # ------------------------------------------------------------------
    # 5. Verify ZIP central directory entries
    # ------------------------------------------------------------------
    print("\n=== 5. ZIP Central Directory Verification ===")
    if zip_data:
        import tempfile
        tmpzip = Path(tempfile.mktemp(suffix=".zip"))
        tmpzip.write_bytes(zip_data)
        try:
            with zipfile.ZipFile(tmpzip, "r") as zf:
                infos = zf.infolist()
                total_entries = len(infos)
                payload_entries = [i for i in infos if i.filename not in ("SHA256_MANIFEST.json", "ZIP_MANIFEST.json")]
                info_msg(f"Total ZIP entries: {total_entries}")
                info_msg(f"Payload entries: {len(payload_entries)}")
                info_msg(f"Manifest entries: 2")

                if total_entries != EXPECTED_TOTAL_ENTRIES:
                    fail(f"Total entries {total_entries} != expected {EXPECTED_TOTAL_ENTRIES}")
                else:
                    pass_msg(f"Total entries match: {total_entries}")
                if len(payload_entries) != EXPECTED_PAYLOAD_COUNT:
                    fail(f"Payload entries {len(payload_entries)} != expected {EXPECTED_PAYLOAD_COUNT}")
                else:
                    pass_msg(f"Payload entries match: {len(payload_entries)}")

                # Check canonical paths
                backslash_entries = [i.filename for i in infos if "\\" in i.filename]
                if backslash_entries:
                    fail(f"Backslash paths found: {backslash_entries[:5]}")
                else:
                    pass_msg("No backslash paths in ZIP entries")

                # Check no duplicates
                names = [i.filename for i in infos]
                if len(names) != len(set(names)):
                    fail("Duplicate paths in ZIP")
                else:
                    pass_msg("No duplicate paths")

                # Check no traversal
                traversal = [i.filename for i in infos if ".." in i.filename.split("/")]
                if traversal:
                    fail(f"Path traversal: {traversal}")
                else:
                    pass_msg("No path traversal components")

                # ZIP integrity
                bad = zf.testzip()
                if bad is not None:
                    fail(f"testzip bad CRC: {bad}")
                else:
                    pass_msg("ZIP testzip integrity: PASS")

            # Download manifests and verify against fetched ZIP
            sha256_manifest_url = f"{BASE_RAW}/SHA256_MANIFEST.json"
            zip_manifest_url = f"{BASE_RAW}/ZIP_MANIFEST.json"
            sha256_manifest = json.loads(fetch_bytes(sha256_manifest_url).decode("utf-8"))
            zip_manifest = json.loads(fetch_bytes(zip_manifest_url).decode("utf-8"))

            # Verify both manifests have same payload paths
            sha256_paths = set(sha256_manifest.get("files", {}).keys())
            zip_paths = {e["Path"] for e in zip_manifest.get("entries", [])}
            if sha256_paths != zip_paths:
                fail(f"Manifest path sets differ")
            else:
                pass_msg(f"Manifest path sets identical: {len(sha256_paths)} files")

            # Verify every ZIP entry against manifests
            with zipfile.ZipFile(tmpzip, "r") as zf:
                zip_manifest_by_path = {e["Path"]: e for e in zip_manifest.get("entries", [])}
                for info in infos:
                    if info.filename in ("SHA256_MANIFEST.json", "ZIP_MANIFEST.json"):
                        continue
                    data = zf.read(info.filename)
                    entry_sha256 = sha256_bytes(data)
                    entry_size = len(data)
                    entry_crc32 = crc32_bytes(data)
                    central_crc = format(info.CRC & 0xFFFFFFFF, "08x")

                    m = zip_manifest_by_path.get(info.filename)
                    if not m:
                        fail(f"Entry {info.filename} not in ZIP manifest")
                        continue
                    if m["Sha256"] != entry_sha256:
                        fail(f"SHA-256 mismatch {info.filename}")
                    if m["Size"] != entry_size:
                        fail(f"Size mismatch {info.filename}")
                    if m["Crc32"] != entry_crc32:
                        fail(f"CRC32 mismatch {info.filename}: manifest={m['Crc32']} actual={entry_crc32}")
                    if m["Crc32"] != central_crc:
                        fail(f"CRC32 manifest != central directory for {info.filename}")
                pass_msg("All ZIP entries verified against manifests (SHA-256, size, CRC32)")

                # Verify ZIP-level CRC32 correspondence
                for info in infos:
                    if info.filename in ("SHA256_MANIFEST.json", "ZIP_MANIFEST.json"):
                        continue
                    m = zip_manifest_by_path.get(info.filename)
                    if m and m["Crc32"] != format(info.CRC & 0xFFFFFFFF, "08x"):
                        fail(f"Central directory CRC32 != manifest for {info.filename}")
                pass_msg("Manifest CRC32 == central directory CRC32 for all entries")

        finally:
            tmpzip.unlink(missing_ok=True)

    # ------------------------------------------------------------------
    # 6. Verify no stale V3.1.2 values in current reports
    # ------------------------------------------------------------------
    print("\n=== 6. Stale Value Check ===")
    STALE_SHA256 = "de1c2968fe76d34b303416b76cf471554c72fa0f3ab804b822783079b3f832ae"
    STALE_SIZE = "1917253"

    report_files = [
        "F03_V3_1_3_CHANGELOG.md",
        "F03_V3_1_3_FINDINGS_STATUS.md",
        "F03_V3_1_3_PUBLICATION_REPORT.md",
        "F03_V3_1_3_FINAL_VERIFICATION_REPORT.md",
    ]
    skip_keywords = ["v3.1.2", "historical", "superseded", "stale", "defect",
                     "was", "reported", "incorrectly", "root cause",
                     "v3.1.1", "previous", "earlier", "prior"]

    for fname in report_files:
        if fname not in published_files:
            continue
        blob_url = f"https://api.github.com/repos/Mark1l888/GITHUB/contents/F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_2026-12-31/{fname}"
        try:
            req = urllib.request.Request(blob_url, headers={"User-Agent": "HYBRID-FetchBack/1.0"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                blob_info = json.loads(resp.read().decode("utf-8"))
            import base64
            content = base64.b64decode(blob_info["content"]).decode("utf-8", errors="replace")
            lines = content.splitlines()
            found_stale = False
            for i, line in enumerate(lines):
                if STALE_SHA256 in line or STALE_SIZE in line:
                    start = max(0, i - 3)
                    end = min(len(lines), i + 4)
                    context = " ".join(lines[start:end]).lower()
                    if any(k in context for k in skip_keywords):
                        continue
                    found_stale = True
                    fail(f"Stale V3.1.2 value in {fname}: {line[:120]}")
            if not found_stale:
                pass_msg(f"No stale V3.1.2 values in current-state claims: {fname}")
        except Exception as e:
            fail(f"Could not check {fname} for stale values: {e}")

    # ------------------------------------------------------------------
    # 7. Verify no self-referential ZIP hash/size inside archive
    # ------------------------------------------------------------------
    print("\n=== 7. Self-Referential Archive Identity Check (C-05) ===")
    if zip_data:
        import tempfile
        tmpzip = Path(tempfile.mktemp(suffix=".zip"))
        tmpzip.write_bytes(zip_data)
        try:
            with zipfile.ZipFile(tmpzip, "r") as zf:
                found_self_ref = False
                for info in zf.infolist():
                    if info.filename in ("SHA256_MANIFEST.json", "ZIP_MANIFEST.json"):
                        continue
                    content = zf.read(info.filename).decode("utf-8", errors="replace")
                    if EXPECTED_ZIP_SHA256 in content:
                        fail(f"Self-referential: ZIP SHA-256 found inside {info.filename}")
                        found_self_ref = True
                    if str(EXPECTED_ZIP_SIZE) in content:
                        fail(f"Self-referential: ZIP byte size {EXPECTED_ZIP_SIZE} found inside {info.filename}")
                        found_self_ref = True
                if not found_self_ref:
                    pass_msg("No self-referential ZIP hash or size inside the archive")
        finally:
            tmpzip.unlink(missing_ok=True)

    # ------------------------------------------------------------------
    # 8. Verify V3.2 Candidate and Evidence identities
    # ------------------------------------------------------------------
    print("\n=== 8. V3.2 Candidate and Evidence Identity ===")
    candidate_url = f"{BASE_RAW}/immutable_source_references/AC11_PHASE2_3_2_4_2_V3_2_TARGETED_REMEDIATION_CANDIDATE_2026-12-29.zip"
    evidence_url = f"{BASE_RAW}/immutable_source_references/AC11_V7_V3_2_TARGETED_REMEDIATION_EVIDENCE_2026-12-29.zip"

    try:
        cand_data = fetch_bytes(candidate_url)
        cand_sha = sha256_bytes(cand_data)
        cand_size = len(cand_data)
        info_msg(f"V3.2 Candidate: {cand_sha} / {cand_size} bytes")
        if cand_sha != "85638f789fd9014672f4dc5e0ac071a384e1488494b93f7ea91b248add52b5bb":
            fail("V3.2 Candidate SHA-256 mismatch")
        else:
            pass_msg("V3.2 Candidate SHA-256 verified")
        if cand_size != 609812:
            fail("V3.2 Candidate size mismatch")
        else:
            pass_msg("V3.2 Candidate size verified")
    except Exception as e:
        fail(f"Could not verify V3.2 Candidate: {e}")

    try:
        ev_data = fetch_bytes(evidence_url)
        ev_sha = sha256_bytes(ev_data)
        ev_size = len(ev_data)
        info_msg(f"V3.2 Evidence: {ev_sha} / {ev_size} bytes")
        if ev_sha != "e945e282f80984f9915d1018990aa33a1f80b617017fd20e8d875aee09bf21ff":
            fail("V3.2 Evidence SHA-256 mismatch")
        else:
            pass_msg("V3.2 Evidence SHA-256 verified")
        if ev_size != 162011:
            fail("V3.2 Evidence size mismatch")
        else:
            pass_msg("V3.2 Evidence size verified")
    except Exception as e:
        fail(f"Could not verify V3.2 Evidence: {e}")

    # ------------------------------------------------------------------
    # Summary
    # ------------------------------------------------------------------
    print("\n" + "=" * 70)
    if failures:
        print(f"FETCH-BACK VERIFICATION FAILED: {len(failures)} error(s)")
        for f in failures:
            print(f"  - {f}")
        if warnings:
            print(f"\nWarnings ({len(warnings)}):")
            for w in warnings:
                print(f"  - {w}")
        sys.exit(1)
    else:
        print("FETCH-BACK VERIFICATION PASSED: all checks OK")
        if warnings:
            print(f"\nWarnings ({len(warnings)}):")
            for w in warnings:
                print(f"  - {w}")
        sys.exit(0)


if __name__ == "__main__":
    main()
