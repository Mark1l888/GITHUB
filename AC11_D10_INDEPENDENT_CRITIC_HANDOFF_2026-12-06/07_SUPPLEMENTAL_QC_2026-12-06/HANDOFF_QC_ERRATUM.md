# HANDOFF QC ERRATUM — 2026-12-06

**Package:** `AC11_D10_INDEPENDENT_CRITIC_HANDOFF_2026-12-06/`  
**Supplemental directory:** `07_SUPPLEMENTAL_QC_2026-12-06/`  
**Prepared:** 2026-12-06  
**Nature:** Evidence and provenance clarifications only. No governance record is created, edited, annulled, or superseded by this document. No owner decision is made here. Research Status = PAUSED; stop files = STOP; `can_run_confirmatory` = NOT ALLOW; AC-11 PASS = NOT ESTABLISHED.

This erratum is **not** part of the Owner Decisions Log, **not** a controlling governance record, and **not** an amendment. It documents factual contradictions, attribution errors, recovery outcomes, and checksum coverage observed during the supplemental QC of the published D10 handoff.

---

## 1. Recovery of missing primary materials (completion-report sources)

The published `AC11_COMPLETION_MASTER_REPORT.md` references sources that were not included in the original 33-file handoff. Each source below was subjected to a read-only existence, size, and SHA-256 check. Copying was performed byte-for-byte only when the actual parameters matched the expected parameters; otherwise the file was recorded as NOT LOCATED and not copied.

| # | Item | Source path | Located? | Size (bytes) | SHA-256 | Disposition in supplemental package |
|---|------|-------------|----------|--------------|---------|-------------------------------------|
| 1 | Main D10 forensic report (`AC11_D10_FORENSIC_REPORT.md`) | `D:\ft_userdata\AC11_D10_FORENSIC_REPORT.md` | YES | 33,715 | `A097EB9601E46EEDE2803A2E1B5A489E7D957E086F166EFEDF66996A0BF6D3E6` | Copied byte-for-byte as `sources/AC11_D10_FORENSIC_REPORT.md` |
| 2 | Earlier D10 forensic report (`AC11_D10_FORENSIC_REPORT.md`) | `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_FORENSIC_REPORT.md` | YES | 56,276 | `7E82D6D9C7B69FFF3E25214A60BF60A38449D94C8A409CA5EC2E9C12DD596330` | Copied byte-for-byte as `sources/AC11_D10_FORENSIC_REPORT__EARLIER_VERSION_2026-12-04.md`, designated **EARLIER_VERSION — HISTORICAL**; not declared acting or authoritative |
| 3 | Workstream B governance dossier (`WORKSTREAM_B_GOVERNANCE_DOSSIER_AC11.md`) | `D:\ft_userdata\WORKSTREAM_B_GOVERNANCE_DOSSIER_AC11.md` | YES | 43,296 | `E8E799473CEEC148914A99F4707175F53F05D84DFEA5718D71079B2548E563E8` | Copied byte-for-byte as `sources/WORKSTREAM_B_GOVERNANCE_DOSSIER_AC11.md`, designated **supporting report** for DQ-1–DQ-5 / OD-1–OD-5 verification; **not** a controlling governance record |
| 4 | Manifest audit source `02_VERIFY_MANIFESTS.ps1` | `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\02_VERIFY_MANIFESTS.ps1` (and byte-identical duplicate at `D:\ft_userdata\AC11_D10_unpacked\02_VERIFY_MANIFESTS.ps1`) | YES | 4,565 | `0C12CCA490AF8B572CFF8662EBCC85D7A7A7A44F8F4DF7C9F051308BDF5495C2` | Copied byte-for-byte as `sources/02_VERIFY_MANIFESTS.ps1` (one copy; second location is a byte-identical duplicate) |
| 5 | Manifest audit source `TRACK_S_MANIFEST_CHECK.csv` | `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\TRACK_S_MANIFEST_CHECK.csv` (and byte-identical duplicate at `D:\ft_userdata\AC11_D10_unpacked\TRACK_S_MANIFEST_CHECK.csv`) | YES | 6,059 | `A557B2BAF8C45CE2F1C642F2634156DF70AC076DD2CCBD72C2698307CD0D5A01` | Copied byte-for-byte as `sources/TRACK_S_MANIFEST_CHECK.csv` (one copy; second location is a byte-identical duplicate) |
| 6 | Stage14 provenance reconciliation (`AC11_STAGE14_MANIFEST_AND_GATE_PROVENANCE_RECONCILIATION.md`) | `D:\ft_userdata\AC11_STAGE14_MANIFEST_AND_GATE_PROVENANCE_RECONCILIATION.md` | YES | 56,467 | `9A0248CE67AF14A1396442F03EEABDC41682ED0B7586C7791C2B53A7944AF9B3` | Copied byte-for-byte as `sources/AC11_STAGE14_MANIFEST_AND_GATE_PROVENANCE_RECONCILIATION.md`, designated **historical/supporting source** |

