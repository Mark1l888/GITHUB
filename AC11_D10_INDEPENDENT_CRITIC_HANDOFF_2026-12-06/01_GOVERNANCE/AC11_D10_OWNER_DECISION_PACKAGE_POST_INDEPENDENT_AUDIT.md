# AC-11 D10 — OWNER DECISION PACKAGE (post independent runner identity audit)

**Project:** HYBRID 3.0 / AC-11  
**Prepared by:** independent technical auditor (role: technical auditor / analyst of protocol identity)  
**Date:** 2026-12-05  
**Status:** DRAFT FOR OWNER REVIEW ONLY — no owner decision has been made, no amendment approved, no canonical runner selected, no manifest or governance changed.

---

## STATUS LEGEND (used throughout this package)

- `FACT` — directly re-read and/or re-hashed from a primary file in this review; independently confirmed against the primary source.
- `INFERENCE` — reasoned from verified facts; not executed; not a substitute for owner judgment.
- `UNRESOLVED` — not determinable from available static evidence; owner input or new artifact required.
- `OWNER DECISION REQUIRED` — only the project owner can decide; the auditor is not authorized to decide.

---

## 1. EXECUTIVE CONCLUSION

The independent audit (file `D:\ft_userdata\AC11_D10_INDEPENDENT_PARALLEL_RUNNER_IDENTITY_AUDIT.md`, SHA-256 `80528A2B2613CC402B71A3E28026EF1E28D69D6578646E81D4355C6983864099`, verified match with the expected hash) reached the verdict:

> **NEITHER VERSION — CANONICAL IDENTITY NOT ESTABLISHED**

This package does **not** select a runner, does **not** approve an amendment, does **not** change a manifest or governance state, and does **not** override D1. It prepares five owner decision cards (D-A through D-E), a missing-evidence register, decision dependencies, a decision record template, consequence analysis, and a list of conditions that must remain unchanged pending separate authorization.

Key positions carried forward from the audit (unchanged):
- `NEITHER VERSION — CANONICAL IDENTITY NOT ESTABLISHED`.
- AC-11 PASS not established.
- Layer 3 authorization NOT PRESENT.
- Research Status = PAUSED; STOP files = STOP; `can_run_confirmatory` = NOT ALLOW; Gate/Registry/critic signoff unchanged; critic signoff = PENDING.
- No runner was executed; no statistical computation was performed; no protected artifact was modified.

---

## 2. INDEPENDENT AUDIT VERDICT AND ITS EXACT MEANING

### 2.1 Exact verdict

`NEITHER VERSION — CANONICAL IDENTITY NOT ESTABLISHED` (confirmed in audit §1, §11, §16).

### 2.2 What the verdict means (verbatim positions from the audit)

| Position | Source (audit section) | Status |
|---|---|---|
| Version B cannot be automatically canonical because it is named in Owner Log D1 line 27 and located in the D1-designated RC2 folder | §1.1, §16 | FACT |
| Version A cannot be automatically canonical because it is technically compatible with serial runner and linked to release lock | §1.1, §16 | FACT |
| Lock consistency is not protocol approval | §1.2, §6 | FACT / INFERENCE |
| Historical provenance is not technical correctness | §1.1–1.2, §5.2 | INFERENCE |
| Technical compatibility is not normative identity | §1.2, §5.3 | INFERENCE |
| Source similarity does not prove execution equivalence | §4, §5.3, §6 | FACT (prereg L281 requires exact float equivalence; not executed) |
| D1 is not cancelled or reinterpreted by this audit | §1.1, §11, §16 | FACT |
| AC-11 PASS not established | §14 | FACT |
| Layer 3 authorization absent | §7, §14 | FACT |

### 2.3 What the verdict does NOT mean

- It is not a selection of Version A.
- It is not a selection of Version B.
- It is not an override or cancellation of D1.
- It is not a finding that either version "works" or "fails" at runtime (no execution performed).
- It is not a recommendation to the owner (the audit explicitly states "No resolution is selected" in §11).

---

## 3. VERIFIED ARTIFACT IDENTITY TABLE

All hashes recomputed with `Get-FileHash -Algorithm SHA256`; sizes with `Get-Item.Length`. Sources: main audit §2; EVIDENCE_CODE §1; EVIDENCE_PROVENANCE §0, §1, §1.2.

