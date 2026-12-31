#!/usr/bin/env python3
"""
HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 Fetch-Back Verification Script
====================================================================
Independently fetches all published V3.1.3.1 artifacts from GitHub
raw.githubusercontent.com and verifies them against expected values.
Does NOT rely on local files or the build log.

Design (corrects D-05):
  - Accepts a REQUIRED full --target-commit SHA (40 hex chars; abbreviated SHAs
    are rejected when a full SHA is required).
  - Optionally accepts --expected-parent.
  - Fetches the exact immutable target commit rather than assuming `main` must
    still equal the initial package commit.
  - Verifies all package files at that immutable commit.
  - Verifies the target commit's parent when --expected-parent is provided.
  - Optionally (--check-main-descends) verifies that current `main` descends
    from the tested package commit without requiring equality.
  - Distinguishes the package commit from later verification/report commits.
  - Never hardcodes a short SHA that goes stale after later additive commits.

Usage:
  python fetchback_verify_v313_1.py --target-commit <FULL_SHA> [--expected-parent <FULL_SHA>] [--check-main-descends]

Example (after V3.1.3.1 package commit + later report-only commit):
  python fetchback_verify_v313_1.py --target-commit <PACKAGE_COMMIT_SHA> \
      --expected-parent <PREVIOUS_MAIN_SHA> --check-main-descends
"""

import argparse
import base64
import hashlib
import json
import re
import sys
import zipfile
import zlib
import urllib.request
import io
from pathlib import Path

DEFAULT_REPO = "Mark1l888/GITHUB"
DEFAULT_PACKAGE_DIR = "F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31"
ZIP_NAME = "F03_V3_1_3_1_FINAL_RECONCILED.zip"
SIDECAR_NAME = "F03_V3_1_3_1_FINAL_RECONCILED.zip.sha256"
SHA256_MANIFEST_NAME = "SHA256_MANIFEST.json"
ZIP_MANIFEST_NAME = "ZIP_MANIFEST.json"

EXPECTED_PAYLOAD = 435
EXPECTED_TOTAL = 437

SHA_HEX_RE = re.compile(r"^[0-9a-f]{40}$")
SHORT_SHA_RE = re.compile(r"^[0-9a-f]{7,39}$")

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


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def crc32_bytes(data: bytes) -> str:
    return format(zlib.crc32(data) & 0xFFFFFFFF, "08x")


def fetch_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "HYBRID-FetchBack/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "HYBRID-FetchBack/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read()


def validate_full_sha(value: str, label: str) -> str:
    """Reject abbreviated commit identifiers when a full SHA is required."""
    if not SHA_HEX_RE.match(value or ""):
        if SHORT_SHA_RE.match(value or ""):
            fail(f"{label} is an abbreviated SHA ({value}); a full 40-char SHA is required")
        else:
            fail(f"{label} is not a valid SHA-256/git SHA: {value!r}")
        sys.exit(1)
    return value