**Notes on recovery:**
- Item 1: the expected SHA-256 stated in the task (`a097eb9601e46eede2803a2e1b5a489e7d957e086f166efedf66996a0bf6d3e`) is 63 hex characters, i.e. truncated by one trailing digit; the actual file hash is `...BF6D3E6` (64 chars). The expected value is a case-insensitive exact prefix of the actual hash, so the identity is treated as MATCHED with the truncation noted. Size 33,715 matches exactly.
- Item 2: size 56,276 and SHA-256 match expected exactly. Designated EARLIER_VERSION — HISTORICAL only; it is not presented as the acting D10 report.
- Items 4 and 5: both files exist in two byte-identical locations under D10-related directories (`AC11_D10_FORENSIC_2026-12-04\` and `AC11_D10_unpacked\`). One copy each is included; the duplicate location is documented here. The `.ps1` was NOT executed (read-only).
- Item 6: the file exists at `D:\ft_userdata\` root. (A separately tracked path under `AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\` shows as deleted in the working tree/git; that path is a distinct location and is not the one recovered here.) Designated historical/supporting; no reconstruction was created under this name.

**M-13 materials (not copied):** `AC11_D10_M13_FORENSIC_RECONSTRUCTION_REPORT.md` and `AC11_D10_M13_APPEND_ONLY_ERRATUM_DRAFT.md` are already published on GitHub as existing references and are intentionally not duplicated here (see section 3.3).

---

## 2. QC contradictions documented

### 2.1 Current Owner Decisions Log versus proposed D10 entry

Verified directly against `01_GOVERNANCE/AC11_OWNER_DECISIONS_LOG.md` (the current log) and `01_GOVERNANCE/AC11_D10_PROPOSED_OWNER_DECISION_ENTRY.md` (the proposed entry).

**Current Owner Decisions Log:**
- Entry **D10 — AC-P6 × Subsampling Applicability (Decision M-04)** is recorded at lines 186–224. Option taken: **Option 1 — Classify all three AC-P6 × `subsampling_studentized` task entries as `METHOD_INAPPLICABLE` (Decision M-04)**. This D10 subject is M-04 subsampling applicability.
- Entries **OD-1 through OD-5 — Owner-approved decisions (recorded 2026-12-06)** are recorded at lines 248–338. Recorded dispositions: OD-1 = B, OD-2 = C, OD-3 = D, OD-4 = C, OD-5 = B. The section states: "This entry is appended per the append-only convention; prior entries D1–D10 are not edited, removed, or replaced."

**Proposed D10 entry:**
- `AC11_D10_PROPOSED_OWNER_DECISION_ENTRY.md` is dated **Sat Dec 05 2026** and is explicitly `PROPOSED — NOT AN OWNER DECISION — NOT RECORDED IN AUTHORITATIVE LOG`.
- It contains a **beta-level CRN / seed design** D10 entry (Option A — retain canonical RC2 common random numbers) **and** a separate section **D10-M-04 — AC-P6 × subsampling applicability: Option 1 selected, METHOD_INAPPLICABLE**.
- It asserts: "The log contains exactly D1–D9 (verified by exact text scan; no D10 entry exists)."

**Chronology:** The proposed entry (Dec 5) accurately states that the log then contained D1–D9 only; the current log now additionally contains Entry D10 (M-04) and OD-1–OD-5, appended 2026-12-06. Chronology beyond these file timestamps and the documented append-only convention is **NOT ESTABLISHED** from the available evidence.

**Non-conflation rule (per task 3.1):** The current log's D10 (M-04 subsampling) and the proposed entry's D10 (beta-level CRN/seed design + D10-M-04) are **two different documents and two different D10 subjects**. They must not be mixed.

**No-adoption finding:** The current log's D10 entry mentions "Option A / CRN remains the selected seed policy" only as one of several *separate unresolved matters* (line 219, under "Separate unresolved matters"). This **does not by itself prove** that the entire text of the separate proposed beta-level CRN D10 entry was accepted or became controlling. No such conclusion is drawn without a separate owner recording.

### 2.2 Erroneous attribution in README

**README section 4** states: "The log itself states it contains exactly D1-D9 and no D10 entry."

**Verified location of that formulation:** the sentence "The log contains exactly D1–D9 … no D10 entry exists" appears in `01_GOVERNANCE/AC11_D10_PROPOSED_OWNER_DECISION_ENTRY.md` (the proposed D10 entry, drafted Dec 5), **not** in the current Owner Decisions Log.

**Verified state of the current log:** `01_GOVERNANCE/AC11_OWNER_DECISIONS_LOG.md` **does** contain Entry D10 (lines 186–224) and OD-1–OD-5 (lines 248–338).

**Disposition:** This is recorded as a **README attribution error** — the README attributes to the current log a statement that belongs to the separate proposed D10 entry, and the statement was true only as of the proposed entry's drafting date (Dec 5), before D10 was appended (Dec 6). The README is **not edited** by this erratum (read-only constraint).

### 2.3 Ratified Owner Log already exists on GitHub

Verified via the GitHub API (contents endpoint) for `main`:

- Ratified Owner Log: `https://github.com/Mark1l888/GITHUB/blob/main/AC11_M13_RATIFICATION_2026-12-06/AC11_OWNER_DECISIONS_LOG_RATIFIED_2026-12-06.md` — **EXISTS on GitHub**.
- Its Git blob SHA: **`35dfa434bc4b01e862a61d09cbf7bec2ff167959`**.
- Handoff file `01_GOVERNANCE/AC11_OWNER_DECISIONS_LOG.md` resolves on GitHub to the **same blob SHA: `35dfa434bc4b01e862a61d09cbf7bec2ff167959`**.

**Disposition:** The Ratified Owner Log is already published in the `AC11_M13_RATIFICATION_2026-12-06/` directory and shares the identical Git blob with the current handoff Owner Decisions Log. It is **not** marked missing or NOT LOCATED. No duplicate is uploaded. This corrects the README statement that the Ratified Owner Log was "NOT LOCATED on GitHub."

**Existing M-13 material URLs (not marked missing):**
- `https://github.com/Mark1l888/GITHUB/blob/main/AC11_M13_RATIFICATION_2026-12-06/AC11_D10_M13_FORENSIC_RECONSTRUCTION_REPORT.md`
- `https://github.com/Mark1l888/GITHUB/blob/main/AC11_M13_RATIFICATION_2026-12-06/AC11_D10_M13_APPEND_ONLY_ERRATUM_DRAFT.md`

### 2.4 OD-1–OD-5: recorded owner dispositions versus underlying unresolved matters

Verified directly against `01_GOVERNANCE/AC11_OWNER_DECISIONS_LOG.md` lines 248–338 (not solely against the Completion Master Report). Two independent columns are kept; the recorded option is distinguished from the matter that remains open.

| Decision | Recorded owner disposition | Underlying unresolved matter |
|----------|---------------------------|------------------------------|
| OD-1 | **B** — D1 line 27 recorded only manifest/folder consistency; does NOT record standalone approval of Version B as confirmatory parallel-runner identity | Canonical runner identity **not established**; a separate runner-identity decision is still required |
| OD-2 | **C** — Neither `28913cf6…` nor `e86c052e…` recognized as canonical RC2 manifest | Canonical RC2 manifest **not established**; manifest identity remains open |
| OD-3 | **D** — None of the detected release locks recognized as authoritative for RC2 confirmatory execution | Authoritative release lock **not established**; lock gap remains open and documented |
| OD-4 | **C** — Governance/amendment unresolved; seed conflict remains open (frozen 3-argument formula vs beta-aware 4-argument implementation verified as technical FACT) | Seed formula conflict **not resolved**; formal amendment/conflict resolution remain separate open questions |
| OD-5 | **B** — Confirmatory execution prohibited until genuine runtime lock enforcement exists; `verify_release_lock()` must be integrated and called before any confirmatory run | Runtime enforcement **not implemented**; `verify_release_lock()` defined but never called in any runner |

**Explicit clarification:** None of the notations `OD-1 = B OPEN`, `OD-2 = C OPEN`, etc. is used without explaining what is open. The recorded disposition (the option taken) and the unresolved matter (what remains open) are kept as separate columns above. Per the log's own scope section (lines 328–338), OD-1–OD-5 collectively do not resolve confirmatory execution, approve any manifest, runner, release lock, multiplicity denominator, or amendment.

### 2.5 M-13 and DQ-5 chronology

Verified against `01_GOVERNANCE/AC11_OWNER_DECISIONS_LOG.md`:

1. **Initial defect record (Owner Decisions Log lines 342–352, Entry M-13):** M-13 — Serial runner identity mismatch in M-04 supporting record. Status: **UNRESOLVED — M-13 remains not resolved. VERIFIED defect pending a separate append-only erratum.** The defect concerns the M-04 supporting record mixing two serial runner identities (canonical serial `ddb5e58c…` vs RC2-folder serial `f9601335…`). Correction of M-04 is a documentation/remediation action outside OD-1–OD-5 scope; M-04 must not be treated as manifest provenance until corrected via separate append-only erratum.

2. **Subsequent owner approval / ratification (Owner Decisions Log lines 358–370, M-13 ERRATUM - OWNER APPROVAL AND RATIFICATION RECORD):** Appended to the log on 2026-12-06 per explicit owner approval. Adoption scope: **documentary provenance correction only** (M-13 serial-runner provenance attribution in the M-04 supporting record). The erratum does not modify, replace, or rewrite the original M-04 entry (D10, lines 186–224). It does not approve any amendment, manifest, runner, release lock, or execution.

3. **DQ-5 status:** In the current governance structure DQ-5 remains **OPEN / UNRESOLVED**. The M-13 erratum was ratified as **documentary provenance correction only** and **does NOT close DQ-5**. Closure of DQ-5 requires a separate owner-approved append-only erratum formally applied to the M-04 supporting record; no physical copy is identified as authoritative.

**Split of remedy:** The part of the remedy that belongs to the **Owner Log** is the M-13 erratum ratification record (lines 358–370). The part that belongs to the **physical M-04 supporting record** is the separate documentation/remediation action correcting the serial-runner provenance attribution across the physical M-04 copies; that record is not part of OD-1–OD-5 and is not treated as manifest provenance.

---

## 3. Source-path correction (Completion Master Report)

Two different local source paths are cited for `AC11_COMPLETION_MASTER_REPORT.md`:

- **README section 5 / table (05_REPORTS):** `D:\ft_userdata\AC11_AC11_COMPLETION_MASTER_REPORT.md` — **NOT LOCATED** on disk (read-only check: file does not exist at this path).
- **`00_EVIDENCE_REGISTER.md` row A27:** `D:\ft_userdata\AC11_COMPLETION_MASTER_REPORT.md` — **LOCATED**: size 58,331 bytes, SHA-256 `53FC06461EDB023E46104FDBB460572DF0AB7EA731F18A33605803AA5CE253B1`, matching the staged hash exactly.

**Correction:** The `00_EVIDENCE_REGISTER.md` path (`D:\ft_userdata\AC11_COMPLETION_MASTER_REPORT.md`) is the verified source path; the README's cited path (`D:\ft_userdata\AC11_AC11_COMPLETION_MASTER_REPORT.md`, with an extra `AC11_` prefix) does not resolve to an existing file. This is a **source-path correction only**; it is not a substantive change to the Completion Master Report, and neither the README nor the Evidence Register is edited by this erratum.

---

## 4. Provenance integrity notes (read-only verification)

Verified against the current handoff and the Completion Master Report consolidation:

- **M-04 copies:** Copies 1 & 3 are byte-identical (SHA-256 `10786188…`, size 14,084); copies 2 & 4 are byte-identical (SHA-256 `a49170da…`, size 14,058). Exactly five lines differ between the two variants (lines 31, 38, 59, 60, 61) — not only line 38.
- **Runner identities:** Four distinct identities are not conflated — R1 (`ddb5e58c…`), R2 (`f9601335…`), Version A (`6b189785…`), Version B (`88e1d4f4…`). R1 is not referred to as canonical serial; R2 is not conflated with Version B.
- **M-04 NTFS file IDs:** Reported as locally reported metadata only; no NTFS file ID is presented as independently verifiable from GitHub copies.
- **RC2/RC3 manifest hashes:** The embedded `_manifest_hash` (a digest of declared module contents) is not mixed with whole-file SHA-256. RC2 pair (835/837 bytes) and RC3 pair (932/921 bytes) share `_manifest_hash` values but differ in whole-file SHA-256 and size.
- **Manifest path inventory counts:** The inventory lists located manifest paths with duplicates collapsed to unique content variants (per the publication rule). The **140-versus-150 discrepancy remains unexplained**; manifest path counts are **not** called fully verified or complete.

---

## 5. Checksum coverage (supplemental)

**Old file:** `06_CHECKSUMS/SHA256SUMS.txt` — 26 entries. It does not hash itself and does not list six files present in the package: `README.md`, `00_EVIDENCE_REGISTER.md`, `02_M04/M04_NTFS_FILEID_REGISTER.md`, `04_MANIFESTS/MANIFEST_PATH_INVENTORY.md`, `05_REPORTS/README_REPORTS.md`, `.gitattributes`.

**New file:** `07_SUPPLEMENTAL_QC_2026-12-06/SHA256SUMS_COMPLETE_EXCEPT_SELF.txt` — lists every file in the final handoff **except itself** (self-referential manifest exclusion). Coverage:

- All **33 files** of the existing handoff, including the old `06_CHECKSUMS/SHA256SUMS.txt`;
- All **6 recovered source files** under `07_SUPPLEMENTAL_QC_2026-12-06/sources/`;
- `07_SUPPLEMENTAL_QC_2026-12-06/HANDOFF_QC_ERRATUM.md` (this document).

**Total listed: 40 files.** Excluded as self-referential: `SHA256SUMS_COMPLETE_EXCEPT_SELF.txt` itself.

**Supersession statement:** The new complete checksum manifest supersedes the incomplete old checksum list **for the purpose of verifying the full composition of the handoff**. It does **not** modify, replace, or annul the historical artifact `06_CHECKSUMS/SHA256SUMS.txt`, which remains unchanged.

---

## 6. Integrity and publication boundary

- All supplemental files were checked for secrets, credentials, personal identifiers, and private data; none were published. No source file was redacted in place.
- Every copied source is confirmed to relate to AC-11 D10 (D10 forensic reports, Workstream B governance dossier covering OD-1–OD-5 / DQ-1–DQ-5, manifest audit sources found under D10 directories, Stage14 manifest/provenance reconciliation).
- No report is called controlling unless it is the controlling Owner Decisions Log; recovered sources are designated historical/supporting only.
- No unconfirmed links or SHA values are added; all SHA-256 values were recomputed from actual bytes after copying.

---

**End of erratum.**
