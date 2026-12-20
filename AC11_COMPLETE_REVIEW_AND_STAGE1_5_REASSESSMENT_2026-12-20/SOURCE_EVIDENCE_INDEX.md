# Source Evidence Index

**Project:** HYBRID 3.0 — Phase AC-11 CI Confirmatory Validation  
**Date:** 2026-12-20  
**All operations read-only.** No source file modified. All Git references verified against `https://github.com/Mark1l888/GITHUB`.

---

## 1. Git Reference Summary (Independently Verified)

| Ref | SHA | Verified Via |
|-----|-----|--------------|
| Remote `origin/ac11-stage1-statistical-remediation-2026-12-19` | `777f89005b00453673fa4af6bf0b40a06c42770a` | `git ls-remote origin` |
| Local HEAD (same branch) | `777f89005b00453673fa4af6bf0b40a06c42770a` | `git rev-parse HEAD` |
| Direct parent of HEAD | `6b5467567c2d9293ab923d84d48157918ebdae0a` | `git rev-parse HEAD^` |
| Remote `origin/main` | `bb46c427b92d36a261d03281cb3f78c845c523b3` | `git ls-remote origin main` |
| Local `main` | `dcc14ec130bbbb6d464397819ac23065277c63d1` | `git rev-parse main` (diverged; NOT used as publication base) |

**Commit chain (Stage 1.5 finalization):**
- `b290a66b0d05ed2d2a77204a27df307e588bb62d` ← parent `d412faadd6c7626db6833ecffa02302dbce6fc5f` (Stage 1.5 publication)
- `368e7817e77aa18c2f0960d2d98266b2645342b4` ← parent `b290a66b...` (Stage 1.5.1 reconciliation)
- `6b5467567c2d9293ab923d84d48157918ebdae0a` ← parent `368e781...` (checksum correction)
- `777f89005b00453673fa4af6bf0b40a06c42770a` ← parent `6b546756...` (final report consistency; exactly 2 files changed)

---

## 2. Key Source Documents

### 2.1 Consolidated Owner Decision Brief

| Field | Value |
|-------|-------|
| Local path | `D:\ft_userdata\AC11_CONSOLIDATED_OWNER_DECISION_VALIDATION_PROTOCOL_BRIEF.md` |
| Size | 60,215 bytes |
| SHA-256 | `F2CE2D19A68F6543CAC9FD902A7F056DC9AC844306920D0B61D7B591074C899A` |
| Last write | 2026-12-20 15:07:44 |
| Category | Governance / Owner Decision |
| Git status | Local only (not in GitHub repository) |
| Package destination | `AC11_CONSOLIDATED_OWNER_DECISION_VALIDATION_PROTOCOL_BRIEF.md` |

Dossier version: `D:\ft_userdata\AC11_CONSOLIDATED_OWNER_DECISION_DOSSIER.md` (75,233 bytes, SHA `71B0CD9B0A3CC7B08404FA3931567D8F080831A137E23BBA015417B6E2B26DE3`). Not included in package (brief is the authoritative working document).

---

### 2.2 Stage 1.5 Package (commit `777f89005b00453673fa4af6bf0b40a06c42770a`)

All 51 package files verified byte-for-byte against raw Git blobs at commit `777f89005b00453673fa4af6bf0b40a06c42770a`. Pinned GitHub URL pattern:

```
https://github.com/Mark1l888/GITHUB/blob/777f89005b00453673fa4af6bf0b40a06c42770a/AC11_STAGE1_STATISTICAL_REMEDIATION_2026-12-19/<path>
```

Key files:

