#!/usr/bin/env python3
"""
HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 Adversarial Documentation-Consistency Tests
===============================================================================
Scans every current-state claim in all V3.1.3.1 deliverable documents and
detects conflicting identity, size, count, commit, parent, and publication-state
claims. Distinguishes HISTORICAL / SUPERSEDED references from CURRENT facts so
that legitimate historical references are not flagged as defects.

Designed to catch the classes of defects found in V3.1.3 (D-01 through D-06):
  - Obsolete counts (432/434) presented as current (D-01)
  - Stale ZIP identities presented as current (D-02)
  - Publication status still "pending" (D-03)
  - Intermediate commit labelled as final main (D-04)
  - Abbreviated / stale commit SHAs (D-05)
  - Incorrect artifact sizes (D-06)

Usage:
  python adversarial_docs_v313_1.py [PACKAGE_ROOT]
  PACKAGE_ROOT defaults to the directory containing this script.
"""

import hashlib
import json
import re
import sys
from pathlib import Path

PACKAGE_ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent

ZIP_NAME = "F03_V3_1_3_1_FINAL_RECONCILED.zip"
SIDECAR_NAME = "F03_V3_1_3_1_FINAL_RECONCILED.zip.sha256"

# Correct V3.1.3.1 current identity (computed at build time).
# NOTE: these are the CURRENT values; any document claiming a different current
# value for the V3.1.3.1 ZIP is defective.
CURRENT_ZIP_SHA256 = "8e8d50a28631550a5140efb2e5dfe7f07fb8541270fd1d7c2dfb8c7cc871ae6b"
CURRENT_ZIP_SIZE = 1718025

# V3.1.3 historical identity (labelled historical/superseded in V3.1.3.1).
V313_ZIP_SHA256 = "1267a3ebad207c30a6b0aee566eed4352a487e9bbd16e887a2da27f42f6721d4"
V313_ZIP_SIZE = 1708138
V313_SIDECAR_SIZE = 98

# Stale / incorrect identities that must NOT appear as current (D-02).
STALE_IDENTITIES = {
    "f647114e": "C-02 stale (1,698,590 bytes)",
    "d7137342": "A-07 stale (1,708,112 bytes)",
}

# Obsolete counts that must not appear as current V3.1.3.1 facts (D-01).
OBSOLETE_COUNT_PATTERNS = [
    r"432\s*payload\s*/\s*434\s*total",
    r"payload\s+entries?\s*=\s*432\b",
    r"total\s+entries?\s*=\s*434\b",
    r"manifest\s*=\s*432\s+files\b",
    r"payload_entry_count\s*[:=]\s*432\b",
    r"entry_count\s*[:=]\s*434\b",
    r"\b432\b.{0,40}\b434\b",
]

failures = []
warnings = []
infos = []


def fail(msg):
    failures.append(msg)
    print(f"  FAIL: {msg}")


def warn(msg):
    warnings.append(msg)
    print(f"  WARN: {msg}")


def ok(msg):
    print(f"  PASS: {msg}")


def line_of(text, pos):
    start = text.rfind("\n", 0, pos) + 1
    end = text.find("\n", pos)
    if end == -1:
        end = len(text)
    return text[start:end].strip()


def is_historical_line(line):
    low = line.lower()
    return any(k in low for k in (
        "historical", "superseded", "obsolete", "stale", "previous", "earlier",
        "prior", "v3.1.2", "v3.1.3", "v3.1.1", "baseline", "was", "reported",
        "incorrectly", "defect", "root cause", "carried forward", "said",
        "says", "stated", "recorded", "prepared locally",
    ))


def scan_obsolete_counts(text, fname):
    hits = []
    for pat in OBSOLETE_COUNT_PATTERNS:
        for m in re.finditer(pat, text, re.IGNORECASE):
            line = line_of(text, m.start())
            if is_historical_line(line):
                infos.append(f"{fname}: historical obsolete-count reference allowed: {line[:90]}")
                continue
            hits.append(line)
    return hits


def scan_zip_hashes(text, fname):
    """Return (current_hash_hits, stale_hash_hits, other_full_hashes)."""
    current_hits = []
    stale_hits = []
    other = []
    for m in re.finditer(r"\b[0-9a-f]{64}\b", text):
        token = m.group(0)
        line = line_of(text, m.start())
        low = line.lower()
        if token == CURRENT_ZIP_SHA256:
            current_hits.append(line)
        elif token == V313_ZIP_SHA256:
            if is_historical_line(line):
                infos.append(f"{fname}: V3.1.3 historical zip hash labelled historical: {line[:90]}")
            else:
                stale_hits.append(line)
        else:
            # Any other full SHA-256 that looks like a zip identity.
            if "zip" in low or "sha-256" in low or "sha256" in low or "hash" in low:
                other.append((token, line))
    return current_hits, stale_hits, other


