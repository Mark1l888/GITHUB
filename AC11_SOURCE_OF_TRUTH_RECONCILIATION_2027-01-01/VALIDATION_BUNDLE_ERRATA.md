# Validation Bundle Errata — AC11_FULL_READINESS_VALIDATION_2027-01-01

**Task:** HYBRID AC-11 V7 — Validation Bundle Errata (Task D)  
**Date:** 2027-01-01  
**Mode:** ADDITIVE ONLY. Published bundle files are preserved unmodified (task D.5): the V3.2 Evidence ZIP, the V4 Option B Evidence ZIP, the V4 detached sidecar, and all files under `AC11_FULL_READINESS_VALIDATION_2027-01-01/` remain unchanged. Corrections are published here as a new, clearly labeled additive errata artifact.

**Bundle audited:** `AC11_FULL_READINESS_VALIDATION_2027-01-01/` at commit `974f318e30ab97d70ef60326244c350f025ba5ac`

---

## D.1 Manifest self-reference (MANIFEST-SHA256.txt)

Published `MANIFEST-SHA256.txt` (1,771 bytes, SHA-256 `ef2a3802cd9dc9528711473cd211e058864ce4789e20b9bc552f02d85c1777a7`) contains these defects:

| # | Defect | Published value | Actual value (fresh fetch-back) | Classification |
|---|--------|----------------|---------------------------------|----------------|
| D.1.1 | Manifest includes a self-entry | `4702afe3e1207f46701255ba69844306c7573f66888e1490100461fce9d867d1  1351  MANIFEST-SHA256.txt` | File is 1,771 bytes / `ef2a3802…`; the 1,351-byte / `4702afe3…` entry is stale | Stale self-entry |
| D.1.2 | Manifest total byte count includes stale self-entry | "Total bytes: 442,866" (12 entries incl. self) | Recomputed without self-entry + sidecar: see corrected manifest below | Stale totals |
| D.1.3 | Detached sidecar records wrong manifest size | `ed797ba381412e51c8cd804ab0872de7480f4e133dab0da5544e1869f3e05c64  1790  MANIFEST-SHA256.txt` | Manifest actual: 1,771 bytes / `ef2a3802…`; sidecar size 1,790 does not match | Sidecar size mismatch |
| D.1.4 | Manifest entry for its own sidecar is wrong | `733221b7bff64c4897864448db9d90ef477e196ded529ecb1348052d382bfb53  96  MANIFEST-SHA256.txt.sha256` | Sidecar actual: 95 bytes / `c9969c338a04ebf94e3ce65a01cd64e273f6df159abfb0b3a0117375627f8b64` | Wrong hash + size |
| D.1.5 | README.md and AC11_GOVERNANCE_BLOCKERS.csv hashes swapped | README ← `7c7de674…`; blockers ← `4e5ff50d…` | README actual `4e5ff50d…` (1,917 B); blockers actual `7c7de674…` (2,833 B) | Swapped hashes |

**Correction design (no recursive self-hashing):** the new manifest (this directory, `MANIFEST-SHA256.txt`) excludes itself and its detached sidecar from payload entries; the detached sidecar (`MANIFEST-SHA256.txt.sha256`) identifies the manifest; all other files carry correct hash + size; total file count and total bytes recalculated over the 9 payload files only. Every entry verified from a fresh `git cat-file blob` fetch-back.

**Status:** corrected in this errata directory; published bundle left unmodified.

---

## D.2 ZIP sidecar inventory (SOURCE_INVENTORY_SHA256.csv)

Published row for `F03_FM02_OPTION_B_EVIDENCE_V4_2027-01-01.zip.sha256` repeats the ZIP's own hash and size:

- Published: `AF264F2149D02646E9A4B2DFE9B83509BE0D362FC1B03994E8020019A99FA32A`, size 89
- Actual sidecar (fresh fetch-back): 122 bytes, SHA-256 `829b9ec0cf65126526a8bc2bfc40e97e9fe06ee7d0a6bfa4053bee449c14820f`; content `AF264F2149D02646E9A4B2DFE9B83509BE0D362FC1B03994E8020019A99FA32A  388536  F03_FM02_OPTION_B_EVIDENCE_V4_2027-01-01.zip`

The ZIP itself is unchanged and verified: blob `70052f4f9b8ecb9ddd17f1da802c834e232b38ae`, size 388,536 bytes, SHA-256 `AF264F2149D02646E9A4B2DFE9B83509BE0D362FC1B03994E8020019A99FA32A` — matches the expected value exactly.

**Correction:** the sidecar inventory row must identify the sidecar's actual content hash (`829b9ec0…`) and actual byte size (122), not repeat the ZIP's hash. Documented here; published CSV left unmodified.

---

## D.3 Owner-decision source inventory

Published row for `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31/owner_decision_material/F03_OWNER_DECISION_REQUIRED.md`:

- Published: SHA-256 `2B63C28A729862B80C9DBA1B1FD2C219D54E037A` (truncated), size 8,254
- Actual path EXISTS in HEAD at commit `974f318e` (all six package versions byte-identical): blob `301705885e03d20ce1b134fe945c97d94d799a0e`, size 4,632 bytes, SHA-256 `2b63c28a729862b8022e529f4d4a85486191349c29d761c457c847b0972e9f80`

The published row's hash is truncated and its size (8,254) is wrong (actual 4,632). The source inventory is NOT verified against the exact path and actual bytes in the published bundle; it is now matched: exact path, blob SHA, full SHA-256, and size recorded in OWNER_DECISION_SOURCE_MAP.csv.

---

## D.4 Addendum path

The report text states Addendum REV2 "exists in workspace root but NOT in GitHub repository". Corrected: the root-level path `AC11_OWNER_DECISIONS_ADDENDUM_2026-12-21_REV2.md` does NOT exist (confirmed via `git ls-tree`). Addendum REV2 EXISTS in GitHub at the nested path `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31/regression/v32_clean_extract/AC11_OWNER_DECISIONS_ADDENDUM_2026-12-21_REV2.md` (blob `9e80b78ce69517db30a6e070678f8074c4bc661f`, size 17,386, SHA-256 `50c4b87fc021e5d52da4361430cc8d5e12983e7e119ad30b9dad42433d2990e0`), with five additional byte-identical copies under `immutable_source_references/V3_2_Candidate_Extracted/` in other package versions. Inventory size 17,385 is off by one (actual 17,386); hash matches.

---

## D.5 Historical evidence preserved

Unmodified: V3.2 Evidence ZIP (`e945e282…`, 162,011 bytes), V4 Option B ZIP (`AF264F21…`, 388,536 bytes), V4 detached sidecar, all published `AC11_FULL_READINESS_VALIDATION_2027-01-01/` files. All corrections are published additively in this directory only.

---

## Additional staleness note

The validation report's Section 1 states expected/remote/fresh-clone HEAD `89f9fd0e664ef9c9b5431e8e4679296ec3d8f362`. Current `origin/main` HEAD is `974f318e30ab97d70ef60326244c350f025ba5ac` (verified by `git ls-remote` and fresh clone). `89f9fd0e…` is the previous publication parent, not the current HEAD. All verification in this errata is against commit `974f318e…`.

---

## Source-of-truth statuses used in this errata

VERIFIED — directly reproduced from exact source bytes; PARTIALLY VERIFIED — some but not all required evidence reproduced; NOT VERIFIED — essential source or proof missing; CONFLICTED — multiple authoritative-looking sources disagree; BLOCKED BY OWNER — reserved to the owner; NOT AUTHORIZED — prohibited under current governance.
