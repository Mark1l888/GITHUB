# AC-11 D10 Stage M-13 — Append-Only Erratum Draft (PROPOSED — NOT APPROVED — NOT EFFECTIVE)

**Project:** HYBRID 3.0 — Phase AC-11 CI Confirmatory Validation  
**Stage:** D10 — M-13 Errata  
**Erratum ID:** M-13-ERRATUM-DRAFT-001  
**Status:** DRAFT — NOT APPROVED — NOT EFFECTIVE — FOR OWNER REVIEW ONLY  
**Date:** 2026-12-06  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED; stop files = STOP  
**Document relationship:** SEPARATE document. This erratum is NOT appended to `AC11_OWNER_DECISIONS_LOG.md`. It does not modify, replace, or rewrite the original M-04 entry (D10, lines 186–224 of the Owner Decisions Log). It does not approve any amendment, manifest, runner, release lock, or execution.

---

## 1. Purpose

This draft proposes a narrow, factual, append-only erratum correcting a verified serial-runner identity mismatch in the M-04 supporting record (`AC11_D10_M04_OWNER_DECISION_RECORD.md`), identified as defect M-13 in the Owner Decisions Log (lines 342–352). The erratum corrects provenance attribution only; it does not alter the M-04 decision, its rationale, or any historical wording.

---

## 2. Original M-04 supporting-record defect (precisely identified)

### 2.1 Defect statement

The M-04 supporting record `AC11_D10_M04_OWNER_DECISION_RECORD.md` exists in multiple copies that attribute different serial-runner identities to the same `run_ac11_confirmatory.py` / `DGP_SIZE_VALID_CI` references, while both copies apply the source record's own label "canonical RC2" to the cited runner:

| Copy location | File size | L31 (S4) `DGP_SIZE_VALID_CI` lines cited | L38 `run_ac11_confirmatory.py` SHA-256 cited | Serial-runner identity implied |
|---------------|-----------|------------------------------------------|----------------------------------------------|-------------------------------|
| `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_M04_OWNER_DECISION_RECORD.md` | 14,084 bytes | 491, 500, 509 | `ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f` | R1 — current handoff serial-runner file identity |
| `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_M04_OWNER_DECISION_RECORD.md` | 14,084 bytes | 491, 500, 509 | `ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f` | R1 — current handoff serial-runner file identity (R1; byte-identical copy) |
| `D:\ft_userdata\AC11_D10_unpacked\AC11_FORMAL_AMENDMENT_EXTERNAL_AUDIT\05_M04_DECISION_RECORD\AC11_D10_M04_OWNER_DECISION_RECORD.md` | 14,058 bytes | 469, 478, 487 | `f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec` | R2 — historical serial-runner copy located in the RC2 canonical-code directory (R2) |

The two line-number sets are mutually exclusive: 491/500/509 match R1's actual AC-P6 map-key entries; 469/478/487 match R2's actual AC-P6 map-key entries. A single `run_ac11_confirmatory.py` reference cannot simultaneously have both SHA-256 identities and both line-number sets.

Physical-copy diff between copy 1 and copy 3: exactly five lines differ — 31, 38, 59, 60, and 61. The 26-byte size difference (14,084 vs 14,058 bytes) is entirely at line 38 (copy 1 adds the `(canonical RC2, verified.)` qualifier there); the digest strings and line-number strings on the other changed lines are equal in length.

### 2.2 What is mixed / incorrectly attributed

- Both S4 table rows (L31) in every copy use the source record's own label `Canonical RC2 \`run_ac11_confirmatory.py\``. Only copy 1's L38 adds the qualifier `(canonical RC2, verified.)`; copy 3's L38 cites the R2 digest without that qualifier. These are labels in the source record, not owner approval of any runner.
- Copy 3 is the historical serial-runner copy located in the RC2 canonical-code directory. Its own cited line references 469/478/487 are consistent with R2. The disagreement is between physical copy sets, not within copy 3.

No single copy contains both hashes; the mix-up exists across copies of the same supporting record. M-13 (Owner Decisions Log lines 342–352) correctly identifies this as an unresolved defect.

