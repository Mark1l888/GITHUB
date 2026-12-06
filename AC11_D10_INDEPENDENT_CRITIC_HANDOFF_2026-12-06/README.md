# AC11 D10 INDEPENDENT CRITIC HANDOFF — EVIDENCE PACKAGE

**Package directory:** `AC11_D10_INDEPENDENT_CRITIC_HANDOFF_2026-12-06/`  
**Prepared:** 2026-12-06  
**Purpose:** Evidence preparation and publication ONLY for an independent external forensic audit of AC-11 D10.  
**Reviewer:** A separate independent critic, in a completely new conversation, with no access to this OpenCode conversation or the local Windows environment.

---

## 1. PURPOSE AND SCOPE (READ FIRST)

This package transfers a genuine, traceable evidence package to an independent critic so the critic can:

- independently inspect the actual source documents,
- reconstruct the relevant AC-11 D10 history,
- identify unsupported claims and contradictions,
- recommend precise corrections.

**This is evidence preparation and publication only.** No governance decision is made here. No AC-11 confirmatory execution is performed. No runner is approved. No manifest is designated canonical. No amendment is approved. No governance status is altered.

**The package itself grants no execution authorization.** Research Status = PAUSED; stop files = STOP; `can_run_confirmatory` = NOT ALLOW. The critic must NOT run project code, consume RNG, invoke ExperimentGate, execute confirmatory validation, or proceed to D-D.

---

## 2. PACKAGE CONTENTS

| Folder | Contents |
|--------|----------|
| `README.md` | This overview (you are reading it). |
| `00_EVIDENCE_REGISTER.md` | Complete file-by-file evidence register: source path, uploaded path, size, SHA-256, embedded `_manifest_hash` where applicable, status label, controlling/draft classification, and NTFS file IDs (locally reported metadata). |
| `01_GOVERNANCE/` | Current Owner Decisions Log; D-C Owner Decision Package; D10 proposed owner entry; frozen preregistration v1.4.0-AC11. M-13 references are linked (existing GitHub), not duplicated. |
| `02_M04/` | All four physical M-04 copies (byte-preserved) + NTFS file-ID register (locally reported metadata). |
| `03_RUNNERS/` | R1, R2, Version A, Version B runners + required source modules for validating hash and line-number claims. |
| `04_MANIFESTS/` | Distinct manifest content variants + path inventory + manifest-to-module declaration mapping. |
| `05_REPORTS/` | Genuine saved reports that exist as local files; README explaining which named D10 reports were NOT located as files. |
| `06_CHECKSUMS/SHA256SUMS.txt` | Size + SHA-256 for every included file; source-to-uploaded correspondence. |

---

## 3. WHAT EACH SOURCE FILE IS

### 01_GOVERNANCE

| File | What it is | Status |
|------|-----------|--------|
| `AC11_OWNER_DECISIONS_LOG.md` | Current Owner Decisions Log (append-only record of owner decisions D1-D10). Source: `D:\ft_userdata\AC11_REVIEW_HANDOFF\04_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md`. | **CONTROLLING** (current log). 47,779 bytes. |
| `AC11_D10_OWNER_DECISION_PACKAGE_POST_INDEPENDENT_AUDIT.md` | D-C Owner Decision Package (post independent runner-identity audit). Prepares decision cards D-A through D-E; does NOT select a runner or approve anything. | **DRAFT for owner review only** — not a controlling governance record. |
| `AC11_D10_PROPOSED_OWNER_DECISION_ENTRY.md` | D10 proposed owner entry (append-only draft). Explicitly states: NOT an owner decision, NOT recorded in the authoritative log (log contains exactly D1-D9). | **PROPOSED** — not recorded, not controlling. |
| `AC11_PREREGISTRATION_V1_4_0_AC11.md` | Frozen preregistration v1.4.0-AC11. SHA-256 fixed before any confirmatory calculation. | **FROZEN** (controlling version v1.4.0-AC11). |

M-13 references (already published on GitHub, reused as linked references — NOT duplicated in this package):
- `AC11_M13_RATIFICATION_2026-12-06/AC11_D10_M13_FORENSIC_RECONSTRUCTION_REPORT.md` (existing GitHub reference)
- `AC11_M13_RATIFICATION_2026-12-06/AC11_D10_M13_APPEND_ONLY_ERRATUM_DRAFT.md` (existing GitHub reference)
- `AC11_OWNER_DECISIONS_LOG_RATIFIED_2026-12-06.md` — **NOT LOCATED on GitHub** (referenced but absent).