| # | Role | Exact path | SHA-256 | Bytes | Lines | Verified by |
|---|---|---|---|---:|---:|---|
| 1 | Version A parallel runner (representative) | `D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory_parallel.py` | `6B1897858D944DC7D9F534BC7E7F5A41014B428CD28A304F3A473FEC3EDE809D` | 112,375 | 2,458 | Main audit §2; EVIDENCE_CODE §1 |
| 2 | Version B parallel runner (representative) | `D:\ft_userdata\AC11_COMPREHENSIVE_REMEDIATION_20261201\baseline\code\run_ac11_confirmatory_parallel.py` | `88E1D4F4CCFF43DCD8BF5732B523B4DF7626A799F4ED2C22AAD21DF8760EE9F0` | 100,918 | 2,208 | Main audit §2; EVIDENCE_CODE §1 |
| 3 | Version B, RC2-designated directory copy | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\run_ac11_confirmatory_parallel.py` | `88E1D4F4CCFF43DCD8BF5732B523B4DF7626A799F4ED2C22AAD21DF8760EE9F0` | 100,918 | — | Main audit §2; EVIDENCE_PROVENANCE §1.2 |
| 4 | Canonical serial runner | `D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory.py` | `DDB5E58C782587E4841192A68182E6B87E19C4F616BE8E967C8AC7D5543F513F` | 65,320 | 1,477 | Main audit §2; EVIDENCE_CODE §1 |
| 5 | Stale serial listed in RC2 manifest | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\run_ac11_confirmatory.py` | `F9601335AE5C56BE0E6DF4899203F0FD3766D9D0E3CEE9A12E67CD33C4F353EC` | 53,474 | — | Main audit §2; EVIDENCE_PROVENANCE §1.2 |
| 6 | Current RC3 staging parallel (third identity) | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3\code\run_ac11_confirmatory_parallel.py` | `B78890EDA653F7CED9CDB8545EFA37ABF4AA8744620E05207B5E188220F5FF42` | 126,394 | — | Main audit §2; EVIDENCE_PROVENANCE §1.2 |
| 7 | Frozen preregistration v1.4.0-AC11 | `D:\ft_userdata\AC11_REVIEW_HANDOFF\01_PREREGISTRATION\AC11_PREREGISTRATION_V1_4_0_AC11.md` | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | 26,974 | — | Main audit §2; EVIDENCE_PROVENANCE §0 |
| 8 | RC3 draft preregistration v1.4.1-RC3-DRAFT | `D:\ft_userdata\AC11_REVIEW_HANDOFF\01_PREREGISTRATION\AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md` | `92CE9ADAA119624B3143E61C89D72E4F08D1CD8B0A079C9C3554AB71436799D7` | 41,799 | — | Main audit §2; EVIDENCE_PROVENANCE §0 |
| 9 | Release lock | `D:\ft_userdata\AC11_REVIEW_HANDOFF\01_PREREGISTRATION\AC11_RELEASE_LOCK.json` | `EA3582A81598327C868B57EE51383AF2E5A692A3CD97883A5DEE51836DFD546C` | 1,190 | — | Main audit §2; EVIDENCE_PROVENANCE §0, §3 |
| 10 | Authoritative Owner Decisions Log | `D:\ft_userdata\AC11_REVIEW_HANDOFF\04_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md` | `FADACE267240C57445A67BB48BFA2D67644696CEF7B278462F544553106179BB` | 16,370 | 246 | Main audit §2; EVIDENCE_PROVENANCE §0; EVIDENCE_CRITIC §1 |
| 11 | Handoff index | `D:\ft_userdata\AC11_REVIEW_HANDOFF\09_INDEX_AND_HASHES\AC11_REVIEW_HANDOFF_INDEX.md` | `5053C2E3A6DC7693D05297FF9ACDC04BC4831F11AD9478352C141176065E5DA3` | 26,382 | — | Main audit §2; EVIDENCE_PROVENANCE §0 |

### 3.1 Manifests (declared `_manifest_hash` vs own file SHA-256)

**Critical terminology (FACT, verified):** `28913cf6…` and `e86c052e…` are **declared `_manifest_hash` values** (self-hashes over listed module-entry digests), **not** the SHA-256 of the JSON file that contains them. No manifest file whose own SHA-256 was computed equals either declared self-hash (EVIDENCE_PROVENANCE §0, §1).

| Declared `_manifest_hash` | Manifest file path | Own file SHA-256 | Bytes | Parallel listed | Serial listed | Module count |
|---|---|---|---:|---|---|---:|
| `28913CF65FBF3E4366B1A2B37C836F02D205A5F30B286F18746FABB05DC5A1BA` | `…\rc2-fixed\code\SHA256_MANIFEST.json` | `A8BD608E27DB51CC2B6EF675D45A9B087A0A3FDF654327B9DA10445A9053066D` | 835 | Version B `88E1D4F4…` | stale `F9601335…` | 8 modules |
| `28913cf6…` (root form) | `…\rc2-fixed\AC11_SOURCE_MANIFEST_SHA256.json` | `9E84EBD54B45C65EB3B3AF888C2B4212518C3B20E16D210C7465ABA376BA5634` | 837 | Version B `88E1D4F4…` | stale `F9601335…` | 8 modules |
| `E86C052E35CF85EBA42896E3CF97BA4567F38A86622C7B89E8F7083784CECA2B` | `…\05_SEEDS_AND_MANIFESTS\AC11_SOURCE_MANIFEST_SHA256.json` | `DA703AF188ED7611755B69D6609A3DC75D6FF34D4B5B051FAC67ADDD3E2E1B62` | 932 | Version A `6B189785…` | canonical `DDB5E58C…` | 9 modules |
| `E86C052E…` (GitHub form) | `…\05_SEEDS_AND_MANIFESTS\SHA256_MANIFEST.json` | `DA703AF1…` (identical file) / `188F7B579BD1582185186448A397E5A110E5EFE94996FDEFC8EFCA1A30E968CD` (921 B) | 932 / 921 | Version A `6B189785…` | canonical `DDB5E58C…` | 9 modules |
| `B7CB6203D06737518C1F00E5FE6D0C1C60D4966472C7EB13DFACB2084733A749` | `…\rc3\code\AC11_SOURCE_MANIFEST_SHA256.json` | `B3785ACFA9B97931325B038327B831D9080ECCA759A7A139A4FA63319E5B6874` | 1,160 | `B78890ED…` (neither A nor B) | `844C28C4…` | 9 modules (current RC3 staging) |

**Association verified by direct re-hash of runner modules (EVIDENCE_PROVENANCE §1.2):** Version A file hash = `6B189785…` is listed under `e86c052e…`; Version B file hash = `88E1D4F4…` is listed under `28913cf6…`; current RC3 staging parallel `B78890ED…` is listed under `b7cb6203…`.

### 3.2 Release lock fields (verbatim, EVIDENCE_PROVENANCE §3)

| Line | Key | Value |
|---|---|---|
| 2 | `code_version` | `v1.4.1-rc3` |
| 3 | `created_utc` | `2026-11-29T00:00:00Z` |
| 4 | `lock_schema` | `AC11_RELEASE_LOCK_v1` |
| 5 | `lock_version` | `v1.4.1-rc3` |
| 8 | `preregistration.filename` | `AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md` |
| 9 | `preregistration.sha256` | `92ce9ada…36799d7` |
| 11 | `protocol_version` | `v1.4.1-RC3-DRAFT` |
| 13–19 | `seed_allocation` | `cal=2026112702`, `confirm_A=555774268`, `confirm_B=2026112704`, `consumed_prohibited=[2026112703]`, `dev=2026112701` |
| 22 | `source_manifest.filename` | `code/AC11_SOURCE_MANIFEST_SHA256.json` |
| 23 | `source_manifest.sha256` | `e86c052e…` |
| 25 | `task_count` | `278` |
| 26 | `task_manifest_hash` | `37ac882e13b560541702f59674bafc776795293e5055cda2ce7f3d4763889033` |

**Absent from lock:** frozen prereg name/SHA (`AC11_PREREGISTRATION_V1_4_0_AC11.md`, `F79AFAF6…`), RC2 manifest `28913cf6…`, literal runner hashes `6B189785…`/`88E1D4F4…`, owner signature, approval ID, `critic_signoff` (EVIDENCE_PROVENANCE §3).

**Competing lock variants (FACT):** `B73E32A0…` (binds `b7cb6203…`, prereg `01b9982a…`) and `C370AEC0…` (matches `B73E32A0…` variant), both RC3-draft artifacts, not canonical v1.4.0 locks (EVIDENCE_PROVENANCE §3, main audit §6).

---

## 4. DECISION CARD D-A — INTERPRETATION OF D1 LINE 27

### 4.1 Question

What did the owner mean by D1 line 27 when it recorded Version B (`88e1d4f4…`)?

- Option 1: D1 designated a specific confirmatory runner identity.
- Option 2: D1 designated only manifest/runner consistency with a specific manifest/folder, without asserting full confirmatory identity.
- Option 3: evidence is insufficient; the original signed D1 package must be restored.

### 4.2 Facts (FACT unless marked)

| # | Fact | Source | Status |
|---|---|---|---|
| D-A-1 | D1 line 27 exact text: `- RC2 fixes the residual DEFECT-015: the top-level AC11_SOURCE_MANIFEST_SHA256.json now contains the correct hash for run_ac11_confirmatory_parallel.py (88e1d4f4…) and _manifest_hash 28913cf6…, byte-consistent with code\SHA256_MANIFEST.json.` (U+2026 ellipsis verified by UTF-8 hex `E2-80-A6`) | Main audit §7.1; EVIDENCE_CRITIC §2 | FACT |
| D-A-2 | D1 line 23 operative decision: `**Option taken:** A - Designate AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\ (release candidate RC2, consistency respin of RC1) as the sole canonical code base.` | Main audit §7.1; EVIDENCE_CRITIC §2 | FACT |
| D-A-3 | D1 line 32 consequence: RC2 source manifest `28913cf6…` recorded in execution manifest | Main audit §7.1; EVIDENCE_CRITIC §2 | FACT |
| D-A-4 | Line 27 does **not** use labels "Version A/B", does not say "approve/select/canonical parallel-runner identity", gives no full 64-hex digest and no test output | Main audit §7.1; EVIDENCE_CRITIC §2 | FACT |
| D-A-5 | Line 27 is best characterized as a technical correction/observation about manifest consistency supporting D1, **not** a standalone explicit approval of Version B | Main audit §7.1; EVIDENCE_CRITIC §2 | INFERENCE |
| D-A-6 | The narrow factual claim in line 27 is **VERIFIED**: both RC2 manifests declare `28913cf6…` and `88e1d4f4…`; the actual parallel file in that directory hashes to `88E1D4F4…` | Main audit §2, §7.1; EVIDENCE_PROVENANCE §1 | FACT |
| D-A-7 | The two manifest **files** are not byte-identical to each other (own SHA `9E84EBD5…` vs `A8BD608E…`; 837 vs 835 bytes); "byte-consistent" holds only at declared-entry level | Main audit §7.1; EVIDENCE_PROVENANCE §1 | FACT |
| D-A-8 | Owner Log line 244: the log "does not authorize, create, or simulate any approval" | Main audit §7; EVIDENCE_CRITIC §1 | FACT |
| D-A-9 | D1/D7 and frozen preregistration line 9 bind RC2 directory + manifest `28913cf6…` | Main audit §5, §7; EVIDENCE_PROVENANCE §4 | FACT |
| D-A-10 | Frozen prereg section 2 element 20 (line 74) and section 3.6 (line 108) define `comp_seed` without `beta1_true`, matching Version B's 3-arg form, not Version A's beta-aware form | Main audit §7.1; EVIDENCE_SEED §1.2 | FACT |
| D-A-11 | No signed D1 authorization package located locally; owner authorization of D1 line 27 is not independently authenticated | Main audit §15; EVIDENCE_CRITIC §6 | UNRESOLVED |

### 4.3 Contradictions (CONFLICTING / UNRESOLVED)

- Line 27 supports Version B as the manifest-listed runner in the RC2 directory (verified descriptive fact), but does not establish Version B as a confirmatory-release identity (normative gap — FACT vs INFERENCE tension).
- Frozen prereg line 9 (RC2 `28913cf6…`) aligns with line 27 at manifest level; frozen prereg L74 (no `beta1_true`) aligns with Version B's seed formula at seed level — but Version B's consumed seed `2026112703` and v1.3.0 binding defeat it as an executable identity (main audit §7.1, §8).
- No document explicitly says D1 line 27 means "Option 1" (confirmatory identity) or "Option 2" (manifest consistency only). Owner intent is UNKNOWN and only the owner can resolve it.

### 4.4 Options (presented without recommendation)

| Option | Description | What it would mean |
|---|---|---|
| D-A-Opt1 | D1 designated a specific confirmatory runner identity (Version B) | Owner must confirm D1 line 27 was an explicit approval of `88e1d4f4…` as the confirmatory parallel runner |
| D-A-Opt2 | D1 designated only manifest/folder consistency | Owner must confirm line 27 was a technical correction (DEFECT-015 manifest fix) without asserting confirmatory identity |
| D-A-Opt3 | Evidence insufficient; restore original signed D1 package | Owner must locate/produce the signed D1 authorization package to determine intent |

### 4.5 Consequences of each option

- **D-A-Opt1:** would make Version B the designated identity candidate, but Version B still has verified defects (consumed seed, v1.3.0 binding, governance shortcuts, beta-blind seeds) that must be remedied or waived before any confirmatory use. Does not by itself establish canonical identity.
- **D-A-Opt2:** leaves canonical runner identity open; D1 designates the RC2 directory/manifest only. A separate owner decision on runner identity (D-B/D-C) would still be required.
- **D-A-Opt3:** delays D-A resolution until the signed D1 package is produced; no canonical identity inference can be drawn from line 27 alone in the meantime.

### 4.6 Missing evidence

- Signed original D1 authorization package (NOT FOUND locally).
- Full digest and provenance behind the truncated `88e1d4f4…` as recorded at decision time (UNKNOWN).
- Owner-signed statement of intent for line 27 (UNRESOLVED).

### 4.7 What the owner must confirm

Which of Options 1–3 reflects the meaning of D1 line 27, and whether the original signed D1 package exists or must be reconstructed.

### 4.8 Subsequent actions permissible after D-A resolution

If D-A-Opt2 or D-A-Opt3: proceed to D-B (frozen RC2 identity) without treating line 27 as runner approval.  
If D-A-Opt1: proceed to D-B/D-C with Version B as the designated candidate, subject to defect remediation under D-C and D-D.  
No confirmatory execution is authorized by any D-A outcome alone.

---

## 5. DECISION CARD D-B — FROZEN RC2 IDENTITY AND COMPETING MANIFESTS/LOCKS

### 5.1 Question

Which artifact chain (if any) constitutes the frozen RC2 identity, given competing manifests `28913cf6…`, `e86c052e…`, Version B `88e1d4f4…`, Version A `6B189785…`, RC3-DRAFT release lock, and staging identity `b7cb6203…`?

### 5.2 Artifact register (FACT — re-hashed)

| Artifact | Path | SHA-256 | Size | Runner referenced | Normative role | Frozen RC2 link |
|---|---|---|---:|---|---|---|
| Manifest `28913cf6…` (code) | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\SHA256_MANIFEST.json` | own file SHA `A8BD608E27DB51CC2B6EF675D45A9B087A0A3FDF654327B9DA10445A9053066D`; declared `_manifest_hash` `28913CF6…05DC5A1BA` | 835 B | Version B `88E1D4F4…`; stale serial `F9601335…` | RC2-designated code manifest (frozen prereg L9, D1/D7) | Declared/proven by frozen prereg L9 + D1/D7; **not** referenced by any release lock |
| Manifest `28913cf6…` (root) | `…\rc2-fixed\AC11_SOURCE_MANIFEST_SHA256.json` | own file SHA `9E84EBD54B45C65EB3B3AF888C2B4212518C3B20E16D210C7465ABA376BA5634`; same declared `_manifest_hash` | 837 B | same as above | RC2 root manifest | Same as above (2-byte file difference from code form) |
| Manifest `e86c052e…` | `D:\ft_userdata\AC11_REVIEW_HANDOFF\05_SEEDS_AND_MANIFESTS\AC11_SOURCE_MANIFEST_SHA256.json` | own file SHA `DA703AF188ED7611755B69D6609A3DC75D6FF34D4B5B051FAC67ADDD3E2E1B62`; declared `_manifest_hash` `E86C052E…8F7083784CECA2B` | 932 B | Version A `6B189785…`; canonical serial `DDB5E58C…` | 9-module RC3-era handoff/repository manifest | NOT RC2; named by RC3-DRAFT release lock |
| Manifest `e86c052e…` (GitHub form) | `…\05_SEEDS_AND_MANIFESTS\SHA256_MANIFEST.json` | own file SHA `DA703AF1…` / `188F7B57…` (921 B) | 932 / 921 B | same as above | GitHub-derived 9-module manifest | NOT RC2 |
| Manifest `b7cb6203…` | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3\code\AC11_SOURCE_MANIFEST_SHA256.json` | own file SHA `B3785ACFA9B97931325B038327B831D9080ECCA759A7A139A4FA63319E5B6874`; declared `_manifest_hash` `B7CB6203D06737518C1F00E5FE6D0C1C60D4966472C7EB13DFACB2084733A749` | 1,160 B | `B78890ED…` (third identity); serial `844C28C4…` | Current RC3 staging code manifest | NOT frozen RC2; current staging, diverged from index snapshot |
| Version B `88E1D4F4…` | `D:\ft_userdata\AC11_COMPREHENSIVE_REMEDIATION_20261201\baseline\code\run_ac11_confirmatory_parallel.py` | `88E1D4F4CCFF43DCD8BF5732B523B4DF7626A799F4ED2C22AAD21DF8760EE9F0` | 100,918 B | itself | RC2-designated parallel runner (D1 line 27) | Physically inside D1-designated RC2 folder (FACT); confirmatory identity NOT established (audit verdict) |
| Version B (RC2 folder copy) | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\run_ac11_confirmatory_parallel.py` | `88E1D4F4CCFF43DCD8BF5732B523B4DF7626A799F4ED2C22AAD21DF8760EE9F0` | 100,918 B | itself | same file in RC2 folder | Same hash as representative — byte-identical copy |
| Version A `6B189785…` | `D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory_parallel.py` | `6B1897858D944DC7D9F534BC7E7F5A41014B428CD28A304F3A473FEC3EDE809D` | 112,375 B | itself | RC3-era parallel candidate | NOT in RC2 folder; NOT named by D1 line 27 |
| Canonical serial `DDB5E58C…` | `D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory.py` | `DDB5E58C782587E4841192A68182E6B87E19C4F616BE8E967C8AC7D5543F513F` | 65,320 B | itself | canonical serial (prereg L281 equivalence target) | Listed under `e86c052e…` manifest, not RC2 |
| Stale serial `F9601335…` | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\run_ac11_confirmatory.py` | `F9601335AE5C56BE0E6DF4899203F0FD3766D9D0E3CEE9A12E67CD33C4F353EC` | 53,474 B | itself | rejected as canonical source (D10 adjudication F6) | Listed under `28913cf6…`; rejected |
| RC3 staging parallel `B78890ED…` | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3\code\run_ac11_confirmatory_parallel.py` | `B78890EDA653F7CED9CDB8545EFA37ABF4AA8744620E05207B5E188220F5FF42` | 126,394 B | itself | third identity; current staging | NOT A, NOT B; staging identity `b7cb6203…` manifest |
| Release lock | `D:\ft_userdata\AC11_REVIEW_HANDOFF\01_PREREGISTRATION\AC11_RELEASE_LOCK.json` | `EA3582A81598327C868B57EE51383AF2E5A692A3CD97883A5DEE51836DFD546C` | 1,190 B | binds `e86c052e…` indirectly → Version A | RC3-DRAFT lock (`v1.4.1-RC3-DRAFT`) | NOT frozen RC2; no reference to `F79AFAF6…` or `28913cf6…` |
| Competing lock variant `B73E32A0…` | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3\AC11_RELEASE_LOCK.json` | `B73E32A0…` (own SHA) | 1,165 B | binds `b7cb6203…` | RC3 lock variant | Conflicts with handoff lock |
| Competing lock variant `C370AEC0…` | `D:\ft_userdata\wt_stage20\AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\release_lock_seed_provenance\AC11_RELEASE_LOCK_RC3.json` | `C370AEC0…` (own SHA) | 1,192 B | binds `b7cb6203…` | RC3 lock variant | Conflicts with handoff lock |

### 5.3 Key verified findings (FACT / INFERENCE)

- **D-B-1:** The lock cites `e86c052e…` (declared self-hash), **not** the manifest file SHA (`DA703AF1…`). Documentation at Stage14 line 153 asserts the lock records the manifest file SHA; direct re-hashing contradicts that for the handoff copy. **Documentation discrepancy UNRESOLVED** (main audit §5; EVIDENCE_PROVENANCE §0, §4 item f).
- **D-B-2:** Two RC3 lock variants with the same `lock_version` bind different source-manifest hashes (`e86c052e…` vs `b7cb6203…`) and different prereg SHAs — internal inconsistency reported at Stage8 lines 207–208 (EVIDENCE_PROVENANCE §3).
- **D-B-3:** Handoff index line 28 attributes `6B189785…` to an RC3 source path; current file there hashes to `B78890ED…`. Index is a 2026-11-29 snapshot; current staging has diverged (EVIDENCE_PROVENANCE §4).
- **D-B-4:** Neither Version A nor Version B has an owner decision explicitly approving it as RC2 canonical (main audit §1.1).
- **D-B-5:** No lock references frozen prereg SHA `F79AFAF6…` or RC2 manifest `28913cf6…`; Stage10 reports "No aligned release bundle exists. Release authority is BLOCKED (owner decision)" (main audit §6).
- **D-B-6:** Staging identity `b7cb6203…` provenance: verified as the declared `_manifest_hash` of the current RC3 staging manifest; whether it is the authentic RC3 source identity remains **BLOCKED** on owner reconciliation (EVIDENCE_PROVENANCE §7 item 5).

### 5.4 Can the original provenance chain be restored without assumptions?

**UNRESOLVED.** The chain can be partially reconstructed from static artifacts (frozen prereg L9 → RC2 folder → `28913cf6…` → Version B), but:
- No owner signature or authorization timestamp proves who designated/approved the manifest (EVIDENCE_PROVENANCE §7 item 2).
- No local `.git` exists to authenticate the competing `01_PREREGISTRATION`/git blob `337bae45…` claim vs `04_GOVERNANCE` log (main audit §7.2; EVIDENCE_CRITIC §5.3).
- The handoff index is a snapshot that has diverged from current staging (FACT).
- Historical execution logs naming the runner actually invoked do not exist locally (Stage 1.4 L636–640; BLOCKED).

### 5.5 Options (presented without recommendation)

| Option | Description |
|---|---|
| D-B-Opt1 | Recognize a specific frozen RC2 chain (e.g., RC2 folder + `28913cf6…` + Version B) |
| D-B-Opt2 | Recognize that no chain is yet proven; canonical RC2 identity remains open |
| D-B-Opt3 | Restore identity from original D1/RC2 artifacts (requires signed D1 package + artifact reconciliation) |
| D-B-Opt4 | Other variant directly following from documents (owner to specify) |

### 5.6 Constraints observed

- Do **not** declare RC3-DRAFT lock a valid frozen RC2 lock (main audit §6; master prompt §7).
- Do **not** delete or rewrite the RC3-DRAFT lock (master prompt §7).
- No runner execution; no manifest/lock modification.

### 5.7 What the owner must confirm

Which chain (if any) constitutes frozen RC2 identity, whether the RC3-DRAFT lock is to be re-bound or disclaimed, and whether to pursue D-B-Opt3 restoration.

### 5.8 Subsequent actions permissible after D-B resolution

- If a chain is recognized: proceed to D-C (seed/L74/amendment) with that identity as the candidate.
- If no chain is proven: remain at `NEITHER VERSION`; no canonical identity; no D-C adoption of either runner as frozen-RC2 identity without owner ruling.
- No confirmatory execution authorized by D-B alone.

---

## 6. DECISION CARD D-C — comp_seed, FROZEN PREREGISTRATION L74, AND AMENDMENT

### 6.1 Question

Resolve the conflict between frozen preregistration L74 (no beta term) and the beta-aware `comp_seed` in Version A / serial runner, considering the pending formal amendment draft. Four levels of output required (master prompt §3 D-C).

### 6.2 Level 1 — What frozen preregistration literally prescribes (FACT — verbatim quotes)

| Req. | Location | Exact content | Audit reading |
|---|---|---|---|
| D-C-1 | Prereg L8 | `Status: FROZEN — approved normative preregistration. Not a draft. SHA-256 fixed before any confirmatory calculation.` | No later draft has normative force over this document |
| D-C-2 | Prereg L18 | supersedes v1.3.0-AC11 for the purpose of the future confirmatory AC-11 experiment (Series A + Series B) | v1.3.0-based execution is outside the frozen protocol |
| D-C-3 | Prereg L20 | FROZEN: no element may be changed after seeing confirmatory results. All changes vs v1.1.0–v1.3.0 enumerated in §17. No silent changes. | Silent changes prohibited; changes require versioning and transparency |
| D-C-4 | Prereg L68 (SEED-1) | `confirm_A=555774268 (NEW, fresh)`, `confirm_B=2026112704 (RESERVED, UNUSED)`, seed `2026112703` (prior Series A) is CONSUMED; re-use prohibited | Only these two confirmatory base seeds allowed |
| D-C-5 | Prereg L74 (SEED-3) | `comp_seed = (series_seed × 1000003 + dgp_tag × 1000 + method_tag) mod (2³¹ − 1), independent per (series, DGP, method)` | Frozen formula has **no beta term** |
| D-C-6 | Prereg L106–108 (SEED-4) | All stochastic methods use `comp_seed` per element 20. No unseeded RNG. | Mandatory seeded RNG |
| D-C-7 | Prereg L211–215 (SEED-5) | Holm-Bonferroni applicability to AC-11 CI-coverage acceptance family is **not established and is not silently imported** | No automatic Holm carryover |
| D-C-8 | Prereg L245 | No new seeds generated after freeze; any future seed requires separate governance action and new preregistration version | Seed changes need new version |
| D-C-9 | Prereg L281 | Serial vs parallel equivalence verified (exact float match, rtol=1e-12, atol=1e-15) | Execution requirement; source similarity insufficient |
| D-C-10 | Prereg L350, L358 | No changing acceptance criteria, effect sizes, DGPs, seeds, thresholds after seeing results. No declaring 2026112703 fresh; no reusing confirmatory seeds; no switching Reading A↔B after seeing results. | Seed reuse explicitly prohibited |
| D-C-11 | Prereg L362–374 | Research Status lifted / STOP addressed / can_run_confirmatory=ALLOW / critic APPROVED — all NOT DONE / PENDING. No confirmatory execution may proceed until ALL conditions met. | Governance preconditions are hard blocks |

### 6.3 Level 2 — What is actually implemented in each runner (FACT — source re-read)

| Item | Serial `ddb5e58c…` | Version A `6B189785…` | Version B `88E1D4F4…` |
|---|---|---|---|
| `comp_seed` signature | L239–253: 4-arg `(series_seed, dgp_id, method_name, beta1_true=0.0)` with `btag` | L429–441: identical 4-arg with `btag = int(round(beta1_true*1000))` | L408–412: 3-arg `(series_seed, dgp_id, method_name)`, no beta term |
| Formula | `(series_seed×1000003 + dtag×1000 + mtag + btag) mod (2³¹−1)` | identical to serial | `(series_seed×1000003 + dtag×1000 + mtag) mod (2³¹−1)` — matches frozen L74 literally |
| `confirm_A` base seed | `555774268` (L135) | `555774268` (L166) | `2026112703` (L153) — CONSUMED/prohibited |
| `confirm_B` base seed | `2026112704` (L136) | `2026112704` (L167) | `2026112704` (L154) |
| Preregistration binding | v1.4.0-AC11, filename, pinned SHA `F79AFAF6…` (L156–159) | v1.4.0-AC11, pinned SHA `F79AFAF6…` (L173–176); comment calls it "DRAFT" | No prereg keys in CONFIG; binds `AC11_PREREGISTRATION_V1_3_0_AC11.md` (L318–326) |
| `multiplicity_method` | `"none"` (L160–162) | `"none"` (L177–179) | No CONFIG key; gate call hardcodes `"holm"` (L1910) |
| Governance guards | full set | full set (local `_verify_provenance_against_pinned_manifest`) | minimal: STOP guard + `ExperimentGate()` with no registry, `critic_signoff=None`, `critic_id=None` |
| DGP data seed `derive_dgp_seed` | identical across all three | identical | identical (no beta input) |

### 6.4 Level 3 — Dependencies between beta-level computations from shared DGP data seed (INFERENCE)

- **D-C-12:** `derive_dgp_seed(base_seed, tag) = (base_seed × 1000003 + tag) mod (2³¹ − 1)` has no beta input. Within one series and DGP, beta=0.10/0.20/0.40 reuse the same simulated `x` and `eps` streams; they differ only in deterministic signal `β₁·x`. They are paired/common-random-number samples, **not** independent datasets (EVIDENCE_SEED §3.1).
- **D-C-13:** `comp_seed` controls resampling conditional on already-drawn data. A/serial give distinct bootstrap streams per beta via `btag`; B reuses one stream across beta. Distinct bootstrap seeds decorrelate resampling only — they do **not** establish statistical independence (EVIDENCE_SEED §3.1–3.2).
- **D-C-14:** Version B has both data-level and bootstrap-level common random numbers; Version A has data-level sharing only. Neither creates three independent units.
- **D-C-15:** Series A vs Series B use distinct base seeds (`555774268` vs `2026112704`) — the preregistered two-series mechanism (L73/L249–251/L303). Version B breaks this by reusing consumed `2026112703`.
- **D-C-16:** Deterministic disjointness of seed values is supportive but **not** a statistical test of output independence (EVIDENCE_SEED §3.2).
- **BLOCKED:** no empirical dependence measurement was performed and is prohibited by audit constraints (EVIDENCE_SEED §5.3).

### 6.5 Level 4 — Changes required for a selected implementation to be normatively admissible

| Required change | For Version A | For Version B |
|---|---|---|
| Seed-formula amendment for `btag`/beta term | Required (A-2 in EVIDENCE_SEED; D10 matrix L121 requires formal amendment; L125: DRAFT — NOT APPROVED — NOT EFFECTIVE) | Not applicable — B matches frozen L74 literally but fails on other grounds |
| Preregistration binding to frozen v1.4.0 | Already bound (partial: comment calls it DRAFT; label mismatch v1.4.1-rc1-parallel vs v1.4.0) | Required — replace v1.3.0 binding |
| Confirmatory base seed | Already compliant (`555774268`, `2026112704`) | Required — replace consumed `2026112703` |
| Governance guards (owner auth, Research Status, governance anchor, real registry, critic APPROVED, runtime provenance, pinned manifest) | Present in source; live state UNKNOWN/BLOCKED | Absent — must be added |
| `multiplicity_method` | `"none"` in CONFIG | Hardcoded `"holm"` — must be set per owner ruling |
| Worker-resume preregistration identity check | Present | Absent — must be added |
| Pinned-manifest provenance verification | Present | Absent — must be added |
| Formal amendment approval | Required for beta term | N/A (unless owner adopts B with amendments) |

### 6.6 Pending formal amendment draft (FACT)

- `AC11_D10_SEED_DECISION_MATRIX.md` L121: requires formal preregistration amendment/addendum to v1.4.0-AC11 for the beta term / CRN semantics.
- L125: amendment recorded as `DRAFT — NOT APPROVED — NOT EFFECTIVE`.
- Owner Option A was selected (data-level sharing accepted) but amendment not approved (EVIDENCE_SEED §2.2 A-2).
- M-04 entry (Owner Log D10, L220–223): amendment `DRAFT — NOT APPROVED — NOT EFFECTIVE`; final manifest `NOT APPROVED`; D9 critic signoff PENDING; no execution authorization by M-04 (EVIDENCE_CRITIC §4).

### 6.7 Options (presented without recommendation)

| Option | Description |
|---|---|
| D-C-Opt1 | Strictly follow the literal frozen formula (prereg L74, no beta term) — favors Version B's seed formula, but Version B has other verified defects |
| D-C-Opt2 | Approve beta-aware seed via formal amendment — favors Version A/serial architecture, but amendment is not approved |
| D-C-Opt3 | Recognize current evidence insufficient to decide (seed conflict unresolved; amendment not approved) |

### 6.8 Impact of each option (no recommendation)

| Dimension | D-C-Opt1 (literal frozen) | D-C-Opt2 (amendment) | D-C-Opt3 (insufficient evidence) |
|---|---|---|---|
| Reproducibility | Aligned with frozen text, but Version B's other defects block it | Requires approved amendment; A matches serial seed design | No change; no runner admissible |
| Serial↔parallel equivalence | B diverges from serial (no btag); equivalence fails | A matches serial seed formulas; equivalence (L281) still must be executed under authorization | Not established for either |
| Preregistration compliance | B matches L74 literally but fails L68/L231/L251/L358 (consumed seed) | Requires amendment to make A's beta term compliant | No compliance determination possible |
| Confirmatory run admissibility | B not admissible (consumed seed, v1.3.0 binding, governance gaps) | A not admissible until amendment approved + equivalence verified + governance met | None admissible |

### 6.9 What the owner must confirm

- Whether to pursue the formal amendment (and its exact scope: beta term, CRN semantics, multiplicity rule).
- Whether to reject the beta-aware deviation and require literal frozen formula.
- That no amendment is approved or assumed in this package (the draft remains `DRAFT — NOT APPROVED — NOT EFFECTIVE`).

### 6.10 Constraints

- Do **not** assert amendment; do **not** change frozen preregistration (master prompt §7).

---

## 7. DECISION CARD D-D — TASK MANIFEST AND ACCEPTANCE DENOMINATOR

### 7.1 Question

Which task manifest is approved, what is its exact hash, which task identities enter acceptance evaluation, and how are report-only, METHOD_INAPPLICABLE, and the 148 vs 153 discrepancies resolved? The denominator must **not** be chosen for convenience or to obtain PASS.

### 7.2 The numbers — exact meaning and verified arithmetic

All counts below are **REPORTED descriptive/working-set numbers** from project documents; none is an approved final manifest denominator (M-04 L216 explicitly: "The value 275 is a working applicable task-set count under this owner interpretation. It is not an approved final manifest denominator"; final manifest `NOT APPROVED` at Owner Log D10 L220). Arithmetic rechecked below from primary sources cited in the audit (§10, §8 of EVIDENCE_SEED).

| Number | Claimed meaning | Arithmetic check | Status |
|---|---|---|---|
| 278 | Raw task identities | 278 − 3 = 275 ✓ | REPORTED descriptive (prereg cell structure: 12 negative + 10 positive × 3 beta = 42 DGP×effect cells; task enumeration expands methods per cell) |
| 3 | `METHOD_INAPPLICABLE` (three AC-P6 × subsampling entries) | 278 − 3 = 275 ✓ | M-04 Option 1 (Owner Log D10 L190): classify all three AC-P6 × subsampling_studentized entries as METHOD_INAPPLICABLE |
| 275 | Working applicable tasks | 275 − 64 = 211 ✓ | Working count; **not** approved final denominator (M-04 L216) |
| 64 | Report-only beta1=.10 tasks | 275 − 64 = 211 ✓ | Prereg L59: β₁=0.10 exploratory (report only); not acceptance-bearing |
| 211 | Non-report-only applicable tasks | — | REPORTED working-set number |
| 23 | Subsampling-applicable tasks | — | REPORTED; subsampling filter tied to approved manifest (not yet approved) |
| 188 | Core acceptance-evaluable tasks | — | REPORTED working-set number; not approved denominator |
| 148 | Unique `(dgp_id, method_name)` pairs | 153 − 148 = 5 (difference unexplained in available static evidence) | REPORTED; discrepancy vs 153 UNRESOLVED statically |
| 153 | Legacy count ("153 compute cells per series" per AC11_MULTIPLE_TESTING_OPEN_DECISION.md L71–73) | difference vs 148 = 5 | REPORTED; legacy/descriptive; discrepancy UNRESOLVED |
| Multiplicity denominator | Not defined by any approved rule | No approved denominator exists | **UNRESOLVED** — prereg L215: Holm applicability not established; policy L58/L69: no automatic FWER control; open decision L136–139 leaves δ, FWER procedure, descriptive-vs-claim-bearing, exact-binomial OPEN |
| Family size `m=12` | 12 negative controls AC-N1…N12 (prereg L55, TASK-1) | FACT as prereg cell structure; not a multiplicity denominator | REPORTED as prereg structure |

Descriptive reconstructed task-set hashes exist in `AC11_D10_unpacked\AC11_D10_TASK_SET_HASHES.json` for 278 (`C5F7BD83…`), 275 (`F3696979…`), 64 (`BDD425D8…`), 211 (`C7886337…`), 23 (`8DAD5BE1…`), 188 (`3D426838…`) and 3 (`8BCF0D20…`), each explicitly marked `NEWLY RECONSTRUCTED — NOT APPROVED` (file L12, L18, L23, L28, L33, L38, L43, L48). They are not an approved manifest hash and no D-D option may treat them as one.

**Non-interchangeability (FACT):** task identities ≠ method-DGP pairs ≠ independent statistical units ≠ computation seeds ≠ acceptance-evaluable tasks ≠ multiplicity denominator. Mixing them is prohibited by this package's methodology.

### 7.3 Arithmetic chain verified

278 − 3 (METHOD_INAPPLICABLE) = 275 (working applicable) ✓  
275 − 64 (report-only β₁=0.10) = 211 (non-report-only applicable) ✓  
211 − 23 (subsampling-applicable) = 188 (core acceptance-evaluable) ✓  

153 (legacy) vs 148 (unique pairs): difference = 5 — **no static source explains the 5; UNRESOLVED** (EVIDENCE_SEED §3.2: "the figure 'effective ~65 independent tests' ... is a descriptive count, not a preregistered multiplicity denominator"; using 278/195/148/153/65 for multiplicity correction requires a separate preregistered rule via governed amendment).

### 7.4 Status of special task categories

| Category | Count | Status | Treatment |
|---|---|---|---|
| Report-only β₁=0.10 | 64 | Prereg L59: exploratory (report only) | Not acceptance-bearing; enforcement downstream must be tied to approved manifest (U-3 in EVIDENCE_SEED §2.4: REPORTED/UNKNOWN — reporting policy check required) |
| METHOD_INAPPLICABLE | 3 (AC-P6 × subsampling) | M-04 Option 1: owner interpretation based on implementation-level DGP delegation, not literal frozen-prereg wording (Owner Log D10 L196) | Excluded from acceptance by M-04 interpretation; subject to D-D owner confirmation (M-13: supporting-record serial identity mismatch — record cites serial ddb5e58c… lines 491/500/509 while RC2-folder serial f9601335… carries the same entries at 469/478/487; unresolved). |
| AC-N12 / AC-P10 | size-invalid | Prereg L131, L139: ALL METHODS SIZE_INVALID or METHOD_INAPPLICABLE; no CI coverage computed for AC-N12/AC-P10; must not be forced to PASS | Excluded from coverage-bearing acceptance |

### 7.5 Options for owner decisions (presented without recommendation)

| Decision item | Options |
|---|---|
| D-D-1: Which task manifest is approved | (a) none yet — final manifest NOT APPROVED; (b) owner to approve an exact manifest with serialization and hash |
| D-D-2: Exact hash of approved manifest | Not available; owner must specify after manifest approval |
| D-D-3: Task identities in acceptance evaluation | Must be drawn from the approved manifest only; not 278/275/211/188 working counts |
| D-D-4: Report-only tasks | Treated as non-acceptance-bearing (prereg L59); owner to confirm downstream enforcement |
| D-D-5: METHOD_INAPPLICABLE tasks | Excluded per M-04 Option 1; owner to confirm the interpretation stands |
| D-D-6: Multiplicity denominator | **Not** derivable from file/task/seed/pair counts; requires separate preregistered rule via governed amendment; owner must define or explicitly decline |
| D-D-7: 148 vs 153 discrepancy | UNRESOLVED; owner to determine which (if either) governs, or require reconciliation artifact |

### 7.6 What the owner must confirm

1. Approval (or rejection) of an exact task manifest and its hash.
2. The acceptance-evaluable task identity set.
3. Treatment of report-only and METHOD_INAPPLICABLE tasks.
4. The multiplicity denominator rule (or explicit decision that none exists yet).
5. Resolution of 148 vs 153 discrepancy.
6. That no denominator is chosen for convenience or to obtain PASS.

### 7.7 Subsequent actions after D-D resolution

- Approved manifest → feeds D-B/D-C identity package; checkpoint `task_manifest_hash` validation can use it.
- No confirmatory execution without approved manifest + D-C seed resolution + governance (Layer 3).

---

## 8. DECISION CARD D-E — GOVERNANCE SEPARATION

### 8.1 Confirmed preserved states (FACT — must not be changed by any owner decision in this package)

| State | Value | Source |
|---|---|---|
| Research Status | PAUSED | Owner Log D10 L239–242; prereg L362–374; EVIDENCE_CRITIC §1 |
| STOP files | STOP | `user_data/autonomous_stop.txt`, `user_data/data_acquisition_stop.txt`; main audit §0; EVIDENCE_CRITIC §7 |
| `can_run_confirmatory` | NOT ALLOW | prereg L362–374; Owner Log L239–242; B main() gate |
| Gate/Registry | without changes | main audit §0, §14; EVIDENCE_CODE §2.6 |
| Critic signoff (D9) | PENDING | Owner Log D10 L239; EVIDENCE_CRITIC §1; EVIDENCE_SEED FRZ-8 |
| Layer 3 authorization | NOT PRESENT | main audit §7, §14; EVIDENCE_CRITIC §6 item 7 |
| AC-11 PASS | not established | main audit §14 |
| Layer 2 readiness | NOT READY | main audit §14 |

**Owner decision on runner identity, manifest, or amendment does NOT automatically change any of these statuses.**

### 8.2 Separate approvals required (master prompt §3 D-E)

| Action | Separate authorization required | Current status |
|---|---|---|
| Formal amendment (seed/L74/manifest) | Owner approval + amendment adoption | DRAFT — NOT APPROVED — NOT EFFECTIVE |
| Task manifest approval | Owner approval | NOT APPROVED |
| Serial↔parallel equivalence verification (prereg L281) | Explicit owner authorization to execute; not authorized by this audit | NOT performed; BLOCKED |
| Layer 2 implementation readiness | Separate Layer 2 decision (does NOT authorize execution — main audit §14) | NOT READY |
| Layer 3 execution authorization | Separate Layer 3 authorization | NOT PRESENT |
| Confirmatory run | All Layer 2 + Layer 3 preconditions + critic APPROVED + can_run_confirmatory=ALLOW + STOP lifted | NOT authorized |

### 8.3 Decision separation rule (FACT)

No owner decision in D-A through D-D may be interpreted as approving execution, amending the preregistration, changing a manifest, or altering governance state. Each listed approval above requires its own separate owner/governance action.

### 8.4 Question

Does the owner confirm that governance separation remains intact and that no D-A–D-D decision changes Research Status, STOP files, `can_run_confirmatory`, Gate/Registry, critic signoff, or Layer 3 authorization — and that no option in this package grants execution authorization?

### 8.5 Options (presented without recommendation)

| Option | What the owner confirms | What it permits | What it does NOT permit |
|---|---|---|---|
| D-E-Opt1 Confirm | Governance separation is preserved; all D-A–D-D outcomes remain decision-support only; none changes any preserved state in §8.1. | Recording D-A–D-D outcomes; proceeding to separate authorization processes. | Execution; formal amendment; manifest/denominator approval; Layer 2 readiness declaration; Layer 3 execution authorization. |
| D-E-Opt2 Defer | Defer the D-E confirmation pending a separate governance review. | Nothing beyond keeping D-A–D-D open. | Any execution, governance change, or approval derived from D-E. |
| D-E-Opt3 Request separate authorization | Request that a specific separate authorization (e.g., Layer 2 readiness, Layer 3 execution, formal amendment) be decided by the owner under its own process. | A separate, explicitly authorized decision process. | The authorization itself; D-E does not grant any of the requested authorizations. |

### 8.6 What the owner must confirm (OWNER CONFIRMATION REQUIRED)

That no D-A–D-D outcome alters any preserved state in §8.1 (Research Status, STOP files, `can_run_confirmatory`, Gate/Registry, critic signoff, Layer 3 authorization); and that runner identity, formal amendment, manifest approval, Layer 2 readiness and Layer 3 execution authorization each remain separate decisions outside this package. The chosen D-E option grants **no** execution authorization.

### 8.7 Subsequent actions

- Record the D-E confirmation (or deferral) in the owner decision record template (§11).
- Any execution, amendment, manifest/denominator approval, Layer 2 readiness step, or Layer 3 execution authorization requires its own separate owner/governance decision and explicit authorization; none is authorized by D-E or by any D-A–D-D outcome.
- D-E does not change Research Status, STOP files, `can_run_confirmatory`, Gate/Registry, critic signoff or Layer 3 authorization.

---

## 9. MISSING EVIDENCE REGISTER

Each item: FOUND / NOT FOUND / PARTIAL / CONFLICTING; source; verified hash where applicable; sufficiency assessment; artifact needed to close the gap. Absence of evidence is **not** treated as evidence of the contrary (master prompt §4).

| # | Item | Status | Source / hash | Sufficiency | Artifact needed to close |
|---|---|---|---|---|---|
| M-1 | Signed D1 authorization package | NOT FOUND | Main audit §15 item 1; EVIDENCE_CRITIC §6 item 1 | Insufficient — owner intent for D1 line 27 cannot be authenticated | Original signed D1 package |
| M-2 | Full hash output for Version B (beyond truncated `88e1d4f4…`) | PARTIAL | Full SHA-256 `88E1D4F4CCFF43DCD8BF5732B523B4DF7626A799F4ED2C22AAD21DF8760EE9F0` verified (EVIDENCE_CODE §1); audit log records only truncated form | Partially sufficient for byte identity; decision-time context (why truncated) missing | Test output/sidecar hash record at decision time |
| M-3 | Independent recomputation of declared manifest self-hashes (`28913cf6…`, `e86c052e…`) | NOT DONE | Declared values verified as strings against documents; self-hashes not recomputed from module entries (EVIDENCE_PROVENANCE §7 item 1) | Insufficient — declared ≠ recomputed | Authorized, documented recomputation procedure |
| M-4 | Documentary resolution of competing RC3 locks | NOT RESOLVED | Two variants `B73E32A0…` (binds `b7cb6203…`) vs handoff lock `EA3582A8…` (binds `e86c052e…`); third `C370AEC0…` | Conflicting — internal inconsistency | Owner ruling on authentic lock; disclaimer of variants |
| M-5 | Origin of staging identity `b7cb6203…` | PARTIAL | Verified as declared `_manifest_hash` of current RC3 staging manifest (EVIDENCE_PROVENANCE §1 item D); authenticity as RC3 source identity UNRESOLVED | Insufficient | Owner reconciliation; provenance documentation |
| M-6 | Historical execution logs naming the runner hash actually invoked | NOT FOUND | Stage 1.4 L636–640: none exist locally (BLOCKED) | Insufficient — which runner ran historically unknown | Execution logs, checkpoints, result artifacts with runner hashes |
| M-7 | Authorized serial↔parallel equivalence verification (prereg L281) | NOT DONE | Prereg L281 requires exact float equivalence; not executed (BLOCKED by audit constraints; main audit §4) | Insufficient — equivalence not established for either version | Owner-authorized equivalence run with exact command, hashes, seeds, output hashes, tolerances |
| M-8 | Authenticated authoritative Owner Decisions Log path | PARTIAL | File read in full: `FADACE267240C57445A67BB48BFA2D67644696CEF7B278462F544553106179BB` (EVIDENCE_CRITIC §1); competing claim `01_PREREGISTRATION`/git blob `337bae45…` vs `04_GOVERNANCE` (UNKNOWN; no local .git) | Partially sufficient as text; authoritative path contested | Owner/authenticated artifact path; git-object verification if available |
| M-9 | Authorization of M-04 append operation | REPORTED / UNKNOWN | Append report L12 asserts owner authorization; no independent owner-signed instruction located (EVIDENCE_CRITIC §4 item 67) | Insufficient as authenticated authorization | Independent owner-signed append instruction |
| M-10 | Approved formal amendment (seed/L74) | NOT FOUND | `DRAFT — NOT APPROVED — NOT EFFECTIVE` (EVIDENCE_SEED §2.4 U-1/U-2; Owner Log D10 L220–223) | Insufficient — no amendment approved | Approved amendment document |
| M-11 | Approved manifest/hash | NOT FOUND | Final manifest `NOT APPROVED` (Owner Log D10 L220–223; M-04 L216) | Insufficient — no approved denominator | Approved task manifest with exact hash |
| M-12 | D9 critic approval | PENDING | Owner Log D10 L239; L240–242 governance table; EVIDENCE_CRITIC §1 item 7 | Insufficient — signoff not APPROVED | D9 critic APPROVED record |

| M-13 | M-04 supporting-record serial identity mismatch | VERIFIED defect | `AC11_D10_M04_OWNER_DECISION_RECORD.md` L31/L38 (serial `ddb5e58c…`, DGP_SIZE_VALID_CI lines 491/500/509) vs RC2-folder `run_ac11_confirmatory.py` serial `f9601335…` (same entries at lines 469/478/487) | Insufficient — supporting record mixes two serial identities; the 3 METHOD_INAPPLICABLE exclusions and 275 working count used by D-D are tied to a record that does not match the RC2-folder serial | Append-only erratum correcting or re-pointing the supporting record before M-04 is used as manifest provenance for D-D |

| M-14 | CRLF-variant non-verification | NOT REGISTERED | Main audit §15 item 5; no CRLF variant located in this review | Low importance; does not affect identity because no CRLF variant was found | Locate and hash-normalize any CRLF copy; until then no identity change |

### 9.1 Rule applied

Absence of evidence is not evidence of the contrary. Each UNRESOLVED item remains open until the owner or a separate governance process supplies the artifact.

---

## 10. DECISION DEPENDENCIES AND RECOMMENDED ORDER

### 10.1 Decision dependency structure (verified items 1–2, 4–7; item 3: INFERENCE)

1. **D-A (D1 line 27 interpretation)** must precede or run in parallel with D-B: the meaning of line 27 constrains whether Version B can be treated as a designated identity at all.
2. **D-B (frozen RC2 identity)** must precede D-C: the seed-formula ruling depends on which identity (and which manifest/prereg binding) is recognized as frozen RC2.
3. **D-C → D-D ordering (INFERENCE):** D-C should be resolved before D-D adoption because beta-level seed design determines which task identities are meaningful; this is an analytical ordering, not a proven prerequisite and not a normative requirement of the frozen preregistration.
4. **D-D (task manifest + denominator)** is independent of D-A/D-B in substance but must be resolved before any acceptance evaluation can be defined.
5. **D-E (governance separation)** applies to all of the above; none of D-A–D-D alters Layer 2/Layer 3/governance state.
6. **Layer 2** decision is separate and comes after D-A–D-D; Layer 2 does **not** authorize execution (main audit §14).
7. **Layer 3** execution authorization is separate and comes last; all preconditions (critic APPROVED, can_run_confirmatory=ALLOW, STOP lifted, Research Status lifted) must be met.

### 10.2 Recommended order (from audit §6 and §16; confirmed by dependency analysis)

1. Restore original D1 package and establish its meaning (D-A).
2. Establish frozen RC2 artifact identity (D-B).
3. Resolve frozen L74 vs beta-aware seed; decide on amendment (D-C).
4. Approve task manifest and acceptance denominator (D-D).
5. Independent verification of package completeness and consistency.
6. Separate Layer 2 decision.
7. Separate Layer 3 decision.

**Justification:** each step depends on the output of the previous one for its normative scope (D-A defines what D1 designated; D-B defines what artifact chain is frozen RC2; D-C defines what seed architecture is admissible; D-D defines the acceptance population). D-E is a cross-cutting constraint applied at every step, not a step in the chain.

### 10.3 What must NOT be combined

- No merging of independent approvals (amendment ≠ manifest ≠ equivalence verification ≠ Layer 2 ≠ Layer 3).
- No owner decision in this package substitutes for D9 critic signoff.
- No decision authorizes execution.

---

## 11. EXPLICIT OWNER DECISION RECORD TEMPLATE

The owner shall use this template for each decision (D-A through D-E). Fields marked `[ ]` are to be completed by the owner only.

```
Decision ID: D-A / D-B / D-C / D-D / D-E
Date: _______________
Owner name/role: _______________