---

## 3. Correct serial-runner identities and hashes

| Identity | Path | SHA-256 | Size (bytes) | Notes |
|----------|------|---------|--------------|-------|
| R1 — current handoff serial-runner file identity | `D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory.py` | `DDB5E58C782587E4841192A68182E6B87E19C4F616BE8E967C8AC7D5543F513F` | 65,320 | AC-P6 × subsampling_studentized entries at `DGP_SIZE_VALID_CI` map-key lines 491, 500, 509 |
| R2 — historical serial-runner copy located in the RC2 canonical-code directory | `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\run_ac11_confirmatory.py` | `F9601335AE5C56BE0E6DF4899203F0FD3766D9D0E3CEE9A12E67CD33C4F353EC` | 53,474 | Historical copy; AC-P6 × subsampling_studentized entries at map-key lines 469, 478, 487 |
| Version A parallel runner (identity control, not part of defect) | `D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory_parallel.py` | `6B1897858D944DC7D9F534BC7E7F5A41014B428CD28A304F3A473FEC3EDE809D` | 112,375 | Must not be conflated with either serial runner |
| Version B parallel runner (identity control, not part of defect) | Reference hash only | `88E1D4F4CCFF43DCD8BF5732B523B4DF7626A799F4ED2C22AAD21DF8760EE9F0` | — | Must not be conflated with either serial runner |

R1 ≠ R2 (different hashes, different sizes, different line numbers). R3 and R4 are parallel runners, distinct from R1 and R2, and are not implicated in M-13.

**Map-key vs method-literal line precision.** The line numbers cited in the M-04 record (L31) and in Section 3 of this erratum are the AC-P6 `DGP_SIZE_VALID_CI` **map-key** lines, not the direct line positions of the `subsampling_studentized` method literals:
- R1: map keys 491, 500, 509; `subsampling_studentized` literals 497, 506, 515.
- R2: map keys 469, 478, 487; `subsampling_studentized` literals 475, 484, 493.
The map-key and literal lines differ; map-key references must not be described as the line positions of the `subsampling_studentized` literals.

---

## 4. Verified facts vs interpretations

### Verified facts
- `AC11_D10_M04_OWNER_DECISION_RECORD.md` exists in at least three physical copies (two byte-identical, one differing), with different serial-runner SHA-256 values cited at L38 and different `DGP_SIZE_VALID_CI` line numbers cited at L31 (S4).
- R1 and R2 are different files with different SHA-256 digests and sizes; their AC-P6 × subsampling_studentized entries occur at different line numbers.
- The Owner Decisions Log M-04 D10 entry (lines 186–224) and M-13 entry (lines 342–352) are part of the authoritative log and were not modified. Measured authoritative-log identity supporting the audit's read-only verification: SHA-256 `06F16B51F20B36A07CAD25E016A3754AC3DB0E5D5E944A5ABEE632A5D384F44A`, 24,920 bytes. This single measured hash supports the read-only check; it does not by itself prove every historical state.
- `dgp_AC_P6_heavy_tails` (`dgp_ac.py` lines 314–316) delegates to `dgp_AC_N8_heavy_tails` — verified by direct reading of the current handoff source in this separate reviewer session.
- Frozen preregistration §3.7 explicitly names AC-N6, AC-N8, AC-N12 and does not mention AC-P6.

### Interpretations (not facts)
- The characterization of the M-04 classification as an "owner interpretation extending §3.7 to AC-P6 by structural inheritance" is an interpretation recorded in M-04 D10 line 196 and the M-04 supporting record section 3; it is not a verbatim preregistration clause.
- Whether `ddb5e58c…` (R1) or `f9601335…` (R2) should be treated as the authoritative provenance source for M-04's DGP citation is an open provenance question; this erratum does not select either.
- OD-1 does not approve Version B as canonical parallel runner, nor definitively exclude it; canonical runner identity remains open.
- OD-2 does not recognize either `28913cf6…` or `e86c052e…` as canonical RC2 manifest.

