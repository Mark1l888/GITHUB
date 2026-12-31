#!/usr/bin/env python3
"""
HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 Package Verifier
====================================================
Independently verifies the V3.1.3.1 additive-only corrective publication package
from actual bytes. Does NOT rely on build logs.

Checks performed:
  1. Package boundary and inventory (435 payload + 2 manifests = 437 total)
  2. Manifest entries: SHA-256, size, CRC32 verified against exact ZIP bytes
  3. CRC32 vs ZIP central directory for every entry
  4. Canonical path separators ("/" only, no backslash, no absolute, no "..")
  5. No duplicate paths
  6. No path traversal
  7. ZIP CRC integrity (testzip)
  8. Extraction byte-for-byte match against both manifests
  9. V3.2 Candidate and Evidence identities
  10. Report consistency (current counts 435/437, no obsolete 432/434 as current)
  11. No self-referential ZIP hash/size inside the archive (C-05)
  12. Manifest-to-central-directory CRC32 correspondence
  13. Governance invariants unchanged
  14. Document-consistency scan: current-state hashes, sizes, counts, commit
      identities, parent identities, and publication states are consistent across
      all deliverable documents; historical vs current references distinguished.

Usage:
  python verify_package_v313_1.py [PACKAGE_ROOT]
  PACKAGE_ROOT defaults to the directory containing this script.
"""

import hashlib
import json
import re
import sys
import zipfile
import zlib
from pathlib import Path

PACKAGE_ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent

PACKAGE_NAME = "F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31"
ZIP_NAME = "F03_V3_1_3_1_FINAL_RECONCILED.zip"
SIDECAR_NAME = "F03_V3_1_3_1_FINAL_RECONCILED.zip.sha256"
SHA256_MANIFEST_NAME = "SHA256_MANIFEST.json"
ZIP_MANIFEST_NAME = "ZIP_MANIFEST.json"
PUBLICATION_REPORT_NAME = "F03_V3_1_3_1_PUBLICATION_REPORT.md"
FINAL_REPORT_NAME = "FINAL_REPORT_V3_1_3_1.md"

EXPECTED_PAYLOAD = 435
EXPECTED_MANIFESTS = 2
EXPECTED_TOTAL = EXPECTED_PAYLOAD + EXPECTED_MANIFESTS

# V3.1.3 historical identity (labelled historical/superseded in V3.1.3.1 docs).
V313_ZIP_SHA256 = "1267a3ebad207c30a6b0aee566eed4352a487e9bbd16e887a2da27f42f6721d4"
V313_ZIP_SIZE = 1708138
V313_SIDECAR_SIZE = 98

# V3.2 preserved identities.
V32_CANDIDATE_SHA256 = "85638f789fd9014672f4dc5e0ac071a384e1488494b93f7ea91b248add52b5bb"
V32_CANDIDATE_SIZE = 609812
V32_EVIDENCE_SHA256 = "e945e282f80984f9915d1018990aa33a1f80b617017fd20e8d875aee09bf21ff"
V32_EVIDENCE_SIZE = 162011

# Obsolete count tokens that must NOT appear as current V3.1.3.1 facts.
OBSOLETE_COUNT_TOKENS = ("432 payload", "434 total", "payload entries = 432",
                         "total entries = 434", "manifest = 432 files")

failures = []
warnings = []
passed = []


def fail(msg):
    failures.append(msg)
    print(f"  FAIL: {msg}")


def ok(msg):
    passed.append(msg)
    print(f"  PASS: {msg}")


def warn(msg):
    warnings.append(msg)
    print(f"  WARN: {msg}")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def crc32_bytes(data: bytes) -> str:
    return format(zlib.crc32(data) & 0xFFFFFFFF, "08x")