Pass-recovery package references (existing GitHub references — NOT duplicated):
- `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_PREREGISTRATION_V1_4_0_AC11.md` (exists; identical hash to frozen copy above)
- `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_STAGE10_OWNER_DECISION_DOSSIER_AND_RECOVERY_PLAN.md` (exists)
- `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_STAGE14_MANIFEST_AND_GATE_PROVENANCE_RECONCILIATION.md` — **NOT LOCATED on GitHub** (referenced but absent).
- `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/SHA256_MANIFEST.json` (exists; same content as `04_MANIFESTS/SHA256_MANIFEST_RC2_code_835.json`)
- `.../rc2_canonical_code/run_ac11_confirmatory.py` (exists; identical hash to R2)
- `.../rc2_canonical_code/ac11_runner_common.py` (exists; identical hash to R2's common module)

**M-13 is documentary provenance correction only.** It does not change governance, does not approve a runner, and does not establish AC-11 PASS.

### 02_M04 (four physical M-04 copies)

| Uploaded file | Local source | Size | SHA-256 | NTFS file ID (locally reported) |
|---------------|-------------|------|---------|---------------------------------|
| `COPY_01_FORENSIC_R1.md` | `...\AC11_D10_FORENSIC_2026-12-04\AC11_D10_M04_OWNER_DECISION_RECORD.md` | 14,084 | `10786188d8e3b5199c3ae497584ce9cf73cde1fe1eace730f98e92d3c52f8ae2` | `0x0000000000000000000a00000004cebf` |
| `COPY_02_FORENSIC_R2.md` | `...\AC11_D10_FORENSIC_2026-12-04\AC11_FORMAL_AMENDMENT_EXTERNAL_AUDIT\05_M04_DECISION_RECORD\AC11_D10_M04_OWNER_DECISION_RECORD.md` | 14,058 | `a49170dacebf7848d577f0177d75dae97d4a8d854d65b3aac70c9590d6eceb25` | `0x0000000000000000000800000004ced5` |
| `COPY_03_UNPACKED_R1.md` | `...\AC11_D10_unpacked\AC11_D10_M04_OWNER_DECISION_RECORD.md` | 14,084 | `10786188d8e3b5199c3ae497584ce9cf73cde1fe1eace730f98e92d3c52f8ae2` | `0x0000000000000000000b00000004cf6d` |
| `COPY_04_UNPACKED_R2.md` | `...\AC11_D10_unpacked\AC11_FORMAL_AMENDMENT_EXTERNAL_AUDIT\05_M04_DECISION_RECORD\AC11_D10_M04_OWNER_DECISION_RECORD.md` | 14,058 | `a49170dacebf7848d577f0177d75dae97d4a8d854d65b3aac70c9590d6eceb25` | `0x0000000000000000000b00000004cefa` |

- Copies 1 & 3 are byte-identical (same SHA-256); copies 2 & 4 are byte-identical (same SHA-256).
- **Exactly five lines differ between the two variants (lines 31, 38, 59, 60, 61) — NOT only line 38.**
- Group 1 cites R1 hash `ddb5e58c...` and DGP lines 491/500/509. Group 2 cites R2 hash `f9601335...` and DGP lines 469/478/487.
- NTFS file IDs are **locally reported metadata only**. GitHub copies cannot independently establish the original NTFS file IDs.

### 03_RUNNERS (source identities — do NOT conflate)

| Uploaded file | Identity | Size | SHA-256 | Notes |
|---------------|----------|------|---------|-------|
| `run_ac11_confirmatory_R1.py` | **R1** (serial) | 65,320 | `ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f` | Review handoff source code. |
| `run_ac11_confirmatory_R2.py` | **R2** (rc2-fixed) | 53,474 | `f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec` | Identical to GitHub `rc2_canonical_code/run_ac11_confirmatory.py`. |
| `run_ac11_confirmatory_parallel_VersionA.py` | **Version A** (parallel) | 112,375 | `6b1897858d944dc7d9f534bc7e7f5a41014b428cd28a304f3a473fec3ede809d` | Review handoff parallel version. |
| `run_ac11_confirmatory_parallel_VersionB.py` | **Version B** (parallel) | 100,918 | `88e1d4f4ccff43dcd8bf5732b523b4df7626a799f4ed2c22aad21df8760ee9f0` | rc2-fixed parallel version. |

**Do NOT refer to R1 as canonical serial.** Do NOT conflate R1 with Version A, or R2 with Version B. They are four distinct identities.

Required modules (included so the critic can test hash and line-number claims independently):

| Uploaded file | Size | SHA-256 | R1 / R2 relationship |
|---------------|------|---------|----------------------|
| `ac11_runner_common_R1.py` | 50,041 | `444338fd...` | R1 only (differs from R2) |
| `ac11_runner_common_R2.py` | 26,901 | `df4ca44c...` | R2 only (differs from R1; identical to GitHub rc2 common) |
| `stats_ac_ci_R1.py` | 58,165 | `e242a294...` | R1 only (differs from R2) |
| `stats_ac_ci_R2.py` | 56,108 | `c2840c37...` | R2 only (differs from R1) |
| `dgp_ac.py` | 16,036 | `dd2aa58c...` | Identical in R1 and R2 (single copy) |
| `stats_ac.py` | 69,666 | `f0491342...` | Identical in R1 and R2 (single copy) |
| `run_main_wrapper.py` | 307 | `52d234be...` | Identical in R1 and R2 (single copy) |
| `dev_tasks.py` | 4,386 | `0088ce79...` | Identical in R1 and R2 (single copy) |
| `hypothesis_registry_R1.py` | 15,121 | `ae290d3c...` | R1 only (absent from R2) |

### 04_MANIFESTS (distinct content variants — do NOT label any canonical)

OD-2 = C remains controlling (no manifest recognized as canonical).

| Uploaded file | Size | Whole-file SHA-256 | Embedded `_manifest_hash` | Declared modules | Manifest type / era |
|---------------|------|--------------------|---------------------------|------------------|---------------------|
| `SHA256_MANIFEST_RC2_code_835.json` | 835 | `a8bd608e...` | `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` | 8 modules | RC2 code manifest (rc2-fixed) |
| `AC11_SOURCE_MANIFEST_SHA256_RC2_837.json` | 837 | `9e84ebd5...` | `28913cf6...` (same as above) | 8 modules | RC2 top-level source manifest (rc2-fixed) |
| `SHA256_MANIFEST_RC3_932.json` | 932 | `da703af1...` | `e86c052e35cf85eba42896e3cf97ba4567f38a86622c7b89e8f7083784ceca2b` | 9 modules (+ hypothesis_registry) | RC3-era (REVIEW_HANDOFF seeds/manifests) |
| `SHA256_MANIFEST_RC3_921.json` | 921 | `188f7b57...` | `e86c052e...` (same logical as 932) | 9 modules | RC3-era (critic-audit dossier; same logical content as 932, different byte encoding) |

- The 932-byte and 921-byte manifests have the same `_manifest_hash` and same declared modules but **different whole-file SHA-256 and size** (byte-encoding difference). This is itself an integrity observation for the critic.
- The RC2 pair (835 / 837) share the same `_manifest_hash` (`28913cf6...`) but different whole-file SHA-256.
- See `04_MANIFESTS/MANIFEST_PATH_INVENTORY.md` for the exact local path inventory and manifest-to-module declaration mapping.
- **Do not label a manifest canonical.** OD-2 = C remains controlling.

### 05_REPORTS

| File | What it is | Status |
|------|-----------|--------|
| `AC11_COMPLETION_MASTER_REPORT.md` | Genuine saved file (local source `D:\ft_userdata\AC11_AC11_COMPLETION_MASTER_REPORT.md`). Completion/orchestration report dated 2026-12-06. States execution performed: NONE (read-only forensic only; no confirmatory runner executed; no RNG; no ExperimentGate; no governance record modified). Consolidates OD-1..OD-5 and DQ-1..DQ-5 states. | **INCLUDED — HASH VERIFIED**. NOT the D10 corrected report or corrective addendum. NOT authoritative as a D10 source. |

Named D10 reports sought but **NOT located as local files**:
- `HYBRID 3.0 — AC-11 D10 FINAL FORENSIC AUDIT REPORT — CORRECTED EDITION` — NOT LOCATED.
- `HYBRID 3.0 — AC-11 D10 CORRECTIVE ADDENDUM` — NOT LOCATED.

No genuine saved source file was found for either title. They are recorded as **REPORT TEXT ONLY — NO ORIGINAL FILE**. The package relies on the already-published M-13 reconstruction report (existing GitHub reference) and the primary documents above. See `05_REPORTS/README_REPORTS.md`.

`AC11_COMPLETION_MASTER_REPORT.md` was verified to exist as a genuine local file; it is included for context but is not represented as an authoritative D10 source.

---

## 4. CURRENT GOVERNANCE STATE (OD-1 THROUGH OD-5, DQ-1 THROUGH DQ-5)

Per the consolidated completion/orchestration report (`05_REPORTS/AC11_COMPLETION_MASTER_REPORT.md`):

| Item | State | Meaning |
|------|-------|---------|
| OD-1 | **B — OPEN** (no designation) | Canonical runner identity not established. |
| OD-2 | **C — OPEN** (neither recognized) | Canonical manifest not established. |
| OD-3 | **D — OPEN** (none recognized) | Authoritative release lock not established. |
| OD-4 | **C — UNRESOLVED** | Seed formula conflict (frozen 3-arg vs 4-arg+btag). |
| OD-5 | **B — NOT IMPLEMENTED** | `verify_release_lock()` defined but never called. |
| Independent critic signoff | **PENDING** | Not yet obtained. |
| DQ-1 | **NOT APPROVED** | Task manifest / denominator. |
| DQ-2 | **NOT APPROVED** | Multiplicity denominator. |
| DQ-1 through DQ-5 | **ALL OPEN / UNRESOLVED** | |

**Contradiction to note:** The Owner Decisions Log (`01_GOVERNANCE/AC11_OWNER_DECISIONS_LOG.md`) records entries D1-D10 with options taken (e.g., D1 designates RC2 as canonical), whereas the consolidation above marks OD-1..OD-5 as OPEN/unresolved. The critic should inspect both and determine which representation is accurate. The log itself states it contains exactly D1-D9 and no D10 entry (the D10 proposed entry is a separate unrecorded file).

AC-11 PASS: **NOT ESTABLISHED.** Research Status = PAUSED; stop files = STOP; `can_run_confirmatory` = NOT ALLOW. Layer 3 = NOT AUTHORIZED.

---

## 5. CONTROLLING VS DRAFT vs HISTORICAL

- **Controlling:** current Owner Decisions Log (as the append-only record), frozen preregistration v1.4.0-AC11.
- **Draft / not controlling:** D-C Owner Decision Package ("DRAFT FOR OWNER REVIEW ONLY"), D10 proposed owner entry ("PROPOSED — NOT AN OWNER DECISION").
- **Historical / documentary provenance correction only:** M-13 reconstruction report and erratum (existing GitHub references).
- **Not a governance record:** this evidence package itself; the critic's evaluation.

No new owner decision is created, approved, or published by this package.

---

## 6. INSTRUCTIONS TO THE CRITIC

- Treat the GitHub package (folder URL in section 8) as the evidence source. Inspect actual source documents; do not trust OpenCode summaries.
- Independently reconstruct the D10 evidence chain. Challenge every PASS and every assertion of completion.
- Verify all four M-04 copies and all five differing lines.
- Check R1/R2 and Version A/Version B identities (do not conflate).
- Independently recompute manifest digests (whole-file SHA-256 and embedded `_manifest_hash`).
- Verify the 17/17 module claim (manifests declare 8 or 9 modules; investigate the discrepancy).
- Scrutinize the manifest path inventory and the 140-versus-150 discrepancy.
- Inspect D-C options and all §10.1 propositions.
- Distinguish draft, ratified, controlling and historical records.
- Identify missing provenance and unsupported historical-authenticity claims.
- Check DQ-1 through DQ-5 status; identify contradictions not found in prior audits.
- Produce exact recommended corrections and evidence required for each unresolved item.

**The critic must NOT:** modify files; make owner decisions; approve a runner, manifest or amendment; alter governance status; run project code; consume RNG; invoke ExperimentGate; execute confirmatory validation; proceed to D-D.

---

## 7. INTEGRITY AND VERIFICATION

Every copied file was verified byte-for-byte: source size and SHA-256 were recomputed after staging and required to match exactly. See `06_CHECKSUMS/SHA256SUMS.txt` and `00_EVIDENCE_REGISTER.md`. No file was silently converted, normalized, or truncated.

No secrets, API keys, passwords, access tokens, private keys, or unrelated personal data were published. No source file was redacted in place.

---

## 8. EVIDENCE SOURCE URL

**GitHub folder:** `https://github.com/Mark1l888/GITHUB/tree/main/AC11_D10_INDEPENDENT_CRITIC_HANDOFF_2026-12-06`  
**README URL:** `https://github.com/Mark1l888/GITHUB/blob/main/AC11_D10_INDEPENDENT_CRITIC_HANDOFF_2026-12-06/README.md`

(To be confirmed after publication; replace with the actual published URLs if the path differs.)

---

## 9. LIMITATIONS

- Two named D10 reports (CORRECTED EDITION; CORRECTIVE ADDENDUM) were not located as local files; recorded as REPORT TEXT ONLY — NO ORIGINAL FILE.
- Two GitHub-referenced documents were not found on `main` (ratified Owner Decisions Log; STAGE14 manifest/provenance reconciliation); recorded as NOT LOCATED.
- NTFS file IDs are locally reported metadata only and cannot be independently re-established from GitHub copies.
- This package documents evidence boundaries; it does not resolve them. The critic determines what is missing or unsupported.

---
*End of README.*