---

## 5. Original M-04 decision and historical wording — preserved unchanged

The original M-04 entry (Owner Decisions Log D10, lines 186–224) is reproduced below as an abridged, paraphrased excerpt for reference only — it is **not** a verbatim quotation, quotation marks are not used to claim verbatim text, and the original entry is unchanged. This erratum does **not** edit, remove, replace, or rewrite it:

> **Entry D10 — AC-P6 × Subsampling Applicability (Decision M-04)**  
> **Formulation:** How should the three AC-P6 × `subsampling_studentized` task entries (beta1 = 0.10, 0.20, 0.40) be classified for confirmatory computation and PASS evaluation?  
> **Option taken:** Option 1 — Classify all three AC-P6 × `subsampling_studentized` task entries as `METHOD_INAPPLICABLE` (Decision M-04).  
> **Rationale:** Frozen preregistration v1.4.0 §3.7 explicitly identifies AC-N6, AC-N8 and AC-N12 as excluded from the applicable subsampling scope. Canonical RC2 implementation delegates AC-P6 to the AC-N8 heavy-tail DGP generator. The owner therefore selects the same inapplicability classification for AC-P6. AC-P6 is not explicitly named in frozen §3.7. Applying the AC-N8 subsampling restriction to AC-P6 is an explicit owner interpretation based on implementation-level DGP delegation, not literal frozen-preregistration wording.

This erratum leaves that entry exactly as recorded, per the append-only convention (prior entries are never edited or removed).

---

## 6. M-04 classification rationale — validity assessment

**The M-04 Option 1 (`METHOD_INAPPLICABLE`) classification rationale remains valid.** The rationale rests on:

1. Frozen preregistration v1.4.0 §3.7 (AC-N6/N8/N12 exclusion; AC-P6 not named — owner interpretation).
2. AC-P6 → AC-N8 delegation in `dgp_ac.py` lines 314–316 (verified by direct reading).
3. Documented prior-investigation blocker under tested b=4–30 conditions at n=300 for the specified DGPs (AC-N6, AC-N8, AC-N12) and Monte Carlo CI criteria (§5.2): no tested b works on AC-N6/N8/N12 at any level. Simple DGPs can work with DGP-appropriate b values of 8–15. §5.2 documents these prior-investigation results under tested conditions; it is not universal mathematical proof. The disclaimer against claiming universal mathematical impossibility for any future method without a corresponding proof is in §4.2, line 139.

None of these supports depends on the serial-runner identity cited in the supporting record. The M-13 defect is a provenance-citation error; it does not invalidate the M-04 decision or its reasoning. No reconsideration of M-04 is required on account of M-13.

---

## 7. Issues left intentionally open

This erratum does not resolve, and leaves open:

1. **Which manifest governs RC2** (OD-2 open): neither `28913cf6…` nor `e86c052e…` is recognized as canonical RC2 manifest on the current evidence chain.
2. **Canonical runner identity** (OD-1 open): neither Version A nor Version B parallel runner is approved as canonical; no serial runner is designated canonical by OD-1–OD-5.
3. **Which copy of `AC11_D10_M04_OWNER_DECISION_RECORD.md` is authoritative**: the file is not indexed in the handoff manifest; which copy (if any) the owner intends as the provenance source is not established by this erratum.
4. **Whether `ddb5e58c…` (R1) or `f9601335…` (R2) should anchor M-04's DGP citation**: left as a provenance question for owner/governance determination.
5. **Final task manifest denominator (275)**: remains `PENDING FINAL MANIFEST APPROVAL`; not an approved denominator (M-04 record section 8).
6. **OD-3 release-lock gap remains open**: no release lock is recognized as authoritative for any runner that may eventually be selected and explicitly owner-approved, against frozen preregistration v1.4.0.
7. **OD-4 seed-formula conflict**: noted as a separate unresolved issue; this erratum proposes no amendment to OD-4 and changes nothing in OD-4.

---

## 8. Provenance caveats: reconstruction-report checksum discrepancy and independence

