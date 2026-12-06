# 00_EVIDENCE_REGISTER — AC11 D10 INDEPENDENT CRITIC HANDOFF

**Package:** `AC11_D10_INDEPENDENT_CRITIC_HANDOFF_2026-12-06/`  
**Prepared:** 2026-12-06  
**Purpose:** Distinguish complete evidence from missing evidence for the independent external critic.

## Status labels used

| Label | Meaning |
|-------|---------|
| `INCLUDED — HASH VERIFIED` | File copied byte-for-byte from local source; staged SHA-256 equals source SHA-256 and size. |
| `EXISTING GITHUB REFERENCE` | File already exists on GitHub `main`; reused as a linked reference, not duplicated in this package. |
| `NOT LOCATED` | Referenced document could not be found (local and/or GitHub as noted). |
| `HASH MISMATCH` | Staged hash does not equal source hash (none in this package). |
| `EXCLUDED — SENSITIVE CONTENT` | Excluded because it contains secrets/private data that cannot safely be published (none in this package). |
| `REPORT TEXT ONLY — NO ORIGINAL FILE` | Referenced report exists only as conversational/response text; no genuine local source file located. |
| `PARTIAL` | Only part of the referenced evidence is available (none in this package). |

---

## SECTION A — FILES INCLUDED IN THIS PACKAGE (uploaded under the package folder)

All files below are `INCLUDED — HASH VERIFIED`. Source-to-uploaded mapping, size, and whole-file SHA-256 are recorded; `06_CHECKSUMS/SHA256SUMS.txt` provides the same data in machine-checkable form.

### A1 — 01_GOVERNANCE

| # | Uploaded path | Local source path | Size | SHA-256 | Classification | Status |
|---|---------------|-------------------|------|---------|----------------|--------|
| A1 | `01_GOVERNANCE/AC11_OWNER_DECISIONS_LOG.md` | `D:\ft_userdata\AC11_REVIEW_HANDOFF\04_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md` | 47,779 | `b6e4713ddf9c0b5f9d4de94c1b4f8d3641d58a56af443b8c72eed97322689e13` | CONTROLLING (current append-only log, decisions D1-D10) | INCLUDED — HASH VERIFIED |
| A2 | `01_GOVERNANCE/AC11_D10_OWNER_DECISION_PACKAGE_POST_INDEPENDENT_AUDIT.md` | `D:\ft_userdata\AC11_D10_OWNER_DECISION_PACKAGE_POST_INDEPENDENT_AUDIT.md` | 60,080 | `2bbf47bcf731382a7cfe6c577d99a38a3805ac0a2674edd04fec69b082fd0f35` | DRAFT for owner review only (not controlling) | INCLUDED — HASH VERIFIED |
| A3 | `01_GOVERNANCE/AC11_D10_PROPOSED_OWNER_DECISION_ENTRY.md` | `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_PROPOSED_OWNER_DECISION_ENTRY.md` | 10,350 | `364e74cb37e48388aee976f83f1e3e8ac976dc6153d24b8bce67e5fd7656aa95` | PROPOSED — NOT recorded in authoritative log (log contains D1-D9 only) | INCLUDED — HASH VERIFIED |
| A4 | `01_GOVERNANCE/AC11_PREREGISTRATION_V1_4_0_AC11.md` | `D:\ft_userdata\AC11_REVIEW_HANDOFF\01_PREREGISTRATION\AC11_PREREGISTRATION_V1_4_0_AC11.md` | 26,974 | `f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e` | FROZEN v1.4.0-AC11 preregistration | INCLUDED — HASH VERIFIED |

### A2 — 02_M04 (four physical copies; byte-preserved)

