# AC-11 D10 Stage M-13 — Forensic Reconstruction Report

**Project:** HYBRID 3.0 — Phase AC-11 CI Confirmatory Validation  
**Stage:** D10 — M-13 Forensic Reconstruction and Erratum Draft  
**Subject:** M-13 — Serial-runner identity mismatch in the M-04 supporting record (Owner Decision M-04, D10 entry)  
**Report status:** FINAL (forensic reconstruction only; not an approval, not an erratum)  
**Date:** 2026-12-06  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED; stop files = STOP  
**Authorization scope:** Forensic/documentation only. No confirmatory computation, no RNG consumption, no modification of governance records.

---

## 1. Verdict

**PASS WITH LIMITATIONS**

The M-13 defect is precisely located and verified in this separate reviewer session. The M-04 supporting record (`AC11_D10_M04_OWNER_DECISION_RECORD.md`) exists in multiple copies that attribute different serial-runner identities to the same `run_ac11_confirmatory.py` / `DGP_SIZE_VALID_CI` references. The defect is confined to descriptive provenance (serial-runner identity + line-number citation); it does not alter the substantive M-04 reasoning. The M-04 Option 1 (`METHOD_INAPPLICABLE`) classification remains supported by the primary sources: frozen preregistration §3.7 and the AC-P6 → AC-N8 delegation in `dgp_ac.py` lines 314–316. Limitations: the defect spans document copies rather than a single in-place mixed document; one copy of the supporting record could not be located in the authoritative handoff index; the question of which manifest governs RC2 remains open (OD-2).

---

## 2. Investigation scope and method

### 2.1 Authoritative record inspected

`D:\ft_userdata\AC11_REVIEW_HANDOFF\04_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md`
- SHA-256: `06F16B51F20B36A07CAD25E016A3754AC3DB0E5D5E944A5ABEE632A5D384F44A`
- Size: 24,920 bytes
- Lines: 356 (current on-disk; post-M-04, post-OD-1–OD-5)

Relevant sections:
- **D10 — Entry M-04** (lines 186–224): Option 1, all three AC-P6 × `subsampling_studentized` entries classified `METHOD_INAPPLICABLE`.
- **M-13** (lines 342–352): UNRESOLVED; verifies the serial-runner identity mismatch defect; requires a separate append-only erratum.

The authoritative log was read-only inspected during this task; its measured identity at the time of inspection was SHA-256 `06F16B51F20B36A07CAD25E016A3754AC3DB0E5D5E944A5ABEE632A5D384F44A` and 24,920 bytes (see Section 10). This establishes the current measured identity but does not, by itself, establish a separate before-and-after comparison.

### 2.2 Supporting artifacts inspected

| # | Artifact | Path | Role in investigation |
|---|----------|------|----------------------|
| A1 | R1 — current handoff serial-runner file identity | `D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory.py` | R1 cited by M04 record copy set 1 |
| A2 | R2 — historical serial-runner copy located in the RC2 canonical-code directory | `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\run_ac11_confirmatory.py` | R2 cited by M04 record copy set 2 |
| A3 | Version A parallel runner | `D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory_parallel.py` | Identity control (must not be conflated) |
| A4 | Version B parallel runner (reference) | `D:\ft_userdata\tmp_ac11_verify_final_20261202_004626\02_RC2_CANONICAL_BASELINE\extracted_baseline\code\run_ac11_confirmatory_parallel.py` | Identity control (must not be conflated); hash confirmed |
| A5 | M04 supporting record, copy set 1 | `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_M04_OWNER_DECISION_RECORD.md` | Cites `ddb5e58c…` at L38; DGP lines 491/500/509 at L31 (S4) |
| A6 | M04 supporting record, copy set 1 (duplicate) | `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_M04_OWNER_DECISION_RECORD.md` | Byte-identical to A5 (same hash, same size) |
| A7 | M04 supporting record, copy set 2 | `D:\ft_userdata\AC11_D10_unpacked\AC11_FORMAL_AMENDMENT_EXTERNAL_AUDIT\05_M04_DECISION_RECORD\AC11_D10_M04_OWNER_DECISION_RECORD.md` | Cites `f9601335…` at L38; DGP lines 469/478/487 at L31 (S4) |
| A8 | Frozen preregistration v1.4.0-AC11 | `D:\ft_userdata\AC11_REVIEW_HANDOFF\01_PREREGISTRATION\AC11_PREREGISTRATION_V1_4_0_AC11.md` | §3.7 subsampling scope evidence (S1) |
| A9 | Current handoff DGP module | `D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\dgp_ac.py` | AC-P6 → AC-N8 delegation evidence (S3), lines 314–316 |
| A10 | Handoff index + hash manifest | `D:\ft_userdata\AC11_REVIEW_HANDOFF\09_INDEX_AND_HASHES\AC11_REVIEW_HANDOFF_INDEX.md` | Cross-verification of file hashes and sizes |