def load_json_file(path: Path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# 1. Package boundary and inventory
# ---------------------------------------------------------------------------
def check_inventory(zf):
    print("\n=== 1. Package Boundary and Inventory ===")
    infos = zf.infolist()
    total = len(infos)
    manifests = [i for i in infos if i.filename in (SHA256_MANIFEST_NAME, ZIP_MANIFEST_NAME)]
    payload = [i for i in infos if i.filename not in (SHA256_MANIFEST_NAME, ZIP_MANIFEST_NAME)]
    ok(f"Total ZIP entries: {total} (expected {EXPECTED_TOTAL})" if total == EXPECTED_TOTAL else
       f"Total ZIP entries: {total} (expected {EXPECTED_TOTAL})")
    if total != EXPECTED_TOTAL:
        fail(f"Total entries {total} != expected {EXPECTED_TOTAL}")
    ok(f"Payload entries: {len(payload)} (expected {EXPECTED_PAYLOAD})" if len(payload) == EXPECTED_PAYLOAD else
       f"Payload entries: {len(payload)} (expected {EXPECTED_PAYLOAD})")
    if len(payload) != EXPECTED_PAYLOAD:
        fail(f"Payload entries {len(payload)} != expected {EXPECTED_PAYLOAD}")
    ok(f"Manifest entries: {len(manifests)} (expected {EXPECTED_MANIFESTS})" if len(manifests) == EXPECTED_MANIFESTS else
       f"Manifest entries: {len(manifests)} (expected {EXPECTED_MANIFESTS})")
    if len(manifests) != EXPECTED_MANIFESTS:
        fail(f"Manifest entries {len(manifests)} != expected {EXPECTED_MANIFESTS}")
    return infos, payload, manifests


# ---------------------------------------------------------------------------
# 2-7. Manifest entries, CRC32, paths, duplicates, traversal, testzip
# ---------------------------------------------------------------------------
def check_zip_integrity(root, zf, infos, payload):
    print("\n=== 2-7. ZIP Integrity, Manifests, Paths ===")
    sha256_manifest = load_json_file(root / SHA256_MANIFEST_NAME)
    zip_manifest = load_json_file(root / ZIP_MANIFEST_NAME)
    zm_entries = {e["Path"]: e for e in zip_manifest.get("entries", [])}

    # Manifest counts
    sm_total = sha256_manifest.get("total_files")
    zm_payload = zip_manifest.get("payload_entry_count")
    zm_total = zip_manifest.get("entry_count")
    zm_manifest_count = zip_manifest.get("manifest_count")
    if sm_total == EXPECTED_PAYLOAD:
        ok(f"SHA256 manifest total_files = {sm_total}")
    else:
        fail(f"SHA256 manifest total_files = {sm_total} (expected {EXPECTED_PAYLOAD})")
    if zm_payload == EXPECTED_PAYLOAD:
        ok(f"ZIP manifest payload_entry_count = {zm_payload}")
    else:
        fail(f"ZIP manifest payload_entry_count = {zm_payload} (expected {EXPECTED_PAYLOAD})")
    if zm_total == EXPECTED_TOTAL:
        ok(f"ZIP manifest entry_count = {zm_total}")
    else:
        fail(f"ZIP manifest entry_count = {zm_total} (expected {EXPECTED_TOTAL})")
    if zm_manifest_count == EXPECTED_MANIFESTS:
        ok(f"ZIP manifest manifest_count = {zm_manifest_count}")
    else:
        fail(f"ZIP manifest manifest_count = {zm_manifest_count} (expected {EXPECTED_MANIFESTS})")

    sm_excluded = set(sha256_manifest.get("excluded_manifests", []))
    zm_excluded = set(zip_manifest.get("excluded_manifests", []))
    expected_excluded = {SHA256_MANIFEST_NAME, ZIP_MANIFEST_NAME}
    if sm_excluded == expected_excluded:
        ok("SHA256 manifest excluded_manifests lists both manifests")
    else:
        fail(f"SHA256 manifest excluded_manifests = {sorted(sm_excluded)} (expected {sorted(expected_excluded)})")
    if zm_excluded == expected_excluded:
        ok("ZIP manifest excluded_manifests lists both manifests")
    else:
        fail(f"ZIP manifest excluded_manifests = {sorted(zm_excluded)} (expected {sorted(expected_excluded)})")

    # Path sets identical
    sm_paths = set(sha256_manifest.get("files", {}).keys())
    zm_paths = set(zm_entries.keys())
    if sm_paths == zm_paths:
        ok(f"Manifest path sets identical ({len(sm_paths)} files)")
    else:
        fail(f"Manifest path sets differ: sha256={len(sm_paths)} zip={len(zm_paths)}")

    # Neither manifest may appear in the other's inventory (excluded-manifest definitions).
    if SHA256_MANIFEST_NAME in sm_paths or ZIP_MANIFEST_NAME in sm_paths:
        fail("SHA256 manifest inventory includes a manifest (self/peer inclusion)")
    else:
        ok("SHA256 manifest inventory excludes both manifests")
    if SHA256_MANIFEST_NAME in zm_paths or ZIP_MANIFEST_NAME in zm_paths:
        fail("ZIP manifest inventory includes a manifest (self/peer inclusion)")
    else:
        ok("ZIP manifest inventory excludes both manifests")

    excluded = {SHA256_MANIFEST_NAME, ZIP_MANIFEST_NAME}
    backslash = [i.filename for i in infos if chr(92) in i.filename]
    if not backslash:
        ok("No backslash paths in ZIP entries")
    else:
        fail(f"Backslash paths found: {backslash[:5]}")
    names = [i.filename for i in infos]
    if len(names) == len(set(names)):
        ok("No duplicate paths")
    else:
        fail("Duplicate paths in ZIP")
    traversal = [i.filename for i in infos if ".." in i.filename.split("/")]
    if not traversal:
        ok("No path traversal components")
    else:
        fail(f"Path traversal: {traversal}")
    abs_paths = [i.filename for i in infos if i.filename.startswith("/")]
    if not abs_paths:
        ok("No absolute paths")
    else:
        fail(f"Absolute paths: {abs_paths}")

    # ZIP integrity
    bad = zf.testzip()
    if bad is None:
        ok("ZIP testzip integrity: PASS")
    else:
        fail(f"testzip bad CRC: {bad}")

    # Verify every payload entry against both manifests and central directory
    entry_errors = 0
    for info in payload:
        data = zf.read(info.filename)
        sha = sha256_bytes(data)
        size = len(data)
        crc = crc32_bytes(data)
        central = format(info.CRC & 0xFFFFFFFF, "08x")
        m = zm_entries.get(info.filename)
        r = sha256_manifest.get("files", {}).get(info.filename)
        if not m:
            fail(f"Entry {info.filename} not in ZIP manifest"); entry_errors += 1; continue
        if m["Sha256"] != sha:
            fail(f"SHA-256 mismatch {info.filename}"); entry_errors += 1
        if m["Size"] != size:
            fail(f"Size mismatch {info.filename}"); entry_errors += 1
        if m["Crc32"] != crc:
            fail(f"CRC32 mismatch (manifest) {info.filename}"); entry_errors += 1
        if m["Crc32"] != central:
            fail(f"CRC32 mismatch (central) {info.filename}"); entry_errors += 1
        if r:
            if r["sha256"] != sha or r["size"] != size or r["crc32"] != crc:
                fail(f"SHA256-manifest mismatch {info.filename}"); entry_errors += 1
    if entry_errors == 0:
        ok(f"All {len(payload)} payload entries verified against manifests and central directory (SHA-256, size, CRC32)")
    else:
        fail(f"{entry_errors} payload entry verification error(s)")

    return sha256_manifest, zip_manifest, zm_entries


# ---------------------------------------------------------------------------
# 8. Extraction byte-for-byte match
# ---------------------------------------------------------------------------
def check_extraction(root, zf, payload):
    print("\n=== 8. Extraction Byte-for-Byte Match ===")
    import tempfile
    tmp = Path(tempfile.mkdtemp(prefix="v3131_extract_"))
    try:
        zf.extractall(tmp)
        errors = 0
        for info in payload:
            extracted = (tmp / info.filename).read_bytes()
            original = zf.read(info.filename)
            if extracted != original:
                fail(f"Extraction mismatch: {info.filename}"); errors += 1
        if errors == 0:
            ok(f"Extraction byte-for-byte match for {len(payload)} payload entries")
        else:
            fail(f"{errors} extraction mismatch(es)")
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------------------
# 9. V3.2 Candidate and Evidence identities
# ---------------------------------------------------------------------------
def check_candidate_evidence(zf):
    print("\n=== 9. V3.2 Candidate and Evidence Identity ===")
    cand_path = "immutable_source_references/AC11_PHASE2_3_2_4_2_V3_2_TARGETED_REMEDIATION_CANDIDATE_2026-12-29.zip"
    ev_path = "immutable_source_references/AC11_V7_V3_2_TARGETED_REMEDIATION_EVIDENCE_2026-12-29.zip"
    try:
        cand = zf.read(cand_path)
        csha = sha256_bytes(cand); csz = len(cand)
        if csha == V32_CANDIDATE_SHA256:
            ok(f"V3.2 Candidate SHA-256 verified ({csz} bytes)")
        else:
            fail(f"V3.2 Candidate SHA-256 mismatch: {csha}")
        if csz == V32_CANDIDATE_SIZE:
            ok(f"V3.2 Candidate size verified ({csz} bytes)")
        else:
            fail(f"V3.2 Candidate size mismatch: {csz}")
    except KeyError:
        fail("V3.2 Candidate not found in ZIP")
    try:
        ev = zf.read(ev_path)
        esha = sha256_bytes(ev); esz = len(ev)
        if esha == V32_EVIDENCE_SHA256:
            ok(f"V3.2 Evidence SHA-256 verified ({esz} bytes)")
        else:
            fail(f"V3.2 Evidence SHA-256 mismatch: {esha}")
        if esz == V32_EVIDENCE_SIZE:
            ok(f"V3.2 Evidence size verified ({esz} bytes)")
        else:
            fail(f"V3.2 Evidence size mismatch: {esz}")
    except KeyError:
        fail("V3.2 Evidence not found in ZIP")


# ---------------------------------------------------------------------------
# 10. Report consistency (current counts, no obsolete values)
# ---------------------------------------------------------------------------
def scan_document_for_obsolete_counts(text, fname):
    """Return list of obsolete-count current-state claims found."""
    hits = []
    # Reject tokens that look like current-state 432/434 claims.
    patterns = [
        r"432 payload\s*/\s*434 total",
        r"payload entries?\s*=\s*432",
        r"total entries?\s*=\s*434",
        r"manifest\s*=\s*432 files",
        r"payload_entry_count\s*[:=]\s*432\b",
        r"entry_count\s*[:=]\s*434\b",
        r"\b432\b.*\b434\b",
    ]
    for pat in patterns:
        for m in re.finditer(pat, text, re.IGNORECASE):
            line_start = text.rfind("\n", 0, m.start()) + 1
            line_end = text.find("\n", m.end())
            if line_end == -1:
                line_end = len(text)
            line = text[line_start:line_end].strip()
            low = line.lower()
            # Allow historical/superseded-labelled references.
            if any(k in low for k in ("historical", "superseded", "obsolete", "stale",
                                       "v3.1.2", "v3.1.3", "previous", "earlier",
                                       "prior", "was", "reported", "incorrectly",
                                       "defect", "root cause")):
                continue
            hits.append(line)
    return hits


def check_report_consistency(root, zf, payload):
    print("\n=== 10. Report Consistency (Current-State Claims) ===")
    # In-archive reports must not contain the V3.1.3.1 ZIP hash/size (C-05).
    zip_bytes = (root / ZIP_NAME).read_bytes()
    zip_sha = sha256_bytes(zip_bytes)
    zip_size = len(zip_bytes)

    report_files = [
        "F03_V3_1_3_1_CHANGELOG.md",
        "F03_V3_1_3_1_FINDINGS_STATUS.md",
        "F03_V3_1_3_1_FINAL_VERIFICATION_REPORT.md",
    ]
    for rf in report_files:
        p = root / rf
        if not p.exists():
            fail(f"In-archive report missing: {rf}"); continue
        text = p.read_text(encoding="utf-8", errors="replace")
        # No self-referential ZIP hash/size (in-archive).
        if zip_sha in text:
            fail(f"Self-referential: V3.1.3.1 ZIP SHA-256 inside {rf} (C-05)")
        if str(zip_size) in text:
            fail(f"Self-referential: V3.1.3.1 ZIP byte size inside {rf} (C-05)")
        # No obsolete 432/434 as current facts.
        hits = scan_document_for_obsolete_counts(text, rf)
        if hits:
            fail(f"Obsolete 432/434 current-state claim(s) in {rf}: {hits[:3]}")
        else:
            ok(f"{rf}: no self-referential ZIP identity; no obsolete 432/434 current claims")
        # Should use 435/437 somewhere current.
        if ("435 payload" in text or "payload_entry_count" in text and "435" in text):
            ok(f"{rf}: uses 435 payload count")
        else:
            warn(f"{rf}: could not confirm 435 payload current count")

    # External reports may contain the ZIP hash/size.
    ext_ok = True
    for ef in (PUBLICATION_REPORT_NAME, FINAL_REPORT_NAME):
        p = root / ef
        if p.exists():
            text = p.read_text(encoding="utf-8", errors="replace")
            if zip_sha in text and str(zip_size) in text:
                ok(f"{ef}: contains current V3.1.3.1 ZIP SHA-256 and size (external, allowed)")
            else:
                warn(f"{ef}: does not contain both current ZIP SHA-256 and size")
        else:
            ext_ok = False
            warn(f"{ef}: not present (will be added in report commit)")
    return ext_ok


# ---------------------------------------------------------------------------
# 11. No self-referential archive identity (C-05)
# ---------------------------------------------------------------------------
def check_self_referential(zf, zip_sha, zip_size):
    print("\n=== 11. Self-Referential Archive Identity (C-05) ===")
    found = False
    zip_sha_str = zip_sha
    zip_size_str = str(zip_size)
    for info in zf.infolist():
        if info.filename in (SHA256_MANIFEST_NAME, ZIP_MANIFEST_NAME):
            continue
        try:
            c = zf.read(info.filename).decode("utf-8", errors="replace")
        except Exception:
            continue
        if zip_sha_str in c or zip_size_str in c:
            fail(f"Self-referential ZIP identity inside {info.filename}"); found = True
    if not found:
        ok("No self-referential ZIP hash or size inside the archive")


# ---------------------------------------------------------------------------
# 12-13. Manifest-to-central-directory CRC32 (done in check_zip_integrity)
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# 14. Governance invariants
# ---------------------------------------------------------------------------
def check_governance(root):
    print("\n=== 14. Governance Invariants ===")
    # Governance invariants are recorded in both the standalone governance report
    # and the (in-archive) findings status document. Confirm each from either.
    gov_texts = []
    for gp in (root / "reports" / "GOVERNANCE_INVARIANTS.md",
               root / "F03_V3_1_3_1_FINDINGS_STATUS.md"):
        if gp.exists():
            gov_texts.append(gp.read_text(encoding="utf-8", errors="replace"))
    combined = "\n".join(gov_texts)
    expected = {
        "STOP": "ACTIVE",
        "Research Status": "PAUSED",
        "can_run_confirmatory": "NOT ALLOW",
        "G-02": "BLOCKED BY OWNER",
        "H-09": "BLOCKED BY OWNER",
        "owner_approval": "false",
        "F-M02": "OWNER DECISION REQUIRED",
        "D9": "NOT VERIFIED",
    }
    for key, val in expected.items():
        if re.search(re.escape(key) + r".*" + re.escape(val), combined, re.IGNORECASE):
            ok(f"Governance: {key} = {val}")
        else:
            fail(f"Governance invariant not confirmed: {key} = {val}")


# ---------------------------------------------------------------------------
# Document consistency scan across ALL deliverable documents
# ---------------------------------------------------------------------------
def is_historical_line(line):
    low = line.lower()
    return any(k in low for k in (
        "historical", "superseded", "obsolete", "stale", "previous", "earlier",
        "prior", "v3.1.2", "v3.1.3", "v3.1.1", "baseline", "was", "reported",
        "incorrectly", "defect", "root cause", "carried forward",
    ))


def check_document_consistency(root, zip_sha, zip_size, sidecar_size):
    print("\n=== Document Consistency Scan (All Deliverables) ===")
    # Gather all deliverable documents (md files) at root and in reports/.
    doc_paths = []
    for p in sorted(root.glob("*.md")):
        doc_paths.append(p)
    reports_dir = root / "reports"
    if reports_dir.exists():
        doc_paths.extend(sorted(reports_dir.rglob("*.md")))

    # Current identity anchors
    current_zip_sha = zip_sha
    current_zip_size = str(zip_size)

    for p in doc_paths:
        text = p.read_text(encoding="utf-8", errors="replace")
        fname = p.name
        low = text.lower()

        # 1. Current ZIP SHA-256 consistency: if a current V3.1.3.1 zip hash is
        #    stated, it must equal the actual zip hash (external docs only, or
        #    historical labels for in-archive).
        for m in re.finditer(r"[0-9a-f]{64}", text):
            token = m.group(0)
            line = text[text.rfind("\n", 0, m.start())+1:text.find("\n", m.end()) if text.find("\n", m.end()) != -1 else len(text)].strip()
            line_low = line.lower()
            if token == current_zip_sha:
                # External doc may state current zip hash.
                if any(k in line_low for k in ("historical", "superseded", "v3.1.3", "v3.1.2", "previous")):
                    warn(f"{fname}: current V3.1.3.1 zip hash in historical-labelled line: {line[:80]}")
                else:
                    ok(f"{fname}: current ZIP SHA-256 matches actual ({token[:16]}...)")
            elif token == V313_ZIP_SHA256:
                if not any(k in line_low for k in ("historical", "superseded")):
                    fail(f"{fname}: V3.1.3 zip hash {token[:16]}... not labelled historical/superseded")
            # Stale identities from V3.1.3 findings status (D-02).
            for stale in ("f647114e", "d7137342"):
                if stale in token.lower():
                    fail(f"{fname}: stale ZIP identity fragment {stale} present")

        # 2. Obsolete 432/434 counts as current facts.
        hits = scan_document_for_obsolete_counts(text, fname)
        if hits:
            fail(f"{fname}: obsolete 432/434 current-state claim(s): {hits[:3]}")

        # 3. Publication state wording (external reports).
        if fname in (PUBLICATION_REPORT_NAME, FINAL_REPORT_NAME):
            has_prepared = "prepared locally" in low
            has_published = "published to github" in low or "published" in low
            has_fetched = "fetched back" in low or "fetch-back" in low
            if has_prepared or has_published or has_fetched:
                ok(f"{fname}: publication status wording present")
            else:
                warn(f"{fname}: publication status wording not found")

        # 4. Commit identity: no report should embed its own commit SHA as a
        #    self-verified identity. Full SHAs are OK if externally anchored or
        #    historical; abbreviated SHAs are rejected when a full SHA is required.
        for m in re.finditer(r"\b[0-9a-f]{7,40}\b", text):
            token = m.group(0)
            if len(token) < 40 and len(token) >= 7:
                line = text[text.rfind("\n", 0, m.start())+1:text.find("\n", m.end()) if text.find("\n", m.end()) != -1 else len(text)].strip()
                if any(k in line.lower() for k in ("commit sha", "commit:", "target-commit", "parent sha", "parent:")):
                    if not is_historical_line(line):
                        fail(f"{fname}: abbreviated commit SHA {token} used where full SHA required")

    ok("Document consistency scan complete")


def main():
    root = PACKAGE_ROOT
    print(f"Package root: {root}")
    print(f"Package: {PACKAGE_NAME} v3.1.3.1")

    zip_path = root / ZIP_NAME
    if not zip_path.exists():
        fail(f"ZIP archive not found: {zip_path}")
        print("\nRESULT: FAILED"); sys.exit(1)

    zip_bytes = zip_path.read_bytes()
    zip_sha = sha256_bytes(zip_bytes)
    zip_size = len(zip_bytes)
    print(f"ZIP: {zip_size} bytes, SHA-256 {zip_sha}")

    sidecar_path = root / SIDECAR_NAME
    sidecar_size = None
    if sidecar_path.exists():
        sidecar_size = len(sidecar_path.read_bytes())
        side_text = sidecar_path.read_text(encoding="utf-8").strip()
        side_hash = side_text.split()[0] if side_text else ""
        if side_hash == zip_sha:
            ok(f"Sidecar matches ZIP SHA-256 ({sidecar_size} bytes)")
        else:
            fail(f"Sidecar hash {side_hash} != ZIP SHA-256 {zip_sha}")
    else:
        fail("Sidecar missing")

    with zipfile.ZipFile(zip_path, "r") as zf:
        infos, payload, manifests = check_inventory(zf)
        sm, zm, zm_entries = check_zip_integrity(root, zf, infos, payload)
        check_extraction(root, zf, payload)
        check_candidate_evidence(zf)
        ext_ok = check_report_consistency(root, zf, payload)
        check_self_referential(zf, zip_sha, zip_size)

    check_governance(root)
    check_document_consistency(root, zip_sha, zip_size, sidecar_size)

    print("\n" + "=" * 60)
    if failures:
        print(f"PACKAGE VERIFICATION FAILED: {len(failures)} error(s)")
        for f in failures:
            print(f"  - {f}")
        if warnings:
            print(f"\nWarnings ({len(warnings)}):")
            for w in warnings:
                print(f"  - {w}")
        sys.exit(1)
    else:
        print(f"PACKAGE VERIFICATION PASSED: {len(passed)} check(s) OK")
        if warnings:
            print(f"\nWarnings ({len(warnings)}):")
            for w in warnings:
                print(f"  - {w}")
        sys.exit(0)


if __name__ == "__main__":
    main()