| # | Uploaded path | Local source path | Size | SHA-256 | NTFS file ID (locally reported metadata only) | Status |
|---|---------------|-------------------|------|---------|-----------------------------------------------|--------|
| A5 | `02_M04/COPY_01_FORENSIC_R1.md` | `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_M04_OWNER_DECISION_RECORD.md` | 14,084 | `10786188d8e3b5199c3ae497584ce9cf73cde1fe1eace730f98e92d3c52f8ae2` | `0x0000000000000000000a00000004cebf` | INCLUDED — HASH VERIFIED |
| A6 | `02_M04/COPY_02_FORENSIC_R2.md` | `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_FORMAL_AMENDMENT_EXTERNAL_AUDIT\05_M04_DECISION_RECORD\AC11_D10_M04_OWNER_DECISION_RECORD.md` | 14,058 | `a49170dacebf7848d577f0177d75dae97d4a8d854d65b3aac70c9590d6eceb25` | `0x0000000000000000000800000004ced5` | INCLUDED — HASH VERIFIED |
| A7 | `02_M04/COPY_03_UNPACKED_R1.md` | `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_M04_OWNER_DECISION_RECORD.md` | 14,084 | `10786188d8e3b5199c3ae497584ce9cf73cde1fe1eace730f98e92d3c52f8ae2` | `0x0000000000000000000b00000004cf6d` | INCLUDED — HASH VERIFIED |
| A8 | `02_M04/COPY_04_UNPACKED_R2.md` | `D:\ft_userdata\AC11_D10_unpacked\AC11_FORMAL_AMENDMENT_EXTERNAL_AUDIT\05_M04_DECISION_RECORD\AC11_D10_M04_OWNER_DECISION_RECORD.md` | 14,058 | `a49170dacebf7848d577f0177d75dae97d4a8d854d65b3aac70c9590d6eceb25` | `0x0000000000000000000b00000004cefa` | INCLUDED — HASH VERIFIED |
| A9 | `02_M04/M04_NTFS_FILEID_REGISTER.md` | (generated in this package) | — | — | Documents the four NTFS IDs above | INCLUDED (package-generated register) |

**M-04 copy relationship:** Copies 1 & 3 are byte-identical (same SHA-256). Copies 2 & 4 are byte-identical (same SHA-256). Exactly five lines differ between the two variants (lines 31, 38, 59, 60, 61) — NOT only line 38. NTFS file IDs are locally reported metadata; GitHub copies cannot independently establish the original NTFS file IDs.

### A3 — 03_RUNNERS