### 2.3 Verification lineage and independence

This report reflects a **separate reviewer session** that rechecked the primary files directly (hashes, line-by-line reads, and diffs). It is **not** external institutional confirmation of any earlier same-lineage OpenCode verification; the earlier verification lineage is distinguished from this session. During the separate review, one adversarial subagent check was used for five key findings, and each of those findings was then rechecked against primary sources. This delegation detail was disclosed in the prior reviewer narrative but was not independently corroborated by a persistent audit artifact available in the inspected workspace. No claim of external or institutional independence is made for any earlier verification lineage; the facts established here rest on direct reading of the primary files.

No file in A1–A10 was modified. No computation was executed (Section 10).

---

## 3. Identity verification — all serial and parallel runners

Independently calculated SHA-256 and size for each runner file:

| # | Runner identity | Path | SHA-256 | Size (bytes) | Verified against task clue |
|---|-----------------|------|---------|--------------|---------------------------|
| R1 | Current handoff serial-runner file identity | `D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory.py` | `DDB5E58C782587E4841192A68182E6B87E19C4F616BE8E967C8AC7D5543F513F` | 65,320 | ✓ Matches task-provided R1 hash |
| R2 | Historical serial-runner copy located in the RC2 canonical-code directory | `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\run_ac11_confirmatory.py` | `F9601335AE5C56BE0E6DF4899203F0FD3766D9D0E3CEE9A12E67CD33C4F353EC` | 53,474 | ✓ Matches task-provided `F9601335…` prefix (full digest established) |
| R3 | Version A parallel runner | `D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory_parallel.py` | `6B1897858D944DC7D9F534BC7E7F5A41014B428CD28A304F3A473FEC3EDE809D` | 112,375 | ✓ Matches task-provided Version A hash |
| R4 | Version B parallel runner (reference) | `D:\ft_userdata\tmp_ac11_verify_final_20261202_004626\02_RC2_CANONICAL_BASELINE\extracted_baseline\code\run_ac11_confirmatory_parallel.py` | `88E1D4F4CCFF43DCD8BF5732B523B4DF7626A799F4ED2C22AAD21DF8760EE9F0` | 100,918 (per file inventory) | ✓ Matches task-provided Version B hash |

**Distinctness confirmed:** R1 ≠ R2 (different hashes, different sizes, different line numbers for identical AC-P6 entries). R3 and R4 are parallel runners, distinct from both serial runners, and are not part of the M-13 defect.

### 3.1 AC-P6 × subsampling_studentized entries — line numbers per runner

The same three logical entries appear in both serial runners, at different line numbers because the files differ in size/content:

| Entry | beta1 | R1 AC-P6 `DGP_SIZE_VALID_CI` map-key line | R2 AC-P6 `DGP_SIZE_VALID_CI` map-key line |
|-------|-------|-------------------------------------------|-------------------------------------------|
| AC-P6 × subsampling_studentized | 0.10 | 491 | 469 |
| AC-P6 × subsampling_studentized | 0.20 | 500 | 478 |
| AC-P6 × subsampling_studentized | 0.40 | 509 | 487 |

**Map-key vs method-literal lines.** The lines above are the AC-P6 `DGP_SIZE_VALID_CI` map-key lines, not the direct line positions of the `subsampling_studentized` method literals. The literals appear at different lines: R1 literals 497, 506, 515; R2 literals 475, 484, 493 (verified by direct reading). All citations in this report refer to the AC-P6 map keys.

Verified by direct reading of A1 (map keys 491, 500, 509; literals 497, 506, 515) and A2 (map keys 469, 478, 487; literals 475, 484, 493).