| File | Blob SHA-256 (from SHA256SUMS.txt) | Size | Pinned URL |
|------|-----------------------------------|------|------------|
| `STAGE1_5_REMEDIATION_REPORT.md` | `b582fc8dbe52a41ed5cada68596405838083c8adcfacbdc8f85781afe5876679` | — | [blob URL](#) |
| `REMEDIATION_REPORT.md` | `81e9eec6ae673b1...` | — | [blob URL](#) |
| `STATISTICAL_FINDINGS_REGISTER.md` | `b924d8ee23a6103...` | — | [blob URL](#) |
| `STAGE1_REAUDIT_ERRATA.md` | `a7eeddf38234eae...` | — | [blob URL](#) |
| `STAGE1_REAUDIT_FINDING_DISPOSITION.md` | `f815a1b84c1cd14...` | — | [blob URL](#) |
| `INDEPENDENT_CRITIC_HANDOFF.md` | `384554ae176b48a...` | — | [blob URL](#) |
| `INDEPENDENT_CRITIC_PROMPT.md` | `ab438bedc11af3e...` | — | [blob URL](#) |
| `PROSPECTIVE_METHOD_CORRECTIONS.md` | `ba784e5ec08fe50...` | — | [blob URL](#) |
| `SOURCE_PROVENANCE_AUDIT.md` | `ac077a954c8ff36...` | — | [blob URL](#) |
| `BOOTSTRAP_FINITE_B_ANALYSIS.md` | `62ba4404e5385c4...` | — | [blob URL](#) |
| `ACCEPTANCE_LOGIC_SPEC.md` | `c83e27cd0da1313...` | — | [blob URL](#) |
| `ACCEPTANCE_CLAIM_OPTIONS.md` | `26cf47235112b9d...` | — | [blob URL](#) |
| `ELIGIBILITY_CROSSWALK.md` | `f406a5af761e078...` | — | [blob URL](#) |
| `TASK_DISPOSITION_CROSSWALK.md` | `b8d26c3f6714e36...` | — | [blob URL](#) |
| `MINIMUM_OWNER_DECISIONS.md` | `9f6fc58a31a9cae...` | — | [blob URL](#) |
| `OWNER_DECISIONS_REQUIRED.md` | `8aea9dadc975adc...` | — | [blob URL](#) |
| `TEST_PLAN.md` | `2b5ad313b9622d3...` | — | [blob URL](#) |
| `README.md` | `b0017a5ed675701...` | — | [blob URL](#) |
| `SHA256SUMS.txt` | (self-excluded) | — | [blob URL](#) |
| `AC11_PREREGISTRATION_V1_4_0_AC11.md` | `f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e` | — | [blob URL](#) |
| `manifests/AC11_RELEASE_LOCK.json` | `1e3d0eaef657197...` | — | [blob URL](#) |
| `manifests/AC11_SOURCE_MANIFEST_SHA256.json` | `891ad499787a5bf...` | — | [blob URL](#) |
| `manifests/candidate_source_manifest.json` | `f3af304b4051be6...` | — | [blob URL](#) |
| `manifests/candidate_task_manifest.json` | `3aa20d838a823e42574e690f015fdb08f47a0de6be8cc86d64c8a73196cde234` | — | [blob URL](#) |
| `scripts/verify_package.py` | `259de62c1de157b...` | — | [blob URL](#) |
| `tests/test_remediation.py` | `e80db8a5ddf158650fff65e08a1445ec7861b49fd84a1c6996cfe1eaa64dd0ce` | — | [blob URL](#) |
| `remediation/guardrails.py` | `93d06c93469e995...` | — | [blob URL](#) |

All 8 `corrected_candidate/` modules byte-identical to Stage 8 V2 (verified via `git cat-file` comparison):
- `ac11_common.py` — MATCH
- `ac11_inventory.py` — MATCH
- `ac11_runner_common.py` — MATCH
- `dev_tasks.py` — MATCH
- `dgp_ac.py` — MATCH
- `run_ac11_confirmatory_serial_candidate.py` — MATCH
- `stats_ac.py` — MATCH
- `stats_ac_ci.py` — MATCH

Full 51-entry hash listing: see `SHA256SUMS.txt` and `FILE_MANIFEST.csv`.

---

### 2.3 Previous Independent Critic Material

| File | Local Path | Source | SHA-256 | Category |
|------|-----------|--------|---------|----------|
| CI-coverage independent critic | `D:\ft_userdata\AC11_CRITIC_EXTRACT\06_INTERNAL_CRITIC\AC11_CI_COVERAGE_INDEPENDENT_CRITIC_20261215.md` | Extracted from `AC11_CRITIC_PACKAGE_SIGNED_VERIFIED_20261215.zip` (06_INTERNAL_CRITIC/) | — | Critic (FAIL / NO-GO UPHELD) |
| Governance critic verdict | `D:\ft_userdata\AC11_CRITIC_EXTRACT\06_INTERNAL_CRITIC\AC11_INDEPENDENT_CRITIC_VERDICT_20261215.md` | Extracted from `AC11_CRITIC_PACKAGE_SIGNED_VERIFIED_20261215.zip` (06_INTERNAL_CRITIC/) | — | Critic (PASS — governance state only) |

Package ZIP: `https://github.com/Mark1l888/GITHUB/blob/777f89005b00453673fa4af6bf0b40a06c42770a/AC11_CRITIC_PACKAGE_SIGNED_VERIFIED_20261215.zip` (SHA-256 `F715AF1489A1045ABDC050482F4C4139BE7D4E2E20F56FE1FC3C5D8B079E0FDD`, 318,507 bytes)

Note: The exact phrase "PASS TO OWNER-DECISION STAGE" was not found verbatim in any local text file. The CI-coverage critic returned FAIL / NO-GO UPHELD. The governance critic returned PASS but only for cryptographic/governance-state properties, explicitly not external critic signoff (D9 pending).

---

### 2.4 Governance Documents (from `AC11_FINAL_REVIEW_2026-12-19`, commit `777f89005b00453673fa4af6bf0b40a06c42770a`)

| File | Local Path | SHA-256 | Category |
|------|-----------|---------|----------|
| Owner Decisions Log (ratified) | `D:\ft_userdata\GITHUB\AC11_FINAL_REVIEW_2026-12-19\governance\AC11_OWNER_DECISIONS_LOG.md` | `B6E4713DDF9C0B5F9D4DE94C1B4F8D3641D58A56AF443B8C72EED97322689E13` (47,779 bytes) | Governance |
| M-13 erratum draft | `D:\ft_userdata\GITHUB\AC11_FINAL_REVIEW_2026-12-19\documents\AC11_D10_M13_APPEND_ONLY_ERRATUM_DRAFT.md` | `B341EF6A4F8DED77563964CA10ACF8F7F78BFEC932D482571F20A10B9ECDC7DB` (20,542 bytes) | Governance (DRAFT — NOT APPROVED) |
| M-04 owner decision record | `D:\ft_userdata\GITHUB\AC11_FINAL_REVIEW_2026-12-19\documents\AC11_D10_M04_OWNER_DECISION_RECORD.md` | — | Governance |
| 148 vs 153 reconciliation | `D:\ft_userdata\GITHUB\AC11_FINAL_REVIEW_2026-12-19\documents\AC11_D10_153_VS_148_RECONCILIATION.md` | — | Governance |
| External critic report reconciliation | `D:\ft_userdata\GITHUB\AC11_FINAL_REVIEW_2026-12-19\governance\AC11_EXTERNAL_CRITIC_REPORT_RECONCILIATION.md` | — | Governance |
| Critic review package | `D:\ft_userdata\GITHUB\AC11_FINAL_REVIEW_2026-12-19\governance\AC11_CRITIC_REVIEW_PACKAGE.md` | — | Governance |

---

### 2.5 Verification Artifacts (Generated by This Reassessment)

| File | Package Destination | SHA-256 | Description |
|------|---------------------|---------|-------------|
| Independent reassessment | `CONSOLIDATED_INDEPENDENT_REASSESSMENT.md` | `e6c32de6de61df68457a6d76a0c5ad86a84925cc2c867fda083f335dfe8ff79a` | Full independent audit |
| Critical findings register | `CRITICAL_FINDINGS_REGISTER.md` | `ff8e615055d9eb348fa1f1096ba872135533cfd82c98accd61156cb9371c1c74` | All findings with status |
| Corrected recommendations | `CORRECTED_STATISTICAL_AND_GOVERNANCE_RECOMMENDATIONS.md` | `2ad62b82282476dd2fd25cee447326e5cad28aadff1d7a6c8b3c6393b67963f5` | Corrected equations and wording |
| Independent reassessment prompt | `INDEPENDENT_REASSESSMENT_PROMPT.md` | `a39eba307316547fb3af653364eb16dd809d0f78a99dd293df23c039c943a2f6` | Reproducible audit prompt |
| Source evidence index | `SOURCE_EVIDENCE_INDEX.md` | (see FILE_MANIFEST.csv) | This document |
| File manifest | `FILE_MANIFEST.csv` | (see SHA256SUMS.txt) | Complete file inventory |
| SHA-256 checksums | `SHA256SUMS.txt` | (self-excluded) | Hash of every package file |
| Publication verification | `PUBLICATION_VERIFICATION.md` | (after publication) | Git commit, tree, remote verification |
| Hash verification results | (not in package) | `D:\ft_userdata\hash_verification_results.json` | 51/51 SHA256SUMS verified against Git blobs |
| Statistical verification results | (not in package) | `D:\ft_userdata\statistical_verification_results.json` | Deterministic recalculation of all values |

---

## 3. Pinned GitHub URL Pattern

After publication, all Stage 1.5 source files will be accessible at:

```
https://github.com/Mark1l888/GITHUB/blob/777f89005b00453673fa4af6bf0b40a06c42770a/AC11_STAGE1_STATISTICAL_REMEDIATION_2026-12-19/<path>
```

The new review package will be at:

```
https://github.com/Mark1l888/GITHUB/tree/<PUBLICATION_COMMIT>/AC11_COMPLETE_REVIEW_AND_STAGE1_5_REASSESSMENT_2026-12-20/
```

(PUBLICATION_COMMIT inserted after successful push — see PUBLICATION_VERIFICATION.md.)

---

## 4. Excluded Material Artifacts

| Artifact | Reason for Exclusion |
|----------|---------------------|
| Entire unrelated repository | Not material to AC-11 reassessment; would inflate package |
| Raw protected datasets | Not permitted; protected computation restriction |
| Protected confirmatory seeds | Appear only as protocol identifiers in text; never as computation inputs |
| ZIP archives of critic packages | Contents listed but not extracted; individual critic reports extracted instead |
| `.pytest_cache`, `__pycache__`, `.pyc` files | Build artifacts; not source evidence |
| Local `main` branch (`dcc14ec...`) | Diverged from remote; not used as publication base |

---

## 5. Hash Verification Record

- Script: `D:\ft_userdata\verify_all_hashes.py`
- Result: **ALL OK** — 51/51 SHA256SUMS entries verified against raw Git blob bytes at commit `777f89005b00453673fa4af6bf0b40a06c42770a`; working-tree bytes match Git blob bytes; 0 mismatches, 0 missing blobs.
- Results file: `D:\ft_userdata\hash_verification_results.json`

- Script: `D:\ft_userdata\verify_statistics.py`
- Result: All statistical calculations independently verified (δ90=0.008970, δ95=0.006594, δ99=0.003149; required N ≈ 22,800–27,600 for δ95=0.005 with multiplicity).
- Results file: `D:\ft_userdata\statistical_verification_results.json`

---

**End of Source Evidence Index.**