| # | Uploaded path | Local source path | Size | SHA-256 | Identity | Status |
|---|---------------|-------------------|------|---------|----------|--------|
| A10 | `03_RUNNERS/run_ac11_confirmatory_R1.py` | `D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory.py` | 65,320 | `ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f` | R1 (serial, review handoff) | INCLUDED — HASH VERIFIED |
| A11 | `03_RUNNERS/run_ac11_confirmatory_R2.py` | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\run_ac11_confirmatory.py` | 53,474 | `f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec` | R2 (rc2-fixed; identical to GitHub rc2_canonical_code runner) | INCLUDED — HASH VERIFIED |
| A12 | `03_RUNNERS/run_ac11_confirmatory_parallel_VersionA.py` | `D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory_parallel.py` | 112,375 | `6b1897858d944dc7d9f534bc7e7f5a41014b428cd28a304f3a473fec3ede809d` | Version A (parallel, review handoff) | INCLUDED — HASH VERIFIED |
| A13 | `03_RUNNERS/run_ac11_confirmatory_parallel_VersionB.py` | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\run_ac11_confirmatory_parallel.py` | 100,918 | `88e1d4f4ccff43dcd8bf5732b523b4df7626a799f4ed2c22aad21df8760ee9f0` | Version B (parallel, rc2-fixed) | INCLUDED — HASH VERIFIED |
| A14 | `03_RUNNERS/ac11_runner_common_R1.py` | `...02_SOURCE_CODE\ac11_runner_common.py` | 50,041 | `444338fd6741f55c0ac32a1e70df0683fed795e2a51f1de775acaf094b2b1e03` | R1-only module (differs from R2) | INCLUDED — HASH VERIFIED |
| A15 | `03_RUNNERS/ac11_runner_common_R2.py` | `...rc2-fixed\code\ac11_runner_common.py` | 26,901 | `df4ca44cd03b13cdf6060959b3f0616971725ba29fa855f1e1edbb9716197da2` | R2-only module (differs from R1; identical to GitHub rc2 common) | INCLUDED — HASH VERIFIED |
| A16 | `03_RUNNERS/stats_ac_ci_R1.py` | `...02_SOURCE_CODE\stats_ac_ci.py` | 58,165 | `e242a2947c577787141f5135abc2b3605e5df48fefd31819ef5301153140027f` | R1-only module (differs from R2) | INCLUDED — HASH VERIFIED |
| A17 | `03_RUNNERS/stats_ac_ci_R2.py` | `...rc2-fixed\code\stats_ac_ci.py` | 56,108 | `c2840c370518109c43d58e69a2ac214d32c8469e58c9dbd9ae82c8c0e6c2436e` | R2-only module (differs from R1) | INCLUDED — HASH VERIFIED |
| A18 | `03_RUNNERS/dgp_ac.py` | `...02_SOURCE_CODE\dgp_ac.py` | 16,036 | `dd2aa58c279e5a5fb6c7f8c85f8513361a8f642c3d3b473340b47698d0644e82` | Identical in R1 and R2 (single copy) | INCLUDED — HASH VERIFIED |
| A19 | `03_RUNNERS/stats_ac.py` | `...02_SOURCE_CODE\stats_ac.py` | 69,666 | `f04913420cf597217c52a53ecab2780c296d9304d3e9cdd827a0fcfb1ec1dace` | Identical in R1 and R2 (single copy) | INCLUDED — HASH VERIFIED |
| A20 | `03_RUNNERS/run_main_wrapper.py` | `...02_SOURCE_CODE\run_main_wrapper.py` | 307 | `52d234be034c2b639c5cdf941f3e6058b0a6c2c5dc17aeb04e6b8d22872c8345` | Identical in R1 and R2 (single copy) | INCLUDED — HASH VERIFIED |
| A21 | `03_RUNNERS/dev_tasks.py` | `...02_SOURCE_CODE\dev_tasks.py` | 4,386 | `0088ce796f4b4f25e054a6f2a92ee63cfa922b7aaa3405abde47ee3dd2e56a47` | Identical in R1 and R2 (single copy) | INCLUDED — HASH VERIFIED |
| A22 | `03_RUNNERS/hypothesis_registry_R1.py` | `...02_SOURCE_CODE\hypothesis_registry.py` | 15,121 | `ae290d3cc312fb783b0c804dc4261dc9518005a90f2bae3d50357e4c3e76ab61` | R1 only (absent from R2) | INCLUDED — HASH VERIFIED |

**Runner identity rule:** Do NOT refer to R1 as canonical serial. Do NOT conflate R1 with Version A, or R2 with Version B. They are four distinct identities.

### A4 — 04_MANIFESTS (distinct whole-file content variants; none labelled canonical)

| # | Uploaded path | Local source path | Size | Whole-file SHA-256 | Embedded `_manifest_hash` | Declared modules | Status |
|---|---------------|-------------------|------|--------------------|---------------------------|------------------|--------|
| A23 | `04_MANIFESTS/SHA256_MANIFEST_RC2_code_835.json` | `...rc2-fixed\code\SHA256_MANIFEST.json` | 835 | `a8bd608e27db51cc2b6ef675d45a9b087a0a3fdf654327b9da10445a9053066d` | `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` | 8 (RC2 code set) | INCLUDED — HASH VERIFIED |
| A24 | `04_MANIFESTS/AC11_SOURCE_MANIFEST_SHA256_RC2_837.json` | `...rc2-fixed\AC11_SOURCE_MANIFEST_SHA256.json` | 837 | `9e84ebd54b45c65eb3b3af888c2b4212518c3b20e16d210c7465aba376ba5634` | `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` | 8 (RC2 source set) | INCLUDED — HASH VERIFIED |
| A25 | `04_MANIFESTS/SHA256_MANIFEST_RC3_932.json` | `...REVIEW_HANDOFF\05_SEEDS_AND_MANIFESTS\SHA256_MANIFEST.json` | 932 | `da703af188ed7611755b69d6609a3dc75d6ff34d4b5b051fac67addd3e2e1b62` | `e86c052e35cf85eba42896e3cf97ba4567f38a86622c7b89e8f7083784ceca2b` | 9 (+ hypothesis_registry) | INCLUDED — HASH VERIFIED |
| A26 | `04_MANIFESTS/SHA256_MANIFEST_RC3_921.json` | `...critic-audit-dossier\RC3_HANDOFF\05_SEEDS_AND_MANIFESTS\SHA256_MANIFEST.json` | 921 | `188f7b579bd1582185186448a397e5a110e5efe94996fdefc8efca1a30e968cd` | `e86c052e35cf85eba42896e3cf97ba4567f38a86622c7b89e8f7083784ceca2b` | 9 (+ hypothesis_registry) | INCLUDED — HASH VERIFIED |