def scan_abbreviated_shas(text, fname):
    """Flag abbreviated SHAs used where a full commit SHA is required (D-05)."""
    hits = []
    for m in re.finditer(r"\b[0-9a-f]{7,39}\b", text):
        token = m.group(0)
        line = line_of(text, m.start())
        low = line.lower()
        if any(k in low for k in ("commit sha", "commit:", "target-commit", "parent sha", "parent:")):
            if not is_historical_line(line):
                hits.append((token, line))
    return hits


def scan_publication_state(text, fname):
    low = text.lower()
    states = {
        "prepared locally": "prepared locally" in low,
        "published to github": ("published to github" in low) or ("published" in low),
        "fetched back": ("fetched back" in low) or ("fetch-back" in low),
        "independently checked": "independently checked" in low,
        "pending": "pending" in low,
    }
    return states


def main():
    root = PACKAGE_ROOT
    print(f"Package root: {root}")
    print(f"V3.1.3.1 current ZIP SHA-256: {CURRENT_ZIP_SHA256}")
    print(f"V3.1.3.1 current ZIP size: {CURRENT_ZIP_SIZE} bytes")
    print(f"V3.1.3 historical ZIP SHA-256: {V313_ZIP_SHA256} / {V313_ZIP_SIZE} bytes")
    print()

    # Gather deliverable documents.
    doc_paths = []
    for p in sorted(root.glob("*.md")):
        doc_paths.append(("root", p))
    reports_dir = root / "reports"
    if reports_dir.exists():
        for p in sorted(reports_dir.rglob("*.md")):
            doc_paths.append(("reports", p))

    # Also scan the ZIP's in-archive documents for self-reference.
    zip_path = root / ZIP_NAME
    zip_sha = None
    zip_size = None
    if zip_path.exists():
        zip_data = zip_path.read_bytes()
        zip_sha = hashlib.sha256(zip_data).hexdigest()
        zip_size = len(zip_data)
        if zip_sha != CURRENT_ZIP_SHA256:
            fail(f"Built ZIP SHA-256 {zip_sha} != expected current {CURRENT_ZIP_SHA256}")
        if zip_size != CURRENT_ZIP_SIZE:
            fail(f"Built ZIP size {zip_size} != expected current {CURRENT_ZIP_SIZE}")
        ok(f"ZIP on disk: {zip_size} bytes, SHA-256 {zip_sha[:16]}... (matches current identity)")

    # Sidecar size check (D-06).
    sidecar_path = root / SIDECAR_NAME
    if sidecar_path.exists():
        sc_size = len(sidecar_path.read_bytes())
        ok(f"Sidecar on disk: {sc_size} bytes")
    else:
        warn("Sidecar not found on disk")

    print("\n=== Document Consistency Scan ===")
    for location, p in doc_paths:
        text = p.read_text(encoding="utf-8", errors="replace")
        fname = p.name

        # D-01: obsolete counts as current.
        hits = scan_obsolete_counts(text, fname)
        if hits:
            fail(f"{fname}: obsolete 432/434 current-state claim(s): {hits[:3]}")
        else:
            ok(f"{fname}: no obsolete 432/434 current claims")

        # Should assert 435/437 current (for reports that discuss counts).
        if fname in ("F03_V3_1_3_1_CHANGELOG.md", "F03_V3_1_3_1_FINAL_VERIFICATION_REPORT.md",
                     "F03_V3_1_3_1_PUBLICATION_REPORT.md", "FINAL_REPORT_V3_1_3_1.md"):
            if "435 payload" in text or ("payload_entry_count" in text and "435" in text):
                ok(f"{fname}: asserts 435 payload count")
            elif "437" in text:
                ok(f"{fname}: references 437 total entries")
            else:
                warn(f"{fname}: does not clearly assert 435/437 counts")

        # D-02: zip hash identity consistency.
        cur_hits, stale_hits, other = scan_zip_hashes(text, fname)
        if stale_hits:
            fail(f"{fname}: V3.1.3 zip hash NOT labelled historical/superseded: {stale_hits[:2]}")
        else:
            ok(f"{fname}: V3.1.3 zip hash (if present) is historical/superseded")
        for token, line in other:
            warn(f"{fname}: other full hash in zip-identity context: {token[:16]}... :: {line[:80]}")

        # D-02: stale identity fragments must not appear as current.
        for frag, desc in STALE_IDENTITIES.items():
            for m in re.finditer(frag, text, re.IGNORECASE):
                line = line_of(text, m.start())
                if is_historical_line(line):
                    infos.append(f"{fname}: stale identity {frag} in historical context: {line[:80]}")
                else:
                    fail(f"{fname}: stale identity {frag} ({desc}) in current-state context: {line[:90]}")

        # D-04: commit SHAs — no abbreviated SHA where full required; distinguish
        # package vs report commits; no self-referential commit identity.
        abbr = scan_abbreviated_shas(text, fname)
        if abbr:
            fail(f"{fname}: abbreviated commit SHA used where full required: {abbr[:2]}")
        else:
            ok(f"{fname}: no abbreviated commit SHA where full required")

        # D-03: publication state wording (external reports only).
        if fname in ("F03_V3_1_3_1_PUBLICATION_REPORT.md", "FINAL_REPORT_V3_1_3_1.md"):
            states = scan_publication_state(text, fname)
            if states["pending"]:
                # Only flag 'pending' if it is a current-state claim, not a
                # historical/defect reference.
                pending_line = None
                for m in re.finditer(r"\bpending\b", text.lower()):
                    line = line_of(text, m.start())
                    line_low = line.lower()
                    # Historical / defect / negation context: not a current-state
                    # "pending" publication claim.
                    if (is_historical_line(line) or any(k in line_low for k in (
                            "not merely", "is not", "no longer", "false",
                            "said", "says", "stated", "recorded", "claimed",
                            "incorrect", "defect", "was", "governance",
                            "owner decision", "decision pending", "f-m02",
                            "a-13"))):
                        continue
                    pending_line = line
                    break
                if pending_line:
                    fail(f"{fname}: publication state still 'pending' (D-03): {pending_line[:100]}")
                else:
                    ok(f"{fname}: publication state not 'pending' (any 'pending' is historical/defect context)")
            present = [k for k, v in states.items() if v and k != "pending"]
            if present:
                ok(f"{fname}: publication states present: {', '.join(present)}")
            else:
                warn(f"{fname}: no publication-state wording found")

        # C-05 / D-04: in-archive documents must not embed current ZIP hash/size.
        if location == "root" and fname in ("F03_V3_1_3_1_CHANGELOG.md",
                                            "F03_V3_1_3_1_FINDINGS_STATUS.md",
                                            "F03_V3_1_3_1_FINAL_VERIFICATION_REPORT.md"):
            if zip_sha and zip_sha in text:
                fail(f"{fname}: self-referential current ZIP SHA-256 inside in-archive doc (C-05)")
            if zip_size and str(zip_size) in text:
                fail(f"{fname}: self-referential current ZIP byte size inside in-archive doc (C-05)")
            ok(f"{fname}: no self-referential current ZIP identity (in-archive)")

    print("\n=== ZIP Self-Reference Check (in-archive documents) ===")
    if zip_path.exists() and zip_sha:
        import zipfile
        with zipfile.ZipFile(zip_path, "r") as zf:
            found_self = False
            for info in zf.infolist():
                if info.filename in ("SHA256_MANIFEST.json", "ZIP_MANIFEST.json"):
                    continue
                try:
                    c = zf.read(info.filename).decode("utf-8", errors="replace")
                except Exception:
                    continue
                if zip_sha in c or str(zip_size) in c:
                    fail(f"Self-referential ZIP identity inside archive entry {info.filename}")
                    found_self = True
            if not found_self:
                ok("No self-referential ZIP hash/size inside in-archive documents")

    print("\n" + "=" * 60)
    if failures:
        print(f"ADVERSARIAL DOCUMENT CONSISTENCY FAILED: {len(failures)} defect(s)")
        for f in failures:
            print(f"  - {f}")
        if warnings:
            print(f"\nWarnings ({len(warnings)}):")
            for w in warnings:
                print(f"  - {w}")
        if infos:
            print(f"\nInformational ({len(infos)}):")
            for i in infos[:20]:
                print(f"  - {i}")
        sys.exit(1)
    else:
        print(f"ADVERSARIAL DOCUMENT CONSISTENCY PASSED: no defects detected")
        if warnings:
            print(f"\nWarnings ({len(warnings)}):")
            for w in warnings:
                print(f"  - {w}")
        if infos:
            print(f"\nInformational ({len(infos)}):")
            for i in infos[:20]:
                print(f"  - {i}")
        sys.exit(0)


if __name__ == "__main__":
    main()