Question decided: ________________________________________________

Option selected (state option number and text, or "none / deferred"):
   ________________________________________________________________
   ________________________________________________________________

Rationale (owner's own words; auditor input is not a rationale):
   ________________________________________________________________
   ________________________________________________________________

Evidence relied upon (list artifact paths and hashes):
   ________________________________________________________________

FACT items relied upon: __________________________________________
INFERENCE items relied upon: _____________________________________
UNRESOLVED items acknowledged: ____________________________________

Does this decision change Research Status, STOP files, can_run_confirmatory,
Gate/Registry, critic signoff, or Layer 3 authorization? (YES/NO — must be NO
unless separately authorized): _______________

Does this decision approve an amendment? (YES/NO): _______________
Does this decision approve a manifest/hash? (YES/NO): _______________
Does this decision authorize any runner execution? (YES/NO — must be NO): ____

Owner signature: ___________________  Date: ___________

Auditor note: this record is append-only; prior entries are never edited or
removed (Owner Log convention L15).
```

---

## 12. CONSEQUENCES OF EACH POSSIBLE DECISION

### D-A consequences

| Option | Consequence if selected |
|---|---|
| D-A-Opt1 (line 27 = confirmatory identity) | Version B becomes designated candidate; its verified defects (consumed seed, v1.3.0 binding, governance gaps) must be remediated under D-C/D-D before any confirmatory use. Does not establish canonical identity by itself. |
| D-A-Opt2 (line 27 = manifest consistency only) | Canonical runner identity remains open; D1 designates RC2 directory/manifest only. Separate D-B decision still required. |
| D-A-Opt3 (insufficient evidence) | No inference from line 27; await signed D1 package; D-B proceeds on artifact evidence alone without D1 intent weight. |

### D-B consequences

| Option | Consequence if selected |
|---|---|
| D-B-Opt1 (recognize specific RC2 chain) | Chain becomes the frozen RC2 identity reference; D-C seed ruling applies to that chain's runner. RC3-DRAFT lock must be explicitly re-bound or disclaimed. |
| D-B-Opt2 (no chain proven) | `NEITHER VERSION` persists; no runner admissible as frozen RC2 identity without further owner ruling. |
| D-B-Opt3 (restore from original D1/RC2 artifacts) | Requires signed D1 package + artifact reconciliation; delays D-C until restoration complete. |
| D-B-Opt4 (owner-specified variant) | As specified by owner, must follow from documents. |

Constraint reaffirmed: RC3-DRAFT lock is **not** declared a valid frozen RC2 lock; it is not deleted or rewritten.

### D-C consequences

| Option | Consequence |
|---|---|
| D-C-Opt1 (literal frozen formula, no beta) | Aligns with Version B's seed formula; Version B still blocked by consumed seed/v1.3.0 binding/governance gaps; serial/parallel equivalence fails for B vs serial (no btag). |
| D-C-Opt2 (approve beta-aware amendment) | Makes Version A/serial seed architecture potentially compliant; requires approved amendment + equivalence verification (L281) + governance; amendment currently NOT APPROVED. |
| D-C-Opt3 (insufficient evidence) | No seed-architecture determination; no runner admissible on seed grounds; await amendment or owner ruling. |

### D-D consequences

| Decision | Consequence |
|---|---|
| Approve exact manifest + hash | Defines acceptance population; enables checkpoint `task_manifest_hash` validation; denominator must be separately rule-based, not chosen for PASS. |
| No manifest approved | `275` remains working count only; no acceptance evaluation definable; no confirmatory run. |
| Choose denominator for convenience | **Prohibited** — violates the master prompt constraint and prereg L215/L69. |

### D-E consequences

| Action | Consequence if attempted without separate authorization |
|---|---|
| Changing Research Status / STOP / can_run_confirmatory | Violates frozen prereg L362–374 and master prompt §7; not authorized by this package |
| Approving amendment / manifest / Layer 2 / Layer 3 / confirmatory run | Requires separate owner/governance action; none is granted by D-A–D-D |

---

## 13. CONDITIONS THAT MUST REMAIN UNCHANGED UNTIL SEPARATE AUTHORIZATION

| Condition | Required value | Source | May be changed by D-A–D-D? |
|---|---|---|---|
| Research Status | PAUSED | prereg L362–374; Owner Log L239–242 | NO |
| STOP files | STOP | `user_data/autonomous_stop.txt`, `data_acquisition_stop.txt` | NO |
| `can_run_confirmatory` | NOT ALLOW | prereg L362–374; Owner Log L239–242 | NO |
| Gate / Registry | without changes | main audit §0; EVIDENCE_CODE §2.6 | NO |
| Critic signoff (D9) | PENDING | Owner Log D10 L239; EVIDENCE_CRITIC §1 | NO |
| Layer 3 authorization | NOT PRESENT | main audit §7, §14 | NO |
| Frozen preregistration v1.4.0-AC11 | unchanged (`F79AFAF6…`) | prereg L8, L20; master prompt §7 | NO |
| Version A / Version B source files | unchanged | master prompt §7 | NO |
| Release locks / manifests | unchanged | master prompt §7 | NO |
| Owner Decisions Log | unchanged (append-only convention L15) | Owner Log L15 | NO |
| STOP file `user_data/autonomous_stop.txt` | not touched | master prompt §7; AGENTS.md | NO |

---

## 14. FINAL READINESS ASSESSMENT

| Dimension | Status | Basis |
|---|---|---|
| Canonical runner identity | NOT ESTABLISHED (`NEITHER VERSION`) | Audit verdict; verified facts above |
| AC-11 PASS | NOT ESTABLISHED | main audit §14 |
| Layer 2 readiness | NOT READY | main audit §14: identity, manifest, lock, manifest denominator, seed amendment, governance all BLOCKED |
| Layer 3 authorization | NOT PRESENT | main audit §7, §14 |
| Confirmatory execution | NOT AUTHORIZED | prereg L362–374; all preconditions unmet/PENDING |
| Missing evidence | 12 items open | Section 9 above |
| Owner decisions pending | D-A, D-B, D-C, D-D, D-E (5 cards) | Sections 4–8 above |

**Readiness conclusion:** The project is not ready for any confirmatory execution, Monte Carlo, clean-room equivalence run, or statistical computation. The owner decision package is complete as a decision-support artifact; all five decision cards remain open for owner determination. No step in this package authorizes execution or changes governance.

---

**End of Owner Decision Package. No runner executed; no statistical computation performed; no protected artifact modified. This document is a decision-support artifact only.**