---

## 4. Precise defect location — M-13

### 4.1 What M-13 states (Owner Decisions Log, lines 342–352)

> "AC-11 D10 M-04 supporting record mixes two serial runner identities: canonical serial `ddb5e58c…` (cited in `AC11_D10_M04_OWNER_DECISION_RECORD.md` L31/L38 against `DGP_SIZE_VALID_CI` lines 491/500/509) and RC2-folder serial `f9601335…` (same entries at lines 469/478/487)."

### 4.2 Where the mix-up actually appears

The defect is **not** that a single document version contains both hashes inline. The defect is that **multiple copies of the same M-04 supporting record attribute different serial-runner identities to the same `run_ac11_confirmatory.py` / `DGP_SIZE_VALID_CI` references**, and both copies label the cited runner "canonical RC2":

| Copy | Path | File hash | Size | L31 (S4) DGP_SIZE_VALID_CI lines | L38 `run_ac11_confirmatory.py` SHA-256 | Serial-runner identity implied |
|------|------|-----------|------|----------------------------------|----------------------------------------|-------------------------------|
| Copy set 1 | `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_M04_OWNER_DECISION_RECORD.md` | `10786188D8E3B5199C3AE497584CE9CF73CDE1FE1EACE730F98E92D3C52F8AE2` | 14,084 | 491, 500, 509 | `ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f` | R1 — current handoff serial-runner file identity |
| Copy set 1 (duplicate) | `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_M04_OWNER_DECISION_RECORD.md` | `10786188D8E3B5199C3AE497584CE9CF73CDE1FE1EACE730F98E92D3C52F8AE2` | 14,084 | 491, 500, 509 | `ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f` | R1 — current handoff serial-runner file identity (byte-identical to A5) |
| Copy set 2 | `D:\ft_userdata\AC11_D10_unpacked\AC11_FORMAL_AMENDMENT_EXTERNAL_AUDIT\05_M04_DECISION_RECORD\AC11_D10_M04_OWNER_DECISION_RECORD.md` | `A49170DACEBF7848D577F0177D75DAE97D4A8D854D65B3AAC70C9590D6ECEB25` | 14,058 | 469, 478, 487 | `f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec` | R2 — historical serial-runner copy located in the RC2 canonical-code directory |

Key observations:
- **L38 in copy set 1** cites `ddb5e58c…513f` — R1, the current handoff serial-runner file identity (v1.4.1-rc3 per handoff index FILE 018). The copy's L38 appends the label "canonical RC2" — that is a label in the source record, not owner approval, and the folder name `rc2_canonical_code` does not establish canonical status for any runner.
- **L38 in copy set 2** cites `f9601335…353ec` — which is R2, the historical serial-runner copy located in the `rc2_canonical_code\run_ac11_confirmatory.py` directory. The folder name `rc2_canonical_code` does not establish canonical status. This copy's L31 cites DGP lines 469/478/487, which **do** match R2's actual map-key line numbers.
- **L31 in copy set 1** cites DGP lines 491/500/509, which **do** match R1's actual line numbers.
- Exactly five lines differ between the copies: 31, 38, 59, 60, and 61. The 26-byte size difference (14,084 vs 14,058) is entirely at line 38 (copy 1 adds the `(canonical RC2, verified.)` qualifier there). The digest strings and line-number strings on the other changed lines are equal in length.

### 4.3 Whether the record attributes the current handoff serial-runner file identity to the RC2 release, or vice versa