**Manifest observations for the critic:**
- A23/A24 (RC2 pair) share the same `_manifest_hash` (`28913cf6...`) but different whole-file SHA-256 and size (835 vs 837).
- A25/A26 (RC3 pair) share the same `_manifest_hash` (`e86c052e...`) and same declared modules but different whole-file SHA-256 and size (932 vs 921) — same logical content, different byte encoding.
- Do NOT label any manifest canonical. OD-2 = C remains controlling.
- See `04_MANIFESTS/MANIFEST_PATH_INVENTORY.md` for the exact local path inventory and manifest-to-module declaration mapping.

### A5 — 05_REPORTS

| # | Uploaded path | Local source path | Size | SHA-256 | Nature | Status |
|---|---------------|-------------------|------|---------|--------|--------|
| A27 | `05_REPORTS/AC11_COMPLETION_MASTER_REPORT.md` | `D:\ft_userdata\AC11_COMPLETION_MASTER_REPORT.md` | 58,331 | `53fc06461edb023e46104fdbb460572df0ab7ea731f18a33605803aa5ce253b1` | Completion/orchestration report dated 2026-12-06; read-only forensic; execution performed: NONE | INCLUDED — HASH VERIFIED (NOT the D10 corrected report or corrective addendum; NOT authoritative as a D10 source) |

### A6 — 06_CHECKSUMS

| # | Uploaded path | Nature | Status |
|---|---------------|--------|--------|
| A28 | `06_CHECKSUMS/SHA256SUMS.txt` | Size + SHA-256 for all 27 included files (source-to-uploaded) | INCLUDED (package-generated) |

Plus package-generated documents: `README.md`, `00_EVIDENCE_REGISTER.md`, `02_M04/M04_NTFS_FILEID_REGISTER.md`, `04_MANIFESTS/MANIFEST_PATH_INVENTORY.md`, `05_REPORTS/README_REPORTS.md`.

---

## SECTION B — EXISTING GITHUB REFERENCES (linked, NOT duplicated)

Reused as linked references per the publication rule "reuse existing documents as linked references rather than creating duplicate copies."

| # | GitHub path | Size | SHA-256 | Found on main? | Status |
|---|-------------|------|---------|----------------|--------|
| B1 | `AC11_M13_RATIFICATION_2026-12-06/AC11_D10_M13_FORENSIC_RECONSTRUCTION_REPORT.md` | 29,314 | `e7bbcedd3d4b86e0ae4e36c05da8cf9eaedc9424f655beb540c4d6eb88084156` | YES | EXISTING GITHUB REFERENCE |
| B2 | `AC11_M13_RATIFICATION_2026-12-06/AC11_D10_M13_APPEND_ONLY_ERRATUM_DRAFT.md` | 20,542 | `b341ef6a4f8ded77563964ca10acf8f7f78bfec932d482571f20a10b9ecdc7db` | YES | EXISTING GITHUB REFERENCE |
| B3 | `AC11_OWNER_DECISIONS_LOG_RATIFIED_2026-12-06.md` | — | — | **NO** | NOT LOCATED on GitHub (referenced in task but absent) |
| B4 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_PREREGISTRATION_V1_4_0_AC11.md` | 26,974 | `f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e` | YES | EXISTING GITHUB REFERENCE (identical to A4) |
| B5 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_STAGE10_OWNER_DECISION_DOSSIER_AND_RECOVERY_PLAN.md` | 60,593 | `bf6745e8b40d57adbe60ce8a9601a2da465db62cd92a065626664adf2f9bb62e` | YES | EXISTING GITHUB REFERENCE |
| B6 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_STAGE14_MANIFEST_AND_GATE_PROVENANCE_RECONCILIATION.md` | — | — | **NO** | NOT LOCATED on GitHub (referenced in task but absent) |
| B7 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/SHA256_MANIFEST.json` | 835 | `a8bd608e27db51cc2b6ef675d45a9b087a0a3fdf654327b9da10445a9053066d` | YES | EXISTING GITHUB REFERENCE (identical content to A23) |
| B8 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/run_ac11_confirmatory.py` | 53,474 | `f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec` | YES | EXISTING GITHUB REFERENCE (identical to A11/R2) |
| B9 | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/ac11_runner_common.py` | 26,901 | `df4ca44cd03b13cdf6060959b3f0616971725ba29fa855f1e1edbb9716197da2` | YES | EXISTING GITHUB REFERENCE (identical to A15/R2 common) |