**Reconstruction-report checksum discrepancy.** The earlier version of the companion forensic reconstruction report carried a self-declared SHA-256 (`50AD10A3D47FB46770F199F081381E3BE891E09F4A08A7C6F61FF89B46520174`) and size (19,756 bytes) that did not match the bytes inspected by the separate reviewer (inspected at that time: `402209A46CC802CFADE9573198566E06DD880B6CA3C1E5DAFD5339B0B4D4B43E`, 19,864 bytes). That stale self-attestation is not a valid current hash and is not reproduced here as one. The report has been corrected to state that its final SHA-256 and size must be calculated externally after the final write; the final values are reported in the completion response, not inside either document.

**Independence.** The earlier verification described as independent in the same-lineage OpenCode material was **not** external independent confirmation. The current work is a separate reviewer session that rechecked the primary files directly; during that session one adversarial subagent check was used for five key findings, and each finding was then rechecked against primary sources. This delegation detail was disclosed in the prior reviewer narrative but was not independently corroborated by a persistent audit artifact available in the inspected workspace. No institutional or external independence is claimed for any earlier verification lineage.

---

## 9. Remedy statement

**Correct remedy: narrow factual erratum only.** The M-04 decision itself does not require reconsideration. The erratum corrects the serial-runner provenance attribution in the supporting record, distinguishes verified facts from interpretations, preserves the original M-04 entry unchanged, states that the M-04 classification rationale remains valid, and leaves the issues in Section 7 open.

This draft is **NOT approved**, **NOT effective**, and **NOT appended** to `AC11_OWNER_DECISIONS_LOG.md`. It is a separate document submitted for owner review. No governance state is changed by this draft. No confirmatory execution is authorized.

---

## 10. Related references

- Owner Decisions Log: `D:\ft_userdata\AC11_REVIEW_HANDOFF\04_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md` (M-04 at D10 lines 186–224; M-13 at lines 342–352; unchanged)
- M-04 supporting record copies: listed in Section 2.1 above
- Forensic reconstruction report: `D:\ft_userdata\AC11_D10_M13_FORENSIC_RECONSTRUCTION_REPORT.md` (companion document)
- OD-1 through OD-5 (Owner Decisions Log lines 248–338): do not resolve M-13 and do not authorize its correction

---

## 11. Deferred questions DQ-1 through DQ-5 — remain OPEN / UNRESOLVED

DQ-1 through DQ-5 remain OPEN / UNRESOLVED. This M-13 documentation correction does not resolve any DQ.

The five deferred questions below are taken from Section 7 of the Owner Decision Package (D-A / D-B Consolidated). Their descriptions and statuses reflect that controlling source. M-13 correction does not resolve, close, renumber, merge, or approve any DQ.

### 11.1 DQ-1 — Approved task manifest and exact hash

**Description:** The final task manifest is `NOT APPROVED` (Owner Log D10 L220–223; M-04 L216: "275 is a working applicable task-set count … not an approved final manifest denominator"). Descriptive reconstructed task-set hashes exist (`AC11_D10_unpacked\AC11_D10_TASK_SET_HASHES.json`) for 278/275/64/211/23/188/3, each marked `NEWLY RECONSTRUCTED — NOT APPROVED`. Task manifest approval and denominator selection are separate decisions, not part of OD-1–OD-5 scope.

**Current status:** UNRESOLVED (deferred). Required before use: owner approval of an exact task manifest with serialization and hash; acceptance-evaluable task identity set drawn from the approved manifest only.

**M-13 does not resolve or close DQ-1:** The M-13 erratum concerns serial-runner provenance in the M-04 supporting record only; it does not approve a task manifest or exact hash.

### 11.2 DQ-2 — Multiplicity denominator

**Description:** No approved denominator exists. Counts 278/275/211/188/148/153 are descriptive/working; the 148-versus-153 difference of 5 is unexplained statically. Preregistration L215: Holm applicability not established. Policy L58/L69: no automatic FWER control.

**Current status:** UNRESOLVED (deferred). Multiplicity denominator requires a separate preregistered rule via governed amendment; it is not an identity/seed/manifest/lock decision.