**Yes, in copy set 1.** The record calls `run_ac11_confirmatory.py` with hash `ddb5e58c…513f` "canonical RC2" (L38, S3/S4 header). That hash is R1, the current handoff serial-runner file identity from `AC11_REVIEW_HANDOFF\02_SOURCE_CODE\` (v1.4.1-rc3 per handoff index FILE 018); the "canonical RC2" wording is a label in the source record, not owner approval, and the folder name `rc2_canonical_code` does not establish canonical status.

Conversely, copy set 2 attributes R2 (`f9601335…353ec`, 53,474 bytes) — the historical serial-runner copy located in the `AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\` directory — and its L31 line numbers (469/478/487) are internally consistent with R2's actual map-key lines within that copy. The two copies cannot both be the authoritative provenance for the same `run_ac11_confirmatory.py` reference.

### 4.4 Whether the error is limited to descriptive provenance or changes substantive reasoning

**Limited to descriptive provenance.** The error concerns which serial-runner identity and which line numbers back the `DGP_SIZE_VALID_CI` citation. It does not touch:

- The M-04 decision itself (Option 1, `METHOD_INAPPLICABLE` for all three AC-P6 × subsampling entries).
- The AC-P6 → AC-N8 delegation evidence (S3), which rests on `dgp_ac.py` lines 314–316 (`dgp_AC_P6_heavy_tails` returns `dgp_AC_N8_heavy_tails(...)`), verified by direct reading of A9 in this session.
- The frozen preregistration §3.7 scope (S1), which explicitly names AC-N6, AC-N8, AC-N12 and does not mention AC-P6.
- The task-set arithmetic (278 → 275), which depends on the classification, not the runner identity.

The runner identity is a provenance citation for *where* the AC-P6 entries appear in source; it is not a premise of the subsampling-inapplicability reasoning.

---

## 5. Whether M-04 Option 1 remains supported

**Yes.** The M-04 Option 1 classification rationale remains supported by the primary sources, regardless of serial-runner identity:

1. **Frozen preregistration v1.4.0-AC11 §3.7** (A8, line 125): subsampling row states "Simple structures only; NOT AC-N6, AC-N8, AC-N12 at n=300." AC-P6 is not named. The extension to AC-P6 is explicitly an owner interpretation (M-04 D10 line 196: "Applying the AC-N8 subsampling restriction to AC-P6 is an explicit owner interpretation based on implementation-level DGP delegation, not literal frozen-preregistration wording.").

2. **AC-P6 → AC-N8 delegation** (A9, `dgp_ac.py` lines 314–316): `dgp_AC_P6_heavy_tails` delegates to `dgp_AC_N8_heavy_tails`, inheriting AC-N8's heavy-tail DGP structure. Verified by direct reading; independent of serial-runner identity.

3. **Documented prior-investigation blocker, limited scope** (A8 §5.2, lines 154–158): at n=300, tested b=4–30, no b achieves coverage within the Monte Carlo CI criteria on AC-N6, AC-N8, or AC-N12 at any level; subsampling works only on simple DGPs (IID, AR, hetero-only) with DGP-appropriate b values of 8–15. §5.2 documents these prior-investigation results under tested conditions; it is not universal mathematical proof. The disclaimer against claiming universal mathematical impossibility for any future method without a corresponding proof is in §4.2, line 139. AC-P6 is reached only through the owner interpretation extending AC-N8's exclusion via the `dgp_ac.py` delegation — not through a universal impossibility claim.

The serial-runner identity (R1 vs R2) is immaterial to all three supports. The M-04 decision and rationale do not require reconsideration on account of M-13.

---

## 6. Whether any other M-04 statements are affected

**No.** Review of the M-04 entry in the authoritative Owner Decisions Log (D10, lines 186–224) and the M-04 supporting record (A5/A6/A7) shows:

- The D10 log entry itself (lines 186–224) contains no serial-runner hash and no runner-identity attribution. Its reference to "Canonical RC2 implementation" (line 194) concerns DGP delegation, not a runner hash.
- The only runner-identity citations in the supporting record are at L31 (S4, DGP line numbers) and L38 (S3/S4, SHA-256), both confined to copy sets 1 and 2 as described above.
- No other M-04 statement (task identities, task-set arithmetic, consequences, unresolved matters) references a serial runner.

The defect is isolated to the provenance citations at M04-record L31/L38 across document copies.

---

## 7. Correct remedy: narrow factual erratum vs M-04 reconsideration

**A narrow factual erratum is the correct remedy.** M-04 reconsideration is **not** required because:

- The M-04 decision (Option 1, `METHOD_INAPPLICABLE`) and its rationale are independent of serial-runner identity (Section 5).
- The error is a provenance misattribution across document copies, not a substantive reasoning error.
- The original M-04 entry and its historical wording must be preserved (append-only convention).
- The erratum should: identify the defect precisely, state the correct serial-runner identities and hashes, distinguish verified facts from interpretations, preserve the original M-04 entry unchanged, state that the M-04 classification rationale remains valid, and leave genuinely unresolved issues open (e.g., which manifest governs RC2 — OD-2 open; canonical runner identity not selected by OD-1–OD-5).

---

## 8. Evidence supporting the corrected attribution

| Claim | Evidence | Source | Verification |
|-------|----------|--------|--------------|
| R1 = current handoff serial-runner file identity | SHA-256 `DDB5E58C…513F`, 65,320 bytes, 1,477 lines | A1; handoff index FILE 018 | Direct `Get-FileHash` confirmed; matches task-provided R1 hash |
| R2 = historical serial-runner copy located in the RC2 canonical-code directory | SHA-256 `F9601335AE5C…353EC`, 53,474 bytes | A2 | Direct `Get-FileHash` confirmed; full digest established from task prefix `F9601335…` |
| R1 AC-P6 entries at DGP lines 491/500/509 | Direct read of A1 lines 491, 500, 509 | A1 | Verified by reading |
| R2 AC-P6 entries at DGP lines 469/478/487 | Direct read of A2 lines 469, 478, 487 | A2 | Verified by reading |
| M04 record copy set 1 cites `ddb5e58c…` at L38, DGP lines 491/500/509 at L31 | Direct read of A5 lines 31, 38 | A5 | Verified by reading |
| M04 record copy set 2 cites `f9601335…` at L38, DGP lines 469/478/487 at L31 | Direct read of A7 lines 31, 38 | A7 | Verified by reading |
| A5 and A6 are byte-identical | Same SHA-256 `10786188…`, same size 14,084 | A5, A6 | Direct `Get-FileHash` confirmed |
| A7 differs from A5/A6 in exactly five lines: 31, 38, 59, 60, 61; 26-byte size difference entirely at line 38 | SHA-256 `A49170DA…`, size 14,058 (26 bytes fewer) | A7 vs A5/A6 | Direct `Get-FileHash` confirmed |
| `dgp_AC_P6_heavy_tails` delegates to `dgp_AC_N8_heavy_tails` | A9 lines 314–316 | A9 | Direct read confirmed |
| §3.7 names AC-N6/N8/N12, not AC-P6 | A8 line 125 | A8 | Per M04 record S1; consistent with D10 log line 196 |

---

## 9. Verified scope vs limitations

### Verified (directly inspected and hashed)
- All four runner identities (R1–R4) with SHA-256 and size.
- Both M04 supporting-record copy sets (A5/A6 and A7), including L31 and L38 content.
- Authoritative Owner Decisions Log M-13 entry (lines 342–352) and M-04 D10 entry (lines 186–224).
- `dgp_ac.py` AC-P6 → AC-N8 delegation (lines 314–316).
- Handoff index cross-verification (FILE 018 for R1).
- Authoritative log measured identity at inspection: SHA-256 `06F16B51F20B36A07CAD25E016A3754AC3DB0E5D5E944A5ABEE632A5D384F44A`, 24,920 bytes (current measured identity only; no separate before-and-after comparison established).

### Not verified / could not be checked
- No single "authoritative" version of `AC11_D10_M04_OWNER_DECISION_RECORD.md` is indexed in the handoff index (AC11_REVIEW_HANDOFF_INDEX.md). Three physical copies were identified and directly inspected in the scoped locations (`AC11_D10_unpacked\` and `AC11_D10_FORENSIC_2026-12-04\`): two byte-identical copies (copy set 1 and its duplicate) and one different third copy (copy set 2). This establishes at least these three copies, not necessarily every copy that may exist elsewhere. Which copy (if any) the owner intended as authoritative is not established.
- The `AC11_D10_M04_OWNER_DECISION_RECORD.md` is not referenced by hash or path in the authoritative Owner Decisions Log; M-13 references it by name only.
- Whether `ddb5e58c…` (R1) or `f9601335…` (R2) should be treated as the provenance source for M-04's DGP citation is an open provenance question, not resolved by this forensic reconstruction.
- RC2 manifest governance (OD-2 open): neither `28913cf6…` nor `e86c052e…` is recognized as canonical RC2 manifest.
- Canonical runner identity remains open (OD-1: Version B not approved, not definitively excluded).

---

## 10. Verification that no records were modified and no computation was performed

- **Authoritative Owner Decisions Log** (`D:\ft_userdata\AC11_REVIEW_HANDOFF\04_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md`): read-only inspected during this task. Measured identity at the time of inspection: SHA-256 `06F16B51F20B36A07CAD25E016A3754AC3DB0E5D5E944A5ABEE632A5D384F44A`, 24,920 bytes. This establishes the current measured identity but does not, by itself, establish a separate before-and-after comparison. The log was not modified during this task.
- **No source code, preregistration, manifest, release lock, or runner file was modified.** All inspections were read-only.
- **No confirmatory, diagnostic, Monte Carlo, statistical, or any other computation was executed.** No ExperimentGate invoked, no RNG consumed, no `test_manifest_gate.py` run.
- **No commits or pushes to GitHub.**
- **No STOP files changed.**
- **Only two new files created** in `D:\ft_userdata\`:
  1. `AC11_D10_M13_FORENSIC_RECONSTRUCTION_REPORT.md` (this report)
  2. `AC11_D10_M13_APPEND_ONLY_ERRATUM_DRAFT.md` (separate erratum draft; not appended to the authoritative log)

SHA-256 and size for both new files are recorded in Section 11 after their creation.

---

## 11. Final document hash and size — external measurement only

The earlier self-attestation embedded in this document (SHA-256 `50AD10A3D47FB46770F199F081381E3BE891E09F4A08A7C6F61FF89B46520174`, size 19,756 bytes) **did not match the bytes inspected by the separate reviewer**. The inspected bytes measured `402209A46CC802CFADE9573198566E06DD880B6CA3C1E5DAFD5339B0B4D4B43E` at 19,864 bytes — that is the pre-correction measurement; this section itself is part of the correction, so neither value is a hash of the final document. The stale self-attestation is preserved in this historical account and is **not** a valid hash of this document.

**Previously reported pre-correction identity (this forensic report).** SHA-256 `402209A46CC802CFADE9573198566E06DD880B6CA3C1E5DAFD5339B0B4D4B43E`, 19,864 bytes — supplied by the correction-stage completion report; authentic old bytes were not located by the separate reviewer for independent re-verification. This is not the current forensic-report identity and was not independently verified.

**Companion erratum — previously reported pre-correction identity.** SHA-256 `46D53EBD359A8039FAF834FD7B08CA03CA60083F2C8C69B09496F58C16ADCA6A`, 10,943 bytes — supplied by the correction-stage completion report; authentic old bytes were not located by the separate reviewer for independent re-verification. This is disclosed in the erratum as unverified historical metadata; it is not the current erratum identity and was not independently verified.

**Full-diff limitation.** Because authentic pre-correction bytes for both documents were not located, complete byte-level diff verification between pre-correction and final states is unavailable. No old text was reconstructed from memory or summaries. This is a verification limitation, not evidence that the final files are incorrect.

No self-hash is inserted here: a SHA-256 value placed inside the same document it purports to hash would be circular and misleading as a self-attestation. The final document's SHA-256 and byte size must therefore be calculated **externally, after the final write**. The externally measured final values are recorded in the completion response, not inside this document. The same applies to the companion erratum draft: no final self-hash appears here for either file.

---

## 12. Conclusion

M-13 is a verified defect: the M-04 supporting record (`AC11_D10_M04_OWNER_DECISION_RECORD.md`) exists in copies that attribute different serial-runner identities (`ddb5e58c…513f` = R1, current handoff serial-runner file identity; `f9601335…353ec` = R2, historical serial-runner copy located in the RC2 canonical-code directory) to the same `run_ac11_confirmatory.py` / `DGP_SIZE_VALID_CI` references, with mismatched line numbers (491/500/509 vs 469/478/487) and both labeling the runner "canonical RC2." The defect is confined to descriptive provenance. The M-04 Option 1 (`METHOD_INAPPLICABLE`) classification remains supported by the primary sources (frozen §3.7 and the AC-P6 → AC-N8 delegation in `dgp_ac.py` lines 314–316). The correct remedy is a narrow factual erratum (separate draft), not M-04 reconsideration and not modification of the authoritative Owner Decisions Log.

---

## 13. Deferred questions DQ-1 through DQ-5 — remain OPEN / UNRESOLVED

DQ-1 through DQ-5 remain OPEN / UNRESOLVED. This M-13 documentation correction does not resolve any DQ.

The five deferred questions below are taken from Section 7 of the Owner Decision Package (D-A / D-B Consolidated). Their descriptions and statuses reflect that controlling source. M-13 correction does not resolve, close, renumber, merge, or approve any DQ.

### 13.1 DQ-1 — Approved task manifest and exact hash

**Description:** The final task manifest is `NOT APPROVED` (Owner Log D10 L220–223; M-04 L216: "275 is a working applicable task-set count … not an approved final manifest denominator"). Descriptive reconstructed task-set hashes exist (`AC11_D10_unpacked\AC11_D10_TASK_SET_HASHES.json`) for 278/275/64/211/23/188/3, each marked `NEWLY RECONSTRUCTED — NOT APPROVED`. Task manifest approval and denominator selection are separate decisions, not part of OD-1–OD-5 scope.

**Current status:** UNRESOLVED (deferred). Required before use: owner approval of an exact task manifest with serialization and hash; acceptance-evaluable task identity set drawn from the approved manifest only.

**M-13 does not resolve or close DQ-1:** The M-13 forensic correction concerns serial-runner provenance in the M-04 supporting record only; it does not approve a task manifest or exact hash.

### 13.2 DQ-2 — Multiplicity denominator

**Description:** No approved denominator exists. Counts 278/275/211/188/148/153 are descriptive/working; the 148-versus-153 difference of 5 is unexplained statically. Preregistration L215: Holm applicability not established. Policy L58/L69: no automatic FWER control.

**Current status:** UNRESOLVED (deferred). Multiplicity denominator requires a separate preregistered rule via governed amendment; it is not an identity/seed/manifest/lock decision.

**M-13 does not resolve or close DQ-2:** M-13 does not select or approve any multiplicity denominator.

### 13.3 DQ-3 — Report-only beta1 = 0.10 tasks and the three METHOD_INAPPLICABLE subsampling tasks

**Description:** Report-only beta1 = 0.10 tasks are exploratory (preregistration L59), not acceptance-bearing. The three METHOD_INAPPLICABLE subsampling tasks (3 × AC-P6 × subsampling_studentized) are excluded per M-04 Option 1, but the M-04 supporting record mixes two serial-runner identities (M-13, VERIFIED defect pending append-only erratum), so task-category treatment remains subject to the unresolved classification/manifest questions.

**Current status:** UNRESOLVED (deferred). Task-category treatment is a manifest/acceptance decision (D-D), not an OD-1–OD-5 identity decision.

**M-13 does not resolve or close DQ-3:** M-13 does not classify tasks or settle the multiplicity/manifest questions that DQ-3 depends on.

### 13.4 DQ-4 — 148 versus 153 discrepancy

**Description:** Difference of 5 between unique `(dgp_id, method_name)` pairs (148) and the legacy count "153 compute cells per series" is unexplained in static evidence.

**Current status:** UNRESOLVED (deferred). Reconciliation requires an artifact or owner ruling; it is not part of runner-identity scope.

**M-13 does not resolve or close DQ-4:** M-13 does not reconcile the 148-versus-153 discrepancy; it remains open. DQ-4 (148 vs 153) is explicitly described above and is unresolved.

### 13.5 DQ-5 — M-04 supporting-record serial-runner identity mismatch / provenance issue

**Description:** `AC11_D10_M04_OWNER_DECISION_RECORD.md` L31/L38 cites canonical serial `ddb5e58c…` (`DGP_SIZE_VALID_CI` lines 491/500/509) while the RC2-folder serial `f9601335…` has the same entries at lines 469/478/487. VERIFIED defect; closure evidence = append-only erratum.

**Current status:** UNRESOLVED (deferred). Supporting-record correction is a documentation/remediation action, not an OD-1–OD-5 decision; D-D must not treat M-04 as manifest provenance until corrected.

**M-13 does not resolve or close DQ-5:** M-13 is itself the documentation of this defect; the M-13 correction does not close DQ-5. Closure requires a separate owner-approved append-only erratum formally applied.

**Explicit statement:** DQ-1 through DQ-5 remain OPEN / UNRESOLVED. This M-13 documentation correction does not resolve any DQ.