---

## SECTION C — NAMED D10 REPORTS NOT LOCATED AS FILES

| # | Report title | Local file found? | Status | Disposition |
|---|-------------|-------------------|--------|-------------|
| C1 | `HYBRID 3.0 — AC-11 D10 FINAL FORENSIC AUDIT REPORT — CORRECTED EDITION` | NO | `REPORT TEXT ONLY — NO ORIGINAL FILE` | Not included as a file; recorded in README and `05_REPORTS/README_REPORTS.md`. Relies on M-13 reconstruction report (B1) and primary documents. |
| C2 | `HYBRID 3.0 — AC-11 D10 CORRECTIVE ADDENDUM` | NO | `REPORT TEXT ONLY — NO ORIGINAL FILE` | Not included as a file; recorded in README and `05_REPORTS/README_REPORTS.md`. |

**Related located D10 documents (not the two named reports above; provided for context only):**
- `D:\ft_userdata\AC11_D10_FORENSIC_REPORT.md` (33,715 bytes, `a097eb9601e46eede2803a2e1b5a489e7d957e086f166efedf66996a0bf6d3e`) — referenced by the Completion Master Report as the D10 forensic report. NOT included in this package (not one of the two named reports); critic may request it separately.
- `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_FORENSIC_REPORT.md` (56,276 bytes, `7e82d6d9c7b69fff3e25214a60bf60a38449d94c8a409ca5ec2e9c12dd596330`) — earlier D10 forensic report. NOT included.

---

## SECTION D — FILES MISSING OR EXCLUDED

| # | Item | Reason | Status |
|---|------|--------|--------|
| D1 | `HYBRID 3.0 — AC-11 D10 FINAL FORENSIC AUDIT REPORT — CORRECTED EDITION` | No genuine local source file located | NOT LOCATED / REPORT TEXT ONLY — NO ORIGINAL FILE |
| D2 | `HYBRID 3.0 — AC-11 D10 CORRECTIVE ADDENDUM` | No genuine local source file located | NOT LOCATED / REPORT TEXT ONLY — NO ORIGINAL FILE |
| D3 | `AC11_OWNER_DECISIONS_LOG_RATIFIED_2026-12-06.md` | Not present on GitHub `main` | NOT LOCATED (EXISTING GITHUB REFERENCE — absent) |
| D4 | `AC11_STAGE14_MANIFEST_AND_GATE_PROVENANCE_RECONCILIATION.md` | Not present on GitHub `main` | NOT LOCATED (EXISTING GITHUB REFERENCE — absent) |
| D5 | Secrets / private data | None found in included files; none published | N/A (nothing excluded) |

**No file in this package has status `HASH MISMATCH`, `EXCLUDED — SENSITIVE CONTENT`, or `PARTIAL`.**

**Package boundary:** The critic must treat anything not listed in Section A as outside this package. Missing items (Section D) are explicit limitations, not silent omissions.

---
*End of evidence register.*