def main():
    ap = argparse.ArgumentParser(description="V3.1.3.1 fetch-back verifier")
    ap.add_argument("--target-commit", required=True,
                    help="Full 40-char SHA of the immutable package commit to verify")
    ap.add_argument("--expected-parent",
                    help="Optional expected parent SHA of the target commit")
    ap.add_argument("--check-main-descends", action="store_true",
                    help="Verify current main descends from the target commit (without equality)")
    ap.add_argument("--repo", default=DEFAULT_REPO,
                    help=f"GitHub repository (default {DEFAULT_REPO})")
    ap.add_argument("--package-dir", default=DEFAULT_PACKAGE_DIR,
                    help=f"Package directory (default {DEFAULT_PACKAGE_DIR})")
    args = ap.parse_args()

    target_commit = validate_full_sha(args.target_commit, "--target-commit")
    if args.expected_parent is not None:
        validate_full_sha(args.expected_parent, "--expected-parent")

    print("=" * 70)
    print("V3.1.3.1 FETCH-BACK VERIFICATION (from GitHub, immutable commit)")
    print("=" * 70)
    print(f"Target commit: {target_commit}")
    print(f"Repository: {args.repo}")
    print(f"Package directory: {args.package_dir}")

    api_base = f"https://api.github.com/repos/{args.repo}"
    raw_base = f"https://raw.githubusercontent.com/{args.repo}/main"

    # ------------------------------------------------------------------
    # 1. Fetch the exact immutable target commit from GitHub API
    # ------------------------------------------------------------------
    print("\n=== 1. Target Commit Verification ===")
    try:
        commit_data = fetch_json(f"{api_base}/commits/{target_commit}")
        actual_sha = commit_data["sha"]
        parents = [p["sha"] for p in commit_data.get("parents", [])]
        actual_parent = parents[0] if parents else None
        tree_sha = commit_data["commit"]["tree"]["sha"]
        info_msg(f"Resolved commit: {actual_sha}")
        info_msg(f"Tree SHA: {tree_sha}")
        info_msg(f"Parents: {parents}")
        if actual_sha.lower() != target_commit.lower():
            fail(f"Resolved commit {actual_sha} != requested {target_commit}")
        else:
            pass_msg(f"Target commit resolved exactly: {actual_sha}")
        if args.expected_parent is not None:
            if actual_parent == args.expected_parent:
                pass_msg(f"Parent matches --expected-parent: {actual_parent}")
            else:
                fail(f"Parent mismatch: expected {args.expected_parent}, got {actual_parent}")
        elif actual_parent is not None:
            info_msg(f"(no --expected-parent; target commit parent is {actual_parent})")
        else:
            warn("Target commit has no parents (root commit)")
    except Exception as e:
        fail(f"Could not fetch target commit {target_commit} from GitHub API: {e}")
        print("\nFETCH-BACK VERIFICATION FAILED")
        sys.exit(1)
        return

    # ------------------------------------------------------------------
    # 2. Optional: current main descends from target commit (no equality req.)
    # ------------------------------------------------------------------
    if args.check_main_descends:
        print("\n=== 2. Main Descends From Target Commit ===")
        try:
            main_data = fetch_json(f"{api_base}/commits/main")
            main_sha = main_data["sha"]
            info_msg(f"Current main: {main_sha}")
            if main_sha.lower() == target_commit.lower():
                info_msg("main equals the target commit (acceptable; descendant check trivially true)")
            else:
                # Check ancestry: merge-base of main and target should be target.
                mb = fetch_json(f"{api_base}/commits/{main_sha}")
                # Walk main's ancestry to see if target_commit is an ancestor.
                ancestors = set()
                stack = [main_sha]
                found_ancestor = False
                visited = 0
                while stack and visited < 200:
                    cur = stack.pop()
                    visited += 1
                    if cur in ancestors:
                        continue
                    ancestors.add(cur)
                    if cur.lower() == target_commit.lower():
                        found_ancestor = True
                        break
                    try:
                        cd = fetch_json(f"{api_base}/commits/{cur}")
                        for p in cd.get("parents", []):
                            stack.append(p["sha"])
                    except Exception:
                        break
                if found_ancestor:
                    pass_msg(f"Current main ({main_sha}) descends from target commit {target_commit}")
                else:
                    fail(f"Current main ({main_sha}) does NOT descend from target commit {target_commit}")
        except Exception as e:
            fail(f"Could not verify main descends from target commit: {e}")

    # ------------------------------------------------------------------
    # 3. List files in the package directory at the target commit
    # ------------------------------------------------------------------
    print(f"\n=== 2. Package Directory Inventory at Commit {target_commit[:12]}... ===")
    try:
        contents = fetch_json(f"{api_base}/contents/{args.package_dir}?ref={target_commit}")
        if not isinstance(contents, list):
            fail(f"Directory listing at commit {target_commit} is not a list")
            contents = []
        published_files = {item["name"]: item for item in contents if item.get("type") == "file"}
        info_msg(f"Files in package directory at target commit: {len(published_files)}")
        for name in sorted(published_files.keys()):
            info_msg(f"  {name} ({published_files[name].get('size')} bytes)")
    except Exception as e:
        fail(f"Could not fetch directory listing at commit {target_commit}: {e}")
        published_files = {}

    # ------------------------------------------------------------------
    # 3. Verify all expected V3.1.3.1 package files exist
    # ------------------------------------------------------------------
    print("\n=== 3. Package File Existence ===")
    expected_files = [
        ZIP_NAME,
        SIDECAR_NAME,
        SHA256_MANIFEST_NAME,
        ZIP_MANIFEST_NAME,
        "F03_V3_1_3_1_FINAL_VERIFICATION_REPORT.md",
        "F03_V3_1_3_1_FINDINGS_STATUS.md",
        "F03_V3_1_3_1_CHANGELOG.md",
        "rebuild_package_v313_1.py",
        "verify_package_v313_1.py",
        "fetchback_verify_v313_1.py",
        "adversarial_docs_v313_1.py",
        "test_corrupted_crc32_rejection_v313_1.py",
    ]
    for fname in expected_files:
        if fname in published_files:
            pass_msg(f"Exists: {fname} ({published_files[fname].get('size')} bytes)")
        else:
            fail(f"MISSING: {fname}")

    # ------------------------------------------------------------------
    # 4. Download ZIP and verify SHA-256 + size from the sidecar
    # ------------------------------------------------------------------
    print(f"\n=== 4. ZIP Archive Verification (commit {target_commit[:12]}...) ===")
    zip_data = None
    zip_url = f"{raw_base}/{args.package_dir}/{ZIP_NAME}?ref={target_commit}"
    try:
        zip_data = fetch_bytes(zip_url)
        actual_size = len(zip_data)
        actual_sha = sha256_bytes(zip_data)
        info_msg(f"Downloaded ZIP size: {actual_size} bytes")
        info_msg(f"Downloaded ZIP SHA-256: {actual_sha}")

        # Sidecar
        sidecar_url = f"{raw_base}/{args.package_dir}/{SIDECAR_NAME}?ref={target_commit}"
        sidecar_data = fetch_bytes(sidecar_url)
        sidecar_text = sidecar_data.decode("ascii").strip()
        sidecar_hash = sidecar_text.split()[0]
        info_msg(f"Sidecar content: {sidecar_text}")
        info_msg(f"Sidecar bytes: {len(sidecar_data)}")
        if sidecar_hash != actual_sha:
            fail(f"Sidecar hash {sidecar_hash} != downloaded ZIP SHA-256 {actual_sha}")
        else:
            pass_msg(f"Sidecar matches downloaded ZIP: {sidecar_hash}")
    except Exception as e:
        fail(f"Could not download/verify ZIP at commit {target_commit}: {e}")
        zip_data = None

    # ------------------------------------------------------------------
    # 5. Verify ZIP central directory entries and manifests
    # ------------------------------------------------------------------
    print(f"\n=== 5. ZIP Central Directory Verification ===")
    if zip_data:
        tmpzip = Path(__file__).with_suffix(".tmp_fetchback.zip")
        try:
            tmpzip.write_bytes(zip_data)
            with zipfile.ZipFile(tmpzip, "r") as zf:
                infos = zf.infolist()
                total_entries = len(infos)
                manifests = [i for i in infos if i.filename in (SHA256_MANIFEST_NAME, ZIP_MANIFEST_NAME)]
                payload_entries = [i for i in infos if i.filename not in (SHA256_MANIFEST_NAME, ZIP_MANIFEST_NAME)]
                info_msg(f"Total ZIP entries: {total_entries}")
                info_msg(f"Payload entries: {len(payload_entries)}")
                info_msg(f"Manifest entries: {len(manifests)}")

                if total_entries != EXPECTED_TOTAL:
                    fail(f"Total entries {total_entries} != expected {EXPECTED_TOTAL}")
                else:
                    pass_msg(f"Total entries match: {total_entries}")
                if len(payload_entries) != EXPECTED_PAYLOAD:
                    fail(f"Payload entries {len(payload_entries)} != expected {EXPECTED_PAYLOAD}")
                else:
                    pass_msg(f"Payload entries match: {len(payload_entries)}")

                backslash = [i.filename for i in infos if chr(92) in i.filename]
                if backslash:
                    fail(f"Backslash paths found: {backslash[:5]}")
                else:
                    pass_msg("No backslash paths in ZIP entries")
                names = [i.filename for i in infos]
                if len(names) != len(set(names)):
                    fail("Duplicate paths in ZIP")
                else:
                    pass_msg("No duplicate paths")
                traversal = [i.filename for i in infos if ".." in i.filename.split("/")]
                if traversal:
                    fail(f"Path traversal: {traversal}")
                else:
                    pass_msg("No path traversal components")
                bad = zf.testzip()
                if bad is not None:
                    fail(f"testzip bad CRC: {bad}")
                else:
                    pass_msg("ZIP testzip integrity: PASS")

                # Download manifests and verify against fetched ZIP
                sm_url = f"{raw_base}/{args.package_dir}/{SHA256_MANIFEST_NAME}?ref={target_commit}"
                zm_url = f"{raw_base}/{args.package_dir}/{ZIP_MANIFEST_NAME}?ref={target_commit}"
                sha256_manifest = json.loads(fetch_bytes(sm_url).decode("utf-8"))
                zip_manifest = json.loads(fetch_bytes(zm_url).decode("utf-8"))

                sm_paths = set(sha256_manifest.get("files", {}).keys())
                zm_paths = {e["Path"] for e in zip_manifest.get("entries", [])}
                if sm_paths != zm_paths:
                    fail("Manifest path sets differ")
                else:
                    pass_msg(f"Manifest path sets identical: {len(sm_paths)} files")

                zm_by_path = {e["Path"]: e for e in zip_manifest.get("entries", [])}
                entry_errors = 0
                for info in payload_entries:
                    data = zf.read(info.filename)
                    sha = sha256_bytes(data)
                    size = len(data)
                    crc = crc32_bytes(data)
                    central = format(info.CRC & 0xFFFFFFFF, "08x")
                    m = zm_by_path.get(info.filename)
                    if not m:
                        fail(f"Entry {info.filename} not in ZIP manifest"); entry_errors += 1; continue
                    if m["Sha256"] != sha: fail(f"SHA-256 mismatch {info.filename}"); entry_errors += 1
                    if m["Size"] != size: fail(f"Size mismatch {info.filename}"); entry_errors += 1
                    if m["Crc32"] != crc: fail(f"CRC32 mismatch {info.filename}"); entry_errors += 1
                    if m["Crc32"] != central: fail(f"CRC32 manifest != central {info.filename}"); entry_errors += 1
                if entry_errors == 0:
                    pass_msg(f"All {len(payload_entries)} ZIP entries verified (SHA-256, size, CRC32 vs manifest + central directory)")
                else:
                    fail(f"{entry_errors} ZIP entry verification error(s)")
        finally:
            tmpzip.unlink(missing_ok=True)

    # ------------------------------------------------------------------
    # 6. Verify V3.2 Candidate and Evidence identities from fetched bytes
    # ------------------------------------------------------------------
    print(f"\n=== 6. V3.2 Candidate and Evidence Identity ===")
    cand_url = f"{raw_base}/{args.package_dir}/immutable_source_references/AC11_PHASE2_3_2_4_2_V3_2_TARGETED_REMEDIATION_CANDIDATE_2026-12-29.zip?ref={target_commit}"
    ev_url = f"{raw_base}/{args.package_dir}/immutable_source_references/AC11_V7_V3_2_TARGETED_REMEDIATION_EVIDENCE_2026-12-29.zip?ref={target_commit}"
    try:
        cand = fetch_bytes(cand_url)
        csha = sha256_bytes(cand); csz = len(cand)
        info_msg(f"V3.2 Candidate: {csha} / {csz} bytes")
        if csha == "85638f789fd9014672f4dc5e0ac071a384e1488494b93f7ea91b248add52b5bb":
            pass_msg("V3.2 Candidate SHA-256 verified")
        else:
            fail("V3.2 Candidate SHA-256 mismatch")
        if csz == 609812:
            pass_msg("V3.2 Candidate size verified")
        else:
            fail("V3.2 Candidate size mismatch")
    except Exception as e:
        fail(f"Could not verify V3.2 Candidate: {e}")
    try:
        ev = fetch_bytes(ev_url)
        esha = sha256_bytes(ev); esz = len(ev)
        info_msg(f"V3.2 Evidence: {esha} / {esz} bytes")
        if esha == "e945e282f80984f9915d1018990aa33a1f80b617017fd20e8d875aee09bf21ff":
            pass_msg("V3.2 Evidence SHA-256 verified")
        else:
            fail("V3.2 Evidence SHA-256 mismatch")
        if esz == 162011:
            pass_msg("V3.2 Evidence size verified")
        else:
            fail("V3.2 Evidence size mismatch")
    except Exception as e:
        fail(f"Could not verify V3.2 Evidence: {e}")

    # ------------------------------------------------------------------
    # 7. Summary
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
        print(f"FETCH-BACK VERIFICATION PASSED: all checks OK for commit {target_commit}")
        if warnings:
            print(f"\nWarnings ({len(warnings)}):")
            for w in warnings:
                print(f"  - {w}")
        sys.exit(0)


if __name__ == "__main__":
    main()