**M-13 does not resolve or close DQ-2:** M-13 does not select or approve any multiplicity denominator.

### 11.3 DQ-3 — Report-only beta1 = 0.10 tasks and the three METHOD_INAPPLICABLE subsampling tasks

**Description:** Report-only beta1 = 0.10 tasks are exploratory (preregistration L59), not acceptance-bearing. The three METHOD_INAPPLICABLE subsampling tasks (3 × AC-P6 × subsampling_studentized) are excluded per M-04 Option 1, but the M-04 supporting record mixes two serial-runner identities (M-13, VERIFIED defect pending append-only erratum), so task-category treatment remains subject to the unresolved classification/manifest questions.

**Current status:** UNRESOLVED (deferred). Task-category treatment is a manifest/acceptance decision (D-D), not an OD-1–OD-5 identity decision.

**M-13 does not resolve or close DQ-3:** M-13 does not classify tasks or settle the multiplicity/manifest questions that DQ-3 depends on.

### 11.4 DQ-4 — 148 versus 153 discrepancy

**Description:** Difference of 5 between unique `(dgp_id, method_name)` pairs (148) and the legacy count "153 compute cells per series" is unexplained in static evidence.

**Current status:** UNRESOLVED (deferred). Reconciliation requires an artifact or owner ruling; it is not part of runner-identity scope.

**M-13 does not resolve or close DQ-4:** M-13 does not reconcile the 148-versus-153 discrepancy; it remains open. DQ-4 (148 vs 153) is explicitly described above and is unresolved.

### 11.5 DQ-5 — M-04 supporting-record serial-runner identity mismatch / provenance issue

**Description:** `AC11_D10_M04_OWNER_DECISION_RECORD.md` L31/L38 cites canonical serial `ddb5e58c…` (`DGP_SIZE_VALID_CI` lines 491/500/509) while the RC2-folder serial `f9601335…` has the same entries at lines 469/478/487. VERIFIED defect; closure evidence = append-only erratum.

**Current status:** UNRESOLVED (deferred). Supporting-record correction is a documentation/remediation action, not an OD-1–OD-5 decision; D-D must not treat M-04 as manifest provenance until corrected.

**M-13 does not resolve or close DQ-5:** M-13 is itself the documentation of this defect; the M-13 correction does not close DQ-5. Closure requires a separate owner-approved append-only erratum formally applied.

**Explicit statement:** DQ-1 through DQ-5 remain OPEN / UNRESOLVED. This M-13 documentation correction does not resolve any DQ.

---

## 12. Document identity, pre-correction identity, and full-diff limitation

**Current erratum identity.** This document is a DRAFT — NOT APPROVED — NOT EFFECTIVE. Its SHA-256 and byte size are calculated externally after the final write; no self-hash is inserted in this document. The externally measured final values are reported in the completion response.

**Previously reported pre-correction identity (this erratum).** Previously reported pre-correction identity, supplied by the correction-stage completion report; original bytes were not located for independent re-verification: SHA-256 `46D53EBD359A8039FAF834FD7B08CA03CA60083F2C8C69B09496F58C16ADCA6A`, 10,943 bytes. This is not the current erratum identity, was not independently verified, and is not a circular self-hash.

**Companion forensic report — previously reported pre-correction identity.** SHA-256 `402209A46CC802CFADE9573198566E06DD880B6CA3C1E5DAFD5339B0B4D4B43E`, 19,864 bytes — supplied by the correction-stage completion report; authentic old bytes were not located by the separate reviewer for independent re-verification. Disclosed in the forensic report as unverified historical metadata; not the current forensic-report identity.

**Full-diff limitation.** Because authentic pre-correction bytes for both documents were not located, complete byte-level diff verification between pre-correction and final states is unavailable. No old text was reconstructed from memory or summaries. This is a verification limitation, not evidence that the final files are incorrect.

---

**End of erratum draft. Status: DRAFT — NOT APPROVED — NOT EFFECTIVE.**
